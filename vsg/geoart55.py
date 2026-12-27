"""Messages from the visitors: brutalist sheets of a troubled mind, printed in square grain (own designs):
  signal_sheet  - heavy type, a picture in grain, strange signs, blacked-out lines and warnings
  signal_cmyk   - one great figure in four inks, out of register, true mixing of the inks
  black_light   - the visitor in glowing inks with saucers, beams and lightning round it
  red_string    - the wall of evidence: photographs, tape, notes and thread from pin to pin
  last_warning  - a page written full, line upon line, round something that looks back
  signal_code   - an alphabet from elsewhere, with rings pressed into a field"""
import math

import pyclipper as pc

from . import wordbank as _wb
from . import figures3, wire
from .core import Shape, luminance, mix, polygon, smooth_open
from .geoart import AND, SUB, _clip, _ell, _out, _polys
from .geoart5 import _off
from .geoart7 import _bend, _measure, _sweep, _word
from .geoart16 import _colors
from .geoart51 import F, Page, _bars, _chev, _cross, _eye, _tone
from .geoart53 import NAMES, RAMP, _halo, tone_groups
from .grain import level, rects
from .overprint import SC, _union
from .retro3d import seal

TAU = math.tau
LOUD = ["THEY ARE HERE", "DO NOT LOOK UP", "WAKE UP", "IT SEES YOU", "NOT FROM HERE", "WHO IS LISTENING", "THE SKY IS A SCREEN", "THE MOON IS A DOOR", "TRUST NO SIGNAL", "THEY NEVER LEFT", "WE ARE NOT ALONE", "OPEN YOUR EYES", "SOMETHING IS WRONG", "THE GRID IS ALIVE", "NOBODY IS HOME", "STAY AWAKE", "THEY KNOW", "LOOK BEHIND YOU", "IT WAS NEVER A DREAM", "THE LIGHTS CAME BACK"]
LOUD = _wb.later(LOUD, [q.strip() for q in """THE SKY BLINKED, WHO TURNED IT OFF, THE STARS ARE MOVING, ASK THE SATELLITES, THEY REWROTE IT, NOTHING ADDS UP, THE TAPE IS BLANK, WHAT WAS THAT SOUND, KEEP THE LIGHTS ON, IT FOLLOWED US HOME, THE WALLS LISTEN, NOT ON ANY MAP, THIS IS A TEST, THE DOOR WAS OPEN, REMEMBER THE HUM""".split(",")])
LOW = ["THEY WATCH FROM ABOVE", "WHO BUILT THE SKY", "COUNT THE LIGHTS", "NUMBERS DO NOT LIE", "ASK WHAT IS UNDER THE ICE", "THE STATIC IS TALKING", "I HEARD IT AGAIN AT 3 33", "THE BIRDS HAVE STOPPED", "SAME DREAM EVERY NIGHT", "ALL ROADS LEAD DOWN", "THE CLOCKS ARE WRONG", "WHY DID THE LIGHTS GO OUT", "THEY WEAR OUR FACES", "THE MAP HAS A HOLE IN IT", "IT HUMS IN THE WALLS", "DO NOT ANSWER THE DOOR", "THE SIGNAL REPEATS", "TELL NO ONE", "WE WERE THE EXPERIMENT", "WHERE DID THE HOUR GO", "THEY LEFT A MARK", "THE DESERT REMEMBERS", "READ IT BACKWARDS", "HE SAID HE WAS FROM ORION", "BURN THIS PAGE", "THE TRIANGLE HAS NO DOORS", "MY RADIO IS OFF AND IT STILL PLAYS"]
LOW = _wb.later(LOW, [q.strip() for q in """THE MOON WAS CLOSER THAT NIGHT, EVERY CAMERA LOOKED AWAY, THE PHONE RANG TWICE THEN NEVER, THE COWS KNOW MORE THAN THEY SAY, SOMEBODY ERASED TUESDAY, THE ELEVATOR HAS ONE MORE FLOOR, IT ONLY SHOWS UP ON FILM, THE LIGHTHOUSE ANSWERED BACK, WE COUNTED THIRTEEN STAIRS, THE FOG HAD CORNERS, ALL THE DOGS FACED NORTH, THE WEATHER MAN WINKED, THE LAKE HAS NO BOTTOM, THE TOWN IS NOT ON THE NEW MAPS, MY SHADOW LEFT FIRST, THE VENDING MACHINE KNEW MY NAME""".split(",")])
TAGS = ["CASE 0471", "SECTOR 9", "FILE LOST", "EXHIBIT B", "UNEXPLAINED", "LEVEL 7", "03 33 AM", "NO ORIGIN", "SIGNAL FOUND", "WITNESS 12", "ZONE BLACK", "SEALED", "COPY 2 OF 2", "NOT A BIRD", "SPECIMEN", "UNKNOWN"]
#         paper, ink, loud ink
DUO = [("#EDE7D6", "#101010", "#E8261E"), ("#0B0C0B", "#7CFF3A", "#FFFFFF"), ("#0A0A0C", "#F2F0EA", "#FF2A2A"), ("#C8FF2E", "#0C0F08", "#FF2E88"), ("#FF3A14", "#0C0808", "#FFF2DC"), ("#D9D6CE", "#1B2FC8", "#101018"), ("#101014", "#FF3AA8", "#4FF0FF"), ("#F4E9C8", "#0E3B2C", "#E8431E"), ("#B8B4AC", "#0D0D0F", "#5AE01E"), ("#14082A", "#B8FF3A", "#FF5AC8")]


def _loud(rng):
    """The words that shout: the user's own, if there are any."""
    import unicodedata
    from . import params
    w = "".join(c for c in unicodedata.normalize("NFKD", params.get().word or "").upper() if c.isascii() and (c.isalnum() or c == " "))
    return " ".join(w.split())[:32].strip() or rng.choice(LOUD)


def _glyph(rng, x, y, s, w):
    """One sign of the visitors: bars, bows, rings and points on a small frame."""
    R = []
    ch = rng.choice

    def bar(a, b, w=w):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        ex, ey = dx / L * w / 2, dy / L * w / 2
        R.append([(a[0] + nx - ex, a[1] + ny - ey), (b[0] + nx + ex, b[1] + ny + ey), (b[0] - nx + ex, b[1] - ny + ey), (a[0] - nx - ex, a[1] - ny - ey)])

    def bow(cx, cy, r, a0, a1):
        n = 22
        R.append([(cx + (r + w / 2) * math.cos(a0 + (a1 - a0) * i / n), cy + (r + w / 2) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)] + [(cx + (r - w / 2) * math.cos(a1 - (a1 - a0) * i / n), cy + (r - w / 2) * math.sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)])
    G = [-1, 0, 1]
    P = lambda i, j: (x + G[i] * s * 0.5, y + G[j] * s * 0.5)
    mirror = rng.random() < 0.5
    if rng.random() < 0.7:
        bar(P(1, 0), P(1, 2))
    for _ in range(ch([1, 2, 2, 3])):
        k = ch(["bar", "bar", "bow", "ring", "dot", "dot", "half"])
        if k == "bar":
            a, b = P(ch([0, 1]), ch([0, 1, 2])), P(ch([1, 2]), ch([0, 1, 2]))
            if a != b:
                bar(a, b)
                if mirror:
                    bar((2 * x - a[0], a[1]), (2 * x - b[0], b[1]))
        elif k == "bow":
            a = ch([0, 1, 2, 3]) * math.pi / 2
            bow(*P(1, ch([0, 1, 2])), s * ch([0.3, 0.45]), a, a + math.pi * ch([1, 1.5]))
        elif k == "ring":
            q = P(ch([0, 1, 2]), ch([0, 2]))
            bow(*q, s * 0.2, 0, TAU * 0.999)
        elif k == "dot":
            q = P(ch([0, 2]), ch([0, 1, 2]))
            R.append(_ell(q[0], q[1], w * 0.95, w * 0.95, n=16))
            if mirror:
                R.append(_ell(2 * x - q[0], q[1], w * 0.95, w * 0.95, n=16))
        else:
            q = P(1, ch([0, 1, 2]))
            bar((q[0] - s * 0.3, q[1]), (q[0] + s * 0.3, q[1]))
    return _union([r if pc.Orientation(r) else r[::-1] for r in _polys(R)])


def _line_of(p, rng, x0, y, x1, h, c, up=False):
    """A line of signs."""
    n = max(1, int((x1 - x0) / (h * 1.45)))
    st = (x1 - x0) / n
    for i in range(n):
        if up:
            p.put(_glyph(rng, y, x0 + (i + 0.5) * st, h * 0.9, h * 0.15), c)
        else:
            p.put(_glyph(rng, x0 + (i + 0.5) * st, y, h * 0.9, h * 0.15), c)


def _circles(p, rng, x, y, r, c, w=None):
    """Rings pressed into a field."""
    ch, v = rng.choice, rng.uniform
    w = w or r * 0.05
    k = ch([3, 4, 5, 6, 8])
    kind = ch(["moons", "petals", "spiral", "key", "star"])
    R = lambda X, Y, q, t=w: p.put(_clip(_polys([_ell(X, Y, q, q, n=80)]), _polys([_ell(X, Y, q - t, q - t, n=80)]), SUB), c)
    D = lambda X, Y, q: p.put(_polys([_ell(X, Y, q, q, n=50)]), c)
    a0 = v(0, 1)
    R(x, y, r)
    if kind == "moons":
        R(x, y, r * 0.62)
        D(x, y, r * 0.24)
        for i in range(k):
            a = a0 + i * TAU / k
            D(x + r * 0.81 * math.cos(a), y + r * 0.81 * math.sin(a), r * 0.115)
            R(x + r * 1.24 * math.cos(a), y + r * 1.24 * math.sin(a), r * 0.17)
    elif kind == "petals":
        for i in range(k):
            a = a0 + i * TAU / k
            R(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), r * 0.5)
        D(x, y, r * 0.1)
    elif kind == "spiral":
        for i in range(k):
            for q in range(9):
                a = a0 + i * TAU / k + q * 0.24
                D(x + r * (0.16 + 0.088 * q) * math.cos(a), y + r * (0.16 + 0.088 * q) * math.sin(a), r * (0.03 + 0.0085 * q))
    elif kind == "key":
        a = a0 * TAU
        L = r * 1.0
        q = (x + (r + L) * math.cos(a), y + (r + L) * math.sin(a))
        p.line(x + r * math.cos(a), y + r * math.sin(a), *q, w, c)
        R(q[0], q[1], r * 0.3)
        D(x, y, r * 0.42)
        for i in range(3):
            t = r * (1.25 + 0.2 * i)
            b = a + math.pi / 2
            p.line(x + t * math.cos(a), y + t * math.sin(a), x + t * math.cos(a) + r * 0.22 * math.cos(b), y + t * math.sin(a) + r * 0.22 * math.sin(b), w, c)
    else:
        P = [(x + r * 0.95 * math.cos(a0 + i * TAU * 2 / 5), y + r * 0.95 * math.sin(a0 + i * TAU * 2 / 5)) for i in range(5)] if k in (3, 5) else None
        if P:
            for i in range(5):
                p.line(*P[i], *P[(i + 1) % 5], w, c)
            R(x, y, r * 0.36)
        else:
            for z in range(3):                                                # triangles, each turned a little in the last
                q = r * 0.95 * 0.62 ** z
                Q = [(x + q * math.cos(a0 + z * 0.42 + i * TAU / 3), y + q * math.sin(a0 + z * 0.42 + i * TAU / 3)) for i in range(3)]
                for i in range(3):
                    p.line(*Q[i], *Q[(i + 1) % 3], w, c)
            D(x, y, r * 0.09)


def _lines(rng, words, w, h, tr=30):
    """Words set in lines that fill w x h as well as they can: [(line, height)]."""
    best = None
    L = words.split()
    for n in range(1, min(4, len(L)) + 1):
        def cut(i, k):
            if k == 1:
                yield [L[i:]]
                return
            for j in range(i + 1, len(L) - k + 2):
                for r in cut(j, k - 1):
                    yield [L[i:j]] + r
        for C in cut(0, n):
            T = [" ".join(q) for q in C]
            hs = [w / _measure(t, F, tr) * 1000 for t in T]
            tot = sum(hs) + 0.12 * sum(hs) * (n - 1) / n
            s = max(hs) / min(hs) + 1.3 * abs(math.log(tot / h))
            if best is None or s < best[0]:
                best = (s, T, hs, h / tot)
    _s, T, hs, k = best
    k = min(1.5, k)
    return [(t, q * k) for t, q in zip(T, hs)]


def _shout(p, rng, words, x0, y0, x1, h, c, look="flat", c2=None, under=None):
    """Heavy words filling a box. look: flat, hollow turns, or standing up as blocks."""
    y = y0
    for i, (t, q) in enumerate(_lines(rng, words, x1 - x0, h)):
        P = _off(p.word(t, x0, y, x1, y + q, 40), q * 0.008)
        if look == "block":
            d = p.m * 0.028
            S = _clip(_sweep(P, d, d), p.page, AND)
            p.put(_off(S, p.m * 0.003), under or p.paper)
            p.put(S, c2 or p.ink)
            cell = p.m / 190
            G = [(a, b) for a, b in _cells(S, cell) if level(a, b) < 0.42]
            p.put(_clip(rects(G, cell), S, AND) if G else [], mix(c2 or p.ink, p.paper, 0.5))
            p.put(_off(P, p.m * 0.0022), under or p.paper)
            p.put(P, c)
        elif look == "ghost":
            for e, g in ((-1, c2 or p.ink), (1, c2 or p.ink)):
                p.hollow([[(a + int(e * p.m * 0.012 * SC), b + int(e * p.m * 0.006 * SC)) for a, b in r] for r in P], p.m * 0.002, g)
            p.put(P, c)
        elif look == "turn" and i % 2:
            p.hollow(P, max(p.m * 0.0028, q * 0.026), c)
        else:
            p.put(P, c)
        y += q * 1.12
    return y - y0


def _cells(P, cell):
    from .grain import cells
    return cells(P, cell)


def _rough(rng, P, a):
    """A drawn line that is not quite steady."""
    return [(x + rng.uniform(-a, a), y + rng.uniform(-a, a)) for x, y in P]


def _scrawl(p, rng, x, y, rx, ry, w, c, turns=2.3):
    """Something circled in a hurry."""
    a0 = rng.uniform(0, TAU)
    n = int(26 * turns)
    P = [(x + rx * (1 + 0.05 * math.sin(3 * t + a0) + 0.022 * i / n * 3) * math.cos(t), y + ry * (1 + 0.07 * math.cos(2 * t + a0) + 0.02 * i / n * 3) * math.sin(t)) for i, t in ((i, a0 + i * TAU * turns / n) for i in range(n + 1))]
    p.doc.add("Art", Shape(smooth_open(P), stroke=c, width=w, cap="round"))


def _scrawl_arrow(p, rng, a, b, w, c):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    k = rng.uniform(-0.25, 0.25)
    mid = ((a[0] + b[0]) / 2 - dy * k, (a[1] + b[1]) / 2 + dx * k)
    p.doc.add("Art", Shape(smooth_open(_rough(rng, [a, mid, b], w * 0.4)), stroke=c, width=w, cap="round"))
    an = math.atan2(b[1] - mid[1], b[0] - mid[0])
    s = max(w * 5, L * 0.09)
    p.doc.add("Art", Shape(polygon([(b[0] - s * math.cos(an - 0.55), b[1] - s * math.sin(an - 0.55)), b, (b[0] - s * math.cos(an + 0.5), b[1] - s * math.sin(an + 0.5))], closed=False), stroke=c, width=w, cap="round", join="round"))


def _hand_text(p, t, x, y, h, c, a=0.0, mid=False):
    """Written with a marker. Gives its length."""
    from .geoart7 import _ink
    k = "permanent_marker"
    w = _measure(t, k, 25) * h / 1000
    P = _ink(_word(t, k, 0, 0, w, h, 25)[0])
    ox = -w / 2 if mid else 0
    ca, sa = math.cos(a), math.sin(a)
    p.put(_bend(P, lambda u, q: (x + (u + ox) * ca - q * sa, y + (u + ox) * sa + q * ca)), c)
    return w


def _plain(kind, rng, skin=None):
    """A figure for a print in one or two inks: a robe is always dark there."""
    nets, view = figures3.cult(kind, rng, skin)
    if kind == "hood":
        nets.mats = ["void" if q in ("purple", "red", "blue") else q for q in nets.mats]
    return nets, view


def _figure_box(kind, x0, y0, x1, y1, k=1.0):
    """Where a figure stands in a picture: aliens on its lower edge, the rest in the middle."""
    w, h = x1 - x0, y1 - y0
    if kind in figures3.BUSTS:
        s = min(h * 1.02, w * (1.32 if kind != "trio" else 0.98)) * k
        return (x0 + x1) / 2 - s / 2, y1 - s * 0.985, (x0 + x1) / 2 + s / 2, y1 + s * 0.02
    s = min(w, h) * 0.94 * k
    return (x0 + x1) / 2 - s / 2, (y0 + y1) / 2 - s / 2, (x0 + x1) / 2 + s / 2, (y0 + y1) / 2 + s / 2


def _picture(p, rng, x0, y0, x1, y1, cell, dark, lit, kind=None, back=None, frame=None, skin="lime", tones=None, made=None):
    """A picture in one ink: the thing with its own light, and behind it a sky, a grid, rays or static."""
    ch, v = rng.choice, rng.uniform
    kind = kind or ch(figures3.CULT)
    back = back or ch(["rays", "glow", "stars", "scan", "grid", "rings"])
    clip = _polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])
    put = lambda P, c: p.put(_clip(P, clip, AND), c)
    p.box(x0, y0, x1, y1, dark)
    w, h = x1 - x0, y1 - y0
    cx, cy, R = (x0 + x1) / 2, y0 + h * 0.42, min(w, h)
    f = {"rays": lambda x, y: 0.4 * (0.5 + 0.5 * math.cos(math.atan2(y - cy, x - cx) * 16)) * (1.4 - math.hypot(x - cx, y - cy) / R), "glow": lambda x, y: 0.8 - math.hypot(x - cx, y - cy) / (R * 0.72), "stars": lambda x, y: 0.42 * (y - y0) / h - 0.06, "scan": lambda x, y: 0.34 * (0.5 + 0.5 * math.sin(y / cell * 0.9)) + 0.16 * math.sin(x / R * 5 + y / R * 3), "grid": lambda x, y: 0.62 - 1.7 * abs(y - (y0 + h * 0.6)) / h, "rings": lambda x, y: 0.42 * (0.5 + 0.5 * math.cos(math.hypot(x - cx, y - cy) / R * 34))}[back]
    G = [(i, j) for j in range(int(y0 / cell), int(y1 / cell) + 1) for i in range(int(x0 / cell), int(x1 / cell) + 1) if f((i + 0.5) * cell, (j + 0.5) * cell) > level(i, j)]
    if G:
        put(rects(G, cell), lit)
    if back == "stars":
        for _ in range(int(60 * w * h / (R * R))):
            r = R * v(0.002, 0.007)
            put(_polys([_ell(v(x0, x1), v(y0, y1), r, r, n=8)]), lit)
    if back == "grid":                                                        # a floor running away
        hz = y0 + h * 0.66
        put(_polys([[(x0, hz), (x1, hz), (x1, y1), (x0, y1)]]), dark)
        for i in range(-12, 13):
            p_ = [(cx + i * w * 0.05, hz), (cx + i * w * 0.05 + R * 0.004, hz), (cx + i * w * 0.24 + R * 0.007, y1), (cx + i * w * 0.24 - R * 0.007, y1)]
            put(_polys([p_]), lit)
        for i in range(8):
            y = hz + (y1 - hz) * (i / 7) ** 1.9
            put(_polys([[(x0, y), (x1, y), (x1, y + R * 0.006), (x0, y + R * 0.006)]]), lit)
    if made:
        nets, view, where = made
    elif kind in GREEN:
        nets, view = _plain(kind, rng, skin)
    else:
        nets, view = _plain(kind, rng)
    S = wire.scan(nets, view, where if made else _figure_box(kind, x0, y0, x1, y1), cell)
    put(rects(list(_halo(S, 2)), cell), dark)
    T = wire.lit(S)
    D, W_ = {}, {}
    for q, o in S.items():                                                    # what is black stays black, what is white shines
        m = nets.mats[o[2]]
        m = m(min(1.0, max(0.0, o[3])), min(1.0, o[4])) if callable(m) else m
        (D if m in ("void", "black") else W_)[q] = T[q] * (0.22 if m in ("void", "black") else 1.25 if m in ("white", "steel", "acid", "yellow") else 1.02)
    wire.grain(put, W_, cell, [dark] + list(tones or ()) + [lit], 1.08, 0.02)
    if D:
        wire.grain(put, D, cell, [dark, lit], 0.8, -0.04)
    if frame:
        p.frame(x0, y0, x1, y1, frame, lit)
    return kind, S


def _marks(p, x0, y0, x1, y1, s, w, c):
    """Corner marks of a viewfinder."""
    for x, e in ((x0, 1), (x1, -1)):
        for y, g in ((y0, 1), (y1, -1)):
            p.box(min(x, x + e * s), min(y, y + g * w), max(x, x + e * s), max(y, y + g * w), c)
            p.box(min(x, x + e * w), min(y, y + g * s), max(x, x + e * w), max(y, y + g * s), c)


def _typed(p, rng, x0, y0, x1, y1, h, c, bars=0.45):
    """Lines of small type, much of it blacked out."""
    y = y0
    while y + h < y1:
        x = x0
        while x < x1 - h:
            if rng.random() < bars:
                w = min(x1 - x, h * rng.uniform(2, 9))
                p.box(x, y - h * 0.18, x + w, y + h * 1.18, c)
            else:
                t = rng.choice(rng.choice(LOW).split())
                w = _measure(t, F, 60) * h / 1000
                if x + w > x1:
                    p.box(x, y - h * 0.18, x1, y + h * 1.18, c)
                    break
                p.text(t, x, y, h, c)
            x += w + h * 0.6
        y += h * 1.75


NAME = NAMES["cult"]
GREEN = figures3.ALIENS + figures3.FOLK
KEYS = ["alien", "ufo", "conspiracy", "brutalism", "dither", "sci fi", "paranormal", "techno", "bitmap", "poster"]


def signal_sheet(rng, W, H, pal=None):
    paper, ink, hot = _colors(rng, DUO)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    mg = m * 0.035
    dark, lit = (ink, paper) if luminance(ink) < luminance(paper) else (paper, ink)
    cell = m / ch([150, 180, 210])
    x0, x1, y0, y1 = mg, W - mg, mg, H - mg
    lw = m * 0.004
    hs = m * 0.02
    loud = _loud(rng)
    look = ch(["flat", "turn", "block", "block", "ghost"])
    kind = ch(["grey"] * 4 + ["peace", "peace", "hood", "hood", "trio", "suit", "suit", "jar", "wave"] + list(figures3.CULT[8:]))
    wide = W > H * 1.15
    # a strip of small things over the top
    p.text(ch(TAGS), x0, y0, hs)
    _bars(p, rng, x0 + (x1 - x0) * 0.3, y0 - hs * 0.2, x0 + (x1 - x0) * 0.42, y0 + hs * 1.3, ink)
    _line_of(p, rng, x0 + (x1 - x0) * 0.48, y0 + hs * 0.55, x0 + (x1 - x0) * 0.8, hs * 1.15, ink)
    p.text("%02d %02d %02d" % (rng.randrange(1, 60), rng.randrange(1, 60), rng.randrange(1, 60)), x1, y0, hs, right=True)
    y = y0 + hs * 1.9
    p.box(x0, y, x1, y + lw)
    y += m * 0.018
    if wide:
        L = rng.random() < 0.5
        cut = (x1 - x0) * v(0.44, 0.52)
        px0, px1 = (x0, x0 + cut) if L else (x1 - cut, x1)
        tx0, tx1 = (px1 + mg * 0.7, x1) if L else (x0, px0 - mg * 0.7)
        pic = (px0, y, px1, y1)
        th = (y1 - y) * v(0.42, 0.52)
        got = _shout(p, rng, loud, tx0, y, tx1, th, hot if rng.random() < 0.45 else ink, look, ink)
        rest = (tx0, y + got + m * 0.035, tx1, y1)
    else:
        th = (y1 - y) * v(0.2, 0.27)
        got = _shout(p, rng, loud, x0, y, x1, th, hot if rng.random() < 0.45 else ink, look, ink)
        ph = (y1 - y) * v(0.46, 0.52)
        pic = (x0, y + got + m * 0.03, x1, y + got + m * 0.03 + ph)
        rest = (x0, pic[3] + m * 0.03, x1, y1)
    kind, S = _picture(p, rng, *pic, cell, dark, lit, kind, None, lw)
    a, b, c, d = pic
    s = m * 0.05
    _marks(p, a + s * 0.45, b + s * 0.45, c - s * 0.45, d - s * 0.45, s, lw * 1.3, hot)
    if kind in GREEN and rng.random() < 0.6:                          # someone has marked it
        xs, ys = [q[0] for q in S], [q[1] for q in S]
        X, Y = (min(xs) + max(xs)) / 2 * cell, min(ys) * cell
        r = min(c - a, d - b)
        _scrawl(p, rng, X, Y + r * 0.27, r * 0.33, r * 0.26, m * 0.007, hot)
    t = ch(TAGS)
    th_ = hs * 1.1
    tw = _measure(t, F, 60) * th_ / 1000
    p.box(a, d - th_ * 2.1, a + tw + th_ * 1.5, d, hot)
    p.text(t, a + th_ * 0.75, d - th_ * 1.55, th_, paper if abs(luminance(hot) - luminance(paper)) > 0.3 else ink)
    # the rest in cells
    a, b, c, d = rest
    if d - b > m * 0.08:
        g = m * 0.018
        nx = 3 if c - a > m * 0.75 else 2
        ny = max(1, min(3, round((d - b) / (m * 0.17))))
        cw, chh = (c - a - g * (nx - 1)) / nx, (d - b - g * (ny - 1)) / ny
        ks = []
        while len(ks) < nx * ny:
            ks += rng.sample(["typed", "circle", "signs", "eye", "warn", "tone", "wave", "tri", "typed", "chev", "big"], 11)
        for q in range(nx * ny):
            A, B = a + (q % nx) * (cw + g), b + (q // nx) * (chh + g)
            C, D = A + cw, B + chh
            k = ks[q]
            e = min(cw, chh) * 0.12
            inv = rng.random() < 0.35 and k not in ("typed", "warn", "big")
            fg, bg = (paper, ink) if inv else (ink, paper)
            if inv:
                p.box(A, B, C, D, ink)
            elif k not in ("typed", "warn", "big"):
                p.frame(A, B, C, D, lw * 0.7)
            X, Y, R = (A + C) / 2, (B + D) / 2, min(cw, chh) / 2 - e
            if k == "typed":
                _typed(p, rng, A, B, C, D, hs * 0.8, ink)
            elif k == "circle":
                n = max(1, min(3, int(cw / (chh * 0.95))))
                for i in range(n):
                    _circles(p, rng, A + cw * (i + 0.5) / n, Y, R * 0.68, fg)
            elif k == "signs":
                h = (chh - 2 * e) / 2.6
                for i in range(2):
                    _line_of(p, rng, A + e, B + e + h * (0.5 + 1.6 * i), C - e, h, fg)
            elif k == "eye":
                n = max(1, min(3, int(cw / (2.3 * R))))
                for i in range(n):
                    _eye(p, A + cw * (i + 0.5) / n, Y, R, m * 0.003, fg, bg)
            elif k == "warn":
                p.box(A, B, C, D, hot)
                on = paper if abs(luminance(hot) - luminance(paper)) > 0.3 else ink
                t = ch(LOW)
                _shout(p, rng, t, A + e, B + e, C - e, chh - 2 * e, on)
            elif k == "tone":
                _tone(p, rng, A + e, B + e, C - e, D - e, fg)
            elif k == "wave":                                                 # what the needle wrote
                P = []
                f1, f2 = v(8, 16), v(20, 40)
                for i in range(140):
                    t = i / 139
                    P.append((A + e + (cw - 2 * e) * t, Y + R * 0.92 * math.sin(f1 * t * TAU / 4) * math.sin(f2 * t) * math.exp(-((t - 0.5) / 0.3) ** 2)))
                p.doc.add("Art", Shape(polygon(P, closed=False), stroke=fg, width=m * 0.0032, join="round"))
                p.box(A + e, Y - lw * 0.2, C - e, Y + lw * 0.2, fg)
            elif k == "tri":
                for i in range(3):
                    r = R * (1.12 - 0.32 * i)
                    Q = [(X + r * math.cos(-math.pi / 2 + z * TAU / 3), Y + R * 0.2 + r * math.sin(-math.pi / 2 + z * TAU / 3)) for z in range(3)]
                    p.put(_clip(_polys([Q]), _off(_polys([Q]), -m * 0.0035), SUB), fg)
                _eye(p, X, Y + R * 0.22, R * 0.24, m * 0.002, fg, bg)
            elif k == "chev":
                z = (chh - 2 * e) / 5
                for i in range(3):
                    _chev(p, A + e, B + e + i * 2 * z, C - e, B + e + i * 2 * z + z, fg, i == 1)
            else:
                _shout(p, rng, ch(["333", "47", "9", "001", "777", "X", "13"]), A, B, C, chh, hot)
    p.wear(rng, 320)
    seal(p.doc, W, H)
    nm = NAME[kind]
    title = f"Brutalist Alien Conspiracy Poster, Dithered {nm} With {loud.title()} Typography, Secret File Symbols And Redacted Text, Paranormal Techno Art"
    return p.doc, _out("signal_sheet", f"Brutalist {nm} Poster", title, [f"Brutalist {nm} Poster", "Alien Conspiracy Poster", "Paranormal Techno Flyer"], "Heavy type, a picture in square grain, strange signs and blacked-out lines.", KEYS + [nm.lower()], [paper, ink, hot], paper)


# ---------------------------------------------------------------- four inks
INK = {"c": (0, 166, 230), "m": (236, 0, 140), "y": (255, 236, 0), "k": (28, 24, 34)}


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _inks(p, img, cell, slip, paper, clip=None):
    """A picture img(i, j) -> (r, g, b) in 0..1, or None, taken apart into four inks and laid down in square grain, every ink
    a little out of place. Where inks meet, the colour is their true mixture."""
    nx, ny = int(p.W / cell) + 1, int(p.H / cell) + 1
    pic = {}
    for j in range(-3, ny + 3):
        for i in range(-3, nx + 3):
            c = img(i, j)
            if c:
                k = 1 - max(c)
                k2 = max(0.0, (k - 0.34) / 0.66)
                pic[(i, j)] = tuple(max(0.0, 1 - z - 0.5 * k2 - 0.07) * 1.12 for z in c) + (k2 * 1.15,)       # a trace of ink is no ink: the colours stay clean
    pap = _hex(paper)
    G = {}
    off = {q: slip[q] for q in "cmyk"}
    for j in range(ny):
        for i in range(nx):
            s = ""
            for n, q in enumerate("cmyk"):
                o = pic.get((i - off[q][0], j - off[q][1]))
                if o and o[n] > level(i + (4 if n == 3 else 0), j):
                    s += q
            if s:
                G.setdefault(s, []).append((i, j))
    for s in sorted(G, key=len):
        c = [pap[z] for z in range(3)]
        for q in s:
            c = [c[z] * INK[q][z] / 255 for z in range(3)]
        P = rects(G[s], cell)
        p.put(_clip(P, clip, AND) if clip else P, "#%02X%02X%02X" % tuple(int(round(z)) for z in c))


def signal_cmyk(rng, W, H, pal=None):
    v, ch = rng.uniform, rng.choice
    paper = ch(["#FBF7EC", "#FBF7EC", "#FFFFFF", "#F4EEDC"])
    p = Page(W, H, paper, "#1C1822")
    m = p.m
    cell = m / ch([120, 145, 170])
    kind = ch(["grey"] * 5 + ["peace", "peace", "hood", "hood", "trio", "trio", "pyramid", "ufo", "skull", "foil", "brain", "moon", "eyehand", "shades", "pilot", "zen", "suit", "cat", "cowboy", "king", "triclops", "boombox", "wizard"])
    nets, view = figures3.cult(kind, rng, "lime" if kind in GREEN else None)
    wide = W > H * 1.15
    loud = _loud(rng)
    mode = ch(["full", "full", "rows", "side"]) if wide else ch(["full", "rows", "full"])
    if mode == "side":
        fx = W * ch([0.3, 0.7])
        box = _figure_box(kind, fx - m * 0.5, H * 0.03, fx + m * 0.5, H)
    else:
        top = H * ({"rows": 0.27, "full": 0.2}[mode] if wide else {"rows": 0.24, "full": 0.17}[mode])          # below the words
        box = _figure_box(kind, 0, top, W, H * (1.0 if kind in figures3.BUSTS else 0.96 if mode == "full" else 0.8))
    S = wire.scan(nets, view, box, cell)
    T = wire.lit(S)
    L2 = wire.lit(S, (0.95, -0.15, -0.12))
    R = dict(RAMP, lime=("#0A7A34", "#46DC46", "#D2FF78"), acid=("#4A9A0A", "#B4F02E", "#F4FF9A"), void=("#050308", "#0A0610", "#3A3560"))
    rgb = {}
    cache = {}

    def col(name):
        if name not in cache:
            cache[name] = [tuple(q / 255 for q in _hex(c)) for c in ("#140D38",) + tuple(R[name])]
        return cache[name]
    warm = ch([(1.0, 0.25, 0.65), (0.2, 0.75, 1.0), (1.0, 0.5, 0.15)])
    for q, o in S.items():
        n = nets.mats[o[2]]
        n = n(min(1.0, max(0.0, o[3])), min(1.0, o[4])) if callable(n) else n
        C = col(n)
        t = min(2.999, max(0.0, (T[q] * 1.1 + 0.05) * 3))
        i = int(t)
        a = tuple(C[i][z] + (C[i + 1][z] - C[i][z]) * (t - i) for z in range(3))
        k = max(0.0, min(0.8, (L2[q] - 0.35) * 1.5)) if n not in ("void", "black") else 0
        rgb[q] = tuple(a[z] * (1 - k) + warm[z] * k for z in range(3))
    E = _halo(S, 3)
    A, B = [tuple(q / 255 for q in _hex(c)) for c in ch([("#FFE23A", "#FF5AA8"), ("#FF8A3A", "#6A3FE0"), ("#5FE0F0", "#FF6AC0"), ("#FFF2A0", "#3FA8F0"), ("#FF5A5A", "#2A1F8A"), ("#FFFFFF", "#FFC83A"), ("#C8F5E8", "#3A5FE8")])]
    how = ch(["fade", "rays", "rings", "fade", "warp"])
    cx, cy = (box[0] + box[2]) / 2, box[1] + (box[3] - box[1]) * 0.3
    q1, q2 = v(0, 6), v(0, 6)

    def back(x, y):
        if how == "fade":
            t = y / H
        elif how == "rays":
            t = 0.5 + 0.5 * math.cos(math.atan2(y - cy, x - cx) * 14)
            t = t * 0.75 + 0.25 * y / H
        elif how == "rings":
            t = 0.5 + 0.5 * math.cos(math.hypot(x - cx, y - cy) / m * 26)
        else:
            t = 0.5 + 0.5 * math.sin(5 * y / m + 1.6 * math.sin(4 * x / m + q1) + q2)
        return tuple(A[z] + (B[z] - A[z]) * t for z in range(3))
    side = None
    if mode == "side":
        side = (W * 0.6, W) if fx < W / 2 else (0, W * 0.4)

    def img(i, j):
        if (i, j) in rgb:
            return rgb[(i, j)]
        if (i, j) in E:
            return (0.03, 0.02, 0.05)
        x, y = (i + 0.5) * cell, (j + 0.5) * cell
        if side and side[0] <= x <= side[1]:
            return None
        return back(x, y)
    d = ch([1, 1, 2])
    slip = {"c": (-d, 0), "m": (d, ch([0, 1])), "y": (0, -d), "k": (0, 0)}
    _inks(p, img, cell, slip, paper)
    ink = "#1C1822"
    cy_, mg_, ye = "#00A6E6", "#EC008C", "#FFEC00"
    s = m * 0.012

    def ghost(P, c=ink):                                                      # type in black, its colours slipped out under it
        P0 = lambda dx, dy: [[(a + int(dx * SC), b + int(dy * SC)) for a, b in r] for r in P]
        p.put(_off(P, m * 0.012), paper)
        a, b = P0(-s * 0.8, 0), P0(s * 0.8, s * 0.3)
        p.put(a, cy_)
        p.put(b, mg_)
        X = _clip(a, b, AND)
        p.put(X, "#%02X%02X%02X" % tuple(int(INK["c"][z] * INK["m"][z] / 255) for z in range(3)))
        p.put(P, c)
    if mode == "side":
        a, b = side[0] + m * 0.05, side[1] - m * 0.05
        y = m * 0.06
        for t, q in _lines(rng, loud, b - a, H * 0.62):
            ghost(p.word(t, a, y, b, y + q, 90))
            y += q * 1.14
        y += m * 0.02
        for _ in range(2):
            _line_of(p, rng, a, y + m * 0.03, b, m * 0.042, ink)
            y += m * 0.075
        _typed(p, rng, a, y, b, H - m * 0.12, m * 0.016, ink, 0.5)
        _bars(p, rng, a, H - m * 0.095, b - m * 0.26, H - m * 0.035, ink)
    elif mode == "rows":                                                      # the same words above and below, over the picture
        Ls = _lines(rng, loud, W - m * 0.08, H * 0.3)
        y = m * 0.04
        t, q = Ls[0]
        q = min(q, H * 0.2)
        ghost(p.word(t, m * 0.04, y, W - m * 0.04, y + q, 90))
        t, q = Ls[-1] if len(Ls) > 1 else (ch(TAGS), H * 0.12)
        q = min(q, H * 0.16)
        ghost(p.word(t, m * 0.04, H - m * 0.04 - q, W - m * 0.04, H - m * 0.04, 90))
    else:
        h = H * (0.11 if wide else 0.075)
        w = min(W * 0.9, _measure(loud, F, 40) * h / 1000)
        h = min(h, w / _measure(loud, F, 40) * 1000)
        ghost(p.word(loud, m * 0.05, m * 0.05, m * 0.05 + w, m * 0.05 + h, 90))
        p.box(W - m * 0.115, H * 0.27, W - m * 0.035, H * 0.88, paper)         # little signs up the side, on their own slip
        for i in range(6):
            p.put(_glyph(rng, W - m * 0.075, H * (0.325 + 0.1 * i), m * 0.05, m * 0.009), ink)
    if mode != "rows":                                                       # the printer's marks
        X, Y = (side[1] if side else W) - m * 0.07, H - m * 0.065
        if not side:
            p.box(X - m * 0.24, Y - m * 0.03, X + m * 0.035, Y + m * 0.03, paper)
        for i, c in enumerate((cy_, mg_, ye, ink)):
            p.put(_polys([_ell(X - i * m * 0.045, Y, m * 0.016, m * 0.016, n=40)]), c)
        _cross(p, X - m * 0.2, Y, m * 0.02, m * 0.0025, ink)
        p.ring(X - m * 0.2, Y, m * 0.013, m * 0.013, m * 0.0025, ink)
    seal(p.doc, W, H)
    nm = NAME[kind]
    title = f"CMYK {nm} Poster In Four Color Dither, Misregistered Riso Print With {loud.title()} Typography, Retro 3D Alien Conspiracy Brutalist Art"
    return p.doc, _out("signal_cmyk", f"CMYK {nm} Print", title, [f"CMYK {nm} Poster", "Misregistered Alien Print", "Four Color Dither Art"], "One figure in four inks, a little out of register.", KEYS + ["cmyk", "riso", nm.lower()], ["#00A6E6", "#EC008C", "#FFEC00", ink], paper)


# ---------------------------------------------------------------- glowing inks
#        black, skin (dark to light), beams, saucers, border top and bottom, clouds
GLOW = [("#07060F", ["#1F4A0A", "#7FE01E", "#E8FF3A", "#FDFFC0"], ["#FF3A8A", "#FFC0DC"], "#2F9AF0", ("#FF1E50", "#1E8AF0"), ["#4A8A0A", "#D8FF1E"]), ("#0A0418", ["#0A4A3A", "#1FD08A", "#8AFFB8", "#F0FFF0"], ["#8A3AFF", "#E0B8FF"], "#FF8A2E", ("#FF7A1E", "#B01EFF"), ["#6A1EC8", "#FF5AF0"]), ("#050510", ["#3A5A0A", "#A8E81E", "#F4FF6A", "#FFFFE0"], ["#1EC8FF", "#D0F8FF"], "#FF3AA8", ("#FFE01E", "#FF2E8A"), ["#0A5AC8", "#3AF0FF"]), ("#0C0310", ["#14501E", "#3AD84A", "#B8FF7A", "#FAFFE8"], ["#FFB01E", "#FFF0B8"], "#C03AFF", ("#3AF0A0", "#FF3A3A"), ["#A81E4A", "#FF8A3A"])]


def _bolt(rng, a, b, w):
    """A jagged bolt from a to b, thick at a."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    n = rng.choice([7, 8, 9])
    M = [(L * (i / n), (0.2 if i % 2 else -0.2) * L * rng.uniform(0.6, 1.1) * (1 - i / n * 0.5)) for i in range(1, n)]
    up = [(0, -w)] + [(t - L * 0.03, s - w * (1 - t / L) * 0.9) for t, s in M]
    dn = [(0, w)] + [(t + L * 0.03, s + w * (1 - t / L) * 0.9) for t, s in M]
    return [(a[0] + t * ux - s * uy, a[1] + t * uy + s * ux) for t, s in up + [(L, 0)] + dn[::-1]]


def black_light(rng, W, H, pal=None):
    bg, skin, beam, sau, (t1, t2), cl = _colors(rng, GLOW)
    p = Page(W, H, bg, "#FFFFFF")
    v, ch, m = rng.uniform, rng.choice, p.m
    cell = m / ch([170, 200, 230])
    b0, b1 = m * 0.028, m * 0.062
    inner = _polys([[(b1, b1), (W - b1, b1), (W - b1, H - b1), (b1, H - b1)]])
    put = lambda P, c: p.put(_clip(P, inner, AND), c)
    kind = ch(["grey", "grey", "hood", "trio", "peace", "peace", "wave", "rock", "shades", "phones", "suit", "treat", "cat", "cowboy", "king", "boombox", "triclops", "bloom"])
    gx = lambda f, region, c: (lambda G: put(_clip(rects(G, cell), region, AND) if region else rects(G, cell), c) if G else None)([(i, j) for i, j in (_cells(region, cell) if region else [(i, j) for i in range(int(W / cell) + 1) for j in range(int(H / cell) + 1)]) if f((i + 0.5) * cell, (j + 0.5) * cell) > level(i, j)])
    # sky: a glow behind the head, stars
    cx, cy = W / 2, H * 0.44
    gx(lambda x, y: 0.62 - math.hypot((x - cx) / (0.55 * W), (y - cy) / (0.62 * H)), None, mix(bg, beam[0], 0.62))
    for _ in range(int(120 * W * H / (m * m) / 1.5)):
        r = m * v(0.0012, 0.004)
        put(_polys([_ell(v(0, W), v(0, H * 0.8), r, r, n=8)]), "#FFFFFF")
    # saucers with their beams
    n = ch([2, 3, 4]) if W > H else ch([3, 4])
    spots = [(0.27, 0.2, 0.12), (0.75, 0.18, 0.135), (0.87, 0.42, 0.07), (0.13, 0.44, 0.065)][:n] if W > H else [(0.32, 0.14, 0.16), (0.7, 0.11, 0.18), (0.86, 0.3, 0.1), (0.15, 0.32, 0.1)][:n]
    for x, y, s in spots[::-1]:
        X, Y, s = W * x, H * y, m * s
        lean = (0.5 - x) * 0.7 + v(-0.15, 0.15)
        L = H * 0.95
        P = _polys([[(X - s * 0.16, Y + s * 0.1), (X + s * 0.16, Y + s * 0.1), (X + lean * L + s * 0.85, Y + L), (X + lean * L - s * 0.85, Y + L)]])
        put(P, mix(bg, beam[0], 0.32))
        gx(lambda x, y, Y=Y, L=L: 0.95 - (y - Y) / L * 1.15, P, beam[0])
        gx(lambda x, y, Y=Y, L=L: 0.75 - (y - Y) / L * 1.7, P, beam[1])
        a = -lean * 0.35
        E = lambda rx, ry, dy=0.0, k=70: [(X + rx * math.cos(q) * math.cos(a) - (ry * math.sin(q) + dy) * math.sin(a), Y + rx * math.cos(q) * math.sin(a) + (ry * math.sin(q) + dy) * math.cos(a)) for q in [z * TAU / k for z in range(k)]]
        put(_off(_union([r if pc.Orientation(r) else r[::-1] for r in _polys([E(s, s * 0.3), E(s * 0.52, s * 0.42, -s * 0.2)])]), m * 0.005, pc.JT_ROUND), bg)
        dome = _polys([E(s * 0.5, s * 0.42, -s * 0.2)])
        put(dome, mix(sau, "#FFFFFF", 0.3))
        gx(lambda x, y, X=X, s=s: 0.4 + (x - X) / s * 0.9, dome, mix(sau, bg, 0.5))
        hull = _polys([E(s, s * 0.3)])
        put(hull, sau)
        gx(lambda x, y, X=X, Y=Y, s=s: 0.32 + (x - X) / s * 0.4 + (y - Y) / s * 1.4, hull, mix(sau, bg, 0.62))
        gx(lambda x, y, X=X, Y=Y, s=s: 0.1 - (x - X) / s * 0.45 - (y - Y) / s * 1.7, hull, mix(sau, "#FFFFFF", 0.65))
        for q in range(9):
            t = math.pi * (0.06 + 0.88 * q / 8)
            u, w_ = s * 0.8 * math.cos(t), s * 0.185 * math.sin(t)
            put(_polys([[(X + (u + s * 0.062 * math.cos(z)) * math.cos(a) - (w_ + s * 0.045 * math.sin(z)) * math.sin(a), Y + (u + s * 0.062 * math.cos(z)) * math.sin(a) + (w_ + s * 0.045 * math.sin(z)) * math.cos(a)) for z in [k * TAU / 24 for k in range(24)]]]), "#FFFFFF")

    def cloud(x, y, s):
        C = [(x + dx * s, y + dy * s, r * s) for dx, dy, r in ((-1.15, 0.12, 0.5), (-0.5, -0.22, 0.66), (0.25, -0.34, 0.78), (1.0, 0.0, 0.58), (0.4, 0.2, 0.6), (-0.5, 0.25, 0.55))]
        O = _union(_polys([_ell(a, b, r, r, n=60) for a, b, r in C]))
        put(_off(O, m * 0.006, pc.JT_ROUND), bg)
        put(O, cl[1])
        for a, b, r in C:
            gx(lambda X, Y, a=a, b=b, r=r: ((Y - b) / r * 0.62 + (X - a) / r * 0.24 + 0.02), _clip(_polys([_ell(a, b, r, r, n=60)]), O, AND), bg)
    for _ in range(ch([2, 3])):
        cloud(v(0.05, 0.95) * W, v(0.12, 0.5) * H, m * v(0.07, 0.12))
    # the visitor
    R = dict(RAMP)
    lime = tuple(skin[1:])
    R.update(lime=lime, acid=(skin[1], skin[2], "#FFFFFF"), green=(skin[0], skin[1], skin[2]), void=(bg, mix(bg, beam[0], 0.25), mix(bg, beam[0], 0.6)), blue=(mix(sau, bg, 0.5), sau, "#FFFFFF"), purple=(mix(sau, bg, 0.7), sau, mix(sau, "#FFFFFF", 0.6)), red=(mix(t1, bg, 0.6), t1, mix(t1, "#FFFFFF", 0.6)))
    nets, view = figures3.cult(kind, rng, "lime")
    box = _figure_box(kind, W * 0.5 - m * 0.62, H * (0.16 if W > H else 0.2), W * 0.5 + m * 0.62, H - b1)
    S = wire.scan(nets, view, box, cell)
    put(rects(list(_halo(S, 3)), cell), bg)
    tone_groups(put, S, nets, cell, skin[0] if rng.random() < 0.3 else bg, beam[0], 1, R)
    for x in ([0.06, 0.22, 0.79, 0.95] if W > H else [0.08, 0.3, 0.72, 0.94]):
        cloud(x * W + v(-0.03, 0.03) * W, H - b1 - m * v(0.0, 0.07), m * v(0.09, 0.14))
    # the border in two glowing inks, and lightning off its corners
    O = _clip(_polys([[(b0, b0), (W - b0, b0), (W - b0, H - b0), (b0, H - b0)]]), inner, SUB)
    B = [_bolt(rng, (b1 * (0.8), b1 * 0.8), (W * v(0.2, 0.27), H * v(0.2, 0.3)), m * 0.036), _bolt(rng, (W - b1 * 0.8, b1 * 0.8), (W * v(0.73, 0.8), H * v(0.2, 0.3)), m * 0.036), _bolt(rng, (b1 * 0.8, H - b1 * 0.8), (W * v(0.2, 0.28), H * v(0.68, 0.78)), m * 0.036), _bolt(rng, (W - b1 * 0.8, H - b1 * 0.8), (W * v(0.72, 0.8), H * v(0.68, 0.78)), m * 0.036)]
    Q = [r if pc.Orientation(r) else r[::-1] for r in _polys(B)]
    Q = _clip(_union(Q), _polys([[(b0, b0), (W - b0, b0), (W - b0, H - b0), (b0, H - b0)]]), AND)
    p.put(_clip(_off(Q, m * 0.006), inner, AND), bg)
    A = _clip(_clip(O, p.page, AND), Q, pc.CT_UNION)
    p.put(A, t1)
    G = [(i, j) for i, j in _cells(A, cell) if ((j + 0.5) * cell / H - 0.5) * 2.6 + 0.5 > level(i, j)]
    p.put(_clip(rects(G, cell), A, AND), t2)
    seal(p.doc, W, H)
    nm = NAME[kind]
    title = f"Blacklight {nm} Poster With Flying Saucers And Neon Beams, Glowing Fluorescent Dither, Retro 90s Psychedelic UFO Wall Art, Lightning Border"
    return p.doc, _out("black_light", f"Blacklight {nm} Poster", title, [f"Blacklight {nm} Poster", "Neon UFO Poster", "Retro 90s Alien Art"], "A visitor in glowing inks with saucers, beams and lightning.", ["alien", "ufo", "blacklight", "neon", "fluorescent", "90s", "psychedelic", "dither", "retro", "poster", nm.lower()], [skin[1], beam[0], sau, t1], bg)


# ---------------------------------------------------------------- the wall
def red_string(rng, W, H, pal=None):
    v, ch = rng.uniform, rng.choice
    wall, dk, tone = _colors(rng, [("#B98A5A", "#7A5230", "#D8B080"), ("#2A2E33", "#14171A", "#4A5058"), ("#C9C2B0", "#8F8874", "#E8E2D2"), ("#3A4A3E", "#1C261F", "#5A7060"), ("#D8D2C4", "#A29A86", "#F0EBDD"), ("#4A1E1E", "#240C0C", "#7A3A34")])
    p = Page(W, H, wall, "#15131A")
    m = p.m
    red = ch(["#E0201E", "#E0201E", "#E0201E", "#FF2E88"])
    cell = m / 190
    G = [(i, j) for j in range(int(H / cell) + 1) for i in range(int(W / cell) + 1) if level(i, j) < 0.2 + 0.18 * math.sin(i * 0.05) * math.sin(j * 0.07)]
    p.put(rects(G, cell), mix(wall, tone, 0.5))
    G = [(i, j) for j in range(int(H / cell) + 1) for i in range(int(W / cell) + 1) if level(i, j) < 0.62 * (math.hypot((i * cell - W / 2) / (0.62 * W), (j * cell - H / 2) / (0.62 * H)) - 0.62)]
    if G:
        p.put(rects(G, cell), dk)
    # places for the papers: a loose grid
    nx = max(2, round(W / (m * 0.36)))
    ny = max(2, round(H / (m * 0.36)))
    cw, chh = W / nx, H / ny
    ks = []
    while len(ks) < nx * ny:
        ks += rng.sample(["photo", "photo", "photo", "photo", "note", "clip", "map", "note", "sketch"], 9)
    pins = []
    order = [(i, j) for j in range(ny) for i in range(nx)]
    rng.shuffle(order)
    kinds = rng.sample(sorted(set(figures3.CULT)), len(set(figures3.CULT)))
    kinds = ["grey", "ufo"] + [k for k in kinds if k not in ("grey", "ufo")]
    big = ch([(i, j) for i, j in order if 0 < i < nx - 1] or order)
    order.remove(big)
    order.append(big)
    seen = []
    for q, (i, j) in enumerate(order):
        k = "photo" if (i, j) == big else ks[q]
        x, y = (i + 0.5 + v(-0.1, 0.1)) * cw, (j + 0.5 + v(-0.1, 0.1)) * chh
        s = min(cw, chh) * (v(0.9, 1.08) if (i, j) != big else 1.42)
        a = v(-0.13, 0.13)
        w, h = s * v(0.76, 0.96), s * v(0.86, 1.04)
        x = min(W - w * 0.56, max(w * 0.56, x))                               # all of it on the wall
        y = min(H - h * 0.55, max(h * 0.57, y))
        ca, sa = math.cos(a), math.sin(a)
        Tn = lambda u, t, x=x, y=y, ca=ca, sa=sa: (x + u * ca - t * sa, y + u * sa + t * ca)
        quad = lambda x0, y0, x1, y1, T=Tn: _polys([[T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)]])
        p.put([[(X + int(m * 0.007 * SC), Y + int(m * 0.01 * SC)) for X, Y in r] for r in quad(-w / 2, -h / 2, w / 2, h / 2)], mix(wall, "#000000", 0.45))
        put = lambda P, c: p.put(P, c)
        ink = "#17141C"
        if k == "photo":
            pap = ch(["#F6F1E4", "#FFFFFF", "#EFE6D0"])
            put(quad(-w / 2, -h / 2, w / 2, h / 2), pap)
            e = w * 0.055
            x0, y0, x1, y1 = -w / 2 + e, -h / 2 + e, w / 2 - e, h / 2 - h * 0.19
            # the picture is made upright on a page of its own, then turned with the paper
            kind = kinds[len(seen) % len(kinds)] if (i, j) != big else ch(["grey", "grey", "peace", "hood", "trio"])
            seen.append(kind)
            duo = ch([("#17141C", "#EFE8D8"), ("#17141C", "#EFE8D8"), ("#10240F", "#C8FF6A"), ("#1A0F33", "#FFB8D8"), ("#0C1E3A", "#BFE8FF"), ("#2A0A0A", "#FFD0A0")])
            sub = Page(x1 - x0, y1 - y0, duo[0], duo[1])
            _picture(sub, rng, 0, 0, x1 - x0, y1 - y0, min(x1 - x0, y1 - y0) / 92, duo[0], duo[1], kind)
            put(quad(x0, y0, x1, y1), duo[0])
            for _n, L in sub.doc.layers:
                for sh in L:
                    sh.path = sh.path.map(lambda X, Y, x0=x0, y0=y0, T=Tn: T(X + x0, Y + y0))
                    p.doc.add("Art", sh)
            say = ch(["IT SAW ME", "WHO", "NOT A MASK", "3 33 AM", "LOOK AT THE EYES", "TAKEN 1987", "REAL", "SAME ONE", "WHY", "HE KNEW", "NO SHADOW", "COPY"])
            _hand_text(p, say, *Tn(-w * 0.42, h / 2 - h * 0.155), min(h * 0.085, w * 0.82 / _measure(say, "permanent_marker", 25) * 1000), ch([red, ink, "#1F3FB0"]), a)
            if (i, j) == big or rng.random() < 0.35:
                X, Y = Tn(v(-0.05, 0.05) * w, (y0 + y1) / 2 - h * 0.06)
                _scrawl(p, rng, X, Y, w * 0.3, h * 0.27, m * 0.006, red)
        elif k == "note":
            c = ch(["#FFE96A", "#FFB8D0", "#C8F0A0", "#F6F1E4", "#A8E0F5"])
            put(quad(-w / 2, -h / 2, w / 2, h / 2), c)
            L = rng.sample(LOW, 2)
            words = " ".join(L).split()
            y_, hh = -h * 0.4, h * 0.088
            line = ""
            for t in words + [None]:
                nxt = (line + " " + t).strip() if t else line
                if t is None or _measure(nxt, "permanent_marker", 25) * hh / 1000 > w * 0.86:
                    if y_ + hh > h * 0.45:
                        break
                    _hand_text(p, line, *Tn(-w * 0.43, y_), hh, ink if rng.random() < 0.75 else red, a)
                    y_ += hh * 1.45
                    line = t or ""
                else:
                    line = nxt
            for _ in range(2):
                yy = -h * 0.4 + hh * (1.18 + 1.45 * rng.randrange(0, 4))
                P = [Tn(-w * 0.42 + w * 0.8 * z / 6, yy + v(-1, 1) * h * 0.008) for z in range(7)]
                p.doc.add("Art", Shape(smooth_open(P), stroke=red, width=m * 0.004, cap="round"))
        elif k in ("clip", "map", "sketch"):
            c = ch(["#EDE6D2", "#E2DCCB", "#F4F0E6"])
            put(quad(-w / 2, -h / 2, w / 2, h / 2), c)
            sub = Page(w * 0.88, h * 0.88, c, ink)
            sw, sh_ = w * 0.88, h * 0.88
            sub.m = min(sw, sh_)
            if k == "clip":                                                   # a cutting from a paper
                y_ = _shout(sub, rng, ch(LOUD), 0, 0, sw, sh_ * 0.36, ink) + sh_ * 0.05
                sub.box(0, y_, sw, y_ + sh_ * 0.012, ink)
                _typed(sub, rng, 0, y_ + sh_ * 0.05, sw, sh_, sh_ * 0.036, ink, 0.4)
            elif k == "map":                                                  # heights, a grid, a cross
                q0 = [v(0, 6) for _ in range(3)]
                for z in range(1, 8):
                    r = sub.m * 0.085 * z
                    P = [(sw * 0.52 + r * (1 + 0.16 * math.sin(2 * t + q0[0]) + 0.1 * math.sin(3 * t + q0[1] + z * 0.12)) * math.cos(t), sh_ * 0.5 + r * (1 + 0.16 * math.sin(2 * t + q0[0]) + 0.1 * math.sin(3 * t + q0[1] + z * 0.12)) * math.sin(t)) for t in [b * TAU / 70 for b in range(70)]]
                    sub.put(_clip(_polys([P]), _off(_polys([P]), -sub.m * 0.007), SUB), "#7A8A6A" if z % 2 else "#5A6A8A")
                for z in range(1, 6):
                    sub.box(sw * z / 6, 0, sw * z / 6 + sub.m * 0.003, sh_, mix(c, ink, 0.4))
                    sub.box(0, sh_ * z / 6, sw, sh_ * z / 6 + sub.m * 0.003, mix(c, ink, 0.4))
                for e in (-1, 1):
                    sub.line(sw * 0.62 - sub.m * 0.07, sh_ * 0.38 - e * sub.m * 0.07, sw * 0.62 + sub.m * 0.07, sh_ * 0.38 + e * sub.m * 0.07, sub.m * 0.022, red)
                _hand_text(sub, ch(["HERE", "DIG", "HOLE", "LANDED"]), sw * 0.5, sh_ * 0.5, sh_ * 0.1, red, 0.0, True)
            else:
                _circles(sub, rng, sw * 0.36, sh_ * 0.4, sub.m * 0.24, "#1F2F8A")
                for z in range(4):
                    _line_of(sub, rng, 0, sh_ * (0.78 + 0.075 * z), sw, sh_ * 0.055, "#1F2F8A")
                _scrawl_arrow(sub, rng, (sw * 0.95, sh_ * 0.12), (sw * 0.66, sh_ * 0.34), sub.m * 0.016, red)
            for _n, L in sub.doc.layers:
                for sh in L:
                    sh.path = sh.path.map(lambda X, Y, w=w, h=h, T=Tn: T(X - w * 0.44, Y - h * 0.44))
                    p.doc.add("Art", sh)
        if rng.random() < 0.45:                                               # tape, or a pin
            for e in ((-1, 1) if rng.random() < 0.4 else (0,)):
                X, Y = Tn(e * w * 0.45, -h / 2)
                b = a + e * 0.7 + v(-0.1, 0.1)
                l_, t_ = w * 0.13, h * 0.036
                p.put(_polys([[(X + u * math.cos(b) - t * math.sin(b), Y + u * math.sin(b) + t * math.cos(b)) for u, t in ((-l_, -t_), (l_, -t_), (l_, t_), (-l_, t_))]]), "#F2E3A8")
        pins.append((Tn(v(-0.06, 0.06) * w, -h * 0.46), (i, j) == big))
    # thread from pin to pin
    hub = next(q for q, b in pins if b)
    P = [q for q, b in pins if not b]
    E = {(a, hub) for a in rng.sample(P, min(len(P), ch([5, 6, 7])))}
    for a in P:
        b = min((q for q in P if q != a), key=lambda q: math.dist(a, q) * v(0.7, 1.4))
        if rng.random() < 0.6 and (b, a) not in E:
            E.add((a, b))
    for a, b in E:
        sag = math.dist(a, b) * 0.035
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag)
        p.doc.add("Art", Shape(smooth_open([(a[0] + m * 0.004, a[1] + m * 0.007), (mid[0] + m * 0.004, mid[1] + m * 0.007), (b[0] + m * 0.004, b[1] + m * 0.007)]), stroke=mix(wall, "#000000", 0.5), width=m * 0.0032))
        p.doc.add("Art", Shape(smooth_open([a, mid, b]), stroke=red, width=m * 0.0042))
    for q, b in pins:
        r = m * (0.016 if b else 0.012)
        p.put(_polys([_ell(q[0] + r * 0.5, q[1] + r * 0.7, r, r * 0.9, n=30)]), mix(wall, "#000000", 0.55))
        p.put(_polys([_ell(q[0], q[1], r, r, n=30)]), mix(red, "#000000", 0.25))
        p.put(_polys([_ell(q[0] - r * 0.12, q[1] - r * 0.14, r * 0.8, r * 0.8, n=30)]), red)
        p.put(_polys([_ell(q[0] - r * 0.34, q[1] - r * 0.38, r * 0.24, r * 0.2, n=16)]), "#FFFFFF")
    seal(p.doc, W, H)
    title = "Alien Conspiracy Evidence Board With Red String, Dithered Photos Of UFOs And Visitors, Pinned Notes, Maps And Newspaper Clippings, Mystery Wall"
    return p.doc, _out("red_string", "Alien Evidence Board", title, ["Conspiracy Evidence Board", "Red String Wall", "UFO Investigation Board"], "Photographs, notes and maps pinned up and joined with red thread.", ["conspiracy", "evidence board", "red string", "alien", "ufo", "investigation", "mystery", "detective", "crime board", "dither"], [wall, red, "#F6F1E4"], wall)


# ---------------------------------------------------------------- written full
def last_warning(rng, W, H, pal=None):
    paper, ink, hot = _colors(rng, DUO)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    dark, lit = (ink, paper) if luminance(ink) < luminance(paper) else (paper, ink)
    cell = m / ch([150, 180, 210])
    kind = ch(["grey", "grey", "hood", "pyramid", "pyramid", "eyehand", "camera", "skull", "moon", "foil", "brain", "trio"])
    how = ch(["lines", "lines", "rings", "steps"])
    r0 = m * (0.36 if how != "rings" else 0.3)
    cx, cy = W * (0.5 if how == "rings" or W < H * 1.2 else ch([0.34, 0.5, 0.66])), H * v(0.47, 0.53)
    hand_ = rng.random() < 0.5
    face = "permanent_marker" if hand_ else F
    from .geoart7 import _dense, _ink
    if how == "rings":                                                        # it goes round and round
        R = r0 * 1.12
        i = 0
        while R < math.hypot(W, H) * 0.56:
            h = m * ch([0.026, 0.034, 0.046, 0.062])
            line = ""
            need = TAU * (R + h / 2)
            while _measure(line, face, 30) * h / 1000 < need * 0.98:
                line = (line + "  " + ch(LOW if rng.random() < 0.7 else LOUD)).strip()
            L = _measure(line + "  ", face, 30)
            P = _dense(_ink(_word(line, face, 0, 0, _measure(line, face, 30), 1000, 30)[0]), 60)
            o_ = v(0, TAU)
            c = hot if rng.random() < 0.18 else ink
            p.put(_bend(P, lambda x, y, R=R, h=h, L=L, o_=o_: (cx + (R + h * (1 - y / 1000)) * math.cos(x / L * TAU + o_), cy + (R + h * (1 - y / 1000)) * math.sin(x / L * TAU + o_))), c)
            R += h * 1.42
            i += 1
        p.put(_polys([_ell(cx, cy, r0, r0, n=140)]), dark)
        Q = _polys([_ell(cx, cy, r0 * 0.99, r0 * 0.99, n=140)])
        sub = Page(W, H, dark, lit)
        _picture(sub, rng, cx - r0, cy - r0, cx + r0, cy + r0, cell, dark, lit, kind, ch(["rays", "glow", "rings"]))
        for _n, L in sub.doc.layers:
            for sh in L:
                P = _polys_of(sh)
                p.put(_clip(P, Q, AND), sh.fill)
        p.ring(cx, cy, r0 * 1.02, r0 * 1.02, m * 0.008, hot)
    else:
        y = m * 0.02
        i = 0
        while y < H:                                                          # lines of every size right across the page
            h = m * ch([0.022, 0.03, 0.03, 0.044, 0.06, 0.09, 0.14] if how == "lines" else [0.03, 0.045, 0.07])
            big = h > m * 0.08
            t = (_loud(rng) if big else ch(LOUD)) if big or rng.random() < 0.3 else ch(LOW)
            line = t
            while _measure(line, face, 30) * h / 1000 < W * 1.02 and not big:
                line += "  " + ch(LOW)
            w = _measure(line, face, 30) * h / 1000
            if big:
                h *= (W * 0.97) / w
                w = W * 0.97
                if h > H * 0.24:
                    h = H * 0.24
            x = (W - w) / 2 if big else -m * v(0, 0.3)
            P = _ink(_word(line, face, x, y, x + w, y + h, 30)[0])
            c = hot if (big and rng.random() < 0.4) or rng.random() < 0.08 else ink
            bar = rng.random()
            if bar < 0.12 and not big:                                        # a line turned inside out
                p.box(0, y - h * 0.22, W, y + h * 1.22, ink)
                p.put(P, paper)
            elif big and bar < 0.35:
                p.hollow(P, max(m * 0.0026, h * 0.022), c)
            else:
                p.put(P, c)
                if not big and bar > 0.86:
                    X = v(0, 0.8) * W
                    p.box(X, y - h * 0.12, X + v(0.05, 0.2) * W, y + h * 1.12, ink)
            y += h * 1.42
            i += 1
        s = r0 * 2.0
        a, b = min(W - s * 0.52, max(s * 0.52, cx)), cy
        nets, view = _plain(kind, rng, "lime")
        S = wire.scan(nets, view, (a - s / 2, b - s / 2, a + s / 2, b + s / 2) if kind not in ("grey", "hood", "trio", "foil") else _figure_box(kind, a - s * 0.62, H - s * 1.25, a + s * 0.62, H), cell)
        p.put(rects(list(_halo(S, 6)), cell), paper)                          # the words keep away from it
        p.put(rects(list(_halo(S, 2)), cell), dark)
        T = wire.lit(S)
        D, L_ = {}, {}
        for q, o in S.items():
            n = nets.mats[o[2]]
            n = n(min(1.0, max(0.0, o[3])), min(1.0, o[4])) if callable(n) else n
            (D if n in ("void", "black") else L_)[q] = T[q] * (0.2 if n in ("void", "black") else 1.05)
        mid = [hot] if rng.random() < 0.6 else []
        wire.grain(p.put, L_, cell, [dark] + mid + [lit if luminance(lit) > 0.4 else mix(lit, "#FFFFFF", 0.5)], 1.1, 0.03)
        wire.grain(p.put, D, cell, [dark, lit], 0.8, -0.04)
        for _ in range(ch([2, 3, 4])):
            an = v(0, TAU)
            q = (a + math.cos(an) * s * 0.85, b + math.sin(an) * s * 0.62)
            e = (a + math.cos(an) * s * 0.55, b + math.sin(an) * s * 0.42)
            if 0 < q[0] < W and 0 < q[1] < H:
                _scrawl_arrow(p, rng, q, e, m * 0.011, hot)
        if kind in ("grey", "hood", "foil"):
            xs, ys = [q[0] for q in S], [q[1] for q in S]
            _scrawl(p, rng, (min(xs) + max(xs)) / 2 * cell, min(ys) * cell + s * 0.3, s * 0.36, s * 0.32, m * 0.008, hot)
    p.wear(rng, 300)
    seal(p.doc, W, H)
    nm = NAME[kind]
    title = f"Obsessive Text Poster With Dithered {nm}, Page Full Of Paranoid Alien Messages, Brutalist Typography Collage, Outsider Art Sci Fi Print"
    return p.doc, _out("last_warning", f"Paranoid {nm} Text Poster", title, [f"{nm} Text Poster", "Page Full Of Messages", "Outsider Art Typography"], "Line upon line of warnings round something that looks back.", KEYS + ["typography", "outsider art", nm.lower()], [paper, ink, hot], paper)


def _polys_of(sh):
    """The rings of a shape made here, back in the clipper's units."""
    out = []
    for c in sh.path.cmds:
        if c[0] == "M":
            out.append([])
        if c[0] in "ML":
            out[-1].append((int(c[1] * SC), int(c[2] * SC)))
    return [r for r in out if len(r) > 2]


# ---------------------------------------------------------------- the alphabet
def signal_code(rng, W, H, pal=None):
    paper, ink, hot = _colors(rng, DUO)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    dark, lit = (ink, paper) if luminance(ink) < luminance(paper) else (paper, ink)
    mg = m * 0.04
    lw = m * 0.004
    how = ch(["table", "field", "table", "disc"])
    cell = m / ch([150, 180, 210])
    if how == "field":                                                        # rings in the corn, seen from above
        q1, q2 = v(0, 6), v(0, 6)
        G = [(i, j) for j in range(int(H / cell) + 1) for i in range(int(W / cell) + 1) if 0.3 + 0.16 * math.sin(i * cell / m * 5 + q1) * math.sin(j * cell / m * 4 + q2) + 0.12 * ((i + j // 3) % 7 == 0) > level(i, j)]
        p.put(rects(G, cell), mix(paper, ink, 0.5))
        D = []
        for r, tries in ((0.27, 40), (0.17, 120), (0.1, 300), (0.055, 500)):
            for _ in range(tries):
                x, y, q = v(0.05, 0.95) * W, v(0.05, 0.95) * H, m * r * v(0.85, 1.1)
                if all(math.hypot(x - a, y - b) > (q + c) * 1.32 for a, b, c in D):
                    D.append((x, y, q))
        for i, (x, y, q) in enumerate(D):
            p.put(_polys([_ell(x, y, q * 1.12, q * 1.12, n=90)]), paper)
            _circles(p, rng, x, y, q * 0.9, hot if i % 4 == 1 else ink, q * 0.06)
        s = m * 0.24                                                          # and what made them
        x, y = W * ch([0.2, 0.8]), H * ch([0.24, 0.76])
        nets, view = _plain("ufo", rng)
        S = wire.scan(nets, wire.turn(0.2, 0.3, 0.15), (x - s, y - s, x + s, y + s), cell)
        p.put(_polys([_ell(x + s * 0.12, y + s * 0.62, s * 0.8, s * 0.26, n=80)]), mix(paper, ink, 0.75))
        p.put(rects(list(_halo(S, 2)), cell), dark)
        wire.grain(p.put, wire.lit(S), cell, [dark, hot, lit], 1.1, 0.03)
        what = "Crop Circle Field"
    elif how == "disc":                                                       # a disc of signs, ring in ring
        cx, cy, R = W / 2, H / 2, m * 0.47
        p.put(_polys([_ell(cx, cy, R, R, n=160)]), ink)
        r = R * 0.94
        i = 0
        while r > R * 0.46:
            h = R * v(0.085, 0.13)
            if i % 3 == 2:
                for q in range(48):
                    a = q * TAU / 48
                    p.line(cx + (r - h * 0.2) * math.cos(a), cy + (r - h * 0.2) * math.sin(a), cx + (r - h * (0.8 if q % 4 else 0.95)) * math.cos(a), cy + (r - h * (0.8 if q % 4 else 0.95)) * math.sin(a), m * 0.004, paper)
            else:
                n = int(TAU * (r - h / 2) / (h * 1.12))
                for q in range(n):
                    a = q * TAU / n
                    P = _glyph(rng, 0, 0, h * 0.68, h * 0.115)
                    p.put(_bend(P, lambda x, y, a=a, r=r, h=h: (cx + (r - h / 2) * math.cos(a) - x * math.sin(a) - y * math.cos(a), cy + (r - h / 2) * math.sin(a) + x * math.cos(a) - y * math.sin(a))), hot if rng.random() < 0.1 else paper)
            r -= h
            p.ring(cx, cy, r, r, m * 0.003, paper)
            r -= R * 0.012
            i += 1
        kind = ch(["grey", "grey", "pyramid"])
        q = r * 0.98
        Q = _polys([_ell(cx, cy, q, q, n=100)])
        nets, view = _plain(kind, rng, "lime")
        S = wire.scan(nets, view, _figure_box(kind, cx - q, cy - q * 0.9, cx + q, cy + q), cell * 0.8)
        put = lambda P, c: p.put(_clip(P, Q, AND), c)
        put(Q, dark)
        wire.grain(put, {k: t * (0.2 if (lambda n: (n(o[3], min(1.0, o[4])) if callable(n) else n))(nets.mats[S[k][2]]) in ("void", "black") else 1.1) for k, t in wire.lit(S).items() for o in (S[k],)}, cell * 0.8, [dark, lit], 1.05, 0.0)
        p.ring(cx, cy, q, q, m * 0.006, hot)
        for x in ((mg * 1.4, W - mg * 1.4) if W > H * 1.2 else ()):
            for i in range(7):
                p.put(_glyph(rng, x + m * 0.02 * (1 if x < W / 2 else -1), H * (0.14 + 0.12 * i), m * 0.062, m * 0.01), ink)
            _circles(p, rng, x + (W / 2 - R - mg) * 0.55 * (1 if x < W / 2 else -1), H * ch([0.2, 0.8]), m * 0.055, ink)
        what = "Alien Code Disc"
    else:                                                                     # a table with what we think they mean
        t = ch(["THEIR ALPHABET", "KNOWN SIGNS", "HOW TO READ IT", "SIGNAL DECODED", "THE FIRST MESSAGE"])
        th = min(H * 0.15, (W - 2 * mg) / _measure(t, F, 40) * 1000)
        p.put(_off(p.word(t, mg, mg, W - mg, mg + th, 40), th * 0.008))
        y0 = mg + th + m * 0.03
        n = ch([24, 28, 32, 40])
        w, h = W - 2 * mg, H - y0 - mg
        nx = max(3, round(math.sqrt(n * w / h * 0.9)))
        ny = max(3, round(n / nx))
        cw, chh = w / nx, h / ny
        MEAN = ["HOME", "FEAR", "SLEEP", "SKY", "US", "THEM", "RUN", "WATER", "DOOR", "MOTHER", "RETURN", "OPEN", "HUNGER", "LIGHT", "NOISE", "STAY", "BONE", "NAME", "NIGHT", "KEEP", "SEED", "COLD", "WATCH", "NEVER", "COUNT", "BELOW", "TEETH", "FIVE", "SOON", "GONE", "SALT", "EYE"]
        rng.shuffle(MEAN)
        px = rng.randrange(nx - 1) if nx > 3 else 0
        py = rng.randrange(ny - 1)
        for j in range(ny):
            for i in range(nx):
                if px <= i < px + 2 and py <= j < py + 2:
                    continue
                X, Y = mg + i * cw, y0 + j * chh
                k = rng.random()
                g = m * 0.006
                fg = ink
                if k < 0.16:
                    p.box(X + g, Y + g, X + cw - g, Y + chh - g, ink)
                    fg = paper
                elif k < 0.24:
                    p.box(X + g, Y + g, X + cw - g, Y + chh - g, hot)
                    fg = paper if abs(luminance(hot) - luminance(paper)) > 0.3 else ink
                else:
                    p.frame(X + g, Y + g, X + cw - g, Y + chh - g, lw * 0.6)
                s = min(cw, chh)
                p.put(_glyph(rng, X + cw / 2, Y + chh * 0.4, s * 0.37, s * 0.06), fg)
                hh = min(s * 0.095, cw * 0.8 / _measure(MEAN[(i + j * nx) % 32], F, 60) * 1000)
                if rng.random() < 0.18:
                    p.box(X + cw * 0.25, Y + chh * 0.8, X + cw * 0.75, Y + chh * 0.8 + hh * 1.2, fg)
                else:
                    t_ = MEAN[(i + j * nx) % 32]
                    p.text(t_, X + cw / 2 - _measure(t_, F, 60) * hh / 2000, Y + chh * 0.8, hh, fg)
        g = m * 0.006
        X, Y = mg + px * cw, y0 + py * chh
        _picture(p, rng, X + g, Y + g, X + 2 * cw - g, Y + 2 * chh - g, cell, dark, lit, ch(["grey", "grey", "hood", "trio", "peace"]), None, lw)
        what = "Alien Alphabet"
    p.wear(rng, 260)
    seal(p.doc, W, H)
    title = f"{what} With Strange Symbols And Crop Circles, Brutalist Sci Fi Poster With Dithered Alien, Secret Code Glyphs, Mysterious Extraterrestrial Writing"
    return p.doc, _out("signal_code", what, title, [what, "Alien Symbols Poster", "Extraterrestrial Writing"], "Signs from elsewhere, set out in order.", KEYS[:6] + ["symbols", "glyphs", "crop circles", "alphabet", "code"], [paper, ink, hot], paper)


STYLES = {"signal_sheet": "Alien conspiracy, brutalist poster", "signal_cmyk": "Alien conspiracy, CMYK misprint", "black_light": "Blacklight alien poster", "red_string": "Alien evidence board with red string", "last_warning": "Paranoid page full of warnings", "signal_code": "Alien alphabet and crop circles"}
GENERATORS = {"signal_sheet": signal_sheet, "signal_cmyk": signal_cmyk, "black_light": black_light, "red_string": red_string, "last_warning": last_warning, "signal_code": signal_code}
