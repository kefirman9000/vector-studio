"""Print and screen colour effects (general techniques, no one artist's compositions):
  cmy_dots      - cyan, magenta and yellow dot screens laid slightly out of register; dot size follows waves, rings or a fade,
                  and the colours mix where dots overlap (or red, green and blue light on black)
  rgb_split     - op-art (rings, wavy stripes, sunburst, chevrons) printed three times, each colour shifted: chromatic aberration
  glitch_bands  - stacked glitch bars: stepped pixel spectrum gradients, fine stripes, checks and pixel noise, shifted sideways
Overlaps are exact vector regions (no transparency)."""
import math

from .core import Doc, Shape, rect
from .refs7 import _info
from .retro3d import _blend
from .overprint import _regions, _to_path, _union, _polys, _dot_ring, SC

PROCESS = ("CMY", "multiply", ["#FFFFFF", "#FBF8F2"], ["#00AEEF", "#EC008C", "#FFE600"])
LIGHT = ("RGB", "screen", ["#000000", "#07070A"], ["#FF1E1E", "#1EFF3C", "#1E50FF"])
ANAGLYPH = ("Red and Cyan", "multiply", ["#FFFFFF", "#F6F4EF"], ["#FF2A3A", "#00B4F0"])
ANA_DARK = ("Red and Cyan", "screen", ["#06060A"], ["#FF2A3A", "#00E5FF"])

SPECTRA = {
    "spectrum": ["#05050A", "#1A1AD8", "#0090FF", "#2EE6FF", "#FFFFFF", "#FFE84A", "#FF9A1A", "#FF2E2E", "#7A0A2E", "#05050A"],
    "ice": ["#05050A", "#14205E", "#1C5BFF", "#38C8FF", "#BFF6FF", "#FFFFFF"],
    "fire": ["#05050A", "#4A0A28", "#C2123C", "#FF5A1E", "#FFB21E", "#FFF2A6", "#FFFFFF"],
    "holo": ["#2A2A4A", "#6A5AFF", "#3FD6FF", "#7DFFC8", "#FFF07A", "#FF8AD8", "#9A6AFF", "#2A2A4A"],
    "candy": ["#FFFFFF", "#FFD1F0", "#FF5AC8", "#8A3AFF", "#2A8AFF", "#7AF0FF", "#FFFFFF"],
}


def _hex(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def _ramp(stops, n):
    out = []
    for k in range(n):
        t = k / max(1, n - 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        f = t - i
        a, b = _hex(stops[i]), _hex(stops[i + 1])
        out.append("#%02X%02X%02X" % tuple(int(round(a[j] + (b[j] - a[j]) * f)) for j in range(3)))
    return out


def _draw(doc, W, H, plates, inks, bg, mode):
    doc.layer("Ink")
    for m, R in sorted(_regions(W, H, plates).items()):
        if m:
            doc.add("Ink", Shape(_to_path(R), fill=_blend(bg, inks, m, mode)))


def _scheme(rng, allow_two=True):
    s = rng.choice([PROCESS, PROCESS, LIGHT, LIGHT] + ([ANAGLYPH, ANA_DARK] if allow_two else []))
    name, mode, bgs, inks = s
    return name, mode, rng.choice(bgs), inks


# ---------------------------------------------------------------- CMY dots
def cmy_dots(rng, W, H, pal=None):
    name, mode, bg, inks = _scheme(rng, allow_two=False)
    sp = min(W, H) / rng.choice([14, 18, 22, 28])
    field = rng.choice(["even", "wave", "rings", "fade", "diagonal"])
    cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
    lam = min(W, H) * rng.uniform(0.35, 0.6)
    gang = rng.uniform(0, math.pi)
    big = rng.uniform(0.6, 0.85)

    def size(x, y):
        if field == "even":
            return big
        if field == "wave":
            return 0.25 + 0.75 * (0.5 + 0.5 * math.sin((x * math.cos(gang) + y * math.sin(gang)) / lam * 2 * math.pi))
        if field == "rings":
            return 0.2 + 0.8 * (0.5 + 0.5 * math.cos(math.hypot(x - cx, y - cy) / lam * 2 * math.pi))
        if field == "fade":
            return 0.08 + 0.95 * min(1, math.hypot(x - cx, y - cy) / math.hypot(W, H) * 1.6)
        return 0.1 + 0.9 * ((x / W + y / H) / 2)
    # each ink's screen shifted a fraction of a cell: out of register, so the three colours sit side by side and overlap
    shifts = [(0.0, 0.0), (rng.uniform(0.22, 0.4), rng.uniform(-0.1, 0.25)), (rng.uniform(-0.1, 0.2), rng.uniform(0.25, 0.42))]
    hexgrid = rng.random() < 0.5
    plates = []
    for i in range(3):
        dx, dy = shifts[i]
        dots = []
        nr = int(H / (sp * (0.866 if hexgrid else 1))) + 3
        for j in range(-1, nr):
            yy = (j + dy) * sp * (0.866 if hexgrid else 1)
            off = 0.5 if hexgrid and j % 2 else 0.0
            for k in range(-1, int(W / sp) + 3):
                xx = (k + dx + off) * sp
                r = sp * 0.5 * size(xx, yy) * 0.92
                if r > sp * 0.05:
                    dots.append(_dot_ring(xx, yy, r, 24))
        plates.append(_union(dots))
    doc = Doc(W, H, bg)
    _draw(doc, W, H, plates, inks, bg, mode)
    fname = {"even": "", "wave": "Wavy ", "rings": "Ripple ", "fade": "Fading ", "diagonal": "Gradient "}[field]
    title = (f"{fname}{name} Halftone Dot Pattern, Overlapping {'Cyan Magenta Yellow' if name == 'CMY' else 'Red Green Blue'} Dots Out of Register "
             f"with Mixed Colors, Pop Art Print Background")
    return doc, _info("cmy_dots", f"{name} Halftone Dots", title, [f"{name} Halftone Dots", "Overlapping Color Dots", "Halftone Dot Background"],
                      f"Three dot screens in {name} colours, shifted so the dots overlap and mix.",
                      ["halftone", "dots", "cmyk", "cmy", "rgb", "pop art", "print", "overprint", "misregistration", "pattern", "background",
                       "retro", "comic", "colorful", "abstract", "texture"], inks, bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- RGB / CMY split
def _art(rng, W, H):
    kind = rng.choice(["rings", "waves", "sunburst", "chevrons", "rings"])
    cx, cy = W * rng.uniform(0.35, 0.65), H * rng.uniform(0.35, 0.65)
    D = math.hypot(W, H)
    rings = []
    if kind == "rings":
        w = min(W, H) / rng.choice([16, 20, 26])
        r = w * rng.uniform(0.6, 1.4)
        while r < D:
            rings += [[(cx + (r + w) * math.cos(t * 2 * math.pi / 160), cy + (r + w) * math.sin(t * 2 * math.pi / 160)) for t in range(160)], None,
                      [(cx + r * math.cos(t * 2 * math.pi / 160), cy + r * math.sin(t * 2 * math.pi / 160)) for t in range(160)][::-1]]
            r += 2 * w
        return kind, rings
    if kind == "sunburst":
        n = rng.choice([24, 32, 40])
        a0 = rng.uniform(0, 1)
        for k in range(0, n, 1):
            if k % 2:
                continue
            a, b = (k + a0) * 2 * math.pi / n, (k + 1 + a0) * 2 * math.pi / n
            rings.append([(cx, cy), (cx + D * math.cos(a), cy + D * math.sin(a)), (cx + D * math.cos(b), cy + D * math.sin(b))])
        return kind, rings
    w = min(W, H) / rng.choice([18, 24, 30])
    amp = w * rng.uniform(0.8, 2.6)
    lam = W / rng.choice([2, 3, 4, 5])
    y = -amp * 2
    while y < H + amp * 2:
        top, bot = [], []
        for k in range(181):
            x = -W * 0.05 + W * 1.1 * k / 180
            if kind == "waves":
                off = amp * math.sin(x / lam * 2 * math.pi)
            else:                                            # chevrons: zigzag
                ph = (x / lam) % 1
                off = amp * (4 * ph - 1 if ph < 0.5 else 3 - 4 * ph)
            top.append((x, y + off))
            bot.append((x, y + off + w))
        rings.append(top + bot[::-1])
        y += 2 * w
    return kind, rings


def rgb_split(rng, W, H, pal=None):
    name, mode, bg, inks = _scheme(rng)
    kind, rings = _art(rng, W, H)
    base = _union(_polys(rings))
    d = min(W, H) * rng.uniform(0.006, 0.016)
    a0 = rng.uniform(0, 2 * math.pi)
    plates = []
    for i in range(len(inks)):
        a = a0 + i * 2 * math.pi / len(inks)
        dx, dy = int(math.cos(a) * d * SC), int(math.sin(a) * d * SC)
        plates.append([[(x + dx, y + dy) for x, y in p] for p in base])
    doc = Doc(W, H, bg)
    _draw(doc, W, H, plates, inks, bg, mode)
    what = {"rings": "Concentric Circles", "waves": "Wavy Lines", "sunburst": "Sunburst", "chevrons": "Zigzag Lines"}[kind]
    title = (f"{what} with {name} Color Split, Chromatic Aberration Op Art Pattern with Shifted {'Light' if mode == 'screen' else 'Ink'} Layers, "
             f"Retro Psychedelic Background")
    return doc, _info("rgb_split", f"{what} Color Split", title, [f"{name} Split {what}", "Chromatic Aberration Op Art", "Color Shift Pattern"],
                      f"Op-art {what.lower()} printed in {len(inks)} colours, each shifted so the edges split into colour.",
                      ["chromatic aberration", "rgb", "color split", "glitch", "op art", "optical illusion", "psychedelic", "retro", "3d",
                       "anaglyph", "misregistration", "pattern", "background", "abstract", "lines"], inks, bg, element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- glitch bands
def glitch_bands(rng, W, H, pal=None):
    dark = rng.random() < 0.6
    bg = "#060608" if dark else "#F7F6F2"
    fg = "#F7F6F2" if dark else "#0C0C10"
    spec_name = rng.choice(list(SPECTRA))
    stops = SPECTRA[spec_name]
    vertical = rng.random() < 0.35
    L, T = (H, W) if vertical else (W, H)                  # L along the bars, T across them
    cell = T / rng.choice([60, 80, 100])
    doc = Doc(W, H, bg)
    doc.layer("Bars")

    def box(a, b, s, t, col):                              # a..b along, s..t across
        if vertical:
            doc.add("Bars", Shape(rect(s, a, t - s, b - a), fill=col))
        else:
            doc.add("Bars", Shape(rect(a, s, b - a, t - s), fill=col))
    y = 0.0
    used = set()
    while y < T - 1:
        h = cell * rng.choice([2, 3, 4, 6, 8, 10, 14])
        h = min(h, T - y)
        kind = rng.choice(["spectrum", "spectrum", "spectrum", "spectrum", "stripes", "checks", "noise", "solid", "gap"])
        if kind == "gap":
            h = min(h, cell * 3)
        shift = rng.uniform(-0.25, 0.25) * L
        if kind == "spectrum":
            n = rng.choice([10, 14, 18, 24])
            cols = _ramp(stops if rng.random() < 0.7 else stops[::-1], n)
            w = L * rng.uniform(0.7, 1.3) / n
            for k in range(-n, 2 * n):
                a = shift + k * w
                if a + w < 0 or a > L:
                    continue
                box(max(0, a), min(L, a + w + 0.5), y, y + h, cols[k % n] if rng.random() > 0.04 else fg)
        elif kind == "stripes":
            sw = cell * rng.choice([0.5, 1, 1.5])
            a = shift % (2 * sw) - 2 * sw
            while a < L:
                box(max(0, a), min(L, a + sw), y, y + h, fg)
                a += 2 * sw
        elif kind == "checks":
            cw = h / rng.choice([1, 2])
            for r_ in range(int(round(h / cw))):
                a = (shift % (2 * cw)) - 2 * cw + (cw if r_ % 2 else 0)
                while a < L:
                    if a + cw > 0:
                        box(max(0, a), min(L, a + cw), y + r_ * cw, y + (r_ + 1) * cw, fg)
                    a += 2 * cw
        elif kind == "noise":
            nc = cell * rng.choice([1, 2])
            for r_ in range(max(1, int(h / nc))):
                a = 0.0
                while a < L:
                    if rng.random() < 0.45:
                        run = nc * rng.randint(1, 3)
                        box(a, min(L, a + run), y + r_ * nc, y + (r_ + 1) * nc, fg)
                        a += run
                    a += nc
        elif kind == "solid":
            col = rng.choice(_ramp(stops, 8))
            box(max(0, shift), L, y, y + h, col)
        used.add(kind)
        y += h
    title = (f"Glitch Art Background with Pixelated {spec_name.title()} Gradient Bars, Shifted Data Bands, Stripes and Checks, "
             f"Digital Error Retro Tech Abstract Vector")
    return doc, _info("glitch_bands", "Glitch Gradient Bands", title, ["Glitch Gradient Bars", "Pixel Glitch Bands", "Digital Glitch Background"],
                      "Stacked glitch bars: stepped pixel gradients, fine stripes, checks and pixel noise, shifted sideways.",
                      ["glitch", "glitch art", "pixel", "pixelated", "gradient", "spectrum", "digital", "error", "data", "tech", "cyber",
                       "retro", "vhs", "abstract", "background", "stripes"], _ramp(stops, 5)[1:4], bg, element=False,
                      extra={"themed": True, "noun": ""})


STYLES = {"cmy_dots": "CMY / RGB halftone dots", "rgb_split": "Colour split op art (chromatic aberration)",
          "glitch_bands": "Glitch gradient bands"}
GENERATORS = {k: globals()[k] for k in STYLES}
