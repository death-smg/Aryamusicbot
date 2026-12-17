import logging

from pyrogram.types import InlineKeyboardButton as B, InlineKeyboardMarkup as M

import config
from core import database as db
from core.clients import bot
from core.player import states
from utils.clip import make_clip
from utils.fonts import bt, sc
from utils.helpers import esc, fmt_dur

LOGGER = logging.getLogger("nowplaying")


def caption(t):
    return (
        f"<b>{sc('Now Playing')} ♪</b>\n"
        f"<blockquote expandable>"
        f"🎵 <u>{sc('Title')}</u>: {esc(t.title[:60])}\n"
        f"⏱ <u>{sc('Duration')}</u>: {fmt_dur(t.duration)} {sc('min')}\n"
        f"👤 <u>{sc('Requested')}</u>: {t.requested_by}\n"
        f"{'🎬' if t.video else '🎧'} <u>{sc('Mode')}</u>: {sc('Video' if t.video else 'Audio')}"
        f"</blockquote>"
    )


def buttons(cid):
    def b(icon, act):
        return B(icon, callback_data=f"ctl|{act}|{cid}")

    return M(
        [
            [b("⏸", "pause"), b("▶️", "resume"), b("⏭", "skip"), b("⏹", "stop")],
            [b("🔇", "mute"), b("🔊", "unmute"), b("🔀", "shuffle"), b("🔁", "loop")],
            [B(f"📜 {bt('Queue')}", callback_data=f"ctl|queue|{cid}"), b("✖️", "close")],
        ]
    )


async def send_now_playing(cid, track):
    cap, kb = caption(track), buttons(cid)
    clip = await make_clip(track)
    msg = None
    try:
        if clip:
            msg = await bot.send_video(
                cid, clip, caption=cap, duration=24, width=854, height=480,
                supports_streaming=True, reply_markup=kb,
            )
    except Exception as e:
        LOGGER.error("send_video failed: %s", e)
    if msg is None and track.thumb:
        try:
            msg = await bot.send_photo(cid, track.thumb, caption=cap, reply_markup=kb)
        except Exception:
            pass
    if msg is None:
        try:
            msg = await bot.send_message(cid, cap, reply_markup=kb)
        except Exception as e:
            LOGGER.error("now playing send failed: %s", e)
            return
    s = states.get(cid)
    if s is not None:
        old = s.get("msg")
        s["msg"] = msg
        if old:
            try:
                await old.delete()
            except Exception:
                pass
    if config.LOG_GROUP_ID:
        try:
            chat = await bot.get_chat(cid)
            await bot.send_message(
                config.LOG_GROUP_ID,
                f"🎧 <b>Played</b>: {esc(track.title[:60])}\n💬 {esc(chat.title)} (<code>{cid}</code>)\n👤 {track.requested_by}",
            )
        except Exception:
            pass
