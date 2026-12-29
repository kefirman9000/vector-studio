"""The browser link: lets the Vector Studio Dreamstime extension (Firefox) ask Vector Studio to send designs.

Listens on this computer only (127.0.0.1:47823). Every request needs the pairing code shown in Vector Studio's
Upload tab, and requests coming from a web page (an http/https Origin) are refused, so no website can start an upload.

  GET  /status              who we are, whether a Dreamstime login is set, how many unsent Dreamstime designs exist
  GET  /dreamstime/options  categories and batches with their unsent designs (for choosing what to upload)
  POST /dreamstime/plan     {"count", "filters"}: which designs would go, without sending anything
  GET  /thumb?f=&b=         a small preview of one design
  POST /dreamstime/fill     {"count": N, "filters": {...}}: send up to N unsent designs the proper way: every JPG,
                            then (once Dreamstime has taken the JPGs in) every EPS into additional/, then the CSV
  filters: categories [names] or null = all, batches [folder names] or null = all, order "newest" | "oldest" |
           "mixed", singles true/false (single icons), seasonal "any" | "only" | "skip",
           make true/false (default true): when there aren't N unsent designs, Vector Studio makes the rest first
           (with its current Create settings, Dreamstime always ticked), then sends them
  GET  /dreamstime/job      progress of that
  POST /dreamstime/stop     stop the upload
  POST /dreamstime/report   the extension's view of the week (limit, left, submitted), shown in the Upload tab
  GET  /shutterstock/pending the oldest Shutterstock CSV that is due (queued after an upload to Shutterstock), with
                            its text, for the extension to put through Shutterstock's own "Upload CSV" button
  POST /shutterstock/applied {"id", "ok", "result", "missing"}: how it went (missing > 0: offered again later)
  POST /shutterstock/skip   {"id"}: drop one from the queue

Without the code (extension origins only, never web pages):
  GET  /hello               "Vector Studio is here" + version, so the extension can tell "not open" from "wrong code"
  POST /pair                ask to connect: Vector Studio shows an Allow / Deny window
  GET  /pair?id=            pending | allowed (with the code) | denied

The port is 47823; if something else already holds it, the next free one up to 47827 is used (the extension tries
them all). Browser pre-checks (CORS OPTIONS) from extension pages are answered, so the link works even before
Firefox's "Allow access" has been clicked.
"""
import json
import os
import random
from urllib.parse import urlparse, parse_qs
import secrets
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import uploader
from . import sites as SITES

PORT = 47823
PORTS = range(47823, 47828)
SITE = "dreamstime"
_state = {"job": None, "report": None, "server": None, "out_root": lambda: "", "port": None, "pairs": {},
          "start_error": "", "maker": None, "seen": 0, "allow_make": lambda: True, "last_fill": None,
          "fresh": lambda: True}

ALL_CATEGORIES = ["*"]        # tells the maker: every category, picked at random


def last_fill():
    """What the extension last asked for: {at, count, have, making, answer}."""
    return _state["last_fill"]


def _note_fill(count, have, making, answer):
    _state["last_fill"] = {"at": datetime.now().strftime("%H:%M:%S"), "count": count, "have": have, "making": making,
                           "answer": answer}


def set_allow_make(fn):
    """fn() -> bool: Vector Studio's own switch for letting the extension make new designs."""
    _state["allow_make"] = fn


def set_fresh(fn):
    """fn() -> bool: True = every fill makes a fresh batch of random vectors, exactly as many as the week has left
    (designs made earlier stay for later); False = send designs already made first, make only what's missing."""
    _state["fresh"] = fn


def ext_version():
    """The extension version that last connected ('' = none yet; 'older than 1.4' = it doesn't say)."""
    return _state.get("ext_version", "")


def last_seen():
    """When the extension last talked to Vector Studio with the right code (time.time(), 0 = never)."""
    return _state["seen"]


_quick_cache = {}


def _ss_queued():
    try:
        from . import sscsv
        return sum(1 for x in sscsv.queue() if not x.get("done"))
    except Exception:
        return 0


def _has_login():
    login = uploader.load_logins().get(SITE) or {}
    return bool(login.get("username") and login.get("password"))


def _quick(name, ttl, fn):
    """The last result of fn, worked out again in the background at most every ttl seconds, so frequent status
    questions from the extension never make Vector Studio (or its window) wait."""
    c = _quick_cache.setdefault(name, {"value": None, "at": 0.0, "busy": False})
    if c["at"] == 0.0:                                    # the very first time: work it out now
        try:
            c["value"] = fn()
        except Exception:
            pass
        c["at"] = time.time()
    elif time.time() - c["at"] > ttl and not c["busy"]:
        c["busy"] = True

        def go():
            try:
                c["value"] = fn()
            except Exception:
                pass
            c["at"], c["busy"] = time.time(), False
        threading.Thread(target=go, daemon=True, name=f"status-{name}").start()
    return c["value"]


def set_maker(fn):
    """fn(n, categories_or_None, progress, should_stop) -> (folder, records): makes n new designs with Dreamstime files."""
    _state["maker"] = fn
EXT_ORIGINS = ("moz-extension://", "chrome-extension://")
_lock = threading.Lock()


def token():
    """The pairing code (made once, kept in Vector Studio's settings folder)."""
    p = os.path.join(uploader.config_dir(), "browser_link_code.txt")
    try:
        with open(p, encoding="utf-8") as fh:
            t = fh.read().strip()
        if len(t) >= 8:
            return t
    except OSError:
        pass
    t = "-".join(secrets.token_hex(2).upper() for _ in range(3))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(t)
    return t


# ---------------------------------------------------------------- choosing designs
_unsent_cache = {"key": None, "at": 0.0, "data": []}


def _all_unsent(root):
    """[(folder, record, [files])] for every Dreamstime design never sent, newest batches first. A design is sent once
    its JPG is in the upload history; if only its EPS is missing, that EPS alone is listed (it joins its JPG).
    Cached until the history or the list of batches changes (or 60 s pass), since the extension asks often."""
    hist = uploader.history_readonly()
    batches = uploader.find_batches(root)
    try:
        hkey = os.path.getmtime(uploader._p("upload_history.json"))
    except OSError:
        hkey = 0
    key = (os.environ.get("VS_ICONS"), root, hkey, tuple(batches[:3]), len(batches))
    c = _unsent_cache
    if c["key"] == key and time.time() - c["at"] < 60:
        return list(c["data"])
    from . import batch
    out = []
    for folder in batches:
        index = uploader.site_index(folder, SITE)
        for rec in uploader.batch_records(folder):
            files = uploader.design_files(folder, SITE, rec, index)
            if not files or not any(p.lower().endswith((".jpg", ".jpeg")) for p in files):
                continue
            done = set(uploader.sent_before(files, SITE, hist))
            left = [p for p in files if p not in done]
            if left and _is_main(left) and batch.icons_rest() and (rec.get("single_icon") or batch.is_icon(rec.get("category"), rec.get("style"))):
                continue                                                      # icons are on hold
            if left:
                out.append((folder, rec, left))
    uploader._sha_save(force=True)
    c.update(key=key, at=time.time(), data=list(out))
    return out


def _is_main(files):
    return any(p.lower().endswith((".jpg", ".jpeg")) for p in files)


def _keep(folder, rec, f):
    if not f:
        return True
    if f.get("categories") is not None and rec.get("category", "") not in f["categories"]:
        return False
    if f.get("batches") is not None and os.path.basename(folder) not in f["batches"]:
        return False
    if f.get("singles") is False and rec.get("single_icon"):
        return False
    seasonal = bool(rec.get("season"))
    if f.get("seasonal") == "only" and not seasonal or f.get("seasonal") == "skip" and seasonal:
        return False
    return True


def unsent_designs(root, limit=None, filters=None):
    """The designs a fill would send, in order. Leftover EPS files (their JPG went before) always come along and
    don't count toward the limit: they don't make new items on Dreamstime."""
    filters = filters or {}
    items = [x for x in _all_unsent(root) if _keep(*x[:2], filters)]
    fresh = [x for x in items if _is_main(x[2])]
    leftovers = [x for x in items if not _is_main(x[2])]
    order = filters.get("order", "newest")
    if order == "oldest":
        fresh.reverse()
    elif order == "mixed":            # take turns between styles so one style doesn't fill the week
        rnd = random.Random()
        groups = {}
        for x in fresh:
            groups.setdefault((x[1].get("category"), x[1].get("style")), []).append(x)
        pools = list(groups.values())
        for g in pools:
            rnd.shuffle(g)
        rnd.shuffle(pools)
        fresh = []
        while any(pools):
            for g in pools:
                if g:
                    fresh.append(g.pop())
    if limit is not None:
        fresh = fresh[:limit]
    return fresh + leftovers


def options(root):
    cats, batches = {}, {}
    singles = seasonal = 0
    for folder, rec, files in _all_unsent(root):
        if not _is_main(files):
            continue
        c = rec.get("category") or "Other"
        cats[c] = cats.get(c, 0) + 1
        b = batches.setdefault(os.path.basename(folder), {"name": os.path.basename(folder), "unsent": 0,
                                                          "made": os.path.getmtime(os.path.join(folder, "metadata.json"))})
        b["unsent"] += 1
        singles += bool(rec.get("single_icon"))
        seasonal += bool(rec.get("season"))
    return {"categories": [{"name": k, "unsent": v} for k, v in sorted(cats.items(), key=lambda kv: -kv[1])],
            "batches": sorted(batches.values(), key=lambda b: -b["made"])[:40], "singles": singles, "seasonal": seasonal,
            "total": sum(cats.values())}


def _describe(x):
    folder, rec, files = x
    return {"title": rec.get("adobe_title") or rec.get("title", ""), "category": rec.get("category", ""),
            "style": rec.get("style", ""), "season": rec.get("season") or "", "batch": os.path.basename(folder),
            "base": rec.get("base", ""), "eps_only": not _is_main(files)}


def thumb(root, batch, base, size=220):
    """JPEG bytes of a small preview (from the batch's previews/ folder, else its Dreamstime JPG)."""
    from PIL import Image
    import io
    for folder in uploader.find_batches(root):
        if os.path.basename(folder) != batch:
            continue
        safe = os.path.basename(base)
        for p in (os.path.join(folder, "previews", safe + ".jpg"),
                  os.path.join(folder, "sites", SITE, safe + ".jpg"), os.path.join(folder, SITE, safe + ".jpg"),
                  os.path.join(folder, "sites", "JPG", safe + ".jpg")):
            if os.path.exists(p):
                im = Image.open(p)
                im.thumbnail((size, size))
                buf = io.BytesIO()
                im.convert("RGB").save(buf, "JPEG", quality=80)
                return buf.getvalue()
    return None


class MakeCount:
    """One count for making designs that only goes up. A mixed batch designs one category at a time (its own count
    restarts for each), then saves every design's files (EPS + full-size JPG): the slow part.
    .made runs 0..n over both stages (half each); .step says which stage."""

    def __init__(self, n):
        self.n = max(1, n)
        self.designed = 0
        self.saved = 0
        self.step = "designing"

    def __call__(self, msg="", **kw):
        if kw.get("candidate") is not None:
            self.designed = min(self.n, self.designed + 1)
        elif kw.get("done") is not None and kw.get("total") and str(msg).startswith("["):   # "[i/n] file  OK"
            self.step = "saving"
            self.saved = max(self.saved, min(self.n, int(kw["done"])))

    @property
    def made(self):
        return (self.designed + self.saved) // 2

    def text(self):
        return (f"designing {self.designed} of {self.n}" if self.step == "designing" else
                f"saving files {self.saved} of {self.n}")


class FillJob(threading.Thread):
    """Send N designs to Dreamstime, then the CSV once Dreamstime has taken the JPGs in."""

    def __init__(self, picks, enc_only=False, make=0, filters=None, fresh=False):
        super().__init__(daemon=True, name="dreamstime-fill")
        self.fresh = fresh
        self.picks = picks
        self.make = make                 # how many new designs to make first
        self.filters = filters or {}
        self.made = 0
        self.count = None
        self.enc_only = enc_only
        self.up = None
        self.watch = None
        self.stopped = False
        self.started_at = datetime.now().isoformat(timespec="seconds")
        self.stage = "starting"
        self.messages = []
        self.csv_path = ""

    def note(self, m):
        self.messages.append(f"{datetime.now():%H:%M:%S} {m}")
        del self.messages[:-40]

    def stop(self):
        self.stopped = True
        if self.up:
            self.up.stop()
        if self.watch:
            self.watch.stop()

    def _make_more(self):
        """Make the designs that are missing, then add them to the picks."""
        self.stage = "making"
        cats = self.filters.get("categories")
        if self.fresh:
            self.note(f"Making a fresh batch of {self.make} random vectors for this week"
                      + (f" ({', '.join(cats)})" if cats else " (all categories)") + ".")
        else:
            self.note(f"Only {sum(1 for _, _, fs in self.picks if _is_main(fs))} unsent designs; making {self.make} new ones first"
                      + (f" ({', '.join(cats)})" if cats else "") + ".")

        self.count = MakeCount(self.make)
        maker_cats = cats or (ALL_CATEGORIES if self.fresh else None)
        new_all = []
        want = self.make
        for attempt in range(3):           # a design can fail or turn out a repeat: make up the difference
            got = self._make_round(want, maker_cats)
            if got is None:
                break
            new_all += got
            want = self.make - len(new_all)
            if want <= 0 or self.stopped:
                break
            self.note(f"{len(new_all)} of {self.make} made; making {want} more to fill the week.")
            self.count = MakeCount(want)
        self.made = len(new_all)
        if not new_all:
            if not self.stopped:
                self.note("The new batch has no Dreamstime files (check the output folder in Vector Studio).")
            return
        self.picks = [x for x in self.picks if _is_main(x[2])] + new_all[:self.make] + \
            [x for x in self.picks if not _is_main(x[2])]
        self.note(f"Made {len(new_all[:self.make])} new designs.")

    def _make_round(self, n, cats):
        """Make n designs; returns their (folder, record, files) or None if making failed or was stopped."""
        try:
            res = _state["maker"](n, cats, self.count, lambda: self.stopped)
        except Exception as e:
            self.note(f"Couldn't make new designs: {type(e).__name__}: {e}")
            try:
                import sys as _sys
                from . import report
                report.note_error(type(e), e, _sys.exc_info()[2], "making designs for the Dreamstime extension")
            except Exception:
                pass
            return None
        folder = res[0] if isinstance(res, tuple) else None
        if self.stopped or not folder:
            return None
        # every Dreamstime design in the new batch (no category/season filter: they were made for this run)
        return [x for x in _all_unsent(_state["out_root"]())
                if os.path.normpath(x[0]) == os.path.normpath(folder) and _is_main(x[2])][:n]

    def run(self):
        if self.make and _state["maker"]:
            self._make_more()
            if self.stopped:
                self.stage = "stopped"
                return
        if not self.picks:
            self.stage = "error"
            self.note("Nothing to send.")
            return
        files = [p for _, _, fs in self.picks for p in fs]
        self.up = uploader.Uploader(None, [SITE], self.enc_only, True, files_by_site={SITE: files})
        self.csv_stage = ""
        if not self.up.start():
            self.stage = "error"
            self.note("Couldn't start: add your Dreamstime login in Vector Studio (Upload › Logins).")
            return
        self.stage = "uploading"
        n_new = sum(1 for _, _, fs in self.picks if _is_main(fs))
        self.note(f"Sending {n_new} designs: every JPG first, then (once Dreamstime has taken them in) the vector "
                  f"files into 'additional', then the CSV.")
        while self.up.status()["running"]:
            time.sleep(1)
        p = self.up.status()["sites"].get(SITE, {})
        for m in p.get("notes", []) + p.get("errors", []):
            self.note(m)
        if self.stopped:
            self.stage = "stopped"
            return
        if not p.get("done") and not p.get("skipped"):
            self.stage = "error"
            self.note("Nothing reached Dreamstime.")
            return
        sent = [rec for _, rec, fs in self.picks if _is_main(fs)]
        if not sent:
            self.stage = "csv_sent"
            self.note("Only leftover vector files went up; there's no new CSV to send.")
            return
        name, head, rows = SITES.csv_for(SITE, sent)
        d = os.path.join(_state["out_root"]() or os.path.expanduser("~"), "upload_csvs",
                         datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + "_browser")
        os.makedirs(d, exist_ok=True)
        self.csv_path = os.path.join(d, SITES.stamped(d, name))
        SITES.write_csv(self.csv_path, head, rows)
        login = uploader.load_logins().get(SITE)
        self.stage = "waiting_csv"
        self.note("JPGs and vectors sent. Now the CSV, which fills in titles, descriptions, keywords and categories.")
        # the JPGs were already taken in before the vectors went (the uploader waits for that), so this is quick
        self.watch = uploader.CsvAfterUpload(login, self.csv_path, [r["files"][SITE] for r in sent],
                                             every=60, first_wait=5, encrypted_only=self.enc_only)
        self.watch.start()
        self.watch.join()
        st = self.watch.state
        self.note(st.get("message") or st["stage"])
        if self.stopped or st["stage"] == "stopped":
            self.stage = "stopped"
        else:
            self.stage = "csv_sent" if st["stage"] == "sent" else "error"

    def status(self):
        """stage: starting, uploading (step: jpgs | intake | vectors), waiting_csv, csv_sent, error, stopped."""
        s = {"stage": self.stage, "designs": sum(1 for _, _, fs in self.picks if _is_main(fs)) + (self.make if self.stage == "making" else 0),
             "make_total": self.make, "made": self.count.made if self.count and self.stage == "making" else self.made,
             "make_step": self.count.text() if self.count else "", "started": self.started_at,
             "messages": self.messages[-12:], "csv": os.path.basename(self.csv_path)}
        if self.stage == "making":         # extensions before 1.3 only wait while "uploading", so say that
            s.update(stage="uploading", step="making", making=True, jpg_done=0, jpg_total=0, files_done=0, files_total=0)
        if self.up:
            p = self.up.status()["sites"].get(SITE, {})
            s.update(files_done=p.get("done", 0), files_total=p.get("total", 0), skipped=p.get("skipped", 0),
                     bytes=p.get("bytes", 0), total_bytes=p.get("total_bytes", 1), current=p.get("current", ""),
                     jpg_done=p.get("main_done", 0), jpg_total=p.get("main_total", 0),
                     eps_done=p.get("extra_done", 0), eps_total=p.get("extra_total", 0), intake_left=p.get("intake_left"),
                     step={"main": "jpgs", "intake": "intake", "extra": "vectors"}.get(p.get("phase"), "jpgs"))
        if self.watch and self.stage == "waiting_csv":
            s["csv_left"] = self.watch.state.get("left")
        return s


def job_running():
    j = _state["job"]
    return bool(j and j.is_alive())


# ---------------------------------------------------------------- the server
class Handler(BaseHTTPRequestHandler):
    server_version = "VectorStudioLink"

    def log_message(self, *a):
        pass

    def _origin(self):
        return (self.headers.get("Origin") or "").lower()

    def _cors(self):
        o = self.headers.get("Origin") or ""
        if o.lower().startswith(EXT_ORIGINS):
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Access-Control-Allow-Headers", "X-VS-Code, X-VS-Ext, Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Max-Age", "600")
            self.send_header("Vary", "Origin")

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _allowed(self):
        origin = (self.headers.get("Origin") or "").lower()
        if origin.startswith(("http://", "https://")) or origin == "null":
            self._send(403, {"error": "web pages can't use the Vector Studio link"})
            return False
        if not secrets.compare_digest(self.headers.get("X-VS-Code", ""), token()):
            self._send(401, {"error": "wrong pairing code: copy it from Vector Studio's Upload › Dreamstime tab"})
            return False
        _state["seen"] = time.time()
        _state["ext_version"] = self.headers.get("X-VS-Ext") or _state.get("ext_version") or "older than 1.4"
        return True

    def _body(self):
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 65536)
            return json.loads(self.rfile.read(n) or b"{}")
        except (ValueError, OSError):
            return {}

    def do_OPTIONS(self):
        """The browser's pre-check for the X-VS-Code header: answered for extension pages only."""
        if not self._origin().startswith(EXT_ORIGINS):
            self.send_response(403)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _open_call(self):
        """/hello and /pair need no code, so only the extension (or a local tool with no Origin) may use them."""
        o = self._origin()
        if o and not o.startswith(EXT_ORIGINS):
            self._send(403, {"error": "web pages can't use the Vector Studio link"})
            return False
        return True

    def do_GET(self):
        from .version import __version__
        if self.path == "/hello":
            if self._open_call():
                self._send(200, {"app": "Vector Studio", "version": __version__, "port": _state["port"]})
            return
        if self.path.startswith("/pair?"):
            if self._open_call():
                rid = (parse_qs(urlparse(self.path).query).get("id") or [""])[0]
                p = _state["pairs"].get(rid)
                if not p:
                    return self._send(404, {"state": "unknown"})
                out = {"state": p["state"]}
                if p["state"] == "allowed":
                    out["code"] = token()
                    _state["pairs"].pop(rid, None)      # handed over once
                self._send(200, out)
            return
        if not self._allowed():
            return
        if self.path == "/status":                    # asked every few seconds: answered from recent results
            self._send(200, {"app": "Vector Studio", "version": __version__,
                             "dreamstime_login": _quick("login", 30, lambda: _has_login()),
                             "unsent": _quick("unsent", 30, lambda: len(unsent_designs(_state["out_root"]()))),
                             "can_make": bool(_state["maker"] and _state["allow_make"]()),
                             "job": _state["job"].status() if _state["job"] else None,
                             "ss_queued": _quick("ssq", 20, lambda: _ss_queued()), "ss_last": _state.get("ss_last")})
        elif self.path == "/dreamstime/options":
            self._send(200, options(_state["out_root"]()))
        elif self.path.startswith("/thumb?"):
            q = parse_qs(urlparse(self.path).query)
            data = thumb(_state["out_root"](), (q.get("f") or [""])[0], (q.get("b") or [""])[0])
            if not data:
                return self._send(404, {"error": "no preview"})
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "max-age=3600")
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/dreamstime/job":
            self._send(200, _state["job"].status() if _state["job"] else {"stage": "none"})
        elif self.path.startswith("/shutterstock/pending"):
            from . import sscsv
            self._send(200, sscsv.pending(force="force=1" in self.path))
        else:
            self._send(404, {"error": "unknown"})

    def do_POST(self):
        if self.path == "/pair":
            if not self._open_call():
                return
            with _lock:
                now = time.time()
                for k in [k for k, v in _state["pairs"].items() if now - v["at"] > 300]:
                    _state["pairs"].pop(k, None)
                if sum(1 for v in _state["pairs"].values() if v["state"] == "pending") >= 3:
                    return self._send(429, {"error": "already asking: answer the window in Vector Studio"})
                rid = secrets.token_hex(8)
                _state["pairs"][rid] = {"state": "pending", "at": now, "shown": False,
                                        "who": (self.headers.get("Origin") or "a browser extension")}
            return self._send(200, {"id": rid, "state": "pending"})
        if not self._allowed():
            return
        data = self._body()
        filters = data.get("filters") if isinstance(data.get("filters"), dict) else {}
        try:
            count = max(0, min(int(data.get("count", 0)), 5000))
        except (TypeError, ValueError):
            count = 0
        if self.path == "/dreamstime/plan":
            fresh = bool(_state["maker"] and _state["allow_make"]() and _state["fresh"]())
            if fresh:
                return self._send(200, {"designs": [], "matching": 0, "fresh": True, "count": count})
            picks = unsent_designs(_state["out_root"](), count, filters)
            return self._send(200, {"designs": [_describe(x) for x in picks],
                                    "matching": sum(1 for x in unsent_designs(_state["out_root"](), None, filters)
                                                    if _is_main(x[2]))})
        if self.path == "/dreamstime/fill":
            with _lock:
                if job_running():
                    _note_fill(count, None, None, "already sending: following that run")
                    return self._send(409, {"error": "already sending", "job": _state["job"].status()})
                if not count:
                    _note_fill(0, None, 0, "asked for 0 designs: the extension thinks your week is already used "
                                           "(files waiting in Unfinished count against it)")
                    return self._send(200, {"started": False, "designs": 0, "message": "nothing to send"})
                # Fill my week fills the week: Vector Studio's own switch (Dreamstime tab) decides; the old checkbox in
                # the extension's options (often left unticked) no longer stops it
                may_make = bool(_state["maker"] and _state["allow_make"]())
                fresh = may_make and bool(_state["fresh"]())
                if fresh:
                    # a new batch for exactly what's left; only vector files whose JPG went earlier come along
                    picks = [x for x in unsent_designs(_state["out_root"](), 0, filters) if not _is_main(x[2])]
                else:
                    picks = unsent_designs(_state["out_root"](), count, filters)
                have = sum(1 for _, _, fs in picks if _is_main(fs))
                short = count - have if may_make else 0
                why = "" if short or have >= count else (
                    " (making new ones is switched off in Vector Studio's Dreamstime tab)" if not _state["allow_make"]() else "")
                _note_fill(count, have, short, (f"making a fresh batch of {short} random vectors, then sending them" if fresh else
                                                f"sending {have + short}: {have} ready, making {short}" if short else
                                                f"sending {have}") + why if picks or short else "nothing to send" + why)
                if not picks and not short:
                    return self._send(200, {"started": False, "designs": 0,
                                            "message": "no unsent Dreamstime designs match your choices (or make a batch with Dreamstime ticked)"})
                j = FillJob(picks, bool(_state.get("enc_only")), make=short, filters=filters, fresh=fresh)
                _state["job"] = j
                j.start()
            self._send(200, {"started": True, "designs": have + short, "making": short})
        elif self.path in ("/shutterstock/applied", "/shutterstock/skip"):
            from . import sscsv
            iid = str(data.get("id") or "")
            if not iid:
                return self._send(400, {"error": "no id"})
            if self.path.endswith("skip"):
                sscsv.skip(iid)
            else:
                try:
                    missing = max(0, int(data.get("missing") or 0))
                except (TypeError, ValueError):
                    missing = 0
                sscsv.applied(iid, bool(data.get("ok")), str(data.get("result") or ""), missing)
            _state["ss_last"] = {"at": datetime.now().strftime("%H:%M:%S"), "result": str(data.get("result") or "")[:200]}
            self._send(200, {"ok": True})
        elif self.path == "/dreamstime/stop":
            if _state["job"]:
                _state["job"].stop()
            self._send(200, {"ok": True})
        elif self.path == "/dreamstime/report":
            if isinstance(data.get("log"), list):
                _state["ext_log"] = [str(x)[:300] for x in data["log"][-40:]]
            keep = {k: data.get(k) for k in ("limit", "left", "ready", "unfinished", "submitted_today", "message") if k in data}
            if "limit" in keep or "left" in keep:          # a log-only update keeps the week as it was
                keep["at"] = datetime.now().isoformat(timespec="seconds")
                _state["report"] = keep
            self._send(200, {"ok": True})
        else:
            self._send(404, {"error": "unknown"})


def _other_vector_studio(port):
    """True if a Vector Studio link already answers on that port (then this copy shouldn't take another one)."""
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/hello", timeout=1.5) as r:
            return json.loads(r.read() or b"{}").get("app") == "Vector Studio"
    except Exception:
        return False


def start(out_root=lambda: "", enc_only=False):
    """Start the link once. If the usual port is taken by something else, the next free one is used; if another
    Vector Studio already runs the link, this copy leaves it to that one."""
    if _state["server"]:
        return True
    _state["out_root"] = out_root
    _state["enc_only"] = enc_only
    srv = None
    for port in PORTS:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            _state["port"] = port
            break
        except OSError:
            if _other_vector_studio(port):
                _state["start_error"] = "another Vector Studio window already runs the link"
                return False
    if not srv:
        _state["start_error"] = f"ports {PORTS[0]}-{PORTS[-1]} are all taken by other programs"
        return False
    _state["start_error"] = ""
    srv.daemon_threads = True
    _state["server"] = srv
    threading.Thread(target=srv.serve_forever, daemon=True, name="browser-link").start()
    return True


def running():
    return bool(_state["server"])


def port():
    return _state["port"]


def start_error():
    return _state["start_error"]


def pair_requests():
    """Connection requests not yet shown to the user (each is returned once)."""
    out = []
    with _lock:
        for rid, p in _state["pairs"].items():
            if p["state"] == "pending" and not p["shown"]:
                p["shown"] = True
                out.append((rid, p["who"]))
    return out


def answer_pair(rid, allow):
    with _lock:
        p = _state["pairs"].get(rid)
        if p and p["state"] == "pending":
            p["state"] = "allowed" if allow else "denied"
            p["at"] = time.time()


def last_report():
    return _state["report"]


def stop():
    if _state["job"]:
        _state["job"].stop()
    if _state["server"]:
        _state["server"].shutdown()
        _state["server"] = None
