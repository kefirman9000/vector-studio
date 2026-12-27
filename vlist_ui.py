"""The video list: every video that waits, is being made or is done, with a picture, the time left, and buttons to cancel or reorder.
More videos can be added while others are being made."""
import datetime
import itertools
import os
import threading
import time
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from vsg import batch

ROW, TW, TH = 74, 100, 58
STATES = {"waiting": "waiting", "working": "being made", "done": "✔ done", "skipped": "skipped: it doesn't move", "cancelled": "cancelled", "stopped": "stopped", "failed": "couldn't be made"}


class VideoList:
    """The videos, in the order they are made. Used from the window and from the thread that makes them."""

    def __init__(self):
        self.rows, self.lock, self.ver = [], threading.Lock(), 0
        self._id = itertools.count(1)

    def add(self, rows):
        with self.lock:
            for r in rows:
                r.update(id=next(self._id), state="waiting", frame=0, frames=0, left=None, cancel=False)
            self.rows += rows
            self.ver += 1

    def drop(self, run):
        """A run that never began."""
        with self.lock:
            self.rows = [r for r in self.rows if r["run"] is not run]
            self.ver += 1

    def ready(self):
        """Those whose run has begun: a run that also saves vectors first is not shown before that."""
        return [r for r in self.rows if r["run"]["on"]]

    def take(self):
        with self.lock:
            r = next((r for r in self.ready() if r["state"] == "waiting"), None)
            if r:
                r["state"], r["began"] = "working", time.time()
                self.ver += 1
            return r

    def set(self, r, state):
        with self.lock:
            r["state"], r["took"] = state, time.time() - r.get("began", time.time())
            self.ver += 1

    def count(self, *states):
        return sum(r["state"] in states for r in self.ready())

    def move(self, r, d):
        """Up or down among those that wait."""
        with self.lock:
            w = [i for i, q in enumerate(self.rows) if q["state"] == "waiting" and q["run"]["on"]]
            k = next((k for k, i in enumerate(w) if self.rows[i] is r), None)
            if k is None:
                return
            to = 0 if d == "top" else max(0, min(len(w) - 1, k + d))
            step = 1 if to > k else -1
            for a in range(k, to, step):
                i, j = w[a], w[a + step]
                self.rows[i], self.rows[j] = self.rows[j], self.rows[i]
            self.ver += 1

    def cancel(self, r):
        with self.lock:
            if r["state"] in ("waiting", "stopped"):
                r["state"] = "cancelled"
            elif r["state"] == "working":
                r["cancel"] = True
            self.ver += 1

    def turn(self, was, now):
        with self.lock:
            for r in self.ready():
                if r["state"] == was:
                    r["state"] = now
            self.ver += 1

    def clear(self):
        """Forget what is over."""
        with self.lock:
            self.rows = [r for r in self.rows if r["state"] in ("waiting", "working", "stopped") or not r["run"]["on"]]
            self.ver += 1

    def seconds_left(self):
        """A guess for all of them, from how long the finished ones took."""
        now = next((r for r in self.ready() if r["state"] == "working"), None)
        took = [r["took"] for r in self.ready() if r["state"] == "done" and r.get("took")][-8:]
        if now and now.get("frame", 0) > 3 and now["left"] is not None:
            took.append(time.time() - now["began"] + now["left"])
        if not took:
            return None
        return (now["left"] or 0 if now else 0) + self.count("waiting") * sum(took) / len(took)


class VideoListMode:
    """Mixed into App."""

    def _vlist(self):
        if not hasattr(self, "_v_list"):
            self._v_list = VideoList()
        return self._v_list

    # ------------------------------------------------------------- making them
    def _video_rows(self, opt, items, run):
        from vsg import anim
        rows = []
        for c in items:
            s, sh = c["s"], opt.get("shapes", ["wide"])
            pat = batch.CATEGORIES[s["category"]][0] == "pattern"
            same = anim.looks(s["W"], s["H"], "wide", s.get("rand_size") or opt.get("ratio"), pat)
            for shape in c.get("shapes") or sh:
                if "wide" in sh and shape == same == "square" or (shape == same == "vertical" and "wide" in sh and abs(s["W"] / s["H"] - 9 / 16) < 0.02):
                    continue                                                  # the design has that shape already: don't make it twice
                m = c.get("meta_override") or c.get("meta") or {}
                rows.append({"c": c, "opt": c.get("opt") or opt, "shape": shape, "run": run, "thumb": self._vthumb(c.get("img")),
                             "title": m.get("title") or batch.CATEGORIES[s["category"]][1].STYLES.get(c["style"], c["style"])})
        return rows

    @staticmethod
    def _vthumb(im):
        if im is None:
            return None
        im = im.convert("RGB")
        im.thumbnail((TW, TH), Image.BILINEAR)
        return im

    def _video_job(self, opt, items, base=None, folder=None):
        """One run of videos, put on the list: (the work, the folder, how many designs). Call it on the UI thread (it reads the output
        folder); the work runs in the background and goes on until nothing on the list waits."""
        base = base or self.settings()["out"]
        folder = folder or os.path.join(base, "videos", datetime.datetime.now().strftime("%Y-%m-%d %H%M%S"))
        run = {"on": False, "folder": folder, "rows": [], "skipped": 0, "csvs": None}
        self._vlist().add(self._video_rows(opt, items, run))

        def work():
            run["on"] = True
            self._videos_work()
        work.run = run
        return work, folder, len(items)

    def _simple_videos_run(self, opt, items):
        work, _folder, n = self._video_job(opt, items)
        self._videos_begin(work.run, f"{n} video design{'s' if n > 1 else ''}")

    def _videos_begin(self, run, what):
        run["on"] = True
        self._vlist().ver += 1
        self.after(150, self._vlist_open)
        if self.worker and self.worker.is_alive():
            self.s_status.configure(text=f"{what} added to the video list. " + ("They follow the ones being made." if self._vlist().count("working") else "They start when this is done."))
            return
        self._videos_go()

    def _videos_go(self):
        """Start on the list, if something on it waits and nothing else is running."""
        L = self._vlist()
        if L.count("waiting") and not (self.worker and self.worker.is_alive()):
            if self._run_bg(self._videos_work, "Making videos…"):
                self.s_status.configure(text="Making videos… see 🎬 Video list for each of them.")

    def _videos_work(self):
        from vsg import sites as S_
        from vsg.export import render
        L = self._vlist()
        while not self.stop_flag.is_set():
            r = L.take()
            if r is None:
                break
            run, c, s = r["run"], r["c"], r["c"]["s"]
            if run["csvs"] is None:
                os.makedirs(run["folder"], exist_ok=True)
                run["csvs"] = S_.RunCsvs(run["folder"])
            if "_info" not in c:                                              # the design's info (for the Shutterstock categories) and, for new scenes, title and keywords
                try:
                    doc, c["_info"], c["_meta"] = batch.make_one(batch.CATEGORIES[s["category"]][1], c["style"], c["seed"], s["W"], s["H"], s["mood"], c.get("season", s["season"]), s["params"])
                    if r["thumb"] is None:
                        c["_thumb"] = self._vthumb(render(doc, 220))
                except Exception:
                    c["_info"], c["_meta"] = c.get("info") or {}, {}
            r["thumb"] = r["thumb"] or c.get("_thumb")
            meta = c.get("meta_override") or c.get("meta") or c["_meta"]
            if c.get("meta_override"):
                meta = dict(c.get("meta") or c["_meta"], **{k: v for k, v in c["meta_override"].items() if v})
            r["title"] = meta.get("title") or r["title"]
            L.ver += 1
            if "season" not in c:
                c["season"] = c["_info"].get("season")
            c["_row"] = r
            n_done = L.count("done", "skipped", "failed")
            try:
                got = self._simple_one_video(r["opt"], c, s, meta, c.get("info") or c["_info"], n_done, n_done + 1 + L.count("waiting"), run["folder"], r["shape"], run["rows"], run["csvs"])
            except Exception as e:
                self._log(f"Couldn't make the video of {c['style']} {c['seed']}: {e}")
                L.set(r, "failed")
            else:
                if got is None:
                    L.set(r, "cancelled" if r["cancel"] else "stopped")
                else:
                    if got:
                        r["file"] = os.path.join(run["folder"], run["rows"][-1][0])
                    else:
                        run["skipped"] += 1
                    L.set(r, "done" if got else "skipped")
            if not any(q["run"] is run and q["state"] == "waiting" for q in L.rows):
                self._video_run_over(run)
        if self.stop_flag.is_set():
            L.turn("waiting", "stopped")
            for run in {id(q["run"]): q["run"] for q in L.rows if q["state"] == "stopped"}.values():
                if run["rows"]:
                    self._video_run_over(run)

    def _video_run_over(self, run):
        rows, k = run["rows"], run["skipped"]
        note = f" ({k} skipped: they don't move; pick a camera move or an extra like snow to include them)" if k else ""
        if rows:
            self._progress(f"✔ {len(rows)} video(s) saved in {run['folder']}{note} · encoded with {rows[-1][4]}", folder=run["folder"], done=1, total=1)
        else:
            self._progress(f"No videos made{note}", done=1, total=1)

    def _videos_next(self):
        """Something finished: go on with videos that were added meanwhile."""
        if not self.stop_flag.is_set():
            self._videos_go()

    # ------------------------------------------------------------- the window
    def _vlist_open(self):
        w = getattr(self, "_v_win", None)
        if w is not None and w.winfo_exists():
            w.lift()
            return
        self._v_win = VideoListWindow(self, self._vlist())


class VideoListWindow(tk.Toplevel):
    def __init__(self, app, L):
        super().__init__(app)
        self.app, self.L, self.seen, self.photos, self.hot = app, L, None, {}, None
        self.title("Video list")
        self.geometry("720x560")
        self.minsize(520, 300)
        self.transient(app)
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        self.head = ttk.Label(f, text="", style="Title.TLabel")
        self.head.pack(anchor="w")
        self.sub = ttk.Label(f, text="", style="Hint.TLabel")
        self.sub.pack(anchor="w", pady=(0, 8))
        br = ttk.Frame(f)
        br.pack(side="bottom", fill="x", pady=(10, 0))
        self.stop = ttk.Button(br, text="■ Stop all", command=app._stop)
        self.stop.pack(side="left")
        self.go = ttk.Button(br, text="▶ Carry on", style="Accent.TButton", command=self.carry_on)
        ttk.Button(br, text="Close", command=self.destroy).pack(side="right")
        ttk.Button(br, text="Clear finished", command=self.clear).pack(side="right", padx=8)
        card = ttk.Frame(f, style="Card.TFrame", padding=1)
        card.pack(fill="both", expand=True)
        cv = self.cv = tk.Canvas(card, highlightthickness=0, bg=app.canvas_bg, yscrollincrement=1)
        sb = ttk.Scrollbar(card, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=lambda a, b: (sb.set(a, b), self.after_idle(self.draw)))
        sb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        cv.bind("<Configure>", lambda e: self.draw(True))
        cv.bind("<Button-1>", self.click)
        cv.bind("<Motion>", lambda e: cv.configure(cursor="hand2" if self.hit(e) else ""))
        self.bind("<Escape>", lambda e: self.destroy())
        self.ink = "#f2f2f2" if app.dark else "#1c1c1c"
        self.dim = "#9aa0a6" if app.dark else "#5f6368"
        self.tick()

    def carry_on(self):
        self.L.turn("stopped", "waiting")
        self.app._videos_go()
        self.draw(True)

    def clear(self):
        self.L.clear()
        self.draw(True)

    def tick(self):
        if not self.winfo_exists():
            return
        try:
            self.draw()
        except tk.TclError:
            return
        self.after(400, self.tick)

    def acts(self, r):
        """The buttons of a row, from the right: (what, sign)."""
        return {"waiting": (("cancel", "✕"), ("down", "▼"), ("up", "▲"), ("top", "⤒")), "working": (("cancel", "✕"),), "stopped": (("cancel", "✕"),), "done": (("open", "📂"),)}.get(r["state"], ())

    def draw(self, new=False):
        from simple_ui import _fmt_secs
        L, cv = self.L, self.cv
        rows = list(L.ready())
        w, vh, top = cv.winfo_width(), cv.winfo_height(), cv.canvasy(0)
        a, b = max(0, int(top // ROW)), int((top + vh) // ROW) + 1
        busy, wait = L.count("working"), L.count("waiting")
        left = L.seconds_left()
        self.head.configure(text=f"🎬 {busy + wait} video{'s' if busy + wait != 1 else ''} to go" if busy + wait else "🎬 No videos waiting")
        self.sub.configure(text=" · ".join(q for q in (f"{L.count('done')} done" if L.count("done") else "", f"about {_fmt_secs(left)} left for all" if left and busy else "", "you can add more while these are made" if busy else "") if q) or "Videos you make show up here.")
        self.stop.state(["!disabled" if busy else "disabled"])
        if L.count("stopped") and not busy:
            self.go.pack(side="left", padx=8)
        else:
            self.go.pack_forget()
        sig = (L.ver, a, b, w)
        if sig != self.seen or new:
            self.seen = sig
            cv.delete("all")
            cv.configure(scrollregion=(0, 0, w, max(vh, len(rows) * ROW)))
            keep = {}
            for i in range(a, min(b, len(rows))):
                self.row(rows[i], i * ROW, w, keep)
            self.photos = keep
            if not rows:
                cv.create_text(w / 2, 80, text="Nothing here yet.\n\nPress 🎞 Videos… or set MAKE to Videos.", justify="center", fill=self.dim, font=("Segoe UI", 10))
        now = next(((i, r) for i, r in enumerate(rows) if r["state"] == "working"), None)
        cv.delete("now")
        if now and a <= now[0] < b:
            i, r = now
            y, x0, x1 = i * ROW, TW + 26, w - 60
            f = r["frame"] / max(1, r["frames"])
            cv.create_text(x0, y + 37, anchor="w", text="cancelling…" if r["cancel"] else f"frame {r['frame']} of {r['frames']}" + (f" · about {_fmt_secs(r['left'])} left" if r["left"] is not None else "") if r["frames"] else "getting ready…",
                           fill=self.dim, font=("Segoe UI", 9), tags="now")
            cv.create_rectangle(x0, y + 52, x1, y + 57, fill="#3a3a3a" if self.app.dark else "#d6d6d6", outline="", tags="now")
            cv.create_rectangle(x0, y + 52, x0 + (x1 - x0) * f, y + 57, fill="#57c8ff" if self.app.dark else "#005fb8", outline="", tags="now")

    def row(self, r, y, w, keep):
        cv = self.cv
        over = r["state"] in ("skipped", "cancelled", "failed")
        cv.create_rectangle(8, y + 7, 8 + TW, y + 7 + TH, fill="#2a2a2a" if self.app.dark else "#e4e4e4", outline="")
        if r["thumb"] is not None:
            ph = self.photos.get(r["id"]) or ImageTk.PhotoImage(r["thumb"], master=self)
            keep[r["id"]] = ph
            cv.create_image(8 + TW / 2, y + 7 + TH / 2, image=ph)
        room = w - TW - 40 - 34 * max(1, len(self.acts(r)))
        t = cv.create_text(TW + 26, y + 18, anchor="w", text=r["title"], fill=self.dim if over else self.ink, font=("Segoe UI Semibold", 10))
        s = r["title"]
        while cv.bbox(t)[2] > TW + 26 + room and len(s) > 8:                  # too long for the row
            s = s[:-6]
            cv.itemconfigure(t, text=s.rstrip() + "…")
        o = r["opt"]
        if r["state"] != "working":
            from simple_ui import _fmt_secs
            shape = {"vertical": " · vertical", "square": " · square"}.get(r["shape"], "")
            cv.create_text(TW + 26, y + 37, anchor="w", fill=self.dim, font=("Segoe UI", 9),
                           text=f"{STATES[r['state']]}{' in ' + _fmt_secs(r['took']) if r['state'] == 'done' and r.get('took') else ''} · {str(o['size']).upper()} {o['fps']} fps · {o['seconds']:g} s{shape}")
        for i, (_what, sign) in enumerate(self.acts(r)):
            x = w - 26 - i * 34
            cv.create_rectangle(x - 14, y + 22, x + 14, y + 50, fill="#2d2d2d" if self.app.dark else "#ececec", outline="")
            cv.create_text(x, y + 36, text=sign, fill=self.ink, font=("Segoe UI", 10))
        cv.create_line(8, y + ROW - 1, w - 8, y + ROW - 1, fill="#333333" if self.app.dark else "#dddddd")

    def hit(self, e):
        rows = self.L.ready()
        i = int(self.cv.canvasy(e.y) // ROW)
        if not 0 <= i < len(rows):
            return None
        k = round((self.cv.winfo_width() - 26 - e.x) / 34)
        a = self.acts(rows[i])
        y = self.cv.canvasy(e.y) - i * ROW
        return (rows[i], a[k][0]) if 0 <= k < len(a) and abs(self.cv.winfo_width() - 26 - k * 34 - e.x) <= 15 and 18 < y < 54 else None

    def click(self, e):
        got = self.hit(e)
        if not got:
            return
        r, act = got
        if act == "cancel":
            self.L.cancel(r)
        elif act == "open":
            self.app._open_path(os.path.dirname(r["file"]))
        else:
            self.L.move(r, {"up": -1, "down": 1}.get(act, "top"))
        self.draw(True)
