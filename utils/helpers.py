import html


def esc(t):
    return html.escape(str(t or ""))


def fmt_dur(sec):
    sec = int(sec or 0)
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def mention(user):
    return f'<a href="tg://user?id={user.id}">{esc(user.first_name)}</a>'


def parse_time(s):
    try:
        parts = [int(p) for p in s.split(":")]
    except ValueError:
        return None
    if not 1 <= len(parts) <= 3:
        return None
    total = 0
    for p in parts:
        total = total * 60 + p
    return total


async def get_target(message):
    from core.clients import bot

    r = message.reply_to_message
    if r and r.from_user:
        return r.from_user
    if len(message.command) > 1:
        arg = message.command[1].lstrip("@")
        try:
            return await bot.get_users(int(arg) if arg.lstrip("-").isdigit() else arg)
        except Exception:
            return None
    return None
