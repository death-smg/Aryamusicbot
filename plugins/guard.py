import logging

from pyrogram import StopPropagation
from pyrogram.enums import ChatType

from core import database as db
from core.clients import bot

LOGGER = logging.getLogger("guard")


@bot.on_message(group=-10)
async def guard(_, message):
    chat = message.chat
    if not chat:
        return
    private = chat.type == ChatType.PRIVATE
    user = message.from_user
    try:
        await db.add_served(chat.id, private)
    except Exception as e:
        LOGGER.error("db error: %s", e)

    if not private and chat.id in db.BLCHATS:
        try:
            await bot.leave_chat(chat.id)
        except Exception:
            pass
        raise StopPropagation

    if user and user.id not in db.SUDO:
        if user.id in db.BLUSERS:
            raise StopPropagation
        if user.id in db.GBANS:
            if not private:
                try:
                    await bot.ban_chat_member(chat.id, user.id)
                    await message.delete()
                except Exception:
                    pass
            raise StopPropagation


@bot.on_callback_query(group=-10)
async def cb_guard(_, cq):
    uid = cq.from_user.id
    if uid not in db.SUDO and (uid in db.BLUSERS or uid in db.GBANS):
        await cq.answer("🚫 You are blocked.", show_alert=True)
        raise StopPropagation
