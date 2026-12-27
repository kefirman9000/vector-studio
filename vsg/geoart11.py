"""Fifth group of late December references (own designs, general techniques):
  ray_flow      - fans of light, waves, curtains and arches that all meet in one point, each a gradient
  face_duet     - two patterned faces nose to nose, among hands, beads and mosaic tiles
  hidden_grid   - small glowing squares on black in which big shapes appear only by colour
  hue_tiles     - a chart of tiles, every tile a small colour space of its own"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _rect
from .geoart4 import _pick
from .overprint import SC, _union
from .retro3d import seal

UNI = pc.CT_UNION


def _steps(cols, n):
    """n colours running smoothly through the given ones."""
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(cols) - 1)
        k = min(len(cols) - 2, int(t))
        out.append(mix(cols[k], cols[k + 1], t - k))
    return out


# ---------------------------------------------------------------- everything runs out of one point
FLOW = [("#F6F4EE", [["#FFF04A", "#FF9A1E", "#F0442A"], ["#0FA8E0", "#0C8C8A", "#2B2F86"], ["#E8188C", "#8A2A8C", "#2E2F80"], ["#F9EC3A", "#4DB848", "#0C7A6E"], ["#FFD23A", "#F26A2A", "#C2185B"], ["#FFFFFF", "#F2B8D6", "#8A84C8"]]),
        ("#FFF3E2", [["#FFE9A8", "#FF9F68", "#E8505B"], ["#7FE0D0", "#14808A", "#0B2F4E"], ["#FFC2D4", "#D94F8C", "#5B2A86"], ["#FFF6D8", "#FFD166", "#F08A24"], ["#A8E6FF", "#3F8CE8", "#2A2E8C"]]),
        ("#0E1030", [["#FFE45C", "#FF7A3D", "#D8246A"], ["#5CF0E0", "#1E7CF0", "#20208C"], ["#FF8AD8", "#A53DF0", "#2C1470"], ["#E8FF7A", "#2CC88A", "#0A5C7A"], ["#FFFFFF", "#9ADCFF", "#4A5CE0"]]),
        ("#FBF0E6", [["#FBE3B0", "#F0A03C", "#B8431F"], ["#DDE8C0", "#6E9E5C", "#1F5A4A"], ["#FFD8C2", "#EC7A5C", "#8C2F39"], ["#CFE8E8", "#4E9AA8", "#1D3F5E"]])]


def ray_flow(rng, W, H, pal=None):
    paper, sets = rng.choice(FLOW)
    doc = Doc(W, H, paper)
    doc.layer("Flow")
    page = _page(W, H)
    m = min(W, H)
    D = math.hypot(W, H)
    px, py = W * rng.uniform(0.36, 0.64), H * rng.uniform(0.38, 0.62)
    last = [None]

    def ramp(flip=None):
        s = _pick(rng, sets, last[0])
        last[0] = s
        return s if not (rng.random() < 0.5 if flip is None else flip) else s[::-1]

    def fill(P, a, b, cols, n=26):
        _grad(doc, "Flow", P, a, b, _steps(cols, n * 2))

    def at(d, e, a):
        """Distance d out along direction a, e to its side."""
        return px + d * math.cos(a) - e * math.sin(a), py + d * math.sin(a) + e * math.cos(a)
    k = rng.choice([7, 8, 9])
    cuts = []
    a = rng.uniform(0, 6.28)
    share = [rng.uniform(0.8, 1.3) for _ in range(k)]
    for s in share:
        cuts.append(a)
        a += s / sum(share) * 2 * math.pi
    kinds = ["rays", "waves", "curtain", "petals", "arch", "bars", "petals", "waves", "tubes", "rays"]
    head, rest = kinds[:5], kinds[5:]
    rng.shuffle(rest)
    kinds = (head + rest)[:k]
    rng.shuffle(kinds)
    kinds = [q if not (z and kinds[z - 1] == q) else "tubes" for z, q in enumerate(kinds)]
    for z in range(k):
        a0, a1 = cuts[z], cuts[z] + share[z] / sum(share) * 2 * math.pi
        am, half = (a0 + a1) / 2, (a1 - a0) / 2
        w = [(px, py)] + [(px + 2 * D * math.cos(a0 + (a1 - a0) * q / 8), py + 2 * D * math.sin(a0 + (a1 - a0) * q / 8)) for q in range(9)]
        cell = _clip(_polys([w]), page, AND)
        if not cell:
            continue
        reach = max(math.hypot(x / SC - px, y / SC - py) for r in cell for x, y in r)
        kind = kinds[z]
        g = ramp()
        fill(cell, at(0, 0, am), at(reach * 0.9, 0, am), g)
        if kind == "rays":
            n = rng.choice([6, 7, 9])
            c1 = _steps(ramp(), n)
            c2 = [mix(c, sorted(g, key=luminance)[0], 0.5) for c in c1]
            for q in range(n):
                b0, b1 = a0 + (a1 - a0) * q / n, a0 + (a1 - a0) * (q + 1) / n + (0.004 if q < n - 1 else 0)
                R = _clip(_polys([[(px, py), (px + 2 * D * math.cos(b0), py + 2 * D * math.sin(b0)), (px + 2 * D * math.cos(b1), py + 2 * D * math.sin(b1))]]), page, AND)
                fill(R, (px, py), at(reach, 0, am), [mix(c1[q], "#FFFFFF", 0.35 if q % 2 else 0.0), c1[q], c2[q] if q % 2 else c1[q]], 18)
        elif kind == "waves":
            n = rng.choice([6, 7, 8])
            f, amp, ph = rng.uniform(1.5, 2.6) * 2 * math.pi / m, m * rng.uniform(0.035, 0.06), rng.uniform(0, 6)
            side = rng.uniform(-0.5, 0.5)
            cs = [ramp() for _ in range(3)]
            for q in range(n, 0, -1):
                d = reach * (0.22 + 0.78 * q / (n + 0.3))
                edge = [at(d + amp * (1.3 * math.sin(f * e + ph + q * 0.35) + 0.6 * math.sin(f * 0.47 * e + q * 0.2)) + side * e * 0.4, e, am) for e in (-D + 2 * D * i / 160 for i in range(161))]
                B = _clip(_polys([edge + [at(-D, D, am), at(-D, -D, am)]]), cell, AND)
                c = cs[q % 3]
                fill(B, at(d, -reach * half, am), at(d, reach * half, am), c if q % 2 else c[::-1], 22)
        elif kind == "curtain":
            n = rng.choice([5, 6, 7])
            wide = reach * math.tan(min(1.1, half)) * 1.05
            f, amp = rng.uniform(3, 4.4) * 2 * math.pi / m, m * rng.uniform(0.016, 0.028)
            c = ramp()
            for q in range(n):
                e0 = -wide + 2 * wide * q / n
                edge = [at(d, e0 + amp * math.sin(f * d) * (0.4 + d / reach), am) for d in (reach * 1.3 * i / 90 for i in range(91))]
                B = _clip(_polys([edge + [at(reach * 1.3, D, am), at(0, D, am)]]), cell, AND)
                fill(B, at(0, e0, am), at(0, e0 + 2.2 * wide / n, am), c, 22)
        elif kind == "bars":
            t = rng.choice([0, math.pi / 2, am + math.pi / 2])
            st = m * rng.uniform(0.07, 0.1)
            c1 = ramp()
            for ph in (0.0, 0.5):
                fill(_stripes(cell, t, st, 0.27, ph), at(0, 0, am), at(reach, 0, am), c1 if ph else c1[::-1], 22)
        elif kind == "arch":
            d = reach * rng.uniform(0.5, 0.62)
            R = min(d * math.sin(min(1.5, half)) * 1.0, reach * 0.42)
            n = 4
            for q in range(n):
                r = R * (1 - q / n)
                O = _polys([[(at(d, 0, am)[0] + x, at(d, 0, am)[1] + y) for x, y in _rot(_ell(0, 0, r, r, math.pi / 2, 1.5 * math.pi, n=70), am)]])
                O = _clip(O, cell, AND)
                fill(O, at(d - r, 0, am), at(d, 0, am), ramp(), 22)
        elif kind == "petals":                                               # leaves of colour that swing out of the point
            n = rng.choice([4, 5])
            bow = rng.choice([-1, 1])
            c = _steps(ramp(), n + 1)
            for q in range(n):
                far, off = reach * (1.12 - 0.17 * q), half * (0.75 - 1.5 * q / (n - 1)) * bow

                def side(w):
                    return [at(far * t, far * (math.sin(math.pi * t ** 0.85) * w * half * 0.5 + math.sin(off) * t), am) for t in (i / 50 for i in range(51))]
                L = side(0.95) + side(-0.75)[::-1]
                fill(_clip(_polys([L]), cell, AND), at(far * 0.1, 0, am), at(far, 0, am), [c[q], c[q + 1], mix(c[q + 1], "#FFFFFF", 0.3 if q % 2 else 0.0)], 20)
        elif kind == "tubes":                                                # columns standing at the outer side
            n = rng.choice([4, 5])
            t = am
            w0 = reach * math.sin(min(1.5, half)) * 1.5 / n
            c = ramp()
            for q in range(n):
                e0 = -w0 * n / 2 + q * w0
                d = reach * (0.45 + 0.1 * ((q * 2) % 3))
                T = _polys([[at(reach * 1.4, e0, t), at(d, e0, t)] + [at(d - w0 / 2 * math.sin(math.pi * i / 24), e0 + w0 / 2 - w0 / 2 * math.cos(math.pi * i / 24), t) for i in range(25)] + [at(d, e0 + w0, t), at(reach * 1.4, e0 + w0, t)]])
                fill(_clip(T, cell, AND), at(0, e0, t), at(0, e0 + w0, t), c if q % 2 else c[::-1], 20)
    seal(doc, W, H)
    title = "Rays, Waves And Arches Flowing From One Point In Bright Gradients, Colorful Abstract Landscape, Modern Psychedelic Mural Style Background"
    return doc, _out("ray_flow", "Colorful Rays And Waves", title, ["Gradient Rays And Waves", "Flowing Color Mural", "Abstract Burst Of Shapes"],
                     "Fans of light, wavy bands, curtains and arches that all meet in one point, every piece shaded from one colour to the next.",
                     ["rays", "waves", "gradient", "colorful", "flow", "psychedelic", "mural", "dynamic", "curves", "burst"], sorted({c for s in sets for c in s})[:10], paper)


# ---------------------------------------------------------------- squares on black
CHIP = [("#0C0A08", ["#6CC26A", "#7DC242"], ["#F04A24", "#FF7A14"]), ("#080A1C", ["#2A6CFF", "#1E8CF0"], ["#FF8A1E", "#FFB03A"]), ("#0C0614", ["#B03CF0", "#8A4CFF"], ["#FFD21E", "#E8E03A"]), ("#04100E", ["#12C8B0", "#2AE0C8"], ["#FF3C78", "#FF5C5C"]),
        ("#F6F1E6", ["#2A8C74", "#3FA58A"], ["#F0563C", "#F47A4A"]), ("#0A0A0E", ["#38C8FF", "#5AA0FF"], ["#FF4FB4", "#FF7AC8"])]


def hidden_grid(rng, W, H, pal=None):
    bg, A, B = rng.choice(CHIP)
    doc = Doc(W, H, bg)
    doc.layer("Squares")
    m = min(W, H)
    st = m / rng.choice([26, 32, 38])
    nx, ny = int(W / st), int(H / st)
    ox, oy = (W - nx * st) / 2, (H - ny * st) / 2
    how = rng.choice(["rings", "disc", "diamond", "waves", "checks", "cross"])
    s = m * rng.uniform(0.26, 0.32)
    k = max(1, round(max(W, H) / m))
    ctr = [(W * (i + 0.5) / k, H / 2) if W >= H else (W / 2, H * (i + 0.5) / k) for i in range(k)]
    big = rng.uniform(0.2, 0.3) * m
    fz = rng.uniform(0, 6)

    def inside(x, y):
        cx, cy = min(ctr, key=lambda q: math.hypot(q[0] - x, q[1] - y))
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy)
        v = 0
        if how == "rings":
            v = int(r / (s * 0.36)) % 2
        elif how == "disc":
            v = (r < s * 1.25) ^ (math.hypot(dx - s * 0.6, dy + s * 0.6) < s * 0.7) ^ (abs(dx) < s * 0.28 and dy > 0)
        elif how == "diamond":
            v = int((abs(dx) + abs(dy)) / (s * 0.5)) % 2
        elif how == "waves":
            v = int((y + m * 0.07 * math.sin(x / m * 7 + fz)) / (m * 0.13)) % 2
        elif how == "checks":
            v = (int(x // big) + int(y // big)) % 2 ^ (math.hypot((x % big) - big / 2, (y % big) - big / 2) < big * 0.32)
        else:
            v = (abs(dx) < s * 0.36 or abs(dy) < s * 0.36) ^ (r < s * 0.95) ^ (max(abs(dx), abs(dy)) > s * 1.32)
        return bool(v)
    noise = rng.choice([0, 0, 0.015])
    hold = {}
    for j in range(ny):
        for i in range(nx):
            x, y = ox + (i + 0.5) * st, oy + (j + 0.5) * st
            v = inside(x, y) ^ (rng.random() < noise)
            c = (B if v else A)[1 if rng.random() < 0.22 else 0]
            if rng.random() < 0.10:
                c = mix(c, "#FFFFFF", 0.35)
            h = st * (0.42 if v else 0.33)
            hold.setdefault(c, []).append(_rect(x - h, y - h, x + h, y + h))
    for c, R in hold.items():
        _put(doc, "Squares", _polys(R), c)
    names = {"rings": "Rings", "disc": "Circles", "diamond": "Diamonds", "waves": "Waves", "checks": "Checks And Circles", "cross": "Cross And Circle"}
    title = f"{names[how]} Hidden In A Grid Of Small Glowing Squares, Two Color Optical Art Mosaic, Vibrating Retro Pixel Background"
    return doc, _out("hidden_grid", "Hidden Shapes In A Square Grid", title, [f"{names[how]} In A Square Grid", "Two Color Square Mosaic", "Vibrating Pixel Grid"],
                     "An even grid of small squares in two opposing colours; big shapes appear only where the colour changes.",
                     ["squares", "grid", "op art", "mosaic", "pixels", "two color", "retro", "vibrating", "optical", "tiles", how], A + B, bg)


# ---------------------------------------------------------------- a chart of colour spaces
HUE4 = [(["#0B0A1E", "#FF3D2E", "#2CE86A", "#FFF04A"], ["#1E2BFF", "#FF4FF0", "#3CF0FF", "#FFFFFF"]), (["#2A0A3C", "#FF5C8A", "#FF9F1C", "#FFF3C4"], ["#0A2A5C", "#7A4CFF", "#1EC8C8", "#E8FFF4"]),
        (["#12324A", "#F2784B", "#7FB069", "#FFE8B8"], ["#3A1C4A", "#D94F70", "#5BA8A0", "#FBD9D0"]), (["#001A4A", "#0066FF", "#00D0B0", "#E0FFF0"], ["#4A0048", "#FF2E8A", "#FFA01E", "#FFF6A0"])]


def hue_tiles(rng, W, H, pal=None):
    doc = Doc(W, H, "#000000")
    doc.layer("Tiles")
    m = min(W, H)
    n = rng.choice([4, 5, 6, 8])
    nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
    w, h = W / nx, H / ny
    pure = rng.random() < 0.4
    A, B = rng.choice(HUE4)
    ch = [0, 1, 2]
    rng.shuffle(ch)
    turn = rng.choice(["same", "mirror", "spin", "same"])
    form = rng.choice(["square", "square", "disc", "diamond"])
    diag = rng.random() < 0.5
    q = max(20 if n < 6 else 14, min(40, int((42000 / (nx * ny * (1 if form == "square" else 1.6))) ** 0.5)))

    def col(u, v, p):
        if pure:
            t = [0, 0, 0]
            t[ch[0]], t[ch[1]], t[ch[2]] = u, v, p
            return "#%02X%02X%02X" % tuple(int(255 * max(0, min(1, x)) ** 0.85) for x in t)
        c = [mix(a, b, p) for a, b in zip(A, B)]
        return mix(mix(c[0], c[1], u), mix(c[2], c[3], u), v)
    for j in range(ny):
        for i in range(nx):
            p = (i / max(1, nx - 1) + j / max(1, ny - 1)) / 2 if diag else j / max(1, ny - 1)
            s = (i + j) % 2 if turn == "mirror" else (i % 2 + 2 * (j % 2)) if turn == "spin" else 0
            x0, y0 = i * w, j * h

            def uv(a, b):
                if turn == "mirror":
                    return (1 - a, 1 - b) if s else (a, b)
                if turn == "spin":
                    return (1 - a if s & 1 else a, 1 - b if s & 2 else b)
                return a, b
            for b in range(q):
                for a in range(q):
                    _put(doc, "Tiles", _polys([_rect(x0 + w * a / q, y0 + h * b / q, x0 + w * (a + 1.4) / q, y0 + h * (b + 1.4) / q)]), col(*uv(a / (q - 1), b / (q - 1)), p))
            if form != "square":                                              # a shape in the middle that shows the same colours turned round
                O = _polys([_ell(x0 + w / 2, y0 + h / 2, min(w, h) * 0.34, min(w, h) * 0.34, n=60)] if form == "disc" else [[(x0 + w / 2, y0 + h * 0.12), (x0 + w * 0.88, y0 + h / 2), (x0 + w / 2, y0 + h * 0.88), (x0 + w * 0.12, y0 + h / 2)]])
                for b in range(q):
                    for a in range(q):
                        u, v = uv(a / (q - 1), b / (q - 1))
                        _put(doc, "Tiles", _clip(O, _polys([_rect(x0 + w * a / q, y0 + h * b / q, x0 + w * (a + 1.4) / q, y0 + h * (b + 1.4) / q)]), AND), col(1 - u, 1 - v, p))
    title = "Grid Of Color Space Tiles With Smooth Gradients From Corner To Corner, Bright Rainbow Color Chart, Modern Digital Art Background"
    return doc, _out("hue_tiles", "Color Space Tiles", title, ["Gradient Color Chart", "Rainbow Gradient Tiles", "Color Space Grid"],
                     "A grid of tiles, each mixing four corner colours, while the whole chart drifts from one palette to another.",
                     ["gradient", "tiles", "color chart", "rainbow", "grid", "squares", "digital", "spectrum", "rgb", "color theory"], A + B, "#000000")


# ---------------------------------------------------------------- two faces
DUO = [("#EDE7F2", "#141018", ["#FF2E8A", "#7A1EC8", "#FF9A8A", "#1E9CFF", "#C864FF", "#8A0A4A", "#FFB43A"]), ("#FFF3E0", "#17122B", ["#FF5A3C", "#0E8C8C", "#FFB8A0", "#2A4CC8", "#FFC23A", "#7A1E3C", "#6AC8B0"]), ("#F2F6F4", "#0E1A20", ["#F2B51E", "#E0405E", "#F6C4A8", "#127A6A", "#4AB8E8", "#3C2A7A", "#F08A3C"]), ("#1C1436", "#0A0618", ["#FF5CA8", "#5C4CFF", "#FFC2A8", "#14C8C0", "#FFD84A", "#A81E8C", "#FF7A3C"])]


def _pattern(kind, P, s, m):
    """Line patterns cut to an area: what to draw over its base colour."""
    xs, ys = [x / SC for r in P for x, _ in r], [y / SC for r in P for _, y in r]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lw = s * 0.09
    out = []
    if kind == "scales":
        j, y = 0, y0 - s
        while y < y1 + s:
            x = x0 - s + (s / 2 if j % 2 else 0)
            while x < x1 + s:
                out.append(_ell(x, y, s * 0.5, s * 0.5, 0, math.pi, n=20) + _ell(x, y, s * 0.5 - lw, s * 0.5 - lw, 0, math.pi, n=20)[::-1])
                x += s
            y += s * 0.5
            j += 1
    elif kind == "zig":
        y = y0 - s
        while y < y1 + s:
            up = [(x0 - s + s * 0.5 * i, y + (s * 0.25 if i % 2 else 0)) for i in range(int((x1 - x0 + 2 * s) / (s * 0.5)) + 2)]
            out.append(up + [(a, b + lw * 1.3) for a, b in up[::-1]])
            y += s * 0.5
    elif kind == "dots":
        j, y = 0, y0
        while y < y1 + s:
            x = x0 + (s * 0.35 if j % 2 else 0)
            while x < x1 + s:
                out.append(_ell(x, y, s * 0.16, s * 0.16, n=18))
                x += s * 0.7
            y += s * 0.6
            j += 1
    elif kind == "loops":
        x, i = x0 - s, 0
        while x < x1 + s:
            y = y0 - s + (s * 0.9 if i % 2 else 0)
            while y < y1 + s:
                r = s * 0.2
                o = _ell(x, y, r, r, math.pi, 2 * math.pi, n=12) + _ell(x, y + s, r, r, 0, math.pi, n=12)
                q = r - lw
                out.append(o)
                out.append((_ell(x, y, q, q, math.pi, 2 * math.pi, n=12) + _ell(x, y + s, q, q, 0, math.pi, n=12))[::-1])
                y += s * 1.8
            x += s * 0.5
            i += 1
    else:
        return _stripes(P, 0.9 if kind == "lines" else 0.0, s * 0.42, 0.24 if kind == "lines" else 0.5)
    c = pc.Pyclipper()
    c.AddPaths(_polys(out), pc.PT_SUBJECT, True)
    c.AddPaths(P, pc.PT_CLIP, True)
    return c.Execute(AND, pc.PFT_NONZERO if kind != "loops" else pc.PFT_EVENODD, pc.PFT_NONZERO)


def face_duet(rng, W, H, pal=None):
    bg, ink, cols = rng.choice(DUO)
    pale = "#FFFFFF"
    skin = cols[2]
    doc = Doc(W, H, bg)
    doc.layer("Faces")
    page = _page(W, H)
    m = min(W, H)
    pats = ["scales", "zig", "dots", "loops", "lines", "bars"]
    solid = [c for c in cols if c != skin]

    def put(P, c, pat=None, pc_=None, s=0.05):
        P = _clip(P, page, AND)
        if not P:
            return
        if isinstance(c, (list, tuple)):
            ys, xs = [y / SC for r in P for _, y in r], [x / SC for r in P for x, _ in r]
            _grad(doc, "Faces", P, (min(xs), min(ys)), (min(xs), max(ys)), _steps(list(c), 22))
            c = c[0]
        else:
            _put(doc, "Faces", P, c)
        if pat:
            _put(doc, "Faces", _pattern(pat, P, m * s, m), pc_ or mix(c, "#FFFFFF" if luminance(c) < 0.4 else ink, 0.35))

    def disc(x, y, r):
        return _polys([_ell(x, y, r, r)])

    def pill(x0, y0, x1, y1, r=None):
        w, h = x1 - x0, y1 - y0
        r = min(w, h) / 2 if r is None else r
        return _polys([_ell(x1 - r, y0 + r, r, r, -math.pi / 2, 0, 24) + _ell(x1 - r, y1 - r, r, r, 0, math.pi / 2, 24) + _ell(x0 + r, y1 - r, r, r, math.pi / 2, math.pi, 24) + _ell(x0 + r, y0 + r, r, r, math.pi, 1.5 * math.pi, 24)])

    def tile(x, y, w, h):
        kind = rng.choice(["target", "pyramid", "stripes", "leaf", "drop", "quarter", "scales", "eye"])
        a, b, c = rng.sample(solid, 3)
        put(_polys([_rect(x, y, x + w, y + h)]), a)
        cx, cy, r = x + w / 2, y + h / 2, min(w, h) / 2
        if kind == "target":
            for f, cc in ((0.84, ink), (0.62, b), (0.3, pale), (0.14, ink)):
                put(disc(cx, cy, r * f), cc)
            put(_polys([[(cx + r * f * math.cos(t + d), cy + r * f * math.sin(t + d)) for f, d in ((0.68, -0.03), (0.78, -0.03), (0.78, 0.03), (0.68, 0.03))] for t in (q / 16 * 2 * math.pi for q in range(16))]), pale)
        elif kind == "pyramid":
            C = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
            for q, cc in enumerate((mix(b, pale, 0.35), b, mix(b, ink, 0.6), mix(b, ink, 0.3))):
                put(_polys([[C[q], C[(q + 1) % 4], (cx, cy)]]), cc)
        elif kind == "stripes":
            put(_polys([_rect(x, y, x + w, y + h)]), pale)
            put(_stripes(_polys([_rect(x, y, x + w, y + h)]), rng.choice([0.785, -0.785]), r * 0.42, 0.5), ink)
        elif kind == "leaf":
            for s, cc in ((0, b), (1, c)):
                put(_clip(disc(cx + (-r if s else r), y + h * 0.1, 2 * r), _clip(disc(cx, cy + r * 1.1, r * 1.9), _polys([_rect(cx if s else x, y, x + w if s else cx, y + h)]), AND), AND), cc, "lines", s=0.035)
        elif kind == "drop":
            put(_union([p if pc.Orientation(p) else p[::-1] for p in _polys([_ell(cx, cy - r * 0.15, r * 0.7, r * 0.7), [(cx - r * 0.62, cy + r * 0.17), (cx + r * 0.62, cy + r * 0.17), (cx, cy + r * 0.92)]])]), b)
            put(disc(cx, cy - r * 0.15, r * 0.48), ink)
            put(disc(cx, cy - r * 0.15, r * 0.24), c)
        elif kind == "quarter":
            for f, cc in ((2, b), (1.45, pale), (0.95, c), (0.45, ink)):
                put(_clip(disc(x, y + h, r * f), _polys([_rect(x, y, x + w, y + h)]), AND), cc)
        elif kind == "scales":
            put(_polys([_rect(x, y, x + w, y + h)]), b, rng.choice(["scales", "loops", "zig"]))
        else:
            put(_clip(disc(cx, cy + r * 0.62, r * 1.1), disc(cx, cy - r * 0.62, r * 1.1), AND), pale)
            for f, cc in ((0.44, c), (0.22, ink)):
                put(disc(cx, cy, r * f), cc)
    # the patchwork round the pair
    U = min(H, W / 1.02) if W >= H else W / 1.02
    cw = U * 1.02
    X0, Y0 = (W - cw) / 2, (H - U) / 2
    for lo, hi, cross, flat in ((0, X0, H, False), (W - X0, W, H, False), (0, Y0, W, True), (H - Y0, H, W, True)):
        if hi - lo < 1:
            continue
        k = max(1, round((hi - lo) / (m * 0.27)))
        q = max(1, round(cross / ((hi - lo) / k)))
        for i in range(k):
            for j in range(q):
                a, b, c, d = lo + (hi - lo) * i / k, cross * j / q, (hi - lo) / k, cross / q
                tile(*((b, a, d, c) if flat else (a, b, c, d)))
    # the pair itself, on a field of its own
    cx, cy = W / 2, H / 2
    put(_polys([_rect(X0, Y0, X0 + cw, Y0 + U)]), [mix(bg, solid[1], 0.12), mix(bg, solid[4], 0.45)])
    pick = solid[:]
    rng.shuffle(pick)
    two = [skin, rng.choice([mix(skin, "#6A2A1A", 0.45), mix(pick[1], pale, 0.7), pale])]
    if rng.random() < 0.5:
        two.reverse()
    pp = rng.sample(pats, 4)
    hands = rng.choice([(1, 1), (1, 0), (0, 1), (0, 0)])
    dos = rng.sample(["tall", "bob", "long", "bun", "curls", "hat"], 2)
    mid = rng.choice(["flower", "heart", "bird", "flower"])
    for side in (-1, 1):
        z = 0 if side < 0 else 1
        hair, body, lid, ring = (pick[(q + 3 * z) % len(pick)] for q in range(4))
        face = two[z]
        P = lambda x, y: (cx + side * x * U, cy + y * U)

        def box(x0, y0, x1, y1, r=None):
            a, b = sorted((P(x0, 0)[0], P(x1, 0)[0]))
            return pill(a, P(0, y0)[1], b, P(0, y1)[1], None if r is None else r * U)
        # shoulders: a big round-bottomed body
        put(_clip(box(0.015, -0.06, 0.495, 0.485, 0.235), _polys([_rect(X0, Y0, X0 + cw, Y0 + U)]), AND), [body, mix(body, pale if luminance(body) < 0.25 else ink, 0.35)], pp[z], s=0.062)
        # hair: a tall rounded mass behind the face
        do = dos[z]
        hs = {"tall": lambda: box(0.085, -0.485, 0.495, 0.02, 0.17),
              "bob": lambda: _clip(box(0.07, -0.47, 0.48, 0.3, 0.19), box(0.07, -0.47, 0.48, 0.13, 0.04), AND),
              "long": lambda: box(0.1, -0.46, 0.46, 0.42, 0.17),
              "bun": lambda: _clip(box(0.07, -0.43, 0.42, 0.02, 0.17), disc(*P(0.4, -0.375), U * 0.095), UNI),
              "curls": lambda: _union([q if pc.Orientation(q) else q[::-1] for t in range(11) for q in disc(*P(0.27 + 0.155 * math.cos(-2.9 + 0.4 * t), -0.25 + 0.165 * math.sin(-2.9 + 0.4 * t)), U * 0.068)] + box(0.12, -0.42, 0.42, -0.02, 0.1)),
              "hat": lambda: box(0.12, -0.36, 0.44, 0.02, 0.12)}[do]()
        put(hs, hair, pp[2 + z], s=0.055)
        # neck, then the face with its nose reaching to the middle
        put(box(0.13, -0.05, 0.29, 0.3), mix(face, ink, 0.16))
        fc = _clip(box(0.045, -0.41, 0.315, 0.115, 0.12), _polys([[P(0.012, -0.075), P(0.09, -0.27), P(0.09, -0.045)]]), UNI)
        put(fc, face)
        # a fringe, two bands across the forehead
        put(_clip(_polys([_ell(*P(0.23, -0.44), 0.2 * U, 0.17 * U)]), box(0.045, -0.41, 0.315, 0.115, 0.12), AND), mix(hair, ink, 0.25))
        if do == "hat":
            brim = ring if ring != hair else body
            put(_clip(_polys([_ell(*P(0.24, -0.33), 0.17 * U, 0.155 * U)]), _polys([_rect(X0, Y0, X0 + cw, P(0, -0.33)[1])]), AND), brim, "bars" if rng.random() < 0.5 else "dots", s=0.05)
            put(box(0.0, -0.35, 0.47, -0.31), mix(brim, ink, 0.4))
        # the eye
        ex, ey = P(0.165, -0.2)
        put(_polys([[(ex + side * U * (q * 0.03 - 0.075), ey - U * 0.05), (ex + side * U * (q * 0.03 - 0.045), ey - U * 0.05), (ex + side * U * (q * 0.03 - 0.06), ey - U * 0.095)] for q in range(5)]), ring)
        look = rng.choice(["ring", "lid", "almond"])
        if look == "almond":
            put(_clip(_polys([_ell(ex, ey + U * 0.045, U * 0.09, U * 0.09)]), _polys([_ell(ex, ey - U * 0.045, U * 0.09, U * 0.09)]), AND), pale)
        else:
            put(disc(ex, ey, U * 0.062), pale)
        put(disc(ex - side * U * 0.008, ey, U * 0.04), ring)
        put(disc(ex - side * U * 0.008, ey, U * 0.023), ink)
        put(disc(ex - side * U * 0.018, ey - U * 0.01, U * 0.008), pale)
        if look == "lid":
            put(_clip(disc(ex, ey, U * 0.066), _polys([_rect(ex - U, ey - U, ex + U, ey - U * 0.008)]), AND), lid)
        # cheek and lips
        put(disc(*P(0.225, -0.05), U * 0.042), mix(cols[0], face, 0.35))
        lips = _polys([_rot(_ell(*P(0.058, -0.004), U * 0.034, U * 0.017), -side * 0.32, *P(0.058, -0.004)), _rot(_ell(*P(0.06, 0.026), U * 0.031, U * 0.018), side * 0.2, *P(0.06, 0.026))])
        put(_union([p if pc.Orientation(p) else p[::-1] for p in lips]), cols[0] if face != cols[0] else cols[5])
        # ear with an ear-ring
        put(disc(*P(0.315, -0.15), U * 0.045), face)
        put(disc(*P(0.315, -0.15), U * 0.022), mix(face, ink, 0.3))
        gx, gy = P(0.33, -0.02)
        for f, cc in ((0.062, ink), (0.046, ring), (0.024, pale), (0.011, ink)):
            put(disc(gx, gy, U * f), cc)
        # beads round the neck
        for q in range(7):
            t = math.pi * (0.06 + 0.88 * q / 6)
            put(disc(*P(0.21 + 0.125 * math.cos(t), 0.2 + 0.1 * math.sin(t)), U * (0.014 + 0.012 * math.sin(t))), pale if q % 2 else ring)
        # a raised hand
        if hands[z]:
            hx, hy = 0.4, 0.17
            put(box(hx - 0.045, hy, hx + 0.045, 0.5, 0.0), mix(face, ink, 0.08))
            put(box(hx - 0.07, hy - 0.05, hx + 0.07, hy + 0.09, 0.055), face)
            for q in range(4):
                x = hx - 0.07 + 0.0355 * q
                top = hy - 0.15 - (0.0, 0.025, 0.03, 0.01)[q]
                put(box(x, top, x + 0.0315, hy + 0.02), face)
                put(box(x + 0.007, top + 0.006, x + 0.0245, top + 0.032), cols[0])
            put(box(hx - 0.105, hy - 0.04, hx - 0.072, hy + 0.05), face)
            put(box(hx - 0.055, hy + 0.12, hx + 0.055, hy + 0.15, 0.015), ring)
    # between them: a flower on a stem and a sun
    a, b = pick[4], pick[5]
    if mid == "heart":
        hr = U * 0.07
        hh = [p if pc.Orientation(p) else p[::-1] for p in _polys([_ell(cx - hr * 0.68, cy + U * 0.3, hr * 0.8, hr * 0.8), _ell(cx + hr * 0.68, cy + U * 0.3, hr * 0.8, hr * 0.8), [(cx - hr * 1.3, cy + U * 0.3 + hr * 0.5), (cx, cy + U * 0.3 - hr * 0.42), (cx + hr * 1.3, cy + U * 0.3 + hr * 0.5), (cx, cy + U * 0.3 + hr * 1.75)]])]
        put(_union(hh), cols[0])
        put(_clip(_union(hh), _polys([_rect(cx, cy, cx + U, cy + U)]), AND), mix(cols[0], ink, 0.35), "bars", s=0.04)
    elif mid == "bird":
        by = cy + U * 0.32
        put(_polys([_ell(cx, by, U * 0.1, U * 0.1, 0, math.pi)]), a, "scales", s=0.045)
        put(_polys([_ell(cx + U * 0.075, by - U * 0.01, U * 0.036, U * 0.036)]), a)
        put(_polys([[(cx + U * 0.1, by - U * 0.03), (cx + U * 0.15, by - U * 0.01), (cx + U * 0.1, by + U * 0.012)]]), b)
        put(disc(cx + U * 0.082, by - U * 0.015, U * 0.011), pale)
        put(_polys([_ell(cx - U * 0.03, by, U * 0.055, U * 0.055, 0, math.pi)]), b, "bars", s=0.035)
    for _ in range(mid == "flower"):
        put(pill(cx - U * 0.008, cy + U * 0.23, cx + U * 0.008, cy + U * 0.5), ink)
        for s, cc in ((-1, a), (1, b)):
            put(_clip(_polys([_ell(cx, cy + U * 0.2, U * 0.09, U * 0.09, 0, math.pi)]), _polys([_rect(min(cx, cx + s * U), cy, max(cx, cx + s * U), cy + U)]), AND), cc)
            put(_polys([[(cx + s * x * U, cy + y * U) for x, y in ((0, 0.42), (0.03, 0.36), (0.09, 0.34), (0.075, 0.395), (0.03, 0.43))]]), mix(b, ink, 0.25))
    for f, cc in ((0.055, cols[6]), (0.034, pale), (0.016, ink)):
        put(disc(cx, cy - U * 0.4, U * f), cc)
    seal(doc, W, H)
    title = f"Two Abstract Faces In Profile With Patterned Hair{', Raised Hands' if any(hands) else ''} And Beads, Colorful Modern Cubist Couple, Geometric Mosaic Art Background"
    return doc, _out("face_duet", "Two Patterned Faces", title, ["Cubist Couple Portrait", "Two Faces Mosaic", "Patterned Face Collage"],
                     "Two flat faces meet in the middle, built from round forms filled with scales, loops and stripes.",
                     ["faces", "couple", "portrait", "cubist", "pattern", "mosaic", "love", "hands", "colorful", "eyes", "collage"], cols, bg)


STYLES = {"ray_flow": "Gradient rays and waves", "face_duet": "Two patterned faces", "hidden_grid": "Shapes hidden in squares", "hue_tiles": "Color space tiles"}
GENERATORS = {k: globals()[k] for k in STYLES}
