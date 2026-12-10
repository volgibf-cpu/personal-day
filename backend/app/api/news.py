from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.security import current_user
from ..models import Adapt, Feedback
from ..schemas import FeedbackIn
from ..services import news as N
from ..services.zodiac import age

router = APIRouter(prefix="/api/news", tags=["news"])

def adj(db, u, kind):
    return {a.key: a.value for a in db.query(Adapt).filter_by(user_id=u.id, kind=kind)}

def bump(db, u, kind, key, delta):
    a = db.query(Adapt).filter_by(user_id=u.id, kind=kind, key=key).first()
    if not a: a = Adapt(user_id=u.id, kind=kind, key=key, value=0.0); db.add(a)
    lo, hi = N.INITIAL["clamp"]
    a.value = max(lo, min(hi, (a.value or 0) + delta))

def deltas(v):
    I = N.INITIAL
    return (I["like_topic"], I["like_source"]) if v > 0 else (I["dislike_topic"], I["dislike_source"])

@router.get("")
def feed(u=Depends(current_user), db: Session = Depends(get_db)):
    interests = [i for i in u.interests.split(",") if i]
    if not interests: return {"items": [], "errors": [], "empty": "no_interests"}
    items, errors = [], []
    for t in interests:
        try: items += N.fetch_topic(t)
        except N.NewsUnavailable: errors.append(t)
    fb = db.query(Feedback).filter_by(user_id=u.id).all()
    marks = {f.url: f.value for f in fb}
    hidden = {f.url for f in fb if f.value < 0}
    ranked = N.rank(items, interests, age(u.birth_date) if u.birth_date else None, adj(db, u, "topic"), adj(db, u, "source"), hidden)
    for r in ranked: r["mark"] = marks.get(r["url"], 0)
    return {"items": ranked[:20], "errors": errors, "hidden": len(hidden)}

@router.post("/feedback")
def feedback(f: FeedbackIn, u=Depends(current_user), db: Session = Depends(get_db)):
    old = db.query(Feedback).filter_by(user_id=u.id, url=f.url).first()
    if old:  # отменяем прошлое влияние оценки
        dt, ds = deltas(old.value); bump(db, u, "topic", old.topic, -dt); bump(db, u, "source", old.source, -ds)
        db.delete(old); db.flush()
    if not old or old.value != f.value:  # повторное нажатие снимает оценку
        dt, ds = deltas(f.value)
        bump(db, u, "topic", f.topic, dt); bump(db, u, "source", f.source, ds)
        db.add(Feedback(user_id=u.id, url=f.url, title=f.title, topic=f.topic, source=f.source, value=f.value))
    db.commit(); return {"ok": True}

@router.get("/adaptation")
def adaptation(u=Depends(current_user), db: Session = Depends(get_db)):
    return {"initial": {k: v for k, v in N.INITIAL.items()}, "topics": adj(db, u, "topic"), "sources": adj(db, u, "source"),
            "feedback": [{"title": f.title, "value": f.value, "topic": f.topic} for f in db.query(Feedback).filter_by(user_id=u.id)]}

@router.delete("/adaptation")
def reset(u=Depends(current_user), db: Session = Depends(get_db)):
    db.query(Adapt).filter_by(user_id=u.id).delete(); db.query(Feedback).filter_by(user_id=u.id).delete(); db.commit()
    return {"ok": True}
