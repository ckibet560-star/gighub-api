from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(
    title="GigHub API",
    description="A simple API to manage freelance gig listings for GigHub, a Nairobi-based freelancing platform.",
    version="1.0.0"
)

# Admission Number: C027-01-2425/2024
# Number of gigs: 5 + 5 = 10
# Categories: ["Marketing", "Data", "Consulting"] (2425 is odd)
# Currency: USD (first two digits = 24, >= 10)

gigs_db = [
    {"id": 1, "title": "Social Media Campaign for Tech Brand", "description": "Plan and execute a 3-month social media campaign for a Nairobi tech startup. Must include content creation and analytics.", "category": "Marketing", "budget": 500.0, "currency": "USD", "status": "Open", "client_name": "James Kariuki"},
    {"id": 2, "title": "Google Ads Optimization Project", "description": "Optimize existing Google Ads campaigns to improve CTR and reduce cost per acquisition for an e-commerce client.", "category": "Marketing", "budget": 800.0, "currency": "USD", "status": "Open", "client_name": "Wanjiku Mwangi"},
    {"id": 3, "title": "Email Marketing Automation Setup", "description": "Set up an email marketing automation workflow using Mailchimp for a subscription-based service company.", "category": "Marketing", "budget": 350.0, "currency": "USD", "status": "In Progress", "client_name": "Peter Otieno"},
    {"id": 4, "title": "Customer Data Analysis Dashboard", "description": "Build an interactive dashboard to visualize customer purchase patterns and retention metrics using Python and Tableau.", "category": "Data", "budget": 1200.0, "currency": "USD", "status": "Open", "client_name": "Grace Ndung'u"},
    {"id": 5, "title": "Market Research Data Collection", "description": "Collect and clean market research data from multiple sources. Deliver a structured CSV dataset ready for analysis.", "category": "Data", "budget": 600.0, "currency": "USD", "status": "Open", "client_name": "Samuel Maina"},
    {"id": 6, "title": "Sales Forecasting Model Development", "description": "Develop a machine learning model to forecast monthly sales for a retail chain using historical transaction data.", "category": "Data", "budget": 2000.0, "currency": "USD", "status": "In Progress", "client_name": "Achieng Omondi"},
    {"id": 7, "title": "SQL Database Performance Audit", "description": "Perform a comprehensive audit of existing SQL queries and database schema, providing optimization recommendations for a fintech firm.", "category": "Data", "budget": 900.0, "currency": "USD", "status": "Open", "client_name": "Kevin Kimani"},
    {"id": 8, "title": "Business Strategy Consulting for Startup", "description": "Provide strategic consulting to a Nairobi-based health-tech startup including go-to-market strategy and competitive analysis.", "category": "Consulting", "budget": 2500.0, "currency": "USD", "status": "Open", "client_name": "Faith Wambui"},
    {"id": 9, "title": "Organizational Workflow Assessment", "description": "Assess current workflows and recommend process improvements to increase operational efficiency for a logistics company.", "category": "Consulting", "budget": 1800.0, "currency": "USD", "status": "Closed", "client_name": "Daniel Chege"},
    {"id": 10, "title": "Digital Transformation Roadmap Planning", "description": "Develop a 12-month digital transformation roadmap for a traditional retail business transitioning to e-commerce.", "category": "Consulting", "budget": 3000.0, "currency": "USD", "status": "Open", "client_name": "Nancy Wairimu"}
]


# ---------- Pydantic Models ----------

class GigCreate(BaseModel):
    title: str = Field(min_length=5, max_length=100)
    description: str = Field(min_length=20, max_length=500)
    category: str
    budget: float = Field(gt=0)
    client_name: str = Field(min_length=2, max_length=50)


class GigUpdate(BaseModel):
    budget: Optional[float] = Field(None, gt=0)
    status: Optional[str] = Field(None)


# ---------- API Endpoints ----------

@app.get("/")
def read_root():
    return {"message": "Welcome to the GigHub API", "admission": "C027-01-2425/2024"}


@app.get("/gigs")
def get_gigs(
    category: Optional[str] = Query(None),
    min_budget: Optional[float] = Query(None, gt=0),
    max_budget: Optional[float] = Query(None, gt=0)
):
    """
    Retrieve all gigs with optional filtering by category and min/max budget.
    """
    results = gigs_db

    if category:
        results = [g for g in results if g["category"].lower() == category.lower()]

    if min_budget is not None:
        results = [g for g in results if g["budget"] >= min_budget]

    if max_budget is not None:
        results = [g for g in results if g["budget"] <= max_budget]

    return results


@app.get("/gigs/search")
def search_gigs(q: str = Query(min_length=1)):
    """
    Search for gigs by title.
    """
    results = [g for g in gigs_db if q.lower() in g["title"].lower()]
    return results


@app.get("/gigs/{gig_id}")
def get_gig(gig_id: int):
    """
    Retrieve a single gig by its ID.
    """
    for gig in gigs_db:
        if gig["id"] == gig_id:
            return gig
    raise HTTPException(status_code=404, detail="Gig not found")


@app.post("/gigs")
def create_gig(gig: GigCreate):
    """
    Create a new gig listing.
    """
    categories = ["Marketing", "Data", "Consulting"]

    # Validate category
    if gig.category not in categories:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category. Must be one of: {', '.join(categories)}"
        )

    # Generate new ID
    new_id = max([g["id"] for g in gigs_db]) + 1 if gigs_db else 1

    new_gig = {
        "id": new_id,
        "title": gig.title,
        "description": gig.description,
        "category": gig.category,
        "budget": gig.budget,
        "currency": "USD",
        "status": "Open",
        "client_name": gig.client_name
    }

    gigs_db.append(new_gig)

    return {"message": "Gig created successfully", "gig": new_gig}


@app.put("/gigs/{gig_id}")
def update_gig(gig_id: int, gig_update: GigUpdate):
    """
    Update a gig's budget and/or status.
    """
    valid_statuses = ["Open", "In Progress", "Closed"]

    for index, gig in enumerate(gigs_db):
        if gig["id"] == gig_id:
            if gig_update.budget is not None:
                gigs_db[index]["budget"] = gig_update.budget
            if gig_update.status is not None:
                if gig_update.status not in valid_statuses:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
                    )
                gigs_db[index]["status"] = gig_update.status

            return {"message": "Gig updated successfully", "gig": gigs_db[index]}

    raise HTTPException(status_code=404, detail="Gig not found")


@app.delete("/gigs/{gig_id}")
def delete_gig(gig_id: int):
    """
    Delete a gig listing.
    """
    for index, gig in enumerate(gigs_db):
        if gig["id"] == gig_id:
            deleted_gig = gigs_db.pop(index)
            return {"message": "Gig deleted successfully", "gig": deleted_gig}

    raise HTTPException(status_code=404, detail="Gig not found")