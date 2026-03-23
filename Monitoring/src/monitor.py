import psutil
from datetime import datetime

from .config import get_app_names


def active_apps(conf):
    watch_names= set(get_app_names(conf))
    active= set()

    for proc in psutil.process_iter(["name"]):
        try:
            cur_name = proc.info.get("name")
            if not cur_name:
                continue
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

        if cur_name in watch_names:
            active.add(cur_name)

    return sorted(active)

def check_once(conf) :

    s = datetime.now()
    w = active_apps(conf)
    e = datetime.now()

    return {
        "s": s,
        "e": e,
        "w": w,
        "tf": bool(w),
    }