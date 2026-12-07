import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _resolve_path(value, default):
    raw = (value or "").strip()
    path = Path(raw) if raw else default
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


SCOPES = ["https://www.googleapis.com/auth/drive"]

SERVICE_ACCOUNT_FILE = _resolve_path(
    os.getenv("SERVICE_ACCOUNT_FILE"),
    BASE_DIR / "config" / "service-account.json",
)
BACKUP_DIR = _resolve_path(
    os.getenv("BACKUP_DIR"),
    BASE_DIR / "src" / "backup_folder",
)
FOLDER_ID = (os.getenv("DRIVE_FOLDER_ID") or "").strip()
SCHEDULE_TIME = (os.getenv("SCHEDULE_TIME") or "10:00").strip()
BACKUP_INTERVAL_DAYS = int(os.getenv("BACKUP_INTERVAL_DAYS") or "1")
LAST_BACKUP_FILE = _resolve_path(
    os.getenv("LAST_BACKUP_FILE"),
    BASE_DIR / "log" / "last_backup.txt",
)
