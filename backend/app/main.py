from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine

from app import models
from app.routers import (
    auth_routes,
    job_routes,
    recruiter_routes,
    resume_routes,
    candidate_routes,
    ranking_routes,
    export_routes,
    admin_routes,
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.API_VERSION,
    description="AI-powered resume screening and candidate ranking system for recruiters."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(job_routes.router)
app.include_router(recruiter_routes.router)
app.include_router(resume_routes.router)
app.include_router(candidate_routes.router)
app.include_router(ranking_routes.router)
app.include_router(export_routes.router)
app.include_router(admin_routes.router)


@app.get("/")
def root():
    return {
        "message": "Smart Talent Selection Engine API is running",
        "version": settings.API_VERSION
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Smart Talent Selection Engine Backend"
    }