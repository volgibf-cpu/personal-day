from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.security import current_user
from ..schemas import ProfileIn
from ..services.zodiac import zodiac, age
from ..services.news import TOPICS

router = APIRouter(prefix="/api", tags=["profile"])

def view(u):
    return {"username": u.username, "display_name": u.display_name, "birth_date": u.birth_date,
            "interests": [i for i in u.interests.split(",") if i], "topics": TOPICS,
            "age": age(u.birth_date) if u.birth_date else None, "sign": zodiac(u.birth_date) if u.birth_date else None}

@router.get("/profile")
def get_profile(u=Depends(current_user)):
    return view(u)

@router.put("/profile")
def put_profile(p: ProfileIn, u=Depends(current_user), db: Session = Depends(get_db)):
    u.display_name, u.birth_date, u.interests = p.display_name or u.username, p.birth_date, ",".join(dict.fromkeys(p.interests))
    db.commit()
    return view(u)
