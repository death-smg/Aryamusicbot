import asyncio

from pyrogram import filters
from pyrogram.errors import FloodWait

from core import database as db
from core.clients import bot
from utils.perms import sudo_only


@bot.on_message(filters.command(["gcast", "broadcast"]) & sudo_only)
async def gcast(_, message):
    args = message.command[1:]
    users = "-users" in args or "-all" in args
    chats = "-users" not in args
    args = [a for a in args if a not in ("-users", "-all")]
    text = " ".join(args)
    reply = message.reply_to_message
    if not reply and not text:
        return await message.reply_text("❌ Usage: <code>/gcast [-users|-all] text</code> or reply to a message.")
    targets = []
    if chats:
        targets += await db.served_chats()
    if users:
        targets += await db.served_users()
    m = await message.reply_text(f"📢 Broadcasting to <b>{len(targets)}</b> chats...")
    sent = failed = 0
    for t in targets:
        for _ in range(2):
            try:
                await (reply.copy(t) if reply else bot.send_message(t, text))
                sent += 1
                break
            except FloodWait as e:
                await asyncio.sleep(e.value + 1)
            except Exception:
                failed += 1
                break
        await asyncio.sleep(0.3)
    await m.edit_text(f"✅ <b>Broadcast done</b>\nSent: {sent}\nFailed: {failed}")
