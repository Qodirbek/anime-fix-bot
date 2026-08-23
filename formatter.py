import re
import unicodedata
from typing import Any, Dict, Optional, Tuple


def normalize_text(text: str) -> str:
    """Unicode simvollarni standart holatga keltirib, kichik harflarga o'tkazadi."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    return text.lower()


def extract_code(text: str) -> Optional[str]:
    """Matndan anime/kino kodini ajratib oladi (#243, kodi: 243, kod: 243)."""
    if not text:
        return None

    # 1. Aniq prefiksli kodlar (kodi: 243, kod 243)
    match = re.search(
        r"(?:kodi|kod|code)\s*[:=\-]?\s*#?(\d{1,6})\b", text, re.IGNORECASE
    )
    if match:
        return match.group(1)

    # 2. Xashtag bilan kelgan kodlar (#243) - #bos va #qism bundan mustasno
    hashtags = re.findall(r"#(\d{1,6})\b", text)
    if hashtags:
        return hashtags[0]

    return None


def detect_episode(text: str) -> Optional[int]:
    """Matndan qism (epizod) raqamini aniqlaydi."""
    if not text:
        return None

    norm = normalize_text(text).replace("—", "-").replace("–", "-")

    # Video sifatlarini (720p, 1080p, 4k) qism raqami bilan chalkashtirmaslik uchun o'chiramiz
    cleaned = re.sub(r"(?i)\b(?:\d{3,4}p|[248]k|x26[45]|10bit|hdr)\b", "", norm)

    # 1. Qavs ichidagi formatlar: [24], (24), [24-qism]
    m_bracket = re.search(
        r"[\[\(]\s*(\d{1,4})\s*(?:[-_ ]*\s*[a-zа-яo'g'ʻ`-]+)?[\]\)]", cleaned
    )
    if m_bracket:
        return int(m_bracket.group(1))

    # 2. Kalit so'zlar bilan kelgan formatlar
    patterns = [
        r"(\d{1,4})\s*[-_ ]*\s*(?:q(?:is)?m|қисм|серия|сер|ep(?:isode)?|part)\b",
        r"(?:q(?:is)?m|қисм|серия|сер|ep(?:isode)?|part)\s*[:\-]?\s*(\d{1,4})\b",
        r"(\d{1,4})\s*/\s*\d{1,4}",
        r"video_(\d{1,4})\b",
    ]

    for pattern in patterns:
        m = re.search(pattern, cleaned)
        if m:
            try:
                num = int(m.group(1))
                if num > 0:
                    return num
            except ValueError:
                continue

    # 3. Yakka raqamlar (agar matnda qism so'zi bo'lsa)
    for m in re.finditer(r"(?<!\d)(\d{1,4})(?!\d)", cleaned):
        num = int(m.group(1))
        if num in (240, 360, 480, 576, 720, 1080, 1440, 2160):
            continue
        if 0 < num < 2000 and ("qism" in cleaned or "ep" in cleaned):
            return num

    return None


def extract_post_info(text: str) -> Tuple[Optional[str], Optional[int], bool]:
    """
    Post matnidan bir vaqtning o'zida:
    - Kod
    - Qism raqami
    - Asosiy post (#bos) ekanligini aniqlaydi.
    """
    if not text:
        return None, None, False

    norm = normalize_text(text)

    code = extract_code(text)
    is_main = "#bos" in norm

    if is_main:
        episode = None
    else:
        episode = detect_episode(text)

    return code, episode, is_main


def parse_main_post(text: str) -> Dict[str, Any]:
    """Asosiy post matnidan ma'lumotlarni ajratib oladi."""
    if not text:
        return {}

    norm_text = normalize_text(text)

    data = {
        "total": 0,
        "status": "Tugallangan",
        "quality": "720p, 1080p",
        "genres": "",
    }

    total_match = re.search(
        r"(?:jami|umumiy|bo[ʻ'a`]lak|qism|episodes?)\s*[:\-]?\s*(\d+)",
        norm_text,
    )
    if total_match:
        try:
            data["total"] = int(total_match.group(1))
        except ValueError:
            pass

    status_match = re.search(r"(?:holati|status)\s*[:\-]\s*(.+)", text, re.I)
    if status_match:
        data["status"] = status_match.group(1).split("\n")[0].strip()

    quality_match = re.search(r"(?:sifat|quality)\s*[:\-]\s*(.+)", text, re.I)
    if quality_match:
        data["quality"] = quality_match.group(1).split("\n")[0].strip()

    genres_match = re.search(
        r"(?:janr|genre|janri)\s*[:\-]\s*(.+)", text, re.I
    )
    if genres_match:
        data["genres"] = genres_match.group(1).split("\n")[0].strip()

    return data


def create_main_caption(
    name: str,
    code: str,
    total: int = 0,
    status: str = "Tugallangan",
    quality: str = "720p, 1080p",
    genres: str = "",
) -> str:
    """Asosiy anime posti uchun shablon."""
    return f"""📮 Anime KODI: {code} #bos

╭──────────────────╮
├ Nomi: {name}
├ Jami bo‘lak: {total}
├ Holati: 🔹{status}
├ Sifat: {quality}
├ Janr: {genres}
╰──────────────────╯""".strip()


def create_episode_caption(name: str, code: str, episode: int) -> str:
    """Alohida epizod uchun shablon."""
    return f"""🎬 {name}

📺 Anime KODI: {code}
🎬 {episode}-qism""".strip()


def create_caption(
    name: str,
    code: str,
    episode: Optional[int] = None,
    total: int = 0,
    status: str = "Tugallangan",
    quality: str = "720p, 1080p",
    genres: str = "",
) -> str:
    """Universal caption generator."""
    if episode:
        return create_episode_caption(name, code, episode)
    return create_main_caption(name, code, total, status, quality, genres)