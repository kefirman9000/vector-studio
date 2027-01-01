"""Skulls for the dark glitter graphics: one seen from the front, worn like an old stencil, with its bones crossed; and one from the side whose jaw moves."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import gifkit as K

_soft = lambda P, n=5: K._curve(P, n)
#        the right half of the face; the left one is its mirror, a little off
HALF = [(0.0, -1.0), (0.26, -0.985), (0.47, -0.90), (0.63, -0.74), (0.71, -0.52), (0.715, -0.30), (0.67, -0.12), (0.61, 0.00), (0.635, 0.07), (0.735, 0.10), (0.79, 0.17), (0.765, 0.28), (0.67, 0.375), (0.55, 0.405), (0.475, 0.44), (0.435, 0.53), (0.43, 0.68), (0.385, 0.755),
        (0.20, 0.79), (0.0, 0.80)]
EYE = [(0.145, -0.04), (0.20, -0.135), (0.34, -0.185), (0.49, -0.15), (0.575, -0.04), (0.565, 0.10), (0.47, 0.205), (0.33, 0.235), (0.205, 0.175), (0.15, 0.08)]
NOSE = [(0.0, 0.17), (0.055, 0.20), (0.105, 0.33), (0.135, 0.435), (0.085, 0.475), (0.03, 0.445), (0.0, 0.475)]
CRANIUM = [(0.565, -0.30), (0.535, -0.52), (0.42, -0.74), (0.20, -0.915), (-0.10, -0.985), (-0.42, -0.935), (-0.70, -0.76), (-0.87, -0.49), (-0.895, -0.20), (-0.80, 0.03), (-0.64, 0.155), (-0.46, 0.185), (-0.375, 0.25), (-0.33, 0.37), (-0.25, 0.36), (-0.205, 0.235), (-0.10, 0.165), (0.08, 0.165),
           (0.215, 0.215), (0.27, 0.31), (0.255, 0.43), (0.33, 0.50), (0.33, 0.585), (0.72, 0.575), (0.745, 0.43), (0.69, 0.325), (0.77, 0.275), (0.70, 0.13), (0.62, -0.01), (0.665, -0.075), (0.645, -0.19)]
JAW = [(-0.265, 0.155), (-0.20, 0.10), (-0.09, 0.14), (-0.05, 0.28), (0.015, 0.30), (0.055, 0.215), (0.11, 0.28), (0.125, 0.47), (0.20, 0.635), (0.33, 0.68), (0.33, 0.60), (0.70, 0.60), (0.71, 0.72), (0.765, 0.85), (0.72, 0.975), (0.58, 1.01), (0.30, 0.955), (0.02, 0.885), (-0.155, 0.74), (-0.225, 0.47)]
HINGE = (-0.17, 0.19)


def _line(P, r=0.012):
    return K._band(P, r)


def _bone(x, y, long, r, a):
    """A long bone: a shaft that is thinnest in its middle, two knobs at each end."""
    P = []
    for s in (1, -1):
        P += [(s * long * 0.55, -s * r * 0.62), (s * long * 0.80, -s * r * 0.80), (s * long * 0.90, -s * r * 1.75), (s * long * 1.04, -s * r * 1.85), (s * long * 1.11, -s * r * 0.95), (s * long * 1.05, -s * r * 0.05), (s * long * 1.12, s * r * 0.85), (s * long * 1.03, s * r * 1.75), (s * long * 0.89, s * r * 1.55),
              (s * long * 0.79, s * r * 0.75), (s * long * 0.50, s * r * 0.60)]
    c, s = math.cos(a), math.sin(a)
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in _soft(P, 6)]


def worn(o, M, much=1.0, seed=None):
    """What time has left of a stencil: specks, patches and scratches are gone."""
    h, w = M.shape
    r = random.Random(seed if seed is not None else int(o.s.integers(1 << 30)))
    g = np.random.default_rng(r.randrange(1 << 30))
    n = lambda k: np.asarray(Image.fromarray(g.random((max(2, h // k + 2), max(2, w // k + 2))).astype(np.float32)).resize((w, h), Image.BICUBIC))
    a, b, c = n(max(8, int(26 * o.size))), n(max(3, int(5 * o.size))), g.random((h, w))
    gone = (0.50 * a + 0.34 * b + 0.16 * c) > 0.72 - 0.05 * much
    edge = M & ~(~K.grow(~M, max(1, int(3 * o.size))))
    gone |= edge & (0.4 * b + 0.6 * c > 0.70)
    im = Image.new("1", (w, h))
    d = ImageDraw.Draw(im)
    ys, xs = np.nonzero(M)
    if len(ys):
        t = ys.max() - ys.min() + 1
        for _ in range(int(26 * much)):
            i = r.randrange(len(ys))
            x, y, q, l = xs[i], ys[i], r.choice([0.5, 0.6, -0.9, 2.2, 1.3]) + r.gauss(0, 0.25), t * r.uniform(0.03, 0.20)
            P = [(x, y)]
            for _k in range(3):
                q += r.gauss(0, 0.22)
                P.append((P[-1][0] + math.cos(q) * l / 3, P[-1][1] + math.sin(q) * l / 3))
            d.line(P, fill=1, width=r.choice([1, 1, 1, 2]) if o.size >= 1 else 1)
    return M & ~gone & ~(np.asarray(im) & (c > 0.18))


def front(o, x, y, r, bones=True, turn=0.0, wear=1.0, seed=5, ragged=0.0):
    """A skull from the front. -> (the white of it, all that it covers)"""
    q = random.Random(seed)
    c, s = math.cos(turn) * r, math.sin(turn) * r
    at = lambda P: [(x + u * c - v * s, y + u * s + v * c) for u, v in P]
    off = lambda P, k=0.012: [(u + q.gauss(0, k), v + q.gauss(0, k)) for u, v in P]
    m = lambda R: K.mask(o.w, o.h, [at(p) for p in R], False)
    head = m([_soft(off(HALF + [(-u, v) for u, v in HALF[1:-1][::-1]]), 5)])
    big = r * o.size > 0 and r > 26
    eyes = m([_soft(off(EYE, 0.014 if big else 0), 5), _soft(off([(-u, v) for u, v in EYE], 0.014 if big else 0), 5)])
    nose = m([NOSE + [(-u, v) for u, v in NOSE[::-1]]])
    gaps = []
    for i, u in enumerate((-0.345, -0.25, -0.15, -0.05, 0.055, 0.15, 0.245, 0.34)):
        gaps.append(_line([(u, 0.625 + q.uniform(-0.02, 0.02)), (u * 1.03, 0.83)], 0.011 if big else 0.02))
    for u in (-0.30, -0.10, 0.20):                                            # chipped
        gaps.append([(u - 0.05, 0.84), (u - 0.02, 0.765 + q.uniform(-0.01, 0.02)), (u + 0.02, 0.775), (u + 0.05, 0.84)])
    hollow = m([[(s_ * 0.44, 0.47), (s_ * 0.40, 0.56), (s_ * 0.405, 0.68), (s_ * 0.46, 0.62)] for s_ in (1, -1)])
    W = head & ~eyes & ~nose & ~m(gaps) & ~hollow
    if big:                                                                   # seams of the bone
        W &= ~m([_line([(0.30, -0.60), (0.24, -0.47), (0.30, -0.38), (0.23, -0.27)], 0.012), _line([(-0.13, 0.50), (-0.24, 0.46), (-0.33, 0.50)], 0.012), _line([(0.13, 0.50), (0.24, 0.455), (0.34, 0.49)], 0.012), _line([(-0.62, -0.30), (-0.55, -0.20), (-0.56, -0.08)], 0.011)])
    A = head
    if bones:
        B1, B2 = m([_bone(0, 1.14, 0.86, 0.098, 0.34)]), m([_bone(0, 1.14, 0.86, 0.098, math.pi - 0.34)])
        gap = K.grow(head, max(1, 0.045 * r))
        b2 = B2 & ~gap & ~K.grow(B1, max(1, 0.03 * r))
        W = W | (B1 & ~gap) | b2
        A = A | B1 | B2
    return worn(o, W, wear, seed) if wear and big else W, A


def side(o, x, y, r, open_=0.0, turn=0.0, flip=False):
    """A skull from the side, its mouth open that far (an angle). -> [(mask, colour)] in the order of painting, and all of it"""
    f = -1 if flip else 1
    c, s = math.cos(turn) * r, math.sin(turn) * r
    at = lambda P: [(x + f * (u * c - v * s), y + u * s + v * c) for u, v in P]
    co, si = math.cos(open_), math.sin(open_)
    jaw = lambda P: [(HINGE[0] + (u - HINGE[0]) * co - (v - HINGE[1]) * si, HINGE[1] + (u - HINGE[0]) * si + (v - HINGE[1]) * co) for u, v in P]
    m = lambda R: K.mask(o.w, o.h, [at(p) for p in R], False)
    k = max(1, 0.030 * r)
    J, C = m([jaw(_soft(JAW, 5))]), m([_soft(CRANIUM, 5)])
    thin = max(0.012, 0.9 / r)
    out = [(K.grow(J, k), "#000000"), (J, "#FFFFFF"), (J & ~np.roll(J, -max(1, int(0.05 * r)), 0), "#B9BCC8")]
    teeth = [_line([(u, 0.60), (u, 0.675)], thin) for u in (0.39, 0.45, 0.51, 0.57, 0.63, 0.68)] + [_line([(0.33, 0.685), (0.70, 0.685)], thin)]
    out += [(m([jaw(p) for p in teeth]) & J, "#000000"), (K.grow(C, k), "#000000"), (C, "#FFFFFF"), (C & ~np.roll(C, -max(1, int(0.05 * r)), 0) & (o.Y < y + 0.2 * r), "#B9BCC8")]
    eye = _soft([(0.405, -0.20), (0.50, -0.225), (0.555, -0.14), (0.545, 0.03), (0.47, 0.115), (0.39, 0.06), (0.37, -0.08)], 5)
    nose = [(0.605, 0.045), (0.70, 0.165), (0.735, 0.27), (0.655, 0.295), (0.60, 0.20)]
    lines = [_line([(0.33, -0.44), (0.375, -0.30), (0.335, -0.14), (0.24, -0.03)], thin), _line(_soft([(-0.29, 0.10), (0.0, 0.055), (0.24, 0.065), (0.345, 0.14), (0.24, 0.075), (0.0, 0.065)], 4), thin * 0.8), _line([(-0.60, -0.62), (-0.50, -0.50), (-0.53, -0.38), (-0.44, -0.28)], thin * 0.8),
             _line([(0.335, 0.515), (0.73, 0.505)], thin)] + [_line([(u, 0.51), (u, 0.585)], thin) for u in (0.39, 0.45, 0.515, 0.58, 0.64, 0.69)]
    out += [(m([eye, nose]) & C, "#000000"), (m(lines) & C, "#000000")]
    return out, K.grow(J, k) | K.grow(C, k)
