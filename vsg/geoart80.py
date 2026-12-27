"""Figures the wind takes apart (own designs). A body breaks up into leaves, snowflakes, petals or butterflies, they blow about,
and they come together again as another body:
  drift_figures - bodies and flocks made of glowing points on black
  flock_figures - bodies built out of the leaves and snowflakes themselves"""
import math
import random


import numpy as np
from PIL import Image, ImageDraw

from . import anim, params
from .acts import ACTS, act
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import _out
from .geoart70 import _shape
from .moves import MOVES, pose
from .overprint import SC, _to_path

TAU = math.tau
R_ = math.radians


# ---------------------------------------------------------------- bodies: rounded limbs in space, y down, z to the viewer, about 1 tall
def _dir(a, b=0.0):
    a, b = R_(a), R_(b)
    return np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)])


def _human(name, w, alien=False):
    """[(from, to, thickness at both ends), ...] of someone in the middle of a movement; w: seconds since its best moment."""
    J = act(name, w) if name in ACTS else pose(name, w)
    hips, spine, neck, top, arm0, el0, wr0, ha0, arm1, el1, wr1, ha1, hi0, kn0, an0, to0, hi1, kn1, an1, to1 = J
    thin = 0.74 if alien else 1.0
    L = []
    add = lambda a, b, r0, r1=None: L.append((a, b, r0 * thin, (r0 if r1 is None else r1) * thin))
    unit = lambda v: v / (np.linalg.norm(v) + 1e-9)
    up = unit(neck - hips)
    side, wide = (hi1 - hi0) / 2, unit(arm1 - arm0)
    low = (hi0 + hi1) / 2
    add(low - side * 0.55, low + side * 0.55, 0.062)
    waist, chest = low + (spine - low) * 0.80, neck - up * 0.085
    add(low, waist, 0.063, 0.057)
    add(waist, chest, 0.057, 0.060 if alien else 0.066)
    add(chest - wide * 0.040, chest + wide * 0.040, 0.058)
    h = unit(unit(top - neck) + up * 0.35)
    add(neck - up * 0.03, neck + h * 0.050, 0.030, 0.027)
    c = neck + h * 0.108
    if alien:
        L.append((c - h * 0.015, c + h * 0.060, 0.044, 0.088))
    elif name in ACTS:                                                        # these think: the chin shows where they look
        front = np.cross(h, wide)
        front = front if front[2] - front[1] * 0.2 > 0 or name == "fall" and front[2] > 0 else -front
        L.append((c + front * 0.026 - h * 0.026, c - front * 0.008 + h * 0.022, 0.038, 0.060))
    else:
        L.append((c - h * 0.020, c + h * 0.022, 0.050, 0.062))
    for a, e, q, t in ((arm0, el0, wr0, ha0), (arm1, el1, wr1, ha1)):
        a = a + (chest - a) * 0.12
        add(chest + up * 0.030, a, 0.044, 0.036)
        add(a, e, 0.036, 0.026)
        add(e, q, 0.027, 0.018)
        z = 1.25 if name in ACTS else 1.0                                     # quiet figures speak with their hands: a little larger
        add(q, q + unit(unit(t - q) + unit(q - e)) * 0.056 * z, 0.019 * z, 0.011 * z)
    for a, k, q, t in ((hi0, kn0, an0, to0), (hi1, kn1, an1, to1)):
        a = a + (low - a) * 0.15
        d = q - k
        add(a, k, 0.057, 0.036)
        add(k, k + d * 0.35, 0.035, 0.035)
        add(k + d * 0.35, q, 0.035, 0.021)
        add(q, t, 0.022, 0.013)
    eyes = []
    if alien:
        front = np.cross(h, wide)
        front = front if front @ np.array([0, 0, 1.0]) > 0 else -front
        eyes = [(c + h * 0.020 + wide * sg * 0.034 + front * 0.050, wide * sg * 0.90 + h * 0.44, 0.034, 0.019) for sg in (-1, 1)]
    return L, eyes


def _beast(kind, w):
    """A deer, horse or wolf from the side, looking left."""
    P = lambda x, y, z=0.0: np.array([x, y, z])
    L = []
    add = lambda a, b, r0, r1=None: L.append((a, b, r0, r0 if r1 is None else r1))
    n = 0.018 * math.sin(w * 1.5)

    def leg(x, y, z, u, b, bend, long, short, r, beat, swing, fold):
        """One leg on its round: it reaches forward with a folded joint and pushes back straight."""
        g = TAU * (w * beat[0] + beat[1])
        u, b = u + swing * math.sin(g), b + swing * 0.8 * math.sin(g) + bend * fold * max(0.0, -math.cos(g))
        p = P(x, y, z)
        q = p + _dir(u) * long
        e = q + _dir(b) * short
        add(p, q, r[0], r[1])
        add(q, e, r[2], r[3])
        add(e, e + _dir(b - 32) * r[5], r[4], r[4] * 0.9)
    if kind == "deer":
        add(P(-0.17, -0.02), P(0.02, 0.005), 0.092, 0.080)
        add(P(0.02, 0.005), P(0.19, -0.02), 0.080, 0.088)
        add(P(-0.21, -0.06), P(-0.295, -0.255 + n), 0.066, 0.040)
        add(P(-0.295, -0.255 + n), P(-0.325, -0.315 + n), 0.040, 0.043)
        add(P(-0.325, -0.315 + n), P(-0.425, -0.275 + n), 0.040, 0.018)
        for z in (-1, 1):
            add(P(-0.300, -0.340 + n, z * 0.02), P(-0.245, -0.385 + n, z * 0.085), 0.016, 0.007)
            Q = [P(-0.318, -0.350 + n, z * 0.022), P(-0.290, -0.440 + n, z * 0.085), P(-0.225, -0.530 + n, z * 0.150), P(-0.240 - 0.02 * z, -0.640 + n, z * 0.165)]
            for a, b in zip(Q, Q[1:]):
                add(a, b, 0.0115, 0.0095)
            for a, d in ((Q[1], P(-0.075, -0.065, z * 0.02)), (Q[2], P(-0.085, -0.075, z * 0.02)), (Q[2], P(0.070, -0.060, z * 0.03)), (Q[3], P(0.050, -0.055, 0))):
                add(a, a + d, 0.0095, 0.006)
        for x, y, z, u, b, bend, f in ((-0.185, 0.03, 0.045, -4, 2, 1, 0.0), (-0.165, 0.03, -0.045, -4, 2, 1, 0.5), (0.205, 0.0, 0.045, 6, 4, 1, 0.25), (0.195, 0.0, -0.045, 6, 4, 1, 0.75)):
            leg(x, y, z, u, b, bend, 0.185, 0.215, (0.052, 0.024, 0.021, 0.0135, 0.016, 0.028), (0.75, f), 17, 34)
        add(P(0.265, -0.065), P(0.305, -0.015), 0.026, 0.012)
    elif kind == "horse":
        add(P(-0.17, 0.0), P(0.02, 0.015), 0.108, 0.098)
        add(P(0.02, 0.015), P(0.20, -0.01), 0.098, 0.108)
        add(P(-0.21, -0.05), P(-0.335, -0.265 + n), 0.086, 0.052)
        add(P(-0.335, -0.285 + n), P(-0.375, -0.275 + n), 0.050, 0.050)
        add(P(-0.375, -0.275 + n), P(-0.475, -0.165 + n), 0.044, 0.027)
        for z in (-1, 1):
            add(P(-0.335, -0.320 + n, z * 0.025), P(-0.325, -0.372 + n, z * 0.035), 0.014, 0.006)
        for i in range(7):                                                    # mane and tail in the wind
            f = i / 6
            a = P(-0.335 + 0.17 * f, -0.330 + 0.215 * f + n)
            k = w * 2.6 - f * 3
            add(a, a + P(0.075 + 0.012 * math.sin(k), -0.018 + 0.020 * math.cos(k)), 0.026, 0.009)
        a = P(0.285, -0.050)
        for i in range(5):
            b = a + P(0.052, 0.012 + 0.022 * i + 0.014 * math.sin(w * 2.6 - i * 0.8))
            add(a, b, 0.024 - 0.0015 * i, 0.0225 - 0.0015 * i)
            a = b
        for x, y, z, u, b, bend, f in ((-0.195, 0.04, 0.050, -14, -6, 1, 0.0), (-0.175, 0.04, -0.050, -14, -6, 1, 0.13), (0.215, 0.02, 0.050, 8, 26, 1, 0.50), (0.205, 0.02, -0.050, 8, 26, 1, 0.62)):
            leg(x, y, z, u, b, bend, 0.180, 0.195, (0.062, 0.030, 0.027, 0.018, 0.022, 0.036), (1.35, f), 40, 62)
        k = 0.055 * math.sin(TAU * w * 1.35 + 0.6)                            # it rocks as it gallops
        c, d, up = math.cos(k), math.sin(k), 0.022 * math.cos(TAU * w * 1.35)
        T = lambda p: np.array([p[0] * c - p[1] * d, p[0] * d + p[1] * c + up, p[2]])
        L = [(T(a), T(b), r0, r1) for a, b, r0, r1 in L]
    else:                                                                     # a wolf that howls
        add(P(-0.15, 0.0), P(0.03, 0.02), 0.092, 0.074)
        add(P(0.03, 0.02), P(0.18, 0.0), 0.074, 0.078)
        f = min(1.0, max(0.0, (w + 1.5) / 1.7))
        f = f * f * (3 - 2 * f)                                               # it lifts its head
        turn = lambda p, o, a: P(o[0] + (p[0] - o[0]) * math.cos(a) - (p[1] - o[1]) * math.sin(a), o[1] + (p[0] - o[0]) * math.sin(a) + (p[1] - o[1]) * math.cos(a), p[2])
        o0, o1 = P(-0.18, -0.04), P(-0.250, -0.195 + n)
        low, tip = -0.55 * (1 - f), -0.95 * (1 - f)
        N = lambda x, y, z=0.0: turn(P(x, y + n, z), o0, low)
        H = lambda x, y, z=0.0: turn(turn(P(x, y + n, z), o1, tip), o0, low)
        add(o0, N(-0.250, -0.185), 0.078, 0.056)
        add(N(-0.250, -0.205), H(-0.268, -0.250), 0.056, 0.050)
        add(H(-0.275, -0.265), H(-0.345, -0.375), 0.036, 0.018)
        for z in (-1, 1):
            add(H(-0.225, -0.262, z * 0.028), H(-0.160, -0.300, z * 0.045), 0.019, 0.006)
        a = P(0.245, -0.01)
        for i in range(5):
            b = a + P(0.040, 0.034 - 0.004 * i + 0.008 * math.sin(w * 2 - i))
            r = (0.026, 0.036, 0.040, 0.036, 0.024, 0.010)
            add(a, b, r[i], r[i + 1])
            a = b
        for x, y, z, u, b in ((-0.165, 0.03, 1, -6, 3), (-0.150, 0.03, -1, -24, 6), (0.190, 0.01, 1, -14, 26), (0.180, 0.01, -1, 10, 38)):
            p = P(x, y, z * 0.044)
            q = p + _dir(u) * 0.150
            e = q + _dir(b) * 0.170
            add(p, q, 0.050, 0.026)
            add(q, e, 0.024, 0.017)
            add(e, e + P(-0.034, 0.008), 0.018, 0.015)
    return L, []


NAMES = {**{k: q[0] for k, q in MOVES.items()}, **{k: q[0] for k, q in ACTS.items()}, "deer": "Deer", "horse": "Horse", "wolf": "Wolf", "alien": "Alien"}
BEASTS = ("deer", "horse", "wolf")


class Body:
    """A body on the page. .see(X, Y, w) = where it is seen and how bright, at the places X, Y of the page at the time w; .pins then ties
    every place that was hit (in reading order) to its limb."""

    def __init__(s, kind, yaw, box, flip, move=None, far=1.0, turn=0.0):
        s.kind, s.flip, s.move, s.turn = kind, flip, move, turn          # turn: how fast the camera goes round it
        s.yaw = yaw + (math.radians((ACTS.get(move) or MOVES[move])[1]) if move else 0.0)
        if anim.t() is not None and move in ACTS:                             # the camera goes round it all the time, and has its best view while the pose is held
            s.yaw += turn * 0.7
        s.first = ACTS[move][2] if move in ACTS else None                     # what the wind takes first
        s.lifted = {7: 6, 11: 10}.get(s.first)                                # the first limb of the arm it lifts
        s.shift = 0.0
        lo, hi = np.full(2, 9.0), np.full(2, -9.0)
        when = np.linspace(-3.4 if move in ACTS else -2.2, 1.8, 26)
        if anim.t() is None:                                                  # a picture shows the moment at which it reaches out the most
            def open_(w):
                Q = np.array([q[:2] for a, b, _r, _q in s.limbs(w)[0] for q in (a, b)])
                return float(np.hypot(*(Q - Q.mean(0)).T).mean() + 0.5 * np.ptp(Q[:, 0]))
            s.shift = 0.4 if kind in ("wolf", "deer") or move in ACTS else float(max(np.linspace(-1.6, 1.4, 31), key=open_))
            when = [0.0]
        for w in when:                                  # room for the whole movement
            for a, b, r, q in s.limbs(w * far)[0]:
                lo, hi = np.minimum(lo, np.minimum(a[:2] - r, b[:2] - q)), np.maximum(hi, np.maximum(a[:2] + r, b[:2] + q))
        x, y, w, h = box
        s.f = min(w / (hi[0] - lo[0]), h / (hi[1] - lo[1]), h * (1.75 if kind in BEASTS else 1.10))
        s.at = (x + w / 2 - (lo[0] + hi[0]) / 2 * s.f, y + h / 2 - (lo[1] + hi[1]) / 2 * s.f)

    def limbs(s, w):
        go = s.turn * w
        w = w + s.shift
        L, eyes = _beast(s.kind, w) if s.kind in BEASTS else _human(s.move, w, s.kind == "alien")
        a = s.yaw + go
        c, d, f = math.cos(a), math.sin(a), s.flip
        T = lambda p: np.array([(p[0] * c + p[2] * d) * f, p[1], p[2] * c - p[0] * d])
        return [(T(p), T(q), r0, r1) for p, q, r0, r1 in L], [(T(p), T(u), r0, r1) for p, u, r0, r1 in eyes]

    def _lie(s, L):
        """How every limb lies on the page. The short ones of trunk and head go by the whole spine and neck: their own direction would shake."""
        D = np.array([q[1][:2] - q[0][:2] for q in L])
        if s.kind not in BEASTS:
            D[:4] = L[2][1][:2] - L[1][0][:2]
            D[4:6] = L[5][1][:2] - L[4][0][:2]
        return D

    def layer(s, pin, w):
        """Which lies on top, for places tied to the limbs: whole arms and legs are in front of the trunk or behind it, and within them the order never changes."""
        i = pin[0]
        if s.kind in BEASTS:
            return np.zeros(len(i))
        L = s.limbs(w)[0]
        part = np.where(i < 6, 0, 1 + (i - 6) // 4)
        z = np.array([np.mean([L[q][0][2] + L[q][1][2] for q in range(len(L)) if (0 if q < 6 else 1 + (q - 6) // 4) == g]) for g in range(5)])
        return (np.argsort(np.argsort(z)) - 2.0)[part] * 0.01

    def follow(s, pin, w, depth=False):
        """Where places tied to the limbs (number, place along it, how far beside it, its direction then) are at the time w."""
        i, t, gap, a0 = pin
        L = s.limbs(w)[0]
        A, B = np.array([q[0][:2] for q in L])[i], np.array([q[1][:2] for q in L])[i]
        D, G = B - A, s._lie(L)[i]
        a = np.arctan2(G[:, 1], G[:, 0]) - a0
        f = np.clip(np.hypot(G[:, 0], G[:, 1]) / 0.05, 0, 1)                  # (a limb that points at us does not turn anything)
        c, d = f * np.cos(a) + 1 - f, f * np.sin(a)
        P = A + t[:, None] * D + np.stack([gap[:, 0] * c - gap[:, 1] * d, gap[:, 0] * d + gap[:, 1] * c], 1)
        if depth:
            zs = np.array([(q[0][2], q[1][2]) for q in L])[i]
            return P * s.f + np.array(s.at), (zs[:, 0] + t * (zs[:, 1] - zs[:, 0])) * s.f
        return P * s.f + np.array(s.at)

    def see(s, X, Y, w):
        L, eyes = s.limbs(w)
        x, y = (X - s.at[0]) / s.f, (Y - s.at[1]) / s.f
        A, B = np.array([q[0] for q in L]), np.array([q[1] for q in L])
        r0, r1 = np.array([q[2] for q in L]), np.array([q[3] for q in L])
        D = B - A
        DD = (D * D).sum(1) + 1e-9
        big = np.maximum(r0, r1)
        lo, hi = (np.minimum(A, B) - big[:, None]).min(0) - 0.01, (np.maximum(A, B) + big[:, None]).max(0) + 0.01
        hit, tone = np.zeros(X.shape, bool), np.zeros(X.shape)
        s.pins = None
        idx = np.nonzero(((x > lo[0]) & (x < hi[0]) & (y > lo[1]) & (y < hi[1])).ravel())[0]
        if not len(idx):
            return hit, tone
        P = np.stack([x.ravel()[idx], y.ravel()[idx], np.full(len(idx), hi[2])], 1)
        soft = 0.0085

        def far(P):
            V = P[:, None, :] - A[None]
            t = np.clip((V * D[None]).sum(2) / DD, 0, 1)
            d = np.sqrt(((V - t[..., None] * D[None]) ** 2).sum(2)) - (r0 + (r1 - r0) * t)
            e = d.min(1)
            return e - soft * np.log(np.exp(-(d - e[:, None]) / soft).sum(1))
        live, z_ = np.ones(len(idx), bool), np.zeros(len(idx), bool)
        for _ in range(26):
            k = np.nonzero(live)[0]
            if not len(k):
                break
            d = far(P[k])
            P[k, 2] -= np.maximum(d, 0.0) * 0.96
            near = d < 0.0022
            z_[k[near]] = True
            live[k[near | (P[k, 2] < lo[2])]] = False
        k = np.nonzero(z_)[0]
        if not len(k):
            return hit, tone
        Q, h = P[k], 0.004
        N = np.stack([far(Q + np.eye(3)[i] * h) - far(Q - np.eye(3)[i] * h) for i in range(3)], 1)
        N /= np.sqrt((N * N).sum(1))[:, None] + 1e-9
        rim = np.clip(1 - N[:, 2], 0, 1) ** 1.25
        sun = np.clip(N @ np.array([-0.55, -0.62, 0.56]), 0, 1)
        T = np.clip(0.17 + 0.66 * rim + 0.46 * sun ** 2.0, 0, 1)
        for c, u, a, b in eyes:                                               # the large dark eyes
            u = u / np.linalg.norm(u)
            V = Q - c
            q = (V * u).sum(1)
            o = V[:, :2] - q[:, None] * u[None, :2]
            T = np.where(((q / a) ** 2 + (o ** 2).sum(1) / b ** 2 < 1) & (N[:, 2] > 0.1), 0.0, T)
        V = Q[:, None, :] - A[None]                                           # which limb every place belongs to
        t = np.clip((V * D[None]).sum(2) / DD, 0, 1)
        i = (np.sqrt(((V - t[..., None] * D[None]) ** 2).sum(2)) - (r0 + (r1 - r0) * t)).argmin(1)
        t = t[np.arange(len(i)), i]
        s.pins = (i, t, Q[:, :2] - A[i, :2] - t[:, None] * D[i, :2], np.arctan2(*s._lie(L)[i].T[::-1]))
        s.shade = T
        hit.ravel()[idx[k]] = True
        tone.ravel()[idx[k]] = T
        return hit, tone


# ---------------------------------------------------------------- what the wind carries: outlines about 1 to every side, and the lines on them
def _thing(kind):
    """(parts, lines): parts = closed outlines, lines = [(points, thickness)]."""
    if kind == "leaf":
        P = []
        for sg in (1, -1):
            for i in range(26):
                f = (i / 25) if sg > 0 else 1 - i / 25
                P.append((sg * 0.50 * math.sin(math.pi * f ** 0.82) ** 0.9 * (1 + 0.07 * ((f * 9) % 1.0)), -0.95 + 1.65 * f))
        V = [([(0, -0.9), (0, 0.98)], 0.050)]
        for q in range(5):
            y = -0.50 + q * 0.24
            for sg in (1, -1):
                V.append(([(0, y + 0.16), (sg * (0.40 - 0.07 * abs(q - 2)), y - 0.10)], 0.030))
        return [P], V
    if kind == "maple":
        T = [(0.00, -1.00), (0.13, -0.66), (0.27, -0.72), (0.25, -0.30), (0.47, -0.54), (0.55, -0.38), (0.88, -0.44), (0.75, -0.18), (0.95, -0.06), (0.52, 0.22), (0.56, 0.38), (0.07, 0.31)]
        P = T + [(0.045, 0.95), (-0.045, 0.95)] + [(-x, y) for x, y in T[::-1]][:-1]
        return [P], [([(0, -0.8), (0, 0.4)], 0.045)] + [([(0, 0.26), (sg * x, y)], 0.034) for sg in (1, -1) for x, y in ((0.66, -0.26), (0.36, 0.28))]
    if kind == "snow":
        V = []
        for k in range(6):
            a = TAU * k / 6
            c, s = math.cos(a), math.sin(a)
            t = lambda x, y: (x * c - y * s, x * s + y * c)
            V.append(([t(0, 0), t(0.98, 0)], 0.085))
            for r, e in ((0.42, 0.24), (0.70, 0.26)):
                V += [([t(r, 0), t(r + e * 0.62, sg * e)], 0.070) for sg in (1, -1)]
            V.append(([t(0.22, 0), (0.22 * math.cos(a + TAU / 6), 0.22 * math.sin(a + TAU / 6))], 0.060))
        return [], V
    if kind == "petal":
        P = [(0.56 * math.sin(math.pi * min(1, f * 1.04)) ** 0.75 * (0.55 + 0.65 * f), 0.90 - 1.72 * f) for f in (i / 24 for i in range(25))]
        P = P + [(0.0, -0.66)] + [(-x, y) for x, y in P[::-1]]
        return [P], [([(0, 0.75), (sg * 0.16, -0.30)], 0.035) for sg in (-1, 0, 1)]
    if kind == "butterfly":
        up = [(0.05, -0.10), (0.20, -0.52), (0.52, -0.86), (0.90, -0.88), (0.98, -0.62), (0.86, -0.24), (0.56, 0.02), (0.05, 0.06)]
        lo = [(0.05, 0.04), (0.48, 0.10), (0.72, 0.30), (0.66, 0.60), (0.44, 0.84), (0.24, 0.66), (0.05, 0.20)]
        P = [_round(q) for q in (up, lo)]
        P += [[(-x, y) for x, y in q] for q in P]
        return P, [([(0, -0.42), (0, 0.46)], 0.10)] + [([(sg * 0.06, -0.05), (sg * x, y)], 0.032) for sg in (1, -1) for x, y in ((0.62, -0.64), (0.78, -0.40), (0.48, 0.46), (0.52, 0.28))]
    if kind == "feather":
        P = [(0.26 * math.sin(math.pi * f) ** 0.6 * (1 - 0.10 * ((f * 8) % 1.0)) + 0.10 * math.sin(f * 3), -0.95 + 1.45 * f) for f in (i / 24 for i in range(25))]
        Q = [(-0.22 * math.sin(math.pi * f) ** 0.6 * (1 - 0.12 * ((f * 7) % 1.0)) + 0.10 * math.sin(f * 3), -0.95 + 1.45 * f) for f in (1 - i / 24 for i in range(25))]
        return [P + Q], [([(0.10 * math.sin(f * 3), -0.95 + 1.45 * f) for f in (i / 10 * 1.32 for i in range(11))], 0.045)]
    if kind == "star":
        return [[((1.0 if i % 2 == 0 else 0.46) * math.sin(TAU * i / 10), -(1.0 if i % 2 == 0 else 0.46) * math.cos(TAU * i / 10)) for i in range(10)]], [([(0, 0), (0.46 * math.sin(TAU * i / 10), -0.46 * math.cos(TAU * i / 10))], 0.03) for i in (1, 3, 5, 7, 9)]
    H = _shape("heart", 0.94, 60)
    if kind == "heart":
        return [H], []
    P = []                                                                    # a shamrock
    for k in range(3):
        a = TAU * k / 3
        P.append([((x * 0.50) * math.cos(a) - (y * 0.50 - 0.46) * math.sin(a), (x * 0.50) * math.sin(a) + (y * 0.50 - 0.46) * math.cos(a)) for x, y in H])
    return P, [([(0, 0), (0.05, 0.5), (0.16, 0.95)], 0.085)] + [([(0, 0), (0.62 * math.sin(TAU * k / 3), -0.62 * math.cos(TAU * k / 3))], 0.04) for k in range(3)]


def _round(P, n=5):
    """The closed outline P with its corners made soft."""
    out = []
    for i, (x, y) in enumerate(P):
        (a, b), (c, d) = P[i - 1], P[(i + 1) % len(P)]
        for e in range(n):
            t = e / (n - 1)
            p, q = ((x + a) / 2, (y + b) / 2), ((x + c) / 2, (y + d) / 2)
            out.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * x + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * y + t * t * q[1]))
    return out


# many, one, colours on black, the same for light pages
KINDS = {"leaf": ("Leaves", ["#FF7A1A", "#FFC23A", "#E8381A", "#C8D848"], ["#C8501A", "#E08A1A", "#9A2A1A", "#7A8A2A"]),
         "maple": ("Maple Leaves", ["#FF4A1A", "#FF9A2A", "#E01E2A", "#FFD04A"], ["#C0301A", "#D8701A", "#8E1A22", "#E0A02A"]),
         "green": ("Green Leaves", ["#5AE07A", "#B8F05A", "#1FC8A0", "#E8FFB0"], ["#1F7A3A", "#5A9A2A", "#0E5A4A", "#8AB83A"]),
         "snow": ("Snowflakes", ["#FFFFFF", "#A8E4FF", "#5AB4FF", "#B0B8FF"], ["#2A6AC8", "#5AA0E0", "#1A3A8A", "#7A8AD8"]),
         "petal": ("Cherry Petals", ["#FF9AC0", "#FFD0E0", "#FF5A9A", "#FFFFFF"], ["#E0487E", "#F08AB0", "#B0285E", "#F4B0C8"]),
         "butterfly": ("Butterflies", ["#3A8AFF", "#6AD0FF", "#8A7AFF", "#4AF0E0"], ["#1F5AC8", "#3A9AD8", "#4A3AB0", "#0E8A9A"]),
         "monarch": ("Butterflies", ["#FF7A1A", "#FFB03A", "#FF5A2A", "#FFE08A"], ["#D8501A", "#F0901A", "#A8301A", "#E8B03A"]),
         "feather": ("Feathers", ["#FFFFFF", "#B8D8FF", "#FFE0A8", "#C8B8FF"], ["#4A5A8A", "#8A6AA0", "#2A8A9A", "#B07A4A"]),
         "star": ("Stars", ["#FFE04A", "#FFFFFF", "#FFA82A", "#FFF0A8"], ["#E09A1A", "#C85A1A", "#2A3A8A", "#F0B82A"]),
         "heart": ("Hearts", ["#FF2A5A", "#FF8AA8", "#FF5A3A", "#FFD0DA"], ["#C8143A", "#F0608A", "#8A0A2A", "#F09AA8"]),
         "clover": ("Shamrocks", ["#2AE05A", "#A8F05A", "#0FB87A", "#E8FFC0"], ["#0F7A3A", "#4A9A2A", "#065A3A", "#7AB83A"])}
LIKE = {"green": "leaf", "monarch": "butterfly"}
PAIRS = [("leaf", "snow"), ("leaf", "snow"), ("maple", "snow"), ("maple", "snow"), ("green", "leaf"), ("petal", "maple"), ("petal", "snow"), ("green", "butterfly"), ("butterfly", "petal"), ("green", "monarch"), ("petal", "butterfly"), ("snow", "star"), ("green", "snow"), ("feather", "snow")]


def _cast(rng):
    """Who turns into what: [(kind of body, pose), ...] and the two flocks between them."""
    ch = rng.choice
    a, b = rng.sample(sorted(MOVES), 2)
    r = rng.random()
    if r < 0.50:
        who = [("human", a), ("human", b)]
    elif r < 0.84:
        who = [("human", a), (ch(BEASTS), None)]
    elif r < 0.92:
        who = rng.sample([(q, None) for q in BEASTS], 2)
    else:
        who = [("alien", ch(["walk", "reach", "pirouette", "whirl", "jacks"])), ("human", b)]
    if rng.random() < 0.5:
        who.reverse()
    return who, list(ch(PAIRS))


class Flight:
    """The whole round: body 0, flock 0, body 1, flock 1 and back again. Lengths in shorter page sides."""
    GO, OUT, COME, IN = 0.13, 0.36, 0.62, 0.37                                         # when it starts to break up and how long that takes, when the first arrive and how long until the last

    def __init__(s, rng, W, H, who, n, step):
        m = min(W, H)
        s.X, s.Y = W / m, H / m
        s.rng = rng
        s.wind = rng.choice([-1, 1])
        s.twister = rng.random() < 0.62                                       # a whirlwind, or a wind that blows across
        s.round = rng.choice([-1, 1])                                         # which way it (and the camera) goes round
        s.half = 5.0 if anim.t() is None else anim.seconds() / 2
        s.bodies = []
        s.calm = any(move in ACTS for _k, move in who)
        if s.calm:                                                            # a quiet scene is held a little longer
            s.GO, s.OUT, s.COME, s.IN = 0.22, 0.38, 0.62, 0.34
        s.two = True
        own = random.Random(str(rng.getstate()[1][:7]))
        s.long = own.random() < 0.30                                          # one figure, and then nothing but the storm for most of the round
        s.lost = own.choice([0, 0, 7, 9, 12])                                 # one in so many never joins a body: it circles all the time
        s.trip = {"push": own.uniform(0.30, 0.50), "roll": own.uniform(0.05, 0.10) * own.choice([-1, 1]), "pan": own.uniform(0.7, 1.2), "a": own.uniform(0, TAU), "b": own.uniform(0, TAU), "c": own.uniform(0, TAU)}      # what the camera does
        if anim.t() is not None:                                              # a video: the storm gets time of its own
            sec = anim.seconds()
            s.two = sec >= 18 and not s.long                                                 # short ones show one figure that comes back, long ones two
            H = s.half = sec / 2 if s.two else sec
            hold, out, come = (1.9 if s.calm else 1.0), 2.0, 2.4
            storm = max(H - hold - out - come, (0.62 if s.long else 0.46) * H)
            z = (H - storm) / (hold + out + come)
            hold, out, come = hold * z, out * z, come * z
            s.GO = 0.6 * hold / H
            s.OUT, s.COME, s.IN = out / H, s.GO + (out + storm) / H, come / H
        s.pace = max(1, round((s.COME - s.GO) * s.half / 2.7)) if anim.t() is not None else 1      # rounds in the whirlwind
        for kind, move in who:
            hi = min(0.86 * s.Y, 1.30 * s.X if kind not in BEASTS else 1.0 * s.X)
            wd = 0.90 * s.X
            turn = 0.0 if kind == "alien" else rng.uniform(-0.25, 0.25)
            s.bodies.append(Body(kind, turn, ((s.X - wd) / 2 - s.wind * 0.06 * max(0.0, s.X - 1), (s.Y - hi) / 2, wd, hi), rng.choice([-1, 1]), move, min(1.0, s.half / 5), s.round * rng.uniform(0.20, 0.30) * (2.3 if move in ACTS else 1.7) * (0.55 if kind in BEASTS or kind == "alien" else 1.0)))
        s.wave = [(rng.uniform(4, 11), rng.uniform(4, 11), rng.uniform(0, TAU)) for _ in range(5)]
        n = s.n = round(n * 1.3) if s.calm else n                             # (quiet figures have to be read: more things)
        gx, gy = np.meshgrid(np.arange(step / 2, s.X, step), np.arange(step / 2, s.Y, step))
        s.tones = []                                                          # the light on every place: it keeps it
        s.sites = [s._places(b, gx, gy) for b in s.bodies]
        s.fine = []                                                           # thin limbs are made of smaller things
        for b, (pin, _o) in zip(s.bodies, s.sites):
            thick = np.array([q[2] + (q[3] - q[2]) * 0.5 for q in b.limbs(0.0)[0]])[pin[0]]
            s.fine.append(np.clip(thick / 0.046, 0.48, 1.12) * np.where((pin[0] == 5) & (b.move in ACTS), 0.60, 1.0))
        r = np.random.default_rng(rng.getrandbits(32))
        s.look = {"spin": np.round(r.uniform(-1, 1, n) * 1.4 * max(1, s.pace * 0.8)) * math.pi if not s.two else r.uniform(-1, 1, n) * (5.2 if s.twister else 2.6) * max(1, s.pace * 0.6), "flip": r.choice([4, 12] if not s.two else [3, 5, 7, 9] if s.pace > 2 else [3, 3, 5] if s.twister else [1, 1, 3], n), "a": r.uniform(0, TAU, n), "axis": r.uniform(0, TAU, n), "size": r.uniform(0.62, 1.45, n), "loose": np.stack([r.normal(0, 1, n), r.normal(0, 1, n)], 1) * np.where(r.random(n) < 0.10, r.uniform(0.018, 0.050, n), 0.0065)[:, None], "beat": r.integers(1, 4, n) * max(1, round(s.half / 6)), "rank": r.permutation(n) / n * 0.009, "hue": r.integers(0, 4, n), "jit": r.uniform(-1, 1, (n, 2))}
        s.mid = [np.stack([r.uniform(-0.12, 1.12, n) * s.X, r.uniform(-0.10, 1.10, n) * s.Y], 1) for _ in range(2)]
        s.ride = [s._ride(r, n) for _ in range(2)]
        nd = 620                                                              # dust
        s.dust = [(r.integers(0, n, nd), s._ride(r, nd), np.stack([r.uniform(-0.12, 1.12, nd) * s.X, r.uniform(-0.10, 1.10, nd) * s.Y], 1), r.uniform(0.6, 1.5, nd), r.uniform(-0.05, 0.10, nd)) for _ in range(2)]
        s.near = [np.where(r.random(n) < 0.10, r.uniform(1.2, 3.2, n), r.uniform(0.0, 0.7, n)) for _ in range(2)]

    def other(s, k):
        """Which body comes after body k."""
        return 1 - k if s.two else k

    def kind(s, k, f):
        """Which of the two kinds a thing is, f of its way from body k to the next: it changes while it shows its edge."""
        return (k if f < 0.5 else 1 - k) if s.two else (1 if 0.375 <= f < 0.625 else 0)

    def clock(s, w):
        """Seconds since the best moment of the movement: it comes just as the wind starts to take the body (a picture shows it).
        It moves long before that, already while it comes together."""
        return 0.0 if anim.t() is None else (w - s.GO) * s.half - 0.24

    def order(s, x, y, body=None):
        """0..1: when the wind gets to a place."""
        if body is not None and body.first is not None:                       # from the hand up the arm, and then the rest
            n = sum(np.sin(a * x + b * y + c) for a, b, c in s.wave) / 5
            J = act(body.move, body.shift)[body.first]
            c, d = math.cos(body.yaw), math.sin(body.yaw)
            q = (body.at[0] + (J[0] * c + J[2] * d) * body.flip * body.f, body.at[1] + J[1] * body.f)
            return np.clip(0.03 + 1.02 * (np.hypot(x - q[0], y - q[1]) / (0.95 * body.f)) ** 0.85 + 0.09 * n, 0, 1)
        f = (x / s.X - 0.5) * s.wind + 0.5
        if s.twister:                                                         # it climbs up the body in a spiral
            n = sum(np.sin(a * x + b * y + c) for a, b, c in s.wave) / 5
            return np.clip(0.06 + 0.92 * (1 - y / s.Y) + 0.16 * n + 0.22 * (f - 0.5) * s.round, 0, 1)
        n = sum(np.sin(a * x + b * y + c) for a, b, c in s.wave) / 5
        return np.clip(0.60 * (1 - f) + 0.14 + 0.26 * (y / s.Y) * 0.6 + 0.24 * n, 0, 1) if s.X < 1.2 else np.clip(0.50 + (0.5 - f) * 1.25 + 0.20 * n + 0.10 * (y / s.Y - 0.5), 0, 1)

    def _places(s, body, gx, gy):
        """n places all over a body, in the order the wind takes them, and that order."""
        body.see(gx, gy, 0.0)
        shade = body.shade
        P = body.follow(body.pins, 0.0)
        o = s.order(P[:, 0], P[:, 1], body)
        i = np.argsort(o, kind="stable")
        much = np.ones(len(i))
        if body.move in ACTS:                                                 # the head and the lifted arm are what it is about: they get more things, and smaller ones
            much[body.pins[0] == 5] = 2.6
        if body.lifted is not None:
            for z, q in enumerate((1.0, 1.7, 3.4, 5.0)):
                much[body.pins[0] == body.lifted + z] = q
        much = np.cumsum(much[i])
        pick = i[np.minimum(np.searchsorted(much, (np.arange(s.n) + 0.5) / s.n * much[-1]), len(i) - 1)] if body.move in ACTS else i[(np.arange(s.n) * len(i) / s.n).astype(int)]
        s.tones.append(shade[pick])
        return tuple(q[pick] for q in body.pins), o[pick]

    def bodies_at(s, T):
        """[(which body, its time, 'go' or 'come', how far the wind is: it takes places with order below that)]"""
        out = []
        k, u = int(T) % (2 if s.two else 1), T % 1.0
        out.append((k, u, "go", (u - s.GO) / s.OUT))
        out.append((s.other(k), u - 1.0, "come", (u - s.COME) / s.IN))
        return out

    def _astray(s, T):
        """Those that never join a body: which, where, how deep, how much larger. Whole rounds in every half, so there is no joint."""
        i = np.arange(0, s.n, s.lost)
        high, out, _t, late = (w[i] for w in s.ride[0])
        turns = np.maximum(1, max(1, round(s.half / 3.4)) + i % 3 - 1)
        x0 = s.bodies[0].at[0] * 0.5 + s.bodies[1].at[0] * 0.5
        if not s.twister:                                                     # the wind takes them across, and they come in again on the other side
            go = np.maximum(1, max(1, round(s.half / 5)) + i % 2)
            x = np.mod(late + 0.5 + s.wind * T * go, 1.0) * (s.X + 0.6) - 0.3
            return i, np.stack([x, high + 0.06 * s.Y * np.sin(TAU * (T + 3 * late))], 1), np.where(i % 2, 0.3, -0.3), np.ones(len(i))
        a = TAU * (2 * late + s.round * T * turns)
        y = high + 0.05 * s.Y * np.sin(TAU * (T + 3 * late))
        up = np.clip(1 - y / s.Y, 0, 1)
        R = (0.24 + 0.50 * up ** 1.2) * min(0.88, 0.46 * s.X) / 0.75 * out
        X, Z = R * np.cos(a), R * np.sin(a)
        big = 2.0 / np.maximum(2.0 - 1.15 * Z, 0.6)
        return i, np.stack([x0 + X * big, s.Y / 2 + (y - s.Y / 2) * (1 + (big - 1) * 0.35) + 0.10 * Z], 1), Z, big

    def _ride(s, r, n):
        """For n things: how high each is carried, how far out, how many times round, where its round begins."""
        return r.uniform(-0.06, 1.04, n) * s.Y, r.uniform(0.55, 1.20, n), np.maximum(1, s.pace + r.integers(-1, 2, n)).astype(float), r.uniform(-0.5, 0.5, n)

    def _air(s, p, zp, q, zq, f, ride, mid):
        """Where things are on their way from p to q (their depths: zp, zq), how deep, and how much larger they look for it."""
        e = f * f * (3 - 2 * f) * 0.5 + f * 0.5
        e_ = e[:, None]
        if not s.twister:
            c = 2 * mid - (p + q) / 2 + np.array([s.wind * 0.10, 0.0])
            P = (1 - e_) ** 2 * p + 2 * e_ * (1 - e_) * c + e_ ** 2 * q
            return P, (1 - e) * zp + e * zq + 0.10 * np.sin(math.pi * f) * np.sign(ride[3]), np.ones(len(f))
        high, out, turns, late = ride
        lift = np.sin(math.pi * f) ** 0.75
        x0 = s.bodies[0].at[0] * 0.5 + s.bodies[1].at[0] * 0.5
        a0, a1 = np.arctan2(zp, p[:, 0] - x0), np.arctan2(zq, q[:, 0] - x0)
        gap = np.mod((a1 - a0) * s.round, TAU) + TAU * turns
        a = a0 + s.round * gap * e
        r0, r1 = np.hypot(zp, p[:, 0] - x0), np.hypot(zq, q[:, 0] - x0)
        y = (1 - lift) * ((1 - e) * p[:, 1] + e * q[:, 1]) + lift * (high + 0.06 * s.Y * np.sin(TAU * (0.5 * turns * f + 2 * late)))      # up and down as it goes round
        up = np.clip(1 - y / s.Y, 0, 1)
        wide = (0.13 + 0.62 * up ** 1.35) * min(0.88, 0.46 * s.X) / 0.75      # a funnel: narrow at the foot, wide at the top
        R = (1 - lift) * ((1 - e) * r0 + e * r1) + lift * wide * out
        sway = lift * 0.045 * np.sin(up * 4 + 2.2 * late)
        X, Z = R * np.cos(a), R * np.sin(a)
        big = 1 + lift * (2.0 / np.maximum(2.0 - 1.15 * Z, 0.6) - 1)          # nearer is larger
        return np.stack([x0 + sway + X * big, s.Y / 2 + (y - s.Y / 2) * (1 + (big - 1) * 0.35) + 0.10 * Z * lift], 1), Z, big

    def motes(s, T, tail=3, reach=0.30):
        """Dust: it comes off a body and fades, or gathers for the next. x, y, depth: one row for each grain, along its tail; how bright (0..1), which grain."""
        k, u = int(T) % (2 if s.two else 1), T % 1.0
        (pp, tp), (pq, tq) = s.sites[k], s.sites[s.other(k)]
        i, ride, mid, pace, late = s.dust[k]
        (p, zp), (q, zq) = s.bodies[k].follow(tuple(z[i] for z in pp), s.clock(u), True), s.bodies[s.other(k)].follow(tuple(z[i] for z in pq), s.clock(u - 1.0), True)
        out = []
        for go, sign in ((s.GO + s.OUT * tp[i] + late * 6 / s.half, 1), (s.COME + s.IN * tq[i] + late * 3 / s.half, -1)):
            age = (u - go) * sign / (1.2 / s.half * pace)
            on = np.nonzero((age > 0) & (age < 1))[0]
            if not len(on):
                continue
            A = age[on]
            rows = []
            for z in range(tail):
                b = np.clip(A - sign * z * reach * (0.026 if s.twister else 0.020), 0, 1)
                f = 0.42 * b if sign > 0 else 1 - 0.42 * b
                P, Z, _b = s._air(p[on], zp[on], q[on], zq[on], f, tuple(w[on] for w in ride), mid[on])
                P = s.film(T, P, Z)
                rows.append((P[:, 0], P[:, 1], Z))
            R = np.array(rows)                                                # tail, 3, grains
            out.append((R[:, 0].T, R[:, 1].T, R[:, 2].T, (1 - A) ** 1.3 * np.clip(A / 0.06, 0, 1), on))
        return out

    def close(s, u):
        """How near the camera is: in the middle of the storm it flies in among the leaves."""
        a, b = s.GO + s.OUT, s.COME
        if anim.t() is None or not a < u < b:
            return 1.0
        return 1 + 1.15 * math.sin(math.pi * (u - a) / (b - a)) ** 2

    def camera(s, T):
        """How the camera stands: how near, how it is tilted, what it looks at (from the middle of the page), how much what is near slides past."""
        if anim.t() is None:
            return 1.0, 0.0, 0.0, 0.0, 0.0
        u, A = T % 1.0, s.trip
        g = lambda a: 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, a)))
        # it goes in while the wind takes the body, and out again while the next one gathers
        push = g((u - 0.30 * s.GO) / (s.GO + 0.60 * s.OUT)) * (1 - g((u - s.GO - s.OUT * 0.9) / max(0.05, s.COME + s.IN * 0.75 - s.GO - s.OUT * 0.9)))
        w = TAU * u
        z = (0.93 + A["push"] * push) * s.close(u)
        return z, A["roll"] * math.sin(w + A["a"]), 0.05 * s.X * math.sin(w + A["b"]) * A["pan"], (-0.17 * push + 0.075 * math.sin(w + A["c"]) * A["pan"]) * min(s.Y, 1.3), 0.26 * A["pan"] * math.sin(w + A["a"] + 1.0)

    def film(s, T, P, Z):
        """Places as the camera sees them."""
        z, roll, dx, dy, par = s.camera(T)
        c, d = math.cos(roll) * z, math.sin(roll) * z
        x, y = P[..., 0] - s.X / 2 - dx, P[..., 1] - s.Y / 2 - dy
        return np.stack([s.X / 2 + c * x - d * y + par * Z * z, s.Y / 2 + d * x + c * y], -1)

    def unfilm(s, T, x, y):
        """And back again, for something at the depth of the body."""
        z, roll, dx, dy, _p = s.camera(T)
        c, d = math.cos(roll) / z, math.sin(roll) / z
        x, y = x - s.X / 2, y - s.Y / 2
        return s.X / 2 + dx + c * x + d * y, s.Y / 2 + dy - d * x + c * y

    def flock(s, T):
        """Everything in the air: arrays x, y, size (1 = usual), angle, flip, hue, how far on its way (0..1), kind number, near."""
        k, u = int(T) % (2 if s.two else 1), T % 1.0
        (pp, tp), (pq, tq) = s.sites[k], s.sites[s.other(k)]
        (p, zp), (q, zq) = s.bodies[k].follow(pp, s.clock(u), True), s.bodies[s.other(k)].follow(pq, s.clock(u - 1.0), True)
        L, near = s.look, s.near[k]
        go, come = s.GO + s.OUT * tp, s.COME + s.IN * tq
        f = (u - go) / np.maximum(come - go, 0.2)
        on = (f >= 0) & (f <= 1)
        f = np.clip(f, 0, 1)
        air = np.sin(math.pi * f)
        P, Z, big = s._air(p, zp, q, zq, f, s.ride[k], s.mid[k])
        P = P + air[:, None] * (0.020 if s.twister else 0.045) * np.stack([np.sin(f * 11 + L["a"]), np.cos(f * 9 + L["axis"])], 1)
        # on a body they flutter, and some only hover beside it
        g = TAU * (T * L["beat"]) + L["a"]
        P = P + (1 - air)[:, None] * L["loose"] * np.stack([1 + 0.45 * np.sin(g), 1 + 0.45 * np.cos(g)], 1)
        e = f * f * (3 - 2 * f) * 0.5 + f * 0.5
        if s.twister:
            near = near * np.clip(Z / 0.25, 0, 1)                             # large only while they pass in front
        lost = np.zeros(s.n, bool)
        if s.lost:
            i, P_, Z_, b_ = s._astray(T)
            lost[i] = True
            P, Z, big, f, on, air = P.copy(), Z.copy(), big.copy(), f.copy(), on.copy(), air.copy()
            P[i], Z[i], big[i], f[i], on[i], air[i] = P_, Z_, b_, 0.5, True, 1.0
            e = f * f * (3 - 2 * f) * 0.5 + f * 0.5
            near = np.where(lost, 0.0, near)
        close = s.camera(T)[0]
        P = s.film(T, P, Z)
        big = big * close
        grow = np.clip(f / 0.12, 0, 1) * np.clip((1 - f) / 0.12, 0, 1)
        # what it turned on the way there it turns back on the way home: the round has no joint
        ang = L["a"] + 2 * L["spin"] * (e if k == 0 else 1 - e)
        ang = ang + (1 - air) * 0.35 * np.sin(g + 1.0)
        flip = np.cos(math.pi * L["flip"] * (f if k == 0 else 1 - f) + (1 - air) * (0.45 + 0.45 * np.sin(g * 1.0)))
        if s.lost:
            n_ = L["beat"]
            ang = np.where(lost, L["a"] + s.round * TAU * T * n_, ang)
            flip = np.where(lost, np.cos(TAU * T * (n_ + 1) + L["axis"]), flip)
        at_ = np.clip((f - 0.35) / 0.30, 0, 1)
        sit = (1 - at_) * s.bodies[k].layer(pp, s.clock(u)) + at_ * s.bodies[s.other(k)].layer(pq, s.clock(u - 1.0)) + L["rank"]
        tone = (1 - e) * s.tones[k] + e * s.tones[s.other(k)]
        return {"key": sit * (1 - grow) + grow * (Z + sit), "tone": tone, "on": on, "x": P[:, 0], "y": P[:, 1], "p": p, "q": q, "z": Z, "big": big, "size": L["size"] * (s.fine[k] * (1 - e) ** 2 + 2 * e * (1 - e) + s.fine[s.other(k)] * e ** 2) * (0.45 + 0.55 * grow) * (1 + near * air ** 3) * big, "a": ang, "flip": flip, "axis": L["axis"], "hue": L["hue"], "f": f, "near": near * air, "lost": lost, "k": k, "u": u, "grow": grow}


_KEPT = {}


def _flight(rng, W, H, who, n, step):
    """The Flight for these dice; the pictures of a video share one."""
    key = (rng.getstate(), W, H, tuple(who), n, step, anim.t() is None, anim.seconds())
    if key not in _KEPT:
        while len(_KEPT) > 2:
            _KEPT.pop(next(iter(_KEPT)))
        _KEPT[key] = (Flight(rng, W, H, who, n, step), rng.getstate())
    F, after = _KEPT[key]
    rng.setstate(after)
    return F


def _when(F):
    """Where we are in the round of two changes. A picture shows a body of which the wind has taken a good third."""
    t = anim.t()
    return F.GO + F.OUT * float(np.quantile(F.sites[0][1], 0.035 if F.bodies[0].first is not None else 0.16)) + 0.015 + (0.0 if t is None else (2.0 if F.two else 1.0) * t)


# ---------------------------------------------------------------- made of points
def _stamp(kind):
    """The thing in brightness, in several sizes: {pixels: (brightness, cover)}."""
    n = 384
    parts, lines = _thing(kind)
    at = lambda P: [((x * 0.96 + 1) * n / 2, (y * 0.96 + 1) * n / 2) for x, y in P]
    C, B = Image.new("L", (n, n), 0), Image.new("L", (n, n), 0)
    dc, db = ImageDraw.Draw(C), ImageDraw.Draw(B)
    for P in parts:
        dc.polygon(at(P), fill=255)
        db.polygon(at(P), fill=96)
    for P in parts:
        db.line(at(P + P[:1]), fill=235, width=int(n * 0.030), joint="curve")
    for P, w in lines:
        dc.line(at(P), fill=255, width=max(2, int(n * w / 2 * (1.0 if parts else 1.25))), joint="curve")
        db.line(at(P), fill=225, width=max(2, int(n * w / 2 * (1.0 if parts else 1.25))), joint="curve")
    out = {}
    for z in (96, 48, 24, 12, 8):
        c = np.asarray(C.resize((z, z), Image.BOX), float) / 255
        b = np.asarray(B.resize((z, z), Image.BOX), float) / 255
        out[z] = (b / np.maximum(c, 0.05), c)
    return out


GLASS = [("Glass", ["#7AE8FF", "#FFB070", "#FF7A9A", "#B8A0FF", "#8AF0B0", "#FFFFFF"]), ("Silver", ["#FFFFFF", "#C8D4E8", "#E8ECF4", "#A8B4CC", "#FFFFFF", "#D8E0F0"]), ("Ember", ["#FF8A3A", "#FFD08A", "#FF5A2A", "#FFF0D0", "#E84A5A", "#FFB04A"]), ("Ice", ["#6AD0FF", "#D8F4FF", "#5A9AFF", "#A8FFF0", "#8AA0FF", "#FFFFFF"]),
         ("Neon", ["#FF3AD8", "#3AE8FF", "#8A5AFF", "#FF7AF0", "#4AA8FF", "#FFFFFF"]), ("Phosphor", ["#3AFF7A", "#A8FFB0", "#1FD86A", "#E0FFE0", "#6AF0A0", "#C8FF6A"])]


def _flock_cast(rng, day):
    who, fl = _cast(rng)
    if day == "quiet" or day is None and rng.random() < 0.30:                 # quiet scenes
        a, b = rng.sample(sorted(ACTS), 2)
        a = "hand" if day == "quiet" and rng.random() < 0.3 and b != "hand" else a
        who = [("human", a), ("human", b) if rng.random() < 0.72 else (rng.choice(BEASTS), None)]
    if day == "love":
        fl = rng.choice([["heart", "petal"], ["heart", "butterfly"], ["heart", "heart"]])
    elif day == "luck":
        fl = rng.choice([["clover", "clover"], ["clover", "star"], ["clover", "leaf"]])
    elif day == "xmas":
        who = [("deer", None), rng.choice([("human", rng.choice(sorted(MOVES))), ("horse", None), ("wolf", None)])]
        fl = rng.choice([["snow", "star"], ["snow", "snow"], ["star", "snow"]])
    own = random.Random(str(rng.getstate()[1][:6]))
    if own.random() < 0.6:                                                    # often they stay what they are, all the way
        fl = [fl[0], fl[0]]
    if own.random() < 0.5:                                                    # and often the same body comes back, doing the same
        who = [who[0], who[0]]
    return who, fl


def _drift(day=None, key="drift_figures"):
    def drift_figures(rng, W, H, pal=None):
        ch = rng.choice
        m = min(W, H)
        who, fl = _flock_cast(rng, day)
        nm, G = ch(GLASS if day != "quiet" else [q for q in GLASS if q[0] in ("Glass", "Silver", "Ice", "Ember")])
        own = rng.random() < 0.65                                             # the things in their own colours, or all in the colours of the body
        cells = ch([124, 140, 156])
        pitch = m / cells
        nx, ny = math.ceil(W / pitch), math.ceil(H / pitch)
        F = _flight(rng, W, H, who, ch([330, 370, 410]), 1 / 90)
        px, py = (W - nx * pitch) / 2, (H - ny * pitch) / 2
        X, Y = np.meshgrid((px + (np.arange(nx) + 0.5) * pitch) / m, (py + (np.arange(ny) + 0.5) * pitch) / m)
        nr = np.random.default_rng(rng.getrandbits(32))
        dice = nr.random(X.shape)
        cols = G + KINDS[fl[0]][1] + KINDS[fl[1]][1]
        T = _when(F)
        lit, col = np.zeros(X.shape), np.zeros(X.shape, int)
        hue = (np.floor((X * 2.2 + Y * 3.1 + 0.35 * np.sin(Y * 9)) * 3 + dice * 2.6).astype(int)) % 6
        for k, w, way, g in F.bodies_at(T):
            if way == "go" and g >= 1.05 or way == "come" and g <= 0:
                continue
            hit, tone = F.bodies[k].see(*F.unfilm(T, X, Y), F.clock(w))
            if not hit.any():
                continue
            P = F.bodies[k].follow(F.bodies[k].pins, 0.0)                     # the wind takes places of the body, wherever these are just now
            O = np.zeros(X.shape)
            O[hit] = F.order(P[:, 0], P[:, 1], F.bodies[k])
            seen = hit & (O > g) if way == "go" else hit & (O < g)
            edge = np.exp(-np.abs(O - g) / 0.035) * (0.0 < g < 1.0)            # where the wind is just now it glows
            tone = np.clip(tone + 0.55 * edge * (dice > 0.3), 0, 1)
            fill = np.full(X.shape, 0.12)
            if F.bodies[k].move in ACTS:                                      # the head is drawn more closely, the lifted hand in full
                fill[hit] = np.where(F.bodies[k].pins[0] == 5, 0.55, 0.12)
            if F.bodies[k].lifted is not None:
                fill[hit] = np.where((F.bodies[k].pins[0] >= F.bodies[k].lifted + 2) & (F.bodies[k].pins[0] < F.bodies[k].lifted + 4), 0.85, fill[hit])
            seen &= dice < fill                                               # only a haze of points: the body itself is made of leaves
            tone = tone * np.where(fill > 0.5, 0.85, 0.50)
            lit = np.where(seen, tone, lit)
            col = np.where(seen, np.where((edge > 0.35) & own, 6 + k * 4 + (dice * 3.99).astype(int), hue), col)
        solid = lit > 0
        q = F.flock(T)
        for x_, y_, _z, bright, who_ in F.motes(T, 3, 0.45):                        # dust, with tails that fade
            for z in range(x_.shape[1] - 1, -1, -1):
                j, r = np.floor((x_[:, z] * m - px) / pitch).astype(int), np.floor((y_[:, z] * m - py) / pitch).astype(int)
                v = np.minimum(1.0, 1.5 * bright) * (0.95 if z == 0 else 0.30 / z)
                ok = (j >= 0) & (j < nx) & (r >= 0) & (r < ny) & (v > 0.05) & (who_ % 2 == 0) & ((z == 0) | (who_ % 6 == 0))
                j, r, v, c = j[ok], r[ok], v[ok], who_[ok]
                ok = ~solid[r, j] & (lit[r, j] <= v)
                j, r, v, c = j[ok], r[ok], v[ok], c[ok]
                lit[r, j] = np.maximum(lit[r, j], v)
                col[r, j] = 6 + q["k"] * 4 + c % 4 if own else hue[r, j]
        stamps = {k: _stamp(LIKE.get(k, k)) for k in set(fl)}
        base = 0.043 * cells
        carry = np.where(np.arange(F.n) % 4 == 0, 1.0, 0.36)                  # in the air a third of them is large
        for i in np.argsort(q["key"], kind="stable"):
            g, sat = int(i % 2) if q["lost"][i] else F.kind(q["k"], q["f"][i]), not q["on"][i]
            kd = fl[g]
            s = q["size"][i] * base * (1.12 if kd in ("snow", "maple", "butterfly", "monarch") else 1.0)
            s *= (1.85 * (1 - q["grow"][i]) + carry[i] * q["grow"][i])        # (its size is 0.45 while it sits)
            fp = q["flip"][i]
            fp = math.copysign(max(abs(fp), 0.16), fp)
            a, b = q["a"][i], q["axis"][i]
            ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
            M = np.array([[ca, -sa], [sa, ca]]) @ np.array([[cb, -sb], [sb, cb]]) @ np.array([[1, 0], [0, fp]]) @ np.array([[cb, sb], [-sb, cb]]) * s
            I = np.linalg.inv(M)
            cx, cy = (q["x"][i] * m - px) / pitch - 0.5, (q["y"][i] * m - py) / pitch - 0.5
            r = s * 1.05
            x0, x1, y0, y1 = max(0, math.floor(cx - r)), min(nx, math.ceil(cx + r) + 1), max(0, math.floor(cy - r)), min(ny, math.ceil(cy + r) + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) - cx, np.arange(y0, y1) - cy)
            u, w_ = I[0, 0] * gx + I[0, 1] * gy, I[1, 0] * gx + I[1, 1] * gy
            z = min((8, 12, 24, 48, 96), key=lambda n: abs(math.log(n / (2.0 * s))))
            B, C = stamps[kd][z]
            iu, iv = np.floor((u * 0.96 + 1) * z / 2).astype(int), np.floor((w_ * 0.96 + 1) * z / 2).astype(int)
            ok = (iu >= 0) & (iu < z) & (iv >= 0) & (iv < z)
            iu, iv = np.clip(iu, 0, z - 1), np.clip(iv, 0, z - 1)
            over = np.where(ok, np.clip((C[iv, iu] - 0.12) / 0.55, 0, 1), 0.0)   # soft at its edge: it glides over the points
            ok &= C[iv, iu] > 0.30
            if q["z"][i] < -0.02 and not sat:                                             # behind the body
                ok &= ~solid[y0:y1, x0:x1]
                over = np.where(solid[y0:y1, x0:x1], 0.0, over)
            shade = q["tone"][i]
            shade = 1.0 * q["grow"][i] + (0.52 + 0.95 * shade) * (0.62 + 0.22 * (i * 7 % 4)) * (1 - q["grow"][i])
            light = np.clip(B[iv, iu] * (0.72 + 0.40 * abs(fp)) * shade, 0.08, 1)
            sub_l, sub_c = lit[y0:y1, x0:x1], col[y0:y1, x0:x1]
            sub_l[:] = sub_l * (1 - over) + light * over
            tint = 6 + g * 4 + (q["hue"][i] + (dice[y0:y1, x0:x1] > 0.95)) % 4 if own else hue[y0:y1, x0:x1]
            sub_c[ok] = tint[ok]
        doc = Doc(W, H, "#000000")
        doc.layer("Points")
        N = 9
        lev = np.clip(np.ceil(lit * N), 0, N).astype(int)
        square = ch([False, False, False, True])
        e = 4 if square else 14
        ring = [(math.cos(TAU * (z + (0.5 if square else 0)) / e), math.sin(TAU * (z + (0.5 if square else 0)) / e)) for z in range(e)]
        for c in range(len(cols)):
            for L in range(1, N + 1):
                jj, ii = np.nonzero((lev == L) & (col == c))
                if not len(jj):
                    continue
                r = pitch * (0.17 + 0.27 * (L / N) ** 0.7)
                R = [[(int((px + (i + 0.5) * pitch + r * a) * SC), int((py + (j + 0.5) * pitch + r * b) * SC)) for a, b in ring] for j, i in zip(jj.tolist(), ii.tolist())]
                f = (L / N) ** 0.9
                doc.add("Points", Shape(_to_path(R), fill=mix("#000000", mix(cols[c], "#FFFFFF", 0.35 * max(0.0, f - 0.7) / 0.3), 0.16 + 0.84 * f)))
        return doc, _say(key, F.twister, who, fl, f"{nm} Light", [nm.lower(), "dots", "led", "glowing", "particles", "hologram", "digital"], "Glowing Points On Black", [G[0], G[2], G[3]], "#000000", day)
    drift_figures.__name__ = key
    return drift_figures


def _say(key, twister, who, fl, look, words, tail, cols, bg, day):
    a, b = ("Alien" if k == "alien" else NAMES[k if k in BEASTS else p] for k, p in who)
    A, B = KINDS[fl[0]][0], KINDS[fl[1]][0]
    air = A if A == B else f"{A} And {B}"
    both = f"{a} And {b}" if a != b else f"{a}s"
    feast = {"love": ", Valentine's Day Background", "luck": ", St Patrick's Day Background", "xmas": ", Christmas Winter Background"}.get(day, "")
    title = f"{a} Dissolving Into {A} {"In A Whirlwind" if twister else "Blown By The Wind"}, {tail}{feast or ', Abstract Transformation Art'}"
    more = {"love": ["valentine", "valentines day", "love", "romantic"], "luck": ["st patricks day", "irish", "lucky"], "xmas": ["christmas", "winter", "holiday", "festive"]}.get(day, [])
    inf = _out(key, f"{a} Into {A}", title, [f"{both} And {air}", f"{look} {a} In The Wind", f"{A} Forming A {b}"], f"A {a.lower()} breaks up into {A.lower()} that blow away and come together as something new.",
               more + ["transformation", "dissolving", "wind", "figure", "silhouette", "nature", "metamorphosis", "flying", *(["tornado", "whirlwind", "swirl"] if twister else ["breeze"]), "dust", a.lower(), b.lower(), A.lower(), B.lower()] + words, cols, bg)
    inf["own_page"] = True
    return inf


# ---------------------------------------------------------------- made of the things themselves
PAGES = [("#F4ECDC", False), ("#EAF1F4", False), ("#F6E4DE", False), ("#FFFFFF", False), ("#10131F", True), ("#0B1A20", True), ("#1C1020", True), ("#E6EADB", False)]


def _flocks(day=None, key="flock_figures"):
    def flock_figures(rng, W, H, pal=None):
        ch = rng.choice
        m = min(W, H)
        who, fl = _flock_cast(rng, day)
        want = params.get().background
        P = [q for q in PAGES if (q[1] if want not in ("white", "light", "dark") and {"snow", "feather", "star"} & set(fl) and rng.random() < 0.9 else q[1] if want == "dark" else not q[1] if want in ("white", "light") else True)]
        bg, dark = ch(P)
        bg = "#FFFFFF" if want == "white" else bg
        n = ch([640, 740, 840])
        F = _flight(rng, W, H, who, n, 1 / 110)
        T = _when(F)
        L = F.look
        fk = F.flock(T)
        f, k = fk["f"], fk["k"]
        at_body = np.clip(1 - np.minimum(f, 1 - f) / 0.18, 0, 1)              # those that sit on a body have its light
        tone = 0.62 * (1 - at_body) + fk["tone"] * at_body
        air = np.sin(math.pi * f)
        s_ = TAU * T * 2
        x = fk["x"] + 0.0030 * np.sin(s_ + L["a"]) * (1 - air) + L["jit"][:, 0] * 0.004
        y = fk["y"] + 0.0030 * np.cos(s_ + L["axis"]) * (1 - air) + L["jit"][:, 1] * 0.004
        big = min(F.bodies[0].f, F.bodies[1].f, 0.95 * F.Y) * 0.0235 * math.sqrt(740 / n)
        things = [_thing(LIKE.get(z, z)) for z in fl]
        pal_ = [KINDS[z][1 if dark else 2] for z in fl]
        doc = Doc(W, H, bg)
        doc.layer("Flock")
        for x_, y_, _z, bright, who_ in F.motes(T):
            for c in np.nonzero(bright > 0.05)[0].tolist():                   # dust: clear specks that shrink away
                if who_[c] % 5 > 1:
                    continue
                X, Y = x_[c, 0] * m, y_[c, 0] * m
                c0, w = pal_[k][who_[c] % 4], m * 0.0036 * min(1.0, bright[c] * 1.8) ** 0.7 * (0.65 + 0.13 * (who_[c] % 7))
                doc.add("Flock", Shape(polygon([(X + w * math.cos(TAU * z / 10), Y + w * math.sin(TAU * z / 10)) for z in range(10)]), fill=mix(bg, c0, 0.9)))
        for i in np.argsort(fk["key"], kind="stable"):
            g = int(i % 2) if fk["lost"][i] else F.kind(k, f[i])                                    # they change while they show their edge
            parts, lines = things[g]
            s = big * L["size"][i] * (F.fine[k][i] * (1 - f[i]) ** 2 + 2 * f[i] * (1 - f[i]) + F.fine[F.other(k)][i] * f[i] ** 2) * (1 + 0.62 * fk["near"][i] * air[i] ** 2) * m * (1.0 + (0.30 if F.twister else 0.85) * air[i]) * fk["big"][i] * (1.0 if i % 3 == 0 else 1 - 0.45 * air[i]) * (1.12 if fl[g] in ("snow", "maple", "butterfly", "monarch") else 1.0)
            X, Y = x[i] * m, y[i] * m
            if not (-2 * s < X < W + 2 * s and -2 * s < Y < H + 2 * s):
                continue
            fp = math.copysign(max(abs(fk["flip"][i]), 0.10), fk["flip"][i])
            a = fk["a"][i] + 0.10 * math.sin(s_ + L["axis"][i])
            b = L["axis"][i]
            ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
            m00, m01, m10, m11 = cb * cb + fp * sb * sb, cb * sb * (1 - fp), cb * sb * (1 - fp), sb * sb + fp * cb * cb
            at = lambda P: [(X + s * (ca * (m00 * c + m01 * d) - sa * (m10 * c + m11 * d)), Y + s * (sa * (m00 * c + m01 * d) + ca * (m10 * c + m11 * d))) for c, d in P]
            c0 = pal_[g][L["hue"][i]]
            t_ = tone[i] + 0.10 * (abs(fp) - 0.5) + 0.07 * (i * 7 % 5 - 2) * (1 - air[i])
            c1 = mix(c0, "#000000", 0.62 * max(0.0, 0.62 - t_) / 0.62) if dark else mix(c0, "#000000", 0.55 * max(0.0, 0.60 - t_) / 0.60)
            c1 = mix(c1, "#FFFFFF" if dark else bg, 0.50 * max(0.0, t_ - 0.58) / 0.42)
            vein = mix(c1, "#000000" if luminance(c1) > 0.12 else "#FFFFFF", 0.30)
            for Q in parts:
                doc.add("Flock", Shape(polygon(at(Q)), fill=c1))
            if parts:
                for Q, w in lines if s > m * 0.013 else lines[:1]:
                    doc.add("Flock", Shape(polygon(_ribbon(at(Q), max(w * s * 0.5, m * 0.0004))), fill=vein))
            else:
                doc.add("Flock", Shape(_to_path([[(int(c * SC), int(d * SC)) for c, d in _ccw(_ribbon(at(Q), w * s * 0.55))] for Q, w in lines]), fill=c1))
        return doc, _say(key, F.twister, who, fl, "Paper", ["swarm", "flock", "autumn" if "leaf" in fl or "maple" in fl else "nature"], "Body Made Of " + KINDS[fl[0]][0], [pal_[0][0], pal_[1][0], pal_[0][1]], bg, day)
    flock_figures.__name__ = key
    return flock_figures


def _ccw(P):
    return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]


def _ribbon(P, w):
    """A line of the thickness 2 w along P, thinner at its end."""
    A, B = [], []
    for i, (x, y) in enumerate(P):
        (a, b), (c, d) = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        L = math.hypot(c - a, d - b) or 1.0
        h = w * (1 - 0.45 * i / max(1, len(P) - 1))
        nx, ny = -(d - b) / L * h, (c - a) / L * h
        A.append((x + nx, y + ny))
        B.append((x - nx, y - ny))
    return A + B[::-1]


drift_figures, flock_figures = _drift(), _flocks()
quiet_figures = _drift("quiet", "quiet_figures")
STYLES = {"quiet_figures": "Quiet figures that blow away (moody)", "drift_figures": "Glowing figures that turn into leaves and snow", "flock_figures": "Figures made of leaves, petals and snowflakes"}
GENERATORS = {"quiet_figures": quiet_figures, "drift_figures": drift_figures, "flock_figures": flock_figures}
