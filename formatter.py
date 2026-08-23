# formatter.py

import re



# ==========================
# MATN TOZALASH
# ==========================


def clean_text(text):

    if not text:
        return ""

    text = text.replace(
        "\r",
        ""
    )

    return text.strip()





# ==========================
# JANR FORMAT
# ==========================


def format_genres(genres):

    if not genres:
        return ""


    genres = genres.replace(
        ",",
        " "
    )


    words = genres.split()


    result=[]


    for word in words:

        word=word.strip()


        if word:

            if not word.startswith("#"):

                word="#"+word


            result.append(word)



    return " ".join(result)





# ==========================
# QISM ANIQLASH
# ==========================


def detect_episode(text):

    if not text:

        return 1



    patterns=[

        r"(\d+)\s*[-]?\s*qism",

        r"qism\s*(\d+)",

        r"episode\s*(\d+)",

        r"ep\s*(\d+)",

        r"#(\d+)"

    ]



    for pattern in patterns:


        result=re.search(

            pattern,

            text,

            re.IGNORECASE

        )


        if result:

            return int(
                result.group(1)
            )



    return 1






# ==========================
# ASOSIY POST PARSE
# ==========================


def parse_main_post(text):


    data={}


    lines=text.split("\n")



    if lines:

        data["name"]=lines[0].strip()



    for line in lines:


        line=line.strip()



        if "Jami" in line:

            nums=re.findall(
                r"\d+",
                line
            )


            if nums:

                data["total"]=int(
                    nums[0]
                )



        elif "Holati" in line:

            data["status"]=line.split(":")[-1].strip()



        elif "Sifat" in line:

            data["quality"]=line.split(":")[-1].strip()



        elif "Janr" in line:

            data["genres"]=line.split(":")[-1].strip()



        elif "KODI" in line:

            code=re.search(
                r"#\d+",
                line
            )

            if code:

                data["code"]=code.group()



    return data







# ==========================
# ASOSIY POST CAPTION
# ==========================


def create_main_caption(

        name,

        code,

        total,

        status,

        quality,

        genres

):


    genres=format_genres(
        genres
    )



    caption=f"""
📮 {name} {code}

╭──────────────────╮
├ Anime KODI: {code}
├ Jami bo‘lak: {total}
├ Holati: 🔹{status}
├ Sifat: {quality}
├ Janr: {genres}
╰──────────────────╯
"""


    return caption.strip()







# ==========================
# QISM CAPTION
# ==========================


def create_episode_caption(

        name,

        code,

        episode

):


    caption=f"""
{name}
{code} {episode}-qism
"""


    return caption.strip()







# ==========================
# VIDEO NOMI TOZALASH
# ==========================


def clean_episode_name(text):


    if not text:

        return ""



    text=text.replace(
        "_",
        " "
    )


    text=text.replace(
        ".",
        " "
    )


    return text.strip()

def create_caption(
        name,
        code,
        episode=None,
        total=0,
        status="Tugallangan",
        quality="720p,1080p",
        genres=""
):

    # Qism uchun
    if episode is not None:

        return create_episode_caption(
            name,
            code,
            episode
        )


    # Asosiy post uchun
    return create_main_caption(
        name,
        code,
        total,
        status,
        quality,
        genres
    )