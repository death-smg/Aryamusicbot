from pyrogram import filters

from core.clients import bot
from core.player import set_speed
from utils.perms import can_control


@bot.on_message(filters.command("speed") & filters.group)
async def speed_cmd(_, message):
    cid = message.chat.id
    if not message.from_user or not await can_control(cid, message.from_user.id):
        return await message.reply_text("❌ Only admins or auth users can do this.")
    arg = message.command[1].lower() if len(message.command) > 1 else ""
    if arg == "normal":
        sp = 1.0
    else:
        try:
            sp = round(float(arg), 2)
        except ValueError:
            return await message.reply_text("❌ Usage: <code>/speed 0.5-2.0</code> or <code>/speed normal</code>")
    if not 0.5 <= sp <= 2.0:
        return await message.reply_text("❌ Speed must be between 0.5 and 2.0")
    m = await message.reply_text("⏳ Applying speed...")
    try:
        await m.edit_text(await set_speed(cid, sp))
    except Exception as e:
        await m.edit_text(f"⚠️ {str(e)[:150]}")
