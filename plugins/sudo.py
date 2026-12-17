from pyrogram import filters

import config
from core import database as db
from core.clients import bot
from utils.helpers import get_target, mention
from utils.perms import owner_only, sudo_only


@bot.on_message(filters.command("addsudo") & owner_only)
async def addsudo(_, message):
    u = await get_target(message)
    if not u:
        return await message.reply_text("❌ Reply to a user or give id.")
    await db.add_sudo(u.id)
    await message.reply_text(f"✅ {mention(u)} is now sudo.")


@bot.on_message(filters.command("delsudo") & owner_only)
async def delsudo(_, message):
    u = await get_target(message)
    if not u or u.id == config.OWNER_ID:
        return await message.reply_text("❌ Invalid target.")
    await db.del_sudo(u.id)
    await message.reply_text(f"✅ {mention(u)} removed from sudo.")


@bot.on_message(filters.command("sudolist") & sudo_only)
async def sudolist(_, message):
    await message.reply_text("<b>Sudo users:</b>\n" + "\n".join(f'• <a href="tg://user?id={i}">{i}</a>' for i in sorted(db.SUDO)))
