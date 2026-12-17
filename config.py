import os
from dotenv import load_dotenv

load_dotenv()


def _int(key, default=0):
    try:
        return int(os.getenv(key, default))
    except ValueError:
        return default


BOT_NAME = "ARYAMUSICBOT"
API_ID = _int("API_ID")
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
STRING_SESSION = os.getenv("STRING_SESSION", "")
MONGO_URL = os.getenv("MONGO_URL", "")
OWNER_ID = _int("OWNER_ID")
LOG_GROUP_ID = _int("LOG_GROUP_ID")
SUPPORT_CHAT = os.getenv("SUPPORT_CHAT", "")
UPDATES_CHANNEL = os.getenv("UPDATES_CHANNEL", "")
START_IMG = os.getenv("START_IMG", "")
DURATION_LIMIT = _int("DURATION_LIMIT", 180) * 60  # seconds
COOKIES_FILE = os.getenv("COOKIES_FILE", "cookies.txt")

YT_API = os.getenv("YT_API", "https://yt.pkcoder.dpdns.org/")
