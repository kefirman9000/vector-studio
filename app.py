"""Vector Studio - stock vector generator (Windows desktop app).

Generates stock-ready vectors (backgrounds, tech art, seamless patterns, icon sets, infographic elements,
badges/frames/dividers) with seasonal and international holiday packs, render customization, a review grid,
a job queue, presets, per-site packages for Adobe Stock, Shutterstock, Vecteezy, Freepik, Depositphotos and
123RF, and an uploader.
"""
import datetime
import os
import time
import queue
import random
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, colorchooser

from PIL import Image, ImageTk

from vsg import batch, palettes, updater, seasons, params, uploader, jobs, icons, results, meta_check, backgrounds, tech, finance, cyber, ai
from vsg import sites as SITES
from vsg import mixes
from vsg.export import render
from vsg.version import __version__
from browse_ui import BrowseMode, TILE_SIZES
from simple_ui import SimpleMode
from more_ui import MoreMode
from past_ui import PastMode
from vlist_ui import VideoListMode


def _browser_link_busy():
    try:
        from vsg import bridge
        return bridge.job_running()
    except Exception:
        return False

APP_TITLE = f"Vector Studio {__version__}"
NO_SEASON = "None (evergreen)"
RANDOM_HOLIDAY = "🎲 Random holiday (a different one each design)"
SOME_HOLIDAY = "🎲 Holidays on some designs (about a third)"
SEASON_LABELS = {RANDOM_HOLIDAY: "random", SOME_HOLIDAY: "some", **{s["label"]: k for k, s in seasons.SEASONS.items()}}
TILE = 180
KEEP, DROP = "#2fbf71", "#e5484d"
SIZE_CLASS = {"background": "large_digital", "infographic": "large_digital"}
DEFAULT_SITES = ("adobe", "shutterstock")


def default_out():
    base = os.path.join(os.path.expanduser("~"), "Pictures")
    if not os.path.isdir(base):
        base = os.path.expanduser("~")
    return os.path.join(base, "VectorStudio")


_PHOTO_CACHE = {}


def fit_photo(img, w, h):
    """A Tk image of img scaled to fit w x h. Cached, because turning a picture into a Tk image is the slow part."""
    key = (id(img), w // 8, h // 8)
    ph = _PHOTO_CACHE.get(key)
    if ph is None:
        im = img.copy()
        im.thumbnail((max(8, w), max(8, h)), Image.BILINEAR)
        ph = ImageTk.PhotoImage(im)
        if len(_PHOTO_CACHE) > 60:
            _PHOTO_CACHE.clear()
        _PHOTO_CACHE[key] = (ph, img)        # keep img alive so its id isn't reused
        return ph
    return ph[0]


from vsg.neat import LEVELS as NEAT  # noqa: E402
NAMING = {"code": "Short code (bg-topo-4365297)", "title": "From the title (abstract-topographic-...)",
          "prefix": "My prefix + number (myshop-001)"}
FOLDERS = {"batch": "A new folder for each batch", "day": "Inside a folder for each day", "category": "Inside a folder for each category"}
TITLES = {"long": "Long titles (best for search)", "short": "Short titles"}


class Pages(ttk.Frame):
    """Shows one page at a time; takes the same add()/select() calls a Notebook does, so every section of the
    app can be built into it unchanged. A left navigation bar (built by the app) switches pages."""

    def __init__(self, master, on_show=None, **kw):
        super().__init__(master, **kw)
        self.pages, self.titles, self.current, self.on_show = [], {}, None, on_show
        self.first_show = {}         # page -> builds its contents the first time it is shown (keeps start-up quick)

    def add(self, w, text=""):
        self.pages.append(w)
        self.titles[str(w)] = text
        if self.current is None:
            self.select(w)

    def page_of(self, w):
        while w is not None and w.master is not self:
            w = w.master
        return w

    def select(self, w=None):
        if w is None:
            return str(self.current) if self.current is not None else ""
        if isinstance(w, str):
            w = self.nametowidget(w)
        w = self.page_of(w)
        if w is None or w is self.current:
            return
        build = self.first_show.pop(str(w), None)
        if build:
            build()
        if self.current is not None:
            self.current.pack_forget()
        w.pack(fill="both", expand=True)
        self.current = w
        if self.on_show:
            self.on_show(w)


class Slot(ttk.Frame):
    """A place for one section: add() just packs it (for sections built with a Notebook-style add)."""

    def add(self, w, text=""):
        w.pack(fill="both", expand=True)

    def select(self, w=None):
        return ""


class ScrollFrame(ttk.Frame):
    """A vertically scrollable frame (inner widgets go in .body)."""

    def __init__(self, master, **kw):
        super().__init__(master, **kw)
        self.cv = tk.Canvas(self, highlightthickness=0, bd=0)
        self.sb = ttk.Scrollbar(self, orient="vertical", command=self.cv.yview)
        self.body = ttk.Frame(self.cv)
        fit_scroll(self.cv, self.body)
        self._win = self.cv.create_window((0, 0), window=self.body, anchor="nw")
        self.cv.bind("<Configure>", lambda e: self.cv.itemconfigure(self._win, width=e.width))
        self.cv.configure(yscrollcommand=self.sb.set, yscrollincrement=1)
        self.cv.pack(side="left", fill="both", expand=True)
        self.sb.pack(side="right", fill="y")
        # the mouse wheel is handled once for the whole window (install_wheel), wherever the pointer is inside


from fastui import Shell, fit_scroll, install_wheel, steady_windows  # noqa: E402


class Slider(ttk.Frame):
    def __init__(self, master, text, var, lo, hi, fmt="{:.2f}x", step=0.05, tip=""):
        super().__init__(master)
        self.var, self.fmt, self.step = var, fmt, step
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text=text).pack(side="left")
        self.val = ttk.Label(top, text=fmt.format(var.get()), width=7, anchor="e")
        self.val.pack(side="right")
        self.scale = ttk.Scale(self, from_=lo, to=hi, variable=var, command=self._moved)
        self.scale.pack(fill="x", pady=(0, 2))
        if tip:
            ttk.Label(self, text=tip, style="Hint.TLabel", wraplength=330).pack(anchor="w")
        var.trace_add("write", lambda *a: self.val.configure(text=self.fmt.format(self.var.get())))

    def _moved(self, v):
        v = round(float(v) / self.step) * self.step
        if abs(self.var.get() - v) > 1e-9:
            self.var.set(round(v, 4))


BG_SETS = "Backgrounds as sets (4\u20139)"


class App(BrowseMode, SimpleMode, MoreMode, VideoListMode, PastMode, tk.Tk):
    def __init__(self):
        # start the system keychain (for saved upload passwords) in the background right away: it can take a
        # second, and by the time the Upload page wants the logins it is usually ready
        threading.Thread(target=uploader._keyring, daemon=True, name="keychain-warmup").start()
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1440x920")
        self.minsize(1180, 760)
        # Designs are made in background threads; switching between threads more often keeps the window responsive while they work.
        sys.setswitchinterval(0.001)
        self.ui = jobs._load("ui.json", {})
        os.environ["VS_ICONS"] = "1" if self.ui.get("icons_too") else "0"      # icons are on hold until they are asked for
        batch.PICK.update({k: self.ui.get("pick_" + k, v) for k, v in batch.PICK.items()})
        self.dark = self.ui.get("theme", "dark") == "dark"
        self._theme()
        self.q = queue.Queue()
        self.worker = None
        self.stop_flag = threading.Event()
        self.queue_pause = threading.Event()
        self.last_folder = self.ui.get("last_folder")
        self.cands = []
        self.pick_mode = tk.StringVar(value=self.ui.get("pick_mode", "reject"))
        self.pick_mode.trace_add("write", lambda *a: self._pick_mode_changed())
        self._tile_photos = []
        self._photo = None
        self._last_img = None
        self._prev_gen = 0
        self._prev_after = None
        self.uploader = None
        self.job_list = jobs.load_queue()

        self.cat = tk.StringVar(value=list(batch.CATEGORIES)[0])
        self.season = tk.StringVar(value=NO_SEASON)
        self.mood = tk.StringVar(value="random")
        self.count = tk.IntVar(value=30)
        self.seed = tk.StringVar(value="")
        self.lead_lo = tk.IntVar(value=seasons.LEAD_MONTHS[0])
        self.lead_hi = tk.IntVar(value=seasons.LEAD_MONTHS[1])
        self.size_preset = tk.StringVar()
        self.W = tk.IntVar(value=5600)
        self.H = tk.IntVar(value=3150)
        d = params.RenderParams()
        self.pv = {k: (tk.DoubleVar if isinstance(v, float) else tk.BooleanVar if isinstance(v, bool)
                       else tk.IntVar if isinstance(v, int) else tk.StringVar)(value=v) for k, v in d.to_dict().items()}
        self.site_vars = {s: tk.BooleanVar(value=s in self.ui.get("sites", DEFAULT_SITES)) for s in SITES.SITE_ORDER}
        self.fmt = tk.StringVar(value="eps")
        self.embed = tk.BooleanVar(value=True)
        self.spread = tk.BooleanVar(value=True)
        self.mix_it_up = tk.BooleanVar(value=self.ui.get("mix_it_up", True))
        self.random_cats = tk.BooleanVar(value=False)
        self.rand_size = tk.BooleanVar(value=False)
        _ui = getattr(self, "ui", None) or {}
        self.skip_similar = tk.BooleanVar(value=_ui.get("skip_similar", False))
        # "Backgrounds as sets" is what the owner asked for; switch it on once for anyone still on "One design"
        if not _ui.get("set_mode_v2") and _ui.get("set_n", "One design") == "One design":
            _ui["set_n"] = BG_SETS
        if isinstance(getattr(self, "ui", None), dict):
            self.ui["set_mode_v2"] = True
        self.set_n = tk.StringVar(value=_ui.get("set_n", BG_SETS))      # or "Set of 4" / "Set of 6" / "Set of 9"
        self.style_limit = tk.IntVar(value=_ui.get("style_limit", batch.STYLE_LIMIT))
        for _v in (self.set_n, self.style_limit, self.skip_similar):
            _v.trace_add("write", lambda *a: self._similar_opts())
        self._similar_opts()
        self.split_icons = tk.BooleanVar(value=True)
        self.swatches = tk.BooleanVar(value=False)
        f0 = self.ui.get("formats", {})
        self.f_png = {k: tk.BooleanVar(value=k in f0.get("png", [])) for k in (1000, 2000, 4000, "full")}
        self.f_jpg = {k: tk.BooleanVar(value=k in f0.get("jpg", [])) for k in (2000, "full")}
        self.f_svg = tk.BooleanVar(value=f0.get("svg", False))
        self.f_pdf = tk.BooleanVar(value=f0.get("pdf", False))
        self.f_eps = tk.BooleanVar(value=f0.get("eps", False))
        self.f_pngc = tk.StringVar(value=f0.get("png_custom", ""))
        self.f_edit = tk.BooleanVar(value=f0.get("editable", False))
        self.f_vector = tk.StringVar(value=NEAT.get(f0.get("vector", "neat"), NEAT["neat"]))
        self.f_jpgq = tk.IntVar(value=int(f0.get("jpg_q", 92)))
        self.f_naming = tk.StringVar(value=NAMING.get(f0.get("naming", "code"), NAMING["code"]))
        self.f_prefix = tk.StringVar(value=f0.get("prefix", "design"))
        self.f_folders = tk.StringVar(value=FOLDERS.get(f0.get("folders", "batch"), FOLDERS["batch"]))
        self.f_pack = tk.BooleanVar(value=f0.get("pack", False))
        self.f_zip = tk.BooleanVar(value=f0.get("zip_sites", False))
        self.f_kw = tk.IntVar(value=int(f0.get("kw_max", 49)))
        self.f_titles = tk.StringVar(value=TITLES.get(f0.get("titles", "long"), TITLES["long"]))
        self.open_done = tk.BooleanVar(value=self.ui.get("open_done", False))
        self.auto_prev = tk.BooleanVar(value=self.ui.get("auto_preview", True))
        self.out = tk.StringVar(value=self.ui.get("out", default_out()))
        self.style_vars = {}
        self.enc_only = tk.BooleanVar(value=False)
        self.skip_sent = tk.BooleanVar(value=True)
        self.up_folder = tk.StringVar(value=self.last_folder or "")

        self.cur = None            # (style, seed, color seed) of the design shown in Preview
        self.meta_overrides = {}   # edited metadata per previewed design
        self.history = []          # recent previews: (img, meta, info, style, seed, settings)
        self._build()
        self._style_texts()
        self._on_category()
        self._refresh_queue()
        self.after(50, self._dark_titlebar)
        self._shortcuts()
        for v in list(self.pv.values()) + [self.season, self.mood, self.W, self.H] + list(self.site_vars.values()):
            v.trace_add("write", lambda *a: self._changed())
        self.after(120, self._poll)
        def warm():                                 # start the drawing processes once the window is up, not while
            try:                                    # it's still being built (that made start-up crawl)
                from vsg import prefetch
                prefetch.warm()
            except Exception:
                pass
        self.after(1200, warm)
        self.after(1500, lambda: self._check_updates(silent=True))
        self._go("Create")                          # always open on the scrolling designs
        self.protocol("WM_DELETE_WINDOW", self._close)
        self._start_browser_link()

    def _start_browser_link(self):
        """The local link the Vector Studio Dreamstime extension talks to (this computer only, pairing code needed)."""
        self._out_cache = self.out.get()
        self.out.trace_add("write", lambda *a: setattr(self, "_out_cache", self.out.get()))
        try:
            from vsg import bridge
            bridge.start(lambda: self._out_cache, self.ui.get("upload_enc_only", False))
            bridge.set_maker(self._link_make)
        except Exception:
            pass
        self._link_s = None
        try:
            from vsg import report, lagwatch
            report.install(self)
            lagwatch.start(self)                    # notes what the window was busy with whenever it freezes
        except Exception:
            pass
        steady_windows(self)
        install_wheel(self)                         # one mouse-wheel handler: scrolls whatever is under the pointer
        self.after(1000, self._poll_pairing)

    def _link_make(self, n, cats, progress, should_stop):
        """For the Dreamstime extension (runs on its thread): make n new designs with the Create settings,
        Dreamstime always ticked, from the chosen categories or the saved category mix."""
        s = self._link_s or self._link_fallback()
        sites = list(dict.fromkeys(list(s["sites"]) + ["dreamstime"]))
        mood = s["mood"]
        if cats == ["*"]:                  # a fresh weekly batch: every category, random look
            mix, mood = list(batch.CATEGORIES), "random"
        else:
            mix = [c for c in (cats or []) if c in batch.CATEGORIES] or s.get("cat_mix")
        os.makedirs(s["out"], exist_ok=True)
        from vsg import makeproc                  # in its own process: the window stays responsive
        return makeproc.run(dict(count=n, mood=mood, fmt=s["fmt"], out_root=s["out"], embed_xmp=s["embed"], seed=None,
                                 check_history=s["dedupe"], season=None, sites=sites, rp_dict=dict(s["params"]),
                                 split_icons=s.get("split_icons", True), swatches=s.get("swatches", False),
                                 formats=s.get("formats"), mix=s.get("mix_it_up", False), cats=mix,
                                 rand_size=s.get("rand_size", False)), progress, should_stop)

    def _make_report(self):
        """The report counts the unsent designs, which can take a while: that is done first, off the window's thread."""
        root = getattr(self, "_out_cache", "") or ""
        self.status.configure(text="Making the report…")

        def work():
            try:
                from vsg import bridge
                if root:
                    bridge.unsent_designs(root)              # (remembered for a minute)
            except Exception:
                pass
            self.q.put((None, {"call": self._show_report}))
        threading.Thread(target=work, daemon=True, name="report").start()

    def _show_report(self):
        """A summary of what Vector Studio is doing (no passwords or codes): saved as a .txt and copied to paste."""
        from vsg import report
        self.status.configure(text="Ready")
        try:
            path, text = report.save(self)
        except Exception as e:
            messagebox.showerror(APP_TITLE, f"Couldn't make the report: {e}")
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
        except Exception:
            pass
        if messagebox.askyesno(APP_TITLE, "The report is copied: paste it into the chat (Ctrl+V).\n\nIt's also saved as\n"
                                          f"{path}\n\nOpen its folder?"):
            try:
                os.startfile(os.path.dirname(path))
            except Exception:
                pass

    def _build_link_strip(self):
        """A strip under the top bar, on every page, while the Dreamstime extension has Vector Studio working:
        what it's doing, how far along, that the app stays usable, and Show / Stop."""
        f = self.link_strip = tk.Frame(self.shell, bg="#1E3A8A")
        self.ls_text = tk.Label(f, text="", bg="#1E3A8A", fg="#FFFFFF", font=("Segoe UI Semibold", 10), anchor="w")
        self.ls_text.pack(side="left", padx=(14, 8), pady=5)
        self.ls_bar = ttk.Progressbar(f, mode="determinate", length=220, maximum=1000)
        self.ls_bar.pack(side="left", padx=6)
        self.ls_hint = tk.Label(f, text="", bg="#1E3A8A", fg="#BFD3FF", font=("Segoe UI", 9))
        self.ls_hint.pack(side="left", padx=6)
        tk.Button(f, text="Stop", command=self._link_stop, relief="flat", bg="#DC2626", fg="#FFFFFF",
                  activebackground="#B91C1C", padx=10).pack(side="right", padx=(4, 14), pady=4)
        tk.Button(f, text="Show", command=lambda: self._go_dreamstime(), relief="flat", bg="#3B5BDB", fg="#FFFFFF",
                  activebackground="#364FC7", padx=10).pack(side="right", padx=4, pady=4)
        self._ls_shown = False

    def _link_stop(self):
        from vsg import bridge
        j = bridge._state.get("job")
        if j:
            j.stop()

    def _link_strip_update(self):
        """Called every second: show, fill in or hide the extension's strip."""
        from vsg import bridge
        j = bridge._state.get("job")
        st = j.status() if j else None
        busy = bool(st and st["stage"] in ("starting", "making", "uploading", "waiting_csv"))
        if busy:
            frac, what = None, "working"
            if st.get("making") or st["stage"] == "making":
                n = st.get("make_total") or 0
                what = f"making {n} new designs: {st.get('make_step') or st.get('made', 0)}"
                frac = (st.get("made") or 0) / n if n else None
            elif st["stage"] == "uploading":
                sub = st.get("step")
                if sub == "intake":
                    t, left = st.get("jpg_total") or 0, st.get("intake_left") or 0
                    what, frac = f"Dreamstime is taking in the JPGs: {t - left} of {t}", (t - left) / t if t else None
                elif sub == "vectors":
                    what = f"uploading vector files: {st.get('eps_done', 0)} of {st.get('eps_total', 0)}"
                    frac = st.get("eps_done", 0) / max(1, st.get("eps_total", 0))
                else:
                    what = f"uploading JPGs: {st.get('jpg_done', 0)} of {st.get('jpg_total', 0)}"
                    frac = st.get("jpg_done", 0) / max(1, st.get("jpg_total", 0))
            elif st["stage"] == "waiting_csv":
                what = "sending the CSV (titles and keywords) once Dreamstime has the files"
            elif st["stage"] == "starting":
                what = "starting"
            self.ls_text.configure(text=f"🔗 Dreamstime extension: {what}")
            self.ls_bar.configure(value=int(frac * 1000) if frac is not None else 0)
            self.ls_hint.configure(text="runs in the background, keep using the app")
            if not self._ls_shown:
                self.link_strip.pack(fill="x", after=self.appbar)
                self._ls_shown = True
        elif self._ls_shown:
            done = st and st["stage"] == "csv_sent"
            self.ls_text.configure(text="🔗 Dreamstime extension: done, the extension submits them now" if done else
                                   "🔗 Dreamstime extension: stopped" if st and st["stage"] in ("stopped", "error") else "")
            self.ls_bar.configure(value=1000 if done else 0)
            if not getattr(self, "_ls_hide_at", 0):
                self._ls_hide_at = time.time() + 8          # leave the result up for a few seconds
            elif time.time() > self._ls_hide_at:
                self.link_strip.pack_forget()
                self._ls_shown, self._ls_hide_at = False, 0

    def _link_fallback(self):
        """Settings to make Dreamstime designs with when the Create tab's can't be read (no Tk calls: any thread)."""
        return {"mood": "random", "fmt": "eps", "out": getattr(self, "_out_cache", "") or default_out(), "embed": True,
                "dedupe": True, "sites": ["dreamstime"], "params": params.RenderParams().to_dict(), "cat_mix": None}

    def _poll_pairing(self):
        try:
            self._link_strip_update()
        except Exception:
            pass
        self._poll_pairing_inner()

    def _poll_pairing_inner(self):
        """The Dreamstime extension asked to connect: Allow / Deny (Allow hands it the pairing code). Also keeps a
        copy of the Create settings for designs the extension asks Vector Studio to make (read here, on the UI thread)."""
        try:
            if not getattr(self, "_link_s_at", 0) or time.time() - self._link_s_at > 5:
                self._link_s = {**self.settings(), "cat_mix": self._cat_mix()}
                self._link_s_at = time.time()
        except Exception:
            self._link_s = self._link_s or self._link_fallback()
        try:
            from vsg import bridge
            for rid, who in bridge.pair_requests():
                try:
                    self.deiconify()
                    self.lift()
                    self.attributes("-topmost", True)
                    self.after(400, lambda: self.attributes("-topmost", False))
                except Exception:
                    pass
                ok = messagebox.askyesno(
                    "Connect the Dreamstime extension?",
                    "The Vector Studio for Dreamstime extension in your browser wants to connect to this app.\n\n"
                    "Allow it to send your designs to Dreamstime and see your upload progress?\n\n"
                    "Only say Yes if you just clicked 'Connect' in the extension.", parent=self)
                bridge.answer_pair(rid, ok)
        except Exception:
            pass
        self.after(1000, self._poll_pairing)

    # ================================================================ theme
    def _theme(self):
        try:
            import sv_ttk
            sv_ttk.set_theme("dark" if self.dark else "light")
        except Exception:
            self._fallback_theme()
        st = ttk.Style()
        fg2 = "#b4b9bf" if self.dark else "#5f6368"
        st.configure("Hint.TLabel", foreground=fg2, font=("Segoe UI", 9))
        st.configure("Head.TLabel", font=("Segoe UI Semibold", 11))
        st.configure("Big.TLabel", font=("Segoe UI Semibold", 14))
        st.configure("Accent.TLabel", foreground="#f5a524")
        st.configure("Good.TLabel", foreground="#2fbf71")
        st.configure("Bad.TLabel", foreground="#e5484d")
        self._simple_styles(st)
        self.canvas_bg = "#1c1c1c" if self.dark else "#e9e9ea"

    def _fallback_theme(self):
        """Dark/light clam theme when sv-ttk isn't installed."""
        st = ttk.Style()
        st.theme_use("clam")
        bg, fg, field, sel = ("#202020", "#e8e8e8", "#2c2c2c", "#3b82f6") if self.dark else ("#f3f3f3", "#1f1f1f", "#ffffff", "#2563eb")
        st.configure(".", background=bg, foreground=fg, fieldbackground=field, bordercolor="#3a3a3a" if self.dark else "#c8c8c8",
                     troughcolor=field, selectbackground=sel, selectforeground="#ffffff", font=("Segoe UI", 9))
        for w in ("TFrame", "TLabel", "TCheckbutton", "TRadiobutton", "TLabelframe", "TLabelframe.Label", "TNotebook"):
            st.configure(w, background=bg, foreground=fg)
        st.configure("TButton", background=field, foreground=fg, padding=(10, 4))
        st.map("TButton", background=[("active", sel)], foreground=[("active", "#ffffff")])
        st.configure("Accent.TButton", background=sel, foreground="#ffffff")
        st.configure("TNotebook.Tab", background=field, foreground=fg, padding=(12, 5))
        st.map("TNotebook.Tab", background=[("selected", bg)])
        st.configure("Treeview", background=field, fieldbackground=field, foreground=fg, rowheight=24)
        st.configure("TEntry", fieldbackground=field, foreground=fg, insertcolor=fg)
        st.configure("TCombobox", fieldbackground=field, foreground=fg, background=field)
        st.configure("TSpinbox", fieldbackground=field, foreground=fg, background=field)
        self.configure(bg=bg)

    def _style_texts(self):
        bg, fg = ("#1b1b1b", "#e8e8e8") if self.dark else ("#ffffff", "#1f1f1f")
        for w in (getattr(self, n, None) for n in ("meta_txt", "log", "up_txt")):
            if w:
                w.configure(bg=bg, fg=fg, insertbackground=fg, selectbackground="#3b82f6", padx=8, pady=6, borderwidth=0)
        for cv in (getattr(self, n, None) for n in ("canvas", "grid_cv", "hist_cv", "pal_strip", "s_canvas", "s_kept_cv", "b_cv")):
            if cv:
                cv.configure(bg=self.canvas_bg)
        if getattr(self, "s_nav", None):
            self.s_nav.restyle(self.dark)

    def _dark_titlebar(self):
        """Windows 10/11: make the title bar match the theme."""
        if sys.platform != "win32":
            return
        try:
            import ctypes
            self.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            val = ctypes.c_int(1 if self.dark else 0)
            for attr in (20, 19):
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val), ctypes.sizeof(val)) == 0:
                    break
            # repaint just the title bar. Hiding and re-showing the window did the same but redrew every widget
            # in it, with a visible flash, which made switching the theme feel slow
            SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER, SWP_NOACTIVATE, SWP_FRAMECHANGED = 0x1, 0x2, 0x4, 0x10, 0x20
            ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0,
                                              SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED)
        except Exception:
            pass

    def _toggle_theme(self):
        self.dark = not self.dark
        try:
            self.configure(cursor="watch")              # restyling every widget takes a moment: say so
            self.update_idletasks()
        except tk.TclError:
            pass
        self._theme()
        self._style_texts()
        self._dark_titlebar()
        try:
            self.configure(cursor="")
        except tk.TclError:
            pass
        self.ui["theme"] = "dark" if self.dark else "light"
        jobs._save("ui.json", self.ui)

    # ================================================================ layout
    NAV = [("MAKE", ["Create", "Batch", "Review"]), ("SETTINGS", ["Customize", "Sites & output", "Logins"]),
           ("SELL", ["Upload", "Results", "Queue"])]
    NAV_ICONS = {"Create": "✨", "Batch": "🧪", "Review": "✅", "Customize": "🎛", "Sites & output": "🌐", "Upload": "⬆",
                 "Results": "📈", "Queue": "🗂", "Logins": "🔑"}

    def _build(self):
        """One window: a navigation bar on the left and one page at a time on the right."""
        self.shell = Shell(self, self._resize_boxes, self._resized)           # holds everything: see there
        self._build_appbar()
        self._build_link_strip()
        sb = ttk.Frame(self.shell, padding=(14, 4, 14, 6))          # status bar along the bottom
        sb.pack(side="bottom", fill="x")
        self.pb = ttk.Progressbar(sb, mode="determinate", length=240)   # shown only while something runs
        self.status = ttk.Label(sb, text="Ready", style="Hint.TLabel")
        ttk.Button(sb, text="📂 Output folder", command=self._open_folder).pack(side="right", padx=2)
        self.log_btn = ttk.Button(sb, text="Show log", width=9, command=self._toggle_log)
        self.log_btn.pack(side="right", padx=2)
        self.status.pack(side="left", padx=8, fill="x", expand=True)      # after the buttons: a long message is cut off, they stay
        self.stop_btn = ttk.Button(sb, text="■ Stop", command=self._stop, state="disabled")   # shown only while working
        self.log_frame = ttk.Frame(self.shell, padding=(14, 0, 14, 0))
        self.log = tk.Text(self.log_frame, height=8, wrap="none", font=("Consolas", 9), relief="flat")
        self.log.pack(fill="both", expand=True)

        self.body = ttk.Frame(self.shell)
        self.body.pack(fill="both", expand=True)
        self.nav = ttk.Frame(self.body, padding=(10, 10, 4, 10))
        self.nav.pack(side="left", fill="y")
        ttk.Separator(self.body, orient="vertical").pack(side="left", fill="y")
        self.pages = Pages(self.body, on_show=self._page_shown)
        self.pages.pack(side="left", fill="both", expand=True)
        self.nb = self.side = self.pages        # old notebook names still work: .select(tab) shows that page

        self._build_simple()
        self.pages.add(self.simple_frame, text="Create")
        self.tab_create = self.simple_frame

        # Batch: settings on the left, preview on the right
        bp = self.tab_batch = ttk.Frame(self.pages)
        pw = ttk.PanedWindow(bp, orient="horizontal")
        pw.pack(fill="both", expand=True)
        left = ttk.Frame(pw, padding=(10, 8, 6, 8))
        right = ttk.Frame(pw, padding=(6, 8, 10, 8))
        pw.add(left, weight=0)
        pw.add(right, weight=1)
        acts = ttk.Frame(left)
        acts.pack(side="bottom", fill="x", pady=(6, 0))
        acts.columnconfigure((0, 1), weight=1)
        self.review_btn = ttk.Button(acts, text="✅ Make, then let me pick", command=self._make_candidates, style="BigAccent.TButton")
        self.review_btn.grid(row=0, column=0, columnspan=2, sticky="ew", padx=2, pady=2)
        self.gen_btn = ttk.Button(acts, text="⚡ Make and save them all now", command=self._start)
        self.gen_btn.grid(row=1, column=0, columnspan=2, sticky="ew", padx=2, pady=2)
        pm = ttk.Frame(acts)
        pm.grid(row=2, column=0, columnspan=2, sticky="w", padx=2)
        ttk.Label(pm, text="When I pick, start with:").pack(side="left")
        ttk.Radiobutton(pm, text="all kept (I click the ones to throw out)", variable=self.pick_mode, value="reject").pack(side="left", padx=(6, 0))
        ttk.Radiobutton(pm, text="none kept (I click the ones I want)", variable=self.pick_mode, value="keep").pack(side="left", padx=(6, 0))
        ttk.Label(acts, text="Pick = you choose the keepers in Review before anything is saved. Save all = straight to your folder.",
                  style="Hint.TLabel", wraplength=420).grid(row=3, column=0, columnspan=2, sticky="w", padx=2)
        ttk.Button(acts, text="🗂 Add to queue", command=self._add_job).grid(row=4, column=0, sticky="ew", padx=2, pady=2)
        mb_ = ttk.Menubutton(acts, text="More ▾")
        mm_ = tk.Menu(mb_, tearoff=0)
        mm_.add_command(label="🎲 Totally random batch…", command=self._random_batch)
        mm_.add_command(label="📚 Printable PDF pack…", command=self._pdf_pack)
        mm_.add_command(label="🗓 Holiday packs…", command=self._holiday_pack)
        mb_["menu"] = mm_
        mb_.grid(row=4, column=1, sticky="ew", padx=2, pady=2)
        pr = ttk.Frame(acts)
        pr.grid(row=5, column=0, columnspan=2, sticky="w", padx=2)
        ttk.Button(pr, text="Preview", command=self._preview).pack(side="left")
        ttk.Checkbutton(pr, text="Live", variable=self.auto_prev).pack(side="left", padx=6)
        lslot = Slot(left, width=440)
        lslot.pack(fill="both", expand=True)
        self._build_make(lslot)
        rslot = Slot(right)
        rslot.pack(fill="both", expand=True)
        self._build_preview(rslot)
        self.pages.add(bp, text="Batch")

        self._build_review(self.pages)
        self._build_customize(self.pages)
        self._build_output(self.pages)
        self._build_upload(self.pages)
        self._build_results(self.pages)
        self._build_queue(self.pages)
        self._build_logins(self.pages)
        self._build_nav()

    def _resize_boxes(self):
        """What stands in for the page while the window is being resized (Shell): a function of its size that gives the boxes."""
        rx, ry = self.shell.winfo_rootx(), self.shell.winfo_rooty()
        at = lambda w: (w.winfo_rootx() - rx, w.winfo_rooty() - ry, w.winfo_width(), w.winfo_height())
        W0 = self.shell.winfo_width()
        top = self.appbar.winfo_height()
        left = [(x + 4, y + 7, x + w - 26, y + h - 7) for x, y, w, h in (at(b) for b in self.nav_btns.values())]
        x0 = at(self.pages)[0] + 12
        create = self.pages.current is getattr(self, "tab_create", None)
        right = 0
        y1, tile, cols_w = top + 14, 260, None
        if create:
            wall = self.b_cv if self._b_many() else self.s_canvas
            x, y, w, h = at(wall)
            x0, y1, right = x, y, max(0, W0 - x - w)
            if self._b_many():
                cols_w = TILE_SIZES[self.b_tile_size.get()]
        nav_r = at(self.pages)[0]

        def boxes(w, h):
            B = [(14, 12, 150, top - 12), (w - 230, 10, w - 14, top - 10)] + [b for b in left if b[3] < h - 40]
            if create:
                B += [(nav_r + 14, y, x0 - 26, y + 18) for y in range(top + 30, h - 60, 29)]
                B += [(x0, y, w - right, y + 24) for y in range(top + 12, y1 - 30, 36)]
                B += [(w - right + 22, top + 30, w - 14, h * 0.5), (w - right + 22, h * 0.5 + 16, w - 14, h * 0.5 + 60)] if right > 60 else []
                B += [(w - right + 22, y, w - 14, y + 24) for y in range(round(h * 0.5) + 76, h - 60, 34)] if right > 60 else []
            e = w - max(right, 14)
            if create and cols_w is None:
                return B + [(x0, y1, e, h - 190)]
            n = max(1, round((e - x0) / ((cols_w or tile) + 10)))
            tw = (e - x0) / n
            for i in range(n):
                y, j = y1, 0
                while y < h - 60:
                    th = tw * (0.62, 0.95, 0.75)[(i + j) % 3]
                    B.append((x0 + i * tw, y, x0 + (i + 1) * tw - 10, min(h - 56, y + th)))
                    y, j = y + th + 10, j + 1
            return B
        return boxes

    def _resized(self):
        """The new size is laid out: fill the wall before the boxes go."""
        if self.pages.current is getattr(self, "tab_create", None):
            if self._b_many():
                self._b_relayout()
                end = time.perf_counter() + 0.15
                while getattr(self, "_b_more", False) and time.perf_counter() < end:
                    self._b_tick()
            else:
                self._simple_show()
        self.update_idletasks()

    def _build_nav(self):
        self.page_var = tk.StringVar()
        self.nav_btns = {}
        by_title = {t: p for p, t in ((p, self.pages.titles[str(p)]) for p in self.pages.pages)}
        for head, names in self.NAV:
            ttk.Label(self.nav, text=head, style="Caps.TLabel").pack(anchor="w", padx=6, pady=(10, 2))
            for nm in names:
                page = by_title.get(nm)
                if page is None:
                    continue
                b = ttk.Radiobutton(self.nav, text=f"{self.NAV_ICONS.get(nm, '•')}  {nm}", value=str(page), variable=self.page_var,
                                    style="Nav.Toolbutton", command=lambda p=page: self.pages.select(p))
                b.pack(fill="x", pady=1)
                self.nav_btns[str(page)] = b
        import tkinter.font as tkfont                                         # as wide as the longest name in bold: it never changes
        bold = tkfont.Font(family="Segoe UI Semibold", size=10)
        self.nav.configure(width=max([max(b.winfo_reqwidth(), bold.measure(b.cget("text")) + 34) for b in self.nav_btns.values()]) + 14)
        self.nav.pack_propagate(False)
        self._page_shown(self.pages.current)

    def _page_shown(self, page):
        """Highlight the page in the navigation bar; Create's keyboard shortcuts only work on Create."""
        if not hasattr(self, "nav_btns"):
            return
        self.page_var.set(str(page))
        for key, b in self.nav_btns.items():
            b.configure(style="NavOn.TButton" if key == str(page) else "Nav.Toolbutton")
        on_create = page is getattr(self, "tab_create", None)
        self._simple_bind(on_create)
        self.ui["page"] = self.pages.titles.get(str(page), "Create")
        if on_create and self._b_many():
            self.after(30, self._b_start)
        elif on_create and not self.s_cur:
            self._simple_next()
        if page is getattr(self, "tab_batch", None) and not getattr(self, "_batch_seen", False):
            self._batch_seen = True
            self.after(50, self._preview)
        if page is getattr(self, "tab_upload", None) and hasattr(self, "up_panel"):
            self.up_panel.refresh()

    def _go(self, title):
        for p in self.pages.pages:
            if self.pages.titles[str(p)] == title:
                self.pages.select(p)
                return

    def _build_appbar(self):
        """One bar across the top for both modes: name, Simple/Advanced switch, update notice, help, theme."""
        bar = self.appbar = ttk.Frame(self.shell, padding=(14, 8, 14, 8))
        bar.pack(fill="x")
        ttk.Label(bar, text="◆", style="Logo.TLabel").pack(side="left")
        ttk.Label(bar, text="Vector Studio", style="Big.TLabel").pack(side="left", padx=(6, 0))
        ttk.Label(bar, text=f"v{__version__}", style="Hint.TLabel").pack(side="left", padx=(6, 18), pady=(6, 0))
        more = ttk.Menubutton(bar, text="⋯", width=3)
        mm = tk.Menu(more, tearoff=0)
        mm.add_command(label="❓ Help", command=self._help)
        mm.add_command(label="⟳ Check for updates", command=self._check_updates)
        mm.add_separator()
        mm.add_command(label="📋 Report for Claude", command=self._make_report)
        more["menu"] = mm
        more.pack(side="right")
        ttk.Button(bar, text="◐", width=3, command=self._toggle_theme).pack(side="right", padx=6)
        # only shown once a newer version is out (the app checks by itself); "Check for updates" is in the ⋯ menu
        self.upd_btn = ttk.Button(bar, text="⟳ Check for updates", command=self._check_updates)
        self._upd_before = more
        ttk.Button(bar, text="🔍 Find a style", command=self._find_style).pack(side="right", padx=6)
        self.banner = self.s_banner = ttk.Label(bar, text="", style="Good.TLabel", cursor="hand2", font=("Segoe UI Semibold", 10))
        self.banner.pack(side="right", padx=14)
        self.banner.bind("<Button-1>", lambda e: self._check_updates())
        ttk.Separator(self).pack(fill="x")

    def _help(self):
        if self.pages.current is self.tab_create:
            return self._simple_help()
        messagebox.showinfo("How it works", (
            "✨ Create: scroll through endless new designs (or see them one at a time) and keep the ones you like, or make a batch or candidates to review.\n\n"
            "🧪 Batch: go through steps 1 to 5 (what, how many, size, look, where it's saved). The box at the top says in plain "
            "words what will happen. Then press 'Make, then let me pick' (you choose the keepers in Review), 'Make and save "
            "them all now' (straight to your folder) or 'Add to queue' (do it later). 🎲 Totally random batch randomizes everything.\n\n"
            "📚 Printable PDF pack (Batch page): one PDF with many matching pages: alphabet tracing A to Z, numbers and counting, "
            "math practice, mazes easy to hard, a preschool mix, or a mandala coloring book, on Letter or A4, with a cover and a "
            "preview image for your listing. 🗓 Holiday packs: one click makes a batch for Valentine's Day, Lunar New Year, "
            "St Patrick's Day, Easter, Mother's Day or graduation.\n\n"
            "📦 Sites & output: quick setups (Adobe only, all sites, stock + Etsy files, just image files), extra PNG/JPG/SVG/PDF "
            "sizes, file names (short code, from the title, or your own prefix), folders by batch, day or category, zipped site "
            "folders, short or long titles, keywords per design and JPG quality.\n\n"
            "✅ Review: click the ones to throw out (or tick \"Click the ones I want\" to start with none kept and click your keepers), double-click to inspect, then Export kept.\n\n"
            "🎛 Customize fine-tunes size, detail, colors and layout. 🌐 Sites & output picks the sites, folder and extra files.\n\n"
            "⬆ Upload sends finished batches to the sites. 📈 Results imports your sales. 🗂 Queue runs saved jobs.\n\n"
            "Shortcuts: F5 re-roll · Ctrl+B variations · Ctrl+G generate · Ctrl+K add to queue · Ctrl+F find a style"))

    def _empty_state(self, parent, title, text, btn=None, cmd=None):
        """A centred message with one button, laid over an empty list; show/hide with .show(True/False)."""
        box = ttk.Frame(parent, padding=24)
        ttk.Label(box, text=title, style="Head.TLabel").pack()
        ttk.Label(box, text=text, style="Hint.TLabel", wraplength=420, justify="center").pack(pady=(4, 12))
        if btn:
            ttk.Button(box, text=btn, command=cmd, style="Accent.TButton").pack()
        box.show = lambda on: box.place(relx=0.5, rely=0.42, anchor="center") if on else box.place_forget()
        return box

    def _section(self, parent, text):
        ttk.Label(parent, text=text, style="Head.TLabel").pack(anchor="w", pady=(12, 4))

    # ---------------------------------------------------------------- Make tab
    def _build_make(self, nb):
        """The Batch page, as numbered steps with a plain-English summary of what will happen."""
        sf = ScrollFrame(nb)
        nb.add(sf, text="Make")
        f = ttk.Frame(sf.body, padding=8)
        f.pack(fill="both", expand=True)
        box = ttk.Frame(f, padding=(10, 8), relief="solid", borderwidth=1)
        box.pack(fill="x")
        ttk.Label(box, text="WHAT WILL HAPPEN", style="Caps.TLabel").pack(anchor="w")
        self.sum_lbl = ttk.Label(self._s_fixed(box, 4, fill="x", pady=(2, 0)), text="", wraplength=380, justify="left")      # its text grows and shrinks, its place doesn't
        self.sum_lbl.pack(anchor="nw")

        # 1 what
        self._section(f, "①  What to make")
        wr = ttk.Frame(f)
        wr.pack(fill="x")
        ttk.Radiobutton(wr, text="One category", variable=self.random_cats, value=False, command=self._what_mode).pack(side="left")
        ttk.Radiobutton(wr, text="A mix of categories", variable=self.random_cats, value=True, command=self._what_mode).pack(side="left", padx=12)
        self.cat_cb = cb = ttk.Combobox(f, textvariable=self.cat, values=list(batch.CATEGORIES), state="readonly")
        cb.pack(fill="x", pady=(4, 0))
        cb.bind("<<ComboboxSelected>>", lambda e: self._on_category())
        fr = ttk.Frame(f)
        fr.pack(fill="x", pady=(4, 0), before=cb)
        ttk.Button(fr, text="🔍 Find a style…", command=self._find_style).pack(side="left")
        ttk.Label(fr, text="search all styles with pictures (Ctrl+F)", style="Hint.TLabel").pack(side="left", padx=6)
        self.mixrow = mr = ttk.Frame(f)
        self.quick_mix = tk.StringVar(value=self.ui.get("mix_preset") if self.ui.get("mix_preset") in mixes.PRESETS else "Custom")
        qm = ttk.Combobox(mr, textvariable=self.quick_mix, values=list(mixes.PRESETS), state="readonly", width=22)
        qm.pack(side="left")
        qm.bind("<<ComboboxSelected>>", lambda e: self._use_mix_preset(self.quick_mix.get()))
        ttk.Button(mr, text="⚖ Adjust…", command=self._edit_cat_mix).pack(side="left", padx=(6, 0))
        self.mix_lbl = ttk.Label(mr, text="", style="Hint.TLabel", wraplength=250)
        self.mix_lbl.pack(side="left", padx=8)
        self.style_row = sh = ttk.Frame(f)
        sh.pack(fill="x", pady=(6, 0))
        self.styles_lbl = ttk.Label(sh, text="")
        self.styles_lbl.pack(side="left")
        self.styles_btn = ttk.Button(sh, text="Pick styles ▾", command=self._toggle_styles)
        self.styles_btn.pack(side="right")
        self.styles_wrap = ttk.Frame(f)
        sb = ttk.Frame(self.styles_wrap)
        sb.pack(fill="x", pady=(2, 2))
        ttk.Button(sb, text="All", width=4, command=lambda: self._all_styles(True)).pack(side="left")
        ttk.Button(sb, text="None", width=5, command=lambda: self._all_styles(False)).pack(side="left", padx=4)
        ttk.Label(sb, text="Ticked styles take turns.", style="Hint.TLabel").pack(side="left", padx=6)
        self.styles_box = ttk.Frame(self.styles_wrap)
        self.styles_box.pack(fill="x")
        self._styles_open = False
        self._what_anchor = ttk.Frame(f)
        self._what_anchor.pack(fill="x")

        # 2 how many
        self._section(f, "②  How many")
        hr = ttk.Frame(f)
        hr.pack(fill="x")
        ttk.Spinbox(hr, from_=1, to=1000, textvariable=self.count, width=6, command=self._batch_summary).pack(side="left")
        for n in (10, 25, 50, 100):
            ttk.Button(hr, text=str(n), width=4, command=lambda n=n: (self.count.set(n), self._batch_summary())).pack(side="left", padx=(6, 0))

        # 3 size
        self._section(f, "③  Size")
        self.b_size = tk.StringVar()
        self.b_size_cb = ttk.Combobox(f, textvariable=self.b_size, state="readonly")
        self.b_size_cb.pack(fill="x")
        self.b_size_cb.bind("<<ComboboxSelected>>", lambda e: self._pick_batch_size())
        ttk.Label(f, text="Exact width and height: Customize page.", style="Hint.TLabel").pack(anchor="w", pady=(2, 0))

        # 4 look
        self._section(f, "④  Look")
        g = ttk.Frame(f)
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)
        ttk.Label(g, text="Colors").grid(row=0, column=0, sticky="w", pady=2)
        mcb = ttk.Combobox(g, textvariable=self.mood, values=palettes.MOODS, state="readonly")
        mcb.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        mcb.bind("<<ComboboxSelected>>", lambda e: self._batch_summary())
        ttk.Label(g, text="Holiday").grid(row=1, column=0, sticky="w", pady=2)
        scb = ttk.Combobox(g, textvariable=self.season, values=[NO_SEASON] + list(SEASON_LABELS), state="readonly")
        scb.grid(row=1, column=1, sticky="ew", padx=(8, 0))
        scb.bind("<<ComboboxSelected>>", lambda e: self._on_season())
        ttk.Label(g, text="Font").grid(row=2, column=0, sticky="w", pady=2)
        from vsg import fonts as _fonts
        inv = {v: k for k, v in _fonts.OPTIONS.items()}
        self.b_font = tk.StringVar(value=inv.get(self.pv["font"].get(), next(iter(_fonts.OPTIONS))))
        fcb = ttk.Combobox(g, textvariable=self.b_font, values=list(_fonts.OPTIONS), state="readonly")
        fcb.grid(row=2, column=1, sticky="ew", padx=(8, 0))
        fcb.bind("<<ComboboxSelected>>", lambda e: (self.pv["font"].set(_fonts.OPTIONS[self.b_font.get()]), self._batch_summary()))
        ttk.Label(f, text="Mix a holiday into any category. Borders & design elements, cards and festive backgrounds draw the "
                          "holiday's motifs (Borders + Christmas = Christmas borders, wreaths and string lights). Other categories "
                          "take the holiday's colors.", style="Hint.TLabel", wraplength=420).pack(anchor="w", pady=(2, 0))
        ttk.Button(f, text="🗓 Holiday packs…", command=self._holiday_pack).pack(anchor="w", pady=(6, 0))
        ttk.Checkbutton(f, text="🎲 Mix it up (vary detail and layout)", variable=self.mix_it_up,
                        command=lambda: (self.ui.__setitem__("mix_it_up", self.mix_it_up.get()), self._batch_summary())).pack(anchor="w", pady=(4, 0))

        # 5 save for
        self._section(f, "⑤  Saved for")
        self.save_lbl = ttk.Label(f, text="", wraplength=380, justify="left")
        self.save_lbl.pack(anchor="w")
        sr = ttk.Frame(f)
        sr.pack(fill="x", pady=(4, 0))
        ttk.Button(sr, text="Change sites and files…", command=lambda: self._go("Sites & output")).pack(side="left")
        ttk.Button(sr, text="Output folder", command=self._open_out).pack(side="left", padx=6)

        # more
        self.more_btn = ttk.Button(f, text="More options ▸", command=self._toggle_more)
        self.more_btn.pack(anchor="w", pady=(14, 0))
        self.more_box = mb = ttk.Frame(f)
        pr = ttk.Frame(mb)
        pr.pack(fill="x", pady=(6, 0))
        ttk.Label(pr, text="Saved setups").pack(side="left")
        self.preset = tk.StringVar()
        self.preset_cb = ttk.Combobox(pr, textvariable=self.preset, values=sorted(jobs.load_presets()), state="readonly", width=12)
        self.preset_cb.pack(side="left", padx=4)
        self.preset_cb.bind("<<ComboboxSelected>>", lambda e: self._load_preset())
        ttk.Button(pr, text="Save", width=5, command=self._save_preset).pack(side="left")
        ttk.Button(pr, text="Delete", width=6, command=self._delete_preset).pack(side="left", padx=2)
        ttk.Label(mb, text="A setup remembers every choice on this page, so a favourite batch is one click next time.",
                  style="Hint.TLabel", wraplength=360).pack(anchor="w")
        sr2 = ttk.Frame(mb)
        sr2.pack(fill="x", pady=(8, 0))
        ttk.Label(sr2, text="Seed").pack(side="left")
        ttk.Entry(sr2, textvariable=self.seed, width=12).pack(side="left", padx=6)
        ttk.Label(sr2, text="blank = new designs every time", style="Hint.TLabel").pack(side="left")
        lr = ttk.Frame(mb)
        lr.pack(fill="x", pady=(8, 0))
        ttk.Label(lr, text="Holiday ideas for").pack(side="left")
        ttk.Spinbox(lr, from_=0, to=11, textvariable=self.lead_lo, width=3, command=self._cal).pack(side="left", padx=3)
        ttk.Label(lr, text="to").pack(side="left")
        ttk.Spinbox(lr, from_=1, to=12, textvariable=self.lead_hi, width=3, command=self._cal).pack(side="left", padx=3)
        ttk.Label(lr, text="months ahead").pack(side="left")
        self.cal_lbl = ttk.Label(mb, text="", style="Accent.TLabel", wraplength=360, cursor="hand2")
        self.cal_lbl.pack(anchor="w", pady=(4, 0))
        self.cal_lbl.bind("<Button-1>", lambda e: self._use_calendar())
        self._cal()
        # style variety for batches with a mix of categories
        ttk.Label(mb, text="Mixed batches", style="Caps.TLabel").pack(anchor="w", pady=(10, 0))
        self.pick_vars = {}

        def set_pick(k, v):
            batch.PICK[k] = v
            self.ui["pick_" + k] = v
            jobs._save("ui.json", self.ui)
            self._batch_summary()
        for k, text in (("fresh", "✨ Prefer styles I've made least"), ("skip_down", "👎 Leave out styles I rated down")):
            v = tk.BooleanVar(value=bool(batch.PICK.get(k)))
            self.pick_vars[k] = v
            ttk.Checkbutton(mb, text=text, variable=v, command=lambda k=k, v=v: set_pick(k, v.get())).pack(anchor="w")
        cr = ttk.Frame(mb)
        cr.pack(fill="x", pady=(2, 0))
        ttk.Label(cr, text="No style more than").pack(side="left")
        self.pick_cap = tk.IntVar(value=int(batch.PICK.get("max_style") or 0))
        ttk.Spinbox(cr, from_=0, to=50, textvariable=self.pick_cap, width=4,
                    command=lambda: set_pick("max_style", max(0, int(self.pick_cap.get() or 0)))).pack(side="left", padx=4)
        ttk.Label(cr, text="times per batch (0 = no limit)", style="Hint.TLabel").pack(side="left")
        self._more_open = False
        for v in (self.count, self.mood, self.season, self.random_cats, self.rand_size, self.mix_it_up, self.fmt, self.out,
                  *self.site_vars.values()):
            v.trace_add("write", lambda *a: self._batch_summary_soon())
        self._what_mode()

    # ---- Batch page helpers
    def _toggle_styles(self):
        self._styles_open = not self._styles_open
        if self._styles_open:
            self.styles_wrap.pack(fill="x", before=self._what_anchor)
        else:
            self.styles_wrap.pack_forget()
        self.styles_btn.configure(text="Hide styles \u25b4" if self._styles_open else "Pick styles \u25be")

    def _toggle_more(self):
        self._more_open = not self._more_open
        if self._more_open:
            self.more_box.pack(fill="x", after=self.more_btn)
        else:
            self.more_box.pack_forget()
        self.more_btn.configure(text="Fewer options \u25b4" if self._more_open else "More options \u25b8")

    def _what_mode(self):
        mix = self.random_cats.get()
        if mix:
            self.cat_cb.pack_forget()
            self.style_row.pack_forget()
            self.styles_wrap.pack_forget()
            self.mixrow.pack(fill="x", pady=(4, 0), before=self._what_anchor)
            self._show_cat_mix()
        else:
            self.mixrow.pack_forget()
            self.cat_cb.pack(fill="x", pady=(4, 0), before=self._what_anchor)
            self.style_row.pack(fill="x", pady=(6, 0), before=self._what_anchor)
            if self._styles_open:
                self.styles_wrap.pack(fill="x", before=self._what_anchor)
        self._fill_batch_sizes()
        self._batch_summary()

    RAND_SIZE = "\U0001F3B2 Random: landscape, square or portrait"

    def _fill_batch_sizes(self):
        if not hasattr(self, "b_size_cb"):
            return
        if self.random_cats.get():
            names = ["Each category's usual size", self.RAND_SIZE]
            cur = self.RAND_SIZE if self.rand_size.get() else names[0]
        else:
            kind, _ = batch.CATEGORIES[self.cat.get()]
            names = [s[0] for s in batch.SIZES[kind]] + [self.RAND_SIZE]
            cur = self.RAND_SIZE if self.rand_size.get() else (self.size_preset.get() if self.size_preset.get() in names else names[0])
        self.b_size_cb["values"] = names
        self.b_size.set(cur)

    def _pick_batch_size(self):
        v = self.b_size.get()
        self.rand_size.set(v == self.RAND_SIZE)
        if v != self.RAND_SIZE and not self.random_cats.get():
            self.size_preset.set(v)
            self._apply_size_preset()
        self._batch_summary()

    def _batch_summary_soon(self):
        if getattr(self, "_sum_after", None):
            self.after_cancel(self._sum_after)
        self._sum_after = self.after(120, self._batch_summary)

    def _batch_summary(self):
        """One plain sentence about the batch, and where it goes."""
        self._sum_after = None
        if not hasattr(self, "sum_lbl"):
            return
        try:
            n = max(1, int(self.count.get()))
        except (tk.TclError, ValueError):
            n = 0
        if self.random_cats.get():
            m = batch.mix_summary(self._cat_mix() or {})
            nm = self.ui.get("mix_preset") if self.ui.get("mix_preset") in mixes.PRESETS else ""
            what = (f"from the {nm} mix ({m})" if nm else f"from a mix of categories ({m})") if m else \
                f"from a mix of all {len(batch.CATEGORIES)} categories"
            notes = [t for k, t in (("fresh", "styles made least first"), ("skip_down", "no down-rated styles")) if batch.PICK.get(k)]
            if batch.PICK.get("max_style"):
                notes.append(f"at most {batch.PICK['max_style']} per style")
            if notes:
                what += " - " + ", ".join(notes)
        else:
            on = [k for k, v in self.style_vars.items() if v.get()]
            tot = len(self.style_vars)
            what = f"of {self.cat.get()}" + (f", all {tot} styles" if len(on) == tot else f", {len(on)} of {tot} styles")
            if not on:
                what += " (tick at least one style)"
        if self.rand_size.get():
            size = "in random sizes"
        elif self.random_cats.get():
            size = "each in its category's usual size"
        else:
            try:
                size = f"{int(self.W.get())} \u00d7 {int(self.H.get())} px"
            except (tk.TclError, ValueError):
                size = "custom size"
        mood = self.mood.get()
        cols = "random colors" if mood == "random" else f"{mood} colors"
        hol = self.season.get()
        hol_txt = "no holiday" if hol == NO_SEASON else hol.replace("\U0001F3B2 ", "").lower()
        self.styles_lbl.configure(text=f"Styles: {'all' if self.style_vars and all(v.get() for v in self.style_vars.values()) else sum(v.get() for v in self.style_vars.values())} of {len(self.style_vars)}")
        sites = [SITES.SITES[k]["label"] for k, v in self.site_vars.items() if v.get()]
        fm = self.formats()
        extra = []
        if fm.get("png") or (fm.get("png_custom") or "").strip():
            extra.append("PNG")
        if fm.get("jpg"):
            extra.append("JPG")
        extra += [k.upper() for k in ("svg", "pdf", "eps") if fm.get(k)] + (["editable-text SVG"] if fm.get("editable") else [])
        fk = self.pv["font"].get()
        font_txt = "" if fk == "auto" else ", random fonts" if fk == "random" else ", classic lettering" if fk == "classic" else \
            f", {fk.replace('_', ' ').title()} font"
        self.sum_lbl.configure(text=f"Makes {n} design{'s' if n != 1 else ''} {what}, {size}, {cols}, {hol_txt}{font_txt}"
                                    f"{', mixed up' if self.mix_it_up.get() else ''}.")
        site_txt = ", ".join(sites) if sites else "no site ticked (Adobe Stock will be used)"
        self.save_lbl.configure(text=f"Packaged for {site_txt}" + (f", plus {', '.join(extra)} files" if extra else "")
                                     + f".\nFolder: {self.out.get().strip() or default_out()}")

    def _sync_font(self):
        from vsg import fonts as _fonts
        inv = {v: k for k, v in _fonts.OPTIONS.items()}
        lab = inv.get(self.pv["font"].get(), next(iter(_fonts.OPTIONS)))
        for v in ("b_font", "c_font"):
            if hasattr(self, v):
                getattr(self, v).set(lab)

    def _open_out(self):
        path = self.out.get().strip() or default_out()
        os.makedirs(path, exist_ok=True)
        self._open_path(path)

    def _open_path(self, path):
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception:
            pass

    # ---------------------------------------------------------------- Customize tab
    def _country_pick(self, var):
        """Pick flag countries from a searchable list (several at once with Ctrl or Shift)."""
        from vsg import flags as _flags
        win = tk.Toplevel(self)
        win.title("Flag countries")
        win.transient(self)
        rows = sorted(((_flags.info(c)[0].split(" (")[0], c) for c in _flags.codes()))
        for g, G in _flags.GROUPS.items():
            rows += sorted(((f"{_flags.info(c)[0].split(' (')[0]} ({G['country']}, {_flags.sub_word(c).lower()})", c) for c in _flags.state_codes(g)))
        have = set(_flags.chosen()) if var.get().strip() else set()
        q = tk.StringVar()
        ttk.Entry(win, textvariable=q, width=34).pack(fill="x", padx=10, pady=(10, 4))
        lb = tk.Listbox(win, selectmode="extended", height=16, width=52, exportselection=False)
        lb.pack(fill="both", expand=True, padx=10)
        shown = []

        def fill(*_a):
            keep = {shown[i][1] for i in lb.curselection()} | have
            lb.delete(0, "end")
            shown.clear()
            t = q.get().strip().lower()
            for name, code in rows:
                if not t or t in name.lower() or t == code.lower():
                    shown.append((name, code))
                    lb.insert("end", f"{name}  ({code})")
                    if code in keep:
                        lb.selection_set("end")

        def remember(*_a):
            vis = {c for _n, c in shown}
            have.difference_update(vis)
            have.update(shown[i][1] for i in lb.curselection())
        lb.bind("<<ListboxSelect>>", remember)
        q.trace_add("write", fill)
        fill()
        br = ttk.Frame(win)
        br.pack(fill="x", padx=10, pady=10)

        def use():
            remember()
            var.set(", ".join(sorted(have)))
            win.destroy()
        ttk.Label(br, text="Ctrl-click to pick several", style="Hint.TLabel").pack(side="left")
        ttk.Button(br, text="Use these", style="Accent.TButton", command=use).pack(side="right")
        ttk.Button(br, text="Any country", command=lambda: (var.set(""), win.destroy())).pack(side="right", padx=6)

    def _place_search(self, var, on_pick=None):
        """Search the built-in gazetteer and put the chosen place into var."""
        from vsg import maploc
        win = tk.Toplevel(self)
        win.title("Find a place")
        win.transient(self)
        win.geometry("460x420")
        q = tk.StringVar(value=var.get().split(" (")[0])
        e = ttk.Entry(win, textvariable=q)
        e.pack(fill="x", padx=10, pady=(10, 4))
        ttk.Label(win, text="Cities, countries, states, seas, straits, lakes, islands, deserts, mountain ranges...",
                  style="Hint.TLabel").pack(anchor="w", padx=10)
        lb = tk.Listbox(win, activestyle="dotbox", font=("Segoe UI", 10))
        lb.pack(fill="both", expand=True, padx=10, pady=6)
        found = []

        def refresh(*_):
            lb.delete(0, "end")
            found[:] = maploc.search(q.get(), 40) if len(q.get().strip()) >= 2 else []
            for p in found:
                lb.insert("end", maploc.geo10.label(p))

        def pick(*_):
            sel = lb.curselection()
            if not sel and found:
                sel = (0,)
            if sel:
                var.set(maploc.geo10.label(found[sel[0]]))
                win.destroy()
                if on_pick:
                    on_pick()
        q.trace_add("write", refresh)
        lb.bind("<Double-Button-1>", pick)
        e.bind("<Return>", pick)
        e.bind("<Down>", lambda ev: (lb.focus_set(), lb.selection_set(0)))
        lb.bind("<Return>", pick)
        br = ttk.Frame(win)
        br.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(br, text="Use this place", style="Accent.TButton", command=pick).pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right", padx=6)
        refresh()
        e.focus_set()

    def _build_customize(self, nb):
        sf = ScrollFrame(nb)
        nb.add(sf, text="Customize")
        outer = ttk.Frame(sf.body)
        outer.pack(fill="both", expand=True)
        f = ttk.Frame(outer, padding=8, width=640)         # sliders stay a comfortable length on wide windows
        f.pack(anchor="nw", fill="y", expand=True)
        f.pack_propagate(True)
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Button(top, text="🎲 Surprise me", command=self._surprise, style="Accent.TButton").pack(side="left")
        ttk.Button(top, text="Reset", command=self._reset_params).pack(side="left", padx=6)
        ttk.Label(f, text="Surprise me picks random settings for fresh variety.", style="Hint.TLabel").pack(anchor="w", pady=(2, 0))
        self._section(f, "Artboard size")
        self.size_cb = ttk.Combobox(f, textvariable=self.size_preset, state="readonly")
        self.size_cb.pack(fill="x")
        self.size_cb.bind("<<ComboboxSelected>>", lambda e: self._apply_size_preset())
        r = ttk.Frame(f)
        r.pack(fill="x", pady=4)
        ttk.Label(r, text="W").pack(side="left")
        ttk.Spinbox(r, from_=1000, to=12000, increment=100, textvariable=self.W, width=7).pack(side="left", padx=4)
        ttk.Label(r, text="H").pack(side="left")
        ttk.Spinbox(r, from_=1000, to=12000, increment=100, textvariable=self.H, width=7).pack(side="left", padx=4)
        ttk.Label(r, text="px").pack(side="left")
        self.size_lbl = ttk.Label(f, text="", wraplength=340)
        self.size_lbl.pack(anchor="w")

        self._section(f, "Shapes")
        Slider(f, "Scale (shape size)", self.pv["scale"], 0.4, 2.5, tip="Bigger shapes, motifs and grid cells.").pack(fill="x", pady=3)
        Slider(f, "Density (how many)", self.pv["density"], 0.4, 2.5, tip="More or fewer shapes, dots, lines.").pack(fill="x", pady=3)
        Slider(f, "Line weight", self.pv["stroke"], 0.3, 3.0).pack(fill="x", pady=3)
        Slider(f, "Randomness", self.pv["variation"], 0.0, 2.0, tip="Jitter, wobble and wave height.").pack(fill="x", pady=3)
        Slider(f, "Margins", self.pv["margin"], 0.3, 3.0, tip="Space around icon sheets, frames and infographics.").pack(fill="x", pady=3)

        self._section(f, "Layout")
        g = ttk.Frame(f)
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)
        ttk.Label(g, text="Items per sheet").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Spinbox(g, from_=0, to=49, textvariable=self.pv["items"], width=6).grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Pattern repeats").grid(row=1, column=0, sticky="w", pady=2)
        ttk.Spinbox(g, from_=0, to=8, textvariable=self.pv["repeats"], width=6).grid(row=1, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Motif rotation").grid(row=2, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["rotation"], values=["auto", "upright", "slight", "random"], state="readonly",
                     width=10).grid(row=2, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Doodle layout").grid(row=9, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["layout"], values=["auto", "scatter", "grid", "rows", "border", "corners", "diagonal", "wreath"],
                     state="readonly", width=10).grid(row=9, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Pattern layout").grid(row=10, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["pattern_layout"], values=["auto", "tossed", "grid", "brick", "halfdrop", "rows", "tilted", "ditsy"],
                     state="readonly", width=10).grid(row=10, column=1, sticky="w", padx=8)
        ttk.Label(g, text="People faces").grid(row=13, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["people_faces"], values=["auto", "on", "off"], state="readonly",
                     width=10).grid(row=13, column=1, sticky="w", padx=8)
        ttk.Label(g, text="auto = faceless people, but avatars and portraits get faces; on = simple faces on everyone",
                  style="Hint.TLabel").grid(row=14, column=0, columnspan=2, sticky="w")
        ttk.Label(g, text="Pop figures look").grid(row=11, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["pop_look"], values=["classic", "light", "full"], state="readonly",
                     width=10).grid(row=11, column=1, sticky="w", padx=8)
        ttk.Label(g, text="light = faces, hats and confetti marks; full = also soft colours, shirts and an offset print",
                  style="Hint.TLabel").grid(row=12, column=0, columnspan=2, sticky="w")
        ttk.Label(g, text="Icon theme").grid(row=3, column=0, sticky="w", pady=2)
        self.theme_ui = tk.StringVar(value="(random)")
        tcb = ttk.Combobox(g, textvariable=self.theme_ui, values=["(random)"] + sorted(icons.THEMES), state="readonly", width=16)
        tcb.grid(row=3, column=1, sticky="w", padx=8)
        tcb.bind("<<ComboboxSelected>>", lambda e: self.pv["theme"].set("" if self.theme_ui.get() == "(random)" else self.theme_ui.get()))
        self.pv["theme"].trace_add("write", lambda *a: self.theme_ui.set(self.pv["theme"].get() or "(random)"))
        ttk.Label(f, text="0 = automatic. Items: icons, badges, dividers or infographic steps. Doodle layout: how food, school, eco, music and other doodle styles arrange their items. Pattern layout: how seamless patterns place their motifs (tossed = random, the rest are evenly spaced; auto mixes them).", style="Hint.TLabel", wraplength=340).pack(anchor="w")

        self._section(f, "Maps and calendars")
        g = ttk.Frame(f)
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)
        ttk.Label(g, text="Map place").grid(row=0, column=0, sticky="w", pady=2)
        pe = ttk.Frame(g)
        pe.grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Entry(pe, textvariable=self.pv["place"], width=22).pack(side="left", fill="x", expand=True)
        ttk.Button(pe, text="🔍", width=3, command=lambda: self._place_search(self.pv["place"])).pack(side="left", padx=(4, 0))
        ttk.Button(pe, text="✕", width=3, command=lambda: self.pv["place"].set("")).pack(side="left", padx=(2, 0))
        ttk.Label(g, text="Calendar year").grid(row=1, column=0, sticky="w", pady=2)
        ttk.Spinbox(g, from_=0, to=2100, textvariable=self.pv["cal_year"], width=6).grid(row=1, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Week starts").grid(row=2, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["week_start"], values=["auto", "sunday", "monday"], state="readonly",
                     width=10).grid(row=2, column=1, sticky="w", padx=8)
        ttk.Label(f, text="Map place: search any city, country, state, sea, strait, island or region (e.g. Strait of Hormuz) "
                          "for the Local map styles under World maps; empty = a well-known place at random. "
                          "Calendar year 0 = next year.", style="Hint.TLabel", wraplength=340).pack(anchor="w")

        self._section(f, "Subjects and colours")
        g = ttk.Frame(f)
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)
        ttk.Label(g, text="Flag countries").grid(row=0, column=0, sticky="w", pady=2)
        ce = ttk.Frame(g)
        ce.grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Entry(ce, textvariable=self.pv["countries"], width=22).pack(side="left", fill="x", expand=True)
        ttk.Button(ce, text="🔍", width=3, command=lambda: self._country_pick(self.pv["countries"])).pack(side="left", padx=(4, 0))
        ttk.Button(ce, text="✕", width=3, command=lambda: self.pv["countries"].set("")).pack(side="left", padx=(2, 0))
        ttk.Label(g, text="Spectrum colours").grid(row=1, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["spectrum"], values=["auto", "spectrum", "ice", "fire", "holo", "candy", "rainbow", "mono"],
                     state="readonly", width=10).grid(row=1, column=1, sticky="w", padx=8)
        ttk.Label(f, text="Flag countries: every flag style uses only these (e.g. US, or US, Canada, Mexico); empty = any country. "
                          "Spectrum colours: the colour set for the op art, glitch, pipe and dither styles under Retro 3D & dither; auto = mixed.",
                  style="Hint.TLabel", wraplength=340).pack(anchor="w")

        self._section(f, "Mix and copy space (backgrounds)")
        g = ttk.Frame(f)
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)
        self.mix_labels = {"(none)": ""}
        for k, lab in backgrounds.STYLES.items():
            if k != "festive":
                self.mix_labels[f"{lab}"] = f"bg:{k}"
        for k, lab in tech.STYLES.items():
            self.mix_labels[f"{lab} (tech)"] = f"tech:{k}"
        for k, lab in finance.STYLES.items():
            self.mix_labels[f"{lab} (finance)"] = f"fin:{k}"
        for k, lab in cyber.STYLES.items():
            self.mix_labels[f"{lab} (cyber)"] = f"cyber:{k}"
        for k, lab in ai.STYLES.items():
            self.mix_labels[f"{lab} (AI)"] = f"ai:{k}"
        self.mix_ui = tk.StringVar(value="(none)")
        ttk.Label(g, text="Mix with").grid(row=0, column=0, sticky="w", pady=2)
        mcb = ttk.Combobox(g, textvariable=self.mix_ui, values=list(self.mix_labels), state="readonly")
        mcb.grid(row=0, column=1, sticky="ew", padx=8)
        mcb.bind("<<ComboboxSelected>>", lambda e: self.pv["mix_style"].set(self.mix_labels.get(self.mix_ui.get(), "")))
        self.pv["mix_style"].trace_add("write", lambda *a: self.mix_ui.set(next((k for k, v in self.mix_labels.items() if v == self.pv["mix_style"].get()), "(none)")))
        mr = ttk.Frame(g)
        mr.grid(row=1, column=1, sticky="w", padx=8)
        ttk.Radiobutton(mr, text="On top", variable=self.pv["mix_mode"], value="over").pack(side="left")
        ttk.Radiobutton(mr, text="Underneath", variable=self.pv["mix_mode"], value="under").pack(side="left", padx=8)
        ttk.Label(g, text="Copy space").grid(row=2, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["copy_space"], values=["none", "center", "left", "right", "top", "bottom"],
                     state="readonly", width=10).grid(row=2, column=1, sticky="w", padx=8)
        ttk.Label(f, text="Mixing layers a second style in the same colors. Copy space keeps an area clear for text "
                          "(buyers search for it).", style="Hint.TLabel", wraplength=340).pack(anchor="w")

        self._section(f, "Text and fonts")
        from vsg import fonts as _fonts
        inv = {v: k for k, v in _fonts.OPTIONS.items()}
        self.c_font = tk.StringVar(value=inv.get(self.pv["font"].get(), next(iter(_fonts.OPTIONS))))
        ccb = ttk.Combobox(f, textvariable=self.c_font, values=list(_fonts.OPTIONS), state="readonly")
        ccb.pack(fill="x")
        ccb.bind("<<ComboboxSelected>>", lambda e: (self.pv["font"].set(_fonts.OPTIONS[self.c_font.get()]), self._sync_font()))
        self.pv["font"].trace_add("write", lambda *a: self._sync_font())
        ttk.Label(f, text="Used by every design with words: cards, sale banners, calendars, labels, posters, certificates and more. "
                          "Auto picks fonts that suit each design. In Preview, 🔤 Font swaps the font on the design you are looking at.",
                  style="Hint.TLabel", wraplength=340).pack(anchor="w")

        self._section(f, "Colors")
        cr = ttk.Frame(f)
        cr.pack(fill="x", pady=(0, 4))
        ttk.Label(cr, text="Color seed").pack(side="left")
        ttk.Entry(cr, textvariable=self.pv["color_seed"], width=10).pack(side="left", padx=6)
        ttk.Button(cr, text="🎲", width=3, command=lambda: self.pv["color_seed"].set(random.randrange(1, 10 ** 7))).pack(side="left")
        ttk.Button(cr, text="Follow design", command=lambda: self.pv["color_seed"].set(0)).pack(side="left", padx=4)
        g = ttk.Frame(f)
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)
        ttk.Label(g, text="Background").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.pv["background"], values=["palette", "light", "white", "dark", "custom"],
                     state="readonly", width=10).grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Custom background").grid(row=1, column=0, sticky="w", pady=2)
        bgr = ttk.Frame(g)
        bgr.grid(row=1, column=1, sticky="w", padx=8)
        self.bg_swatch = tk.Label(bgr, width=3, bg=self.pv["bg_color"].get(), relief="flat")
        self.bg_swatch.pack(side="left")
        ttk.Entry(bgr, textvariable=self.pv["bg_color"], width=9).pack(side="left", padx=4)
        ttk.Button(bgr, text="Pick", width=5, command=self._pick_bg).pack(side="left")
        ttk.Label(g, text="Max colors").grid(row=2, column=0, sticky="w", pady=2)
        ttk.Spinbox(g, from_=0, to=6, textvariable=self.pv["max_colors"], width=6).grid(row=2, column=1, sticky="w", padx=8)
        ttk.Label(f, text="Custom palette (first color = background)").pack(anchor="w", pady=(8, 2))
        pr = ttk.Frame(f)
        pr.pack(fill="x")
        ttk.Entry(pr, textvariable=self.pv["custom_palette"]).pack(side="left", fill="x", expand=True)
        ttk.Button(pr, text="+", width=3, command=self._add_palette_color).pack(side="left", padx=2)
        ttk.Button(pr, text="✕", width=3, command=lambda: self.pv["custom_palette"].set("")).pack(side="left")
        self.pal_strip = tk.Canvas(f, height=18, highlightthickness=0, bg=self.canvas_bg)
        self.pal_strip.pack(fill="x", pady=4)
        self.pv["custom_palette"].trace_add("write", lambda *a: self._draw_palette_strip())
        self.pv["bg_color"].trace_add("write", lambda *a: self._update_swatch())

        self._section(f, "Clean-up")
        ttk.Checkbutton(f, text="Adobe icon style: transparent, outlined, merged", variable=self.pv["icon_ready"]).pack(anchor="w")
        ttk.Label(f, text="Icon sets only. Adobe asks for icons as merged shapes with outlined strokes on transparency.",
                  style="Hint.TLabel", wraplength=340).pack(anchor="w")
        ttk.Checkbutton(f, text="Outline all strokes (any design)", variable=self.pv["outline"]).pack(anchor="w")
        ttk.Checkbutton(f, text="Trim shapes to the artboard", variable=self.pv["trim"]).pack(anchor="w")
        ttk.Label(f, text="Vecteezy packages are always trimmed; tick to trim everything.", style="Hint.TLabel").pack(anchor="w")
        ttk.Button(f, text="Reset customization", command=self._reset_params).pack(anchor="w", pady=(12, 4))

    # ---------------------------------------------------------------- Sites & output tab
    def _build_output(self, nb):
        sf = ScrollFrame(nb)
        nb.add(sf, text="Sites & output")
        f = ttk.Frame(sf.body, padding=8)
        f.pack(anchor="nw", fill="y", expand=True)          # a readable column, not stretched across a wide window
        self._section(f, "Quick setups")
        qr = ttk.Frame(f)
        qr.pack(fill="x")
        for lab, w in (("Adobe Stock only", "adobe"), (f"All {len(SITES.SITE_ORDER)} stock sites", "all"), ("Stock + Etsy files", "etsy"), ("Just image files", "files")):
            ttk.Button(qr, text=lab, command=lambda w=w: self._quick_setup(w)).pack(side="left", padx=(0, 6))
        ttk.Label(f, text="One click sets the sites and files below. 'Just image files' adds PNG, JPG, SVG and PDF in the "
                          "batch's 'files' folder (an Adobe Stock package is still made, so every design gets checked).",
                  style="Hint.TLabel", wraplength=560).pack(anchor="w", pady=(2, 0))
        self._section(f, "Sell on")
        info = {"adobe": "EPS or SVG, 15-65 MP", "shutterstock": "EPS, 4-25 MP", "vecteezy": "EPS 10, 4-25 MP, trimmed",
                "freepik": "EPS + JPG preview", "depositphotos": "ZIP of EPS + JPG", "123rf": "EPS + JPG pair",
                "dreamstime": "JPG + EPS in additional/",
                "istock": "EPS + big JPG, dragged into ESP", "alamy": "EPS + JPG with caption and tags", "pond5": "ZIP of EPS + JPG, no dashes"}
        for s in SITES.SITE_ORDER:
            r = ttk.Frame(f)
            r.pack(fill="x", pady=1)
            ttk.Checkbutton(r, text=SITES.SITES[s]["label"], variable=self.site_vars[s], width=16).pack(side="left")
            ttk.Label(r, text=info.get(s, ""), style="Hint.TLabel").pack(side="left", padx=(8, 0))
        ttk.Label(f, text="Every design is saved once as EPS and once as JPG (and a ZIP of both where a site wants that). All your sites share those files; the spreadsheets are in the CSV folder.",
                  style="Hint.TLabel", wraplength=340).pack(anchor="w", pady=(4, 0))
        self._section(f, "Also save (for your own use or other shops)")
        r = ttk.Frame(f)
        r.pack(anchor="w")
        ttk.Label(r, text="PNG").pack(side="left")
        for k, lab in ((1000, "1000"), (2000, "2000"), (4000, "4000 px"), ("full", "full")):
            ttk.Checkbutton(r, text=lab, variable=self.f_png[k], command=self._formats_changed).pack(side="left", padx=(6, 0))
        r = ttk.Frame(f)
        r.pack(anchor="w", pady=(2, 0))
        ttk.Label(r, text="JPG").pack(side="left")
        for k, lab in ((2000, "2000 px"), ("full", "full")):
            ttk.Checkbutton(r, text=lab, variable=self.f_jpg[k], command=self._formats_changed).pack(side="left", padx=(6, 0))
        r = ttk.Frame(f)
        r.pack(anchor="w", pady=(2, 0))
        for var, lab in ((self.f_svg, "SVG"), (self.f_pdf, "PDF"), (self.f_eps, "EPS")):
            ttk.Checkbutton(r, text=lab, variable=var, command=self._formats_changed).pack(side="left", padx=(0, 10))
        r = ttk.Frame(f)
        r.pack(anchor="w", pady=(4, 0))
        ttk.Label(r, text="Other PNG sizes").pack(side="left")
        ttk.Entry(r, textvariable=self.f_pngc, width=16).pack(side="left", padx=6)
        ttk.Label(r, text="px, e.g. 1500, 3000", style="Hint.TLabel").pack(side="left")
        r = ttk.Frame(f)
        r.pack(anchor="w", pady=(6, 0))
        ttk.Label(r, text="Inside the vector files").pack(side="left")
        cb = ttk.Combobox(r, textvariable=self.f_vector, values=list(NEAT.values()), state="readonly", width=34)
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda _e: self._formats_changed())
        ttk.Label(f, text="Tidy: fewer points, real curves, no hidden pieces, and the shapes in named groups (also in the files for the stock sites). The picture stays the same.",
                  style="Hint.TLabel", wraplength=560, justify="left").pack(anchor="w")
        ttk.Checkbutton(f, text="✏ Editable text copies (SVG with real text, for templates buyers type their own names into)",
                        variable=self.f_edit, command=self._formats_changed).pack(anchor="w", pady=(4, 0))
        ttk.Label(f, text="Full = the artwork's own size (up to 6000 px). Saved in the batch's 'files' folder, one folder per format. "
                          "Icons and stickers become transparent PNGs.",
                  style="Hint.TLabel", wraplength=560).pack(anchor="w")

        self._section(f, "File names and folders")
        g = ttk.Frame(f)
        g.pack(fill="x")
        ttk.Label(g, text="File names").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.f_naming, values=list(NAMING.values()), state="readonly", width=40).grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Your prefix").grid(row=1, column=0, sticky="w", pady=2)
        ttk.Entry(g, textvariable=self.f_prefix, width=18).grid(row=1, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Folders").grid(row=2, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.f_folders, values=list(FOLDERS.values()), state="readonly", width=40).grid(row=2, column=1, sticky="w", padx=8)
        self.name_eg = ttk.Label(f, text="", style="Hint.TLabel", wraplength=560)
        self.name_eg.pack(anchor="w", pady=(2, 0))
        ttk.Checkbutton(f, text="🎁 Customer pack: one ZIP to sell or hand over (SVG, EPS, PDF and PNG with readable names, an overview picture and a read-me)",
                        variable=self.f_pack).pack(anchor="w", pady=(4, 0))
        ttk.Checkbutton(f, text="Also zip the files (one ZIP for all sites that take the same files, easy to upload or back up)", variable=self.f_zip).pack(anchor="w", pady=(4, 0))
        ttk.Checkbutton(f, text="Open the folder when a batch is done", variable=self.open_done,
                        command=lambda: (self.ui.__setitem__("open_done", self.open_done.get()), jobs._save("ui.json", self.ui))).pack(anchor="w")

        self._section(f, "Titles, keywords and quality")
        g = ttk.Frame(f)
        g.pack(fill="x")
        ttk.Label(g, text="Titles").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Combobox(g, textvariable=self.f_titles, values=list(TITLES.values()), state="readonly", width=40).grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(g, text="Keywords per design").grid(row=1, column=0, sticky="w", pady=2)
        ttk.Spinbox(g, from_=10, to=49, textvariable=self.f_kw, width=5).grid(row=1, column=1, sticky="w", padx=8)
        ttk.Label(g, text="JPG quality").grid(row=2, column=0, sticky="w", pady=2)
        ttk.Spinbox(g, from_=60, to=100, increment=2, textvariable=self.f_jpgq, width=5).grid(row=2, column=1, sticky="w", padx=8)
        ttk.Label(f, text="Keywords are in order of importance, so a lower number keeps only the strongest. 49 is the most "
                          "Adobe allows. JPG quality applies to your extra JPGs and previews; site JPGs follow each site's rules.",
                  style="Hint.TLabel", wraplength=560).pack(anchor="w", pady=(2, 0))
        for v in (self.f_pngc, self.f_jpgq, self.f_naming, self.f_prefix, self.f_folders, self.f_zip, self.f_pack, self.f_kw, self.f_titles):
            v.trace_add("write", lambda *a: self._formats_changed())
        self._formats_changed()
        self._section(f, "Adobe Stock format")
        r = ttk.Frame(f)
        r.pack(anchor="w")
        ttk.Radiobutton(r, text="EPS", variable=self.fmt, value="eps").pack(side="left")
        ttk.Radiobutton(r, text="SVG", variable=self.fmt, value="svg").pack(side="left", padx=10)
        self._section(f, "Options")
        ttk.Checkbutton(f, text="Embed title + keywords in files", variable=self.embed).pack(anchor="w")
        ttk.Checkbutton(f, text="Spread styles and palettes evenly", variable=self.spread).pack(anchor="w")

        ttk.Checkbutton(f, text="Skip designs that look too similar to others (in this batch and past ones)", variable=self.skip_similar).pack(anchor="w")
        ttk.Checkbutton(f, text="Icon sets and collections: also save every icon / object as its own file", variable=self.split_icons).pack(anchor="w")
        ttk.Label(f, text="Single icons are sold separately (more files from each sheet).", style="Hint.TLabel").pack(anchor="w")
        ttk.Checkbutton(f, text="Patterns: save a single repeat tile in 'extras'", variable=self.swatches).pack(anchor="w")
        ttk.Label(f, text="For Etsy / Creative Market or your swatch library - not for the stock sites.", style="Hint.TLabel").pack(anchor="w")
        self._section(f, "Avoiding \u201ctoo similar\u201d rejections")
        r = ttk.Frame(f)
        r.pack(anchor="w", pady=(0, 2))
        ttk.Label(r, text="Each design is").pack(side="left")
        ttk.Combobox(r, textvariable=self.set_n, state="readonly", width=26,
                     values=["One design", BG_SETS, "Set of 4", "Set of 6", "Set of 9"]).pack(side="left", padx=6)
        ttk.Label(f, text="A set puts 4, 6 or 9 variations of one style on one sheet (\u201cSet of 4 ... patterns\u201d): "
                          "one submission instead of several look-alikes, each tile in its own colours. Icon and element "
                          "sheets stay single. \u201cBackgrounds as sets\u201d does this only for the plain background "
                          "categories (abstract, modern abstract, textures, seamless patterns); everything else stays single.",
                  style="Hint.TLabel", wraplength=560).pack(anchor="w")
        r = ttk.Frame(f)
        r.pack(anchor="w", pady=(6, 2))
        ttk.Label(r, text="Hold back a style after").pack(side="left")
        ttk.Spinbox(r, from_=0, to=50, textvariable=self.style_limit, width=4).pack(side="left", padx=6)
        ttk.Label(r, text=f"exports in {batch.STYLE_DAYS} days  (0 = off)").pack(side="left")
        ttk.Label(f, text="Adobe turns down many designs of one idea from one contributor, even when each is different. "
                          "Styles you've sent least come first; ones you've sent a lot lately wait their turn.",
                  style="Hint.TLabel", wraplength=560).pack(anchor="w")
        self._section(f, "Output folder")
        r = ttk.Frame(f)
        r.pack(fill="x")
        ttk.Entry(r, textvariable=self.out).pack(side="left", fill="x", expand=True)
        ttk.Button(r, text="Browse", command=self._browse).pack(side="left", padx=4)
        self._section(f, "Daily uploads")
        ttk.Button(f, text="Pick today's upload from a batch...", command=self._pick_today).pack(anchor="w")
        ttk.Label(f, text="Copies a varied set (different styles, palettes and looks) into upload_today_<date>, once for all your sites.",
                  style="Hint.TLabel", wraplength=340).pack(anchor="w")

    # ---------------------------------------------------------------- right tabs
    def _build_preview(self, nb):
        f = ttk.Frame(nb)
        self.tab_preview = f
        nb.add(f, text="Preview")
        bar = ttk.Frame(f)
        bar.pack(fill="x", pady=(6, 4))
        ttk.Button(bar, text="🎲 Re-roll", command=self._preview).pack(side="left", padx=(0, 4))
        ttk.Button(bar, text="🎨 Colors", command=lambda: self._reroll("colors")).pack(side="left", padx=4)
        ttk.Button(bar, text="🧩 Layout", command=lambda: self._reroll("layout")).pack(side="left", padx=4)
        self.font_btn = ttk.Button(bar, text="🔤 Font ▾", command=self._font_menu)
        self.font_btn.pack(side="left", padx=4)
        # the main action stays in view on the right however narrow the panel; the rarer ones sit in a menu
        ttk.Button(bar, text="⬇ Export this", command=self._export_current, style="Accent.TButton").pack(side="right", padx=(4, 0))
        ttk.Button(bar, text="🖼 Wallpaper", command=self._wallpaper_dialog).pack(side="right", padx=4)
        pm_ = ttk.Menubutton(bar, text="⋯", width=3)
        pmm = tk.Menu(pm_, tearoff=0)
        pmm.add_command(label="▦ Variations (Ctrl+B)", command=self._variations)
        pmm.add_command(label="✎ Edit title and keywords…", command=self._edit_current_meta)
        pmm.add_command(label="🖼 Wallpaper: set on desktop or send to phone…", command=self._wallpaper_dialog)
        pmm.add_separator()
        pmm.add_command(label="🔒 Lock seed (keep this layout)", command=self._lock_seed)
        pmm.add_command(label="🔓 Unlock seed", command=lambda: self.seed.set(""))
        pm_["menu"] = pmm
        pm_.pack(side="right", padx=4)
        self.canvas = tk.Canvas(f, bg=self.canvas_bg, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self._redraw_preview_soon())
        self.canvas.bind("<Button-1>", self._canvas_click)
        rh = ttk.Frame(f)
        rh.pack(fill="x", pady=(4, 0))
        ttk.Label(rh, text="RECENT", style="Caps.TLabel").pack(side="left")
        ttk.Label(rh, text="F5 re-roll · Ctrl+B variations · Ctrl+G generate · Ctrl+K add to queue", style="Hint.TLabel").pack(side="right")
        self.hist_cv = tk.Canvas(f, height=78, bg=self.canvas_bg, highlightthickness=0)
        self.hist_cv.pack(fill="x")
        self.hist_cv.bind("<Button-1>", self._hist_click)
        self.meta_txt = tk.Text(f, height=5, wrap="word", font=("Segoe UI", 9), relief="flat")
        self.meta_txt.pack(fill="x", pady=(6, 0))
        self.var_cells = []
        self.mode = "single"

    def _build_review(self, nb):
        f = ttk.Frame(nb)
        self.tab_review = f
        nb.add(f, text="Review")
        bar = ttk.Frame(f)
        bar.pack(fill="x", pady=4)
        self.kept_lbl = ttk.Label(bar, text="Make candidates to review them here. Click to keep/reject, double-click to inspect.")
        self.kept_lbl.pack(side="left", padx=4)
        self.export_btn = ttk.Button(bar, text="Export kept", command=self._export_kept, state="disabled", style="Accent.TButton")
        self.export_btn.pack(side="right", padx=2)
        ttk.Button(bar, text="Unselect all", command=lambda: self._set_all(False)).pack(side="right", padx=2)
        ttk.Button(bar, text="Keep all", command=lambda: self._set_all(True)).pack(side="right", padx=2)
        ttk.Checkbutton(bar, text="Click the ones I want", variable=self.pick_mode, onvalue="keep", offvalue="reject").pack(side="right", padx=8)
        holder = ttk.Frame(f)
        holder.pack(fill="both", expand=True)
        self.grid_cv = tk.Canvas(holder, bg=self.canvas_bg, highlightthickness=0)
        sb = ttk.Scrollbar(holder, orient="vertical", command=self.grid_cv.yview)
        self.grid_cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.grid_cv.pack(side="left", fill="both", expand=True)
        self.grid_cv.bind("<Configure>", lambda e: self._draw_grid_soon())
        self.grid_cv.bind("<Button-1>", self._grid_click)
        self.grid_cv.bind("<Double-Button-1>", self._grid_inspect)
        self.grid_cv.bind("<Button-3>", self._grid_meta)
        self.review_empty = self._empty_state(holder, "Nothing to review yet",
                                              "Make a batch of candidates and pick the keepers here before anything is saved.",
                                              "✅ Set up candidates…", lambda: self._go("Batch"))
        self.review_empty.show(True)

    def _build_queue(self, nb):
        f = ttk.Frame(nb, padding=6)
        self.tab_queue = f
        nb.add(f, text="Queue")
        bar = ttk.Frame(f)
        bar.pack(fill="x", pady=(0, 6))
        self.run_q_btn = ttk.Button(bar, text="▶ Run queue", command=self._run_queue, style="Accent.TButton")
        self.run_q_btn.pack(side="left")
        ttk.Button(bar, text="Pause after this job", command=self.queue_pause.set).pack(side="left", padx=4)
        for t, fn in (("Up", lambda: self._move_job(-1)), ("Down", lambda: self._move_job(1)), ("Duplicate", self._dup_job),
                      ("Edit (load settings)", self._load_job), ("Remove", self._remove_job), ("Reset status", self._reset_jobs),
                      ("Clear done", self._clear_done)):
            ttk.Button(bar, text=t, command=fn).pack(side="left", padx=2)
        ttk.Button(bar, text="Save...", command=self._save_queue_file).pack(side="right", padx=2)
        ttk.Button(bar, text="Load...", command=self._load_queue_file).pack(side="right", padx=2)
        cols = ("what", "styles", "season", "count", "size", "sites", "status")
        self.qtree = ttk.Treeview(f, columns=cols, show="headings", selectmode="browse")
        for c, w in zip(cols, (180, 220, 130, 60, 100, 120, 260)):
            self.qtree.heading(c, text=c.title())
            self.qtree.column(c, width=w, anchor="w")
        self.qtree.pack(fill="both", expand=True)
        ttk.Label(f, text="Add jobs with '🗂 Add to queue' on the Batch page. The queue runs them one after another and is saved between sessions.",
                  style="Hint.TLabel").pack(anchor="w", pady=(6, 0))
        self.queue_empty = self._empty_state(self.qtree, "The queue is empty",
                                             "Set up a batch, then choose 🗂 Add to queue to run it later, one job after another.",
                                             "Set up a batch…", lambda: self._go("Batch"))

    def _build_upload(self, nb):
        from upload_ui import UploadPanel
        f = ttk.Frame(nb)
        nb.add(f, text="Upload")
        self.tab_upload = f
        sub = ttk.Notebook(f)            # All sites · Dreamstime (the browser extension)
        sub.pack(fill="both", expand=True)
        self.up_nb = sub
        allf = ttk.Frame(sub)
        sub.add(allf, text="All sites")
        self.up_panel = UploadPanel(allf, self)
        self.up_panel.pack(fill="both", expand=True)
        from dreamstime_ui import DreamstimePanel
        dtf = ttk.Frame(sub)
        sub.add(dtf, text="Dreamstime (extension)")
        self.tab_dt = dtf
        self.dt_panel = DreamstimePanel(dtf, self)
        self.dt_panel.pack(fill="both", expand=True)
        from alamy_ui import AlamyPanel
        alf = ScrollFrame(sub)
        sub.add(alf, text="Alamy")
        self.tab_al = alf
        self.al_panel = AlamyPanel(alf.body, self)
        self.al_panel.pack(fill="both", expand=True)

    def _go_dreamstime(self):
        """Upload › Dreamstime (extension)."""
        try:
            self.nb.select(self.tab_upload)
        except Exception:
            pass
        self.up_nb.select(self.tab_dt)

    def _go_alamy(self):
        """Upload › Alamy."""
        self.nb.select(self.tab_upload)
        self.up_nb.select(self.tab_al)

    def _build_results(self, nb):
        f = ttk.Frame(nb, padding=8)
        self.tab_results = f
        nb.add(f, text="Results")
        bar = ttk.Frame(f)
        bar.pack(fill="x")
        ttk.Button(bar, text="Import report CSV...", command=self._import_results, style="Accent.TButton").pack(side="left")
        ttk.Button(bar, text="Clear results", command=self._clear_results).pack(side="left", padx=6)
        rb = ttk.Menubutton(bar, text="👍 Your ratings ▾")
        rm = tk.Menu(rb, tearoff=0)
        rm.add_command(label="💾 Export ratings (CSV)…", command=self._ratings_export)
        rm.add_command(label="📋 Copy ratings summary", command=self._ratings_copy)
        rm.add_command(label="↶ Undo last rating", command=self._ratings_undo)
        rm.add_separator()
        rm.add_command(label="🗑 Clear ratings", command=self._ratings_clear)
        rb["menu"] = rm
        rb.pack(side="right")
        ttk.Label(bar, text="Download accepted / rejected / sales / earnings reports from each site and import them here.",
                  style="Hint.TLabel").pack(side="left", padx=8)
        cols = ("kind", "style", "files", "accepted", "rejected", "rate", "sales", "earnings", "reason")
        self.rtree = ttk.Treeview(f, columns=cols, show="headings")
        for c, w in zip(cols, (110, 130, 60, 80, 80, 70, 70, 90, 360)):
            self.rtree.heading(c, text={"rate": "Accept %", "reason": "Most common rejection"}.get(c, c.title()))
            self.rtree.column(c, width=w, anchor="w")
        self.rtree.pack(fill="both", expand=True, pady=8)
        self.rsum = ttk.Label(f, text="", style="Hint.TLabel")
        self.rsum.pack(anchor="w")
        self.results_empty = self._empty_state(self.rtree, "No results yet",
                                               "Download your accepted, rejected and sales reports from each site and import them "
                                               "to see which styles sell.", "Import report CSV…", self._import_results)
        self._refresh_results()

    def _refresh_results(self):
        self.rtree.delete(*self.rtree.get_children())
        rows = results.summary()
        if hasattr(self, "results_empty"):
            self.results_empty.show(not rows)
        for a in rows:
            self.rtree.insert("", "end", values=(a["kind"], a["style"], a["files"], a["accepted"], a["rejected"],
                                                 "" if a["rate"] is None else f"{a['rate']}%", a["sales"], f"{a['earn']:.2f}", a["top_reason"]))
        if rows:
            best = results.best_styles(3)
            self.rsum.configure(text=("Best sellers: " + ", ".join(f"{s} ({k})" for k, s in best) + ".")
                                if best else "No sales data yet - import a sales/earnings report.")
        else:
            self.rsum.configure(text="No results yet.")

    def _import_results(self):
        paths = filedialog.askopenfilenames(title="Choose report CSV files", filetypes=[("CSV", "*.csv"), ("All files", "*.*")])
        msgs = []
        index = None
        if paths:
            try:
                index = results.design_index(self.out.get(), lambda c: batch.CATEGORIES.get(c, ("",))[0])
            except Exception:
                index = None
        for p in paths:
            try:
                r = results.import_report(p, index=index)
                msgs.append(f"{os.path.basename(p)}: {r['matched']} of {r['rows']} rows are Vector Studio files ({r['site']})")
            except Exception as e:
                msgs.append(f"{os.path.basename(p)}: couldn't read it ({e})")
        if msgs:
            self._refresh_results()
            messagebox.showinfo(APP_TITLE, "\n".join(msgs))

    def _clear_results(self):
        if messagebox.askyesno(APP_TITLE, "Forget all imported results?"):
            results.clear()
            self._refresh_results()

    def _go_logins(self, site=None):
        """Show the Logins page (from the Upload panel), opened at that site's form."""
        self._ensure_logins()
        self.nb.select(self.tab_logins)
        lf = getattr(self, "_login_frames", {}).get(site)
        if lf is None:
            return
        if not lf.winfo_ismapped():                    # under "Other sites": unfold it
            for w in lf.master.master.winfo_children():
                if isinstance(w, ttk.Button) and str(w.cget("text")).startswith("Other sites"):
                    w.invoke()
                    break
        def focus():
            try:
                lf.winfo_children()[2].focus_set()     # the User box
                self.tab_logins.update_idletasks()
                y = lf.winfo_rooty() - self.tab_logins.body.winfo_rooty()
                h = max(1, self.tab_logins.body.winfo_height())
                self.tab_logins.cv.yview_moveto(max(0.0, y / h - 0.02))
            except Exception:
                pass
        self.after(80, focus)

    def _open_path(self, path):
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def _build_logins(self, nb):
        """The Logins page itself; its contents are built the first time it is opened, because reading saved
        passwords means starting up the system keychain, which can take a second."""
        sf = ScrollFrame(nb)
        nb.add(sf, text="Logins")
        self.tab_logins = sf
        self._login_frames = {}
        self.login_rows = {}
        if isinstance(nb, Pages):
            nb.first_show[str(sf)] = lambda: self._build_logins_body(sf)
        else:
            self._build_logins_body(sf)

    def _ensure_logins(self):
        build = self.pages.first_show.pop(str(self.tab_logins), None) if isinstance(self.pages, Pages) else None
        if build:
            build()

    def _build_logins_body(self, sf):
        f = ttk.Frame(sf.body, padding=8)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=("Logins saved in IPTC Tagger or StockUp are used automatically (read only). Passwords go in "
                           + (uploader.keychain_name() or "a settings file only you can read") + "."),
                  style="Hint.TLabel", wraplength=900).pack(anchor="w", pady=(0, 8))
        self.login_rows = {}
        logins = uploader.load_logins()
        sites_ = [s for s in SITES.SITE_ORDER if not SITES.SITES[s].get("manual")]     # iStock: no FTP, nothing to log in to
        used = [s for s in sites_ if self.site_vars[s].get() or logins[s]["source"]]
        rest = [s for s in sites_ if s not in used]
        if used:
            ttk.Label(f, text="SITES YOU SELL ON", style="Caps.TLabel").pack(anchor="w", pady=(4, 0))
        main_box = ttk.Frame(f)
        main_box.pack(fill="x")
        other_btn = ttk.Button(f, text=f"Other sites ({len(rest)}) ▸")
        other_box = ttk.Frame(f)
        if rest:
            other_btn.pack(anchor="w", pady=(10, 0))
        def toggle_other():
            if other_box.winfo_ismapped():
                other_box.pack_forget()
                other_btn.configure(text=f"Other sites ({len(rest)}) ▸")
            else:
                other_box.pack(fill="x", after=other_btn)
                other_btn.configure(text=f"Other sites ({len(rest)}) ▴")
        other_btn.configure(command=toggle_other)
        if not used:
            toggle_other()
        self._login_frames = {}
        for s in used + rest:
            lf = ttk.LabelFrame(main_box if s in used else other_box, text=SITES.SITES[s]["label"], padding=8)
            lf.pack(fill="x", pady=4)
            self._login_frames[s] = lf
            lg = logins[s]
            u, p, h = tk.StringVar(value=lg["username"]), tk.StringVar(), tk.StringVar(value=lg["host"])
            ttk.Label(lf, text=SITES.SITES[s]["login_hint"], style="Hint.TLabel", wraplength=900).grid(row=0, column=0, columnspan=8, sticky="w")
            ttk.Label(lf, text="User").grid(row=1, column=0, sticky="w")
            ttk.Entry(lf, textvariable=u, width=26).grid(row=1, column=1, padx=4, pady=4)
            ttk.Label(lf, text="Password").grid(row=1, column=2, sticky="w")
            ttk.Entry(lf, textvariable=p, show="•", width=18).grid(row=1, column=3, padx=4)
            ttk.Label(lf, text="Server").grid(row=1, column=4, sticky="w")
            ttk.Entry(lf, textvariable=h, width=28, state="normal" if SITES.SITES[s].get("needs_host") else "readonly").grid(row=1, column=5, padx=4)
            st = ttk.Label(lf, text=(f"Saved ({lg['source']})" if lg["source"] else "Not set"), style="Hint.TLabel")
            ttk.Button(lf, text="Save", command=lambda s=s, u=u, p=p, h=h, st=st: self._save_login(s, u, p, h, st)).grid(row=1, column=6, padx=2)
            ttk.Button(lf, text="Test", command=lambda s=s, st=st: self._test_login(s, st)).grid(row=1, column=7, padx=2)
            st.grid(row=2, column=0, columnspan=8, sticky="w")
            self.login_rows[s] = (u, p, h, st)

    # ================================================================ settings
    def _rp(self):
        d = {}
        for k, v in self.pv.items():
            try:
                d[k] = v.get()
            except tk.TclError:
                d[k] = getattr(params.RenderParams(), k)
        return params.RenderParams.from_dict(d)

    def settings(self):
        kind, mod = batch.CATEGORIES[self.cat.get()]
        try:
            W, H, n = int(self.W.get()), int(self.H.get()), max(1, int(self.count.get()))
        except (tk.TclError, ValueError):
            W, H, n = 4800, 4800, 10
        seed = self.seed.get().strip()
        return {"category": self.cat.get(), "styles": [k for k, v in self.style_vars.items() if v.get()],
                "season": SEASON_LABELS.get(self.season.get()), "season_label": self.season.get() if self.season.get() != NO_SEASON else "",
                "mood": self.mood.get(), "count": n, "W": W, "H": H, "params": self._rp().to_dict(),
                "sites": [s for s, v in self.site_vars.items() if v.get()] or ["adobe"], "fmt": self.fmt.get(),
                "set_n": self.set_n.get(), "style_limit": self._style_limit(),
                "embed": self.embed.get(), "spread": self.spread.get(), "dedupe": True, "skip_similar": self.skip_similar.get(), "mix_it_up": self.mix_it_up.get(), "random_cats": self.random_cats.get(), "rand_size": self.rand_size.get(),
                "split_icons": self.split_icons.get(), "swatches": self.swatches.get(), "formats": self.formats(),
                "out": self.out.get().strip() or default_out(), "seed": int(seed) if seed.isdigit() else None}

    def _style_limit(self):
        try:
            return max(0, int(self.style_limit.get()))
        except (tk.TclError, ValueError):
            return batch.STYLE_LIMIT

    def _similar_opts(self):
        """The "too similar" settings go to the batch module, so every way of making a batch (Batch page,
        Create, mixes, daily jobs) follows them."""
        v = self.set_n.get() if hasattr(self, "set_n") else "One design"
        batch.SET_N = int(v.split()[-1]) if v.startswith("Set of") else 0
        batch.SET_BACKGROUNDS = v == BG_SETS
        batch.STYLE_LIMIT = self._style_limit()
        batch.SKIP_SIMILAR = bool(self.skip_similar.get())
        if isinstance(getattr(self, "ui", None), dict):       # remembered with the app's other preferences
            self.ui["set_n"], self.ui["style_limit"], self.ui["skip_similar"] = v, batch.STYLE_LIMIT, batch.SKIP_SIMILAR

    def formats(self):
        def key(d, label, default):
            return next((k for k, v in d.items() if v == label), default)
        try:
            jq, kw = int(self.f_jpgq.get()), int(self.f_kw.get())
        except (tk.TclError, ValueError):
            jq, kw = 92, 49
        return {"png": [k for k, v in self.f_png.items() if v.get()], "jpg": [k for k, v in self.f_jpg.items() if v.get()],
                "svg": self.f_svg.get(), "pdf": self.f_pdf.get(), "eps": self.f_eps.get(),
                "png_custom": self.f_pngc.get().strip(), "jpg_q": max(60, min(100, jq)),
                "naming": key(NAMING, self.f_naming.get(), "code"), "prefix": self.f_prefix.get().strip() or "design",
                "folders": key(FOLDERS, self.f_folders.get(), "batch"), "zip_sites": self.f_zip.get(), "pack": self.f_pack.get(),
                "kw_max": max(10, min(49, kw)), "titles": key(TITLES, self.f_titles.get(), "long"),
                "editable": self.f_edit.get(), "vector": key(NEAT, self.f_vector.get(), "neat")}

    def _save_formats(self):
        self._fmt_after = None
        self.ui["formats"] = self.formats()
        jobs._save("ui.json", self.ui)

    def _formats_changed(self):
        fm = self.formats()
        if hasattr(self, "name_eg"):
            eg = {"code": "bg-topo-4365297", "title": "abstract-topographic-contour-line-background-65297",
                  "prefix": f"{re.sub(r'[^A-Za-z0-9_-]+', '-', fm['prefix']).strip('-') or 'design'}-001, -002, -003"}[fm["naming"]]
            where = {"batch": "output folder / batch", "day": "output folder / 2027-01-15 / batch",
                     "category": "output folder / Packaging_labels / batch"}[fm["folders"]]
            self.name_eg.configure(text=f"Example name: {eg}     Saved in: {where}")
        if getattr(self, "_fmt_after", None):
            self.after_cancel(self._fmt_after)
        self._fmt_after = self.after(400, self._save_formats)
        if hasattr(self, "_batch_summary_soon"):
            self._batch_summary_soon()

    def _quick_setup(self, which):
        sites = {"adobe": ["adobe"], "all": list(SITES.SITE_ORDER), "etsy": ["adobe", "shutterstock"], "files": ["adobe"]}[which]
        for k, v in self.site_vars.items():
            v.set(k in sites)
        for v in list(self.f_png.values()) + list(self.f_jpg.values()) + [self.f_svg, self.f_pdf, self.f_eps, self.f_edit]:
            v.set(False)
        if which == "etsy":
            self.f_edit.set(True)
            self.f_png["full"].set(True)
            self.f_jpg[2000].set(True)
            self.f_pdf.set(True)
        elif which == "files":
            self.f_png[2000].set(True)
            self.f_png["full"].set(True)
            self.f_jpg["full"].set(True)
            self.f_svg.set(True)
            self.f_pdf.set(True)
        self._save_formats()
        self._batch_summary()
        self._log({"adobe": "Set up for Adobe Stock only.", "all": f"Set up for all {len(SITES.SITE_ORDER)} stock sites.",
                   "etsy": "Set up for Adobe Stock and Shutterstock, plus full-size PNG, 2000 px JPG, PDF and editable-text SVG for Etsy.",
                   "files": "Set up for image files: PNG, JPG, SVG and PDF in the 'files' folder."}[which])

    def apply_settings(self, s):
        if s.get("category") in batch.CATEGORIES:
            self.cat.set(s["category"])
            self._on_category()
        for k, v in self.style_vars.items():
            v.set(k in (s.get("styles") or list(self.style_vars)))
        self.season.set(s.get("season_label") or NO_SEASON)
        self.mood.set(s.get("mood", "random"))
        self.count.set(s.get("count", 30))
        self.W.set(s.get("W", 4800))
        self.H.set(s.get("H", 4800))
        for k, v in (s.get("params") or {}).items():
            if k in self.pv:
                self.pv[k].set(v)
        self._sync_font()
        for k, v in self.site_vars.items():
            v.set(k in s.get("sites", DEFAULT_SITES))
        self.fmt.set(s.get("fmt", "eps"))
        self.embed.set(s.get("embed", True))
        self.spread.set(s.get("spread", True))
        self.mix_it_up.set(s.get("mix_it_up", self.mix_it_up.get()))
        self.random_cats.set(s.get("random_cats", False))
        self.rand_size.set(s.get("rand_size", False))
        self.set_n.set(s.get("set_n", "One design"))
        self.style_limit.set(s.get("style_limit", batch.STYLE_LIMIT))
        self._similar_opts()
        self.split_icons.set(s.get("split_icons", True))
        self.swatches.set(s.get("swatches", False))
        fm = s.get("formats") or {}
        if fm:
            for k, v in self.f_png.items():
                v.set(k in fm.get("png", []))
            for k, v in self.f_jpg.items():
                v.set(k in fm.get("jpg", []))
            self.f_svg.set(fm.get("svg", False)); self.f_pdf.set(fm.get("pdf", False)); self.f_eps.set(fm.get("eps", False))
            self.f_pngc.set(fm.get("png_custom", "")); self.f_jpgq.set(fm.get("jpg_q", 92))
            self.f_naming.set(NAMING.get(fm.get("naming", "code"), NAMING["code"])); self.f_prefix.set(fm.get("prefix", "design"))
            self.f_folders.set(FOLDERS.get(fm.get("folders", "batch"), FOLDERS["batch"])); self.f_zip.set(fm.get("zip_sites", False)); self.f_pack.set(fm.get("pack", False))
            self.f_kw.set(fm.get("kw_max", 49)); self.f_titles.set(TITLES.get(fm.get("titles", "long"), TITLES["long"]))
            self.f_edit.set(fm.get("editable", False)); self.f_vector.set(NEAT.get(fm.get("vector", "neat"), NEAT["neat"]))
        if s.get("out"):
            self.out.set(s["out"])
        self.seed.set(str(s["seed"]) if s.get("seed") else "")
        self._validate_size()

    def _on_category(self):
        kind, mod = batch.CATEGORIES[self.cat.get()]
        for w in self.styles_box.winfo_children():
            w.destroy()
        self.style_vars = {}
        for i, (key, label) in enumerate(mod.STYLES.items()):
            v = tk.BooleanVar(value=key != "festive" or self.season.get() != NO_SEASON)
            v.trace_add("write", lambda *a: self._changed())
            self.style_vars[key] = v
            ncol = 1 if max(len(x) for x in mod.STYLES.values()) > 20 else 2
            ttk.Checkbutton(self.styles_box, text=label, variable=v).grid(row=i // ncol, column=i % ncol, sticky="w", padx=(0, 8), pady=1)
        names = [s[0] for s in batch.SIZES[kind]] + ["Custom"] + self._wall_size_names()
        self.size_cb["values"] = names
        self.size_preset.set(names[0])
        self._apply_size_preset()
        self._changed()
        self._fill_batch_sizes()
        self._batch_summary()

    def _all_styles(self, on):
        for v in self.style_vars.values():
            v.set(on)

    def _apply_size_preset(self):
        kind, _ = batch.CATEGORIES[self.cat.get()]
        for n, w, h in batch.SIZES[kind]:
            if n == self.size_preset.get():
                self.W.set(w)
                self.H.set(h)
        from vsg import wallpaper
        for d in self._wall_devices():                 # wallpaper mode: the design drawn in the screen's shape
            if "Wallpaper · " + wallpaper.label(d) == self.size_preset.get():
                w, h = wallpaper.design_size(d[2], d[3])
                self.W.set(w)
                self.H.set(h)
                self.wall_device = d
        self._validate_size()

    # ---------------------------------------------------------------- wallpapers
    def _wall_devices(self):
        if not getattr(self, "_wall_dev_cache", None):
            from vsg import wallpaper
            self._wall_dev_cache = wallpaper.devices()
        return self._wall_dev_cache

    def _wall_size_names(self):
        from vsg import wallpaper
        return ["Wallpaper · " + wallpaper.label(d) for d in self._wall_devices()]

    def _wallpaper_dialog(self):
        """The current design as a wallpaper: pick a screen size, then set it on this desktop, save it, or send it
        to a phone on the same Wi-Fi with a QR code."""
        if not self.cur:
            messagebox.showinfo(APP_TITLE, "Preview a design first.")
            return
        from vsg import wallpaper
        style, seed, cs = self.cur
        h = self._cur_history()
        s = h[5] if h else self.settings()
        mod = batch.CATEGORIES[s["category"]][1]
        devs = self._wall_devices()
        names = [wallpaper.label(d) for d in devs]
        win = tk.Toplevel(self)
        win.title("Wallpaper")
        win.geometry("560x720")
        win.transient(self)
        f = ttk.Frame(win, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="Screen size").pack(anchor="w")
        dv = tk.StringVar()
        cur_dev = getattr(self, "wall_device", None)
        dv.set(wallpaper.label(cur_dev) if cur_dev and wallpaper.label(cur_dev) in names else names[0])
        cb = ttk.Combobox(f, textvariable=dv, values=names, state="readonly")
        cb.pack(fill="x")
        cv = tk.Canvas(f, width=520, height=480, bg=self.canvas_bg, highlightthickness=0)
        cv.pack(pady=8)
        info = ttk.Label(f, text="", style="Hint.TLabel", wraplength=520)
        info.pack(anchor="w")
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(8, 0))
        state = {"img": None, "gen": 0, "style": style, "seed": seed, "share": None}

        def dev():
            return devs[names.index(dv.get())]

        def draw():
            cv.delete("all")
            im = state["img"]
            if im is None:
                cv.create_text(260, 240, text="Rendering…", fill="#888")
                return
            t = im.copy()
            t.thumbnail((500, 470))
            state["tk"] = ImageTk.PhotoImage(t)
            cv.create_image(260, 240, image=state["tk"])

        def build():
            state["gen"] += 1
            g = state["gen"]
            state["img"] = None
            draw()
            d = dev()
            info.configure(text=f"Rendering {d[2]} x {d[3]}…")
            box = {}

            def work():
                try:
                    box["img"], _ = wallpaper.make(mod, state["style"], state["seed"], d[2], d[3], s["mood"], s["season"], s["params"])
                except Exception as e:
                    box["err"] = str(e)

            def check():
                if g != state["gen"]:
                    return
                if t.is_alive():
                    win.after(120, check)
                    return
                if "err" in box:
                    info.configure(text=f"Couldn't render: {box['err']}")
                    return
                state["img"] = box["img"]
                draw()
                info.configure(text=f"{d[2]} x {d[3]} px · {state['style']} · seed {state['seed']}")
            t = threading.Thread(target=work, daemon=True)
            t.start()
            win.after(120, check)

        def save_path(ext="png"):
            d = dev()
            return os.path.join(wallpaper.wallpaper_dir(), f"vector_studio_{state['style']}_{state['seed']}_{d[2]}x{d[3]}.{ext}")

        def ready():
            if state["img"] is None:
                messagebox.showinfo(APP_TITLE, "Still rendering, one moment.", parent=win)
                return False
            return True

        def set_desk():
            if not ready():
                return
            p_ = save_path()
            state["img"].save(p_)
            ok, msg = wallpaper.set_desktop(p_)
            info.configure(text=msg + ("" if ok else f" Saved at {p_}"))

        def save_as():
            if not ready():
                return
            d = dev()
            p_ = filedialog.asksaveasfilename(parent=win, defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")],
                                              initialfile=f"wallpaper_{state['style']}_{d[2]}x{d[3]}.png")
            if p_:
                im = state["img"]
                (im.save(p_, quality=95) if p_.lower().endswith((".jpg", ".jpeg")) else im.save(p_))
                info.configure(text=f"Saved {p_}")

        def to_phone():
            if not ready():
                return
            p_ = save_path()
            state["img"].save(p_)
            if state["share"]:
                state["share"].stop()
            try:
                state["share"] = wallpaper.PhoneShare(p_)
            except OSError as e:
                messagebox.showerror(APP_TITLE, f"Couldn't start sharing: {e}", parent=win)
                return
            url = state["share"].url
            qw = tk.Toplevel(win)
            qw.title("Send to phone")
            qw.transient(win)
            qf = ttk.Frame(qw, padding=14)
            qf.pack(fill="both", expand=True)
            ttk.Label(qf, text="Scan with your phone's camera", font=("Segoe UI", 12, "bold")).pack()
            q = wallpaper.qr_image(url)
            if q is not None:
                q.thumbnail((300, 300))
                qw._qr = ImageTk.PhotoImage(q)
                ttk.Label(qf, image=qw._qr).pack(pady=8)
            else:
                ttk.Label(qf, text="(Install the qrcode package for a QR code: pip install qrcode)", style="Hint.TLabel").pack(pady=4)
            e = ttk.Entry(qf, width=34, justify="center")
            e.insert(0, url)
            e.configure(state="readonly")
            e.pack(pady=4)
            ttk.Label(qf, text="The phone must be on the same Wi-Fi as this computer. It opens a page with the picture: save it, "
                               "then set it as your wallpaper from Photos or Settings. If Windows asks about the firewall, allow "
                               "private networks. Sharing stops when you close this window.", wraplength=320, style="Hint.TLabel").pack(pady=6)

            def stop():
                if state["share"]:
                    state["share"].stop()
                    state["share"] = None
                qw.destroy()
            ttk.Button(qf, text="Done", command=stop, style="Accent.TButton").pack(pady=(4, 0))
            qw.protocol("WM_DELETE_WINDOW", stop)

        def reroll():
            ss = s.get("styles") or [state["style"]]
            state["style"] = random.choice(ss)
            state["seed"] = random.randrange(10 ** 6, 10 ** 7)
            build()

        ttk.Button(row, text="🖥 Set as desktop wallpaper", command=set_desk, style="Accent.TButton").pack(side="left")
        ttk.Button(row, text="📱 Send to phone", command=to_phone).pack(side="left", padx=6)
        ttk.Button(row, text="Save…", command=save_as).pack(side="left")
        ttk.Button(row, text="🎲", width=3, command=reroll).pack(side="right")

        def close():
            if state["share"]:
                state["share"].stop()
            win.destroy()
        win.protocol("WM_DELETE_WINDOW", close)
        cb.bind("<<ComboboxSelected>>", lambda e: build())
        build()

    def _validate_size(self):
        try:
            W, H = int(self.W.get()), int(self.H.get())
        except (tk.TclError, ValueError):
            self.size_lbl.configure(text="Enter a width and height.", style="Bad.TLabel")
            return False
        kind, _ = batch.CATEGORIES[self.cat.get()]
        mp = W * H / 1e6
        bad = []
        for s in [s for s, v in self.site_vars.items() if v.get()]:
            lo, hi = SITES.SITES[s]["mp"]
            if not lo <= mp <= hi:
                bad.append(f"{SITES.SITES[s]['label']} needs {lo}-{hi} MP")
            if s == "adobe":
                from vsg.compliance import SIDE_RULES
                cls = SIZE_CLASS.get(kind, "design_elements")
                a, b = SIDE_RULES[cls]
                if min(W, H) < a or max(W, H) > b:
                    bad.append(f"Adobe wants sides of {a}-{b} px here")
        if bad:
            self.size_lbl.configure(text=f"{W} x {H} = {mp:.1f} MP.  ✗ " + "; ".join(bad), style="Bad.TLabel")
        else:
            self.size_lbl.configure(text=f"{W} x {H} = {mp:.1f} MP.  ✓ fits every selected site", style="Good.TLabel")
        return not bad

    def _on_season(self):
        if "festive" in self.style_vars:
            self.style_vars["festive"].set(self.season.get() != NO_SEASON)

    def _cal(self):
        try:
            lo, hi = int(self.lead_lo.get()), int(self.lead_hi.get())
        except (tk.TclError, ValueError):
            lo, hi = seasons.LEAD_MONTHS
        self.cal_lbl.configure(text=seasons.calendar_hint(datetime.date.today().month, lo, max(lo, hi)) + "  (click to use the first)")

    def _use_calendar(self):
        try:
            lo, hi = int(self.lead_lo.get()), int(self.lead_hi.get())
        except (tk.TclError, ValueError):
            lo, hi = seasons.LEAD_MONTHS
        keys = seasons.make_now(datetime.date.today().month, lo, hi)
        if keys:
            self.season.set(seasons.SEASONS[keys[0]]["label"])
            self._on_season()

    def _pick_bg(self):
        c = colorchooser.askcolor(self.pv["bg_color"].get(), parent=self)
        if c and c[1]:
            self.pv["bg_color"].set(c[1].upper())
            self.pv["background"].set("custom")

    def _update_swatch(self):
        c = palettes.parse_hex_list(self.pv["bg_color"].get())
        if c:
            self.bg_swatch.configure(bg=c[0])

    def _add_palette_color(self):
        c = colorchooser.askcolor(parent=self)
        if c and c[1]:
            cur = self.pv["custom_palette"].get().strip()
            self.pv["custom_palette"].set((cur + ", " if cur else "") + c[1].upper())

    def _draw_palette_strip(self):
        cs = palettes.parse_hex_list(self.pv["custom_palette"].get())
        cv = self.pal_strip
        cv.delete("all")
        w = max(1, cv.winfo_width())
        for i, c in enumerate(cs):
            x0 = i * w / max(1, len(cs))
            cv.create_rectangle(x0, 0, x0 + w / len(cs), 18, fill=c, outline="")

    def _reset_params(self):
        for k, v in params.RenderParams().to_dict().items():
            self.pv[k].set(v)
        self._sync_font()

    def _changed(self):
        if not hasattr(self, "size_lbl") or self.pages.current is not self.tab_batch:
            return
        self._validate_size()
        if self.auto_prev.get():
            if self._prev_after:
                self.after_cancel(self._prev_after)
            self._prev_after = self.after(250, self._preview)

    # ---------------------------------------------------------------- presets
    def _save_preset(self):
        name = simpledialog.askstring(APP_TITLE, "Preset name:", parent=self, initialvalue=self.preset.get())
        if name:
            jobs.save_preset(name, self.settings())
            self.preset_cb["values"] = sorted(jobs.load_presets())
            self.preset.set(name)

    def _load_preset(self):
        s = jobs.load_presets().get(self.preset.get())
        if s:
            self.apply_settings(s)
            self._log(f"Preset '{self.preset.get()}' loaded.")

    def _delete_preset(self):
        if self.preset.get() and messagebox.askyesno(APP_TITLE, f"Delete preset '{self.preset.get()}'?"):
            jobs.delete_preset(self.preset.get())
            self.preset_cb["values"] = sorted(jobs.load_presets())
            self.preset.set("")

    # ================================================================ actions
    def _busy(self, on, label=""):
        st = "disabled" if on else "normal"
        for b in (self.gen_btn, self.review_btn, self.run_q_btn):
            b["state"] = st
        self.stop_btn["state"] = "normal" if on else "disabled"
        if on:
            if not self.pb.winfo_ismapped():
                self.pb.pack(side="left", before=self.status)
            if not self.stop_btn.winfo_ismapped():
                self.stop_btn.pack(side="right", padx=2)
        else:
            self.pb.pack_forget()
            self.stop_btn.pack_forget()
        if not on:
            self._draw_grid()
        self.status.configure(text=label or ("Working..." if on else "Ready"))

    def _run_bg(self, fn, label="Working..."):
        if self.worker and self.worker.is_alive():
            messagebox.showinfo(APP_TITLE, "Something is already running. Wait for it or press Stop.")
            return False
        self.stop_flag.clear()
        self._busy(True, label)

        def work():
            try:
                fn()
            except Exception as e:
                import traceback
                self.q.put((f"ERROR: {e}\n{traceback.format_exc()}", {}))
            self.q.put((None, {"finished": True}))
        self.worker = threading.Thread(target=work, daemon=True)
        self.worker.start()
        return True

    def _progress(self, msg, **kw):
        self.q.put((msg, kw))

    def _stop(self):
        self.stop_flag.set()
        self.queue_pause.set()

    def _check_ready(self, s):
        if not s["styles"]:
            messagebox.showwarning(APP_TITLE, "Tick at least one style.")
            return False
        if not self._validate_size():
            return messagebox.askyesno(APP_TITLE, self.size_lbl.cget("text") + "\n\nGenerate anyway?")
        return True

    def _reroll(self, what):
        if not self.cur:
            return self._preview()
        style, seed, cs = self.cur
        if what == "colors":
            self._preview(style=style, seed=seed, color_seed=random.randrange(1, 10 ** 7))
        else:
            self._preview(style=style, seed=random.randrange(10 ** 6, 10 ** 7), color_seed=cs)

    def _font_menu(self):
        """Swap the font on the design in Preview: same layout and colors, different lettering."""
        from vsg import fonts as _fonts
        m = tk.Menu(self, tearoff=0)
        m.add_command(label="🎲 A different font", command=lambda: self._swap_font(None))
        m.add_separator()
        for label, key in _fonts.OPTIONS.items():
            if key != "random":
                m.add_command(label=label, command=lambda k=key: self._swap_font(k))
        m.add_separator()
        m.add_command(label="Use this font for everything from now on", command=self._keep_font)
        b = self.font_btn
        m.tk_popup(b.winfo_rootx(), b.winfo_rooty() + b.winfo_height())

    def _swap_font(self, key):
        if not self.cur:
            return self._preview(font=key)
        from vsg import fonts as _fonts
        if key is None:
            now = getattr(self, "_cur_font", None)
            key = random.choice([k for k in _fonts.FONTS if k != now])
        self._cur_font = key
        style, seed, cs = self.cur
        self._preview(style=style, seed=seed, color_seed=cs, font=key)

    def _keep_font(self):
        k = getattr(self, "_cur_font", None)
        if k:
            self.pv["font"].set(k)
            self._sync_font()
            self.status.configure(text=f"New designs will use {k.replace('_', ' ').title()}. Change it any time under Customize > Text and fonts.")

    def _preview(self, style=None, seed=None, color_seed=None, font=None):
        s = self.settings()
        if not s["styles"]:
            return
        if font:
            s = dict(s, params=dict(s["params"], font=font))
        else:
            self._cur_font = None
        self._prev_gen += 1
        gen = self._prev_gen
        kind, mod = batch.CATEGORIES[s["category"]]
        style = style or random.choice(s["styles"])
        seed = seed or s["seed"] or random.randrange(10 ** 6, 10 ** 7)
        if color_seed:
            s = dict(s, params=dict(s["params"], color_seed=color_seed))
        self.mode = "single"

        def work():
            try:
                doc, info, meta = batch.make_one(mod, style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"])
                img = render(doc, 1100)
                self.q.put((None, {"prev": (gen, img, meta, info, seed, doc.shape_count(), style, s)}))
            except Exception as e:
                self.q.put((f"Preview failed: {e}", {}))
        threading.Thread(target=work, daemon=True).start()

    def _variations(self):
        s = self.settings()
        if not s["styles"]:
            return
        if self._prev_after:                                       # a waiting live preview would throw the six away
            self.after_cancel(self._prev_after)
            self._prev_after = None
        self._prev_gen += 1
        gen = self._prev_gen
        mod = batch.CATEGORIES[s["category"]][1]
        self.mode = "grid"
        self.var_cells = []
        self.nb.select(self.tab_preview)
        self.status.configure(text="Rendering 6 variations...")

        picks = random.sample(s["styles"], len(s["styles"]))       # any six of the ticked styles, not always the first ones

        def work():
            for k in range(6):
                style = picks[k % len(picks)]
                seed = random.randrange(10 ** 6, 10 ** 7)
                try:
                    doc, info, meta = batch.make_one(mod, style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"])
                    img = render(doc, 620, supersample=2)
                    self.q.put((None, {"var": (gen, img, meta, info, seed, doc.shape_count(), style, s)}))
                except Exception as e:
                    self.q.put((f"Variation failed: {e}", {}))
        threading.Thread(target=work, daemon=True).start()

    def _lock_seed(self):
        if self.cur:
            style, seed, cs = self.cur
            self.seed.set(str(seed))
            if cs != seed:
                self.pv["color_seed"].set(cs)
            if style in self.style_vars:
                for k, v in self.style_vars.items():
                    v.set(k == style)
            self.status.configure(text=f"Seed {seed} and style '{style}' locked: previews show this design while you tweak settings. "
                                       "Use 'Export this design' to save exactly this one.")

    def _export_current(self):
        if not self.cur:
            messagebox.showinfo(APP_TITLE, "Preview a design first.")
            return
        style, seed, cs = self.cur
        h = self._cur_history()
        s = h[5] if h else self.settings()
        img = h[0] if h else None
        from vsg import compliance
        thumb = img.copy() if img else None
        if thumb:
            thumb.thumbnail((360, 360))
        cand = {"category": s["category"], "style": style, "seed": seed, "season": s["season"], "mood": s["mood"],
                "params": s["params"], "W": s["W"], "H": s["H"], "palette": "", "meta": {}, "keep": True,
                "sig": (compliance.dhash(thumb), compliance.color_sig(thumb)) if thumb else (0, [0] * 48), "thumb": thumb,
                "meta_override": self.meta_overrides.get(self.cur)}
        cur = self.settings()
        self._log(f"Exporting {style} seed {seed} for {', '.join(cur['sites'])}...")
        self._run_bg(lambda: batch.export([cand], cur["fmt"], cur["out"], cur["embed"], self._progress, self.stop_flag.is_set,
                                          cur["dedupe"], cur["sites"], cur["split_icons"], cur["swatches"], cur["formats"]), "Exporting this design...")

    def _cur_history(self):
        if not self.cur:
            return None
        style, seed, cs = self.cur
        return next((h for h in self.history if (h[3], h[4]) == (style, seed) and (h[5]["params"].get("color_seed") or h[4]) == cs), None)

    def _edit_current_meta(self):
        h = self._cur_history()
        if not h:
            messagebox.showinfo(APP_TITLE, "Preview a design first.")
            return
        base = dict(h[1], **(self.meta_overrides.get(self.cur) or {}))
        key = self.cur

        def save(m):
            self.meta_overrides[key] = m
            self._show_meta(m, "Edited metadata (used by Export this design)")
        self._meta_editor(base, save)

    def _meta_editor(self, meta, on_save):
        """Edit a title, description and keywords with live Adobe / Shutterstock checks."""
        win = tk.Toplevel(self)
        win.title("Edit metadata")
        win.geometry("760x560")
        win.transient(self)
        f = ttk.Frame(win, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="Title (Shutterstock, Depositphotos, 123RF and others, up to 200 characters)").pack(anchor="w")
        tv = tk.StringVar(value=meta.get("title", ""))
        ttk.Entry(f, textvariable=tv).pack(fill="x")
        tcount = ttk.Label(f, text="", style="Hint.TLabel")
        tcount.pack(anchor="w")
        ttk.Label(f, text="Adobe Stock title (up to 70 characters, no commas)").pack(anchor="w", pady=(8, 0))
        av = tk.StringVar(value=meta.get("adobe_title") or SITES.adobe_title(meta.get("title", "")))
        ttk.Entry(f, textvariable=av).pack(fill="x")
        acount = ttk.Label(f, text="", style="Hint.TLabel")
        acount.pack(anchor="w")
        ttk.Label(f, text="Description").pack(anchor="w", pady=(8, 0))
        dv = tk.StringVar(value=meta.get("description", ""))
        ttk.Entry(f, textvariable=dv).pack(fill="x")
        kh = ttk.Frame(f)
        kh.pack(fill="x", pady=(8, 0))
        ttk.Label(kh, text="Keywords (comma-separated, most important first)").pack(side="left")
        kcount = ttk.Label(kh, text="", style="Hint.TLabel")
        kcount.pack(side="right")
        kt = tk.Text(f, height=8, wrap="word", font=("Segoe UI", 9))
        kt.pack(fill="both", expand=True)
        kt.insert("1.0", ", ".join(meta.get("keywords", [])))
        checks = tk.Text(f, height=6, wrap="word", font=("Segoe UI", 9), relief="flat")
        checks.pack(fill="x", pady=(8, 0))
        bg, fg = ("#1b1b1b", "#e8e8e8") if self.dark else ("#ffffff", "#1f1f1f")
        for w in (kt, checks):
            w.configure(bg=bg, fg=fg, insertbackground=fg, borderwidth=0, padx=6, pady=4)
        checks.tag_configure("bad", foreground="#e5484d")
        checks.tag_configure("warn", foreground="#f5a524")
        checks.tag_configure("ok", foreground="#2fbf71")

        def refresh(*_):
            kws = meta_check.clean_keywords(kt.get("1.0", "end"))
            t = tv.get()
            tcount.configure(text=f"{len(t)}/200 characters")
            at = SITES.adobe_title(av.get() or t)
            acount.configure(text=f"Adobe gets: {at} ({len(at)}/70)")
            kcount.configure(text=f"{len(kws)} keywords")
            checks.configure(state="normal")
            checks.delete("1.0", "end")
            msgs = meta_check.check(t, kws, av.get())
            for lvl, m in msgs:
                checks.insert("end", ("✗ " if lvl == "bad" else "! ") + m + "\n", lvl)
            if not msgs:
                checks.insert("end", "✓ Fits Adobe Stock and Shutterstock.", "ok")
            checks.configure(state="disabled")
        tv.trace_add("write", refresh)
        av.trace_add("write", refresh)
        kt.bind("<KeyRelease>", refresh)
        b = ttk.Frame(f)
        b.pack(fill="x", pady=(8, 0))

        def strip_ct():
            kws = [k for k in meta_check.clean_keywords(kt.get("1.0", "end"))
                   if not (k in SITES.CONTENT_TYPE_WORDS or any(w in SITES.CONTENT_TYPE_WORDS for w in k.split()))]
            kt.delete("1.0", "end")
            kt.insert("1.0", ", ".join(kws))
            refresh()

        def done():
            on_save({"title": tv.get().strip(), "adobe_title": av.get().strip(), "description": dv.get().strip(),
                     "keywords": meta_check.clean_keywords(kt.get("1.0", "end"))[:49]})
            win.destroy()
        ttk.Button(b, text="Remove content-type words", command=strip_ct).pack(side="left")
        ttk.Button(b, text="Cancel", command=win.destroy).pack(side="right")
        ttk.Button(b, text="Save", command=done, style="Accent.TButton").pack(side="right", padx=6)
        refresh()

    def _add_history(self, img, meta, info, style, seed, s):
        th = img.copy()
        th.thumbnail((110, 70))
        self.history.insert(0, (img, meta, info, style, seed, s, ImageTk.PhotoImage(th)))
        del self.history[16:]
        self._draw_history()

    def _draw_history(self):
        cv = self.hist_cv
        cv.delete("all")
        for i, h in enumerate(self.history):
            x = 4 + i * 118
            cv.create_image(x + 55, 39, image=h[6])
            if self.cur and self.cur[:2] == (h[3], h[4]) and (h[5]["params"].get("color_seed") or h[4]) == self.cur[2]:
                cv.create_rectangle(x - 2, 2, x + 112, 76, outline="#3b82f6", width=2)

    def _hist_click(self, e):
        i = int((e.x - 4) // 118)
        if 0 <= i < len(self.history):
            img, meta, info, style, seed, s, _ = self.history[i]
            self.mode = "single"
            self.cur = (style, seed, s["params"].get("color_seed") or seed)
            self._show(img)
            self._show_meta(meta, f"{style} · {info['palette']} · seed {seed}")
            self._draw_history()

    def _redraw_preview_soon(self):
        if getattr(self, "_redraw_after", None):
            self.after_cancel(self._redraw_after)
        self._redraw_after = self.after(40, self._redraw_preview)

    def _redraw_preview(self):
        self._redraw_after = None
        if self.mode == "grid":
            self._draw_variations()
        else:
            self._show(self._last_img)

    def _draw_variations(self):
        cv = self.canvas
        cv.delete("all")
        cw, ch = max(60, cv.winfo_width()), max(60, cv.winfo_height())
        gw, gh = cw / 3, ch / 2
        self._var_photos = []
        for k, (img, meta, info, seed, n, style, s) in enumerate(self.var_cells):
            x0, y0 = (k % 3) * gw, (k // 3) * gh
            im = img.copy()
            im.thumbnail((gw - 16, gh - 30))
            ph = ImageTk.PhotoImage(im)
            self._var_photos.append(ph)
            cv.create_image(x0 + gw / 2, y0 + (gh - 14) / 2, image=ph)
            cv.create_text(x0 + gw / 2, y0 + gh - 10, text=f"{style} · seed {seed}", fill="#9aa0a6", font=("Segoe UI", 8))
        if self.var_cells:
            cv.create_text(cw - 8, 8, anchor="ne", text="Click one to pick it", fill="#9aa0a6", font=("Segoe UI", 9))

    def _canvas_click(self, e):
        if self.mode != "grid" or not self.var_cells:
            return
        cw, ch = max(60, self.canvas.winfo_width()), max(60, self.canvas.winfo_height())
        k = int(e.y // (ch / 2)) * 3 + int(e.x // (cw / 3))
        if 0 <= k < len(self.var_cells):
            img, meta, info, seed, n, style, s = self.var_cells[k]
            self.mode = "single"
            self.cur = (style, seed, s["params"].get("color_seed") or seed)
            self._show(img)
            self._show_meta(meta, f"{style} · {info['palette']} · seed {seed} · {n} shapes  (press 🔒 to keep this one)")
            self._draw_history()

    def _surprise(self):
        r = random.Random()
        self.pv["scale"].set(round(r.uniform(0.6, 1.8), 2))
        self.pv["density"].set(round(r.uniform(0.6, 1.8), 2))
        self.pv["stroke"].set(round(r.uniform(0.6, 2.0), 2))
        self.pv["variation"].set(round(r.uniform(0.4, 1.7), 2))
        self.pv["margin"].set(round(r.uniform(0.7, 1.6), 2))
        self.pv["background"].set(r.choice(["palette", "palette", "palette", "light", "white", "dark"]))
        self.pv["rotation"].set(r.choice(["auto", "auto", "upright", "slight", "random"]))
        self.pv["max_colors"].set(r.choice([0, 0, 0, 2, 3, 4]))
        self.mood.set(r.choice(palettes.MOODS))
        self.status.configure(text="Surprise settings applied - re-roll or open 6 variations to explore.")

    def _shortcuts(self):
        def guard(fn):
            def h(e):
                if isinstance(self.focus_get(), (tk.Entry, ttk.Entry, tk.Text, ttk.Spinbox, ttk.Combobox)):
                    return
                fn()
                return "break"
            return h
        self.bind_all("<F5>", guard(self._preview))
        self.bind_all("<Control-r>", guard(self._preview))
        self.bind_all("<Control-b>", guard(self._variations))
        self.bind_all("<Control-g>", guard(self._start))
        self.bind_all("<Control-k>", guard(self._add_job))
        self.bind_all("<Control-f>", lambda e: (self._find_style(), "break")[1])

    def _make_candidates(self):
        s = self.settings()
        if not self._check_ready(s):
            return
        os.makedirs(s["out"], exist_ok=True)
        self.cands = []
        self._draw_grid()
        self.nb.select(self.tab_review)
        self.pb["maximum"], self.pb["value"] = s["count"], 0
        self._log(f"Making {s['count']} candidates: {s['category']} ({s['season_label'] or 'evergreen'})...")
        if s.get("random_cats"):
            self._run_bg(lambda: batch.plan_mixed(s["count"], s["mood"], s["season"], s["seed"], s["dedupe"], s["out"], self._progress,
                                                  self.stop_flag.is_set, rp=s["params"], mix=s.get("mix_it_up", False),
                                                  cats=self._cat_mix(), rand_size=s.get("rand_size", False)), "Making candidates...")
            self._pending_export = s
            return
        self._run_bg(lambda: batch.plan(s["category"], s["styles"], s["count"], s["W"], s["H"], s["mood"], s["season"],
                                        s["seed"], s["spread"], s["dedupe"], s["out"], self._progress, self.stop_flag.is_set,
                                        rp=s["params"], mix=s.get("mix_it_up", False), rand_size=s.get("rand_size", False)),
                     "Making candidates...")
        self._pending_export = s

    # ---------------------------------------------------------------- weighted category mix
    def _cat_mix(self):
        """The saved {category: weight} mix, or None when it is unset or even (every category alike). A ready-made
        mix (Top sellers, In season now...) is worked out again each time, so it follows the calendar and new sales."""
        name = self.ui.get("mix_preset")
        if name in mixes.PRESETS:
            w = mixes.weights(name, self.out.get() if hasattr(self, "out") else "output")
            if w:
                return w if batch.mix_summary(w) else None
        w = self.ui.get("cat_weights")
        return w if batch.mix_summary(w) else None

    def _mix_text(self):
        name = self.ui.get("mix_preset")
        m = batch.mix_summary(self._cat_mix() or {}) or "Even mix of every category"
        return f"{name}: {m}" if name in mixes.PRESETS else m

    def _show_cat_mix(self):
        if getattr(self, "mix_lbl", None):
            self.mix_lbl.configure(text=self._mix_text())
        if getattr(self, "quick_mix", None) is not None:
            self.quick_mix.set(self.ui.get("mix_preset") if self.ui.get("mix_preset") in mixes.PRESETS else "Custom")

    def _use_mix_preset(self, name):
        """Picks a ready-made mix from the batch page."""
        if name not in mixes.PRESETS:
            return
        w = mixes.weights(name, self.out.get() if hasattr(self, "out") else "output")
        if not w:
            messagebox.showinfo(APP_TITLE, "No sales data yet: import a sales or earnings report on the Results tab first, "
                                           "then 'My best sellers' follows what earns for you.")
            self._show_cat_mix()
            return
        self.ui["mix_preset"] = name
        self.ui["cat_weights"] = w
        jobs._save("ui.json", self.ui)
        self._show_cat_mix()
        self._batch_summary()
        if hasattr(self, "_s_show_mix"):
            self._s_show_mix()

    def _edit_cat_mix(self, after=None, parent=None):
        """Sliders 0-10 per category; the batch is shared out by these weights."""
        win = tk.Toplevel(parent or self)
        win.title("Category mix")
        win.transient(parent or self)
        win.geometry("560x640")
        top = ttk.Frame(win, padding=(14, 12, 14, 4))
        top.pack(fill="x")
        ttk.Label(top, text="⚖ Category mix", style="Title.TLabel").pack(anchor="w")
        ttk.Label(top, text="Random-category batches are shared out by these weights: 4 for finance and 2 for cards makes twice as "
                            "many finance designs. 0 leaves a category out.", style="Hint.TLabel", wraplength=520).pack(anchor="w", pady=(2, 6))
        pr = ttk.Frame(top)
        pr.pack(fill="x")
        sf = ScrollFrame(win)
        sf.pack(fill="both", expand=True, padx=8)
        saved = self.ui.get("cat_weights") or {}
        vars_, pcts = {}, {}

        def refresh(*_):
            vals = {c: max(0, int(round(float(v.get())))) for c, v in vars_.items()}
            tot = sum(vals.values()) or 1
            for c, l in pcts.items():
                l.configure(text=f"{round(100 * vals[c] / tot)}%" if vals[c] else "off")
        for i, c in enumerate(batch.CATEGORIES):
            v = tk.DoubleVar(value=float(saved.get(c, 1)) if saved else 1.0)
            vars_[c] = v
            ttk.Label(sf.body, text=c).grid(row=i, column=0, sticky="w", padx=(4, 8), pady=1)
            sc = ttk.Scale(sf.body, from_=0, to=10, variable=v, length=230,
                           command=lambda val, v=v: (v.set(round(float(val))), refresh()))
            sc.grid(row=i, column=1, sticky="ew", pady=1)
            pcts[c] = ttk.Label(sf.body, text="", width=6)
            pcts[c].grid(row=i, column=2, sticky="e", padx=6)
        sf.body.columnconfigure(1, weight=1)

        def set_all(x, only=None):
            for c, v in vars_.items():
                v.set(x if only is None or c in only else 0)
            refresh()
        picked = {"name": self.ui.get("mix_preset") if self.ui.get("mix_preset") in mixes.PRESETS else None}
        ttk.Label(pr, text="Start from").pack(side="left")
        pv = tk.StringVar(value=picked["name"] or "Custom")
        pcb = ttk.Combobox(pr, textvariable=pv, values=list(mixes.PRESETS), state="readonly", width=24)
        pcb.pack(side="left", padx=6)
        ttk.Button(pr, text="None", command=lambda: (set_all(0), pv.set("Custom"), picked.update(name=None))).pack(side="left", padx=4)
        pdesc = ttk.Label(top, text=mixes.describe(picked["name"]) if picked["name"] else "", style="Hint.TLabel", wraplength=520)
        pdesc.pack(anchor="w", pady=(4, 0))

        def use_preset(_e=None):
            name = pv.get()
            w = mixes.weights(name, self.out.get() if hasattr(self, "out") else "output")
            if not w:
                messagebox.showinfo(APP_TITLE, "No sales data yet: import a sales or earnings report on the Results tab first.", parent=win)
                pv.set(picked["name"] or "Custom")
                return
            for c, v in vars_.items():
                v.set(float(w.get(c, 0)))
            picked["name"] = name
            picked["w"] = {c: int(round(float(v.get()))) for c, v in vars_.items()}
            pdesc.configure(text=mixes.describe(name))
            refresh()
        pcb.bind("<<ComboboxSelected>>", use_preset)
        if picked["name"]:                             # show the ready-made mix as it works out today
            w0 = mixes.weights(picked["name"], self.out.get() if hasattr(self, "out") else "output")
            for c, v in vars_.items():
                v.set(float(w0.get(c, 0)))
            picked["w"] = {c: int(round(float(v.get()))) for c, v in vars_.items()}
        refresh()
        br = ttk.Frame(win, padding=(14, 8))
        br.pack(fill="x")

        def save():
            vals = {c: int(round(float(v.get()))) for c, v in vars_.items()}
            if not any(vals.values()):
                messagebox.showinfo(APP_TITLE, "Give at least one category a weight above 0.", parent=win)
                return
            self.ui["cat_weights"] = vals
            # a ready-made mix stays "live" (worked out again each batch) unless the sliders were changed by hand
            self.ui["mix_preset"] = picked["name"] if picked["name"] and picked.get("w") in (None, vals) else None
            jobs._save("ui.json", self.ui)
            self._show_cat_mix()
            self._batch_summary()
            if hasattr(self, "_s_show_mix"):
                self._s_show_mix()
            win.destroy()
            if after:
                after()
        ttk.Button(br, text="Save mix", style="Accent.TButton", command=save).pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right", padx=6)

    def _pdf_pack(self):
        """Multi-page printable PDFs: worksheet packs and mandala coloring books."""
        from vsg import packs
        win = tk.Toplevel(self)
        win.title("Printable PDF pack")
        win.transient(self)
        win.resizable(False, False)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="📚 Printable PDF pack", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="One print-ready PDF with many matching pages, to sell as a pack (Etsy, Teachers Pay Teachers) or as "
                          "a book interior (KDP). A preview image of the pages is saved next to it for your listing.",
                  wraplength=460, style="Hint.TLabel").pack(anchor="w", pady=(4, 10))
        kind = tk.StringVar(value=self.ui.get("pack_kind", "alphabet"))
        for key, (name, what) in packs.PACKS.items():
            r = ttk.Frame(f)
            r.pack(fill="x", pady=1)
            ttk.Radiobutton(r, text=name, variable=kind, value=key).pack(side="left")
            ttk.Label(r, text=what, style="Hint.TLabel").pack(side="right")
        g = ttk.Frame(f)
        g.pack(fill="x", pady=(10, 0))
        ttk.Label(g, text="Pages").grid(row=0, column=0, sticky="w")
        pages = tk.IntVar(value=int(self.ui.get("pack_pages", 12)))
        ttk.Spinbox(g, from_=4, to=120, textvariable=pages, width=6).grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(g, text="(the alphabet pack always covers A to Z)", style="Hint.TLabel").grid(row=0, column=2, sticky="w")
        ttk.Label(g, text="Paper").grid(row=1, column=0, sticky="w", pady=(4, 0))
        paper = tk.StringVar(value=self.ui.get("pack_paper", "letter"))
        pr = ttk.Frame(g)
        pr.grid(row=1, column=1, columnspan=2, sticky="w", padx=8, pady=(4, 0))
        for key, (lab, _pt, _px) in packs.PAPER.items():
            ttk.Radiobutton(pr, text=lab, variable=paper, value=key).pack(side="left", padx=(0, 10))
        cover = tk.BooleanVar(value=True)
        belongs = tk.BooleanVar(value=True)
        backs = tk.BooleanVar(value=self.ui.get("pack_backs", True))
        ttk.Checkbutton(f, text="Cover page", variable=cover).pack(anchor="w", pady=(8, 0))
        ttk.Checkbutton(f, text="'This book belongs to' page", variable=belongs).pack(anchor="w")
        ttk.Checkbutton(f, text="Blank page behind each coloring page (one-sided, so markers don't bleed through)",
                        variable=backs).pack(anchor="w")
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(14, 0))

        def go():
            try:
                n = max(4, min(120, int(pages.get())))
            except (tk.TclError, ValueError):
                return
            k = kind.get()
            self.ui.update(pack_kind=k, pack_pages=n, pack_paper=paper.get(), pack_backs=backs.get())
            jobs._save("ui.json", self.ui)
            out = self.out.get().strip() or default_out()
            win.destroy()
            self._log(f"Making a {packs.PACKS[k][0].lower()} PDF ({n} pages)...")

            def work():
                pdf, png, total = packs.build(k, n, paper.get(), cover.get(), belongs.get(), backs.get(), out_root=out,
                                              progress=self._progress)
                return {"pdf": pdf, "png": png, "total": total}

            def done(res):
                self._log(f"Saved a {res['total']}-page PDF: {res['pdf']}  (listing preview: {os.path.basename(res['png'])})")
                if self.open_done.get():
                    self._open_path(os.path.dirname(res["pdf"]))
            self._run_bg_simple(work, done)
        ttk.Button(br, text="Make the PDF", style="Accent.TButton", command=go).pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="left")

    def _run_bg_simple(self, work, done):
        """Run work() in a thread and call done(result) on the UI thread."""
        import threading

        def run():
            try:
                res = work()
                self.after(0, lambda: done(res))
            except Exception as e:
                self.after(0, lambda e=e: self._log(f"Could not make it: {e}"))
        threading.Thread(target=run, daemon=True).start()

    def _holiday_pack(self):
        """One click: a batch for an upcoming holiday across the categories that suit it."""
        win = tk.Toplevel(self)
        win.title("Holiday packs")
        win.transient(self)
        win.resizable(False, False)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🗓 Holiday packs", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="Pick a holiday: the pack mixes cards, patterns, backgrounds, banners and more, all for that holiday. "
                          "Stock sites want seasonal designs 6 to 8 weeks early.", wraplength=440, style="Hint.TLabel").pack(anchor="w", pady=(4, 10))
        pick = tk.StringVar(value=next(iter(batch.HOLIDAY_PACKS)))
        for key, (name, when, cats) in batch.HOLIDAY_PACKS.items():
            r = ttk.Frame(f)
            r.pack(fill="x", pady=1)
            ttk.Radiobutton(r, text=name, variable=pick, value=key).pack(side="left")
            ttk.Label(r, text=when, style="Hint.TLabel").pack(side="right")
        n = tk.IntVar(value=int(self.ui.get("pack_n", 30)))
        row = ttk.Frame(f)
        row.pack(anchor="w", pady=(10, 0))
        ttk.Label(row, text="How many").pack(side="left")
        ttk.Spinbox(row, from_=5, to=500, textvariable=n, width=6).pack(side="left", padx=8)
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(14, 0))

        def go(review):
            try:
                k = max(1, int(n.get()))
            except (tk.TclError, ValueError):
                return
            self.ui["pack_n"] = k
            key = pick.get()
            name, _w, cats = batch.HOLIDAY_PACKS[key]
            win.destroy()
            s = self.settings()
            os.makedirs(s["out"], exist_ok=True)
            rp = params.RenderParams()
            self.pb["maximum"], self.pb["value"] = k, 0
            if review:
                self.cands = []
                self._draw_grid()
                self.nb.select(self.tab_review)
                self._log(f"Making {k} {name} candidates...")
                self._run_bg(lambda: batch.plan_mixed(k, s["mood"], key, None, s["dedupe"], s["out"], self._progress,
                                                      self.stop_flag.is_set, rp=rp, mix=True, cats=cats), "Making candidates...")
                self._pending_export = s
            else:
                self._log(f"Making a {name} pack of {k}...")
                self._run_bg(lambda: batch.run_mixed(k, s["mood"], s["fmt"], s["out"], s["embed"], None, self._progress,
                                                     self.stop_flag.is_set, s["dedupe"], key, s["sites"], rp, s["split_icons"],
                                                     False, s["formats"], True, cats), "Generating...")
        ttk.Button(br, text="⚡ Make and save now", command=lambda: go(False)).pack(side="right")
        ttk.Button(br, text="✅ Make, then let me pick", style="Accent.TButton", command=lambda: go(True)).pack(side="right", padx=6)
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="left")

    def _random_batch(self):
        """Everything random: categories, styles, sizes and aspect ratios, colors, holidays on some, mix it up."""
        win = tk.Toplevel(self)
        win.title("Totally random batch")
        win.transient(self)
        win.resizable(False, False)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🎲 Totally random batch", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="Every design gets a random category, style, size (landscape, square or portrait), colors and "
                          "mix-it-up settings; about a third get a random holiday. Your sites, folder and extra files apply.",
                  wraplength=420, style="Hint.TLabel").pack(anchor="w", pady=(4, 10))
        n = tk.IntVar(value=int(self.ui.get("random_n", 30)))
        hol = tk.BooleanVar(value=True)
        row = ttk.Frame(f)
        row.pack(anchor="w")
        ttk.Label(row, text="How many").pack(side="left")
        ttk.Spinbox(row, from_=1, to=1000, textvariable=n, width=7).pack(side="left", padx=8)
        ttk.Checkbutton(f, text="Holidays on some designs", variable=hol).pack(anchor="w", pady=(8, 0))
        use_mix = tk.BooleanVar(value=bool(self._cat_mix()))
        mrow = ttk.Frame(f)
        mrow.pack(anchor="w", pady=(4, 0))
        ttk.Checkbutton(mrow, text="Use my category mix", variable=use_mix).pack(side="left")
        mlbl = ttk.Label(f, text=self._mix_text(),
                         style="Hint.TLabel", wraplength=420)

        def edit_mix():
            self._edit_cat_mix(after=lambda: (mlbl.configure(text=self._mix_text()),
                                              use_mix.set(bool(self._cat_mix()))), parent=win)
        ttk.Button(mrow, text="⚖ Edit…", command=edit_mix).pack(side="left", padx=8)
        mlbl.pack(anchor="w")
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(14, 0))

        def go(review):
            try:
                k = max(1, int(n.get()))
            except (tk.TclError, ValueError):
                return
            self.ui["random_n"] = k
            win.destroy()
            s = self.settings()
            if not s["sites"]:
                messagebox.showinfo(APP_TITLE, "Tick at least one site under Sites & output.")
                return
            os.makedirs(s["out"], exist_ok=True)
            season = "some" if hol.get() else None
            rp = params.RenderParams()
            cats = self._cat_mix() if use_mix.get() else None
            self.pb["maximum"], self.pb["value"] = k, 0
            if review:
                self.cands = []
                self._draw_grid()
                self.nb.select(self.tab_review)
                self._log(f"Making {k} totally random candidates...")
                self._run_bg(lambda: batch.plan_mixed(k, "random", season, None, s["dedupe"], s["out"], self._progress,
                                                      self.stop_flag.is_set, rp=rp, mix=True, cats=cats, rand_size=True), "Making candidates...")
                self._pending_export = s
            else:
                self._log(f"Making a totally random batch of {k}...")
                self._run_bg(lambda: batch.run_mixed(k, "random", s["fmt"], s["out"], s["embed"], None, self._progress,
                                                     self.stop_flag.is_set, s["dedupe"], season, s["sites"], rp, s["split_icons"],
                                                     False, s["formats"], True, cats, True), "Generating...")
        ttk.Button(br, text="⚡ Generate now", style="Accent.TButton", command=lambda: go(False)).pack(side="right")
        ttk.Button(br, text="✅ Review first", command=lambda: go(True)).pack(side="right", padx=6)
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="left")

    def _export_kept(self):
        kept = [c for c in self.cands if c["keep"]]
        if not kept:
            messagebox.showinfo(APP_TITLE, "No candidates are marked to keep.")
            return
        s = self.settings()
        self.pb["maximum"], self.pb["value"] = len(kept), 0
        self._log(f"Exporting {len(kept)} designs for {', '.join(s['sites'])}...")
        self._run_bg(lambda: batch.export(kept, s["fmt"], s["out"], s["embed"], self._progress, self.stop_flag.is_set,
                                          s["dedupe"], s["sites"], s["split_icons"], s["swatches"], s["formats"]), "Exporting...")

    def _start(self):
        s = self.settings()
        if not self._check_ready(s):
            return
        os.makedirs(s["out"], exist_ok=True)
        self.pb["maximum"], self.pb["value"] = s["count"], 0
        self._log(f"Generating {s['count']} x {s['category']} for {', '.join(s['sites'])}...")
        self._run_bg(lambda: self._run_settings(s), "Generating...")

    def _run_settings(self, s):
        if s.get("random_cats"):
            return batch.run_mixed(s["count"], s["mood"], s["fmt"], s["out"], s["embed"], s["seed"], self._progress, self.stop_flag.is_set,
                                   s["dedupe"], s["season"], s["sites"], params.RenderParams.from_dict(s["params"]),
                                   s.get("split_icons", True), s.get("swatches", False), s.get("formats"), s.get("mix_it_up", False),
                                   cats=self._cat_mix(), rand_size=s.get("rand_size", False))
        return batch.run(s["category"], s["styles"], s["count"], s["W"], s["H"], s["mood"], s["fmt"], s["out"], s["embed"],
                         s["seed"], self._progress, self.stop_flag.is_set, s["dedupe"], s["season"], s["spread"],
                         s["sites"], s["params"], s.get("split_icons", True), s.get("swatches", False), s.get("formats"),
                         mix=s.get("mix_it_up", False), rand_size=s.get("rand_size", False))

    def _pick_today(self):
        start = self.last_folder if self.last_folder and os.path.isdir(self.last_folder) else self.out.get()
        folder = filedialog.askdirectory(title="Choose an exported batch folder", initialdir=start if os.path.isdir(start) else None)
        if not folder:
            return
        while folder and not os.path.isfile(os.path.join(folder, "metadata.json")) and os.path.dirname(folder) != folder:
            folder = os.path.dirname(folder)
        if not os.path.isfile(os.path.join(folder, "metadata.json")):
            messagebox.showerror(APP_TITLE, "That isn't a Vector Studio batch folder (no metadata.json).")
            return
        k = simpledialog.askinteger(APP_TITLE, "How many designs for today's upload?", initialvalue=20, minvalue=1, maxvalue=1000)
        if k:
            try:
                batch.pick_today(folder, k, self._progress)
            except Exception as e:
                messagebox.showerror(APP_TITLE, str(e))

    # ---------------------------------------------------------------- queue
    def _add_job(self):
        s = self.settings()
        if not s["styles"]:
            messagebox.showwarning(APP_TITLE, "Tick at least one style.")
            return
        self.job_list.append(jobs.new_job(s))
        jobs.save_queue(self.job_list)
        self._refresh_queue()
        self._log(f"Added to queue: {s['count']} x {s['category']}.")

    def _refresh_queue(self):
        self.qtree.delete(*self.qtree.get_children())
        if hasattr(self, "queue_empty"):
            self.queue_empty.show(not self.job_list)
        for j in self.job_list:
            d = jobs.describe(j["settings"])
            self.qtree.insert("", "end", iid=j["id"], values=(d["what"], d["styles"], d["season"], d["count"], d["size"],
                                                              d["sites"], j["status"]))

    def _sel_job(self):
        sel = self.qtree.selection()
        if not sel:
            return None, None
        i = next(i for i, j in enumerate(self.job_list) if j["id"] == sel[0])
        return i, self.job_list[i]

    def _move_job(self, d):
        i, j = self._sel_job()
        if j is None or not 0 <= i + d < len(self.job_list):
            return
        self.job_list[i], self.job_list[i + d] = self.job_list[i + d], self.job_list[i]
        jobs.save_queue(self.job_list)
        self._refresh_queue()
        self.qtree.selection_set(j["id"])

    def _dup_job(self):
        i, j = self._sel_job()
        if j:
            self.job_list.insert(i + 1, jobs.new_job(j["settings"]))
            jobs.save_queue(self.job_list)
            self._refresh_queue()

    def _load_job(self):
        i, j = self._sel_job()
        if j:
            self.apply_settings(j["settings"])
            self._log("Job settings loaded into the panels; change them and 'Add to queue' to save a new job.")

    def _remove_job(self):
        i, j = self._sel_job()
        if j and j["status"] != "running":
            self.job_list.pop(i)
            jobs.save_queue(self.job_list)
            self._refresh_queue()

    def _reset_jobs(self):
        for j in self.job_list:
            if j["status"] != "running":
                j["status"] = "waiting"
        jobs.save_queue(self.job_list)
        self._refresh_queue()

    def _clear_done(self):
        self.job_list = [j for j in self.job_list if not j["status"].startswith("done")]
        jobs.save_queue(self.job_list)
        self._refresh_queue()

    def _save_queue_file(self):
        p = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("Queue", "*.json")])
        if p:
            jobs.save_queue(self.job_list, p)

    def _load_queue_file(self):
        p = filedialog.askopenfilename(filetypes=[("Queue", "*.json")])
        if p:
            self.job_list += [jobs.new_job(j["settings"]) for j in jobs.load_queue(p)]
            jobs.save_queue(self.job_list)
            self._refresh_queue()

    def _run_queue(self):
        waiting = [j for j in self.job_list if j["status"] in ("waiting", "stopped") or j["status"].startswith("failed")]
        if not waiting:
            messagebox.showinfo(APP_TITLE, "No waiting jobs in the queue.")
            return
        self.queue_pause.clear()

        def work():
            for j in waiting:
                if self.queue_pause.is_set() or self.stop_flag.is_set():
                    break
                self.q.put((None, {"job": (j["id"], "running")}))
                try:
                    s = j["settings"]
                    self.q.put((f"Queue: {s['count']} x {s['category']}...", {"total": s["count"], "done": 0}))
                    out, recs = self._run_settings(s)
                    status = "stopped" if self.stop_flag.is_set() else f"done: {len(recs)} designs"
                    self.q.put((None, {"job": (j["id"], status, out or "")}))
                except Exception as e:
                    self.q.put((None, {"job": (j["id"], f"failed: {e}")}))
            self.q.put(("Queue finished." if not self.queue_pause.is_set() else "Queue paused.", {}))
        self.nb.select(self.tab_queue)
        self._run_bg(work, "Running queue...")

    # ---------------------------------------------------------------- upload
    def _refresh_upload(self):
        if getattr(self, "up_panel", None) and self.pages.current is self.tab_upload:      # (showing the page refreshes it)
            self.up_panel.refresh()

    def _save_login(self, s, u, p, h, st):
        try:
            uploader.save_login(s, u.get(), p.get(), h.get() if SITES.SITES[s].get("needs_host") else "")
            p.set("")
            st.configure(text="Saved (Vector Studio)")
            self._refresh_upload()
        except Exception as e:
            st.configure(text=f"Couldn't save: {e}")

    def _test_login(self, s, st):
        st.configure(text="Testing...")

        def work():
            try:
                msg = uploader.test_login(uploader.load_logins()[s], self.enc_only.get())
            except Exception as e:
                msg = f"Failed: {e}"
            self.q.put((None, {"login_test": (st, msg)}))
        threading.Thread(target=work, daemon=True).start()

    # ================================================================ polling + display
    def _poll(self):
        new_cands = False
        last_prev = None
        try:
            while True:
                msg, kw = self.q.get_nowait()
                if "btile" in kw:
                    self._b_got(*kw["btile"])
                    continue
                if "blob_at" in kw:
                    self._blob_menu(*kw["blob_at"])
                if "sprev" in kw:
                    self._simple_got(*kw["sprev"])
                if "smotion" in kw:
                    self._simple_motion_got(*kw["smotion"])
                    continue
                if "call" in kw:                            # something to do on this thread
                    kw["call"]()
                    continue
                if "pf_done" in kw:
                    self._pf_fill()
                    self._pf_ready_soon()
                    continue
                if "pick_add" in kw:
                    self._simple_pick_add(kw["pick_add"])
                    continue
                if "pick_done" in kw:
                    self.s_status.configure(text=msg or "")
                    self._log(msg or "")
                    continue
                if "prev" in kw:
                    gen, img, meta, info, seed, n, style, s = kw["prev"]
                    if gen == self._prev_gen:
                        self.mode = "single"
                        self.cur = (style, seed, s["params"].get("color_seed") or seed)
                        self._show(img)
                        self._show_meta(meta, f"{style} · {info['palette']} · seed {seed} · {n} shapes")
                        self._add_history(img, meta, info, style, seed, s)
                    continue
                if "var" in kw:
                    gen, img, meta, info, seed, n, style, s = kw["var"]
                    if gen == self._prev_gen and self.mode == "grid":
                        self.var_cells.append((img, meta, info, seed, n, style, s))
                        self._add_history(img, meta, info, style, seed, s)
                        self._draw_variations()
                        if len(self.var_cells) == 6:
                            self.status.configure(text="6 variations ready - click one to pick it.")
                    continue
                if "vstatus" in kw:                         # a progress line that updates in place (not logged)
                    self.status.configure(text=kw["vstatus"][:110])
                    self.s_status.configure(text=kw["vstatus"][:120])
                    if "total" in kw:
                        self.pb["maximum"] = self.s_pb["maximum"] = kw["total"]
                    if "done" in kw:
                        self.pb["value"] = self.s_pb["value"] = kw["done"]
                    continue
                if "update" in kw:
                    self._handle_update(kw["update"], kw.get("silent"))
                    continue
                if "update_error" in kw:
                    messagebox.showerror(APP_TITLE, "Update check failed:\n" + kw["update_error"])
                    continue
                if kw.get("updated"):
                    updater.restart()
                    self.destroy()
                    return
                if "login_test" in kw:
                    st, m = kw["login_test"]
                    st.configure(text=m)
                    continue
                if "job" in kw:
                    jid, status, *rest = kw["job"]
                    for j in self.job_list:
                        if j["id"] == jid:
                            j["status"] = status
                            if rest and rest[0]:
                                j["folder"] = rest[0]
                    jobs.save_queue(self.job_list)
                    self._refresh_queue()
                    continue
                if kw.get("finished"):
                    self._busy(False)
                    self._simple_done()
                    self._videos_next()
                    continue
                if "candidate" in kw:
                    kw["candidate"]["keep"] = self.pick_mode.get() != "keep"
                    self.cands.append(kw["candidate"])
                    new_cands = True
                elif msg:
                    self._log(msg)
                    self.status.configure(text=msg.splitlines()[0][:110])
                    if self._s_saving and msg.startswith("ERROR"):
                        self._s_err = msg
                    if self._s_saving and not msg.startswith("ERROR"):
                        self.s_status.configure(text=msg.splitlines()[0][:90])
                if "total" in kw:
                    self.pb["maximum"] = self.s_pb["maximum"] = kw["total"]
                if "done" in kw:
                    self.pb["value"] = self.s_pb["value"] = kw["done"]
                if "preview" in kw:
                    last_prev = (kw["preview"], kw.get("meta"))
                if "folder" in kw:
                    if self.open_done.get() and kw["folder"] and os.path.isdir(kw["folder"]):
                        self._open_path(kw["folder"])
                    self.last_folder = kw["folder"]
                    self.up_folder.set(kw["folder"])
                    self.ui["last_folder"] = kw["folder"]
                    jobs._save("ui.json", self.ui)
                    self._refresh_upload()
        except queue.Empty:
            pass
        if new_cands:
            self._grid_add_new()
        if last_prev:
            self._show(last_prev[0])
            if last_prev[1]:
                self._show_meta(last_prev[1], "Last exported")
        self.after(40, self._poll)

    def _show(self, img):
        if img is None:
            return
        self._last_img = img
        cw, ch = max(50, self.canvas.winfo_width()), max(50, self.canvas.winfo_height())
        self._photo = fit_photo(img, cw - 24, ch - 24)
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, image=self._photo)

    def _show_meta(self, meta, header):
        self.meta_txt.delete("1.0", "end")
        self.meta_txt.insert("end", f"{header}\nTitle: {meta['title']}\nAdobe title: {SITES.adobe_title(meta.get('adobe_title') or meta['title'])}\n"
                                    f"Keywords ({len(meta['keywords'])}): {', '.join(meta['keywords'])}")

    def _cols(self):
        return max(1, (self.grid_cv.winfo_width() - 10) // (TILE + 10))

    def _draw_grid_soon(self):
        if getattr(self, "_grid_after", None):
            self.after_cancel(self._grid_after)
        self._grid_after = self.after(60, self._grid_add_new)

    def _draw_grid(self):
        """Redraw every tile (after a resize or a mode change). Clicks and new designs only redraw what changed."""
        self._grid_after = None
        cv = self.grid_cv
        cv.delete("all")
        if hasattr(self, "review_empty"):
            self.review_empty.show(not getattr(self, "cands", None))
        self._grid_cols = self._cols()
        self._grid_n = 0
        self._grid_add_new()

    def _grid_add_new(self):
        """Draw the tiles that are not on the grid yet (new designs arriving during a batch)."""
        if getattr(self, "_grid_cols", None) != self._cols() or getattr(self, "_grid_n", 0) > len(self.cands):
            return self._draw_grid()
        for i in range(self._grid_n, len(self.cands)):
            self._draw_tile(i)
        self._grid_n = len(self.cands)
        cols = self._grid_cols
        rows = (len(self.cands) + cols - 1) // cols
        self.grid_cv.configure(scrollregion=(0, 0, cols * (TILE + 10) + 10, rows * (TILE + 10) + 10))
        self._grid_status()

    def _grid_status(self):
        kept = sum(c["keep"] for c in self.cands)
        if self.cands:
            how = "Click the ones you want" if self.pick_mode.get() == "keep" else "Click the ones to throw out"
            self.kept_lbl.configure(text=f"Keeping {kept} of {len(self.cands)}. {how} · double-click: inspect · right-click: edit metadata.")
        busy = self.worker and self.worker.is_alive()
        self.export_btn["state"] = "normal" if kept and not busy else "disabled"
        self.export_btn.configure(text=f"Export kept ({kept})" if self.cands else "Export kept")

    def _draw_tile(self, i):
        cv = self.grid_cv
        tag = f"t{i}"
        cv.delete(tag)
        c = self.cands[i]
        cols = self._grid_cols
        x, y = 10 + (i % cols) * (TILE + 10), 10 + (i // cols) * (TILE + 10)
        ph = c.get("_tile_ph")                 # made once per candidate, not on every redraw
        if ph is None:
            im = c["thumb"].copy()
            im.thumbnail((TILE - 12, TILE - 12), Image.BILINEAR)
            ph = c["_tile_ph"] = ImageTk.PhotoImage(im)
        choose = self.pick_mode.get() == "keep"
        if choose and not c["keep"]:                # picking keepers: unpicked tiles are just dimmed, not crossed out
            dim = c.get("_tile_dim")
            if dim is None:
                from PIL import ImageEnhance
                im = c["thumb"].copy().convert("RGB")
                im.thumbnail((TILE - 12, TILE - 12), Image.BILINEAR)
                dim = c["_tile_dim"] = ImageTk.PhotoImage(ImageEnhance.Brightness(im).enhance(0.45))
            cv.create_rectangle(x, y, x + TILE, y + TILE, outline="#555555", width=2, fill="#2b2b2b", tags=tag)
            cv.create_image(x + TILE // 2, y + TILE // 2, image=dim, tags=tag)
        else:
            col = KEEP if c["keep"] else DROP
            cv.create_rectangle(x, y, x + TILE, y + TILE, outline=col, width=4, fill="#2b2b2b", tags=tag)
            cv.create_image(x + TILE // 2, y + TILE // 2, image=ph, tags=tag)
        if c["keep"] and choose:
            cv.create_oval(x + 8, y + 8, x + 34, y + 34, fill=KEEP, outline="white", width=2, tags=tag)
            cv.create_text(x + 21, y + 21, text="✓", fill="white", font=("Segoe UI", 12, "bold"), tags=tag)
        if not c["keep"] and not choose:
            cv.create_line(x + 8, y + 8, x + TILE - 8, y + TILE - 8, fill=DROP, width=3, tags=tag)
            cv.create_line(x + TILE - 8, y + 8, x + 8, y + TILE - 8, fill=DROP, width=3, tags=tag)
        cv.create_rectangle(x + 5, y + TILE - 23, x + 12 + 7 * len(c["style"]), y + TILE - 5, fill="#000000", outline="", tags=tag)
        cv.create_text(x + 9, y + TILE - 8, anchor="sw", text=c["style"], fill="white", font=("Segoe UI", 8, "bold"), tags=tag)
        if c.get("meta_override"):
            cv.create_text(x + TILE - 8, y + 8, anchor="ne", text="✎", fill="#f5a524", font=("Segoe UI", 12, "bold"), tags=tag)

    def _grid_update(self, i):
        """Redraw one tile after a click."""
        if getattr(self, "_grid_cols", None) != self._cols() or i >= getattr(self, "_grid_n", 0):
            return self._draw_grid()
        self._draw_tile(i)
        self._grid_status()

    def _hit(self, e):
        x, y = self.grid_cv.canvasx(e.x), self.grid_cv.canvasy(e.y)
        cols = self._cols()
        cx, cy = int((x - 10) // (TILE + 10)), int((y - 10) // (TILE + 10))
        if cx < 0 or cx >= cols or cy < 0:
            return None
        i = cy * cols + cx
        return i if i < len(self.cands) else None

    def _grid_click(self, e):
        i = self._hit(e)
        if i is not None:
            self.cands[i]["keep"] = not self.cands[i]["keep"]
            self._grid_update(i)

    def _grid_inspect(self, e):
        i = self._hit(e)
        if i is None:
            return
        self.cands[i]["keep"] = not self.cands[i]["keep"]          # undo the single click that came first
        self._grid_update(i)
        c = self.cands[i]
        kind, mod = batch.CATEGORIES[c["category"]]
        self.status.configure(text=f"Opening candidate {i + 1}…")

        def work():                                                 # render off the main thread so the window stays responsive
            try:
                doc, info, meta = batch.make_one(mod, c["style"], c["seed"], c["W"], c["H"], c["mood"], c["season"], c.get("params"))
                img = render(doc, 1400)
            except Exception as e:
                return self.after(0, lambda e=e: self._log(f"Could not open it: {e}"))

            def done():
                self.nb.select(self.tab_preview)
                self.mode = "single"
                self._show(img)
                self._show_meta(meta, f"Candidate {i + 1} · {c['style']} · {c['palette']} · seed {c['seed']}")
                self.status.configure(text="Ready")
            self.after(0, done)
        threading.Thread(target=work, daemon=True).start()

    def _grid_meta(self, e):
        i = self._hit(e)
        if i is None:
            return
        c = self.cands[i]
        base = dict(c.get("meta") or {}, **(c.get("meta_override") or {}))

        def save(m):
            c["meta_override"] = m
            self._grid_update(i)
        self._meta_editor(base, save)

    def _pick_mode_changed(self):
        mode = self.pick_mode.get()
        self.ui["pick_mode"] = mode
        try:
            jobs._save("ui.json", self.ui)
        except OSError:
            pass
        if self.cands and not (self.worker and self.worker.is_alive()):
            # switching in the middle of a review: start the current batch over in the new way
            if all(c["keep"] for c in self.cands) or not any(c["keep"] for c in self.cands):
                for c in self.cands:
                    c["keep"] = mode != "keep"
        if hasattr(self, "grid_cv"):
            self._draw_grid()

    def _set_all(self, keep):
        for c in self.cands:
            c["keep"] = keep
        self._draw_grid()

    def _toggle_log(self):
        if self.log_frame.winfo_ismapped():
            self.log_frame.pack_forget()
            self.log_btn.configure(text="Show log")
        else:
            self.log_frame.pack(side="bottom", fill="x", pady=(0, 4), before=self.body)
            self.log_btn.configure(text="Hide log")

    def _ratings_export(self):
        from vsg import ratings
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=f"vector-studio-ratings-{datetime.date.today()}.csv",
                                            filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            n = ratings.export_csv(path)
        except OSError as e:
            messagebox.showerror("Export ratings", str(e))
            return
        self._log(f"Exported {n} ratings to {path}")

    def _ratings_copy(self):
        from vsg import ratings
        text = ratings.summary()
        self.clipboard_clear()
        self.clipboard_append(text)
        self._log("Copied the ratings summary - paste it into the chat.")

    def _ratings_undo(self):
        from vsg import ratings
        r = ratings.undo_last()
        self._log(f"Removed rating: {r['rating']} {r['category']} / {r['style']} seed {r['seed']}" if r else "No ratings to undo.")
        if hasattr(self, "_simple_rate_count"):
            self._simple_rate_count()

    def _ratings_clear(self):
        from vsg import ratings
        if not messagebox.askyesno("Clear ratings", "Delete all saved ratings? Export them first if you still need them."):
            return
        ratings.clear()
        self._log("Cleared all ratings.")
        if hasattr(self, "_simple_rate_count"):
            self._simple_rate_count()

    LOG_LINES = 1500

    def _log(self, msg):
        """Add a line to the log. Lines arriving close together are written in one go, and the log keeps only the
        last LOG_LINES lines (a very long text box makes Tk slow)."""
        if threading.current_thread() is not threading.main_thread():
            self.q.put((msg, {}))                    # from a background thread: let the window's own loop write it
            return
        buf = getattr(self, "_log_buf", None)
        if buf is None:
            buf = self._log_buf = []
        buf.append(msg)
        if not getattr(self, "_log_after", None):
            self._log_after = self.after(30, self._log_flush)

    def _log_flush(self):
        self._log_after = None
        buf, self._log_buf = self._log_buf, []
        if not buf:
            return
        self.log.insert("end", "\n".join(buf) + "\n")
        n = int(self.log.index("end-1c").split(".")[0])
        if n > self.LOG_LINES + 200:
            self.log.delete("1.0", f"{n - self.LOG_LINES}.0")
        self.log.see("end")

    def _browse(self):
        d = filedialog.askdirectory(initialdir=self.out.get() if os.path.isdir(self.out.get()) else None)
        if d:
            self.out.set(d)
            self.ui["out"] = d
            jobs._save("ui.json", self.ui)

    def _open_folder(self):
        path = self.last_folder or self.out.get()
        os.makedirs(path, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def _find_style(self):
        """Search every style by name, with pictures; picking one opens it on the Batch page, ticked and previewed."""
        from style_finder import StyleFinder
        if getattr(self, "_finder", None) is not None and self._finder.winfo_exists():
            self._finder.lift()
            return
        self._finder = StyleFinder(self, self._use_style)

    def _use_style(self, cat, key):
        try:
            if self.random_cats.get():
                self.random_cats.set(False)
                self._what_mode()
            self.cat.set(cat)
            self._on_category()
            for k, v in self.style_vars.items():
                v.set(k == key)
            if not self._styles_open:
                self._toggle_styles()
            self._go("Batch")
            self._batch_summary()
            self._preview()
        except Exception as e:
            messagebox.showinfo(APP_TITLE, f"Couldn't open that style: {e}")

    def _close(self):
        try:
            from style_finder import remember_seen
            remember_seen(self.ui)                 # next time, "New lately" shows only styles added after today
            jobs._save("ui.json", self.ui)
        except Exception:
            pass
        up = getattr(self, "up_panel", None)
        busy = (self.worker and self.worker.is_alive()) or bool(up and up.uploader_running()) or self.al_panel.busy() or \
            bool(getattr(self, "_up_win_panel", None) and self._up_win_panel.uploader_running()) or \
            _browser_link_busy()
        if busy and not messagebox.askyesno(APP_TITLE, "A job or upload is still running. Quit anyway?"):
            return
        for p in (up, getattr(self, "_up_win_panel", None)):
            if p and p.uploader:
                p.uploader.stop()
        try:
            from vsg import bridge
            bridge.stop()
        except Exception:
            pass
        self.ui["auto_preview"] = self.auto_prev.get()
        self.ui["out"] = self.out.get()
        jobs._save("ui.json", self.ui)
        self._kept_write()                         # kept designs are remembered; everything else on the wall is not
        self.b_gen += 1
        self.destroy()

    # ================================================================ updates
    def _check_updates(self, silent=False):
        def work():
            try:
                info = updater.check()
            except Exception as e:
                if not silent:
                    self.q.put((None, {"update_error": str(e)}))
                return
            self.q.put((None, {"update": info, "silent": silent}))
        threading.Thread(target=work, daemon=True).start()

    def _handle_update(self, info, silent):
        if not info["available"]:
            if not silent:
                extra = ("\n\nNo release has been published on GitHub yet; publish one (Releases › Draft a new release) "
                         "and installed copies will offer it.") if info.get("none_published") else ""
                messagebox.showinfo(APP_TITLE, f"You're on the latest version ({__version__}).{extra}")
            return
        self.banner.configure(text=f"New version {info['latest']} is out")
        self.upd_btn.configure(text=f"⬆ Update to {info['latest']}", style="Accent.TButton")
        if not self.upd_btn.winfo_ismapped():
            self.upd_btn.pack(side="right", padx=6, before=self._upd_before)
        if silent:
            return
        notes = (info["notes"] or "").strip()[:800]
        if not messagebox.askyesno(APP_TITLE, f"Version {info['latest']} is available (you have {__version__}).\n\n{notes}\n\n"
                                              "Download and install it now? The app will restart."):
            return
        if self.worker and self.worker.is_alive():
            messagebox.showwarning(APP_TITLE, "Wait for the current job to finish first.")
            return

        def work():
            try:
                updater.apply(info, log=lambda m: self.q.put((m, {})))
                updater.install_requirements(log=lambda m: self.q.put((m, {})))
                self.q.put((None, {"updated": True}))
            except Exception as e:
                self.q.put((None, {"update_error": str(e)}))
        threading.Thread(target=work, daemon=True).start()


if __name__ == "__main__":
    import multiprocessing
    # the splash picture is already up by now; the drawing processes this app starts re-run its exe, and must not
    # each show it again
    os.environ["PYINSTALLER_SUPPRESS_SPLASH_SCREEN"] = "1"
    multiprocessing.freeze_support()          # the packaged app starts its background drawing processes through itself
    app_ = App()

    def _close_splash():
        """The packaged app shows a splash picture the moment it is opened, while it unpacks itself (it is one big
        file); close it as soon as the window is up. Running from source there is no splash, and nothing to do."""
        try:
            import pyi_splash
            pyi_splash.close()
        except Exception:
            pass
    app_.after(50, _close_splash)
    app_.mainloop()
    try:
        from vsg import prefetch
        prefetch.shutdown()
    except Exception:
        pass
