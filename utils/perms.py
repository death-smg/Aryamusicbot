from pyrogram import filters
from pyrogram.enums import ChatMemberStatus

import config
from core import database as db
from core.clients import bot


async def _sudo(_, __, m):
    return bool(m.from_user) and m.from_user.id in db.SUDO


async def _owner(_, __, m):
    return bool(m.from_user) and m.from_user.id == config.OWNER_ID


sudo_only = filters.create(_sudo)
owner_only = filters.create(_owner)


async def is_admin(cid, uid):
    if uid in db.SUDO:
        return True
    try:
        m = await bot.get_chat_member(cid, uid)
        return m.status in (ChatMemberStatus.OWNER, ChatMemberStatus.ADMINISTRATOR)
    except Exception:
        return False


async def can_control(cid, uid):
    return await is_admin(cid, uid) or await db.is_auth(cid, uid)
