"""Notices when the window stops responding and records what it was busy with, for "Report for Claude".

The window ticks a heartbeat every 100 ms. A watcher thread checks it; when the window hasn't ticked for 0.4 s it
grabs what the window's thread is running at that moment (the code location), and when the window comes back it
records how long the freeze lasted. Costs nothing noticeable.
"""
import sys
import threading
import time
import traceback
from collections import Counter

_state = {"beat": 0.0, "stalls": [], "main": None, "started": 0.0, "cur": None, "samples": Counter()}
_lock = threading.Lock()
LIMIT = 0.4


def start(root):
    _state["main"] = threading.main_thread().ident
    _state["beat"] = _state["started"] = time.monotonic()

    def beat():
        now = time.monotonic()
        cur = _state["cur"]
        if cur:                                             # a freeze just ended: keep it
            cur["secs"] = round(now - cur["t0"], 2)
            with _lock:
                _state["stalls"].append(cur)
                del _state["stalls"][:-40]
            _state["cur"] = None
        _state["beat"] = now
        try:
            root.after(100, beat)
        except Exception:
            pass
    root.after(100, beat)
    threading.Thread(target=_watch, daemon=True, name="lag-watch").start()


def _where(frame):
    """The window thread's stack, innermost last, app files only (plus the very innermost call)."""
    st = traceback.extract_stack(frame)
    mine = [f for f in st if "vector-studio" in f.filename.replace("\\", "/").lower() or "/vsg/" in f.filename.replace("\\", "/")
            or f.filename.endswith(("app.py", "simple_ui.py", "upload_ui.py", "dreamstime_ui.py"))]
    keep = (mine[-6:] or st[-6:])
    if st and (not keep or keep[-1] is not st[-1]):
        keep = keep + [st[-1]]
    return [f"{_short(f.filename)}:{f.lineno} {f.name}" for f in keep]


def _short(p):
    p = p.replace("\\", "/")
    return "/".join(p.split("/")[-2:])


def _watch():
    while True:
        time.sleep(0.1)
        now = time.monotonic()
        gap = now - _state["beat"]
        if gap < LIMIT:
            continue
        fr = sys._current_frames().get(_state["main"])
        if fr is None:
            continue
        where = _where(fr)
        if _state["cur"] is None:
            _state["cur"] = {"t0": _state["beat"], "at": time.strftime("%H:%M:%S"), "where": where, "secs": None}
        _state["samples"][" > ".join(where[-2:]) if where else "?"] += 1     # sampled every 0.1 s while frozen


def summary():
    """Lines for the report."""
    with _lock:
        stalls = list(_state["stalls"])
    cur = _state["cur"]
    up = time.monotonic() - _state["started"] if _state["started"] else 0
    out = [f"Watching for {int(up // 60)} min: {len(stalls)} freezes over {LIMIT} s"
           + (f", total {sum(s['secs'] for s in stalls):.1f} s, longest {max(s['secs'] for s in stalls):.1f} s" if stalls else "")]
    if cur:
        out.append(f"FROZEN RIGHT NOW for {time.monotonic() - cur['t0']:.1f} s in: " + " > ".join(cur["where"][-3:]))
    top = _state["samples"].most_common(6)
    if top:
        out.append("Where the window was busy while frozen (0.1 s samples):")
        out += [f"  {n:5d} x  {w}" for w, n in top]
    for s in sorted(stalls, key=lambda s: -s["secs"])[:6]:
        out.append(f"--- {s['at']}  {s['secs']} s")
        out += ["    " + w for w in s["where"]]
    threads = [t.name for t in threading.enumerate()]
    out.append(f"Threads ({len(threads)}): " + ", ".join(sorted(Counter(threads).elements())[:30]))
    try:
        from . import prefetch
        p = prefetch._pool
        out.append(f"Drawing processes: {getattr(p, '_max_workers', 0) if p else 0}, "
                   f"jobs waiting: {p._work_ids.qsize() if p and hasattr(p, '_work_ids') else 0}")
    except Exception:
        pass
    return out
