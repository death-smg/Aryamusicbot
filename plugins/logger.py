import config
from pyrogram import filters

from core import database as db
from core.clients import bot
from utils.helpers import esc
from utils.perms import sudo_only


@bot.on_message(filters.new_chat_members)
async def joined(_, message):
    if not any(u.id == bot.me.id for u in message.new_chat_members):
        return
    await db.add_served(message.chat.id, False)
    if config.LOG_GROUP_ID:
        try:
            adder = message.from_user.mention if message.from_user else "unknown"
            await bot.send_message(
                config.LOG_GROUP_ID,
                f"➕ <b>Added to a new chat</b>\n💬 {esc(message.chat.title)}\n🆔 <code>{message.chat.id}</code>\n👤 {adder}",
            )
        except Exception:
            pass


@bot.on_message(filters.command("logs") & sudo_only)
async def logs(_, message):
    try:
        await message.reply_document("logs.txt", caption="📄 Logs")
    except Exception as e:
        await message.reply_text(f"❌ {e}")
