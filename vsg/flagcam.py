"""Flags as cloth in space, seen by a camera (own designs): the folds rise out of the flag, the light falls on their slopes and the
camera may stand to one side, below or close by.
  closeup - the flag fills the picture, from straight on to sharply from the side
  sky     - against a clear blue sky, as through a long lens from the ground: one flag, its free end, a pair or a whole row"""
import functools
import math

from .clipshape import Cutter, clip, poly_of
from .core import Doc, Path, Shape, circle, luminance, mix, polygon, rect

TAU = math.tau
U = 4000.0          # the drawn flag is this wide, so that cutting it stays exact; the cloth itself is 1 wide
# clear skies, top to bottom (measured from photographs of the real thing)
SKIES = [("#2A47AB", "#3E68CA", "#5B87E1", "#74A4F1"), ("#466AC7", "#5077D6", "#6286E1", "#7293E5"), ("#2F5FBF", "#3F78D2", "#5C95E2", "#86B6F0"), ("#1F4FA8", "#2F69C4", "#4C8ADB", "#78AEEA")]

# skies at sunset, top to bottom (the first two measured from photographs, the others in their manner)
SUNSETS = [("#F3CFBB", "#F6CBB2", "#F6C8A8", "#F4C09C", "#F3B48E", "#F1A380", "#EC8D7A", "#CB6F7E", "#9F6081", "#84597E", "#5F557A"),
           ("#4F649C", "#6971A5", "#7E80AE", "#9B90B6", "#B19BB9", "#B898B0", "#C495A6", "#CB8F98", "#DC948C", "#E9A392", "#F5C0A0"),
           ("#3B4C86", "#56609A", "#7A72A6", "#A184AC", "#C48FA4", "#E09A94", "#F0AC88", "#F6C48E", "#F9DBA6"),
           ("#2B2F62", "#46407A", "#6E4F8B", "#9A5D8E", "#C66F86", "#E68A78", "#F4AC7E", "#F8CD9A"),
           ("#7FA0CE", "#9DB0D4", "#BFBFD6", "#DBC8CF", "#EFCBBF", "#F6C6A8", "#F7B78F", "#F2A07C")]

# the light: how it colours what it falls on (colour, how much), its bright and its dark side, how strong; and the skies that go with it
LIGHT = {"day": (None, 0, "#FFFFFF", "#05060F", 1.0, SKIES),
         "sunset": ("#F09A78", 0.09, "#FFF0DC", "#150A26", 1.0, SUNSETS[:2] * 2 + SUNSETS[2:]),
         "golden": ("#FFB04A", 0.13, "#FFE9B8", "#2A1406", 1.15, [("#7C9CC4", "#A9B9C8", "#D6CDB6", "#F0D79C", "#F9D27C", "#F8BE5C"), ("#C98A4A", "#E0A555", "#F1C06A", "#F9D88E", "#FCE9B8"), ("#5F86B8", "#9DB2C6", "#DCD2BA", "#F6D592")]),
         "overcast": ("#8E9AA8", 0.13, "#F4F7FA", "#161B24", 0.72, [("#8D98A6", "#A3ADB9", "#B9C1CA", "#CDD3D9"), ("#A9B3BE", "#BCC4CD", "#D0D6DC"), ("#76828F", "#93A0AD", "#B4BEC8")]),
         "storm": ("#39465A", 0.2, "#E3EBF5", "#04060B", 1.15, [("#1C2430", "#2C3847", "#435265", "#617184"), ("#232B36", "#38434F", "#586470", "#7F8984"), ("#141B27", "#27344A", "#4A5B74")]),
         "twilight": ("#4A4C9C", 0.2, "#E6E6FF", "#050417", 0.95, [("#0E1638", "#1D2A5E", "#39418A", "#6A5AA4", "#A477AE", "#D79AA6"), ("#111C44", "#22356E", "#3F5A9A", "#6F87BC", "#A9B4CF"), ("#1A1442", "#38246A", "#653A86", "#9A5490", "#CC7A8C")]),
         "night": (None, 0, "#FFFFFF", "#02030A", 1.15, [("#03050F", "#070C1F", "#0D1633", "#152349"), ("#05060D", "#0A0F1E", "#131B30"), ("#040817", "#0A1534", "#142555")])}


@functools.lru_cache(maxsize=64)
def _turns(yaw, pitch, roll):
    return math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)


class Cloth:
    """A flag 1 wide and r high, its folds, a camera and the light. Everything is worked out in flag units, y down, z towards us."""

    light = LIGHT["day"]

    def __init__(o, rng, r, yaw, pitch, roll, dist, pole=False, lively=1.0, off=(0.0, 0.0, 0.0), like=None):
        v = rng.uniform
        o.r, o.pole, o.off = r, pole, off
        o.yaw, o.pitch, o.roll, o.F = yaw, pitch, roll, dist
        if pole:                                                              # folds hang down from the pole and lean with the wind
            beta = math.radians(90 + rng.choice([-1, 1]) * v(6, 26))
            o.lam = v(0.24, 0.42)
        else:
            beta = math.radians(rng.choice([v(28, 68), v(-68, -28), v(75, 105)]))
            o.lam = v(0.17, 0.36)
        a = beta - math.pi / 2
        o.g, o.t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        o.B, o.mu, o.psi, o.phi = o.lam * v(0.06, 0.26), v(0.9, 1.6), v(0, TAU), v(0, TAU)
        o.c2, o.p2, o.c3, o.p3 = v(0.0, 0.34), v(0, TAU), v(0.0, 0.12), v(0, TAU)
        o.droop = v(0.03, 0.08) if pole else 0.0
        o.bow = v(0.006, 0.024) if pole else 0.0                              # held at two corners only, the edge gives way between them
        o.A = o.lam * v(0.12, 0.19) * lively
        if like:                                                              # the next flag in a row: the same wind and sun, other folds
            o.g, o.t, o.lam, o.A = like.g, like.t, like.lam * v(0.85, 1.2), like.lam * v(0.13, 0.19) * lively
        o.L = like.L if like else o._unit((v(-0.75, -0.35) * rng.choice([1, 1, -1]), -v(0.35, 0.7), v(0.55, 0.8)))
        for _ in range(24):                                                   # no fold may hide behind another: all of the cloth faces the camera
            if o._least() > (0.12 if pole else 0.16):
                break
            o.A *= 0.88
        o.gain = v(0.36, 0.52)
        q = [o._dot(TAU * i / 72) for i in range(72)]
        o.mid, o.dev = sum(q) / 72, max(max(q) - sum(q) / 72, sum(q) / 72 - min(q), 0.05)

    @staticmethod
    def _unit(p):
        q = math.sqrt(sum(a * a for a in p))
        return tuple(a / q for a in p)

    # ---- the folds
    def s_of(o, x, y):
        return (x - 0.5) * o.g[0] + (y - o.r / 2) * o.g[1] + o.B * math.sin(TAU * ((x - 0.5) * o.t[0] + (y - o.r / 2) * o.t[1]) / o.mu + o.psi)

    def th(o, s):
        return TAU * s / o.lam + o.phi + o.move

    move = 0.0

    def wind(o):
        """In a video the folds travel, from the pole to the free end."""
        from . import anim
        t = anim.t()
        if t is not None:
            o.move = -TAU * t * anim.per_loop(1.9) * (1 if o.g[0] >= 0 else -1)

    def height(o, h):
        return math.sin(h) + o.c2 * math.sin(2 * h + o.p2) + o.c3 * math.sin(3 * h + o.p3)

    def slope(o, h):
        return o.A * TAU / o.lam * (math.cos(h) + 2 * o.c2 * math.cos(2 * h + o.p2) + 3 * o.c3 * math.cos(3 * h + o.p3))

    def env(o, x):
        """On a pole the cloth is held at one side and moves more and more towards the other."""
        return min(1.0, 1.5 * max(0.0, x - 0.012) ** 0.85) if o.pole else 1.0

    def _dot(o, h, k=1.0):
        q = o.slope(h) * k
        n = o._unit((-q * o.g[0], -q * o.g[1], 1.0))
        return sum(a * b for a, b in zip(n, o.L))

    def tone(o, col, h, k=1.0):
        q = (o._dot(h, k) - o.mid) / o.dev
        if luminance(col) > 0.8:
            col = mix(col, "#5A6A8C", 0.1)                                    # white cloth needs room to be lit
        tint, much, bright, dark, strong, _s = o.light                        # the sky colours the cloth, and its shadows
        q *= strong
        if tint:
            col = mix(col, tint, much)
        if q > 0:
            return mix(col, bright, min(0.8, q * o.gain * (0.58 if luminance(col) < 0.8 else 2.0)))
        return mix(col, dark, min(0.75, -q * o.gain * 1.15))

    # ---- the camera
    def turn(o, x, y, z):
        """From the flag to the camera."""
        return o._spin(x + o.off[0], y + o.off[1], z + o.off[2])

    def _spin(o, x, y, z):
        c, s, c1, s1, c2, s2 = _turns(o.yaw, o.pitch, o.roll)
        x, z = x * c + z * s, -x * s + z * c
        y, z = y * c1 - z * s1, y * s1 + z * c1
        c, s = c2, s2
        return x * c - y * s, x * s + y * c, z

    def see(o, x, y, flat=False):
        """A point of the flag as the camera sees it (no size or place yet)."""
        h = o.th(o.s_of(x, y))
        e = o.env(x)
        w = 0.0 if flat else o.A * o.height(h) * e
        if o.bow:
            x += o.bow * math.sin(math.pi * min(1.0, max(0.0, y / o.r))) * max(0.0, 1 - x) ** 2
        X, Y, Z = o.turn(x - 0.5 + w * 0.16 * o.g[0], y - o.r / 2 + w * 0.3 + o.droop * max(0.0, x) ** 2, w)
        q = o.F / max(0.15, o.F - Z)
        return X * q, Y * q

    def _least(o):
        """How squarely the most turned away part of the cloth still faces the camera."""
        least = 1.0
        for i in range(7):
            for j in range(7):
                x, y = i / 6, o.r * j / 6
                P = o.turn(x - 0.5, y - o.r / 2, 0.0)
                eye = o._unit((-P[0], -P[1], o.F - P[2]))
                for m in range(24):
                    q = o.slope(TAU * m / 24) * o.env(x)
                    n = o._spin(*o._unit((-q * o.g[0], -q * o.g[1], 1.0)))
                    least = min(least, sum(a * b for a, b in zip(n, eye)))
        return least


def _fine(path, step):
    """Every edge in short pieces, curves too, so folds and perspective can bend them."""
    out, last, start = [], None, None

    def go(a, b):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        return [("L", a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    for c in path.cmds:
        if c[0] == "M":
            last = start = (c[1], c[2])
            out.append(c)
        elif c[0] == "L":
            out += go(last, (c[1], c[2]))
            last = (c[1], c[2])
        elif c[0] == "C":
            p0, p1, p2, p3 = last, (c[1], c[2]), (c[3], c[4]), (c[5], c[6])
            n = max(2, int((math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + math.hypot(p2[0] - p1[0], p2[1] - p1[1]) + math.hypot(p3[0] - p2[0], p3[1] - p2[1])) / step) + 1)
            for i in range(1, n + 1):
                t = i / n
                out.append(("L",) + tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * p1[k] + 3 * (1 - t) * t * t * p2[k] + t ** 3 * p3[k] for k in (0, 1)))
            last = p3
        else:
            if last and start and last != start:
                out += go(last, start)[:-1]
            out.append(c)
            last = start
    return Path(out)


def _draw(doc, W, H, shapes, C, k, dx, dy, layer="Flag", rough=1.0):
    """The flag on the page. shapes: the flag U wide at the origin. k, dx, dy: size and place of what the camera sees.
    rough: more than 1 for small flags, which need fewer shades."""
    def put(x, y):
        a, b = C.see(max(x / U, -0.002) if C.pole else x / U, y / U)
        return a * k + dx, b * k + dy
    C.light = LIGHT[doc.light]
    C.wind()
    m = max(W, H)
    view = (-m * 0.03, -m * 0.03, W + m * 0.03, H + m * 0.03)
    # which part of the flag is in the picture
    G = [(x, y, *put(x * U, y * U)) for x in (i / 40 for i in range(41)) for y in (C.r * j / 28 for j in range(29))]
    pad = m * 0.12
    S = [C.s_of(x, y) for x, y, a, b in G if -pad < a < W + pad and -pad < b < H + pad]
    if not S:
        return
    s0, s1 = min(S) - C.lam * 0.08, max(S) + C.lam * 0.08
    span = 0.8 + C.r

    def edge(c):
        out = []
        for j in range(91):
            q = -span + 2 * span * j / 90
            w = c - C.B * math.sin(TAU * q / C.mu + C.psi)
            out.append(((0.5 + C.g[0] * w + C.t[0] * q) * U, (C.r / 2 + C.g[1] * w + C.t[1] * q) * U))
        return out

    def cuts(thr, widest):
        cs, last, s = [s0], C._dot(C.th(s0)), s0
        while s < s1:
            s += C.lam / 500
            q = C._dot(C.th(s))
            if abs(q - last) / C.dev * C.gain >= thr or s - cs[-1] >= widest:
                cs.append(s)
                last = q
        return cs + [s1 + C.lam * 0.02]

    def strips(cs):
        out = []
        for a, b in zip(cs, cs[1:]):
            lo = a - (b - a) * 0.4 - C.lam * 0.003                            # each runs on under the next: no seams
            out.append((polygon(edge(lo) + edge(b)[::-1]), (a + b) / 2, lo, b))
        return out
    fine, coarse = strips(cuts(0.006 * rough, C.lam / 24 * rough)), strips(cuts(0.016 * rough, C.lam / 12 * rough))
    step = max(0.004, m / 190 / k) * U
    least = 0.0012 if len(shapes) < 120 else 0.008
    env = lambda x: C.env(x) ** 0.7
    flat = []
    for sh in shapes:                                                         # lines become shapes of their own first
        flat += clip([sh], rect(-0.01 * U, -0.01 * U, 1.02 * U, (C.r + 0.02) * U)) if sh.stroke or not sh.fill else [sh]
    bands = {}
    for sh in flat:
        x0, y0, x1, y1 = sh.path.bbox()
        pts = [put(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
        if max(p[0] for p in pts) < view[0] - pad or min(p[0] for p in pts) > view[2] + pad or max(p[1] for p in pts) < view[1] - pad or min(p[1] for p in pts) > view[3] + pad:
            continue
        sv = [C.s_of(px / U, py / U) for px, py in (q[-2:] for q in _fine(sh.path, 0.03 * U).cmds if q[0] != "Z")]      # all along its edges: a wavy fold reaches past the corners
        lo, hi = (min(sv) - C.lam * 0.02, max(sv) + C.lam * 0.02) if sv else (s0, s1)
        over = [b for b in (coarse if len(sh.path.cmds) > 400 else fine) if b[3] >= lo and b[2] <= hi]
        if len(over) >= 2 and (x1 - x0) * (y1 - y0) >= C.r * least * U * U:
            whole = Cutter(sh)
            for bp, s, _a, _b in over:
                if id(bp) not in bands:
                    bands[id(bp)] = poly_of(bp)
                piece = whole.cut(bands[id(bp)])
                if piece:
                    bb = piece.path.bbox()
                    q = [put(x, y) for x in (bb[0], bb[2]) for y in (bb[1], bb[3])]
                    if max(p[0] for p in q) < view[0] or min(p[0] for p in q) > view[2] or max(p[1] for p in q) < view[1] or min(p[1] for p in q) > view[3]:
                        continue
                    e = env((bb[0] + bb[2]) / 2 / U)
                    doc.add(layer, Shape(_fine(piece.path, step).map(put), fill=C.tone(sh.fill, C.th(s), e), evenodd=piece.evenodd))
        else:
            cx, cy = (x0 + x1) / 2 / U, (y0 + y1) / 2 / U
            doc.add(layer, Shape(_fine(sh.path, step).map(put), fill=C.tone(sh.fill, C.th(C.s_of(cx, cy)), env(cx)), evenodd=sh.evenodd))


def _angles(rng, how):
    """Where the camera stands: yaw, pitch, roll (radians) and how near."""
    v, d = rng.uniform, math.radians
    if how == "front":
        return d(v(-9, 9)), d(v(-7, 7)), d(v(-4, 4)), v(2.2, 3.2)
    if how == "side":
        return d(rng.choice([-1, 1]) * v(30, 54)), d(v(-14, 14)), d(v(-8, 8)), v(1.35, 2.2)
    if how == "low":                                                          # from below
        return d(rng.choice([-1, 1]) * v(8, 34)), d(v(26, 46)), d(v(-10, 10)), v(1.45, 2.2)
    if how == "high":
        return d(rng.choice([-1, 1]) * v(8, 30)), d(-v(24, 42)), d(v(-9, 9)), v(1.45, 2.2)
    return d(rng.choice([-1, 1]) * v(22, 42)), d(rng.choice([-1, 1]) * v(10, 22)), d(rng.choice([-1, 1]) * v(9, 17)), v(1.5, 2.3)      # tilted


def closeup(rng, W, H, shapes, r, page, canton=False, busy=False):
    """The flag fills the page. Returns (doc, how the camera stands)."""
    how = rng.choice(["front", "side", "side", "low", "high", "tilt"])
    C = Cloth(rng, r, *_angles(rng, how))
    corner = canton or rng.random() < 0.3
    # the smallest size at which the cloth still covers every corner of the page, and the best place for it
    rim = [(i / 16, 0) for i in range(16)] + [(1, r * i / 12) for i in range(12)] + [(1 - i / 16, r) for i in range(16)] + [(0, r - r * i / 12) for i in range(12)]
    P = [C.see(x, y) for x, y in rim]
    mid = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    P = [(mid[0] + (x - mid[0]) * 0.972, mid[1] + (y - mid[1]) * 0.972) for x, y in P]

    def holds(q):
        n, odd = len(P), False
        for i in range(n):
            (ax, ay), (bx, by) = P[i], P[(i + 1) % n]
            if (ay > q[1]) != (by > q[1]) and q[0] < (bx - ax) * (q[1] - ay) / (by - ay) + ax:
                odd = not odd
        return odd
    k = W * 0.8
    test = [(W * i / 6, H * j) for i in range(7) for j in (0, 1)] + [(W * i, H * j / 5) for i in (0, 1) for j in range(1, 5)]
    while True:
        good = []
        for i in range(2, 13):
            for j in range(2, 13):
                a, b = C.see(i / 14, r * j / 14)
                if all(holds((a + (x - W / 2) / k, b + (y - H / 2) / k)) for x, y in test):
                    good.append((math.hypot(i / 14 - (0.36 if corner else 0.5), (j / 14 - (0.42 if corner else 0.5)) * r), a, b))
        if good:
            _d, a, b = min(good)
            doc = Doc(W, H, page)
            doc.light = "day"
            _draw(doc, W, H, shapes, C, k, W / 2 - a * k, H / 2 - b * k)
            return doc, how
        k *= 1.035


def _shades(doc, rng, W, H, light):
    """Many shades from top to bottom, a little askew as in a photograph."""
    S = rng.choice(LIGHT[light][5])
    lo, hi = (0.0, 1.0) if rng.random() < 0.6 else rng.choice([(0.0, 0.75), (0.2, 1.0)])      # or only a part of that sky
    at = lambda t: mix(S[min(len(S) - 2, int(t * (len(S) - 1)))], S[min(len(S) - 2, int(t * (len(S) - 1))) + 1], t * (len(S) - 1) - min(len(S) - 2, int(t * (len(S) - 1))))
    s = math.tan(math.radians(rng.choice([-1, 1]) * rng.uniform(2, 13))) * W / 2
    doc.background = at(lo)
    n, last = 240, doc.background
    for i in range(1, n):
        c = at(lo + (hi - lo) * i / (n - 1))
        if c != last:
            y = -abs(s) + (H + 2 * abs(s)) * i / n
            doc.add("Sky", Shape(polygon(_below(W, H, y - s, y + s)), fill=c))
            last = c
    return at((lo + hi) / 2)


def _below(W, H, a, b):
    """The part of the page under a line from (0, a) to (W, b)."""
    P = [(0, a), (W, b)]
    out = []
    for lim in (0, H):
        if (a - lim) * (b - lim) < 0:
            P.append((W * (lim - a) / (b - a), lim))
    for x, y in sorted(P):
        out.append((x, min(H, max(0, y))))
    return out + [(W, H), (0, H)]


def _sky(doc, rng, W, H, light=None):
    """The sky, and with it doc.light. light: a key of LIGHT, or None for any."""
    doc.light = light = light or rng.choice(["day"] * 8 + ["sunset"] * 5 + ["golden", "golden", "overcast", "storm", "twilight", "twilight", "night"])
    if light != "day":
        c = _shades(doc, rng, W, H, light)
        if light == "night" or light == "twilight" and rng.random() < 0.4:    # stars, fewer towards the ground
            m = min(W, H)
            for _ in range(round(90 * max(W, H) / m)):
                y = H * rng.random() ** 1.6 * (1 if light == "night" else 0.5)
                doc.add("Sky", Shape(circle(rng.uniform(0, W), y, m * rng.choice([0.0007, 0.0007, 0.001, 0.0016])), fill=mix(c, "#FFFFFF", rng.uniform(0.35, 0.95))))
        return c
    how = rng.choice(["fade", "fade", "fade", "plain"])
    S = rng.choice(SKIES)
    if how == "plain":
        doc.background = rng.choice([S[1], S[2]])
        return doc.background
    doc.background = S[-1]
    if rng.random() < 0.4:                                                    # only the lower or upper part of the sky: an even slighter fade
        q = mix(S[1], S[2], 0.5)
        S = (S[0], S[1], q) if rng.random() < 0.5 else (q, S[2], S[3])
    n, last = 140, None
    for i in range(n):
        t = i / (n - 1) * (len(S) - 1)
        j = min(len(S) - 2, int(t))
        c = mix(S[j], S[j + 1], t - j)
        if c != last:
            doc.add("Sky", Shape(rect(0, H * i / n, W, H - H * i / n), fill=c))
            last = c
    return S[1]


def _stand(rng, far=False):
    """Where somebody with a long lens stands: yaw, pitch, roll, distance. Mostly low down, looking up."""
    v, d = rng.uniform, math.radians
    how = rng.choice(["low", "low", "low", "under", "side", "level"] if not far else ["low", "low", "level"])
    y, p = {"low": (v(12, 38), v(24, 44)), "under": (v(4, 26), v(46, 60)), "side": (v(42, 58), v(12, 30)), "level": (v(14, 36), v(4, 14))}[how]
    return d(rng.choice([-1, 1]) * y), d(p), d(rng.choice([-1, 1]) * v(0, 14)), v(2.4, 5.0)


def sky(rng, W, H, flags, light=None, how=None, behind=None):
    """Flags in the wind, the sky behind them, clear blue or at sunset. flags: [(shapes, height)], one or more. Returns (doc, colour of the sky, what is seen)."""
    v = rng.uniform
    doc = Doc(W, H, "#5077D6")
    blue = _sky(doc, rng, W, H, light)
    if behind:                                                                # something between the sky and the flag
        behind(doc)
    n = len(flags)
    if n > 1:
        return doc, blue, _row(doc, rng, W, H, flags)
    shapes, r = flags[0]
    all_of_it = how == "whole"                                                # asked for: then nothing of the flag is cut off
    how = how or rng.choice(["whole", "whole", "whole", "near", "near", "end"])
    C = Cloth(rng, r, *_stand(rng), True, 1.2)
    P = [C.see(i / 24, r * j / 12) for i in range(25) for j in range(13)] + [C.see(-0.075, 0), C.see(-0.075, r)]      # with the strip and the pole
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    fit = min(W * 0.93 / (x1 - x0), H * 0.9 / (y1 - y0))                      # as large as the page allows
    if how == "low":                                                          # small, in the lower part: the sky is what counts
        k = fit * v(0.62, 0.74)
        dx, dy = W * v(0.44, 0.56) - (x0 + x1) / 2 * k, H * v(0.9, 0.95) - y1 * k
    elif how == "whole":
        k = fit * v(0.97, 1.16)
        if all_of_it:
            k = min(k, fit)
        w, h = (x1 - x0) * k, (y1 - y0) * k
        dx = (W * 0.52 - (x0 + x1) / 2 * k) if w < W * 0.94 else W * v(0.05, 0.08) - x0 * k
        dy = (H * 0.49 - (y0 + y1) / 2 * k) if h < H * 0.94 else H * v(0.04, 0.09) - y0 * k
    elif how == "near":                                                       # close by: the pole side in the picture, the rest flies out of it
        k = max(fit * v(1.35, 1.8), H * 0.8 / (y1 - y0))
        a, b = C.see(-0.07, 0)
        dx, dy = W * v(0.05, 0.11) - a * k, H * v(0.1, 0.24) - b * k
        low = min(C.see(i / 20, 0)[1] * k + dy for i in range(21) if C.see(i / 20, 0)[0] * k + dx < W)
        dy += max(0, H * 0.05 - low) + min(0, H * 0.24 - low)
    else:                                                                     # the free end
        k = max(fit * v(1.3, 1.7), H * 0.8 / (y1 - y0))
        a, b = C.see(1, 0)
        dx, dy = W * v(0.86, 0.94) - a * k, H * v(0.1, 0.22) - b * k
        low = min(C.see(i / 20, 0)[1] * k + dy for i in range(21) if C.see(i / 20, 0)[0] * k + dx > 0)
        dy += max(0, H * 0.05 - low) + min(0, H * 0.24 - low)
    _draw(doc, W, H, shapes, C, k, dx, dy)
    if max(C.see(0, y)[0] * k + dx for y in (0, r)) > -0.05 * W:              # the held side is in the picture: so is its pole
        _pole(doc, rng, C, k, dx, dy, W, H, r, True)
    return doc, blue, how


def _row(doc, rng, W, H, flags):
    """Flags on poles in a line, near ones over far ones."""
    v, d, n = rng.uniform, math.radians, len(flags)
    A = W / H
    if n == 2:
        yaw, pitch, roll, F = d(rng.choice([-1, 1]) * v(8, 28)), d(v(14, 40)), d(v(-9, 9)), v(4, 7)
        a, gap = (d(rng.choice([-1, 1]) * v(12, 40)), v(1.04, 1.16)) if A > 1 else (d(rng.choice([-1, 1]) * v(48, 66)), v(1.0, 1.3))
        up = 0.0 if A > 1 else v(0.35, 0.6) * rng.choice([-1, 1])
    else:                                                                     # the line runs away from us
        yaw, pitch, roll, F = d(rng.choice([-1, 1]) * v(6, 24)), d(v(12, 34)), d(v(-6, 6)), v(4.5, 7)
        a, gap, up = d(rng.choice([-1, 1]) * v(40, 62)), v(0.95, 1.2), 0.0
    L = []
    for i, (shapes, r) in enumerate(flags):
        q = i - (n - 1) / 2
        off = (q * gap * math.cos(a), up * q + (r - flags[0][1]) / 2, -q * gap * math.sin(a))
        L.append(Cloth(rng, r, yaw, pitch, roll, F, True, 1.15, off, L[0] if L else None))
    P = [C.see(i / 12, C.r * j / 8) for C in L for i in range(13) for j in range(9)]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    k = min(W * v(1.02, 1.16) / (x1 - x0), H * v(0.86, 0.98) / (y1 - y0)) if n == 2 else max(min(W * 1.12 / (x1 - x0), H * 1.0 / (y1 - y0)), H * 0.84 / (y1 - y0))
    dx, dy = W * 0.5 - (x0 + x1) / 2 * k, H * v(0.46, 0.5) - (y0 + y1) / 2 * k
    order = sorted(range(n), key=lambda i: L[i].turn(0.0, 0.0, 0.0)[2])       # the farthest first
    look = rng.randrange(3)
    for i in order:
        C = L[i]
        w = abs(C.see(1, C.r / 2)[0] - C.see(0, C.r / 2)[0]) * k / W
        _draw(doc, W, H, flags[i][0], C, k, dx, dy, rough=min(2.6, max(1.0, 0.62 / max(0.1, w))))
        _pole(doc, rng, C, k, dx, dy, W, H, C.r, True, look)
    return "pair" if n == 2 else "row"


def half(rng, W, H, shapes, r, light=None):
    """A flag at half mast: a good part of the pole stands bare above it."""
    v, d = rng.uniform, math.radians
    doc = Doc(W, H, "#5077D6")
    _sky(doc, rng, W, H, light)
    up = v(0.85, 1.15) if H > W * 0.9 else v(0.62, 0.8)
    C = Cloth(rng, r, d(rng.choice([-1, 1]) * v(8, 30)), d(v(10, 30)), d(v(-5, 5)), v(3.5, 6), True, 1.05)

    def bare(y):                                                              # a point of the pole
        X, Y, Z = C.turn(-0.56, y - r / 2, 0.0)
        q = C.F / max(0.15, C.F - Z)
        return X * q, Y * q
    P = [C.see(i / 24, r * j / 12) for i in range(25) for j in range(13)] + [bare(-up - 0.05), bare(r * 1.12)]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    k = min(W * 0.86 / (x1 - x0), H * 0.9 / (y1 - y0))
    dx, dy = W * v(0.47, 0.53) - (x0 + x1) / 2 * k, H * 0.05 - y0 * k + max(0, H * 0.9 - (y1 - y0) * k) * 0.4
    _draw(doc, W, H, shapes, C, k, dx, dy)
    _pole(doc, rng, C, k, dx, dy, W, H, r, True, rng.choice([0, 1, 1]), up)
    return doc


HEAD = 0.026        # the white canvas strip along the held side of a real flag, on top of the flag's own width
GAP = 0.014         # and the air between it and the pole


def _lit(doc):
    """What the sky does to a colour that has no folds."""
    tint, much, _b, dark, _s, _k = LIGHT[doc.light]
    dim = {"storm": 0.22, "twilight": 0.24, "night": 0.12}.get(doc.light, 0)
    return lambda c: mix(mix(c, tint, much * 1.3) if tint else c, dark, dim)


def _heading(doc, C, k, dx, dy, r, steel):
    """The white strip with a metal eyelet at both ends, and the clips that hold it to the pole."""
    def see(x, y):
        a, b = C.see(x, y)
        return a * k + dx, b * k + dy
    lit = _lit(doc)
    ys = [r * i / 40 for i in range(41)]
    n = 7
    for i in range(n):                                                        # softly round: the canvas is thicker than the cloth
        t = i / (n - 1)
        a = -HEAD + HEAD * i / n
        q = 0.05 + 0.13 * abs(t - 0.38) ** 1.4 * 2
        doc.add("Flag", Shape(polygon([see(a, y) for y in ys] + [see(0.003, y) for y in ys[::-1]]), fill=lit(mix("#FBFAF6", "#59637C", q))))
    for x, h in ((-0.0012, 0.0014), (-0.0052, 0.0007)):                       # the seam
        doc.add("Flag", Shape(polygon([see(x, y) for y in ys] + [see(x + h, y) for y in ys[::-1]]), fill=lit("#A9AEBB")))
    e, m, R = min(0.03, r * 0.05), -HEAD * 0.54, HEAD * 0.31
    ring = lambda x, y, q: polygon([see(x + q * math.cos(TAU * j / 28), y + q * math.sin(TAU * j / 28)) for j in range(28)])
    for y in (e, r - e):
        for q, c in ((1.0, "#6F5A2E"), (0.88, "#C9A24C"), (0.7, "#F0D58C"), (0.56, "#3A3428")):
            doc.add("Flag", Shape(ring(m, y, R * q), fill=lit(c)))
        a, b, h = -HEAD - GAP - 0.03, m + R * 0.1, 0.0042                      # the clip: from round the pole into the eyelet
        for q, c in ((1.0, mix(steel, "#000000", 0.35)), (0.5, mix(steel, "#FFFFFF", 0.35))):
            doc.add("Flag", Shape(polygon([see(a, y - h * q), see(b, y - h * q), see(b + h * q, y), see(b, y + h * q), see(a, y + h * q)]), fill=lit(c)))


def _pole(doc, rng, C, k, dx, dy, W, H, r, top, look=None, up=0.075):
    """A round metal pole along the held side, seen by the same camera. On the layer of the flags: a near flag hides the poles behind it."""
    w = 0.013
    cols = [("#7E858F", "#C9CED6", "#F6F8FB", "#A3AAB5", "#5E6570"), ("#C9CDD4", "#F1F3F6", "#FFFFFF", "#D5D9E0", "#9AA1AD"), ("#6B4A2A", "#A9773F", "#D8A868", "#8E6234", "#4E351D")][rng.randrange(3) if look is None else look]

    def see(x, y):
        X, Y, Z = C.turn(x - 0.5 - HEAD - GAP, y - C.r / 2, 0.0)
        q = C.F / max(0.15, C.F - Z)
        return X * q * k + dx, Y * q * k + dy
    lit = _lit(doc)
    ya, yb = (-up if top else -1.6), 1.0
    while see(-w, yb)[1] < H * 1.15 and yb < 6:
        yb += 0.25
    n = max(8, min(26, round(abs(see(0, 0)[0] - see(-2 * w, 0)[0]) / max(W, H) * 1400)))
    for i in range(n):                                                        # strips from side to side, each under the next
        t = i / (n - 1) * (len(cols) - 1)
        j = min(len(cols) - 2, int(t))
        a = -2 * w - 0.002 + 2 * w * i / n
        P = [see(a, ya), see(-0.002, ya), see(-0.002, yb), see(a, yb)]
        doc.add("Flag", Shape(polygon(P), fill=lit(mix(cols[j], cols[j + 1], t - j))))
    if top:
        cx, cy = see(-w - 0.002, ya - 0.012)
        R = 0.021 * k
        g = ("#8A5A0E", "#E0A92E", "#FFF0B0") if (look if look is not None else rng.randrange(2)) != 1 else (cols[4], cols[1], "#FFFFFF")
        for i in range(16):
            t = i / 15
            c = mix(g[0], g[1], t * 1.6) if t < 0.62 else mix(g[1], g[2], (t - 0.62) / 0.38)
            q = 1 - 0.86 * t
            doc.add("Flag", Shape(circle(cx - R * 0.3 * t, cy - R * 0.34 * t, R * q), fill=lit(c)))
    _heading(doc, C, k, dx, dy, r, cols[4])
