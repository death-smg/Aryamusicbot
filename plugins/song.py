import logging
import os

from pyrogram import filters

from core.clients import bot
from utils import ytdl
from utils.clip import fetch
from utils.helpers import esc

LOGGER = logging.getLogger("song")


@bot.on_message(filters.command("song"))
async def song_cmd(_, message):
    q = " ".join(message.command[1:]).strip()
    if not q and message.reply_to_message and message.reply_to_message.text:
        q = message.reply_to_message.text.strip()
    if not q:
        return await message.reply_text("❌ Usage: <code>/song name or link</code>")
    m = await message.reply_text("🔎 <b>Searching...</b>")
    try:
        info = await ytdl.search(q)
        if not info or info["is_live"]:
            return await m.edit_text("❌ No downloadable result.")
        if info["duration"] > 3600:
            return await m.edit_text("❌ Track is longer than 1 hour.")
        await m.edit_text("📥 <b>Downloading...</b>")
        path = await ytdl.download_audio(info["link"], info["id"])
        thumb = await fetch(info["thumb"], f"cache/{info['id']}.jpg")
        await m.edit_text("📤 <b>Uploading...</b>")
        await message.reply_audio(
            path, title=info["title"][:60], duration=info["duration"],
            performer="ARYAMUSICBOT", thumb=thumb, caption=f"🎵 {esc(info['title'][:80])}",
        )
        await m.delete()
    except Exception as e:
        LOGGER.error("song failed: %s", e)
        await m.edit_text(f"❌ Failed: <code>{esc(str(e)[:150])}</code>")
