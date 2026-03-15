"""Операции с листом расходов в Google Sheets."""
from datetime import datetime, timedelta
from typing import Any

import pytz

from config import WORKSHEET_NAME
from google_sheets.client import SpreadSheetClient
from logger_setup import logger

MOSCOW_TZ = pytz.timezone("Europe/Moscow")
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

HEADER_KEYWORDS = frozenset({
    "дата", "date", "категория", "category", "сумма", "amount", "описание", "description",
})


def _is_header_row(cells: list) -> bool:
    if not cells or len(cells) < 3:
        return True
    first = (cells[0] or "").strip().lower()
    if not first:
        return True
    return (
        first in HEADER_KEYWORDS
        or first.startswith("дата")
        or first.startswith("date")
    )


class ExpenseSheetService:
    """Сервис записи и чтения расходов из одного листа таблицы."""

    def __init__(self, client: SpreadSheetClient, worksheet_name: str | None = None) -> None:
        self._client = client
        self._worksheet_name = worksheet_name or WORKSHEET_NAME

    def _worksheet(self):
        return self._client.get_spreadsheet().worksheet(self._worksheet_name)

    def append_transaction(
        self, date: str, category: str, amount: float, description: str
    ) -> None:
        """Добавляет одну транзакцию в конец листа."""
        if not date or not category or not isinstance(amount, (int, float)):
            raise ValueError("Некорректные данные транзакции")
        sheet = self._worksheet()
        sheet.append_row(
            [date, category, amount, description],
            value_input_option="USER_ENTERED",
        )
        logger.info("Запись добавлена в лист %s", self._worksheet_name)

    def get_expenses_for_period(self, days: int) -> dict[str, Any]:
        """
        Суммы расходов за последние days дней.
        Возвращает: {"total": float, "by_category": {str: float}, "count": int}.
        """
        sheet = self._worksheet()
        rows = sheet.get_all_values()
        if not rows:
            return {"total": 0.0, "by_category": {}, "count": 0}

        now = datetime.now(MOSCOW_TZ)
        boundary = (now - timedelta(days=days)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        total = 0.0
        by_category: dict[str, float] = {}
        count = 0

        start = 1 if _is_header_row(rows[0]) else 0

        for row in rows[start:]:
            if len(row) < 3:
                continue
            date_str, category, amount_str = (
                row[0].strip(), row[1].strip(), row[2].strip()
            )
            if not date_str or not amount_str:
                continue
            try:
                parsed = datetime.strptime(date_str, DATE_FORMAT)
                if parsed.tzinfo is None:
                    parsed = MOSCOW_TZ.localize(parsed)
            except ValueError:
                try:
                    parsed = datetime.strptime(date_str[:10], "%Y-%m-%d")
                    if parsed.tzinfo is None:
                        parsed = MOSCOW_TZ.localize(parsed)
                except ValueError:
                    continue
            if parsed < boundary:
                continue
            try:
                amount_val = float(amount_str.replace(",", ".").replace(" ", ""))
            except ValueError:
                continue
            total += amount_val
            by_category[category] = by_category.get(category, 0.0) + amount_val
            count += 1

        return {"total": total, "by_category": by_category, "count": count}
