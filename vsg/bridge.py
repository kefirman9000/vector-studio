"""The browser link: lets the Vector Studio Dreamstime extension (Firefox) ask Vector Studio to send designs.

Listens on this computer only (127.0.0.1:47823). Every request needs the pairing code shown in Vector Studio's
Upload tab, and requests coming from a web page (an http/https Origin) are refused, so no website can start an upload.

  GET  /status              who we are, whether a Dreamstime login is set, how many unsent Dreamstime designs exist
  POST /dreamstime/fill     {"count": N}: send up to N unsent designs (JPG to the FTP folder, EPS to additional/),
                            then send the Dreamstime CSV once Dreamstime has taken the JPGs in (as the Upload tab does)
  GET  /dreamstime/job      progress of that
  POST /dreamstime/stop     stop the upload
  POST /dreamstime/report   the extension's view of the week (limit, left, submitted), shown in the Upload tab
"""
import json
import os
import secrets
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import uploader
from . import sites as SITES

PORT = 47823
SITE = "dreamstime"
_state = {"job": None, "report": None, "server": None, "out_root": lambda: ""}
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
def unsent_designs(root, limit=None):
    """[(folder, record, [files])] for Dreamstime designs never sent, newest batches first. Each design is its main
    JPG plus its EPS (additional/); a design counts as sent once its JPG is in the upload history."""
    hist = uploader.load_history()
    out = []
    for folder in uploader.find_batches(root):
        for rec in uploader.batch_records(folder):
            files = uploader.design_files(folder, SITE, rec)
            if not files or not any(p.lower().endswith((".jpg", ".jpeg")) for p in files):
                continue
            if uploader.sent_before(files, SITE, hist):
                continue
            out.append((folder, rec, files))
            if limit is not None and len(out) >= limit:
                return out
    return out


class FillJob(threading.Thread):
    """Send N designs to Dreamstime, then the CSV once Dreamstime has taken the JPGs in."""

    def __init__(self, picks, enc_only=False):
        super().__init__(daemon=True, name="dreamstime-fill")
        self.picks = picks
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

    def run(self):
        files = [p for _, _, fs in self.picks for p in fs]
        self.up = uploader.Uploader(None, [SITE], self.enc_only, True, files_by_site={SITE: files})
        if not self.up.start():
            self.stage = "error"
            self.note("Couldn't start: add your Dreamstime login in Vector Studio (Upload › Logins).")
            return
        self.stage = "uploading"
        self.note(f"Sending {len(self.picks)} designs ({len(files)} files) to Dreamstime by FTP.")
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
        sent = [rec for _, rec, _ in self.picks]
        name, head, rows = SITES.csv_for(SITE, sent)
        d = os.path.join(_state["out_root"]() or os.path.expanduser("~"), "upload_csvs",
                         datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + "_browser")
        os.makedirs(d, exist_ok=True)
        self.csv_path = os.path.join(d, SITES.stamped(d, name))
        SITES.write_csv(self.csv_path, head, rows)
        login = uploader.load_logins().get(SITE)
        self.stage = "waiting_csv"
        self.note("Files sent. Waiting for Dreamstime to take the JPGs in, then the CSV fills in titles and keywords.")
        self.watch = uploader.CsvAfterUpload(login, self.csv_path, [r["files"][SITE] for r in sent],
                                             every=60, first_wait=45, encrypted_only=self.enc_only)
        self.watch.start()
        self.watch.join()
        st = self.watch.state
        self.note(st.get("message") or st["stage"])
        if self.stopped or st["stage"] == "stopped":
            self.stage = "stopped"
        else:
            self.stage = "csv_sent" if st["stage"] == "sent" else "error"

    def status(self):
        s = {"stage": self.stage, "designs": len(self.picks), "started": self.started_at,
             "messages": self.messages[-12:], "csv": os.path.basename(self.csv_path)}
        if self.up:
            p = self.up.status()["sites"].get(SITE, {})
            s.update(files_done=p.get("done", 0), files_total=p.get("total", 0), skipped=p.get("skipped", 0))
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

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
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
            self._send(401, {"error": "wrong pairing code: copy it from Vector Studio's Upload tab"})
            return False
        return True

    def _body(self):
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 65536)
            return json.loads(self.rfile.read(n) or b"{}")
        except (ValueError, OSError):
            return {}

    def do_GET(self):
        if not self._allowed():
            return
        from .version import __version__
        if self.path == "/status":
            login = uploader.load_logins().get(SITE) or {}
            self._send(200, {"app": "Vector Studio", "version": __version__,
                             "dreamstime_login": bool(login.get("username") and login.get("password")),
                             "unsent": len(unsent_designs(_state["out_root"]())),
                             "job": _state["job"].status() if _state["job"] else None})
        elif self.path == "/dreamstime/job":
            self._send(200, _state["job"].status() if _state["job"] else {"stage": "none"})
        else:
            self._send(404, {"error": "unknown"})

    def do_POST(self):
        if not self._allowed():
            return
        data = self._body()
        if self.path == "/dreamstime/fill":
            try:
                count = max(0, min(int(data.get("count", 0)), 5000))
            except (TypeError, ValueError):
                count = 0
            with _lock:
                if job_running():
                    return self._send(409, {"error": "already sending", "job": _state["job"].status()})
                if not count:
                    return self._send(200, {"started": False, "designs": 0, "message": "nothing to send"})
                picks = unsent_designs(_state["out_root"](), count)
                if not picks:
                    return self._send(200, {"started": False, "designs": 0,
                                            "message": "no unsent Dreamstime designs: make a batch with Dreamstime ticked"})
                j = FillJob(picks, bool(_state.get("enc_only")))
                _state["job"] = j
                j.start()
            self._send(200, {"started": True, "designs": len(picks)})
        elif self.path == "/dreamstime/stop":
            if _state["job"]:
                _state["job"].stop()
            self._send(200, {"ok": True})
        elif self.path == "/dreamstime/report":
            keep = {k: data.get(k) for k in ("limit", "left", "ready", "submitted_today", "message") if k in data}
            keep["at"] = datetime.now().isoformat(timespec="seconds")
            _state["report"] = keep
            self._send(200, {"ok": True})
        else:
            self._send(404, {"error": "unknown"})


def start(out_root=lambda: "", enc_only=False):
    """Start the link once (quietly does nothing if another Vector Studio already has the port)."""
    if _state["server"]:
        return True
    _state["out_root"] = out_root
    _state["enc_only"] = enc_only
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        return False
    srv.daemon_threads = True
    _state["server"] = srv
    threading.Thread(target=srv.serve_forever, daemon=True, name="browser-link").start()
    return True


def running():
    return bool(_state["server"])


def last_report():
    return _state["report"]


def stop():
    if _state["job"]:
        _state["job"].stop()
    if _state["server"]:
        _state["server"].shutdown()
        _state["server"] = None
