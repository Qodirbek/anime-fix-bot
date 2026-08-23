# formatter.py

import re
import unicodedata



# =========================
# UNICODE NORMALIZER
# formatter.py

import re
import unicodedata


# =========================
# UNICODE NORMALIZER
# =========================


def normalize_text(text):
    if not text:
        return ""

    result = ""
    for ch in text:
        try:
            # convert numeric-like unicode characters to digits
            if ch.isdigit():
                result += str(unicodedata.digit(ch))
            else:
                result += ch
        except Exception:
            result += ch

    return result.lower()



# =========================
# EPISODE ANIQLASH
# =========================


def detect_episode(text):
    if not text:
        return None

    text = normalize_text(text)

    # normalize dash variants
    text = text.replace("—", "-")
    text = text.replace("–", "-")

    # Try bracketed formats first: [24], [24-qism], (24)
    m = re.search(r"[\[\(]\s*(\d{1,3})\s*(?:[-–—_]\s*[a-zа-яёқмисгёй-]+)?[\]\)]", text, re.I)
    if m:
        return int(m.group(1))

    # Common labeled formats: 24-qism, 24 qism, qism 24, ep 24, episode:24, #24
    patterns = [
        r"(\d{1,3})\s*[-_ ]+\s*(?:q(?:is)?m|қисм|серия|ep|episode|part)\b",
        r"(?:q(?:is)?m|қисм|серия|ep|episode|part)\s*[:\-]?\s*(\d{1,3})\b",
        r"#\s*(\d{1,3})\b",
        r"(\d{1,3})\s*/\s*\d{1,3}",
    ]

    for pattern in patterns:
        m = re.search(pattern, text, re.I)
        if m:
            try:
                num = int(m.group(1))
            except Exception:
                continue
            if num > 0:
                return num

    # Fallback: any small number not part of a longer digit sequence
    # Use digit lookaround to catch numbers in filenames like video_24.mp4
    for m in re.finditer(r"(?<!\d)(\d{1,3})(?!\d)", text):
        num = int(m.group(1))
        # ignore common video resolution numbers
        if num in (240, 360, 480, 720, 1080, 1440, 2160):
            continue
        if 0 < num < 1000:
            return num

    return None



# =========================
# MAIN POST PARSER
# =========================


def parse_main_post(text):
    if not text:
        return {}

    text = normalize_text(text)

    data = {
        "total": 0,
        "status": "Tugallangan",
        "quality": "720p,1080p",
        "genres": "",
    }

    total = re.search(r"(jami|umumiy|bolak|bo.lak).*?(\d+)", text)
    if total:
        try:
            data["total"] = int(total.group(2))
        except Exception:
            pass

    status = re.search(r"(holati|status)\s*[:\-]\s*(.+)", text)
    if status:
        data["status"] = status.group(2).strip()

    quality = re.search(r"(sifat|quality)\s*[:\-]\s*(.+)", text)
    if quality:
        data["quality"] = quality.group(2).strip()

    genres = re.search(r"(janr|genre)\s*[:\-]\s*(.+)", text)
    if genres:
        data["genres"] = genres.group(2).strip()

    return data


def create_main_caption(

        name,

        code,

        total,

        status,

        quality,

        genres

):


    return f"""
📮 Anime KODI: {code}


╭──────────────────╮
├ Nomi: {name}
├ Jami bo‘lak: {total}
├ Holati: 🔹{status}
├ Sifat: {quality}
├ Janr: {genres}
╰──────────────────╯
"""






# =========================
# EPISODE CAPTION
# =========================


def create_episode_caption(

        name,

        code,

        episode

):


    return f"""

{name}

📺 Anime KODI: {code}

🎬 {episode}-qism

"""





# =========================
# UNIVERSAL CAPTION
# =========================


def create_caption(

        name,

        code,

        episode=None,

        total=0,

        status="Tugallangan",

        quality="720p,1080p",

        genres=""

):


    if episode:


        return create_episode_caption(

            name,

            code,

            episode

        )


    return create_main_caption(

        name,

        code,

        total,

        status,

        quality,

        genres

    )