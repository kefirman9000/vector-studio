"""A plain-text summary of what Vector Studio is doing, to paste into a chat when something isn't working.

Never includes passwords, the pairing code or full login names. Recent errors (any thread, and the window's own
callbacks) are kept in memory and in errors.log in the settings folder, so they make it into the report too.
"""
import os
import platform
import shutil
import sys
import threading
import traceback
from datetime import datetime

from . import uploader

_errors = []          # [(time, text)]
_lock = threading.Lock()


def _errors_file():
    return os.path.join(uploader.config_dir(), "errors.log")


def note_error(exc_type, exc, tb, where=""):
    text = "".join(traceback.format_exception(exc_type, exc, tb))[-3000:]
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _lock:
        _errors.append((stamp, (where + "\n" if where else "") + text))
        del _errors[:-20]
    try:
        p = _errors_file()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if os.path.exists(p) and os.path.getsize(p) > 400_000:
            os.replace(p, p + ".old")
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(f"--- {stamp} {where}\n{text}\n")
    except OSError:
        pass


def install(tk_root=None):
    """Record uncaught errors from background threads and from the window's callbacks (they still show as before)."""
    old = threading.excepthook

    def th(args):
        note_error(args.exc_type, args.exc_value, args.exc_traceback, f"thread {getattr(args.thread, 'name', '')}")
        old(args)
    threading.excepthook = th
    if tk_root is not None:
        prev = tk_root.report_callback_exception

        def cb(exc, val, tb):
            note_error(exc, val, tb, "window")
            prev(exc, val, tb)
        tk_root.report_callback_exception = cb


def _mask(s):
    s = str(s or "")
    return (s[:2] + "…" + s[-1:]) if len(s) > 4 else ("set" if s else "")


def _text_tail(widget, n=40):
    try:
        lines = widget.get("1.0", "end").rstrip().splitlines()
        return lines[-n:]
    except Exception:
        return []


def build(app):
    """The report as text. app: the Vector Studio window (anything missing is skipped)."""
    from .version import __version__
    from . import bridge
    out = []
    add = out.append

    def section(t):
        add("")
        add(f"== {t} ==")

    def safe(fn):
        try:
            fn()
        except Exception as e:           # one broken part shouldn't stop the report
            add(f"(couldn't read: {e})")

    add(f"Vector Studio report · {datetime.now():%Y-%m-%d %H:%M:%S}")
    add(f"Vector Studio {__version__} · {'exe' if getattr(sys, 'frozen', False) else 'from source'} · "
        f"Python {platform.python_version()} · {platform.system()} {platform.release()}")
    root = getattr(app, "_out_cache", "") or ""

    def disk():
        add(f"Output folder: {'set' if root else 'not set'}" + (f" · {'exists' if os.path.isdir(root) else 'MISSING'}" if root else ""))
        if root and os.path.isdir(root):
            free = shutil.disk_usage(root).free / 1e9
            add(f"Free disk space there: {free:.1f} GB")
    safe(disk)

    section("Dreamstime extension link")

    def link():
        add(f"Link: {'on, port ' + str(bridge.port()) if bridge.running() else 'OFF: ' + (bridge.start_error() or 'not started')}")
        seen = bridge.last_seen()
        add(f"Extension: {bridge.ext_version() or 'none connected'}" +
            (f" · last heard {datetime.fromtimestamp(seen):%H:%M:%S}" if seen else ""))
        add(f"Extension may have new designs made: {bridge._state['allow_make']()} · maker ready: {bool(bridge._state['maker'])}")
        login = uploader.load_logins().get("dreamstime") or {}
        add(f"Dreamstime login: {'saved (ID ' + _mask(login.get('username')) + ')' if login.get('username') and login.get('password') else 'NOT SAVED'}")
        rep = bridge.last_report()
        add(f"Week (as the extension read it): {rep if rep else 'not read yet'}")
        lf = bridge.last_fill()
        add(f"Last request: {lf if lf else 'none since Vector Studio started'}")
        log = bridge._state.get("ext_log")
        if log:
            add("Extension's own log (last lines):")
            out.extend("  " + str(x) for x in log[-30:])
    safe(link)

    section("Current / last Dreamstime run")

    def job():
        j = bridge._state.get("job")
        if not j:
            add("none since Vector Studio started")
            return
        st = j.status()
        add(f"alive: {j.is_alive()} · " + " · ".join(f"{k}={v}" for k, v in st.items() if k != "messages"))
        for m in st.get("messages") or []:
            add("  " + m)
    safe(job)

    section("Designs for Dreamstime")

    def designs():
        items = bridge.unsent_designs(root) if root else []
        add(f"Unsent designs with Dreamstime files: {sum(1 for x in items if bridge._is_main(x[2]))}")
        hist = uploader.load_history()
        add("Files sent so far (upload history): " + (", ".join(f"{k} {len(v)}" for k, v in hist.items()) or "none"))
        bs = uploader.find_batches(root)[:8] if root else []
        add(f"Latest batches ({len(uploader.find_batches(root)) if root else 0} in all):")
        for b in bs:
            recs = uploader.batch_records(b)
            dt = sum(1 for r in recs if "dreamstime" in (r.get("files") or {}))
            add(f"  {os.path.basename(b)}: {len(recs)} designs, {dt} with Dreamstime files")
    safe(designs)

    section("Create settings used for new designs")

    def settings():
        s = getattr(app, "_link_s", None)
        if not s:
            add("not read yet")
            return
        keep = ("category", "mood", "W", "H", "sites", "fmt", "skip_similar", "random_cats", "rand_size", "cat_mix", "season")
        add(" · ".join(f"{k}={s.get(k)}" for k in keep if k in s))
    safe(settings)

    section("Window freezes")

    def lag():
        from . import lagwatch
        out.extend(lagwatch.summary())
    safe(lag)

    section("Recent errors")
    with _lock:
        errs = list(_errors)
    if not errs:
        try:
            with open(_errors_file(), encoding="utf-8") as fh:
                tail = fh.read()[-4000:]
            add("(none this session; end of errors.log:)" if tail.strip() else "none")
            if tail.strip():
                out.extend(tail.rstrip().splitlines())
        except OSError:
            add("none")
    for t, e in errs[-6:]:
        add(f"--- {t}")
        out.extend(e.rstrip().splitlines())

    for name, label in (("log", "Main log"), ("up_panel", "Upload log")):
        w = getattr(app, name, None)
        if name == "up_panel":
            w = getattr(w, "log", None)
        lines = _text_tail(w) if w is not None else []
        if lines:
            section(f"{label} (last {len(lines)} lines)")
            out.extend(lines)

    text = "\n".join(out)
    code = None
    try:
        code = bridge.token()
    except Exception:
        pass
    if code:
        text = text.replace(code, "[pairing code]")
    return text


def save(app):
    """Write the report to <output folder>/reports/ (or the settings folder) and return (path, text)."""
    text = build(app)
    root = getattr(app, "_out_cache", "") or ""
    d = os.path.join(root, "reports") if root and os.path.isdir(root) else os.path.join(uploader.config_dir(), "reports")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"vector_studio_report_{datetime.now():%Y-%m-%d_%H-%M-%S}.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path, text
