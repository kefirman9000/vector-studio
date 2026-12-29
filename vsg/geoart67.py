"""Moving colour (own designs):
  ball_field    - a lattice of balls that swell and shrink in waves
  stripe_cloth  - striped sheets, bent and laid over one another, their colours running along
  color_flower  - round flowers on swaying stems, colour after colour passing over the petals
  light_lines   - turning figures of lines in red, green and blue light that do not quite meet
  ribbed_glass  - soft colours behind ribbed, tiled and rippled glass
  party_letters - words in which every letter has a cut of its own"""
import math

import numpy as np
import pyclipper as pc

from . import wordbank as _wb
from . import anim, params, picks
from .core import Doc, Shape, circle, luminance, mix, polygon
from .geoart import AND, SUB, _out, _put
from .geoart5 import _letter, _off
from .geoart61 import _pixels
from .overprint import SC, _clip, _draw_regions, _polys, _union
from .retro3d import BAYER, seal

TAU = math.tau
#       colours that follow one another, round and round
LOOPS = [("Neon", ["#FF2A4D", "#FF8A1E", "#C06BF0", "#3F62FF", "#8FB4FF", "#0B1030", "#1F7A3A", "#FFC0E0"]), ("Sunset", ["#2B1055", "#7A1FA2", "#F0386B", "#FF8A3C", "#FFD98A", "#FF9EC4"]), ("Ocean", ["#04203A", "#0F5FA8", "#25B8D8", "#BDF5E4", "#5AE0A0", "#0F7A6A"]),
         ("Candy", ["#FF5FA8", "#FFC2DC", "#8A7BFF", "#5AD0FF", "#FFF0B8", "#FF9A5A"]), ("Rainbow", ["#FF3B3B", "#FF9A2A", "#FFE04A", "#3CCB6A", "#2F8CFF", "#9A4DFF"]), ("Acid", ["#0C2A16", "#1FA64A", "#C8F53A", "#FFF48A", "#FF6AC0", "#6A2AE0"]),
         ("Cherry", ["#1A0A2A", "#C4163A", "#FF6B8A", "#FFE6D8", "#3A5BE8", "#A8C4FF"]), ("Tropic", ["#0F4A3A", "#1FB07A", "#FFD84A", "#FF7A4A", "#F04A9A", "#5A2A9A"])]


def _loop(C, f):
    """The colour at f (1 = once round), softly from one to the next."""
    f = (f % 1.0) * len(C)
    i = int(f)
    t = f - i
    return mix(C[i % len(C)], C[(i + 1) % len(C)], t * t * (3 - 2 * t))


def _turn(s):
    """How far a thing that takes about s seconds for one round has come (0 in a picture)."""
    return 0.0 if anim.t() is None else anim.t() * anim.per_loop(s)


def _pick(rng, dark_first=False):
    return rng.choice(LOOPS)


def _mixed(doc, W, H, plates, inks, bg, mode):
    """The mixed colours of three plates, each edge a hair wider so that no line shows between two of them."""
    _draw_regions(doc, W, H, plates, inks, bg, mode)
    for _n, S in doc.layers:
        for sh in S:
            sh.stroke, sh.width, sh.join = sh.fill, min(W, H) * 0.0005, "round"


def _ground(rng, C, dark, light):
    want = params.get().background
    if want == "white":
        return "#FFFFFF"
    if want == "dark":
        return rng.choice(dark)
    if want == "light":
        return rng.choice(light)
    return rng.choice(dark + light)


# ---------------------------------------------------------------- balls
def ball_field(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    nm, C = _pick(rng)
    bg = _ground(rng, C, ["#000000", "#07070C", "#0A0A1E"], ["#FFF4E4", "#F0385A", "#2A4BE8", "#FFD23A", "#F7C8DC"]) if rng.random() < 0.45 or params.get().background != "palette" else ch(["#000000", "#07070C"])
    d = m / ch([6, 7, 8, 9])
    way = ch(["rings", "rings", "mirror", "bars", "two", "star", "slant", "cross"])
    lat = ch(["hex", "hex", "square"])
    dy = d * (0.52 if lat == "hex" else 1.0)
    cols, rows = math.ceil(W / d / 2) + 1, math.ceil(H / dy / 2) + 2
    waves, p0, big = v(1.1, 1.9), v(0, 1), v(0.66, 0.84) * (1 if lat == "hex" else 0.86)
    t, hue = _turn(5), _turn(9)
    R = m * 0.72
    a0, arms = v(0, TAU), ch([3, 4, 5, 6])
    B = []
    for j in range(-rows, rows + 1):
        for i in range(-cols, cols + 1):
            x, y = (i + (0.5 if lat == "hex" and j % 2 else 0)) * d, j * dy
            r = math.hypot(x, y) / R
            f = {"rings": r, "mirror": abs(y) / R, "bars": (y + H / 2) / R, "slant": (x * math.cos(a0) + y * math.sin(a0)) / R, "cross": (abs(x) + abs(y)) / R * 0.8,
                 "two": min(math.hypot(x - W * 0.26, y), math.hypot(x + W * 0.26, y)) / R * 1.3 if W > H else min(math.hypot(x, y - H * 0.26), math.hypot(x, y + H * 0.26)) / R * 1.3, "star": r + 0.16 * math.cos(arms * math.atan2(y, x) + a0)}[way]
            s = 0.5 + 0.5 * math.cos(TAU * (f * waves - t + p0))
            z = d * big * (0.045 + 0.955 * s ** 1.25)
            B.append((s, W / 2 + x, H / 2 + y, z, f))
    order = ch(["down", "size"])
    B.sort(key=(lambda b: (round(b[2], 3), b[1])) if order == "down" else (lambda b: b[0]))
    doc = Doc(W, H, bg)
    doc.layer("Balls")
    sg = ch([-1, 1])
    lx, ly = sg * v(0.30, 0.45), -v(0.30, 0.5)
    span, q = v(0.25, 0.7), v(0.28, 0.5)
    for s, x, y, z, f in B:
        if z < m * 0.0012 or not (-z < x < W + z and -z < y < H + z):
            continue
        core, rim = _loop(C, f * span + hue + p0), _loop(C, f * span + hue + p0 + q)
        n = max(3, min(17, round(z / m * 190)))
        for k in range(n):                                                    # from the rim to the light, ring in ring
            u = k / max(1, n - 1)
            e = u ** 0.85
            c = mix(mix(rim, bg, 0.10) if k == 0 else rim, core, min(1.0, e * 1.12))
            if e > 0.72:
                c = mix(c, "#FFFFFF", (e - 0.72) * 0.75)
            doc.add("Balls", Shape(circle(x + lx * z * 0.72 * e, y + ly * z * 0.72 * e, z * (1 - 0.80 * e)), fill=c))
    say = {"rings": "Pulsing In Rings", "mirror": "In Mirrored Waves", "bars": "In Rolling Waves", "two": "In Two Ripples", "star": "In A Star Wave", "slant": "In Slanted Waves", "cross": "In A Diamond Wave"}[way]
    title = f"3D Balls {say}, Halftone Pattern Of Shaded Spheres In {nm} Gradient Colors, Abstract Geometric Optical Art Background"
    inf = _out("ball_field", f"3D Ball Halftone {say}", title, ["3D Ball Halftone Pattern", "Pulsing Sphere Grid", "Gradient Sphere Op Art"], "A lattice of shaded balls that swell and shrink in waves.",
               ["balls", "spheres", "3d", "halftone", "pattern", "gradient", "grid", "wave", "op art", "geometric", "abstract", "colorful", "optical illusion", "kinetic", "dots", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- striped sheets
STRIPE_MOVES = {"auto": "Random", "run": "Colors run along", "both": "Colors run both ways", "slide": "Stripes slide across", "snake": "Bends wander through", "swing": "Sheets swing", "breathe": "Stripes swell and shrink", "surge": "Colors surge in waves",
                "hold": "Sheets stand still, colors run"}


class _Sheets:
    """Striped sheets that lie over one another. Every stripe leaves a point outside the page and bends on its way."""

    def __init__(s, rng, W, H, C, move):
        ch, v = rng.choice, rng.uniform
        s.W, s.H, s.C, s.move = W, H, C, move
        m, s.D = min(W, H), math.hypot(W, H)
        fine = ch([0.022, 0.028, 0.036])
        s.S = []
        for q in range(ch([2, 3, 3, 4])):
            for _try in range(12):
                a = v(0, TAU)
                far = m * v(0.30, 0.62)                                       # so far beyond the edge of the page: the point itself is never seen
                r = min(W / 2 / max(1e-6, abs(math.cos(a))), H / 2 / max(1e-6, abs(math.sin(a)))) + far / max(abs(math.cos(a)), abs(math.sin(a)))
                L = dict(px=W / 2 + math.cos(a) * r, py=H / 2 + math.sin(a) * r, q=q, b1=v(0.35, 0.8) * ch([-1, 1]), b2=v(0.08, 0.2), w1=v(0.55, 0.9), w2=v(1.2, 2.0), p1=v(0, TAU), p2=v(0, TAU), off=v(0, 1), k1=v(0.9, 1.7), k2=ch([3, 5, 7]), side=ch([-1, 1]), drift=ch([-1, 1]))
                L["back"] = math.atan2(H / 2 - L["py"], W / 2 - L["px"])
                x, y = np.meshgrid(np.linspace(0, W, 25), np.linspace(0, H, 25))
                f, r_ = s._where(L, x, y, 0.0)
                if np.abs(f).max() > 2.7:                                     # it would show where the round closes
                    continue
                if q == 0:
                    break
                g = np.sort((f * L["side"]).ravel())
                L["edge"] = float(g[int(v(0.28, 0.72) * (len(g) - 1))])       # each further sheet covers a good part of the page, never all of it
                break
            else:
                L.update(b1=0.3, b2=0.05)
                L.setdefault("edge", 0.0)
            L["n"] = max(24, round(TAU / (fine * v(0.9, 1.5) * 1.6) * 1.25))
            L["n"] += -L["n"] % 11                                            # the colours of the stripes come round again after eleven
            s.S.append(L)

    def _where(s, L, x, y, T):
        """(angle from the middle of the sheet, distance from its point) of places on the page."""
        t, q, m = TAU * T, L["q"], min(s.W, s.H)
        sway = 0.0 if s.move in ("hold",) else 0.05 * m
        px, py = L["px"] + sway * math.sin(t + q * 1.7), L["py"] + sway * math.cos(t + q * 2.3)
        p1, p2, a = L["p1"] + 0.3 * math.sin(t) * (s.move != "hold"), L["p2"] - (t if s.move != "hold" else 0), 0.0
        if s.move == "snake":
            p1, p2 = L["p1"] + L["drift"] * 0.8 * math.sin(t), L["p2"] + L["drift"] * t
        if s.move == "swing":
            a = L["drift"] * 0.24 * math.sin(t + q * 2.1)
        dx, dy = x - px, y - py
        r = np.hypot(dx, dy)
        bend = L["b1"] * np.sin(TAU * L["w1"] * r / s.D * 0.8 + p1) + L["b2"] * np.sin(TAU * L["w2"] * r / s.D + p2)
        f = np.arctan2(dy, dx) - L["back"] - a - bend
        return (f + math.pi) % TAU - math.pi, r

    def edge(s, L, T):
        return L["edge"] + (0.0 if s.move == "hold" else 0.05 * math.sin(TAU * T + L["q"]))

    def _tone(s, L, i, r, T, run):
        """Where in the round of colours the stripe i is at the distance r."""
        w = L["off"] + i * L["k2"] / 11 + L["k1"] * r / s.D
        if s.move == "both":
            return w - run * (1 - 2 * (i % 2))
        if s.move == "surge":
            return w - run + 0.17 * np.sin(TAU * (1.6 * r / s.D - 2 * T))
        if s.move == "slide":
            return w - run * 0.0
        return w - run

    def _dark(s, L, i, T):
        """Near its edge a sheet turns away from the light."""
        e = np.abs((i + 0.5) / L["n"] * TAU - math.pi - L["side"] * s.edge(L, T))
        return 0.38 * np.exp(-np.minimum(e, 1.0) * 16)

    def paint(s, C, w, h, T, turn, runs):
        """The picture itself, every pixel worked out: no steps in the colours."""
        lut = np.array([[int(_loop(C, k / 4096)[i:i + 2], 16) for i in (1, 3, 5)] for k in range(4096)], np.float32)
        lut = (lut + np.roll(lut, 1, 0) + np.roll(lut, -1, 0) + np.roll(lut, 2, 0) + np.roll(lut, -2, 0)) / 5
        z = s.W / w
        out = np.zeros((h, w, 3), np.float32)
        open_ = np.ones((h, w), np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        x, y = (xx + 0.5) * z, (yy + 0.5) * z
        night = np.array([10, 6, 32], np.float32)
        for L in reversed(s.S):
            f, r = s._where(L, x, y, T)
            t = TAU * T
            p1, p2 = (L["p1"] + (L["drift"] * 0.8 * math.sin(t) if s.move == "snake" else 0.3 * math.sin(t) * (s.move != "hold")), L["p2"] + (L["drift"] * t if s.move == "snake" else -t * (s.move != "hold")))
            w1, w2 = TAU * L["w1"] / s.D * 0.8, TAU * L["w2"] / s.D
            slope = np.sqrt(1 / (r * r) + (L["b1"] * w1 * np.cos(w1 * r + p1) + L["b2"] * w2 * np.cos(w2 * r + p2)) ** 2) * z      # how much the angle changes from one pixel to the next
            if L["q"]:
                a = np.clip((s.edge(L, T) - f * L["side"]) / slope + 0.5, 0, 1)
            else:
                a = np.ones_like(r)
            u = (f + math.pi) / TAU * L["n"]
            du = slope / TAU * L["n"]
            if s.move == "slide":
                u = u + L["drift"] * 11 * runs * T
            if s.move == "breathe":                                          # wide and narrow in turn, in waves that wander over the sheet
                k = TAU / 11
                u, du = u + 1.05 * np.sin(k * u - t * 2 * L["drift"]), du * (1 + 1.05 * k * np.cos(k * u - t * 2 * L["drift"]))
            i = np.floor(u)
            g = u - i
            b = np.where(g < 0.5, -1.0, 1.0)
            mix_ = np.clip(0.5 - np.minimum(g, 1 - g) / np.maximum(du, 1e-6), 0, 0.5)[..., None]
            c = lut[(s._tone(L, i, r, T, turn) * 4096).astype(np.int64) % 4096]
            near = lut[(s._tone(L, i + b, r, T, turn) * 4096).astype(np.int64) % 4096]
            c = c * (1 - mix_) + near * mix_
            if L["q"]:
                e = np.abs(s.edge(L, T) - f * L["side"])
                d = (0.42 * np.exp(-np.minimum(e, 1.0) * 14))[..., None]
                c = c * (1 - d) + night * d
            a = a * open_
            out += c * a[..., None]
            open_ = open_ - a
        noise = np.random.default_rng(7).random((h, w, 1), dtype=np.float32) - 0.5
        return np.clip(out + noise + 0.5, 0, 255).astype(np.uint8)

    def shapes(s, doc, C, T, run, fine):
        """The same as flat shapes: along every stripe a new piece wherever the colour has moved on by a hair."""
        last, marks = None, [0.0]
        for k in range(4097):
            c = _loop(C, k / 4096)
            c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
            if last is None:
                last = c
            elif max(abs(a - b) for a, b in zip(c, last)) >= fine:
                marks.append(k / 4096)
                last = c
        marks = np.array(marks)
        W, H, D = s.W, s.H, s.D
        for no, L in enumerate(s.S):
            corners = [math.hypot(x - L["px"], y - L["py"]) for x in (0, W) for y in (0, H)]
            inside = max(0.0, math.hypot(max(0 - L["px"], 0, L["px"] - W), max(0 - L["py"], 0, L["py"] - H)) - 0.06 * min(W, H))
            r0, r1 = inside, max(corners) * 1.03
            geo = np.linspace(r0, r1, 170)
            t = TAU * T
            px, py = L["px"] + (0.0 if s.move == "hold" else 0.05 * min(W, H)) * math.sin(t + L["q"] * 1.7), L["py"] + (0.0 if s.move == "hold" else 0.05 * min(W, H)) * math.cos(t + L["q"] * 2.3)
            p1, p2 = L["p1"] + 0.3 * math.sin(t) * (s.move != "hold"), L["p2"] - t * (s.move != "hold")
            edge = s.edge(L, T) * L["side"] if L["q"] else None
            for i in range(L["n"]):
                f0, f1 = i / L["n"] * TAU - math.pi, (i + 1) / L["n"] * TAU - math.pi
                if edge is not None:                                          # the last stripe ends at the edge of the sheet
                    if L["side"] > 0:
                        f1 = min(f1, edge)
                    else:
                        f0 = max(f0, edge)
                    if f1 <= f0:
                        continue
                w0 = s._tone(L, i, 0.0, T, run)
                lo, hi = w0 + L["k1"] * r0 / D, w0 + L["k1"] * r1 / D
                M = np.concatenate([marks + k for k in range(math.floor(lo), math.floor(hi) + 1)])
                M = (M[(M > lo) & (M < hi)] - w0) / L["k1"] * D
                R = np.unique(np.concatenate([geo, M]))
                A = L["back"] + L["b1"] * np.sin(TAU * L["w1"] * R / D * 0.8 + p1) + L["b2"] * np.sin(TAU * L["w2"] * R / D + p2)
                ax, ay, bx, by = px + R * np.cos(A + f0), py + R * np.sin(A + f0), px + R * np.cos(A + f1), py + R * np.sin(A + f1)
                gone = np.zeros(len(R), bool)
                for up in s.S[no + 1:]:                                       # what lies under the next sheet is left out
                    over = np.ones(len(R), bool)
                    for X, Y in ((ax, ay), (bx, by)):
                        f, _r = s._where(up, X, Y, T)
                        over &= f * up["side"] < s.edge(up, T) - 0.02
                    gone |= over
                pad = 0.004 * min(W, H)
                see = (np.maximum(ax, bx) > -pad) & (np.minimum(ax, bx) < W + pad) & (np.maximum(ay, by) > -pad) & (np.minimum(ay, by) < H + pad)
                cuts = np.searchsorted(R, np.concatenate([[r0], M, [r1]]))
                d = 0.42 * math.exp(-min(abs((f0 + f1) / 2 - edge), 1.0) * 14) if edge is not None else 0.0
                for a, b in zip(cuts[:-1], cuts[1:]):
                    if b <= a or gone[a:b + 1].all() or not see[max(0, a - 1):b + 2].any():
                        continue
                    c = _loop(C, w0 + L["k1"] * (R[a] + R[b]) / 2 / D)
                    if d > 0.004:
                        c = mix(c, "#0A0620", d)
                    doc.add("Cloth", Shape(polygon(list(zip(ax[a:b + 1], ay[a:b + 1])) + list(zip(bx[a:b + 1], by[a:b + 1]))[::-1]), fill=c))


def stripe_cloth(rng, W, H, pal=None, paint=True):
    ch, m = rng.choice, min(W, H)
    nm, C = _pick(rng)
    own = picks.get("back") if paint else []
    if own:
        C, nm = [q for c in own for q in ([c] if len(own) > 2 else [c, mix(c, "#FFFFFF", 0.62), mix(c, "#0A0620", 0.72)])], picks.name(own)
        if picks.one("page"):
            C.append(picks.one("page"))
    move = params.get().stripe_move if paint else "run"
    by_chance = ch(["run", "both", "slide", "slide", "snake", "swing", "breathe", "surge", "hold"])
    move = by_chance if paint and move not in STRIPE_MOVES or move == "auto" else move
    if paint:
        params.note(stripe_move=move)
    T, live = anim.t() or 0.0, anim.t() is not None
    S = _Sheets(rng, W, H, C, move)
    doc = Doc(W, H, C[0])
    doc.layer("Cloth")
    run, runs = _turn({"both": 14, "slide": 40, "surge": 11}.get(move, 10)), anim.per_loop(9)
    if live and paint:
        for i, c in enumerate(C):                                             # its colours, so that a change of colours reaches the painting too
            doc.add("Cloth", Shape(polygon([(i * m / 40 + T * m / 90, 0), ((i + 1) * m / 40 + T * m / 90, 0), ((i + 1) * m / 40, m / 40), (i * m / 40, m / 40)]), fill=c))
        L = doc.layers[0][1]

        def look(w, h):
            from PIL import Image
            k = min(1.0, 1440 / min(w, h))
            im = Image.fromarray(S.paint([q.fill for q in L[:len(C)]], round(w * k), round(h * k), T, run, runs))
            return im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
        doc.paint = look
    else:
        S.shapes(doc, C, T, run, 3 if paint else 6)
        seal(doc, W, H)
        for _n, Q in doc.layers:                                              # a little more, so that no line shows between two pieces
            for sh in Q:
                sh.width = m * (0.0008 if paint else 0.0014)
    title = f"Folded Striped Cloth In {nm} Gradient Colors, Bent Overlapping Stripes, Hypnotic Op Art Background, Colorful Flowing Lines Abstract"
    inf = _out("stripe_cloth", "Folded Rainbow Stripes", title, ["Folded Gradient Stripes", "Hypnotic Striped Cloth", "Colorful Op Art Folds"], "Striped sheets, bent and laid over one another, with colours that run along every stripe.",
               ["stripes", "folds", "op art", "gradient", "colorful", "lines", "flow", "curves", "hypnotic", "abstract", "psychedelic", "wave", "fabric", "optical illusion", "kinetic", nm.lower()], C[:3], C[0])
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- flowers
def _egg(doc, L, x, y, a, l, w, light, shade, core, rim, n):
    """A round petal: ellipse in ellipse, from the rim to the light."""
    ca, sa = math.cos(a), math.sin(a)
    for k in range(n):
        u = k / max(1, n - 1)
        e = u ** 0.8
        s = 1 - 0.86 * e
        cx, cy = x + light[0] * w * 0.42 * e, y + light[1] * w * 0.42 * e
        c = mix(mix(rim, shade, 0.35), rim, min(1, e * 3)) if e < 0.33 else mix(rim, core, (e - 0.33) / 0.67)
        P = [(cx + (l * s * math.cos(z)) * ca - (w * s * math.sin(z)) * sa, cy + (l * s * math.cos(z)) * sa + (w * s * math.sin(z)) * ca) for z in (TAU * i / 30 for i in range(30))]
        doc.add(L, Shape(polygon(P), fill=c))


def _bloom(doc, big, x, y, R, C, L, sway, base, thick, spin, run, seed):
    """One flower: a stem from base up to (x, y), and rings of petals round the middle."""
    v = lambda a, b: a + (b - a) * seed.random()
    # the stem, as a tube of short pieces
    x += sway * R * 0.55
    bx, by = base
    c1, c2 = (bx + v(-0.6, 0.6) * R - sway * R * 0.5, by - (by - y) * 0.38), (x + v(-0.8, 0.8) * R - sway * R * 0.9, y + (by - y) * 0.36)
    pts = []
    N = 110
    for i in range(N + 1):
        t = i / N
        pts.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in zip((bx, by), c1, c2, (x, y + R * 0.12))))
    off, span = v(0, 1), v(0.7, 1.3)
    strips = 17
    for k in range(strips):
        f0, f1 = -1 + 2 * k / strips, -1 + 2 * (k + 1) / strips
        z = (f0 + f1) / 2
        lit = max(0.0, 1 - abs(z - L[0] * 0.55) * 1.05)
        for i in range(N):
            (ax, ay), (cx, cy) = pts[i], pts[i + 1]
            d = math.hypot(cx - ax, cy - ay) or 1
            nx, ny = -(cy - ay) / d * thick, (cx - ax) / d * thick
            c = _loop(C, off + span * i / N - run)
            c = mix(mix(c, "#0A0A2A", 0.42 * (1 - lit)), "#FFFFFF", 0.34 * lit ** 3)
            e = 1.12
            doc.add("Flower", Shape(polygon([(ax + nx * f0 * e, ay + ny * f0 * e), (cx + nx * f0 * e, cy + ny * f0 * e), (cx + nx * f1 * e, cy + ny * f1 * e), (ax + nx * f1 * e, ay + ny * f1 * e)]), fill=c))
    # the petals: a bowl seen from a little above, the far ones first
    flat, tip = v(0.52, 0.72), 0.12 * sway
    rings = [(1.0, seed.choice([13, 14, 16]), 0.36, 0.20), (0.62, seed.choice([9, 10, 11]), 0.27, 0.15), (0.32, seed.choice([6, 7]), 0.17, 0.10)][:seed.choice([2, 3, 3])]
    hue, a0 = v(0, 1), v(0, TAU)
    P = []
    for q, (rr, n, l, w) in enumerate(rings):
        for i in range(n):
            a = a0 + q * 0.3 + TAU * i / n + spin
            P.append((q, math.sin(a), a, rr, l, w))
    P.sort(key=lambda p: (p[0], p[1]))
    for q, sn, a, rr, l, w in P:
        ex, ey = math.cos(a) * rr * R * 0.72, math.sin(a) * rr * R * 0.72 * flat
        px, py = x + ex * math.cos(tip) - ey * math.sin(tip), y + ex * math.sin(tip) + ey * math.cos(tip) - q * R * 0.03
        an = math.atan2(math.sin(a) * flat, math.cos(a)) + tip
        ln = R * l * math.hypot(math.cos(a), math.sin(a) * (flat + 0.16))
        wd = R * w * (1.0 + 0.30 * abs(math.sin(a)))
        f = hue + (0.5 + 0.5 * math.cos(a - 0.9)) * 0.42 + q * 0.17 - run * 1.0
        core, rim = _loop(C, f), _loop(C, f + 0.13)
        _egg(doc, "Flower", px, py, an, ln, wd, L, "#0A0A2A", mix(core, "#FFFFFF", 0.16), rim, max(8, min(26, round(R / big * 70))))
    _egg(doc, "Flower", x, y - R * 0.06, 0, R * 0.15, R * 0.12, L, "#0A0A2A", _loop(C, hue + 0.55 - run), _loop(C, hue + 0.7 - run), 10)


def color_flower(rng, W, H, pal=None, loops=None):
    import random
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    nm, C = _pick(rng) if loops is None else ch(loops)
    bg = _ground(rng, C, ["#0B0B1E", "#10203A"], ["#D3DCEE", "#F4E4D8", "#FFD9E6", "#DDF0E4", "#FFE9A8", "#C9C0F2"])
    doc = Doc(W, H, bg)
    doc.layer("Flower")
    L = (ch([-1, 1]) * 0.6, -0.75)
    lay = ch(["one", "one", "three", "row", "meadow"])
    run = _turn(9)
    S = []
    if lay == "one":
        S = [(W / 2, H * 0.42, m * 0.42, 0.05)]
    elif lay == "three":
        S = [(W * (0.5 + s * (0.27 if A > 1 else 0.25)), H * (0.40 + abs(s) * 0.13 * s), m * (0.25 if A > 1 else 0.21) * (1 if s else 1.15), 0.05) for s in (-1, 1, 0)]
    elif lay == "row":
        n = max(3, round(A * 2.6))
        S = [(W * (i + 0.62) / (n + 0.24), H * (0.34 + (0.16 if i % 2 else 0)), min(W / n * 0.50, m * 0.3), 0.055) for i in range(n)]
    else:
        n = round(9 * max(A, 1 / A) ** 0.6)
        for i in range(400):
            q = (v(0.09, 0.91) * W, v(0.12, 0.86) * H, m * v(0.10, 0.16), 0.055)
            if all(math.hypot(q[0] - a, (q[1] - b) * 1.15) > (q[2] + c) * 1.02 for a, b, c, _d in S):
                S.append(q)
                if len(S) >= n:
                    break
        S.sort(key=lambda q: q[1])
    for i, (x, y, R, th) in enumerate(S):
        r2 = random.Random(rng.randrange(1 << 30))
        sway = 0.0 if anim.t() is None else math.sin(TAU * (_turn(5) + i * 0.21))
        D = C if lay != "row" or i % 2 == 0 else C[::-1]
        _bloom(doc, m, x, y, R, D, L, sway * 0.55, (x + r2.uniform(-0.5, 0.5) * R, H + R * 0.2), R * th * 2, 0.0, run, r2)
    for _n, Q in doc.layers:
        for sh in Q:
            if not sh.stroke:
                sh.stroke, sh.width, sh.join = sh.fill, m * 0.0006, "round"
    title = f"Colorful 3D Flower{'s' if len(S) > 1 else ''} With Round Gradient Petals In {nm} Colors, Glossy Plastic Daisy On A Curved Stem, Modern Abstract Botanical Illustration"
    inf = _out("color_flower", "Glossy Gradient Flowers", title, ["Glossy 3D Gradient Flower", "Color Shifting Daisy", "Modern Plastic Bloom"], "Round flowers with glossy petals, over which one colour after another passes.",
               ["flower", "3d", "gradient", "petals", "daisy", "glossy", "plastic", "stem", "botanical", "modern", "abstract", "colorful", "spring", "bloom", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- light that does not quite meet
def _band(P, w, closed=False):
    """A line as an area, w wide."""
    c = pc.PyclipperOffset(2.0, SC * 0.25)
    c.AddPath([(int(x * SC), int(y * SC)) for x, y in P], pc.JT_ROUND, pc.ET_CLOSEDLINE if closed else pc.ET_OPENROUND)
    return c.Execute(w / 2 * SC)


FIGURES = {"globe": "Turning Line Globe", "vortex": "Spiral Vortex", "rings": "Tilting Rings", "burst": "Ray Burst", "checks": "Checker Ball", "nest": "Nested Polygons", "bow": "Hourglass Of Lines", "tiles": "Grid Of Squares", "moire": "Interference Circles", "waves": "Wave Of Lines"}


def _figure(kind, S, A, a, R):
    """The figure round (0, 0), R large, turned by a: rings of clipper polygons. S: its own numbers."""
    w = R * S["w"]
    out = []
    if kind == "globe":
        n, tilt = S["n"], S["tilt"]
        ct, st = math.cos(tilt), math.sin(tilt)
        for i in range(n):                                                    # circles through the poles, turned
            b = math.pi * i / n + a * math.pi / n * S["dir"] * 2
            P = []
            for j in range(72):
                z = TAU * j / 72
                x, y, d = math.sin(z) * math.cos(b), math.cos(z), math.sin(z) * math.sin(b)
                P.append((R * x, R * (y * ct - d * st)))
            out += _band([(x * S["c"] - y * S["s"], x * S["s"] + y * S["c"]) for x, y in P], w, True)
        out += _band([(R * math.cos(TAU * j / 90), R * math.sin(TAU * j / 90)) for j in range(90)], w, True)
    elif kind == "vortex":
        n = S["n"] + 3
        for i in range(n):
            f = ((i + a) % n) / n
            if f > 0.74:
                continue
            b = S["b"] + S["dir"] * TAU * 0.9 * f
            r = R * (1 - f) ** 1.15
            c = (R - r) * 0.70                                                # one inside the other, the middle running round
            out += _band([(c * math.cos(b) + r * math.cos(TAU * j / 80), c * math.sin(b) + r * math.sin(TAU * j / 80)) for j in range(80)], w * (0.25 + 0.95 * (1 - f)) * min(1.0, f * n + 0.02, (0.74 - f) * n * 0.6 + 0.02), True)   # a new one grows in at the outside
    elif kind == "rings":
        for i in range(S["n"]):
            f = 0.24 + 0.76 * (i + 1) / S["n"]
            b = a * TAU + f * 1.7
            sq = math.cos(b)
            an = f * (0.8 + 3.0 * S["tilt"]) + S["tilt"]
            out += _band([((lambda x, y: (x * math.cos(an) - y * math.sin(an), x * math.sin(an) + y * math.cos(an)))(R * f * math.cos(TAU * j / 90), R * f * sq * math.sin(TAU * j / 90))) for j in range(90)], w, True)
    elif kind == "burst":
        n = S["n"] * 2
        for i in range(n):
            b = TAU * (i + a) / n
            r0, r1 = R * 0.22, R * (0.72 + 0.28 * math.cos(b * S["k"] + TAU * a * 0))
            h = math.pi / n * 0.46
            out += _polys([[(r0 * math.cos(b - h), r0 * math.sin(b - h)), (r1 * math.cos(b - h), r1 * math.sin(b - h)), (r1 * math.cos(b + h), r1 * math.sin(b + h)), (r0 * math.cos(b + h), r0 * math.sin(b + h))]])
    elif kind == "checks":
        n, k = S["n"] // 2 * 2, 10
        ct, st = math.cos(S["tilt"]), math.sin(S["tilt"])
        for i in range(n):
            for j in range(k):
                if (i + j) % 2:
                    continue
                P, front = [], 0
                b0, b1 = TAU * (i + a * 2) / n, TAU * (i + 1 + a * 2) / n
                c0, c1 = math.pi * j / k, math.pi * (j + 1) / k
                for u, q in [(b0 + (b1 - b0) * e / 5, c0) for e in range(6)] + [(b1, c0 + (c1 - c0) * e / 4) for e in range(1, 5)] + [(b1 + (b0 - b1) * e / 5, c1) for e in range(1, 6)] + [(b0, c1 + (c0 - c1) * e / 4) for e in range(1, 4)]:
                    x, y, d = math.sin(q) * math.cos(u), math.cos(q), math.sin(q) * math.sin(u)
                    y, d = y * ct - d * st, y * st + d * ct
                    if d < 0:                                                 # behind: held at the edge
                        z = math.hypot(x, y) or 1e-9
                        x, y = x / z, y / z
                    else:
                        front += 1
                    P.append((R * (x * S["c"] - y * S["s"]), R * (x * S["s"] + y * S["c"])))
                if front:
                    out += _polys([P])
    elif kind == "nest":
        n, k = S["n"], S["k"]
        for i in range(n):
            f = ((i + a) % n) / n
            b = S["b"] + (1 - f) * S["dir"] * 1.5
            out += _band([(R * f * math.cos(b + TAU * j / k), R * f * math.sin(b + TAU * j / k)) for j in range(k)], w * (0.4 + f) * min(1.0, (1 - f) * n + 0.02), True)
    elif kind == "bow":
        n = S["n"] * 2
        for i in range(n):
            y = -1 + 2 * (i + 0.5) / n
            x = 0.16 + 0.84 * abs(math.sin(math.pi * (y * 0.5) + 0.35 * math.sin(TAU * a + y * 2.5))) ** 1.1
            out += _band([(-R * x, R * y), (R * x, R * y)], w)
    elif kind == "tiles":
        n = S["k"] + 1
        ex, ey = (math.ceil(max(1, A) * n / 2) + 1, math.ceil(max(1, 1 / A) * n / 2) + 1) if S["wide"] else (n // 2, n // 2)
        for i in range(-ex, ex + 1):
            for j in range(-ey, ey + 1):
                x, y = i * 2 / n, j * 2 / n
                z = (0.36 + 0.30 * math.sin(TAU * a + math.hypot(x, y) * 4.2)) / n * 1.25
                b = S["tilt"] + 0.5 * math.sin(TAU * a + (x + y) * 1.4)
                out += _polys([[(R * (x + z * math.cos(b + math.pi / 4 + q * math.pi / 2) * 1.2), R * (y + z * math.sin(b + math.pi / 4 + q * math.pi / 2) * 1.2)) for q in range(4)]])
    elif kind == "moire":
        for s in (-1, 1):
            x0, y0 = s * R * 0.16 * math.cos(TAU * a), s * R * 0.16 * math.sin(TAU * a)
            for i in range(1, S["n"] + 1):
                r = R * 0.86 * i / S["n"]
                out += _band([(x0 + r * math.cos(TAU * j / 80), y0 + r * math.sin(TAU * j / 80)) for j in range(80)], w * 0.8, True)
    else:
        for i in range(S["n"]):
            y = -1 + 2 * (i + 0.5) / S["n"]
            out += _band([(R * x * (max(1.25, A * 1.35) if S["wide"] else 1.0), R * (y * 0.78 + 0.22 * math.sin(3.0 * x + y * 2.2 + TAU * a) * math.cos(1.5 * x))) for x in (-1 + 2 * j / 80 for j in range(81))], w)
    return _union(out)


def light_lines(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    kind = ch(list(FIGURES))
    want = params.get().background
    paper = want in ("white", "light") or (want == "palette" and rng.random() < 0.2)
    bg = ch(["#FFFFFF", "#F6F1E6"]) if paper else ch(["#000000", "#07070B", "#0A0A14"])
    inks = ["#00AEEF", "#EC008C", "#FFE600"] if paper else ch([["#FF1E1E", "#1EFF3C", "#2A3CFF"], ["#FF1E1E", "#1EFF3C", "#2A3CFF"], ["#FF2A4A", "#28E0C8", "#FFE24A"], ["#FF3C28", "#19D3FF", "#5A3CFF"]])
    lay = ch(["one", "one", "one", "row", "grid", "grid"])
    kinds = [kind]
    if lay != "one":                                                          # a set: every figure another one
        kinds = [k for k in FIGURES if k not in ("tiles", "waves")]
        rng.shuffle(kinds)
    spots = [(W / 2, H / 2, m * 0.455)]
    if lay == "row":
        n = 3 if A > 1.3 else 2
        spots = [(W * (i + 0.5) / n, H / 2, min(W / n * 0.42, H * 0.4)) for i in range(n)] if A > 0.9 else [(W / 2, H * (i + 0.5) / 3, min(H / 3 * 0.42, W * 0.4)) for i in range(3)]
    elif lay == "grid":
        nx = max(2, round(2.4 * max(1, A)))
        ny = max(2, round(nx / A))
        z = min(W / nx, H / ny)
        spots = [(W / 2 + (i - (nx - 1) / 2) * z, H / 2 + (j - (ny - 1) / 2) * z, z * 0.40) for j in range(ny) for i in range(nx)]
    z = v(0, TAU)
    S = {"n": ch([9, 11, 13]) if lay != "grid" else 7, "w": (0.034 if lay != "grid" else 0.055) * v(0.75, 1.3), "tilt": v(0.25, 0.8), "dir": ch([-1, 1]), "b": v(0, TAU), "k": ch([3, 4, 5, 6]), "wide": lay == "one", "c": math.cos(z), "s": math.sin(z)}
    turn = lambda kind: _turn({"globe": 3.0, "vortex": 1.2, "nest": 1.4, "burst": 1.6, "checks": 3.0}.get(kind, 7)) % 1.0
    slip, a0 = v(0.03, 0.055), v(0, TAU) + TAU * _turn(7)
    grow = v(0.0, 0.06)
    plates = [[], [], []]
    lag = v(0.02, 0.07)
    for q, (x, y, R) in enumerate(spots):
        for k in range(3):
            kd = kinds[q % len(kinds)]
            P = _figure(kd, S, A, turn(kd) + (lag * (k - 1) if kd not in ("globe", "vortex", "nest", "burst", "checks") else 0.0) + (0.13 if kd == "rings" else 0), R)
            g = 1 + grow * (k - 1)
            dx, dy = x + R * slip * (k - 1) * math.cos(a0), y + R * slip * (k - 1) * math.sin(a0)
            plates[k] += [[(int(px * g + dx * SC), int(py * g + dy * SC)) for px, py in r] for r in P]
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    plates = [_clip(p, page, AND) for p in plates]
    doc = Doc(W, H, bg)
    _mixed(doc, W, H, plates, inks, bg, "multiply" if paper else "screen")
    nm = FIGURES[kind] if lay == "one" else "Set Of Geometric Line Shapes"
    title = f"{nm} In {'Cyan Magenta Yellow Ink' if paper else 'Red Green Blue Light'}, Chromatic Aberration Line Art, Split Color Geometric Shape, Retro Futuristic Abstract"
    inf = _out("light_lines", f"{nm} In Split Light", title, [f"{nm} RGB Line Art", "Chromatic Aberration Shape", "Split Light Geometry"], "A figure of lines in three colours of light that do not quite meet: white where all three do.",
               ["rgb", "chromatic aberration", "lines", "geometric", "glitch", "line art", "retro", "futuristic", "y2k", "light", "optical", "abstract", "sphere" if kind in ("globe", "checks") else kind, "minimal"], inks, bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- glass
MISTS = [("Ember", "#E8E2E4", ["#E8322A", "#FF8A2A", "#1A0A14", "#3A5BE8"]), ("Dusk", "#D9C8C8", ["#3A2AD8", "#E8284A", "#1A0F3A", "#8A6AF0"]), ("Aurora", "#0A0A1A", ["#1FD8A8", "#2A5BFF", "#C83AE8", "#0F2A6A"]), ("Peach", "#FFE3CF", ["#FF6A5A", "#FFB04A", "#C83A8A", "#FFFFFF"]),
         ("Lagoon", "#CFE8EE", ["#0F7A9A", "#1FC8B8", "#0A2A5A", "#FFD27A"]), ("Neon Night", "#07060F", ["#FF2A8A", "#5A2AFF", "#19D3FF", "#1A0A3A"]), ("Orange", "#FF9A1E", ["#FF3A1E", "#1A1AC8", "#2A0A2A", "#FFE0A8"]), ("Berry", "#F3D8EA", ["#A01F8A", "#FF5A7A", "#3A1A7A", "#FFC0A8"])]
CUPS = [("Teal And Violet", "#F8FBFA", ["#06C2C4", "#5A2AA8", "#06C2C4", "#B02AB4"]), ("Teal And Violet", "#FFFFFF", ["#12B8C0", "#3E2690", "#7FE0DC", "#A02CB0"]), ("Teal And Violet Night", "#0E0A22", ["#0FC8C8", "#5A2AC8", "#0FC8C8", "#D038C0"])]
MISTS = _wb.later(MISTS, CUPS + CUPS)                                         # (added later: older designs keep their colours)
KINDS = _wb.later(["ribs", "ribs", "across", "tiles", "tiles", "drops", "rings", "slant", "waves"], ["zigzag", "zigzag", "zigzag", "zigzag across", "zigzag across"])
GLASS = {"zigzag": "Zigzag Ribbed Glass", "zigzag across": "Chevron Glass", "ribs": "Ribbed Glass", "across": "Horizontal Blinds Glass", "tiles": "Tiled Glass", "drops": "Pebbled Glass", "rings": "Rippled Ring Glass", "slant": "Slanted Reeded Glass", "waves": "Wavy Glass"}


def ribbed_glass(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    want = params.get().background
    P = [q for q in MISTS if (luminance(q[1]) < 0.05 if want == "dark" else luminance(q[1]) > 0.5 if want in ("white", "light") else True)] or MISTS
    nm, bg, C = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    kind = ch(KINDS)
    px = max(min(W, H) / 310, math.sqrt(W * H / 140000))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    m = min(cols, rows)
    Y, X = np.mgrid[0:rows, 0:cols].astype(float) + 0.5
    X, Y = X / m, Y / m
    w, h = cols / m, rows / m
    g = 1 / ch([9, 12, 16] if kind not in ("tiles", "drops") else [12, 16, 20])
    # where the glass lets us see: each rib shows a wide view squeezed into its breadth
    pull = v(1.6, 3.0)
    side = np.zeros_like(X)

    def rib(q):
        u = q / g - np.floor(q / g) - 0.5
        return u * g * pull * 1.6, u
    if kind in ("zigzag", "zigzag across"):                                   # ribs that fold to and fro, with a crease at every turn
        a, b = (X, Y) if kind == "zigzag" else (Y, X)
        long_, deep = ch([0.16, 0.22, 0.30]), v(0.07, 0.13)
        z = b / long_
        saw = 2 * np.abs(z - np.floor(z + 0.5)) * 2 - 1                       # -1 .. 1, straight between the turns
        way = np.where((z - np.floor(z)) < 0.5, 1.0, -1.0)
        d, u = rib(a + deep * saw)
        k = 1 / math.hypot(1, 4 * deep / long_)                               # it looks away across the rib, so the picture breaks at every turn
        da, db = d * k, d * way * math.sqrt(1 - k * k)
        sx, sy = (X + da, Y + db) if kind == "zigzag" else (X + db, Y + da)
        side = np.clip(u * 0.85 + 0.10 * way, -0.5, 0.5)
    elif kind in ("ribs", "slant", "waves"):
        an = 0 if kind != "slant" else ch([-1, 1]) * v(0.4, 0.8)
        q = X * math.cos(an) + Y * math.sin(an) + (0.05 * np.sin(Y * 7 + 1) if kind == "waves" else 0)
        d, u = rib(q)
        sx, sy = X + d * math.cos(an), Y + d * math.sin(an)
        side = u
    elif kind == "across":
        d, u = rib(Y)
        sx, sy = X, Y + d
        side = u
    elif kind == "tiles":
        d, u = rib(X)
        e, z = rib(Y)
        sx, sy = X + d, Y + e
        side = np.where(np.abs(u) > np.abs(z), u, z)
    elif kind == "drops":
        r2 = np.floor(Y / (g * 0.87)).astype(int) % 2
        u = (X / g + 0.5 * r2) % 1.0 - 0.5
        z = (Y / (g * 0.87)) % 1.0 - 0.5
        k = np.clip(1 - (u * u + z * z) * 3.4, 0, 1)
        sx, sy = X - u * g * 4.5 * k, Y - z * g * 4.5 * k
        side = (u + z) * 0.75
    else:
        cx, cy = w * v(0.35, 0.65), h * v(0.35, 0.65)
        r = np.hypot(X - cx, Y - cy) + 1e-6
        d, u = rib(r)
        sx, sy = X + (X - cx) / r * d, Y + (Y - cy) / r * d
        side = u
    # what lies behind: soft colours that drift
    how = ch(["blobs", "blobs", "ball", "bands"])
    T = TAU * _turn(10)
    F = [np.full(X.shape, 0.55)]
    if how == "ball":
        cx, cy, R = w / 2 + 0.05 * math.sin(T), h / 2 + 0.04 * math.cos(T), 0.40
        z = np.hypot(sx - cx, sy - cy) / R
        inside = 1 / (1 + np.exp((z - 1) * 14))
        F[0] = 1.05 * (1 - inside) + 0.02
        for i in range(len(C)):
            a = TAU * i / len(C) + T
            F.append(inside * 1.5 * np.exp(-((sx - cx - 0.27 * math.cos(a)) ** 2 + (sy - cy - 0.27 * math.sin(a)) ** 2) / 0.055))
    else:
        for i in range(len(C)):
            t = 0.0
            for _ in range(2 if how == "blobs" else 1):
                a, b, p, q, s = v(0.15, 0.85) * w, v(0.15, 0.85) * h, v(0, TAU), v(0, TAU), v(0.16, 0.30)
                x, y = a + 0.13 * math.sin(T + p), b + 0.13 * math.cos(T + q)
                t = t + (np.exp(-((sx - x) ** 2 + (sy - y) ** 2) / (s * s)) if how == "blobs" else np.exp(-((sy - y + 0.18 * np.sin(sx * 2.4 + p + math.sin(T))) ** 2) / (s * s * 0.35)))
            F.append(1.5 * t)
    F = np.stack(F) ** 1.8
    F /= F.sum(0)
    # light in the glass: every rib bright on one side and dark on the other
    light, dark = np.clip(side * 2, 0, 1) ** 2.2 * 0.42, np.clip(-side * 2, 0, 1) ** 2.2 * 0.40
    F = np.concatenate([F * (1 - light - dark), light[None], dark[None]])
    pal_ = [None, bg] + C + ["#FFFFFF" if luminance(bg) > 0.05 else mix(bg, "#C8D0FF", 0.42), "#07060F" if luminance(bg) < 0.05 else mix(bg, "#14102A", 0.48)]
    # one colour for each pixel: as often as it has a part in the mix there
    th = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))[:rows, :cols] * 0.996 + 0.002
    L = [luminance(c) for c in pal_[1:]]
    order = np.argsort(L)                                                     # from dark to light, so neighbours in the dither are near in tone
    acc = np.cumsum(F[order], 0)
    pick = (th[None] > acc).sum(0).clip(0, len(order) - 1)
    idx = np.array(order)[pick] + 1
    doc = Doc(W, H, bg)
    idx[idx == 1] = 0
    _pixels(doc, "Glass", idx, px, pal_, W, H)
    say = {"blobs": "Soft Drifting Colors", "ball": "A Glowing Ball", "bands": "Flowing Color Bands"}[how]
    title = f"{say} Behind {GLASS[kind]}, {nm} Gradient, Dithered Blurry Refraction, Modern Abstract Background, Frosted Fluted Texture"
    inf = _out("ribbed_glass", f"{GLASS[kind]} Gradient", title, [f"{GLASS[kind]} Gradient", "Fluted Glass Color Blur", "Refracted Gradient Art"], "Soft drifting colours seen through ribbed, tiled or rippled glass.",
               ["glass", "ribbed", "fluted", "reeded", "refraction", "gradient", "blur", "frosted", "dither", "abstract", "modern", "soft", "colorful", "distortion", "texture", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- letters
PARTY = ["#FF5FC0", "#2FC4FF", "#FFD62E", "#10C46A", "#FF3A1E", "#7A1FFF", "#FF8A2A", "#8FC8FF"]
SAY = ["HELLO", "YES YES", "GOOD DAY", "OH WOW", "PARTY", "SUNDAY", "FUN FUN", "LETS GO", "HAPPY", "SUPER", "STAY WILD", "SO GOOD", "DANCE", "WEEKEND", "BIG LOVE", "FRESH", "SUMMER", "PLAY", "HEY YOU", "OK COOL", "MORE JOY", "BE KIND"]
SAY = _wb.plus(SAY, _wb.fit(_wb.HAPPY, 13), _wb.fit(_wb.SHORT, 9))


def _outline(P, step, on=0.0):
    """Places along the outer edges, step apart: (x, y, nx, ny)."""
    out = []
    for r in P:
        L = [math.hypot(r[(i + 1) % len(r)][0] - p[0], r[(i + 1) % len(r)][1] - p[1]) for i, p in enumerate(r)]
        tot = sum(L)
        n = max(6, round(tot / step))
        s, i, acc = tot / n, 0, 0.0
        for k in range(n):
            t = (k + on) * s
            while i < len(L) - 1 and acc + L[i] < t:
                acc += L[i]
                i += 1
            f = (t - acc) / max(1e-9, L[i])
            a, b = r[i], r[(i + 1) % len(r)]
            d = max(1e-9, L[i])
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, (b[1] - a[1]) / d, -(b[0] - a[0]) / d, k))
    return out


def _cut(cuts, i, q):
    """The cut of letter i: narrow letters full of corners get no spikes."""
    c = cuts[i % len(cuts)]
    return {"zigzag": "bars", "sun": "dots", "bumps": "inline", "scallop": "split"}.get(c, c) if q in "MWN&" else {"zigzag": "scallop", "sun": "bumps"}.get(c, c) if q in "AKRXV4" else c


def party_letters(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    word = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:24].strip() or ch(SAY)
    want = params.get().background
    bg = "#FFFFFF" if want == "white" else ch(["#0A0A0C", "#101024"]) if want == "dark" else "#F6EDE0" if want == "light" else ch(["#F6EDE0", "#F6EDE0", "#0A0A0C", "#0A0A0C", "#10C46A", "#FF5FC0", "#FFD62E", "#2FC4FF"])
    dark = luminance(bg) < 0.1
    ink = "#0A0A0C" if not dark else "#F6EDE0"
    cols = [c for c in PARTY if sum(abs(int(c[i:i + 2], 16) - int(bg[i:i + 2], 16)) for i in (1, 3, 5)) > 150]
    rng.shuffle(cols)
    key = ch(["montserrat_bold", "fredoka", "montserrat_bold", "bebas"])
    deep = ch(["black", "black", "color", "none"]) if not dark else ch(["color", "color", "none"])
    lines = word.split()
    if A < 0.9:
        lines = [t[i:i + k] for t in lines for k in (len(t) if len(t) < 5 else math.ceil(len(t) / 2),) for i in range(0, len(t), k)]
    elif A > 1.5 and len(lines) == 1 and len(word) > 7:
        lines = [word[:math.ceil(len(word) / 2)], word[math.ceil(len(word) / 2):]]
    gap = 0.075
    wid = lambda t: sum(_letter(q, key)[1] / 1000 for q in t) + gap * (len(t) - 1)
    room, wide = H * 0.80, W * 0.84
    hs = [wide / wid(t) for t in lines]
    k = room / (sum(hs) + 0.10 * sum(hs[:-1]))
    if k < 1:
        sx = min(1.5, 1 / k)
        hs = [q * k for q in hs]
        hs = [min(q, wide / wid(t) / 1.0) for q, t in zip(hs, lines)]
        sx = [min(sx, wide / (wid(t) * q)) for q, t in zip(hs, lines)]
    else:
        z = min(k, 1.7)
        hs, sx = [q * z for q in hs], [1 / z] * len(lines)
    y = (H - sum(hs) - 0.10 * sum(hs[:-1])) / 2
    cuts = ["plain", "scallop", "zigzag", "inline", "bars", "bumps", "split", "dots", "sun", "steps"]
    rng.shuffle(cuts)
    doc = Doc(W, H, bg)
    for L in ("Sparks", "Depth", "Letters"):
        doc.layer(L)
    T = anim.t()
    run = _turn(3)
    letters, i = [], 0
    for t, h, s in zip(lines, hs, sx):
        x = (W - wid(t) * h * s) / 2
        for q in t:
            P, w = _letter(q, key)
            hop = 0.0 if T is None else -0.045 * h * max(0.0, math.sin(TAU * (_turn(2.5) - i * 0.09)))
            P = [[(px / SC / 1000 * h * s + x, py / SC / 1000 * h + y) for px, py in r] for r in P]
            letters.append((q, P, x, y + hop, w / 1000 * h * s, h, cols[i % len(cols)], cols[(i * 3 + 2) % len(cols)] if cols[(i * 3 + 2) % len(cols)] != cols[i % len(cols)] else cols[(i + 1) % len(cols)], _cut(cuts, i, q), hop))
            x += (w / 1000 + gap) * h * s
            i += 1
        y += h * 1.10
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    made = []
    for q, P, x, y, w, h, c, c2, cut, hop in letters:
        G = [[(int(a * SC), int(b * SC)) for a, b in r] for r in P]
        G = _union(G) or G
        flat = [[(a / SC, b / SC) for a, b in r] for r in G]
        e = h * 0.036
        if cut in ("scallop", "bumps", "zigzag", "sun"):                      # another edge all round; it creeps along in a video
            step = min(h, w * 1.35) * (0.10 if cut != "sun" else 0.085)
            body = _off(G, -e * 0.8)
            add = []
            for a, b, nx, ny, kk in _outline([[(p[0] / SC, p[1] / SC) for p in r] for r in (body or G) if pc.Orientation(r) or cut in ("scallop", "bumps")] or flat, step, 0.0 if T is None else run % 1.0):
                if cut in ("scallop", "bumps"):
                    r = step * (0.62 if cut == "scallop" else 0.52)
                    add.append([(a + r * math.cos(TAU * z / 16), b + r * math.sin(TAU * z / 16)) for z in range(16)])
                else:
                    r = step * (1.0 if cut == "zigzag" else 1.35)
                    f = step * (0.56 if cut == "zigzag" else 0.36)
                    add.append([(a + ny * f - nx * 2, b - nx * f - ny * 2), (a + nx * r, b + ny * r), (a - ny * f - nx * 2, b + nx * f - ny * 2), (a - nx * r * 0.3, b - ny * r * 0.3)])
            G = _union((body or G) + [r if pc.Orientation(r) else r[::-1] for r in ([(int(a * SC), int(b * SC)) for a, b in z] for z in add)])
        G = [[(a, b + int(hop * SC)) for a, b in z] for z in G]                # the hop comes last, so that the edge keeps its shape
        made.append((q, G, x, y, w, h, c, c2, cut))
    if deep != "none":                                                        # they stand out from the page: the same shape again and again, a little further back
        a = v(0.6, 1.0) * ch([-1, 1])
        dx, dy = m * 0.055 * math.sin(a) * SC, m * 0.055 * math.cos(a) * SC
        for q, G, *_r in [(z[0], z[1], z[7]) for z in made]:
            n = 14
            D = _union([[(int(p[0] + dx * j / n), int(p[1] + dy * j / n)) for p in r] for j in range(n + 1) for r in G if pc.Orientation(r)])
            holes = [r for r in G if not pc.Orientation(r)]
            if holes:                                                         # what one can still see through
                H_ = [r[::-1] for r in holes]
                inner = _clip(H_, [[(int(p[0] + dx), int(p[1] + dy)) for p in r] for r in H_], AND)
                D = _clip(D, inner, SUB)
            _put(doc, "Depth", _clip(_off(D, m * 0.003), page, AND), ink if deep == "black" else mix(_r[0], "#000000", 0.25))
    for q, G, x, y, w, h, c, c2, cut in made:
        G = _clip(G, page, AND)
        if deep != "none" or luminance(bg) > 0.1:
            _put(doc, "Letters", _clip(_off(G, m * 0.0045), page, AND), "#0A0A0C")
        _put(doc, "Letters", G, c)
        s = h * 0.052
        if cut == "inline":                                                   # line in line, streaming inwards
            f = 0.0 if T is None else run % 1.0
            k = 0
            Z = _off(G, -(f * 2) * s * 1.0) if f else G
            for k in range(-2, 9):
                a = (k + f * 2) * s
                if a < 0:
                    continue
                Z = [r for r in _off(G, -a) if abs(pc.Area(r)) > (h * 0.03 * SC) ** 2]
                if not Z:
                    break
                _put(doc, "Letters", Z, c if k % 2 == 0 else c2)
        elif cut in ("bars", "steps"):
            f = 0.0 if T is None else run % 1.0
            n = 9
            B = []
            for k in range(-2, n + 1):
                a = y + h * (k + f * 2) / n
                if k % 2 == 0:
                    B.append([(x - w, a), (x + 2 * w, a - (0.0 if cut == "bars" else w * 0.5)), (x + 2 * w, a + h / n - (0.0 if cut == "bars" else w * 0.5)), (x - w, a + h / n)])
            _put(doc, "Letters", _clip(G, _polys(B), AND), c2)
        elif cut == "split":
            a = 0.35 + (0.0 if T is None else 0.12 * math.sin(TAU * _turn(4)))
            _put(doc, "Letters", _clip(G, _polys([[(x - w, y + h * (a + 0.18)), (x + 2 * w, y + h * a), (x + 2 * w, y + 2 * h), (x - w, y + 2 * h)]]), AND), c2)
        elif cut == "dots":
            d = h * 0.105
            B = [[(x + (i + 0.5 * (j % 2)) * d + d * 0.27 * math.cos(TAU * z / 18), y + (j + (0 if T is None else run % 1.0 * 2)) * d * 0.87 + d * 0.27 * math.sin(TAU * z / 18)) for z in range(18)] for j in range(-3, math.ceil(h / d / 0.87) + 1) for i in range(-1, math.ceil(w / d) + 2)]
            _put(doc, "Letters", _clip(_off(G, -s * 0.3), _polys(B), AND), c2)
        elif cut in ("scallop", "zigzag"):
            Z = [r for r in _off(G, -s * 1.35) if abs(pc.Area(r)) > (h * 0.05 * SC) ** 2]
            _put(doc, "Letters", _clip(Z, _off(Z, -s * 0.42), SUB), c2)
    if rng.random() < 0.75:                                                   # sparks, stars, hearts and dots in the room that is left
        boxes = [(x - m * 0.05, y - hop - m * 0.055, x + w + m * 0.05, y - hop + h + m * 0.05) for _q, _P, x, y, w, h, _c, _d, _e, hop in letters]
        done = []
        for n in range(500):
            x, y, r = v(0.02, 0.98) * W, v(0.03, 0.97) * H, m * ch([0.006, 0.008, 0.016, 0.022])
            if any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in boxes) or any(math.hypot(x - a, y - b) < r + s + m * 0.045 for a, b, s in done):
                continue
            done.append((x, y, r))
            c, k = ch(cols), ch(["dot", "star", "flower"]) if r > m * 0.01 else "dot"
            z = r * (1 if T is None else 0.75 + 0.35 * math.sin(TAU * (_turn(2.2) + n * 0.37)))
            a = 0.0 if T is None else TAU / (4 if k == "star" else 6) * _turn(4) * ch([-1, 1])
            if k == "dot":
                S = circle(x, y, z)
            elif k == "star":
                S = polygon([(x + z * (1.35 if i % 2 == 0 else 0.42) * math.cos(TAU * i / 8 + a), y + z * (1.35 if i % 2 == 0 else 0.42) * math.sin(TAU * i / 8 + a)) for i in range(8)])
            else:
                S = polygon([(x + z * (0.85 + 0.25 * math.cos(6 * b)) * math.cos(b + a), y + z * (0.85 + 0.25 * math.cos(6 * b)) * math.sin(b + a)) for b in (TAU * i / 60 for i in range(60))])
            doc.add("Sparks", Shape(S, fill=c))
            if len(done) > 60:
                break
    nice = word.title()
    title = f"{nice} Playful Party Lettering, Every Letter With A Different Cut, Scalloped, Striped And Zigzag Colorful Typography, Bold Fun Poster"
    inf = _out("party_letters", f"Party Lettering {nice}", title, [f"{nice} Colorful Lettering", "Playful Mixed Letters", "Bold Fun Typography"], f"The word {nice} in letters that all have a cut of their own.",
               ["typography", "lettering", "colorful", "playful", "fun", "bold", "party", "scalloped", "stripes", "zigzag", "poster", "word", "retro", "modern"] + word.lower().split(), cols[:3], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"ball_field": "3D balls that swell in waves", "stripe_cloth": "Folded stripes with running colors", "color_flower": "Glossy color shifting flowers", "light_lines": "Line figures in split light (RGB)", "ribbed_glass": "Soft colors behind ribbed glass", "party_letters": "Party letters, every one different (type a word)"}
GENERATORS = {"ball_field": ball_field, "stripe_cloth": stripe_cloth, "color_flower": color_flower, "light_lines": light_lines, "ribbed_glass": ribbed_glass, "party_letters": party_letters}
