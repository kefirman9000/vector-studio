"""More tricks for the eye, and old friends in new clothes (own designs):
  still_spin     - discs, rings and fields of leaves that seem to turn although not even their colours change
  trick_motion   - balls that only go straight and make a rolling wheel, blocks that seem to take steps, squares that breathe,
                   a gap that turns into a light, bars that bring a picture to life
  phantom_lava   - lumps of wax that stand still and seem to rise or swell
  phantom_cubes  - blocks that stand still and seem to climb
  sign_figures   - clowns, aliens, fruit and animals made of small signs
  hatch_city     - a town in crossed hatching, in inks that mix
  glow_word      - a word in bars of light
  linked_letters - letters as nets of points and lines"""
import math

import numpy as np

from . import wordbank as _wb
from . import anim, params
from .core import Doc, Shape, circle, luminance, mix, polygon
from .geoart import AND, SUB, _out, _put
from .geoart62 import BAYER
from .geoart67 import _turn
from .geoart68 import _page
from .geoart69 import _areas, _blur, _set_words
from .geoart70 import RIM, _grid, _shape, _wax
from .geoart73 import _raster
from .geoart74 import LIGHT
from .geoart75 import INKSETS, _signs
from .geoart76 import LOOPS, Stage, asked, _gear, _hoop, _star
from .overprint import SC, _clip, _polys, _union
from .retro3d import _blend
from .retro_os2 import blit

TAU = math.tau
#          page, black, dark colour, white, light colour: in this order the eye runs from one to the next
SPINS = [("Blue And Yellow", "#C9C4B8", ["#0A0A10", "#2A4BE0", "#FFFFFF", "#F2D83A"]), ("Purple And Lime", "#B8B4C4", ["#0C0614", "#7A2BD0", "#FFFFFF", "#B8E83C"]), ("Red And Mint", "#C8BCB4", ["#12060A", "#D0283A", "#FFFFFF", "#8AE8C0"]), ("Teal And Peach", "#C4C0B4", ["#04121A", "#0F7A8A", "#FFFFFF", "#FFC08A"]),
         ("Green And Pink", "#C0C4B8", ["#06120A", "#1F8A4A", "#FFFFFF", "#FFA8CC"]), ("Orange And Sky", "#C4BEB4", ["#140A04", "#D85A14", "#FFFFFF", "#9ADCF8"]), ("Black And White", "#B4B4B4", ["#08080A", "#5A5A60", "#FFFFFF", "#B8B8BE"])]


def still_spin(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    nm, bg, (K0, D, L1, L2) = ch(SPINS)
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.4), "dark": mix(bg, "#000000", 0.6)}.get(want, bg)
    lay = ch(["discs", "discs", "discs", "one", "nested", "leaves", "leaves"])
    doc = Doc(W, H, bg)
    doc.layer("Pattern")
    R = {c: [] for c in (K0, D, L1, L2)}
    page = _page(W, H)
    live = _turn(20) if anim.t() is not None else 0.0
    say = {"discs": "Turning Discs", "one": "Giant Turning Wheel", "nested": "Rings Within Rings", "leaves": "Waving Field Of Leaves"}[lay]
    if lay == "leaves":
        n = ch([13, 16, 19])
        u = m / n
        nx, ny = math.ceil(W / u / 0.62) + 2, math.ceil(H / u) + 2
        f1, f2, p1, p2, q0 = v(0.35, 0.7), v(0.3, 0.6), v(0, TAU), v(0, TAU), v(0, TAU)
        bg2 = mix(L2, D, 0.42)
        doc.background = bg2 if want in (None, "", "palette") else bg
        for j in range(ny):
            for i in range(nx):
                x, y = (i - 0.5) * u * 0.62, (j - 0.5 + (0.5 if i % 2 else 0)) * u
                a = q0 + 1.5 * math.sin(f1 * i * 0.62 + p1 + TAU * live) + 1.5 * math.sin(f2 * j + p2 + TAU * live)
                ca, sa = math.cos(a), math.sin(a)
                put = lambda P: [(x + p * ca - q * sa, y + p * sa + q * ca) for p, q in P]
                r = u * 0.44
                rim = [(r * math.cos(TAU * k / 28), r * 0.50 * math.sin(TAU * k / 28)) for k in range(28)]
                for c, dx in ((K0, 0.13), (L1, -0.13)):                       # dark on one side, light on the other
                    R[c].append(_ints(put([(p + 0 * dx, q + dx * r) for p, q in rim])))
                R[L2 if (i + j) % 1 == 0 else D].append(_ints(put([(p * 0.99, q * 0.94) for p, q in rim])))
        for c in (K0, L1, L2):
            _put(doc, "Pattern", _clip(_union(R[c]), page, AND), c)
    else:
        def wheel(x, y, r, way, turns, seg, inner=0.16):
            """Rings of small steps: each ring a little turned against the last, and running the other way."""
            q, k = 1 - 2.35 / seg, 0
            r1, s = r, way
            while r1 > r * inner:
                r0 = r1 * q
                a0 = turns * k * 0.5 * TAU / seg + TAU * live * s / seg
                for i in range(seg):
                    at = 0.0
                    for c, w in ((K0, 0.17), (D, 0.33), (L1, 0.17), (L2, 0.33)):
                        b0, b1 = a0 + s * (i + at) * TAU / seg, a0 + s * (i + at + w) * TAU / seg
                        at += w
                        bow = s * 0.42 * TAU / seg                            # its sides are bent: like scales
                        side = lambda b, fl: [(x + (r0 + (r1 - r0) * z) * math.cos(b + bow * math.sin(math.pi * z)), y + (r0 + (r1 - r0) * z) * math.sin(b + bow * math.sin(math.pi * z))) for z in ((0, 0.17, 0.33, 0.5, 0.67, 0.83, 1.0) if fl else (1.0, 0.83, 0.67, 0.5, 0.33, 0.17, 0))]
                        R[c].append(_ints(side(b0, True) + side(b1, False)))
                r1, k, s = r0, k + 1, s if turns else -s
            doc.add("Pattern", Shape(circle(x, y, r1), fill=K0))
        if lay == "one":
            wheel(W / 2, H / 2, math.hypot(W, H) * 0.52, ch([-1, 1]), 0 if rng.random() < 0.7 else 1, ch([32, 40, 48]), 0.05)
        elif lay == "nested":
            wheel(W / 2, H / 2, m * 0.47, 1, 0, ch([26, 30, 34]), 0.10)
            r = m * 0.16
            for sx in (-1, 1):
                for sy in (-1, 1):
                    if W > m * 1.25 or H > m * 1.25:
                        a, b = (W / 2 + sx * (m * 0.47 + r * 1.15), H / 2 + sy * m * 0.25) if W >= H else (W / 2 + sx * m * 0.25, H / 2 + sy * (m * 0.47 + r * 1.15))
                        wheel(a, b, r, sx * sy, 0, 16, 0.16)
        else:
            n = ch([2, 3, 3])
            nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
            cw, chh = W / nx, H / ny
            r = min(cw, chh) * 0.485
            seg, tw = ch([16, 18, 20, 22]), 0 if rng.random() < 0.75 else 1
            for j in range(ny):
                for i in range(nx):
                    wheel((i + 0.5) * cw, (j + 0.5) * chh, r, 1 if (i + j) % 2 else -1, tw, seg)
            if rng.random() < 0.6:
                for j in range(ny + 1):                                       # small ones in the gaps
                    for i in range(nx + 1):
                        g = math.hypot(cw, chh) / 2 - r
                        wheel(i * cw, j * chh, g * 0.90, 1 if (i + j) % 2 else -1, tw, 12, 0.24)
        for c in (D, L2, K0, L1):
            _put(doc, "Pattern", _clip(_union(R[c]), page, AND), c)
    title = f"{say} Optical Illusion, Static Pattern That Seems To Move, {nm} Colors, Hypnotic Op Art, Peripheral Drift Spinning Effect Background"
    inf = _out("still_spin", f"{say} Illusion {nm}", title, [f"{say} Illusion", "Moving Still Image", "Hypnotic Spin Pattern"], "A still pattern that seems to turn when you look around on it.",
               ["optical illusion", "motion illusion", "op art", "hypnotic", "spinning", "rotation", "static", "psychedelic", "pattern", "trippy", "circles", "visual trick", nm.lower()], [D, L2, K0], doc.background)
    inf["own_page"] = True
    return doc, inf


def _ints(P):
    Q = [(int(a * SC), int(b * SC)) for a, b in P]
    return Q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) > 0 else Q[::-1]


# ---------------------------------------------------------------- tricks that need a video
SCENES = [("Night", "#0C0C16", ["#FF4A6A", "#FFB03A", "#FFE85A", "#5AE08A", "#3CC8FF", "#7A6AFF", "#FF7AD0"]), ("Paper", "#F4EFE4", ["#E0322E", "#F28A1E", "#E8B81E", "#1F9A5A", "#1F6AE0", "#6A3AC8", "#E0408A"]), ("Deep Blue", "#101C4A", ["#FFFFFF", "#FFD84A", "#FF6A5A", "#6AE8E0", "#B89AFF"]), ("Candy", "#FFE0EC", ["#E0206A", "#7A3BE0", "#1F8AE0", "#FF7A3C", "#0F9A8A"])]


def trick_motion(rng, W, H, pal=None):
    ch = rng.choice
    m = min(W, H)
    want = params.get().background
    P = [q for q in SCENES if (luminance(q[1]) < 0.03 if want == "dark" else luminance(q[1]) > 0.6 if want in ("white", "light") else True)] or SCENES
    _nm, bg, C = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    ink = "#14120F" if luminance(bg) > 0.4 else "#F4F0E6"
    kind = ch(["wheel", "wheel", "steps", "steps", "breathe", "chaser", "slits", "slits", "slits"])
    T = anim.t()
    tt = T or 0.0
    page = _page(W, H)
    if kind == "wheel":                                                       # every ball goes to and fro on a straight line, and together they are a wheel that rolls inside another
        doc = Doc(W, H, bg)
        doc.layer("Lines")
        doc.layer("Balls")
        n0 = ch([1, 1, 2])
        nx, ny = (max(1, round(W / m * n0)), max(1, round(H / m * n0))) if n0 > 1 else (1, 1)
        cw, chh = W / nx, H / ny
        R = min(cw, chh) * 0.42
        for j in range(ny):
            for i in range(nx):
                x, y, n = (i + 0.5) * cw, (j + 0.5) * chh, ch([6, 8, 10, 12, 16]) if n0 == 1 else [4, 6, 8, 12, 10, 16, 5, 7][(i + j * nx) % 8]
                doc.add("Lines", Shape(circle(x, y, R * 1.0), fill=None, stroke=mix(bg, ink, 0.55), width=m * 0.0035))
                a = TAU * (tt * max(1, anim.per_loop(4)) if T is not None else 0.07 + 0.11 * (i + j)) * (1 if (i + j) % 2 == 0 else -1)
                for k in range(n):
                    b = math.pi * k / n
                    doc.add("Lines", Shape(polygon([(x - R * math.cos(b), y - R * math.sin(b)), (x + R * math.cos(b), y + R * math.sin(b))], closed=False), stroke=mix(bg, C[k % len(C)], 0.42), width=m * 0.0022))
                r = R * min(0.085, 0.75 / n)
                for k in range(n):
                    b = math.pi * k / n
                    d = R * math.cos(a - b)
                    bx, by = x + d * math.cos(b), y + d * math.sin(b)
                    c = C[k % len(C)]
                    doc.add("Balls", Shape(circle(bx, by, r), fill=mix(c, "#000000", 0.25)))
                    doc.add("Balls", Shape(circle(bx - r * 0.06, by - r * 0.06, r * 0.90), fill=c))
                    doc.add("Balls", Shape(circle(bx - r * 0.30, by - r * 0.34, r * 0.24), fill=mix(c, "#FFFFFF", 0.75)))
        what, tell = "Rolling Wheel", "Balls that only move in straight lines and seem to roll as a wheel."
    elif kind == "steps":                                                     # over stripes a light block and a dark one never seem to be in step, although they always are
        a, b = ch([("#F4F0E6", "#101018"), ("#FFFFFF", "#000000"), ("#FFF4D8", "#1A1240")])
        doc = Doc(W, H, a)
        for q in ("Stripes", "Blocks"):
            doc.layer(q)
        n = ch([22, 28, 34])
        p = W / (2 * n)
        _put(doc, "Stripes", _polys([[(2 * p * i, 0), (2 * p * i + p, 0), (2 * p * i + p, H), (2 * p * i, H)] for i in range(n)]), b)
        lt, dk = ch([("#FFE83A", "#14148A"), ("#8AF0FF", "#7A0A2A"), ("#FFB8D8", "#0A4A2A"), ("#C8FF5A", "#3A0A6A")])
        rows = ch([4, 6, 8])
        chh = H / rows
        L, gap = 4 * p, ch([6, 8]) * 2 * p                                    # as long as two stripes and two gaps, so both ends change at once
        cnt = max(1, round(W / gap))
        gap = W / cnt
        run = gap * max(1, round(anim.per_loop(8))) * tt
        shape = ch(["block", "fish", "car", "block"])
        for j in range(rows):
            way = 1 if (j // 2) % 2 == 0 else -1
            c = lt if j % 2 == 0 else dk
            y = (j + 0.5) * chh
            h = min(chh * 0.30, p * 1.9)
            for i in range(-1, cnt + 1):
                x = (i * gap + (j // 2) * gap * 0.35 + run * way) % (W + 0.0) - 0.0
                for z in (x, x - W):
                    if not (-L < z < W):
                        continue
                    if shape == "fish":
                        Q = [(0.0, 0.0), (0.16, 0.62), (0.42, 0.92), (0.72, 0.62), (0.82, 0.34), (1.0, 0.86), (1.0, -0.86), (0.82, -0.34), (0.72, -0.62), (0.42, -0.92), (0.16, -0.62)]
                        Q = [(1 - u if way > 0 else u, w) for u, w in Q]
                    elif shape == "car":
                        Q = [(0.0, 0.85), (0.0, 0.05), (0.20, 0.0), (0.32, -0.85), (0.72, -0.85), (0.84, 0.0), (1.0, 0.10), (1.0, 0.85)]
                        Q = [(u if way > 0 else 1 - u, w) for u, w in Q]
                    else:
                        Q = [(0, -0.8), (1, -0.8), (1, 0.8), (0, 0.8)]
                    doc.add("Blocks", Shape(polygon([(z + u * L, y + w * h) for u, w in Q]), fill=c))
                    if shape == "car":
                        for u in (0.24, 0.76):
                            doc.add("Blocks", Shape(circle(z + u * L, y + h * 0.85, h * 0.34), fill=mix(c, "#000000", 0.55) if c == lt else mix(c, "#FFFFFF", 0.30)))
                    if shape == "fish":
                        doc.add("Blocks", Shape(circle(z + (0.80 if way > 0 else 0.20) * L, y - h * 0.22, h * 0.12), fill=dk if c == lt else lt))
        C = [lt, dk, b]
        bg = a
        what, tell = "Stepping " + {"block": "Blocks", "fish": "Fish", "car": "Cars"}[shape], "They all glide evenly side by side, but over the stripes they seem to take steps."
    elif kind == "breathe":                                                   # a square that turns behind four others seems to breathe in and out
        doc = Doc(W, H, bg)
        for q in ("Turning", "Corners"):
            doc.layer(q)
        n = ch([1, 2, 3])
        nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
        cw, chh = W / nx, H / ny
        s = min(cw, chh)
        k0 = rng.randrange(len(C))
        for j in range(ny):
            for i in range(nx):
                x, y = (i + 0.5) * cw, (j + 0.5) * chh
                c, d = C[(i + j + k0) % len(C)], C[(i + j + k0 + 2) % len(C)]
                a = math.pi / 2 * (tt * anim.per_loop(3.5) if T is not None else 0.10) * (1 if (i + j) % 2 == 0 else -1) + (i * 0.35 + j * 0.2)
                r = s * 0.455
                for q in range(6):                                            # squares in squares, all turning together
                    z = r * (1 - q / 6)
                    doc.add("Turning", Shape(polygon([(x + z * math.cos(a + math.pi / 4 + math.pi / 2 * w), y + z * math.sin(a + math.pi / 4 + math.pi / 2 * w)) for w in range(4)]), fill=c if q % 2 == 0 else mix(c, bg, 0.62)))
                e, f = s * 0.215, s * 0.045
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        X, Y = x + sx * (e + f), y + sy * (e + f)
                        doc.add("Corners", Shape(polygon([(X - e, Y - e), (X + e, Y - e), (X + e, Y + e), (X - e, Y + e)]), fill=d))
                        e2 = e * 0.80
                        doc.add("Corners", Shape(polygon([(X - e2, Y - e2), (X + e2, Y - e2), (X + e2, Y + e2), (X - e2, Y + e2)]), fill=mix(d, "#000000" if luminance(bg) < 0.4 else "#FFFFFF", 0.16)))
        what, tell = "Breathing Squares", "Squares that only turn, but behind their corners they seem to breathe."
    elif kind == "chaser":                                                    # soft dots of one colour; one after another is left out, and the eye puts its opposite there
        bg = ch(["#B8B8B8", "#C4C4C4", "#B4B8BC"]) if want != "white" else "#FFFFFF"
        doc = Doc(W, H, bg)
        for q in ("Dots", "Cross"):
            doc.layer(q)
        c, other = ch([("#E070E0", "Green"), ("#E070E0", "Green"), ("#60B0F0", "Orange"), ("#F09040", "Blue")])
        n, R = ch([10, 12, 12, 14]), m * 0.36
        gone = int(tt * n * max(1, anim.per_loop(1.5))) % n if T is not None else 1
        for i in range(n):
            if i == gone:
                continue
            a = TAU * i / n - math.pi / 2
            x, y, r = W / 2 + R * math.cos(a), H / 2 + R * math.sin(a), m * 0.062 * 12 / n * 1.35
            N = 26
            for q in range(N):
                z = q / (N - 1)
                doc.add("Dots", Shape(circle(x, y, r * (1 - z)), fill=mix(bg, c, 0.92 * (z * z * (3 - 2 * z)))) if z < 0.999 else Shape(circle(x, y, r * 0.02), fill=mix(bg, c, 0.92)))
        w = m * 0.0035
        for dx, dy in ((m * 0.018, w), (w, m * 0.018)):
            doc.add("Cross", Shape(polygon([(W / 2 - dx, H / 2 - dy), (W / 2 + dx, H / 2 - dy), (W / 2 + dx, H / 2 + dy), (W / 2 - dx, H / 2 + dy)]), fill="#101010"))
        C = [c, bg, "#101010"]
        what, tell = f"Ghost Light ({other})", "Look at the cross: a light of another colour runs round where a dot is missing."
        what = f"{other} Ghost Light"
    else:                                                                     # six pictures cut in strips into one; dark bars with narrow slits run over it and show one after another
        doc = Doc(W, H, "#F7F3EA" if want != "white" else "#FFFFFF")
        bg = doc.background
        for q in ("Picture", "Bars"):
            doc.layer(q)
        F = 6
        w = max(1.0, m / ch([150, 180, 210]))
        n = math.ceil(W / w) + 1
        obj = ch(["star", "heart", "gear", "flower", "rings", "wave"])
        spots = [(W / 2, H / 2, m * 0.40)] if rng.random() < 0.6 or not 1.3 < max(W / H, H / W) < 2.6 else [(W * f if W > H else W / 2, H / 2 if W > H else H * f, m * 0.36) for f in (0.27, 0.73)]
        dark = ch(["#14120F", "#14120F", "#1A1450", "#7A0A2A", "#0A3A34"])
        cols = [[] for _ in range(F)]
        for i in range(n):
            cols[i % F].append([(i * w, 0), ((i + 1) * w, 0), ((i + 1) * w, H), (i * w, H)])
        pic = []
        for f in range(F):
            z = f / F
            G = []
            for q, (x, y, r) in enumerate(spots):
                s = 1 if q % 2 == 0 else -1
                put = lambda Q: [(x + a, y + b) for a, b in Q]
                if obj == "star":
                    k = 5
                    G += _clip(_polys([put(_star(k, r, 0.48, s * TAU / k * z))]), _polys([put(_star(k, r * 0.5, 0.48, s * TAU / k * z))]), SUB)
                elif obj == "gear":
                    k = 10
                    b = s * TAU / k * z
                    G += _clip(_polys([put([(p * math.cos(b) - q_ * math.sin(b), p * math.sin(b) + q_ * math.cos(b)) for p, q_ in _gear(k, r, 0.22)])]), _polys([put(_hoop(r * 0.34))]), SUB)
                elif obj == "heart":
                    e = 0.70 + 0.30 * (0.5 - 0.5 * math.cos(TAU * z))
                    G += _polys([put([(a * r * e, b * r * e) for a, b in _shape("heart", 1.0, 100)])])
                elif obj == "flower":
                    k = 8
                    G += _clip(_polys([put([(r * (0.74 + 0.26 * math.cos(k * a - s * TAU * z)) * math.cos(a), r * (0.74 + 0.26 * math.cos(k * a - s * TAU * z)) * math.sin(a)) for a in (TAU * i / 240 for i in range(240))])]), _polys([put(_hoop(r * 0.26))]), SUB)
                elif obj == "rings":
                    k = 5
                    for i in range(k + 1):
                        a, b = r * min(1.0, (i + z) / k + 0.10), r * max(0.0, (i + z) / k)
                        if b < r and a > 0.02 * r:
                            G += _clip(_polys([put(_hoop(a))]), _polys([put(_hoop(max(b, 0.01)))]), SUB)
                else:
                    for i in range(-1, 7):
                        yy = -r + (i + z) * r * 2 / 6
                        up = [(-r * 1.25 + 2.5 * r * u / 60, yy + r * 0.09 * math.sin(TAU * u / 30)) for u in range(61)]
                        G += _clip(_polys([put(up + [(a, b + r * 0.17) for a, b in up[::-1]])]), _polys([put(_hoop(r))]), AND)
            pic += _clip(_union(G), _polys(cols[f]), AND)
        _put(doc, "Picture", _union(_clip(pic, page, AND)), dark)
        off = F * w * tt * max(1, anim.per_loop(F / 7.0)) if T is not None else 0.0
        off %= F * w
        B = [[(i * F * w + off + w - F * w, 0), (i * F * w + off + F * w - F * w, 0), (i * F * w + off, H), (i * F * w + off + w - F * w, H)] for i in range(math.ceil(n / F) + 2)]
        cover = 1.0 if T is not None else 0.0
        band = (min(q[1] - q[2] for q in spots) - m * 0.05, max(q[1] + q[2] for q in spots) + m * 0.05)
        if cover:
            _put(doc, "Bars", _clip(_polys(B), page, AND), dark)
        else:                                                                 # in a picture: half of it with the bars on it
            x0, x1 = W * 0.5, max(q[0] + q[2] for q in spots) + m * 0.05
            _put(doc, "Bars", _clip(_clip(_polys(B), _polys([[(x0, band[0]), (x1, band[0]), (x1, band[1]), (x0, band[1])]]), AND), page, AND), dark)
        C = [dark, bg, mix(dark, bg, 0.5)]
        what, tell = f"Slit Animation {obj.title()}", "Bars with narrow slits run over a striped picture and bring it to life."
    title = f"{what} Optical Illusion, {tell[:-1]}, Hypnotic Motion Trick, Colorful Op Art Geometry, Mesmerizing Visual Effect"
    inf = _out("trick_motion", f"{what} Illusion", title, [f"{what} Illusion", "Motion Trick Art", "Mesmerizing Geometry"], tell,
               ["optical illusion", "motion illusion", "op art", "hypnotic", "mesmerizing", "visual trick", "geometry", "satisfying", "loop", "science", "perception", what.lower()], (C * 3)[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- still, and yet it moves
def phantom_lava(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    nm, bg, C = asked(ch(LOOPS))
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.35), "dark": mix(bg, "#000000", 0.45)}.get(want, bg)
    S = Stage(W, H, bg, C, m)
    hair = m * 0.0062
    how = ch(["rise", "rise", "rings", "rings", "both"])
    with anim.still():
        _m, step, X, Y = _grid(W, H, 130000, RIM)
        F = _blur(_wax(rng, X, Y, W / m, H / m, False), 3)
    o = -RIM * step
    import pyclipper as pc
    if how == "rise":
        G = _clip([r for r in _areas(F, 0.0, step, o, o) if len(r) > 6], S.wide, AND)
        big = [r for r in G if pc.Orientation(r)]
        holes = [r for r in G if not pc.Orientation(r)]
        for i, r in enumerate(sorted(big, key=lambda r: -abs(pc.Area(r)))):
            xs, ys = [p[0] / SC for p in r], [p[1] / SC for p in r]
            a = -math.pi / 2 if i % 3 != 2 else math.pi / 2
            if max(xs) - min(xs) > W * 0.85:                                  # the pools drift sideways
                a = 0.0 if min(ys) > H * 0.5 else math.pi
            part = [r] + [h for h in holes if pc.PointInPolygon(h[0], r)]
            S.lay(part, sum(xs) / len(xs), sum(ys) / len(ys), lambda p, q, i=i: i * 0.17, lambda p, q, a=a: (math.cos(a), math.sin(a)), hair, None, (math.cos(a), math.sin(a), m * 0.75))
    else:
        # soft lumps, and rings round them that run into one another
        w_, h_ = W / m, H / m
        B = []
        for _ in range(600):
            z, x, y = v(0.05, 0.17), v(-0.5, 0.5) * w_, v(-0.5, 0.5) * h_
            if all(math.hypot(x - a, y - b) > (z + c) * 1.35 + 0.08 for a, b, c in B):
                B.append((x, y, z))
                if len(B) >= max(4, round(5.5 * w_ * h_)):
                    break
        k = 0.055
        F = k * np.log(sum(np.exp(-np.clip((np.hypot(X - a, Y - b) - c) / k, -40, 40)) for a, b, c in B))
        F = _blur(F + 0.012 * np.sin(X * 9 + B[0][0] * 20) * np.sin(Y * 8 + B[0][1] * 20), 3)
        gap, k = ch([0.050, 0.062, 0.075]), 0 if how == "rings" else 1
        n0, n1 = math.floor(float(F.min()) / gap), math.ceil(float(F.max()) / gap)
        cut = {q: _clip([r for r in _areas(F, q * gap / 2, step, o, o) if len(r) > 6], S.wide, AND) for q in range(2 * n0 - 1, 2 * n1 + 3)}
        for q in range(n0, n1 + 1):
            if k and q < -1:                                                  # only the lumps and the first rings
                continue
            A, Q = cut[2 * q] or (S.wide if q == n0 else []), cut[2 * q + 1]
            G = _clip(A, Q, SUB) if A and Q else A
            if G:
                S.lay(G, W / 2, H / 2, lambda a, b, q=q: -q * 0.11, None, hair * 0.9, None, None, 1)
    doc = S.end()
    say = {"rise": "Rising Lava Blobs", "rings": "Swelling Lava Rings", "both": "Rippling Lava"}[how]
    title = f"Motion Illusion, {say} In {nm} Colors, Lava Lamp Shapes That Seem To Move But Stand Still, Hypnotic Optical Illusion, Psychedelic Op Art Background"
    inf = _out("phantom_lava", f"{say} Illusion {nm}", title, [f"{say} Illusion", f"{nm} Lava Illusion", "Hypnotic Blob Art"], "Lumps of wax that stand still and seem to move.",
               ["optical illusion", "motion illusion", "lava lamp", "blobs", "op art", "hypnotic", "psychedelic", "trippy", "loop", "liquid", "groovy", nm.lower()], [C[1], C[4], C[6]], bg)
    inf["own_page"] = True
    return doc, inf


def phantom_cubes(rng, W, H, pal=None):
    ch = rng.choice
    m = min(W, H)
    want = params.get().background
    nm, bg, C = asked(ch(LOOPS))
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.35), "dark": mix(bg, "#000000", 0.45)}.get(want, bg)
    S = Stage(W, H, bg, C, m)
    hair = m * 0.0058
    c30, s30 = math.cos(math.pi / 6), 0.5
    lay = ch(["wall", "wall", "columns", "one", "frames"])
    u = m / {"wall": ch([5, 6, 7]), "columns": 6, "one": 2.35, "frames": ch([3.4, 4.4])}[lay]     # from one block to the next
    e = u * {"wall": 0.40, "columns": 0.40, "one": 0.90, "frames": 0.43}[lay]
    spots = []
    if lay == "one":
        spots = [(W / 2, H / 2, 0, 0)]
    else:
        dx, dy = u * (1.0 if lay != "columns" else 1.05), u * (0.875 if lay != "columns" else 0.80)
        nx, ny = math.ceil(W / dx) + 2, math.ceil(H / dy) + 2
        ox, oy = (W - (nx - 1) * dx) / 2, (H - (ny - 1) * dy) / 2
        spots = [(ox + i * dx + (dx / 2 if (j % 2 and lay != "columns") else 0) - (dx / 4 if lay != "columns" else 0), oy + j * dy, i, j) for j in range(ny) for i in range(nx)]
    rule = ch(["up", "sway", "sway"]) if lay != "one" else "turn"
    for x, y, i, j in spots:
        k = 1 if (i if lay == "columns" else j) % 2 == 0 else -1
        a = {"up": -math.pi / 2, "sway": (-math.pi / 2 if lay == "columns" else 0.0) if k > 0 else (math.pi / 2 if lay == "columns" else math.pi), "turn": 0.0}[rule]
        go = (lambda p, q, a=a: (math.cos(a), math.sin(a))) if rule != "turn" else (lambda p, q: (-q / (math.hypot(p, q) + 1e-9), p / (math.hypot(p, q) + 1e-9)))
        P = lambda p, q, r: ((p - q) * c30 * e, ((p + q) * s30 - r) * e)      # a block of 1 x 1 x 1 round (0, 0)
        faces = [[P(-.5, -.5, .5), P(.5, -.5, .5), P(.5, .5, .5), P(-.5, .5, .5)], [P(-.5, .5, .5), P(.5, .5, .5), P(.5, .5, -.5), P(-.5, .5, -.5)], [P(.5, .5, .5), P(.5, -.5, .5), P(.5, -.5, -.5), P(.5, .5, -.5)]]
        if lay == "columns":
            faces = [[(p * 1.0, q) for p, q in f] for f in faces]
        ph = (x * math.cos(a) + y * math.sin(a)) / (m * 0.9) if rule != "turn" else 0.0
        for f, sh in zip(faces, (0.0, 0.16, 0.32)):                           # the sides follow the top, a little later each
            mx, my = sum(p[0] for p in f) / 4, sum(p[1] for p in f) / 4
            n = 3 if lay in ("one", "frames") else 1
            for z in range(n):                                                # frames in frames on every side
                k0, k1 = 1 - z * (1.0 / n), 1 - (z + 0.52) * (1.0 / n)
                s0 = [((mx + (p - mx) * k0 * 0.96), (my + (q - my) * k0 * 0.96)) for p, q in f]
                R = [s0] if n == 1 else [s0, [((mx + (p - mx) * k1 * 0.96), (my + (q - my) * k1 * 0.96)) for p, q in f]]
                cx, cy = x, y
                S.add(R, cx, cy, lambda p, q, ph=ph, sh=sh, z=z: ph + sh + z * 0.10, go, hair * (1.5 if lay == "one" else 1.0))
    doc = S.end()
    say = {"wall": "Drifting Cubes", "columns": "Climbing Cube Columns", "one": "Giant Turning Cube", "frames": "Drifting Hollow Cubes"}[lay]
    title = f"Motion Illusion, {say} In {nm} Colors, Isometric 3D Blocks That Seem To Move But Stand Still, Hypnotic Optical Illusion, Geometric Op Art Background"
    inf = _out("phantom_cubes", f"{say} Illusion {nm}", title, [f"{say} Illusion", f"{nm} Isometric Illusion", "Hypnotic Cube Pattern"], "Isometric blocks that stand still and seem to move.",
               ["optical illusion", "motion illusion", "isometric", "cubes", "3d", "op art", "hypnotic", "geometric", "psychedelic", "loop", "pattern", nm.lower()], [C[1], C[4], C[6]], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- figures of small signs
def sign_figures(rng, W, H, pal=None):
    from . import figures3, wire
    from .geoart53 import MAKER, RAMP, SPIN, _suit, seen
    from .retro_os6 import _cells
    ch = rng.choice
    m = min(W, H)
    want = params.get().background
    group, kinds = ch([("clown", None)] * 5 + [("cult", figures3.FOLK)] * 5 + [("beast", None)] * 2 + [("fruit", None)] * 3 + [("snack", None), ("snack", None), ("eyes", None), ("bot", ("boxbot", "rocket", "skull", "astronaut"))])
    kind = ch(list(kinds or MAKER[group][1]))
    nets, view = MAKER[group][0](kind, rng)
    turn = kind in SPIN and group != "clown" and hasattr(nets, "mats")
    if turn:
        nets.spin = True
    R, s_ = dict(RAMP), _suit(rng)
    R.update({k: s_[k] for k in ("skin", "sleeve", "cuff")})
    A = W / H
    wide = 1 if 0.62 < A < 1.45 else max(1, round(A / 1.15)) if A > 1 else 1
    many = wide if rng.random() < 0.5 else 1
    cell = m / ch([66, 74, 84])
    size = m * 0.94 if many == 1 else min(m * 0.92, W / many * 0.98)
    with anim.still():
        S = wire.scan(nets, view, [0, 0, size, size], cell)
    Q, C, i0, j0 = _cells(S, nets, cell, R)
    if anim.t() is not None and turn:
        S = seen(nets, view, [0, 0, size, size], cell)
        Q, C, i0, j0 = _cells(S, nets, cell, R)
    bg = "#FFFFFF" if want == "white" else "#F4EEE0" if want == "light" else ch(["#050508", "#050508", "#0A0618", "#04100C", "#120408", "#0A0A2A"])
    dark = luminance(bg) < 0.2
    T, area = _signs()
    top = max(area)
    area = np.array(area) / top
    J = np.random.default_rng(rng.getrandbits(30)).uniform(-0.07, 0.07, (400, 400))
    beat = TAU * _turn(5)
    lum = np.array([luminance(c) for c in C]) ** 0.45
    out = {}
    s = cell * 0.98
    for k in range(many):
        x0 = W / 2 - size / 2 + (k - (many - 1) / 2) * W / many
        y0 = (H - size) / 2
        for j, i in zip(*np.nonzero(Q >= 0)):
            c = Q[j, i]
            tone = 0.24 + 0.80 * lum[c] if dark else 1.06 - 0.78 * lum[c]
            tone += J[(j + j0) % 400, (i + i0) % 400] + 0.09 * math.sin(beat + (i + j) * 0.33 + k * 2.1) * (anim.t() is not None)
            col = C[c]
            if c == 0:                                                        # the dark line round it
                if dark:
                    col, tone = "#5A4AC0", 0.10
                else:
                    tone = 0.9
            elif dark and luminance(col) < 0.06:
                col, tone = mix(col, "#8A7AFF", 0.45), 0.30
            q = int(np.abs(area - min(1.0, max(0.04, tone))).argmin())
            x, y = (x0 + (i + i0 + 0.5) * cell) * SC, (y0 + (j + j0 + 0.5) * cell) * SC
            out.setdefault(col, []).extend([(int(x + a * s), int(y + b * s)) for a, b in r] for r in T[q])
    doc = Doc(W, H, bg)
    for q in ("Dust", "Figure"):
        doc.layer(q)
    # far behind: the smallest signs, faint, in slow waves
    dust, n1, n2 = [], math.ceil(W / cell), math.ceil(H / cell)
    full = np.zeros((n2 + 2, n1 + 2), bool)
    for k in range(many):
        x0, y0 = W / 2 - size / 2 + (k - (many - 1) / 2) * W / many, (H - size) / 2
        for j, i in zip(*np.nonzero(Q >= 0)):
            a, b = int((y0 + (j + j0 + 0.5) * cell) / cell), int((x0 + (i + i0 + 0.5) * cell) / cell)
            full[max(0, a - 1):a + 2, max(0, b - 1):b + 2] = True
    p1, p2 = rng.uniform(0, TAU), rng.uniform(0, TAU)
    for j in range(n2):
        for i in range(n1):
            if not full[j, i]:
                z = math.sin(i * 0.11 + p1 + beat) * math.sin(j * 0.13 + p2 - beat) + 0.35 * math.sin((i - j) * 0.07 + p1)
                if z > 0.12:
                    q = min(5, int(z * 7))
                    dust.extend([(int((i + 0.5) * cell * SC + a * s), int((j + 0.5) * cell * SC + b * s)) for a, b in r] for r in T[q])
    vivid = max(C, key=lambda c: max(int(c[i:i + 2], 16) for i in (1, 3, 5)) - min(int(c[i:i + 2], 16) for i in (1, 3, 5)))
    _put(doc, "Dust", dust, mix(bg, vivid, 0.50))
    for c, R_ in out.items():
        _put(doc, "Figure", R_, c)
    who = "Santa" if kind == "santa" else {"clown": {"melt": "Melting Clown", "sliced": "Sliced Clown", "mohawk": "Punk Clown", "retro": "Retro Clown"}.get(kind, "Clown"), "cult": "Green Alien", "eyes": "Eyeball Monster"}.get(group)
    who = who or {"hotdog": "Hot Dog", "pop": "Ice Pop", "boxbot": "Robot", "jar": "Jam Jar"}.get(kind, kind.strip("_").title())
    title = f"{who} Made Of Tiny Symbols, Mosaic Portrait Of Dots, Rings, Crosses And Squares, Glowing Generative Pixel Art, Modern Digital Poster"
    inf = _out("sign_figures", f"{who} In Tiny Symbols", title, [f"{who} Symbol Mosaic", f"Digital {who} Portrait", "Generative Symbol Art"], f"{who} made of hundreds of small signs.",
               ["symbols", "mosaic", "generative", "digital", "halftone", "pixel art", "portrait", "glowing", "modern", "poster", "pop art", who.lower()], [vivid, C[-1], bg], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- a town in hatching
def hatch_city(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    nm, inks = ch(INKSETS)
    paper = "#FFFFFF" if want == "white" or rng.random() < 0.4 else "#F7F2E6"
    c30, s30 = math.cos(math.pi / 6), 0.5
    u = m / ch([6.5, 8.0, 9.5])                                               # a block of houses
    t = TAU * _turn(9)
    page = _page(W, H)
    at = lambda x, y, z: (W / 2 + (x - y) * c30 * u, H / 2 + ((x + y) * s30 - z) * u)
    n = math.ceil(math.hypot(W, H) / u) + 3
    B = []
    peak = (v(-0.6, 0.6), v(-0.6, 0.6))
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            r = rng.random
            a, b, c, d, e, f = r(), r(), r(), r(), r(), rng.getrandbits(30)
            X, Y = at(i, j, 0)
            if not (-1.5 * u < X < W + 1.5 * u and -1.5 * u < Y < H + 5 * u):
                continue
            far = math.hypot((X - W / 2) / W - peak[0] * 0.3, (Y - H / 2) / H - peak[1] * 0.3)
            h = 0.35 + 2.7 * a ** 2 * max(0.25, 1.25 - 1.6 * far) + 0.55 * b
            h *= 1 + 0.16 * math.sin(t + c * TAU) * (anim.t() is not None)
            B.append((i, j, 0.62 + 0.16 * d, h, e, f))
    B.sort(key=lambda q: -(q[0] + q[1]))                                      # from the front to the back: what stands before hides what stands behind
    import random
    R = [[], [], []]
    done = []
    line = m * 0.0021
    for i, j, w, h, e, seed in B:
        g = random.Random(seed)
        x0, x1, y0, y1 = i - w / 2, i + w / 2, j - w / 2, j + w / 2
        boxes = [(x0, x1, y0, y1, 0.0, h)]
        if e > 0.55 and h > 0.9:                                              # a smaller storey on top
            k = w * 0.20
            boxes.append((x0 + k, x1 - k, y0 + k, y1 - k, h, h + g.uniform(0.25, 0.7)))
        turn = g.randrange(3)
        out_ = []
        for a0, a1, b0, b1, z0, z1 in boxes[::-1]:
            left = ([at(a0, b1, z1), at(a1, b1, z1), at(a1, b1, z0), at(a0, b1, z0)], (a0, b1, z0), (a1 - a0, 0), z1 - z0)
            right = ([at(a1, b1, z1), at(a1, b0, z1), at(a1, b0, z0), at(a1, b1, z0)], (a1, b1, z0), (0, b0 - b1), z1 - z0)
            roof = [at(a0, b0, z1), at(a1, b0, z1), at(a1, b1, z1), at(a0, b1, z1)]
            for q, (face, o, dr, hh) in enumerate((left, right)):
                part = _polys([face])
                part = _clip(part, done, SUB) if done else part
                for old in out_:
                    part = _clip(part, old, SUB) if part else part
                part = _clip(part, page, AND) if part else part
                if not part:
                    continue
                look = g.choice(["floors", "bars", "both", "both", "grid"])
                cnt = max(3, round(hh / 0.075))
                if look in ("floors", "both"):
                    L = []
                    for z in range(cnt):
                        z_ = o[2] + (z + 0.5) / cnt * hh
                        p, r_ = at(o[0], o[1], z_), at(o[0] + dr[0], o[1] + dr[1], z_)
                        wd = line * (1.9 if q == 0 else 1.2)
                        L.append([(p[0], p[1] - wd), (r_[0], r_[1] - wd), (r_[0], r_[1] + wd), (p[0], p[1] + wd)])
                    R[(turn + q) % 3].extend(_clip(_polys(L), part, AND))
                if look in ("bars", "both"):
                    L, k = [], max(4, round(w / 0.065))
                    for z in range(k):
                        f_ = (z + 0.5) / k
                        p, r_ = at(o[0] + dr[0] * f_, o[1] + dr[1] * f_, o[2]), at(o[0] + dr[0] * f_, o[1] + dr[1] * f_, o[2] + hh)
                        wd = line * (1.1 if q == 0 else 2.1)
                        L.append([(p[0] - wd, p[1]), (p[0] + wd, p[1]), (r_[0] + wd, r_[1]), (r_[0] - wd, r_[1])])
                    R[(turn + q + 1) % 3].extend(_clip(_polys([z[::-1] for z in L]), part, AND))
                if look == "grid":                                            # windows
                    L, k, rows = [], max(3, round(w / 0.15)), max(2, round(hh / 0.17))
                    for z in range(k):
                        for y in range(rows):
                            c0, c1, r0, r1 = (z + 0.22) / k, (z + 0.78) / k, o[2] + (y + 0.25) / rows * hh, o[2] + (y + 0.78) / rows * hh
                            L.append([at(o[0] + dr[0] * c0, o[1] + dr[1] * c0, r1), at(o[0] + dr[0] * c1, o[1] + dr[1] * c1, r1), at(o[0] + dr[0] * c1, o[1] + dr[1] * c1, r0), at(o[0] + dr[0] * c0, o[1] + dr[1] * c0, r0)])
                    L = _clip(_polys([z if sum(p[0] * r_[1] - r_[0] * p[1] for p, r_ in zip(z, z[1:] + z[:1])) > 0 else z[::-1] for z in L]), part, AND)
                    R[(turn + q) % 3].extend(L if q == 0 else _clip(part, L, SUB))
            part = _polys([roof])
            part = _clip(part, done, SUB) if done else part
            for old in out_:
                part = _clip(part, old, SUB) if part else part
            part = _clip(part, page, AND) if part else part
            if part:
                if g.random() < 0.55:
                    R[(turn + 2) % 3].extend(part)
                else:
                    L, k = [], max(4, round(w / 0.07))
                    for z in range(k):
                        f_ = a0 + (z + 0.5) / k * (a1 - a0)
                        d_ = (a1 - a0) / k * 0.28
                        L.append([at(f_ - d_, b0, z1), at(f_ + d_, b0, z1), at(f_ + d_, b1, z1), at(f_ - d_, b1, z1)])
                    R[(turn + 2) % 3].extend(_clip(_polys(L), part, AND))
            whole = _polys([[at(a0, b0, z1), at(a1, b0, z1), at(a1, b0, z0), at(a1, b1, z0), at(a0, b1, z0), at(a0, b1, z1)]])
            out_.append(_union(whole))
        for old in out_:
            done = _union(done + old)
    doc = Doc(W, H, paper)
    doc.layer("Inks")
    # the streets: a fine net of the lightest ink
    L = []
    k = 0.25
    for q in range(-int(n / k), int(n / k) + 1):
        for p, r_ in ((at(q * k + 0.5 * k, -n, 0), at(q * k + 0.5 * k, n, 0)),):
            wd = line * 0.55
            L.append([(p[0], p[1] - wd), (r_[0], r_[1] - wd), (r_[0], r_[1] + wd), (p[0], p[1] + wd)])
    fix = lambda z: z if sum(p[0] * r_[1] - r_[0] * p[1] for p, r_ in zip(z, z[1:] + z[:1])) > 0 else z[::-1]
    net = _clip(_union(_polys([fix(z) for z in L])), page, AND)
    pale = max(range(3), key=lambda q: luminance(inks[q]))
    R[pale].extend(_clip(net, done, SUB) if done else net)
    R = [_union([z for z in q if len(z) > 2]) for q in R]
    for k in range(1, 8):
        on, off = [R[i] for i in range(3) if k >> i & 1], [R[i] for i in range(3) if not k >> i & 1]
        Q = on[0]
        for z in on[1:]:
            Q = _clip(Q, z, AND) if Q and z else []
        for z in off:
            Q = _clip(Q, z, SUB) if Q else []
        _put(doc, "Inks", Q, _blend(paper, inks, k, "multiply"))
    title = f"Isometric City In Hatched Lines, {nm} Overprint Inks, Line Art Skyscrapers And Towers, Architectural Print, Modern Riso Style Cityscape Illustration"
    inf = _out("hatch_city", f"{nm} Hatched City", title, [f"{nm} Hatched Isometric City", "Overprint Line Cityscape", "Riso Skyscraper Print"], "An isometric town drawn in hatching, in inks that mix.",
               ["isometric", "city", "hatching", "line art", "overprint", "riso", "cmyk", "architecture", "skyscraper", "buildings", "urban", "print", "modern", "cityscape"], inks[:3], paper)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- a word in light
GLOWS = ["GLOW", "SIGNAL", "LIGHT", "NEON", "PULSE", "ON AIR", "NIGHT", "VOLT", "FUTURE", "OPEN", "DREAM", "WAVES", "STATIC", "AFTER DARK", "HELLO", "LOUD"]
GLOWS = _wb.plus(GLOWS, _wb.fit(_wb.TECH, 6), _wb.fit(_wb.SHORT, 6), [w for w in _wb.EDGY if w.count(" ") == 1 and len(w) <= 13])


def glow_word(rng, W, H, pal=None):
    ch = rng.choice
    word = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:20].strip() or ch(GLOWS)
    m = min(W, H)
    px = max(m / 360, math.sqrt(W * H / 200000))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    nm, C = ch(LIGHT)
    T = anim.t() or 0.0
    live = anim.t() is not None
    L = _set_words(word, ch(["montserrat_bold", "bebas", "montserrat_bold"]), W, H, wide=0.88, room=0.78, tall=2.2, narrow=0.32, broad=1.7)
    M = _raster([r for q in L for r in q[0]], cols, rows, px, 0)
    tall = min(q[4] for q in L) / px                                          # a letter is 13 bars high or so
    size = max(5.0, tall / ch([11, 13, 15]))
    n = math.ceil(rows / size)
    size = rows / n
    y = (np.arange(rows) + 0.5) / size
    yi = np.clip(y.astype(int), 0, n - 1)
    q = (y - yi - 0.5) * size
    X = np.arange(cols) + 0.5
    lum = np.zeros((rows, cols))
    half = size * 0.36
    r = half
    turns = anim.per_loop(5) if live else 1
    rr = np.random.default_rng(rng.getrandbits(30))
    for i in range(n):
        row = yi == i
        d_y = np.maximum(np.abs(q[row]) - half + r, 0)[:, None]
        a, b = int(i * size), max(int(i * size) + 1, int((i + 1) * size))
        on = M[a:b].mean(0) > 0.5
        e = np.flatnonzero(np.diff(np.concatenate(([0], on.astype(int), [0]))))
        for x0, x1 in zip(e[::2], e[1::2]):                                   # every piece of a letter is a bar of light
            if x1 - x0 < size * 0.25:
                continue
            p1, p2, p3 = rr.uniform(0, TAU, 3)
            w = size * 0.30 * (1 if live else 0.6)
            g0, g1 = x0 + w * math.sin(TAU * turns * T + p1) * 0.5, x1 + w * math.sin(TAU * turns * T + p2) * 0.5
            shine = 0.80 + 0.17 * math.sin(TAU * turns * T + p3)
            dx = np.maximum(np.maximum(g0 + r - X, X - g1 + r), 0)[None]
            d = np.hypot(dx, d_y) - r
            core = np.clip(0.5 - d / 1.6, 0, 1)
            run = 0.5 + 0.5 * np.sin(TAU * (X / (m / px) * 1.1 - T * turns) + i * 0.4)
            lum[row] = np.maximum(lum[row], core * (shine - 0.22 + 0.24 * run)[None])
            lum[row] = np.maximum(lum[row], 0.36 * np.exp(-np.clip(d, 0, None) / (size * 0.34)))
        for _ in range(int(rr.integers(1, 4))):                               # faint lights that pass by behind
            ln, f, p, z = rr.uniform(0.6, 4.0) * size, rr.choice([-1, 1]), rr.uniform(0, 1), rr.uniform(0.10, 0.26)
            cx = ((p + f * T * (turns if live else 0) * 0.5 * 2) % 1.0) * (cols + 8 * size) - 4 * size
            dx = np.maximum(np.abs(X - cx) - ln + r, 0)[None]
            d = np.hypot(dx, d_y) - r
            lum[row] = np.maximum(lum[row], z * np.clip(0.5 - d / 1.6, 0, 1))
    th = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))[:rows, :cols]
    lum = np.maximum(lum, 0.34 * _soften(np.where(lum > 0.4, lum, 0), max(2, round(size * 1.3))))
    N = len(C)
    K = np.clip(np.floor(np.clip(lum + 0.02, 0, 1) * (N - 1) + th * 0.998), 0, N - 1).astype(int)
    doc = Doc(W, H, C[0])
    doc.layer("Light")
    blit(doc, "Light", K, 0, 0, px, list(C))
    nice = word.title()
    title = f"{nice} In Glowing Light Bars, {nm} Neon Typography, Digital Signal Lettering, Dithered Hologram Text Effect, Futuristic Tech Poster"
    inf = _out("glow_word", f"{nice} Light Bars", title, [f"{nice} Neon Bars", f"{nice} Digital Lettering", "Light Bar Typography"], f"The word {nice} in bars of light.",
               ["typography", "neon", "glow", "light", "lettering", "digital", "signal", "hologram", "futuristic", "technology", "dither", "word", nm.lower()] + word.lower().split(), [C[3], C[5], C[2]], C[0])
    inf["own_page"] = True
    return doc, inf


def _soften(A, r):
    from .geoart61 import _soft
    return _soft(A, r)


# ---------------------------------------------------------------- letters as nets
NETS = ["LINK", "NET", "HELLO", "MIND", "SPACE", "ORBIT", "IDEA", "THINK", "MAP", "COSMOS", "BUILD", "CODE", "DATA", "STARS", "GROW"]
NETS = _wb.plus(NETS, _wb.fit(_wb.TECH, 7), _wb.fit(_wb.SHORT, 6))
NIGHTS = [("Night Sky", "#080A1E", ["#FFFFFF", "#8AC8FF", "#FFD86A", "#FF8AB8"], "#5A7AE0"), ("Mint", "#0A2A2A", ["#F4FFF0", "#6AF0C0", "#FFE07A", "#FF9A7A"], "#2FA890"), ("Paper", "#F6F1E6", ["#1A1830", "#E0402E", "#1F5AE0", "#F0A01E"], "#8A8494"), ("Berry", "#2A0A2E", ["#FFE8F4", "#FF6AB0", "#FFC24A", "#9A8AFF"], "#C04AA8"), ("Sky", "#CFE8FA", ["#0F2A6A", "#E8402E", "#1F7AE0", "#E88A0E"], "#4A7AC0"), ("Lemon", "#FFE34A", ["#14120F", "#E0322E", "#1F4AE0", "#0F8A6A"], "#8A6A0A")]


def linked_letters(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    word = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:20].strip() or ch(NETS)
    m = min(W, H)
    want = params.get().background
    P = [q for q in NIGHTS if (luminance(q[1]) < 0.05 if want == "dark" else luminance(q[1]) > 0.6 if want in ("white", "light") else True)] or NIGHTS
    nm, bg, C, thread = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    L = _set_words(word, ch(["montserrat_bold", "fredoka", "montserrat_bold"]), W, H, wide=0.86, room=0.74, tall=2.1, narrow=0.30, broad=1.6)
    doc = Doc(W, H, bg)
    for q in ("Faces", "Threads", "Points"):
        doc.layer(q)
    fill = ch(["net", "net", "faces"])
    t = TAU * _turn(6)
    import pyclipper as pc
    h = min(q[4] for q in L)
    gap = h * ch([0.075, 0.088, 0.10])
    lw = max(m * 0.0011, h * 0.0046)
    big = []
    for G, gx, gy, w_, h_ in L:
        G = _union(G)
        inside = lambda x, y: sum(1 for r in G if pc.PointInPolygon((int(x * SC), int(y * SC)), r)) % 2 == 1
        N = []
        for r in G:                                                           # points along the outline first, so the letter stays clear
            Q = [(a / SC, b / SC) for a, b in r]
            ln, d = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(Q, Q[1:] + Q[:1])], 0.0
            total = sum(ln)
            k = max(3, round(total / gap))
            stops, acc, i = [total * z / k for z in range(k)], 0.0, 0
            corners = [z for z in range(len(Q)) if _bent(Q[z - 1], Q[z], Q[(z + 1) % len(Q)])]
            for z in corners:
                if all(math.hypot(Q[z][0] - p[0], Q[z][1] - p[1]) > gap * 0.35 for p in N):
                    N.append((*Q[z], 0))
            for s in stops:
                while i < len(ln) - 1 and acc + ln[i] < s:
                    acc += ln[i]
                    i += 1
                f = (s - acc) / max(1e-6, ln[i])
                a, b = Q[i], Q[(i + 1) % len(Q)]
                p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                if all(math.hypot(p[0] - o[0], p[1] - o[1]) > gap * 0.62 for o in N):
                    N.append((*p, 0))
        for _ in range(500):
            x, y = v(gx, gx + w_), v(gy, gy + h_)
            if inside(x, y) and all(math.hypot(x - p[0], y - p[1]) > gap * 0.80 for p in N):
                N.append((x, y, 1))
        n = len(N)
        E = []
        for i in range(n):
            for j in range(i + 1, n):
                d = math.hypot(N[i][0] - N[j][0], N[i][1] - N[j][1])
                if d < gap * (1.75 if fill == "net" else 2.6):
                    E.append((d, i, j))
        E.sort()
        keep = []
        cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        for d, i, j in E:                                                     # the short ones first; none crosses another, none leaves the letter
            a, b = N[i], N[j]
            if not all(inside(a[0] + (b[0] - a[0]) * f + (0.0), a[1] + (b[1] - a[1]) * f) or min(math.hypot(a[0] + (b[0] - a[0]) * f - p[0], a[1] + (b[1] - a[1]) * f - p[1]) for p in (a, b)) < gap * 0.2 or _near(G, a, b, f, gap * 0.07) for f in (0.3, 0.5, 0.7)):
                continue
            if any(len({i, j, p, q}) == 4 and cross(a, b, N[p]) * cross(a, b, N[q]) < 0 and cross(N[p], N[q], a) * cross(N[p], N[q], b) < 0 for p, q in keep):
                continue
            keep.append((i, j))
        A = [(x + (0.10 * gap if k else 0.045 * gap) * math.sin(t + i * 2.4), y + (0.10 * gap if k else 0.045 * gap) * math.cos(t + i * 1.7)) if anim.t() is not None else (x, y) for i, (x, y, k) in enumerate(N)]
        link = {i: set() for i in range(n)}
        for i, j in keep:
            link[i].add(j)
            link[j].add(i)
        if fill == "faces":
            base = ch(C[1:])
            for i in range(n):
                for j in link[i]:
                    for k in link[i] & link[j]:
                        if i < j < k:
                            z = 0.5 + 0.5 * math.sin((N[i][0] + N[j][0] + N[k][0]) / (h * 0.45) + (N[i][1] + N[j][1]) / (h * 0.4) + i * 1.3 + t)
                            doc.add("Faces", Shape(polygon([A[i], A[j], A[k]]), fill=mix(bg, base, 0.22 + 0.62 * z), stroke=mix(bg, base, 0.22 + 0.62 * z), width=lw * 0.5))
        for i, j in keep:
            edge = N[i][2] == 0 and N[j][2] == 0
            doc.add("Threads", Shape(polygon([A[i], A[j]], closed=False), stroke=thread if not edge else mix(thread, C[0], 0.55), width=lw * (1.7 if edge else 1.0)))
        for i in range(n):
            c = C[0] if rng.random() < 0.62 else ch(C[1:])
            s = h * (0.0135 if N[i][2] == 0 else 0.0105) * v(0.85, 1.25)
            if rng.random() < 0.07:
                s *= 2.1
                big.append((A[i], s, c))
                continue
            doc.add("Points", Shape(circle(*A[i], s), fill=c))
    for (x, y), s, c in big:
        doc.add("Points", Shape(circle(x, y, s * 1.55), fill=bg, stroke=c, width=lw * 1.3))
        doc.add("Points", Shape(circle(x, y, s * 0.80), fill=c))
    nice = word.title()
    title = f"{nice} In Connected Dots And Lines, {nm} Network Typography, Constellation Lettering, Plexus Mesh Text, Technology And Science Poster"
    inf = _out("linked_letters", f"{nice} Network Letters", title, [f"{nice} Constellation Text", f"{nice} Network Lettering", "Plexus Typography"], f"The word {nice} as a net of points and lines.",
               ["typography", "network", "connection", "dots", "lines", "constellation", "plexus", "mesh", "technology", "science", "lettering", "low poly", "word", nm.lower()] + word.lower().split(), C[:3], bg)
    inf["own_page"] = True
    return doc, inf


def _bent(a, b, c):
    u, w = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
    return (u[0] * w[0] + u[1] * w[1]) / (math.hypot(*u) * math.hypot(*w) + 1e-9) < 0.85


def _near(G, a, b, f, d):
    """Does the place f of the way from a to b lie as good as on the outline?"""
    x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
    for r in G:
        for p, q in zip(r, r[1:] + r[:1]):
            px, py, qx, qy = p[0] / SC, p[1] / SC, q[0] / SC, q[1] / SC
            L = (qx - px) ** 2 + (qy - py) ** 2
            t = max(0.0, min(1.0, ((x - px) * (qx - px) + (y - py) * (qy - py)) / (L + 1e-9)))
            if math.hypot(x - px - t * (qx - px), y - py - t * (qy - py)) < d:
                return True
    return False


STYLES = {"still_spin": "Still patterns that seem to spin", "trick_motion": "Motion tricks (rolling wheel, stepping cars, breathing squares...)", "phantom_lava": "Lava that seems to rise (motion illusion)", "phantom_cubes": "Cubes that seem to climb (motion illusion)", "sign_figures": "Clowns, aliens and fruit in tiny symbols",
          "hatch_city": "Isometric city in hatching", "glow_word": "Words in bars of light (type a word)", "linked_letters": "Letters as networks (type a word)"}
GENERATORS = {"still_spin": still_spin, "trick_motion": trick_motion, "phantom_lava": phantom_lava, "phantom_cubes": phantom_cubes, "sign_figures": sign_figures, "hatch_city": hatch_city, "glow_word": glow_word, "linked_letters": linked_letters}
