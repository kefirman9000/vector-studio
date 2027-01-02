"""Metal logos as solid things that turn a little from side to side in videos: the letters get thickness, what lies behind them lies behind
them, and the light runs over them as they tilt. A logo that is an illusion stands out of its page like a relief instead."""
import math
import random

from .core import Doc, Shape, hex_to_rgb, luminance

BLING = {"bling_" + k for k in ("diamond", "glitter", "tour", "cover", "chain", "gold", "medal", "duo", "sign", "tags", "label", "pour", "plate", "lines", "halves", "giant", "script", "burn", "bars", "lens", "initial", "floor", "torii", "head", "love")}      # letters set with stones (bling.py)
SOLID = {"metal_slam", "metal_roots", "metal_drip", "metal_barbed", "metal_blade", "metal_web", "metal_flame", "metal_hair", "metal_cells", "metal_black", "metal_bones",
         "metal_steel", "metal_gore", "metal_own", "metal_holo"}
UNDER = {"cyber_sigil", "chrome_thorns", "ink_bleed", "lick_flames", "wire_hearts", "gem_studs", "night_moth"}      # the underground signs, cut out of thick plate
SOLID |= UNDER
MANY = {"charm_tray", "scratch_beasts"}                                       # pages of little things that move one by one
SOLID |= MANY
MODELS = {"heat_vision", "copy_drag", "head_forms", "head_wild", "head_many", "head_drank", "head_odd", "head_dream", "head_trip", "head_flow", "hand_odd", "hand_pair", "hand_palm", "hand_love", "hand_spa", "hand_ai", "hand_scan", "hand_dither", "hand_poster"}                                         # true solids (vsg/sculpt.py): seen from every side, drawn anew for every picture
ROUND = UNDER | MANY | MODELS                                                 # what can be seen from behind too
THIN = {"scratch_beasts": 0.03, "ink_bleed": 0.030, "cyber_sigil": 0.040, "gem_studs": 0.035, "wire_hearts": 0.030, "night_moth": 0.030, "lick_flames": 0.045, "charm_tray": 0.13}      # how thick (metal: 0.055)
GRAF = {"graf_" + k for k in ("dither", "dissolve", "ink", "glitch", "tag", "throw", "piece", "wild", "double")} | BLING      # writing that floats before its wall
RELIEF = {"phantom_grind", "grind_haze", "grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes"} | MODELS
TAU = math.tau
MOVES = {"auto": "Random", "tilt": "3D tilt, side to side", "side": "A little to the sides", "nod": "3D tilt, up and down", "circle": "3D tilt, round and round", "float": "Hover and tilt", "hover": "Hover", "wiggle": "Wiggle", "bang": "Headbang", "quake": "Earthquake",
         "spin": "Spin 360°", "slam": "Slam in, line by line", "drop": "Slam down from above", "letters": "Slam in, letter by letter", "crash": "Crash together from both sides", "stomp": "Stomp to the beat", "beat": "Bounce to a beat", "sweep": "Light sweep", "swing": "Swing like a pendant", "screw": "Chopped and slowed", "camera": "Camera move", "still": "Off (stands still)"}               # what a user can choose for the metal logos
TURN, TIP = math.radians(16), math.radians(7)
WAYS = {"tilt": "sway", "side": "side", "nod": "nod", "circle": "circle", "float": "float", "hover": "hover", "wiggle": "wiggle", "bang": "bang", "quake": "quake", "spin": "spin", "slam": "slam", "drop": "drop", "letters": "letters", "crash": "crash", "stomp": "stomp", "beat": "beat", "sweep": "sweep", "swing": "swing", "screw": "screw"}      # and what the videos call them
TURNS = tuple(WAYS.values())
SPINS = ("spin", "spin_back")                                                 # all the way round: only what stands free of its page (ROUND); put away for letters set with stones (their sides flicker), designs that had it hover and tilt
SLAMS = ("slam", "drop", "letters", "crash", "stomp")                          # they hit the page
SHOWS = (*SLAMS, "beat", "sweep", "swing", "screw")                                    # only for letters that are bodies (bling3d.py)
WORD = {"metal_volt", "metal_laser", "metal_blaze", "grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal"}      # these turn their letters as they draw them (moved, anim.TILT): the page, pools at its edges and all pixels stay straight
CARD = {"graf_sticker", "graf_wall"}                                          # pictures that turn as a whole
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
    return style in SOLID or style in RELIEF or style in GRAF or style in CARD or style in WORD


def fits(style, move):
    """The movement a style really makes: only what stands free of its page can turn all the way round."""
    return "spin" if move in SPINS and style in ROUND else "float" if move in SPINS else move


QUICK = {"wiggle": "float", "bang": "nod", "quake": "hover", "beat": "sweep", "stomp": "slam"}      # only for who asks for them: by chance a word gets the calm one instead


def way(params, style, seed):
    """What the logo of this design does: what was chosen, or one of the calm ways by chance."""
    how = _way(params, style, seed)
    return QUICK.get(how, how) if asked(params) == "auto" else how


def _way(params, style, seed):
    """What the logo of this design does: what was chosen, or one of the ways by chance. "auto": as it was before there was a choice of ways."""
    how = asked(params)
    if how in SPINS:
        how = fits(style, "spin")
    if how in SHOWS and not jewels(style, params):
        how = "float"
    if how != "auto" or not can(style):
        return how
    if style in UNDER or style in MANY or style in MODELS:
        g = random.Random(f"way{style}{seed}")
        return g.choice(["hover", "hover", "spin", "wiggle", "float"] if style in MANY else ["tilt", "side", "circle", "spin", "float"])
    from .params import RenderParams
    new = params.get("word_set", RenderParams.word_set) if isinstance(params, dict) else getattr(params, "word_set", RenderParams.word_set)
    if new < 12:
        return how
    g = random.Random(f"way{style}{seed}")
    if style in CARD | WORD and g.random() < 0.25:                                   # (they have enough going on: now and then the frame stays put)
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


def moved(tilt, w, h):
    """The matrix that turns something flat on a page w x h as the logo stands now (anim.TILT)."""
    import numpy as np
    yaw, pitch, high, up = tilt
    m, k = min(w, h), 1 + 0.03 * high
    grow = np.array([[k, 0, w / 2 * (1 - k)], [0, k, h / 2 * (1 - k) - up * m], [0, 0, 1.0]])
    return grow @ _flat(yaw, pitch, 0, w, h, 1.9 * max(w, h))


def spot(tilt, x, y, w, h):
    """Where a place of a turned page is seen."""
    M = moved(tilt, w, h)
    q = M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2], M[2, 0] * x + M[2, 1] * y + M[2, 2]
    return q[0] / q[2], q[1] / q[2]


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


CALM = {"hover": 8.0, "side": 5.0, "sweep": 6.4, "nod": 5.0, "circle": 5.0, "float": 6.5, "sway": 7.5}      # seconds that one turn of these takes


def _times(x):
    """So many whole turns in a loop: rather one fewer than hurried ones."""
    return max(1, int(x + 0.35))


def pose(tt, secs, move="sway", period=7.5, fast=1.0):
    """How it stands at loop time tt: (yaw, pitch, how high it floats 0..1, how far up in short sides of the page). It turns slowly to one side and
    back, nodding a little on the way; or it hovers."""
    if move == "rest":
        return 0.0, 0.0, 0.0, 0.0
    slow = CALM.get(move)
    if slow and secs * fast < slow:                                           # a short video has no time for a whole turn: it turns less far, never faster
        far = max(0.35, secs * fast / slow)
        y, p, high, up = _pose(tt, secs, move, period, fast)
        return y * far, p * far, high, up * far
    return _pose(tt, secs, move, period, fast)


def _pose(tt, secs, move, period, fast):
    if move == "hover":
        a, b = TAU * _times(secs * fast / 4.0) * tt, TAU * _times(secs * fast / 8.0) * tt
        return math.radians(4.5) * math.sin(b + 0.7), math.radians(3.0) * math.sin(a + 1.1), 0.5 + 0.5 * math.sin(a), 0.020 * math.sin(a)
    turns = lambda s: TAU * _times(secs * fast / s) * tt
    if move in SPINS:                                                         # slowly, and slower still while it can be read
        a, b = turns(10.0), turns(5.0)
        return a - 0.13 * math.sin(2 * a), math.radians(2.5) * math.sin(b), 0.35, 0.006 * math.sin(b)
    if move == "side":                                                        # a little to the left, a little to the right
        return math.radians(10) * math.sin(turns(5.0)), 0.0, 0.0, 0.0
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
    k = _times(secs * fast / period)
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

    def __init__(self, doc, w, h, graf=False, reach=(TURN, TIP), thick=0.055, near=False):
        """near: the page lies close behind it, and what runs off the page is made larger (the underground signs)."""
        import numpy as np
        from . import anim
        from .export import render
        self.graf, self.loose, self.near = graf, False, near
        self.dim = 0.22 if getattr(doc, "shine", False) else 1.0            # (light behind the letters leaves hardly any shadow)
        cv = self.cv = anim.opencv()
        self.w, self.h = w, h
        self.bg = hex_to_rgb(doc.background or "#FFFFFF")
        m = self.m = min(w, h)
        self.far = 1.9 * max(w, h)
        self.T = (0.016 if graf else thick) * m

        def sheet(layers):
            """(its colours on black, how much it covers) of some layers."""
            got = []
            for white in (False, True):
                d = Doc(doc.width, doc.height, "#000000")
                for n, shapes in layers:
                    c = "#000000" if n.startswith("Worn") else "#FFFFFF" if white else None      # (worn ink: the page shows through)
                    d.layer(n).extend(Shape(s.path, c or s.fill if s.fill else s.fill, c or s.stroke if s.stroke else s.stroke, s.width, s.cap, s.join, s.evenodd) for s in shapes)
                got.append(np.asarray(render(d, max(w, h)).convert("RGB")))
            return got[0], got[1][..., 0].copy()

        BACK = ("Behind", "Wall", "Page effect")
        from . import bling
        self.lights = bling.lights(doc, w / doc.width) if hasattr(doc, "gems") else None
        self.field = getattr(doc, "field", None) if not any("effect" in q[0] for q in doc.layers) else None      # a page that moves by itself
        page = lambda n: n in BACK or n.startswith("Behind ")
        logo = [q for q in doc.layers if not page(q[0]) and not q[0].startswith("Plate")]
        self.behind = [(q[0], q[1][self.field.n:] if self.field and q[0] == "Wall" else q[1]) for q in doc.layers if page(q[0])]
        self.wide = 1.0
        if self.behind:
            self.behind = sheet(self.behind)
            a = self.behind[1]
            if not getattr(doc, "framed", False) and (self.field or max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())):   # it runs off the page: larger, so that its end never shows
                self.wide = 1.0 if near else (1.12 if graf else ROOM) + 0.5 * max(0.0, reach[0] - TURN) + 0.8 * max(0.0, reach[1] - TIP)
        plates = [q for q in doc.layers if q[0].startswith("Plate")]
        self.plates = [sheet([q]) for q in plates]
        self.face, self.a = sheet(logo)
        self.full = near and bool(max(self.a[0].max(), self.a[-1].max(), self.a[:, 0].max(), self.a[:, -1].max()) > 60 and float((self.a[[0, -1]] > 60).mean() + (self.a[:, [0, -1]] > 60).mean()) > 0.06)
        if self.full:                                                         # it runs off the page as well: larger, so that its ends never show
            k = self.wide = 1.34
            M = np.array([[k, 0, (1 - k) * w / 2], [0, k, (1 - k) * h / 2]], np.float32)
            self.face, self.a = (cv.warpAffine(q, M, (w, h), flags=cv.INTER_CUBIC) for q in (self.face, self.a))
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
        far = np.abs(self.facef - np.array(self.bg, np.float32) * f[..., None]).max(2)      # it runs over the letters, not over a soft glow they stand in: that is nearly the colour of the page
        self.shiny = None if graf or near else cv.GaussianBlur(np.clip((far - 30) / 40, 0, 1).astype(np.float32), (0, 0), max(0.5, 0.0012 * m))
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

    def frame(self, yaw, pitch, high=0.0, up=0.0, tell=False, tt=0.0, secs=10.0, base=None):
        """tell: also where the letters are. base: a picture to stand on in place of its own page."""
        import numpy as np
        cv, w, h = self.cv, self.w, self.h
        if self.loose:                                                        # it turns all the way round, the page stays where it is
            c = math.cos(yaw)
            yaw = math.atan2(math.sin(yaw), c)
            if abs(c) < 0.05:                                                 # never quite on its edge
                yaw = math.copysign(math.acos(math.copysign(0.05, c)), yaw)
            if self.u0 or self.v0 or (self.u1, self.v1) != (w, h):
                self.u0, self.v0, self.u1, self.v1 = 0, 0, w, h
        lift, rise = (0.02 + 0.075 * high) * self.m if high or up else 0.0, np.array([[1, 0, 0], [0, 1, -up * self.m], [0, 0, 1.0]])
        bend = lambda img, z, k=1.0: cv.warpPerspective(img, rise @ _flat(yaw, pitch, z, w, h, self.far, k), (w, h), flags=cv.INTER_LINEAR)
        page = np.empty((h, w, 3), np.uint8)
        page[:] = self.bg if base is None else base
        if self.behind:
            G = (0.02 if self.graf else 0.10 if self.near else 0.42) * self.m
            col, a = self.behind
            H = _flat(0 if self.loose else yaw, 0 if self.loose else pitch, -G, w, h, self.far, (1 + G / self.far) * self.wide)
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
        if self.loose or self.near:
            lx = max(-2.2, min(1.1, lx))
        side = 0.25 * max(-1.3, min(1.3, math.sin(yaw) / math.sin(TURN)))
        lit = cv.addWeighted(self.nx, 0.30 * lx - side, self.ny, 0.30 * ly, 0.46, dtype=cv.CV_32F)      # (OpenCV 5 wants to be told)
        lit = cv.multiply(cv.min(cv.max(lit, 0.08), 1.0), self.f, scale=255)
        E, hf = cv.merge([self.a, cv.convertScaleAbs(lit)]), self.half
        if hf < 1:
            E = cv.resize(E, None, fx=hf, fy=hf, interpolation=cv.INTER_AREA)
        size = (math.ceil(here[0] * hf), math.ceil(here[1] * hf))
        kx, ky = E.shape[1] / self.a.shape[1], E.shape[0] / self.a.shape[0]
        S, back2 = np.diag([size[0] / here[0], size[1] / here[1], 1.0]) @ to, back @ np.diag([1 / kx, 1 / ky, 1.0])
        # as many as it takes for no step to show: the back and the front lie further apart the more it is turned
        n = int(min(150 if self.loose else 48, max(4, math.ceil(hf * self.T * (abs(math.sin(yaw)) + abs(math.sin(pitch)) + 0.55 * max(w, h) / 2 / self.far)))))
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
        g = 2.1 * (math.sin(yaw) * 1.9 if self.loose else yaw / TURN)
        gleam = np.clip(self.c * math.cos(g) + self.s * math.sin(g), 0, 1).astype(np.float32) ** 6
        gleam = cv.resize(gleam, (self.a.shape[1], self.a.shape[0]), interpolation=cv.INTER_CUBIC)
        gleam = gleam if self.shiny is None else cv.multiply(gleam, self.shiny)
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
        self.under, self.mask, self.T, self.hard = P, None, 0.075 * m, mask is not None
        if mask is None or not (mask > 127).any():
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
            return cv.warpPerspective(self.under, see(0), (w, h), flags=cv.INTER_NEAREST if self.hard else cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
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


def _flipped(doc):
    """The same thing seen from behind."""
    W = doc.width
    d = Doc(W, doc.height, doc.background)
    for n, shapes in doc.layers:
        d.layer(n).extend(shapes if n.startswith("Behind ") else [Shape(s.path.map(lambda x, y: (W - x, y)), s.fill, s.stroke, s.width, s.cap, s.join, s.evenodd) for s in shapes])
    return d


class Round:
    """A scene that can turn all the way round: its front and its back."""

    def __init__(self, doc, w, h, thick=0.055, near=True):
        self.sides = [Scene(d, w, h, False, thick=thick, near=near) for d in (doc, _flipped(doc))]
        self.full = self.sides[0].full
        for s in self.sides:
            s.loose = True

    def frame(self, yaw, pitch, high=0.0, up=0.0, tell=False, tt=0.0, secs=10.0, base=None):
        back = math.cos(yaw) < 0
        return self.sides[back].frame(yaw - math.pi if back else yaw, -pitch if back else pitch, high, up, tell, tt, secs, base)


class Crowd:
    """A page of many little things (layers named Item): the page lies still, and every one of them turns, floats or spins on its own."""

    def __init__(self, doc, w, h, move="hover", thick=0.05, params=None):
        import numpy as np
        from .export import render
        self.w, self.h, self.move, self.params = w, h, move, params or {}
        z = w / doc.width
        items = [q for q in doc.layers if q[0].startswith("Item ")]
        still = Doc(doc.width, doc.height, doc.background)
        still.layers = [q for q in doc.layers if not q[0].startswith(("Item ", "Worn"))]
        self.page = np.asarray(render(still, max(w, h)).convert("RGB"))
        worn = Doc(doc.width, doc.height, "#000000")
        for n, shapes in doc.layers:
            if n.startswith("Worn"):
                worn.layer(n).extend(Shape(s.path, "#FFFFFF", None, 0, evenodd=s.evenodd) for s in shapes)
        self.worn = np.asarray(render(worn, max(w, h)).convert("L")).astype(np.float32)[..., None] / 255
        self.bg = np.array(hex_to_rgb(doc.background), np.float32)
        self.items = []
        for i, (_n, shapes) in enumerate(items):
            B = [s.bbox() for s in shapes]
            x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)
            r = math.hypot(x1 - x0, y1 - y0) * 0.62
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            s = max(16, int(2 * r * z))
            d = Doc(2 * r, 2 * r, doc.background)
            d.layer("Item").extend(q.moved(r - cx, r - cy) for q in shapes)
            sc = Round(d, s, s, thick) if move == "spin" else Scene(d, s, s, False, reach(self.params, move), thick)
            self.items.append((sc, int(cx * z - s / 2), int(cy * z - s / 2), s, (i * 0.381966) % 1))

    def at(self, tt, secs):
        import numpy as np
        w, h = self.w, self.h
        pad = max([q[3] for q in self.items] or [0])
        out = np.empty((h + 2 * pad, w + 2 * pad, 3), np.uint8)
        out[:] = self.bg.astype(np.uint8)
        out[pad:pad + h, pad:pad + w] = self.page
        for sc, x, y, s, phase in self.items:
            if x + pad < 0 or y + pad < 0 or x + s + pad > w + 2 * pad or y + s + pad > h + 2 * pad:
                continue
            yaw, pitch, high, up = posed(self.params, (tt + phase) % 1.0, secs, self.move)
            v = out[y + pad:y + pad + s, x + pad:x + pad + s]
            v[:] = sc.frame(yaw, pitch, high, up * 1.6, base=v.copy())
        out = out[pad:pad + h, pad:pad + w].astype(np.float32)
        return (out + (self.bg - out) * self.worn).astype(np.uint8)


def _freed(doc):
    """The glow and the dust behind a logo put on a layer of their own, so that they lie still while it turns all the way round."""
    for i, (n, L) in enumerate(doc.layers):
        if n != "Logo" or len(L) < 3:
            continue
        box, k, g = (0, 0, doc.width, doc.height), 0, 0.03 * doc.width
        for s in L:                                                           # one within the other, from the whole page down; then specks
            b = s.bbox()
            inside = b[0] >= box[0] - g and b[1] >= box[1] - g and b[2] <= box[2] + g and b[3] <= box[3] + g
            if not (inside and (k or b[2] - b[0] > 0.9 * doc.width) or k and max(b[2] - b[0], b[3] - b[1]) < 0.02 * doc.width):
                break
            if inside and b[2] - b[0] > 0.1 * doc.width:
                box = b
            k += 1
        if k:
            out = Doc(doc.width, doc.height, doc.background)
            out.layers = doc.layers[:i] + [("Behind", L[:k]), (n, L[k:])] + doc.layers[i + 1:]
            return out
    return doc


def scene(doc, w, h, move="sway", style="", params=None, graf=None):
    """What turns this design: .at(moment, seconds, tell) is a picture of it, or with tell (the picture, where the letters are)."""
    thick, params = THIN.get(style, 0.055), params or {}
    if style in MANY and any(n.startswith("Item ") for n, _s in doc.layers):
        c = Crowd(doc, w, h, move, thick, params)
        plain = c.at
        c.at = lambda tt, secs, tell=False: (plain(tt, secs), None) if tell else plain(tt, secs)
        return c
    graf = style in GRAF if graf is None else graf
    if getattr(doc, "solid", None):                                           # letters set with stones are bodies of their own
        from . import bling3d
        sc = bling3d.Solid(doc, w, h, reach(params, move), move, dials(params)[1], dials(params)[0])
        sc.at = lambda tt, secs, tell=False: sc.frame(*posed(params, tt, secs, move), tell, tt, secs)
        return sc
    flat = lambda how: Scene(doc, w, h, graf, reach(params, how), thick, style in UNDER)
    sc = Round(_freed(doc) if style == "metal_steel" else doc, w, h, thick, style in UNDER) if move == "spin" else flat(move)
    if move == "spin" and sc.full:                                            # it reaches the edges of the page: there is no way round it
        sc, move = flat("sway"), "sway"
    k = 0.55 if sc.full else 1.0                                              # (what fills the page turns less)

    def at(tt, secs, tell=False):
        yaw, pitch, high, up = posed(params, tt, secs, move)
        return sc.frame(yaw * k, pitch * k, high, up, tell, tt, secs)
    sc.at = at
    return sc


def frames(doc, w, h, n, secs, stop=None, move="sway", style="", params=None, tell=False, graf=None):
    """The n frames of a looping video of a solid logo, several drawn at a time: as many as this computer does quickest."""
    import time
    from collections import deque
    from concurrent.futures import ThreadPoolExecutor

    from . import bling3d, card
    sc = scene(doc, w, h, move, style, params, graf)
    sc.rest = move == "rest"
    helped = False
    if isinstance(sc, bling3d.Solid) and card.WANT.get() and n >= 24:          # the graphics card
        name = getattr(card.find(), "name", "")
        helped = bool(name) and card.try_out(lambda: sc.at(0.13, secs, tell))
        card.HELPED.append(f"letters drawn on {name}" if helped else f"{name} was tried for the letters, the processor was quicker" if name else "no graphics card found for the letters")

    def one(tt):
        tok = card.USE.set(helped)
        try:
            return sc.at(tt, secs, tell)
        finally:
            card.USE.reset(tok)
    k, most = at_once(w, h)
    best, climbing, since, count, skip = 0.0, most > k, None, 0, k            # more and more at a time, as long as that is quicker
    with ThreadPoolExecutor(most) as pool:
        ahead, i = deque(), 0
        while ahead or i < n:
            while i < n and len(ahead) < k + 1 and not (stop and stop()):
                ahead.append(pool.submit(one, i / n))
                i += 1
            if not ahead:
                return
            yield ahead.popleft().result()
            if not climbing:
                continue
            count += 1
            if count == skip:
                since = time.perf_counter()
            elif count == skip + max(10, 3 * k):
                rate = (count - skip) / max(1e-6, time.perf_counter() - since)
                if rate < 1.05 * best:
                    k, climbing = k - 2, False
                elif k + 2 > most:
                    climbing = False
                else:
                    best, k, count, skip = rate, k + 2, 0, k + 4


def at_once(w, h):
    """How many frames of this size to draw at a time: (to begin with, at most). Each takes some 36 times as much memory as it has points."""
    import os
    cores = os.cpu_count() or 2
    k = min(4, max(1, cores // 2 + 1))
    room = (_free() - 1.5e9) / (36.0 * w * h)
    return k, max(k, int(min(12, cores - 1, room)))


def _free():
    """Memory that nobody uses, in bytes."""
    import os
    try:
        if os.name == "nt":
            import ctypes

            class Now(ctypes.Structure):
                _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(q, ctypes.c_ulonglong) for q in ("all", "free", "file", "file_free", "virtual", "virtual_free", "more")]
            m = Now()
            m.size = ctypes.sizeof(Now)
            return float(m.free) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) else 0.0
        return float(os.sysconf("SC_AVPHYS_PAGES") * os.sysconf("SC_PAGE_SIZE"))
    except Exception:
        return 0.0
