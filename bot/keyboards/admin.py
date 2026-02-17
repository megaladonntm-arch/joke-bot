from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def admin_panel_keyboard(is_enabled: bool) -> InlineKeyboardMarkup:
    state_text = "O'chirish" if is_enabled else "Yoqish"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"Botni {state_text}", callback_data="admin:toggle_bot")],
            [InlineKeyboardButton(text="Statistika", callback_data="admin:stats")],
        ]
    )
