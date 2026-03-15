"""Сервис маппинга ID топика в название категории."""
import json
from pathlib import Path

from config import TOPIC_JSON_PATH

DEFAULT_UNKNOWN = "Топик не найден"
DEFAULT_FILE_MISSING = "Файл topic.json не найден"
DEFAULT_JSON_ERROR = "Ошибка чтения topic.json"


def get_topic_name(topic_id: int, topics_path: Path | None = None) -> str:
    """
    Возвращает название категории по ID топика из topic.json.
    При ошибках возвращает сообщение по умолчанию, не пробрасывает исключения.
    """
    path = topics_path or TOPIC_JSON_PATH
    try:
        text = path.read_text(encoding="utf-8")
        topics = json.loads(text)
    except FileNotFoundError:
        return DEFAULT_FILE_MISSING
    except json.JSONDecodeError:
        return DEFAULT_JSON_ERROR

    value = topics.get(str(topic_id))
    return value if value is not None else DEFAULT_UNKNOWN
