"""A brick build of the user's own, from an LDraw file (.ldr, .mpd, .dat - what BrickLink Studio, LeoCAD and others export), drawn with the engine of bricks.py.
  brick_own - that build, or a little house made up on the spot while there is none
A file is read once: the pieces are kept in the app's settings folder under a short name, so designs made with it can be drawn again. How large every piece is
stands in brickparts.py. Figures and stickers are left out.

LDraw's axes: x to the right, y down, z away from the viewer; 20 units from stud to stud, a plate is 8 high. Here u = x / 20, v = -z / 20, z = -y / 20."""
import hashlib
import json
import math
import os
import re

import numpy as np

from . import anim, bricklight as light, iso, params
from .bricks import _BACK, _COLORS, _FINISH, BRICK, GREENS, Kit, LEAF, PLATE, SETS, STONE, STUD_H, WHITE, WOOD, _apart, _colors, _say, joint
from .core import Doc, Shape, mix, polygon, shade

TAU = math.tau
KINDS = (".ldr", ".mpd", ".dat")
MOST = 2000                                                                   # pieces
_KEPT = {}


class NoBuild(ValueError):
    """Said to the user as it is."""


# ------------------------------------------------------------------ reading a file
def _parts():
    if "parts" not in _KEPT:
        from . import brickparts
        T = {}
        for r in brickparts.ROWS.strip().split("\n"):
            name, kind, box, studs = r.split("|")
            T[name] = kind, tuple(map(int, box.split(","))), studs
        _KEPT["parts"] = T, brickparts.COLORS
    return _KEPT["parts"]


def _find(ref):
    """The row of a part, also when it is printed (3001p01) or an assembly (3001c01)."""
    T, _c = _parts()
    m = re.fullmatch(r"(?:s/)?(\d+[a-z]?)((?:p|c|d|ps|pb|pr)[0-9a-z]+)?\.dat", ref)
    if not m:
        return None
    return m[1] if m[1] in T else m[1].rstrip("abcdef") if m[1].rstrip("abcdef") in T else None


def _color(code, now):
    if code in ("16", "24"):
        return now
    m = re.fullmatch(r"(?:0x|#)[23]([0-9a-f]{6})", code.lower())
    return "#" + m[1].upper() if m else _parts()[1].get(int(code) if code.isdigit() else -1, now)


def read(path):
    """An LDraw file as {"pieces": [[part, colour, 12 numbers]], "left": {what was left out: how often}, "plain": how many are drawn as
    plain blocks, "set": is it said to be a copy of a real set}."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".io":
        raise NoBuild("This is a Studio file. In Studio choose File, Export As, Export as LDraw, and use the .ldr or .mpd file it makes.")
    if ext not in KINDS:
        raise NoBuild("Use an LDraw file: .ldr or .mpd. BrickLink Studio, LeoCAD and MLCad can export one.")
    if os.path.getsize(path) > 30_000_000:
        raise NoBuild("That file is too large.")
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        text = fh.read()
    files, now, first = {}, None, None
    for line in text.replace("\r", "\n").split("\n"):
        w = line.split(None, 2)
        if len(w) >= 2 and w[0] == "0" and w[1].upper() == "FILE":
            now = (w[2] if len(w) > 2 else "").strip().replace("\\", "/").lower()
            first = first if first is not None else now
            files.setdefault(now, [])
        elif len(w) >= 2 and w[0] == "0" and w[1].upper() == "NOFILE":
            now = None
        elif w and w[0] in "01":
            if now is None:
                if first is None:
                    first = now = ""
                    files[""] = []
                else:
                    continue
            files[now].append(line)
    out, left = [], {}
    steps = [0]

    def walk(name, M, col, deep):
        for line in files[name]:
            w = line.split()
            if w[0] != "1" or len(w) < 15:
                continue
            steps[0] += 1
            if steps[0] > 200_000:
                raise NoBuild("That build is too large for the app.")
            try:
                x, y, z, a, b, c, d, e, f, g, h, i = N = [float(q) for q in w[2:14]]
            except ValueError:
                continue
            if not all(math.isfinite(q) and abs(q) < 1e6 for q in N):
                continue
            ref = " ".join(w[14:]).replace("\\", "/").lower()
            ref = ref[6:] if ref.startswith("parts/") else ref
            m = np.array([[a, b, c, x], [d, e, f, y], [g, h, i, z], [0, 0, 0, 1.0]])
            here, tone = M @ m, _color(w[1], col)
            part = _find(ref)
            if part and abs(np.linalg.det(here[:3, :3])) < 0.01:                # squashed flat: no piece at all
                continue
            if part:
                out.append([part, tone, [round(float(q), 4) for q in here[:3].ravel()]])
                if len(out) > MOST:
                    raise NoBuild(f"That build has more than {MOST} pieces. Take a part of it.")
            elif ref in files and not ref.endswith(".dat") and deep < 30:
                walk(ref, here, tone, deep + 1)
            else:
                left[ref] = left.get(ref, 0) + 1
    if first is not None:
        walk(first, np.eye(4), "#9BA19D", 0)
    if not out:
        raise NoBuild("There are no bricks in this file that the app knows." if left else "This is no LDraw file, or it is empty.")
    real = bool(re.search(r"^0 !THEME|^0 !LDRAW_ORG .*Model|^0 (Name:\s*)?\d{3,6}-\d\b", text, re.M))
    return {"pieces": out, "left": left, "set": real, "plain": sum(1 for p in out if _parts()[0][p[0]][0] == "o")}


def clean(name):
    """A name fit for a title: letters and numbers, without numbers of sets and names the stock sites turn down."""
    name = re.sub(r"\b\d{3,6}-\d+\b", " ", name)
    name = re.sub(r"\b\d{3,6}\b|\b(lego|legos|bricklink|ldraw|moc|studio|duplo|technic)\b", " ", re.sub(r"[^A-Za-z0-9' ]+", " ", name), flags=re.I)
    return re.sub(r"\s+", " ", name).strip()[:40].title()


def keep(got, name):
    """Keep what read() gave; the short name designs refer to it by."""
    from .ownlogo import _home
    data = {"name": clean(name) or "Brick Build", "pieces": got["pieces"]}
    key = hashlib.sha1(json.dumps(data).encode()).hexdigest()[:12]
    d = os.path.join(_home(), "builds")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, key + ".json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    _KEPT[key] = data
    return key, data["name"]


def build(key):
    """The build kept under that name, or None."""
    if not re.fullmatch(r"[0-9a-f]{12}", key or ""):
        return None
    if key not in _KEPT:
        from .ownlogo import _home
        try:
            with open(os.path.join(_home(), "builds", key + ".json"), encoding="utf-8") as fh:
                d = json.load(fh)
            _KEPT[key] = {"name": str(d["name"]), "pieces": [[str(p), str(c), [float(q) for q in M]] for p, c, M in d["pieces"]]}
        except (OSError, ValueError, KeyError, TypeError):
            return None
    return _KEPT[key]


# ------------------------------------------------------------------ pieces as bodies with flat faces
def _prism(ring, lo, hi, axis):
    """A body made by sliding a ring of points (p, q) along an axis from lo to hi: (corners, faces)."""
    put = {"x": lambda p, q, t: (t, p, q), "y": lambda p, q, t: (p, t, q), "z": lambda p, q, t: (p, q, t)}[axis]
    n = len(ring)
    P = [put(*r, lo) for r in ring] + [put(*r, hi) for r in ring]
    return P, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]


def _box(x0, y0, z0, x1, y1, z1):
    return _prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, "z")


def _round(cx, cz, r0, r1, y0, y1, n=20):
    """Upright: r1 at the top (y0), r0 at the bottom."""
    P = [(cx + r * math.cos(TAU * i / n), y, cz + r * math.sin(TAU * i / n)) for r, y in ((r1, y0), (r0, y1)) for i in range(n)]
    return P, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]


def _solids(part):
    """What a part is made of, in LDraw's units: ([(corners, faces)], [its studs (x, y, z)])."""
    kind, (x0, y0, z0, x1, y1, z1), s = _parts()[0][part]
    if s == "*":
        studs = [(x0 + 10 + 20 * i, y0, z0 + 10 + 20 * j) for i in range(round((x1 - x0) / 20)) for j in range(round((z1 - z0) / 20))]
    else:
        q = [tuple(map(int, t.split(","))) for t in s.split()]
        studs = [(t[0], t[2] if len(t) > 2 else y0, t[1]) for t in q]
    wide, deep = x1 - x0, z1 - z0
    lip = min(4, (y1 - y0) * 0.3)
    if kind in ("r", "c"):
        r = min(wide, deep) / 2
        return [_round((x0 + x1) / 2, (z0 + z1) / 2, r, r if kind == "r" else r * 0.62, y0, y1)], studs
    if kind == "w":                                                           # it turns about z
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, max(wide, y1 - y0) / 2
        return [_prism([(cx + r * math.cos(TAU * i / 20), cy + r * math.sin(TAU * i / 20)) for i in range(20)], z0, z1, "z")], []
    if kind == "s":
        flat = z1 - 20 if studs else z1 - 2
        return [_prism([(y0, z1), (y0, flat), (y1 - lip, z0), (y1, z0), (y1, z1)], x0, x1, "x")], studs
    if kind == "i":
        return [_prism([(y0, z0), (y0, z1), (y1, z1), (y1, z1 - 20), (y0 + lip, z0)], x0, x1, "x")], studs
    if kind == "d":
        m = (z0 + z1) / 2
        return [_prism([(y0, m), (y1 - lip, z0), (y1, z0), (y1, z1), (y1 - lip, z1)], x0, x1, "x")], studs
    if kind == "a" and wide >= 60:
        top = y0 + max(8, (y1 - y0) * 0.35)
        return [_box(x0, y0, z0, x1, top, z1), _box(x0, top, z0, x0 + 20, y1, z1), _box(x1 - 20, top, z0, x1, y1, z1)], studs
    return [_box(x0, y0, z0, x1, y1, z1)], studs


def bodies(pieces, turn=0):
    """Pieces as [(corners (n x 3) in this app's axes, faces, colour)] and studs [(u, v, z, colour)], standing on 0. turn: quarter turns to the left."""
    out, studs = [], []
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn % 4]
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float) @ np.array([[1, 0, 0], [0, 0, -1], [0, -1, 0]], float) / 20
    for part, col, m in pieces:
        M = np.array(m, float).reshape(3, 4)
        S, T = _solids(part)
        A, t = R @ M[:, :3], R @ M[:, 3]
        for P, F in S:
            out.append((np.array(P, float) @ A.T + t, F, col))
        up = A @ np.array([0, -1.0, 0]) * 20
        if up[2] > 0.99:                                                      # studs that look up; the others do not show in this style
            studs += [(*(A @ np.array(q, float) + t), col) for q in T]
    low = min(b[0][:, 2].min() for b in out)
    return [(P - [0, 0, low], F, q) for P, F, q in out], [(u, v, z - low, q) for u, v, z, q in studs]


# ------------------------------------------------------------------ drawing
def _order(lo, hi, kit):
    """The order in which boxes (corners lo and hi, n x 3) are drawn, far ones first."""
    n = len(lo)
    e = 0.06
    ends = [kit_flat(kit, np.where([a, b, c], hi, lo)) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    X, Y = np.array([q[0] for q in ends]), np.array([q[1] for q in ends])
    x0, x1, y0, y1 = X.min(0), X.max(0), Y.min(0), Y.max(0)
    ahead = np.zeros((n, n), bool)
    for k in range(3):
        ahead |= hi[:, k][:, None] <= lo[:, k][None, :] + e                    # i ends before j begins: j is nearer
    ahead &= ~ahead.T
    ahead &= (x0[:, None] < x1[None, :]) & (x0[None, :] < x1[:, None])          # only what meets on the page
    ahead &= (y0[:, None] < y1[None, :]) & (y0[None, :] < y1[:, None])
    np.fill_diagonal(ahead, False)
    wait = ahead.sum(0)
    near = (lo + hi).sum(1)
    ready, done, out = [int(i) for i in np.nonzero(wait == 0)[0]], np.zeros(n, bool), []
    while len(out) < n:
        if not ready:                                                         # three that lie over one another in a round: begin with the farthest
            left = np.nonzero(~done)[0]
            ready = [int(left[np.argmin(near[left])])]
        i = ready.pop()
        if done[i]:
            continue
        done[i] = True
        out.append(i)
        nxt = np.nonzero(ahead[i])[0]
        wait[nxt] -= 1
        ready += [int(j) for j in nxt if wait[j] == 0 and not done[j]]
    return out


def kit_flat(kit, P):
    """Many points on the page at once."""
    a, b, c, o = kit.at(1, 0, 0), kit.at(0, 1, 0), kit.at(0, 0, 1), kit.at(0, 0, 0)
    P = np.asarray(P, float)
    return tuple(o[k] + P[:, 0] * (a[k] - o[k]) + P[:, 1] * (b[k] - o[k]) + P[:, 2] * (c[k] - o[k]) for k in (0, 1))


def _face(kit, P, F, col, smooth):
    """The faces of a body that look at the viewer."""
    X, Y = kit_flat(kit, P)
    mid = P.mean(0)
    V = iso._V                                                                # where the viewer is: along this line everything falls on one point of the page
    eye = np.array([1.0, 1.0, 1.0] if V["default"] else [V["cb"], V["ca"], (V["cb"] * V["sa"] + V["ca"] * V["sb"]) * V["k"] / V["kz"]])
    for f in F:
        q = P[list(f)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        L = math.sqrt(float(n @ n))
        if L < 1e-9:
            continue
        n = n / L * (1 if n @ (q.mean(0) - mid) > 0 else -1)
        if n @ eye <= 1e-3:
            continue
        up, a, b = max(0.0, n[2]) ** 2, max(0.0, n[1]) ** 2, max(0.0, n[0]) ** 2
        tone = shade(col, (0.05 * up - 0.13 * a - 0.29 * b) / max(1e-6, up + a + b))
        kit.put(polygon([(X[i], Y[i]) for i in f]), tone, tone if smooth and len(f) == 4 else joint(tone))


def _light(kit, P, F, c, dark):
    """Bright edges and shadows on the level top of a body."""
    top = P[:, 2].max()
    for f in F:
        q = P[list(f)]
        if abs(q[:, 2] - top).max() > 0.02:
            continue
        x0, y0, x1, y1 = q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()
        mid = q.mean(0)
        if len(f) < 9:
            for a, b in zip(q, np.roll(q, -1, 0)):
                m = (a + b) / 2 - mid
                n = math.hypot(m[0], m[1]) or 1
                if m[1] / n > 0.6 or m[0] / n > 0.6:
                    light.edge(kit, a, b, shade(c, 0.30 if m[1] > m[0] else 0.16), 0.04)
        D = dark(x0, y0, x1, y1, top)
        if D:
            ring = [(int(round(a * light.SC)), int(round(b * light.SC))) for a, b, _z in q]
            pc = light.pc
            clip = pc.Pyclipper()
            try:
                clip.AddPaths(D, pc.PT_SUBJECT, True)
                clip.AddPath(ring, pc.PT_CLIP, True)
                D = clip.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO)
            except pc.ClipperException:
                D = []
            if D:
                kit.put(light.path(D, lambda a, b: kit.at(a, b, top)), light.dim(shade(c, 0.05)))
        return


def _lifts(kit, B, t):
    """How high every body still is above its place at the moment t, and how high out of the page is."""
    far = kit.doc.height / kit.s + 10
    lift = np.zeros(len(B))
    if t is not None:
        q = (t + 0.5) % 1.0
        done = min(1.0, q / 0.46) if q < 0.5 else min(1.0, max(0.0, (0.96 - q) / 0.30))
        order = sorted(range(len(B)), key=lambda i: (round(float(B[i][0][:, 2].min()), 1), (i * 7919) % 104729))
        for r, i in enumerate(order):                                         # from the ground up
            k = min(1.0, max(0.0, (done - r / len(B) * 0.8) / 0.2))
            lift[i] = (1 - k) ** 2 * far
    return lift, far


def draw(kit, B, S, t=None):
    """Bodies and studs, far ones first. t: the moment of the loop in which the build puts itself together."""
    lift, far = _lifts(kit, B, t)
    if t is not None:
        gone = lift >= far - 1e-6
    else:
        gone = np.zeros(len(B), bool)
    lo, hi = np.array([b[0].min(0) for b in B]), np.array([b[0].max(0) for b in B])
    items = [(lo[i] + [0, 0, lift[i]], hi[i] + [0, 0, lift[i]], ("body", i)) for i in range(len(B)) if not gone[i]]
    still = lift < 1e-6
    for u, v, z, c in S:
        under = np.nonzero((lo[:, 0] < u) & (hi[:, 0] > u) & (lo[:, 1] < v) & (hi[:, 1] > v))[0]
        own = [i for i in under if abs(hi[i, 2] - z) < 0.45 and lo[i, 2] < z - 0.05]
        if not own or gone[own[0]]:
            continue
        if any(still[i] and lo[i, 2] < z + 0.1 < hi[i, 2] for i in under):     # something sits on it
            continue
        h = z + lift[own[0]]
        items.append((np.array([u - 0.36, v - 0.36, h]), np.array([u + 0.36, v + 0.36, h + STUD_H]), ("stud", (u, v, h, c))))
    if not items:
        return
    A, Z = np.array([i[0] for i in items]), np.array([i[1] for i in items])
    solid = np.array([i[2][0] == "body" for i in items])

    def dark(x0, y0, x1, y1, z):
        """What lies in shadow on a level piece at height z."""
        rise, d = Z[:, 2] - z, light.D
        near = solid & (rise > 0.08) & (A[:, 0] < x1) & (Z[:, 1] > y0) & (Z[:, 0] + d[0] * rise > x0) & (A[:, 1] + d[1] * rise < y1)
        return light.join([light.swept(A[j, 0], A[j, 1], Z[j, 0], Z[j, 1], d, max(0.0, A[j, 2] - z), rise[j]) for j in np.nonzero(near)[0]])
    for k in _order(np.array([i[0] for i in items]), np.array([i[1] for i in items]), kit):
        what, q = items[k][2]
        if what == "stud":
            kit.stud(*q, dark=bool(kit.real and light.inside(dark(q[0] - 0.01, q[1] - 0.01, q[0] + 0.01, q[1] + 0.01, q[2]), q[0], q[1])))
        else:
            P, F, c = B[q]
            _face(kit, P + [0, 0, lift[q]], F, c, len(F) > 12)
            if kit.real:
                _light(kit, P + [0, 0, lift[q]], F, c, dark)


# ------------------------------------------------------------------ a little house, while there is no build
def _house(rng, cols):
    """Bodies and studs of a house with a tiled roof, another one every time."""
    B, S = [], []

    def lay(x, y, z, dx, dy, h, c, studs=True):
        P, F = _box(x, y, z, x + dx, y + dy, z + h)
        B.append((np.array(P, float), F, c))
        if studs:
            S.extend((x + i + 0.5, y + j + 0.5, z + h, c) for i in range(dx) for j in range(dy))

    def tile(x, y, z, wide, side, c):
        """A roof brick two deep, wide studs along the ridge, sinking to the front (1) or the back (-1)."""
        a, b = (y, y + 2) if side > 0 else (y + 2, y)
        m = a + side
        P, F = _prism([(a, z + BRICK), (m, z + BRICK), (b, z + 0.2), (b, z), (a, z)], x, x + wide, "x")
        B.append((np.array(P, float), F, c))
        S.extend((x + i + 0.5, a + side * 0.5, z + BRICK, c) for i in range(wide))

    def row(x0, x1, y, z, c, side):
        x = x0
        while x < x1:
            w = min(rng.choice([1, 2, 2, 3]), x1 - x)
            tile(x, y, z, w, side, c)
            x += w
    n, m, floors = rng.choice([8, 10, 12]), rng.choice([6, 8]), rng.choice([4, 5, 8])
    wall, roof, door = (cols * 3)[:3]
    for x in range(-2, n + 2, 2):                                             # the ground
        for y in range(-2, m + 4, 2):
            lay(x, y, 0, 2, 2, PLATE, GREENS[(x * 3 + y) // 2 % 3] if not (y >= m and n // 2 - 1 <= x <= n // 2) else STONE)
    for k in range(floors):
        z = PLATE + k * BRICK
        level = k % 4
        for side in ("front", "back", "left", "right"):
            along = n if side in ("front", "back") else m - 2
            i = 0
            while i < along:
                col, w = wall, 1
                if side == "front" and k < 3 and n // 2 - 1 <= i <= n // 2:
                    col = door
                elif side in ("front", "right") and level in (1, 2) and i % 4 in ((1, 2) if side == "front" else (1, 2)) and i < along - 1:
                    col = "#8AD4F2"
                want = rng.choice([1, 2, 3]) if col == wall else 1
                while w < want and i + w < along and not (side == "front" and k < 3 and i + w in (n // 2 - 1, n // 2)) and not (side in ("front", "right") and level in (1, 2) and (i + w) % 4 in (1, 2)):
                    w += 1
                if side in ("front", "back"):
                    lay(i, m - 1 if side == "front" else 0, z, w, 1, BRICK, col)
                else:
                    lay(0 if side == "left" else n - 1, 1 + i, z, 1, w, BRICK, col)
                i += w
    z = PLATE + floors * BRICK
    k = 0
    while m - 2 * k > 0:                                                      # the roof, row by row to the ridge
        row(0, n, m - 1 - k, z, roof, 1)
        row(0, n, k - 1, z, roof, -1)
        for y in range(k + 1, m - 1 - k):                                     # the gables
            lay(0, y, z, 1, 1, BRICK, wall)
            lay(n - 1, y, z, 1, 1, BRICK, wall)
        if m - 2 * k <= 2:
            break
        z += BRICK
        k += 1
    for x in range(0, n, 2):
        lay(x, m // 2 - 1, z + BRICK, 2, 2, PLATE, shade(roof, -0.15))
    for x, y in ((-2, m + 2), (n, m + 2))[:rng.choice([1, 2])]:               # trees
        lay(x, y, PLATE, 1, 1, BRICK, WOOD)
        for q, w in enumerate((2, 2, 1)):
            lay(x, y, PLATE + BRICK * (q + 1), w, w, BRICK, LEAF if q % 2 else GREENS[2])
    return B, S


def brick_own(rng, W, H, pal=None):
    p = params.get()
    own = build(p.build)
    name, cols, bg = _colors(rng, pal, ("classic", "classic", "pastel", "candy", "retro", "earth"))
    use = _apart(cols, bg, 0.12)
    rng.shuffle(use)
    if own:
        side = {"front": 0, "right": 1, "back": 2, "left": 3}.get(p.brk_side, 0)
        B, S = bodies(own["pieces"], side)
        if p.brk_colors in SETS or p.custom_palette:                          # other colours: the most used one first
            many = {}
            for _P, _F, c in B:
                many[c] = many.get(c, 0) + 1
            new = {c: (use[i % len(use)] if i < len(use) else shade(use[i % len(use)], 0.25)) for i, c in enumerate(sorted(many, key=lambda c: -many[c]))}
            B, S = [(P, F, new[c]) for P, F, c in B], [(*s[:3], new.get(s[3], s[3])) for s in S]
        else:
            name = "Colorful"
        label = own["name"]
    else:
        B, S = _house(rng, use)
        label = "Little House"
    pts = np.vstack([b[0] for b in B])
    lo, hi = pts.min(0), pts.max(0)
    plate = p.brk_plate == "yes"
    if plate:
        x0, y0, x1, y1 = math.floor(lo[0] + 0.05) - 2, math.floor(lo[1] + 0.05) - 2, math.ceil(hi[0] - 0.05) + 2, math.ceil(hi[1] - 0.05) + 2
        ground = _apart([LEAF, STONE, WHITE], bg, 0.12)[0]
        P, F = _box(x0, y0, -PLATE, x1, y1, 0)
        S = [(x + 0.5, y + 0.5, 0.0, ground) for x in range(x0, x1) for y in range(y0, y1)] + S
        lo, hi = np.minimum(lo, [x0, y0, -PLATE]), np.maximum(hi, [x1, y1, 0])
    doc = Doc(W, H, bg)
    one = Kit(doc, 1.0, 0, 0)
    e = 0.06 * max(hi[0] - lo[0], hi[1] - lo[1])
    X, Y = kit_flat(one, np.vstack([pts, pts + [0, 0, STUD_H], [[x, y, lo[2]] for x in (lo[0], hi[0] + e) for y in (lo[1], hi[1] + e)]]))
    s = min(W * 0.84 / (X.max() - X.min()), H * 0.84 / (Y.max() - Y.min()), min(W, H) / 7)
    kit = Kit(doc, s, W / 2 - (X.max() + X.min()) / 2 * s, H / 2 - (Y.max() + Y.min()) / 2 * s)
    if kit.real:
        d, t0 = light.D, lo[2]
        area = []
        for b, up in zip(B, _lifts(kit, B, anim.t())[0]):                      # (a brick on its way: the higher, the fainter)
            a, z, e = b[0].min(0), b[0].max(0), up * 0.13
            if min(z[0] - a[0], z[1] - a[1]) > 2 * e:
                area.append(light.swept(a[0] + e, a[1] + e, z[0] - e, z[1] - e, d, a[2] - t0 + up, z[2] - t0 + up))
        if plate:
            area.append(light.swept(lo[0], lo[1], hi[0], hi[1], d, 0, PLATE))
        light.soft(doc, kit, light.join(area), t0, bg)
    else:
        doc.layers.insert(0, ("Shadow", []))
        doc.add("Shadow", Shape(polygon([kit.at(u, v, lo[2]) for u, v in ((lo[0] + e, lo[1] + e), (hi[0] + e, lo[1] + e), (hi[0] + e, hi[1] + e), (lo[0] + e, hi[1] + e))]), fill=mix(bg, "#000000", 0.14)))
    if plate:                                                                 # it lies there before the first brick comes
        _face(kit, np.array(P, float), F, ground, False)
        t = anim.t()
        free = [q for q in S[:(x1 - x0) * (y1 - y0)]]
        S = S[len(free):]
        lows = [b for b in B if b[0][:, 2].min() < 0.1]
        covered = [] if t is not None else [(b[0].min(0), b[0].max(0)) for b in lows]
        for u, v, z, c in sorted(free, key=lambda q: q[0] + q[1]):
            if not any(a[0] < u < b[0] and a[1] < v < b[1] for a, b in covered):
                kit.stud(u, v, z, c)
    draw(kit, B, S, anim.t())
    title = f"{label} Built From {name} Toy Bricks, Isometric 3D Building Block Model, Playful Construction Toy Illustration"
    words = [q for q in re.findall(r"[a-z]{3,}", label.lower())]
    return doc, _say("brick_own", f"Toy Brick {label}", title, [f"{label} Made of Toy Bricks", f"Building Block {label}", f"Isometric Brick {label}"], f"{label}, built from toy bricks.",
                     [label.lower(), *words, "isometric", "model"] + ([] if own else ["home", "cottage", "roof", "garden"]), list(dict.fromkeys(b[2] for b in B))[:6], bg)


STYLES = {"brick_own": "Your own brick build (LDraw file), or a little house"}
GENERATORS = {"brick_own": brick_own}
OPTIONS = ((("brick_own",), [("brk_side", "Seen from (your build)", {"auto": "Front", "right": "Right", "back": "Back", "left": "Left"}), ("brk_plate", "Baseplate", {"auto": "None", "yes": "Studded plate"}),
                             ("brk_colors", "Bricks", {**_COLORS[2], "auto": "As in the file"}), _BACK]),)
OPTIONS = tuple((styles, [*rows, _FINISH]) for styles, rows in OPTIONS)
