from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_env_file(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding='utf-8').splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip())


def resolve_data_dir(backend_dir: Path) -> Path:
    configured = os.getenv('FLOWSYNC_DATA_DIR')
    if configured:
        return Path(configured).expanduser().resolve()

    if os.name == 'nt' and os.getenv('LOCALAPPDATA'):
        return Path(os.environ['LOCALAPPDATA']) / 'FlowSync'

    return backend_dir / 'data'


@dataclass
class Settings:
    app_name: str = "FlowSync API"
    app_version: str = "0.1.0"
    cors_origins: tuple[str, ...] = ("http://localhost:5173",)
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash-lite"
    groq_api_key: str | None = None
    groq_model: str = "llama3-70b-8192"
    default_user_name: str = "FlowSync User"
    default_goal: str = "Fat loss + posture consistency"
    default_calorie_budget: int = 2200
    default_water_target_ml: int = 3200
    default_target_weight_kg: float = 88.0
    default_height_cm: int = 183
    default_office_start: str = "10:30"
    default_office_end: str = "20:30"
    default_reminder_interval_minutes: int = 60
    data_dir: Path = Path()
    upload_dir: Path = Path()
    chroma_dir: Path = Path()
    sqlite_path: Path = Path()

    @classmethod
    def load(cls) -> "Settings":
        backend_dir = Path(__file__).resolve().parent.parent
        load_env_file(backend_dir / '.env')

        data_dir = resolve_data_dir(backend_dir)
        upload_dir = data_dir / 'uploads'
        chroma_dir = data_dir / 'chroma'
        sqlite_path = data_dir / 'flowsync.db'

        cors_value = os.getenv("CORS_ORIGINS", "http://localhost:5173")

        settings = cls(
            cors_origins=tuple(origin.strip() for origin in cors_value.split(",") if origin.strip()),
            gemini_api_key=os.getenv("GEMINI_API_KEY"),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite"),
            groq_api_key=os.getenv("GROQ_API_KEY"),
            groq_model=os.getenv("GROQ_MODEL", "llama3-70b-8192"),
            default_user_name=os.getenv("DEFAULT_USER_NAME", "FlowSync User"),
            default_goal=os.getenv("DEFAULT_PRIMARY_GOAL", "Fat loss + posture consistency"),
            default_calorie_budget=int(os.getenv("DEFAULT_CALORIE_BUDGET", "2200")),
            default_water_target_ml=int(os.getenv("DEFAULT_WATER_TARGET_ML", "3200")),
            default_target_weight_kg=float(os.getenv("DEFAULT_TARGET_WEIGHT_KG", "88")),
            default_height_cm=int(os.getenv("DEFAULT_HEIGHT_CM", "183")),
            default_office_start=os.getenv("DEFAULT_OFFICE_START", "10:30"),
            default_office_end=os.getenv("DEFAULT_OFFICE_END", "20:30"),
            default_reminder_interval_minutes=int(os.getenv("DEFAULT_REMINDER_INTERVAL_MINUTES", "60")),
            data_dir=data_dir,
            upload_dir=upload_dir,
            chroma_dir=chroma_dir,
            sqlite_path=sqlite_path,
        )
        settings.ensure_directories()
        return settings

    def ensure_directories(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)


settings = Settings.load()
