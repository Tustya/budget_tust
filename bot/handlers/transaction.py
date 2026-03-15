"""Хендлер сохранения транзакции из сообщения в топике."""
import pytz
from aiogram import Bot, Router
from aiogram.types import Message, ReactionTypeEmoji

from core.topics import get_topic_name
from core.transaction_parser import parse_transaction_text
from google_sheets.sheets_client import ExpenseSheetService
from logger_setup import logger

router = Router()
MOSCOW_TZ = pytz.timezone("Europe/Moscow")


@router.message()
async def handle_transaction(
    message: Message,
    bot: Bot,
    expense_service: ExpenseSheetService | None,
) -> None:
    """
    Сообщение вида "1000 продукты" в топике — запись расхода в таблицу.
    Не-текст игнорируется.
    """
    text = message.text
    print(text)
    parsed = parse_transaction_text(text)
    if not parsed:
        if text and text.strip() and not text.strip().startswith("/"):
            await message.reply("❌ Неверный формат. Пример: `1000 продукты`")
        return

    if not expense_service:
        await message.reply("❌ Сервис таблицы недоступен. Попробуйте позже.")
        return

    category = get_topic_name(message.message_thread_id or 0)
    date_str = message.date.astimezone(MOSCOW_TZ).strftime("%Y-%m-%d %H:%M:%S")
    transaction_data = {
        "date": date_str,
        "category": category,
        "amount": parsed.amount,
        "description": parsed.description,
    }

    try:
        expense_service.append_transaction(**transaction_data)
    except Exception as e:
        logger.exception("Ошибка при сохранении транзакции: %s", e)
        await message.reply("❌ Произошла ошибка. Попробуйте позже.")
        return

    logger.info("Транзакция сохранена (chat_id=%s)", message.chat.id)
    try:
        await bot.set_message_reaction(
            chat_id=message.chat.id,
            message_id=message.message_id,
            reaction=[ReactionTypeEmoji(emoji="👍")],
        )
    except Exception as e:
        logger.debug("Не удалось поставить реакцию: %s", e)
