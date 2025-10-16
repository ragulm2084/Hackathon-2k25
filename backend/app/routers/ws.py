from __future__ import annotations
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..security import decode_token
from .. import models
from ..websocket_manager import manager

router = APIRouter(tags=["ws"])  # no prefix for ws


@router.websocket("/ws/alerts")
async def ws_alerts(websocket: WebSocket, token: str | None = None, db: Session = Depends(get_db)):
    if not token:
        await websocket.close(code=4401)
        return
    try:
        payload = decode_token(token)
        jti = payload.get("jti")
        revoked = db.query(models.RevokedToken).filter(models.RevokedToken.jti == str(jti)).first()
        if revoked:
            await websocket.close(code=4401)
            return
        email = payload.get("sub")
        user = db.query(models.User).filter(models.User.email == email).first()
        if not user or user.role != "admin":
            await websocket.close(code=4403)
            return
    except HTTPException:
        await websocket.close(code=4401)
        return

    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive; ignore incoming messages
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception:
        await manager.disconnect(websocket)
        try:
            await websocket.close()
        except Exception:
            pass
