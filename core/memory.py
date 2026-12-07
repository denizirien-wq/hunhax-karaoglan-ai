"""Karaoğlan yerel konuşma hafızası (SQLite)."""
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


def _db_path():
    base = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "KARAOGLAN"
    base.mkdir(parents=True, exist_ok=True)
    return base / "memory.sqlite3"


class MemoryStore:
    """Konuşma kayıtlarını yalnızca bu Windows bilgisayarında saklar."""

    def __init__(self):
        self.path = _db_path()
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            db.execute("CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(id DESC)")

    def _connect(self):
        db = sqlite3.connect(str(self.path), timeout=10)
        db.execute("PRAGMA journal_mode=WAL")
        return db

    def add(self, role, content):
        content = " ".join((content or "").split()).strip()
        if role not in ("user", "assistant") or not content:
            return
        # Avoid storing duplicate consecutive transcription fragments.
        with self._connect() as db:
            row = db.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if row and row[0] == role and row[1] == content:
                return
            db.execute(
                "INSERT INTO messages(role, content, created_at) VALUES (?, ?, ?)",
                (role, content, datetime.now(timezone.utc).isoformat())
            )

    def recent(self, limit=12):
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?",
                (max(1, min(int(limit), 30)),)
            ).fetchall()
        return list(reversed(rows))

    def clear(self):
        with self._connect() as db:
            db.execute("DELETE FROM messages")

    def count(self):
        with self._connect() as db:
            return db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
