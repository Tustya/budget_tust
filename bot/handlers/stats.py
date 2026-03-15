"""Хендлер команды /stats — итоги за период."""
import asyncio
from typing import Any

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import Message

from config import MIN_STATS_DAYS, MAX_STATS_DAYS
from google_sheets.sheets_client import ExpenseSheetService
from logger_setup import logger

router = Router()


@router.message(Command("stats"))
async def cmd_stats(
    message: Message,
    bot: Bot,
    expense_service: ExpenseSheetService | None,
) -> Any:
    """Итоги за период: /stats <дней>. Только в личку."""
    if message.chat.type != "private":
        return

    text = (message.text or "").strip()
    parts = text.split()
    if len(parts) < 2:
        await message.reply(
            "Использование: /stats <количество дней>\nПример: /stats 7"
        )
        return
    try:
        days = int(parts[1])
    except ValueError:
        await message.reply("Укажите число дней. Пример: /stats 7")
        return
    if days < MIN_STATS_DAYS or days > MAX_STATS_DAYS:
        await message.reply(
            f"Укажите период от {MIN_STATS_DAYS} до {MAX_STATS_DAYS} дней."
        )
        return

    if not expense_service:
        await message.reply("Сервис таблицы недоступен. Попробуйте позже.")
        return

    try:
        data = await asyncio.to_thread(
            expense_service.get_expenses_for_period, days
        )
    except Exception as e:
        logger.exception("Ошибка при запросе итогов: %s", e)
        await message.reply("Не удалось загрузить данные из таблицы. Попробуйте позже.")
        return

    total = data["total"]
    by_category = data["by_category"]
    count = data["count"]
    total_str = f"{total:,.0f}".replace(",", " ")
    if count == 0:
        await message.reply(f"За {days} дн. записей нет.")
        return

    lines = [f"За {days} дн.: {total_str} ₽ (операций: {count})"]
    if by_category:
        for cat, amount in sorted(by_category.items(), key=lambda x: -x[1]):
            lines.append(f"  • {cat}: {amount:,.0f}".replace(",", " ") + " ₽")
    await message.reply("\n".join(lines))
