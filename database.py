"""Database utilities for the Anime Poster Bot.

Provides simple SQLite-backed functions used by `bot.py`.

Design goals:
- Parameterized SQL to avoid injection
- Context managers for safe commits/rollbacks
- Backwards-compatible migration for older `episodes` schema
"""

import sqlite3
import logging
from config import DATABASE

logger = logging.getLogger(__name__)


def connect():
    return sqlite3.connect(DATABASE, timeout=30)


def create_tables():
    """Create required tables and apply safe migrations for older DBs."""
    with connect() as conn:
        cur = conn.cursor()

        # Anime table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS anime(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE,
                name TEXT,
                image TEXT,
                total INTEGER DEFAULT 0,
                status TEXT,
                quality TEXT,
                genres TEXT
            )
            """
        )

        # Episodes table (ensure includes `episode` column)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS episodes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                anime_code TEXT,
                episode INTEGER,
                file_id TEXT,
                caption TEXT,
                posted INTEGER DEFAULT 0
            )
            """
        )

        # Sessions table (single-row current session)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions(
                id INTEGER PRIMARY KEY,
                admin_id INTEGER,
                anime_code TEXT,
                step TEXT
            )
            """
        )

        # Safe migration: if episodes table exists but missing `episode`, add it
        try:
            cur.execute("PRAGMA table_info(episodes)")
            cols = [r[1] for r in cur.fetchall()]
            if "episode" not in cols:
                logger.info("Migrating episodes table: adding 'episode' column")
                cur.execute("ALTER TABLE episodes ADD COLUMN episode INTEGER")

                # Populate episode sequentially by id
                cur.execute("SELECT id FROM episodes ORDER BY id ASC")
                rows = cur.fetchall()
                for idx, row in enumerate(rows, start=1):
                    cur.execute("UPDATE episodes SET episode=? WHERE id=?", (idx, row[0]))
        except Exception:
            logger.exception("Failed to run episodes table migration")


def add_anime(code, name, image, total, status, quality, genres):
    with connect() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO anime (code, name, image, total, status, quality, genres)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (code, name, image, total, status, quality, genres),
        )


def get_anime(code):
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM anime WHERE code=?", (code,))
        return cur.fetchone()


def add_episode(code, video_id, episode=None):
    """Insert an episode record.

    Args:
        code (str): anime code
        video_id (str): Telegram file_id for the video
        episode (int, optional): episode number; if omitted, use next sequential

    Returns:
        int: episode number inserted
    """
    with connect() as conn:
        cur = conn.cursor()

        if episode is None:
            cur.execute("SELECT COUNT(*) FROM episodes WHERE anime_code=?", (code,))
            ep_number = cur.fetchone()[0] + 1
        else:
            ep_number = int(episode)

        caption = f"{code} {ep_number}-qism"

        cur.execute(
            "INSERT INTO episodes (anime_code, episode, file_id, caption) VALUES (?, ?, ?, ?)",
            (code, ep_number, video_id, caption),
        )

    try:
        update_total(code)
    except Exception:
        logger.exception("Failed to update total after adding episode")

    return ep_number


def get_episodes(code):
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM episodes WHERE anime_code=? ORDER BY episode ASC", (code,))
        return cur.fetchall()


def mark_posted(ep_id):
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE episodes SET posted=1 WHERE id=?", (ep_id,))


def save_session(admin_id, code, step):
    with connect() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT OR REPLACE INTO sessions (id, admin_id, anime_code, step) VALUES (1, ?, ?, ?)",
            (admin_id, code, step),
        )


def get_session():
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM sessions WHERE id=1")
        return cur.fetchone()


def delete_session():
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM sessions")


def update_total(code):
    """Recalculate and update the `total` field on the `anime` row."""
    with connect() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM episodes WHERE anime_code=?", (code,))
        total = cur.fetchone()[0]
        cur.execute("UPDATE anime SET total=? WHERE code=?", (total, code))
    return total
