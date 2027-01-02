"""Mean skulls, airbrushed: sculpted here from smooth solids (sculpt.py), lit from above with a second light along their edges, and laid on in one colour from black to almost white. Teeth and eyes have colours of their own."""
import math

import numpy as np

from . import sculpt as S
from .core import Shape, mix

TAU, F = math.tau, np.float32
V = lambda *a: np.array(a, F)
# the colour of the bone, from the dark to the light
BONE = {"toxic": ["#020500", "#0C2C02", "#2C6C06", "#5FB00C", "#A8E418", "#E2FA4A", "#FBFFB0", "#FFFFFF"], "green": ["#010400", "#062405", "#0E5A0A", "#1E9A12", "#4FD01A", "#A6F02E", "#ECFF8A", "#FFFFF0"], "purple": ["#050008", "#1C0638", "#44108A", "#7A22D0", "#B04AF4", "#DC8CFF", "#F8D0FF", "#FFFFFF"], "red": ["#070000", "#300404", "#7A0A08", "#C41A10", "#F44A1E", "#FF9440", "#FFDC8A", "#FFFBE8"],
        "blue": ["#00030A", "#04163E", "#0A3A8C", "#1470D4", "#28AEF6", "#72E0FF", "#CCF8FF", "#FFFFFF"], "bone": ["#050302", "#2A1A10", "#6A4A30", "#A88458", "#D8BC8A", "#F2E2BC", "#FFF8E4", "#FFFFFF"], "pink": ["#080006", "#3A0428", "#8C0C5E", "#DC1E92", "#FF58B4", "#FF9CD2", "#FFDCEE", "#FFFFFF"],
        "fire": ["#060000", "#3A0600", "#9A1C00", "#E85A00", "#FF9A0A", "#FFCE3A", "#FFF29A", "#FFFFFF"], "gold": ["#060300", "#3A1E00", "#8A5200", "#D08A0A", "#F8BE28", "#FFE070", "#FFF8CC", "#FFFFFF"], "chrome": ["#020306", "#141A26", "#3A4658", "#76869C", "#AEBCCC", "#DCE6F0", "#F6FAFF", "#FFFFFF"]}
TOOTH = ["#04100E", "#1C4440", "#4E8A86", "#96C4C4", "#D4EEEC", "#F4FFFC", "#FFFFFF"]
EYE = ["#06141E", "#1E4A66", "#5C9CC0", "#B4DEF2", "#EAF8FF", "#FFFFFF"]
H_ = V(0, -0.10, -0.14)                                                       # where the jaw hangs


def _rbox(p, c, h, rot, r):
    q = np.abs((p - V(*c)) @ rot.astype(F)) - V(*h) + F(r)
    return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - F(r)


W_ = (0.049, 0.043, 0.046, 0.046, 0.050, 0.050)                               # half the breadth of each tooth, from the middle to the back
_GAPS, _a = [0.0], 0.0
for _w in W_:
    _a += 2 * _w / 0.30
    _GAPS.append(_a)
_AT = np.linspace(0, _GAPS[-1], 400)
_NEAR = np.array([max(0.0, 1 - 2 * min(abs(a - g) for g in _GAPS) / 0.30) for a in _AT], F) ** 1.6      # 1 between two teeth, 0 in the middle of one


def _gum(p, low):
    """The gum: a ridge along the arch, which hangs over the roots of the teeth and reaches down between them."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    q = 0.95 if low else 1.0
    u, w = x / F(0.300 * q), (z - F(0.325 - (0.022 if low else 0))) / F(0.290)
    b = np.abs(np.arctan2(u, w))
    near = np.interp(b, _AT, _NEAR).astype(F)
    up = 0.085 * np.clip(x / 0.30, -1, 1) ** 2
    line = (-0.420 - 0.030 * near if not low else -0.694 + 0.028 * near) + up
    mid = line + (0.060 if not low else -0.060)
    out = (np.hypot(u, w) - 1) * F(0.294) - F(0.004) + 0.006 * near
    d = np.hypot(out, np.maximum(np.abs(y - mid) - 0.022, 0)) - F(0.040)
    return np.maximum(d, (b - 1.95) * 0.25)


# from the sculpt to the build of a true skull: [(height in the sculpt, height on the skull, how broad there)]. Tall and round above, the cheekbones stand out, the middle of the
# face is long, the row of teeth narrow and the jaw slim.
BUILD = [(-3.0, -3.03, 0.80), (-1.5, -1.56, 0.80), (-1.0, -1.09, 0.78), (-0.75, -0.865, 0.79), (-0.56, -0.695, 0.80), (-0.42, -0.565, 0.82), (-0.32, -0.455, 0.90), (-0.20, -0.255, 1.04), (-0.12, -0.13, 1.03), (-0.02, -0.02, 1.0), (0.20, 0.20, 1.0), (0.55, 0.59, 1.07), (0.99, 1.10, 1.07),
         (1.60, 1.60, 1.0), (3.0, 2.8, 1.0)]
_BUILT = {}


def Smooth(x, y):
    """A smooth line through the points (x rising, y) that never swings past them: a function."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = np.diff(x)
    m = np.diff(y) / h
    d = np.zeros(len(x))
    a, b, w1, w2 = m[:-1], m[1:], 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    ok = a * b > 0
    d[1:-1][ok] = ((w1 + w2)[ok]) / (w1[ok] / a[ok] + w2[ok] / b[ok])

    def end(h0, h1, m0, m1):
        q = ((2 * h0 + h1) * m0 - h0 * m1) / (h0 + h1)
        return 0.0 if q * m0 <= 0 else 3 * m0 if m0 * m1 <= 0 and abs(q) > 3 * abs(m0) else q
    d[0], d[-1] = end(h[0], h[1], m[0], m[1]), end(h[-1], h[-2], m[-1], m[-2])

    def at(q):
        i = np.clip(np.searchsorted(x, q, side="right") - 1, 0, len(h) - 1)
        t, k = (q - x[i]) / h[i], h[i]
        return y[i] * (1 + 2 * t) * (1 - t) ** 2 + d[i] * k * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + d[i + 1] * k * t * t * (t - 1)
    return at


def _wider(M, n=1):
    """A mask, n points broader."""
    for _ in range(n):
        q = M.copy()
        q[1:] |= M[:-1]; q[:-1] |= M[1:]; q[:, 1:] |= M[:, :-1]; q[:, :-1] |= M[:, 1:]
        M = q
    return M


def _mend(o):
    """Where one part ends before another some points are missed in the block, or come to lie in a crack: they take after their neighbours."""
    M = np.pad(o["mask"], 3)
    bad = ~_wider(~_wider(M, 2), 2) & ~M
    d = np.pad(o["ao"], 3)
    mid = np.median(np.stack([d[2 + a:d.shape[0] - 2 + a, 2 + b:d.shape[1] - 2 + b] for a in range(-2, 3) for b in range(-2, 3)]), axis=0)
    bad[2:-2, 2:-2] |= M[2:-2, 2:-2] & (d[2:-2, 2:-2] - mid > 0.30)
    whole = M | bad
    bad, good = bad[3:-3, 3:-3], (M & ~bad)[3:-3, 3:-3]
    F_ = {k: o[k].copy() for k in ("nx", "ny", "nz", "ao", "at")}
    H, W = good.shape
    for _ in range(12):
        j, i = np.nonzero(bad & ~good)
        if not len(j):
            break
        done = np.zeros(len(j), bool)
        for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, 1), (-1, 1), (1, -1)):
            y, x = np.clip(j + a, 0, H - 1), np.clip(i + b, 0, W - 1)
            use = good[y, x] & ~done
            for q in F_.values():
                q[j[use], i[use]] = q[y[use], x[use]]
            done |= use
        good = good.copy()
        good[j[done], i[done]] = True
    o.update(F_)
    o["mask"] = _wider(~_wider(~whole))[3:-3, 3:-3]


def _built(h):
    if h not in _BUILT:
        q = np.array(BUILD)
        y = q[:, 0] + h * (q[:, 1] - q[:, 0])
        at = np.linspace(-2.9, 2.7, 1400)
        _BUILT[h] = at, Smooth(y, q[:, 0])(at), Smooth(y, 1 + h * (q[:, 2] - 1))(at)
    return _BUILT[h]


class Skull:
    """jaw: how far it is open (0 to 0.6); rage: how steep the brow; eye: how large the eyes, 0 for none; gaze: where they look; extra: horns, fangs, gap."""
    def __init__(self, jaw=0.0, rage=1.0, eye=1.0, gaze=(0.0, 0.0), extra=(), long=0.0, shape=(0.0, 0.0, 0.0), mold=(1.0, 1.0, 0.0), look=None, build=1.0):
        self.build = build
        self.mold, self.look = tuple(mold), look                              # (how large the nose, how deep the creases, how hollow the cheeks); the eyes: ring, pin or ice
        self.shape = tuple(shape)                                             # (broader above, taller, broader jaw), as parts of 1
        self.jaw, self.rage, self.eye, self.gaze, self.extra, self.long = jaw, rage, eye, gaze, tuple(extra), long

    _done = None

    def _w(self, p):
        if p is self._done:                                                   # (it is in the measure of the sculpt already)
            return p
        if self.build:
            at, y, x = _built(self.build)
            p = np.stack([p[:, 0] / np.interp(p[:, 1], at, x), np.interp(p[:, 1], at, y), p[:, 2]], 1).astype(F)
        a, b, c = self.shape
        if not (a or b or c):
            return p
        y = p[:, 1]
        t, u = np.clip((y - 0.12) / 0.45, 0, 1), np.clip((-0.25 - y) / 0.45, 0, 1)
        q = p.copy()
        q[:, 0] = p[:, 0] / (1 + a * t * t * (3 - 2 * t) + c * u * u * (3 - 2 * u))
        q[:, 1] = np.where(y > 0.2, 0.2 + (y - 0.2) / (1 + b), y)
        return q.astype(F)

    def _jaw(self, p):
        return (p - H_) @ S.rx(self.jaw).astype(F) + H_

    def bone(self, p):
        p = self._w(p)
        s, g, ell, cone, smin, smax = S.sym(p), self.rage, S.ell, S.cone, S.smin, S.smax
        nose, crease, lean = self.mold
        d = ell(p, (0, 0.42, -0.14), (0.62, 0.57, 0.74))
        d = smin(d, ell(p, (0, 0.44, 0.20), (0.52, 0.44, 0.40)), 0.12)
        d = smax(d, -ell(s, (0.90, 0.12, 0.20), (0.32, 0.40, 0.40)), 0.12)                # temples
        d = smin(d, ell(p, (0, -0.28, 0.33), (0.30, 0.25, 0.29)), 0.10)                   # upper jaw
        d = smin(d, cone(s, (0.25, -0.19, 0.49), (0.50, -0.07, 0.29), 0.125, 0.115), 0.12)  # cheekbones, high and sharp
        d = smin(d, cone(s, (0.50, -0.07, 0.28), (0.585, 0.02, -0.18), 0.092, 0.075), 0.14)
        d = smin(d, cone(s, (0.50, -0.06, 0.30), (0.48, 0.20, 0.36), 0.085, 0.085), 0.10)
        d = smax(d, -ell(s, (0.225, 0.01, 0.62), (0.185, 0.160, 0.30), S.rz(-0.10 - 0.10 * g)), 0.040)      # sockets
        d = smax(d, -ell(s, (0.225, 0.0, 0.36), (0.13, 0.12, 0.30)), 0.05)
        brow = cone(s, (0.055, 0.155 - 0.095 * g, 0.640), (0.26, 0.200 + 0.000 * g, 0.590), 0.092, 0.100)
        brow = smin(brow, cone(s, (0.26, 0.200 + 0.000 * g, 0.590), (0.48, 0.250 + 0.060 * g, 0.390), 0.100, 0.070), 0.09)
        d = smin(d, brow, 0.115)                                                          # the frown
        d = smin(d, cone(p, (0, 0.06, 0.66), (0, -0.07, 0.71), 0.060, 0.042), 0.045)      # bridge of the nose
        hole = np.minimum(ell(s, (0.062 * nose, -0.215 + 0.03 * (nose - 1), 0.64), (0.066 * nose, 0.095 * nose, 0.26), S.rz(0.30)), ell(p, (0, -0.125 + 0.04 * (nose - 1), 0.70), (0.045 * nose, 0.075 * nose, 0.2)))
        d = smax(d, -hole, 0.022)
        d = smax(d, -ell(s, (0.40, -0.38, 0.40), (0.115, 0.14, 0.18)), 0.07)              # hollow below the cheekbone
        if lean:
            d = smax(d, -ell(s, (0.43 - 0.03 * lean, -0.34, 0.36), (0.12 + 0.04 * lean, 0.19, 0.22)), 0.06)
            d = smin(d, cone(s, (0.36, -0.13, 0.46), (0.56, -0.02, 0.18), 0.075 + 0.02 * lean, 0.07), 0.05)
            d = smax(d, -ell(s, (0.88 - 0.03 * lean, 0.14, 0.22), (0.34, 0.36, 0.36)), 0.10)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]                                   # bone is never quite even
        d = d + (0.007 * np.sin(9 * x + 4 * y + 1) * np.sin(7 * y - 5 * z) + 0.0035 * np.sin(21 * x - 9 * y) * np.sin(17 * y + 13 * z + 2)).astype(F)
        d = smin(d, cone(s, (0.44, 0.30, 0.40), (0.50, 0.66, 0.10), 0.030, 0.012), 0.07)   # the line of the temple
        for i, a in enumerate(0.5 * (u + v) for u, v in zip(_GAPS, _GAPS[1:5])):           # the roots bulge under the bone
            d = smin(d, cone(s, (0.300 * math.sin(a), -0.39, 0.325 + 0.290 * math.cos(a)), (0.265 * math.sin(a), -0.24, 0.310 + 0.265 * math.cos(a)), 0.040, 0.018), 0.05)
        d = smin(d, _gum(p, False), 0.045)
        u_ = s[:, 0]                                                              # creases over the frown, deepest in the middle
        fold = np.exp(-(u_ / 0.24) ** 2 - ((y - 0.40) / 0.11) ** 2) * (z > 0.2)
        d = d + (0.011 * g * crease * fold * np.sin(62 * (y - 0.26 * np.sqrt(u_ + 0.01)))).astype(F)
        cheek = np.exp(-((u_ - 0.33) / 0.10) ** 2 - ((y + 0.20) / 0.07) ** 2) * (z > 0.2)
        d = d + (0.007 * crease * cheek * np.sin(70 * (y + 0.5 * u_))).astype(F)
        if "horns" in self.extra:
            d = smin(d, cone(s, (0.34, 0.72, 0.22), (0.62, 0.98, 0.20), 0.15, 0.115), 0.06)
            d = smin(d, cone(s, (0.62, 0.98, 0.20), (0.74, 1.28, 0.26), 0.115, 0.066), 0.06)
            d = smin(d, cone(s, (0.74, 1.28, 0.26), (0.66, 1.56, 0.36), 0.066, 0.010), 0.05)
            rings = 0.010 * np.sin(38 * (s[:, 1] + 0.35 * s[:, 0])) * (s[:, 1] > 0.82) * (s[:, 0] > 0.36)
            d = d + rings.astype(F)
        if "ram" in self.extra:                                               # they curl round beside the head
            L = [((0.36, 0.72, 0.10), 0.165), ((0.66, 0.90, 0.00), 0.155), ((0.92, 0.76, -0.02), 0.135), ((1.00, 0.46, 0.06), 0.112), ((0.90, 0.20, 0.20), 0.086), ((0.74, 0.14, 0.38), 0.058), ((0.70, 0.28, 0.52), 0.012)]
            h = np.full(len(p), 9.0, F)
            for (a, r), (b, q) in zip(L, L[1:]):
                h = smin(h, cone(s, a, b, r, q), 0.05)
            turn = np.arctan2(s[:, 1] - 0.48, s[:, 0] - 0.66)
            d = smin(d, h + (0.013 * np.sin(19 * turn) * (s[:, 0] > 0.48)).astype(F), 0.05)
        if "spikes" in self.extra:
            for y, z, a in ((0.90, 0.34, -0.55), (1.00, 0.10, -0.15), (1.00, -0.18, 0.25), (0.90, -0.46, 0.7)):
                d = smin(d, cone(p, (0, y - 0.06, z), (0, y + 0.34 * math.cos(a), z - 0.34 * math.sin(a)), 0.085, 0.006), 0.05)
            d = smin(d, cone(s, (0.34, 0.80, 0.12), (0.52, 1.10, 0.14), 0.070, 0.006), 0.05)
        if "third" in self.extra:
            d = smax(d, -ell(p, (0, 0.47, 0.66), (0.17, 0.125, 0.26)), 0.040)
            d = smin(d, cone(s, (0.0, 0.625, 0.57), (0.17, 0.56, 0.56), 0.042, 0.03), 0.06)
        j = self._jaw(p)
        t = S.sym(j)
        k = self.long
        m = smin(cone(t, (0.0, -0.885 - k, 0.49), (0.19, -0.85 - k, 0.43), 0.115, 0.125), cone(t, (0.19, -0.85 - k, 0.43), (0.46, -0.62, 0.02), 0.125, 0.125), 0.12)
        m = smin(m, ell(t, (0.495, -0.36, -0.03), (0.078, 0.38, 0.23), S.rz(-0.12) @ S.rx(0.2)), 0.09)
        m = smin(m, ell(j, (0, -0.765, 0.36), (0.285, 0.090, 0.235)), 0.07)
        for a in (0.5 * (u + v) for u, v in zip(_GAPS, _GAPS[1:4])):
            m = smin(m, cone(t, (0.285 * math.sin(a), -0.72, 0.303 + 0.290 * math.cos(a)), (0.255 * math.sin(a), -0.83, 0.30 + 0.27 * math.cos(a)), 0.034, 0.018), 0.045)
        m = smin(m, _gum(j, True), 0.045)
        m = smin(m, cone(t, (0.085, -0.915 - k, 0.535), (0.02, -0.905 - k, 0.545), 0.062, 0.05), 0.05)       # chin
        return smin(d, m, 0.015)

    def dark(self, p):
        """How far it is to the holes of the nose, and to empty sockets: no light comes into them."""
        p = self._w(p)
        s, n = S.sym(p), self.mold[0] * 1.06
        d = np.minimum(S.ell(s, (0.062 * n, -0.215 + 0.03 * (n - 1), 0.64), (0.066 * n, 0.095 * n, 0.26), S.rz(0.30)), S.ell(p, (0, -0.125 + 0.04 * (n - 1), 0.70), (0.045 * n, 0.075 * n, 0.2)))
        d = d + np.clip(p[:, 2] - 0.60, 0, 1) * 0.5
        if not self.eye or "ember" in self.extra:
            e = S.ell(s, (0.225, 0.01, 0.62), (0.185, 0.160, 0.30), S.rz(-0.10 - 0.10 * self.rage)) + np.clip(p[:, 2] - 0.44, 0, 1) * 0.8
            d = np.minimum(d, np.minimum(e, S.ell(s, (0.225, 0.0, 0.36), (0.15, 0.14, 0.30))))
        return d

    def teeth(self, p):
        p = self._w(p)
        j = self._jaw(p)
        far = np.maximum(np.maximum(np.abs(p[:, 0]) - 0.40, np.maximum(p[:, 2] - 0.76, -0.12 - p[:, 2])), np.minimum(np.abs(p[:, 1] + 0.47) - 0.28, np.maximum(np.abs(j[:, 0]) - 0.40, np.abs(j[:, 1] + 0.52) - 0.34)))
        near = far < 0.07                                                     # the rest is nowhere near a tooth
        if not near.all():
            out = np.maximum(far, 0.07).astype(F)
            if near.any():
                out[near] = self._teeth(p[near], j[near])
            return out
        return self._teeth(p, j)

    def _teeth(self, p, j):
        out = np.full(len(p), 9.0, F)

        def tooth(q, c, w, h, R, way, r):
            """It is narrow at its root and broad where it bites. way: -1 if it bites downward."""
            l = (q - V(*c)) @ R.astype(F)
            t = np.clip(l[:, 1] * way / h, -1, 1)
            l[:, 0] /= 1 + 0.13 * t
            l[:, 2] -= 0.010 * (1 - t * t)
            e = np.abs(l) - V(w, h, 0.036) + F(r)
            return np.sqrt((np.maximum(e, 0) ** 2).sum(1)) + np.minimum(e.max(1), 0) - F(r)
        for i, w in enumerate(W_):
            a = 0.5 * (_GAPS[i] + _GAPS[i + 1])
            for side in (-1, 1):
                if "gap" in self.extra and (i, side) in ((1, 1), (3, -1)):
                    continue
                b = side * a
                x, z = 0.300 * math.sin(b), 0.325 + 0.290 * math.cos(b)
                up = 0.085 * (x / 0.30) ** 2                                              # the grin: its corners are drawn up
                odd = math.sin(5.3 * b + 1.7 * i)
                h = (0.088, 0.080, 0.092, 0.080, 0.074, 0.066)[i] + 0.005 * odd
                R = S.ry(b) @ S.rz(0.035 * odd)
                if "sharp" in self.extra:                                     # every one of them a point
                    out = np.minimum(out, S.cone(p, (x, -0.41 + up, z), (x, -0.585 - 0.03 * (i in (1, 2)) + up, z + 0.012), w * 1.04, 0.007))
                    out = np.minimum(out, S.cone(j, (x * 0.95, -0.705 + up, z - 0.022), (x * 0.95 + 0.04 * side, -0.545 + up, z - 0.006), w * 0.98, 0.007))
                    continue
                if "fangs" in self.extra and i == 2:
                    out = np.minimum(out, S.cone(p, (x, -0.42 + up, z), (x * 0.98, -0.72 + up, z + 0.035), 0.050, 0.005))
                else:
                    out = np.minimum(out, tooth(p, (x, -0.467 + up, z), w * 0.97, h, R, -1, 0.026))
                if "tusks" in self.extra and i == 2:
                    out = np.minimum(out, S.smin(S.cone(j, (x * 0.97, -0.70 + up, z), (x * 1.10, -0.50 + up, z + 0.085), 0.062, 0.050), S.cone(j, (x * 1.10, -0.50 + up, z + 0.085), (x * 1.02, -0.27 + up, z + 0.10), 0.050, 0.006), 0.03))
                    continue
                h = 0.92 * (h - 0.006 * odd)
                out = np.minimum(out, tooth(j, (x * 0.95, -0.646 + up, z - 0.022), w * 0.90, h, R, 1, 0.024))
        return out

    def eyes(self, p):
        p = self._w(p)
        if not self.eye:
            return np.full(len(p), 9.0, F)
        if "ember" in self.extra:
            return np.minimum(S._len(p - V(0.225, 0.0, 0.34)), S._len(p - V(-0.225, 0.0, 0.34))) - F(0.050)
        r = 0.148 * self.eye
        L = S._len(p - V(0.222, 0.005, 0.455)) - F(r)
        if "patch" in self.extra:
            return L
        L = np.minimum(L, S._len(p - V(-0.222, 0.005, 0.455)) - F(r))
        return np.minimum(L, S._len(p - V(0, 0.47, 0.475)) - F(0.125)) if "third" in self.extra else L

    def tongue(self, p):
        p = self._w(p)
        if "tongue" not in self.extra:
            return np.full(len(p), 9.0, F)
        j = self._jaw(p)
        j = j * V(0.62, 1, 1)                                                 # broad and flat
        d = S.cone(j, (0, -0.58, 0.16), (0, -0.50, 0.46), 0.085, 0.092)
        for a, b, r, q in (((0, -0.50, 0.46), (0.005, -0.56, 0.66), 0.092, 0.092), ((0.005, -0.56, 0.66), (0.015, -0.72, 0.74), 0.092, 0.088), ((0.015, -0.72, 0.74), (0.035, -0.93, 0.74), 0.088, 0.066)):
            d = S.smin(d, S.cone(j, a, b, r, q), 0.07)
        return d + (0.020 * np.exp(-((j[:, 0] - 0.01) / 0.018) ** 2)).astype(F)

    def throat(self, p):
        p = self._w(p)
        j = self._jaw(p)
        return np.minimum(S.ell(p, (0, -0.34, 0.06), (0.44, 0.34, 0.26)), S.ell(j, (0, -0.62, 0.10), (0.42, 0.24, 0.26)))

    def __call__(self, p):
        self._done = p = self._w(p)
        return F(0.84 if self.build else 1.0) * np.minimum(np.minimum(np.minimum(self.bone(p), self.teeth(p)), self.eyes(p)), np.minimum(self.throat(p), self.tongue(p)))


class Grid:
    def __init__(self, n, x0, y0, x1, y1):
        self.s = max(x1 - x0, y1 - y0) / n
        self.Y, self.X = np.mgrid[y0:y1:self.s, x0:x1:self.s].astype(F)
        self.x0, self.y0, self.ay = x0, y0, 1.0


_SEEN = {}


def seen(skull, yaw=0.0, pitch=0.0, n=270, quick=None, keep=True):
    """The skull from one side: fields on a grid of its own, in its own measure (y down)."""
    key = (skull.shape, skull.jaw, skull.rage, skull.eye, skull.gaze, skull.extra, skull.long, skull.mold, skull.look, skull.build, yaw, pitch, n, bool(quick))
    got = _SEEN.get(key)                                                      # (several frames of a video are drawn side by side)
    if got is not None:
        return got
    from .ugkit import gauss
    top = 1.74 if "horns" in skull.extra else 1.50 if "spikes" in skull.extra else 1.24 + 0.9 * max(0.0, skull.shape[1])
    wide = 1.30 if "ram" in skull.extra else 1.02
    R = Grid(n, -wide, -top, wide, 1.28 + 0.75 * skull.jaw + skull.long)
    rot = (S.ry(yaw) @ S.rx(pitch)).astype(F)
    if quick:                                                                 # worked out once for the whole block of space (a little smaller: it must fit in)
        q = 0.80
        Rq = Grid.__new__(Grid)
        Rq.X, Rq.Y, Rq.ay, Rq.s = R.X * F(q), R.Y * F(q), 1.0, R.s * q
        o = S.look(lambda p: skull(p / F(q)) * F(q), Rq, rot, steps=90, near=1.6, key=quick)
        o["at"] = o["at"] / F(q)
    else:
        o = S.look(skull, R, rot, steps=90, near=1.9)
    M = o["mask"]
    if quick and M.any():
        o = dict(o)
        _mend(o)
        M = o["mask"]
    at, N = o["at"].reshape(-1, 3), np.stack([o["nx"], o["ny"], o["nz"]], -1)
    b, t, e, q = (f(at).reshape(M.shape) for f in (skull.bone, skull.teeth, skull.eyes, skull.throat))
    what = np.where(e < np.minimum(b, t), 2, np.where(t < b, 1, 0))
    deep = q < np.minimum(np.minimum(b, t), e)
    what[deep] = 0
    if "tongue" in skull.extra:
        g_ = skull.tongue(at).reshape(M.shape)
        what[g_ < np.minimum(np.minimum(np.minimum(b, t), e), q)] = 3
        deep &= what != 3
    what[~M] = -1
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    nx, ny, nz, ao = N[..., 0], N[..., 1], N[..., 2], o["ao"]
    if M.any():                                                               # (open bone lies in no shade, however the sculpt was stretched)
        ao = np.clip(ao - np.percentile(ao[M], 12), 0, 1)
    key_, key2 = V(-0.45, 0.72, 0.53), V(0.88, 0.10, 0.25)
    dif = np.clip(nx * key_[0] + ny * key_[1] + nz * key_[2], 0, 1)
    hx = key_ + V(0, 0, 1)
    hx /= np.linalg.norm(hx)
    sp = np.clip(nx * hx[0] + ny * hx[1] + nz * hx[2], 0, 1)
    edge = np.clip(1 - nz, 0, 1)
    side = np.clip(nx * key2[0] + ny * key2[1] + nz * key2[2], 0, 1)
    low = np.clip(-0.75 * nx - 0.55 * ny, 0, 1)
    tone = 0.09 + 0.60 * dif ** 1.35 + 0.24 * sp ** 12 + 0.34 * sp ** 90 + 0.78 * edge ** 1.5 * side + 0.62 * edge ** 1.7 * low
    tone = tone * (1 - 0.92 * np.clip(1.15 * ao - 0.04, 0, 1))
    tone = np.where(deep, 0.10 * np.clip(1.2 - 1.5 * ao, 0, 1) * (0.3 + nz), tone)
    tone = tone * (1 - 0.95 * np.clip((0.024 - skull.dark(at).reshape(M.shape)) / 0.034, 0, 1) * (what == 0))
    tone = np.where(M, tone, 0)
    rim = np.clip(1.5 * edge ** 1.5 * side * (1 - 1.1 * ao), 0, 1)
    th = (0.30 + 0.72 * dif + 0.40 * sp ** 14 + 0.25 * edge * side) * (1 - 0.95 * np.clip(1.1 * ao, 0, 1))
    # the eyes: white, a ring, an iris and a hole; a shadow falls on them from the brow
    ey = np.zeros_like(tone)
    pu = np.full(tone.shape, 9.0, F)
    O = skull._w(at).reshape(*M.shape, 3)
    for sx in (-1, 1):
        q = O - V(sx * 0.222, 0.005, 0.455)
        d = (rot.T @ V(0, 0, 1.0)) * 0.65 + V(skull.gaze[0] - 0.05 * sx, 0.16 * skull.rage + skull.gaze[1], 0.6)      # (half at us, half where the head points)
        d = d / np.linalg.norm(d)
        c = (q @ d.astype(F)) / (S._len(q.reshape(-1, 3)).reshape(M.shape) + 1e-6)
        mine = O[..., 0] * sx > 0
        if "third" in skull.extra:
            mine &= O[..., 1] < 0.28
        pu = np.where(mine, np.arccos(np.clip(c, -1, 1)), pu)
    if "third" in skull.extra:
        q = O - V(0, 0.47, 0.475)
        d = (rot.T @ V(0, 0, 1.0)) + V(0, 0, 0.3)
        c = (q @ (d / np.linalg.norm(d)).astype(F)) / (S._len(q.reshape(-1, 3)).reshape(M.shape) + 1e-6)
        pu = np.where(O[..., 1] >= 0.28, np.arccos(np.clip(c, -1, 1)), pu)
    spot = (nx + 0.34, ny - 0.30)                                             # a small lamp in each eye
    ey = np.clip(0.50 + 0.50 * dif + 0.15 * nz, 0, 1) * (1 - 0.72 * np.clip(1.15 * ao, 0, 1))
    even = gauss(tone.astype(F), 2.4) / np.maximum(gauss(M.astype(F), 2.4), 1e-3)      # (where it is smooth anyway: smooth all the way, so that no shade has a ragged edge)
    w = np.exp(-((tone - even) / 0.028) ** 2) * M
    tone = tone + (even - tone) * w
    out = {"grid": R, "mask": M, "bone": gauss(tone.astype(F), 0.7), "tooth": gauss(np.where(M, th, 0).astype(F), 0.55), "eye": ey.astype(F), "pupil": pu.astype(F), "what": what, "rim": gauss(np.where(M & ~deep, rim, 0).astype(F), 0.8), "spot": spot, "ember": "ember" in skull.extra, "turned": rot, "look": skull.look or ("pin" if skull.rage < 0.3 else "ring")}
    if len(_SEEN) > 60:
        _SEEN.clear()
    if keep:
        _SEEN[key] = out
    return out


def filled(M):
    """The mask without holes."""
    out = np.zeros((M.shape[0] + 2, M.shape[1] + 2), bool)
    free = np.pad(~M, 1, constant_values=True)
    out[0] = out[-1] = True
    out[:, 0] = out[:, -1] = True
    while True:                                                               # what the outside reaches
        q = out.copy()
        q[1:] |= q[:-1]; q[:-1] |= q[1:]; q[:, 1:] |= q[:, :-1]; q[:, :-1] |= q[:, 1:]
        q &= free
        q |= out
        if (q == out).all():
            return ~out[1:-1, 1:-1]
        out = q


def ramp(C, n):
    return [mix(C[min(len(C) - 2, int(i / (n - 1) * (len(C) - 1)))], C[min(len(C) - 2, int(i / (n - 1) * (len(C) - 1))) + 1], i / (n - 1) * (len(C) - 1) - min(len(C) - 2, int(i / (n - 1) * (len(C) - 1)))) for i in range(n)]


TONGUE = ["#12020A", "#4A0820", "#A01638", "#E0405C", "#FF8A98", "#FFD8DC"]
IRIS = {"ring": ((0.42, "dark"), (0.37, "iris2"), (0.31, "iris"), (0.22, "pale"), (0.135, "hole")), "ice": ((0.36, "iris"), (0.32, "pale"), (0.13, "iris2"), (0.085, "hole")), "pin": ((0.20, "dark"), (0.16, "pale"), (0.075, "hole"))}


_SHADES = {}


def shades(C, n):
    """Where to cut so that every shade is as far from the next as all the others are: none of the steps is seen."""
    key = (tuple(C), n)
    if key not in _SHADES:
        q = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in ramp(C, 800)], float)
        d = np.concatenate([[0], np.cumsum(np.abs(np.diff(q, axis=0)).max(1) + 0.02)])
        _SHADES[key] = np.interp(np.linspace(0, d[-1], n + 1)[:-1], d, np.linspace(0, 1, 800)).tolist() + [1.0]
    return _SHADES[key]


def layers(view, levels=110, small=False, C=None):
    """The picture as fields, one over the other from the back: (above 0 where it is, what, how light)."""
    from .ugkit import gauss
    R = view["grid"]
    solid = filled(view["mask"]).astype(F)
    M = gauss(solid, 1.5) if small else np.maximum(gauss(view["mask"].astype(F), 0.7), gauss(solid, 1.5))
    k_ = R.s / (2.3 / 270)                                                    # (the line is as broad at every size)
    for a, t, c in ((7.0, 0.10, 0.0), (3.2, 0.10, 1.0), (1.7, 0.14, 2.0), (1.0, 0.30, 1.0)) if not small else ((2.9, 0.12, 1.0), (1.9, 0.20, 2.0), (1.5, 0.38, 1.0)):
        yield (gauss(solid, a / k_ if not small else a) - t) * 4, "line", c
    yield (M - 0.5) * 6, "line", 1.0
    for name, k, role, n in (("bone", 0, "bone", levels), ("tooth", 1, "tooth", max(18, levels // 3) if not small else 7), ("bone", 3, "tongue", max(18, levels // 2) if not small else 7), ("eye", 2, "eye", max(16, levels // 3) if not small else 6)):
        here = view["what"] == k
        if not here.any():
            continue
        part = (gauss(here.astype(F), 1.1 if k == 2 or small else 0.6) - 0.5) * 6 if k else (M - 0.5) * 6
        if k:
            yield np.minimum((gauss(here.astype(F), 0.9) - 0.34) * 6, (M - 0.5) * 6), "line", 1.0
        T = view[name] if k != 3 else view[name] * 1.15
        at = shades(C, n) if C and not k else [i / n for i in range(n + 1)]
        for i in range(0 if k else 1, n):
            G = np.minimum((T - at[i]) * 12, part)
            if float(G.max()) > 0:
                yield G, role, (at[i] + at[i + 1]) / 2 if C and not k else i / (n - 1)
        if name == "bone" and k == 0 and not small:
            tones, nb = (min(40, levels // 2 + 3), 22) if levels > 60 else (20, 15) if levels > 30 else (12, 8)
            for i in range(nb):                                                # the light from behind: it comes on softly, over what tone is there
                band = np.minimum((view["rim"] - 0.05 - 0.62 * (i / nb) ** 1.2) * 12, part)
                if float(band.max()) <= 0:
                    break
                for j in range(tones if i < 0.78 * nb else 1):
                    G = np.minimum(np.minimum(band + 0.02 * j, part), (T - j / tones) * 12) if j else band     # (each a hair broader: no dark seam)
                    if float(G.max()) > 0:
                        yield G, "rim", ((j + 0.5) / tones if i < 0.78 * nb else 0.5, (i + 1) / nb)
        if k == 2 and view["ember"]:                                          # no eyes: a coal in each socket
            n = 20 if not small else 8
            for sx in (-1, 1):
                u, v, w = view["turned"] @ V(sx * 0.225, 0.0, 0.40)
                if w < 0.05:
                    continue
                q = np.hypot(R.X - u, R.Y + v)
                for i in range(n):
                    yield np.minimum(np.minimum((0.185 * (1 - i / n) ** 1.35 + 0.012 - q) * 30, (0.20 + 0.6 * i / n - view["bone"]) * 12), (M - 0.5) * 6), "ember", i / n
        elif k == 2:
            for a, c in IRIS[view["look"]]:
                yield np.minimum((a - view["pupil"]) * 8, part), "iris", c
            if not small:
                yield np.minimum((0.075 - np.hypot(view["spot"][0], view["spot"][1])) * 20, part), "iris", "lamp"


class Paint:
    """What colour each of these is."""
    def __init__(self, hue="green", iris="#62BCE8", fire="#FF3A10", rim=None):
        self.C = C = BONE[hue] if isinstance(hue, str) else list(hue)
        self.R = {"bone": ramp(C, 501), "tooth": ramp(TOOTH, 501), "tongue": ramp(TONGUE, 501), "eye": ramp(EYE, 501)}
        self.line = [mix(C[0], C[1], 0.3), C[0], mix(C[5], C[6], 0.5)]
        self.iris = {"dark": mix(iris, "#02060A", 0.75), "iris2": mix(iris, "#02060A", 0.25), "iris": iris, "pale": mix(iris, "#FFFFFF", 0.60), "hole": "#020406", "lamp": "#FFFFFF"}
        self.fire, self.rim = fire, rim

    def __call__(self, role, v):
        if role == "line":
            return self.line[int(v)]
        if role == "iris":
            return self.iris[v]
        if role == "ember":
            return mix(mix(self.C[0], self.fire, min(1, ((v * 20 + 1) / 15) ** 1.5)), "#FFF6C8", max(0, (v * 20 - 14) / 5))
        if role == "rim":
            if not self.rim:
                return None
            t, a = v
            own = mix(mix(self.rim, "#000000", max(0, 0.45 - t)), "#FFFFFF", max(0, (a - 0.72) * 2.2))
            return mix(self.R["bone"][int(t * 500 + 0.5)], own, min(1, 1.15 * a))
        return self.R[role][int(v * 500 + 0.5)]


def draw(doc, view, x, y, r, turn=0.0, hue="green", layer="Skulls", iris="#62BCE8", levels=110, fire="#FF3A10", rim=None):
    """On the page: x, y the middle, r its size, turn in the page."""
    from .trippy import _over, _path
    R, ink = view["grid"], Paint(hue, iris, fire, rim)
    co, si = math.cos(turn), math.sin(turn)
    for G, role, v in layers(view, levels, C=ink.C):
        c = ink(role, v)
        p = _path(_over(G, 0.0), (R.x0, R.y0, R.s), (1.9 if levels > 60 else 3.0) if role in ("bone", "rim") else 0.9) if c else None
        if p is None:
            continue
        q = type(p)()
        q.cmds = [(k[0], *(w for i in range(1, len(k), 2) for w in (x + r * (k[i] * co - k[i + 1] * si), y + r * (k[i] * si + k[i + 1] * co)))) for k in p.cmds]
        doc.add(layer, Shape(q, evenodd=True, fill=c))


# ---------------------------------------------------------------- small ones that hover round a logo and turn (orbs.py)
FLY = {"skulls": ("clenched", "glare", "scream", "hollow", "bug", "sharp", "howl"), "skull_lean": ("glare",), "skull_howl": ("howl",), "skull_sharp": ("sharp",), "skull_ram": ("ram",), "skull_tusks": ("brute",), "skull_bare": ("bare",), "skull_bug": ("bug",), "skull_mean": ("clenched",), "skull_scream": ("scream",), "skull_devil": ("devil",), "skull_glow": ("hollow",), "skull_fangs": ("vampire",), "skull_eye": ("third",)}
KINDS = {"skulls": "Airbrushed skulls, mixed", "skull_lean": "Lean skulls with icy eyes", "skull_howl": "Howling skulls", "skull_sharp": "Skulls with pointed teeth", "skull_ram": "Skulls with ram horns", "skull_tusks": "Brutes with tusks", "skull_bare": "Bare skulls, empty eyes", "skull_bug": "Bug-eyed skulls", "skull_mean": "Airbrushed skulls", "skull_scream": "Screaming skulls", "skull_devil": "Devil skulls", "skull_glow": "Skulls with glowing eyes", "skull_fangs": "Vampire skulls", "skull_eye": "Three-eyed skulls"}
_CUTS = {}


def cut(who, step, many, n, levels, hue):
    """One of them in a still picture: [(what, how light, rings)], 1 being its radius. It faces us, more or less."""
    key = (who, step, many, n, levels, hue)
    out = _CUTS.get(key)
    if out is None:
        from .trippy import _over
        a = TAU * step / many
        view = seen(Skull(**CAST[who][0]), 1.5 * (step / max(1, many - 1) - 0.5), 0.05 + 0.10 * math.sin(a), n, None if n > 200 else "airskull " + who, False)
        R, k = view["grid"], F(0.84)
        out = []
        for G, role, v in layers(view, levels, n <= 200, hue):
            r = [(np.array(q, F) * F(R.s) + np.array([R.x0, R.y0 - 0.06], F)) * k for q in _over(G, 0.0) if len(q) > 3]
            if r:
                out.append((role, v, r))
        if len(_CUTS) > 200:
            _CUTS.clear()
        _CUTS[key] = out
    return out


_INK, _FACES = {}, {}


def colours(own, C, finish="gold"):
    """What bone it has, for things.SKULL."""
    from . import things
    hue = things.SKULL.get()
    if hue == "mixed":
        hue = ("green", "purple", "fire", "blue", "pink", "red", "gold", "bone")[own // 409 % 8]
    if hue == "stone":                                                        # of the colour of the stones
        return ("#030303", mix("#000000", C[0], 0.5), C[0], C[1], C[2], C[3], C[4], "#FFFFFF")
    return BONE[hue if hue in BONE else ("gold" if finish == "gold" else "chrome") if hue == "metal" else "green"]


def _turned(step, many, sway=False):
    """It looks at us longer than away."""
    a = TAU * step / many
    if sway:                                                                  # (large ones that pass before the word: never from behind)
        return 0.80 * math.sin(a), 0.05 + 0.10 * math.sin(a + 1)
    return a - 0.80 * math.sin(a), 0.05 + 0.10 * math.sin(a + 1)


def _painted(who, ink, hue, px, w, sway=False):
    """For a frame of a video: (a picture of it with what it covers, points for every unit, where its grid begins)."""
    from .skullart import face
    q = 20.0
    while q < px:
        q *= 1.25
    n, many = (230, 240) if q > 150 else (150, 240) if q > 75 else (96, 120)
    step = int(w * many + 0.5) % many
    key = (who, step, hue, q, sway)
    got = _FACES.get(key)
    if got is None:
        view = seen(Skull(**CAST[who][0]), *_turned(step, many, sway), n, "airskull " + who, False)
        c, m = face(view, ink, q, True)
        if sum(a[0].nbytes for a in list(_FACES.values())) > 2.5e8:
            _FACES.clear()
        _FACES[key] = got = (np.concatenate([c * m, m * 255], 2).clip(0, 255).astype(np.uint8), view["grid"].x0, view["grid"].y0 - 0.06)
    return (*got, q)


def fly(kind):
    """In the way of things.MAKE."""
    def go(P, x, y, r, t, own, C, turns, finish="gold"):
        from . import things
        live, sway = things.LIVE.get(), things.SWAY.get()
        who = FLY[kind][own % len(FLY[kind])]
        hue = tuple(colours(own, C, finish))
        if hue not in _INK:
            _INK[hue] = Paint(hue)
        ink = _INK[hue]
        w = (turns * (t or 0.0) + (own % 997) / 997) % 1.0
        roll = 0.24 * (1 if own // 7 % 2 else -1) * (0.3 + 0.7 * ((own // 11) % 97) / 97) + 0.10 * math.sin(TAU * (w + 0.2)) * bool(live)
        if live:
            def paint(img, k, cv):
                e = 0.84 * r * k
                im, x0, y0, q = _painted(who, ink, hue, e, w, sway)
                co, si, L = math.cos(roll) * e / q, math.sin(roll) * e / q, 2.0 * r * k
                a, b = max(0, int(x * k - L)), max(0, int(y * k - L))
                c, d = min(img.shape[1], int(x * k + L) + 1), min(img.shape[0], int(y * k + L) + 1)
                if c - a < 2 or d - b < 2:
                    return
                u, v = x0 * q, y0 * q
                M = np.array([[co, -si, x * k - a + u * co - v * si], [si, co, y * k - b + u * si + v * co]], np.float64)
                got = cv.warpAffine(im, M, (c - a, d - b), flags=cv.INTER_LINEAR).astype(F)
                sub = img[b:d, a:c]
                out = sub * (1 - got[..., 3:] / 255) + got[..., :3]
                img[b:d, a:c] = (out + 0.5).clip(0, 255).astype(img.dtype) if img.dtype == np.uint8 else out
            P.append((None, paint))
            return
        big = r > 0.0 and things.BIG.get() and r > things.BIG.get()
        co, si = r * math.cos(roll), r * math.sin(roll)
        A = np.array([[co, si], [-si, co]], F)
        for role, v, rings in cut(who, int(w * 12 + 0.5) % 12, 12, 260 if big else 190, 90 if big else 40, hue):
            c = ink(role, v)
            if c:
                P.append(([(q @ A + np.array([x, y], F)).tolist() for q in rings], c))
    return go


MAKE = {k: fly(k) for k in KINDS}
HUES = {"auto": "Green", **{k: k.capitalize() for k in BONE if k not in ("green",)}, "mixed": "Each its own", "stone": "The color of the stones", "metal": "Gold and chrome"}


# the twelve: how each of them is made, and how it is seen (yaw, pitch, turn)
CAST = {"clenched": (dict(shape=(0.0, 0.0, 0.10)), 0, 0.02, 0), "scream": (dict(jaw=0.5, shape=(-0.05, 0.08, -0.06)), 0.42, -0.05, -0.1), "sneer": (dict(shape=(0.06, -0.05, 0.05)), -0.62, 0.1, 0.12), "laugh": (dict(jaw=0.36, rage=0.6, shape=(0.10, -0.08, 0.12)), 0.22, -0.25, 0.1),
        "stare": (dict(rage=0.1, eye=1.18, jaw=0.10, shape=(0.14, 0.16, -0.14)), 0, 0, 0), "cracked": (dict(extra=("gap",), shape=(0.0, 0.04, 0.0)), 0.34, 0.08, 0), "devil": (dict(extra=("horns",), jaw=0.16, rage=1.25, shape=(-0.06, -0.04, -0.10), long=0.10), 0, 0.12, 0),
        "vampire": (dict(extra=("fangs",), jaw=0.3, shape=(-0.04, 0.02, -0.08), long=0.06), -0.35, 0, 0), "third": (dict(extra=("third",), jaw=0.05, shape=(0.10, 0.14, 0.0)), 0, 0.06, 0), "tongue": (dict(extra=("tongue",), jaw=0.46, rage=0.8, shape=(0.06, -0.04, 0.10)), 0.28, 0.02, 0.08),
        "spikes": (dict(extra=("spikes",), rage=1.2, shape=(0.0, -0.10, 0.14)), 0.5, 0.05, 0), "hollow": (dict(extra=("ember",), rage=0.9), -0.25, 0.05, 0),
        # leaner ones: a smooth forehead, a large nose, hollow cheeks and pale eyes
        "glare": (dict(mold=(1.45, 0.25, 1.0), look="ice", gaze=(0.32, 0.05), rage=1.15, shape=(0.06, 0.06, -0.10)), -0.30, 0.10, -0.06), "grin": (dict(mold=(1.35, 0.2, 0.9), look="ice", jaw=0.12, rage=0.9, shape=(0.02, 0.10, -0.05)), 0.40, 0.02, 0.06),
        "howl": (dict(mold=(1.4, 0.3, 1.0), look="ice", jaw=0.60, rage=1.1, long=0.05, shape=(0.04, 0.06, -0.10)), -0.34, -0.22, 0.10), "bug": (dict(mold=(1.25, 0.0, 0.8), look="pin", eye=1.10, rage=-0.25, jaw=0.05, shape=(0.10, 0.10, -0.08)), 0.10, 0.0, 0.03),
        "side": (dict(mold=(1.4, 0.3, 1.1), look="ice", jaw=0.34, gaze=(-0.3, 0.0), shape=(0.0, 0.05, 0.0)), 0.95, 0.06, 0.05), "under": (dict(mold=(1.35, 0.5, 0.9), look="ice", rage=1.35, gaze=(0.0, 0.12), shape=(0.10, 0.04, -0.14)), 0.18, 0.42, -0.10),
        "brute": (dict(build=0.55, mold=(1.2, 1.3, 0.2), rage=1.45, eye=0.86, extra=("tusks",), shape=(-0.10, -0.12, 0.24)), 0, 0.05, 0), "ghoul": (dict(mold=(1.6, 0.0, 1.3), look="ice", jaw=0.26, long=0.20, rage=0.7, eye=1.06, shape=(0.02, 0.10, -0.22)), -0.18, 0.02, 0),
        "ram": (dict(mold=(1.35, 0.5, 0.8), look="ice", rage=1.3, extra=("ram",), jaw=0.10, shape=(-0.06, 0.0, -0.06)), 0, 0.06, 0), "sharp": (dict(mold=(1.3, 0.6, 0.7), extra=("sharp",), jaw=0.26, rage=1.25, shape=(0.02, 0.0, 0.06)), 0.26, 0.0, -0.05),
        "bare": (dict(mold=(1.5, 0.0, 1.0), eye=0.0, rage=0.55, shape=(0.06, 0.06, -0.08)), -0.24, 0.04, 0), "cackle": (dict(mold=(1.3, 0.2, 0.9), look="pin", jaw=0.48, rage=0.5, eye=1.05, extra=("gap",), shape=(0.10, 0.02, -0.04)), 0.30, -0.18, 0.14)}


def smoke(doc, rng, hue, x, y, r, rim=None, much=1.0, layer="Smoke"):
    """Curls of it, laid on softly round a place and lost toward the edges; fine specks of paint over them."""
    from . import bling as B
    from .airbrush import Spray
    from .neon90 import field
    W, H = doc.width, doc.height
    C = BONE[hue] if isinstance(hue, str) else hue
    a = np.random.default_rng(rng.getrandbits(32))
    s = max(W, H) / 260
    Y, X = np.mgrid[0:int(H / s) + 4, 0:int(W / s) + 4].astype(F)
    px, py = (X - 1.5) * s, (Y - 1.5) * s
    m = min(W, H) / s
    low = lambda k: B._noise(a, *X.shape, max(3, int(m / k))) - 0.5
    wx, wy = 1.5 * low(2.2) + 0.5 * low(5), 1.5 * low(2.2) + 0.5 * low(5)
    u, v = (px - x) / r + wx, (py - y) / r + wy
    t = np.arctan2(v, u)
    D = np.hypot((px - x) / r, (py - y) / r)
    Z = 0.5 + 0.5 * np.sin(3.0 * t + 4.2 * np.hypot(u, v) + 5 * low(3))
    T = 1.35 * much * (0.20 + 0.80 * Z ** 1.9) * np.clip(1.36 - 0.56 * D, 0, 1) ** 1.2 * (0.75 + 0.9 * low(6))
    L = [C[0], mix(C[0], C[1], 0.7), C[1], mix(C[1], C[2], 0.6), C[2], mix(C[2], C[3], 0.6), C[3]]
    if rim:
        L = [C[0], mix(C[0], rim, 0.10), mix(C[1], rim, 0.22), mix(C[1], rim, 0.45), mix(C[2], rim, 0.60), mix(C[2], rim, 0.8), rim]
    field(doc, np.clip(0.82 * T, 0, 0.99), ramp(L, 120), s, layer)
    S_ = Spray(doc, rng.getrandbits(30))
    S_.edge = True
    q = np.clip(1 - np.hypot(S_.X - x, S_.Y - y) / (2.1 * r), 0, 1)
    S_.put(0.07 * q, L[-1], layer, 0.0008)
    S_.put(0.02 * q, C[5], layer, 0.0009)
