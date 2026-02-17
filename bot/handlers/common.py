from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message


def create_common_router() -> Router:
    router = Router(name="common")

    @router.message(Command("start"))
    async def start(message: Message) -> None:
        await message.answer(
            "Salom. Guruhda ishlatish uchun /joke <ism> deb yozing.\n"
            "Guruh admini uchun: /group_on, /group_off.\n"
            "Siz superadmin bo'lsangiz: /admin."
        )

    return router
