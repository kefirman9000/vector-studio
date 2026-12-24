"""Isometric pixel art worlds, every pixel cast from solids (own designs):
  pixel_town     - streets of shops and houses with cars, parks, cafes and people everywhere
  pixel_night    - the same town after dark: lit windows, neon signs, pools of lamplight
  pixel_room     - one room full of life: lobby, disco, cafe, arcade, library, gym and more
  pixel_hotel    - a whole floor of rooms side by side, right to the edges of the page
  pixel_invasion - saucers over the town, beams, and visitors on the pavement
  pixel_folk     - a sheet of little characters
  pixel_things   - a sheet of furniture, plants, cars and street things"""
import math

import numpy as np

from . import pixkit as K
from . import pixrooms as R_
from .core import Doc, Shape, rect
from .geoart import _out
from .pix import T, Pix, mixc, shade

P_ = 13                                                                       # tiles from street to street: 3 of road, 10 of block


def _doc(W, H, bg):
    doc = Doc(W, H, bg)
    doc.layer("Art")
    if bg:
        doc.add("Art", Shape(rect(0, 0, W, H), fill=bg))
    return doc


def _page(W, H, short):
    """Pixel sizes: (cell, across, down)."""
    cell = min(W, H) / short
    return cell, int(math.ceil(W / cell - 1e-6)), int(math.ceil(H / cell - 1e-6))


#         road, line, pavement, grass, night, name
THEMES = {"day": ("#6E7488", "#F6F2E0", "#D8D2C4", "#6CC24A", None), "summer": ("#7A7A90", "#FFFFFF", "#F0DEC0", "#8ACB3E", None), "autumn": ("#6A6672", "#F6E6C0", "#D8C4A8", "#B8B048", None),
          "snow": ("#A8B4CC", "#FFFFFF", "#E8F0FC", "#F4F8FF", None), "candy": ("#B08AD8", "#FFF2FA", "#FFD8E8", "#8AE0B8", None), "night": ("#5A607C", "#F6E6A0", "#B8B4C8", "#4AA04A", ("#7C76D6", 0.78)), "dusk": ("#6E6A88", "#FFE6C0", "#E0C4B8", "#8AB04A", ("#FFA690", 0.5))}
WALLS = ["#E8743A", "#F2D8A8", "#5CC2B0", "#F062A8", "#D8553A", "#FFC85A", "#8AB8F0", "#A87AE0", "#F6A08A", "#7AC06A", "#FFFFFF", "#C86A4A", "#6A8AD8", "#F6E6C8"]
SWEET = ["#FFB0D0", "#A8E0F6", "#FFE6A0", "#C8B0F6", "#B0F0D0", "#FFC8A8", "#FFFFFF"]


def _streets(p, th, i0, i1, j0, j1):
    road, line, pave, grass, _n = th
    p.obj(False)
    x0, y0, w, d = i0 * T, j0 * T, (i1 - i0) * T, (j1 - j0) * T
    L = P_ * T
    dark = shade(road, -0.1)

    def tex(f, u, v, col, s):
        a, b = u % L, v % L
        rx, ry = b < 48, a < 48                                               # a road along x, along y
        c = np.where((u * 7 + v * 13 + (u * v) % 11) % 41 == 0, s.col(dark), col)
        k = s.col(line)
        c = np.where(rx & ~ry & (abs(b - 23.5) < 1) & (a % 16 < 9) & (a > 66) & (a < L - 18), k, c)
        c = np.where(ry & ~rx & (abs(a - 23.5) < 1) & (b % 16 < 9) & (b > 66) & (b < L - 18), k, c)
        c = np.where(rx & ~ry & (((a > 50) & (a < 62)) | ((a > L - 14) & (a < L - 2))) & (b % 8 < 4) & (b > 1), k, c)      # crossings
        return np.where(ry & ~rx & (((b > 50) & (b < 62)) | ((b > L - 14) & (b < L - 2))) & (a % 8 < 4) & (a > 1), k, c)
    p.box(x0, y0, -6, w, d, 6, road, tex)


def _slab(p, th, x, y):
    """A block's pavement with its kerb."""
    pave = th[2]
    c, d = shade(pave, -0.1), shade(pave, 0.35)
    p.obj(False)
    p.box(x, y, 0, 160, 160, 2.2, pave, lambda f, u, v, col, s: np.where((f == 0) & ((u - x < 2) | (v - y < 2) | (u - x > 157) | (v - y > 157)), s.col(d), np.where((f == 0) & ((u % 8 == 0) | (v % 8 == 0)), s.col(c), col)))


def _lawn(p, th, x, y, w, d, z=2.2, c=None):
    c = c or th[3]
    a, b = shade(c, 0.2), shade(c, -0.12)
    p.obj(False)
    p.box(x, y, 0, w, d, z + 0.8, c, lambda f, u, v, col, s: np.where((f == 0) & ((u * 7 + v * 13 + (u * v) % 5) % 23 == 0), s.col(a), np.where((f == 0) & ((u * 5 + v * 3 + (u * v) % 7) % 29 == 0), s.col(b), col)))


class Town:
    def __init__(s, p, rng, name, al=0.0):
        s.p, s.rng, s.th, s.name, s.al = p, rng, THEMES[name], name, al
        s.night = name == "night"
        s.snow = name == "snow"
        s.signs = rng.sample(K.SIGNS, len(K.SIGNS))
        s.spots = []

    def tree(s, x, y, z=2.2, kind=None, k=1.0):
        ch = s.rng.choice
        kind = kind or (ch(["pine", "pine", "round"]) if s.snow else "autumn" if s.name == "autumn" and s.rng.random() < 0.8 else ch(["blossom", "round"]) if s.name == "candy" else ch(["round", "round", "round", "pine", "blossom", "palm"] if s.name == "summer" else ["round", "round", "round", "pine", "blossom"]))
        K.tree(s.p, s.rng, x, y, z, kind, s.snow, k)

    def folk(s, x, y, z=2.2, looks=(0, 1, 2, 3), poses=("walk", "walk", "stand", "wave")):
        rng = s.rng
        if rng.random() < THIN:
            return
        o = K.outfit(rng, rng.random() < s.al)
        if s.snow and not o["alien"]:
            o["cut"] = rng.choice(["beanie", "beanie", "long", "cap"])
        K.person(s.p, rng, x, y, rng.choice(looks), rng.choice(poses), z, o, rng.choice([None, None, None, "phone", "bag", "drink", "balloon" if not s.snow else "bag", "ice" if not s.snow else "drink"]))

    def house(s, x, y, w, d, floors, look, shop=None, roof="flat"):
        rng = s.rng
        c = rng.choice(SWEET if s.name == "candy" else WALLS)
        K.building(s.p, rng, x, y, w, d, floors, c, look, shop, roof=roof, night=s.night, snow=s.snow)

    # ---- what a block of 128 x 128 (inside its pavement) can hold
    def shops(s, x, y):
        rng = s.rng
        n = rng.choice([0, 1, 2, 3])
        if n == 3:                                                            # one great building behind, shops before it
            s.house(x + 2, y + 2, 122, 54, rng.choice([4, 5]), 0)
            s.house(x + 2, y + 66, 58, 58, rng.choice([2, 3]), 0, s.signs.pop())
            s.house(x + 68, y + 66, 56, 58, rng.choice([1, 2]), rng.randrange(2), s.signs.pop())
            return
        for i in range(2):
            for j in range(2):
                f = max(1, 4 - i - j + rng.choice([-1, 0, 0]))
                w = 60 if n else 58
                look = 0 if j == 1 and (i == 0 or rng.random() < 0.5) else 1
                s.house(x + 2 + 64 * i, y + 2 + 64 * j, w, w, f, look, s.signs.pop() if (i or j) and s.signs else None, "gable" if n == 2 and f < 3 and rng.random() < 0.4 else "flat")

    def homes(s, x, y):
        rng, p = s.rng, s.p
        _lawn(p, s.th, x, y, 128, 128)
        for j in range(2):
            w, d = rng.choice([(68, 48), (62, 50), (74, 46)])
            look = 0
            Y = y + 4 + 64 * j
            s.house(x + 8, Y, w, d, rng.choice([1, 2, 2]), look, roof="gable")
            s.tree(x + 98 + rng.uniform(-6, 6), Y + 14, 3)
            if not s.snow:
                K.bush(p, rng, x + 86, Y + 42, 3)
            p.obj(False)
            p.box(x + 8 + w / 2 - 6, Y + d, 0, 12, 60 - d, 3.2, s.th[2])
            s.folk(x + 100 + rng.uniform(-8, 8), Y + 42, 3, poses=("stand", "wave"))
        p.obj()
        for q in range(16):                                                   # a fence along the front
            for a, b in ((x + 8 * q + 1, y + 125), (x + 125, y + 8 * q + 1)):
                if q not in (4, 5):
                    p.box(a, b, 3, 2, 2, 8, "#FFFFFF")
        for a, w_ in ((x, 33), (x + 48, 80)):
            p.box(a, y + 125.6, 7, w_, 1, 2, "#FFFFFF")
        for a, w_ in ((y, 33), (y + 48, 80)):
            p.box(x + 125.6, a, 7, 1, w_, 2, "#FFFFFF")

    def park(s, x, y):
        rng, p = s.rng, s.p
        _lawn(p, s.th, x, y, 128, 128)
        pc = mixc(s.th[2], "#F2D8A0", 0.5)
        p.obj(False)
        p.box(x + 56, y, 0, 16, 128, 3.2, pc)
        p.box(x, y + 56, 0, 128, 16, 3.2, pc)
        p.tube(x + 64, y + 64, 0, 40, 3.3, pc)
        K.fountain(p, x + 64, y + 64, 3.2, 25)
        for a, b in ((14, 16), (40, 12), (12, 42), (100, 14), (116, 40), (14, 98), (40, 116), (112, 104), (90, 118)):
            if rng.random() < 0.85:
                s.tree(x + a, y + b, 3, k=rng.uniform(0.85, 1.1))
        K.bench(p, x + 78, y + 94, 0, z=3.2)
        s.folk(x + 86, y + 100, 12.2, (0,), ("sit",))
        for _ in range(6):
            a = rng.uniform(0, math.tau)
            s.folk(x + 64 + 35 * math.cos(a), y + 64 + 35 * math.sin(a), 3.2)
        for _ in range(3):
            K.pet(p, rng, x + rng.uniform(30, 110), y + rng.uniform(84, 118), rng.randrange(4))

    def plaza(s, x, y):
        rng, p = s.rng, s.p
        c = rng.choice(["#F2D8B0", "#E8E0F0", "#F6C8B0"])
        k = p.col(shade(c, -0.14))
        p.obj(False)
        p.box(x, y, 0, 128, 128, 2.6, c, lambda f, u, v, col, s_: np.where((f == 0) & ((u // 8 + v // 8) % 2 == 0), k, col))
        s.house(x + 4, y + 4, 60, 56, rng.choice([2, 3]), 0, s.signs.pop())
        s.house(x + 70, y + 4, 54, 50, rng.choice([1, 2]), 0, s.signs.pop())
        for i, (a, b) in enumerate(((26, 90), (76, 84), (104, 108), (52, 116))):
            K.cafe_table(p, rng, x + a, y + b, 2.6, True, None, (rng.choice(["#F0483A", "#2E9BE8", "#FFC82E", "#22A884", "#F062A8"]), "#FFFFFF") if i % 2 == 0 and not s.snow else None)
        for a, b in ((8, 72), (120, 66)):
            K.plant(p, rng, x + a, y + b, 2.6, big=True)
        for _ in range(6):
            s.folk(x + rng.uniform(10, 118), y + rng.uniform(66, 76), 2.6)

    def tower(s, x, y):
        rng = s.rng
        s.house(x + 4, y + 4, 76, 76, rng.choice([5, 6]), 1, None)
        s.house(x + 4, y + 88, 76, 36, 1, 0, s.signs.pop())
        s.house(x + 88, y + 24, 36, 56, 2, 1, s.signs.pop())
        s.tree(x + 104, y + 104)
        K.bench(s.p, x + 88, y + 114, 0, z=2.2)
        s.folk(x + 92, y + 92)

    def lot(s, x, y):
        """A car park with a food truck, or a court."""
        rng, p = s.rng, s.p
        if rng.random() < 0.5:
            c = rng.choice(["#D8704A", "#4A8AC8", "#5AA87A"])
            k, k2 = p.col("#FFFFFF"), p.col(shade(c, 0.2))
            p.obj(False)

            def tex(f, u, v, col, s_):
                a, b = u - int(x), v - int(y)
                r = np.hypot(a - 64, b - 64)
                m = np.minimum(np.minimum(a - 6, b - 6), np.minimum(121 - a, 121 - b))
                q = (m == 0) | (m == 1) | (abs(b - 63.5) < 1) & (m > 0) | (abs(r - 18) < 1) | ((abs(a - 64) == 18) & ((b < 38) | (b > 90)) & (m > 0)) | ((abs(a - 64) <= 18) & ((b == 38) | (b == 90)))
                return np.where((f == 0) & q, k, np.where((f == 0) & (r < 17), k2, col))
            p.box(x, y, 0, 128, 128, 2.6, c, tex)
            for e in (0, 1):
                p.obj()
                b = y + (8 if e == 0 else 118)
                p.box(x + 63, b, 2.6, 2.4, 2.4, 40, "#4A4E62")
                p.box(x + 53, b + (2 if e == 0 else -2), 34, 22, 1.4, 15, "#FFFFFF", lambda f, u, v, col, s_: np.where((f == 1) & ((abs(u - int(x) - 64) == 4) & (v < 44) & (v > 37) | (abs(u - int(x) - 64) <= 4) & ((v == 38) | (v == 43))), s_.col("#E8433A"), col))
                p.tube(x + 64, b + (7 if e == 0 else -4), 36, 4, 1.4, "#FF6A2A")
            for i in range(8):
                s.folk(x + rng.uniform(16, 112), y + rng.uniform(22, 108), 2.6, poses=("walk", "wave", "dance"))
            p.obj()
            p.ball(x + 70, y + 60, 14, 3.4, 3.4, 3.4, "#FF8A2A")
            return
        p.obj(False)
        k = p.col("#FFFFFF")
        c = shade(s.th[0], 0.06)
        p.box(x, y, 0, 128, 128, 2.4, c, lambda f, u, v, col, s_: np.where((f == 0) & ((u - int(x)) % 21 == 1) & (((v - int(y)) < 42) | ((v - int(y)) > 86)), k, col))
        for i in range(6):
            for j, look in ((3, 0), (90, 2)):
                if rng.random() < 0.72:
                    K.car(p, rng, x + 4 + 21 * i, y + j, look, rng.choice(["car", "car", "mini", "pickup", "van"]))
        K.car(p, rng, x + 38, y + 54, 1, "ice")
        for i in range(4):
            s.folk(x + 48 + 12 * i, y + 80, 2.4, (2, 2, 1), ("stand",))

    def poolside(s, x, y):
        R_.pool(s.p, s.rng, x, y, 8, 8, al=s.al)

    def edge(s, x, y):
        """The pavement round a block (160 x 160): lamps, trees, bins, people."""
        rng, p = s.rng, s.p
        L = []
        for side in (0, 1):
            for q in range(10):
                L.append((side, q))
        for side, q in L:
            a = x + 8 + 16 * q if side == 0 else x + 156
            b = y + 156 if side == 0 else y + 8 + 16 * q
            r = rng.random()
            if q in (1, 5):                                                   # beside the shop signs, not before them
                a, b = (x + (30 if q == 1 else 95), b) if side == 0 else (a, y + (30 if q == 1 else 95))
                K.lamp(p, a, b, 2.2)
                p.lamps.append((a, b, 6, 46))
            elif q == 9 and side == 0:
                K.traffic(p, a, b, 2.2, 1)
            elif q in (3, 7) and r < 0.45 and not s.night:
                s.tree(a, b, 2.2, None if not s.snow and s.name != "summer" else "round", k=0.62)
            elif r < 0.1:
                K.bin_(p, a, b, 2.2)
            elif r < 0.17:
                K.hydrant(p, a, b, 2.2)
            elif r < 0.23:
                K.mailbox(p, a, b, 2.2)
            elif r < 0.68:
                s.folk(a, b, looks=(1, 3) if side == 0 else (0, 2))
            elif r < 0.74:
                K.pet(p, rng, a, b, rng.randrange(4))
        for q in range(10):                                                   # the far sides are mostly behind the houses
            if rng.random() < 0.3:
                s.folk(x + 8 + 16 * q, y + 7, looks=(1, 3))
            if rng.random() < 0.3:
                s.folk(x + 7, y + 8 + 16 * q, looks=(0, 2))

    def cars(s, bx, by):
        """Cars on the two stretches of road by the block at (bx, by)."""
        rng, p = s.rng, s.p
        L = P_ * T
        for along in (0, 1):
            for lane in (0, 1):
                q = 68 + rng.uniform(0, 14)
                while q < L - 18 - 40:
                    kind = rng.choice(["car", "car", "taxi", "van", "mini", "pickup", "bus", "ice"])
                    n = {"van": 38, "bus": 66, "mini": 26, "ice": 40, "pickup": 38}.get(kind, 34)
                    if q + n > L - 16:
                        kind, n = "mini", 26
                    if rng.random() < 0.62:
                        off = (4 if kind != "bus" else 3)
                        if along == 0:
                            K.car(p, rng, bx + q, by + (off if lane == 0 else 27), 3 if lane == 0 else 1, kind)
                        else:
                            K.car(p, rng, bx + (off if lane == 0 else 27), by + q, 0 if lane == 0 else 2, kind)
                    q += n + rng.uniform(8, 34)
        for a, b in ((56, 12), (56, 34), (12, 56), (34, 56)):                 # people on the crossings
            if rng.random() < 0.4:
                s.folk(bx + a, by + b, 0, (0, 2) if a == 56 else (1, 3), ("walk",))


def s_hf(p, x, y, r):
    """How high things stand round a point of the ground."""
    a, b, n = int(x) - p.lo, int(y) - p.lo, p.hf.shape[0]
    q = p.hf[max(0, a - r):min(n, a + r), max(0, b - r):min(n, b + r)]
    return float(np.quantile(q, 0.8)) if q.size else -9


def _falls(i, j, w, h):
    """Where a flake is by now, in a video."""
    from . import anim
    t = anim.t()
    if t is None:
        return i, j
    k = 1 + (i * 7 + j) % 2
    return int(i + 3 * math.sin(math.tau * (t * 2 + j / 40.0))) % w, int(j + h * t * k) % h


THIN = 0.36                                                                   # this share of the passers-by stays at home
_CLASS = [None]                                                               # another kind of town, set by pixplaces


def _town(rng, W, H, name, al=0.0, saucers=0, over=None):
    short = rng.choice([330, 370, 410]) if min(W, H) / max(W, H) > 0.6 else rng.choice([300, 340])
    cell, w, h = _page(W, H, short)
    ox, oy = w // 2 + rng.randint(-90, 90), h // 2 + rng.randint(-60, 60)
    p = Pix(w, h, ox, oy, THEMES[name][4])
    t = _CLASS[0](p, rng, name) if _CLASS[0] else Town(p, rng, name, al)
    L = P_ * T
    # every block that can show, houses standing up from below the page's edge too
    B = []
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, y = i * L, j * L
            a, b = x - y - L + ox, x - y + L + ox
            c, d = (x + y) / 2 - 250 + oy, (x + y) / 2 + L + oy
            if b > 0 and a < w and d > 0 and c < h:
                B.append((i, j))
    i0, i1, j0, j1 = min(i for i, _ in B) * P_, (max(i for i, _ in B) + 1) * P_, min(j for _, j in B) * P_, (max(j for _, j in B) + 1) * P_
    _streets(p, t.th, i0, i1, j0, j1)
    kinds = ["shops", "park", "plaza", "homes", "lot", "shops"] + (["poolside"] if name in ("day", "summer", "candy") else []) + (["tower"] if name in ("day", "night", "dusk") else [])
    if name == "night":
        kinds = ["shops", "tower", "plaza", "shops", "park", "lot"]
    if _CLASS[0]:
        kinds = list(getattr(t, "ALSO", ("shops", "homes", "shops", "plaza")))
    rng.shuffle(kinds)
    if _CLASS[0]:
        first = list(getattr(t, "FIRST", ("green", "market", "rink")))
        rng.shuffle(first)
        lead = getattr(t, "LEAD", None)
        if lead:                                                              # this one lies in the middle of the page
            first.remove(lead)
            first.insert(0, lead)
        kinds = [first[0], kinds[0], first[1], first[2]] + kinds[1:]
    mid = lambda b: abs((b[0] - b[1]) * L + ox - w / 2) / w + abs((b[0] + b[1] + 1) * L / 2 + oy - h / 2) / h
    done = {}
    for n, (i, j) in enumerate(sorted(B, key=mid)):                           # what is near the middle differs
        near = {done.get((i + a, j + b)) for a in (-1, 0, 1) for b in (-1, 0, 1)}
        k = next((q for q in kinds if q not in near), kinds[n % len(kinds)])
        kinds.remove(k)
        kinds.append(k)
        done[(i, j)] = k
        if len(t.signs) < 4:
            t.signs += rng.sample(K.SIGNS, len(K.SIGNS))
        x, y = i * L + 48, j * L + 48
        _slab(p, t.th, x, y)
        getattr(t, k)(x + 16, y + 16)
        t.edge(x, y)
        t.cars(i * L, j * L)
    if saucers:
        S = []
        free = lambda x, y: s_hf(p, x, y, 22) < 14                            # over a street or a park, not in a house
        for tries in range(400):
            if len(S) >= saucers:
                break
            z = rng.choice([150, 170, 190, 210]) if h > 280 else 150
            a, b = rng.uniform(50, w - 50), rng.uniform(46, max(60, h - z + 10))
            sx, sy = a - ox, b - oy + z
            x, y = sy + sx / 2, sy - sx / 2
            if any(math.hypot(a - q[0], (b - q[1]) * 1.4) < 110 for q in S) or (not free(x, y) and tries < 300):
                continue
            S.append((a, b, x, y, z))
        for a, b, x, y, z in S:
            r = rng.choice([24, 28, 32])
            K.ufo(p, x, y, z, 2.2, r, rng.choice(["#C8D0E8", "#B0F0D8", "#E8C8F6"]))
            p.cast = False
            q = rng.choice(["cow", "person", "person", "car"])
            zz = rng.uniform(50, z - 60)
            if q == "cow":
                R_.pet_at(p, rng, x + 6, y + 6, zz)
            elif q == "person":
                K.person(p, rng, x + 6, y + 6, rng.randrange(2), "dance", zz, K.outfit(rng))
            else:
                R_.pet_at(p, rng, x + 6, y + 6, zz)
            p.cast = True
    if over:
        over(p, w, h)
    p.finish()
    if t.snow:                                                                # it snows
        k = len(p.out)
        p.out.append("#FFFFFF")
        for _ in range(int(w * h / 420)):
            i, j = rng.randrange(w - 1), rng.randrange(h - 1)
            i, j = _falls(i, j, w - 1, h - 1)
            if p.F[j, i] and len(np.unique(p.R[max(0, j - 4):j + 6, max(0, i - 4):i + 6])) > 2:
                continue                                                      # not on writing: one flake can turn an F into a P
            p.R[j, i] = k
            if rng.random() < 0.3:
                p.R[j:j + 2, i:i + 2] = k
    if getattr(t, "fall", None):                                             # petals and paper in the air
        ks = list(range(len(p.out), len(p.out) + len(t.fall)))
        p.out += t.fall
        for _ in range(int(w * h / 900)):
            i, j = rng.randrange(2, w - 3), rng.randrange(2, h - 3)
            i, j = _falls(i, j, w - 3, h - 3)
            if p.F[j, i] and len(np.unique(p.R[max(0, j - 4):j + 6, max(0, i - 4):i + 6])) > 2:
                continue
            p.R[j:j + 1, i:i + 2] = rng.choice(ks)
    doc = _doc(W, H, t.th[0])
    p.draw(doc, "Art", cell)
    return doc, p, done


TAGS = ["isometric", "pixel art", "8 bit", "retro game", "city", "town", "people", "street", "cute", "colorful"]


def pixel_town(rng, W, H, pal=None):
    name = rng.choice(["day", "day", "summer", "autumn", "snow", "candy", "dusk"])
    doc, p, done = _town(rng, W, H, name)
    nm = {"day": "", "summer": "Summer ", "autumn": "Autumn ", "snow": "Winter ", "candy": "Pastel ", "dusk": "Sunset "}[name]
    title = f"Isometric Pixel Art {nm}Town With Shops, Cafes, Cars, Parks And Tiny People, Cute 8 Bit City Map, Retro Video Game Street Scene Background"
    return doc, _out("pixel_town", f"Isometric Pixel {nm}Town", title, [f"Pixel Art {nm}Town", "8 Bit City Map", "Retro Game Street Scene"], "Streets, shops and little people in pixels.", TAGS + ([nm.strip().lower()] if nm else ["shops", "cars"]), [p.out[0], THEMES[name][3], THEMES[name][2]], THEMES[name][0])


def pixel_night(rng, W, H, pal=None):
    doc, p, done = _town(rng, W, H, "night")
    title = "Isometric Pixel Art City At Night With Neon Signs, Lit Windows, Street Lamps, Cars And Tiny People, Cozy 8 Bit Downtown, Retro Video Game Background"
    return doc, _out("pixel_night", "Isometric Pixel City At Night", title, ["Pixel Art Night City", "8 Bit Neon Downtown", "Cozy Retro Game City"], "The town after dark, in pixels.", TAGS + ["night", "neon", "lights", "cozy"], ["#2A2C6A", "#FFE27A", "#FF6AC0"], "#33366A")


def pixel_invasion(rng, W, H, pal=None):
    name = rng.choice(["night", "night", "dusk", "day"])
    doc, p, done = _town(rng, W, H, name, 0.45, rng.choice([2, 3, 4]))
    title = "Alien Invasion In Isometric Pixel Art Town, Flying Saucers With Green Beams Over Streets, Little Green Aliens And People, Funny 8 Bit Retro Game Scene"
    return doc, _out("pixel_invasion", "Pixel Art Alien Invasion", title, ["Alien Invasion Pixel Town", "8 Bit UFO City", "Isometric Aliens And Saucers"], "Saucers over a pixel town.", TAGS + ["alien", "ufo", "invasion", "sci fi"], ["#2A2C6A", "#B8F05A", "#7EDB3A"], THEMES[name][0])


ROOM = {"lobby": "Hotel Lobby", "disco": "Disco Dance Floor", "cafe": "Cafe", "arcade": "Arcade", "bedroom": "Bedroom", "office": "Office", "library": "Library", "pool": "Pool Party", "gym": "Gym", "records": "Record Store", "living": "Living Room", "kitchen": "Kitchen", "lab": "Alien Spaceship Lab"}
BACK = ["#7AC0E0", "#FFC85A", "#F6A0B8", "#8AD8B8", "#B0A0F0", "#FF9A7A", "#2E2C5A", "#F6E6C8", "#5A8AD8", "#1E1C3A"]


def _backdrop(p, rng, w, h, bg):
    """A quiet pattern behind a room, in one more tone."""
    k = rng.choice(["check", "stars", "dots", "none", "lines"])
    c = shade(bg, 0.14)
    jj, ii = np.mgrid[0:h, 0:w]
    m = {"check": ((ii + 2 * jj) // 32 + (ii - 2 * jj) // 32) % 2 == 0, "stars": ((ii * 7 + jj * 13 + (ii // 9) * (jj // 7)) % 211 == 0), "dots": (((ii + 8 * ((jj // 8) % 2)) % 16 < 2) & (jj % 8 < 2)), "none": np.zeros((h, w), bool), "lines": (ii + 2 * jj) % 32 < 3}[k]
    q = len(p.out)
    p.out.append(c)
    p.R[(p.R < 0) & m] = q


def _bubble(p, x, y, text, c="#FFFFFF"):
    """What somebody says, straight on the picture: (x, y) is the tip of its tail."""
    from .pix import text_cells, width
    w, h = width(text) + 6, 11
    x0, y0 = int(x - w // 3), int(y - h - 4)
    x0 = max(1, min(p.w - w - 1, x0))
    ink, wh = len(p.out), len(p.out) + 1
    p.out += ["#1A1230", c]

    def put(i, j, k):
        if 0 <= i < p.w and 0 <= j < p.h:
            p.R[j, i] = k
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1)) and (j in (0, h - 1)):
                continue
            put(x0 + i, y0 + j, ink if i in (0, w - 1) or j in (0, h - 1) else wh)
    for q in range(4):
        for i in range(4 - q):
            put(int(x) + i, y0 + h - 1 + q, wh if 0 < i < 3 - q else ink)
        put(int(x), y0 + h - 1 + q, ink)
    for i, j in text_cells(text):
        put(x0 + 3 + i, y0 + h - 4 - j, ink)


SAY = ["HELLO!", "HI!", "LOL", "WOW", "NICE!", "WHAT?", "OK", "BRB", "COOL", "YES!", "HEY", "SO GOOD", "DANCE!", "OH NO", "BYE!", "HUNGRY", "PIZZA?", "ZZZ"]


def pixel_room(rng, W, H, pal=None):
    ch = rng.choice
    kind = ch([k for k in ROOM])
    bg = ch(BACK)
    if kind in ("disco", "arcade", "lab"):
        bg = ch(["#1E1C3A", "#2E2C5A", "#F6A0B8", "#5A8AD8", "#FFC85A"])
    al = 1.0 if kind == "lab" else ch([0, 0, 0, 0.12])
    n = ch([8, 9, 10])
    m = n + ch([0, 1, 2]) if W >= H else n
    n, m = max(n, m) if W >= H else n, min(n, m)
    ex, ey = (n + m) * 16 + 10, (n + m) * 8 + 62 + 12
    k = min(W / (ex * 1.08), H / (ey * 1.1))
    cell, w, h = k, int(math.ceil(W / k - 1e-6)), int(math.ceil(H / k - 1e-6))
    night = kind in ("disco", "arcade") or rng.random() < 0.3
    N = max(1, min(4, int(h // (ey * 0.98))))                                 # a tall page holds several, one below the other
    gap = (h - N * ey) / (N + 1)
    p = Pix(w, h, w // 2 + (m - n) * 8, int(gap) + 66)
    others = [q for q in ROOM if q != kind and q != "lab"]
    rng.shuffle(others)
    rooms = []
    for q in range(N):
        dy = int(q * (ey + gap))
        rooms.append(R_.ROOMS[kind if q == 0 else others[q]](p, rng, dy, dy, n, m, "night" if night else "day", al if kind != "lab" else 1.0))
    p.finish()
    bub, want = [], ch([2, 3, 4]) * N
    heads = [(a, b - 9) for o, a, b in p.heads if 0 <= int(b) < h and 0 <= int(a) < w and p.O[int(b), int(a)] == o]      # those whose heads we see
    rng.shuffle(heads)
    for a, b in heads:
        if len(bub) < want and 16 < a < w - 40 and b > 20 and all(abs(a - q[0]) > 46 or abs(b - q[1]) > 20 for q in bub):
            bub.append((a, b))
    _backdrop(p, rng, w, h, bg)
    if kind != "lab":
        for a, b in bub:
            _bubble(p, a, b, ch(SAY))
    doc = _doc(W, H, bg)
    p.draw(doc, "Art", cell)
    nm = ROOM[kind]
    title = f"Isometric Pixel Art {nm} Interior With Tiny People And Furniture, Cute 8 Bit Room Diorama, Retro Online Game Style, Colorful Cozy Illustration"
    return doc, _out("pixel_room", f"Pixel Art {nm}", title, [f"Isometric Pixel {nm}", "8 Bit Room Diorama", "Retro Game Interior"], f"A {nm.lower()} in isometric pixels.", ["isometric", "pixel art", "8 bit", "room", "interior", "retro game", "diorama", "people", "furniture", nm.lower()], [bg, p.out[0], p.out[1 % len(p.out)]], bg)


def pixel_hotel(rng, W, H, pal=None):
    ch = rng.choice
    short = ch([400, 460, 520])
    cell, w, h = _page(W, H, short)
    p = Pix(w, h, w // 2 + rng.randint(-60, 60), h // 2 + rng.randint(-50, 50))
    n, gap = 8, 2
    L = (n + gap) * T
    c, c2 = ch([("#B8323A", "#F2C85A"), ("#2E5AA8", "#8AD0F0"), ("#22806A", "#F2E0A0"), ("#7A3AA8", "#F6A0E0"), ("#D87A2A", "#FFE6A0"), ("#33364A", "#6A7098")])
    p.obj(False)
    k, k2 = p.col(c2), p.col(shade(c, -0.18))
    s = L * 6
    p.box(-s, -s, -14, 2 * s, 2 * s, 6, c, lambda f, u, v, col, q: np.where((f == 0) & (abs(u % 16 - 8) + abs(v % 16 - 8) == 4), k, np.where((f == 0) & (abs(u % 16 - 8) + abs(v % 16 - 8) == 5), k2, col)))
    kinds = [q for q in R_.ROOMS if q != "lab" or rng.random() < 0.6]
    rng.shuffle(kinds)
    B = []
    for i in range(-6, 6):
        for j in range(-6, 6):
            x, y = i * L, j * L
            if x - y + n * T + p.ox > 0 and x - y - n * T + p.ox < w and (x + y) / 2 + n * T + p.oy > 0 and (x + y) / 2 - 60 + p.oy < h:
                B.append((i, j))
    B.sort(key=lambda b: abs((b[0] - b[1]) * L + p.ox - w / 2) / w + abs((b[0] + b[1] + 1) * L / 2 + p.oy - h / 2) / h)
    done = {}
    for q, (i, j) in enumerate(B):
        near = {done.get((i + a, j + b)) for a in (-1, 0, 1) for b in (-1, 0, 1)}
        g = next((z for z in kinds if z not in near), kinds[0])
        kinds.remove(g)
        kinds.append(g)
        done[(i, j)] = g
        x, y = i * L, j * L
        R_WALL(g, p, rng, x, y, n)
        for t in range(3):                                                    # people in the corridors
            if rng.random() < 0.75:
                K.person(p, rng, x + rng.uniform(10, n * T), y + n * T + 12, ch([1, 3]), "walk", -8, K.outfit(rng, rng.random() < 0.06), ch([None, "bag", "drink", "phone"]))
            if rng.random() < 0.75:
                K.person(p, rng, x + n * T + 12, y + rng.uniform(10, n * T), ch([0, 2]), "walk", -8, K.outfit(rng), ch([None, "bag", "drink", "phone"]))
    p.finish()
    doc = _doc(W, H, c)
    p.draw(doc, "Art", cell)
    title = "Isometric Pixel Art Hotel Floor With Many Rooms, Disco, Cafe, Arcade, Pool, Office And Tiny People, Busy 8 Bit Cutaway Map, Retro Online Game Style"
    return doc, _out("pixel_hotel", "Isometric Pixel Hotel Rooms", title, ["Pixel Art Hotel Map", "8 Bit Rooms Cutaway", "Busy Retro Game World"], "A whole floor of busy rooms in pixels.", ["isometric", "pixel art", "8 bit", "hotel", "rooms", "interior", "retro game", "cutaway", "people", "busy"], [c, c2, p.out[0]], c)


def R_WALL(kind, p, rng, x, y, n):
    """A room with walls low enough to see over."""
    old = R_.Room.__init__.__defaults__
    R_.Room.__init__.__defaults__ = (0, 46, 8)
    try:
        return R_.ROOMS[kind](p, rng, x, y, n, n, rng.choice(["day", "night"]), 1.0 if kind == "lab" else 0.04)
    finally:
        R_.Room.__init__.__defaults__ = old


def _place(p, cx, cy):
    """The point of the floor that shows at (cx, cy) on the page."""
    sx, sy = cx - p.ox, cy - p.oy
    return sy + sx / 2, sy - sx / 2


def pixel_people(rng, W, H, pal=None):
    ch = rng.choice
    al = ch([0, 0, 0.12, 1.0])
    bg = ch(["#F6E6C8", "#FFFFFF", "#A8DCF0", "#FFC8D8", "#C8F0D8", "#FFE08A", "#2E2C5A"])
    rows = ch([4, 5]) if W >= H else ch([6, 7])
    gh = 52
    cell = H / (rows * gh + 14)
    w, h = int(math.ceil(W / cell - 1e-6)), int(math.ceil(H / cell - 1e-6))
    cols = max(3, int((w - 10) // 34))
    p = Pix(w, h, w // 2, h // 2)
    dark = mixc(bg, "#1A1230", 0.2)
    for r in range(rows):
        for i in range(cols):
            x, y = _place(p, (i + 0.5) * w / cols, 14 + (r + 1) * gh - 12)
            p.obj(False)
            p.tube(x, y, -1, 7.5, 0.9, dark)
            ps = ch(["stand", "stand", "wave", "walk", "dance"])
            K.person(p, rng, x, y, ch([0, 1, 0, 1, 0, 1, 2, 3]), ps, 0, K.outfit(rng, rng.random() < al), None if ps == "dance" else ch([None, None, None, "phone", "drink", "balloon", "bag", "ice"]))
    p.finish(shadow=0)
    doc = _doc(W, H, bg)
    p.draw(doc, "Art", cell)
    nm = "Alien" if al == 1.0 else "People"
    title = f"Isometric Pixel Art {nm} Character Set, Tiny 8 Bit {'Green Aliens' if al == 1.0 else 'Avatars With Different Hair And Outfits'}, Cute Retro Online Game Sprites Collection"
    return doc, _out("pixel_folk", f"Pixel Art {nm} Set", title, [f"8 Bit {nm} Sprites", "Pixel Avatar Set", "Retro Game Characters"], "A sheet of little pixel characters.", ["pixel art", "8 bit", "character", "sprite", "avatar", "people" if al < 1 else "alien", "isometric", "retro game", "set", "collection"], [bg, "#E8433A", "#2E9BE8"], bg)


def _thing(p, rng, k, x, y):
    ch = rng.choice
    lk = rng.randrange(2)
    c = ch(["#E8433A", "#2E9BE8", "#FFC82E", "#5CC24A", "#F062A8", "#8A4AD8", "#22A884"])
    f = {"sofa": lambda: R_.sofa(p, x - 14, y - 14, lk, c, 40), "bed": lambda: R_.bed(p, rng, x - 18, y - 18, lk, c, 30), "desk": lambda: R_.screen_desk(p, rng, x - 12, y - 12, lk), "shelf": lambda: R_.shelf(p, rng, x - 10, y - 10, lk, 30, 40), "cabinet": lambda: R_.cabinet(p, rng, x - 9, y - 9, lk), "vending": lambda: R_.vending(p, rng, x - 8, y - 8, lk), "jukebox": lambda: R_.jukebox(p, x - 8, y - 8, lk), "speaker": lambda: R_.speaker(p, x - 8, y - 8, lk),
         "tv": lambda: R_.tv(p, x - 10, y - 12, lk), "fridge": lambda: R_.fridge(p, x - 8, y - 8, lk), "stove": lambda: R_.stove(p, x - 8, y - 8, lk), "piano": lambda: R_.piano(p, x - 12, y - 14, lk), "aquarium": lambda: R_.aquarium(p, rng, x - 12, y - 14, lk), "pooltable": lambda: R_.pool_table(p, x - 24, y - 15, 0), "plant": lambda: K.plant(p, rng, x, y, big=True), "tree": lambda: K.tree(p, rng, x, y, 0, ch(["round", "pine", "blossom", "palm"])), "car": lambda: K.car(p, rng, x - 14, y - 12, lk, "car"), "taxi": lambda: K.car(p, rng, x - 14, y - 12, lk, "taxi"),
         "ice": lambda: K.car(p, rng, x - 18, y - 10, 1, "ice"), "pickup": lambda: K.car(p, rng, x - 16, y - 12, lk, "pickup"), "lamp": lambda: K.lamp(p, x, y), "bench": lambda: K.bench(p, x - 12, y - 10, lk, c), "kerb": lambda: (K.hydrant(p, x - 12, y + 6), K.mailbox(p, x + 2, y), K.bin_(p, x + 14, y - 6)), "table": lambda: K.cafe_table(p, rng, x, y, 0, False, c), "parasol": lambda: K.parasol(p, x, y, 0, c, h=34), "fountain": lambda: K.fountain(p, x, y, 0, 20), "pets": lambda: (K.pet(p, rng, x - 14, y + 6, 0, "dog"), K.pet(p, rng, x + 8, y - 8, 1, "cat"), K.pet(p, rng, x + 10, y + 12, 1, "duck")), "cow": lambda: K.pet(p, rng, x, y, lk, "cow"),
         "lounger": lambda: K.lounger(p, rng, x - 5, y - 12, 0, False, c), "ufo": lambda: K.ufo(p, x + 6, y + 6, 14, None, 19), "bath": lambda: R_.bath(p, x - 18, y - 12, lk), "treadmill": lambda: R_.treadmill(p, rng, x - 14, y - 10, lk), "chair": lambda: (K.chair(p, x - 20, y - 2, 1, c), K.chair(p, x + 6, y - 10, 0, c), R_.stool(p, x + 6, y + 14, c)), "bush": lambda: (K.bush(p, rng, x - 8, y + 4), K.bush(p, rng, x + 8, y - 6), K.plant(p, rng, x + 6, y + 10)), "tank": lambda: R_._tank(p, rng, x, y, ch(["#5AF0A0", "#5AC8FF", "#FF7AC8"]))}
    f[k]()


THING = {"home": ["sofa", "bed", "desk", "shelf", "tv", "fridge", "stove", "piano", "aquarium", "plant", "table", "bath", "chair", "lamp"], "fun": ["cabinet", "vending", "jukebox", "speaker", "pooltable", "sofa", "tv", "treadmill", "aquarium", "piano", "tank", "ufo"], "street": ["tree", "car", "taxi", "ice", "pickup", "lamp", "bench", "kerb", "table", "parasol", "fountain", "pets", "cow", "bush", "lounger"]}


def pixel_things(rng, W, H, pal=None):
    ch = rng.choice
    g = ch(["home", "fun", "street", "mix", "mix"])
    L = THING[g] if g != "mix" else sorted(set(THING["home"] + THING["fun"] + THING["street"]))
    bg = ch(["#F6E6C8", "#FFFFFF", "#A8DCF0", "#FFC8D8", "#C8F0D8", "#FFE08A", "#B8A8F0"])
    rows = 4 if W >= H else 6
    gh = 70
    cell = H / (rows * gh + 6)
    w, h = int(math.ceil(W / cell - 1e-6)), int(math.ceil(H / cell - 1e-6))
    cols = max(2, int((w - 20) // 80))
    p = Pix(w, h, w // 2, h // 2)
    bag, last = [], []
    for r in range(rows):
        for i in range(cols):
            if not bag:
                bag = rng.sample(L, len(L))
            k = next((q for q in bag if q not in last[-cols - 1:]), bag[0])
            bag.remove(k)
            last.append(k)
            x, y = _place(p, 12 + (i + 0.5) * (w - 24) / cols, 4 + (r + 1) * gh - 20)
            _thing(p, rng, k, x, y)
    p.finish(shadow=0)
    doc = _doc(W, H, bg)
    p.draw(doc, "Art", cell)
    nm = {"home": "Furniture", "fun": "Arcade And Party", "street": "City Street", "mix": "Everyday Objects"}[g]
    title = f"Isometric Pixel Art {nm} Icon Set, Cute 8 Bit Objects For Game Assets, Retro Online Game Style Items, Colorful Isolated Sprite Collection"
    return doc, _out("pixel_things", f"Pixel Art {nm} Set", title, [f"8 Bit {nm} Icons", "Isometric Pixel Icons", "Retro Game Assets"], "A sheet of things in isometric pixels.", ["pixel art", "8 bit", "icon", "set", "isometric", "retro game", "sprite", "furniture" if g != "street" else "street", "objects", "collection"], [bg, "#E8433A", "#2E9BE8"], bg)


STYLES = {"pixel_town": "Pixel art town (isometric)", "pixel_night": "Pixel art city at night (isometric)", "pixel_room": "Pixel art rooms with people (isometric)", "pixel_hotel": "Pixel art hotel full of rooms (isometric)", "pixel_invasion": "Pixel art alien invasion (isometric)", "pixel_folk": "Pixel art people set (isometric)", "pixel_things": "Pixel art objects set (isometric)"}
GENERATORS = {"pixel_town": pixel_town, "pixel_night": pixel_night, "pixel_room": pixel_room, "pixel_hotel": pixel_hotel, "pixel_invasion": pixel_invasion, "pixel_folk": pixel_people, "pixel_things": pixel_things}
