"""Built on the patterned face and outlined block references (own designs, general techniques):
  portrait_tiles - front-on portraits in coloured tiles, every one a different person
  pattern_beasts - animals made of round forms and patterns, one to a tile
  pattern_hills  - rolling hills, trees and a ringed sun, each area with its own pattern
  toy_stack      - a town of stacked toy blocks, arches, drums and eyes with a light outline"""
import math

import pyclipper
import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, _clip, _ell, _grad, _out, _page, _polys, _put, _rot
from .geoart11 import _pattern, _steps
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC, _union
from .retro3d import seal

UNI = pc.CT_UNION
SETS = [("#EDE7F2", "#141018", ["#FF2E8A", "#7A1EC8", "#1E9CFF", "#C864FF", "#FFB43A", "#12B8A6"]), ("#FFF3E0", "#17122B", ["#FF5A3C", "#0E8C8C", "#2A4CC8", "#FFC23A", "#7A1E3C", "#6AC8B0"]),
        ("#F2F6F4", "#0E1A20", ["#F2B51E", "#E0405E", "#127A6A", "#4AB8E8", "#3C2A7A", "#F08A3C"]), ("#1C1436", "#0A0618", ["#FF5CA8", "#5C4CFF", "#14C8C0", "#FFD84A", "#A81E8C", "#FF7A3C"]),
        ("#F7E9D7", "#1E1A18", ["#C8452E", "#E8A33C", "#2F5D62", "#8FB39A", "#5A2A3A", "#E88F6B"])]
SKIN = ["#FFD3B8", "#F6B999", "#D99770", "#B87550", "#8A5238", "#5E3626"]
PATS = ["scales", "zig", "dots", "loops", "lines", "bars"]


def _join(P):
    return _union([q if pc.Orientation(q) else q[::-1] for q in P])


class Kit:
    """Draws flat patterned forms in the unit square of one tile (x right, y down, 0 in the middle)."""

    def __init__(self, doc, layer, ink):
        self.doc, self.layer, self.ink = doc, layer, ink
        self.frame(0, 0, 1, None)

    def frame(self, cx, cy, U, clip):
        self.cx, self.cy, self.U, self.clip = cx, cy, U, clip

    def poly(self, *rings):
        return _polys([[(self.cx + x * self.U, self.cy + y * self.U) for x, y in r] for r in rings])

    def ell(self, x, y, rx, ry=None, a0=0.0, a1=2 * math.pi, rot=0.0):
        return self.poly(_rot(_ell(x, y, rx, rx if ry is None else ry, a0, a1, 64), rot, x, y))

    def box(self, x0, y0, x1, y1, r=None):
        r = min(x1 - x0, y1 - y0) / 2 if r is None else min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        h = math.pi / 2
        return self.poly(_ell(x1 - r, y0 + r, r, r, -h, 0, 20) + _ell(x1 - r, y1 - r, r, r, 0, h, 20) + _ell(x0 + r, y1 - r, r, r, h, 2 * h, 20) + _ell(x0 + r, y0 + r, r, r, 2 * h, 3 * h, 20))

    def put(self, P, c, pat=None, s=0.09, pc_=None, side=False):
        if self.clip and P:
            try:
                P = _clip(P, self.clip, AND)
            except pyclipper.ClipperException:                                # a sliver without any area: nothing to print
                return
        if not P:
            return
        if isinstance(c, (list, tuple)):
            a, b = (0, 1) if not side else (1, 0)
            ys, xs = [y / SC for r in P for _, y in r], [x / SC for r in P for x, _ in r]
            _grad(self.doc, self.layer, P, (min(xs), min(ys)), (max(xs) if a else min(xs), max(ys) if b else min(ys)), _steps(list(c), 26))
            c = c[0]
        else:
            _put(self.doc, self.layer, P, c)
        if pat:
            _put(self.doc, self.layer, _pattern(pat, P, self.U * s, self.U), pc_ or mix(c, "#FFFFFF" if luminance(c) < 0.4 else self.ink, 0.34))

    def two(self, f):
        for s in (-1, 1):
            f(s)


def _cells(rng, W, H, counts):
    """Splits the page into near-square tiles; counts are tiles along the short side."""
    m = min(W, H)
    n = rng.choice(counts)
    nx, ny = (max(1, round(W / m * n)), n) if W >= H else (n, max(1, round(H / m * n)))
    w, h = W / nx, H / ny
    return [(i * w, j * h, w, h) for j in range(ny) for i in range(nx)]


def _ground(k, rng, x, y, w, h, bg, cols):
    """What stands behind a figure: halo, rays, arches or half and half."""
    T = _polys([_rect(x, y, x + w, y + h)])
    _put(k.doc, k.layer, T, bg)
    kind = rng.choice(["disc", "rays", "rings", "arch", "split"])
    a, b = cols
    if kind == "disc":
        k.put(k.ell(0, -0.08, 0.42), a)
    elif kind == "rays":
        n = 14
        k.put(k.poly(*[[(0, 0), (2 * math.cos((q - 0.25) / n * 2 * math.pi), 2 * math.sin((q - 0.25) / n * 2 * math.pi)), (2 * math.cos((q + 0.25) / n * 2 * math.pi), 2 * math.sin((q + 0.25) / n * 2 * math.pi))] for q in range(n)]), mix(bg, a, 0.55))
    elif kind == "rings":
        for q, r in enumerate((0.62, 0.54, 0.46, 0.38)):
            k.put(k.ell(0, -0.08, r), (a, bg)[q % 2])
    elif kind == "arch":
        k.put(k.box(-0.44, -0.46, 0.44, 1.2, 0.44), a)
        k.put(k.box(-0.37, -0.39, 0.37, 1.2, 0.37), b)
    else:
        k.put(_polys([_rect(x + w / 2, y, x + w, y + h)]), a)


# ---------------------------------------------------------------- people
def _person(k, rng, cols, skin):
    ink, pale = k.ink, "#FFFFFF"
    hair, cloth, ring, lid, band = rng.sample(cols, 5)
    if luminance(skin) > 0.35 and rng.random() < 0.4:
        hair = mix(hair, ink, 0.6)
    dark = mix(skin, ink, 0.2)
    p1, p2 = rng.sample(PATS, 2)
    style = rng.choice(["afro", "long", "bob", "buns", "bun", "turban", "hat", "beard", "crop", "curls", "braids"])
    shape = rng.choice(["oval", "long", "square"])
    fw, chin = {"oval": (0.165, 0.17), "long": (0.15, 0.2), "square": (0.17, 0.16)}[shape]
    # behind the head
    back = {"afro": lambda: k.ell(0, -0.13, 0.315, 0.3), "long": lambda: k.box(-0.25, -0.37, 0.25, 0.36, 0.22), "bob": lambda: _clip(k.box(-0.26, -0.37, 0.26, 0.4, 0.2), k.box(-0.26, -0.4, 0.26, 0.14, 0.05), AND),
            "buns": lambda: _join(k.ell(-0.2, -0.32, 0.1) + k.ell(0.2, -0.32, 0.1) + k.ell(0, -0.14, 0.215, 0.24)), "bun": lambda: _join(k.ell(0, -0.4, 0.095) + k.ell(0, -0.15, 0.21, 0.235)),
            "curls": lambda: _join([q for t in range(13) for q in k.ell(0.235 * math.cos(t * 0.4 - 3.97 + 0.0), -0.13 + 0.225 * math.sin(t * 0.4 - 3.97), 0.085)] + k.ell(0, -0.12, 0.22)),
            "braids": lambda: k.ell(0, -0.14, 0.215, 0.235)}.get(style)
    if back:
        k.put(back(), hair, p1)
    # shoulders and what is worn on them
    body = _clip(k.box(-0.43, 0.27, 0.43, 1.2, 0.2), k.poly(_rect(-2, 0, 2, 0.8)), AND)
    k.put(body, [cloth, mix(cloth, ink, 0.3)], p2)
    if style == "braids":
        def braid(s):
            for q in range(7):
                k.put(k.ell(s * (0.21 + 0.012 * q), 0.0 + q * 0.062, 0.045, 0.04), hair if q % 2 else mix(hair, pale, 0.25))
            k.put(k.ell(s * 0.292, 0.435, 0.03), ring)
        k.two(braid)
    k.put(k.box(-0.075, 0.02, 0.075, 0.36, 0.07), dark)
    neck = rng.choice(["beads", "collar", "v", "roll", "none"])
    if neck == "beads":
        for q in range(9):
            t = math.pi * (0.04 + 0.92 * q / 8)
            k.put(k.ell(0.15 * math.cos(t), 0.27 + 0.11 * math.sin(t), 0.017 + 0.012 * math.sin(t)), (ring, pale)[q % 2])
    elif neck == "collar":
        k.two(lambda s: k.put(k.poly([(0, 0.4), (s * 0.075, 0.24), (s * 0.19, 0.3), (s * 0.1, 0.42)]), band))
    elif neck == "v":
        k.put(k.poly([(-0.1, 0.27), (0.1, 0.27), (0, 0.42)]), dark)
        k.put(k.ell(0, 0.42, 0.026), ring)
    elif neck == "roll":
        k.put(k.box(-0.11, 0.2, 0.11, 0.31, 0.04), band, "bars", s=0.05)
    # ears, earrings, face
    k.two(lambda s: k.put(k.ell(s * fw, -0.07, 0.04, 0.05), dark))
    if style != "turban" or rng.random() < 0.5:
        er = rng.choice(["disc", "drop", "hoop", "none"])

        def ear(s):
            if er == "disc":
                for r, c in ((0.046, ink), (0.034, ring), (0.015, pale)):
                    k.put(k.ell(s * (fw + 0.025), 0.02, r), c)
            elif er == "drop":
                k.put(k.poly([(s * (fw + 0.02), -0.025), (s * (fw + 0.055), 0.07), (s * (fw - 0.015), 0.07)]), ring)
                k.put(k.ell(s * (fw + 0.02), 0.09, 0.02), band)
            elif er == "hoop":
                k.put(k.ell(s * (fw + 0.018), 0.03, 0.05), ring)
                k.put(k.ell(s * (fw + 0.018), 0.03, 0.034), mix(cloth, pale, 0.4))
        k.two(ear)
    face = {"oval": lambda: k.ell(0, -0.055, fw, chin + 0.055), "long": lambda: k.box(-fw, -0.29, fw, chin - 0.01, 0.14), "square": lambda: k.box(-fw, -0.28, fw, chin - 0.01, 0.09)}[shape]()
    k.put(face, skin)
    shade = rng.random() < 0.6
    if shade:                                                                # one side of the face turned from the light
        k.put(_clip(face, k.poly(_rect(0, -1, 1, 1)), AND), mix(skin, rng.choice([ink, cols[0], cols[1]]), 0.17))
    # beard
    if style == "beard":
        brd = _clip(face, k.poly(_rect(-1, 0.0, 1, 1)), AND)
        k.put(_join(brd + k.ell(0, 0.12, fw * 0.86, 0.15)), hair, p1, s=0.07)
    # cheeks, nose, mouth
    if style != "beard":
        k.two(lambda s: k.put(k.ell(s * fw * 0.62, 0.02, 0.03), mix(cols[0], skin, 0.45)))
    n = rng.choice(["wedge", "line", "round"])
    if n == "wedge":
        k.put(k.poly([(0, -0.12), (0.045, 0.015), (0, 0.015)]), mix(skin, ink, 0.34))
    elif n == "line":
        k.put(_join(k.box(-0.008, -0.12, 0.008, 0.02, 0.004) + k.box(-0.008, 0.005, 0.04, 0.02, 0.004)), mix(skin, ink, 0.55))
    else:
        k.put(k.box(-0.022, -0.12, 0.022, 0.02), mix(skin, ink, 0.26))
    lip = cols[0] if luminance(skin) > 0.12 else mix(cols[0], pale, 0.15)
    mo = rng.choice(["lips", "smile", "kiss"])
    if style == "beard" or mo == "smile":
        k.put(k.ell(0, 0.055, 0.052, 0.046, 0, math.pi), pale if style == "beard" else lip)
        if style == "beard":
            k.put(_join(k.ell(-0.036, 0.045, 0.044, 0.02, rot=-0.25) + k.ell(0.036, 0.045, 0.044, 0.02, rot=0.25)), mix(hair, ink, 0.3))
    elif mo == "lips":
        k.put(_join(k.ell(-0.02, 0.063, 0.031, 0.015, rot=-0.18) + k.ell(0.02, 0.063, 0.031, 0.015, rot=0.18) + k.ell(0, 0.076, 0.036, 0.018)), lip)
    else:
        k.put(k.poly([(-0.045, 0.06), (0, 0.047), (0.045, 0.06), (0, 0.095)]), lip)
        k.put(k.poly([(-0.045, 0.06), (0.045, 0.06), (0, 0.069)]), mix(lip, ink, 0.45))
    # eyes
    look = rng.choice(["ring", "lid", "almond", "glasses", "shades", "closed"])
    ex, ey = fw * 0.48, -0.09

    def eye(s):
        x = s * ex
        if look == "closed":
            k.put(k.ell(x, ey, 0.046, 0.03, 0, math.pi), lid)
            k.put(k.box(x - 0.05, ey - 0.005, x + 0.05, ey + 0.005, 0.005), ink)
            return
        if look == "shades":
            k.put(k.box(x - 0.068, ey - 0.042, x + 0.068, ey + 0.048, 0.035), ink)
            k.put(k.box(x - 0.055, ey - 0.03, x + 0.055, ey + 0.036, 0.028), [ring, mix(ring, ink, 0.55)])
            k.put(k.poly([(x - 0.03, ey + 0.036), (x - 0.012, ey + 0.036), (x + 0.024, ey - 0.03), (x + 0.006, ey - 0.03)]), mix(ring, pale, 0.55))
            return
        if look == "almond":
            k.put(_clip(k.ell(x, ey + 0.034, 0.063), k.ell(x, ey - 0.034, 0.063), AND), pale)
        else:
            k.put(k.ell(x, ey, 0.044), pale)
        k.put(k.ell(x, ey, 0.027), ring)
        k.put(k.ell(x, ey, 0.015), ink)
        k.put(k.ell(x + 0.008, ey - 0.008, 0.005), pale)
        if look == "lid":
            k.put(k.ell(x, ey, 0.047, 0.047, math.pi, 2 * math.pi), lid)
        if look == "glasses":
            R = k.ell(x, ey, 0.068) + [k.ell(x, ey, 0.056)[0][::-1]]
            k.put(R, band if luminance(band) < 0.5 else ink)
    k.two(eye)
    if look in ("glasses", "shades"):
        k.put(k.box(-0.018, ey - 0.012, 0.018, ey, 0.004), (band if luminance(band) < 0.5 else ink) if look == "glasses" else ink)
    if look != "shades":
        top = ey - (0.092 if look == "glasses" else 0.072)
        k.two(lambda s: k.put(k.ell(s * ex, top + 0.012, 0.05, 0.024, math.pi, 2 * math.pi, rot=s * 0.1), mix(hair, ink, 0.45)))
    # over the forehead
    top = _clip(face, k.poly(_rect(-1, -1, 1, -0.185)), AND)
    if style in ("long", "bob", "curls", "braids", "buns"):
        cut = rng.choice(["fringe", "part", "sweep"])
        if cut == "fringe":
            k.put(top, mix(hair, ink, 0.18))
        elif cut == "part":
            k.two(lambda s: k.put(_clip(face, k.ell(s * fw, -0.3, fw * 0.98, 0.17), AND), mix(hair, ink, 0.18)))
        else:
            k.put(_clip(face, k.ell(-fw * 0.7, -0.33, fw * 1.75, 0.19), AND), mix(hair, ink, 0.18))
    elif style in ("afro", "bun", "crop", "beard"):
        if style in ("crop", "beard"):
            k.put(_join(_clip(k.ell(0, -0.17, fw * 1.08, 0.19), k.poly(_rect(-1, -1, 1, -0.19)), AND)), hair, p1 if style == "crop" else None, s=0.06)
        else:
            k.put(_clip(face, k.poly(_rect(-1, -1, 1, -0.215)), AND), mix(hair, ink, 0.18))
        if style in ("afro", "bun") and rng.random() < 0.6:
            k.put(_clip(k.box(-fw - 0.02, -0.255, fw + 0.02, -0.19, 0.02), k.poly(_rect(-1, -1, 1, 1)), AND), band, "dots", s=0.05)
    elif style == "turban":
        k.put(k.ell(0, -0.29, 0.215, 0.135), [band, mix(band, ink, 0.25)])
        for q, a in enumerate((-0.5, 0.0, 0.5)):
            L = _clip(k.ell(0, -0.29, 0.215, 0.135), k.ell(-0.2 + 0.2 * q, -0.35, 0.17, 0.05, rot=0.5 - q * 0.5), AND)
            k.put(L, mix(band, pale, 0.18 + 0.12 * q), "bars" if q == 1 else None, s=0.05)
        k.put(k.ell(0, -0.27, 0.032), ring)
        k.put(k.ell(0, -0.27, 0.015), pale)
    elif style == "hat":
        k.two(lambda s: k.put(k.box(min(s * fw * 0.9, s * (fw + 0.05)), -0.24, max(s * fw * 0.9, s * (fw + 0.05)), 0.02, 0.025), hair))
        k.put(_clip(k.box(-0.165, -0.45, 0.165, 0, 0.09), k.poly(_rect(-1, -1, 1, -0.2)), AND), band, p1)
        k.put(k.poly(_rect(-0.165, -0.265, 0.165, -0.215)), ring)
        k.put(k.box(-0.29, -0.225, 0.29, -0.18), mix(band, ink, 0.4))


def portrait_tiles(rng, W, H, pal=None):
    bg, ink, cols = rng.choice(SETS)
    doc = Doc(W, H, bg)
    doc.layer("People")
    k = Kit(doc, "People", ink)
    last = None
    cells = _cells(rng, W, H, [1, 2, 2, 2, 3])
    for x, y, w, h in cells:
        U = min(w, h) * 1.02
        k.frame(x + w / 2, y + h - U * 0.49, U, _polys([_rect(x, y, x + w, y + h)]))
        t = rng.choice([c for c in cols + [bg] if c != last])
        last = t
        a, b = rng.sample([c for c in cols + [bg] if c != t], 2)
        _ground(k, rng, x, y, w, h, t, (mix(a, bg, 0.25), mix(b, bg, 0.35)))
        _person(k, rng, cols, rng.choice(SKIN))
    seal(doc, W, H)
    one = len(cells) == 1
    title = ("Geometric Portrait Of A Person With Patterned Clothes, Colorful Modern Avatar, Bold Flat Character Poster" if one else
             "Colorful Portraits Of Diverse People With Patterned Hair And Clothes, Modern Geometric Avatars In Bright Tiles, Flat Community Illustration")
    return doc, _out("portrait_tiles", "Patterned Portrait Tiles", title, ["Geometric Portrait", "Patterned Avatar", "Bold Flat Character"] if one else ["Diverse People Portraits", "Geometric Avatar Tiles", "Patterned Portraits"],
                     "Front-on portraits in bright tiles; hair, clothes, glasses and faces are different every time.",
                     ["people", "portraits", "diverse", "faces", "avatars", "community", "pattern", "characters", "diversity", "tiles", "modern"], cols, bg)


# ---------------------------------------------------------------- animals
def _beast(k, rng, cols, kind):
    ink, pale = k.ink, "#FFFFFF"
    a, b, c, d = rng.sample(cols, 4)
    p1, p2 = rng.sample(PATS, 2)
    soft = mix(a, pale, 0.72)
    dk = mix(a, ink, 0.35)

    def eyes(x, y, r, iris=None):
        def one(s):
            k.put(k.ell(s * x, y, r), pale)
            k.put(k.ell(s * x, y, r * 0.68), iris or c)
            k.put(k.ell(s * x, y, r * 0.4), ink)
            k.put(k.ell(s * x + r * 0.16, y - r * 0.2, r * 0.13), pale)
        k.two(one)

    def body(w=0.33, y=0.2, col=None, belly=True):
        k.put(k.box(-w, y, w, 1.2, w * 0.8), [col or a, mix(col or a, ink, 0.3)], p2, s=0.1)
        if belly:
            k.put(k.ell(0, 0.56, w * 0.6, 0.27), soft, "scales", s=0.07, pc_=mix(soft, a, 0.5))
    if kind in ("cat", "fox", "tiger"):
        body()
        k.two(lambda s: (k.put(k.poly([(s * 0.29, -0.4), (s * 0.05, -0.23), (s * 0.28, -0.08)]), a), k.put(k.poly([(s * 0.255, -0.33), (s * 0.12, -0.22), (s * 0.25, -0.13)]), b)))
        if kind == "fox":
            head = _join(k.poly([(-0.29, -0.13), (0.29, -0.13), (0.0, 0.24)]) + k.ell(0, -0.12, 0.29, 0.16))
            k.put(head, a)
            k.two(lambda s: k.put(_clip(head, k.ell(s * 0.27, 0.05, 0.235, 0.17), AND), pale))
            eyes(0.125, -0.07, 0.048)
            k.put(k.ell(0, 0.205, 0.045, 0.036), ink)
            k.put(_clip(head, k.box(-0.035, -0.4, 0.035, -0.12, 0.035), AND), b, "bars", s=0.05)
        else:
            head = k.box(-0.28, -0.25, 0.28, 0.2, 0.19)
            k.put(head, a, "dots" if kind == "cat" and rng.random() < 0.5 else None, s=0.08)
            if kind == "tiger":
                def st(s):
                    for q in range(3):
                        k.put(_clip(head, k.poly([(s * 0.3, -0.11 + q * 0.09), (s * 0.3, -0.06 + q * 0.09), (s * 0.17, -0.07 + q * 0.085)]), AND), ink)
                k.two(st)
                for q, wd in enumerate((0.1, 0.07, 0.04)):
                    k.put(k.poly([(-wd, -0.245 + q * 0.045), (wd, -0.245 + q * 0.045), (0, -0.21 + q * 0.045)]), ink)
            else:
                k.put(_clip(head, k.box(-0.05, -0.4, 0.05, -0.02, 0.05), AND), b)
            eyes(0.125, -0.04, 0.062)
            k.put(_join(k.ell(-0.05, 0.105, 0.068, 0.056) + k.ell(0.05, 0.105, 0.068, 0.056)), pale)
            k.put(k.poly([(-0.035, 0.045), (0.035, 0.045), (0, 0.085)]), d)

            def wh(s):
                for q in (-0.12, 0.05, 0.22):
                    k.put(k.poly([(s * 0.13, 0.1 + q * 0.1), (s * 0.34, 0.1 + q * 0.42 - 0.004), (s * 0.34, 0.1 + q * 0.42 + 0.004)]), ink)
            k.two(wh)
        k.put(k.box(-0.15, 0.225, 0.15, 0.27, 0.02), d)
        k.put(k.ell(0, 0.29, 0.034), c)
    elif kind == "owl":
        k.put(k.box(-0.3, -0.36, 0.3, 1.0, 0.27), a, p1, s=0.1)
        k.two(lambda s: k.put(k.poly([(s * 0.3, -0.42), (s * 0.06, -0.33), (s * 0.29, -0.16)]), dk))
        k.put(k.ell(0, 0.42, 0.2, 0.3), soft, "scales", s=0.09, pc_=mix(soft, b, 0.8))
        k.two(lambda s: k.put(_clip(k.ell(s * 0.4, 0.3, 0.2, 0.33), k.box(-0.3, -0.36, 0.3, 1.0, 0.27), AND), b, "lines", s=0.07))

        def oe(s):
            for r, cc in ((0.15, d), (0.118, pale), (0.08, c), (0.048, ink)):
                k.put(k.ell(s * 0.133, -0.14, r), cc)
            k.put(k.ell(s * 0.133 + 0.014, -0.158, 0.013), pale)
        k.two(oe)
        k.put(k.poly([(-0.042, -0.09), (0.042, -0.09), (0, 0.03)]), cols[3] if cols[3] != a else c)
    elif kind == "lion":
        body(col=b)
        n = 14
        for q in range(n):
            t = 2 * math.pi * q / n
            k.put(k.ell(0.225 * math.cos(t), -0.05 + 0.225 * math.sin(t), 0.125, 0.062, rot=t), (a, c)[q % 2], "lines" if q % 2 else None, s=0.05)
        k.two(lambda s: k.put(k.ell(s * 0.155, -0.2, 0.05), b))
        k.put(k.box(-0.18, -0.23, 0.18, 0.15, 0.15), soft)
        k.put(k.box(-0.03, -0.23, 0.03, 0.05, 0.03), b)
        eyes(0.088, -0.06, 0.044, d)
        k.put(k.ell(0, 0.045, 0.05, 0.036), ink)
        k.put(_join(k.ell(-0.034, 0.098, 0.04, 0.03) + k.ell(0.034, 0.098, 0.04, 0.03)), pale)
    elif kind == "rabbit":
        body(w=0.27)
        k.two(lambda s: (k.put(k.ell(s * 0.11, -0.3, 0.068, 0.2, rot=s * 0.12), a), k.put(k.ell(s * 0.11, -0.29, 0.034, 0.15, rot=s * 0.12), b, "bars", s=0.05)))
        k.put(k.ell(0, -0.01, 0.23, 0.205), a)
        k.two(lambda s: k.put(k.ell(s * 0.145, 0.065, 0.045), mix(b, a, 0.3)))
        eyes(0.105, -0.045, 0.05)
        k.put(k.poly([(-0.028, 0.035), (0.028, 0.035), (0, 0.065)]), d)
        k.put(k.poly(_rect(-0.024, 0.09, -0.002, 0.135), _rect(0.002, 0.09, 0.024, 0.135)), pale)
        k.two(lambda s: k.put(k.poly([(0, 0.27), (s * 0.12, 0.21), (s * 0.12, 0.33)]), d))
        k.put(k.ell(0, 0.27, 0.03), c)
    elif kind == "bear":
        body(w=0.36)
        k.two(lambda s: (k.put(k.ell(s * 0.21, -0.24, 0.088), a), k.put(k.ell(s * 0.21, -0.24, 0.05), b)))
        k.put(k.box(-0.275, -0.28, 0.275, 0.2, 0.225), a, p1 if rng.random() < 0.4 else None)
        k.put(k.ell(0, 0.075, 0.13, 0.105), soft)
        k.put(k.ell(0, 0.022, 0.052, 0.035), ink)
        k.put(k.ell(0, 0.085, 0.055, 0.045, 0, math.pi), d)
        eyes(0.13, -0.075, 0.042)
        k.put(k.box(-0.22, 0.2, 0.22, 0.275, 0.035), c, "zig", s=0.07)
        k.put(k.box(0.08, 0.235, 0.15, 0.46, 0.02), c, "zig", s=0.07)
    elif kind == "frog":
        k.put(k.box(-0.38, 0.17, 0.38, 1.2, 0.26), [a, dk], p1, s=0.1)
        k.put(k.ell(0, 0.5, 0.22, 0.26), soft, "bars", s=0.08, pc_=mix(soft, a, 0.35))
        k.two(lambda s: k.put(k.ell(s * 0.17, -0.19, 0.115), a))
        k.put(k.ell(0, 0.02, 0.335, 0.215), a)
        k.put(_clip(k.ell(0, 0.02, 0.335, 0.215), k.ell(0, 0.21, 0.3, 0.17), AND), soft)
        eyes(0.17, -0.195, 0.08)
        k.put(k.ell(0, 0.03, 0.2, 0.085, 0, math.pi), ink)
        k.put(_clip(k.ell(0, 0.03, 0.2, 0.085, 0, math.pi), k.ell(0, 0.125, 0.1, 0.06), AND), d)
        k.two(lambda s: k.put(k.ell(s * 0.25, 0.05, 0.036), b))
    elif kind == "fish":
        s = rng.choice([-1, 1])
        k.put(k.poly([(s * 0.2, 0.0), (s * 0.45, -0.24), (s * 0.38, 0.0), (s * 0.45, 0.24)]), b, "lines", s=0.06)
        k.put(k.ell(s * 0.02, -0.17, 0.17, 0.15, math.pi, 2 * math.pi), c, "bars", s=0.05)
        k.put(k.ell(s * 0.02, 0.15, 0.1, 0.11, 0, math.pi), c)
        B = k.ell(-s * 0.04, 0, 0.35, 0.225)
        k.put(B, a, "scales", s=0.085)
        k.put(_clip(B, k.ell(-s * 0.42, 0, 0.26, 0.4), AND), b)
        k.put(_clip(B, _clip(k.ell(-s * 0.36, 0, 0.26, 0.4), k.ell(-s * 0.36, 0, 0.26, 0.4), AND) + [k.ell(-s * 0.42, 0, 0.26, 0.4)[0][::-1]], AND), d)
        k.put(k.ell(s * 0.08, 0.05, 0.085, 0.06, rot=0.5 * s), d, "bars", s=0.04)
        for r, cc in ((0.055, pale), (0.036, c), (0.021, ink)):
            k.put(k.ell(-s * 0.25, -0.045, r), cc)
        k.put(k.poly([(-s * 0.4, 0.05), (-s * 0.28, 0.075), (-s * 0.37, 0.09)]), ink)
        for q, (x, y, r) in enumerate(((0.4, -0.2, 0.03), (0.45, -0.31, 0.02), (0.36, -0.37, 0.026))):
            k.put(k.ell(-s * x, y, r), mix(b, pale, 0.5))
            k.put(k.ell(-s * x, y, r * 0.62), pale)
    else:                                                                    # a parrot-like bird on a branch
        s = rng.choice([-1, 1])
        k.put(k.box(-0.8, 0.29, 0.8, 0.335), ink)
        for x in (-0.4, 0.36):
            k.two(lambda t: k.put(_clip(k.ell(x + 0.05, 0.33 + t * 0.02, 0.1), k.ell(x - 0.05, 0.33 + t * 0.02 + t * 0.09, 0.1), AND), cols[5]))
        k.put(k.poly([(s * 0.1, 0.2), (s * 0.27, 0.16), (s * 0.4, 0.5), (s * 0.24, 0.5)]), b, "lines", s=0.07)
        B = _join(k.ell(0, 0.08, 0.2, 0.235) + k.ell(-s * 0.05, -0.2, 0.155) + k.poly([(-s * 0.2, -0.2), (s * 0.1, -0.2), (s * 0.19, 0.05), (-s * 0.195, 0.05)]))
        k.put(B, a)
        k.put(_clip(B, k.ell(-s * 0.16, 0.12, 0.16, 0.25), AND), soft, "scales", s=0.07, pc_=mix(soft, a, 0.6))
        W_ = _clip(k.ell(s * 0.1, 0.07, 0.15, 0.24, rot=-0.35 * s), k.poly(_rect(-1, -1, 1, 1)), AND)
        k.put(W_, c, p1, s=0.08)
        for q in range(3):
            k.put(k.ell(s * (0.0 + 0.04 * q), -0.37 + 0.02 * q, 0.03, 0.075, rot=s * (0.1 + 0.35 * q)), (d, b, c)[q])
        k.put(k.ell(-s * 0.19, -0.185, 0.115, 0.09, math.pi, 2 * math.pi), d)
        k.put(k.poly([(-s * 0.305, -0.187), (-s * 0.16, -0.187), (-s * 0.18, -0.13), (-s * 0.285, -0.12)]), mix(d, ink, 0.45))
        for r, cc in ((0.058, pale), (0.038, c), (0.021, ink)):
            k.put(k.ell(-s * 0.05, -0.225, r), cc)
        k.two(lambda t: k.put(k.box(t * 0.06 - 0.028, 0.275, t * 0.06 + 0.028, 0.35, 0.02), d))


BEASTS = ["cat", "fox", "tiger", "owl", "lion", "rabbit", "bear", "frog", "fish", "bird"]


def pattern_beasts(rng, W, H, pal=None):
    bg, ink, cols = rng.choice(SETS)
    doc = Doc(W, H, bg)
    doc.layer("Animals")
    k = Kit(doc, "Animals", ink)
    cells = _cells(rng, W, H, [1, 2, 2, 2])
    order = []
    while len(order) < len(cells):
        q = BEASTS[:]
        rng.shuffle(q)
        order += q
    last = None
    used = order[:len(cells)]
    for (x, y, w, h), kind in zip(cells, used):
        U = min(w, h) * (0.98 if kind not in ("fish", "bird") else 0.92)
        k.frame(x + w / 2, y + (h - U * 0.47 if kind not in ("fish", "bird") else h * 0.5), U, _polys([_rect(x, y, x + w, y + h)]))
        t = rng.choice([c for c in cols + [bg] if c != last])
        last = t
        rest = [c for c in cols if c != t]
        a, b = rng.sample(rest + [bg] if t != bg else rest, 2)
        ga, gb = mix(a, bg, 0.3), mix(b, bg, 0.55)
        _ground(k, rng, x, y, w, h, t, (ga, gb))
        sub = rest if len(rest) > 5 else rest + [mix(bg, t, 0.25) if luminance(bg) > 0.4 else "#FFF1DC"]
        _beast(k, rng, sub, kind)
    seal(doc, W, H)
    names = [{"bird": "Parrot"}.get(q, q.title()) for q in dict.fromkeys(used)]
    who = ", ".join(names[:3]) + (" And More" if len(names) > 3 else "") if len(names) > 1 else names[0]
    title = f"Geometric Patterned {who} Portrait, Colorful Modern Folk Art Animal, Bright Flat Illustration For Kids And Nature Prints" if len(names) == 1 else f"Geometric Patterned Animals, {who}, Colorful Modern Folk Art Tiles, Bright Flat Illustration For Kids And Nature Prints"
    return doc, _out("pattern_beasts", "Patterned Animals", title, [f"Patterned {names[0]}", f"Geometric {names[0]} Portrait", f"Folk Art {names[0]}"] if len(names) == 1 else ["Patterned Animal Tiles", "Geometric Animal Portraits", "Modern Folk Animals"],
                     "Animals built from round forms, each part filled with scales, stripes, dots or loops, on bright tiles.",
                     ["animals"] + [q.lower() for q in names[:5]] + ["wildlife", "folk art", "pattern", "geometric", "kids", "tiles", "nature"], cols, bg)


def _heart_at(k, x, y, s):
    pts = []
    for i in range(110):
        t = 2 * math.pi * i / 110
        pts.append((x + s * 0.0305 * 16 * math.sin(t) ** 3, y - s * 0.0305 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 0.03 * s))
    return k.poly(pts)


# ---------------------------------------------------------------- hills
LAND = [("#141018", ["#FFE3C2", "#FF9E8A"], "#FF4F6E", ["#7A1EC8", "#1E9CFF", "#12B8A6", "#FFB43A", "#C864FF", "#FF2E8A"]), ("#17122B", ["#BFE8E4", "#FFF3E0"], "#FF5A3C", ["#0E8C8C", "#2A4CC8", "#FFC23A", "#7A1E3C", "#6AC8B0", "#E8743C"]),
        ("#0A0618", ["#2A1C5C", "#A83C9C"], "#FFD84A", ["#5C4CFF", "#14C8C0", "#FF5CA8", "#A81E8C", "#FF7A3C", "#3C8CFF"]), ("#1E1A18", ["#F7E9D7", "#F0C8A0"], "#C8452E", ["#2F5D62", "#E8A33C", "#8FB39A", "#5A2A3A", "#E88F6B", "#4E7F5A"]),
        ("#0E1A20", ["#FFF2B8", "#FFC27A"], "#E0405E", ["#127A6A", "#4AB8E8", "#3C2A7A", "#F08A3C", "#8AC84A", "#F2B51E"])]


def pattern_hills(rng, W, H, pal=None, love=None, hol=None):
    """love: a list like LAND in Valentine colours; hearts then take the place of the round trees and balloons fly."""
    ink, sky, sun, cols = rng.choice(hol.land if hol else love or LAND)
    cols = cols[:]
    rng.shuffle(cols)
    night = luminance(sky[0]) < 0.15
    doc = Doc(W, H, sky[0])
    doc.layer("Land")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Land", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    pale = "#FFFFFF"
    tall = H > W * 1.15
    hz = Y * rng.uniform(0.42, 0.5)                                         # where the land begins
    k.put(k.poly(_rect(0, 0, X, Y)), sky)
    # the sun with its rings or rays
    sx, sy, sr = X * rng.choice([0.3, 0.5, 0.68]), hz - rng.uniform(0.1, 0.16), rng.uniform(0.13, 0.17)
    if love:
        sy, sr = max(0.24, hz - 0.29), 0.125
    if rng.random() < 0.5 or (hol and night):
        for q in range(5, 0, -1):
            k.put(_heart_at(k, sx, sy + sr * 0.08, (sr + q * 0.04) * 2.35) if love else k.ell(sx, sy, sr + q * 0.05), mix(sky[1], sun, 0.62 - q * 0.1))
    else:
        n = 24
        for q in range(n):
            t0, t1 = 2 * math.pi * (q - 0.3) / n, 2 * math.pi * (q + 0.3) / n
            r = sr + (0.2 if q % 2 else 0.13)
            k.put(k.poly([(sx + (sr + 0.025) * math.cos(t0), sy + (sr + 0.025) * math.sin(t0)), (sx + r * math.cos(t0), sy + r * math.sin(t0)), (sx + r * math.cos(t1), sy + r * math.sin(t1)), (sx + (sr + 0.025) * math.cos(t1), sy + (sr + 0.025) * math.sin(t1))]), mix(sun, sky[1], 0.25 if q % 2 else 0.5))
    if not hol:
        k.put(_heart_at(k, sx, sy + sr * 0.08, sr * 2.35) if love else k.ell(sx, sy, sr), [mix(sun, pale, 0.3), sun])
    if hol:
        hol.disc(k, sx, sy, sr)
        hol.air(k, X, hz, (sx, sy, sr))
    if night and not hol:
        for _ in range(int(40 * X * Y)):
            x, y = rng.uniform(0, X), rng.uniform(0, hz)
            if math.hypot(x - sx, y - sy) > sr + 0.28:
                k.put(k.ell(x, y, rng.choice([0.0025, 0.004])), pale)
    for _ in range(max(2, round(X * 1.6 * (1.6 if tall else 1))) if not hol else 0):          # clouds of flat pills
        x, y, s = rng.uniform(0, X), rng.uniform(0.06, max(0.1, hz - 0.3)), rng.uniform(0.7, 1.2)
        cc = mix(sky[1], pale, 0.65 if not night else 0.25)
        k.put(_join(k.box(x - 0.13 * s, y, x + 0.13 * s, y + 0.045 * s) + k.box(x - 0.06 * s, y - 0.032 * s, x + 0.17 * s, y + 0.013 * s) + k.box(x - 0.17 * s, y + 0.032 * s, x + 0.05 * s, y + 0.075 * s)), cc)

    def tree(x, y, s, c, far):
        kind = rng.choice(["ball", "leaf", "fir", "ball", "cypress"])
        if love and kind in ("ball", "fir"):
            kind = "heart"
        c2 = mix(c, ink, 0.28)
        k.put(k.box(x - 0.007 * s, y - 0.12 * s, x + 0.007 * s, y + 0.012 * s, 0.002), ink)
        if kind == "heart":
            B = _heart_at(k, x, y - 0.15 * s, 0.17 * s)
            k.put(B, c, rng.choice(["scales", "dots", "lines", None]), s=0.03 * s)
        elif kind == "ball":
            B = k.ell(x, y - 0.15 * s, 0.062 * s)
            k.put(B, c, rng.choice(["scales", "dots", "lines"]), s=0.034 * s)
        elif kind == "leaf":
            L = _clip(k.ell(x - 0.075 * s, y - 0.15 * s, 0.13 * s), k.ell(x + 0.075 * s, y - 0.15 * s, 0.13 * s), AND)
            k.put(L, c)
            k.put(_clip(L, k.poly(_rect(x, y - s, x + s, y + s)), AND), c2, "lines", s=0.034 * s)
        elif kind == "fir":
            for q in range(3):
                w = (0.07 - 0.015 * q) * s
                k.put(k.poly([(x - w, y - (0.05 + 0.055 * q) * s), (x + w, y - (0.05 + 0.055 * q) * s), (x, y - (0.15 + 0.055 * q) * s)]), (c, c2)[q % 2])
        else:
            L = k.ell(x, y - 0.14 * s, 0.036 * s, 0.125 * s)
            k.put(L, c)
            k.put(_clip(L, k.poly(_rect(x, y - s, x + s, y + s)), AND), c2)

    def house(x, y, s, c):
        w, h = 0.06 * s, 0.07 * s
        k.put(k.poly(_rect(x - w, y - h, x + w, y + 0.03 * s)), mix(pale, sun, 0.12))
        k.put(k.poly([(x - w * 1.25, y - h), (x + w * 1.25, y - h), (x, y - h * 2)]), c)
        k.put(_join(k.box(x - w * 0.25, y - h * 0.55, x + w * 0.25, y + 0.03 * s, w * 0.25) + k.poly(_rect(x - w * 0.25, y, x + w * 0.25, y + 0.03 * s))), ink)
        if hol:
            hol.roof(k, [(x - w * 1.25, y - h), (x, y - h * 2), (x + w * 1.25, y - h)], False, 0.03 * s)
        k.two(lambda t: k.put(k.poly(_rect(x + t * w * 0.62 - w * 0.17, y - h * 0.7, x + t * w * 0.62 + w * 0.17, y - h * 0.3)), sun))
    def balloon(x, y, s):                                                    # a heart-shaped hot-air balloon in stripes
        a, b = rng.sample(cols, 2)
        B = _heart_at(k, x, y, s)
        k.put(B, a)
        for q in (-0.3, 0.0, 0.3):
            k.put(_clip(B, k.poly(_rect(x + (q - 0.075) * s, y - s, x + (q + 0.075) * s, y + s)), AND), b)
        for t in (-1, 1):
            k.put(k.poly([(x + t * s * 0.1, y + s * 0.36), (x + t * s * 0.125, y + s * 0.36), (x + t * s * 0.075, y + s * 0.66), (x + t * s * 0.05, y + s * 0.66)]), ink)
        k.put(k.box(x - s * 0.095, y + s * 0.64, x + s * 0.095, y + s * 0.78, s * 0.03), sun)
        k.put(k.poly(_rect(x - s * 0.095, y + s * 0.68, x + s * 0.095, y + s * 0.7)), ink)
    if love:
        spots = []
        for _ in range(60):
            s = rng.uniform(0.1, 0.17)
            x, y = rng.uniform(0.12, X - 0.12), rng.uniform(0.13, max(0.15, hz - 0.24))
            if math.hypot(x - sx, y - sy) > sr * 1.3 + s and all(math.hypot(x - a, y - b) > c + s + 0.07 for a, b, c in spots) and len(spots) < 4:
                spots.append((x, y, s))
        for q in spots:
            balloon(*q)
    # far peaks
    if rng.random() < 0.6:
        x = -0.1
        while x < X + 0.1:
            w, h = rng.uniform(0.16, 0.28), rng.uniform(0.14, 0.27)
            c = mix(rng.choice(cols), sky[1], 0.45)
            k.put(k.poly([(x - w, hz + 0.15), (x, hz - h), (x, hz + 0.15)]), mix(c, pale, 0.18))
            k.put(k.poly([(x, hz + 0.15), (x, hz - h), (x + w, hz + 0.15)]), mix(c, ink, 0.12), "lines", s=0.05)
            x += w * rng.uniform(0.8, 1.3)
    rows = rng.choice([5, 6]) + (2 if tall else 0)
    for r in range(rows):
        t = r / (rows - 1)
        y = hz + (Y - hz) * (0.02 + 0.86 * t ** 1.15)
        near = 0.55 + 0.75 * t
        n = max(1, round(X / rng.uniform(0.55, 0.85)))                       # each row is a run of overlapping round hills
        hs = [((q + rng.uniform(0.25, 0.75)) * X / n, y, X / n * rng.uniform(0.75, 1.0) + 0.1, rng.uniform(0.12, 0.2) * near) for q in range(-1 if n > 1 else 0, n + 1)]
        rng.shuffle(hs)
        c0 = cols[r % len(cols)]
        if hol and hol.key in ("christmas", "winter"):
            c0 = mix(hol.snow, c0, 0.25)
        k.put(k.poly(_rect(0, y - 0.01, X, Y)), c0)
        for q, (hx, hy, hw, hh) in enumerate(hs):
            c = cols[(r + q * 2) % len(cols)]
            hill = k.poly(_ell(hx, hy + 0.02, hw, hh, math.pi, 2 * math.pi, 80) + [(hx + hw, Y + 0.1), (hx - hw, Y + 0.1)])
            pat = PATS[(r * 2 + q + rng.randrange(2)) % 6]
            if hol and hol.key in ("christmas", "winter"):                   # snowed-in hills keep a breath of their colour
                c = mix(hol.snow, c, 0.1 + 0.13 * ((r + q) % 3))
            if rng.random() < 0.3:                                           # furrows that follow the hill
                for z in range(9):
                    f = 1 - z / 9
                    k.put(k.poly(_ell(hx, hy + 0.02 + hh * 0.35 * (1 - f), hw * f, hh * f, math.pi, 2 * math.pi, 60) + [(hx + hw * f, Y + 0.1), (hx - hw * f, Y + 0.1)]), c if z % 2 == 0 else mix(c, pale, 0.28))
            else:
                k.put(hill, [mix(c, pale, 0.16), mix(c, ink, 0.12)], pat, s=0.06 * near + 0.02)

            def top(x):
                return hy + 0.02 - hh * math.sqrt(max(0, 1 - ((x - hx) / hw) ** 2))
            spots = sorted(rng.uniform(hx - hw * 0.6, hx + hw * 0.6) for _ in range(rng.choice([1, 2, 3])))
            for x in spots:
                if hol and near > 0.8 and rng.random() < 0.3:
                    hol.thing(k, x, top(x) + 0.015, 0.1 * near)
                elif hol and rng.random() < 0.75:
                    hol.tree(k, x, top(x) + 0.01, 0.19 * near * rng.uniform(0.85, 1.25), r < 2)
                elif rng.random() < (0.16 if not hol else 1.0):
                    house(x, top(x) + 0.012, near * 1.1, cols[(r + q * 2 + 2) % len(cols)])
                else:
                    tree(x, top(x) + 0.008, near * rng.uniform(0.85, 1.25), cols[(r + q * 2 + rng.choice([1, 2, 3])) % len(cols)], r)
    if hol:
        hol.air(k, X, Y, front=True)
    seal(doc, W, H)
    title = f"Rolling Hills In Bright Patterns With Trees And A Big {'Moon' if night else 'Sun'}, Colorful Geometric Landscape, Modern Folk Art Nature Background"
    return doc, _out("pattern_hills", "Patterned Hills", title, ["Patterned Hill Landscape", "Folk Art Countryside", "Geometric Hills And Trees"],
                     "Overlapping round hills, each with its own pattern, under a ringed sun, with small trees and houses along the ridges.",
                     ["landscape", "hills", "trees", "sun" if not night else "moon", "countryside", "pattern", "folk art", "nature", "colorful", "geometric", "scenery"], cols + [sun], sky[0])


# ---------------------------------------------------------------- stacked toys
TOY = [("#050608", "#F4FBFF", [["#F8E44A", "#2CC8C0"], ["#38C8F0", "#1450D8"], ["#FFC23A", "#F08A1E"], ["#B0F0F0", "#3C8CF0"], ["#7A5CC8", "#2A2E8C"]]), ("#140A28", "#FFF4E0", [["#FFD23A", "#FF5C8A"], ["#FF8AD0", "#8A3CF0"], ["#5CE0E8", "#2A5CF0"], ["#FF9A5C", "#E8306A"], ["#6A4CE0", "#2A1470"]]),
       ("#F4EDE0", "#1A1730", [["#FFD45C", "#FF8A3C"], ["#FF9A8A", "#E0405E"], ["#8AE0D0", "#1E9A9A"], ["#8AB8FF", "#3C5CE0"], ["#D0A8F0", "#7A4CC8"]]), ("#0C2A2E", "#F6FFF0", [["#E8F07A", "#3CB87A"], ["#5CE0C8", "#0E7C8C"], ["#FFB86A", "#F0603C"], ["#FFE9B0", "#F2B03C"], ["#2E8C9C", "#114A5C"]]),
       ("#FFD9E4", "#2A1238", [["#FFE86A", "#FF9A4A"], ["#FF7AA8", "#C82A7A"], ["#7AE8E0", "#2A8CD8"], ["#FFFFFF", "#F0A8D0"], ["#9A7AF0", "#4A2CB0"]])]


def toy_stack(rng, W, H, pal=None):
    bg, line, ramps = rng.choice(TOY)
    ink = "#0A0A14"
    doc = Doc(W, H, bg)
    doc.layer("Blocks")
    page = _page(W, H)
    m = min(W, H)
    s = m / rng.choice([5.0, 6.0, 7.0])                                      # edge of one block
    lw = s * 0.022
    cx_, sy_ = 0.8660254, 0.5

    def P3(x, y, z):
        return (x - y) * cx_ * s + W / 2, (x + y) * sy_ * s - z * s + oy

    def face(pts, cols, a=None, b=None, n=14):
        F = _polys([pts])
        F = [q if pc.Orientation(q) else q[::-1] for q in F]
        vis = _clip(F, page, AND)
        if not vis:
            return
        _put(doc, "Blocks", _clip(_off(F, lw, pc.JT_ROUND), page, AND), line)
        if isinstance(cols, str):
            _put(doc, "Blocks", vis, cols)
        else:
            _grad(doc, "Blocks", vis, a or pts[0], b or pts[len(pts) // 2], _steps(cols, n))

    def shade(c, f):
        return [mix(q, ink if f > 0 else "#FFFFFF", abs(f)) for q in c]

    def box(x, y, z, a, b, h, c, deco=None):
        T = [P3(x, y, z + h), P3(x + a, y, z + h), P3(x + a, y + b, z + h), P3(x, y + b, z + h)]
        L = lambda u, v: P3(x + a * u, y + b, z + h * v)
        R = lambda u, v: P3(x + a, y + b - b * u, z + h * v)
        face([L(0, 0), L(1, 0), L(1, 1), L(0, 1)], c, L(0, 1), L(1, 0))
        face([R(0, 0), R(1, 0), R(1, 1), R(0, 1)], shade(c, 0.42), R(0, 1), R(1, 0))
        face(T, shade(c, -0.35), T[0], T[2])
        if deco:
            for M, f in ((L, 0.0), (R, 0.3)):
                deco(M, f)

    def arc(M, u, v, r, a0, a1, n=24):
        return [M(u + r * math.cos(t), v + r * math.sin(t)) for t in (a0 + (a1 - a0) * q / n for q in range(n + 1))]

    def door(c):
        return lambda M, f: face([M(0.28, 0)] + [M(0.72, 0)] + arc(M, 0.5, 0.45, 0.22, 0, math.pi) + [M(0.28, 0)], shade(c, f + 0.25), M(0.28, 0.7), M(0.72, 0))

    def windows(c):
        def d(M, f):
            for u in (0.2, 0.58):
                for v in (0.2, 0.58):
                    face([M(u, v), M(u + 0.22, v), M(u + 0.22, v + 0.22), M(u, v + 0.22)], shade(c, f))
        return d

    def bars(c):
        def d(M, f):
            for q in range(4):
                v = 0.1 + q * 0.22
                face([M(0.12, v), M(0.88, v), M(0.88, v + 0.1), M(0.12, v + 0.1)], shade(c, f), M(0.12, v), M(0.88, v))
        return d

    def eye(c):
        def d(M, f):
            full = 2 * math.pi
            face(arc(M, 0.5, 0.5, 0.38, 0, full, 48), mix("#FFFFFF", ink, f * 0.5))
            face(arc(M, 0.5, 0.5, 0.25, 0, full, 40), shade(c, f), M(0.3, 0.7), M(0.7, 0.3))
            face(arc(M, 0.5, 0.5, 0.12, 0, full, 30), ink)
        return d

    def rainbow(cs):
        def d(M, f):
            for r, c in zip((0.42, 0.31, 0.2, 0.09), cs):
                face([M(0.5 + r, 0.04)] + arc(M, 0.5, 0.34, r, 0, math.pi) + [M(0.5 - r, 0.04)], mix(c[0], ink, f))
        return d

    def none(M, f):
        pass

    def drum(x, y, z, r, h, c):
        rx, ry = r * 1.2247 * s, r * 0.7071 * s
        X0, Y0 = P3(x, y, z)
        Yt = Y0 - h * s
        face(_ell(X0, Y0, rx, ry, 0, math.pi, 40) + _ell(X0, Yt, rx, ry, math.pi, 0, 40), [c[0], c[1], mix(c[1], ink, 0.4)], (X0 - rx, Y0), (X0 + rx, Y0), 24)
        band = _ell(X0, Y0 - h * s * 0.35, rx, ry, 0, math.pi, 40) + _ell(X0, Y0 - h * s * 0.55, rx, ry, math.pi, 0, 40)
        face(band, shade(c[::-1], -0.25), (X0 - rx, Y0), (X0 + rx, Y0))
        face(_ell(X0, Yt, rx, ry, n=60), shade(c, -0.35), (X0 - rx, Yt), (X0 + rx, Yt))

    def ball(x, y, z, r, c):
        X0, Y0 = P3(x, y, z)
        R = r * s * 1.12
        Y0 -= R * 0.86
        face(_ell(X0, Y0, R, R, n=70), shade(c, -0.1), (X0 - R * 0.7, Y0 - R * 0.7), (X0 + R * 0.7, Y0 + R * 0.7), 26)
        G = _polys([_ell(X0, Y0, R, R, n=70)])
        for q in (-0.42, 0.12, 0.62):                                        # waves round the ball
            w = [(X0 - R + 2 * R * i / 40, Y0 + R * q + R * 0.09 * math.sin(i / 40 * 11)) for i in range(41)]
            _put(doc, "Blocks", _clip(_clip(_polys([w + [(a, b + R * 0.1) for a, b in w[::-1]]]), G, AND), page, AND), line)

    def cone(x, y, z, r, h, c):
        rx, ry = r * 1.2247 * s, r * 0.7071 * s
        X0, Y0 = P3(x, y, z)
        face([(X0 - rx, Y0)] + _ell(X0, Y0, rx, ry, math.pi, 0, 40) + [(X0, Y0 - h * s)], [c[0], c[1], mix(c[1], ink, 0.35)], (X0 - rx, Y0), (X0 + rx, Y0), 24)

    def pyramid(x, y, z, a, h, c):
        t = P3(x + a / 2, y + a / 2, z + h)
        face([P3(x, y + a, z), P3(x + a, y + a, z), t], c)
        face([P3(x + a, y + a, z), P3(x + a, y, z), t], shade(c, 0.4))

    def stairs(x, y, z, c, turn):
        n = 5
        for q in range(n):
            hq = (n - q) / n
            if turn:
                box(x, y + q / n, z, 1, 1 / n, hq, c)
            else:
                box(x + q / n, y, z, 1 / n, 1, hq, c)

    def roof(x, y, z, c):
        a, b = P3(x + 0.5, y, z + 0.6), P3(x + 0.5, y + 1, z + 0.6)
        face([P3(x + 1, y, z), P3(x + 1, y + 1, z), b, a], shade(c, 0.35))
        face([P3(x, y + 1, z), P3(x + 1, y + 1, z), b], c)

    def bridge(x, y, z, c):                                                  # an arch you can look through
        for lo in (0.0, 0.74):
            box(x + lo, y + 0.1, z, 0.26, 0.8, 0.5, c)
        F = lambda u, v: P3(x + u, y + 0.9, z + 0.5 + v)
        out = [F(0.5 + 0.5 * math.cos(t), 0.5 * math.sin(t)) for t in (math.pi * q / 30 for q in range(31))]
        inn = [F(0.5 + 0.24 * math.cos(t), 0.24 * math.sin(t)) for t in (math.pi * q / 30 for q in range(31))]
        bk = [(px + 0.8 * cx_ * s, py - 0.8 * sy_ * s) for px, py in out]
        i = 21
        face(out[:i] + bk[:i][::-1], shade(c, 0.1), out[0], out[i - 1])
        face(out + inn[::-1], c, out[0], out[-1])
    # the ground plan: rows from back to front, tall behind and low in front, right across the page
    half = int(W / (2 * cx_ * s)) + 2
    oy = -0.6 * s
    rows = int((H + 4.2 * s) / (sy_ * s)) + 1                                # enough rows to run off the page at both ends
    last = None
    for d in range(rows):
        back = 1 - d / rows
        for u in range(-half, half + 1):
            if (u + d) % 2:
                continue
            x, y = (d + u) / 2, (d - u) / 2
            # stand heights fall towards the front so that every row is seen over the one before it
            tall_ = 1 + (rng.random() < 0.55) + (rng.random() < 0.3 * back + 0.1)
            z = 0
            pick = lambda: rng.choice([c for c in ramps if c is not lastc[0]])
            lastc = [None]
            for q in range(tall_):
                c = pick()
                lastc[0] = c
                c2 = rng.choice([r for r in ramps if r is not c])
                if q < tall_ - 1:
                    if rng.random() < 0.2:
                        drum(x + 0.5, y + 0.5, z, 0.42, 1, c)
                    else:
                        box(x, y, z, 1, 1, 1, c, rng.choice([door(c2), windows(c2), bars(c2), eye(c2), rainbow(rng.sample(ramps, 4)), none]))
                    z += 1
                else:
                    kind = rng.choice(["ball", "drum", "cone", "pyramid", "stairs", "roof", "bridge", "box", "eyebox", "flat"])
                    if kind == last:
                        kind = "stairs"
                    last = kind
                    if kind == "ball":
                        box(x + 0.15, y + 0.15, z, 0.7, 0.7, 0.3, c)
                        ball(x + 0.5, y + 0.5, z + 0.3, 0.38, c2)
                    elif kind == "drum":
                        drum(x + 0.5, y + 0.5, z, 0.42, 0.8, c)
                    elif kind == "cone":
                        drum(x + 0.5, y + 0.5, z, 0.44, 0.3, c)
                        cone(x + 0.5, y + 0.5, z + 0.3, 0.34, 0.95, c2)
                    elif kind == "pyramid":
                        box(x, y, z, 1, 1, 0.3, c)
                        pyramid(x, y, z + 0.3, 1, 0.8, c2)
                    elif kind == "stairs":
                        stairs(x, y, z, c, rng.random() < 0.5)
                    elif kind == "roof":
                        box(x, y, z, 1, 1, 0.6, c, bars(c2) if rng.random() < 0.5 else None)
                        roof(x, y, z + 0.6, c2)
                    elif kind == "bridge":
                        bridge(x, y, z, c)
                    elif kind == "eyebox":
                        box(x, y, z, 1, 1, 1, c, eye(c2))
                    elif kind == "box":
                        box(x, y, z, 1, 1, 0.5, c)
                        box(x + 0.25, y + 0.25, z + 0.5, 0.5, 0.5, 0.5, c2)
                    else:
                        box(x, y, z, 1, 1, 0.25, c)
    seal(doc, W, H)
    title = "Isometric Town Of Stacked Toy Blocks With Arches, Stairs, Drums And Eyes, Bright Gradient Shapes With Fine Outlines, Surreal Playful Background"
    return doc, _out("toy_stack", "Stacked Toy Block Town", title, ["Isometric Toy Block Town", "Playful Block City", "Surreal Building Blocks"],
                     "Blocks, stairs, drums, cones and arches stacked into a crowded little town, shaded and edged with a fine line.",
                     ["isometric", "blocks", "toys", "city", "stairs", "arches", "eyes", "surreal", "playful", "outline", "gradient", "shapes"], [c for r in ramps for c in r], bg)


STYLES = {"portrait_tiles": "Patterned portraits in tiles", "pattern_beasts": "Patterned animals", "pattern_hills": "Patterned hills and trees", "toy_stack": "Stacked toy block town"}
GENERATORS = {k: globals()[k] for k in STYLES}
