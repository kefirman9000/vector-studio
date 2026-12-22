"""More of the patterned folk look (own designs), using the same small kit as geoart12:
  pattern_city   - a crowded skyline of patterned towers, domes and bridges by the water
  pattern_still  - vases, jugs, fruit and a cat on a table, every surface patterned
  pattern_blooms - big round folk flowers, leaves and birds growing across the page"""
import math

from .core import Doc, luminance, mix
from .geoart import AND, _clip, _ell, _out, _page
from .geoart12 import LAND, PATS, SETS, Kit, _join
from .geoart3 import _rect
from .retro3d import seal

PALE = "#FFFFFF"


def _other(rng, cols, *no):
    c = [q for q in cols if q not in no]
    return rng.choice(c or cols)


# ---------------------------------------------------------------- city
def pattern_city(rng, W, H, pal=None, hol=None):
    """hol: a holidays.Theme that brings its colours and dresses the roofs, trees, sky and ground."""
    ink, sky, sun, cols = rng.choice(hol.land if hol else LAND)
    night = luminance(sky[0]) < 0.15
    doc = Doc(W, H, sky[0])
    doc.layer("City")
    k = Kit(doc, "City", ink)
    m = min(W, H)
    k.frame(0, 0, m, _page(W, H))
    X, Y = W / m, H / m
    water = rng.random() < 0.65
    if hol:
        water = hol.water
    base = Y * (0.8 if water or hol else 0.93)
    R = lambda x0, y0, x1, y1: k.poly(_rect(x0, y0, x1, y1))
    k.put(R(0, 0, X, Y), sky)
    sx, sr = X * rng.choice([0.25, 0.5, 0.72]), 0.17
    sy = base - rng.uniform(0.44, 0.52) * (1 if Y < 1.2 else 1.35)
    for q in range(4, 0, -1):
        k.put(k.ell(sx, sy, sr + q * 0.055), mix(sky[1], sun, 0.55 - q * 0.1))
    if hol:
        hol.disc(k, sx, sy, sr)
        hol.air(k, X, base * 0.8, (sx, sy, sr))
    else:
        k.put(k.ell(sx, sy, sr), [mix(sun, PALE, 0.3), sun])
    if night and not hol:
        for _ in range(int(50 * X * Y)):
            x, y = rng.uniform(0, X), rng.uniform(0, base)
            if math.hypot(x - sx, y - sy) > sr + 0.25:
                k.put(k.ell(x, y, rng.choice([0.0025, 0.004])), PALE)
    light = mix(sun, "#FFF2B0", 0.6)

    def lights(x0, y0, x1, y1, how, c):
        w, h = x1 - x0, y1 - y0
        n = max(2, round(w / 0.034))
        st = w / n
        rows = max(1, int(h / (st * 1.35)))
        on, off = light, mix(c, ink, 0.45)
        P1, P2 = [], []
        for j in range(rows):
            for i in range(n):
                x, y = x0 + (i + 0.5) * st, y0 + (j + 0.62) * st * 1.35
                a = st * 0.27
                q = {"box": lambda: k.poly(_rect(x - a, y - a * 1.3, x + a, y + a * 1.3)), "arch": lambda: k.poly([(x - a, y + a * 1.4), (x - a, y - a * 0.3)] + _ell(x, y - a * 0.3, a, a, math.pi, 2 * math.pi, 14) + [(x + a, y + a * 1.4)]),
                     "dot": lambda: k.ell(x, y, a)}[how]()
                (P1 if rng.random() < 0.6 else P2).extend(q)
        k.put(P1, on)
        k.put(P2, off)

    def tower(x, w, h, c, y, far):
        c2, c3 = _other(rng, cols, c), _other(rng, cols, c)
        if far:
            c, c2, c3 = (mix(q, sky[1], 0.5) for q in (c, c2, c3))
        x0, x1, t = x - w / 2, x + w / 2, y - h
        kind = rng.choice(["flat", "step", "dome", "spire", "slope", "round", "gable", "flat", "tank"])
        side = mix(c, ink, 0.25)
        if kind == "dome":
            k.put(k.ell(x, t, w * 0.42, w * 0.46, math.pi, 2 * math.pi), c2, "bars", s=0.04)
            k.put(k.poly([(x - 0.006, t - w * 0.4), (x, t - w * 0.85), (x + 0.006, t - w * 0.4)]), c3)
            k.put(k.ell(x, t - w * 0.55, w * 0.055), c3)
        elif kind == "spire":
            k.put(R(x - w * 0.3, t - w * 0.4, x + w * 0.3, t), c2)
            k.put(k.poly([(x - w * 0.3, t - w * 0.4), (x, t - w * 1.7), (x, t - w * 0.4)]), c3)
            k.put(k.poly([(x, t - w * 0.4), (x, t - w * 1.7), (x + w * 0.3, t - w * 0.4)]), mix(c3, ink, 0.25))
        elif kind == "slope":
            k.put(k.poly([(x0, t), (x1, t - w * 0.6), (x1, t)]), c2, "lines", s=0.04)
        elif kind == "round":
            k.put(k.ell(x, t, w / 2, w / 2, math.pi, 2 * math.pi), c)
        elif kind == "gable":
            k.put(k.poly([(x0 - 0.012, t), (x, t - w * 0.55), (x1 + 0.012, t)]), c2)
            k.put(k.ell(x, t - w * 0.17, w * 0.09), light)
        elif kind == "step":
            k.put(R(x - w * 0.34, t - w * 0.28, x + w * 0.34, t), mix(c, PALE, 0.15))
            k.put(R(x - w * 0.18, t - w * 0.55, x + w * 0.18, t - w * 0.28), c2)
        elif kind == "tank":
            for s in (-1, 1):
                k.put(R(x + s * w * 0.16 - 0.004, t - w * 0.25, x + s * w * 0.16 + 0.004, t), ink)
            k.put(k.box(x - w * 0.24, t - w * 0.55, x + w * 0.24, t - w * 0.2, 0.01), c2, "bars", s=0.035)
            k.put(k.poly([(x - w * 0.28, t - w * 0.55), (x, t - w * 0.78), (x + w * 0.28, t - w * 0.55)]), c3)
        else:
            k.put(R(x0 - 0.01, t - 0.022, x1 + 0.01, t), c2)
        k.put(R(x0, t, x1, y), [mix(c, PALE, 0.12), c])
        skin = rng.random()
        if skin < 0.42:                                                      # a plain house front with lit windows
            k.put(R(x1 - w * 0.13, t, x1, y), side)
            lights(x0 + w * 0.08, t + 0.02, x1 - w * 0.17, y - (0.07 if not far else 0), rng.choice(["box", "arch", "dot"]), c)
        elif skin < 0.8:                                                     # a patterned front with a strip of windows
            k.put(R(x0, t, x1, y), c, rng.choice(PATS), s=rng.uniform(0.05, 0.075))
            if w > 0.13:
                k.put(R(x - w * 0.17, t + 0.035, x + w * 0.17, y), c2)
                lights(x - w * 0.15, t + 0.045, x + w * 0.15, y - 0.07, "box", c2)
        else:                                                                # storeys in turning colours
            n = max(3, int(h / 0.07))
            for q in range(0, n, 2):
                k.put(R(x0, t + h * q / n, x1, t + h * (q + 1) / n), c3, rng.choice(["dots", "zig", None, "bars"]), s=0.045)
        if hol:
            arc = lambda r, h_: [(x + r * math.cos(math.pi + math.pi * i / 16), t + h_ * math.sin(math.pi + math.pi * i / 16)) for i in range(17)]
            sharp = 0.75                                                     # steep roofs keep their snow only near the top
            line = {"dome": arc(w * 0.42, w * 0.46)[2:-2], "round": arc(w / 2, w / 2)[1:-1], "spire": [(x - w * 0.3 * sharp, t - w * (1.7 - 1.3 * sharp)), (x, t - w * 1.7), (x + w * 0.3 * sharp, t - w * (1.7 - 1.3 * sharp))], "slope": [(x0, t), (x1, t - w * 0.6)],
                    "gable": [(x0 - 0.012, t), (x, t - w * 0.55), (x1 + 0.012, t)], "step": [(x - w * 0.18, t - w * 0.55), (x + w * 0.18, t - w * 0.55)], "tank": [(x - w * 0.28, t - w * 0.55), (x, t - w * 0.78), (x + w * 0.28, t - w * 0.55)]}.get(kind, [(x0 - 0.01, t - 0.022), (x1 + 0.01, t - 0.022)])
            hol.roof(k, line, far, 0.026 if kind not in ("spire", "gable", "tank") else 0.036)
            if kind == "step":
                hol.roof(k, [(x0, t), (x1, t)], far)
        if not far:                                                          # door
            k.put(k.poly([(x - 0.018, y), (x - 0.018, y - 0.035)] + _ell(x, y - 0.035, 0.018, 0.018, math.pi, 2 * math.pi, 16) + [(x + 0.018, y)]), ink)
    hi = 1.0 if Y < 1.2 else 1.5
    for row, (lo, up, wd) in enumerate(((0.36, 0.62, (0.1, 0.16)), (0.24, 0.46, (0.12, 0.2)), (0.12, 0.28, (0.13, 0.22)))):
        x, last = -0.05, None
        while x < X + 0.1:
            w = rng.uniform(*wd)
            c = _other(rng, cols, last)
            last = c
            tower(x + w / 2, w, rng.uniform(lo, up) * hi, c, base, row == 0)
            x += w * rng.uniform(0.96, 1.25 if row else 1.1) + (rng.uniform(0, 0.14) if row == 2 else 0)
    x = rng.uniform(0, 0.08)                                                  # street trees
    while x < X:
        c, r = _other(rng, cols), rng.uniform(0.026, 0.04)
        if hol:
            hol.tree(k, x, base + 0.004, rng.uniform(0.13, 0.2))
            x += rng.uniform(0.14, 0.34)
            continue
        k.put(R(x - 0.004, base - 0.07, x + 0.004, base), ink)
        k.put(k.ell(x, base - 0.06 - r, r, r * rng.choice([1, 1.5])), c, rng.choice(["scales", "dots", "lines"]), s=0.026)
        x += rng.uniform(0.12, 0.34)
    if water:
        sea = _other(rng, cols)
        sea = mix(sea, ink, 0.3)
        k.put(R(0, base, X, Y), [mix(sea, PALE, 0.15), sea])
        k.put(R(0, base, X, base + 0.018), mix(sun, PALE, 0.75))
        n = 7
        for q in range(n):                                                    # bands of waves with the light of the sun in them
            y = base + 0.045 + (Y - base) * q / n
            up = [(X * i / 240, y + 0.008 * math.sin(i * 0.42 * X + q)) for i in range(241)]
            k.put(k.poly(up + [(a, b + 0.009) for a, b in up[::-1]]), mix(sea, PALE, 0.35))
            hw = sr * (0.9 - 0.07 * q) * (1 if q % 2 else 0.7)
            k.put(k.box(sx - hw, y - 0.016, sx + hw, y - 0.004), sun)
        for _ in range(max(2, round(X * 1.7))):                               # small boats
            x, y, s, c = rng.uniform(0.08, X - 0.08), rng.uniform(base + 0.07, Y - 0.03), rng.uniform(0.8, 1.2), _other(rng, cols, sea)
            k.put(R(x - 0.003, y - 0.1 * s, x + 0.003, y), ink)
            k.put(k.poly([(x + 0.007, y - 0.1 * s), (x + 0.055 * s, y - 0.018), (x + 0.007, y - 0.018)]), c, "bars", s=0.03)
            k.put(k.poly([(x - 0.007, y - 0.08 * s), (x - 0.04 * s, y - 0.018), (x - 0.007, y - 0.018)]), PALE)
            k.put(k.poly([(x - 0.065 * s, y - 0.008), (x + 0.065 * s, y - 0.008), (x + 0.045 * s, y + 0.018), (x - 0.045 * s, y + 0.018)]), _other(rng, cols, sea, c))
    elif hol:                                                                # a square in front of the houses with the occasion's things on it
        g = hol.ground
        k.put(R(0, base, X, Y), g)
        for q in range(3):
            y = base + (Y - base) * (0.02 + 0.33 * q)
            up = [(X * i / 160, y + 0.012 * math.sin(i / 160 * X * 5 + q * 2.1)) for i in range(161)]
            k.put(k.poly(up + [(X, Y), (0, Y)]), mix(g, cols[q], 0.07 * q + 0.03), PATS[(q * 2 + 1) % 6] if q else None, s=0.07, pc_=mix(g, cols[q], 0.24))
        n = max(4, round(X / 0.21))
        for q in range(n):
            hol.thing(k, X * (q + 0.5) / n + rng.uniform(-0.03, 0.03), base + (Y - base) * rng.uniform(0.5, 0.82), rng.uniform(0.1, 0.145))
    else:
        k.put(R(0, base, X, Y), mix(ink, cols[0], 0.2))
        x = 0.03
        while x < X:
            k.put(R(x, (base + Y) / 2 - 0.004, x + 0.06, (base + Y) / 2 + 0.004), light)
            x += 0.12
    if hol:
        n = max(2, round(X / 0.62))                                          # lights, lanterns or flags strung from house to house
        if not water:
            n = 0
        for q in range(max(2, round(X / 0.62))):
            a = X / max(2, round(X / 0.62))
            hol.swag(k, q * a, base - 0.2, (q + 1) * a, base - 0.2, 0.045)
        hol.air(k, X, Y, front=True)
    seal(doc, W, H)
    title = f"Patterned City Skyline{' By The Water' if water else ''} {'At Night' if night else 'At Sunset'}, Colorful Geometric Towers, Domes And Houses, Modern Folk Art Cityscape Background"
    return doc, _out("pattern_city", "Patterned City", title, ["Patterned City Skyline", "Geometric Cityscape", "Folk Art City"],
                     "A crowded skyline in which every tower has its own pattern, roof and windows, in front of a ringed sun or moon.",
                     ["city", "skyline", "buildings", "cityscape", "urban", "towers", "windows", "travel", "folk art", "pattern"] + (["harbor", "boats"] if water else ["street"]), cols + [sun], sky[0])


# ---------------------------------------------------------------- flowers
def _bloom(k, rng, x, y, r, cols, no=()):
    """A round folk flower made of rings of petals."""
    a = _other(rng, cols, *no)
    b, c = _other(rng, cols, a, *no), _other(rng, cols, a)
    kind = rng.choice(["petal", "tulip", "double", "daisy", "rings", "petal"])
    if kind == "tulip":
        lo = _clip(k.ell(x, y, r * 0.86, r * 0.95), k.poly(_rect(x - r, y - r * 0.05, x + r, y + r)), AND)
        up = [k.poly([(x - r * 0.86, y), (x - r * 0.8, y - r * 0.9), (x - r * 0.12, y)]), k.poly([(x + r * 0.86, y), (x + r * 0.8, y - r * 0.9), (x + r * 0.12, y)]), k.poly([(x - r * 0.5, y), (x, y - r * 1.0), (x + r * 0.5, y)])]
        k.put(up[2], b)
        k.put(_join(lo + up[0] + up[1]), a, "scales", s=r * 0.3)
        k.put(k.ell(x, y + r * 0.3, r * 0.3, r * 0.42), b)
        k.put(k.ell(x, y + r * 0.3, r * 0.15, r * 0.24), c)
        for q in (-1, 0, 1):
            k.put(k.ell(x + q * r * 0.3, y - r * 1.06 + abs(q) * r * 0.12, r * 0.07), c)
    elif kind == "double":                                                   # two rows of pointed petals
        n, o = rng.choice([8, 10]), rng.uniform(0, 1)
        for f, cc in ((1.0, a), (0.68, b)):
            for q in range(n):
                t = o + 2 * math.pi * (q + (0.5 if f < 1 else 0)) / n
                _leaf(k, x + r * 0.15 * math.cos(t), y + r * 0.15 * math.sin(t), r * 0.86 * f, t, cc)
        k.put(k.ell(x, y, r * 0.24), c, "dots", s=r * 0.12)
        k.put(k.ell(x, y, r * 0.09), k.ink)
    elif kind == "rings":
        for f, cc in ((1, a), (0.8, PALE), (0.66, b), (0.42, c), (0.2, k.ink)):
            k.put(k.ell(x, y, r * f), cc)
        for q in range(16):
            t = q * math.pi / 8
            k.put(k.ell(x + r * 0.9 * math.cos(t), y + r * 0.9 * math.sin(t), r * 0.055), PALE)
        for q in range(8):
            t = q * math.pi / 4
            k.put(k.ell(x + r * 0.54 * math.cos(t), y + r * 0.54 * math.sin(t), r * 0.085, r * 0.05, rot=t), c)
    else:
        n = rng.choice([6, 7, 8, 9]) if kind == "petal" else rng.choice([12, 14, 16])
        w = min(0.36, 0.62 * math.sin(math.pi / n) * 1.55)
        o = rng.uniform(0, 1)
        for q in range(n):
            t = o + 2 * math.pi * q / n
            k.put(k.ell(x + r * 0.6 * math.cos(t), y + r * 0.6 * math.sin(t), r * 0.4, r * w, rot=t), a if q % 2 or n % 2 else mix(a, PALE, 0.25))
            k.put(k.ell(x + r * 0.62 * math.cos(t), y + r * 0.62 * math.sin(t), r * 0.24, r * w * 0.42, rot=t), b)
        k.put(k.ell(x, y, r * 0.36), c, "dots", s=r * 0.15)
        k.put(k.ell(x, y, r * 0.14), k.ink)


def _leaf(k, x, y, L, rot, c, pat=None):
    """One leaf in two tones that starts at x, y and points along rot."""
    h, w = L / 2, L * 0.24
    R_ = (h * h + w * w) / (2 * w)
    cx, cy = x + h * math.cos(rot), y + h * math.sin(rot)
    off = R_ - w
    nx, ny = -math.sin(rot), math.cos(rot)
    A = _clip(k.ell(cx + nx * off, cy + ny * off, R_), k.ell(cx - nx * off, cy - ny * off, R_), AND)
    k.put(A, c)
    half = k.poly([(x, y), (x + L * math.cos(rot), y + L * math.sin(rot)), (x + L * math.cos(rot) + nx * L, y + L * math.sin(rot) + ny * L), (x + nx * L, y + ny * L)])
    k.put(_clip(A, half, AND), mix(c, k.ink, 0.22), pat, s=L * 0.16)


def pattern_blooms(rng, W, H, pal=None):
    bg, ink, cols = rng.choice(SETS)
    ground = rng.choice([bg, ink, rng.choice(cols)])
    cols = [c for c in cols if c != ground]
    if ground != bg and luminance(bg) > 0.5:
        cols = cols + [bg]
    doc = Doc(W, H, ground)
    doc.layer("Flowers")
    k = Kit(doc, "Flowers", ink if ground != ink else mix(ink, "#000000", 0.4))
    m = min(W, H)
    k.frame(0, 0, m, _page(W, H))
    X, Y = W / m, H / m
    greens = sorted(cols, key=lambda c: -(int(c[3:5], 16) * 2 - int(c[1:3], 16) - int(c[5:7], 16) * 0.8))[:2]
    got = []
    for r0, tries in ((0.2, 60), (0.15, 90), (0.11, 200), (0.075, 500)):
        for _ in range(tries):
            r = r0 * rng.uniform(0.9, 1.1)
            x, y = rng.uniform(-0.02, X + 0.02), rng.uniform(-0.02, Y + 0.02)
            if all(math.hypot(x - a, y - b) > r + c + 0.03 for a, b, c in got):
                got.append((x, y, r))
    for x, y, r in got:                                                      # leaves first, fanned out from under every flower
        if r < 0.09:
            continue
        n, o = rng.choice([5, 6, 7]), rng.uniform(0, 6)
        for q in range(n):
            t = o + 2 * math.pi * q / n
            _leaf(k, x + r * 0.6 * math.cos(t), y + r * 0.6 * math.sin(t), r * rng.uniform(0.95, 1.2), t, greens[q % 2], "lines")
    last = None
    for x, y, r in got:
        if r >= 0.09:
            _bloom(k, rng, x, y, r, cols, (last,) if last else ())
        else:
            kind = rng.choice(["bud", "berries", "bird", "leafy", "leafy"])
            a, b = rng.sample(cols, 2)
            if kind == "bud":
                _bloom(k, rng, x, y, r * 0.85, cols)
            elif kind == "berries":
                for q in range(5):
                    t = q * 1.256 + 0.3
                    k.put(k.ell(x + r * 0.5 * math.cos(t), y + r * 0.5 * math.sin(t), r * 0.24), a)
                    k.put(k.ell(x + r * 0.5 * math.cos(t) - r * 0.07, y + r * 0.5 * math.sin(t) - r * 0.07, r * 0.06), PALE)
                k.put(k.ell(x, y, r * 0.2), b)
            elif kind == "bird":
                s = rng.choice([-1, 1])
                k.put(k.poly([(x - s * r * 0.4, y), (x - s * r * 1.05, y - r * 0.3), (x - s * r * 0.95, y + r * 0.22)]), b, "lines", s=r * 0.25)
                k.put(k.ell(x, y, r * 0.66, r * 0.66, 0, math.pi), a)
                k.put(k.ell(x + s * r * 0.45, y - r * 0.08, r * 0.3), a)
                k.put(k.poly([(x + s * r * 0.7, y - r * 0.2), (x + s * r * 1.02, y - r * 0.06), (x + s * r * 0.7, y + r * 0.06)]), b)
                k.put(k.ell(x - s * r * 0.12, y, r * 0.36, r * 0.36, 0, math.pi), b, "scales", s=r * 0.2)
                k.put(k.ell(x + s * r * 0.5, y - r * 0.12, r * 0.07), k.ink if luminance(a) > 0.3 else PALE)
            else:
                o = rng.uniform(0, 6)
                for q in range(3):
                    _leaf(k, x, y, r * 1.05, o + q * 2.094, greens[q % 2])
                k.put(k.ell(x, y, r * 0.17), a)
    for _ in range(int(150 * X * Y)):                                        # dots in the spaces that are left
        x, y = rng.uniform(0, X), rng.uniform(0, Y)
        d = min((math.hypot(x - a, y - b) - c * (1.75 if c >= 0.09 else 1.15) for a, b, c in got), default=1)
        if d > 0.012:
            k.put(k.ell(x, y, rng.uniform(0.006, 0.011)), rng.choice(cols))
            got.append((x, y, 0.012))
    seal(doc, W, H)
    title = "Big Folk Art Flowers With Patterned Petals, Leaves And Birds, Colorful Scandinavian Floral Background, Modern Botanical Print"
    return doc, _out("pattern_blooms", "Patterned Folk Flowers", title, ["Folk Art Flowers", "Patterned Floral Background", "Bold Scandinavian Flowers"],
                     "Large round flowers, two-tone leaves, berries and small birds fill the page, each with its own pattern.",
                     ["flowers", "floral", "folk art", "botanical", "leaves", "birds", "scandinavian", "pattern", "spring", "garden", "bold"], cols, ground)


# ---------------------------------------------------------------- still life
def pattern_still(rng, W, H, pal=None, hol=None):
    bg, ink, cols = rng.choice(SETS) if not hol else (hol.sky[1], hol.ink, hol.cols)
    cols = cols[:]
    doc = Doc(W, H, bg)
    doc.layer("Still life")
    k = Kit(doc, "Still life", ink)
    m = min(W, H)
    k.frame(0, 0, m, _page(W, H))
    X, Y = W / m, H / m
    wall, cloth = rng.sample(cols + [bg], 2)
    k.put(k.poly(_rect(0, 0, X, Y)), wall, rng.choice(["dots", "loops", "bars", "scales", None]), s=0.12, pc_=mix(wall, ink if luminance(wall) > 0.4 else PALE, 0.1))
    ty = Y * (0.72 if Y < 1.2 else 0.76)
    wx = X * rng.choice([0.3, 0.5, 0.7])                                     # a window or a round picture behind
    fc = _other(rng, cols, wall)
    top = ty - 0.6
    if hol or rng.random() < 0.6:
        k.put(k.box(wx - 0.25, top - 0.04, wx + 0.25, ty - 0.12, 0.25), fc)
        inner = k.box(wx - 0.215, top - 0.005, wx + 0.215, ty - 0.155, 0.215)
        sky = _other(rng, cols, wall, fc)
        k.put(inner, [mix(sky, PALE, 0.6), mix(sky, PALE, 0.25)])
        k.put(_clip(inner, k.ell(wx + 0.07, top + 0.16, 0.075), AND), _other(rng, cols, sky, fc))
        for q in range(3):
            k.put(_clip(inner, k.ell(wx - 0.18 + q * 0.18, ty - 0.1 + 0.03 * (q % 2), 0.2, 0.16), AND), cols[(q * 2 + 1) % len(cols)], PATS[q], s=0.05)
        if hol:                                                              # the view: the occasion's sky and trees
            k.put(inner, hol.sky)
            keep = k.clip
            k.clip = inner
            hx, hy, hu = k.cx, k.cy, k.U
            k.cx, k.cy = hx + (wx - 0.23) * hu, hy + top * hu
            hol.air(k, 0.46, 0.5)
            k.put(k.ell(0.1, 0.62, 0.32, 0.22), hol.ground)
            k.put(k.ell(0.42, 0.62, 0.3, 0.18), mix(hol.ground, cols[0], 0.15))
            for a, b, s_ in ((0.1, 0.43, 0.17), (0.34, 0.46, 0.2)):
                hol.tree(k, a, b, s_)
            k.cx, k.cy, k.clip = hx, hy, keep
        k.put(k.poly(_rect(wx - 0.008, top, wx + 0.008, ty - 0.13)), fc)
        k.put(k.poly(_rect(wx - 0.22, ty - 0.36, wx + 0.22, ty - 0.344)), fc)
    else:
        for q, r in enumerate((0.3, 0.24, 0.18)):
            k.put(k.ell(wx, ty - 0.35, r), (fc, mix(wall, PALE, 0.3), _other(rng, cols, wall, fc))[q])
    k.put(k.poly(_rect(0, ty, X, Y)), [cloth, mix(cloth, ink, 0.15)], rng.choice(["zig", "scales", "lines"]), s=0.1)
    k.put(k.poly(_rect(0, ty, X, ty + 0.02)), mix(cloth, PALE, 0.45))
    n = max(2, int(X / 0.09))
    for q in range(n + 1):                                                   # scalloped edge of the cloth
        k.put(k.ell(X * q / n, ty + 0.02, X / n / 2, X / n / 2.4, 0, math.pi), mix(cloth, PALE, 0.45))
    greens = sorted(cols, key=lambda c: -(int(c[3:5], 16) * 2 - int(c[1:3], 16) - int(c[5:7], 16) * 0.8))[:2]

    def turned(x, y, prof, c, pats, h):
        """A vessel turned on a wheel: profile of (height share, half width), with bands."""
        L = []
        N = 60
        for i in range(N + 1):
            t = i / N * (len(prof) - 1)
            j = min(len(prof) - 2, int(t))
            f = t - j
            w0, w1, w2, w3 = prof[max(0, j - 1)][1], prof[j][1], prof[j + 1][1], prof[min(len(prof) - 1, j + 2)][1]
            L.append((max(0.012, 0.5 * (2 * w1 + (w2 - w0) * f + (2 * w0 - 5 * w1 + 4 * w2 - w3) * f * f + (3 * w1 - w0 - 3 * w2 + w3) * f ** 3)), prof[j][0] + (prof[j + 1][0] - prof[j][0]) * (t - j)))
        S = k.poly([(x - w, y - v * h) for w, v in L] + [(x + w, y - v * h) for w, v in L[::-1]])
        k.put(S, c)
        c2, c3 = _other(rng, cols, c, wall), _other(rng, cols, c)
        a0, a1 = sorted(rng.sample([0.18, 0.3, 0.45, 0.6, 0.72], 2))
        k.put(_clip(S, k.poly(_rect(x - 1, y - a1 * h, x + 1, y - a0 * h)), AND), c2, rng.choice(pats), s=0.055)
        for v in (a0, a1):
            k.put(_clip(S, k.poly(_rect(x - 1, y - v * h - 0.006, x + 1, y - v * h + 0.006)), AND), c3)
        k.put(_clip(S, k.poly(_rect(x + 0.0, y - 2, x + 1, y + 1)), AND) and _clip(S, k.poly([(x + q, y - v * h) for q, v in L] + [(x + q * 0.62, y - v * h) for q, v in L[::-1]]), AND), mix(c, ink, 0.28))
        return L[-1][0]

    def vase(x, y, s):
        c = _other(rng, cols, wall, cloth)
        P_ = rng.choice([[(0, 0.055), (0.3, 0.12), (0.62, 0.1), (0.85, 0.04), (1, 0.055)], [(0, 0.07), (0.5, 0.115), (0.8, 0.05), (1, 0.075)], [(0, 0.05), (0.2, 0.055), (0.7, 0.09), (1, 0.08)], [(0, 0.08), (0.45, 0.1), (0.6, 0.035), (1, 0.035)]])
        h = rng.uniform(0.24, 0.32) * s
        nst = rng.choice([3, 4, 5])
        for q in range(nst):
            a = (q - (nst - 1) / 2) * 0.36 + rng.uniform(-0.05, 0.05)
            L = rng.uniform(0.2, 0.3) * s * (1.15 if abs(a) < 0.3 else 0.95)
            tx, tyy = x + math.sin(a) * L * 1.15, y - h - math.cos(a) * L
            nx, ny = math.cos(a) * 0.004, math.sin(a) * 0.004
            k.put(k.poly([(x - 0.004, y - h + 0.02), (tx - nx, tyy - ny), (tx + nx, tyy + ny), (x + 0.004, y - h + 0.02)]), greens[0])
            for z in (0.45, 0.65):
                _leaf(k, x + (tx - x) * z, y - h + (tyy - y + h) * z, 0.085 * s, -math.pi / 2 + a + (0.8 if z > 0.5 else -0.8), greens[q % 2], None)
        rng2 = [(q - (nst - 1) / 2) * 0.36 for q in range(nst)]
        for q, a in enumerate(rng2):
            L = 0.26 * s * (1.12 if abs(a) < 0.3 else 0.95)
            _bloom(k, rng, x + math.sin(a) * L * 1.15, y - h - math.cos(a) * L, rng.uniform(0.05, 0.066) * s, cols, (wall,))
        turned(x, y, [(v, w * s) for v, w in P_], c, PATS, h)

    def jug(x, y, s):
        c = _other(rng, cols, wall, cloth)
        d = rng.choice([-1, 1])
        k.put([q for q in k.ell(x + d * 0.105 * s, y - 0.14 * s, 0.062 * s, 0.075 * s)] + [k.ell(x + d * 0.105 * s, y - 0.14 * s, 0.04 * s, 0.053 * s)[0][::-1]], c)
        k.put(k.poly([(x - d * 0.04 * s, y - 0.24 * s), (x - d * 0.12 * s, y - 0.25 * s), (x - d * 0.05 * s, y - 0.19 * s)]), c)
        turned(x, y, [(0, 0.07 * s), (0.4, 0.115 * s), (0.8, 0.06 * s), (1, 0.07 * s)], c, PATS, 0.25 * s)

    def bowl(x, y, s):
        c = _other(rng, cols, wall, cloth)
        f = _other(rng, cols, wall, c)
        for q, (dx, dy) in enumerate(((-0.075, 0), (0.075, 0), (0, 0), (-0.04, -0.06), (0.045, -0.055))):
            fx, fy = x + dx * s, y - 0.115 * s + dy * s
            k.put(k.ell(fx, fy, 0.045 * s), f if q % 2 else mix(f, PALE, 0.25))
            k.put(_clip(k.ell(fx, fy, 0.045 * s), k.ell(fx + 0.03 * s, fy + 0.02 * s, 0.045 * s), AND), mix(f, ink, 0.2))
            _leaf(k, fx, fy - 0.04 * s, 0.035 * s, -0.7, greens[0])
        B = k.ell(x, y - 0.1 * s, 0.155 * s, 0.1 * s, 0, math.pi)
        k.put(k.poly(_rect(x - 0.05 * s, y - 0.02 * s, x + 0.05 * s, y)), mix(c, ink, 0.3))
        k.put(B, c, rng.choice(PATS), s=0.05)
        k.put(k.box(x - 0.165 * s, y - 0.112 * s, x + 0.165 * s, y - 0.093 * s), _other(rng, cols, c))

    def pear(x, y, s):
        c = _other(rng, cols, wall, cloth)
        B = _join(k.ell(x, y - 0.055 * s, 0.06 * s, 0.055 * s) + k.ell(x, y - 0.12 * s, 0.033 * s, 0.045 * s) + k.poly([(x - 0.056 * s, y - 0.075 * s), (x - 0.03 * s, y - 0.13 * s), (x + 0.03 * s, y - 0.13 * s), (x + 0.056 * s, y - 0.075 * s)]))
        k.put(B, c, "dots", s=0.035)
        k.put(_clip(B, k.poly(_rect(x, y - 1, x + 1, y + 1)), AND), mix(c, ink, 0.18))
        k.put(k.poly(_rect(x - 0.004, y - 0.19 * s, x + 0.004, y - 0.155 * s)), ink)
        _leaf(k, x, y - 0.17 * s, 0.05 * s, -0.5, greens[1])

    def cup(x, y, s):
        c = _other(rng, cols, wall, cloth)
        k.put(k.ell(x + 0.075 * s, y - 0.06 * s, 0.035 * s) + [k.ell(x + 0.075 * s, y - 0.06 * s, 0.02 * s)[0][::-1]], c)
        k.put(_clip(k.box(x - 0.07 * s, y - 0.2 * s, x + 0.07 * s, y, 0.05 * s), k.poly(_rect(x - 1, y - 0.105 * s, x + 1, y + 1)), AND), c, rng.choice(["bars", "zig", "dots"]), s=0.04)
        k.put(k.box(x - 0.1 * s, y - 0.006, x + 0.1 * s, y + 0.008), _other(rng, cols, c, cloth))
        for q in (-1, 0, 1):
            pts = [(x + q * 0.03 * s + 0.007 * math.sin(i * 0.55), y - 0.125 * s - i * 0.0045 * s) for i in range(16)]
            k.put(k.poly([(a - 0.003, b) for a, b in pts] + [(a + 0.003, b) for a, b in pts[::-1]]), mix(wall, PALE, 0.7))

    def cat(x, y, s):
        c = _other(rng, cols, wall, cloth)
        e = _other(rng, cols, c)
        pts = [(x + (0.09 + 0.075 * math.sin(i / 30 * 2.7)) * s, y - 0.012 * s - 0.15 * s * (i / 30)) for i in range(31)]
        k.put(k.poly([(a - 0.014 * s, b) for a, b in pts] + [(a + 0.014 * s, b) for a, b in pts[::-1]]), c)
        B = _clip(k.box(x - 0.09 * s, y - 0.25 * s, x + 0.1 * s, y + 0.1, 0.085 * s), k.poly(_rect(x - 1, y - 1, x + 1, y)), AND)
        k.put(B, c, rng.choice(["scales", "loops", "bars"]), s=0.05)
        for d in (-1, 1):
            k.put(k.poly([(x + d * 0.085 * s, y - 0.4 * s), (x + d * 0.012 * s, y - 0.335 * s), (x + d * 0.08 * s, y - 0.28 * s)]), c)
        k.put(k.box(x - 0.085 * s, y - 0.35 * s, x + 0.085 * s, y - 0.21 * s, 0.06 * s), c)
        for d in (-1, 1):
            k.put(k.ell(x + d * 0.036 * s, y - 0.285 * s, 0.021 * s), PALE)
            k.put(k.ell(x + d * 0.036 * s, y - 0.285 * s, 0.012 * s), ink)
        k.put(k.poly([(x - 0.012 * s, y - 0.258 * s), (x + 0.012 * s, y - 0.258 * s), (x, y - 0.243 * s)]), e)
        k.put(k.box(x - 0.055 * s, y - 0.212 * s, x + 0.055 * s, y - 0.195 * s), e)
    if hol:
        n = max(2, round(X / 0.7))
        for q in range(n):
            hol.swag(k, X * q / n, 0.015, X * (q + 1) / n, 0.015, 0.075, 1.5)
    # things stand in a row: tall ones first, then small ones in front
    big = [vase, jug, vase, cat]
    rng.shuffle(big)
    nb = max(2, round(X / 0.36))
    s0 = min(1.12, (ty - 0.02) / 0.68)
    lastf = None
    for q in range(nb):
        f = big[q % len(big)]
        if f is lastf and f is not vase:
            f = vase
        lastf = f
        f(min(X - 0.2, max(0.2, X * (q + 0.5) / nb + rng.uniform(-0.02, 0.02))), ty + 0.035, s0 * rng.uniform(0.92, 1.05))
    small = [bowl, pear, cup, pear]
    rng.shuffle(small)
    for q in range(nb + 1):
        x = X * q / nb if 0 < q < nb else (0.13 if q == 0 else X - 0.13)
        if hol and q % 4 != 1:
            hol.thing(k, x + rng.uniform(-0.02, 0.02), ty + rng.uniform(0.11, 0.15), s0 * rng.uniform(0.17, 0.21))
            continue
        small[q % len(small)](x + rng.uniform(-0.02, 0.02), ty + rng.uniform(0.1, 0.13), s0 * rng.uniform(0.95, 1.1))
    seal(doc, W, H)
    title = "Still Life With Vases, Flowers, Fruit And Patterned Tablecloth, Colorful Modern Folk Art Interior, Flat Geometric Kitchen Illustration"
    return doc, _out("pattern_still", "Patterned Still Life", title, ["Patterned Still Life", "Vases And Flowers", "Folk Art Table Scene"],
                     "Vases with folk flowers, jugs, fruit and cups on a patterned cloth in front of a round window.",
                     ["still life", "vase", "flowers", "fruit", "table", "interior", "kitchen", "folk art", "pattern", "home decor", "jug"], cols, wall)


STYLES = {"pattern_city": "Patterned city skyline", "pattern_blooms": "Patterned folk flowers", "pattern_still": "Patterned still life"}
GENERATORS = {k: globals()[k] for k in STYLES}
