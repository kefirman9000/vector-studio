"""Graffiti writing. Type a word (params.word) or get one of the everyday ones.
  graf_tag    - a quick tag in marker or spray can, with drips
  graf_throw  - a fat bubbly throw-up
  graf_piece  - sharp letters with fade, shine and block shadow
  graf_wild   - wildstyle: interlocking bars and arrows
  graf_double - a piece with a tag written across it
  graf_wall   - a wall full of tags"""
import math
import random

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _grad, _out, _page, _rot
from .geoart11 import _steps
from .geoart12 import Kit
from .geoart14 import TAU, pen, smooth
from .geoart17 import ALL
from .geoart19 import _union
from .metal2 import _flare, _join_all, _nib, _pos, _rows, _simple
from .metalfin import bounds, colours, dial, move, off, split, sway
from . import params
from .overprint import SC

SAY = ["FRESH", "LOUD", "NOODLES", "SUNDAY", "BOUNCE", "ZERO", "HELLO", "NEON", "JUICY", "DIZZY", "FUNKY", "WAVY", "SNACK", "TURBO", "GIGGLE", "ZIGZAG", "PICNIC", "MANGO", "FIZZ", "WOBBLE", "SO FRESH", "NO SLEEP", "HOT SAUCE", "GOOD VIBES", "LATE NIGHT",
       "BIG MOOD", "STAY WEIRD", "JUST DANCE", "DREAMER", "ECHO", "BLOCK PARTY", "RUSH HOUR", "PIXEL", "ROOFTOP", "SKATE", "BEATS", "LEMONADE", "YES", "WHATEVER", "KEEP GOING"]
#  hand letters, written the way a tag is: x to the right, y from 0 (top) to 1 (line)
HAND = {
    "A": [[(.0, 1.05), (.22, .3), (.36, -.05), (.5, .4), (.62, 1.0), (.74, 1.06)], [(.02, .68), (.4, .58), (.78, .6)]],
    "B": [[(.1, .0), (.12, .5), (.1, 1.0)], [(-.05, .08), (.3, -.08), (.5, .12), (.4, .38), (.14, .48), (.5, .55), (.58, .82), (.36, 1.04), (.0, 1.0)]],
    "C": [[(.64, .16), (.42, -.04), (.12, .22), (.04, .62), (.2, .98), (.48, .98), (.72, .78)]], "D": [[(.12, .02), (.14, .5), (.1, 1.0)], [(-.08, .06), (.35, -.06), (.64, .3), (.56, .78), (.25, 1.04), (-.04, .98)]],
    "E": [[(.62, .1), (.34, -.04), (.1, .16), (.2, .42), (.46, .46), (.16, .54), (.03, .8), (.22, 1.02), (.68, .88)]], "F": [[(.16, .0), (.14, .5), (.04, 1.12)], [(-.04, .08), (.3, .0), (.7, -.08)], [(.02, .5), (.3, .46), (.52, .4)]],
    "G": [[(.62, .12), (.36, -.04), (.08, .28), (.06, .72), (.28, 1.02), (.56, .86), (.58, .54)], [(.32, .58), (.58, .54), (.76, .58)]], "H": [[(.1, -.06), (.12, .5), (.04, 1.06)], [(.62, -.06), (.56, .5), (.6, 1.1)], [(-.04, .58), (.3, .48), (.74, .42)]],
    "I": [[(.18, -.02), (.18, .5), (.12, 1.04)], [(-.02, .06), (.18, .0), (.4, .0)], [(-.04, 1.02), (.14, 1.0), (.36, .94)]], "J": [[(.44, .0), (.46, .5), (.4, .92), (.18, 1.06), (-.04, .82)], [(.16, .04), (.44, .0), (.74, -.06)]],
    "K": [[(.12, -.06), (.12, .5), (.04, 1.06)], [(.66, -.04), (.36, .3), (.14, .5), (.4, .7), (.78, 1.12)]], "L": [[(.18, -.08), (.12, .5), (.08, .96), (.36, 1.0), (.72, .88)]],
    "M": [[(.0, 1.06), (.1, .4), (.18, -.02), (.34, .46), (.42, .66), (.56, .3), (.7, -.06), (.76, .5), (.86, 1.08)]], "N": [[(.02, 1.06), (.08, .4), (.12, -.02), (.34, .5), (.56, 1.0), (.6, .5), (.68, -.14)]],
    "O": [[(.42, -.02), (.14, .16), (.04, .58), (.24, .99), (.54, .9), (.66, .46), (.5, .06), (.26, .04)]], "P": [[(.14, .02), (.12, .5), (.04, 1.16)], [(-.06, .1), (.3, -.08), (.6, .12), (.5, .44), (.12, .56)]],
    "Q": [[(.42, -.02), (.14, .16), (.04, .58), (.24, .99), (.54, .9), (.66, .46), (.5, .06), (.26, .04)], [(.36, .7), (.6, 1.0), (.88, 1.12)]], "R": [[(.14, .02), (.12, .5), (.04, 1.08)], [(-.06, .1), (.3, -.08), (.58, .12), (.46, .42), (.14, .5), (.4, .7), (.8, 1.12)]],
    "S": [[(.64, .12), (.38, -.05), (.1, .14), (.2, .4), (.48, .58), (.52, .86), (.26, 1.04), (-.04, .88)]], "T": [[(.38, .0), (.34, .5), (.26, 1.12)], [(-.06, .12), (.3, .0), (.82, -.06)]],
    "U": [[(.06, -.04), (.04, .5), (.14, .92), (.34, .98), (.54, .74), (.62, .0)], [(.62, -.04), (.6, .6), (.74, 1.04)]], "V": [[(.0, -.04), (.14, .5), (.3, 1.04), (.46, .5), (.7, -.14)]],
    "W": [[(-.02, -.04), (.1, .6), (.2, 1.0), (.36, .6), (.42, .34), (.54, .74), (.64, 1.0), (.76, .5), (.94, -.14)]], "X": [[(-.02, .0), (.3, .48), (.7, 1.1)], [(.68, -.08), (.34, .46), (-.04, 1.08)]],
    "Y": [[(.02, -.04), (.12, .36), (.34, .48), (.56, .3), (.64, -.06)], [(.62, .0), (.48, .6), (.28, 1.14), (-.02, 1.2)]], "Z": [[(.02, .1), (.34, .0), (.68, .0), (.36, .5), (.02, .98), (.36, .96), (.78, .9)], [(.14, .52), (.36, .48), (.6, .46)]],
}
for _c in "0123456789!?&":
    if _c in ALL:
        HAND[_c] = [[q for i, q in enumerate(s) if i % max(1, len(s) // 9) == 0 or i == len(s) - 1] for s in ALL[_c]]

TAGS = ["graffiti", "street art", "urban", "hip hop", "spray paint", "lettering", "typography", "tag", "wall", "skate", "streetwear", "sticker", "90s"]


def _begin(rng, W, H, pal):
    c = colours(rng, pal)
    doc = Doc(W, H, c[0])
    doc.layer("Logo")
    k = Kit(doc, "Logo", "#000000")
    k.frame(W / 2, H / 2, min(W, H) * 0.3, None)
    return doc, k, c, _page(W, H)


def _words(rng, chars=HAND, join=8):
    return split(params.get().word, chars, join) or split(rng.choice(SAY), chars, join)


def _px(P):
    return _pos([[(int(x * SC), int(y * SC)) for x, y in r] for r in P])


def _circle(x, y, r, n=18):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def _brick(k, page, rng, W, H, c, line):
    """A wall behind it all."""
    h = min(W, H) / rng.choice([13, 16, 19])
    w, g = h * 2.6, h * 0.045
    k.put(page, line)
    T = {}
    for j in range(int(H / h) + 2):
        for i in range(-1, int(W / w) + 2):
            x, y = (i + 0.5 * (j % 2)) * w, j * h
            T.setdefault(rng.choice([0, 0, 0, 1, 2, 3]), []).append([(x + g, y + g), (x + w - g, y + g), (x + w - g, y + h - g), (x + g, y + h - g)])
    for q, R in T.items():
        k.put(_clip(_union(_px(R)), page, AND), mix(c, "#000000" if q in (1, 3) else "#FFFFFF", (0, 0.05, 0.05, 0.1)[q]))


# ---------------------------------------------------------------- hand style
def _tag(k, rng, text, x0, y0, s, tool, slant=0.18, rise=0.0, tail=None):
    """Write text from (x0, y0) s high. Returns the ink, the lines it was drawn along and where it ended."""
    v = rng.uniform
    wt, wild, fl = dial("weight"), dial("wild"), dial("wings")
    R, L = [], []
    w = {"chisel": 0.21, "round": 0.095, "can": 0.14, "mop": 0.19, "thin": 0.05}[tool] * wt
    if tail in ("under", "up") and HAND[text[-1]][-1][-1][1] < 0.8:            # only a letter that ends at its foot can run on
        tail = "bar"
    x = 0.0
    hop = v(0, TAU)
    for i, c in enumerate(text):
        if c == " ":
            x += 0.4
            continue
        first, last = i == 0, i == len(text) - 1
        z = (1.32 if first else 1.12 if last else 1.0) * (1 + 0.16 * wild * math.sin(i * 2.4 + hop))
        _sx, sy, st, _h = sway(i, wild)
        dy = 0.085 * wild * math.sin(i * 1.9 + hop * 2) + sy
        G = HAND[c]
        gw = max(a for q in G for a, _ in q)
        f = lambda a, b: (x + a * z + (slant + st) * (1 - b) * z, (b - 1) * z + dy - rise * (x + a))
        for j, q in enumerate(G):
            P = list(q)
            if last and j == len(G) - 1 and tail == "up":                             # the last stroke runs on
                a, b = P[-1]
                P += [(a + 0.3, b + 0.02), (a + 0.62, b - 0.22), (a + 0.8, b - 0.5 * fl)]
            if len(P) > 2 or True:
                (ax, ay), (bx, by) = P[0], P[1]                               # a flick where the hand comes in
                d = math.hypot(ax - bx, ay - by) or 1
                P[0] = (ax + (ax - bx) / d * 0.1 * fl, ay + (ay - by) / d * 0.1 * fl)
            Q = [f(a, b) for a, b in P]
            L.append(Q)
        x += (gw + v(0.02, 0.1) + 0.35 * w) * z
    if tail == "under":                                                       # and comes back under the word
        yb = 0.34
        a, b = L[-1][-1]
        L.append([(a, b), (a + 0.18, yb - rise * a - 0.02), (x * 0.72, yb + 0.02 - rise * x * 0.72), (x * 0.34, yb - 0.05 - rise * x * 0.34), (x * 0.02 - 0.1 * fl, yb + 0.04)])
    elif tail == "bar":
        for q in range(rng.choice([1, 1, 2])):
            L.append([(x * (0.02 + 0.12 * q), 0.3 + 0.17 * q - rise * x * 0.05), (x * 0.4, 0.24 + 0.17 * q - rise * x * 0.4), (x * (0.98 - 0.1 * q), 0.27 + 0.16 * q - rise * x)])
    T = lambda p: (x0 + p[0] * s, y0 + p[1] * s)
    out = []
    for Q in L:
        Q = [T(p) for p in Q]
        S = smooth(Q, False, 9) + [Q[-1]] if len(Q) > 2 else Q
        out.append(S)
        if tool == "chisel":
            R += _nib(k, S, w * s, -0.72)
        elif tool in ("round", "thin", "can"):
            R += pen(k, S, w * s)
        else:                                                                 # a mop: pressure comes and goes
            A, _p, B = _flare(S, w * s * 1.15, 0.0, 30, 0.72)
            R += _pos(k.poly(A + B[::-1])) + _pos(k.poly(_circle(*S[0], w * s * 0.56))) + _pos(k.poly(_circle(*S[-1], w * s * 0.56)))
    return _join_all([R]), out, x * s


def _drip(k, rng, U, amount, wide=1.0, long=1.0):
    """Paint that runs from the lower edges."""
    if amount < 0.05:
        return U
    x0, y0, x1, y1 = bounds(U)
    low = [(x, y) for r in U for i, (x, y) in enumerate(r) if r[i - 1][1] < y >= r[(i + 1) % len(r)][1]]
    D, h = [], y1 - y0
    for x, y in rng.sample(low, min(len(low), int(3 + 7 * amount))):
        w = min(h, 0.6 * k.U * SC) * rng.uniform(0.007, 0.012) * wide
        L = h * rng.uniform(0.05, 0.3) * amount ** 0.6 * long
        P = [(x - 2.2 * w, y - 2 * w), (x - w, y + 1.4 * w), (x - 0.7 * w, y + L)] + [(x + 1.2 * w * math.cos(t), y + L + 1.7 * w * math.sin(t)) for t in (math.pi * (1 - i / 10) for i in range(11))] + [(x + 0.7 * w, y + L), (x + w, y + 1.4 * w), (x + 2.2 * w, y - 2 * w)]
        D.append([(int(a), int(b)) for a, b in P])
    return _join_all([U, _pos(D)])


def _mist(rng, lines, w, many):
    """The fine spray that settles beside a can's line."""
    D = []
    for _ in range(many):
        S = rng.choice(lines)
        x, y = rng.choice(S)
        a, d = rng.uniform(0, TAU), abs(rng.gauss(0, 1)) * w * 1.25 + 0.3 * w
        r = w * rng.uniform(0.012, 0.035)
        D.append(_circle(x + d * math.cos(a), y + d * math.sin(a), r, 8))
    return D


#        ground, paint, second paint, wall?
INK = [("#F4F1EA", "#14131A", "#D8322E", 0), ("#F4F1EA", "#1F3FD0", "#14131A", 0), ("#17171C", "#FFFFFF", "#FF4FA0", 0), ("#FFD23F", "#17131A", "#FFFFFF", 0), ("#D8D4CC", "#C8202A", "#14131A", 1), ("#8A3A2A", "#F6F2E8", "#FFD23F", 1), ("#3A4650", "#7CF05A", "#FFFFFF", 1), ("#1E2A5A", "#FF8AC0", "#FFE24A", 0), ("#F07A3A", "#FFFFFF", "#17131A", 0), ("#BFE3DA", "#3A1F8A", "#FF4F7A", 0),
       ("#2A2A30", "#C9CED8", "#FF5A2E", 1), ("#F6B8C8", "#B0102E", "#FFFFFF", 0)]


def _place(k, layers, W, H, fx=0.84, fy=0.78):
    """Fit rough shapes to the page; returns them and the length of one unit."""
    from .metalfin import fit
    out, f = fit(layers, W, H, fx, fy)
    return out, f * k.U


def graf_tag(rng, W, H, pal=None):
    doc, k, (bg, c1, c2, wall), page = _begin(rng, W, H, INK)
    v, ch = rng.uniform, rng.choice
    lines = _words(rng)
    word = " ".join(lines)
    tool = ch(["chisel", "chisel", "chisel", "round", "can", "can", "mop", "mop"])
    rise, slant = v(0.0, 0.16), v(0.02, 0.32)
    R, L = [], []
    y = 0.0
    ws = []
    for j, q in enumerate(lines):
        tail = ch(["up", "under", "under", "bar", "bar", None]) if j == len(lines) - 1 else None
        if dial("wings") < 0.4:
            tail = None
        U, S, wd = _tag(k, rng, q, 0.35 * j, y, 1.0, tool, slant, rise, tail)
        R.append(U)
        L += S
        ws.append(wd)
        y += v(1.28, 1.42)
    x1 = max(ws)
    if rng.random() < 0.4 and dial("wings") > 0.4:                            # quotation marks
        for x, z in ((-0.32, 1), (ws[0] + 0.34, -1)):
            for q in (0, 0.14):
                P = [(x + q * z, -1.16 - rise * x), (x + q * z - 0.05, -0.92 - rise * x)]
                R.append(_nib(k, P, 0.1) if tool == "chisel" else pen(k, P, 0.08))
                L.append(P)
    del x1
    U = _join_all(R)
    P_ = [[(int((k.cx + x * k.U) * SC), int((k.cy + y * k.U) * SC)) for x, y in S] for S in L]
    out, s = _place(k, [(U,), (P_,)], W, H, 0.82, 0.74)
    U, P_ = out[0][0], [[(x / SC, y / SC) for x, y in r] for r in out[1][0]]
    if wall:
        _brick(k, page, rng, W, H, bg, mix(bg, "#000000", 0.35))
    w = {"chisel": 0.21, "round": 0.095, "can": 0.14, "mop": 0.19}[tool] * s * dial("weight")
    put = lambda P, c: P and k.put(_clip(P, page, AND), c)
    look = ch(["plain", "plain", "outline", "shadow", "cloud", "double"])
    ink_ = random.Random(rng.random())
    if look == "cloud":                                                       # a quick patch of colour first
        A = off(_simple_blob(U, 0.34 * s), 0.05 * s)
        put(A, mix(c2, bg, 0.25))
    if tool == "can":
        put(_union(_px(_mist(ink_, P_, w, int(1700)))), mix(c1, bg, 0.15))
        halo = [(off(U, w * 0.32 * (1 - i / 7)), mix(bg, c1, 0.16 * (i + 1) / 7)) for i in range(7)]
        if look != "cloud" and not wall:
            for P, c in halo:
                put(P, c)
    U = _drip(k, rng, U, dial("drips") * (1.0 if tool in ("mop", "can") else 0.55))
    if look == "shadow":
        d = 0.05 * s
        put(_join_all([move(U, d * i / 10, d * i / 10) for i in range(1, 11)]), c2)
    elif look in ("outline", "double"):
        put(off(U, 0.055 * s), c2)
        put(off(U, 0.03 * s), bg)
    put(U, c1)
    if look == "double" or (tool == "chisel" and rng.random() < 0.25):        # a light line inside the strokes
        put(_clip(off(U, -0.036 * s), move(off(U, -0.036 * s), 0.02 * s, 0.022 * s), SUB), mix(c1, "#FFFFFF" if luminance(c1) < 0.6 else c2, 0.6))
    nice = word.title()
    how = {"chisel": "Marker", "round": "Marker", "can": "Spray Paint", "mop": "Dripping Ink"}[tool]
    title = f"{nice} Graffiti Tag, {how} Handstyle Writing With Drips, Urban Street Art Lettering{' On Brick Wall' if wall else ''}"
    return doc, _out("graf_tag", f"{nice} Graffiti Tag", title, [f"{nice} Graffiti", "Street Tag Lettering", "Urban Handstyle"], f"The word {nice} written fast, like a tag on a wall.", TAGS + ["handstyle", "marker", word.lower()], [c1, c2], bg)


def _simple_blob(U, d):
    """A soft shape that holds everything."""
    return pc.SimplifyPolygons(off(off(U, d * 1.8), -d), pc.PFT_POSITIVE)


# ---------------------------------------------------------------- painting letters that lie over one another
#        ground, fade of the letters, outline, block shadow, outer line, patch, wall?
FILL = [("#F6F3EC", ["#FFE23A", "#FF9A1E", "#5FD03A"], "#111015", "#111015", "#FFFFFF", "#C9F0A0", 0), ("#F6F3EC", ["#7A2FE0", "#4F6BFF", "#35D8F0"], "#14102A", "#14102A", "#FFFFFF", "#D3B8FF", 0), ("#17181F", ["#35D8F0", "#B8F05A", "#FFE23A"], "#0A0A0E", "#C8246A", "#FFFFFF", "#3A2A6A", 0), ("#8A3A2A", ["#FFF6D8", "#FFC23A", "#F2602E"], "#17100E", "#2A1410", "#FFFFFF", "#5FC8D8", 1),
        ("#FFD23F", ["#FF4F9A", "#FF7A5A", "#FFFFFF"], "#1A1020", "#5A2AC8", "#FFFFFF", "#FFFFFF", 0), ("#26282F", ["#FFFFFF", "#C9D3E0", "#7C8AA0"], "#0B0C10", "#E0342E", "#FFE23A", "#4A4F5C", 1), ("#0E1230", ["#FFE23A", "#FF9A3A", "#FF4FA8"], "#080A1A", "#1FA0B8", "#8FF0FF", "#2A2A78", 0), ("#D8D4CC", ["#C8F03A", "#4FC83A", "#0F8A5A"], "#0E1510", "#0E1510", "#FFFFFF", "#F27AB0", 1),
        ("#F29AB8", ["#FFFFFF", "#BFEFFF", "#4FA8F0"], "#1B1B48", "#1B1B48", "#FFFFFF", "#FFE86A", 0), ("#1D3B36", ["#FF6A3A", "#FFB04A", "#FFF0A0"], "#0B1614", "#7A1F4A", "#FFF6E0", "#2F6A5E", 0)]
MANY = [["#FFC23A", "#3AA8F0", "#5FD03A", "#F0483A", "#FF7AC0"], ["#FF5FA8", "#35D8F0", "#FFE23A", "#9A6AFF"], ["#FF8A2E", "#2FC8A8", "#F2E24A", "#F0507A"]]


def _paint(doc, k, rng, page, W, H, shapes, s, pal, fade=True, colours=None, angle=0, cloud=True, shine=True, depth=0.2, texture=None, field=True, detail=None):
    """Letters in order, each over the last: patch, outer line, block, outline, fade, light."""
    bg, cols, line, block, rim, patch, wall = pal
    v, ch = rng.uniform, rng.choice
    put = lambda P, c: P and k.put(_clip(P, page, AND), c)
    whole = _join_all([A for A in shapes])
    lw = 0.032 * s
    if wall:
        _brick(k, page, rng, W, H, bg, mix(bg, "#000000", 0.4))
    dx, dy = depth * s * math.cos(angle), depth * s * math.sin(angle)
    body = off(whole, lw)
    n = 26
    solid = _join_all([move(body, dx * i / n, dy * i / n) for i in range(n + 1)])
    solid = _drip(k, rng, solid, dial("drips") * 0.9, 1.0, 0.9)
    if cloud:
        A = _simple_blob(whole, 0.3 * s)
        x0, y0, x1, y1 = [q / SC for q in bounds(A)]
        B = [_circle(v(x0, x1), ch([y0 + 0.12 * (y1 - y0), y1 - 0.12 * (y1 - y0)]) + v(-0.1, 0.1) * s, v(0.2, 0.42) * s, 50) for _ in range(ch([7, 9, 12]))]
        A = _join_all([A, _px(B)])
        put(off(A, 0.05 * s), mix(patch, bg, 0.55))
        put(A, patch)
        for _ in range(int(26)):                                              # loose bubbles round the patch
            t = v(0, TAU)
            x, y = (x0 + x1) / 2 + (x1 - x0) * 0.56 * math.cos(t), (y0 + y1) / 2 + (y1 - y0) * 0.62 * math.sin(t)
            put(_px([_circle(x, y, s * v(0.015, 0.07), 30)]), patch)
    if field:
        put(off(solid, 0.085 * s), rim)
        put(off(solid, 0.045 * s), line)
    put(solid, block)
    if block != line:                                                         # the block has sides: lines along it
        put(_clip(solid, off(body, 0.012 * s), SUB), block)
        put(off(body, 0.012 * s), line)
    x0, y0, x1, y1 = [q / SC for q in bounds(whole)]
    for i, A in enumerate(shapes):
        put(off(A, lw), line)
        if colours:
            c = colours[i % len(colours)]
            xa, ya, xb, yb = [q / SC for q in bounds(A)]
            _grad(doc, "Logo", _clip(A, page, AND), (0, ya), (0, yb), _steps([mix(c, "#FFFFFF", 0.35), c, mix(c, line, 0.22)], 26))
        elif fade:
            _grad(doc, "Logo", _clip(A, page, AND), ((x0 + x1) / 2 - 0.1 * (y1 - y0), y0), ((x0 + x1) / 2 + 0.1 * (y1 - y0), y1), _steps(cols, 60))
        else:
            put(A, cols[0])
        own = colours[i % len(colours)] if colours else cols[len(cols) // 2]
        if texture:
            Z = _clip(texture, A, AND)
            put(Z, mix(cols[-1], "#FFFFFF", 0.1) if not colours else mix(own, "#FFFFFF", 0.35))
        put(_clip(A, move(A, -0.03 * s, -0.036 * s), SUB), mix(own, line, 0.45))      # the lower right is in shade
        if detail:
            put(_clip(detail[i], off(A, -0.02 * s), AND), line)
        if shine:
            I = off(A, -0.045 * s)
            Z = _clip(I, move(I, 0.03 * s, 0.034 * s), SUB)
            xa, ya, xb, yb = bounds(A)
            top = _pos([[(xa - 9, ya - 9), (xb + 9, ya - 9), (xb + 9, int(ya + 0.42 * (yb - ya))), (xa - 9, int(ya + 0.56 * (yb - ya)))]])
            Z = off(off(_clip(Z, top, AND), -0.005 * s), 0.005 * s)
            put(Z, "#FFFFFF")
    return whole


def _tall(lines, a):
    """A single word stands taller, the longer it is."""
    n = len(lines[0]) if len(lines) == 1 else 0
    z = a * max(0, min(1.6, (n - 2) / 4))
    return (lambda u, f, l: (z, z)) if z else None


def _fatten(k, g, fat, t, wobble):
    """One swollen letter."""
    cx, cy = g["x"] + g["w"] / 2, g["top"] + g["h"] / 2
    P = []
    for q in ALL[g["c"]]:
        Q = [g["f"](a, 0.1 + 0.8 * b) for a, b in q]
        Q = [(cx + (cx * 0 + p) * (1 + wobble * (y - 0) * 0.35), cy + y) for p, y in _rot([(x - cx, y - cy) for x, y in Q], t)]
        P += pen(k, Q, fat)
    A = _join_all([P])
    r = 0.06 * k.U
    A = pc.SimplifyPolygons(off(off(off(A, r), -2 * r), r), pc.PFT_POSITIVE)
    thin = _join_all([[r_ for Q in _skeleton(g, t, wobble) for r_ in pen(k, Q, fat * 0.3)]])
    for r_ in thin:                                                           # bowls that closed up get a slit
        if pc.Area(r_) < 0:
            x0, y0, x1, y1 = bounds([r_])
            a, b = (x0 + x1) / 2 / SC, (y0 + y1) / 2 / SC
            w_, h_ = min(0.075, 0.16 * (x1 - x0) / SC / k.U) * k.U, min(0.12, 0.3 * (y1 - y0) / SC / k.U) * k.U
            A = _clip(A, _px([[(a + p, b + q) for p, q in _rot([(w_ * math.cos(TAU * i / 26), h_ * math.sin(TAU * i / 26)) for i in range(26)], t + 0.12)]]), SUB)
    for a0, b0, a1, b1 in NOTCH.get(g["c"], ()):                              # and open letters stay open
        gw = max(a for q in ALL[g["c"]] for a, _ in q)
        p, q = (g["f"](a0 * gw, 0.1 + 0.8 * b0), g["f"](a1 * gw, 0.1 + 0.8 * b1))
        z = 1 if a0 > a1 else -1
        p = (p[0] + z * fat * 0.62, p[1])
        A = _clip(A, _pos(k.poly([(p[0], p[1] - 0.075), (q[0], q[1] - 0.022), (q[0] - z * 0.02, q[1]), (q[0], q[1] + 0.022), (p[0], p[1] + 0.075)])), SUB)
    return A


#  where a swollen letter would close up: from the edge (part of its width, height) inwards
NOTCH = {"G": [(1, 0.36, 0.42, 0.4)], "S": [(1, 0.3, 0.5, 0.29), (0, 0.72, 0.5, 0.71)], "E": [(1, 0.27, 0.4, 0.27), (1, 0.74, 0.4, 0.74)], "C": [(1, 0.5, 0.4, 0.5)], "Z": [(0, 0.42, 0.5, 0.26), (1, 0.6, 0.5, 0.74)], "2": [(0, 0.4, 0.5, 0.36)],
         "3": [(0, 0.3, 0.5, 0.3), (0, 0.72, 0.5, 0.72)], "5": [(1, 0.24, 0.45, 0.26), (0, 0.74, 0.5, 0.72)], "6": [(1, 0.28, 0.5, 0.3)], "9": [(0, 0.72, 0.5, 0.7)], "A": [(0.5, 1.12, 0.52, 0.9)][:0]}


def _skeleton(g, t, wobble):
    cx, cy = g["x"] + g["w"] / 2, g["top"] + g["h"] / 2
    out = []
    for q in ALL[g["c"]]:
        Q = [g["f"](a, 0.1 + 0.8 * b) for a, b in q]
        out.append([(cx + p * (1 + wobble * y * 0.35), cy + y) for p, y in _rot([(x - cx, y - cy) for x, y in Q], t)])
    return out


def graf_throw(rng, W, H, pal=None):
    doc, k, pal_, page = _begin(rng, W, H, FILL)
    v, ch = rng.uniform, rng.choice
    lines = _words(rng, ALL, 7)
    word = " ".join(lines)
    fat = min(0.56, v(0.36, 0.44) * dial("weight") ** 0.6)
    wild = dial("wild")
    out, arc = [], v(-0.12, 0.2)
    R = _rows(rng, lines, fat * 0.62, _tall(lines, 0.16), 1.16, 1.35)
    for i, g in enumerate(R):
        _sx, sy, st, _h = sway(i, wild)
        z = 0.1 * min(1.5, wild)
        up = arc * g["u"] ** 2 + v(-z, z) * 0.6 + sy
        g["top"] += up
        g["f"] = (lambda a, b, f0=g["f"], up=up: (f0(a, b)[0], f0(a, b)[1] + up))
        out.append(_fatten(k, g, fat * v(0.95, 1.06), v(-0.12, 0.12) * min(1, wild) + st, v(-0.25, 0.25)))
    slits = []                                                                # where letters close up a short line keeps them readable
    for g, A in zip(R, out):
        slits.append([])
    L, s = _place(k, [(A,) for A in out], W, H, 0.84, 0.68)
    shapes = [q[0] for q in L]
    order = ch(["fade", "fade", "many", "flat"])
    _paint(doc, k, rng, page, W, H, shapes, s, pal_, order == "fade", ch(MANY) if order == "many" else None, ch([0.5, 0.9, 1.57, 2.4]), rng.random() < 0.6, True, v(0.1, 0.2), _dots(rng, shapes, s) if rng.random() < 0.35 else None)
    nice = word.title()
    bg, cols = pal_[0], pal_[1]
    title = f"{nice} Graffiti Throw Up, Fat Bubble Letters With Shine And Drips, Colorful Urban Street Art Lettering, Hip Hop Style Sticker"
    return doc, _out("graf_throw", f"{nice} Bubble Graffiti", title, [f"{nice} Bubble Letters", "Graffiti Throw Up", "Colorful Street Art"], f"The word {nice} in fat, shiny bubble letters.", TAGS + ["bubble letters", "throw up", "colorful", word.lower()], cols, bg)


def _dots(rng, shapes, s):
    """Dots that grow towards the foot of the letters, or thrown specks."""
    x0, y0, x1, y1 = [q / SC for q in bounds([r for A in shapes for r in A])]
    D = []
    if rng.random() < 0.5:
        g = 0.052 * s
        for j in range(int((y1 - y0) / g) + 2):
            for i in range(int((x1 - x0) / g) + 2):
                t = j * g / (y1 - y0)
                r = g * 0.56 * max(0, t - 0.3) / 0.7
                if r > g * 0.06:
                    D.append(_circle(x0 + (i + 0.5 * (j % 2)) * g, y0 + j * g, r, 12))
    else:
        for _ in range(420):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if rng.random() < ((y - y0) / (y1 - y0)) ** 1.5 + 0.04:
                r, a, b = s * (0.006 + 0.05 * rng.random() ** 5), rng.uniform(0, TAU), rng.uniform(0, TAU)
                D.append([(x + r * (1 + 0.2 * math.sin(2 * t + a) + 0.12 * math.sin(3 * t + b)) * math.cos(t), y + r * (1 + 0.2 * math.sin(2 * t + a) + 0.12 * math.sin(3 * t + b)) * math.sin(t)) for t in (TAU * i / 22 for i in range(22))])
    return _union(_px(D))


# ---------------------------------------------------------------- bars
def _bar(k, p, q, w0, w1, cut=0.3, ext=0.0):
    """A straight bar with slanted ends."""
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    d = math.dist(p, q)
    return _pos(k.poly([(p[0] + x, p[1] + y) for x, y in _rot([(-ext - cut * w0 * 0.5, -w0 / 2), (d + ext + cut * w1 * 0.3, -w1 / 2), (d + ext - cut * w1 * 0.5, w1 / 2), (-ext + cut * w0 * 0.5, w0 / 2)], a)]))


def _arrow(k, pts, w, head=2.1):
    """A bent bar that ends in an arrow head."""
    S = smooth(pts, False, 12) + [pts[-1]]
    A, _p, B = _flare(S, w, 0.0, 26, 0.86)
    a = math.atan2(S[-1][1] - S[-4][1], S[-1][0] - S[-4][0])
    x, y = S[-1]
    H_ = [(x + p, y + q) for p, q in _rot([(-0.55 * w, -head * w * 0.62), (head * w * 0.95, 0), (-0.55 * w, head * w * 0.62), (-0.2 * w, 0)], a)]
    return _pos(k.poly(A + B[::-1])) + _pos(k.poly(H_))


def _sharp(k, rng, lines, th, tight, wildness, arrows):
    """Angular letters built of bars that swell, with feet, points and (wild) arrows. One shape per letter."""
    v, ch = rng.uniform, rng.choice
    sp, wild = dial("spikes"), dial("wild")
    lean = v(-0.05, 0.28)
    out = []
    arc = v(-0.2, 0.28)
    R = _rows(rng, lines, tight, _tall(lines, 0.42 if wildness else 0.2), 1.13 if wildness else 1.24, 1.4, lean)
    for i, g in enumerate(R):
        _sx, sy, st, _h = sway(i, wild)
        big = (1.0 + v(-0.06, 0.16) * wildness) + (0.16 if g["i"] in (0, g["n"] - 1) else 0)
        up = arc * (g["u"] ** 2 - 0.5) + v(-0.05, 0.05) * min(1.6, wild) + sy
        cy = g["top"] + g["h"] / 2
        tw = v(-0.1, 0.1) * min(1.4, wild) + st
        f0 = g["f"]
        cx = g["x"] + g["w"] / 2

        def f(a, b):
            x, y = f0(a, b)
            p = _rot([(x - cx, (y - cy) * big)], tw)[0]
            return cx + p[0], cy + p[1] + up
        P = []
        for q in ALL[g["c"]]:
            Q = [f(a, b) for a, b in q]
            shut = math.dist(Q[0], Q[-1]) < 0.03
            C = _simple(Q, 0.1 if not shut else 0.13)
            n = len(C)
            for j, (p, r) in enumerate(zip(C, C[1:])):
                steep = abs(r[1] - p[1]) > 1.2 * abs(r[0] - p[0])
                w0, w1 = th * (1.0 if steep else 0.74), th * (1.0 if steep else 0.74)
                if steep and p[1] < r[1]:                                     # wide at the foot or at the head by turns
                    w0, w1 = th * v(0.78, 0.95), th * v(1.05, 1.35)
                e0 = 0.18 * th if shut or j else 0.0
                e1 = 0.18 * th if shut or j < n - 2 else 0.0
                P += _bar(k, p, r, w0, w1, 0.0, max(e0, e1))
            if not shut:                                                      # what the free ends turn into
                for a, b in ((C[0], C[1]), (C[-1], C[-2])):
                    t = math.atan2(a[1] - b[1], a[0] - b[0])
                    steep = abs(math.sin(t)) > 0.6
                    q_ = ch([-1, 1])
                    if steep:                                                 # a slanted slab foot
                        h = th * v(0.26, 0.4)
                        P += _pos(k.poly([(a[0] + x, a[1] + y) for x, y in _rot([(-h, -th * 0.55), (h * 0.2, -th * (0.62 + 0.42 * sp * (q_ < 0))), (h * (0.6 + 0.3 * sp), -th * (0.5 + 0.5 * sp * (q_ < 0))), (h * 0.8, th * (0.5 + 0.5 * sp * (q_ > 0))), (h * 0.1, th * (0.62 + 0.42 * sp * (q_ > 0))), (-h, th * 0.55)], t)]))
                    else:                                                     # a pointed end
                        L = th * v(0.35, 0.75) * sp
                        P += _pos(k.poly([(a[0] + x, a[1] + y) for x, y in _rot([(-0.05, -th * 0.37), (L if q_ < 0 else L * 0.2, -th * (0.37 + 0.12 * sp)), (L if q_ > 0 else L * 0.2, th * (0.37 + 0.12 * sp)), (-0.05, th * 0.37)], t)]))
        if wildness:
            ends = [(f(*q[z]), f(*q[1 if z == 0 else -2])) for q in ALL[g["c"]] for z in (0, -1) if math.dist(q[0], q[-1]) > 0.03]
            for p, b in rng.sample(ends, min(len(ends), ch([1, 2, 2]))):      # an end kicks out and runs on to a point
                z = 1 if p[0] >= cx else -1
                up_ = -1 if p[1] < cy + up else 1
                L = v(0.3, 0.62) * (0.4 + 0.6 * sp)
                x, y = p
                t = up_ * v(0.15, 0.6)
                E = [(x - z * th * 0.4, y - up_ * th * 0.2), (x + z * L * 0.6, y + t * L * 0.5), (x + z * L * 1.15, y + t * L * 0.5 - up_ * L * v(-0.35, 0.3)), (x + z * L * 0.45, y + t * L * 0.4 - up_ * th * 0.55), (x - z * th * 0.3, y - up_ * th * 0.8)]
                P += _pos(k.poly(E))
            if rng.random() < 0.6:                                            # loose chips
                x, y = f(ch([0.0, 0.6]), ch([-0.16, 1.16]))
                t = v(-0.5, 0.5) + lean
                P += _pos(k.poly([(x + p, y + q) for p, q in _rot([(-0.11, -0.045), (0.13, -0.045), (0.09, 0.045), (-0.15, 0.045)], t)]))
        side = -1 if g["i"] == 0 else 1 if g["i"] == g["n"] - 1 else 0
        if arrows > 0.05 and (side or rng.random() < 0.35 * wildness):
            x0, y0, x1, y1 = [q / SC / k.U for q in bounds(_union(P))]
            x0, x1, y0, y1 = x0 - k.cx / k.U, x1 - k.cx / k.U, y0 - k.cy / k.U, y1 - k.cy / k.U
            ends = [f(*q[z]) for q in ALL[g["c"]] for z in (0, -1)]
            for _q in range((ch([1, 2, 2]) if side else 1) if wildness else (1 if rng.random() < 0.5 else 0)):
                z = side or ch([-1, 1])
                p = max(ends, key=lambda e: e[0] * z + v(-0.2, 0.2))
                dn = 1 if p[1] > cy + up else -1
                L = v(0.45, 0.8) * arrows * (1.0 if side else 0.7)
                if side:
                    pts = [(p[0] - z * 0.05, p[1]), (p[0] + z * L * 0.55, p[1] + dn * 0.05), (p[0] + z * L * 0.85, p[1] - dn * L * 0.28), (p[0] + z * L * 0.95, p[1] - dn * L * 0.62)]
                else:
                    pts = [(p[0], p[1] - dn * 0.05), (p[0] + z * L * 0.12, p[1] + dn * L * 0.4), (p[0] + z * L * 0.45, p[1] + dn * L * 0.62)]
                P += _arrow(k, pts, th * v(0.5, 0.66))
        A = _union(P)
        e = 0.012 * k.U
        A = pc.SimplifyPolygons(off(off(A, e, pc.JT_MITER), -e, pc.JT_MITER), pc.PFT_POSITIVE)
        A = [r for r in A if abs(pc.Area(r)) > (0.03 * k.U * SC) ** 2]
        out.append(A)
    return out


def _cracks(k, rng, shapes, s):
    """Short cuts from the edge into the letter."""
    D = []
    for A in shapes:
        Z = []
        V = [p for r in A for p in r]
        for _ in range(rng.choice([1, 2, 3])):
            x, y = rng.choice(V)
            x, y, t, L, w = x / SC, y / SC, rng.choice([0.5, -0.5, 2.6, -2.6]) + rng.uniform(-0.2, 0.2), s * rng.uniform(0.08, 0.17), s * 0.022
            Z.append([(x + p * math.cos(t) - q * math.sin(t), y + p * math.sin(t) + q * math.cos(t)) for p, q in ((-L * 0.3, -w), (L, 0), (-L * 0.3, w))])
        D.append(_union(_px(Z)))
    return D


def graf_piece(rng, W, H, pal=None):
    doc, k, pal_, page = _begin(rng, W, H, FILL)
    v, ch = rng.uniform, rng.choice
    lines = _words(rng, ALL, 7)
    word = " ".join(lines)
    th = v(0.27, 0.33) * dial("weight") ** 0.6
    A = _sharp(k, rng, lines, th, th * 0.72, 0, dial("wings"))
    L, s = _place(k, [(q,) for q in A], W, H, 0.84, 0.68)
    shapes = [q[0] for q in L]
    order = ch(["fade", "fade", "fade", "many"])
    _paint(doc, k, rng, page, W, H, shapes, s, pal_, True, ch(MANY) if order == "many" else None, ch([0.45, 0.8, 1.57, 2.6]), rng.random() < 0.5, True, v(0.14, 0.26), _dots(rng, shapes, s) if rng.random() < 0.45 else None, True, _cracks(k, rng, shapes, s))
    nice = word.title()
    title = f"{nice} Graffiti Piece, Sharp 3D Block Letters With Color Fade And Shine, Urban Street Art Mural Lettering, Hip Hop Typography"
    return doc, _out("graf_piece", f"{nice} Graffiti Piece", title, [f"{nice} Graffiti Lettering", "3D Street Art Letters", "Urban Mural Typography"], f"The word {nice} in sharp letters with fade, shine and block shadow.", TAGS + ["3d", "mural", "piece", "colorful", word.lower()], pal_[1], pal_[0])


def graf_wild(rng, W, H, pal=None):
    doc, k, pal_, page = _begin(rng, W, H, FILL + [("#26262C", ["#FFD21E", "#FFA03A", "#F060B8"], "#17171C", "#17171C", "#FFE86A", "#C8242E", 0), ("#121826", ["#FF5A3A", "#FF3D8A", "#7A3FE0"], "#0A0D16", "#0A0D16", "#FFD9A0", "#1F6F8A", 0)])
    v, ch = rng.uniform, rng.choice
    lines = _words(rng, ALL, 7)
    word = " ".join(lines)
    th = v(0.25, 0.32) * dial("weight") ** 0.6
    A = _sharp(k, rng, lines, th, th * 0.3, 1, max(dial("wings"), 0.0))
    L, s = _place(k, [(q,) for q in A], W, H, 0.86, 0.74)
    shapes = [q[0] for q in L]
    bg, cols = pal_[0], pal_[1]
    if rng.random() < 0.35 and not pal_[6]:                                   # the outline of the same word, huge, behind
        x0, y0, x1, y1 = bounds([r for q in shapes for r in q])
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        B = _join_all([[[(int(W / 2 * SC + (x - mx) * 1.9), int(H / 2 * SC + (y - my) * 2.1)) for x, y in r] for r in q] for q in shapes])
        k.put(_clip(_clip(off(B, 0.02 * s), off(B, -0.012 * s), SUB), page, AND), mix(pal_[5], bg, 0.35))
    _paint(doc, k, rng, page, W, H, shapes, s, pal_, True, None, ch([0.6, 1.2, 1.57, 2.2]), rng.random() < 0.25, rng.random() < 0.6, v(0.08, 0.17), _dots(rng, shapes, s) if rng.random() < 0.7 else None, True, _cracks(k, rng, shapes, s))
    nice = word.title()
    title = f"{nice} Wildstyle Graffiti, Interlocking Letters With Arrows, Complex Urban Street Art Burner, Colorful Hip Hop Lettering"
    return doc, _out("graf_wild", f"{nice} Wildstyle Graffiti", title, [f"{nice} Wildstyle", "Wildstyle Graffiti Burner", "Complex Street Art"], f"The word {nice} in interlocking letters full of arrows.", TAGS + ["wildstyle", "burner", "arrows", "complex", word.lower()], cols, bg)


def graf_double(rng, W, H, pal=None):
    doc, k, pal_, page = _begin(rng, W, H, FILL)
    v, ch = rng.uniform, rng.choice
    lines = _words(rng, [c for c in ALL if c in HAND], 9)
    word = " ".join(lines)
    a = lines[0]
    b = " ".join(lines[1:]) if len(lines) > 1 else ch(["ALL DAY", "SINCE FOREVER", "NON STOP", "ONE LOVE", "WORLD WIDE", "EVERY DAY", "FOR REAL"])
    th = v(0.27, 0.33) * dial("weight") ** 0.6
    if rng.random() < 0.65:
        A = _sharp(k, rng, [a], th, th * 0.66, 0, dial("wings") * 0.8)
    else:
        fat = min(0.54, v(0.36, 0.42) * dial("weight") ** 0.6)
        A = [_fatten(k, g, fat, v(-0.1, 0.1), 0) for g in _rows(rng, [a], fat * 0.62)]
    x0, y0, x1, y1 = [q / SC for q in bounds([r for q in A for r in q])]
    wa = (x1 - x0) / k.U
    U, _S, wd = _tag(k, random.Random(rng.random()), b, 0, 0, 1.0, "round", 0.22, 0.05, ch(["up", "under"]) if dial("wings") > 0.4 else None)
    z = wa * v(0.78, 0.96) / wd
    z = min(z, 0.52)
    bx = (x0 / k.U - k.cx / k.U) + (wa - wd * z) / 2
    by = y1 / k.U - k.cy / k.U + 0.5 * z
    U = [[(int((k.cx + bx * k.U) * SC + (x - k.cx * SC) * z), int((k.cy + by * k.U) * SC + (y - k.cy * SC) * z)) for x, y in r] for r in U]
    L, s = _place(k, [(q,) for q in A] + [(U,)], W, H, 0.8, 0.74)
    shapes, U = [q[0] for q in L[:-1]], L[-1][0]
    _paint(doc, k, rng, page, W, H, shapes, s, pal_, True, None, ch([0.6, 1.57, 2.4]), rng.random() < 0.6, True, v(0.12, 0.2), _dots(rng, shapes, s) if rng.random() < 0.4 else None, True, None)
    put = lambda P, c: P and k.put(_clip(P, page, AND), c)
    line = pal_[2]
    top = "#FFFFFF" if ch([0, 1, 1]) else "#FFE23A"
    put(off(move(U, 0.03 * s, 0.035 * s), 0.05 * s), line)
    put(off(U, 0.05 * s), line)
    put(off(U, 0.012 * s), top)
    put(off(U, -0.02 * s), mix(top, line, 0.12))
    nice = f"{a} {b}".title()
    title = f"{nice} Graffiti Art, Colorful Letters With Handwritten Tag Across, Urban Street Art Lettering, Hip Hop Streetwear Print"
    del word
    return doc, _out("graf_double", f"{nice} Graffiti Print", title, [f"{nice} Graffiti", "Street Art Print", "Hip Hop Typography"], f"{a.title()} in painted letters with '{b.title()}' written across.", TAGS + ["piece", "colorful", a.lower()] + b.lower().split(), pal_[1], pal_[0])


def graf_wall(rng, W, H, pal=None):
    WALL_ = [("#C9C4BA", ["#14131A", "#C8202A", "#1F3FD0", "#FFFFFF", "#0F8A5A"], 1), ("#8A3A2A", ["#FFFFFF", "#17100E", "#FFD23F", "#5FC8D8", "#FF7AB0"], 1), ("#23252C", ["#FFFFFF", "#FF4FA0", "#35D8F0", "#C8F03A", "#FF9A2E"], 1), ("#F4F1EA", ["#14131A", "#E0342E", "#2A4FE0", "#F2A21E", "#8A3FE0"], 0), ("#F2C230", ["#14131A", "#FFFFFF", "#D8203A", "#1F6FD0"], 0), ("#1F4A4A", ["#F6F2E8", "#FFB84A", "#FF6A4A", "#0C1A1A", "#8FE0C8"], 1)]
    doc, k, (bg, inks, wall), page = _begin(rng, W, H, WALL_)
    v, ch = rng.uniform, rng.choice
    mine = _words(rng)
    typed = bool(params.get().word.strip())
    if wall:
        _brick(k, page, rng, W, H, bg, mix(bg, "#000000", 0.3))
    k.frame(0, 0, min(W, H), page)
    X, Y = W / min(W, H), H / min(W, H)
    put = lambda P, c: P and k.put(_clip(P, page, AND), c)
    pool = rng.sample(SAY, len(SAY))
    boxes = []
    heavy = 0
    for size, n in ((0.24, 3), (0.17, 7), (0.115, 18), (0.08, 44), (0.05, 100)):
        got = 0
        for _ in range(n * 26):
            if got >= n * max(1, X * Y) * 0.75:
                break
            text = " ".join(mine) if typed else (pool.pop() if pool else ch(SAY))
            text = text if len(text) < 9 or size < 0.16 else text.split()[0]
            s = size * v(0.85, 1.15)
            wd = (sum(0.76 if c != " " else 0.4 for c in text) + 0.3) * s
            x, y = v(-0.1 * wd, X - 0.7 * wd), v(0.9 * s, Y + 0.1 * s)
            b = (x - 0.1 * s, y - 1.35 * s, x + wd + 0.12 * s, y + 0.42 * s)
            b = (b[0] + 0.08 * s, b[1] + 0.12 * s, b[2] - 0.1 * s, b[3] - 0.12 * s)
            if any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in boxes):
                if not typed:
                    pool.insert(0, text)
                continue
            boxes.append(b)
            got += 1
            tool = ch(["chisel", "chisel", "round", "can", "mop"] if size > 0.07 else ["round", "chisel"])
            U, S, _w = _tag(k, rng, text, x, y, s, tool, v(0.0, 0.3), v(-0.02, 0.05), ch(["up", None, "bar", "bar"]) if dial("wings") > 0.4 and len(text) > 2 else None)
            c = inks[heavy % len(inks)] if size > 0.16 else ch(inks)
            heavy += 1
            if tool == "can" and size > 0.1:
                put(_union(_px([[(px * k.U, py * k.U) for px, py in r] for r in _mist(rng, S, 0.12 * s, 340)])), mix(c, bg, 0.2))
            if size > 0.11 and rng.random() < 0.75:
                U = _drip(k, rng, U, dial("drips") * 0.8)
            if size > 0.16 and rng.random() < 0.5:
                d = ch([q for q in inks if q != c])
                put(off(U, 0.05 * s * k.U), d)
                put(off(U, 0.02 * s * k.U), mix(c, "#000000", 0.75) if luminance(c) > 0.3 else "#FFFFFF")
            put(U, c)
    seal_ = " ".join(mine).title()
    title = (f"{seal_} Graffiti Tags All Over A Wall" if typed else "Wall Covered In Graffiti Tags") + ", Marker And Spray Paint Handstyle Writing, Urban Street Art Background"
    return doc, _out("graf_wall", "Wall Of Graffiti Tags", title, ["Graffiti Wall Background", "Street Tags Pattern", "Urban Handstyle Collection"], "Tags in many hands, big and small, cover a wall.", TAGS + ["background", "handstyle", "pattern", "brick wall", "grunge"], inks, bg)


STYLES = {"graf_tag": "Quick tag (marker or spray)", "graf_throw": "Bubble letters (throw-up)", "graf_piece": "Sharp 3D letters (piece)", "graf_wild": "Wildstyle with arrows", "graf_double": "Letters with a tag across", "graf_wall": "Wall full of tags"}
GENERATORS = {"graf_tag": graf_tag, "graf_throw": graf_throw, "graf_piece": graf_piece, "graf_wild": graf_wild, "graf_double": graf_double, "graf_wall": graf_wall}
