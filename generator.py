# generator.py

import sqlite3
from config import DATABASE


# =========================
# DATABASE CONNECT
# =========================

def connect():

    return sqlite3.connect(
        DATABASE
    )



# =========================
# KOD MAVJUDLIGINI TEKSHIRISH
# =========================

def code_exists(code):

    conn = connect()
    cur = conn.cursor()


    cur.execute(
        """
        SELECT id
        FROM anime
        WHERE code=?
        """,
        (code,)
    )


    result = cur.fetchone()


    conn.close()


    return result is not None




# =========================
# YANGI KOD GENERATOR
# =========================

def generate_code():

    """
    #001 - #999 oralig'ida
    bo'sh kod topadi
    """


    for number in range(1, 1000):


        code = f"#{number:03d}"



        if not code_exists(code):

            return code



    raise Exception(
        "❌ Barcha anime kodlari band"
    )




# =========================
# KOD YARATISH
# =========================

def create_anime_code(
        anime_name
):

    """
    Ishlatish:

    code = create_anime_code(
        'Takt opus qismati'
    )

    Natija:

    #001
    """



    code = generate_code()



    return code