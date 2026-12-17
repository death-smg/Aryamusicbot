from pyrogram import filters

from core.clients import bot
from core.player import queues, st
from utils.perms import can_control


@bot.on_message(filters.command("loop") & filters.group)
async def loop_cmd(_, message):
    cid = message.chat.id
    if not message.from_user or not await can_control(cid, message.from_user.id):
        return await message.reply_text("❌ Only admins or auth users can do this.")
    if not queues.get(cid):
        return await message.reply_text("❌ Nothing is playing.")
    arg = message.command[1].lower() if len(message.command) > 1 else ""
    if arg in ("disable", "off", "0"):
        st(cid)["loop"] = 0
        return await message.reply_text("🔁 Loop disabled.")
    n = 3 if arg == "enable" else int(arg) if arg.isdigit() else 0
    if not 1 <= n <= 10:
        return await message.reply_text("❌ Usage: <code>/loop 1-10</code> or <code>/loop disable</code>")
    st(cid)["loop"] = n
    await message.reply_text(f"🔁 Current track will repeat <b>{n}</b> time(s).")
