"""Type in space, stickers, balls and hidden shapes (own designs):
  type_space     - one word again and again on a globe, in a tunnel, on a ramp, on rings, on a waving sheet
  sticker_words  - fat glossy lettering like a sticker
  gore_balls     - balls sewn from coloured strips
  hidden_lines   - shapes and words that show only in the bend of the stripes"""
import math

import numpy as np
import pyclipper as pc

from . import wordbank as _wb
from . import anim, params
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _out, _put
from .geoart5 import _letter
from .geoart67 import LOOPS, _turn
from .geoart68 import POP, _far, _page, _paper, _word
from .geoart69 import _areas, _blur, _fat, _puff, _round, _set_words
from .geoart70 import _clover, _shape
from .overprint import SC, _clip, _polys, _union

TAU = math.tau
SAY = ["HELLO", "DEEPER", "REPEAT", "ALWAYS", "FOREVER", "LOUDER", "ECHO", "MOTION", "GRAVITY", "HIGHER", "TONIGHT", "FASTER", "NEVER STOP", "AGAIN", "SIGNAL", "KEEP MOVING"]
SAY = _wb.plus(SAY, _wb.MOVE, _wb.SHORT, _wb.fit(_wb.EDGY, 16), _wb.fit(_wb.HAPPY, 16))


# ---------------------------------------------------------------- type in space
def _outline(q, key, step=70.0):
    """The outline of a letter, 1 high, with points close enough to be bent: (rings, width)."""
    P, w = _letter(q, key)
    out = []
    for r in P:
        R = []
        for i, (x, y) in enumerate(r):
            a, b = r[(i + 1) % len(r)]
            n = max(1, math.ceil(math.hypot(a - x, b - y) / SC / step))
            R += [((x + (a - x) * k / n) / SC / 1000, (y + (b - y) * k / n) / SC / 1000) for k in range(n)]
        out.append(R)
    return out, w / 1000


def _line(word, key, gap=0.09, space=0.42):
    """The letters of a word with their places: ([(rings, x, width)], length with the space behind it)."""
    x, out = 0.0, []
    for q in word:
        if q == " ":
            x += 0.34
            continue
        R, w = _outline(q, key)
        out.append((R, x, w))
        x += w + gap
    return out, x - gap + space


SPACE = {"globe": "Globe Of Words", "tunnel": "Tunnel Of Words", "ramp": "Ramp Of Words", "bands": "Turning Rings Of Words", "sheet": "Waving Sheet Of Words"}


def type_space(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    word = _word(rng) if params.typed().strip() else ch(SAY)
    kind = ch(["globe", "globe", "tunnel", "tunnel", "ramp", "bands", "bands", "sheet"])
    bg = _paper(rng, ["#0A0A0C", "#0A0A0C", "#0A0A0C", "#FF3A1E", "#F6EDE0", "#1F3BFF", "#10C46A", "#FFD62E", "#FF7AC0"], ["#0A0A0C", "#0C0A20"])
    if kind == "tunnel" and luminance(bg) > 0.06:                             # its far end is always dark
        if params.get().background in ("white", "light"):
            kind = "globe"
        else:
            bg = ch(["#0A0A0C", "#0A0A2A", "#200A2E", "#2A0610", "#04201A"])
    many = rng.random() < 0.35
    cols = [c for c in POP + ["#0A0A0C"] if _far(c, bg) > 280]
    rng.shuffle(cols)
    if not many:
        cols = [ch(["#F6EDE0", "#F6EDE0", cols[0]]) if luminance(bg) < 0.2 else ch(["#0A0A0C", "#0A0A0C", "#F6EDE0" if _far("#F6EDE0", bg) > 280 else "#0A0A0C"])]
    key = ch(["montserrat_bold", "bebas", "montserrat_bold", "fredoka"])
    L, length = _line(word, key)
    doc = Doc(W, H, bg)
    doc.layer("Words")
    page = _page(W, H)
    t = _turn(9)
    G = {}

    def put(P, c, near, layer="Words"):                                       # near: 1 in front, 0 lost in the ground
        g = round(min(1.0, max(0.0, near)) * 14) / 14
        if g > 0.02:
            G.setdefault((layer, mix(bg, c, g)), []).extend([[(int(x * SC), int(y * SC)) for x, y in r] for r in P])
    if kind == "globe":
        R, rows = m * 0.455, ch([7, 9, 11, 13])
        tilt = v(-0.5, 0.5) + 0.16 * math.sin(TAU * t)
        lean = v(-0.45, 0.45)
        ct, st, cl, sl = math.cos(tilt), math.sin(tilt), math.cos(lean), math.sin(lean)
        for j in range(rows):
            lat = math.pi * ((j + 0.5) / rows - 0.5)
            if j in (0, rows - 1) or abs(lat) > 1.16:                         # round the poles the letters would be bent out of shape
                continue
            h = math.pi / rows * 0.80
            n = max(1, round(TAU * math.cos(lat) / (length * h)))
            k = TAU / (n * length)                                            # as many words as fit round
            run = (1 if j % 2 else -1) * TAU / n * round(_turn(9) * max(1, n // 2) * 1000) / 1000 + j * 0.7

            def at(x, y):
                a, b = x * k + run, lat + (y - 0.5) * h
                X, Y, Z = math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)
                Y, Z = Y * ct - Z * st, Y * st + Z * ct
                return W / 2 + R * (X * cl - Y * sl), H / 2 + R * (X * sl + Y * cl), Z
            for i in range(n):
                for q, (P, x0, w) in enumerate(L):
                    M = at(i * length + x0 + w / 2, 0.5)
                    if M[2] < -0.02:
                        continue
                    Q = [[at(i * length + x0 + x, y) for x, y in r] for r in P]
                    if min(p[2] for r in Q for p in r) < -0.12:
                        continue
                    put([[(x, y) for x, y, _z in r] for r in Q], cols[(j if many else 0) % len(cols)], 0.12 + 1.25 * max(0.0, M[2] + 0.02) ** 0.8)
    elif kind == "tunnel":
        n, ratio = ch([9, 11, 13]), v(0.70, 0.78)
        big = math.hypot(W, H) * 0.66
        come = 2 * _turn(6.4)                                                 # rings that have come by: they come straight at us, an even number in the loop
        go = come % 1.0
        square = rng.random() < 0.35
        fit = max(2, round(TAU / (1 - ratio) / 0.86 / length * 0.92))         # the same number of words in each ring
        k = TAU / (fit * length)
        round_ = TAU / fit * (0 if anim.t() is None else anim.t() * max(1, round(fit * anim.seconds() / 26)))                  # and all of them turn together, slowly
        for i in range(-1, n + 5):
            f = i - go
            r1, r0 = big * ratio ** f, big * ratio ** (f + 0.86)
            if r1 < m * 0.02:
                continue
            cx, cy = W / 2, H / 2
            spin = round_ + (i + math.floor(come + 1e-9)) % 2 * TAU / fit / 2            # like bricks: every other ring half a word on

            def at(x, y):
                a, r = x * k + spin, r1 + (r0 - r1) * y
                if square:
                    r /= max(abs(math.cos(a)), abs(math.sin(a))) ** 0.55
                return cx + r * math.sin(a), cy - r * math.cos(a)
            for z in range(fit):
                for q, (P, x0, w) in enumerate(L):
                    put([[at(z * length + x0 + x, y) for x, y in r] for r in P], cols[i % len(cols)] if many and anim.t() is None else cols[0], min(1.0, (r1 / m - 0.03) * 3.6))
    elif kind == "ramp":
        rows, go = 13, _turn(2.4) % 1.0
        hz, low = H * v(0.10, 0.26), H * 1.06
        full = length - 0.42
        for i in range(-1, rows):
            z0, z1 = 1 + (i + 1 - go) * 0.42, 1 + (i + 1 - go) * 0.42 - 0.34   # far edge, near edge
            if z1 < 0.42:
                continue

            def at(x, y):
                z = z0 + (z1 - z0) * y
                return W / 2 + (x / full - 0.5) * W * 1.12 / z, hz + (low - hz) / z
            for P, x0, w in L:
                put([[at(x0 + x, y) for x, y in r] for r in P], cols[i % len(cols)] if many and anim.t() is None else cols[0], 1.15 - (z0 - 1) / 5.0)
    elif kind == "bands":
        n = ch([3, 4, 5]) if A < 1.5 else ch([2, 3, 4])
        hh = H / (n + 0.4)
        R = min(W * 0.46, hh * 2.2)
        tilt = v(0.12, 0.24) * ch([-1, 1])
        for j in range(n):
            cy, h = H / 2 + (j - (n - 1) / 2) * hh * 0.98, hh * 0.52
            fit = max(1, round(TAU * R / (length * h)))
            k = TAU / (fit * length)
            run = (1 if j % 2 else -1) * TAU / fit * _turn(4) + j * 0.9

            def at(x, y):
                a = x * k + run
                return W / 2 + R * math.sin(a), cy + (y - 0.5) * h + R * tilt * math.cos(a), math.cos(a)
            for back in (True, False):
                for z in range(fit):
                    for P, x0, w in L:
                        d = at(z * length + x0 + w / 2, 0.5)[2]
                        if (d < 0) != back:
                            continue
                        put([[at(z * length + x0 + x, y)[:2] for x, y in r] for r in P], cols[(j if many else 0) % len(cols)], (0.62 + 0.38 * d) if d > 0 else 0.30 + 0.10 * d, "Behind" if back else "Words")
    else:
        rows = ch([7, 9, 11, 14]) if A > 0.8 else ch([12, 15, 18])
        h = H / rows
        n = math.ceil(W * 1.3 / (length * h)) + 2
        p1, a1, k1 = v(0, TAU), v(0.9, 1.5) * h, TAU / (m * v(0.9, 1.4))
        for j in range(-3, rows + 3):
            for i in range(-1, n):
                run = (_turn(6) % 1.0) * length * h * (1 if j % 2 else -1) if not many else 0.0

                def at(x, y):
                    X, Y = (i * length + x) * h - W * 0.12 + run, (j + 0.08 + y * 0.84) * h
                    s = k1 * (X * 0.9 + Y * 0.55) + p1 - TAU * t
                    return X + a1 * 0.45 * math.cos(s), Y + a1 * math.sin(s), math.cos(s)
                for P, x0, w in L:
                    d = at(x0 + w / 2, 0.5)[2]
                    put([[at(x0 + x, y)[:2] for x, y in r] for r in P], cols[(j if many else 0) % len(cols)], 0.68 + 0.36 * d)
    if kind == "bands":
        doc.layer("Behind")
        doc.layers.sort(key=lambda q: q[0] != "Behind")
    for (layer, c), P in sorted(G.items(), key=lambda q: -abs(luminance(q[0][1]) - luminance(bg)) * -1):
        _put(doc, layer, _clip(P, page, AND), c)
    nice = word.title()
    title = f"{nice} Kinetic Typography, {SPACE[kind]}, Repeated Word Bent In 3D Space, Bold Modern Type Poster, Minimal Graphic Design"
    inf = _out("type_space", f"{SPACE[kind]} {nice}", title, [f"{nice} Kinetic Type", f"{SPACE[kind]}", "3D Typography Poster"], f"The word {nice} again and again, bent in space.",
               ["typography", "kinetic type", "3d", "word", "repeated", "poster", "bold", "sphere" if kind == "globe" else kind, "perspective", "minimal", "graphic design", "modern"] + word.lower().split(), (cols + [bg, "#8A8A8A"])[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- stickers
FEEL = ["SLAY", "NOPE", "MOODY", "FEELINGS", "YOU GOT THIS", "ALL GOOD", "WORTHY", "SO FRESH", "BE YOU", "GOOD VIBES", "HYPE", "OH YEAH", "COLORFUL", "NOT TODAY", "SHINE ON", "DO IT", "BRIGHT SIDE", "YAY", "SASSY", "JUICY", "NO DRAMA", "BIG MOOD"]
FEEL = _wb.plus(FEEL, _wb.fit(_wb.HAPPY, 14), _wb.fit(_wb.EDGY, 12), _wb.fit(_wb.SHORT, 6))
#         name, ground, letters from top to bottom (2 colours), extrusion, outline round all
STICK = [("Candy", "#2E0AA8", ("#FF8AD8", "#FF3C9A"), "#FFD23C", "#12041E"), ("Lime", "#FF4FB0", ("#D8FF3C", "#2CD84A"), "#1F1FD8", "#0A0A14"), ("Citrus", "#1F8AFF", ("#FFE83C", "#FF7A1E"), "#E01F6A", "#14041E"), ("Grape", "#FFE02E", ("#C08AFF", "#6A1FE8"), "#FF4A8A", "#12041E"),
         ("Aqua", "#FF5A2A", ("#A8FFF0", "#19B8F0"), "#4A1FD8", "#0A0618"), ("Cherry", "#8AD8FF", ("#FF7A8A", "#E8102A"), "#FFD23C", "#1A040A"), ("Rainbow", "#0A0A0C", None, "#4A1FE8", "#F6EDE0"), ("Mint", "#6A1FD8", ("#EAFFE0", "#3CE0A0"), "#FF7A1E", "#0E0418"), ("Orange", "#10B86A", ("#FFC23C", "#FF4A1E"), "#7A1FE8", "#0A0A12")]


def sticker_words(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    word = _word(rng) if params.typed().strip() else ch(FEEL)
    nm, bg, fill, side, line = ch(STICK)
    bg = _paper(rng, [bg], ["#0A0A0C", "#120A22"])
    if _far(line, bg) < 120:
        line = "#0A0A0C" if luminance(bg) > 0.2 else "#F6EDE0"
    key = ch(["fredoka", "fredoka", "montserrat_bold"])
    form = ch(["arch", "bump", "wave", "flat"])
    L = _set_words(word, key, W, H, gap=0.02, lead=0.04, tall=1.9, wide=0.74, room=0.62, narrow=0.6, broad=1.3)
    rows = sorted({q[2] for q in L})
    page = _page(W, H)
    doc = Doc(W, H, bg)
    for n in ("Marks", "Base", "Letters"):
        doc.layer(n)
    beat = _turn(2.4)
    letters, hops = [], []
    for i, (G, x, y, w, h) in enumerate(L):
        u = (x + w / 2 - W / 2) / (W * 0.37)
        dy = {"arch": 0.13 * u * u - 0.05, "bump": -0.10 * u * u + 0.04, "wave": 0.07 * math.sin(u * 3.2), "flat": 0.0}[form] * h * (1 if len(rows) == 1 or y == rows[0] else -1 if form in ("arch", "bump") else 1)
        a = {"arch": 0.20 * u, "bump": -0.14 * u, "wave": 0.12 * math.cos(u * 3.2), "flat": 0.0}[form] * (1 if len(rows) == 1 or y == rows[0] else -1) + v(-0.05, 0.05)
        hop = 0.0 if anim.t() is None else -0.055 * h * max(0.0, math.sin(TAU * (beat - i * 0.09))) ** 1.5
        hops.append(hop)
        s = v(1.0, 1.08)
        ca, sa = math.cos(a) * s, math.sin(a) * s
        cx, cy = x + w / 2, y + h / 2
        R = []
        for r in G:
            R.append([(int((cx + (px / SC - cx) * ca - (py / SC - cy) * sa) * SC), int((cy + dy + hop + (px / SC - cx) * sa + (py / SC - cy) * ca) * SC)) for px, py in r])
        letters.append((_fat(R, h * 1.35), h, cy + dy + hop))
    solid = _union([r for q in letters for r in q[0]])
    h0 = min(q[4] for q in L)
    deep = h0 * 0.17
    side_a = ch([-1, 1])
    n = 16
    D = []
    for k in range(n + 1):
        D += [[(x + int(side_a * deep * 0.55 * k / n * SC), y + int(deep * k / n * SC)) for x, y in r] for r in solid if pc.Orientation(r)]
    D = _union(D)
    halo = ch([None, None, "#FFFFFF", fill[0] if fill else "#FFD23C"])
    if halo and _far(halo, bg) > 150:
        _put(doc, "Base", _clip(_round(D, h0 * 0.105), page, AND), halo)
    _put(doc, "Base", _clip(_round(D, h0 * 0.058), page, AND), line)
    _put(doc, "Base", _clip(D, page, AND), side)
    _put(doc, "Base", _clip(_round(solid, h0 * 0.022), page, AND), line)
    Rb = LOOPS[4][1]
    for i, (G, h, cy) in enumerate(letters):
        c0, c1 = fill if fill else (Rb[i % 6], mix(Rb[(i + 1) % 6], "#FFFFFF", 0.1))
        _put(doc, "Letters", _clip(_round(G, h * 0.024), page, AND), line)
        _put(doc, "Letters", _clip(G, page, AND), c0)
        N = 26
        for k in range(1, N):                                                 # the colour runs down the letter
            f = k / N
            y = cy + (f - 0.5) * h * 1.12
            _put(doc, "Letters", _clip(_clip(G, _polys([[(0, y), (W, y), (W, H * 1.2), (0, H * 1.2)]]), AND), page, AND), mix(c0, c1, f * f * (3 - 2 * f)))
        I = _round(G, -h * 0.045)                                             # a gleam along the upper left, a glow below
        d = int(h * 0.030 * SC)
        g = _clip(I, [[(x + d, y + d) for x, y in r] for r in I], SUB)
        g = [r for r in _round(_round(g, -h * 0.004), h * 0.006) if abs(pc.Area(r)) > (h * 0.03 * SC) ** 2]
        xs = [p[0] for r in G for p in r]
        gl = (0.30 + 0.5 * (1 + math.sin(TAU * _turn(5) + i * 0.8)) / 2) if anim.t() is not None else 0.62
        cut = min(xs) + (max(xs) - min(xs)) * gl
        _put(doc, "Letters", _clip(_clip(g, [[(min(xs), 0), (int(cut), 0), (int(cut), int(H * SC)), (min(xs), int(H * SC))]], AND), page, AND), "#FFFFFF")
        g2 = _clip(I, [[(x - d, y - d) for x, y in r] for r in I], SUB)
        _put(doc, "Letters", _clip([r for r in g2 if abs(pc.Area(r)) > (h * 0.03 * SC) ** 2], page, AND), mix(c1, line if luminance(line) < 0.1 else "#14041E", 0.25))
    # marks in the room that is left: squiggles and sparks
    still = [[(x, y - int(hp * SC)) for x, y in z] for (R, _h, _c), hp in zip(letters, hops) for z in R if pc.Orientation(z)]
    keep = _round(_union(still + [[(x + int(side_a * deep * 0.55 * SC), y + int(deep * SC)) for x, y in z] for z in still]), h0 * 0.20)     # (where they stand without the hop)
    marks = [c for c in (side, fill[0] if fill else "#FF4FB0", "#FFFFFF", mix(bg, "#000000", 0.35)) if _far(c, bg) > 90]
    style = ch(["squiggle", "squiggle", "spark", "rays"])
    done = []
    for k in range(700):
        x, y, r = v(0.0, 1.0) * W, v(0.0, 1.0) * H, m * (v(0.035, 0.065) if style != "spark" else v(0.012, 0.035))
        if any(math.hypot(x - a, y - b) < (r + c) * 1.25 for a, b, c in done):
            continue
        box = _polys([[(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]])
        if _clip(box, keep, AND):
            continue
        done.append((x, y, r))
        c, a = ch(marks), v(0, TAU) if style != "rays" else math.atan2(y - H / 2, x - W / 2)
        ca, sa = math.cos(a), math.sin(a)
        wob = 0.0 if anim.t() is None else math.sin(TAU * (_turn(2.0) + k * 0.37))
        if style == "squiggle":
            P = [(r * q, r * 0.34 * math.sin(q * 6.3 + wob * 0.8)) for q in (z / 24 * 2 - 1 for z in range(25))]
            w = r * 0.16
        elif style == "rays":
            P, w = [(-r * (0.8 + 0.15 * wob), 0.0), (r * (0.8 + 0.15 * wob), 0.0)], r * 0.20
        else:
            z = r * (1 + 0.18 * wob)
            doc.add("Marks", Shape(polygon([(x + z * (1.3 if q % 2 == 0 else 0.36) * math.cos(TAU * q / 8), y + z * (1.3 if q % 2 == 0 else 0.36) * math.sin(TAU * q / 8)) for q in range(8)]), fill=c))
            continue
        O = pc.PyclipperOffset(2.0, SC * 0.2)
        O.AddPath([(int((x + p * ca - q * sa) * SC), int((y + p * sa + q * ca) * SC)) for p, q in P], pc.JT_ROUND, pc.ET_OPENROUND)
        _put(doc, "Marks", _clip(O.Execute(w * SC), page, AND), c)
        if len(done) > 60:
            break
    nice = word.title()
    title = f"{nice} Glossy Sticker Lettering, Bubbly Hand Drawn Style Typography With Outline And Shine, Bold {nm} Colors, Pop Art Quote Badge"
    inf = _out("sticker_words", f"{nice} Sticker Lettering", title, [f"{nice} Glossy Sticker", f"{nice} Bubble Letters", "Bold Pop Lettering"], f"{nice} in fat glossy letters, like a sticker.",
               ["lettering", "sticker", "typography", "bubble letters", "glossy", "pop", "quote", "fun", "bold", "colorful", "badge", "slogan", nm.lower()] + word.lower().split(), [side, line, bg] if not fill else [fill[0], fill[1], side], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- balls sewn from strips
SEWN = [("Rainbow", ["#FF3B30", "#FF9A1E", "#FFE03A", "#2CC85A", "#1F8AFF", "#8A3CFF"]), ("Beach", ["#F6F0E4", "#FF3B4A", "#F6F0E4", "#1FA8E8", "#F6F0E4", "#FFC82A"]), ("Candy", ["#FF6AB4", "#FFF0F6", "#8A7BFF", "#FFF0F6"]), ("Night", ["#14141E", "#FF4A8A", "#14141E", "#19D3FF", "#14141E", "#FFD23C"]),
        ("Retro", ["#17505A", "#F4B43C", "#F6EDE0", "#F0501E"]), ("Mono", ["#101014", "#F6F2E8"]), ("Forest", ["#0F6A4A", "#C8F08A", "#F6F0E4", "#FF7A4A"]), ("Neon", ["#FF2A8A", "#5A2AFF", "#19D3FF", "#C8F53A"])]


def gore_balls(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    nm, C = ch(SEWN)
    bg = _paper(rng, ["#0A0A0C", "#0A0A0C", "#F6EDE0", "#FFD8E4", "#CFE8F6", "#FFE08A", "#1F1A4A"], ["#0A0A0C", "#12102A"])
    dark = luminance(bg) < 0.1
    doc = Doc(W, H, bg)
    doc.layer("Balls")
    lay = ch(["one", "one", "trio", "pile", "pile"])
    B = []
    if lay == "one":
        B = [(W / 2, H * 0.49, m * 0.41)]
    elif lay == "trio":
        r = min(m * 0.30, max(W, H) / 3 * 0.46)
        B = [(W / 2 + (i * r * 2.15 if A > 1 else 0), H / 2 + (0 if A > 1 else i * r * 2.15), r) for i in (-1, 0, 1)]
    else:
        for _ in range(900):
            r = m * v(0.15, 0.27) if len(B) < 5 and _ < 500 else m * v(0.05, 0.12)
            x, y = v(r * 0.7, W - r * 0.7), v(r * 0.7, H - r * 0.7)
            if all(math.hypot(x - a, y - b) > (r + c) * 1.05 for a, b, c in B):
                B.append((x, y, r))
                if len(B) >= 24:
                    break
    lx, ly, lz = v(-0.55, -0.3), -0.6, 0.62
    q0 = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / q0, ly / q0, lz / q0
    gy, gx = np.mgrid[0:120, 0:120] * (2.4 / 119) - 1.2                         # how light a ball is at each place, one for all
    e = np.maximum(1.0, np.hypot(gx, gy))
    gx, gy = gx / e, gy / e
    gz = np.sqrt(np.clip(1 - gx * gx - gy * gy, 0, 1))
    d = gx * lx + gy * ly + gz * lz
    tone = -np.clip(0.50 - d * 0.78, 0, 0.62) + np.clip((d - 0.70) * 0.55, 0, 1) + 0.80 * np.clip((gx * lx + gy * ly + gz * (lz + 1)) / math.sqrt(2 + 2 * lz), 0, 1) ** 48
    for q, (x, y, r) in enumerate(B):
        D = C if q % 3 != 1 or lay == "one" else ch(SEWN)[1]
        n = len(D) * (ch([2, 2, 3, 4]) if len(D) > 2 else ch([5, 6, 8]))
        twist = ch([0.0, 0.0, v(0.6, 1.8), -v(0.6, 1.8)])
        tilt, lean = v(0.25, 1.15) * ch([-1, 1]), v(-0.9, 0.9)
        ct, st, cl, sl = math.cos(tilt), math.sin(tilt), math.cos(lean), math.sin(lean)
        spin = TAU * _turn(9) * ch([-1, 1]) + v(0, TAU)
        if not dark:                                                          # a soft shadow on the ground
            for k in range(9):
                e = r * (1.0 - k * 0.07)
                doc.add("Balls", Shape(polygon([(x + e * 0.95 * math.cos(TAU * z / 40), y + r * 1.02 + e * 0.16 * math.sin(TAU * z / 40)) for z in range(40)]), fill=mix(bg, "#1A1020", 0.05 + 0.028 * k)))
        def at(a, b):
            X, Y, Z = math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)
            Y, Z = Y * ct - Z * st, Y * st + Z * ct
            return X * cl - Y * sl, X * sl + Y * cl, Z
        Q = [[] for _ in D]                                                   # the strips, flat, each colour by itself
        ny, nx = 48 if r > m * 0.13 else 22, max(2, round((36 if r > m * 0.13 else 20) / n))
        for i in range(n):
            for k in range(nx):
                f0, f1 = (i + k / nx) / n, (i + (k + 1.02) / nx) / n
                for j in range(ny):
                    b0, b1 = math.pi * (j / ny - 0.5), math.pi * ((j + 1.02) / ny - 0.5)
                    P = [at(TAU * f + twist * math.sin(b) + spin, b) for f, b in ((f0, b0), (f1, b0), (f1, b1), (f0, b1))]
                    if max(p[2] for p in P) < 0:
                        continue
                    P = [(p[0], p[1]) if p[2] >= 0 else (p[0] / math.hypot(p[0], p[1]), p[1] / math.hypot(p[0], p[1])) for p in P]
                    P = [(int((x + r * a) * SC), int((y + r * b) * SC)) for a, b in P]
                    Q[i % len(D)].append(P if pc.Orientation(P) else P[::-1])
        disc = _polys([[(x + r * math.cos(TAU * z / 140), y + r * math.sin(TAU * z / 140)) for z in range(140)]])
        page = _page(W, H)
        Q = [_clip(_clip(_round(_union(R), r * 0.004), disc, AND), page, AND) for R in Q]
        N = max(12, min(44, round(r / m * 110))) if anim.t() is None else max(7, min(32, round(r / m * 80)))                              # then their light, in many fine steps
        lv = [-0.62 + 1.42 * k / N for k in range(N + 1)]
        for c, R in zip(D, Q):
            _put(doc, "Balls", R, mix(c, "#0E0524", 0.62))
        for k in range(N):
            Z = [[(int(x * SC + a * r), int(y * SC + b * r)) for a, b in z] for z in _areas(tone, lv[k], 2.4 / 119, -1.2, -1.2)]
            u = (lv[k] + lv[k + 1]) / 2
            for c, R in zip(D, Q):
                _put(doc, "Balls", _clip(Z, R, AND) if Z and R else [], mix(c, "#0E0524", -u) if u < 0 else mix(c, "#FFFFFF", u))
    title = f"Striped 3D Ball{'s' if len(B) > 1 else ''} In {nm} Colors, Glossy Beach Ball Sewn From Colorful Strips, Playful Modern Sphere Illustration, Fun Summer Abstract"
    inf = _out("gore_balls", f"Striped Ball{'s' if len(B) > 1 else ''} {nm}", title, [f"Striped 3D Balls {nm}", "Glossy Beach Ball", "Colorful Strip Sphere"], "Balls sewn from coloured strips.",
               ["ball", "sphere", "3d", "stripes", "beach ball", "colorful", "glossy", "summer", "playful", "round", "modern", "abstract", "toy", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- shapes that hide in the stripes
PAIR = [("#F6F2E8", "#0C0C10"), ("#F6F2E8", "#0C0C10"), ("#FF2A1E", "#0C0C10"), ("#2A1FE8", "#0E0A3A"), ("#F6F2E8", "#FF2A3C"), ("#FFD62E", "#0C0C10"), ("#FF7AC0", "#B0102A"), ("#8AF0D0", "#0A3A4A"), ("#C8A8FF", "#3A0F9A")]
HIDE = {"heart": "Heart", "star": "Star", "moon": "Moon", "ball": "Sphere", "balls": "Bubbles", "drop": "Drop", "hill": "Hills", "word": "Word", "clover": "Clover"}


def hidden_lines(rng, W, H, pal=None):
    from PIL import Image, ImageDraw
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    a, b = ch(PAIR)
    want = params.get().background
    a, b = ("#FFFFFF", "#0C0C10") if want == "white" else ("#F6F2E8", "#0C0C10") if want in ("dark", "light") else (a, b)
    typed = params.typed().strip()
    kind = "word" if typed else ch(["heart", "star", "moon", "ball", "balls", "drop", "hill", "hill", "word", "word", "clover"])
    word = ""
    step = max(m / 330, math.sqrt(W * H / 200000))
    rim = 6
    cols, rows = math.ceil(W / step) + 2 + 2 * rim, math.ceil(H / step) + 2 + 2 * rim
    Y, X = np.mgrid[0:rows, 0:cols].astype(float) - rim
    x, y = (X * step - W / 2) / m, (Y * step - H / 2) / m
    t = TAU * _turn(9)
    cx, cy, R = W / 2, H / 2, m * 0.36
    G = None
    if kind in ("heart", "clover"):
        G = _polys([[(cx + p, cy + q) for p, q in _shape("heart", R)]]) if kind == "heart" else [[(p + int(cx * SC), q + int(cy * SC)) for p, q in z] for z in _clover(R * 1.1, ch([3, 4]))]
    elif kind == "star":
        G = _polys([[(cx + R * 1.1 * (1 if i % 2 == 0 else 0.46) * math.sin(TAU * i / 10), cy - R * 1.1 * (1 if i % 2 == 0 else 0.46) * math.cos(TAU * i / 10)) for i in range(10)]])
    elif kind == "moon":
        O = lambda px, r: _polys([[(px + r * math.cos(TAU * i / 120), cy + r * math.sin(TAU * i / 120)) for i in range(120)]])
        G = _clip(O(cx, R), O(cx + R * 0.52, R * 0.86), SUB)
    elif kind == "drop":
        G = _polys([[(cx + R * 0.72 * math.sin(s) * (math.sin(s / 2) ** 1.3), cy + R * 0.08 - R * 1.0 * math.cos(s)) for s in (TAU * i / 120 for i in range(120))]])
    elif kind == "word":
        word = _word(rng)
        G = [r for q in _set_words(word, "montserrat_bold", W, H, wide=0.80, room=0.66, tall=1.9) for r in q[0]]
    if G is not None:
        im = Image.new("L", (cols * 3, rows * 3), 0)
        d = ImageDraw.Draw(im)
        for r in sorted(G, key=lambda r: -abs(pc.Area(r))):
            d.polygon([((p / SC / step + rim + 0.5) * 3, (q / SC / step + rim + 0.5) * 3) for p, q in r], fill=255 if pc.Orientation(r) else 0)
        M = np.asarray(im, float).reshape(rows, 3, cols, 3).mean((1, 3)) / 255
        U = np.sqrt(_puff(M) + 1e-4) * step / m                               # how high it stands, in parts of the page
        U = _blur(U, 5)
        U = U / max(1e-6, float(U.max()))
    elif kind == "ball":
        U = np.sqrt(np.clip(1 - (x * x + y * y) / 0.13, 0, 1))
    elif kind == "balls":
        U, S = np.zeros_like(x), []
        for _ in range(500):
            r = v(0.07, 0.24)
            px, py = v(-0.5, 0.5) * W / m, v(-0.5, 0.5) * H / m
            if all(math.hypot(px - p, py - q) > (r + s) * 1.05 for p, q, s in S):
                S.append((px, py, r))
                if len(S) > 9:
                    break
        for i, (px, py, r) in enumerate(S):
            px, py = px + 0.02 * math.sin(t + i * 1.9), py + 0.03 * math.cos(t + i * 2.3)
            U = np.maximum(U, np.sqrt(np.clip(1 - ((x - px) ** 2 + (y - py) ** 2) / (r * r), 0, 1)) * r * 4.2)
    else:
        U = np.zeros_like(x)
        for _ in range(ch([4, 6, 8])):
            px, py, r, h, p = v(-0.5, 0.5) * W / m, v(-0.5, 0.5) * H / m, v(0.12, 0.26), v(0.5, 1.1) * ch([1, 1, -1]), v(0, TAU)
            U = U + h * np.exp(-((x - px - 0.05 * math.sin(t + p)) ** 2 + (y - py - 0.05 * math.cos(t + p)) ** 2) / (r * r))
    n, an = ch([26, 32, 38]) if kind != "word" else ch([36, 44]), ch([0.0, 0.0, 0.0, math.pi / 2, v(-0.7, 0.7)])
    wavy = ch([0.0, 0.0, 0.018])
    s = x * math.sin(an) + y * math.cos(an) + wavy * np.sin((x * math.cos(an) - y * math.sin(an)) * 9 + t)
    lift = (0.085 if kind != "hill" else 0.13) * (1 if anim.t() is None else 0.72 + 0.42 * math.sin(t))
    flow = _turn(4) % 1.0
    phase = (s + lift * U) * n - flow
    F = np.sin(TAU * phase)
    shape_w = 0.10 * U if kind != "hill" else 0.0                             # a little more ink where it stands high
    page = _page(W, H)
    doc = Doc(W, H, a)
    doc.layer("Lines")
    # the sine is steep where lines lie close: measured on its slope, so that no line frays
    P = [r for r in _areas(F + shape_w, 0.0, step, -rim * step, -rim * step) if len(r) > 5]
    _put(doc, "Lines", _clip(P, page, AND), b)
    what = word.title() if word else HIDE[kind]
    title = f"{what} Hidden In Wavy Stripes, Op Art Optical Illusion, Bold Two Color Line Relief, Minimal Hypnotic Poster, Distorted Lines Background"
    inf = _out("hidden_lines", f"{what} Hidden In Stripes", title, [f"{what} Line Illusion", "Hidden Shape Op Art", "Stripe Relief Poster"], "A shape that shows only in the bend of the stripes.",
               ["op art", "optical illusion", "stripes", "lines", "hidden", "relief", "hypnotic", "minimal", "poster", "black and white", "wavy", "distortion", what.lower()], [b, a, mix(a, b, 0.5)], a)
    inf["own_page"] = True
    return doc, inf


STYLES = {"type_space": "Words in space: globe, tunnel, ramp (type a word)", "sticker_words": "Glossy sticker lettering (type a word)", "gore_balls": "Striped 3D balls", "hidden_lines": "Shapes and words hidden in stripes (type a word)"}
GENERATORS = {"type_space": type_space, "sticker_words": sticker_words, "gore_balls": gore_balls, "hidden_lines": hidden_lines}
