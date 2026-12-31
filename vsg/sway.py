"""Metal logos as solid things that turn a little from side to side in videos: the letters get thickness, what lies behind them lies behind
them, and the light runs over them as they tilt. A logo that is an illusion stands out of its page like a relief instead."""
import math
import random

from .core import Doc, Shape, hex_to_rgb, luminance

BLING = {"bling_" + k for k in ("diamond", "glitter", "tour", "cover", "chain", "gold", "medal", "duo", "sign", "tags", "label")}      # letters set with stones (bling.py)
SOLID = {"metal_slam", "metal_roots", "metal_drip", "metal_barbed", "metal_blade", "metal_web", "metal_flame", "metal_hair", "metal_cells", "metal_black", "metal_bones",
         "metal_steel", "metal_gore", "metal_own"}
GRAF = {"graf_" + k for k in ("dither", "dissolve", "ink", "glitch", "tag", "throw", "piece", "wild", "double")} | BLING      # writing that floats before its wall
RELIEF = {"phantom_grind", "grind_haze", "grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes"}
TAU = math.tau
MOVES = {"auto": "Random", "tilt": "3D tilt, side to side", "nod": "3D tilt, up and down", "circle": "3D tilt, round and round", "float": "Hover and tilt", "hover": "Hover", "wiggle": "Wiggle", "bang": "Headbang", "quake": "Earthquake",
         "slam": "Slam in, line by line", "drop": "Slam down from above", "letters": "Slam in, letter by letter", "crash": "Crash together from both sides", "stomp": "Stomp to the beat", "beat": "Bounce to a beat", "sweep": "Light sweep", "swing": "Swing like a pendant", "screw": "Chopped and slowed", "camera": "Camera move", "still": "Off (stands still)"}               # what a user can choose for the metal logos
TURN, TIP = math.radians(16), math.radians(7)
WAYS = {"tilt": "sway", "nod": "nod", "circle": "circle", "float": "float", "hover": "hover", "wiggle": "wiggle", "bang": "bang", "quake": "quake", "slam": "slam", "drop": "drop", "letters": "letters", "crash": "crash", "stomp": "stomp", "beat": "beat", "sweep": "sweep", "swing": "swing", "screw": "screw"}      # and what the videos call them
TURNS = tuple(WAYS.values())
SPINS = ("spin", "spin_back")                                                 # all the way round: put away for now (their sides flicker); designs that had it hover and tilt
SLAMS = ("slam", "drop", "letters", "crash", "stomp")                          # they hit the page
SHOWS = (*SLAMS, "beat", "sweep", "swing", "screw")                                    # only for letters that are bodies (bling3d.py)
CARD = {"metal_volt", "metal_laser", "metal_blaze", "grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal", "graf_sticker", "graf_wall"}      # pictures that turn as a whole
CARD_ROOM, CARD_TURN = 1.17, math.radians(11)
ROOM = 1.30                                                                   # how much larger a page is drawn, so that its ends never show


def jewels(style, params):
    """Is this design set with stones, a body for bling3d.py?"""
    on = params.get("bling_on", "none") if isinstance(params, dict) else getattr(params, "bling_on", "none")
    return style in BLING or style in SOLID and (on or "none") != "none"


def asked(params):
    """The choice that a design was made with."""
    return (params.get("logo_move", "auto") if isinstance(params, dict) else getattr(params, "logo_move", "auto")) or "auto"


def can(style):
    return style in SOLID or style in RELIEF or style in GRAF or style in CARD


def way(params, style, seed):
    """What the logo of this design does: what was chosen, or one of the ways by chance. "auto": as it was before there was a choice of ways."""
    how = asked(params)
    if how in SPINS:
        how = "float"
    if how in SHOWS and not jewels(style, params):
        how = "float"
    if how != "auto" or not can(style):
        return how
    from .params import RenderParams
    new = params.get("word_set", RenderParams.word_set) if isinstance(params, dict) else getattr(params, "word_set", RenderParams.word_set)
    if new < 12:
        return how
    g = random.Random(f"way{style}{seed}")
    if style in CARD and g.random() < 0.25:                                   # (they have enough going on: now and then the frame stays put)
        return how
    if jewels(style, params) and new >= 17 and g.random() < (0.60 if new >= 22 else 0.45):
        if new >= 22:                                                         # mostly the ones that hit hard
            return g.choice(["swing", "swing", "swing", "drop", "stomp", "slam"] if style in ("bling_chain", "bling_medal", "bling_tags") else ["slam", "drop", "letters", "crash", "stomp"] * 2 + ["sweep", "beat", "screw"])
        return g.choice(["swing", "swing", "swing", "sweep"] if style in ("bling_chain", "bling_medal", "bling_tags") else ["sweep", "sweep", "beat", "slam", "screw"])
    return g.choice(["tilt", "tilt", "float", "float", "circle", "circle", "hover", "wiggle", "nod", "bang"])


def dials(params):
    """(how far, how fast)"""
    get = (lambda k: params.get(k, 1.0)) if isinstance(params, dict) else (lambda k: getattr(params, k, 1.0))
    return max(0.2, min(1.5, float(get("logo_far") or 1.0))), max(0.25, min(3.0, float(get("logo_speed") or 1.0)))


def posed(params, tt, secs, move):
    """How it stands, as far and as fast as the settings want it."""
    far, fast = dials(params)
    y, p, high, up = pose(tt, secs, move, 7.5, fast)
    return y * (1.0 if move in SPINS else far), p * far, high, up * far


def reach(params, move):
    """How far it turns at the most: (yaw, pitch)."""
    P = [posed(params, i / 48, 30.0, move) for i in range(48)]
    return max(TURN, *(abs(q[0]) for q in P)), max(TIP, *(abs(q[1]) for q in P))


def card(img, w, h, yaw, pitch, _high=0.0, up=0.0):
    """A whole picture turned as one card. img is CARD_ROOM times as large as the frame, so that no edge of it shows."""
    import numpy as np
    from . import anim
    cv = anim.opencv()
    img = np.asarray(img)
    yaw, pitch = max(-CARD_TURN, min(CARD_TURN, yaw * 0.62)), max(-CARD_TURN * 0.8, min(CARD_TURN * 0.8, pitch * 0.62))
    off = np.array([[1, 0, (w - img.shape[1]) / 2], [0, 1, (h - img.shape[0]) / 2], [0, 0, 1.0]])
    rise = np.array([[1, 0, 0], [0, 1, -0.6 * up * min(w, h)], [0, 0, 1.0]])
    from . import bolts
    M = rise @ _flat(yaw, pitch, 0, w, h, 1.9 * max(w, h)) @ off
    bolts.turned(M, img.shape[0], h)
    return cv.warpPerspective(img, M, (w, h), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101)


def pose(tt, secs, move="sway", period=7.5, fast=1.0):
    """How it stands at loop time tt: (yaw, pitch, how high it floats 0..1, how far up in short sides of the page). It turns slowly to one side and
    back, nodding a little on the way; or it hovers."""
    if move == "rest":
        return 0.0, 0.0, 0.0, 0.0
    if move == "hover":
        a, b = TAU * max(1, round(secs * fast / 4.0)) * tt, TAU * max(1, round(secs * fast / 8.0)) * tt
        return math.radians(4.5) * math.sin(b + 0.7), math.radians(3.0) * math.sin(a + 1.1), 0.5 + 0.5 * math.sin(a), 0.020 * math.sin(a)
    turns = lambda s: TAU * max(1, round(secs * fast / s)) * tt
    if move in SPINS:                                                         # slowly, and slower still while it can be read
        a, b = turns(10.0), turns(5.0)
        return a - 0.13 * math.sin(2 * a), math.radians(2.5) * math.sin(b), 0.35, 0.006 * math.sin(b)
    if move == "sweep":
        a, b = turns(4.8), turns(6.4)
        return math.radians(6) * math.sin(b), math.radians(3) * math.sin(a), 0.3, 0.008 * math.sin(a)
    if move in SHOWS:                                                         # (what more they do: bling3d.py)
        a = turns(5.0) if move in SLAMS else 0.0
        return math.radians(4) * math.sin(a), math.radians(1.5) * math.cos(a) if a else 0.0, 0.2, 0.0
    if move == "wiggle":                                                      # quick and small, and no two alike
        a, b = turns(1.7), turns(2.9)
        return math.radians(8.5) * math.sin(a), math.radians(4.5) * math.sin(b + 0.8), 0.25, 0.006 * math.sin(a + b)
    if move == "bang":                                                        # down hard, up slowly, to a beat; every other one deeper
        a = turns(1.9)
        u = (a / TAU * 2) % 1.0
        hit = (u / 0.28) ** 2 * (3 - 2 * u / 0.28) if u < 0.28 else 0.5 + 0.5 * math.cos(math.pi * (u - 0.28) / 0.72)
        deep = 0.86 + 0.14 * math.cos(a / 2 * 2)
        return math.radians(4) * math.sin(a), math.radians(16) * (hit * deep - 0.42), 0.15 * hit, -0.030 * (hit * deep - 0.4)
    if move == "quake":                                                       # it trembles, in fits
        a = turns(3.4)
        fit = 0.25 + 0.75 * max(0.0, math.sin(a)) ** 2
        b, c, d = turns(0.21), turns(0.17), turns(0.26)
        return math.radians(5.5) * fit * (math.sin(b) + 0.5 * math.sin(c + 1)) / 1.5, math.radians(4.0) * fit * (math.sin(d + 2) + 0.5 * math.sin(b + 1)) / 1.5, 0.1, 0.010 * fit * math.sin(c)
    if move == "nod":
        a = turns(5.0)
        return math.radians(2.5) * math.sin(a + 0.9), math.radians(15) * math.sin(a), 0.0, 0.0
    if move == "circle":
        a = turns(5.0)
        return math.radians(14) * math.cos(a), math.radians(10) * math.sin(a), 0.0, 0.0
    if move == "float":
        a, b = turns(4.0), turns(6.5)
        return math.radians(13) * math.sin(b), math.radians(6) * math.sin(a + 0.7), 0.5 + 0.5 * math.sin(a), 0.024 * math.sin(a)
    k = max(1, round(secs * fast / period))
    a = TAU * k * tt
    return TURN * math.sin(a), TIP * math.sin(a + 1.9), 0.0, 0.0


def _flat(yaw, pitch, z, w, h, far, scale=1.0):
    """Where a sheet at height z lands on the page, seen in perspective."""
    import numpy as np
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    R = [[cy, 0, sy], [sp * sy, cp, -sp * cy], [-cp * sy, sp, cp * cy]]
    M = np.array([[R[0][0], R[0][1], R[0][2] * z], [R[1][0], R[1][1], R[1][2] * z], [-R[2][0] / far, -R[2][1] / far, 1 - R[2][2] * z / far]])
    c = np.array([[1, 0, w / 2], [0, 1, h / 2], [0, 0, 1.0]])
    b = np.array([[scale, 0, -scale * w / 2], [0, scale, -scale * h / 2], [0, 0, 1.0]])
    return c @ M @ b


class Scene:
    """One logo, cut into its sheets once and then only turned."""

    def __init__(self, doc, w, h, graf=False, reach=(TURN, TIP)):
        import numpy as np
        from . import anim
        from .export import render
        self.graf = graf
        self.dim = 0.22 if getattr(doc, "shine", False) else 1.0            # (light behind the letters leaves hardly any shadow)
        cv = self.cv = anim.opencv()
        self.w, self.h = w, h
        self.bg = hex_to_rgb(doc.background or "#FFFFFF")
        m = self.m = min(w, h)
        self.far = 1.9 * max(w, h)
        self.T = (0.016 if graf else 0.055) * m

        def sheet(layers):
            """(its colours on black, how much it covers) of some layers."""
            got = []
            for white in (False, True):
                d = Doc(doc.width, doc.height, "#000000")
                for n, shapes in layers:
                    d.layer(n).extend(Shape(s.path, "#FFFFFF" if white and s.fill else s.fill,
                                            "#FFFFFF" if white and s.stroke else s.stroke, s.width, s.cap, s.join, s.evenodd) for s in shapes)
                got.append(np.asarray(render(d, max(w, h)).convert("RGB")))
            return got[0], got[1][..., 0].copy()

        BACK = ("Behind", "Wall", "Page effect")
        from . import bling
        self.lights = bling.lights(doc, w / doc.width) if hasattr(doc, "gems") else None
        self.field = getattr(doc, "field", None) if not any("effect" in q[0] for q in doc.layers) else None      # a page that moves by itself
        logo = [q for q in doc.layers if q[0] not in BACK and not q[0].startswith("Plate")]
        self.behind = [(q[0], q[1][self.field.n:] if self.field and q[0] == "Wall" else q[1]) for q in doc.layers if q[0] in BACK]
        self.wide = 1.0
        if self.behind:
            self.behind = sheet(self.behind)
            a = self.behind[1]
            if not getattr(doc, "framed", False) and (self.field or max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())):   # it runs off the page: larger, so that its end never shows
                self.wide = (1.12 if graf else ROOM) + 0.5 * max(0.0, reach[0] - TURN) + 0.8 * max(0.0, reach[1] - TIP)
        plates = [q for q in doc.layers if q[0].startswith("Plate")]
        self.plates = [sheet([q]) for q in plates]
        self.face, self.a = sheet(logo)
        # ---- only the part of the page with letters on it is worked on
        ys, xs = np.nonzero(self.a.max(1))[0], np.nonzero(self.a.max(0))[0]
        x0, x1, y0, y1 = (xs[0], xs[-1] + 1, ys[0], ys[-1] + 1) if len(xs) else (0, w, 0, h)
        g = int(0.012 * m)
        self.x0, self.y0 = max(0, x0 - g), max(0, y0 - g)
        x1, y1 = min(w, x1 + g), min(h, y1 + g)
        self.a, self.face = self.a[self.y0:y1, self.x0:x1].copy(), self.face[self.y0:y1, self.x0:x1].copy()
        pts = [_flat(sy * reach[0], sp * reach[1], z, w, h, self.far) @ np.array([x, y, 1.0]) for sy in (-1, 1) for sp in (-1, 1) for z in (-self.T / 2, self.T / 2)
               for x in (self.x0, x1) for y in (self.y0, y1)]
        px, py = [q[0] / q[2] for q in pts], [q[1] / q[2] for q in pts]
        g = int(0.075 * m)                                                    # room to hover in
        self.u0, self.v0 = max(0, int(min(px)) - g), max(0, int(min(py)) - g)
        self.u1, self.v1 = min(w, int(max(px)) + g), min(h, int(max(py)) + g)
        # ---- which way every edge looks, for the light
        f = self.a.astype(np.float32) / 255
        s = max(0.35, m / 1080)
        soft = cv.GaussianBlur(f, (0, 0), 2.6 * s)
        nx, ny = -cv.Sobel(soft, cv.CV_32F, 1, 0), -cv.Sobel(soft, cv.CV_32F, 0, 1)
        size = np.sqrt(nx * nx + ny * ny) + 1e-3
        steep = np.clip(size * s / 0.35, 0, 1)
        self.nx, self.ny = nx / size * steep, ny / size * steep
        Y, X = np.mgrid[0:f.shape[0]:4, 0:f.shape[1]:4].astype(np.float32)
        r = ((X + self.x0) + 0.45 * (Y + self.y0)) / m * 2.6
        self.c, self.s = np.cos(r), np.sin(r)                                 # a gleam that wanders: any place of it is a mix of these two
        self.f, self.facef = f, self.face.astype(np.float32)
        self.a3 = cv.merge([self.a] * 3)
        full = self.a > 200
        mean = self.face[full].mean(0) if full.any() else np.array([200.0] * 3)
        dark = luminance(doc.background or "#FFFFFF") < 0.4
        q = np.linspace(0, 1, 256)[:, None]
        lo, hi = (mean * 0.10 + np.array(self.bg) * 0.4, mean * 0.72) if dark else (mean * 0.35, mean * 0.55 + 100)
        self.side = np.clip(lo + (hi - lo) * q ** 1.15, 0, 255).astype(np.uint8)
        self.half = 0.5 if w > 2600 or h > 2600 else 1.0                      # the sides of a 4K logo are worked out at half the size

    def _over(self, page, col, a):
        """Lay a sheet (colours already times their cover) on the page."""
        cv = self.cv
        return cv.add(cv.multiply(page, cv.merge([cv.bitwise_not(a)] * 3), scale=1 / 255), col)

    def frame(self, yaw, pitch, high=0.0, up=0.0, tell=False, tt=0.0, secs=10.0):
        """tell: also where the letters are."""
        import numpy as np
        cv, w, h = self.cv, self.w, self.h
        lift, rise = (0.02 + 0.075 * high) * self.m if high or up else 0.0, np.array([[1, 0, 0], [0, 1, -up * self.m], [0, 0, 1.0]])
        bend = lambda img, z, k=1.0: cv.warpPerspective(img, rise @ _flat(yaw, pitch, z, w, h, self.far, k), (w, h), flags=cv.INTER_LINEAR)
        page = np.empty((h, w, 3), np.uint8)
        page[:] = self.bg
        if self.behind:
            G = (0.02 if self.graf else 0.42) * self.m
            col, a = self.behind
            H = _flat(yaw, pitch, -G, w, h, self.far, (1 + G / self.far) * self.wide)
            if self.field:
                cv.warpPerspective(self.field.paint(w, h, tt, secs, cv), H, (w, h), dst=page, borderMode=cv.BORDER_TRANSPARENT)
            page = self._over(page, cv.warpPerspective(col, H, (w, h)), cv.warpPerspective(a, H, (w, h)))
        T = self.T
        for i, (col, a) in enumerate(self.plates):                            # the furthest comes first
            z = -T / 2 - 0.036 * self.m * (len(self.plates) - i)
            k = 1 - z / self.far
            page = self._over(page, bend(col, z, k), bend(a, z, k))
        if self.graf:                                                         # its shadow on the wall: softer and further off the higher it floats
            k = 8
            if not hasattr(self, "low"):
                full = np.zeros((h, w), np.uint8)
                full[self.y0:self.y0 + self.a.shape[0], self.x0:self.x0 + self.a.shape[1]] = self.a
                self.low = cv.resize(full, (math.ceil(w / k), math.ceil(h / k)), interpolation=cv.INTER_AREA).astype(np.float32) / 255
            far = (0.012 + 0.030 * high) * self.m / k
            M = np.array([[1, 0, far * 0.7], [0, 1, far]], np.float32)
            sh = cv.warpAffine(self.low, M, (self.low.shape[1], self.low.shape[0]))
            sh = cv.GaussianBlur(sh, (0, 0), max(0.6, (0.007 + 0.016 * high) * self.m / k))
            sh = cv.resize(sh, (w, h), interpolation=cv.INTER_LINEAR) * (0.46 - 0.16 * high) * self.dim
            page = cv.convertScaleAbs(cv.multiply(page.astype(np.float32), cv.merge([1 - sh] * 3)))
        lx, ly = -0.55 - 1.5 * math.sin(yaw), -0.75 + 2.2 * math.sin(pitch)
        # ---- the sides: the outline again and again, from the back to the front
        to, back = np.array([[1, 0, -self.u0], [0, 1, -self.v0], [0, 0, 1.0]]), np.array([[1, 0, self.x0], [0, 1, self.y0], [0, 0, 1.0]])
        here = (self.u1 - self.u0, self.v1 - self.v0)
        turn = lambda img, z: cv.warpPerspective(img, to @ rise @ _flat(yaw, pitch, z + lift, w, h, self.far) @ back, here, flags=cv.INTER_LINEAR)
        view = page[self.v0:self.v1, self.u0:self.u1]
        side = 0.25 * math.sin(yaw) / math.sin(TURN)
        lit = cv.addWeighted(self.nx, 0.30 * lx - side, self.ny, 0.30 * ly, 0.46, dtype=cv.CV_32F)      # (OpenCV 5 wants to be told)
        lit = cv.multiply(cv.min(cv.max(lit, 0.08), 1.0), self.f, scale=255)
        E, hf = cv.merge([self.a, cv.convertScaleAbs(lit)]), self.half
        if hf < 1:
            E = cv.resize(E, None, fx=hf, fy=hf, interpolation=cv.INTER_AREA)
        size = (math.ceil(here[0] * hf), math.ceil(here[1] * hf))
        kx, ky = E.shape[1] / self.a.shape[1], E.shape[0] / self.a.shape[0]
        S, back2 = np.diag([size[0] / here[0], size[1] / here[1], 1.0]) @ to, back @ np.diag([1 / kx, 1 / ky, 1.0])
        # as many as it takes for no step to show: the back and the front lie further apart the more it is turned
        n = int(min(48, max(4, math.ceil(hf * self.T * (abs(math.sin(yaw)) + abs(math.sin(pitch)) + 0.55 * max(w, h) / 2 / self.far)))))
        acc = None
        for j in range(n):
            u = j / (n - 1)
            q = cv.warpPerspective(E, S @ rise @ _flat(yaw, pitch, lift - self.T / 2 + self.T * u, w, h, self.far) @ back2, size, flags=cv.INTER_LINEAR)
            q = cv.multiply(q, (1.0, 0.42 + 0.58 * u, 0, 0))
            acc = q if acc is None else cv.max(acc, q)
        a, e = cv.split(acc if hf == 1 else cv.resize(acc, here, interpolation=cv.INTER_LINEAR))
        body = cv.LUT(cv.merge([e] * 3), self.side[:, None])
        view = self._over(view, cv.multiply(body, cv.merge([a] * 3), scale=1 / 255), a)
        # ---- the face, carved at its rim
        g = 2.1 * yaw / TURN
        gleam = np.clip(self.c * math.cos(g) + self.s * math.sin(g), 0, 1).astype(np.float32) ** 6
        gleam = cv.resize(gleam, (self.a.shape[1], self.a.shape[0]), interpolation=cv.INTER_CUBIC)
        L = cv.addWeighted(cv.addWeighted(self.nx, 0.34 * lx, self.ny, 0.34 * ly, 0.92, dtype=cv.CV_32F), 1.0, gleam, 0.16, 0, dtype=cv.CV_32F)
        col = cv.multiply(np.asarray(self.facef, np.float32), cv.merge([L.astype(np.float32)] * 3))
        col = cv.add(col, cv.merge([cv.multiply(gleam, self.f, scale=26)] * 3))
        col = cv.min(cv.convertScaleAbs(cv.max(col, 0.0)), self.a3)
        top = turn(self.a, self.T / 2)
        page[self.v0:self.v1, self.u0:self.u1] = self._over(view, turn(col, self.T / 2), top)
        if self.lights:
            Z = rise @ _flat(yaw, pitch, self.T / 2 + lift, w, h, self.far)

            def at(x, y):
                q = Z @ np.array([x, y, 1.0])
                return q[0] / q[2], q[1] / q[2]
            self.lights.on(page, None if getattr(self, "rest", False) else (yaw, pitch), tt, secs, at)
        if tell:
            M = np.zeros((h, w), np.uint8)
            M[self.v0:self.v1, self.u0:self.u1] = cv.max(a, top)
            return page, M
        return page


class Page:
    """A page of colour codes (vsg/geoart98.py), larger than the picture, that is turned as one stiff sheet; its letters stand on it as blocks.
    mask: where they are; None: nothing stands on it."""

    def __init__(self, P, mask, w, h):
        import numpy as np
        from . import anim
        cv = self.cv = anim.opencv()
        self.w, self.h, self.far = w, h, 1.9 * max(w, h)
        m = self.m = min(w, h)
        self.off = np.array([[1, 0, (w - P.shape[1]) / 2], [0, 1, (h - P.shape[0]) / 2], [0, 0, 1.0]])
        self.under, self.mask, self.T = P, None, 0.075 * m
        if mask is None:
            return
        on = (mask > 127).astype(np.uint8)
        r = max(1, round(0.004 * m))
        wide = cv.dilate(on, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))      # under the letters the page goes on as beside them
        _d, near = cv.distanceTransformWithLabels(wide, cv.DIST_L2, 5, labelType=cv.DIST_LABEL_PIXEL)
        code = np.zeros(near.max() + 1, np.uint16)
        free = wide == 0
        code[near[free]] = P[free]
        self.under = np.where(free, P, code[near]).astype(np.uint16)
        ys, xs = np.nonzero(on.max(1))[0], np.nonzero(on.max(0))[0]
        self.x0, self.y0, self.x1, self.y1 = xs[0], ys[0], xs[-1] + 1, ys[-1] + 1
        self.P, self.mask = P[self.y0:self.y1, self.x0:self.x1].copy(), mask[self.y0:self.y1, self.x0:self.x1].copy()

    def frame(self, yaw, pitch, high=0.0, up=0.0, n=0, dark=0):
        """dark: the first code of the colours as they are on the sides."""
        import numpy as np
        cv, w, h, T = self.cv, self.w, self.h, self.T
        see = lambda z: _flat(yaw, pitch, z, w, h, self.far) @ self.off
        if self.mask is None:
            return cv.warpPerspective(self.under, see(0), (w, h), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        out = cv.warpPerspective(self.under, see(0), (w, h), flags=cv.INTER_NEAREST, borderMode=cv.BORDER_REPLICATE)
        lift = (0.035 + 0.085 * high) * self.m if high or up else 0.0
        if lift:                                                              # it floats: its shadow lies on the page
            off = np.array([[1, 0, lift * 0.42], [0, 1, lift * 0.60], [0, 0, 1.0]])
            B = np.array([[1, 0, self.x0], [0, 1, self.y0], [0, 0, 1.0]])
            sh = cv.warpPerspective(self.mask, see(0) @ off @ B, (w, h)) > 127
            out = np.where(sh & (out < n), out + dark, out).astype(np.uint16)
        flat, rise = see, np.array([[1, 0, 0], [0, 1, -up * self.m], [0, 0, 1.0]])
        see = lambda z: rise @ flat(z + lift)
        P = [see(z) @ np.array([x, y, 1.0]) for z in (0, T) for x in (self.x0, self.x1) for y in (self.y0, self.y1)]
        X, Y = [q[0] / q[2] for q in P], [q[1] / q[2] for q in P]
        u0, v0, u1, v1 = max(0, int(min(X)) - 2), max(0, int(min(Y)) - 2), min(w, int(max(X)) + 3), min(h, int(max(Y)) + 3)
        A, B = np.array([[1, 0, -u0], [0, 1, -v0], [0, 0, 1.0]]), np.array([[1, 0, self.x0], [0, 1, self.y0], [0, 0, 1.0]])
        put = lambda img, z, how: cv.warpPerspective(img, A @ see(z) @ B, (u1 - u0, v1 - v0), flags=how)
        view = out[v0:v1, u0:u1]
        k = int(min(90, max(6, math.ceil(T * (abs(math.sin(yaw)) + abs(math.sin(pitch)) + 0.26) * 0.8))))
        lay = np.zeros(view.shape, np.uint8)
        for j in range(k):                                                    # the sides, from the page up to the face
            on = cv.threshold(put(self.mask, T * j / k, cv.INTER_LINEAR), 127, 255, cv.THRESH_BINARY)[1]
            lay = cv.max(lay, cv.min(on, 1 + int(200 * j / k)))
        side = np.concatenate([[0], dark + (np.arange(1, 256) - 1) * n * 0.34 / 200 % n]).astype(np.uint16)[lay]
        cv.copyTo(side, lay, view)
        on = cv.threshold(put(self.mask, T, cv.INTER_LINEAR), 127, 255, cv.THRESH_BINARY)[1]
        cv.copyTo(put(self.P, T, cv.INTER_NEAREST), on, view)
        return out


def cover(mask, yaw, pitch, high, up, w, h, solid):
    """Where the letters of a page that is turned are seen, sides and all. mask: on the larger page."""
    import numpy as np
    from . import anim
    cv = anim.opencv()
    off = np.array([[1, 0, (w - mask.shape[1]) / 2], [0, 1, (h - mask.shape[0]) / 2], [0, 0, 1.0]])
    out = None
    for j in range(9 if solid else 1):
        q = cv.warpPerspective(mask, np.array([[1, 0, 0], [0, 1, -up * min(w, h) * solid], [0, 0, 1.0]]) @ _flat(yaw, pitch, min(w, h) * (0.075 * j / 8 + ((0.035 + 0.085 * high) * solid if high or up else 0)), w, h, 1.9 * max(w, h)) @ off, (w, h))
        out = q if out is None else cv.max(out, q)
    return out


def lift(x, y, z, yaw, pitch, _high, _up, w, h):
    """Where something at the height z over the page is seen, and how much larger."""
    import numpy as np
    q = _flat(yaw, pitch, z, w, h, 1.9 * max(w, h)) @ np.array([x, y, 1.0])
    return q[0] / q[2], q[1] / q[2], 1 / q[2]


def scene(doc, w, h, graf, move, params):
    """What turns this design: letters set with stones are bodies of their own (bling3d.py)."""
    if getattr(doc, "solid", None):
        from . import bling3d
        return bling3d.Solid(doc, w, h, reach(params or {}, move), move, dials(params or {})[1], dials(params or {})[0])
    return Scene(doc, w, h, graf, reach(params or {}, move))


def frames(doc, w, h, n, secs, stop=None, move="sway", graf=False, params=None, tell=False):
    """The n frames of a looping video of a solid logo, several drawn at a time."""
    import os
    from collections import deque
    from concurrent.futures import ThreadPoolExecutor
    sc = scene(doc, w, h, graf, move, params)
    sc.rest = move == "rest"
    k = min(4, max(1, (os.cpu_count() or 2) // 2 + 1))
    with ThreadPoolExecutor(k) as pool:
        ahead, i = deque(), 0
        while ahead or i < n:
            while i < n and len(ahead) < k + 1 and not (stop and stop()):
                ahead.append(pool.submit(sc.frame, *posed(params or {}, i / n, secs, move), tell, i / n, secs))
                i += 1
            if not ahead:
                return
            yield ahead.popleft().result()
