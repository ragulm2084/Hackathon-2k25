from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import uuid4

from .. import models
from ..database import get_db
from ..schemas import LoginRequest, Token
from ..security import verify_password, get_password_hash, create_access_token, get_current_admin, decode_token, oauth2_scheme
from ..config import get_settings

router = APIRouter(prefix="/api", tags=["auth"])


@router.post("/login", response_model=Token)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    jti = uuid4().hex
    token = create_access_token(subject=user.email, jti=jti)
    return Token(access_token=token)


@router.post("/logout")
def logout(token: str = Depends(oauth2_scheme), current_admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    payload = decode_token(token)
    jti = payload.get("jti")
    if not jti:
        raise HTTPException(status_code=400, detail="Token missing jti")
    exists = db.query(models.RevokedToken).filter(models.RevokedToken.jti == str(jti)).first()
    if not exists:
        db.add(models.RevokedToken(jti=str(jti)))
        db.commit()
    return {"detail": "Logged out"}
