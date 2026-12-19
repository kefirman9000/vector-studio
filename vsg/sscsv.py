"""Shutterstock metadata CSVs waiting to be applied on Shutterstock's Submit page.

After an upload sends designs to Shutterstock (FTPS), the CSV with just those designs is queued here. The browser
extension (Vector Studio for Dreamstime & Shutterstock) picks the oldest one up once the files have had time to show
up on the Submit page, presses Shutterstock's own CSV button with it, and reports back. Shutterstock asks for the
assets first and the CSV after, a CSV with only the files in the submission, and one Upload click: all three hold here.

Other apps can queue a CSV too: IPTC Tagger drops a small ticket ({"csv", "files", "uploaded_at", "source"}) into the
shared inbox next to the apps' settings folders (%APPDATA%\\Stock CSV inbox\\shutterstock); it's taken into the queue
here, so the extension applies it the same way (while Vector Studio is open).
"""
import json
import os
import threading
import time

from .uploader import config_dir

_lock = threading.Lock()
READY_AFTER = 5 * 60          # seconds after the upload before the CSV is offered (Shutterstock processes files first)
RETRY_AFTER = 10 * 60         # a CSV whose files weren't all found yet is offered again after this
MAX_TRIES = 3


def _path():
    return os.path.join(config_dir(), "shutterstock_csv_queue.json")


def _load():
    try:
        with open(_path(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def _save(q):
    os.makedirs(os.path.dirname(_path()), exist_ok=True)
    tmp = _path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(q[-50:], f, indent=1)
    os.replace(tmp, _path())


def inbox_dir(site="shutterstock"):
    """The shared inbox other apps (IPTC Tagger) drop CSV tickets into."""
    return os.path.join(os.path.dirname(config_dir()), "Stock CSV inbox", site)


def _item(csv_path, files, uploaded_at=None, source="Vector Studio"):
    files = list(files or [])
    return {"id": f"{int(time.time() * 1000)}{len(files) % 100:02d}{os.getpid() % 100:02d}", "path": csv_path,
            "name": os.path.basename(csv_path), "files": files, "count": len(files), "uploaded_at": uploaded_at or time.time(),
            "tries": 0, "last_try": 0, "done": False, "result": "", "source": source}


def add(csv_path, files, uploaded_at=None, source="Vector Studio"):
    """Queue a CSV after its designs went to Shutterstock. files: the file names it lists."""
    if not csv_path or not os.path.isfile(csv_path):
        return None
    with _lock:
        q = _load()
        item = _item(csv_path, files, uploaded_at, source)
        while any(x["id"] == item["id"] for x in q):
            item["id"] = str(int(item["id"]) + 1)
        q.append(item)
        _save(q)
        return item["id"]


def import_inbox():
    """Takes the tickets other apps left in the inbox into the queue (a ticket is removed once taken)."""
    d = inbox_dir()
    try:
        names = sorted(n for n in os.listdir(d) if n.endswith(".json"))
    except OSError:
        return 0
    took = 0
    for n in names:
        p = os.path.join(d, n)
        try:
            with open(p, encoding="utf-8") as f:
                t = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(t, dict) and t.get("csv") and os.path.isfile(t["csv"]):
            if add(t["csv"], t.get("files") or [], t.get("uploaded_at"), str(t.get("source") or "another app")):
                took += 1
        try:
            os.remove(p)
        except OSError:
            pass
    return took


def pending(now=None, force=False):
    """The oldest CSV that is due (files had time to appear), with its text; None if none is due.
    Also says how many are queued and how long until the next one is due."""
    now = now or time.time()
    import_inbox()
    with _lock:
        q = [x for x in _load() if not x.get("done")]
    waiting = []
    for x in q:
        due = x["uploaded_at"] + READY_AFTER if not x["tries"] else x["last_try"] + RETRY_AFTER
        if (force or due <= now) and os.path.isfile(x["path"]):
            try:
                with open(x["path"], encoding="utf-8-sig") as f:
                    text = f.read()
            except OSError:
                continue
            return {"item": {k: x.get(k) for k in ("id", "name", "count", "files", "uploaded_at", "tries", "source")}, "csv": text,
                    "queued": len(q)}
        waiting.append(due - now)
    return {"item": None, "queued": len(q), "next_in": int(min(waiting)) if waiting else None}


def applied(item_id, ok, result="", missing=0):
    """The extension's report: ok = Shutterstock took the CSV. missing > 0 = some files weren't on the page yet,
    so it is offered again later (up to MAX_TRIES)."""
    with _lock:
        q = _load()
        for x in q:
            if x["id"] == str(item_id):
                x["tries"] += 1
                x["last_try"] = time.time()
                x["result"] = str(result)[:300]
                x["done"] = bool(ok and not missing) or x["tries"] >= MAX_TRIES
                break
        _save(q)


def skip(item_id):
    applied(item_id, True, "skipped")


def queue():
    """Everything queued, newest first (for the Upload tab)."""
    import_inbox()
    with _lock:
        return list(reversed(_load()))
