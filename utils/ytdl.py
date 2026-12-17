import asyncio
import glob
import os
import re

import aiohttp
import yt_dlp

import config

os.makedirs("downloads", exist_ok=True)


def _opts(extra=None):
    o = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "geo_bypass": True,
        "nocheckcertificate": True,
    }
    if os.path.exists(config.COOKIES_FILE):
        o["cookiefile"] = config.COOKIES_FILE
    if extra:
        o.update(extra)
    return o


def _extract(q, download=False, extra=None):
    with yt_dlp.YoutubeDL(_opts(extra)) as y:
        return y.extract_info(q, download=download)


async def search(query: str):
    is_url = bool(re.match(r"https?://", query))
    if is_url:
        info = await asyncio.to_thread(_extract, query, False, {"format": "bestaudio/best"})
    else:
        info = await asyncio.to_thread(_extract, f"ytsearch1:{query}", False, {"extract_flat": True})
    if not info:
        return None
    if "entries" in info:
        entries = [e for e in info["entries"] if e]
        if not entries:
            return None
        info = entries[0]
    vid = info.get("id")
    if not vid:
        return None
    if is_url:
        link = info.get("webpage_url") or query
        thumb = info.get("thumbnail")
    else:
        link = f"https://www.youtube.com/watch?v={vid}"
        thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    return {
        "id": vid,
        "title": info.get("title") or "Unknown",
        "duration": int(info.get("duration") or 0),
        "thumb": thumb,
        "link": link,
        "is_live": bool(info.get("is_live")),
    }


def _dl_audio(link, vid):
    for f in glob.glob(f"downloads/{vid}.*"):
        if not f.endswith((".part", ".ytdl")):
            return f
    with yt_dlp.YoutubeDL(
        _opts({"format": "bestaudio[ext=m4a]/bestaudio/best", "outtmpl": "downloads/%(id)s.%(ext)s"})
    ) as y:
        info = y.extract_info(link, download=True)
        return y.prepare_filename(info)


def _vid_of(link):
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", link) or re.fullmatch(r"([\w-]{11})", link)
    return m.group(1) if m else None


async def _api_formats(link):
    vid = _vid_of(link)
    if not vid or not config.YT_API:
        return None
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(config.YT_API, params={"url": vid}, timeout=aiohttp.ClientTimeout(total=25)) as r:
                d = await r.json(content_type=None)
        return d.get("formats") if d.get("success") else None
    except Exception:
        return None


async def _api_audio(link, vid):
    fm = await _api_formats(link)
    aud = [f for f in (fm or []) if f.get("type") == "audio-only" and f.get("stream_url")]
    if not aud:
        return None
    pick = next((f for f in aud if "MP3" in f["quality"] and "128" in f["quality"]), aud[0])
    path = f"downloads/{vid}.m4a"
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(pick["stream_url"], timeout=aiohttp.ClientTimeout(total=240)) as r:
                if r.status != 200:
                    return None
                with open(path, "wb") as f:
                    async for chunk in r.content.iter_chunked(65536):
                        f.write(chunk)
        return path if os.path.getsize(path) > 10000 else None
    except Exception:
        return None


async def download_audio(link, vid):
    for f in glob.glob(f"downloads/{vid}.*"):
        if not f.endswith((".part", ".ytdl")):
            return f
    path = await _api_audio(link, vid)
    if path:
        return path
    return await asyncio.to_thread(_dl_audio, link, vid)  # fallback: yt-dlp


def _video_url(link):
    info = _extract(link, False, {"format": "best[height<=480][ext=mp4]/best[height<=480]/best"})
    if "entries" in info:
        info = info["entries"][0]
    return info["url"]


async def video_url(link):
    fm = await _api_formats(link)
    both = [f for f in (fm or []) if f.get("type") == "video+audio" and f.get("stream_url")]
    if both:
        return both[0]["stream_url"]
    return await asyncio.to_thread(_video_url, link)  # fallback: yt-dlp


async def transcode(src, out, ss=0, speed=1.0):
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if ss:
        cmd += ["-ss", str(int(ss))]
    cmd += ["-i", src, "-vn"]
    if speed != 1.0:
        cmd += ["-filter:a", f"atempo={speed}"]
    cmd += ["-c:a", "libmp3lame", "-b:a", "192k", out]
    p = await asyncio.create_subprocess_exec(*cmd, stderr=asyncio.subprocess.PIPE)
    _, err = await p.communicate()
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {err.decode()[-200:]}")
    return out
