from datetime import date, timedelta
from calendar import monthrange
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.security import current_user
from ..models import Habit, HabitLog
from ..schemas import HabitIn, LogIn

router = APIRouter(prefix="/api", tags=["habits"])

def own(db, u, hid):
    h = db.get(Habit, hid)
    if not h or h.user_id != u.id: raise HTTPException(404, "Привычка не найдена")
    return h

@router.get("/habits")
def habits(day: date, u=Depends(current_user), db: Session = Depends(get_db)):
    out = []
    for h in db.query(Habit).filter_by(user_id=u.id).order_by(Habit.id):
        days = {l.day for l in db.query(HabitLog).filter_by(habit_id=h.id)}
        streak, d = 0, day
        while d in days: streak, d = streak + 1, d - timedelta(days=1)
        out.append({"id": h.id, "title": h.title, "done": day in days, "streak": streak, "total": len(days),
                    "week": [(day - timedelta(days=i)) in days for i in range(6, -1, -1)],
                    "month": [(day - timedelta(days=i)) in days for i in range(29, -1, -1)]})
    return out

@router.post("/habits")
def add(h: HabitIn, u=Depends(current_user), db: Session = Depends(get_db)):
    db.add(Habit(user_id=u.id, title=h.title.strip())); db.commit(); return {"ok": True}

@router.delete("/habits/{hid}")
def delete(hid: int, u=Depends(current_user), db: Session = Depends(get_db)):
    h = own(db, u, hid)
    db.query(HabitLog).filter_by(habit_id=hid).delete(); db.delete(h); db.commit(); return {"ok": True}

@router.put("/habits/{hid}/log")
def log(hid: int, l: LogIn, u=Depends(current_user), db: Session = Depends(get_db)):
    own(db, u, hid)
    q = db.query(HabitLog).filter_by(habit_id=hid, day=l.day)
    if l.done and not q.first(): db.add(HabitLog(habit_id=hid, day=l.day))
    if not l.done: q.delete()
    db.commit(); return {"ok": True}

@router.get("/calendar")
def calendar(month: str, u=Depends(current_user), db: Session = Depends(get_db)):
    try: y, m = map(int, month.split("-")); start = date(y, m, 1)
    except Exception: raise HTTPException(422, "Формат месяца: ГГГГ-ММ")
    end = date(y, m, monthrange(y, m)[1])
    rows = (db.query(HabitLog.day, func.count()).join(Habit, Habit.id == HabitLog.habit_id)
            .filter(Habit.user_id == u.id, HabitLog.day.between(start, end)).group_by(HabitLog.day))
    total = db.query(Habit).filter_by(user_id=u.id).count()
    return {"total": total, "done": {d.isoformat(): n for d, n in rows}}
