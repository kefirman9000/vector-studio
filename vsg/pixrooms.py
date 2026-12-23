"""Furniture and rooms for isometric pixel scenes (see pix and pixkit)."""
import math

import numpy as np

from .pix import T, letters, mixc, picture, shade, text_cells, width
from .pixkit import CLOTH, At, bush, chair, lounger, outfit, parasol, person, pet, plant, tree, wall_tex


def sofa(p, x, y, look=0, c="#E8433A", S=44, z=0):
    p.obj()
    A = At(p, x, y, 18, S, look, z)
    A.box(0, 0, 1, 18, S, 5, shade(c, -0.2))
    n = max(1, round((S - 8) / 17))
    w = (S - 8) / n
    for i in range(n):
        A.box(4, 4 + i * w, 6, 14, w - 0.4, 4, shade(c, 0.12))
    A.box(0, 0, 6, 5, S, 14, c)
    A.box(0, 0, 6, 17, 4, 8, c)
    A.box(0, S - 4, 6, 17, 4, 8, c)


def table(p, x, y, w, d, c="#C8843A", z=0, h=12):
    p.obj()
    for a in (1, w - 3):
        for b in (1, d - 3):
            p.box(x + a, y + b, z, 2, 2, h - 2, shade(c, -0.3))
    p.box(x, y, z + h - 2, w, d, 2.4, c)


def rug(p, x, y, w, d, c="#8A4AD8", c2="#FFC82E", z=0.0, kind="ring"):
    p.obj(False)
    p.cast = False

    def tex(f, u, v, col, s):
        a, b = u - int(x), v - int(y)
        m = np.minimum(np.minimum(a, b), np.minimum(w - 1 - a, d - 1 - b))
        if kind == "ring":
            q = (m == 2) | (m == 3) | (m == 7)
        elif kind == "stripe":
            q = (a // 4) % 2 == 0
        elif kind == "check":
            q = (a // 6 + b // 6) % 2 == 0
        else:
            q = (abs(a % 16 - 8) + abs(b % 16 - 8)) < 5
        return np.where((f == 0) & q, s.col(c2), col)
    p.box(x, y, z, w, d, 0.6, c, tex)
    p.cast = True


def round_rug(p, x, y, r, c="#F062A8", c2="#FFFFFF"):
    p.obj(False)
    p.cast = False
    p.tube(x, y, 0, r, 0.6, c, tex=lambda f, u, v, col, s: np.where((f == 0) & ((np.hypot(u + 0.5 - x, v + 0.5 - y) // 4) % 2 == 0), s.col(c2), col))
    p.cast = True


def bed(p, rng, x, y, look=0, c="#2E9BE8", S=32, someone=False):
    p.obj()
    A = At(p, x, y, 46, S, look)
    wood = "#B87A44"
    A.box(0, 0, 0, 3, S, 20, wood)
    A.box(43, 0, 0, 3, S, 10, wood)
    A.box(3, 0, 2, 40, S, 5, shade(wood, -0.15))
    A.box(3, 1, 7, 40, S - 2, 4, "#FFFFFF")
    A.box(17, 0.4, 7, 26.4, S - 0.8, 5.4, c)
    A.box(14, 0.4, 7, 5, S - 0.8, 6.2, shade(c, 0.5))
    n = 2 if S > 26 else 1
    for i in range(n):
        A.box(4, 3 + i * (S / n - 1), 11, 8, S / n - 5, 3, "#F0F4FF")


def screen_desk(p, rng, x, y, look=0, c="#D8A868", night=False, sit=None):
    """A desk with a computer and a chair, 2 tiles wide; who sits there looks at the screen."""
    p.obj()
    A = At(p, x, y, 16, 32, look)
    A.box(0, 0, 0, 15, 2, 12, shade(c, -0.25))
    A.box(0, 20, 0, 15, 12, 12, shade(c, -0.12))
    A.box(0, 0, 12, 16, 32, 2, c)
    A.box(2, 14, 14, 3, 4, 2, "#3A3E50")
    A.box(3, 7, 16, 2, 18, 12, "#2A2C3A")
    A.show(5, 8, 17, 16, 10, ["bbbbbbbbbbbbbbbb", "bwwwbbbbbggggbbb", "bbbbbbbbbggggbbb", "bwwwwwbbbggggbbb", "bbbbbbbbbbbbbbbb", "brrrrbbyyyybbbbb", "brrrrbbyyyybwwwb", "brrrrbbyyyybbbbb", "bbbbbbbbbbbbbbbb", "bbbbbbbbbbbbbbbb"], {"b": "#2E6BE8", "w": "#FFFFFF", "g": "#5AE08A", "r": "#FF6A8A", "y": "#FFD24A", "base": "#2E6BE8"}, "bwgry", 0.4)
    A.box(9, 9, 14, 4, 12, 1, "#E8ECF4")
    A.tube(8, 28, 14, 1.8, 4, rng.choice(["#E8433A", "#FFC82E", "#FFFFFF"]))


def shelf(p, rng, x, y, look=0, S=32, H=44, kind="books", c="#A8683A"):
    p.obj()
    A = At(p, x, y, 9, S, look)
    A.box(0, 0, 0, 8, S, H, c)
    n = H // 12
    W_ = int(S - 4)
    rows = []
    cs = "abcdefg"
    for r in range(n):
        line = [["k"] * W_ for _ in range(10)]
        i = 0
        while i < W_ - 1:
            k = rng.choice(cs)
            w, h = (rng.choice([1, 2, 2, 3]), rng.choice([6, 7, 8])) if kind == "books" else (rng.choice([4, 5]), rng.choice([4, 6]))
            if rng.random() < 0.12:
                i += 2
                continue
            for a in range(w):
                for b in range(h):
                    if i + a < W_:
                        line[9 - b][i + a] = k
            i += w + (0 if kind == "books" else 1)
        rows += ["".join(q) for q in line] + ["w" * W_] * 2
    pal = {"k": shade(c, -0.5), "w": shade(c, 0.15), "a": "#E8433A", "b": "#2E9BE8", "c": "#FFC82E", "d": "#5CC24A", "e": "#F062A8", "f": "#FFFFFF", "g": "#8A4AD8", "base": c}
    A.show(8, 2, H - 2 - len(rows), W_, len(rows), rows, pal, thick=0.4)
    if rng.random() < 0.6:
        A.box(2, S * 0.3, H, 5, 6, 4, "#FFC82E")


def cabinet(p, rng, x, y, look=0, c=None):
    """An arcade machine."""
    c = c or rng.choice(["#E8433A", "#2E6BE8", "#FFC82E", "#8A4AD8", "#22A884", "#F062A8"])
    p.obj()
    A = At(p, x, y, 18, 16, look)
    A.box(0, 0, 0, 17, 16, 17, c)
    A.box(0, 0, 17, 11, 16, 25, c)
    A.box(0, 0, 38, 15, 16, 6, shade(c, 0.1))
    A.box(11, 1, 17, 6, 14, 2, "#2A2C3A")
    A.box(13, 4, 19, 1, 1, 3, "#FF4A4A")
    A.box(13, 9, 19, 2, 2, 1, "#FFE04A", None, True)
    k = rng.randrange(4)
    G = [["............", ".a.a.a.a.a..", "............", "..a.a.a.a.a.", "............", "......y.....", "............", "......y.....", ".....www....", "....wwwww..."],
         ["............", "..bbbbbbbb..", "..b......b..", "..b.yyyy.b..", "..b.y..y.b..", "..b.yy.y.b..", "..b......b..", "..bbbb.bbb..", "......r.....", "............"],
         [".....rr.....", "............", "..gggg......", "......gggg..", "............", "bb..........", "bbb....w....", "bbbb..www...", "bbbbbbbbbbbb", "bbbbbbbbbbbb"],
         ["............", ".gg.........", ".gg....rr...", "........rr..", "............", "..yyyy......", "bb......aa..", "bbb.y..aaa..", "bbbyy.aaarr.", "bbbbyaaaarrr"]][k]
    A.show(11, 2, 23, 12, 12, ["............"] + G + ["............"], {".": "#14122E", "a": "#5AF08A", "y": "#FFE04A", "w": "#FFFFFF", "b": "#4A8AFF", "r": "#FF5A7A", "g": "#5AE0E0", "base": "#14122E"}, ".aywbrg", 0.4)
    A.show(15, 1, 39, 14, 4, ["yyyyyyyyyyyyyy", "ywwywwywwywwyy", "ywwywwywwywwyy", "yyyyyyyyyyyyyy"], {"y": "#FF6AC0", "w": "#FFF6A0", "base": "#FF6AC0"}, "yw", 0.4)
    if A.front:
        A.show(17, 4, 6, 8, 5, ["kkkkkkkk", "koooooyk", "kokkkook", "koooyook", "kkkkkkkk"], {"k": "#2A2C3A", "o": "#6A7088", "y": "#FFE04A", "base": "#2A2C3A"}, thick=0.4)


def vending(p, rng, x, y, look=0, c=None):
    c = c or rng.choice(["#E8433A", "#2E9BE8", "#22A884"])
    p.obj()
    A = At(p, x, y, 14, 18, look)
    A.box(0, 0, 0, 14, 18, 40, c)
    rows = []
    for r in range(4):
        cs = "".join(rng.choice("abcd") for _ in range(4))
        for q in range(5):
            rows.append("g" + ("".join(k * 2 + "g" for k in cs) if q < 4 else "g" * 12))
    A.show(14, 2, 14, 13, 22, rows + ["ggggggggggggg"] * 2, {"g": "#DFF8FF", "a": "#FF5A5A", "b": "#FFC82E", "c": "#4AC06A", "d": "#5A7AF0", "base": "#DFF8FF"}, "gabcd", 0.4)
    A.show(14, 3, 5, 12, 5, ["k" * 12] * 5, {"k": "#22242E", "base": "#22242E"}, thick=0.4)


def jukebox(p, x, y, look=0):
    p.obj()
    A = At(p, x, y, 13, 20, look)
    A.box(0, 0, 0, 12, 20, 24, "#A8432E")
    A.box(0, 2, 24, 12, 16, 7, "#FFC82E")
    A.box(0, 5, 31, 12, 10, 4, "#FF6AC0")
    A.show(12, 2, 3, 16, 26, ["rrrrrrrrrrrrrrrr"] + ["ryyyyyyyyyyyyyyr"] * 2 + ["ryccccccccccccyr"] * 8 + ["ryyyyyyyyyyyyyyr"] * 2 + ["rgbgbgbgbgbgbgbr"] * 3 + ["rrrrrrrrrrrrrrrr"] + ["rokokokokokokokr"] * 8 + ["rrrrrrrrrrrrrrrr"], {"r": "#7A2A1E", "y": "#FFE27A", "c": "#8AF0E8", "g": "#5AE08A", "b": "#FF6AC0", "o": "#D8984A", "k": "#5A2A1E", "base": "#7A2A1E"}, "ycgb", 0.4)


def speaker(p, x, y, look=0, H=34):
    p.obj()
    A = At(p, x, y, 14, 16, look)
    A.box(0, 0, 0, 13, 16, H, "#2E2C3E")
    ring = ["  oooo  ", " oggggo ", "oggkkggo", "ogkwwkgo", "ogkwwkgo", "oggkkggo", " oggggo ", "  oooo  "]
    A.show(13, 4, 4, 8, 8, ring, {"o": "#6A6E88", "g": "#4A4C62", "k": "#1E1C2A", "w": "#8A90B0", " ": "#2E2C3E", "base": "#2E2C3E"}, thick=0.4)
    A.show(13, 4, 17, 8, 8, ring, {"o": "#6A6E88", "g": "#4A4C62", "k": "#1E1C2A", "w": "#8A90B0", " ": "#2E2C3E", "base": "#2E2C3E"}, thick=0.4)


def dj(p, rng, x, y, look=0, o=None):
    A = At(p, x, y, 32, 48, look)
    a, b, _w, _d = A.xy(8, 24)
    person(p, rng, a, b, look, "dance", 0, o)
    p.obj()
    A.box(16, 0, 0, 14, 48, 17, "#2A2648")
    A.box(15, -1, 17, 16, 50, 2, "#4A4670")
    for q in (10, 38):
        A.tube(23, q, 19, 6, 1.4, "#1E1C2A")
        A.tube(23, q, 20.4, 2, 0.4, "#FF6AC0")
    A.box(18, 19, 19, 10, 10, 2, "#8A90B0")
    rows = []
    for j in range(13):
        rows.append("".join("abcdef"[(i // 4 + (0 if (13 - j) <= 3 + (i // 4 * 5) % 9 else 9)) % 6] if (13 - j) <= 3 + (i // 4 * 5) % 9 and i % 4 != 3 else "." for i in range(44)))
    A.show(30, 2, 2, 44, 13, rows, {".": "#16142A", "a": "#FF4A8A", "b": "#FFC82E", "c": "#5AF08A", "d": "#4AC8FF", "e": "#B06AFF", "f": "#FF8A3A", "base": "#16142A"}, "abcdef", 0.4)


def counter(p, x, y, w, d, c="#A8683A", top="#F2E8D8", z=0, h=17, tex=None):
    p.obj()
    p.box(x, y, z, w, d, h, c, tex or wall_tex("plank", c, 0, 0, z))
    p.box(x - 1, y - 1, z + h, w + 2, d + 2, 2, top)


def stool(p, x, y, c="#E8433A", z=0, h=11):
    p.obj()
    p.tube(x, y, z, 3.6, 1, "#6A7088")
    p.tube(x, y, z + 1, 1, h - 2, "#B8BED0")
    p.tube(x, y, z + h - 1, 4.4, 2.4, c)


def fridge(p, x, y, look=0, c="#8AE0D0"):
    p.obj()
    A = At(p, x, y, 15, 16, look)
    A.box(0, 0, 0, 14, 16, 40, c)
    A.box(14, 0, 1, 1, 16, 24, shade(c, 0.12))
    A.box(14, 0, 26, 1, 16, 13, shade(c, 0.12))
    A.box(15, 2, 14, 1, 1.4, 8, "#FFFFFF")
    A.box(15, 2, 28, 1, 1.4, 6, "#FFFFFF")


def stove(p, x, y, look=0):
    p.obj()
    A = At(p, x, y, 15, 16, look)
    A.box(0, 0, 0, 14.6, 16, 17, "#F2F2F6")
    A.show(14.6, 2, 3, 12, 8, ["k" * 12, "k" + "o" * 10 + "k", "k" + "o" * 10 + "k", "k" + "y" * 10 + "k", "k" + "y" * 10 + "k", "k" + "r" * 10 + "k", "k" * 12, "k" * 12], {"k": "#3A3E50", "o": "#7A3A2A", "y": "#FFA03A", "r": "#FF6A2A", "base": "#3A3E50"}, "yr", 0.4)
    A.box(0, 0, 17, 2, 16, 5, "#D8DCE8")
    for a, b in ((5, 4), (5, 11), (11, 4), (11, 11)):
        A.tube(a, b, 17, 2.4, 0.6, "#3A3E50")
    A.tube(6, 11, 17.6, 3.2, 5, "#E8433A")


def tv(p, x, y, look=0, S=32, rows=None):
    p.obj()
    A = At(p, x, y, 12, S, look)
    A.box(0, 0, 0, 12, S, 9, "#6A4A3A")
    A.box(5, 3, 9, 3, S - 6, 19, "#22242E")
    w = S - 8
    pic = ["".join("sssyyssssswwwssssssssssssssssss"[(i + j) % 30] if j < 8 else "g" if j > 8 + abs(i - w // 2) // 3 else "m" for i in range(w)) for j in range(16)]
    A.show(8, 4, 11, w, 16, rows or pic, {"s": "#5AB8F0", "y": "#FFE04A", "w": "#FFFFFF", "g": "#3FAE49", "m": "#FF8A5A", "base": "#22242E"}, "sywgm", 0.4)


def pool_table(p, x, y, look=0):
    p.obj()
    w, d = (52, 30) if look == 0 else (30, 52)
    for a in (3, w - 7):
        for b in (3, d - 7):
            p.box(x + a, y + b, 0, 4, 4, 9, "#6A3A22")
    p.box(x, y, 9, w, d, 6, "#8A4A2A")
    p.box(x + 3, y + 3, 15, w - 6, d - 6, 0.2, "#22A06A")
    for a, b, q, r in ((0, 0, w, 3), (0, d - 3, w, 3), (0, 0, 3, d), (w - 3, 0, 3, d)):
        p.box(x + a, y + b, 15, q, r, 2, "#A85A34")
    for i, c in enumerate(("#FFC82E", "#E8433A", "#2E6BE8", "#FFFFFF", "#8A4AD8", "#22242E")):
        p.ball(x + 9 + (i * 13) % (w - 18), y + 8 + (i * 7) % (d - 16), 16.6, 1.6, 1.6, 1.6, c)


def bath(p, x, y, look=0, someone=None, rng=None):
    p.obj()
    A = At(p, x, y, 40, 20, look)
    X, Y, w, d = A.xy(0, 0, 40, 20)
    if someone:
        a, b, _q, _r = A.xy(10, 10)
        person(p, rng, a, b, look, "stand", -7, someone)
        p.obj()
    water = lambda f, u, v, col, s: np.where((f == 0) & (u >= X + 2) & (u < X + w - 2) & (v >= Y + 2) & (v < Y + d - 2), np.where((u * 3 + v * 5) % 11 < 4, s.col("#FFFFFF"), s.col("#AEEBFF")), col)
    p.box(X, Y, 1, w, d, 13, "#FFFFFF", water)


def piano(p, x, y, look=0, c="#33304A"):
    p.obj()
    A = At(p, x, y, 17, 34, look)
    A.box(0, 0, 0, 9, 34, 28, c)
    A.box(9, 0, 12, 7, 34, 3, c)
    A.box(9, 2, 15, 6, 30, 0.8, "#FFFFFF", lambda f, u, v, col, s: np.where((f == 0) & (((u if look in (0, 2) else v) % 3) == 0), s.col("#22242E"), col))
    A.box(12, 1, 0, 3, 3, 12, c)
    A.box(12, 30, 0, 3, 3, 12, c)
    A.box(9, 8, 20, 0.6, 16, 7, "#FFFFFF")


def aquarium(p, rng, x, y, look=0, S=32):
    p.obj()
    A = At(p, x, y, 13, S, look)
    A.box(0, 0, 0, 13, S, 12, "#5A4636")
    A.box(0, 0, 12, 13, S, 18, "#4AC0F0")
    w = int(S)
    R = [["w"] * w for _ in range(17)]
    for i in range(w):
        for j in range(14, 17):
            R[j][i] = "y"
        if i % 7 in (2, 3):
            for j in range(14 - (i * 5) % 6 - 3, 14):
                R[j][i] = "g"
    for q in range(5):
        i, j, k = rng.randrange(2, w - 7), 2 + (q * 3) % 10, rng.choice("orp")
        for a, b in ((1, 0), (2, 0), (3, 0), (0, -1), (0, 1), (2, 1), (2, -1), (1, 1), (1, -1)):
            if 0 <= j + b < 17:
                R[j + b][i + a] = k
    A.show(13, 0, 13, w, 17, ["".join(q) for q in R], {"w": "#5ACCF6", "y": "#F2D88A", "g": "#3FAE49", "o": "#FF8A2A", "r": "#FF5A8A", "p": "#FFE04A", "base": "#5ACCF6"}, "wygorp", 0.4)
    A.box(-0.5, -0.5, 30, 14, S + 1, 2, "#33364A")


def treadmill(p, rng, x, y, look=0):
    A = At(p, x, y, 32, 16, look)
    p.obj()
    A.box(0, 1, 0, 28, 14, 4, "#4A4E62", None)
    A.box(1, 3, 4, 25, 10, 0.4, "#22242E")
    for b in (1, 13):
        A.box(26, b, 4, 2, 2, 18, "#B8BED0")
    A.box(24, 1, 22, 5, 14, 4, "#33364A")
    a, b, _w, _d = A.xy(13, 8)
    o = outfit(rng)
    person(p, rng, a, b, look, "walk", 4, o)


def weights(p, x, y, look=0):
    p.obj()
    A = At(p, x, y, 14, 34, look)
    for b in (4, 27):
        A.box(5, b, 0, 3, 3, 20, "#6A7088")
    A.box(5.5, -2, 20, 2, 38, 2, "#D8DCE8")
    for b in (-3, 0, 31, 34):
        a, q, _w, _d = A.xy(6.5, b)
        A.box(2, b, 16.5, 9, 2.4, 9, "#33364A")
    A.box(0, 12, 0, 14, 10, 8, "#E8433A")


# ---------------------------------------------------------------- a room
FLOORS = ["check", "wood", "tile", "carpet", "diamond", "plain", "wood", "check"]


def floor_tex(kind, c, c2):
    d = shade(c, -0.12)

    def tex(f, u, v, col, s):
        a, b = u // T, v // T
        if kind == "check":
            q = (a + b) % 2 == 0
            r = np.where(q, s.col(c2), col)
        elif kind == "wood":
            q = v // 5
            r = np.where((v % 5 == 0) | ((u + q * 23) % 40 == 0), s.col(d), np.where((q * 7 + (u + q * 23) // 40 * 3) % 5 == 0, s.col(shade(c, 0.08)), col))
        elif kind == "tile":
            r = np.where((u % 8 == 0) | (v % 8 == 0), s.col(d), np.where((u // 8 * 5 + v // 8 * 3) % 7 == 0, s.col(c2), col))
        elif kind == "carpet":
            r = np.where((u + v) % 2 == 0, np.where((u // 4 + v // 4) % 2 == 0, s.col(shade(c, 0.06)), col), col)
            r = np.where((u % T == 0) | (v % T == 0), s.col(d), r)
        elif kind == "diamond":
            r = np.where(abs(u % T - 8) + abs(v % T - 8) < 5, s.col(c2), np.where((u % T == 0) | (v % T == 0), s.col(d), col))
        elif kind == "grass":
            r = np.where((u * 7 + v * 13 + (u * v) % 5) % 19 == 0, s.col(shade(c, 0.2)), np.where((a + b) % 2 == 0, s.col(shade(c, -0.05)), col))
        elif kind == "sand":
            r = np.where((u * 11 + v * 17 + (u * v) % 7) % 31 == 0, s.col(d), col)
        else:
            r = np.where((u % T == 0) | (v % T == 0), s.col(d), col)
        return np.where(f == 0, r, col)
    return tex


def paper_tex(kind, c, c2, h, z=0):
    def tex(f, u, v, col, s):
        w = v - z
        k = np.where(f == 1, s.col(c2), s.col(shade(c2, -0.16)))
        if kind == "stripes":
            r = np.where((u // 4) % 2 == 0, k, col)
        elif kind == "half":
            r = np.where(w < h * 0.42, k, col)
        elif kind == "dots":
            r = np.where(((u + 4 * ((w // 8) % 2)) % 8 < 2) & (w % 8 < 2), k, col)
        elif kind == "brick":
            q = w // 4
            r = np.where((w % 4 == 0) | ((u + 4 * (q % 2)) % 8 == 0), k, col)
        elif kind == "zig":
            r = np.where((w + abs(u % 12 - 6)) % 12 < 3, k, col)
        else:
            r = col
        r = np.where(w < 4, np.where(f == 1, s.col("#FFFFFF"), s.col("#D4D0E0")), r)
        r = np.where(w == 4, np.where(f == 1, s.col(shade(c, -0.3)), s.col(shade(c, -0.42))), r)
        return np.where(f > 0, r, col)
    return tex


class Room:
    """nx x ny tiles with two walls behind; things take tiles, so nothing stands in anything else."""

    def __init__(s, p, rng, x, y, nx, ny, look, z=0, wall=62, slab=8):
        s.p, s.rng, s.x, s.y, s.nx, s.ny, s.h = p, rng, x, y, nx, ny, wall
        s.used = set()
        fk, fc, fc2, wk, wc, wc2 = look
        W, D = nx * T, ny * T
        p.obj()
        p.box(x - 5, y - 5, z - slab, W + 5, D + 5, slab, fc, floor_tex(fk, fc, fc2))
        if wall:
            p.obj()
            t = paper_tex(wk, wc, wc2, wall, z)
            wt = (shade(wc, 0.45), wc, shade(wc, -0.16))
            p.box(x - 5, y - 5, z, W + 5, 5, wall, wt, t)
            p.box(x - 5, y, z, 5, D, wall, wt, t)
        s.on1 = []                                                            # what hangs on the walls: free stretches
        s.wc = wc

    def take(s, i, j, w=1, d=1, test=False):
        c = {(a, b) for a in range(i, i + w) for b in range(j, j + d)}
        if any(not (0 <= a < s.nx and 0 <= b < s.ny) for a, b in c) or c & s.used:
            return False
        if not test:
            s.used |= c
        return True

    def at(s, i, j):
        return s.x + i * T, s.y + j * T

    def spot(s, w=1, d=1, near=None):
        L = [(i, j) for i in range(s.nx) for j in range(s.ny) if s.take(i, j, w, d, True)]
        return s.rng.choice(L) if L else None

    def hang(s, side, m, z, w, rows, pal, shine=(), frame=None, thick=1.0):
        """A picture on a wall: side 0 the wall behind on the right (its face looks down left), 1 the one on the left. m: its middle."""
        p = s.p
        h = len(rows)
        if z and z + h + 2 > s.h:
            z = s.h - h - 2
        if s.h < 20 or z < 0:
            return
        if side == 0:
            X = int(s.x + m - w / 2)
            if frame:
                p.box(X - 1, s.y, z - 1, w + 2, thick, h + 2, frame)
            p.box(X, s.y, z, w, thick + (0.5 if frame else 0), h, pal["base"], picture(p, 1, X, z, rows, pal, shine))
        else:
            Y = int(s.y + m - w / 2)
            if frame:
                p.box(s.x, Y - 1, z - 1, thick, w + 2, h + 2, frame)
            p.box(s.x, Y, z, thick + (0.5 if frame else 0), w, h, pal["base"], picture(p, 2, Y + w - 1, z, rows, pal, shine))

    def door(s, side, k, c="#E8433A"):
        """A door in a wall at tile k; its tile stays free."""
        rows = ["f" * 18] + ["f" + "d" * 16 + "f" for _ in range(39)]
        for a in (6, 24):
            for j in range(a, a + 13):
                rows[j] = "ff"[0] + "dd" + ("e" * 12) + "dd" + "f"
        rows[22] = "f" + "d" * 13 + "kk" + "d" + "f"
        s.hang(side, (k + 0.5) * T, 0, 18, rows, {"f": "#FFFFFF", "d": c, "e": shade(c, -0.18), "k": "#FFE04A", "base": c})
        s.used.add((k, 0) if side == 0 else (0, k))

    def window(s, side, m, w=26, h=24, view="day", z=24):
        rows = []
        for j in range(h):
            r = ""
            for i in range(w):
                if i in (0, w - 1, w // 2) or j in (0, h - 1):
                    r += "#"
                elif view == "night":
                    r += "y" if (i * 7 + j * 13) % 37 == 0 else ("b" if j > h - 4 - (i // 4 * 5) % 9 else "n")
                    if r[-1] == "b" and (i * 3 + j * 5) % 7 == 0:
                        r = r[:-1] + "y"
                else:
                    r += "g" if j > h - 5 - (i // 5 * 3) % 4 else "w" if 5 <= j <= 7 and i % 11 in (3, 4, 5, 6) else "s"
            rows.append(r)
        s.hang(side, m, z, w, rows, {"#": "#FFFFFF", "s": "#7ACCF4", "w": "#FFFFFF", "g": "#5CC24A", "n": "#1E1C4A", "b": "#3A3478", "y": "#FFE27A", "base": "#FFFFFF"}, "nby" if view == "night" else "", None, 1.6)

    def words(s, side, m, z, text, c, bg="#1E1C36", big=True, shine=True):
        w = width(text, big) + 6
        h = 13 if big else 11
        cells = {(i + 3, j + 3) for i, j in text_cells(text, big)}
        s.hang(side, m, z, w, letters(cells, w, h), {"#": c, ".": bg, "base": bg}, "#" if shine else "", c, 1.4)

    def art(s, side, m, z, k=None):
        rng = s.rng
        k = k or rng.choice(["sun", "face", "bars", "alien", "heart", "hills"])
        P = {"sun": ["ssssssssssss", "sssssyysssss", "ssssyyyyssss", "sssyyyyyysss", "ssssyyyyssss", "bbbbbyybbbbb", "bbwbbbbbwbbb", "bbbbbwbbbbbb", "bbbbbbbbbbbb"], "bars": ["rrrbbbbbyyyy", "rrrbbbbbyyyy", "rrrwwwwwyyyy", "wwwwwwwwwwww", "bbbbwrrrrrrr", "bbbbwrrrrrrr", "bbbbwwwwwyyy", "bbbbwwwwwyyy", "bbbbwwwwwyyy"],
             "alien": ["nnngggggnnnn", "nnggggggnnnn", "nnggggggnnnn", "nnkkggkknnnn", "nnnkggknnnnn", "nnnggggnnnnn", "nnnnggnnnnnn", "nnnggggnnnnn", "nnggggggnnnn"], "heart": ["wwwwwwwwwwww", "wwrrwwwrrwww", "wrrrrwrrrrww", "wrrrrrrrrrww", "wwrrrrrrrwww", "wwwrrrrrwwww", "wwwwrrrwwwww", "wwwwwrwwwwww", "wwwwwwwwwwww"],
             "face": ["yyyyyyyyyyyy", "yykkkkkkkyyy", "yykwwwwwkyyy", "yywkwwwkwyyy", "yywwwwwwwyyy", "yywwrrrwwyyy", "yyywwwwwyyyy", "yybbbbbbbyyy", "ybbbbbbbbbyy"], "hills": ["oooooooooooo", "ooooyyoooooo", "ooooyyoooooo", "ooooooooggoo", "ooggooogggoo", "oggggoggggoo", "gggggggggggo", "ggggbbgggggg", "gggbbbbggggg"]}[k]
        s.hang(side, m, z, 12, P, {"s": "#FF9A5A", "y": "#FFE04A", "b": "#2E6BE8", "w": "#FFFFFF", "r": "#E8433A", "g": "#5CC24A", "k": "#22242E", "n": "#8A4AD8", "o": "#FFB0A0", "base": "#FFFFFF"}, (), rng.choice(["#FFFFFF", "#33364A", "#FFC82E", "#A8683A"]))

    def fill(s, al=0.0, share=0.42):
        """Small groups of furniture where the floor would lie empty."""
        rng, p = s.rng, s.p
        for _ in range(12):
            if len(s.used) > share * s.nx * s.ny:
                break
            k = rng.choice(["lounge", "lounge", "table", "green", "round"])
            w, d = {"lounge": (3, 2), "table": (3, 1), "green": (1, 1), "round": (2, 2)}[k]
            q = s.spot(w, d)
            if not q:
                continue
            s.take(*q, w, d)
            a, b = s.at(*q)
            c = rng.choice(CLOTH[:9])
            if k == "lounge":
                rug(p, a + 1, b + 1, 46, 30, mixc(c, "#FFFFFF", 0.35), "#FFFFFF", 0, rng.choice(["ring", "stripe", "check"]))
                sofa(p, a + 2, b + 2, 1, c, 27)
                sofa(p, a + 28, b + 2, 3, c, 27)
                if rng.random() < 0.8:
                    person(p, rng, a + 9, b + 15, 1, "sit", 10, outfit(rng, rng.random() < al))
                if rng.random() < 0.6:
                    person(p, rng, a + 39, b + 15, 3, "sit", 10, outfit(rng, rng.random() < al))
            elif k == "table":
                from .pixkit import cafe_table
                cafe_table(p, rng, a + 24, b + 8, 0, True, c)
            elif k == "green":
                plant(p, rng, a + 8, b + 8, big=True)
            else:
                round_rug(p, a + 16, b + 16, 15, c)
                p.obj()
                p.tube(a + 16, b + 16, 0.6, 8, 5, "#C8843A")
                pet(p, rng, a + 26, b + 24, rng.randrange(2), rng.choice(["cat", "dog"]))

    def crowd(s, n, poses=("stand", "stand", "walk", "wave"), alien=0.0, hold=0.4, looks=(0, 1, 0, 1, 2, 3), hats=None):
        rng = s.rng
        out = []
        for _ in range(n):
            q = s.spot()
            if not q:
                break
            s.take(*q)
            x, y = s.at(*q)
            o = outfit(rng, rng.random() < alien)
            if hats:
                o.update(hats)
            h = rng.choice(["phone", "drink", "bag", "ice", "drink"]) if rng.random() < hold else None
            ps = rng.choice(poses)
            person(s.p, rng, x + 8 + rng.uniform(-1.5, 1.5), y + 8 + rng.uniform(-1.5, 1.5), rng.choice(looks), ps, 0, o, h if ps != "dance" else None)
            out.append((x + 8, y + 8))
        return out


def _c(rng, *L):
    return rng.choice(L)


def lobby(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("check", "#F2E2C0", "#D8553A", "stripes", "#F6C85A", "#F2B83A"), ("diamond", "#E8F0F4", "#3E6AD8", "half", "#8AD0E8", "#4A8AC8"), ("check", "#FFF2E0", "#22A884", "dots", "#F6A0B8", "#FFD0DC")))
    c = _c(rng, "#E8433A", "#2E6BE8", "#22A884", "#8A4AD8")
    R.words(0, nx * 8, 42, _c(rng, "HOTEL", "WELCOME", "LOBBY") if nx > 5 else "HI", "#FFE27A", "#4A1E2E")
    k = (nx - 4) // 2
    R.take(k, 0, 4, 3)
    X, Y = R.at(k, 0)
    person(p, rng, X + 20, Y + 9, 0, "stand")
    person(p, rng, X + 44, Y + 9, 0, "wave")
    counter(p, X, Y + 21, 64, 13, c, "#FFF2D8")
    p.box(X + 10, Y + 24, 19, 8, 5, 5, "#33364A")
    p.ball(X + 40, Y + 28, 21, 2.4, 2.4, 2.4, "#FFC82E")
    for i in (0, nx - 1):
        if R.take(i, 0):
            a, b = R.at(i, 0)
            plant(p, rng, a + 8, b + 8, big=True)
    R.window(1, ny * 8 + 6, view=view)
    if ny > 5:
        R.art(1, 20, 28)
        R.take(0, 3, 2, 3)
        a, b = R.at(0, 3)
        sofa(p, a + 2, b + 2, 1, _c(rng, "#F062A8", "#2E9BE8", "#5CC24A"), 44)
        person(p, rng, a + 9, b + 16, 1, "sit", 10)
    if nx > 6 and ny > 6:
        i, j = nx // 2 - 1, ny - 3
        a, b = R.at(i, j)
        round_rug(p, a + 16, b + 16, 24, "#D8433A", "#FFE6C0")
        R.take(i, j, 2, 2)
        p.obj()
        p.tube(a + 16, b + 16, 0.6, 11, 6, "#C8843A")
        plant(p, rng, a + 16, b + 16, 6.6, big=True)
    for _ in range(2):                                                        # luggage
        q = R.spot()
        if q:
            R.take(*q)
            a, b = R.at(*q)
            p.obj()
            cc = _c(rng, "#E8743A", "#2E9BE8", "#8A4AD8", "#5A4636")
            p.box(a + 3, b + 5, 1, 11, 6, 13, cc, lambda f, u, v, col, s: np.where((f > 0) & (v % 5 == 0), s.col("#FFE6C0"), col))
            p.box(a + 6, b + 7, 14, 5, 2, 3, "#33364A")
    R.crowd(max(3, nx * ny // 9), alien=al)
    return R


def disco(p, rng, x, y, nx, ny, view="night", al=0.0):
    R = Room(p, rng, x, y, nx, ny, ("plain", "#3A2A6A", "#FF5AC0", _c(rng, "zig", "stripes", "dots"), "#4A2A8A", _c(rng, "#7A3AD0", "#D03AA0", "#2A5AC8")))
    cs = ["#FF4A8A", "#FFC82E", "#4AE08A", "#4AC8FF", "#B06AFF", "#FF8A3A"]
    X, Y = R.at(1, 3)
    w, d = nx - 2, ny - 4
    p.obj(False)
    ks = [p.col(c, True) for c in cs] + [p.col(shade(c, 0.45), True) for c in cs]
    pick = np.array([[rng.randrange(12) for _ in range(w + 1)] for _ in range(d + 1)])
    ks = np.array(ks)
    p.cast = False
    p.box(X, Y, 0, w * T, d * T, 2, "#22183A", lambda f, u, v, col, s: np.where((f == 0) & (u % T > 0) & (v % T > 0), ks[pick[np.clip((v - int(Y)) // T, 0, d), np.clip((u - int(X)) // T, 0, w)]], col))
    p.cast = True
    k = (nx - 3) // 2
    R.take(k, 0, 3, 2)
    a, b = R.at(k, 0)
    dj(p, rng, a, b, 0, outfit(rng, al > 0))
    for i in (k - 1, k + 3):
        if R.take(i, 0):
            a, b = R.at(i, 0)
            speaker(p, a, b + 1, 0)
    R.words(0, nx * 8, 46, _c(rng, "DISCO", "DANCE", "GROOVE") if nx > 5 else "GO", "#FF6AC0", "#1A1236")
    R.words(1, ny * 8, 40, _c(rng, "LOVE", "VIBES", "BOOGIE"), "#5AF0E0", "#1A1236", ny > 4)
    if ny > 5 and R.take(0, ny - 2, 1, 2):
        a, b = R.at(0, ny - 2)
        jukebox(p, a, b + 6, 1)
    n = 0
    L = [(i, j) for i in range(1, 1 + w) for j in range(3, 3 + d)]
    rng.shuffle(L)
    for q in L[:max(4, len(L) * 5 // 9)]:
        if R.take(*q):
            a, b = R.at(*q)
            person(p, rng, a + 8, b + 8, rng.choice([0, 1, 0, 1, 2, 3]), rng.choice(["dance", "dance", "wave", "stand"]), 2, outfit(rng, rng.random() < al))
            n += 1
    # the ball
    a, b = R.x + nx * 8 + 14, R.y + ny * 8 + 14
    p.cast = False
    p.obj()
    p.box(a - 0.5, b - 0.5, 84, 1, 1, 24, "#D8DCE8")
    p.ball(a, b, 76, 10, 10, 10, "#C8D4F0", tex=lambda f, u, v, col, s: np.where(_grid(s) == 1, s.col("#FFFFFF", True), np.where(_grid(s) == 2, s.col("#7A8AC8"), np.where(_grid(s) == 3, s.col("#FF9AE0", True), col))))
    p.cast = True
    R.crowd(2, al and ("stand",) or ("stand",), al)
    return R


def _grid(s):
    X, Y, Z = s.at
    i, j = np.floor(X - Y).astype(int), np.floor(Z * 1.2 + (X + Y) * 0.3).astype(int)
    q = (i // 3 * 5 + j // 3 * 3) % 7
    return np.where((i % 3 == 0) | (j % 3 == 0), 2, np.where(q == 0, 1, np.where(q == 3, 3, 0)))


def cafe(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("check", "#FFF6E8", "#2E2C3E", "half", "#FFD8C0", "#E8743A"), ("wood", "#D8A060", "#C88A4A", "brick", "#D8704A", "#A84A34"), ("tile", "#F6F0E0", "#8AD8C0", "stripes", "#A8E0D0", "#F6FFF8")))
    c = _c(rng, "#E8433A", "#22A884", "#F062A8", "#3E6AD8")
    L = min(nx - 1, 5)
    R.take(0, 0, L, 3)
    X, Y = R.at(0, 0)
    shelf(p, rng, X + 2, Y, 0, min(44, L * T - 20), 36, "jars", "#8A5A34")
    fridge(p, X + L * T - 17, Y, 0)
    person(p, rng, X + 24, Y + 20, 0, "stand", o=dict(outfit(rng), top="#FFFFFF", print="bib", legs=c))
    counter(p, X, Y + 32, L * T - 4, 13, c, "#FFF2D8")
    for i in range(3):
        p.tube(X + 12 + 14 * i, Y + 38, 19, 4.6, 1, "#FFFFFF")
        p.ball(X + 12 + 14 * i, Y + 38, 22, 3.6, 3.6, 3, _c(rng, "#F6A8C8", "#C8843A", "#FFF2C0", "#8A4A2A"))
    R.words(0, L * 8 + 4, 47, _c(rng, "COFFEE", "BAKERY", "DINER", "DONUTS", "TEA") if L > 3 else "CAFE", "#FFE27A", "#3A2234", L > 3)
    for i in range(L - 1):
        if ny > 4 and R.take(i, 3):
            a, b = R.at(i, 3)
            stool(p, a + 9, b + 7, c)
            if rng.random() < 0.6:
                person(p, rng, a + 9, b + 6, 2, "sit", 12, outfit(rng, rng.random() < al))
    R.window(1, ny * 8 + 12, view=view)
    for _ in range(nx * ny // 12):
        q = R.spot(3, 1)
        if q and q[1] > 3:
            R.take(*q, 3, 1)
            a, b = R.at(*q)
            from .pixkit import cafe_table
            cafe_table(p, rng, a + 24, b + 8, 0, True)
    if R.take(nx - 1, 0):
        a, b = R.at(nx - 1, 0)
        plant(p, rng, a + 8, b + 8, big=True)
    R.crowd(max(2, nx * ny // 14), alien=al)
    return R


def arcade(p, rng, x, y, nx, ny, view="night", al=0.0):
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("carpet", "#3A2E7A", "#FF5AC0", "zig", "#2A2458", "#4A3AA0"), ("check", "#2A2A48", "#4A3A9A", "stripes", "#D83A7A", "#B82A68"), ("diamond", "#22305A", "#2EC0D8", "half", "#3A3A7A", "#1E6A9A")))
    R.words(0, nx * 8, 48, "ARCADE" if nx > 4 else "PLAY", _c(rng, "#5AF0E0", "#FFE04A", "#FF6AC0"), "#14102A")
    for i in range(nx - 1):
        if rng.random() < 0.92 and R.take(i, 0, 1, 2):
            a, b = R.at(i, 0)
            cabinet(p, rng, a, b, 0)
            if rng.random() < 0.6:
                person(p, rng, a + 8, b + 25, 2, "stand", 0, outfit(rng, rng.random() < al), "drink")
    if R.take(nx - 1, 0):
        a, b = R.at(nx - 1, 0)
        vending(p, rng, a - 2, b, 0)
    for j in range(2, ny):
        if rng.random() < 0.8 and R.take(0, j, 2, 1):
            a, b = R.at(0, j)
            cabinet(p, rng, a, b, 1)
            if rng.random() < 0.5:
                person(p, rng, a + 25, b + 8, 3, "stand", 0, outfit(rng, rng.random() < al))
    if nx > 6 and ny > 5:
        q = R.spot(4, 2)
        if q:
            R.take(*q, 4, 2)
            a, b = R.at(*q)
            pool_table(p, a + 6, b + 1)
    R.crowd(max(2, nx * ny // 11), alien=al)
    return R


def bedroom(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("wood", "#D8A060", "#C88A4A", "stripes", "#A8D8F0", "#C8EAFF"), ("carpet", "#F6B8D0", "#F090B8", "dots", "#FFE0EC", "#F6A0C0"), ("wood", "#B87A4A", "#A86A3A", "half", "#8A7AD8", "#6A5AC0"), ("wood", "#E0B070", "#C88A4A", "plain", "#8AD0A8", "#6AB88A")))
    c = _c(rng, "#2E9BE8", "#E8433A", "#8A4AD8", "#22A884", "#F062A8")
    R.take(0, 0, 2, 3)
    a, b = R.at(0, 0)
    bed(p, rng, a + 1, b + 1, 0, c, 30)
    rug(p, *R.at(2, 2), T * min(3, nx - 2), T * 2, _c(rng, "#FFC82E", "#F062A8", "#5CC2E0"), "#FFFFFF", 0, _c(rng, "ring", "stripe", "check"))
    if R.take(nx - 2, 0, 2, 1):
        a, b = R.at(nx - 2, 0)
        screen_desk(p, rng, a, b, 0)
        R.take(nx - 2, 1)
        chair(p, a + 10, b + 18, 2, c)
        person(p, rng, a + 16, b + 23, 2, "sit", 9, outfit(rng, rng.random() < al))
    if nx > 5 and R.take(2, 0, 2, 1):
        a, b = R.at(2, 0)
        shelf(p, rng, a + 1, b, 0, 30, 36)
    R.window(0, (nx - 1) * T - 1, 26, 20, view, 38)
    R.art(0, 15, 34)
    R.window(1, 40 if ny > 4 else 34, view=view)
    if ny > 5:
        R.art(1, ny * T - 18, 30)
        if R.take(0, ny - 2, 1, 2):
            a, b = R.at(0, ny - 2)
            tv(p, a + 1, b, 1)
    q = R.spot()
    if q:
        R.take(*q)
        pet(p, rng, R.at(*q)[0] + 8, R.at(*q)[1] + 8, rng.randrange(2), _c(rng, "cat", "dog"))
    q = R.spot()
    if q:
        R.take(*q)
        plant(p, rng, R.at(*q)[0] + 8, R.at(*q)[1] + 8)
    R.fill(al)
    R.crowd(max(1, nx * ny // 20), alien=al)
    return R


def office(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("carpet", "#8A9AB8", "#6A7A98", "half", "#F2EEE4", "#5AB0C8"), ("carpet", "#A8C0A8", "#8AA88A", "plain", "#F6E8C8", "#E8D0A0"), ("wood", "#D8A868", "#C08A50", "half", "#FFFFFF", "#FFC82E")))
    R.window(0, nx * 8 - 18, 30, 22, view, 28)
    R.window(1, ny * 8, 34, 22, view, 28)
    R.hang(0, nx * T - 22, 30, 24, ["w" * 24, "w" + "r" * 7 + "w" * 16, "w" * 24, "wbbbbbbbbbbwwwwwwwgggww"[:23] + "w", "wwwwwwwwwwwwwwwwwgwgwwww", "wbbbbbbwwwwwwwggwgwgwwww", "wwwwwwwwwwgwwwgwggwgwwww", "wbbbbbbbwwwgwgwwwwwgwwww", "wwwwwwwwwwwwgwwwwwwwwwww", "w" * 24], {"w": "#FFFFFF", "r": "#E8433A", "b": "#3E6AD8", "g": "#22A884", "base": "#FFFFFF"}, (), "#8A90A8")
    for j in range(0, ny - 1, 3):
        for i in range(0, nx - 1, 3):
            if R.take(i, j, 2, 2):
                a, b = R.at(i, j)
                screen_desk(p, rng, a, b + 1, 0)
                chair(p, a + 10, b + 19, 2, _c(rng, "#3E6AD8", "#E8433A", "#33364A"))
                if rng.random() < 0.85:
                    person(p, rng, a + 16, b + 24, 2, "sit", 9, outfit(rng, rng.random() < al))
    for f in (plant, None):
        q = R.spot()
        if q and f:
            R.take(*q)
            plant(p, rng, R.at(*q)[0] + 8, R.at(*q)[1] + 8, big=True)
    R.crowd(max(2, nx * ny // 14), alien=al)
    return R


def library(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, ("wood", "#B87A4A", "#A06A3A", _c(rng, "half", "stripes"), _c(rng, "#5A8A6A", "#A84A4A", "#4A6A9A"), _c(rng, "#8A5A34", "#6A4428")))
    for i in range(0, nx - 1, 2):
        R.take(i, 0, 2, 1)
        a, b = R.at(i, 0)
        shelf(p, rng, a, b, 0, 31, 56)
    for j in range(2, ny - 1, 2):
        R.take(0, j, 1, 2)
        a, b = R.at(0, j)
        shelf(p, rng, a, b, 1, 31, 56)
    for _ in range(max(1, nx * ny // 20)):
        q = R.spot(3, 2)
        if q:
            R.take(*q, 3, 2)
            a, b = R.at(*q)
            table(p, a + 2, b + 2, 42, 16, "#8A5A34")
            for k in range(3):
                p.box(a + 6 + 13 * k, b + 6, 12.4, 7, 5, 2, _c(rng, "#E8433A", "#2E9BE8", "#FFC82E"))
            for k in range(2):
                stool(p, a + 12 + 20 * k, b + 26, "#A84A4A", 0, 9)
                if rng.random() < 0.8:
                    person(p, rng, a + 12 + 20 * k, b + 26, 2, "sit", 10, outfit(rng, rng.random() < al))
    q = R.spot(3, 2)
    if q:
        rug(p, *R.at(*q), 48, 32, "#A8323A", "#F2D8A0")
    R.crowd(max(2, nx * ny // 14), alien=al, hold=0.1)
    return R


def pool(p, rng, x, y, nx, ny, view="day", al=0.0):
    """A pool on a terrace, in the open."""
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("tile", "#F6E8D0", "#F2C8A0", "plain", "#FFFFFF", "#FFFFFF"), ("plain", "#E8F0F0", "#C8E0E0", "plain", "#FFFFFF", "#FFFFFF")), wall=0)
    w, d = nx - 3, ny - 3
    X, Y = R.at(2, 2)
    R.take(2, 2, w, d)
    p.obj()
    p.cast = False
    tile = lambda f, u, v, col, s: np.where((f == 0) & (u >= X + 3) & (u < X + w * T - 3) & (v >= Y + 3) & (v < Y + d * T - 3), np.where((u + 2 * np.sin(v * 0.5).astype(int) + (v // 6) * 5) % 14 < 2, s.col("#C8F6FF"), np.where((u // 8 + v // 8) % 2 == 0, s.col("#3AB8E8"), s.col("#46C4F0"))), col)
    p.box(X, Y, 0, w * T, d * T, 1.6, "#FFFFFF", tile)
    p.cast = True
    n = 0
    for _ in range(w * d // 4 + 1):                                           # who is in the water: only heads and shoulders, or on a float
        a, b = X + rng.uniform(16, w * T - 16), Y + rng.uniform(16, d * T - 16)
        if any(abs(a - q[0]) + abs(b - q[1]) < 34 for q in R.on1):
            continue
        R.on1.append((a, b))
        n += 1
        k = rng.random()
        if k < 0.55:
            c = _c(rng, "#F062A8", "#FFC82E", "#E8433A", "#5CC24A")
            p.obj()
            o = outfit(rng, rng.random() < al)
            o["top"] = o["skin"]
            o["print"] = ""
            _bust(p, rng, a, b, 1.6, o, rng.randrange(2))
            p.obj()
            _ring(p, a, b, 2.4, 9, 3.2, c)
        else:
            o = outfit(rng, rng.random() < al)
            o["top"] = o["skin"]
            o["print"] = ""
            _bust(p, rng, a, b, 1.6, o, rng.randrange(2))
    for i in range(2, nx - 1, 2):
        if R.take(i, 0, 1, 2):
            a, b = R.at(i, 0)
            lounger(p, rng, a + 3, b + 3, 0, rng.random() < 0.7)
        if rng.random() < 0.5 and R.take(i + 1, 0):
            a, b = R.at(i + 1, 0)
            parasol(p, a + 8, b + 9, 0, _c(rng, "#F0483A", "#FFC82E", "#2E9BE8", "#F062A8"), h=34, r=15)
    for q in ((0, 0), (0, ny - 1), (nx - 1, 0)):
        if R.take(*q):
            a, b = R.at(*q)
            tree(p, rng, a + 7, b + 8, 0, "palm")
    for j in range(2, ny - 2, 2):
        if R.take(0, j):
            a, b = R.at(0, j)
            bush(p, rng, a + 7, b + 8)
    R.crowd(max(2, nx * ny // 16), alien=al, hats=None)
    return R


def _ring(p, x, y, z, R, r, c):
    for i in range(20):
        a = i * math.tau / 20
        p.ball(x + R * math.cos(a), y + R * math.sin(a), z, r, r, r * 0.9, "#FFFFFF" if (i // 2) % 3 == 0 else c)
        p.plain.add(p.pid)


def _bust(p, rng, x, y, z, o, look):
    from .pixkit import _head
    p.obj()
    A = At(p, x - 8, y - 8, 16, 16, look, z)
    k = p.col("#FFFFFF")                                                       # rings on the water round the swimmer, the arms spread
    p.obj(False)
    c = p.cast
    p.cast = False
    p.tube(x, y, z, 15, 0.3, "#8AE0F6", tex=lambda f, u, v, col, s: np.where((abs(np.hypot(u + 0.5 - x, v + 0.5 - y) - 13.6) < 0.8) & ((u + v) % 7 < 5) | (abs(np.hypot(u + 0.5 - x, v + 0.5 - y) - 10) < 0.7), k, -1))
    p.cast = c
    p.obj()
    A.box(5, 2, 0, 5.6, 12, 5, o.get("suit") or o["skin"])
    for b in (-3.4, 14):
        A.box(6, b, 1, 3.4, 5.4, 3, o["skin"])
    _head(p, A, o, 5, rng)


def gym(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, ("tile", "#6A7A9A", "#7A8AAA", "half", _c(rng, "#FFC82E", "#FF8A5A", "#8AE0C0"), "#33364A"))
    R.words(0, nx * 8, 42, _c(rng, "GYM", "LIFT", "SWEAT"), "#FFFFFF", "#E8433A")
    for i in range(0, nx - 1, 2):
        if R.take(i, 0, 1, 2) and i < nx - 1:
            a, b = R.at(i, 0)
            treadmill(p, rng, a, b, 0)
    R.window(1, ny * 8 + 8, view=view)
    for _ in range(max(2, nx * ny // 18)):
        q = R.spot(2, 1)
        if q:
            R.take(*q, 2, 1)
            a, b = R.at(*q)
            weights(p, a, b + 1, 0)
    q = R.spot(2, 2)
    if q:
        R.take(*q, 2, 2)
        a, b = R.at(*q)
        rug(p, a, b + 4, 30, 14, "#F062A8", "#F062A8")
        person(p, rng, a + 14, b + 11, 0, "dance", 0.6)
    R.crowd(max(2, nx * ny // 14), ("stand", "wave", "dance"), al, 0.1)
    return R


def records(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, ("check", "#F6E6C8", "#E8A03A", _c(rng, "zig", "stripes"), "#E8743A", "#F6A05A"))
    R.words(0, nx * 8 - 6, 46, "RECORDS" if nx > 5 else "VINYL", "#FFFFFF", "#33224A")
    for k in range(3):
        c = _c(rng, "#E8433A", "#FFC82E", "#5AC0E0", "#F062A8")
        R.hang(1, 18 + 22 * k, 30, 15, ["b" * 15] * 2 + ["bbbbbkkkkkbbbbb", "bbbkkkkkkkkkbbb", "bbkkkkkkkkkkkbb", "bbkkkkwwwkkkkbb", "bbkkkwwwwwkkkbb", "bbkkkwwwwwkkkbb", "bbkkkkwwwkkkkbb", "bbkkkkkkkkkkkbb", "bbbkkkkkkkkkbbb", "bbbbbkkkkkbbbbb"] + ["b" * 15] * 2, {"b": c, "k": "#22202E", "w": "#FFFFFF", "base": c}, (), "#33224A") if 18 + 22 * k < ny * T - 12 else None
    for i in range(0, nx - 2, 2):
        if R.take(i, 0, 2, 1):
            a, b = R.at(i, 0)
            shelf(p, rng, a, b, 0, 31, 32, "jars", "#6A4428")
    for j in range(3, ny - 1, 3):
        for i in range(1, nx - 2, 4):
            if R.take(i, j, 3, 1):
                a, b = R.at(i, j)
                p.obj()
                p.box(a, b + 1, 0, 46, 14, 13, "#8A5A34", wall_tex("plank", "#8A5A34", 0, 0, 0))
                for k in range(11):
                    p.box(a + 2 + 4 * k, b + 3, 13, 1.6, 10, 5, _c(rng, *CLOTH))
    if R.take(nx - 1, 0, 1, 1):
        a, b = R.at(nx - 1, 0)
        jukebox(p, a - 5, b, 0)
    R.crowd(max(3, nx * ny // 10), alien=al, hold=0.3)
    return R


def lab(p, rng, x, y, nx, ny, view="night", al=1.0):
    """Inside the saucer: tanks, consoles and visitors."""
    R = Room(p, rng, x, y, nx, ny, ("tile", "#3A4A6A", "#4A6A8A", "dots", "#2E3A5A", "#4AE0A0"))
    R.window(0, nx * 8, 40, 26, "night", 26)
    for i in (0, 1, nx - 2, nx - 1):
        if R.take(i, 0):
            a, b = R.at(i, 0)
            c = _c(rng, "#5AF0A0", "#5AC8FF", "#FF7AC8")
            _tank(p, rng, a + 8, b + 8, c)
    for j in range(2, ny - 1, 2):
        if R.take(0, j, 1, 2):
            a, b = R.at(0, j)
            p.obj()
            A = At(p, a, b, 14, 31, 1)
            A.box(0, 0, 0, 13, 31, 16, "#5A6A90")
            A.box(0, 0, 16, 4, 31, 12, "#4A587A")
            A.show(4, 2, 18, 27, 9, ["".join(rng.choice("gkkkbkr") for _ in range(27)) for _ in range(9)], {"g": "#5AF0A0", "k": "#14203A", "b": "#5AC8FF", "r": "#FF5A8A", "base": "#14203A"}, "gbr", 0.4)
            A.box(6, 3, 16, 5, 25, 1, "#22304E", lambda f, u, v, col, s: np.where((f == 0) & ((u + v) % 4 == 0), s.col("#FFE04A", True), col))
    if nx > 4 and ny > 4:                                                     # the guest on the table
        i, j = nx // 2 - 1, ny // 2
        R.take(i, j, 3, 2)
        a, b = R.at(i, j)
        p.obj()
        p.box(a + 14, b + 10, 0, 18, 12, 10, "#5A6A90")
        p.box(a + 2, b + 5, 10, 44, 22, 3, "#C8D4F0")
        k = _c(rng, "cow", "person", "cow")
        if k == "cow":
            pet_at(p, rng, a + 20, b + 16, 13)
        else:
            o = outfit(rng)
            p.obj()
            p.box(a + 30, b + 11, 13, 14, 4, 4, o["legs"])
            p.box(a + 30, b + 17, 13, 14, 4, 4, o["legs"])
            p.box(a + 18, b + 10, 13, 13, 12, 5, o["top"])
            p.box(a + 7, b + 11, 13, 11, 10, 9, o["skin"])
            p.box(a + 5.4, b + 10.4, 13, 5, 11, 10, o["hair"])
        for q in ((i, j - 1), (i + 2, j - 1), (i + 1, j + 2)):
            if R.take(*q):
                a_, b_ = R.at(*q)
                person(p, rng, a_ + 8, b_ + 8, 0 if q[1] < j else 2, "stand", 0, outfit(rng, True), "phone")
    R.crowd(max(3, nx * ny // 11), alien=al)
    return R


def living(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("wood", "#C88A4A", "#A86A3A", "stripes", "#F6C0A0", "#F0A888"), ("carpet", "#7AC0B0", "#5AA898", "dots", "#FFF0D0", "#F6C85A"), ("wood", "#D8A868", "#C08A50", "half", "#B0C8F0", "#6A8AD0")))
    c = _c(rng, "#E8433A", "#2E9BE8", "#F58A2A", "#22A884", "#F062A8")
    if R.take(0, 0, 3, 2):
        a, b = R.at(0, 0)
        if rng.random() < 0.5:
            piano(p, a + 6, b + 1, 0)
            stool(p, a + 22, b + 26, "#33364A", 0, 9)
            person(p, rng, a + 22, b + 26, 2, "sit", 10, outfit(rng, rng.random() < al))
        else:
            aquarium(p, rng, a + 4, b + 1, 0, 38)
    if nx > 5 and R.take(3, 0, 2, 1):
        shelf(p, rng, *R.at(3, 0), 0, 31, 40)
    if nx > 6 and R.take(nx - 1, 0):
        plant(p, rng, R.at(nx - 1, 0)[0] + 7, 8 + R.y, big=True)
    j = max(2, ny // 2 - 1)
    if R.take(0, j, 1, 2):
        a, b = R.at(0, j)
        tv(p, a + 1, b, 1, 32)
    if nx > 4 and R.take(1, j, 4, 3):
        a, b = R.at(1, j)
        rug(p, a + 6, b - 4, 46, 44, _c(rng, "#8A4AD8", "#E8433A", "#2E6BE8"), "#FFE6A0", 0, _c(rng, "ring", "diamond"))
        table(p, a + 14, b + 4, 16, 24, "#8A5A34", 0, 9)
        sofa(p, a + 42, b - 5, 3, c, 44)
        for k in (0, 1):
            person(p, rng, a + 51, b + 6 + 20 * k, 3, "sit", 10, outfit(rng, rng.random() < al))
    R.window(0, (nx - 1) * T - 4, 28, 22, view, 28)
    R.window(1, 26, 28, 24, view, 26)
    R.art(0, 24, 38)
    if ny > 6:
        R.art(1, ny * T - 16, 30)
    if nx > 6 and ny > 6:
        q = R.spot(3, 1)
        if q:
            from .pixkit import cafe_table
            R.take(*q, 3, 1)
            cafe_table(p, rng, R.at(*q)[0] + 24, R.at(*q)[1] + 8, 0, True, "#C8843A")
    q = R.spot()
    if q:
        R.take(*q)
        pet(p, rng, R.at(*q)[0] + 8, R.at(*q)[1] + 8, rng.randrange(2), _c(rng, "cat", "dog"))
    R.fill(al)
    R.crowd(max(1, nx * ny // 18), alien=al)
    return R


def kitchen(p, rng, x, y, nx, ny, view="day", al=0.0):
    R = Room(p, rng, x, y, nx, ny, _c(rng, ("check", "#FFFFFF", "#8AD0D8", "half", "#FFF2C0", "#5AB8C0"), ("check", "#FFF6E8", "#E8745A", "half", "#D8F0E8", "#FFFFFF"), ("tile", "#F0E8D8", "#D8B890", "brick", "#F6F6FA", "#D8DCE8")))
    c = _c(rng, "#22A884", "#E8743A", "#3E6AD8", "#F062A8")
    a, b = R.at(0, 0)
    n = min(nx - 1, 6)
    R.take(0, 0, n, 1)
    fridge(p, a, b, 0, _c(rng, "#8AE0D0", "#FF8A7A", "#FFE27A"))
    stove(p, a + 17, b, 0)
    counter(p, a + 35, b, n * T - 38, 14, c, "#FFFFFF")
    p.box(a + 42, b + 3, 19, 12, 8, 0.4, "#B8C4D8")
    p.box(a + 47, b + 1, 19, 1.6, 1.6, 6, "#8A94A8")
    p.obj()
    p.box(a + 36, b, 38, n * T - 42, 8, 15, c)
    R.window(1, ny * 8, 30, 22, view, 28)
    if ny > 4 and R.take(1, 3, 3, 2):
        a, b = R.at(1, 3)
        table(p, a + 4, b + 4, 38, 22, "#D8A060")
        for q, k in ((10, "#E8433A"), (24, "#FFC82E")):
            p.tube(a + q, b + 14, 12.4, 4.6, 1, "#FFFFFF")
            p.ball(a + q, b + 14, 14.6, 3, 3, 2.4, k)
    if R.take(2, 1):
        person(p, rng, *[q + 8 for q in R.at(2, 1)], 2, "stand", 0, dict(outfit(rng, rng.random() < al), top="#FFFFFF"))
    if ny > 6 and nx > 6 and R.take(nx - 3, 2, 2, 3):
        a, b = R.at(nx - 3, 2)
        counter(p, a, b, 20, 44, c, "#FFFFFF")
        for k in range(2):
            stool(p, a + 29, b + 12 + 20 * k, "#E8433A")
            if rng.random() < 0.7:
                person(p, rng, a + 29, b + 12 + 20 * k, 3, "sit", 12, outfit(rng, rng.random() < al))
    q = R.spot()
    if q:
        R.take(*q)
        plant(p, rng, R.at(*q)[0] + 8, R.at(*q)[1] + 8)
    R.fill(al)
    R.crowd(max(1, nx * ny // 20), alien=al)
    return R


def pet_at(p, rng, x, y, z):
    """A cow standing on something."""
    A = At(p, x - 8, y - 8, 16, 16, 1, z)
    p.obj()
    spot = lambda f, u, v, col, s: np.where((np.sin(u * 0.7 + 1) * np.sin(v * 0.9 + 0.5) + 0.3 * np.sin(u * 1.9) > 0.32), s.col("#2A2630"), col)
    for a, b in ((0, 4), (0, 9.5), (13, 4), (13, 9.5)):
        A.box(a, b, 0, 3, 3, 6, "#FFFFFF")
    A.box(-1, 3, 5.5, 18, 10, 9, "#FFFFFF", spot)
    A.box(15, 4.4, 10, 7, 7.4, 7.5, "#FFFFFF", spot)
    A.box(21.5, 4.8, 10, 2.4, 6.6, 3.6, "#FFB0B8")


def _tank(p, rng, x, y, c):
    p.obj()
    p.tube(x, y, 0, 7.5, 7, "#8A9AC0")
    k, k2 = p.col(c, True), p.col(mixc(c, "#FFFFFF", 0.55), True)
    dark = p.col(mixc(c, "#10203A", 0.6), True)

    def tex(f, u, v, col, s):
        X, Y, Z = s.at
        i, w = np.floor(X - Y - (x - y)).astype(int), np.floor(Z).astype(int)
        body = (((i + 0.5) / 4.6) ** 2 + ((w - 31) / 5.5) ** 2 < 1) | (((i + 0.5) / 2.9) ** 2 + ((w - 21) / 6.5) ** 2 < 1) | ((abs(i + 0.5) > 1) & (abs(i + 0.5) < 3) & (w > 11) & (w < 18))
        eye = (abs(i + 0.5) > 1) & (abs(i + 0.5) < 4) & (w > 28) & (w < 32)
        body = body & ~eye
        r = np.where(body, dark, np.where((i * 7 + w * 5) % 23 == 0, k2, k))
        return np.where(f == 0, np.where(body, dark, k2), r)
    p.tube(x, y, 7, 6.6, 35, c, tex=tex)
    p.tube(x, y, 42, 7.5, 5, "#8A9AC0")


ROOMS = {"lobby": lobby, "disco": disco, "cafe": cafe, "arcade": arcade, "bedroom": bedroom, "office": office, "library": library, "pool": pool, "gym": gym, "records": records, "living": living, "kitchen": kitchen, "lab": lab}
