"""Точка входа: валидация конфига, сборка бота и запуск polling."""
import asyncio
import logging
from logging.handlers import RotatingFileHandler

from aiogram import Bot, Dispatcher

from config import (
    BOT_TOKEN,
    SERVICE_ACCOUNT_PATH,
    SPREADSHEET_ID,
    WORKSHEET_NAME,
    validate_config,
)
from google_sheets import create_expense_service
from bot.router import build_router
from logger_setup import logger


def setup_app_logging() -> None:
    """Настраивает корневой логгер приложения (файл + консоль)."""
    root = logging.getLogger("bot")
    root.setLevel(logging.INFO)
    if root.handlers:
        return
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler = RotatingFileHandler(
        "bot.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)


async def run_bot() -> None:
    """Создаёт Bot, Dispatcher, подключает сервисы и запускает polling."""
    validate_config()
    setup_app_logging()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    expense_service = create_expense_service(
        credentials_path=SERVICE_ACCOUNT_PATH,
        spreadsheet_id=SPREADSHEET_ID,
        worksheet_name=WORKSHEET_NAME,
    )
    dp["expense_service"] = expense_service

    dp.include_router(build_router())

    logger.info("Бот запускается...")
    try:
        logger.info("Бот начал работу")
        await dp.start_polling(bot)
    except Exception as e:
        logger.critical("Критическая ошибка: %s", e, exc_info=True)
    finally:
        await bot.session.close()
        logger.info("Бот остановлен")


if __name__ == "__main__":
    asyncio.run(run_bot())
