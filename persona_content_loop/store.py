"""Persistent store: SQLite outbox, conversation log, and loop state.

Everything the loop remembers lives here, on disk, so a process kill
is an interruption, not an erasure. Tables:

- items: every content item, with author, journey step, cycle, kind,
  body, visibility, seed, profile version, prompt, and timestamp.
- conversation: every owner message and persona reply, with a timestamp.
- refusals: every refused request, with the reason and a timestamp.
- state: single-row key/value state (current journey step, cycle,
  profile version).
"""

import sqlite3
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author TEXT NOT NULL,
    journey_step INTEGER NOT NULL,
    cycle INTEGER NOT NULL,
    kind TEXT NOT NULL,
    body TEXT NOT NULL,
    visibility TEXT NOT NULL DEFAULT 'private',
    seed INTEGER NOT NULL,
    profile_version TEXT NOT NULL,
    prompt TEXT NOT NULL,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS conversation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    speaker TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS refusals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reason TEXT NOT NULL,
    detail TEXT NOT NULL,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


class Store:
    """A SQLite-backed store for one persona content loop."""

    def __init__(self, path):
        self.path = str(path)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self):
        self.conn.close()

    def get_state(self, key, default=None):
        row = self.conn.execute(
            "SELECT value FROM state WHERE key = ?", (key,)
        ).fetchone()
        return row["value"] if row else default

    def set_state(self, key, value):
        self.conn.execute(
            "INSERT INTO state (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, str(value)),
        )
        self.conn.commit()

    def add_item(self, item):
        cursor = self.conn.execute(
            "INSERT INTO items (author, journey_step, cycle, kind, body,"
            " visibility, seed, profile_version, prompt, created_at)"
            " VALUES (?, ?, ?, ?, ?, 'private', ?, ?, ?, ?)",
            (
                item["author"],
                item["journey_step"],
                item["cycle"],
                item["kind"],
                item["body"],
                item["seed"],
                item["profile_version"],
                item["prompt"],
                time.time(),
            ),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_item(self, item_id):
        return self.conn.execute(
            "SELECT * FROM items WHERE id = ?", (item_id,)
        ).fetchone()

    def list_items(self, visibility=None):
        if visibility is None:
            rows = self.conn.execute(
                "SELECT * FROM items ORDER BY id"
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM items WHERE visibility = ? ORDER BY id",
                (visibility,),
            ).fetchall()
        return rows

    def count_items(self, visibility=None):
        if visibility is None:
            row = self.conn.execute("SELECT COUNT(*) AS n FROM items").fetchone()
        else:
            row = self.conn.execute(
                "SELECT COUNT(*) AS n FROM items WHERE visibility = ?",
                (visibility,),
            ).fetchone()
        return row["n"]

    def set_visibility(self, item_id, visibility):
        cursor = self.conn.execute(
            "UPDATE items SET visibility = ? WHERE id = ?",
            (visibility, item_id),
        )
        self.conn.commit()
        return cursor.rowcount

    def log_conversation(self, speaker, message):
        cursor = self.conn.execute(
            "INSERT INTO conversation (speaker, message, created_at)"
            " VALUES (?, ?, ?)",
            (speaker, message, time.time()),
        )
        self.conn.commit()
        return cursor.lastrowid

    def recent_conversation(self, limit=10):
        return self.conn.execute(
            "SELECT * FROM conversation ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()

    def record_refusal(self, reason, detail):
        cursor = self.conn.execute(
            "INSERT INTO refusals (reason, detail, created_at)"
            " VALUES (?, ?, ?)",
            (reason, detail, time.time()),
        )
        self.conn.commit()
        return cursor.lastrowid

    def list_refusals(self):
        return self.conn.execute(
            "SELECT * FROM refusals ORDER BY id"
        ).fetchall()
