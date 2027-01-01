"""Valentine's Day: block-print hearts, animal couples, love hills, folk hearts, chocolate boxes, retro posters, sticker sets and
seamless patterns. The drawings come from lovemarks.py; the colours are deep reds, blush, chocolate and cream."""
import math

from .core import Doc, Shape, circle, luminance, mix, rect as box_path
from . import lovemarks as L
from .logos import AND, K, SUB, TAU, UNI, P, clip, drop, ell, grow, join, lens, line, move, rect, soft, turn
from .lovemarks import GOLD, INK, LEAF, PAPER, PINK, RED, ROSE, SCHEMES, blob, curve, heart, place, shapes

TAGS = ["valentine", "valentines day", "love", "heart", "romantic", "february"]


def _tones(t):
    d = dict(enumerate(t))
    d["deep"] = mix(t[RED], t[INK], 0.45)
    return d


def _scheme(rng, *names):
    g, t = SCHEMES[rng.choice(names or list(SCHEMES))]
    return g, _tones(t)


def _add(doc, layer, sh):
    for s in sh:
        doc.add(layer, s)


def _info(style, subject, motifs, tags, title, shorts, desc, cols, bg, kind="background", **extra):
    d = {"kind": kind, "style": style, "subject": subject, "motifs": [m.lower() for m in motifs], "tags": TAGS + tags, "colors": [c for c in dict.fromkeys(cols) if c != bg][:8], "bg": bg,
         "size_class": "scene", "title_parts": (title, shorts, desc), "must": ["valentine", "love"], "themed": True}
    d.update(extra)
    return d


def _grid(rng, W, H, counts):
    m, n = min(W, H), rng.choice(counts)
    nx, ny = (max(1, round(W / m * n)), n) if W >= H else (n, max(1, round(H / m * n)))
    return nx, ny, W / nx, H / ny


# ---------------------------------------------------------------- block print
def _rough(a, rng, amp=0.0032):
    """Edges cut by hand: small flat facets that wander a little."""
    f = [(rng.uniform(9, 40), rng.uniform(9, 40), rng.uniform(0, TAU)) for _ in range(5)]
    out = []
    for r in a:
        pts, n = [], len(r)
        left = 0.0
        for i in range(n):
            (x0, y0), (x1, y1) = r[i], r[(i + 1) % n]
            d = math.hypot(x1 - x0, y1 - y0) / K
            s = left
            while s < d:
                pts.append((x0 + (x1 - x0) * s / max(d, 1e-9), y0 + (y1 - y0) * s / max(d, 1e-9)))
                s += rng.uniform(0.008, 0.02)
            left = s - d
        q = []
        for x, y in pts:
            dx = sum(math.sin(u * x / K + v * y / K + p) for u, v, p in f) / 5
            dy = sum(math.cos(v * x / K - u * y / K + p) for u, v, p in f) / 5
            q.append((int(x + (dx * 2 + rng.uniform(-0.6, 0.6)) * amp * K), int(y + (dy * 2 + rng.uniform(-0.6, 0.6)) * amp * K)))
        if len(q) > 2:
            out.append(q)
    return out


def _flat(area, cx, cy, size, col):
    from .core import Path
    p = Path()
    for r in area:
        for i, (x, y) in enumerate(r):
            (p.M if i == 0 else p.L)(cx + x / K * size, cy + y / K * size)
        p.Z()
    return Shape(p, fill=col, evenodd=True)


def _wedge(x, y, n, w, rot):
    """One cut of the gouge: pointed where it goes in, wider where it leaves."""
    return turn(P([(x - w * 0.12, y - n / 2), (x + w * 0.12, y - n / 2), (x + w / 2, y + n * 0.36), (x + w * 0.2, y + n / 2), (x - w * 0.24, y + n * 0.47), (x - w / 2, y + n * 0.33)]), rot, x, y)


def _sprig(n, L_, w, rot=0.0, x=0.0, y=0.0):
    a = [line([(0, 0), (0, -L_)], 0.014)]
    for q in range(n):
        v = -L_ * (0.22 + 0.66 * q / max(1, n - 1))
        s = 1 - 0.35 * q / n
        a += [turn(lens(0, v - w * s, w * 2 * s, w * 0.8 * s), t, 0, v) for t in (-0.85, 0.85)]
    a.append(lens(0, -L_ - w * 0.8, w * 2, w * 0.75))
    return move(turn(join(*a), rot), x, y)


def _flower(n, r, x=0.0, y=0.0, o=0.0):
    return join(*[turn(drop(x, y - r * 0.62, r * 0.27, r * 0.52, math.pi), o + TAU * q / n, x, y) for q in range(n)], ell(x, y, r * 0.17))


def _cut_heart(rng, s=0.98):
    """A folk heart as one block of ink: the drawing is what has been cut away."""
    h = heart(s, 0, 0.0)
    kind = rng.choice(["sprigs", "flower", "eye", "birds", "rays"])
    inner = grow(h, -0.05)
    cut = [clip(inner, grow(inner, -0.013), SUB)] if rng.random() < 0.6 else []
    if kind == "sprigs":
        cut += [_sprig(5, 0.44, 0.052, 0, 0, 0.32), _sprig(4, 0.3, 0.045, -0.62, -0.08, 0.17), _sprig(4, 0.3, 0.045, 0.62, 0.08, 0.17)]
    elif kind == "flower":
        cut += [_flower(8, 0.19, 0, -0.06), _sprig(3, 0.17, 0.035, math.pi, 0, 0.13)]
        for t in (-1, 1):
            cut += [_flower(6, 0.085, t * 0.29, -0.2), turn(lens(t * 0.23, 0.05, 0.17, 0.06), t * 0.75, t * 0.23, 0.05), turn(lens(t * 0.13, 0.19, 0.13, 0.045), t * 0.5, t * 0.13, 0.19)]
    elif kind == "eye":
        for f in (0.68, 0.42):
            b = heart(s * f, 0, 0.0)
            cut.append(clip(b, heart(s * (f - 0.09), 0, 0.0), SUB))
        cut.append(heart(s * 0.2, 0, 0))
        for i in range(0, 160, 8):
            t = TAU * i / 160
            f = 0.84
            cut.append(ell(s * f * 0.0305 * 16 * math.sin(t) ** 3, -s * f * 0.0305 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 0.03 * s * f, 0.014))
    elif kind == "birds":
        for t in (-1, 1):
            b = blob([(0.05, -0.12), (0.12, -0.17), (0.18, -0.1), (0.29, -0.13), (0.36, -0.22), (0.35, -0.06), (0.24, 0.05), (0.12, 0.05), (0.06, -0.03)])
            b = clip(b, join(turn(lens(0.2, -0.03, 0.15, 0.05), 1.1, 0.2, -0.03), ell(0.12, -0.115, 0.012)), SUB)
            cut.append(b if t > 0 else [[(-u, v) for u, v in r][::-1] for r in b])
        cut += [_sprig(4, 0.23, 0.04, 0, 0, 0.36), heart(0.1, 0, -0.17)]
    else:
        for q in range(22):
            t = TAU * q / 22
            L_ = 0.34 + 0.05 * (q % 2)
            cut.append(clip(turn(_wedge(0, -L_ * 0.72, L_ * 0.55, 0.03, math.pi), t, 0, 0), inner, AND))
        cut.append(clip(heart(0.27), heart(0.16), SUB))
    a = h
    for c in cut:
        a = clip(a, c, SUB)
    nicks = []                                                                # small cuts along the rim
    for i in range(6, 160, 10):
        if rng.random() < 0.55 and kind != "eye":
            t = TAU * i / 160
            nicks.append(ell(s * 0.92 * 0.488 * math.sin(t) ** 3, -s * 0.92 * 0.0305 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 0.027 * s, 0.009))
    return clip(a, join(*nicks), SUB) if nicks else a


def _cut_motif(rng, name):
    """The other drawings as one block of ink: every later piece leaves a gap in the ones under it."""
    ps = L.ALL[name][0](rng)
    ink = []
    dark = {INK, "deep"} if name not in ("birds", "arrow", "glasses") else set()
    for p, t in ps:
        if t == PAPER or t in dark or (t == GOLD and name in ("strawberry", "lock") and ink):
            ink = clip(ink, p, SUB)
        else:
            ink = clip(clip(ink, grow(p, 0.014), SUB), p, UNI) if ink else p
    return ink


def love_print(rng, W, H, pal=None):
    """A grid of linocut blocks, inked in two or three colours."""
    bg, t = _scheme(rng, "cream", "blush", "cream", "butter", "blue")
    paper = mix(bg, "#FFFFFF", 0.35)
    inks = rng.sample([t[RED], t[INK], t[ROSE], t[LEAF], t[GOLD]], 5)
    inks = [t[RED]] + [c for c in inks if c != t[RED]][:2]
    doc = Doc(W, H, paper)
    doc.layer("Prints")
    nx, ny, w, h = _grid(rng, W, H, [1, 2, 2, 2, 3])
    n = nx * ny
    names = rng.sample(["cherries", "rose", "bow", "strawberry", "birds", "arrow", "lock"], 7)
    U = min(w, h)
    pad = 0.05 * (1 if n > 1 else 0.6)
    used = []
    for i in range(n):
        gx, gy = i % nx, i // nx
        cx, cy = (gx + 0.5) * w, (gy + 0.5) * h
        c = inks[(gx + gy * 2) % 3]
        solid = (gx + gy) % 2 == 0
        a, b = w / U / 2 - pad, h / U / 2 - pad
        folk = n == 1 or (gx + gy) % 2 == 0 or rng.random() < 0.25
        m = _cut_heart(rng) if folk else _cut_motif(rng, names[len(used) % 7])
        if not folk:
            used.append(names[len(used) % 7])
        m = move(m, 0, 0.0, 0.8 if folk else 0.76)
        if solid:                                                            # the block is printed and the motif stays paper
            tile = rect(-a, -b, a, b)
            halo = grow(m, 0.02)
            chat = []
            for _ in range(int(260 * a * b * 4)):                            # gouge marks left around the drawing
                x, y = rng.uniform(-a, a), rng.uniform(-b, b)
                r = math.atan2(y, x) + math.pi / 2 + rng.uniform(-0.3, 0.3)
                chat.append(_wedge(x, y, rng.uniform(0.03, 0.07), rng.uniform(0.004, 0.009), r))
            tile = clip(tile, clip(join(*chat), grow(m, 0.035), SUB), SUB)
            whole = grow(grow(m, 0.05), -0.05)
            whole = [r for r in whole if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(r, r[1:] + r[:1])) > 0]
            tile = clip(tile, grow(whole, 0.016), SUB)
            doc.add("Prints", _flat(_rough(tile, rng), cx, cy, U, c))
            doc.add("Prints", _flat(_rough(m, rng, 0.0022), cx, cy, U, inks[(gx + gy * 2 + 1) % 3] if n > 1 else t[RED] if c != t[RED] else t[ROSE]))
            del halo
        else:
            doc.add("Prints", _flat(_rough(m, rng, 0.0026), cx, cy, U, c))
            mark = []
            for _ in range(int(70 * a * b * 4)):                             # stray ink where the block was cleared
                x, y = rng.uniform(-a, a), rng.uniform(-b, b)
                mark.append(_wedge(x, y, rng.uniform(0.03, 0.06), rng.uniform(0.003, 0.007), math.atan2(y, x) + math.pi / 2 + rng.uniform(-0.3, 0.3)))
            doc.add("Prints", _flat(_rough(clip(join(*mark), grow(m, 0.06), SUB), rng, 0.001), cx, cy, U, c))
    what = ["Folk Hearts"] + [L.ALL[q][1] for q in dict.fromkeys(used)][:2]
    title = f"Linocut Valentine Hearts, {', '.join(what[1:]) + ', ' if used else ''}Handmade Block Print Look In Deep Red, Rustic Folk Art Love Illustration"
    return doc, _info("love_print", "Linocut Valentine Hearts", what, ["linocut", "block print", "handmade", "folk art", "rustic", "stamp", "hand carved", "texture"], title,
                      ["Block Print Hearts", "Linocut Love Prints", "Handmade Valentine Hearts"], "Folk hearts and small love drawings that look cut from lino and printed by hand.", inks, paper)


# ---------------------------------------------------------------- animal couples
def love_beasts(rng, W, H, pal=None):
    from .geoart import _page, _polys
    from .geoart3 import _rect
    from .geoart12 import Kit, _beast, _heart_at
    from .retro3d import seal
    bg, t = _scheme(rng, "blush", "pink", "blue", "butter", "burgundy", "cream")
    ink = t[INK]
    fur = [["#E8743C", "#F2B04A"], ["#8A5A44", "#C98A5E"], ["#6B7FA3", "#A9BBD6"], ["#F0A7B4", "#D9596E"], ["#4F8A7A", "#9CC9B4"], ["#7A4A78", "#C08ABF"]]
    doc = Doc(W, H, bg)
    doc.layer("Couples")
    k = Kit(doc, "Couples", ink)
    nx, ny, w, h = _grid(rng, W, H, [1, 1, 2, 2])
    kinds = ["cat", "fox", "rabbit", "bear", "owl", "tiger", "lion"]
    rng.shuffle(kinds)
    grounds = [c for c in (bg, t[RED], t[ROSE], t[PINK], t[GOLD], t[LEAF])]
    used, last = [], None
    if nx * ny > 1:
        w, h = W / nx, H / ny
    for i in range(nx * ny):
        x, y = (i % nx) * w, (i // nx) * h
        kind = kinds[i % 7]
        used.append(kind)
        U = min(w * 0.84, h * 0.94)
        mid = max(h * 0.56, h - U * 0.62)
        g = grounds[(i % nx + (i // nx) * (nx % len(grounds) or 1) + i // nx) % len(grounds)]
        if g == last:
            g = grounds[(grounds.index(g) + 1) % 6]
        last = g
        cell = _polys([_rect(x, y, x + w, y + h)])
        k.frame(x + w / 2, y + h / 2, min(w, h), cell)
        k.put(cell, g)
        hc = rng.choice([c for c in (t[RED], t[ROSE], t[PINK], t[PAPER]) if c != g and abs(luminance(c) - luminance(g)) > 0.06] or [t[PAPER]])
        s = 0.99
        for q, f in enumerate((1.0, 0.86) if rng.random() < 0.5 else (1.0,)):
            k.put(_heart_at(k, 0, 0.0, s * f), hc if q == 0 else mix(hc, g, 0.35))
        a0, b0 = w / min(w, h) / 2, h / min(w, h) / 2                        # small hearts in the space above
        for q in range(-4, 5):
            for z in range(-6, 1):
                a, b = (q + 0.5 * (z % 2)) * 0.15, z * 0.115
                if abs(a) < a0 - 0.03 and b > -b0 + 0.03 and not (abs(a) < 0.5 and b > -0.42 - 0.02):
                    k.put(_heart_at(k, a, b, 0.05 if (q + z) % 2 else 0.032), hc)
        pair = rng.sample(fur, 2)
        for side, (a, b) in zip((-1, 1), pair):
            k.frame(x + w / 2 + side * U * 0.295, y + mid, U, cell)
            cols = [a, b, t[GOLD] if kind not in ("rabbit", "bear", "lion") else t[RED] if kind == "lion" else mix(t[LEAF], ink, 0.12), "#D7485C" if kind != "lion" else mix(t[LEAF], ink, 0.3)]
            state = _Fixed(rng, cols, a)
            _beast(k, state, cols + [t[GOLD], t[LEAF]], kind)
        k.frame(x + w / 2, y + mid, U, cell)
        k.put(_heart_at(k, 0, -0.47 if kind != "rabbit" else -0.4, 0.17), t[RED] if hc not in (t[RED], t[ROSE]) else t[PAPER])
    seal(doc, W, H)
    N = {"cat": "Cats", "fox": "Foxes", "rabbit": "Bunnies", "bear": "Bears", "owl": "Owls", "tiger": "Tigers", "lion": "Lions", "frog": "Frogs"}
    who = [N[q] for q in dict.fromkeys(used)]
    title = f"Cute {', '.join(who[:3])} In Love, Patterned Animal {'Couple' if len(used) == 1 else 'Couples'} On Hearts, Colorful Folk Art Valentine Illustration For Cards And Kids"
    return doc, _info("love_beasts", f"{who[0]} In Love", who, ["animals", "couple", "cute", "folk art", "pets", "together", "greeting card", "kids"], title,
                      [f"{who[0]} Couple", "Animal Couples In Love", "Cute Valentine Animals"], "Animal couples side by side in front of big hearts, each part filled with its own pattern.", [t[RED], t[ROSE], t[GOLD]] + [c for p in fur[:3] for c in p], bg)


class _Fixed:
    """A random source for _beast that always deals the given colours in order, so a couple keeps its own coats."""

    def __init__(self, rng, cols, first):
        self.r, self.cols = rng, cols

    def sample(self, seq, n):
        return list(self.cols[:4]) if n == 4 and seq and seq[0] == self.cols[0] else self.r.sample(seq, n)

    def __getattr__(self, k):
        return getattr(self.r, k)


LOVE_LAND = [("#4F1319", ["#FBE3DC", "#F6B8B4"], "#C4283E", ["#8E1F35", "#D9596E", "#F0A08E", "#E9A94B", "#6E7F4E", "#F4BCC4"]), ("#2B0A1C", ["#4A1638", "#C4486A"], "#FFD27A", ["#8A1F4A", "#E0566A", "#F2A0AC", "#5C2A6A", "#F08A5C", "#B83058"]),
             ("#3A1420", ["#D6EAF2", "#FBE4DF"], "#E0405E", ["#C8263E", "#F0788C", "#3E7C74", "#F2B45A", "#8A2A4A", "#F9B7BE"]), ("#4A1018", ["#FFF1C9", "#FFCFB0"], "#E23B4A", ["#D62F3A", "#F47C8C", "#4E7D5A", "#F0922C", "#9A2440", "#F8B0A8"])]


def love_hills(rng, W, H, pal=None):
    from .geoart12 import pattern_hills
    doc, info = pattern_hills(rng, W, H, love=LOVE_LAND)
    title = "Valentine Countryside With Heart Trees And Hot Air Balloons, Patterned Hills Under A Big Heart Sun, Romantic Folk Art Landscape"
    return doc, _info("love_hills", "Heart Tree Hills", ["heart trees", "hot air balloons", "hills"], ["landscape", "hills", "hot air balloon", "trees", "countryside", "folk art", "whimsical"], title,
                      ["Heart Tree Landscape", "Romantic Patterned Hills", "Heart Balloon Countryside"], "Round patterned hills with heart-shaped trees, small houses and heart hot-air balloons.", info["colors"], info["bg"])


# ---------------------------------------------------------------- folk hearts
def _ornate(rng, t, base):
    """One richly decorated heart, the same on both sides: rays or flames behind, then rims, flowers and leaves."""
    h = soft(heart(0.72, 0, 0.03), 0.014)
    main, rim, third = base
    out = []
    top = rng.choice(["flames", "crown", "flowers"])
    back = rng.choice(["rays", "petals", "scallops"])

    def at(q, s):
        a = TAU * q
        return s * 0.488 * math.sin(a) ** 3, -s * 0.0305 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - 0.03 * s + 0.03

    def even(n, s):                                                           # points an equal way apart round the heart
        pts = [at(q / 720, s) for q in range(721)]
        d = [0.0]
        for a, b in zip(pts, pts[1:]):
            d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        res, j = [], 0
        for i in range(n):
            goal = d[-1] * (i + 0.5) / n
            while d[j + 1] < goal:
                j += 1
            (x0, y0), (x1, y1) = pts[max(0, j - 4)], pts[min(720, j + 5)]
            res.append((pts[j][0], pts[j][1], math.atan2(y1 - y0, x1 - x0)))
        return res
    if back == "rays":
        for i, (x, y, r) in enumerate(even(40, 0.7)):
            n = 0.27 if i % 2 else 0.19
            out.append((turn(P([(x - 0.026, y), (x + 0.026, y), (x, y - n)]), r, x, y), GOLD if i % 2 else rim))
    elif back == "petals":
        for i, (x, y, r) in enumerate(even(30, 0.72)):
            out.append((turn(lens(x, y - 0.06, 0.2, 0.07), r, x, y), rim if i % 2 else third))
    else:
        for x, y, r in even(30, 0.76):
            out.append((ell(x, y, 0.052), rim))
        for x, y, r in even(30, 0.79):
            out.append((ell(x, y, 0.017), PAPER))
    if top == "flames":
        for s, c in ((1.0, GOLD), (0.68, third), (0.38, PAPER)):
            f = blob([(0, 0.02), (-0.13, -0.05), (-0.12, -0.18), (-0.055, -0.13), (-0.06, -0.27), (0.03, -0.4), (0.045, -0.24), (0.09, -0.2), (0.12, -0.27), (0.14, -0.1), (0.09, 0.0)])
            out.append((move(f, 0, -0.17, s * 0.74), c))
    elif top == "crown":
        cr = P([(-0.17, 0), (-0.21, -0.17), (-0.1, -0.08), (0, -0.21), (0.1, -0.08), (0.21, -0.17), (0.17, 0)])
        out += [(move(soft(cr, 0.006), 0, -0.2), GOLD)] + [(ell(x, y - 0.2, 0.024), third) for x, y in ((-0.21, -0.18), (0, -0.22), (0.21, -0.18))] + [(rect(-0.17, -0.245, 0.17, -0.215), rim)]
    else:
        out += [(_sprig(3, 0.2, 0.034, q, 0, -0.17), LEAF) for q in (-0.75, 0.75)]
        out += [(_flower(8, 0.13, 0, -0.3), third), (ell(0, -0.3, 0.036), GOLD)]
    out += [(grow(h, 0.02), t["edge"]), (h, main), (clip(grow(h, -0.03), grow(h, -0.042), SUB), GOLD)]
    for x, y, r in even(34, 0.585):
        out.append((ell(x, y + 0.002, 0.0085), PAPER))
    out.append((clip(grow(h, -0.075), grow(h, -0.083), SUB), GOLD))
    c = rng.choice(["flower", "rose", "sprig", "heart"])
    if c == "flower":
        out += [(turn(lens(q * 0.15, 0.03, 0.15, 0.06), q * 1.0, q * 0.15, 0.03), LEAF) for q in (-1, 1)]
        out += [(_flower(8, 0.135, 0, -0.01), third), (_flower(8, 0.08, 0, -0.01, TAU / 16), PAPER), (ell(0, -0.01, 0.028), GOLD), (_sprig(2, 0.08, 0.02, math.pi, 0, 0.12), LEAF)]
    elif c == "rose":
        out += place([p for p in L.rose(rng, PINK if third == PAPER else third) if p[1] != PAPER], 0, -0.02, 0.3)
        out.append((_sprig(2, 0.06, 0.02, math.pi, 0, 0.13), LEAF))
    elif c == "sprig":
        out += [(_sprig(4, 0.24, 0.032, 0, 0, 0.23), LEAF), (_flower(6, 0.075, 0, -0.06), third)]
        out += [(_sprig(3, 0.15, 0.028, q * 0.85, q * 0.02, 0.17), LEAF) for q in (-1, 1)]
    else:
        out += [(heart(0.3, 0, 0.0), third), (heart(0.2, 0, 0.0), main), (heart(0.09, 0, 0.0), GOLD)]
    for q in (-1, 1):                                                         # a curl and a small flower in each lobe
        sp = [(q * (0.185 + 0.043 * (1 - i / 30) * math.cos(i * 0.29)), -0.105 + 0.043 * (1 - i / 30) * math.sin(i * 0.29)) for i in range(29)]
        if c != "heart":
            out.append((line(sp, 0.011), GOLD))
        else:
            out += [(_flower(6, 0.055, q * 0.2, -0.08), PAPER), (ell(q * 0.2, -0.08, 0.012), GOLD)]
    return out


def tin_hearts(rng, W, H, pal=None):
    bg, t = _scheme(rng, "cream", "burgundy", "blue", "butter", "blush", "pink", "chocolate")
    doc = Doc(W, H, bg)
    doc.layer("Hearts")
    t["edge"] = t[INK]
    t["teal"], t["plum"] = "#1F6F78", "#6A2C5A"
    bases = [(RED, "teal", ROSE), ("deep", RED, ROSE), ("teal", RED, ROSE), (RED, "plum", PINK), ("plum", ROSE, PINK), (ROSE, RED, PINK)]
    if luminance(bg) < 0.15:
        bases = [(RED, ROSE, PINK), ("teal", RED, PINK), (ROSE, RED, PAPER), ("plum", ROSE, PINK)]
    rng.shuffle(bases)
    nx, ny, w, h = _grid(rng, W, H, [1, 1, 2, 2, 3])
    U = min(w, h) * (0.99 if nx * ny > 1 else 0.92)
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * w, (i // nx + 0.5) * h
        _add(doc, "Hearts", shapes(_ornate(rng, t, bases[i % len(bases)]), cx, cy + U * 0.03, U, t))
    for i in range((nx + 1) * (ny + 1)):                                      # small flowers where four hearts meet
        x, y = (i % (nx + 1)) * w, (i // (nx + 1)) * h
        _add(doc, "Hearts", shapes([(_flower(8, 0.5), t[GOLD]), (ell(0, 0, 0.1), t[RED])], x, y, U * 0.12, t))
    many = nx * ny > 1
    title = f"Ornate Folk Art {'Hearts' if many else 'Heart'} With Flowers, Rays And Golden Details, Decorative Milagro Inspired Valentine Illustration In Rich Colors"
    return doc, _info("tin_hearts", "Ornate Folk Hearts", ["ornate hearts", "flowers", "rays"], ["folk art", "ornate", "milagro", "decorative", "floral", "symmetrical", "ornament", "traditional", "bohemian"], title,
                      ["Ornate Folk Hearts", "Decorated Heart Ornament", "Folk Art Love Hearts"], "Richly decorated hearts with rays, crowns, flames, flowers and golden rims.", [t[RED], t["teal"], t[GOLD], t[ROSE], t[LEAF]], bg)


# ---------------------------------------------------------------- chocolates
def _choc(rng, kind, r):
    dk, md, lt, wh, pk = "#3B1D16", "#6A3A28", "#9A6040", "#F6E6D2", "#E88C9A"
    base = rng.choice([dk, md, md, lt, wh, pk])
    hi = mix(base, "#FFFFFF", 0.28)
    lo = mix(base, "#1A0806", 0.32)
    dec = rng.choice([c for c in (wh, pk, dk, "#D9A441") if c != base and abs(luminance(c) - luminance(base)) > 0.12])
    a = {"round": lambda: ell(0, 0, r), "square": lambda: turn(rect(-r * 0.86, -r * 0.86, r * 0.86, r * 0.86, r * 0.25), rng.uniform(-0.3, 0.3)), "heart": lambda: heart(r * 2.25, 0, r * 0.05),
         "oval": lambda: turn(ell(0, 0, r * 1.05, r * 0.74), rng.uniform(0, 3)), "shell": lambda: join(*[ell(r * 0.62 * math.cos(q * TAU / 7), r * 0.62 * math.sin(q * TAU / 7), r * 0.4) for q in range(7)], ell(0, 0, r * 0.6))}[kind]()
    out = [(move(a, r * 0.05, r * 0.12), lo), (a, base)]
    top = move(a, 0, -r * 0.03, 0.8)
    out.append((clip(top, move(top, r * 0.07, r * 0.09), SUB), hi))
    d = rng.choice(["drizzle", "nut", "dot", "swirl", "crumbs", "stripe"]) if kind != "shell" else "dot"
    if d in ("drizzle", "stripe"):
        z = []
        for q in range(-3, 4):
            z.append((q * r * 0.3, (-1 if q % 2 else 1) * r * 1.2)) if d == "drizzle" else None
        s = curve(z, r * 0.1) if d == "drizzle" else join(*[line([(-r * 1.3, q * r * 0.4 - r * 0.3), (r * 1.3, q * r * 0.4 + r * 0.3)], r * 0.1) for q in (-1, 0, 1)])
        out.append((clip(turn(s, rng.uniform(0, 3)), move(a, 0, 0, 0.9), AND), dec))
    elif d == "nut":
        w = turn(drop(0, r * 0.1, r * 0.3, r * 0.55), rng.uniform(0, 6))
        out += [(grow(w, r * 0.05), lo), (w, "#D9A066"), (clip(w, move(w, r * 0.1, r * 0.06), SUB), "#EFC592")]
    elif d == "dot":
        out += [(ell(0, 0, r * 0.3), dec), (ell(-r * 0.08, -r * 0.09, r * 0.09), mix(dec, "#FFFFFF", 0.5))]
    elif d == "swirl":
        out.append((line([(r * 0.62 * (1 - i / 44) * math.cos(i * 0.36), r * 0.62 * (1 - i / 44) * math.sin(i * 0.36)) for i in range(42)], r * 0.1), dec))
    else:
        out.append((join(*[ell(r * 0.6 * math.sqrt(rng.random()) * math.cos(v), r * 0.6 * math.sqrt(rng.random()) * math.sin(v), r * rng.uniform(0.05, 0.09)) for v in (rng.uniform(0, TAU) for _ in range(15))]), dec))
    return out


def _cup(rng, r, c):
    n = 20
    ring = P([((r * (1.0 + 0.055 * (1 if q % 2 else -1))) * math.cos(TAU * q / (n * 2)), (r * (1.0 + 0.055 * (1 if q % 2 else -1))) * math.sin(TAU * q / (n * 2))) for q in range(n * 2)])
    folds = join(*[line([(r * 0.78 * math.cos(TAU * q / n), r * 0.78 * math.sin(TAU * q / n)), (r * 1.0 * math.cos(TAU * q / n), r * 1.0 * math.sin(TAU * q / n))], r * 0.035) for q in range(n)])
    return [(ring, c), (folds, mix(c, "#2A100C", 0.28)), (ell(0, 0, r * 0.8), mix(c, "#2A100C", 0.42))]


def choco_box(rng, W, H, pal=None):
    bg, t = _scheme(rng, "blush", "pink", "burgundy", "cream", "blue", "butter")
    doc = Doc(W, H, bg)
    doc.layer("Table")
    doc.layer("Box")
    m = min(W, H)
    cx, cy = W / 2, H / 2 - m * 0.06
    st = m / rng.choice([9, 11, 13])                                          # the table: gingham, dots or stripes
    k = rng.choice(["gingham", "dots", "stripes"])
    c2 = mix(bg, t[PAPER] if luminance(bg) < 0.8 else t[ROSE], 0.3)
    if k == "dots":
        for j in range(int(H / st) + 2):
            for i in range(int(W / st) + 2):
                _add(doc, "Table", shapes([(heart(1.0), 0)], (i + 0.5 * (j % 2)) * st, j * st, st * 0.3, {0: c2}))
    else:
        for i in range(0, int(W / st) + 2, 2):
            doc.add("Table", Shape(box_path(i * st, 0, st, H), fill=c2))
        if k == "gingham":
            c3 = mix(bg, t[PAPER] if luminance(bg) < 0.8 else t[ROSE], 0.55)
            for j in range(0, int(H / st) + 2, 2):
                doc.add("Table", Shape(box_path(0, j * st, W, st), fill=c2))
                for i in range(0, int(W / st) + 2, 2):
                    doc.add("Table", Shape(box_path(i * st, j * st, st, st), fill=c3))
    case = rng.choice([t[RED], "#B3202F", t["deep"]]) if luminance(bg) > 0.15 else t[RED]
    inside = mix(t[PINK], "#FFFFFF", 0.15)
    U = m * (1.0 if W > H * 1.1 else 0.9)
    h = soft(heart(0.92, 0, 0.03), 0.022)
    layers = [(move(grow(h, 0.028), 0.014, 0.024), mix(bg, t[INK], 0.32)), (grow(h, 0.028), mix(case, t[INK], 0.35)), (grow(h, 0.016), case)]
    lace = []
    pts = h[0]
    d, step, acc = 0, 0.052, 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        d = math.hypot(b[0] - a[0], b[1] - a[1]) / K
        acc += d
        if acc >= step:
            acc -= step
            lace.append((b[0] / K, b[1] / K))
    layers += [(join(grow(h, -0.012), *[ell(x * 0.985, y * 0.985, 0.02) for x, y in lace]), t[PAPER]), (join(*[ell(x * 0.965, y * 0.965, 0.0065) for x, y in lace]), mix(t[ROSE], t[PAPER], 0.2)), (grow(h, -0.036), mix(inside, t[INK], 0.24)),
               (clip(grow(h, -0.036), move(grow(h, -0.036), 0.007, 0.012), AND), inside)]
    _add(doc, "Box", shapes(layers, cx, cy, U, t))
    room = grow(h, -0.043)                                                    # pack: every cup goes where it fits most snugly, big ones first
    import pyclipper as pc
    q, spots = room[0], []
    for a in range(-58, 59):
        for b in range(-50, 63):
            c = (int(a * 0.008 * K), int(b * 0.008 * K))
            if pc.PointInPolygon(c, q):
                spots.append([min(math.hypot(e[0] - c[0], e[1] - c[1]) for e in q) / K, a * 0.008, b * 0.008])
    R, got = rng.choice([0.058, 0.065, 0.072]), []
    for r in (R, R * 0.88, R * 0.76, R * 0.42, R * 0.24):
        while True:
            fit = [e for e in spots if e[0] >= r]
            if not fit:
                break
            _, x, y = min(fit, key=lambda e: (round((e[0] - r) * 120), e[2], e[1]))
            got.append((x, y, r))
            for e in spots:
                e[0] = min(e[0], math.hypot(e[1] - x, e[2] - y) - r)
    cups = [t[PAPER], t[PINK], "#7A4632", t[ROSE]]
    kinds = ["round", "square", "heart", "oval", "shell"]
    for i, (x, y, r) in enumerate(got):
        if r < R * 0.5:                                                       # foil hearts and sugar pearls between the cups
            if r < R * 0.3:
                _add(doc, "Box", shapes([(ell(x, y, r * 0.8), t[PAPER] if i % 2 else t[GOLD])], cx, cy, U, t))
                continue
            _add(doc, "Box", shapes(place([(heart(2.2), rng.choice([GOLD, RED, ROSE]))], x, y, r * 0.86, rng.uniform(-0.5, 0.5)), cx, cy, U, t))
            continue
        c = cups[(i * 3 + i // 4) % 4]
        _add(doc, "Box", shapes(place(_cup(rng, r * 0.97, c) + _choc(rng, kinds[(i * 2 + i // 5) % 5], r * 0.66), x, y), cx, cy, U, t))
    rib = rng.choice([GOLD, PAPER, ROSE])
    b = L.bow(rng, rib, mix(t[rib], t[INK], 0.5))
    side = rng.choice([-1, 1])
    _add(doc, "Box", shapes(place(b, 0, 0, 0.34, side * 0.62), cx + side * U * 0.37, cy - U * 0.285, U, t))
    title = "Heart Shaped Box Of Chocolates From Above With Ribbon Bow, Pralines And Bonbons In Paper Cups, Sweet Retro Valentine Gift Illustration"
    return doc, _info("choco_box", "Heart Chocolate Box", ["chocolate box", "bonbons", "ribbon bow"], ["chocolate", "candy", "box of chocolates", "praline", "gift", "sweet", "dessert", "top view", "bow"], title,
                      ["Heart Box Of Chocolates", "Valentine Chocolate Box", "Chocolates Top View"], "A heart-shaped box seen from above, packed with different chocolates in paper cups.", [case, t[PINK], "#6A3A28", "#3B1D16", t[GOLD]], bg)


# ---------------------------------------------------------------- one big drawing on a retro ground
POSTER = ["cherries", "glasses", "bow", "strawberry", "letter", "lock", "arrow", "lips", "ring", "birds", "bouquet", "rose", "balloon"]


def _fit(ps, want):
    """Centres a drawing on 0, 0 and gives it one size."""
    xs = [x / K for p, _ in ps for r in p for x, _ in r]
    ys = [y / K for p, _ in ps for r in p for _, y in r]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    k = want / max(w, h, 0.72 * (w + h) * 0.82)
    return [(move(p, -k * (max(xs) + min(xs)) / 2, -k * (max(ys) + min(ys)) / 2, k), t) for p, t in ps]


def _panel(rng, doc, t, bg, name, ground, x, y, w, h):
    """One poster: ground, frame, a medallion with a wreath, and the drawing."""
    m = min(w, h)
    a, b, R = w / m / 2, h / m / 2, math.hypot(w, h) / m
    cell = rect(-a, -b, a, b)
    dark = luminance(bg) < 0.15
    alt = mix(bg, t[ROSE] if not dark else t[RED], 0.32)
    pale = t[PAPER] if name not in ("letter", "glasses") else t["deep"] if not dark else t[ROSE]
    ps = [(cell, bg)]
    if ground == "rays":
        n = 18
        ps.append((clip(join(*[P([(0, 0), (R * math.cos(TAU * (q - 0.25) / n), R * math.sin(TAU * (q - 0.25) / n)), (R * math.cos(TAU * (q + 0.25) / n), R * math.sin(TAU * (q + 0.25) / n))]) for q in range(n)]), cell, AND), alt))
    elif ground == "hearts":
        for q in range(int(R / 0.12), 0, -1):
            ps.append((clip(heart(0.8 + q * 0.2, 0, 0.02), cell, AND), alt if q % 2 else bg))
    elif ground == "check":
        s = 0.1
        n = int(max(a, b) / s) + 2
        ps.append((clip([r for i in range(-n, n) for j in range(-n, n) if (i + j) % 2 for r in rect(i * s, j * s, i * s + s, j * s + s)], cell, AND), alt))
    elif ground == "rings":
        for q in range(int(R / 0.08), 0, -1):
            ps.append((clip(ell(0, 0, 0.36 + q * 0.066), cell, AND), alt if q % 2 else bg))
    else:
        s = 0.125
        n = int(max(a, b) / s) + 2
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                ps.append((clip(heart(0.075, (i + 0.5 * (j % 2)) * s, j * s), cell, AND), alt))
    rim, leaf = (t[RED], t[LEAF]) if not dark else (t[PINK], t[LEAF])
    fr = clip(rect(-a + 0.028, -b + 0.028, a - 0.028, b - 0.028, 0.05), rect(-a + 0.04, -b + 0.04, a - 0.04, b - 0.04, 0.042), SUB)
    ps.append((fr, rim))
    for u in (-1, 1):                                                         # a flower in every corner
        for v in (-1, 1):
            X, Y = u * (a - 0.075), v * (b - 0.075)
            ps += [(ell(X, Y, 0.066), bg), (join(*[turn(lens(X, Y - 0.05, 0.075, 0.034), q, X, Y) for q in (0.4, 1.17, 1.97, 2.74, 3.54, 4.31, 5.11, 5.88)]), leaf), (_flower(6, 0.044, X, Y), rim), (ell(X, Y, 0.011), t[GOLD])]
    style = rng.choice(["wreath", "scallop", "beads"])
    r0 = 0.325
    if style == "wreath":
        n = 14
        for q in range(n):
            v = TAU * (q + 0.5) / n - math.pi / 2
            X, Y = (r0 + 0.018) * math.cos(v), (r0 + 0.018) * math.sin(v)
            ps.append((join(turn(lens(X, Y - 0.04, 0.12, 0.045), v + math.pi / 2 + 0.95, X, Y), turn(lens(X, Y - 0.045, 0.13, 0.05), v + math.pi / 2 + 0.35, X, Y)), leaf))
        ps += [(ell(0, 0, r0 + 0.012), rim), (ell(0, 0, r0), pale)]
        for q in range(n):
            v = TAU * q / n - math.pi / 2
            X, Y = (r0 + 0.02) * math.cos(v), (r0 + 0.02) * math.sin(v)
            ps.append((heart(0.075, X, Y, v + math.pi / 2), rim) if q % 2 else (_flower(6, 0.042, X, Y, v), t[ROSE]))
            if q % 2 == 0:
                ps.append((ell(X, Y, 0.011), t[GOLD]))
    elif style == "scallop":
        n = 22
        ps += [(join(*[ell(r0 * 1.06 * math.cos(q * TAU / n), r0 * 1.06 * math.sin(q * TAU / n), 0.05) for q in range(n)], ell(0, 0, r0 * 1.05)), rim)]
        ps += [(join(*[ell(r0 * 1.12 * math.cos(q * TAU / n), r0 * 1.12 * math.sin(q * TAU / n), 0.012) for q in range(n)]), t[PAPER]), (ell(0, 0, r0 + 0.014), t[GOLD]), (ell(0, 0, r0), pale)]
    else:
        ps += [(ell(0, 0, r0 + 0.075), rim), (ell(0, 0, r0 + 0.012), t[GOLD]), (ell(0, 0, r0), pale)]
        for q in range(24):
            v = TAU * q / 24 - math.pi / 2
            ps.append((heart(0.052, (r0 + 0.044) * math.cos(v), (r0 + 0.044) * math.sin(v), v + math.pi / 2), t[PAPER] if q % 2 == 0 else t[PINK]) if q % 2 == 0 else (ell((r0 + 0.044) * math.cos(v), (r0 + 0.044) * math.sin(v), 0.009), t[PAPER]))
    ps += _fit(L.ALL[name][0](rng), 0.5)
    if name in ("lips", "bow", "letter", "arrow"):                            # low, wide drawings: small hearts above and below
        for v in (-1, 1):
            for u, z in ((0, 0.07), (-0.1, 0.045), (0.1, 0.045)):
                ps.append((heart(z, u, v * (0.255 if u == 0 else 0.235)), t[ROSE] if u else rim if pale == t[PAPER] else t[PINK]))
    _add(doc, "Posters", shapes(ps, x + w / 2, y + h / 2, m, t))


def love_poster(rng, W, H, pal=None):
    """Retro posters, alone or side by side, each with its own drawing in a medallion."""
    nx, ny, w, h = _grid(rng, W, H, [1, 1, 1, 2])
    names = rng.sample(POSTER, min(len(POSTER), nx * ny))
    schemes = rng.sample(list(SCHEMES), len(SCHEMES))
    grounds = rng.sample(["rays", "hearts", "small hearts", "check", "rings"], 5)
    doc = Doc(W, H, SCHEMES[schemes[0]][0])
    doc.layer("Posters")
    cols = []
    for i in range(nx * ny):
        g, t = SCHEMES[schemes[(i + i // nx * 2) % len(schemes)]]
        t = _tones(t)
        cols += [g, t[RED], t[ROSE]]
        _panel(rng, doc, t, g, names[i % len(names)], grounds[i % 5], (i % nx) * w, (i // nx) * h, w, h)
    from .retro3d import seal
    seal(doc, W, H)
    what = [L.ALL[q][1] for q in names]
    many = len(what) > 1
    title = f"Retro Valentine {'Posters' if many else 'Poster'} With {', '.join(what[:3])} In Flower Wreath Medallions, Vintage Love Illustration For Cards And Wall Art"
    return doc, _info("love_poster", f"Retro {what[0]} Valentine", what[:5], ["poster", "retro", "vintage", "greeting card", "wreath", "medallion", "wall art", "flat"], title,
                      [f"Retro {what[0]} Poster", "Vintage Valentine Poster", f"Valentine {what[0]} Card"], "Love drawings in round medallions with wreaths, hearts and corner flowers on retro grounds.", cols, SCHEMES[schemes[0]][0])


# ---------------------------------------------------------------- stickers
def love_set(rng, W, H, pal=None):
    bg, t = _scheme(rng, "blush", "pink", "blue", "butter", "burgundy", "cream")
    doc = Doc(W, H, bg)
    doc.layer("Stickers")
    nx, ny, w, h = _grid(rng, W, H, [2, 3, 3])
    names = list(L.ALL)
    rng.shuffle(names)
    U = min(w, h)
    t["edge"] = "#FFFFFF"
    shade = mix(bg, t[INK], 0.22)
    used = []
    for i in range(nx * ny):
        name = names[i % len(names)]
        used.append(L.ALL[name][1])
        r = rng.uniform(-0.13, 0.13) if name not in ("glasses", "birds") else 0
        ps = _fit(L.ALL[name][0](rng), 0.94)
        if name in ("letter", "glasses"):
            ps = [(p, PINK if q == PAPER and p is not ps[-1][0] else q) for p, q in ps]
        whole = join(*[grow(p, 0.045) for p, _ in ps])
        whole = grow(grow(whole, 0.03), -0.03)
        whole = [q for q in whole if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0]       # no holes in a sticker
        cx, cy = (i % nx + 0.5) * w, (i // nx + 0.5) * h
        _add(doc, "Stickers", shapes([(move(whole, 0.012, 0.018), shade), (whole, "edge")] + ps, cx, cy, U * 0.82, t, r))
    kinds = list(dict.fromkeys(used))
    title = f"Set Of {nx * ny} Valentine Stickers, {', '.join(kinds[:4])}, Cute Love Icons With White Border, Flat Design Elements In Warm Red And Pink"
    return doc, _info("love_set", "Valentine Sticker Set", kinds[:6], ["sticker", "set", "collection", "icons", "cute", "design elements", "scrapbook", "planner", "clip art"], title,
                      ["Valentine Sticker Set", "Love Icon Collection", "Cute Valentine Stickers"], "A set of love drawings with a white sticker border.", [t[RED], t[ROSE], t[PINK], t[GOLD], t[LEAF]], bg, size_class="design_elements")


# ---------------------------------------------------------------- seamless patterns
def _tile_pattern(style, plan, what, title_tags):
    def gen(rng, W, H, pal=None):
        from .params import get as params
        from .patterns import _info as pinfo, _repeat
        from .patterns4 import _wrap_groups
        reps = max(1, min(8, int(params().repeats))) if params().repeats else rng.choice([1, 2, 2, 3])
        from .patterns import fit_reps
        reps = fit_reps(W, H, reps, bool(params().repeats))
        T = min(W, H) / reps
        rx, ry = max(1, math.ceil(W / T - 0.02)), max(1, math.ceil(H / T - 0.02))
        groups, back = [], []
        bg, t, big, small, name = plan(rng)
        doc = Doc(W, H, bg)
        ground = rng.choice(["plain", "plain", "gingham", "stripes"]) if "print" not in style else "plain"
        n = 8
        b, tint = T / n, mix(bg, t[PAPER] if luminance(bg) < 0.6 else t[ROSE], 0.13)
        if ground != "plain":
            for i in range(0, n, 2):
                back.append(Shape(box_path(i * b, 0, b, T), fill=tint))
            if ground == "gingham":
                for i in range(0, n, 2):
                    back.append(Shape(box_path(0, i * b, T, b), fill=tint))
                    back += [Shape(box_path(i * b, j * b, b, b), fill=mix(bg, t[PAPER] if luminance(bg) < 0.6 else t[ROSE], 0.25)) for j in range(0, n, 2)]
        n = rng.choice([4, 4, 6])                                             # a checkerboard of big and small drawings
        st = T / n
        made = {}

        def stamp(kind, i, f, size, x, y):
            v = (kind, i, rng.randrange(3))
            if v not in made:
                made[v] = shapes(f(rng), 0, 0, size, t, rng.uniform(-0.32, 0.32))
            groups.append([q.moved(x, y) for q in made[v]])
        for i in range(n):
            for j in range(n):
                x, y = (i + 0.5) * st, (j + 0.5) * st
                if (i + j) % 2 == 0:
                    q = (j + i // 2) % len(big)
                    stamp("b", q, big[q][0], st * big[q][1] * 2.15, x, y)
                else:
                    q = (i + j // 2) % len(small)
                    stamp("s", q, small[q][0], st * small[q][1] * 2.0, x, y)
                q = (i * 2 + j) % 3
                groups.append(shapes([(heart(1.0), RED if q else GOLD)] if q else [(ell(0, 0, 0.32), GOLD)], x - st / 2, y - st / 2, st * 0.1, t, rng.uniform(-0.5, 0.5)))
        if back:
            _repeat(doc, "Background", back, T, rx, ry)
        _repeat(doc, "Motifs", _wrap_groups(groups, T), T, rx, ry)
        return doc, pinfo(style, name, [q.lower() for q in what], TAGS + title_tags + ["seamless", "pattern", "wrapping paper", "fabric", "textile"], [t[RED], t[ROSE], t[GOLD], t[LEAF]], bg, reps)
    return gen


def _bows(rng):
    bg, t = _scheme(rng, "cream", "blush", "blue", "butter", "pink")
    t = dict(t)
    c = rng.choice([RED, ROSE, "deep"])
    return bg, t, [(L.cherries, 0.6), (lambda r: L.bow(r, c, mix(t[c], t[INK], 0.6)), 0.52)], [(lambda r: L.bow(r, ROSE if c != ROSE else RED, INK), 0.26), (lambda r: L.cherries(r), 0.27)], "Cherries And Ribbon Bows"


def _mail(rng):
    bg, t = _scheme(rng, "burgundy", "pink", "blue", "chocolate", "butter")
    return bg, t, [(L.letter, 0.5), (L.lips, 0.46), (L.lock, 0.48)], [(L.key, 0.34), (L.balloon, 0.3), (lambda r: [(heart(1.0), RED)], 0.2)], "Love Letters And Kisses"


def _berries(rng):
    bg, t = _scheme(rng, "cream", "blush", "blue", "butter", "chocolate")
    fl = lambda r: [(join(*[ell(0.24 * math.cos(q * TAU / 5 - 1.57), 0.24 * math.sin(q * TAU / 5 - 1.57), 0.19) for q in range(5)]), PAPER if luminance(bg) < 0.75 else PINK), (ell(0, 0, 0.13), GOLD)]
    lf = lambda r: [(join(*[turn(lens(0, -0.25, 0.46, 0.26), q) for q in (-1.15, 0, 1.15)], line([(0, 0), (0, 0.4)], 0.035)), LEAF)]
    return bg, t, [(L.strawberry, 0.55), (L.strawberry, 0.5), (lambda r: L.strawberry(r, ROSE), 0.5)], [(fl, 0.36), (lf, 0.34)], "Heart Strawberries And Flowers"


def _roses(rng):
    bg, t = _scheme(rng, "burgundy", "blush", "cream", "chocolate", "blue")
    return bg, t, [(L.rose, 0.6), (lambda r: L.rose(r, ROSE), 0.55), (L.birds, 0.62)], [(lambda r: L.rose(r, ROSE), 0.26), (L.arrow_heart, 0.36)], "Roses And Love Birds"


def folk_print(rng, W, H, pal=None):
    """Carved hearts in rows, printed in two inks."""
    from .params import get as params
    from .patterns import _info as pinfo, _repeat
    from .patterns4 import _wrap_groups
    reps = max(1, min(8, int(params().repeats))) if params().repeats else rng.choice([1, 2, 2])
    from .patterns import fit_reps
    reps = fit_reps(W, H, reps, bool(params().repeats))
    T = min(W, H) / reps
    rx, ry = max(1, math.ceil(W / T - 0.02)), max(1, math.ceil(H / T - 0.02))
    bg, t = _scheme(rng, "cream", "blush", "burgundy", "blue", "butter")
    a, b = (t[RED], t[INK]) if luminance(bg) > 0.3 else (t[PINK], t[RED])
    if rng.random() < 0.4 and luminance(bg) > 0.3:
        b = t[ROSE]
    doc = Doc(W, H, bg)
    m = rng.choice([2, 4])
    st = T / m
    groups = []
    cuts = [_cut_heart(rng) for _ in range(4)]
    for i in range(m):
        for j in range(m):
            x, y = (i + 0.5) * st, (j + 0.25 + 0.5 * (i % 2)) * st
            up = (i + j) % 2 == 0
            h = turn(cuts[(i + 2 * j) % 4], 0)
            groups.append([_flat(_rough(h, rng, 0.0026), x, y, st * 0.93, a if (i % 2 == 0) else b)])
            sp = join(_sprig(3, 0.3, 0.075, -0.8), _sprig(3, 0.3, 0.075, 0.8), ell(0, 0.03, 0.045), ell(0, -0.17, 0.035))
            groups.append([_flat(_rough(sp if up else turn(sp, math.pi), rng, 0.004), x, (y + st / 2) % T, st * 0.27, b if i % 2 == 0 else a)])
    _repeat(doc, "Prints", _wrap_groups(groups, T), T, rx, ry)
    return doc, pinfo("folk_print", "Block Print Folk Hearts", ["folk hearts", "leaves", "block print"], TAGS + ["linocut", "block print", "folk art", "handmade", "rustic", "scandinavian", "seamless", "pattern", "wrapping paper", "fabric"], [a, b], bg, reps)


# ---------------------------------------------------------------- the app's other styles in Valentine colours
BORROW = [("retro3d", "gradient_mosaic", "Gradient mosaic"), ("retro3d", "melt_waves", "Melting waves"), ("retro3d", "shard_glass", "Glass shards"), ("retro3d", "zigzag_river", "Zigzag river"),
          ("retro3d", "gradient_tower", "Toy towers"), ("retro3d", "hourglass_grid", "Hourglass grid"), ("retro3d", "deep_wells", "Deep rings"), ("retro3d", "striped_spheres", "Candy stripe balls"), ("retro3d", "minimal_city", "Minimal city"),
          ("retro3d", "blob_panels", "Groovy panels"), ("retro3d", "pop_tiles", "Pop tiles"), ("retro3d", "sunray_collage", "Sunray collage"), ("retro3d", "woven_rings", "Two linked rings"), ("retro3d", "rainbow_fans", "Color fans"),
          ("retro3d", "disc_sweep", "Soft squiggle"), ("retro3d", "cube_globe", "Cube globe"), ("retro3d", "toy_stack", "Toy block town"), ("retro3d", "pattern_city", "Patterned city"), ("retro3d", "pattern_blooms", "Folk flowers"),
          ("retro3d", "pattern_still", "Patterned still life"), ("retro3d", "face_duet", "Face to face"), ("retro", "groovy", "Groovy waves and daisies"), ("retro", "psy_love", "Groovy love letters"), ("retro", "groovy_smileys", "Groovy smileys"),
          ("retro", "rainbow_arches", "Rainbow arches"), ("retro", "retro_sunset", "Retro sunset"), ("backgrounds", "bauhaus", "Bauhaus shapes"), ("characters", "shades_portrait", "Portraits with sunglasses"), ("characters", "arc_hair", "Portraits with arched hair")]


def _borrow(module, name):
    def gen(rng, W, H, pal=None):
        import importlib
        import random
        from . import palettes, params, recolor
        mod = importlib.import_module("vsg." + module)
        cs = params.get().color_seed
        love = pal if getattr(pal, "mood", "") == "valentine" else palettes.choose(random.Random(cs) if cs else rng, "valentine")
        state = rng.getstate()

        def as_still():
            r = random.Random()
            r.setstate(state)
            r.seed_no = getattr(rng, "seed_no", 0)
            return mod.GENERATORS[name](r, W, H, love)[0]
        doc, info = mod.GENERATORS[name](rng, W, H, love)
        if name not in recolor.AUTO:
            recolor._late()
        if name in recolor.FIXED or name in recolor.AUTO or name in recolor.LOVE_TOO:
            recolor.remap(doc, info, love, seed=cs or getattr(rng, "seed_no", 0), mode=recolor.AUTO.get(name, ""), like=recolor.still(("love", module, name, hash(state), W, H, repr(params.get()), love.name), as_still))
        info["tags"] = ["valentine colors"] + list(info.get("tags", []))[:14] + ["valentines day", "romantic", "love"]
        info["tags"] = [q for q in info["tags"] if q not in ("rainbow", "spectrum", "colorful", "multicolor", "multicolored", "blue", "green", "cmyk", "rgb")]
        if info.get("title_parts"):
            t, shorts, desc = info["title_parts"]
            for a, b in (("Rainbow ", "Warm "), ("Colorful ", "Romantic "), ("Multicolored ", "Romantic "), ("Bright ", "Warm "), ("Neon ", "Pink "), ("Blue Sky Colors, ", ""), ("Spectrum Color ", "Soft Color "), ("Spectrum ", "Warm "), ("Mixed RGB Light", "Romantic Colors"), ("RGB ", ""), ("Iridescent ", "Pink "), ("Discs And Rainbows", "Discs And Bows"), ("Jewel ", "")):
                t = t.replace(a, b, 1) if b not in t else t.replace(a, "")
            import re                                                         # names of the colours it had before
            for a, b in ((r", (?:\w+ ){1,3}Colors(?=,)", ""), (r" In Mixed (?:\w+ ){1,2}Light", ""), (r"Black And White (?=Striped|Squares)", ""), (r"(Stepped )\w+ (Colors?\b)", r"\1\2"),
                         (r"Discs And Rainbows", "Discs And Bows"), (r"\b(?:Ocean|Lagoon|Mint|Ice|Neon|Jewel|Aqua) (?=\w)", "")):
                t = re.sub(a, b, t, flags=re.I)
            info["title_parts"] = ("Valentine Colors " + t if "Valentine" not in t else t, [q.replace("Rainbow", "Pink").replace("Colorful", "Pink") for q in shorts], desc)
        info["kind"] = "background"
        return doc, info
    return gen


STYLES = {"love_print": "Linocut hearts and love drawings", "tin_hearts": "Ornate folk hearts", "love_beasts": "Animal couples in love", "love_hills": "Heart tree hills and balloons", "choco_box": "Heart box of chocolates",
          "love_poster": "Retro Valentine posters", "love_set": "Valentine sticker sets"}
GENERATORS = {k: globals()[k] for k in STYLES}
for _m, _k, _label in BORROW:
    STYLES["pink_" + _k], GENERATORS["pink_" + _k] = _label + " in Valentine colors", _borrow(_m, _k)
from . import retro3d as _r3  # noqa: E402, F401  (loaded first: the drawing helpers lean on it)
from . import hearts3 as _h3  # noqa: E402  abstract hearts
STYLES.update(_h3.STYLES)
GENERATORS.update(_h3.GENERATORS)
from . import holidays as _hol  # noqa: E402  the city and the table dressed with hearts
for _k in ("city_valentine", "still_valentine"):
    STYLES[_k], GENERATORS[_k] = _hol.STYLES[_k], _hol.GENERATORS[_k]
PATTERNS = {"cherry_bows": "Cherries and ribbon bows", "love_mail": "Love letters and kisses", "berry_hearts": "Heart strawberries", "rose_birds": "Roses and love birds", "folk_print": "Block print folk hearts"}
PATTERN_GEN = {"cherry_bows": _tile_pattern("cherry_bows", _bows, ["Cherries", "Ribbon Bows", "Hearts"], ["cherry", "bow", "coquette", "ribbon"]), "love_mail": _tile_pattern("love_mail", _mail, ["Love Letters", "Lips", "Hearts"], ["letter", "envelope", "kiss", "lips"]),
               "berry_hearts": _tile_pattern("berry_hearts", _berries, ["Strawberries", "Flowers", "Hearts"], ["strawberry", "fruit", "floral", "cottagecore"]), "rose_birds": _tile_pattern("rose_birds", _roses, ["Roses", "Love Birds", "Hearts"], ["rose", "birds", "floral", "vintage"]),
               "folk_print": folk_print}


from . import retro3d as _r3  # noqa: E402  the dithered 3D ones, listed here too
from . import geoart54 as _g54  # noqa: E402
for _k in ("echo_love", "love_crowd", "love_panels"):
    STYLES[_k], GENERATORS[_k] = _r3.STYLES[_k], _r3.GENERATORS[_k]
for _k in ("love_sticker", "love_sheet"):
    STYLES[_k], GENERATORS[_k] = _g54.SHEETS[_k], _g54.SHEET_GEN[_k]
for _k in ("brutal_love",):
    STYLES[_k], GENERATORS[_k] = _r3.STYLES[_k], _r3.GENERATORS[_k]
from . import pixdays as _pd  # noqa: E402
STYLES["pixel_love"], GENERATORS["pixel_love"] = _pd.STYLES["pixel_love"], _pd.GENERATORS["pixel_love"]
from . import retro_os6 as _ros6  # noqa: E402
from . import geoart70 as _g70, geoart71 as _g71  # noqa: E402
STYLES["love_liquid"], GENERATORS["love_liquid"] = _g70.DAY["love_liquid"], _g70.DAY_GEN["love_liquid"]
STYLES.update(_g71.LOVE_S)
GENERATORS.update(_g71.LOVE_G)
STYLES["os_love"], GENERATORS["os_love"] = _ros6.DAY["os_love"], _ros6.DAY_GEN["os_love"]
from . import moods as _md  # noqa: E402
STYLES["mood_love"], GENERATORS["mood_love"] = _md.STYLES["mood_love"], _md.GENERATORS["mood_love"]
from . import geoart79 as _g79  # noqa: E402
STYLES.update(_g79.LOVE_S)
GENERATORS.update(_g79.LOVE_G)
from . import geoart86 as _g86  # noqa: E402  whirls, arrows, balloons, beating hearts
STYLES.update(_g86.STYLES)
GENERATORS.update(_g86.GENERATORS)
from . import geoart87 as _g87  # noqa: E402  beating hearts, silk hearts, melting hearts
STYLES.update(_g87.STYLES)
GENERATORS.update(_g87.GENERATORS)
from . import geoart90 as _g90  # noqa: E402  roses, letters, heartbeats
STYLES.update(_g90.STYLES)
GENERATORS.update(_g90.GENERATORS)
from . import geoart103 as _g103  # noqa: E402  fractal tunnels
_s, _g = _g103.feast("love")
STYLES.update(_s)
GENERATORS.update(_g)
from . import radiant as _radiant  # noqa: E402  petals, line hearts, hearts in hearts
STYLES.update(_radiant.LOVE_S)
GENERATORS.update(_radiant.LOVE_G)
from . import radiant3 as _radiant3  # noqa: E402  halos, stars, bursts, fans and whirls, many to a page
STYLES.update(_radiant3.LOVE_S)
GENERATORS.update(_radiant3.LOVE_G)
from . import trippy as _trippy  # noqa: E402  psychedelic bands, eyes, blots and rays
STYLES.update(_trippy.LOVE_S)
GENERATORS.update(_trippy.LOVE_G)
from . import handart as _hand3d  # noqa: E402  the reference hand
STYLES["hand_love"] = _hand3d.STYLES["hand_love"]
GENERATORS["hand_love"] = _hand3d.hand_love
STYLES["hand_pair"] = _hand3d.STYLES["hand_pair"]
GENERATORS["hand_pair"] = _hand3d.hand_pair
from . import lovewords as _lovewords  # noqa: E402  the lettering styles on Valentine's Day
STYLES.update(_lovewords.STYLES)
GENERATORS.update(_lovewords.GENERATORS)
