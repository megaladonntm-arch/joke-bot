from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.db.database import Database
from bot.keyboards.admin import admin_panel_keyboard
from bot.utils.admin import is_admin


def create_admin_router(db: Database, admin_ids: set[int]) -> Router:
    router = Router(name="admin")

    @router.message(Command("admin"))
    async def admin_panel(message: Message) -> None:
        if not is_admin(message.from_user, admin_ids):
            return
        enabled = await db.is_bot_enabled()
        await message.answer(
            "Admin panel:",
            reply_markup=admin_panel_keyboard(is_enabled=enabled),
        )

    @router.callback_query(F.data == "admin:toggle_bot")
    async def toggle_bot(callback: CallbackQuery) -> None:
        if not is_admin(callback.from_user, admin_ids):
            await callback.answer("Ruxsat yo'q", show_alert=True)
            return

        enabled = await db.is_bot_enabled()
        await db.set_bot_enabled(not enabled)
        now_enabled = not enabled
        await callback.message.edit_text(
            f"Admin panel. Holat: {'yoqilgan' if now_enabled else 'o`chirilgan'}",
            reply_markup=admin_panel_keyboard(is_enabled=now_enabled),
        )
        await callback.answer("Yangilandi")

    @router.callback_query(F.data == "admin:stats")
    async def stats(callback: CallbackQuery) -> None:
        if not is_admin(callback.from_user, admin_ids):
            await callback.answer("Ruxsat yo'q", show_alert=True)
            return

        stats_data = await db.get_stats()
        enabled = await db.is_bot_enabled()
        text = (
            f"Bot holati: {'yoqilgan' if enabled else 'o`chirilgan'}\n"
            f"Yozilgan hazillar: {stats_data.total_jokes}\n"
            f"Faol guruhlar: {stats_data.active_groups}"
        )
        await callback.message.edit_text(
            text,
            reply_markup=admin_panel_keyboard(is_enabled=enabled),
        )
        await callback.answer()

    return router
