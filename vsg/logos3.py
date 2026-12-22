"""Looks for logo symbols (attached to logos.py): the same constructed marks dressed as 70s stripes, vintage stamps and
engravings, block letters' 3D, stickers, neon, two-ink prints, pop art, 8-bit, chrome, app tiles and modern line icons."""
import math
import random

import pyclipper as pc

from . import logos as L
from .core import Doc, Path, Shape, luminance, mix
from .logos import AND, K, P, SUB, TAU, clip, ell, grow, join, move, rect, soft, turn

INK = "#1B1622"


class Pen:
    """Paints polygons of the unit box round one middle point."""

    def __init__(self, doc, layer, cx, cy, size):
        self.doc, self.layer, self.cx, self.cy, self.size = doc, layer, cx, cy, size

    def at(self, x, y):
        return self.cx + x * self.size, self.cy + y * self.size

    def put(self, a, c):
        path = Path()
        for r in a or ():
            if len(r) > 2:
                L.clean_path([(x / K, y / K) for x, y in r], path, self.at)
        if path.cmds:
            self.doc.add(self.layer, Shape(path, fill=c, evenodd=True))

    def ramp(self, a, stops, ang=math.pi / 2, n=None):
        """Flat steps through a list of (place 0-1, colour)."""
        if not a:
            return
        n = n or max(20, min(60, int(self.size / 34)))
        c, s = math.cos(ang), math.sin(ang)
        ts = [(x * c + y * s) / K for r in a for x, y in r]
        lo, hi = min(ts), max(ts)
        a = L.dense(a)
        for i in range(n):
            t = i / (n - 1)
            j = max(k for k in range(len(stops)) if stops[k][0] <= t)
            j = min(j, len(stops) - 2)
            u = (t - stops[j][0]) / max(1e-6, stops[j + 1][0] - stops[j][0])
            col = L._blend(stops[j][1], stops[j + 1][1], min(1, max(0, u)))
            p, q = (lo + (hi - lo) * i / n if i else lo - 1), lo + (hi - lo) * (i + 2) / n + (1 if i > n - 3 else 0)
            band = P([(p * c - 3 * s, p * s + 3 * c), (p * c + 3 * s, p * s - 3 * c), (q * c + 3 * s, q * s - 3 * c), (q * c - 3 * s, q * s + 3 * c)])
            path = Path()
            for r in L._cut(a, band):
                path.M(*self.at(r[0][0] / K, r[0][1] / K))
                for x, y in r[1:]:
                    path.L(*self.at(x / K, y / K))
                path.Z()
            if path.cmds:
                self.doc.add(self.layer, Shape(path, fill=col, evenodd=True))


def _parts(pieces, s=1.0, dx=0.0, dy=0.0):
    """Tone -> area. The clear-shape tones a, b, c count as 0, 1, 2."""
    by = {}
    for p, t in pieces:
        by.setdefault({"a": 0, "b": 1, "c": 2}.get(t, t), []).append(P(*p))
    return {t: move(L._union(ps, 0.0008), dx, dy, s) for t, ps in sorted(by.items())}


def _whole(parts, close=0.0):
    a = pc_union([p for p in parts.values()])
    return grow(grow(a, close), -close) if close else a


def pc_union(many):
    c = pc.Pyclipper()
    n = 0
    for m in many:
        if m:
            c.AddPaths(m, pc.PT_SUBJECT, True)
            n += 1
    return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO) if n else []


def _solid(a, close):
    """Outline with small gaps and all holes closed."""
    g = grow(a, close)
    g = [r for r in g if pc.Orientation(r)]
    return grow(join(*[[r] for r in g]), -close)


SEVEN = [("#FBF0DC", ["#F2B134", "#EE7B30", "#D1432C", "#7A2638"], "#3B1A24"), ("#F6EBD3", ["#F0A63A", "#D9622B", "#2E7F78", "#1D4E57"], "#1F2F35"), ("#FFF3E0", ["#FFC857", "#F2845C", "#C8553D", "#588B8B"], "#2D2A32"), ("#F7EAD0", ["#D8A03A", "#9A7B2F", "#5F7138", "#8C3B24"], "#3A2A1C"),
         ("#FDF1E3", ["#F7B2A0", "#EF7B7B", "#C34A6A", "#6A2C70"], "#33163B"), ("#FAF0DA", ["#8CC7B5", "#3E9C94", "#F2A541", "#D9523C"], "#23383B")]
OLD = [("#F3E7CF", "#3B2A20"), ("#EFE4CC", "#1F3A4D"), ("#F4EAD6", "#7A2B22"), ("#EDE3CB", "#2F4A35"), ("#F1E6D2", "#1E1B1A"), ("#2B2320", "#E9D3A6"), ("#1D3230", "#E8D7B0")]
BRIGHT = [["#FF3D7F", "#FFD23F", "#1BC5E0"], ["#FF6B35", "#2EC4B6", "#FFE14D"], ["#8A4FFF", "#FF5DA2", "#FFE066"], ["#00B8A9", "#F8485E", "#FFDE59"], ["#2F6BFF", "#FFC21A", "#FF4F4F"], ["#FF8AD8", "#5CE1E6", "#FFF07C"]]
GLOW = [["#FF2E9A", "#22E6FF", "#FFE24A"], ["#39FF9E", "#29B6FF", "#FF5CF0"], ["#FF7A1A", "#FF2E6A", "#FFD84A"], ["#9A5CFF", "#2EF2E2", "#FF6AD5"]]
RISO = [("#F7F1E3", "#FF5A4E", "#1F6FB5"), ("#FAF4E6", "#FFB51E", "#C2367E"), ("#F5F1E8", "#19A58E", "#F0563C"), ("#F8F2E4", "#FF8FB1", "#2B5BB8"), ("#F6F2E6", "#F5C400", "#2A8C6A")]


def _multiply(a, b):
    q = [int(int(a[i:i + 2], 16) * int(b[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(q)


# ---------------------------------------------------------------- the looks: look(pen, pieces, rng, scheme)
def sunset(pen, pieces, rng, sc):
    paper, c, ink = sc
    B = ell(0, 0, 0.5) if rng.random() < 0.7 else join(ell(0, -0.02, 0.42), rect(-0.42, -0.02, 0.42, 0.48))
    parts = _parts(pieces, 0.56, 0, -0.03)
    M_ = _whole(parts)
    clear = grow(_solid(M_, 0.03), 0.022)
    n = 4
    for q in range(n):                                                        # broad bands above, stripes that get thinner below
        y0, y1 = (-0.6 if q == 0 else -0.5 + 0.62 * q / n), -0.5 + 0.62 * (q + 1) / n
        pen.put(clip(clip(B, rect(-1, y0, 1, y1 + (0.001 if q < n - 1 else 0)), AND), clear, SUB), c[q])
    y = 0.12 + 0.035
    for q, h in enumerate((0.075, 0.058, 0.042, 0.027)):
        pen.put(clip(clip(B, rect(-1, y, 1, y + h), AND), clear, SUB), c[3])
        y += h + 0.03
    for t, p in parts.items():
        pen.put(p, ink if t == 0 or t not in (1, 2) else mix(ink, c[t], 0.55))


def echo(pen, pieces, rng, sc):
    paper, c, ink = sc
    parts = _parts(pieces, 0.6)
    S = _solid(_whole(parts), 0.045)
    cols = c[:] if rng.random() < 0.5 else c[::-1]
    w = 0.047
    for q in range(4, 0, -1):
        pen.put(grow(S, w * q), cols[q - 1])
    pen.put(S, paper)
    for t, p in parts.items():
        pen.put(p, ink if t != 1 else mix(ink, cols[1], 0.6))


def stamp(pen, pieces, rng, sc):
    paper, ink = sc
    k = rng.choice(["scallop", "ring", "coin", "shield", "rope"])
    full = ell(0, 0, 0.5)
    wear = join(*[ell(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0.002, 0.006)) for _ in range(46)]) if rng.random() < 0.6 else []
    out = []
    dots_ = lambda n, R, r: join(*[ell(R * math.cos(TAU * q / n), R * math.sin(TAU * q / n), r) for q in range(n)])
    if k == "scallop":
        n = rng.choice([18, 22, 26])
        B = join(ell(0, 0, 0.465), dots_(n, 0.462, 0.5 * math.sin(math.pi / n) * 0.72))
        out = [clip(clip(B, clip(ell(0, 0, 0.415), ell(0, 0, 0.402), SUB), SUB), _whole(_parts(pieces, 0.54)), SUB)]
    elif k == "ring":
        m = _whole(_parts(pieces, 0.52))
        out = [clip(full, ell(0, 0, 0.47), SUB), clip(ell(0, 0, 0.45), ell(0, 0, 0.44), SUB), dots_(rng.choice([32, 40, 48]), 0.405, 0.0095), clip(ell(0, 0, 0.372), ell(0, 0, 0.362), SUB), m]
    elif k == "coin":
        n = rng.choice([40, 52, 64])
        ticks = join(*[turn(rect(-0.0065, -0.49, 0.0065, -0.425), TAU * q / n) for q in range(n)])
        out = [clip(full, ell(0, 0, 0.488), SUB), ticks, clip(ell(0, 0, 0.405), _whole(_parts(pieces, 0.52)), SUB)]
    elif k == "shield":
        B = L.shield()
        out = [clip(B, grow(B, -0.022), SUB), clip(grow(B, -0.04), move(_whole(_parts(pieces, 0.5)), 0, -0.02), SUB)]
    else:
        n = rng.choice([26, 32])
        rope = join(*[turn(turn(ell(0, -0.46, 0.045, 0.019), 0.75, 0, -0.46), TAU * q / n) for q in range(n)])
        out = [rope, clip(ell(0, 0, 0.405), ell(0, 0, 0.392), SUB), _whole(_parts(pieces, 0.54))]
    a = pc_union(out)
    pen.put(clip(a, wear, SUB) if wear else a, ink)


def engraving(pen, pieces, rng, sc):
    paper, ink = sc
    a = _whole(_parts(pieces, 0.94))
    rim = clip(a, grow(a, -0.011), SUB)
    n = rng.choice([34, 40, 46])
    lean = rng.choice([0.0, 0.35, -0.35, 0.785])
    ls = []
    for q in range(n):                                                        # each line swells from light to shade
        y = -0.72 + 1.44 * q / n
        h = 1.44 / n
        up, lo = [], []
        for i in range(41):
            x = -0.75 + 1.5 * i / 40
            t = min(1, max(0, (x + 0.42) / 0.86))
            w = h * (0.12 + 0.68 * t ** 1.3) / 2
            b = 0.012 * math.sin(x * 5 + q * 0.05)
            up.append((x, y + b - w))
            lo.append((x, y + b + w))
        ls.append(P(up + lo[::-1]))
    hatch = clip(turn(join(*ls), lean), a, AND)
    pen.put(pc_union([rim, hatch]), ink)


def block(pen, pieces, rng, sc):
    paper, c, ink = sc
    d = rng.choice([(1, 1), (-1, 1), (0, 1)])
    deep, st = 0.17, 22
    parts = _parts(pieces, 0.8, -d[0] * deep * 0.42, -deep * 0.42)
    S = grow(_whole(parts), 0.014)
    sweep = lambda a, m: pc_union([move(a, d[0] * deep * q / st, d[1] * deep * q / st) for q in range(m + 1)])
    far = sweep(S, st)
    pen.put(grow(far, 0.016), ink)
    pen.put(far, c[3])
    pen.put(sweep(S, st // 2), c[2])
    pen.put(S, ink)
    top = [paper, c[0], c[1]] if rng.random() < 0.5 else [c[0], paper, c[1]]
    for t, p in parts.items():
        pen.put(p, top[t])


def sticker(pen, pieces, rng, sc):
    bg, c = sc
    parts = _parts(pieces, 0.86)
    S = _solid(_whole(parts), 0.05)
    edge = grow(S, 0.05)
    pen.put(move(edge, 0.014, 0.022), mix(bg, "#000000", 0.24))
    pen.put(edge, "#FFFFFF")
    pen.put(grow(S, 0.012), INK)
    pen.put(S, mix(c[2], "#FFFFFF", 0.55))
    for t, p in parts.items():
        pen.put(p, c[t])
        shine = clip(clip(p, move(p, 0.02, 0.02), SUB), grow(p, -0.006), AND)
        pen.put([r for r in shine if abs(pc.Area(r)) / K / K > 0.0004], mix(c[t], "#FFFFFF", 0.55))


def neon(pen, pieces, rng, sc):
    bg, c = sc
    parts = _parts(pieces, 0.86)
    tubes = {}
    for t, p in parts.items():
        q = grow(p, -0.004)
        ring = clip(q, grow(q, -0.021), SUB)
        tubes[t] = pc_union([ring])
    steps = 8
    rough = {t: pc.CleanPolygons(r, K * 0.0007) for t, r in tubes.items()}    # the glow needs no fine outline
    for q in range(steps, 0, -1):                                             # the glow of all tubes first, so none covers another tube
        for t, r in rough.items():
            pen.put(pc.CleanPolygons(grow([z for z in r if len(z) > 2], 0.0058 * q ** 1.25), K * 0.0005), mix(c[t], bg, 0.42 + 0.55 * q / steps))
    for t, r in tubes.items():
        pen.put(r, c[t])
        core = grow(r, -0.0055)
        pen.put(core, mix(c[t], "#FFFFFF", 0.82))


def two_inks(pen, pieces, rng, sc):
    paper, a, b = sc
    parts = _parts(pieces, 0.9)
    s = 0.02
    A = move(_solid(_whole(parts), 0.03), -s, s * 0.6)
    B = move(_whole({t: p for t, p in parts.items() if t != 2 or len(parts) < 3}), s, -s * 0.6)
    if rng.random() < 0.55:                                                   # the first ink as a dot screen, bigger dots towards the foot
        n = 27
        ds = []
        for i in range(n * 2):
            for j in range(n):
                x, y = (i / (n * 2) - 0.5) * 1.2, ((j + (0.5 if i % 2 else 0)) / n - 0.5) * 1.2
                ds.append(ell(x, y, 1.2 / n * (0.24 + 0.34 * (y + 0.6) / 1.2)))
        A = clip(A, pc_union(ds), AND)
    pen.put(clip(A, B, SUB), a)
    pen.put(clip(B, A, SUB), b)
    pen.put(clip(A, B, AND), _multiply(a, b))


def _fill(kind, a, s):
    out = []
    if kind == "dots":
        n = int(1.3 / s)
        for i in range(n):
            for j in range(n):
                out.append(ell(-0.65 + (i + (0.5 if j % 2 else 0)) * s, -0.65 + j * s * 0.87, s * 0.27))
    elif kind == "lines":
        out = [turn(rect(-1, y * s, 1, y * s + s * 0.42), 0.785) for y in range(int(-0.9 / s), int(0.9 / s))]
    elif kind == "zig":
        for y in range(int(-0.7 / s), int(0.7 / s)):
            up = [(-0.7 + i * s * 0.6, y * s + (s * 0.42 if i % 2 else 0)) for i in range(int(1.4 / (s * 0.6)) + 1)]
            out.append(P(up + [(x, v + s * 0.4) for x, v in up[::-1]]))
    else:
        out = [clip(rect(x * s * 2 + (s if j % 2 else 0), j * s, x * s * 2 + s + (s if j % 2 else 0), j * s + s), rect(-1, -1, 1, 1), AND) for x in range(int(-0.4 / s), int(0.4 / s)) for j in range(int(-0.6 / s), int(0.6 / s))]
    return clip(a, pc_union(out), AND)


def pop(pen, pieces, rng, sc):
    bg, c = sc
    parts = _parts(pieces, 0.84)
    allp = _whole(parts)
    o = grow(allp, 0.024)
    d = 0.05
    pen.put(pc_union([move(o, d * q / 8, d * q / 8) for q in range(9)]), INK)
    pen.put(o, INK)
    ks = rng.sample(["dots", "lines", "zig", "checks"], 3)
    for t, p in parts.items():
        q = grow(p, -0.003)
        pen.put(q, c[t])
        f = _fill(ks[t], q, 0.055 if ks[t] != "checks" else 0.06)
        half = clip(f, turn(rect(-2, 0.0, 2, 2), rng.choice([0, 0.4, -0.4])), AND) if rng.random() < 0.5 else f
        pen.put(half, mix(c[t], "#FFFFFF", 0.62) if rng.random() < 0.6 else mix(c[t], INK, 0.8))


def pixels(pen, pieces, rng, sc):
    bg, c = sc
    n = 24
    s = 1.0 / n
    parts = _parts(pieces, 0.97)
    G = {}
    for i in range(n):
        for j in range(n):
            best = None
            for t, p in parts.items():
                hit = 0
                for u in (0.2, 0.5, 0.8):
                    for v in (0.2, 0.5, 0.8):
                        q = (int((-0.5 + (i + u) * s) * K), int((-0.5 + (j + v) * s) * K))
                        hit += sum(1 for r in p if pc.PointInPolygon(q, r)) % 2
                if hit >= 5 and (best is None or hit > best[0]):
                    best = (hit, t)
            if best:
                G[(i, j)] = best[1]
    sq = lambda cells: pc_union([rect(-0.5 + i * s, -0.5 + j * s, -0.5 + (i + 1) * s, -0.5 + (j + 1) * s) for i, j in cells])
    around = {(i + a, j + b) for i, j in G for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(G)
    flat = lambda a, col: pen.put(a, col)
    if rng.random() < 0.6:
        flat(sq(around), INK if luminance(bg) > 0.2 else "#FFFFFF")
    for t in (0, 1, 2):
        cs = [q for q, z in G.items() if z == t]
        if not cs:
            continue
        flat(sq(cs), c[t])
        lit = [q for q in cs if (q[0], q[1] - 1) not in G]
        low = [q for q in cs if (q[0], q[1] + 1) not in G and q not in lit]
        flat(sq(low), mix(c[t], INK, 0.3)) if low else None
        flat(sq(lit), mix(c[t], "#FFFFFF", 0.42)) if lit else None


CHROMES = [[(0, "#FFFFFF"), (0.2, "#C9D6E6"), (0.46, "#5C7391"), (0.5, "#1C2740"), (0.56, "#7E8FA8"), (0.8, "#E9EEF5"), (1, "#8FA0B8")], [(0, "#FFF6D0"), (0.22, "#F6C945"), (0.46, "#B06A12"), (0.5, "#5A2C07"), (0.57, "#E0A02E"), (0.8, "#FFF0B0"), (1, "#C98A1E")],
           [(0, "#FFF0FB"), (0.2, "#FFA8E2"), (0.46, "#C23CA8"), (0.5, "#43105C"), (0.57, "#A86AF0"), (0.8, "#D8F4FF"), (1, "#6AC4F0")], [(0, "#F0FFFB"), (0.22, "#8AF0DC"), (0.46, "#1E9C9C"), (0.5, "#0B3450"), (0.57, "#3C8CE0"), (0.8, "#E4F4FF"), (1, "#7AA8F0")]]


def chrome(pen, pieces, rng, sc):
    bg, st = sc
    a = _whole(_parts(pieces, 0.9))
    edge = grow(a, 0.018)
    pen.put(grow(edge, 0.012), mix(st[3][1], "#000000", 0.35))
    pen.ramp(edge, [(0, st[1][1]), (0.5, st[0][1]), (1, st[2][1])], 0.785)
    pen.ramp(a, st, math.pi / 2)


def tile(pen, pieces, rng, sc):
    paper, a, b = sc
    B = soft(rect(-0.5, -0.5, 0.5, 0.5), 0.23) if rng.random() < 0.75 else ell(0, 0, 0.5)
    for q in range(5, 0, -1):                                                 # a soft shadow in flat steps
        pen.put(move(grow(B, 0.006 * q - 0.012), 0, 0.03), mix(paper, mix(a, "#000000", 0.35), 0.05 * (6 - q)))
    pen.ramp(B, [(0, a), (1, b)], 0.785)
    parts = _parts(pieces, 0.56)
    m = mix(a, b, 0.5)
    for t, p in parts.items():
        pen.put(p, ["#FFFFFF", mix("#FFFFFF", m, 0.3), mix("#FFFFFF", m, 0.5)][t])


def outline(pen, pieces, rng, sc):
    paper, ink, c = sc
    parts = _parts(pieces, 0.92)
    w = 0.02
    for t, p in parts.items():
        pen.put(move(p, 0.026, 0.026), [c, mix(c, paper, 0.45), mix(c, paper, 0.7)][t])
    pen.put(pc_union([clip(grow(p, w / 2), grow(p, -w / 2), SUB) for p in parts.values()]), ink)


def folkline(pen, pieces, rng, sc):
    """Vintage two-colour emblem: rays behind, mark in front, a band of small triangles."""
    paper, c, ink = sc
    n = rng.choice([24, 28, 32])
    B = ell(0, 0, 0.5)
    rays = pc_union([P([(0, 0), (0.6 * math.cos(TAU * (q - 0.25) / n), 0.6 * math.sin(TAU * (q - 0.25) / n)), (0.6 * math.cos(TAU * (q + 0.25) / n), 0.6 * math.sin(TAU * (q + 0.25) / n))]) for q in range(n)])
    parts = _parts(pieces, 0.52)
    M_ = _whole(parts)
    clear = grow(_solid(M_, 0.03), 0.03)
    pen.put(B, c[3])
    pen.put(ell(0, 0, 0.465), paper)
    teeth = pc_union([turn(P([(-0.016, -0.455), (0.016, -0.455), (0, -0.42)]), TAU * q / 44) for q in range(44)])
    pen.put(teeth, c[2])
    inner = ell(0, 0, 0.405)
    pen.put(inner, c[0])
    pen.put(clip(clip(inner, rays, AND), clear, SUB), c[1])
    pen.put(clip(clear, inner, AND), paper)
    for t, p in parts.items():
        pen.put(p, [ink, c[2], c[3]][t])


def _light(rng):
    c = rng.choice(BRIGHT)[:]
    rng.shuffle(c)
    return c


# name -> (drawing, colours for one mark: (page, scheme), is the page dark)
LOOKS = [
    ("sunset", sunset, lambda r: (lambda s: (s[0], s))(r.choice(SEVEN))),
    ("echo", echo, lambda r: (lambda s: (s[0], s))(r.choice(SEVEN))),
    ("stamp", stamp, lambda r: (lambda s: (s[0], s))(r.choice(OLD))),
    ("engraving", engraving, lambda r: (lambda s: (s[0], s))(r.choice(OLD))),
    ("block", block, lambda r: (lambda s: (s[0], s))(r.choice(SEVEN))),
    ("sticker", sticker, lambda r: (lambda b: (b, (b, _light(r))))(r.choice(["#BDE6F5", "#FFD9E6", "#D9F2D0", "#FFE9B8", "#DCD6FA", "#2B2D5B"]))),
    ("neon", neon, lambda r: (lambda b: (b, (b, r.choice(GLOW)[:])))(r.choice(["#0B0820", "#0A0F1E", "#160A1C", "#071418"]))),
    ("two_inks", two_inks, lambda r: (lambda s: (s[0], s))(r.choice(RISO))),
    ("pop", pop, lambda r: (lambda b: (b, (b, _light(r))))(r.choice(["#FFF6D6", "#FFFFFF", "#C8F2F0", "#FFE1EC", "#FFE14D"]))),
    ("pixels", pixels, lambda r: (lambda b: (b, (b, _light(r))))(r.choice(["#F4F1FF", "#1A1433", "#E6FAF5", "#10202E"]))),
    ("chrome", chrome, lambda r: (lambda b, s: (b, (b, s)))(r.choice(["#120A2A", "#0C1222", "#E9ECF4", "#F6D9EE", "#1A0A20"]), r.choice(CHROMES))),
    ("tile", tile, lambda r: (lambda p, c: (p, (p, c[0], c[1])))(r.choice(["#FFFFFF", "#F5F6FA"]), r.choice([("#6A5CFF", "#FF5CA8"), ("#00C2FF", "#3C4CFF"), ("#FF9A3C", "#FF3D6E"), ("#12D8A0", "#0A8CC8"), ("#FFC23C", "#FF6A3C"), ("#B45CFF", "#4A3CE0"), ("#FF7AB8", "#FF9A5C"), ("#2A2F4A", "#5C6AA8")]))),
    ("outline", outline, lambda r: (lambda p, c: (p, (p, "#1D2238", c)))(r.choice(["#FFFFFF", "#FBF8F2", "#F4F7FB"]), r.choice(["#FFC94D", "#7FDCCB", "#FF9E9E", "#9DB8FF", "#C9E265", "#FFB07A"]))),
    ("folkline", folkline, lambda r: (lambda s: (s[0], s))(r.choice(SEVEN))),
]
NAMES = {"sunset": ("Retro Sunset", "70s sunset badge logos", ["retro", "70s", "sunset", "vintage", "badge"], "Retro 70s Sunset Badge Symbols"), "echo": ("Retro Rainbow Outline", "70s rainbow outline logos", ["retro", "70s", "rainbow", "groovy", "outline"], "Groovy Rainbow Outline Symbols"),
         "stamp": ("Vintage Stamp", "Vintage stamp logos", ["vintage", "stamp", "seal", "badge", "rustic"], "Vintage Stamp Symbols"), "engraving": ("Engraved", "Vintage engraved logos", ["vintage", "engraving", "etching", "hatching", "classic"], "Vintage Engraved Symbols"),
         "block": ("Retro 3D Block", "Retro 3D block logos", ["retro", "3d", "extruded", "block", "80s"], "Retro 3D Block Symbols"), "sticker": ("Sticker", "Colorful sticker logos", ["sticker", "cute", "colorful", "die cut", "fun"], "Colorful Sticker Symbols"),
         "neon": ("Neon", "Neon sign logos", ["neon", "glow", "night", "sign", "80s"], "Glowing Neon Sign Symbols"), "two_inks": ("Two Ink Print", "Two-ink print logos (riso)", ["risograph", "print", "two color", "overprint", "retro"], "Two Color Risograph Print Symbols"),
         "pop": ("Pop Art", "Pop art logos with patterns", ["pop art", "memphis", "colorful", "pattern", "bold"], "Colorful Pop Art Symbols"), "pixels": ("Pixel", "8-bit pixel logos", ["pixel art", "8 bit", "retro game", "arcade", "blocky"], "8 Bit Pixel Art Symbols"),
         "chrome": ("Chrome", "Y2K chrome logos", ["chrome", "y2k", "metallic", "shiny", "2000s"], "Shiny Y2K Chrome Symbols"), "tile": ("App Tile", "Modern app icon logos", ["app icon", "modern", "gradient", "mobile", "rounded square"], "Modern Gradient App Icon Symbols"),
         "outline": ("Offset Line", "Modern line logos with offset color", ["line icon", "outline", "offset", "minimal", "trendy"], "Modern Line Symbols With Offset Color"), "folkline": ("Retro Ray", "Retro sun ray badge logos", ["retro", "sunburst", "rays", "badge", "vintage"], "Retro Sun Ray Badge Symbols")}
SOLID = ["animals", "food", "homes", "stars", "care", "nature", "people", "arrows", "facets", "crest", "cutout", "tech", "spin", "weave"]
FAMS = {"engraving": ["animals", "food", "nature", "care", "homes", "spin", "stars", "people"], "neon": ["animals", "food", "care", "nature", "stars", "homes", "arrows", "facets"], "pixels": ["animals", "food", "care", "nature", "stars", "homes", "arrows"],
        "outline": ["animals", "food", "homes", "care", "nature", "tech", "arrows", "people"], "echo": ["animals", "food", "care", "nature", "stars", "homes", "arrows", "spin"], "pop": ["animals", "food", "care", "nature", "stars", "homes", "arrows", "people", "spin"]}


def look_sheet(k):
    name, fn, scheme = LOOKS[k]
    label, _style, tags, what = NAMES[name]

    def make(rng, W, H, pal=None):
        n = rng.choice([4, 6, 6, 9, 9, 12])
        cols, rows = L.layout(n, W, H)
        n = cols * rows
        bg, first = scheme(rng)
        each = rng.random() < 0.6 and name not in ("sticker", "neon", "stamp", "engraving", "two_inks")
        doc = Doc(W, H, bg)
        doc.layer("Symbols")
        gw, gh = W / (cols + 0.3), H / (rows + 0.3)
        ox, oy = (W - gw * cols) / 2, (H - gh * rows) / 2
        cell = min(gw, gh)
        fams, order = FAMS.get(name, SOLID), []
        while len(order) < n:
            q = fams[:]
            rng.shuffle(q)
            order += q
        words, cells = [], []
        for i in range(n):
            for go in range(14):
                code = L.code_for(rng, order[i])
                fam, _p, mr = L.read_code(code)
                pieces, word = L.make_mark(mr, fam)
                if word not in words:
                    break
            words.append(word)
            sc = first
            if each:                                                          # own colours, same page
                for _ in range(30):
                    b2, s2 = scheme(rng)
                    if b2 == bg:
                        sc = s2
                        break
            if name in ("neon", "sticker") and i:
                c = first[1][:]
                rng.shuffle(c)
                sc = (first[0], c)
            cx, cy = ox + gw * (i % cols + 0.5), oy + gh * (i // cols + 0.5)
            fn(Pen(doc, "Symbols", cx, cy, cell * 0.74), pieces, rng, sc)
            cells.append((cx, cy, cell * 0.44, L.with_look(code, k)))
        u = list(dict.fromkeys(words))
        full = f"Set Of {n} {what}, {', '.join(u[:3])} Emblems, Vector Icons For Company Identity, Labels, Merch And Apps"
        info = L._info("looks_" + name, "Symbols", u, tags, full, [f"Set Of {n} {what}", what + " Set", what], f"Set of {n} original symbols without text in a {label.lower()} look.", _used(doc), bg)
        info["cells"], info["open"] = cells, "symbol_styled"
        return doc, info
    return make


def _used(doc):
    n = {}
    for _, ss in doc.layers:
        for s in ss:
            if s.fill:
                n[s.fill] = n.get(s.fill, 0) + 1
    return sorted(n, key=lambda c: -n[c])[:6]


def symbol_styled(rng, W, H, pal=None):
    """One large mark in one of the looks (which one is part of its code)."""
    code = L._seed(rng)
    k = L.look_of(code)
    k = k if k is not None else (code // 11) % len(LOOKS)
    fam, _p, mr = L.read_code(code)
    pieces, word = L.make_mark(mr, fam)
    name, fn, scheme = LOOKS[k]
    r2 = random.Random(code + 5)
    bg, sc = scheme(r2)
    doc = Doc(W, H, bg)
    doc.layer("Symbol")
    fn(Pen(doc, "Symbol", W / 2, H / 2, min(W, H) * 0.74), pieces, r2, sc)
    label, _s, tags, what = NAMES[name]
    full = f"{label} {word} Symbol, {tags[0].title()} Style Emblem, Bold Vector Icon For Company Identity, Labels, Merch And Apps"
    return doc, L._info("symbol_styled", f"{label} {word} Symbol", [word], tags + L.ABOUT[fam][2], full, [f"{label} {word} Symbol", f"{label} Emblem", "Retro Symbol"], f"A single original {word.lower()} symbol without text in a {label.lower()} look.", _used(doc), bg)


def symbol_looks(rng, W, H, pal=None):
    """One mark in many looks, each on its own panel."""
    code = L._seed(rng) % L.LOOK
    fam, _p, mr = L.read_code(code)
    pieces, word = L.make_mark(mr, fam)
    n = 12
    cols, rows = L.layout(n, W, H)
    n = min(len(LOOKS), cols * rows)
    doc = Doc(W, H, "#FFFFFF")
    doc.layer("Panels")
    doc.layer("Symbols")
    gw, gh = W / cols, H / rows
    order = list(range(len(LOOKS)))
    random.Random(code).shuffle(order)
    cells = []
    for i in range(cols * rows):
        k = order[i % len(order)]
        r2 = random.Random(L.with_look(code, k) + 5)
        bg, sc = LOOKS[k][2](r2)
        x, y = (i % cols) * gw, (i // cols) * gh
        doc.add("Panels", Shape(Path().M(x, y).L(x + gw, y).L(x + gw, y + gh).L(x, y + gh).Z(), fill=bg))
        LOOKS[k][1](Pen(doc, "Symbols", x + gw / 2, y + gh / 2, min(gw, gh) * 0.72), pieces, r2, sc)
        cells.append((x + gw / 2, y + gh / 2, min(gw, gh) * 0.5, L.with_look(code, k)))
    a = L.ABOUT[fam]
    full = f"{word} Symbol In {cols * rows} Styles, Retro, Vintage, Neon, Sticker And Pop Art Versions, {a[0]} Emblem Collection For Company Identity"
    info = L._info("symbol_looks", word + " Symbols", [word], ["retro", "vintage", "modern", "neon", "pop art"] + a[2], full, [f"{word} Symbol In Many Styles", "Retro And Modern Symbols", "Symbol Style Set"],
                   f"One original {word.lower()} symbol in {cols * rows} looks, from vintage stamp to neon and pop art.", _used(doc), "#FFFFFF")
    info["cells"], info["open"] = cells, "symbol_styled"
    return doc, info
