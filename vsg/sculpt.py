"""Skulls, hands, heads and people modelled from smooth solids that melt into each other (signed distances), and a light that falls on them, for the heat camera and
the photocopier in vsg/underground.py. y is up, z towards the viewer. The head is a model given by the owner of this app (vsg/headform.py); the rest is worked out here."""
import math
import numpy as np
V = lambda *a: np.array(a, float)
F32 = np.float32


def _len(a):
    return np.sqrt(np.einsum("ij,ij->i", a, a))


def _far(x, y, z):
    """The length of (x, y, z), three rows that may be used up for it. (Added in the order in which einsum does it, so that not a bit of it changes.)"""
    x *= x; y *= y; z *= z
    if x.dtype == F32:
        x += y; x += z
    else:
        x += z; x += y
    return np.sqrt(x, out=x)


MANY = 8192                                                                            # so many places at a time stay in the processor's own memory


def _parts(f):
    """f, but a few thousand places at a time: the same numbers, sooner."""
    def g(p):
        n = len(p)
        if n <= MANY * 1.5:
            return f(p)
        return np.concatenate([f(p[i:i + MANY]) for i in range(0, n, MANY)])
    return g


def smin(a, b, k):
    h = b - a
    if not isinstance(h, np.ndarray) or h.ndim == 0 or h.dtype.kind != "f":
        h = np.clip(0.5 + 0.5 * h / k, 0, 1)
        return b * (1 - h) + a * h - k * h * (1 - h)
    h *= 0.5; h /= k; h += 0.5
    np.maximum(h, 0, out=h); np.minimum(h, 1, out=h)
    u = 1 - h
    out = b * u
    out += a * h
    h *= k; h *= u
    out -= h
    return out


def smax(a, b, k):
    return -smin(-a, -b, k)


def ell(p, c, r, rot=None):
    if rot is not None:
        p = (p - V(*c).astype(F32)) @ rot.astype(F32)
        c = (0.0, 0.0, 0.0)
    c, r = V(*c).astype(F32), V(*r).astype(F32)
    rr = r * r
    q = [p[:, i] - c[i] for i in (0, 1, 2)]
    k0 = _far(*(q[i] / r[i] for i in (0, 1, 2)))
    for i in (0, 1, 2):
        q[i] /= rr[i]
    k1 = _far(*q)
    k1 += 1e-9
    u = k0 - 1
    u *= k0
    u /= k1
    return u


def cone(p, a, b, r1, r2):
    a, b = V(*a).astype(F32), V(*b).astype(F32)
    ba = b - a
    pa = (np.ravel(p) - np.tile(a, len(p))).reshape(-1, 3)
    h = pa @ ba
    h /= ba @ ba
    np.maximum(h, 0, out=h); np.minimum(h, 1, out=h)
    d = _far(*(pa[:, i] - h * ba[i] for i in (0, 1, 2)))
    h *= r2 - r1
    h += r1
    d -= h
    return d


def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def sym(p):
    q = p.copy(); q[:, 0] = np.sqrt(q[:, 0] ** 2 + 1e-5); return q


# ---------------------------------------------------------------- skull
def skull(p, jaw=0.0):
    s = sym(p)
    d = ell(p, (0, 0.36, -0.16), (0.60, 0.56, 0.74))
    d = smin(d, ell(p, (0, 0.40, 0.20), (0.50, 0.42, 0.40)), 0.12)                       # forehead
    d = smax(d, -ell(s, (0.86, 0.10, 0.16), (0.32, 0.42, 0.42)), 0.12)                    # temples
    d = smin(d, cone(s, (0.10, 0.10, 0.56), (0.40, 0.13, 0.44), 0.075, 0.07), 0.07)       # brow
    d = smin(d, ell(p, (0, -0.26, 0.32), (0.27, 0.26, 0.28)), 0.10)                       # upper jaw
    d = smin(d, cone(s, (0.27, -0.16, 0.42), (0.47, -0.08, 0.30), 0.10, 0.08), 0.08)      # cheekbone
    d = smin(d, cone(s, (0.46, -0.08, 0.28), (0.555, -0.01, -0.14), 0.060, 0.050), 0.09)
    d = smin(d, cone(s, (0.47, -0.08, 0.31), (0.44, 0.13, 0.38), 0.055, 0.055), 0.05)
    d = smin(d, cone(p, (0, 0.10, 0.60), (0, -0.05, 0.66), 0.065, 0.045), 0.05)           # nose bone
    d = smax(d, -ell(s, (0.225, -0.005, 0.60), (0.165, 0.142, 0.30), rz(-0.22)), 0.045)   # eyes
    d = smax(d, -ell(s, (0.225, -0.01, 0.36), (0.10, 0.09, 0.30)), 0.05)
    d = smax(d, -np.minimum(ell(s, (0.052, -0.215, 0.62), (0.062, 0.085, 0.24), rz(0.25)), ell(p, (0, -0.13, 0.66), (0.04, 0.08, 0.2))), 0.025)
    d = smax(d, -ell(s, (0.36, -0.36, 0.40), (0.10, 0.13, 0.16)), 0.07)                   # below the cheekbone
    j = p - V(0, -jaw, 0).astype(F32)
    js = sym(j)
    m = smin(cone(js, (0.0, -0.80, 0.46), (0.20, -0.76, 0.40), 0.10, 0.095), cone(js, (0.20, -0.76, 0.40), (0.41, -0.54, 0.0), 0.10, 0.095), 0.10)
    m = smin(m, ell(js, (0.455, -0.34, -0.04), (0.055, 0.34, 0.17), rz(-0.14) @ rx(0.2)), 0.09)
    m = smin(m, ell(j, (0, -0.63, 0.40), (0.235, 0.10, 0.15)), 0.07)
    d = smin(d, m, 0.02)
    for i in range(6):                                                                    # teeth on an arch
        a = (i + 0.5) * 0.235
        x, z = 0.235 * math.sin(a), 0.33 + 0.235 * math.cos(a)
        w = (0.036, 0.032, 0.033, 0.036, 0.040, 0.040)[i]
        R = ry(a)
        d = smin(d, ell(s, (x, -0.452, z), (w, 0.075, 0.034), R), 0.010)
        d = smin(d, ell(js, (x * 0.94, -0.578, z - 0.018), (w * 0.88, 0.066, 0.032), R), 0.010)
    crack = np.abs(p[:, 0] - 0.16 - 0.03 * np.sin(p[:, 1] * 23) - 0.018 * np.sin(p[:, 1] * 51 + 1)) - 0.004
    return smax(d, -np.maximum(np.maximum(crack, 0.42 - p[:, 1]), -p[:, 2]), 0.012)


def skull_within(p):
    """The skull as it sits inside the reference head: nowhere through the skin, about as far under it as bone is (thin on the forehead and crown, thicker at the lips, chin and jaw). Fitted to the head 2027-01-01a."""
    soft = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
    y, q = p[:, 1], p.copy()
    up, front, low = soft((y + 0.22) / 0.34), soft((p[:, 2] + 0.15) / 0.45), soft((-0.28 - y) / 0.25)
    q[:, 0] = p[:, 0] / (1 - up * (0.10 * front + 0.01 * (1 - front)) - low * (0.42 * front + 0.06 * (1 - front)) - 0.11 * (1 - up) * (1 - low))      # narrower at the temples, cheeks and chin
    q[:, 1] = y + 0.005 + 0.34 * np.minimum(y + 0.345, 0) - 0.035                                                                            # a lower jaw less high
    q[:, 2] = p[:, 2] + 0.043 * up - 0.046 * (1 - up) - 0.005                                                                                # the vault further back, teeth and chin further forward
    return skull(q.astype(F32) / F32(0.785)) * 0.72


# ---------------------------------------------------------------- hand
POSES = {"open": ((0.05, 0.10, 0.08), (0.0, 0.08, 0.06), (0.03, 0.10, 0.08), (0.08, 0.14, 0.10), 0.0), "reach": ((0.15, 0.40, 0.25), (0.35, 0.55, 0.35), (0.25, 0.70, 0.40), (0.10, 0.60, 0.40), 0.15),
         "horns": ((0.05, 0.08, 0.06), (1.45, 1.65, 0.9), (1.5, 1.65, 0.9), (0.06, 0.10, 0.08), 1.0), "claw": ((0.0, 1.0, 0.7), (-0.05, 1.05, 0.75), (0.0, 1.05, 0.75), (0.05, 1.0, 0.7), 0.35), "peace": ((-0.02, 0.05, 0.05), (-0.02, 0.05, 0.05), (1.45, 1.65, 0.9), (1.45, 1.6, 0.9), 1.0),
         "point": ((0.02, 0.06, 0.05), (1.4, 1.6, 0.9), (1.5, 1.65, 0.9), (1.5, 1.65, 0.9), 0.95),
         "love": ((0.05, 0.08, 0.06), (1.45, 1.65, 0.9), (1.5, 1.65, 0.9), (0.06, 0.10, 0.08), 0.0), "vulcan": ((0.03, 0.06, 0.05), (0.03, 0.06, 0.05), (0.03, 0.06, 0.05), (0.03, 0.06, 0.05), 0.5), "fist": ((1.4, 1.6, 0.9), (1.45, 1.65, 0.9), (1.5, 1.65, 0.9), (1.5, 1.65, 0.9), 1.0)}


def hand_parts(pose):
    """Bones: knuckle, joints and tip of every finger."""
    P = POSES[pose]
    out = []
    for (bx, by, fan, L, r), c in zip(((-0.265, 0.075, -0.16, 0.92, 0.088), (-0.09, 0.115, -0.04, 1.03, 0.092), (0.085, 0.085, 0.06, 0.96, 0.088), (0.245, 0.005, 0.20, 0.76, 0.076)), P[:4]):
        a, pts, q = 0.0, [V(bx, by, 0.0)], V(bx, by, 0.0)
        for bend, ln in zip(c, (0.45, 0.29, 0.22)):
            a += bend
            q = q + L * ln * V(math.sin(fan) * math.cos(a), math.cos(fan) * math.cos(a), math.sin(a))
            pts.append(q)
        out.append((pts, r))
    t = P[4]
    th = [V(-0.20, -0.56, 0.06), V(-0.40 + 0.10 * t, -0.33, 0.14 + 0.14 * t), V(-0.58 + 0.36 * t, -0.10 + 0.04 * t, 0.17 + 0.25 * t), V(-0.68 + 0.62 * t, 0.12 - 0.10 * t, 0.16 + 0.24 * t)]
    return out, th


def hand(p, pose="open", lay=None):
    from . import handpose                                                                 # the scanned hand, bent at its joints
    if handpose.on():
        return handpose.hand(p, pose)
    fing, th = lay or hand_parts(pose)
    d = None
    for (pts, r) in fing:                                                                  # palm bones
        b = pts[0]
        m = cone(p, (b[0] * 0.62, -0.62, -0.01), b, 0.115, r * 1.12)
        d = m if d is None else smin(d, m, 0.09)
    d = smin(d, ell(p, (-0.215, -0.38, 0.085), (0.15, 0.25, 0.115), rz(0.42)), 0.09)        # ball of the thumb
    d = smin(d, ell(p, (0.20, -0.40, 0.06), (0.11, 0.25, 0.10), rz(-0.12)), 0.09)
    d = smax(d, -ell(p, (0.02, -0.22, 0.24), (0.15, 0.25, 0.14)), 0.10)                    # hollow of the palm
    d = smin(d, cone(p, (0, -0.72, -0.01), (0.0, -2.2, -0.05), 0.165, 0.23), 0.14)
    d = smin(d, cone(p, (0.055, -0.70, 0.085), (0.05, -1.35, 0.13), 0.028, 0.03), 0.07)     # sinews of the wrist
    d = smin(d, cone(p, (-0.05, -0.72, 0.085), (-0.06, -1.35, 0.12), 0.024, 0.03), 0.07)
    for pts, r in fing:
        f = None
        for i in range(3):
            r1, r2 = r * (1.04, 0.90, 0.82)[i], r * (0.88, 0.80, 0.70)[i]
            c = cone(p, pts[i], pts[i + 1], r1, r2)
            f = c if f is None else smin(f, c, 0.022)
            mid = (pts[i] * 0.55 + pts[i + 1] * 0.45) + V(0, 0, r * 0.26)
            f = smin(f, ell(p, mid, (r * 0.80, r * 1.25, r * 0.72)), 0.045)                  # soft pads
        for i in (1, 2):                                                                    # creases at the joints
            ax = pts[i + 1] - pts[i - 1]; ax = ax / np.linalg.norm(ax)
            along = np.abs((p - pts[i].astype(F32)) @ ax.astype(F32)) - 0.007
            f = smax(f, -np.maximum(along, -(f + 0.020)), 0.018)
        d = smin(d, f, 0.035)
    t = smin(cone(p, th[0], th[1], 0.13, 0.115), cone(p, th[1], th[2], 0.105, 0.088), 0.05)
    t = smin(t, cone(p, th[2], th[3], 0.090, 0.068), 0.03)
    t = smin(t, ell(p, th[2] * 0.4 + th[3] * 0.6 + V(0, 0, 0.02), (0.082, 0.10, 0.075)), 0.04)
    d = smin(d, t, 0.06)
    for x0, y0, x1, y1, bow in ((-0.30, -0.06, 0.22, -0.16, 0.05), (-0.22, -0.02, 0.31, -0.03, -0.07), (-0.27, -0.09, -0.06, -0.60, 0.10)):   # lines of the palm
        t_ = np.clip(((p[:, 0] - x0) * (x1 - x0) + (p[:, 1] - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        b = np.sin(t_ * math.pi) * bow
        nx, ny = -(y1 - y0), (x1 - x0); q = math.hypot(nx, ny)
        w = np.hypot(p[:, 0] - x0 - (x1 - x0) * t_ - nx / q * b, p[:, 1] - y0 - (y1 - y0) * t_ - ny / q * b) - 0.006
        d = smax(d, -np.maximum(np.maximum(w, -(d + 0.022)), -p[:, 2]), 0.016)
    return d


# ---------------------------------------------------------------- head
try:
    from . import headform as _hf
    DROP = 0.0
except ImportError:
    DROP = 0.05
# DROP:                                                                               # how far the features sit below the middle of the skull


_FORMS = {}                                                                             # by date; None: the newest


def _kept(date):
    """The grids of a head: the newest (vsg/headform.py), or an older one by its date from the folder heads/ beside the app's code (only there in the source)."""
    if date is None:
        from . import headform
        return headform
    import importlib.util
    import os
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "heads", "head_" + date[:10].replace("-", "_") + ("_" + date[10:] if date[10:] else "") + ".py")
    spec = importlib.util.spec_from_file_location("kept_head", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _grid(p, G, low, cell, n):
    """A grid read softly: a curve through 27 places, so that no cell shows."""
    cell, k, W = F32(cell), 0, []
    step = (int(n[1] * n[2]), int(n[2]), 1)
    for a in (0, 1, 2):
        q = p[:, a] - low[a]
        q /= cell
        np.maximum(q, F32(1), out=q); np.minimum(q, F32(n[a] - 3), out=q)
        i = np.round(q)
        t = q.astype(float)
        t -= i
        k = k + i.astype(np.int64) * step[a]
        W.append((0.5 * (0.5 - t) ** 2, 0.75 - t * t, 0.5 * (0.5 + t) ** 2))
    X, Y, Z = W
    N = len(p)
    c, g, u, v, out = np.empty(N, np.int64), np.empty(N, G.dtype), np.empty(N), np.empty(N), np.zeros(N)
    for x in (0, 1, 2):
        for y in (0, 1, 2):
            np.add(k, (x - 1) * step[0] + (y - 1) * step[1] - 1, out=c)
            G.take(c, out=g, mode="clip"); np.multiply(g, Z[0], out=u)
            for z in (1, 2):
                c += 1
                G.take(c, out=g, mode="clip"); np.multiply(g, Z[z], out=v)
                u += v
            np.multiply(X[x], Y[y], out=v)
            v *= u
            out += v
    return out


def _past(p, low, cell, n):
    """How far outside a grid every place is."""
    cell, out = F32(cell), []
    for a in (0, 1, 2):
        q = p[:, a] - low[a]
        q /= cell
        m = np.maximum(1 - q, q - np.int64(n[a] - 3).astype(float))
        out.append(np.maximum(m, 0, out=m))
    d = _far(*out)
    d *= cell
    return d


def _form(p, date=None):
    """The modelled head (None: there is none)."""
    _FORM = _FORMS.setdefault(date, [])
    if not _FORM:
        try:
            import base64
            import zlib
            h = _kept(date)
            for data, low, cell, n, step in ((h.DATA, h.LOW, h.CELL, h.SIZE, h.STEP), (h.EAR, h.EAR_LOW, h.EAR_CELL, h.EAR_SIZE, h.EAR_STEP),
                                             (h.FACE, h.FACE_LOW, h.FACE_CELL, h.FACE_SIZE, h.FACE_STEP)):
                a = np.frombuffer(zlib.decompress(base64.b64decode(data)), np.int8).reshape(n)
                a = np.cumsum(a, 2, dtype=np.int32).astype(np.int8).astype(F32) / step
                if step < 900:                                                               # the ear is kept in coarser steps: even them out
                    for i in (0, 1, 2) * 2:
                        b = np.pad(a, [(1, 1) if j == i else (0, 0) for j in range(3)], "edge")
                        a = 0.5 * a + 0.25 * (np.take(b, range(n[i]), i) + np.take(b, range(2, n[i] + 2), i))
                _FORM.append((a.ravel(), V(*low).astype(F32), cell, np.array(n)))
        except ImportError:
            _FORM.append(None)
    if _FORM[0] is None:
        return None
    G, low, cell, n = _FORM[0]
    d = _grid(p, G, low, cell, n) + _past(p, low, cell, n)
    G, low, cell, n = _FORM[2]                                                               # close to the face: the finer one
    on = np.nonzero(np.abs(d) < 0.036)[0]
    if len(on):
        q = (p[on] - low) / F32(cell)
        w = np.clip((np.minimum(q - 2, n - 4 - q).min(1)) / 8, 0, 1) * np.clip((0.036 - np.abs(d[on])) / 0.012, 0, 1)
        k = w > 0
        on, w = on[k], w[k]
    if len(on):
        d[on] = d[on] * (1 - w) + _grid(p[on], G, low, cell, n) * w
    G, low, cell, n = _FORM[1]                                                               # the ear, the same on both sides
    m = p.copy()
    m[:, 0] = np.abs(m[:, 0])
    far = _past(m, low, cell, n)
    on = np.nonzero(far < np.maximum(d, 0) + 0.04)[0]
    if len(on):
        d[on] = smin(d[on], _grid(m[on], G, low, cell, n) + far[on], 0.034)
    return d


_HAND = {}


def hand_shape(who="woman"):
    """The file that a reference hand is kept in."""
    if who == "man":
        from . import handman as h
    else:
        from . import handform as h
    return h


def reference_hand(p, who="woman"):
    """THE REFERENCE HANDS of this app, the open hand of a woman and the one of a man: how far every place p (n x 3) is from its skin; nails(p) says where its nails are. It stands upright, its palm to the front, the middle finger's tip at y 1.1,
    the wrist at y -0.5, the end of the scan at -0.68, and the thumb at the right. About 1.5 wide."""
    h = hand_shape(who)
    if who not in _HAND:
        import base64
        import zlib
        a = np.frombuffer(zlib.decompress(base64.b64decode(h.DATA)), np.int8).reshape(h.SIZE)
        _HAND[who] = (np.cumsum(a, 2, dtype=np.int32).astype(np.int8).astype(F32) / h.STEP).ravel()
    low, n = V(*h.LOW).astype(F32), np.array(h.SIZE)
    q = p.copy()
    q[:, 1] = np.maximum(p[:, 1], low[1] + F32(2.5 * h.CELL))
    k = (q - low) / F32(h.CELL)
    d = _grid(q, _HAND[who], low, h.CELL, n) + _len(np.maximum(np.maximum(1 - k, k - (n - 3)), 0)) * F32(h.CELL)
    return np.maximum(d, F32(-0.668) - p[:, 1])                                                # it ends where the scan ends: the arm is never drawn on


def nails(p, who="woman"):
    """Which places on the skin of the reference hand are its nails (only where they are: they are part of the shape)."""
    h = hand_shape(who)
    on = np.zeros(len(p), bool)
    for c, a, b, o, ha, hb in h.NAILS:
        r = p - V(*c).astype(F32)
        u, v, w = np.abs(r @ V(*a).astype(F32)) / F32(ha), np.abs(r @ V(*b).astype(F32)) / F32(hb), r @ V(*o).astype(F32)
        on |= (u ** 2.5 + v ** 2.5 < 1.12) & (w > -0.052) & (w < 0.08)
    return on


HEADS = {"ultimate": "Ultimate", "strong": "Strong brow", "first": "Original"}      # the reference head, and two others made from it
_MOVED = {}


def _moved(p, shape):
    """The places p, moved so that the reference head takes on another shape."""
    from . import headform as h
    if shape not in _MOVED:
        import base64
        import zlib
        a = np.frombuffer(zlib.decompress(base64.b64decode(h.MOVED[shape])), np.int8).reshape(3, *h.MOVE_SIZE)
        o = np.pad((a == 0).all(0), [(0, 1)] * 3, "edge")                                     # the cells at whose corners nothing moves
        o = o[:-1, :-1, :-1] & o[1:, :-1, :-1] & o[:-1, 1:, :-1] & o[1:, 1:, :-1] & o[:-1, :-1, 1:] & o[1:, :-1, 1:] & o[:-1, 1:, 1:] & o[1:, 1:, 1:]
        _MOVED[shape] = (a.astype(F32) / 1000).reshape(3, -1), o.ravel()
    G, still = _MOVED[shape]
    n, at, F = h.MOVE_SIZE, 0, []
    for a in (0, 1, 2):
        q = (np.abs(p[:, 0]) if a == 0 else p[:, a] - F32(h.MOVE_LOW[a]))
        q = q / F32(h.MOVE_CELL)
        np.maximum(q, 0, out=q); np.minimum(q, F32(n[a] - 1.001), out=q)
        i = q.astype(np.int32)
        at = at * n[a] + i
        F.append(q - i)
    at = at.astype(np.int64)
    on = np.nonzero(~still.take(at))[0]                                                      # the others stay where they are
    out = p.copy()
    if not len(on):
        return out
    at, w = at[on], np.zeros((3, len(on)), F32)
    F = [(1 - f, f) for f in (f[on] for f in F)]
    g, u = np.empty(len(on), F32), np.empty(len(on))
    for a in (0, 1):
        for b in (0, 1):
            e = F[0][a] * F[1][b]
            for c in (0, 1):
                k, m = at + ((a * n[1] + b) * n[2] + c), e * F[2][c]
                for i in (0, 1, 2):
                    G[i].take(k, out=g, mode="clip")
                    np.multiply(g, m, out=u)
                    w[i] += u
    w[0] *= np.sign(p[on, 0])
    for i in (0, 1, 2):
        out[on, i] -= w[i]
    return out


def reference_head(p, shape="ultimate"):
    """THE REFERENCE HEAD of this app: how far every place p (n x 3) is from its skin, down to the shoulders. Only the bare shape.
    What is worn on it comes apart from it and is laid on: brows(p, skin), hair(p, kind, skin), beard(p, skin), shades(p).
    shape: one of HEADS, or the date of an older one (heads/README.md). It stands with the tip of its nose at about (0, -0.17, 0.69), its eyes at y 0.05 and its crown at y 0.80. x: to the side, y: up, z: forward."""
    if shape[:2] == "20":
        return head(p, date=shape)
    return head(p if shape not in HEADS or shape == "ultimate" else _moved(p, shape))


def _bust(p):
    """The neck, shoulders and chest under the modelled head. They go on straight down: a tall page shows a body, not where a bust ends."""
    s = sym(p)
    s[:, 0] = np.sqrt(p[:, 0] ** 2 + F32(0.0036)) - F32(0.02)                                   # both sides pass into each other without a crease
    y = p[:, 1]
    low = np.clip(-0.72 - y, 0, 0.6)
    z = p[:, 2] + 0.205 - 0.16 * (np.maximum(y, -1.3) + 0.72)
    a, b = 0.428 + 0.05 * low, 0.408 + 0.050 * low
    k = np.sqrt((p[:, 0] / a) ** 2 + (z / b) ** 2) + 1e-6
    d = (k - 1) * np.sqrt(p[:, 0] ** 2 + z ** 2) / k * 0.96                                     # an oval column,
    d = smax(d, -1.30 - y, 0.20)                                                                # that ends inside the chest
    q = s.copy()
    q[:, 1] = smax(y, F32(-2.10), 0.3)
    d = smin(d, ell(q, (0.0, -2.10, -0.21), (0.98, 1.00, 0.52)), 0.20)                          # the ribs
    d = smin(d, ell(p, (0.0, -1.44, -0.26), (0.92, 0.40, 0.42)), 0.22)                          # and the upper chest and back
    d = smin(d, cone(s, (0.16, -0.90, -0.36), (0.92, -1.27, -0.27), 0.19, 0.15), 0.22)          # the slope from the neck to the shoulders
    d = smin(d, ell(s, (0.42, -1.62, 0.03), (0.50, 0.33, 0.235), rz(-0.18)), 0.17)                          # chest muscles
    q = s.copy()
    q[:, 1] = smax(y, F32(-1.62), 0.3)                                                             # shoulders and arms in one piece
    q[:, 0] -= F32(0.12) * np.clip((-1.35 - y) / 1.9, 0, 1) ** 2
    d = smin(d, ell(q, (1.03, -1.62, -0.24), (0.27, 0.44, 0.28)), 0.13)
    d = smin(d, cone(s, (0.09, -1.160, 0.120), (0.82, -1.200, -0.085), 0.030, 0.024), 0.12)       # collar bones, faint
    d = smin(d, cone(s, (0.075, -1.120, 0.135), (0.345, -0.660, -0.150), 0.036, 0.050), 0.09)    # the muscles from there up to the ears
    return smax(d, -ell(p, (0, -1.100, 0.290), (0.070, 0.075, 0.095)), 0.10)                     # the hollow of the throat


def no_neck(p, d):
    """Only the head: cut off, softly, from under the chin to the nape."""
    return smax(d, (-0.755 + 0.31 * (0.36 - p[:, 2]) - p[:, 1]) * F32(0.955), 0.10)


def head(p, slim=False, date=None):
    """A broad head: round full crown, upright forehead, straight brow, long nose with a round tip, wide cheeks, a jaw that runs down to a short chin. slim: narrower below."""
    if slim:
        p = p * V(1.10, 1.0, 1.0).astype(F32)
    d = _form(p, date)
    if d is not None:                                                                        # the model down to its neck, which passes into ours without a seam
        k = np.clip((p[:, 2] + 0.35) / 0.85, 0, 1)
        k = np.clip((-0.545 - 0.28 * k * k * (3 - 2 * k) - p[:, 1]) / 0.20, 0, 1)
        k = k * k * (3 - 2 * k)
        on = np.nonzero(k > 0)[0]
        if len(on):
            d[on] = d[on] * (1 - k[on]) + _bust(p[on]) * k[on]
        return d
    s = sym(p)
    t, u = s + V(0, DROP, 0).astype(F32), p + V(0, DROP, 0).astype(F32)                      # where the features sit
    d = ell(p, (0, 0.229, -0.116), (0.466, 0.536, 0.610))
    d = smin(d, ell(p, (0, 0.066, 0.136), (0.415, 0.500, 0.410)), 0.14)
    d = smin(d, ell(p, (0, 0.330, 0.215), (0.339, 0.299, 0.315)), 0.26)                    # forehead
    d = smin(d, ell(p, (0, -0.404, 0.186), (0.260, 0.249, 0.272)), 0.20)                      # jaw
    d = smin(d, cone(s, (0.111, -0.575, 0.332), (0.309, -0.338, 0.0), 0.108, 0.127), 0.17)
    d = smin(d, cone(s, (0.297, -0.330, 0.0), (0.365, -0.050, -0.030), 0.081, 0.072), 0.14)
    d = smin(d, ell(p, (0, -0.586, 0.405), (0.119, 0.107, 0.090)), 0.08)                   # chin
    d = smin(d, cone(t, (0.070, 0.140, 0.492), (0.285, 0.150, 0.372), 0.044, 0.034), 0.13)     # brow
    d = smin(d, ell(s, (0.270, -0.125, 0.300), (0.122, 0.090, 0.120)), 0.17)                 # cheekbone
    d = smin(d, ell(s, (0.237, -0.252, 0.185), (0.139, 0.205, 0.177)), 0.16)                  # full sides, no hollows
    d = smin(d, ell(u, (0, -0.375, 0.275), (0.205, 0.185, 0.245)), 0.09)                    # the teeth push the mouth forward
    d = smax(d, -ell(t, (0.172, 0.045, 0.600), (0.120, 0.074, 0.125)), 0.060)               # eye hollow
    eye = V(0.172, 0.038, 0.402).astype(F32)
    o = t - eye
    ball = _len(o) - 0.078
    lids = smin(d, ell(t, (0.172, 0.040, 0.402), (0.100, 0.082, 0.091)), 0.028)
    ex = o[:, 0] / 0.074
    slit = np.maximum(o[:, 1] - 0.008 * ex - 0.026 * (1 - ex * ex), -o[:, 1] + 0.008 * ex - 0.017 * (1 - ex * ex))      # an almond
    lids = smax(lids, -np.maximum(slit, 0.02 - o[:, 2]), 0.007)
    ball = np.maximum(ball, -(_len(o - V(-0.004, 0.006, 0.078).astype(F32)) - 0.017))         # pupil
    d = np.minimum(lids, ball)
    fold = np.abs(o[:, 1] - 0.052 - 0.006 * ex + 0.020 * ex * ex) - 0.002                    # crease over the lid
    d = smax(d, -np.maximum(np.maximum(fold, np.abs(ex) - 1.05), np.maximum(-(d + 0.010), -u[:, 2])), 0.013)
    n = cone(u, (0, 0.110, 0.492), (0, -0.120, 0.606), 0.042, 0.050)                         # bridge, tip, wings
    n = smin(n, ell(u, (0, -0.160, 0.618), (0.060, 0.053, 0.062)), 0.045)
    n = smin(n, ell(t, (0.070, -0.182, 0.545), (0.038, 0.040, 0.060)), 0.030)
    n = smin(n, ell(u, (0, -0.196, 0.565), (0.020, 0.024, 0.055)), 0.022)
    d = smin(d, n, 0.050)
    d = smax(d, -ell(t, (0.036, -0.222, 0.578), (0.019, 0.022, 0.034)), 0.012)              # nostrils
    d = smax(d, -(np.hypot(u[:, 0], (u[:, 2] - 0.565) * 0.8) - 0.018 + 6 * np.clip(np.abs(u[:, 1] + 0.268) - 0.026, 0, 1)), 0.022)      # groove under the nose
    wing = np.abs(t[:, 0] - 0.128 - 0.30 * np.clip(-0.20 - t[:, 1], 0, 1)) - 0.004           # the fold from the nose past the mouth
    d = smax(d, -np.maximum(np.maximum(wing, np.abs(t[:, 1] + 0.255) - 0.055), np.maximum(-(d + 0.004), -u[:, 2])), 0.024)
    mx = t[:, 0]
    d = smin(d, cone(t, (0.022, -0.345, 0.502), (0.140, -0.372, 0.420), 0.024, 0.008), 0.022)     # lips
    d = smin(d, cone(t, (0.0, -0.412, 0.494), (0.118, -0.386, 0.430), 0.029, 0.010), 0.026)
    ml = np.abs(u[:, 1] + 0.376 - 0.004 * np.cos(mx * 42) - 0.10 * mx) - 0.0030
    ml = np.where(np.abs(mx) < 0.2, np.abs(u[:, 1] + 0.378 - 0.004 * np.cos(mx * 42) + 0.02 * mx) - 0.0030, ml)
    d = smax(d, -np.maximum(np.maximum(ml, mx - 0.160), np.maximum(-(d + 0.026), -u[:, 2])), 0.012)
    d = smax(d, -ell(u, (0, -0.470, 0.520), (0.100, 0.022, 0.034)), 0.045)                   # under the lower lip
    eR = ry(-0.42) @ rx(0.18)
    ear = ell(t, (0.474, -0.010, -0.075), (0.040, 0.165, 0.098), eR)
    ear = smin(ear, ell(t, (0.462, -0.150, -0.030), (0.030, 0.045, 0.040)), 0.03)              # lobe
    ear = smax(ear, -ell(t, (0.512, 0.018, -0.052), (0.034, 0.118, 0.062), eR), 0.014)
    ear = smin(ear, ell(t, (0.470, -0.005, -0.100), (0.026, 0.090, 0.020), eR), 0.020)         # the inner ridge
    ear = smax(ear, -ell(t, (0.490, -0.045, -0.025), (0.040, 0.045, 0.030)), 0.014)
    ear = smin(ear, ell(t, (0.440, -0.045, 0.018), (0.024, 0.032, 0.022)), 0.018)
    d = smin(d, ear, 0.018)
    nk = cone(p, (0, -0.36, -0.10), (0, -1.10, -0.22), 0.262, 0.285)
    nk = smin(nk, cone(s, (0.305, -0.34, -0.17), (0.055, -0.98, 0.055), 0.045, 0.036), 0.10)    # neck muscles
    nk = smin(nk, ell(p, (0, -0.70, 0.150), (0.050, 0.075, 0.050)), 0.07)                    # Adam's apple
    d = smin(d, nk, 0.06)
    b = smin(cone(s, (0.12, -0.80, -0.27), (0.74, -1.17, -0.20), 0.150, 0.165), ell(p, (0, -1.56, -0.08), (0.86, 0.56, 0.36)), 0.16)      # shoulders
    b = smin(b, cone(s, (0.055, -1.045, 0.130), (0.60, -1.045, -0.05), 0.020, 0.026), 0.10)     # collar bones
    return smin(d, b, 0.12)


def beard(p, skin):
    """A short full beard with a moustache on a head; skin: how far off that is."""
    ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    a = np.arctan2(ax, z + (0.20 if _form(p[:1]) is not None else 0.12)) * (1 if DROP else 1.11)                                                             # 0 in front, 1.5 at the ear
    top = np.interp(a, (0.0, 0.10, 0.22, 0.36, 0.60, 0.90, 1.15, 1.32, 1.5), (-0.270, -0.272, -0.300, -0.330, -0.290, -0.215, -0.120, 0.03, 0.12)).astype(F32)
    low = np.interp(a, (0.0, 0.5, 1.0, 1.45), (-0.750, -0.700, -0.560, -0.420)).astype(F32)
    k = np.maximum(y + DROP - top, np.maximum((a - 1.50) * 0.40, low - y))
    lips = ell(p, (0, -0.382 - DROP + (0 if DROP else 0.040), 0.50), (0.142 if DROP else 0.150, 0.050 if DROP else 0.050, 0.20))
    n = 0.0022 * np.sin(a * 62 + 4 * np.sin(y * 9 + a * 3) + 2 * np.sin(y * 31)) + 0.0016 * np.sin(a * 137 + y * 40 + 3 * np.sin(y * 23))
    thick = 0.016 + 0.022 * np.clip((-0.42 - y) / 0.25, 0, 1) + 0.010 * np.exp(-(((y + 0.31 + DROP) / 0.05) ** 2 + (ax / 0.16) ** 2))
    if not DROP:
        thick = thick + 0.010 * np.clip((a - 0.35) / 0.35, 0, 1) * np.clip((-0.12 - y) / 0.2, 0, 1)      # fuller at the jaw
    d = smax(smax(skin - thick + n, k * 0.8, 0.030), -lips, 0.015)
    return d if DROP else smax(d, -ell(sym(p), (0.565, -0.120, -0.130), (0.160, 0.215, 0.165)), 0.02)


# ---------------------------------------------------------------- things to wear, and whole people
# the edge of a lens (x, y), after the glasses of the owner of this app
LENS = ((0.064, 0.036), (0.075, 0.006), (0.088, -0.021), (0.104, -0.046), (0.125, -0.066), (0.15, -0.079), (0.178, -0.085), (0.206, -0.087), (0.233, -0.086), (0.262, -0.082), (0.292, -0.072), (0.318, -0.054), (0.334, -0.026), (0.343, 0.004),
        (0.351, 0.036), (0.357, 0.07), (0.361, 0.111), (0.342, 0.145), (0.302, 0.156), (0.265, 0.159), (0.234, 0.16), (0.206, 0.16), (0.178, 0.158), (0.148, 0.156), (0.114, 0.151), (0.077, 0.138), (0.054, 0.109), (0.053, 0.071))


def _lens(x, y):
    """How far (x, y) is from the edge of a lens; less than 0 inside. The corners of the points come out rounded."""
    P = np.array(LENS, F32)
    d, inside = np.full(len(x), 9.0, F32), np.zeros(len(x), bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a
        u, v = x - a[0], y - a[1]
        t = np.clip((u * e[0] + v * e[1]) / (e @ e), 0, 1)
        d = np.minimum(d, (u - t * e[0]) ** 2 + (v - t * e[1]) ** 2)
        if e[1] != 0:
            inside ^= ((a[1] > y) != (b[1] > y)) & (x < e[0] * (y - a[1]) / e[1] + a[0])
    d = np.sqrt(d)
    return np.where(inside, -d, d)


def shades(p, clear=False, thick=0.0):
    """Glasses after a pair that the owner wears: tapered toward the cheeks with round corners, a thin rim that is stronger on top, a low bridge, slim temples.
    clear: without the dark lenses. thick: added all round, where they would be too thin to show."""
    s = sym(p)
    ax, y = s[:, 0], p[:, 1]
    d = np.full(len(p), 9.0, F32)
    far = _len(np.maximum(np.abs(p - V(0, 0.035, 0.52).astype(F32)) - V(0.40, 0.15, 0.10).astype(F32), 0))
    near = far < 0.12
    d[~near] = far[~near] + 0.01
    if near.any():
        a, b = ax[near], y[near]
        w = p[near, 2] - (0.584 + 0.090 * a - 0.560 * a * a + 0.030 * (b - 0.03))            # they curve round the face a little, and lean
        q = _lens(a, b)
        rim = smax(np.abs(q - 0.007) - 0.0085 - 0.0045 * np.clip((b - 0.03) / 0.1, -0.4, 1), np.abs(w) - 0.013, 0.007)
        if not clear:
            rim = np.minimum(rim, np.maximum(q - 0.003, np.abs(w + 0.002) - 0.0055))
        k = s[near]
        rim = smin(rim, cone(k, (0.0, 0.108, 0.584), (0.052, 0.112, 0.586), 0.0135, 0.0145), 0.016)          # the bridge
        d[near] = rim
    t = p * V(1, 0.45, 1).astype(F32)                                                        # flat temples, higher than thick
    t[:, 0] = ax
    k = lambda x0, y0, z0, x1, y1, z1, r0, r1: cone(t, (x0, y0 * 0.45, z0), (x1, y1 * 0.45, z1), r0, r1)
    arm = np.minimum(k(0.366, 0.138, 0.535, 0.392, 0.134, 0.500, 0.0105, 0.0105), k(0.392, 0.134, 0.500, 0.506, 0.112, 0.040, 0.0105, 0.0100))
    arm = np.minimum(arm, np.minimum(k(0.506, 0.112, 0.040, 0.514, 0.100, -0.110, 0.0100, 0.0100), k(0.514, 0.100, -0.110, 0.462, 0.080, -0.225, 0.0100, 0.0090)))
    return np.minimum(d, arm) - F32(thick)


def _hair(p, kind="crop"):
    s = sym(p)
    n = 0.006 * np.sin(p[:, 0] * 95 + 5 * np.sin(p[:, 2] * 9)) * np.sin(p[:, 1] * 40 + p[:, 0] * 23) + 0.010 * np.sin(p[:, 0] * 13 + p[:, 1] * 9)
    if kind == "mohawk":
        d = ell(p, (0, 0.64, -0.08), (0.055, 0.42, 0.62)) + 0.02 * np.sin(p[:, 2] * 30) + n
    elif kind == "buzz":                                                                     # clipped short, straight over the forehead and down before the ears
        ax = s[:, 0]
        d = smin(ell(p, (0, 0.229, -0.116), (0.480, 0.550, 0.624)), ell(p, (0, 0.330, 0.215), (0.353, 0.313, 0.331)), 0.26)
        line = 0.46 - 0.10 * np.clip((ax - 0.20) / 0.12, 0, 1) - 1.5 * np.clip(0.34 - p[:, 2], 0, 0.45) + 0.9 * np.clip(-0.12 - p[:, 2], 0, 0.12)
        d = smax(d, line - p[:, 1], 0.012) + 0.0016 * np.sin(p[:, 0] * 190 + 3 * np.sin(p[:, 1] * 50)) * np.sin(p[:, 1] * 170 + p[:, 2] * 150)
    elif kind == "swept":                                                                    # short at the sides, longer on top and combed over, with a fringe
        side = ell(p, (0, 0.255, -0.145), (0.494, 0.545, 0.625))
        line = 0.40 - 0.80 * np.clip(0.36 - p[:, 2], 0, 1) - 0.10 * np.clip(s[:, 0] - 0.30, 0, 1)
        side = smax(side, -(p[:, 1] - np.maximum(line, -0.42)), 0.04) + n * 0.6
        ang = p[:, 0] * 0.80 + p[:, 2] * 0.55 - p[:, 1] * 0.25
        lock = 0.016 * np.sin(ang * 26 + 2.5 * np.sin(p[:, 0] * 5 + p[:, 2] * 3)) + 0.008 * np.sin(ang * 67 + 3 * np.sin(p[:, 0] * 9))
        top = ell(p, (0.02, 0.51, 0.0), (0.405, 0.310, 0.545), rz(-0.10))
        top = smax(top, 0.44 - p[:, 1] - 0.30 * p[:, 0] * (p[:, 2] > 0) - 0.55 * np.clip(0.30 - p[:, 2], 0, 1), 0.05) + lock
        fr = smin(cone(p, (0.02, 0.66, 0.42), (0.20, 0.500, 0.500), 0.085, 0.030), cone(p, (-0.14, 0.67, 0.40), (0.02, 0.53, 0.530), 0.080, 0.026), 0.04) + lock * 0.6
        d = smin(smin(side, top, 0.06), fr, 0.05)
    else:
        d = ell(p, (0, 0.290, -0.16), (0.500, 0.545, 0.640))
        d = smax(d, -(p[:, 1] - 0.30 + 0.62 * np.clip(0.42 - p[:, 2], 0, 1) - 0.25 * np.exp(-(p[:, 0] / 0.2) ** 2) * 0.4), 0.05)
        if kind == "long":
            d = smin(d, smax(ell(p, (0, -0.22, -0.26), (0.58, 0.93, 0.42)), p[:, 2] - 0.10 + 0.3 * np.abs(p[:, 0]) - 0.2, 0.05), 0.10)
        d = d + n
    return d


def brows(p, skin):
    """Eyebrows, to lay on the reference head when they are wanted; skin: how far off that is."""
    ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    k = np.clip((ax - 0.072) / 0.262, 0, 1)                                                  # 0 at the nose, 1 at the temple: full, then thinner to a point
    mid = 0.146 + 0.050 * np.sin(k * 2.3) - 0.034 * k
    half = 0.027 * np.sqrt(np.clip(k / 0.10, 0, 1)) * (1 - k ** 2.2) ** 0.8 + 0.0035 * np.sin(ax * 230 - y * 160)
    d = np.maximum(np.abs(y - mid) - half, np.maximum(np.abs(ax - 0.203) - 0.131, 0.12 - z))
    return smax(skin - 0.007 + 0.001 * np.sin(p[:, 0] * 190 - y * 130), d, 0.008)


def _on(p, skin, kind):
    """Hair that lies on the modelled head."""
    s, y, z = sym(p), p[:, 1], p[:, 2]
    ax = s[:, 0]
    ears = ell(s, (0.585, -0.085, -0.190), (0.165, 0.235, 0.185))
    line = np.interp(z, (-0.78, -0.40, -0.25, -0.09, -0.01, 0.07, 0.15, 0.24, 0.33, 0.42), (-0.37, -0.335, -0.10, -0.12, -0.11, 0.06, 0.24, 0.375, 0.465, 0.49)).astype(F32)
    line = line + 0.05 * np.exp(-((ax - 0.27) / 0.07) ** 2) * (z > 0.2)                      # a little further back over the temples
    deep = {"buzz": 0.016, "swept": 0.030, "crop": 0.040, "long": 0.055, "mohawk": 0.0}[kind]
    if kind == "mohawk":
        return _hair(p, kind)
    if kind == "buzz":
        n = 0.0016 * np.sin(p[:, 0] * 190 + 3 * np.sin(y * 50)) * np.sin(y * 170 + z * 150)
    else:
        n = 0.007 * np.sin(p[:, 0] * 70 + 4 * np.sin(z * 8 + y * 5)) + 0.004 * np.sin(p[:, 0] * 23 + z * 41)
    d = smax(smax(skin - deep + n, line - y, 0.014 if kind == "buzz" else 0.030), -ears, 0.02)
    if kind == "swept":                                                                      # longer on top, combed over
        ang = p[:, 0] * 0.80 + z * 0.55 - y * 0.25
        lock = 0.011 * np.sin(ang * 28 + 2.5 * np.sin(p[:, 0] * 5 + z * 3)) + 0.005 * np.sin(ang * 71 + 3 * np.sin(p[:, 0] * 9))
        t = smax(skin - 0.058 - 0.026 * np.clip((z + 0.2) / 0.6, 0, 1) + lock, 0.47 + 0.30 * np.clip(-0.1 - z, 0, 1) - 0.10 * p[:, 0] - y, 0.07)
        d = smin(d, smax(t, ax - 0.44, 0.08), 0.05)
    if kind == "long":
        d = smin(d, smax(ell(p, (0, -0.22, -0.34), (0.62, 0.95, 0.46)), z + 0.02 + 0.3 * ax, 0.05), 0.08) + n
    return d


def hair(p, kind="crop", skin=None):
    return _hair(p, kind) if skin is None or _form(p[:1]) is None else _on(p, skin, kind)


class Near:
    """The distance to a head with what it wears, the same number for every place as the least of them all; but what is worn is only worked out
    where it could be nearer than what is known already: each has a bound that it never comes below."""

    def __init__(o, p, skin):
        o.p, o.skin, o.d, o.y = p, skin, skin.copy(), p[:, 1]

    def lay(o, least, f):
        """f(places, their skin), nowhere less than least."""
        on = np.nonzero(least - F32(1e-3) < o.d)[0]                                          # (so much room for rounding)
        if len(on) > 0.85 * len(o.d):
            np.minimum(o.d, f(o.p, o.skin), out=o.d)
        elif len(on):
            o.d[on] = np.minimum(o.d[on], f(o.p[on], o.skin[on]))

    def box(o, lo, hi, both=True):
        """How far it is to a box; both: that is the same at both sides."""
        u = [np.maximum(np.maximum(lo[i] - q, q - hi[i]), 0) for i, q in enumerate((np.abs(o.p[:, 0]) if both else o.p[:, 0], o.y, o.p[:, 2]))]
        return np.sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2])

    def shades(o, clear, thick):
        far = o.box((0.0, -0.115, 0.42), (0.40, 0.185, 0.62))                                # the glasses themselves: only near them they are not a plain box
        arm = o.box((0.366, 0.080, -0.225), (0.514, 0.138, 0.535)) * 0.45 - 0.0105
        o.lay(np.where(far < 0.125, -9.0, np.minimum(far + 0.01, arm)) - thick, lambda p, _s: shades(p, clear, thick))

    def beard(o):
        o.lay(np.maximum(o.skin - 0.053, 0.8 * np.maximum(o.y - 0.121, -0.751 - o.y)), beard)

    def brows(o):
        o.lay(np.maximum(o.skin - 0.0085, np.abs(o.y - 0.165) - 0.065), brows)

    def hair(o, cut):
        """cut: buzz or swept."""
        o.lay(-0.39 - o.y, lambda p, s: hair(p, cut, s))


def nearest(solids):
    """solids(p).min(0), by the short way where there is one."""
    return getattr(solids, "nearest", None) or (lambda p: solids(p).min(0))


def person(p, a):
    """(clothes, skin, hair) of someone with their arms up. a = joints."""
    lean, el, ha, hd = a[:4]
    fold = 0.013 * np.sin(p[:, 1] * 21 + 6 * np.sin(p[:, 0] * 7 + a[4]) + 3 * p[:, 2]) + 0.009 * np.sin(p[:, 0] * 33 + p[:, 1] * 14)
    c = smin(ell(p, (lean * 0.6, -0.42, 0), (0.30, 0.34, 0.19)), ell(p, (0, -0.98, 0), (0.26, 0.36, 0.18)), 0.16)
    k = smin(ell(p, hd, (0.128, 0.165, 0.155)), cone(p, (lean, -0.16, 0.0), (hd[0], hd[1] - 0.08, 0), 0.075, 0.070), 0.03)
    k = smin(k, ell(p, (hd[0], hd[1] - 0.08, 0.07), (0.075, 0.075, 0.07)), 0.04)
    for q in (-1, 1):
        sh = (lean + q * 0.25, -0.24, 0)
        c = smin(c, cone(p, sh, el[q], 0.105, 0.080), 0.07)
        k = np.minimum(k, cone(p, el[q], ha[q], 0.066, 0.040))
        v = V(*ha[q]) - V(*el[q]); v /= np.linalg.norm(v); u = V(-v[1], v[0], 0)
        o = V(*ha[q])
        k = smin(k, ell(p, tuple(o + v * 0.055), (0.050, 0.060, 0.030)), 0.02)
        for i in range(4):
            f = v + u * (i - 1.5) * 0.20
            k = smin(k, cone(p, tuple(o + v * 0.09 + u * (i - 1.5) * 0.024), tuple(o + v * 0.09 + u * (i - 1.5) * 0.024 + f * (0.085, 0.10, 0.095, 0.075)[i]), 0.0135, 0.011), 0.008)
        k = smin(k, cone(p, tuple(o + v * 0.03 + u * q * 0.03), tuple(o + v * 0.09 + u * q * 0.10), 0.017, 0.012), 0.012)
    hr = smax(ell(p, (hd[0], hd[1] + 0.035, -0.02), (0.142, 0.165, 0.165)), -(p[:, 1] - hd[1] - 0.02 + 0.9 * np.clip(0.06 - p[:, 2], 0, 0.2)), 0.02) + 0.004 * np.sin(p[:, 0] * 160)
    return c + fold, k, hr


# ---------------------------------------------------------------- light
class Block:
    """A solid worked out once for a whole block of space, for videos: afterwards any place in it is only looked up."""
    LO, HI, CELL = V(-1.15, -2.35, -1.2), V(1.15, 1.30, 1.2), 0.024

    def __init__(self, f):
        self.n = np.ceil((self.HI - self.LO) / self.CELL).astype(int) + 1
        x, y, z = (self.LO[i] + np.arange(self.n[i]) * self.CELL for i in range(3))
        G = np.empty(self.n, F32)
        Y, Z = np.meshgrid(y, z, indexing="ij")
        for i in range(0, len(x), 6):                                                      # a few slices at a time
            q = x[i:i + 6]
            P = np.stack([np.repeat(q, Y.size), np.tile(Y.ravel(), len(q)), np.tile(Z.ravel(), len(q))], 1).astype(F32)
            G[i:i + 6] = f(P).reshape(len(q), *Y.shape)
        self.G, self.step = G.ravel(), (self.n[1] * self.n[2], self.n[2])

    def __call__(self, p):
        cell, k, far, T = F32(self.CELL), 0, None, []
        for a in (0, 1, 2):
            q = p[:, a] - F32(self.LO[a])
            q /= cell
            m = np.maximum(-q, q - (self.n[a] - 1.001))                                    # outside the block: at least that far away
            far = m if far is None else np.maximum(far, m, out=far)
            np.maximum(q, 0, out=q); np.minimum(q, F32(self.n[a] - 1.001), out=q)
            i = q.astype(np.int64)
            k = k * self.n[a] + i
            T.append(q - i)
        np.maximum(far, 0, out=far)
        far *= cell
        a, b = self.step
        G, (x, y, z) = self.G, T
        x1, y1, z1, g, v, c = 1 - x, 1 - y, 1 - z, np.empty(len(k), F32), np.empty(len(k)), np.empty(len(k), np.int64)

        def line(j):
            G.take(np.add(k, j, out=c), out=g, mode="clip")
            u = g * z1
            G.take(np.add(c, 1, out=c), out=g, mode="clip")
            u += np.multiply(g, z, out=v)
            return u

        def side(j):
            lo, hi = line(j), line(j + b)
            lo *= y1; hi *= y
            lo += hi
            return lo
        lo, hi = side(0), side(a)
        lo *= x1; hi *= x
        lo += hi
        lo += far
        return lo


_BLOCKS = {}


def block(key, f):
    if key not in _BLOCKS:
        if len(_BLOCKS) > 11:
            _BLOCKS.clear()
        _BLOCKS[key] = Block(f)
    return _BLOCKS[key]


def stand(R, size, at, more=0.36, alone=False):
    """On a tall page a bust is larger and stands on the lower edge. alone: only a head, which floats in the middle."""
    if alone:
        size *= 1.07 + 0.6 * more * min(1, max(0.0, R.ay - 1.2) / 0.5)
        return size, (at[0], at[1] + 0.02 * size)
    if R.ay <= 1.2:
        return size, at
    size *= 1 + more * min(1, (R.ay - 1.2) / 0.5)
    return size, (at[0], at[1] + max(0.0, R.ay - 1.30 * size))


def look(f, R, rot=np.eye(3), scale=1.0, at=(0, 0), steps=70, near=1.8, light=(-0.55, 0.65, 0.62), key=None, fine=3):
    """Ray marching over the grid R. Returns shade 0..1, edge distance-ish mask, normal, hollow (0 open .. 1 deep), depth, points.
    key: the name of the solid in a video, whose frames then share one Block. fine: how many exact steps the last bit takes there."""
    X, Y = (R.X - at[0]) / scale, -(R.Y - at[1]) / scale
    sh = X.shape
    M = rot.astype(F32)
    true = lambda q: f(q @ M)
    f = _parts(f)
    fast = _parts(block(key, f)) if key else f
    g = lambda q: fast(q @ M)                                                                # turns the thing, not the camera
    P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, near)], 1).astype(F32)
    hit = np.zeros(len(P), bool)
    c = 5                                                                                  # first a coarse look: where could it be at all?
    q = np.stack([X[::c, ::c].ravel(), Y[::c, ::c].ravel(), np.full(X[::c, ::c].size, near)], 1).astype(F32)
    low, on = np.full(len(q), 9.0, F32), np.arange(len(q))
    for _ in range(26):
        d = g(q[on])
        low[on] = np.minimum(low[on], d)
        q[on, 2] -= np.maximum(d, 0.012)
        on = on[(d > 0) & (q[on, 2] > -1.6)]
        if not len(on):
            break
    reach = 1.6 * c * abs(float(X[0, 1] - X[0, 0])) + 0.03 if X.shape[1] > 1 else 9.0
    maybe = (low < reach).reshape(X[::c, ::c].shape).repeat(c, 0).repeat(c, 1)[:sh[0], :sh[1]]
    live = np.nonzero(maybe.ravel())[0]
    for i in range(steps + 110):
        if i >= steps and len(live) > 0.03 * hit.size:                                     # only the few that pass close by an edge get more time: else there are slits
            break
        d = g(P[live])
        h = d < (0.014 if key else 0.0022)
        hit[live[h]] = True
        P[live, 2] -= np.maximum(d, 0.0) * 0.85
        live = live[~h & (P[live, 2] > -1.6)]
        if not len(live):
            break
    if key and hit.any():                                                                  # the last bit exactly
        on = np.nonzero(hit)[0]
        for _ in range(3):
            d = true(P[on])
            P[on, 2] -= d * 0.9
        hit[on] = np.abs(d) < 0.008
        on = on[np.abs(d) >= 0.004]
        for i in range(3, max(fine, 90)):                                                           # where it is seen from low down that takes more steps
            if not len(on) or i >= max(fine, 8) and len(on) > 0.02 * hit.size:
                break
            d = true(P[on])
            P[on, 2] -= np.maximum(d, -0.02) * 1.1
            hit[on] = (np.abs(d) < 0.008) & (P[on, 2] > -1.6)
            on = on[(np.abs(d) >= 0.004) & (P[on, 2] > -1.6)]
    Q = P[hit]
    if not len(Q):                                                                         # nothing of it on this part of the page
        return {**{k: np.zeros(sh, F32) for k in ("shade", "ao", "nz", "ny", "nx")}, "at": np.zeros((*sh, 3), F32), "mask": hit.reshape(sh)}
    e = 0.0035
    d0 = true(Q)
    N = np.stack([true(Q + V(*(e if i == j else 0 for j in range(3))).astype(F32)) - d0 for i in range(3)], 1)
    N /= _len(N)[:, None] + 1e-9
    ao = np.zeros(len(Q))
    for h, w in ((0.03, 1.1), (0.08, 0.9), (0.17, 0.7), (0.32, 0.4)):
        ao += w * np.clip(h - g(Q + N * h), 0, None) / h
    ao = np.clip(ao / 2.2, 0, 1)
    l = V(*light); l /= np.linalg.norm(l)
    s = np.ones(len(Q)); t = 0.03                                                          # soft shadow
    for _ in range(14):
        d = g(Q + N * 0.012 + (l * t).astype(F32)); s = np.minimum(s, np.clip(9 * d / t, 0, 1)); t += 0.055
    dif = np.clip(N @ l, 0, 1) * (0.25 + 0.75 * s)
    hv = l + V(0, 0, 1); hv /= np.linalg.norm(hv)
    sp = np.clip(N @ hv, 0, 1) ** 24 * s
    rim = np.clip(N @ (V(0.85, 0.25, -0.35) / 0.97), 0, 1) ** 1.5
    c = (0.10 + 0.88 * dif + 0.16 * rim) * (1 - 0.72 * ao) + 0.20 * sp
    out = {}
    for k, v, z in (("shade", c, 0.0), ("ao", ao, 0.0), ("nz", N[:, 2], 0.0), ("ny", N[:, 1], 0.0), ("nx", N[:, 0], 0.0)):
        a = np.full(len(P), z, F32); a[hit] = v; out[k] = a.reshape(sh)
    loc = np.zeros((len(P), 3), F32); loc[hit] = Q @ M
    out["at"] = loc.reshape(*sh, 3)
    out["mask"] = hit.reshape(sh)
    return out
