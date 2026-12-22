"""Logos in the manner of extreme metal bands. Type a word (params.word) and it is drawn as thorny, winged lettering;
without one the letters of nothing in particular are mirrored into an emblem that nobody can read.
  metal_slam   - dense and heavy, full of thorns and holes
  metal_roots  - thinner letters that grow into branches and roots
  metal_drip   - thick letters that run down in long drips
  metal_barbed - sharp horns and crossing barbed wire
  metal_blade  - clean curved blades, the most readable one"""
import math
import unicodedata

import pyclipper as pc

from . import params
from .core import Doc
from .geoart import AND, SUB, _clip, _grad, _out, _page
from .geoart11 import _steps
from .geoart12 import Kit
from .geoart14 import TAU, pen
from .geoart16 import _colors
from .geoart17 import ALL
from .geoart19 import _union
from .overprint import SC
from .overprint import _union as _join

#        ground, colours from top to bottom
METAL = [("#050505", ["#FFFFFF", "#FFFFFF"]), ("#050505", ["#F4F1EA", "#C9C2B4"]), ("#060A06", ["#E6FFD2", "#7CCB4E", "#1F5A17"]), ("#0B0506", ["#FFD9C8", "#E0282E", "#5E0710"]), ("#07060F", ["#EBDDFF", "#8C5CE0", "#2D1466"]), ("#F2EDE2", ["#111111", "#111111"]), ("#0A0A0C", ["#FFF3B8", "#F2A21E", "#A3270F"]), ("#04080D", ["#E9FBFF", "#6FC3E8", "#174A78"]),
         ("#8E1018", ["#0B0304", "#0B0304"]), ("#0D0A0B", ["#E8D9C0", "#A8824E", "#5A3A1E"]), ("#12060F", ["#FFD1F0", "#FF3D9A", "#6B0F4A"])]


def _thorn(k, x, y, a, L, w, curl, base=0.0):
    """A horn that starts w wide at (x, y), runs L long in the direction a and bends by curl; base widens its foot."""
    n = max(8, int(L * 70))
    A, B = [], []
    d = L / n
    for i in range(n + 1):
        t = i / n
        r = w / 2 * ((1 - t) ** 1.2 + base * max(0, 1 - t * 4) ** 2) + 0.0003
        A.append((x - r * math.sin(a), y + r * math.cos(a)))
        B.append((x + r * math.sin(a), y - r * math.cos(a)))
        x, y = x + d * math.cos(a), y + d * math.sin(a)
        a += curl / n
    return k.poly(A + B[::-1]), (x, y, a)


def _round(polys, *steps):
    """Grow and shrink one after another with round corners, dropping points too close together to see."""
    for d in steps:
        o = pc.PyclipperOffset(2, 0.12 * SC)
        o.AddPaths(polys, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        polys = [r for r in pc.CleanPolygons(o.Execute(d * SC), 0.35 * SC) if len(r) > 2]
    return polys


def _antler(k, rng, x, y, a, L, w, depth, R):
    P, (x1, y1, a1) = _thorn(k, x, y, a, L, w, rng.uniform(-0.8, 0.8))
    R += P
    if depth:
        for t in (0.28, 0.5, 0.72):
            if rng.random() < 0.88:
                z = rng.choice([-1, 1])
                _antler(k, rng, x + (x1 - x) * t, y + (y1 - y) * t, a + (a1 - a) * t + z * rng.uniform(0.45, 0.95), L * rng.uniform(0.35, 0.62), w * (1 - t) * 0.95, depth - 1, R)


#          stroke, thorns per letter height, thorn size, webbing between strokes, wings
LOOK = {"slam": (0.25, 11, 0.95, 0.02, 0.5), "roots": (0.17, 8, 0.8, 0.012, 0.45), "drip": (0.27, 5, 0.7, 0.026, 0.35), "barbed": (0.16, 7, 1.15, 0.01, 0.6), "blade": (0.2, 3, 1.2, 0.016, 0.7)}


def _stroke(k, rng, pts, w, look, R, H, end, seen):
    """One stroke of a letter: swelling, sharp at its ends, with thorns along both sides."""
    _sw, many, size, _web, _wing = LOOK[look]
    P = []
    for p, q in zip(pts, pts[1:]):
        n = max(1, int(math.dist(p, q) / (0.05 * H)))
        P += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    P.append(pts[-1])
    n = len(P)
    if n < 2:
        return
    ph, f = rng.uniform(0, TAU), rng.uniform(1.5, 3)
    A, B, ang = [], [], []
    for i, (x, y) in enumerate(P):
        p, q = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        ang.append(a)
        t = i / (n - 1)
        up = abs(math.sin(a))                                                 # uprights are heavy, cross strokes thin
        r = w / 2 * (0.56 + 0.5 * up) * (0.9 + 0.2 * math.sin(f * TAU * t + ph)) * (0.72 + 0.28 * math.sin(math.pi * t) ** 0.4)
        if look != "blade":
            r *= rng.uniform(0.9, 1.1)
        A.append((x - r * math.sin(a), y + r * math.cos(a)))
        B.append((x + r * math.sin(a), y - r * math.cos(a)))
        seen.append((x, y, r, a))
    R += k.poly(A + B[::-1])
    length = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
    side = rng.choice([-1, 1])
    for j in range(int(length / H * many + rng.random())):                    # thorns: they lean along the stroke, now left, now right
        i = rng.randrange(1, n) if n > 2 else 1
        side = -side
        lean = rng.choice([0.6, 0.9, 1.2, -0.8 + math.pi])
        L = w * size * rng.uniform(0.55, 1.35)
        s = A[i] if side > 0 else B[i]
        x, y = P[i][0] * 0.35 + s[0] * 0.65, P[i][1] * 0.35 + s[1] * 0.65
        R += _thorn(k, x, y, ang[i] + side * lean, L, w * rng.uniform(0.3, 0.5), side * rng.uniform(-1.0, 0.4), 0.7)[0]
    for i in (0, n - 1):                                                      # the ends run out into horns, up at the top and down at the foot
        a = ang[i] + (math.pi if i == 0 else 0)
        x, y = P[i]
        up = -1 if y < end[0] else 1
        for q in range(2 if look != "blade" else 1):
            t = a + rng.uniform(-0.55, 0.55) if q == 0 else up * math.pi / 2 + rng.uniform(-0.6, 0.6)
            R += _thorn(k, x, y, t, w * size * rng.uniform(1.1, 2.1), w * (0.72 if q == 0 else 0.5), rng.uniform(-1.1, 1.1), 0.5)[0]


def _word(rng, k, line, look, y0, hh, span, mirror, R, seen):
    """A line of letters between -span and span whose outer letters are taller. Returns where each letter ended up."""
    sw, _m, _s, _w, wing = LOOK[look]
    wing *= rng.uniform(0.7, 1.35)
    ws = [max(0.42, max(x for s in ALL[c] for x, _ in s)) + 0.2 for c in line]
    total = sum(ws)
    dip = rng.uniform(0.0, 0.5)                                               # how much the line sags in the middle
    x, out = -span if not mirror else 0.0, []
    unit = (2 * span if not mirror else span) / total
    for c, wd in zip(line, ws):
        u = (x + wd * unit / 2) / span
        e = abs(u) ** 1.7
        h = hh * (0.86 + wing * e)
        top = y0 - hh / 2 - (h - hh * 0.86) * (0.62 + 0.2 * dip) + hh * 0.12 * dip * (1 - e)
        g = ALL[c]
        gw = max(0.12, max(a for s in g for a, _ in s))
        bw = (wd - 0.2) * unit if gw > 0.2 else 0
        w = min(unit * sw * 1.05, hh * 0.24, 0.0 + (0.062 if not mirror else 0.075) * (sw / 0.25) ** 0.5)
        lean = 0.12 * u * rng.uniform(0.6, 1.3)
        f = lambda a, b: (x + 0.1 * unit + (a / gw * bw if bw else (wd - 0.2) * unit / 2) + lean * (0.5 - b) * h * 0.5, top + b * h + 0.02 * hh * math.sin(7 * a + 3 * b))
        n0 = len(seen)
        for s in g:
            s = s if len(s) < 14 else s[::3] + [s[-1]]
            _stroke(k, rng, [f(a, b) for a, b in s], w, look, R, h, (top + h / 2,), seen)
        mine = seen[n0:]
        ty, by = min(q[1] for q in mine), max(q[1] for q in mine)
        tops, feet = [q[:2] for q in mine if q[1] < ty + 0.1 * h], [q[:2] for q in mine if q[1] > by - 0.1 * h]     # where horns can grow from
        edge = max(abs(q[0]) for q in mine)
        out.append((x + wd * unit / 2, top, top + h, w, u, tops, feet, edge))
        x += wd * unit
    return out


def _metal(rng, W, H, look):
    bg, tone = _colors(rng, METAL)
    raw = unicodedata.normalize("NFKD", (params.get().word or "")).upper()
    lines = ["".join(c for c in q if c in ALL) for q in raw.replace("-", " ").replace("_", " ").split()]
    lines = [q for q in lines if q][:4]
    word = " ".join(lines)
    if len(lines) > 1:                                                        # short words share a line
        joined = [lines[0]]
        for q in lines[1:]:
            if len(joined[-1]) + len(q) <= 7 and len(lines) > 2:
                joined[-1] += q
            else:
                joined.append(q)
        lines = joined
    doc = Doc(W, H, bg)
    doc.layer("Logo")
    m = min(W, H)
    page = _page(W, H)
    k = Kit(doc, "Logo", tone[0])
    k.frame(W / 2, H / 2, m, page)
    sw, many, size, web, wing = LOOK[look]
    R, seen = [], []
    mirror = not word
    if mirror:
        pool = [c for c in ALL if c not in "I1!?#&"]
        n = rng.choice([3, 3, 4, 4, 5])
        lines = ["".join(rng.choice(pool) for _ in range(n))]
        if rng.random() < 0.4:
            lines.append("".join(rng.choice(pool) for _ in range(max(2, n - 1))))
    longest = max(len(q) for q in lines) * (2 if mirror else 1)
    span = 0.72
    hh = min(0.62, max(0.2, 2 * span / longest * 1.75))
    gap = hh * 1.12
    spots = []
    for i, q in enumerate(lines):
        y = (i - (len(lines) - 1) / 2) * gap
        s = span * min(1.0, max(0.5, len(q) * (2 if mirror else 1) / longest * (1.0 if i == 0 else 0.92)) + (0.08 if i == 0 else 0))
        spots.append(_word(rng, k, q, look, y, hh * (1 if i == 0 else 0.9), s, mirror, R, seen))
    w0 = spots[0][0][3]
    first, last = spots[0], spots[-1]
    # long horns from the tops of the first line and the feet of the last one
    for S, up in ((first, -1), (last, 1)):
        for _x, _t, _b, w, u, tops, feet, _e in S:
            foot = tops if up < 0 else feet
            for _ in range(rng.choice([1, 2, 2]) if look != "blade" else 1):
                L = (hh * rng.uniform(0.18, 0.4)) * (0.55 + 0.85 * abs(u) if up < 0 else 1.15 - 0.5 * abs(u))
                x, y = rng.choice(foot)
                R += _thorn(k, x, y, up * math.pi / 2 + (0.5 * u + rng.uniform(-0.3, 0.3)) * -up, L, w * rng.uniform(0.5, 0.8), rng.uniform(-0.8, 0.8), 0.6)[0]
            if look == "roots":
                for _ in range(3):
                    x, y = rng.choice(foot)
                    _antler(k, rng, x, y, up * math.pi / 2 + rng.uniform(-0.6, 0.6), hh * rng.uniform(0.2, 0.42), w * 0.42, 2, R)
    # the wings: the same on both sides
    for S, up in ((first, -1), (last, 1)):
        _x, t, b, w = S[-1][:4]
        near = lambda y, z: max([q[0] * z for q in seen if abs(q[1] - y) < 0.06 * hh] or [S[-1][7]]) - 0.2 * w      # the outermost stroke at a height
        x0 = 2 * k.cx * SC
        n = {"slam": 4, "roots": 4, "drip": 2, "barbed": 4, "blade": 3}[look]
        for q in range(n):
            y = t + (b - t) * (q + 0.5) / n
            a = -0.95 + 1.7 * q / max(1, n - 1) + rng.uniform(-0.2, 0.2)
            if up > 0:
                a += 0.35
            ws, xe = [], near(y, 1) + 1.4 * w
            L = hh * rng.uniform(0.45, 0.85) * (1.15 if q == 0 else 0.85)
            if look == "roots":
                _antler(k, rng, xe - 1.4 * w, y, a, L, w * 0.7, 2, ws)
            else:
                P, (x1, y1, a1) = _thorn(k, xe - 1.4 * w, y, a, L, w * 1.05, rng.choice([-1, 1]) * rng.uniform(0.5, 1.5), 0.6)
                ws += P
                for z in range(2 if look != "blade" else 1):
                    f = 0.35 + 0.3 * z
                    ws += _thorn(k, xe - 1.4 * w + (x1 - xe + 1.4 * w) * f, y + (y1 - y) * f, a + (a1 - a) * f + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1), L * rng.uniform(0.3, 0.5), w * 0.42, rng.uniform(-1, 1), 0.7)[0]
            R += ws
            if not mirror:                                                    # the same wing on the other side, moved to where that side's letter ends
                dx = int((near(y, -1) - near(y, 1)) * k.U * SC)
                R += [[(int(x0 - u_) - dx, v_) for u_, v_ in r][::-1] for r in ws]
    # a spine through the middle
    yb, yt = max(q[2] for q in last), min(q[1] for q in first)
    c0 = min(abs(q[0]) for q in seen) + 1.2 * w0
    mid = [q[1] for q in seen if abs(q[0]) <= c0]
    cb, ct = max(mid) + 0.6 * w0, min(mid) - 0.6 * w0                         # it grows out of the letters, never beside them
    R += _thorn(k, 0, cb - w0, math.pi / 2, hh * rng.uniform(0.5, 0.95), w0 * 1.0, 0, 0.5)[0]
    if rng.random() < 0.6:
        R += _thorn(k, 0, ct + w0, -math.pi / 2, hh * rng.uniform(0.3, 0.6), w0 * 0.9, 0, 0.5)[0]
    if look == "barbed":                                                      # wire that crosses the letters
        for q in range(rng.choice([1, 2])):
            y1, bow = (yt + yb) / 2 + rng.uniform(-0.2, 0.3) * (yb - yt), rng.uniform(-0.3, 0.3) * hh
            wire = [(span * 1.12 * (2 * i / 60 - 1), y1 + bow * math.cos(math.pi * (i / 60 - 0.5)) * 1.0) for i in range(61)]
            R += pen(k, wire, w0 * 0.17)
            for i in range(2, 60, 3):
                x, y = wire[i]
                for z in (-1, 1):
                    R += _thorn(k, x, y, z * 1.25 + rng.uniform(-0.2, 0.2), w0 * 0.85, w0 * 0.22, 0)[0] + _thorn(k, x, y, math.pi - z * 1.25, w0 * 0.85, w0 * 0.22, 0)[0]
    U = _union(R)
    if mirror:
        half = _clip(U, k.poly([(0, -3), (3, -3), (3, 3), (0, 3)]), AND)
        x0 = 2 * k.cx * SC
        U = _join(half + [[(int(x0 - x), y) for x, y in r][::-1] for r in half])
    # flesh grows in the corners where strokes and thorns meet
    e = web * min(hh, 0.36 if word else 0.5) / 0.4 * k.U
    U = _round(U, e, -e)
    if look == "slam":                                                        # eaten through with holes
        D = []
        for x, y, r, a in rng.sample(seen, min(len(seen), int(len(seen) * (0.05 if word else 0.09)))):
            q = r * rng.uniform(0.22, 0.5)
            for z in ((-1, 1) if mirror else (1,)):
                D += k.ell(x * z, y, q * rng.uniform(0.7, 1.7), q * 0.8, rot=(a if z > 0 else math.pi - a) + rng.uniform(-0.4, 0.4), a0=0.0)
        U = _clip(U, _union(D), SUB)
    if look == "drip" or rng.random() < 0.25:                                 # drops hang from the lowest edges
        pts = [(x / SC / k.U - k.cx / k.U, y / SC / k.U - k.cy / k.U, r[i - 1], r[(i + 1) % len(r)]) for r in U for i, (x, y) in enumerate(r)]
        low = [(x, y) for x, y, p, q in pts if p[1] / SC / k.U - k.cy / k.U < y - 1e-5 and q[1] / SC / k.U - k.cy / k.U < y - 1e-5]
        low = [q for q in low if q[1] > (yt + yb) / 2 - hh * 0.1] or low
        D = []
        for x, y in rng.sample(low, min(len(low), 60 if look == "drip" else 22)):
            L = hh * rng.uniform(0.06, 0.4 if look == "drip" else 0.2) * (0.6 + 0.8 * rng.random())
            w = w0 * rng.uniform(0.1, 0.24)
            for z in ((-1, 1) if mirror else (1,)):
                D += _thorn(k, x * z, y - w, math.pi / 2, L, w, 0, 1.6)[0]
                if rng.random() < 0.3 and look == "drip":
                    D += k.ell(x * z, y + L * 1.12, w * 0.45, w * 0.8)
        U = _join(U + _union(D))
        U = _round(U, e * 0.35, -e * 0.35)
    U = _round(U, -0.0007 * k.U, 0.0007 * k.U)  # dust and hairlines go
    U = [r for r in U if abs(pc.Area(r)) > (0.0022 * k.U * SC) ** 2]
    xs, ys = [x / SC for r in U for x, _ in r], [y / SC for r in U for _, y in r]
    f = min(0.9 * W / (max(xs) - min(xs)), 0.86 * H / (max(ys) - min(ys)))    # to the size of the page
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    U = _clip([[(int((W / 2 + (x / SC - cx) * f) * SC), int((H / 2 + (y / SC - cy) * f) * SC)) for x, y in r] for r in U], page, AND)
    k.frame(0, 0, m, page)
    hy = (max(ys) - min(ys)) * f / 2
    if len(set(tone)) == 1:
        k.put(U, tone[0])
    else:
        _grad(doc, "Logo", U, (W / 2, H / 2 - hy), (W / 2, H / 2 + hy), _steps(tone, 80))
    what = {"slam": ("Dense Thorny", "Brutal"), "roots": ("Branching Roots", "Atmospheric"), "drip": ("Dripping", "Gory Horror Style"), "barbed": ("Barbed Wire", "Hardcore"), "blade": ("Sharp Curved", "Gothic")}[look]
    tags = ["metal", "death metal", "black metal", "grindcore", "logo", "spikes", "thorns", "gothic", "tattoo", "horror", "dark", "merch", "lettering"]
    if word:
        nice = word.title()
        title = f"{nice} In {what[0]} Extreme Metal Lettering, {what[1]} Death Metal And Grindcore Style Logo, Spiky Gothic Band Typography"
        return doc, _out("metal_" + look, f"{nice} Metal Lettering", title, [f"{nice} Metal Logo", "Spiky Band Lettering", "Grindcore Typography"], f"The word {nice} in thorny lettering in the manner of extreme metal band logos.", tags + ["typography", word.lower()], tone, bg)
    title = f"{what[0]} Extreme Metal Emblem, Symmetrical Illegible Ornament, {what[1]} Death Metal And Grindcore Aesthetic, Gothic Tattoo And Merch Design"
    return doc, _out("metal_" + look, "Metal Emblem", title, ["Extreme Metal Emblem", "Spiky Symmetrical Ornament", "Gothic Horned Symbol"], "A mirrored tangle of strokes and thorns in the manner of extreme metal logos, without any readable name.", tags + ["emblem", "symmetry", "ornament"], tone, bg)


STYLES = {"metal_slam": "Brutal and thorny (grindcore)", "metal_roots": "Roots and branches (black metal)", "metal_drip": "Dripping (death metal)", "metal_barbed": "Barbed wire (hardcore)", "metal_blade": "Curved blades (easiest to read)"}
GENERATORS = {k: (lambda rng, W, H, pal=None, look=k[6:]: _metal(rng, W, H, look)) for k in STYLES}
