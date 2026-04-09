from __future__ import annotations

from datetime import date, datetime, time
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..models import BiometricLog, FoodLog, GoalProfile, PostureCheckin, RoutineLog
from ..schemas import CoachBriefResponse, DashboardResponse, DashboardToday
from .ai import HealthAIService
from .memory import MemoryStore


def get_or_create_goal_profile(db: Session) -> GoalProfile:
    profile = db.scalar(select(GoalProfile).where(GoalProfile.id == 1))
    if profile:
        return profile

    profile = GoalProfile(
        id=1,
        user_name=settings.default_user_name,
        primary_goal=settings.default_goal,
        height_cm=settings.default_height_cm,
        target_weight_kg=settings.default_target_weight_kg,
        calorie_budget=settings.default_calorie_budget,
        water_target_ml=settings.default_water_target_ml,
        office_start=settings.default_office_start,
        office_end=settings.default_office_end,
        reminder_interval_minutes=settings.default_reminder_interval_minutes,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def serialize_goal_profile(profile: GoalProfile) -> dict[str, Any]:
    return {
        "id": profile.id,
        "user_name": profile.user_name,
        "primary_goal": profile.primary_goal,
        "height_cm": profile.height_cm,
        "target_weight_kg": profile.target_weight_kg,
        "calorie_budget": profile.calorie_budget,
        "water_target_ml": profile.water_target_ml,
        "office_start": profile.office_start,
        "office_end": profile.office_end,
        "reminder_interval_minutes": profile.reminder_interval_minutes,
        "safety_notes": profile.safety_notes,
        "created_at": profile.created_at,
        "updated_at": profile.updated_at,
    }


def build_dashboard(
    db: Session,
    ai_service: HealthAIService,
    memory_store: MemoryStore,
) -> DashboardResponse:
    profile = get_or_create_goal_profile(db)
    start_of_today = datetime.combine(date.today(), time.min)

    food_logs = list(db.scalars(select(FoodLog).order_by(FoodLog.created_at.desc()).limit(8)))
    today_food_logs = [item for item in food_logs if item.created_at >= start_of_today]

    posture_logs = list(db.scalars(select(PostureCheckin).order_by(PostureCheckin.logged_at.desc()).limit(8)))
    today_posture_logs = [item for item in posture_logs if item.logged_at >= start_of_today]

    routine_logs = list(db.scalars(select(RoutineLog).order_by(RoutineLog.logged_at.desc()).limit(8)))
    today_routine_logs = [item for item in routine_logs if item.logged_at >= start_of_today and item.completed]

    latest_biometrics = db.scalar(select(BiometricLog).order_by(BiometricLog.logged_at.desc()).limit(1))

    calories_consumed = round(sum(item.calories_estimate for item in today_food_logs), 1)
    protein_estimate = round(sum(item.protein_estimate for item in today_food_logs), 1)
    water_consumed = sum(item.water_ml for item in today_posture_logs)
    average_pain = None
    if today_posture_logs:
        average_pain = round(sum(item.pain_level for item in today_posture_logs) / len(today_posture_logs), 1)

    memory_query = " ".join(
        [profile.primary_goal]
        + [item.meal_name for item in today_food_logs[:2]]
        + [item.routine_name for item in today_routine_logs[:2]]
    ).strip() or profile.primary_goal

    memory_hits = memory_store.multi_query(
        ["meal_memory", "biometric_memory", "routine_memory"],
        query_text=memory_query,
        limit=1,
    )

    coach_context = {
        "profile": serialize_goal_profile(profile),
        "today": {
            "calories_consumed": calories_consumed,
            "calorie_budget": profile.calorie_budget,
            "protein_estimate_g": protein_estimate,
            "water_consumed_ml": water_consumed,
            "water_target_ml": profile.water_target_ml,
            "posture_resets": len(today_posture_logs),
            "routines_completed": len(today_routine_logs),
            "average_pain_level": average_pain,
        },
        "recent_food_logs": [
            {
                "meal_name": item.meal_name,
                "calories_estimate": item.calories_estimate,
                "protein_estimate": item.protein_estimate,
                "summary": item.ai_summary,
            }
            for item in food_logs[:3]
        ],
        "latest_biometrics": {
            "weight_kg": latest_biometrics.weight_kg,
            "body_fat_pct": latest_biometrics.body_fat_pct,
            "muscle_mass_kg": latest_biometrics.muscle_mass_kg,
        }
        if latest_biometrics
        else None,
        "memory_hits": memory_hits,
    }
    coach = ai_service.generate_coach_brief(coach_context)
    coach_brief = CoachBriefResponse(
        provider=coach.provider,
        summary=coach.summary,
        disclaimer="FlowSync offers coaching support only and is not a substitute for professional medical care.",
        memory_hits=memory_hits,
    )

    return DashboardResponse(
        profile=serialize_goal_profile(profile),
        today=DashboardToday(
            calories_consumed=calories_consumed,
            calorie_budget=profile.calorie_budget,
            protein_estimate_g=protein_estimate,
            water_consumed_ml=water_consumed,
            water_target_ml=profile.water_target_ml,
            posture_resets=len(today_posture_logs),
            routines_completed=len(today_routine_logs),
            average_pain_level=average_pain,
            reminder_interval_minutes=profile.reminder_interval_minutes,
            reminder_window=f"{profile.office_start} - {profile.office_end}",
        ),
        latest_biometrics=latest_biometrics,
        recent_food_logs=food_logs[:5],
        recent_routines=routine_logs[:5],
        recent_posture_logs=posture_logs[:5],
        coach_brief=coach_brief,
        provider_status=ai_service.provider_status(),
    )
