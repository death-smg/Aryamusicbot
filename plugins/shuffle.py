from pyrogram import filters

from core.clients import bot
from core.player import shuffle
from utils.perms import can_control


@bot.on_message(filters.command("shuffle") & filters.group)
async def shuffle_cmd(_, message):
    cid = message.chat.id
    if not message.from_user or not await can_control(cid, message.from_user.id):
        return await message.reply_text("❌ Only admins or auth users can do this.")
    await message.reply_text("🔀 Queue shuffled." if shuffle(cid) else "❌ Need at least 2 upcoming tracks.")
