from sqlalchemy import Boolean, Float, Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    activities: Mapped[list["Activity"]] = relationship(back_populates="organizer")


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

    organizer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    organizer: Mapped["User | None"] = relationship(back_populates="activities")
