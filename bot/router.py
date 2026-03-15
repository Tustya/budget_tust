"""Сборка роутера бота из модулей хендлеров."""
from aiogram import Router

from bot.handlers import stats, transaction
from bot.middlewares import ExpenseServiceMiddleware


def build_router() -> Router:
    """Единый роутер со всеми хендлерами. Порядок важен: /stats до общего message."""
    router = Router()
    router.message.middleware(ExpenseServiceMiddleware())
    router.include_router(stats.router)
    router.include_router(transaction.router)
    return router
