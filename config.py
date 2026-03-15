"""Конфигурация приложения с валидацией переменных окружения."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Telegram
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Google Sheets
SERVICE_ACCOUNT_PATH = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON_PATH")
SPREADSHEET_ID = os.getenv("GOOGLE_SPREADSHEET_ID")
WORKSHEET_NAME = os.getenv("GOOGLE_WORKSHEET_NAME", "Операции")

# Пути (от корня проекта)
PROJECT_ROOT = Path(__file__).resolve().parent
TOPIC_JSON_PATH = PROJECT_ROOT / "core" / "topic.json"

# Константы бота
MIN_STATS_DAYS = 1
MAX_STATS_DAYS = 365


def _is_credentials_file_usable(path: str | None) -> bool:
    """Проверяет наличие и читаемость файла учётных данных. Путь в ошибки не попадает."""
    if not path or not path.strip():
        return False
    p = Path(path.strip())
    if not p.exists() or not p.is_file():
        return False
    try:
        p.read_bytes()
        return True
    except OSError:
        return False


def validate_config() -> None:
    """Проверяет наличие обязательных переменных при старте. Пути к секретам не логируются."""
    missing = []
    if not BOT_TOKEN:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not _is_credentials_file_usable(SERVICE_ACCOUNT_PATH):
        missing.append("GOOGLE_SERVICE_ACCOUNT_JSON_PATH (файл не найден или недоступен для чтения)")
    if not SPREADSHEET_ID:
        missing.append("GOOGLE_SPREADSHEET_ID")
    if missing:
        raise RuntimeError(
            "Не заданы переменные окружения или файл учётных данных: " + ", ".join(missing)
        )
