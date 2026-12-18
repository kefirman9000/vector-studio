"""Find a style: search every category's styles by name, see a small picture of each, and jump straight to it.

Pictures are drawn in the background worker processes (so the window never waits) and kept on disk, so each one is
drawn only once per app version. "New lately" shows the styles added in recent updates plus any style this PC
hasn't seen before."""
import os
import queue
import threading
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from vsg import batch
from vsg.thumbs import THUMB, thumb_path as _thumb_path, draw_thumb as _draw_thumb

COLS = 4
MAX_SHOWN = 60


# a search word also finds styles named with these related words
RELATED = {
    "valentine": ["heart", "love", "valentine", "romantic", "coquette"], "love": ["heart", "love", "valentine", "wedding"],
    "christmas": ["christmas", "xmas", "winter", "snow", "advent", "festive"], "xmas": ["christmas", "xmas", "winter", "snow"],
    "winter": ["winter", "snow", "christmas", "xmas"], "halloween": ["halloween", "spooky", "pumpkin", "ghost", "skull"],
    "easter": ["easter", "egg", "spring", "bunny"], "spring": ["spring", "easter", "flower", "floral", "botanical", "tulip"],
    "lunar": ["lunar", "chinese", "goat", "lantern"], "goat": ["goat", "lunar", "chinese", "sheep"], "chinese": ["lunar", "chinese", "goat", "lantern"],
    "ramadan": ["ramadan", "eid", "islamic", "crescent"], "eid": ["ramadan", "eid", "islamic"],
    "money": ["money", "finance", "coin", "crypto", "bank", "dollar", "stock"], "crypto": ["crypto", "bitcoin", "blockchain", "coin"],
    "ai": ["ai", "artificial", "neural", "robot", "futuristic", "machine"], "tech": ["tech", "digital", "circuit", "cyber", "data"],
    "map": ["map", "globe", "world", "country"], "flag": ["flag"], "kids": ["kids", "kawaii", "worksheet", "school", "cute"],
    "pattern": ["pattern", "seamless"], "seamless": ["seamless", "pattern"], "frame": ["frame", "border", "badge"],
    "border": ["border", "frame", "divider", "garland"], "icon": ["icon", "symbol"], "icons": ["icon", "symbol"],
    "retro": ["retro", "vintage", "groovy", "y2k", "70s", "80s", "synthwave"], "vintage": ["vintage", "retro", "engraving"],
    "sport": ["sport", "football", "soccer", "basketball", "baseball", "court", "field", "fitness"],
    "food": ["food", "coffee", "fruit", "kitchen", "bakery"], "music": ["music", "note", "guitar", "equalizer", "dj"],
}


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
        self.labels = {}               # (cat, style) -> image Label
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
        self.grid_f = ttk.Frame(self.cv)
        self.cv.create_window((0, 0), window=self.grid_f, anchor="nw")
        self.grid_f.bind("<Configure>", lambda ev: self.cv.configure(scrollregion=self.cv.bbox("all")))
        self.cv.bind("<Enter>", lambda ev: self.cv.bind_all("<MouseWheel>", self._wheel))
        self.cv.bind("<Leave>", lambda ev: self.cv.unbind_all("<MouseWheel>"))

        self.qv.trace_add("write", lambda *a: self._refresh_soon())
        self.bind("<Escape>", lambda ev: self.destroy())
        self.bind("<Return>", lambda ev: self._pick_first())
        self._after = None
        self._refresh()
        e.focus_set()
        self.after(60, self._poll)

    def _wheel(self, ev):
        self.cv.yview_scroll(int(-ev.delta / 120), "units")

    def _refresh_soon(self):
        if self._after:
            self.after_cancel(self._after)
        self._after = self.after(180, self._refresh)

    def _matches(self):
        words = [w for w in self.qv.get().lower().split() if w]
        out = []
        for cat, key, label in self.items:
            if self.only_new.get() and (cat, key) not in self.fresh:
                continue
            hay = f"{cat} {key.replace('_', ' ')} {label}".lower()
            if all(_hits(w, hay) for w in words):
                out.append((cat, key, label))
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
        for w in self.grid_f.winfo_children():
            w.destroy()
        self.labels = {}
        found = self._matches()
        shown = found[:MAX_SHOWN]
        more = len(found) - len(shown)
        self.count_lbl.configure(text=f"{len(found)} style{'s' if len(found) != 1 else ''}" + (f" (showing {len(shown)}: type more to narrow)" if more else ""))
        self._shown = shown
        for i, (cat, key, label) in enumerate(shown):
            cell = ttk.Frame(self.grid_f, padding=6)
            cell.grid(row=i // COLS, column=i % COLS, sticky="n")
            img = self.imgs.get((cat, key))
            il = tk.Label(cell, width=THUMB if img else 22, height=THUMB if img else 9, bg="#E8E8E8", cursor="hand2",
                          image=img if img else "", text="" if img else "…")
            il.pack()
            new = "✨ " if (cat, key) in self.fresh else ""
            tl = ttk.Label(cell, text=f"{new}{label}", wraplength=THUMB, justify="center", font=("Segoe UI", 9, "bold"), cursor="hand2")
            tl.pack()
            cl = ttk.Label(cell, text=cat, wraplength=THUMB, justify="center", foreground="#777", cursor="hand2")
            cl.pack()
            for w in (cell, il, tl, cl):
                w.bind("<Button-1>", lambda ev, t=(cat, key): self._pick(*t))
            self.labels[(cat, key)] = il
            if not img:
                self._want(cat, key)
        self.cv.yview_moveto(0)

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
        try:
            while True:
                cat, key, path = self.q.get_nowait()
                if not path:
                    continue
                try:
                    img = ImageTk.PhotoImage(Image.open(path))
                except Exception:
                    continue
                self.imgs[(cat, key)] = img
                lab = self.labels.get((cat, key))
                if lab is not None and lab.winfo_exists():
                    lab.configure(image=img, text="", width=THUMB, height=THUMB)
        except queue.Empty:
            pass
        if self.winfo_exists():
            self.after(80, self._poll)

    def _pick_first(self):
        if getattr(self, "_shown", None):
            self._pick(*self._shown[0][:2])

    def _pick(self, cat, key):
        self.destroy()
        self.on_pick(cat, key)
