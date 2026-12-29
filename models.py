from sqlalchemy import Boolean, Float, Integer, String, ForeignKey, UniqueConstraint, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from datetime import datetime
from zoneinfo import ZoneInfo


def now_pl() -> datetime:
    return datetime.now(ZoneInfo("Europe/Warsaw")).replace(tzinfo=None)

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    activities: Mapped[list["Activity"]] = relationship(back_populates="organizer")
    role: Mapped[str] = mapped_column(String(20), default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    session_version: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(50))
    level: Mapped[str] = mapped_column(String(50))
    is_free: Mapped[bool] = mapped_column(Boolean, default=True)
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    place: Mapped[str] = mapped_column(String(200))
    starts_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    max_participants: Mapped[int] = mapped_column(Integer, default=10, server_default="10")
    is_cancelled: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    participations: Mapped[list["Participation"]] = relationship(back_populates="activity")
    organizer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    organizer: Mapped["User | None"] = relationship(back_populates="activities")

class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(50))
    ip: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class Participation(Base):
    __tablename__ = "participations"
    __table_args__ = (UniqueConstraint("activity_id", "user_id"),)  # bez podwójnych zapisów

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    activity_id: Mapped[int] = mapped_column(ForeignKey("activities.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    activity: Mapped["Activity"] = relationship(back_populates="participations")