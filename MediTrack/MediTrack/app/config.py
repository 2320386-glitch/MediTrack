import os
import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/meditrack.db")
SECRET_KEY = os.getenv("SECRET_KEY", "meditrack-bangladesh-super-secure-key-2026-xyz789")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days for convenience

try:
    BD_TZ = ZoneInfo("Asia/Dhaka")
except ZoneInfoNotFoundError:
    BD_TZ = datetime.timezone(datetime.timedelta(hours=6))


def bd_now() -> datetime.datetime:
    """Return current naive datetime in Bangladesh Standard Time (GMT+6)."""
    return datetime.datetime.now(BD_TZ).replace(tzinfo=None)


def bd_today() -> datetime.date:
    """Return current calendar date in Bangladesh Standard Time (GMT+6)."""
    return bd_now().date()
