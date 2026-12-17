import time

from pyrogram import filters

import config
from core.clients import bot
from utils.fonts import sc
from utils.stats import stats


@bot.on_message(filters.command("ping"))
async def ping_cmd(_, message):
    t = time.time()
    m = await message.reply_text("🏓 ...")
    ms = round((time.time() - t) * 1000)
    s = stats()
    await m.edit_text(
        f"<b>🏓 {sc('Pong')}!</b> <code>{ms} ms</code>\n"
        f"<blockquote>➥ {sc('Uptime')}: {s['uptime']}\n➥ {sc('CPU')}: {s['cpu']}%\n"
        f"➥ {sc('RAM')}: {s['ram']}%\n➥ {sc('Disk')}: {s['disk']}%</blockquote>\n"
        f"<b>{config.BOT_NAME}</b>"
    )
