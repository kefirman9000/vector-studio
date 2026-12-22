"""More giant things on the table, taken apart by tiny people, and two kinds of lettering art (own designs):
  frog_lab, clown_lab, teddy_lab, octopus_lab - big soft creatures with something odd inside
  ufo_teardown - a flying saucer lifted off its engine
  clay_noodles - glossy rolls of coloured clay that twist into letters and loops
  glyph_wall   - rows of invented signs in one thick line with spots of colour"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen
from .geoart16 import _colors
from .geoart17 import ALL
from .geoart19 import LABS, SHOP, SKINS, _backdrop, _cable, _cone, _crane, _crate, _gear, _grid_floor, _ladder, _lamp, _stage, _union, _worker
from .geoart20 import _merge
from .geoart21 import _start
from .geoart5 import _off
from .retro3d import seal


def _pie_eye(I, x, y, z, r, look=0.7, lid=None):
    """A big old cartoon eye that looks up from a face lying on its back (the top of the head points to -x)."""
    I.face(I.ring((x, y, z), r, "z", 48, r * 0.68), "#FFFFFF", lw=1.6)
    u, v = x + 0.14 * r, y + 0.12 * r * math.cos(look)
    g = -2.3
    I.face([(u, v, z)] + [(u + 0.66 * r * math.cos(t), v + 0.44 * r * math.sin(t), z) for t in (g + 0.36 + (TAU - 0.72) * i / 40 for i in range(41))], I.ink, False)
    if lid:
        I.face([(x + r * math.cos(t), y + 0.68 * r * math.sin(t), z) for t in (math.pi / 2 + 0.25 + (math.pi - 0.5) * i / 24 for i in range(25))], lid, lw=1.6)


def _inside(I, rng, bx, by, z, r, skin, lining, kind, cs, pins=True):
    """An opening in a belly with flaps folded back; kind: what is in there."""
    k, ink, s = I.k, I.ink, I.s
    ring = lambda q, wob=0.045: [(bx + q * 1.15 * math.cos(t) * (1 + wob * math.sin(5 * t)), by + q * math.sin(t) * (1 + wob * math.sin(5 * t + 1)), z) for t in (TAU * i / 100 for i in range(100))]
    for q in range(8):
        a, b = TAU * (q + 0.08) / 8, TAU * (q + 0.92) / 8
        f = lambda t, e, dz: (bx + e * 1.15 * math.cos(t), by + e * math.sin(t), z + dz)
        I.face([f(a + (b - a) * j / 8, 0.92 * r, 0) for j in range(9)] + [f((a + b) / 2 + (b - a) * 0.3 * (0.5 - j / 6), 1.36 * r, 0.1) for j in range(7)], lining if q % 2 else mix(lining, WHITE, 0.3))
    H_ = k.poly([I.p(*q) for q in ring(r)])
    k.put(_off(H_, I.lw * k.U), ink)
    dark = mix(skin, ink, 0.72)
    k.put(H_, dark)
    keep, k.clip = k.clip, _clip(H_, k.clip, AND)
    u0, v0 = I.p(bx, by, z)
    k.put(k.ell(u0, v0 + 0.16 * s * r, 1.42 * r * s, 0.8 * r * s), mix(skin, ink, 0.55))
    R = r * s
    lw = I.lw
    o = lambda P, c, w=1.0: P and (k.put(_off(P, lw * w * k.U / 2, pc.JT_ROUND), ink), k.put(P, c))
    pt = lambda a, d: (u0 + 1.25 * R * d * math.cos(a), v0 + 0.72 * R * d * math.sin(a))
    if kind == "clock":
        for a, d, e, c in ((2.6, 0.62, 0.5, cs[0]), (0.2, 0.6, 0.55, cs[1]), (4.6, 0.55, 0.42, cs[2]), (1.4, 0.55, 0.42, cs[3])):
            x, y = pt(a, d)
            n = max(9, int(e * 26))
            for dy, col in ((0.09, mix(c, ink, 0.4)), (0.0, c)):
                T = [(x + (e if i % 4 in (0, 1) else e * 0.8) * R * math.cos(TAU * i / (4 * n)), y + dy * R + (e if i % 4 in (0, 1) else e * 0.8) * 0.6 * R * math.sin(TAU * i / (4 * n))) for i in range(4 * n)]
                o(k.poly(T), col)
            o(k.ell(x, y, e * 0.42 * R, e * 0.26 * R), mix(c, WHITE, 0.35), 0.7)
            k.put(k.ell(x, y, e * 0.15 * R, e * 0.09 * R), ink)
        x, y = pt(0, 0.0)
        S = [(x - 0.1 * R + 0.17 * R * math.cos(t), y + 0.12 * R - t * 0.028 * R + 0.07 * R * math.sin(t)) for t in (i / 6 for i in range(150))]    # a spring that has jumped out
        k.put(pen(k, S, 0.06 * R), ink)
        k.put(pen(k, S, 0.032 * R), "#E8EDF2")
    elif kind == "sweets":
        L = []
        for _ in range(900):
            a, d, e = rng.uniform(0, TAU), math.sqrt(rng.random()), rng.choice([0.2, 0.16, 0.13, 0.1])
            x, y = pt(a, d)
            if all(math.hypot(x - p, (y - q) * 1.2) > (e + f) * R * 0.86 for p, q, f in L):
                L.append((x, y, e))
        for x, y, e in sorted(L, key=lambda q: q[1]):
            c = rng.choice(cs)
            t = rng.choice(["ball", "ball", "swirl", "wrap", "bean"])
            if t == "wrap":
                w = rng.uniform(-0.6, 0.6)
                for z_ in (-1, 1):
                    o(k.poly(_rot([(x + z_ * e * 0.7 * R, y), (x + z_ * e * 1.5 * R, y - e * 0.55 * R), (x + z_ * e * 1.3 * R, y), (x + z_ * e * 1.5 * R, y + e * 0.55 * R)], w, x, y)), mix(c, WHITE, 0.45), 0.8)
            P = k.ell(x, y, e * R, e * (0.95 if t != "bean" else 0.62) * R, rot=rng.uniform(-0.5, 0.5))
            o(P, c, 0.8)
            if t == "swirl":
                S = _clip(pen(k, [(x + e * R * 0.05 * i / 3 * math.cos(i / 3), y + e * R * 0.05 * i / 3 * math.sin(i / 3)) for i in range(56)], e * 0.17 * R), P, AND)
                if S:
                    k.put(S, WHITE)
            k.put(k.ell(x - e * 0.35 * R, y - e * 0.4 * R, e * 0.2 * R, e * 0.13 * R), WHITE)
    elif kind == "pond":
        k.put(k.ell(u0, v0 + 0.08 * R, 1.3 * R, 0.74 * R), "#1FA8C9")
        for q in range(3):
            k.put(pen(k, [(u0 + (0.35 + 0.28 * q) * 1.2 * R * math.cos(t), v0 + 0.1 * R + (0.35 + 0.28 * q) * 0.64 * R * math.sin(t)) for t in (0.3 + 2.2 * i / 20 + q for i in range(21))], 0.022 * R), "#A8ECF5")
        for a, d, e in ((2.7, 0.62, 0.34), (0.5, 0.66, 0.3), (4.9, 0.6, 0.26)):
            x, y = pt(a, d)
            o(k.poly([(x, y)] + [(x + e * R * math.cos(t), y + e * 0.58 * R * math.sin(t)) for t in (a + 0.3 + (TAU - 0.6) * i / 40 for i in range(41))]), "#3FB56B")
        x, y = pt(2.7, 0.62)
        for q in range(7):
            t = TAU * q / 7
            o(k.ell(x + 0.1 * R * math.cos(t), y - 0.08 * R + 0.06 * R * math.sin(t), 0.09 * R, 0.055 * R, rot=t), "#FF8FC0", 0.6)
        k.put(k.ell(x, y - 0.08 * R, 0.05 * R), "#FFE05C")
        for a, d, c, w in ((1.7, 0.45, "#FF7A2F", 1), (3.9, 0.3, "#FFD23F", -1)):
            x, y = pt(a, d)
            o(k.poly([(x - w * 0.12 * R, y), (x - w * 0.32 * R, y - 0.11 * R), (x - w * 0.26 * R, y), (x - w * 0.32 * R, y + 0.11 * R)]), c, 0.8)
            o(k.ell(x, y, 0.2 * R, 0.1 * R), c, 0.8)
            k.put(k.ell(x + w * 0.11 * R, y - 0.02 * R, 0.022 * R), ink)
    elif kind == "stuffing":
        L = [(pt(rng.uniform(0, TAU), math.sqrt(rng.random()) * 1.05), rng.uniform(0.18, 0.3)) for _ in range(30)]
        for (x, y), e in sorted(L, key=lambda q: q[0][1]):
            o(k.ell(x, y, e * R, e * 0.86 * R), "#E3E8F2", 0.8)
            k.put(k.ell(x - 0.12 * e * R, y - 0.16 * e * R, e * 0.78 * R, e * 0.62 * R), "#FFFFFF")
        for a, d, c in ((0.6, 0.5, cs[0]), (3.6, 0.62, cs[1]), (2.0, 0.55, cs[2])):
            x, y = pt(a, d)
            o(k.ell(x, y, 0.15 * R, 0.1 * R), c)
            for z_ in (-1, 1):
                k.put(k.ell(x + z_ * 0.045 * R, y, 0.022 * R), ink)
        x, y = pt(5.0, 0.18)
        e = 0.0185 * R
        o(k.poly([(x + e * 16 * math.sin(t) ** 3, y - e * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(60))]), "#F0324B")
        k.put(k.ell(x - 0.14 * R, y - 0.12 * R, 0.05 * R, 0.035 * R), WHITE)
    elif kind == "space":                                                     # a small sky with planets
        k.put(H_, "#1B1547")
        for q, c in enumerate(("#2C2170", "#43309A")):
            k.put(k.ell(u0 + 0.2 * R, v0 + 0.1 * R, (1.0 - 0.35 * q) * R, (0.55 - 0.2 * q) * R, rot=-0.3), c)
        for _ in range(46):
            x, y = pt(rng.uniform(0, TAU), math.sqrt(rng.random()))
            k.put(k.ell(x, y, rng.choice([0.012, 0.018, 0.026]) * R), rng.choice([WHITE, "#FFE9A8", "#A8ECF5"]))
        for a, d, e, c in ((2.8, 0.55, 0.27, cs[0]), (0.35, 0.5, 0.22, "#FFC93C"), (4.7, 0.55, 0.15, "#3FB6D9"), (1.5, 0.6, 0.13, "#4FC98B")):
            x, y = pt(a, d)
            P = k.ell(x, y, e * R)
            o(P, c)
            for q in (-0.45, 0.25):
                Q = _clip(k.poly(_rot([(x - R, y + q * e * R), (x + R, y + q * e * R), (x + R, y + (q + 0.25) * e * R), (x - R, y + (q + 0.25) * e * R)], -0.3, x, y)), P, AND)
                if Q:
                    k.put(Q, mix(c, WHITE, 0.4))
            if e > 0.25:
                E_ = _rot([(x + 1.75 * e * R * math.cos(t), y + 0.42 * e * R * math.sin(t)) for t in (-0.35 + (math.pi + 0.7) * i / 40 for i in range(41))], -0.3, x, y)
                k.put(pen(k, E_, 0.075 * R), ink)
                k.put(pen(k, E_, 0.042 * R), "#FFE58A")
        x, y = pt(5.6, 0.62)
        o(k.poly(_rot([(x - 0.07 * R, y + 0.16 * R), (x - 0.09 * R, y - 0.04 * R), (x, y - 0.24 * R), (x + 0.09 * R, y - 0.04 * R), (x + 0.07 * R, y + 0.16 * R)], 0.5, x, y)), WHITE)
        k.put(k.ell(x + 0.01 * R, y - 0.04 * R, 0.035 * R), "#3FB6D9")
    elif kind == "garden":
        k.put(k.ell(u0, v0 + 0.12 * R, 1.4 * R, 0.8 * R), "#3E9C4E")
        for _ in range(70):
            x, y = pt(rng.uniform(0, TAU), math.sqrt(rng.random()))
            k.put(pen(k, [(x, y), (x + rng.uniform(-0.05, 0.05) * R, y - 0.12 * R)], 0.03 * R), rng.choice(["#66C25A", "#2F8244"]))
        L = sorted(((pt(rng.uniform(0, TAU), 0.88 * math.sqrt(rng.random())), rng.choice(cs[:5])) for _ in range(20)), key=lambda q: q[0][1])
        for (x, y), c in L:
            k.put(pen(k, [(x, y), (x, y - 0.2 * R)], 0.035 * R), "#2F8244")
            for q in range(6):
                t = TAU * q / 6
                o(k.ell(x + 0.075 * R * math.cos(t), y - 0.24 * R + 0.06 * R * math.sin(t), 0.055 * R, 0.045 * R), c, 0.5)
            k.put(k.ell(x, y - 0.24 * R, 0.04 * R), "#FFE05C" if c != "#FFC93C" else "#FF6F61")
        for a, d in ((3.4, 0.4), (0.3, 0.55)):
            x, y = pt(a, d)
            for q in (-1, 1):
                o(k.ell(x + q * 0.07 * R, y - 0.42 * R, 0.075 * R, 0.055 * R, rot=q * 0.6), "#FF9A3D", 0.6)
            k.put(pen(k, [(x, y - 0.48 * R), (x, y - 0.36 * R)], 0.025 * R), ink)
    elif kind == "town":                                                      # a tiny street lives in there
        k.put(k.ell(u0, v0 + 0.2 * R, 1.4 * R, 0.8 * R), "#54607F")
        for row, (yy, n) in enumerate(((-0.12, 9), (0.28, 7))):
            for q in range(n):
                x, w = u0 + (q - (n - 1) / 2) * 0.27 * R, 0.24 * R
                h = rng.uniform(0.28, 0.5) * R
                y = v0 + yy * R + 0.06 * R * math.sin(q)
                c = cs[(q * 2 + row) % len(cs)]
                o(k.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x, y - h - 0.1 * R), (x - w / 2, y - h)]), c, 0.8)
                for a in range(2):
                    for b in range(int(h / (0.13 * R))):
                        k.put(k.poly([(x - 0.075 * R + 0.09 * R * a, y - 0.06 * R - 0.12 * R * b), (x - 0.02 * R + 0.09 * R * a, y - 0.06 * R - 0.12 * R * b), (x - 0.02 * R + 0.09 * R * a, y - 0.13 * R - 0.12 * R * b), (x - 0.075 * R + 0.09 * R * a, y - 0.13 * R - 0.12 * R * b)]), "#FFF0B0")
        for q in range(4):
            x, y = u0 + (-0.8 + 0.5 * q) * R, v0 + 0.5 * R + 0.03 * R * (q % 2)
            o(k.box(x, y - 0.09 * R, x + 0.26 * R, y, 0.03 * R), cs[q], 0.7)
            o(k.box(x + 0.05 * R, y - 0.16 * R, x + 0.2 * R, y - 0.08 * R, 0.02 * R), "#CFEFFA", 0.6)
            for e in (0.06, 0.2):
                k.put(k.ell(x + e * R, y, 0.035 * R), ink)
    elif kind == "fish":                                                      # what it had for dinner
        k.put(k.ell(u0, v0 + 0.05 * R, 1.4 * R, 0.8 * R), "#2A86B8")
        L = sorted((pt(rng.uniform(0, TAU), 0.92 * math.sqrt(rng.random())) for _ in range(22)), key=lambda q: q[1])
        for q, (x, y) in enumerate(L):
            c, w, e = cs[q % len(cs)], rng.choice([1, -1]), rng.uniform(0.16, 0.24) * R
            g = rng.uniform(-0.5, 0.5)
            o(k.poly(_rot([(x - w * 0.6 * e, y), (x - w * 1.5 * e, y - 0.55 * e), (x - w * 1.25 * e, y), (x - w * 1.5 * e, y + 0.55 * e)], g, x, y)), c, 0.8)
            o(k.ell(x, y, e, 0.52 * e, rot=g), c, 0.8)
            a, b = _rot([(x + w * 0.5 * e, y - 0.08 * e)], g, x, y)[0]
            k.put(k.ell(a, b, 0.17 * e), WHITE)
            k.put(k.ell(a + w * 0.03 * e, b, 0.09 * e), ink)
        x, y = pt(1.2, 0.35)                                                  # and an old boot, a tin and a ring
        o(k.poly([(x - 0.12 * R, y - 0.3 * R), (x + 0.06 * R, y - 0.3 * R), (x + 0.07 * R, y - 0.06 * R), (x + 0.28 * R, y), (x + 0.28 * R, y + 0.1 * R), (x - 0.12 * R, y + 0.1 * R)]), "#7A4A2B")
        x, y = pt(3.0, 0.5)
        o(_clip(k.ell(x, y, 0.24 * R, 0.17 * R), k.ell(x, y, 0.12 * R, 0.075 * R), SUB), "#FF5A4A")
    elif kind == "crew":                                                      # a control room with a crew
        k.put(H_, "#28345C")
        for q in range(9):
            x = u0 + (-1.05 + 0.26 * q) * R
            o(k.box(x, v0 - 0.52 * R, x + 0.2 * R, v0 - 0.24 * R, 0.02 * R), "#0F1833", 0.7)
            k.put(pen(k, [(x + 0.02 * R + 0.016 * R * e, v0 - 0.38 * R + 0.07 * R * math.sin(e * (0.8 + 0.2 * (q % 3)))) for e in range(11)], 0.02 * R), cs[q % len(cs)])
        o(k.poly([(u0 - 0.95 * R, v0 + 0.02 * R), (u0 + 0.95 * R, v0 + 0.02 * R), (u0 + 1.05 * R, v0 + 0.22 * R), (u0 - 1.05 * R, v0 + 0.22 * R)]), "#8FA0C4")
        for q in range(20):
            k.put(k.ell(u0 + (-0.88 + 0.093 * q) * R, v0 + (0.08 + 0.07 * (q % 2)) * R, 0.026 * R), cs[(q * 3) % len(cs)])
        for q in range(5):
            x, y = u0 + (-0.72 + 0.36 * q) * R, v0 + 0.42 * R
            o(k.poly([(x - 0.12 * R, y + 0.24 * R), (x - 0.1 * R, y - 0.04 * R), (x + 0.1 * R, y - 0.04 * R), (x + 0.12 * R, y + 0.24 * R)]), cs[(q + 1) % len(cs)], 0.8)
            o(k.ell(x, y - 0.13 * R, 0.09 * R, 0.11 * R), SKINS[q % 5], 0.8)
            o(k.poly([(x + 0.095 * R * math.cos(t), y - 0.15 * R + 0.1 * R * math.sin(t)) for t in (math.pi + math.pi * i / 12 for i in range(13))]), "#FFC93C", 0.6)
    else:                                                                     # sunken treasure
        k.put(k.ell(u0, v0 + 0.05 * R, 1.35 * R, 0.8 * R), "#14587A")
        for _ in range(60):
            x, y = pt(rng.uniform(0, TAU), math.sqrt(rng.random()))
            if y > v0 - 0.05 * R:
                o(k.ell(x, y, 0.085 * R, 0.055 * R), "#FFC93C", 0.6)
                k.put(k.ell(x - 0.01 * R, y - 0.008 * R, 0.045 * R, 0.028 * R), "#FFE58A")
        x, y = pt(4.6, 0.2)
        G = lambda q: k.poly([(x + a * R, y + b * R) for a, b in q])
        o(G([(-0.36, 0.02), (0.36, 0.02), (0.33, 0.32), (-0.33, 0.32)]), "#9A5B2E")
        o(G([(-0.38, 0.0)] + [(0.38 * math.cos(t), -0.02 + 0.28 * math.sin(t)) for t in (math.pi + math.pi * i / 24 for i in range(25))] + [(0.38, 0.0)]), "#B56E38")
        for q in (-0.22, 0.22):
            o(G([(q - 0.035, -0.22), (q + 0.035, -0.22), (q + 0.035, 0.32), (q - 0.035, 0.32)]), "#FFC93C", 0.7)
        o(G([(-0.07, -0.05), (0.07, -0.05), (0.07, 0.11), (-0.07, 0.11)]), "#FFE58A", 0.7)
        for a, d, e in ((0.2, 0.75, 0.05), (0.1, 0.62, 0.035), (3.1, 0.7, 0.045), (3.3, 0.55, 0.03)):
            x, y = pt(a, d)
            k.put(k.ell(x, y - 0.25 * R, e * R), "#8FE3F2")
    k.clip = keep
    k.put(_clip(_off(H_, I.lw * k.U * 0.7), _off(H_, -I.lw * k.U * 0.6), SUB), ink)
    if pins:
        for q in range(4):
            a = TAU * (q + 0.5) / 4 + 0.4
            x, y = bx + 1.24 * r * 1.15 * math.cos(a), by + 1.24 * r * math.sin(a)
            _pin(I, x, y, z + 0.1, cs[q % len(cs)])


def _pin(I, x, y, z, c):
    k = I.k
    I.line([(x, y, z), (x - 0.06, y - 0.06, z + 0.34)], 1.8)
    u, v = I.p(x - 0.06, y - 0.06, z + 0.4)
    P = k.ell(u, v, 0.1 * I.s)
    k.put(_off(P, I.lw * k.U / 2), I.ink)
    k.put(P, c)
    k.put(k.ell(u - 0.03 * I.s, v - 0.03 * I.s, 0.03 * I.s), WHITE)


#        colours of the creature: skins to choose from
WHO = {"frog": ["#7CCB4E", "#4FBF8B", "#B6D94C", "#5FA8E0"], "teddy": ["#C98A4B", "#E3B27A", "#B4753F", "#F29CB7"], "octopus": ["#FF7A6B", "#B06BE0", "#FF9A3D", "#3FB6D9"], "clown": ["#FFF4E6"], "shark": ["#5F8FC9", "#6C7BA8", "#3FB6C4"], "cat": ["#F59A4A", "#8A8FA8", "#F7E3C8", "#6B5B95"], "dino": ["#6CC36A", "#B06BE0", "#FF8A5C", "#3FB6A8"]}


def _props(I, rng, who, skin, cs, C, look, lift, bx, cy):
    """What stands round the table: other things at the back, a crane, gauges, an audience."""
    bg, floor, ink, table, acc, glow, space, steel, dark = C
    k = I.k
    back = rng.choice(["screen", "board", "shelf", "seats", "tanks"])          # along the far side, at the upper right
    x0 = 5.0
    if back == "screen":                                                      # a picture of what the ray machine sees
        def f():
            I.box(x0 + 0.2, 0.3, 0.55, 4.2, 0.16, 2.0, dark)
            y = 0.46
            I.face([(x0 + 0.32, y, 0.67), (x0 + 4.28, y, 0.67), (x0 + 4.28, y, 2.43), (x0 + 0.32, y, 2.43)], space, lw=0.7)
            for q in range(1, 10):
                I.line([(x0 + 0.32 + 0.396 * q, y, 0.67), (x0 + 0.32 + 0.396 * q, y, 2.43)], 0.6, mix(space, WHITE, 0.14))
            c = mix(space, "#7FF0E0", 0.85)
            I.line([(x0 + 1.05, y, 1.6), (x0 + 3.6, y, 1.5)], 4.0, c)
            for q in range(7):
                u = x0 + 1.6 + 0.24 * q
                h = 0.5 * math.sin(math.pi * (q + 1.2) / 9)
                I.line([(u + 0.1 * math.sin(math.pi * i / 12), y, 1.57 + h * math.cos(math.pi * i / 12)) for i in range(13)], 2.6, c)
            I.face([(x0 + 0.85 + 0.38 * math.cos(t), y, 1.62 + 0.36 * math.sin(t)) for t in (TAU * i / 40 for i in range(40))], c, False)
            for q in (-0.13, 0.13):
                I.face([(x0 + 0.85 + q + 0.09 * math.cos(t), y, 1.66 + 0.12 * math.sin(t)) for t in (TAU * i / 24 for i in range(24))], space, False)
            for q in range(3):
                I.disc((x0 + 3.95, y, 0.95 + 0.4 * q), 0.12, "y", cs[q], False)
        for q in (0.6, 3.8):
            I.abox(x0 + q, 0.3, 0, 0.16, 0.16, 0.55, dark)
        I.add((x0 + 0.2, 0.3, 0.55, x0 + 4.4, 0.46, 2.55), f)
    elif back == "board":                                                     # a drawing with notes and arrows
        def f():
            y = 0.42
            for q in (0.5, 3.6):
                I.line([(x0 + q, 0.38, 0), (x0 + q, 0.38, 2.4)], 4.4, dark)
            I.box(x0 + 0.2, 0.34, 0.65, 3.8, 0.08, 1.8, WHITE)
            E = lambda u, v, a, b: [(x0 + u + a * math.cos(t), y, v + b * math.sin(t)) for t in (TAU * i / 40 for i in range(40))]
            I.face(E(1.75, 1.45, 0.62, 0.42), mix(skin, WHITE, 0.35), lw=1.2)
            I.face(E(0.95, 1.62, 0.42, 0.4), mix(skin, WHITE, 0.35), lw=1.2)
            for q in (0.82, 1.08):
                I.disc((x0 + q, y, 1.7), 0.05, "y", ink, False)
            I.line([(x0 + 0.75 + 0.4 * i / 10, y, 1.46 - 0.08 * math.sin(math.pi * i / 10)) for i in range(11)], 1.8)
            I.line([(x0 + 1.75 + 0.3 * math.cos(t), y, 1.45 + 0.2 * math.sin(t)) for t in (0.5 * i for i in range(13))], 1.8, "#E8263C")
            for q, (a, b) in enumerate(((2.75, 2.15), (2.85, 1.7), (2.75, 1.2))):
                I.line([(x0 + 2.15, y, 1.5 + 0.12 * (1 - q)), (x0 + a - 0.08, y, b - 0.04)], 1.5, acc)
                for e in range(2):
                    I.line([(x0 + a, y, b - 0.12 * e), (x0 + a + 0.85 - 0.3 * e, y, b - 0.12 * e)], 2.0, mix(ink, WHITE, 0.35))
        I.add((x0 + 0.2, 0.34, 0, x0 + 4.0, 0.42, 2.45), f)
    elif back == "shelf":                                                     # jars with small samples
        for j in range(3):
            z = 0.12 + 0.78 * j
            I.abox(x0 + 0.1, 0.25, z, 4.2, 0.6, 0.08, steel)
            for q in range(6):
                if rng.random() < 0.88:
                    c, u, t = cs[(q * 2 + j) % len(cs)], x0 + 0.5 + 0.68 * q, rng.choice(["jar", "jar", "eye", "box", "bottle"])

                    def g(u=u, z=z + 0.08, c=c, t=t):
                        if t == "box":
                            I.box(u - 0.2, 0.36, z, 0.42, 0.38, 0.36, c)
                            return
                        if t == "bottle":
                            I.tube((u, 0.55, z), 0.17, 0.34, "z", c)
                            I.tube((u, 0.55, z + 0.34), 0.08, 0.16, "z", mix(c, WHITE, 0.4))
                            return
                        I.tube((u, 0.55, z), 0.22, 0.46, "z", mix(c, WHITE, 0.6))
                        I.tube((u, 0.55, z + 0.46), 0.18, 0.08, "z", dark)
                        a, b = I.p(u, 0.55, z + 0.2)
                        if t == "eye":
                            k.put(k.ell(a, b, 0.14 * I.s), ink)
                            k.put(k.ell(a, b, 0.125 * I.s), WHITE)
                            k.put(k.ell(a + 0.02 * I.s, b + 0.02 * I.s, 0.06 * I.s), ink)
                        else:
                            k.put(k.ell(a, b, 0.11 * I.s, 0.08 * I.s), c)
                            k.put(k.ell(a - 0.05 * I.s, b - 0.16 * I.s, 0.05 * I.s), mix(c, WHITE, 0.3))
                    I.add((u - 0.22, 0.33, z + 0.08, u + 0.22, 0.77, z + 0.62), g)
        for u in (x0 + 0.1, x0 + 4.22):
            I.abox(u, 0.25, 0, 0.08, 0.08, 0.12, dark)
    elif back == "seats":                                                     # a class that watches
        for j in range(3):
            I.abox(x0, 0.15 + 0.42 * (2 - j), 0, 4.4, 0.42, 0.34 * (j + 1), mix(floor, WHITE, 0.22 + 0.08 * j))
            for q in range(7):
                if rng.random() < 0.85:
                    _worker(I, rng, x0 + 0.4 + 0.6 * q + 0.1 * (j % 2), 0.36 + 0.42 * (2 - j), 0.34 * (j + 1), 0.72, (cs[:5], look[1], None, SKINS), rng.choice(["stand", "stand", "up", "point", "board"]))
    else:                                                                     # tall glass tanks with something in them
        for q in range(3):
            u, c = x0 + 0.7 + 1.5 * q, cs[(q * 2) % len(cs)]

            def g(u=u, c=c, q=q):
                I.tube((u, 0.7, 0), 0.52, 0.3, "z", dark)
                I.tube((u, 0.7, 0.3), 0.46, 1.75, "z", mix(c, WHITE, 0.55))
                I.tube((u, 0.7, 2.05), 0.5, 0.22, "z", steel, cap=dark)
                a, b = I.p(u, 0.7, 1.05)
                s = I.s
                P = k.ell(a, b, 0.24 * s, 0.32 * s)
                if q == 1:
                    P = _union(P + [r for e in range(4) for r in pen(k, [(a - 0.18 * s + 0.12 * e * s, b + 0.2 * s), (a - 0.18 * s + 0.12 * e * s + 0.05 * s, b + 0.55 * s)], 0.08 * s)])
                k.put(_off(P, I.lw * k.U * 0.7, pc.JT_ROUND), ink)
                k.put(P, mix(c, ink, 0.1))
                for e in (-1, 1):
                    k.put(k.ell(a + e * 0.09 * s, b - 0.05 * s, 0.075 * s, 0.1 * s), WHITE)
                    k.put(k.ell(a + e * 0.09 * s + 0.015 * s, b - 0.03 * s, 0.035 * s, 0.05 * s), ink)
                for e in range(5):
                    k.put(k.ell(a + (0.28 * (-1) ** e) * s, b - (0.7 - 0.25 * e) * s, 0.045 * s), WHITE)
            I.add((u - 0.52, 0.18, 0, u + 0.52, 1.22, 2.3), g)
    if lift:
        what = rng.choice(["heart", "gear", "gem", "ball", "boot"])
        x, reach = bx, cy - 1.75
        _crane(I, x, 1.75, 4.35, reach, "#FFC93C" if acc != "#FFC93C" else acc, 4.1, dark)

        def load():
            u, v = I.p(x, cy, 3.75)
            s = I.s
            o = lambda P, c: (k.put(_off(P, I.lw * k.U * 0.9, pc.JT_ROUND), ink), k.put(P, c))
            for e in (-1, 1):
                k.put(pen(k, [(u, v - 0.42 * s), (u + e * 0.3 * s, v - 0.1 * s), (u + e * 0.24 * s, v + 0.12 * s)], 0.09 * s), ink)
            if what == "heart":
                e = 0.022 * s
                o(k.poly([(u + e * 16 * math.sin(t) ** 3, v + 0.12 * s - e * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(60))]), "#F0324B")
                k.put(k.ell(u - 0.17 * s, v - 0.05 * s, 0.07 * s, 0.05 * s, rot=-0.6), WHITE)
            elif what == "gear":
                o(k.poly([(u + (0.42 if i % 4 in (0, 1) else 0.33) * s * math.cos(TAU * i / 40), v + 0.1 * s + (0.42 if i % 4 in (0, 1) else 0.33) * s * math.sin(TAU * i / 40)) for i in range(40)]), "#FFC93C")
                k.put(k.ell(u, v + 0.1 * s, 0.13 * s), ink)
            elif what == "gem":
                G = lambda q: k.poly([(u + a * s, v + b * s) for a, b in q])
                o(G([(-0.42, 0), (-0.24, -0.22), (0.24, -0.22), (0.42, 0), (0, 0.46)]), "#5FD8F0")
                k.put(G([(-0.42, 0), (-0.14, 0), (0, 0.46)]), "#3FB0D8")
                k.put(G([(-0.14, 0), (0, -0.22), (0.14, 0)]), "#D8F8FF")
                k.put(G([(0.14, 0), (0.42, 0), (0, 0.46)]), "#A5ECFA")
            elif what == "ball":
                P = k.ell(u, v + 0.08 * s, 0.38 * s)
                o(P, "#FF5C93")
                for e in range(3):
                    Q = _clip(pen(k, [(u + (-0.4 + 0.3 * e) * s, v - 0.4 * s), (u + (-0.1 + 0.3 * e) * s, v + 0.55 * s)], 0.1 * s), P, AND)
                    if Q:
                        k.put(Q, WHITE)
            else:
                o(k.poly([(u + a * s, v + b * s) for a, b in ((-0.22, -0.2), (0.1, -0.2), (0.12, 0.12), (0.45, 0.22), (0.45, 0.4), (-0.22, 0.4))]), "#8A5230")
                k.put(pen(k, [(u - 0.2 * s, v + 0.32 * s), (u + 0.43 * s, v + 0.32 * s)], 0.06 * s), "#3A2214")
        I.add((x - 0.45, cy - 0.3, 3.36, x + 0.45, cy + 0.3, 4.08), load)
    else:
        _lamp(I, 8.4, 1.75, 0, 2.6, acc, glow)
    if rng.random() < 0.5:                                                    # pumps with hoses to the patient
        for q in range(2):
            y, c = 2.5 + 0.95 * q, cs[q + 1]
            I.atube((0.75, y, 0), 0.32, 1.0, "z", c, cap=mix(c, WHITE, 0.4))
            I.add((0.7, y + 0.33, 0.4, 0.8, y + 0.36, 0.8), lambda y=y: [I.disc((0.75, y + 0.33, 0.6), 0.15, "y", WHITE, lw=0.8), I.line([(0.75, y + 0.34, 0.6), (0.83, y + 0.34, 0.68)], 1.8, "#E8263C")])
        for q in range(2):
            _cable(I, [(1.05, 2.5 + 0.95 * q, 0), (1.35, 2.75 + 0.7 * q, 0), (1.7, 3.1 + 0.5 * q, 0)], cs[q + 1], 3.2)


def _creature_lab(rng, W, H, who):
    bg, floor, ink, _s, spot, table, acc, glow, space = _colors(rng, LABS)
    if luminance(bg) < 0.12 and rng.random() < 0.6:                           # a bright page more often than not
        bg = rng.choice(["#FFD166", "#FF9B85", "#8FD3C8", "#F7B5CD", "#A9C8F5", "#C9B6F2"])
    w, d = 12.5, 9.0
    lift = rng.random() < 0.55                                                # a crane pulls something out of the belly
    doc, k, I, X, Y = _stage(rng, W, H, bg, floor, ink, w, d, 3.1 if lift else 2.5)
    skin = rng.choice(WHO[who])
    if luminance(floor) > 0.55 and luminance(skin) > 0.75:
        floor = mix(floor, ink, 0.3)
        I.floor = floor
    cs = [acc, "#FFC93C", "#3FB6D9", "#7D5CF0", "#FF6F8E", "#4FC98B"]
    _backdrop(rng, k, X, Y, bg, ink, [skin, acc])
    k.put(k.poly([I.p(-0.5, -0.5, -0.9), I.p(w + 0.6, -0.5, -0.9), I.p(w + 0.6, d + 0.6, -0.9), I.p(-0.5, d + 0.6, -0.9)]), mix(bg, ink, 0.25))
    _grid_floor(I, w, d, floor, mix(floor, WHITE if luminance(floor) < 0.4 else ink, 0.12))
    dark = mix(ink, floor, 0.25)
    steel = "#C9D2DE"
    coats = {"frog": ["#FFFFFF", "#F4F7FB", "#DDF3EA"], "teddy": ["#FFFFFF", "#FFE3EC", "#DCEBFF"], "octopus": ["#FFC93C", "#FFFFFF", "#FF8A3D"], "clown": ["#FFFFFF", "#FFE05C", "#BFE8FF"], "shark": ["#FFC93C", "#FF8A3D", "#FFFFFF"], "cat": ["#FFFFFF", "#FFE3EC", "#DDF3EA"], "dino": ["#E8D3A0", "#FFFFFF", "#FFC93C"]}[who]
    look = (coats, mix(ink, floor, 0.3), "#FFC93C" if who in ("octopus", "shark", "dino") else None, SKINS)
    k.put(k.poly([I.p(2.0, 2.7), I.p(11.0, 2.7), I.p(11.0, 6.9), I.p(2.0, 6.9)]), mix(floor, ink, 0.3))
    for q, c in enumerate((acc, "#FFC93C", spot)):
        _cable(I, [(4.0 + q * 0.6, 6.7, 0), (3.6 + q * 0.6, 7.6, 0), (2.2 + q * 0.3, 7.9 + q * 0.14, 0), (1.5, 7.7 + q * 0.1, 0)], c, 2.6)
    tx, ty, tw, td, tz = 1.6, 2.3, 9.2, 4.4, 0.85
    melt = who == "clown"
    if melt:                                                                  # colour runs off the table into a puddle
        for u, v, r, c in ((5.2, 7.45, 0.7, "#FF5C8A"), (6.1, 7.6, 0.55, "#3FB6D9"), (4.4, 7.35, 0.45, "#FFC93C")):
            I.face([(u + r * 1.35 * math.cos(t) * (1 + 0.12 * math.sin(4 * t + u)), v + r * 0.8 * math.sin(t) * (1 + 0.12 * math.sin(3 * t)), 0.0) for t in (TAU * i / 80 for i in range(80))], c)

    def bench():
        I.box(tx + 0.4, ty + 0.4, 0, tw - 0.8, td - 0.8, tz - 0.25, dark)
        I.box(tx, ty, tz - 0.25, tw, td, 0.25, table)
        I.face([(tx + 0.18, ty + 0.18, tz), (tx + tw - 0.18, ty + 0.18, tz), (tx + tw - 0.18, ty + td - 0.18, tz), (tx + 0.18, ty + td - 0.18, tz)], mix(table, floor, 0.22), lw=0.7)
        for q in range(12):
            x = tx + 0.3 + q * (tw - 0.6) / 12
            I.face([(x, ty + td, tz - 0.2), (x + 0.35, ty + td, tz - 0.2), (x + 0.5, ty + td, tz - 0.05), (x + 0.15, ty + td, tz - 0.05)], acc, False)
        if melt:
            for x, L, ww, c in ((4.0, 0.7, 0.16, "#FFC93C"), (4.5, 0.45, 0.13, "#FF5C8A"), (4.95, 0.8, 0.2, "#FF5C8A"), (5.5, 0.55, 0.14, "#3FB6D9"), (6.0, 0.78, 0.18, "#3FB6D9"), (6.5, 0.4, 0.12, "#7D5CF0")):
                y = ty + td + 0.01
                I.face([(x - ww * 1.6, y - 0.5, tz + 0.001), (x + ww * 1.6, y - 0.5, tz + 0.001), (x + ww, y, tz), (x + ww, y, tz - L)] + [(x + ww * math.cos(t), y, tz - L - ww * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))] + [(x - ww, y, tz)], c)
    I.add((tx, ty, 0, tx + tw, ty + td, tz), bench)
    cy, z, bx, hx = ty + td / 2, tz, tx + 5.0, tx + 1.7
    B = I.blob

    def frog():
        belly = mix(skin, "#FFF6C8", 0.62)
        def limbs(q):                                                         # q: the far side (-1) or the near side (1)
            sh = 0.05 if q < 0 else 0
            B([(bx + 1.0, cy + q * 0.8, z + 0.5, 0.5), (bx + 2.0, cy + q * 1.45, z + 0.42, 0.38)], skin, sh)
            B([(bx + 2.0, cy + q * 1.45, z + 0.4, 0.34), (bx + 1.75, cy + q * 0.75, z + 0.36, 0.24), (bx + 2.9, cy + q * 0.95, z + 0.26, 0.2)], skin, sh)
            for t in (-0.42, 0.0, 0.42):
                B([(bx + 2.95, cy + q * 0.95, z + 0.2, 0.14), (bx + 3.6, cy + q * 0.95 + t, z + 0.14, 0.12)], skin, sh)
                B([(bx + 3.66, cy + q * 0.95 + t, z + 0.14, 0.17)], mix(skin, WHITE, 0.3))
            B([(bx - 1.5, cy + q * 0.92, z + 0.55, 0.3), (bx - 1.0, cy + q * 1.5, z + 0.32, 0.22), (bx - 0.35, cy + q * 1.72, z + 0.22, 0.18)], skin, sh)
            for t in (-0.26, 0.0, 0.26):
                B([(bx - 0.3, cy + q * 1.72, z + 0.18, 0.11), (bx + 0.14, cy + q * 1.72 + t, z + 0.14, 0.13)], skin, sh)
            _pin(I, bx - 0.3, cy + q * 1.72, z + 0.36, cs[q])
            _pin(I, bx + 2.9, cy + q * 0.95, z + 0.42, cs[q + 2])
        limbs(-1)
        for v in (-0.78, 0.78):                                               # eyes stand up at the crown
            B([(hx - 0.95, cy + v, z + 1.2, 0.5)], skin)
        B([(hx + 0.35, cy - 0.45, z + 0.72, 0.95), (hx - 0.2, cy, z + 0.85, 1.1), (hx + 0.35, cy + 0.45, z + 0.72, 0.95)], skin)
        for v in (-0.78, 0.78):
            _pie_eye(I, hx - 0.85, cy + v, z + 1.72, 0.42)
        m = [(hx + 0.45 + 0.42 * math.sin(math.pi * t), cy - 1.05 + 2.1 * t, z + 1.72 - 0.42 - 0.3 * abs(2 * t - 1) ** 2) for t in (i / 30 for i in range(31))]
        I.line(m, 5.0)
        for v in (-1.0, 1.0):
            I.disc((hx + 0.35, cy + v * 0.86, z + 1.15), 0.17, "z", "#FF8FA3", False)
        for v in (-0.12, 0.12):
            I.disc((hx + 0.02, cy + v, z + 1.62), 0.05, "z", ink, False)
        B([(bx - 1.3, cy, z + 0.75, 0.95), (bx, cy, z + 0.85, 1.2), (bx + 0.95, cy, z + 0.7, 0.95)], skin)
        B([(bx - 1.2, cy, z + 0.92, 0.74), (bx, cy, z + 1.0, 1.0), (bx + 0.8, cy, z + 0.86, 0.74)], belly, line=False)
        _inside(I, rng, bx - 0.05, cy, z + 1.42, 0.86, skin, mix(belly, acc, 0.3), rng.choice(["pond", "pond", "garden", "town", "crew"]), cs)
        limbs(1)                                                              # nearer than the belly

    def teddy():
        pale = mix(skin, "#FFF3DC", 0.65)
        def limbs(q):                                                         # q: the far side (-1) or the near side (1)
            sh = 0.05 if q < 0 else 0
            B([(bx + 1.1, cy + q * 0.9, z + 0.58, 0.56), (bx + 2.3, cy + q * 1.15, z + 0.6, 0.55)], skin, sh)
            B([(bx + 2.75, cy + q * 1.15, z + 0.62, 0.62)], skin, sh)
            I.disc((bx + 3.02, cy + q * 1.15 + 0.12, z + 1.0), 0.36, "x", pale)
            if q < 0:
                B([(bx - 1.3, cy - 0.85, z + 0.6, 0.45), (bx - 0.7, cy - 1.6, z + 0.45, 0.4)], skin, sh)
        limbs(-1)
        for v in (-1, 1):
            B([(hx - 0.75, cy + v * 0.95, z + 0.95, 0.46)], skin)
            I.disc((hx - 0.68, cy + v * 0.97, z + 1.43), 0.27, "z", pale)
        B([(hx + 0.05, cy, z + 0.95, 1.22)], skin)
        B([(hx + 0.5, cy, z + 1.12, 0.55)], pale)
        for v in (-0.46, 0.46):
            _pie_eye(I, hx - 0.38, cy + v, z + 1.66, 0.36, lid=mix(skin, ink, 0.15) if v < 0 else None)
        B([(hx + 0.32, cy, z + 1.62, 0.17)], ink)
        I.line([(hx + 0.55, cy, z + 1.62), (hx + 0.78, cy, z + 1.55)], 2.8)
        I.line([(hx + 0.74 + 0.14 * math.sin(2 * math.pi * abs(t - 0.5)), cy - 0.34 + 0.68 * t, z + 1.55) for t in (i / 20 for i in range(21))], 2.8)
        for t in range(4):                                                    # an old seam on the forehead
            I.line([(hx - 0.95, cy - 0.3 + 0.2 * t, z + 1.62), (hx - 0.72, cy - 0.3 + 0.2 * t, z + 1.77)], 2.0)
        I.line([(hx - 0.83, cy - 0.42, z + 1.69), (hx - 0.83, cy + 0.42, z + 1.69)], 2.0)
        B([(bx - 1.2, cy, z + 0.8, 0.98), (bx, cy, z + 0.95, 1.22), (bx + 0.95, cy, z + 0.8, 1.0)], skin)
        B([(bx - 0.5, cy, z + 1.08, 0.92), (bx + 0.45, cy, z + 1.05, 0.92)], pale, line=False)
        _inside(I, rng, bx - 0.02, cy, z + 1.5, 0.86, skin, mix(pale, acc, 0.35), rng.choice(["stuffing", "stuffing", "clock", "sweets"]), cs, False)
        limbs(1)                                                              # nearer than the belly
        # the near arm has come off and is being sewn on again
        B([(bx - 1.35, cy + 0.95, z + 0.6, 0.34)], mix(skin, ink, 0.12))
        for t in range(7):
            a = TAU * t / 7
            u, v = I.p(bx - 1.3 + 0.1, cy + 1.22, z + 0.7)
            k.put(k.ell(u + 0.12 * I.s * math.cos(a), v + 0.12 * I.s * math.sin(a), 0.1 * I.s), WHITE)
        B([(bx - 0.9, cy + 1.62, z + 0.42, 0.38), (bx - 0.05, cy + 1.8, z + 0.42, 0.42)], skin)
        for t in range(3):
            I.line([(bx - 1.35 + 0.18 * t, cy + 1.0, z + 0.95), (bx - 1.2 + 0.18 * t, cy + 1.45, z + 0.78)], 2.6, "#E8263C")

    def octopus():
        pale = mix(skin, "#FFF1D6", 0.6)
        for q, y in enumerate((-1.75, -1.1, -0.4, 0.35, 1.05, 1.7)):
            ph = rng.uniform(0, 6)
            P = [(bx + 0.35 + 0.38 * j, cy + y * (0.42 + 0.075 * j) + 0.2 * math.sin(j * 0.9 + ph) * (j > 1), z + 0.5 - 0.035 * j + (0.4 * max(0, (j - 7) / 3) ** 2 if q % 2 else 0), 0.46 - 0.036 * j) for j in range(10)]
            B(P, skin, 0.06 * (q % 2))
            for j in range(1, 10):
                x_, y_, z_, r_ = P[j]
                I.disc((x_, y_ + r_ * 0.35, z_ + r_ * 0.95), r_ * 0.3, "z", pale, lw=0.5)
        B([(hx - 0.55, cy, z + 1.0, 1.35), (hx + 0.6, cy, z + 1.0, 1.42), (hx + 1.5, cy, z + 0.9, 1.1)], skin)
        for u, v, r in ((-0.9, 0.55, 0.2), (-1.15, 0.1, 0.13), (-0.75, -0.55, 0.16), (-0.35, 0.9, 0.12)):
            I.disc((hx - 0.4 + u * 0.8, cy + v, z + 1.7), r, "z", mix(skin, ink, 0.2), False)
        _inside(I, rng, hx + 0.15, cy, z + 1.75, 0.86, skin, mix(pale, acc, 0.3), rng.choice(["treasure", "treasure", "fish", "crew", "space"]), cs)
        B([(bx - 1.0, cy, z + 0.85, 1.0), (bx + 0.2, cy, z + 0.85, 1.08)], skin)
        for v in (-0.6, 0.6):
            _pie_eye(I, bx - 1.02, cy + v, z + 1.5, 0.42)
        I.line([(bx - 0.4 + 0.18 * math.sin(math.pi * t), cy - 0.34 + 0.68 * t, z + 1.42) for t in (i / 20 for i in range(21))], 4.0)

    def clown(hx=hx - 0.5):
        red, hair, suit, two = "#F0263C", rng.choice(["#FF8A1F", "#3FB6D9", "#FF5CA8", "#4FC98B"]), rng.choice(["#FFC93C", "#7D5CF0", "#FF8FC0"]), rng.choice(["#3FB6D9", "#F0586A", "#4FC98B"])
        def limbs(q):                                                         # q: the far side (-1) or the near side (1)
            sh = 0.05 if q < 0 else 0
            B([(bx + 1.0, cy + q * 0.8, z + 0.52, 0.5), (bx + 2.3, cy + q * 0.95, z + 0.48, 0.42)], two if q < 0 else suit, sh)
            B([(bx + 2.65, cy + q * 0.95, z + 0.45, 0.42), (bx + 2.95, cy + q * 1.1, z + 1.15, 0.6)], red, sh)              # very big shoes
            I.disc((bx + 2.95, cy + q * 1.1, z + 1.75), 0.2, "z", WHITE)
            B([(bx - 1.3, cy + q * 0.95, z + 0.68, 0.38), (bx - 0.6, cy + q * 1.55, z + 0.42, 0.32), (bx + 0.1, cy + q * 1.78, z + 0.32, 0.28)], suit if q < 0 else two, sh)
            B([(bx + 0.45, cy + q * 1.8, z + 0.32, 0.34)], WHITE, sh)
            for t in (-0.2, 0.05, 0.3):
                B([(bx + 0.6, cy + q * 1.8 + t * 0.6, z + 0.32, 0.13), (bx + 0.92, cy + q * 1.8 + t, z + 0.28, 0.13)], WHITE, sh)
        limbs(-1)
        for v in (-1,):
            for u, e, h in ((-0.5, 0.46, 0.95), (-0.15, 0.5, 0.45), (0.3, 0.42, 0.35)):
                B([(hx + u, cy + v * 1.32, z + h, e)], hair)
        # hat
        c0, tip = (hx - 0.85, cy, z + 1.35), (hx - 2.2, cy, z + 2.0)
        R = [I.p(hx - 0.85 + 0.2 * math.sin(t), cy + 0.62 * math.cos(t), z + 1.35 + 0.55 * math.sin(t)) for t in (TAU * i / 40 for i in range(40))]
        P = _union([r for i in range(40) for r in k.poly([R[i], R[(i + 1) % 40], I.p(*tip)])] + k.poly(R))
        k.put(_off(P, I.lw * k.U * 0.8, pc.JT_ROUND), ink)
        k.put(P, two)
        for f in (0.2, 0.5):
            E = [I.p(c0[0] + (tip[0] - c0[0]) * f + 0.2 * (1 - f) * math.sin(t), cy + 0.62 * (1 - f) * math.cos(t), c0[2] + (tip[2] - c0[2]) * f + 0.55 * (1 - f) * math.sin(t)) for t in (TAU * i / 40 for i in range(41))]
            S = _clip(pen(k, E, 0.13 * I.s), P, AND)
            if S:
                k.put(S, WHITE)
        B([(tip[0], tip[1], tip[2], 0.2)], "#FFC93C")
        B([(hx, cy, z + 0.95, 1.2)], skin)
        ez = z + 1.68
        for v, c in ((-0.46, "#3FB6D9"), (0.46, "#FF8AC0")):
            I.face([(hx - 0.3 + (0.72 if i % 2 == 0 else 0.3) * math.cos(TAU * i / 8), cy + v + (0.42 if i % 2 == 0 else 0.2) * math.sin(TAU * i / 8), ez) for i in range(8)], c, False)
            _pie_eye(I, hx - 0.3, cy + v, ez, 0.42)
        m = lambda a, b: [(hx + 0.62 + a * math.sin(math.pi * t), cy - 0.72 + 1.44 * t, ez - 0.25) for t in (i / 24 for i in range(25))] + [(hx + 0.62 + b * math.sin(math.pi * t), cy + 0.72 - 1.44 * t, ez - 0.25) for t in (i / 24 for i in range(25))]
        I.face(m(0.45, 0.04), red)
        I.face([(x_ + 0.03, cy + (y_ - cy) * 0.8, z_) for x_, y_, z_ in m(0.31, 0.09)], WHITE, lw=0.7)
        B([(hx + 0.38, cy, ez + 0.08, 0.26)], red)
        for v, c in ((-0.8, "#FFC93C"), (0.8, "#FF5C8A")):                    # make-up that runs
            I.disc((hx + 0.4, cy + v, ez - 0.35), 0.15, "z", c, False)
        for v in (1,):
            for u, e, h in ((-0.5, 0.46, 0.95), (-0.15, 0.5, 0.45), (0.3, 0.42, 0.35)):
                B([(hx + u, cy + v * 1.32, z + h, e)], hair)
        for q in range(12):                                                   # the ruff
            a = TAU * q / 12
            B([(bx - 2.0, cy + 1.0 * math.cos(a), z + 0.72 + 0.5 * math.sin(a), 0.27)], WHITE if q % 2 else two)
        B([(bx - 1.25, cy, z + 0.8, 0.95), (bx, cy, z + 0.95, 1.22), (bx + 0.95, cy, z + 0.78, 0.98)], suit)
        _inside(I, rng, bx + 0.02, cy, z + 1.48, 0.9, suit, mix(two, WHITE, 0.25), rng.choice(["sweets", "sweets", "clock", "space", "crew"]), cs)
        limbs(1)                                                              # nearer than the belly

    def shark():
        belly = mix(skin, WHITE, 0.78)
        B([(bx + 1.9, cy, z + 0.7, 0.5), (bx + 3.0, cy, z + 0.6, 0.3)], skin)
        for q in (-1, 1):                                                     # the tail fin lies flat
            I.face([(bx + 2.9, cy, z + 0.75), (bx + 3.9, cy + q * 1.5, z + 0.72), (bx + 3.45, cy, z + 0.78)], mix(skin, ink, 0.12 if q > 0 else 0.0), lw=1.6)
        for q in (-1, 1):                                                     # side fins
            I.face([(bx - 1.3, cy + q * 0.95, z + 0.55), (bx - 0.2, cy + q * 2.05, z + 0.12), (bx + 0.35, cy + q * 1.95, z + 0.12), (bx - 0.1, cy + q * 0.95, z + 0.5)], mix(skin, ink, 0.1), lw=1.6)
        B([(hx - 0.7, cy, z + 0.85, 0.75), (hx + 0.7, cy, z + 0.95, 1.12), (bx - 1.0, cy, z + 0.95, 1.28), (bx + 0.6, cy, z + 0.9, 1.1), (bx + 1.8, cy, z + 0.75, 0.66)], skin)
        B([(hx + 0.4, cy, z + 1.1, 0.78), (bx - 1.0, cy, z + 1.18, 0.98), (bx + 0.7, cy, z + 1.08, 0.8), (bx + 1.7, cy, z + 0.95, 0.4)], belly, line=False)
        _inside(I, rng, bx - 0.05, cy, z + 1.62, 0.84, skin, mix(belly, acc, 0.3), rng.choice(["fish", "fish", "treasure", "crew", "town"]), cs)
        zf = z + 1.62
        M = [(hx + 0.35 + 0.62 * math.sin(math.pi * t), cy - 0.85 + 1.7 * t) for t in (i / 30 for i in range(31))]
        N = [(hx + 0.3 + 0.08 * math.sin(math.pi * t), cy + 0.85 - 1.7 * t) for t in (i / 30 for i in range(31))]
        I.face([(a, b, zf - 0.12) for a, b in M + N], "#7A1F3D", lw=1.6)
        n = 9
        for q in range(n):                                                    # rows of teeth
            t0, t1 = (q + 0.05) / n, (q + 0.95) / n
            f = lambda t, e: (hx + 0.35 + 0.62 * math.sin(math.pi * t) * e + 0.0, cy - 0.85 + 1.7 * t, zf - 0.12)
            I.face([f(t0, 1), f(t1, 1), ((lambda a: (a[0] - 0.2, a[1], a[2]))(f((t0 + t1) / 2, 1)))], WHITE, lw=0.7)
            g = lambda t: (hx + 0.3 + 0.08 * math.sin(math.pi * t), cy - 0.85 + 1.7 * t, zf - 0.12)
            I.face([g(t0), g(t1), ((lambda a: (a[0] + 0.18, a[1], a[2]))(g((t0 + t1) / 2)))], WHITE, lw=0.7)
        for v in (-0.5, 0.5):
            _pie_eye(I, hx - 0.25, cy + v, z + 1.62, 0.36, lid=mix(skin, ink, 0.1) if v < 0 else None)
        for q in range(3):
            for v in (-1, 1):
                I.line([(bx - 1.75 + 0.2 * q, cy + v * 0.95, z + 1.42), (bx - 1.7 + 0.2 * q, cy + v * 1.2, z + 1.12)], 2.8, mix(skin, ink, 0.55))

    def cat():
        pale = mix(skin, WHITE, 0.62)
        dk = mix(skin, ink, 0.28)
        def limbs(q):                                                         # q: the far side (-1) or the near side (1)
            sh = 0.05 if q < 0 else 0
            B([(bx + 1.0, cy + q * 0.9, z + 0.58, 0.52), (bx + 1.75, cy + q * 1.25, z + 0.85, 0.42), (bx + 2.2, cy + q * 1.3, z + 1.25, 0.36)], skin, sh)
            B([(bx + 2.25, cy + q * 1.3, z + 1.45, 0.38)], pale, sh)
            u, v = I.p(bx + 2.25, cy + q * 1.3, z + 1.62)
            for e in (-1, 0, 1):
                k.put(k.ell(u + 0.17 * e * I.s, v - (0.12 if e == 0 else 0.06) * I.s, 0.07 * I.s), "#FF8FA3")
            k.put(k.ell(u, v + 0.13 * I.s, 0.15 * I.s, 0.1 * I.s), "#FF8FA3")
            B([(bx - 1.35, cy + q * 0.85, z + 0.65, 0.4), (bx - 0.9, cy + q * 1.65, z + 0.55, 0.34)], skin, sh)
            B([(bx - 0.75, cy + q * 1.85, z + 0.6, 0.38)], pale, sh)
        limbs(-1)
        P = [(bx + 1.6 + 0.3 * j, cy + 0.9 * math.sin(j * 0.62), z + 0.4, 0.3 - 0.008 * j) for j in range(9)]
        B(P, skin, 0.05)
        for j in range(2, 9, 2):
            I.disc((P[j][0], P[j][1], P[j][2] + P[j][3]), 0.16, "z", dk, False)
        for v in (-1, 1):                                                     # ears
            I.face([(hx - 0.35, cy + v * 1.15, z + 1.1), (hx - 1.65, cy + v * 1.35, z + 1.25), (hx - 0.95, cy + v * 0.35, z + 1.35)], skin, lw=1.8)
            I.face([(hx - 0.6, cy + v * 1.05, z + 1.2), (hx - 1.38, cy + v * 1.18, z + 1.27), (hx - 0.92, cy + v * 0.55, z + 1.35)], "#FFB3C1", False)
        B([(hx, cy, z + 0.95, 1.22)], skin)
        for t in (-0.3, 0.0, 0.3):
            I.line([(hx - 1.05, cy + t, z + 1.5), (hx - 0.68, cy + t * 0.8, z + 1.72)], 4.2, dk)
        for v in (-0.5, 0.5):
            _pie_eye(I, hx - 0.25, cy + v, z + 1.68, 0.4)
        I.face([(hx + 0.28, cy - 0.15, z + 1.66), (hx + 0.28, cy + 0.15, z + 1.66), (hx + 0.46, cy, z + 1.62)], "#FF6F8E", lw=1.2)
        for v in (-1, 1):
            I.line([(hx + 0.46 + 0.2 * math.sin(math.pi * t), cy + v * 0.3 * t, z + 1.6) for t in (i / 12 for i in range(13))], 3.0)
            for q in range(3):
                I.line([(hx + 0.35 + 0.1 * q, cy + v * 0.62, z + 1.55), (hx + 0.25 + 0.24 * q, cy + v * 1.5, z + 1.3)], 1.8)
            I.disc((hx + 0.42, cy + v * 0.72, z + 1.42), 0.15, "z", "#FF9FB0", False)
        B([(bx - 1.2, cy, z + 0.8, 0.95), (bx, cy, z + 0.92, 1.2), (bx + 0.95, cy, z + 0.78, 0.98)], skin)
        B([(bx - 0.6, cy, z + 1.05, 0.9), (bx + 0.5, cy, z + 1.0, 0.88)], pale, line=False)
        _inside(I, rng, bx - 0.02, cy, z + 1.46, 0.86, skin, mix(pale, acc, 0.35), rng.choice(["fish", "fish", "stuffing", "garden", "space"]), cs)
        limbs(1)                                                              # nearer than the belly

    def dino():
        pale = mix(skin, "#FFF6C8", 0.65)
        sp = mix(skin, ink, 0.3)
        P = [(bx + 1.2 + 0.32 * j, cy + 0.55 * math.sin(j * 0.5), z + 0.75 - 0.05 * j, 0.78 - 0.075 * j) for j in range(9)]
        def limbs(q):                                                         # q: the far side (-1) or the near side (1)
            sh = 0.05 if q < 0 else 0
            B([(bx + 1.0, cy + q * 0.85, z + 0.6, 0.62), (bx + 1.9, cy + q * 1.45, z + 0.5, 0.42)], skin, sh)
            for t in (-0.25, 0.0, 0.25):
                B([(bx + 2.25, cy + q * 1.5 + t, z + 0.48, 0.17)], WHITE, sh)
            B([(bx - 1.2, cy + q * 0.95, z + 0.75, 0.28), (bx - 0.75, cy + q * 1.45, z + 0.7, 0.2)], skin, sh)      # very short arms
            for t in (-0.1, 0.1):
                B([(bx - 0.6, cy + q * 1.52 + t, z + 0.7, 0.09)], WHITE, sh)
        limbs(-1)
        B([(bx - 2.0, cy, z + 0.85, 0.75), (hx - 0.6, cy, z + 1.0, 1.02), (hx + 0.75, cy, z + 0.95, 1.12)], skin)
        for a, b, r_ in ((-0.9, 0.62, 0.14), (-1.15, 0.15, 0.1), (-0.95, -0.5, 0.13)):
            I.disc((hx + a, cy + b, z + 1.62), r_, "z", sp, False)
        for v in (-1, 1):
            B([(hx - 0.55, cy + v * 0.62, z + 1.5, 0.4)], skin)
            _pie_eye(I, hx - 0.5, cy + v * 0.62, z + 1.9, 0.37)
            I.disc((hx + 0.5, cy + v * 0.2, z + 1.84), 0.06, "z", ink, False)
        m = [(hx + 0.85 + 0.5 * math.sin(math.pi * t), cy - 0.95 + 1.9 * t, z + 1.68 - 0.3 * abs(2 * t - 1) ** 2) for t in (i / 30 for i in range(31))]
        I.line(m, 4.6)
        for q in range(1, 8):
            a = m[q * 30 // 8]
            I.face([(a[0], a[1] - 0.09, a[2]), (a[0], a[1] + 0.09, a[2]), (a[0] + 0.17, a[1], a[2] - 0.02)], WHITE, lw=0.7)
        B(P, skin)
        for q in range(7):                                                    # plates lie along both sides
            a, b, c_, r_ = P[min(8, q + 1)]
            I.face([(a - 0.16, b + r_ * 1.0, c_ - 0.1), (a + 0.16, b + r_ * 1.0, c_ - 0.1), (a + 0.05, b + r_ * 1.0 + 0.32, c_ - 0.3)], cs[1 if skin != "#FF8A5C" else 2], lw=1.0)
        B([(bx - 1.2, cy, z + 0.85, 0.95), (bx, cy, z + 0.98, 1.24), (bx + 1.0, cy, z + 0.85, 1.05)], skin)
        B([(bx - 0.9, cy, z + 1.08, 0.8), (bx + 0.6, cy, z + 1.08, 0.92), (bx + 1.7, cy + 0.12, z + 0.95, 0.5)], pale, line=False)
        _inside(I, rng, bx - 0.02, cy, z + 1.52, 0.86, skin, mix(pale, acc, 0.3), rng.choice(["town", "town", "garden", "crew", "clock"]), cs)
        limbs(1)                                                              # nearer than the belly

    I.add((tx, ty, tz, tx + tw, ty + td, tz + 2.5), {"shark": shark, "cat": cat, "dino": dino, "frog": frog, "teddy": teddy, "octopus": octopus, "clown": clown}[who])

    person = lambda x, y, z_=0.0, pose=None: _worker(I, rng, x, y, z_, 0.8, look, pose)
    I.abox(5.4 if not melt else 7.1, 7.05, 0, 2.4, 0.85, 1.5, mix(floor, WHITE, 0.25))
    x0 = 7.8 if not melt else 9.5
    for q in range(6):
        I.abox(x0 + q * 0.26, 7.05, 0, 0.26, 0.85, 1.5 - (q + 1) * 0.215, mix(floor, WHITE, 0.25))
    person(x0 - 1.9, 7.4, 1.5, "point")
    person(x0 - 0.8, 7.5, 1.5, "board")
    person(x0 + 0.65, 7.45, 0.86, "carry")
    # a trolley with instruments of the right size for a giant
    I.abox(0.8, 0.7, 0.35, 3.6, 1.2, 0.18, steel)
    for x in (1.0, 4.1):
        for y in (0.85, 1.75):
            I.add((x - 0.05, y - 0.05, 0, x + 0.05, y + 0.05, 0.35), lambda x=x, y=y: I.line([(x, y, 0), (x, y, 0.35)], 4.0))

    def tools():
        z_ = 0.54
        I.box(1.1, 0.85, z_, 1.5, 0.16, 0.1, acc)
        I.face([(2.6, 0.83, z_ + 0.1), (3.5, 0.93, z_ + 0.1), (2.6, 1.03, z_ + 0.1)], "#EEF3F8")
        for v in (0, 0.26):
            I.line([(1.2, 1.28 + v, z_), (2.5, 1.4, z_), (3.4, 1.52 - v * 0.9, z_)], 7.0)
            I.line([(1.2, 1.28 + v, z_), (2.5, 1.4, z_), (3.4, 1.52 - v * 0.9, z_)], 4.6, steel)
        I.disc((2.5, 1.41, z_ + 0.01), 0.08, "z", ink)
    I.add((0.9, 0.8, 0.53, 4.3, 1.8, 0.7), tools)
    I.abox(0.7, 7.2, 0, 1.3, 1.1, 0.7, table)

    def scr():
        I.box(0.8, 7.5, 0.7, 1.1, 0.14, 0.78, dark)
        I.face([(0.88, 7.64, 0.78), (1.82, 7.64, 0.78), (1.82, 7.64, 1.4), (0.88, 7.64, 1.4)], space, lw=0.6)
        I.line([(0.94 + 0.1 * j, 7.64, 1.08 + 0.2 * (0, 0, 0.3, 1, -0.9, 0.2, 0, 0, 0)[j]) for j in range(9)], 2.0, "#FF6F8E")
    I.add((0.8, 7.5, 0.7, 1.9, 7.64, 1.5), scr)
    for q, (x, y) in enumerate(((10.6, 0.9), (11.6, 1.0), (11.1, 1.9))):      # jars
        def jar(x=x, y=y, c=cs[(q + 1) % 6], h=(1.1, 0.8, 0.6)[q]):
            I.tube((x, y, 0), 0.4, h, "z", mix(c, WHITE, 0.45), cap=mix(c, WHITE, 0.7))
            I.tube((x, y, h), 0.32, 0.16, "z", dark)
            u, v = I.p(x, y, h * 0.5)
            for j in range(3):
                k.put(k.ell(u + (0.14 * (-1) ** j) * I.s, v + (0.2 - 0.2 * j) * I.s, 0.08 * I.s), c)
        I.add((x - 0.4, y - 0.4, 0, x + 0.4, y + 0.4, 1.3), jar)
    _lamp(I, 0.8, 4.6, 0, 2.6, acc, glow)
    _props(I, rng, who, skin, cs, (bg, floor, ink, table, acc, glow, space, steel, dark), look, lift, bx if who != "octopus" else hx + 0.15, cy)
    _ladder(I, 3.6, ty + td, 0, 0.85, "#FFC93C")
    for x, y, p in ((5.4, 1.75, "board"), (7.7, 1.8, "stand"), (0.9, 5.9, "walk"), (2.9, 7.6, "board"), (3.4, 8.4, "carry"), (10.9, 7.9, "point"), (11.7, 6.3, "up"), (11.6, 3.8, "board"), (11.9, 4.7, "stand"), (2.1, 8.6, "walk"), (6.6, 8.5, "stand"), (9.4, 0.8, "point"), (11.9, 8.3, "carry"), (4.9, 0.8, "walk")):
        person(x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.1, 0.1), 0, p)
    for x, y, s in ((11.4, 7.2, 0.5), (11.0, 5.4, 0.6)):
        _crate(I, rng, x, y, 0, s, [acc, table, spot])
    I.flush()
    seal(doc, W, H)
    T = {"shark": ("Giant Shark On The Table Of A Tiny Harbor Crew, Fish And Lost Things Inside Its Belly, Isometric Sea Laboratory, Funny Surreal Cartoon Illustration", "Giant Shark Lab", ["Giant Shark In The Lab", "Inside A Shark Belly", "Isometric Sea Laboratory"], "A tiny crew has opened a giant friendly shark to see what it swallowed.", ["shark", "fish", "sea", "ocean", "marine", "crew"]),
         "cat": ("Giant Cat At The Tiny Veterinary Clinic, Surprise Inside The Belly, Vets With Ladders And Tools, Isometric Pet Hospital Cartoon Illustration", "Giant Cat Clinic", ["Giant Cat At The Vet", "Tiny Veterinary Clinic", "Isometric Pet Hospital"], "Tiny vets look after a giant cat and find a surprise in its belly.", ["cat", "vet", "pet", "veterinary", "clinic", "animal"]),
         "dino": ("Giant Dinosaur Studied By Tiny Explorers, A Little Town Hidden In Its Belly, Isometric Science Laboratory, Surreal Cartoon Illustration", "Giant Dinosaur Lab", ["Giant Dinosaur In The Lab", "Tiny Explorers And Dino", "Isometric Dinosaur Science"], "Tiny explorers study a giant dinosaur and find something odd inside.", ["dinosaur", "dino", "science", "explorer", "museum", "prehistoric"]),
         "frog": ("Giant Frog Examined By Tiny Scientists, Funny Biology Class Dissection With Surprise Inside The Belly, Isometric Laboratory Cartoon Illustration", "Giant Frog Lab", ["Giant Frog In The Lab", "Tiny Scientists Biology Class", "Isometric Frog Laboratory"], "Tiny scientists have opened a giant friendly frog and find something odd in its belly.", ["frog", "biology", "dissection", "science class", "education"]),
         "teddy": ("Giant Teddy Bear In Repair At A Tiny Toy Hospital, Stuffing And Stitches, Isometric Workshop, Cute Surreal Cartoon Illustration", "Teddy Bear Hospital", ["Giant Teddy Bear Hospital", "Toy Repair Workshop", "Isometric Teddy Surgery"], "Tiny doctors mend a giant teddy bear and put its stuffing back.", ["teddy bear", "toy", "hospital", "repair", "stuffing", "cute", "healthcare"]),
         "octopus": ("Giant Octopus Explored By A Tiny Crew, Sunken Treasure Inside Its Head, Isometric Laboratory With Ladders And Tools, Surreal Cartoon Illustration", "Giant Octopus Lab", ["Giant Octopus In The Lab", "Treasure Inside An Octopus", "Isometric Sea Creature"], "A tiny crew opens a giant octopus and finds sunken treasure.", ["octopus", "sea", "treasure", "kraken", "marine", "adventure"]),
         "clown": ("Giant Melting Clown On The Operating Table, Tiny Doctors Find Candy Inside, Colorful Drips And Puddles, Isometric Surreal Cartoon Illustration", "Giant Clown Surgery", ["Giant Clown Surgery", "Candy Inside A Clown", "Isometric Clown Hospital"], "Tiny doctors look into a giant clown; its colours drip off the table.", ["clown", "circus", "candy", "melting", "hospital", "funny"])}[who]
    return doc, _out(who + "_lab", T[1], T[0], T[2], T[3], T[4] + ["laboratory", "isometric", "tiny people", "surreal", "cartoon", "doctors", "teamwork"], [skin, acc, floor, table], bg)


def frog_lab(rng, W, H, pal=None):
    return _creature_lab(rng, W, H, "frog")


def teddy_lab(rng, W, H, pal=None):
    return _creature_lab(rng, W, H, "teddy")


def octopus_lab(rng, W, H, pal=None):
    return _creature_lab(rng, W, H, "octopus")


def shark_lab(rng, W, H, pal=None):
    return _creature_lab(rng, W, H, "shark")


def cat_lab(rng, W, H, pal=None):
    return _creature_lab(rng, W, H, "cat")


def dino_lab(rng, W, H, pal=None):
    return _creature_lab(rng, W, H, "dino")


def clown_lab(rng, W, H, pal=None):
    return _creature_lab(rng, W, H, "clown")


def ufo_teardown(rng, W, H, pal=None):
    bg, floor, ink, body, two, acc, glow, coats, pants = _colors(rng, SHOP)
    w, d = 11.0, 10.0
    doc, k, I, X, Y = _stage(rng, W, H, bg, floor, ink, w, d, 4.6)
    _backdrop(rng, k, X, Y, bg, ink, [body, two, acc])
    k.put(k.poly([I.p(-0.5, -0.5, -0.9), I.p(w + 0.6, -0.5, -0.9), I.p(w + 0.6, d + 0.6, -0.9), I.p(-0.5, d + 0.6, -0.9)]), mix(bg, ink, 0.22))
    _grid_floor(I, w, d, floor, mix(floor, ink, 0.16))
    steel, dark = mix("#C4CCD8", body, 0.12), mix(ink, "#C4CCD8", 0.28)
    look = (coats, pants, two, SKINS)
    cx, cy = 5.4, 5.2
    k.put(k.poly([I.p(*q) for q in I.ring((cx + 0.2, cy + 0.2, 0.0), 3.55, "z", 80)]), mix(floor, ink, 0.3))
    for q, c in enumerate((acc, two, body, glow)):
        _cable(I, [(cx - 1.5 + q * 0.4, cy + 2.4, 0), (cx - 2.0 + q * 0.3, cy + 3.3, 0), (2.6 + q * 0.2, 8.6 + 0.12 * q, 0), (1.6, 8.7 - 0.1 * q, 0)], c)

    def base():                                                               # the lower dish with the engine in it
        for a in (0.4, 2.5, 4.6):
            I.line([(cx + 1.9 * math.cos(a), cy + 1.9 * math.sin(a), 0.7), (cx + 2.3 * math.cos(a), cy + 2.3 * math.sin(a), 0)], 7.0)
        I.tube((cx, cy, 0.35), 1.6, 0.55, "z", mix(body, ink, 0.12), r2=3.1)
        I.tube((cx, cy, 0.9), 3.1, 0.2, "z", two, cap=mix(body, WHITE, 0.2))
        I.disc((cx, cy, 1.1), 2.65, "z", mix(dark, ink, 0.3))
        J = type(I)(k, I.cx, I.cy, I.s, ink, I.lw)
        J.way, J.floor = I.way, dark
        for q in range(8):
            a = TAU * q / 8 + 0.2
            x, y = cx + 2.05 * math.cos(a), cy + 2.05 * math.sin(a)
            if q % 2:
                J.atube((x, y, 1.1), 0.3, 0.5, "z", (acc, two)[q // 2 % 2], cap=glow)
            else:
                J.add((x - 0.42, y - 0.42, 1.1, x + 0.42, y + 0.42, 1.35), lambda x=x, y=y, q=q: _gear(J, x, y, 1.12, 0.42, 0.16, (steel, body, two, acc)[q // 2]))
        J.atube((cx, cy, 1.1), 0.95, 0.35, "z", steel)
        J.atube((cx, cy, 1.45), 0.7, 0.25, "z", two)
        J.add((cx - 0.6, cy - 0.6, 1.7, cx + 0.6, cy + 0.6, 2.6), lambda: J.blob([(cx, cy, 2.0, 0.52)], glow))
        J.flush()
        for q in range(6):
            a = TAU * q / 6 + 0.5
            _cable(I, [(cx + 0.75 * math.cos(a), cy + 0.75 * math.sin(a), 1.65), (cx + 1.3 * math.cos(a + 0.25), cy + 1.3 * math.sin(a + 0.25), 1.75), (cx + 1.95 * math.cos(a + 0.3), cy + 1.95 * math.sin(a + 0.3), 1.45)], (two, acc, body)[q % 3], 2.4)
    I.add((cx - 3.1, cy - 3.1, 0, cx + 3.1, cy + 3.1, 2.55), base)
    hz = 3.55

    def hull():                                                               # the upper half on the hook, its pilot still at the wheel
        for a in (0.2, 2.3, 4.4):
            I.line([(cx + 1.5 * math.cos(a), cy + 1.5 * math.sin(a), hz + 0.85), (cx, cy, hz + 3.0)], 1.6)
        I.tube((cx, cy, hz - 0.12), 3.1, 0.16, "z", two)
        I.tube((cx, cy, hz + 0.04), 3.1, 0.85, "z", body, r2=1.45)
        for q in range(12):
            a = TAU * q / 12 + 0.1
            if math.cos(a) + math.sin(a) > -0.7:
                x, y = cx + 2.45 * math.cos(a), cy + 2.45 * math.sin(a)
                I.disc((x, y, hz + 0.4), 0.22, "z", glow if q % 2 else acc)
        # the pilot under the glass
        c = "#8BD450" if luminance(bg) < 0.6 or True else acc
        I.blob([(cx, cy, hz + 1.0, 0.5), (cx, cy, hz + 1.75, 0.62)], c)
        u, v = I.p(cx, cy, hz + 1.85)
        for z_ in (-1, 1):
            E = k.ell(u + z_ * 0.27 * I.s, v, 0.22 * I.s, 0.34 * I.s)
            k.put(_off(E, I.lw * k.U * 0.7), ink)
            k.put(E, WHITE)
            pu, pv = u + z_ * 0.27 * I.s + 0.03 * I.s, v + 0.07 * I.s
            k.put(k.poly([(pu, pv)] + [(pu + 0.14 * I.s * math.cos(t), pv + 0.22 * I.s * math.sin(t)) for t in (-0.75 + 0.36 + (TAU - 0.72) * i / 40 for i in range(41))]), ink)
        k.put(k.ell(u, v + 0.52 * I.s, 0.1 * I.s, 0.13 * I.s), ink)
        uu, vv = I.p(cx, cy, hz + 0.95)
        D = k.poly([(uu + 1.55 * I.s * math.cos(t), vv + (1.95 if math.sin(t) < 0 else 0.8) * I.s * math.sin(t)) for t in (TAU * i / 80 for i in range(80))])
        k.put(_clip(_off(D, I.lw * k.U), _off(D, -I.lw * k.U), SUB), ink)
        for a, b, e in ((3.6, 4.35, 0.1), (4.5, 4.62, 0.1)):
            k.put(pen(k, [(uu + 1.36 * I.s * math.cos(t), vv + 1.74 * I.s * math.sin(t)) for t in (a + (b - a) * i / 14 for i in range(15))], e * I.s), WHITE)
        I.tube((cx, cy, hz + 0.86), 1.5, 0.0001, "z", two, cap=two) if False else None
    I.add((cx - 3.1, cy - 3.1, hz - 0.12, cx + 3.1, cy + 3.1, hz + 3.0), hull)
    _crane(I, cx, 0.9, hz + 3.1, cy - 0.9, two, hz + 3.0, dark)
    person = lambda x, y, z=0.0, pose=None: _worker(I, rng, x, y, z, 0.8, look, pose)
    person(cx + 0.9, cy + 2.7, 1.1, "point")
    person(cx + 2.75, cy + 0.6, 1.1, "up")
    person(cx - 1.4, cy + 2.35, 1.1, "board")
    _ladder(I, cx + 1.6, cy + 2.9, 0, 1.1, acc)
    for x, y, p in ((1.1, 1.6, "board"), (2.4, 1.0, "carry"), (1.0, 5.4, "walk"), (9.7, 3.0, "point"), (9.9, 6.4, "up"), (8.9, 9.0, "carry"), (6.6, 9.2, "stand"), (3.7, 9.4, "walk"), (10.3, 8.4, "board"), (8.9, 1.2, "walk"), (0.8, 7.2, "stand")):
        person(x + rng.uniform(-0.1, 0.1), y + rng.uniform(-0.1, 0.1), 0, p)
    I.abox(0.7, 8.2, 0, 1.0, 0.9, 0.7, dark)

    def scr():
        I.box(0.75, 8.4, 0.7, 0.9, 0.14, 0.6, steel)
        I.face([(0.82, 8.54, 0.76), (1.58, 8.54, 0.76), (1.58, 8.54, 1.24), (0.82, 8.54, 1.24)], acc, lw=0.7)
        I.line([(0.88, 8.54, 0.9), (1.05, 8.54, 1.1), (1.2, 8.54, 0.95), (1.35, 8.54, 1.15), (1.52, 8.54, 1.0)], 1.8, WHITE)
    I.add((0.75, 8.4, 0.7, 1.65, 8.54, 1.3), scr)
    for x, y, s in ((9.6, 0.6, 0.8), (10.2, 1.6, 0.5), (0.6, 3.3, 0.6), (0.7, 0.6, 0.5), (9.9, 4.5, 0.6)):
        _crate(I, rng, x, y, 0, s, [two, acc, "#D9A066"])
    for x, y in ((3.0, 0.7), (7.8, 9.4), (10.5, 7.4), (1.7, 9.5), (9.0, 7.7)):
        _cone(I, x, y, 0, "#FF7A2F")
    for i, (x, y, r) in enumerate(((8.7, 8.0, 0.36), (9.3, 7.0, 0.24), (2.0, 4.2, 0.26))):
        I.add((x - r, y - r, 0, x + r, y + r, 0.14), lambda x=x, y=y, r=r, i=i: _gear(I, x, y, 0, r, 0.13, (steel, two, acc)[i]))
    _lamp(I, 0.6, 2.3, 0, 2.4, two, glow)
    _lamp(I, 7.6, 0.7, 0, 2.4, acc, glow)
    I.flush()
    seal(doc, W, H)
    title = "Flying Saucer Taken Apart By Tiny Engineers, Isometric UFO Workshop With Open Engine, Crane, Gears And Surprised Alien Pilot, Funny Sci-Fi Illustration"
    return doc, _out("ufo_teardown", "UFO Teardown", title, ["UFO Teardown Workshop", "Tiny Engineers And Flying Saucer", "Isometric Alien Ship Repair"], "A crane lifts the top off a flying saucer while a tiny crew studies its engine.", ["ufo", "flying saucer", "alien", "engine", "teardown", "isometric", "workshop", "engineers", "sci-fi", "crane", "gears", "tiny people", "reverse engineering"], [body, two, acc, floor], bg)


# ---------------------------------------------------------------- rolls of clay
CLAY = [("#060708", ["#FF2A3C", "#2B4DFF", "#FFD21F", "#1FD36B", "#FF8AC8", "#B52BFF", "#FF7A1F"]), ("#FFF3E0", ["#FF4B4B", "#2E6BFF", "#FFC21F", "#12B886", "#FF7AB8", "#7A3FF2"]), ("#1B1464", ["#FF5C8A", "#FFD23F", "#2EE6C8", "#FF8A3D", "#C6B4FF", "#FFFFFF"]), ("#FFC9DD", ["#E6123C", "#FF7A1F", "#7A2BFF", "#0FA3B1", "#FFFFFF", "#FFD21F"]), ("#0E3B34", ["#FFB627", "#FF5A5F", "#F7F3E3", "#4ED6A0", "#FF9AC1"])]


def clay_noodles(rng, W, H, pal=None):
    bg, cs = _colors(rng, CLAY)
    doc, k, X, Y, m = _start(W, H, bg, mix(bg, "#000000", 0.6))
    kind = rng.choice(["letters", "letters", "loops"])
    J = []                                                                    # strokes with their colours
    if kind == "letters":
        n = rng.choice([1, 1, 2, 3]) if X >= Y else rng.choice([1, 2])
        rows = 1 if n < 3 and X >= Y else 2 if X >= Y else 3 if n == 2 else 2
        if X >= Y * 1.3 and n < 3:
            n += 1
        pool = [c for c in ALL if c not in "I1!?#&.,QWMX0"]
        w, h = X * 0.9 / n, Y * 0.86 / rows
        s = min(w / 0.95, h / 1.15)
        tilt = rng.choice([0.0, 0.18, 0.18])
        for j in range(rows):
            for i in range(n):
                g = ALL[rng.choice(pool)]
                gw = max(a for q in g for a, _ in q)
                x0, y0 = X * 0.05 + (i + 0.5) * w - gw * s / 2, Y * 0.07 + (j + 0.5) * h - s / 2
                for q in g:
                    P = [(x0 + a * s + tilt * (0.5 - b) * s, y0 + b * s) for a, b in q]
                    cut = [P]
                    L = sum(math.dist(a, b) for a, b in zip(P, P[1:]))
                    if L > 1.5 * s and len(P) > 12:                            # long strokes change colour half way
                        z = rng.randint(len(P) * 2 // 5, len(P) * 3 // 5)
                        cut = [P[:z + 1], P[z:]]
                    J += cut
        t = s * rng.uniform(0.13, 0.17)
    else:
        t = rng.uniform(0.05, 0.075)
        for _ in range(int(12 * X * Y) + 3):
            x, y, a = rng.uniform(0.1, X - 0.1), rng.uniform(0.1, Y - 0.1), rng.uniform(0, TAU)
            turn, P = rng.uniform(-3, 3), []
            c1, c2 = rng.uniform(3, 6), rng.uniform(0, 6)
            for i in range(70):
                P.append((x, y))
                a += (turn + 5 * math.sin(c1 * i / 22 + c2)) * 0.016 * 2.2
                x, y = x + 0.0155 * math.cos(a), y + 0.0155 * math.sin(a)
            J.append(P)
    rng.shuffle(J) if kind == "loops" else None
    last, done = None, []
    for P in J:
        c = rng.choice([q for q in cs if q != last and abs(luminance(q) - luminance(bg)) > 0.06])
        last = c
        D = [0]
        for a, b in zip(P, P[1:]):
            D.append(D[-1] + math.dist(a, b))
        if D[-1] < 1e-6:
            continue
        Q, j = [], 0                                                          # even steps
        N = max(8, int(D[-1] / (t * 0.12)))
        for i in range(N + 1):
            g = D[-1] * i / N
            while j < len(D) - 2 and D[j + 1] < g:
                j += 1
            f = (g - D[j]) / max(1e-9, D[j + 1] - D[j])
            Q.append((P[j][0] + (P[j + 1][0] - P[j][0]) * f, P[j][1] + (P[j + 1][1] - P[j][1]) * f))
        for _ in range(3 if kind == "letters" else 12):
            Q = [Q[0]] + [((a[0] + 2 * b[0] + e[0]) / 4, (a[1] + 2 * b[1] + e[1]) / 4) for a, b, e in zip(Q, Q[1:], Q[2:])] + [Q[-1]]
        st = D[-1] / N

        def roll(S, whole, own):
            """A length of clay with the light on it, after its shadow has fallen on everything below."""
            for z, v in ((1.36, 0.16), (1.22, 0.3), (1.1, 0.46)):
                R = pen(k, [(a_ + t * 0.05, b_ + t * 0.1) for a_, b_ in S], t * z, False, whole)
                if own:
                    R = _clip(R, own, SUB)
                left = R
                for U, uc in reversed(done):
                    if not left:
                        break
                    I_ = _clip(left, U, AND)
                    if I_:
                        k.put(I_, mix(uc, "#0A0418", v))
                        left = _clip(left, U, SUB)
                if left:
                    k.put(left, mix(bg, "#0A0418" if luminance(bg) > 0.1 else "#000000", v * 0.7))
            for z in range(12):
                f = z / 11
                off = t * 0.21 * f
                col = mix(mix(c, "#1A0A3A", 0.5), c, min(1, f * 2.2)) if f < 0.45 else mix(c, WHITE, (f - 0.45) * 0.6)
                k.put(pen(k, [(a_ - off * 0.8, b_ - off) for a_, b_ in S], max(0.05 * t, t * (1 - f) ** 0.62), False, whole), col)
            k.put(pen(k, [(a_ - t * 0.17, b_ - t * 0.21) for a_, b_ in S], t * 0.07, False, whole), mix(c, WHITE, 0.78))
        body = pen(k, Q, t)
        roll(Q, True, None)
        done.append((body, c))
        far, i = int(1.7 * t / st), 0
        while i < len(Q):                                                     # where it passes over itself
            q_ = [(math.dist(Q[i], Q[z]), z) for z in range(0, i - far, 2)]
            if q_ and min(q_)[0] < 0.45 * t:
                e = int(1.15 * t / st)
                lo, hi = max(0, i - e), min(len(Q) - 1, i + e)
                roll(Q[lo:hi + 1], False, pen(k, Q[max(0, lo - 2 * e):min(len(Q), hi + 2 * e)], t * 1.01))
                i += 2 * e
            i += 1
    title = "Glossy Clay Noodles Twisting Into Letters, Colorful Plasticine Typography, Playful 3D Tube Lettering Art, Handmade Modeling Clay Look" if kind == "letters" else "Tangle Of Glossy Clay Noodles In Bright Colors, Playful Plasticine Loops, Rounded 3D Tubes, Handmade Modeling Clay Abstract Background"
    return doc, _out("clay_noodles", "Clay Noodles", title, ["Colorful Clay Letters", "Plasticine Tube Art", "Playful 3D Lettering"], "Glossy rolls of coloured clay bend over each other into letters and loops.", ["clay", "plasticine", "3d", "tubes", "lettering", "typography", "playful", "glossy", "handmade", "kids"], cs, bg)


# ---------------------------------------------------------------- a wall of signs
GLYPH = [("#F6F6F4", "#0B0B0B", ["#F50A73", "#08A6A6", "#FFF01F", "#94C21F"]), ("#FFF2D6", "#1A1030", ["#FF4B33", "#2E6BFF", "#FFC21F", "#12B886"]), ("#0C0C10", "#F6F2E8", ["#FF2E7E", "#19D3C5", "#FFE03D", "#8A5CFF"]), ("#FFD21F", "#141414", ["#FF3B30", "#FFFFFF", "#0FA3B1", "#FF8AC8"]), ("#F9C9D9", "#2A0B2E", ["#E6123C", "#FFFFFF", "#3B2FCB", "#FFB000"])]


def glyph_wall(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, GLYPH)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    kind = rng.choice(["full", "full", "round", "diamond"])
    n = rng.choice([5, 6, 7])
    rows = max(3, round(Y * n * 0.95))
    pad = 0.05
    h = (Y - 2 * pad) / rows
    w0 = h * 0.86
    t = h * 0.085
    A = lambda cx, cy, r, a, b, q=1.0: [(cx + r * math.cos(a + (b - a) * i / 72), cy + q * r * math.sin(a + (b - a) * i / 72)) for i in range(73)]
    C = lambda cx, cy, r, q=1.0: A(cx, cy, r, 0, TAU, q)
    pi = math.pi
    # every sign: width, lines, spots of colour, all in a box 1 high; the strip above 0.2 belongs to the accent marks
    S = {
        "eye": (1.1, [A(0.55, 0.78, 0.5, pi * 1.12, pi * 1.88, 0.8), A(0.55, 0.42, 0.5, pi * 0.12, pi * 0.88, 0.8), C(0.55, 0.6, 0.16)], [(C(0.55, 0.6, 0.16), 0)]),
        "house": (1.0, [[(0.0, 0.58), (0.5, 0.26), (1.0, 0.58)], [(0.14, 0.52), (0.14, 1.0), (0.86, 1.0), (0.86, 0.52)], C(0.5, 0.72, 0.13)], [([(0.14, 0.52), (0.5, 0.29), (0.86, 0.52), (0.86, 1.0), (0.14, 1.0)], 0), (C(0.5, 0.72, 0.13), 1)]),
        "man": (0.9, [C(0.45, 0.34, 0.12), [(0.45, 0.46), (0.45, 0.72)], [(0.05, 0.42), (0.18, 0.6), (0.72, 0.6), (0.85, 0.42)], [(0.12, 1.0), (0.45, 0.72), (0.78, 1.0)]], [([(0.12, 1.0), (0.45, 0.72), (0.78, 1.0)], 0)]),
        "arch": (0.7, [[(0.05, 1.0), (0.05, 0.55)] + A(0.35, 0.55, 0.3, pi, TAU) + [(0.65, 0.55), (0.65, 1.0)], [(0.05, 1.0), (0.65, 1.0)]], [([(0.05, 1.0), (0.05, 0.55)] + A(0.35, 0.55, 0.3, pi, TAU) + [(0.65, 1.0)], 0)]),
        "ghost": (0.8, [[(0.08, 0.98), (0.08, 0.58)] + A(0.4, 0.58, 0.32, pi, TAU) + [(0.72, 0.58), (0.72, 0.98), (0.56, 0.86), (0.4, 0.98), (0.24, 0.86), (0.08, 0.98)], [(0.3, 0.55), (0.3, 0.66)], [(0.5, 0.55), (0.5, 0.66)]], [([(0.08, 0.98), (0.08, 0.58)] + A(0.4, 0.58, 0.32, pi, TAU) + [(0.72, 0.98), (0.56, 0.86), (0.4, 0.98), (0.24, 0.86)], 0)]),
        "stripe": (1.0, [[(0.0, 1.0), (0.42, 0.3), (0.72, 0.3), (0.3, 1.0), (0.0, 1.0)], [(0.95, 0.3), (0.55, 1.0), (0.95, 1.0), (0.95, 0.3)]], [([(0.0, 1.0), (0.42, 0.3), (0.72, 0.3), (0.3, 1.0)], 0)]),
        "cup": (0.95, [[(0.05, 0.35), (0.9, 0.35)], [(0.05, 0.35)] + A(0.475, 0.35, 0.42, pi, 0) + [(0.9, 0.35)], [(0.475, 0.77), (0.475, 1.0)], [(0.2, 1.0), (0.75, 1.0)]], [(A(0.475, 0.35, 0.42, pi, 0), 0)]),
        "drum": (0.85, [[(0.06, 0.34), (0.8, 0.34), (0.8, 1.0), (0.06, 1.0), (0.06, 0.34)], [(0.06, 0.68), (0.8, 0.68)], C(0.43, 0.68, 0.11)], [([(0.06, 0.68), (0.8, 0.68), (0.8, 1.0), (0.06, 1.0)], 0), (C(0.43, 0.68, 0.11), -1)]),
        "fish": (1.1, [[(0.05, 0.36), (0.05, 0.94), (0.38, 0.65), (0.05, 0.36)], A(0.7, 0.65, 0.33, -pi * 0.9, pi * 0.9, 0.95), C(0.78, 0.58, 0.05)], [(C(0.7, 0.65, 0.33, 0.95), 0)]),
        "leaf": (0.75, [A(0.62, 0.62, 0.55, pi * 0.78, pi * 1.22) , A(-0.27 + 0.4, 0.62, 0.55, -pi * 0.22, pi * 0.22), [(0.375, 0.3), (0.375, 1.0)]], [(A(0.62, 0.62, 0.55, pi * 0.78, pi * 1.22) + A(0.13, 0.62, 0.55, -pi * 0.22, pi * 0.22), 0)]),
        "guitar": (0.7, [C(0.35, 0.82, 0.21), C(0.35, 0.54, 0.14), [(0.35, 0.7), (0.35, 0.2)]], [(C(0.35, 0.82, 0.21), 0), (C(0.35, 0.54, 0.14), 0)]),
        "scroll": (0.8, [[(0.1, 1.0), (0.1, 0.5)] + [(0.4 + (0.3 - 0.0085 * i) * math.cos(pi + i * 0.32), 0.52 + (0.26 - 0.0075 * i) * math.sin(pi + i * 0.32)) for i in range(27)], [(0.7, 0.45), (0.7, 1.0)], C(0.35, 0.92, 0.03)], []),
        "mask": (1.1, [[(0.06, 0.34), (1.04, 0.34)], [(0.06, 0.34), (0.16, 0.8)] + A(0.55, 0.72, 0.4, pi * 0.88, pi * 0.12, 0.75) + [(1.04, 0.34)], C(0.35, 0.55, 0.09), C(0.75, 0.55, 0.09), [(0.4, 0.84), (0.7, 0.84)]], [(C(0.35, 0.55, 0.09), 0), (C(0.75, 0.55, 0.09), 0)]),
        "gem": (0.75, [[(0.375, 0.3), (0.7, 0.62), (0.375, 1.0), (0.05, 0.62), (0.375, 0.3)], [(0.05, 0.62), (0.7, 0.62)]], [([(0.05, 0.62), (0.7, 0.62), (0.375, 1.0)], 0)]),
        "ladder": (0.7, [[(0.1, 0.3), (0.1, 1.0)], [(0.6, 0.3), (0.6, 1.0)], [(0.1, 0.45), (0.6, 0.45)], [(0.1, 0.64), (0.6, 0.64)], [(0.1, 0.83), (0.6, 0.83)]], [([(0.1, 0.64), (0.6, 0.64), (0.6, 0.83), (0.1, 0.83)], 0)]),
        "wheel": (0.95, [C(0.475, 0.65, 0.35), C(0.475, 0.65, 0.1), [(0.23, 0.4), (0.41, 0.58)], [(0.54, 0.72), (0.72, 0.9)]], [(C(0.475, 0.65, 0.35), 0), (C(0.475, 0.65, 0.1), -1)]),
        "snake": (0.9, [A(0.25, 0.48, 0.17, pi, TAU) + A(0.59, 0.48, 0.17, pi, 0) + [(0.76, 0.3)], [(0.08, 0.48), (0.08, 1.0)], A(0.45, 1.0, 0.22, pi, TAU)], [(A(0.45, 1.0, 0.22, pi, TAU), 0)]),
        "tree": (0.9, [[(0.45, 1.0), (0.45, 0.3)], [(0.1, 0.52), (0.45, 0.3), (0.8, 0.52)], [(0.05, 0.78), (0.45, 0.52), (0.85, 0.78)], [(0.25, 1.0), (0.65, 1.0)]], [([(0.05, 0.78), (0.45, 0.52), (0.85, 0.78)], 0)]),
        "flower": (0.95, [C(0.475, 0.48, 0.17), C(0.25, 0.76, 0.17), C(0.7, 0.76, 0.17), C(0.475, 0.66, 0.08)], [(C(0.475, 0.48, 0.17), 0), (C(0.25, 0.76, 0.17), 0), (C(0.7, 0.76, 0.17), 0), (C(0.475, 0.66, 0.08), -1)]),
        "boat": (1.05, [[(0.02, 0.72), (1.02, 0.72)], [(0.02, 0.72), (0.2, 1.0), (0.84, 1.0), (1.02, 0.72)], [(0.5, 0.72), (0.5, 0.26), (0.86, 0.6), (0.5, 0.6)]], [([(0.02, 0.72), (0.2, 1.0), (0.84, 1.0), (1.02, 0.72)], 0), ([(0.5, 0.26), (0.86, 0.6), (0.5, 0.6)], 1)]),
        "arrow": (0.8, [[(0.06, 0.32), (0.74, 0.32), (0.74, 1.0)], [(0.74, 0.32), (0.06, 1.0)], [(0.06, 0.56), (0.06, 0.78)], [(0.28, 1.0), (0.5, 1.0)]], []),
        "key": (0.6, [C(0.3, 0.46, 0.17), [(0.3, 0.63), (0.3, 1.0), (0.54, 1.0)], [(0.3, 0.84), (0.46, 0.84)]], [(C(0.3, 0.46, 0.17), 0)]),
        "comb": (0.75, [[(0.06, 0.32), (0.7, 0.32)]] + [[(0.06 + 0.16 * i, 0.32), (0.06 + 0.16 * i, 1.0 - 0.12 * (i % 2))] for i in range(5)], []),
        "heart": (0.95, [[(0.475 + 0.0265 * 16 * math.sin(a) ** 3, 0.62 - 0.0225 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (TAU * i / 60 for i in range(61))]], [([(0.475 + 0.0265 * 16 * math.sin(a) ** 3, 0.62 - 0.0225 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (TAU * i / 60 for i in range(60))], 0)]),
    }
    TOP = {"dots": lambda w: [[(w * (i + 0.5) / 4, 0.08), (w * (i + 0.5) / 4 + 0.001, 0.08)] for i in range(4)], "wave": lambda w: [[(w * (0.12 + 0.76 * i / 24), 0.08 + 0.045 * math.sin(i / 24 * 4 * pi)) for i in range(25)]], "zig": lambda w: [[(w * 0.12, 0.13), (w * 0.35, 0.03), (w * 0.55, 0.13), (w * 0.88, 0.03)]], "rays": lambda w: [[(w / 2 + 0.14 * a, 0.16 - 0.03 * (1 - abs(a))), (w / 2 + 0.26 * a, 0.03 + 0.05 * abs(a))] for a in (-1, -0.35, 0.35, 1)],
           "roof": lambda w: [[(w / 2 - 0.13, 0.12), (w / 2, 0.03), (w / 2 + 0.13, 0.12)]], "cross": lambda w: [[(w / 2 - 0.06, 0.02), (w / 2 + 0.06, 0.14)], [(w / 2 + 0.06, 0.02), (w / 2 - 0.06, 0.14)]], "bar": lambda w: [[(w * 0.15, 0.08), (w * 0.85, 0.08)]], "none": lambda w: []}
    glow = []
    placed = []
    names = list(S)
    prev = []
    for j in range(rows):
        y0 = pad + j * h
        f = (j + 0.5) / rows * 2 - 1
        half = {"full": 0.5 * X - pad, "round": (0.5 * X - pad) * math.sqrt(max(0.12, 1 - f * f * 0.92)), "diamond": (0.5 * X - pad) * max(0.3, 1.12 - 0.85 * abs(f))}[kind]
        L, tot = [], 0.0
        while True:
            q = rng.choice([z for z in names if z not in prev[-7:]])
            wd = S[q][0] * w0 + 0.2 * h
            if tot + wd > 2 * half and L:
                break
            L.append((q, wd))
            prev.append(q)
            tot += wd
        sx = (2 * half) / tot if kind == "full" or tot > half else 1.0
        x = X / 2 - tot * sx / 2
        for q, wd in L:
            placed.append((q, x + 0.1 * h * sx, y0, w0 * sx))
            x += wd * sx
    fills = []
    lines = []
    for q, x, y, u in placed:
        wd, G, F = S[q]
        c0 = rng.randrange(len(cs))
        flip = rng.random() < 0.4 and q not in ("guitar",)
        v = h * 0.9
        T = lambda pts: [(x + (wd - a if flip else a) * u, y + b * v) for a, b in pts]
        on = rng.random() < 0.72
        for P, z in F:
            if on:
                fills.append((k.poly(T(P)), bg if z < 0 else cs[(c0 + z) % len(cs)]))
        if on and F and rng.random() < 0.12:
            glow.append((x + wd * u / 2, y + 0.65 * v, cs[c0]))
        for P in G + TOP[rng.choice(list(TOP))](wd):
            lines += pen(k, T(P), t)
    for x, y, c in glow:                                                      # sprayed colour
        for i in range(24, 0, -1):
            k.put(k.ell(x, y, h * (0.34 + 0.016 * i)), mix(bg, c, 0.85 * (1 - i / 25) ** 1.4))
    for P, c in fills:
        k.put(P, c)
    k.put(_merge(lines), ink)
    title = "Wall Of Invented Hieroglyphs And Pictograms, Bold Line Symbols With Neon Color Accents, Tribal Modern Sign Language, Urban Graphic Pattern"
    return doc, _out("glyph_wall", "Glyph Wall", title, ["Invented Hieroglyphs", "Bold Line Pictograms", "Modern Tribal Symbols"], "Rows of invented signs drawn in one thick line, with spots of bright colour.", ["hieroglyphs", "pictograms", "symbols", "glyphs", "line art", "tribal", "signs", "icons", "pattern", "urban", "neon"], cs, bg)


STYLES = {"frog_lab": "Giant frog in the lab (isometric)", "shark_lab": "Giant shark in the lab (isometric)", "cat_lab": "Giant cat at the vet (isometric)", "dino_lab": "Giant dinosaur in the lab (isometric)", "clown_lab": "Giant melting clown surgery (isometric)", "teddy_lab": "Teddy bear hospital (isometric)", "octopus_lab": "Giant octopus with treasure (isometric)", "ufo_teardown": "UFO taken apart (isometric)", "clay_noodles": "Clay noodle letters", "glyph_wall": "Wall of invented signs"}
GENERATORS = {k: globals()[k] for k in STYLES}
