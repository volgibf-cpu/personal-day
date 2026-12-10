from datetime import date, datetime
from sqlalchemy import ForeignKey, String, UniqueConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column
from .core.db import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    display_name: Mapped[str] = mapped_column(String(60), default="")
    birth_date: Mapped[date | None] = mapped_column(nullable=True)
    interests: Mapped[str] = mapped_column(Text, default="")  # через запятую
    def __str__(self): return self.username

class Habit(Base):
    __tablename__ = "habits"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(80))
    def __str__(self): return self.title

class HabitLog(Base):
    __tablename__ = "habit_logs"
    __table_args__ = (UniqueConstraint("habit_id", "day"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    habit_id: Mapped[int] = mapped_column(ForeignKey("habits.id", ondelete="CASCADE"))
    day: Mapped[date]

class Draw(Base):  # карты Таро и броски кубика
    __tablename__ = "draws"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    day: Mapped[date]
    kind: Mapped[str] = mapped_column(String(10))
    result: Mapped[str] = mapped_column(String(80))
    created: Mapped[datetime] = mapped_column(default=datetime.utcnow)

class Feedback(Base):  # «интересно / не интересно»
    __tablename__ = "feedback"
    __table_args__ = (UniqueConstraint("user_id", "url"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    url: Mapped[str] = mapped_column(String(600))
    title: Mapped[str] = mapped_column(String(300))
    topic: Mapped[str] = mapped_column(String(40))
    source: Mapped[str] = mapped_column(String(100))
    value: Mapped[int]

class Adapt(Base):  # выученные поправки к весам
    __tablename__ = "adapt"
    __table_args__ = (UniqueConstraint("user_id", "kind", "key"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    kind: Mapped[str] = mapped_column(String(10))  # topic | source
    key: Mapped[str] = mapped_column(String(100))
    value: Mapped[float] = mapped_column(default=0.0)
