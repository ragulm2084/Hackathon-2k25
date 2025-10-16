from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models
from ..schemas import NotificationCreate, NotificationOut
from ..security import get_current_admin
from ..services.notifications import send_email

router = APIRouter(prefix="/api", tags=["notify"]) 


@router.post("/notify", response_model=NotificationOut)
async def notify(body: NotificationCreate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    notification = models.Notification(alert_id=body.alert_id, recipient=body.recipient, message=body.message or "")
    # Attempt email send if SMTP configured
    ok = send_email(body.recipient, "Safety Alert", body.message or "")
    notification.status = "sent" if ok else "pending"
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification
