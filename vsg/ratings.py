"""Design ratings from the Create page: negative, neutral or positive, one line per rating in ratings.jsonl in the
app's settings folder. Export writes a CSV (every rating) or a short per-style summary to paste into a chat."""
import csv
import datetime
import json
import os

from .uploader import config_dir
from .version import __version__

FILE = "ratings.jsonl"
LABELS = {-1: "negative", 0: "neutral", 1: "positive"}
FIELDS = ["time", "rating", "category", "style", "style_label", "seed", "color_seed", "mood", "season", "size", "title", "version"]


def _path():
    return os.path.join(config_dir(), FILE)


def add(score, category, style, style_label, seed, color_seed, mood, season, size, title):
    row = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "rating": LABELS[score], "category": category,
           "style": style, "style_label": style_label, "seed": seed, "color_seed": color_seed or 0, "mood": mood or "",
           "season": season or "", "size": size, "title": title, "version": __version__}
    os.makedirs(config_dir(), exist_ok=True)
    rows = _cached()
    with open(_path(), "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    if rows is not None:                       # keep the in-memory copy in step instead of reading the file again
        rows.append(row)
        _CACHE["stamp"] = _stamp()
    return row


_CACHE = {"stamp": None, "rows": None}


def _stamp():
    try:
        st = os.stat(_path())
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None


def _cached():
    """The ratings in memory if the file hasn't changed since they were read, else None."""
    if _CACHE["rows"] is not None and _CACHE["stamp"] == _stamp():
        return _CACHE["rows"]
    return None


def load():
    """All ratings (read from the file only when it changed: every keypress on the Create page asks for them)."""
    rows = _cached()
    if rows is None:
        rows = _read()
        _CACHE["rows"], _CACHE["stamp"] = rows, _stamp()
    return list(rows)


def _read():
    out = []
    try:
        with open(_path(), encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        pass
    except OSError:
        pass
    return out


def undo_last():
    rows = load()
    if not rows:
        return None
    last = rows.pop()
    _write(rows)
    return last


def _write(rows):
    os.makedirs(config_dir(), exist_ok=True)
    tmp = _path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    os.replace(tmp, _path())
    _CACHE["rows"] = None
    _wcache["n"] = -1


def clear():
    _write([])


def export_csv(path):
    rows = load()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return len(rows)


def summary(rows=None):
    """Per style: counts of each rating, worst first, as plain text."""
    rows = load() if rows is None else rows
    by = {}
    for r in rows:
        k = (r.get("category", ""), r.get("style", ""))
        d = by.setdefault(k, {"negative": 0, "neutral": 0, "positive": 0, "label": r.get("style_label", "")})
        d[r.get("rating", "neutral")] = d.get(r.get("rating", "neutral"), 0) + 1
    vers = {}
    for r in rows:
        vers[r.get("version", "?")] = vers.get(r.get("version", "?"), 0) + 1
    lines = [f"Vector Studio ratings ({len(rows)} total, app version {__version__})",
             "rated on: " + ", ".join(f"{v} x{n}" for v, n in sorted(vers.items())), "category | style | negative | neutral | positive"]
    for (cat, st), d in sorted(by.items(), key=lambda kv: (kv[1]["positive"] - kv[1]["negative"], kv[0])):
        lines.append(f"{cat} | {st} ({d['label']}) | {d['negative']} | {d['neutral']} | {d['positive']}")
    neg = [r for r in rows if r.get("rating") == "negative"]
    if neg:
        lines.append("")
        lines.append("Negative designs (style seed color_seed size mood version):")
        for r in neg[-250:]:
            lines.append(f"{r.get('category')} / {r.get('style')} {r.get('seed')} {r.get('color_seed')} {r.get('size')} {r.get('mood')} {r.get('version', '?')}")
    return "\n".join(lines)


_wcache = {"n": -1, "w": {}}
HIDDEN = set()            # (category, style) the user never wants to see come up by itself


def style_weights():
    """How often each (category, style) should come up on the Create page, learned from the ratings:
    every 👎 more than 👍 halves it (down to 1 in 12), styles rated 👍 come up half as often again. Hidden ones: 0."""
    w = _weights()
    return {**w, **{k: 0.0 for k in HIDDEN}} if HIDDEN else w


def _weights():
    rows = load()
    if _wcache["n"] == len(rows):
        return _wcache["w"]
    tally = {}
    for r in rows:
        k = (r.get("category", ""), r.get("style", ""))
        t = tally.setdefault(k, [0, 0, 0])
        t[{"negative": 0, "neutral": 1, "positive": 2}.get(r.get("rating"), 1)] += 1
    w = {}
    for k, (n, z, p) in tally.items():
        if p > n:
            w[k] = 1.5
        else:
            w[k] = max(1 / 12, 0.5 ** max(0, n - p))
    _wcache.update(n=len(rows), w=w)
    return w
