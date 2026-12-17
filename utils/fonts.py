# Small caps font: ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ
_N = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_S = "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ"
_MAP = str.maketrans(_N + _N.lower(), _S + _S)


def sc(text: str) -> str:
    """Small caps style. Use only on plain labels, never on HTML."""
    return str(text).translate(_MAP)


def bt(text: str) -> str:
    """Button label with corner brackets, like ⌈ ᴀᴅᴍɪɴ ⌋"""
    return f"⌈ {sc(text)} ⌋"
