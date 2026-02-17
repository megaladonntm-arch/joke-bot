from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(slots=True)
class Settings:
    bot_token: str
    admin_ids: set[int]
    db_path: str


def _parse_admin_ids(raw: str) -> set[int]:
    ids: set[int] = set()
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        ids.add(int(item))
    return ids


def load_settings() -> Settings:
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    admin_ids_raw = os.getenv("ADMIN_IDS", "").strip()
    db_path = os.getenv("DB_PATH", "data/bot.db").strip()

    if not bot_token:
        raise ValueError("BOT_TOKEN is required in .env")
    if not admin_ids_raw:
        raise ValueError("ADMIN_IDS is required in .env")

    admin_ids = _parse_admin_ids(admin_ids_raw)
    if not admin_ids:
        raise ValueError("ADMIN_IDS must contain at least one Telegram user id")

    return Settings(
        bot_token=bot_token,
        admin_ids=admin_ids,
        db_path=db_path,
    )
