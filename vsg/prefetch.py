"""Draw designs ahead of time in separate processes, so the window stays smooth while they are drawn and several
are drawn at once on a multi-core PC. Falls back to the caller's own thread if processes can't be started."""
import os

_pool = None
_broken = False


def draw(category, style, seed, W, H, mood, season, params, preview=1100):
    """Runs in a worker process: build one design and its preview picture."""
    from . import batch
    from .export import render
    mod = batch.CATEGORIES[category][1]
    doc, info, meta = batch.make_one(mod, style, seed, W, H, mood, season, params)
    img = render(doc, preview)
    return img, meta, info.get("season")


def pool():
    """The shared process pool, or None when processes aren't available here."""
    global _pool, _broken
    if _broken:
        return None
    if _pool is None:
        try:
            import multiprocessing as mp
            from concurrent.futures import ProcessPoolExecutor
            n = max(1, min(3, (os.cpu_count() or 2) - 1))
            _pool = ProcessPoolExecutor(max_workers=n, mp_context=mp.get_context("spawn"))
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
