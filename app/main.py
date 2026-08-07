from fastapi import FastAPI

from .database import Base, engine
from .routes import auth, expenses
from . import models

app = FastAPI(title="Personal Expense Tracker & Analytics API")

app.include_router(auth.router)
app.include_router(expenses.router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "Expense Tracker API is running"}