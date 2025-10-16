from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models
from ..schemas import VideoCreate, VideoOut
from ..security import get_current_admin

router = APIRouter(prefix="/api", tags=["videos"]) 


@router.post("/upload_feed", response_model=VideoOut)
async def upload_feed(body: VideoCreate, db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    video = models.Video(camera_name=body.camera_name, feed_url=body.feed_url)
    db.add(video)
    db.commit()
    db.refresh(video)
    return video


@router.get("/videos", response_model=list[VideoOut])
async def list_videos(db: Session = Depends(get_db), current_admin = Depends(get_current_admin)):
    return db.query(models.Video).all()
