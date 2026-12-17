import os

from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.errors import MessageNotModified
from pyrogram.types import InlineKeyboardButton as B, InlineKeyboardMarkup as M

import config
from core.clients import bot
from utils.fonts import bt, sc
from utils.helpers import mention
from utils.helptext import HELP, PAGE1, PAGE2, SOON
from utils.stats import stats


def start_caption(user):
    s = stats()
    return (
        f"<b>╭───── {sc('Information')} ─────╮</b>\n"
        f"<b>● {sc('Hey')}, {mention(user)} 🥀</b>\n"
        f"<b>● {sc('I am')} {config.BOT_NAME} ™</b>\n"
        f"<b>╰───────────────────╯</b>\n\n"
        f"<blockquote>{sc('I am the fastest and powerful music player bot with some awesome features')}</blockquote>\n"
        f"<blockquote expandable>"
        f"➥ {sc('Uptime')}: {s['uptime']}\n"
        f"➥ {sc('Server storage')}: {s['disk']}%\n"
        f"➥ {sc('CPU load')}: {s['cpu']}%\n"
        f"➥ {sc('RAM consumption')}: {s['ram']}%"
        f"</blockquote>\n"
        f"<b>═ {sc('Powered by')} » {config.BOT_NAME} ═</b>"
    )


def start_kb():
    rows = [[B(f"✨ {bt('Tap to see magic')}", callback_data="magic")]]
    add = f"https://t.me/{bot.me.username}?startgroup=true&admin=delete_messages+manage_video_chats+invite_users+pin_messages"
    rows.append([B(f"➕ {bt('Add me')}", url=add)])
    row = []
    if config.SUPPORT_CHAT:
        row.append(B(f"💬 {bt('Support')}", url=config.SUPPORT_CHAT))
    if config.UPDATES_CHANNEL:
        row.append(B(f"📢 {bt('Updates')}", url=config.UPDATES_CHANNEL))
    if row:
        rows.append(row)
    rows.append([B(f"📖 {bt('Help and commands')}", callback_data="help|page|1")])
    if config.OWNER_ID:
        rows.append([B(f"👑 {bt('My master')}", url=f"tg://user?id={config.OWNER_ID}")])
    return M(rows)


def help_text():
    sup = f'<a href="{config.SUPPORT_CHAT}">{sc("Support chat")}</a>' if config.SUPPORT_CHAT else sc("Support chat")
    return (
        f"<blockquote><i>{sc('Choose the category for which you wanna get help.')}\n"
        f"{sc('Ask your doubts at')} {sup}</i></blockquote>\n"
        f"<blockquote>{sc('All commands can be used with')}: <code>/</code></blockquote>"
    )


def help_kb(page):
    items = PAGE1 if page == 1 else PAGE2
    btns = [B((bt if page == 1 else sc)(i), callback_data=f"help|cat|{i}|{page}") for i in items]
    rows = [btns[i:i + 3] for i in range(0, len(btns), 3)]
    prev_cb = "help|home" if page == 1 else "help|page|1"
    next_cb = "help|page|2" if page == 1 else "help|home"
    rows.append([B("◀", callback_data=prev_cb), B("▶", callback_data=next_cb)])
    return M(rows)


async def edit(cq, text, kb):
    try:
        if cq.message.photo or cq.message.video:
            await cq.message.edit_caption(text, reply_markup=kb)
        else:
            await cq.message.edit_text(text, reply_markup=kb)
    except MessageNotModified:
        pass


@bot.on_message(filters.command("start"))
async def start_cmd(_, message):
    if message.chat.type != ChatType.PRIVATE:
        return await message.reply_text(
            f"<b>{sc('Hey')}, {config.BOT_NAME} {sc('is alive')} ✨</b>\n"
            f"{sc('Use')} /play {sc('song name')} {sc('to start')}.",
            reply_markup=M([[B(f"📖 {sc('Help')}", url=f"https://t.me/{bot.me.username}?start=help")]]),
        )
    if message.from_user is None:
        return
    if len(message.command) > 1 and message.command[1] == "help":
        return await message.reply_text(help_text(), reply_markup=help_kb(1))
    img = config.START_IMG or ("assets/banner.jpg" if os.path.exists("assets/banner.jpg") else "")
    cap, kb = start_caption(message.from_user), start_kb()
    if img:
        try:
            return await message.reply_photo(img, caption=cap, reply_markup=kb)
        except Exception:
            pass
    await message.reply_text(cap, reply_markup=kb)


@bot.on_message(filters.command("help"))
async def help_cmd(_, message):
    if message.chat.type != ChatType.PRIVATE:
        return await message.reply_text(
            sc("Contact me in private for help"),
            reply_markup=M([[B(f"📖 {sc('Help')}", url=f"https://t.me/{bot.me.username}?start=help")]]),
        )
    await message.reply_text(help_text(), reply_markup=help_kb(1))


@bot.on_callback_query(filters.regex(r"^magic$"))
async def magic_cb(_, cq):
    await cq.answer(
        "✨ 1) Add me to your group as admin\n2) Start a voice chat\n3) Send /play song name",
        show_alert=True,
    )


@bot.on_callback_query(filters.regex(r"^help\|"))
async def help_cb(_, cq):
    p = cq.data.split("|")
    if p[1] == "home":
        return await edit(cq, start_caption(cq.from_user), start_kb())
    if p[1] == "page":
        return await edit(cq, help_text(), help_kb(int(p[2])))
    if p[1] == "cat":
        text = HELP.get(p[2], SOON)
        kb = M([[B(f"🔙 {sc('Back')}", callback_data=f"help|page|{p[3]}")]])
        return await edit(cq, text, kb)
