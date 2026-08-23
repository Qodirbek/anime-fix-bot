"""
Database utilities for the Anime Poster Bot (PostgreSQL version).
"""

import logging
import os
from contextlib import contextmanager
from typing import Any, List, Optional, Tuple
import psycopg2

try:
    from config import DATABASE_URL
except ImportError:
    DATABASE_URL = os.getenv("DATABASE_URL")

logger = logging.getLogger(__name__)


def connect():
    """PostgreSQL bazasiga ulanish yaratish."""
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL muhit o'zgaruvchisi topilmadi!")
    return psycopg2.connect(DATABASE_URL)


@contextmanager
def get_db():
    """Tranzaksiyalarni boshqaruvchi context manager."""
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        conn.close()


def create_tables() -> None:
    """Jadvallarni yaratish va migratsiyalarni bajarish."""
    with get_db() as conn:
        cur = conn.cursor()

        # Anime jadvali
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS anime (
                id SERIAL PRIMARY KEY,
                code VARCHAR(50) UNIQUE NOT NULL,
                name TEXT,
                image TEXT,
                total INTEGER DEFAULT 0,
                status TEXT DEFAULT 'Tugallangan',
                quality TEXT DEFAULT '720p, 1080p',
                genres TEXT
            )
            """
        )

        # Episodes jadvali
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS episodes (
                id SERIAL PRIMARY KEY,
                anime_code VARCHAR(50) NOT NULL,
                episode INTEGER,
                file_id TEXT NOT NULL,
                caption TEXT,
                posted INTEGER DEFAULT 0,
                FOREIGN KEY (anime_code) REFERENCES anime(code) ON DELETE CASCADE
            )
            """
        )

        # Sessions jadvali
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                admin_id BIGINT,
                anime_code VARCHAR(50),
                step TEXT
            )
            """
        )

        # Migratsiya: epizod ustunini xavfsiz tekshirish va qo'shish
        try:
            cur.execute(
                """
                ALTER TABLE episodes 
                ADD COLUMN IF NOT EXISTS episode INTEGER;
                """
            )
        except Exception:
            logger.exception("Episodes jadvali migratsiyasida xatolik")


def add_anime(
    code: str,
    name: str,
    image: str,
    total: int = 0,
    status: str = "Tugallangan",
    quality: str = "720p, 1080p",
    genres: str = "",
) -> bool:
    """Anime ma'lumotlarini qo'shish yoki yangilash."""
    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO anime (code, name, image, total, status, quality, genres)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT(code) DO UPDATE SET
                    name = EXCLUDED.name,
                    image = EXCLUDED.image,
                    total = EXCLUDED.total,
                    status = EXCLUDED.status,
                    quality = EXCLUDED.quality,
                    genres = EXCLUDED.genres
                """,
                (str(code), name, image, total, status, quality, genres),
            )
        return True
    except Exception as e:
        logger.error(f"Failed to add anime #{code}: {e}")
        return False


def get_anime(code: str) -> Optional[Tuple[Any, ...]]:
    """Kodi bo'yicha anime ma'lumotlarini olish."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, code, name, image, total, status, quality, genres FROM anime WHERE code = %s",
            (str(code),),
        )
        return cur.fetchone()


def add_episode(
    code: str, video_id: str, episode: Optional[int] = None
) -> int:
    """Qism (epizod) ma'lumotlarini bazaga saqlash."""
    str_code = str(code)
    with get_db() as conn:
        cur = conn.cursor()

        if episode is None:
            cur.execute(
                "SELECT COUNT(*) FROM episodes WHERE anime_code = %s",
                (str_code,),
            )
            ep_number = cur.fetchone()[0] + 1
        else:
            ep_number = int(episode)

        caption = f"{str_code} {ep_number}-qism"

        cur.execute(
            """
            INSERT INTO episodes (anime_code, episode, file_id, caption)
            VALUES (%s, %s, %s, %s)
            """,
            (str_code, ep_number, video_id, caption),
        )

    try:
        update_total(str_code)
    except Exception:
        logger.exception("Failed to update total after adding episode")

    return ep_number


def get_episodes(code: str) -> List[Tuple[Any, ...]]:
    """Anime kodi bo'yicha barcha qismlarni tartib bilan olish."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, anime_code, episode, file_id, caption, posted FROM episodes WHERE anime_code = %s ORDER BY episode ASC",
            (str(code),),
        )
        return cur.fetchall()


def mark_posted(ep_id: int) -> bool:
    """Qismni chop etilgan deb belgilash."""
    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE episodes SET posted = 1 WHERE id = %s", (ep_id,)
            )
        return True
    except Exception as e:
        logger.error(f"Failed to mark episode {ep_id} as posted: {e}")
        return False


def save_session(admin_id: int, code: str, step: str) -> bool:
    """Admin sessiyasini saqlash yoki yangilash."""
    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO sessions (id, admin_id, anime_code, step)
                VALUES (1, %s, %s, %s)
                ON CONFLICT(id) DO UPDATE SET
                    admin_id = EXCLUDED.admin_id,
                    anime_code = EXCLUDED.anime_code,
                    step = EXCLUDED.step
                """,
                (admin_id, str(code), step),
            )
        return True
    except Exception as e:
        logger.error(f"Failed to save session: {e}")
        return False


def get_session() -> Optional[Tuple[Any, ...]]:
    """Aktiv sessiya holatini olish."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, admin_id, anime_code, step FROM sessions WHERE id = 1"
        )
        return cur.fetchone()


def delete_session() -> bool:
    """Sessiyani o'chirish."""
    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM sessions WHERE id = 1")
        return True
    except Exception as e:
        logger.error(f"Failed to delete session: {e}")
        return False


def update_total(code: str) -> int:
    """Anime qismlari sonini qayta hisoblab yangilash."""
    str_code = str(code)
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM episodes WHERE anime_code = %s", (str_code,)
        )
        total = cur.fetchone()[0]
        cur.execute(
            "UPDATE anime SET total = %s WHERE code = %s", (total, str_code)
        )
    return total