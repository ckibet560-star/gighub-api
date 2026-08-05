from fastapi import FastAPI

from database.database import create_db_and_tables

# Import the models so SQLModel knows about them
from models import Company, Product, Gig

app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.get("/")
def home():
    return {"message": "Lab 6 is working!"}