from __future__ import annotations

import os
from dataclasses import dataclass

import aiosqlite


@dataclass(slots=True)
class BotStats:
    total_jokes: int
    active_groups: int


class Database:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._conn = await aiosqlite.connect(self.db_path)
        await self._conn.execute("PRAGMA journal_mode=WAL;")
        await self._conn.execute("PRAGMA foreign_keys=ON;")
        await self._conn.commit()
        await self._init_schema()

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None

    async def _init_schema(self) -> None:
        assert self._conn is not None
        await self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS group_settings (
                chat_id INTEGER PRIMARY KEY,
                enabled INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS jokes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                target_name TEXT NOT NULL,
                joke_text TEXT NOT NULL,
                created_by INTEGER,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            """
        )
        await self._conn.execute(
            "INSERT OR IGNORE INTO settings(key, value) VALUES('bot_enabled', '1')"
        )
        await self._conn.commit()

    async def is_bot_enabled(self) -> bool:
        assert self._conn is not None
        async with self._conn.execute(
            "SELECT value FROM settings WHERE key='bot_enabled'"
        ) as cursor:
            row = await cursor.fetchone()
        return bool(row and row[0] == "1")

    async def set_bot_enabled(self, enabled: bool) -> None:
        assert self._conn is not None
        value = "1" if enabled else "0"
        await self._conn.execute(
            "INSERT INTO settings(key, value) VALUES('bot_enabled', ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (value,),
        )
        await self._conn.commit()

    async def is_group_enabled(self, chat_id: int) -> bool:
        assert self._conn is not None
        async with self._conn.execute(
            "SELECT enabled FROM group_settings WHERE chat_id = ?",
            (chat_id,),
        ) as cursor:
            row = await cursor.fetchone()
        if row is None:
            return True
        return bool(row[0])

    async def set_group_enabled(self, chat_id: int, enabled: bool) -> None:
        assert self._conn is not None
        await self._conn.execute(
            "INSERT INTO group_settings(chat_id, enabled) VALUES(?, ?) "
            "ON CONFLICT(chat_id) DO UPDATE SET enabled=excluded.enabled",
            (chat_id, 1 if enabled else 0),
        )
        await self._conn.commit()

    async def add_joke(self, chat_id: int, target_name: str, joke_text: str, created_by: int) -> None:
        assert self._conn is not None
        await self._conn.execute(
            "INSERT INTO jokes(chat_id, target_name, joke_text, created_by) VALUES(?, ?, ?, ?)",
            (chat_id, target_name, joke_text, created_by),
        )
        await self._conn.commit()

    async def get_stats(self) -> BotStats:
        assert self._conn is not None
        async with self._conn.execute("SELECT COUNT(*) FROM jokes") as cursor:
            total_row = await cursor.fetchone()
        async with self._conn.execute(
            "SELECT COUNT(*) FROM group_settings WHERE enabled = 1"
        ) as cursor:
            groups_row = await cursor.fetchone()
        return BotStats(
            total_jokes=int(total_row[0]) if total_row else 0,
            active_groups=int(groups_row[0]) if groups_row else 0,
        )
