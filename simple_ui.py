"""Simple mode: one screen, big buttons, plain words.

1. Pick what to make.  2. Keep the ones you like.  3. Save them for the sites you sell on.
Everything else uses safe defaults that pass every site's rules. Advanced mode has the rest."""
import datetime
import os
import random
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from PIL import ImageTk

from vsg import batch, params, seasons, compliance
from vsg import sites as SITES
from vsg.export import render

PICKS = [
    ("🌈", "Backgrounds", "Abstract backgrounds"),
    ("💻", "Tech", "Tech & digital"),
    ("💰", "Finance", "Finance & business"),
    ("🔒", "Cyber", "Cybersecurity"),
    ("🤖", "AI", "AI & futuristic"),
    ("🧬", "Medical", "Medical & science"),
    ("🌍", "Maps", "World maps"),
    ("🏷", "Sale", "Sale banners & tags"),
    ("🌱", "Eco", "Eco & green energy"),
    ("🍩", "Food", "Food & drink"),
    ("🌿", "Botanical", "Botanical"),
    ("✏", "School", "Back to school"),
    ("🎵", "Music", "Music"),
    ("🦕", "Kids", "Kids"),
    ("🌴", "Travel", "Travel & summer"),
    ("⚽", "Sports", "Sports & fitness"),
    ("💄", "Beauty", "Beauty & spa"),
    ("🔧", "Tools", "Tools & construction"),
    ("🎮", "Games", "Video games"),
    ("🕌", "Cultures", "World cultures"),
    ("😊", "Kawaii", "Kawaii"),
    ("🪵", "Textures", "Textures"),
    ("🌼", "Retro & love", "Retro & love"),
    ("🔁", "Patterns", "Seamless patterns"),
    ("⭐", "Icons", "Icon sets"),
    ("📊", "Infographics", "Infographic elements"),
    ("🏅", "Badges", "Badges, frames, dividers"),
    ("📅", "Calendars", "Calendars"),
]
NO_HOLIDAY = "No holiday"


class SimpleMode:
    """Mixed into App. Uses App's shared settings (sites, output folder) and worker thread."""

    # ------------------------------------------------------------- build
    def _build_simple(self):
        self.s_kept = []
        self.s_cur = None
        self.s_gen = 0
        self.s_cat = tk.StringVar(value=self.ui.get("simple_cat", "Abstract backgrounds"))
        self.s_holiday = tk.StringVar(value=NO_HOLIDAY)
        self.s_auto_n = tk.StringVar(value="20")
        self._s_saving = False

        f = self.simple_frame = ttk.Frame(self, padding=(16, 10, 16, 10))
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Vector Studio", style="Big.TLabel").pack(side="left")
        ttk.Button(top, text="⚙ Advanced mode", command=lambda: self._set_mode("advanced")).pack(side="right")
        ttk.Button(top, text="◐", width=3, command=self._toggle_theme).pack(side="right", padx=6)
        ttk.Button(top, text="❓ Help", command=self._simple_help).pack(side="right")
        self.s_banner = ttk.Label(top, text="", style="Good.TLabel", cursor="hand2", font=("Segoe UI Semibold", 10))
        self.s_banner.pack(side="left", padx=16)
        self.s_banner.bind("<Button-1>", lambda e: self._check_updates())

        # step 1
        ttk.Label(f, text="① What do you want to make?", style="Step.TLabel").pack(anchor="w", pady=(6, 2))
        row = ttk.Frame(f)
        row.pack(fill="x")
        self.s_pick_btns = {}
        for i, (emo, name, cat) in enumerate(PICKS):
            b = ttk.Radiobutton(row, text=f"{emo} {name}", variable=self.s_cat, value=cat, style="Pick.Toolbutton",
                                command=self._simple_pick)
            b.grid(row=i // 10, column=i % 10, sticky="nsew", padx=2, pady=1)
            self.s_pick_btns[cat] = (b, emo, name)
            row.columnconfigure(i % 10, weight=1, uniform="p")
        self._simple_mark()
        hr = ttk.Frame(f)
        hr.pack(fill="x", pady=(6, 0))
        ttk.Label(hr, text="Holiday theme (optional):").pack(side="left")
        hcb = ttk.Combobox(hr, textvariable=self.s_holiday, state="readonly", width=26,
                           values=[NO_HOLIDAY] + [s["label"] for s in seasons.SEASONS.values()])
        hcb.pack(side="left", padx=6)
        hcb.bind("<<ComboboxSelected>>", lambda e: self._simple_next())
        self.s_place = tk.StringVar(value="")
        ttk.Label(hr, text="Map of a place:").pack(side="left", padx=(16, 0))
        ttk.Entry(hr, textvariable=self.s_place, width=22, state="readonly").pack(side="left", padx=4)
        ttk.Button(hr, text="🔍 Find", command=lambda: self._place_search(self.s_place, self._simple_place_picked)).pack(side="left")
        ttk.Button(hr, text="✕", width=3, command=lambda: (self.s_place.set(""), self._simple_next())).pack(side="left", padx=2)
        up = seasons.make_now(datetime.date.today().month, *seasons.LEAD_MONTHS)
        if up:
            lab = seasons.SEASONS[up[0]]["label"]
            b = ttk.Label(hr, text=f"💡 Upload now for {lab} - click to use it", style="Accent.TLabel", cursor="hand2")
            b.pack(side="left", padx=10)
            b.bind("<Button-1>", lambda e, l=lab: (self.s_holiday.set(l), self._simple_next()))

        body = ttk.Frame(f)
        body.pack(fill="both", expand=True, pady=(10, 0))
        body.columnconfigure(0, weight=1)
        body.rowconfigure(1, weight=1)

        # step 2 - preview and the three big buttons
        ttk.Label(body, text="② Keep the ones you like", style="Step.TLabel").grid(row=0, column=0, sticky="w")
        self.s_canvas = tk.Canvas(body, highlightthickness=0, bg=self.canvas_bg)
        self.s_canvas.grid(row=1, column=0, sticky="nsew", pady=(4, 6))
        self.s_canvas.bind("<Configure>", lambda e: self._simple_show())
        btns = ttk.Frame(body)
        btns.grid(row=2, column=0, sticky="ew")
        btns.columnconfigure((0, 1, 2), weight=1, uniform="b")
        ttk.Button(btns, text="⏭  Show me another   [Space]", style="Big.TButton",
                   command=self._simple_next).grid(row=0, column=0, sticky="ew", padx=3)
        ttk.Button(btns, text="🎨  Same, new colors   [C]", style="Big.TButton",
                   command=self._simple_colors).grid(row=0, column=1, sticky="ew", padx=3)
        ttk.Button(btns, text="👍  Keep this one   [Enter]", style="BigAccent.TButton",
                   command=self._simple_keep).grid(row=0, column=2, sticky="ew", padx=3)
        self.s_info = ttk.Label(body, text="", style="Hint.TLabel", wraplength=900)
        self.s_info.grid(row=3, column=0, sticky="w", pady=(4, 0))

        # step 3 - kept designs, sites, save
        side = ttk.Frame(body, width=330)
        side.grid(row=0, column=1, rowspan=4, sticky="nsew", padx=(14, 0))
        side.grid_propagate(False)
        self.s_kept_lbl = ttk.Label(side, text="Kept: 0", style="Step.TLabel")
        self.s_kept_lbl.pack(anchor="w")
        ttk.Label(side, text="Click a picture to remove it.", style="Hint.TLabel").pack(anchor="w")
        self.s_kept_cv = tk.Canvas(side, height=200, highlightthickness=0, bg=self.canvas_bg)
        self.s_kept_cv.pack(fill="x", pady=(4, 8))
        self.s_kept_cv.bind("<Button-1>", self._simple_unkeep)
        ttk.Label(side, text="③ Where do you sell?", style="Step.TLabel").pack(anchor="w", pady=(4, 2))
        sg = ttk.Frame(side)
        sg.pack(fill="x")
        for i, s in enumerate(SITES.SITE_ORDER):
            ttk.Checkbutton(sg, text=SITES.SITES[s]["label"], variable=self.site_vars[s],
                            command=self._simple_save_sites).grid(row=i // 2, column=i % 2, sticky="w", pady=1)
        fr = ttk.Frame(side)
        fr.pack(fill="x", pady=(6, 0))
        ttk.Label(fr, text="Also save:").pack(side="left")
        ttk.Checkbutton(fr, text="PNG", variable=self.f_png[2000], command=self._save_formats).pack(side="left", padx=(4, 0))
        ttk.Checkbutton(fr, text="SVG", variable=self.f_svg, command=self._save_formats).pack(side="left", padx=(4, 0))
        ttk.Checkbutton(fr, text="PDF", variable=self.f_pdf, command=self._save_formats).pack(side="left", padx=(4, 0))
        ttk.Label(side, text="PNG is 2000 px; more sizes and JPG in Advanced › Sites & output.", style="Hint.TLabel").pack(anchor="w")
        self.s_save_btn = ttk.Button(side, text="💾  Save my kept designs", style="BigAccent.TButton", command=self._simple_save)
        self.s_save_btn.pack(fill="x", pady=(8, 2))
        ttk.Label(side, text="Too lazy to pick? Let it make a batch for you:", style="Hint.TLabel").pack(anchor="w", pady=(4, 2))
        ar = ttk.Frame(side)
        ar.pack(fill="x")
        ttk.Combobox(ar, textvariable=self.s_auto_n, values=["10", "20", "50", "100"], width=5, state="readonly").pack(side="left")
        self.s_auto_btn = ttk.Button(ar, text="⚡ Make them all for me", command=self._simple_auto)
        self.s_auto_btn.pack(side="left", fill="x", expand=True, padx=(6, 0))
        ttk.Button(side, text="📂  Open my designs folder", command=self._open_folder).pack(fill="x", pady=(6, 2))
        ttk.Button(side, text="⬆  Upload to the sites…", command=self._simple_upload).pack(fill="x", pady=2)
        self.s_pb = ttk.Progressbar(side, mode="determinate")
        self.s_pb.pack(fill="x", pady=(6, 2))
        self.s_status = ttk.Label(side, text="", style="Hint.TLabel", wraplength=320)
        self.s_status.pack(anchor="w")

    def _simple_styles(self, st):
        bg = "#1f1f1f" if self.dark else "#f3f3f3"
        st.configure("Step.TLabel", font=("Segoe UI Semibold", 13))
        st.configure("Pick.Toolbutton", font=("Segoe UI", 9), padding=(4, 3), anchor="center", justify="center")
        st.configure("Big.TButton", font=("Segoe UI Semibold", 11), padding=(10, 12))
        st.configure("PickOn.TButton", font=("Segoe UI Semibold", 9), padding=(4, 3), anchor="center", justify="center")
        st.configure("BigAccent.TButton", font=("Segoe UI Semibold", 11), padding=(10, 12))
        try:   # sv-ttk: copy the accent look onto our bigger accent button
            st.layout("BigAccent.TButton", st.layout("Accent.TButton"))
            for opt in ("background", "foreground", "bordercolor"):
                v = st.lookup("Accent.TButton", opt)
                if v:
                    st.configure("BigAccent.TButton", **{opt: v})
            st.map("BigAccent.TButton", **{k: v for k, v in st.map("Accent.TButton").items()})
            st.layout("PickOn.TButton", st.layout("Accent.TButton"))
            for opt in ("background", "foreground", "bordercolor"):
                v = st.lookup("Accent.TButton", opt)
                if v:
                    st.configure("PickOn.TButton", **{opt: v})
            st.map("PickOn.TButton", **{k: v for k, v in st.map("Accent.TButton").items()})
        except tk.TclError:
            pass
        return bg

    # ------------------------------------------------------------- mode switch
    def _set_mode(self, mode):
        self.ui["mode"] = mode
        from vsg import jobs
        jobs._save("ui.json", self.ui)
        if mode == "simple":
            self.adv_frame.pack_forget()
            self.simple_frame.pack(fill="both", expand=True)
            self._simple_bind(True)
            if not self.s_cur:
                self._simple_next()
        else:
            self.simple_frame.pack_forget()
            self.adv_frame.pack(fill="both", expand=True)
            self._simple_bind(False)
            if self.s_cat.get() != self.cat.get():
                self.cat.set(self.s_cat.get())
                self._on_category()

    def _simple_bind(self, on):
        keys = {"<space>": self._simple_next, "<Return>": self._simple_keep, "c": self._simple_colors, "C": self._simple_colors}
        for k, fn in keys.items():
            if on:
                self.bind(k, lambda e, fn=fn: None if isinstance(e.widget, (tk.Entry, ttk.Entry, ttk.Combobox, tk.Text)) else fn())
            else:
                self.unbind(k)

    def _simple_on(self):
        return self.ui.get("mode", "simple") == "simple"

    # ------------------------------------------------------------- designs
    def _simple_settings(self):
        """Safe defaults: every style of the category, auto colors, a size every site accepts."""
        cat = self.s_cat.get()
        kind, mod = batch.CATEGORIES[cat]
        hol = self.s_holiday.get()
        season = next((k for k, s in seasons.SEASONS.items() if s["label"] == hol), None)
        styles = [k for k in mod.STYLES if k != "festive" or season]
        name, W, H = batch.SIZES[kind][0]
        base = self.settings()
        rp = params.RenderParams()
        place = self.s_place.get() if hasattr(self, "s_place") else ""
        if place and cat == "World maps":
            styles = ["locator", "locator3d"]
            rp.place = place
        return dict(base, category=cat, styles=styles, season=season, season_label=hol if season else "", mood="random",
                    W=W, H=H, params=rp.to_dict(), seed=None)

    def _simple_place_picked(self):
        """A place was chosen: switch to maps and show it."""
        self.s_cat.set("World maps")
        self._simple_pick()

    def _simple_mark(self):
        """Make the chosen category obvious: accent style plus a check mark."""
        for cat, (b, emo, name) in self.s_pick_btns.items():
            on = cat == self.s_cat.get()
            b.configure(text=f"{'✔' if on else emo} {name}", style="PickOn.TButton" if on else "Pick.Toolbutton")

    def _simple_pick(self):
        self._simple_mark()
        self.ui["simple_cat"] = self.s_cat.get()
        self._simple_next()

    def _simple_next(self):
        s = self._simple_settings()
        self._simple_render(s, random.choice(s["styles"]), random.randrange(10 ** 6, 10 ** 7), 0)

    def _simple_colors(self):
        if not self.s_cur:
            return self._simple_next()
        c = self.s_cur
        self._simple_render(c["s"], c["style"], c["seed"], random.randrange(1, 10 ** 7))

    def _simple_render(self, s, style, seed, color_seed):
        self.s_gen += 1
        gen = self.s_gen
        if color_seed:
            s = dict(s, params=dict(s["params"], color_seed=color_seed))
        self.s_info.configure(text="Drawing…")
        mod = batch.CATEGORIES[s["category"]][1]

        def work():
            try:
                doc, info, meta = batch.make_one(mod, style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"])
                img = render(doc, 1100)
                self.q.put((None, {"sprev": (gen, {"s": s, "style": style, "seed": seed, "img": img, "meta": meta})}))
            except Exception as e:
                self.q.put((f"Preview failed: {e}", {}))
        threading.Thread(target=work, daemon=True).start()

    def _simple_got(self, gen, cur):
        if gen != self.s_gen:
            return
        self.s_cur = cur
        self._simple_show()
        kept = any(self._same(k, cur) for k in self.s_kept)
        self.s_info.configure(text=("✔ Already kept.  " if kept else "") + "Title it will get: " + cur["meta"]["title"])

    def _simple_show(self):
        cv = self.s_canvas
        cv.delete("all")
        if not self.s_cur:
            return
        cw, ch = max(50, cv.winfo_width()), max(50, cv.winfo_height())
        im = self.s_cur["img"].copy()
        im.thumbnail((cw - 8, ch - 8))
        self._s_photo = ImageTk.PhotoImage(im)
        cv.create_image(cw // 2, ch // 2, image=self._s_photo)

    @staticmethod
    def _same(a, b):
        return (a["style"], a["seed"], a["s"]["params"].get("color_seed")) == (b["style"], b["seed"], b["s"]["params"].get("color_seed"))

    def _simple_keep(self):
        c = self.s_cur
        if not c:
            return
        if not any(self._same(k, c) for k in self.s_kept):
            self.s_kept.append(c)
            self._simple_draw_kept()
        self._simple_next()

    def _simple_draw_kept(self):
        cv = self.s_kept_cv
        cv.delete("all")
        self._s_thumbs = []
        cols, tw, th = 3, 104, 62
        n = len(self.s_kept)
        self.s_kept_lbl.configure(text=f"Kept: {n}")
        if not n:
            cv.create_text(160, 110, text="Nothing kept yet.\nPress 👍 Keep on designs you like.", fill="#888888",
                           font=("Segoe UI", 10), justify="center")
            return
        show = self.s_kept[-9:]
        for i, c in enumerate(show):
            im = c["img"].copy()
            im.thumbnail((tw, th))
            ph = ImageTk.PhotoImage(im)
            self._s_thumbs.append(ph)
            x, y = (i % cols) * (tw + 4) + tw // 2 + 2, (i // cols) * (th + 4) + th // 2 + 2
            cv.create_image(x, y, image=ph)
        if n > 9:
            self.s_kept_lbl.configure(text=f"Kept: {n}  (showing the last 9)")

    def _simple_unkeep(self, e):
        cols, tw, th = 3, 104, 62
        i = (e.y // (th + 4)) * cols + e.x // (tw + 4)
        show = self.s_kept[-9:]
        if 0 <= i < len(show):
            self.s_kept.remove(show[i])
            self._simple_draw_kept()

    # ------------------------------------------------------------- save / auto / upload
    def _simple_save_sites(self):
        self.ui["sites"] = [s for s, v in self.site_vars.items() if v.get()]
        from vsg import jobs
        jobs._save("ui.json", self.ui)

    def _simple_save(self):
        if not self.s_kept:
            messagebox.showinfo("Vector Studio", "Nothing kept yet.\n\nPress 👍 Keep this one on the designs you like, then Save.")
            return
        cur = self.settings()
        if not cur["sites"]:
            messagebox.showinfo("Vector Studio", "Tick at least one site you sell on.")
            return
        cands = []
        for c in self.s_kept:
            s = c["s"]
            th = c["img"].copy()
            th.thumbnail((360, 360))
            cands.append({"category": s["category"], "style": c["style"], "seed": c["seed"], "season": s["season"], "mood": s["mood"],
                          "params": s["params"], "W": s["W"], "H": s["H"], "palette": "", "meta": {}, "keep": True,
                          "sig": (compliance.dhash(th), compliance.color_sig(th)), "thumb": th})
        self.s_pb["maximum"], self.s_pb["value"] = len(cands), 0
        self._s_saving = len(cands)
        if self._run_bg(lambda: batch.export(cands, cur["fmt"], cur["out"], True, self._progress, self.stop_flag.is_set,
                                             cur["dedupe"], cur["sites"], cur["split_icons"], False, cur["formats"]), "Saving…"):
            self.s_status.configure(text=f"Saving {len(cands)} designs…")

    def _simple_auto(self):
        s = self._simple_settings()
        s["count"] = int(self.s_auto_n.get() or 20)
        if not s["sites"]:
            messagebox.showinfo("Vector Studio", "Tick at least one site you sell on.")
            return
        os.makedirs(s["out"], exist_ok=True)
        self.s_pb["maximum"], self.s_pb["value"] = s["count"], 0
        self._s_saving = -1
        if self._run_bg(lambda: self._run_settings(s), "Making designs…"):
            self.s_status.configure(text=f"Making {s['count']} {s['category'].lower()}… you can keep browsing meanwhile.")

    def _simple_done(self):
        """Called when a save/auto run finishes."""
        if not self._s_saving:
            return
        n = self._s_saving
        self._s_saving = False
        err, self._s_err = getattr(self, "_s_err", None), None
        if err:
            self.s_status.configure(text="Something went wrong - see Advanced mode › Show log.")
            messagebox.showerror("Vector Studio", "Something went wrong while saving:\n\n" + err.splitlines()[0][7:300])
            return
        if self.stop_flag.is_set():
            self.s_status.configure(text="Stopped.")
            return
        folder = self.last_folder or self.out.get()
        if n > 0:
            self.s_kept = []
            self._simple_draw_kept()
        self.s_status.configure(text="✔ Done!")
        ans = messagebox.askyesnocancel("Vector Studio", ("Saved!" if n > 0 else "Batch made!") +
                                        f"\n\nYour files are in:\n{folder}\n\nEach site has its own folder with the spreadsheet it needs."
                                        "\n\nUpload them to the sites now?\n\nYes = open the uploader with this batch ticked\n"
                                        "No = just open the folder")
        if ans:
            if getattr(self, "_up_win_panel", None) and self._up_win.winfo_exists():
                self._up_win_panel.batch_on[folder] = True
            self._simple_upload()
            if getattr(self, "_up_win_panel", None):
                for f in list(self._up_win_panel.batch_on):
                    self._up_win_panel.batch_on[f] = (f == folder)
                self._up_win_panel.refresh()
        elif ans is False:
            self._open_folder()

    def _simple_upload(self):
        """The upload panel in its own window: tick, click Upload, done."""
        from upload_ui import UploadPanel
        w = getattr(self, "_up_win", None)
        if w is not None and w.winfo_exists():
            w.deiconify()
            w.lift()
            self._up_win_panel.refresh()
            return
        w = self._up_win = tk.Toplevel(self)
        w.title("Upload to the stock sites")
        w.geometry("1180x800")
        self._up_win_panel = UploadPanel(w, self)
        self._up_win_panel.pack(fill="both", expand=True)

        def close():
            if self._up_win_panel.uploader_running():
                w.withdraw()          # keep uploading in the background
            else:
                w.destroy()
        w.protocol("WM_DELETE_WINDOW", close)

    def _simple_help(self):
        messagebox.showinfo("How it works", (
            "1. Click what you want to make at the top.\n\n"
            "2. A design appears. Like it? Press 👍 Keep (or Enter). Don't? Press ⏭ Show me another (or Space). "
            "🎨 gives the same design in new colors (or C).\n\n"
            "3. Tick the sites you sell on and press 💾 Save. Titles, keywords, sizes and the spreadsheets for each "
            "site are done for you, following each site's rules.\n\n"
            "Lazy option: ⚡ Make them all for me makes a whole batch without picking.\n\n"
            "Want every knob and setting? Press ⚙ Advanced mode. You can switch back any time."))
