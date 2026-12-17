from pyrogram import filters

from core import database as db
from core.clients import bot
from utils.helpers import get_target, mention
from utils.perms import sudo_only


def _cid(message):
    try:
        return int(message.command[1])
    except (IndexError, ValueError):
        return None


@bot.on_message(filters.command("blacklistchat") & sudo_only)
async def bl_chat(_, message):
    cid = _cid(message)
    if cid is None:
        return await message.reply_text("❌ Usage: <code>/blacklistchat chat_id</code>")
    await db.bl_chat(cid, True)
    await message.reply_text(f"🚫 Chat <code>{cid}</code> blacklisted.")


@bot.on_message(filters.command("whitelistchat") & sudo_only)
async def wl_chat(_, message):
    cid = _cid(message)
    if cid is None:
        return await message.reply_text("❌ Usage: <code>/whitelistchat chat_id</code>")
    await db.bl_chat(cid, False)
    await message.reply_text(f"✅ Chat <code>{cid}</code> whitelisted.")


@bot.on_message(filters.command("blacklistedchats") & sudo_only)
async def bl_chats(_, message):
    await message.reply_text(
        "<b>Blacklisted chats:</b>\n" + "\n".join(f"• <code>{i}</code>" for i in db.BLCHATS) if db.BLCHATS else "ℹ️ None."
    )


@bot.on_message(filters.command("block") & sudo_only)
async def block(_, message):
    u = await get_target(message)
    if not u or u.id in db.SUDO:
        return await message.reply_text("❌ Reply to a user / give id (sudo can't be blocked).")
    await db.bl_user(u.id, True)
    await message.reply_text(f"🚫 {mention(u)} blocked.")


@bot.on_message(filters.command("unblock") & sudo_only)
async def unblock(_, message):
    u = await get_target(message)
    if not u:
        return await message.reply_text("❌ Reply to a user / give id.")
    await db.bl_user(u.id, False)
    await message.reply_text(f"✅ {mention(u)} unblocked.")


@bot.on_message(filters.command("blockedusers") & sudo_only)
async def blocked(_, message):
    await message.reply_text(
        "<b>Blocked users:</b>\n" + "\n".join(f'• <a href="tg://user?id={i}">{i}</a>' for i in db.BLUSERS) if db.BLUSERS else "ℹ️ None."
    )
