from pathlib import Path
import json
from typing import *

root = Path(__file__).parent.parent
config = root / "config.json"


def load_conf():
    if not config.exists():
        raise FileNotFoundError(f"Файл конфигурации не найден: {config}")

    with open(config, "r", encoding="utf8") as f:
        data = json.load(f)

    return data

def corr_conf(conf):
    with open(config, "w", encoding="utf8") as f:
        json.dump(conf, f, ensure_ascii=False, indent=2)

def add_app(conf, nn):
    nn=nn.strip()
    if not nn: return conf
    aps = conf.get("app_name", [])
    if nn not in aps:
        aps.append(nn)
        conf["app_name"]=aps
        corr_conf(conf)
    return conf



def get_app_names(conf):
    return [str(name) for name in conf.get("app_name", [])]


def get_interval(conf):
    return int(conf.get("check_interval_seconds", 300))