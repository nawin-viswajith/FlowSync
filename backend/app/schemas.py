from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class GoalProfileUpdate(BaseModel):
    user_name: str = Field(min_length=1, max_length=100)
    primary_goal: str = Field(min_length=1, max_length=255)
    height_cm: int = Field(ge=100, le=250)
    target_weight_kg: float = Field(ge=30, le=300)
    calorie_budget: int = Field(ge=1000, le=6000)
    water_target_ml: int = Field(ge=500, le=10000)
    office_start: str = Field(pattern=r"^\d{2}:\d{2}$")
    office_end: str = Field(pattern=r"^\d{2}:\d{2}$")
    reminder_interval_minutes: int = Field(ge=15, le=240)
    safety_notes: str = Field(min_length=10, max_length=1000)


class GoalProfileRead(GoalProfileUpdate, ORMModel):
    id: int
    created_at: datetime
    updated_at: datetime


class PostureCheckinCreate(BaseModel):
    glute_squeeze_done: bool = True
    shoulder_reset_done: bool = True
    core_brace_done: bool = True
    water_ml: int = Field(default=250, ge=0, le=2000)
    pain_level: int = Field(default=2, ge=0, le=10)
    notes: str | None = Field(default=None, max_length=1000)


class PostureCheckinRead(PostureCheckinCreate, ORMModel):
    id: int
    logged_at: datetime


class FoodLogRead(ORMModel):
    id: int
    created_at: datetime
    meal_name: str
    weight_grams: int
    notes: str | None
    photo_path: str | None
    calories_estimate: float
    protein_estimate: float
    confidence: str
    ai_provider: str
    ai_summary: str


class BiometricLogCreate(BaseModel):
    weight_kg: float = Field(ge=20, le=400)
    body_fat_pct: float | None = Field(default=None, ge=0, le=100)
    muscle_mass_kg: float | None = Field(default=None, ge=0, le=200)
    bone_mass_kg: float | None = Field(default=None, ge=0, le=50)
    notes: str | None = Field(default=None, max_length=1000)


class BiometricLogRead(BiometricLogCreate, ORMModel):
    id: int
    logged_at: datetime


class RoutineLogCreate(BaseModel):
    category: str = Field(min_length=2, max_length=64)
    routine_name: str = Field(min_length=2, max_length=255)
    completed: bool = True
    notes: str | None = Field(default=None, max_length=1000)


class RoutineLogRead(RoutineLogCreate, ORMModel):
    id: int
    logged_at: datetime


class CoachBriefResponse(BaseModel):
    provider: str
    summary: str
    disclaimer: str
    memory_hits: list[str] = Field(default_factory=list)


class DashboardToday(BaseModel):
    calories_consumed: float
    calorie_budget: int
    protein_estimate_g: float
    water_consumed_ml: int
    water_target_ml: int
    posture_resets: int
    routines_completed: int
    average_pain_level: float | None
    reminder_interval_minutes: int
    reminder_window: str


class DashboardResponse(BaseModel):
    profile: GoalProfileRead
    today: DashboardToday
    latest_biometrics: BiometricLogRead | None
    recent_food_logs: list[FoodLogRead]
    recent_routines: list[RoutineLogRead]
    recent_posture_logs: list[PostureCheckinRead]
    coach_brief: CoachBriefResponse
    provider_status: dict[str, Any]
