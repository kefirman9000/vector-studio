"""Built on the late December poster references (own designs, general techniques):
  ink_grid       - simple shapes on a strict grid in two see-through inks that darken where they cross
  line_cuts      - a panel cut by a few straight heavy lines, mostly white with a few flat colours
  ribbon_tangle  - long shaded ribbons that loop over and under each other round an open middle
  beach_parasols - rows of striped parasols seen from above, half in sun and half in shade
  tube_glyphs    - chunky outlined tubes repeated in overlapping rows, one line of them lit by a gradient"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot
from .geoart11 import _steps
from .geoart12 import Kit, _join
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC, _union
from .retro3d import seal

TAU = 2 * math.pi
WHITE = "#FFFFFF"


def pen(k, pts, w, closed=False, round_=True):
    """A line of width w through the points (in the kit's units), as an area."""
    o = pc.PyclipperOffset(3.0, SC * 0.4)
    P = [(int((k.cx + x * k.U) * SC), int((k.cy + y * k.U) * SC)) for x, y in pts]
    o.AddPath(P, pc.JT_ROUND if round_ else pc.JT_MITER, pc.ET_CLOSEDLINE if closed else (pc.ET_OPENROUND if round_ else pc.ET_OPENBUTT))
    return o.Execute(w / 2 * k.U * SC)


def smooth(pts, closed=False, n=14):
    m, out = len(pts), []
    g = (lambda i: pts[i % m]) if closed else (lambda i: pts[max(0, min(m - 1, i))])
    for i in range(m if closed else m - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for q in range(n):
            t = q / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out if closed else out + [pts[-1]]


# ---------------------------------------------------------------- two inks on a grid
INK2 = [("#F6EADB", "#E84A6A", "#1F6FA8"), ("#F7F1E3", "#FF5A4E", "#1C7F86"), ("#F4EFE6", "#F5B81E", "#3A3FA8"), ("#F3EEE4", "#FF7FA8", "#1F8A5A"), ("#F6EFE4", "#F2762E", "#2A6FB0"), ("#F5ECDC", "#EFC21A", "#D8375E"), ("#EFF1EA", "#3FB6A0", "#E2484A")]


def ink_grid(rng, W, H, pal=None):
    from . import params
    import random
    paper, a, b = rng.choice(INK2)
    if params.get().color_seed:                                               # New colors: another pair of inks, mixed the same honest way
        paper, a, b = random.Random(params.get().color_seed).choice(INK2)
    doc = Doc(W, H, paper)
    doc.layer("Print")
    m = min(W, H)
    n = rng.choice([4, 5, 6, 7])
    mg = m * 0.055
    nx, ny = (max(1, round((W - 2 * mg) / ((H - 2 * mg) / n))), n) if W >= H else (n, max(1, round((H - 2 * mg) / ((W - 2 * mg) / n))))
    nx, ny = nx * 2, ny * 2                                                   # half cells, so shapes can lie between each other
    cw = ch = min((W - 2 * mg) / nx, (H - 2 * mg) / ny)                       # true squares, so circles stay round
    mx, my = (W - cw * nx) / 2, (H - ch * ny) / 2
    gap = cw * 0.09

    def shape(x, y, w, h):
        x0, y0, x1, y1 = mx + x * cw + gap / 2, my + y * ch + gap / 2, mx + (x + w) * cw - gap / 2, my + (y + h) * ch - gap / 2
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        square = abs(w - h) < 1
        kind = rng.choice(["disc", "disc", "tri", "tri", "box", "half", "half", "quarter", "tri2"] if square and w > 1 else ["tri", "tri", "box"] if square else ["box", "box", "tri", "dome", "dome"] if max(w, h) == 2 * min(w, h) else ["box"])
        if kind == "disc":
            return [_ell(cx, cy, rx, ry, n=120)]
        if kind == "tri":
            c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            del c[rng.randrange(4)]
            return [c]
        if kind == "tri2":
            return [[(cx, y0), (x1, y1), (x0, y1)] if rng.random() < 0.5 else [(cx, y1), (x1, y0), (x0, y0)]]
        if kind in ("half", "dome"):
            q = rng.randrange(4) if square else (0 if w > h else 1) + rng.choice([0, 2])
            return [{0: _ell(cx, y1, rx, min(2 * ry, rx), math.pi, TAU, n=80), 1: _ell(x0, cy, min(2 * rx, ry), ry, -math.pi / 2, math.pi / 2, n=80),
                     2: _ell(cx, y0, rx, min(2 * ry, rx), 0, math.pi, n=80), 3: _ell(x1, cy, min(2 * rx, ry), ry, math.pi / 2, 1.5 * math.pi, n=80)}[q]]
        if kind == "quarter":
            q = rng.randrange(4)
            ox, oy = (x0, y0) if q == 0 else (x1, y0) if q == 1 else (x1, y1) if q == 2 else (x0, y1)
            return [[(ox, oy)] + _ell(ox, oy, 2 * rx, 2 * ry, q * math.pi / 2, (q + 1) * math.pi / 2, n=60)]
        return [_rect(x0, y0, x1, y1)]

    def plate(shift):
        used, out = [[False] * nx for _ in range(ny)], []
        for w, h, tries in ((4, 4, 2), (6, 1, 3), (1, 6, 2), (4, 2, 7), (2, 4, 7), (3, 1, 6), (1, 3, 6), (2, 2, 38), (1, 2, 8), (2, 1, 8), (1, 1, 26)):
            for _ in range(int(tries * nx * ny / 90)):
                x, y = rng.randint(0, max(0, nx - w)), rng.randint(0, max(0, ny - h))
                if x + w > nx or y + h > ny or any(used[j][i] for j in range(y, y + h) for i in range(x, x + w)):
                    continue
                if (w, h) in ((2, 2), (4, 4)) and rng.random() < 0.3:       # a hole in the print
                    for j in range(y, y + h):
                        for i in range(x, x + w):
                            used[j][i] = True
                    continue
                for j in range(y, y + h):
                    for i in range(x, x + w):
                        used[j][i] = True
                out += shape(x, y, w, h)
        P = _union(_polys(out))
        s = shift * SC
        return [[(int(u + s), int(v + s * 0.6)) for u, v in r] for r in P]
    A, B = plate(0), plate(m * 0.0025)                                        # the second ink never lands exactly
    ov = "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * int(b[i:i + 2], 16) / 255) for i in (1, 3, 5))
    ov = mix(ov, "#0C0A1E", 0.25)
    _put(doc, "Print", _clip(A, B, SUB), a)
    _put(doc, "Print", _clip(B, A, SUB), b)
    _put(doc, "Print", _clip(A, B, AND), ov)
    title = "Two Color Overprint Of Circles, Triangles And Bars On A Grid, Bold Screen Print Look, Modernist Geometric Poster Background"
    return doc, _out("ink_grid", "Two Ink Grid Shapes", title, ["Two Color Overprint Shapes", "Geometric Screen Print", "Modernist Shapes Poster"], "Simple shapes in two transparent inks lie on one grid and turn dark where they overlap.",
                     ["overprint", "screen print", "bauhaus", "circles", "triangles", "two color", "modernist", "poster", "swiss"], [a, b, ov], paper)


# ---------------------------------------------------------------- a few straight cuts
PANE = [["#E23D62", "#F0861E", "#8E8CC8", "#111111"], ["#1FA083", "#9FB4B0", "#E05A78", "#2B7FB8"], ["#E39AA2", "#DCCB62", "#49AEC2", "#111111"], ["#F25C3B", "#2A4FA8", "#F2C230", "#B9C7D6"], ["#6A3FB0", "#F28AB2", "#3BC4A4", "#111111"], ["#0F6E5C", "#F4A63A", "#E8593F", "#C9D8CF"]]


def line_cuts(rng, W, H, pal=None):
    m = min(W, H)
    n = max(1, round(W / H / 0.72)) if W > H else 1
    ny = max(1, round(H / W / 1.4)) if H > W else 1
    ground = rng.choice([WHITE, "#F2F2F0", None])
    sets = rng.sample(PANE, min(len(PANE), n * ny))
    if ground is None:
        ground = mix(sets[0][rng.randrange(3)], WHITE, 0.12)
    doc = Doc(W, H, ground)
    doc.layer("Panels")
    gx = m * 0.07
    pw, ph = (W - gx * (n + 1)) / n, (H - gx * (ny + 1)) / ny
    angs = [rng.uniform(0.32, 0.5) * rng.choice([1, -1]), 0]
    angs[1] = math.pi / 2 - angs[0] * rng.uniform(0.35, 0.8)                  # two directions, close to square on each other
    seed = [(rng.random(), rng.random(), rng.random()) for _ in range(60)]
    same = rng.random() < 0.5                                                 # the same cuts in other colours, or every panel cut its own way
    used = []
    for i in range(n * ny):
        x0, y0 = gx + (i % n) * (pw + gx), gx + (i // n) * (ph + gx)
        F = _polys([_rect(x0, y0, x0 + pw, y0 + ph)])
        cells = [[(x0, y0), (x0 + pw, y0), (x0 + pw, y0 + ph), (x0, y0 + ph)]]
        lw = m * 0.013
        for q in range(rng.choice([6, 7, 8]) if not same else 7):
            u, v, w = seed[q] if same else (rng.random(), rng.random(), rng.random())
            area = lambda c: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1]))) / 2
            cells.sort(key=area, reverse=True)
            c = cells.pop(0)
            cx, cy = sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)
            pick = max(range(len(c)), key=lambda z: math.dist(c[z], (cx, cy)) * (0.7 + 0.6 * ((u * 7 + z * 0.37) % 1)))
            t = angs[q % 2] if w > 0.18 else -angs[q % 2]
            px, py = c[pick] if v < 0.45 else (cx + (u - 0.5) * pw * 0.12, cy + (v - 0.7) * ph * 0.12)
            if v < 0.45 and abs(math.sin(math.atan2(cy - py, cx - px) - t)) > 0.45:
                px, py = cx, cy
            nx_, ny_ = -math.sin(t), math.cos(t)
            d = [(p[0] - px) * nx_ + (p[1] - py) * ny_ for p in c]
            A, B = [], []
            for z in range(len(c)):
                p, r, dp, dr = c[z], c[(z + 1) % len(c)], d[z], d[(z + 1) % len(c)]
                if dp >= -1e-6:
                    A.append(p)
                if dp <= 1e-6:
                    B.append(p)
                if dp * dr < -1e-6:
                    f = dp / (dp - dr)
                    s = (p[0] + (r[0] - p[0]) * f, p[1] + (r[1] - p[1]) * f)
                    A.append(s)
                    B.append(s)
            if min(area(A) if len(A) > 2 else 0, area(B) if len(B) > 2 else 0) < pw * ph * 0.018:
                cells.append(c)
                continue
            cells += [A, B]
        cols = sets[i % len(sets)]
        order = list(range(len(cells)))
        rng.shuffle(order)
        _put(doc, "Panels", _off(F, lw), "#111111")
        fill = (cols + [cols[0]])[:max(3, round(len(cells) * 0.55))]
        for z, c in enumerate(order):
            _put(doc, "Panels", _off(_polys([cells[c]]), -lw * 0.55), fill[z] if z < len(fill) else WHITE)
        used += cols
    title = "Panels Cut By Bold Black Lines Into Flat Color Shapes, Minimal Abstract Geometric Covers, White Space And Bright Accents, Modern Graphic Background"
    return doc, _out("line_cuts", "Bold Line Panels", title, ["Bold Line Color Panels", "Minimal Geometric Panels", "Abstract Line Cut Covers"], "A few heavy straight lines divide white panels into large shapes, some of them filled with flat colour.",
                     ["black lines", "panels", "minimal", "cover design", "white space", "triangles", "flat color", "contemporary"], list(dict.fromkeys(used)), ground)


# ---------------------------------------------------------------- ribbons
RIB = [("#F4F6FA", ["#F2385A", "#FF7F50", "#FFC94A", "#E0457A"], ["#1C4FD8", "#23A6E8", "#5FE0C8", "#243BB0"]), ("#FFF4EC", ["#FF4F8B", "#FF9A5C", "#FFD25C", "#F2386E"], ["#5B2BD9", "#8F5BF0", "#38C6E0", "#4A1FB8"]), ("#F1F7F5", ["#00A88F", "#7FD86A", "#F4E04A", "#0E8C7C"], ["#1D3FB0", "#3E8BF0", "#6FD6EE", "#16308C"]),
       ("#14122A", ["#FF3D7F", "#FF8A3C", "#FFE14D", "#FF2E5E"], ["#4B3BFF", "#22B8F0", "#5CF0D0", "#3A22C8"]), ("#FBF3E4", ["#D9381E", "#EE8A2A", "#F6C65A", "#B52A1A"], ["#0F4C5C", "#1F8A8C", "#8CCDC0", "#0B3844"])]


def ribbon_tangle(rng, W, H, pal=None):
    bg, front, back = rng.choice(RIB)
    doc = Doc(W, H, bg)
    doc.layer("Shadow")
    doc.layer("Ribbons")
    page = _page(W, H)
    m = min(W, H)
    X, Y = W / m, H / m
    form = rng.choice(["frame", "frame", "full", "corner"])
    dark = luminance(bg) < 0.2
    # knots of loops; one ribbon runs through each
    spots = []
    if form == "frame":
        rows = [0.16, Y - 0.16] if X >= 0.85 * Y else [0.17, Y - 0.17]
        for y in rows:
            for q in range(max(1, round(X / 0.75))):
                nq = max(1, round(X / 0.75))
                spots.append((X * (q + 0.5) / nq, y, X / nq * 0.56, 0.17))
        if X > 1.3:
            spots += [(0.2, Y / 2, 0.19, 0.27), (X - 0.2, Y / 2, 0.19, 0.27)]
    elif form == "full":
        for j in range(max(1, round(Y / 0.6))):
            for i in range(max(1, round(X / 0.75))):
                a, b = max(1, round(X / 0.75)), max(1, round(Y / 0.6))
                spots.append((X * (i + 0.5) / a, Y * (j + 0.5) / b, X / a * 0.52, Y / b * 0.5))
    else:
        spots = [(0.3, 0.26, 0.38, 0.27), (X - 0.3, Y - 0.26, 0.38, 0.27), (X * 0.5, 0.14, 0.3, 0.15), (X * 0.5, Y - 0.14, 0.3, 0.15)]
    quads, shadow = [], []
    for si, (cx, cy, rx, ry) in enumerate(spots):
        for z in range(2):
            loops = rng.choice([2, 3])
            pts = []
            a, d = rng.uniform(0, TAU), rng.choice([-1, 1])
            for i in range(loops * 5):                                        # a loose round wander inside the spot
                t = i / (loops * 5)
                r = 0.62 + 0.38 * math.sin(t * TAU * rng.choice([1, 2]) + si)
                ox, oy = 0.55 * math.cos(t * TAU + z * 2), 0.42 * math.sin(t * TAU + z)
                pts.append((cx + rx * (ox + (0.4 + 0.24 * r) * math.cos(a + d * i * TAU / 5 + rng.uniform(-0.1, 0.1))), cy + ry * (oy + (0.5 + 0.25 * r) * math.sin(a + d * i * TAU / 5 + rng.uniform(-0.1, 0.1)))))
            C = smooth(pts, True, 26)
            for _ in range(30):                                               # iron out the last kinks
                C = [((C[i - 1][0] + C[i][0] * 2 + C[(i + 1) % len(C)][0]) / 4, (C[i - 1][1] + C[i][1] * 2 + C[(i + 1) % len(C)][1]) / 4) for i in range(len(C))]
            n = len(C)
            w0 = rng.uniform(0.042, 0.058)
            f0, c0, zz = rng.uniform(0, TAU), rng.uniform(0, 4), rng.uniform(0, TAU)
            turns = rng.choice([1, 2])
            E = []
            for i, (x, y) in enumerate(C):
                t = i / n
                f = f0 + 0.9 * math.sin(TAU * turns * t + zz)                 # the way the ribbon's width points turns slowly
                E.append((x, y, x + w0 * math.cos(f), y + w0 * math.sin(f), f))
            for i in range(n):
                x0, y0, u0, v0, f = E[i]
                x1, y1, u1, v1, _ = E[(i + 1) % n]
                x2, y2, u2, v2, _ = E[(i + 2) % n]
                tx, ty = x1 - x0, y1 - y0
                L = math.hypot(tx, ty) or 1e-9
                side = (tx * math.sin(f) - ty * math.cos(f)) / L              # which face we see, and how flat it lies
                ramp = front if side > 0 else back
                pos = (c0 + i / n * 4 * loops / 2) % 4
                q = int(pos)
                c = mix(ramp[q], ramp[(q + 1) % 4], pos - q)
                s = abs(side)
                hi = 0.5 + 0.5 * math.sin(math.atan2(ty, tx) * 2 + 1.0)
                c = mix(c, "#0A0620" if dark else "#200A28", 0.34 * (1 - s) ** 1.5 + 0.1 * (1 - hi))
                c = mix(c, WHITE, 0.34 * max(0.0, (s - 0.55) / 0.45) * max(0.0, hi - 0.45) ** 1.5 * 2.4)
                quads.append((0, si, z, i, [(x0, y0), (x1, y1), (x2, y2), (u2, v2), (u1, v1), (u0, v0)], c))
                if i % 2 == 0:
                    shadow.append([(x0, y0), (x2, y2), (u2, v2), (u0, v0)])
    k = Kit(doc, "Shadow", "#000000")
    k.frame(0, 0, m, page)
    c = pc.Pyclipper()
    rs = [[(int(x * m * SC), int(y * m * SC)) for x, y in r] for r in shadow]
    rs = [r if pc.Orientation(r) else r[::-1] for r in rs if pc.Area(r)]
    c.AddPaths(rs, pc.PT_SUBJECT, True)
    S = c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    tint = mix(bg, "#2A1A50" if not dark else "#000000", 0.9)
    for q in range(9):                                                        # a soft shadow: rings that get darker inwards
        d = 0.016 - q * 0.0027
        P = _off([[(int(u - 0.012 * m * SC), int(v + 0.02 * m * SC)) for u, v in r] for r in S], d * m, pc.JT_ROUND)
        _put(doc, "Shadow", _clip(P, page, AND), mix(bg, tint, 0.022 * (q + 1)))
    first = list(range(len(spots) * 2))                                       # which ribbon lies on top is left to chance; each one runs over its own earlier part
    rng.shuffle(first)
    quads.sort(key=lambda e: (first[e[1] * 2 + e[2]], e[3]))
    run, last = [], None

    def flush():
        if run:
            _put(doc, "Ribbons", _clip(_union(_polys(run)), page, AND), last[1])
    for dp, si, z, i, r, col in quads:
        r = [(x * m, y * m) for x, y in r]
        key = ((dp, si, z), col)
        if key != last:
            flush()
            run, last = [], key
        run.append(r)
    flush()
    where = {"frame": "Border Frame With Copy Space", "full": "Playful Chaos Background", "corner": "Corner Design With Copy Space"}[form]
    title = f"Tangle Of Colorful 3D Ribbons Looping Over And Under With Soft Shadows, {where}, Joyful Modern Abstract Celebration Design"
    return doc, _out("ribbon_tangle", "Tangled Ribbons", title, ["Tangled Color Ribbons", "3D Ribbon Loops", "Playful Ribbon Frame" if form == "frame" else "Ribbon Swirls"], "Long two-sided ribbons loop and cross each other and throw soft shadows on the page.",
                     ["ribbon", "loops", "3d", "swirl", "tangle", "celebration", "party", "copy space", "curls"], front + back[:3], bg)


# ---------------------------------------------------------------- parasols
#       sand, shadow, shade colours (base, stripes...), sun colours (base, stripes...), ink
SAND = [("#FFCF8A", "#D96A5C", ["#4C8BE0", "#1A2A6C", "#F2545B", "#2F58B8"], ["#FFFDF5", "#F2545B", "#FFB52E", "#A8D8F0"], "#14204E"), ("#F9D7A0", "#D98A5A", ["#2FA6A0", "#0C4A5A", "#F06A4A", "#0F7A80"], ["#FFFFFF", "#F06A4A", "#F9C846", "#8FDDD2"], "#0A3444"),
        ("#FFD9C2", "#E88F86", ["#E0567A", "#7A1840", "#F29A4A", "#B02A5C"], ["#FFF8EE", "#F29A4A", "#F7B5C4", "#E0567A"], "#4A1030"), ("#F6E3B4", "#C9A15A", ["#3F7FD0", "#12326E", "#E8463A", "#1F55A8"], ["#FFFFFF", "#E8463A", "#8FC0F0", "#F6B73C"], "#0C2250"),
        ("#BFE6DA", "#5FA79A", ["#F07A3A", "#7A2A10", "#F6C445", "#C9501E"], ["#FFFDF2", "#F6C445", "#F59A7A", "#2F8F86"], "#3A1A10"), ("#8F7BEA", "#4E36B0", ["#FF6FA0", "#5A0F5E", "#FFC23A", "#D02C80"], ["#FFFFFF", "#FFC23A", "#FF9CC0", "#5CD6E0"], "#2A0A4A")]


def beach_parasols(rng, W, H, pal=None):
    sand, sh, dim, lit, ink = rng.choice(SAND)
    doc = Doc(W, H, sand)
    doc.layer("Beach")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Beach", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    gores = rng.choice([8, 8, 10])
    nst = rng.choice([9, 11, 13])
    a0 = rng.choice([math.pi / gores, 0])
    sunl, sunr = rng.choice([(-0.42, 0.13), (-0.38, 0.2), (0.3, 0.87)])       # where the light falls, as shares of a turn
    seqd = [dim[0] if q % 2 else dim[1 + (q // 2) % 3] for q in range(nst + 2)]
    seql = [lit[0] if q % 2 else lit[1 + (q // 2) % 3] for q in range(nst + 2)]
    tall = Y > X * 1.2

    def parasol(x, y, r, sq, pole=True):
        """x, y: the tip. sq: how flat the ellipse looks (small far away)."""
        ry, hh = r * sq, r * (0.52 - 0.4 * sq)

        def at(t, s):
            """A point on the canopy: t a share of a turn, s from the tip to the rim; straight between ribs."""
            g = (t * TAU - a0) / (TAU / gores)
            i, f = math.floor(g), g - math.floor(g)
            p, q = a0 + i * TAU / gores, a0 + (i + 1) * TAU / gores
            u = math.cos(p) * (1 - f) + math.cos(q) * f
            v = math.sin(p) * (1 - f) + math.sin(q) * f
            return x + r * s * u, y + ry * s * v + hh * s * s
        N = gores * 6
        by = y + hh + r * (0.75 + 0.3 * (1 - sq))                             # the foot
        if pole:
            k.put(pen(k, [(x, y + hh * 0.5), (x, by)], r * 0.05), dim[3])
            for q in (-1, 0, 1):
                k.put(pen(k, [(x, by - r * 0.22), (x + q * r * 0.17, by + r * (0.1 if q == 0 else 0.03))], r * 0.022), WHITE if q else dim[3])
        rim = [at(i / N, 1.0) for i in range(N)]
        for i in range(gores):                                                # the hanging edge
            t0, t1 = (a0 + i * TAU / gores) / TAU, (a0 + (i + 1) * TAU / gores) / TAU
            p, q = at(t0 + 1e-6, 1.0), at(t1 - 1e-6, 1.0)
            if (p[1] + q[1]) / 2 > y + hh - ry * 0.15:
                v = r * (0.075 + 0.05 * (1 - sq))
                e = 0.07
                if math.dist(p, q) < r * 0.02:
                    continue
                F = k.poly([p, q, (q[0] + (p[0] - q[0]) * e, q[1] + (p[1] - q[1]) * e + v), (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e + v)])
                mid = ((t0 + t1) / 2 + 0.5) % 1 - 0.5
                on = sunl < mid < sunr or sunl < mid + 1 < sunr
                if any(abs(pc.Area(z)) > 40 for z in F):
                    k.put(F, lit[3] if on else dim[3])
        S = [at(sunl, s / 24) for s in range(25)] + [at(sunl + (sunr - sunl) * i / 60, 1.02) for i in range(61)] + [at(sunr, 1 - s / 24) for s in range(25)]
        sun = k.poly(S)
        del rim
        for q in range(nst):                                                  # stripes from the rim to the tip, each laid over the last
            s = 1 - q / nst
            ring = k.poly([at(i / N, s) for i in range(N)])
            k.put(ring, seqd[q + 1])
            k.put(_clip(ring, sun, AND), seql[q + 1])
        k.put(k.ell(x, y, r * 0.05, r * 0.04), ink)
        k.put(k.box(x - r * 0.026, y - r * 0.085, x + r * 0.026, y + r * 0.005, r * 0.012), lit[0])
        k.put(k.box(x + r * 0.004, y - r * 0.085, x + r * 0.026, y + r * 0.005, r * 0.008), dim[3])

    def shade(x, y, r, sq):
        k.put(k.poly([(x - r * 0.12 + r * 0.98 * math.cos(a0 + i * TAU / gores), y + r * (0.95 - 0.1 * sq) + r * sq * 0.8 * math.sin(a0 + i * TAU / gores)) for i in range(gores)]), sh)

    def chair(x, y, s, d):
        F = lambda u, v: (x + d * u * s, y + v * s)
        k.put(k.poly([F(-0.5, 0.42), F(0.55, 0.42), F(0.95, 0.62), F(-0.1, 0.62)]), sh)
        for a, b in ((F(-0.35, -0.6), F(0.42, 0.5)), (F(-0.55, 0.45), F(0.25, -0.05)), (F(0.0, -0.66), F(0.75, 0.42)), (F(-0.2, 0.4), F(0.58, -0.1))):
            k.put(pen(k, [a, b], s * 0.05), dim[3])
        top = [F(-0.36, -0.58), F(-0.02, -0.64), F(0.24, 0.02), F(-0.13, 0.1)]
        seat = [F(-0.13, 0.1), F(0.24, 0.02), F(0.6, 0.06), F(0.24, 0.16)]
        for quad, c, c2 in ((top, dim[0], dim[1]), (seat, lit[0], lit[2])):
            k.put(k.poly(quad), c)
            for q in range(3):
                f, g = (q * 2 + 0.5) / 6, (q * 2 + 1.5) / 6
                e = lambda i, j, t: (quad[i][0] + (quad[j][0] - quad[i][0]) * t, quad[i][1] + (quad[j][1] - quad[i][1]) * t)
                k.put(k.poly([e(0, 1, f), e(0, 1, g), e(3, 2, g), e(3, 2, f)]), c2)

    def towel(x, y, s, d):
        Q = [(x - s * 0.55, y + d * s * 0.16), (x + s * 0.5, y - d * s * 0.16), (x + s * 0.66, y - d * s * 0.16 + s * 0.3), (x - s * 0.39, y + d * s * 0.16 + s * 0.3)]
        k.put(k.poly([(a - s * 0.03, b + s * 0.03) for a, b in Q]), sh)
        k.put(k.poly(Q), lit[1])
        for q in range(4):
            f, g = 0.1 + q * 0.24, 0.18 + q * 0.24
            e = lambda i, j, t: (Q[i][0] + (Q[j][0] - Q[i][0]) * t, Q[i][1] + (Q[j][1] - Q[i][1]) * t)
            k.put(k.poly([e(0, 1, f), e(0, 1, g), e(3, 2, g), e(3, 2, f)]), lit[0])

    def ball(x, y, s):
        k.put(k.ell(x - s * 0.4, y + s * 0.75, s * 1.0, s * 0.4), sh)
        B = k.ell(x, y, s)
        k.put(B, lit[0])
        for q in range(3):
            t = q * TAU / 3 + 0.5
            k.put(_clip(B, k.poly([(x - s * 0.2, y - s * 0.25)] + [(x + 2 * s * math.cos(t + u * 0.1), y + 2 * s * math.sin(t + u * 0.1)) for u in range(11)]), AND), [lit[1], lit[2], dim[0]][q])
        k.put(_clip(B, _clip(B, k.ell(x + s * 0.3, y - s * 0.3, s * 1.05), SUB), AND), mix(dim[0], ink, 0.3))
    # rows from the back to the front, growing as they come nearer
    y, r, rows = -0.06, 0.13 if not tall else 0.12, []
    while y < Y + 0.12:
        rows.append((y, r))
        y += r * (0.62 + 0.9 * min(1, r / 0.42))
        r = min(0.44, r * 1.24)
    items = []
    gap_row = rng.randrange(len(rows) // 2, max(len(rows) // 2 + 1, len(rows) - 1))
    for j, (y, r) in enumerate(rows):
        sq = min(0.92, 0.3 + r * 1.5)
        step = r * 2.12
        n = int(X / step) + 3
        off = (X / 2) % step + (step / 2 if j % 2 else 0)
        row = [off + (i - 2) * step for i in range(n + 2)]
        hole = min(row, key=lambda q: abs(q - X * rng.uniform(0.3, 0.7))) if j == gap_row or (j > gap_row and rng.random() < 0.35) else None
        items.append((y, r, sq, [q for q in row if -r < q < X + r], hole))
    for y, r, sq, row, hole in items:                                         # all shadows lie on the sand
        for x in row:
            if x != hole:
                shade(x, y, r, sq)
    for y, r, sq, row, hole in items:
        for x in row:
            if x != hole:
                parasol(x, y, r, sq)
            else:
                yy = y + r * 0.55
                chair(x - r * 0.42, yy, r * 0.62, 1)
                (towel if rng.random() < 0.6 else chair)(x + r * 0.5, yy + r * 0.08, r * 0.6, -1)
                ball(x + r * rng.uniform(-0.15, 0.25), yy + r * 0.52, r * 0.12)
    seal(doc, W, H)
    title = "Rows Of Striped Beach Umbrellas From Above, Half In Sun And Half In Shade, Deck Chairs On Sand, Bold Flat Summer Poster Illustration"
    return doc, _out("beach_parasols", "Striped Beach Umbrellas", title, ["Striped Beach Umbrellas", "Summer Beach Pattern", "Parasols From Above"], "Parasols with bold rings stand in rows on the sand, split into a sunny and a shaded side.",
                     ["beach", "umbrella", "parasol", "summer", "vacation", "travel poster", "stripes", "sand", "sunshine", "deck chair"], dim + lit[:3], sand)


# ---------------------------------------------------------------- tubes in overlapping rows
TUBE = [("#9BE0F0", "#1E1E6E", "#FF7A5C", "#FFFFFF", "#6A3CE0"), ("#FFC23A", "#3A1470", "#FF6A3C", "#FFF8E6", "#C02A8C"), ("#7FE0C8", "#0E3A5A", "#2FA6B8", "#FFFFFF", "#F0567A"), ("#F6E6D0", "#1A1A1A", "#F0502E", "#FFFFFF", "#F0A01E"), ("#B9A6FF", "#22105E", "#7A4CF0", "#FFFFFF", "#FF5C9E"), ("#FF8A6A", "#4A0E2E", "#E0325E", "#FFF2E4", "#8A1F8A")]
# strokes in a unit cell, x right, y down; neighbours join up or tuck under each other
GLYPH = {"n slope": [[(0.0, 1.0), (0.0, 0.0), (0.9, 0.9)]], "arch": [[(0.0, 1.0), (0.0, 0.35)] + [(0.5 - 0.5 * math.cos(math.pi * i / 14), 0.35 - 0.42 * math.sin(math.pi * i / 14)) for i in range(15)] + [(1.0, 1.0)]], "hook": [[(0.0, 0.05), (0.0, 0.5)] + [(0.45 - 0.45 * math.cos(math.pi * i / 14), 0.5 + 0.42 * math.sin(math.pi * i / 14)) for i in range(15)] + [(0.9, 0.0)]],
         "wave": [[(i / 24, 0.5 - 0.42 * math.sin(TAU * i / 24)) for i in range(25)]], "bolt": [[(0.75, 0.0), (0.1, 0.55), (0.75, 0.5), (0.1, 1.05)]], "seven": [[(0.0, 0.1), (0.85, 0.1), (0.25, 1.0)]], "slash": [[(0.0, 0.95), (0.8, 0.0)], ]}


def tube_glyphs(rng, W, H, pal=None):
    bg, ink, side, face, glow = rng.choice(TUBE)
    doc = Doc(W, H, bg)
    doc.layer("Tubes")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Tubes", ink)
    X, Y = W / m, H / m
    n = rng.choice([5, 6, 7, 8])
    st = 0.86 / n if rng.random() < 0.5 else 1.0 / n
    framed = st * n < 0.99
    nx, ny = (round((X - 0.14) / st), round((Y - 0.14) / st)) if framed else (int(X / st) + 4, int(Y / st) + 4)
    ox, oy = ((X - nx * st) / 2, (Y - ny * st) / 2) if framed else (-2 * st, -2 * st)
    g = GLYPH[rng.choice(list(GLYPH))]
    w = rng.uniform(0.3, 0.4) * st
    lw, dx, dy = st * 0.075, st * rng.choice([0.13, 0.17]), st * 0.13
    how = rng.choice(["diagonal", "diagonal", "ring", "cross", "column"])
    k.frame(0, 0, m, page)
    a, b = rng.randrange(4), rng.choice([1, -1])
    order = [(j, i) for j in range(ny) for i in range(nx)]

    def lit(j, i):
        c, r = i - (nx - 1) / 2, j - (ny - 1) / 2
        if how == "diagonal":
            return (i - b * j - a) % max(6, min(nx, ny)) == 0
        if how == "cross":
            return abs(abs(c) - abs(r)) < 0.6
        if how == "column":
            return i % 4 == a
        return abs(max(abs(c) * ny / nx, abs(r)) - ny * 0.32) < 0.5
    sx, sy = (0.8 if framed else 1.0), (0.85 if framed else 1.0)
    for j, i in order:
        for s in g:
            P = [(ox + (i + 0.12 + x * sx) * st, oy + (j + 0.1 + y * sy) * st) for x, y in s]
            body = pen(k, P, w)
            sweep = _join([r for q in range(7) for r in [[(int(u + dx * m * SC * q / 6), int(v + dy * m * SC * q / 6)) for u, v in z] for z in body]])
            k.put(_off(sweep, lw * m / 2, pc.JT_ROUND), ink)
            k.put(sweep, side)
            k.put(_off(body, lw * m / 2, pc.JT_ROUND), ink)
            k.put(body, face)
            if lit(j, i):
                xs, ys = [p[0] for p in P], [p[1] for p in P]
                inner = _clip(body, page, AND)
                if inner:
                    p, q = ((min(xs) - w / 2) * m, (min(ys) - w / 2) * m), ((max(xs) + w / 2) * m, (max(ys) + w / 2) * m)
                    if b < 0:
                        p, q = (q[0], p[1]), (p[0], q[1])
                    _grad(doc, "Tubes", inner, p, q, _steps([face, mix(face, glow, 0.35), glow, mix(glow, ink, 0.45)], 26))
    title = "Chunky Outlined 3D Tubes Repeating In Rows With One Gradient Line, Retro Two Color Print Look, Playful Geometric Pattern Background"
    return doc, _out("tube_glyphs", "Repeating Tube Shapes", title, ["Repeating 3D Tubes", "Outlined Tube Pattern", "Retro Block Pattern"], "Rounded strokes with thick outlines and a coloured side repeat in rows, some of them lit by a gradient.",
                     ["tubes", "outline", "3d", "repeat", "pattern", "riso print", "retro", "typographic", "rounded"], [ink, side, glow, face], bg)


STYLES = {"ink_grid": "Two-ink grid shapes", "line_cuts": "Bold line color panels", "ribbon_tangle": "Tangled 3D ribbons", "beach_parasols": "Striped beach umbrellas", "tube_glyphs": "Repeating 3D tubes"}
GENERATORS = {k: globals()[k] for k in STYLES}
