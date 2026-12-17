import asyncio
import glob
import importlib
import logging
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0, ROOT)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.FileHandler("logs.txt"), logging.StreamHandler()],
)
logging.getLogger("pyrogram").setLevel(logging.WARNING)
LOGGER = logging.getLogger("main")

import config  # noqa: E402
from pyrogram import idle  # noqa: E402

from core import database as db  # noqa: E402
from core.clients import assistant, bot, call  # noqa: E402
import core.player  # noqa: E402,F401  (registers PyTgCalls handlers)


def load_plugins():
    for f in sorted(glob.glob("plugins/*.py")):
        name = os.path.basename(f)[:-3]
        if name.startswith("_"):
            continue
        importlib.import_module(f"plugins.{name}")
        LOGGER.info("Loaded plugin: %s", name)


async def cleaner():
    while True:
        await asyncio.sleep(3600)
        now = time.time()
        for folder, age in (("downloads", 3 * 3600), ("cache", 24 * 3600)):
            for f in glob.glob(f"{folder}/*"):
                try:
                    if now - os.path.getmtime(f) > age:
                        os.remove(f)
                except Exception:
                    pass


async def main():
    for k in ("API_ID", "API_HASH", "BOT_TOKEN", "STRING_SESSION", "MONGO_URL", "OWNER_ID"):
        if not getattr(config, k):
            raise SystemExit(f"Missing config: {k} (check your .env)")
    await db.ping()
    await db.load_cache()
    load_plugins()
    await bot.start()
    await assistant.start()
    await call.start()
    asyncio.create_task(cleaner())
    LOGGER.info("%s started as @%s | assistant: %s", config.BOT_NAME, bot.me.username, assistant.me.first_name)
    if config.LOG_GROUP_ID:
        try:
            await bot.send_message(config.LOG_GROUP_ID, f"✅ <b>{config.BOT_NAME}</b> started.")
        except Exception as e:
            LOGGER.warning("Log group not reachable: %s", e)
    await idle()
    await bot.stop()
    await assistant.stop()


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
