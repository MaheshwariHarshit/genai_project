# FILE: src/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Add the current directory to sys.path to allow imports from 'app'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.db.session import engine
from app.db.base import Base
from app.core.scheduler import start_scheduler
from app.api import auth, manager, employee, ai, calibration

Base.metadata.create_all(bind=engine)

app = FastAPI(title="GenAI Manager Backend (Enhanced)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(manager.router, prefix="/api/manager", tags=["manager"])
app.include_router(employee.router, prefix="/api/employee", tags=["employee"])
app.include_router(ai.router, prefix="/api/ai", tags=["ai"])
app.include_router(calibration.router, prefix="/api/calibration", tags=["calibration"])

start_scheduler()

@app.get("/")
def root():
    return {"service": "GenAI Manager Backend", "status": "ok", "spec": settings.HACKATHON_PDF}
