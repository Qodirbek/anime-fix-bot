# generator.py

import random
import sqlite3


DB_NAME = "database.db"


def create_database():
    """
    Kodlar jadvalini yaratish
    """
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS anime_codes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        anime_name TEXT
    )
    """)

    conn.commit()
    conn.close()


def get_used_codes():
    """
    Ishlatilgan kodlarni olish
    """
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "SELECT code FROM anime_codes"
    )

    data = cur.fetchall()

    conn.close()

    return [x[0] for x in data]


def generate_code():
    """
    #001 dan #999 gacha yangi kod yaratadi
    """

    create_database()

    used = get_used_codes()


    while True:

        number = random.randint(1,999)

        code = f"#{number:03d}"


        if code not in used:
            return code



def save_code(code, anime_name):
    """
    Yangi anime kodini saqlash
    """

    conn = sqlite3.connect(DB_NAME)

    cur = conn.cursor()


    cur.execute("""
    INSERT INTO anime_codes(code, anime_name)
    VALUES(?,?)
    """,
    (
        code,
        anime_name
    ))


    conn.commit()
    conn.close()



def create_anime_code(anime_name):
    """
    Tayyor funksiya

    Ishlatish:

    code = create_anime_code(
        "Takt opus qismati"
    )

    """

    code = generate_code()

    save_code(
        code,
        anime_name
    )

    return code