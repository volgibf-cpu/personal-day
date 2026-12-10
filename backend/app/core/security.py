import bcrypt
from authx import AuthX, AuthXConfig
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from .config import settings
from .db import get_db

auth = AuthX(config=AuthXConfig(JWT_SECRET_KEY=settings.secret_key, JWT_TOKEN_LOCATION=["headers"]))

def hash_pw(p: str) -> str:
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()

def check_pw(p: str, h: str) -> bool:
    return bcrypt.checkpw(p.encode(), h.encode())

def current_user(payload=Depends(auth.access_token_required), db: Session = Depends(get_db)):
    from ..models import User
    user = db.get(User, int(payload.sub))
    if not user:
        raise HTTPException(401, "Пользователь не найден")
    return user
