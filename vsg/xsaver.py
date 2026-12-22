"""Styles inspired by classic xscreensaver hacks (jwz and contributors; permissive licence), redrawn as flat
vector art: guilloche spirograph, split-flap board, paper marbling, film leader countdown, no-signal colour bars,
Celtic knotwork, Penrose tiling, substrate cracks, fractals, moire, harmonograph, inkblot and digital rain.
Only the general idea of each screensaver is used; trademarked ones (bsod, pacman, starwars, toasters...) are left out.
Every style picks from its own palettes, so a batch comes out in many color schemes."""
import cmath
import math

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, smooth_closed, smooth_area, smooth_open, mix, luminance
from .params import S, count
from . import fonts, techdigits as TD


SS = {"guilloche": ["Backgrounds/Textures", "Business/Finance"], "splitflap": ["Signs/Symbols", "Transportation"],
      "marbling": ["Backgrounds/Textures", "Arts"], "filmleader": ["Arts", "Vintage"], "colorbars": ["Technology", "Vintage"],
      "celtic": ["Arts", "Holidays"], "penrose": ["Backgrounds/Textures", "Abstract"], "substrate": ["Backgrounds/Textures", "Abstract"],
      "fractal": ["Science", "Abstract"], "moire": ["Backgrounds/Textures", "Abstract"], "harmonograph": ["Abstract", "Science"],
      "inkblot": ["Arts", "Abstract"], "coderain": ["Technology", "Backgrounds/Textures"]}


def _info(style, subject, motifs, tags, colors, bg, focus_kw, short, size="large_digital"):
    return {"ss_categories": SS[style], **({"tech": True} if style in ("coderain", "colorbars") else {}),"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags,
            "colors": [c for c in colors if c], "bg": bg, "size_class": size, "themed": True, "noun": "",
            "focus_kw": focus_kw, "short_subject": short,
            "must": ["vector", "illustration", "background"]}   # noun "" would otherwise read as a map


def _txt(doc, layer, s, x, y, cap, col, font="montserrat_bold", maxw=None):
    shapes, w, _, _ = fonts.text(font, s, x, y, cap, maxw, col, keep_case=True)
    for sh in shapes:
        doc.add(layer, sh)
    return w


class _Batch:
    """Collects many small fills per color into one compound path each: far smaller EPS files."""

    def __init__(self):
        self.paths = {}

    def add(self, col, path):
        self.paths.setdefault(col, Path()).extend(path)

    def flush(self, doc, layer):
        for col, p in self.paths.items():
            doc.add(layer, Shape(p, fill=col))
        self.paths = {}


# ================================================================== X1 guilloche / spirograph
GUILLOCHE_PALS = [("Cream and Green Banknote", "#F3EFD9", ["#2E6B4F", "#4F8A6B", "#9C7A3C"]),
                  ("Navy and Gold", "#0E1B3D", ["#D9B45A", "#F2D58A", "#B08A3E"]),
                  ("Neon on Black", "#0A0A12", ["#FF3DD6", "#3FD0FF", "#FFE14D"]),
                  ("Burgundy and Gold", "#4A0F1F", ["#E6C17A", "#F4DDA8", "#C99A4A"]),
                  ("Blue Security Print", "#EAF1F8", ["#1F4E8C", "#3C78B8", "#7A5AA8"]),
                  ("Black and Silver", "#111111", ["#D8DCE3", "#A9B0BC", "#7D8594"]),
                  ("Pastel", "#FFF8F0", ["#E58FA8", "#7FB8D8", "#A8C98A"])]


def guilloche(rng, W, H, pal):
    name, bg, inks = rng.choice(GUILLOCHE_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    framed = rng.random() < 0.55 and luminance(bg) > 0.3 or rng.random() < 0.35
    cx, cy = W / 2, H / 2
    layout = rng.choice(["rosette", "rosette", "pair", "band"])
    centres = {"rosette": [(cx, cy, 1.0)], "pair": [(W * 0.3, cy, 0.8), (W * 0.7, cy, 0.8)],
               "band": [(W * (0.12 + 0.76 * i / 4), cy, 0.5) for i in range(5)]}[layout]
    lw = S(m * rng.uniform(0.0007, 0.0012))
    for ox, oy, sc in centres:
        scale = min(m * 0.42 * sc, (W - 0.1 * W) / (2 * len(centres)) if layout != "rosette" else m)
        rings = rng.randint(2, 4)
        for k in range(rings):
            R = scale * (1 - k * 0.26)
            q = rng.choice([7, 9, 11, 13, 17, 19, 23])
            r = R / q
            dd = R * rng.uniform(0.08, 0.2)
            col = inks[k % len(inks)]
            passes = rng.choice([6, 10, 16, 24])
            for rep in range(passes):                           # offset passes: the woven banknote look
                ph = rep * math.tau / passes / q
                pts = []
                steps = 900
                for i in range(steps + 1):
                    t = i / steps * math.tau + ph
                    x = (R - r) * math.cos(t) + dd * math.cos((q - 1) * t)
                    y = (R - r) * math.sin(t) - dd * math.sin((q - 1) * t)
                    pts.append((ox + x, oy + y))
                doc.add("Rosettes", Shape(polygon(pts), stroke=col, width=lw))
    if framed:                                                  # a certificate border of tiny loops
        ins = m * 0.04
        for k, inset in enumerate((ins, ins * 1.5)):
            doc.add("Frame", Shape(rect(inset, inset, W - 2 * inset, H - 2 * inset), stroke=inks[0], width=S(m * 0.0018)))
        bx0, by0, bx1, by1 = ins * 1.25, ins * 1.25, W - ins * 1.25, H - ins * 1.25
        per = 2 * (bx1 - bx0) + 2 * (by1 - by0)
        n = int(per / (m * 0.006))
        pts = []
        for i in range(n * 12 + 1):                             # a wave running round the frame
            s = i / (n * 12) * per
            if s < bx1 - bx0:
                x, y, nx, ny = bx0 + s, by0, 0, 1
            elif s < (bx1 - bx0) + (by1 - by0):
                x, y, nx, ny = bx1, by0 + s - (bx1 - bx0), -1, 0
            elif s < 2 * (bx1 - bx0) + (by1 - by0):
                x, y, nx, ny = bx1 - (s - (bx1 - bx0) - (by1 - by0)), by1, 0, -1
            else:
                x, y, nx, ny = bx0, by1 - (s - 2 * (bx1 - bx0) - (by1 - by0)), 1, 0
            a = math.sin(i / 12 * math.tau) * ins * 0.18
            pts.append((x + nx * a, y + ny * a))
        doc.add("Frame", Shape(polygon(pts), stroke=inks[1], width=S(m * 0.0012)))
    subj = rng.choice(["Guilloche Rosette Pattern Background Like Banknote Security Printing",
                       "Spirograph Guilloche Ornament with Fine Woven Line Rosettes",
                       "Ornate Guilloche Line Pattern for Certificates, Vouchers and Banknotes"])
    if framed:
        subj = rng.choice(["Guilloche Certificate Background with Ornate Frame and Spirograph Rosette",
                           "Banknote Style Guilloche Border and Rosette, Blank Certificate or Voucher Template"])
    return doc, _info("guilloche", subj, ["guilloche", "rosette", "spirograph", "fine lines"] + (["frame", "border"] if framed else []),
                      ["certificate", "banknote", "money", "security pattern", "voucher", "diploma", "ornament", "ornate",
                       "line art", "currency", "gift card", "template", "decorative"] + name.lower().replace(" and ", " ").split(),
                      [bg] + inks, bg, ["guilloche", "banknote pattern", "spirograph"], "Guilloche Rosette Pattern")


# ================================================================== X2 split-flap board
FLAP_PALS = [("Classic Black", "#15171C", "#24272F", "#F2F2F2", "#FFC94D"),
             ("Airport Blue", "#0B1E3A", "#13294F", "#FFFFFF", "#7FDBFF"),
             ("Amber", "#1A1A1A", "#2A2A2A", "#FFC94D", "#FF8A3D"),
             ("Station Green", "#0F2A22", "#1B3D32", "#F2F2F2", "#9BE564"),
             ("Retro Red", "#3A0E12", "#55161C", "#FFF3E0", "#FFC94D"),
             ("White Board", "#E9E9E4", "#FFFFFF", "#1A1A1A", "#D7263D")]
CITIES = ["TOKYO", "PARIS", "LONDON", "NEW YORK", "SYDNEY", "ROME", "DUBAI", "BERLIN", "MADRID", "SEOUL", "TORONTO",
          "LISBON", "CAIRO", "OSLO", "VIENNA", "ATHENS", "MIAMI", "DENVER", "BOSTON", "RIO"]


def splitflap(rng, W, H, pal):
    name, bg, tile, ink, acc = rng.choice(FLAP_PALS)
    doc = Doc(W, H, bg)
    mode = rng.choices(["departures", "message", "year", "blank"], [4, 3, 2, 1])[0]
    cols = rng.choice([14, 16, 18, 20]) if W >= H else rng.choice([9, 10, 12])
    tw = W * 0.9 / cols
    th = tw * 1.45
    nrows = max(3, int(H * 0.86 / (th * 1.12)))
    y0 = (H - nrows * th * 1.12 + th * 0.12) / 2
    rows = [""] * nrows
    if mode == "departures":
        head = rng.choice(["DEPARTURES", "ARRIVALS", "DEPART", "TRAINS"])
        rows[0] = head
        cities = rng.sample(CITIES, min(len(CITIES), nrows))
        hh = rng.randint(6, 9)
        for i in range(2, nrows):
            mm = rng.choice([0, 5, 10, 15, 20, 25, 30, 40, 45, 50, 55])
            hh += rng.choice([0, 1])
            t = f"{hh:02d}:{mm:02d}"
            c = cities[i % len(cities)][:cols - 6]
            rows[i] = c.ljust(cols - len(t)) + t if cols >= 12 else t
    elif mode == "message":
        words = rng.choice([["COMING", "SOON"], ["NOW", "BOARDING"], ["WELCOME"], ["ON TIME"], ["OPEN"], ["SALE"],
                            ["HELLO", "WORLD"], ["LATE", "NIGHT"], ["NEXT", "STOP"]])
        top = (nrows - len(words)) // 2
        for k, w in enumerate(words):
            rows[top + k] = w.center(cols)
    colour = {}                                                               # flaps that show a colour in place of a letter
    if mode == "year":
        year = str(TD.future_year(rng))
        dots = {"0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711", "5": "74717", "6": "74757", "7": "71111", "8": "75757", "9": "75717"}
        if cols >= 15 and nrows >= 5:                                         # large numbers made of flaps
            c0, r0 = (cols - 15) // 2, (nrows - 5) // 2
            for q, d in enumerate(year):
                for r in range(5):
                    for c in range(3):
                        if int(dots[d][r]) >> (2 - c) & 1:
                            colour[r0 + r, c0 + q * 4 + c] = acc if q >= 2 else ink
        elif cols >= 9 and nrows >= 12:                                       # on tall pages two and two
            c0, r0 = (cols - 7) // 2, (nrows - 11) // 2
            for q, d in enumerate(year):
                for r in range(5):
                    for c in range(3):
                        if int(dots[d][r]) >> (2 - c) & 1:
                            colour[r0 + r + 6 * (q // 2), c0 + (q % 2) * 4 + c] = acc if q >= 2 else ink
        else:
            rows[nrows // 2] = year.center(cols)
    elif mode == "blank" and rng.random() < 0.7:                              # a board that plays with its colours
        wheel = [acc, ink, mix(acc, tile, 0.45), mix(ink, tile, 0.6), tile]
        t = rng.choice(["slant", "waves", "sun"])
        for r in range(nrows):
            for c in range(cols):
                v = {"slant": (c + r) // 2, "waves": round(r + 1.4 * math.sin(c * 0.75)), "sun": round(math.hypot((c - cols / 2 + 0.5) * 0.69, (r - nrows / 2 + 0.5)) * 0.9)}[t]
                colour[r, c] = wheel[v % len(wheel)]
    batch = _Batch()
    for r in range(nrows):
        for c in range(cols):
            x = W * 0.05 + c * tw
            y = y0 + r * th * 1.12
            batch.add(colour.get((r, c), tile), rounded_rect(x + tw * 0.05, y, tw * 0.9, th, tw * 0.08))
    batch.flush(doc, "Tiles")
    for r in range(nrows):                                      # the split across each row of flaps
        y = y0 + r * th * 1.12
        batch.add(bg, rect(W * 0.05, y + th / 2 - th * 0.012, cols * tw, th * 0.024))
    batch.flush(doc, "Split")
    for r, line in enumerate(rows):
        for c, ch in enumerate(line[:cols]):
            if not ch.strip():
                continue
            x = W * 0.05 + c * tw
            y = y0 + r * th * 1.12
            col = acc if (mode == "departures" and (r == 0 or ch.isdigit() or ch == ":")) or (mode == "year") else ink
            _txt(doc, "Letters", ch, x + tw / 2, y + th / 2, th * 0.5, col)
    subj = {"departures": rng.choice(["Split Flap Departure Board with Cities and Times, Retro Airport and Train Station Display",
                                      "Mechanical Flip Board Showing Departures, Vintage Travel Timetable Background"]),
            "message": rng.choice([f"Split Flap Display Spelling {' '.join(' '.join(rows).split()).title()}",
                                   f"Retro Flip Board Sign Reading {' '.join(' '.join(rows).split()).title()}"]),
            "year": f"Split Flap Board Showing the Year {rows[nrows // 2].strip()}, New Year Countdown Display",
            "blank": "Blank Split Flap Board Background, Empty Flip Display Template for Your Own Message"}[mode]
    words = [w.lower() for w in " ".join(rows).split() if w.isalpha()][:4]
    return doc, _info("splitflap", subj, ["split flap", "flip board", "letter tiles"] + words,
                      ["airport", "train station", "departures", "travel", "timetable", "display", "sign", "retro",
                       "vintage", "mechanical", "board", "letters", "typography", "announcement"] + name.lower().split(),
                      [bg, tile, ink, acc], bg, ["split flap display", "flip board", "departure board"], "Split Flap Display Board")


# ================================================================== X3 paper marbling
MARBLE_PALS = [("Navy Gold", ["#0D1B3E", "#F2E6C9", "#C9A24A", "#2F5D8C", "#FFFFFF"]),
               ("Pastel", ["#F7C6D0", "#7FC8C2", "#FFFFFF", "#F2A65A", "#5B7DB1"]),
               ("Black Gold", ["#111111", "#F4F1EA", "#C9A24A", "#4A4A4A", "#FFFFFF"]),
               ("Emerald", ["#0E4D3A", "#F2EAD3", "#2E8B6A", "#D9B45A", "#FFFFFF"]),
               ("Sunset", ["#3A1C71", "#FF6F61", "#FFB347", "#FFE5D0", "#D76D77"]),
               ("Ocean", ["#0B3D5C", "#5FB3CE", "#E8F4F8", "#1F7A99", "#F4D58D"]),
               ("Rose Marble", ["#F4E1E1", "#C97B84", "#FFFFFF", "#8E4A5A", "#E8B4B8"]),
               ("Retro 70s", ["#F4E3C1", "#D9622B", "#E8A33D", "#6B3E26", "#2F6B5E"])]


def marbling(rng, W, H, pal):
    name, palette = rng.choice(MARBLE_PALS)
    doc = Doc(W, H, palette[0])
    m = min(W, H)
    swirls = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.15, 0.35) * m, rng.choice([-1, 1]) * rng.uniform(1.2, 2.6))
              for _ in range(rng.randint(2, 6))]
    waves = rng.uniform(1.5, 3.5)
    amp = rng.uniform(0.02, 0.05)
    vertical = rng.random() < 0.3

    def warp(x, y):
        for _pass in range(2):
            y2 = y + m * amp * math.sin(x / W * math.tau * waves + y / H * 3)      # the comb
            x += m * amp * 0.75 * math.sin(y2 / H * math.tau * 3)
            y = y2
            for sx, sy, r, k in swirls:                                           # stylus swirls
                dx, dy = x - sx, y - sy
                a = k * math.exp(-(dx * dx + dy * dy) / (r * r))
                ca, sa = math.cos(a), math.sin(a)
                x, y = sx + dx * ca - dy * sa, sy + dx * sa + dy * ca
        return x, y
    n = rng.randint(28, 46)
    seq = [palette[1 + (i * 7 + i // 3) % (len(palette) - 1)] for i in range(n + 12)]
    if rng.random() < 0.5:
        seq = [palette[1 + rng.randrange(len(palette) - 1)] for _ in seq]
    L = max(W, H)
    bands = []                                                                # neighbours of one colour are one band
    for i in range(-6, n + 6):
        c = seq[(i + 6) % len(seq)]
        if bands and bands[-1][2] == c:
            bands[-1][1] = i + 1
        else:
            bands.append([i, i + 1, c])
    K = 520
    for i, j, c in bands:
        a, b = L * i / n, L * (j + 0.35) / n                                  # each runs on a little under the next, so no seam shows
        if vertical:
            e1 = [warp(a, -0.2 * H + 1.4 * H * k / K) for k in range(K + 1)]
            e2 = [warp(b, -0.2 * H + 1.4 * H * k / K) for k in range(K + 1)]
        else:
            e1 = [warp(-0.2 * W + 1.4 * W * k / K, a) for k in range(K + 1)]
            e2 = [warp(-0.2 * W + 1.4 * W * k / K, b) for k in range(K + 1)]
        doc.add("Bands", Shape(smooth_area(e1, curve2=e2[::-1]), fill=c))
    return doc, _info("marbling", rng.choice(["Paper Marbling Background with Swirling Ink Bands",
                                              "Ebru Style Marbled Paper Texture with Fluid Swirls",
                                              "Abstract Liquid Marble Swirl Background, Marbled Ink Pattern",
                                              "Fluid Art Marble Background with Combed Ink Waves"]),
                      ["marbling", "marble swirl", "ink bands", "fluid art"],
                      ["marble", "marbled paper", "ebru", "liquid", "fluid", "swirl", "abstract", "texture", "wavy",
                       "flowing", "book endpaper", "wrapping paper", "elegant"] + name.lower().split(),
                      palette, palette[0], ["paper marbling", "marble background", "fluid swirl"], "Marbled Paper Swirl Background")


# ================================================================== X4 film leader countdown
LEADER_PALS = [("Sepia", "#D8CFC0", "#2A2622", "#A89F90"), ("Black and White", "#E8E8E8", "#111111", "#B5B5B5"),
               ("Teal", "#0E2A33", "#BDEFF2", "#1F5A66"), ("Dark", "#151515", "#EDEDED", "#3A3A3A"),
               ("Amber", "#2A1A0A", "#FFC97A", "#5A3A14"), ("Red", "#7E1630", "#FFE6D5", "#A82A46")]


def filmleader(rng, W, H, pal):
    name, bg, ink, wedge = rng.choice(LEADER_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    cx, cy, R = W / 2, H / 2, m * 0.4
    a1 = math.tau * rng.uniform(0.15, 0.85)
    pts = [(cx, cy)] + [(cx + R * 3 * math.sin(a1 * t / 40), cy - R * 3 * math.cos(a1 * t / 40)) for t in range(41)]
    doc.add("Sweep", Shape(polygon(pts), fill=wedge))
    lw = S(m * 0.006)
    for r_ in (R, R * 0.86):
        doc.add("Rings", Shape(circle(cx, cy, r_), stroke=ink, width=lw * 2))
    doc.add("Cross", Shape(polygon([(0, cy), (W, cy)], closed=False), stroke=ink, width=lw))
    doc.add("Cross", Shape(polygon([(cx, 0), (cx, H)], closed=False), stroke=ink, width=lw))
    blank = rng.random() < 0.2
    n = None if blank else str(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
    if n:
        _txt(doc, "Number", n, cx, cy, R * (1.05 if len(n) == 1 else 0.8), ink, font=rng.choice(["montserrat_bold", "josefin"]))
    batch = _Batch()
    for _ in range(count(90, 10, 400)):                         # dust and scratches
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if rng.random() < 0.3:
            doc.add("Scratches", Shape(polygon([(x, y), (x + rng.uniform(-5, 5), y + H * rng.uniform(0.05, 0.3))], closed=False),
                                       stroke=mix(bg, ink, 0.45), width=S(m * 0.0015)))
        else:
            batch.add(mix(bg, ink, 0.6), circle(x, y, m * rng.uniform(0.001, 0.004)))
    batch.flush(doc, "Dust")
    if rng.random() < 0.6:                                      # film frame edge with sprocket holes
        doc.add("Frame", Shape(rect(W * 0.07, m * 0.03, W * 0.86, H - m * 0.06), stroke=ink, width=lw * 1.6))
        hole = m * 0.03
        for side in (W * 0.025, W - W * 0.025 - hole * 0.8):
            y = m * 0.02
            while y < H - hole:
                batch.add(ink, rounded_rect(side, y, hole * 0.8, hole, hole * 0.15))
                y += hole * 1.9
        batch.flush(doc, "Sprockets")
    else:
        doc.add("Frame", Shape(rect(W * 0.02, H * 0.03, W * 0.96, H * 0.94), stroke=ink, width=lw * 1.6))
    subj = (f"Vintage Film Leader Countdown Number {n}, Old Movie Intro Screen with Dust and Scratches" if n else
            "Blank Vintage Film Leader Frame, Old Movie Countdown Circle with Copy Space")
    return doc, _info("filmleader", subj, ["film leader", "countdown", "crosshair circle"] + ([f"number {n}"] if n else ["copy space"]),
                      ["cinema", "movie", "film", "retro", "vintage", "old film", "intro", "countdown timer", "projector",
                       "scratches", "grain", "nostalgia", "theater"] + name.lower().replace(" and ", " ").split(),
                      [bg, ink, wedge], bg, ["film leader", "movie countdown", "vintage film"], "Vintage Film Leader Countdown")


# ================================================================== X5 no-signal color bars
def colorbars(rng, W, H, pal):
    tone = rng.choice(["classic", "classic", "pastel", "neon", "muted", "glitch"])
    top = ["#C0C0C0", "#C0C000", "#00C0C0", "#00C000", "#C000C0", "#C00000", "#0000C0"]
    if tone == "pastel":
        top = [mix(c, "#FFFFFF", 0.55) for c in top]
    elif tone == "neon":
        top = ["#F2F2F2", "#FFF200", "#00F0FF", "#39FF14", "#FF2BD6", "#FF2A2A", "#3D5AFE"]
    elif tone == "muted":
        top = [mix(c, "#7A6E5D", 0.35) for c in top]
    doc = Doc(W, H, "#101010")
    m = min(W, H)
    bw = W / 7
    for i, c in enumerate(top):
        doc.add("Bars", Shape(rect(i * bw, 0, bw + 1, H * 0.67), fill=c))
    mid = ["#0000C0", "#131313", "#C000C0", "#131313", "#00C0C0", "#131313", "#C0C0C0"]
    for i, c in enumerate(mid):
        doc.add("Bars", Shape(rect(i * bw, H * 0.67, bw + 1, H * 0.08), fill=c if tone == "classic" or tone == "glitch" else mix(c, top[i], 0.4)))
    for i, c in enumerate(["#00214C", "#FFFFFF", "#32006A", "#131313", "#090909", "#131313", "#1D1D1D", "#131313"]):
        doc.add("Bars", Shape(rect(W * i / 8, H * 0.75, W / 8 + 1, H * 0.25), fill=c))
    if tone == "glitch" or rng.random() < 0.2:                  # torn horizontal slices
        for _ in range(rng.randint(5, 14)):
            y = rng.uniform(0, H)
            hh = H * rng.uniform(0.008, 0.05)
            off = W * rng.uniform(-0.1, 0.1)
            for i in range(-1, 8):
                doc.add("Tear", Shape(rect(i * bw + off, y, bw + 1, hh), fill=rng.choice(top + ["#131313", "#FFFFFF"])))
    word = rng.choice(["NO SIGNAL", "PLEASE STAND BY", "TECHNICAL DIFFICULTIES", "OFF AIR", "WE'LL BE RIGHT BACK", None, None])
    if word:
        cap = min(m * 0.06, W * 0.7 / (len(word) * 0.82))
        bx_w = min(W * 0.9, len(word) * cap * 0.82 + cap * 2)
        doc.add("Box", Shape(rect(W / 2 - bx_w / 2, H * 0.4, bx_w, cap * 2.4), fill=rng.choice(["#000000", "#000000", "#0000C0"])))
        _txt(doc, "Box", word, W / 2, H * 0.4 + cap * 1.2, cap, "#FFFFFF", maxw=bx_w * 0.9)
    subj = (f"TV Test Pattern Color Bars with {word.title()} Message, Retro Broadcast Screen" if word else
            "Retro TV Color Bars Test Pattern Background, Classic Broadcast Calibration Screen")
    if tone == "glitch":
        subj = subj.replace("Retro", "Glitched Retro") if "Retro" in subj else "Glitched " + subj
    return doc, _info("colorbars", subj, ["color bars", "test pattern"] + ([word.lower()] if word else []) + (["glitch"] if tone == "glitch" else []),
                      ["tv", "television", "no signal", "broadcast", "screen", "retro", "vintage", "analog", "rainbow stripes",
                       "error", "technical difficulties", "off air", "calibration", tone],
                      top[:4], "#101010", ["color bars", "tv test pattern", "no signal"], "TV Color Bars Test Pattern")


# ================================================================== X6 Celtic knotwork
CELTIC_PALS = [("Green on Cream", "#F4ECD8", "#2F7A4A", "#1C3B28"), ("Gold on Black", "#0E0E0E", "#D9B45A", "#5A4520"),
               ("White on Green", "#0F4D3A", "#F2F2F2", "#0A2A20"), ("Silver on Navy", "#0E1B3D", "#C9CED8", "#050B1F"),
               ("Red and Gold", "#5A0F18", "#E6C17A", "#2A050A"), ("Teal on Sand", "#EFE3C8", "#1F6F78", "#0E3438"),
               ("Copper", "#1E1A17", "#C77B4A", "#4A2A18")]


def celtic(rng, W, H, pal):
    name, bg, rope, edge = rng.choice(CELTIC_PALS)
    doc = Doc(W, H, bg)
    layout = rng.choice(["band", "panel", "panel", "border"])
    if layout == "band":
        rows = rng.choice([2, 4])
        cols = rows * rng.choice([3, 4]) if W > H else rows * 2
        cell = min(W * 0.86 / cols, H * 0.55 / rows)
    else:
        rows = rng.choice([4, 6, 8])
        cols = max(2, round(rows * W / H / 2) * 2)
        cell = min(W * 0.84 / cols, H * 0.84 / rows)
    x0, y0 = (W - cols * cell) / 2, (H - rows * cell) / 2
    wdt = cell * rng.uniform(0.3, 0.4)
    ew = wdt * rng.uniform(1.35, 1.6)

    def strand(pts, layer, smooth=False):
        p = smooth_open(pts) if smooth else polygon(pts, closed=False)
        doc.add(layer, Shape(p, stroke=edge, width=ew, cap="butt"))
        doc.add(layer, Shape(p, stroke=rope, width=wdt, cap="round"))
    under, over = [], []
    for i in range(cols):                                       # a plait: every cell crossed twice, alternately over
        for j in range(rows):
            cx, cy = x0 + (i + 0.5) * cell, y0 + (j + 0.5) * cell
            h = cell * 0.5
            s1 = [(cx - h, cy - h), (cx + h, cy + h)]
            s2 = [(cx - h, cy + h), (cx + h, cy - h)]
            (under if (i + j) % 2 else over).append(s1)
            (over if (i + j) % 2 else under).append(s2)
    for s in under:
        strand(s, "Under")
    for s in over:
        strand(s, "Over")
    for i in range(0, cols, 2):                                 # turns at the edges join the strands
        cxp = x0 + (i + 1) * cell
        for yy, sgn in ((y0, -1), (y0 + rows * cell, 1)):
            pts = [(cxp - cell * math.cos(t * math.pi / 16), yy + sgn * cell * 0.5 * math.sin(t * math.pi / 16)) for t in range(17)]
            strand(pts, "Turns", True)
    for j in range(0, rows, 2):
        cyp = y0 + (j + 1) * cell
        for xx, sgn in ((x0, -1), (x0 + cols * cell, 1)):
            pts = [(xx + sgn * cell * 0.5 * math.sin(t * math.pi / 16), cyp - cell * math.cos(t * math.pi / 16)) for t in range(17)]
            strand(pts, "Turns", True)
    if layout == "border":                                      # a frame round the knot
        pad = cell * 0.9
        doc.add("Frame", Shape(rect(x0 - pad, y0 - pad, cols * cell + 2 * pad, rows * cell + 2 * pad), stroke=rope, width=wdt * 0.35))
    subj = {"band": rng.choice(["Celtic Knot Band, Interlaced Plait Ornament", "Celtic Braided Knotwork Border Strip"]),
            "panel": rng.choice(["Celtic Knotwork Panel with Interwoven Plait Pattern", "Interlaced Celtic Knot Ornament Background"]),
            "border": "Framed Celtic Knotwork Panel, Traditional Interlace Ornament"}[layout]
    return doc, _info("celtic", subj, ["celtic knot", "knotwork", "interlace", "plait"],
                      ["celtic", "irish", "scottish", "st patricks day", "ornament", "braid", "woven", "medieval", "traditional",
                       "decorative", "border", "pattern", "heritage"] + name.lower().replace(" on ", " ").replace(" and ", " ").split(),
                      [bg, rope, edge], bg, ["celtic knot", "knotwork", "interlace"], "Celtic Knotwork Ornament")


# ================================================================== X7 Penrose tiling
PENROSE_PALS = [("Coral Cream", "#1B1B2F", "#E43F5A", "#F7D9AA", "#1B1B2F"), ("Blue Gold", "#F5F1E8", "#2E86AB", "#F6AE2D", "#33312E"),
                ("Teal Navy", "#0B132B", "#3A506B", "#5BC0BE", "#0B132B"), ("Terracotta", "#F4E9DC", "#C8553D", "#F2D0A4", "#3A2E28"),
                ("Monochrome", "#FFFFFF", "#222222", "#EDEDED", "#888888"), ("Mint Pink", "#FFFFFF", "#9ED9C6", "#F7B2BD", "#2D3047"),
                ("Navy Gold", "#0E1B3D", "#1F3A6B", "#D9B45A", "#0E1B3D"), ("Forest", "#F2EFE6", "#2F5D50", "#A3C4A0", "#1E2E28")]


def penrose(rng, W, H, pal):
    name, bg, ca, cb, edge = rng.choice(PENROSE_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    phi = (1 + 5 ** 0.5) / 2
    cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
    R = math.hypot(max(cx, W - cx), max(cy, H - cy)) * 1.05
    tris = []
    for i in range(10):
        b = complex(cx, cy) + R * cmath.exp(1j * (2 * i - 1) * math.pi / 10)
        c = complex(cx, cy) + R * cmath.exp(1j * (2 * i + 1) * math.pi / 10)
        if i % 2 == 0:
            b, c = c, b
        tris.append((0, complex(cx, cy), b, c))
    tile = m * rng.uniform(0.05, 0.1)
    while abs(tris[0][2] - tris[0][1]) > tile:
        out = []
        for col, A, B, C in tris:
            if col == 0:
                P = A + (B - A) / phi
                out += [(0, C, P, B), (1, P, C, A)]
            else:
                Q = B + (A - B) / phi
                Rr = B + (C - B) / phi
                out += [(1, Rr, C, A), (1, Q, Rr, B), (0, Rr, Q, A)]
        tris = [t for t in out if min(z.real for z in t[1:]) < W and max(z.real for z in t[1:]) > 0
                and min(z.imag for z in t[1:]) < H and max(z.imag for z in t[1:]) > 0]
    batch = _Batch()
    for col, A, B, C in tris:
        batch.add(ca if col == 0 else cb, polygon([(A.real, A.imag), (B.real, B.imag), (C.real, C.imag)]))
    batch.flush(doc, "Tiles")
    lines = Path()
    for col, A, B, C in tris:                                   # rhombus outlines only (not the triangle seams)
        lines.extend(polygon([(C.real, C.imag), (A.real, A.imag), (B.real, B.imag)], closed=False))
    doc.add("Edges", Shape(lines, stroke=edge, width=S(m * rng.uniform(0.002, 0.004))))
    return doc, _info("penrose", rng.choice(["Penrose Tiling Pattern with Kite and Rhombus Tiles, Aperiodic Geometric Background",
                                             "Aperiodic Penrose Rhombus Tiling, Fivefold Symmetry Geometric Pattern",
                                             "Geometric Quasicrystal Penrose Tile Background"]),
                      ["penrose tiling", "rhombus tiles", "fivefold symmetry"],
                      ["geometric", "mosaic", "tiles", "aperiodic", "quasicrystal", "math", "mathematics", "pattern", "star",
                       "floor tiles", "modern", "abstract"] + name.lower().split(),
                      [bg, ca, cb], bg, ["penrose tiling", "geometric pattern", "rhombus tiles"], "Penrose Tiling Pattern")


# ================================================================== X8 substrate cracks
SUBSTRATE_PALS = [("Paper", "#F2EEE3", "#2B2B2B", "#C9B27C"), ("Blueprint", "#0D2A4A", "#DCEBFF", "#3B6EA8"),
                  ("Black Gold", "#0B0B0B", "#D9B45A", "#3A2E14"), ("Concrete", "#D6D3CC", "#3C3C3C", "#A8A39A"),
                  ("Terracotta", "#E9D2B8", "#5A2E1C", "#C98A5E"), ("Mint", "#E8F3EE", "#1E4D3F", "#9CCBB6")]


def substrate(rng, W, H, pal):
    name, bg, ink, tint = rng.choice(SUBSTRATE_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    G = 360
    cs = max(W, H) / G
    grid = {}
    angle_set = rng.random() < 0.5                              # straight-line city grid vs any angle
    base = rng.uniform(0, math.pi / 2)
    cracks = [(rng.uniform(0, W), rng.uniform(0, H), base + rng.choice([0, math.pi / 2]) if angle_set else rng.uniform(0, math.tau))
              for _ in range(rng.randint(3, 8))]
    segs = []
    step = cs * 0.7
    limit = count(220, 40, 600)
    it = 0
    while cracks and it < limit:
        x, y, a = cracks.pop(0)
        it += 1
        pts = [(x, y)]
        for k in range(4000):
            x += step * math.cos(a)
            y += step * math.sin(a)
            key = (int(x / cs), int(y / cs))
            if not (0 < x < W and 0 < y < H):
                break
            if grid.get(key, it) != it and k > 2:
                break
            grid[key] = it
            pts.append((x, y))
        if len(pts) > 3:
            segs.append(pts)
            for _ in range(2):                                   # new cracks branch off at right angles
                p = pts[rng.randrange(len(pts))]
                cracks.append((p[0], p[1], a + rng.choice([-1, 1]) * math.pi / 2 + (0 if angle_set else rng.uniform(-0.08, 0.08))))
    wash = Path()
    lines = Path()
    for pts in segs:
        wash.extend(polygon([(px + m * 0.004, py + m * 0.004) for px, py in pts], closed=False))
        lines.extend(polygon([pts[0], pts[-1]], closed=False))
    doc.add("Wash", Shape(wash, stroke=mix(bg, tint, 0.35), width=S(m * 0.008)))
    doc.add("Cracks", Shape(lines, stroke=ink, width=S(m * rng.uniform(0.001, 0.0025))))
    subj = rng.choice(["Abstract Line Network of Branching Cracks, Minimal Geometric Background",
                       "Minimal Crack Pattern Background with Straight Branching Lines",
                       "Generative Line Art Background, Branching Fissures Like a City Map"])
    if name == "Blueprint":
        subj = "Blueprint Style Line Network Background with Branching Straight Lines"
    return doc, _info("substrate", subj, ["branching lines", "cracks", "line network"],
                      ["abstract", "minimal", "geometric", "line art", "generative", "architecture", "city plan", "texture",
                       "modern", "structure", "fracture"] + name.lower().split(),
                      [bg, ink, tint], bg, ["line network", "abstract lines", "minimal background"], "Branching Line Network Background")


# ================================================================== X9 fractals
FRACTAL_PALS = [("Gold on Navy", "#0E1A2B", "#F2C14E"), ("Navy on Cream", "#F4F1EA", "#1F3A5F"), ("Cyan on Black", "#111111", "#7FDBFF"),
                ("Pink on Purple", "#2A1240", "#FF8FC7"), ("Black on White", "#FFFFFF", "#111111"), ("Green on Black", "#0A0F0A", "#5CFF9D"),
                ("Coral on Sand", "#F4E9DC", "#D9534F")]


def fractal(rng, W, H, pal):
    name, bg, ink = rng.choice(FRACTAL_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    kind = rng.choice(["hilbert", "sierpinski", "carpet", "apollonian", "tree"])
    if kind == "hilbert":
        n = rng.choice([5, 6])
        N = 2 ** n

        def d2xy(t):
            x = y = 0
            s = 1
            while s < N:
                rx = 1 & (t // 2)
                ry = 1 & (t ^ rx)
                if ry == 0:
                    if rx == 1:
                        x, y = s - 1 - x, s - 1 - y
                    x, y = y, x
                x += s * rx
                y += s * ry
                t //= 4
                s *= 2
            return x, y
        side = m * 0.85
        pts = [(W / 2 - side / 2 + (x + 0.5) * side / N, H / 2 - side / 2 + (y + 0.5) * side / N) for x, y in (d2xy(t) for t in range(N * N))]
        doc.add("Curve", Shape(polygon(pts, closed=False), stroke=mix(bg, ink, 0.25), width=side / N * 0.6, join="miter", cap="square"))
        doc.add("Curve", Shape(polygon(pts, closed=False), stroke=ink, width=side / N * 0.2, join="miter", cap="square"))
        subj, motif = "Hilbert Space Filling Curve, Fractal Maze Line Pattern", "hilbert curve"
    elif kind == "sierpinski":
        batch = _Batch()

        def tri(a, b, c, k):
            if k == 0:
                batch.add(ink, polygon([a, b, c]))
                return
            ab, bc, ca = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2), ((c[0] + a[0]) / 2, (c[1] + a[1]) / 2)
            tri(a, ab, ca, k - 1)
            tri(ab, b, bc, k - 1)
            tri(ca, bc, c, k - 1)
        s = m * 0.88
        top = (H - s * 0.866) / 2
        tri((W / 2, top), (W / 2 + s / 2, top + s * 0.866), (W / 2 - s / 2, top + s * 0.866), rng.choice([5, 6, 7]))
        batch.flush(doc, "Triangles")
        subj, motif = "Sierpinski Triangle Fractal, Self Similar Geometric Design", "sierpinski triangle"
    elif kind == "carpet":
        batch = _Batch()
        s = m * 0.84
        x0, y0 = (W - s) / 2, (H - s) / 2
        batch.add(ink, rect(x0, y0, s, s))
        batch.flush(doc, "Square")

        def holes(x, y, sz, k):
            t = sz / 3
            batch.add(bg, rect(x + t, y + t, t, t))
            if k > 1:
                for i in range(3):
                    for j in range(3):
                        if i != 1 or j != 1:
                            holes(x + i * t, y + j * t, t, k - 1)
        holes(x0, y0, s, 4)
        batch.flush(doc, "Holes")
        subj, motif = "Sierpinski Carpet Fractal Square Pattern", "sierpinski carpet"
    elif kind == "apollonian":
        R = m * 0.45
        cx, cy = W / 2, H / 2
        lw = S(m * 0.003)
        lines = Path()
        lines.extend(circle(cx, cy, R))

        def soddy(c1, c2, c3, depth):
            if depth == 0:
                return
            k1, k2, k3 = c1[2], c2[2], c3[2]
            k4 = k1 + k2 + k3 + 2 * math.sqrt(abs(k1 * k2 + k2 * k3 + k3 * k1))
            z1, z2, z3 = complex(c1[0], c1[1]), complex(c2[0], c2[1]), complex(c3[0], c3[1])
            z4 = (z1 * k1 + z2 * k2 + z3 * k3 + 2 * cmath.sqrt(k1 * k2 * z1 * z2 + k2 * k3 * z2 * z3 + k3 * k1 * z3 * z1)) / k4
            r4 = 1 / k4
            if r4 < m * 0.004:
                return
            lines.extend(circle(z4.real, z4.imag, r4))
            c4 = (z4.real, z4.imag, k4)
            soddy(c1, c2, c4, depth - 1)
            soddy(c2, c3, c4, depth - 1)
            soddy(c1, c3, c4, depth - 1)
        r = R / 2
        cA, cB, cO = (cx - r, cy, 1 / r), (cx + r, cy, 1 / r), (cx, cy, -1 / R)
        lines.extend(circle(cA[0], cA[1], r))
        lines.extend(circle(cB[0], cB[1], r))
        for sgn in (1, -1):
            r3 = R / 3
            c3 = (cx, cy + sgn * 2 * R / 3, 1 / r3)
            lines.extend(circle(c3[0], c3[1], r3))
            soddy(cA, cB, c3, 6)
            soddy(cA, cO, c3, 6)
            soddy(cB, cO, c3, 6)
        doc.add("Circles", Shape(lines, stroke=ink, width=lw))
        subj, motif = "Apollonian Gasket Fractal of Nested Tangent Circles", "apollonian gasket"
    else:                                                       # a fractal tree
        lines = {}
        depth = rng.choice([9, 10, 11])
        spread = rng.uniform(0.35, 0.55)
        shrink = rng.uniform(0.68, 0.76)

        def branch(x, y, a, ln, d):
            if d == 0:
                return
            x2, y2 = x + ln * math.cos(a), y + ln * math.sin(a)
            lines.setdefault(d, Path()).extend(polygon([(x, y), (x2, y2)], closed=False))
            branch(x2, y2, a - spread, ln * shrink, d - 1)
            branch(x2, y2, a + spread, ln * shrink, d - 1)
        branch(W / 2, H * 0.95, -math.pi / 2, m * 0.24, depth)
        for d, p in sorted(lines.items(), reverse=True):
            doc.add("Branches", Shape(p, stroke=mix(bg, ink, 0.5 + 0.5 * d / depth), width=S(m * 0.0025) * (1 + d * 0.5)))
        subj, motif = "Fractal Tree of Branching Lines, Recursive Geometric Design", "fractal tree"
    return doc, _info("fractal", subj, ["fractal", motif, "recursion"],
                      ["geometric", "math", "mathematics", "self similar", "pattern", "science", "geometry", "abstract",
                       "minimal", "line art", "education"] + name.lower().replace(" on ", " ").split(),
                      [bg, ink], bg, ["fractal", motif, "geometric"], subj.split(",")[0])


# ================================================================== X10 moire
MOIRE_PALS = [("Black and White", "#FFFFFF", "#111111", "#111111"), ("Neon", "#0B0B1A", "#FF3DD6", "#3FD0FF"),
              ("Red and Navy", "#F4E9D8", "#C0392B", "#1F3A5F"), ("Gold on Black", "#0A0A0A", "#D9B45A", "#D9B45A"),
              ("Mint and Coral", "#FFFFFF", "#2EC4B6", "#FF6B6B"), ("Purple", "#F3EEFF", "#5B2A86", "#5B2A86")]


def moire(rng, W, H, pal):
    name, bg, a, b = rng.choice(MOIRE_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    kind = rng.choice(["rings", "rings", "lines", "spiral"])
    step = m * rng.uniform(0.01, 0.016)
    lw = step * rng.uniform(0.35, 0.5)
    if kind == "rings":
        d = m * rng.uniform(0.06, 0.2)
        ang = rng.uniform(0, math.pi)
        for k, (cx, cy, col) in enumerate(((W / 2 - d * math.cos(ang), H / 2 - d * math.sin(ang), a),
                                           (W / 2 + d * math.cos(ang), H / 2 + d * math.sin(ang), b))):
            p = Path()
            r = step
            while r < max(W, H) * 0.9:
                p.extend(circle(cx, cy, r))
                r += step
            doc.add(f"Rings{k}", Shape(p, stroke=col, width=lw))
        motif = "concentric circles"
    elif kind == "lines":
        twist = rng.uniform(3, 9) * math.pi / 180
        for k, (ang, col) in enumerate(((0, a), (twist, b))):
            p = Path()
            L = math.hypot(W, H)
            n = int(L / step)
            for i in range(-n // 2 - 2, n // 2 + 2):
                off = i * step
                c, s = math.cos(ang), math.sin(ang)
                cx, cy = W / 2 - s * off, H / 2 + c * off
                p.extend(polygon([(cx - c * L, cy - s * L), (cx + c * L, cy + s * L)], closed=False))
            doc.add(f"Lines{k}", Shape(p, stroke=col, width=lw, cap="butt"))
        motif = "parallel lines"
    else:
        for k, (dx, col) in enumerate(((-m * 0.05, a), (m * 0.05, b))):
            pts = []
            t = 0
            while True:
                r = step * t / math.tau
                if r > max(W, H) * 0.9:
                    break
                pts.append((W / 2 + dx + r * math.cos(t), H / 2 + r * math.sin(t)))
                t += 0.06
            doc.add(f"Spiral{k}", Shape(polygon(pts, closed=False), stroke=col, width=lw))
        motif = "spirals"
    return doc, _info("moire", rng.choice(["Moire Interference Pattern Background, Op Art Optical Illusion",
                                           f"Op Art Moire Effect from Overlapping {motif.title()}",
                                           "Hypnotic Optical Illusion Background with Moire Interference"]),
                      ["moire", "interference pattern", motif],
                      ["op art", "optical illusion", "hypnotic", "psychedelic", "abstract", "lines", "geometric", "vibration",
                       "retro", "pattern", "trippy"] + name.lower().replace(" and ", " ").replace(" on ", " ").split(),
                      [bg, a, b], bg, ["moire", "op art", "optical illusion"], "Moire Op Art Pattern")


# ================================================================== X11 harmonograph
HARMO_PALS = [("Cyan Pink", "#070B1A", "#3FD0FF", "#FF3DD6"), ("Navy Red", "#F7F3EA", "#1F3A5F", "#C0392B"),
              ("Gold Mint", "#0A0A0A", "#FFD166", "#06D6A0"), ("Purple Orange", "#140A2A", "#B04DFF", "#FF9F45"),
              ("Ink", "#FFFFFF", "#111111", "#6B6B6B"), ("Rose Gold", "#1A1214", "#F2B5A0", "#D9B45A"),
              ("Ocean", "#04293A", "#64CCC5", "#DAFFFB")]


def harmonograph(rng, W, H, pal):
    name, bg, c1, c2 = rng.choice(HARMO_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    kind = rng.choice(["harmonograph", "harmonograph", "lissajous", "rose"])
    pts = []
    if kind == "harmonograph":
        f = [rng.choice([1, 2, 3]) + rng.uniform(-0.012, 0.012) for _ in range(4)]
        p = [rng.uniform(0, math.pi) for _ in range(4)]
        dmp = rng.uniform(0.0015, 0.004)
        for i in range(10000):
            t = i * 0.05
            e = math.exp(-dmp * t)
            pts.append(((math.sin(t * f[0] + p[0]) + math.sin(t * f[1] + p[1])) * e,
                        (math.sin(t * f[2] + p[2]) + math.sin(t * f[3] + p[3])) * e))
    elif kind == "lissajous":
        a, b = rng.choice([(3, 2), (5, 4), (5, 6), (7, 6), (3, 4), (9, 8)])
        d = rng.uniform(0, math.pi)
        for i in range(6000):
            t = i / 6000 * math.tau
            pts.append((math.sin(a * t + d) * 2, math.sin(b * t) * 2))
    else:
        k = rng.choice([5 / 3, 7 / 4, 4 / 7, 7 / 3, 5 / 4, 8 / 5])
        for i in range(8000):
            t = i / 8000 * math.tau * 12
            r = math.cos(k * t) * 2
            pts.append((r * math.cos(t), r * math.sin(t)))
    sc = m * 0.21 * (1 if kind == "harmonograph" else 0.95)
    pts = [(W / 2 + x * sc, H / 2 + y * sc) for x, y in pts]
    chunks = 30
    n = max(2, len(pts) // chunks)
    lw = S(m * rng.uniform(0.0009, 0.0018)) * (1 if kind == "harmonograph" else 3)   # single curves need a bolder line
    for k in range(chunks):
        seg = pts[k * n:(k + 1) * n + 1]
        if len(seg) > 1:
            doc.add("Lines", Shape(polygon(seg, closed=False), stroke=mix(c1, c2, k / chunks), width=lw))
    subj = {"harmonograph": rng.choice(["Harmonograph Line Drawing, Decaying Pendulum Curves in Fine Lines",
                                        "Spirograph Like Harmonograph Swirl of Fine Glowing Lines"]),
            "lissajous": "Lissajous Curve Line Art, Oscilloscope Style Wave Figure",
            "rose": "Mathematical Rose Curve Line Art with Fine Petal Loops"}[kind]
    return doc, _info("harmonograph", subj, [kind, "fine lines", "curves"],
                      ["line art", "abstract", "math", "geometric", "swirl", "pendulum", "spirograph", "wave", "elegant",
                       "minimal", "science", "pattern"] + name.lower().split(),
                      [bg, c1, c2], bg, [kind, "line art", "abstract curves"], subj.split(",")[0])


# ================================================================== X12 inkblot
INKBLOT_PALS = [("Black", "#F5F1E8", ["#111111"]), ("Purple", "#FFFFFF", ["#2E1A47"]), ("Red", "#F2E9E4", ["#C0392B"]),
                ("Navy", "#F4F1EA", ["#1F3A5F"]), ("Two Tone", "#FFF8F0", ["#111111", "#D9534F"]),
                ("Watercolor Blue", "#FFFFFF", ["#2E86AB", "#7FB8D8"]), ("Gold on Black", "#0E0E0E", ["#D9B45A"])]


def inkblot(rng, W, H, pal):
    name, bg, inks = rng.choice(INKBLOT_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    cx, cy = W / 2, H / 2
    for layer, ink in enumerate(inks):
        blobs = []
        for _ in range(rng.randint(6, 11) if layer == 0 else rng.randint(3, 6)):
            bx = abs(rng.gauss(0, 0.13)) * W * (1 if layer == 0 else 0.7)
            by = rng.uniform(-0.3, 0.3) * H
            r = m * rng.uniform(0.05, 0.17) * (1 if layer == 0 else 0.6)
            n = 28
            pts = []
            lobes = rng.randint(2, 5)
            ph = rng.uniform(0, 6)
            for i in range(n):
                a = i * math.tau / n
                rr = r * (0.75 + 0.35 * rng.random()) * (1 + 0.35 * max(0, math.sin(a * lobes + ph)) ** 3)
                pts.append((bx + rr * math.cos(a), by + rr * math.sin(a) * 0.9))
            blobs.append(pts)
        if layer == 0:                                          # a spine along the fold ties the halves together
            sp = []
            for i in range(14):
                yy = -0.32 * H + 0.64 * H * i / 13
                sp.append((m * rng.uniform(0.01, 0.04), yy))
            blobs.append([(x, y) for x, y in sp] + [(-x, y) for x, y in sp[::-1]])
        for pts in blobs:
            for sgn in (1, -1):
                doc.add(f"Ink{layer}", Shape(smooth_closed([(cx + sgn * x, cy + y) for x, y in pts], 1.0), fill=ink))
        batch = _Batch()
        for _ in range(count(30, 5, 120)):
            x, y = abs(rng.gauss(0, 0.2)) * W, rng.uniform(-0.42, 0.42) * H
            r = m * rng.uniform(0.003, 0.012)
            for sgn in (1, -1):
                batch.add(ink, circle(cx + sgn * x, cy + y, r))
        batch.flush(doc, f"Spatter{layer}")
    return doc, _info("inkblot", rng.choice(["Symmetrical Inkblot Test Style Abstract Ink Shape",
                                             "Mirror Symmetry Ink Blot, Abstract Psychology Test Style Art",
                                             "Abstract Symmetrical Ink Splash Shape on a Plain Backdrop"]),
                      ["inkblot", "ink splash", "mirror symmetry"],
                      ["psychology", "abstract", "symmetry", "ink", "blot", "splash", "mind", "test", "perception",
                       "imagination", "art", "silhouette"] + name.lower().split(),
                      [bg] + inks, bg, ["inkblot", "ink blot test", "symmetrical ink"], "Symmetrical Inkblot")


# ================================================================== X13 digital rain
RAIN_PALS = [("Green", "#020A04", "#D9FFE6", "#00FF66"), ("Purple", "#05030F", "#FFE6FF", "#B04DFF"),
             ("Blue", "#020814", "#E6F7FF", "#2E9BFF"), ("Amber", "#0A0602", "#FFF1D6", "#FFB000"),
             ("Red", "#0F0204", "#FFE0E4", "#FF2E4D"), ("Cyan", "#02100F", "#E0FFFD", "#18E0D0"),
             ("Gold", "#0A0802", "#FFF6D6", "#E8C15A")]


def coderain(rng, W, H, pal):
    name, bg, head, tail = rng.choice(RAIN_PALS)
    doc = Doc(W, H, bg)
    m = min(W, H)
    c = m * rng.uniform(0.016, 0.026)
    cols = int(W / (c * 1.4))
    glyph_kind = rng.choice(["specks", "digits"])
    glyphs = [[[rng.random() < 0.5 for _ in range(4)] for _ in range(6)] for _ in range(48)]
    shades = 7
    batch = _Batch()
    digits = []
    for k in range(cols):
        if rng.random() < 0.12:
            continue
        x = k * c * 1.4 + c * 0.2
        length = rng.randint(6, 40)
        y_head = rng.uniform(0.1, 1.3) * H
        for j in range(length):
            y = y_head - j * c * 1.5
            if y < -c * 2 or y > H:
                continue
            level = 0 if j == 0 else min(shades, 1 + int(j / length * shades))
            col = head if level == 0 else mix(bg, tail, max(0.1, 1 - (level - 1) / shades))
            if glyph_kind == "digits":
                digits.append((rng.choice("0123456789"), x + c * 0.5, y + c * 0.75, col))
                continue
            g = glyphs[rng.randrange(len(glyphs))]
            px = c / 4
            for r_, row in enumerate(g):
                for q, bit in enumerate(row):
                    if bit:
                        batch.add(col, rect(x + q * px, y + r_ * px, px * 0.85, px * 0.85))
    batch.flush(doc, "Rain")
    for ch, x, y, col in digits:
        _txt(doc, "Rain", ch, x, y, c * 0.9, col, font="montserrat")
    return doc, _info("coderain", rng.choice(["Falling Digital Code Rain Background, Streams of Glowing Characters",
                                              "Digital Rain of Data Characters on Dark Background, Cyber Code Streams",
                                              "Hacker Style Falling Code Background with Glowing Data Columns"]),
                      ["digital rain", "falling code", "data streams"],
                      ["code", "data", "hacker", "cyber", "binary", "programming", "technology", "digital", "computer",
                       "cyberspace", "futuristic", "dark", "glow", "screen"] + [name.lower()],
                      [bg, tail, head], bg, ["digital rain", "falling code", "data stream"], "Digital Code Rain Background")


# ------------------------------------------------------------------ registration (by category module)
GEOMETRIC_STYLES = {"guilloche": "Guilloche spirograph rosettes (banknote / certificate)",
                    "celtic": "Celtic knotwork plait",
                    "penrose": "Penrose tiling",
                    "fractal": "Fractals (Hilbert, Sierpinski, Apollonian, tree)",
                    "moire": "Moire op-art interference",
                    "harmonograph": "Harmonograph / Lissajous line curves"}
GEOMETRIC = {"guilloche": guilloche, "celtic": celtic, "penrose": penrose, "fractal": fractal, "moire": moire,
             "harmonograph": harmonograph}
MODERN_STYLES = {"marbling": "Paper marbling swirls", "substrate": "Branching crack lines (substrate)",
                 "inkblot": "Symmetrical inkblot"}
MODERN = {"marbling": marbling, "substrate": substrate, "inkblot": inkblot}
RETRO_STYLES = {"splitflap": "Split-flap departure board", "filmleader": "Film leader countdown",
                "colorbars": "TV color bars / no signal"}
RETRO = {"splitflap": splitflap, "filmleader": filmleader, "colorbars": colorbars}
TECH_STYLES = {"coderain": "Digital code rain"}
TECH = {"coderain": coderain}
