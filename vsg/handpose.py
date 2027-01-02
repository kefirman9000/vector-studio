"""The reference hands (vsg/sculpt.py) with joints: the scanned skin itself, bent at the knuckles, so that an open hand can point, make a fist or a peace
sign. Every piece of a finger is the scan, turned with its bone; balls in the joints close the gaps on the outside of a bend.
posed(p, pose) is how far the places p are from its skin. It stands as sculpt.hand does: its palm to the front, the fingers up, the thumb at the left."""
import math

import numpy as np

from . import params
from . import sculpt as S

F32 = np.float32
V = lambda *a: np.array(a, float)
# where the joints lie, in the scan: knuckle, two joints, tip; index, middle, ring and little finger; then the thumb (its root, two joints, tip)
JOINTS = {"man": (((0.265, 0.13), (0.385, 0.50), (0.465, 0.745), (0.535, 0.955)), ((0.10, 0.17), (0.16, 0.62), (0.195, 0.90), (0.22, 1.14)), ((-0.075, 0.13), (-0.075, 0.56), (-0.068, 0.84), (-0.062, 1.09)),
                  ((-0.235, 0.03), (-0.305, 0.36), (-0.355, 0.585), (-0.395, 0.79)), ((0.24, -0.36), (0.475, -0.13), (0.68, 0.005), (0.90, 0.055)))}
# how every finger bends (at its three joints) and how far it leans aside; then the ways of the three bones of the thumb (across, up, to the front).
# The signs follow 3D models of the man's hand making them, which were measured in videos (SOLID in vsg/handposes.py is those models themselves)
_S, _F, _T = (0.06, 0.10, 0.07), (1.16, 1.95, 1.12), ((0.12, 0.52, 0.84), (-0.70, 0.46, 0.55), (-0.97, 0.22, -0.08))
_L = (0.02, 0.06, 0.05)
POSES = {
    "open": ((None, None, None, None), None),
    "reach": (((0.3, 0.37, 0.27), (0.25, 0.57, 0.21), (0.29, 0.8, 0.14), (0.48, 0.63, 0.1)),
              ((0.87, 0.45, 0.2), (0.65, 0.68, 0.34), (0.57, 0.69, 0.43))),
    "claw": (((0.3, 0.75, 0.46), (0.34, 0.84, 0.41), (0.31, 0.91, 0.44), (0.25, 0.71, 0.46)),
             ((0.78, 0.54, 0.32), (0.59, 0.78, 0.22), (0.2, 0.95, 0.24))),
    "horns": (((0.45, 0.03, 0.02), (1.01, 1.96, 1.16), (0.89, 2.07, 1.28), (0.49, 0.09, 0.03)),
              ((0.31, 0.57, 0.76), (-0.3, 0.72, 0.63), (-0.8, 0.59, 0.07))),
    "rock": (((0.45, 0.03, 0.02), (1.01, 1.96, 1.16), (0.89, 2.07, 1.28), (0.49, 0.09, 0.03)),
             ((0.31, 0.57, 0.76), (-0.3, 0.72, 0.63), (-0.8, 0.59, 0.07))),
    "love": (((0.57, 0.01, 0.02), (1.31, 1.97, 0.72), (1.26, 2.03, 0.7), (0.51, 0.33, 0.04)),
             ((0.77, 0.63, 0.12), (0.66, 0.73, -0.18), (0.82, 0.55, -0.14))),
    "peace": (((0.42, 0.03, 0.03), (0.32, 0.08, 0.0), (1.11, 1.99, 1.06), (1.59, 1.85, 0.82)),
              ((0.2, 0.66, 0.72), (-0.47, 0.73, 0.49), (-0.9, 0.44, 0.05))),
    "vulcan": (((0.04, 0.04, 0.04), (0.05, 0.05, 0.04), (0.0, 0.07, 0.06), (0.0, 0.06, 0.04)),
               ((0.5, 0.83, 0.25), (0.31, 0.93, 0.17), (-0.57, 0.82, 0.12))),
    "fist": (((1.51, 1.74, 1.08), (1.34, 1.88, 1.22), (1.55, 2.08, 1.1), (1.5, 1.99, 0.75)),
             ((0.41, 0.58, 0.7), (-0.36, 0.67, 0.65), (-0.88, 0.42, -0.22))),
    "point": (((0.56, 0.02, 0.0), (1.22, 1.87, 1.17), (1.34, 1.88, 1.18), (1.58, 1.88, 0.74)),
              ((0.26, 0.64, 0.72), (-0.4, 0.69, 0.6), (-0.68, 0.67, -0.28))),
    "count": (((0.03, 0.06, 0.04), (0.03, 0.06, 0.04), (0.03, 0.06, 0.04), _F), ((0.40, 0.45, 0.78), (-0.62, 0.38, 0.68), (-0.95, 0.12, 0.12))),
    "ok": (((0.72, 1.2, 0.7), (0.3, 0.22, 0.14), (0.16, 0.16, 0.12), (0.05, 0.12, 0.08)), ((0.63, 0.48, 0.61), (-0.35, 0.83, 0.43), (-0.53, 0.75, 0.39))),
    "thumb": (((1.30, 1.98, 1.15),) * 4, ((0.72, 0.56, 0.38), (0.86, 0.50, 0.06), (0.985, 0.10, -0.15))),
    "call": ((_F, _F, _F, (0.03, 0.06, 0.04)), None),
    "hold": (((0.42, 0.50, 0.32), (0.36, 0.50, 0.30), (0.40, 0.50, 0.30), (0.50, 0.52, 0.32)), ((0.60, 0.55, 0.58), (0.42, 0.62, 0.66), (0.05, 0.72, 0.69))),
    "middle": (((1.13, 1.75, 1.07), (0.49, 0.08, 0.01), (1.47, 1.86, 1.0), (1.52, 1.74, 0.99)),
               ((0.47, 0.48, 0.74), (0.02, 0.78, 0.63), (-0.73, 0.69, 0.02))),
}
LEAN = {"peace": (-0.04, 0.13, 0.12, 0.19),
        "ok": (-0.1, 0.02, 0.0, 0.0),
        "horns": (0.08, 0.04, 0.01, 0.13),
        "rock": (0.08, 0.04, 0.01, 0.13),
        "love": (0.1, 0.05, 0.14, 0.03),
        "vulcan": (0.19, -0.01, 0.2, -0.05),
        "fist": (0.09, 0.09, -0.04, 0.14),
        "point": (0.05, 0.09, 0.12, 0.19),
        "call": (0.0, 0.0, 0.0, 0.25),
        "count": (-0.05, 0.0, 0.05, 0.0),
        "reach": (-0.03, 0.04, 0.02, 0.03),
        "claw": (-0.05, 0.03, 0.06, 0.09),
        "middle": (0.07, 0.15, 0.08, 0.14)}
CLOSE = 0.72                       # a folded finger stands straighter in its row than a spread one: how much of its slant it loses
_KEPT = {}


def hand(p, pose="open"):
    """How far the places p are from the skin of the posed hand of the man (vsg/handposes.py), as sculpt.hand: the thumb at the left."""
    p = p.copy()
    p[:, 0] = -p[:, 0]
    if pose == "open":
        return S.reference_hand(p, "man")
    from . import handposes as K
    low, size, data = K.SOLID[pose]
    if pose not in _KEPT:
        import base64
        import zlib
        a = np.frombuffer(zlib.decompress(base64.b64decode(data)), np.int8).reshape(size)
        _KEPT[pose] = (np.cumsum(a, 2, dtype=np.int32).astype(F32) / K.STEP).ravel()
    low, n = V(*low).astype(F32), np.array(size)
    k = (p - low) / F32(K.CELL)
    d = S._grid(p, _KEPT[pose], low, K.CELL, n) + S._len(np.maximum(np.maximum(1 - k, k - (n - 3)), 0)) * F32(K.CELL)
    return np.maximum(d, F32(-0.668) - p[:, 1])


def arm(p, pose):
    """The same with a forearm: the cross-section of the wrist goes on downwards, a little wider with every bit."""
    y = np.maximum(p[:, 1], F32(-0.60))
    k = 1 + 0.16 * np.minimum(y - p[:, 1], 1.2)
    q = np.stack([p[:, 0] / k, y, p[:, 2] / k], 1).astype(F32)
    return hand(q, pose) * 0.9


def tips(pose):
    """[(knuckle, tip)] of the five fingers, the thumb at the left."""
    turn = V(-1, 1, 1)
    return [(b[0][2] * turn, (b[2][2] + b[2][3][:, 1] * b[2][4]) * turn) for b in bones(pose)]


# how wide each of them is, how high, and how far its middle lies to the side of the thumb
_BIG = {"horns": (0.96, 0.93, -0.01),
        "peace": (0.9, 1.11, 0.11),
        "point": (0.83, 0.88, 0.07),
        "claw": (1.16, 0.75, 0.16),
        "reach": (1.23, 0.92, 0.25),
        "open": (1.36, 1.14, 0.0),
        "love": (1.29, 0.89, 0.24),
        "vulcan": (0.96, 1.08, 0.09),
        "fist": (0.82, 0.32, 0.06),
        "middle": (0.84, 1.05, 0.08)}
SIGNS = {"open": "Open hand", "peace": "Peace sign", "horns": "Horns up", "love": "I love you", "vulcan": "Vulcan salute", "fist": "Raised fist", "point": "Pointing", "reach": "Reaching", "claw": "Claw"}
ASKED = {"middle": "Middle finger"}                                          # only when it is chosen, never by chance: stock sites refuse it
NEW = ("love", "vulcan", "fist")   # these come by chance only from word_set 45 on


def late():
    """Do the new signs come by chance?"""
    return params.get().word_set >= 45


def stood(R, pose, fill=0.90):
    """(size, place) of a single hand that fills the page R (ugkit.Ras) and rises from its lower edge: the scan ends at the wrist."""
    wide, top, aside = _BIG[pose]
    size = min(2 * R.ax * 0.80 / wide, 2 * R.ay * fill / (top + 0.57))
    return size, (aside * size, R.ay - 0.57 * size)


def mesh(pose):
    """The skin of the posed hand in one piece, in the scan's own frame: (places n x 3, four-cornered plates m x 4)."""
    key = ("mesh", pose)
    if key in _KEPT:
        return _KEPT[key]
    from . import handposes as K
    import base64
    import zlib
    low, size, data = K.SOLID[pose]
    d = np.cumsum(np.frombuffer(zlib.decompress(base64.b64decode(data)), np.int8).reshape(size), 2, dtype=np.int32) + 0.5
    at = np.stack(np.meshgrid(*(np.arange(n - 1) for n in size), indexing="ij"), -1).reshape(-1, 3)
    total, n = np.zeros((len(at), 3)), np.zeros(len(at))                      # a corner of the skin lies in the middle of where it crosses the edges of a cell
    for axis in range(3):
        step = np.eye(3, dtype=int)[axis]
        for other in ((0, 0), (0, 1), (1, 0), (1, 1)):
            a = at + np.insert(other, axis, 0)
            p, q = d[tuple(a.T)], d[tuple((a + step).T)]
            on = (p < 0) != (q < 0)
            total[on] += a[on] + step * (p[on] / (p[on] - q[on]))[:, None]
            n[on] += 1
    there = n > 0
    name = np.cumsum(there) - 1
    P = total[there] / n[there][:, None]
    cell = np.array([s - 1 for s in size])
    no = lambda c: name[(c[:, 0] * cell[1] + c[:, 1]) * cell[2] + c[:, 2]]
    F = []
    for axis in range(3):                                                     # and a plate stands across every edge that it crosses
        u, v = np.eye(3, dtype=int)[(axis + 1) % 3], np.eye(3, dtype=int)[(axis + 2) % 3]
        a = np.argwhere(np.diff((d < 0).astype(np.int8), axis=axis) != 0)
        a = a[(a[:, (axis + 1) % 3] > 0) & (a[:, (axis + 2) % 3] > 0) & (a < cell).all(1)]
        f = np.stack([no(a), no(a - u), no(a - u - v), no(a - v)], 1)
        out = d[tuple(a.T)] < 0
        F.append(np.where(out[:, None], f, f[:, ::-1]))
    F = np.concatenate(F)
    for _ in range(4):                                                        # the steps of the grid go
        S_, k = np.zeros_like(P), np.zeros(len(P))
        for i in range(4):
            np.add.at(S_, F[:, i], P[F[:, (i + 1) % 4]] + P[F[:, (i + 3) % 4]])
            np.add.at(k, F[:, i], 2)
        P = 0.5 * P + 0.5 * S_ / k[:, None]
    _KEPT[key] = np.array(low) + P * K.CELL, F
    return _KEPT[key]


SINCE = 40                         # params.word_set from which on the hands are these: designs made before keep the hands they had


def on():
    return params.get().word_set >= SINCE


def _unit(a):
    return a / max(1e-9, float(np.linalg.norm(a)))


def _frame(u, n):
    """Across, along, to the front of a bone that runs along u."""
    u = _unit(u)
    n = _unit(n - u * float(n @ u))
    return np.stack([np.cross(u, n), u, n], 1)


def _deep(x, y, who):
    """(the middle of the flesh at a place seen from the front, half its thickness)"""
    z = np.linspace(-0.4, 0.4, 321)
    d = S.reference_hand(np.stack([np.full(321, x), np.full(321, y), z], 1).astype(F32), who)
    k = int(d.argmin())
    a = b = k
    while a > 0 and d[a] < 0:
        a -= 1
    while b < 320 and d[b] < 0:
        b += 1
    return (z[a] + z[b]) / 2, (z[b] - z[a]) / 2


def rest(who="man"):
    """[(joints, how thick it is at each of them)] of the five fingers, in the scan."""
    if who not in _KEPT:
        out = []
        for L in JOINTS[who]:
            P, r = [], []
            for i, (x, y) in enumerate(L):
                k = 0.96 if i == 3 else 1.0
                z, h = _deep(L[2][0] + (x - L[2][0]) * k if i == 3 else x, L[2][1] + (y - L[2][1]) * k if i == 3 else y, who)
                P.append(V(x, y, z))
                r.append(h)
            out.append((P, r))
        for P, r in out[:4]:                                                  # the knuckles lie nearer to the back of the hand
            P[0][2] -= 0.25 * r[0]
            r[0] *= 0.72
        out[4][0][0][2] += 0.0
        _KEPT[who] = out
    return _KEPT[who]


def bones(pose, who="man"):
    """For every finger [(rest joint, rest frame, posed joint, posed frame, length)]."""
    key = (pose, who)
    if key in _KEPT:
        return _KEPT[key]
    bend, thumb = POSES[pose]
    out = []
    front = V(0, 0, 1)
    for i, (P, _r) in enumerate(rest(who)):
        L, at, M0 = [], P[0].copy(), None
        for j in range(3):
            d = P[j + 1] - P[j]
            F = _frame(d, front if i < 4 else V(-0.35, 0.55, 0.75))
            if i < 4 and bend[i] is not None or i == 4 and thumb is not None:
                if i < 4:
                    if j == 0:
                        a, u = 0.0, _unit(d)
                        fold = min(1.0, (bend[i][0] + bend[i][1]) / 2.4)
                        lean = math.atan2(u[0], u[1]) * (1 - CLOSE * fold) - LEAN.get(pose, (0, 0, 0, 0))[i]
                    a += bend[i][j]
                    u = V(math.sin(lean) * math.cos(a), math.cos(lean) * math.cos(a), math.sin(a))
                    G = _frame(u, V(-math.sin(lean) * math.sin(a), -math.cos(lean) * math.sin(a), math.cos(a)))
                else:
                    u = V(*thumb[j])
                    R = _turned(_unit(d), _unit(u))
                    G = R @ F
            else:
                G = F
            n = float(np.linalg.norm(d))
            L.append((P[j], F, at.copy(), G, n))
            at = at + G[:, 1] * n
        out.append(L)
    _KEPT[key] = out
    return out


def _turned(a, b):
    """The shortest turn that takes a to b."""
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c + 1e-9)


def _slerp(A, B, t):
    """Between two turns."""
    Q = A.T @ B
    c = max(-1.0, min(1.0, (float(np.trace(Q)) - 1) / 2))
    a = math.acos(c)
    if a < 1e-6:
        return A
    k = V(Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]) / (2 * math.sin(a))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return A @ (np.eye(3) + math.sin(t * a) * K + (1 - math.cos(t * a)) * K @ K)


STEP = 0.0125
WIDE = ((0.10, 0.075, 0.055), (0.16, 0.09, 0.07))      # over how long a stretch a joint bends: fingers, thumb
BEFORE, AFTER = 0.34, 0.20


def line(pose, i, who="man"):
    """The line in the middle of finger i, from well inside of the palm to beyond its tip, little by little: (rest places, posed places, turns)."""
    key = ("line", pose, i, who)
    if key not in _KEPT:
        B = bones(pose, who)[i]
        T = [np.eye(3)] + [G @ F.T for _a, F, _b, G, _n in B]
        U = [F[:, 1] for _a, F, *_ in B]
        at = [0.0]
        for b in B:
            at.append(at[-1] + b[4])
        back = _unit(U[0] * 0.75 + (V(0, 1, 0) if i < 4 else V(0.5, 0.8, 0)) * 0.25)
        D = [back, *U]
        s = np.arange(-BEFORE, at[3] + AFTER, STEP)
        w = WIDE[i == 4]

        def at_(j, x):
            t = min(1.0, max(0.0, (x - at[j]) / (2 * w[j]) + 0.5))
            return t * t * (3 - 2 * t)
        turn, way = [], []
        for x in s:
            R, u = T[0], D[0]
            for j in range(3):
                t = at_(j, x)
                R = _slerp(R, T[j + 1], t) if t > 0 else R
                u = u * (1 - t) + D[j + 1] * t
            turn.append(R)
            way.append(_unit(u))
        turn, way = np.array(turn), np.array(way)
        k0 = int(round(BEFORE / STEP))
        rest_ = np.zeros((len(s), 3))
        rest_[1:] = np.cumsum((way[1:] + way[:-1]) / 2 * STEP, 0)
        rest_ += B[0][0] - rest_[k0]
        new = np.zeros_like(rest_)
        go = np.einsum("nij,nj->ni", (turn[1:] + turn[:-1]) / 2, np.diff(rest_, axis=0))
        new[1:] = np.cumsum(go, 0)
        new += rest_[0] - new[0]                                              # deep in the palm nothing moves
        _KEPT[key] = rest_, new, turn, s
    return _KEPT[key]


def _axes(q, who):
    """How far each place of the scan is from the line of every finger."""
    from scipy.spatial import cKDTree
    out = []
    for i in range(5):
        key = ("tree", i, who)
        if key not in _KEPT:
            _KEPT[key] = cKDTree(line("open", i, who)[0][int(0.12 / STEP):])
        out.append(_KEPT[key].query(q)[0])
    return np.stack(out).astype(F32)


def solid(p, pose="open", who="man"):
    """How far (about) the places p are from the skin of the hand in this pose, in the scan's own frame: slow, for tools/make_hands.py."""
    from scipy.spatial import cKDTree
    bend, thumb = POSES[pose]
    move = [b is not None for b in bend] + [thumb is not None]
    d = S.reference_hand(p.astype(F32), who)
    if not any(move):
        return d
    near = _axes(p, who)
    for i in range(5):
        if move[i]:
            P, _n, _t, s = line("open", i, who)
            k = cKDTree(P).query(p)[1]
            others = np.min(np.delete(near, i, 0), 0)
            g = np.maximum((0.0 if i < 4 else 0.02) - s[k], (near[i] - others) * 0.6)
            d = S.smax(d, -g, 0.02)
    for i in range(5):
        if not move[i]:
            continue
        P, N, T, s = line(pose, i, who)
        dist, k = cKDTree(N).query(p)
        far = dist - 0.26
        e = np.maximum(far, 0.05)
        on = np.nonzero(far < 0.05)[0]
        k0, go = k[on], np.gradient(N, axis=0)                                # between that place of the line and the one next to it
        t = np.clip(((p[on] - N[k0]) * go[k0]).sum(1) / (go[k0] ** 2).sum(1), -1, 1)
        k1 = np.clip(k0 + np.sign(t).astype(int), 0, len(N) - 1)
        q = 0
        for j, w in ((k0, 1 - np.abs(t)), (k1, np.abs(t))):
            q = q + w[:, None] * (P[j] + np.einsum("nji,nj->ni", T[j], p[on] - N[j]))
        v = _axes(q, who)
        side = (v[i] - np.min(np.delete(v, i, 0), 0)) * 0.6
        start = -0.06 - s[k0]
        e[on] = S.smax(S.smax(S.reference_hand(q.astype(F32), who), side, 0.05), start, 0.02)
        d = S.smin(d, e, 0.02) if i < 4 else np.where(s[k] < 0.24, S.smin(d, e, 0.07), S.smin(d, e, 0.02))   # the thumb grows out of the palm, but only lies on the fingers
    if thumb is not None:                                                     # the skin between the thumb and the first finger
        a, b = bones(pose, who)[4], rest(who)[0][0][0]
        d = S.smin(d, S.cone(p.astype(F32), a[0][2] * 0.45 + a[1][2] * 0.55, b + V(0.0, -0.06, 0.0), 0.085, 0.10), 0.09)
    return d
