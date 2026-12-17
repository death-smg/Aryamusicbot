PAGE1 = ["ADMIN", "AUTH", "G-CAST", "BL-CHAT", "BL-USERS", "C-PLAY", "G-BAN", "LOOP", "LOG",
         "PING", "PLAY", "SHUFFLE", "SEEK", "SONG", "SPEED"]
PAGE2 = ["CHAT-GPT", "GROUPS", "STICKERS", "TAG-ALL", "INFO", "EXTRA", "IMAGE", "ACTION", "SEARCH",
         "FONT", "GAMES", "T-GRAPH", "IMPOSTER", "TRUTH-DARE", "HASTAG", "TTS", "FUN", "QUOTLY"]

HELP = {
    "ADMIN": "<b>Admin controls</b> (admins / auth users)\n\n"
             "/pause - pause stream\n/resume - resume stream\n/skip - skip to next\n"
             "/stop or /end - stop and clear queue\n/queue - show queue\n"
             "/mute - mute assistant\n/unmute - unmute assistant",
    "AUTH": "<b>Auth users</b> (can use controls without admin)\n\n"
            "/auth [reply/id] - add auth user\n/unauth [reply/id] - remove\n/authusers - list",
    "G-CAST": "<b>Broadcast</b> (sudo only)\n\n/gcast text or reply - send to all chats\n"
              "/gcast -users text - send to all users\n/gcast -all text - chats + users",
    "BL-CHAT": "<b>Blacklist chats</b> (sudo only)\n\n/blacklistchat [chat_id]\n"
               "/whitelistchat [chat_id]\n/blacklistedchats",
    "BL-USERS": "<b>Block users</b> (sudo only)\n\n/block [reply/id]\n/unblock [reply/id]\n/blockedusers",
    "G-BAN": "<b>Global ban</b> (sudo only)\n\n/gban [reply/id] [reason]\n/ungban [reply/id]\n/gbannedusers",
    "LOOP": "<b>Loop</b>\n\n/loop 1-10 - repeat current track N times\n/loop disable - turn off",
    "LOG": "<b>Logs</b> (sudo only)\n\n/logs - get log file\n/addsudo, /delsudo, /sudolist (owner)",
    "PING": "<b>Ping</b>\n\n/ping - latency, uptime, CPU, RAM, disk",
    "PLAY": "<b>Play</b>\n\n/play [name/url or reply to audio] - audio stream\n"
            "/vplay [name/url or reply to video] - video stream",
    "SHUFFLE": "<b>Shuffle</b>\n\n/shuffle - shuffle upcoming queue",
    "SEEK": "<b>Seek</b>\n\n/seek [sec or mm:ss] - jump forward\n/seekback [sec] - go back\n"
            "(audio only)",
    "SONG": "<b>Song download</b>\n\n/song [name/url] - download audio and send",
    "SPEED": "<b>Speed</b>\n\n/speed 0.5-2.0 - change playback speed (audio only)\n/speed normal",
}
SOON = "🚧 This module is not installed yet. Drop a new file in <code>plugins/</code> to add it."
