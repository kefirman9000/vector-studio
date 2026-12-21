"""Print and screen colour effects (general techniques, no one artist's compositions):
  cmy_dots      - cyan, magenta and yellow dot screens laid slightly out of register; dot size follows waves, rings or a fade,
                  and the colours mix where dots overlap (or red, green and blue light on black)
  rgb_split     - op-art (rings, wavy stripes, sunburst, chevrons) printed three times, each colour shifted: chromatic aberration
  glitch_bands  - stacked glitch bars: stepped pixel spectrum gradients, fine stripes, checks and pixel noise, shifted sideways
Overlaps are exact vector regions (no transparency)."""
import math

from .core import Doc, Shape, rect
from .refs7 import _info
from .retro3d import seal
from .retro3d import _blend
from .overprint import _regions, _to_path, _union, _polys, _dot_ring, _clip, SC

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
    "rainbow": ["#1D3BFF", "#2EA6FF", "#2FB37A", "#BFE36A", "#FFE14D", "#FFB12E", "#FF6A1E", "#FF2E1F"],
    "mono": ["#0B0B0E", "#2A2A2E", "#4A4A4F", "#6E6E73", "#9A9A9E", "#C4C4C6", "#E4E4E3", "#F7F7F5"],
}


def spec_pick(rng):
    """A spectrum name: the one chosen under Customize, or one at random (the roll is made either way, so layouts stay put)."""
    from . import params
    name = rng.choice(list(SPECTRA))
    want = params.get().spectrum
    return want if want in SPECTRA else name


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
            doc.add("Ink", Shape(evenodd=True, path=_to_path(R), fill=_blend(bg, inks, m, mode)))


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
    seal(doc, W, H)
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
    seal(doc, W, H)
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
    spec_name = spec_pick(rng)
    stops = SPECTRA[spec_name]
    vertical = rng.random() < 0.35
    L, T = (H, W) if vertical else (W, H)                  # L along the bars, T across them
    cell = T / rng.choice([60, 80, 100])
    doc = Doc(W, H, bg)
    doc.layer("Bars")

    def box(a, b, s, t, col):                              # a..b along, s..t across
        e = cell * 0.03                                      # a hair of overlap so neighbouring blocks meet without a seam
        a, b, s, t = a - e, b + e, s - e, t + e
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
    seal(doc, W, H)
    return doc, _info("glitch_bands", "Glitch Gradient Bands", title, ["Glitch Gradient Bars", "Pixel Glitch Bands", "Digital Glitch Background"],
                      "Stacked glitch bars: stepped pixel gradients, fine stripes, checks and pixel noise, shifted sideways.",
                      ["glitch", "glitch art", "pixel", "pixelated", "gradient", "spectrum", "digital", "error", "data", "tech", "cyber",
                       "retro", "vhs", "abstract", "background", "stripes"], _ramp(stops, 5)[1:4], bg, element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- op-art panel collage
def _fill_rings(rng, kind, x0, y0, x1, y1):
    """Pattern polygons covering the box (to be clipped to a panel)."""
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w * rng.uniform(0.2, 0.8), y0 + h * rng.uniform(0.2, 0.8)
    D = math.hypot(w, h) * 1.2
    m = min(w, h)
    out = []
    if kind in ("stripes", "fine"):
        bw = m / (rng.choice([10, 14, 18]) if kind == "stripes" else rng.choice([30, 40]))
        ang = rng.choice([0, math.pi / 2, math.pi / 4, -math.pi / 4, rng.uniform(-1, 1)])
        c, s_ = math.cos(ang), math.sin(ang)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        t = -D
        while t < D:
            pts = [(-D, t), (D, t), (D, t + bw), (-D, t + bw)]
            out.append([(mx + a * c - b * s_, my + a * s_ + b * c) for a, b in pts])
            t += 2 * bw
        return out
    if kind == "chevrons":
        bw = m / rng.choice([10, 14])
        flip = rng.choice([1, -1])
        vert = rng.random() < 0.5
        t = -D
        while t < D:
            top = [(-D, t + D * flip), (0, t), (D, t + D * flip)]
            pts = top + [(x, y + bw) for x, y in top[::-1]]
            out.append([(cx + (b if vert else a), cy + (a if vert else b)) for a, b in pts])
            t += 2 * bw
        return out
    if kind == "rings":
        bw = m / rng.choice([12, 16, 22])
        r = bw * 0.5
        while r < D:
            out += [[(cx + (r + bw) * math.cos(k * math.pi / 80), cy + (r + bw) * math.sin(k * math.pi / 80)) for k in range(160)], None,
                    [(cx + r * math.cos(k * math.pi / 80), cy + r * math.sin(k * math.pi / 80)) for k in range(160)][::-1]]
            r += 2 * bw
        return out
    if kind == "squares":                                    # concentric squares
        bw = m / rng.choice([14, 18])
        r = bw * 0.5
        while r < D:
            o = [(cx - r - bw, cy - r - bw), (cx + r + bw, cy - r - bw), (cx + r + bw, cy + r + bw), (cx - r - bw, cy + r + bw)]
            i = [(cx - r, cy - r), (cx - r, cy + r), (cx + r, cy + r), (cx + r, cy - r)]
            out += [o, None, i]
            r += 2 * bw
        return out
    if kind == "sunburst":
        n = rng.choice([48, 64, 80])
        for k in range(0, n, 2):
            a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
            out.append([(cx, cy), (cx + D * math.cos(a), cy + D * math.sin(a)), (cx + D * math.cos(b), cy + D * math.sin(b))])
        return out
    if kind == "checks":
        cs = m / rng.choice([6, 8, 10])
        for j in range(int(h / cs) + 2):
            for i in range(int(w / cs) + 2):
                if (i + j) % 2:
                    a, b = x0 + i * cs, y0 + j * cs
                    out.append([(a, b), (a + cs, b), (a + cs, b + cs), (a, b + cs)])
        return out
    if kind == "dots":                                       # dots growing across the panel
        sp = m / rng.choice([10, 14])
        g = rng.uniform(0, 2 * math.pi)
        for j in range(int(h / sp) + 2):
            for i in range(int(w / sp) + 2):
                x, y = x0 + (i + 0.5) * sp, y0 + (j + 0.5) * sp
                t = 0.5 + 0.5 * (((x - cx) * math.cos(g) + (y - cy) * math.sin(g)) / (D / 2))
                r = sp * 0.48 * max(0.0, min(1.0, t))
                if r > sp * 0.06:
                    out.append([(x + r * math.cos(k * math.pi / 9), y + r * math.sin(k * math.pi / 9)) for k in range(18)])
        return out
    if kind == "warp_checks":                                # a checkerboard bent by a wave or a bulge
        n = rng.choice([8, 10, 12, 14])
        cs = m / n
        bulge = rng.random() < 0.5
        A, f = cs * rng.uniform(0.4, 0.9), rng.uniform(1.0, 2.2) * math.pi / m * 2
        R0 = math.hypot(w, h) / 2

        def warp(x, y):
            if bulge:
                dx, dy = x - cx, y - cy
                r = math.hypot(dx, dy) / R0
                k = 1 - 0.35 * math.exp(-r * r * 3)
                return cx + dx * k, cy + dy * k
            return x + A * math.sin(y * f), y + A * math.sin(x * f * 0.7)
        nx, ny = int(w / cs) + 4, int(h / cs) + 4
        for j in range(-2, ny):
            for i in range(-2, nx):
                if (i + j) % 2:
                    continue
                a, b = x0 + i * cs, y0 + j * cs
                edge = [(a + cs * t / 4, b) for t in range(4)] + [(a + cs, b + cs * t / 4) for t in range(4)] + \
                       [(a + cs - cs * t / 4, b + cs) for t in range(4)] + [(a, b + cs - cs * t / 4) for t in range(4)]
                out.append([warp(x, y) for x, y in edge])
        return out
    if kind == "moire":                                      # very fine rays: they shimmer into moire
        n = rng.choice([180, 220, 260])
        for k in range(0, n, 2):
            a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
            out.append([(cx, cy), (cx + D * math.cos(a), cy + D * math.sin(a)), (cx + D * math.cos(b), cy + D * math.sin(b))])
        return out
    if kind == "grid3d":                                     # a perspective floor grid running to a vanishing point
        vx, vy = x0 + w * rng.uniform(0.3, 0.7), y0 + h * rng.uniform(-0.1, 0.2)
        lw = m * 0.012
        far = y1 + h                                         # lines run from the horizon down past the bottom edge
        t0 = 0.14                                            # start a little below the horizon, where the lines would merge
        for k in range(-16, 17):
            bx = vx + k * w * 0.14
            sx, sy = vx + (bx - vx) * t0, vy + (far - vy) * t0
            out.append([(sx - lw * t0, sy), (sx + lw * t0, sy), (bx + lw, far), (bx - lw, far)])
        y, step = vy + m * 0.03, m * 0.03
        while y < y1 + step:
            t = lw * (0.3 + 0.7 * (y - vy) / max(1e-6, far - vy))
            out.append([(x0 - w, y), (x1 + w, y), (x1 + w, y + t), (x0 - w, y + t)])
            step *= 1.3
            y += step
        return out
    if kind == "noise":                                      # blocks of pixel data
        cs = m / rng.choice([12, 16, 20])
        for j in range(int(h / cs) + 1):
            i = 0
            while i < int(w / cs) + 1:
                if rng.random() < 0.45:
                    run = rng.randint(1, 3)
                    a, b = x0 + i * cs, y0 + j * cs
                    out.append([(a, b), (a + cs * run, b), (a + cs * run, b + cs), (a, b + cs)])
                    i += run
                i += 1
        return out
    raise ValueError(kind)


def _pixel_glow(rng, stops, x0, y0, w, h, cells=None):
    """A soft glow (one to three blobs) seen through big pixels: [(colour, [rings])], one entry per colour."""
    m = min(w, h)
    cs = m / (cells or rng.choice([8, 10, 12, 16]))
    blobs = [(x0 + w * rng.uniform(0.25, 0.75), y0 + h * rng.uniform(0.25, 0.75), m * rng.uniform(0.25, 0.5),
              rng.uniform(1.0, 2.2), rng.uniform(0, math.pi)) for _ in range(rng.choice([1, 1, 2, 3]))]
    n = rng.choice([8, 10, 12])
    if stops[0] == stops[-1]:                                # a ramp that comes back to its start would make a ring, not a glow
        stops = stops[:-2]
    cols = _ramp(stops, n)
    by = {}
    for j in range(int(math.ceil(h / cs))):
        for i in range(int(math.ceil(w / cs))):
            x, y = x0 + (i + 0.5) * cs, y0 + (j + 0.5) * cs
            v = 0.0
            for bx, bY, r, el, a in blobs:
                dx, dy = x - bx, y - bY
                u = (dx * math.cos(a) + dy * math.sin(a)) / (r * el)
                t = (-dx * math.sin(a) + dy * math.cos(a)) / r
                v = max(v, math.exp(-(u * u + t * t) * 1.6))
            k = min(n - 1, int(v * n))
            a_, b_ = x0 + i * cs, y0 + j * cs
            e = cs * 0.04                                    # pixels overlap a hair, so no seams show between them
            by.setdefault(cols[k], []).append([(a_ - e, b_ - e), (a_ + cs + e, b_ - e), (a_ + cs + e, b_ + cs + e), (a_ - e, b_ + cs + e)])
    return list(by.items())


def _panel_poly(rng, cx, cy, w, h):
    """A rectangle, sometimes with a corner cut on the diagonal, turned a little."""
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    if rng.random() < 0.45:
        k = rng.randrange(4)
        a, b = pts[k], pts[(k + 1) % 4]
        cut = rng.uniform(0.25, 0.6)
        c_ = pts[(k + 3) % 4]
        pts[k] = (a[0] + (b[0] - a[0]) * cut, a[1] + (b[1] - a[1]) * cut)
        pts.insert(k, (a[0] + (c_[0] - a[0]) * cut, a[1] + (c_[1] - a[1]) * cut))
    ang = rng.choice([0, 0, 0, rng.uniform(-0.12, 0.12), rng.uniform(-0.35, 0.35)])
    c, s_ = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s_, cy + x * s_ + y * c) for x, y in pts]


def op_collage(rng, W, H, pal=None):
    import pyclipper as pc
    wall = rng.random() < 0.55                               # a layered piece on a light wall, or panels filling the page
    bg = rng.choice(["#F4F4F2", "#FFFFFF", "#EDEDEB"]) if wall else "#0A0A0C"
    ink, paper = "#0B0B0E", "#F7F7F5"
    spec_name = spec_pick(rng)
    stops = SPECTRA[spec_name]
    m = min(W, H)
    n = rng.randint(6, 9)
    box = (W * 0.1, H * 0.08, W * 0.9, H * 0.92) if wall else (-W * 0.02, -H * 0.02, W * 1.02, H * 1.02)
    bx0, by0, bx1, by1 = box
    doc = Doc(W, H, bg)
    doc.layer("Shadows")
    doc.layer("Panels")
    fills = ["stripes", "fine", "chevrons", "rings", "squares", "sunburst", "checks", "dots", "warp_checks", "moire", "grid3d", "noise"]
    rng.shuffle(fills)
    n_spec = rng.choice([1, 2, 2, 3])
    spec_at = set(rng.sample(range(1, n), n_spec))
    sh_dx, sh_dy = m * 0.012, m * 0.016
    for k in range(n):
        if k == 0:                                           # a big base panel anchors the piece (fills the page when not on a wall)
            w, h = (bx1 - bx0) * (rng.uniform(0.7, 0.85) if wall else 1.0), (by1 - by0) * (rng.uniform(0.7, 0.85) if wall else 1.0)
            cx, cy = (bx0 + bx1) / 2 + (rng.uniform(-0.06, 0.06) * W if wall else 0), (by0 + by1) / 2
            poly = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        else:
            w = (bx1 - bx0) * rng.uniform(0.35, 0.65)
            h = (by1 - by0) * rng.uniform(0.3, 0.6)
            cx = rng.uniform(bx0 + w / 2, bx1 - w / 2)
            cy = rng.uniform(by0 + h / 2, by1 - h / 2)
            poly = _panel_poly(rng, cx, cy, w, h)
        P = _polys([poly])
        if wall:
            doc.add("Shadows" if k == 0 else "Panels", Shape(evenodd=True, path=_to_path([[(int(x + sh_dx * SC), int(y + sh_dy * SC)) for x, y in q] for q in P]),
                                                              fill="#C9C9C6"))
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        if k in spec_at and rng.random() < 0.3:              # a pixelated glow
            for col, rings in _pixel_glow(rng, stops if rng.random() < 0.6 else stops[::-1], x0, y0, x1 - x0, y1 - y0):
                R = _clip(_union(_polys(rings)), P, pc.CT_INTERSECTION)
                if R:
                    doc.add("Panels", Shape(evenodd=True, path=_to_path(R), fill=col))
            continue
        if k in spec_at:                                     # stepped spectrum: bands across the panel
            nb = rng.choice([10, 14, 18, 24])
            cols = _ramp(stops if rng.random() < 0.5 else stops[::-1], nb)
            vert = rng.random() < 0.5
            for i in range(nb):
                if vert:
                    band = [(x0 + (x1 - x0) * i / nb, y0), (x0 + (x1 - x0) * (i + 1) / nb + (x1 - x0) * 0.004, y0), (x0 + (x1 - x0) * (i + 1) / nb + (x1 - x0) * 0.004, y1),
                            (x0 + (x1 - x0) * i / nb, y1)]
                else:
                    band = [(x0, y0 + (y1 - y0) * i / nb), (x1, y0 + (y1 - y0) * i / nb), (x1, y0 + (y1 - y0) * (i + 1) / nb + (y1 - y0) * 0.004),
                            (x0, y0 + (y1 - y0) * (i + 1) / nb + (y1 - y0) * 0.004)]
                R = _clip(_polys([band]), P, pc.CT_INTERSECTION)
                if R:
                    doc.add("Panels", Shape(evenodd=True, path=_to_path(R), fill=cols[i]))
            continue
        kind = fills[k % len(fills)]
        inv = rng.random() < 0.3
        doc.add("Panels", Shape(evenodd=True, path=_to_path(P), fill=ink if inv else paper))
        R = _clip(_union(_polys(_fill_rings(rng, kind, x0, y0, x1, y1))), P, pc.CT_INTERSECTION)
        if R:
            col = paper if inv else ink
            if rng.random() < 0.12:
                col = _ramp(stops, 7)[rng.randrange(1, 6)]
            doc.add("Panels", Shape(evenodd=True, path=_to_path(R), fill=col))
    title = (f"Op Art Collage of Layered Panels, Black and White Optical Illusion Patterns with Pixelated {spec_name.title()} Gradient, "
             f"Stripes, Chevrons, Circles and Checks, Abstract Geometric {'Wall Art' if wall else 'Background'}")
    seal(doc, W, H)
    return doc, _info("op_collage", "Op Art Panel Collage", title, ["Op Art Collage", "Layered Op Art Panels", "Optical Pattern Collage"],
                      "Overlapping cut panels, each with its own black and white optical pattern, with stepped spectrum panels between.",
                      ["op art", "optical illusion", "collage", "layered", "black and white", "stripes", "chevron", "concentric", "checkered",
                       "gradient", "spectrum", "pixel", "geometric", "abstract", "modern", "contemporary"],
                      ["#0B0B0E", "#F7F7F5"] + _ramp(stops, 5)[2:3], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- full-page glow and warped op art
def pixel_glow(rng, W, H, pal=None):
    spec_name = spec_pick(rng)
    stops = SPECTRA[spec_name] if rng.random() < 0.6 else SPECTRA[spec_name][::-1]
    bg = _ramp(stops, 10)[0]
    doc = Doc(W, H, bg)
    doc.layer("Pixels")
    for col, rings in _pixel_glow(rng, stops, 0, 0, W, H, cells=rng.choice([12, 16, 20, 26])):
        if col != bg:
            doc.add("Pixels", Shape(evenodd=True, path=_to_path(_union(_polys(rings))), fill=col))
    title = (f"Pixelated Gradient Glow, Soft {spec_name.title()} Color Blur in Big Square Pixels, Mosaic Gradient Blob, "
             f"Abstract Digital Background")
    seal(doc, W, H)
    return doc, _info("pixel_glow", "Pixelated Gradient Glow", title, ["Pixelated Gradient Glow", "Pixel Gradient Blur", "Mosaic Color Glow"],
                      "A soft glow of colour seen through big square pixels.",
                      ["pixel", "pixelated", "gradient", "blur", "glow", "mosaic", "spectrum", "digital", "abstract", "background",
                       "colorful", "retro", "8 bit", "low resolution", "aura"], _ramp(stops, 5)[1:4], bg, element=False,
                      extra={"themed": True, "noun": ""})


def op_warp(rng, W, H, pal=None):
    """Full-page warped op art: a bent checkerboard, or stripes swelling around a bulge, in black and white or spectrum."""
    import pyclipper as pc
    kind = rng.choice(["checks", "stripes", "stripes"])
    spec_name = spec_pick(rng)
    stops = SPECTRA[spec_name]
    colour = rng.random() < 0.5
    doc = Doc(W, H, INK_DARK if colour else rng.choice(["#F7F7F5", "#FFFFFF"]))
    doc.layer("Pattern")
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    if kind == "checks":
        R = _clip(_union(_polys(_fill_rings(rng, "warp_checks", 0, 0, W, H))), page, pc.CT_INTERSECTION)
        doc.add("Pattern", Shape(evenodd=True, path=_to_path(R), fill="#0B0B0E" if not colour else _ramp(stops, 7)[rng.randrange(2, 6)]))
    else:
        n = rng.choice([24, 32, 40, 52])
        bw = H / n
        cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
        R0 = min(W, H) * rng.uniform(0.25, 0.45)
        amp = bw * rng.uniform(2, 5)
        vertical = rng.random() < 0.4
        cols = _ramp(stops, n // 2 + 1)

        def yshift(x, y):                                   # stripes bend around a swelling
            d = math.hypot(x - cx, y - cy) / R0
            return amp * math.exp(-d * d) * (1 if y > cy else -1) * min(1, abs(y - cy) / (bw * 3))
        for k in range(-2, n + 2, 2):
            top, bot = [], []
            for t in range(121):
                x = -W * 0.05 + W * 1.1 * t / 120
                y0_, y1_ = k * bw, (k + 1) * bw
                top.append((x, y0_ + yshift(x, y0_)))
                bot.append((x, y1_ + yshift(x, y1_)))
            ring = top + bot[::-1]
            if vertical:
                ring = [(y * W / H, x * H / W) for x, y in ring]
            R = _clip(_polys([ring]), page, pc.CT_INTERSECTION)
            if R:
                doc.add("Pattern", Shape(evenodd=True, path=_to_path(R), fill=cols[(k // 2) % len(cols)] if colour else "#0B0B0E"))
    what = "Warped Checkerboard" if kind == "checks" else "Bulging Stripes"
    title = (f"{what} Op Art, {'Pixelated ' + spec_name.title() + ' Spectrum' if colour else 'Black and White'} Optical Illusion with a 3D Swell, "
             f"Psychedelic Distorted Pattern Background")
    seal(doc, W, H)
    return doc, _info("op_warp", f"{what} Op Art", title, [f"{what} Op Art", "Warped Optical Illusion", "Distorted Op Art Pattern"],
                      f"A {what.lower()} bent into a 3D swell.",
                      ["op art", "optical illusion", "warped", "distorted", "bulge", "3d", "psychedelic", "stripes", "checkered", "pattern",
                       "background", "abstract", "retro", "hypnotic"] + (["spectrum", "gradient", "colorful"] if colour else ["black and white"]),
                      ["#0B0B0E", "#F7F7F5"], doc.background, element=False,
                      extra={"themed": True, "noun": ""})


INK_DARK = "#08080B"


STYLES = {"cmy_dots": "CMY / RGB halftone dots", "rgb_split": "Colour split op art (chromatic aberration)",
          "glitch_bands": "Glitch gradient bands", "op_collage": "Op art panel collage",
          "pixel_glow": "Pixelated gradient glow", "op_warp": "Warped op art"}
GENERATORS = {k: globals()[k] for k in STYLES}
