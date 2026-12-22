"""Giant boxy machines opened up by tiny people, all in isometric view (own designs):
  robot_giant   - a robot that stands upright with its chest open, a scaffold beside it
  robot_dog     - a boxy robot dog with an open side and a spring for a tail
  machine_rooms - an arcade cabinet, a computer or a vending machine with a whole crew living in it
  exploded_gadget - a console, a phone or a cassette pulled apart layer by layer"""
import math

from .core import luminance, mix
from .geoart import AND, _clip, _out
from .geoart14 import TAU, WHITE, smooth
from .geoart16 import _colors
from .geoart19 import SHOP, SKINS, Iso, _backdrop, _cable, _cone, _crane, _crate, _gear, _grid_floor, _ladder, _lamp, _stage, _worker
from .geoart5 import _off
from .retro3d import seal

SPARE = ["#FFC93C", "#FF6F61", "#3FB6D9", "#7D5CF0", "#4FC98B", "#FF8FC0"]


def _open(rng, W, H, w, d, up):
    bg, floor, ink, body, two, acc, glow, coats, pants = _colors(rng, SHOP)
    doc, k, I, X, Y = _stage(rng, W, H, bg, floor, ink, w, d, up)
    _backdrop(rng, k, X, Y, bg, ink, [body, two, acc])
    k.put(k.poly([I.p(-0.5, -0.5, -0.9), I.p(w + 0.6, -0.5, -0.9), I.p(w + 0.6, d + 0.6, -0.9), I.p(-0.5, d + 0.6, -0.9)]), mix(bg, ink, 0.22))
    _grid_floor(I, w, d, floor, mix(floor, ink, 0.16))
    return doc, k, I, (bg, floor, ink, body, two, acc, glow, mix("#C4CCD8", body, 0.12), mix(ink, "#C4CCD8", 0.28)), (coats, pants, two, SKINS)


def _hazard(I, x0, y0, x1, y1, c):
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for (a, b), (e, f) in zip(q, q[1:] + q[:1]):
        L = math.hypot(e - a, f - b)
        n = int(L / 0.44)
        for i in range(0, n, 2):
            s, t = i / n, (i + 1) / n
            I.line([(a + (e - a) * s, b + (f - b) * s, 0), (a + (e - a) * t, b + (f - b) * t, 0)], 4.5, c)


def _eye_y(I, x, y, z, r, look, lid=None, wide=0.68):
    """An old cartoon eye on a side that faces y (the lower left)."""
    E = [(x + r * wide * math.cos(t), y, z + r * math.sin(t)) for t in (TAU * i / 60 for i in range(60))]
    I.face(E, "#FFFFFF", lw=1.6)
    u, v = x + 0.14 * r * math.cos(look), z - 0.16 * r
    I.face([(u, y, v)] + [(u + 0.44 * r * wide / 0.68 * math.cos(t), y, v + 0.66 * r * math.sin(t)) for t in (0.75 + 0.36 + (TAU - 0.72) * i / 50 for i in range(51))], I.ink, False)
    if lid:
        I.face([(x + r * wide * math.cos(t), y, z + r * math.sin(t)) for t in (0.2 + (math.pi - 0.4) * i / 30 for i in range(31))], lid, lw=1.6)


def _eye_x(I, x, y, z, r, lid=None, wide=0.68):
    """The same on a side that faces x (the lower right)."""
    I.face([(x, y + r * wide * math.cos(t), z + r * math.sin(t)) for t in (TAU * i / 60 for i in range(60))], "#FFFFFF", lw=1.6)
    v = z - 0.16 * r
    I.face([(x, y, v)] + [(x, y + 0.44 * r * wide / 0.68 * math.cos(t), v + 0.66 * r * math.sin(t)) for t in (0.75 + 0.36 + (TAU - 0.72) * i / 50 for i in range(51))], I.ink, False)
    if lid:
        I.face([(x, y + r * wide * math.cos(t), z + r * math.sin(t)) for t in (0.2 + (math.pi - 0.4) * i / 30 for i in range(31))], lid, lw=1.6)


def _recess(I, x0, x1, yf, z0, z1, deep, wall, floor, fill):
    """A room behind an opening in a side that faces y. fill(J, x0, x1, back, front, z0, z1) puts things into it."""
    k, ink = I.k, I.ink
    hole = k.poly([I.p(x0, yf, z0), I.p(x1, yf, z0), I.p(x1, yf, z1), I.p(x0, yf, z1)])
    k.put(_off(hole, I.lw * k.U * 1.2), ink)
    keep, k.clip = k.clip, _clip(hole, k.clip, AND)
    b = yf - deep
    I.face([(x0, b, z0), (x1, b, z0), (x1, b, z1), (x0, b, z1)], mix(wall, ink, 0.12), lw=0.6)
    I.face([(x0, b, z0), (x0, yf, z0), (x0, yf, z1), (x0, b, z1)], mix(wall, ink, 0.32), lw=0.6)
    I.face([(x0, b, z0), (x1, b, z0), (x1, yf, z0), (x0, yf, z0)], floor, lw=0.6)
    J = Iso(k, I.cx, I.cy, I.s, ink, I.lw)
    J.way, J.floor = I.way, floor
    fill(J, x0, x1, b, yf, z0, z1)
    J.flush()
    k.clip = keep


def _rooms(rng, pal, look):
    """Ways to furnish a room in a machine: name -> filler."""
    bg, floor, ink, body, two, acc, glow, steel, dark = pal

    def wheel(J, x, y, z, r, c):
        """A gear on the back wall."""
        n = max(8, int(r * 22))
        pts = lambda q: [(x + (q if i % 4 in (0, 1) else q * 0.82) * math.cos(TAU * i / (4 * n)), y, z + (q if i % 4 in (0, 1) else q * 0.82) * math.sin(TAU * i / (4 * n))) for i in range(4 * n)]
        J.face([(a, b - 0.12, e) for a, b, e in pts(r)], mix(c, ink, 0.4))
        J.face(pts(r), c)
        J.disc((x, y, z), r * 0.45, "y", mix(c, WHITE, 0.3), lw=0.7)
        J.disc((x, y, z), r * 0.16, "y", ink, False)

    def gears(J, x0, x1, b, f, z0, z1):
        w, h = x1 - x0, z1 - z0
        r = min(w, h) * 0.3
        J.add((x0, b, z0, x1, b + 0.05, z1), lambda: [wheel(J, x0 + w * 0.32, b + 0.14, z0 + h * 0.56, r, two), wheel(J, x0 + w * 0.32 + r * 1.42, b + 0.14, z0 + h * 0.56 + r * 0.9, r * 0.66, steel), wheel(J, x0 + w * 0.32 + r * 1.5, b + 0.14, z0 + h * 0.56 - r * 0.85, r * 0.62, acc)])
        _worker(J, rng, x0 + w * 0.7, b + (f - b) * 0.55, z0, 0.7, look, "up")

    def servers(J, x0, x1, b, f, z0, z1):
        n = max(2, int((x1 - x0) / 0.6))
        h = (z1 - z0) * 0.78
        for i in range(n):
            x = x0 + 0.08 + i * (x1 - x0 - 0.1) / n

            def rack(x=x, i=i):
                J.box(x, b + 0.05, z0, (x1 - x0 - 0.1) / n - 0.08, 0.4, h, dark)
                for q in range(int(h / 0.18)):
                    J.line([(x + 0.07, b + 0.45, z0 + 0.12 + q * 0.18), (x + 0.24, b + 0.45, z0 + 0.12 + q * 0.18)], 2.0, (glow, acc, two)[(q * 3 + i) % 3])
                    J.disc((x + (x1 - x0 - 0.1) / n - 0.18, b + 0.45, z0 + 0.12 + q * 0.18), 0.03, "y", (acc, glow)[(q + i) % 2], False)
            J.add((x, b + 0.05, z0, x + (x1 - x0 - 0.1) / n - 0.08, b + 0.45, z0 + h), rack)
        _worker(J, rng, x0 + (x1 - x0) * 0.45, f - 0.4, z0, 0.7, look, "board")

    def office(J, x0, x1, b, f, z0, z1):
        w = x1 - x0
        J.abox(x0 + w * 0.12, b + 0.25, z0, w * 0.5, 0.42, 0.34, two)

        def scr():
            J.box(x0 + w * 0.2, b + 0.3, z0 + 0.34, w * 0.3, 0.07, 0.34, dark)
            J.face([(x0 + w * 0.23, b + 0.37, z0 + 0.38), (x0 + w * 0.47, b + 0.37, z0 + 0.38), (x0 + w * 0.47, b + 0.37, z0 + 0.64), (x0 + w * 0.23, b + 0.37, z0 + 0.64)], glow, lw=0.6)
        J.add((x0 + w * 0.2, b + 0.3, z0 + 0.34, x0 + w * 0.5, b + 0.37, z0 + 0.7), scr)
        J.add((x0 + 0.02, b, z1 - 0.8, x1, b + 0.02, z1), lambda: [J.face([(x0 + w * (0.55 + 0.2 * q), b + 0.02, z0 + (z1 - z0) * 0.5), (x0 + w * (0.7 + 0.2 * q), b + 0.02, z0 + (z1 - z0) * 0.5), (x0 + w * (0.7 + 0.2 * q), b + 0.02, z0 + (z1 - z0) * 0.78), (x0 + w * (0.55 + 0.2 * q), b + 0.02, z0 + (z1 - z0) * 0.78)], (acc, "#FFF6E0")[q], lw=0.7) for q in range(2)])
        _worker(J, rng, x0 + w * 0.36, f - 0.35, z0, 0.7, look, "stand")
        _worker(J, rng, x0 + w * 0.8, b + 0.5, z0, 0.7, look, "point")

    def boiler(J, x0, x1, b, f, z0, z1):
        w, h = x1 - x0, z1 - z0
        r = min(w * 0.2, 0.42)
        J.atube((x0 + w * 0.3, b + r + 0.12, z0), r, h * 0.62, "z", acc, cap=mix(acc, WHITE, 0.35))
        J.atube((x0 + w * 0.3, b + r + 0.12, z0 + h * 0.62), r * 0.3, h * 0.5, "z", steel)
        J.atube((x0 + w * 0.3 + r, b + r + 0.12, z0 + h * 0.3), r * 0.26, w * 0.6, "x", steel)
        J.add((x0 + w * 0.3, b + 2 * r + 0.13, z0 + h * 0.2, x0 + w * 0.31, b + 2 * r + 0.15, z0 + h * 0.5), lambda: [J.disc((x0 + w * 0.3, b + 2 * r + 0.13, z0 + h * 0.36), r * 0.42, "y", WHITE), J.line([(x0 + w * 0.3, b + 2 * r + 0.13, z0 + h * 0.36), (x0 + w * 0.3 + r * 0.22, b + 2 * r + 0.13, z0 + h * 0.36 + r * 0.24)], 2.2, "#E8263C")])
        _worker(J, rng, x0 + w * 0.72, f - 0.4, z0, 0.7, look, "point")

    def sweets(J, x0, x1, b, f, z0, z1):
        w = x1 - x0
        for j in range(3):
            n = int(w / 0.3)
            for i in range(n - j):
                x, y, z = x0 + 0.17 + (i + j * 0.5) * 0.3, b + 0.2, z0 + 0.15 + j * 0.25
                J.add((x - 0.14, y - 0.14, z - 0.14, x + 0.14, y + 0.14, z + 0.14), lambda x=x, y=y, z=z, c=rng.choice(SPARE): J.blob([(x, y, z, 0.13)], c))
        for i in range(int(w / 0.34)):
            x = x0 + 0.2 + i * 0.34
            J.add((x - 0.14, b + 0.4, z0, x + 0.14, b + 0.7, z0 + 0.28), lambda x=x, c=rng.choice(SPARE): J.blob([(x, b + 0.52, z0 + 0.14, 0.13)], c))
        _worker(J, rng, x0 + w * 0.6, f - 0.3, z0, 0.7, look, "carry")

    def bunk(J, x0, x1, b, f, z0, z1):
        w, h = x1 - x0, z1 - z0
        for j in range(2):
            z = z0 + 0.14 + j * h * 0.42

            def bed(z=z, c=(two, acc)[j]):
                J.box(x0 + 0.1, b + 0.05, z, min(w * 0.62, 1.3), 0.5, 0.08, dark)
                J.box(x0 + 0.1, b + 0.05, z + 0.08, min(w * 0.62, 1.3), 0.5, 0.12, c)
                J.box(x0 + 0.12, b + 0.1, z + 0.2, 0.24, 0.38, 0.07, "#FFFFFF")
            J.add((x0 + 0.1, b + 0.05, z, x0 + 0.1 + min(w * 0.62, 1.3), b + 0.55, z + 0.27), bed)
        J.add((x0 + w * 0.7, b, z0 + h * 0.5, x0 + w * 0.95, b + 0.02, z1), lambda: J.disc((x0 + w * 0.82, b + 0.02, z0 + h * 0.7), min(0.2, h * 0.16), "y", glow))
        _worker(J, rng, x0 + w * 0.82, f - 0.45, z0, 0.7, look, "stand")

    def cables(J, x0, x1, b, f, z0, z1):
        w, h = x1 - x0, z1 - z0

        def wall():
            for i in range(6):
                x = x0 + w * (0.1 + 0.15 * i)
                P = [(x, b + 0.04, z1), (x, b + 0.04, z0 + h * (0.72 - 0.08 * (i % 3))), (x0 + w * (0.9 - 0.13 * i), b + 0.04, z0 + h * (0.45 - 0.08 * (i % 3))), (x0 + w * (0.9 - 0.13 * i), b + 0.04, z0)]
                _cable(J, P, (two, acc, glow, steel, SPARE[2], SPARE[5])[i], 2.6)
        J.add((x0, b, z0, x1, b + 0.05, z1), wall)
        J.abox(x0 + w * 0.12, b + 0.35, z0, w * 0.24, 0.36, 0.4, steel)
        _worker(J, rng, x0 + w * 0.6, f - 0.45, z0, 0.7, look, "up")
    return {"gears": gears, "servers": servers, "office": office, "boiler": boiler, "sweets": sweets, "bunk": bunk, "cables": cables}


def _scaffold(I, rng, x, y, w, d, levels, c, look, dark):
    """A work platform: posts, planks at some heights, a ladder and people."""
    top = levels[-1]
    for a in (x, x + w):
        for b in (y, y + d):
            I.add((a - 0.04, b - 0.04, 0, a + 0.04, b + 0.04, levels[0]), lambda a=a, b=b: I.line([(a, b, 0), (a, b, levels[0])], 3.2, c))
    z0 = 0
    for z in levels:
        I.abox(x - 0.1, y - 0.1, z, w + 0.2, d + 0.2, 0.1, mix(c, WHITE, 0.25))
        zn = next((q for q in levels if q > z), top + 0.62)
        for a in (x, x + w):
            for b in (y, y + d):
                I.add((a - 0.04, b - 0.04, z + 0.1, a + 0.04, b + 0.04, zn), lambda a=a, b=b, z=z, zn=zn: I.line([(a, b, z + 0.1), (a, b, zn)], 3.2, c))
        for e in (0.35, 0.6):
            I.add((x + w - 0.02, y, z + e, x + w + 0.02, y + d, z + e + 0.02), lambda e=e, z=z: I.line([(x + w, y, z + e), (x + w, y + d, z + e)], 2.0, c))
        _ladder(I, x + w * 0.5, y + d + 0.1, z0, z - z0 + 0.1, dark)
        _worker(I, rng, x + w * rng.uniform(0.25, 0.75), y + d * rng.uniform(0.3, 0.7), z + 0.1, 0.8, look, rng.choice(["point", "up", "board"]))
        z0 = z + 0.1


def _crowd(I, rng, spots, look, n=11):
    rng.shuffle(spots)
    for x, y in spots[:n]:
        _worker(I, rng, x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.12, 0.12), 0, 0.8, look)


def _desk(I, x, y, dark, steel, acc):
    I.abox(x, y, 0, 1.0, 0.8, 0.7, dark)

    def scr():
        I.box(x + 0.05, y + 0.2, 0.7, 0.9, 0.14, 0.6, steel)
        I.face([(x + 0.12, y + 0.34, 0.76), (x + 0.88, y + 0.34, 0.76), (x + 0.88, y + 0.34, 1.24), (x + 0.12, y + 0.34, 1.24)], acc, lw=0.7)
        I.line([(x + 0.18, y + 0.34, 0.9), (x + 0.35, y + 0.34, 1.1), (x + 0.5, y + 0.34, 0.95), (x + 0.65, y + 0.34, 1.15), (x + 0.82, y + 0.34, 1.0)], 1.8, WHITE)
    I.add((x + 0.05, y + 0.2, 0.7, x + 0.95, y + 0.34, 1.3), scr)


def robot_giant(rng, W, H, pal=None):
    doc, k, I, C, look = _open(rng, W, H, 10.6, 9.6, 4.9)
    bg, floor, ink, body, two, acc, glow, steel, dark = C
    w, d = 10.6, 9.6
    _hazard(I, 0.45, 0.45, w - 0.45, d - 0.45, two)
    cx, y0, dp = 4.7, 3.3, 2.5                                                # the robot looks to the lower left
    y1 = y0 + dp
    k.put(k.poly([I.p(cx - 2.9, y0 - 0.2), I.p(cx + 3.3, y0 - 0.2), I.p(cx + 3.3, y1 + 1.0), I.p(cx - 2.9, y1 + 1.0)]), mix(floor, ink, 0.3))
    leg = rng.choice(["box", "tube", "tracks"])
    if leg == "tracks":
        for x in (cx - 1.9, cx + 0.6):
            def track(x=x):
                I.box(x, y0 - 0.2, 0.0, 1.3, dp + 0.8, 1.1, dark)
                for q in range(9):
                    y = y0 - 0.1 + q * (dp + 0.6) / 8.5
                    I.line([(x, y, 1.1), (x + 1.3, y, 1.1)], 2.0, steel)
                for q in range(3):
                    I.disc((x + 1.3, y0 + 0.35 + q * 1.15, 0.55), 0.42, "x", steel)
                    I.disc((x + 1.3, y0 + 0.35 + q * 1.15, 0.55), 0.16, "x", two)
            I.add((x, y0 - 0.2, 0, x + 1.3, y1 + 0.6, 1.1), track)
        I.atube((cx - 0.6, y0 + 1.2, 0.75), 0.34, 1.2, "x", steel)
        I.atube((cx, y0 + dp / 2, 1.1), 0.8, 0.55, "z", steel)
        z = 1.65
    else:
        for x in (cx - 1.55, cx + 0.35):
            I.abox(x - 0.12, y0 + 0.3, 0, 1.44, dp + 0.5, 0.62, two)
            if leg == "box":
                I.abox(x + 0.08, y0 + 0.65, 0.62, 1.04, 1.1, 0.75, body)
                I.atube((x + 0.6, y0 + 1.2, 1.37), 0.36, 0.28, "z", dark)
            else:
                for q in range(4):
                    I.atube((x + 0.6, y0 + 1.2, 0.62 + 0.26 * q), 0.5 - 0.09 * (q % 2), 0.26, "z", steel if q % 2 else dark)
        z = 1.66
    tw, th = 4.0, 3.1
    x0, x1 = cx - tw / 2, cx + tw / 2
    R = _rooms(rng, C, look)
    names = list(R)
    rng.shuffle(names)
    split = rng.choice(["one", "two", "two", "side"])

    def torso():
        I.box(x0, y0, z, tw, dp, th, body)
        a, b, e, f = x0 + 0.32, x1 - 0.32, z + 0.34, z + th - 0.32
        if split == "one":
            _recess(I, a, b, y1, e, f, 0.95, mix(body, WHITE, 0.15), mix(floor, WHITE, 0.2), R[names[0]])
        elif split == "two":
            m = (e + f) / 2
            _recess(I, a, b, y1, m + 0.07, f, 0.95, mix(two, WHITE, 0.2), mix(floor, WHITE, 0.2), R[names[0]])
            _recess(I, a, b, y1, e, m - 0.07, 0.95, mix(acc, WHITE, 0.25), mix(steel, WHITE, 0.2), R[names[1]])
        else:
            m = (a + b) / 2
            _recess(I, a, m - 0.06, y1, e, f, 0.95, mix(two, WHITE, 0.2), mix(floor, WHITE, 0.2), R[names[0]])
            _recess(I, m + 0.06, b, y1, e, f, 0.95, mix(acc, WHITE, 0.25), mix(steel, WHITE, 0.2), R[names[1]])
        for q in range(5):                                                    # vents, a dial and rivets on the other side
            I.line([(x1, y0 + 0.4, z + 0.5 + q * 0.2), (x1, y0 + 1.3, z + 0.5 + q * 0.2)], 3.0)
        I.disc((x1, y0 + 1.8, z + 0.95), 0.36, "x", WHITE)
        I.line([(x1, y0 + 1.8, z + 0.95), (x1, y0 + 1.62, z + 1.16)], 2.8, "#E8263C")
        for y in (y0 + 0.14, y1 - 0.14):
            for v in (0.16, th / 2, th - 0.16):
                I.disc((x1, y, z + v), 0.05, "x", ink, False)
    I.add((x0, y0, z, x1, y1, z + th), torso)
    # the open door on its hinges at the far side
    I.abox(x0 - 0.14, y1, z + 0.3, 0.14, 1.5, th - 0.6, mix(body, WHITE, 0.12))
    I.add((x0, y1 + 0.2, z + 0.6, x0 + 0.02, y1 + 1.3, z + th - 0.7), lambda: [I.face([(x0, y1 + 0.25, z + 0.7), (x0, y1 + 1.25, z + 0.7), (x0, y1 + 1.25, z + th - 0.8), (x0, y1 + 0.25, z + th - 0.8)], mix(body, ink, 0.25), lw=0.7), I.disc((x0, y1 + 0.75, z + th / 2), 0.3, "x", two)])
    zs = z + th
    # shoulders and arms: one in place, one on the hook
    I.atube((x1, y0 + 1.25, zs - 0.7), 0.5, 0.35, "x", dark)
    I.abox(x1 + 0.35, y0 + 0.72, zs - 1.55, 0.95, 1.06, 1.35, two)
    I.atube((x1 + 0.82, y0 + 1.25, zs - 1.95), 0.32, 0.4, "z", steel)
    I.abox(x1 + 0.42, y0 + 0.8, zs - 3.05, 0.8, 0.9, 1.1, body)
    for q in (0, 1):
        I.abox(x1 + 0.42 + 0.5 * q, y0 + 0.9, zs - 3.45, 0.26, 0.7, 0.4, dark)
    I.atube((x0 - 0.3, y0 + 1.25, zs - 0.7), 0.5, 0.3, "x", dark, cap=dark)
    # neck and head
    for q in range(3):
        I.atube((cx, y0 + 1.25, zs + 0.14 * q), 0.62 - 0.1 * (q % 2), 0.14, "z", (dark, steel)[q % 2])
    hz, hw, hd, hh = zs + 0.42, 3.0, 2.1, 1.75
    hx, hy = cx - hw / 2, y0 + 0.25
    face = rng.choice(["pie", "pie", "visor", "one"])
    lid = mix(body, ink, 0.2) if rng.random() < 0.3 else None

    def head():
        I.box(hx, hy, hz, hw, hd, hh, body if rng.random() < 0.6 else two)
        yf = hy + hd
        I.face([(hx + 0.2, yf, hz + 0.2), (hx + hw - 0.2, yf, hz + 0.2), (hx + hw - 0.2, yf, hz + hh - 0.18), (hx + 0.2, yf, hz + hh - 0.18)], dark if face == "visor" else mix(body, WHITE, 0.45), lw=0.8)
        if face == "pie":
            for v in (0.33, 0.67):
                _eye_y(I, hx + hw * v, yf, hz + hh * 0.62, 0.42, 0.6, lid)
        elif face == "one":
            _eye_y(I, hx + hw / 2, yf, hz + hh * 0.62, 0.46, 0.6, lid, 0.95)
        else:
            I.face([(hx + 0.38, yf, hz + hh * 0.5), (hx + hw - 0.38, yf, hz + hh * 0.5), (hx + hw - 0.38, yf, hz + hh * 0.8), (hx + 0.38, yf, hz + hh * 0.8)], ink, lw=0.8)
            for v in (0.32, 0.68):
                I.disc((hx + hw * v, yf, hz + hh * 0.65), 0.19, "y", glow, False)
        a, b = hx + hw * 0.27, hx + hw * 0.73
        I.face([(a, yf, hz + hh * 0.17), (b, yf, hz + hh * 0.17), (b, yf, hz + hh * 0.33), (a, yf, hz + hh * 0.33)], ink, lw=0.8)
        for q in range(7):
            I.face([(a + 0.03 + q * (b - a) / 7, yf, hz + hh * 0.19), (a - 0.03 + (q + 1) * (b - a) / 7, yf, hz + hh * 0.19), (a - 0.03 + (q + 1) * (b - a) / 7, yf, hz + hh * 0.31), (a + 0.03 + q * (b - a) / 7, yf, hz + hh * 0.31)], glow if q % 2 else WHITE, False)
        I.tube((hx + hw, hy + hd / 2, hz + hh * 0.55), 0.5, 0.2, "x", two)
        I.disc((hx + hw + 0.2, hy + hd / 2, hz + hh * 0.55), 0.24, "x", acc)
    I.add((hx, hy, hz, hx + hw + 0.2, hy + hd, hz + hh), head)
    for q in ((0.5,), (0.25, 0.75), (0.5,))[rng.randrange(3)]:
        I.atube((hx + hw * q, hy + hd * 0.5, hz + hh), 0.16, 0.14, "z", dark)
        I.atube((hx + hw * q, hy + hd * 0.5, hz + hh + 0.14), 0.05, 0.5, "z", steel)
        I.add((hx + hw * q - 0.2, hy + hd * 0.5 - 0.2, hz + hh + 0.64, hx + hw * q + 0.2, hy + hd * 0.5 + 0.2, hz + hh + 1.05), lambda q=q: I.blob([(hx + hw * q, hy + hd * 0.5, hz + hh + 0.8, 0.17)], acc))
    _worker(I, rng, hx + hw * 0.8, hy + hd * 0.75, hz + hh, 0.8, look, "point")
    # the other arm hangs on a crane at the left
    ax, ay, az = 1.35, 5.9, 2.7

    def arm():
        for a, b in ((-0.4, -0.35), (0.4, -0.35), (0.4, 0.35)):
            I.line([(ax + a, ay + b, az + 1.2), (ax, ay, az + 1.9)], 1.7)
        I.box(ax - 0.5, ay - 0.5, az, 1.0, 1.0, 1.2, two)
        I.disc((ax + 0.5, ay, az + 0.75), 0.32, "x", dark)
    I.add((ax - 0.5, ay - 0.5, az, ax + 0.5, ay + 0.5, az + 1.9), arm)
    I.atube((ax, ay, az - 0.35), 0.28, 0.35, "z", steel)
    I.abox(ax - 0.42, ay - 0.42, az - 1.4, 0.84, 0.84, 1.05, body)
    for q in (0, 1):
        I.abox(ax - 0.4 + 0.52 * q, ay - 0.35, az - 1.8, 0.26, 0.7, 0.4, dark)
    _crane(I, ax, 1.0, az + 2.1, ay - 1.0, acc, az + 1.9, dark)
    _scaffold(I, rng, cx + 3.65, y0 - 0.1, 0.95, 2.2, [1.5, 3.1, 4.7], acc if acc != body else two, look, dark)
    for q, c in enumerate((acc, two, glow)):
        _cable(I, [(cx - 0.6 + q * 0.5, y1 + 0.7, 0), (cx - 0.9 + q * 0.4, y1 + 1.7, 0), (cx - 2.0 + 0.2 * q, d - 1.3 + 0.16 * q, 0), (1.9, d - 1.4 + 0.1 * q, 0)], c)
    _desk(I, 0.85, d - 1.7, dark, steel, acc)
    _crate(I, rng, 9.2, 1.0, 0, 0.8, [two, acc, "#D9A066"])
    _crate(I, rng, 9.3, 7.9, 0, 0.6, [two, acc, "#D9A066"])
    _crate(I, rng, 8.5, 0.9, 0, 0.5, [two, acc, "#D9A066"])
    for i, (x, y, r) in enumerate(((6.4, 8.1, 0.42), (7.3, 8.4, 0.28), (7.1, 7.5, 0.22))):
        I.add((x - r, y - r, 0, x + r, y + r, 0.14), lambda x=x, y=y, r=r, i=i: _gear(I, x, y, 0, r, 0.14, (steel, two, acc)[i]))
    for x, y in ((5.4, 9.0), (9.9, 6.4), (0.8, 3.4), (3.3, 0.9)):
        _cone(I, x, y, 0, "#FF7A2F")
    _crowd(I, rng, [(3.2, 7.6), (4.6, 7.4), (5.6, 7.2), (2.2, 8.9), (8.4, 7.3), (9.7, 3.4), (9.6, 5.2), (8.1, 8.9), (6.4, 9.1), (0.8, 5.0), (2.6, 1.4), (7.4, 1.3), (6.0, 1.6), (3.9, 8.9)], look)
    I.flush()
    seal(doc, W, H)
    title = "Giant Robot Standing In A Workshop With Its Chest Open, Tiny Engineers In The Rooms Inside, Scaffold, Crane And Gears, Isometric Technology Illustration"
    return doc, _out("robot_giant", "Giant Robot Workshop", title, ["Giant Robot Workshop", "Tiny Engineers In A Robot", "Isometric Robot Assembly"], "A giant robot stands with an open chest while tiny engineers work in the rooms inside it.", ["robot", "engineers", "isometric", "workshop", "assembly", "technology", "ai", "machine", "gears", "crane", "scaffold", "tiny people", "teamwork", "automation"], [body, two, acc, floor], bg)


def robot_dog(rng, W, H, pal=None):
    w, d = 12.2, 8.6
    doc, k, I, C, look = _open(rng, W, H, w, d, 3.3)
    bg, floor, ink, body, two, acc, glow, steel, dark = C
    _hazard(I, 0.45, 0.45, w - 0.45, d - 0.45, two)
    x0, x1, y0, y1, z, th = 2.6, 7.6, 2.7, 4.9, 1.75, 2.2
    k.put(k.poly([I.p(x0 - 0.2, y0 - 0.2), I.p(x1 + 2.3, y0 - 0.2), I.p(x1 + 2.3, y1 + 0.5), I.p(x0 - 0.2, y1 + 0.5)]), mix(floor, ink, 0.3))
    for x in (x0 + 0.1, x1 - 1.1):                                            # four legs
        for y in (y0 + 0.02, y1 - 0.92):
            I.abox(x - 0.1, y - 0.05, 0, 1.25, 1.0, 0.42, two)
            I.abox(x + 0.1, y + 0.1, 0.42, 0.8, 0.7, 0.6, body)
            for q in range(3):
                I.atube((x + 0.5, y + 0.45, 1.02 + 0.245 * q), 0.32 - 0.07 * (q % 2), 0.245, "z", (dark, steel)[q % 2])
    R = _rooms(rng, C, look)
    n = rng.choice([2, 3])
    names = rng.sample(list(R), n)

    def tub():
        I.box(x0, y0, z, x1 - x0, y1 - y0, th, body)
        a, b = x0 + 0.3, x1 - 0.3
        for q in range(n):
            p, e = a + (b - a) * q / n + 0.05, a + (b - a) * (q + 1) / n - 0.05
            _recess(I, p, e, y1, z + 0.28, z + th - 0.28, 0.95, mix((two, acc, body)[q], WHITE, 0.22), mix(floor, WHITE, 0.2), R[names[q]])
        for q in range(4):                                                    # a row of spots on the back
            I.disc((x0 + 0.8 + q * 1.1, y0 + 1.1, z + th), 0.3, "z", (two, acc)[q % 2], lw=0.8)
    I.add((x0, y0, z, x1, y1, z + th), tub)
    # the side panel leans on the floor in front
    def panel():
        I.box(3.0, 7.1, 0, 3.2, 0.14, 1.7, mix(body, WHITE, 0.12))
        I.face([(3.2, 7.24, 0.2), (6.0, 7.24, 0.2), (6.0, 7.24, 1.5), (3.2, 7.24, 1.5)], mix(body, WHITE, 0.4), lw=0.7)
        for u, v, r in ((4.6, 0.72, 0.3), (4.15, 1.1, 0.15), (4.45, 1.27, 0.15), (4.78, 1.27, 0.15), (5.08, 1.1, 0.15)):       # a paw
            I.disc((u, 7.24, v), r, "y", two)
    I.add((3.0, 7.1, 0, 6.2, 7.24, 1.7), panel)
    # tail: a spring with a ball
    tz = z + th

    def tail():
        P = [(x0 + 0.35 + 0.2 * math.cos(t * TAU * 5), y0 + 1.1 + 0.2 * math.sin(t * TAU * 5), tz + 1.3 * t) for t in (i / 120 for i in range(121))]
        I.line(P, 5.0)
        I.line(P, 2.8, steel)
        I.blob([(x0 + 0.35, y0 + 1.1, tz + 1.5, 0.24)], acc)
    I.add((x0 + 0.1, y0 + 0.85, tz, x0 + 0.6, y0 + 1.35, tz + 1.8), tail)
    # head to the lower right
    for q in range(3):
        I.atube((x1 + 0.12 * q, y0 + 1.1, tz - 0.4), 0.55 - 0.08 * (q % 2), 0.12, "x", (dark, steel)[q % 2])
    hx, hy, hz, hw, hd, hh = x1 + 0.36, y0 - 0.1, tz - 0.95, 1.7, 2.4, 1.9
    ear = rng.choice(["box", "cone", "flap"])
    for y in (hy + 0.1, hy + hd - 0.65):
        if ear == "box":
            I.abox(hx + 0.2, y, hz + hh, 0.5, 0.55, 0.75, two)
        elif ear == "cone":
            I.atube((hx + 0.5, y + 0.28, hz + hh), 0.36, 0.95, "z", two, r2=0.03)
    if ear == "flap":
        I.abox(hx + 0.3, hy + hd, hz + 0.6, 0.8, 0.22, 1.3, two)
        I.abox(hx + 0.3, hy - 0.22, hz + 0.6, 0.8, 0.22, 1.3, two)
    lid = mix(body, ink, 0.2) if rng.random() < 0.3 else None

    def head():
        I.box(hx, hy, hz, hw, hd, hh, body)
        xf = hx + hw
        I.face([(xf, hy + 0.16, hz + 0.85), (xf, hy + hd - 0.16, hz + 0.85), (xf, hy + hd - 0.16, hz + hh - 0.14), (xf, hy + 0.16, hz + hh - 0.14)], mix(body, WHITE, 0.45), lw=0.8)
        for v in (0.3, 0.7):
            _eye_x(I, xf, hy + hd * v, hz + 1.36, 0.36, lid)
        for q in range(4):
            I.line([(hx + 0.4, hy + hd, hz + 0.5 + q * 0.2), (hx + 1.2, hy + hd, hz + 0.5 + q * 0.2)], 2.8)
    I.add((hx, hy, hz, hx + hw, hy + hd, hz + hh), head)
    sx = hx + hw

    def snout():
        I.box(sx, hy + 0.55, hz + 0.05, 0.9, hd - 1.1, 0.72, mix(body, WHITE, 0.35))
        I.face([(sx + 0.9, hy + 0.7, hz + 0.16), (sx + 0.9, hy + hd - 0.7, hz + 0.16), (sx + 0.9, hy + hd - 0.7, hz + 0.32), (sx + 0.9, hy + 0.7, hz + 0.32)], ink, False)
        I.box(sx + 0.55, hy + hd / 2 - 0.26, hz + 0.77, 0.42, 0.52, 0.28, ink)
        I.box(sx + 0.88, hy + hd / 2 - 0.28, hz - 0.42, 0.08, 0.5, 0.6, "#FF6F8E")
    I.add((sx, hy + 0.55, hz - 0.42, sx + 0.97, hy + hd - 0.55, hz + 1.05), snout)
    # a battery bone on the hook
    cx, cy, bz = 1.3, 4.3, 2.3

    def bone():
        I.line([(cx, cy - 0.7, bz + 0.3), (cx, cy, bz + 1.1)], 1.8)
        I.line([(cx, cy + 0.7, bz + 0.3), (cx, cy, bz + 1.1)], 1.8)
        for y in (cy - 1.0, cy + 0.72):
            I.box(cx - 0.42, y, bz - 0.1, 0.36, 0.36, 0.4, WHITE)
            I.box(cx + 0.06, y, bz - 0.1, 0.36, 0.36, 0.4, WHITE)
        I.box(cx - 0.2, cy - 0.7, bz - 0.06, 0.4, 1.45, 0.34, acc)
        I.face([(cx + 0.2, cy + 0.1, bz + 0.24), (cx + 0.2, cy + 0.28, bz + 0.12), (cx + 0.2, cy + 0.06, bz + 0.12), (cx + 0.2, cy - 0.06, bz - 0.02), (cx + 0.2, cy - 0.2, bz + 0.13), (cx + 0.2, cy + 0.0, bz + 0.13)], WHITE, False)
    I.add((cx - 0.45, cy - 1.0, bz - 0.1, cx + 0.45, cy + 1.1, bz + 1.1), bone)
    _crane(I, cx, 0.9, bz + 1.3, cy - 0.9, two, bz + 1.1, dark)
    _ladder(I, x0 + 1.0, y1, 0, z + 0.25, acc)
    _ladder(I, x1 - 1.5, y1, 0, z + 0.25, acc)
    _worker(I, rng, x0 + 1.9, y1 - 0.5, tz, 0.8, look, "point")
    _worker(I, rng, x1 - 0.9, y0 + 0.5, tz, 0.8, look, "board")
    _worker(I, rng, hx + 0.7, hy + hd / 2, hz + hh, 0.8, look, "up")
    for q, c in enumerate((acc, two, glow)):
        _cable(I, [(x0 + 0.6 + 0.4 * q, y1 + 0.5, 0), (x0 + 0.2 + 0.3 * q, y1 + 1.5, 0), (1.6 + 0.1 * q, 6.6 + 0.2 * q, 0), (1.3, 7.2 - 0.1 * q, 0)], c)
    _desk(I, 0.8, 6.9, dark, steel, acc)
    for x, y, s in ((10.0, 0.9, 0.8), (9.3, 0.8, 0.5), (11.0, 7.4, 0.7), (10.4, 7.6, 0.45)):
        _crate(I, rng, x, y, 0, s, [two, acc, "#D9A066"])
    for i, (x, y, r) in enumerate(((7.6, 7.3, 0.4), (8.4, 7.6, 0.26))):
        I.add((x - r, y - r, 0, x + r, y + r, 0.14), lambda x=x, y=y, r=r, i=i: _gear(I, x, y, 0, r, 0.14, (steel, acc)[i]))
    for x, y in ((6.9, 8.1), (11.6, 5.6), (2.3, 8.0), (4.6, 0.8)):
        _cone(I, x, y, 0, "#FF7A2F")
    _lamp(I, 11.4, 1.0, 0, 2.6, two, glow)
    _crowd(I, rng, [(5.0, 6.2), (6.4, 6.4), (7.6, 6.2), (9.0, 6.6), (10.0, 6.1), (11.3, 4.6), (2.6, 7.8), (9.6, 7.9), (5.5, 7.9), (1.2, 2.6), (3.4, 1.3), (6.3, 1.4), (8.3, 1.4), (1.9, 5.6)], look, 10)
    I.flush()
    seal(doc, W, H)
    title = "Giant Robot Dog In Repair, Tiny Engineers Working In The Rooms Inside Its Body, Battery Bone On A Crane, Isometric Workshop, Funny Technology Illustration"
    return doc, _out("robot_dog", "Giant Robot Dog", title, ["Giant Robot Dog Repair", "Robot Pet Workshop", "Isometric Mechanical Dog"], "Tiny engineers mend a giant robot dog and work in the rooms inside its body.", ["robot", "dog", "pet", "isometric", "workshop", "repair", "engineers", "technology", "machine", "crane", "tiny people", "funny", "ai"], [body, two, acc, floor], bg)


def machine_rooms(rng, W, H, pal=None):
    w, d = 9.6, 9.0
    kind = rng.choice(["arcade", "arcade", "computer", "vending"])
    doc, k, I, C, look = _open(rng, W, H, w, d, {"arcade": 4.7, "computer": 6.2, "vending": 5.0}[kind])
    bg, floor, ink, body, two, acc, glow, steel, dark = C
    _hazard(I, 0.45, 0.45, w - 0.45, d - 0.45, two)
    x0, y0 = 2.6, 2.4
    mw, md, mh = {"arcade": (3.8, 3.2, 5.0), "computer": (3.4, 3.8, 5.4), "vending": (4.2, 3.0, 5.6)}[kind]
    x1, y1 = x0 + mw, y0 + md
    k.put(k.poly([I.p(x0 + 0.1, y0 + 0.1), I.p(x1 + 1.0, y0 + 0.1), I.p(x1 + 1.0, y1 + 1.0), I.p(x0 + 0.1, y1 + 1.0)]), mix(floor, ink, 0.3))
    R = _rooms(rng, C, look)
    names = list(R)
    rng.shuffle(names)
    names = names + names
    I.abox(x0 + 0.1, y0 + 0.1, 0, mw - 0.2, md - 0.2, 0.3, dark)
    z = 0.3

    def box():
        I.box(x0, y0, z, mw, md, mh, body)
        a, b, e, f = x0 + 0.28, x1 - 0.28, z + 0.28, z + mh - 0.3
        rows = 3
        q = 0
        for j in range(rows):
            lo, hi = e + (f - e) * j / rows + 0.06, e + (f - e) * (j + 1) / rows - 0.06
            cols = rng.choice([1, 2, 2]) if j else 2
            cut = rng.uniform(0.4, 0.6)
            for (u, v) in ([(a, b)] if cols == 1 else [(a, a + (b - a) * cut - 0.06), (a + (b - a) * cut + 0.06, b)]):
                _recess(I, u, v, y1, lo, hi, 0.95, mix((two, acc, "#FFF3D6", mix(body, WHITE, 0.4))[q % 4], WHITE, 0.2), mix((floor, steel)[q % 2], WHITE, 0.2), R[names[q]])
                q += 1
        # the side: pictures and slots
        if kind == "arcade":
            for q in range(4):
                I.face([(x1, y0 + 0.2 + 0.0, z + 0.5 + q * 1.05), (x1, y1 - 0.2, z + 1.0 + q * 1.05), (x1, y1 - 0.2, z + 1.4 + q * 1.05), (x1, y0 + 0.2, z + 0.9 + q * 1.05)], (two, acc, glow, WHITE)[q], False)
            _eye_x(I, x1, y0 + md * 0.3, z + mh * 0.55, 0.5)
            _eye_x(I, x1, y0 + md * 0.3 + 0.75, z + mh * 0.55, 0.5)
        elif kind == "computer":
            for q in range(9):
                I.line([(x1, y0 + 0.5, z + 0.7 + q * 0.2), (x1, y1 - 0.5, z + 0.7 + q * 0.2)], 3.0)
            I.disc((x1, y0 + md / 2, z + mh * 0.72), 0.95, "x", dark)
            I.disc((x1, y0 + md / 2, z + mh * 0.72), 0.2, "x", two)
            for q in range(6):
                t = TAU * q / 6
                I.face([(x1, y0 + md / 2 + 0.22 * math.cos(t), z + mh * 0.72 + 0.22 * math.sin(t)), (x1, y0 + md / 2 + 0.86 * math.cos(t + 0.15), z + mh * 0.72 + 0.86 * math.sin(t + 0.15)), (x1, y0 + md / 2 + 0.8 * math.cos(t + 0.65), z + mh * 0.72 + 0.8 * math.sin(t + 0.65))], steel, lw=0.6)
        else:
            for q in range(5):
                I.disc((x1, y0 + 0.6 + 0.45 * q, z + 1.0 + 0.8 * q), 0.34 + 0.08 * (q % 2), "x", SPARE[q], lw=0.8)
                I.disc((x1, y0 + 0.5 + 0.45 * q, z + 1.12 + 0.8 * q), 0.08, "x", WHITE, False)
    I.add((x0, y0, z, x1, y1, z + mh), box)
    zt = z + mh
    if kind == "arcade":                                                      # lit sign, and a control desk in front
        def sign(zt=zt):
            I.box(x0 - 0.1, y0, zt, mw + 0.2, md + 0.25, 0.95, two)
            yf = y1 + 0.25
            I.face([(x0 + 0.1, yf, zt + 0.14), (x1 - 0.1, yf, zt + 0.14), (x1 - 0.1, yf, zt + 0.81), (x0 + 0.1, yf, zt + 0.81)], glow, lw=0.8)
            n = 9
            for q in range(n):                                                # invaders of our own
                x = x0 + 0.45 + q * (mw - 0.9) / (n - 1)
                for a, b in ((-1, 0), (0, 0), (1, 0), (-1, 1), (1, 1), (0, -1), (-1.8, -1), (1.8, -1)):
                    u = 0.05
                    I.face([(x + a * 2 * u - u, yf, zt + 0.48 + b * 2 * u - u), (x + a * 2 * u + u, yf, zt + 0.48 + b * 2 * u - u), (x + a * 2 * u + u, yf, zt + 0.48 + b * 2 * u + u), (x + a * 2 * u - u, yf, zt + 0.48 + b * 2 * u + u)], (ink, acc, two)[q % 3], False)
        I.add((x0 - 0.1, y0, zt, x1 + 0.1, y1 + 0.25, zt + 0.95), sign)
        zt += 0.95
    elif kind == "computer":                                                  # a monitor with a face on top
        I.atube((x0 + mw / 2, y0 + md / 2, zt), 0.5, 0.3, "z", dark)

        def mon(zt=zt):
            a, b, y = x0 - 0.35, x1 + 0.35, y0 + 0.9
            I.box(a, y, zt + 0.3, b - a, 1.5, 2.3, mix(body, WHITE, 0.2))
            yf = y + 1.5
            I.face([(a + 0.25, yf, zt + 0.62), (b - 0.25, yf, zt + 0.62), (b - 0.25, yf, zt + 2.4), (a + 0.25, yf, zt + 2.4)], dark, lw=0.8)
            I.face([(a + 0.42, yf, zt + 0.78), (b - 0.42, yf, zt + 0.78), (b - 0.42, yf, zt + 2.24), (a + 0.42, yf, zt + 2.24)], mix(acc, ink, 0.1), False)
            for v in (0.34, 0.66):
                _eye_y(I, a + (b - a) * v, yf, zt + 1.62, 0.46, 0.6)
            I.line([(a + (b - a) * (0.38 + 0.24 * i / 16), yf, zt + 1.05 - 0.14 * math.sin(math.pi * i / 16)) for i in range(17)], 5.0, WHITE)
        I.add((x0 - 0.35, y0 + 0.9, zt + 0.3, x1 + 0.35, y0 + 2.4, zt + 2.6), mon)
        zt += 2.6
    else:
        I.abox(x0 - 0.1, y0 - 0.1, zt, mw + 0.2, md + 0.2, 0.35, two)
        for q in range(3):
            I.atube((x0 + 0.8 + q * 1.3, y0 + md / 2, zt + 0.35), 0.42, 0.95, "z", SPARE[q * 2 % 6], cap=steel)
        zt += 1.3
    if kind != "computer":
        _worker(I, rng, x1 - 0.5, y1 - 0.4, zt if kind == "arcade" else zt - 0.95, 0.8, look, "point")
        _worker(I, rng, x0 + 0.7, y0 + (0.7 if kind == "arcade" else 2.5), zt if kind == "arcade" else zt - 0.95, 0.8, look, "up")
    _scaffold(I, rng, x1 + 0.45, y0 + 0.4, 0.95, 2.1, [1.6, 3.2, 4.8], two, look, dark)
    # what came off: the front with its glass, or coins, tokens and cans
    def front():
        I.box(1.0, 7.0, 0, 3.0, 0.14, 1.9, mix(body, WHITE, 0.12))
        I.face([(1.25, 7.14, 0.7), (3.75, 7.14, 0.7), (3.75, 7.14, 1.7), (1.25, 7.14, 1.7)], mix(glow, WHITE, 0.3), lw=0.8)
        I.line([(1.5, 7.14, 1.0), (2.1, 7.14, 1.6)], 5.0, WHITE)
        for q in range(4):
            I.disc((1.6 + 0.6 * q, 7.14, 0.36), 0.16, "y", SPARE[q])
    I.add((1.0, 7.0, 0, 4.0, 7.14, 1.9), front)
    for q, (x, y) in enumerate(((5.6, 7.3), (6.3, 7.8), (5.0, 8.0))):
        n = (5, 3, 2)[q]
        for j in range(n):
            I.atube((x, y, 0.13 * j), 0.36, 0.13, "z", "#FFC93C", cap="#FFE58A")
    for q, c in enumerate((acc, two, glow)):
        _cable(I, [(x1 + 0.2, y0 + 0.5 + 0.2 * q, 0), (x1 + 1.6, y0 - 0.4 + 0.2 * q, 0), (8.3, 1.6 + 0.15 * q, 0), (8.7, 1.1 + 0.1 * q, 0)], c)
    _crate(I, rng, 8.4, 0.7, 0, 0.7, [two, acc, "#D9A066"])
    _crate(I, rng, 0.7, 0.8, 0, 0.7, [two, acc, "#D9A066"])
    _crate(I, rng, 8.5, 7.7, 0, 0.6, [two, acc, "#D9A066"])
    for x, y in ((7.6, 8.3), (0.8, 6.0), (8.9, 6.6)):
        _cone(I, x, y, 0, "#FF7A2F")
    _lamp(I, 0.7, 3.4, 0, 2.6, two, glow)
    _crowd(I, rng, [(2.0, 6.3), (3.4, 6.4), (4.6, 6.5), (6.0, 6.4), (7.2, 6.7), (8.6, 5.4), (8.8, 3.4), (3.0, 8.3), (7.0, 8.4), (1.5, 2.0), (1.4, 4.6), (4.3, 1.2), (6.6, 1.2), (1.1, 8.2)], look, 10)
    I.flush()
    seal(doc, W, H)
    n = {"arcade": "Arcade Machine", "computer": "Computer", "vending": "Vending Machine"}[kind]
    title = f"Inside A Giant {n}, Cutaway With Tiny Workers In Little Rooms, Gears, Servers And Offices, Isometric Cross Section Illustration"
    return doc, _out("machine_rooms", f"Inside A {n}", title, [f"Inside A {n}", "Tiny People Machine Cutaway", "Isometric Cross Section"], f"The front of a giant {n.lower()} is off and a tiny crew runs it from the rooms inside.", [n.lower(), "cutaway", "cross section", "isometric", "tiny people", "technology", "rooms", "gears", "how it works", "retro", "teamwork"], [body, two, acc, floor], bg)


# ---------------------------------------------------------------- layer by layer
class _Plate:
    """A flat layer of a device, lying on its back (z up) or standing (facing y). a runs across, b from the top down, n out of the front."""

    def __init__(self, I, stand, x, y, z, h):
        self.I, self.stand, self.x, self.y, self.z, self.h = I, stand, x, y, z, h

    def p(self, a, b, n):
        return (self.x + a, self.y + n, self.z + self.h - b) if self.stand else (self.x + a, self.y + b, self.z + n)

    def box(self, a, b, n, w, h, t, c, **kw):
        if self.stand:
            self.I.box(self.x + a, self.y + n, self.z + self.h - b - h, w, t, h, c, **({"right": None} if False else {}))
        else:
            self.I.box(self.x + a, self.y + b, self.z + n, w, h, t, c)

    def tube(self, a, b, n, r, t, c, cap=None):
        self.I.tube(self.p(a, b, n), r, t, "y" if self.stand else "z", c, cap=cap)

    def slab(self, pts, n, t, c, lw=1.0, top=None):
        """A flat piece of any outline, t thick."""
        ink = self.I.ink
        L = len(pts)
        area = sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(L))
        Q = []
        for i in range(L):
            (a0, b0), (a1, b1) = pts[i - 1], pts[i]
            nx, ny = (b1 - b0, a0 - a1) if area > 0 else (b0 - b1, a1 - a0)
            h = math.hypot(nx, ny) or 1
            if (nx + ny) / h > 0.03 and h > 1e-4:
                Q.append((a0 + a1 + b0 + b1, (a0, b0), (a1, b1), nx / h))
        for g in (1, 0):                                                      # first a dark rim, then the sides in two tones
            for _d, u, v, nx in sorted(Q):
                if g:
                    self.I.line([self.p(*u, n), self.p(*v, n)], 2.6 * lw, ink)
                    self.I.line([self.p(*u, n + t), self.p(*u, n)], 1.6 * lw, ink)
                else:
                    self.I.face([self.p(*u, n), self.p(*v, n), self.p(*v, n + t), self.p(*u, n + t)], mix(c, ink, 0.12 + 0.22 * max(0, min(1, nx))), False)
        self.face(pts, n + t, top or mix(c, WHITE, 0.16), lw=lw)

    def disc(self, a, b, n, r, c, line=True, lw=1.0):
        self.I.disc(self.p(a, b, n), r, "y" if self.stand else "z", c, line, lw)

    def face(self, pts, n, c, line=True, lw=1.0):
        self.I.face([self.p(a, b, n) for a, b in pts], c, line, lw)

    def line(self, pts, n, w, c=None):
        self.I.line([self.p(a, b, n) for a, b in pts], w, c)


def exploded_gadget(rng, W, H, pal=None):
    bg, floor, ink, body, two, acc, glow, coats, pants = _colors(rng, SHOP)
    wide = W > H * 1.15
    kind = rng.choice(["console", "phone", "cassette", "camera", "camera", "cartridge", "cartridge", "synth", "synth", "sneaker", "sneaker", "engine", "engine"])
    dw, dh = {"console": (3.5, 5.6), "phone": (3.1, 5.8), "cassette": (6.0, 3.8), "camera": (5.6, 3.9), "cartridge": (4.5, 4.8), "synth": (8.4, 3.7), "sneaker": (3.0, 7.2), "engine": (6.0, 3.2)}[kind]
    n = {"console": 6, "phone": 6, "camera": 7, "sneaker": 5}.get(kind, 5)
    wide = wide and kind not in ("sneaker", "engine")
    look = (coats, pants, two, SKINS)
    steel, dark = mix("#C4CCD8", body, 0.12), mix(ink, "#C4CCD8", 0.28)
    if wide:
        gap = {"cassette": 2.3, "camera": 1.85, "cartridge": 2.3, "synth": 2.1}.get(kind, 2.15)
        w, d = dw + 3.6, gap * (n - 1) + 4.2
        doc, k, I, X, Y = _stage(rng, W, H, bg, floor, ink, w, d, dh * 0.72)
    else:
        gap = {"sneaker": 1.45, "engine": 1.75, "camera": 1.7}.get(kind, 2.0)
        w, d = dw + 3.2, dh + 2.6
        doc, k, I, X, Y = _stage(rng, W, H, bg, floor, ink, w, d, gap * n - (w + d) * 0.12)
    _backdrop(rng, k, X, Y, bg, ink, [body, two, acc])
    k.put(k.poly([I.p(-0.5, -0.5, -0.9), I.p(w + 0.6, -0.5, -0.9), I.p(w + 0.6, d + 0.6, -0.9), I.p(-0.5, d + 0.6, -0.9)]), mix(bg, ink, 0.22))
    _grid_floor(I, w, d, floor, mix(floor, ink, 0.16))
    _hazard(I, 0.4, 0.4, w - 0.4, d - 0.4, two)
    ox, oy = (1.9, 1.5) if wide else (1.6, 1.3)
    k.put(k.poly([I.p(ox, oy), I.p(ox + dw + 0.4, oy), I.p(ox + dw + 0.4, d - 1.5 if wide else oy + dh + 0.3), I.p(ox, d - 1.5 if wide else oy + dh + 0.3)]), mix(floor, ink, 0.28))
    board = rng.choice(["#1F9D6B", "#2E6BB8", "#7A4BC8"])
    if luminance(board) > luminance(body) - 0.05 and luminance(board) < luminance(body) + 0.05:
        board = "#1F9D6B"
    shell = body

    def back(P):
        P.box(0, 0, 0, dw, dh, 0.45, shell)
        P.box(0.22, 0.22, 0.45, dw - 0.44, dh - 0.44, 0.02, mix(shell, ink, 0.28))
        for q in range(4):
            P.box(0.35, 0.5 + q * (dh - 1.2) / 3, 0.47, dw - 0.7, 0.12, 0.14, mix(shell, WHITE, 0.15))
        for a in (0.3, dw - 0.3):
            for b in (0.3, dh - 0.3):
                P.tube(a, b, 0.47, 0.13, 0.25, steel, cap=ink)

    def power(P):
        P.box(0.2, 0.2, 0, dw - 0.4, dh - 0.4, 0.12, steel)
        m = 3 if dw > dh else 2
        for q in range(m):
            e = (dw - 0.9) / m
            P.box(0.4 + q * (e + 0.05), 0.55, 0.12, e - 0.1, dh * 0.58, 0.4, (two, acc, two)[q])
            a, b = 0.4 + q * (e + 0.05) + e / 2 - 0.05, 0.55 + dh * 0.29
            P.face([(a + 0.1, b - 0.5), (a - 0.25, b + 0.08), (a, b + 0.08), (a - 0.1, b + 0.5), (a + 0.25, b - 0.08), (a, b - 0.08)], 0.52, WHITE, False)
        P.tube(dw / 2, dh - 0.75, 0.12, 0.36, 0.2, dark, cap=glow)
        for q in range(3):
            P.line([(0.6 + 0.2 * q, dh * 0.58 + 0.6), (0.6 + 0.2 * q, dh - 0.9 + 0.12 * q), (dw / 2 - 0.4, dh - 0.9 + 0.12 * q)], 0.13, 3.4, (acc, two, glow)[q])

    def circuit(P):
        P.box(0.12, 0.12, 0, dw - 0.24, dh - 0.24, 0.14, board)
        z = 0.145
        lt = mix(board, WHITE, 0.42)
        for q in range(9):
            a = 0.35 + q * (dw - 0.7) / 8
            b = rng.uniform(0.3, 0.7) * dh
            P.line([(a, 0.3), (a, b), (a + 0.25 * rng.choice([-1, 1]), b + 0.25), (a, dh - 0.35)], z, 1.6, lt)
        for u, v, a, b, c in ((0.18, 0.12, 1.15, 1.15, dark), (0.58, 0.2, 0.95, 0.6, dark), (0.16, 0.5, 0.7, 1.0, steel), (0.55, 0.46, 1.05, 1.05, dark), (0.2, 0.8, 1.3, 0.5, two)):
            a, b = min(a, dw * 0.36), min(b, dh * 0.26)
            A, B = u * dw, v * dh
            for q in range(5):
                P.line([(A - 0.1, B + b * (q + 0.5) / 5), (A + a + 0.1, B + b * (q + 0.5) / 5)], z, 2.0, steel)
            P.box(A, B, z, a, b, 0.2, c)
            P.disc(A + 0.15, B + 0.15, z + 0.201, 0.05, WHITE, False)
        for u, v, c in ((0.62, 0.8, acc), (0.74, 0.8, acc), (0.86, 0.8, two), (0.86, 0.08, glow), (0.5, 0.36, acc)):
            P.tube(u * dw, v * dh, z, 0.14, 0.36, c)

    def screen(P):
        P.box(0.25, 0.25, 0, dw - 0.5, (dh * 0.56 if kind == "console" else dh - 0.5), 0.16, dark)
        h = dh * 0.56 if kind == "console" else dh - 0.5
        P.face([(0.4, 0.4), (dw - 0.4, 0.4), (dw - 0.4, 0.1 + h), (0.4, 0.1 + h)], 0.161, mix(acc, ink, 0.1), lw=0.8)
        if kind == "console":
            _face(P, dw / 2, 0.25 + h * 0.46, h * 0.2)
        else:
            _face(P, dw / 2, 1.35, 0.42)
            for j in range(3):
                for i in range(3):
                    a, b = 0.62 + i * (dw - 1.24) / 3 + 0.06, 2.45 + j * 0.92
                    e = (dw - 1.24) / 3 - 0.14
                    P.box(a, b, 0.162, e, e, 0.07, SPARE[(i + 2 * j) % 6])

    def _face(P, a, b, r, z0=0.17):
        for z in (-1, 1):
            E = [(a + z * r * 0.85 + 0.68 * r * math.cos(t), b + r * math.sin(t)) for t in (TAU * i / 60 for i in range(60))]
            P.face(E, z0, WHITE, lw=1.5)
            u, v = a + z * r * 0.85 + 0.1 * r, b + 0.16 * r
            P.face([(u, v)] + [(u + 0.44 * r * math.cos(t), v + 0.66 * r * math.sin(t)) for t in (-0.75 + 0.36 + (TAU - 0.72) * i / 50 for i in range(51))], z0, ink, False)
        P.line([(a - 0.5 * r + r * i / 14, b + 1.35 * r + 0.25 * r * math.sin(math.pi * i / 14)) for i in range(15)], z0, 5.0, WHITE)

    def keys(P):
        y = dh * 0.74
        P.box(0.45, y - 0.18, 0, 1.2, 0.4, 0.3, dark)
        P.box(0.85, y - 0.58, 0, 0.4, 1.2, 0.3, dark)
        P.box(0.85, y - 0.18, 0.3, 0.4, 0.4, 0.02, mix(dark, WHITE, 0.2))
        P.tube(dw - 0.65, y - 0.35, 0, 0.32, 0.3, two)
        P.tube(dw - 1.3, y + 0.25, 0, 0.32, 0.3, acc)
        for q in range(2):
            P.box(1.15 + q * 0.7, dh - 0.55, 0, 0.5, 0.18, 0.2, steel)

    def reels(P):
        P.box(0.15, 0.15, 0, dw - 0.3, dh - 0.3, 0.1, steel)
        for a, r in ((dw * 0.3, 1.02), (dw * 0.7, 0.72)):
            P.tube(a, dh * 0.45, 0.1, r, 0.26, "#4A2B20", cap="#6B4030")
            P.tube(a, dh * 0.45, 0.36, 0.42, 0.06, WHITE)
            for q in range(6):
                t = TAU * q / 6
                P.line([(a + 0.2 * math.cos(t), dh * 0.45 + 0.2 * math.sin(t)), (a + 0.34 * math.cos(t), dh * 0.45 + 0.34 * math.sin(t))], 0.421, 4.5)
        P.line([(dw * 0.3 - 0.9, dh * 0.6), (0.5, dh - 0.45), (dw - 0.5, dh - 0.45), (dw * 0.7 + 0.66, dh * 0.6)], 0.12, 3.6, "#4A2B20")
        for a in (0.5, dw - 0.5):
            P.tube(a, dh - 0.45, 0.1, 0.18, 0.3, acc)

    def frame(P):
        """The front: a frame round a real opening."""
        c = shell
        if kind == "console":
            a0, b0, a1, b1 = 0.42, 0.42, dw - 0.42, dh * 0.56
        elif kind == "phone":
            a0, b0, a1, b1 = 0.24, 0.24, dw - 0.24, dh - 0.24
        else:
            a0, b0, a1, b1 = dw * 0.2, dh * 0.3, dw * 0.8, dh * 0.6
        t = 0.32
        parts = [(0, 0, dw, b0), (0, b0, a0, b1 - b0), (a1, b0, dw - a1, b1 - b0), (0, b1, dw, dh - b1)]
        if P.stand:                                                           # far pieces first, lower ones before upper ones
            parts = [parts[3], parts[1], parts[2], parts[0]]
        for a, b, w_, h_ in parts:
            P.box(a, b, 0, w_, h_, t, c)
        for a, b, w_, h_ in ((0.02, b0 - 0.03, a0 - 0.03, b1 - b0 + 0.06), (a1 + 0.02, b0 - 0.03, dw - a1 - 0.04, b1 - b0 + 0.06)):       # hide the joints on the front
            P.face([(a, b), (a + w_, b), (a + w_, b + h_), (a, b + h_)], t, c if P.stand else mix(c, WHITE, 0.3), False)
        if kind == "console":
            y = dh * 0.74
            for a, b, w_, h_ in ((0.4, y - 0.23, 1.3, 0.5), (0.8, y - 0.63, 0.5, 1.3)):
                P.face([(a, b), (a + w_, b), (a + w_, b + h_), (a, b + h_)], t, ink, False)
            for a, b in ((dw - 0.65, y - 0.35), (dw - 1.3, y + 0.25)):
                P.disc(a, b, t, 0.36, ink, False)
            for q in range(4):
                P.line([(dw - 1.15 + 0.2 * q, dh - 0.55), (dw - 0.95 + 0.2 * q, dh - 0.25)], t, 3.6)
        elif kind == "cassette":
            for q, c_ in enumerate((two, acc, glow)):
                P.face([(0.3, dh * 0.66 + 0.16 * q), (dw - 0.3, dh * 0.66 + 0.16 * q), (dw - 0.3, dh * 0.66 + 0.16 * (q + 1)), (0.3, dh * 0.66 + 0.16 * (q + 1))], t, c_, False)
            P.face([(0.4, 0.3), (dw - 0.4, 0.3), (dw - 0.4, 0.85), (0.4, 0.85)], t, WHITE, lw=0.8)
            for q in range(2):
                P.line([(0.6, 0.48 + 0.2 * q), (dw - 0.6, 0.48 + 0.2 * q)], t, 1.4, mix(ink, WHITE, 0.5))
        else:
            P.tube(dw / 2, 0.12, t, 0.05, 0.02, ink)
    lens = lambda P: [P.box(0.3, 0.3, 0, 1.5, 1.7, 0.3, shell)] + [P.tube(0.68 + 0.72 * (q % 2), 0.7 + 0.45 * q, 0.3, 0.3, 0.16, dark, cap=mix(acc, ink, 0.2)) for q in range(3)]

    # ---------------- camera
    def sensor(P):
        P.box(0.5, 0.35, 0, dw - 1.0, dh - 0.7, 0.14, board)
        P.box(dw / 2 - 1.35, dh / 2 - 0.95, 0.14, 2.7, 1.9, 0.14, steel)
        for q, c in enumerate(("#FF4F6D", "#FFB52E", "#4CD07D", "#33B5E5", "#8A5CF0")):
            P.face([(dw / 2 - 1.15 + 0.46 * q, dh / 2 - 0.75), (dw / 2 - 0.69 + 0.46 * q, dh / 2 - 0.75), (dw / 2 - 0.69 + 0.46 * q, dh / 2 + 0.75), (dw / 2 - 1.15 + 0.46 * q, dh / 2 + 0.75)], 0.281, c, False)
        for a in (0.75, dw - 0.75):
            for b in (0.6, dh - 0.6):
                P.tube(a, b, 0.14, 0.09, 0.12, steel, cap=ink)

    def shutter(P):
        P.box(0.7, 0.3, 0, dw - 1.4, dh - 0.6, 0.14, steel)
        c0, c1, R = dw / 2, dh / 2, 1.35
        P.disc(c0, c1, 0.141, R, dark)
        for q in range(7):                                                    # the blades round the opening
            t = TAU * q / 7
            A = lambda e, u: (c0 + e * R * math.cos(t + u), c1 + e * R * math.sin(t + u))
            P.face([A(0.98, 0), A(0.98, 0.3), A(0.98, 0.6), A(0.98, TAU / 7), A(0.42, 1.25), A(0.42, 0.35)], 0.142, mix(dark, WHITE, 0.1 + 0.09 * (q % 3)), lw=0.7)
        P.disc(c0, c1, 0.143, R * 0.4, glow)

    def front(P):
        if not P.stand:
            P.box(0, 0, 0, dw, dh, 0.42, shell)
            P.box(0.35, -0.02, 0.42, 1.0, 0.5, 0.16, two)
        else:
            P.box(0, 0, 0, dw, dh, 0.42, shell)
            P.box(dw / 2 - 0.95, -0.55, 0.02, 1.9, 0.55, 0.36, mix(shell, ink, 0.12))
            P.box(0.45, -0.28, 0.06, 0.8, 0.28, 0.26, two)
        P.face([(0, dh * 0.3), (dw, dh * 0.3), (dw, dh * 0.86), (0, dh * 0.86)], 0.421, mix(ink, shell, 0.18), False)
        P.disc(dw / 2, dh * 0.55, 0.422, 1.5, steel)
        P.disc(dw / 2, dh * 0.55, 0.423, 1.22, ink)
        P.box(0.35, dh * 0.34, 0.42, 0.6, dh * 0.48, 0.2, mix(ink, shell, 0.3))
        P.box(dw - 1.35, 0.25, 0.42, 0.95, 0.5, 0.08, glow)
        P.disc(dw - 0.6, dh * 0.45, 0.43, 0.12, "#FF3B30")

    def ring(R, t, c, glass):
        def g(P):
            P.tube(dw / 2, dh * 0.55, 0, R, t, c, cap=dark if not glass else mix(glow, WHITE, 0.35))
            if glass:
                P.disc(dw / 2, dh * 0.55, t + 0.001, R * 0.78, mix(acc, WHITE, 0.45), lw=0.7)
                P.face([(dw / 2 - R * 0.5 * math.cos(z) , dh * 0.55 - R * 0.5 * math.sin(z)) for z in (0.3 + 0.9 * i / 12 for i in range(13))] + [(dw / 2 - R * 0.68 * math.cos(z), dh * 0.55 - R * 0.68 * math.sin(z)) for z in (1.2 - 0.9 * i / 12 for i in range(13))], t + 0.002, WHITE, False)
            else:
                P.disc(dw / 2, dh * 0.55, t + 0.001, R * 0.8, c, lw=0.8)
                P.disc(dw / 2, dh * 0.55, t + 0.002, R * 0.66, mix(acc, ink, 0.45))
                P.disc(dw / 2, dh * 0.55, t + 0.003, R * 0.4, ink)
                P.disc(dw / 2 - R * 0.22, dh * 0.55 - R * 0.24, t + 0.004, R * 0.13, WHITE, False)
        return g
    glass, barrel = ring(1.15, 0.2, steel, True), ring(1.35, 1.05, mix(ink, shell, 0.12), False)

    # ---------------- game cartridge
    def contacts(P):
        P.box(0.25, 0.3, 0, dw - 0.5, dh - 0.4, 0.14, board)
        for q in range(12):
            a = 0.5 + q * (dw - 1.0) / 12
            P.face([(a, dh - 0.75), (a + 0.2, dh - 0.75), (a + 0.2, dh - 0.14), (a, dh - 0.14)], 0.141, "#F0C04A", lw=0.5)
            P.line([(a + 0.1, dh - 0.75), (a + 0.1, dh - 1.3 - 0.3 * (q % 3)), (dw * (0.28 if q < 6 else 0.72), dh - 1.7 - 0.2 * (q % 3))], 0.142, 1.6, mix(board, WHITE, 0.42))
        for u, v, a, b in ((0.16, 0.16, 1.3, 1.0), (0.54, 0.16, 1.4, 1.0), (0.3, 0.46, 1.7, 0.75)):
            for q in range(6):
                P.line([(u * dw + a * (q + 0.5) / 6, v * dh - 0.1), (u * dw + a * (q + 0.5) / 6, v * dh + b + 0.1)], 0.142, 2.0, steel)
            P.box(u * dw, v * dh, 0.14, a, b, 0.2, dark)
            P.disc(u * dw + 0.15, v * dh + 0.15, 0.341, 0.05, WHITE, False)

    def shield(P):
        P.box(0.4, 0.4, 0, dw - 0.8, dh - 1.3, 0.12, steel)
        for i in range(6):
            for j in range(5):
                P.disc(0.85 + i * (dw - 1.7) / 5, 0.85 + j * (dh - 2.2) / 4, 0.121, 0.13, mix(steel, ink, 0.5), lw=0.6)

    def cart(P):
        P.box(0, 0, 0, dw, dh, 0.36, shell)
        for q in range(5):
            P.line([(0.12, 0.35 + 0.16 * q), (0.12 + 0.2, 0.35 + 0.16 * q)], 0.361, 3.2, mix(shell, ink, 0.4))
            P.line([(dw - 0.32, 0.35 + 0.16 * q), (dw - 0.12, 0.35 + 0.16 * q)], 0.361, 3.2, mix(shell, ink, 0.4))
        P.face([(0.4, 0.3), (dw - 0.4, 0.3), (dw - 0.4, dh * 0.72), (0.4, dh * 0.72)], 0.361, mix(shell, ink, 0.3), lw=0.8)
        P.face([(dw / 2 - 0.35, dh - 0.75), (dw / 2 + 0.35, dh - 0.75), (dw / 2, dh - 0.3)], 0.361, mix(shell, ink, 0.4), False)

    def label(P):
        a0, b0, a1, b1 = 0.4, 0.3, dw - 0.4, dh * 0.72
        P.box(a0, b0, 0, a1 - a0, b1 - b0, 0.08, WHITE)
        for q, c in enumerate(("#3A1C71", "#8A2F8F", "#E0487D", "#FF7A5C", "#FFB85C")):
            P.face([(a0 + 0.12, b0 + 0.12 + q * (b1 - b0 - 0.24) / 5), (a1 - 0.12, b0 + 0.12 + q * (b1 - b0 - 0.24) / 5), (a1 - 0.12, b1 - 0.12), (a0 + 0.12, b1 - 0.12)], 0.081 + 0.0005 * q, c, False)
        _face(P, dw / 2, (b0 + b1) / 2 - 0.15, 0.52, 0.09)

    # ---------------- keyboard synthesizer
    def keybed(P):
        P.box(0.3, 1.0, 0, dw - 0.6, dh - 1.3, 0.14, dark)
        n_, w_ = 15, (dw - 0.9) / 15
        for q in range(n_) if not P.stand else range(n_):
            P.box(0.45 + q * w_, 1.25, 0.14, w_ - 0.05, dh - 1.75, 0.22, "#FBF7EE")
        for q in range(n_ - 1):
            if q % 7 not in (2, 6):
                P.box(0.45 + (q + 0.7) * w_, 1.25, 0.36, w_ * 0.56, (dh - 1.75) * 0.58, 0.16, ink)

    def panel(P):
        t = 0.24
        P.box(0, 0, 0, dw, 1.25, t, shell)
        P.box(0, 1.25, 0, 0.3, dh - 1.25, t, shell)
        P.box(dw - 0.3, 1.25, 0, 0.3, dh - 1.25, t, shell)
        P.face([(0.35, 0.22), (2.1, 0.22), (2.1, 1.0), (0.35, 1.0)], t + 0.001, ink)
        P.line([(0.5 + 1.45 * i / 30, 0.61 + 0.22 * math.sin(i * 0.62)) for i in range(31)], t + 0.002, 3.4, glow)
        for q in range(6):
            a = 2.55 + q * 0.5
            P.tube(a, 0.42, t, 0.17, 0.2, (two, acc, glow)[q % 3])
            P.line([(a, 0.42), (a + 0.12 * math.cos(q * 1.3), 0.42 + 0.12 * math.sin(q * 1.3))], t + 0.202, 3.0)
            P.disc(a, 0.9, t + 0.001, 0.07, ("#FF3B30", WHITE)[q % 2], lw=0.7)
        for q in range(5):
            a = 5.75 + q * 0.42
            P.line([(a, 0.22), (a, 1.05)], t + 0.001, 4.0, ink)
            P.box(a - 0.13, 0.35 + 0.12 * ((q * 3) % 5), t, 0.26, 0.16, 0.14, (acc, two)[q % 2])

    # ---------------- sneaker, from thin slices
    OUT = [(1.5, 0.1), (2.2, 0.3), (2.72, 0.95), (2.86, 1.8), (2.7, 2.8), (2.42, 3.9), (2.38, 5.0), (2.42, 6.0), (2.1, 6.85), (1.5, 7.1), (0.9, 6.85), (0.6, 6.0), (0.56, 5.0), (0.42, 3.9), (0.22, 2.8), (0.2, 1.8), (0.4, 0.95), (0.85, 0.3)]

    def foot(e=0.0, toe=0.1):
        """The outline, e smaller all round; toe: where it begins."""
        P_ = smooth(OUT, True, 6)
        f_ = (7.1 - toe - e) / 7.0
        return [(1.5 + (a - 1.5) * (1 - e / 1.3) * (0.86 + 0.14 * f_), 7.1 - e - (7.1 - b) * (f_ - e / 7.0)) for a, b in P_]

    def outsole(P):
        P.slab(foot(), 0, 0.26, two)
        for q in range(13):
            b = 0.55 + q * 0.5
            x_ = [a for a, v in foot(0.2) if abs(v - b) < 0.2]
            if x_:
                m_, M_ = min(x_) + 0.12, max(x_) - 0.12
                P.line([(m_ + (M_ - m_) * i / 8, b + 0.13 * (-1) ** i) for i in range(9)], 0.262, 3.0, mix(two, ink, 0.45))

    def foam(P):
        P.slab(foot(-0.04), 0, 0.5, "#FBF7EE")
        P.slab(foot(0.42, 4.4), 0.5, 0.16, glow)
        for q in range(4):
            P.tube(1.12 + 0.76 * (q % 2), 1.5 + 0.8 * (q // 2), 0.5, 0.26, 0.16, acc)

    def insole(P):
        P.slab(foot(0.16), 0, 0.14, acc)
        _face(P, 1.5, 5.4, 0.36, 0.141)
        for q in range(3):
            P.line([(0.75 + 0.5 * q, 2.0 + 0.1 * (q % 2)), (1.0 + 0.4 * q, 3.9)], 0.142, 3.4, mix(acc, WHITE, 0.55))

    def upper(P):
        z = 0.0
        S = [(0.06, 0.12, shell), (0.1, 0.3, shell), (0.16, 0.8, mix(shell, WHITE, 0.25)), (0.2, 1.6, shell), (0.24, 2.4, mix(shell, WHITE, 0.25)), (0.27, 3.1, shell), (0.29, 3.6, two), (0.3, 3.9, shell)]
        for e, toe, c in S:
            P.slab(foot(e, toe), z, 0.2, c, lw=0.8)
            z += 0.2
        P.face(foot(0.62, 4.35), z + 0.001, mix(ink, shell, 0.15))
        P.face(foot(0.78, 4.7), z + 0.002, ink, False)

    def laces(P):
        for q in range(5):
            b, a = 1.7 + q * 0.55, 0.42
            P.line([(1.5 - a, b), (1.5 + a, b + 0.4)], 0.12 * q, 7.5, ink)
            P.line([(1.5 - a, b), (1.5 + a, b + 0.4)], 0.12 * q, 4.6, WHITE)
            P.line([(1.5 + a, b), (1.5 - a, b + 0.4)], 0.12 * q + 0.01, 7.5, ink)
            P.line([(1.5 + a, b), (1.5 - a, b + 0.4)], 0.12 * q + 0.01, 4.6, WHITE)

    # ---------------- engine
    bores = [dw * (0.14 + 0.24 * q) for q in range(4)]

    def sump(P):
        P.box(0, 0, 0, dw, dh, 0.75, dark)
        P.box(0.25, 0.25, 0.75, dw - 0.5, dh - 0.5, 0.02, mix(ink, dark, 0.3))
        for q in range(4):                                                    # the shaft with its cranks lies in the pan
            P.box(bores[q] - 0.12, dh / 2 - 0.55 + 0.25 * (q % 2), 0.72, 0.24, 0.9, 0.35, steel)
        P.box(0.1, dh / 2 - 0.13, 0.85, dw - 0.2, 0.26, 0.26, mix(steel, WHITE, 0.3))

    def block(P):
        P.box(0, 0, 0, dw, dh, 0.95, shell)
        for a in bores:
            P.disc(a, dh / 2, 0.951, 0.62, steel)
            P.disc(a, dh / 2, 0.952, 0.5, ink)
        for i in range(6):
            for b in (0.28, dh - 0.28):
                P.disc(0.3 + i * (dw - 0.6) / 5, b, 0.951, 0.11, ink, False)

    def pistons(P):
        for q, a in enumerate(bores):
            z = 0.32 * (q % 2)
            P.box(a - 0.13, dh / 2 - 0.13, z - 0.35, 0.26, 0.26, 0.4, steel)
            P.tube(a, dh / 2, z, 0.48, 0.55, mix(steel, WHITE, 0.35), cap=glow if q % 3 == 0 else mix(steel, WHITE, 0.5))
            P.disc(a, dh / 2, z + 0.551, 0.3, mix(steel, ink, 0.15), lw=0.7)

    def head(P):
        P.box(0, 0, 0, dw, dh, 0.42, steel)
        for q, a in enumerate(bores):
            for b in (dh * 0.28, dh * 0.72):
                P.tube(a, b, 0.42, 0.24, 0.1, dark)
                P.tube(a, b, 0.52, 0.17, 0.42, (two, acc)[b > dh / 2])
                P.tube(a, b, 0.94, 0.24, 0.08, steel)
            P.tube(a + dw * 0.12, dh / 2, 0.42, 0.13, 0.5, WHITE) if q < 3 else None

    def cover(P):
        P.box(0, 0.1, 0, dw, dh - 0.2, 0.55, two)
        for q in range(7):
            P.box(0.4 + q * (dw - 1.9) / 6, 0.45, 0.55, 0.28, dh - 0.9, 0.1, mix(two, WHITE, 0.3))
        P.tube(dw - 0.65, dh / 2, 0.55, 0.4, 0.24, ink, cap=acc)
    layers = {"camera": [back, circuit, sensor, shutter, front, glass, barrel], "cartridge": [back, contacts, shield, cart, label], "synth": [back, power, circuit, keybed, panel],
              "sneaker": [outsole, foam, insole, upper, laces], "engine": [sump, block, pistons, head, cover], "console": [back, power, circuit, screen, keys, frame], "phone": [back, power, circuit, lens, screen, frame], "cassette": [back, power, circuit, reels, frame]}[kind]
    m = len(layers)
    for q, f in enumerate(layers):
        if wide:
            P = _Plate(I, True, ox, oy + q * gap, 0.35, dh)
            box = (ox, oy + q * gap, 0.35, ox + dw, oy + q * gap + 0.65, 0.35 + dh)
            if f not in (keys, lens, glass, barrel, label):
                for a in (0.5, dw - 0.8):
                    I.abox(ox + a, oy + q * gap - 0.15, 0, 0.3, 0.9, 0.34, dark)
        else:
            P = _Plate(I, False, ox, oy, 0.4 + q * gap, dh)
            box = (ox, oy, 0.4 + q * gap, ox + dw, oy + dh, 0.4 + q * gap + 0.65)
        I.add(box, lambda f=f, P=P: f(P))
        # thin guide lines from corner to corner
        if q < m - 1:
            for a, b in ((0.1, 0.1), (dw - 0.1, 0.1), (dw - 0.1, dh - 0.1), (0.1, dh - 0.1)) if kind != "sneaker" else ((1.5, 0.15), (1.5, 7.05)) if q < 2 else ():
                e, g = P.p(a, b, 0.66), P.p(a, b, gap - 0.01)

                def guide(e=e, g=g):
                    for i in range(0, 9, 2):
                        I.line([tuple(e[z] + (g[z] - e[z]) * (i + t) / 9 for z in range(3)) for t in (0, 1)], 1.8, mix(ink, floor, 0.25))
                I.add(tuple(min(e[z], g[z]) - 0.01 for z in range(3)) + tuple(max(e[z], g[z]) + 0.01 for z in range(3)), guide)
    if wide:
        for q in range(m):
            y = oy + q * gap
            if q % 2 == 0 and layers[q] not in (keys, lens, glass, barrel, label, laces, pistons, upper, keybed, front):
                _ladder(I, ox + dw * (0.75 if q % 4 else 0.3), y + 0.66, 0, min(dh * 0.7, 2.6), two)
            _worker(I, rng, ox + dw + rng.uniform(0.35, 1.1), y + rng.uniform(0.2, 1.2), 0, 0.8, look)
            _worker(I, rng, ox + dw * rng.uniform(0.2, 0.8), y + gap * 0.66, 0, 0.8, look)
            if q % 2 and layers[q] not in (keys, lens, glass, barrel, label, laces, pistons, upper, keybed, front):
                _worker(I, rng, ox + dw * 0.8, y + 0.2, 0.35 + dh - (0.2 if layers[q] in (power,) else 0), 0.8, look, "point")
        _crane(I, 0.85, 0.7, dh + 1.2, oy + 4 * gap + 0.2 - 0.7, acc, dh * 0.72, dark) if False else None
        _desk(I, 0.5, d - 1.9, dark, steel, acc)
        for x, y, s in ((0.5, 0.7, 0.7), (w - 1.1, d - 1.2, 0.6), (0.6, d * 0.45, 0.6)):
            _crate(I, rng, x, y, 0, s, [two, acc, "#D9A066"])
        _crowd(I, rng, [(0.9, 2.6), (0.8, d * 0.62), (w - 0.9, 1.0), (3.0, d - 0.9), (4.4, d - 0.8), (2.0, d - 0.8), (0.9, d * 0.34)], look, 6)
        for x, y in ((w - 0.8, d * 0.45), (5.4 if w > 6.4 else 4.9, d - 0.8)):
            _cone(I, x, y, 0, "#FF7A2F")
    else:
        for q in range(m):
            if layers[q] not in (keys, lens, glass, barrel, label, laces, pistons, upper, keybed, front):
                z = 0.4 + q * gap + {back: 0.62, power: 0.12, circuit: 0.15, screen: 0.17, reels: 0.1, frame: 0.32, sensor: 0.14, shutter: 0.15, contacts: 0.15, shield: 0.12, cart: 0.36, panel: 0.24, outsole: 0.26, foam: 0.5, insole: 0.14, sump: 0.78, block: 0.95, head: 0.42, cover: 0.55}[layers[q]]
                if kind == "sneaker":
                    _worker(I, rng, ox + 1.9, oy + rng.uniform(2.6, 3.4), z, 0.72, look)
                    _worker(I, rng, ox + 1.5, oy + 6.5, z, 0.72, look)
                    continue
                _worker(I, rng, ox + dw - 0.35, oy + dh * rng.uniform(0.55, 0.85), z, 0.72, look)
                _worker(I, rng, ox + dw * rng.uniform(0.2, 0.6), oy + dh - 0.3, z, 0.72, look)
        _crowd(I, rng, [(0.8, 1.6), (0.8, 4.6), (0.9, d - 0.9), (3.0, d - 0.8), (4.6, d - 0.8), (w - 0.8, 2.0), (w - 0.8, 4.4), (w - 0.7, 6.4), (2.0, 0.8)], look, 7)
        _crate(I, rng, w - 1.2, d - 1.3, 0, 0.7, [two, acc, "#D9A066"])
        _crate(I, rng, 0.5, 0.6, 0, 0.6, [two, acc, "#D9A066"])
        for x, y in ((w - 0.7, 0.8), (1.6, d - 0.7)):
            _cone(I, x, y, 0, "#FF7A2F")
    I.flush()
    seal(doc, W, H)
    nm = {"console": "Handheld Game Console", "phone": "Smartphone", "cassette": "Cassette Tape", "camera": "Photo Camera", "cartridge": "Game Cartridge", "synth": "Synthesizer Keyboard", "sneaker": "Sneaker", "engine": "Car Engine"}[kind]
    title = f"Exploded View Of A Giant {nm}, {"Sole, Foam, Insole And Upper" if kind == "sneaker" else "Pistons, Block And Valves" if kind == "engine" else "Layers With Circuit Board"} Pulled Apart By Tiny Engineers, Isometric Technology Illustration"
    return doc, _out("exploded_gadget", f"Exploded {nm}", title, [f"Exploded View {nm}", "Isometric Device Layers", "Tiny Engineers Teardown"], f"A giant {nm.lower()} is pulled apart layer by layer and tiny engineers inspect every part.", [nm.lower(), "exploded view", "layers", "isometric", *(["circuit board", "electronics"] if kind not in ("sneaker", "engine") else ["shoe", "footwear", "design"] if kind == "sneaker" else ["motor", "mechanic", "automotive"]), "teardown", "engineering", "technology", "tiny people", "parts", "gadget"], [body, two, acc, board], bg)


STYLES = {"robot_giant": "Giant robot, chest open (isometric)", "robot_dog": "Giant robot dog in repair (isometric)", "machine_rooms": "Inside a giant machine (isometric)", "exploded_gadget": "Exploded gadget, layer by layer (isometric)"}
GENERATORS = {k: globals()[k] for k in STYLES}
