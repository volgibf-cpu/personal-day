from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqladmin import Admin, ModelView
from .core.db import Base, engine
from .models import User, Habit, Feedback, Adapt
from .core.security import auth as authx
from .core.db import SessionLocal
from .api import auth, profile, habits, fun, news

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
(BASE_DIR.parent / "data").mkdir(exist_ok=True)
Base.metadata.create_all(engine)
app = FastAPI(title="Личный кабинет: календарь и новости")
authx.handle_errors(app)  # без этого неверный токен даёт 500 вместо 401
for r in (auth, profile, habits, fun, news):
    app.include_router(r.router)

@app.get("/api/health", tags=["debug"])
def health():  # быстрая проверка: куда пишется база и сколько в ней записей
    with SessionLocal() as db:
        return {"db": engine.url.render_as_string(hide_password=True),
                "users": db.query(User).count(), "habits": db.query(Habit).count(),
                "feedback": db.query(Feedback).count()}

class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username, User.birth_date, User.interests]
    form_excluded_columns = [User.password_hash]
class HabitAdmin(ModelView, model=Habit): column_list = [Habit.id, Habit.user_id, Habit.title]
class FeedbackAdmin(ModelView, model=Feedback): column_list = [Feedback.user_id, Feedback.title, Feedback.value]
class AdaptAdmin(ModelView, model=Adapt): column_list = [Adapt.user_id, Adapt.kind, Adapt.key, Adapt.value]
admin = Admin(app, engine)  # Без авторизации: только для локальной проверки
for v in (UserAdmin, HabitAdmin, FeedbackAdmin, AdaptAdmin): admin.add_view(v)

app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
