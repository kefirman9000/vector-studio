"""shaded_jungle - animals between big leaves at night, flat bright shapes with soft dark edges (own design)"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge
from .geoart21 import _start
from .geoart27 import _blooms, _petal, _soft
from .retro3d import seal

#        night, moon, leaves (4), whites, bright colours (5), wood
WILD = [("#0B0A14", "#F7C948", ["#128A4A", "#0E6E5A", "#3FA84A", "#1F9A8A"], "#FFF6E4", ["#FF5A3C", "#FFC21A", "#FF4FA3", "#2F8FE8", "#FF8A1E"], "#8A4A2A"), ("#101A3C", "#F2788A", ["#1FA37A", "#2F7FA0", "#4FBF8A", "#1F6F8A"], "#FFF3DC", ["#FF6B4A", "#FFD23F", "#F77FBE", "#5FC8F2", "#FF9A3C"], "#7A4A5A"),
        ("#26102E", "#FF9A4E", ["#3FA66B", "#7A4FC0", "#2F8A7A", "#A03F9A"], "#FFE9D6", ["#FF7A3D", "#FFC93C", "#F2478A", "#5BC8E8", "#FF5F5F"], "#8A4A3A"), ("#07302F", "#FFE08A", ["#2FA86A", "#5FC05A", "#12807A", "#8FB83F"], "#FFF6DC", ["#FF6A4A", "#FFC62E", "#FF7FA8", "#4FB8E8", "#F2902E"], "#8A5A34"),
        ("#F6E7CE", "#F2A65A", ["#1D7A52", "#2F9A6A", "#4F8A3A", "#17706A"], "#FFFFFF", ["#E8432E", "#F5A81C", "#E0568F", "#2F7FC4", "#F2752E"], "#8A4A2E")]


def shaded_jungle(rng, W, H, pal=None):
    bg, moon, greens, white, br, wood = _colors(rng, WILD)
    doc, k, X, Y, m = _start(W, H, bg)
    v, ch = rng.uniform, rng.choice
    day = luminance(bg) > 0.4
    dk = "#0A1C1E" if day else bg
    S = (lambda P, c, a=0.8, s=0.05, to=0.88, light=0.0: _soft(k, P, c, dk, a, s, to, None, light))
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    pick = lambda *no: ch([c for c in br if c not in no])
    FL, leaf_ = _blooms(k, rng, S, pick, greens[0], white, dk)

    def loc(x, y, r, a=0.0, f=1):
        """Pen for one thing: its own units, x mirrored when f is -1."""
        q = lambda pts: [(x + f * p * r, y + w * r) for p, w in _rot(pts, a)]
        M = lambda pts, n=10: k.poly(q(smooth(pts, True, n)))
        T = lambda pts: k.poly(q(pts))
        L = lambda pts, w, n=10: fix(pen(k, q(smooth(pts, False, n)), w * r))
        C = lambda p, w, g, g2=None: k.poly(q([(p + g * math.cos(TAU * i / 60), w + (g2 or g) * math.sin(TAU * i / 60)) for i in range(60)]))
        return M, T, L, C, (0.8 if f > 0 else math.pi - 0.8)

    # ---------------------------------------------------------------- leaves
    def monstera(x, y, L, a, c):
        E = []
        for i in range(61):
            t = i / 60
            E.append((L * t, 0.46 * L * math.sin(math.pi * t ** 0.62) ** 0.8))
        A = k.poly([(x + p, y + q) for p, q in _rot(E + [(p, -q) for p, q in E[-2:0:-1]], a)])
        cut = []
        for s in (-1, 1):
            for i in range(4):
                p = L * (0.2 + 0.17 * i)
                cut += k.poly([(x + b, y + d) for b, d in _rot(smooth([(p, s * 0.17 * L), (p + 0.1 * L, s * 0.34 * L), (p + 0.26 * L, s * 0.62 * L), (p + 0.33 * L, s * 0.62 * L), (p + 0.15 * L, s * 0.3 * L), (p + 0.05 * L, s * 0.165 * L)], True, 6), a)])
        A = _clip(A, fix(cut), SUB)
        up = k.poly([(x + p, y + q) for p, q in _rot([(-0.1 * L, 0), (1.2 * L, 0), (1.2 * L, L), (-0.1 * L, L)], a)])
        S(_clip(A, up, AND), c, a + 1.57, 0.16 * L)
        S(_clip(A, up, SUB), mix(c, WHITE, 0.12), a - 1.57 + math.pi, 0.13 * L)
        k.put(pen(k, [(x, y), (x + L * 0.95 * math.cos(a), y + L * 0.95 * math.sin(a))], 0.018 * L), mix(c, WHITE, 0.35))

    def blade(x, y, L, a, c, bend=0.25):
        """A long leaf that arches over."""
        mid = smooth([(0, 0), (L * 0.5, -bend * L * 0.6), (L, bend * 0.2 * L)], False, 20)
        n = len(mid)
        wd = lambda t: 0.125 * L * math.sin(math.pi * t ** 0.8) ** 0.8
        up, lo = [(p, q - wd(i / (n - 1))) for i, (p, q) in enumerate(mid)], [(p, q + wd(i / (n - 1))) for i, (p, q) in enumerate(mid)]
        G = lambda pts: k.poly([(x + p, y + q) for p, q in _rot(pts, a)])
        S(G(up + mid[::-1]), mix(c, WHITE, 0.12), a + 1.57, 0.09 * L)
        S(G(lo + mid[::-1]), c, a + 1.57, 0.12 * L)

    def palm(x, y, L, a, c):
        n = 9
        for i in sorted(range(n), key=lambda q: -abs(q - (n - 1) / 2)):
            b = a + (i - (n - 1) / 2) * 0.24
            l_ = L * (1 - 0.06 * abs(i - (n - 1) / 2))
            S(k.poly([(x + p, y + q) for p, q in _petal(l_, 0.15 * L, b, 0.9)]), mix(c, WHITE, 0.09 * (i % 2)), b + 1.57, 0.08 * L)

    def fern(x, y, L, a, c, bend=0.3):
        mid = smooth([(0, 0), (L * 0.5, -bend * L * 0.5), (L, 0.0)], False, 24)
        n = len(mid)
        pos = [mid[int((n - 1) * t)] for t in (0.12 + 0.86 * i / 13 for i in range(14))]
        G = lambda pts: k.poly([(x + p, y + q) for p, q in _rot(pts, a)])
        k.put(fix(pen(k, [(x + p, y + q) for p, q in _rot(mid, a)], 0.016 * L)), mix(c, dk, 0.3))
        for i, (p, q) in enumerate(pos):
            l_ = 0.27 * L * math.sin(math.pi * (0.22 + 0.76 * i / 13)) + 0.03 * L
            for s in (-1, 1):
                S(G([(p + u, q + w) for u, w in _petal(l_, 0.075 * L, s * 1.05, 0.9)]), c if s > 0 else mix(c, WHITE, 0.12), a + s * 1.05 + 1.57, 0.045 * L)
    kinds = [monstera, blade, blade, palm, fern]

    def branch(P, w):
        A = fix(pen(k, smooth(P, False, 16), w))
        S(A, wood, -1.57 + math.pi, w * 0.75)

    # ---------------------------------------------------------------- animals, about two units tall
    def eye(C, p, q, g, c="#FFFFFF", slit=False):
        k.put(C(p, q, g), c)
        k.put(C(p, q, g * (0.22 if slit else 0.62), g * (0.82 if slit else 0.62)), "#120E18")
        k.put(C(p + g * 0.25, q - g * 0.32, g * 0.2), WHITE)

    def toucan(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, f)
        body = "#1C1A2A" if day else mix("#2A2744", WHITE, 0.08)
        bk = "#FFFFFF" if not day else dk
        del bk
        S(M([(-0.28, 0.55), (-0.62, 1.5), (-0.36, 1.62), (-0.02, 0.7)]), mix(body, br[3], 0.35), a, 0.12 * r)
        A = M([(0.15, -0.95), (-0.4, -0.75), (-0.62, 0.0), (-0.42, 0.7), (0.05, 0.92), (0.48, 0.5), (0.58, -0.1), (0.5, -0.7)])
        S(A, body, a, 0.3 * r, 0.7, 0.1)
        S(_clip(A, M([(0.22, -0.72), (0.0, -0.3), (0.2, 0.12), (0.62, 0.02), (0.8, -0.6)]), AND), white, a, 0.2 * r, 0.45)
        S(_clip(A, C(0.3, 0.62, 0.42, 0.3), AND), br[0], a, 0.12 * r)
        S(M([(-0.42, -0.35), (-0.72, 0.35), (-0.55, 0.95), (-0.12, 0.55), (0.02, 0.05)]), mix(body, br[3], 0.5), a, 0.22 * r, 0.85, 0.2)
        be = M([(0.34, -0.92), (0.9, -1.08), (1.4, -0.8), (1.62, -0.2), (1.3, -0.38), (0.85, -0.42), (0.36, -0.42)])
        S(be, br[1], a, 0.22 * r, 0.6, 0.3)
        S(_clip(be, T([(0.2, -0.68), (1.8, -0.62), (1.8, 0.2), (0.2, 0.2)]), AND), br[4], a, 0.16 * r, 0.6)
        S(_clip(be, C(1.62, -0.25, 0.42), AND), "#17121E", a, 0.05 * r)
        k.put(C(0.22, -0.68, 0.2), br[3])
        eye(C, 0.22, -0.68, 0.13)
        for p in (-0.12, 0.16):
            S(M([(p - 0.08, 0.82), (p + 0.08, 0.82), (p + 0.12, 1.02), (p, 1.1), (p - 0.12, 1.02)], 5), br[1], a, 0.05 * r)

    def parrot(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, f)
        c1, c2 = rng.sample([br[0], br[2], br[4], br[3]], 2)
        for i, c in enumerate((c2, br[1], c1)):
            S(M([(-0.2 + 0.1 * i, 0.5), (-0.62 + 0.16 * i, 1.85 - 0.12 * i), (-0.4 + 0.16 * i, 1.9 - 0.12 * i), (0.12 + 0.08 * i, 0.6)]), c, a, 0.13 * r)
        A = M([(0.1, -1.05), (-0.36, -0.85), (-0.55, -0.1), (-0.32, 0.72), (0.08, 0.86), (0.46, 0.35), (0.5, -0.35), (0.46, -0.85)])
        S(A, c1, a, 0.28 * r, 0.8, 0.25)
        for i, c in enumerate((c2, br[1], greens[2])):
            q = 0.34 * i
            S(M([(-0.42 + 0.02 * i, -0.42 + q), (-0.72, 0.02 + q), (-0.6, 0.62 + 0.6 * q), (-0.22, 0.36 + 0.8 * q), (0.12, -0.1 + q)]), c, a, 0.17 * r)
        S(_clip(A, C(0.34, -0.7, 0.3, 0.26), AND), white, a, 0.12 * r, 0.4)
        S(M([(0.36, -0.86), (0.74, -0.8), (0.88, -0.48), (0.8, -0.2), (0.64, -0.42), (0.36, -0.46)]), "#2A2438" if day else "#4A4468", a, 0.12 * r, 0.7, 0.3)
        eye(C, 0.26, -0.74, 0.12)
        for p in (-0.12, 0.14):
            S(M([(p - 0.08, 0.76), (p + 0.08, 0.76), (p + 0.12, 0.98), (p, 1.05), (p - 0.12, 0.98)], 5), br[4], a, 0.05 * r)

    def big_cat(x, y, r, f):
        """A face that looks out between the leaves."""
        M, T, L, C, a = loc(x, y, r, 0, 1)
        c = ch([br[1], br[4]])
        for e in (-1, 1):
            S(C(e * 0.72, -0.72, 0.34), c, a, 0.16 * r)
            S(C(e * 0.72, -0.7, 0.19), mix(br[2], WHITE, 0.2), a, 0.1 * r)
        A = M([(0, -0.92), (-0.62, -0.72), (-0.98, -0.1), (-0.8, 0.55), (-0.36, 0.9), (0, 0.98), (0.36, 0.9), (0.8, 0.55), (0.98, -0.1), (0.62, -0.72)])
        S(A, c, a, 0.34 * r, 0.85, 0.25)
        dark = "#2A1626"
        for e in (-1, 1):                                                     # spots
            for p, q, g, t in ((0.3, -0.72, 0.1, 0.3), (0.62, -0.42, 0.11, 0.8), (0.82, -0.05, 0.1, 1.2), (0.74, 0.3, 0.09, 1.0), (0.14, -0.5, 0.07, 0.1), (0.55, 0.52, 0.08, 0.6), (0.4, -0.5, 0.07, 0.4)):
                k.put(_clip(M([(e * (p + g * w * math.cos(t + b)), q + g * w * math.sin(t + b)) for b, w in ((0, 1.2), (1.1, 0.85), (2.1, 1.05), (3.1, 0.8), (4.2, 1.1), (5.3, 0.8))], 5), A, AND), dark)
        for e in (-1, 1):
            S(C(e * 0.24, 0.42, 0.32, 0.26), white, a, 0.14 * r, 0.5)
        S(M([(-0.24, 0.62), (0, 0.7), (0.24, 0.62), (0.16, 0.86), (0, 0.92), (-0.16, 0.86)], 8), mix(br[2], WHITE, 0.1), a, 0.08 * r)
        S(M([(-0.2, 0.12), (0.2, 0.12), (0.08, 0.3), (0, 0.36), (-0.08, 0.3)], 6), br[2], a, 0.08 * r)
        k.put(L([(0, 0.32), (0, 0.52)], 0.03), dark)
        for e in (-1, 1):
            k.put(L([(0, 0.52), (e * 0.16, 0.62), (e * 0.36, 0.56)], 0.03), dark)
            k.put(M([(e * 0.16, -0.06), (e * 0.36, -0.3), (e * 0.66, -0.3), (e * 0.6, -0.04), (e * 0.36, 0.06)], 8), dark)
            I_ = M([(e * 0.21, -0.07), (e * 0.37, -0.25), (e * 0.61, -0.26), (e * 0.55, -0.06), (e * 0.36, 0.01)], 8)
            k.put(I_, "#D8F26A")
            k.put(_clip(C(e * 0.41, -0.13, 0.055, 0.15), I_, AND), "#120E18")
            k.put(C(e * 0.45, -0.2, 0.03), WHITE)
            for q in (0.36, 0.46, 0.56):
                k.put(L([(e * 0.4, q), (e * 0.8, q - 0.06 + 0.3 * (q - 0.46)), (e * 1.18, q - 0.02 + 0.6 * (q - 0.46))], 0.016), white)

    def frog(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, 1)
        c = ch([greens[2], br[3], br[4]])
        for e in (-1, 1):
            S(M([(e * 0.4, 0.2), (e * 1.02, 0.1), (e * 1.12, 0.62), (e * 0.7, 0.86), (e * 0.36, 0.7)]), c, a, 0.18 * r)
            for q in (-0.14, 0.0, 0.14):
                S(L([(e * 0.86, 0.78), (e * 0.95 + q, 0.98)], 0.1), br[0], a, 0.03 * r)
        S(M([(0, -0.4), (-0.6, -0.1), (-0.66, 0.5), (-0.3, 0.86), (0.3, 0.86), (0.66, 0.5), (0.6, -0.1)]), c, a, 0.26 * r)
        S(C(0, 0.4, 0.38, 0.4), mix(br[1], WHITE, 0.45), a, 0.2 * r, 0.6)
        for e in (-1, 1):
            S(L([(e * 0.42, 0.12), (e * 0.52, 0.6), (e * 0.38, 0.92)], 0.2), c, a, 0.09 * r)
            for q in (-0.14, 0.0, 0.14):
                S(L([(e * 0.38, 0.86), (e * 0.38 + q, 1.03)], 0.1), br[0], a, 0.03 * r)
            S(C(e * 0.46, -0.78, 0.32), c, a, 0.16 * r)
        S(M([(-0.86, -0.36), (-0.56, -0.74), (0, -0.8), (0.56, -0.74), (0.86, -0.36), (0.5, 0.04), (0, 0.12), (-0.5, 0.04)]), c, a, 0.26 * r, 0.85, 0.2)
        for e in (-1, 1):
            eye(C, e * 0.46, -0.8, 0.22, "#FF5A3C" if c != br[4] else "#FFE36A", True)
            k.put(C(e * 0.1, -0.42, 0.028), dk)
        k.put(L([(-0.66, -0.26), (-0.36, -0.14), (0, -0.1), (0.36, -0.14), (0.66, -0.26)], 0.04), dk)

    def chameleon(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, f)
        c, c2 = rng.sample([greens[2], br[0], br[1], br[3], br[2]], 2)
        sp = [(-0.72, 0.32)] + [(-0.98 - 0.5 * (1 - i / 136) * math.cos(4.4 * math.pi * i / 136 - 1.9), 0.72 + 0.5 * (1 - i / 136) * math.sin(4.4 * math.pi * i / 136 - 1.9)) for i in range(128)]
        n = len(sp)
        Tl = fix(sum((L([sp[i], sp[i + 1]], 0.23 * (1 - 0.72 * i / n), 3) for i in range(n - 1)), []))
        S(Tl, c, a, 0.07 * r, 0.75)
        for p, q in ((-0.5, 0.2), (0.42, 0.1)):
            S(L([(p, q), (p - 0.14, 0.5), (p + 0.06, 0.84)], 0.17), mix(c, dk, 0.25), a, 0.07 * r)
        A = M([(-0.86, 0.34), (-0.66, -0.3), (-0.1, -0.66), (0.4, -0.5), (0.66, -0.86), (1.0, -0.6), (1.32, -0.06), (1.1, 0.14), (0.72, 0.18), (0.3, 0.42), (-0.4, 0.5)])
        S(A, c, a, 0.26 * r, 0.85, 0.2)
        for i in range(5):
            b = -0.62 + 0.27 * i
            S(_clip(A, M([(b, -0.9), (b + 0.14, -0.9), (b + 0.24, -0.1), (b + 0.1, 0.7), (b - 0.02, 0.7), (b + 0.1, -0.1)], 6), AND), c2, a, 0.05 * r, 0.7)
        for p, q in ((-0.22, 0.28), (0.64, 0.12)):
            S(L([(p, q), (p + 0.16, 0.54), (p - 0.02, 0.86)], 0.18), c, a, 0.08 * r)
        S(C(0.84, -0.26, 0.27), mix(c, WHITE, 0.2), a, 0.14 * r)
        eye(C, 0.9, -0.28, 0.12, br[1] if c != br[1] else WHITE)
        k.put(L([(0.86, 0.06), (1.1, 0.03), (1.26, -0.05)], 0.032), dk)

    def snake(P, w):
        """It winds along a path; the head comes last."""
        c, c2 = rng.sample(br, 2)
        Q = smooth(P, False, 14)
        n = len(Q)
        seg = max(1, n // 26)
        wd = [w * min(1.0, 0.1 + 0.9 * (i / (0.22 * n)) ** 0.7) for i in range(n)]
        sd = []
        for i in range(n):
            (ax, ay), (bx, by) = Q[max(0, i - 1)], Q[min(n - 1, i + 1)]
            d = math.hypot(bx - ax, by - ay) or 1e-6
            sd.append((-(by - ay) / d * wd[i] / 2, (bx - ax) / d * wd[i] / 2))
        S(fix(k.poly([(p + a, q + b) for (p, q), (a, b) in zip(Q, sd)] + [(p - a, q - b) for (p, q), (a, b) in reversed(list(zip(Q, sd)))])), c, 0.8, w * 0.6, 0.85, 0.2)
        for i in range(seg, n - 2 * seg, 2 * seg):
            J = range(i, min(i + seg, n - 1) + 1)
            band = fix(k.poly([(Q[j][0] + sd[j][0], Q[j][1] + sd[j][1]) for j in J] + [(Q[j][0] - sd[j][0], Q[j][1] - sd[j][1]) for j in reversed(J)]))
            S(band, c2, 0.8, w * 0.5, 0.75)
        hx, hy = Q[-1]
        a = math.atan2(Q[-1][1] - Q[-6][1], Q[-1][0] - Q[-6][0])
        R = lambda pts, nn=8: k.poly([(hx + p * w, hy + q * w) for p, q in _rot(smooth(pts, True, nn), a)])
        tg = [(hx + p * w, hy + q * w) for p, q in _rot([(1.1, 0), (1.75, 0.0)], a)]
        k.put(fix(pen(k, tg, 0.09 * w)), "#FF3B4E")
        for e in (-1, 1):
            k.put(fix(pen(k, [(hx + p * w, hy + q * w) for p, q in _rot([(1.72, 0), (2.0, e * 0.2)], a)], 0.08 * w)), "#FF3B4E")
        S(R([(-0.35, -0.5), (0.3, -0.72), (1.0, -0.46), (1.3, 0.0), (1.0, 0.46), (0.3, 0.72), (-0.35, 0.5)]), c, 0.8, w * 0.45, 0.8, 0.2)
        for e in (-1, 1):
            p, q = _rot([(0.62, e * 0.4)], a)[0]
            k.put(k.ell(hx + p * w, hy + q * w, 0.2 * w), "#FFE36A")
            k.put(k.ell(hx + p * w, hy + q * w, 0.1 * w), "#120E18")

    def butterfly(x, y, r, a):
        c, c2 = rng.sample(br, 2)
        for e in (-1, 1):
            G = lambda pts: k.poly([(x + p * r, y + q * r) for p, q in _rot(smooth([(e * b, d) for b, d in pts], True, 9), a)])
            S(G([(0.05, 0.05), (0.5, 0.15), (0.72, 0.6), (0.36, 0.85), (0.08, 0.4)]), c2, 0.8, 0.2 * r)
            S(G([(0.05, 0.0), (0.4, -0.75), (0.95, -0.85), (0.95, -0.25), (0.5, 0.14)]), c, 0.8, 0.26 * r, 0.8, 0.2)
            for b, d, g in ((0.72, -0.58, 0.13), (0.44, 0.52, 0.09)):
                p, q = _rot([(e * b, d)], a)[0]
                k.put(k.ell(x + p * r, y + q * r, g * r), white)
        S(k.poly([(x + p * r, y + q * r) for p, q in _rot([(0.09 * math.cos(t), 0.48 * math.sin(t)) for t in (TAU * i / 30 for i in range(30))], a)]), "#3A2A4A", 0.8, 0.05 * r)

    # ---------------------------------------------------------------- the clearing: moon, then rows from back to front
    k.put(k.ell(X / 2, Y * 0.44, 0.4 * min(1.0, X, Y) + 0.03), mix(bg, moon, 0.16))
    S(k.ell(X / 2, Y * 0.44, 0.34 * min(1.0, X, Y)), moon, 0.8, 0.12, 0.45)
    # leaves that come in from the edges, farthest ones darkest
    for lay in range(3):
        n = round((X + Y) * (3.6 - 0.4 * lay))
        for i in range(n):
            t = (i + 0.5 * (lay % 2) + v(-0.15, 0.15)) / n
            d = t * 2 * (X + Y) % (2 * (X + Y))
            if d < X:
                x, y, a = d, -0.02, 1.57
            elif d < X + Y:
                x, y, a = X + 0.02, d - X, math.pi
            elif d < 2 * X + Y:
                x, y, a = 2 * X + Y - d, Y + 0.02, -1.57
            else:
                x, y, a = -0.02, 2 * (X + Y) - d, 0.0
            aim = math.atan2(Y / 2 - y, X / 2 - x)
            a = a + math.atan2(math.sin(aim - a), math.cos(aim - a)) * 0.5 + v(-0.35, 0.35)
            c = mix(ch(greens), bg, ((0.42, 0.2, 0.0) if day else (0.62, 0.34, 0.08))[lay])
            ch(kinds)(x, y, v(0.3, 0.4) * (1.08 - 0.2 * lay), a, c)
    nx, ny = max(1, round(X / 0.52)), max(1, round(Y / 0.52))
    deck, used = [], []
    cells = [(i, j) for j in range(ny) for i in range(nx)]
    snakes = 0
    for i, j in cells:
        cx, cy = X * (i + 0.5) / nx + v(-0.015, 0.015), Y * (j + 0.5) / ny + v(-0.01, 0.015)
        w, h = X / nx, Y / ny
        r = min(w, h) * 0.255
        f = 1 if cx < X / 2 else -1
        if not deck:
            deck = [toucan, parrot, big_cat, frog, chameleon, "snake"]
            rng.shuffle(deck)
        low = [q for q in deck if q in (big_cat, frog)]                       # these two sit on the ground
        an = low[0] if j == ny - 1 and low and (rng.random() < 0.7 or nx - i <= len(low)) else next((q for q in deck if q not in low), deck[0])
        deck.remove(an)
        used.append(an if isinstance(an, str) else an.__name__)
        if an in (toucan, parrot, chameleon):
            e = -1 if cx < X / 2 else 1
            by = cy + r * (1.0 if an is not chameleon else 0.94)
            far = -0.05 if e < 0 else X + 0.05
            if nx > 2 and 0 < i < nx - 1:
                far = cx + e * w * 0.62
            branch([(far, by + 0.05), (cx + e * 0.3 * w, by + 0.012), (cx - e * 0.2 * w, by + 0.006), (cx - e * 0.5 * w, by - 0.03)], 0.034)
            for q in range(3):
                b = cx + e * w * (0.42 - 0.44 * q)
                leaf_(b, by, 0.1, 0.055, (0.7 if q % 2 else 2.4), greens[(q + i) % 4])
            an(cx, cy, r, f)
        elif an == "snake":
            snakes += 1
            ww = 0.05 * min(w, h) / 0.5
            P = [(cx + f * p * w * 0.36, cy + q * h * 0.36) for p, q in ((-1.0, -1.0), (0.2, -1.05), (0.95, -0.62), (0.3, -0.2), (-0.75, -0.1), (-0.85, 0.5), (-0.1, 0.72), (0.62, 0.42), (0.85, 0.12))]
            branch([(cx - w * 0.55, cy - h * 0.36), (cx, cy - h * 0.39), (cx + w * 0.55, cy - h * 0.34)], 0.03)
            snake(P, ww * 1.15)
        else:
            if an is frog:
                S(k.ell(cx, cy + 0.95 * r, 1.5 * r, 0.42 * r), greens[1], -1.57, 0.09)
                an(cx, cy, r, f)
            else:
                for q, a in enumerate((-2.5, -0.65, -1.57)):
                    blade(cx, cy + 0.3 * r, 1.9 * r, a, greens[q % 4], 0.2)
                an(cx, cy, r * 1.08, f)
                for a in (2.75, 0.4, 2.15, 1.0):                              # it hides behind these
                    blade(cx + math.cos(a) * 0.1 * r, cy + 1.35 * r, 1.15 * r, -a if a < 1.57 else -a, greens[int(a * 3) % 4], 0.15)
        # something small between two animals
        if i < nx - 1:
            x, y = X * (i + 1) / nx, cy - v(0.33, 0.4) * h
            if rng.random() < 0.5:
                butterfly(x, y, 0.052, v(-0.5, 0.5))
    # flowers and leaves along the bottom, in front of everything
    n = max(4, round(X / 0.2))
    fl = rng.sample(FL, len(FL))
    for i in range(n):
        x = X * (i + 0.5) / n + v(-0.02, 0.02)
        ch([monstera, blade, palm])(x, Y + 0.03, v(0.15, 0.2), -1.57 + v(-0.5, 0.5), greens[i % 4])
    for i in range(n):
        if i % 2 == 0:
            fl[(i // 2) % len(fl)](X * (i + 0.5) / n + v(-0.02, 0.02), Y - v(0.06, 0.085), v(0.042, 0.052), v(-0.3, 0.3))
    seal(doc, W, H)
    nice = {"toucan": "Toucan", "parrot": "Parrot", "big_cat": "Leopard", "frog": "Tree Frog", "chameleon": "Chameleon", "snake": "Snake"}
    L3 = [nice[q] for q in dict.fromkeys(used)][:3]
    while len(L3) < 3:
        L3.append("Flowers")
    title = "Bold Jungle Illustration With %s, %s And %s Among Tropical Leaves, Flat Shapes With Soft Dark Shading" % tuple(L3)
    return doc, _out("shaded_jungle", "Night Jungle With %s And %s" % tuple(L3[:2]), title, ["Tropical Jungle Animals", "Bold Leaves And Birds", "Modern Wildlife Poster"], "Animals look out from big leaves, made of bright flat shapes that fade into the dark.",
                     ["jungle", "tropical", "animals", "leaves", "wildlife", "moon", "night", "poster", "botanical", "shading", *[q.lower() for q in L3]], br[:3] + [greens[0]], bg)


STYLES = {"shaded_jungle": "Jungle animals with soft shading"}
GENERATORS = {"shaded_jungle": shaded_jungle}
