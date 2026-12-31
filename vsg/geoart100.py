"""Words in coarse, smeared pixels before a finely dithered scene (own designs).
  graf_lofi  - graffiti
  grind_lofi - thorny grindcore logos
Two sizes of pixels in one picture, soft edges among hard squares: as if somebody had saved it much too small.
The word stands before a sunset, a city, hills, the sea, clouds, rays, a planet or a moving checkerboard
Everything is worked out on a small grid; the still picture gets its squares as shapes, a video the same squares as pixels."""
import math

import numpy as np
from PIL import Image

from . import anim, clay, params, picks, press
from .core import Doc, Shape, mix, polygon
from .geoart import AND, SUB, _clip, _out
from .geoart12 import Kit
from .geoart61 import _pixels
from .metalfin import move, off
from .grain import BAYER as _B
from .overprint import SC, _to_path

TAU = math.tau
BAYER = (np.array(_B) + 0.5) / 64
FINE = 180                                                           # squares on the short side of the scene; those of the word are two or three times as large
_KEPT = {}
# name, sky from top to bottom, letters from light to dark, line round them, block behind (light, dark), sun or lights, land
SETS = [("Night Rooftop", ["#0B0620", "#2A1466", "#7A1F8E", "#F0428A"], ["#FFF3A8", "#FFA63A", "#FF4F6A", "#B01E8A"], "#0A0618", ["#1FC8D8", "#1A4FC0"], ["#FFF3A8", "#FF8A3C"], ["#120A2E", "#2B1660"]),
        ("Hot Sunset", ["#3A0F5E", "#B0246E", "#FF6A3C", "#FFD23A"], ["#FFFFFF", "#8AF0F0", "#2F9AF0", "#2A2FA8"], "#12041C", ["#FF3A78", "#7A1248"], ["#FFF6B0", "#FF9A2E"], ["#2A0A3A", "#5E1A5A"]),
        ("Deep Sea", ["#03101E", "#0A2F4F", "#0F6E7A", "#4FE0B0"], ["#FFFBD0", "#FFD23A", "#FF7A2E", "#D0243C"], "#04101A", ["#B8FF6A", "#128A5A"], ["#F4FFD0", "#7FF0B0"], ["#051A2A", "#0C3A4A"]),
        ("Bubblegum", ["#7A6AF0", "#C08AF8", "#FFA8DC", "#FFE0C8"], ["#FFFFFF", "#FFF07A", "#FF9A4A", "#F0427A"], "#2A1550", ["#4FE0E8", "#2F6AE0"], ["#FFFFFF", "#FFF2A0"], ["#5A3AB0", "#8A5AE0"]),
        ("Toxic", ["#050A08", "#0E2E1A", "#1F7A2E", "#A8F03A"], ["#FFFFFF", "#F8A8FF", "#C03CF0", "#4A1AA8"], "#050608", ["#F0FF4A", "#5AA01E"], ["#F4FFB0", "#8AE82E"], ["#07140C", "#12401E"]),
        ("Cold Morning", ["#1A2A6A", "#4A6AC8", "#9AC8F0", "#FFE8D8"], ["#FFF6C8", "#FFC43A", "#F0683A", "#A8243A"], "#0E1430", ["#FF9AB8", "#A82A6A"], ["#FFFFFF", "#FFE0A0"], ["#14204A", "#2A4A8A"]),
        ("Arcade Red", ["#0A0306", "#3A0A18", "#A81428", "#FF5A2E"], ["#FFFFFF", "#FFF07A", "#FFC42E", "#E0701E"], "#0A0306", ["#5AC8FF", "#1E3AA8"], ["#FFF2A0", "#FF7A2E"], ["#16060C", "#4A0E1E"]),
        ("Dusty Cassette", ["#2E2A4A", "#7A5A7A", "#D89A7A", "#F4DCA8"], ["#FFFFFF", "#F4C84A", "#E0703A", "#8A2E3A"], "#1C1730", ["#5AA89A", "#22505A"], ["#FFF4D0", "#F0A85A"], ["#241F3A", "#4A3A5E"])]

HEAVY = [("Blood Moon", ["#050204", "#1E050C", "#5A0A18", "#C41E2E"], ["#FFFFFF", "#F4D8D0", "#E0483E", "#7A0E1C"], "#030102", ["#8A1220", "#2A0408"], ["#FFE0C0", "#FF4A32"], ["#080305", "#2A070F"]),
         ("Swamp Green", ["#030604", "#0C1E10", "#1E4A22", "#7AA83A"], ["#F8FFD8", "#C8F04A", "#5AB02E", "#1A5A2A"], "#020403", ["#C03CE0", "#3A0E5A"], ["#F0FFC0", "#A8E03A"], ["#040905", "#0E2412"]),
         ("Frozen Night", ["#02040A", "#0A1636", "#1E3E8A", "#7AB4E8"], ["#FFFFFF", "#D8F0FF", "#7AB4F0", "#2A4AA8"], "#010208", ["#FF3A6E", "#5A0E34"], ["#FFFFFF", "#A8D8FF"], ["#040814", "#101E40"])]


def _rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def _dyes(glass):
    """What coloured balls need of the few colours of the page."""
    if not glass or not glass.tints:
        return []
    out = []
    for c in dict.fromkeys(glass.tints[:3] if len(set(glass.tints)) > 1 else glass.tints[:1]):
        c = "#%02X%02X%02X" % c
        out += [mix(c, "#FFFFFF", 0.5), c, mix(c, "#000000", 0.5)]
    return out


class Screen:
    """One picture: what is in it, and how it looks at a moment."""

    def __init__(o, rng, W, H, metal=False):
        ch, v = rng.choice, rng.uniform
        o.W, o.H = W, H
        m = min(W, H)
        o.cell = m / FINE
        o.cols, o.rows = math.ceil(W / o.cell - 1e-6), math.ceil(H / o.cell - 1e-6)
        o.k0 = rng.randrange(6)
        o.metal, o.size = metal, 2 if metal else 3
        o.move = {"tilt": "swing", "circle": "swing", "nod": "swing", "hover": "hover", "float": "hover", "wiggle": "wave", "bang": "wave", "quake": "wave"}.get(params.get().logo_move) or ch(["swing", "swing", "hover", "wave"] if metal else ["wave", "wave", "hover", "swing"])
        o.nm, o.sky, o.face, o.line, o.block, o.sun, o.land = ch(SETS + (HEAVY * 2 if metal else SETS[:2]))
        o.scene = ch(["trip"] * 19 + ["sky", "sun", "city", "clouds", "planet", "check"][o.k0:o.k0 + 1])
        o.seed = rng.getrandbits(30)
        if picks.get("back") or picks.get("page"):
            o.scene = "trip"
        if params.get().lofi_scene != "auto":
            o.scene = params.get().lofi_scene
        q = picks.one("logo")
        if q:
            o.face, o.line, o.block = [mix(q, "#FFFFFF", 0.75), mix(q, "#FFFFFF", 0.15), q, mix(q, "#000000", 0.30)], mix(q, "#000000", 0.86), [mix(q, "#000000", 0.45), mix(q, "#000000", 0.70)]
        # ---- the word, letter by letter (a metal logo in one piece), drawn large
        if metal:
            from . import geoart92, metalfin
            o.word = geoart92._word(rng)
            U = geoart92._logo(rng, W, H, ch([q for q in geoart92.LOOKS if q not in ("metal_cells", "metal_web")] + ["metal_blade"]), o.word)
            a, b, c, d = metalfin.bounds(U)
            f = min(0.88 * W * SC / (c - a), 0.70 * H * SC / (d - b)) * metalfin.size()
            q = [[(int(W / 2 * SC + (x - (a + c) / 2) * f), int(H / 2 * SC + (y - (b + d) / 2) * f)) for x, y in r] for r in U]
            shapes, s = [[r for r in off(q, 0.0022 * m)]], 0.36 * m
        else:
            from .graffiti import _letters
            k = Kit(Doc(W, H, "#000000"), "x", "#000000")
            k.frame(W / 2, H / 2, m * 0.3, None)
            kind = ch(["throw", "throw", "piece", "piece", "wild"])
            o.word, shapes, s = _letters(rng, k, W, H, kind, 0.86, 0.52 if W > H else 0.40)
        up = {"trip": 0.0, "sun": -0.06, "sea": -0.10, "city": -0.10, "hills": -0.10}.get(o.scene, -0.01) * m * (0.5 if metal else 1)
        shapes = [move(q, 0, up) for q in shapes if q]
        o.s = s
        o.cs = o.cell * o.size
        o.big = 5                                                             # drawn so many times finer than the squares of the word
        o.cc, o.rc = math.ceil(o.cols / o.size), math.ceil(o.rows / o.size)
        ang, depth = ch([0.6, 0.95, 2.2, 1.57]), v(0.16, 0.26) * s * (0.55 if metal else 1)
        dx, dy = depth * math.cos(ang), depth * math.sin(ang)
        lw = max((0.018 if metal else 0.036) * s, o.cs * (0.45 if metal else 0.55))
        ys = [y / SC for q in shapes for r in q for _x, y in r]
        o.top, o.bottom = min(ys), max(ys) + dy
        o.told = SAYS[o.scene] if o.scene != "trip" else o._trip(rng, shapes)
        o.parts = []
        n = 14
        for q in shapes:
            body = off(q, lw)
            front = Doc(W, H, "#000000")

            def behind(dx, dy, q=q, body=body):
                back = Doc(W, H, "#000000")
                wide = off(body, lw * 0.9)
                for i in range(n, -1, -1):
                    back.add("x", Shape(_to_path(move(wide, dx * i / n, dy * i / n)), fill=o.line))
                for i in range(n, -1, -1):
                    back.add("x", Shape(_to_path(move(body, dx * i / n, dy * i / n)), fill=mix(o.block[0], o.block[1], i / n)))
                return o._sprite(back)
            front.add("x", Shape(_to_path(body), fill=o.line))
            y0, y1 = min(y for r in q for _x, y in r) / SC, max(y for r in q for _x, y in r) / SC
            for i in range(24):                                               # the face, from light to dark
                a, b = y0 + (y1 - y0) * i / 24 - 1, y1 + 2
                G = _clip(q, [[(int(-W * SC), int(a * SC)), (int(2 * W * SC), int(a * SC)), (int(2 * W * SC), int(b * SC)), (int(-W * SC), int(b * SC))]], AND)
                if G:
                    f = i / 23 * (len(o.face) - 1)
                    c = o.face[min(int(f), len(o.face) - 2)]
                    front.add("x", Shape(_to_path(G), fill=mix(c, o.face[min(int(f), len(o.face) - 2) + 1], f - min(int(f), len(o.face) - 2))))
            lit = _clip(q, move(q, 0.045 * s, 0.055 * s), SUB)               # light on its upper left
            if lit:
                front.add("x", Shape(_to_path(lit), fill=mix(o.face[0], "#FFFFFF", 0.65)))
            o.parts.append([behind(dx, dy), o._sprite(front)])
            if o.move == "swing":                                             # its block swings from one side to the other: as if it turned
                far = depth * 1.15
                o.parts[-1][0] = [None] * 24 + [o.parts[-1][0], lambda i, far=far, behind=behind: behind(far * math.sin(TAU * i / 24), far * (0.55 + 0.25 * math.cos(TAU * i / 24)))]

    def _trip(o, rng, shapes):
        """Colours that run, with balls or lava in them."""
        from .geoart92 import _far, _soft
        from .geoart98 import Glass
        from .geoart99 import INKS, _field, _ring
        ch, W, H, m = rng.choice, o.W, o.H, min(o.W, o.H)
        nm, dark, light, C, _red = ch([q for q in INKS if q[0] != "Black And White"] + [("Neon Rainbow", "#07050A", "#FFFFFF", ["#FF1E6E", "#FF9A0A", "#F4F01E", "#3CFF5A", "#0ABEFF", "#5A1EFF", "#E01EFF"], "")] * 3
                                      + [("Melted Candy", "#1A0A2E", "#FFFFFF", ["#FF5CC8", "#FFB3F0", "#8AE8FF", "#5A6AFF", "#B05CFF"], ""), ("Sour Lime", "#0A1204", "#FBFFE0", ["#C8FF1E", "#3CC83C", "#0A6E5A", "#FFE61E"], "")])
        if picks.get("back"):
            C = picks.loop(picks.get("back"))
            nm = picks.name(picks.get("back"))
        dark = picks.one("page") or dark
        o.nm, o.dark, o.C = nm, dark, C
        how = ch(["echo", "echo", "echo", "field", "field"])
        if how == "echo":                                                     # rings that follow the word
            px, e = m / 110, 4
            cols, rows = math.ceil(W / px) + 2 * e, math.ceil(H / px) + 2 * e
            from .export import render
            d = Doc(cols * px, rows * px, "#000000")
            d.add("x", *[Shape(_to_path(move(q, e * px, e * px)), fill="#FFFFFF") for q in shapes][:1])
            d.layers[0][1].extend(Shape(_to_path(move(q, e * px, e * px)), fill="#FFFFFF") for q in shapes[1:])
            M = np.asarray(render(d, max(cols, rows) * 2, supersample=1).convert("L").resize((cols, rows))) > 90
            D = _soft(_far(M) * px / m, 2)
            Y, X = np.mgrid[0:rows, 0:cols].astype(np.float32) * px / m
            z, a, b = rng.uniform(0.05, 0.11), rng.uniform(0, TAU), rng.uniform(5, 9)
            wob = z * np.sin(b * X + a + 1.4 * np.sin(b * 0.7 * Y + a)) * np.clip(D / 0.2, 0, 1) * ch([0, 1, 1])
            o.F, what = (np.sqrt(D + 0.01) * rng.uniform(1.6, 2.4) + wob, e, px), "echo"
            if params.get().fx_bare == "logo":                                # (behind the word the rings go on)
                from .geoart92 import _onwards
                o.F = (_onwards(o.F[0], D, px / m), *o.F[1:])
        else:
            o.F, what = _field(rng, W, H)
        o.ring = _ring(C)
        o.with_ = ch(["balls", "balls", "balls", "lava", "lava", "lava", "both", "none"])
        if params.get().lofi_with in ("balls", "lava", "both", "none"):
            o.with_ = params.get().lofi_with
        elif params.wants_balls() and o.with_ in ("lava", "none"):
            o.with_ = "balls"
        elif params.wants_lava() and o.with_ in ("balls", "none") and params.get().lofi_with == "auto":
            o.with_ = "both" if o.with_ == "balls" else "lava"
        params.note(lofi_with=o.with_, lofi_scene=o.scene)
        o.glass = Glass(rng, W, H, ch(["glass", "glass", "mirror", "eye", "bubble"])) if o.with_ in ("balls", "both") else None
        if o.with_ in ("lava", "both"):
            v = rng.uniform
            o.wax = ch([o.face, [o.sun[0], o.sun[1], o.block[0], o.block[1]], [light, C[0], C[-1], mix(C[-1], dark, 0.6)]])
            if picks.one("liquid"):
                q = picks.one("liquid")
                o.wax = [mix(q, "#FFFFFF", 0.75), mix(q, "#FFFFFF", 0.25), q, mix(q, "#000000", 0.55)]
            o.lumps, o.hug = [], None
            from .export import render
            d = Doc(W, H, "#000000")
            for q in shapes:
                d.add("x", Shape(_to_path(off(q, 0.012 * m)), fill="#FFFFFF"))
            M = np.asarray(render(d, max(o.cols, o.rows) * 2, supersample=1).convert("L").resize((o.cols, o.rows))) > 110
            if M.any():
                o.hug = np.minimum(0.97, 0.97 * np.exp(-_far(M) * o.cell / m / 0.022)).astype(np.float32)
            n = ch([9, 11, 13]) if W > H else 9
            for i in range(n):
                o.lumps.append(((i + 0.5 + v(-0.3, 0.3)) / n * W / m, v(0.055, 0.115) * params.get().lq_size, v(0, 1), v(0.36, 0.60), v(-0.10, 0.10), v(0, 1)))
        o.pal = list(dict.fromkeys([dark, light] + C + (o.wax if o.with_ in ("lava", "both") else []) + ["#8E7490"] + _dyes(o.glass)))[:20]
        from .geoart98 import BALLS
        ground = {"echo": "Pulsing Rainbow Rings", "rings": "Rippling Rings", "whirl": "Hypnotic Whirl", "rays": "Twisting Rays", "liquid": "Liquid Waves"}[what]
        extra = {"balls": lambda: f" And {o.glass.how} {BALLS[o.glass.kind][0]}", "lava": lambda: " And Melting Lava Blobs", "both": lambda: f" With Lava Blobs And {BALLS[o.glass.kind][0]}", "none": lambda: ""}[o.with_]()
        return ground + extra

    def _trippy(o, t):
        """The running page of this moment: (dithered, not dithered)."""
        from .geoart76 import _gone
        from .geoart98 import N, _paint
        from .geoart99 import _set
        R, C = o.rows, o.cols
        gone = 0.0 if t is None else _gone(t, anim.seconds()) / N
        k = 2
        B = o.glass.now(t or 0.0) if o.glass else []
        class _Bare:                                                          # (no balls at all)
            W, H, m, kind, kinds = o.W, o.H, min(o.W, o.H), "glass", ["glass"] * 64
        # drawn a little larger than the page where that does not end with a whole square
        im = _paint(("lofi", id(o)), o.F, o.ring, o.ring[0], B, o.glass or _Bare, gone, C * k, R * k, None, None, t or 0.0)
        a = np.asarray(im.resize((C, R), Image.BOX)).astype(np.float32)
        if o.with_ in ("lava", "both") and params.get().fx_bare != "balls":
            m, T, kk = min(o.W, o.H) / o.cell, t or 0.0, anim.per_loop(13 / params.get().lq_speed)
            Y, X = np.mgrid[0:R, 0:C].astype(np.float32)
            X, Y = (X + 0.5) / m, (Y + 0.5) / m
            h = R / m
            F = 0.0016 / (np.abs(h + 0.035 - Y) ** 2 + 1e-3) + 0.0016 / (np.abs(Y + 0.035) ** 2 + 1e-3)      # a pool below and one above
            for x, r, p, far, side, q in o.lumps:
                y = h / 2 + far * h * math.sin(TAU * (kk * T + p)) * 1.05
                xx = x + side * math.sin(TAU * (kk * T + q))
                F = F + r * r / ((X - xx) ** 2 + ((Y - y) * (0.86 + 0.12 * math.cos(TAU * (kk * T + p)) ** 2)) ** 2 + 1e-4)
            if o.hug is not None and params.get().fx_bare != "logo":                                         # the letters are of the same stuff: wax that comes near runs to them
                F = F + o.hug
            on = F > 1.0
            z = np.sqrt(np.clip(1 - 1 / np.maximum(F, 1), 0, 1))              # how far it stands out
            gy, gx = np.gradient(z)
            lit = np.clip(0.50 - 9.0 * 0.5 * (gx + gy) * 0.9 + 0.22 * z, 0, 1)
            P = np.array([_rgb(c) for c in o.wax[::-1]])
            f = lit * (len(P) - 1)
            i = np.minimum(f.astype(int), len(P) - 2)
            wax = P[i] + (P[i + 1] - P[i]) * (f - i)[..., None]
            wax = np.where((z < 0.30)[..., None], wax * 0.45, wax)            # its rim
            # it throws a shadow
            sh = clay.cast(on, 4, 3)
            a = np.where((sh & ~on)[..., None], a * 0.62, a)
            a = np.where(on[..., None], wax, a)
        a = np.clip(a, 0, 255)
        P = np.array([_rgb(c) for c in o.pal])
        return P[_set(a.astype(np.uint8), o.pal)], a

    def _sprite(o, doc):
        """(colours times cover, cover) of some shapes, cut to what is there, and where that is."""
        from .export import render
        side = max(o.cc, o.rc) * o.big
        got = []
        wide = Doc(o.cc * o.cs, o.rc * o.cs, "#000000")
        for white in (False, True):
            wide.layers = [("x", [Shape(q.path, "#FFFFFF" if white else q.fill, None, 0) for _n, L in doc.layers for q in L])]
            got.append(np.asarray(render(wide, side, supersample=1).convert("RGB").resize((o.cc * o.big, o.rc * o.big))).astype(np.float32))
        a = got[1][..., :1] / 255
        J, I = np.nonzero(a.max(1)[:, 0] > 0)[0], np.nonzero(a.max(0)[:, 0] > 0)[0]
        if not len(J):
            return None
        s = np.s_[J[0]:J[-1] + 1, I[0]:I[-1] + 1]
        return got[0][s], a[s], int(J[0]), int(I[0])

    # ---- the scene, in the fine squares
    def ground(o, t):
        if o.scene == "trip":
            return o._trippy(t)
        R, C = o.rows, o.cols
        T = 0.0 if t is None else t
        k = lambda p: anim.per_loop(p)
        g = np.random.default_rng(o.seed)
        Y, X = np.mgrid[0:R, 0:C].astype(np.float32) + 0.5
        u, w = (X - C / 2) / min(R, C), (Y - R / 2) / min(R, C)              # from the middle, 1 = the short side
        th = np.tile(BAYER, (R // 8 + 1, C // 8 + 1))[:R, :C]
        out = np.zeros((R, C, 3), np.float32)
        soft = np.zeros((R, C, 3), np.float32)                                # the same without the dither: what the edges of the word melt into

        def lay(on, val, ramp):
            P = np.array([_rgb(c) for c in ramp])
            f = np.clip(val, 0, 1) * (len(ramp) - 1)
            i = np.minimum(np.floor(f).astype(int), len(ramp) - 2)
            q = f - i
            hard = P[i + (q > th)]
            on = np.broadcast_to(on, (R, C))
            out[on] = hard[on]
            soft[on] = (P[i] + (P[i + 1] - P[i]) * q[..., None])[on]
        y = Y / R
        if o.scene == "sky" or o.scene == "check":
            y = y + 0.05 * np.sin(TAU * (X / C * 1.0 + k(8) * T)) * (o.scene == "sky")
        if o.scene == "rays":
            a = (np.arctan2(w, u) / TAU * 12 + k(9) * T) % 1.0
            r = np.hypot(u, w)
            lay(True, np.clip(1.1 - r * 1.1, 0, 1), o.sky)
            lay(a < 0.5, np.clip(0.85 - r * 1.0, 0, 1), o.sky[:-1])
            return out, soft
        if o.scene == "check":
            q = 15
            a = ((np.floor((X + k(4) * T * 2 * q) / q) + np.floor((Y + k(4) * T * 2 * q) / q)) % 2) > 0
            lay(True, y * 0.75 + 0.1, o.sky)
            lay(a, y * 0.75 + 0.28, o.sky)
            return out, soft
        lay(True, y if o.scene in ("sky", "clouds") else np.clip(y * 1.35, 0, 1), o.sky)
        if o.scene in ("city", "hills", "planet") or o.scene == "sky" and o.seed % 2:
            n = int(R * C / 420)
            sx, sy, ph = g.integers(0, C, n), (g.random(n) ** 1.6 * R * (0.95 if o.scene == "planet" else 0.55)).astype(int), g.random(n)
            on = np.sin(TAU * (k(3) * T + ph)) > -0.55
            out[sy[on], sx[on]] = _rgb(o.sun[0])
        m = min(R, C)
        if o.scene == "sun" or o.scene == "sea":
            hz = 0.24 if o.scene == "sun" else 0.16                           # where the land begins, below the middle
            r, sy = (0.45, -0.02) if o.scene == "sun" else (0.36, -0.02)
            on = np.hypot(u, w - sy) < r
            if o.scene == "sun":                                              # bars that sink through it
                z = (w - sy) / r
                on &= ~((z > -0.1) & (((z * 4.2 - k(5) * T) % 1.0) < 0.10 + 0.32 * np.clip(z + 0.1, 0, 1)))
            lay(on & (w < hz), (w - sy + r) / (2 * r), o.sun)
            low = w >= hz
            d = np.maximum(w - hz, 1e-3)
            if o.scene == "sun":
                lay(low, np.clip(d * 2.2, 0, 1), [o.land[0], o.land[1]])
                row = (0.16 / d + k(1.1) * T) % 1.0 < np.minimum(0.16 / d ** 2 / m * 0.9, 0.55)      # lines one square wide, whatever their distance
                x = np.abs((u / d * 0.62 + 0.5) % 1.0 - 0.5) < np.minimum(0.62 / d / m * 0.55, 0.30)
                lay(low & (row | x), np.clip(0.25 + d * 3.2, 0, 1), [o.sky[2], mix(o.sky[3], o.block[0], 0.6)])
            else:
                lay(low, np.clip(1 - d * 2.4, 0, 1), [o.land[0], o.land[1], o.sky[2]])
                z = np.floor(d * 60)
                wob = np.sin(z * 12.9 + TAU * k(3) * T) * 0.5 + np.sin(z * 4.3 - TAU * k(4) * T) * 0.5
                lay(low & (np.abs(u + 0.02 * wob) < 0.10 + 0.05 * wob + d * 0.18) & (z % 2 < 1), 1 - d * 2.2, [o.sun[1], o.sun[0]])
                a = (np.sin(u * 40 + z * 7.7 + TAU * k(5) * T) + np.sin(u * 23 - z * 3.1 - TAU * k(6) * T)) > 1.72
                lay(low & a, np.full((R, C), 0.45), [o.land[1], mix(o.sky[2], "#FFFFFF", 0.35)])
        elif o.scene == "city":
            lay(np.hypot(u - 0.42 * C / m * 0.6, w + 0.30) < 0.085, (w + 0.38) / 0.17, o.sun)
            for layer, (c, base) in enumerate(((mix(o.sky[1], o.land[1], 0.4), 0.10), (o.land[0], 0.22))):
                x = -4
                while x < C:
                    bw = int(g.integers(9, 22))
                    h = int((0.5 - base + g.uniform(-0.02, 0.20) * (1.25 - layer * 0.35)) * m)
                    y0 = R - max(6, h)
                    on = (X > x) & (X < x + bw) & (Y > y0)
                    if g.random() < 0.3:                                      # a mast
                        on |= (np.abs(X - x - bw / 2) < 0.6) & (Y > y0 - int(g.integers(4, 12)))
                    lay(on, np.clip((Y - y0) / (R - y0 + 1), 0, 1), [c, mix(c, o.sky[2], 0.5 - layer * 0.25)])
                    for j in range(y0 + 3, R - 1, 4):
                        for i in range(max(0, int(x) + 3), min(C, int(x) + bw - 1), 3):
                            q, p = g.random(), g.random()
                            if q < (0.24 if layer else 0.12) and (q > 0.05 or math.sin(TAU * (k(4) * T + p)) > 0) and 0 <= j < R - 1:
                                out[j:j + 2, i] = _rgb(o.sun[0] if p < 0.7 else o.block[0])
                    x += bw + int(g.integers(-1, 3))
        elif o.scene == "hills":
            lay(np.hypot(u + 0.45, w + 0.27) < 0.10, (w + 0.37) / 0.2, o.sun)
            for layer in range(3):
                f = layer / 2
                L = np.zeros(C, np.float32)
                for q in range(5):
                    n = q + 1 + layer
                    L += g.uniform(0.3, 1.0) / (q + 1.3) * np.sin(TAU * n * (X[0] / C) + g.uniform(0, TAU))
                top = R * (0.60 + 0.13 * layer) - L * R * (0.11 - 0.025 * layer)
                d = (Y - top[None]) / R
                lay(d > 0, np.clip(1 - d * (4.5 - layer), 0, 1), [mix(o.land[0], "#000000", 0.25 * f), mix(mix(o.sky[2], o.land[1], 0.35 + 0.4 * f), "#FFFFFF", 0.05)])
        elif o.scene == "planet":
            cx, cy, r = 0.30 * C / m, 0.16, 0.34
            z = np.sqrt(np.clip(1 - ((u - cx) ** 2 + (w - cy) ** 2) / r ** 2, 0, 1))
            lit = np.clip((-(u - cx) * 0.6 - (w - cy) * 0.6) / r + 0.55 * z, 0, 1)
            band = 0.10 * np.sin((w - cy + (u - cx) * 0.25) * 42 + 1.5 * np.sin(TAU * k(6) * T))
            a, b = (u - cx) * 0.94 + (w - cy) * 0.34, (w - cy) * 0.94 - (u - cx) * 0.34
            ring = np.hypot(a, b * 3.6)
            hoop = (ring > r * 1.25) & (ring < r * 1.75) & ~((ring > r * 1.46) & (ring < r * 1.52))
            lay(hoop & (b < 0), np.clip(1.6 - ring / r * 0.7, 0, 1), [o.sky[2], o.sun[0]])
            lay(z > 0, np.clip(lit + band * (z > 0), 0, 1), [o.land[0], o.sky[2], o.sun[1], o.sun[0]])
            lay(hoop & (b >= 0), np.clip(1.6 - ring / r * 0.7, 0, 1), [o.sky[2], o.sun[0]])
        elif o.scene == "clouds":
            for layer in range(3):
                n, drift = 7, T * k(14 - 4 * layer)
                F = np.full((R, C), -9.0, np.float32)
                span = C / m + 0.8
                for _ in range(n):
                    x0, y0 = g.uniform(0, span), g.uniform(-0.38, 0.05) + 0.17 * layer + (0.12 if layer == 2 else 0)
                    for _q in range(6):
                        a, b, r = x0 + g.uniform(-0.17, 0.17), y0 + g.uniform(-0.03, 0.03), g.uniform(0.05, 0.10) * (0.7 + 0.3 * layer)
                        dx = (u - (a + drift * span) + span / 2 + 50 * span) % span - span / 2
                        F = np.maximum(F, 1 - (dx ** 2 + ((w - b) * 1.25) ** 2) / r ** 2)
                h = np.clip(0.95 - (w + 0.40 - 0.17 * layer) * 1.6, 0.1, 1)
                lay(F > 0, h * (0.55 + 0.45 * np.clip(F * 1.6, 0, 1)), [o.sky[2], mix(o.sky[3], "#FFFFFF", 0.35), "#FFFFFF" if layer > 0 else mix(o.sky[3], "#FFFFFF", 0.7)])
        return out, soft

    def picture(o, t):
        """The squares of this moment, rows x cols x 3."""
        out, soft = o.ground(t)
        R, C, B = o.rows, o.cols, o.big
        cc, rc = o.cc, o.rc
        col, a = np.zeros((rc * B, cc * B, 3), np.float32), np.zeros((rc * B, cc * B, 1), np.float32)
        T = 0.0 if t is None else t
        k = anim.per_loop(3.2)
        n = len(o.parts)
        for front in (0, 1):
            for i, p in enumerate(o.parts if params.get().fx_bare != "logo" else []):
                q = p[front]
                if isinstance(q, list):
                    j = 24 if t is None else int(T * anim.per_loop(4.5) * 24 + 1e-6) % 24
                    if q[j] is None:                                          # drawn when it is needed
                        q[j] = q[25](j) or ()
                    q = q[j] or None
                if q is None:
                    continue
                c, m, y, x = q
                if t is not None and o.move == "wave":                        # the letters ride up and down one after the other
                    y += int(round(1.5 * B * math.sin(TAU * (k * T - i / max(n, 4) * 0.9))))
                elif t is not None and o.move == "hover":                     # all of it floats
                    y += int(round(0.020 * rc * B * math.sin(TAU * T * anim.per_loop(3.6))))
                    x += int(round(0.006 * rc * B * math.sin(TAU * T * anim.per_loop(7.0) + 1.0)))
                y0, y1, x0, x1 = max(0, y), min(rc * B, y + m.shape[0]), max(0, x), min(cc * B, x + m.shape[1])
                if y0 >= y1 or x0 >= x1:
                    continue
                c, m = c[y0 - y:y1 - y, x0 - x:x1 - x], m[y0 - y:y1 - y, x0 - x:x1 - x]
                s = np.s_[y0:y1, x0:x1]
                if front and t is not None:                                   # a gleam runs over them
                    Y, X = np.mgrid[y0:y1, x0:x1]
                    z = ((X + Y * 0.6) / (cc * B) - (T * anim.per_loop(5) % 1.0) * 2.2 + 0.5)
                    c = c + (255 * m - c) * (np.clip(1 - np.abs(z) / 0.055, 0, 1)[..., None] * 0.75) * (c.max(-1, keepdims=True) > 90)
                col[s] = col[s] * (1 - m) + c
                a[s] = a[s] * (1 - m) + m
        down = lambda q: q.reshape(rc, B, cc, B, -1).mean((1, 3))
        col, a = down(col), down(a)
        pad = np.pad(soft, ((0, rc * o.size - R), (0, cc * o.size - C), (0, 0)), mode="edge")
        under = pad.reshape(rc, o.size, cc, o.size, 3).mean((1, 3))
        word = under * (1 - a) + col
        word = np.floor(word / 12) * 12 + 6                                   # not too many colours
        big = lambda q: np.repeat(np.repeat(q, o.size, 0), o.size, 1)[:R, :C]
        on = big(a[..., 0] > 0.05)
        o.on = on
        out[on] = big(word)[on]
        return np.clip(out, 0, 255).astype(np.uint8)


SAYS = {"sky": "Dithered Sky", "sun": "Retro Sunset And Grid", "city": "Pixel City At Night", "hills": "Pixel Mountains", "sea": "Sunset Over The Sea", "clouds": "Fluffy Pixel Clouds", "rays": "Turning Rays", "planet": "Ringed Planet", "check": "Moving Checkerboard"}


def _lofi(rng, W, H, metal):
    state = (metal, rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        with anim.still():
            S = Screen(rng, W, H, metal)
        _KEPT.update(key=state, screen=S, after=rng.getstate())
    S, t = _KEPT["screen"], anim.t()
    rng.setstate(_KEPT["after"])
    doc = Doc(W, H, S.sky[1])
    if t is not None or anim.QUICK.get():
        z = min(W, H) * 1e-5 * (1 + (t or 0.0))
        doc.add("Pixels", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill="#808080"))

        def paint(w, h):
            q = min(w, h) / FINE
            n = max(1, math.ceil(q - 1e-6))
            im = Image.fromarray(np.repeat(np.repeat(S.picture(t), n, 0), n, 1))
            if abs(q - n) > 1e-6:
                im = im.resize((round(S.cols * q), round(S.rows * q)), Image.BOX)
            return im.crop((0, 0, w, h))
        doc.paint = paint
    else:
        a = S.picture(None).astype(int)
        code = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        u, idx = np.unique(code, return_inverse=True)
        _pixels(doc, "Pixels", idx.reshape(code.shape) + 1, S.cell, [None] + ["#%06X" % q for q in u], W, H)
    letters = lambda w, h: np.asarray(Image.fromarray((np.asarray(S.on, np.float32)[:max(1, math.ceil(H / S.cell - 1e-6)), :max(1, math.ceil(W / S.cell - 1e-6))] * 255).astype(np.uint8)).resize((w, h))) / 255
    if getattr(S, "glass", None):
        S.glass.tell(t, None, letters)
    else:
        from . import bolts
        bolts.tell(W, H, None, letters)
    if press.wanted():
        press.over(doc, press.plan(state[1], metal), lambda w, h: S.on[:max(1, math.ceil(H / S.cell - 1e-6)), :max(1, math.ceil(W / S.cell - 1e-6))], S.glass.now(t or 0.0) if getattr(S, "glass", None) else [])
    word = S.word.title()
    if metal:
        title = f"{word} In Low Res Pixel Grindcore Lettering, {S.told}, {S.nm} Colors, Dithered Death Metal Typography, Trashy Bitmap Background"
        inf = _out("grind_lofi", f"{word} Low Res Metal Lettering", title, [f"{word} Pixel Metal Lettering", "Low Res Grindcore Lettering", "Pixelated Death Metal"], f"The word {word} in thorny lettering, in coarse pixels before a dithered scene.",
                   ["metal", "death metal", "grindcore", "pixel art", "low res", "dither", "bitmap", "pixelated", "lo fi", "lettering", "typography", "retro", S.nm.lower()], S.face[:3], S.sky[1])
    else:
        title = f"{word} In Low Res Pixel Graffiti Letters, {S.told}, {S.nm} Colors, Dithered Retro Bitmap Background"
        inf = _out("graf_lofi", f"{word} Low Res Graffiti", title, [f"{word} Pixel Graffiti", "Low Res Lettering", "Pixelated Street Art"], f"The word {word} in coarse pixels before a dithered scene.",
                   ["pixel art", "graffiti", "low res", "dither", "bitmap", "pixelated", "lo fi", "lettering", "typography", "retro", "street art", S.nm.lower()], S.face[:3], S.sky[1])
    inf["own_page"] = True
    return doc, inf


def graf_lofi(rng, W, H, pal=None):
    return _lofi(rng, W, H, False)


def grind_lofi(rng, W, H, pal=None):
    return _lofi(rng, W, H, True)


STYLES = {"graf_lofi": "Low-res pixel graffiti"}
GENERATORS = {"graf_lofi": graf_lofi}
METAL = {"grind_lofi": "Low-res pixel grindcore"}
METALS = {"grind_lofi": grind_lofi}
