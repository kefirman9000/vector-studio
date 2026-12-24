"""From the big reference folder (own designs):
  flames         - licking flames, single and in rows, with a hot heart
  gothic_windows - tall windows with pinnacles, gables and tracery, plain or with stained glass
  lace_set       - lace hearts with scalloped rims, checks, stripes, dots and bows
  medieval_set   - swords, shields, crowns, helmets and the rest of a knight's things
  word_arrows    - big words joined by chrome arrows, with white discs that turn the letters over
  y2k_space      - dotted planets, blown up stars and bent grids on black
  pool_light     - sunlight on the floor of a pool
  diner_poster   - a burger in mid air, eggs and bacon, pancakes: diner posters in two inks
  nouveau_frames - frames of long swinging lines and lilies
  ogee_lines     - feathered leaves in line, one row hung into the next
  stripe_river   - stripes that hang down, fold and run over the floor"""
import math

from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _out, _page, _polys, _put
from .geoart5 import _off
from .geoart7 import _measure, _word
from .geoart16 import _colors
from .geoart57 import _fade, blend
from .moods import Toon, bent, curve, heart, limb, oval
from .overprint import SC, _to_path, _union
from .refs7 import _info
from .retro3d import seal

TAU = math.tau


def _grid(n, W, H):
    """n places in rows that suit the page: (x, y, width, height)."""
    best = min(range(1, n + 1), key=lambda c: (abs((W / c) / (H / math.ceil(n / c)) - 0.9) + 1.2 * (c * math.ceil(n / c) - n) / c, c))
    rows = math.ceil(n / best)
    out = []
    for i in range(n):
        r, c = divmod(i, best)
        m = best if r < rows - 1 or n % best == 0 else n % best
        out.append((W * (c + 0.5) / best + (best - m) * W / best / 2, H * (r + 0.5) / rows, W / best, H / rows))
    return out


# ---------------------------------------------------------------- fire
FIRE = [("#FFFFFF", ["#FFC21F", "#FF8A14", "#F2430F", "#D9200A"], ["#FFF6C8", "#FFD84A"], None), ("#140A12", ["#FFD84A", "#FF8A14", "#F2300F", "#9A0F2A"], ["#FFFBE0", "#FFE07A"], None), ("#0A1230", ["#C8FFFF", "#3FD0FF", "#1F6CF0", "#3A1FB0"], ["#FFFFFF", "#D2F6FF"], None),
        ("#FFF1DC", ["#FFCB2E", "#FF7A1F", "#E6321E", "#E6321E"], ["#FFF3B0", "#FFE07A"], "#241019"), ("#1B0B2E", ["#FFD2F0", "#FF5AC8", "#A02AE6", "#4A1AA8"], ["#FFFFFF", "#FFE0F6"], None), ("#0E1F14", ["#F4FFB0", "#9BE82A", "#1FA84A", "#0B5A3A"], ["#FFFFFF", "#EBFFC0"], None), ("#C8102E", ["#FFE27A", "#FFB01F", "#FF7A14", "#FF7A14"], ["#FFFFFF", "#FFF3C0"], "#2A0610")]


def _lick(x, y, h, w, lean, bend, ph=0.0, n=26):
    """One tongue of fire: thick below, an S on the way up, a point at the top."""
    P, a = [(x, y)], -math.pi / 2 + lean
    ds = h / n
    for i in range(n):
        t = i / n
        b = a + bend * math.sin(TAU * 0.92 * t + ph)
        P.append((P[-1][0] + ds * math.cos(b), P[-1][1] + ds * math.sin(b)))
    L, R = [], []
    for i, (px, py) in enumerate(P):
        t = i / n
        p, q = P[max(0, i - 1)], P[min(n, i + 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        k = w * (1 - t) ** 0.8 * (0.62 + 0.55 * math.sin(math.pi * min(1.0, t * 1.5 + 0.12)))
        L.append((px + (q[1] - p[1]) / d * k, py - (q[0] - p[0]) / d * k))
        R.append((px - (q[1] - p[1]) / d * k, py + (q[0] - p[0]) / d * k))
    return L + R[::-1]


def _spark(x, y, r, a):
    """A drop of fire."""
    c, s = math.cos(a), math.sin(a)
    return [(x + (px * c - py * s) * r, y + (px * s + py * c) * r) for px, py in curve([(0.12, -2.1), (0.42, -1.0), (0.86, -0.1), (0.55, 0.72), (0, 0.92), (-0.6, 0.68), (-0.82, -0.05), (-0.32, -0.95)], True, 9)]


def _blaze(rng, x, y, s, k=1.0, side=1, kind="fire"):
    """A flame of several tongues that stands on x, y and is about s high."""
    v = rng.uniform
    R = []
    if kind == "fire":
        T = [(0.02, 1.16, 0.2, 0.05), (-0.15, 0.86, 0.14, -0.1), (0.17, 0.92, 0.13, 0.12), (-0.27, 0.58, 0.1, -0.22), (0.29, 0.62, 0.095, 0.26)]
    elif kind == "tall":
        T = [(0.02, 1.28, 0.16, 0.0), (-0.12, 0.8, 0.11, -0.12), (0.14, 0.98, 0.11, 0.1)]
    else:
        T = [(-0.06, 1.1, 0.17, 0.34), (0.11, 0.9, 0.13, 0.42), (-0.2, 0.74, 0.12, 0.2), (0.24, 0.6, 0.09, 0.6)]
    for i, (dx, h, w, lean) in enumerate(T):
        d = side                                                              # one wind for all of them
        R.append(_lick(x + dx * side * s * k, y - 0.1 * s * k, h * s * k * v(0.86, 1.0) * 0.86, w * s * k, lean * side * v(0.8, 1.2), 0.62 * d * v(0.85, 1.15), v(-0.3, 0.3)))
    b = 0.3 if kind != "tall" else 0.21
    R.append(oval(x, y - b * 0.66 * s * k, b * s * k, b * 0.7 * s * k, 0, 70))
    e = 0.026 * s * k
    return _off(_off(_union(_polys(R)), e, 1), -e, 1)                         # soft inner corners, sharp tips


def flames(rng, W, H, pal=None):
    bg, C, hot, ink = _colors(rng, FIRE)
    doc = Doc(W, H, bg)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    step = m * 0.007
    rim = ch([None, "#FFFFFF"]) if luminance(bg) < 0.4 and not ink else None
    how = ch(["sheet", "sheet", "wall"])
    wind = ch([-1, 1])

    def fire(P, x, y0, y1, inner):
        if rim:
            _put(doc, "Flames", _off(P, m * 0.011, 1), rim)
        if ink:
            _put(doc, "Flames", _off(P, m * 0.006, 1), ink)
        _fade(doc, "Flames", P, (x, y0), (x, y1), C, step)
        for i, Q in enumerate(inner):
            Q = _clip(Q, _off(P, -m * 0.004, 1), AND)
            if Q:
                _fade(doc, "Flames", Q, (x, y0), (x, y0 + (y1 - y0) * (0.72 - 0.2 * i)), [hot[0], hot[1], C[0], C[1]] if i == 0 else [hot[0], hot[0], hot[1]], step)

    def one(x, y, s, kind):
        side = ch([-1, 1, wind, wind])
        st = rng.getstate()
        P = _blaze(rng, x, y, s, 1.0, side, kind)
        rng.setstate(st)
        a = _blaze(rng, x, y - s * 0.03, s, 0.62, side, kind)
        rng.setstate(st)
        b = _blaze(rng, x, y - s * 0.05, s, 0.32, side, kind)
        fire(P, x, y, y - s, [a, b])
        for _ in range(rng.randint(0, 3)):                                    # sparks
            q, r = v(-0.34, 0.34), s * v(0.03, 0.055)
            S = _polys([_spark(x + q * s, y - s * v(0.88, 1.0) + abs(q) * s * 0.8, r, v(-0.4, 0.4))])
            if not _clip(S, _off(P, m * 0.008), AND):
                fire(S, x, y, y - s, [])

    def strip(x0, x1, y, s):
        n = min(40, max(5, round((x1 - x0) / s / 0.26)))

        def row(k):
            R = [[(x0, y - s * 0.16 * k), (x1, y - s * 0.16 * k), (x1, y), (x0, y)]]
            for i in range(n):
                x = x0 + (x1 - x0) * (i + 0.5) / n
                h = s * (0.74 + 0.3 * math.sin(i * 2.4 + 1) * math.sin(i * 0.9)) * k
                R.append(_lick(x, y - s * 0.08 * k, h, s * 0.16 * k, 0.1 * math.sin(i * 1.7), 0.6 * wind * (1 + 0.15 * math.sin(i * 1.3)), 0.35 * math.sin(i * 2.1)))
            P = _union(_polys(R))
            e = s * 0.02
            P = _clip(_off(_off(P, e, 1), -e, 1), _polys([[(x0, 0), (x1, 0), (x1, y), (x0, y)]]), AND)
            big = max(P, key=lambda r: max(p[0] for p in r) - min(p[0] for p in r))
            a, b = min(p[0] for p in big), max(p[0] for p in big)
            low = min(p[1] for p in big if p[0] in (a, b)) if big else 0
            return [r for r in P if r is big or (min(p[0] for p in r) > a + 9 and max(p[0] for p in r) < b - 9) or max(p[1] for p in r) > low]
        fire(row(1.0), x0, y, y - s, [row(0.6), row(0.3)])
    if how == "wall":                                                         # the page on fire from below
        s = min(H * v(0.62, 0.8), m * 1.1)
        strip(-m * 0.05, W + m * 0.05, H + m * 0.03, s)
        for i in range(min(40, round(W / m * 15))):                           # sparks on the way up
            x, y, r = W * v(0.03, 0.97), H * v(0.05, 0.62), m * v(0.008, 0.022)
            fire(_polys([_spark(x, y, r, v(-0.5, 0.5))]), x, y + r, y - r * 2, [])
    else:
        rows = 3 if H <= W * 1.2 else 5
        y = 0
        hh = H / rows
        for r in range(rows):
            y = hh * (r + 1) - hh * 0.09
            if r % 2 == 1:
                strip(W * 0.06, W * 0.94, y, hh * 0.72)
            else:
                n = min(12, max(3, round(W / (hh * 0.9))))
                for i in range(n):
                    one(W * 0.03 + W * 0.94 * (i + 0.5) / n, y, hh * 0.76, ch(["fire", "fire", "tall", "side"]))
    seal(doc, W, H)
    title = "Fire Flames Set, Licking Flames And Rows Of Fire With Hot Glowing Core, Sticker And Racing Decal Elements"
    return doc, _info("flame_stickers", "Fire Flames Set", title, ["Licking Flame Stickers", "Hot Rod Flame Decals", "Rows Of Fire"], "Flames in every size, single and in rows.", ["fire", "flames", "flame", "burning", "hot rod", "decal", "sticker", "heat", "racing", "blaze"], C[:3], bg)


# ---------------------------------------------------------------- gothic windows
GOTH = [("#FFFFFF", "#FFFFFF", "#111111", None), ("#2E2D33", "#E9E7EE", "#17161B", None), ("#0F0D14", "#C9A44A", "#2A1F08", None), ("#EFE7D6", "#8C8AA0", "#25222E", ["#2A3FB0", "#1F6AA8", "#D9A62A", "#A8243A", "#2F7A5A"]), ("#171326", "#5E5A78", "#0C0A14", ["#FF5A7A", "#FFB03A", "#3FC0D8", "#7A5AF0", "#F2E27A"]),
        ("#F6D9DC", "#FFF7F2", "#6A1F35", ["#E65A7A", "#F2A0B0", "#B0304F", "#F6C8A0", "#8A2A4A"])]


def _arch(cx, base, w, h, k=1.0):
    """A pointed arch: straight sides, then two arcs that meet at the top."""
    R = w * k
    rise = math.sqrt(max(0.01, R * R - (R - w / 2) ** 2))
    ys = base - h + rise
    a = math.acos((R - w / 2) / R)
    L = [(cx + w / 2 - R - 0 + R * math.cos(a * i / 20), ys - R * math.sin(a * i / 20)) for i in range(21)]
    return [(cx - w / 2, base), (cx + w / 2, base)] + L + [(2 * cx - x, y) for x, y in L[::-1][1:]], ys


def _window(rng, doc, cx, top, w, h, look):
    paper, stone, ink, glass = look
    ch, v = rng.choice, rng.uniform
    lw = w * 0.013
    base = top + h

    def part(P, c, ww=1.0):
        if P:
            doc.add("Frames", Shape(evenodd=True, path=_to_path(P), fill=c, stroke=ink, width=lw * ww, join="round"))
    has_pin, has_gable = rng.random() < 0.62, rng.random() < 0.6
    hw = w * (0.62 if has_pin else 0.82)
    wt = top + h * (0.2 if has_gable or has_pin else 0.03)
    wh = base - h * 0.05 - wt
    k = ch([0.85, 1.0, 1.0, 1.2])
    out, ys = _arch(cx, base - h * 0.05, hw, wh, k)
    fr = hw * 0.1
    O = _polys([out])
    I = _off(O, -fr)
    bx = [q[0] / SC for r in I for q in r]
    x0, x1 = min(bx), max(bx)
    iw = x1 - x0
    bt = hw * 0.032
    # ---- tracery
    n = ch([2, 2, 3, 4])
    lw_ = iw / n
    B = []
    spring = ys + wh * 0.06
    subs = []
    for i in range(n):
        A, _s = _arch(x0 + lw_ * (i + 0.5), base, lw_ + bt * 0.5, base - spring + lw_ * 0.75, 1.0)
        P = _polys([A])
        subs.append(P)
        B += _clip(P, _off(P, -bt), SUB)
    rose_r = iw * (0.24 if n != 3 else 0.2)
    ry = min(ys - rose_r * 0.02, spring - lw_ * 0.75 - rose_r * 0.72)
    foil = ch([4, 6, 8, 3])
    R = _polys([oval(cx, ry, rose_r)])
    B += _clip(R, _off(R, -bt), SUB)
    if foil in (3, 4):
        F = _union(_polys([oval(cx + rose_r * 0.38 * math.cos(TAU * i / foil - math.pi / 2), ry + rose_r * 0.38 * math.sin(TAU * i / foil - math.pi / 2), rose_r * 0.4) for i in range(foil)]))
        B += _clip(F, _off(F, -bt * 0.8), SUB)
    else:
        for i in range(foil):
            t = TAU * i / foil
            B += _union(_polys(bent([(cx + rose_r * 0.24 * math.cos(t), ry + rose_r * 0.24 * math.sin(t)), (cx + rose_r * math.cos(t), ry + rose_r * math.sin(t))], bt * 0.7, bt * 0.7)))
        C = _polys([oval(cx, ry, rose_r * 0.27)])
        B += _clip(C, _off(C, -bt * 0.8), SUB)
    B = _clip(_union(B), I, AND)
    net = []
    if rng.random() < 0.6 or glass:                                           # lead lines across the lights
        y = base - h * 0.05 - fr
        st = lw_ * ch([0.55, 0.8, 1.1])
        while y > spring:
            net.append([(x0, y - bt * 0.18), (x1, y - bt * 0.18), (x1, y + bt * 0.18), (x0, y + bt * 0.18)])
            y -= st
    panes = _clip(I, _union(B + (_polys(net) if net else [])), SUB) if net else _clip(I, B, SUB)
    if glass:
        for i, q in enumerate(sorted(panes, key=lambda r: (min(p[1] for p in r), min(p[0] for p in r)))):
            import pyclipper as pc
            if pc.Orientation(q):
                y = sum(p[1] for p in q) / len(q) / SC
                x = sum(p[0] for p in q) / len(q) / SC
                j = int((base - y) / max(1.0, lw_ * 0.8)) + (0 if abs(x - cx) < lw_ * 0.4 else 1)
                part([q], mix(glass[j % len(glass)], "#FFFFFF", 0.12 * (i % 3)), 0.5)
    else:
        part(I, mix(paper, stone, 0.12) if luminance(stone) > luminance(paper) else paper, 0.6)
        if net:
            _put(doc, "Frames", _clip(_clip(_polys(net), I, AND), B, SUB), ink)
    # ---- stone
    if has_gable:                                                             # a steep gable with leaves along its edges
        gy = wt - h * 0.17
        G = _polys([[(cx, gy), (cx + hw * 0.52, ys), (cx - hw * 0.52, ys)]])
        part(_clip(G, O, SUB), stone)
        for q in (-1, 1):
            for i in range(1, 5):
                t = i / 5
                px, py = cx + q * hw * 0.52 * t, gy + (ys - gy) * t
                part(_polys([curve([(px - q * hw * 0.01, py), (px + q * hw * 0.05, py - hw * 0.055), (px + q * hw * 0.085, py - hw * 0.02), (px + q * hw * 0.03, py + hw * 0.03)])]), stone, 0.8)
        part(_union(_polys([oval(cx, gy - hw * 0.12, hw * 0.035), oval(cx - hw * 0.045, gy - hw * 0.08, hw * 0.032), oval(cx + hw * 0.045, gy - hw * 0.08, hw * 0.032), [(cx - hw * 0.016, gy - hw * 0.1), (cx + hw * 0.016, gy - hw * 0.1), (cx + hw * 0.03, gy + hw * 0.05), (cx - hw * 0.03, gy + hw * 0.05)]])), stone)
    if has_pin:                                                               # a slim tower on each side
        for q in (-1, 1):
            px, pw = cx + q * (hw / 2 + w * 0.085), w * 0.105
            t0 = top + h * 0.26
            part(_polys([[(px - pw / 2, t0), (px + pw / 2, t0), (px + pw / 2, base - h * 0.05), (px - pw / 2, base - h * 0.05)]]), stone)
            tip = top + h * v(0.02, 0.05) if not has_gable else top + h * 0.07
            part(_polys([[(px, tip), (px + pw * 0.5, t0), (px - pw * 0.5, t0)]]), stone)
            for i in range(1, 5):
                y = tip + (t0 - tip) * i / 5
                z = pw * 0.5 * i / 5
                for e in (-1, 1):
                    part(_polys([oval(px + e * (z + pw * 0.08), y, pw * 0.12, pw * 0.09, e * 0.6)]), stone, 0.7)
            part(_union(_polys([oval(px, tip - pw * 0.12, pw * 0.13), [(px - pw * 0.05, tip - pw * 0.1), (px + pw * 0.05, tip - pw * 0.1), (px + pw * 0.08, tip + pw * 0.3), (px - pw * 0.08, tip + pw * 0.3)]])), stone, 0.8)
            for y0, y1 in ((t0 + h * 0.03, t0 + h * 0.2), (t0 + h * 0.24, base - h * 0.2)):
                A, _s = _arch(px, y1, pw * 0.5, y1 - y0, 1.0)
                part(_polys([A]), mix(stone, ink, 0.28), 0.6)
            for y in (t0, t0 + h * 0.22, base - h * 0.17):
                part(_polys([[(px - pw * 0.64, y - h * 0.008), (px + pw * 0.64, y - h * 0.008), (px + pw * 0.56, y + h * 0.008), (px - pw * 0.56, y + h * 0.008)]]), stone, 0.8)
    part(_clip(O, I, SUB), stone)
    part(_clip(_off(O, -fr * 0.42), _off(O, -fr * 0.62), SUB), mix(stone, ink, 0.3), 0.4)
    part(B, stone, 0.8)
    # ---- the sill
    sw = hw + (w * 0.36 if has_pin else hw * 0.14)
    for dy, e, t in ((0.05, 1.0, 0.022), (0.028, 1.05, 0.02), (0.008, 0.97, 0.026)):
        y = base - h * dy
        part(_polys([[(cx - sw / 2 * e, y), (cx + sw / 2 * e, y), (cx + sw / 2 * e, y + h * t), (cx - sw / 2 * e, y + h * t)]]), stone)


def gothic_windows(rng, W, H, pal=None):
    look = _colors(rng, GOTH)
    doc = Doc(W, H, look[0])
    m = min(W, H)
    n = rng.choice([3, 4, 5]) if W > H * 1.2 else rng.choice([2, 4]) if W > H * 0.85 else rng.choice([1, 2, 4])
    rows = 1 if W > H * 0.95 or n < 3 else 2
    per = n // rows if n >= rows else n
    w, h = min(W / per * 0.86, m * 0.62), H / rows * 0.86
    if h > w * 2.7:
        h = w * 2.7
    if w > h * 0.62:
        w = h * 0.62
    span = W / per
    span = min(span, w * 1.24)
    for i in range(per * rows):
        r, c = divmod(i, per)
        cx = W / 2 + (c - (per - 1) / 2) * span
        _window(rng, doc, cx, H * (r + 0.5) / rows - h / 2, w, h * (1.0 if (c % 2 == 0 or per < 3) else 0.86), look)
    gl = look[3] is not None
    title = f"Ornate Gothic Window Frames {'With Stained Glass, ' if gl else 'In Line Art, '}Medieval Pointed Arches With Tracery, Rose Window And Pinnacles, Cathedral Architecture Set"
    return doc, _info("gothic_frames", "Gothic Window Frames", title, ["Medieval Arch Windows", "Cathedral Tracery Set", "Gothic Arch Frames"], "Tall windows with stone tracery, gables and pinnacles.", ["gothic", "window", "arch", "medieval", "cathedral", "tracery", "frame", "church", "stained glass", "ornate"], [look[1], look[2]] + (look[3][:2] if gl else []), look[0])


# ---------------------------------------------------------------- lace
LACE = [("#EAF3FC", "#C9DEF2", "#5F86B8", "#FFFFFF"), ("#FFE6EC", "#FFFFFF", "#D94A72", "#FFC2D1"), ("#A81F3A", "#FFF3EE", "#C8304A", "#FFC9C9"), ("#F6EEE2", "#FFFDF7", "#A8765A", "#EBD3BE"), ("#EFE6FA", "#FFFFFF", "#8A6AC8", "#D8C6F2"), ("#2A1B2E", "#FFE3EA", "#D9486E", "#FF9DB4"), ("#E3F3E8", "#FFFFFF", "#4F9A78", "#BFE3CC")]


def _even(P, n):
    """n points, evenly spread along a closed ring."""
    L = [0.0]
    for a, b in zip(P, P[1:] + P[:1]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, j = [], 0
    for i in range(n):
        t = L[-1] * i / n
        while L[j + 1] < t:
            j += 1
        a, b = P[j], P[(j + 1) % len(P)]
        f = (t - L[j]) / max(1e-9, L[j + 1] - L[j])
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out


def _bow(T, x, y, s, c, dark):
    for q in (-1, 1):
        T.part(curve([(x, y), (x + q * s * 0.5, y + s * 0.5), (x + q * s * 0.75, y + s * 1.15), (x + q * s * 0.52, y + s * 1.0), (x + q * s * 0.36, y + s * 1.15), (x + q * s * 0.2, y + s * 0.5)]), c, None, w=0.7)
        T.part(curve([(x, y - s * 0.06), (x + q * s * 0.5, y - s * 0.5), (x + q * s * 0.98, y - s * 0.36), (x + q * s * 0.94, y + s * 0.26), (x + q * s * 0.45, y + s * 0.2), (x, y + s * 0.06)]), c, None, w=0.7)
        T.flat(curve([(x + q * s * 0.14, y), (x + q * s * 0.46, y - s * 0.18), (x + q * s * 0.6, y), (x + q * s * 0.42, y + s * 0.06)]), dark)
    T.part(curve([(x - s * 0.15, y - s * 0.15), (x + s * 0.15, y - s * 0.15), (x + s * 0.13, y + s * 0.17), (x - s * 0.13, y + s * 0.17)]), c, None, w=0.7)


def lace_set(rng, W, H, pal=None):
    bg, lace, ink, soft = _colors(rng, LACE)
    doc = Doc(W, H, bg)
    ch = rng.choice
    n = ch([1, 4, 6, 6, 8]) if W > H * 0.8 else ch([1, 2, 6, 8])
    rims = rng.sample(["scallop", "ruffle", "petal", "double", "scallop", "double"], 6)
    fills = rng.sample(["check", "stripes", "dots", "plain", "cross", "hearts", "frame"], 7)
    G = _grid(n, W, H)
    for i, (cx, cy, cw, chh) in enumerate(G):
        s = min(cw, chh) * 0.5
        T = Toon(cx, cy, s, ink)
        T.w = s * 0.014
        r = 0.6 if n > 1 else 0.64
        k = ch([0.92, 1.0, 1.08])
        base = [(x * k, y + 0.02) for x, y in heart(0, 0, r)]
        hp = _off(_polys([[T.at(p) for p in base]]), 0)
        small = lambda q, T=T, k=k, r=r: _polys([[T.at((x * k, y + 0.02 - 0.012 * (1 - q) * 10 * 0.5)) for x, y in heart(0, 0, r * q)]])
        rim = rims[i % 6]
        N = {"scallop": 26, "ruffle": 34, "petal": 40, "double": 24}[rim]
        E = _even([(x / SC, y / SC) for x, y in max(_off(hp, s * 0.05, 1), key=len)], N)
        step = math.hypot(E[1][0] - E[0][0], E[1][1] - E[0][1])
        q = step * {"scallop": 0.62, "ruffle": 0.6, "petal": 0.52, "double": 0.62}[rim]

        def put(P, c, w=1.0):
            if P:
                doc.add("Lace", Shape(evenodd=True, path=_to_path(P), fill=c, stroke=ink, width=T.w * w))
        mid = (cx, cy)
        away = lambda p, d: (p[0] + (p[0] - mid[0]) / max(1e-6, math.hypot(p[0] - mid[0], p[1] - mid[1])) * d, p[1] + (p[1] - mid[1]) / max(1e-6, math.hypot(p[0] - mid[0], p[1] - mid[1])) * d)
        body = _off(hp, s * 0.05, 1)
        if rim == "double":
            E2 = _even([(x / SC, y / SC) for x, y in max(_off(hp, s * 0.14, 1), key=len)], N + 6)
            st2 = math.hypot(E2[1][0] - E2[0][0], E2[1][1] - E2[0][1])
            D = _union(_polys([oval(x, y, st2 * 0.6) for x, y in E2]) + _off(hp, s * 0.12, 1))
            put(D, soft)
            for x, y in E2:
                put(_polys([oval(*away((x, y), st2 * 0.12), st2 * 0.2)]), bg, 0.7)
        if rim == "petal":
            S = [curve([(x, y), *[(x + d * math.cos(t) * step + 0, y + d * math.sin(t) * step) for d, t in ((0.9, a - 0.42), (1.5, a), (0.9, a + 0.42))]]) for (x, y), a in ((p, math.atan2(p[1] - mid[1], p[0] - mid[0])) for p in E)]
            for p in S:
                put(_polys([p]), lace, 0.8)
            put(body, lace)
        else:
            S = _union(_polys([oval(x, y, q) for x, y in E]) + body)
            put(S, lace)
            if rim == "ruffle":                                               # little folds
                for (x, y), (x2, y2) in zip(E, E[1:] + E[:1]):
                    p = ((x + x2) / 2, (y + y2) / 2)
                    a, b = away(p, q * 0.25), away(p, -q * 0.8)
                    doc.add("Lace", Shape(polygon([a, b], closed=False), stroke=ink, width=T.w * 0.7))
            else:
                for x, y in E:                                                # eyelets
                    x, y = away((x, y), q * 0.12)
                    put(_polys([oval(x, y, q * 0.34)]), bg if rim == "scallop" else ink, 0.7)
        inner = small(0.905)
        put(hp, soft if fills[i % 7] != "plain" else lace, 0.9)
        for x, y in _even([(x / SC, y / SC) for x, y in max(small(0.955), key=len)], 60):
            _put(doc, "Lace", _polys([oval(x, y, s * 0.0085, None, 0, 14)]), ink)
        kind = fills[i % 7]
        back = {"plain": ink, "frame": bg}.get(kind, lace)
        put(inner, back, 0.9)
        z = s * 0.1
        x0, y0 = cx - s, cy - s
        F = []
        if kind == "check":
            for a in range(21):
                for b in range(21):
                    if (a + b) % 2:
                        F.append([(x0 + a * z, y0 + b * z), (x0 + a * z + z, y0 + b * z), (x0 + a * z + z, y0 + b * z + z), (x0 + a * z, y0 + b * z + z)])
        elif kind == "stripes":
            F = [[(x0 + a * z * 1.1, y0), (x0 + a * z * 1.1 + z * 0.5, y0), (x0 + a * z * 1.1 + z * 0.5, y0 + 2 * s), (x0 + a * z * 1.1, y0 + 2 * s)] for a in range(20)]
        elif kind == "dots":
            F = [oval(x0 + (a + 0.5 * (b % 2)) * z * 1.5, y0 + b * z * 1.3, z * 0.27, None, 0, 24) for a in range(15) for b in range(17)]
        elif kind == "hearts":
            F = [heart(x0 + (a + 0.5 * (b % 2)) * z * 2.0, y0 + b * z * 1.7, z * 0.46) for a in range(12) for b in range(13)]
        elif kind == "cross":                                                 # gingham: two weights of crossing bands
            for a in range(12):
                F.append([(x0 + a * z * 1.8, y0), (x0 + a * z * 1.8 + z * 0.9, y0), (x0 + a * z * 1.8 + z * 0.9, y0 + 2 * s), (x0 + a * z * 1.8, y0 + 2 * s)])
            _put(doc, "Lace", _clip(_polys(F), inner, AND), mix(lace, ink, 0.4))
            G2 = _polys([[(x0, y0 + a * z * 1.8), (x0 + 2 * s, y0 + a * z * 1.8), (x0 + 2 * s, y0 + a * z * 1.8 + z * 0.9), (x0, y0 + a * z * 1.8 + z * 0.9)] for a in range(12)])
            _put(doc, "Lace", _clip(G2, inner, AND), mix(lace, ink, 0.4))
            _put(doc, "Lace", _clip(_clip(_polys(F), G2, AND), inner, AND), ink)
            F = []
        elif kind == "plain":
            c = small(0.8)
            if c:
                doc.add("Lace", Shape(evenodd=True, path=_to_path(c), stroke=lace, width=T.w * 1.2))
        if F:
            _put(doc, "Lace", _clip(_union(_polys(F)), inner, AND), ink)
        doc.add("Lace", Shape(evenodd=True, path=_to_path(inner), stroke=ink, width=T.w))
        if rng.random() < 0.6:
            T.L = []
            _bow(T, 0, -0.36 * k if n > 1 else -0.36, 0.17, soft if kind != "plain" else lace, ink)
            T.out(doc, None, "Bows")
    title = "Lace Heart Frames Set, Scalloped Doily Hearts With Bows, Gingham, Stripes And Dots, Romantic Coquette Valentine Elements"
    return doc, _info("lace_hearts", "Lace Heart Frames", title, ["Coquette Lace Hearts", "Doily Heart Set", "Scalloped Heart Frames"], "Hearts with lace rims, bows and small patterns.", ["lace", "heart", "doily", "coquette", "valentine", "bow", "scalloped", "romantic", "gingham", "frame"], [ink, soft, lace], bg)


# ---------------------------------------------------------------- a knight's things
KNIGHT = [("#EDE6D8", "#2A2230", {"steel": "#C3CAD8", "gold": "#E8B83A", "red": "#C2333F", "blue": "#3A55B8", "green": "#4F8F52", "wood": "#9A6238", "paper": "#F7EBCB", "stone": "#A9A5B8"}), ("#2B2A33", "#121118", {"steel": "#F1EFF6", "gold": "#F1EFF6", "red": "#F1EFF6", "blue": "#F1EFF6", "green": "#F1EFF6", "wood": "#F1EFF6", "paper": "#F1EFF6", "stone": "#F1EFF6"}),
          ("#22314F", "#0E1526", {"steel": "#C9D6EA", "gold": "#F2C24A", "red": "#E2564F", "blue": "#4F86E0", "green": "#5FB07A", "wood": "#B47A4A", "paper": "#FBEFD0", "stone": "#B4BACB"}), ("#F6D7B8", "#3A1F1A", {"steel": "#D9D4CC", "gold": "#E6A32E", "red": "#B5362F", "blue": "#2F6A78", "green": "#6A8A3F", "wood": "#8A5230", "paper": "#FFF3DA", "stone": "#B8A89A"})]


def _knight(kind, T, C, ink):
    dk = lambda c: mix(C[c], ink, 0.3)
    P = lambda R, c, lift=(0.05, 0.05), w=1.0: T.part(R, C[c], dk(c), lift, w)
    L = T.line
    if kind == "sword":
        P([(-0.1, 0.42), (-0.1, -0.78), (0, -1.0), (0.1, -0.78), (0.1, 0.42)], "steel", (0.09, 0))
        L([(0, 0.4), (0, -0.74)], 0.7)
        P(curve([(-0.42, 0.4), (0, 0.44), (0.42, 0.4), (0.47, 0.5), (0.4, 0.55), (0, 0.55), (-0.4, 0.55), (-0.47, 0.5)]), "gold", (0, 0.05))
        P([(-0.07, 0.55), (0.07, 0.55), (0.06, 0.86), (-0.06, 0.86)], "wood", (0.05, 0))
        for y in (0.62, 0.69, 0.76):
            L([(-0.065, y + 0.03), (0.065, y - 0.02)], 0.7)
        P(oval(0, 0.93, 0.1), "gold")
        P(oval(0, 0.48, 0.05), "red", (0.02, 0.02), 0.7)
    elif kind == "shield":
        ring = curve([(0, -0.8), (0.36, -0.72), (0.68, -0.8), (0.7, -0.2), (0.48, 0.4), (0, 0.88), (-0.48, 0.4), (-0.7, -0.2), (-0.68, -0.8), (-0.36, -0.72)])
        O = P(ring, "gold", (0.06, 0.06))
        I = _off(O, -T.s * 0.09)
        T._add(I, C["blue"])
        x, y = T.x, T.y
        big = T.s * 2
        q = _polys([[(x, y - big), (x + big, y - big), (x + big, y - T.s * 0.1), (x, y - T.s * 0.1)], [(x - big, y - T.s * 0.1), (x, y - T.s * 0.1), (x, y + big), (x - big, y + big)]])
        T._add(_clip(q, I, AND), C["red"], rim=False)
        T._add(I, None, T.ink, T.w)
        T.part([(0.12 * math.cos(a) * (1 if i % 2 else 2.6), -0.1 + 0.12 * math.sin(a) * (1 if i % 2 else 2.6)) for i, a in enumerate(TAU * j / 16 for j in range(16))], C["gold"], dk("gold"), (0.03, 0.03), 0.8)
        for a in range(8):
            z = [(0.0, -0.72), (0.6, -0.7), (0.62, -0.2), (0.42, 0.36), (0, 0.8), (-0.42, 0.36), (-0.62, -0.2), (-0.6, -0.7)][a]
            T.flat(oval(*z, 0.026), T.ink)
    elif kind == "helmet":
        P(curve([(0.1, -0.8), (0.3, -1.0), (0.72, -0.86), (0.9, -0.3), (0.84, 0.26), (0.66, -0.1), (0.46, -0.44)]), "red", (0.05, 0.05))
        L(curve([(0.24, -0.82), (0.6, -0.6), (0.78, -0.1)], False), 0.7)
        L(curve([(0.34, -0.88), (0.72, -0.6), (0.84, -0.1)], False), 0.7)
        P(curve([(-0.5, 0.1), (-0.56, -0.4), (-0.2, -0.82), (0.3, -0.76), (0.56, -0.3), (0.52, 0.3), (0.62, 0.8), (-0.3, 0.8), (-0.44, 0.5)]), "steel", (0.12, 0.04))
        P(curve([(-0.86, -0.02), (-0.5, -0.42), (0.1, -0.44), (0.24, -0.12), (0.12, 0.28), (-0.5, 0.34)]), "steel", (0.03, 0.09))
        T.flat([(-0.62, -0.2), (0.04, -0.24), (0.04, -0.15), (-0.66, -0.1)], T.ink)
        for i in range(5):
            L([(-0.52 + i * 0.1, 0.05), (-0.5 + i * 0.1, 0.2)], 1.0)
        P(oval(0.24, -0.16, 0.085), "gold", (0.03, 0.03), 0.8)
        P(curve([(-0.42, 0.62), (0.1, 0.7), (0.68, 0.62), (0.74, 0.82), (0.1, 0.92), (-0.46, 0.82)]), "gold", (0, 0.05))
    elif kind == "crown":
        P([(-0.72, 0.42), (-0.84, -0.36), (-0.42, 0.0), (0, -0.62), (0.42, 0.0), (0.84, -0.36), (0.72, 0.42)], "gold", (0.08, 0.02))
        for x, y in ((-0.84, -0.42), (0, -0.7), (0.84, -0.42)):
            P(oval(x, y, 0.1), "red", (0.03, 0.03))
        P(curve([(-0.76, 0.36), (0, 0.44), (0.76, 0.36), (0.76, 0.6), (0, 0.7), (-0.76, 0.6)]), "gold", (0, 0.06))
        for x, y, c in ((-0.48, 0.52, "blue"), (0, 0.57, "red"), (0.48, 0.52, "blue")):
            P([(x - 0.1, y), (x, y - 0.075), (x + 0.1, y), (x, y + 0.075)], c, (0.03, 0.02), 0.8)
        T.flat([(0, -0.3), (0.1, -0.05), (0, 0.14), (-0.1, -0.05)], dk("gold"))
    elif kind == "banner":
        P([(-0.6, -0.92), (-0.5, -0.92), (-0.5, 1.0), (-0.6, 1.0)], "wood", (0.05, 0))
        P([(-0.55, -1.12), (-0.44, -0.92), (-0.66, -0.92)], "gold")
        P(curve([(-0.5, -0.8), (0.0, -0.92), (0.4, -0.7), (0.84, -0.8)], False) + [(0.6, -0.44), (0.84, -0.06)] + curve([(0.84, -0.06), (0.4, 0.04), (0.0, -0.18), (-0.5, -0.06)], False), "blue", (0.02, 0.1))
        for q in (0.0, 0.4):
            L([(q, -0.84 + q * 0.3), (q, -0.2 + q * 0.4)], 0.6)
        P([(-0.08 + 0.085 * math.sin(math.pi * i / 5) * (2.3 if i % 2 == 0 else 1), -0.5 - 0.085 * math.cos(math.pi * i / 5) * (2.3 if i % 2 == 0 else 1)) for i in range(10)], "gold", (0.02, 0.02), 0.8)
    elif kind == "chalice":
        P(curve([(-0.5, 0.92), (-0.2, 0.78), (-0.09, 0.5), (0.09, 0.5), (0.2, 0.78), (0.5, 0.92), (0, 1.0)]), "gold", (0.07, 0.04))
        P(oval(0, 0.42, 0.17, 0.1), "red", (0.04, 0.03))
        P(curve([(-0.52, -0.62), (-0.52, -0.1), (-0.3, 0.26), (0, 0.36), (0.3, 0.26), (0.52, -0.1), (0.52, -0.62)]), "gold", (0.12, 0.04))
        P(oval(0, -0.62, 0.52, 0.14), "gold", (0, 0))
        T.flat(oval(0, -0.6, 0.42, 0.085), C["red"])
        for x in (-0.3, 0, 0.3):
            P([(x - 0.075, -0.1), (x, -0.2), (x + 0.075, -0.1), (x, 0.0)], "blue" if x else "green", (0.02, 0.02), 0.8)
    elif kind == "candle":
        P(curve([(-0.56, 0.86), (-0.2, 0.74), (-0.08, 0.5), (0.08, 0.5), (0.2, 0.74), (0.56, 0.86), (0, 0.98)]), "gold", (0.07, 0.04))
        P(curve([(-0.38, 0.4), (0.38, 0.4), (0.26, 0.54), (-0.26, 0.54)]), "gold", (0.05, 0.03))
        P(curve([(-0.17, 0.42), (-0.17, -0.3), (-0.1, -0.36), (0.1, -0.34), (0.17, -0.28), (0.17, 0.42)]), "paper", (0.08, 0))
        P(curve([(-0.17, -0.26), (-0.06, -0.24), (-0.05, 0.02), (-0.12, 0.1), (-0.18, 0.0)]), "paper", (0.02, 0.02), 0.8)
        L([(0, -0.36), (0.0, -0.48)], 1.0)
        P(curve([(0, -1.0), (0.13, -0.72), (0.1, -0.5), (0, -0.44), (-0.1, -0.5), (-0.13, -0.68)]), "gold", (0, 0))
        T.flat(curve([(0, -0.78), (0.055, -0.62), (0, -0.5), (-0.055, -0.62)]), C["paper"])
    elif kind == "key":
        O = _polys([[T.at(q) for q in oval(0, -0.62, 0.34)]])
        ring = _union(_polys([[T.at(q) for q in oval(0.23 * math.cos(a), -0.62 + 0.23 * math.sin(a), 0.2)] for a in (-math.pi / 2, math.pi / 6, math.pi * 5 / 6)]))
        hole = _union(_polys([[T.at(q) for q in oval(0.23 * math.cos(a), -0.62 + 0.23 * math.sin(a), 0.095)] for a in (-math.pi / 2, math.pi / 6, math.pi * 5 / 6)]))
        del O
        P([(-0.07, -0.3), (0.07, -0.3), (0.07, 0.94), (-0.07, 0.94)], "gold", (0.06, 0))
        P([(0.05, 0.5), (0.36, 0.5), (0.36, 0.62), (0.24, 0.62), (0.24, 0.7), (0.4, 0.7), (0.4, 0.84), (0.05, 0.84)], "gold", (0, 0.04))
        P(curve([(-0.13, -0.32), (0.13, -0.32), (0.13, -0.2), (-0.13, -0.2)]), "gold", (0, 0.03))
        R = _clip(ring, hole, SUB)
        T._add(R, C["gold"], T.ink, T.w)
    elif kind == "scroll":
        P([(-0.5, -0.66), (0.5, -0.66), (0.5, 0.66), (-0.5, 0.66)], "paper", (0.07, 0))
        for i in range(6):
            L([(-0.36, -0.4 + i * 0.13), (0.36 - (0.2 if i == 5 else 0.06 * (i % 3)), -0.4 + i * 0.13)], 0.8)
        for y in (-0.74, 0.74):
            P(curve([(-0.62, y - 0.11), (0.62, y - 0.11), (0.68, y), (0.62, y + 0.11), (-0.62, y + 0.11), (-0.68, y)]), "paper", (0.02, 0.07))
            for q in (-1, 1):
                P(oval(q * 0.76, y, 0.09, 0.12), "wood", (0.03, 0.03))
        P(oval(0.24, 0.48, 0.15), "red", (0.04, 0.04))
        L(oval(0.24, 0.48, 0.085) + [oval(0.24, 0.48, 0.085)[0]], 0.6)
    elif kind == "castle":
        P([(-0.44, 0.9), (-0.44, -0.1), (0.44, -0.1), (0.44, 0.9)], "stone", (0.1, 0))
        for x in (-0.4, -0.18, 0.04, 0.26):
            P([(x, -0.1), (x, -0.24), (x + 0.14, -0.24), (x + 0.14, -0.1)], "stone", (0.03, 0))
        for q in (-1, 1):
            P([(q * 0.62 - 0.22, 0.9), (q * 0.62 - 0.22, -0.34), (q * 0.62 + 0.22, -0.34), (q * 0.62 + 0.22, 0.9)], "stone", (0.12, 0))
            P([(q * 0.62 - 0.3, -0.34), (q * 0.62, -0.96), (q * 0.62 + 0.3, -0.34)], "red" if q < 0 else "blue", (0.12, 0))
            T.flat(curve([(q * 0.62 - 0.05, 0.14), (q * 0.62 - 0.05, -0.06), (q * 0.62, -0.13), (q * 0.62 + 0.05, -0.06), (q * 0.62 + 0.05, 0.14)], True, 4), T.ink)
            for x, y in ((-0.12, 0.36), (0.06, 0.5), (-0.08, 0.68)):
                L([(q * 0.62 + x, y), (q * 0.62 + x + 0.1, y)], 0.7)
        P(_arch(0, 0.9, 0.44, 0.66, 1.0)[0], "wood", (0.05, 0.03))
        for x in (-0.1, 0, 0.1):
            L([(x, 0.9), (x, 0.36 + abs(x))], 0.6)
        L([(0, -0.24), (0, -0.7)], 1.2)
        P([(0, -0.72), (0.3, -0.6), (0, -0.48)], "gold", (0, 0.03))
    elif kind == "axe":
        P([(-0.06, -0.9), (0.06, -0.9), (0.06, 1.0), (-0.06, 1.0)], "wood", (0.05, 0))
        for q in (-1, 1):
            P(curve([(q * 0.06, -0.62), (q * 0.34, -0.66), (q * 0.66, -0.92), (q * 0.78, -0.46), (q * 0.66, 0.0), (q * 0.34, -0.24), (q * 0.06, -0.28)]), "steel", (0.04, 0.09))
            L(curve([(q * 0.62, -0.8), (q * 0.7, -0.46), (q * 0.62, -0.12)], False), 0.7)
        P([(-0.12, -0.7), (0.12, -0.7), (0.12, -0.2), (-0.12, -0.2)], "gold", (0.05, 0))
        P(curve([(0, -1.14), (0.1, -0.94), (0, -0.84), (-0.1, -0.94)]), "steel", (0.04, 0.03))
        for y in (0.6, 0.7, 0.8):
            L([(-0.06, y), (0.06, y - 0.05)], 0.8)
    elif kind == "arrows":
        for a in (-0.42, 0.0, 0.42):
            c, s = math.cos(a), math.sin(a)
            r = lambda x, y, c=c, s=s: (x * c - y * s, x * s + y * c)
            T.part([r(-0.028, -0.8), r(0.028, -0.8), r(0.028, 0.9), r(-0.028, 0.9)], C["wood"], None, w=0.8)
            T.part([r(0, -1.08), r(0.12, -0.78), r(0, -0.84), r(-0.12, -0.78)], C["steel"], dk("steel"), (0.04, 0))
            for q in (-1, 1):
                T.part([r(q * 0.028, 0.5), r(q * 0.15, 0.62), r(q * 0.15, 0.96), r(q * 0.028, 0.84)], C["red" if a else "blue"], dk("red" if a else "blue"), (0.03, 0.04), 0.8)
        P(curve([(-0.2, 0.06), (0.2, 0.06), (0.18, 0.2), (-0.18, 0.2)]), "gold", (0, 0.04))
    elif kind == "rose":
        L(curve([(0.02, 1.0), (-0.06, 0.6), (0.03, 0.1)], False), 3.4, C["green"] if C["green"] != C["steel"] else T.ink)
        for q, y in ((1, 0.62), (-1, 0.42)):
            P(curve([(0, y + 0.1), (q * 0.24, y - 0.12), (q * 0.54, y - 0.1), (q * 0.36, y + 0.12)]), "green", (0.03, 0.05))
            L([(q * 0.04, y + 0.07), (q * 0.42, y - 0.06)], 0.6)
        for q in (-1, 1):
            P(curve([(0, 0.04), (q * 0.44, -0.02), (q * 0.58, -0.44), (q * 0.36, -0.7), (0, -0.3)]), "red", (0.04, 0.08))
        P(curve([(-0.34, -0.66), (0, -0.86), (0.34, -0.66), (0.36, -0.26), (0, 0.06), (-0.36, -0.26)]), "red", (0.07, 0.07))
        L(curve([(-0.32, -0.6), (0, -0.4), (0.32, -0.6)], False), 0.9)
        L(curve([(0.02, -0.42), (0.16, -0.56), (0.02, -0.7), (-0.14, -0.58), (-0.02, -0.5), (0.06, -0.58)], False), 0.9)
        for q in (-1, 1):
            P(curve([(0, 0.04), (q * 0.2, 0.0), (q * 0.4, 0.1), (q * 0.14, 0.14)]), "green", (0, 0.02), 0.8)
    else:                                                                     # a book
        P(curve([(-0.92, -0.46), (-0.9, 0.52), (0, 0.66), (0.9, 0.52), (0.92, -0.46), (0, -0.32)], True, 5), "wood", (0, 0.07))
        for q in (-1, 1):
            P(curve([(0, -0.38), (q * 0.36, -0.58), (q * 0.82, -0.5)], False) + curve([(q * 0.82, 0.4), (q * 0.36, 0.34), (0, 0.54)], False), "paper", (0.03, 0.05))
            for i in range(5):
                L(curve([(q * 0.14, -0.28 + i * 0.13), (q * 0.4, -0.38 + i * 0.13), (q * 0.7, -0.34 + i * 0.13)], False), 0.7)
        T.flat([(-0.68, -0.4), (-0.46, -0.44), (-0.46, -0.2), (-0.68, -0.18)], C["red"])
        P([(0.3, 0.2), (0.4, 0.2), (0.4, 0.86), (0.35, 0.78), (0.3, 0.86)], "blue", (0.03, 0), 0.8)


KN = {"sword": "Sword", "shield": "Shield", "helmet": "Helmet", "crown": "Crown", "banner": "Banner", "chalice": "Chalice", "candle": "Candle", "key": "Key", "scroll": "Scroll", "castle": "Castle", "axe": "Battle Axe", "arrows": "Arrows", "rose": "Rose", "book": "Book"}


def medieval_set(rng, W, H, pal=None):
    bg, ink, C = _colors(rng, KNIGHT)
    doc = Doc(W, H, bg)
    n = rng.choice([6, 8, 12, 12]) if max(W, H) > min(W, H) * 1.2 else rng.choice([4, 9, 9, 12])
    K = ["sword", "shield"] + rng.sample([k for k in KN if k not in ("sword", "shield")], 12)
    K = rng.sample(K[:n], n)
    rim = rng.choice([None, ("#FFFFFF", mix(bg, "#000000", 0.25))])
    if luminance(bg) < 0.2 and rim is None:
        rim = (bg, bg) if luminance(ink) > 0.02 else ("#FFFFFF", mix(bg, "#000000", 0.4))
    m = min(W, H)
    for (x, y, w, h), k in zip(_grid(n, W, H), K):
        s = min(w / 2.35, h / 2.5)
        T = Toon(x, y, s, ink, tilt={"sword": 0.5, "axe": -0.4, "key": 0.45}.get(k, 0.0) * rng.choice([-1, 1]))
        T.w = s * 0.028
        _knight(k, T, C, ink)
        T.out(doc, rim, "Things")
        r = m * 0.009                                                         # small stars between
        a = (x + w / 2, y + h / 2)
        if a[0] < W * 0.97 and a[1] < H * 0.97:
            _put(doc, "Stars", _polys([[(a[0] + r * (2.2 if i % 2 == 0 else 0.55) * math.cos(TAU * i / 8), a[1] + r * (2.2 if i % 2 == 0 else 0.55) * math.sin(TAU * i / 8)) for i in range(8)]]), C["gold"])
    title = f"Medieval Fantasy Set With {KN[K[0]]}, {KN[K[1]]}, {KN[K[2]]} And {KN[K[3]]}, Knight And Castle Icons, Fairy Tale Kingdom Stickers"
    return doc, _info("medieval_set", "Medieval Fantasy Set", title, ["Knight And Castle Stickers", "Fairy Tale Kingdom Icons", "Medieval Weapons And Crowns"], "Everything a knight leaves lying around.", ["medieval", "knight", "sword", "shield", "castle", "crown", "fantasy", "kingdom", "fairy tale", "sticker"], [C["gold"], C["red"], C["blue"]], bg)


# ---------------------------------------------------------------- words and arrows
CHROME = ["#FFFFFF", "#8A8A92", "#101014", "#E8E8EE", "#FFFFFF", "#55555E", "#0A0A0C", "#C8C8D0", "#FFFFFF", "#3A3A42", "#B8B8C0"]
SIGNAL = [("#000000", "#FFFFFF", "#F000C8", CHROME), ("#0A0A0A", "#FFFFFF", "#2BFF3A", CHROME), ("#0A0AE6", "#FFFFFF", "#FF5A00", ["#FFFFFF", "#8AA0FF", "#0A0A5A", "#D8E0FF", "#FFFFFF", "#3A4AE0", "#05053A", "#C8D2FF"]), ("#F2F0EA", "#0A0A0A", "#F0140A", ["#0A0A0A", "#8A8A8A", "#F2F0EA", "#3A3A3A", "#0A0A0A", "#C8C8C4", "#F2F0EA", "#1A1A1A"]),
          ("#D90F1F", "#FFFFFF", "#0A0A0A", ["#FFFFFF", "#FF9AA0", "#5A0008", "#FFE0E0", "#FFFFFF", "#B00010", "#3A0004", "#FFC8C8"])]
SPELL = [["SIGNAL", "NOISE", "PATIENCE", "REWARD"], ["SLEEP", "DREAM", "REMEMBER", "REPEAT"], ["LISTEN", "ANSWER", "BELIEVE", "BEGIN"], ["ORDER", "CHAOS", "BALANCE", "AGAIN"], ["WATER", "MEMORY", "GRAVITY", "HOME"], ["LOOK", "THINK", "FORGIVE", "MOVE ON"], ["TODAY", "FOREVER", "TOMORROW", "MAYBE"], ["TRUTH", "BEAUTY", "PARKING", "PEACE"], ["HOPE", "PANIC", "LUNCH", "WISDOM"]]


def word_arrows(rng, W, H, pal=None):
    import unicodedata
    from . import params
    bg, fg, hot, chrome = _colors(rng, SIGNAL)
    doc = Doc(W, H, bg)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    w = "".join(c for c in unicodedata.normalize("NFKD", params.get().word or "").upper() if c.isascii() and (c.isalnum() or c in " &!?"))[:44].split()
    if w:
        while len(w) > 5:                                                     # the two shortest neighbours go on one line
            i = min(range(len(w) - 1), key=lambda i: len(w[i]) + len(w[i + 1]))
            w[i:i + 2] = [w[i] + " " + w[i + 1]]
        words = w if len(w) > 2 else (w * 4)[:4]
    else:
        words = ch(SPELL)
    n = len(words)
    F = "montserrat_bold"
    mg = m * 0.055
    rh = (H - 2 * mg) / n
    longest = max(_measure(t, F, 56) for t in words) / 1000
    portrait = H > W * 1.15
    h = min(rh * (0.52 if portrait else 0.72), (W - 2 * mg) * (0.94 if portrait else 0.66) / longest)
    t = h * 0.3                                                               # thickness of an arrow
    letters, arrows = [], []

    def arrow(P):
        """Along the corners P, with a head at the end."""
        a, b = P[-2], P[-1]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
        hl = min(t * 1.5, d * 0.6)
        e = (b[0] - u[0] * hl, b[1] - u[1] * hl)
        R = []
        L = P[:-1] + [e]
        for p, q in zip(L, L[1:]):
            k = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
            z = ((q[0] - p[0]) / k, (q[1] - p[1]) / k)
            last = q == e
            p2, q2 = (p[0] - z[0] * (t / 2 if p != L[0] else 0), p[1] - z[1] * (t / 2 if p != L[0] else 0)), q if last else (q[0] + z[0] * t / 2, q[1] + z[1] * t / 2)
            R.append([(p2[0] - z[1] * t / 2, p2[1] + z[0] * t / 2), (q2[0] - z[1] * t / 2, q2[1] + z[0] * t / 2), (q2[0] + z[1] * t / 2, q2[1] - z[0] * t / 2), (p2[0] + z[1] * t / 2, p2[1] - z[0] * t / 2)])
        R.append([(e[0] - u[1] * t * 1.05, e[1] + u[0] * t * 1.05), b, (e[0] + u[1] * t * 1.05, e[1] - u[0] * t * 1.05)])
        arrows.append((_union(_polys(R)), L[0], b))
    side = ch([0, 1])
    for i, s in enumerate(words):
        ww = min(_measure(s, F, 56) / 1000 * h, W - 2 * mg)
        y = mg + rh * i + (rh - h) * (0.5 if not portrait else 0.18)
        right = (i + side) % 2 == 1
        x = W - mg - ww if right else mg
        letters += _word(s, F, x, y, x + ww, y + h, 56)[0]
        free = (W - mg - (x + ww)) if not right else x - mg
        yc = y + h / 2
        if portrait or free < h * 1.3:
            if i < n - 1:                                                     # no room beside it: go down between the rows
                y2 = mg + rh * (i + 1) + (rh - h) * 0.18
                yy = (y + h + y2) / 2
                a, b = (mg, W - mg) if not right else (W - mg, mg)
                if y2 - y - h > t * 2.3:
                    arrow([(a + (b - a) * 0.12, yy), (a + (b - a) * 0.86, yy)])
            continue
        g = h * 0.24
        if i < n - 1:
            y2 = yc + rh
            if not right:                                                     # out of the word, round the corner and down
                if (i + side) % 4 < 2 and free > h * 2.2:
                    arrow([(x + ww + g, yc), (W - mg - t, yc), (W - mg - t, y2 - h / 2 - g * 0.6)])
                else:
                    arrow([(x + ww + g, yc), (W - mg, yc)])
            elif free > h * 2.2 and (i + side) % 4 < 2:
                arrow([(x - g, yc), (mg + t, yc), (mg + t, y2 - h / 2 - g * 0.6)])
            else:
                arrow([(x - g, yc), (mg, yc)])
        else:
            arrow([(W - mg if not right else mg, yc), (x + ww + g if not right else x - g, yc)])
    letters = _union(letters)
    # ---- discs, tied together by thin lines
    D = []
    for i in range(rng.randint(6, 9)):
        for _ in range(60):
            r = m * (v(0.09, 0.15) if i < 2 else v(0.02, 0.06))
            x, y = W * v(-0.01, 1.01), H * v(0.0, 1.0)
            if all(math.hypot(x - a, y - b) > r + c + m * 0.05 for a, b, c in D) and (i > 3 or _clip(_polys([_ell(x, y, r, r)]), letters, AND)):
                D.append((x, y, r))
                break
    lines = []
    for i, (x, y, r) in enumerate(D):
        for j in rng.sample(range(len(D)), min(3, len(D))):
            if j != i:
                a, b = D[j][:2]
                d = math.hypot(a - x, b - y) or 1
                k = 3 * max(W, H) / d if rng.random() < 0.5 else 1.0          # half of them run off the page
                lines.append([(x, y), (x + (a - x) * k, y + (b - y) * k)])
    for A, a, b in arrows:
        P = _clip(A, page, AND)
        _put(doc, "Arrows", _off(P, m * 0.006), bg)
        _fade(doc, "Arrows", P, a, b, chrome, m * 0.004)
    q = m * 0.0011
    LN = []
    for (a, b), (c, d) in lines:
        k = math.hypot(c - a, d - b) or 1
        LN.append([(a - (d - b) / k * q, b + (c - a) / k * q), (c - (d - b) / k * q, d + (c - a) / k * q), (c + (d - b) / k * q, d - (c - a) / k * q), (a + (d - b) / k * q, b - (c - a) / k * q)])
    LN = _clip(_union(_polys(LN)), page, AND) if LN else []
    _put(doc, "Lines", LN, mix(fg, bg, 0.35))
    _put(doc, "Words", letters, fg)
    disc = _clip(_union(_polys([_ell(x, y, r, r, n=120) for x, y, r in D])), page, AND)
    _put(doc, "Discs", disc, fg)
    _put(doc, "Discs", _clip(disc, letters, AND), hot)
    _put(doc, "Lines", _clip(LN, letters, AND), mix(hot, bg, 0.1))
    seal(doc, W, H)
    title = f"{words[0].title()} And {words[1].title()} Typography Poster With Chrome Arrows, White Discs And Network Lines, Retro Nineties Broadcast Graphic"
    return doc, _out("word_arrows", "Words And Chrome Arrows", title, ["Chrome Arrow Typography", "Nineties Broadcast Poster", "Bold Word Diagram"], "Big words joined by chrome arrows, discs and thin lines.", ["typography", "arrows", "chrome", "words", "poster", "nineties", "broadcast", "network", "bold", "diagram"], [hot, fg], bg)


# ---------------------------------------------------------------- space, two thousand
Y2K = [("#0A0C08", "#5AFF1E", "#FF3C8C", "#E6FF50", "#3A5A28"), ("#0A0620", "#B45AFF", "#28E6FF", "#FFFFFF", "#3C2A78"), ("#F5D7F5", "#141414", "#FF46B4", "#5A5AF0", "#D2A0DC"), ("#0A1428", "#FF7814", "#28C8FF", "#FFF078", "#1E4678"), ("#E6FF3C", "#0A0A0A", "#FF2D55", "#3C3CF0", "#B4C828"), ("#141414", "#F5F5F5", "#C8C8D2", "#FF3C28", "#46464F")]


def y2k_space(rng, W, H, pal=None):
    bg, A, B, C, grid = _colors(rng, Y2K)
    doc = Doc(W, H, bg)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    put = lambda P, c, L="Space": _put(doc, L, _clip(P, page, AND), c)

    def thin(pts, w, c, L="Lines"):
        doc.add(L, Shape(polygon(pts, closed=False), stroke=c, width=w, cap="round", join="round"))
    # ---- bent sheets of grid
    for q in range(2):
        cx, cy, a = W * v(0.2, 0.8), H * (0.3 + 0.45 * q), v(-0.4, 0.4)
        f1, f2, p1, p2 = v(1.6, 2.8), v(1.4, 2.6), v(0, 6), v(0, 6)
        L, S = max(W, H) * 0.75, m * 0.36

        def at(u, w):
            x, y = u * L, w * S + m * 0.12 * math.sin(f1 * u * 2 + p1) + m * 0.07 * math.sin(f2 * w * 2 + u * 3 + p2)
            y *= 1 + 0.5 * math.sin(u * 2 + p2)
            return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)
        c = mix(grid, bg, 0.1 + 0.25 * (1 - q))
        for i in range(17):
            thin([at(-1 + 2 * k / 90, -1 + 2 * i / 16) for k in range(91)], m * 0.0016, c)
        for i in range(40):
            thin([at(-1 + 2 * i / 39, -1 + 2 * k / 40) for k in range(41)], m * 0.0016, c)
    spots = []

    def place(r, k=1.0, tries=70):
        for _ in range(tries):
            x, y = W * v(0.06, 0.94), H * v(0.08, 0.92)
            if all(math.hypot(x - a, y - b) > (r + c) * k for a, b, c in spots):
                spots.append((x, y, r))
                return x, y
        return None

    def dots(cx, cy, R, tone, c, cell, tilt=0.6):
        """Tone in round dots, on a turned grid."""
        out = []
        n = int(R * 1.5 / cell) + 2
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                x, y = (i * math.cos(tilt) - j * math.sin(tilt)) * cell, (i * math.sin(tilt) + j * math.cos(tilt)) * cell
                t = tone(x / R, y / R)
                if t > 0.05:
                    r = cell * 0.62 * math.sqrt(min(1.0, t))
                    out.append(_ell(cx + x, cy + y, r, r, n=14))
        if out:
            put(_union(_polys(out)), c, "Dots")

    def star(x, y, r, n, a, long, c, c2):
        """A star blown out in one direction, with a soft light in it."""
        P = []
        for i in range(2 * n):
            t = a + math.pi * i / n
            q = r * (1 + long * max(0, math.cos(t - a)) ** 3) if i % 2 == 0 else r * 0.34
            P.append((x + q * math.cos(t), y + q * math.sin(t)))
        R = []
        for i in range(2 * n):                                                # hollow sides
            p, q = P[i], P[(i + 1) % (2 * n)]
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            k = 0.1
            z = (mx + (x - mx) * k, my + (y - my) * k)
            R += [((1 - s) ** 2 * p[0] + 2 * s * (1 - s) * z[0] + s * s * q[0], (1 - s) ** 2 * p[1] + 2 * s * (1 - s) * z[1] + s * s * q[1]) for s in (k_ / 8 for k_ in range(8))]
        S = _clip(_polys([R]), page, AND)
        if not S:
            return
        put(_off(S, m * 0.008), bg, "Stars")
        _put(doc, "Stars", S, c)
        n2 = 26
        for i in range(n2):
            q = r * 0.85 * (1 - i / n2)
            _put(doc, "Stars", _clip(_polys([_ell(x, y, q, q, n=60)]), S, AND), blend([c, c2], (i + 1) / n2))
    light = lambda x, y: 0.0 if x * x + y * y > 1 else max(0.0, 0.16 + 0.95 * (0.62 * x + 0.5 * y + 0.35 * (1 - math.sqrt(max(0, 1 - x * x - y * y)))))
    dark = luminance(bg) < 0.3
    lit = (lambda x, y: 0.0 if x * x + y * y > 1 else max(0.05, min(1.0, -0.5 * x - 0.55 * y + 0.66 * math.sqrt(max(0, 1 - x * x - y * y))))) if dark else light
    cell = m / ch([62, 74])
    for i in range(2):                                                        # planets with a ring
        R = m * (0.23 if i == 0 else 0.13)
        p = place(R * 1.15)
        if not p:
            continue
        x, y = p
        put(_polys([_ell(x, y, R * 1.02, R * 1.02)]), bg, "Dots")
        dots(x, y, R, lit, B if i == 0 else C, cell)
        a = v(-0.5, -0.2)
        for k, w in ((1.62, 0.075), (1.42, 0.03)):
            E = [(R * k * math.cos(t), R * k * 0.27 * math.sin(t)) for t in (TAU * j / 140 for j in range(140))]
            E2 = [(px * (1 - w * 1.1), py * (1 - w * 1.1)) for px, py in E]
            tr = lambda q: (x + q[0] * math.cos(a) - q[1] * math.sin(a), y + q[0] * math.sin(a) + q[1] * math.cos(a))
            ring = _polys([[tr(q) for q in E], None, [tr(q) for q in E2]])
            back = _polys([[tr(q) for q in ((-2 * R, -R), (2 * R, -R), (2 * R, 0), (-2 * R, 0))]])
            ball = _polys([_ell(x, y, R * 1.03, R * 1.03)])
            ring = _clip(ring, _clip(ball, back, AND), SUB)                   # the far half runs behind the planet
            put(_off(ring, m * 0.004), bg, "Dots")
            put(ring, B if i == 0 else C, "Dots")
    h = place(m * 0.12)
    if h:                                                                     # a heart in dots
        HP = _polys([heart(h[0], h[1], m * 0.11, v(-0.4, 0.4))])
        G = []
        n = int(m * 0.13 / cell) + 1
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                G.append(_ell(h[0] + (i + 0.5 * (j % 2)) * cell, h[1] + j * cell * 0.87, cell * (0.16 + 0.36 * (j + n) / (2 * n)), cell * (0.16 + 0.36 * (j + n) / (2 * n)), n=14))
        put(_clip(_union(_polys(G)), HP, AND), B, "Dots")
    corner = ch([(0, 0), (W, 0), (0, H), (W, H)])
    dots(*corner, m * 0.6, lambda x, y: max(0.0, 0.9 - 1.05 * math.hypot(x, y)), mix(B, bg, 0.25), cell * 1.3)
    for i in range(3):
        r = m * (0.17, 0.12, 0.08)[i]
        p = place(r, 0.95)
        if p:
            star(*p, r, ch([4, 5, 6]), v(0, TAU), ch([0.0, 0.7, 1.1]), A if i < 2 else C, mix(C if i < 2 else A, "#FFFFFF", 0.55))
    for i in range(4):                                                        # stars in outline, line in line
        r = m * v(0.05, 0.11)
        p = place(r, 1.0)
        if p:
            for k in (1.0, 0.72, 0.46):
                P = []
                for j in range(4):
                    t = TAU * j / 4 - math.pi / 2
                    a, b = (math.cos(t), math.sin(t)), (math.cos(t + math.pi / 2), math.sin(t + math.pi / 2))
                    P += [(p[0] + r * k * ((1 - s) ** 2.4 * a[0] + s ** 2.4 * b[0]) * (1.0 if j % 2 == 0 else 1.0), p[1] + r * k * 1.5 * ((1 - s) ** 2.4 * a[1] + s ** 2.4 * b[1])) for s in (q / 14 for q in range(14))]
                thin(P + P[:1], m * 0.002, C if i % 2 else A, "Signs")
    for i in range(12):                                                       # small signs
        p = place(m * 0.022, 1.25)
        if not p:
            continue
        x, y = p
        k, r, c = i % 4, m * 0.016, (A, B, C)[i % 3]
        if k == 0:
            put(_union(_polys([[(x - r, y - r * 0.3), (x + r, y - r * 0.3), (x + r, y + r * 0.3), (x - r, y + r * 0.3)], [(x - r * 0.3, y - r), (x + r * 0.3, y - r), (x + r * 0.3, y + r), (x - r * 0.3, y + r)]])), c, "Signs")
        elif k == 1:
            put(_union(_polys([bent([(x, y), (x + r * 1.2 * math.cos(t), y + r * 1.2 * math.sin(t))], r * 0.5, r * 0.5)[j] for t in (TAU * q / 6 for q in range(6)) for j in range(19)])), c, "Signs")
        elif k == 2:
            put(_clip(_polys([_ell(x, y, r, r)]), _polys([_ell(x, y, r * 0.55, r * 0.55)]), SUB), c, "Signs")
        else:
            put(_polys([[(x + r * 0.5, y - r * 1.7), (x - r * 0.9, y + r * 0.2), (x - r * 0.05, y + r * 0.2), (x - r * 0.5, y + r * 1.7), (x + r * 0.9, y - r * 0.3), (x + r * 0.05, y - r * 0.3)]]), c, "Signs")
    for x in (m * 0.035, W - m * 0.035):                                      # springs down the sides
        thin([(x + m * 0.013 * math.cos(q * 0.45), H * 0.3 + H * 0.4 * q / 420 + m * 0.012 * math.sin(q * 0.45)) for q in range(421)], m * 0.0016, mix(A, bg, 0.2), "Signs")
    seal(doc, W, H)
    title = "Y2K Space Background With Halftone Planets, Neon Stars And Warped Grids, Retro Futuristic Rave Poster Elements"
    return doc, _out("y2k_space", "Y2K Space", title, ["Y2K Stars And Planets", "Retro Rave Background", "Halftone Planet Poster"], "Dotted planets and blown up stars over bent grids.", ["y2k", "space", "stars", "planets", "halftone", "grid", "rave", "retro", "futuristic", "acid"], [A, B, C], bg)


# ---------------------------------------------------------------- pool
POOL = [["#0A6FC2", "#1490DC", "#28B4F0", "#6FD6FA", "#C8F4FF", "#FFFFFF"], ["#0A7A86", "#12A0A0", "#2FC8BC", "#86E8D6", "#D2FBF0", "#FFFFFF"], ["#1E2F8A", "#2F55C2", "#4F8AE6", "#8FC0F8", "#D8ECFF", "#FFFFFF"], ["#E0508A", "#F078A6", "#FAA0BE", "#FFC8D6", "#FFE8EC", "#FFFFFF"], ["#4A2A8A", "#6E46B8", "#9A6EDC", "#C6A0F2", "#EBD6FF", "#FFFFFF"], ["#0E3A4A", "#14586A", "#1F8092", "#4FB4BE", "#B4E6E4", "#FFFFFF"]]


def pool_light(rng, W, H, pal=None):
    import numpy as np
    from .fantasy import _contours
    C = _colors(rng, POOL)
    doc = Doc(W, H, C[1])
    v, m = rng.uniform, min(W, H)
    nx = int(250 * math.sqrt(W / H))
    ny = max(60, int(nx * H / W))
    ys, xs = np.mgrid[0:ny, 0:nx].astype(float)
    k = v(4.6, 6.2) / min(nx, ny)
    X, Y = xs * k, ys * k * v(1.0, 1.25)
    p = [v(0, 6.28) for _ in range(12)]
    for a, b in ((0.2, 0.8), (0.1, 1.7), (0.045, 3.1)):                       # the water bends the light
        X, Y = X + a * np.sin(Y * b * 1.7 + p[0]) + a * np.sin((X + Y) * b + p[1]), Y + a * np.sin(X * b * 1.6 + p[2]) + a * np.cos((X - Y) * b * 1.2 + p[3])
    f = np.zeros_like(X)
    import random as _r
    q = _r.Random(rng.random())
    for scale, w, amp in ((1.0, 0.075, 1.0), (1.7, 0.09, 0.38)):
        U, V = X * scale, Y * scale
        d1, d2 = np.full_like(U, 9.0), np.full_like(U, 9.0)
        iu, iv = np.floor(U).astype(int), np.floor(V).astype(int)
        lo_u, lo_v = iu.min() - 2, iv.min() - 2
        nu, nv = iu.max() - lo_u + 3, iv.max() - lo_v + 3
        J = np.array([[(q.uniform(0.14, 0.86), q.uniform(0.14, 0.86)) for _ in range(nu)] for _ in range(nv)])
        for du in (-1, 0, 1):
            for dv in (-1, 0, 1):
                a, b = iu + du, iv + dv
                P = J[b - lo_v, a - lo_u]
                d = np.hypot(U - a - P[..., 0], V - b - P[..., 1])
                d2 = np.where(d < d1, d1, np.minimum(d2, d))
                d1 = np.minimum(d1, d)
        f += amp * np.exp(-(d2 - d1) / w) + amp * 0.3 * np.exp(-(d2 - d1) / (w * 4.5))
    slow = 0.13 * np.sin(xs / nx * v(2, 4) + p[4]) * np.cos(ys / ny * v(2, 4) + p[5])
    f = f + slow
    lv = [0.0, 0.07, 0.14, 0.22, 0.31, 0.41, 0.53, 0.67, 0.82, 1.0]
    ramp = [blend(C, 0.12 + 0.88 * (i + 1) / len(lv)) for i in range(len(lv))]
    doc.background = blend(C, 0.05)
    g = np.full((ny + 2, nx + 2), -9.0)
    g[1:-1, 1:-1] = f
    G = g.tolist()
    sx, sy = W / (nx - 1), H / (ny - 1)
    page = _page(W, H)
    for z, c in zip(lv, ramp):
        L = [[((x - 1) * sx, (y - 1) * sy) for x, y in r] for r in _contours(G, z)]
        for r in L:                                                           # push the cut edge past the page
            for i, (x, y) in enumerate(r):
                r[i] = (-m * 0.01 if x < sx * 0.02 else W + m * 0.01 if x > W - sx * 0.02 else x, -m * 0.01 if y < sy * 0.02 else H + m * 0.01 if y > H - sy * 0.02 else y)
        import pyclipper as pc
        P = [[(int(x * SC), int(y * SC)) for x, y in curve(r, True, 2)] for r in L if len(r) > 5]
        cl = pc.Pyclipper()
        if not P:
            continue
        cl.AddPaths(P, pc.PT_SUBJECT, True)
        _put(doc, "Water", _clip(cl.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD), page, AND), c)
    for _ in range(rng.randint(5, 9)):                                        # sparkles where the light meets
        j, i = divmod(int(np.argmax(f + np.array([[q.uniform(0, 0.8) for _ in range(nx)] for _ in range(ny)]) * 1.0)), nx)
        f[max(0, j - 25):j + 25, max(0, i - 25):i + 25] = -5
        x, y, r = i * sx, j * sy, m * v(0.018, 0.04)
        _put(doc, "Sparkles", _clip(_polys([curve([(x + r * (1 if a % 2 == 0 else 0.13) * math.cos(TAU * a / 8), y + r * (1 if a % 2 == 0 else 0.13) * math.sin(TAU * a / 8)) for a in range(8)], True, 2)]), page, AND), "#FFFFFF")
    title = "Clear Swimming Pool Water With Sunlight Caustics, Rippling Light Reflections On The Pool Floor, Summer Water Surface Texture"
    d = _info("pool_light", "Sunlit Pool Water", title, ["Pool Water Caustics", "Rippling Water Texture", "Clear Summer Water"], "Sunlight dancing on the floor of a pool.", ["water", "pool", "caustics", "ripple", "summer", "surface", "swimming", "texture", "reflection", "sea"], C[1:4], doc.background, element=False)
    return doc, d


# ---------------------------------------------------------------- the diner
DINER = [("#F4EFE4", "#1F4FA0", "#E2573A", "#FFFFFF"), ("#FFF1D6", "#B5281E", "#F2A32A", "#FFFFFF"), ("#EAF3EC", "#14604A", "#F0785A", "#FFFFFF"), ("#FCE4E8", "#7A1F3F", "#F2B53A", "#FFFFFF"), ("#FFE27A", "#3A2414", "#E2432E", "#FFFFFF"), ("#E9E4F6", "#3A2A7A", "#FF7A5A", "#FFFFFF")]
MENU = {"burger": [("BIG STACK", "made fresh daily"), ("BURGER TIME", "extra pickles please"), ("DOUBLE DOWN", "all the good layers")], "eggs": [("EGGS & BACON", "sunny side up"), ("GOOD EGG", "served all day"), ("RISE & SHINE", "breakfast is ready")], "pancakes": [("HOT CAKES", "with plenty of syrup"), ("SHORT STACK", "butter on top"), ("SUNDAY BEST", "stay a while")],
        "shake": [("MILK SHAKE", "two straws please"), ("COLD & SWEET", "cherry on top"), ("SODA FOUNTAIN", "since forever")], "coffee": [("HOT COFFEE", "bottomless cup"), ("FIRST CUP", "then we talk"), ("FRESH POT", "good to the last drop")], "donut": [("DOUGH RE MI", "sprinkles on us"), ("DONUT WORRY", "eat the middle first"), ("GLAZED DAYS", "warm at seven")]}


def _dish(kind, T, C, rng):
    """Food in two inks: paper white, a tint of the ink for shadow, the second colour here and there."""
    ink, red, white = C
    sh = mix(white, ink, 0.3)
    P = lambda R, c=white, d=None, lift=(0.06, 0.06), w=1.0: T.part(R, c, d or (sh if c == white else mix(c, ink, 0.35)), lift, w)
    L = T.line
    if kind == "burger":
        P(curve([(-0.72, 0.8), (0, 0.76), (0.72, 0.8), (0.7, 0.98), (0.4, 1.08), (-0.4, 1.08), (-0.7, 0.98)]))
        P(curve([(-0.76, 0.5), (0, 0.44), (0.76, 0.5), (0.8, 0.62), (0.7, 0.72), (0, 0.76), (-0.7, 0.72), (-0.8, 0.62)]), ink, mix(ink, "#000000", 0.35))
        for x in (-0.5, -0.2, 0.15, 0.45):
            L([(x, 0.57), (x + 0.1, 0.6)], 0.8, white)
        P([(-0.8, 0.3), (0, 0.2), (0.8, 0.3), (0.42, 0.36), (0.26, 0.56), (0.08, 0.4), (-0.4, 0.4)], red)
        for x, y, a in ((-0.36, 0.02, 0.1), (0.36, 0.04, -0.08)):
            P(oval(x, y, 0.4, 0.13, a), red)
            T._add(T.ps([oval(x, y - 0.02, 0.32, 0.085, a)]), mix(red, white, 0.35), T.ink, T.w * 0.6, rim=False)
            for q in range(6):
                t = TAU * q / 6
                T.flat(oval(x + 0.2 * math.cos(t), y - 0.02 + 0.052 * math.sin(t), 0.03, 0.013, a), white)
        n = 13
        up = [(-0.84 + 1.68 * i / n, -0.24 + 0.03 * math.sin(i * 2)) for i in range(n + 1)]
        dn = [(0.86 - 1.72 * i / (n * 2), -0.1 + 0.055 * (1 if i % 2 else -1)) for i in range(2 * n + 1)]
        P(curve(up + dn, True, 5))
        for i in range(8):
            L([(-0.66 + i * 0.19, -0.2), (-0.63 + i * 0.19, -0.13)], 0.6)
        P(curve([(-0.74, -0.42), (-0.72, -0.72), (-0.4, -1.02), (0, -1.1), (0.4, -1.02), (0.72, -0.72), (0.74, -0.42), (0.4, -0.36), (-0.4, -0.36)]), white, None, (0.1, 0.1))
        for x, y, a in ((-0.4, -0.78, -0.5), (-0.14, -0.94, -0.2), (0.16, -0.9, 0.3), (0.42, -0.74, 0.6), (-0.2, -0.7, 0.2), (0.12, -0.68, -0.3), (-0.5, -0.58, 0.1), (0.5, -0.54, 0.0)):
            P(oval(x, y, 0.055, 0.03, a), white, white, w=0.7)
        for q in (-1, 1):
            for k in (0, 1):
                L([(q * (0.98 + 0.08 * k), -0.52 + k * 0.1), (q * (0.98 + 0.08 * k), -0.2 - k * 0.1)], 1.0)
    elif kind == "eggs":
        for k, (x, y) in enumerate(((-0.42, -0.42), (0.36, -0.52))):
            P(curve([(x - 0.42, y), (x - 0.3, y - 0.32), (x + 0.04, y - 0.4), (x + 0.36, y - 0.24), (x + 0.5, y + 0.06), (x + 0.26, y + 0.32), (x - 0.1, y + 0.3), (x - 0.36, y + 0.34)]), white, None, (0.05, 0.07))
            P(oval(x + 0.02, y - 0.03, 0.19), red)
            T.flat(oval(x - 0.05, y - 0.1, 0.05, 0.03, -0.6), white)
        for k, y in enumerate((0.36, 0.72)):
            top = [(-0.95 + 1.9 * i / 12, y - 0.12 + 0.075 * math.sin(i * 1.25 + k)) for i in range(13)]
            bot = [(a, b + 0.26) for a, b in top[::-1]]
            B = P(curve(top, False, 6) + curve(bot, False, 6), red, None, (0, 0.05))
            for o in (0.07, 0.17):
                S = curve([(a, b + o) for a, b in top], False, 6)
                T._add(_clip(T.ps([limb(S[::4], 0.045, 0.045)]), B, AND), white, rim=False)
            T._add(B, None, T.ink, T.w)
    elif kind == "pancakes":
        P(curve([(-1.0, 0.86), (0, 0.72), (1.0, 0.86), (0.7, 1.04), (-0.7, 1.04)]), white)
        for i in range(5):
            y = 0.72 - i * 0.235
            x = 0.03 * (-1) ** i
            P(curve([(x - 0.7, y), (x - 0.6, y - 0.13), (x, y - 0.17), (x + 0.6, y - 0.13), (x + 0.7, y), (x + 0.6, y + 0.12), (x, y + 0.17), (x - 0.6, y + 0.12)]), white, None, (0.02, 0.08))
        y = -0.32
        P(curve([(-0.52, y), (0, y - 0.14), (0.52, y), (0.56, 0.1), (0.5, 0.42), (0.43, 0.42), (0.38, 0.08), (0.2, 0.0), (0.17, 0.66), (0.08, 0.7), (0.02, 0.62), (0.0, 0.06), (-0.26, 0.04), (-0.3, 0.3), (-0.38, 0.32), (-0.42, 0.04)]), red, None, (0.03, 0.05))
        P([(-0.18, -0.42), (0.06, -0.52), (0.24, -0.42), (0.24, -0.28), (0.0, -0.18), (-0.18, -0.28)], white)
        L([(-0.18, -0.42), (0.0, -0.33), (0.24, -0.42)], 0.8)
        L([(0.0, -0.33), (0.0, -0.18)], 0.8)
        for q in (-0.3, 0.0, 0.3):
            L(curve([(q, -0.66), (q + 0.08, -0.78), (q - 0.04, -0.9), (q + 0.05, -1.04)], False), 1.0)
    elif kind == "shake":
        P(curve([(-0.4, 0.94), (-0.14, 0.84), (-0.08, 0.62), (0.08, 0.62), (0.14, 0.84), (0.4, 0.94), (0, 1.04)]))
        for x, a in ((0.2, 0.2), (0.34, 0.32)):
            T.part([(x - 0.045, -0.3), (x + 0.045, -0.3), (x + 0.045 + a, -1.06), (x - 0.045 + a, -1.06)], red if x > 0.3 else white, None)
        P([(-0.5, -0.26), (0.5, -0.26), (0.26, 0.66), (-0.26, 0.66)], white, None, (0.12, 0))
        T._add(_clip(T.ps([[(-0.44, -0.1), (0.44, -0.1), (0.24, 0.6), (-0.24, 0.6)]]), T.ps([[(-0.5, -0.26), (0.5, -0.26), (0.26, 0.66), (-0.26, 0.66)]]), AND), mix(red, white, 0.35), T.ink, T.w * 0.7, rim=False)
        for x in (-0.24, -0.08, 0.08, 0.24):
            L([(x, -0.1), (x * 0.56, 0.6)], 0.7)
        for x, y, r in ((-0.36, -0.34, 0.19), (0.0, -0.38, 0.24), (0.36, -0.34, 0.19), (-0.18, -0.58, 0.2), (0.18, -0.58, 0.2), (0.0, -0.76, 0.17)):
            P(oval(x, y, r, r * 0.86), white, None, (0.04, 0.05))
        P(oval(0.0, -0.96, 0.12), red)
        L(curve([(0.0, -1.06), (0.05, -1.2), (0.16, -1.28)], False), 1.2)
        T.flat(oval(-0.04, -1.0, 0.03), white)
    elif kind == "coffee":
        P(curve([(-1.0, 0.8), (0, 0.66), (1.0, 0.8), (0.6, 1.02), (-0.6, 1.02)]))
        P(curve([(0.56, 0.0), (0.98, -0.04), (1.02, 0.36), (0.72, 0.5), (0.44, 0.5)]))
        P(curve([(0.6, 0.12), (0.84, 0.1), (0.86, 0.3), (0.66, 0.38), (0.5, 0.38)]), T.bg, T.bg)
        P([(-0.66, -0.16), (0.66, -0.16)] + curve([(0.66, -0.16), (0.6, 0.46), (0.3, 0.84), (-0.3, 0.84), (-0.6, 0.46), (-0.66, -0.16)], False), white, None, (0.14, 0.05))
        P(oval(0, -0.16, 0.66, 0.17), white, white)
        T._add(T.ps([oval(0, -0.13, 0.54, 0.115)]), ink, T.ink, T.w * 0.7, rim=False)
        for k in (0.24, 0.38):
            L(curve([(-0.63 + k * 0.1, k), (0, k + 0.16), (0.63 - k * 0.1, k)], False), 2.2, red)
        for q in (-0.3, 0.0, 0.3):
            P(limb([(q, -0.42), (q + 0.12, -0.6), (q - 0.08, -0.8), (q + 0.06, -1.04)], 0.1, 0.03), white, white, w=0.8)
    else:
        for x, y, r, c in ((-0.36, 0.42, 0.56, white), (0.4, -0.3, 0.62, red)):
            O = T.ps([oval(x, y, r, r * 0.92, 0, 80)])
            hole = T.ps([oval(x, y - 0.01, r * 0.27, r * 0.22, 0, 40)])
            D = _clip(O, hole, SUB)
            T._add(D, white, T.ink, T.w)
            T._add(_clip(D, [[(a - int(T.s * 0.07 * SC), b - int(T.s * 0.08 * SC)) for a, b in q] for q in D], SUB), sh, rim=False)
            g = [(x + r * (0.84 + 0.05 * math.sin(5 * t + 1)) * math.cos(t), y - 0.02 + r * (0.76 + 0.05 * math.sin(6 * t)) * math.sin(t)) for t in (TAU * i / 80 for i in range(80))]
            G = _clip(T.ps([g]), T.ps([oval(x, y - 0.01, r * 0.36, r * 0.3, 0, 40)]), SUB)
            T._add(G, c if c == red else ink, T.ink, T.w * 0.8, rim=False)
            for i in range(17):
                t, q = i * 2.4, r * (0.48 + 0.24 * ((i * 7) % 5) / 5)
                a, b = x + q * math.cos(t), y - 0.02 + q * 0.92 * math.sin(t)
                T.flat(bent([(a, b), (a + 0.05 * math.cos(i), b + 0.05 * math.sin(i))], 0.035, 0.035)[0], white)
                for z in bent([(a, b), (a + 0.05 * math.cos(i), b + 0.05 * math.sin(i))], 0.035, 0.035)[1:]:
                    T.flat(z, white)
            T._add(D, None, T.ink, T.w)


def _poster(rng, doc, x0, y0, w, h, look, kind, say, frame):
    bg, ink, red, white = look
    page = _polys([[(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]])
    m = min(w, h * 0.72)
    put = lambda P, c, L="Poster": _put(doc, L, _clip(P, page, AND) if P else [], c)
    box = lambda a, b, c, d: _polys([[(a, b), (c, b), (c, d), (a, d)]])
    put(page, bg)
    e = m * 0.05
    if frame == "check":
        nx = max(8, 2 * round(w / (m * 0.05) / 2) + 1)
        q = w / nx
        ny = max(8, 2 * round(h / q / 2) + 1)
        qy = h / ny
        put(_union([r for i in range(nx) for j in range(ny) if min(i, j, nx - 1 - i, ny - 1 - j) < 2 and (i + j) % 2 == 0 for r in box(x0 + i * q, y0 + j * qy, x0 + i * q + q, y0 + j * qy + qy)]), ink)
        e = q * 2
        put(_clip(box(x0 + e, y0 + e, x0 + w - e, y0 + h - e), box(x0 + e * 1.12, y0 + e * 1.12, x0 + w - e * 1.12, y0 + h - e * 1.12), SUB), red)
    elif frame == "grid":
        q = w / 9
        L = [r for i in range(1, 9) for r in box(x0 + i * q - m * 0.0018, y0, x0 + i * q + m * 0.0018, y0 + h)] + [r for j in range(1, int(h / q) + 1) for r in box(x0, y0 + j * q - m * 0.0018, x0 + w, y0 + j * q + m * 0.0018)]
        put(_union(L), mix(red, bg, 0.35))
    else:
        put(_clip(box(x0 + e, y0 + e, x0 + w - e, y0 + h - e), box(x0 + e * 1.35, y0 + e * 1.35, x0 + w - e * 1.35, y0 + h - e * 1.35), SUB), red)
    iw = w - 2 * e - m * 0.1
    words = [say[0].split(" & ")[0], "& " + say[0].split(" & ")[1]] if " & " in say[0] else say[0].split(" ")
    lines = words if len(words) <= 2 else [" ".join(words[:2]), " ".join(words[2:])]
    F = "montserrat_bold"
    y = y0 + e + m * 0.07
    room = h * 0.36 / len(lines)
    letters = []
    for i, t in enumerate(lines):
        k = _measure(t, F, 44) / 1000
        lh = min(room * 0.92, iw / k * 1.25)
        ww = min(iw, lh * k * 1.05)
        letters += _word(t, F, x0 + w / 2 - ww / 2, y, x0 + w / 2 + ww / 2, y + lh, 44)[0]
        y += lh * 1.09
    foot = y0 + h - e - m * 0.12
    k = _measure(say[1].upper(), F, 90) / 1000                                # a small line at the foot
    fh = min(m * 0.036, iw * 0.94 / k)
    letters += _word(say[1].upper(), F, x0 + w / 2 - fh * k / 2, foot, x0 + w / 2 + fh * k / 2, foot + fh, 90)[0]
    foot -= m * 0.05
    s = min(m * 0.43, (foot - y) / 2.15)
    cy = (y + foot) / 2 + s * 0.04
    bx, by = min(s * 1.4, (w - 2.9 * e) / 2), s * 1.2
    b = [(x0 + w / 2 + bx * (1 if i % 2 == 0 else 0.84) * math.cos(TAU * i / 40), cy + by * (1 if i % 2 == 0 else 0.84) * math.sin(TAU * i / 40)) for i in range(40)]
    put(_clip(_polys([b]), box(x0 + e * 1.3, y0 + e * 1.3, x0 + w - e * 1.3, y0 + h - e * 1.3), AND), red if kind not in ("eggs",) else mix(ink, bg, 0.0))
    put(_off(_union(letters), m * 0.007), bg)
    put(letters, ink)
    T = Toon(x0 + w / 2, cy, s, mix(ink, "#000000", 0.25))
    T.w, T.bg = s * 0.024, red if kind != "eggs" else ink
    _dish(kind, T, (ink, mix(red, "#FFFFFF", 0.1), white), rng)
    T.out(doc, (bg, bg), "Food")


def diner_poster(rng, W, H, pal=None):
    look = _colors(rng, DINER)
    ch, m = rng.choice, min(W, H)
    doc = Doc(W, H, mix(look[0], look[1], 0.12))
    K = rng.sample(list(MENU), 6)
    fr = rng.sample(["check", "grid", "line"], 3)
    if W > H * 1.2:
        n = 3 if W > H * 1.35 else 2
        g = m * 0.045
        w, h = (W - g * (n + 1)) / n, H - 2 * g
        for i in range(n):
            _poster(rng, doc, g + i * (w + g), g, w, h, look, K[i], ch(MENU[K[i]]), fr[i])
    else:
        n = 1
        _poster(rng, doc, 0, 0, W, H, look, K[0], ch(MENU[K[0]]), fr[0])
    nm = {"burger": "Burger", "eggs": "Eggs And Bacon", "pancakes": "Pancakes", "shake": "Milkshake", "coffee": "Coffee", "donut": "Donuts"}
    title = f"Retro Diner Poster{'s' if n > 1 else ''} With {', '.join(nm[k] for k in K[:n])}, Bold Vintage Typography In Two Colors, Cafe And Kitchen Wall Art"
    return doc, _out("diner_poster", "Retro Diner Posters", title, ["Vintage Breakfast Poster", "Two Color Food Print", "Retro Kitchen Wall Art"], "Diner food in two inks under heavy type.", ["diner", "food", "retro", "vintage", "poster", "breakfast", "burger", "kitchen", "cafe", "typography"], [look[1], look[2]], look[0])


# ---------------------------------------------------------------- art nouveau
NOUV = [("#25302F", "#D9B36A", "#8A6F3E"), ("#F6EEDC", "#2E3B2F", "#B5763A"), ("#1A1F3A", "#E6C88A", "#6A7AB8"), ("#FBF3EA", "#7A2F3F", "#D99A6A"), ("#0F2E2A", "#9AD8B8", "#D9B36A"), ("#F2E4C4", "#3A2A1E", "#6A8A5A"), ("#3A1428", "#F2B8A0", "#D9B36A")]


def nouveau_frames(rng, W, H, pal=None):
    bg, ink, soft = _colors(rng, NOUV)
    doc = Doc(W, H, bg)
    v = rng.uniform
    n = 3 if W > H * 1.75 else 2 if W > H * 1.15 else 1
    solid = rng.random() < 0.4
    kinds = rng.sample([0, 1, 2], 3)
    for f in range(n):
        h = H * 0.88
        w = min(W / n * 0.86, h * 0.74)
        cx, top = W * (f + 0.5) / n, H * 0.06
        lw = w * 0.0046
        for q in (-1, 1):
            at = lambda p, q=q: (cx + q * p[0] * w / 2, top + p[1] * h)

            def sweep(A, B, k, c, w0=1.6, w1=0.7):
                """k lines on the way from curve A to curve B: they part and meet again."""
                for i in range(k):
                    t = i / max(1, k - 1)
                    P = [at((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) for a, b in zip(A, B)]
                    _put(doc, "Lines", _polys([limb(P, lw * w0, lw * w1)]), c)

            def fillb(A, B, c):
                P = curve([at(p) for p in A], False, 8) + curve([at(p) for p in B[::-1]], False, 8)
                _put(doc, "Fill", _union(_polys([P])), c)
            j = lambda s=0.012: v(-s, s)
            d = j()
            if kinds[f] == 0:
                S = [([(0.05, 0.99), (0.4, 0.985), (0.78, 0.93), (0.98, 0.78), (0.9, 0.56), (0.97 + d, 0.34), (0.9, 0.15), (0.62, 0.04), (0.2, 0.055), (0.0, 0.1)], [(0.05, 0.96), (0.42, 0.93), (0.7, 0.88), (0.84, 0.76), (0.86, 0.56), (0.83, 0.36), (0.8, 0.18), (0.56, 0.1), (0.22, 0.02), (0.0, 0.03)], 7),
                     ([(0.0, 0.86), (0.2, 0.95), (0.5, 0.96), (0.72, 0.86), (0.7, 0.76), (0.56, 0.78), (0.58, 0.85), (0.66, 0.84)], [(0.0, 0.9), (0.24, 0.99), (0.56, 0.99), (0.8, 0.87), (0.76, 0.72), (0.55, 0.74), (0.54, 0.86), (0.64, 0.87)], 3),
                     ([(0.86, 0.44), (0.72, 0.3), (0.78, 0.16), (0.92, 0.2), (0.88, 0.28), (0.82, 0.25)], [(0.88, 0.46), (0.68, 0.3), (0.76, 0.12), (0.97, 0.18), (0.9, 0.31), (0.81, 0.28)], 3)]
            elif kinds[f] == 1:
                S = [([(0.0, 0.03), (0.34, 0.005), (0.72, 0.04), (0.98, 0.16), (0.88, 0.36), (0.8, 0.5), (0.92, 0.68), (0.98, 0.86), (0.7, 0.98), (0.3, 0.965), (0.0, 0.93)], [(0.0, 0.07), (0.34, 0.075), (0.66, 0.1), (0.82, 0.2), (0.84, 0.36), (0.86, 0.5), (0.83, 0.66), (0.8, 0.82), (0.6, 0.91), (0.3, 0.99), (0.0, 0.99)], 7),
                     ([(0.84, 0.62), (0.98, 0.5), (0.94, 0.36), (0.8, 0.34), (0.8, 0.42), (0.88, 0.43)], [(0.82, 0.64), (1.02, 0.5), (0.97, 0.32), (0.76, 0.31), (0.77, 0.45), (0.89, 0.45)], 3),
                     ([(0.0, 0.16), (0.16, 0.12), (0.4, 0.16), (0.52, 0.1), (0.42, 0.06), (0.34, 0.1)], [(0.0, 0.13), (0.18, 0.09), (0.42, 0.13), (0.56, 0.09), (0.43, 0.03), (0.31, 0.1)], 3)]
            else:
                S = [([(0.12, 0.995), (0.5, 0.97), (0.92, 0.9), (0.94, 0.7), (0.78, 0.5), (0.9, 0.3), (0.99, 0.12), (0.74, 0.02), (0.44, 0.06), (0.3, 0.13)], [(0.12, 0.95), (0.46, 0.91), (0.78, 0.85), (0.86, 0.7), (0.86, 0.5), (0.81, 0.3), (0.86, 0.15), (0.72, 0.075), (0.42, 0.02), (0.22, 0.1)], 7),
                     ([(0.86, 0.9), (0.72, 0.74), (0.86, 0.6), (0.98, 0.66), (0.92, 0.75), (0.85, 0.71)], [(0.9, 0.92), (0.68, 0.74), (0.86, 0.565), (1.02, 0.65), (0.93, 0.785), (0.83, 0.74)], 3),
                     ([(0.0, 0.05), (0.14, 0.12), (0.34, 0.1), (0.36, 0.04), (0.26, 0.035)], [(0.0, 0.08), (0.14, 0.155), (0.4, 0.12), (0.42, 0.02), (0.24, 0.01)], 3)]
            for i, (A, B, k) in enumerate(S):
                if solid and i == 0:
                    fillb(A, B, mix(bg, soft, 0.3))
                sweep(A, B, k, ink, 1.8, 0.8)
                if i:                                                         # a bud at the end of a tendril
                    p = at(A[-1])
                    _put(doc, "Lines", _polys([oval(*p, lw * 3.2)]), soft)

            def leaf(x, y, L, a, c):
                p = at((x, y))
                a = math.pi - a if q < 0 else a
                u = (math.cos(a), math.sin(a))
                z = lambda s, t: (p[0] + (u[0] * s - u[1] * t) * L * w, p[1] + (u[1] * s + u[0] * t) * L * w)
                R = curve([z(0, 0), z(0.35, -0.17), z(0.75, -0.13), z(1.0, 0.0), z(0.7, 0.12), z(0.3, 0.14)], True, 7)
                _put(doc, "Leaves", _polys([R]), c)
                _put(doc, "Leaves", _polys([limb([z(0.04, 0), z(0.5, -0.02), z(0.96, 0)], lw * 0.9, lw * 0.4)]), bg)
            for x, y, L, a in {0: ((0.85, 0.62, 0.13, -0.7), (0.87, 0.5, 0.11, 2.2), (0.42, 0.95, 0.12, -0.5)), 1: ((0.84, 0.24, 0.12, 0.6), (0.84, 0.76, 0.13, 2.4), (0.3, 0.08, 0.11, 0.7)), 2: ((0.83, 0.4, 0.12, 2.6), (0.85, 0.22, 0.12, 0.4), (0.5, 0.92, 0.12, -0.7))}[kinds[f]]:
                leaf(x, y, L, a, soft)

        def lily(x, y, r, up):
            """A flower with five long petals, rolled back at the tips."""
            p = lambda a, b: (x + a * r, y + b * r * up)
            for q in (-1, 1):
                for R, c in ((curve([p(0, 0.5), p(q * 0.34, 0.1), p(q * 0.62, -0.42), p(q * 1.02, -0.5), p(q * 0.9, -0.2), p(q * 0.5, 0.36)]), soft), (curve([p(0, 0.55), p(q * 0.1, 0.0), p(q * 0.34, -0.62), p(q * 0.62, -0.92), p(q * 0.6, -0.5), p(q * 0.34, 0.12)]), mix(soft, ink, 0.35))):
                    _put(doc, "Flowers", _polys([R]), c)
                    doc.add("Flowers", Shape(polygon(R), stroke=ink, width=lw * 1.1))
            R = curve([p(0, 0.62), p(-0.2, 0.1), p(-0.17, -0.5), p(0, -1.0), p(0.17, -0.5), p(0.2, 0.1)])
            _put(doc, "Flowers", _polys([R]), soft)
            doc.add("Flowers", Shape(polygon(R), stroke=ink, width=lw * 1.1))
            for a in (-0.09, 0.0, 0.09):
                _put(doc, "Flowers", _polys([limb([p(a * 0.4, 0.4), p(a, -0.1), p(a * 1.3, -0.62 + abs(a))], lw, lw * 0.7)]), ink)
            _put(doc, "Flowers", _polys([limb([p(0, 0.55), p(0.0, 0.85), p(0.0, 1.15)], lw * 3.2, lw * 1.5)]), ink)
        k = kinds[f]
        lily(cx, top + h * (0.93 if k != 1 else 0.06), w * 0.13, 1 if k != 1 else -1)
        lily(cx, top + h * (0.075 if k != 1 else 0.945), w * 0.1, -1 if k != 1 else 1)
    seal(doc, W, H)
    title = "Art Nouveau Frames With Swinging Lines, Lilies And Leaves, Elegant Vintage Floral Borders For Invitations And Labels"
    return doc, _info("nouveau_frames", "Art Nouveau Frames", title, ["Vintage Lily Frames", "Whiplash Line Borders", "Elegant Floral Frames"], "Long swinging lines, lilies and leaves round an empty middle.", ["art nouveau", "frame", "border", "vintage", "floral", "lily", "ornament", "elegant", "invitation", "line art"], [ink, soft], bg)


# ---------------------------------------------------------------- feathered leaves
OGEE = [("#FFFFFF", "#1E1450", "#1E1450"), ("#0F2A3A", "#E8C98A", "#E8C98A"), ("#F4E6D4", "#B5452E", "#2F5A5A"), ("#1B3A2F", "#F2EBD8", "#E08A5A"), ("#F9D9DE", "#8A1F4A", "#E0547A"), ("#101014", "#F4F4F0", "#FF5A3C"), ("#DCEBF5", "#1F4F8A", "#5AA0D8"), ("#FFE9A8", "#D9481E", "#7A1F3A")]


def ogee_lines(rng, W, H, pal=None):
    bg, ink, two = _colors(rng, OGEE)
    doc = Doc(W, H, bg)
    ch, m = rng.choice, min(W, H)
    page = _page(W, H)
    flat = ch([True, False])
    L = m / ch([1.6, 2.1, 2.7])                                               # a leaf from tip to tip
    B = L * ch([0.5, 0.58, 0.66])
    n = ch([9, 11, 13])
    pw = ch([1.0, 1.25])
    half = lambda t: B / 2 * (0.5 - 0.5 * math.cos(TAU * t)) ** pw
    swap = ch([False, False, True])
    out, clipped = {ink: [], two: []}, {ink: [], two: []}
    cols = int((W if flat else H) / L) + 3
    rows = int((H if flat else W) / (B / 2)) + 4
    turn = (lambda x, y: (x, y)) if flat else (lambda x, y: (y, x))
    for j in range(-1, rows):
        for i in range(-1, cols):
            x0, y0 = (i + 0.5 * (j % 2)) * L, j * B / 2
            c = two if (j % 2 and two != ink) else ink
            leaf = _polys([[turn(x0 + q / 40 * L, y0 + half(q / 40) - B * 0.008) for q in range(41)] + [turn(x0 + q / 40 * L, y0 - half(q / 40) + B * 0.008) for q in range(40, -1, -1)]])
            V = []
            for side in (-1, 1):
                edge = [(t, half(t)) for t in (q / 60 for q in range(61))]
                # veins: each leaves the rib at a and bends out to the edge at a - d
                for q in range(n):
                    a = 0.1 + 0.88 * (q + 1) / n
                    up, dn = [], []
                    for z in range(19):
                        s = z / 18
                        t = a - 0.34 * s ** 1.4 * (1 - 0.35 * a)
                        r = half(max(0, t)) * s ** 0.85
                        wd = L / n * 0.44 * (1 - 0.72 * s) * (0.55 + 0.6 * math.sin(math.pi * min(1, a)))
                        up.append((x0 + (t * L + wd / 2), y0 + side * r))
                        dn.append((x0 + (t * L - wd / 2), y0 + side * r))
                    V.append([turn(*p) for p in up + dn[::-1]])
                w = B * 0.022
                E = [(x0 + t * L, y0 + side * max(0, r - w * 0.3)) for t, r in edge] + [(x0 + t * L, y0 + side * max(0, r - w * 1.9)) for t, r in edge[::-1]]
                out[c].append([turn(*p) for p in E])
            clipped[c] += _clip(_union(_polys(V)), leaf, AND)
            out[c].append([turn(*p) for p in curve([(x0 + L * 0.02, y0), (x0 + L * 0.5, y0 - B * 0.022), (x0 + L * 0.99, y0), (x0 + L * 0.5, y0 + B * 0.022)])])
    if swap:
        _put(doc, "Leaves", page, ink)
    for c, R in out.items():
        if R:
            _put(doc, "Leaves", _clip(_union(_polys(R) + clipped[c]), page, AND), (bg if swap else c) if c == ink or not swap else mix(bg, two, 0.35) if two != ink else bg)
    title = "Ogee Leaf Pattern In Flowing Lines, Feathered Leaves In Staggered Rows, Elegant Art Deco Wallpaper And Textile Design"
    return doc, _out("ogee_lines", "Feathered Leaf Lines", title, ["Ogee Line Pattern", "Deco Leaf Wallpaper", "Flowing Feather Pattern"], "Leaves drawn in lines, one row hung into the next.", ["ogee", "leaf", "pattern", "line art", "wallpaper", "art deco", "textile", "feather", "elegant", "flowing"], [ink, two], bg)


# ---------------------------------------------------------------- a river of stripes
RIVER = [("#FFFFFF", ["#0A0A0A"], ["#F5A81F", "#B8B8BC"]), ("#101018", ["#FFFFFF"], ["#FF4F3A", "#4A4A5A"]), ("#F6E9D2", ["#D9432E", "#F0922E", "#F2C94A", "#2F8A84", "#1F4F6A"], ["#E8765A", "#C8B48A"]), ("#1A1440", ["#FF3C8C", "#FF8A3C", "#FFE05A", "#3CE6C8", "#5A6AFF"], ["#FFC83C", "#4A3FA0"]), ("#FBD3DC", ["#7A1F5A", "#C83C78", "#FF7A6A", "#FFC27A"], ["#FFFFFF", "#F2A0B8"]), ("#D8EEF2", ["#0F3A5A", "#1F6E8A", "#4FB0B8", "#F2F6EE"], ["#F28A5A", "#A8D0D8"])]


def stripe_river(rng, W, H, pal=None):
    bg, C, sun = _colors(rng, RIVER)
    doc = Doc(W, H, bg)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    n = ch([7, 9, 11]) if len(C) == 1 else len(C) * ch([1, 2])
    flip = ch([-1, 1])
    x0 = W * (0.5 + flip * -v(0.12, 0.24))
    w0 = m * v(0.14, 0.2)
    yk = H * v(0.42, 0.54)                                                    # where it meets the floor
    # ---- a disc or two behind, where the stripes fall
    r = m * v(0.2, 0.27)
    sx, sy = x0 + flip * r * v(0.1, 0.5), yk - r * v(0.7, 1.0)
    _put(doc, "Discs", _clip(_polys([_ell(sx, sy, r, r, n=140)]), page, AND), sun[0])
    for i in range(3):
        q = m * (0.05, 0.028, 0.014)[i]
        _put(doc, "Discs", _clip(_polys([_ell(sx + flip * (r + m * (0.12 + 0.13 * i)), sy + m * 0.04 * (i % 2), q, q, n=70)]), page, AND), sun[(i + 1) % 2])
    # ---- the path of the middle: down the wall, a soft fold, then over the floor and towards us
    a1, a2, turns = v(0.5, 1.0) * flip, v(0.42, 0.62) * -flip, v(1.15, 1.6)
    cam, fl = 1.0, H - yk + m * 0.12
    N = 170
    P = []
    for i in range(N + 1):                                                    # the floor, in real depth
        t = i / N
        z = 3.6 * (1 - t) ** 1.6 + 0.1                                       # far to near
        k = cam / (cam * 0.55 + z)
        side = a1 * t * t + a2 * math.sin(TAU * turns * t) * (1 - 0.35 * t)
        P.append((side, z, k))
    s0 = P[0]
    kx = lambda q: (x0 + (q[0] - s0[0]) * m * 0.8 * q[2], yk + fl * (q[2] - s0[2]) / (P[-1][2] - s0[2]))
    M = [kx(q) for q in P]
    wd = [w0 * (0.92 + (q[2] - s0[2]) / (P[-1][2] - s0[2]) * 4.4) for q in P]
    fold = 26
    rad = w0 * 0.34
    wall = [(x0, -m * 0.05 + (yk - rad + m * 0.05) * i / 30) for i in range(31)]

    def edge(u):
        """One edge line of a stripe, u from -1 to 1 across the band."""
        L = [(x + u * w0 / 2, y) for x, y in wall]
        F = []
        for i, ((x, y), q) in enumerate(zip(M, wd)):
            a, b = M[max(0, i - 1)], M[min(N, i + 1)]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            tx = (b[0] - a[0]) / d
            f = min(1.0, i / 40)
            lean = -tx * 0.12 * f                                             # lies flat: the width runs sideways
            F.append((x + u * q / 2, y + u * q / 2 * lean))
        p, q = L[-1], F[3]
        for i in range(1, fold):                                              # round the fold
            t = i / fold
            c = (p[0] + (q[0] - p[0]) * 0.1, yk + rad * 0.12)
            L.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * c[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * c[1] + t * t * q[1]))
        return L + F[3:]
    k = 2 * n - 1 if len(C) == 1 else n
    E = [edge(-1 + 2 * i / k) for i in range(k + 1)]
    for i in range(k):
        if len(C) == 1 and i % 2:
            continue
        c = C[0] if len(C) == 1 else C[i % len(C)]
        A, B = E[i], E[i + 1]
        S = _clip(_union(_polys([A + B[::-1]])), page, AND)
        _put(doc, "Stripes", S, c)
    seal(doc, W, H)
    title = "Stripes Falling Down And Flowing Over The Floor In Perspective, Minimal Retro Line Art With Discs, Modern Abstract Poster"
    return doc, _out("stripe_river", "River Of Stripes", title, ["Flowing Stripe Perspective", "Retro Stripe Path", "Minimal Line Poster"], "A band of stripes hangs down, folds and runs towards us.", ["stripes", "perspective", "lines", "retro", "flow", "minimal", "poster", "path", "bold", "seventies"], C[:4], bg)


STYLES = {"word_arrows": "Words and chrome arrows", "y2k_space": "Y2K space", "diner_poster": "Retro diner posters", "ogee_lines": "Feathered leaf lines", "stripe_river": "River of stripes"}
GENERATORS = {"word_arrows": word_arrows, "y2k_space": y2k_space, "diner_poster": diner_poster, "ogee_lines": ogee_lines, "stripe_river": stripe_river}
