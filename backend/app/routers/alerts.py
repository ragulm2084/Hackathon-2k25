from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models
from ..schemas import AlertsPage
from ..security import get_current_admin

router = APIRouter(prefix="/api", tags=["alerts"]) 


@router.get("/get_alerts", response_model=AlertsPage)
async def get_alerts(page: int = 1, page_size: int = 20, db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    q = db.query(models.Alert).order_by(models.Alert.timestamp.desc())
    total = q.count()
    items = q.offset((page-1)*page_size).limit(page_size).all()
    return AlertsPage(items=items, total=total)
