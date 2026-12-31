"""Everything Upload › Alamy does, without the window: which genres, which designs, making them, sending them, and saying in plain words what went wrong.

Alamy takes a vector as an EPS and a JPG of the same name in the same batch (the JPG only brings the caption and tags), by FTP into its folder "Vectors".
A genre is a category ("Botanical") or a group inside one ("Finance & business › Crypto & blockchain"), as the menus have them (groups.py)."""
import os
import random
import threading
import time

from . import groups, sites, uploader

SITE = "alamy"
SIGN = " › "
FIRST = 3                         # Alamy asks for this many in a first submission (its page says it of photos; for vectors it is the safe number)
MINE = "https://www.alamy.com/myalamycustomer.aspx"
HELP = "https://www.alamy.com/help/contributor-uploading/"
SOURCES = {"new": "New designs", "made": "Designs already made", "both": "Already made first, then new ones"}
ORDERS = {"mixed": "Styles taking turns", "newest": "Newest first", "oldest": "Oldest first"}
DEFAULTS = {"n": 20, "genres": None, "skip_icons": True, "source": "new", "order": "mixed", "mood": "random", "season": "", "effects": False, "others": False}


def settled(d):
    """The saved choices with everything missing or impossible put right."""
    out = {**DEFAULTS, **{k: v for k, v in (d or {}).items() if k in DEFAULTS}}
    try:
        out["n"] = max(1, min(500, int(out["n"])))
    except (TypeError, ValueError):
        out["n"] = DEFAULTS["n"]
    out["source"] = out["source"] if out["source"] in SOURCES else "new"
    out["order"] = out["order"] if out["order"] in ORDERS else "mixed"
    if out["genres"] is not None:
        out["genres"] = [g for g in out["genres"] if g in every_genre()] or None
    return out


# ---------------------------------------------------------------- genres
def _styles(cat, skip_icons, season=None):
    from . import batch
    return [s for s in batch.eligible_styles(cat, season) if not (skip_icons and batch.is_icon(cat, s))]


def genres(skip_icons=True):
    """[(heading, [(category, how many styles, [(genre, how many styles), ...])])]: the groups only where a category has them."""
    out = []
    for head, cats in groups.sections():
        rows = []
        for c in cats:
            S = _styles(c, skip_icons)
            if S:
                rows.append((c, len(S), [(c + SIGN + g, len(L)) for g in groups.names(c) if (L := groups.cut(c, g, S))]))
        if rows:
            out.append((head, rows))
    return out


def every_genre():
    from . import batch
    return {*batch.CATEGORIES, *(c + SIGN + g for c in batch.CATEGORIES for g in groups.names(c))}


def tidy(picked):
    """The same choice in as few words as possible: a category instead of all of its groups."""
    from . import batch
    picked, out = set(picked), []
    for c in batch.CATEGORIES:
        G = [c + SIGN + g for g in groups.names(c)]
        if c in picked or G and all(g in picked for g in G):
            out.append(c)
        else:
            out += [g for g in G if g in picked]
    return out


def mix(picked, skip_icons=True, season=None):
    """{(category, style): weight} for these genres (None: all of them). Every genre comes up equally often, however many styles it has."""
    from . import batch
    out = {}
    for g in list(batch.CATEGORIES) if picked is None else picked:
        cat, _s, group = g.partition(SIGN)
        if cat not in batch.CATEGORIES:
            continue
        S = _styles(cat, skip_icons, season)
        S = groups.cut(cat, group, S) if group else S
        for s in S:
            out[cat, s] = out.get((cat, s), 0) + 1 / len(S)
    return out


def takes(rec, picked, skip_icons=True):
    """Is this design one of the genres?"""
    from . import batch
    cat, style = rec.get("category") or "", rec.get("style") or ""
    if skip_icons and (rec.get("single_icon") or batch.is_icon(cat, style)):
        return False
    return picked is None or cat in picked or cat in groups.TABLE and cat in batch.CATEGORIES and cat + SIGN + groups.of(cat, style) in picked


# ---------------------------------------------------------------- designs
def unsent(root, picked=None, skip_icons=True, order="mixed", folders=None):
    """[(folder, record, [JPG, EPS])]: designs with a full pair of Alamy files whose EPS was never sent."""
    hist, out = uploader.history_readonly(), []
    for folder in uploader.find_batches(root) if folders is None else folders:
        index = uploader.site_index(folder, SITE)
        for rec in uploader.batch_records(folder):
            if SITE in (rec.get("problems") or {}) or not takes(rec, picked, skip_icons):
                continue
            files = uploader.design_files(folder, SITE, rec, index)
            jpg, eps = ([p for p in files if p.lower().endswith(e)] for e in (".jpg", ".eps"))
            if jpg and eps and not uploader.sent_before(eps, SITE, hist):
                out.append((folder, rec, [jpg[0], eps[0]]))
    uploader._sha_save(force=True)
    if order == "oldest":
        out.reverse()
    elif order == "mixed":
        pools = {}
        for x in out:
            pools.setdefault((x[1].get("category"), x[1].get("style")), []).append(x)
        pools, out = list(pools.values()), []
        random.shuffle(pools)
        while pools:
            out += [p.pop(0) for p in pools]
            pools = [p for p in pools if p]
    return out


def sent_count():
    """How many vectors went to Alamy from here so far."""
    return sum(str(v.get("file", "")).lower().endswith(".eps") for v in uploader.history_readonly().get(SITE, {}).values() if isinstance(v, dict))


# ---------------------------------------------------------------- the connection
def plain(err):
    """What went wrong with the connection, and what to do about it."""
    t = str(err)
    low = t.lower()
    if "login not set" in low:
        return "Type your Alamy email and password first."
    if "encrypted connection" in low:
        return "Alamy didn't offer an encrypted connection. To upload anyway, turn off “Encrypted connections only” under All sites."
    if "inaccessible" in low:
        return "Alamy knows you, but there is no upload folder for this account. Check that it is a contributor account, or ask Alamy to switch on FTP for it."
    if "530" in low or "login" in low:
        return "Alamy didn't accept this email and password. They are the same ones you sign in to alamy.com with (the email, not a user name)."
    if "no 'vectors' folder" in low:
        return "Connected, but this account has no “Vectors” folder. " + ("It has: " + t.partition("(it has: ")[2].rstrip(".)") + ". " if "(it has: " in t else "") + "Ask Alamy to open it for you."
    if "timed out" in low or "getaddrinfo" in low or "name or service" in low or "refused" in low or "unreachable" in low:
        return "Alamy's server can't be reached. Check your internet connection; a firewall or VPN may also block FTP (port 21)."
    return "Couldn't connect: " + t


def check_login(encrypted_only=False):
    """(did it work?, what to say). Looks into the folder the vectors go to; sends nothing."""
    try:
        login = uploader.load_logins()[SITE]
        c = uploader.connect(login, 30, encrypted_only)
        try:
            n = len(c.listdir())
        finally:
            c.close()
        return True, f"Connected to Alamy's “{login['remote_dir']}” folder" + ("" if c.encrypted else " (Alamy's FTP is not encrypted)") + (f"; {n} files there are waiting for Alamy." if n else ".")
    except Exception as e:
        return False, plain(e)


# ---------------------------------------------------------------- making and sending
def _some(n):
    return "1 design is" if n == 1 else f"{n} designs are"


class Job(threading.Thread):
    """Makes designs, sends designs, or both. .state is what the window shows.
    make(n, cats, progress, should_stop) -> (folder, records) or None; root: the folder all batches are in."""

    def __init__(self, choices, root, make, upload=True, encrypted_only=False, connect_first=True):
        super().__init__(daemon=True, name="alamy")
        self.c, self.root, self.make, self.upload, self.enc = settled(choices), root, make, upload, encrypted_only
        self.connect_first = connect_first
        self.state = {"stage": "starting", "text": "Starting…", "part": None, "notes": [], "made": 0, "sent": 0, "folder": None, "csv": ""}
        self.up, self._halt = None, False

    def busy(self):
        return self.state["stage"] not in ("done", "error", "stopped")

    def stop(self):
        self._halt = True
        if self.up:
            self.up.stop()

    def pause(self, on):
        if self.up:
            self.up.pause(on)

    def _say(self, stage, text, part=None):
        self.state.update(stage=stage, text=text, part=part)

    def run(self):
        try:
            self._go()
        except Exception as e:
            self._say("error", f"Something went wrong: {e}")

    def _go(self):
        c = self.c
        if self.upload and self.connect_first:                                # before an hour of drawing, not after it
            self._say("connecting", "Checking your Alamy login…")
            ok, text = check_login(self.enc)
            if not ok:
                return self._say("error", text)
        picks = []
        if c["source"] != "new":
            self._say("looking", "Looking for designs that weren't sent yet…")
            picks = unsent(self.root, c["genres"], c["skip_icons"], c["order"])[:c["n"]]
        want = c["n"] - len(picks) if c["source"] != "made" else 0
        if want and not self._halt:
            picks += self._make(want)
        if self._halt:
            return self._say("stopped", f"Stopped. {self.state['made']} new designs are saved; nothing was sent." if self.state["made"] else "Stopped.")
        if not picks:
            return self._say("error", "No designs to send: none of the ones already made fit these choices." if c["source"] == "made" else "No designs came out. Try more genres.")
        if not self.upload:
            return self._say("done", f"{_some(len(picks))} ready. Look first, then upload.", 1.0)
        self._send(picks)

    def _make(self, want):
        from .bridge import MakeCount
        cats = mix(self.c["genres"], self.c["skip_icons"], self.c["season"] or None)
        if not cats:
            self.state["notes"].append("The chosen genres hold nothing but icons, and icons are skipped.")
            return []
        count = MakeCount(want)

        def progress(msg="", **kw):
            count(msg, **kw)
            self._say("making", f"Making {want} new designs: {count.text()}", count.made / count.n)
        self._say("making", f"Making {want} new designs…", 0.0)
        res = self.make(want, cats, progress, lambda: self._halt)
        folder, recs = (res or (None, []))[:2]
        self.state.update(folder=folder, made=len(recs or []))
        if not folder:
            return []
        out = unsent(self.root, None, self.c["skip_icons"], self.c["order"], [folder])
        if len(out) < len(recs):
            self.state["notes"].append(f"{len(recs) - len(out)} of the new designs didn't pass the checks for Alamy and stay here.")
        return out

    def _send(self, picks):
        self.up = up = uploader.Uploader("", [SITE], self.enc, files_by_site={SITE: [p for _f, _r, files in picks for p in files]})
        self._say("uploading", "Connecting to Alamy…", 0.0)
        if not up.start():
            return self._say("error", "Type your Alamy email and password first.")
        if self._halt:
            up.stop()
        while True:
            st = up.status()
            p = st["sites"][SITE]
            left = f"{p['done']} of {p['total']} files"
            if not st["running"]:
                break
            self._say("paused" if st["paused"] else "uploading", ("Paused: " if st["paused"] else "Uploading: ") + left + (f" · {p['current']}" if p["current"] else ""), p["bytes"] / p["total_bytes"])
            time.sleep(0.3)
        for q in (q for _f, _r, files in picks for q in files):               # it got there before, but the program ended before it could note it
            if any(t.startswith(os.path.basename(q) + " is already on the server") for t in p["notes"]):
                uploader._record(SITE, uploader.file_sha256(q), q)
        uploader.flush_history()
        hist = uploader.load_history()
        sent = [r for _f, r, files in picks if all(uploader.sent_before([q], SITE, hist) for q in files)]
        self.state["sent"] = len(sent)
        self.state["notes"] += p["notes"][-20:] + [plain(e) if "Couldn't connect" in e else e for e in p["errors"][-20:]]
        if sent:
            self.state["csv"] = self._csv(sent)
        if p["state"] == "stopped":
            return self._say("stopped", f"Stopped. {len(sent)} of {len(picks)} designs arrived; the rest can go next time.")
        if len(sent) < len(picks):
            return self._say("error", f"{len(sent)} of {len(picks)} designs arrived. Press Upload again for the rest: nothing is sent twice.")
        self._say("done", f"Done: {_some(len(sent))} at Alamy.", 1.0)

    def _csv(self, recs):
        """The list with ten supertags for every design, to have beside Alamy Image Manager."""
        try:
            d = os.path.join(self.root, "upload_csvs", time.strftime("%Y-%m-%d_%H-%M-%S"))
            os.makedirs(d, exist_ok=True)
            name, head, rows = sites.csv_for(SITE, recs)
            path = os.path.join(d, sites.stamped(d, name))
            sites.write_csv(path, head, rows)
            return path
        except OSError:
            return ""
