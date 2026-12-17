import asyncio
import logging
import random
import time
from dataclasses import dataclass
from typing import Optional

from pyrogram.errors import FloodWait
from pytgcalls import filters as fl
from pytgcalls.types import AudioQuality, ChatUpdate, MediaStream, StreamEnded, VideoQuality

from core.clients import call
from utils import ytdl

try:
    from pytgcalls.exceptions import NoActiveGroupCall
except ImportError:  # pragma: no cover
    class NoActiveGroupCall(Exception):
        pass

LOGGER = logging.getLogger("player")


@dataclass
class Track:
    title: str
    duration: int
    vid: str
    link: str
    thumb: Optional[str]
    requested_by: str  # HTML mention
    user_id: int
    video: bool = False
    file: Optional[str] = None


queues: dict = {}
states: dict = {}
_locks: dict = {}


def get_lock(cid):
    return _locks.setdefault(cid, asyncio.Lock())


def st(cid):
    return states.setdefault(
        cid, {"loop": 0, "start": 0.0, "offset": 0, "speed": 1.0, "paused_at": None, "msg": None}
    )


def position(cid):
    s = st(cid)
    now = s["paused_at"] or time.time()
    return s["offset"] + (now - s["start"]) * s["speed"]


async def _make_stream(track: Track, offset=0, speed=1.0):
    if track.video:
        src = track.file or await ytdl.video_url(track.link)
        return MediaStream(src, AudioQuality.HIGH, VideoQuality.SD_480p)
    path = track.file or await ytdl.download_audio(track.link, track.vid)
    if offset or speed != 1.0:
        out = f"downloads/{track.vid}_{int(offset)}_{speed}.mp3"
        await ytdl.transcode(path, out, offset, speed)
        path = out
    return MediaStream(path, AudioQuality.HIGH, video_flags=MediaStream.Flags.IGNORE)


async def start_track(cid, track: Track, offset=0):
    s = st(cid)
    stream = await _make_stream(track, offset, s["speed"])
    try:
        await call.play(cid, stream)
    except FloodWait as e:
        await asyncio.sleep(e.value + 1)
        await call.play(cid, stream)
    s.update(start=time.time(), offset=offset, paused_at=None)


async def cleanup(cid):
    queues.pop(cid, None)
    s = states.pop(cid, None)
    if s and s.get("msg"):
        try:
            await s["msg"].delete()
        except Exception:
            pass
    try:
        await call.leave_call(cid)
    except Exception:
        pass


async def play_next(cid) -> bool:
    """Advance queue (honours loop). Returns True if a track started."""
    from core.clients import bot
    from utils.nowplaying import send_now_playing

    started = None
    async with get_lock(cid):
        q = queues.get(cid, [])
        s = st(cid)
        if q and s["loop"] > 0:
            s["loop"] -= 1
        elif q:
            q.pop(0)
            s["speed"] = 1.0
        while q:
            track = q[0]
            try:
                await start_track(cid, track)
                started = track
                break
            except Exception as e:
                LOGGER.error("play failed (%s): %s", track.title, e)
                try:
                    await bot.send_message(cid, f"⚠️ Couldn't play <b>{track.title[:50]}</b>, skipping.")
                except Exception:
                    pass
                q.pop(0)
                s["loop"] = 0
        if not started:
            await cleanup(cid)
    if started:
        await send_now_playing(cid, started)
    return started is not None


async def pause(cid):
    await call.pause(cid)
    st(cid)["paused_at"] = time.time()


async def resume(cid):
    await call.resume(cid)
    s = st(cid)
    if s["paused_at"]:
        s["start"] += time.time() - s["paused_at"]
        s["paused_at"] = None


async def skip(cid):
    st(cid)["loop"] = 0
    return await play_next(cid)


def shuffle(cid):
    q = queues.get(cid, [])
    if len(q) < 3:
        return False
    rest = q[1:]
    random.shuffle(rest)
    q[1:] = rest
    return True


async def seek_to(cid, seconds):
    q = queues.get(cid)
    if not q:
        return "❌ Nothing is playing."
    t = q[0]
    if t.video:
        return "❌ Seek/Speed works only for /play (audio) tracks."
    seconds = max(0, min(int(seconds), max(t.duration - 3, 0) if t.duration else int(seconds)))
    async with get_lock(cid):
        await start_track(cid, t, seconds)
    from utils.helpers import fmt_dur
    return f"⏩ Seeked to <b>{fmt_dur(seconds)}</b>"


async def set_speed(cid, speed):
    q = queues.get(cid)
    if not q:
        return "❌ Nothing is playing."
    if q[0].video:
        return "❌ Seek/Speed works only for /play (audio) tracks."
    pos = int(position(cid))
    s = st(cid)
    s["speed"] = speed
    async with get_lock(cid):
        await start_track(cid, q[0], pos)
    return f"⚡ Speed set to <b>{speed}x</b>"


# ---------- PyTgCalls events ----------
@call.on_update(fl.stream_end)
async def _on_stream_end(_, update: StreamEnded):
    kind = getattr(update, "stream_type", None)
    if kind is not None and kind != StreamEnded.Type.AUDIO:
        return
    try:
        await play_next(update.chat_id)
    except Exception as e:
        LOGGER.error("stream_end error: %s", e)


@call.on_update(
    fl.chat_update(
        ChatUpdate.Status.KICKED | ChatUpdate.Status.LEFT_GROUP | ChatUpdate.Status.CLOSED_VOICE_CHAT
    )
)
async def _on_chat_update(_, update: ChatUpdate):
    queues.pop(update.chat_id, None)
    states.pop(update.chat_id, None)
