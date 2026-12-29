"""Draw designs ahead of time in separate processes, so the window stays smooth while they are drawn and several
are drawn at once on a multi-core PC. Falls back to the caller's own thread if processes can't be started."""
import os
import threading

_pool = None
_broken = False
_lock = threading.Lock()


def _lower_priority():
    """Runs as each worker starts: drawing gets the CPU only when the window doesn't need it, so the window stays
    quick even while every worker is busy (video preview frames, designs drawn ahead)."""
    try:
        if os.name == "nt":
            import ctypes
            BELOW_NORMAL = 0x00004000
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), BELOW_NORMAL)
        else:
            os.nice(5)
    except Exception:
        pass


def _warm_job():
    """Runs in each worker once: load the design code before the first real job needs it."""
    from . import batch, export        # noqa: F401
    return os.getpid()


def warm():
    """Start the worker processes and load the design code in them, from a background thread, so neither the start
    of the processes nor their first imports ever hold up the window."""
    def go():
        p = pool()
        if p is not None:
            try:
                n = getattr(p, "_max_workers", 2)
                for f in [p.submit(_warm_job) for _ in range(n)]:
                    f.result(timeout=120)
            except Exception:
                pass
    threading.Thread(target=go, daemon=True).start()


def draw(category, style, seed, W, H, mood, season, params, preview=1100, words=()):
    """Runs in a worker process: build one design and its preview picture. words: from a search; the design has to show them
    (meta["_seed"] is the seed that did)."""
    from . import anim, batch, find
    from . import params as settings
    from .export import render
    mod = batch.CATEGORIES[category][1]
    tok, tok2 = anim.QUICK.set(True), settings.MADE.set({})
    try:
        doc, info, meta, used = find.make_one(mod, category, style, seed, W, H, mood, season, params, words)
        meta["_seed"], meta["_made"] = used, info.get("made") or {}
        img = render(doc, preview)
    finally:
        anim.QUICK.reset(tok)
        settings.MADE.reset(tok2)
    return img, meta, info.get("season")


def pool():
    """The shared process pool, or None when processes aren't available here."""
    global _pool, _broken
    if _broken:
        return None
    with _lock:
        return _make_pool()


def _make_pool():
    global _pool, _broken
    if _pool is None:
        try:
            import multiprocessing as mp
            from concurrent.futures import ProcessPoolExecutor
            n = max(1, min(6, (os.cpu_count() or 2) - 1))       # every core but one (at most 6)
            _pool = ProcessPoolExecutor(max_workers=n, mp_context=mp.get_context("spawn"), initializer=_lower_priority)
        except Exception:
            _broken = True
            return None
    return _pool


def mark_broken():
    global _pool, _broken
    _broken = True
    try:
        if _pool:
            _pool.shutdown(wait=False, cancel_futures=True)
    except Exception:
        pass
    _pool = None


def shutdown():
    global _pool
    if _pool:
        try:
            _pool.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
        _pool = None
