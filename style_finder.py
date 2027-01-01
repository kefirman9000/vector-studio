"""Find a style: search every category's styles by name, see a small picture of each, and jump straight to it.

Pictures are drawn in the background worker processes (so the window never waits) and kept on disk, so each one is
drawn only once per app version. "New lately" shows the styles added in recent updates plus any style this PC
hasn't seen before."""
import os
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from vsg import batch, groups
from vsg.thumbs import THUMB, thumb_path as _thumb_path, draw_thumb as _draw_thumb

COLS = 4
MAX_SHOWN = 60


from vsg.find import RELATED  # noqa: E402


def _hits(word, hay):
    """True when a word in hay starts with the search word (or one of its related words): "oil" finds "oil price"
    but not "quatrefoil"."""
    import re
    words = re.findall(r"[a-z0-9]+", hay)
    return any(any(h.startswith(w.strip()) for h in words) for w in RELATED.get(word, [word]))


def all_styles():
    """[(category, style key, label)] for every style in the app."""
    out = []
    for cat, (_kind, mod) in batch.CATEGORIES.items():
        for key, label in mod.STYLES.items():
            out.append((cat, key, label))
    return out


def new_lately(ui):
    """Styles from the recent updates (vsg.whatsnew) plus styles this PC has never listed before."""
    from vsg import whatsnew
    keys = {(c, s) for v in list(whatsnew.NEW)[:4] for c, s in whatsnew.NEW[v]}
    now = {f"{c}|{s}" for c, s, _l in all_styles()}
    seen = set(ui.get("seen_styles") or [])
    if seen:
        keys |= {tuple(k.split("|", 1)) for k in now - seen}
    return keys


def remember_seen(ui):
    ui["seen_styles"] = sorted(f"{c}|{s}" for c, s, _l in all_styles())


class StyleFinder(tk.Toplevel):
    def __init__(self, app, on_pick):
        super().__init__(app)
        self.app, self.on_pick = app, on_pick
        self.title("Find a style")
        self.geometry("920x680")
        self.transient(app)
        self.items = all_styles()
        self.fresh = new_lately(app.ui)
        self.q = queue.Queue()
        self.imgs = {}                 # (cat, style) -> PhotoImage
        self.labels = {}               # (cat, style) -> the item on the canvas that shows its picture
        self.spots = []                # (x0, y0, x1, y1, cat, style) of every cell
        self.asked = set()

        top = ttk.Frame(self, padding=(10, 10, 10, 4))
        top.pack(fill="x")
        ttk.Label(top, text="🔍").pack(side="left")
        self.qv = tk.StringVar()
        e = ttk.Entry(top, textvariable=self.qv, font=("Segoe UI", 12))
        e.pack(side="left", fill="x", expand=True, padx=6)
        self.only_new = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text=f"✨ New lately ({len(self.fresh)})", variable=self.only_new, command=self._refresh).pack(side="left", padx=6)
        self.count_lbl = ttk.Label(self, text="", padding=(12, 0))
        self.count_lbl.pack(anchor="w")
        ttk.Label(self, text="Type a few letters (valentine, oil, map, icons...). Click a picture to use that style.",
                  padding=(12, 0, 12, 4), foreground="#666").pack(anchor="w")

        wrap = ttk.Frame(self)
        wrap.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.cv = tk.Canvas(wrap, highlightthickness=0)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.cv.yview)
        self.cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.cv.pack(side="left", fill="both", expand=True)
        self.cv.configure(bg=ttk.Style().lookup("TFrame", "background") or self.cv.cget("bg"))
        self.cv.bind("<Motion>", lambda ev: self.cv.configure(cursor="hand2" if self._at(ev) else ""))
        self.cv.bind("<Button-1>", lambda ev: self._at(ev) and self._pick(*self._at(ev)))
        self.cv.configure(yscrollincrement=1)      # the app's one wheel handler (install_wheel) scrolls this list

        self.qv.trace_add("write", lambda *a: self._refresh_soon())
        self.bind("<Escape>", lambda ev: self.destroy())
        self.bind("<Return>", lambda ev: self._pick_first())
        self._after = None
        self._refresh()
        e.focus_set()
        self.after(60, self._poll)

    def _refresh_soon(self):
        if self._after:
            self.after_cancel(self._after)
        self._after = self.after(180, self._refresh)

    def _matches(self):
        words = [w for w in self.qv.get().lower().split() if w]
        more = set()                                  # what the search of the Create page finds as well: things that only its designs or options show
        if sum(map(len, words)) > 2:
            from vsg import find
            got = find.search(self.qv.get())
            more = {(c, k) for c, L in got["pools"].items() for k in L}
        out, late = [], []
        for cat, key, label in self.items:
            if self.only_new.get() and (cat, key) not in self.fresh:
                continue
            hay = f"{cat} {key.replace('_', ' ')} {label} {groups.of(cat, key, label)}".lower()
            if all(_hits(w, hay) for w in words):
                out.append((cat, key, label))
            elif (cat, key) in more:
                late.append((cat, key, label))
        out += late
        if self.only_new.get():                       # newest update first
            from vsg import whatsnew
            rank = {}
            for i, v in enumerate(whatsnew.NEW):
                for c, k in whatsnew.NEW[v]:
                    rank.setdefault((c, k), i)
            out.sort(key=lambda t: rank.get((t[0], t[1]), -1))
        # names that start with the first word come first
        if words:
            out.sort(key=lambda t: (not t[2].lower().startswith(words[0]), not t[0].lower().startswith(words[0])))
        return out

    def _refresh(self):
        self._after = None
        cv = self.cv
        cv.delete("all")
        self.labels, self.spots = {}, []
        found = self._matches()
        shown = found[:MAX_SHOWN]
        more = len(found) - len(shown)
        self.count_lbl.configure(text=f"{len(found)} style{'s' if len(found) != 1 else ''}" + (f" (showing {len(shown)}: type more to narrow)" if more else ""))
        self._shown = shown
        ink = ttk.Style().lookup("TLabel", "foreground") or "#1c1c1c"
        bold, small = ("Segoe UI", 9, "bold"), ("Segoe UI", 9)
        y = 6
        for r in range(0, len(shown), COLS):                          # drawn on the canvas itself: hundreds of labels scroll badly
            low = y
            for c, (cat, key, label) in enumerate(shown[r:r + COLS]):
                x = 8 + c * (THUMB + 14)
                img = self.imgs.get((cat, key))
                box = cv.create_rectangle(x, y, x + THUMB, y + THUMB, fill="#E8E8E8", outline="")
                if img:
                    pic = cv.create_image(x + THUMB / 2, y + THUMB / 2, image=img)
                else:
                    pic = cv.create_text(x + THUMB / 2, y + THUMB / 2, text="…", fill="#777777", font=bold)
                    self._want(cat, key)
                self.labels[(cat, key)] = (box, pic, x + THUMB / 2, y + THUMB / 2)
                new = "✨ " if (cat, key) in self.fresh else ""
                t = cv.create_text(x + THUMB / 2, y + THUMB + 5, text=f"{new}{label}", width=THUMB, justify="center", anchor="n", font=bold, fill=ink)
                t = cv.create_text(x + THUMB / 2, cv.bbox(t)[3] + 1, text=cat, width=THUMB, justify="center", anchor="n", font=small, fill="#888888")
                end = cv.bbox(t)[3]
                self.spots.append((x, y, x + THUMB, end, cat, key))
                low = max(low, end)
            y = low + 14
        cv.configure(scrollregion=(0, 0, 8 + COLS * (THUMB + 14), y))
        self.cv.yview_moveto(0)

    def _at(self, ev):
        x, y = self.cv.canvasx(ev.x), self.cv.canvasy(ev.y)
        return next(((c, k) for x0, y0, x1, y1, c, k in self.spots if x0 <= x <= x1 and y0 <= y <= y1), None)

    def _want(self, cat, key):
        if (cat, key) in self.asked:
            return
        self.asked.add((cat, key))
        path = _thumb_path(cat, key)
        if os.path.exists(path):
            self.q.put((cat, key, path))
            return

        def go():
            try:
                from vsg import prefetch
                pool = prefetch.pool()
                p = pool.submit(_draw_thumb, cat, key).result(timeout=180) if pool is not None else _draw_thumb(cat, key)
                self.q.put((cat, key, p))
            except Exception:
                self.q.put((cat, key, None))
        threading.Thread(target=go, daemon=True).start()

    def _poll(self):
        end = time.perf_counter() + 0.01
        try:
            while time.perf_counter() < end:                          # a few at a time, so the window stays free
                cat, key, path = self.q.get_nowait()
                if not path:
                    continue
                try:
                    img = ImageTk.PhotoImage(Image.open(path))
                except Exception:
                    continue
                self.imgs[(cat, key)] = img
                spot = self.labels.get((cat, key))
                if spot:
                    self.cv.delete(spot[1])
                    self.labels[(cat, key)] = (spot[0], self.cv.create_image(spot[2], spot[3], image=img), spot[2], spot[3])
        except queue.Empty:
            pass
        if self.winfo_exists():
            self.after(30 if not self.q.empty() else 80, self._poll)

    def _pick_first(self):
        if getattr(self, "_shown", None):
            self._pick(*self._shown[0][:2])

    def _pick(self, cat, key):
        self.destroy()
        self.on_pick(cat, key)
