"""The newest reference head (vsg/sculpt.py, headform.py) for styles that work with nets, outlines or heights instead of solids: the wire and grain heads (wire.py), the
face scan, the striped faces and the profile full of signals. It is always the head the app uses now: nothing of it is kept here."""
import functools
import math

import numpy as np

from . import params
from . import sculpt as S

TAU = math.tau
F32 = np.float32
SINCE = 35                         # params.word_set from which on these styles have it: designs made before keep the heads they had


def on():
    return params.get().word_set >= SINCE


def _march(o, d, near, steps=90):
    """How far along the lines o + d * t (t from near on) the skin is; nan where there is none."""
    t = np.full(len(o), near, F32)
    live, hit = np.ones(len(o), bool), np.zeros(len(o), bool)
    for _ in range(steps):
        i = np.nonzero(live)[0]
        if not len(i):
            break
        q = S.reference_head((o[i] + d[i] * t[i, None]).astype(F32))
        t[i] += np.maximum(q, 0.0) * 0.85
        got = q < 0.0015
        hit[i[got]] = True
        live[i[got | (t[i] > near + 3.2)]] = False
    return np.where(hit, t, np.nan)


@functools.lru_cache(maxsize=1)
def crown():
    """(how high the head is, where its top is from front to back)"""
    z = np.linspace(-0.45, 0.25, 71)
    t = _march(np.stack([np.zeros(71), np.full(71, 1.1), z], 1), np.tile([0.0, -1.0, 0.0], (71, 1)), 0.0, 160)
    i = int(np.nanargmin(t))
    return 1.1 - float(t[i]), float(z[i])


@functools.lru_cache(maxsize=8)
def rows(nu, nv):
    """The head as rows of points (forward, to the side, up) from the foot of its neck to its crown, nv points round, more over the face. Same measure as the plain head of wire.py."""
    U = np.arange(nu + 1) / nu
    dome = U > 0.84
    q = np.where(dome, (U - 0.84) / 0.16 * math.pi / 2, 0)
    z = np.where(dome, 0.84 + 0.16 * np.sin(q), U) * 2.15 - 1.2               # up
    a = TAU * np.arange(nv) / nv
    a = a - 0.32 * np.sin(a)
    y = z - 0.15                                                              # in the measure of the solid
    top, back = crown()
    y = np.where(y > 0.3, 0.3 + (y - 0.3) * (top - 0.002 - 0.3) / 0.5, y)     # its last row lies on the crown
    mid = np.interp(y, (-1.35, -0.75, -0.45, 0.0, 0.8), (-0.19, -0.17, -0.06, -0.02, back))
    low = np.maximum(y, -0.76)                                                # under that the neck widens into a foot of its own, as a bust has
    O = np.stack([np.zeros((nu + 1, nv)), np.repeat(low[:, None], nv, 1), np.repeat(mid[:, None], nv, 1)], 2).reshape(-1, 3)
    D = np.stack([np.sin(a), np.zeros(nv), np.cos(a)], 1)[None].repeat(nu + 1, 0).reshape(-1, 3)
    r = (1.25 - _march(O + D * 1.25, -D, 0.0, 220)).reshape(nu + 1, nv)
    for i in range(1, nu + 1):                                                # over the crown it only gets narrower
        same = np.where(np.isfinite(r[i]), r[i], r[i - 1])
        r[i] = np.minimum(same, r[i - 1] * math.sqrt(max(0.0, (top - y[i]) / max(1e-6, top - y[i - 1])))) if y[i] > 0.62 else same
    r[-1] = 0.004
    foot = np.clip((-0.76 - y) / 0.44, 0, 1)
    r = r * (1 + 0.80 * foot[:, None] ** 2.4)
    X = mid[:, None] + r * np.cos(a)
    Y = r * np.sin(a)
    return [[(float(X[i, j]), float(Y[i, j]), float(z[i])) for j in range(nv)] for i in range(nu + 1)]


def net(nu, nv):
    """As a net for wire.py."""
    return [([list(r) for r in rows(nu, nv)], True, True)]


@functools.lru_cache(maxsize=2)
def relief(n=330):
    """(how far forward the face is, where there is head, where there is face) from the front on a grid: across -1.35..1.35, down -1.30..1.75; the face is 2 high."""
    k = 0.737
    m = int(n * 3.05 / 2.7)
    gx, gy = np.meshgrid(np.linspace(-1.35, 1.35, n), np.linspace(-1.3, 1.75, m))
    O = np.stack([gx.ravel() * k, 0.07 - gy.ravel() * k, np.full(gx.size, 1.0)], 1)
    t = _march(O, np.tile([0.0, 0.0, -1.0], (len(O), 1)), 0.0, 110)
    z = (1.0 - t).reshape(gx.shape)
    there = np.isfinite(z) & (z > -0.95)
    z = np.where(there, z, -0.9)
    face = there & ((gy < 0.62) | (z > 0.27)) & (gy < 1.05)
    return z / k, there, face


@functools.lru_cache(maxsize=2)
def profile(n=64):
    """The outline from the side, (forward, down) with the crown at -0.47 and the chin near 0.4, from the foot of the neck behind over the crown to the foot in front."""
    top = crown()[0]
    y = np.concatenate([np.linspace(-0.80, top - 0.10, n), top - 0.10 + 0.094 * np.sin(np.linspace(0, math.pi / 2, 9)[1:])])
    side = []
    for way in (-1.0, 1.0):                                                   # behind, in front
        O = np.stack([np.zeros(len(y)), y, np.full(len(y), 1.2 * way)], 1)
        side.append(way * (1.2 - _march(O, np.tile([0.0, 0.0, -way], (len(y), 1)), 0.0, 220)))
    P = [(z, q) for z, q in zip(side[0], y) if np.isfinite(z)] + [(crown()[1], top)] + [(z, q) for z, q in list(zip(side[1], y))[::-1] if np.isfinite(z)]
    return [(0.60 * z, -0.47 + (top - q) * 0.60) for z, q in P]
