"""Парсинг текста сообщения в структуру транзакции."""
from dataclasses import dataclass


@dataclass
class ParsedTransaction:
    """Распарсенная транзакция: сумма и описание."""
    amount: float
    description: str


def parse_transaction_text(text: str | None) -> ParsedTransaction | None:
    """
    Парсит строку вида "1000 продукты" или "500".
    Возвращает ParsedTransaction или None при ошибке.
    """
    if not text or not text.strip():
        return None
    parts = text.strip().split(maxsplit=1)
    if not parts:
        return None
    try:
        amount = float(parts[0].replace(",", "."))
    except ValueError:
        return None
    description = (parts[1].strip() if len(parts) > 1 else "") or ""
    return ParsedTransaction(amount=amount, description=description)
