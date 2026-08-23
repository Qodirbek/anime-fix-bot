# database.py


import sqlite3

from config import DATABASE




def connect():

    return sqlite3.connect(
        DATABASE
    )




def create_tables():

    conn = connect()

    cur = conn.cursor()



    # Anime asosiy ma'lumotlari

    cur.execute("""
    CREATE TABLE IF NOT EXISTS anime(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        code TEXT UNIQUE,

        name TEXT,

        image TEXT,

        total INTEGER,

        status TEXT,

        quality TEXT,

        genres TEXT

    )
    """)




    # Qismlar

    cur.execute("""
    CREATE TABLE IF NOT EXISTS episodes(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        anime_code TEXT,

        episode INTEGER,

        file_id TEXT,

        caption TEXT,

        posted INTEGER DEFAULT 0

    )
    """)




    # Ishlayotgan post

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sessions(

        id INTEGER PRIMARY KEY,

        admin_id INTEGER,

        anime_code TEXT,

        step TEXT

    )
    """)



    conn.commit()

    conn.close()






# =========================
# ANIME
# =========================



def add_anime(
        code,
        name,
        image,
        total,
        status,
        quality,
        genres
):

    conn=connect()

    cur=conn.cursor()



    cur.execute("""
    INSERT INTO anime
    (
    code,
    name,
    image,
    total,
    status,
    quality,
    genres
    )

    VALUES(?,?,?,?,?,?,?)

    """,

    (
        code,
        name,
        image,
        total,
        status,
        quality,
        genres
    ))



    conn.commit()

    conn.close()






def get_anime(code):

    conn=connect()

    cur=conn.cursor()



    cur.execute(
        """
        SELECT *

        FROM anime

        WHERE code=?
        """,

        (code,)
    )


    data=cur.fetchone()


    conn.close()


    return data






# =========================
# EPISODE
# =========================



def add_episode(

        code,

        episode,

        file_id,

        caption

):


    conn=connect()

    cur=conn.cursor()



    cur.execute("""
    INSERT INTO episodes

    (
    anime_code,
    episode,
    file_id,
    caption
    )

    VALUES(?,?,?,?)

    """,

    (
        code,
        episode,
        file_id,
        caption
    ))



    conn.commit()

    conn.close()







def get_episodes(code):


    conn=connect()

    cur=conn.cursor()



    cur.execute("""

    SELECT *

    FROM episodes

    WHERE anime_code=?

    ORDER BY episode ASC

    """,

    (code,))



    data=cur.fetchall()



    conn.close()



    return data








def mark_posted(ep_id):


    conn=connect()

    cur=conn.cursor()


    cur.execute("""

    UPDATE episodes

    SET posted=1

    WHERE id=?

    """,

    (ep_id,))


    conn.commit()

    conn.close()








# =========================
# SESSION
# =========================



def save_session(
        admin_id,
        code,
        step
):

    conn=connect()

    cur=conn.cursor()



    cur.execute("""

    INSERT OR REPLACE INTO sessions

    (
    id,
    admin_id,
    anime_code,
    step
    )

    VALUES(1,?,?,?)

    """,

    (
        admin_id,
        code,
        step
    ))



    conn.commit()

    conn.close()





def get_session():

    conn=connect()

    cur=conn.cursor()



    cur.execute("""

    SELECT *

    FROM sessions

    WHERE id=1

    """)



    data=cur.fetchone()



    conn.close()


    return data





def delete_session():

    conn=connect()

    cur=conn.cursor()


    cur.execute(
        "DELETE FROM sessions"
    )


    conn.commit()

    conn.close()