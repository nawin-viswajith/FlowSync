from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, engine, get_db
from .models import BiometricLog, FoodLog, GoalProfile, PostureCheckin, RoutineLog
from .schemas import (
    BiometricLogCreate,
    BiometricLogRead,
    DashboardResponse,
    FoodLogRead,
    GoalProfileRead,
    GoalProfileUpdate,
    PostureCheckinCreate,
    PostureCheckinRead,
    RoutineLogCreate,
    RoutineLogRead,
)
from .services.ai import HealthAIService
from .services.dashboard import build_dashboard, get_or_create_goal_profile, serialize_goal_profile
from .services.memory import MemoryStore


Base.metadata.create_all(bind=engine)
memory_store = MemoryStore()
ai_service = HealthAIService()

app = FastAPI(title=settings.app_name, version=settings.app_version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, object]:
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "providers": ai_service.provider_status(),
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/api/goals", response_model=GoalProfileRead)
def read_goals(db: Session = Depends(get_db)) -> GoalProfile:
    return get_or_create_goal_profile(db)


@app.put("/api/goals", response_model=GoalProfileRead)
def update_goals(payload: GoalProfileUpdate, db: Session = Depends(get_db)) -> GoalProfile:
    profile = get_or_create_goal_profile(db)
    for field, value in payload.model_dump().items():
        setattr(profile, field, value)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@app.get("/api/dashboard", response_model=DashboardResponse)
def read_dashboard(db: Session = Depends(get_db)) -> DashboardResponse:
    return build_dashboard(db, ai_service, memory_store)


@app.get("/api/posture-checkins", response_model=list[PostureCheckinRead])
def list_posture_checkins(db: Session = Depends(get_db)) -> list[PostureCheckin]:
    return list(db.scalars(select(PostureCheckin).order_by(PostureCheckin.logged_at.desc()).limit(20)))


@app.post("/api/posture-checkins", response_model=PostureCheckinRead)
def create_posture_checkin(
    payload: PostureCheckinCreate,
    db: Session = Depends(get_db),
) -> PostureCheckin:
    entry = PostureCheckin(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@app.get("/api/food-logs", response_model=list[FoodLogRead])
def list_food_logs(db: Session = Depends(get_db)) -> list[FoodLog]:
    return list(db.scalars(select(FoodLog).order_by(FoodLog.created_at.desc()).limit(20)))


@app.post("/api/food-logs", response_model=FoodLogRead)
async def create_food_log(
    meal_name: str = Form(...),
    weight_grams: int = Form(...),
    notes: str | None = Form(default=None),
    photo: UploadFile | None = File(default=None),
    db: Session = Depends(get_db),
) -> FoodLog:
    if weight_grams <= 0:
        raise HTTPException(status_code=400, detail="weight_grams must be greater than zero")

    photo_path: str | None = None
    photo_bytes: bytes | None = None
    photo_mime_type: str | None = None

    if photo is not None:
        photo_bytes = await photo.read()
        photo_mime_type = photo.content_type
        extension = Path(photo.filename or "upload.jpg").suffix or ".jpg"
        filename = f"{uuid4().hex}{extension}"
        file_path = settings.upload_dir / filename
        file_path.write_bytes(photo_bytes)
        photo_path = str(file_path)

    insight = ai_service.analyze_food(
        meal_name=meal_name,
        weight_grams=weight_grams,
        notes=notes,
        image_bytes=photo_bytes,
        image_mime_type=photo_mime_type,
    )
    entry = FoodLog(
        meal_name=meal_name,
        weight_grams=weight_grams,
        notes=notes,
        photo_path=photo_path,
        calories_estimate=insight.calories_estimate,
        protein_estimate=insight.protein_estimate,
        confidence=insight.confidence,
        ai_provider=insight.provider,
        ai_summary=insight.summary,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    memory_store.remember(
        "meal_memory",
        item_id=f"meal-{entry.id}",
        document=(
            f"{entry.meal_name} at {entry.weight_grams}g. "
            f"{entry.calories_estimate} kcal and {entry.protein_estimate}g protein. "
            f"{entry.ai_summary}"
        ),
        metadata={
            "meal_name": entry.meal_name,
            "provider": entry.ai_provider,
            "timestamp": entry.created_at.isoformat(),
        },
    )
    return entry


@app.get("/api/biometrics", response_model=list[BiometricLogRead])
def list_biometrics(db: Session = Depends(get_db)) -> list[BiometricLog]:
    return list(db.scalars(select(BiometricLog).order_by(BiometricLog.logged_at.desc()).limit(20)))


@app.post("/api/biometrics", response_model=BiometricLogRead)
def create_biometric_log(
    payload: BiometricLogCreate,
    db: Session = Depends(get_db),
) -> BiometricLog:
    entry = BiometricLog(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)

    memory_store.remember(
        "biometric_memory",
        item_id=f"biometric-{entry.id}",
        document=(
            f"Weight {entry.weight_kg} kg. "
            f"Body fat {entry.body_fat_pct}. "
            f"Muscle mass {entry.muscle_mass_kg}. "
            f"Notes: {entry.notes or 'none'}."
        ),
        metadata={
            "weight_kg": entry.weight_kg,
            "timestamp": entry.logged_at.isoformat(),
        },
    )
    return entry


@app.get("/api/routines", response_model=list[RoutineLogRead])
def list_routines(db: Session = Depends(get_db)) -> list[RoutineLog]:
    return list(db.scalars(select(RoutineLog).order_by(RoutineLog.logged_at.desc()).limit(20)))


@app.post("/api/routines", response_model=RoutineLogRead)
def create_routine_log(
    payload: RoutineLogCreate,
    db: Session = Depends(get_db),
) -> RoutineLog:
    entry = RoutineLog(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)

    memory_store.remember(
        "routine_memory",
        item_id=f"routine-{entry.id}",
        document=(
            f"Routine {entry.routine_name} in category {entry.category}. "
            f"Completed={entry.completed}. Notes: {entry.notes or 'none'}."
        ),
        metadata={
            "category": entry.category,
            "completed": int(entry.completed),
            "timestamp": entry.logged_at.isoformat(),
        },
    )
    return entry


@app.get("/api/coach/brief")
def read_coach_brief(db: Session = Depends(get_db)) -> dict[str, object]:
    dashboard = build_dashboard(db, ai_service, memory_store)
    return dashboard.coach_brief.model_dump()


@app.get("/api/bootstrap")
def bootstrap(db: Session = Depends(get_db)) -> dict[str, object]:
    profile = get_or_create_goal_profile(db)
    return {
        "profile": serialize_goal_profile(profile),
        "providers": ai_service.provider_status(),
        "message": "FlowSync backend is ready.",
    }
