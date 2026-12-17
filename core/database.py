import config
from motor.motor_asyncio import AsyncIOMotorClient

_client = AsyncIOMotorClient(config.MONGO_URL)
db = _client["AryaMusicBot"]

SUDO, BLCHATS, BLUSERS, GBANS = set(), set(), set(), set()
_seen_chats, _seen_users = set(), set()


async def ping():
    await _client.admin.command("ping")


async def load_cache():
    for s in (SUDO, BLCHATS, BLUSERS, GBANS):
        s.clear()
    SUDO.add(config.OWNER_ID)
    async for d in db.sudo.find():
        SUDO.add(d["_id"])
    async for d in db.blchats.find():
        BLCHATS.add(d["_id"])
    async for d in db.blusers.find():
        BLUSERS.add(d["_id"])
    async for d in db.gbans.find():
        GBANS.add(d["_id"])


async def _put(col, _id, **kw):
    await db[col].update_one({"_id": _id}, {"$set": {"ok": True, **kw}}, upsert=True)


async def _rm(col, _id):
    await db[col].delete_one({"_id": _id})


async def _ids(col):
    return [d["_id"] async for d in db[col].find()]


# ---- served chats / users ----
async def add_served(_id, private):
    seen = _seen_users if private else _seen_chats
    if _id in seen:
        return
    seen.add(_id)
    await _put("users" if private else "chats", _id)


async def served_chats():
    return await _ids("chats")


async def served_users():
    return await _ids("users")


# ---- sudo ----
async def add_sudo(uid):
    SUDO.add(uid)
    await _put("sudo", uid)


async def del_sudo(uid):
    SUDO.discard(uid)
    await _rm("sudo", uid)


# ---- blacklist ----
async def bl_chat(cid, add=True):
    if add:
        BLCHATS.add(cid)
        await _put("blchats", cid)
    else:
        BLCHATS.discard(cid)
        await _rm("blchats", cid)


async def bl_user(uid, add=True):
    if add:
        BLUSERS.add(uid)
        await _put("blusers", uid)
    else:
        BLUSERS.discard(uid)
        await _rm("blusers", uid)


# ---- gban ----
async def gban(uid, add=True, reason=""):
    if add:
        GBANS.add(uid)
        await _put("gbans", uid, reason=reason)
    else:
        GBANS.discard(uid)
        await _rm("gbans", uid)


# ---- auth users (per chat) ----
async def auth_add(cid, uid):
    await _put("auth", f"{cid}:{uid}", chat=cid, user=uid)


async def auth_del(cid, uid):
    await _rm("auth", f"{cid}:{uid}")


async def is_auth(cid, uid):
    return await db.auth.find_one({"_id": f"{cid}:{uid}"}) is not None


async def auth_list(cid):
    return [d["user"] async for d in db.auth.find({"chat": cid})]
