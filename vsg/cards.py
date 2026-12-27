"""Cards & invitations: greeting card sets (4 cards in one image) for the big seasons, luxury navy/emerald and gold
invitations with Art Deco frames, sets of gold Art Deco frames and dividers, glossy hearts on soft gradients,
flowing luminous line posters, and a geometric Year of the Goat for Lunar New Year 2027.

Gradients are built from fine bands of flat color, since every export format here uses flat fills.
Each design is drawn into one layer in painting order."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, contrast, luminance
from .params import var, get
from . import lettering as L
from . import seasons as SE
from .calendars import cal_year
from .palettes import color_names


def _cols_txt(cols, limit=2):
    """'Red and Gold' style color words for titles, so look-alike designs get different titles."""
    names = list(dict.fromkeys(n.title() for n in color_names([c for c in cols if c], limit + 1) if n))[:limit]
    return " and ".join(names)


def _word(mot):
    fn = getattr(SE, "mo_" + mot, None)
    return fn(0)[1] if fn else mot.replace("_", " ")

GOLD = ["#D4AF37", "#E6C36A", "#C9A227", "#F0D58C"]


class Pen:
    def __init__(self, doc):
        self.doc = doc

    def __call__(self, path, fill=None, stroke=None, width=0, cap="round", join="round"):
        self.doc.add("Design", Shape(path, fill=fill, stroke=stroke, width=width, cap=cap, join=join))

    def add(self, sh):
        self.doc.add("Design", sh)

    def text(self, s, cx, cy, h, col, maxw=None, stroke=1.5, font=None, role=None):
        from .brand import Pen as _BP          # shared: fonts, and a record of the text for editable copies
        return _BP.text(self, s, cx, cy, h, col, maxw, stroke, font, role)

    def motif(self, name, x, y, size, col, acc, bg, rot=0.0, ink="#2B2D42"):
        fn = getattr(SE, "mo_" + name, None)
        if not fn:
            return ""
        parts, word = fn(rot)
        ctx = {"leaf": "#3E8E5A" if name != "tree" else col, "ink": ink, "light": "#FFFFFF", "dark": "#1E1E1E", "bg": bg}
        for sh in SE.paint(parts, size, x, y, col, acc, ctx):
            self.add(sh)
        return word.replace("sparkle_s", "sparkles").replace("_", " ")


def _bands(pen, x, y, w, h, c0, c1, n=48, vertical=True):
    """A smooth-looking gradient from c0 to c1 made of flat bands."""
    for i in range(n):
        t = i / (n - 1)
        if vertical:
            pen(rect(x, y + h * i / n, w, h - h * i / n), fill=mix(c0, c1, t))
        else:
            pen(rect(x + w * i / n, y, w / n + 1, h), fill=mix(c0, c1, t))


def _sparkle(pen, x, y, r, col):
    pts = []
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.22
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    pen(polygon(pts), fill=col)


# ====================================================================== greeting card sets
THEMES = {
    "christmas": dict(name="Christmas", bgs=["#14213D", "#1B4332", "#7B1E2B", "#F5F0E6", "#0F3D3E"], acc=GOLD + ["#E63946"],
                      motifs=["tree", "ornament", "gift", "snowflake", "star", "candy"],
                      words=["MERRY CHRISTMAS", "HAPPY HOLIDAYS", "SEASONS GREETINGS", "JOY", "NOEL", "PEACE"],
                      tags=["christmas", "xmas", "holiday", "winter", "festive", "seasons greetings"]),
    "new_year": dict(name="New Year", bgs=["#0B132B", "#111111", "#1C1B3A", "#2B2D42"], acc=GOLD + ["#C0C0C0"],
                     motifs=["firework", "star", "sparkle_s", "confetti"],
                     words=["HAPPY NEW YEAR", "{y}", "CHEERS", "NEW YEAR {y}", "HELLO {y}"],
                     tags=["new year", "new years eve", "celebration", "party", "countdown", "midnight"]),
    "valentine": dict(name="Valentine's Day", bgs=["#FFD6E0", "#FFB3C6", "#F7CAD0", "#E8D5F2", "#FFE5EC", "#C9184A"],
                      acc=["#E5383B", "#FF4D6D", "#C9184A", "#FF8FA3"], motifs=["heart", "envelope", "heart", "rainbow"],
                      words=["LOVE", "BE MINE", "XOXO", "MWAH", "HAPPY VALENTINES DAY", "YOU AND ME"],
                      tags=["valentines day", "love", "romance", "hearts", "romantic", "february 14"]),
    "lunar_new_year": dict(name="Lunar New Year", bgs=["#B71C1C", "#8B0000", "#C62828", "#FFF3E0"], acc=GOLD + ["#FFB300"],
                           motifs=["lantern", "coin", "blossom", "firecracker", "sheep"],
                           words=["HAPPY NEW YEAR", "{y}", "YEAR OF THE GOAT", "GOOD FORTUNE", "PROSPERITY"],
                           tags=["lunar new year", "chinese new year", "spring festival", "year of the goat", "red and gold", "{y}"]),
    "spring": dict(name="Spring", bgs=["#E8F5E9", "#FFF8E1", "#FCE4EC", "#E3F2FD", "#F1F8E9"], acc=["#66BB6A", "#FFB74D", "#F06292", "#9575CD"],
                   motifs=["tulip", "flower", "daisy", "leaf", "sun", "blossom"],
                   words=["HELLO SPRING", "SPRING", "BLOOM", "HAPPY SPRING", "SPRING TIME"],
                   tags=["spring", "flowers", "floral", "springtime", "bloom", "pastel"]),
    "easter": dict(name="Easter", bgs=["#FFF9C4", "#E1F5FE", "#FCE4EC", "#E8F5E9", "#F3E5F5"], acc=["#BA68C8", "#4FC3F7", "#F06292", "#81C784"],
                   motifs=["egg", "bunny", "tulip", "flower"],
                   words=["HAPPY EASTER", "EASTER", "HOPPY EASTER", "SPRING"],
                   tags=["easter", "easter eggs", "easter bunny", "spring holiday", "pastel", "egg hunt"]),
    "st_patricks": dict(name="St Patrick's Day", bgs=["#1B5E20", "#2E7D32", "#E8F5E9", "#0B3D2E", "#FFF8E1"], acc=GOLD + ["#66BB6A"],
                        motifs=["shamrock", "horseshoe", "rainbow", "coin"],
                        words=["HAPPY ST PATRICKS DAY", "LUCKY", "GOOD LUCK", "SHAMROCK", "FEELING LUCKY"],
                        tags=["st patricks day", "saint patrick", "shamrock", "lucky", "irish", "march 17", "clover"]),
    "mothers_day": dict(name="Mother's Day", bgs=["#FCE4EC", "#FFF3E0", "#F3E5F5", "#FFEBEE", "#E8F5E9"], acc=["#EC407A", "#AB47BC", "#FF7043", "#D4AF37"],
                        motifs=["flower", "tulip", "heart", "daisy", "blossom"],
                        words=["HAPPY MOTHERS DAY", "LOVE YOU MOM", "BEST MOM EVER", "MOM", "THANK YOU MOM"],
                        tags=["mothers day", "mom", "mother", "flowers", "may", "love", "family"]),
    "graduation": dict(name="Graduation", bgs=["#14213D", "#111111", "#1B263B", "#F5F0E6", "#0B3D2E"], acc=GOLD + ["#FFFFFF"],
                       motifs=["gradcap", "diploma", "star", "confetti"],
                       words=["CONGRATS GRAD", "CLASS OF {y}", "CONGRATULATIONS", "YOU DID IT", "GRADUATE"],
                       tags=["graduation", "graduate", "class of {y}", "congratulations", "grad party", "commencement", "diploma"]),
}


def _join(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _theme_words(th, y):
    return [w.replace("{y}", str(y)) for w in th["words"]]


def card_set(rng, W, H, pal, theme=None):
    season = getattr(pal, "season", None)
    key = theme or (season if season in THEMES else rng.choice(list(THEMES)))
    th = THEMES[key]
    y = cal_year()
    backdrop = rng.choice(["#EDEBE6", "#F4F1EC", "#E6E8EB", "#DAD7CD"])
    doc = Doc(W, H, backdrop)
    pen = Pen(doc)
    n = 4
    cols = 4 if W >= H * 1.6 else 2           # 2 x 2 unless the page is really wide (cards stay big)
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.06
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    ch = min(gh * 0.9, gw * 0.9 * 1.4)
    cw = ch / 1.4
    bgs = rng.sample(th["bgs"], min(len(th["bgs"]), n)) + th["bgs"]
    main_pen = pen
    flatlay = 1.1 < W / H < 1.6                    # near 4:3: a fanned flat lay fills the page better than a grid
    fl_w = min(W * 0.25, H * 0.72 / 1.4)
    words = _theme_words(th, y)
    rng.shuffle(words)
    layouts = rng.sample(["center", "wreath", "top", "corners", "pattern"], n)
    used = []
    for i in range(n):
        c, r = i % cols, i // cols
        if flatlay:                               # a fanned flat lay of four big cards across the page
            cw, ch = fl_w, fl_w * 1.4
            ccx = W * (0.5 + (i - 1.5) * 0.215)
            ccy = H * (0.47 if i % 2 == 0 else 0.53)
            x0, y0 = ccx - cw / 2, ccy - ch / 2
            pen = Pen(Doc(W, H, None))
        else:
            gap = cw * 0.12                       # the cards as one centred group with even gaps
            x0 = (W - (cols * cw + (cols - 1) * gap)) / 2 + c * (cw + gap)
            y0 = (H - (rows * ch + (rows - 1) * gap)) / 2 + r * (ch + gap)
        bg = bgs[i]
        light = luminance(bg) > 0.45
        acc = rng.choice(th["acc"])
        if light and contrast(acc, bg) < 2.2:
            acc = shade(acc, -0.35)
        ink = "#2B2D42" if light else "#FFFFFF"
        pen(rounded_rect(x0 + cw * 0.025, y0 + cw * 0.035, cw, ch, cw * 0.03), fill=mix(backdrop, "#000000", 0.18))
        pen(rounded_rect(x0, y0, cw, ch, cw * 0.03), fill=bg)
        pen(rounded_rect(x0 + cw * 0.06, y0 + cw * 0.06, cw * 0.88, ch - cw * 0.12, cw * 0.02), stroke=mix(acc, bg, 0.3), width=cw * 0.008)
        mot = rng.choice(th["motifs"])
        lay = layouts[i]
        mcol = acc
        macc = rng.choice([a for a in th["acc"] if a != acc] or [acc])
        cx, cyy = x0 + cw / 2, y0 + ch * 0.42
        if lay == "center":
            used.append(pen.motif(mot, cx, cyy, cw * 0.5, mcol, macc, bg, ink=ink))
        elif lay == "wreath":
            for k in range(14):
                a = 2 * math.pi * k / 14
                pen.motif(rng.choice(th["motifs"]), cx + cw * 0.3 * math.cos(a), cyy + cw * 0.3 * math.sin(a), cw * 0.15,
                          mcol if k % 2 else macc, mcol, bg, a, ink=ink)
            used.append(pen.motif(mot, cx, cyy, cw * 0.3, mcol, macc, bg, ink=ink))
        elif lay == "top":
            for k in range(5):
                pen(polygon([(x0 + cw * (0.14 + k * 0.18), y0 + cw * 0.06), (x0 + cw * (0.14 + k * 0.18), y0 + ch * (0.12 + 0.05 * (k % 2)))], closed=False),
                    stroke=mix(acc, bg, 0.4), width=cw * 0.006)
                pen.motif(rng.choice(th["motifs"]), x0 + cw * (0.14 + k * 0.18), y0 + ch * (0.16 + 0.05 * (k % 2)), cw * 0.16, mcol if k % 2 else macc,
                          mcol, bg, ink=ink)
            used.append(pen.motif(mot, cx, y0 + ch * 0.5, cw * 0.38, mcol, macc, bg, ink=ink))
        elif lay == "corners":
            for (sx, sy) in ((0.18, 0.13), (0.82, 0.13), (0.18, 0.64), (0.82, 0.64)):
                pen.motif(rng.choice(th["motifs"]), x0 + cw * sx, y0 + ch * sy, cw * 0.17, macc, mcol, bg, rng.uniform(-0.4, 0.4), ink=ink)
            used.append(pen.motif(mot, cx, cyy, cw * 0.4, mcol, macc, bg, ink=ink))
        else:                                     # pattern: a tossed field of small motifs behind a plaque
            spots = []
            for k in range(300):          # a tossed field of motifs that don't overlap
                if len(spots) >= 12:
                    break
                px, py = x0 + cw * rng.uniform(0.16, 0.84), y0 + ch * rng.uniform(0.12, 0.62)
                if any(math.hypot(px - a, py - b) < cw * 0.17 for a, b in spots):
                    continue
                spots.append((px, py))
                pen.motif(rng.choice(th["motifs"]), px, py, cw * 0.13, mix(rng.choice(th["acc"]), bg, 0.25), mcol, bg, rng.uniform(-0.6, 0.6), ink=ink)
            used.append(_word(mot))
        # greeting on a plaque or plain
        word = words[i % len(words)]
        ty = y0 + ch * 0.8
        if rng.random() < 0.5:
            pen(rounded_rect(x0 + cw * 0.12, ty - ch * 0.07, cw * 0.76, ch * 0.14, ch * 0.07), fill=mix(bg, ink, 0.08 if light else 0.12))
        pen.text(word, cx, ty, ch * 0.055 if len(word) > 8 else ch * 0.075, acc if contrast(acc, bg) > 2 else ink, cw * 0.66, 1.6,
                 role="heading")
        for k in range(rng.randint(2, 5)):
            _sparkle(pen, x0 + cw * rng.uniform(0.12, 0.88), y0 + ch * rng.uniform(0.66, 0.92), cw * 0.015, mix(acc, bg, 0.2))
        if flatlay:                               # turn the finished card a little and lay it on the page
            ang = [-0.07, 0.05, -0.04, 0.07][i]
            for _ln, shapes in pen.doc.layers:
                for sh in shapes:
                    sh.path = sh.path.rotate(ang, x0 + cw / 2, y0 + ch / 2)
                    doc.add("Cards", sh)
            pen = main_pen
    words_used = []                     # distinct motif words, one per kind ("coins" and "lucky coins" count once)
    for w in used:
        if w and not any(w.rstrip("s").split()[-1] == x.rstrip("s").split()[-1] for x in words_used):
            words_used.append(w)
    words_used = words_used[:4] or ["festive motifs"]
    name = th["name"]
    ct = _cols_txt(bgs[:n] + [th["acc"][0]])
    full = (f"{name} Greeting Card Set, 4 Festive {ct + ' ' if ct else ''}Card Designs with {_join([x.title() for x in words_used[:3]])}, "
            f"Printable Vector Templates for Invitations, Posters and Social Media")
    shorts = [f"{name} Greeting Card Set with {words_used[0].title() if words_used else 'Festive Motifs'}", f"{name} Greeting Card Set",
              f"{name} Cards"]
    desc = f"Set of four {name.lower()} greeting card designs with festive motifs and greetings. Vector templates for print and digital cards."
    info = {"kind": "ornament", "style": "card_set", "subject": f"{name} Greeting Card Set", "motifs": words_used,
            "tags": [t.replace("{y}", str(y)) for t in th["tags"]] + ["greeting card", "card set", "postcard", "invitation"],
            "colors": [bgs[0], th["acc"][0]], "bg": backdrop, "size_class": "design_elements", "themed": True,
            "title_parts": (full, shorts, desc), "must": ["greeting card", f"{name.lower().replace(chr(39), '')} card", "card set"],
            "generic_key": "card"}
    return doc, info


# ====================================================================== Art Deco
def _deco_frame(pen, x, y, w, h, col, lw, kind):
    """A gold Art Deco frame of one of a few shapes."""
    if kind == "stepped":
        for k, inset in enumerate((0, lw * 4)):
            s = lw * 8 + inset
            x0, y0, x1, y1 = x + inset, y + inset, x + w - inset, y + h - inset
            pts = [(x0 + s, y0), (x1 - s, y0), (x1 - s, y0 + s * 0.5), (x1 - s * 0.5, y0 + s * 0.5), (x1 - s * 0.5, y0 + s), (x1, y0 + s),
                   (x1, y1 - s), (x1 - s * 0.5, y1 - s), (x1 - s * 0.5, y1 - s * 0.5), (x1 - s, y1 - s * 0.5), (x1 - s, y1),
                   (x0 + s, y1), (x0 + s, y1 - s * 0.5), (x0 + s * 0.5, y1 - s * 0.5), (x0 + s * 0.5, y1 - s), (x0, y1 - s),
                   (x0, y0 + s), (x0 + s * 0.5, y0 + s), (x0 + s * 0.5, y0 + s * 0.5), (x0 + s, y0 + s * 0.5)]
            pen(polygon(pts), stroke=col, width=lw * (1.3 if k == 0 else 0.7), join="miter")
    elif kind == "arch":
        r = w / 2
        for k, inset in enumerate((0, lw * 4)):
            arc = [(x + w / 2 + (r - inset) * math.cos(math.pi - math.pi * i / 40), y + r - (r - inset) * math.sin(math.pi - math.pi * i / 40)) for i in range(41)]
            pts = [(x + inset, y + h - inset)] + arc + [(x + w - inset, y + h - inset)]
            pen(polygon(pts), stroke=col, width=lw * (1.3 if k == 0 else 0.7), join="miter")
        for k in range(9):                        # sunburst in the arch
            a = math.pi + math.pi * (k + 1) / 10
            pen(polygon([(x + w / 2, y + r * 1.15), (x + w / 2 + r * 0.6 * math.cos(a), y + r * 1.15 + r * 0.6 * math.sin(a))], closed=False),
                stroke=col, width=lw * 0.6)
    elif kind == "octagon":
        c = min(w, h) * 0.18
        for k, inset in enumerate((0, lw * 4)):
            x0, y0, x1, y1 = x + inset, y + inset, x + w - inset, y + h - inset
            pen(polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]),
                stroke=col, width=lw * (1.3 if k == 0 else 0.7), join="miter")
        for (cx, cy) in ((x + w / 2, y), (x + w / 2, y + h)):
            pen(polygon([(cx - lw * 4, cy), (cx, cy - lw * 4), (cx + lw * 4, cy), (cx, cy + lw * 4)]), fill=col)
    else:                                         # fan corners
        pen(rect(x, y, w, h), stroke=col, width=lw * 1.2, join="miter")
        pen(rect(x + lw * 3, y + lw * 3, w - lw * 6, h - lw * 6), stroke=col, width=lw * 0.6, join="miter")
        f = min(w, h) * 0.22
        for (cx, cy, a0) in ((x, y, 0), (x + w, y, 90), (x + w, y + h, 180), (x, y + h, 270)):
            for k in range(1, 4):
                arc = [(cx + f * k / 3 * math.cos(math.radians(a0 + t * 90 / 12)), cy + f * k / 3 * math.sin(math.radians(a0 + t * 90 / 12))) for t in range(13)]
                pen(polygon(arc, closed=False), stroke=col, width=lw * 0.6)


def _deco_divider(pen, cx, cy, w, col, lw):
    pen(polygon([(cx - w / 2, cy), (cx - w * 0.08, cy)], closed=False), stroke=col, width=lw)
    pen(polygon([(cx + w * 0.08, cy), (cx + w / 2, cy)], closed=False), stroke=col, width=lw)
    d = w * 0.045
    pen(polygon([(cx - d, cy), (cx, cy - d), (cx + d, cy), (cx, cy + d)]), fill=col)
    for s in (-1, 1):
        pen(polygon([(cx + s * w * 0.06, cy - d * 0.5), (cx + s * w * 0.06, cy + d * 0.5)], closed=False), stroke=col, width=lw)
        pen(circle(cx + s * w / 2, cy, lw * 1.4), fill=col)


def luxury_invite(rng, W, H, pal):
    bg = rng.choice(["#0B1D3A", "#0F2C24", "#4A0E1A", "#111111", "#1B1B3A", "#0B3D2E"])
    gold = rng.choice(GOLD)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    u = min(W, H) / 100
    occ = rng.choice([("YOU ARE INVITED", "invitation"), ("SAVE THE DATE", "save the date"), ("MERRY CHRISTMAS", "christmas"),
                      (f"HAPPY NEW YEAR", "new year"), ("GALA NIGHT", "gala"), ("WEDDING", "wedding"), ("GRAND OPENING", "grand opening")])
    fw, fh = W - u * 16, H - u * 16
    kind = rng.choice(["stepped", "octagon", "fans", "arch"] if H > W * 1.1 else ["stepped", "octagon", "fans"])
    _deco_frame(pen, u * 8, u * 8, fw, fh, gold, u * 0.35, kind)
    cx, cy = W / 2, H / 2
    pen.text(occ[0], cx, cy - u * 6, u * 9, gold, W * 0.7, 1.5)
    if occ[1] == "new year":
        pen.text(str(cal_year()), cx, cy + u * 6, u * 9, gold, W * 0.4, 1.7)
    _deco_divider(pen, cx, cy + u * (16 if occ[1] == "new year" else 4), min(W, H) * 0.4, gold, u * 0.3)
    for k in range(3):                         # placeholder lines for details
        lw_ = min(W, H) * (0.34 - 0.06 * k)
        pen(rect(cx - lw_ / 2, cy + u * (22 + k * 4.5) - (0 if occ[1] == "new year" else u * 10), lw_, u * 0.9), fill=mix(gold, bg, 0.55))
    for _ in range(int(14 * var(1))):
        _sparkle(pen, rng.uniform(u * 12, W - u * 12), rng.uniform(u * 12, H - u * 12), u * rng.uniform(0.6, 1.4), mix(gold, bg, rng.uniform(0, 0.4)))
    if occ[1] in ("christmas", "new year"):
        mo = "ornament" if occ[1] == "christmas" else "firework"
        for side in (-1, 1):
            pen.motif(mo, cx + side * min(W, H) * 0.3, cy - u * 22, u * 9, gold, mix(gold, "#FFFFFF", 0.4), bg, side * 0.2, ink=gold)
    name = {"invitation": "Invitation", "save the date": "Save the Date", "christmas": "Christmas", "new year": "New Year",
            "gala": "Gala Night", "wedding": "Wedding", "grand opening": "Grand Opening"}[occ[1]]
    bgn = {"#0B1D3A": "Navy", "#0F2C24": "Emerald", "#4A0E1A": "Burgundy", "#111111": "Black", "#1B1B3A": "Midnight Blue",
           "#0B3D2E": "Green"}[bg]
    full = (f"Luxury {name} Card Template, {bgn} and Gold Art Deco Frame with Sparkles, Elegant Vector Design for "
            f"{'Party Invitations, Events and Celebrations' if occ[1] != 'christmas' else 'Holiday Cards and Invitations'}")
    shorts = [f"Luxury {bgn} and Gold {name} Card with Art Deco Frame", f"Luxury {name} Card with Art Deco Frame", f"{name} Card"]
    desc = f"Elegant {name.lower()} card in {bgn.lower()} and gold with an Art Deco frame, divider and sparkles. Space for your text."
    return doc, {"kind": "ornament", "style": "luxury_invite", "subject": f"Luxury {name} Card", "motifs": ["art deco frame", "gold divider", "sparkles"],
                 "tags": [occ[1], "invitation", "art deco", "luxury", "gold", "elegant", "gatsby", "vip", "event"], "colors": [bg, gold], "bg": bg,
                 "size_class": "design_elements", "themed": True, "title_parts": (full, shorts, desc),
                 "must": ["invitation", "art deco", "gold frame"], "generic_key": "card"}


def deco_frames(rng, W, H, pal):
    dark = rng.random() < 0.5
    bg = rng.choice(["#111111", "#0B1D3A", "#0F2C24"]) if dark else rng.choice(["#FFFFFF", "#FAF7F0"])
    gold = rng.choice(GOLD) if dark else shade(rng.choice(GOLD), -0.15)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H) * 0.06
    kinds = ["stepped", "arch", "octagon", "fans"]
    rng.shuffle(kinds)
    kinds_words = [{"stepped": "Stepped Corners", "arch": "Sunburst Arch", "octagon": "Octagon", "fans": "Fan Corners"}[k] for k in kinds[:3]]
    cols = 4 if W > H * 1.2 else 2
    rows = 2 if cols == 2 else 1
    gw = (W - 2 * m) / cols
    gh = (H - 2 * m) * (0.78 if rows == 1 else 0.86) / rows
    lw = min(W, H) * 0.004
    for i, kd in enumerate(kinds):
        c, r = i % cols, i // cols
        fw, fh = gw * 0.78, min(gh * 0.9, gw * 0.78 * 1.4)
        x = m + c * gw + (gw - fw) / 2
        y = m + r * gh + (gh - fh) / 2
        _deco_frame(pen, x, y, fw, fh, gold, lw, kd)
    dy = H - m - (H - 2 * m) * 0.08
    for k in range(min(3, cols)):            # dividers along the bottom
        _deco_divider(pen, m + (W - 2 * m) * (k + 0.5) / min(3, cols), dy, (W - 2 * m) / min(3, cols) * 0.8, gold, lw)
    bgw = _cols_txt([bg], 1) or ("Black" if dark else "White")
    full = (f"Art Deco Gold Frames and Dividers Set, Geometric Borders with {_join(kinds_words)} on "
            f"{bgw} Background, Vintage 1920s Vector Design Elements")
    shorts = ["Art Deco Gold Frames and Dividers Set", "Art Deco Gold Frames Set", "Art Deco Frames"]
    desc = "Set of gold Art Deco frames, borders and dividers: stepped corners, arch with sunburst, octagon and fan corners."
    return doc, {"kind": "ornament", "style": "deco_frames", "subject": "Art Deco Frames Set", "motifs": ["frames", "borders", "dividers", "arch"],
                 "tags": ["art deco", "gold frame", "border", "divider", "1920s", "gatsby", "vintage", "geometric", "luxury", "ornament"],
                 "colors": [gold, bg], "bg": bg, "size_class": "design_elements", "themed": True, "title_parts": (full, shorts, desc),
                 "must": ["art deco", "frame", "border"], "generic_key": "card"}


# ====================================================================== hearts, lines, goat
def _heart(cx, cy, s):
    pts = []
    for i in range(60):
        t = 2 * math.pi * i / 60
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 32, cy + y * s / 32))
    return polygon(pts)


def glossy_hearts(rng, W, H, pal):
    c0, c1 = rng.choice([("#FFD6E0", "#FF8FA3"), ("#F8BBD0", "#CE93D8"), ("#FFE5EC", "#FFB3C6"), ("#FCE4EC", "#F48FB1"), ("#3A0CA3", "#F72585"),
                         ("#FF758F", "#C9184A")])
    doc = Doc(W, H, c0)
    pen = Pen(doc)
    _bands(pen, 0, 0, W, H, c0, c1, 64, vertical=rng.random() < 0.6)
    reds = ["#E5383B", "#FF4D6D", "#C9184A", "#FF8FA3", "#FFFFFF", "#F72585"]
    word = rng.choice(["", "", "LOVE", "BE MINE", "XOXO", "MWAH"])
    u = min(W, H) / 100
    spots = []
    for _ in range(400):
        if len(spots) >= int(rng.randint(7, 14) * var(1)):
            break
        s = u * rng.uniform(8, 26)
        x, y = rng.uniform(s * 0.4, W - s * 0.4), rng.uniform(s * 0.4, H - s * 0.4)
        if all(math.hypot(x - a, y - b) > (s + ss) * 0.42 for a, b, ss in spots):
            spots.append((x, y, s))
    if word or get().copy_space == "center" or rng.random() < 0.4:      # keep the middle clear
        spots = [p for p in spots if math.hypot(p[0] - W / 2, p[1] - H / 2) > min(W, H) * 0.25]
    for x, y, s in sorted(spots, key=lambda p: p[2]):
        col = rng.choice(reds)
        pen(_heart(x + s * 0.04, y + s * 0.06, s), fill=mix(col, "#000000", 0.25))
        pen(_heart(x, y, s), fill=col)
        pen(_heart(x - s * 0.05, y - s * 0.05, s * 0.82), fill=mix(col, "#FFFFFF", 0.18))
    for _ in range(int(20 * var(1))):
        _sparkle(pen, rng.uniform(0, W), rng.uniform(0, H), u * rng.uniform(0.8, 1.8), "#FFFFFF")
    if word:
        pen(rounded_rect(W / 2 - u * 22, H / 2 - u * 8, u * 44, u * 16, u * 8), fill="#FFFFFF")
        pen.text(word, W / 2, H / 2, u * 7, "#C9184A", u * 38, 1.7)
    full = (f"Glossy Hearts Background{' with ' + word.title() + ' Text' if word else ''}, Shiny Hearts on a Soft {_cols_txt([c0, c1]) or 'Pink'} Gradient, "
            f"Valentines Day Vector Design for Cards, Banners and Social Media")
    shorts = ["Glossy Hearts on a Soft Pink Gradient Background", "Glossy Hearts Valentine Background", "Glossy Hearts"]
    desc = "Shiny glossy hearts with highlights and sparkles on a soft pink gradient. Valentine's Day vector background."
    return doc, {"kind": "background", "style": "glossy_hearts", "subject": "Glossy Hearts Background", "motifs": ["glossy hearts", "sparkles"],
                 "tags": ["valentines day", "hearts", "love", "romantic", "gradient", "shiny", "pink", "february"], "colors": [c1, "#E5383B"],
                 "bg": c0, "size_class": "large_digital", "themed": True, "title_parts": (full, shorts, desc), "must": ["hearts", "valentine", "background"]}


def flow_lines(rng, W, H, pal):
    bg = rng.choice(["#05050A", "#0A0A14", "#000000", "#0B0F1A"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    sets = [("#00F5D4", "#9B5DE5"), ("#FEE440", "#F15BB5"), ("#4CC9F0", "#7209B7"), ("#FF6D00", "#FF006E"), ("#80FFDB", "#5390D9"),
            ("#FFD60A", "#FF5400")]
    ca, cb = rng.choice(sets)
    n = int(rng.randint(45, 80) * var(1))
    amp = min(W, H) * rng.uniform(0.12, 0.25)
    f1, f2 = rng.uniform(1.0, 2.2), rng.uniform(0.6, 1.4)
    ph = rng.uniform(0, 6)
    diag = rng.uniform(-0.35, 0.35)
    for i in range(n):
        t = i / (n - 1)
        off = (t - 0.5) * min(W, H) * rng.uniform(0.35, 0.5)
        pts = []
        for k in range(61):
            s = k / 60
            x = -W * 0.05 + s * W * 1.1
            y = H / 2 + off + diag * (x - W / 2) + amp * math.sin(2 * math.pi * f1 * s + ph + t * 1.2) + amp * 0.4 * math.sin(2 * math.pi * f2 * s + t * 3)
            pts.append((x, y))
        col = mix(ca, cb, t)
        pen(smooth_open(pts), stroke=col, width=min(W, H) * (0.0012 + 0.002 * math.sin(math.pi * t)), cap="round")
    for _ in range(int(40 * var(1))):
        pen(circle(rng.uniform(0, W), rng.uniform(0, H), min(W, H) * rng.uniform(0.0008, 0.002)), fill=mix(rng.choice([ca, cb]), bg, 0.3))
    full = (f"Abstract Flowing Luminous Lines on Black Background, Glowing {_cols_txt([ca, cb])} Wave Ribbon Gradient, "
            + rng.choice(["Futuristic Vector Poster for Cover, Banner and Advertising", "Dynamic Vector Background for Tech Presentations and Covers",
                          "Modern Vector Wallpaper for Music Events, Posters and Social Media"]))
    shorts = ["Abstract Flowing Luminous Lines on Black Background", "Flowing Luminous Wave Lines", "Luminous Wave Lines"]
    desc = "Bundle of glowing flowing lines forming a wave ribbon with a color gradient on a black background. Vector poster."
    return doc, {"kind": "background", "style": "flow_lines", "subject": "Flowing Luminous Lines", "motifs": ["flowing lines", "wave ribbon"],
                 "tags": ["abstract", "lines", "wave", "glow", "neon", "futuristic", "dynamic", "flow"], "colors": [ca, cb], "bg": bg,
                 "size_class": "large_digital", "title_parts": (full, shorts, desc), "must": ["abstract background", "lines", "wave"]}


def _goat(pen, x0, y0, s, col, dark, light, lowpoly, rng):
    """A stylized goat in profile, facing right, on a 100-unit grid at (x0, y0) scaled by s."""
    P = lambda pts: [(x0 + px * s, y0 + py * s) for px, py in pts]
    for lx in (31, 38, 63, 69):                 # legs and hooves
        pen(rounded_rect(x0 + lx * s, y0 + 60 * s, 4.8 * s, 24 * s, 2.2 * s), fill=shade(col, -0.18))
        pen(rounded_rect(x0 + (lx - 0.3) * s, y0 + 81 * s, 5.4 * s, 4.2 * s, 1.4 * s), fill=dark)
    body = [(25, 52), (29, 41), (44, 37), (60, 38), (70, 42), (73, 52), (70, 63), (60, 67), (38, 67), (27, 63)]
    if lowpoly:
        cxb, cyb = 49, 52
        for i in range(len(body)):
            a, b = body[i], body[(i + 1) % len(body)]
            pen(polygon(P([(cxb, cyb), a, b])), fill=shade(col, (-0.12, 0.05, -0.04, 0.1)[i % 4]))
    else:                                        # a soft woolly body: a fleece of overlapping puffs round a rounded body
        from .core import smooth_closed
        pen(smooth_closed(P(body), tension=0.6), fill=col)
        for k in range(26):
            a = k / 26 * math.tau
            px, py = 49 + 23 * math.cos(a), 52 + 13.5 * math.sin(a)
            if py > 62:
                continue
            pen(circle(x0 + px * s, y0 + py * s, 5.2 * s), fill=col)
        for k in range(14):                      # little wool curls on the fleece
            px, py = 32 + (k % 7) * 5.6 + (2.8 if k >= 7 else 0), 45 + (k // 7) * 8
            pen(Path().M(x0 + (px - 1.8) * s, y0 + py * s).C(x0 + (px - 1.8) * s, y0 + (py - 2.4) * s, x0 + (px + 1.8) * s,
                                                                y0 + (py - 2.4) * s, x0 + (px + 1.8) * s, y0 + py * s),
                stroke=light, width=1.1 * s, cap="round")
    pen(polygon(P([(24, 50), (18, 45), (22, 54)])), fill=shade(col, -0.1))                 # tail
    head = [(64, 44), (70, 30), (78, 27), (87, 33), (88, 39), (82, 42), (74, 50)]
    if lowpoly:
        pen(polygon(P([(64, 44), (70, 30), (74, 50)])), fill=shade(col, -0.08))
        pen(polygon(P([(70, 30), (78, 27), (87, 33), (74, 50)])), fill=shade(col, 0.08))
        pen(polygon(P([(87, 33), (88, 39), (82, 42), (74, 50)])), fill=col)
    else:
        from .core import smooth_closed
        pen(smooth_closed(P(head), tension=0.55), fill=col)
        pen(ellipse(x0 + 85 * s, y0 + 38 * s, 3.6 * s, 3 * s), fill=light)                 # muzzle
    pen(polygon(P([(73, 31), (63, 29), (71, 36)])), fill=shade(col, -0.2))                 # ear
    horn = [(76, 28), (75, 19), (69, 13), (61, 14), (58, 20), (61, 25), (65, 23)]          # a curled horn
    pen(smooth_open(P(horn)), stroke=dark, width=3.4 * s, cap="round")
    for k in range(4):                                                                      # ridges on the horn
        hx, hy = P([horn[1 + k]])[0]
        pen(circle(hx, hy, 1.0 * s), fill=mix(dark, light, 0.4))
    pen(polygon(P([(83, 41), (86, 50), (80, 43)])), fill=light)                             # beard
    if lowpoly:
        pen(circle(x0 + 80 * s, y0 + 33 * s, 1.4 * s), fill=dark)
    else:                                                                                   # a happy closed eye
        pen(Path().M(x0 + 78 * s, y0 + 33 * s).C(x0 + 79 * s, y0 + 31.5 * s, x0 + 81 * s, y0 + 31.5 * s, x0 + 82 * s, y0 + 33 * s),
            stroke=dark, width=1.1 * s, cap="round")


def lunar_goat(rng, W, H, pal):
    """Year of the Goat (Lunar New Year 2027): a geometric goat with lanterns, coins and clouds in red and gold."""
    bg = rng.choice(["#B71C1C", "#8B0000", "#A4161A", "#C62828"])
    gold = rng.choice(GOLD)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    u = min(W, H) / 100
    for k in range(5):                           # soft radial glow behind the goat
        pen(circle(W / 2, H / 2, min(W, H) * (0.46 - k * 0.07)), fill=mix(bg, gold, 0.05 + k * 0.035))
    s = min(W, H) * 0.0058
    lowpoly = rng.random() < 0.55
    _goat(pen, W / 2 - 55 * s, H / 2 - 52 * s, s, gold, shade(gold, -0.45), mix(gold, "#FFFFFF", 0.45), lowpoly, rng)
    for side in (-1, 1):                         # hanging lanterns
        for k in range(2):
            lx = W / 2 + side * (W * 0.32 + k * u * 14)
            ly = u * (18 + k * 10)
            pen(polygon([(lx, 0), (lx, ly - u * 6)], closed=False), stroke=gold, width=u * 0.4)
            pen.motif("lantern", lx, ly, u * 14, "#E53935" if bg != "#C62828" else "#D50000", gold, bg, ink=gold)
    for k in range(int(6 * var(1))):             # coins and auspicious clouds
        x, y = rng.uniform(u * 8, W - u * 8), rng.uniform(H * 0.7, H - u * 8)
        if abs(x - W / 2) < W * 0.34:            # keep clear of the goat and the greeting
            continue
        pen.motif("coin", x, y, u * 7, gold, gold, bg, ink=gold)
    for side in (-1, 1):                         # auspicious clouds
        cx_, cy_ = W / 2 + side * W * 0.3, H * 0.62
        cc = mix(gold, bg, 0.35)
        for dx, dy, r in ((-5, 1.2, 3.6), (5, 1.2, 3.6), (0, -1.2, 5.0)):
            pen(circle(cx_ + dx * u, cy_ + dy * u, r * u), fill=cc)
        pen(rounded_rect(cx_ - 9 * u, cy_ + 0.5 * u, 18 * u, 4.4 * u, 2.2 * u), fill=cc)
        for dx in (-5, 0, 5):
            pen(circle(cx_ + dx * u, cy_ + (0 if dx else -1.2) * u, 1.6 * u), stroke=mix(gold, "#FFFFFF", 0.3), width=0.5 * u)
    pen.text(str(cal_year()), W / 2, H * 0.12, u * 9, gold, W * 0.4, 1.8)
    pen.text(rng.choice(["HAPPY NEW YEAR", "YEAR OF THE GOAT", "GOOD FORTUNE"]), W / 2, H * 0.88, u * 5, gold, W * 0.6, 1.6)
    y = cal_year()
    full = (f"Year of the Goat {y}, {'Geometric Low Poly' if lowpoly else 'Cute Woolly'} Gold Goat with Red Lanterns, Lucky Coins and Clouds, "
            + rng.choice(["Chinese Zodiac Vector Poster and Greeting Card for the Spring Festival",
                          "Red and Gold Chinese Zodiac Vector Banner for the Spring Festival",
                          "Festive Chinese Zodiac Vector Background for Cards and Social Media"]))
    shorts = [f"Year of the Goat {y} Gold Goat with Red Lanterns", f"Lunar New Year {y} Year of the Goat", f"Year of the Goat {y}"]
    desc = f"Chinese New Year {y}, the Year of the Goat: a gold {'geometric' if lowpoly else 'woolly'} goat with red lanterns, coins and clouds."
    return doc, {"kind": "background", "style": "lunar_goat", "subject": f"Year of the Goat {y}", "motifs": ["goat", "lanterns", "lucky coins", "clouds"],
                 "tags": ["lunar new year", "chinese new year", "year of the goat", "zodiac", "spring festival", str(y), "red and gold", "chinese zodiac"],
                 "colors": [bg, gold], "bg": bg, "size_class": "large_digital", "themed": True, "title_parts": (full, shorts, desc),
                 "must": ["year of the goat", "lunar new year", "chinese new year"]}


STYLES = {"card_set": "Greeting card set (4 cards)", "card_christmas": "Christmas card set", "card_valentine": "Valentine card set",
          "card_lunar": "Lunar New Year card set", "card_spring": "Spring / Easter card set", "luxury_invite": "Luxury invitation (Art Deco, gold)",
          "deco_frames": "Art Deco frames and dividers", "glossy_hearts": "Glossy hearts on gradient", "flow_lines": "Flowing luminous lines",
          "lunar_goat": "Year of the Goat (Lunar New Year)", "card_stpatricks": "St Patrick's Day card set",
          "card_mothers": "Mother's Day card set", "card_graduation": "Graduation card set"}
# styles that belong to one holiday (a holiday batch only uses the matching ones)
SEASON_STYLES = {"card_christmas": ["christmas", "new_year", "winter"], "card_valentine": ["valentine"],
                 "card_lunar": ["lunar_new_year"], "lunar_goat": ["lunar_new_year"], "card_spring": ["spring", "easter"],
                 "card_stpatricks": ["st_patricks"], "card_mothers": ["mothers_day"], "card_graduation": ["graduation"],
                 "glossy_hearts": ["valentine", "mothers_day"]}
GENERATORS = {"card_set": card_set,
              "card_christmas": lambda rng, W, H, pal: card_set(rng, W, H, pal, rng.choice(["christmas", "new_year"])),
              "card_valentine": lambda rng, W, H, pal: card_set(rng, W, H, pal, "valentine"),
              "card_lunar": lambda rng, W, H, pal: card_set(rng, W, H, pal, "lunar_new_year"),
              "card_spring": lambda rng, W, H, pal: card_set(rng, W, H, pal, rng.choice(["spring", "easter"])),
              "luxury_invite": luxury_invite, "deco_frames": deco_frames, "glossy_hearts": glossy_hearts, "flow_lines": flow_lines,
              "lunar_goat": lunar_goat,
              "card_stpatricks": lambda rng, W, H, pal: card_set(rng, W, H, pal, "st_patricks"),
              "card_mothers": lambda rng, W, H, pal: card_set(rng, W, H, pal, "mothers_day"),
              "card_graduation": lambda rng, W, H, pal: card_set(rng, W, H, pal, "graduation")}
