from __future__ import annotations

from aiogram.types import User


def is_admin(user: User | None, admin_ids: set[int]) -> bool:
    if user is None:
        return False
    return user.id in admin_ids
