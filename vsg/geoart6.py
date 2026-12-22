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
HOT = [["#FFF200", "#5A2AE0", "#FF7AD0", "#10F0FF"], ["#FF5A36", "#FFE3D0", "#1B1464", "#FFC800"], ["#00C27A", "#0B2B26", "#F6F740", "#FF9DBB"], ["#F4F4F0", "#111114", "#FF3B30", "#2F6BFF"], ["#FFB3D9", "#D7003A", "#FFF1C9", "#1F3BD1"],
       ["#C8F560", "#1E3A2B", "#FF6A3D", "#F3EBDD"], ["#B9A7FF", "#24135F", "#FFE14D", "#FF5C8A"]]
LINES = [["SUMMER", "SOUND"], ["GOOD", "MOOD"], ["LOUD"], ["HELLO", "SUN"], ["DANCE", "ALL", "NIGHT"], ["FRESH"], ["MORE", "COLOR"], ["PLAY", "LIST"], ["NEW", "WAVE"], ["LATE", "SHOW"], ["POP"], ["HAPPY", "HOUR"], ["TURN", "IT UP"], ["FEEL", "FREE"],
         ["OPEN", "AIR"], ["LETS", "GO"], ["DISCO"], ["GROOVE"], ["HOT", "SPOT"], ["MOVE"], ["SLOW", "DOWN"], ["BIG", "FUN"], ["ROLL", "ON"], ["WOW"], ["ENCORE"], ["GOLDEN", "HOUR"], ["BOOM"], ["STAY", "WEIRD"]]
FACES = ["bebas", "oswald", "montserrat_bold"]


def _measure(txt, key, gap=60):
    x = 0
    for ch in txt:
        x += 300 if ch == " " else _letter(ch, key)[1] + gap
    return x - gap


def _word(txt, key, x0, y0, x1, y1, gap=60):
    """A word fitted into a box -> its shapes and the box of every letter."""
    parts, x = [], 0
    for ch in txt:
        if ch == " ":
            x += 300
            continue
        P, w = _letter(ch, key)
        parts.append((P, x, w, ch))
        x += w + gap
    kx, ky = (x1 - x0) / max(1, x - gap), (y1 - y0) / 1000
    return [[(int((a / SC + o) * kx * SC + x0 * SC), int(b * ky + y0 * SC)) for a, b in r] for P, o, _, _ in parts for r in P], [(ch, x0 + o * kx, y0, x0 + (o + w) * kx, y1) for _, o, w, ch in parts]


def _stack(ws, w, h, g):
    """Lines as wide as the column: a face for each line, chosen so the letters are hardly bent -> (faces, heights, stretch)."""
    import itertools
    best = None
    for keys in itertools.product(FACES, repeat=len(ws)):
        if len(ws) > 1 and len(set(keys)) > 2:
            continue
        hs = [w / _measure(t, k) * 1000 for t, k in zip(ws, keys)]
        f = (h - g * (len(ws) - 1)) / sum(hs)
        bad = abs(math.log(f / 1.12)) * (1 if f > 1 else 2.6) + 0.05 * (len(set(keys)) - 1)          # taller is fine, squashed is not
        if best is None or bad < best[0]:
            best = (bad, keys, [q * f for q in hs], f)
    return best[1:]


def type_dots(rng, W, H, pal=None):
    cols = rng.choice(HOT)
    doc = Doc(W, H, cols[0])
    doc.layer("Panels")
    m = min(W, H)
    # the page: one big word, or a block of panels of different sizes
    cells = []
    if rng.random() < 0.2:
        cells = [(0, 0, W, H)]
    else:
        want = rng.choice([4, 5, 6, 7])
        cells = [(0, 0, W, H)]
        while len(cells) < want:
            cells.sort(key=lambda c: -c[2] * c[3])
            x, y, w, h = cells.pop(0)
            t = rng.choice([0.4, 0.5, 0.5, 0.6])
            if w > h * rng.uniform(1.0, 1.3):
                cells += [(x, y, w * t, h), (x + w * t, y, w * (1 - t), h)]
            else:
                cells += [(x, y, w, h * t), (x, y + h * t, w, h * (1 - t))]
    words = LINES[:]
    rng.shuffle(words)
    n_plain = 0 if len(cells) == 1 else len(cells) // 3
    small = sorted(range(len(cells)), key=lambda i: cells[i][2] * cells[i][3])[:n_plain]
    done, first = [], None
    for i, (x, y, w, h) in enumerate(cells):
        cell = _polys([_rect(x, y, x + w, y + h)])
        near = [c for a, b, p, q, c in done if a <= x + w + 1 and x <= a + p + 1 and b <= y + h + 1 and y <= b + q + 1]
        bg = _pick(rng, cols, *near)
        done.append((x, y, w, h, bg))
        fg = max([c for c in cols if c != bg], key=lambda c: abs(luminance(c) - luminance(bg)) + rng.uniform(0, 0.2))
        pop = max([c for c in cols if c not in (bg, fg)], key=lambda c: min(abs(luminance(c) - luminance(bg)), abs(luminance(c) - luminance(fg))) + rng.uniform(0, 0.06))
        put = lambda P, c: _put(doc, "Panels", _clip(P, cell, AND), c)
        put(cell, bg)
        s = min(w, h)
        disc = lambda a, b, r: _polys([_ell(a, b, r, r, n=110)])
        if i in small:                                               # a panel of nothing but dots
            k = rng.choice(["grow", "rings", "smile", "pair", "quarter"] + (["stack"] * 2 if h > w * 1.3 else ["bounce"] if w > h * 0.8 else []))
            if k == "grow":                                          # a neat grid, the dots swelling to one side
                nx = rng.choice([5, 6, 7])
                st = w / nx
                ny = max(2, round(h / st))
                sy = h / ny
                put(_polys([_ell(x + (a + 0.5) * st, y + (b + 0.5) * sy, *([min(st, sy) * (0.1 + 0.38 * (a + b) / (nx + ny - 2))] * 2), n=40) for a in range(nx) for b in range(ny)]), fg)
            elif k == "rings":
                for q, c in enumerate((fg, pop, fg, bg)):
                    put(disc(x + w / 2, y + h / 2, s * 0.44 * (1 - q * 0.25)), c)
            elif k == "smile":
                put(disc(x + w / 2, y + h / 2, s * 0.42), pop)
                for d in (-1, 1):
                    put(_polys([_ell(x + w / 2 + d * s * 0.13, y + h / 2 - s * 0.1, s * 0.035, s * 0.075, n=40)]), fg)
                put(_clip(disc(x + w / 2, y + h / 2 + s * 0.02, s * 0.25), _polys([_ell(x + w / 2, y + h / 2 - s * 0.045, s * 0.27, s * 0.25, n=80)]), SUB), fg)
            elif k == "pair":                                        # two big discs, the overlap in the page colour
                r = s * 0.36
                A, B = disc(x + w / 2 - r * 0.62, y + h / 2, r), disc(x + w / 2 + r * 0.62, y + h / 2, r)
                put(A, fg)
                put(B, pop)
                put(_clip(A, B, AND), bg)
            elif k == "bounce":                                      # one ball, caught again and again on its way
                for q in range(9):
                    t = q / 8
                    u = (t * 2) % 1.0
                    put(disc(x + w * (0.1 + 0.8 * t), y + h * 0.86 - s * 0.62 * (4 * u * (1 - u)) * (1 - 0.35 * int(t * 2 - 1e-9)) - s * 0.02, s * 0.085), fg if q % 2 == 0 else pop)
                put(_polys([_rect(x, y + h * 0.945, x + w, y + h)]), fg)
            elif k == "stack":
                n = rng.choice([3, 4])
                r = min(h / n / 2, w / 2) * 0.92
                for q in range(n):
                    put(disc(x + w / 2, y + h * (q + 0.5) / n, r), (fg, pop)[q % 2])
            else:
                put(disc(x, y + h, max(w, h) * 0.98 if max(w, h) < 1.4 * s else s * 1.05), fg)
                put(disc(x, y + h, s * 0.66), pop)
                put(disc(x, y + h, s * 0.32), bg)
            continue
        g = s * 0.065
        bw, bh = w - 2 * g, h - 2 * g
        # the words that suit this panel best
        fit = []
        for cand in words:
            if len(cand) == 1:
                n = max(1, min(6, round(bh / (bw / _measure(cand[0], "bebas") * 1000 + g * 0.6))))
                ws = cand * n
            else:
                ws = cand
            keys, hs, f = _stack(ws, bw, bh, g * 0.7)
            fit.append((abs(math.log(max(f, 1e-6) / 1.15)) * (1 if f > 1 else 2.5) + rng.uniform(0, 0.25), cand, ws, keys, hs))
        _, cand, ws, keys, hs = min(fit, key=lambda q: q[0])
        words.remove(cand)
        first = first or " ".join(cand)
        same = len(set(ws)) == 1 and len(ws) > 1
        if same:                                                      # an echo: the same line again and again, growing or shrinking
            keys = [keys[0]] * len(ws)
            grow = [1 + 0.42 * q for q in range(len(ws))]
            grow = grow[::-1] if rng.random() < 0.5 else grow
            tot = bh - g * 0.7 * (len(ws) - 1)
            hs = [tot * q / sum(grow) for q in grow]
        yy, boxes, T, T2 = y + g, [], [], []
        hero = hs.index(max(hs))
        for q, (t, key, hh) in enumerate(zip(ws, keys, hs)):
            S, bx = _word(t, key, x + g, yy, x + w - g, yy + hh)
            c = pc.Pyclipper()
            c.AddPaths(S, pc.PT_SUBJECT, True)
            S = c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD)
            lit = same and q == hero and abs(luminance(pop) - luminance(bg)) > 0.08
            put(S, pop if lit else fg)
            T += S
            if lit:
                T2 += S
            boxes += bx
            yy += hh + g * 0.7
        # the dot always has a job: it stands in for an O, rises behind the word, or runs along the line
        os_ = [b for b in boxes if b[0] == "O"]
        k = rng.choice((["o"] * 4 if os_ and not same else []) + ["sun", "edge", "none", "beads"])
        if k == "o":
            for _, a, b, c, d in (os_ if rng.random() < 0.6 else [rng.choice(os_)]):
                e = g * 0.12
                put(_polys([_rect(a - e, b - e, c + e, d + e)]), bg)
                rx, ry = (c - a) / 2, (d - b) / 2
                r = min(rx, ry)
                if ry > rx * 1.25:                                    # a tall O becomes a pill with a ball in it
                    mx = (a + c) / 2
                    put(_polys([_ell(mx, b + rx, rx, rx, math.pi, 2 * math.pi, 50) + _ell(mx, d - rx, rx, rx, 0, math.pi, 50)]), pop)
                    ys = [b + rx, d - rx]
                    rng.shuffle(ys)
                    put(disc(mx, ys[0], rx * 0.66), bg)
                    if ry > rx * 1.9 and rng.random() < 0.5:
                        put(disc(mx, ys[1], rx * 0.66), fg)
                else:
                    put(disc((a + c) / 2, (b + d) / 2, r), pop)
                    style = rng.choice(["solid", "hole", "half", "ring"])
                    if style == "hole":
                        put(disc((a + c) / 2, (b + d) / 2, r * 0.4), bg)
                    elif style == "half":
                        put(_clip(disc((a + c) / 2, (b + d) / 2, r), _polys([_rect(a, (b + d) / 2, c, d)]), AND), fg)
                    elif style == "ring":
                        put(disc((a + c) / 2, (b + d) / 2, r * 0.66), fg)
                        put(disc((a + c) / 2, (b + d) / 2, r * 0.33), pop)
        elif k in ("sun", "edge"):                                     # one big disc; letters show through it in the page colour
            if k == "sun":
                r = s * rng.uniform(0.27, 0.34)
                B = disc(x + w * rng.choice([0.3, 0.5, 0.7]), y + h * rng.choice([0.35, 0.5, 0.65]), r)
            else:
                r = s * rng.uniform(0.42, 0.55)
                B = disc(x + rng.choice([0, w]), y + rng.choice([0, h]), r)
            put(_clip(B, T, SUB), pop)
            put(_clip(T2, B, AND), bg)
            if abs(luminance(fg) - luminance(pop)) <= 0.12:
                put(_clip(T, B, AND), bg)
        elif k == "beads":                                            # a string of equal beads in the gap between two lines
            cut = y + g + hs[0] + g * 0.35 if len(hs) > 1 else y + h - g * 0.5
            r = g * 0.62
            n = int((w - 2 * g) / (r * 3))
            for q in range(n + 1):
                put(disc(x + g + r + (w - 2 * g - 2 * r) * q / n, cut, r * 1.18), bg)
            for q in range(n + 1):
                put(disc(x + g + r + (w - 2 * g - 2 * r) * q / n, cut, r), pop)
    seal(doc, W, H)
    title = f"{first.title()} Bold Type Poster with Dots and Color Panels, Big Condensed Lettering, Loud Modern Event Banner Style Background"
    return doc, _out("type_dots", "Big Type and Dots Poster", title, ["Bold Typography Poster", "Type and Dots Collage", "Event Poster Lettering"],
                     "Big tight lettering in blocks of clashing colour, with dots standing in for letters and rolling between the lines.",
                     ["typography", "poster", "dots", "lettering", "bold type", "event", "party", "circles", "color block"], cols, cols[0])


# ---------------------------------------------------------------- fine line letters
def _arc(cx, cy, rx, ry, a0, a1, n=26):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# strokes on a grid two wide and four high, with real curves
_BOWL = lambda cy, r=1.0, x=2.0: [(0, cy - 1)] + _arc(x - r, cy, r, 1, -90, 90) + [(0, cy + 1)]
LETTERS = {"A": [[(0, 4), (1, 0), (2, 4)], [(0.42, 2.75), (1.58, 2.75)]], "B": [[(0, 0), (0, 4)], _BOWL(1, 0.9, 1.85), _BOWL(3)], "C": [_arc(1, 1.05, 1, 1.05, -28, -180) + _arc(1, 2.95, 1, 1.05, 180, 28)],
           "D": [[(0, 0), (0, 4)], [(0, 0)] + _arc(0.8, 1.2, 1.2, 1.2, -90, 0) + _arc(0.8, 2.8, 1.2, 1.2, 0, 90) + [(0, 4)]], "E": [[(2, 0), (0, 0), (0, 4), (2, 4)], [(0, 2), (1.6, 2)]], "F": [[(2, 0), (0, 0), (0, 4)], [(0, 2), (1.6, 2)]],
           "G": [_arc(1, 1.05, 1, 1.05, -28, -180) + _arc(1, 2.95, 1, 1.05, 180, 0) + [(2, 2.1), (1.15, 2.1)]], "H": [[(0, 0), (0, 4)], [(2, 0), (2, 4)], [(0, 2), (2, 2)]], "I": [[(1, 0), (1, 4)]],
           "J": [[(1.7, 0), (1.7, 3)] + _arc(0.85, 3, 0.85, 1, 0, 165)], "K": [[(0, 0), (0, 4)], [(1.9, 0), (0.05, 2.35)], [(0.65, 1.7), (2, 4)]], "L": [[(0, 0), (0, 4), (1.8, 4)]], "M": [[(0, 4), (0, 0), (1, 2.3), (2, 0), (2, 4)]], "N": [[(0, 4), (0, 0), (2, 4), (2, 0)]],
           "O": [_arc(1, 1.05, 1, 1.05, -90, -180) + _arc(1, 2.95, 1, 1.05, 180, 0) + _arc(1, 1.05, 1, 1.05, 0, -90)], "P": [[(0, 0), (0, 4)], [(0, 0)] + _arc(0.95, 1.1, 1.05, 1.1, -90, 90) + [(0, 2.2)]], "R": [[(0, 0), (0, 4)], [(0, 0)] + _arc(0.95, 1.05, 1.0, 1.05, -90, 90) + [(0, 2.1)], [(0.85, 2.1), (2, 4)]],
           "S": [_arc(1, 1, 1, 1, -25, -270) + _arc(1, 3, 1, 1, -90, 155)[1:]], "T": [[(0, 0), (2, 0)], [(1, 0), (1, 4)]], "U": [[(0, 0), (0, 3)] + _arc(1, 3, 1, 1, 180, 0) + [(2, 0)]], "V": [[(0, 0), (1, 4), (2, 0)]],
           "W": [[(0, 0), (0.5, 4), (1, 1.5), (1.5, 4), (2, 0)]], "Y": [[(0, 0), (1, 2), (2, 0)], [(1, 2), (1, 4)]], "Z": [[(0, 0), (2, 0), (0, 4), (2, 4)]]}
SAY = [["DREAM", "SHINE", "SMILE"], ["MAGIC", "NIGHT"], ["SOUND", "SPACE"], ["OCEAN", "BLOOM"], ["GRACE", "UNITY", "HONOR"], ["GLOW"], ["CALM", "MIND"], ["WONDER"], ["STARS", "ABOVE"], ["FOCUS"], ["BRAVE", "HEART"], ["JOY"], ["LUCKY"], ["SLOW", "TIME"], ["MOON"], ["BE", "KIND"],
       ["MUSE"], ["GOLD"], ["OPEN", "MIND"], ["ECHO"], ["LUMEN"], ["COSMIC"], ["ZEN"], ["KEEP", "GOING"]]
INKS = [("White on Black", "#000000", ["#FFFFFF", "#C8C8D0"]), ("Gold on Navy", "#0A1230", ["#FFF3C8", "#E8B23A", "#C07A1E"]), ("Neon", "#07060F", ["#2AF0FF", "#8A5AFF", "#FF3EC8"]), ("Indigo on Cream", "#F6F0E2", ["#1B1B5A", "#7A1E6A", "#C8402A"]),
        ("Sunset", "#140A1E", ["#FFE08A", "#FF6A4A", "#D82A8A"]), ("Blueprint", "#0E3A8C", ["#FFFFFF", "#A8D0FF"]), ("Banknote Green", "#EEF3E4", ["#0E5A3A", "#1E7A6A", "#2A4A8A"]), ("Copper on Forest", "#0C211B", ["#FFD9B0", "#E08A4A", "#7AD0B0"])]


def _split(path):
    """Cut a path at its sharp corners; curves stay whole."""
    out, cur = [], [path[0]]
    for i in range(1, len(path)):
        cur.append(path[i])
        if i < len(path) - 1:
            a = math.atan2(path[i][1] - path[i - 1][1], path[i][0] - path[i - 1][0])
            b = math.atan2(path[i + 1][1] - path[i][1], path[i + 1][0] - path[i][0])
            if abs((b - a + math.pi) % (2 * math.pi) - math.pi) > 0.6:
                out.append(cur)
                cur = [path[i]]
    return out + [cur]


def _walk(path, step):
    """Evenly spaced points along a path, corners softened -> [(x, y, nx, ny)]."""
    P = []
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        P += [(x0 + (x1 - x0) * q / n, y0 + (y1 - y0) * q / n) for q in range(n)]
    P.append(path[-1])
    N = len(P)
    out = []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 4)], P[min(N - 1, i + 4)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        out.append((x, y, -(b[1] - a[1]) / d, (b[0] - a[0]) / d))
    return out


def line_letters(rng, W, H, pal=None):
    name, base, cols = rng.choice(INKS)
    doc = Doc(W, H, base)
    for l in ("Backdrop", "Lines"):
        doc.layer(l)
    m = min(W, H)
    wide = W / H
    say = rng.choice([s for s in SAY if (len(s) > 1 if wide < 1.25 else True) and (len(s) < 3 or wide < 1.6)])
    rows, n = len(say), max(len(w) for w in say)
    mg = m * 0.1
    r = 0.36 if rows > 1 else rng.choice([0.34, 0.42])                # half a stroke, in grid units
    gap, lead = 0.36, 0.62
    k = (W - 2 * mg) / (n * (2 + 2 * r) + (n - 1) * gap)
    ky = (H - 2 * mg) / (rows * (4 + 2 * r) + (rows - 1) * lead)
    k, ky = min(k, ky * 1.25), min(ky, k * 1.45)
    ramp = _ramp(cols, 60)
    a0 = rng.uniform(-0.5, 0.5)
    w0 = m * 0.00085
    tone = lambda x, y: ramp[max(0, min(59, int((0.5 + ((y / H - 0.5) * math.cos(a0) + (x / W - 0.5) * math.sin(a0)) * 1.15) * 59)))]

    def ln(pts, col, closed=False, w=w0, layer="Lines"):
        doc.add(layer, Shape(polygon(pts, closed=closed), stroke=col, width=w, join="round"))
    # a quiet engraved medallion or frame behind the words
    faint = lambda c, f=0.72: mix(c, base, f)
    deco = rng.choice(["medallion", "medallion", "frame", "rays", "none"])
    if deco == "medallion":
        R = m * 0.47
        a, b, c = rng.choice([(7, 3, 0.2), (11, 4, 0.16), (9, 2, 0.22), (13, 5, 0.14)])
        for z in range(18):
            f = 1 - z * 0.018
            ln([(W / 2 + R * f * (0.78 + c * math.cos(a * t + z * 0.13)) * math.cos(b * t), H / 2 + R * f * (0.78 + c * math.cos(a * t + z * 0.13)) * math.sin(b * t)) for t in (q / 720 * 2 * math.pi for q in range(720))], faint(ramp[z * 3], 0.74), True, w0 * 0.8, "Backdrop")
    elif deco == "rays":
        for z in range(180):
            t = z / 180 * 2 * math.pi
            ln([(W / 2 + m * 0.12 * math.cos(t), H / 2 + m * 0.12 * math.sin(t)), (W / 2 + W * math.cos(t + 0.5), H / 2 + W * math.sin(t + 0.5))], faint(ramp[int(z / 3)], 0.82), False, w0 * 0.8, "Backdrop")
    if deco in ("frame", "medallion"):                                # a woven border
        e, A = m * 0.045, m * 0.014
        for z in range(8):
            ph = z / 8 * 2 * math.pi
            for hor, L, c0 in ((1, W - 2 * e, e), (1, W - 2 * e, H - e), (0, H - 2 * e, e), (0, H - 2 * e, W - e)):
                cyc = max(4, round(L / (m * 0.09)))
                pts = [(e + L * q / 400, c0 + A * math.sin(q / 400 * cyc * 2 * math.pi + ph)) for q in range(401)]
                ln(pts if hor else [(b, a) for a, b in pts], faint(ramp[z * 7], 0.35), False, w0 * 0.8, "Backdrop")
    looks = ["braid", "braid", "tube", "pulse", "lace"]
    one = rng.random() < 0.7
    look = rng.choice(looks)
    cyc0 = rng.choice([1.05, 1.4, 1.9])
    Y = (H - (rows * (4 + 2 * r) + (rows - 1) * lead) * ky) / 2
    prev = None
    for word in say:
        adv = [(0.9 if ch == "I" else 2) + 2 * r for ch in word]
        kk = min(k * 1.25, (W - 2 * mg) / (sum(adv) + gap * (len(word) - 1)))     # short words spread out to the same width
        X = (W - (sum(adv) + gap * (len(word) - 1)) * kk) / 2
        for ch, ad in zip(word, adv):
            if not one:
                look = rng.choice([q for q in looks if q != prev])
                prev = look
            sh = 0.55 if ch == "I" else 0
            R = r * min(kk, ky)
            for path in [q for p_ in LETTERS[ch] for q in (_split(p_) if look == "braid" else [p_])]:
                pts = [(X + (u - sh + r) * kk, Y + (v + r) * ky) for u, v in path]
                closed = math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 1
                Q = _walk(pts, R * 0.07)
                N = len(Q) - 1
                L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(Q, Q[1:]))
                cut = lambda P: [(P[i:i + 26]) for i in range(0, max(1, len(P) - 1), 25)]      # short runs, so the colour can follow the page

                def draw(P, w=w0):
                    for c in cut(P):
                        if len(c) > 1:
                            ln(c, tone(*c[len(c) // 2]), False, w)
                if look == "braid":                                    # strands swinging from side to side, all of one length
                    cy = max(1, round(L / (R * 2 * cyc0 * 1.6)))
                    ns = 16
                    for z in range(ns):
                        ph = z / ns * 2 * math.pi
                        draw([(x + nx * R * 0.96 * math.sin(i / N * cy * 2 * math.pi + ph), y + ny * R * 0.96 * math.sin(i / N * cy * 2 * math.pi + ph)) for i, (x, y, nx, ny) in enumerate(Q)])
                    for e in (-1, 1):
                        draw([(x + nx * R * e, y + ny * R * e) for x, y, nx, ny in Q], w0 * 2.2)
                elif look == "tube":                                   # a circle slid along
                    st = max(1, round(R * 0.15 / (L / N)))
                    for i in range(0, N + 1, st):
                        x, y, _, _ = Q[i]
                        ln(_ell(x, y, R, R, n=54), tone(x, y), True)
                elif look == "pulse":                                  # the same, but breathing: beads on a string
                    st = max(1, round(R * 0.12 / (L / N)))
                    cy = max(1, round(L / (R * 2.3)))
                    for i in range(0, N + 1, st):
                        x, y, _, _ = Q[i]
                        f = 0.42 + 0.58 * abs(math.sin(i / N * cy * math.pi + math.pi / 2))
                        ln(_ell(x, y, R * f, R * f, n=54), tone(x, y), True)
                else:                                                  # loops, like lace: a point circling while it travels
                    cy = max(2, round(L / (R * 0.34)))
                    for z in range(3):
                        ph = z / 3 * 2 * math.pi
                        P = []
                        M = cy * 26
                        for q in range(M + 1):
                            f = q / M * N
                            i = min(N - 1, int(f))
                            x, y = Q[i][0] + (Q[i + 1][0] - Q[i][0]) * (f - i), Q[i][1] + (Q[i + 1][1] - Q[i][1]) * (f - i)
                            P.append((x + R * math.cos(q / 26 * 2 * math.pi + ph), y + R * math.sin(q / 26 * 2 * math.pi + ph)))
                        draw(P, w0 * 0.9)
            X += (ad + gap) * kk
        Y += (4 + 2 * r + lead) * ky
    title = f"{' '.join(say).title()} Lettering Woven from Fine Lines, {name}, Engraved Guilloche Style Typography with Ornament, Geometric Poster Background"
    return doc, _out("line_letters", "Fine Line Lettering", title, ["Fine Line Typography", "Woven Line Letters", "Guilloche Word Art"],
                     "Words spun from hundreds of hair-thin threads that braid, breathe and turn, over a quiet engraved ornament.",
                     ["typography", "line art", "guilloche", "engraving", "lettering", "spirograph", "thin lines", "word art", "ornament"], cols + [base], base)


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
