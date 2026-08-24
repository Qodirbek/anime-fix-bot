# generator.py

from database import get_anime


# =========================
# KOD MAVJUDLIGINI TEKSHIRISH
# =========================

def code_exists(code: str) -> bool:
    """
    Kodu PostgreSQL bazasida mavjudligini tekshirish.
    """
    return get_anime(code) is not None


# =========================
# YANGI KOD GENERATOR
# =========================

def generate_code() -> str:
    """
    #001 - #999 oralig'ida
    bo'sh kod topadi.
    """
    for number in range(1, 1000):
        code = f"#{number:03d}"

        if not code_exists(code):
            return code

    raise Exception("❌ Barcha anime kodlari band")


# =========================
# KOD YARATISH
# =========================

def create_anime_code(anime_name: str) -> str:
    """
    Yangi anime uchun kod yaratadi.

    Ishlatish:
    code = create_anime_code('Takt opus qismati')

    Natija:
    #001
    """
    code = generate_code()

    return code