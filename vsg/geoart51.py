"""Brutalist posters and echo type (own designs):
  brutal_sheet  - heavy title over a sheet of wireframe things
  brutal_neo    - loud blocks, big arrows, a shaded head or solid, hard shadows
  brutal_photo  - one big picture in square grain with type all round it
  echo_wire     - a phrase again and again, solid and hollow, behind a wireframe thing
  echo_warp     - a phrase repeated and bent over a wave, a bulge or down a tunnel
  echo_grain    - repeated type with a shaded solid in square grain"""
import math

from . import wordbank as _wb
from . import wire
from .core import Doc, Shape, luminance, polygon
from .geoart import AND, SUB, _clip, _ell, _out, _page, _polys, _put
from .geoart5 import _off
from .geoart7 import _bend, _dense, _ink, _measure, _word
from .geoart16 import _colors
from .overprint import _union
from .retro3d import seal

F = "montserrat_bold"
TITLES = ["MONOLITH", "HARD EDGE", "RAW FORM", "OVERLOAD", "CONCRETE", "SURFACE", "NO SIGNAL", "GRIDLOCK", "OBJECTS", "FRAMEWORK", "MASSIVE", "STRUCTURE", "UNBUILT", "BIG SHAPES", "OUTPUT", "MACHINE", "SOLID", "TENSION", "HEAVY AIR", "LOUD ROOM"]
TITLES = _wb.plus(TITLES, [w for w in _wb.fit(_wb.EDGY, 12) if w.count(" ") <= 1], _wb.fit(_wb.SHORT, 10, 5))
SMALL = ["FORM AND WEIGHT", "INDEX OF SHAPES", "VOLUME TWO", "ALL SYSTEMS", "NOTHING TO HIDE", "BUILT TO LAST", "LINES IN SPACE", "OPEN STRUCTURE", "NEW MATERIAL", "OTHER ROOMS", "THE LONG VIEW", "PART FOUR", "FIELD NOTES", "HEAVY OBJECTS", "PLAIN TRUTH", "NIGHT SHIFT"]
TINY = ["FORM", "LINE", "MASS", "GRID", "NOISE", "SPACE", "WEIGHT", "SIGNAL", "PLAN", "REPEAT", "BUILD", "BREAK", "STACK", "SHIFT", "EDGE", "VOID"]
ECHO = [("NIGHT RADIO", "ALL FREQUENCIES"), ("OTHER WORLDS", "NEARBY PLACES"), ("SLOW ORBIT", "SOFT LANDING"), ("OPEN SIGNAL", "LONG DISTANCE"), ("NEW GRAVITY", "SAME PLANET"), ("INNER SPACE", "OUTER LIMITS"), ("STAY CURIOUS", "LOOK CLOSER"), ("DEEP FIELD", "BRIGHT NOISE"), ("NO CEILING", "GOOD GROUND"), ("SOFT MACHINE", "WARM CIRCUIT"), ("PARALLEL", "UNIVERSE"), ("DREAM LOUD", "WAKE SLOWLY")]
ECHO = _wb.later(ECHO + _wb.PAIRS, _wb.NEW_PAIRS)
#        paper, ink
DUO = [("#D9DAD8", "#1E3FC8"), ("#D47AB4", "#1C1F9A"), ("#ECEBAE", "#12130F"), ("#F2EDDC", "#3A35A0"), ("#0C0C0E", "#F2F2EE"), ("#111113", "#FF2A2A"), ("#0B0C0B", "#3FF04A"), ("#F0320F", "#FFF3E0"), ("#F2EEE4", "#101014"), ("#1230D8", "#F4F0FF"), ("#EFFF0A", "#F5140A"), ("#14E07A", "#0A1E3C"), ("#FF6A1E", "#0B0B14"), ("#D8C8FF", "#D0122E"), ("#0F3B33", "#F4E6B8"), ("#FFB8CE", "#C2121E")]


class Page:
    def __init__(o, W, H, paper, ink):
        o.W, o.H, o.paper, o.ink, o.m = W, H, paper, ink, min(W, H)
        o.doc = Doc(W, H, paper)
        o.doc.layer("Art")
        o.page = _page(W, H)

    def put(o, P, c=None):
        if P:
            _put(o.doc, "Art", _clip(P, o.page, AND), c or o.ink)

    def box(o, x0, y0, x1, y1, c=None):
        if x1 - x0 > 0.05 and y1 - y0 > 0.05:
            o.put(_polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]), c)

    def frame(o, x0, y0, x1, y1, w, c=None):
        o.put(_clip(_polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]), _polys([[(x0 + w, y0 + w), (x1 - w, y0 + w), (x1 - w, y1 - w), (x0 + w, y1 - w)]]), SUB), c)

    def line(o, x0, y0, x1, y1, w, c=None):
        o.doc.add("Art", Shape(polygon([(x0, y0), (x1, y1)], closed=False), stroke=c or o.ink, width=w))

    def ring(o, x, y, rx, ry, w, c=None):
        o.put(_clip(_polys([_ell(x, y, rx, ry, n=120)]), _polys([_ell(x, y, rx - w, ry - w, n=120)]), SUB), c)

    def word(o, t, x0, y0, x1, y1, tr=30):
        return _ink(_word(t, F, x0, y0, x1, y1, tr)[0])

    def text(o, t, x, y, h, c=None, right=False, up=False, tr=60, wide=1.0):
        """A line of small type of height h at its true shape. Returns its length."""
        w = _measure(t, F, tr) * h / 1000 * wide
        if up:                                                                # reads from the bottom to the top
            P = o.word(t, 0, 0, w, h, tr)
            o.put(_bend(P, lambda a, b: (x + b, y - a)), c)
        else:
            o.put(o.word(t, x - w if right else x, y, x if right else x + w, y + h, tr), c)
        return w

    def fits(o, t, w, h, tr=60):
        return min(h, w / _measure(t, F, tr) * 1000)

    def hollow(o, P, w, c=None):
        """Outlined type. A real outline, so nothing pokes out at the corners."""
        o.put(_clip(P, _off(P, -w), SUB), c)

    def wear(o, rng, n, c=None):
        """The print has suffered: chips and dry scratches in the colour of the paper."""
        v = rng.uniform
        R = []
        for _ in range(n):
            x, y, r = v(0, o.W), v(0, o.H), o.m * 0.0011 * (0.5 + 2.2 * rng.random() ** 4)
            k = rng.randrange(4, 7)
            a0 = v(0, 6)
            R.append([(x + r * v(0.5, 1.3) * math.cos(a0 + i * math.tau / k), y + r * v(0.4, 1.1) * math.sin(a0 + i * math.tau / k)) for i in range(k)])
        for _ in range(n // 16):                                              # a scratch: a row of short dashes
            x, y = v(0, o.W), v(0, o.H)
            for _ in range(rng.randrange(3, 9)):
                L = o.m * v(0.003, 0.018)
                h = o.m * v(0.0005, 0.0013)
                R.append([(x, y), (x + L * 0.5, y - h), (x + L, y), (x + L * 0.5, y + h)])
                x += L + o.m * v(0.002, 0.012)
        o.put(_union(_polys(R)), c or o.paper)


# ---------------------------------------------------------------- small signs
def _coil(p, x0, y0, x1, y1, w, c):
    """A row of leaning loops, like a spring lying down."""
    h = y1 - y0
    n = max(5, int((x1 - x0) / (h * 0.24)))
    rx = h * 0.26
    for i in range(n):
        x = x0 + rx + (x1 - x0 - 2 * rx) * i / (n - 1)
        p.ring(x, (y0 + y1) / 2, rx, h / 2, w, c)


def _bars(p, rng, x0, y0, x1, y1, c):
    x, u = x0, (x1 - x0) / 60
    while x < x1:
        w = u * rng.choice([0.6, 0.6, 1.2, 2.2])
        p.box(x, y0, min(x1, x + w), y1, c)
        x += w + u * rng.choice([0.6, 0.9, 1.6])


def _chev(p, x0, y0, x1, y1, c, back=False):
    h = y1 - y0
    n = max(3, int((x1 - x0) / (h * 0.62)))
    s = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * s
        q = [(a, y0), (a + s * 0.45, y0), (a + s * 0.95, y0 + h / 2), (a + s * 0.45, y1), (a, y1), (a + s * 0.5, y0 + h / 2)]
        p.put(_polys([[(x0 + x1 - x, y) if back else (x, y) for x, y in q]]), c)


def _spark(p, x, y, r, c, ry=None):
    ry = ry or r
    P = []
    for q in range(4):
        a, b = q * math.pi / 2, (q + 1) * math.pi / 2
        A, B = (math.cos(a) * r, math.sin(a) * ry), (math.cos(b) * r, math.sin(b) * ry)
        P += [((1 - t) ** 2 * A[0] + t * t * B[0] + 2 * t * (1 - t) * 0.04 * (A[0] + B[0]), (1 - t) ** 2 * A[1] + t * t * B[1] + 2 * t * (1 - t) * 0.04 * (A[1] + B[1])) for t in (i / 14 for i in range(14))]
    p.put(_polys([[(x + a, y + b) for a, b in P]]), c)


def _eye(p, x, y, r, w, c, bg):
    """A ball of rings with an eye in it."""
    for k in (1.0, 0.72, 0.42):
        p.ring(x, y, r, r * k, w, c)
    lens = [(x + r * 0.98 * math.cos(math.pi * (1 - t)), y - r * 0.36 * math.sin(math.pi * t)) for t in (i / 30 for i in range(31))]
    p.put(_polys([lens + [(a, 2 * y - b) for a, b in lens[::-1]]]), c)
    p.put(_polys([_ell(x, y, r * 0.2, r * 0.2, n=60)]), bg)


def _tone(p, rng, x0, y0, x1, y1, c, how=None):
    """A box of dithered tone: a fade, rings, a wave or a row of shaded balls. (Never random squares: those read as a QR
    code, and stock sites refuse even made-up ones.)"""
    from .grain import level, rects
    w, h = x1 - x0, y1 - y0
    n = max(12, min(26, round(min(w, h) / (p.m * 0.0062))))
    s = min(w, h) / n
    nx, ny = max(1, round(w / s)), max(1, round(h / s))
    sx, sy = w / nx, h / ny
    how = how or rng.choice(["fade", "rings", "wave", "balls"])
    flip, q = rng.random() < 0.5, rng.uniform(0, math.tau)
    r = min(nx, ny) / 2
    k = max(1, round(max(nx, ny) / min(nx, ny)))
    turns = rng.choice([1.5, 2, 2.5])

    def tone(i, j):
        x, y = i + 0.5, j + 0.5
        if how == "fade":
            f = x / nx if nx >= ny else y / ny
            return 1.04 * (1 - f if flip else f)
        if how == "rings":
            return 0.5 + 0.56 * math.cos(math.hypot(x - nx / 2, y - ny / 2) / r * math.pi * turns + (math.pi if flip else 0))
        if how == "wave":
            u, v = (x / r, y / r) if nx >= ny else (y / r, x / r)
            return 0.5 + 0.56 * math.sin(v * 4.4 + 0.75 * math.sin(u * 2.6 + q))
        L, o = max(nx, ny) / k, (x, y) if nx >= ny else (y, x)
        dx, dy = (o[0] % L - L / 2) / r, (o[1] - r) / r
        if nx < ny:
            dx, dy = dy, dx
        z = 0.88 - dx * dx - dy * dy
        return 0.0 if z < 0 else 1.0 - 1.05 * max(0.0, -0.5 * dx - 0.55 * dy + 0.67 * math.sqrt(z))
    G = [(i, j) for j in range(ny) for i in range(nx) if tone(i, j) > level(i, j)]
    if G:
        p.put(_bend(rects(G, 1.0), lambda a, b: (x0 + a * sx, y0 + b * sy)), c)


def _slants(p, x0, y0, x1, y1, c, n=3):
    s = (x1 - x0) / (n + 0.35)
    for i in range(n):
        a = x0 + i * s
        p.put(_polys([[(a + s * 0.35, y0), (a + s * 1.2, y0), (a + s * 0.85, y1), (a, y1)]]), c)


def _cross(p, x, y, r, w, c):
    p.box(x - r, y - w / 2, x + r, y + w / 2, c)
    p.box(x - w / 2, y - r, x + w / 2, y + r, c)


# ---------------------------------------------------------------- pictures of lines that fill their box
def _floor(p, x0, y0, x1, y1, w, c, cut=0.36):
    """A tiled floor running away from us, on its own plate."""
    dx = (x1 - x0) * cut
    P = lambda u, t: (x0 + dx * (1 - 1) + dx * t + (x1 - x0 - 2 * dx * t) * u, y1 - (y1 - y0) * t)
    for i in range(13):
        p.line(*P(i / 12, 0), *P(i / 12, 1), w, c)
    for j in range(11):
        t = 1 - (1 - j / 10) ** 1.9 if j else 0
        p.line(*P(0, t), *P(1, t), w, c)


def _room(p, rng, x0, y0, x1, y1, w, c):
    """A corridor of squares."""
    vx, vy = x0 + (x1 - x0) * rng.uniform(0.2, 0.8), y0 + (y1 - y0) * rng.uniform(0.3, 0.7)
    k = 0.3
    to = lambda x, y, t: (x + (vx - x) * t, y + (vy - y) * t)
    n = 8
    for i in range(n + 1):
        u = i / n
        for a, b in ((x0 + (x1 - x0) * u, y0), (x0 + (x1 - x0) * u, y1), (x0, y0 + (y1 - y0) * u), (x1, y0 + (y1 - y0) * u)):
            p.line(a, b, *to(a, b, 1 - k), w, c)
    for j in range(10):
        d = 1 + j * 0.27
        t = 1 - 1 / d
        if t > 1 - k:
            break
        q = [to(a, b, t) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        p.doc.add("Art", Shape(polygon(q), stroke=c, width=w))
    q = [to(a, b, 1 - k) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    p.doc.add("Art", Shape(polygon(q), stroke=c, width=w))


def _hole(p, rng, x0, y0, x1, y1, w, c):
    """Looking down a bent pipe: rings that drift to one side, joined by lines."""
    W, H = x1 - x0, y1 - y0
    s = rng.choice([-1, 1])
    clip = _polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])
    cx, cy, R = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(W, H) * 0.62
    n = 17
    dx, dy = s * W * 0.33, H * rng.uniform(-0.12, 0.12)
    C = lambda t: (cx + dx * (1 - (1 - t) ** 2.2), cy + dy * t, R * (1 - t) ** 1.55 + H * 0.012)
    tw = rng.uniform(0.4, 1.2)
    rings = []
    for i in range(n):
        x, y, r = C(i / (n - 1))
        rings.append((x, y, r))
        A = _clip(_polys([_ell(x, y, r, r, n=140)]), _polys([_ell(x, y, max(r - w, r * 0.2), max(r - w, r * 0.2), n=140)]), SUB)
        p.put(_clip(A, clip, AND), c)
    for q in range(22):
        P = []
        for i in range(61):
            x, y, r = C(i / 60)
            a = q / 22 * math.tau + tw * i / 60
            P.append((x + r * math.cos(a), y + r * math.sin(a)))
        L = []
        for i in range(60):                                                   # a thin ribbon along the line
            (ax, ay), (bx, by) = P[i], P[i + 1]
            d = math.hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / d * w / 2, (bx - ax) / d * w / 2
            f = 1.0 if i < 45 else 1 - (i - 45) / 22
            L.append([(ax + nx * f, ay + ny * f), (bx + nx * f, by + ny * f), (bx - nx * f, by - ny * f), (ax - nx * f, ay - ny * f)])
        p.put(_clip(_union(_polys(L)), clip, AND), c)


def _sun(p, x, y, r, w, c):
    """A disc: solid sky above, a tiled plain below that sinks into it."""
    disc = _polys([_ell(x, y, r, r, n=160)])
    hz = y + r * 0.05
    p.put(_clip(disc, _polys([[(x - r, y - r), (x + r, y - r), (x + r, hz), (x - r, hz)]]), AND), c)
    L = []
    for j in range(1, 12):
        t = (j / 11) ** 1.9
        yy = hz + (y + r - hz) * t
        L.append([(x - r, yy - w * 0.5), (x + r, yy - w * 0.5), (x + r, yy + w * 0.5), (x - r, yy + w * 0.5)])
    for i in range(-14, 15):
        a, b = x + i * r * 0.07, x + i * r * 0.46
        L.append([(a - w * 0.4, hz), (a + w * 0.4, hz), (b + w * 0.6, y + r), (b - w * 0.6, y + r)])
    p.put(_clip(_union(_polys(L)), disc, AND), c)
    p.ring(x, y, r, r, w * 1.2, c)


def _petal(p, x0, y0, x1, y1, w, c):
    """A ball peeled into gores."""
    n, s = 4, (x1 - x0) / 4
    for i in range(n):
        cx = x0 + s * (i + 0.5)
        for k in (-1, -0.5, 0, 0.5, 1):
            P = [(cx + k * s / 2 * math.sin(math.pi * t), y0 + (y1 - y0) * t) for t in (q / 40 for q in range(41))]
            p.doc.add("Art", Shape(polygon(P, closed=False), stroke=c, width=w * (1.5 if abs(k) == 1 else 1)))
        for q in range(1, 9):
            t = q / 9
            d = s / 2 * math.sin(math.pi * t)
            p.line(cx - d, y0 + (y1 - y0) * t, cx + d, y0 + (y1 - y0) * t, w, c)


WIDE = ["wave", "hills", "car", "floor", "coil", "petal", "hole", "funnel", "saturn"]
SQUARE = ["torus", "sphere", "knot", "heart", "shell", "sun", "strip", "saturn", "funnel", "cone", "torus", "hole", "head"]
TALL = ["head", "head", "hourglass", "vase", "spring", "room", "cone"]


def _fill(p, rng, kind, x0, y0, x1, y1, w, c, bg):
    if kind == "floor":
        h = min(y1 - y0, (x1 - x0) * 0.4)
        _floor(p, x0, (y0 + y1 - h) / 2, x1, (y0 + y1 + h) / 2, w, c)
    elif kind == "coil":
        h = (y1 - y0) / 3.4
        for i in range(3):
            y = y0 + (y1 - y0 - h) * i / 2
            if i == 1:
                m = x0 + (x1 - x0) * rng.uniform(0.3, 0.6)
                _coil(p, x0, y, m - h * 0.3, y + h, w * 1.1, c)
                _coil(p, m + h * 0.3, y, x1, y + h, w * 1.1, c)
            else:
                _coil(p, x0, y, x1, y + h, w * 1.1, c)
    elif kind == "petal":
        _petal(p, x0, y0, x1, y1, w, c)
    elif kind == "hole":
        _hole(p, rng, x0, y0, x1, y1, w * 1.3, c)
    elif kind == "room":
        _room(p, rng, x0, y0, x1, y1, w, c)
    elif kind == "sun":
        r = min(x1 - x0, y1 - y0) / 2
        _sun(p, (x0 + x1) / 2, (y0 + y1) / 2, r, w, c)
    else:
        wire.draw(p.doc, "Art", *wire.make(kind, rng), (x0, y0, x1, y1), c, bg, w, 0.98)


def _split(rng, x0, y0, x1, y1, n, gap, least):
    """Cut a field into n boxes, the biggest first."""
    B = [(x0, y0, x1, y1)]
    while len(B) < n:
        B.sort(key=lambda b: -(b[2] - b[0]) * (b[3] - b[1]))
        for q, (a, b, c, d) in enumerate(B):
            w, h = c - a, d - b
            t = rng.choice([0.36, 0.42, 0.5, 0.58, 0.64])
            if w > h * 1.05 and w * min(t, 1 - t) > least:
                B[q:q + 1] = [(a, b, a + w * t - gap / 2, d), (a + w * t + gap / 2, b, c, d)]
                break
            if h * min(t, 1 - t) > least:
                B[q:q + 1] = [(a, b, c, b + h * t - gap / 2), (a, b + h * t + gap / 2, c, d)]
                break
        else:
            break
    return B


def brutal_sheet(rng, W, H, pal=None):
    paper, ink = _colors(rng, DUO)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    mg = m * 0.05
    x0, x1 = mg, W - mg
    lw = m * 0.0026
    t = ch(TITLES)
    s = rng.sample(SMALL, 4)
    h = m * 0.026
    # head line, rule, heavy title
    y = mg
    p.text(s[0], x0, y, h)
    p.text("NO %d" % rng.randrange(1, 99), x1, y, h, right=True)
    y += h * 1.5
    p.box(x0, y, x1, y + m * 0.005)
    y += m * 0.02
    th = min(H * 0.24, (x1 - x0) / _measure(t, F, 10) * 1000 * v(0.8, 1.15))
    P = p.word(t, x0, y, x1, y + th, 60)
    p.put(_clip(_off(P, th * 0.014), _polys([[(x0, y), (x1, y), (x1, y + th), (x0, y + th)]]), AND))
    y += th + m * 0.035
    foot = H - mg - h
    p.text(s[1], x0, foot, h)
    p.text(s[2], x1, foot, h, right=True)
    if W > H:
        _bars(p, rng, W * 0.42, foot - h * 0.2, W * 0.58, foot + h * 1.2, ink)
    # the sheet
    g = m * 0.03
    B = _split(rng, x0, y, x1, foot - m * 0.035, ch([6, 7, 8]), g, m * 0.19)
    used = []

    def pick(L):
        F_ = [k for k in L if k not in used] or L
        k = ch(F_)
        used.append(k)
        return k
    big = max(B, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    dark = ch(B)
    for b in sorted(B, key=lambda b: -(b[2] - b[0]) * (b[3] - b[1])):
        a, b_, c, d = b
        q = (c - a) / (d - b_)
        kind = pick(WIDE if q > 1.5 else TALL if q < 0.8 else SQUARE)
        i = m * 0.02
        inv = b is dark and kind not in ("petal", "coil")
        fr = kind in ("hole", "room", "hills") or b is big or inv or rng.random() < 0.25
        lw_ = lw * (1.25 if b is big else 1.0)
        if inv:
            p.box(a, b_, c, d)
        elif fr:
            p.frame(a, b_, c, d, lw * 1.5)
        e = 0 if kind in ("hole", "room") else i if fr else 0
        _fill(p, rng, kind, a + e, b_ + e, c - e, d - e, lw_, paper if inv else ink, ink if inv else paper)
        if fr and kind not in ("hole", "room") and q < 1.6 and rng.random() < 0.6:
            r = m * 0.014
            _spark(p, c - r * 1.8, b_ + r * 1.8, r, paper if inv else ink)
    p.wear(rng, 420)
    seal(p.doc, W, H)
    title = f"Brutalist Poster With Wireframe 3D Objects And Heavy {t.title()} Title, Retro Y2K Low Poly Grid Shapes, Techno Graphic Elements Sheet"
    return p.doc, _out("brutal_sheet", "Brutalist Wireframe Sheet", title, ["Brutalist Wireframe Poster", "Retro 3D Grid Elements", "Y2K Techno Poster"], "A heavy title over a sheet of wireframe things.", ["brutalism", "wireframe", "poster", "3d", "grid", "y2k", "techno", "retro", "low poly", "graphic design"], [ink, paper], paper)


#      paper, ink, accents
LOUD = [("#FFFFFF", "#050505", ["#FF3A14", "#0A3CFF"]), ("#F1EEE6", "#0A0A0A", ["#FFD400", "#FF4FA0"]), ("#F4F2EA", "#12101C", ["#7A3CFF", "#C8FF1E"]), ("#FFFFFF", "#0B0B0B", ["#00A85A", "#FFB3D6"]), ("#EDE6D6", "#101010", ["#E5261F", "#F2B705"]), ("#0B0B0D", "#F4F4EE", ["#FF3A14", "#3A5BFF"]), ("#FFE45C", "#0D0D10", ["#FF4B2B", "#2A48E8"]), ("#E8F0FF", "#0A0E22", ["#FF5A36", "#19C39C"])]


def _shaded(p, rng, kind, box, cell, cols, clip=None, lift=0.02, gain=1.0, light=(-0.55, 0.65, 0.55), fill=0.94, view=None):
    nets, vw = wire.make(kind, rng, True)
    T = wire.tones(nets, view or vw, box, cell, light, fill)
    put = (lambda P, c: p.put(_clip(P, clip, AND), c)) if clip else p.put
    wire.grain(put, T, cell, cols, gain, lift)
    return T


def _arrow(p, x0, y0, x1, y1, w, c, way=0):
    """A fat arrow filling the box: 0 right, 1 down, 2 left, 3 up."""
    L, H = 1.0, 0.5
    q = [(0, -w), (L - w * 1.5, -w), (L - w * 1.5 - 0.3 + w * 0.3, -H + w * 0.3)]
    q = [(0, -w), (L - 0.3, -w), (L - 0.62, -H + 0.12), (L - 0.44, -H - 0.02), (L, 0), (L - 0.44, H + 0.02), (L - 0.62, H - 0.12), (L - 0.3, w), (0, w)]
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0)
    C, S = ((1, 0), (0, 1), (-1, 0), (0, -1))[way]
    p.put(_polys([[(cx + s * ((a - 0.5) * C - b * S), cy + s * ((a - 0.5) * S + b * C)) for a, b in q]]), c)


def brutal_neo(rng, W, H, pal=None):
    paper, ink, acc = _colors(rng, LOUD)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    a1, a2 = rng.sample(acc, 2)
    mg = m * 0.045
    x0, x1 = mg, W - mg
    wide = W > H * 1.15
    lw = m * 0.004
    s = rng.sample(SMALL, 6)
    tiny = rng.sample(TINY, 15)
    on = lambda c: ink if abs(luminance(c) - luminance(ink)) > 0.3 else paper

    def lines(L, x, y, h, c=None):
        for i, t in enumerate(L):
            p.text(t, x, y + i * h * 1.55, h, c)
    hs = m * 0.021
    # strip of small type and blocks over the top
    top = mg + hs * 1.55 * 3
    lines(tiny[:3], x0, mg, hs)
    p.box(W * 0.2, 0, W * v(0.42, 0.52), mg + hs * 3.4, a1)
    lines(tiny[3:6], W * 0.56, mg, hs)
    _slants(p, W * 0.73, mg, W * 0.73 + m * 0.13, top - hs * 0.4, ink)
    p.text("%02d / %02d" % (rng.randrange(1, 9), rng.randrange(10, 30)), x1, mg, hs, right=True)
    y = top + m * 0.03
    # title: one line across, or two with a banner
    t = ch(TITLES)
    if " " in t:
        t1, t2 = t.split(" ")
        h1 = H * (0.115 if not wide else 0.135)
        w1 = min((x1 - x0) * 0.55, _measure(t1, F, 0) * h1 / 1000 * 1.25)
        p.put(_off(p.word(t1, x0, y, x0 + w1, y + h1, 50), h1 * 0.012))
        bx = x0 + w1 + m * 0.05
        p.box(bx, y + h1 * 0.28, x1, y + h1 * 0.82, a2)
        hb = p.fits(s[0], (x1 - bx) * 0.9, h1 * 0.26)
        p.text(s[0], bx + (x1 - bx - _measure(s[0], F, 60) * hb / 1000) / 2, y + h1 * 0.55 - hb / 2, hb, on(a2))
        y += h1 + m * 0.02
        p.put(_off(p.word(t2, x0, y, x1, y + h1 * 1.05, 50), h1 * 0.012))
        y += h1 * 1.05 + m * 0.035
    else:
        h1 = H * (0.16 if not wide else 0.2)
        p.put(_off(p.word(t, x0, y, x1, y + h1, 50), h1 * 0.012))
        y += h1 + m * 0.035
    bot = H - mg
    g = m * 0.022
    cell = m / 210

    def picture(a, b, c, d, bg):
        p.box(a, b, c, d, bg)
        clip = _polys([[(a, b), (c, b), (c, d), (a, d)]])
        kind = ch(["head", "head", "head", "torus", "knot", "sphere", "shell", "heart"])
        dark, light_ = (ink, paper) if luminance(ink) < luminance(paper) else (paper, ink)
        q = min(c - a, d - b)
        if kind == "head":                                                    # near, and cut off by the lower edge
            hh = min((d - b) * 1.05, (c - a) * 1.5)
            bx = (a + c) / 2 - hh * 0.5, d - hh * 0.97, (a + c) / 2 + hh * 0.5, d + hh * 0.03
        else:
            bx = a + q * 0.03, b + q * 0.03, c - q * 0.03, d - q * 0.03
        _shaded(p, rng, kind, bx, cell, [dark, light_], clip, 0.0, 1.05)

    def panel(a, b, c, d, k):
        w, h = c - a, d - b
        q = min(w, h)
        if k == "arrow":
            _arrow(p, a, b, c, d, 0.13, ink, 0 if w > h * 0.8 else 1)
        elif k == "globe":
            p.box(a, b, c, d, a1)
            hb = p.fits(s[1], w * 0.86, q * 0.1)
            r = min(w * 0.4, (h - hb * 3) * 0.44)
            cx, cy = (a + c) / 2, b + (h - hb * 2.4) / 2
            for k_ in (1.0, 0.45):
                p.ring(cx, cy, r * k_, r, q * 0.018, on(a1))
            p.box(cx - q * 0.009, cy - r, cx + q * 0.009, cy + r, on(a1))
            for e in (-0.5, 0, 0.5):
                d_ = r * math.sqrt(1 - e * e)
                p.box(cx - d_, cy + e * r - q * 0.009, cx + d_, cy + e * r + q * 0.009, on(a1))
            p.text(s[1], cx - _measure(s[1], F, 60) * hb / 2000, d - hb * 1.9, hb, on(a1))
        elif k == "shout":                                                    # a card with a hard shadow
            o_ = q * 0.07
            p.box(a + o_, b + o_, c, d, ink)
            p.box(a, b, c - o_, d - o_, a2)
            L = s[2].split(" ")
            L = [L[0], " ".join(L[1:])] if len(L) > 1 else L
            hb = min([p.fits(t_, w * 0.8, h * 0.62 / len(L) / 1.3) for t_ in L])
            yy = b + (h - o_ - hb * (1.35 * len(L) - 0.35)) / 2
            for i, t_ in enumerate(L):
                p.text(t_, a + w * 0.07, yy + i * hb * 1.35, hb, on(a2))
            r = q * 0.05
            for e in (-1, 1):
                p.doc.add("Art", Shape(polygon([(c - o_ - r * 3, b + r * 2 - e * r), (c - o_ - r, b + r * 2 + e * r)], closed=False), stroke=on(a2), width=q * 0.014))
        elif k == "list":
            p.box(a, b, c, d, ink)
            hb = p.fits(s[3], w * 0.86, h * 0.2)
            p.text(s[3], a + w * 0.07, b + w * 0.07, hb, paper)
            n = min(5, int((h - hb - w * 0.2) / (hs * 1.6)))
            lines(tiny[6:6 + n], a + w * 0.07, d - w * 0.06 - n * hs * 1.55 + hs * 0.5, hs, paper)
            if w > m * 0.3:
                _chev(p, a + w * 0.55, d - w * 0.06 - hs * 1.4, c - w * 0.06, d - w * 0.06, a1)
        elif k == "dots":                                                     # full and empty circle, overlapping
            p.frame(a, b, c, d, lw)
            r = min(w * 0.24, h * 0.29, (h - hs * 4) * 0.45)
            cx, cy = (a + c) / 2, b + (h - hs * 2.4) / 2
            p.ring(cx + r * 0.62, cy, r, r, lw)
            p.put(_polys([_ell(cx - r * 0.62, cy, r, r, n=120)]))
            hb = p.fits(s[4], w * 0.8, hs)
            p.text(s[4], a + w * 0.08, d - hb * 2.1, hb)
        elif k == "wire":
            p.frame(a, b, c, d, lw)
            e = q * 0.07
            kind = ch(WIDE[:3] + ["funnel"] if w > h * 1.3 else ["torus", "sphere", "knot", "strip", "shell"] if w > h * 0.75 else ["hourglass", "vase", "spring"])
            wire.draw(p.doc, "Art", *wire.make(kind, rng), (a + e, b + e, c - e, d - e), ink, paper, m * 0.0026)
        elif k == "flat":
            p.box(a, b, c, d, ch([a1, a2]))
        elif k == "tone":
            p.box(a, b, c, d, a2)
            e = q * 0.12
            _tone(p, rng, a + e, b + e, c - e, d - e, on(a2))
        elif k == "up":                                                       # tall words, reading upwards
            L = s[5].split(" ")
            hb = min(w / (1.35 * len(L)), min(h / _measure(t_, F, 40) * 1000 for t_ in L))
            st = (w - hb * len(L)) / max(1, len(L) - 1) if len(L) > 1 else 0
            for i, t_ in enumerate(L):
                p.text(t_, a + i * (hb + min(st, hb * 0.5)), d, hb, up=True, tr=40)
    if wide:                                                                  # the picture first: it gets the biggest place
        q = (x1 - x0) * v(0.32, 0.4)
        L = rng.random() < 0.5
        big = (x0, y, x0 + q, bot) if L else (x1 - q, y, x1, bot)
        rest = (x0 + q + g, y, x1, bot) if L else (x0, y, x1 - q - g, bot)
    else:
        q, r = (x1 - x0) * v(0.5, 0.6), (bot - y) * v(0.55, 0.64)
        big, rest = (x0, y, x0 + q, y + r), (x0 + q + g, y, x1, y + r)
    B = [big] + _split(rng, *rest, ch([5, 6]) if wide else 3, g, m * 0.13)
    if not wide:
        B += _split(rng, x0, y + r + g, x1, bot, ch([3, 4]), g, m * 0.13)
    picture(*B[0], ch([a1, a2]))
    kinds = ["shout", "globe", "arrow", "wire", "list", "dots", "tone", "up", "flat"]
    for b in B[1:]:
        q = (b[2] - b[0]) / (b[3] - b[1])
        ok = [k for k in kinds if {"shout": q > 1.3, "globe": 0.55 < q < 1.5, "arrow": 0.6 < q < 1.7, "list": 0.5 < q < 2.4, "dots": 0.9 < q < 2, "tone": True, "up": q < 0.75, "flat": True, "wire": True}[k]]
        k = ok[0] if ok else "flat"
        if k in kinds:
            kinds.remove(k)
        panel(*b, k)
    seal(p.doc, W, H)
    title = f"Neo Brutalist Poster With Bold {t.title()} Title, Dithered Bust And Wireframe Shapes, Loud Color Blocks And Heavy Arrows, Modern Graphic Design"
    return p.doc, _out("brutal_neo", "Neo Brutalist Poster", title, ["Neo Brutalism Poster", "Bold Block Layout", "Dithered Statue Poster"], "Loud blocks, hard shadows and one shaded picture.", ["neo brutalism", "poster", "bold", "typography", "arrow", "dither", "blocks", "modern", "layout", "graphic design"], [ink, a1, a2], paper)


def brutal_photo(rng, W, H, pal=None):
    paper, ink = _colors(rng, DUO)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    mg = m * 0.045
    lw = m * 0.004
    hs = m * 0.022
    x0, x1, y0, y1 = mg, W - mg, mg, H - mg
    wide = W > H * 1.15
    s = rng.sample(SMALL, 5)
    t = ch([q for q in TITLES if " " not in q])
    dark, lit = (ink, paper) if luminance(ink) < luminance(paper) else (paper, ink)
    cell = m / ch([150, 190, 230])

    def picture(a, b, c, d):
        clip = _polys([[(a, b), (c, b), (c, d), (a, d)]])
        w, h = c - a, d - b
        kind = ch(["head", "head", "knot", "torus", "shell", "hills", "heart", "head", "saturn", "sphere"])
        p.box(a, b, c, d, dark)
        # light behind: a glow, a sinking fade or beams, in the same grain
        how = ch(["glow", "fade", "beams", "glow"])
        cx, cy, R = a + w * v(0.35, 0.65), b + h * v(0.3, 0.6), min(w, h)
        f = {"glow": lambda x, y: 0.72 - math.hypot(x - cx, y - cy) / (R * 0.75), "fade": lambda x, y: (y - b) / h * 0.62 - 0.05, "beams": lambda x, y: 0.36 * (0.5 + 0.5 * math.cos(math.atan2(y - cy, x - cx) * 14)) * (1.3 - math.hypot(x - cx, y - cy) / R)}[how]
        T = {(i, j): f((i + 0.5) * cell, (j + 0.5) * cell) for j in range(int(b / cell), int(d / cell) + 1) for i in range(int(a / cell), int(c / cell) + 1)}
        put = lambda P, c_: p.put(_clip(P, clip, AND), c_)
        wire.grain(put, T, cell, [dark, lit])
        if kind == "head":
            hh = min(h * 1.12, w * 1.3)
            bx = (a + c) / 2 - hh / 2, d - hh * 0.96, (a + c) / 2 + hh / 2, d + hh * 0.04
        elif kind == "hills":
            bx = a - w * 0.06, d - w * 0.62, c + w * 0.06, d + w * 0.02
        else:
            bx = a + R * 0.05, b + R * 0.05, c - R * 0.05, d - R * 0.05
        nets, vw = wire.make(kind, rng, True)
        lamp = (ch([-0.75, 0.75]), 0.5, 0.35)
        if kind == "hills":                                                   # the plain runs down to the lower edge
            q_ = wire._flat(nets, vw, bx, 1.0)
            low = max(z[1] for R_, _w, _s in q_ for r_ in R_ for z in r_)
            bx = bx[0], bx[1] + d - low + cell, bx[2], bx[3] + d - low + cell
        T = wire.tones(nets, vw, bx, cell, lamp, 1.0 if kind == "hills" else 0.94)
        E = {(x + e, y + g_) for x, y in T for e in range(-3, 4) for g_ in range(-3, 4) if e * e + g_ * g_ < 10}
        put(wire.rects(list(E), cell), dark)                                  # a dark rim parts it from the light behind
        wire.grain(put, T, cell, [dark, lit], 1.1, -0.02)
        p.frame(a, b, c, d, lw)

    def echo(a, b, c, h, n):                                                  # the title, with its shadows sliding out behind
        for i in range(n, 0, -1):
            P = p.word(t, a, b + i * h * 0.17, c, b + i * h * 0.17 + h, 45)
            p.put(P, paper)
            p.hollow(P, max(m * 0.0022, h * 0.012))
        P = p.word(t, a, b, c, b + h, 45)
        p.put(_off(P, h * 0.03), paper)
        p.put(P)
        return h * (1 + 0.17 * n)
    side = m * 0.13
    if wide:                                                                  # picture on one side, type on the other
        L = rng.random() < 0.5
        cut = W * v(0.5, 0.56)
        pic = (x0, y0, cut, y1) if L else (W - cut, y0, x1, y1)
        a, c = (cut + mg * 0.7, x1) if L else (x0, W - cut - mg * 0.7)
        picture(*pic)
        y = y0
        p.text(s[0], a, y, p.fits(s[0], (c - a) * 0.6, hs))
        p.text("%02d" % rng.randrange(1, 99), c, y, hs, right=True)
        y += hs * 1.6
        p.box(a, y, c, y + lw)
        y += m * 0.03
        y += echo(a, y, c, min(H * 0.24, (c - a) / _measure(t, F, 5) * 1700), ch([2, 3, 4])) + m * 0.03
        rest = (a, y, c, y1)
    else:
        y = y0
        _bars(p, rng, x0, y, x0 + m * 0.2, y + hs * 1.4, ink)
        p.text(s[0], x1, y + hs * 0.2, hs, right=True)
        y += hs * 2.1
        y += echo(x0, y, x1, min(H * 0.17, (x1 - x0) / _measure(t, F, 5) * 1500), ch([1, 2, 3])) + m * 0.025
        yb = H * v(0.7, 0.76)
        sx = x1 - side - mg * 0.4
        picture(x0, y, sx, yb)
        up = s[1].split(" ")
        lh = min(side / (len(up) * 1.25), min((yb - y) / _measure(q, F, 40) * 1000 for q in up) * 0.99)
        for i, q in enumerate(up):
            p.text(q, x1 - side + (side - lh * (1.25 * len(up) - 0.25)) / 2 + i * lh * 1.25, yb, lh, up=True, tr=40)
        rest = (x0, yb + m * 0.03, x1, y1)
    # small things in a row of cells
    a, b, c, d = rest
    p.box(a, b, c, b + lw)
    b += m * 0.02
    hb = p.fits(s[2], (c - a) * 0.72, (d - b) * 0.2)
    p.text(s[2], a, b, hb)
    r = hb * 0.5
    _spark(p, c - r * 2.4, b + r, r * 2.2, ink, r * 0.8)
    b += hb + m * 0.022
    n = ch([3, 4]) if not wide else 2
    ny = 2 if wide and d - b > (c - a) * 0.6 else 1
    g = m * 0.018
    ks = rng.sample(["globe", "eye", "tone", "coil", "sun", "torus", "grid", "chev", "disc"], n * ny)
    for q, k in enumerate(ks):
        i, j = q % n, q // n
        cw, chh = (c - a - g * (n - 1)) / n, (d - b - g * (ny - 1)) / ny
        A, B = a + i * (cw + g), b + j * (chh + g)
        C, D = A + cw, B + chh
        e = min(cw, chh) * 0.12
        inv = k in ("disc", "torus") or (k == "tone" and rng.random() < 0.5)
        fg, bg = (paper, ink) if inv else (ink, paper)
        if inv:
            p.box(A, B, C, D)
        else:
            p.frame(A, B, C, D, lw * 0.7)
        w = m * 0.0024
        x, y, R = (A + C) / 2, (B + D) / 2, min(cw, chh) / 2 - e
        k2 = max(1, min(3, int((cw - e) / (2 * R + e))))
        xs = [A + cw * (z + 0.5) / k2 for z in range(k2)]
        if k == "globe" or k == "disc":
            for z in xs:
                wire.draw(p.doc, "Art", *wire.make("sphere", rng), (z - R, y - R, z + R, y + R), fg, bg, w, 1.0)
        elif k == "eye":
            for z in xs:
                _eye(p, z, y, R, w * 1.2, fg, bg)
        elif k == "tone":
            _tone(p, rng, A + e, B + e, C - e, D - e, fg)
        elif k == "coil":
            hh = (chh - 2 * e) / 2.3
            _coil(p, A + e, B + e, C - e, B + e + hh, w * 1.2, fg)
            _coil(p, A + e, D - e - hh, C - e, D - e, w * 1.2, fg)
        elif k == "sun":
            for z in xs:
                _sun(p, z, y, R, w, fg)
        elif k == "torus":
            wire.draw(p.doc, "Art", *wire.make(ch(["torus", "knot", "strip"]), rng), (A + e, B + e, C - e, D - e), fg, bg, w, 1.0)
        elif k == "grid":
            _floor(p, A + e, B + e, C - e, D - e, w, fg, 0.25)
        elif k == "chev":
            z = (chh - 2 * e) / 5
            for y_ in range(3):
                _chev(p, A + e, B + e + y_ * 2 * z, C - e, B + e + y_ * 2 * z + z, fg, y_ == 1)
    if rng.random() < 0.7:
        p.wear(rng, 380)
    seal(p.doc, W, H)
    title = f"Brutalist Techno Poster With Dithered 3D Picture And Echo {t.title()} Title, Halftone Bitmap Portrait Bust, Wireframe Globe Icons, Y2K Rave Flyer"
    return p.doc, _out("brutal_photo", "Brutalist Dither Poster", title, ["Dithered Techno Poster", "Brutalist Rave Flyer", "Bitmap Portrait Poster"], "A big picture in square grain with heavy type round it.", ["brutalism", "dither", "bitmap", "poster", "techno", "rave", "y2k", "halftone", "typography", "graphic design"], [ink, paper], paper)


# ---------------------------------------------------------------- echo type
def _rows(p, rng, a, b, n, one, hol, dim=None):
    """The page full of two phrases, solid and hollow in turn."""
    W, H, m = p.W, p.H, p.m
    mg = m * 0.05
    gap = m * 0.045
    cw = (W - 2 * mg) if one else (W - 2 * mg - gap) / 2
    h = cw / max(_measure(a, F, 30), _measure(b, F, 30)) * 1000
    lead = h * rng.uniform(1.22, 1.4)
    n = max(3, int((H - 2 * mg + lead - h) / lead))
    lead = (H - 2 * mg - h) / (n - 1)
    from . import anim
    if anim.t() is not None:                                                  # in a video every line runs past, its neighbours the other way
        run = (anim.t() * anim.per_loop(13)) % 1.0 * 2 * (cw + gap)
        for r in range(n):
            y = mg + r * lead
            for c in range(-2, 5 if not one else 4):
                x = mg + c * (cw + gap) + (run if r % 2 else -run)
                if x > W or x + cw < 0:
                    continue
                P = p.word((a, b)[((r + c) if one else c) % 2], x, y, x + cw, y + h, 30)
                if hol == "all" or (hol == "turn" and (r + c) % 2) or (hol == "edge" and r not in (n // 2, n // 2 - 1)):
                    p.hollow(P, max(m * 0.0022, h * 0.035), dim)
                else:
                    p.put(P)
        return h
    for r in range(n):
        y = mg + r * lead
        for c in range(1 if one else 2):
            t = (a, b)[(r if one else c) % 2]
            x = mg + c * (cw + gap)
            P = p.word(t, x, y, x + cw, y + h, 30)
            if hol == "all" or (hol == "turn" and (r + c) % 2) or (hol == "edge" and r not in (n // 2, n // 2 - 1)):
                p.hollow(P, max(m * 0.0022, h * 0.035), dim)
            else:
                p.put(P)
    return h


def _say(rng):
    import unicodedata
    from . import params
    w = "".join(c for c in unicodedata.normalize("NFKD", params.get().word or "").upper() if c.isascii() and (c.isalnum() or c == " "))
    w = " ".join(w.split())[:24].strip()
    if w:
        L = w.split()
        return (w, w) if len(L) < 2 or len(w) < 12 else (" ".join(L[:len(L) // 2]), " ".join(L[len(L) // 2:]))
    return rng.choice(ECHO)


def echo_wire(rng, W, H, pal=None):
    paper, ink = _colors(rng, DUO)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    a, b = _say(rng)
    one = W < H * 1.2 or (W < H * 1.7 and max(len(a), len(b)) > 12 and rng.random() < 0.3)
    _rows(p, rng, a, b, 0, one, ch(["turn", "turn", "edge", "all"]))
    kind = ch(["torus", "funnel", "hourglass", "heart", "knot", "wave", "shell", "saturn", "spring", "head", "strip", "vase", "car", "hills"])
    nets, view = wire.make(kind, rng)
    big = v(0.72, 0.95)
    s = m * big
    if kind in ("wave", "car", "hills", "saturn"):
        s *= 1.3 if W > H * 1.2 else 1.05
    cx = W * ch([0.5, 0.5, 0.32, 0.68]) if W > H * 1.2 else W * 0.5
    cy = H * v(0.46, 0.56)
    cx = min(W - s / 2 - m * 0.02, max(s / 2 + m * 0.02, cx)) if s < W else W / 2
    wire.draw(p.doc, "Art", nets, view, (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), ink, paper, m * 0.0034)
    if rng.random() < 0.5 and W > H * 1.2:                                    # a small one of another kind across from it
        k2 = ch(["sphere", "torus", "cone"])
        q = m * 0.13
        x = W - m * 0.05 - q if cx < W / 2 else m * 0.05 + q
        y = m * 0.05 + q if rng.random() < 0.5 else H - m * 0.05 - q
        if abs(x - cx) > s / 2 + q:
            wire.draw(p.doc, "Art", *wire.make(k2, rng), (x - q, y - q, x + q, y + q), ink, paper, m * 0.0022)
    seal(p.doc, W, H)
    nm = {"funnel": "Gravity Well", "strip": "Twisted Strip", "hills": "Mountain", "saturn": "Ringed Planet", "head": "Head"}.get(kind, kind.title())
    title = f"Repeated Typography With Wireframe {nm}, {a.title()} Echo Type Poster, Bold Outline Text, Retro 3D Grid Object, Y2K Graphic Design"
    return p.doc, _out("echo_wire", f"Echo Type And Wire {nm}", title, ["Echo Typography Poster", f"Wireframe {nm} Poster", "Repeated Text Design"], "A phrase repeats, solid and hollow, behind a wireframe thing.", ["typography", "repeat", "wireframe", "echo", "poster", "bold", "outline", "y2k", "3d", nm.lower()], [ink, paper], paper)


def echo_warp(rng, W, H, pal=None):
    paper, ink = _colors(rng, DUO)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    from . import anim
    T = anim.t()                                                              # in a video: waves roll, the lens wanders, the roller and the rings turn
    a, b = _say(rng)
    how = ch(["wave", "wave", "bulge", "bulge", "tunnel", "cylinder", "flag", "pinch"])
    hol = ch(["turn", "turn", "none"])
    if how == "tunnel":                                                       # rings of type going down a hole
        t = a
        R0, k = math.hypot(W, H) * 0.56, v(0.76, 0.82)
        n = 13
        dx, dy = v(-0.1, 0.1) * W, v(-0.1, 0.1) * H
        for i in range(n):
            f = i / n
            R1, R2 = R0 * k ** i, R0 * k ** (i + 0.8)
            cx, cy = W / 2 + dx * (1 - (1 - f) ** 2), H / 2 + dy * (1 - (1 - f) ** 2)
            w = _measure(t + "  ", F, 30)
            reps = max(1, round(math.tau * (R1 + R2) / 2 / ((R1 - R2) * w / 1000)))
            o_ = i * 0.35 + (0.0 if T is None else (1 if i % 2 else -1) * T * math.tau / reps * max(1, round(reps * anim.seconds() / 45)))
            for q in range(reps):
                P = _dense(p.word(t, 0, 0, _measure(t, F, 30) / w * 1000, 1000, 30), 12)
                to = lambda x, y, q=q, o_=o_: (cx + (R1 + (R2 - R1) * y) * math.cos((q + x) / reps * math.tau + o_), cy + (R1 + (R2 - R1) * y) * math.sin((q + x) / reps * math.tau + o_))
                P = _bend(P, lambda x, y: to(x / 1000, y / 1000))
                if i % 2 and hol == "turn":
                    p.hollow(P, max(m * 0.0016, (R1 - R2) * 0.03))
                else:
                    p.put(P)
        p.put(_polys([_ell(W / 2 + dx, H / 2 + dy, R0 * k ** n * 1.0, R0 * k ** n, n=90)]))
    else:
        n = ch([7, 8, 9, 11])
        one = W < H * 1.2
        L = a if len(a) >= len(b) or a == b else b
        t = a + " " + b if not one and a != b else L
        ph, am, fr = v(0, 6), v(0.05, 0.1), v(0.8, 1.5)
        k = v(0.36, 0.52)
        e = -0.02
        ox = oy = roll = 0.0
        if T is not None:
            ph += math.tau * T * anim.per_loop(5)
            z = math.tau * T * anim.per_loop(9)
            ox, oy, roll = 0.15 * math.sin(z), 0.13 * math.sin(2 * z), (T * anim.per_loop(4)) % 1.0 * 2

        def to(x, y):                                                         # both from 0 to 1
            if how == "wave":
                return x, y + am * math.sin(math.tau * fr * x + ph) + am * 0.35 * math.sin(math.tau * fr * 2.1 * x + 2 * ph + y * 3)
            if how == "flag":
                q = math.tau * fr * (x + y * 0.5) + ph
                return x + 0.022 * math.sin(q), y + am * 1.1 * math.sin(q) * (0.5 + 0.5 * x)
            if how == "cylinder":                                             # wrapped on a roller: rows thin out above and below
                q = min(math.pi / 2, max(-math.pi / 2, (y - 0.5) * math.pi * 0.98))
                s = 0.78 + 0.22 * math.cos(q)
                return 0.5 + (x - 0.5) * s, 0.5 + 0.5 * math.sin(q)
            dx, dy = (x - 0.5 - ox) * 2, (y - 0.5 - oy) * 2
            r = math.hypot(dx * W / m, dy * H / m)
            R = 0.95
            if r >= R or r < 1e-9:
                return x, y
            u = r / R
            g = (u ** (1 - k * (1 - u) * 1.0) if how == "bulge" else u ** (1 + k * (1 - u) * 1.3)) / u
            return 0.5 + ox + dx * g / 2, 0.5 + oy + dy * g / 2
        extra = 2 if how in ("wave", "flag") or (T is not None and how == "cylinder") else 0
        for r in range(-extra, n + extra):
            dy_ = -roll if how == "cylinder" else 0.0
            y0, y1 = (r + 0.09 + dy_) / n * 1000, (r + 0.91 + dy_) / n * 1000
            if how == "cylinder" and (y1 < 4 or y0 > 996):
                continue
            s_ = 1000 * (0.02 if not extra or how == "cylinder" else e)
            P = _dense(p.word(t, s_, y0, 1000 - s_, y1, 30), 6)
            P = _bend(P, lambda x, y: (lambda q: (q[0] * W, q[1] * H))(to(x / 1000, y / 1000)))
            if hol == "turn" and r % 2:
                p.hollow(P, max(m * 0.0025, H / n * 0.028))
            else:
                p.put(P)
    seal(p.doc, W, H)
    nm = {"wave": "Wavy", "flag": "Rippling", "bulge": "Bulging", "pinch": "Pinched", "tunnel": "Tunnel", "cylinder": "Rolling"}[how]
    title = f"{nm} Repeated Typography, {a.title()} Kinetic Type Poster, Warped Bold Text Pattern, Retro Op Art Lettering, Modern Graphic Design"
    return p.doc, _out("echo_warp", f"{nm} Echo Type", title, ["Kinetic Typography Poster", "Warped Text Pattern", f"{nm} Repeated Text"], "A phrase repeats and bends over the whole page.", ["typography", "warp", "kinetic", "repeat", "echo", "poster", "bold", "text", "op art", nm.lower()], [ink, paper], paper)


#         paper, type, shades dark to light
GLOW = [("#F2EDE0", "#14121C", ["#14121C", "#E8322E", "#FFC23A", "#FFF6DC"]), ("#0B0B12", "#F4F1FF", ["#12083A", "#7A2FF0", "#FF5AB0", "#FFE9C8"]), ("#FF5A2A", "#1A0A12", ["#1A0A12", "#7A1238", "#FF8A5A", "#FFF0C8"]), ("#1230D8", "#F4F0FF", ["#060A3A", "#1230D8", "#5FC8FF", "#FFFFFF"]), ("#D8FF3A", "#0A1410", ["#0A1410", "#0F7A4A", "#8AF07A", "#FFFFE0"]), ("#FFC8DC", "#B0101E", ["#4A0614", "#D8182E", "#FF8AA0", "#FFF2F0"]), ("#0A1F1E", "#7AF0D0", ["#04100F", "#0F7A78", "#7AF0D0", "#FFFFFF"]), ("#EDEDEA", "#101012", ["#101012", "#5A5A62", "#B8B8BE", "#FFFFFF"]), ("#FFD21E", "#120C3A", ["#120C3A", "#3A2FD8", "#FF6AA8", "#FFF3B8"])]


def echo_grain(rng, W, H, pal=None):
    paper, ink, cols = _colors(rng, GLOW)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    a, b = _say(rng)
    one = W < H * 1.2
    _rows(p, rng, a, b, 0, one, ch(["turn", "edge", "turn", "all"]))
    kind = ch(["head", "head", "torus", "knot", "heart", "shell", "spring", "hourglass", "strip", "saturn", "vase", "sphere", "car"])
    cell = m / ch([120, 150, 190, 230])
    s = m * v(0.8, 0.96) * (1.25 if kind in ("car", "saturn") and W > H * 1.2 else 1)
    n = 1
    if n == 3:
        s = W / 3.1
    for i in range(n):
        cx, cy = W * (i + 0.5) / n if n > 1 else W * (0.5 if W < H * 1.2 else ch([0.5, 0.36, 0.64])), H * 0.5
        if kind == "head" and n == 1:
            hh = H * v(0.9, 1.0) if W > H * 1.2 else m * 1.15
            bx = (cx - hh / 2, H - hh * 0.97, cx + hh / 2, H + hh * 0.03)
        else:
            cx = min(W - s / 2 - m * 0.03, max(s / 2 + m * 0.03, cx)) if s < W * 0.94 else W / 2
            bx = (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2)
        nets, view = wire.make(kind, rng, True)
        if n == 3:
            view = wire.turn(0.5 + i * 1.0 + (math.pi / 2 - 1.5 if kind == "head" else 0), 0.35 if kind != "head" else 0.05, 0.2 if kind != "head" else 0)
        T = wire.tones(nets, view, bx, cell)
        E = set(T)
        halo = {(x + dx, y + dy) for x, y in E for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2) if abs(dx) + abs(dy) < 4}
        p.put(wire.rects(list(halo), cell), paper)                            # a rim of paper keeps it off the type
        wire.grain(p.put, T, cell, cols, 1.04, 0.0)
    seal(p.doc, W, H)
    nm = {"strip": "Twisted Strip", "saturn": "Ringed Planet"}.get(kind, kind.title())
    title = f"Dithered 3D {nm} Over Repeated Typography, {a.title()} Echo Type Poster, Bitmap Gradient Shading, Retro Pixel Grain, Y2K Graphic Design"
    return p.doc, _out("echo_grain", f"Echo Type And Dithered {nm}", title, ["Dithered 3D Poster", "Echo Typography Poster", f"Bitmap {nm}"], "Repeated type behind a solid shaded in square grain.", ["typography", "dither", "bitmap", "3d", "echo", "poster", "retro", "pixel", "gradient", nm.lower()], cols, paper)


WORDY = ("echo_wire", "echo_warp", "echo_grain")                               # these draw a typed word

STYLES = {"brutal_sheet": "Brutalist wireframe sheet", "brutal_neo": "Neo brutalist poster", "brutal_photo": "Brutalist dither poster", "echo_wire": "Echo type and wireframe objects", "echo_warp": "Echo type, bent and waving", "echo_grain": "Echo type and dithered 3D"}
GENERATORS = {"brutal_sheet": brutal_sheet, "brutal_neo": brutal_neo, "brutal_photo": brutal_photo, "echo_wire": echo_wire, "echo_warp": echo_warp, "echo_grain": echo_grain}
