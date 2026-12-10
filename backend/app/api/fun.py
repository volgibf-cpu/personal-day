import random
from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.security import current_user
from ..models import Draw
from ..schemas import DayIn
from ..services import fun
from ..services.zodiac import zodiac

router = APIRouter(prefix="/api", tags=["fun"])
NOTE = "Развлекательный контент: не прогноз и не совет."

@router.get("/day")
def day(day: date, u=Depends(current_user), db: Session = Depends(get_db)):
    h = fun.horoscope(zodiac(u.birth_date), day) if u.birth_date else None
    card = db.query(Draw).filter_by(user_id=u.id, day=day, kind="tarot").first()
    dice = db.query(Draw).filter_by(user_id=u.id, day=day, kind="dice").order_by(Draw.id.desc()).limit(8)
    return {"note": NOTE, "horoscope": h, "dice": [d.result for d in dice],
            "tarot": card and {"name": card.result, "meaning": fun.TAROT[card.result]}}

@router.post("/tarot")
def tarot(d: DayIn, u=Depends(current_user), db: Session = Depends(get_db)):
    c = db.query(Draw).filter_by(user_id=u.id, day=d.day, kind="tarot").first()
    fresh = c is None
    if fresh:  # правило: одна карта на день, повторный клик показывает ту же карту
        c = Draw(user_id=u.id, day=d.day, kind="tarot", result=fun.pick_card(u.id, d.day)); db.add(c); db.commit()
    return {"name": c.result, "meaning": fun.TAROT[c.result], "fresh": fresh}

@router.post("/dice")
def dice(d: DayIn, u=Depends(current_user), db: Session = Depends(get_db)):
    r = str(random.randint(1, 6))  # правило: бросать можно сколько угодно, история дня сохраняется
    db.add(Draw(user_id=u.id, day=d.day, kind="dice", result=r)); db.commit()
    return {"result": r}
