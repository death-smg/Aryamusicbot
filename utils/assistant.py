import asyncio

from pyrogram.enums import ChatMemberStatus
from pyrogram.errors import (
    ChatAdminRequired,
    FloodWait,
    InviteRequestSent,
    UserAlreadyParticipant,
)

from core.clients import assistant, bot

_OK = (
    ChatMemberStatus.MEMBER,
    ChatMemberStatus.ADMINISTRATOR,
    ChatMemberStatus.OWNER,
    ChatMemberStatus.RESTRICTED,
)


async def ensure_assistant(chat):
    """Make sure assistant account is inside the chat. Returns (ok, error_text)."""
    cid, aid = chat.id, assistant.me.id
    try:
        m = await bot.get_chat_member(cid, aid)
        if m.status in _OK:
            return True, ""
        if m.status == ChatMemberStatus.BANNED:
            try:
                await bot.unban_chat_member(cid, aid)
            except ChatAdminRequired:
                return False, "❌ Assistant is banned here. Give me <b>Ban users</b> right or unban it manually."
    except Exception:
        pass  # not participant / cannot check -> try to join

    for _ in range(2):
        try:
            if chat.username:
                await assistant.join_chat(chat.username)
            else:
                link = await bot.export_chat_invite_link(cid)
                await assistant.join_chat(link)
            return True, ""
        except UserAlreadyParticipant:
            return True, ""
        except InviteRequestSent:
            try:
                await bot.approve_chat_join_request(cid, aid)
                return True, ""
            except Exception:
                return False, "❌ Join request is pending. Approve my assistant manually."
        except ChatAdminRequired:
            return False, "❌ Make me admin with <b>Invite users</b> permission so my assistant can join."
        except FloodWait as e:
            if e.value > 30:
                return False, f"⏳ Assistant FloodWait {e.value}s. Try again later."
            await asyncio.sleep(e.value + 1)
        except Exception as e:
            return False, f"❌ Assistant couldn't join: <code>{e}</code>"
    return False, "❌ Assistant couldn't join this chat."
