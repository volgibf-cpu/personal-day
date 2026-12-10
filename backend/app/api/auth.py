from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.security import auth, hash_pw, check_pw
from ..models import User
from ..schemas import Creds, RegisterIn

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register")
def register(c: RegisterIn, db: Session = Depends(get_db)):
    name = c.username.strip().lower()
    if db.query(User).filter_by(username=name).first():
        raise HTTPException(409, "Это имя уже занято")
    u = User(username=name, password_hash=hash_pw(c.password), display_name=c.display_name.strip() or c.username,
             birth_date=c.birth_date)
    db.add(u); db.commit()
    return {"token": auth.create_access_token(uid=str(u.id))}

@router.post("/login")
def login(c: Creds, db: Session = Depends(get_db)):
    u = db.query(User).filter_by(username=c.username.strip().lower()).first()
    if not u or not check_pw(c.password, u.password_hash):
        raise HTTPException(401, "Неверное имя или пароль")
    return {"token": auth.create_access_token(uid=str(u.id))}
