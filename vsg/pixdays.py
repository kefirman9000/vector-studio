"""The isometric pixel town on two more days of the year (own designs; see pix, pixkit, pixiso, pixplaces):
  pixel_love  - Valentine's Day: hearts over the streets, a swan pond, flower stalls, couples and heart balloons in the sky
  pixel_luck  - St Patrick's Day: a parade, a rainbow over the roofs with its pot of gold, green water and tall hats"""
import math

import numpy as np

from . import pixiso as I
from . import pixkit as K
from . import pixplaces as P_
from .geoart import _out
from .pix import shade

TAU = math.tau
D45 = math.sqrt(0.5)
I.THEMES["love"] = ("#8A6A8A", "#FFE8F0", "#FFDCE4", "#8ED46A", None)
I.THEMES["loveeve"] = ("#7A5C80", "#FFE8F0", "#F4C8D6", "#7CC060", ("#C884D8", 0.55))
I.THEMES["luck"] = ("#6C7480", "#5AE07A", "#E0DCC8", "#5CC24A", None)
REDS = ["#F0304A", "#FF5A8A", "#FF8AB4", "#FFFFFF", "#D81E4A"]
GREENS = ["#1FA04A", "#2EB85A", "#16803A", "#5CC24A", "#22A884"]


def heart(p, x, y, z, s, c="#F0304A", shine=False, line=True):
    """A plump heart whose face is turned to us. s: about half its height."""
    if line:
        p.obj()
    p.emblem(x, y, z, s, [(0, 0, 1, 0)], c, 0.94, 0.55, shine)
    if s > 4.5 and not shine:                                                 # a glint on its shoulder
        k = s * 0.13
        p.ball(x - 0.5 * s * D45 + s * 0.42, y + 0.5 * s * D45 + s * 0.42, z + s * 0.92, k, k, k * 1.1, "#FFFFFF")
        p.plain.add(p.pid)


def heart_flat(p, x, y, z, face, s, c):
    """A heart against a wall: face 1 looks down to the left, 2 down to the right."""
    for e in (-1, 1):
        for i in range(8):
            t = i / 7
            u = e * s * 0.5 * (1 - t) ** 0.85
            w = s * (0.34 - 1.2 * t)
            r = max(0.8, s * (0.52 * (1 - t) + 0.07))
            p.ball(x + (u if face == 1 else 0), y + (u if face == 2 else 0), z + w, r if face == 1 else 1.4, r if face == 2 else 1.4, r, c, tones=(0.6, -0.4))
            p.plain.add(p.pid)


def heart_tree(p, rng, x, y, z, k=1.0, c=None):
    c = c or rng.choice(["#FF8AB4", "#F0506E", "#FFB0CC", "#E8304A"])
    p.obj()
    p.tube(x, y, z, 2.6 * k, 18 * k, "#8A5A3A")
    heart(p, x, y, z + 33 * k, 18 * k, c, False, False)


def rose(p, x, y, z, c, h=8):
    p.box(x - 0.4, y - 0.4, z, 0.9, 0.9, h, "#3FA04A")
    p.ball(x, y, z + h + 1.2, 1.9, 1.9, 1.8, c)


def bouquet(p, rng, A, z):
    for q in range(5):
        a, b = 13.6 + 1.6 * (q % 2), 11 + 1.8 * q
        A.ball(a, b, z + 3 + (q % 3), 1.9, 1.9, 1.9, rng.choice(REDS))
    A.box(13.4, 12.6, z - 3, 2, 4, 5, "#FFF2F6")


def swan(p, rng, x, y, z, look=1, two=True):
    """A boat like a swan, for two."""
    c = rng.choice(["#FFFFFF", "#FFFFFF", "#FFD8E4"])
    p.obj()
    A = K.At(p, x - 14, y - 9, 28, 18, look, z)
    X, Y, w, d = A.xy(0, 0, 28, 18)
    p.ball(X + w / 2, Y + d / 2, z + 3, w / 2, d / 2, 6, c)
    if two:
        for b in (5, 13):
            a_, b_, _w, _d = A.xy(12, b)
            P_.bust(p, rng, a_, b_, z + 5, look)
        p.obj()
    for i in range(12):                                                       # neck and head
        t = i / 11
        A.ball(25 + 5 * math.sin(t * 2.6), 9, 5 + 15 * t, 2.2, 2.2, 2.2, c)
        p.plain.add(p.pid)
    A.ball(28.6, 9, 21, 3.2, 3, 3, c)
    A.box(31, 8, 19.6, 3.6, 2, 1.8, "#FF9A2E")
    A.box(30, 5.9, 21.4, 1, 0.6, 1.2, "#22182A")
    A.box(30, 11.6, 21.4, 1, 0.6, 1.2, "#22182A")
    for b in (0, 15):
        A.ball(11, b + 1.5, 6, 8, 2.6, 5, shade(c, -0.05))


def balloon(p, rng, x, y, z, s=34, c=None):
    """A heart that flies, with a basket for two under it."""
    c = c or rng.choice(["#F0304A", "#FF5A8A", "#D81E6A"])
    p.cast = False
    heart(p, x, y, z + 58 + s * 0.4, s, c)
    p.obj()
    for a, b in ((-7, -7), (6, -7), (-7, 6)):
        P_.beam(p, (x + a, y + b, z + 12), (x + a * 0.7, y + b * 0.7, z + 34), 0.6, "#8A5A3A")
    for e in (-3, 4):
        P_.bust(p, rng, x + e, y - e, z + 9, rng.randrange(2), rng.random() < 0.6)
    p.obj()
    p.box(x - 9, y - 9, z, 18, 18, 11, "#C8905A", K.wall_tex("brick", "#C8905A", 0, 0, z))
    p.box(x - 10, y - 10, z + 11, 20, 20, 2, "#8A5A3A")
    p.cast = True


class Love(I.Town):
    FIRST, ALSO = ("pond", "fair", "square"), ("shops", "homes", "shops", "plaza")

    def __init__(s, p, rng, name):
        super().__init__(p, rng, name, 0.0)
        s.night = False
        s.eve = name == "loveeve"
        s.signs = rng.sample(["ROSES", "CHOCO", "CARDS", "SWEETS", "CAFE", "GIFTS", "RINGS", "BAKERY", "FLOWERS", "CUPID", "HUGS", "CANDY", "DINNER", "TEA", "BOOKS", "CINEMA"], 16)
        s.fall = ["#FF8AB4", "#F0304A", "#FFFFFF"]

    def tree(s, x, y, z=2.2, kind=None, k=1.0):
        if kind is None and s.rng.random() < 0.6:
            return heart_tree(s.p, s.rng, x, y, z, 0.92 * k)
        K.tree(s.p, s.rng, x, y, z, s.rng.choice(["blossom", "blossom", "round"]), False, k)

    def dress(s):
        rng = s.rng
        o = K.outfit(rng)
        if rng.random() < 0.62:
            o["top"] = rng.choice(["#F0304A", "#FF7AA8", "#FFFFFF", "#D81E4A", "#FFB8D0", "#8A3A6A"])
        if o["cut"] == "topper":
            o["cut"] = "short"
        return o

    def folk(s, x, y, z=2.2, looks=(0, 1, 2, 3), poses=("walk", "walk", "stand", "wave")):
        """Often two at a time, with a heart between them."""
        rng, p = s.rng, s.p
        if rng.random() < I.THIN + 0.06:
            return
        lk = rng.choice(looks)
        r = rng.random()
        if r < 0.42:
            dx, dy = (6.4, 0) if lk in (0, 2) else (0, 6.4)
            ps = rng.choice(["stand", "walk", "stand"])
            for e in (-1, 1):
                K.person(p, rng, x + e * dx, y + e * dy, lk, ps, z, s.dress(), rng.choice([None, None, "bag", "ice"]) if e > 0 else None)
            if rng.random() < 0.32:
                heart(p, x, y, z + 47, 5.4, rng.choice(["#F0304A", "#FF5A8A"]))
            return
        K.person(p, rng, x, y, lk, rng.choice(poses), z, s.dress(), rng.choice([None, "phone", "bag", "drink"]))
        if r < 0.62:                                                          # a balloon on a string
            c = rng.choice(["#F0304A", "#FF5A8A", "#FFB0CC"])
            p.obj(False)
            p.box(x + 8, y - 4, z + 14, 0.9, 0.9, 27, "#FFFFFF")
            heart(p, x + 8, y - 4, z + 50, 7.6, c)
        elif r < 0.78:
            p.obj()
            bouquet(p, rng, K.At(p, x - 8, y - 8, 16, 16, lk, z), 14)

    def house(s, x, y, w, d, floors, look, shop=None, roof="flat"):
        rng, p = s.rng, s.p
        c = rng.choice(["#FFB0C8", "#F6D8C0", "#FF8AA8", "#FFFFFF", "#E8788A", "#C8A0E0", "#FFE0A8", "#A8D8E8", "#F0A0A0"])
        s.night = s.eve
        K.building(p, rng, x, y, w, d, floors, c, look, shop, roof=roof, night=s.eve, rc=rng.choice(["#D8405A", "#A84A6A", "#8A5A8A", "#E87A8A"]))
        z = 2 + 44 * floors + (0 if roof == "flat" else -3)
        o = 2 if roof == "flat" else 5
        p.obj()
        low = floors == 1 and shop
        for i in range(int((w + 2 * o) // 9) + 1) if not (low and look == 0) else ():
            heart_flat(p, x - o + 9 * i, y + d + o + 0.6, z - 2 - 1.6 * math.sin(math.pi * ((i % 3) / 3)), 1, 3.1, REDS[i % 4])
        for i in range(int((d + 2 * o) // 9) + 1) if not (low and look == 1) else ():
            heart_flat(p, x + w + o + 0.6, y - o + 9 * i, z - 2 - 1.6 * math.sin(math.pi * ((i % 3) / 3)), 2, 3.1, REDS[(i + 1) % 4])
        if roof == "flat" and rng.random() < 0.3 and min(w, d) > 40:          # a great heart on the roof
            heart(p, x + w / 2, y + d / 2, 2 + 44 * floors + 24, 17, rng.choice(["#F0304A", "#FF5A8A"]))

    def pond(s, x, y):
        p, rng = s.p, s.rng
        I._lawn(p, s.th, x, y, 128, 128)
        k, k2, k3 = p.col("#6AC8F0"), p.col("#C8F0FF"), p.col("#FFFFFF")
        p.obj(False)

        def tex(f, u, v, col, s_):
            a, b = (u + 0.5 - x - 64) / 54, (v + 0.5 - y - 64) / 54             # a pond like a heart, its point towards us
            q, r = (a - b) * D45, -(a + b) * D45 + 0.12
            m = (q * q + (r * 1.06 - 0.62 * np.sqrt(np.abs(q) + 1e-6)) ** 2)
            w = np.where(((u + 2 * np.round(np.sin(v * 0.5)).astype(int) + (v // 6) * 5) % 17 < 3), k2, k)
            return np.where(f == 0, np.where(m < 0.72, w, np.where(m < 0.86, k3, -1)), -1)
        p.box(x + 2, y + 2, 0, 124, 124, 3.3, "#6AC8F0", tex)
        for a, b, lk in ((50, 40, 1), (78, 72, 0), (38, 76, 1)):
            swan(p, rng, x + a, y + b, 2.6, lk)
        for a, b in ((14, 14), (112, 20), (18, 112), (60, 8), (8, 58)):
            s.tree(x + a, y + b, 3)
        for q in range(12):
            for a, b in ((x + 8 + 10 * q, y + 122), (x + 122, y + 8 + 10 * q)):
                rose(p, a + rng.uniform(-2, 2), b + rng.uniform(-2, 2), 3, rng.choice(REDS))
        K.bench(p, x + 92, y + 104, 0, "#F0506E", 3)
        for e in (0, 1):
            K.person(p, rng, x + 100 + 11 * e, y + 110, 0, "sit", 12, s.dress())
        heart(p, x + 106, y + 110, 52, 5)
        s.folk(x + 112, y + 74, 3, (3, 0))

    def fair(s, x, y):
        """Stalls with flowers and sweets."""
        p, rng = s.p, s.rng
        p.obj(False)
        p.box(x, y, 0, 128, 128, 2.8, "#FFE8EE", lambda f, u, v, col, s_: np.where((f == 0) & ((u // 8 + v // 8) % 2 == 0), s_.col("#FFC8D8"), col))
        T_ = rng.sample(["ROSES", "CHOCO", "CARDS", "TULIPS", "KISSES", "CAKES", "TEDDYS", "CANDY"], 4)
        for i in range(2):
            for j in range(2):
                P_.stall(p, rng, x + 10 + 60 * i, y + 6 + 64 * j, 0, T_[2 * j + i], 2.8, rng.choice(["#F0304A", "#FF6A9A", "#D8407A"]), "#FFFFFF", goods=REDS)
        for i in range(5):
            s.folk(x + 16 + 23 * i, y + 48 + rng.uniform(-3, 5), 2.8, (2, 2, 0, 1))
            s.folk(x + 16 + 23 * i, y + 112 + rng.uniform(-3, 5), 2.8, (2, 2, 0, 1))
        for q in range(3):
            K.plant(p, rng, x + 56 + 4 * q, y + 20 + 9 * q, 2.8, "#FFFFFF")

    def square(s, x, y):
        """A great heart on a stand, and somebody who asks a question before it."""
        p, rng = s.p, s.rng
        p.obj(False)
        p.box(x, y, 0, 128, 128, 2.8, "#FFF0F4", lambda f, u, v, col, s_: np.where((f == 0) & ((np.hypot(u + 0.5 - x - 58, v + 0.5 - y - 58) // 9) % 2 == 0), s_.col("#FFCCD8"), col))
        p.obj()
        p.tube(x + 50, y + 50, 2.8, 26, 7, "#FFFFFF")
        p.tube(x + 50, y + 50, 9.8, 18, 6, "#FFE0E8")
        heart(p, x + 50, y + 50, 58, 40, "#F0304A")
        for q in range(18):
            a = q * TAU / 18
            rose(p, x + 50 + 31 * math.cos(a), y + 50 + 31 * math.sin(a), 2.8, REDS[q % 5], 7)
        a, b = x + 92, y + 92                                                 # the question
        o = s.dress()
        K.person(p, rng, a + 9, b - 9, 0, "wave", 2.8, s.dress())
        K.person(p, rng, a - 4, b + 9, 2, "stand", -4.5 + 2.8, o)
        heart(p, a + 2, b + 1, 52, 6)
        for a, b in ((14, 14), (114, 16), (14, 114)):
            s.tree(x + a, y + b, 2.8)
        for q in range(4):
            s.folk(x + 24 + 26 * q, y + 116, 2.8, (2, 3, 1))
            s.folk(x + 116, y + 34 + 22 * q, 2.8, (3, 2, 0))


def _over_love(p, rng, w, h):
    n = 2 if w * h < 260000 else 3
    S = []
    for _ in range(80):
        if len(S) >= n:
            break
        a, b, z = rng.uniform(50, w - 50), rng.uniform(100, h * 0.55), rng.choice([170, 200, 230])
        if any(math.hypot(a - q[0], b - q[1]) < 190 for q in S):
            continue
        S.append((a, b))
        sx, sy = a - p.ox, b - p.oy + z
        balloon(p, rng, sy + sx / 2, sy - sx / 2, z, rng.choice([26, 30, 34]))


# ---------------------------------------------------------------- St Patrick's Day
def pot(p, x, y, z, k=1.0):
    p.obj()
    for i in range(3):
        a = i * TAU / 3 + 0.4
        p.tube(x + 7 * k * math.cos(a), y + 7 * k * math.sin(a), z, 2 * k, 4 * k, "#22242E")
    p.ball(x, y, z + 11 * k, 13 * k, 13 * k, 10 * k, "#2E3040", cut=lambda X, Y, Z: Z < z + 17 * k)
    p.tube(x, y, z + 16 * k, 12.4 * k, 3 * k, "#3A3C50")
    for i in range(int(60 * k)):
        r = 11 * k * math.sqrt((i + 0.5) / (60 * k))
        a = i * 2.39996
        q = z + 18.5 * k + 7 * k * (1 - (r / (11.5 * k)) ** 2)
        p.ball(x + r * math.cos(a), y + r * math.sin(a), q, 2.4, 2.4, 1.6, "#FFC82E" if i % 4 else "#FFE88A", shine=i % 9 == 0)


def rainbow(p, x, y, z, R, w=None):
    """An arch of colours that stands across our view, (x, y) the middle of its foot."""
    p.obj()
    p.arch(x, y, z, R, w or R * 0.052 + 1.6, ["#F0384A", "#FF8A2E", "#FFD62E", "#4CC85A", "#3A9CF0", "#8A5AE0"])


def cloud(p, x, y, z, k=1.0):
    p.obj()
    for a, q, r in ((-13, 0, 9), (0, 5, 12), (13, 0, 9.5), (-5, -4, 9), (6, -4, 9)):
        p.ball(x + a * k * D45, y - a * k * D45, z + q * k, r * k, r * k, r * k * 0.86, "#FFFFFF", tones=(0.35, -0.25))
        p.plain.add(p.pid)


def clover(p, x, y, z, s=8, c="#22A84A", n=3, line=True):
    """Leaves like hearts round a middle, turned to us."""
    if line:
        p.obj()
    L = [((i + (0.5 if n == 4 else 0)) * TAU / n) for i in range(n)]
    p.emblem(x, y, z, s, [(0.62 * math.sin(a), 0.62 * math.cos(a), 0.6 if n == 3 else 0.54, a) for a in L], c, 1.0, 0.45)
    for q in range(6):
        t = q / 5
        u = s * 0.4 * t * t
        p.ball(x + u * D45, y - u * D45, z - s * 1.35 * t, s * 0.12, s * 0.12, s * 0.12, shade(c, -0.2))
        p.plain.add(p.pid)


def sheep(p, rng, x, y, z, look=1):
    p.obj()
    A = K.At(p, x - 8, y - 8, 16, 16, look, z)
    for a, b in ((3, 5), (3, 9), (10, 5), (10, 9)):
        A.box(a, b, 0, 1.8, 1.8, 4, "#33303A")
    for a, b, q, r in ((4, 8, 8, 4.6), (8, 5.4, 8.4, 4.4), (8, 10.4, 8.4, 4.4), (11, 8, 8.4, 4.4), (7, 8, 11, 4.4)):
        A.ball(a, b, q, r, r, r, "#FFFDF4")
        p.plain.add(p.pid)
    A.box(13, 5.8, 8, 5, 4.6, 5, "#33303A")
    A.ball(13.6, 8, 13.2, 2.6, 2.6, 2, "#FFFDF4")


def drum(p, rng, x, y, z, look):
    A = K.At(p, x - 8, y - 8, 16, 16, look, z)
    p.obj()
    a, b, _w, _d = A.xy(15.5, 8)
    p.tube(a, b, z + 9, 5.4, 8, "#FFFFFF", tex=lambda f, u, v, col, s: np.where((f > 0) & ((v - int(z) == 9) | (v - int(z) == 16)), s.col("#FFC82E"), np.where((f > 0) & ((u + v) % 6 < 2), s.col("#1FA04A"), col)))


class Luck(I.Town):
    FIRST, ALSO = ("gold", "fair", "green"), ("shops", "homes", "shops", "park")
    LEAD = "gold"

    def __init__(s, p, rng, name):
        super().__init__(p, rng, name, 0.0)
        s.signs = rng.sample(["LUCKY", "CLOVER", "BAKERY", "MUSIC", "BOOKS", "HATS", "GOLD", "STEW", "CAFE", "PIES", "TEA", "TOYS", "SHOES", "HARPS", "SODA", "GREEN"], 16)
        s.fall = ["#2EB85A", "#FFC82E", "#FFFFFF", "#FF9A3A"]
        s.on_parade = False

    def tree(s, x, y, z=2.2, kind=None, k=1.0):
        K.tree(s.p, s.rng, x, y, z, kind or s.rng.choice(["round", "round", "pine"]), False, k)

    def dress(s, all_=False):
        rng = s.rng
        o = K.outfit(rng)
        r = rng.random()
        if all_ or r < 0.72:
            o["top"] = rng.choice(GREENS)
        elif r < 0.82:
            o["top"] = rng.choice(["#FF9A3A", "#FFFFFF"])
        if all_ or rng.random() < 0.2:
            o.update(cut="topper", hat=rng.choice(["#1FA04A", "#16803A", "#2EB85A", "#2EB85A", "#FF9A3A", "#FFFFFF"]))
            if rng.random() < 0.4:
                o.update(beard=True, hair=rng.choice(["#F07A2A", "#D8542A"]))
        return o

    def folk(s, x, y, z=2.2, looks=(0, 1, 2, 3), poses=("walk", "walk", "stand", "wave")):
        rng, p = s.rng, s.p
        if rng.random() < I.THIN:
            return
        K.person(p, rng, x, y, rng.choice(looks), rng.choice(poses), z, s.dress(), rng.choice([None, None, "drink", "bag", "phone"]))
        r = rng.random()
        if r < 0.1:
            p.obj(False)
            p.box(x + 8, y - 4, z + 14, 0.9, 0.9, 27, "#FFFFFF")
            p.ball(x + 8, y - 4, z + 46, 6, 6, 7, rng.choice(["#2EB85A", "#FFFFFF", "#FF9A3A"])) if p.obj() else None
        elif r < 0.17:                                                        # a small clover on a stick
            p.obj(False)
            p.box(x + 6, y + 4, z + 14, 1.2, 1.2, 24, "#C8905A")
            clover(p, x + 6, y + 4, z + 44, 6)

    def house(s, x, y, w, d, floors, look, shop=None, roof="flat"):
        rng, p = s.rng, s.p
        c = rng.choice(["#F2E2C0", "#FFFFFF", "#8AC8A0", "#F6B870", "#5AA87A", "#E8785A", "#F6E0A0", "#8AB8D8", "#C8D8A8", "#D8604A"])
        K.building(p, rng, x, y, w, d, floors, c, look, shop, roof=roof, trim=rng.choice(["#FFFFFF", "#1E6A3E", "#FFF2D8"]), rc=rng.choice(["#2E7A52", "#5A6478", "#A8603A", "#3A8A5A"]))
        z = 2 + 44 * floors + (0 if roof == "flat" else -3)
        o = 2 if roof == "flat" else 5
        C = ("#22A84A", "#FFFFFF", "#FF9A3A")
        p.obj()
        low = floors == 1 and shop
        for i in range(int((w + 2 * o) // 7)) if not (low and look == 0) else ():                                # small flags along the eaves
            for q in range(3):
                p.box(x - o + 7 * i + q, y + d + o, z - 2 - 2 * q, 5 - 2 * q, 0.8, 2, C[i % 3])
                p.plain.add(p.pid)
        for i in range(int((d + 2 * o) // 7)) if not (low and look == 1) else ():
            for q in range(3):
                p.box(x + w + o, y - o + 7 * i + q, z - 2 - 2 * q, 0.8, 5 - 2 * q, 2, C[(i + 1) % 3])
                p.plain.add(p.pid)
        if roof == "flat" and rng.random() < 0.28 and min(w, d) > 40:
            p.obj()
            p.box(x + w / 2 - 1, y + d / 2 - 1, z + 5, 2, 2, 16, "#8A5A34")
            clover(p, x + w / 2, y + d / 2, z + 36, 14, "#22A84A", rng.choice([3, 4]))

    def gold(s, x, y):
        """Where the rainbow ends."""
        p, rng = s.p, s.rng
        I._lawn(p, s.th, x, y, 128, 128)
        s.ends = getattr(s, "ends", []) + [(x + 64, y + 64)]                   # those nearest the middle of the page come first
        p.obj(False)
        p.tube(x + 64, y + 64, 0, 40, 3.4, "#E8D8A0", tex=lambda f, u, v, col, s_: np.where((f == 0) & ((u // 6 + v // 6) % 2 == 0), s_.col("#D8C488"), col))
        pot(p, x + 70, y + 58, 3.4, 2.1)
        for _ in range(26):                                                   # gold that fell beside it
            a, r = rng.uniform(0, TAU), rng.uniform(32, 39)
            p.obj()
            p.tube(x + 64 + r * math.cos(a), y + 64 + r * math.sin(a), 3.4, 2.4, 1.2, "#FFC82E")
        for a, b in ((14, 14), (112, 14), (14, 112), (40, 10), (10, 42)):
            s.tree(x + a, y + b, 3)
        for q in range(4):
            a = -0.5 + q * (TAU / 4 + 1.0) / 3
            K.person(p, rng, x + 64 + 48 * math.cos(a), y + 64 + 48 * math.sin(a), rng.choice([2, 3]), rng.choice(["wave", "stand", "dance"]), 3, s.dress(q % 3 == 0))
        for a, b in ((28, 104), (100, 30), (24, 76)):
            sheep(p, rng, x + a, y + b, 3, rng.randrange(4))

    def green(s, x, y):
        """Green water, and dancers round it."""
        p, rng = s.p, s.rng
        I._lawn(p, s.th, x, y, 128, 128)
        p.obj(False)
        p.tube(x + 60, y + 60, 0, 48, 3.3, "#E8E0C8", tex=lambda f, u, v, col, s_: np.where((f == 0) & ((u % 8 == 0) | (v % 8 == 0)), s_.col("#D0C8AC"), col))
        n = len(p.cols)
        K.fountain(p, x + 60, y + 60, 3.3, 28)
        T_ = {"#4AB8E8": "#2EC85A", "#C8F4FF": "#B8FFC0", "#7AD4F4": "#6AE88A", "#D8F8FF": "#D0FFD8"}
        for i in range(n, len(p.cols)):                                       # the water is dyed for the day
            for a, b in T_.items():
                for k in (0, 0.24, -0.24):
                    if p.cols[i] == (shade(a, k) if k else a):
                        p.cols[i] = shade(b, k) if k else b
        p.ix.clear()
        for i, (c, l_) in enumerate(zip(p.cols, p.lit)):
            p.ix.setdefault((c, l_), i)
        for q in range(6):
            a = q * TAU / 6 + 0.4
            K.person(p, rng, x + 60 + 41 * math.cos(a), y + 60 + 41 * math.sin(a), rng.randrange(4), "dance", 3.3, s.dress(q % 2 == 0))
        for a, b in ((14, 14), (114, 14), (14, 114), (112, 110)):
            s.tree(x + a, y + b, 3)
        for q in range(3):                                                    # a band
            X, Y = x + 40 + 22 * q, y + 118
            K.person(p, rng, X, Y, 0, "stand", 3, s.dress(True), None if q == 1 else "phone")
            if q == 1:
                drum(p, rng, X, Y, 3, 0)
            else:
                p.obj()
                p.ball(X - 1, Y + 9, 16, 5, 2, 4, "#C86A2A")
                P_.beam(p, (X + 4, Y + 9, 18), (X + 13, Y + 9, 25), 0.9, "#6A3A22")

    def fair(s, x, y):
        p, rng = s.p, s.rng
        p.obj(False)
        p.box(x, y, 0, 128, 128, 2.8, "#E8F0D8", lambda f, u, v, col, s_: np.where((f == 0) & ((u // 8 + v // 8) % 2 == 0), s_.col("#CCE4B8"), col))
        T_ = rng.sample(["PIES", "STEW", "HATS", "LUCK", "SODA", "GOLD", "BREAD", "SHOES"], 4)
        for i in range(2):
            for j in range(2):
                P_.stall(p, rng, x + 10 + 60 * i, y + 6 + 64 * j, 0, T_[2 * j + i], 2.8, rng.choice(["#1FA04A", "#FF9A3A", "#2EB85A"]), "#FFFFFF", goods=["#2EB85A", "#FFC82E", "#FF9A3A", "#8AD86A"])
        for i in range(6):
            s.folk(x + 14 + 20 * i, y + 48 + rng.uniform(-3, 5), 2.8, (2, 2, 0, 1))
            s.folk(x + 14 + 20 * i, y + 112 + rng.uniform(-3, 5), 2.8, (2, 2, 0, 1))
        clover(p, x + 64, y + 58, 66, 15, "#22A84A", 4)
        p.obj()
        p.box(x + 63, y + 57, 2.8, 2, 2, 46, "#8A5A34")

    def cars(s, bx, by):
        """On the streets that run down to the left there is a parade today."""
        rng, p = s.rng, s.p
        if (int(by // 208) + int(bx // 208)) % 2:
            return super().cars(bx, by)
        L = I.P_ * 16
        q = 66
        while q < L - 14:
            k = rng.choice(["row", "drums", "float", "float", "flag", "gap"])
            if k == "gap":
                q += 26
                continue
            if k == "float" and q < L - 66:                                   # a wagon with something great on it
                p.obj()
                X, Y = bx + 8, by + q
                for a in (6, 38):
                    for b in (0, 27):
                        p.tube(X + b + 2, Y + a + 3, 0, 4, 5, "#22242E")
                p.box(X, Y, 4, 32, 50, 9, "#1FA04A", lambda f, u, v, col, s_: np.where((f > 0) & (v == 11), s_.col("#FFC82E"), np.where((f > 0) & (v < 8) & ((u // 4) % 2 == 0), s_.col("#FFFFFF"), col)))
                g = rng.choice(["pot", "hat", "clover"])
                if g == "pot":
                    pot(p, X + 16, Y + 24, 13, 1.15)
                elif g == "hat":
                    p.obj()
                    p.tube(X + 16, Y + 24, 13, 17, 3, "#2EB85A")
                    p.tube(X + 16, Y + 24, 16, 11, 5, "#22242E")
                    p.tube(X + 16, Y + 24, 21, 11, 16, "#2EB85A", r2=12.4)
                    p.box(X + 13, Y + 34.6, 16, 6, 1.4, 5, "#FFC82E")
                else:
                    clover(p, X + 16, Y + 22, 38, 15, "#2EB85A", 4)
                for a in (6, 26):
                    K.person(p, rng, X + a, Y + 43, 0, "wave", 13, s.dress(True))
                q += 62
                continue
            U = dict(top=rng.choice(["#FFFFFF", "#1FA04A", "#FF9A3A", "#FFFFFF"]), hat=rng.choice(["#1FA04A", "#FFFFFF", "#FF9A3A", "#16803A"]), legs=rng.choice(["#FFFFFF", "#22604E", "#33364A"]), dress=False)
            if U["top"] == U["hat"]:
                U["hat"] = "#1FA04A" if U["top"] != "#1FA04A" else "#FFFFFF"
            for i in range(3):                                                # each row in its own colours
                X, Y = bx + 11 + 13 * i, by + q
                if k == "flag" and i != 1:
                    continue
                K.person(p, rng, X, Y, 0, "walk" if k != "row" else rng.choice(["walk", "wave", "dance"]), 0, dict(s.dress(True), **U), None)
                if k == "drums":
                    drum(p, rng, X, Y, 0, 0)
                elif k == "flag":
                    p.obj()
                    p.box(X - 16, Y + 8, 0, 1.4, 1.4, 34, "#8A5A34")
                    p.box(X + 15, Y + 8, 0, 1.4, 1.4, 34, "#8A5A34")
                    from .pix import letters, picture, text_cells, width
                    t = rng.choice(["LUCKY", "GREEN", "PARADE"])
                    w = width(t)
                    cells = {(a + (32 - w) // 2, b + 3) for a, b in text_cells(t)}
                    p.box(X - 16, Y + 8.4, 22, 32, 1, 11, "#1FA04A", picture(p, 1, int(X - 16), 22, letters(cells, 32, 11), {"#": "#FFFFFF", ".": "#1FA04A"}))
            q += 28


def _over_luck(p, rng, w, h):
    L = []
    for x, y in getattr(p.town, "ends", []):                                  # a pot that we really see: nothing stands before it
        a, b = int(x - y + 12 + p.ox), int((x + y) / 2 - 30 + p.oy)
        if 24 < a < w - 24 and 40 < b < h - 12:
            L.append((0 if abs(p.D[b, a] - 30) < 14 else 1, len(L), x, y))
    if not L or min(L)[0]:                                                    # none to be seen: it stands over the roofs, from cloud to cloud
        R, z = min(170, w * 0.36), 150
        sx, sy = w / 2 - p.ox, h * 0.56 - p.oy + z
        x, y = sy + sx / 2, sy - sx / 2
        rainbow(p, x, y, z, R)
        for e in (-1, 1):
            u = e * (R - 24) * D45
            cloud(p, x + u + 9, y - u + 9, z + 4, 2.1)
        return
    _k, _n, x, y = min(L)
    a = x - y + p.ox
    R = min(200, max(120, w * 0.32))
    e = 1 if a < w / 2 else -1                                                # it goes over the longer side of the page
    w_, z = 6.6, 43                                                           # as wide as the mouth of the pot: it rises out of the gold
    x0, y0, q = x + 6 - 3, y - 6 - 3, (R - 3 * w_) * D45
    cx, cy = x0 + e * q, y0 - e * q
    rainbow(p, cx, cy, z, R, w_)
    cloud(p, cx + e * q + 9, cy - e * q + 9, z + 4, 2.0)
    p.cast = True


def _day(cls, rng, W, H, name, over):
    keep = I._CLASS[0]

    def make(p, r, n):
        t = cls(p, r, n)
        p.town = t
        return t
    I._CLASS[0] = make
    try:
        return I._town(rng, W, H, name, 0.0, 0, over=lambda p, w, h: over(p, rng, w, h))
    finally:
        I._CLASS[0] = keep


def pixel_love(rng, W, H, pal=None):
    name = rng.choice(["love", "love", "loveeve"])
    doc, p, done = _day(Love, rng, W, H, name, _over_love)
    title = f"Isometric Pixel Art Valentine's Day Town {'In The Evening ' if name == 'loveeve' else ''}With Couples, Heart Balloons, Flower Market, Swan Boats And Hearts, Cute 8 Bit Romantic City, Retro Game"
    return doc, _out("pixel_love", "Pixel Art Valentine's Day Town", title, ["Pixel Art Valentine Town", "8 Bit Romantic City", "Retro Game Love Scene"], "The town on Valentine's Day, in pixels.", ["isometric", "pixel art", "8 bit", "valentine", "valentines day", "love", "hearts", "couples", "romantic", "town", "retro game"], ["#F0304A", "#FF8AB4", "#FFDCE4"], I.THEMES[name][0])


def pixel_luck(rng, W, H, pal=None):
    doc, p, done = _day(Luck, rng, W, H, "luck", _over_luck)
    title = "Isometric Pixel Art St Patrick's Day Town With Parade, Rainbow, Pot Of Gold, Shamrocks And People In Green Hats, Festive 8 Bit City Street Scene, Retro Game"
    return doc, _out("pixel_luck", "Pixel Art St Patrick's Day Town", title, ["Pixel Art St Patrick's Parade", "8 Bit Lucky Town", "Retro Game Irish Festival"], "The town on St Patrick's Day, in pixels.", ["isometric", "pixel art", "8 bit", "st patricks day", "parade", "shamrock", "rainbow", "pot of gold", "lucky", "irish", "green", "retro game"], ["#1FA04A", "#FFC82E", "#FF9A3A"], I.THEMES["luck"][0])


STYLES = {"pixel_love": "Pixel art Valentine's Day town (isometric)", "pixel_luck": "Pixel art St Patrick's Day town (isometric)"}
GENERATORS = {"pixel_love": pixel_love, "pixel_luck": pixel_luck}
