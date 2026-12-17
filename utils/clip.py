"""Anime-style 24s looping clip generator (Pillow + FFmpeg)."""
import asyncio
import os
import textwrap

import aiohttp
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import config
from utils.fonts import sc
from utils.helpers import fmt_dur

os.makedirs("cache", exist_ok=True)
W, H = 1280, 720
FONTS = [
    "assets/font.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]


def _font(size):
    for p in FONTS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


async def fetch(url, path):
    if not url:
        return None
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(url, timeout=aiohttp.ClientTimeout(total=15)) as r:
                if r.status != 200:
                    return None
                with open(path, "wb") as f:
                    f.write(await r.read())
        return path
    except Exception:
        return None


def _card(thumb_path, title, duration, out):
    base = Image.open(thumb_path).convert("RGB") if thumb_path else Image.new("RGB", (W, H), (25, 0, 8))
    bg = ImageOps.fit(base, (W, H)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    red = Image.new("RGB", (W, H), (200, 10, 40))
    grad = Image.linear_gradient("L").resize((W, H)).point(lambda p: int(p * 0.55))
    bg = Image.composite(red, bg, grad)
    vig = Image.radial_gradient("L").resize((W, H)).point(lambda p: int(p * 0.9))
    bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, vig)

    art = ImageOps.fit(base, (480, 270))
    mask = Image.new("L", art.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 480, 270), radius=26, fill=255)
    x, y = 90, 225
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((x - 7, y - 7, x + 487, y + 277), radius=32, outline=(255, 45, 75), width=4)
    bg.paste(art, (x, y), mask)

    tx = 620
    d.text((tx, 215), sc("Now Playing"), font=_font(34), fill=(255, 70, 95))
    lines = textwrap.wrap(title, 22)[:3] or ["Unknown"]
    if len(textwrap.wrap(title, 22)) > 3:
        lines[-1] = lines[-1][:19] + "..."
    ty = 265
    f = _font(54)
    for ln in lines:
        d.text((tx + 3, ty + 3), ln, font=f, fill=(0, 0, 0))
        d.text((tx, ty), ln, font=f, fill=(255, 255, 255))
        ty += 68
    d.text((tx, ty + 15), f"{fmt_dur(duration)}  min", font=_font(34), fill=(235, 235, 235))
    d.rounded_rectangle((tx, ty + 75, tx + 560, ty + 83), radius=4, fill=(255, 255, 255, 60))
    d.rounded_rectangle((tx, ty + 75, tx + 140, ty + 83), radius=4, fill=(255, 45, 75))
    d.text((tx, 640), f"♪  {config.BOT_NAME}", font=_font(30), fill=(255, 150, 165))
    bg.save(out)


async def make_clip(track):
    """Return path of 24s mp4 (muted, 854x480) or None."""
    out = f"cache/{track.vid}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return out
    try:
        thumb = await fetch(track.thumb, f"cache/{track.vid}.jpg")
        card = f"cache/{track.vid}_card.png"
        await asyncio.to_thread(_card, thumb, track.title, track.duration, card)
        vf = (
            "scale=1920:1080,"
            "zoompan=z='min(1+0.0006*on,1.2)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=854x480:fps=25,"
            "noise=alls=8:allf=t,format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-t", "24",
            "-i", card, "-vf", vf, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
            "-an", "-movflags", "+faststart", out,
        ]
        p = await asyncio.create_subprocess_exec(*cmd, stderr=asyncio.subprocess.PIPE)
        try:
            await asyncio.wait_for(p.communicate(), timeout=90)
        except asyncio.TimeoutError:
            p.kill()
            return None
        for f in (card,):
            if os.path.exists(f):
                os.remove(f)
        return out if p.returncode == 0 and os.path.exists(out) else None
    except Exception:
        return None
