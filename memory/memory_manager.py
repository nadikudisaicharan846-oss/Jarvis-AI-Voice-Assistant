"""
memory/memory_manager.py — Persistent conversation history using SQLite.
"""
import sqlite3
import json
from datetime import datetime
from config import Config


class MemoryManager:
    """
    Stores conversation history, user preferences, and reminders
    in a local SQLite database.
    """

    def __init__(self):

        self.history = []

        self._db_path = Config.MEMORY_DB
        self._conn = sqlite3.connect(
            self._db_path,
            check_same_thread=False
        )

        self._create_tables()

    def add_message(self, role, content):

        self.history.append({
            "role": role,
            "content": str(content)
        })

    def get_history(self):
        return self.history

    # ── schema ────────────────────────────────────────────────────────────────
    def _create_tables(self):
        cur = self._conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS messages (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                role      TEXT    NOT NULL,
                content   TEXT    NOT NULL,
                timestamp TEXT    NOT NULL
            );

            CREATE TABLE IF NOT EXISTS preferences (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS reminders (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                text      TEXT    NOT NULL,
                remind_at TEXT,
                done      INTEGER DEFAULT 0
            );
        """)
        self._conn.commit()

    # ── conversation history ──────────────────────────────────────────────────
    def add_message(self, role: str, content: str):
        """Persist a message. role = 'user' | 'assistant'"""
        cur = self._conn.cursor()
        cur.execute(
            "INSERT INTO messages (role, content, timestamp) VALUES (?, ?, ?)",
            (role, content, datetime.now().isoformat())
        )
        self._conn.commit()
        self._trim_history()

    def get_history(self, limit: int | None = None) -> list[dict]:
        """Return recent messages as a list of {role, content} dicts."""
        n   = limit or Config.MAX_HISTORY
        cur = self._conn.cursor()
        cur.execute(
            "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?", (n,)
        )
        rows = cur.fetchall()
        # Return in chronological order
        return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

    def _trim_history(self):
        """Keep only the last MAX_HISTORY * 2 rows to avoid unbounded growth."""
        cur = self._conn.cursor()
        cur.execute(
            """DELETE FROM messages WHERE id NOT IN
               (SELECT id FROM messages ORDER BY id DESC LIMIT ?)""",
            (Config.MAX_HISTORY * 2,)
        )
        self._conn.commit()

    def clear_history(self):
        self._conn.execute("DELETE FROM messages")
        self._conn.commit()

    # ── preferences ───────────────────────────────────────────────────────────
    def set_preference(self, key: str, value):
        self._conn.execute(
            "INSERT OR REPLACE INTO preferences (key, value) VALUES (?, ?)",
            (key, json.dumps(value))
        )
        self._conn.commit()

    def get_preference(self, key: str, default=None):
        cur = self._conn.cursor()
        cur.execute("SELECT value FROM preferences WHERE key = ?", (key,))
        row = cur.fetchone()
        return json.loads(row[0]) if row else default

    # ── reminders ─────────────────────────────────────────────────────────────
    def add_reminder(self, text: str, remind_at: str | None = None):
        self._conn.execute(
            "INSERT INTO reminders (text, remind_at) VALUES (?, ?)",
            (text, remind_at)
        )
        self._conn.commit()

    def get_pending_reminders(self) -> list[dict]:
        cur = self._conn.cursor()
        cur.execute("SELECT id, text, remind_at FROM reminders WHERE done = 0")
        return [{"id": r[0], "text": r[1], "remind_at": r[2]} for r in cur.fetchall()]

    def mark_reminder_done(self, reminder_id: int):
        self._conn.execute("UPDATE reminders SET done = 1 WHERE id = ?", (reminder_id,))
        self._conn.commit()

    def __del__(self):
        try:
            self._conn.close()
        except Exception:
            pass
