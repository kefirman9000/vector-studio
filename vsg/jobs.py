"""Saved presets and the job queue (both plain JSON in the app's settings folder)."""
import copy
import json
import os
import uuid

from .uploader import config_dir


def _path(name):
    return os.path.join(config_dir(), name)


def _load(name, default):
    try:
        with open(_path(name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _save(name, data):
    os.makedirs(config_dir(), exist_ok=True)
    tmp = _path(name) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, _path(name))


# ---------------------------------------------------------------- presets
def load_presets():
    return _load("presets.json", {})


def save_preset(name, settings):
    p = load_presets()
    p[name] = copy.deepcopy(settings)
    _save("presets.json", p)


def delete_preset(name):
    p = load_presets()
    p.pop(name, None)
    _save("presets.json", p)


# ---------------------------------------------------------------- queue
def new_job(settings):
    return {"id": uuid.uuid4().hex[:8], "settings": copy.deepcopy(settings), "status": "waiting", "folder": ""}


def load_queue(path=None):
    data = _load(path or "queue.json", []) if not path else json.load(open(path, encoding="utf-8"))
    return [j for j in data if isinstance(j, dict) and "settings" in j]


def save_queue(jobs, path=None):
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(jobs, f, indent=2)
    else:
        _save("queue.json", jobs)


def describe(s):
    styles = s.get("styles") or []
    st = "all styles" if not styles else (", ".join(styles[:3]) + ("..." if len(styles) > 3 else ""))
    return {"what": s.get("category", ""), "styles": st, "season": s.get("season_label") or "none",
            "count": s.get("count", 0), "size": f"{s.get('W')}x{s.get('H')}",
            "sites": ", ".join(_short(x) for x in s.get("sites", []))}


def _short(site):
    from .sites import SITES
    return SITES.get(site, {}).get("short", site[:2].upper())
