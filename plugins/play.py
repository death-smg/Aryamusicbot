import logging
import os

from pyrogram import filters

import config
from core.clients import bot
from core.player import NoActiveGroupCall, Track, cleanup, get_lock, queues, start_track, st
from utils import ytdl
from utils.assistant import ensure_assistant
from utils.helpers import esc, fmt_dur, mention
from utils.nowplaying import send_now_playing

LOGGER = logging.getLogger("play")


@bot.on_message(filters.command(["play", "vplay"]) & filters.group)
async def play_cmd(_, message):
    if not message.from_user:
        return await message.reply_text("❌ Anonymous admin mode is on. Please use a normal account.")
    cid = message.chat.id
    video_cmd = message.command[0].lower() == "vplay"
    reply = message.reply_to_message
    media = None
    if reply:
        media = reply.audio or reply.voice or reply.video
    query = " ".join(message.command[1:]).strip()
    if not query and reply and reply.text:
        query = reply.text.strip()
    if not media and not query:
        return await message.reply_text(
            "❌ <b>Usage:</b>\n<code>/play song name or link</code>\n<code>/vplay song name or link</code>\nor reply to an audio/video file."
        )

    m = await message.reply_text("🔎 <b>Processing...</b>")
    ok, err = await ensure_assistant(message.chat)
    if not ok:
        return await m.edit_text(err)

    user = message.from_user
    try:
        if media:
            await m.edit_text("📥 <b>Downloading file...</b>")
            path = await reply.download(file_name="downloads/")
            title = getattr(media, "title", None) or getattr(media, "file_name", None) or "Telegram File"
            track = Track(
                title=title, duration=getattr(media, "duration", 0) or 0,
                vid=f"tg{abs(cid)}{reply.id}", link="", thumb=None,
                requested_by=mention(user), user_id=user.id,
                video=video_cmd and bool(reply.video), file=path,
            )
        else:
            info = await ytdl.search(query)
            if not info:
                return await m.edit_text("❌ No results found.")
            if info["is_live"]:
                return await m.edit_text("❌ Live streams are not supported.")
            if info["duration"] and info["duration"] > config.DURATION_LIMIT:
                return await m.edit_text(
                    f"❌ Track is too long. Limit: <b>{config.DURATION_LIMIT // 60} min</b>."
                )
            track = Track(
                title=info["title"], duration=info["duration"], vid=info["id"] + ("_v" if video_cmd else ""),
                link=info["link"], thumb=info["thumb"], requested_by=mention(user),
                user_id=user.id, video=video_cmd,
            )
            # clip/cache key must stay the song id; audio cache uses id too
            track.vid = info["id"]
    except Exception as e:
        LOGGER.error("lookup failed: %s", e)
        return await m.edit_text(f"❌ Couldn't fetch the track.\n<code>{esc(str(e)[:150])}</code>")

    started = False
    async with get_lock(cid):
        q = queues.setdefault(cid, [])
        q.append(track)
        pos = len(q) - 1
        if pos == 0:
            await m.edit_text("⏳ <b>Starting stream...</b>")
            try:
                await start_track(cid, track)
                started = True
            except Exception as e:
                LOGGER.error("start failed: %s", e)
                if isinstance(e, NoActiveGroupCall) or "group call" in str(e).lower():
                    txt = "❌ <b>No active voice chat.</b> Start a voice chat in this group first, then use /play."
                else:
                    txt = f"❌ Stream error:\n<code>{esc(str(e)[:200])}</code>"
                await cleanup(cid)
                return await m.edit_text(txt)
    if started:
        st(cid)
        try:
            await m.delete()
        except Exception:
            pass
        await send_now_playing(cid, track)
    else:
        await m.edit_text(
            f"✅ <b>Added to queue #{pos}</b>\n🎵 {esc(track.title[:60])}\n⏱ {fmt_dur(track.duration)}"
        )
