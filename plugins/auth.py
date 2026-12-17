from pyrogram import filters

from core import database as db
from core.clients import bot
from utils.helpers import get_target, mention
from utils.perms import is_admin


async def _check(message):
    if not message.from_user or not await is_admin(message.chat.id, message.from_user.id):
        await message.reply_text("❌ Only admins can use this.")
        return False
    return True


@bot.on_message(filters.command("auth") & filters.group)
async def auth_cmd(_, message):
    if not await _check(message):
        return
    u = await get_target(message)
    if not u:
        return await message.reply_text("❌ Reply to a user or give a user id/username.")
    await db.auth_add(message.chat.id, u.id)
    await message.reply_text(f"✅ {mention(u)} added to auth list.")


@bot.on_message(filters.command("unauth") & filters.group)
async def unauth_cmd(_, message):
    if not await _check(message):
        return
    u = await get_target(message)
    if not u:
        return await message.reply_text("❌ Reply to a user or give a user id/username.")
    await db.auth_del(message.chat.id, u.id)
    await message.reply_text(f"✅ {mention(u)} removed from auth list.")


@bot.on_message(filters.command("authusers") & filters.group)
async def authusers_cmd(_, message):
    ids = await db.auth_list(message.chat.id)
    if not ids:
        return await message.reply_text("ℹ️ No auth users in this chat.")
    await message.reply_text("<b>Auth users:</b>\n" + "\n".join(f'• <a href="tg://user?id={i}">{i}</a>' for i in ids))
