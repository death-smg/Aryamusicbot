from pyrogram import filters

from core.clients import bot, call
from core.player import pause, play_next, queues, resume, shuffle, skip, st, cleanup
from utils.fonts import sc
from utils.helpers import esc, fmt_dur
from utils.perms import can_control


def queue_text(cid):
    q = queues.get(cid)
    if not q:
        return "❌ Queue is empty."
    t = f"<b>{sc('Now playing')}:</b> {esc(q[0].title[:60])} ({fmt_dur(q[0].duration)})\n"
    if len(q) > 1:
        t += f"\n<b>{sc('Up next')}:</b>\n"
        t += "\n".join(f"<b>{i}.</b> {esc(x.title[:50])} — {fmt_dur(x.duration)}" for i, x in enumerate(q[1:11], 1))
    if len(q) > 11:
        t += f"\n…and {len(q) - 11} more"
    return t


async def perform(action, cid, user):
    if not queues.get(cid):
        return "❌ Nothing is playing."
    try:
        if action == "pause":
            await pause(cid)
            return f"⏸ Paused by {user}"
        if action == "resume":
            await resume(cid)
            return f"▶️ Resumed by {user}"
        if action == "skip":
            return f"⏭ Skipped by {user}" if await skip(cid) else "⏹ Queue finished, left the VC."
        if action == "stop":
            await cleanup(cid)
            return f"⏹ Stopped by {user}"
        if action == "mute":
            await call.mute(cid)
            return f"🔇 Muted by {user}"
        if action == "unmute":
            await call.unmute(cid)
            return f"🔊 Unmuted by {user}"
        if action == "shuffle":
            return "🔀 Queue shuffled." if shuffle(cid) else "❌ Need at least 2 upcoming tracks."
        if action == "loop":
            s = st(cid)
            s["loop"] = 0 if s["loop"] else 3
            return "🔁 Loop: 3 times" if s["loop"] else "🔁 Loop disabled"
    except Exception as e:
        return f"⚠️ {str(e)[:150]}"
    return "❌ Unknown action."


def _make(action):
    async def handler(_, message):
        if not message.from_user:
            return await message.reply_text("❌ Anonymous admin is not supported for controls.")
        cid = message.chat.id
        if not await can_control(cid, message.from_user.id):
            return await message.reply_text("❌ Only admins or auth users can do this.")
        await message.reply_text(await perform(action, cid, message.from_user.mention))
    return handler


for _cmds, _act in (
    (["pause"], "pause"), (["resume"], "resume"), (["skip", "next"], "skip"),
    (["stop", "end"], "stop"), (["mute"], "mute"), (["unmute"], "unmute"),
):
    bot.on_message(filters.command(_cmds) & filters.group)(_make(_act))


@bot.on_message(filters.command(["queue", "playlist"]) & filters.group)
async def queue_cmd(_, message):
    await message.reply_text(queue_text(message.chat.id))


@bot.on_callback_query(filters.regex(r"^ctl\|"))
async def ctl_cb(_, cq):
    _, action, cid = cq.data.split("|")
    cid = int(cid)
    if not await can_control(cid, cq.from_user.id):
        return await cq.answer("Only admins / auth users can use this.", show_alert=True)
    if action == "close":
        await cq.answer()
        try:
            return await cq.message.delete()
        except Exception:
            return
    if action == "queue":
        await cq.answer()
        return await cq.message.reply_text(queue_text(cid))
    text = await perform(action, cid, cq.from_user.first_name)
    import re
    await cq.answer(re.sub(r"<[^>]+>", "", text)[:190])
