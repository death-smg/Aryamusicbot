from pyrogram import filters

from core.clients import bot
from core.player import position, seek_to
from utils.helpers import parse_time
from utils.perms import can_control


@bot.on_message(filters.command(["seek", "seekback"]) & filters.group)
async def seek_cmd(_, message):
    cid = message.chat.id
    if not message.from_user or not await can_control(cid, message.from_user.id):
        return await message.reply_text("❌ Only admins or auth users can do this.")
    if len(message.command) < 2:
        return await message.reply_text("❌ Usage: <code>/seek 30</code> or <code>/seek 1:20</code>")
    secs = parse_time(message.command[1])
    if secs is None:
        return await message.reply_text("❌ Invalid time.")
    pos = position(cid)
    target = pos - secs if message.command[0] == "seekback" else pos + secs
    m = await message.reply_text("⏳ Seeking...")
    try:
        await m.edit_text(await seek_to(cid, target))
    except Exception as e:
        await m.edit_text(f"⚠️ {str(e)[:150]}")
