from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Boolean, UniqueConstraint, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    role = Column(String(50), nullable=False, default="admin")
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    camera_name = Column(String(100), nullable=False)
    feed_url = Column(String(512), nullable=True)  # None or empty implies webcam 0
    status = Column(String(50), nullable=False, default="active")

    alerts = relationship("Alert", back_populates="video")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(100), nullable=False)  # e.g., ppe_violation, unsafe_action
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    camera_id = Column(Integer, ForeignKey("videos.id"), nullable=True)
    location = Column(String(255), nullable=True)
    confidence = Column(Float, nullable=True)
    image_path = Column(String(512), nullable=True)
    severity = Column(String(20), nullable=False, default="yellow")  # red/yellow/green

    video = relationship("Video", back_populates="alerts")
    notifications = relationship("Notification", back_populates="alert")


class Analytics(Base):
    __tablename__ = "analytics"
    __table_args__ = (UniqueConstraint("date", name="uq_analytics_date"),)

    id = Column(Integer, primary_key=True)
    date = Column(Date, nullable=False, default=date.today)
    total_detections = Column(Integer, default=0, nullable=False)
    ppe_violations = Column(Integer, default=0, nullable=False)
    unsafe_actions = Column(Integer, default=0, nullable=False)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=True)
    recipient = Column(String(255), nullable=False)
    status = Column(String(50), nullable=False, default="pending")  # pending/sent/failed
    message = Column(String(1000), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    alert = relationship("Alert", back_populates="notifications")


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String(255), unique=True, nullable=False)
    revoked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
