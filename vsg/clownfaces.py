"""Clown characters: each has a head, eyes, mouth, hair and hat of its own (own designs). They are drawn part by part
through put(region, colour, line), so every clown style (pop art, dither, melting, engraved ...) can print them.
Measures: the face is about 1.2 high round (0, 0)."""
import math

from .core import mix
from .geoart import AND, _clip, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart19 import _union
from .geoart5 import _off


class Face:
    """The tools of one clown: shapes in its own measures, turned with the head."""

    def __init__(self, k, x, y, s, tilt, col, put):
        self.k, self.x, self.y, self.s, self.a, self.put = k, x, y, s, tilt, put
        self.m = 1                                                             # -1: left and right swapped
        for n in ("hair", "hat", "red", "face", "ink", "a1", "a2"):
            setattr(self, n, col[n])
        self.skin = mix(col["face"], mix(col["red"], "#FFB070", 0.6), 0.34)
        few = col["face"].startswith("#0000")                                  # names of inks, not colours: a print with few inks
        self.stubble = self.a2 if few else mix(self.skin, self.ink, 0.42)
        if few:
            self.skin = self.face
        self.white = col["face"]                                               # exactly, for prints with few inks

    def poly(self, pts):
        return self.k.poly(_rot([(self.x + self.m * u * self.s, self.y + v * self.s) for u, v in pts], self.a, self.x, self.y))

    def ell(self, u, v, a, b=None, rot=0.0, n=64):
        b = a if b is None else b
        return self.poly(_rot([(u + a * math.cos(TAU * i / n), v + b * math.sin(TAU * i / n)) for i in range(n)], rot, u, v))

    def blob(self, half, n=12):
        """A shape that is the same left and right, from the points of its right half (top to bottom)."""
        L = [(-u, v) for u, v in half[::-1] if abs(u) > 1e-6]
        return self.poly(smooth(half + L, True, n))

    def line(self, pts, w, soft=True):
        pts = smooth(pts, False, 8) if soft and len(pts) > 2 else pts
        return pen(self.k, _rot([(self.x + self.m * u * self.s, self.y + v * self.s) for u, v in pts], self.a, self.x, self.y), w * self.s)

    def arc(self, u, v, w, h, wide):
        return self.line([(u - w + 2 * w * i / 14, v - h * math.sin(math.pi * i / 14)) for i in range(15)], wide, False)

    # ------------------------------------------------------------ parts
    def eye(self, u, v, a, b, look=(0.0, 0.0), iris=None, pupil=0.62, pie=False, lid=None, lidc=None, white=None):
        """lid: (height left, height right) of the edge of the upper lid, -1 open to 1 shut."""
        E = self.ell(u, v, a, b)
        self.put(E, white or WHITE, "keep")
        pu, pv, pa, pb = u + look[0] * a, v + look[1] * b, a * pupil, b * pupil
        if iris:
            self.put(_clip(self.ell(pu, pv, pa * 1.25, pb * 1.25), E, AND), iris, False)
            pa, pb = pa * 0.78, pb * 0.78
        if pie:
            t0 = -0.62
            self.put(_clip(self.poly([(pu, pv)] + [(pu + pa * math.cos(t), pv + pb * math.sin(t)) for t in (t0 + 0.38 + (TAU - 0.76) * i / 40 for i in range(41))]), E, AND), self.ink, False)
        else:
            self.put(_clip(self.ell(pu, pv, pa, pb), E, AND), self.ink, False)
            self.put(self.ell(pu - pa * 0.32, pv - pb * 0.38, pa * 0.34, pb * 0.3), WHITE, False)
            self.put(self.ell(pu + pa * 0.34, pv + pb * 0.4, pa * 0.15, pb * 0.13), WHITE, False)
        if lid:
            L = _clip(E, self.poly([(u - 2 * a, v - 3 * b), (u + 2 * a, v - 3 * b), (u + 2 * a, v + (1.5 * lid[1] - 0.5 * lid[0]) * b), (u - 2 * a, v + (1.5 * lid[0] - 0.5 * lid[1]) * b)]), AND)
            if L:
                self.put(L, lidc or self.a1, "keep")

    def mouth(self, w, y, sag, deep, lip=0.045, teeth="row", tongue=True, skew=0.0, lipc=None):
        """An open smile: corners up at (+-w, y); sag: how far the upper lip hangs, deep: how far the lower."""
        N = 36
        f = lambda t, d, p=1.0: (1 - t * t) ** p * d
        sk = lambda t: -skew * t
        T = [i / (N / 2) - 1 for i in range(N + 1)]
        ring = lambda W, a, b, o: [(W * t, y + f(t, a) - o + sk(t)) for t in T] + [(W * t, y + f(t, b, 0.72) + o * 0.4 + sk(t)) for t in T[::-1]]
        self.put(self.poly(ring(w + lip * 1.5, sag - lip * 0.6, deep + lip * 1.5, lip * 0.35)), lipc or self.red)
        M = self.poly(ring(w, sag, deep, 0.0))
        self.put(M, self.ink, "keep")
        if tongue:
            self.put(_clip(self.ell(0.02, y + deep * 1.02, w * 0.52, deep * 0.36), M, AND), mix(self.red, "#FF9FB0", 0.55), False)
        if teeth in ("row", "full", "gap"):
            h = (deep - sag) * (0.4 if teeth != "full" else 0.98)
            B = _clip(self.poly([(w * 0.93 * t, y - 0.1 + sk(t)) for t in T] + [(w * 0.93 * t, y + f(t, sag + h) + sk(t)) for t in T[::-1]]), M, AND)
            self.put(B, WHITE, False)
            n = 7 if teeth != "gap" else 4
            for i in range(1, n):
                u = w * 0.93 * (2 * i / n - 1)
                g = _clip(self.line([(u, y - 0.1), (u * 0.94, y + deep + 0.1)], 0.011 if (teeth != "gap" or i != 2) else 0.05, False), B, AND)
                if g:
                    self.put(g, self.ink, False)
            if teeth == "full":
                g = _clip(self.line([(w * t, y + f(t, (sag + deep) / 2) + sk(t)) for t in T], 0.012, False), B, AND)
                self.put(g, self.ink, False)
        elif teeth == "sharp":
            n = 9
            for z, q in ((1, sag), (-1, deep)):
                for i in range(n):
                    a, b = 2 * i / n - 1, 2 * (i + 1) / n - 1
                    c = (a + b) / 2
                    e = lambda t: y + f(t, q, 1.0 if z > 0 else 0.72) + sk(t)
                    tip = e(c) + z * (deep - sag) * 0.62 * (1 - c * c) ** 0.5
                    G = _clip(self.poly([(a * w, e(a) - z * 0.02), (c * w, tip), (b * w, e(b) - z * 0.02)]), M, AND)
                    if G:
                        self.put(G, "#FFF6D8", False)
        elif teeth == "buck":
            for z in (-1, 1):
                self.put(self.poly(smooth([(z * 0.004, y + sag - 0.02), (z * 0.1, y + sag - 0.03), (z * 0.098, y + sag + 0.13), (z * 0.01, y + sag + 0.135)], True, 6)), WHITE, "keep")

    def dimples(self, w, y, r=0.075):
        for z in (-1, 1):
            self.put(self.line([(z * (w + 0.035), y - r * 0.75), (z * (w + 0.075), y - 0.01), (z * (w + 0.035), y + r * 0.6)], 0.022), self.ink, False)

    def nose(self, u, v, a, b=None):
        b = a if b is None else b
        self.put(self.ell(u, v, a, b), self.red)
        self.put(self.ell(u - a * 0.36, v - b * 0.42, a * 0.25, b * 0.16, -0.6), WHITE, False)

    def ears(self, u, v, c=None):
        for z in (-1, 1):
            self.put(self.ell(z * u, v, 0.085, 0.12), c or self.skin)
            self.put(self.line([(z * (u + 0.02), v - 0.05), (z * (u + 0.045), v), (z * (u + 0.01), v + 0.045)], 0.018), self.ink, False)

    def cloud(self, L, c, marks=True):
        """Hair from round tufts on both sides: [(x, y, r)] of the right side."""
        for z in (-1, 1):
            self.put(_union([q for u, v, r in L for q in self.ell(z * u, v, r)]), c)
            if marks:
                for u, v, r in L[::2]:
                    self.put(self.line([(z * (u + r * 0.55 * math.cos(t)), v + r * 0.55 * math.sin(t)) for t in (0.2 + 2.2 * i / 8 for i in range(9))], 0.022, False), self.ink, False)

    def neck(self, c=None):
        self.put(self.poly([(-0.2, 0.35), (0.2, 0.35), (0.24, 0.85), (-0.24, 0.85)]), c or self.skin)

    def ruff(self, y=0.66, R=0.74, n=11, neck=None):
        self.neck(neck)
        for r, c, yy in ((R, self.a1, y + 0.05), (R * 0.76, WHITE, y)):
            for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
                t = math.pi * (0.02 + 0.96 * i / (n - 1))
                u, v = r * math.cos(t), yy + r * 0.36 * math.sin(t)
                self.put(self.ell(u, v, r * 0.2, r * 0.25, (t - math.pi / 2) * 0.7), c if i % 2 or c == WHITE else self.a2)

    def bow(self, y=0.74, c=None):
        for z in (-1, 1):
            B = self.poly(smooth([(0, y), (z * 0.22, y - 0.15), (z * 0.45, y - 0.17), (z * 0.48, y + 0.01), (z * 0.43, y + 0.19), (z * 0.2, y + 0.13)], True, 10))
            self.put(B, c or self.hat)
            for u, v in ((0.2, -0.05), (0.33, 0.06), (0.36, -0.09), (0.24, 0.07)):
                self.put(self.ell(z * u, y + v, 0.028), WHITE, False)
        self.put(self.ell(0, y, 0.085, 0.1), self.a1)

    def shoulders(self, c):
        self.put(self.poly(smooth([(-0.2, 0.42), (0.2, 0.42), (0.62, 0.82), (0.8, 1.3), (-0.8, 1.3), (-0.62, 0.82)], True, 10)), c)


# ---------------------------------------------------------------- the characters
def auguste(f):
    """The classic: flesh-coloured face, white round eyes and mouth, a bald crown and a hat far too small."""
    f.ears(0.51, 0.03)
    f.put(f.blob([(0, -0.6), (0.3, -0.54), (0.47, -0.32), (0.48, -0.05), (0.53, 0.2), (0.42, 0.47), (0.18, 0.6), (0, 0.62)]), f.skin)
    f.put(_union([q for z in (-1, 1) for q in f.ell(z * 0.18, -0.17, 0.2, 0.25, z * 0.12)]), f.white, False)
    f.put(f.blob([(0, 0.1), (0.24, 0.1), (0.45, 0.14), (0.47, 0.32), (0.32, 0.5), (0, 0.565)]), f.white)
    for z in (-1, 1):
        f.eye(z * 0.165, -0.13, 0.125, 0.165, (-z * 0.14, 0.12), pupil=0.66)
        f.put(f.arc(z * 0.2, -0.4, 0.1, 0.06, 0.045), f.ink, False)
    f.mouth(0.33, 0.24, 0.07, 0.25)
    f.dimples(0.38, 0.21)
    f.nose(0, 0.08, 0.145)


def sweetie(f):
    """Huge shining eyes, heart cheeks, a cloud of curls and a flower."""
    f.put(f.blob([(0, -0.5), (0.3, -0.44), (0.49, -0.15), (0.52, 0.14), (0.38, 0.42), (0.15, 0.56), (0, 0.58)]), f.white)
    for z, c in ((-1, f.a1), (1, f.a2)):
        f.put(f.ell(z * 0.215, -0.09, 0.19, 0.25, z * 0.08), c, False)
        for j in range(3):
            t = -math.pi / 2 + z * (0.55 + 0.38 * j)
            f.put(f.line([(z * 0.21 + 0.14 * math.cos(t), -0.05 + 0.19 * math.sin(t)), (z * 0.21 + 0.215 * math.cos(t), -0.05 + 0.27 * math.sin(t))], 0.026, False), f.ink, False)
        f.eye(z * 0.21, -0.05, 0.142, 0.185, (-z * 0.1, 0.06), iris=mix(c, f.ink, 0.35), pupil=0.68)
        f.put(f.arc(z * 0.23, -0.385, 0.08, 0.04, 0.03), f.ink, False)
        x, y = z * 0.36, 0.23
        f.put(f.poly([(x + 0.0056 * 16 * math.sin(t) ** 3, y - 0.0056 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 50 for i in range(50))]), mix(f.red, WHITE, 0.4), False)
    f.mouth(0.17, 0.29, 0.03, 0.17, 0.03, teeth=None)
    f.nose(0, 0.15, 0.09)


def rascal(f):
    """Up to something: a crest of hair, a star round one eye, one brow up and a crooked smile."""
    f.ears(0.46, 0.03, f.white)
    f.put(f.blob([(0, -0.54), (0.28, -0.5), (0.44, -0.27), (0.46, 0.0), (0.5, 0.2), (0.38, 0.45), (0.16, 0.6), (0, 0.62)]), f.white)
    f.put(f.poly(_rot([(-0.19 + (0.31 if i % 2 == 0 else 0.17) * math.sin(i * math.pi / 5), -0.12 - (0.31 if i % 2 == 0 else 0.17) * math.cos(i * math.pi / 5)) for i in range(10)], -0.12, -0.19, -0.12)), f.a1, False)
    f.put(f.ell(0.2, -0.13, 0.18, 0.2), f.a2, False)
    f.eye(-0.185, -0.11, 0.125, 0.14, (0.3, 0.05), pupil=0.58)
    f.eye(0.195, -0.11, 0.125, 0.14, (0.3, 0.1), pupil=0.58, lid=(-0.05, -0.3), lidc=mix(f.a2, f.ink, 0.25))
    f.put(f.line([(-0.33, -0.36), (-0.2, -0.455), (-0.06, -0.41)], 0.05), f.ink, False)
    f.put(f.line([(0.06, -0.25), (0.2, -0.315), (0.34, -0.3)], 0.05), f.ink, False)
    f.mouth(0.3, 0.26, 0.09, 0.24, 0.035, teeth="row", tongue=False, skew=0.075)
    f.put(f.line([(0.335, 0.1), (0.395, 0.165), (0.37, 0.25)], 0.024), f.ink, False)
    f.put(f.ell(-0.33, 0.17, 0.075, 0.06), mix(f.red, WHITE, 0.45), False)
    f.nose(0, 0.07, 0.125)


def tramp(f):
    """The sad one: heavy lids, a stubble muzzle, a tear and a battered hat."""
    f.ears(0.45, 0.08)
    f.put(f.blob([(0, -0.6), (0.28, -0.54), (0.4, -0.28), (0.41, 0.0), (0.47, 0.24), (0.42, 0.5), (0.2, 0.64), (0, 0.66)]), f.skin)
    f.put(f.blob([(0, 0.08), (0.22, 0.09), (0.42, 0.16), (0.44, 0.36), (0.34, 0.54), (0.14, 0.625), (0, 0.635)]), f.stubble, False)
    f.put(f.blob([(0, 0.24), (0.17, 0.25), (0.31, 0.34), (0.32, 0.47), (0.18, 0.525), (0, 0.52)]), f.white, False)
    for z in (-1, 1):
        f.put(f.ell(z * 0.18, -0.15, 0.165, 0.2), f.white, False)
        f.eye(z * 0.175, -0.12, 0.115, 0.135, (0.0, 0.3), lid=(-0.25, 0.3) if z > 0 else (0.3, -0.25), lidc=mix(f.a2, f.white, 0.35))
        f.put(f.line([(z * 0.07, -0.46), (z * 0.17, -0.42), (z * 0.29, -0.31)], 0.045), f.ink, False)
        f.put(f.line([(z * 0.11, 0.045), (z * 0.18, 0.06), (z * 0.24, 0.035)], 0.016), f.ink, False)
    f.put(f.line([(-0.19, 0.44), (-0.1, 0.365), (0, 0.345), (0.1, 0.365), (0.19, 0.44)], 0.05), f.red, False)
    f.put(f.line([(-0.07, 0.465), (0, 0.45), (0.07, 0.465)], 0.02), f.ink, False)
    f.nose(0, 0.09, 0.135, 0.125)
    f.put(f.poly([(0.27 + 0.05 * math.sin(t) * math.sin(t / 2) ** 1.4, 0.13 - 0.085 * math.cos(t)) for t in (TAU * i / 40 for i in range(40))]), "#5CC8F5")


def wicked(f):
    """The scary one: slit eyes under angry lids, a mouth full of points, hair like horns."""
    f.put(f.blob([(0, -0.56), (0.28, -0.52), (0.44, -0.28), (0.46, 0.0), (0.45, 0.2), (0.3, 0.47), (0.12, 0.64), (0, 0.69)]), f.white)
    for z, c in ((-1, f.a1), (1, f.a1)):
        f.put(f.poly([(z * 0.2, -0.47), (z * 0.36, -0.13), (z * 0.215, 0.2), (z * 0.065, -0.11)]), c, False)
        f.eye(z * 0.2, -0.13, 0.13, 0.115, (-z * 0.12, 0.12), pupil=0.4, white="#FFE45C", lid=(-0.95, 0.12) if z < 0 else (0.12, -0.95), lidc=c)
        f.put(f.poly(smooth([(z * 0.06, -0.2), (z * 0.2, -0.33), (z * 0.4, -0.42), (z * 0.24, -0.27)], True, 8)), f.ink, False)
    f.mouth(0.4, 0.17, 0.12, 0.38, 0.032, teeth="sharp", tongue=False)
    f.nose(0, 0.09, 0.1)


def goof(f):
    """The daft one: odd eyes, two big teeth, the tongue out and a propeller."""
    f.ears(0.4, 0.1)
    f.put(f.blob([(0, -0.6), (0.25, -0.55), (0.37, -0.32), (0.36, -0.05), (0.42, 0.2), (0.45, 0.46), (0.28, 0.68), (0, 0.73)]), f.skin)
    f.put(f.blob([(0, 0.1), (0.22, 0.12), (0.4, 0.2), (0.41, 0.45), (0.26, 0.64), (0, 0.685)]), f.white, False)
    f.eye(-0.15, -0.19, 0.165, 0.2, (0.42, 0.12), pupil=0.42)
    f.eye(0.165, -0.15, 0.12, 0.145, (-0.42, -0.1), pupil=0.46)
    f.put(f.line([(-0.29, -0.43), (-0.17, -0.5), (-0.04, -0.45)], 0.045), f.hair, False)
    f.put(f.line([(0.08, -0.37), (0.18, -0.41), (0.29, -0.35)], 0.045), f.hair, False)
    f.mouth(0.31, 0.27, 0.06, 0.29, 0.035, teeth="buck", tongue=False, skew=0.03)
    f.put(f.poly(smooth([(0.04, 0.44), (0.25, 0.42), (0.285, 0.62), (0.2, 0.74), (0.09, 0.66)], True, 10)), mix(f.red, "#FF9FB0", 0.55))
    f.put(f.line([(0.15, 0.47), (0.18, 0.62)], 0.018, False), f.ink, False)
    f.nose(0, 0.08, 0.13, 0.12)
    for z in (-1, 1):
        for u, v in ((0.3, 0.12), (0.36, 0.17), (0.29, 0.2)):
            f.put(f.ell(z * u, v, 0.014), mix(f.skin, f.ink, 0.5), False)


def pierrot(f):
    """The dreamer: a white mask, a black cap, half-closed lids, one tear and a small red mouth."""
    f.put(f.blob([(0, -0.43), (0.11, -0.4), (0.32, -0.46), (0.43, -0.2), (0.43, 0.08), (0.33, 0.38), (0.13, 0.57), (0, 0.6)]), f.white)
    for z in (-1, 1):
        u = z * 0.195
        f.put(f.poly([(u, -0.4), (u + 0.05, -0.12), (u, 0.23), (u - 0.05, -0.12)]), f.a1 if z < 0 else f.a2, False)
        f.eye(u, -0.07, 0.13, 0.12, (0.0, 0.25), iris=mix(f.a2, f.ink, 0.2), pupil=0.6, lid=(0.02, 0.02), lidc=mix(f.a1 if z < 0 else f.a2, f.white, 0.25))
        f.put(f.line([(u - 0.14, -0.045), (u, -0.075), (u + 0.14, -0.045)], 0.03), f.ink, False)
        for j in range(3):
            f.put(f.line([(u + z * (0.135 - 0.035 * j), -0.05 - 0.005 * j), (u + z * (0.21 - 0.04 * j), -0.09 - 0.028 * j)], 0.018, False), f.ink, False)
        f.put(f.line([(z * 0.1, -0.29), (z * 0.2, -0.345), (z * 0.32, -0.28)], 0.022), f.ink, False)
        f.put(f.ell(z * 0.29, 0.2, 0.075, 0.06), mix(f.red, WHITE, 0.55), False)
    f.put(f.poly([(-0.2 + 0.042 * math.sin(t) * math.sin(t / 2) ** 1.4, 0.16 - 0.08 * math.cos(t)) for t in (TAU * i / 40 for i in range(40))]), f.ink, False)
    f.put(f.poly(smooth([(-0.12, 0.36), (-0.05, 0.315), (0, 0.335), (0.05, 0.315), (0.12, 0.36), (0.06, 0.43), (0, 0.445), (-0.06, 0.43)], True, 8)), f.red)
    f.put(f.line([(-0.1, 0.362), (0, 0.375), (0.1, 0.362)], 0.014), f.ink, False)
    f.nose(0, 0.19, 0.06)


def laugher(f):
    """Laughs until it cries: shut eyes, a huge mouth, a wig like a cloud."""
    f.put(f.blob([(0, -0.47), (0.28, -0.42), (0.42, -0.2), (0.46, 0.05), (0.52, 0.24), (0.42, 0.52), (0.18, 0.67), (0, 0.69)]), f.skin)
    f.put(f.blob([(0, 0.06), (0.24, 0.06), (0.46, 0.1), (0.475, 0.32), (0.34, 0.57), (0, 0.65)]), f.white, False)
    for z, c in ((-1, f.a1), (1, f.a2)):
        f.put(f.ell(z * 0.2, -0.16, 0.165, 0.17), f.white, False)
        f.put(f.poly([(z * 0.2 + 0.15 * math.cos(t), -0.2 + 0.15 * math.sin(t)) for t in (math.pi + math.pi * i / 24 for i in range(25))]), c, False)
        f.put(f.line([(z * 0.2 - 0.135, -0.085), (z * 0.2 - 0.075, -0.175), (z * 0.2, -0.205), (z * 0.2 + 0.075, -0.175), (z * 0.2 + 0.135, -0.085)], 0.05), f.ink, False)
        f.put(f.poly([(z * (0.39 + 0.1 * q) + 0.05 * math.sin(t) * math.sin(t / 2) ** 1.4 * 1.1, -0.06 - 0.075 * math.cos(t)) for q in (0,) for t in (TAU * i / 40 for i in range(40))]), "#5CC8F5", "keep")
    f.mouth(0.36, 0.15, 0.06, 0.44, 0.038, teeth="row")
    f.dimples(0.4, 0.13)
    f.nose(0, 0.045, 0.13, 0.115)

def jester(f):
    """Two halves: a light and a coloured side, one eye of each, a knowing smile."""
    f.ears(0.46, 0.04, f.white)
    H = f.blob([(0, -0.56), (0.28, -0.51), (0.45, -0.27), (0.47, 0.02), (0.45, 0.24), (0.31, 0.48), (0.13, 0.62), (0, 0.66)])
    f.put(H, f.white)
    f.put(_clip(H, f.poly([(0, -0.8), (0.7, -0.8), (0.7, 0.9), (0, 0.9)]), AND), f.a1, False)
    f.put(f.line([(0, -0.55), (0, 0.65)], 0.016, False), f.ink, False)
    for z, c in ((-1, f.a1), (1, f.white)):
        f.put(f.poly([(z * 0.21, -0.45), (z * 0.355, -0.1), (z * 0.21, 0.24), (z * 0.065, -0.1)]), c, False)
        f.eye(z * 0.21, -0.1, 0.12, 0.13, (0.25, 0.05), pupil=0.58, lid=(-0.45, -0.3), lidc=f.a2)
        f.put(f.line([(z * 0.08, -0.33), (z * 0.21, -0.4), (z * 0.36, -0.3)], 0.034), f.ink, False)
    f.mouth(0.3, 0.29, 0.1, 0.23, 0.032, teeth="row", tongue=False)
    f.dimples(0.34, 0.26)
    f.nose(0, 0.12, 0.095)


def diva(f):
    """The star of the show: long lashes, blue lids, a beauty spot and full lips."""
    f.put(f.blob([(0, -0.52), (0.29, -0.47), (0.45, -0.2), (0.45, 0.1), (0.35, 0.38), (0.14, 0.58), (0, 0.61)]), f.white)
    for z in (-1, 1):
        u = z * 0.205
        f.put(f.poly(smooth([(u - z * 0.17, -0.06), (u - z * 0.06, -0.31), (u + z * 0.14, -0.35), (u + z * 0.225, -0.17), (u + z * 0.13, 0.03)], True, 8)), f.a1, False)
        f.eye(u, -0.075, 0.135, 0.135, (-z * 0.08, 0.08), iris=mix(f.a2, f.ink, 0.25), pupil=0.66, lid=(-0.42, -0.42), lidc=mix(f.a1, f.white, 0.35))
        for j in range(4):
            t = -0.15 - 0.42 * j
            f.put(f.line([(u + z * 0.13 * math.cos(t), -0.085 + 0.125 * math.sin(t)), (u + z * (0.235 - 0.012 * j) * math.cos(t - 0.12), -0.085 + (0.245 - 0.012 * j) * math.sin(t - 0.12))], 0.026, False), f.ink, False)
        f.put(f.line([(z * 0.07, -0.34), (z * 0.2, -0.43), (z * 0.37, -0.35)], 0.024), f.ink, False)
        f.put(f.ell(z * 0.31, 0.18, 0.085, 0.055, -z * 0.4), mix(f.red, WHITE, 0.5), False)
        f.put(f.ell(z * 0.465, 0.2, 0.05, 0.06), f.a2)
    f.put(f.poly(smooth([(-0.2, 0.33), (-0.08, 0.27), (0, 0.3), (0.08, 0.27), (0.2, 0.33), (0.1, 0.46), (0, 0.485), (-0.1, 0.46)], True, 10)), f.red)
    f.put(f.poly(smooth([(-0.13, 0.345), (0, 0.352), (0.13, 0.345), (0.06, 0.385), (0, 0.392), (-0.06, 0.385)], True, 8)), WHITE, "keep")
    f.put(f.ell(0.245, 0.29, 0.018), f.ink, False)
    f.nose(0, 0.15, 0.08)


def startled(f):
    """Just saw something: tiny pupils in huge eyes, brows on the run, a round mouth."""
    f.ears(0.45, 0.06)
    f.put(f.blob([(0, -0.62), (0.26, -0.57), (0.42, -0.33), (0.43, 0.0), (0.45, 0.26), (0.36, 0.54), (0.16, 0.68), (0, 0.7)]), f.skin)
    f.put(f.blob([(0, 0.14), (0.18, 0.15), (0.31, 0.3), (0.31, 0.5), (0.18, 0.63), (0, 0.655)]), f.white, False)
    for z, r in ((-1, 0.18), (1, 0.165)):
        f.put(f.ell(z * 0.19, -0.14, r + 0.035, r + 0.06), f.a1 if z < 0 else f.a2, False)
        f.eye(z * 0.185, -0.14, r - 0.005, r + 0.025, (0.0, 0.0), pupil=0.26)
        f.put(f.line([(z * 0.1, -0.44), (z * 0.2, -0.5), (z * 0.31, -0.455)], 0.042), f.hair, False)
    f.put(f.ell(0, 0.42, 0.155, 0.185), f.red)
    M = f.ell(0, 0.425, 0.1, 0.13)
    f.put(M, f.ink, "keep")
    f.put(_clip(f.ell(0, 0.55, 0.09, 0.06), M, AND), mix(f.red, "#FF9FB0", 0.55), False)
    f.nose(0, 0.12, 0.115)
    f.put(f.poly([(0.375 + 0.045 * math.sin(t) * math.sin(t / 2) ** 1.4, -0.36 - 0.08 * math.cos(t)) for t in (TAU * i / 40 for i in range(40))]), "#5CC8F5", "keep")


def ringmaster(f):
    """Runs the circus: a curled moustache, an eyeglass and a raised brow."""
    f.ears(0.47, 0.04)
    f.put(f.blob([(0, -0.58), (0.29, -0.53), (0.44, -0.28), (0.45, 0.0), (0.49, 0.22), (0.39, 0.49), (0.17, 0.62), (0, 0.64)]), f.skin)
    for z in (-1, 1):
        f.put(f.ell(z * 0.185, -0.13, 0.165, 0.185), f.white, False)
        f.put(f.ell(z * 0.35, 0.13, 0.085, 0.07), mix(f.red, WHITE, 0.45), False)
    f.eye(-0.18, -0.12, 0.115, 0.14, (0.2, 0.05), pupil=0.62)
    f.eye(0.185, -0.12, 0.115, 0.14, (-0.2, 0.05), pupil=0.62, lid=(-0.4, -0.4), lidc=mix(f.skin, f.red, 0.25))
    f.put(f.line([(0.185 + 0.165 * math.cos(t), -0.12 + 0.175 * math.sin(t)) for t in (TAU * i / 40 for i in range(41))], 0.03, False), "#FFCB2E", False)
    f.put(f.line([(0.335, -0.03), (0.4, 0.15), (0.39, 0.36), (0.44, 0.55)], 0.014), "#FFCB2E", False)
    f.put(f.line([(-0.32, -0.36), (-0.19, -0.44), (-0.06, -0.38)], 0.05), f.hair, False)
    f.put(f.line([(0.07, -0.33), (0.2, -0.385), (0.33, -0.34)], 0.05), f.hair, False)
    f.mouth(0.2, 0.36, 0.05, 0.17, 0.03, teeth="row", tongue=False)
    M = []
    for z in (-1, 1):
        L = smooth([(z * 0.0, 0.225), (z * 0.14, 0.235), (z * 0.29, 0.31), (z * 0.42, 0.285), (z * 0.47, 0.16), (z * 0.39, 0.11), (z * 0.345, 0.17)], False, 8)
        for i in range(len(L) - 1):
            t = i / (len(L) - 1)
            M += pen(f.k, _rot([(f.x + f.m * u * f.s, f.y + v * f.s) for u, v in L[i:i + 2]], f.a, f.x, f.y), f.s * (0.028 + 0.115 * math.sin(math.pi * min(1, t * 1.05 + 0.18)) ** 1.5 * (1 - t) ** 0.35))
    f.put(_union(M), f.hair)
    f.nose(0, 0.1, 0.13)


def ragdoll(f):
    """Sewn together: a button for one eye, stitches for a mouth, a patch."""
    f.put(f.blob([(0, -0.55), (0.3, -0.5), (0.48, -0.24), (0.5, 0.06), (0.43, 0.34), (0.2, 0.55), (0, 0.59)]), f.white)
    f.put(f.poly([(0.16, -0.47), (0.38, -0.37), (0.31, -0.19), (0.1, -0.29)]) and _clip(f.poly([(0.2, 0.1), (0.42, 0.06), (0.44, 0.28), (0.22, 0.31)]), f.poly([(0, 0), (0.6, 0), (0.6, 0.5), (0, 0.5)]), AND), mix(f.a1, f.white, 0.2))
    for (u, v), (p, q) in (((0.2, 0.15), (-0.035, 0.0)), ((0.215, 0.25), (-0.035, 0.0)), ((0.28, 0.085), (0, -0.035)), ((0.36, 0.07), (0, -0.035)), ((0.43, 0.13), (0.035, 0.0)), ((0.44, 0.22), (0.035, 0.0)), ((0.27, 0.305), (0, 0.035)), ((0.37, 0.29), (0, 0.035))):
        f.put(f.line([(u - p, v - q), (u + p, v + q)], 0.016, False), f.ink, False)
    f.put(f.ell(-0.2, -0.1, 0.2, 0.22), f.a2, False)
    f.eye(-0.2, -0.09, 0.14, 0.165, (0.12, 0.05), pupil=0.62)
    f.put(f.ell(0.205, -0.1, 0.135), f.a1)
    f.put(f.line([(0.205 + 0.098 * math.cos(t), -0.1 + 0.098 * math.sin(t)) for t in (TAU * i / 40 for i in range(41))], 0.014, False), f.ink, False)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        f.put(f.ell(0.205 + 0.034 * a, -0.1 + 0.034 * b, 0.019), f.ink, False)
    for z in (-1, 1):
        f.put(f.line([(0.171, -0.1 - 0.034 * z), (0.239, -0.1 + 0.034 * z)], 0.013, False), f.white, False)
    f.put(f.line([(-0.33, -0.35), (-0.2, -0.4), (-0.08, -0.35)], 0.034), f.ink, False)
    f.put(f.ell(-0.33, 0.17, 0.08, 0.065), mix(f.red, WHITE, 0.4), False)
    S = [(-0.3 + 0.6 * i / 24, 0.28 + 0.15 * math.sin(math.pi * i / 24)) for i in range(25)]
    f.put(f.line(S, 0.05, False), f.red, False)
    f.put(f.line(S, 0.018, False), f.ink, False)
    for i in range(1, 24, 3):
        u, v = S[i]
        a = 0.15 * math.pi / 0.6 * math.cos(math.pi * i / 24)
        f.put(f.line([(u + 0.045 * math.sin(a), v - 0.045 * math.cos(a)), (u - 0.045 * math.sin(a), v + 0.045 * math.cos(a))], 0.018, False), f.ink, False)
    f.nose(0, 0.13, 0.095)


def grump(f):
    """Has had enough: a heavy brow, narrow eyes and clenched teeth."""
    f.ears(0.49, 0.08)
    f.put(f.blob([(0, -0.54), (0.32, -0.5), (0.46, -0.28), (0.46, 0.0), (0.54, 0.22), (0.47, 0.48), (0.22, 0.61), (0, 0.63)]), f.skin)
    f.put(f.blob([(0, 0.14), (0.24, 0.13), (0.44, 0.2), (0.48, 0.35), (0.36, 0.52), (0, 0.575)]), f.white, False)
    for z, c in ((-1, f.a1), (1, f.a2)):
        f.put(f.ell(z * 0.19, -0.1, 0.175, 0.17), f.white, False)
        f.put(f.line([(z * 0.08, 0.05), (z * 0.19, 0.085), (z * 0.3, 0.04)], 0.018), f.ink, False)
        f.eye(z * 0.185, -0.08, 0.125, 0.12, (-z * 0.15, 0.2), pupil=0.5, lid=(-0.45, 0.35) if z < 0 else (0.35, -0.45), lidc=mix(c, f.skin, 0.25))
        f.put(f.poly(smooth([(z * 0.03, -0.14), (z * 0.07, -0.235), (z * 0.24, -0.34), (z * 0.4, -0.335), (z * 0.37, -0.25), (z * 0.2, -0.2)], True, 8)), f.hair)
        f.put(f.line([(z * 0.03, -0.3), (z * 0.045, -0.4)], 0.018, False), f.ink, False)
    M = f.poly(smooth([(-0.27, 0.42), (-0.24, 0.32), (0, 0.27), (0.24, 0.32), (0.27, 0.42), (0.22, 0.47), (0, 0.42), (-0.22, 0.47)], True, 10))
    f.put(_off(M, 0.032 * f.s * f.k.U), f.red)
    f.put(M, WHITE, "keep")
    for i in range(1, 8):
        u = -0.27 + 0.54 * i / 8
        g = _clip(f.line([(u, 0.2), (u, 0.55)], 0.012, False), M, AND)
        f.put(g, f.ink, False)
    f.put(_clip(f.line([(-0.29, 0.415), (-0.15, 0.37), (0, 0.345), (0.15, 0.37), (0.29, 0.415)], 0.012), M, AND), f.ink, False)
    f.nose(0, 0.12, 0.145, 0.125)


# ---------------------------------------------------------------- hair, hats, collars: they go with every face
def h_tufts(f):
    f.cloud([(0.55, -0.12, 0.2), (0.7, 0.08, 0.19), (0.54, 0.24, 0.16), (0.74, -0.18, 0.16), (0.6, -0.32, 0.16)], f.hair)


def h_puffs(f):
    f.cloud([(0.46, -0.3, 0.15), (0.57, -0.16, 0.15), (0.5, -0.02, 0.13)], f.hair, False)


def h_curls(f):
    R = [(0.62 * math.cos(t), -0.12 - 0.5 * math.sin(t), 0.2) for t in (-0.75 + (math.pi / 2 + 0.75) * i / 6 for i in range(7))]
    f.put(_union([q for z in (-1, 1) for u, v, r in R for q in f.ell(z * u, v, r)] + f.ell(0, -0.2, 0.56, 0.5)), f.hair)
    for z in (-1, 1):
        for u, v, r in R[:-1:2]:
            f.put(f.line([(z * (u + r * (0.62 - 0.05 * i) * math.cos(0.5 * i)), v + r * (0.62 - 0.05 * i) * math.sin(0.5 * i)) for i in range(11)], 0.02, False), f.ink, False)


def h_wig(f):
    R = [(0.6 * math.cos(t), -0.16 - 0.46 * math.sin(t), 0.21) for t in (-0.5 + (math.pi / 2 + 0.5) * i / 5 for i in range(6))]
    f.put(_union([q for z in (-1, 1) for u, v, r in R for q in f.ell(z * u, v, r)] + f.ell(0, -0.2, 0.55, 0.45)), f.hair)
    for z in (-1, 1):
        for u, v, r in R:
            f.put(f.line([(z * (u + r * 0.5 * math.cos(t)), v + r * 0.5 * math.sin(t)) for t in (-1.4 + 2.2 * i / 8 for i in range(9))], 0.022, False), f.ink, False)


def h_crest(f):
    for i, (t, L) in enumerate(((-0.95, 0.4), (0.95, 0.4), (-0.6, 0.5), (0.6, 0.5), (-0.28, 0.58), (0.28, 0.58), (0.0, 0.64))):
        u, v = 0.3 * math.sin(t), -0.38 - 0.1 * math.cos(t)
        c, z = math.cos(t), math.sin(t)
        P = lambda a, b: (u + a * c + b * z, v + a * z - b * c)
        f.put(f.poly(smooth([P(-0.12, 0), P(-0.1, L * 0.45), P(0.03, L), P(0.12, L * 0.4), P(0.12, 0)], True, 8)), f.hair if i % 4 < 2 else f.a2)


def h_locks(f):
    for z in (-1, 1):
        f.put(_union([q for u, v, r, h in ((0.5, 0.08, 0.13, 0.2), (0.57, 0.2, 0.12, 0.17), (0.47, -0.1, 0.12, 0.17)) for q in f.ell(z * u, v, r, h, -z * 0.5)]), f.hair)


def h_horns(f):
    for z in (-1, 1):
        for a, b, L, c in ((-0.12, 0.12, 0.44, f.a2), (0.32, 0.12, 0.6, f.hair), (0.8, 0.13, 0.66, f.hair)):
            u, v = 0.33 * math.cos(a), -0.12 - 0.4 * math.sin(a)
            A, B, x, y, t = [], [], u, v, a
            for i in range(21):
                w = b * (1 - i / 20) ** 0.7
                A.append((z * (x + math.sin(t) * w), y + math.cos(t) * w))
                B.append((z * (x - math.sin(t) * w), y - math.cos(t) * w))
                x, y, t = x + L / 20 * math.cos(t), y - L / 20 * math.sin(t), t + 0.05
            f.put(f.poly(A + B[::-1]), c)


def h_tails(f):
    """Two bunches with ribbons, and a rounded fringe."""
    f.put(f.ell(0, -0.2, 0.52, 0.44), f.hair)
    for z in (-1, 1):
        f.put(f.poly(smooth([(z * 0.5, -0.3), (z * 0.72, -0.52), (z * 0.98, -0.4), (z * 1.0, -0.05), (z * 0.88, 0.22), (z * 0.78, -0.02), (z * 0.62, -0.12)], True, 10)), f.hair)
        f.put(f.line([(z * 0.66, -0.3), (z * 0.82, -0.28), (z * 0.88, -0.05)], 0.022), f.ink, False)
        f.put(f.ell(z * 0.53, -0.25, 0.075, 0.12, z * 0.5), f.a2)


def h_cap(f):
    f.put(f.blob([(0, -0.66), (0.33, -0.58), (0.52, -0.28), (0.52, 0.06), (0.42, 0.28), (0, 0.3)]), f.ink)


def t_none(f):
    pass


def t_bowler(f):
    G = lambda pts: f.poly(_rot(pts, 0.2, 0, -0.55))
    f.put(G([(0.0 + 0.19 * math.cos(t), -0.66 + 0.24 * math.sin(t)) for t in (math.pi + math.pi * i / 30 for i in range(31))]), f.hat)
    f.put(G([(-0.19, -0.655), (-0.188, -0.73), (0.188, -0.73), (0.19, -0.655)]), f.a1)
    f.put(G([(0.31 * math.cos(t), -0.64 + 0.05 * math.sin(t)) for t in (TAU * i / 50 for i in range(50))]), f.hat)


def t_flower(f):
    for j in range(6):
        t = TAU * j / 6 + 0.3
        f.put(f.ell(0.3 + 0.115 * math.cos(t), -0.5 + 0.115 * math.sin(t), 0.075), WHITE if j % 2 else f.a2)
    f.put(f.ell(0.3, -0.5, 0.07), "#FFCB2E")


def t_felt(f):
    G = lambda pts: f.poly(_rot(pts, -0.1, 0, -0.5))
    f.put(G([(-0.29, -0.56), (-0.31, -0.86), (-0.16, -0.95), (0.0, -0.88), (0.17, -0.97), (0.3, -0.86), (0.28, -0.56)]), f.hat)
    f.put(G([(-0.294, -0.56), (-0.3, -0.665), (0.29, -0.665), (0.284, -0.56)]), f.ink)
    f.put(G(smooth([(-0.52, -0.6), (-0.3, -0.57), (0, -0.55), (0.3, -0.57), (0.52, -0.62), (0.4, -0.48), (0, -0.44), (-0.4, -0.47)], True, 8)), f.hat)
    f.put(G([(0.06, -0.86), (0.2, -0.88), (0.21, -0.74), (0.07, -0.73)]), f.a1)


def t_propeller(f):
    for j, c in enumerate((f.hat, f.a1, f.a2, f.hat)):
        t0, t1 = math.pi + math.pi * j / 4, math.pi + math.pi * (j + 1) / 4
        f.put(f.poly([(0, -0.47)] + [(0.33 * math.cos(t0 + (t1 - t0) * i / 12), -0.47 + 0.31 * math.sin(t0 + (t1 - t0) * i / 12)) for i in range(13)]), c)
    f.put(f.line([(0, -0.78), (0, -0.89)], 0.03, False), f.ink, False)
    for z in (-1, 1):
        f.put(f.ell(z * 0.125, -0.9 - z * 0.02, 0.125, 0.04, -0.15), f.red, "keep")
    f.put(f.ell(0, -0.9, 0.035), f.a1)


def t_pom(f):
    f.put(f.ell(0, -0.7, 0.1), f.red)


def t_cone(f):
    C = f.poly([(-0.21, -0.5), (0.09, -1.02), (0.24, -0.47), (0.12, -0.445), (0.0, -0.44), (-0.1, -0.455)])
    f.put(C, f.hat)
    for v in (-0.6, -0.78):
        B = _clip(f.line([(-0.4, v), (0.45, v - 0.08)], 0.065, False), _off(C, -0.012 * f.s * f.k.U), AND)
        if B:
            f.put(B, f.a1, False)
    f.put(f.ell(0.09, -1.03, 0.075), f.a2)


def t_top(f):
    G = lambda pts: f.poly(_rot(pts, -0.16, 0, -0.5))
    f.put(G([(-0.19, -0.54), (-0.225, -0.97), (0.225, -0.97), (0.19, -0.54)]), f.hat)
    f.put(G([(-0.191, -0.545), (-0.2, -0.655), (0.2, -0.655), (0.191, -0.545)]), f.a1)
    f.put(G([(0.37 * math.cos(t), -0.53 + 0.055 * math.sin(t)) for t in (TAU * i / 50 for i in range(50))]), f.hat)


def h_jester(f):
    """A cap with three horns and bells, half in one colour and half in the other."""
    for z, c in ((-1, f.hat), (1, f.a2)):
        f.put(f.poly(smooth([(z * 0.02, -0.62), (z * 0.4, -0.66), (z * 0.78, -0.5), (z * 0.92, -0.12), (z * 0.72, -0.22), (z * 0.52, -0.16), (z * 0.44, 0.05), (z * 0.3, -0.3), (z * 0.02, -0.4)], True, 10)), c)
        f.put(f.ell(z * 0.93, -0.08, 0.075), "#FFCB2E")
        f.put(f.line([(z * 0.93 - 0.045, -0.07), (z * 0.93 + 0.045, -0.07)], 0.014, False), f.ink, False)
    f.put(f.poly(smooth([(-0.2, -0.5), (-0.14, -0.82), (0.0, -1.0), (0.16, -1.02), (0.12, -0.86), (0.2, -0.5)], True, 10)), f.a1)
    f.put(f.ell(0.18, -1.05, 0.075), "#FFCB2E")


def h_beehive(f):
    """Piled up high, with a ribbon."""
    f.put(f.blob([(0, -1.06), (0.2, -1.02), (0.31, -0.84), (0.4, -0.72), (0.43, -0.56), (0.55, -0.4), (0.56, 0.0), (0.45, 0.24), (0, 0.2)]), f.hair)
    for y, w in ((-0.86, 0.29), (-0.7, 0.38), (-0.54, 0.42)):
        f.put(f.line([(-w, y), (-w * 0.5, y + 0.055), (0, y + 0.07), (w * 0.5, y + 0.055), (w, y)], 0.022), f.ink, False)


def h_shock(f):
    """Stands on end."""
    n = 13
    for lay, c in ((1, f.a2), (0, f.hair)):
        P = []
        for i in range(2 * n + 1):
            t = -0.18 + (math.pi + 0.36) * i / (2 * n)
            r = (0.86 - 0.12 * lay + 0.1 * math.sin(i * 2.3)) if i % 2 else 0.5
            t += (0.1 if lay else 0.0)
            P.append((-r * math.cos(t) * 1.02, -0.14 - r * math.sin(t) * 0.98))
        f.put(f.poly(P + [(0.3, 0.1), (-0.3, 0.1)]), c)


def h_sides(f):
    """Combed flat, with a parting and side whiskers."""
    f.put(f.blob([(0, -0.64), (0.3, -0.6), (0.49, -0.36), (0.51, 0.0), (0.45, 0.16), (0.36, 0.0), (0, 0.0)]), f.hair)


def h_yarn(f):
    """Loops of wool."""
    for z in (-1, 1):
        for j, (u, v) in enumerate(((0.3, -0.5), (0.44, -0.36), (0.53, -0.18), (0.57, 0.02), (0.55, 0.22), (0.5, 0.4))):
            f.put(f.ell(z * u, v, 0.2, 0.1, z * (-1.1 + 0.3 * j)), f.hair if j % 2 else mix(f.hair, WHITE, 0.25))
            f.put(f.line([(z * (u - 0.07), v), (z * (u + 0.07), v + 0.01 * j)], 0.018, False), f.ink, False)
    for j in range(5):
        f.put(f.ell(-0.24 + 0.12 * j, -0.55 - 0.03 * (2 - abs(j - 2)), 0.075, 0.17, -0.5 + 0.25 * j), f.hair if j % 2 else mix(f.hair, WHITE, 0.25))


def t_crown(f):
    f.put(f.poly([(-0.26, -0.48), (-0.32, -0.8), (-0.17, -0.66), (0, -0.9), (0.17, -0.66), (0.32, -0.8), (0.26, -0.48), (0.13, -0.44), (0, -0.43), (-0.13, -0.44)]), "#FFCB2E")
    for u, v, c in ((-0.32, -0.82, f.a1), (0, -0.92, f.a2), (0.32, -0.82, f.a1), (-0.15, -0.55, f.red), (0, -0.53, f.a1), (0.15, -0.55, f.red)):
        f.put(f.ell(u, v, 0.045 if v < -0.7 else 0.032), c)


def t_ribbon(f):
    for z in (-1, 1):
        f.put(f.poly(smooth([(0.02, -0.6), (0.02 + z * 0.13, -0.72), (0.02 + z * 0.25, -0.7), (0.02 + z * 0.25, -0.5), (0.02 + z * 0.13, -0.5)], True, 8)), f.a1)
    f.put(f.ell(0.02, -0.605, 0.055), f.a2)


def t_star(f):
    """A star on a spring."""
    f.put(f.line([(0.0, -0.52), (0.07, -0.6), (-0.05, -0.66), (0.07, -0.73), (-0.03, -0.79), (0.03, -0.86)], 0.024), f.ink, False)
    f.put(f.poly([(0.03 + (0.17 if i % 2 == 0 else 0.08) * math.sin(i * math.pi / 5), -0.98 - (0.17 if i % 2 == 0 else 0.08) * math.cos(i * math.pi / 5)) for i in range(10)]), "#FFCB2E")


def c_ruff(f):
    f.ruff(0.64, 0.75, 11, f.under)


def c_bow(f):
    f.shoulders(f.a1)
    f.neck(f.under)


def c_points(f):
    """A collar of points with bells."""
    f.shoulders(f.hat)
    f.neck(f.under)
    n = 7
    for z, (R, c) in enumerate(((0.8, f.a1), (0.62, WHITE))):
        e = [(R * (-1 + 2 * i / (2 * n)), 0.66 + (0.32 - 0.09 * z if i % 2 else 0.1) + 0.12 * math.sin(math.pi * i / (2 * n))) for i in range(2 * n + 1)]
        f.put(f.poly([(-0.24, 0.56)] + e + [(0.24, 0.56)]), c)
        if not z:
            for u, v in e[1::2]:
                f.put(f.ell(u, v + 0.02, 0.04), f.a2)


FACES = {"auguste": auguste, "sweetie": sweetie, "rascal": rascal, "tramp": tramp, "wicked": wicked, "goof": goof, "pierrot": pierrot, "laugher": laugher,
         "jester": jester, "diva": diva, "startled": startled, "ringmaster": ringmaster, "ragdoll": ragdoll, "grump": grump}
HAIR = {"tufts": h_tufts, "puffs": h_puffs, "curls": h_curls, "wig": h_wig, "crest": h_crest, "locks": h_locks, "horns": h_horns, "tails": h_tails, "cap": h_cap, "jester": h_jester, "beehive": h_beehive, "shock": h_shock, "sides": h_sides, "yarn": h_yarn}
HATS = {"none": t_none, "bowler": t_bowler, "flower": t_flower, "felt": t_felt, "propeller": t_propeller, "cone": t_cone, "top": t_top, "pom": t_pom, "crown": t_crown, "ribbon": t_ribbon, "star": t_star}
COLLARS = {"ruff": c_ruff, "bow": c_bow, "zigzag": c_points, "both": c_ruff}
# what each came with; a face keeps it about every other time
OWN = {"auguste": ("tufts", "bowler", "ruff"), "sweetie": ("curls", "flower", "bow"), "rascal": ("crest", "none", "bow"), "tramp": ("locks", "felt", "bow"), "wicked": ("horns", "none", "ruff"),
       "goof": ("puffs", "propeller", "bow"), "pierrot": ("cap", "pom", "ruff"), "laugher": ("wig", "none", "bow"), "jester": ("jester", "none", "zigzag"), "diva": ("beehive", "ribbon", "ruff"), "startled": ("shock", "none", "bow"),
       "ringmaster": ("sides", "top", "bow"), "ragdoll": ("yarn", "none", "ruff"), "grump": ("tufts", "star", "ruff")}
MORE = {"auguste": ("puffs", "wig", "tails", "locks"), "sweetie": ("tails", "wig", "tufts"), "rascal": ("tufts", "horns", "wig"), "tramp": ("tufts", "puffs"), "wicked": ("crest", "tufts", "wig"),
        "goof": ("tufts", "locks", "crest"), "pierrot": ("cap",), "laugher": ("tufts", "curls", "tails", "crest", "shock"), "jester": ("jester", "crest"), "diva": ("curls", "tails", "wig"), "startled": ("puffs", "crest", "tufts"),
        "ringmaster": ("puffs", "tufts"), "ragdoll": ("tails", "yarn", "curls"), "grump": ("puffs", "locks", "wig")}


def spec(rng, face=None):
    """The parts of one clown (face: a certain character)."""
    face = face or rng.choice(list(FACES))
    hair, hat, collar = OWN[face]
    if rng.random() < 0.6:
        hair = rng.choice(MORE[face])
        hat = "none" if hair in ("crest", "horns", "jester", "shock") else "ribbon" if hair == "beehive" else "pom" if hair == "cap" else rng.choice(["none", "bowler", "flower", "felt", "propeller", "cone", "cone", "top", "crown", "star"])
        if hat == "none" and hair in ("tufts", "puffs", "locks"):
            hat = rng.choice(["bowler", "cone", "top", "flower"])
        collar = rng.choice(["ruff", "bow", "zigzag"])
    return {"character": face, "hair": hair, "hat": hat, "collar": collar, "tilt": rng.choice([0, 0, -0.07, 0.07]), "flip": rng.random() < 0.5}


def draw(S, k, x, y, s, col, put):
    f = Face(k, x, y, s, S["tilt"], col, lambda P, c, line=True: put(P, c, line) if P else None)
    f.m = -1 if S["flip"] else 1
    f.under = f.skin if S["character"] in ("auguste", "tramp", "goof", "laugher", "startled", "ringmaster", "grump") else f.white
    COLLARS[S["collar"]](f)
    HAIR[S["hair"]](f)
    FACES[S["character"]](f)
    HATS[S["hat"]](f)
    if S["collar"] == "bow":
        f.bow(0.78, f.a2)
