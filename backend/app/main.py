from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db.db import Base, engine

import os

import logging
logging.basicConfig(level=logging.ERROR)

# Create all DB tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Mock Interview Agent",
    description="Backend API for intelligent mock interview system",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# In-memory dummy store
# -----------------------------
# session_counter: Dict[str, int] = {}
# Make sure uploads folder exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

# Routes
from app.routes import upload, start, answer, interview, evaluate, roadmap, sde_interview
app.include_router(upload.router)
app.include_router(start.router)
app.include_router(answer.router)
app.include_router(interview.router)
app.include_router(sde_interview.router)
app.include_router(evaluate.router)
app.include_router(roadmap.router)

# Health Check
@app.get("/api/health")
def health():
    return {"status": "OK", "message": "Connection Established"}

