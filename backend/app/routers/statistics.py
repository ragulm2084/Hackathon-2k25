from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models
from ..schemas import StatisticsOut
from datetime import date
from ..security import get_current_admin

router = APIRouter(prefix="/api", tags=["statistics"]) 


@router.get("/get_statistics", response_model=list[StatisticsOut])
async def get_statistics(days: int = 7, db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    rows = db.query(models.Analytics).order_by(models.Analytics.date.desc()).limit(days).all()
    return list(reversed(rows))
