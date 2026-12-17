import time
import psutil

START = time.time()


def uptime():
    d = int(time.time() - START)
    days, r = divmod(d, 86400)
    h, r = divmod(r, 3600)
    m, s = divmod(r, 60)
    return (f"{days}d:" if days else "") + f"{h}h:{m}m:{s}s"


def stats():
    return {
        "uptime": uptime(),
        "disk": psutil.disk_usage("/").percent,
        "cpu": psutil.cpu_percent(interval=None),
        "ram": psutil.virtual_memory().percent,
    }
