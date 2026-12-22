"""Lettering and a surreal garden (own designs, general techniques):
  type_dots      - giant squeezed words with big dots rolling over them, colours swapping where they cross
  line_letters   - words built from hundreds of fine circles and lines
  eye_garden     - a mirrored garden of eye flowers, patterned mushrooms and a rainbow over the water
"""
import math

import pyclipper as pc

from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _rect
from .geoart4 import _pick
from .geoart5 import _dots, _letter
from .overprint import SC, _union
from .retro3d import seal
from .spectrum import _ramp

# ---------------------------------------------------------------- words and dots
HOT = [["#FFF200", "#5A2AE0", "#FF7AD0", "#10F0FF"], ["#FF5A36", "#FFE3D0", "#1B1464", "#FFC800"], ["#00D084", "#0B2B26", "#F6F740", "#FF6B9D"], ["#F4F4F0", "#111114", "#FF3B30", "#2F6BFF"], ["#FFB3D9", "#D7003A", "#FFF1C9", "#1F3BD1"]]
LINES = [["SUMMER", "SOUND"], ["GOOD", "MOOD"], ["LOUD"], ["HELLO", "SUN"], ["DANCE", "ALL", "NIGHT"], ["FRESH"], ["MORE", "COLOR"], ["PLAY", "LIST"], ["NEW", "WAVE"], ["LATE", "SHOW"], ["POP"], ["HAPPY", "HOUR"], ["TURN", "IT UP"], ["FEEL", "FREE"], ["OPEN", "AIR"], ["LETS", "GO"]]


def _word(txt, key, x0, y0, x1, y1, gap=70):
    """A word squeezed exactly into a box."""
    parts, x = [], 0
    for ch in txt:
        if ch == " ":
            x += 330
            continue
        P, w = _letter(ch, key)
        parts.append((P, x))
        x += w + gap
    kx, ky = (x1 - x0) / max(1, x - gap), (y1 - y0) / 1000
    return [[(int((a / SC + o) * kx * SC + x0 * SC), int(b * ky + y0 * SC)) for a, b in r] for P, o in parts for r in P]


def type_dots(rng, W, H, pal=None):
    cols = rng.choice(HOT)
    doc = Doc(W, H, cols[0])
    doc.layer("Panels")
    m = min(W, H)
    nx, ny = (1, 1) if rng.random() < 0.22 else (rng.choice([2, 3]), rng.choice([1, 2]))
    if W > 1.7 * H and nx > 1:
        nx += 1
    if H > W * 1.2:
        nx, ny = (1, rng.choice([1, 2])) if rng.random() < 0.4 else (2, rng.choice([2, 3]))
    words = LINES[:]
    rng.shuffle(words)
    key = rng.choice(["bebas", "bebas", "oswald", "montserrat_bold"])
    pw, ph = W / nx, H / ny
    prev = {}
    said, first = [], 0
    for j in range(ny):
        for i in range(nx):
            x, y = i * pw, j * ph
            cell = _polys([_rect(x, y, x + pw, y + ph)])
            bg = _pick(rng, cols, prev.get((i - 1, j)), prev.get((i, j - 1)))
            prev[i, j] = bg
            fg = max([c for c in cols if c != bg], key=lambda c: abs(luminance(c) - luminance(bg)) + rng.uniform(0, 0.25))
            third = _pick(rng, cols, bg, fg)
            _put(doc, "Panels", cell, bg)
            ws = words.pop()
            said += ws
            first = first or len(ws)
            g = min(pw, ph) * 0.055
            if len(ws) == 1 and rng.random() < 0.8:
                ws = ws * rng.choice([3, 4])
            wt = [rng.choice([1, 1, 1.7]) if len(set(ws)) > 1 else (1 + 0.55 * z) for z in range(len(ws))]
            yy, T = y + g, []
            for w, h in zip(ws, wt):                               # each line as wide as the panel, some of them taller
                hh = (ph - g * (len(ws) + 1)) * h / sum(wt)
                T += _word(w, key, x + g, yy, x + pw - g, yy + hh)
                yy += hh + g
            s = min(pw, ph)
            balls = []
            k = rng.choice(["roll", "roll", "wave", "few", "spiral"])
            if k == "roll":                                        # one row of big dots rolling through, growing on the way
                n = rng.choice([5, 6, 7])
                a, b = rng.uniform(0.1, 0.9), rng.uniform(0.1, 0.9)
                for z in range(n):
                    t = z / (n - 1)
                    balls.append((x + pw * (t * 1.05 - 0.02), y + ph * (a + (b - a) * t + 0.12 * math.sin(t * 5)), s * (0.07 + 0.1 * t)))
            elif k == "wave":
                n = 42
                a, f, p = rng.uniform(0.3, 0.7), rng.uniform(1, 2), rng.uniform(0, 6)
                for z in range(n):
                    t = z / (n - 1)
                    balls.append((x + pw * t, y + ph * (a + 0.26 * math.sin(t * f * 6.28 + p)), s * 0.02))
                balls.append((x + pw * rng.uniform(0.2, 0.8), y + ph * rng.uniform(0.2, 0.8), s * 0.2))
            elif k == "few":
                for _ in range(80):
                    if len(balls) >= 4:
                        break
                    q = (x + pw * rng.uniform(0.05, 0.95), y + ph * rng.uniform(0.05, 0.95), s * rng.uniform(0.12, 0.22))
                    if all(math.hypot(q[0] - c[0], q[1] - c[1]) > q[2] + c[2] for c in balls):
                        balls.append(q)
            else:
                for z in range(34):
                    a = z * 0.5
                    r = s * (0.05 + 0.0135 * z)
                    balls.append((x + pw / 2 + r * math.cos(a), y + ph / 2 + r * math.sin(a), s * (0.008 + 0.0011 * z)))
            B = _clip(_union(_polys([_ell(a, b, r, r, n=90) for a, b, r in balls])), cell, AND)
            c = pc.Pyclipper()
            c.AddPaths(T, pc.PT_SUBJECT, True)
            T = c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD)
            _put(doc, "Panels", _clip(T, cell, AND), fg)
            swap = rng.random() < 0.5
            _put(doc, "Panels", B, fg if swap else third)
            _put(doc, "Panels", _clip(T, B, AND), bg)
    seal(doc, W, H)
    title = f"Giant Squeezed Type Poster with Rolling Dots, {' '.join(said[:first]).title()} Lettering in Clashing Neon Colors, Bold Event Banner Style Background"
    return doc, _out("type_dots", "Big Type and Dots Poster", title, ["Bold Typography Poster", "Neon Type and Dots", "Event Poster Lettering"],
                     "Words stretched to fill whole panels, with big dots rolling across and swapping the colours.",
                     ["typography", "poster", "dots", "lettering", "neon", "event", "party", "circles", "bold type"], cols, cols[0])


# ---------------------------------------------------------------- fine line letters
# strokes on a grid three wide and five high
STROKES = {"A": [(0, 4, 1, 0), (1, 0, 2, 4), (0.5, 2.6, 1.5, 2.6)], "B": [(0, 0, 0, 4), (0, 0, 1.6, 0), (0, 2, 1.6, 2), (0, 4, 1.6, 4), (1.8, 0.4, 1.8, 1.6), (1.8, 2.4, 1.8, 3.6)], "C": [(2, 0, 0, 0), (0, 0, 0, 4), (0, 4, 2, 4)],
           "D": [(0, 0, 0, 4), (0, 0, 1.3, 0), (0, 4, 1.3, 4), (1.3, 0, 2, 1), (2, 1, 2, 3), (2, 3, 1.3, 4)], "E": [(0, 0, 0, 4), (0, 0, 2, 0), (0, 2, 1.7, 2), (0, 4, 2, 4)], "F": [(0, 0, 0, 4), (0, 0, 2, 0), (0, 2, 1.7, 2)],
           "G": [(2, 0, 0, 0), (0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 2.2), (2, 2.2, 1.1, 2.2)], "H": [(0, 0, 0, 4), (2, 0, 2, 4), (0, 2, 2, 2)], "I": [(1, 0, 1, 4)], "L": [(0, 0, 0, 4), (0, 4, 2, 4)],
           "M": [(0, 4, 0, 0), (0, 0, 1, 2.2), (1, 2.2, 2, 0), (2, 0, 2, 4)], "N": [(0, 4, 0, 0), (0, 0, 2, 4), (2, 4, 2, 0)], "O": None, "P": [(0, 0, 0, 4), (0, 0, 2, 0), (2, 0, 2, 2), (2, 2, 0, 2)],
           "R": [(0, 0, 0, 4), (0, 0, 2, 0), (2, 0, 2, 2), (2, 2, 0, 2), (0.9, 2, 2, 4)], "S": [(2, 0, 0, 0), (0, 0, 0, 2), (0, 2, 2, 2), (2, 2, 2, 4), (2, 4, 0, 4)], "T": [(0, 0, 2, 0), (1, 0, 1, 4)],
           "U": [(0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 0)], "V": [(0, 0, 1, 4), (1, 4, 2, 0)], "W": [(0, 0, 0.5, 4), (0.5, 4, 1, 1.4), (1, 1.4, 1.5, 4), (1.5, 4, 2, 0)], "Y": [(0, 0, 1, 2), (2, 0, 1, 2), (1, 2, 1, 4)],
           "Z": [(0, 0, 2, 0), (2, 0, 0, 4), (0, 4, 2, 4)]}
SAY = [["DREAM", "SHINE", "SMILE"], ["MAGIC", "NIGHT"], ["SOUND", "SPACE"], ["OCEAN", "BLOOM"], ["GRACE", "UNITY", "HONOR"], ["GLOW"], ["CALM", "MIND"], ["WONDER"], ["STARS", "ABOVE"], ["FOCUS"], ["TOGETHER"], ["BRAVE", "HEART"]]
INKS = [("White on Black", "#000000", ["#FFFFFF"]), ("Gold on Navy", "#0A1230", ["#FFE9A8", "#E8B23A"]), ("Neon", "#07060F", ["#2AF0FF", "#8A5AFF", "#FF3EC8"]), ("Ink on Cream", "#F6F0E2", ["#1B1B3A"]), ("Sunset", "#140A1E", ["#FFD86A", "#FF6A4A", "#E02A8A"]),
        ("Blueprint", "#0E3A8C", ["#F0F6FF"])]


def line_letters(rng, W, H, pal=None):
    name, base, cols = rng.choice(INKS)
    doc = Doc(W, H, base)
    doc.layer("Lines")
    m = min(W, H)
    say = [w for w in rng.choice([s for s in SAY if (len(s) > 1 if W < 1.9 * H else len(s) < 3)]) if all(c in STROKES or c == "K" for c in w)]
    rows = len(say)
    n = max(len(w) for w in say)
    mg = m * 0.065
    r = 0.44                                                        # half the width of a stroke, in grid units
    lw_u, gap = 2 + 2 * r, 0.42
    k = min((W - 2 * mg) / (n * (lw_u + gap) - gap), (H - 2 * mg) / (rows * (4 + 2 * r) + (rows - 1) * 0.9))
    ky = min(k * 1.7, (H - 2 * mg) / (rows * (4 + 2 * r) + (rows - 1) * 0.9))
    ramp = _ramp(cols, 40) if len(cols) > 1 else cols * 40
    w0 = m * rng.uniform(0.0008, 0.0011)
    look0 = rng.choice(["mix", "mix", "tube", "rosette", "string"])
    Y = (H - (rows * (4 + 2 * r) + (rows - 1) * 0.9) * ky) / 2
    for word in say:
        ww = (len(word) * (lw_u + gap) - gap) * k
        X = (W - ww) / 2
        prev = None
        for ch in word:
            look = look0 if look0 != "mix" else rng.choice([q for q in ("tube", "tube", "rosette", "string", "coils") if q != prev])
            prev = look
            gx = lambda u: X + (u + r) * k
            gy = lambda v: Y + (v + r) * ky
            rx = r * k

            def ln(pts, col, closed=False, w=w0):
                doc.add("Lines", Shape(polygon(pts, closed=closed), stroke=col, width=w, join="round"))
            col = lambda y: ramp[max(0, min(39, int((y - mg) / (H - 2 * mg) * 39.9)))]
            if ch == "O":                                          # a lace ring: one circle turned around the middle
                cx, cy, Rx, Ry = gx(1), gy(2), (1 + r) * k, (2 + r) * ky
                q = 72
                for z in range(q):
                    a = z / q * 2 * math.pi
                    f = 0.33 if look != "string" else 0.27
                    e = _ell(cx + (1 - f) * Rx * math.cos(a), cy + (1 - f) * Ry * math.sin(a), f * Rx, f * Ry * min(1, Rx / Ry * 1.6), n=60)
                    ln(e, col(cy + Ry * 0.6 * math.sin(a)), True)
            else:
                segs = STROKES[ch]
                for u0, v0, u1, v1 in segs:
                    xa, ya, xb, yb = gx(u0), gy(v0), gx(u1), gy(v1)
                    L = math.hypot(xb - xa, yb - ya)
                    c = lambda t: col(ya + (yb - ya) * t)
                    if look == "tube":                                 # a circle slid along the stroke
                        q = max(6, int(L / (rx * 0.13)))
                        for z in range(q + 1):
                            t = z / q
                            ln(_ell(xa + (xb - xa) * t, ya + (yb - ya) * t, rx, rx, n=56), c(t), True)
                    elif look == "coils":                              # fewer, bolder rings like a chain
                        q = max(3, round(L / (rx * 0.5)))
                        for z in range(q + 1):
                            t = z / q
                            ln(_ell(xa + (xb - xa) * t, ya + (yb - ya) * t, rx, rx, n=60), c(t), True, w0 * 2.2)
                    elif look == "rosette":                            # small flowers of circles set side by side
                        q = max(1, round(L / (rx * 1.75)))
                        for z in range(q + 1):
                            t = z / q
                            cx, cy = xa + (xb - xa) * t, ya + (yb - ya) * t
                            for p in range(14):
                                a = p / 14 * 2 * math.pi
                                ln(_ell(cx + rx * 0.5 * math.cos(a), cy + rx * 0.5 * math.sin(a), rx * 0.5, rx * 0.5, n=40), c(t), True)
                            ln(_ell(cx, cy, rx, rx, n=60), c(t), True, w0 * 1.6)
                    else:                                              # threads twisted between two hoops
                        q = 56
                        tw = math.pi * 0.72
                        for z in range(q):
                            a = z / q * 2 * math.pi
                            ln([(xa + rx * math.cos(a), ya + rx * math.sin(a)), (xb + rx * math.cos(a + tw), yb + rx * math.sin(a + tw))], c(z / q))
                        for x, y, t in ((xa, ya, 0), (xb, yb, 1)):
                            ln(_ell(x, y, rx, rx, n=60), c(t), True, w0 * 2)
            X += (lw_u + gap) * k
        Y += (4 + 2 * r + 0.9) * ky
    title = f"{' '.join(say).title()} Lettering Woven from Fine Lines and Circles, {name}, Guilloche Style Geometric Typography Poster Background"
    return doc, _out("line_letters", "Fine Line Lettering", title, ["Fine Line Typography", "Spirograph Letters", "Guilloche Word Art"],
                     "Words drawn with nothing but hundreds of hair-thin circles and threads.",
                     ["typography", "line art", "guilloche", "spirograph", "lettering", "sacred geometry", "circles", "thin lines", "word art"], cols + [base], base)


# ---------------------------------------------------------------- eye garden
GARDEN = [("#62C4D0", "#005F87", ["#E83278", "#F59500", "#F09CC0", "#847D0C", "#881448"], "#F7F4C8", "#16100C", "#45240F"), ("#FFB59E", "#3A2A6A", ["#FF5A5F", "#FFD23F", "#8A4FFF", "#2EC4B6", "#FF8FC7"], "#FFF6E0", "#1A1030", "#4A1E5A"),
          ("#F6E27A", "#0F6E6E", ["#F2542D", "#F5A8C0", "#127475", "#E08E45", "#562C2C"], "#FFF9E6", "#1C1210", "#6A2E1E"), ("#2A2566", "#0E1038", ["#FF4F9A", "#FFC23A", "#3AD8D0", "#8A5AFF", "#FF7A4A"], "#F6EEFF", "#0A081E", "#51307A")]


def eye_garden(rng, W, H, pal=None):
    sky, water, C, cream, ink, bark = rng.choice(GARDEN)
    C = C[:]
    rng.shuffle(C)
    doc = Doc(W, H, sky)
    for l in ("Sky", "Garden", "Water"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    cx = W / 2
    wl = H * 0.86                                                   # the water line
    u = m * 0.1

    def put(pts, c, inside=None, both=True, layer="Garden"):
        P = _polys([pts])
        if both:
            P += _polys([[(2 * cx - x, y) for x, y in pts]])
            P = _union(P)
        P = _clip(P, page, AND)
        if inside:
            P = _clip(P, inside, AND)
        _put(doc, layer, P, c)
        return P

    def deco(P, c, kind=None, s=1.0):
        kind = kind or rng.choice(["dots", "stripes", "bars", "dots"])
        if kind == "dots":
            _put(doc, "Garden", _dots(P, u * 0.27 * s, u * 0.055 * s, n=20), c)
        elif kind == "stripes":
            _put(doc, "Garden", _stripes(P, 0, u * 0.34 * s, 0.45), c)
        else:
            _put(doc, "Garden", _stripes(P, math.pi / 2, u * 0.34 * s, 0.4), c)

    def eye(x, y, r, a, b, both=True, lid=True):
        """An eye: almond white, two rings, a pupil and a glint."""
        if lid:
            R = r * 1.25
            put(_ell(x, y + R * 0.72, R * 1.23, R * 1.23, -math.pi / 2 - 0.95, -math.pi / 2 + 0.95, 40) + _ell(x, y - R * 0.72, R * 1.23, R * 1.23, math.pi / 2 - 0.95, math.pi / 2 + 0.95, 40), cream, both=both)
        for f, c in ((0.62, a), (0.44, b), (0.27, ink)):
            put(_ell(x, y, r * f, r * f, n=60), c, both=both)
        put(_ell(x - r * 0.1, y - r * 0.1, r * 0.07, r * 0.07, n=20), cream, both=both)

    def flower(x, y, r, base, n, pc_, lean):
        put([(x - r * 0.1, y), (x + r * 0.1, y), (base + r * 0.1, wl + u), (base - r * 0.1, wl + u)], water if water != sky else C[1])
        t0 = rng.uniform(0, 1)
        for z in range(n):
            a = (z + t0) / n * 2 * math.pi
            put(_rot(_ell(x + r * 0.78, y, r * 0.36, r * 0.24, n=36), a, x, y), pc_)
        D = put(_ell(x, y, r * 0.6, r * 0.6, n=70), water)
        deco(D, ink, "bars", 0.4 * r / u * 1.4)
        eye(x, y, r * 0.52, C[0], cream if luminance(C[0]) < 0.4 else C[4])

    def mush(x, r, h, cap, spots, stem):
        y = wl - h
        S = put([(x - r * 0.22, y), (x + r * 0.22, y), (x + r * 0.3, wl + u), (x - r * 0.3, wl + u)], stem)
        deco(S, bark, "stripes", 1.2)
        K = put(_ell(x, y, r, r * 0.95, math.pi, 2 * math.pi, 70) + _ell(x, y, r, r * 0.22, 0, math.pi, 40), cap)
        deco(K, spots, None, 1.1)
        put(_ell(x, y, r, r * 0.22, 0, math.pi, 40) + [(x - r, y - r * 0.02), (x + r, y - r * 0.02)], mix(cap, ink, 0.35))
    # sky: sun, clouds and a rainbow behind the big one in the middle
    put(_ell(cx, H * 0.12, u * 1.15, u * 1.15, n=90), cream, both=False, layer="Sky")
    R = min(W * 0.4, H * 0.62)
    for f, c in ((1.0, C[0]), (0.88, C[1]), (0.76, C[2]), (0.64, water)):
        put(_ell(cx, wl - u * 0.6, R * f, R * f * 1.1, math.pi, 2 * math.pi, 110), c, both=False, layer="Sky")
    for z in range(rng.choice([2, 3])):
        x, y, s = cx + (W / 2) * (0.62 + 0.3 * rng.random()), H * (0.16 + 0.2 * z), u * rng.uniform(0.45, 0.7)
        for dx, dy, q in ((-1.2, 0.1, 0.7), (-0.4, -0.4, 0.9), (0.5, -0.3, 0.85), (1.2, 0.15, 0.65), (0, 0.3, 0.9)):
            put(_ell(x + dx * s, y + dy * s, q * s, q * s, n=50), cream, layer="Sky")
    # dark trees at the back, then the great watcher
    span = min(W * 0.46, m * 0.75)
    for z, f in enumerate((0.9, 0.62)):
        x, h, w = cx + span * f, H * (0.36 + 0.12 * z), u * rng.uniform(0.7, 0.95)
        T = put(_ell(x, wl - h + w, w, w, math.pi, 2 * math.pi, 40) + [(x + w, wl + u), (x - w, wl + u)], bark if z else water)
        deco(T, ink, "stripes", 1.3)
    x, h = cx + span * 0.62, H * rng.uniform(0.44, 0.5)
    tall = rng.choice(["owl", "mush", "bloom"])
    if tall == "owl":                                                 # a dome with two huge ringed eyes
        w = u * 2.0
        B = put(_ell(cx, wl - H * 0.42, w, w * 1.1, math.pi, 2 * math.pi, 70) + [(cx + w * 1.05, wl + u), (cx - w * 1.05, wl + u)], C[3], both=False)
        deco(B, mix(C[3], ink, 0.55), "dots", 1.2)
        for f, c in ((1.0, cream), (0.82, C[0]), (0.6, C[1]), (0.36, ink)):
            put(_ell(cx + u * 0.98, wl - H * 0.42, u * 1.05 * f, u * 1.05 * f, n=80), c)
        put([(cx - u * 0.34, wl - H * 0.36), (cx + u * 0.34, wl - H * 0.36), (cx, wl - H * 0.36 + u * 0.85)], C[1], both=False)
        B2 = put(_ell(cx, wl + u * 0.4, u * 1.25, u * 2.1, math.pi, 2 * math.pi, 60), cream, both=False)
        deco(B2, C[0], "stripes", 0.9)
    elif tall == "mush":
        w, y = u * 2.5, wl - H * 0.36
        S = put([(cx - u * 0.55, y), (cx + u * 0.55, y), (cx + u * 0.85, wl + u), (cx - u * 0.85, wl + u)], cream, both=False)
        deco(S, C[0], "stripes", 1.3)
        K = put(_ell(cx, y, w, w * 0.92, math.pi, 2 * math.pi, 100) + _ell(cx, y, w, w * 0.2, 0, math.pi, 50), C[3], both=False)
        deco(K, mix(C[3], ink, 0.5), "dots", 1.5)
        eye(cx, y - w * 0.42, u * 1.5, C[0], C[1], both=False)
        put(_ell(cx, y, w, w * 0.2, 0, math.pi, 50) + [(cx - w, y - u * 0.02), (cx + w, y - u * 0.02)], mix(C[3], ink, 0.4), both=False)
    else:                                                             # one giant flower with an eye
        y, r = wl - H * 0.42, u * 1.35
        S = put([(cx - u * 0.18, y), (cx + u * 0.18, y), (cx + u * 0.18, wl + u), (cx - u * 0.18, wl + u)], C[1], both=False)
        deco(S, C[0], "stripes", 1.1)
        for f, n, c in ((1.55, 12, C[0]), (1.15, 12, C[2])):
            for z in range(n):
                put(_rot(_ell(cx + r * f * 0.72, y, r * f * 0.32, r * f * 0.19, n=40), (z + (0.5 if f < 1.3 else 0)) / n * 2 * math.pi, cx, y), c, both=False)
        D = put(_ell(cx, y, r * 0.86, r * 0.86, n=90), water, both=False)
        deco(D, ink, "dots", 0.8)
        eye(cx, y, r * 0.72, C[1], C[3], both=False)
        for s in (0.5,):                                               # two leaves
            put(_ell(cx + u * 0.75, wl - H * 0.13, u * 0.75, u * 0.75, math.pi / 2, math.pi, 30) + _ell(cx + u * 0.0, wl - H * 0.13 + u * 0.75, u * 0.75, u * 0.75, -math.pi / 2, 0, 30), C[3])
    mush(x, u * rng.uniform(1.0, 1.25), h, C[4], cream if luminance(C[4]) < 0.3 else ink, C[1])
    flower(cx + span * 0.34, wl - H * rng.uniform(0.2, 0.26), u * rng.uniform(0.85, 1.0), cx + span * 0.3, rng.choice([8, 9, 10]), C[2], 0)
    flower(cx + span * 0.96, wl - H * rng.uniform(0.17, 0.3), u * rng.uniform(0.75, 0.9), cx + span * 0.88, rng.choice([8, 9, 10]), C[1], 0)
    if W > H * 1.45:
        flower(cx + min(W * 0.44, span * 1.5), wl - H * rng.uniform(0.16, 0.34), u * 0.9, cx + min(W * 0.43, span * 1.42), 9, C[0], 0)
    for f, w, c, d in ((0.14, 0.75, C[1], C[3]), (0.75, 0.9, C[0], ink)):
        E = put(_ell(cx + span * f + u * 0.5, wl + u * 0.2, u * w, u * w * 1.25, math.pi, 2 * math.pi, 50), c)
        deco(E, d, "dots", 0.75)
    # the island and its wavy mirror image
    iw = min(W * 0.47, span * 1.22)
    I = put(_ell(cx, wl + u * 1.5, iw * 1.1, u * 2.4, math.pi, 2 * math.pi, 90), C[0], both=False)
    I = _clip(I, _polys([_rect(0, 0, W, wl)]), AND)
    _put(doc, "Water", _polys([_rect(0, wl, W, H)]), water)
    wav = lambda x, a, y0, y1: [(x + a * math.sin((y - wl) / u * 3.6), y) for y in (y0 + (y1 - y0) * q / 50 for q in range(51))]
    top = wl - u * 0.9
    put(wav(cx - iw * 0.26, -u * 0.14, top, wl) + wav(cx + iw * 0.26, u * 0.14, top, wl)[::-1], C[1], inside=I, both=False)
    W2 = _polys([_rect(0, wl, W, H)])
    for a, b, c in ((0.0, 0.27, C[2]), (0.5, 0.74, C[3]), (0.92, 1.02, C[1])):
        if a == 0:
            put(wav(cx - iw * b, -u * 0.16, wl, H) + wav(cx + iw * b, u * 0.16, wl, H)[::-1], c, inside=W2, both=False, layer="Water")
        else:
            put(wav(cx + iw * a, u * 0.16, wl, H) + wav(cx + iw * b, u * 0.16, wl, H)[::-1], c, inside=W2, layer="Water")
    seal(doc, W, H)
    title = "Surreal Garden of Eye Flowers and Patterned Mushrooms under a Rainbow, Symmetric Folk Pop Illustration, Whimsical Psychedelic Poster"
    return doc, _out("eye_garden", "Garden of Eyes", title, ["Surreal Eye Flower Garden", "Psychedelic Mushroom Island", "Whimsical Folk Pop Art"],
                     "A mirrored little island where the flowers look back at you, under a rainbow and beside wavy water.",
                     ["eyes", "flowers", "mushrooms", "surreal", "psychedelic", "whimsical", "symmetry", "rainbow", "folk art"], C, sky)


STYLES = {"type_dots": "Big type and dots poster", "line_letters": "Fine line lettering", "eye_garden": "Garden of eyes"}
GENERATORS = {k: globals()[k] for k in STYLES}
