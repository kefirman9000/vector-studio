"""Draw designs ahead of time in separate processes, so the window stays smooth while they are drawn and several
are drawn at once on a multi-core PC. Falls back to the caller's own thread if processes can't be started."""
import os
import threading
from concurrent.futures import CancelledError, Future
from concurrent.futures.process import BrokenProcessPool

_pool = None
_broken = False
_card = None                   # one more process, only for the design somebody is looking at an empty card for
_warm = False                  # that one has loaded the design code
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
    threading.Thread(target=_end_with_app, daemon=True).start()


def _end_with_app():
    """If the app ends without saying so (a crash, or ended in the Task Manager), its drawing processes don't stay behind."""
    try:
        import multiprocessing as mp
        from multiprocessing.connection import wait
        app = mp.parent_process()
        if app is not None:
            wait([app.sentinel])
            os._exit(0)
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
        global _warm
        try:
            q = _card_pool()
            if q is not None:
                q.submit(_warm_job).result(timeout=120)
                _warm = True
        except Exception:
            pass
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


def _card_pool():
    global _card
    if pool() is None:
        return None
    with _lock:
        if _card is None and not _broken:
            import multiprocessing as mp
            from concurrent.futures import ProcessPoolExecutor
            _card = ProcessPoolExecutor(max_workers=1, mp_context=mp.get_context("spawn"), initializer=_lower_priority)
        return _card


class _Line:
    """Drawings waiting for a free process. They wait here and not in the pool, which takes jobs in ahead of time and can't
    give those back: so all but the ones being drawn right now can still be dropped."""

    def __init__(self, where, spare=0):
        self.where, self.spare, self.wait, self.busy, self.lock = where, spare, [], 0, threading.Lock()

    def add(self, what, args, fn=None):
        out = Future()
        with self.lock:
            self.wait.append((what, out, fn or draw, args))
        self.feed()
        return out

    def drop(self, what):
        with self.lock:
            gone = [w for w in self.wait if w[0] == what]
            self.wait = [w for w in self.wait if w[0] != what]
        for _w, out, _f, _a in gone:                     # (this runs their callbacks: not inside the lock)
            out.cancel()

    def feed(self):
        while True:
            p = self.where()
            with self.lock:
                if not self.wait or (p is not None and self.busy >= max(1, p._max_workers - self.spare)):
                    return
                _what, out, fn, args = self.wait.pop(0)
                if not out.set_running_or_notify_cancel():
                    continue
                self.busy += 1
            try:
                if p is None:
                    raise BrokenProcessPool("no drawing processes")
                p.submit(fn, *args).add_done_callback(lambda f, out=out: self.done(f, out))
            except Exception as e:
                with self.lock:
                    self.busy -= 1
                out.set_exception(e)

    def done(self, f, out):
        with self.lock:
            self.busy -= 1
        e = CancelledError() if f.cancelled() else f.exception()
        if isinstance(e, BrokenProcessPool):         # a process died. The pool says so while it holds its own lock: asking it for
            threading.Thread(target=self.feed, daemon=True).start()       # anything from here would wait for ever
        else:
            self.feed()                              # the next one starts before this one is looked at
        if e is not None:
            out.set_exception(e)
        else:
            out.set_result(f.result())


_ahead, _now = _Line(lambda: pool()), _Line(lambda: _card_pool())
_batch = _Line(lambda: running(), spare=1)          # making and saving batches leaves one process free for what is on the screen


def side_job(fn, *args):
    """Have a worker process do fn(*args) for a batch. Returns a Future; it can be cancelled until it starts."""
    return _batch.add("batch", args, fn)


def at_once():
    """How many side_jobs run at the same time (0: there are no worker processes, do it yourself)."""
    p = running()
    return max(1, getattr(p, "_max_workers", 2) - 1) if p is not None else 0


def running():
    """The worker processes, if the app has started them (None = not started, or they can't be)."""
    return None if _broken else _pool


def ready():
    """Is the process for the design on the card up, so that it starts right away?"""
    return _warm and not _broken and _card is not None


def submit(what, *args):
    """Have a process draw() a design. what: what it is for, so that drop(what) can take back those nobody waits for any
    more; "card" (the one design being looked at) has a process of its own and never waits behind the others."""
    return (_now if what == "card" else _ahead).add(what, args)


def drop(what):
    """Take back the drawings that have not been started yet. Without this, the designs of a category that was just left
    are all still drawn before the first one of the new category."""
    (_now if what == "card" else _ahead).drop(what)


def mark_broken():
    global _broken
    _broken = True
    shutdown()


def shutdown():
    global _pool, _card
    for p in (_pool, _card):
        if p:
            try:
                p.shutdown(wait=False, cancel_futures=True)
            except Exception:
                pass
    _pool = _card = None
