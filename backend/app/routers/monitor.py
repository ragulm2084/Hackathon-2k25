from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models
from ..security import decode_token
from ..services.detection import StreamWithDetections
from ..websocket_manager import manager
from datetime import datetime, date

router = APIRouter(prefix="/api", tags=["monitor"]) 


def mjpeg_generator(source: str | None, db: Session, camera_id: int | None):
    stream = StreamWithDetections(source)
    last_recorded_snapshot: set[str] = set()
    try:
        while True:
            try:
                frame_bytes = next(stream)
            except StopIteration:
                break
            # Persist alerts and broadcast on red severity
            if stream.last_snapshot_path and stream.last_snapshot_path not in last_recorded_snapshot:
                # choose first red detection
                red = next((d for d in (stream.last_detections or []) if d.severity == "red"), None)
                if red:
                    alert = models.Alert(
                        type=red.label,
                        timestamp=datetime.utcnow(),
                        camera_id=camera_id,
                        location=None,
                        confidence=red.confidence,
                        image_path=stream.last_snapshot_path,
                        severity="red",
                    )
                    db.add(alert)
                    # update analytics for today
                    today = date.today()
                    analytics = db.query(models.Analytics).filter(models.Analytics.date == today).first()
                    if not analytics:
                        analytics = models.Analytics(date=today)
                        db.add(analytics)
                    analytics.total_detections += 1
                    analytics.ppe_violations += 1 if "ppe" in red.label or "helmet" in red.label else 0
                    analytics.unsafe_actions += 1 if "unsafe" in red.label else 0
                    db.commit()
                    db.refresh(alert)
                    last_recorded_snapshot.add(stream.last_snapshot_path)
                    # broadcast
                    try:
                        import anyio
                        payload = {
                            "event": "alert",
                            "data": {
                                "id": alert.id,
                                "type": alert.type,
                                "timestamp": alert.timestamp,
                                "camera_id": alert.camera_id,
                                "confidence": alert.confidence,
                                "image_path": alert.image_path,
                                "severity": alert.severity,
                            },
                        }
                        anyio.from_thread.run(manager.broadcast_json, payload)
                    except Exception:
                        pass
            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")
    finally:
        stream.release()


@router.get("/live_monitor")
async def live_monitor(camera_id: int | None = None, token: str | None = None, Authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    # Authenticate either via Bearer header or token query param
    jwt_token: str | None = None
    if Authorization and Authorization.lower().startswith("bearer "):
        jwt_token = Authorization.split(" ", 1)[1]
    elif token:
        jwt_token = token
    if not jwt_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")

    try:
        payload = decode_token(jwt_token)
        jti = payload.get("jti")
        revoked = db.query(models.RevokedToken).filter(models.RevokedToken.jti == str(jti)).first()
        if revoked:
            raise HTTPException(status_code=401, detail="Token revoked")
        email = payload.get("sub")
        user = db.query(models.User).filter(models.User.email == email).first()
        if not user or user.role != "admin":
            raise HTTPException(status_code=403, detail="Admin required")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    source: str | None = None
    if camera_id is not None:
        cam = db.query(models.Video).filter(models.Video.id == camera_id).first()
        if cam:
            source = cam.feed_url
    return StreamingResponse(mjpeg_generator(source, db, camera_id), media_type="multipart/x-mixed-replace; boundary=frame")
