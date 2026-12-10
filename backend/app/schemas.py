from datetime import date
from pydantic import BaseModel, Field, field_validator
from .services.news import TOPICS

class Creds(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=6, max_length=72)

class RegisterIn(Creds):
    display_name: str = Field(default="", max_length=60)
    birth_date: date | None = None

    @field_validator("password")
    @classmethod
    def pw_bytes(cls, v):
        if len(v.encode()) > 72: raise ValueError("Пароль слишком длинный (до 72 байт)")
        return v

    @field_validator("birth_date")
    @classmethod
    def valid_birth(cls, v):
        if v is None: return v
        if v > date.today(): raise ValueError("Дата рождения не может быть в будущем")
        if v.year < 1900: raise ValueError("Дата рождения раньше 1900 года")
        return v

class ProfileIn(BaseModel):
    display_name: str = Field(default="", max_length=60)
    birth_date: date
    interests: list[str] = []

    @field_validator("birth_date")
    @classmethod
    def valid_birth(cls, v):
        if v > date.today(): raise ValueError("Дата рождения не может быть в будущем")
        if v.year < 1900: raise ValueError("Дата рождения раньше 1900 года")
        return v

    @field_validator("interests")
    @classmethod
    def valid_interests(cls, v):
        bad = [i for i in v if i not in TOPICS]
        if bad: raise ValueError(f"Неизвестные интересы: {bad}")
        return v

class HabitIn(BaseModel):
    title: str = Field(min_length=1, max_length=80)

class LogIn(BaseModel):
    day: date
    done: bool

class DayIn(BaseModel):
    day: date

class FeedbackIn(BaseModel):
    url: str
    title: str
    topic: str
    source: str
    value: int = Field(ge=-1, le=1)
