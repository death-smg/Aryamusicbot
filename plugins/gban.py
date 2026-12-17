from pyrogram import filters

from core import database as db
from core.clients import bot
from utils.helpers import get_target, mention
from utils.perms import sudo_only


@bot.on_message(filters.command("gban") & sudo_only)
async def gban_cmd(_, message):
    u = await get_target(message)
    if not u:
        return await message.reply_text("❌ Reply to a user or give id/username.")
    if u.id in db.SUDO:
        return await message.reply_text("❌ Can't gban a sudo user.")
    reason = " ".join(message.command[2:]) if not message.reply_to_message else " ".join(message.command[1:])
    await db.gban(u.id, True, reason)
    await message.reply_text(f"🔨 {mention(u)} globally banned.\nReason: {reason or 'N/A'}")


@bot.on_message(filters.command("ungban") & sudo_only)
async def ungban_cmd(_, message):
    u = await get_target(message)
    if not u:
        return await message.reply_text("❌ Reply to a user or give id/username.")
    await db.gban(u.id, False)
    await message.reply_text(f"✅ {mention(u)} un-gbanned.")


@bot.on_message(filters.command("gbannedusers") & sudo_only)
async def gbanned_cmd(_, message):
    if not db.GBANS:
        return await message.reply_text("ℹ️ No gbanned users.")
    await message.reply_text("<b>Gbanned:</b>\n" + "\n".join(f'• <a href="tg://user?id={i}">{i}</a>' for i in db.GBANS))
