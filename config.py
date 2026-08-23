# config.py

import os
from dotenv import load_dotenv


# .env fayldan ma'lumotlarni yuklash
load_dotenv()


# Telegram bot tokeni
BOT_TOKEN = os.getenv(
    "BOT_TOKEN"
)


# Kanal username yoki ID

# Misol:
# @animekanal
# yoki
# -1001234567890

CHANNEL_ID = os.getenv(
    "CHANNEL_ID"
)



# Bot admin ID

# Bir nechta admin bo‘lishi mumkin

ADMINS = [

    int(x)

    for x in os.getenv(
        "ADMINS",
        ""
    ).split(",")

    if x.strip()

]



# Database nomi

DATABASE = "database.db"



# Format sozlamalari


DEFAULT_STATUS = "Tugallangan"

DEFAULT_QUALITY = "720p, 1080p"




# Fayllar joylashuvi

MEDIA_FOLDER = "media"


IMAGE_FOLDER = "images"



# Kanalga yuborish rejimi

AUTO_POST = True