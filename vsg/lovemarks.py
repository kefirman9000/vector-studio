"""Valentine's Day drawings, each made of flat pieces in a unit box: a list of (area, tone).

Tones: 0 main red, 1 rose, 2 pale pink, 3 leaf, 4 gold, 5 ink, 6 paper. Pieces are painted in order."""
import math

import pyclipper as pc

from .core import Path, Shape
from .logos import AND, K, SUB, TAU, P, clean_path, clip, drop, ell, flip, grow, join, lens, line, move, pie, rect, soft, turn
from .logos2 import _heart

RED, ROSE, PINK, LEAF, GOLD, INK, PAPER = range(7)

# (ground, tones)
SCHEMES = {
    "cream": ("#F5EBDD", ["#8E1F35", "#CF5164", "#E9B3B8", "#5E6B3C", "#C9963A", "#4F1319", "#FFFAF2"]),
    "blush": ("#F6DDE1", ["#A81C35", "#E0566A", "#F4BCC4", "#4F6B4A", "#D9A441", "#4F1319", "#FFFAF5"]),
    "burgundy": ("#6D1A2B", ["#E8566A", "#F2A0AC", "#F7CDD2", "#9DAF7A", "#E2B25A", "#2B0A10", "#F8EEE0"]),
    "chocolate": ("#4A2C2A", ["#E0524C", "#F08A8F", "#F6C6C0", "#A3A86B", "#E2B25A", "#24120F", "#F7E9D7"]),
    "pink": ("#FFC2CF", ["#D7263D", "#FF5D7D", "#FFDDE2", "#2F6B4F", "#FFB23E", "#5A0F24", "#FFF6F1"]),
    "blue": ("#CFE3EE", ["#C8263E", "#F0788C", "#F9C6CC", "#3E7C59", "#E9A23B", "#3A1420", "#FFF8EE"]),
    "butter": ("#FFE7A6", ["#D62F3A", "#F47C8C", "#FBC4C9", "#4E7D4A", "#F08A2C", "#4A1018", "#FFFDF2"]),
}


def blob(pts, n=14):
    """A smooth closed curve through the points."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, d = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for q in range(n):
            t = q / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return P(out)


def curve(pts, w, n=16):
    """A smooth open line through the points."""
    e = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i - 1:i + 3]
        for q in range(n):
            t = q / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return line(out + [pts[-1]], w)


def place(pieces, x=0.0, y=0.0, s=1.0, rot=0.0):
    return [(move(turn(p, rot), x, y, s), t) for p, t in pieces]


def heart(s=1.0, x=0.0, y=0.0, rot=0.0):
    return move(turn(_heart(1.0), rot), x, y, s)


def shapes(pieces, cx, cy, size, tones, rot=0.0):
    out = []
    f = lambda x, y: (cx + x * size, cy + y * size)
    for p, t in pieces:
        path = Path()
        for r in (turn(p, rot) if rot else p):
            if len(r) > 2:
                clean_path([(x / K, y / K) for x, y in r], path, f)
        if path.cmds:
            out.append(Shape(path, fill=tones.get(t, t), evenodd=True))
    return out


def shine(a, dx, dy, s=0.93):
    """The rim that is left when a shape is laid over itself a little to one side."""
    return clip(a, move(a, dx, dy, s), SUB)


# ---------------------------------------------------------------- the drawings
def bow(rng, c=RED, dark=None):
    dark = INK if dark is None else dark
    tail = P([(0.0, 0.0), (0.07, 0.02), (0.2, 0.2), (0.3, 0.46), (0.21, 0.42), (0.13, 0.49), (0.08, 0.24)])
    tail = clip(blob([(-0.02, -0.02), (0.08, 0.02), (0.18, 0.18), (0.24, 0.34), (0.32, 0.52), (0.14, 0.54), (0.1, 0.36), (0.04, 0.18)]), P([(0.36, 0.41), (0.36, 0.7), (0.0, 0.7), (0.06, 0.53), (0.2, 0.4)]), SUB)
    loop = blob([(0.03, -0.045), (0.16, -0.17), (0.34, -0.27), (0.46, -0.21), (0.475, -0.05), (0.42, 0.1), (0.3, 0.13), (0.15, 0.07), (0.03, 0.04)])
    hole = blob([(0.13, -0.035), (0.27, -0.13), (0.38, -0.155), (0.4, -0.05), (0.35, 0.035), (0.24, 0.035)])
    crease = [lens(0.12, -0.062, 0.15, 0.018, math.pi / 2 - 0.55), lens(0.12, 0.045, 0.12, 0.016, math.pi / 2 + 0.35)]
    fold = curve([(0.05, 0.06), (0.13, 0.2), (0.18, 0.37)], 0.012)
    half = [(tail, c), (fold, dark), (loop, c), (hole, dark), (join(*crease), dark)]
    out = []
    for p, t in half:
        out += [(p, t), (flip(p), t)]
    knot = soft(P([(-0.065, -0.085), (0.065, -0.085), (0.052, 0.0), (0.07, 0.085), (-0.07, 0.085), (-0.052, 0.0)]), 0.02)
    return out + [(grow(knot, 0.012), dark), (knot, c), (join(lens(-0.018, -0.005, 0.11, 0.013), lens(0.018, 0.005, 0.09, 0.012)), dark)]


def cherries(rng, c=RED):
    top = (0.06, -0.42)
    stems = join(curve([top, (-0.08, -0.24), (-0.2, 0.0)], 0.026), curve([top, (0.13, -0.2), (0.21, 0.07)], 0.026))
    a, b = heart(0.4, -0.21, 0.14, 0.16), heart(0.4, 0.22, 0.22, -0.14)
    leaf = turn(lens(0.0, -0.17, 0.34, 0.17), 1.25)
    leaf = move(leaf, 0.08, -0.41)
    vein = curve([(0.1, -0.405), (0.2, -0.45), (0.33, -0.485)], 0.012)
    small = move(turn(lens(0.0, -0.1, 0.2, 0.11), -1.0), 0.04, -0.41)
    glow = lambda x, y, r: join(ell(x - 0.085, y - 0.06, 0.022, 0.05, rot=0.6), ell(x - 0.052, y - 0.115, 0.014))
    return [(leaf, LEAF), (small, LEAF), (vein, PAPER), (stems, LEAF), (soft(rect(top[0] - 0.045, top[1] - 0.024, top[0] + 0.045, top[1] + 0.016), 0.014), LEAF),
            (a, c), (b, c), (glow(-0.21, 0.16, 0), PAPER), (glow(0.22, 0.24, 0), PAPER)]


def strawberry(rng, c=RED):
    b = join(heart(0.86, 0, 0.09))
    b = [[(int(u * 0.93), v) for u, v in r] for r in b]
    seeds = []
    for j, y in enumerate((-0.09, 0.03, 0.15, 0.27)):
        for i in range(-3, 4):
            x = (i + (0.5 if j % 2 else 0)) * 0.125
            s = drop(x, y, 0.0125, 0.028)
            if not clip(grow(s, 0.045), b, SUB):
                seeds.append(s)
    cap = [turn(lens(0, -0.13, 0.25, 0.1), t, 0, 0) for t in (-2.15, -1.55, -0.85, 0.85, 1.55, 2.15)]
    cap = move(join(*cap, ell(0, 0, 0.06)), 0, -0.24)
    stem = curve([(0, -0.24), (0.015, -0.36), (0.075, -0.45)], 0.034)
    return [(b, c), (shine(b, -0.02, -0.028, 0.985), "deep"), (join(*seeds), GOLD), (cap, LEAF), (stem, LEAF)]


def letter(rng, c=PAPER):
    w, h = 0.46, 0.31
    box = rect(-w, -h, w, h, 0.035)
    edge = 0.013
    flap = soft(P([(-w + 0.01, -h), (w - 0.01, -h), (0.03, 0.075), (-0.03, 0.075)]), 0.03)
    lo = join(line([(-w + 0.03, h - 0.03), (-0.1, -0.02)], edge), line([(w - 0.03, h - 0.03), (0.1, -0.02)], edge))
    seal = join(ell(0, 0.055, 0.118), *[ell(0.108 * math.cos(q * TAU / 9), 0.055 + 0.108 * math.sin(q * TAU / 9), 0.032) for q in range(9)])
    return [(grow(box, 0.013), INK), (box, c), (lo, INK), (clip(grow(flap, 0.013), box, AND), INK), (clip(flap, box, AND), PINK), (seal, RED), (heart(0.13, 0, 0.055), PAPER)]


def rose(rng, c=RED, stem=False):
    """Seen from the front: rings of petals, each laid over the one before, wound up in the middle."""
    out = []
    o = rng.uniform(0, TAU)
    dark = "deep"
    for R, r, n, k in ((0.27, 0.2, 6, 0), (0.185, 0.165, 5, 1), (0.105, 0.125, 4, 0), (0.045, 0.085, 3, 1)):
        for q in range(n):
            t = o + TAU * q / n
            pet = ell(R * math.cos(t), R * math.sin(t), r, r * 0.9, rot=t + math.pi / 2)
            out += [(grow(pet, 0.013), dark), (pet, c if (q + k) % 2 or n % 2 else c)]
        o += 0.62
    curl = [(0.075 * (1 - q / 34) * math.cos(o + q * 0.33), 0.075 * (1 - q / 34) * math.sin(o + q * 0.33)) for q in range(32)]
    out += [(ell(0, 0, 0.09), c), (line(curl, 0.014), dark)]
    whole = join(*[p for p, _ in out])
    lv = [turn(lens(0, -0.42, 0.28, 0.17), t) for t in (0.5, 2.3, 4.4)]
    mid = [turn(line([(0, -0.3), (0, -0.52)], 0.01), t) for t in (0.5, 2.3, 4.4)]
    out = [(p, LEAF) for p in lv] + [(p, PAPER) for p in mid] + out
    return [(move(p, 0, 0, 0.92), t) for p, t in out]


def arrow_heart(rng, c=RED):
    t = -0.52
    h = heart(0.82)
    shaft = turn(rect(-0.56, -0.017, 0.5, 0.017), t)
    front = clip(shaft, turn(rect(-0.12, -0.2, 0.9, 0.2), t), AND)
    tip = turn(soft(P([(0.62, 0), (0.44, -0.09), (0.48, 0), (0.44, 0.09)]), 0.008), t)
    fl = []
    for q in range(3):
        x = -0.57 + q * 0.055
        fl += [P([(x, 0), (x - 0.06, -0.085), (x - 0.015, -0.085), (x + 0.045, 0)]), P([(x, 0), (x - 0.06, 0.085), (x - 0.015, 0.085), (x + 0.045, 0)])]
    slot = turn(soft(P([(-0.13, -0.034), (0.02, -0.024), (0.02, 0.024), (-0.13, 0.034)]), 0.02), t)
    return [(shaft, INK), (turn(join(*fl), t), GOLD), (h, c), (clip(h, move(h, -0.035, -0.045, 1.0), SUB), "deep"), (slot, "deep"), (clip(front, turn(rect(-0.09, -0.2, 0.9, 0.2), t), AND), INK), (tip, INK),
            (join(ell(-0.2, -0.17, 0.03, 0.07, rot=0.7), ell(-0.125, -0.245, 0.02)), PAPER)]


def lock(rng, c=RED):
    h = heart(0.82, 0, 0.13)
    sh = clip(join(ell(0, -0.2, 0.235), rect(-0.235, -0.2, 0.235, 0.05)), join(ell(0, -0.2, 0.155), rect(-0.155, -0.2, 0.155, 0.3)), SUB)
    hole = join(ell(0, 0.06, 0.065), soft(P([(-0.028, 0.08), (0.028, 0.08), (0.055, 0.25), (-0.055, 0.25)]), 0.012))
    studs = [ell(x, y, 0.018) for x, y in ((-0.25, -0.03), (0.25, -0.03), (-0.3, 0.09), (0.3, 0.09), (-0.2, 0.22), (0.2, 0.22), (0, 0.38))]
    return [(sh, GOLD), (h, c), (clip(h, move(h, -0.03, -0.035, 1.0), SUB), "deep"), (join(*studs), GOLD), (grow(hole, 0.022), GOLD), (hole, INK)]


def key(rng, c=GOLD):
    r = clip(heart(0.42, 0, -0.27), heart(0.21, 0, -0.275), SUB)
    a = join(r, rect(-0.03, -0.12, 0.03, 0.46, 0.012), rect(-0.06, -0.085, 0.06, -0.045, 0.012), rect(-0.05, -0.02, 0.05, 0.015, 0.01), rect(0, 0.27, 0.15, 0.32, 0.008), rect(0, 0.37, 0.12, 0.42, 0.008), rect(0.1, 0.27, 0.15, 0.36, 0.008))
    return [(a, c), (heart(0.13, 0, -0.275), RED)]


def balloon(rng, c=RED):
    h = heart(0.74, 0, -0.14)
    return [(curve([(0, 0.24), (0.04, 0.33), (-0.035, 0.42), (0.02, 0.52)], 0.012), INK), (soft(P([(0, 0.18), (0.04, 0.25), (-0.04, 0.25)]), 0.006), c), (h, c), (clip(h, move(h, -0.03, -0.035, 1.0), SUB), "deep"),
            (join(ell(-0.2, -0.27, 0.028, 0.065, rot=0.7), ell(-0.13, -0.345, 0.018)), PAPER)]


def lips(rng, c=RED):
    up = blob([(-0.48, 0.0), (-0.3, -0.13), (-0.12, -0.225), (0, -0.17), (0.12, -0.225), (0.3, -0.13), (0.48, 0.0), (0.24, 0.0), (0.08, 0.01), (0, 0.03), (-0.08, 0.01), (-0.24, 0.0)])
    lo = blob([(-0.45, 0.02), (-0.24, 0.055), (0, 0.07), (0.24, 0.055), (0.45, 0.02), (0.3, 0.19), (0.12, 0.265), (0, 0.27), (-0.12, 0.265), (-0.3, 0.19)])
    marks = [lens(x, y, L, 0.012, r) for x, y, L, r in ((-0.2, -0.09, 0.1, 0.3), (-0.1, -0.11, 0.12, 0.12), (0.1, -0.11, 0.12, -0.12), (0.2, -0.09, 0.1, -0.3), (-0.2, 0.13, 0.1, -0.3), (-0.07, 0.16, 0.13, -0.08), (0.07, 0.16, 0.13, 0.08), (0.2, 0.13, 0.1, 0.3))]
    return [(clip(join(up, lo), join(*marks), SUB), c)]


def glasses(rng, c=RED):
    """Two wine glasses that touch, with hearts jumping out."""
    bowl = join(clip(ell(0, -0.19, 0.155, 0.23), rect(-1, -1, 1, -0.29), SUB))
    inner = clip(grow(bowl, -0.02), rect(-1, -1, 1, -0.17), SUB)
    rim = rect(-0.139, -0.31, 0.139, -0.285)
    g = [(bowl, PAPER), (inner, c), (lens(-0.082, -0.1, 0.14, 0.022, 0.22), PINK), (rect(-0.013, 0.03, 0.013, 0.32), PAPER), (join(soft(P([(-0.12, 0.34), (0.12, 0.34), (0.03, 0.295), (-0.03, 0.295)]), 0.008)), PAPER)]
    del rim
    out = place(g, -0.2, 0.12, 1.12, 0.24) + place(g, 0.2, 0.12, 1.12, -0.24)
    for x, y, s, r, t in ((0.0, -0.41, 0.13, 0.0, c), (-0.15, -0.36, 0.08, -0.4, ROSE), (0.15, -0.37, 0.09, 0.4, ROSE), (-0.05, -0.29, 0.05, -0.3, ROSE), (0.07, -0.285, 0.045, 0.3, c)):
        out.append((heart(s, x, y - 0.02, r), t))
    return out


def ring(rng, c=RED):
    band = clip(ell(0, 0.17, 0.3), ell(0, 0.17, 0.235), SUB)
    h = heart(0.42, 0, -0.24)
    cut = join(line([(-0.2, -0.29), (0.2, -0.29)], 0.01), line([(-0.09, -0.29), (0, -0.08)], 0.01), line([(0.09, -0.29), (0, -0.08)], 0.01))
    left = clip(h, P([(-1, -0.29), (-0.09, -0.29), (0, 0.0), (-1, 0.0)]), AND)
    rays = join(*[line([(0.29 * math.cos(t), -0.24 + 0.27 * math.sin(t)), (0.35 * math.cos(t), -0.24 + 0.33 * math.sin(t))], 0.018) for t in (-2.6, -2.05, -1.57, -1.09, -0.54)])
    return [(band, GOLD), (soft(P([(-0.1, -0.1), (0.1, -0.1), (0.05, 0.0), (-0.05, 0.0)]), 0.012), GOLD), (h, c), (left, ROSE), (clip(cut, h, AND), PAPER), (rays, GOLD)]


def birds(rng, c=RED):
    """Two small birds on a branch, beak to beak."""
    def one(col, wing):
        body = blob([(-0.045, -0.145), (-0.11, -0.2), (-0.2, -0.19), (-0.255, -0.1), (-0.29, 0.03), (-0.36, 0.15), (-0.3, 0.17), (-0.2, 0.185), (-0.09, 0.12), (-0.05, 0.0), (-0.06, -0.08)])
        tail = soft(P([(-0.27, 0.06), (-0.22, 0.17), (-0.42, 0.37), (-0.47, 0.32), (-0.45, 0.28)]), 0.01)
        w = turn(drop(0, 0, 0.082, 0.24), -2.35)
        w = move(w, -0.185, 0.01)
        belly = clip(grow(body, -0.006), ell(-0.045, 0.05, 0.1, 0.16), AND)
        return [(tail, wing), (body, col), (belly, PINK), (w, wing), (ell(-0.135, -0.12, 0.015), INK), (P([(-0.052, -0.155), (-0.052, -0.095), (0.0, -0.12)]), GOLD)]
    a = one(c, "deep")
    b = [(flip(p), t) for p, t in one(ROSE, c)]
    br = curve([(-0.5, 0.25), (-0.2, 0.2), (0.15, 0.215), (0.5, 0.17)], 0.03)
    lv = join(*[lens(x, y, 0.15, 0.07, r) for x, y, r in ((-0.33, 0.3, 0.6), (0.05, 0.29, -0.5), (0.36, 0.27, 0.6), (0.46, 0.09, 0.5))])
    return [(br, INK), (lv, LEAF)] + a + b + [(heart(0.17, 0, -0.33), c), (heart(0.075, 0.15, -0.38, 0.3), ROSE), (heart(0.06, -0.14, -0.4, -0.3), ROSE)]


def bouquet(rng, c=RED):
    out = []
    for x in (-0.12, -0.04, 0.04, 0.12):
        out.append((line([(x * 1.7, -0.1), (x * 0.25, 0.22), (-x * 0.7, 0.5)], 0.018), LEAF))
    for t in (-1.25, -0.8, 0.8, 1.25):
        out.append((move(turn(lens(0, -0.2, 0.3, 0.12), t), 0, -0.02), LEAF))
    wrap = P([(-0.27, -0.03), (0.27, -0.03), (0.045, 0.27), (0.1, 0.42), (-0.1, 0.42), (-0.045, 0.27)])
    out += [(wrap, PAPER), (P([(-0.27, -0.03), (0.02, -0.03), (0.0, 0.27), (-0.045, 0.27)]), PINK)]
    for x, y, s, cc in ((-0.2, -0.12, 0.27, ROSE), (0.2, -0.12, 0.27, ROSE), (0, -0.3, 0.27, ROSE), (-0.11, -0.24, 0.29, c), (0.12, -0.24, 0.29, c), (0, -0.08, 0.33, c)):
        out += [p for p in place(rose(rng, cc), x, y, s) if p[1] not in (LEAF, PAPER)]
    return out + place(bow(rng, GOLD, INK), 0, 0.26, 0.36)


ALL = {"bow": (bow, "Ribbon Bow"), "cherries": (cherries, "Heart Cherries"), "strawberry": (strawberry, "Heart Strawberry"), "letter": (letter, "Love Letter"), "rose": (rose, "Rose"), "arrow": (arrow_heart, "Heart With Arrow"),
       "lock": (lock, "Heart Lock"), "key": (key, "Heart Key"), "balloon": (balloon, "Heart Balloon"), "lips": (lips, "Lips"), "glasses": (glasses, "Wine Glasses"), "ring": (ring, "Heart Ring"), "birds": (birds, "Love Birds"), "bouquet": (bouquet, "Rose Bouquet")}
