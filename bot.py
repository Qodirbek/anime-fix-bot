# bot.py

import asyncio
import logging
import re


from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message,
    ContentType
)

from aiogram.filters import Command


from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import (
    State,
    StatesGroup
)


from config import (
    BOT_TOKEN,
    CHANNEL_ID,
    ADMINS
)


from database import (
    create_tables,
    add_anime,
    add_episode,
    save_session,
    get_session,
    get_anime,
    get_episodes,
    delete_session,
    update_total
)


from generator import create_anime_code


from formatter import (
    create_episode_caption,
    create_main_caption,
    parse_main_post,
    create_caption,
    detect_episode
)



logging.basicConfig(
    level=logging.INFO
)



bot = Bot(
    BOT_TOKEN
)


dp = Dispatcher()


async def _send_with_retry(send_coro_factory, max_retries: int = 5):
    """Run a send coroutine factory with retries on Flood/TooManyRequests.

    send_coro_factory: a zero-arg callable returning the coroutine to await (so we
    can recreate it on each retry if needed).
    """
    attempt = 0
    while True:
        try:
            return await send_coro_factory()
        except Exception as e:
            attempt += 1
            # Try to get retry_after from exception attribute if present
            retry_after = None
            if hasattr(e, "retry_after"):
                try:
                    retry_after = int(getattr(e, "retry_after"))
                except Exception:
                    retry_after = None

            # Fallback: parse 'retry after N' from message
            if retry_after is None:
                m = re.search(r"retry after (\d+)", str(e), re.I)
                if m:
                    retry_after = int(m.group(1))

            # If we have a server-specified wait, respect it
            if retry_after:
                wait = retry_after + 1
            else:
                # exponential backoff base 2 with cap
                wait = min(2 ** attempt, 60)

            logging.warning("Send failed (attempt %d/%d): %s — waiting %s seconds", attempt, max_retries, e, wait)

            if attempt >= max_retries:
                logging.exception("Max retries reached while sending message")
                raise

            await asyncio.sleep(wait)



# =====================
# FSM HOLATLAR
# =====================


class AnimePost(StatesGroup):
    main_text = State()
    episodes = State()




# =====================
# ADMIN TEKSHIRISH
# =====================


def is_admin(user_id):

    return user_id in ADMINS





# =====================
# START
# =====================


@dp.message(Command("start"))
async def start(
    message: Message
):

    if not is_admin(message.from_user.id):

        await message.answer(
            "❌ Siz admin emassiz"
        )

        return


    await message.answer(
        """
🎬 Anime Poster Bot

Buyruqlar:

/newpost - yangi anime
/end - kanalga chiqarish
/cancel - bekor qilish
"""
    )





# =====================
# NEW POST
# =====================


@dp.message(
    Command("newpost")
)
async def new_post(
    message: Message,
    state:FSMContext
):


    if not is_admin(
        message.from_user.id
    ):

        return



    await state.clear()



    await message.answer(
"""
📸 Asosiy anime postini yuboring.

Rasm va matnni BIRGA yuboring.

Misol:

Rasm

Takt opus qismati

Jami bo‘lak: 12
Holati: Tugallangan
Sifat: 720p,1080p
Janr: Jangari Sarguzasht Romantic

Keyin qismlarni yuborasiz.
"""
    )

    await state.set_state(
        AnimePost.main_text
    )





# =====================
# ASOSIY POST QABUL
# RASM + MATN BIRGA
# =====================

@dp.message(
    AnimePost.main_text,
    F.photo
)
async def get_main_post(
    message: Message,
    state: FSMContext
):

    # Rasm ID
    photo_id = message.photo[-1].file_id


    # Caption (rasm ostidagi matn)
    text = message.caption


    if not text:

        await message.answer(
            """
❌ Rasm bilan birga matn ham yuboring.

Misol:

Takt opus qismati

Jami bo'lak: 12
Holati: Tugallangan
Sifat: 720p,1080p
Janr: Jangari Sarguzasht Romantic
"""
        )

        return



    # Anime nomi (1-qator)
    lines = text.split("\n")

    name = lines[0].strip()



    # Yangi kod yaratish
    code = create_anime_code(
        name
    )



    # Ma'lumotlarni ajratish
    info = parse_main_post(
        text
    )



    add_anime(

        code=code,

        name=name,

        image=photo_id,

        total=int(
            info.get(
                "total",
                0
            )
        ),

        status=info.get(
            "status",
            "Tugallangan"
        ),

        quality=info.get(
            "quality",
            "720p,1080p"
        ),

        genres=info.get(
            "genres",
            ""
        )

    )



    # Aktiv post saqlash

    save_session(

        message.from_user.id,

        code,

        "episodes"

    )



    await message.answer(

f"""
✅ Asosiy post saqlandi

📮 Anime:
{name}

🔢 Anime KODI:
{code}


Endi qismlarni yuboring.

Qismlar tartib bilan saqlanadi:

1-video → 1-qism
2-video → 2-qism
3-video → 3-qism


Tugatgach:

/end
"""
    )



    await state.set_state(
        AnimePost.episodes
    )

# =========================
# VIDEO QABUL QILISH
# =========================


@dp.message(
    AnimePost.episodes,
    F.video
)
async def get_episode(
    message: Message,
    state: FSMContext
):

    session = get_session()


    if not session:

        await message.answer(
            "❌ Aktiv anime yo'q"
        )

        return



    code = session[2]


    anime = get_anime(code)


    if not anime:

        await message.answer(
            "❌ Anime topilmadi"
        )

        return



    # Captiondan qism aniqlash

    # Try multiple sources for episode detection: caption first, then
    # video filename (some users put episode numbers in the file name).
    episode = None
    if message.caption:
        episode = detect_episode(message.caption)

    if episode is None:
        # message.video may have file_name attribute
        video_file_name = getattr(message.video, "file_name", None)
        if video_file_name:
            episode = detect_episode(video_file_name)


    # Agar topilmasa ketma-ket

    if not episode:

        old = get_episodes(code)

        episode = len(old) + 1



    caption = create_episode_caption(

        anime[2],

        anime[1],

        episode

    )



    add_episode(
        code,
        message.video.file_id,
        episode
    )


    update_total(
        code
    )



    await message.answer(

f"""
✅ {episode}-qism saqlandi

📮 Anime:
{anime[2]}

🔢 Kod:
{code}

Yana yuboring.
Tugatgach:

/end
"""

    )





@dp.message(Command("end"))
async def finish_post(
    message: Message
):

    if not is_admin(
        message.from_user.id
    ):
        return


    session = get_session()


    if not session:

        await message.answer(
            "❌ Tayyor anime yo'q"
        )

        return



    code = session[2]


    anime = get_anime(code)


    episodes = get_episodes(code)



    if not episodes:

        await message.answer(
            "❌ Qismlar yo'q"
        )

        return



    total = len(episodes)



    await message.answer(

f"""
📤 Kanalga chiqarilmoqda

🎬 {anime[2]}

🔢 Kod:
{anime[1]}

📦 Jami:
{total} ta qism
"""

    )



    try:


        # Asosiy post


        await _send_with_retry(lambda: bot.send_photo(
            chat_id=CHANNEL_ID,
            photo=anime[3],
            caption=create_main_caption(anime[2], anime[1], total, anime[5], anime[6], anime[7]),
        ))

        await asyncio.sleep(3)




        # Qismlar


        for ep in episodes:


            await _send_with_retry(lambda: bot.send_video(
                chat_id=CHANNEL_ID,
                video=ep[3],
                caption=create_episode_caption(anime[2], anime[1], ep[2]),
            ))

            await asyncio.sleep(2)




        delete_session()



        await message.answer(

"""
✅ Tayyor!

Asosiy post va barcha qismlar kanalga yuborildi.
"""

        )



    except Exception as e:


        await message.answer(

f"""
❌ Kanalga yuborishda xato:

{e}

Tekshiring:
- Bot kanalga admin qilinganmi?
- CHANNEL_ID to'g'rimi?
"""

        )





# =========================
# CANCEL
# =========================


@dp.message(
    Command("cancel")
)
async def cancel(

    message: Message,

    state: FSMContext

):


    await state.clear()


    delete_session()


    await message.answer(
        "❌ Bekor qilindi"
    )






# =========================
# BOT ISHGA TUSHIRISH
# =========================


async def main():


    create_tables()


    print(
        "Anime Poster Bot ishga tushdi..."
    )


    await dp.start_polling(
        bot
    )




if __name__=="__main__":

    asyncio.run(main())