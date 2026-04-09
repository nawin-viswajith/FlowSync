from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class GoalProfile(Base):
    __tablename__ = "goal_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    user_name: Mapped[str] = mapped_column(String(100), default="FlowSync User")
    primary_goal: Mapped[str] = mapped_column(String(255), default="Fat loss + posture consistency")
    height_cm: Mapped[int] = mapped_column(Integer, default=183)
    target_weight_kg: Mapped[float] = mapped_column(Float, default=88.0)
    calorie_budget: Mapped[int] = mapped_column(Integer, default=2200)
    water_target_ml: Mapped[int] = mapped_column(Integer, default=3200)
    office_start: Mapped[str] = mapped_column(String(5), default="10:30")
    office_end: Mapped[str] = mapped_column(String(5), default="20:30")
    reminder_interval_minutes: Mapped[int] = mapped_column(Integer, default=60)
    safety_notes: Mapped[str] = mapped_column(
        Text,
        default="This app offers coaching support only and is not a medical device.",
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)


class PostureCheckin(Base):
    __tablename__ = "posture_checkins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
    glute_squeeze_done: Mapped[bool] = mapped_column(Boolean, default=True)
    shoulder_reset_done: Mapped[bool] = mapped_column(Boolean, default=True)
    core_brace_done: Mapped[bool] = mapped_column(Boolean, default=True)
    water_ml: Mapped[int] = mapped_column(Integer, default=250)
    pain_level: Mapped[int] = mapped_column(Integer, default=2)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class FoodLog(Base):
    __tablename__ = "food_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
    meal_name: Mapped[str] = mapped_column(String(255))
    weight_grams: Mapped[int] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    calories_estimate: Mapped[float] = mapped_column(Float, default=0)
    protein_estimate: Mapped[float] = mapped_column(Float, default=0)
    confidence: Mapped[str] = mapped_column(String(32), default="low")
    ai_provider: Mapped[str] = mapped_column(String(32), default="heuristic")
    ai_summary: Mapped[str] = mapped_column(
        Text,
        default="Estimate generated locally. Add an API key for richer meal coaching.",
    )


class BiometricLog(Base):
    __tablename__ = "biometric_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
    weight_kg: Mapped[float] = mapped_column(Float)
    body_fat_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    muscle_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    bone_mass_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class RoutineLog(Base):
    __tablename__ = "routine_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True)
    category: Mapped[str] = mapped_column(String(64))
    routine_name: Mapped[str] = mapped_column(String(255))
    completed: Mapped[bool] = mapped_column(Boolean, default=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
