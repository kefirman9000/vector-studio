"""Vector Studio - Adobe Stock vector generator (Windows desktop app).

Generates Adobe Stock-ready vector files (EPS or SVG) for abstract backgrounds,
seamless patterns, icon sets and badges/frames/dividers, with titles, keywords,
an Adobe Stock CSV and a compliance report.
"""
import os
import queue
import random
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from PIL import ImageTk

from vsg import batch, palettes, updater
from vsg.export import render
from vsg.version import __version__

APP_TITLE = f"Vector Studio {__version__} - Adobe Stock vector generator"


def default_out():
    base = os.path.join(os.path.expanduser("~"), "Pictures")
    if not os.path.isdir(base):
        base = os.path.expanduser("~")
    return os.path.join(base, "VectorStudio")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1280x880")
        self.minsize(1050, 680)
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

        self.cat = tk.StringVar(value=list(batch.CATEGORIES)[0])
        self.size = tk.StringVar()
        self.mood = tk.StringVar(value="random")
        self.fmt = tk.StringVar(value="eps")
        self.count = tk.IntVar(value=20)
        self.embed = tk.BooleanVar(value=True)
        self.dedupe = tk.BooleanVar(value=True)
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
        right = ttk.Frame(self, padding=(0, 10, 10, 10))
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="What to make", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        cb = ttk.Combobox(left, textvariable=self.cat, values=list(batch.CATEGORIES), state="readonly", width=34)
        cb.pack(anchor="w", pady=(2, 8))
        cb.bind("<<ComboboxSelected>>", lambda e: self._on_category())

        self.styles_box = ttk.LabelFrame(left, text="Styles (mixed across the batch)", padding=6)
        self.styles_box.pack(fill="x", pady=(0, 8))

        ttk.Label(left, text="Artboard size (all 15-65 MP, Adobe compliant)").pack(anchor="w")
        self.size_cb = ttk.Combobox(left, textvariable=self.size, state="readonly", width=34)
        self.size_cb.pack(anchor="w", pady=(2, 8))

        ttk.Label(left, text="Color palette mood").pack(anchor="w")
        ttk.Combobox(left, textvariable=self.mood, values=palettes.MOODS, state="readonly", width=34).pack(anchor="w", pady=(2, 8))

        f = ttk.LabelFrame(left, text="Upload format", padding=6)
        f.pack(fill="x", pady=(0, 8))
        ttk.Radiobutton(f, text="EPS (Illustrator EPS 10 compatible)", variable=self.fmt, value="eps").pack(anchor="w")
        ttk.Radiobutton(f, text="SVG", variable=self.fmt, value="svg").pack(anchor="w")
        ttk.Checkbutton(f, text="Embed title + keywords in the file", variable=self.embed).pack(anchor="w", pady=(4, 0))

        row = ttk.Frame(left)
        row.pack(fill="x", pady=(0, 8))
        ttk.Label(row, text="How many files").pack(side="left")
        ttk.Spinbox(row, from_=1, to=500, textvariable=self.count, width=6).pack(side="left", padx=6)
        ttk.Checkbutton(left, text="Skip near-duplicates (also vs. past batches)", variable=self.dedupe).pack(anchor="w", pady=(0, 8))

        ttk.Label(left, text="Output folder").pack(anchor="w")
        orow = ttk.Frame(left)
        orow.pack(fill="x", pady=(2, 10))
        ttk.Entry(orow, textvariable=self.out, width=28).pack(side="left", fill="x", expand=True)
        ttk.Button(orow, text="Browse", command=self._browse).pack(side="left", padx=(4, 0))

        ttk.Button(left, text="Preview one", command=self._preview).pack(fill="x", pady=2)
        self.gen_btn = ttk.Button(left, text="Generate batch", command=self._start)
        self.gen_btn.pack(fill="x", pady=2)
        self.stop_btn = ttk.Button(left, text="Stop", command=self.stop_flag.set, state="disabled")
        self.stop_btn.pack(fill="x", pady=2)
        self.open_btn = ttk.Button(left, text="Open output folder", command=self._open_folder)
        self.open_btn.pack(fill="x", pady=2)
        self.upd_btn = ttk.Button(left, text="Check for updates", command=self._check_updates)
        self.upd_btn.pack(fill="x", pady=2)
        self.pb = ttk.Progressbar(left, mode="determinate")
        self.pb.pack(fill="x", pady=(10, 0))

        ttk.Label(left, wraplength=280, foreground="#555", justify="left", text=(
            "Upload only the files in the 'upload' folder, then load adobe_stock_metadata.csv "
            "on the Contributor portal. No text, logos or brands are ever drawn; every file is "
            "flat RGB vector art at offset (0,0) under 45 MB.")).pack(anchor="w", pady=(12, 0))

        self.banner = ttk.Label(right, text="", foreground="#0a5", cursor="hand2", font=("Segoe UI", 10, "bold"))
        self.banner.pack(fill="x")
        self.banner.bind("<Button-1>", lambda e: self._check_updates())
        self.canvas = tk.Canvas(right, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self._show(self._last_img))

        meta = ttk.Frame(right)
        meta.pack(fill="x", pady=(8, 0))
        self.meta_txt = tk.Text(meta, height=6, wrap="word", font=("Segoe UI", 9))
        self.meta_txt.pack(fill="x")
        self.log = tk.Text(right, height=8, wrap="none", font=("Consolas", 9), bg="#f6f6f6")
        self.log.pack(fill="x", pady=(6, 0))

    def _on_category(self):
        kind, mod = batch.CATEGORIES[self.cat.get()]
        for w in self.styles_box.winfo_children():
            w.destroy()
        self.style_vars = {}
        for i, (key, label) in enumerate(mod.STYLES.items()):
            v = tk.BooleanVar(value=True)
            self.style_vars[key] = v
            ttk.Checkbutton(self.styles_box, text=label, variable=v).grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 10))
        names = [s[0] for s in batch.SIZES[kind]]
        self.size_cb["values"] = names
        self.size.set(names[0])

    def _selected(self):
        kind, mod = batch.CATEGORIES[self.cat.get()]
        styles = [k for k, v in self.style_vars.items() if v.get()]
        if not styles:
            messagebox.showwarning(APP_TITLE, "Tick at least one style.")
            return None
        label = self.size.get()
        W, H = next((w, h) for n, w, h in batch.SIZES[kind] if n == label)
        return kind, mod, styles, W, H

    # ------------------------------------------------------------ actions
    def _browse(self):
        d = filedialog.askdirectory(initialdir=self.out.get() if os.path.isdir(self.out.get()) else None)
        if d:
            self.out.set(d)

    def _preview(self):
        sel = self._selected()
        if not sel:
            return
        kind, mod, styles, W, H = sel
        seed = random.randrange(10 ** 6, 10 ** 7)
        doc, info, meta = batch.make_one(mod, random.choice(styles), seed, W, H, self.mood.get())
        self._show(render(doc, 1400))
        self._show_meta(meta, f"Preview  (seed {seed}, {info['style']}, {info['palette']}, {W}x{H} px = {W * H / 1e6:.1f} MP)")

    def _start(self):
        if self.worker and self.worker.is_alive():
            return
        sel = self._selected()
        if not sel:
            return
        kind, mod, styles, W, H = sel
        try:
            n = max(1, int(self.count.get()))
        except (tk.TclError, ValueError):
            n = 10
        out = self.out.get().strip() or default_out()
        os.makedirs(out, exist_ok=True)
        self.stop_flag.clear()
        self.gen_btn["state"] = "disabled"
        self.stop_btn["state"] = "normal"
        self.pb["maximum"] = n
        self.pb["value"] = 0
        self._log(f"Generating {n} x {self.cat.get()} at {W}x{H} px ({W * H / 1e6:.1f} MP) as {self.fmt.get().upper()} ...")

        def progress(msg, **kw):
            self.q.put((msg, kw))

        def work():
            try:
                batch.run(self.cat.get(), styles, n, W, H, self.mood.get(), self.fmt.get(), out,
                          self.embed.get(), None, progress, self.stop_flag.is_set, self.dedupe.get())
            except Exception as e:  # surface errors in the log
                self.q.put((f"ERROR: {e}", {"error": True}))
            self.q.put((None, {"finished": True}))

        self.worker = threading.Thread(target=work, daemon=True)
        self.worker.start()

    def _poll(self):
        latest_prev = None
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
                    self.gen_btn["state"] = "normal"
                    self.stop_btn["state"] = "disabled"
                    continue
                if msg:
                    self._log(msg)
                if "preview" in kw:
                    latest_prev = (kw["preview"], kw.get("meta"))
                if "done" in kw:
                    self.pb["value"] = kw["done"]
                if "folder" in kw:
                    self.last_folder = kw["folder"]
        except queue.Empty:
            pass
        if latest_prev:
            self._show(latest_prev[0])
            if latest_prev[1]:
                self._show_meta(latest_prev[1], "Last generated")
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
            messagebox.showwarning(APP_TITLE, "Wait for the current batch to finish first.")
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
