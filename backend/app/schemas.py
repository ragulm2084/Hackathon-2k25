from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True


class VideoCreate(BaseModel):
    camera_name: str
    feed_url: Optional[str] = None


class VideoOut(BaseModel):
    id: int
    camera_name: str
    feed_url: Optional[str]
    status: str

    class Config:
        from_attributes = True


class AlertOut(BaseModel):
    id: int
    type: str
    timestamp: datetime
    camera_id: Optional[int]
    location: Optional[str]
    confidence: Optional[float]
    image_path: Optional[str]
    severity: str

    class Config:
        from_attributes = True


class AlertsPage(BaseModel):
    items: List[AlertOut]
    total: int


class StatisticsOut(BaseModel):
    date: date
    total_detections: int
    ppe_violations: int
    unsafe_actions: int


class NotificationCreate(BaseModel):
    alert_id: Optional[int] = None
    recipient: EmailStr
    message: Optional[str] = None


class NotificationOut(BaseModel):
    id: int
    alert_id: Optional[int]
    recipient: EmailStr
    status: str
    message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
