from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher

from bot.config import load_settings
from bot.db.database import Database
from bot.handlers.admin import create_admin_router
from bot.handlers.common import create_common_router
from bot.handlers.group import create_group_router
from bot.services.ai.ai_joker import AIJokerService


async def run() -> None:
    settings = load_settings()
    logging.basicConfig(level=logging.INFO)

    db = Database(settings.db_path)
    await db.connect()

    joker = AIJokerService()

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.include_router(create_common_router())
    dp.include_router(create_admin_router(db=db, admin_ids=settings.admin_ids))
    dp.include_router(create_group_router(db=db, joker=joker, admin_ids=settings.admin_ids))

    try:
        await dp.start_polling(bot)
    finally:
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(run())
