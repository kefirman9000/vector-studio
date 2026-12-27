"""Abstract hearts: op-art checker tunnels, lines that swell into a heart, isometric striped heart blocks, halftone hearts, a soft
tube that draws a heart, pixel hearts and hearts filled with the app's abstract art. All coloured from the Valentine palettes."""
import math

import pyclipper as pc

from .core import Doc, Path, Shape, circle, luminance, mix, rect
from .geoart import AND, SUB, _clip, _page, _polys, _put
from .geoart11 import _steps
from .overprint import SC

TAU = 2 * math.pi


def _pal(rng, pal):
    from . import palettes, params
    import random
    if getattr(pal, "mood", "") == "valentine":
        p = pal
    else:
        cs = params.get().color_seed
        p = palettes.choose(random.Random(cs) if cs else rng, "valentine")
    cols = list(dict.fromkeys([p.bg] + list(p.colors)))
    cols.sort(key=luminance)
    return cols                                                               # dark to light


def _pt(t, s, cx=0.0, cy=0.0):
    """A point of a heart outline; t runs 0..1 from the notch round to the right; s is its width."""
    a = TAU * t
    k = s / 32
    return cx + 16 * k * math.sin(a) ** 3, cy - k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - 2.4 * k


def _even(n):
    """n values of t that lie an equal way apart along the outline."""
    N = 1440
    P = [_pt(i / N, 1.0) for i in range(N + 1)]
    d = [0.0]
    for a, b in zip(P, P[1:]):
        d.append(d[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n):
        goal = d[-1] * i / n
        while d[j + 1] < goal:
            j += 1
        out.append((j + (goal - d[j]) / max(1e-9, d[j + 1] - d[j])) / N)
    return out


EVEN = {}


def _heart(s, cx, cy, n=180, rot=0.0):
    if n not in EVEN:
        EVEN[n] = _even(n)
    P = [_pt(t, s) for t in EVEN[n]]
    c, q = math.cos(rot), math.sin(rot)
    return [(cx + x * c - y * q, cy + x * q + y * c) for x, y in P]


def _field(x, y, s):
    """About 1 in the middle of a heart of width s round 0, 0; 0 on its edge; below 0 outside."""
    r = math.hypot(x, y * 1.02) or 1e-9
    a = math.atan2(x, -y)                                                     # 0 is straight up
    n = 720
    if s not in _field.memo:
        tab = [0.0] * (n + 1)
        P = [_pt(i / 4000, 1.0) for i in range(4001)]
        for px, py in P:
            k = int(round((math.atan2(px, -(py)) % TAU) / TAU * n))
            tab[k] = max(tab[k], math.hypot(px, py))
        tab[0] = tab[n] = min(q for q in (tab[2], tab[n - 2]) if q) * 0.985
        last = tab[0]
        for i in range(n + 1):
            last = tab[i] = tab[i] or last
        _field.memo[s] = tab
    tab = _field.memo[s]
    v = (a % TAU) / TAU * n
    i = int(v) % n
    e = (tab[i] + (tab[i + 1] - tab[i]) * (v - int(v))) * s
    return 1 - r / e


_field.memo = {}


def _out(style, name, title, shorts, desc, tags, cols, bg):
    from .valentines import _info
    return _info(style, name, ["heart", "hearts"], ["abstract", "geometric", "modern art", "background"] + tags, title, shorts, desc, cols, bg)


# ---------------------------------------------------------------- op art
def heart_tunnel(rng, W, H, pal=None):
    """Rings of a heart that run away into the distance, cut into a checkerboard or stripes."""
    cols = _pal(rng, pal)
    dark, light = cols[0], cols[-1]
    m = min(W, H)
    doc = Doc(W, H, dark)
    doc.layer("Tunnel")
    page = _page(W, H)
    kind = rng.choice(["checker", "checker", "rings", "twist"])
    cx, cy = W / 2 + rng.uniform(-0.06, 0.06) * m, H / 2 + rng.uniform(-0.03, 0.05) * m
    far = math.hypot(W, H) * 2.1
    q = rng.choice([0.72, 0.76, 0.8])
    n = int(math.log(0.035 * m / far) / math.log(q))
    vivid = sorted(cols[1:-1], key=lambda c: abs(luminance(c) - 0.25))
    pairs = [(light, cols[1]), (cols[-2], cols[0])] if rng.random() < 0.6 else [(light, vivid[0]), (vivid[1], cols[0])]
    cyc = rng.choice([[light, cols[1], cols[-2], cols[2]], [cols[1], light, cols[2], cols[-2], cols[0], cols[-3]], [light, vivid[0]], [cols[0], cols[-2], cols[1], light]])
    seg = rng.choice([16, 20, 28])
    drift = rng.uniform(-0.05, 0.05) * m
    for k in range(n):
        f = q ** k
        s = far * f
        x, y = cx + drift * (1 - f), cy
        rot = 0.035 * k if kind == "twist" else 0.0
        if kind == "rings":
            _put(doc, "Tunnel", _clip(_polys([_heart(s, x, y)]), page, AND), mix(cyc[k % len(cyc)], dark, 0.45 * (k / n) ** 1.6))
            continue
        two = pairs[k % 2]
        deep = 0.42 * (k / n) ** 1.6
        _put(doc, "Tunnel", _clip(_polys([_heart(s, x, y, 240, rot)]), page, AND), mix(two[0], dark, deep))
        A = _heart(s, x, y, seg * 6, rot)
        f1 = q ** (k + 1)
        B = _heart(far * f1 * 0.99, cx + drift * (1 - f1), cy, seg * 6, 0.035 * (k + 1) if kind == "twist" else 0.0)
        cells = []
        for i in range(k % 2, seg, 2):
            u = [(i * 6 + z) % (seg * 6) for z in range(7)]
            cells.append([A[z] for z in u] + [B[z] for z in u[::-1]])
        _put(doc, "Tunnel", _clip(_polys(cells), page, AND), mix(two[1], dark, deep))
    _put(doc, "Tunnel", _clip(_polys([_heart(far * q ** n, cx + drift, cy)]), page, AND), light)
    title = f"Heart Tunnel Op Art, {'Checkerboard' if 'r' in kind and kind != 'rings' else 'Striped'} Hearts Shrinking Into The Distance, Hypnotic Retro Valentine Background In Romantic Colors"
    if kind == "twist":
        title = "Twisting Heart Tunnel Op Art, Checkered Hearts Turning Into The Distance, Hypnotic Retro Valentine Background In Romantic Colors"
    return doc, _out("heart_tunnel", "Heart Tunnel", title, ["Hypnotic Heart Tunnel", "Op Art Hearts", "Checkered Heart Tunnel"], "Nested hearts cut into a checkerboard that seem to run into the distance.", ["op art", "tunnel", "optical illusion", "hypnotic", "checkerboard", "retro", "psychedelic"], cols, dark)


def heart_lines(rng, W, H, pal=None):
    """Straight stripes over the whole page that bulge out where a big heart lies under them."""
    cols = _pal(rng, pal)
    m = min(W, H)
    dark, light = cols[0], cols[-1]
    flip = rng.random() < 0.5
    bg, ink = (light, cols[1]) if not flip else (dark, cols[-2])
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    page = _page(W, H)
    S = m * rng.uniform(0.84, 0.94)
    cx, cy = W / 2, H / 2 - m * 0.015
    n = rng.choice([26, 32, 40])
    st = H / n
    amp = rng.choice([-1, 1]) * H * rng.uniform(0.075, 0.105)
    wob = rng.uniform(0, 6)
    diag = rng.choice([0.0, 0.0, 0.35, -0.35])
    share = 0.5
    N = 260
    heart = _polys([_heart(S, cx, cy, 240)])
    hot = _steps([cols[-2], cols[len(cols) // 2], cols[1]] if flip else [cols[-3], cols[2], cols[1], cols[2]], n + 24)
    X0, X1 = -0.05 * W, 1.05 * W

    def line(k, side):
        y0 = (k + side) * st
        P = []
        for i in range(N + 1):
            x = X0 + (X1 - X0) * i / N
            y = y0 + diag * (x - W / 2)
            v = _field((x - cx), (y - cy), S)
            b = max(0.0, min(1.0, v * 1.9))
            b = b * b * (3 - 2 * b)
            swell = (0.17 if side else -0.17) * st * b * math.sin(wob + v * 7)    # the stripes also grow thicker and thinner inside
            P.append((x, y - amp * b + swell))
        return P
    ks = range(-16 if diag else -4, n + (17 if diag else 5))
    all_ = [(k, _clip(_polys([line(k, 0) + line(k, share)[::-1]]), page, AND)) for k in ks]
    inside = mix(cols[1], dark, 0.25) if not flip else mix(dark, cols[1], 0.35)
    for k, p in all_:
        _put(doc, "Lines", _clip(p, heart, SUB), ink)
    _put(doc, "Lines", heart, inside if flip else mix(light, cols[-2], 0.5))
    for k, p in all_:
        _put(doc, "Lines", _clip(p, heart, AND), hot[max(0, min(len(hot) - 1, k + 12))])
    title = "Hidden Heart In Op Art Lines, Stripes Swelling Over A Big Heart, 3D Optical Illusion, Bold Modern Valentine Background In Romantic Colors"
    return doc, _out("heart_lines", "Op Art Line Heart", title, ["Op Art Line Heart", "Heart In Stripes", "Optical Illusion Heart"], "Straight stripes bend and change colour where a large heart lies under them.", ["op art", "stripes", "lines", "optical illusion", "3d", "bulge", "minimal", "poster"], cols, bg)


# ---------------------------------------------------------------- isometric blocks
def _sweep(P, dy):
    """Everything a flat shape passes over when it moves straight down by dy."""
    c = pc.Pyclipper()
    rs = []
    for a, b in zip(P, P[1:] + P[:1]):
        r = [(int(a[0] * SC), int(a[1] * SC)), (int(b[0] * SC), int(b[1] * SC)), (int(b[0] * SC), int((b[1] + dy) * SC)), (int(a[0] * SC), int((a[1] + dy) * SC))]
        if pc.Area(r):
            rs.append(r if pc.Orientation(r) else r[::-1])
    base = [(int(x * SC), int(y * SC)) for x, y in P]
    rs.append(base if pc.Orientation(base) else base[::-1])
    c.AddPaths(rs, pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def iso_hearts(rng, W, H, pal=None):
    """Heart-shaped blocks of different heights on an isometric grid, their sides in stripes or steps of colour."""
    cols = _pal(rng, pal)
    m = min(W, H)
    dark, light = cols[0], cols[-1]
    bg = rng.choice([light, dark, cols[-2]])
    doc = Doc(W, H, bg)
    doc.layer("Blocks")
    page = _page(W, H)
    n = rng.choice([3, 4, 4, 5])
    g = m / n * 0.72                                                          # half diagonal of one tile
    others = [c for c in cols if c != bg]
    C, Sn = math.cos(math.radians(30)), 0.5
    base = _heart(g * 1.02, 0, 0, 150, math.pi / 4 * rng.choice([1, -1, 3]))
    flat = [((x - y) * C, (x + y) * Sn) for x, y in base]
    rows = int(H / (g * Sn)) + 6
    colsn = int(W / (g * 2 * C)) + 3
    wave = rng.uniform(0, 6)
    for r in range(-3, rows):
        for i in range(-1, colsn):
            x = (i + 0.5 * (r % 2)) * g * 2 * C + W * 0.0
            y = r * g * Sn * 2 * 0.5 * 1.0
            q = 0.5 + 0.5 * math.sin(wave + x / m * 3.1 + y / m * 2.3)
            h = g * (0.18 + 0.75 * q * rng.uniform(0.6, 1.0))
            a, b = rng.sample(others, 2)
            top = [(x + u, y + v - h) for u, v in flat]
            kind = (r + i) % 3
            bands = 1 if kind == 0 else max(3, int(h / (g * 0.075)))
            dk = mix(a, dark, 0.45) if a != dark else mix(dark, light, 0.14)
            ramp = _steps([b, dk], bands) if kind == 1 and bands > 1 else [(dk, b)[z % 2] for z in range(bands)] if bands > 1 else [dk]
            for z in range(bands - 1, -1, -1):                                # lowest band first, each covered by the one above it
                P = [(u, v + h * z / bands) for u, v in top]
                S_ = _clip(_sweep(P, h / bands + (0.6 if z < bands - 1 else 0)), page, AND)
                _put(doc, "Blocks", S_, ramp[z])
            sw = _sweep(top, h)                                               # the right side lies in shade
            right = _polys([[(x, y - 9 * g), (x + 9 * g, y - 9 * g), (x + 9 * g, y + 9 * g), (x, y + 9 * g)]])
            if bands == 1:
                _put(doc, "Blocks", _clip(_clip(sw, right, AND), page, AND), mix(dk, dark if a != dark else "#000000", 0.4))
            _put(doc, "Blocks", _clip(_polys([top]), page, AND), a)
            if kind != 1:
                in_ = [(x + u * 0.62, y + v * 0.62 - h) for u, v in flat]
                _put(doc, "Blocks", _clip(_polys([in_]), page, AND), b)
                in_ = [(x + u * 0.3, y + v * 0.3 - h) for u, v in flat]
                _put(doc, "Blocks", _clip(_polys([in_]), page, AND), a)
    title = "Isometric Heart Blocks In Different Heights, 3D Striped Heart Columns, Colorful Retro Geometric Valentine Background In Romantic Colors"
    return doc, _out("iso_hearts", "Isometric Heart Blocks", title, ["Isometric Heart Blocks", "3D Striped Hearts", "Heart Columns Pattern"], "Rows of raised heart blocks seen from above at an angle, with striped and stepped sides.", ["isometric", "3d", "blocks", "columns", "retro", "stripes", "colorful"], cols, bg)


# ---------------------------------------------------------------- halftone and pixels
def heart_dots(rng, W, H, pal=None):
    """A halftone field of dots or little hearts; their size and colour show one big heart."""
    cols = _pal(rng, pal)
    m = min(W, H)
    dark, light = cols[0], cols[-1]
    night = rng.random() < 0.55
    bg = dark if night else light
    doc = Doc(W, H, bg)
    doc.layer("Dots")
    n = rng.choice([34, 42, 52])
    st = m / n
    S = m * rng.uniform(0.86, 0.95)
    cx, cy = W / 2, H / 2 - m * 0.015
    mark = rng.choice(["dot", "heart", "heart"])
    ramp = _steps(([cols[1], cols[2], cols[-3], cols[-1]] if night else [cols[-2], cols[-3], cols[2], cols[1]]), 14)
    off = _steps([mix(bg, cols[1] if night else cols[-2], 0.35), mix(bg, cols[1] if night else cols[-2], 0.75)], 8)
    lx, ly = rng.uniform(-0.25, 0.25), rng.uniform(-0.3, -0.05)
    by = {}
    for j in range(-1, int(H / st * 1.16) + 2):
        for i in range(-1, int(W / st) + 2):
            x, y = (i + 0.5 * (j % 2)) * st, j * st * 0.866
            v = _field(x - cx, y - cy, S)
            if v > 0:
                d = math.hypot((x - cx) / S - lx, (y - cy) / S - ly)
                t = max(0.0, min(1.0, 1 - d * 1.35))
                r = 0.26 + 0.27 * min(1.0, v * 1.6 + 0.25 * t)
                c = ramp[int(t * 13.99)]
            else:
                t = max(0.0, min(1.0, 1 + v * 0.9))
                r = 0.06 + 0.13 * t
                c = off[int(t * 7.99)]
            by.setdefault(c, []).append((x, y, r * st))
    for c, L in by.items():
        p = Path()
        for x, y, r in L:
            if mark == "dot":
                p.cmds += circle(x, y, r).cmds
            else:
                for k, (u, w) in enumerate(_heart(r * 2.25, x, y, 28)):
                    (p.M if k == 0 else p.L)(u, w)
                p.Z()
        doc.add("Dots", Shape(p, fill=c))
    what = "Tiny Hearts" if mark == "heart" else "Dots"
    title = f"Big Heart Made Of {what}, Halftone Gradient On {'Dark' if night else 'Light'} Background, Modern Pop Art Valentine Illustration In Romantic Colors"
    return doc, _out("heart_dots", "Halftone Heart", title, ["Halftone Heart", f"Heart Made Of {what}", "Dotted Valentine Heart"], "One large glowing heart drawn only by the size and colour of many small marks.", ["halftone", "dots", "pop art", "gradient", "dotted", "glow", "retro"], cols, bg)


def pixel_heart(rng, W, H, pal=None):
    """Glowing bands round a heart, drawn in square pixels with a dithered change from band to band."""
    import numpy as np
    from .retro3d import _emit
    cols = _pal(rng, pal)
    m = min(W, H)
    n = rng.choice([36, 48, 60, 72])
    px = m / n
    nx, ny = int(math.ceil(W / px)), int(math.ceil(H / px))
    S = m * rng.uniform(0.62, 0.8)
    cx, cy = nx * px / 2 if abs(nx * px - W) < 1 else W / 2, H / 2 - 0.02 * m
    kind = rng.choice(["glow", "bands", "bands"])
    order = [cols[0], cols[1], cols[2], cols[-3], cols[-2], cols[-1]]
    ramp = _steps(order, 12) if kind == "glow" else [order[q] for q in (0, 1, 2, 3, 4, 5, 4, 3, 2, 1)]
    B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    idx = np.zeros((ny, nx), int)
    per = rng.uniform(4.5, 7.0)
    for j in range(ny):
        for i in range(nx):
            x, y = (i + 0.5) * px - cx, (j + 0.5) * px - cy
            v = 1 - _field(x, y, S)                                           # 0 in the middle, 1 on the edge of the heart
            d = (B[j % 4, i % 4] - 0.5) * 0.95
            if kind == "glow":
                t = 11 * (1 - max(0.0, v - 0.18) / 1.7) if v > 1 else 11 - (1 - v) * 3.0 - 0.2
                idx[j, i] = max(0, min(11, int(round(t + d))))
            else:
                idx[j, i] = int(math.floor(v * per + d * 0.8 + 100)) % 10
    doc = Doc(W, H, ramp[0])
    doc.layer("Pixels")
    _emit(doc, "Pixels", idx, px, ramp)
    title = f"Glowing Pixel Heart With {'Soft Dithered Light' if kind == 'glow' else 'Echoing Color Bands'}, Retro 8 Bit Style, Nostalgic Video Game Valentine Background In Romantic Colors"
    return doc, _out("pixel_heart", "Glowing Pixel Heart", title, ["Pixel Heart", "Retro 8 Bit Heart", "Dithered Pixel Heart"], "Bands of colour spread from a heart in square pixels.", ["pixel art", "8 bit", "dither", "retro", "gaming", "glow", "nostalgia"], cols, ramp[0])


# ---------------------------------------------------------------- soft tube
def _round_path(S, cx, cy, n):
    """n + 1 points an equal way apart along a heart with a rounded tip, from the tip round and back to it."""
    P = _heart(S, 0, 0, 360)
    for d in (-0.075 * S, 0.075 * S):
        o = pc.PyclipperOffset(3.0, S * 0.02)
        o.AddPath([(int(x * SC), int(y * SC)) for x, y in P], pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        P = [(x / SC, y / SC) for x, y in max(o.Execute(d * SC), key=lambda r: abs(pc.Area(r)))]
    k = max(range(len(P)), key=lambda i: P[i][1])
    P = P[k:] + P[:k + 1]
    cy -= (max(y for _, y in P) + min(y for _, y in P)) / 2
    d = [0.0]
    for a, b in zip(P, P[1:]):
        d.append(d[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n + 1):
        goal = d[-1] * i / n
        while j < len(P) - 2 and d[j + 1] < goal:
            j += 1
        t = (goal - d[j]) / max(1e-9, d[j + 1] - d[j])
        out.append((cx + P[j][0] + (P[j + 1][0] - P[j][0]) * t, cy + P[j][1] + (P[j + 1][1] - P[j][1]) * t))
    return out


def heart_tube(rng, W, H, pal=None):
    """A soft round tube that draws one or more hearts in a single stroke, light changing along the way."""
    cols = _pal(rng, pal)
    m = min(W, H)
    bg = rng.choice([cols[0], cols[-1], cols[-2]])
    doc = Doc(W, H, bg)
    doc.layer("Tube")
    use = [c for c in cols if c != bg and abs(luminance(c) - luminance(bg)) > 0.05]
    rng.shuffle(use)
    use = (use + use)[:5]
    n = 420
    ramp = _steps(use + use[:1], n + 1)[:n]
    form = rng.choice(["one", "double", "nest"])
    page = _page(W, H)

    def tube(cx, cy, S, R, a0, rmp, inside=None):
        P = _round_path(S, cx, cy, n)
        for i in range(n + 1):                                                    # each disc lies on the ones before it
            x, y = P[i]
            c = rmp[(i + a0) % n]
            _put(doc, "Tube", _clip(_polys([[(x + R * math.cos(q * TAU / 72), y + R * math.sin(q * TAU / 72)) for q in range(72)]]), inside or page, AND), c)
            if inside:
                continue
            if i % 7 == 0 and 6 < i < n - 8:
                doc.add("Tube", Shape(circle(x, y, R * 0.985), stroke=mix(c, "#FFFFFF" if luminance(c) < 0.5 else cols[0], 0.28), width=m * 0.0009))
        return P
    if form == "one":
        tube(W / 2, H / 2, m * 0.68, m * rng.uniform(0.09, 0.13), 0, ramp)
    elif form == "double":
        z = m * (1.0 if W > m * 1.25 else 0.86)
        dx, S, R = z * 0.185, z * 0.56, z * 0.056
        A = tube(W / 2 - dx, H / 2, S, R, 0, ramp)
        B = tube(W / 2 + dx, H / 2, S, R, n // 2, ramp)
        gap = [min(math.dist(a, b) for b in B) for a in A]
        cross = [i for i in range(5, n - 5) if gap[i] < R * 0.3 and gap[i] == min(gap[i - 5:i + 6])]
        if len(cross) > 1:                                                    # at one crossing the first heart goes over the second, so the two are linked
            x, y = max((A[cross[0]], A[cross[-1]]), key=lambda q: q[1])
            r = min(R * 3.4, math.dist(A[cross[0]], A[cross[-1]]) / 2)
            spot = _polys([[(x + r * math.cos(q * TAU / 60), y + r * math.sin(q * TAU / 60)) for q in range(60)]])
            o = pc.PyclipperOffset(3.0, SC * 0.5)
            o.AddPath([(int(a * SC), int(b * SC)) for a, b in B], pc.JT_ROUND, pc.ET_CLOSEDLINE)
            band = o.Execute((R + m * 0.0012) * SC)
            tube(W / 2 - dx, H / 2, S, R, 0, ramp, inside=_clip(band, spot, AND))
    else:
        for q, s in enumerate((0.84, 0.46)):
            tube(W / 2, H / 2 - 0.012 * q * m, m * s, m * 0.062, q * n // 2, ramp)
    title = f"{'Two Linked Hearts' if form == 'double' else 'Heart'} Drawn By A Soft 3D Gradient Tube With Fine Line Details, Smooth Modern Valentine Background In Romantic Colors"
    return doc, _out("heart_tube", "Gradient Tube Heart", title, ["Gradient Tube Heart", "Soft 3D Heart", "Smooth Neon Heart"], "A round gradient tube draws a heart in one stroke.", ["gradient", "tube", "3d", "smooth", "ribbon", "line", "minimal", "y2k"], cols, bg)


# ---------------------------------------------------------------- hearts filled with other designs
FILL = [("retro3d", "gradient_mosaic"), ("retro3d", "melt_waves"), ("retro3d", "shard_glass"), ("retro3d", "sunray_collage"), ("retro3d", "blob_panels"), ("retro3d", "pop_tiles"), ("retro3d", "pattern_blooms"), ("retro3d", "toy_stack"),
        ("retro3d", "stripe_patch"), ("retro3d", "rainbow_fans"), ("retro3d", "leaded_glass"), ("retro3d", "pattern_city"), ("retro3d", "zoom_frames"), ("retro3d", "outline_tiles"), ("retro3d", "whirl_panels")]


def heart_window(rng, W, H, pal=None):
    """A large heart cut out of the page with one of the app's abstract designs behind it."""
    import importlib
    from . import palettes, recolor
    love = pal if getattr(pal, "mood", "") == "valentine" else None
    if love is None:
        cols = _pal(rng, pal)
        love = palettes.Palette("valentine", "window", cols[::-1])
    cols = sorted(dict.fromkeys([love.bg] + list(love.colors)), key=luminance)
    mod, name = rng.choice(FILL)
    m = min(W, H)
    S = m * 0.86
    recolor._late()
    make = importlib.import_module("vsg." + mod).GENERATORS[name]
    state = rng.getstate()

    def as_still():
        import random
        r = random.Random()
        r.setstate(state)
        r.seed_no = getattr(rng, "seed_no", 0)
        return make(r, int(S * 1.04), int(S * 0.98), love)[0]
    d, info = make(rng, int(S * 1.04), int(S * 0.98), love)
    recolor.remap(d, info, love, seed=rng.randrange(9999), mode=recolor.AUTO.get(name, ""), like=recolor.still(("window", name, hash(state), W, H, love.name), as_still))
    bg = rng.choice([cols[-1], cols[0], cols[-1], cols[-2]])
    doc = Doc(W, H, bg)
    ox, oy = W / 2 - S * 0.52, H / 2 - S * 0.49
    cx, cy = W / 2, H / 2 - 0.03 * m
    doc.layer("Art")
    doc.add("Art", Shape(rect(ox, oy, S * 1.04, S * 0.98), fill=d.background))
    for _, shapes in d.layers:
        for sh in shapes:
            doc.add("Art", sh.moved(ox, oy))
    doc.layer("Page")
    h = _heart(S, cx, cy, 300)
    p = Path()
    p.M(0, 0); p.L(W, 0); p.L(W, H); p.L(0, H); p.Z()
    for i, (x, y) in enumerate(h):
        (p.M if i == 0 else p.L)(x, y)
    p.Z()
    doc.add("Page", Shape(p, fill=bg, evenodd=True))                          # the page lies over the art and leaves the heart open
    style = rng.choice(["echo", "scatter"])
    acc = [c for c in cols if c != bg and abs(luminance(c) - luminance(bg)) > 0.04]
    if style == "echo":                                                       # thin hearts round it, out to the edge of the page
        s, k = S * 1.07, 0
        while s < math.hypot(W, H) * 2.0:
            P = _clip(_clip(_polys([_heart(s + m * 0.022, cx, cy, 240)]), _polys([_heart(s, cx, cy, 240)]), SUB), _page(W, H), AND)
            _put(doc, "Page", P, acc[k % len(acc)])
            s += m * 0.095
            k += 1
    elif style == "scatter":
        got = []
        for _ in range(900):
            r = rng.choice([0.022, 0.034, 0.05]) * m
            x, y = rng.uniform(r, W - r), rng.uniform(r, H - r)
            if _field(x - cx, y - cy, S) < -0.09 - r / m * 2 and all(math.hypot(x - a, y - b) > (r + c) * 1.5 for a, b, c in got):
                got.append((x, y, r))
                _put(doc, "Page", _polys([_heart(r * 1.8, x, y, 60, rng.uniform(-0.4, 0.4))]), rng.choice(acc))
    if style != "echo":
        edge = Path()
        for i, (x, y) in enumerate(h):
            (edge.M if i == 0 else edge.L)(x, y)
        edge.Z()
        doc.add("Page", Shape(edge, stroke=acc[-1] if luminance(bg) < 0.3 else acc[0], width=m * 0.018))
    names = {"gradient_mosaic": "Gradient Mosaic", "melt_waves": "Melting Waves", "shard_glass": "Glass Shards", "sunray_collage": "Sunray Collage", "blob_panels": "Groovy Panels", "pop_tiles": "Pop Tiles", "pattern_blooms": "Folk Flowers",
             "toy_stack": "Toy Block Town", "stripe_patch": "Striped Patchwork", "rainbow_fans": "Folded Fans", "leaded_glass": "Stained Glass", "pattern_city": "Patterned City", "zoom_frames": "Nested Frames", "outline_tiles": "Outlined Tiles", "whirl_panels": "Whirling Lines"}
    w = names[name]
    title = f"Big Heart Filled With {w}, Abstract Geometric Art Inside A Heart Shape, Modern Valentine Poster In Romantic Colors"
    return doc, _out("heart_window", f"{w} Heart", title, [f"{w} Heart", f"Heart Filled With {w}", "Abstract Art Heart"], f"A large heart filled with {w.lower()} on a calm page.", ["heart shape", "poster", "collage", "filled heart", "contemporary"] + w.lower().split(), cols, bg)


STYLES = {"heart_window": "Hearts filled with abstract art", "heart_tunnel": "Op art heart tunnels", "heart_lines": "Hidden heart in lines", "iso_hearts": "Isometric heart blocks",
          "heart_tube": "Soft gradient tube hearts", "heart_dots": "Halftone hearts", "pixel_heart": "Pixel hearts"}
GENERATORS = {k: globals()[k] for k in STYLES}
