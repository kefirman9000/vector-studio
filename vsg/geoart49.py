"""Four more looks from the reference folders (own designs):
  agate_slices - polished stone slices with hundreds of fine bands and a crystal heart
  mixtapes     - a wall of cassettes, every label another little design
  cat_paws     - a crowd of raised cat paws
  drop_words   - lettering from stacked drops and hairline loops"""
import math

import pyclipper as pc

from . import wordbank as _wb
from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart27 import _soft
from .geoart5 import _letter, _off
from .overprint import SC
from .retro3d import seal

HEART = [(16 * math.sin(t) ** 3 / 16, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in (TAU * i / 60 for i in range(60))]


def _tools(k):
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    return fix


def _word(text, h, key="bebas"):
    """Clipper outlines of a word, h high, left top at 0; and its width."""
    out, x = [], 0.0
    for c in text:
        if c == " ":
            x += 0.32 * h
            continue
        L, w = _letter(c, key)
        q = h / 1000
        out += [[(p / SC * q + x, r / SC * q) for p, r in ring] for ring in L]
        x += w * q + 0.07 * h
    return out, x - 0.07 * h


# ---------------------------------------------------------------- agate
#        ground, stones: each a run of colours from the rim to the heart; rim metal
STONE = [("#F4EFE8", [["#1E2F5C", "#3F6FB0", "#A8CDE8", "#F6F4EE", "#5F9FC8", "#22477F", "#DCEAF2"], ["#4A1F5A", "#9A4FA0", "#E8B0D8", "#FBEFF6", "#B878C8", "#5A2A78", "#F2D8EE"], ["#0F4A48", "#2F9A8A", "#A8E0CC", "#F4FAF2", "#4FB8A0", "#17635C", "#DDF2E6"], ["#7A2A1E", "#D8683A", "#F8C890", "#FFF4E2", "#E88A4A", "#9A3A24", "#FBE0C0"]], "#D8A848"), ("#141424", [["#0A2A5A", "#1F6FD0", "#6FD8F8", "#F2FFFF", "#2F9AE8", "#14306F", "#A8F0FF"], ["#4A0F4A", "#D02F9A", "#FF9AD8", "#FFF0FA", "#E85AB8", "#6A1A6F", "#FFC8EC"], ["#5A2A08", "#F28A1E", "#FFD878", "#FFFBE8", "#F7A93A", "#8A4410", "#FFEAB0"], ["#063F3A", "#12A88A", "#7AF0C8", "#F0FFF8", "#2FD0A8", "#0A5F58", "#B8FFE4"]], "#F0C860"),
         ("#2A3A38", [["#5A2A1E", "#B8684A", "#E8B898", "#FBF0E4", "#C88868", "#7A3F2E", "#F2D8C4"], ["#1F3F3A", "#5F8F7F", "#B8D4C4", "#F6F8F0", "#84AE9C", "#2F564E", "#DCE8DE"], ["#4A3A1E", "#B08F4A", "#E4CC94", "#FBF6E6", "#C8A868", "#6A5228", "#F0E2BE"], ["#3A2A4A", "#86689A", "#CDB6D8", "#F8F2FA", "#A488B8", "#54406A", "#E6D8EC"]], "#E0B860"), ("#FBD9D0", [["#A82848", "#F06A8A", "#FFC4CC", "#FFF6F4", "#F58FA4", "#C83A5C", "#FFDDE0"], ["#1F5A6A", "#4FB0B8", "#BCE8E4", "#F6FEFC", "#78CCCC", "#2A7482", "#DCF6F2"], ["#B85A1E", "#F8A048", "#FFDCA4", "#FFFAEE", "#FBBA70", "#D07428", "#FFECCC"], ["#4A3F8A", "#8F80D8", "#D0C8F6", "#FAF8FF", "#ACA0E6", "#5F529F", "#E6E0FC"]], "#D89A40")]


def agate_slices(rng, W, H, pal=None):
    bg, runs, gold = _colors(rng, STONE)
    doc, k, X, Y, m = _start(W, H, bg)
    v, ch = rng.uniform, rng.choice
    dark = luminance(bg) < 0.3
    fix = _tools(k)
    # stones of different size that push each other apart
    n = max(2, round(X * Y * ch([3.2, 4.5, 6.5])))
    base = math.sqrt(X * Y / n) * 0.5
    st = [[v(0.1, X - 0.1), v(0.1, Y - 0.1), base * v(0.72, 1.22)] for _ in range(n)]
    for _ in range(500):
        for i in range(n):
            for j in range(i):
                a, b = st[i], st[j]
                dx, dy = a[0] - b[0], a[1] - b[1]
                d = math.hypot(dx, dy) or 1e-6
                w = (a[2] + b[2]) * 1.16
                if d < w:
                    g = (w - d) / d * 0.25
                    a[0] += dx * g
                    a[1] += dy * g
                    b[0] -= dx * g
                    b[1] -= dy * g
            q = st[i]
            q[0], q[1] = min(X + q[2] * 0.2, max(-q[2] * 0.2, q[0])), min(Y + q[2] * 0.2, max(-q[2] * 0.2, q[1]))
    keep = []
    for q in sorted(st, key=lambda q: -q[2]):                                 # whoever still sits on another goes
        if all(math.hypot(q[0] - p[0], q[1] - p[1]) > (q[2] + p[2]) * 1.1 for p in keep):
            keep.append(q)
    st = keep
    small = []
    for tr in range(9000):                                                    # little ones fill the gaps
        x, y, r = v(0, X), v(0, Y), base * (v(0.5, 0.8) if tr < 2500 else v(0.28, 0.5) if tr < 5500 else v(0.12, 0.26))
        if all(math.hypot(x - q[0], y - q[1]) > (r + q[2]) * 1.13 for q in st + small):
            small.append([x, y, r])
    order = list(range(len(runs)))
    later, shadows = [], []
    for idx, (x, y, R) in enumerate(st + small):
        run = runs[order[(idx * 2 + idx // len(runs)) % len(runs)]]
        big = R > base * 0.5
        N = 220 if big else 120
        ph = [(v(0, TAU), v(0, TAU)) for _ in range(7)]
        am = [0.0, 0.05, 0.05, 0.035, 0.022, 0.014, 0.009]
        fine = [(v(0, TAU), ch([9, 11, 13, 17]), v(0.003, 0.009)) for _ in range(3)]
        ex, ey = v(-0.16, 0.16), v(-0.16, 0.16)                               # the heart sits off centre
        sq, ta = v(0.78, 1.0), v(0, math.pi)

        def shape(t, N=N, ph=ph, fine=fine, ex=ex, ey=ey, sq=sq, ta=ta, x=x, y=y, R=R):
            """The band at t: 1 on the rim, 0 in the heart."""
            P = []
            for i in range(N):
                a = TAU * i / N
                g = 1.0
                for h_ in range(1, 7):
                    p = ph[h_][0] + (ph[h_][1] - ph[h_][0]) * 0.35 * (1 - t)
                    g += am[h_] * 1.25 * math.sin(h_ * a + p)
                for p, f, q in fine:
                    g += q * math.sin(f * a + p + 2.2 * (1 - t)) * (0.4 + 0.9 * math.sin(math.pi * t))
                r = R * t * g
                u, w = _rot([(r * math.cos(a), r * math.sin(a) * sq)], ta)[0]
                P.append((x + ex * R * (1 - t) + u, y + ey * R * (1 - t) + w))
            return k.poly(P)
        A = shape(1.0)
        n_ = 26
        for q in range(n_):                                                   # soft shadow on the table, under every stone
            g = q / (n_ - 1)
            o = 0.05 * R / 0.2
            shadows.append((q, [[(int(p + 0.35 * o * k.U * SC), int(w + 0.6 * o * k.U * SC)) for p, w in r] for r in _off(A, o * (0.42 - 0.6 * g) * k.U, pc.JT_ROUND)]))
        later.append((shape, A, x, y, R, run, big, ex, ey))
    for q in range(26):
        Z = fix([r for i, P in shadows if i == q for r in P])
        if Z:
            k.put(Z, mix(bg, "#000000" if dark else mix(gold, "#3A2030", 0.7), (0.5 if dark else 0.42) * ((q + 1) / 26) ** 1.4))
    for shape, A, x, y, R, run, big, ex, ey in later:
        S = _off(A, 0.0045 * k.U, pc.JT_ROUND)
        _soft(k, S, gold, mix(gold, "#3A1E08", 0.7), 0.8, 0.012, 0.7, 10, 0.5)
        heart = v(0.2, 0.34) if big else v(0.16, 0.3)
        bands = int(64 if big else 26)
        cuts = [0.0]
        while cuts[-1] < 1:
            cuts.append(cuts[-1] + ch([0.5, 0.7, 1.0, 1.0, 1.5, 2.4]) / bands)
        turns = v(1.0, 1.35)
        for i, c in enumerate(cuts[:-1]):
            t = 1 - (1 - heart) * c
            f = c * turns * (len(run) - 1)
            a, b = run[int(f) % len(run)], run[(int(f) + 1) % len(run)]
            col = mix(a, b, f - int(f))
            col = mix(col, WHITE, 0.42) if i % 5 == 2 else mix(col, "#101020", 0.16) if i % 7 == 4 else col
            k.put(shape(t), col)
        # the crystal heart: facets round a hollow
        Q = shape(heart)
        k.put(Q, mix(run[3], run[2], 0.4))
        cx, cy = x + ex * R * (1 - 0.0), y + ey * R
        hr = R * heart
        m_ = 26 if big else 14
        pts = [(cx, cy)]
        rings = [(0.36, 7), (0.68, 12), (1.1, 17)] if big else [(0.5, 6), (1.1, 10)]
        last = None
        cells = []
        for g, c_ in rings:
            now = [(cx + hr * g * v(0.88, 1.12) * math.cos(TAU * (i + v(-0.2, 0.2)) / c_), cy + hr * g * v(0.88, 1.12) * math.sin(TAU * (i + v(-0.2, 0.2)) / c_)) for i in range(c_)]
            if last is None:
                cells += [[(cx, cy), now[i], now[(i + 1) % c_]] for i in range(c_)]
            else:
                L_ = len(last)
                for i in range(c_):
                    a, b = now[i], now[(i + 1) % c_]
                    p = last[int((i + 0.5) / c_ * L_) % L_]
                    cells.append([p, a, b])
                for i in range(L_):
                    a, b = last[i], last[(i + 1) % L_]
                    p = now[int((i + 0.5) / L_ * c_) % c_]
                    cells.append([a, b, p])
            last = now
        del m_, pts
        for c_ in cells:
            Z = _clip(fix(k.poly(c_)), Q, AND)
            if Z:
                k.put(_off(Z, 0.0004 * k.U, pc.JT_MITER), mix(mix(run[2], run[1], v(0, 0.8)), WHITE, v(0.0, 0.75)))
        for _ in range(9 if big else 3):                                      # sparkles
            a, d, g = v(0, TAU), v(0, 0.75) * hr, v(0.05, 0.12) * hr
            k.put(k.poly([(cx + d * math.cos(a) + p * g, cy + d * math.sin(a) + q * g) for p, q in ((0, -1), (0.16, -0.16), (1, 0), (0.16, 0.16), (0, 1), (-0.16, 0.16), (-1, 0), (-0.16, -0.16))]), WHITE)
    seal(doc, W, H)
    title = "Agate Slices With Fine Colored Bands, Crystal Hearts And Golden Edges, Polished Gemstone Collection Illustration"
    return doc, _out("agate_slices", "Agate Slices With Gold Rims", title, ["Agate Stone Slices", "Geode Crystals With Gold", "Gemstone Background"], "Polished stone slices with dozens of fine bands around a crystal heart, each with a golden rim.",
                     ["agate", "geode", "gemstone", "crystal", "mineral", "stone", "slices", "gold", "bands", "luxury", "geology", "marble", "natural"], [r[1] for r in runs[:4]], bg)


# ---------------------------------------------------------------- cassettes
#        wall, ink, whites, shells (6), bright (6)
TAPE = [("#F2B544", "#241A2E", "#FFF6E4", ["#2B2838", "#F2F0E8", "#E8503A", "#2F7F8F", "#F7D8B0", "#5A3F7A"], ["#F2603C", "#FFC93C", "#2FA39A", "#F27CA8", "#3F6FC8", "#7A4FB0"]), ("#2A2350", "#120E26", "#F6F0FF", ["#17132E", "#F4F0FF", "#FF4F8F", "#2FC8D8", "#6A4FE0", "#FFB43A"], ["#FF5FA8", "#3FE0E8", "#FFD83A", "#8A5FFF", "#FF8A3C", "#5FF0A0"]), ("#8FC8C0", "#26323A", "#FFFBF0", ["#33434A", "#FFFDF4", "#F28A6A", "#F7D070", "#4F8F9A", "#E8A8B8"], ["#F2705A", "#F7C24A", "#3F8F96", "#F29AB0", "#5F7FC0", "#8FB85A"]), ("#E8C8B0", "#3A2018", "#FFF8EC", ["#4A2A1E", "#FFF6E6", "#B8482E", "#D8963A", "#5F7A4A", "#8A5A3A"], ["#D8542E", "#F2B23A", "#6F8F4A", "#E88A6A", "#4F7F8A", "#A84A5A"])]
NAMES = ["ROAD TRIP", "SUMMER MIX", "SIDE A", "SLOW JAMS", "LOVE SONGS", "PARTY 89", "MIDNIGHT", "FUNK VOL 2", "RAINY DAY", "BEST OF", "DEMO TAPE", "DISCO", "FOR YOU", "SUNDAY", "BEACH MIX", "LOUD", "KARAOKE", "NEW WAVE", "DO NOT ERASE", "MOMS TAPE", "TOP 40", "GARAGE", "WORKOUT", "JAZZ", "SPACE ECHO", "DREAMS"]


def mixtapes(rng, W, H, pal=None):
    wall, ink, white, shells, br = _colors(rng, TAPE)
    doc, k, X, Y, m = _start(W, H, wall)
    v, ch = rng.uniform, rng.choice
    fix = _tools(k)
    lw = 0.0022
    how = ch(["tiles", "tilt", "tilt", "spill"])
    w0 = ch([0.36, 0.42, 0.5]) * (0.92 if X < 1 else 1.0)
    nx = max(1, round(X / (w0 * 1.12)))
    names = []

    def tape(x, y, w, a, loose=False):
        """One cassette w wide round (x, y), turned by a."""
        s = w / 100.0
        G = lambda pts: k.poly([(x + p * s, y + q * s) for p, q in _rot(pts, a)])

        def box(x0, y0, x1, y1, r=0.0):
            if not r:
                return G([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
            P = []
            for cx, cy, t0 in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)):
                P += [(cx + r * math.cos(t0 + math.pi / 2 * i / 8), cy + r * math.sin(t0 + math.pi / 2 * i / 8)) for i in range(9)]
            return G(P)
        disc = lambda cx, cy, r, r2=None, n=48: G([(cx + r * math.cos(TAU * i / n), cy + (r2 or r) * math.sin(TAU * i / n)) for i in range(n)])

        def put(P, c, line=1.0):
            if not P:
                return
            if line:
                k.put(_off(P, lw * line * k.U, pc.JT_ROUND), ink)
            k.put(P, c)
        shell = ch(shells)
        light = luminance(shell) > 0.4
        lab = ch([c for c in [white, white] + br if c != shell])
        k.put([[(int(p + 0.012 * k.U * SC), int(q + 0.017 * k.U * SC)) for p, q in r] for r in box(-50, -32, 50, 32, 4)], mix(wall, ink, 0.42))
        put(box(-50, -32, 50, 32, 4), shell, 1.5)
        k.put(_clip(box(-50, -32, 50, 32, 4), box(-48.6, -30.6, 51.5, 33.5, 4), SUB), mix(shell, WHITE, 0.35))
        k.put(_clip(box(-50, -32, 50, 32, 4), box(-51.5, -33.5, 48.6, 30.4, 4), SUB), mix(shell, ink, 0.25))
        for u in (-46, 46):
            for w_ in (-28, 28):
                put(disc(u, w_, 1.7), mix(shell, WHITE if not light else ink, 0.3), 0.6)
                k.put(G([(u - 1.1, w_ - 0.3), (u + 1.1, w_ - 0.3), (u + 1.1, w_ + 0.3), (u - 1.1, w_ + 0.3)]), ink)
        put(G([(-33, 32), (-29, 18.5), (29, 18.5), (33, 32)]), mix(shell, ink if light else WHITE, 0.13), 1.0)
        for u in (-24, 24):
            put(disc(u, 26.5, 2.4), wall, 0.7)
        for u in (-12, 12):
            put(box(u - 1.7, 24.6, u + 1.7, 28, 0.6), wall, 0.7)
        # the label and its design
        L = box(-43.5, -28, 43.5, 14.5, 2.6)
        put(L, lab, 1.0)
        J = lambda A: _clip(A if len(A) == 1 else fix(A), L, AND)
        cs = rng.sample([c for c in br if c != lab], 4)
        kind = ch(["bands", "sun", "waves", "check", "rays", "zig", "dots", "palm", "rainbow", "blocks", "hearts", "stars", "smile", "slant", "mount", "groove"])

        def lay(A, c):
            A = J(A)
            if A:
                k.put(A, c)
        if kind == "bands":
            for i in range(4):
                lay(box(-50, -2 + 4.2 * i, 50, 1.6 + 4.2 * i), cs[i])
        elif kind == "rainbow":
            for i in range(5):
                lay(disc(0, 16, 40 - 5.2 * i, 30 - 4.4 * i), (cs + [lab])[i])
        elif kind == "sun":
            lay(box(-50, -14, 50, 20), cs[0])
            lay(disc(0, 9, 19), cs[1])
            for i in range(4):
                lay(box(-50, 0.5 + 3.7 * i, 50, 1.6 + 4.0 * i), cs[0])
        elif kind == "waves":
            for i in range(4):
                P = [(-50 + 100 * j / 60, -9 + 6.4 * i + 2.6 * math.sin(j * 0.42 + i * 1.1)) for j in range(61)]
                lay(G(P + [(50, 20), (-50, 20)]), cs[i])
        elif kind == "check":
            for i in range(15):
                for j in range(5):
                    if (i + j) % 2:
                        lay(box(-43.5 + 5.8 * i, -14.5 + 5.8 * j, -37.7 + 5.8 * i, -8.7 + 5.8 * j), cs[j % 2])
        elif kind == "rays":
            for i in range(24):
                t0, t1 = math.pi * i / 24 + math.pi, math.pi * (i + 1) / 24 + math.pi
                lay(G([(0, 14.5), (90 * math.cos(t0), 14.5 + 90 * math.sin(t0)), (90 * math.cos(t1), 14.5 + 90 * math.sin(t1))]), cs[i % 3])
        elif kind == "zig":
            for i in range(4):
                P = [(-48 + 6 * j, -10 + 6 * i + (3.4 if j % 2 else 0)) for j in range(17)]
                lay(G(P + [(p, q + 4.0) for p, q in reversed(P)]), cs[i])
        elif kind == "dots":
            for i in range(15):
                for j in range(5):
                    lay(disc(-42 + 6 * i + 3 * (j % 2), -11 + 5.8 * j, 1.9, None, 24), cs[(i + j) % 3])
        elif kind == "palm":
            lay(box(-50, -14.5, 50, 20), cs[0])
            lay(disc(20, -2, 9.5), cs[1])
            lay(G([(-50, 8), (50, 8), (50, 20), (-50, 20)]), cs[2])
            for u in (-31, -22):
                P = [(u, 14.5), (u + 1.2, 4), (u + 3.4, -5)]
                lay(fix(pen(k, [(x + p * s, y + q * s) for p, q in _rot(smooth(P, False, 6), a)], 1.3 * s)), ink)
                for t in (-2.9, -2.3, -1.4, -0.7, -0.1, 0.35, 2.8):
                    e = (u + 3.4 + 8.5 * math.cos(t), -5 + 6.2 * math.sin(t) + 2)
                    lay(fix(pen(k, [(x + p * s, y + q * s) for p, q in _rot(smooth([(u + 3.4, -5), ((u + 3.4 + e[0]) / 2, (-5 + e[1]) / 2 - 2.4), e], False, 6), a)], 1.1 * s)), ink)
        elif kind == "blocks":
            u = -43.5
            i = 0
            while u < 43.5:
                g = ch([4, 7, 10, 14])
                lay(box(u, -14.5, u + g, 14.5), (cs + [lab])[i % 5])
                u += g
                i += 1
        elif kind in ("hearts", "stars"):
            for i in range(9):
                for j in range(3):
                    cx, cy, g = -39 + 9.8 * i + 4.9 * (j % 2), -9.5 + 9.2 * j, 3.3
                    lay(G([(cx + p * g, cy + q * g) for p, q in HEART]) if kind == "hearts" else G([(cx + p, cy + q) for p, q in _star(0, 0, 3.9, 5, 0.48)]), cs[(i + j) % 3])
        elif kind == "smile":
            lay(box(-50, -14.5, 50, 20), cs[0])
            for u in (-31, 31):
                lay(disc(u, 1, 10), cs[1])
                for e in (-3.2, 3.2):
                    lay(disc(u + e, -1.8, 1.2, 2.2), ink)
                lay(fix(pen(k, [(x + p * s, y + q * s) for p, q in _rot([(u + 5.6 * math.cos(t), 2.2 + 4.6 * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))], a)], 1.1 * s)), ink)
        elif kind == "slant":
            for i in range(18):
                lay(G([(-60 + 7 * i, 20), (-56 + 7 * i, 20), (-36 + 7 * i, -14.5), (-40 + 7 * i, -14.5)]), cs[i % 4])
        elif kind == "mount":
            lay(box(-50, -14.5, 50, 20), cs[0])
            lay(disc(-24, -4, 6), cs[1])
            for pk, c in (([(-50, 14.5), (-36, 2), (-28, 7), (-10, -10), (6, 8), (18, -4), (36, 9), (50, 2), (50, 20), (-50, 20)], cs[2]), ([(-50, 14.5), (-30, 8), (-14, 12), (6, 5), (24, 11), (50, 6), (50, 20), (-50, 20)], cs[3])):
                lay(G(pk), c)
        else:
            for i in range(5):
                P = [(-50 + 100 * j / 60, -12 + 5.5 * i + 7 * math.sin(j * 0.13 + 0.5)) for j in range(61)]
                lay(G(P + [(p, q + 3.4) for p, q in reversed(P)]), cs[i % 4])
        # the strip somebody wrote on
        put(box(-39, -25, 39, -15.2, 1.2), white, 0.7)
        k.put(box(-37, -17.2, 37, -16.9), mix(white, ink, 0.35))
        if not names:
            names.extend(rng.sample(NAMES, len(NAMES)))
        text = names.pop()
        O, wd = _word(text, 5.6, "bebas")
        f = min(1.0, 58 / wd)
        o0 = -31.5
        put(box(-37.4, -24, -32.6, -18.2, 0.8), cs[0], 0.6)
        A1, wa = _word(ch("AB"), 4.2, "bebas")
        ev = lambda R_, dx, dy, g: [[(int(((x + q[0]) * k.U + k.cx) * SC), int(((y + q[1]) * k.U + k.cy) * SC)) for q in _rot([((p * g + dx) * s, (r * g + dy) * s) for p, r in ring], a)] for ring in R_]
        k.put(ev(A1, -35 - wa / 2, -23.3, 1.0), white if luminance(cs[0]) < 0.45 else ink)
        k.put(ev(O, o0 + 1.5, -23.2, f), ink)
        # window and reels
        put(box(-30, -9.5, 30, 10, 5), mix(shell, ink, 0.55) if light else mix(shell, "#000000", 0.35), 1.2)
        put(box(-13, -6.5, 13, 7, 1.5), "#2A1E1A", 0.7)
        full = v(0.25, 0.75)
        Wn = box(-13, -6.5, 13, 7, 1.5)
        for e, q in ((-1, full), (1, 1 - full)):
            Z = _clip(disc(e * 18, 0.2, 7 + 11 * q), Wn, AND)
            if Z:
                k.put(Z, "#5A3A2A")
                for g in (0.9, 0.78, 0.66):
                    R_ = _clip(_clip(disc(e * 18, 0.2, (7 + 11 * q) * g), disc(e * 18, 0.2, (7 + 11 * q) * g - 0.35), SUB), Wn, AND)
                    if R_:
                        k.put(R_, "#7A5440")
            put(disc(e * 18, 0.2, 7.3), white, 0.9)
            t0 = v(0, 1)
            put(disc(e * 18, 0.2, 4.4), mix(shell, ink, 0.6) if light else "#15121C", 0.6)
            for i in range(6):
                t = t0 + TAU * i / 6
                k.put(G([(e * 18 + p, 0.2 + r) for p, r in _rot([(2.5, -0.75), (4.7, -0.75), (4.7, 0.75), (2.5, 0.75)], t)]), white)
        k.put(_clip(G([(-9, -9), (-5, -9), (-12, 10), (-16, 10)]), Wn, AND), "#6A5A54")
        k.put(_clip(G([(-3, -9), (-1.6, -9), (-8.6, 10), (-10, 10)]), Wn, AND), "#6A5A54")
        return G

    def ribbon(P, w=0.011):
        """Tape that has come out."""
        Q = smooth(P, False, 16)
        k.put([[(int(p + 0.006 * k.U * SC), int(q + 0.009 * k.U * SC)) for p, q in r] for r in pen(k, Q, w)], mix(wall, ink, 0.4))
        k.put(pen(k, Q, w + 2 * lw), ink)
        k.put(pen(k, Q, w), "#6A4632")
        k.put(pen(k, [(p - 0.0012, q - 0.0018) for p, q in Q], w * 0.22), "#A07A5E")
    if how == "tiles":
        cw = X / nx
        chh = cw * 0.72
        ny = max(1, round(Y / chh))
        chh = Y / ny
        ts = [mix(c, wall, 0.12) for c in br] + [wall]
        for j in range(ny):
            for i in range(nx):
                k.put(k.poly([(i * cw - 0.001, j * chh - 0.001), (i * cw + cw + 0.001, j * chh - 0.001), (i * cw + cw + 0.001, j * chh + chh + 0.001), (i * cw - 0.001, j * chh + chh + 0.001)]), ts[(i * 3 + j * 5 + i * j) % len(ts)])
        for j in range(ny):
            for i in range(nx):
                tape((i + 0.5) * cw, (j + 0.5) * chh, min(cw * 0.84, chh * 1.24), v(-0.06, 0.06) if (i + j) % 3 else v(-0.16, 0.16))
    else:
        for i in range(int(X / 0.09) + 2):                                    # a quiet pattern on the wall
            for j in range(int(Y / 0.09) + 2):
                k.put(k.ell(i * 0.09 + 0.045 * (j % 2), j * 0.09, 0.006), mix(wall, white, 0.3))
        t = ch([-0.3, -0.22, 0.22, 0.3])
        w = w0
        sx, sy = w * 1.08, w * 0.72
        c, s_ = math.cos(t), math.sin(t)
        R = math.hypot(X, Y) / 2 + w
        n_ = int(R / min(sx, sy)) + 2
        cells = []
        for j in range(-n_, n_ + 1):
            for i in range(-n_, n_ + 1):
                u, q = (i + 0.5 * (j % 2)) * sx, j * sy
                x, y = X / 2 + u * c - q * s_, Y / 2 + u * s_ + q * c
                if -0.6 * w < x < X + 0.6 * w and -0.5 * w < y < Y + 0.5 * w:
                    cells.append((x, y))
        rng.shuffle(cells)
        gone = set(range(max(1, len(cells) // 7))) if how == "spill" else set()
        for i, (x, y) in enumerate(cells):
            if i not in gone:
                tape(x, y, w, t + (v(-0.05, 0.05)))
        for i in gone:                                                        # where one is missing, tape curls into a heart or a knot
            x, y = cells[i]
            g = w * 0.27
            if rng.random() < 0.5:
                P = [(x + p * g, y + q * g - 0.02) for p, q in HEART[31:] + HEART[1:29]]
                P = [(P[0][0] - g * 0.75, P[0][1] + g * 0.55), (P[0][0] - g * 0.25, P[0][1] + g * 0.2)] + P[::4] + [(P[-1][0] + g * 0.3, P[-1][1] + g * 0.25), (P[-1][0] + g * 0.8, P[-1][1] + g * 0.5)]
            else:
                P = [(x + g * (1.25 * math.sin(2 * q + 0.4)) * (1 - 0.02 * i_), y + g * 0.85 * math.sin(3 * q)) for i_, q in ((i_, TAU * i_ / 26) for i_ in range(25))]
            ribbon(P)
    seal(doc, W, H)
    title = "Wall Of Retro Cassette Tapes With Colorful Labels, Eighties Mixtape Collection, Nostalgic Music Illustration"
    return doc, _out("mixtapes", "Mixtape Collection", title, ["Retro Cassette Tapes", "Eighties Mixtapes", "Nostalgic Music Pattern"], "Cassettes side by side, every label with its own design and a handwritten title.",
                     ["cassette", "mixtape", "retro", "80s", "90s", "music", "tape", "audio", "nostalgia", "vintage", "analog", "pattern", "colorful"], br[:4], wall)


# ---------------------------------------------------------------- paws
#        ground, ink, pad pink, fur sets (base, mark), little things (4)
PAWS = [("#FFD7C2", "#2E1F2A", "#F28A9A", ["#7FC8C0", "#F2705A", "#FFC24A", "#7A6FC0"]), ("#BFE3E0", "#22303A", "#F490A0", ["#F2705A", "#FFC24A", "#5F7FD0", "#F29AC0"]), ("#F7C948", "#2A1E18", "#F07F92", ["#3FA39A", "#E8504A", "#FFFFFF", "#5A5FB0"]), ("#C9B8F0", "#2A2040", "#F58AA6", ["#FFD15C", "#4FB8A8", "#FF7A6A", "#FFFFFF"]), ("#2F3A5C", "#141828", "#F59AAE", ["#FFC94A", "#6FD0C0", "#F2705A", "#A99AF0"])]
FUR = [("#F2A04A", "#C8702A", "tabby"), ("#8F95A6", "#5C6274", "tabby"), ("#FFF7EC", "#F2A04A", "calico"), ("#FFF7EC", "#3A3440", "cow"), ("#3A3440", "#FFF7EC", "socks"), ("#F0DEC4", "#7A5648", "siam"), ("#C89A6A", "#8A5F3A", "tabby"), ("#FFFFFF", "#E4DCE4", "plain"), ("#6F7488", "#FFFFFF", "socks"), ("#F2A04A", "#FFF7EC", "socks"), ("#3F3A48", "#5A5466", "plain"), ("#E8B878", "#5A3A26", "leo"), ("#F4C8D0", "#E8A0B0", "bald")]


def cat_paws(rng, W, H, pal=None):
    bg, ink, pink, toys = _colors(rng, PAWS)
    doc, k, X, Y, m = _start(W, H, bg)
    v, ch = rng.uniform, rng.choice
    fix = _tools(k)
    lw = 0.0034
    for i in range(int(X / 0.12) + 2):                                        # fish bones and dots far behind
        for j in range(int(Y / 0.12) + 2):
            k.put(k.ell(i * 0.12 + 0.06 * (j % 2), j * 0.12, 0.008), mix(bg, WHITE, 0.35) if luminance(bg) > 0.2 else mix(bg, WHITE, 0.1))
    size = ch([0.15, 0.17, 0.2])
    rowh = size * 1.12
    ny = math.ceil(Y / rowh) + 1
    last = []

    def paw(x, y, s, a, deep):
        """A raised arm; (x, y) is the middle of the paw, s its width, deep how far the arm goes down."""
        f = ch([q for q in FUR if q not in last[-4:]])
        last.append(f)
        base, mark, how = f
        G = lambda pts: k.poly([(x + p * s, y + q * s) for p, q in _rot(pts, a)])
        M = lambda pts, n=8: G(smooth(pts, True, n))
        disc = lambda cx, cy, r, r2=None, t=0.0: G([(cx + p, cy + q) for p, q in _rot([(r * math.cos(TAU * i / 40), (r2 or r) * math.sin(TAU * i / 40)) for i in range(40)], t)])
        front = rng.random() < 0.72                                           # we see the beans
        D = deep / s
        arm = G(smooth([(-0.36, D), (-0.35, D * 0.6), (-0.33, 0.62), (-0.37, 0.4)], False, 8) + smooth([(0.37, 0.4), (0.33, 0.62), (0.35, D * 0.6), (0.36, D)], False, 8))
        if front:
            toes = [(-0.36, -0.2, 0.17, 0.2, -0.35), (-0.13, -0.38, 0.17, 0.21, -0.1), (0.13, -0.38, 0.17, 0.21, 0.1), (0.36, -0.2, 0.17, 0.2, 0.35)]
        else:
            toes = [(-0.31, -0.24, 0.16, 0.19, -0.2), (-0.1, -0.33, 0.16, 0.2, -0.05), (0.11, -0.33, 0.16, 0.2, 0.05), (0.32, -0.24, 0.16, 0.19, 0.2)]
        palm = M([(-0.47, 0.05), (-0.4, -0.24), (0, -0.36), (0.4, -0.24), (0.47, 0.05), (0.36, 0.42), (0, 0.5), (-0.36, 0.42)])
        body = fix(arm + palm + [r for c in toes for r in disc(*c)])
        if rng.random() < 0.3:                                                # claws, only a little
            for cx, cy, _r, r2, t in toes:
                C = G([(cx + p, cy + q) for p, q in _rot([(-0.04, -r2 * 0.8), (0.0, -r2 - 0.1), (0.045, -r2 * 0.8)], t)])
                k.put(_off(C, lw * k.U, pc.JT_ROUND), ink)
                k.put(C, WHITE)
        k.put(_off(body, lw * 1.25 * k.U, pc.JT_ROUND), ink)
        k.put(body, base)
        I = lambda A: _clip(fix(A), body, AND)

        def lay(A, c):
            A = I(A)
            if A:
                k.put(A, c)
        if how == "tabby":
            n = int(D / 0.26) + 1
            for i in range(n):
                q = 0.52 + 0.26 * i
                for e in (-1, 1):
                    lay(M([(e * 0.5, q - 0.03), (e * 0.24, q + 0.02), (e * 0.07, q + 0.06), (e * 0.24, q + 0.09), (e * 0.5, q + 0.1)], 5), mark)
            if not front:
                for e in (-0.16, 0.0, 0.16):
                    lay(M([(e - 0.03, -0.02), (e, -0.16), (e + 0.03, -0.02), (e, 0.12)], 5), mark)
        elif how in ("calico", "cow"):
            for i in range(int(D * 1.6) + 1):
                cx, cy = v(-0.36, 0.36), 0.35 + 0.62 * i + v(-0.12, 0.12)
                c = mark if how == "cow" or i % 2 else "#3A3440"
                lay(M([(cx + v(0.17, 0.3) * math.cos(t), cy + v(0.16, 0.28) * math.sin(t)) for t in (TAU * j / 8 for j in range(8))], 6), c)
        elif how == "leo":
            for i in range(int(D * 7)):
                cx, cy = v(-0.34, 0.34), 0.5 + 0.145 * i
                R = _clip(M([(cx + v(0.06, 0.085) * math.cos(t), cy + v(0.055, 0.08) * math.sin(t)) for t in (TAU * j / 6 for j in range(6))], 5), disc(cx + 0.012, cy + 0.01, 0.034), SUB)
                if R:
                    lay(R, mark)
        elif how in ("socks", "siam"):
            q = 0.72 if how == "socks" else 0.62
            P = [(-0.6 + 1.2 * i / 12, q + (0.07 if i % 2 else -0.02)) for i in range(13)]
            lay(G(smooth(P, False, 4) + [(0.7, -0.9), (-0.7, -0.9)]), mark)
        elif how == "bald":
            for i in range(3):
                q = 0.55 + 0.13 * i
                k.put(I(pen(k, [(x + p * s, y + w * s) for p, w in _rot(smooth([(-0.24, q), (0, q + 0.04), (0.24, q)], False, 6), a)], 0.0026)), mark)
        sideshade = _clip(body, [[(int(p - 0.075 * s * k.U * SC), q) for p, q in r] for r in body], SUB)
        if sideshade:
            k.put(sideshade, mix(base if how not in ("socks", "siam") else mix(base, mark, 0.5), ink, 0.16) if how in ("plain", "bald") else mix(base, ink, 0.18))
        top = mark if how in ("socks", "siam") else base
        if front:
            pk = pink if how != "siam" else mix(pink, "#5A3A3A", 0.55)
            pk = mix(pk, ink, 0.35) if top == "#3A3440" or top == "#3F3A48" else pk
            for cx, cy, _r, _r2, t in toes:
                B = disc(cx * 0.97, cy + 0.0, 0.088, 0.115, t)
                k.put(B, pk)
                k.put(disc(cx * 0.97 - 0.03, cy - 0.045, 0.02, 0.03, t), mix(pk, WHITE, 0.55))
            k.put(M([(0, -0.1), (-0.17, -0.02), (-0.27, 0.16), (-0.2, 0.29), (-0.07, 0.24), (0, 0.27), (0.07, 0.24), (0.2, 0.29), (0.27, 0.16), (0.17, -0.02)]), pk)
            k.put(disc(-0.1, 0.03, 0.055, 0.03, -0.5), mix(pk, WHITE, 0.55))
            k.put(disc(0, 0.62, 0.06, 0.05), pk)
        else:
            c = mix(top, ink, 0.6) if luminance(top) > 0.08 else mix(top, WHITE, 0.3)
            for e in (-0.205, 0.0, 0.215):
                k.put(fix(pen(k, [(x + p * s, y + q * s) for p, q in _rot(smooth([(e, -0.44), (e * 0.95, -0.3), (e * 0.8, -0.17)], False, 6), a)], 0.0036)), c)
        return G, M, disc

    def thing(x, y, s, a):
        """Something held up above the paw."""
        G = lambda pts: k.poly([(x + p * s, y + q * s) for p, q in _rot(pts, a)])
        M = lambda pts, n=8: G(smooth(pts, True, n))
        disc = lambda cx, cy, r, r2=None: G([(cx + r * math.cos(TAU * i / 44), cy + (r2 or r) * math.sin(TAU * i / 44)) for i in range(44)])

        def put(P, c):
            k.put(_off(P, lw * k.U, pc.JT_ROUND), ink)
            k.put(P, c)
        L = lambda pts, w, c: k.put(fix(pen(k, [(x + p * s, y + q * s) for p, q in _rot(smooth(pts, False, 8), a)], w * s)), c)
        t = ch(["fish", "yarn", "heart", "cup", "flower", "mouse", "star", "milk"])
        c = ch([q for q in toys if q != bg])
        if t == "fish":
            put(M([(-0.62, -0.62), (-0.98, -0.88), (-0.92, -0.58), (-0.98, -0.3), (-0.6, -0.54), (-0.2, -0.36), (0.3, -0.42), (0.6, -0.6), (0.3, -0.8), (-0.2, -0.84)]), c)
            k.put(disc(0.32, -0.64, 0.05), ink)
            L([(0.1, -0.76), (0.04, -0.6), (0.1, -0.44)], 0.035, ink)
            for e in (-0.3, -0.12):
                L([(e, -0.7), (e - 0.05, -0.6), (e, -0.5)], 0.03, mix(c, ink, 0.5))
        elif t == "yarn":
            L([(0.3, -0.5), (0.6, -0.3), (0.55, 0.1), (0.75, 0.3)], 0.05, ink)
            put(disc(0, -0.72, 0.38), c)
            for q in range(4):
                L([(-0.33 + 0.1 * q, -0.55 - 0.13 * q), (-0.05 + 0.06 * q, -0.55 - 0.09 * q), (0.12 + 0.07 * q, -0.4 - 0.07 * q)], 0.026, mix(c, ink, 0.45))
                L([(-0.18 + 0.14 * q, -1.05 + 0.05 * q), (0.0 + 0.09 * q, -0.85 + 0.04 * q), (0.3, -0.78 + 0.06 * q)], 0.026, mix(c, ink, 0.45))
        elif t == "heart":
            put(G([(p * 0.42, -0.72 + q * 0.42) for p, q in HEART]), "#F0485A")
            k.put(disc(-0.18, -0.86, 0.08, 0.055), "#FFB8C0")
        elif t == "cup":
            put(_clip(disc(0.32, -0.72, 0.2), disc(0.32, -0.72, 0.11), SUB), WHITE)
            put(G([(-0.32, -1.0), (0.32, -1.0), (0.26, -0.46), (-0.26, -0.46)]), WHITE)
            k.put(G([(-0.305, -0.86), (0.305, -0.86), (0.28, -0.64), (-0.28, -0.64)]), c)
            for e in (-0.12, 0.1):
                L([(e, -1.08), (e + 0.07, -1.18), (e - 0.03, -1.28), (e + 0.05, -1.4)], 0.045, ink if luminance(bg) > 0.2 else WHITE)
        elif t == "flower":
            L([(0.0, -0.36), (0.03, -0.6), (0, -0.85)], 0.06, "#3F9A5A")
            put(M([(0.02, -0.55), (0.2, -0.72), (0.34, -0.66), (0.2, -0.54)], 6), "#5FBF6A")
            for i in range(7):
                b = TAU * i / 7
                put(disc(0.23 * math.cos(b), -1.02 + 0.23 * math.sin(b), 0.14), c if c != "#FFFFFF" else "#FFF4F4")
            put(disc(0, -1.02, 0.13), "#FFC93C" if c != "#FFC94A" else "#F2705A")
        elif t == "mouse":
            L([(-0.42, -0.5), (-0.7, -0.42), (-0.76, -0.66), (-0.96, -0.62)], 0.05, ink)
            put(M([(-0.46, -0.46), (-0.4, -0.76), (0.0, -0.9), (0.38, -0.72), (0.62, -0.5), (0.3, -0.4), (-0.2, -0.38)]), "#C4C4D0")
            put(disc(0.12, -0.86, 0.13), "#F4B0BC")
            k.put(disc(0.36, -0.62, 0.035), ink)
            k.put(disc(0.6, -0.5, 0.045), "#F07F92")
        elif t == "star":
            put(G([(p, -0.76 + q) for p, q in _star(0, 0, 0.46, 5, 0.5)]), "#FFC93C")
            for e in (-0.1, 0.1):
                k.put(disc(e, -0.78, 0.032, 0.05), ink)
            L([(-0.07, -0.66), (0, -0.62), (0.07, -0.66)], 0.03, ink)
        else:
            put(G([(-0.26, -0.36), (0.26, -0.36), (0.26, -0.92), (0.0, -1.16), (-0.26, -0.92)]), WHITE)
            put(G([(-0.12, -1.06), (0.12, -1.06), (0.12, -1.26), (-0.12, -1.26)]), c)
            k.put(G([(-0.255, -0.8), (0.255, -0.8), (0.255, -0.5), (-0.255, -0.5)]), c)
            k.put(disc(0, -0.65, 0.09), WHITE)

    def peek(x, y, s):
        """Between the paws one of them looks at you."""
        base, mark, how = ch([q for q in FUR if q[2] in ("tabby", "plain", "calico", "siam") and q not in last[-4:]])
        last.append((base, mark, how))
        G = lambda pts: k.poly([(x + p * s, y + q * s) for p, q in pts])
        M = lambda pts, n=8: G(smooth(pts, True, n))
        disc = lambda cx, cy, r, r2=None: G([(cx + r * math.cos(TAU * i / 48), cy + (r2 or r) * math.sin(TAU * i / 48)) for i in range(48)])
        A = fix(M([(-0.75, 0.1), (-0.66, -0.38), (-0.3, -0.58), (0.3, -0.58), (0.66, -0.38), (0.75, 0.1), (0.5, 0.6), (-0.5, 0.6)]) + G([(-0.7, -0.2), (-0.62, -0.95), (-0.18, -0.52)]) + G([(0.7, -0.2), (0.62, -0.95), (0.18, -0.52)]))
        A = _off(_off(A, -0.03 * s * k.U, pc.JT_ROUND), 0.03 * s * k.U, pc.JT_ROUND)
        k.put(_off(A, lw * 1.25 * k.U, pc.JT_ROUND), ink)
        k.put(A, base)
        for e in (-1, 1):
            k.put(G([(e * 0.6, -0.36), (e * 0.565, -0.76), (e * 0.32, -0.52)]), pink)
            if how == "tabby":
                for q in (-0.02, 0.14):
                    Z = _clip(M([(e * 0.85, q), (e * 0.52, q + 0.03), (e * 0.85, q + 0.09)], 5), A, AND)
                    if Z:
                        k.put(Z, mark)
        if how == "tabby":
            for e in (-0.13, 0, 0.13):
                k.put(_clip(M([(e - 0.035, -0.62), (e + 0.035, -0.62), (e * 0.8, -0.34)], 5), A, AND), mark)
        elif how == "calico":
            k.put(_clip(M([(0.05, -0.7), (0.9, -0.9), (0.9, 0.1), (0.4, 0.05), (0.15, -0.2)]), A, AND), mark)
        elif how == "siam":
            k.put(_clip(disc(0, 0.12, 0.42, 0.44), A, AND), mark)
        eyec = ch(["#8FD05A", "#FFC93C", "#5FC0E8"])
        for e in (-0.3, 0.3):
            k.put(disc(e, 0.0, 0.185), ink)
            k.put(disc(e, 0.0, 0.16), eyec)
            k.put(disc(e, 0.01, 0.1, 0.13), "#15101A")
            k.put(disc(e - 0.045, -0.055, 0.04), WHITE)
        k.put(M([(-0.07, 0.17), (0.07, 0.17), (0, 0.25)], 5), pink if how != "siam" else mix(pink, WHITE, 0.2))
    faces = []
    for j in range(ny):
        n = max(2, round(X / (size * 0.98)))
        for i in range(-1, n + 1):
            x = (i + 0.5 + 0.5 * (j % 2)) * X / n + v(-0.012, 0.012)
            y = (j + 0.38) * rowh + v(-0.1, 0.06) * size
            if x < -size or x > X + size:
                continue
            a = v(-0.13, 0.13)
            if j and rng.random() < 0.07 and all(math.hypot(x - p, y - q) > 2.2 * size for p, q in faces):
                peek(x, y + 0.02, size * 0.78)
                faces.append((x, y))
                continue
            if rng.random() < 0.2 and all(math.hypot(x - p, y - 0.8 * size - q) > 1.15 * size for p, q in faces):
                thing(x, y, size * 0.98, a)
            paw(x, y, size * 0.98, a, rowh * 1.75)
    seal(doc, W, H)
    title = "Crowd Of Raised Cat Paws With Pink Toe Beans, Tabby, Calico And Black Cats Holding Little Things, Cute Pattern Illustration"
    return doc, _out("cat_paws", "Raised Cat Paws", title, ["Cute Cat Paws", "Toe Beans Pattern", "Funny Cats"], "Rows of cat paws reach up, some with a fish, a heart or a ball of yarn.",
                     ["cat", "paws", "toe beans", "cute", "pattern", "kitten", "pet", "funny", "tabby", "calico", "animal", "wallpaper", "hands up"], ["#F2A04A", "#8F95A6", pink, toys[0]], bg)


# ---------------------------------------------------------------- lettering from drops
INKED = [("#26296F", ["#E8323C", "#2FA8E8", "#F7C0D8", "#1FA05A", "#F2E24A"]), ("#F7EFE0", ["#D8342E", "#1F4F8A", "#E89A1E", "#1F7A5A", "#2A1E2E"]), ("#17302E", ["#F2C24A", "#F27A5A", "#8FD8C0", "#F7EFE0", "#E8A0B8"]), ("#F5B8C4", ["#A8203E", "#2A3A7A", "#F25A3C", "#1F6F5F", "#FFF4E8"]), ("#111018", ["#FF5A4A", "#FFC93C", "#4FC8E8", "#FF8FC0", "#7AE09A"]), ("#F2C23C", ["#C82A3A", "#23306A", "#FFF8E8", "#1F7A66", "#7A2A6A"])]
#  each letter on a field one high: heavy stems of stacked drops (x, top, bottom, side, how many), hairlines, drops at line ends
GLYPH = {
    "A": (0.62, [(0.6, 0.12, 1.0, -1, 3)], [[(0.04, 0.93), (0.1, 0.55), (0.32, 0.06), (0.6, 0.12)], [(0.14, 0.62), (0.6, 0.62)]], [(0.07, 0.92, 0.075)]),
    "B": (0.56, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.02), (0.42, 0.04), (0.44, 0.4), (0.12, 0.46)], [(0.12, 0.46), (0.52, 0.5), (0.54, 0.96), (0.12, 0.99)]], [(0.3, 0.25, 0.09), (0.34, 0.73, 0.11)]),
    "C": (0.56, [(0.12, 0.14, 0.86, -1, 3)], [[(0.12, 0.16), (0.2, 0.0), (0.44, 0.0), (0.5, 0.16)], [(0.12, 0.84), (0.2, 1.0), (0.44, 1.0), (0.5, 0.84)]], [(0.46, 0.19, 0.08), (0.46, 0.81, 0.08)]),
    "D": (0.58, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.01), (0.42, 0.04), (0.56, 0.3), (0.56, 0.7), (0.42, 0.96), (0.12, 0.99)]], [(0.36, 0.5, 0.12)]),
    "E": (0.5, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.01), (0.3, 0.0), (0.44, 0.04)], [(0.12, 0.5), (0.38, 0.5)], [(0.12, 0.99), (0.32, 1.0), (0.46, 0.94)]], [(0.42, 0.1, 0.065), (0.38, 0.5, 0.07), (0.44, 0.9, 0.065)]),
    "F": (0.5, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.01), (0.32, 0.0), (0.46, 0.05)], [(0.12, 0.48), (0.38, 0.48)]], [(0.44, 0.12, 0.075), (0.38, 0.48, 0.07)]),
    "G": (0.6, [(0.12, 0.14, 0.86, -1, 3), (0.54, 0.56, 1.0, 1, 2)], [[(0.12, 0.16), (0.2, 0.0), (0.44, 0.0), (0.5, 0.14)], [(0.12, 0.84), (0.2, 1.0), (0.42, 1.0), (0.54, 0.86)], [(0.3, 0.56), (0.54, 0.56)]], [(0.46, 0.18, 0.08)]),
    "H": (0.6, [(0.12, 0.0, 1.0, -1, 4), (0.5, 0.0, 1.0, 1, 4)], [[(0.12, 0.5), (0.31, 0.42), (0.5, 0.5)]], []),
    "I": (0.24, [(0.12, 0.24, 1.0, -1, 3)], [[(0.04, 0.99), (0.24, 0.99)]], [(0.1, 0.09, 0.09)]),
    "J": (0.44, [(0.34, 0.0, 0.8, 1, 3)], [[(0.34, 0.78), (0.32, 0.98), (0.14, 1.0), (0.06, 0.88)], [(0.18, 0.01), (0.34, 0.01)]], [(0.09, 0.84, 0.075)]),
    "K": (0.58, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.56), (0.3, 0.42), (0.46, 0.08)], [(0.22, 0.48), (0.38, 0.62), (0.44, 0.92), (0.56, 0.98)]], [(0.48, 0.08, 0.085), (0.36, 0.72, 0.09)]),
    "L": (0.48, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.99), (0.34, 1.0), (0.44, 0.88)]], [(0.43, 0.82, 0.08)]),
    "M": (0.8, [(0.12, 0.0, 1.0, -1, 4), (0.7, 0.0, 1.0, 1, 4)], [[(0.12, 0.02), (0.26, 0.2), (0.41, 0.66)], [(0.7, 0.02), (0.56, 0.2), (0.41, 0.66)]], [(0.41, 0.72, 0.085)]),
    "N": (0.62, [(0.12, 0.0, 1.0, -1, 4), (0.52, 0.0, 1.0, 1, 4)], [[(0.12, 0.03), (0.24, 0.2), (0.4, 0.8), (0.52, 0.97)]], []),
    "O": (0.62, [(0.12, 0.16, 0.84, -1, 3), (0.5, 0.16, 0.84, 1, 3)], [[(0.12, 0.17), (0.18, 0.0), (0.44, 0.0), (0.5, 0.17)], [(0.12, 0.83), (0.18, 1.0), (0.44, 1.0), (0.5, 0.83)]], []),
    "P": (0.54, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.01), (0.44, 0.02), (0.52, 0.26), (0.42, 0.52), (0.12, 0.54)]], [(0.32, 0.27, 0.11)]),
    "Q": (0.64, [(0.12, 0.16, 0.84, -1, 3), (0.5, 0.16, 0.84, 1, 3)], [[(0.12, 0.17), (0.18, 0.0), (0.44, 0.0), (0.5, 0.17)], [(0.12, 0.83), (0.18, 1.0), (0.44, 1.0), (0.5, 0.83)], [(0.3, 0.74), (0.44, 0.9), (0.6, 1.06)]], [(0.3, 0.72, 0.07)]),
    "R": (0.58, [(0.12, 0.0, 1.0, -1, 4)], [[(0.12, 0.01), (0.42, 0.02), (0.5, 0.25), (0.4, 0.48), (0.12, 0.5)], [(0.28, 0.5), (0.42, 0.66), (0.44, 0.94), (0.58, 0.97)]], [(0.3, 0.25, 0.1), (0.37, 0.78, 0.07)]),
    "S": (0.56, [(0.12, 0.08, 0.48, -1, 2), (0.46, 0.52, 0.92, 1, 2)], [[(0.12, 0.1), (0.2, 0.0), (0.4, 0.0), (0.47, 0.14)], [(0.12, 0.47), (0.24, 0.5), (0.34, 0.5), (0.46, 0.53)], [(0.46, 0.9), (0.38, 1.0), (0.18, 1.0), (0.11, 0.86)]], [(0.44, 0.19, 0.08), (0.14, 0.81, 0.08)]),
    "T": (0.56, [(0.3, 0.0, 1.0, -1, 4)], [[(0.06, 0.12), (0.1, 0.0), (0.3, 0.0), (0.5, 0.0), (0.54, 0.12)]], [(0.07, 0.17, 0.075), (0.53, 0.17, 0.075)]),
    "U": (0.6, [(0.12, 0.0, 0.84, -1, 3), (0.5, 0.0, 1.0, 1, 4)], [[(0.12, 0.83), (0.18, 1.0), (0.42, 1.0), (0.5, 0.84)]], []),
    "V": (0.6, [(0.12, 0.0, 0.62, -1, 3)], [[(0.12, 0.6), (0.18, 0.84), (0.3, 1.0), (0.44, 0.7), (0.54, 0.12)]], [(0.54, 0.08, 0.085)]),
    "W": (0.84, [(0.12, 0.0, 0.76, -1, 3), (0.44, 0.0, 0.76, -1, 3)], [[(0.12, 0.75), (0.18, 1.0), (0.38, 0.98), (0.44, 0.76)], [(0.44, 0.75), (0.5, 1.0), (0.7, 0.94), (0.78, 0.12)]], [(0.78, 0.08, 0.085)]),
    "X": (0.58, [], [[(0.08, 0.08), (0.2, 0.3), (0.38, 0.7), (0.5, 0.92)], [(0.5, 0.08), (0.38, 0.3), (0.2, 0.7), (0.08, 0.92)]], [(0.09, 0.09, 0.12), (0.49, 0.09, 0.12), (0.09, 0.91, 0.12), (0.49, 0.91, 0.12)]),
    "Y": (0.58, [(0.3, 0.5, 1.0, -1, 2)], [[(0.08, 0.08), (0.1, 0.36), (0.3, 0.52)], [(0.52, 0.08), (0.5, 0.36), (0.3, 0.52)]], [(0.08, 0.1, 0.1), (0.52, 0.1, 0.1)]),
    "Z": (0.56, [], [[(0.08, 0.14), (0.12, 0.0), (0.32, 0.03), (0.5, 0.0), (0.3, 0.5), (0.06, 1.0), (0.28, 0.97), (0.46, 1.0), (0.52, 0.86)]], [(0.1, 0.17, 0.085), (0.5, 0.82, 0.085), (0.28, 0.5, 0.12)]),
}
SAY = [["LOVE", "LOUD"], ["STAY", "CURIOUS"], ["DANCE", "TILL", "DAWN"], ["HELLO", "SUNSHINE"], ["GOOD", "THINGS", "GROW"], ["SLOW", "SUNDAY"], ["MAKE", "SOME", "NOISE"], ["DREAM", "BIG"], ["PEACE", "AND", "QUIET"], ["OPEN", "YOUR", "EYES"], ["WILD", "HEART"], ["MIDNIGHT", "MUSIC"], ["SUMMER", "FEVER"], ["KEEP", "GOING"], ["PLAY", "MORE"], ["WONDER"], ["HONEY", "MOON"], ["VELVET", "SKY"]]
SAY = _wb.later(SAY + _wb.STACKS, _wb.NEW_STACKS)


def drop_words(rng, W, H, pal=None):
    bg, inks = _colors(rng, INKED)
    doc, k, X, Y, m = _start(W, H, bg)
    v, ch = rng.uniform, rng.choice
    fix = _tools(k)
    lines = ch(SAY)
    hair = 0.02
    wide = lambda w: sum(GLYPH[c][0] + 0.13 for c in w) - 0.13
    avail = X * 0.84
    hs = [avail / wide(w) for w in lines]
    gap = 0.26
    cap = Y * 0.8 / (len(lines) + gap * (len(lines) - 1))
    if ch([0, 1]) and len(lines) < 4:                                         # every line as wide as the page
        hs = [min(h, cap * 1.5) for h in hs]
        tot = sum(hs) + gap * sum(hs) / len(hs) * (len(hs) - 1)
        if tot > Y * 0.8:
            hs = [h * Y * 0.8 / tot for h in hs]
    else:
        hs = [min(min(hs), cap)] * len(lines)
    g = gap * sum(hs) / len(hs)
    y = (Y - sum(hs) - g * (len(hs) - 1)) / 2
    fill = ch(["halves", "leaves", "halves"])

    def letter(c, x, y, h, col, col2):
        w, stems, hairs, balls = GLYPH[c]
        A, B, D = [], [], []
        P = lambda pts: [(x + p * h, y + q * h) for p, q in pts]
        for sx, t, b, side, n in stems:
            d = (b - t) / n
            for i in range(n):
                y0 = t + d * i
                if fill == "halves":                                          # half discs that bulge to one side
                    r = min(d / 2, 0.19)
                    E = [(sx + side * 0.3 * d * 1.55 * math.sin(math.pi * j / 24) ** 0.9 * 1.0, y0 + d / 2 - d / 2 * math.cos(math.pi * j / 24)) for j in range(25)]
                    del r
                else:                                                         # leaves: pointed at both ends, both sides
                    E = [(sx + side * 0.36 * d * math.sin(math.pi * j / 24) ** 1.25, y0 + d * j / 24) for j in range(25)] + [(sx - side * 0.13 * d * math.sin(math.pi * j / 24) ** 1.25, y0 + d * j / 24) for j in range(23, 0, -1)]
                A += k.poly(P(E))
                c0 = (sx + side * (0.17 if fill == 'halves' else 0.12) * d, y0 + d / 2)
                B += k.poly(P([(c0[0] + (p - c0[0]) * 0.52, c0[1] + (q - c0[1]) * 0.52) for p, q in E]))
            A += pen(k, P([(sx, t), (sx, b)]), hair * 1.25 * h)
        for q in hairs:
            A += pen(k, P(smooth(q, False, 14) if len(q) > 2 else q), hair * h)
        for bx, by, r in balls:
            A += k.ell(x + bx * h, y + by * h, r * h)
            B += k.ell(x + bx * h, y + by * h, r * h * 0.55)
            D.append((x + bx * h, y + by * h, r * h * 0.24))
        k.put(fix(A), col)
        k.put(fix(B), col2)
        for d in D:
            k.put(k.ell(*d), col)
    marks = []
    i = ch(range(len(inks)))
    for w, h in zip(lines, hs):
        x = (X - wide(w) * h) / 2
        c0 = i
        for n, c in enumerate(w):
            q = (c0 + (n if len(lines) < 2 else (1 if n % 4 == 2 else 0))) % len(inks)
            letter(c, x, y, h, inks[q], inks[(q + 2) % len(inks)])
            marks.append((x, y, x + GLYPH[c][0] * h, y + h))
            x += (GLYPH[c][0] + 0.13) * h
        y += h + g
        i += 2
    # flowers from the same drops, each a little different, where nothing else stands
    def bloom(x, y, r, c1, c2, c3):
        n, how, t0 = ch([6, 8, 10, 12]), ch(["round", "leaf", "stalk"]), v(0, TAU)
        for i in range(n):
            t = t0 + TAU * i / n
            Q = lambda pts: k.poly([(x + p * r, y + q * r) for p, q in _rot(pts, t)])
            if how == "stalk":
                k.put(fix(pen(k, [(x, y), (x + 0.78 * r * math.cos(t), y + 0.78 * r * math.sin(t))], 0.045 * r)), c1)
                g = min(0.2, 0.8 * math.sin(math.pi / n))
                k.put(k.ell(x + (1 - g) * r * math.cos(t), y + (1 - g) * r * math.sin(t), g * r), c1)
                k.put(k.ell(x + (1 - g) * r * math.cos(t), y + (1 - g) * r * math.sin(t), 0.5 * g * r), c2)
                continue
            w = 0.62 * math.sin(math.pi / n) * (1.0 if how == "leaf" else 1.15)
            e = 1.2 if how == "leaf" else 0.62
            sh = lambda a, b, w_: [(a + (b - a) * j / 24, w_ * math.sin(math.pi * j / 24) ** e) for j in range(25)] + [(a + (b - a) * j / 24, -w_ * math.sin(math.pi * j / 24) ** e) for j in range(23, 0, -1)]
            k.put(Q(sh(0.3, 1.0, w)), c1)
            k.put(Q(sh(0.46, 0.86, w * 0.48)), c2)
        k.put(k.ell(x, y, 0.27 * r), c3)
        k.put(k.ell(x, y, 0.15 * r), bg)
        k.put(k.ell(x, y, 0.07 * r), c1)
    boxes = [(a - 0.02, b - 0.02, c + 0.03, d + 0.03) for a, b, c, d in marks]
    dist = lambda x, y: min(math.hypot(max(a - x, 0, x - c), max(b - y, 0, y - d)) for a, b, c, d in boxes)
    put_ = []
    for tr in range(5000):
        x, y = v(0.0, X), v(0.0, Y)
        r = min([dist(x, y)] + [math.hypot(x - q[0], y - q[1]) - q[2] - 0.012 for q in put_])
        lo = 0.07 if tr < 1200 else 0.042 if tr < 2600 else 0.02 if tr < 3800 else 0.008
        if r < lo:
            continue
        r = min(r, 0.13)
        put_.append((x, y, r))
        q = ch(range(len(inks)))
        c1, c2, c3 = inks[q], inks[(q + 1) % len(inks)], inks[(q + 3) % len(inks)]
        if r >= 0.042:
            bloom(x, y, r, c1, c2, c3)
        elif r >= 0.02 and rng.random() < 0.6:
            t = v(0, TAU)
            k.put(k.poly([(x + p * r, y + w * r) for p, w in _rot([(-1 + j / 12, 0.42 * math.sin(math.pi * j / 24) ** 1.2) for j in range(25)] + [(-1 + j / 12, -0.42 * math.sin(math.pi * j / 24) ** 1.2) for j in range(23, 0, -1)], t)]), c1)
        else:
            k.put(k.ell(x, y, min(r, 0.02) * 0.8), c1)
            if r > 0.018:
                k.put(k.ell(x, y, 0.008), c2)
    seal(doc, W, H)
    text = " ".join(lines).title()
    title = "%s, Playful Lettering From Stacked Drops And Hairline Loops, Seventies Style Typography Poster" % text
    return doc, _out("drop_words", "%s Lettering" % text, title, ["Playful Retro Lettering", "Decorative Alphabet Poster", "Seventies Typography"], "The words %s in letters made of round drops and thin looping lines." % text,
                     ["lettering", "typography", "retro", "70s", "decorative", "poster", "alphabet", "quote", "words", "ornamental", "playful", *[w.lower() for w in lines]], inks[:4], bg)


STYLES = {"agate_slices": "Agate slices with gold rims", "mixtapes": "Wall of cassette tapes", "cat_paws": "Crowd of raised cat paws", "drop_words": "Lettering from drops and hairlines"}
GENERATORS = {"agate_slices": agate_slices, "mixtapes": mixtapes, "cat_paws": cat_paws, "drop_words": drop_words}
