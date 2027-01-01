"""Retro 3D & dither: early-computer graphics as stock art.
  dither_objects    - 3D primitives (sphere, torus, box, cylinder, cone) ray-marched, lit, and Bayer-dithered into square
                      pixels in a few-colour retro palette (1-bit Mac, Game Boy, CGA, amber, vapor)
  wireframe_3d      - 80s vector wireframes: torus, globe, terrain, cube, in neon with a glow
  retro_primitives  - 90s clip-art 3D: spheres, cylinders, cones and rings with stepped (posterized) shading
Every pixel run becomes one rectangle, so the EPS stays light and every square is a real vector shape."""
import math

import numpy as np

from .core import Doc, Shape, circle, ellipse, polygon, rect, mix, shade
from .refs7 import _info

BAYER = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38],
                  [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
                  [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]], dtype=float) / 64.0

# each ramp: background, then shading from shadow to highlight
RAMPS = {"mac": ["#101010", "#F2F0E6"], "gameboy": ["#0F380F", "#306230", "#8BAC0F", "#9BBC0F"],
         "cga": ["#000000", "#AA00AA", "#00AAAA", "#FFFFFF"], "amber": ["#140A00", "#6B3A00", "#D98C1A", "#FFC966"],
         "vapor": ["#1A1040", "#6B2FA0", "#FF5FA2", "#FFD1E8"], "blueprint": ["#0B2545", "#1F5FA0", "#8EC5FF", "#EAF4FF"],
         "sunset": ["#2B0F3A", "#A3245E", "#F26A4B", "#FFD27D"], "mono_green": ["#020A04", "#0F7A2A", "#58FF7A"],
         "ink": ["#F2ECDD", "#1B1B1F", "#6B6B70", "#D8D2C4"], "navy": ["#F4EEDF", "#1D2B53", "#4C6EB1", "#C9D6F0"],
         "terracotta": ["#F3E7D6", "#5A2A1A", "#C2583A", "#F2B38E"], "mint": ["#EAF7F1", "#14503F", "#2FB386", "#A8E9CF"],
         "lime": ["#0A0A0A", "#1F4D00", "#7CFF00", "#E6FFB3"], "hot_pink": ["#0D0221", "#7A0050", "#FF2E97", "#FFC2E2"],
         "ice": ["#0B1320", "#1C3F6E", "#5FA8E6", "#DFF2FF"], "gold": ["#120E06", "#5C3D0A", "#C9962B", "#FFE7A1"],
         "lilac_peach": ["#FFF4EC", "#5B3A7A", "#C78BD6", "#FFC9A8"], "ocean": ["#0E1B2C", "#1E5F74", "#F28C6B", "#FFE29A"],
         "red": ["#F5F0E8", "#5E0B15", "#C21E2E", "#F4A4A4"], "grey": ["#E9E9E9", "#202020", "#7D7D7D", "#FFFFFF"],
         "riso": ["#F4EFE6", "#2B3A8C", "#FF5C8A", "#FFD6E2"], "forest": ["#F1EEE2", "#1F3D2B", "#6E9C4F", "#D8E6A6"],
         "spec_fire": ["#05050A", "#3A0A28", "#B0123C", "#FF5A1E", "#FFB21E", "#FFF2A6", "#FFFFFF"],
         "spec_ice": ["#05050A", "#101A55", "#1C5BFF", "#38C8FF", "#BFF6FF", "#FFFFFF"],
         "spec_holo": ["#0A0A14", "#3A2A7A", "#6A5AFF", "#3FD6FF", "#7DFFC8", "#FFF07A", "#FFFFFF"],
         "spec_full": ["#05050A", "#1A1AD8", "#0090FF", "#2EE6FF", "#FFE84A", "#FF9A1A", "#FF2E2E"],
         "spec_candy": ["#FFFFFF", "#2A1A6E", "#8A3AFF", "#FF5AC8", "#FFB4E6", "#FFE6F6"],
         "spec_greys": ["#F7F7F5", "#0B0B0E", "#2A2A2E", "#6E6E73", "#9A9A9E", "#E4E4E3"]}
RAMP_NAMES = {"mac": "1-Bit Black and White", "gameboy": "Green Game Boy Style", "cga": "CGA Magenta and Cyan", "amber": "Amber Monitor",
              "vapor": "Pink and Purple", "blueprint": "Blue", "sunset": "Sunset", "mono_green": "Green Phosphor", "ink": "Black Ink on Cream",
              "navy": "Navy on Cream", "terracotta": "Terracotta", "mint": "Mint Green", "lime": "Neon Lime", "hot_pink": "Hot Pink",
              "ice": "Icy Blue", "gold": "Gold on Black", "lilac_peach": "Lilac and Peach", "ocean": "Teal and Coral", "red": "Red on Cream",
              "grey": "Grey", "riso": "Risograph Blue and Pink", "forest": "Forest Green",
              "spec_fire": "Fire Spectrum", "spec_ice": "Ice Spectrum", "spec_holo": "Holographic Spectrum", "spec_full": "Full Spectrum",
              "spec_candy": "Candy Spectrum", "spec_greys": "Stepped Grey"}
# multicolour sets: a background and one ramp (shadow, mid, light) per object
MULTI = {"dark": ("#14121F", [["#5C1A3A", "#FF4F8B", "#FFC2D6"], ["#0E4A5C", "#27C7E8", "#C8F4FF"], ["#5C4400", "#FFC21A", "#FFF0B3"],
                              ["#1F5200", "#7CDB2B", "#DDFFB8"], ["#5C2300", "#FF7A2E", "#FFD5B8"], ["#35206B", "#9A6BFF", "#E2D6FF"]]),
         "light": ("#F4EFE6", [["#7A1236", "#F2557F", "#FFD0DD"], ["#0B4D63", "#1EA5C9", "#BFEFFF"], ["#6B4C00", "#F2B705", "#FFF1B8"],
                               ["#1E4D2B", "#3FA34D", "#CDEFC6"], ["#6B2A00", "#F06A1D", "#FFD2B8"], ["#2E1F66", "#7B5CF0", "#DCD3FF"]])}


def seal(doc, W, H):
    """Give every filled shape a hairline stroke in its own colour, so shapes that only touch never show a seam between them."""
    w = min(W, H) * 0.0006
    for _, shapes in doc.layers:
        for sh in shapes:
            if sh.fill and not sh.stroke:
                sh.stroke, sh.width, sh.join = sh.fill, w, "miter"


def _emit(doc, layer, idx, px, ramp, skip=0):
    """Draw an index image (rows x cols of ramp indices) as merged horizontal runs of square pixels."""
    rows, cols = idx.shape
    for k, col in enumerate(ramp):
        if k == skip:
            continue
        m = idx == k
        for j in range(rows):
            row = m[j]
            if not row.any():
                continue
            d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
            starts, ends = np.where(d == 1)[0], np.where(d == -1)[0]
            for a, b in zip(starts, ends):
                doc.add(layer, Shape(rect(a * px, j * px, (b - a) * px + px * 0.05, px * 1.05), fill=col))   # overlap: no seams


def _dither(v, n):
    """Values 0..1 to ramp indices 0..n-1 with an 8x8 ordered dither."""
    rows, cols = v.shape
    th = np.tile(BAYER, (rows // 8 + 1, cols // 8 + 1))[:rows, :cols]
    return np.clip(np.floor(v * (n - 1) + th), 0, n - 1).astype(int)


# ---------------------------------------------------------------- ray marching
def _rot(p, ax, ay):
    x, y, z = p
    c, s = math.cos(ay), math.sin(ay)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(ax), math.sin(ax)
    y, z = y * c - z * s, y * s + z * c
    return x, y, z


def _sdf(kind, p, size, ax, ay):
    x, y, z = _rot(p, ax, ay)
    if kind == "sphere":
        return np.sqrt(x * x + y * y + z * z) - size
    if kind == "torus":
        q = np.sqrt(x * x + z * z) - size
        return np.sqrt(q * q + y * y) - size * 0.38
    if kind == "box":
        b = size * 0.75
        qx, qy, qz = np.abs(x) - b, np.abs(y) - b, np.abs(z) - b
        out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        return out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - size * 0.05
    if kind == "cylinder":
        dx = np.sqrt(x * x + z * z) - size * 0.6
        dy = np.abs(y) - size
        return np.minimum(np.maximum(dx, dy), 0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2)
    if kind == "cone":
        # a cone pointing up, base radius 0.8 size, height 1.6 size
        h = size * 1.6
        yy = y + size * 0.8
        r = np.sqrt(x * x + z * z)
        k = 0.8 * size / h
        d1 = (r - (h - yy) * k) / math.sqrt(1 + k * k)
        return np.maximum(np.maximum(d1, -yy), yy - h)
    if kind == "capsule":
        h = size * 0.55
        return np.sqrt(x * x + np.maximum(np.abs(y) - h, 0) ** 2 + z * z) - size * 0.45
    if kind == "rbox":                                       # a soft, rounded cube
        return _box(x, y, z, size * 0.55, size * 0.55, size * 0.55) - size * 0.22
    if kind == "hexprism":
        qx, qy, qz = np.abs(x), np.abs(z), np.abs(y)
        kx, ky, kz = -0.8660254, 0.5, 0.57735
        dot = np.minimum(kx * qx + ky * qy, 0)
        qx, qy = qx - 2 * dot * kx, qy - 2 * dot * ky
        hx, hy = size * 0.8, size * 0.55
        dx = np.sqrt((qx - np.clip(qx, -kz * hx, kz * hx)) ** 2 + (qy - hx) ** 2) * np.sign(qy - hx)
        dy = qz - hy
        return np.minimum(np.maximum(dx, dy), 0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2)
    if kind == "triprism":
        qz = np.abs(z)
        return np.maximum(qz - size * 0.6, np.maximum(np.abs(x) * 0.866 + y * 0.5, -y) - size * 0.55)
    if kind == "pyramid":
        top, bot, b = size * 0.85, -size * 0.6, size * 0.8
        hh = top - bot
        nrm = math.sqrt(hh * hh + b * b)
        sx = (np.abs(x) * hh + (y - bot) * b - b * hh) / nrm
        sz = (np.abs(z) * hh + (y - bot) * b - b * hh) / nrm
        return np.maximum(bot - y, np.maximum(sx, sz))
    if kind == "cross":
        a, b = size * 0.9, size * 0.3
        return np.minimum(np.minimum(_box(x, y, z, a, b, b), _box(x, y, z, b, a, b)), _box(x, y, z, b, b, a)) - size * 0.03
    if kind == "dome":
        yy = y + size * 0.4
        return np.maximum(np.sqrt(x * x + yy * yy + z * z) - size, -yy)
    # octahedron
    return (np.abs(x) + np.abs(y) + np.abs(z) - size * 1.15) * 0.577


def _box(x, y, z, bx, by, bz):
    qx, qy, qz = np.abs(x) - bx, np.abs(y) - by, np.abs(z) - bz
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0)


def _scene(objs, X, Y, Z):
    d = None
    for kind, (ox, oy, oz), size, ax, ay in objs:
        dd = _sdf(kind, (X - ox, Y - oy, Z - oz), size, ax, ay)
        d = dd if d is None else np.minimum(d, dd)
    return d


def _render(objs, cols, rows, aspect, light, floor=None, ortho=False):
    """Brightness 0..1 per pixel, or -1 where a ray hits nothing."""
    u = (np.arange(cols) + 0.5) / cols * 2 - 1
    v = (np.arange(rows) + 0.5) / rows * 2 - 1
    U, V = np.meshgrid(u * aspect, -v)
    if ortho:                                                # parallel rays: every shape in a grid seen at exactly the same angle
        ro = np.stack([U * 2.2, V * 2.2, np.full_like(U, -4.2)], axis=-1)
        dirs = np.zeros(U.shape + (3,))
        dirs[..., 2] = 1.0
    else:
        ro = np.array([0.0, 0.0, -4.2])
        dirs = np.stack([U, V, np.full_like(U, 1.9)], axis=-1)
        dirs /= np.linalg.norm(dirs, axis=-1, keepdims=True)
    t = np.zeros(U.shape)
    hit = np.zeros(U.shape, bool)
    for _ in range(90):
        P = ro + dirs * t[..., None]
        d = _scene(objs, P[..., 0], P[..., 1], P[..., 2])
        hit |= d < 0.002
        t = np.where(hit, t, t + d * 0.9)
        if (t > 12).all():
            break
    P = ro + dirs * t[..., None]
    e = 0.002
    nx = _scene(objs, P[..., 0] + e, P[..., 1], P[..., 2]) - _scene(objs, P[..., 0] - e, P[..., 1], P[..., 2])
    ny = _scene(objs, P[..., 0], P[..., 1] + e, P[..., 2]) - _scene(objs, P[..., 0], P[..., 1] - e, P[..., 2])
    nz = _scene(objs, P[..., 0], P[..., 1], P[..., 2] + e) - _scene(objs, P[..., 0], P[..., 1], P[..., 2] - e)
    N = np.stack([nx, ny, nz], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    Ld = np.array(light) / np.linalg.norm(light)
    diff = np.clip((N * Ld).sum(-1), 0, 1)
    R = 2 * (N * Ld).sum(-1, keepdims=True) * N - Ld
    spec = np.clip((R * -dirs).sum(-1), 0, 1) ** 24
    val = 0.12 + 0.75 * diff + 0.45 * spec
    val = np.clip(val, 0, 1)
    out = np.where(hit & (t < 12), val, -1.0)
    best, oid = None, np.zeros(U.shape, int)
    for i, (kind, (ox, oy, oz), size, ax, ay) in enumerate(objs):
        dd = _sdf(kind, (P[..., 0] - ox, P[..., 1] - oy, P[..., 2] - oz), size, ax, ay)
        if best is None:
            best = dd
        else:
            oid = np.where(dd < best, i, oid)
            best = np.minimum(best, dd)
    return out, oid


KINDS = ["sphere", "torus", "box", "cylinder", "cone", "octa", "capsule", "rbox", "hexprism", "triprism", "pyramid", "cross", "dome"]
SHAPE_NAMES = {"sphere": "Sphere", "torus": "Torus", "box": "Cube", "cylinder": "Cylinder", "cone": "Cone", "octa": "Octahedron",
               "capsule": "Capsule", "rbox": "Rounded Cube", "hexprism": "Hexagonal Prism", "triprism": "Triangular Prism",
               "pyramid": "Pyramid", "cross": "Cross", "dome": "Dome"}


def _layout(rng, kind_pool, aspect, can_seam):
    """-> layout, objects, a colour key per object, and how shapes meet the edge: inside, bleed (cropped by the page edge)
    or seamless (the page tiles; shapes crossing one edge come back on the other)."""
    layout = rng.choice(["single", "trio", "set", "scatter", "grid", "grid", "same", "same", "spread", "spread"])
    rnd = lambda: (rng.uniform(-0.7, 0.7), rng.uniform(-0.9, 0.9))      # noqa: E731
    if layout == "single":
        k = rng.choice(kind_pool)
        return layout, [(k, (0, 0, 0), 1.05) + rnd()], [0], "inside"
    if layout == "trio":
        ks = rng.sample(kind_pool, 3)
        return layout, [(k, (x * aspect * 1.25, rng.uniform(-0.15, 0.15), 0.0), 0.62) + rnd() for k, x in zip(ks, (-1.0, 0.0, 1.0))], [0, 1, 2], "inside"
    if layout == "set":
        ks = rng.sample(kind_pool, 6)
        return layout, [(k, (((i % 3) - 1) * aspect * 0.95, (0.5 - i // 3) * 1.55, 0.0), 0.48) + rnd() for i, k in enumerate(ks)], list(range(6)), "inside"
    if layout == "scatter":                                  # floating shapes of different sizes at different depths
        objs, placed = [], []
        for _ in range(200):
            if len(objs) >= rng.randint(7, 10):
                break
            size = rng.choice([0.25, 0.32, 0.4, 0.5, 0.62])
            z = rng.uniform(-0.6, 1.4)
            sc = 4.2 / (4.2 + z)
            x = rng.uniform(-1.8, 1.8) * aspect / sc * 0.9
            y = rng.uniform(-1.6, 1.6) / sc * 0.85
            sx, sy, sr = x * sc, y * sc, size * sc
            if all(math.hypot(sx - a, sy - b) > (sr + r) * 1.15 for a, b, r in placed):
                placed.append((sx, sy, sr))
                objs.append((rng.choice(kind_pool), (x, y, z), size) + rnd())
        return layout, objs, list(range(len(objs))), "inside"
    edge = rng.choice(["inside", "bleed", "bleed", "seamless", "seamless"])
    if edge == "seamless" and not can_seam:
        edge = "bleed"
    PW, PH = 4.4 * aspect, 4.4                               # the page in world units (orthographic view)
    if layout in ("grid", "same"):
        nc = rng.choice([4, 5, 6, 7] if layout == "grid" else [4, 5, 6, 7, 8])
        nr = max(2, round(nc / aspect))
        if edge == "inside":
            hw, hh = 2.0 * aspect, 2.0
            cw, ch = 2 * hw / nc, 2 * hh / nr
            ox, oy, ext = 0.5, 0.5, 0
        else:
            hw, hh = PW / 2, PH / 2
            cw, ch = PW / nc, PH / nr
            ox, oy = (rng.uniform(0, 1), rng.uniform(0, 1)) if edge == "bleed" else (rng.choice([0.0, 0.5]), rng.choice([0.0, 0.5]))
            ext = 1                                          # one more row and column all round, cut by the page edge
        size = min(cw, ch) * rng.uniform(0.3, 0.36)
        k0 = rng.choice(kind_pool)
        same_turn = layout == "same" or rng.random() < 0.5
        t0 = rnd()
        cell_kind = {(i, j): (k0 if layout == "same" else (kind_pool[(i + j * 2) % len(kind_pool)] if rng.random() < 0.6 else rng.choice(kind_pool)))
                     for i in range(nc) for j in range(nr)}
        cell_turn = {(i, j): t0 if same_turn else rnd() for i in range(nc) for j in range(nr)}
        objs, keys = [], []
        for j in range(-ext, nr + ext):
            for i in range(-ext, nc + ext):
                key = (i % nc, j % nr) if edge == "seamless" else (i, j)
                kind = cell_kind.get(key) or cell_kind[(i % nc, j % nr)]
                turn = cell_turn.get(key) or cell_turn[(i % nc, j % nr)]
                objs.append((kind, (-hw + cw * (i + ox), hh - ch * (j + oy), 0.0), size) + turn)
                keys.append(key)
        return layout, objs, keys, edge
    # spread: random but evenly spaced (dart throwing with a minimum gap; wrapped around for a seamless page)
    hw, hh = (2.0 * aspect, 2.0) if edge == "inside" else (PW / 2, PH / 2)
    n_target = rng.choice([14, 20, 28, 36])
    size = math.sqrt(hw * hh * 4 / n_target) * 0.3
    gap = size * 2.7
    pad = size * 1.2 if edge == "inside" else 0.0
    pts = []

    def dist2(a, b):
        dx, dy = a[0] - b[0], a[1] - b[1]
        if edge == "seamless":
            dx = (dx + PW / 2) % PW - PW / 2
            dy = (dy + PH / 2) % PH - PH / 2
        return dx * dx + dy * dy
    for _ in range(12000):
        if len(pts) >= n_target:
            break
        p = (rng.uniform(-hw + pad, hw - pad), rng.uniform(-hh + pad, hh - pad))
        if all(dist2(p, q) > gap * gap for q in pts):
            pts.append(p)
    same = rng.random() < 0.35
    k0, t0 = rng.choice(kind_pool), rnd()
    attrs = [((k0 if same else rng.choice(kind_pool)), t0 if same else rnd()) for _ in pts]
    objs, keys = [], []
    for n, ((x, y), (kind, turn)) in enumerate(zip(pts, attrs)):
        shifts = [(0, 0)]
        if edge == "seamless":                               # copies across the edges it touches
            shifts = [(dx, dy) for dx in (-PW, 0, PW) for dy in (-PH, 0, PH)
                      if abs(x + dx) < hw + size * 1.6 and abs(y + dy) < hh + size * 1.6]
        for dx, dy in shifts:
            objs.append((kind, (x + dx, y + dy, 0.0), size) + turn)
            keys.append(n)
    return layout, objs, keys, edge


def luminance_dark(c):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return (0.299 * r + 0.587 * g + 0.114 * b) < 128


def _hue_ramps(rng, n, dark_bg):
    """n colour ramps (shadow, mid, light) at evenly spread hues, for one-colour-per-shape sheets."""
    import colorsys
    h0 = rng.random()
    sat = rng.uniform(0.55, 0.85)
    out = []
    for k in range(n):
        h = (h0 + k / n) % 1.0
        c = lambda hh, s_, v_: "#%02X%02X%02X" % tuple(int(round(255 * q)) for q in colorsys.hsv_to_rgb(hh, s_, v_))   # noqa: E731
        out.append([c(h, sat, 0.32 if dark_bg else 0.38), c(h, sat, 0.88), c(h, sat * 0.35, 1.0)])
    return out


def dither_objects(rng, W, H, pal=None):
    aspect = W / H
    g = math.gcd(int(W), int(H))
    step = int(W) // g                                       # columns must be a multiple of this for the page to tile exactly
    layout, objs, keys, edge = _layout(rng, KINDS, aspect, step <= 40 and float(W).is_integer() and float(H).is_integer())
    multi = rng.random() < (0.85 if layout == "same" else 0.35)
    if multi and (layout in ("same", "spread", "grid") and rng.random() < 0.6):
        dark_bg = rng.random() < 0.5
        bg = rng.choice(["#14121F", "#0E1116", "#1B1530"] if dark_bg else ["#F4EFE6", "#FFFFFF", "#F1F4F2", "#FBF3EC"])
        ramps = [[bg] + h for h in _hue_ramps(rng, rng.choice([4, 5, 6, 7, 8]), dark_bg)]
        rn = "Multicolor"
    elif multi:
        mode = rng.choice(list(MULTI))
        bg, hues = MULTI[mode]
        hues = list(hues)
        rng.shuffle(hues)
        ramps = [[bg] + h for h in hues]
        rn = "Multicolor"
    else:
        spec = [k for k in RAMPS if k.startswith("spec_")]
        ramp_name = rng.choice(spec if rng.random() < 0.4 else list(RAMPS))
        ramps = [RAMPS[ramp_name]]
        bg = ramps[0][0]
        rn = RAMP_NAMES[ramp_name]
    cols = rng.choice([110, 140, 170, 200]) if layout not in ("grid", "same", "spread") else rng.choice([200, 240, 280])
    if edge == "seamless":
        cols = max(step, round(cols / step) * step)
    px = W / cols
    rows = int(round(H / px)) if edge == "seamless" else int(math.ceil(H / px))
    light = (rng.uniform(-1, -0.3), rng.uniform(0.5, 1), -0.8)
    val, oid = _render(objs, cols, rows, aspect, light, ortho=layout in ("same", "grid", "spread"))
    dots = rng.random() < 0.3
    doc = Doc(W, H, bg)
    backdrop = edge != "seamless" and rng.random() < 0.22     # an op-art pattern behind, in a quiet tone of the background
    if backdrop:
        from .spectrum import _fill_rings
        from .overprint import _union, _polys, _to_path
        kind = rng.choice(["stripes", "rings", "sunburst", "chevrons", "squares", "checks"])
        R = _union(_polys(_fill_rings(rng, kind, 0, 0, W, H)))
        if R:
            doc.add("Backdrop", Shape(evenodd=True, path=_to_path(R), fill=shade(bg, 0.12) if luminance_dark(bg) else shade(bg, -0.07)))
    doc.layer("Pixels")
    nr_ = len(ramps)
    if nr_ > 1 and layout == "same":                        # colours run diagonally across the grid, along rows, or at random
        order = rng.choice(["diag", "random", "rows"])
        pick = {}
        def colour(key):
            if order == "diag":
                return (key[0] + key[1]) % nr_
            if order == "rows":
                return key[1] % nr_
            if key not in pick:
                pick[key] = rng.randrange(nr_)
            return pick[key]
        ramp_of = np.array([colour(k) for k in keys])
    else:
        pick = {}
        ramp_of = np.array([pick.setdefault(k, rng.randrange(nr_)) if nr_ > 1 else 0 for k in keys])
    for i, ramp in enumerate(ramps):
        n = len(ramp)
        mine = (val >= 0) & (ramp_of[oid] == i)
        if not mine.any():
            continue
        idx = _dither(np.where(mine, val, 0), n)
        idx = np.where(mine, np.maximum(idx, 1) if n > 2 else idx, 0)
        if dots:                                              # round halftone-style dots instead of square pixels
            for k in range(1, n):
                ys, xs = np.where(idx == k)
                for y, x in zip(ys, xs):
                    doc.add("Pixels", Shape(circle((x + 0.5) * px, (y + 0.5) * px, px * 0.46), fill=ramp[k]))
        else:
            _emit(doc, "Pixels", idx, px, ramp, skip=0)
    names = SHAPE_NAMES
    kinds = list(dict.fromkeys(o[0] for o in objs))
    what = names[kinds[0]] if len(kinds) == 1 else ", ".join(names[k] for k in kinds[:-1]) + " and " + names[kinds[-1]]
    if len(kinds) > 5:
        what = ", ".join(names[k] for k in kinds[:4]) + " and More Shapes"
    look = "Halftone Dot" if dots else "Pixel Art"
    title = (f"Retro Dithered 3D {what}, {rn} {look} Shading with Ordered Bayer Dither, Lo-Fi 90s Computer Graphics Vector Illustration")
    seamless = edge == "seamless"
    if layout == "same":
        plural = names[kinds[0]] + ("es" if names[kinds[0]].endswith(("s", "x")) else "s")
        title = (f"Grid of Dithered 3D {plural} in {rn if rn != 'Multicolor' else 'Many'} Colors, Repeated Retro {look} Shapes at the Same Angle, "
                 f"Lo-Fi Geometric Pattern Background")
    if layout == "spread":
        title = (f"Evenly Scattered Dithered 3D {what if len(kinds) < 4 else 'Shapes'}, {rn} {look} Retro Geometric Objects with Ordered Dither, "
                 f"Lo-Fi Abstract Vector Background")
    if layout == "grid":
        title = (f"Grid of Dithered 3D Shapes, Evenly Spaced {what} in {rn} {look} Style with Ordered Dither, Retro Lo-Fi Geometric Pattern Background")
    if layout == "scatter":
        title = (f"Floating Dithered 3D Shapes, {what} in {rn} {look} Style with Ordered Dither, Retro Lo-Fi Abstract Vector Background")
    if seamless:
        title = (f"Seamless Pattern of Dithered 3D {what}, {rn} {look} Retro Shapes with Ordered Bayer Dither, Lo-Fi Geometric Repeat Background")
    subj = f"Dithered 3D {names[kinds[0]]}" if len(kinds) == 1 else "Dithered 3D Shapes"
    if seamless:
        subj = "Dithered 3D Shapes Seamless Pattern"
    seal(doc, W, H)
    return doc, _info("dither_objects", subj, title, [f"Retro Dithered 3D {names[kinds[0]]}" if len(kinds) == 1 else "Retro Dithered 3D Shapes",
                                                     "Dithered 3D Shapes", "Pixel Dither 3D"],
                      "Lit 3D shapes rendered in pixels with an ordered dither in a few retro colours.",
                      ["dither", "dithered", "pixel art", "retro", "3d", "lo-fi", "bitmap", "8 bit", "vintage computer", "bayer",
                       "geometric", "90s", "y2k", "abstract", "graphic"] + (["halftone", "dots"] if dots else []),
                      [r[-2] for r in ramps[:3]], bg, element=False,
                      extra=({"repeats": (1, 1)} if seamless else {"themed": True, "noun": ""}))


# ---------------------------------------------------------------- overprint: big overlapping shapes, one ink each, inks mix where they cross
INKSETS = {
    "cmyk": ("CMYK", "multiply", ["#F6F2E9", "#FFFFFF"], ["#00AEEF", "#EC008C", "#FFE600"]),
    "riso": ("Risograph", "multiply", ["#F5EFE3", "#F2EDE4"], ["#FF48B0", "#0078BF", "#FFE800", "#00A95C", "#FF6C2F"]),
    "riso2": ("Risograph", "multiply", ["#F4EEE2"], ["#FF665E", "#3255A4", "#FFE800", "#00838A"]),
    "rgb": ("RGB", "screen", ["#08080B", "#0B0A12"], ["#FF2D3A", "#25F25A", "#2F6BFF"]),
    "rgb2": ("RGB Neon", "screen", ["#07060D"], ["#FF2BD6", "#2BF3FF", "#FFE14D"]),
}


def _hex(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255.0


PROCESS_INKS = {"#00AEEF", "#EC008C", "#FFE600", "#231F20"}


def _blend(bg, inks, combo, mode):
    """The colour where the inks in combo (a bit mask) overlap. Multiply for inks on paper, screen for light on black.
    Where exactly two RGB lights cross, the result is pulled a little toward their average: pure additive mixing reads
    as harsh blown-out slivers there. All inks on paper (CMYK, riso) mix exactly."""
    import colorsys
    used = [_hex(ink) for i, ink in enumerate(inks) if combo >> i & 1]
    c = _hex(bg)
    for ink in used:
        c = c * ink if mode == "multiply" else 1 - (1 - c) * (1 - ink)
    soft = len(used) == 2 and mode != "multiply"            # only RGB light gets the softer mix; inks on paper stay exact
    if soft:
        avg = sum(used) / 2
        c = 0.6 * c + 0.4 * avg
        h, l_, s_ = colorsys.rgb_to_hls(*np.clip(c, 0, 1))
        if mode != "multiply":
            l_ = min(l_, 0.66)                               # light mixes stay coloured, not white-hot
        else:
            l_ = max(l_, 0.22)                               # ink mixes stay rich, not mud
        s_ = max(s_, 0.7 if mode != "multiply" else 0.55)
        c = np.array(colorsys.hls_to_rgb(h, l_, s_))
    return "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in np.clip(c, 0, 1))


def dither_overprint(rng, W, H, pal=None):
    aspect = W / H
    key = rng.choice(list(INKSETS))
    name, mode, bgs, all_inks = INKSETS[key]
    n = rng.choice([2, 3, 3]) if len(all_inks) < 4 else rng.choice([2, 3, 3, 4])
    n = min(n, len(all_inks))
    inks = rng.sample(all_inks, n) if key.startswith("riso") else all_inks[:n]
    bg = rng.choice(bgs)
    same_kind = rng.random() < 0.4
    k0 = rng.choice(KINDS)
    # big, zoomed-in shapes clustered so they overlap, free to run off the page
    objs = []
    cx, cy = rng.uniform(-0.5, 0.5) * aspect, rng.uniform(-0.4, 0.4)
    base = rng.uniform(1.35, 1.85) * (min(aspect, 1.0) ** 0.5)
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + 2 * math.pi * i / n + rng.uniform(-0.3, 0.3)
        r = base * rng.uniform(0.4, 0.6) * (0.85 if n == 2 else 1.0)
        x, y = cx + math.cos(a) * r * aspect ** 0.5, cy + math.sin(a) * r
        objs.append((k0 if same_kind else rng.choice(KINDS), (x, y, rng.uniform(-0.3, 0.3)), base * rng.uniform(0.8, 1.1),
                     rng.uniform(-0.8, 0.8), rng.uniform(-1.0, 1.0)))
    cols = rng.choice([90, 110, 130, 160])
    px = W / cols
    rows = int(math.ceil(H / px))
    light = (rng.uniform(-1, -0.3), rng.uniform(0.5, 1), -0.8)
    th = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))
    idx = np.zeros((rows, cols), int)
    for i, o in enumerate(objs):
        val, _ = _render([o], cols, rows, aspect, light)
        hit = val >= 0
        if mode == "multiply":                              # ink: dense in shadow, thin in the light
            amt = np.clip(0.2 + 0.95 * (1 - val), 0, 1)
        else:                                               # light: bright where lit
            amt = np.clip(0.08 + 0.95 * val, 0, 1)
        oy, ox = (i * 3) % 8, (i * 5) % 8                   # each plate screened at its own offset, like separate passes
        t = th[oy:oy + rows, ox:ox + cols]
        idx |= ((hit & (amt > t)).astype(int) << i)
    colours = [_blend(bg, inks, c, mode) for c in range(1 << n)]
    dots = rng.random() < 0.3
    doc = Doc(W, H, bg)
    doc.layer("Pixels")
    if dots:
        for y in range(rows):
            for x in range(cols):
                if idx[y, x]:
                    doc.add("Pixels", Shape(circle((x + 0.5) * px, (y + 0.5) * px, px * 0.5), fill=colours[idx[y, x]]))
    else:
        _emit(doc, "Pixels", idx, px, colours, skip=0)
    names = SHAPE_NAMES
    kinds = list(dict.fromkeys(o[0] for o in objs))
    if len(kinds) == 1:
        what = f"{'Two' if n == 2 else 'Three' if n == 3 else 'Four'} Overlapping 3D " + names[kinds[0]] + ("es" if names[kinds[0]].endswith(("s", "x")) else "s")
    else:
        what = "Overlapping 3D " + ", ".join(names[k] for k in kinds[:-1]) + " and " + names[kinds[-1]]
    look = "Halftone Dot" if dots else "Pixel"
    title = (f"{what} Overprinted in {name} {'Light' if mode == 'screen' else 'Inks'}, {look} Dither with Mixed Colors Where Shapes Overlap, "
             f"Retro Abstract Art Background")
    seal(doc, W, H)
    return doc, _info("dither_overprint", "Overprinted Dithered 3D Shapes", title,
                      [f"{name} Overprint 3D Shapes", "Overlapping Dithered Shapes", "Dither Overprint Art"],
                      f"A few big lit 3D shapes, each dithered in one {name} {'light' if mode == 'screen' else 'ink'}, mixing where they overlap.",
                      ["dither", "dithered", "overprint", "overlap", "pixel art", "retro", "3d", "abstract", "lo-fi", "bayer", "geometric",
                       "print", "colorful", "art"] + (["cmyk", "process color"] if key == "cmyk" else ["risograph", "riso", "print"] if mode == "multiply"
                                                     else ["rgb", "additive", "light", "neon"]) + (["halftone", "dots"] if dots else []),
                      inks[:3], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- wireframes
NEON = [("#05030D", ["#FF2BD6", "#2BF3FF"]), ("#020807", ["#39FF88"]), ("#0B0618", ["#FFB000", "#FF4D6D"]), ("#00040F", ["#4DA3FF", "#B388FF"]),
        ("#F3F0E8", ["#1B1B1F"])]


def _proj(p, W, H, f, cx, cy):
    x, y, z = p
    z = z + 5.0
    return (cx + x * f / z, cy - y * f / z)


def _wire_mesh(kind, rng):
    """Lines (lists of 3D points) for a wireframe shape about the origin."""
    lines = []
    if kind == "torus":
        R, r = 1.2, 0.45
        for i in range(28):
            u = math.tau * i / 28
            lines.append([((R + r * math.cos(v)) * math.cos(u), r * math.sin(v), (R + r * math.cos(v)) * math.sin(u)) for v in
                          [math.tau * k / 24 for k in range(25)]])
        for k in range(12):
            v = math.tau * k / 12
            lines.append([((R + r * math.cos(v)) * math.cos(u), r * math.sin(v), (R + r * math.cos(v)) * math.sin(u)) for u in
                          [math.tau * i / 48 for i in range(49)]])
    elif kind == "globe":
        for k in range(1, 12):
            lat = -math.pi / 2 + math.pi * k / 12
            lines.append([(1.4 * math.cos(lat) * math.cos(u), 1.4 * math.sin(lat), 1.4 * math.cos(lat) * math.sin(u)) for u in
                          [math.tau * i / 48 for i in range(49)]])
        for i in range(16):
            u = math.tau * i / 16
            lines.append([(1.4 * math.cos(lat) * math.cos(u), 1.4 * math.sin(lat), 1.4 * math.cos(lat) * math.sin(u)) for lat in
                          [-math.pi / 2 + math.pi * k / 24 for k in range(25)]])
    elif kind == "cube":
        c = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for a in c:
            for b in c:
                if a < b and sum(abs(p - q) for p, q in zip(a, b)) == 2:
                    lines.append([a, b])
        for t in (-0.5, 0.0, 0.5):
            for axis in range(3):
                for s_ in (-1, 1):
                    pts = []
                    for u in (-1, 1):
                        p = [0, 0, 0]
                        p[axis] = s_
                        p[(axis + 1) % 3] = t
                        p[(axis + 2) % 3] = u
                        pts.append(tuple(p))
                    lines.append(pts)
    else:  # terrain
        n = 22
        hgt = [[0.0] * n for _ in range(n)]
        ph = [rng.uniform(0, 6) for _ in range(4)]
        for i in range(n):
            for j in range(n):
                x, z = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1
                hgt[i][j] = 0.35 * (math.sin(x * 3 + ph[0]) * math.cos(z * 2.4 + ph[1]) + 0.5 * math.sin(x * 6 + ph[2]) * math.sin(z * 5 + ph[3])) * \
                    (0.4 + abs(x))
        for i in range(n):
            lines.append([((i / (n - 1) * 2 - 1) * 2.2, hgt[i][j] - 0.6, (j / (n - 1) * 2 - 1) * 2.2) for j in range(n)])
            lines.append([((j / (n - 1) * 2 - 1) * 2.2, hgt[j][i] - 0.6, (i / (n - 1) * 2 - 1) * 2.2) for j in range(n)])
    return lines


def wireframe_3d(rng, W, H, pal=None):
    bg, cols = rng.choice(NEON)
    doc = Doc(W, H, bg)
    for name in ("Glow", "Lines"):
        doc.layer(name)
    kind = rng.choice(["torus", "globe", "cube", "terrain"])
    ax, ay = (rng.uniform(0.3, 0.7), rng.uniform(-0.6, 0.6)) if kind != "terrain" else (rng.uniform(0.25, 0.45), rng.uniform(-0.4, 0.4))
    f = min(W, H) * {"terrain": 1.45, "cube": 1.05}.get(kind, 1.55)
    cx, cy = W / 2, H / 2 if kind != "terrain" else H * 0.55
    lw = min(W, H) * 0.0028
    light_bg = bg == "#F3F0E8"
    for li, line in enumerate(_wire_mesh(kind, rng)):
        pts3 = [_rot(p, ax, ay) for p in line]
        pts = [_proj(p, W, H, f, cx, cy) for p in pts3]
        depth = sum(p[2] for p in pts3) / len(pts3)
        c = cols[li % len(cols)] if len(cols) > 1 and kind != "terrain" else cols[0]
        if kind == "terrain" and len(cols) > 1:
            c = mix(cols[0], cols[1], min(1, max(0, (depth + 2) / 4)))
        fade = min(0.7, max(0.0, (depth + 1.5) / 4)) if not light_bg else 0.0
        col = mix(c, bg, fade)
        if not light_bg:
            doc.add("Glow", Shape(polygon(pts, closed=False), stroke=mix(col, bg, 0.75), width=lw * 4, cap="round", join="round"))
        doc.add("Lines", Shape(polygon(pts, closed=False), stroke=col, width=lw, cap="round", join="round"))
    if not light_bg and rng.random() < 0.6:
        for _ in range(60):
            doc.add("Glow", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), lw * rng.uniform(0.6, 1.6)), fill=mix(cols[0], bg, 0.5)))
    names = {"torus": "Torus", "globe": "Sphere Globe", "cube": "Cube", "terrain": "Terrain Landscape"}
    title = (f"Retro Wireframe 3D {names[kind]}, 80s Vector Computer Graphics with Neon Glowing Lines, Synthwave Sci-Fi Abstract Background"
             if not light_bg else f"Wireframe 3D {names[kind]}, Black Line Art Mesh, Technical Retro Computer Graphics Vector Illustration")
    return doc, _info("wireframe_3d", f"Retro Wireframe {names[kind]}", title, [f"Retro Wireframe {names[kind]}", "3D Wireframe Mesh",
                                                                               "Neon Wireframe"],
                      f"A 3D wireframe {names[kind].lower()} in glowing neon lines.",
                      ["wireframe", "3d", "mesh", "retro", "80s", "neon", "synthwave", "vector graphics", "grid", "sci-fi", "geometry",
                       "abstract", "computer graphics", "glow", "background"], cols + [bg], bg, element=False)


# ---------------------------------------------------------------- 90s clip-art primitives
PASTEL3D = [("#FFD6E8", ["#FF5FA2", "#5FD3FF", "#FFD24D", "#8C7CFF", "#4DDBA0"]), ("#F2EFE9", ["#E85D3F", "#2E86AB", "#F6AE2D", "#33673B", "#86626E"]),
            ("#1B1036", ["#FF5FA2", "#5FD3FF", "#FFD24D", "#B388FF", "#4DDBA0"]), ("#E8F4F8", ["#0081A7", "#F07167", "#FED9B7", "#00AFB9", "#7B2CBF"])]


def _steps(base, n=6):
    return [mix(shade(base, -0.45), mix(base, "#FFFFFF", 0.65), k / (n - 1)) for k in range(n)]


def _p_sphere(doc, cx, cy, r, col):
    st = _steps(col)
    for k, c in enumerate(st):                                    # each step a smaller disc pulled towards the highlight
        t = k / (len(st) - 1)
        doc.add("Shapes", Shape(circle(cx - r * 0.35 * t, cy - r * 0.38 * t, r * (1 - 0.82 * t)), fill=c))
    doc.add("Shapes", Shape(circle(cx - r * 0.38, cy - r * 0.42, r * 0.1), fill="#FFFFFF"))


def _p_cylinder(doc, cx, cy, r, h, col):
    st = _steps(col, 7)
    from .clipshape import clip
    body = polygon([(cx - r, cy - h / 2)] + [(cx + math.cos(a) * r, cy + h / 2 + math.sin(a) * r * 0.3) for a in [math.pi - math.pi * i / 24 for i in range(25)]]
                   + [(cx + r, cy - h / 2)])
    bands = []
    order = [3, 4, 5, 6, 5, 4, 3, 2, 1, 0]
    for k, si in enumerate(order):                                # vertical bands, lit from the left
        x0 = cx - r + 2 * r * k / len(order)
        bands.append(Shape(rect(x0, cy - h, 2 * r / len(order) + 1, h * 2 + r), fill=st[si]))
    for sh in clip(bands, body):
        doc.add("Shapes", sh)
    doc.add("Shapes", Shape(ellipse(cx, cy - h / 2, r, r * 0.3), fill=st[5]))
    doc.add("Shapes", Shape(ellipse(cx - r * 0.1, cy - h / 2, r * 0.7, r * 0.18), fill=st[6]))


def _p_cone(doc, cx, cy, r, h, col):
    st = _steps(col, 7)
    from .clipshape import clip
    body = polygon([(cx, cy - h / 2)] + [(cx + math.cos(a) * r, cy + h / 2 + math.sin(a) * r * 0.3) for a in [-0.15 + (math.pi + 0.3) * i / 24 for i in range(25)]][::-1])
    bands = []
    order = [3, 4, 5, 6, 5, 4, 3, 2, 1, 0]
    for k, si in enumerate(order):
        a0 = cx - r + 2 * r * k / len(order)
        a1 = a0 + 2 * r / len(order)
        bands.append(Shape(polygon([(cx, cy - h / 2), (a0, cy + h / 2 + r), (a1 + 1, cy + h / 2 + r)]), fill=st[si]))
    for sh in clip(bands, body):
        doc.add("Shapes", sh)


def _p_ring(doc, cx, cy, r, col):
    st = _steps(col, 6)
    from .games import _difference
    for k, c in enumerate(st):
        t = k / (len(st) - 1)
        rr = r * (1 - 0.06 * t)
        ring = _difference(ellipse(cx - r * 0.04 * t, cy - r * 0.05 * t, rr, rr * 0.55), [ellipse(cx + r * 0.03 * t, cy + r * 0.02 * t, r * (0.58 + 0.08 * t), r * (0.3 + 0.04 * t))])
        doc.add("Shapes", Shape(ring, fill=c, evenodd=True))


def retro_primitives(rng, W, H, pal=None):
    bg, cols = rng.choice(PASTEL3D)
    doc = Doc(W, H, bg)
    for name in ("Grid", "Shadows", "Shapes"):
        doc.layer(name)
    s = min(W, H)
    if rng.random() < 0.6:                                        # a 90s perspective floor grid
        hz = H * 0.55
        gc = mix(cols[0], bg, 0.55)
        for k in range(-12, 13):
            doc.add("Grid", Shape(polygon([(W / 2 + k * W * 0.02, hz), (W / 2 + k * W * 0.18, H)], closed=False), stroke=gc, width=s * 0.003))
        for k in range(1, 12):
            y = hz + (H - hz) * (k / 11) ** 2
            doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=gc, width=s * 0.003))
    kinds = ["sphere", "cylinder", "cone", "ring", "sphere"]
    rng.shuffle(kinds)
    slots = [(0.18, 0.62), (0.38, 0.38), (0.55, 0.68), (0.74, 0.4), (0.88, 0.7)] if W >= H else [(0.3, 0.2), (0.7, 0.3), (0.35, 0.52), (0.68, 0.66), (0.4, 0.84)]
    for i, (k, (fx, fy)) in enumerate(zip(kinds, slots)):
        cx, cy = W * fx, H * fy
        col = cols[i % len(cols)]
        r = s * rng.uniform(0.09, 0.13)
        doc.add("Shadows", Shape(ellipse(cx + r * 0.3, cy + r * 1.15, r * 0.95, r * 0.22), fill=mix(bg, "#000000", 0.18)))
        if k == "sphere":
            _p_sphere(doc, cx, cy, r, col)
        elif k == "cylinder":
            _p_cylinder(doc, cx, cy, r * 0.75, r * 1.6, col)
        elif k == "cone":
            _p_cone(doc, cx, cy, r * 0.8, r * 1.9, col)
        else:
            _p_ring(doc, cx, cy, r * 1.2, col)
    title = ("Retro 3D Geometric Primitives, Spheres, Cylinder, Cone and Ring with Stepped 90s Shading on a Perspective Grid, Y2K Abstract "
             "Vector Composition")
    return doc, _info("retro_primitives", "Retro 3D Primitives", title, ["Retro 3D Primitives", "90s 3D Shapes", "Retro 3D Geometric Shapes"],
                      "Spheres, a cylinder, a cone and a ring with stepped 90s shading on a perspective grid.",
                      ["retro", "3d", "90s", "y2k", "geometric", "sphere", "cylinder", "cone", "torus", "shapes", "grid", "memphis", "abstract",
                       "composition", "vector"], cols[:3], bg, element=False)


STYLES = {"dither_objects": "Dithered 3D objects", "dither_overprint": "Dithered overprint (CMYK / RGB)", "wireframe_3d": "Retro wireframe 3D",
          "retro_primitives": "90s 3D primitives (stepped shading)"}
GENERATORS = {k: globals()[k] for k in STYLES}

from . import overprint as _overprint  # noqa: E402  (overprint uses helpers from this module)
STYLES.update(_overprint.STYLES)
GENERATORS.update(_overprint.GENERATORS)
from . import spectrum as _spectrum  # noqa: E402
STYLES.update(_spectrum.STYLES)
GENERATORS.update(_spectrum.GENERATORS)
from . import opart as _opart  # noqa: E402
STYLES.update(_opart.STYLES)
GENERATORS.update(_opart.GENERATORS)
from . import pipes as _pipes  # noqa: E402
STYLES.update(_pipes.STYLES)
GENERATORS.update(_pipes.GENERATORS)
from . import opiso2 as _opiso2  # noqa: E402
STYLES.update(_opiso2.STYLES)
GENERATORS.update(_opiso2.GENERATORS)
from . import refstyles as _refstyles  # noqa: E402
STYLES.update(_refstyles.STYLES)
GENERATORS.update(_refstyles.GENERATORS)
from . import opclassic as _opclassic  # noqa: E402
STYLES.update(_opclassic.STYLES)
GENERATORS.update(_opclassic.GENERATORS)
from . import posterart as _posterart  # noqa: E402
STYLES.update(_posterart.STYLES)
GENERATORS.update(_posterart.GENERATORS)
from . import isoprint as _isoprint  # noqa: E402
STYLES.update(_isoprint.STYLES)
GENERATORS.update(_isoprint.GENERATORS)
from . import colorabstract as _colorabstract  # noqa: E402
STYLES.update(_colorabstract.STYLES)
GENERATORS.update(_colorabstract.GENERATORS)
from . import canvasop as _canvasop  # noqa: E402
STYLES.update(_canvasop.STYLES)
GENERATORS.update(_canvasop.GENERATORS)
from . import opart3 as _opart3  # noqa: E402
STYLES.update(_opart3.STYLES)
GENERATORS.update(_opart3.GENERATORS)
from . import pantone2 as _pantone2  # noqa: E402
STYLES.update(_pantone2.STYLES)
GENERATORS.update(_pantone2.GENERATORS)
from . import pantone3 as _pantone3  # noqa: E402
STYLES.update(_pantone3.STYLES)
GENERATORS.update(_pantone3.GENERATORS)
from . import geoart as _geoart  # noqa: E402
STYLES.update(_geoart.STYLES)
GENERATORS.update(_geoart.GENERATORS)
from . import geoart2 as _geoart2  # noqa: E402
STYLES.update(_geoart2.STYLES)
GENERATORS.update(_geoart2.GENERATORS)
from . import geoart3 as _geoart3  # noqa: E402
STYLES.update(_geoart3.STYLES)
GENERATORS.update(_geoart3.GENERATORS)
from . import geoart4 as _geoart4  # noqa: E402
STYLES.update(_geoart4.STYLES)
GENERATORS.update(_geoart4.GENERATORS)
from . import geoart5 as _geoart5  # noqa: E402
STYLES.update(_geoart5.STYLES)
GENERATORS.update(_geoart5.GENERATORS)
from . import geoart6 as _geoart6  # noqa: E402
STYLES.update(_geoart6.STYLES)
GENERATORS.update(_geoart6.GENERATORS)
from . import geoart7 as _geoart7  # noqa: E402
STYLES.update(_geoart7.STYLES)
GENERATORS.update(_geoart7.GENERATORS)
from . import geoart8 as _geoart8  # noqa: E402
STYLES.update(_geoart8.STYLES)
GENERATORS.update(_geoart8.GENERATORS)
from . import geoart9 as _geoart9  # noqa: E402
STYLES.update(_geoart9.STYLES)
GENERATORS.update(_geoart9.GENERATORS)
from . import geoart10 as _geoart10  # noqa: E402
STYLES.update(_geoart10.STYLES)
GENERATORS.update(_geoart10.GENERATORS)
from . import geoart11 as _geoart11  # noqa: E402
STYLES.update(_geoart11.STYLES)
GENERATORS.update(_geoart11.GENERATORS)
from . import geoart12 as _geoart12  # noqa: E402
STYLES.update(_geoart12.STYLES)
GENERATORS.update(_geoart12.GENERATORS)
from . import geoart13 as _geoart13  # noqa: E402
STYLES.update(_geoart13.STYLES)
GENERATORS.update(_geoart13.GENERATORS)
from . import geoart14 as _geoart14  # noqa: E402
STYLES.update(_geoart14.STYLES)
GENERATORS.update(_geoart14.GENERATORS)
from . import geoart15 as _geoart15  # noqa: E402
STYLES.update(_geoart15.STYLES)
GENERATORS.update(_geoart15.GENERATORS)
from . import geoart16 as _geoart16  # noqa: E402
STYLES.update(_geoart16.STYLES)
GENERATORS.update(_geoart16.GENERATORS)
from . import geoart17 as _geoart17  # noqa: E402
STYLES.update(_geoart17.STYLES)
GENERATORS.update(_geoart17.GENERATORS)
from . import geoart18 as _geoart18  # noqa: E402
STYLES.update(_geoart18.STYLES)
GENERATORS.update(_geoart18.GENERATORS)
from . import geoart19 as _geoart19  # noqa: E402
STYLES.update(_geoart19.STYLES)
GENERATORS.update(_geoart19.GENERATORS)
from . import geoart20 as _geoart20  # noqa: E402
STYLES.update(_geoart20.STYLES)
GENERATORS.update(_geoart20.GENERATORS)
from . import geoart21 as _geoart21  # noqa: E402
STYLES.update(_geoart21.STYLES)
GENERATORS.update(_geoart21.GENERATORS)
from . import geoart22 as _geoart22  # noqa: E402
STYLES.update(_geoart22.STYLES)
GENERATORS.update(_geoart22.GENERATORS)
from . import geoart23 as _geoart23  # noqa: E402
STYLES.update(_geoart23.STYLES)
GENERATORS.update(_geoart23.GENERATORS)
from . import geoart24 as _geoart24  # noqa: E402
STYLES.update(_geoart24.STYLES)
GENERATORS.update(_geoart24.GENERATORS)
from . import geoart25 as _geoart25  # noqa: E402
STYLES.update(_geoart25.STYLES)
GENERATORS.update(_geoart25.GENERATORS)
from . import geoart26 as _geoart26  # noqa: E402
STYLES.update(_geoart26.STYLES)
GENERATORS.update(_geoart26.GENERATORS)
from . import geoart27 as _geoart27  # noqa: E402
STYLES.update(_geoart27.STYLES)
GENERATORS.update(_geoart27.GENERATORS)
from . import geoart28 as _geoart28  # noqa: E402
STYLES.update(_geoart28.STYLES)
GENERATORS.update(_geoart28.GENERATORS)
from . import geoart29 as _geoart29  # noqa: E402
STYLES.update(_geoart29.STYLES)
GENERATORS.update(_geoart29.GENERATORS)
from . import geoart30 as _geoart30  # noqa: E402
STYLES.update(_geoart30.STYLES)
GENERATORS.update(_geoart30.GENERATORS)
from . import geoart31 as _geoart31  # noqa: E402
STYLES.update(_geoart31.STYLES)
GENERATORS.update(_geoart31.GENERATORS)
from . import geoart32 as _geoart32  # noqa: E402
STYLES.update(_geoart32.STYLES)
GENERATORS.update(_geoart32.GENERATORS)
from . import geoart33 as _geoart33  # noqa: E402
STYLES.update(_geoart33.STYLES)
GENERATORS.update(_geoart33.GENERATORS)
from . import geoart34 as _geoart34  # noqa: E402
STYLES.update(_geoart34.STYLES)
GENERATORS.update(_geoart34.GENERATORS)
from . import geoart35 as _geoart35  # noqa: E402
STYLES.update(_geoart35.STYLES)
GENERATORS.update(_geoart35.GENERATORS)
from . import geoart36 as _geoart36  # noqa: E402
STYLES.update(_geoart36.STYLES)
GENERATORS.update(_geoart36.GENERATORS)
from . import geoart37 as _geoart37  # noqa: E402
STYLES.update(_geoart37.STYLES)
GENERATORS.update(_geoart37.GENERATORS)
from . import geoart38 as _geoart38  # noqa: E402
STYLES.update(_geoart38.STYLES)
GENERATORS.update(_geoart38.GENERATORS)
from . import geoart39 as _geoart39  # noqa: E402
STYLES.update(_geoart39.STYLES)
GENERATORS.update(_geoart39.GENERATORS)
from . import geoart40 as _geoart40  # noqa: E402
STYLES.update(_geoart40.STYLES)
GENERATORS.update(_geoart40.GENERATORS)
from . import geoart41 as _geoart41  # noqa: E402
STYLES.update(_geoart41.STYLES)
GENERATORS.update(_geoart41.GENERATORS)
from . import geoart42 as _geoart42  # noqa: E402
STYLES.update(_geoart42.STYLES)
GENERATORS.update(_geoart42.GENERATORS)
from . import geoart43 as _geoart43  # noqa: E402
STYLES.update(_geoart43.STYLES)
GENERATORS.update(_geoart43.GENERATORS)
from . import geoart44 as _geoart44  # noqa: E402
STYLES.update(_geoart44.STYLES)
GENERATORS.update(_geoart44.GENERATORS)
from . import geoart45 as _geoart45  # noqa: E402
STYLES.update(_geoart45.STYLES)
GENERATORS.update(_geoart45.GENERATORS)
from . import geoart46 as _geoart46  # noqa: E402
STYLES.update(_geoart46.STYLES)
GENERATORS.update(_geoart46.GENERATORS)
from . import geoart48 as _geoart48  # noqa: E402
STYLES.update(_geoart48.STYLES)
GENERATORS.update(_geoart48.GENERATORS)
from . import geoart49 as _geoart49  # noqa: E402
STYLES.update(_geoart49.STYLES)
GENERATORS.update(_geoart49.GENERATORS)
from . import geoart50 as _geoart50  # noqa: E402
STYLES.update(_geoart50.STYLES)
GENERATORS.update(_geoart50.GENERATORS)
from . import geoart51 as _geoart51  # noqa: E402
STYLES.update(_geoart51.STYLES)
GENERATORS.update(_geoart51.GENERATORS)
from . import geoart52 as _geoart52  # noqa: E402
STYLES.update(_geoart52.STYLES)
GENERATORS.update(_geoart52.GENERATORS)
from . import geoart53 as _geoart53  # noqa: E402
STYLES.update(_geoart53.STYLES)
GENERATORS.update(_geoart53.GENERATORS)
from . import geoart55 as _geoart55  # noqa: E402
STYLES.update(_geoart55.STYLES)
GENERATORS.update(_geoart55.GENERATORS)
from . import geoart56 as _geoart56  # noqa: E402
STYLES.update(_geoart56.STYLES)
GENERATORS.update(_geoart56.GENERATORS)
from . import geoart57 as _geoart57  # noqa: E402
STYLES.update(_geoart57.STYLES)
GENERATORS.update(_geoart57.GENERATORS)
from . import geoart58 as _geoart58  # noqa: E402
STYLES.update(_geoart58.STYLES)
GENERATORS.update(_geoart58.GENERATORS)
from . import geoart59 as _geoart59  # noqa: E402
STYLES.update(_geoart59.STYLES)
GENERATORS.update(_geoart59.GENERATORS)
from . import geoart60 as _geoart60  # noqa: E402
STYLES.update(_geoart60.STYLES)
GENERATORS.update(_geoart60.GENERATORS)
from . import geoart61 as _g61  # noqa: E402
STYLES.update(_g61.STYLES)
GENERATORS.update(_g61.GENERATORS)
from . import geoart62 as _g62  # noqa: E402
STYLES.update(_g62.STYLES)
GENERATORS.update(_g62.GENERATORS)
from . import geoart63 as _g63  # noqa: E402
STYLES.update(_g63.STYLES)
GENERATORS.update(_g63.GENERATORS)
from . import geoart64 as _g64  # noqa: E402
STYLES.update(_g64.STYLES)
GENERATORS.update(_g64.GENERATORS)
from . import retro_os6 as _ros6  # noqa: E402  figures that leave copies, type that melts
STYLES.update(_ros6.STYLES)
GENERATORS.update(_ros6.GENERATORS)
from . import geoart65 as _g65  # noqa: E402  blobs that melt together and let go
STYLES.update(_g65.STYLES)
GENERATORS.update(_g65.GENERATORS)
from . import geoart66 as _g66  # noqa: E402  lava in letters, glass and tanks
STYLES.update(_g66.STYLES)
GENERATORS.update(_g66.GENERATORS)
from . import geoart67 as _g67  # noqa: E402  moving colour
STYLES.update(_g67.STYLES)
GENERATORS.update(_g67.GENERATORS)
from . import geoart68 as _g68  # noqa: E402  prisms, cuts and words
STYLES.update(_g68.STYLES)
GENERATORS.update(_g68.GENERATORS)
from . import geoart69 as _g69  # noqa: E402  soft light, foil and streaks
STYLES.update(_g69.STYLES)
GENERATORS.update(_g69.GENERATORS)
from . import geoart70 as _g70  # noqa: E402  liquid figures
STYLES.update(_g70.STYLES)
GENERATORS.update(_g70.GENERATORS)
from . import geoart71 as _g71  # noqa: E402  two looks in one
STYLES.update(_g71.STYLES)
GENERATORS.update(_g71.GENERATORS)
from . import geoart72 as _g72  # noqa: E402  type in space, stickers
STYLES.update(_g72.STYLES)
GENERATORS.update(_g72.GENERATORS)
from . import geoart73 as _g73  # noqa: E402  lava in posters, stripes, tiles, windows, balls
STYLES.update(_g73.STYLES)
GENERATORS.update(_g73.GENERATORS)
from . import geoart74 as _g74  # noqa: E402  scribble heads, light in slots
STYLES.update(_g74.STYLES)
GENERATORS.update(_g74.GENERATORS)
from . import geoart75 as _g75  # noqa: E402  neon lamps, small signs, height lines, hatching, points
STYLES.update(_g75.STYLES)
GENERATORS.update(_g75.GENERATORS)
from . import geoart76 as _g76  # noqa: E402  still shapes that seem to move
STYLES.update(_g76.STYLES)
GENERATORS.update(_g76.GENERATORS)
from . import geoart77 as _g77  # noqa: E402  more tricks, figures of signs, a hatched town, words of light
STYLES.update(_g77.STYLES)
GENERATORS.update(_g77.GENERATORS)
from . import geoart78 as _g78  # noqa: E402  rainbows that seem to move
STYLES.update(_g78.STYLES)
GENERATORS.update(_g78.GENERATORS)
from . import geoart79 as _g79  # noqa: E402  melting faces, windows, a town
STYLES.update(_g79.STYLES)
GENERATORS.update(_g79.GENERATORS)
from . import geoart80 as _g80  # noqa: E402  bodies the wind takes apart
STYLES.update(_g80.STYLES)
GENERATORS.update(_g80.GENERATORS)
from . import geoart81 as _g81  # noqa: E402  whirlpools of dots
STYLES.update(_g81.STYLES)
GENERATORS.update(_g81.GENERATORS)
from . import geoart82 as _g82  # noqa: E402  bodies of light
STYLES.update(_g82.STYLES)
GENERATORS.update(_g82.GENERATORS)
from . import geoart83 as _g83  # noqa: E402  drawn with patterns
STYLES.update(_g83.STYLES)
GENERATORS.update(_g83.GENERATORS)
from . import geoart84 as _g84  # noqa: E402  melting mushrooms
STYLES.update(_g84.STYLES)
GENERATORS.update(_g84.GENERATORS)
from . import geoart85 as _g85  # noqa: E402  rings of silk
STYLES.update(_g85.STYLES)
GENERATORS.update(_g85.GENERATORS)
from . import geoart88 as _g88  # noqa: E402  more lava in lines
STYLES.update(_g88.STYLES)
GENERATORS.update(_g88.GENERATORS)
from . import geoart89 as _g89  # noqa: E402  glass balls and illusions
STYLES.update(_g89.STYLES)
GENERATORS.update(_g89.GENERATORS)
from . import geoart91 as _g91  # noqa: E402  dry brush behind ribbed glass
STYLES.update(_g91.STYLES)
GENERATORS.update(_g91.GENERATORS)
from . import geoart93 as _g93  # noqa: E402  a rainbow in whirling water
STYLES.update(_g93.STYLES)
GENERATORS.update(_g93.GENERATORS)
from . import geoart96 as _g96  # noqa: E402  our own pictures in drifting inks
STYLES.update(_g96.STYLES)
GENERATORS.update(_g96.GENERATORS)
from . import geoart97 as _g97  # noqa: E402  glass balls in worlds that move
STYLES.update(_g97.STYLES)
GENERATORS.update(_g97.GENERATORS)
from . import geoart99 as _g99  # noqa: E402  dithered eyeballs
STYLES.update(_g99.SWARM)
GENERATORS.update(_g99.SWARMS)
from . import geoart101 as _g101  # noqa: E402  clay creatures
STYLES.update(_g101.STYLES)
GENERATORS.update(_g101.GENERATORS)
from . import geoart102 as _g102  # noqa: E402  blobs in space, the camera going round
STYLES.update(_g102.STYLES)
GENERATORS.update(_g102.GENERATORS)
from . import geoart103 as _g103  # noqa: E402  flowers within flowers
STYLES.update(_g103.STYLES)
GENERATORS.update(_g103.GENERATORS)
from . import geoart105 as _g105  # noqa: E402  dream hills
STYLES.update(_g105.STYLES)
GENERATORS.update(_g105.GENERATORS)
from . import geoart106 as _g106  # noqa: E402  a tunnel that bends
STYLES.update(_g106.STYLES)
GENERATORS.update(_g106.GENERATORS)
from . import geoart107 as _g107  # noqa: E402  the classic lava lamp
STYLES.update(_g107.STYLES)
GENERATORS.update(_g107.GENERATORS)
from . import geoart108 as _g108  # noqa: E402  a flight into a fractal
STYLES.update(_g108.STYLES)
GENERATORS.update(_g108.GENERATORS)
from . import fractals as _fractals  # noqa: E402  fractals that change their shape, trees
STYLES.update(_fractals.STYLES)
GENERATORS.update(_fractals.GENERATORS)
from . import geoart109 as _g109  # noqa: E402  blobs that roll like a barrel
STYLES.update(_g109.STYLES)
GENERATORS.update(_g109.GENERATORS)
from . import radiant as _radiant  # noqa: E402  petals, poles, halos and dials
STYLES.update(_radiant.STYLES)
GENERATORS.update(_radiant.GENERATORS)
from . import bricks as _bricks  # noqa: E402  toy bricks with studs
STYLES.update(_bricks.STYLES)
GENERATORS.update(_bricks.GENERATORS)
from . import bricks2 as _bricks2  # noqa: E402  more toy bricks
STYLES.update(_bricks2.STYLES)
GENERATORS.update(_bricks2.GENERATORS)
from . import radiant2 as _radiant2  # noqa: E402  halos, stars, prisms, rods, wings
STYLES.update(_radiant2.STYLES)
GENERATORS.update(_radiant2.GENERATORS)
from . import radiant3 as _radiant3  # noqa: E402  halos, stars, bursts, fans and whirls, many to a page
STYLES.update(_radiant3.STYLES)
GENERATORS.update(_radiant3.GENERATORS)
from . import bricks3 as _bricks3  # noqa: E402  a brick build of the user's own
STYLES.update(_bricks3.STYLES)
GENERATORS.update(_bricks3.GENERATORS)
from . import trippy as _trippy  # noqa: E402  psychedelic bands, eyes, blots and rays
STYLES.update(_trippy.STYLES)
GENERATORS.update(_trippy.GENERATORS)
from . import bricks4 as _bricks4  # noqa: E402  more things of toy bricks, signs, charts, letters, a map
STYLES.update(_bricks4.STYLES)
GENERATORS.update(_bricks4.GENERATORS)
from . import brickfree as _brickfree  # noqa: E402  toy brick models after free voxel models of other makers
STYLES.update(_brickfree.STYLES)
GENERATORS.update(_brickfree.GENERATORS)
from . import bricks5 as _bricks5  # noqa: E402  toy bricks as clay animation: blobs, a lava lamp, creatures
STYLES.update(_bricks5.STYLES)
GENERATORS.update(_bricks5.GENERATORS)
from . import bricks6 as _bricks6  # noqa: E402  brick planets and letters afloat in space
STYLES.update(_bricks6.STYLES)
GENERATORS.update(_bricks6.GENERATORS)
from . import bricks7 as _bricks7  # noqa: E402  letters of bricks, with all that the logos can have
STYLES.update(_bricks7.STYLES)
GENERATORS.update(_bricks7.GENERATORS)
from . import bricks9 as _bricks9  # noqa: E402  a word that rises out of a field of bricks
STYLES.update(_bricks9.STYLES)
GENERATORS.update(_bricks9.GENERATORS)
from . import bricks10 as _bricks10  # noqa: E402  words in orbit, islands, echoes, bursts, towns
STYLES.update(_bricks10.STYLES)
GENERATORS.update(_bricks10.GENERATORS)
from . import bricks11 as _bricks11  # noqa: E402  a train, the sea, rows; beads, pegs, balls and cubes
STYLES.update(_bricks11.STYLES)
GENERATORS.update(_bricks11.GENERATORS)
from . import bricks12 as _bricks12  # noqa: E402  balloons, a cake, flowers, a parade; plush, sweets, dominoes
STYLES.update(_bricks12.STYLES)
GENERATORS.update(_bricks12.GENERATORS)
from . import bricks13 as _bricks13  # noqa: E402  shapes afloat, turned plates, gears, layers, tiles
STYLES.update(_bricks13.STYLES)
GENERATORS.update(_bricks13.GENERATORS)
from . import bricks14 as _bricks14  # noqa: E402  snakes, a maze, streets, an island, fireworks, flowers, food
STYLES.update(_bricks14.STYLES)
GENERATORS.update(_bricks14.GENERATORS)
from . import bricks15 as _bricks15  # noqa: E402  stacks, a wall, a ship, a castle, a volcano, a rocket, a fair
STYLES.update(_bricks15.STYLES)
GENERATORS.update(_bricks15.GENERATORS)
from . import bricks16 as _bricks16  # noqa: E402  patterns, a fractal, clay animation
STYLES.update(_bricks16.STYLES)
GENERATORS.update(_bricks16.GENERATORS)
from . import bricks17 as _bricks17  # noqa: E402  a tunnel, rings, a vortex, a beat, a board that flips, stairs
STYLES.update(_bricks17.STYLES)
GENERATORS.update(_bricks17.GENERATORS)
from . import handart as _hand3d  # noqa: E402  the reference hand
STYLES["hand_dither"] = _hand3d.STYLES["hand_dither"]
GENERATORS["hand_dither"] = _hand3d.hand_dither
