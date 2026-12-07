"""Vector Studio - Adobe Stock vector generator (Windows desktop app).

Generates Adobe Stock-ready vector files (EPS or SVG) for abstract backgrounds,
seamless patterns, icon sets and badges/frames/dividers, with seasonal packs,
a keep/reject review grid, variety controls, titles, keywords, an Adobe Stock
CSV, a compliance report and a daily-upload picker.
"""
import datetime
import os
import queue
import random
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

from PIL import ImageTk

from vsg import batch, palettes, updater, seasons
from vsg.export import render
from vsg.version import __version__

APP_TITLE = f"Vector Studio {__version__} - Adobe Stock vector generator"
NO_SEASON = "None (evergreen)"
SEASON_LABELS = {s["label"]: k for k, s in seasons.SEASONS.items()}
TILE = 190
KEEP, DROP = "#22a35a", "#c0392b"


def default_out():
    base = os.path.join(os.path.expanduser("~"), "Pictures")
    if not os.path.isdir(base):
        base = os.path.expanduser("~")
    return os.path.join(base, "VectorStudio")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1320x900")
        self.minsize(1100, 720)
        try:
            ttk.Style().theme_use("vista" if sys.platform == "win32" else "clam")
        except tk.TclError:
            pass
        self.q = queue.Queue()
        self.worker = None
        self.stop_flag = threading.Event()
        self.last_folder = None
        self._photo = None
        self._last_img = None
        self.cands = []
        self._tile_photos = []

        self.cat = tk.StringVar(value=list(batch.CATEGORIES)[0])
        self.size = tk.StringVar()
        self.mood = tk.StringVar(value="random")
        self.season = tk.StringVar(value=NO_SEASON)
        self.fmt = tk.StringVar(value="eps")
        self.count = tk.IntVar(value=30)
        self.embed = tk.BooleanVar(value=True)
        self.dedupe = tk.BooleanVar(value=True)
        self.spread = tk.BooleanVar(value=True)
        self.out = tk.StringVar(value=default_out())
        self.style_vars = {}

        self._build()
        self._on_category()
        self.after(100, self._poll)
        self.after(1500, lambda: self._check_updates(silent=True))

    # ------------------------------------------------------------ layout
    def _build(self):
        left = ttk.Frame(self, padding=10)
        left.pack(side="left", fill="y")
        right = ttk.Frame(self, padding=(0, 6, 10, 10))
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="What to make", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        cb = ttk.Combobox(left, textvariable=self.cat, values=list(batch.CATEGORIES), state="readonly", width=36)
        cb.pack(anchor="w", pady=(2, 6))
        cb.bind("<<ComboboxSelected>>", lambda e: self._on_category())

        self.styles_box = ttk.LabelFrame(left, text="Styles", padding=6)
        self.styles_box.pack(fill="x", pady=(0, 6))

        g = ttk.Frame(left)
        g.pack(fill="x")
        ttk.Label(g, text="Season").grid(row=0, column=0, sticky="w")
        scb = ttk.Combobox(g, textvariable=self.season, values=[NO_SEASON] + list(SEASON_LABELS), state="readonly", width=24)
        scb.grid(row=0, column=1, sticky="w", padx=6, pady=2)
        scb.bind("<<ComboboxSelected>>", lambda e: self._on_season())
        ttk.Label(g, text="Palette mood").grid(row=1, column=0, sticky="w")
        ttk.Combobox(g, textvariable=self.mood, values=palettes.MOODS, state="readonly", width=24).grid(row=1, column=1, sticky="w", padx=6, pady=2)
        ttk.Label(g, text="Size").grid(row=2, column=0, sticky="w")
        self.size_cb = ttk.Combobox(g, textvariable=self.size, state="readonly", width=24)
        self.size_cb.grid(row=2, column=1, sticky="w", padx=6, pady=2)
        ttk.Label(g, text="How many").grid(row=3, column=0, sticky="w")
        ttk.Spinbox(g, from_=1, to=500, textvariable=self.count, width=6).grid(row=3, column=1, sticky="w", padx=6, pady=2)

        month = datetime.date.today().month
        self.cal = ttk.Label(left, text=seasons.calendar_hint(month), wraplength=290, foreground="#a05a00", cursor="hand2")
        self.cal.pack(anchor="w", pady=(4, 6))
        self.cal.bind("<Button-1>", lambda e: self._use_calendar())

        f = ttk.LabelFrame(left, text="Options", padding=6)
        f.pack(fill="x", pady=(0, 6))
        fr = ttk.Frame(f)
        fr.pack(anchor="w")
        ttk.Radiobutton(fr, text="EPS 10", variable=self.fmt, value="eps").pack(side="left")
        ttk.Radiobutton(fr, text="SVG", variable=self.fmt, value="svg").pack(side="left", padx=8)
        ttk.Checkbutton(f, text="Embed title + keywords in files", variable=self.embed).pack(anchor="w")
        ttk.Checkbutton(f, text="Spread styles and palettes evenly", variable=self.spread).pack(anchor="w")
        ttk.Checkbutton(f, text="Skip near-duplicates (incl. past batches)", variable=self.dedupe).pack(anchor="w")

        ttk.Label(left, text="Output folder").pack(anchor="w")
        orow = ttk.Frame(left)
        orow.pack(fill="x", pady=(2, 8))
        ttk.Entry(orow, textvariable=self.out, width=30).pack(side="left", fill="x", expand=True)
        ttk.Button(orow, text="Browse", command=self._browse).pack(side="left", padx=(4, 0))

        b = ttk.Frame(left)
        b.pack(fill="x")
        b.columnconfigure((0, 1), weight=1)
        ttk.Button(b, text="Preview one", command=self._preview).grid(row=0, column=0, sticky="ew", padx=1, pady=1)
        self.review_btn = ttk.Button(b, text="Make candidates to review", command=self._make_candidates)
        self.review_btn.grid(row=0, column=1, sticky="ew", padx=1, pady=1)
        self.export_btn = ttk.Button(b, text="Export kept", command=self._export_kept, state="disabled")
        self.export_btn.grid(row=1, column=0, sticky="ew", padx=1, pady=1)
        self.gen_btn = ttk.Button(b, text="Generate batch (no review)", command=self._start)
        self.gen_btn.grid(row=1, column=1, sticky="ew", padx=1, pady=1)
        ttk.Button(b, text="Pick today's upload...", command=self._pick_today).grid(row=2, column=0, sticky="ew", padx=1, pady=1)
        self.stop_btn = ttk.Button(b, text="Stop", command=self.stop_flag.set, state="disabled")
        self.stop_btn.grid(row=2, column=1, sticky="ew", padx=1, pady=1)
        ttk.Button(b, text="Open output folder", command=self._open_folder).grid(row=3, column=0, sticky="ew", padx=1, pady=1)
        self.upd_btn = ttk.Button(b, text="Check for updates", command=self._check_updates)
        self.upd_btn.grid(row=3, column=1, sticky="ew", padx=1, pady=1)
        self.pb = ttk.Progressbar(left, mode="determinate")
        self.pb.pack(fill="x", pady=(8, 0))
        ttk.Label(left, wraplength=300, foreground="#555", justify="left", text=(
            "Upload only the files in 'upload' (or today's pick), then load the CSV on the Contributor portal. "
            "Flat RGB vectors, 15-65 MP at (0,0), under 45 MB, no text, logos or brands.")).pack(anchor="w", pady=(8, 0))

        self.banner = ttk.Label(right, text="", foreground="#0a5", cursor="hand2", font=("Segoe UI", 10, "bold"))
        self.banner.pack(fill="x")
        self.banner.bind("<Button-1>", lambda e: self._check_updates())

        self.nb = ttk.Notebook(right)
        self.nb.pack(fill="both", expand=True)
        pv = ttk.Frame(self.nb)
        self.nb.add(pv, text="Preview")
        self.canvas = tk.Canvas(pv, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self._show(self._last_img))

        rv = ttk.Frame(self.nb)
        self.nb.add(rv, text="Review")
        bar = ttk.Frame(rv)
        bar.pack(fill="x", pady=4)
        self.kept_lbl = ttk.Label(bar, text="No candidates yet. Click a tile to keep/reject, double-click to inspect.")
        self.kept_lbl.pack(side="left", padx=4)
        ttk.Button(bar, text="Reject all", command=lambda: self._set_all(False)).pack(side="right", padx=2)
        ttk.Button(bar, text="Keep all", command=lambda: self._set_all(True)).pack(side="right", padx=2)
        holder = ttk.Frame(rv)
        holder.pack(fill="both", expand=True)
        self.grid_cv = tk.Canvas(holder, bg="#1f1f1f", highlightthickness=0)
        sb = ttk.Scrollbar(holder, orient="vertical", command=self.grid_cv.yview)
        self.grid_cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.grid_cv.pack(side="left", fill="both", expand=True)
        self.grid_cv.bind("<Configure>", lambda e: self._draw_grid())
        self.grid_cv.bind("<Button-1>", self._grid_click)
        self.grid_cv.bind("<Double-Button-1>", self._grid_inspect)
        self.grid_cv.bind_all("<MouseWheel>", lambda e: self.grid_cv.yview_scroll(int(-e.delta / 120), "units"))
        self.grid_cv.bind_all("<Button-4>", lambda e: self.grid_cv.yview_scroll(-3, "units"))
        self.grid_cv.bind_all("<Button-5>", lambda e: self.grid_cv.yview_scroll(3, "units"))

        meta = ttk.Frame(right)
        meta.pack(fill="x", pady=(6, 0))
        self.meta_txt = tk.Text(meta, height=6, wrap="word", font=("Segoe UI", 9))
        self.meta_txt.pack(fill="x")
        self.log = tk.Text(right, height=7, wrap="none", font=("Consolas", 9), bg="#f6f6f6")
        self.log.pack(fill="x", pady=(6, 0))

    def _on_category(self):
        kind, mod = batch.CATEGORIES[self.cat.get()]
        for w in self.styles_box.winfo_children():
            w.destroy()
        self.style_vars = {}
        for i, (key, label) in enumerate(mod.STYLES.items()):
            v = tk.BooleanVar(value=key != "festive" or self.season.get() != NO_SEASON)
            self.style_vars[key] = v
            ttk.Checkbutton(self.styles_box, text=label, variable=v).grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 10))
        names = [s[0] for s in batch.SIZES[kind]]
        self.size_cb["values"] = names
        self.size.set(names[0])

    def _on_season(self):
        if "festive" in self.style_vars:
            self.style_vars["festive"].set(self.season.get() != NO_SEASON)

    def _use_calendar(self):
        keys = seasons.make_now(datetime.date.today().month)
        if keys:
            self.season.set(seasons.SEASONS[keys[0]]["label"])
            self._on_season()
            self._log(f"Season set to {self.season.get()} (from the make-ahead calendar). Pick another from the Season list if you like.")

    def _season_key(self):
        return SEASON_LABELS.get(self.season.get())

    def _selected(self):
        kind, mod = batch.CATEGORIES[self.cat.get()]
        styles = [k for k, v in self.style_vars.items() if v.get()]
        if not styles:
            messagebox.showwarning(APP_TITLE, "Tick at least one style.")
            return None
        label = self.size.get()
        W, H = next((w, h) for n, w, h in batch.SIZES[kind] if n == label)
        try:
            n = max(1, int(self.count.get()))
        except (tk.TclError, ValueError):
            n = 10
        return kind, mod, styles, W, H, n

    def _busy(self, on):
        st = "disabled" if on else "normal"
        for btn in (self.gen_btn, self.review_btn):
            btn["state"] = st
        self.export_btn["state"] = "disabled" if on or not self.cands else "normal"
        self.stop_btn["state"] = "normal" if on else "disabled"

    def _run_bg(self, fn):
        if self.worker and self.worker.is_alive():
            return
        self.stop_flag.clear()
        self._busy(True)

        def work():
            try:
                fn()
            except Exception as e:
                self.q.put((f"ERROR: {e}", {}))
            self.q.put((None, {"finished": True}))
        self.worker = threading.Thread(target=work, daemon=True)
        self.worker.start()

    def _progress(self, msg, **kw):
        self.q.put((msg, kw))

    # ------------------------------------------------------------ actions
    def _browse(self):
        d = filedialog.askdirectory(initialdir=self.out.get() if os.path.isdir(self.out.get()) else None)
        if d:
            self.out.set(d)

    def _preview(self):
        sel = self._selected()
        if not sel:
            return
        kind, mod, styles, W, H, _ = sel
        seed = random.randrange(10 ** 6, 10 ** 7)
        doc, info, meta = batch.make_one(mod, random.choice(styles), seed, W, H, self.mood.get(), self._season_key())
        self.nb.select(0)
        self._show(render(doc, 1400))
        self._show_meta(meta, f"Preview  (seed {seed}, {info['style']}, {info['palette']}, {W}x{H} px = {W * H / 1e6:.1f} MP)")

    def _make_candidates(self):
        sel = self._selected()
        if not sel:
            return
        kind, mod, styles, W, H, n = sel
        out = self.out.get().strip() or default_out()
        os.makedirs(out, exist_ok=True)
        self.cands = []
        self._draw_grid()
        self.nb.select(1)
        self.pb["maximum"], self.pb["value"] = n, 0
        self._log(f"Making {n} candidates: {self.cat.get()}, season {self.season.get()}, {W}x{H} px ...")
        cat, mood, season, spread, dedupe = self.cat.get(), self.mood.get(), self._season_key(), self.spread.get(), self.dedupe.get()
        self._run_bg(lambda: batch.plan(cat, styles, n, W, H, mood, season, None, spread, dedupe, out,
                                         self._progress, self.stop_flag.is_set))

    def _export_kept(self):
        kept = [c for c in self.cands if c["keep"]]
        if not kept:
            messagebox.showinfo(APP_TITLE, "No candidates are marked to keep.")
            return
        out = self.out.get().strip() or default_out()
        self.pb["maximum"], self.pb["value"] = len(kept), 0
        self._log(f"Exporting {len(kept)} kept designs as {self.fmt.get().upper()} ...")
        fmt, embed, dedupe = self.fmt.get(), self.embed.get(), self.dedupe.get()
        self._run_bg(lambda: batch.export(kept, fmt, out, embed, self._progress, self.stop_flag.is_set, dedupe))

    def _start(self):
        sel = self._selected()
        if not sel:
            return
        kind, mod, styles, W, H, n = sel
        out = self.out.get().strip() or default_out()
        os.makedirs(out, exist_ok=True)
        self.pb["maximum"], self.pb["value"] = n, 0
        self._log(f"Generating {n} x {self.cat.get()} (season {self.season.get()}) at {W}x{H} px as {self.fmt.get().upper()} ...")
        cat, mood, season, spread, dedupe = self.cat.get(), self.mood.get(), self._season_key(), self.spread.get(), self.dedupe.get()
        fmt, embed = self.fmt.get(), self.embed.get()
        self._run_bg(lambda: batch.run(cat, styles, n, W, H, mood, fmt, out, embed, None, self._progress,
                                       self.stop_flag.is_set, dedupe, season, spread))

    def _pick_today(self):
        start = self.last_folder if self.last_folder and os.path.isfile(os.path.join(self.last_folder, "metadata.json")) else self.out.get()
        folder = filedialog.askdirectory(title="Choose an exported batch folder", initialdir=start if os.path.isdir(start) else None)
        if not folder:
            return
        if not os.path.isfile(os.path.join(folder, "metadata.json")):
            if os.path.isfile(os.path.join(os.path.dirname(folder), "metadata.json")):
                folder = os.path.dirname(folder)
            else:
                messagebox.showerror(APP_TITLE, "That folder isn't a Vector Studio batch (no metadata.json).")
                return
        k = simpledialog.askinteger(APP_TITLE, "How many files for today's upload?", initialvalue=20, minvalue=1, maxvalue=500)
        if not k:
            return
        try:
            batch.pick_today(folder, k, self._progress)
        except Exception as e:
            messagebox.showerror(APP_TITLE, str(e))

    def _poll(self):
        latest_prev = None
        new_cands = False
        try:
            while True:
                msg, kw = self.q.get_nowait()
                if "update" in kw:
                    self._handle_update(kw["update"], kw.get("silent"))
                    continue
                if "update_error" in kw:
                    self.upd_btn["state"] = "normal"
                    messagebox.showerror(APP_TITLE, "Update check failed:\n" + kw["update_error"])
                    continue
                if kw.get("updated"):
                    self._log("Update installed - restarting.")
                    updater.restart()
                    self.destroy()
                    return
                if kw.get("finished"):
                    self._busy(False)
                    continue
                if "candidate" in kw:
                    self.cands.append(kw["candidate"])
                    new_cands = True
                elif msg:
                    self._log(msg)
                if "preview" in kw:
                    latest_prev = (kw["preview"], kw.get("meta"))
                if "done" in kw:
                    self.pb["value"] = kw["done"]
                if "folder" in kw:
                    self.last_folder = kw["folder"]
        except queue.Empty:
            pass
        if new_cands:
            self._draw_grid()
        if latest_prev:
            self._show(latest_prev[0])
            if latest_prev[1]:
                self._show_meta(latest_prev[1], "Last exported")
        self.after(150, self._poll)

    def _open_folder(self):
        path = self.last_folder or self.out.get()
        if not os.path.isdir(path):
            os.makedirs(path, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    # ------------------------------------------------------------ review grid
    def _cols(self):
        return max(1, (self.grid_cv.winfo_width() - 10) // (TILE + 10))

    def _draw_grid(self):
        cv = self.grid_cv
        cv.delete("all")
        self._tile_photos = []
        cols = self._cols()
        for i, c in enumerate(self.cands):
            x, y = 10 + (i % cols) * (TILE + 10), 10 + (i // cols) * (TILE + 10)
            im = c["thumb"].copy()
            im.thumbnail((TILE - 12, TILE - 12))
            ph = ImageTk.PhotoImage(im)
            self._tile_photos.append(ph)
            col = KEEP if c["keep"] else DROP
            cv.create_rectangle(x, y, x + TILE, y + TILE, outline=col, width=5, fill="#2b2b2b")
            cv.create_image(x + TILE // 2, y + TILE // 2, image=ph)
            if not c["keep"]:
                cv.create_line(x + 8, y + 8, x + TILE - 8, y + TILE - 8, fill=DROP, width=3)
                cv.create_line(x + TILE - 8, y + 8, x + 8, y + TILE - 8, fill=DROP, width=3)
            cv.create_rectangle(x + 5, y + TILE - 24, x + 12 + 7 * len(c["style"]), y + TILE - 5, fill="#000000", outline="")
            cv.create_text(x + 9, y + TILE - 8, anchor="sw", text=c["style"], fill="white", font=("Segoe UI", 8, "bold"))
        rows = (len(self.cands) + cols - 1) // cols
        cv.configure(scrollregion=(0, 0, cols * (TILE + 10) + 10, rows * (TILE + 10) + 10))
        kept = sum(c["keep"] for c in self.cands)
        if self.cands:
            self.kept_lbl["text"] = f"Keeping {kept} of {len(self.cands)}. Click a tile to toggle, double-click to inspect."
        if not (self.worker and self.worker.is_alive()):
            self.export_btn["state"] = "normal" if kept else "disabled"
            self.export_btn["text"] = f"Export kept ({kept})" if self.cands else "Export kept"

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
        if i is None:
            return
        self.cands[i]["keep"] = not self.cands[i]["keep"]
        self._draw_grid()

    def _grid_inspect(self, e):
        i = self._hit(e)
        if i is None:
            return
        self.cands[i]["keep"] = not self.cands[i]["keep"]  # undo the toggle from the first click
        c = self.cands[i]
        kind, mod = batch.CATEGORIES[c["category"]]
        doc, info, meta = batch.make_one(mod, c["style"], c["seed"], c["W"], c["H"], c["mood"], c["season"])
        self._draw_grid()
        self.nb.select(0)
        self._show(render(doc, 1400))
        self._show_meta(meta, f"Candidate {i + 1} ({c['style']}, {c['palette']}, seed {c['seed']})")

    def _set_all(self, keep):
        for c in self.cands:
            c["keep"] = keep
        self._draw_grid()

    # ------------------------------------------------------------ updates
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
                messagebox.showinfo(APP_TITLE, f"You're on the latest version ({__version__}).")
            return
        self.banner["text"] = f"Update available: {info['latest']} (you have {__version__}) - click to install"
        if silent:
            return
        notes = (info["notes"] or "").strip()[:800]
        if not messagebox.askyesno(APP_TITLE, f"Version {info['latest']} is available (you have {__version__}).\n\n"
                                              f"{notes}\n\nDownload and install it now? The app will restart."):
            return
        if self.worker and self.worker.is_alive():
            messagebox.showwarning(APP_TITLE, "Wait for the current job to finish first.")
            return
        self.upd_btn["state"] = "disabled"

        def work():
            try:
                updater.apply(info, log=lambda m: self.q.put((m, {})))
                self.q.put((None, {"updated": True}))
            except Exception as e:
                self.q.put((None, {"update_error": str(e)}))
        threading.Thread(target=work, daemon=True).start()

    # ------------------------------------------------------------ helpers
    def _show(self, img):
        if img is None:
            return
        self._last_img = img
        cw, ch = max(50, self.canvas.winfo_width()), max(50, self.canvas.winfo_height())
        im = img.copy()
        im.thumbnail((cw - 20, ch - 20))
        self._photo = ImageTk.PhotoImage(im)
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, image=self._photo)

    def _show_meta(self, meta, header):
        self.meta_txt.delete("1.0", "end")
        self.meta_txt.insert("end", f"{header}\nTitle: {meta['title']}\nDescription: {meta['description']}\n"
                                    f"Keywords ({len(meta['keywords'])}): {', '.join(meta['keywords'])}")

    def _log(self, msg):
        self.log.insert("end", msg + "\n")
        self.log.see("end")


if __name__ == "__main__":
    App().mainloop()
