import os
import aiosqlite

VALID_CATEGORIES = ("anime", "film", "multfilm", "dorama")
VALID_STATUSES = ("planned", "watching", "viewed")


class Database:
    def __init__(self, path: str):
        self.path = path
        self._conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        parent = os.path.dirname(self.path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON;")
        await self._conn.execute("PRAGMA journal_mode = WAL;")
        await self._init_schema()

    async def close(self) -> None:
        if self._conn:
            await self._conn.close()
            self._conn = None

    async def _init_schema(self) -> None:
        await self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                lang TEXT NOT NULL DEFAULT 'en' CHECK (lang IN ('en', 'ru')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category TEXT NOT NULL CHECK (category IN ('anime', 'film', 'multfilm', 'dorama')),
                title TEXT NOT NULL,
                photo_file_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'planned' CHECK (status IN ('planned', 'watching', 'viewed')),
                season INTEGER NOT NULL DEFAULT 1,
                info TEXT NOT NULL DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_items_user_cat
                ON items (user_id, category, id DESC);
            """
        )
        await self._conn.commit()

    async def ensure_user(self, user_id: int) -> None:
        await self._conn.execute(
            "INSERT OR IGNORE INTO users (user_id, lang) VALUES (?, 'en')",
            (user_id,),
        )
        await self._conn.commit()

    async def get_lang(self, user_id: int) -> str:
        async with self._conn.execute(
            "SELECT lang FROM users WHERE user_id = ?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
            return row["lang"] if row else "en"

    async def set_lang(self, user_id: int, lang: str) -> None:
        if lang not in ("en", "ru"):
            lang = "en"
        await self._conn.execute(
            """
            INSERT INTO users (user_id, lang) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET lang = excluded.lang
            """,
            (user_id, lang),
        )
        await self._conn.commit()

    async def count_items(self, user_id: int, category: str) -> int:
        async with self._conn.execute(
            "SELECT COUNT(*) AS cnt FROM items WHERE user_id = ? AND category = ?",
            (user_id, category),
        ) as cur:
            row = await cur.fetchone()
            return int(row["cnt"]) if row else 0

    async def list_items(
        self, user_id: int, category: str, limit: int, offset: int
    ) -> list[aiosqlite.Row]:
        async with self._conn.execute(
            """
            SELECT id, user_id, category, title, photo_file_id, status, season, info
            FROM items
            WHERE user_id = ? AND category = ?
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (user_id, category, limit, offset),
        ) as cur:
            return await cur.fetchall()

    async def get_item(self, user_id: int, item_id: int) -> aiosqlite.Row | None:
        async with self._conn.execute(
            """
            SELECT id, user_id, category, title, photo_file_id, status, season, info
            FROM items
            WHERE id = ? AND user_id = ?
            """,
            (item_id, user_id),
        ) as cur:
            return await cur.fetchone()

    async def add_item(
        self,
        user_id: int,
        category: str,
        title: str,
        photo_file_id: str,
        status: str,
        season: int,
        info: str,
    ) -> int:
        cur = await self._conn.execute(
            """
            INSERT INTO items (user_id, category, title, photo_file_id, status, season, info)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, category, title, photo_file_id, status, season, info),
        )
        await self._conn.commit()
        return cur.lastrowid

    async def update_item_field(
        self, user_id: int, item_id: int, field: str, value: str | int
    ) -> None:
        allowed = {"title", "status", "season", "info"}
        if field not in allowed:
            raise ValueError(f"Unsupported field: {field}")
        await self._conn.execute(
            f"UPDATE items SET {field} = ? WHERE id = ? AND user_id = ?",
            (value, item_id, user_id),
        )
        await self._conn.commit()

    async def delete_item(self, user_id: int, item_id: int) -> None:
        await self._conn.execute(
            "DELETE FROM items WHERE id = ? AND user_id = ?",
            (item_id, user_id),
        )
        await self._conn.commit()
