import sqlite3
import os
from datetime import datetime, timedelta

DB_FILENAME = "clipboard.db"


class ClipboardStore:
    def __init__(self, db_path: str = DB_FILENAME):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS clipboard_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_type TEXT NOT NULL CHECK(item_type IN ('text', 'image')),
                    text_content TEXT,
                    image_blob BLOB,
                    created_at TEXT NOT NULL,
                    pinned INTEGER NOT NULL DEFAULT 0,
                    deleted INTEGER NOT NULL DEFAULT 0
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS config (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )"""
            )
            conn.execute(
                "INSERT OR IGNORE INTO config(key, value) VALUES('retention_days', '3')"
            )

    # ── CRUD ──────────────────────────────────────────────

    def add_item(self, item_type: str, text_content: str = None, image_blob: bytes = None) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO clipboard_items(item_type, text_content, image_blob, created_at) "
                "VALUES(?, ?, ?, ?)",
                (item_type, text_content, image_blob, datetime.now().isoformat(sep=" ", timespec="seconds")),
            )
            return cursor.lastrowid

    def get_items(self, search: str = "", item_type: str = None) -> list[dict]:
        sql = "SELECT * FROM clipboard_items WHERE deleted = 0"
        params = []

        if item_type:
            sql += " AND item_type = ?"
            params.append(item_type)
        if search:
            sql += " AND text_content LIKE ?"
            params.append(f"%{search}%")

        sql += " ORDER BY pinned DESC, created_at DESC"

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def toggle_pin(self, item_id: int) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT pinned FROM clipboard_items WHERE id = ?", (item_id,)).fetchone()
            if row is None:
                return False
            new_val = 0 if row["pinned"] else 1
            conn.execute("UPDATE clipboard_items SET pinned = ? WHERE id = ?", (new_val, item_id))
            return True

    def soft_delete(self, item_id: int):
        with self._connect() as conn:
            conn.execute("UPDATE clipboard_items SET deleted = 1 WHERE id = ?", (item_id,))

    def cleanup_expired(self):
        days = int(self.get_config("retention_days") or 3)
        cutoff = (datetime.now() - timedelta(days=days)).isoformat(sep=" ", timespec="seconds")
        with self._connect() as conn:
            conn.execute(
                "UPDATE clipboard_items SET deleted = 1 "
                "WHERE pinned = 0 AND deleted = 0 AND created_at < ?",
                (cutoff,),
            )

    # ── Config ────────────────────────────────────────────

    def get_config(self, key: str) -> str:
        with self._connect() as conn:
            row = conn.execute("SELECT value FROM config WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None

    def set_config(self, key: str, value: str):
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO config(key, value) VALUES(?, ?)", (key, value)
            )

    # ── Stats ─────────────────────────────────────────────

    def get_stats(self) -> dict:
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM clipboard_items WHERE deleted = 0").fetchone()[0]
            text_count = conn.execute(
                "SELECT COUNT(*) FROM clipboard_items WHERE deleted = 0 AND item_type = 'text'"
            ).fetchone()[0]
            image_count = conn.execute(
                "SELECT COUNT(*) FROM clipboard_items WHERE deleted = 0 AND item_type = 'image'"
            ).fetchone()[0]
        return {"total": total, "text_count": text_count, "image_count": image_count}
