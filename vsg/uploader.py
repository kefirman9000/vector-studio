"""Uploading site packages to stock agencies by FTPS, SFTP or FTP.

Adapted from IPTC Tagger's uploader (github.com/kefirman9000/iptc-tagger, itself from StockUp):
- encrypted connections first; plain FTP only where a site offers nothing else (and you allow it);
- a half-sent file is removed from the server, so a site never gets a broken file;
- nothing already on a server is overwritten;
- nothing is sent twice (remembered by file fingerprint, across batches);
- Pause / Resume / Stop take effect part-way through a file;
- a receipt (upload_receipt.csv) of every file sent.
Logins: Vector Studio's own, else the ones you saved in IPTC Tagger or StockUp (read only, never changed).
Passwords live in the computer's keychain when one is available.
"""
import configparser
import csv
import ftplib
import hashlib
import json
import os
import random
import re
import ssl
import sys
import threading
import time
from datetime import datetime

from .sites import SITES, SITE_ORDER

APP = "Vector Studio"
KEYRING_SERVICE = "Vector Studio"
OTHER_APPS = [("IPTC Tagger", "IPTC Tagger", "upload_logins.ini"), ("StockUp", "StockUp", "stockup_sites.ini")]
UPLOAD_EXT = (".eps", ".svg", ".jpg", ".zip")


def config_dir(app=APP):
    if sys.platform == "darwin":
        base = os.path.expanduser("~/Library/Application Support")
    elif os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    if app == "StockUp" and os.name != "nt" and sys.platform != "darwin":
        return os.path.join(os.path.expanduser("~"), ".config", "stockup")
    return os.path.join(base, app)


def _p(name):
    return os.path.join(config_dir(), name)


_sha_cache = None                 # {path|size|mtime_ns: sha}, kept in hash_cache.json between sessions
_sha_dirty = [0, 0.0]             # unsaved count, last save time
_sha_lock = threading.Lock()


def _sha_load():
    global _sha_cache
    if _sha_cache is None:
        try:
            with open(_p("hash_cache.json"), encoding="utf-8") as fh:
                d = json.load(fh)
            _sha_cache = d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            _sha_cache = {}
    return _sha_cache


def _sha_save(force=False):
    import time as _t
    if not _sha_dirty[0] or (not force and _t.time() - _sha_dirty[1] < 20):
        return
    try:
        c = dict(_sha_cache)
        if len(c) > 200_000:                     # keep it from growing without end
            c = dict(list(c.items())[-150_000:])
        os.makedirs(os.path.dirname(_p("hash_cache.json")), exist_ok=True)
        tmp = _p("hash_cache.json") + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(c, fh)
        os.replace(tmp, _p("hash_cache.json"))
        _sha_dirty[0], _sha_dirty[1] = 0, _t.time()
    except OSError:
        pass


def file_sha256(path):
    """SHA-256 of a file. Remembered by path, size and modified time (also between sessions), so checking which
    designs were already sent doesn't read gigabytes of JPGs and EPS files again and again."""
    try:
        st = os.stat(path)
        key = f"{os.path.abspath(path)}|{st.st_size}|{st.st_mtime_ns}"
    except OSError:
        key = None
    if key:
        with _sha_lock:
            got = _sha_load().get(key)
        if got:
            return got
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    sha = h.hexdigest()
    if key:
        with _sha_lock:
            _sha_load()[key] = sha
            _sha_dirty[0] += 1
            _sha_save()
    return sha


# ---------------------------------------------------------------- keychain + logins
_KR = []
_lock = threading.Lock()


def _keyring():
    with _lock:
        if not _KR:
            try:
                import keyring
                kr = keyring.get_keyring()
                n = type(kr).__name__.lower()
                _KR.append(keyring if not ("fail" in n or "null" in n or "plaintext" in n) else None)
            except Exception:
                _KR.append(None)
        return _KR[0]


def keychain_name():
    if not _keyring():
        return ""
    return {"darwin": "your Mac's Keychain", "win32": "Windows Credential Manager"}.get(sys.platform, "your system keychain")


def _get_pw(service, site):
    kr = _keyring()
    if not kr:
        return ""
    try:
        return kr.get_password(service, site) or ""
    except Exception:
        return ""


def _read_ini(path):
    cp = configparser.ConfigParser(interpolation=None)
    out = {}
    if os.path.exists(path):
        try:
            cp.read(path, encoding="utf-8")
        except (configparser.Error, OSError):
            return {}
    for site in SITE_ORDER:
        if cp.has_section(site):
            out[site] = {k: cp[site].get(k, "") for k in ("protocol", "host", "port", "username", "password", "remote_dir")}
    return out


def _write_ini(values):
    path = _p("upload_logins.ini")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = [f"# {APP} upload logins. Passwords are kept in " + (keychain_name() or "this file") + ".", ""]
    for site in SITE_ORDER:
        v = values.get(site) or {}
        if not v.get("username"):
            continue
        f = SITES[site]["ftp"]
        lines += [f"[{site}]", f"protocol = {v.get('protocol') or f['protocol']}", f"host = {v.get('host') or f['host']}",
                  f"port = {v.get('port') or f['port']}", f"username = {v.get('username', '')}",
                  f"password = {v.get('password', '')}", f"remote_dir = {v.get('remote_dir') or '/'}", ""]
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    os.replace(tmp, path)


def load_logins():
    """{site: {...login, source}}: Vector Studio's own first, else IPTC Tagger's, else StockUp's."""
    mine = _read_ini(_p("upload_logins.ini"))
    others = []
    for app, service, ini in OTHER_APPS:
        vals = _read_ini(os.path.join(config_dir(app), ini))
        others.append((app, service, vals))
    out = {}
    for site in SITE_ORDER:
        f = SITES[site]["ftp"]
        v, source, pw = mine.get(site) or {}, "", ""
        if v.get("username"):
            source, pw = APP, v.get("password") or _get_pw(KEYRING_SERVICE, site)
        else:
            for app, service, vals in others:
                if (vals.get(site) or {}).get("username"):
                    v = vals[site]
                    source, pw = app, v.get("password") or _get_pw(service, site)
                    break
        try:
            port = int(v.get("port") or f["port"])
        except ValueError:
            port = f["port"]
        out[site] = {"name": site, "label": SITES[site]["label"], "protocol": (v.get("protocol") or f["protocol"]).lower(),
                     "host": v.get("host") or f["host"], "port": port, "username": v.get("username", ""), "password": pw,
                     "remote_dir": _remote_dir(site, v.get("remote_dir"), source), "source": source}
    return out


def _remote_dir(site, saved, source=""):
    """The folder on the server: the one you set, else the site's own (Alamy: Vectors). The other apps send photos, so
    their folder (Alamy: Stock) isn't taken over with their login."""
    saved = (saved or "").strip()
    own = SITES.get(site, {}).get("remote_dir", "")
    return own if own and (saved in ("", "/") or source != APP) else (saved or "/")


def save_login(site, username, password="", host="", port=None, protocol="", remote_dir="", clear=False):
    vals = _read_ini(_p("upload_logins.ini"))
    kr = _keyring()
    if clear:
        vals.pop(site, None)
        if kr:
            try:
                kr.delete_password(KEYRING_SERVICE, site)
            except Exception:
                pass
    else:
        v = vals.setdefault(site, {})
        v["username"] = (username or "").strip()
        if host.strip():
            v["host"] = host.strip()
        if port:
            v["port"] = str(int(port))
        if protocol in ("ftp", "ftps", "sftp"):
            v["protocol"] = protocol
        if remote_dir.strip():
            v["remote_dir"] = remote_dir.strip()
        if password:
            if kr:
                kr.set_password(KEYRING_SERVICE, site, password)
                v["password"] = ""
            else:
                v["password"] = password
    _write_ini(vals)


# ---------------------------------------------------------------- connections (from IPTC Tagger / StockUp)
class _TLS(ftplib.FTP_TLS):
    """FTPS that reuses the TLS session for data connections (many agency servers require this)."""

    def ntransfercmd(self, cmd, rest=None):
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p:
            conn = self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session)
        return conn, size


class FTPConn:
    def __init__(self, site, timeout=60, encrypted_only=False):
        self.encrypted = False
        err = None
        try:
            self.ftp = _TLS(timeout=timeout)
            self.ftp.connect(site["host"], site["port"])
            try:
                self.ftp.auth()
            except ftplib.error_perm as e:                # some servers say no to encryption with 530, as if the login were wrong
                raise ssl.SSLError(str(e))
            self.ftp.login(site["username"], site["password"])
            self.ftp.prot_p()
            self.ftp.set_pasv(True)
            self._cd(site)
            self.ftp.nlst()
            self.encrypted = True
        except ftplib.error_perm as e:
            if str(e).startswith("530"):
                raise
            err = e
        except (ftplib.Error, ssl.SSLError, OSError, EOFError) as e:
            err = e
        if not self.encrypted:
            try:
                self.ftp.close()
            except Exception:
                pass
            if site["protocol"] == "ftps" or encrypted_only:
                raise RuntimeError(f"{site['host']} wouldn't make an encrypted connection ({err}).")
            self.ftp = ftplib.FTP(timeout=timeout)
            self.ftp.connect(site["host"], site["port"])
            self.ftp.login(site["username"], site["password"])
            self.ftp.set_pasv(True)
            self._cd(site)

    def _cd(self, site):
        want = site["remote_dir"]
        if want in ("", "/"):
            return
        try:
            self.ftp.cwd(want)
        except ftplib.error_perm:                        # the same folder written another way ("vectors" / "Vectors")
            names = self.listdir()
            match = next((n for n in names if n.casefold() == want.strip("/").casefold()), None)
            if match is None:
                raise RuntimeError(f"There's no '{want}' folder on {site['host']}" + (f" (it has: {', '.join(sorted(names)[:8])})" if names else "") + ".")
            self.ftp.cwd(match)

    def listdir(self):
        try:
            return [n.rsplit("/", 1)[-1] for n in self.ftp.nlst()]
        except ftplib.error_perm:
            return []

    def delete(self, name):
        self.ftp.delete(name)

    def put(self, local, name, progress):
        self.ftp.voidcmd("TYPE I")
        with open(local, "rb") as fh, self.ftp.transfercmd("STOR " + name) as conn:
            while True:
                buf = fh.read(256 * 1024)
                if not buf:
                    break
                conn.sendall(buf)
                progress(len(buf))
            if isinstance(conn, ssl.SSLSocket):
                conn.unwrap()
        self.ftp.voidresp()
        try:
            size = self.ftp.size(name)
            if size is not None and size != os.path.getsize(local):
                raise IOError(f"size mismatch after upload ({size} vs {os.path.getsize(local)})")
        except ftplib.error_perm:
            pass

    def close(self):
        try:
            self.ftp.quit()
        except Exception:
            try:
                self.ftp.close()
            except Exception:
                pass


class SFTPConn:
    encrypted = True

    def __init__(self, site, timeout=60, encrypted_only=False):
        try:
            import paramiko
        except ImportError:
            raise RuntimeError("SFTP (Adobe Stock, Vecteezy) needs paramiko: pip install paramiko")
        import socket
        sock = socket.create_connection((site["host"], site["port"]), timeout=timeout)
        self.t = paramiko.Transport(sock, default_window_size=32 * 1024 * 1024)
        self.t.banner_timeout = timeout
        self.t.auth_timeout = timeout
        self.t.connect(username=site["username"], password=site["password"])
        self.sftp = paramiko.SFTPClient.from_transport(self.t)
        self.sftp.get_channel().settimeout(timeout)
        if site["remote_dir"] not in ("", "/"):
            self.sftp.chdir(site["remote_dir"])

    def listdir(self):
        return self.sftp.listdir()

    def delete(self, name):
        self.sftp.remove(name)

    def put(self, local, name, progress):
        last = [0]

        def cb(done, total):
            progress(done - last[0])
            last[0] = done
        self.sftp.put(local, name, callback=cb)

    def close(self):
        try:
            self.sftp.close()
            self.t.close()
        except Exception:
            pass


def connect(site, timeout=60, encrypted_only=False):
    if not site["username"] or not site["password"]:
        raise RuntimeError("login not set yet: add it under Logins")
    if not site.get("host"):
        raise RuntimeError("no server yet: copy it from the agency's upload page into Logins")
    return (SFTPConn if site["protocol"] == "sftp" else FTPConn)(site, timeout, encrypted_only)


def test_login(site, encrypted_only=False):
    c = connect(site, 30, encrypted_only)
    try:
        n = len(c.listdir())
        return f"Connected ({'encrypted' if c.encrypted else 'not encrypted'}); {n} item(s) waiting on the server."
    finally:
        c.close()


# ---------------------------------------------------------------- history + receipt
_hist_lock = threading.Lock()


_hist_cache = {"key": None, "data": {}}


def history_readonly():
    """The upload history, parsed only when the file changed. Don't change what it returns (use load_history)."""
    try:
        st = os.stat(_p("upload_history.json"))
        key = (st.st_size, st.st_mtime_ns)
    except OSError:
        return {}
    if _hist_cache["key"] != key:
        _hist_cache["data"], _hist_cache["key"] = load_history(), key
    return _hist_cache["data"]


def load_history():
    try:
        with open(_p("upload_history.json"), encoding="utf-8") as fh:
            h = json.load(fh)
        return h if isinstance(h, dict) else {}
    except (OSError, ValueError):
        return {}


_hist_pending = {}                # {site: {sha: entry}} sent but not written to upload_history.json yet
_hist_flushed = [0.0]


def _record(site, sha, path, flush=False):
    """Remember a sent file. The history is written every few seconds and at the end of a run, not after every
    file: rewriting a big upload_history.json for each of thousands of files slowed uploads down."""
    with _hist_lock:
        if site and sha:
            _hist_pending.setdefault(site, {})[sha] = {"date": datetime.now().strftime("%Y-%m-%d"), "file": path}
        if not _hist_pending or (not flush and time.time() - _hist_flushed[0] < 5):
            return
        h = load_history()
        for st, got in _hist_pending.items():
            h.setdefault(st, {}).update(got)
        os.makedirs(config_dir(), exist_ok=True)
        tmp = _p("upload_history.json") + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(h, fh)
        os.replace(tmp, _p("upload_history.json"))
        _hist_pending.clear()
        _hist_flushed[0] = time.time()


def flush_history():
    try:
        _record(None, None, None, flush=True)
    except OSError:
        pass


def shared_dirs(folder, site):
    """The shared folders (EPS, JPG, ZIP...) of a batch that this site uploads from."""
    from .sites import kinds
    root = os.path.join(folder, "sites")
    root = root if os.path.isdir(root) else folder
    if site not in SITES:
        return []
    fmt = "svg" if site == "adobe" and os.path.isdir(os.path.join(root, "SVG")) else "eps"
    return [p for p in (os.path.join(root, k) for k in kinds(site, fmt)) if os.path.isdir(p)]


def package_files(folder, site):
    """The files to send from a site package folder (spreadsheets stay local: they're applied on the website)."""
    d = os.path.join(folder, "sites", site) if os.path.isdir(os.path.join(folder, "sites", site)) else os.path.join(folder, site)
    if not os.path.isdir(d):               # shared folders: one EPS and one JPG for all sites (older batches have a folder per site)
        out = []
        for k in shared_dirs(folder, site):
            out += sorted(os.path.join(k, f) for f in os.listdir(k) if f.lower().endswith(UPLOAD_EXT))
        return out
    out = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(UPLOAD_EXT))
    sub = SITES.get(site, {}).get("additional_dir")
    if sub and os.path.isdir(os.path.join(d, sub)):     # Dreamstime: vector files go to the server's additional/ folder
        out += sorted(os.path.join(d, sub, f) for f in os.listdir(os.path.join(d, sub)) if f.lower().endswith(UPLOAD_EXT))
    return out


def remote_name(path, site_name):
    """Name on the server: the file name, or additional/<name> for Dreamstime's vector files."""
    sub = SITES.get(site_name, {}).get("additional_dir")
    if sub and (os.path.basename(os.path.dirname(path)) == sub or path.lower().endswith((".eps", ".svg", ".ai"))):
        return f"{sub}/{os.path.basename(path)}"
    return os.path.basename(path)


def spread_order(paths, seed):
    """Shuffle so files of the same style don't arrive one after another. Each design's JPG preview goes up just
    before its vector file: the agencies that take a pair (Freepik, 123RF, Dreamstime) build the item from the JPG
    and attach the EPS with the same name to it, so the JPG must be there first."""
    groups = {}
    for p in paths:
        stem = os.path.splitext(os.path.basename(p))[0]
        parts = re.split(r"[-_]", stem)            # Pond5 names use _ instead of -
        style = parts[1] if len(parts) >= 3 else ""
        groups.setdefault(style, {}).setdefault(stem, []).append(p)
    rnd = random.Random(seed)
    pools = [list(g.values()) for g in groups.values()]
    for g in pools:
        rnd.shuffle(g)
    order, last = [], None
    while any(pools):
        live = [g for g in pools if g]
        far = [g for g in live if id(g) != last] or live
        pick = rnd.choice(far)
        files = pick.pop()
        order += sorted(files, key=lambda f: (not f.lower().endswith((".jpg", ".jpeg")), f))      # JPG before its vector
        last = id(pick)
    return order


def upload_order(order, site_name):
    """The final sending order for one site. Dreamstime: every main JPG first (they become the items), then all the EPS
    files into the additional/ folder, each after its JPG. Other sites: as spread_order made it (each JPG before its EPS)."""
    if SITES.get(site_name, {}).get("additional_dir"):
        return sorted(order, key=lambda p: remote_name(p, site_name).count("/"))    # stable: keeps the spread within each group
    return list(order)


class Interrupted(Exception):
    pass


class Uploader:
    """Sends each site its package, one thread per site. status() can be read at any time."""

    def __init__(self, folder, site_names, encrypted_only=False, skip_sent=True, logins=None, files_by_site=None):
        self.folder = folder
        self.files_by_site = files_by_site      # {site: [paths]}: send exactly these (the Upload window's ticks)
        logins = logins or load_logins()
        self.sites = [logins[s] for s in site_names if s in logins]
        self.encrypted_only = encrypted_only
        self.skip_sent = skip_sent
        self.lock = threading.Lock()
        self.progress = {}
        self.running = self.paused = self.stop_requested = False

    def status(self):
        with self.lock:
            return {"running": self.running, "paused": self.paused and self.running,
                    "sites": json.loads(json.dumps(self.progress))}

    def stop(self):
        self.stop_requested = True
        self.paused = False

    def pause(self, on):
        if self.running:
            self.paused = bool(on)

    def _check(self):
        if self.stop_requested or self.paused:
            raise Interrupted()

    def _set(self, site, **kw):
        with self.lock:
            self.progress[site].update(kw)

    def _err(self, site, msg):
        with self.lock:
            self.progress[site]["errors"].append(msg)

    def _note(self, site, msg):
        with self.lock:
            self.progress[site]["notes"].append(msg)

    def plan(self, site):
        hist = load_history().get(site, {})
        todo, sent = [], []
        files = self.files_by_site.get(site, []) if self.files_by_site is not None else package_files(self.folder, site)
        for p in files:
            sha = file_sha256(p)
            (sent if (self.skip_sent and sha in hist) else todo).append(p)
        if SITES.get(site, {}).get("pair"):               # an upload that stopped between the two: the vector needs its JPG in the same batch
            stem = lambda p: os.path.splitext(os.path.basename(p))[0]
            alone = {stem(p) for p in todo if not p.lower().endswith(".jpg")}
            again = [p for p in sent if p.lower().endswith(".jpg") and stem(p) in alone]
            todo, sent = todo + again, [p for p in sent if p not in again]
        return todo, sent

    def start(self):
        if self.running or not self.sites:
            return False
        self.stop_requested = self.paused = False
        self._todo = {}
        with self.lock:
            self.running = True
            for s in self.sites:
                todo, sent = self.plan(s["name"])
                order = spread_order(todo, f"{s['name']}-{time.time()}")
                order = upload_order(order, s["name"])
                self._todo[s["name"]] = order
                mains = [x for x in order if "/" not in remote_name(x, s["name"])]
                self.progress[s["name"]] = {"label": s["label"], "state": "waiting", "done": 0, "total": len(todo),
                                            "bytes": 0, "total_bytes": sum(os.path.getsize(x) for x in todo) or 1,
                                            "current": "", "errors": [], "notes": [], "skipped": len(sent), "encrypted": None,
                                            # Dreamstime: JPGs, then (once Dreamstime has taken them in) the vectors
                                            "phase": "main", "main_done": 0, "main_total": len(mains),
                                            "extra_done": 0, "extra_total": len(order) - len(mains), "intake_left": None}
        threads = [threading.Thread(target=self._run_site, args=(s,), daemon=True) for s in self.sites]
        for t in threads:
            t.start()

        def waiter():
            for t in threads:
                t.join()
            with self.lock:
                self.running = self.paused = False
        threading.Thread(target=waiter, daemon=True).start()
        return True

    def _remove_partial(self, site, name):
        for _ in range(2):
            try:
                c = connect(site, encrypted_only=self.encrypted_only)
                try:
                    if name in c.listdir():
                        c.delete(name)
                finally:
                    c.close()
                return True
            except Exception as e:
                last = e
                time.sleep(1)
        self._err(site["name"], f"{name}: couldn't remove the half-sent file ({last}); delete it on {site['label']}'s site.")
        return False

    def _receipt(self, site, path, sha, encrypted):
        with self.lock:
            rp = _p("upload_receipt.csv")
            os.makedirs(config_dir(), exist_ok=True)
            new = not os.path.exists(rp)
            with open(rp, "a", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                if new:
                    w.writerow(["time", "site", "file", "bytes", "encrypted", "sha256"])
                w.writerow([datetime.now().isoformat(timespec="seconds"), site["label"], path, os.path.getsize(path),
                            "yes" if encrypted else "no", sha])

    def _add_bytes(self, site, n):
        with self.lock:
            self.progress[site]["bytes"] += n

    def _send_many(self, site, st, paths):
        """Send paths over up to st.conns connections at once. Returns False if the run was stopped or gave up."""
        q = list(paths)
        qlock = threading.Lock()
        n = max(1, min(st.conns, len(q)))
        workers = [threading.Thread(target=self._worker, args=(site, st, q, qlock, i), daemon=True,
                                    name=f"upload-{site['name']}-{i}") for i in range(n)]
        with st.lock:
            st.live = n
        for w in workers:
            w.start()
        for w in workers:
            w.join()
        return not st.abort

    def _worker(self, site, st, q, qlock, idx):
        name = site["name"]
        box = [None]                     # this worker's own connection, kept open between files
        try:
            while not st.abort:
                while self.paused and not self.stop_requested:
                    self._set(name, state="paused", current="")
                    time.sleep(0.2)
                if self.stop_requested:
                    st.abort = "stopped"
                    return
                with qlock:
                    if not q:
                        return
                    path = q.pop(0)
                res = self._send_one(site, st, path, box, idx)
                if res == "fewer":       # the server turned an extra connection away: hand the file back, stop here
                    with qlock:
                        q.insert(0, path)
                    with st.lock:
                        st.conns = max(1, st.conns - 1)
                        if not st.told_fewer:
                            st.told_fewer = True
                            self._note(name, f"{site['label']} turned away an extra connection, so fewer files go at once.")
                    return
        finally:
            with st.lock:
                st.live -= 1
            if box[0]:
                box[0].close()

    def _send_one(self, site, st, path, box, idx):
        """One file, up to 3 tries. Returns "ok", "skipped", "failed", "fewer" or "stopped"."""
        name = site["name"]
        remote = remote_name(path, name)
        sha = file_sha256(path)
        attempt, last = 0, ""

        def hang_up():
            if box[0]:
                box[0].close()
            box[0] = None
        while attempt < 3:
            counted = [0]
            started = connecting = False
            try:
                self._check()
                if box[0] is None:
                    connecting = True
                    if not st.connected:
                        self._set(name, state="connecting")
                    box[0] = connect(site, encrypted_only=self.encrypted_only)
                    listing = set(box[0].listdir())
                    connecting = False
                    with st.lock:
                        st.on_server |= listing
                        st.connected = True
                    self._set(name, encrypted=box[0].encrypted)
                with st.lock:
                    there = remote in st.on_server
                if there:
                    self._note(name, f"{remote} is already on the server, so it wasn't sent again or overwritten.")
                    with self.lock:
                        self.progress[name]["skipped"] += 1
                    if "/" not in remote:
                        with st.lock:
                            st.mains.add(remote)
                    return "skipped"
                self._set(name, state="uploading", current=remote)

                def prog(n, _n=name):
                    with self.lock:
                        self.progress[_n]["bytes"] += n
                    counted[0] += n
                    self._check()
                started = True
                box[0].put(path, remote, prog)
                with st.lock:
                    st.on_server.add(remote)
                    st.fails = 0
                    if "/" not in remote:
                        st.mains.add(remote)
                _record(name, sha, path)
                self._receipt(site, path, sha, box[0].encrypted)
                with self.lock:
                    self.progress[name]["done"] += 1
                    self.progress[name]["extra_done" if "/" in remote else "main_done"] += 1
                return "ok"
            except Interrupted:
                self._add_bytes(name, -counted[0])
                hang_up()
                if started:
                    self._set(name, state="tidying up", current=remote)
                    if self._remove_partial(site, remote):
                        self._note(name, f"{remote}: interrupted part-way; the half-sent file was removed.")
                if self.stop_requested:
                    st.abort = "stopped"
                    return "stopped"
                while self.paused and not self.stop_requested:
                    self._set(name, state="paused", current="")
                    time.sleep(0.2)
                continue
            except Exception as e:
                self._add_bytes(name, -counted[0])
                hang_up()
                last = str(e) or e.__class__.__name__
                low = last.lower()
                if connecting and _too_many(last):
                    with st.lock:
                        others = st.live > 1
                    if others:                   # another connection is sending: let it carry on alone
                        return "fewer"
                    attempt += 1
                    time.sleep(3 * attempt)
                    continue
                if "530" in last or "login" in low or "auth" in low or "paramiko" in low or "encrypted connection" in low:
                    if not st.abort:
                        st.abort = "login"
                        self._set(name, state="error", current="")
                        self._err(name, f"Couldn't connect: {last}")
                    return "failed"
                if started:
                    self._remove_partial(site, remote)
                attempt += 1
                time.sleep(min(2 * attempt, 4))
        self._err(name, f"{remote}: {last}")
        with st.lock:
            st.fails += 1
            give_up = st.fails >= 5 and not st.abort
            if give_up:
                st.abort = "failures"
        if give_up:
            self._set(name, state="error", current="")
            self._err(name, "Stopped after 5 failures in a row.")
        return "failed"

    def _send_extras(self, site, st, extras, longest=2700, every=10):
        """Dreamstime: each vector goes into additional/ as soon as Dreamstime has taken its JPG in (the JPG leaves
        the FTP folder for Unfinished), so the vectors go up while Dreamstime is still taking the rest in, instead of
        after it has taken in every JPG. After `longest` seconds the rest go anyway. Returns False if stopped."""
        name = site["name"]
        start = time.monotonic()
        pending = list(extras)
        told = give_all = False

        def jpg_of(p):
            return os.path.splitext(os.path.basename(remote_name(p, name)))[0] + ".jpg"
        while pending:
            if self.stop_requested:
                return False
            while self.paused and not self.stop_requested:
                self._set(name, state="paused", current="")
                time.sleep(0.2)
            with st.lock:
                mains = set(st.mains)
            waiting_for = {jpg_of(p) for p in pending} & mains
            left = set()
            if waiting_for and not give_all:
                if time.monotonic() - start >= longest:
                    self._note(name, "Dreamstime is still taking JPGs in after 45 minutes; sending the vector files anyway.")
                    give_all = True
                else:
                    try:
                        c = connect(site, timeout=60, encrypted_only=self.encrypted_only)
                        try:
                            listing = set(c.listdir())
                        finally:
                            c.close()
                        left = waiting_for & listing
                        self._set(name, intake_left=len(mains & listing))
                    except Exception as e:
                        self._note(name, f"couldn't look at the FTP folder ({e}); trying again")
                        left = waiting_for
            if not left and not told and mains:
                told = True
                self._set(name, intake_left=0)
                self._note(name, "Dreamstime has taken all the JPGs in.")
            ready = [p for p in pending if jpg_of(p) not in left]
            if ready:
                done = set(ready)
                pending = [p for p in pending if p not in done]
                self._set(name, phase="extra", state="uploading")
                if not self._send_many(site, st, ready):
                    return False
                continue                 # more JPGs will have been taken in meanwhile: look again straight away
            self._set(name, phase="intake", state="taking in", current="")
            for _ in range(every * 5):
                if self.stop_requested:
                    return False
                time.sleep(0.2)
        return True

    def _run_site(self, site):
        name = site["name"]
        st = _SiteRun(CONNECTIONS.get(name, CONNECTIONS["*"]))
        order = self._todo[name]
        two_step = bool(SITES.get(name, {}).get("additional_dir"))
        mains = [p for p in order if not two_step or "/" not in remote_name(p, name)]
        extras = [p for p in order if two_step and "/" in remote_name(p, name)]
        try:
            ok = self._send_many(site, st, mains)
            if ok and extras:
                self._set(name, phase="extra")
                ok = self._send_extras(site, st, extras)
        finally:
            flush_history()
        if self.stop_requested or st.abort == "stopped":
            self._set(name, state="stopped", current="")
        elif st.abort:
            self._set(name, state="error", current="")
        else:
            self._set(name, state="finished with errors" if self.progress[name]["errors"] else "finished", current="")


CONNECTIONS = {"*": 3}            # files sent at once to each site (fewer, by itself, if a server turns connections away)
_TOO_MANY = ("421", "too many", "maximum number", "max connections", "connection limit", "max_per_ip", "max-per-ip")


def _too_many(msg):
    low = msg.lower()
    return any(t in low for t in _TOO_MANY)


class _SiteRun:
    """What the connections sending to one site share."""

    def __init__(self, conns):
        self.conns = max(1, int(conns))
        self.lock = threading.Lock()
        self.on_server = set()
        self.mains = set()            # Dreamstime JPGs sent (or already there) in this run
        self.fails = 0
        self.abort = None             # "stopped", "login" or "failures"
        self.connected = False
        self.told_fewer = False
        self.live = 0                 # sending connections still at work


# ---------- batches, per-design files, CSVs after an upload ----------------------------------------------------

def find_batches(root, depth=3):
    """Batch folders (they hold metadata.json and sites/) under the output folder, newest first."""
    out = []
    if not root or not os.path.isdir(root):
        return out
    base_depth = root.rstrip(os.sep).count(os.sep)
    for d, dirs, files in os.walk(root):
        if d.count(os.sep) - base_depth >= depth:
            dirs[:] = []
            continue
        if "metadata.json" in files and os.path.isdir(os.path.join(d, "sites")):
            out.append(d)
            dirs[:] = []
    return sorted(out, key=lambda p: os.path.getmtime(os.path.join(p, "metadata.json")), reverse=True)


_rec_cache = {}


def batch_records(folder):
    """A batch's design records; read again only when its metadata.json changes (a batch can hold thousands)."""
    p = os.path.join(folder, "metadata.json")
    try:
        st = os.stat(p)
        key = (st.st_size, st.st_mtime_ns)
        hit = _rec_cache.get(p)
        if hit and hit[0] == key:
            return hit[1]
        with open(p, encoding="utf-8") as f:
            recs = json.load(f).get("records", [])
        _rec_cache[p] = (key, recs)
        return recs
    except (OSError, ValueError):
        return []


_pkg_index = {}


def design_files(folder, site, rec, index=None):
    """Every file of one design in a site package (EPS/JPG/ZIP, and Dreamstime's additional/ files).
    index: site_index(folder, site), when asking for many designs of one batch."""
    name = rec.get("files", {}).get(site)
    if not name:
        return []
    if index is None:
        index = site_index(folder, site)
    return list(index.get(os.path.splitext(name)[0], []))


def site_index(folder, site):
    """{name: [files]} of a site package. The folder is listed again only when it changed; finding that out takes a few looks
    at the disk, so ask once per batch and not once per design."""
    d = os.path.join(folder, "sites", site)
    try:
        if os.path.isdir(d):
            key = (os.stat(d).st_mtime_ns, os.stat(os.path.join(d, SITES.get(site, {}).get("additional_dir") or ".")).st_mtime_ns)
        else:
            key = tuple(os.stat(k).st_mtime_ns for k in shared_dirs(folder, site)) or None
    except OSError:
        key = None
    hit = _pkg_index.get((folder, site))
    if not hit or hit[0] != key or key is None:
        idx = {}
        for p in package_files(folder, site):
            idx.setdefault(os.path.splitext(os.path.basename(p))[0], []).append(p)
        hit = _pkg_index[(folder, site)] = (key, idx)
    return hit[1]


def sent_before(paths, site, history=None):
    hist = (history or load_history()).get(site, {})
    return [p for p in paths if file_sha256(p) in hist]


def send_csv(login, local, encrypted_only=False):
    """Put a CSV in a site's FTP folder under its own (dated) name. Returns a message."""
    c = connect(login, timeout=60, encrypted_only=encrypted_only)
    try:
        c.put(local, os.path.basename(local), lambda n: None)
        enc = c.encrypted
    finally:
        c.close()
    return f"Sent {os.path.basename(local)} to {login['label']}{' (encrypted)' if enc else ''}."


class CsvAfterUpload(threading.Thread):
    """Dreamstime fills in only files already in its Unfinished section, and it moves each file out of the FTP
    folder once it has taken it in. So: look at the FTP folder every couple of minutes, and when none of the
    uploaded JPGs are left there, send the CSV (after an hour it is sent anyway). .state is read by the window."""

    def __init__(self, login, csv_path, names, every=120, first_wait=60, longest=3600, encrypted_only=False):
        super().__init__(daemon=True, name="csv-after-upload")
        self.login, self.csv_path, self.names = login, csv_path, set(names)
        self.every, self.first_wait, self.longest = every, first_wait, longest
        self.encrypted_only = encrypted_only
        self._halt = threading.Event()
        self.state = {"stage": "waiting", "left": len(self.names), "message": "", "checks": 0}

    def stop(self):
        self._halt.set()

    def run(self):
        start = time.monotonic()
        if self._halt.wait(self.first_wait):
            self.state.update(stage="stopped")
            return
        left = len(self.names)
        while True:
            try:
                c = connect(self.login, timeout=60, encrypted_only=self.encrypted_only)
                try:
                    left = len(self.names & set(c.listdir()))
                finally:
                    c.close()
            except Exception as e:                 # a dropped connection: look again next time
                self.state["message"] = f"couldn't look at the FTP folder ({e}); trying again"
            self.state["checks"] += 1
            self.state["left"] = left
            if left == 0 or time.monotonic() - start >= self.longest:
                break
            if self._halt.wait(self.every):
                self.state.update(stage="stopped")
                return
        try:
            msg = send_csv(self.login, self.csv_path, self.encrypted_only)
            self.state.update(stage="sent", message=msg + ("" if left == 0 else
                              f" ({left} file(s) were still waiting in the FTP folder after an hour, so it was sent anyway.)"))
        except Exception as e:
            self.state.update(stage="failed", message=f"The CSV couldn't be sent: {e}")
