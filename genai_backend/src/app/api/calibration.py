# FILE: src/app/api/calibration.py
from fastapi import APIRouter
from app.services.calibration import compute_manager_calibration
from app.core.config import settings

router = APIRouter()

@router.get('/{manager_id}/overview')
def manager_calibration(manager_id: str):
    # returns calibration metrics, manager comparison and recommended actions
    res = compute_manager_calibration(manager_id)
    return res
