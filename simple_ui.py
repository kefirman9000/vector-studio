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

from vsg import batch, params, seasons, compliance, palettes
from vsg import sites as SITES
from vsg.export import render

PICKS = [
    ("🌈", "Backgrounds", "Abstract backgrounds"),
    ("💻", "Tech", "Tech & digital"),
    ("💰", "Finance", "Finance & business"),
    ("🧊", "Isometric", "Isometric"),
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
ANY_STYLE = "Any style (mix them)"
ANY_COLORS = "Any colors"
NEXT_YEAR = "Next year"


class SimpleMode:
    """Mixed into App. Uses App's shared settings (sites, output folder) and worker thread."""

    KEPT_COLS, KEPT_TW, KEPT_TH = 2, 150, 96

    # ------------------------------------------------------------- build
    def _build_simple(self):
        self.s_kept = []
        self.s_cur = None
        self.s_gen = 0
        self.s_hist = []           # designs shown, for ◀ Back
        self.s_cat = tk.StringVar(value=self.ui.get("simple_cat", "Abstract backgrounds"))
        if self.s_cat.get() not in batch.CATEGORIES:
            self.s_cat.set("Abstract backgrounds")
        self.s_holiday = tk.StringVar(value=NO_HOLIDAY)
        self.s_auto_n = tk.StringVar(value="20")
        self.s_style = tk.StringVar(value=ANY_STYLE)
        self.s_mood = tk.StringVar(value=ANY_COLORS)
        self.s_size = tk.StringVar(value="")
        self.s_place = tk.StringVar(value="")
        self.s_year = tk.StringVar(value=NEXT_YEAR)
        self.s_week = tk.StringVar(value="auto")
        self.s_layout = tk.StringVar(value="auto")
        self.s_theme = tk.StringVar(value="(any)")
        self._s_saving = False

        f = self.simple_frame = ttk.Frame(self)
        f.columnconfigure(1, weight=1)
        f.rowconfigure(0, weight=1)

        # ---- left: what to make
        nav = ttk.Frame(f, padding=(12, 10, 6, 10))
        nav.grid(row=0, column=0, sticky="ns")
        ttk.Label(nav, text="WHAT TO MAKE", style="Caps.TLabel").pack(anchor="w", padx=4, pady=(0, 6))
        import sys
        sf = self.s_nav_sf = sys.modules[type(self).__module__].ScrollFrame(nav, width=196)
        sf.cv.configure(width=176)
        sf.pack(fill="y", expand=True)
        self.s_pick_btns = {}
        for emo, name, cat in PICKS:
            b = ttk.Radiobutton(sf.body, text=f"{emo}  {name}", variable=self.s_cat, value=cat, style="Nav.Toolbutton",
                                command=self._simple_pick)
            b.pack(fill="x", pady=1, padx=(0, 6))
            self.s_pick_btns[cat] = (b, emo, name)

        # ---- centre: options, preview, actions
        mid = ttk.Frame(f, padding=(10, 10, 10, 10))
        mid.grid(row=0, column=1, sticky="nsew")
        mid.columnconfigure(0, weight=1)
        mid.rowconfigure(3, weight=1)
        hd = ttk.Frame(mid)
        hd.grid(row=0, column=0, sticky="ew")
        self.s_head = ttk.Label(hd, text="", style="Title.TLabel")
        self.s_head.pack(side="left")
        self.s_head_hint = ttk.Label(hd, text="", style="Hint.TLabel")
        self.s_head_hint.pack(side="left", padx=10, pady=(6, 0))
        up = seasons.make_now(datetime.date.today().month, *seasons.LEAD_MONTHS)
        if up:
            lab = seasons.SEASONS[up[0]]["label"]
            b = ttk.Label(hd, text=f"💡 Sells soon: {lab} - use it", style="Accent.TLabel", cursor="hand2")
            b.pack(side="right")
            b.bind("<Button-1>", lambda e, l=lab: (self.s_holiday.set(l), self._simple_next()))

        opts = self.s_opts = ttk.Frame(mid)
        opts.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        self.s_style_cb = self._s_opt(opts, 0, "Style", self.s_style, 24)
        self._s_opt(opts, 1, "Colors", self.s_mood, 13, [ANY_COLORS] + [m for m in palettes.MOODS if m != "random"])
        self.s_size_cb = self._s_opt(opts, 2, "Shape", self.s_size, 19)
        self._s_opt(opts, 3, "Holiday", self.s_holiday, 14, [NO_HOLIDAY] + [x["label"] for x in seasons.SEASONS.values()])
        opts.columnconfigure(4, weight=1)
        ex = self.s_extra = ttk.Frame(mid)        # options that only apply to some categories
        ex.grid(row=2, column=0, sticky="ew")

        card = ttk.Frame(mid, style="Card.TFrame", padding=1)
        card.grid(row=3, column=0, sticky="nsew", pady=(10, 8))
        self.s_canvas = tk.Canvas(card, highlightthickness=0, bg=self.canvas_bg)
        self.s_canvas.pack(fill="both", expand=True)
        self.s_canvas.bind("<Configure>", lambda e: self._simple_show())

        btns = ttk.Frame(mid)
        btns.grid(row=4, column=0, sticky="ew")
        btns.columnconfigure(0, weight=0)
        btns.columnconfigure((1, 2, 3), weight=1, uniform="b")
        ttk.Button(btns, text="◀", width=4, style="Big.TButton", command=self._simple_back).grid(row=0, column=0, sticky="ns", padx=(0, 4))
        ttk.Button(btns, text="⏭  Another   Space", style="Big.TButton", command=self._simple_next).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(btns, text="🎨  New colors   C", style="Big.TButton", command=self._simple_colors).grid(row=0, column=2, sticky="ew", padx=4)
        ttk.Button(btns, text="👍  Keep   Enter", style="BigAccent.TButton", command=self._simple_keep).grid(row=0, column=3, sticky="ew", padx=(4, 0))

        tr = ttk.Frame(mid)
        tr.grid(row=5, column=0, sticky="ew", pady=(8, 0))
        tr.columnconfigure(0, weight=1)
        self.s_info = ttk.Label(tr, text="", font=("Segoe UI Semibold", 10))
        self.s_info.grid(row=0, column=0, sticky="ew")
        self.s_kw = ttk.Label(tr, text="", style="Hint.TLabel")
        self.s_kw.grid(row=1, column=0, sticky="ew")
        ttk.Button(tr, text="✎ Edit title & keywords", command=self._simple_edit_meta).grid(row=0, column=1, rowspan=2, sticky="ne", padx=(10, 0))
        tr.bind("<Configure>", lambda e: self.s_info.configure(wraplength=max(200, e.width - 200)))

        # ---- right: kept, sites, save
        side = ttk.Frame(f, padding=(6, 10, 14, 10), width=344)
        side.grid(row=0, column=2, sticky="ns")
        side.pack_propagate(False)
        kh = ttk.Frame(side)
        kh.pack(fill="x")
        self.s_kept_lbl = ttk.Label(kh, text="KEPT", style="Caps.TLabel")
        self.s_kept_lbl.pack(side="left")
        clr = ttk.Label(kh, text="Clear all", style="Link.TLabel", cursor="hand2")
        clr.pack(side="right")
        clr.bind("<Button-1>", lambda e: self._simple_clear_kept())
        low = ttk.Frame(side)
        low.pack(side="bottom", fill="x")
        ttk.Label(low, text="SELL ON", style="Caps.TLabel").pack(anchor="w")
        sg = ttk.Frame(low)
        sg.pack(fill="x", pady=(4, 0))
        for i, s in enumerate(SITES.SITE_ORDER):
            ttk.Checkbutton(sg, text=SITES.SITES[s]["label"], variable=self.site_vars[s],
                            command=self._simple_save_sites).grid(row=i // 2, column=i % 2, sticky="w", pady=1)
        sg.columnconfigure((0, 1), weight=1)
        fr = ttk.Frame(low)
        fr.pack(fill="x", pady=(6, 0))
        ttk.Label(fr, text="Extra files:").pack(side="left")
        ttk.Checkbutton(fr, text="PNG", variable=self.f_png[2000], command=self._save_formats).pack(side="left", padx=(6, 0))
        ttk.Checkbutton(fr, text="SVG", variable=self.f_svg, command=self._save_formats).pack(side="left", padx=(6, 0))
        ttk.Checkbutton(fr, text="PDF", variable=self.f_pdf, command=self._save_formats).pack(side="left", padx=(6, 0))
        self.s_save_btn = ttk.Button(low, text="💾  Save kept designs", style="BigAccent.TButton", command=self._simple_save)
        self.s_save_btn.pack(fill="x", pady=(10, 4))
        ar = ttk.Frame(low)
        ar.pack(fill="x", pady=(2, 0))
        self.s_auto_btn = ttk.Button(ar, text="⚡ Make a batch for me", command=self._simple_auto)
        self.s_auto_btn.pack(side="left", fill="x", expand=True)
        ttk.Combobox(ar, textvariable=self.s_auto_n, values=["10", "20", "50", "100"], width=4, state="readonly").pack(side="left", padx=(6, 0))
        lr = ttk.Frame(low)
        lr.pack(fill="x", pady=(6, 0))
        lr.columnconfigure((0, 1), weight=1, uniform="l")
        ttk.Button(lr, text="⬆  Upload…", command=self._simple_upload).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        ttk.Button(lr, text="📂  Folder", command=self._open_folder).grid(row=0, column=1, sticky="ew", padx=(3, 0))
        self.s_pb = ttk.Progressbar(low, mode="determinate")
        self.s_pb.pack(fill="x", pady=(10, 2))
        self.s_status = ttk.Label(low, text="", style="Hint.TLabel", wraplength=320)
        self.s_status.pack(anchor="w")
        kc = ttk.Frame(side, style="Card.TFrame", padding=1)
        kc.pack(fill="both", expand=True, pady=(6, 10))
        self.s_kept_cv = tk.Canvas(kc, highlightthickness=0, bg=self.canvas_bg, width=320)
        ksb = ttk.Scrollbar(kc, orient="vertical", command=self.s_kept_cv.yview)
        self.s_kept_cv.configure(yscrollcommand=ksb.set)
        ksb.pack(side="right", fill="y")
        self.s_kept_cv.pack(side="left", fill="both", expand=True)
        self.s_kept_cv.bind("<Button-1>", self._simple_unkeep)
        self.s_kept_cv.bind("<Motion>", self._simple_kept_hover)
        self.s_kept_cv.bind("<Leave>", lambda e: self.s_kept_cv.delete("hover"))
        self.s_kept_cv.bind("<Configure>", lambda e: self._simple_draw_kept())

        for v in (self.s_style, self.s_mood, self.s_size, self.s_holiday):
            v.trace_add("write", lambda *a: self._simple_opt_changed())
        self._simple_mark()
        self._simple_cat_options()
        self._simple_draw_kept()

    def _s_opt(self, parent, col, label, var, width, values=None):
        box = ttk.Frame(parent)
        box.grid(row=0, column=col, sticky="w", padx=(0, 12))
        ttk.Label(box, text=label, style="Hint.TLabel").pack(anchor="w")
        cb = ttk.Combobox(box, textvariable=var, state="readonly", width=width, values=values or [])
        cb.pack(anchor="w")
        return cb

    def _simple_styles(self, st):
        bg = "#1f1f1f" if self.dark else "#f3f3f3"
        fg2 = "#9aa0a6" if self.dark else "#5f6368"
        acc = "#57c8ff" if self.dark else "#005fb8"
        st.configure("Step.TLabel", font=("Segoe UI Semibold", 13))
        st.configure("Title.TLabel", font=("Segoe UI Semibold", 17))
        st.configure("Caps.TLabel", font=("Segoe UI Semibold", 8), foreground=fg2)
        st.configure("Link.TLabel", font=("Segoe UI", 9), foreground=acc)
        st.configure("Logo.TLabel", font=("Segoe UI Semibold", 15), foreground=acc)
        st.configure("Card.TFrame", background="#3a3a3a" if self.dark else "#d6d6d6")
        st.configure("Pick.Toolbutton", font=("Segoe UI", 9), padding=(4, 3), anchor="center", justify="center")
        st.configure("Nav.Toolbutton", font=("Segoe UI", 10), padding=(10, 4), anchor="w")
        st.configure("NavOn.TButton", font=("Segoe UI Semibold", 10), padding=(10, 4), anchor="w")
        st.configure("Seg.Toolbutton", font=("Segoe UI", 9), padding=(12, 3))
        st.configure("SegOn.TButton", font=("Segoe UI Semibold", 9), padding=(12, 3))
        st.configure("Big.TButton", font=("Segoe UI Semibold", 11), padding=(10, 11))
        st.configure("PickOn.TButton", font=("Segoe UI Semibold", 9), padding=(4, 3), anchor="center", justify="center")
        st.configure("BigAccent.TButton", font=("Segoe UI Semibold", 11), padding=(10, 11))
        try:   # sv-ttk: copy the accent look onto our own accent buttons
            for name in ("BigAccent.TButton", "PickOn.TButton", "NavOn.TButton", "SegOn.TButton"):
                st.layout(name, st.layout("Accent.TButton"))
                for opt in ("background", "foreground", "bordercolor"):
                    v = st.lookup("Accent.TButton", opt)
                    if v:
                        st.configure(name, **{opt: v})
                st.map(name, **{k: v for k, v in st.map("Accent.TButton").items()})
        except tk.TclError:
            pass
        return bg

    # ------------------------------------------------------------- mode switch
    def _set_mode(self, mode):
        self.ui["mode"] = mode
        from vsg import jobs
        jobs._save("ui.json", self.ui)
        if hasattr(self, "mode_var"):
            self.mode_var.set(mode)
            self._mark_mode()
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
        keys = {"<space>": self._simple_next, "<Return>": self._simple_keep, "c": self._simple_colors, "C": self._simple_colors,
                "<BackSpace>": self._simple_back, "<Left>": self._simple_back, "<Right>": self._simple_next}
        for k, fn in keys.items():
            if on:
                self.bind(k, lambda e, fn=fn: None if isinstance(e.widget, (tk.Entry, ttk.Entry, ttk.Combobox, tk.Text, ttk.Spinbox)) else fn())
            else:
                self.unbind(k)

    def _simple_on(self):
        return self.ui.get("mode", "simple") == "simple"

    # ------------------------------------------------------------- options
    def _simple_mod(self):
        return batch.CATEGORIES[self.s_cat.get()]

    def _simple_cat_options(self):
        """Refill the style and shape lists and show the options that only some categories have."""
        cat = self.s_cat.get()
        kind, mod = self._simple_mod()
        emo, name = next(((e, n) for e, n, c in PICKS if c == cat), ("", cat))
        self.s_head.configure(text=f"{emo}  {cat}")
        n = len([k for k in mod.STYLES if k != "festive"])
        self.s_head_hint.configure(text=f"{n} styles")
        self._s_style_keys = {ANY_STYLE: None}
        for k, lab in mod.STYLES.items():
            if k != "festive":
                self._s_style_keys[lab] = k
        self.s_style_cb.configure(values=list(self._s_style_keys))
        self._s_busy_opts = True
        self.s_style.set(ANY_STYLE)
        sizes = batch.SIZES[kind]
        self._s_sizes = {self._size_label(nm): (W, H) for nm, W, H in sizes}
        self.s_size_cb.configure(values=list(self._s_sizes))
        self.s_size.set(next(iter(self._s_sizes)))
        self._s_busy_opts = False
        for w in self.s_extra.winfo_children():
            w.destroy()
        row = ttk.Frame(self.s_extra)
        row.pack(fill="x", pady=(8, 0))

        def opt(label, var, values, width=14):
            box = ttk.Frame(row)
            box.pack(side="left", padx=(0, 12))
            ttk.Label(box, text=label, style="Hint.TLabel").pack(anchor="w")
            cb = ttk.Combobox(box, textvariable=var, state="readonly", width=width, values=values)
            cb.pack(anchor="w")
            cb.bind("<<ComboboxSelected>>", lambda e: self._simple_next())
        if cat == "World maps":
            box = ttk.Frame(row)
            box.pack(side="left")
            ttk.Label(box, text="Map of a place (optional) - any city, country, sea, strait or island", style="Hint.TLabel").pack(anchor="w")
            pr = ttk.Frame(box)
            pr.pack(anchor="w")
            ttk.Entry(pr, textvariable=self.s_place, width=28, state="readonly").pack(side="left")
            ttk.Button(pr, text="🔍 Find a place", command=lambda: self._place_search(self.s_place, self._simple_place_picked)).pack(side="left", padx=4)
            ttk.Button(pr, text="✕", width=3, command=lambda: (self.s_place.set(""), self._simple_next())).pack(side="left")
        elif cat == "Calendars":
            y = datetime.date.today().year
            opt("Year", self.s_year, [NEXT_YEAR] + [str(v) for v in range(y, y + 4)], 10)
            opt("Week starts on", self.s_week, ["auto", "sunday", "monday"], 10)
        elif cat == "Seamless patterns":
            from vsg import patterns
            opt("Layout", self.s_layout, ["auto"] + list(patterns.LAYOUTS), 12)
        elif cat == "Icon sets":
            from vsg import icons
            opt("Icon theme", self.s_theme, ["(any)"] + sorted(icons.THEMES), 16)
        if not row.winfo_children():
            row.destroy()

    @staticmethod
    def _size_label(nm):
        inside = nm[nm.find("(") + 1:nm.rfind(")")] if "(" in nm else nm
        return inside.split(",")[0].replace("1:1", "Square 1:1") + "  ·  " + nm.split("(")[0].strip().replace(" x ", "×")

    def _simple_opt_changed(self):
        if not getattr(self, "_s_busy_opts", False) and self.s_cur is not None:
            self._simple_next()

    # ------------------------------------------------------------- designs
    def _simple_settings(self):
        """Safe defaults plus whatever the options bar says."""
        cat = self.s_cat.get()
        kind, mod = batch.CATEGORIES[cat]
        hol = self.s_holiday.get()
        season = next((k for k, s in seasons.SEASONS.items() if s["label"] == hol), None)
        styles = [k for k in mod.STYLES if k != "festive" or season]
        pick = getattr(self, "_s_style_keys", {}).get(self.s_style.get())
        if pick:
            styles = [pick]
        W, H = getattr(self, "_s_sizes", {}).get(self.s_size.get()) or batch.SIZES[kind][0][1:]
        base = self.settings()
        rp = params.RenderParams()
        place = self.s_place.get()
        if place and cat == "World maps":
            styles = ["locator", "locator3d"]
            rp.place = place
        if cat == "Calendars":
            rp.cal_year = int(self.s_year.get()) if self.s_year.get().isdigit() else 0
            rp.week_start = self.s_week.get()
        if cat == "Seamless patterns":
            rp.pattern_layout = self.s_layout.get()
        if cat == "Icon sets" and self.s_theme.get() != "(any)":
            rp.theme = self.s_theme.get()
        mood = self.s_mood.get()
        mood = "random" if mood == ANY_COLORS else mood
        return dict(base, category=cat, styles=styles, season=season, season_label=hol if season else "", mood=mood,
                    W=W, H=H, params=rp.to_dict(), seed=None)

    def _simple_place_picked(self):
        """A place was chosen: switch to maps and show it."""
        if self.s_cat.get() != "World maps":
            self.s_cat.set("World maps")
            self._simple_pick()
        else:
            self._simple_next()

    def _simple_mark(self):
        """Make the chosen category obvious."""
        for cat, (b, emo, name) in self.s_pick_btns.items():
            on = cat == self.s_cat.get()
            b.configure(style="NavOn.TButton" if on else "Nav.Toolbutton")

    def _simple_pick(self):
        self._simple_mark()
        self.ui["simple_cat"] = self.s_cat.get()
        self._simple_cat_options()
        self._simple_next()

    def _simple_next(self):
        s = self._simple_settings()
        self._simple_render(s, random.choice(s["styles"]), random.randrange(10 ** 6, 10 ** 7), 0)

    def _simple_colors(self):
        if not self.s_cur:
            return self._simple_next()
        c = self.s_cur
        self._simple_render(c["s"], c["style"], c["seed"], random.randrange(1, 10 ** 7))

    def _simple_back(self):
        if len(self.s_hist) < 2:
            return
        self.s_hist.pop()
        self.s_gen += 1
        self._simple_got(self.s_gen, self.s_hist.pop())

    def _simple_render(self, s, style, seed, color_seed):
        self.s_gen += 1
        gen = self.s_gen
        if color_seed:
            s = dict(s, params=dict(s["params"], color_seed=color_seed))
        self.s_info.configure(text="Drawing…")
        self.s_kw.configure(text="")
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
        self.s_hist.append(cur)
        del self.s_hist[:-40]
        self._simple_show()
        self._simple_meta_text()

    def _simple_meta(self, c):
        return dict(c["meta"], **{k: v for k, v in (c.get("meta_override") or {}).items() if v})

    def _simple_meta_text(self):
        c = self.s_cur
        if not c:
            return
        m = self._simple_meta(c)
        kept = any(self._same(k, c) for k in self.s_kept)
        style_lab = batch.CATEGORIES[c["s"]["category"]][1].STYLES.get(c["style"], c["style"])
        self.s_info.configure(text=("✔ Kept · " if kept else "") + m["title"])
        self.s_kw.configure(text=f"{style_lab}  ·  {len(m.get('keywords', []))} keywords: " + ", ".join(m.get("keywords", [])[:10]) + " …"
                            + ("   ✎ edited" if c.get("meta_override") else ""))

    def _simple_edit_meta(self):
        c = self.s_cur
        if not c:
            return

        def save(m):
            c["meta_override"] = m
            for k in self.s_kept:
                if self._same(k, c):
                    k["meta_override"] = m
            self._simple_meta_text()
        self._meta_editor(self._simple_meta(c), save)

    def _simple_show(self):
        cv = self.s_canvas
        cv.delete("all")
        if not self.s_cur:
            return
        cw, ch = max(50, cv.winfo_width()), max(50, cv.winfo_height())
        im = self.s_cur["img"].copy()
        im.thumbnail((cw - 24, ch - 24))
        self._s_photo = ImageTk.PhotoImage(im)
        cv.create_image(cw // 2, ch // 2, image=self._s_photo)
        if any(self._same(k, self.s_cur) for k in self.s_kept):
            x, y = cw // 2 + im.width // 2 - 14, ch // 2 - im.height // 2 + 14
            cv.create_oval(x - 26, y - 4, x + 4, y + 26, fill="#2fbf71", outline="")
            cv.create_text(x - 11, y + 11, text="✔", fill="white", font=("Segoe UI Semibold", 12))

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
            self.s_kept_cv.yview_moveto(1.0)
        self._simple_next()

    def _simple_kept_pos(self, i):
        cols, tw, th = self.KEPT_COLS, self.KEPT_TW, self.KEPT_TH
        cw = max(self.s_kept_cv.winfo_width(), 2 * tw + 20)
        gap = (cw - cols * tw) // (cols + 1)
        return gap + (i % cols) * (tw + gap), 8 + (i // cols) * (th + 8)

    def _simple_draw_kept(self):
        cv = self.s_kept_cv
        cv.delete("all")
        self._s_thumbs = []
        n = len(self.s_kept)
        self.s_kept_lbl.configure(text=f"KEPT  ·  {n}")
        if not n:
            cv.create_text(max(cv.winfo_width(), 300) // 2, 90, text="Nothing kept yet.\n\nPress 👍 Keep (or Enter)\non designs you like.",
                           fill="#888888", font=("Segoe UI", 10), justify="center")
            cv.configure(scrollregion=(0, 0, 0, 0))
            return
        for i, c in enumerate(self.s_kept):
            im = c["img"].copy()
            im.thumbnail((self.KEPT_TW, self.KEPT_TH))
            ph = ImageTk.PhotoImage(im)
            self._s_thumbs.append(ph)
            x, y = self._simple_kept_pos(i)
            cv.create_image(x + self.KEPT_TW // 2, y + self.KEPT_TH // 2, image=ph)
        x, y = self._simple_kept_pos(n - 1)
        cv.configure(scrollregion=(0, 0, cv.winfo_width(), y + self.KEPT_TH + 8))

    def _simple_kept_index(self, e):
        cv = self.s_kept_cv
        ex, ey = cv.canvasx(e.x), cv.canvasy(e.y)
        for i in range(len(self.s_kept)):
            x, y = self._simple_kept_pos(i)
            if x <= ex <= x + self.KEPT_TW and y <= ey <= y + self.KEPT_TH:
                return i
        return None

    def _simple_kept_hover(self, e):
        cv = self.s_kept_cv
        cv.delete("hover")
        i = self._simple_kept_index(e)
        if i is None:
            return
        x, y = self._simple_kept_pos(i)
        cv.create_rectangle(x, y, x + self.KEPT_TW, y + self.KEPT_TH, outline="#e5484d", width=2, tags="hover")
        cv.create_oval(x + self.KEPT_TW - 24, y + 4, x + self.KEPT_TW - 4, y + 24, fill="#e5484d", outline="", tags="hover")
        cv.create_text(x + self.KEPT_TW - 14, y + 14, text="✕", fill="white", font=("Segoe UI Semibold", 9), tags="hover")

    def _simple_unkeep(self, e):
        i = self._simple_kept_index(e)
        if i is not None:
            del self.s_kept[i]
            self._simple_draw_kept()
            self._simple_show()
            self._simple_meta_text()

    def _simple_clear_kept(self):
        if self.s_kept and messagebox.askyesno("Vector Studio", f"Remove all {len(self.s_kept)} kept designs?"):
            self.s_kept = []
            self._simple_draw_kept()
            self._simple_show()
            self._simple_meta_text()

    # ------------------------------------------------------------- save / auto / upload
    def _simple_save_sites(self):
        self.ui["sites"] = [s for s, v in self.site_vars.items() if v.get()]
        from vsg import jobs
        jobs._save("ui.json", self.ui)

    def _simple_save(self):
        if not self.s_kept:
            messagebox.showinfo("Vector Studio", "Nothing kept yet.\n\nPress 👍 Keep on the designs you like, then Save.")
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
                          "sig": (compliance.dhash(th), compliance.color_sig(th)), "thumb": th, "meta_override": c.get("meta_override")})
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
            "1. Pick what you want to make on the left. The bar above the picture narrows it down: one style, "
            "a color mood, the shape, a holiday, and for maps, calendars, patterns and icons a few extra choices.\n\n"
            "2. A design appears. Like it? Press 👍 Keep (or Enter). Don't? Press ⏭ Another (or Space). "
            "🎨 gives the same design in new colors (or C), ◀ goes back (or Backspace). "
            "✎ Edit title & keywords changes the words it will be uploaded with.\n\n"
            "3. Tick the sites you sell on and press 💾 Save. Titles, keywords, sizes and the spreadsheets for each "
            "site are done for you, following each site's rules.\n\n"
            "Lazy option: ⚡ Make a batch for me makes a whole batch without picking.\n\n"
            "Want every knob and setting? Press ⚙ Advanced mode. You can switch back any time."))
