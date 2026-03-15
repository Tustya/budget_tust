"""Middleware для передачи сервисов в хендлеры."""
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class ExpenseServiceMiddleware(BaseMiddleware):
    """Пробрасывает expense_service из данных диспетчера в data хендлера."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        dispatcher = data.get("dispatcher")
        expense_service = dispatcher.get("expense_service") if dispatcher else None
        if expense_service is not None:
            data["expense_service"] = expense_service
        return await handler(event, data)
