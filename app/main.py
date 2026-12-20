
from fastapi import FastAPI

from app.core.database import Base, engine
from app.services.borrower import Borrower
from app.api.borrowers import router as borrowers_router

app = FastAPI(
    title="FinTech Caching Layer",
    description="Micro-lending API with Redis caching and MySQL",
    version="1.0.0"
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "FinTech Caching Layer API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


app.include_router(borrowers_router)
