"""The Create page: browse designs one at a time, keep the ones you like, save or review a batch.

1. Pick what to make.  2. Keep the ones you like.  3. Save them for the sites you sell on.
Everything else uses safe defaults that pass every site's rules; the other pages have the rest."""
import datetime
import os
import random
import threading
import time
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk, messagebox

from PIL import Image, ImageTk

from vsg import fonts, batch, groups, params, seasons, compliance, palettes, ratings, shuffle, underground
from vsg import sites as SITES
from vsg.export import render

from more_ui import FAVORITES, OWN_COLORS, _KNOB as KNOBS

ANYTHING = "Anything"
VIDEO = "Video scenes"          # only designs that make a real video (they move on their own, or seamless patterns)
PICKS = [
    ("🎲", "Anything", ANYTHING),
    ("🌟", "Favorites", FAVORITES),
    ("🎞", "Video scenes", VIDEO),
    ("🎨", "Retro & abstract", "Retro 3D & dither"),
    ("🔷", "Logos", "Logo symbols"),
    ("🤘", "Metal logos", "Metal band logos"),
    ("🎨", "Graffiti", "Graffiti writing"),
    ("💎", "Bling letters", "Bling lettering"),
    ("🦋", "2000s glitter", "Glitter graphics (2000s)"),
    ("💰", "Gangster glitter", "Gangster glitter"),
    ("🫧", "Holographic", "Holographic foil"),
    ("🕷", "Underground", "Underground"),
    ("💘", "Valentine's", "Valentine's Day"),
    ("🎉", "Holiday scenes", "Holiday scenes"),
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
    ("📝", "Planners", "Planners & lists"),
    ("📦", "Collections", "Collections & stickers"),
    ("💌", "Cards", "Cards & invitations"),
    ("🏆", "Emblems", "Emblems & certificates"),
    ("🌀", "Mandalas", "Mandalas & geometric"),
    ("🗺", "Fantasy maps", "Fantasy & treasure maps"),
    ("✏", "Worksheets", "Kids worksheets"),
    ("💍", "Wedding", "Wedding stationery"),
    ("📻", "Posters", "Retro posters"),
    ("🏟", "Sports fields", "Sports fields & plays"),
    ("🏈", "Fantasy football", "Fantasy football"),
    ("🏷", "Labels", "Packaging labels"),
    ("♈", "Zodiac", "Zodiac & astrology"),
    ("📱", "Highlights", "Social media highlights"),
    ("🧊", "3D icons", "3D icons & shapes"),
    ("🎀", "Borders", "Borders & design elements"),
    ("🌈", "Modern backgrounds", "Modern abstract backgrounds"),
    ("📰", "Tech news", "Tech news"),
    ("🎄", "Christmas", "Christmas"),
    ("🏮", "Paper cut holidays", "Holidays (paper cut)"),
    ("🎍", "Japan", "Japanese New Year & seasons"),
    ("🏳", "Flags", "Flags of the world"),
    ("🧑‍💼", "People", "People & concept scenes"),
    ("🕺", "Pop figures", "Pop graffiti figures"),
    ("🎭", "Face art", "Abstract face art"),
    ("🙋", "Characters", "Character styles"),
    ("🔥", "Trending sets", "Trending element sets"),
    ("🐣", "Spring", "Spring holidays"),
    ("🎰", "Casino", "Casino & games"),
    ("👶", "Family", "Family & baby"),
    ("🎣", "Hobbies", "Hobbies & lifestyle"),
]


def _nav_rows():
    """The list at the left: the three that go across everything, then the categories under their headings (vsg/groups.py)."""
    look = {c: (e, n) for e, n, c in PICKS}
    rows = [p for p in PICKS if p[2] not in batch.CATEGORIES]
    for head, cats in groups.sections():
        rows += [("", head, None)] + [(*look.get(c, ("▫", c)), c) for c in cats]
    return rows


NO_HOLIDAY = "No holiday"
RANDOM_HOLIDAY = "🎲 Random holiday"
BG_OPTS = {"Auto": "palette", "Light": "light", "White": "white", "Dark": "dark"}
DETAIL_OPTS = {"Hardly any": 0.4, "Less": 0.7, "Normal": 1.0, "More": 1.4, "Lots": 1.9, "Extreme": 2.5}
SCALE_OPTS = {"Tiny": 0.4, "Smaller": 0.75, "Normal": 1.0, "Bigger": 1.35, "Huge": 2.0, "Extreme": 2.5}
AFTER_KEEP = ["Smart", "New design", "Same design, new colors"]
ANY_STYLE = "Any style"
ANY_COLORS = "Any colors"
DIALS = {"lt_spikes": (0.0, 6.0), "lt_wings": (0.0, 6.0), "lt_weight": (0.3, 3.5), "lt_drips": (0.0, 7.0), "lt_wild": (0.0, 6.0), "ug_bleed": (0.0, 2.6), "ug_curl": (0.0, 3.0), "ug_grit": (0.0, 3.0),
         "bd_edge": (0.2, 3.0), "bd_space": (0.0, 4.0), "bd_slant": (0.0, 2.0), "bd_cut": (0.0, 2.5), "bd_fire": (0.0, 5.0), "bd_grain": (0.0, 3.0), "bd_glow": (0.0, 3.0), "bd_ray": (0.2, 4.0)}
NEXT_YEAR = "Next year"



def _fmt_secs(sec):
    sec = int(max(0, sec))
    if sec < 90:
        return f"{sec} s"
    if sec < 3600:
        return f"{sec // 60} min {sec % 60:02d} s"
    return f"{sec // 3600} h {sec % 3600 // 60:02d} min"

class _MenuEntry:
    """Lets code that set a button's text set a menu entry's label instead."""
    def __init__(self, menu, index):
        self.menu, self.index = menu, index

    def configure(self, text=None, **kw):
        if text is not None:
            self.menu.entryconfigure(self.index, label=text)
    config = configure


# styles of liquid, and the finishes they can have
LIQUID = ("liquid_grid", "liquid_page", "liquid_lava", "love_liquid", "luck_liquid")
FINISHES = {"Auto (a different one every time)": "auto", "Flat color bands": "flat", "Glossy candy": "candy", "Liquid metal": "chrome", "Puffed metal foil": "foil", "Smooth gradient": "smooth", "Dithered dots": "dots", "Overprinted CMYK ink": "inks", "Neon lines": "neon"}
# categories that draw a typed word, and what their sliders are called
WORDY = ("bling_love", "bling_loveair", "bling_lovefoil", "bling_holo", "bling_holonumber", "bling_holohalloween", "bling_holoxmas", "bling_holoeaster", "bling_holoparty", "bling_holospace", "bling_holozodiac", "bling_hologadgets", "bling_holoshapes", "bling_hololucky", "bling_holozoo", "bling_holosea", "rb_word", "brick_letters", "brick_drift", "brick_volt", "brick_fire", "brick_surge", "brick_orbit", "brick_isles", "brick_echo", "brick_burst", "brick_skyline", "brick_train", "brick_sea", "brick_rows", "brick_balloons", "brick_cake", "brick_bloom", "brick_parade", "brick_fireworks", "toy_plush", "toy_treats", "toy_domino", "toy_beads", "toy_pegs", "toy_balls", "toy_cubes", "brick_sign", "grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "ink_words", "liquid_mind", "metal_own", "phantom_grind", "grind_haze", "whirl_worlds", "glow_word", "linked_letters", "love_phantom", "luck_phantom", "egg_phantom", "phantom_motion", "tiny_signs", "lava_poster", "type_space", "sticker_words", "hidden_lines", "filled_letters", "foil_cone", "love_foil", "luck_foil", "party_letters", "foil_letters", "word_wall", "letter_blocks", "word_town", "echo_wire", "echo_warp", "echo_grain", "echo_heads", "echo_forms", "echo_clowns", "echo_hands", "echo_fruit", "echo_beasts", "echo_snacks", "echo_eyes", "echo_love", "echo_bots", "echo_luck", "brutal_love", "brutal_luck", "word_arrows", "echo_aliens", "signal_sheet", "signal_cmyk", "last_warning", "blob_type", "lava_type")                  # single styles that can draw a typed word
LETTERING = {
    "Metal band logos": (("lt_spikes", "Spikes"), ("lt_wings", "Horns & wings"), ("lt_weight", "Thickness"), ("lt_drips", "Drips"), ("lt_wild", "Wildness")),
    "Graffiti writing": (("lt_spikes", "Sharpness"), ("lt_wings", "Arrows & tails"), ("lt_weight", "Thickness"), ("lt_drips", "Drips"), ("lt_wild", "Wildness")),
    "Glitter graphics (2000s)": (("lt_spikes", "Size of the grains"), ("lt_wild", "Sparkles"), ("lt_drips", "Width of the edge"), ("lt_weight", "Thickness"), ("lt_wings", "How crooked")),
    "Gangster glitter": (("lt_spikes", "Size of the grains"), ("lt_wild", "Sparkles"), ("lt_drips", "Width of the edge"), ("lt_weight", "Thickness"), ("lt_wings", "How crooked")),
    "Bling lettering": (("lt_spikes", "Size of the stones"), ("lt_wings", "How far it bends"), ("lt_weight", "Thickness"), ("lt_drips", "Depth of the block"), ("lt_wild", "Sparkles"),
                       ("bd_edge", "Width of the edge"), ("bd_space", "Room between letters"), ("bd_slant", "Slant (left, right)"), ("bd_cut", "Light and dark stones"), ("bd_fire", "Flashes of color"), ("bd_grain", "Grain of the metal"), ("bd_glow", "Glow"), ("bd_ray", "Length of the sparkles")),
}
# drawings with sliders like those of the letterings, but no word to type; every style has its own (underground.DIALS)
SLIDERS = {"Underground": underground.ALL_DIALS}


class SimpleMode:
    """Mixed into App. Uses App's shared settings (sites, output folder) and worker thread."""

    KEPT_COLS, KEPT_TW, KEPT_TH = 2, 136, 88

    # ------------------------------------------------------------- build
    def _build_simple(self):
        self._more_init()
        self.s_kept = []
        self.s_cur = None
        self.s_gen = 0
        self.s_hist = []           # designs shown, for ◀ Back
        self.s_cat = tk.StringVar(value=self.ui.get("simple_cat", ANYTHING))
        if self.s_cat.get() not in batch.CATEGORIES and self.s_cat.get() not in (ANYTHING, VIDEO, FAVORITES):
            self.s_cat.set(ANYTHING)
        self.s_holiday = tk.StringVar(value=NO_HOLIDAY)
        self.s_auto_n = tk.StringVar(value="20")
        self.s_style = tk.StringVar(value=ANY_STYLE)
        self.s_group = tk.StringVar(value=groups.EVERY)      # of the styles of a big category
        self.s_mood = tk.StringVar(value=ANY_COLORS)
        self.s_size = tk.StringVar(value=next(iter(batch.RATIOS)))
        self.s_place = tk.StringVar(value="")
        self.s_word = tk.StringVar(value="")
        self.s_finish = tk.StringVar(value=next(iter(FINISHES)))
        self.s_dials = {k: tk.DoubleVar(value=1.0) for k in DIALS}
        self._s_word_job = None
        self.s_year = tk.StringVar(value=NEXT_YEAR)
        self.s_week = tk.StringVar(value="auto")
        self.s_layout = tk.StringVar(value="auto")
        self.s_theme = tk.StringVar(value="(any)")
        from vsg import deskback, winmove
        from vsg import sway
        self.s_logo_move = tk.StringVar(value=sway.MOVES.get(self.ui.get("logo_move", "auto"), sway.MOVES["auto"]))
        self.s_wins = {key: (tk.StringVar(value=names.get(self.ui.get(key, "auto"), names["auto"])), names) for key, names in (("vid_windows", winmove.WAYS), ("vid_winback", deskback.KINDS))}
        self.s_bg = tk.StringVar(value="Auto")
        self.s_font = tk.StringVar(value=self.ui.get("simple_font", next(iter(fonts.OPTIONS))))
        self.s_detail = tk.StringVar(value="Normal")
        self.s_scale = tk.StringVar(value="Normal")
        self.s_mixit = tk.BooleanVar(value=self.ui.get("simple_mix", True))
        self.s_custom = tk.BooleanVar(value=self.ui.get("simple_custom", False))
        self.s_after = tk.StringVar(value=self.ui.get("simple_after", "Smart"))
        self._s_saving = False

        f = self.simple_frame = ttk.Frame(self.pages)
        f.columnconfigure(1, weight=1)
        f.rowconfigure(0, weight=1)

        # ---- left: what to make
        left = self.s_left = ttk.Frame(f)
        left.grid(row=0, column=0, sticky="ns")
        nav = self.s_nav_box = ttk.Frame(left, padding=(12, 10, 6, 10))
        nav.pack(side="left", fill="y")
        ttk.Label(nav, text="WHAT TO MAKE", style="Caps.TLabel").pack(anchor="w", padx=4, pady=(0, 6))
        from fastui import NavList
        self.s_nav = NavList(nav, _nav_rows(), self.s_cat, self._simple_pick, self.dark)
        self.s_nav.pack(fill="y", expand=True)

        # ---- centre: options, preview, actions
        mid = ttk.Frame(f, padding=(10, 10, 10, 10))
        mid.grid(row=0, column=1, sticky="nsew")
        mid.columnconfigure(0, weight=1)
        mid.rowconfigure(3, weight=1)
        self.s_soon = None
        top = ttk.Frame(mid)
        top.grid(row=0, column=0, sticky="ew")
        self._find_build(top)
        hd = self.s_head_bar = ttk.Frame(top)
        hd.pack(fill="x")
        hd.columnconfigure(0, weight=1)
        ht = ttk.Frame(hd, height=tkfont.Font(family="Segoe UI Semibold", size=17).metrics("linespace") + 6)
        ht.grid(row=0, column=0, sticky="ew")
        ht.pack_propagate(False)                  # a long title is cut off; nothing beside it moves
        self.s_head = ttk.Label(ht, text="", style="Title.TLabel")
        self.s_head.pack(side="left")
        self.s_head_hint = ttk.Label(ht, text="", style="Hint.TLabel")
        self.s_head_hint.pack(side="left", padx=10, pady=(6, 0))
        up = seasons.make_now(datetime.date.today().month, *seasons.LEAD_MONTHS)
        if up:
            lab = seasons.SEASONS[up[0]]["label"]
            b = self.s_soon = ttk.Label(hd, text=f"💡 Sells soon: {lab}", style="Accent.TLabel", cursor="hand2")
            b.grid(row=0, column=1, padx=8)
            b.bind("<Button-1>", lambda e, l=lab: (self.s_holiday.set(l), self._simple_next()))

        # the options: columns of equal width, so nothing moves when a choice has a longer name
        opts = self.s_opts = ttk.Frame(mid)
        opts.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        opts.columnconfigure(0, weight=1)
        o1 = ttk.Frame(opts)
        o1.grid(row=0, column=0, sticky="ew")
        self.s_style_cb = self._s_opt(o1, "Style", self.s_style)
        cb = self._s_opt(o1, "Colors", self.s_mood, [ANY_COLORS, OWN_COLORS] + [m for m in palettes.MOODS if m != "random"])
        cb.pack_forget()
        ttk.Button(cb.master, text="🎨", width=3, command=self._paint_turn).pack(side="right", padx=(2, 0))
        cb.pack(side="left", fill="x", expand=True)
        self.s_size_cb = self._s_opt(o1, "Aspect ratio", self.s_size, list(batch.RATIOS))
        self._s_opt(o1, "Holiday", self.s_holiday, [NO_HOLIDAY, RANDOM_HOLIDAY] + [x["label"] for x in seasons.SEASONS.values()])
        bx = ttk.Frame(o1)
        ttk.Label(bx, text="Combine with", style="Hint.TLabel").pack(anchor="w")
        bl = ttk.Frame(bx)
        bl.pack(fill="x")
        self.s_blend, self.s_blend_way = [], "auto"
        self.s_blend_x = ttk.Button(bl, text="✕", width=2, command=lambda: self._blend_set([], self.s_blend_way))
        self.s_blend_x.pack(side="right", padx=(2, 0))
        self.s_blend_btn = ttk.Button(bl, text="", width=8, command=self._blend_dialog)
        self.s_blend_btn.pack(side="left", fill="x", expand=True)

        ln = ttk.Frame(opts)                      # one line of a fixed height: what only this category has, and More options
        ln.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        ln.columnconfigure(0, weight=1)
        self.s_line = ttk.Frame(ln)
        self.s_line.grid(row=0, column=0, sticky="nsew")
        self.s_line.pack_propagate(False)
        more = ttk.Button(ln, text="", width=15)
        more.grid(row=0, column=1, sticky="e")

        o2 = ttk.Frame(opts)
        o2.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        o2.columnconfigure(0, weight=1)
        og = ttk.Frame(o2)
        og.grid(row=0, column=0, sticky="ew")
        for lab, var, vals in (("Background", self.s_bg, list(BG_OPTS)), ("Detail", self.s_detail, list(DETAIL_OPTS)), ("Shape size", self.s_scale, list(SCALE_OPTS)),
                               ("Font", self.s_font, list(fonts.OPTIONS)), ("After 👍 Keep", self.s_after, AFTER_KEEP)):
            self._s_opt(og, lab, var, vals)

        def more_opts(flip=True):
            on = self.ui["simple_more"] = bool(self.ui.get("simple_more", False)) != flip
            (o2.grid if on else o2.grid_remove)()
            more.configure(text="Fewer options ▴" if on else "More options ▾")
        more.configure(command=more_opts)
        more_opts(False)
        self.s_font.trace_add("write", lambda *a: self.ui.__setitem__("simple_font", self.s_font.get()))
        cf = ttk.Frame(o2)
        cf.grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Checkbutton(cf, text="🎲 Mix it up", variable=self.s_mixit,
                        command=lambda: self.ui.__setitem__("simple_mix", self.s_mixit.get())).pack(side="left", padx=(0, 14))

        self.s_icons = tk.BooleanVar(value=not batch.icons_rest())

        def icons():
            self.ui["icons_too"] = self.s_icons.get()
            os.environ["VS_ICONS"] = "1" if self.s_icons.get() else "0"
            from vsg import jobs
            jobs._save("ui.json", self.ui)
        ttk.Checkbutton(cf, text="Icons too", variable=self.s_icons, command=icons).pack(side="left", padx=(0, 14))

        def custom():
            self.ui["simple_custom"] = self.s_custom.get()
            self._simple_opt_changed("same")
        ttk.Checkbutton(cf, text="Use my Customize settings", variable=self.s_custom, command=custom).pack(side="left")
        ttk.Button(cf, text="🎛 Customize…", command=lambda: self._go("Customize")).pack(side="left", padx=8)
        self.s_hidden_btn = ttk.Button(cf, text=f"🚫 Hidden styles ({len(ratings.HIDDEN)})…" if ratings.HIDDEN else "🚫 Hidden styles…", command=self._hidden_dialog)
        self.s_hidden_btn.pack(side="left")
        self.s_after.trace_add("write", lambda *a: self.ui.__setitem__("simple_after", self.s_after.get()))
        ex = self.s_extra = ttk.Frame(opts)       # what needs more room: words, sliders, places
        ex.grid(row=3, column=0, sticky="ew")
        self._s_columns(o1)
        self._s_columns(og)

        card = ttk.Frame(mid, style="Card.TFrame", padding=1)
        card.grid(row=3, column=0, sticky="nsew", pady=(10, 8))
        self.s_canvas = tk.Canvas(card, highlightthickness=0, bg=self.canvas_bg)
        self.s_canvas.pack(fill="both", expand=True)
        self.s_canvas.bind("<Configure>", lambda e: self._simple_show_soon())
        self.s_canvas.bind("<Button-1>", self._simple_logo_click)

        btns = ttk.Frame(mid)
        btns.grid(row=4, column=0, sticky="ew")
        btns.columnconfigure(0, weight=0)
        btns.columnconfigure((1, 2, 3, 4), weight=1, uniform="b")
        ttk.Button(btns, text="◀", width=4, style="Big.TButton", command=self._simple_back).grid(row=0, column=0, sticky="ns", padx=(0, 4))
        self.s_next_btn = ttk.Button(btns, text="", style="Big.TButton", command=self._simple_next)
        self.s_next_btn.grid(row=0, column=1, sticky="ew", padx=4)
        self.s_col_btn = ttk.Button(btns, text="", style="Big.TButton", command=self._simple_colors)
        self.s_col_btn.grid(row=0, column=2, sticky="ew", padx=4)
        self.s_same_btn = ttk.Button(btns, text="", style="Big.TButton", command=self._more_colors)      # other designs, the same colors
        self.s_same_btn.grid(row=0, column=3, sticky="ew", padx=4)
        self.s_keep_btn = ttk.Button(btns, text="", style="BigAccent.TButton", command=self._simple_keep)
        self.s_keep_btn.grid(row=0, column=4, sticky="ew", padx=(4, 0))
        self._s_small = None

        def words(e):           # a narrow window: the words without the keys and pictures, so none is cut off
            if (e.width < 920) != self._s_small:
                self._s_small = e.width < 920
                self._s_btn_words()
        btns.bind("<Configure>", words, add="+")
        self._s_btn_words()

        lg = self.s_logo_row = ttk.Frame(mid)     # only for logos: work on with the one on screen
        lg.grid(row=7, column=0, sticky="ew", pady=(6, 0))
        self.s_logo_btns = []
        for txt, st in (("✨ More like this", "symbol_like"), ("🎭 12 looks", "symbol_looks"), ("🎨 Color board", "symbol_board"), ("📐 On a grid", "symbol_plan"), ("⬛ Just this logo", "symbol_one")):
            b = ttk.Button(lg, text=txt, command=lambda v=st: self._simple_logo(v))
            b.pack(side="left", padx=(0, 6))
            self.s_logo_btns.append(b)
        self.s_logo_hint = ttk.Label(lg, text="Click any logo in a set to open it on its own.", style="Hint.TLabel")
        lg.grid_remove()

        rr = ttk.Frame(mid)                       # rating: arrow keys, saved to the log's ratings export
        rr.grid(row=6, column=0, sticky="ew", pady=(6, 0))
        ttk.Label(rr, text="Rate it:", style="Hint.TLabel").pack(side="left")
        for txt, sc_ in (("👎 Bad  ←", -1), ("😐 Neutral  ↑", 0), ("⭐ Good  →", 1)):
            ttk.Button(rr, text=txt, command=lambda v=sc_: self._simple_rate(v)).pack(side="left", padx=(6, 0))
        self.s_fav_btn = ttk.Button(rr, text="☆ Favorite style  F", command=self._fav_toggle)
        self.s_fav_btn.pack(side="left", padx=(16, 0))
        ttk.Button(rr, text="🎯 Use this look", command=lambda: self._use_look(self.s_cur)).pack(side="left", padx=(6, 0))
        ttk.Button(rr, text="✨ More like this  M", command=self._more_like).pack(side="left", padx=(6, 0))
        self.s_rate_lbl = ttk.Label(rr, text="", style="Hint.TLabel")
        self.s_rate_lbl.pack(side="left", padx=10)
        self._simple_rate_count()
        rr.bind("<Configure>", lambda e: self.s_rate_lbl.pack_forget() if e.width < 860 else self.s_rate_lbl.pack(side="left", padx=10))      # no half words

        tr = ttk.Frame(mid, height=2 * tkfont.Font(family="Segoe UI Semibold", size=10).metrics("linespace") + tkfont.Font(family="Segoe UI", size=9).metrics("linespace") + 8)
        tr.grid(row=5, column=0, sticky="ew", pady=(8, 0))
        tr.grid_propagate(False)                  # room for two lines of title and one of keywords, always
        tr.columnconfigure(0, weight=1)
        self.s_info = ttk.Label(tr, text="", font=("Segoe UI Semibold", 10))
        self.s_info.grid(row=0, column=0, sticky="ew")
        self.s_kw = ttk.Label(tr, text="", style="Hint.TLabel")
        self.s_kw.grid(row=1, column=0, sticky="ew")
        ttk.Button(tr, text="✎ Edit title & keywords", command=self._simple_edit_meta).grid(row=0, column=1, rowspan=2, sticky="ne", padx=(10, 0))
        tr.bind("<Configure>", lambda e: self.s_info.configure(wraplength=max(200, e.width - 200)))

        self.b_one = (card, btns, rr, tr)         # what only the one-at-a-time view shows
        self._build_browse(mid, hd)

        # ---- right: kept, sites, save
        side = ttk.Frame(f, padding=(6, 10, 14, 10), width=318)
        side.grid(row=0, column=2, sticky="ns")
        side.pack_propagate(False)
        kh = ttk.Frame(side)
        kh.pack(fill="x")
        self.s_kept_lbl = ttk.Label(kh, text="KEPT", style="Caps.TLabel")
        self.s_kept_lbl.pack(side="left")
        clr = ttk.Label(kh, text="Clear all", style="Link.TLabel", cursor="hand2")
        clr.pack(side="right")
        clr.bind("<Button-1>", lambda e: self._simple_clear_kept())
        self.s_undo_lbl = ttk.Label(kh, text="↩ Undo", style="Link.TLabel", cursor="hand2")        # shown when there is something to undo
        self.s_undo_lbl.bind("<Button-1>", lambda e: self._undo_go())
        low = ttk.Frame(side)
        low.pack(side="bottom", fill="x")
        sh_ = ttk.Frame(low)
        sh_.pack(fill="x")
        ttk.Label(sh_, text="SELL ON", style="Caps.TLabel").pack(side="left")
        chg = ttk.Label(sh_, text="Change…", style="Link.TLabel", cursor="hand2")
        chg.pack(side="right")
        chg.bind("<Button-1>", lambda e: self._go("Sites & output"))
        self.s_sites_lbl = ttk.Label(self._s_fixed(low, 2, fill="x", pady=(4, 0)), text="", wraplength=290, justify="left")
        self.s_sites_lbl.pack(anchor="nw")
        for v_ in list(self.site_vars.values()) + [self.f_png[2000], self.f_svg, self.f_pdf]:
            v_.trace_add("write", lambda *a: self._simple_sites_summary())
        for v_ in self.site_vars.values():
            v_.trace_add("write", lambda *a: self._simple_save_sites())
        self._simple_sites_summary()
        mk = ttk.Frame(low)
        mk.pack(fill="x", pady=(10, 0))
        ttk.Label(mk, text="MAKE", style="Caps.TLabel").pack(side="left")
        self.s_output = tk.StringVar(value=self.ui.get("output", "vector"))
        for val, lab in (("vector", "Vectors"), ("video", "Videos"), ("both", "Both")):
            ttk.Radiobutton(mk, text=lab, value=val, variable=self.s_output, command=self._simple_output_changed).pack(side="left", padx=(8, 0))
        self.s_motion_var = tk.BooleanVar(value=self.ui.get("motion_preview", True))
        vp = ttk.Frame(low)
        vp.pack(fill="x", pady=(4, 0))
        ttk.Button(vp, text="⚙", width=2, command=self._simple_videos).pack(side="right")      # video settings
        ttk.Checkbutton(vp, text="Video preview on the card (V)", variable=self.s_motion_var,
                        command=lambda: self._simple_motion_toggle(self.s_motion_var.get())).pack(side="left")
        self.s_save_btn = ttk.Button(low, text="💾  Save kept designs", style="BigAccent.TButton", command=self._simple_save)
        self.s_save_btn.pack(fill="x", pady=(6, 4))
        self.after_idle(self._simple_output_changed)
        ar = ttk.Frame(low)
        ar.pack(fill="x", pady=(2, 0))
        ttk.Label(ar, text="Or make").pack(side="left")
        ttk.Combobox(ar, textvariable=self.s_auto_n, values=["10", "20", "50", "100", "200"], width=4).pack(side="left", padx=4)
        ttk.Label(ar, text="like this:").pack(side="left")
        bm = ttk.Menubutton(low, text="⚡ Make a batch ▾")
        bmm = tk.Menu(bm, tearoff=0)
        bmm.add_command(label="✅ Review first (pick the keepers)", command=self._simple_review)
        bmm.add_command(label="⚡ Straight to files", command=self._simple_auto)
        bmm.add_command(label="🎸 Band pack from a name…", command=self._band_pack)
        bmm.add_command(label="🏳 Every flag in one style…", command=self._every_flag)
        bmm.add_command(label="🧩 Matching set: every shape + video…", command=self._matching_set)
        bmm.add_command(label="🎛 One look, many versions…", command=self._versions)
        bmm.add_separator()
        bmm.add_command(label="🧪 Open in Batch for more options…", command=self._simple_to_batch)
        bm["menu"] = bmm
        bm.pack(fill="x", pady=(4, 0))
        self._s_batch_menu = bmm
        self.s_auto_btn = _MenuEntry(bmm, 1)          # old name: its label follows Vectors / Videos
        lr = ttk.Frame(low)
        lr.pack(fill="x", pady=(6, 0))
        lr.columnconfigure((0, 1), weight=1, uniform="l")
        ttk.Button(lr, text="⬆  Upload…", command=self._simple_upload).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        ttk.Button(lr, text="📂  Folder", command=self._open_folder).grid(row=0, column=1, sticky="ew", padx=(3, 0))
        ttk.Button(lr, text="📱  Phone picks…", command=self._simple_import_picks).grid(row=1, column=0, sticky="ew", padx=(0, 3), pady=(6, 0))
        ttk.Button(lr, text="🎞  Videos…", command=self._simple_videos).grid(row=1, column=1, sticky="ew", padx=(3, 0), pady=(6, 0))
        ttk.Button(lr, text="🕘  Past batches…", command=self._past_open).grid(row=2, column=0, sticky="ew", padx=(0, 3), pady=(6, 0))
        ttk.Button(lr, text="🎬  Video list", command=self._vlist_open).grid(row=2, column=1, sticky="ew", padx=(3, 0), pady=(6, 0))
        self.s_pb = ttk.Progressbar(low, mode="determinate")
        self.s_pb.pack(fill="x", pady=(10, 2))
        self.s_status = ttk.Label(self._s_fixed(low, 2, fill="x"), text="", style="Hint.TLabel", wraplength=294)
        self.s_status.pack(anchor="nw")
        kc = ttk.Frame(side, style="Card.TFrame", padding=1)
        kc.pack(fill="both", expand=True, pady=(6, 10))
        self.s_kept_cv = tk.Canvas(kc, highlightthickness=0, bg=self.canvas_bg, width=294)
        ksb = ttk.Scrollbar(kc, orient="vertical", command=self.s_kept_cv.yview)
        self.s_kept_cv.configure(yscrollcommand=ksb.set)
        ksb.pack(side="right", fill="y")
        self.s_kept_cv.pack(side="left", fill="both", expand=True)
        self.s_kept_cv.bind("<Button-1>", self._simple_unkeep)
        self.s_kept_cv.bind("<Motion>", self._simple_kept_hover)
        self.s_kept_cv.bind("<Leave>", self._simple_kept_hover)
        self.s_kept_cv.bind("<Configure>", lambda e: self._simple_draw_kept())

        self.s_style.trace_add("write", lambda *a: self._simple_opt_changed("style"))
        self.s_mood.trace_add("write", lambda *a: self._simple_opt_changed("colors"))
        for v in (self.s_size, self.s_holiday, self.s_bg, self.s_detail, self.s_scale):
            v.trace_add("write", lambda *a: self._simple_opt_changed("same"))
        self.s_font.trace_add("write", lambda *a: self._b_many() and self._simple_opt_changed("same"))
        self._simple_mark()
        self._simple_cat_options()
        self._kept_load()
        self._simple_draw_kept()
        self._b_show()

    @staticmethod
    def _s_columns(frame):
        """Lay the options of a row out in columns of the same width: five beside each other, three when the window is narrow."""
        boxes, was = frame.winfo_children(), [0]

        def lay(e):
            n = 5 if e.width >= 680 else 3
            if n == was[0]:
                return
            was[0] = n
            for c in range(5):
                frame.columnconfigure(c, weight=1 if c < n else 0, uniform="o" if c < n else "")
            for i, b in enumerate(boxes):
                b.grid(row=i // n, column=i % n, sticky="ew", padx=(0 if i % n == 0 else 4, 0 if i % n == n - 1 else 4), pady=(0 if i < n else 6, 0))
        frame.bind("<Configure>", lay, add="+")

        class First:
            width = 900
        lay(First)

    def _s_btn_words(self):
        """The words on the three big buttons under a design."""
        near = getattr(self, "b_focus", None)
        for b, long, short in ((self.s_next_btn, "🔄  Another like it   Space" if near else "⏭  Another   Space", "Another"),
                               (self.s_col_btn, "🎨  New colors   C", "Colors"), (self.s_same_btn, "🖌  Same colors   X", "Same colors"), (self.s_keep_btn, "👍  Keep   Enter", "👍 Keep")):
            b.configure(text=short if self._s_small else long)

    def _s_opt(self, parent, label, var, values=None):
        box = ttk.Frame(parent)
        ttk.Label(box, text=label, style="Hint.TLabel").pack(anchor="w")
        cb = ttk.Combobox(box, textvariable=var, state="readonly", width=8, values=values or [])
        cb.pack(fill="x")
        return cb

    def _s_fixed(self, parent, lines, **pack):
        """A place of a fixed height for text that changes, so that what is around it stays where it is."""
        f = ttk.Frame(parent, height=tkfont.Font(family="Segoe UI", size=9).metrics("linespace") * lines + 4)
        f.pack_propagate(False)
        f.pack(**pack)
        return f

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
    def _simple_bind(self, on):
        many = self._b_many
        keys = {"<space>": self._simple_space, "<Return>": self._simple_enter, "c": self._simple_colors, "C": self._simple_colors,
                "<Escape>": self._b_close, "<Down>": lambda: many() and self._b_scroll(0.25),
                "<Next>": lambda: many() and self._b_scroll(0.9), "<Prior>": lambda: many() and self._b_scroll(-0.9),
                "<Home>": lambda: many() and self.b_cv.yview_moveto(0),
                "v": self._simple_motion_toggle, "V": self._simple_motion_toggle, "<Control-z>": self._undo_go, "<Control-Z>": self._undo_go,
                "f": self._fav_toggle, "F": self._fav_toggle, "m": self._more_like, "M": self._more_like, "x": self._more_colors, "X": self._more_colors,
                "<BackSpace>": self._simple_back, "<Left>": lambda: many() or self._simple_rate(-1), "<Up>": lambda: self._b_scroll(-0.25) if many() else self._simple_rate(0),
                "<Right>": lambda: many() or self._simple_rate(1)}
        for k, fn in keys.items():
            if on:
                self.bind(k, lambda e, fn=fn: None if isinstance(e.widget, (tk.Entry, ttk.Entry, ttk.Combobox, tk.Text, ttk.Spinbox)) else fn())
            else:
                self.unbind(k)
        if on:
            self._simple_keys_win_over_buttons()

    def _simple_keys_win_over_buttons(self):
        """A button, checkbox or radio button that was clicked keeps keyboard focus, and Tk then lets Space (and Enter)
        press it as well: Space made a new design AND flipped the checkbox (video preview on, off, on...). In Simple
        mode those widgets don't take focus, and Space / Enter go only to 'new design' / 'keep'."""
        tag = "VSSimpleKeys"
        self.bind_class(tag, "<space>", lambda e: (self._simple_space(), "break")[1])
        self.bind_class(tag, "<Return>", lambda e: (self._simple_enter(), "break")[1])
        self.bind_class(tag, "<ButtonRelease-1>", lambda e: self.after_idle(self.focus_set), add="+")
        kinds = (ttk.Button, ttk.Checkbutton, ttk.Radiobutton, tk.Button, tk.Checkbutton, tk.Radiobutton)
        todo = [getattr(self, "simple_frame", None)]
        while todo:
            w = todo.pop()
            if w is None:
                continue
            todo.extend(w.winfo_children())
            if isinstance(w, kinds):
                try:
                    w.configure(takefocus=0)
                except tk.TclError:
                    pass
                tags = w.bindtags()
                if tag not in tags:
                    w.bindtags((tag,) + tuple(tags))

    def _simple_space(self):
        self._b_scroll(0.9) if self._b_many() else self._simple_next()

    def _simple_enter(self):
        self._b_key("keep") if self._b_many() else self._simple_keep()

    def _simple_on(self):
        return self.pages.current is getattr(self, "tab_create", None)

    # ------------------------------------------------------------- options
    def _simple_mod(self):
        return batch.CATEGORIES[self.s_cat.get()]

    def _s_show_mix(self):
        if getattr(self, "s_cat", None) is None or self.s_cat.get() != ANYTHING:
            return
        m = batch.mix_summary(self._cat_mix() or {}) if hasattr(self, "_cat_mix") else batch.mix_summary(self.ui.get("cat_weights"))
        nm = self.ui.get("mix_preset") or ""
        self.s_head_hint.configure(text=(f"{nm}: {m}" if nm else f"your mix: {m}") if m else
                                   f"a random one of {len(batch.CATEGORIES)} categories each time")

    def _simple_cat_options(self):
        """Refill the style and shape lists and show the options that only some categories have."""
        cat = self.s_cat.get()
        emo, name = next(((e, n) for e, n, c in PICKS if c == cat), ("", cat))
        self.s_head.configure(text=f"{emo}  {cat}")
        self._blend_text()
        if hasattr(self, "s_auto_btn"):
            self.s_auto_btn.configure(text="🎞 Make videos" if cat == VIDEO else "⚡ Straight to files")
        self._fav_show()
        if cat in (ANYTHING, VIDEO, FAVORITES):   # a random category for every design: only the shared options apply
            if cat == VIDEO:
                n = len(self._video_pairs())
                self.s_head_hint.configure(text=f"only scenes that move or loop: {n} styles · keep the ones you like, then 🎞 Videos…, "
                                                "or make a batch of videos straight away")
            elif cat == FAVORITES:
                self._s_fav_hint()
            else:
                self._s_show_mix()
            if cat == FAVORITES:
                self._s_fill_styles()
            else:
                self._s_style_keys, self._s_style_cats = {ANY_STYLE: None}, {}
                self.s_style_cb.configure(values=[ANY_STYLE])
            self._s_busy_opts = True
            self.s_style.set(ANY_STYLE)
            self.s_size_cb.configure(state="readonly")
            self._s_busy_opts = False
            for w in self.s_extra.winfo_children() + self.s_line.winfo_children():
                w.destroy()
            self.s_extra.configure(height=1)          # an emptied frame keeps its old height otherwise
            if cat == VIDEO:
                self._s_windows_line()
            else:
                self._s_panel_button()
            if cat == FAVORITES:
                ttk.Label(self.s_line, text="Press F over any design to add or remove its style. Pick just one of them in the Style menu.", style="Hint.TLabel").pack(side="left")
            if cat == ANYTHING:
                from vsg import mixes
                qv = tk.StringVar(value=self.ui.get("mix_preset") if self.ui.get("mix_preset") in mixes.PRESETS else "Custom mix")
                qcb = ttk.Combobox(self.s_line, textvariable=qv, values=list(mixes.PRESETS), state="readonly", width=20)
                qcb.pack(side="left")
                qcb.bind("<<ComboboxSelected>>", lambda e: (self._use_mix_preset(qv.get()), self._simple_next()))
                ttk.Button(self.s_line, text="⚖ Choose…", command=lambda: self._edit_cat_mix(after=self._simple_next)).pack(side="left", padx=(6, 0))
            self._panel_sync()
            self._simple_looks_box()
            return
        _kind, mod = self._simple_mod()
        n = len([k for k in mod.STYLES if k != "festive"])
        V = self._vid_only()
        moving = [k for k in mod.STYLES if k in V.get(cat, ())] if V is not None else []
        self.s_head_hint.configure(text=f"{n} styles" if V is None else f"{len(moving)} of {n} styles make a video" if moving else "none of these make a video: showing all")
        if getattr(self, "_s_group_cat", None) != cat:
            self._s_group_cat = cat
            self.s_group.set(groups.EVERY)
        self._s_fill_styles()
        self._s_busy_opts = True
        self.s_style.set(ANY_STYLE)
        self.s_size_cb.configure(state="readonly")
        self._s_busy_opts = False
        for w in self.s_extra.winfo_children() + self.s_line.winfo_children():
            w.destroy()
        self.s_extra.configure(height=1)
        if groups.names(cat):
            gb = ttk.Frame(self.s_extra)
            gb.pack(fill="x", pady=(8, 0))
            ttk.Label(gb, text="Group", style="Hint.TLabel").pack(side="left", padx=(0, 6))
            cb = ttk.Combobox(gb, textvariable=self.s_group, state="readonly", width=32, height=16, values=[groups.EVERY] + groups.names(cat))
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>", lambda e: self._s_group_turn())
            self.s_group_say = ttk.Label(gb, text="", style="Hint.TLabel")
            self.s_group_say.pack(side="left", padx=10)
            self._s_group_text()
        row = ttk.Frame(self.s_extra)
        row.pack(fill="x", pady=(8, 0))

        def opt(label, var, values, width=14):
            ttk.Label(self.s_line, text=label, style="Hint.TLabel").pack(side="left", padx=(0, 6))
            cb = ttk.Combobox(self.s_line, textvariable=var, state="readonly", width=width, values=values)
            cb.pack(side="left", padx=(0, 14))
            cb.bind("<<ComboboxSelected>>", lambda e: self._simple_next())
        if cat not in LETTERING and cat not in SLIDERS:
            self._s_panel_button()
        if cat == "Flags of the world":
            ttk.Button(self.s_line, text="🏳 Every flag in one style…", command=self._every_flag).pack(side="left")
        elif cat == "World maps":
            box = ttk.Frame(row)
            box.pack(side="left")
            ttk.Label(box, text="Map of a place (optional) - any city, country, sea, strait or island", style="Hint.TLabel").pack(anchor="w")
            pr = ttk.Frame(box)
            pr.pack(anchor="w")
            ttk.Entry(pr, textvariable=self.s_place, width=28, state="readonly").pack(side="left")
            ttk.Button(pr, text="🔍 Find a place", command=lambda: self._place_search(self.s_place, self._simple_place_picked)).pack(side="left", padx=4)
            ttk.Button(pr, text="✕", width=3, command=lambda: (self.s_place.set(""), self._simple_next())).pack(side="left")
        elif cat in LETTERING:
            box = ttk.Frame(row)
            box.pack(side="left", anchor="n")
            ttk.Label(box, text="Word or name (optional) - empty = a surprise", style="Hint.TLabel").pack(anchor="w")
            pr = ttk.Frame(box)
            pr.pack(anchor="w")
            en = ttk.Entry(pr, textvariable=self.s_word, width=28)
            en.pack(side="left")
            en.bind("<KeyRelease>", self._simple_word_typed)
            ttk.Button(pr, text="✕", width=3, command=lambda: (self.s_word.set(""), self._simple_word_go())).pack(side="left", padx=4)
            if cat not in ("Bling lettering", "Glitter graphics (2000s)", "Gangster glitter"):
                ttk.Button(pr, text="🎸 Band pack…", command=self._band_pack).pack(side="left", padx=(4, 0))
            ttk.Label(box, text="A / starts a new line: BIG MONEY / WORLD / TOUR. No names of real artists on designs you sell." if cat in ("Bling lettering", "Glitter graphics (2000s)", "Gangster glitter") else "Letters and numbers; short names look best. For designs you sell, don't use the name of a real band.", style="Hint.TLabel").pack(anchor="w")
            self._fx_turn()
            self._s_logo_line()
        elif cat in SLIDERS:
            self._s_logo_line()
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
        elif cat in ("Tech & digital", "Retro 3D & dither"):
            self._s_windows_line()
        if not row.winfo_children():
            row.destroy()
        if len(self.s_line.winfo_children()) < 2:
            ttk.Label(self.s_line, text="Click a design to look at it closer.", style="Hint.TLabel").pack(side="left")
        self._panel_sync()
        self._simple_looks_box()                                              # (their rows went with the rest)

    def _s_logo_line(self):
        """What the lettering or sign does in a video: turn in 3D, spin, hover, or lie still under a moving camera."""
        from vsg import sway
        ttk.Label(self.s_line, text="In videos the logo does", style="Hint.TLabel").pack(side="left", padx=(0, 6))
        var = self.s_logo_move
        def ways():                                                           # only letters set with stones can do all of it
            jewel = self.s_cat.get() == "Bling lettering" or self.s_cat.get() == "Metal band logos" and self._metal_now().get("bling_on", "none") != "none"
            return [v for k, v in sway.MOVES.items() if (k not in sway.SHOWS or jewel) and (k not in sway.SPINS or self.s_cat.get() == "Underground")]
        cb = ttk.Combobox(self.s_line, textvariable=var, values=ways(), state="readonly", width=34 if self.s_cat.get() in ("Bling lettering", "Metal band logos") else 24, postcommand=lambda: cb.configure(values=ways()))
        cb.pack(side="left", padx=(0, 12))

        def pick(_e):
            self.ui["logo_move"] = next(k for k, v in sway.MOVES.items() if v == var.get())
            if self._b_many():                                                # the designs on the wall stay: only their videos change
                return self._b_redraw({"logo_move": self.ui["logo_move"]})
            self._simple_opt_changed("same")
        cb.bind("<<ComboboxSelected>>", pick)
        self._s_panel_button()

    def _s_panel_button(self):
        """All that can be picked, in a panel at the side: this opens and closes it."""
        self._s_metal_btn = ttk.Button(self.s_line, command=self._metal_open)
        self._s_metal_btn.pack(side="left", padx=(0, 12))
        self._metal_label()

    def _s_windows_line(self):
        """How trails of computer windows move, and what lies behind them."""
        for key, lab in (("vid_windows", "Window trails"), ("vid_winback", "Behind them")):
            var, names = self.s_wins[key]
            var.set(names.get(self.ui.get(key, "auto"), names["auto"]))        # (the Videos window sets it too)
            ttk.Label(self.s_line, text=lab, style="Hint.TLabel").pack(side="left", padx=(0, 6))
            cb = ttk.Combobox(self.s_line, textvariable=var, values=list(names.values()), state="readonly", width=14)
            cb.pack(side="left", padx=(0, 12))

            def pick(_e, key=key, var=var, names=names):
                self.ui[key] = next(k for k, v in names.items() if v == var.get())
                self._simple_opt_changed("same")
            cb.bind("<<ComboboxSelected>>", pick)

    # ---- the sliders of the lettering categories: they redraw the designs on screen, not new ones
    def _simple_dial(self, row, col, key, label, at_row=0):
        var = self.s_dials[key]
        lo, hi = DIALS[key]
        ats = self.__dict__.setdefault("_s_dial_at", {})
        at = ats[key] = ats.get(key) or tk.DoubleVar(value=0.0)                                          # -1 .. 1, the design as it is in the middle
        head = ttk.Label(row, style="Hint.TLabel")
        row.columnconfigure(col, weight=1, uniform="dial")
        head.grid(row=at_row, column=col, sticky="w", padx=(0, 10))

        def show():
            v = var.get()
            u = (v - 1) / (1 - lo) if v < 1 else ((v - 1) / (hi - 1)) ** 0.625
            if abs(at.get() - u) > 1e-6:
                at.set(u)
            head.configure(text=f"{label}  {'·' if abs(v - 1) < 0.03 else f'{v * 100:.0f}%'}")

        def moved(v):
            v = float(v)
            v = 0.0 if abs(v) < 0.04 else v                                   # it catches in the middle position
            var.set(1 + v * (1 - lo) if v < 0 else 1 + (hi - 1) * v ** 1.6)
            show()
            self._b_later("_simple_dials_go", 450)
        ttk.Scale(row, from_=-1, to=1, variable=at, length=60, command=moved).grid(row=at_row + 1, column=col, sticky="ew", padx=(0, 10))
        self._s_dial_show = getattr(self, "_s_dial_show", {})
        self._s_dial_show[key] = show
        show()

    def _simple_dials_reset(self):
        for key, var in self.s_dials.items():
            var.set(1.0)
            try:
                self._s_dial_show[key]()
            except (KeyError, tk.TclError):
                pass
        self._simple_dials_go()

    def _simple_dials_go(self):
        now = {k: round(v.get(), 2) for k, v in self.s_dials.items()}
        if now == getattr(self, "_s_dials_was", {k: 1.0 for k in now}):
            return
        self._s_dials_was = now
        if self._b_many():
            return self._b_redraw(now)
        self._simple_opt_changed("same")

    @staticmethod
    def _size_label(nm):
        inside = nm[nm.find("(") + 1:nm.rfind(")")] if "(" in nm else nm
        return inside.split(",")[0].replace("1:1", "Square 1:1") + "  ·  " + nm.split("(")[0].strip().replace(" x ", "×")

    def _simple_town_box(self):
        """The giant word town can spell a word of the user's own: show a box for it while that style is chosen."""
        on = getattr(self, "_s_style_keys", {}).get(self.s_style.get()) in WORDY and self.s_cat.get() not in LETTERING      # (those have one already)
        old = getattr(self, "_s_town_row", None)
        alive = bool(old is not None and old.winfo_exists())
        if on and not alive:
            box = self._s_town_row = ttk.Frame(self.s_extra)
            box.pack(fill="x", pady=(8, 0))
            ttk.Label(box, text="Your word (optional) - empty = a different word every time", style="Hint.TLabel").pack(anchor="w")
            pr = ttk.Frame(box)
            pr.pack(anchor="w")
            en = ttk.Entry(pr, textvariable=self.s_word, width=28)
            en.pack(side="left")
            en.bind("<KeyRelease>", self._simple_word_typed)
            ttk.Button(pr, text="✕", width=3, command=lambda: (self.s_word.set(""), self._simple_word_go())).pack(side="left", padx=4)
            ttk.Label(box, text="Letters and numbers, up to 16. A space starts a new row.", style="Hint.TLabel").pack(anchor="w")
        elif alive and not on:
            old.destroy()
            self._s_town_row = None
            self.s_extra.configure(height=1)

    def _simple_finish_box(self):
        """The liquid styles can be metal, candy, neon and so on: show the choice while one of them is chosen."""
        on = getattr(self, "_s_style_keys", {}).get(self.s_style.get()) in LIQUID
        old = getattr(self, "_s_finish_row", None)
        alive = bool(old is not None and old.winfo_exists())
        if on and not alive:
            box = self._s_finish_row = ttk.Frame(self.s_extra)
            box.pack(fill="x", pady=(8, 0))
            ttk.Label(box, text="Liquid finish", style="Hint.TLabel").pack(anchor="w")
            cb = ttk.Combobox(box, textvariable=self.s_finish, values=list(FINISHES), state="readonly", width=32)
            cb.pack(anchor="w")
            cb.bind("<<ComboboxSelected>>", lambda e: self._simple_opt_changed("same"))
        elif alive and not on:
            old.destroy()
            self._s_finish_row = None
            self.s_extra.configure(height=1)

    def _simple_opt_changed(self, what="same"):
        """Style picks a new design. Everything else (colors, shape, holiday, background, detail, size) redraws
        the SAME design, so a look you like isn't lost by changing its colors."""
        if what == "colors":
            self._paint_box()
        if what == "style":
            self._simple_town_box()
            self._simple_finish_box()
            self._simple_looks_box()
        if getattr(self, "_s_busy_opts", False):
            return
        if what == "style" and self.s_like:                            # another style: no longer like that one
            self._like_end()
            self._find_end()
        if self._b_many():               # the scrolling view: new designs from the new options
            return self._b_later("_b_restart", 150)
        if self.s_cur is None:                                                # the first design is still being drawn: with the new choice, then
            return self._simple_next() if self._simple_on() else None
        c = self.s_cur
        if what == "style":
            return self._simple_next()
        s = self._simple_settings(mix=c["s"].get("mix"), cat=c["s"]["category"])
        if c["style"] not in s["styles"] and c["style"] != "festive" or (c["style"] == "festive" and not s["season"]):
            return self._simple_next()
        if c["s"]["params"].get("fx_b_own"):                                  # effects picked for single blobs stay on this design
            s["params"]["fx_b_own"] = c["s"]["params"]["fx_b_own"]
        if c["s"]["params"].get("fx_e_own"):                                  # and those for parts of it
            s["params"]["fx_e_own"] = c["s"]["params"]["fx_e_own"]
        cs = c["s"]["params"].get("color_seed") or 0
        if what == "colors" and self.s_mood.get() != OWN_COLORS:
            cs = random.randrange(1, 10 ** 7)
        self._simple_render(s, c["style"], c["seed"], cs)

    # ---- two genres in one picture
    def _blend_text(self):
        """What the line under the options says about combining."""
        from vsg import fusion
        cat = self.s_cat.get()
        can = cat in (ANYTHING, FAVORITES) or fusion.eligible(cat)
        n = [c for c in self.s_blend if c != cat] or self.s_blend
        text = "Nothing" if not n or not can else fusion.SHORT.get(n[0], n[0]) + (f" +{len(n) - 1}" if len(n) > 1 else "")
        self.s_blend_btn.configure(state="normal" if can else "disabled", text=text if n and can else "➕ Add…" if can else "—")
        self.s_blend_x.configure(state="normal" if n and can else "disabled")

    def _blend_set(self, names, way):
        if list(names) == self.s_blend and (way == self.s_blend_way or not names):
            return
        self.s_blend, self.s_blend_way = list(names), way
        self._blend_text()
        if self._b_many():
            self._b_later("_b_restart", 60)
        else:
            self._simple_next()

    def _blend_dialog(self):
        """Tick the genres that may join the chosen one, and how they meet."""
        from vsg import fusion
        cat = self.s_cat.get()
        win = tk.Toplevel(self)
        win.title("Combine genres")
        win.transient(self)
        win.resizable(False, False)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=f"➕ Combine {'your designs' if cat in (ANYTHING, FAVORITES) else cat} with…", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="Each design picks one of the genres you tick. Tick one for a clear theme, or several for more surprises.",
                  style="Hint.TLabel").pack(anchor="w", pady=(2, 8))
        ticks = {}
        for head, group in (("Good backgrounds", fusion.BACK), ("Pictures and figures", fusion.SCENE)):
            ttk.Label(f, text=head.upper(), style="Caps.TLabel").pack(anchor="w", pady=(8, 2))
            g = ttk.Frame(f)
            g.pack(fill="x")
            for i, c in enumerate(x for x in group if x != cat):
                ticks[c] = tk.BooleanVar(value=c in self.s_blend)
                ttk.Checkbutton(g, text=c, variable=ticks[c]).grid(row=i // 4, column=i % 4, sticky="w", padx=(0, 14), pady=1)
        ttk.Label(f, text="HOW THEY MEET", style="Caps.TLabel").pack(anchor="w", pady=(12, 2))
        way = tk.StringVar(value=self.s_blend_way)
        g = ttk.Frame(f)
        g.pack(fill="x")
        for i, (k, label) in enumerate(fusion.WAYS.items()):
            ttk.Radiobutton(g, text=label, value=k, variable=way).grid(row=i // 4, column=i % 4, sticky="w", padx=(0, 14), pady=1)
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(16, 0))

        def use():
            names = [c for c, v in ticks.items() if v.get()]
            win.destroy()
            self._blend_set(names, way.get())

        def lucky():
            for v in ticks.values():
                v.set(False)
            for c in random.sample(list(ticks), min(3, len(ticks))):
                ticks[c].set(True)
        ttk.Button(br, text="Combine", style="Accent.TButton", command=use).pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right", padx=8)
        ttk.Button(br, text="🎲 Pick three for me", command=lucky).pack(side="left")
        ttk.Button(br, text="Untick all", command=lambda: [v.set(False) for v in ticks.values()]).pack(side="left", padx=8)
        win.bind("<Escape>", lambda e: win.destroy())
        win.bind("<Return>", lambda e: use())
        self._blend_win = win

    def _simple_mix(self):
        """Random knobs for 'Mix it up' so new designs differ more than the seed alone makes them."""
        full = batch.mix_params(random.Random(), params.RenderParams())
        d = params.RenderParams().to_dict()
        return {k: v for k, v in full.items() if d.get(k) != v}

    # ------------------------------------------------------------- designs
    def _shuffle_pick(self, cats, season=None, mix=None, styles=None, found=None):
        """The next (category, style), remembered between sessions; styles you rated down come up less often."""
        try:
            rw = ratings.style_weights()
        except Exception:
            rw = {}
        if getattr(self, "_shown", None) is None:
            self._shown = shuffle.load(self.ui.get("shown_designs"))
        if found:                             # a search: only what fits, the best fits a bit more often
            pools, rw = found["pools"], {k: f * rw.get(k, 1.0) for k, f in found["weights"].items()}
        else:
            pools = {c: styles for c in cats} if styles else batch.awake(cats, season)
        got = shuffle.pick(self._vid_cut(pools), self._shown, rw, mix)
        shuffle.remember(self._shown, *got)
        self.ui["shown_designs"] = shuffle.dump(self._shown)
        self._shown_n = getattr(self, "_shown_n", 0) + 1
        if self._shown_n % 20 == 0:           # also kept if the app is closed the hard way
            from vsg import jobs
            jobs._save("ui.json", self.ui)
        return got

    def _simple_settings(self, mix=None, cat=None):
        """Safe defaults plus whatever the options bar says. mix: the 'Mix it up' knobs to use.
        cat: draw from this category (Anything picks a random one unless given)."""
        cat = cat or self.s_cat.get()
        video_style = None
        if cat == VIDEO:                 # a scene that makes a real video, styles you liked a bit more often
            pairs = self._video_pairs()
            pools = {}
            for c, st, _w in pairs:
                pools.setdefault(c, []).append(st)
            cat, video_style = self._shuffle_pick(None, found={"pools": pools, "weights": {(c, st): 1.0 for c, st, _w in pairs}})
        hol = self.s_holiday.get()
        season = "random" if hol == RANDOM_HOLIDAY else next((k for k, s in seasons.SEASONS.items() if s["label"] == hol), None)
        any_style = found = None
        fav = self._s_style_cats.get(self.s_style.get()) if cat == FAVORITES else None
        if fav:                          # one of the favorites
            cat, any_style = fav, self._s_style_keys[self.s_style.get()]
        elif cat == FAVORITES:
            found = self._fav_pools()
            cat, any_style = self._shuffle_pick(None, found=found) if found else self._shuffle_pick(list(batch.CATEGORIES), season)
        elif cat == ANYTHING:            # genres evenly mixed and spaced out, styles not shown lately first
            found = getattr(self, "s_found", None)
            cat, any_style = self._shuffle_pick(None, found=found) if found else self._shuffle_pick(list(batch.CATEGORIES), season, self._cat_mix() if hasattr(self, "_cat_mix") else None)
        mod = batch.CATEGORIES[cat][1]
        styles = [any_style] if any_style else [k for k in mod.STYLES if (k != "festive" or season) and k not in batch.ASKED_ONLY and not (batch.icons_rest() and batch.is_icon(cat, k))]
        styles = self._vid_cut({cat: styles or [k for k in mod.STYLES if k not in batch.ASKED_ONLY]})[cat]
        if self.s_cat.get() == cat and not any_style:
            styles = groups.cut(cat, self._s_group(), styles) or styles
            styles = [k for k in styles if k in (self._fits() or styles)] or styles      # something was picked that only some styles have
        pick = getattr(self, "_s_style_keys", {}).get(self.s_style.get())
        if video_style:
            styles = [video_style]
        elif pick:
            styles = [pick]
        ratio = batch.RATIOS.get(self.s_size.get())
        if ratio is None and self.s_custom.get():                    # Auto with "Use my Customize settings": the shape set there
            try:
                ratio = max(0.2, min(5.0, int(self.W.get()) / int(self.H.get())))
            except (tk.TclError, ValueError, ZeroDivisionError):
                pass
        W, H = batch.size_for(cat, ratio, random.random())
        base = self.settings()
        rp = self._b_base_params()
        plain = params.RenderParams()
        place = self.s_place.get()
        if place and cat == "World maps":
            styles = ["locator", "locator3d"]
            rp.place = place
        if cat in LETTERING or pick in WORDY:
            rp.word = self.s_word.get().strip()[:60 if cat in ("Bling lettering", "Glitter graphics (2000s)", "Gangster glitter") else 40]
        if (cat in LETTERING or cat in SLIDERS) and self.s_cat.get() == cat:
            for key, var in self.s_dials.items():
                setattr(rp, key, round(var.get(), 2))
        if cat == "Calendars":
            rp.cal_year = int(self.s_year.get()) if self.s_year.get().isdigit() else 0
            rp.week_start = self.s_week.get()
        if cat == "Seamless patterns":
            rp.pattern_layout = self.s_layout.get()
        self._looks_into(rp, pick)
        if pick in LIQUID:
            rp.finish = FINISHES.get(self.s_finish.get(), "auto")
        rp.win_motion, rp.win_back = self.ui.get("vid_windows", "auto"), self.ui.get("vid_winback", "auto")
        if self.s_cat.get() == cat and (cat in LETTERING or cat in SLIDERS):
            rp.logo_move = self.ui.get("logo_move", "auto")
        for key, v in self._metal_now().items():
            if key not in KNOBS or v != 1.0:                                  # (else what the Customize page says stays)
                setattr(rp, key, v)
        if cat == "Icon sets" and self.s_theme.get() != "(any)":
            rp.theme = self.s_theme.get()
        if mix:      # random knobs first, then whatever the user set by hand wins
            for k, v in mix.items():
                if k == "pattern_layout" and cat == "Seamless patterns" and self.s_layout.get() != "auto":
                    continue
                if getattr(rp, k) == getattr(plain, k):      # not over something set on the Customize page
                    setattr(rp, k, v)
        if self.s_blend and not video_style:                         # two genres in one picture
            rp.blend, rp.blend_way = ";".join(self.s_blend), self.s_blend_way
            from vsg import fusion
            styles = [k for k in styles if k not in fusion.SKIP] or styles
        if self.s_bg.get() != "Auto":
            rp.background = BG_OPTS[self.s_bg.get()]
        if self.s_detail.get() != "Normal":
            rp.density = DETAIL_OPTS[self.s_detail.get()]
        if self.s_scale.get() != "Normal":
            rp.scale = SCALE_OPTS[self.s_scale.get()]
        font = fonts.OPTIONS.get(self.s_font.get(), "auto")
        if font != "auto" or not self.s_custom.get():
            rp.font = font
        if found and any_style and found.get("countries"):          # a place was searched: only its flag
            rp.countries = found["countries"]
        mood = self.s_mood.get()
        mood = "random" if mood in (ANY_COLORS, OWN_COLORS) else mood
        rp.picks = self._paint_now()
        return dict(base, category=cat, styles=styles, season=season, season_label=hol if season else "", mood=mood,
                    W=W, H=H, rand_size=ratio or False, params=rp.to_dict(), seed=None, mix=mix, must=tuple(found["words"]) if found and any_style and not found.get("countries") else ())

    def _simple_place_picked(self):
        """A place was chosen: switch to maps and show it."""
        if self.s_cat.get() != "World maps":
            self.s_cat.set("World maps")
            self._simple_pick()
        else:
            self._simple_next()

    def _simple_word_typed(self, e=None):
        """New logos appear a moment after typing stops, or at once with Enter."""
        if self._s_word_job:
            self.after_cancel(self._s_word_job)
        self._s_word_job = self.after(1 if e is not None and e.keysym == "Return" else 700, self._simple_word_go)

    def _simple_word_go(self):
        self._s_word_job = None
        w = self.s_word.get().strip()
        if w != getattr(self, "_s_word_was", ""):
            self._s_word_was = w
            self._simple_next()

    def _simple_mark(self):
        """Make the chosen category obvious."""
        self.s_nav.mark()

    def _simple_pick(self):
        if self.b_focus:                 # a design was open: go on with the newly picked category
            self._b_unfocus(self.s_cat.get())
            self._b_show()
        self._like_end()
        self._find_end()
        self._simple_mark()
        self.ui["simple_cat"] = self.s_cat.get()
        self._simple_cat_options()
        self._simple_next()

    # The next few designs are drawn ahead of time in the background, so Another / Keep / rating feel instant.
    # The queue belongs to the current options: change any option and it starts over.
    PREFETCH = 8

    # ---- search: every new design fits the words typed (vsg/find.py)
    FIND_HINT = "Search designs: robots, christmas, neon…"

    def _find_build(self, top):
        self.s_found, self.s_find = None, tk.StringVar(value="")
        fb = self.s_find_bar = ttk.Frame(top)
        fb.pack(fill="x", pady=(0, 8))
        ttk.Label(fb, text="🔍").pack(side="left", padx=(2, 6))
        e = self.s_find_e = ttk.Entry(fb, textvariable=self.s_find, width=20)
        e.pack(side="left", fill="x", expand=True)
        ttk.Button(fb, text="Search", command=self._find_go).pack(side="left", padx=(6, 0))
        self.s_find_x = ttk.Button(fb, text="✕ Clear", command=self._find_clear)
        self.s_find_x.pack(side="left", padx=(6, 0))
        self.s_find_x.state(["disabled"])
        self.s_vid = tk.BooleanVar(value=False)
        ttk.Checkbutton(fb, text="🎞 Has video", variable=self.s_vid, command=self._vid_turn).pack(side="left", padx=(12, 0))
        self.s_find_msg = ttk.Label(fb, text=self.FIND_HINT, style="Hint.TLabel", cursor="arrow", width=38)
        self.s_find_msg.pack(side="left", padx=(10, 0))
        self.s_find_msg.bind("<Button-1>", lambda ev: self._find_close and (self.s_find.set(self._find_close), self._find_go()))
        self._find_close = ""
        e.bind("<Return>", lambda ev: (self._find_go(), "break")[1])
        e.bind("<Escape>", lambda ev: (self._find_clear(), "break")[1])

    # ---- only styles that make a real video: goes together with a search, a category, the favorites
    def _vid_only(self):
        """{category: styles that move or loop}, or None when all are wanted."""
        if not getattr(self, "s_vid", None) or not self.s_vid.get():
            return None
        if not hasattr(self, "_vid_pools"):
            self._vid_pools = {}
            for c, st, _w in self._video_pairs():
                self._vid_pools.setdefault(c, []).append(st)
        return self._vid_pools

    def _vid_cut(self, pools):
        """These {category: styles} without the ones that stand still (all of them when none moves)."""
        V = self._vid_only()
        if V is None:
            return pools
        return {c: L for c, v in pools.items() for L in [[k for k in v if k in V.get(c, ())]] if L} or pools

    def _vid_turn(self):
        if self.s_like:
            self._like_end()
        if self.b_focus:
            self._b_unfocus(self.s_cat.get())
            self._b_show()
        if self.s_found and self.s_find.get().strip():
            return self._find_go()                                            # the same search, among those
        style = self.s_style.get()
        self._simple_cat_options()
        if style in self._s_style_keys:
            self._s_busy_opts = True
            self.s_style.set(style)
            self._s_busy_opts = False
            self._simple_looks_box()
        self._b_restart() if self._b_many() else self._simple_next()

    def _auto_mix(self):
        """What a batch of "Anything" draws from: the search if there is one, else the user's mix."""
        if self.s_cat.get() == FAVORITES and self.s_favs:
            one = self._s_style_cats.get(self.s_style.get())
            V = self._vid_only()
            return {(one, self._s_style_keys[self.s_style.get()]): 1.0} if one else {p: 1.0 for p in self.s_favs if V is None or p[1] in V.get(p[0], ())} or {p: 1.0 for p in self.s_favs}
        if self._vid_only() and not self.s_found:
            mix = self._cat_mix() or {}
            return {(c, st): w * (float(mix.get(c) or 0) if mix else 1.0) for c, st, w in self._video_pairs() if not mix or mix.get(c)} or {(c, st): w for c, st, w in self._video_pairs()}
        return dict(self.s_found["weights"]) if self.s_found else self._cat_mix()

    def _find_say(self, text, close=""):
        self._find_close = close
        self.s_find_msg.configure(text=text, cursor="hand2" if close else "arrow")

    def _find_go(self):
        from vsg import find
        q = self.s_find.get().strip()
        if not q:
            return self._find_clear()
        self._like_end()
        V = self._vid_only()
        got = find.search(q, V)
        if not got["n"]:
            if V is not None and find.search(q)["n"]:
                return self._find_say(f"Nothing with video fits “{q}”. Untick 🎞 to see the rest.")
            c = got["close"][0] if got["close"] else ""
            return self._find_say(f"Nothing fits “{q}”." + (f"  Try “{c}”?" if c else ""), c)
        if self.b_focus:
            self._b_unfocus(ANYTHING)
            self._b_show()
        self.s_cat.set(ANYTHING)                      # a search looks through every category
        self.s_found = dict(got, query=q)
        self.focus_set()
        self._simple_mark()
        self._simple_cat_options()
        self.s_find_x.state(["!disabled"])
        self._find_say(f"Only the flag{'s' if ',' in got['countries'] else ''} of {', '.join(got['words'])}, in {got['n']} style{'s' if got['n'] > 1 else ''}" if got.get("countries")
                       else f"{got['n']} style{'s fit' if got['n'] > 1 else ' fits'} “{' '.join(got['words'])}”")
        self.s_head.configure(text=f"🔍  {q[:28]}")
        self.s_head_hint.configure(text="every new design fits your search" + (" and moves" if V is not None else ""))
        self._simple_next()

    def _found_words(self):
        """The words of the search that is on."""
        got = getattr(self, "s_found", None)
        return tuple(got["words"]) if got and not got.get("countries") else ()

    def _find_end(self):
        """Another category was picked: the search is over."""
        if getattr(self, "s_found", None) or self.s_find.get():
            self.s_found = None
            self.s_find.set("")
        self.s_find_x.state(["disabled"])
        self._find_say(self.FIND_HINT)

    def _find_clear(self):
        was = self.s_found
        like = self.s_like
        self._like_end(True)
        self._find_end()
        self.focus_set()
        if like:
            return self._b_restart() if self._b_many() else self._simple_next()
        if was:
            self._simple_pick()

    def _pf_sig(self):
        vals = [v.get() for v in (self.s_cat, self.s_group, self.s_style, self.s_mood, self.s_size, self.s_holiday, self.s_bg, self.s_detail,
                                  self.s_scale, self.s_font, self.s_mixit, self.s_custom, self.s_place, self.s_word, self.s_finish, self.s_year, self.s_week, self.s_layout, self.s_theme)] + [self.ui.get("vid_windows"), self.ui.get("vid_winback"), self.ui.get("logo_move")] + list(self._metal_now().values())
        vals.append(repr([round(v.get(), 2) for v in self.s_dials.values()]) + self._paint_now())
        vals.append((tuple(self.s_blend), self.s_blend_way))
        try:
            vals.append(repr(self.settings()))
        except Exception:
            pass
        vals.append((repr(self.ui.get("cat_weights")), bool(self._vid_only())))
        vals.append((sorted(ratings.HIDDEN), self.s_favs if self.s_cat.get() == FAVORITES else None, self.s_like and self.s_like["id"], repr(self.ui.get("own_logo")), [v.get() for v in self.s_looks.values()]))
        vals.append((getattr(self, "s_found", None) or {}).get("query", ""))
        return repr(vals)

    def _pf_new_job(self):
        s = self._simple_settings(mix=self._simple_mix() if self.s_mixit.get() and not self.s_like else None)
        if self.s_like:
            return self._like_job(s), s["styles"][0], random.randrange(10 ** 6, 10 ** 7)
        styles = s["styles"]
        if len(styles) > 1:                  # a category with "Any style": those not shown lately first
            style = self._shuffle_pick([s["category"]], None, styles=styles)[1]
        else:
            style = styles[0]
        seed = random.randrange(10 ** 6, 10 ** 7)
        if s.get("must"):                    # a search for "hand": of all that the style can show, the hand
            from vsg import find
            s["params"] = find.dress(s["category"], style, s["must"], s["params"], seed)
        return s, style, seed

    def _pf_fill(self):
        """Top the queue up to PREFETCH designs. They are drawn in background processes when possible (the window stays
        smooth and several draw at once), otherwise one at a time on a background thread."""
        from vsg import prefetch
        sig = self._pf_sig()
        if getattr(self, "_pf_key", None) != sig:
            self._pf_key, self._pf_buf, self._pf_inflight = sig, [], 0
        inflight = getattr(self, "_pf_inflight", 0)
        need = (2 if self.b_focus else self.PREFETCH) - len(self._pf_buf) - inflight
        if need <= 0 or getattr(self, "_pf_running", False):
            return
        buf = self._pf_buf
        pool = prefetch.pool()
        if pool is not None:
            for _ in range(need):
                s, style, seed = self._pf_new_job()
                try:
                    fut = prefetch.submit("ahead", s["category"], style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"],
                                      self._s_preview_side(), s.get("must", ()))
                except Exception:
                    prefetch.mark_broken()
                    break
                self._pf_inflight = getattr(self, "_pf_inflight", 0) + 1

                def done(f, s=s, style=style, seed=seed, sig=sig, buf=buf):
                    try:
                        img, meta, season = f.result()
                        ok = True
                    except Exception as e:
                        ok = False
                        if type(e).__name__ == "BrokenProcessPool":
                            prefetch.mark_broken()
                    if self._pf_key == sig:
                        self._pf_inflight = max(0, self._pf_inflight - 1)
                        if ok:
                            buf.append({"s": s, "style": style, "seed": meta.pop("_seed", seed), "made": meta.pop("_made", {}), "img": img, "meta": meta, "season": season})
                    if ok:
                        self.q.put((None, {"pf_done": True}))
                fut.add_done_callback(done)
            return
        jobs = [self._pf_new_job() for _ in range(need)]
        self._pf_running = True
        side = self._s_preview_side()

        def work():
            made = 0
            try:
                for s, style, seed in jobs:
                    if self._pf_key != sig:          # options changed meanwhile: these designs are no longer wanted
                        break
                    try:
                        img, meta, season = prefetch.draw(s["category"], style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"], side, s.get("must", ()))
                    except Exception:
                        continue
                    if self._pf_key == sig:
                        buf.append({"s": s, "style": style, "seed": meta.pop("_seed", seed), "made": meta.pop("_made", {}), "img": img, "meta": meta, "season": season})
                        made += 1
            finally:
                self._pf_running = False
                if made:                             # keep going only while it works (no endless retries on errors)
                    self.q.put((None, {"pf_done": True}))
        threading.Thread(target=work, daemon=True).start()

    def _s_preview_side(self):
        """Previews are drawn at the size they are shown (rounded up), not always 1100 px."""
        try:
            cv = self.s_canvas
            side = max(cv.winfo_width(), cv.winfo_height())
        except Exception:
            side = 0
        if side < 100:
            return 1100
        return int(min(1800, max(600, (side + 99) // 100 * 100)))

    def _pf_ready_soon(self):
        """Turn queued designs into ready-to-show Tk pictures while idle, one at a time, so an arrow key only swaps."""
        if getattr(self, "_pf_ready_after", None):
            return
        self._pf_ready_after = self.after_idle(self._pf_ready_one)

    def _pf_ready_one(self):
        import sys
        self._pf_ready_after = None
        try:
            cv = self.s_canvas
            cw, ch = max(50, cv.winfo_width()), max(50, cv.winfo_height())
        except Exception:
            return
        for c in list(getattr(self, "_pf_buf", [])):
            if c.get("_ready") != (cw, ch):
                sys.modules[type(self).__module__].fit_photo(c["img"], cw - 24, ch - 24)
                c["_ready"] = (cw, ch)
                self._pf_ready_after = self.after(15, self._pf_ready_one)     # next one shortly, keeping the window free
                return

    def _simple_next(self):
        if self._b_many():
            return self._b_later("_b_restart", 60)
        sig = self._pf_sig()
        if getattr(self, "_pf_key", None) == sig and self._pf_buf:
            cur = self._pf_buf.pop(0)
            self.s_gen += 1
            self._simple_got(self.s_gen, cur)
            return
        s, style, seed = self._pf_new_job()
        self._simple_render(s, style, seed, 0, new=True)

    def _simple_colors(self):
        if not self._b_many() and self.s_cur and self._paint_shuffle():        # picked by hand: the same ones in another order
            return
        if self._b_many():
            return self._b_key("colors")
        if not self.s_cur:
            return self._simple_next()
        c = self.s_cur
        self._simple_render(c["s"], c["style"], c["seed"], random.randrange(1, 10 ** 7))

    def _simple_back(self):
        if self._b_many():
            return
        if len(self.s_hist) < 2:
            return self._b_close()           # nothing earlier: back to the wall, if it was opened from there
        self.s_hist.pop()
        self.s_gen += 1
        self._simple_got(self.s_gen, self.s_hist.pop())

    def _simple_rate(self, score):
        """Save a rating for the design on screen (shown in the log), then move on to another one."""
        c = self.s_cur
        if not c:
            return self._simple_next()
        s = c["s"]
        mod = batch.CATEGORIES[s["category"]][1]
        try:
            row = ratings.add(score, s["category"], c["style"], mod.STYLES.get(c["style"], c["style"]), c["seed"],
                              s["params"].get("color_seed"), s.get("mood"), c.get("season") or s.get("season"),
                              f"{s['W']}x{s['H']}", self._simple_meta(c).get("title", ""))
            self._log(f"Rated {row['rating']:8}  {row['category']} / {row['style']}  seed {row['seed']}  colors {row['color_seed']}")
        except OSError as e:
            self._log(f"Could not save rating: {e}")
        self._simple_rate_count()
        if self.b_focus:
            return self._b_close()
        self._simple_next()

    def _simple_videos(self, new_n=None):
        """Make videos for stock video sites: of the kept designs, or of a batch of new scenes that really move."""
        from vsg import anim
        win = tk.Toplevel(self)
        win.title("Videos")
        win.transient(self)
        fr = ttk.Frame(win, padding=16)
        fr.pack(fill="both", expand=True)
        top = ttk.Frame(fr)
        top.grid(row=0, column=0, columnspan=4, rowspan=2, sticky="ew", pady=(0, 10))
        ttk.Label(top, text="Make videos of", style="Caps.TLabel").pack(anchor="w")
        n_kept = len(self.s_kept)
        n_live = sum(1 for c in self.s_kept if anim.moves(c["style"], c["s"]["category"]) or anim.torn(c["s"]["params"], c["s"]["category"]) or batch.CATEGORIES[c["s"]["category"]][0] == "pattern")
        src = tk.StringVar(value="new" if (new_n or not n_kept) else "kept")
        nv = tk.StringVar(value=str(new_n or self.ui.get("vid_new_n", 10)))
        r1 = ttk.Frame(top)
        r1.pack(anchor="w", pady=(4, 0))
        rk = ttk.Radiobutton(r1, text=f"my {n_kept} kept designs ({n_live} of them move or loop; the others need a camera move)",
                             value="kept", variable=src)
        rk.pack(side="left")
        if not n_kept:
            rk.state(["disabled"])
        r2 = ttk.Frame(top)
        r2.pack(anchor="w", pady=(2, 0))
        ttk.Radiobutton(r2, text="a batch of", value="new", variable=src).pack(side="left")
        ttk.Combobox(r2, textvariable=nv, values=["5", "10", "20", "50", "100"], width=5).pack(side="left", padx=4)
        ttk.Label(r2, text=f"new video scenes (only the {len(self._video_pairs())} styles that move or loop)").pack(side="left")
        r3 = ttk.Frame(top)
        r3.pack(anchor="w", pady=(2, 0))
        ttk.Radiobutton(r3, text="overlay clips:", value="overlay", variable=src).pack(side="left")
        ov_kinds = ["All extras"] + [v for k, v in __import__("vsg.overlays", fromlist=["EXTRAS"]).EXTRAS.items() if k not in ("auto", "none")]
        ov_kind = ttk.Combobox(r3, state="readonly", values=ov_kinds, width=22)
        ov_kind.set(self.ui.get("vid_ov_kind", "All extras"))
        ov_kind.pack(side="left", padx=4)
        ov_bgs = ["Transparent + black + green"] + list(anim.OVERLAY_BG.values())
        ov_bg = ttk.Combobox(r3, state="readonly", values=ov_bgs, width=30)
        ov_bg.set(self.ui.get("vid_ov_bg", ov_bgs[0]))
        ov_bg.pack(side="left")
        ov_sizes = ["Normal size", "Large", "Normal + Large"]
        ov_size = ttk.Combobox(r3, state="readonly", values=ov_sizes, width=14)
        ov_size.set(self.ui.get("vid_ov_size", ov_sizes[0]))
        ov_size.pack(side="left", padx=(4, 0))
        ttk.Label(top, text="Overlay clips are the extras on their own (confetti, snow, sparkles...) for editors to lay over "
                  "their footage: transparent ProRes 4444, on black or on green screen. They sell as their own stock clips.",
                  wraplength=860, style="Hint.TLabel").pack(anchor="w", pady=(2, 0))
        ttk.Label(top, text="Styles that move on their own (lights, code, neon, data pulses) loop seamlessly, and so do seamless "
                  "patterns (they slide across one tile). With Auto, kept designs that don't move are skipped; pick a camera move "
                  "to give them a slow one-way pan or push (those clips don't loop).",
                  wraplength=860, style="Hint.TLabel").pack(anchor="w", pady=(6, 0))
        ui = self.ui
        from vsg import overlays
        from vsg import deskback, vidfx, winmove
        rows = [("Picture effect:", "vid_effect", list(vidfx.EFFECTS.values()), vidfx.EFFECTS.get(ui.get("vid_effect", "none"), vidfx.EFFECTS["none"]), 40),
                ("Extras:", "vid_extra", list(overlays.EXTRAS.values()), overlays.EXTRAS.get(ui.get("vid_extra", "auto"), overlays.EXTRAS["auto"]), 34),
                ("Movement:", "vid_action", list(anim.ACTIONS.values()), anim.ACTIONS.get(ui.get("vid_action", "auto"), anim.ACTIONS["auto"]), 40),
                ("Camera:", "vid_motion", list(anim.MOTIONS.values()), anim.MOTIONS.get(ui.get("vid_motion", "auto"), anim.MOTIONS["auto"]), 34),
                ("Window trails:", "vid_windows", list(winmove.WAYS.values()), winmove.WAYS.get(ui.get("vid_windows", "auto"), winmove.WAYS["auto"]), 40),
                ("Behind them:", "vid_winback", list(deskback.KINDS.values()), deskback.KINDS.get(ui.get("vid_winback", "auto"), deskback.KINDS["auto"]), 34),
                ("Size:", "vid_size", [v[0] for v in anim.SIZES.values()], anim.SIZES.get(ui.get("vid_size", "4k"), anim.SIZES["4k"])[0], 20),
                ("Frames per second:", "vid_fps", [str(f) for f in anim.FPS], str(ui.get("vid_fps", 60)), 6),
                ("Length (seconds):", "vid_seconds", ["6", "8", "10", "15", "20", "30"], str(int(ui.get("vid_seconds", 10))), 6),
                ("Format:", "vid_fmt", list(anim.FORMATS.values()), anim.FORMATS.get(ui.get("vid_fmt", "mp4"), anim.FORMATS["mp4"]), 34),
                ("Quality:", "vid_quality", [v[0] for v in anim.QUALITY.values()], anim.QUALITY.get(ui.get("vid_quality", "small"), anim.QUALITY["high"])[0], 26),
                ("Encode with:", "vid_encoder", list(anim.ENCODERS.values()), anim.ENCODERS.get(ui.get("vid_encoder", "auto"), anim.ENCODERS["auto"]), 34)]
        boxes = {}
        for i, (lab, key, vals, cur, w) in enumerate(rows):
            at, side = 2 + i % 6, i // 6 * 2                        # two columns: the window fits a small screen too
            ttk.Label(fr, text=lab).grid(row=at, column=side, sticky="w", pady=3, padx=(24 if side else 0, 8))
            cb = ttk.Combobox(fr, state="readonly" if key not in ("vid_seconds",) else "normal", values=vals, width=w)
            cb.set(cur)
            cb.grid(row=at, column=side + 1, sticky="w")
            boxes[key] = cb
        ttk.Label(fr, text="Shapes:").grid(row=12, column=0, sticky="w", pady=3)
        shp = ttk.Frame(fr)
        shp.grid(row=12, column=1, columnspan=3, sticky="w")
        shape_vs = {}
        for k, lab in anim.SHAPES.items():
            v = tk.BooleanVar(value=k in ui.get("vid_shapes", ["wide"]))
            ttk.Checkbutton(shp, text={"wide": "As designed (overlays: 16:9)", "vertical": "9:16 vertical"}.get(k, lab), variable=v).pack(side="left", padx=(0, 10))
            shape_vs[k] = v
        glow_v = tk.BooleanVar(value=ui.get("vid_glow", True))
        dith_v = tk.BooleanVar(value=ui.get("vid_dither", True))
        ttk.Checkbutton(fr, text="Real glow on dark designs (bloom)", variable=glow_v).grid(row=13, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Checkbutton(fr, text="Fine grain against banding in dark gradients", variable=dith_v).grid(row=14, column=0, columnspan=4, sticky="w")
        ttk.Label(fr, text="4K at 60 fps looks best but takes the longest: about 8 times longer than HD at 30 fps. Videos go into a "
                  "\"videos\" folder with an Adobe Stock CSV and a title/keywords text file for each one. Each shape you tick is its own "
                  "file: vertical and square lay the same scene out again for that shape.", wraplength=860, style="Hint.TLabel").grid(
            row=15, column=0, columnspan=4, sticky="w", pady=(10, 10))

        def pick(d, label, idx=None):
            for k, v in d.items():
                if (v[idx] if idx is not None else v) == label:
                    return k
            return next(iter(d))

        def go(remake=False):
            motion = pick(anim.MOTIONS, boxes["vid_motion"].get())
            size = pick(anim.SIZES, boxes["vid_size"].get(), 0)
            fmt = pick(anim.FORMATS, boxes["vid_fmt"].get())
            quality = pick(anim.QUALITY, boxes["vid_quality"].get(), 0)
            try:
                fps = int(boxes["vid_fps"].get())
            except ValueError:
                fps = 60
            try:
                secs = max(3.0, min(60.0, float(boxes["vid_seconds"].get())))
            except ValueError:
                secs = 10.0
            encoder = pick(anim.ENCODERS, boxes["vid_encoder"].get())
            action = pick(anim.ACTIONS, boxes["vid_action"].get())
            extra = pick(overlays.EXTRAS, boxes["vid_extra"].get())
            self.ui["vid_effect"] = pick(vidfx.EFFECTS, boxes["vid_effect"].get())
            self.ui["vid_windows"], self.ui["vid_winback"] = pick(winmove.WAYS, boxes["vid_windows"].get()), pick(deskback.KINDS, boxes["vid_winback"].get())
            for key, (var, names) in self.s_wins.items():
                var.set(names[self.ui[key]])
            self.ui["vid_action"] = action
            self.ui["vid_extra"] = extra
            self.ui.update(vid_motion=motion, vid_seconds=secs, vid_size=size, vid_fps=fps, vid_fmt=fmt, vid_quality=quality,
                           vid_encoder=encoder, vid_glow=glow_v.get(), vid_dither=dith_v.get())
            shapes = [k for k, v in shape_vs.items() if v.get()] or ["wide"]
            self.ui.update(vid_shapes=shapes, vid_ov_kind=ov_kind.get(), vid_ov_bg=ov_bg.get(), vid_ov_size=ov_size.get())
            from vsg import jobs
            jobs._save("ui.json", self.ui)
            if remake:
                from tkinter import filedialog
                start = os.path.join(self.settings()["out"], "videos")
                d = filedialog.askdirectory(parent=win, initialdir=start if os.path.isdir(start) else None,
                                            title="Pick the folder of draft videos (delete the ones you don't want first)")
                if not d:
                    return
                win.destroy()
                return self._simple_remake_run(d, dict(seconds=secs, size=size, fps=fps, fmt=fmt, quality=quality,
                                                       encoder=encoder, glow=glow_v.get(), dither=dith_v.get()))
            win.destroy()
            if src.get() == "overlay":
                kinds = [k for k, v in overlays.EXTRAS.items() if k not in ("auto", "none") and (ov_kind.get() == "All extras" or v == ov_kind.get())]
                from vsg import overlays2
                big = [k + "_xl" for k in kinds if k in overlays2.GRAPHICS]   # graphics come Large too (glows don't need it)
                kinds = (big or kinds) if ov_size.get() == "Large" else (kinds + big if ov_size.get() == "Normal + Large" else kinds)
                bgs = list(anim.OVERLAY_BG) if ov_bg.get() == ov_bgs[0] else [pick(anim.OVERLAY_BG, ov_bg.get())]
                return self._simple_overlays_run(dict(seconds=secs, size=size, fps=fps, quality=quality, encoder=encoder,
                                                      shapes=shapes), kinds, bgs)
            if src.get() == "new":
                try:
                    k = max(1, min(500, int(nv.get())))
                except ValueError:
                    k = 10
                self.ui["vid_new_n"] = k
                items = []
                for _ in range(k):                    # new scenes, picked like the Video scenes category does
                    sv = self._simple_settings(cat=VIDEO)
                    items.append({"s": sv, "style": sv["styles"][0], "seed": random.randrange(10 ** 6, 10 ** 7)})
            else:
                items = list(self.s_kept)
            self._simple_videos_run(dict(motion=motion, seconds=secs, size=size, fps=fps, fmt=fmt, quality=quality, encoder=encoder,
                                         glow=glow_v.get(), dither=dith_v.get(), action=action, extra=extra, effect=self.ui["vid_effect"], shapes=shapes, windows=self.ui["vid_windows"], winback=self.ui["vid_winback"]), items)
        br = ttk.Frame(fr)
        br.grid(row=16, column=0, columnspan=4, sticky="e")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right")
        ttk.Button(br, text="🎞  Make videos", style="Accent.TButton", command=go).pack(side="right", padx=(0, 8))
        ttk.Button(br, text="Remake drafts…", command=lambda: go(True)).pack(side="left")
        ttk.Label(fr, text="Tip: make a batch in HD at 30 fps (quick), delete the clips you don't like, then Remake drafts… "
                  "rebuilds the rest exactly the same (same movement, camera, extra, colours) at the size above.",
                  wraplength=860, style="Hint.TLabel").grid(row=17, column=0, columnspan=4, sticky="w", pady=(8, 0))

    def _simple_output_changed(self):
        """MAKE: Vectors / Videos / Both. Saves the choice and relabels the buttons to say what they'll make."""
        out = self.s_output.get()
        self.ui["output"] = out
        from vsg import jobs
        jobs._save("ui.json", self.ui)
        self.s_save_btn.configure(text={"vector": "💾  Save kept designs", "video": "🎞  Make videos of kept designs",
                                        "both": "💾🎞  Save kept + make their videos"}[out])
        self.s_auto_btn.configure(text={"vector": "⚡ Straight to files", "video": "⚡ Straight to videos",
                                        "both": "⚡ Files + videos"}[out])

    def _video_opt(self):
        """The video settings last used in 🎞 Videos… (or the defaults), for runs started from MAKE: Videos / Both."""
        ui = self.ui
        return dict(motion=ui.get("vid_motion", "auto"), seconds=float(ui.get("vid_seconds", 10)), size=ui.get("vid_size", "4k"),
                    fps=int(ui.get("vid_fps", 60)), fmt=ui.get("vid_fmt", "mp4"), quality=ui.get("vid_quality", "small"),
                    encoder=ui.get("vid_encoder", "auto"), glow=ui.get("vid_glow", True), dither=ui.get("vid_dither", True),
                    action=ui.get("vid_action", "auto"), extra=ui.get("vid_extra", "auto"), effect=ui.get("vid_effect", "none"), shapes=ui.get("vid_shapes", ["wide"]),
                    ratio=batch.RATIOS.get(self.s_size.get()), windows=ui.get("vid_windows", "auto"), winback=ui.get("vid_winback", "auto"))

    @staticmethod
    def _with_moves(items, opt):
        """In a Videos/Both run nothing is skipped: designs that don't move on their own get a slow camera move
        (only when the camera is on Auto; a camera move you picked is kept)."""
        from vsg import anim
        moves = ["drift", "push_in", "pan_left", "pan_right", "pull_out"]
        for k, c in enumerate(items):
            if opt.get("motion", "auto") == "auto" and opt.get("effect", "none") == "none" and not (anim.moves(c["style"], c["s"]["category"]) or anim.torn(c["s"]["params"], c["s"]["category"]) or
                                                            batch.CATEGORIES[c["s"]["category"]][0] == "pattern"):
                c["motion"] = moves[(c["seed"] + k) % len(moves)]
        return items

    @staticmethod
    def _items_from_records(records):
        """Video items for the designs a batch just saved (same style, seed, colors, size and titles)."""
        out = []
        for r in records or []:
            s = {"category": r["category"], "W": r["W"], "H": r["H"], "mood": r["mood"], "season": r.get("season"),
                 "params": r["params"]}
            out.append({"s": s, "style": r["style"], "seed": r["seed"], "season": r.get("season"),
                        "meta": {"title": r.get("title", ""), "adobe_title": r.get("adobe_title", ""),
                                 "description": r.get("description", ""), "keywords": r.get("keywords", [])}})
        return out

    def _simple_overlays_run(self, opt, kinds, bgs):
        """Overlay clips: each extra on its own, on each background chosen, in each shape, with CSVs like other videos."""
        import csv
        from vsg import anim
        base = self.settings()["out"]
        folder = os.path.join(base, "videos", datetime.datetime.now().strftime("%Y-%m-%d %H%M") + " overlays")
        jobs_ = [(k, b, sh) for k in kinds for b in bgs for sh in opt.get("shapes", ["wide"])]

        def work():
            os.makedirs(folder, exist_ok=True)
            rows = []
            from vsg import sites as S_
            csvs = S_.RunCsvs(folder)
            for i, (kind, bg, shape) in enumerate(jobs_):
                if self.stop_flag.is_set():
                    break
                ext = "mov" if bg == "alpha" else "mp4"
                tag = anim.SHAPE_TAG.get(shape, "") + ("_4k" if opt["size"] == "4k" else "_hd") + f"_{opt['fps']}fps"
                seed = random.randrange(1, 10 ** 6)
                name = f"{kind}_overlay_{bg}_{seed}{tag}.{ext}"
                t_start = time.time()

                def prog(_m, done=0, total=1, i=i, t_start=t_start, kind=kind):
                    el = time.time() - t_start
                    left = el / done * (total - done) if done > 3 else None
                    eta = f" · about {_fmt_secs(left)} left" if left is not None else ""
                    self.q.put((None, {"vstatus": f"🎞 Overlay {i + 1} of {len(jobs_)}: {kind} · frame {done} of {total}{eta}",
                                       "done": i * 1000 + int(1000 * done / max(1, total)), "total": len(jobs_) * 1000}))
                _p, enc = anim.make_overlay_video(kind, os.path.join(folder, name), seconds=opt["seconds"], fps=opt["fps"],
                                                  size=opt["size"], shape=shape, bg=bg, quality=opt["quality"],
                                                  encoder=opt["encoder"], seed=seed, progress=prog, stop=self.stop_flag.is_set)
                title, kw = anim.overlay_meta(kind, bg, shape, opt["size"], opt["fps"])
                if shape == "square":
                    title += ", Square"
                    kw = list(dict.fromkeys(kw + ["square", "square video"]))[:49]
                try:
                    anim.embed_meta(os.path.join(folder, name), title, kw, title)
                except Exception as e:
                    self._log(f"Couldn't write the title and keywords into {name}: {e}")
                self._log(f"🎞 Saved {name} in {_fmt_secs(time.time() - t_start)} ({enc})")
                rows.append((name, title, kw))
                with open(os.path.join(folder, name.rsplit(".", 1)[0] + ".txt"), "w", encoding="utf-8") as fh:
                    fh.write(title + "\n\n" + ", ".join(kw) + "\n")
                with open(csvs.path("adobe_stock_videos.csv"), "w", newline="", encoding="utf-8") as fh:
                    w = csv.writer(fh)
                    w.writerow(["Filename", "Title", "Keywords", "Category", "Releases"])
                    for nm, tt_, kws in rows:
                        w.writerow([nm, tt_, ", ".join(kws), "8", ""])
                head = ["Filename", "Description", "Keywords", "Categories", "Editorial", "Mature Content"]
                S_.write_csv(csvs.path("shutterstock_videos.csv"), head,
                             [[nm, S_.ss_description(tt_), ",".join(S_.ss_keywords(kws)), "Backgrounds/Textures,Holidays", "No", "No"]
                              for nm, tt_, kws in rows])
            if rows:
                self._progress(f"✔ {len(rows)} overlay clip(s) saved in {folder}", folder=folder, done=1, total=1)
            else:
                self._progress("No overlay clips made", done=1, total=1)
        if self._run_bg(work, "Making overlay clips…"):
            self.s_status.configure(text=f"Making {len(jobs_)} overlay clip(s)…")

    def _save_recipe(self, folder, name, rec):
        """Everything needed to make this exact video again (bigger), kept beside the videos in _recipes.json."""
        import json
        p = os.path.join(folder, "_recipes.json")
        try:
            with open(p, encoding="utf-8") as fh:
                allr = json.load(fh)
        except Exception:
            allr = {}
        allr[name] = rec
        try:
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(allr, fh, default=str, indent=1)
        except Exception as e:
            self._log(f"Couldn't save the video recipe for {name}: {e}")

    def _simple_remake_run(self, src_folder, opt, only=None):
        """Remake the videos still in a drafts folder at the chosen size and frame rate, exactly as they were. only: these of them,
        whether their files are still there or not."""
        import json
        try:
            with open(os.path.join(src_folder, "_recipes.json"), encoding="utf-8") as fh:
                recipes = json.load(fh)
        except Exception:
            messagebox.showinfo("Remake drafts", "That folder has no video recipes. Pick a folder of videos made with "
                                "version 1.62 or later.", parent=self)
            return
        todo = [(n, r) for n, r in recipes.items() if (n in only if only is not None else os.path.exists(os.path.join(src_folder, n)))]
        if not todo:
            messagebox.showinfo("Remake drafts", "None of the draft videos are left in that folder.", parent=self)
            return
        tag = ("4K" if opt["size"] == "4k" else "HD") + f" {opt['fps']}fps"
        folder, k = src_folder.rstrip("/\\") + f" - {tag}", 2
        while os.path.exists(folder):                                 # never over videos that are there
            folder = src_folder.rstrip("/\\") + f" - {tag} {k}"
            k += 1
        items = []
        for _nm, r in todo:
            items.append({"style": r["style"], "seed": r["seed"], "season": r.get("season"), "meta": r.get("meta") or {}, "info": r.get("info") or {}, "shapes": [r.get("shape", "wide")],
                          "s": {"category": r["category"], "W": r["W"], "H": r["H"], "mood": r["mood"], "season": r.get("season"), "params": r.get("params") or {}, "rand_size": r.get("ratio")},
                          "opt": dict(opt, motion=r.get("camera", "auto"), action=r.get("action", "auto"), extra=r.get("extra", "none"), windows="auto", winback="auto", effect="none",
                                      seconds=r.get("seconds", opt["seconds"]))})
        work, _f, n = self._video_job(opt, items, folder=folder)
        self._videos_begin(work.run, f"{n} video{'s' if n > 1 else ''} at {tag}")

    def _simple_one_video(self, opt, c, s, meta, info, i, total_n, folder, shape, rows, csvs=None):
        """One video of one design in one shape; adds its row to the CSVs. False when Auto skipped it, None when it was cancelled.
        csvs: the run's sites.RunCsvs, so every run writes its own dated CSVs and never replaces another run's."""
        import csv
        from vsg import anim
        kept, row = range(total_n), c.get("_row") or {}
        ask = s.get("rand_size") or opt.get("ratio")
        ask = ask if isinstance(ask, float) else None
        over = {k: opt[q] for k, q in (("win_motion", "windows"), ("win_back", "winback")) if opt.get(q, "auto") != "auto"}
        if over:                                                                # chosen for this run: it goes before what the design was kept with
            s = dict(s, params=dict(s["params"], **over))
        tag = anim.SHAPE_TAG.get(shape, "") + ("_4k" if opt["size"] == "4k" else "_hd") + f"_{opt['fps']}fps"
        fx_ = opt.get("effect") or "none"
        if fx_ == "none" and str(opt.get("extra")).startswith("fx:"):          # a draft that is made again
            fx_ = opt["extra"][3:].partition("+")[0]
        name = f"{c['style']}_{c['seed']}{'' if fx_ == 'none' else '_' + fx_}{tag}.{opt['fmt']}"
        self._progress(f"🎞 Video {i + 1} of {total_n}: {meta.get('title', c['style'])[:60]}…")
        t_start = time.time()

        def prog(_m, done=0, total=1, i=i, t_start=t_start, title=meta.get("title", c["style"])[:50]):
            el = time.time() - t_start
            left = el / done * (total - done) if done > 3 else None
            eta = f" · about {_fmt_secs(left)} left" if left is not None else ""
            row.update(frame=done, frames=total, left=left)
            self.q.put((None, {"vstatus": f"🎞 Video {i + 1} of {len(kept)}: {title} · frame {done} of {total}{eta}",
                               "done": i * 1000 + int(1000 * done / max(1, total)), "total": len(kept) * 1000}))
        res = anim.make_video(s["category"], c["style"], c["seed"], s["W"], s["H"], s["mood"], c.get("season", s["season"]),
                              s["params"], os.path.join(folder, name), seconds=opt["seconds"], fps=opt["fps"], size=opt["size"],
                              motion=c.get("motion") or opt["motion"], fmt=opt["fmt"], quality=opt["quality"], encoder=opt["encoder"],
                              glow=opt["glow"], dither=opt["dither"], action=opt.get("action", "auto"),
                              extra=opt.get("extra", "auto"), progress=prog, stop=lambda: self.stop_flag.is_set() or bool(row.get("cancel")),
                              shape=shape, effect=opt.get("effect", "none"), ratio=ask)
        if self.stop_flag.is_set() or row.get("cancel"):      # only a part of it was made
            try:
                os.remove(os.path.join(folder, name))
            except OSError:
                pass
            return None
        if res is None:
            return False
        _path, camera, loops, enc_used, extra_used = res
        self._log(f"🎞 Saved {name} in {_fmt_secs(time.time() - t_start)} ({'seamless loop' if loops else camera.replace('_', ' ')}, {enc_used})")
        title, kw = anim.video_meta(meta, opt["size"], opt["fps"], loops, anim.LIVE.get(c["style"]) or ("moves" if anim.moves(c["style"], c["s"]["category"]) else None), extra_used)
        is_ = anim.looks(s["W"], s["H"], shape, ask, batch.CATEGORIES[s["category"]][0] == "pattern")
        if is_ != "wide":
            title += ", Vertical" if is_ == "vertical" else ", Square"
            kw = list(dict.fromkeys(kw + (["vertical", "vertical video", "social media"] + ["9:16"] * (shape == "vertical" or abs(s["W"] / s["H"] - 9 / 16) < 0.02) if is_ == "vertical" else ["square", "square video", "social media", "1:1"])))[:49]
        try:                                  # the title and keywords go inside the video file too
            anim.embed_meta(os.path.join(folder, name), title, kw, meta.get("description") or title)
        except Exception as e:
            self._log(f"Couldn't write the title and keywords into {name}: {e}")
        rows.append((name, title, kw, info, enc_used))
        with open(os.path.join(folder, name.rsplit(".", 1)[0] + ".txt"), "w", encoding="utf-8") as fh:
            fh.write(title + "\n\n" + ", ".join(kw) + "\n")
            if (info or {}).get("by"):                      # based on somebody else's model: the credit goes with it, and it stays out of the stock sites' CSVs
                from vsg.brickfree import credit
                fh.write("\n" + credit(info["by"]) + "\nNot for Adobe Stock.\n")
        self._save_recipe(folder, name, dict(category=s["category"], style=c["style"], seed=c["seed"], W=s["W"], H=s["H"],
                                             mood=s["mood"], season=c.get("season", s["season"]), params=s["params"],
                                             camera=camera, action=opt.get("action", "auto"), extra=extra_used or "none",
                                             shape=shape, ratio=ask, seconds=opt["seconds"], meta=meta, info=info))
        from vsg import sites as S_
        if csvs is None:
            csvs = S_.RunCsvs(folder)
        with open(csvs.path("adobe_stock_videos.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)                   # rewritten after every video, so stopping early keeps it complete
            w.writerow(["Filename", "Title", "Keywords", "Category", "Releases"])
            for nm, tt_, kws, _inf, *_e in rows:
                if (_inf or {}).get("by") or nm.endswith(".gif"):           # (the sites take no GIFs)
                    continue
                w.writerow([nm, tt_, ", ".join(kws), "8", ""])      # 8 = Graphic Resources
        from vsg import sites as S_               # Shutterstock's footage CSV, ready before you upload
        head = ["Filename", "Description", "Keywords", "Categories", "Editorial", "Mature Content"]
        ss_rows = []
        for nm, tt_, kws, inf, *_e in rows:
            if (inf or {}).get("by") or nm.endswith(".gif"):
                continue
            cats = S_.ss_video_categories(S_.ss_categories(inf))   # footage has its own list
            adult = any(k in ("xxx", "porn", "adult", "adult content", "18+") for k in kws)
            ss_rows.append([nm, S_.ss_description(tt_), ",".join(S_.ss_keywords(kws)), ",".join(cats), "No", "Yes" if adult else "No"])
        S_.write_csv(csvs.path("shutterstock_videos.csv"), head, ss_rows)
        return True

    def _simple_import_picks(self):
        """Load a picks file exported from the phone swipe page: its ratings join the ratings here, and every 👍 design
        is rebuilt at full detail and added to KEPT, ready to save for the sites like any kept design."""
        import json
        from tkinter import filedialog
        from vsg import params as _params
        path = filedialog.askopenfilename(title="Import phone picks", filetypes=[("Vector Studio picks", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            rows = data.get("ratings") or data.get("picks") or []
        except (OSError, ValueError) as e:
            messagebox.showerror("Import phone picks", f"Couldn't read that file: {e}")
            return
        added = 0
        for r in rows:                                  # ratings from the phone teach the Create page too
            cat, st = r.get("category"), r.get("style")
            if cat not in batch.CATEGORIES or st not in batch.CATEGORIES[cat][1].GENERATORS:
                continue
            score = {"negative": -1, "neutral": 0, "positive": 1}.get(r.get("rating"), 0)
            try:
                ratings.add(score, cat, st, batch.CATEGORIES[cat][1].STYLES.get(st, st), int(r.get("seed", 0)), int(r.get("color_seed", 0)),
                            r.get("mood", "random"), r.get("season") or "", f"{r.get('W')}x{r.get('H')}", r.get("title", ""))
                added += 1
            except (OSError, ValueError, TypeError):
                pass
        picks = [r for r in rows if r.get("rating") == "positive" and r.get("category") in batch.CATEGORIES
                 and r.get("style") in batch.CATEGORIES[r["category"]][1].GENERATORS]
        self._simple_rate_count()
        self._log(f"Imported {added} phone ratings; rebuilding {len(picks)} picks…")
        if not picks:
            messagebox.showinfo("Import phone picks", f"Imported {added} ratings. There were no 👍 picks to add.")
            return
        jobs = []
        for r in picks:                                  # the same settings the phone used, so each design comes out the same
            s = self._simple_settings(cat=r["category"])
            rp = _params.RenderParams.from_dict(r.get("params") or {})     # scale, density, colors... edited on the phone
            if r.get("color_seed"):
                rp.color_seed = int(r["color_seed"])
            rp.iso_turn = float(r.get("iso_turn") or 0.0)         # the angle chosen on the phone for 3D scenes
            rp.iso_tilt = float(r.get("iso_tilt") or 1.0)
            s = dict(s, category=r["category"], W=int(r.get("W") or s["W"]), H=int(r.get("H") or s["H"]), mood=r.get("mood") or "random",
                     season=r.get("season") or None, season_label="", params=rp.to_dict(), styles=[r["style"]])
            jobs.append((s, r["style"], int(r["seed"])))
        self.s_status.configure(text=f"Rebuilding {len(jobs)} phone picks…")

        def work():
            done = 0
            for s, style, seed in jobs:
                try:
                    mod = batch.CATEGORIES[s["category"]][1]
                    doc, info, meta = batch.make_one(mod, style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"])
                    img = render(doc, 1100)
                    self.q.put((None, {"pick_add": {"s": s, "style": style, "seed": seed, "img": img, "meta": meta, "season": info.get("season")}}))
                    done += 1
                except Exception as e:
                    self.q.put((f"Couldn't rebuild {style} {seed}: {e}", {}))
            self.q.put((f"Added {done} phone picks to KEPT - press Save kept designs to make the full files.", {"pick_done": done}))
        threading.Thread(target=work, daemon=True).start()

    def _simple_pick_add(self, cur):
        if not any(self._same(k, cur) for k in self.s_kept):
            self.s_kept.append(cur)
            self._simple_draw_kept()
            self.s_kept_cv.yview_moveto(1.0)

    def _simple_rate_count(self):
        rows = ratings.load()
        if not hasattr(self, "s_rate_lbl"):
            return
        n = {k: sum(1 for r in rows if r.get("rating") == k) for k in ("negative", "neutral", "positive")}
        self.s_rate_lbl.configure(text=f"{len(rows)} rated  ·  👎 {n['negative']}  😐 {n['neutral']}  ⭐ {n['positive']}  ·  export from Show log"
                                  if rows else "Arrow keys: ← bad, ↑ neutral, → good (Backspace goes back)")

    def _simple_render(self, s, style, seed, color_seed, new=False):
        self.s_gen += 1
        gen = self.s_gen
        if color_seed:
            s = dict(s, params=dict(s["params"], color_seed=color_seed))
        self.s_info.configure(text="Drawing…")
        self.s_kw.configure(text="")
        mod = batch.CATEGORIES[s["category"]][1]

        side = self._s_preview_side()
        from vsg import prefetch
        prefetch.drop("card")                        # an earlier one nobody waits for any more
        if getattr(self, "_pf_key", None) != self._pf_sig():
            prefetch.drop("ahead")                   # drawn ahead for options that were changed since
        if prefetch.ready():                         # not in here: drawing would hold up the window
            try:
                fut = prefetch.submit("card", s["category"], style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"], side, s.get("must", ()) if new else ())
            except Exception:
                prefetch.mark_broken()
            else:
                def done(f):
                    if f.cancelled() or gen != self.s_gen:
                        return
                    try:
                        img, meta, season = f.result()
                    except Exception as e:
                        if type(e).__name__ == "BrokenProcessPool":
                            prefetch.mark_broken()   # draw it in here after all
                            self.q.put((None, {"call": lambda: gen == self.s_gen and self._simple_render(s, style, seed, 0, new)}))
                        else:
                            self.q.put((f"Preview failed: {e}", {}))
                        return
                    self.q.put((None, {"sprev": (gen, {"s": s, "style": style, "seed": meta.pop("_seed", seed), "made": meta.pop("_made", {}),
                                                       "img": img, "meta": meta, "season": season})}))
                fut.add_done_callback(done)
                return

        def work():
            try:
                from vsg import anim, find
                params.MADE.set({})
                anim.QUICK.set(True)                 # (this thread only draws this one)
                doc, info, meta, used = find.make_one(mod, s["category"], style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"], s.get("must", ()) if new else ())
                cur = {"s": s, "style": style, "seed": used, "meta": meta, "season": info.get("season"), "made": info.get("made") or {}}
                if side > 500:                       # a quick small version first, so there is no blank wait
                    self.q.put((None, {"sprev": (gen, dict(cur, img=render(doc, 420), rough=True))}))
                if gen != self.s_gen:
                    return
                self.q.put((None, {"sprev": (gen, dict(cur, img=render(doc, side)))}))
            except Exception as e:
                self.q.put((f"Preview failed: {e}", {}))
        threading.Thread(target=work, daemon=True).start()

    def _simple_got(self, gen, cur):
        if gen != self.s_gen:
            return
        was = self.s_cur
        if was and was.get("meta_override") and "meta_override" not in cur and self._same(was, cur):
            cur["meta_override"] = was["meta_override"]      # the same design drawn again keeps its edited words
        if cur.pop("rough", False):                  # the quick small version: show it, the sharp one follows
            self.s_cur = cur
            self._simple_show()
            self._simple_meta_text()
            return
        self.s_cur = cur
        self.s_hist.append(cur)
        del self.s_hist[:-40]
        self._simple_show()
        self._simple_meta_text()
        self._fav_show()
        self._pf_fill()
        self._pf_ready_soon()
        self._simple_motion_start(gen)

    # ------------------------------------------------------------- moving preview
    def _simple_motion_start(self, gen):
        """Designs that move get a small looping preview of their video movement (and Auto extra) on the card, so the
        movement can be judged before making a 4K video. V turns it off or on. It only starts once a card has been
        on screen for a moment: swiping quickly doesn't queue up frames nobody sees."""
        self._s_motion = None
        if getattr(self, "_s_motion_wait", None):
            try:
                self.after_cancel(self._s_motion_wait)
            except Exception:
                pass
        self._s_motion_wait = self.after(600, lambda: self._simple_motion_go(gen))

    def _simple_motion_go(self, gen):
        self._s_motion_wait = None
        if gen != self.s_gen:
            return
        c = self.s_cur
        if not c or not self.ui.get("motion_preview", True):
            return
        from vsg import anim
        s = c["s"]
        args = (s["category"], c["style"], c["seed"], s["W"], s["H"], s["mood"], c.get("season") or s["season"], s["params"])
        shown = getattr(self, "_s_photo", None)            # as sharp as it is shown
        jobs_ = anim.preview_jobs(*args, side=int(min(960, max(560, shown.width(), shown.height()))) if shown else 560)
        if not jobs_:
            if batch.CATEGORIES[s["category"]][0] != "pattern":
                return

            def tile():                                  # seamless patterns slide by one tile, as in their videos
                try:
                    frames = anim.preview_tile(*args)
                except Exception as e:
                    self.q.put((f"Motion preview failed: {e}", {}))
                    return
                if frames and gen == self.s_gen:
                    self.q.put((None, {"smotion": (gen, frames)}))
            threading.Thread(target=tile, daemon=True).start()
            return

        def work():
            try:
                from vsg import prefetch
                pool = prefetch.pool()
            except Exception:
                pool = None
            frames = []
            try:
                if pool is not None:
                    futs = [pool.submit(anim.preview_frame, j) for j in jobs_]
                    for f in futs:
                        if gen != self.s_gen:
                            for g in futs:
                                g.cancel()
                            return
                        frames.append(f.result())
                else:
                    for j in jobs_:
                        if gen != self.s_gen:
                            return
                        frames.append(anim.preview_frame(j))
            except Exception as e:
                self.q.put((f"Motion preview failed: {e}", {}))
                return
            self.q.put((None, {"smotion": (gen, frames)}))
        threading.Thread(target=work, daemon=True).start()

    def _simple_motion_got(self, gen, frames):
        if gen != self.s_gen or not frames or not self.ui.get("motion_preview", True):
            return
        import sys
        # frames become Tk pictures one at a time as they're first played (all at once froze the window)
        self._s_motion = {"gen": gen, "frames": frames, "photos": [None] * len(frames), "i": 0,
                          "fit": sys.modules[type(self).__module__].fit_photo, "drawn": False}
        from vsg import anim
        self._simple_motion_tick(int(1000 * anim.PREVIEW_SECS / max(1, len(frames))))

    def _simple_motion_tick(self, ms):
        m = getattr(self, "_s_motion", None)
        if not m or m["gen"] != self.s_gen:
            return
        if getattr(self, "sizing", False):
            return self.after(120, lambda: self._simple_motion_tick(ms))
        cv = self.s_canvas
        cw, ch = max(50, cv.winfo_width()), max(50, cv.winfo_height())
        k = m["i"] % len(m["frames"])
        m["i"] += 1
        if m.get("size") != (cw, ch):                   # window resized: make the pictures again at the new size
            m["photos"], m["size"], m["drawn"] = [None] * len(m["frames"]), (cw, ch), False
        if m["drawn"] and not cv.find_withtag("motion"):    # the card was redrawn underneath: put the preview back
            m["drawn"] = False
        ph = m["photos"][k]
        if ph is None:
            still = getattr(self, "_s_photo", None)     # exactly over the still picture, not smaller
            fr = m["frames"][k]
            if still and abs(still.width() / still.height() - fr.width / fr.height) < 0.03 and max(still.width() - cw, still.height() - ch) < 0:
                ph = ImageTk.PhotoImage(fr.resize((still.width(), still.height()), Image.BICUBIC))
            else:
                ph = m["fit"](fr, cw - 24, ch - 24)
            m["photos"][k] = ph
        if not m["drawn"]:                              # the picture and its label are made once; each tick swaps the image
            cv.delete("motion")
            m["img_id"] = cv.create_image(cw // 2, ch // 2, image=ph, tags="motion")
            iw, ih = ph.width(), ph.height()
            x, y = cw // 2 - iw // 2 + 10, ch // 2 + ih // 2 - 10
            cv.create_rectangle(x, y - 22, x + 128, y, fill="#000000", outline="", tags="motion")
            cv.create_text(x + 8, y - 11, text="▶ movement  (V)", anchor="w", fill="white", font=("Segoe UI", 9), tags="motion")
            m["drawn"] = True
        else:
            cv.itemconfigure(m["img_id"], image=ph)
        self.after(ms, lambda: self._simple_motion_tick(ms))

    def _simple_motion_toggle(self, on=None):
        """Video preview on the card: the checkbox, or V to flip it."""
        on = (not self.ui.get("motion_preview", True)) if on is None else bool(on)
        self.ui["motion_preview"] = on
        try:
            self.s_motion_var.set(on)
        except Exception:
            pass
        try:
            from vsg import jobs
            jobs._save("ui.json", self.ui)
        except Exception:
            pass
        if on:
            self._simple_motion_start(self.s_gen)
        else:
            self._s_motion = None
            if not self._b_many():
                self._simple_show()
        self.s_status.configure(text="Movement preview on: designs that move play a short loop (V)" if on else
                                "Movement preview off (V turns it back on)")

    def _simple_meta(self, c):
        return dict(c["meta"], **{k: v for k, v in (c.get("meta_override") or {}).items() if v})

    def _simple_meta_text(self):
        c = self.s_cur
        if not c:
            return
        m = self._simple_meta(c)
        kept = any(self._same(k, c) for k in self.s_kept)
        style_lab = batch.CATEGORIES[c["s"]["category"]][1].STYLES.get(c["style"], c["style"])
        text = ("✔ Kept · " if kept else "") + m["title"]
        self.s_info.configure(text=text)
        two = 2 * tkfont.Font(font=self.s_info.cget("font")).metrics("linespace") + 4
        while self.s_info.winfo_reqheight() > two and " " in text:      # two lines at most; the whole title is in Edit
            text = text.rstrip("… ").rsplit(" ", 1)[0] + " …"
            self.s_info.configure(text=text)
        self.s_kw.configure(text=f"{style_lab}  ·  {len(m.get('keywords', []))} keywords: " + ", ".join(m.get("keywords", [])[:10]) + " …"
                            + ("   ✎ edited" if c.get("meta_override") else ""))
        from vsg import press
        if c["style"] in press.SINGLE and c["s"]["category"] == "Retro 3D & dither":
            self.s_status.configure(text="👆 Click any blob in the big picture to give just that one an effect.")
        elif self._can_parts(c):
            self.s_status.configure(text="👆 Click any part of the big picture to put an effect on just that part.")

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

    def _simple_show_soon(self):
        """Resizing fires many events; redraw once it settles."""
        if getattr(self, "_s_show_after", None):
            self.after_cancel(self._s_show_after)
        self._s_show_after = self.after(60, self._simple_show)

    def _simple_show(self):
        import sys
        self._s_show_after = None
        cv = self.s_canvas
        cv.delete("all")
        if not self.s_cur or self._b_many():
            return
        self._simple_logo_row()
        cw, ch = max(50, cv.winfo_width()), max(50, cv.winfo_height())
        self._s_photo = sys.modules[type(self).__module__].fit_photo(self.s_cur["img"], cw - 24, ch - 24)
        cv.create_image(cw // 2, ch // 2, image=self._s_photo)
        iw, ih = self._s_photo.width(), self._s_photo.height()
        if any(self._same(k, self.s_cur) for k in self.s_kept):
            x, y = cw // 2 + iw // 2 - 14, ch // 2 - ih // 2 + 14
            cv.create_oval(x - 26, y - 4, x + 4, y + 26, fill="#2fbf71", outline="")
            cv.create_text(x - 11, y + 11, text="✔", fill="white", font=("Segoe UI Semibold", 12))

    # ------------------------------------------------------------- logos: open one, see it in other versions
    def _simple_logo_row(self):
        """The logo buttons, or for a set of logos the hint that one can be clicked."""
        from vsg import logos
        c = self.s_cur
        if not c or c["s"]["category"] != "Logo symbols":
            self.s_logo_row.grid_remove()
            return
        self.s_logo_row.grid()
        one = c["style"] in logos.BY_CODE
        sheet = c["style"] in ("symbol_like", "symbol_looks") or not one
        self.s_logo_hint.pack_forget()
        for b in self.s_logo_btns:
            b.pack_forget()
        if one:
            for b in self.s_logo_btns:
                b.pack(side="left", padx=(0, 6))
        if sheet:
            self.s_logo_hint.configure(text="Click one to open it." if one else "Click any logo in the set to open it on its own.")
            self.s_logo_hint.pack(side="left", padx=(4, 0))

    def _simple_logo(self, style):
        from vsg import logos
        c = self.s_cur
        if c and c["s"]["category"] == "Logo symbols" and c["style"] in logos.BY_CODE:
            self._simple_render(c["s"], style, c["seed"], 0)

    def _simple_logo_click(self, e):
        from vsg import logos
        if self._blob_click(e):
            return
        c = self.s_cur
        if not c or c["s"]["category"] != "Logo symbols" or (c["style"] in logos.BY_CODE and c["style"] not in ("symbol_like", "symbol_looks")):
            return
        cv, ph = self.s_canvas, getattr(self, "_s_photo", None)
        if not ph:
            return
        s = c["s"]
        u = (e.x - (cv.winfo_width() - ph.width()) / 2) / max(1, ph.width()) * s["W"]
        v = (e.y - (cv.winfo_height() - ph.height()) / 2) / max(1, ph.height()) * s["H"]
        try:
            info = batch.make_one(logos, c["style"], c["seed"], s["W"], s["H"], s["mood"], s["season"], s["params"])[1]
        except Exception as x:
            self._log(f"Couldn't open that logo: {x}")
            return
        for x, y, h, code in info.get("cells", ()):
            if abs(u - x) < h and abs(v - y) < h:
                self._simple_render(dict(s, params={k: q for k, q in s["params"].items() if k != "color_seed"}), info.get("open", "symbol_one"), code, 0)
                return

    @staticmethod
    def _same(a, b):
        key = lambda c: (c["style"], c["seed"], c["s"]["category"], c["s"]["W"], c["s"]["H"], c["s"]["mood"], c["s"]["season"],
                         {k: v for k, v in c["s"]["params"].items() if k != "color_seed" or v})
        return key(a) == key(b)

    def _simple_keep(self):
        c = self.s_cur
        if not c:
            return
        if not any(self._same(k, c) for k in self.s_kept):
            self.s_kept.append(c)
            self._simple_draw_kept()
            self.s_kept_cv.yview_moveto(1.0)
        if self.b_focus:                     # opened from the wall: stay on it, or go on as "After Keep" says
            if self.s_after.get() == "Same design, new colors":
                return self._simple_colors()
            self._simple_show()
            return self._simple_meta_text()
        after = self.s_after.get()
        recolored = bool(c["s"]["params"].get("color_seed"))
        if after == "Same design, new colors" or (after == "Smart" and recolored):
            self._simple_colors()          # stay on this design: more colors of it
        else:
            self._simple_next()

    def _simple_kept_pos(self, i):
        cols, tw, th = self.KEPT_COLS, self.KEPT_TW, self.KEPT_TH
        cw = max(self.s_kept_cv.winfo_width(), 2 * tw + 20)
        gap = (cw - cols * tw) // (cols + 1)
        return gap + (i % cols) * (tw + gap), 8 + (i // cols) * (th + 8)

    def _simple_draw_kept(self):
        cv = self.s_kept_cv
        cv.delete("all")
        self._s_kept_hot = None
        self._kept_store()
        self._s_thumbs = []
        n = len(self.s_kept)
        self.s_kept_lbl.configure(text=f"KEPT  ·  {n}")
        if not n:
            cv.create_text(max(cv.winfo_width(), 300) // 2, 90, text="Nothing kept yet.\n\nPress 👍 Keep on the\ndesigns you like.\n\nThey stay here until you\nsave or remove them.",
                           fill="#888888", font=("Segoe UI", 10), justify="center")
            cv.configure(scrollregion=(0, 0, 0, 0))
            return
        for i, c in enumerate(self.s_kept):
            ph = c.get("_kept_ph")          # made once per kept design
            if ph is None:
                im = c["img"].copy()
                im.thumbnail((self.KEPT_TW, self.KEPT_TH), Image.BILINEAR)
                ph = c["_kept_ph"] = ImageTk.PhotoImage(im)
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
        i = self._simple_kept_index(e) if 0 <= e.x < cv.winfo_width() and 0 <= e.y < cv.winfo_height() else None
        if i == getattr(self, "_s_kept_hot", None):          # still the same one: nothing to draw again
            return
        self._s_kept_hot = i
        cv.delete("hover")
        if i is None:
            cv.configure(cursor="")
            return
        x, y = self._simple_kept_pos(i)
        cv.configure(cursor="hand2")
        cv.create_rectangle(x, y, x + self.KEPT_TW, y + self.KEPT_TH, outline="#57c8ff", width=2, tags="hover")
        cv.create_oval(x + self.KEPT_TW - 24, y + 4, x + self.KEPT_TW - 4, y + 24, fill="#e5484d", outline="", tags="hover")
        cv.create_text(x + self.KEPT_TW - 14, y + 14, text="✕", fill="white", font=("Segoe UI Semibold", 9), tags="hover")

    def _simple_unkeep(self, e):
        i = self._simple_kept_index(e)
        if i is None:
            return
        self._s_kept_hot = None
        x, y = self._simple_kept_pos(i)
        ex, ey = self.s_kept_cv.canvasx(e.x), self.s_kept_cv.canvasy(e.y)
        if ex < x + self.KEPT_TW - 30 or ey > y + 30:        # the ✕ removes it, anywhere else opens it
            return self._b_open(None, self.s_kept[i])
        self._undo_kept("removed a kept design")
        del self.s_kept[i]
        self._kept_changed()

    def _kept_changed(self):
        self._simple_draw_kept()
        self._b_repaint()
        self._simple_show()
        self._simple_meta_text()

    def _simple_clear_kept(self):
        if self.s_kept:                      # no question first: it can be undone
            n = len(self.s_kept)
            self._undo_kept(f"cleared {n} kept design{'s' if n > 1 else ''}")
            self.s_kept = []
            self._kept_changed()
            self.status.configure(text=f"{n} kept design{'s' if n > 1 else ''} removed. Ctrl+Z brings {'them' if n > 1 else 'it'} back")

    # ------------------------------------------------------------- save / auto / upload
    def _simple_sites_summary(self):
        if not hasattr(self, "s_sites_lbl"):
            return
        on = [SITES.SITES[s]["label"] for s, v in self.site_vars.items() if v.get()]
        extra = [n for n, v in (("PNG", self.f_png[2000]), ("SVG", self.f_svg), ("PDF", self.f_pdf)) if v.get()]
        txt = ", ".join(on) if on else "No site ticked yet"
        if extra:
            txt += "  ·  plus " + ", ".join(extra)
        self.s_sites_lbl.configure(text=txt)

    def _simple_to_batch(self):
        """Carry the Create settings over to the Batch page, for its extra options."""
        if self.s_cat.get() in (ANYTHING, VIDEO, FAVORITES):
            self._go("Batch")
            return
        s = self._simple_settings()
        s["count"] = self._s_n()
        s["mix_it_up"] = self.s_mixit.get()
        self.apply_settings(s)
        self._go("Batch")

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
            cands.append({"category": s["category"], "style": c["style"], "seed": c["seed"], "season": c.get("season", s["season"]), "mood": s["mood"],
                          "params": s["params"], "W": s["W"], "H": s["H"], "palette": "", "meta": {}, "keep": True,
                          "sig": (compliance.dhash(th), compliance.color_sig(th)), "thumb": th, "meta_override": c.get("meta_override")})
        out = self.s_output.get()
        vopt = self._video_opt()
        items = self._with_moves([dict(c) for c in self.s_kept], vopt)
        if out == "video":                                     # videos only: nothing exported as vectors
            return self._simple_videos_run(vopt, items)
        self.s_pb["maximum"], self.s_pb["value"] = len(cands), 0
        self._s_saving = len(cands)
        self._s_saved = list(self.s_kept)          # more can be kept while these are being saved

        vwork = self._video_job(vopt, items, cur["out"])[0] if out == "both" else None      # set up here, on the UI thread
        if vwork and self.worker and self.worker.is_alive():
            self._vlist().drop(vwork.run)

        def job():
            res = batch.export(cands, cur["fmt"], cur["out"], True, self._progress, self.stop_flag.is_set,
                               cur["dedupe"], cur["sites"], cur["split_icons"], False, cur["formats"])
            if vwork and not self.stop_flag.is_set():
                vwork()
            return res
        if self._run_bg(job, "Saving…"):
            self.s_status.configure(text=f"Saving {len(cands)} designs{' and making their videos' if out == 'both' else ''}…")

    def _video_pairs(self):
        if not hasattr(self, "_vpairs"):
            from vsg import anim
            self._vpairs = anim.video_pairs()
        return self._vpairs

    def _simple_auto(self):
        if self.s_cat.get() == VIDEO:            # video batch: make N new video scenes straight to video files
            return self._simple_videos(new_n=self._s_n())
        if self.s_cat.get() in (ANYTHING, FAVORITES):
            return self._simple_auto_mixed()
        s = self._simple_settings()
        s["count"] = self._s_n()
        s["mix_it_up"] = self.s_mixit.get()
        if not s["sites"]:
            messagebox.showinfo("Vector Studio", "Tick at least one site you sell on.")
            return
        os.makedirs(s["out"], exist_ok=True)
        out = self.s_output.get()
        if out == "video":                                     # new designs of this category, straight to video
            return self._simple_videos_run(self._video_opt(), self._new_video_items(s["count"]))
        self.s_pb["maximum"], self.s_pb["value"] = s["count"], 0
        self._s_saving = -1
        vopt, base = self._video_opt(), s["out"]
        if self._run_bg(lambda: self._then_videos(self._run_settings(s), out, vopt, base), "Making designs…"):
            self.s_status.configure(text=f"Making {s['count']} {s['category'].lower()}{' and their videos' if out == 'both' else ''}… "
                                         "you can keep browsing meanwhile.")

    MATCH = (("wide", "Wide 16:9", 16 / 9), ("vertical", "Vertical 9:16", 9 / 16), ("square", "Square 1:1", 1.0), ("tall", "Tall 4:5", 4 / 5))

    @staticmethod
    def _match_cands(items, shapes):
        """The designs of a matching set as pictures: every design once in each of the shapes (keys of MATCH), in its own colours."""
        ratio = {k: q for k, _n, q in SimpleMode.MATCH}
        out = []
        for c in items:
            s = c["s"]
            th = c["img"].copy()
            th.thumbnail((360, 360))
            sig = (compliance.dhash(th), compliance.color_sig(th))            # remembered, so later batches don't repeat this design
            for k in shapes:
                W, H = batch.size_for(s["category"], ratio[k])
                out.append({"category": s["category"], "style": c["style"], "seed": c["seed"], "season": c.get("season", s["season"]), "mood": s["mood"], "params": s["params"],
                            "W": W, "H": H, "palette": "", "meta": {}, "keep": True, "meta_override": c.get("meta_override"), "sig": sig, "file_name": f"{c['style']}-{c['seed']}-{k}"})
        return out

    def _matching_set(self):
        """The design on screen (or all kept ones) as wide, vertical and square videos and as pictures, all in the same colours, in one folder."""
        cur, kept = None if self._b_many() else self.s_cur, list(self.s_kept)            # (the wall shows many designs: then it is the kept ones)
        if not cur and not kept:
            messagebox.showinfo("Vector Studio", "Open one design (click it) or keep a few first, then turn them into a matching set.")
            return
        ui = self.ui
        win = tk.Toplevel(self)
        win.title("Matching set")
        win.transient(self)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🧩 Matching set", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="One design in every shape you need, laid out again for each one in the same colours. Everything goes into one folder.",
                  style="Hint.TLabel", wraplength=640).pack(anchor="w", pady=(2, 10))
        which = tk.StringVar(value="cur" if cur else "kept")
        if cur and kept:
            wr = ttk.Frame(f)
            wr.pack(anchor="w", pady=(0, 8))
            ttk.Radiobutton(wr, text="The design on screen", variable=which, value="cur").pack(side="left", padx=(0, 14))
            ttk.Radiobutton(wr, text=f"All {len(kept)} kept designs" if len(kept) > 1 else "The kept design", variable=which, value="kept").pack(side="left")
        was = {"v": ui.get("set_videos", ["wide", "vertical", "square"]), "p": ui.get("set_pictures", ["wide"])}
        g = ttk.Frame(f)
        g.pack(anchor="w")
        seen, ticks = [], {"v": {}, "p": {}}
        for i, (k, name, _q) in enumerate(self.MATCH):
            ttk.Label(g, text=name).grid(row=0, column=i + 1, padx=8)
            lb = tk.Label(g, bg=self.canvas_bg, width=1)
            lb.grid(row=1, column=i + 1, padx=8, pady=(4, 6))
            seen.append(lb)
        for j, (t, label) in enumerate((("v", "🎞 Video"), ("p", "🖼 Picture"))):
            ttk.Label(g, text=label).grid(row=j + 2, column=0, sticky="w", padx=(0, 10))
            for i, (k, _name, _q) in enumerate(self.MATCH):
                if t == "v" and k == "tall":
                    continue
                ticks[t][k] = tk.BooleanVar(value=k in was[t])
                ttk.Checkbutton(g, variable=ticks[t][k], command=lambda: count()).grid(row=j + 2, column=i + 1)
        vopt = dict(self._video_opt(), ratio=None)
        ttk.Label(f, text=f"Videos: {vopt['seconds']:g} seconds, {str(vopt['size']).upper()}, {vopt['fps']} fps (change this in 🎞 Videos…). Pictures come in the formats you have on.\n"
                          "Stock sites can turn down the same picture in several shapes: send them one, and use the others for posts, prints and your own shop.",
                  style="Hint.TLabel", wraplength=640).pack(anchor="w", pady=(10, 0))
        st = {"job": 0, "ready": []}

        def items():
            return [cur] if which.get() == "cur" else kept

        def chosen():
            return [k for k, v in ticks["v"].items() if v.get()], [k for k, v in ticks["p"].items() if v.get()]

        def count(*_a):
            v, p = chosen()
            n, a, b = len(items()), len(v) * len(items()), len(p) * len(items())
            what = " + ".join(q for q in (f"{a} video{'s' * (a != 1)}" if a else "", f"{b} picture{'s' * (b != 1)}" if b else "") if q)
            go.configure(text=f"Make {what}" if n and what else "Make", state="normal" if what else "disabled")

        def preview(*_a):
            st["job"] += 1
            job, cs = st["job"], self._match_cands(items()[:1], [k for k, _n, _q in self.MATCH])

            def work():
                for i, c in enumerate(cs):
                    if job != st["job"]:
                        return
                    z = 1000 / max(c["W"], c["H"])
                    try:
                        doc, _i, _m = batch.build(batch.CATEGORIES[c["category"]][1], dict(c, W=round(c["W"] * z), H=round(c["H"] * z)), params.RenderParams.from_dict(dict(c["params"])))
                        im = render(doc, 400).convert("RGB")
                        im.thumbnail((210, 190))
                        st["ready"].append((job, i, im))
                    except Exception as e:
                        self.q.put((f"Matching set preview: {e}", {}))
            threading.Thread(target=work, daemon=True).start()
            count()

        def poll():
            if not win.winfo_exists():
                st["job"] += 1
                return
            while st["ready"]:
                job, i, im = st["ready"].pop(0)
                if job == st["job"]:
                    st[i] = ImageTk.PhotoImage(im)
                    seen[i].configure(image=st[i], width=im.width)
            win.after(120, poll)

        def make():
            v, p = chosen()
            ui.update(set_videos=v, set_pictures=p)
            s = self.settings()
            todo = [dict(c) for c in items()]
            cs = self._match_cands(todo, p)
            vids = []
            for c in todo:
                W, H = batch.size_for(c["s"]["category"], 16 / 9)
                vids.append(dict(c, s=dict(c["s"], W=W, H=H, rand_size=None)))
            opt = dict(vopt, shapes=v)
            vids = self._with_moves(vids, opt)
            os.makedirs(s["out"], exist_ok=True)
            self.s_pb["maximum"], self.s_pb["value"] = max(1, len(cs)), 0
            self._s_saving = -1

            def job():
                home = None
                if cs:
                    home, _rec = batch.export(cs, s["fmt"], s["out"], s["embed"], self._progress, self.stop_flag.is_set, False, s["sites"], False, False, s["formats"])
                if v and not self.stop_flag.is_set():
                    self._video_job(opt, vids, s["out"], os.path.join(home, "videos") if home else None)[0]()
                if home and not self.stop_flag.is_set():
                    self._progress(f"✔ Matching set saved in {home}", folder=home, done=1, total=1)
            if self._run_bg(job, "Making the set…"):
                self.s_status.configure(text="Making the matching set… you can keep browsing meanwhile.")
                win.destroy()
            else:
                self._s_saving = False
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(12, 0))
        go = ttk.Button(br, text="Make", style="Accent.TButton", command=make)
        go.pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right", padx=6)
        which.trace_add("write", preview)
        preview()
        poll()

    def _band_pack(self):
        """Type a name: plain logos, pictures and videos of it go into one folder, as many of each as wanted."""
        from vsg import bandpack as bp
        win = tk.Toplevel(self)
        win.title("Band pack")
        win.transient(self)
        win.resizable(False, False)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🎸 Band pack", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="Type a name and get a folder full of it: plain logos on a transparent background, finished pictures and videos. Every one is different, and every pack is new.",
                  style="Hint.TLabel", wraplength=560, justify="left").pack(anchor="w", pady=(2, 10))
        ttk.Label(f, text="Band name or word", style="Hint.TLabel").pack(anchor="w")
        name = tk.StringVar(value=self.s_word.get())
        en = ttk.Entry(f, textvariable=name, width=44)
        en.pack(anchor="w", pady=(0, 10))
        en.focus_set()
        kept = self.ui.get("band_pack")
        kept = kept if isinstance(kept, dict) else {}

        def var(key, first):
            return tk.StringVar(value=str(kept.get(key, first)))
        n = {k: var(k, v) for k, v in zip(("logos", "pictures", "videos"), bp.SIZES["Medium"])}
        pr = ttk.Frame(f)
        pr.pack(anchor="w", pady=(0, 8))
        ttk.Label(pr, text="Pack size:").pack(side="left")
        for nm, q in bp.SIZES.items():
            ttk.Button(pr, text=nm, width=9, command=lambda q=q: [n[k].set(str(v)) for k, v in zip(n, q)]).pack(side="left", padx=(6, 0))
        ttk.Label(pr, text="or your own numbers below", style="Hint.TLabel").pack(side="left", padx=(8, 0))
        g = ttk.Frame(f)
        g.pack(anchor="w")
        o = {"inks": var("inks", "Black and white"), "shape": var("shape", "Mixed"), "side": var("side", "3000"), "vshape": var("vshape", "Mixed"), "secs": var("secs", "10"), "vsize": var("vsize", "HD")}
        svg, graf = tk.BooleanVar(value=bool(kept.get("svg", False))), tk.BooleanVar(value=bool(kept.get("graf", True)))

        def combo(row, col, label, v, vals, width):
            ttk.Label(g, text=label, style="Hint.TLabel").grid(row=row, column=col, sticky="e", padx=(12, 4))
            ttk.Combobox(g, textvariable=v, values=list(vals), state="readonly", width=width).grid(row=row, column=col + 1, sticky="w")
        for i, (k, label) in enumerate((("logos", "Plain logos (PNG)"), ("pictures", "Pictures (PNG)"), ("videos", "Videos (MP4)"))):
            ttk.Spinbox(g, textvariable=n[k], from_=0, to=500, width=5).grid(row=i, column=0, sticky="w", pady=3)
            ttk.Label(g, text=label).grid(row=i, column=1, sticky="w", padx=(6, 0))
        combo(0, 2, "Color", o["inks"], bp.INKS, 22)
        ttk.Checkbutton(g, text="SVG too", variable=svg).grid(row=0, column=4, columnspan=2, sticky="w", padx=(12, 0))
        combo(1, 2, "Shape", o["shape"], bp.SHAPES, 22)
        combo(1, 4, "Size", o["side"], ("2000", "3000", "4000", "6000"), 7)
        combo(2, 2, "Shape", o["vshape"], bp.SHAPES, 22)
        combo(2, 4, "Seconds", o["secs"], ("5", "10", "15", "20"), 7)
        combo(3, 4, "Quality", o["vsize"], ("HD", "4K"), 7)
        ttk.Checkbutton(f, text="Graffiti pictures too", variable=graf).pack(anchor="w", pady=(8, 0))
        note = ttk.Label(f, text="", style="Hint.TLabel", wraplength=560, justify="left")
        note.pack(anchor="w", pady=(10, 0))

        def num(k):
            q = n[k].get().strip()
            return max(0, min(500, int(q))) if q.isdigit() else 0

        def count(*_a):
            L, P, V = (num(k) for k in n)
            inks = bp.INKS.get(o["inks"].get(), ("black",))
            total = bp.count(L, P, V, inks, svg.get())
            some = lambda q, w: f"{q} {w}" + "s" * (q != 1)
            bits = [some(L, "logo") + (f" x {len(inks) * (2 if svg.get() else 1)} files" if len(inks) * (2 if svg.get() else 1) > 1 else "")] * (L > 0) + [some(P, "picture")] * (P > 0) + [some(V, "video")] * (V > 0)
            word = name.get().strip()
            ok = bool(total and word and bp.can(word))
            note.configure(text=("Type a name first." if not word else "Only plain letters and numbers can be drawn: this name has none." if not bp.can(word) else "Choose at least one file." if not total
                                 else f"{' + '.join(bits)} = {some(total, 'file')}. Videos take by far the longest. You can stop at any time and keep what is done."))
            go.configure(text="Make " + some(total, "file"), state="normal" if ok else "disabled")

        def make():
            word, L, P, V = name.get().strip(), *(num(k) for k in n)
            self.ui["band_pack"] = dict({k: num(k) for k in n}, **{k: v.get() for k, v in o.items()}, svg=svg.get(), graf=graf.get())
            root = self.settings()["out"]
            os.makedirs(root, exist_ok=True)
            opts = dict(logos=L, pictures=P, videos=V, inks=bp.INKS[o["inks"].get()], svg=svg.get(), graffiti=graf.get(), shape=o["shape"].get(), video_shape=o["vshape"].get(), side=int(o["side"].get()),
                        seconds=int(o["secs"].get()), size=o["vsize"].get().lower())
            self.s_pb["maximum"], self.s_pb["value"] = 1, 0

            def work():
                folder, made, lost = bp.make(word, root, progress=self._progress, stop=self.stop_flag.is_set, **opts)
                msg = f"🎸 {'Stopped: ' if self.stop_flag.is_set() else ''}{made} files for {word} are in {os.path.basename(folder)}" + (f" ({lost} could not be made)" if lost else "")
                self._band_said = msg
                self._progress(msg, **({"folder": folder} if made else {}))
            if self._run_bg(work, f"Making the {word} pack…"):
                self.s_status.configure(text=f"Making the {word} pack… you can keep browsing meanwhile.")
                win.destroy()
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(12, 0))
        go = ttk.Button(br, text="Make", style="Accent.TButton", command=make)
        go.pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right", padx=6)
        for v in (name, svg, *n.values(), *o.values()):
            v.trace_add("write", count)
        count()
        self._band_win = win, name, n, o, make

    def _every_flag(self):
        """Pick one flag style and make it of every flag (or some groups of them), straight to files."""
        from vsg import flags
        win = tk.Toplevel(self)
        win.title("Every flag in one style")
        win.transient(self)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🏳 Every flag in one style", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="A matching collection: the same look for every flag you tick, saved for the sites and formats you have on.",
                  style="Hint.TLabel", wraplength=640).pack(anchor="w", pady=(2, 10))
        names = {flags.STYLES[k]: k for k in flags.ONE_FLAG}
        now = getattr(self, "_s_style_keys", {}).get(self.s_style.get())
        style = tk.StringVar(value=flags.STYLES[now] if now in flags.ONE_FLAG else next(iter(names)))
        skies = {"Clear blue": "day", "Sunset": "sunset", "Golden hour": "golden", "Twilight": "twilight", "Night": "night", "Storm": "storm", "Overcast": "overcast", "Any": ""}
        shots = {"Whole flag": "whole", "Close by, at the pole": "near", "Free end": "end", "Any": ""}
        sky, shot = tk.StringVar(value="Clear blue"), tk.StringVar(value="Whole flag")
        looks = {"Smooth silk": "silk", "Cartoon": "comic", "Halftone dots": "halftone", "Engraved lines": "engraved", "8-bit pixels": "pixel", "Dithered": "dither", "Any": ""}
        look = tk.StringVar(value="Smooth silk")
        sizes = {self._size_label(nm): (W, H) for nm, W, H in batch.SIZES[batch.CATEGORIES["Flags of the world"][0]]}
        wide = next((k for k, (w, h) in sizes.items() if w > h), next(iter(sizes)))
        size, same, twins = tk.StringVar(value=wide), tk.BooleanVar(value=True), tk.BooleanVar(value=False)
        g = ttk.Frame(f)
        g.pack(fill="x")

        def pick(r, c, label, var, vals, width):
            b = ttk.Frame(g)
            b.grid(row=r, column=c, sticky="w", padx=(0, 12), pady=(0, 8))
            ttk.Label(b, text=label, style="Hint.TLabel").pack(anchor="w")
            cb = ttk.Combobox(b, textvariable=var, values=list(vals), state="readonly", width=width)
            cb.pack(anchor="w")
            return cb
        pick(0, 0, "Style", style, names, 46)
        pick(0, 1, "Shape", size, sizes, 24)
        only = [pick(1, 0, "Sky", sky, skies, 24), pick(1, 1, "Seen", shot, shots, 24), pick(2, 0, "Drawn as (posters)", look, looks, 24)]
        ttk.Checkbutton(f, text="Same angle, folds and sky for every flag (off = each one different)", variable=same).pack(anchor="w")
        ttk.Checkbutton(f, text="Also flags that look exactly like another one (stock sites turn these down)", variable=twins, command=lambda: count()).pack(anchor="w")
        ttk.Label(f, text="Which flags", style="Hint.TLabel").pack(anchor="w", pady=(10, 2))
        gf = ttk.Frame(f)
        gf.pack(fill="x")
        ticks = {}
        groups = [("", "Countries and territories")] + [(k, G["plural"]) for k, G in flags.GROUPS.items() if flags.state_codes(k)]
        for i, (k, label) in enumerate(groups):
            ticks[k] = tk.BooleanVar(value=k == "")
            n = len(flags.codes() if k == "" else flags.state_codes(k))
            ttk.Checkbutton(gf, text=f"{label} ({n})", variable=ticks[k], command=lambda: count()).grid(row=i // 3, column=i % 3, sticky="w", padx=(0, 14))
        pv = tk.Label(f, bg=self.canvas_bg, height=1)
        pv.pack(fill="x", pady=(12, 4))
        note = ttk.Label(f, text="", style="Hint.TLabel", wraplength=640)
        note.pack(anchor="w")
        st = {"seed": random.randrange(10 ** 6, 10 ** 7), "job": 0}

        def chosen():
            return flags.every([k for k, v in ticks.items() if v.get()], twins.get())

        def cands(codes):
            W, H = sizes[size.get()]
            rp = dict(self._b_base_params().to_dict(), flag_sky=skies[sky.get()], flag_shot=shots[shot.get()], flag_look=looks[look.get()] if names[style.get()] in ("flag_type", "flag_brutal") else "")
            return batch.every_flag(names[style.get()], codes, W, H, st["seed"], same.get(), rp)

        def count(*_a):
            n = len(chosen())
            note.configure(text=f"{n} flags, about {max(1, round(n * st.get('sec', 3.5) / 60))} min. You can stop at any time and keep what is done." if n else "Tick at least one group.")
            go.configure(text=f"Make {n} flags", state="normal" if n else "disabled")

        def preview(*_a):
            for cb, fits in zip(only, (("flag_sky", "flag_half"), ("flag_sky",), ("flag_type", "flag_brutal"))):
                cb.configure(state="readonly" if names[style.get()] in fits else "disabled")
            st["job"] += 1
            job, cs = st["job"], cands(["US", "JP", "BR"])

            def work():
                t0, ims = time.time(), []
                mod = batch.CATEGORIES["Flags of the world"][1]
                for c in cs:
                    if job != st["job"]:
                        return
                    k = 900 / max(c["W"], c["H"])
                    doc, _i, _m = batch.build(mod, dict(c, W=round(c["W"] * k), H=round(c["H"] * k)), params.RenderParams.from_dict(c["params"]))
                    im = render(doc, 420).convert("RGB")
                    im.thumbnail((212, 212))
                    ims.append(im)
                sheet = Image.new("RGB", (sum(i.width for i in ims) + 6 * (len(ims) - 1), max(i.height for i in ims)), "#808080")
                x = 0
                for im in ims:
                    sheet.paste(im, (x, 0))
                    x += im.width + 6
                sec = 1.5 + 2.2 * (time.time() - t0) / len(cs)
                st["ready"] = (job, sheet, sec)

            def safe():
                try:
                    work()
                except Exception as e:
                    self.q.put((f"Flag preview: {e}", {}))
            threading.Thread(target=safe, daemon=True).start()

        def poll():
            if win.winfo_exists():
                if st.get("ready"):
                    show(*st.pop("ready"))
                win.after(120, poll)

        def show(job, sheet, sec):
            if job != st["job"]:
                return
            st["ph"], st["sec"] = ImageTk.PhotoImage(sheet), sec
            pv.configure(image=st["ph"], height=sheet.height)
            count()

        def again():
            st["seed"] = random.randrange(10 ** 6, 10 ** 7)
            preview()

        def make():
            s = self.settings()
            cs = cands(chosen())
            os.makedirs(s["out"], exist_ok=True)
            self.s_pb["maximum"], self.s_pb["value"] = len(cs), 0
            self._s_saving = -1
            if self._run_bg(lambda: batch.export(cs, s["fmt"], s["out"], s["embed"], self._progress, self.stop_flag.is_set, False, s["sites"], False, False, s["formats"]),
                            "Making flags…"):
                self.s_status.configure(text=f"Making {len(cs)} flags… you can keep browsing meanwhile.")
                st["job"] += 1
                win.destroy()
            else:
                self._s_saving = False
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(10, 0))
        go = ttk.Button(br, text="Make", style="Accent.TButton", command=make)
        go.pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right", padx=6)
        ttk.Button(br, text="🎲 Another angle", command=again).pack(side="left")
        for var in (style, size, sky, shot, look):
            var.trace_add("write", preview)
        count()
        preview()
        poll()

    def _then_videos(self, res, out, vopt, base):
        """After a batch of vectors (in the background): in a Both run, make the videos of the very same designs.
        Reads no window settings: vopt and base were taken on the UI thread."""
        if out == "both" and res and not self.stop_flag.is_set():
            self._video_job(vopt, self._with_moves(self._items_from_records(res[1]), vopt), base)[0]()
        return res

    def _new_video_items(self, k, mixed=False):
        """k new designs for a videos-only batch: from the chosen category (or random ones), each with a slow
        camera move if it doesn't move on its own."""
        items = []
        for _ in range(k):
            sv = self._simple_settings(cat=ANYTHING if self.s_cat.get() == ANYTHING else None) if mixed else self._simple_settings()
            style, seed = random.choice(sv["styles"]), random.randrange(10 ** 6, 10 ** 7)
            if sv.get("must") and not isinstance(sv["must"], dict):
                from vsg import find
                sv["params"] = find.dress(sv["category"], style, sv["must"], sv["params"], seed)
            items.append({"s": sv, "style": style, "seed": seed})
        return self._with_moves(items, self._video_opt())

    def _s_n(self):
        try:
            return max(1, min(2000, int(str(self.s_auto_n.get()).strip() or 20)))
        except ValueError:
            return 20

    def _simple_review(self):
        """Make candidates with the Create settings and open them in Review to keep or reject."""
        if self.s_cat.get() == VIDEO:
            messagebox.showinfo("Vector Studio", "Video scenes go straight to video: use 🎞 Make videos, or keep the ones you like "
                                                 "while browsing and use 🎞 Videos….")
            return
        n = self._s_n()
        s = self._simple_settings()
        os.makedirs(s["out"], exist_ok=True)
        rp = params.RenderParams.from_dict(s["params"])
        mix = self.s_mixit.get()
        self.cands = []
        self._draw_grid()
        self.nb.select(self.tab_review)
        self.pb["maximum"], self.pb["value"] = n, 0
        if self.s_cat.get() in (ANYTHING, FAVORITES):
            rp.place = ""
            words = self._found_words()
            job = lambda: batch.plan_mixed(n, s["mood"], s["season"], None, s["dedupe"], s["out"], self._progress, self.stop_flag.is_set,
                                           rp=rp, mix=mix, cats=self._auto_mix(), rand_size=s["rand_size"], words=words)
        else:
            job = lambda: batch.plan(s["category"], s["styles"], n, s["W"], s["H"], s["mood"], s["season"], None, True, s["dedupe"],
                                     s["out"], self._progress, self.stop_flag.is_set, rp=rp, mix=mix, rand_size=s["rand_size"])
        self._run_bg(job, "Making candidates...")

    def _simple_auto_mixed(self):
        """'Anything': a batch drawn from random categories."""
        s = self._simple_settings()
        n = self._s_n()
        if not s["sites"]:
            messagebox.showinfo("Vector Studio", "Tick at least one site you sell on.")
            return
        os.makedirs(s["out"], exist_ok=True)
        out = self.s_output.get()
        if out == "video":
            return self._simple_videos_run(self._video_opt(), self._new_video_items(n, mixed=True))
        self.s_pb["maximum"], self.s_pb["value"] = n, 0
        self._s_saving = -1
        rp = params.RenderParams.from_dict(s["params"])
        rp.place = ""
        if self.s_found and self.s_found.get("countries"):
            rp.countries = self.s_found["countries"]
        mix = self.s_mixit.get()
        vopt, cm, words = self._video_opt(), self._auto_mix(), self._found_words()
        if self._run_bg(lambda: self._then_videos(batch.run_mixed(n, s["mood"], s["fmt"], s["out"], True, None, self._progress,
                                                                  self.stop_flag.is_set, s["dedupe"], s["season"], s["sites"], rp,
                                                                  s["split_icons"], False, s["formats"], mix,
                                                                  cats=cm, rand_size=s["rand_size"], words=words), out, vopt, s["out"]),
                        "Making designs…"):
            what = f"for “{self.s_found['query']}”" if self.s_found else "from your favorites" if self.s_cat.get() == FAVORITES and self.s_favs else "from random categories"
            self.s_status.configure(text=f"Making {n} designs {what}… you can keep browsing meanwhile.")

    def _simple_done(self):
        """Called when a save/auto run finishes."""
        if not self._s_saving:
            return
        n = self._s_saving
        self._s_saving = False
        err, self._s_err = getattr(self, "_s_err", None), None
        if err:
            self.s_status.configure(text="Something went wrong - press Show log at the bottom.")
            messagebox.showerror("Vector Studio", "Something went wrong while saving:\n\n" + err.splitlines()[0][7:300])
            return
        if self.stop_flag.is_set():
            self.s_status.configure(text="Stopped.")
            return
        folder = self.last_folder or self.out.get()
        if n > 0:
            gone = {id(c) for c in getattr(self, "_s_saved", [])}
            self._undo_kept("cleared the saved designs from Kept")
            self.s_kept = [c for c in self.s_kept if id(c) not in gone]
            self._kept_changed()
        self.s_status.configure(text="✔ Done!")
        ans = messagebox.askyesnocancel("Vector Studio", ("Saved!" if n > 0 else "Batch made!") +
                                        f"\n\nYour files are in:\n{folder}\n\nEach site has its own folder with the spreadsheet it needs."
                                        "\n\nUpload them to the sites now?\n\nYes = go to Upload with this batch ticked\n"
                                        "No = just open the folder")
        if ans:
            self._simple_upload(folder)
        elif ans is False:
            self._open_folder()

    def _simple_upload(self, folder=None):
        """Go to the Upload page, with a just-saved batch ticked."""
        self.nb.select(self.tab_upload)
        panel = getattr(self, "up_panel", None)
        if panel and folder:
            panel.tick_only(folder)

    def _simple_help(self):
        messagebox.showinfo("How it works", (
            "▦ Scroll shows an endless wall of new designs. Point at one for 👍 Keep, 🎨 Colors and 🔄 Redo (another design in "
            "that style), right-click for more, or click it to open it with every option. Designs you don't keep are never "
            "saved: old ones are cleared as you scroll on, and the rest when you close the app. Kept ones stay until you save "
            "or remove them. ▭ One by one shows single designs, as described here:\n\n"
            "1. Pick what you want to make on the left. The bar above the picture narrows it down: one style, "
            "a color mood, the shape, a holiday, and for maps, calendars, patterns and icons a few extra choices.\n\n"
            "2. A design appears. Like it? Press 👍 Keep (or Enter). Don't? Press ⏭ Another (or Space). "
            "🎨 gives the same design in new colors (or C), 🖌 gives other designs with these colors (or X), ◀ goes back (or Backspace). "
            "✎ Edit title & keywords changes the words it will be uploaded with.\n\n"
            "Changing Colors, Shape, Holiday, Background, Detail or Size redraws the SAME design; only Style picks a new one. "
            "After 👍 Keep: Smart shows a new design, but if you had recolored the one you kept, it stays on it with new "
            "colors so you can keep more color versions. "
            "Logos: click one in a set to open it, then ✨ More like this, 🎭 12 looks, 🎨 Color board or 📐 On a grid. 🎲 Mix it up varies size, detail and layout on every new design. "
            "🎲 Random holiday gives each design a different holiday.\n\n"
            "3. Tick the sites you sell on and press 💾 Save. Titles, keywords, sizes and the spreadsheets for each "
            "site are done for you, following each site's rules.\n\n"
            "Or make a batch at once: ⚡ Straight to files saves it all, ✅ Review first lets you pick in Review.\n\n"
            "Want every setting? Use the pages on the far left: 🧪 Batch for big batches (and 🎲 Totally random), "
            "🎛 Customize, 🌐 Sites & output, ⬆ Upload and more."))
