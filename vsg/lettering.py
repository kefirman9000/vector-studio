"""A bold rounded display alphabet drawn as vector strokes (no font files needed).

Glyphs sit on a 6-unit-tall grid; text() lays a line out, fits it to a width and returns Shapes.
Strokes stay strokes (EPS-friendly); outline_doc() can merge them for sites that want outlines."""
import math

from . import fonts as _fonts

from .core import Path, Shape, smooth_open


def _A(cx, cy, rx, ry, a0, a1, n=None):
    n = n or max(6, int(abs(a1 - a0) / 12))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _S(pts):
    return ("smooth", pts)


SMOOTH_S = [(3.8, 0.9), (2.6, 0.05), (1.2, 0.1), (0.25, 1.0), (0.45, 2.2), (2.0, 2.95), (3.55, 3.7), (3.9, 5.0),
            (2.8, 5.95), (1.2, 5.95), (0.1, 5.0)]

# char: (advance width, [strokes]); a stroke is a point list or ("smooth", points)
G = {
    "A": (4, [[(0, 6), (2, 0), (4, 6)], [(0.75, 4), (3.25, 4)]]),
    "B": (4, [[(0, 0), (0, 6)], [(0, 0), (2.5, 0)] + _A(2.5, 1.5, 1.4, 1.5, -90, 90) + [(0, 3)],
              [(0, 3), (2.6, 3)] + _A(2.6, 4.5, 1.4, 1.5, -90, 90) + [(0, 6)]]),
    "C": (4, [_A(2.2, 3, 2.2, 3, -42, -318)]),
    "D": (4, [[(0, 0), (0, 6)], [(0, 0), (1.4, 0)] + _A(1.4, 3, 2.6, 3, -90, 90) + [(0, 6)]]),
    "E": (3.6, [[(3.6, 0), (0, 0), (0, 6), (3.6, 6)], [(0, 3), (3, 3)]]),
    "F": (3.6, [[(3.6, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]]),
    "G": (4.2, [_A(2.2, 3, 2.2, 3, -45, -360), [(4.4, 3), (2.4, 3)]]),
    "H": (4, [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]]),
    "I": (0, [[(0, 0), (0, 6)]]),
    "J": (3.4, [[(3.4, 0), (3.4, 4.3)] + _A(1.7, 4.3, 1.7, 1.7, 0, 180)]),
    "K": (4, [[(0, 0), (0, 6)], [(3.8, 0), (0, 3.7)], [(1.3, 2.5), (4, 6)]]),
    "L": (3.5, [[(0, 0), (0, 6), (3.5, 6)]]),
    "M": (5, [[(0, 6), (0, 0), (2.5, 4.2), (5, 0), (5, 6)]]),
    "N": (4, [[(0, 6), (0, 0), (4, 6), (4, 0)]]),
    "O": (4.4, [_A(2.2, 3, 2.2, 3, 0, 360)]),
    "P": (4, [[(0, 6), (0, 0), (2.4, 0)] + _A(2.4, 1.6, 1.6, 1.6, -90, 90) + [(0, 3.2)]]),
    "Q": (4.4, [_A(2.2, 3, 2.2, 3, 0, 360), [(2.9, 4.4), (4.5, 6.2)]]),
    "R": (4, [[(0, 6), (0, 0), (2.4, 0)] + _A(2.4, 1.6, 1.6, 1.6, -90, 90) + [(0, 3.2)], [(2.1, 3.2), (4, 6)]]),
    "S": (4, [_S(SMOOTH_S)]),
    "T": (4, [[(0, 0), (4, 0)], [(2, 0), (2, 6)]]),
    "U": (4, [[(0, 0), (0, 4)] + _A(2, 4, 2, 2, 180, 0) + [(4, 0)]]),
    "V": (4.2, [[(0, 0), (2.1, 6), (4.2, 0)]]),
    "W": (5.6, [[(0, 0), (1.4, 6), (2.8, 1.4), (4.2, 6), (5.6, 0)]]),
    "X": (4, [[(0, 0), (4, 6)], [(4, 0), (0, 6)]]),
    "Y": (4, [[(0, 0), (2, 3.1), (4, 0)], [(2, 3.1), (2, 6)]]),
    "Z": (4, [[(0, 0), (4, 0), (0, 6), (4, 6)]]),
    "0": (4, [_A(2, 3, 2, 3, 0, 360)]),
    "1": (2.2, [[(0, 1.2), (1.6, 0), (1.6, 6)]]),
    "2": (4, [_A(2, 1.9, 1.9, 1.9, 190, 375) + [(0, 6), (4, 6)]]),
    "3": (4, [_A(2, 1.55, 1.8, 1.55, 200, 450), _A(2, 4.4, 1.95, 1.6, -90, 160)]),
    "4": (4, [[(3, 6), (3, 0), (0, 4.2), (4.2, 4.2)]]),
    "5": (4, [[(3.8, 0), (0.6, 0), (0.3, 2.7)], _S([(0.3, 2.7), (1.8, 2.25), (3.6, 3.0), (4.0, 4.3), (3.3, 5.6), (1.8, 6), (0.1, 5.3)])]),
    "6": (4, [_S([(3.5, 0.4), (2.2, 0), (0.8, 0.8), (0.1, 3.0), (0.15, 4.4)]), _A(2, 4.1, 1.9, 1.9, 0, 360)]),
    "7": (4, [[(0, 0), (4, 0), (1.4, 6)]]),
    "8": (4, [_A(2, 1.5, 1.6, 1.5, 0, 360), _A(2, 4.4, 1.9, 1.6, 0, 360)]),
    "9": (4, [_A(2, 1.9, 1.9, 1.9, 0, 360), _S([(3.9, 1.9), (3.85, 4.0), (2.8, 5.7), (1.2, 6), (0.4, 5.6)])]),
    "%": (5, [_A(0.95, 1.1, 0.95, 1.1, 0, 360), _A(4.05, 4.9, 0.95, 1.1, 0, 360), [(4.4, 0), (0.6, 6)]]),
    "!": (0, [[(0, 0), (0, 4.0)], [(0, 5.9), (0, 5.95)]]),
    "-": (2.4, [[(0, 3.4), (2.4, 3.4)]]),
    "=": (3.2, [[(0, 2.5), (3.2, 2.5)], [(0, 4.1), (3.2, 4.1)]]),
    "+": (3.4, [[(0, 3.1), (3.4, 3.1)], [(1.7, 1.4), (1.7, 4.8)]]),
    "$": (4, [_S(SMOOTH_S), [(2, -0.7), (2, 6.7)]]),
    ".": (0, [[(0, 5.9), (0, 5.95)]]),
    "*": (3, [[(1.5, 0.2), (1.5, 3)], [(0.2, 0.9), (2.8, 2.3)], [(2.8, 0.9), (0.2, 2.3)]]),
    " ": (2.0, []),
}


def glyph(ch, stroke=1.0):
    """The glyph for ch at this stroke weight. A, 4 and % have small closed holes that a heavy stroke fills in,
    so they get wider and more open as the stroke gets heavier; G's crossbar gets shorter."""
    k = max(0.0, stroke - 1.3)
    if not k or ch not in "A4%G":
        return G.get(ch, G[" "])
    if ch == "G":                                     # a shorter crossbar keeps a heavy G from reading as a 6
        return (4.2, [_A(2.2, 3, 2.2, 3, -45, -360), [(4.4, 3.2), (min(3.5, 2.4 + 1.0 * k), 3.2)]])
    if ch == "A":
        adv = 4 + 1.8 * k
        y = min(5.0, 4 + 1.0 * k)                     # crossbar moves down to leave a bigger hole
        xl = adv / 2 * (1 - y / 6)
        return (adv, [[(0, 6), (adv / 2, 0), (adv, 6)], [(xl, y), (adv - xl, y)]])
    if ch == "4":
        x = 3 + 1.2 * k
        y = min(5.0, 4.2 + 0.7 * k)
        return (4 + 1.2 * k, [[(x, 6), (x, 0), (0, y), (x + 1.2, y)]])
    rx, ry = 0.95 + 0.7 * k, 1.1 + 0.5 * k             # %
    adv = 5 + 2.0 * k
    return (adv, [_A(rx, ry, rx, ry, 0, 360), _A(adv - rx, 6 - ry, rx, ry, 0, 360), [(adv - 0.6, 0), (0.6, 6)]])


def width(text, stroke=1.0):
    gap = stroke + 0.9
    return sum(glyph(c, stroke)[0] for c in text) + gap * max(0, len(text) - 1) + stroke


def measure(s, height, stroke=1.0, font=None, role=None):
    """Width in px of a line as text() would draw it (with the active font, if any)."""
    if font is not False:
        key = _fonts.pick(height, stroke, role=role)
        if key:
            return _fonts.measure(key, s, height * (1.05 if key in _fonts.TITLE_CASE else 1.0))
    return width(s.upper(), stroke) * height / 6.0


def text(s, cx, cy, height, max_width=None, color="#000000", stroke=1.0, slant=0.0, square=False, layer_shapes=None, font=None,
         role=None):
    """Lay out one line centered on (cx, cy). height = cap height in px. Returns (shapes, w, h).
    Uses the design's font pairing when one is active (font=False forces the built-in lettering)."""
    if font is not False and not square:
        key = _fonts.pick(height, stroke, role=role)
        if key:
            shapes, w, cap, _drawn = _fonts.text(key, s, cx, cy, height, max_width, color)
            if slant:                       # lean the letters the way the built-in lettering does
                k = slant * 0.9
                shapes = [Shape(sh.path.map(lambda x, y: (x + (cy - y) * k, y)), sh.fill, sh.stroke, sh.width, sh.cap, sh.join, sh.evenodd)
                          for sh in shapes]
            return shapes, w, cap
    _fonts.set_last(None)
    s = s.upper()
    u = height / 6.0
    w = width(s, stroke) * u
    if max_width and w > max_width:
        u *= max_width / w
        w = max_width
    gap = (stroke + 0.9) * u
    x = cx - w / 2 + stroke * u / 2
    top = cy - 3 * u
    out = []
    lw = stroke * u
    cap, join = ("butt", "miter") if square else ("round", "round")
    for ch in s:
        adv, strokes = glyph(ch, stroke)
        for st in strokes:
            smooth = isinstance(st, tuple)
            pts = st[1] if smooth else st
            P = [(x + (px + (6 - py) * slant) * u, top + py * u) for px, py in pts]
            if smooth:
                path = smooth_open(P)
            else:
                path = Path()
                path.M(*P[0])
                for p in P[1:]:
                    path.L(*p)
                if len(P) > 3 and math.dist(P[0], P[-1]) < 1e-6:
                    path.Z()
            out.append(Shape(path, stroke=color, width=lw, cap=("round" if ch in "!." else cap), join=join))
        x += adv * u + gap
    return out, w, 6 * u + lw
