"""Little heads that hover round metal logos and bling letters as the eyeballs do (geoart98.Glass, orbs.py): the reference head (vsg/sculpt.py) without its neck, cast in metal,
turned towards whatever an eye in its place would look at. Each is a handful of flat shapes, for pictures and for every frame of a video alike."""
import functools
import math

import numpy as np

from . import anim, params
from .core import hex_to_rgb, mix

F32 = np.float32
BONE = ("#1B1624", "#4C4559", "#8B8398", "#C3BDCB", "#E6E2EA", "#F8F6FA", "#FFFFFF")
FIRE = ("#120804", "#3A1B0D", "#6E3A1E", "#A86637", "#D79A62", "#F4CFA0", "#FFF4E2")
DARK = ("#030305", "#0C0D12", "#1B1D26", "#3A3D4B", "#7E8394", "#D5D9E4", "#FFFFFF")
NAMES = ("gold", "chrome", "black", "rose", "marble", "bronze")


def ramp(name):
    """Seven shades of a metal, or of a colour (#RRGGBB)."""
    from . import bling as B
    if name.startswith("#"):
        return (mix(name, "#000000", 0.88), mix(name, "#000000", 0.66), mix(name, "#000000", 0.36), name, mix(name, "#FFFFFF", 0.34), mix(name, "#FFFFFF", 0.72), "#FFFFFF")
    return tuple({"gold": B.REAL["gold"], "chrome": B.REAL["silver"], "black": B.METAL["black"], "rose": B.METAL["rose"], "marble": BONE, "bronze": FIRE}[name])


@functools.lru_cache(maxsize=1500)
def _cut(glasses, yaw, pitch, n, fine=False):
    """The head as it stands, in units of its own radius: [(which material, tone 0..1 or None for its outline, rings)], the lowest first."""
    from . import sculpt as S
    from .headart import _head
    from .headpour import _cast_light, _glass_light
    from .trippy import _over
    from .ugkit import gauss
    solids, names = _head("ultimate", "none", glasses, True, 0.014, alone=True)
    u = 2.5 / n                                                                       # the grid goes a little further out than the head
    X, Y = np.meshgrid((np.arange(n) - (n - 1) / 2) * u, (np.arange(n) - (n - 1) / 2) * u)
    R = type("Grid", (), {"X": X, "Y": Y})
    M = S.rx(pitch / 100) @ S.ry(yaw / 100)
    o = S.look(lambda p: solids(p).min(0), R, M, 1.26, (0.0, 0.06), 80, key=("ball", glasses), fine=8)
    on = o["mask"]
    if not on.any():
        return ()
    w = np.full(on.shape, -1)
    w[on] = names[solids(o["at"][on].astype(F32)).argmin(0)]
    soft = lambda q: gauss(np.asarray(q, float), max(0.62, n / 210))
    m = on.astype(float)
    k = np.maximum(soft(m), 0.05)
    nx, ny, nz, ao = (soft(np.where(on, o[q], 0)) / k for q in ("nx", "ny", "nz", "ao"))      # evened out, and carried on a little past the edge
    d = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx, ny, nz = nx / d, ny / d, nz / d
    skin, glass = _cast_light("gold", nx, ny, nz, ao, np.ones(on.shape), o["at"]), _glass_light(nx, ny, nz, ao, o["at"])
    shape = lambda m, lv=0.0: (gauss(m.astype(float), 0.8) - 0.5) - lv
    put = lambda F: [[((a - (n - 1) / 2) * u, (b - (n - 1) / 2) * u) for a, b in r] for r in _over(F, 0.0) if len(r) > 5]
    e, out = shape(on), []
    if fine:                                                                          # no line round it: light that creeps round its edge from behind, as on a real thing in a room
        edge = np.clip(1 - nz, 0, 1) ** 2.6
        skin = np.clip(0.06 + 0.94 * skin + edge * (0.16 + 0.52 * np.clip(0.75 * nx - 0.45 * ny, 0, 1)), 0, 1)
        glass = np.clip(glass + 0.35 * edge, 0, 1)
    else:
        out.append((0, None, put(shape(on, -0.36))))
    for no, v, many in ((0, skin, 26 if fine else 11), (1, skin * 0.45, 9 if fine else 5), (2, glass, 12 if fine else 7)):
        m = w == no
        if m.sum() < 4:
            continue
        g = soft(np.where(m, v, 0)) / np.maximum(soft(m), 0.2)
        part = np.minimum(shape(m, -0.30 if no == 0 else -0.05), e)
        for i in range(int(many * max(0.0, np.percentile(g[m], 1.5))) if fine else 0, many):      # (the lowest lies under all of it: as dark as its edge, not black)
            r = put(part if not out or out[-1][0] != no or out[-1][1] is None else np.minimum((g - i / many) * 6, part))
            if r:
                out.append((no, (i + 0.5) / many, r))
    return tuple(out)


def _shade(C, v):
    v = max(0.0, min(0.999, v)) * (len(C) - 1)
    return mix(C[int(v)], C[int(v) + 1], v - int(v))


def pieces(x, y, r, look, C, glasses=True, live=False, no=0, t=0.0):
    """[([rings], colour)]: a head of the radius r at (x, y). look: where it looks (sideways, down), as the sine of the angle; C: seven shades. no: its number, t: the loop time:
    it hovers, each in a way of its own: it turns a little to this side and that, nods, leans, and comes nearer and goes away again."""
    yaw, pitch = (math.asin(max(-0.95, min(0.95, q))) for q in look)
    fine = params.get().word_set >= 44
    n = (150 if fine else 96 if live else 150) if anim.opencv() is not None else 84
    P, lean = [], 0.0
    if fine:
        own = lambda k: (math.sin(no * 12.9898 + k * 78.233) * 43758.5453) % 1.0
        wave = lambda k, secs: math.sin(math.tau * (anim.per_loop(secs * (0.85 + 0.3 * own(k))) * t + own(k + 9)))
        yaw, pitch = 0.55 * yaw + 0.40 * wave(1, 7.0), 0.5 * pitch + 0.13 * wave(2, 5.5)
        lean, y, r = 0.13 * wave(3, 8.0), y + 0.07 * r * wave(4, 5.0), r * (1 + 0.055 * wave(5, 7.5))
        yaw, pitch = round(yaw * 80) / 80, round(pitch * 45) / 45             # (steps that nobody sees)
    co, si = math.cos(lean), math.sin(lean)
    for no, v, rings in _cut(glasses, round(125 * yaw) if not fine else 100 * yaw, round(70 * pitch) if not fine else 100 * pitch, n, fine):
        P.append(([[(x + r * (a * co - b * si), y + r * (a * si + b * co)) for a, b in q] for q in rings], mix(C[0], "#000000", 0.55) if v is None else _shade(DARK if no == 2 else C, v)))
    return P


def of(glass, no):
    """(its seven shades, whether it wears sunglasses) of the head number no among the balls of a metal logo: all of one metal, or each of another."""
    a, b = glass.turn[0][0], glass.turn[no % 64][1]
    tints = getattr(glass, "tints", None)
    if tints:
        return ramp("#%02X%02X%02X" % tuple(int(q) for q in tints[no % 64])), b < 0.6
    return ramp(NAMES[no % 3] if a > 0.72 else NAMES[int(a / 0.72 * 2.999) % 6] if a < 0.60 else NAMES[3 + int(b * 2.99)]), b < 0.6


def lay(sub, x, y, r, look, C, glasses, no=0, t=0.0):
    """One on a picture (h x w x 3, numbers with a point, changed in place); x, y and r in its pixels."""
    P, cv = pieces(x, y, r, look, C, glasses, True, no, t), anim.opencv()
    if cv is not None:
        img = np.ascontiguousarray(np.clip(sub + 0.5, 0, 255).astype(np.uint8))
        for R, c in P:
            cv.fillPoly(img, [np.round((np.array(q) - 0.5) * 16).astype(np.int32) for q in R], hex_to_rgb(c), cv.LINE_AA, 4)
        sub[:] = img
        return
    from PIL import Image, ImageChops, ImageDraw
    img = Image.fromarray(np.clip(sub + 0.5, 0, 255).astype(np.uint8))
    h, w = sub.shape[:2]
    for R, c in P:
        m = Image.new("1", (w * 2, h * 2))
        for q in R:
            one = Image.new("1", m.size)
            ImageDraw.Draw(one).polygon([(a * 2, b * 2) for a, b in q], fill=1)
            m = ImageChops.logical_xor(m, one)
        img.paste(hex_to_rgb(c), (0, 0), m.convert("L").resize((w, h), Image.BOX))
    sub[:] = np.asarray(img)
