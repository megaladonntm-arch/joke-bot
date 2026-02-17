from __future__ import annotations

import logging

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from bot.db.database import Database
from bot.services.ai.ai_joker import AIJokerService
from bot.utils.admin import is_admin

logger = logging.getLogger(__name__)


def create_group_router(db: Database, joker: AIJokerService, admin_ids: set[int]) -> Router:
    router = Router(name="group")

    @router.message(Command("joke"))
    async def joke_command(message: Message, command: CommandObject) -> None:
        if message.chat.type not in {"group", "supergroup"}:
            await message.answer("Bu buyruq faqat guruh uchun.")
            return

        if not await db.is_bot_enabled():
            return

        if not await db.is_group_enabled(message.chat.id):
            return

        target = (command.args or "").strip()
        if not target:
            if message.reply_to_message and message.reply_to_message.from_user:
                target = (
                    message.reply_to_message.from_user.first_name
                    or message.reply_to_message.from_user.username
                    or "do'sting"
                )
            else:
                await message.answer("Foydalanish: /joke bilol")
                return

        wait_msg = await message.answer("Hazil pishayapti...")
        try:
            joke_text = await joker.make_group_joke(target)
        except Exception:
            logger.exception("Failed to generate joke for target=%s chat_id=%s", target, message.chat.id)
            await wait_msg.edit_text("Hazil chiqmay qoldi. Keyinroq urinib ko'ring.")
            return

        await wait_msg.edit_text(joke_text)
        if message.from_user:
            await db.add_joke(
                chat_id=message.chat.id,
                target_name=target,
                joke_text=joke_text,
                created_by=message.from_user.id,
            )

    @router.message(Command("group_on"))
    async def group_on(message: Message) -> None:
        if message.chat.type not in {"group", "supergroup"}:
            return
        if not is_admin(message.from_user, admin_ids):
            return
        await db.set_group_enabled(message.chat.id, True)
        await message.answer("Bu guruhda hazillar yoqildi.")

    @router.message(Command("group_off"))
    async def group_off(message: Message) -> None:
        if message.chat.type not in {"group", "supergroup"}:
            return
        if not is_admin(message.from_user, admin_ids):
            return
        await db.set_group_enabled(message.chat.id, False)
        await message.answer("Bu guruhda hazillar o'chirildi.")

    return router
