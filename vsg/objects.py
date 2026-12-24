"""Asset collections: packs of matching flat objects (transport, packaging, home and kitchen, camping, farm,
emergency services, office, garden) drawn in one consistent look, plus sticker sheets of the same objects with
die-cut white borders. Every object can also be exported on its own (see singles()), each with its own title.

Objects are drawn on a 100 x 100 grid (y down, ground near y = 88) from a few primitives with color roles, so
one drawing works in every look: flat, outlined, line art, duotone and sticker.
"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, shade, mix, contrast, luminance

# ----------------------------------------------------------------------------- primitives
# ("R", x, y, w, h, role, radius) ("C", cx, cy, r, role) ("E", cx, cy, rx, ry, role)
# ("P", [points], role) ("L", [points], role, width)  -- L is always a stroke


def R(x, y, w, h, role, r=0):
    return ("R", x, y, w, h, role, r)


def C(cx, cy, r, role):
    return ("C", cx, cy, r, role)


def E(cx, cy, rx, ry, role):
    return ("E", cx, cy, rx, ry, role)


def Pg(pts, role):
    return ("P", pts, role)


def L(pts, role, w=2.5):
    return ("L", pts, role, w)


def arc(cx, cy, r, a0, a1, n=14):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def wheel(cx, cy, r):
    return [C(cx, cy, r, "k"), C(cx, cy, r * 0.45, "m")]


# ----------------------------------------------------------------------------- objects
def car():
    return [Pg([(10, 68), (14, 52), (30, 50), (40, 36), (66, 36), (78, 50), (90, 54), (92, 68)], "a"),
            Pg([(43, 40), (64, 40), (72, 50), (37, 50)], "g"), R(53, 40, 2.5, 10, "a"),
            R(86, 56, 6, 4, "y", 1), R(9, 58, 5, 4, "r", 1), R(10, 66, 82, 4, "a2")] + wheel(28, 70, 9) + wheel(74, 70, 9)


def bus():
    return [R(8, 26, 84, 46, "a", 6), R(8, 60, 84, 10, "a2")] + \
           [R(13 + k * 15, 32, 12, 14, "g", 2) for k in range(5)] + [R(80, 50, 8, 18, "b", 1), R(8, 50, 84, 2.5, "w")] + \
           wheel(26, 72, 8) + wheel(72, 72, 8)


def truck():
    return [R(6, 24, 56, 44, "b", 3), R(62, 38, 30, 30, "a", 4), Pg([(66, 42), (82, 42), (88, 54), (66, 54)], "g"),
            R(6, 62, 86, 6, "k"), R(12, 32, 44, 4, "w")] + wheel(22, 70, 8) + wheel(46, 70, 8) + wheel(78, 70, 8)


def bicycle():
    return [C(26, 66, 16, "k"), C(26, 66, 13, "w"), C(74, 66, 16, "k"), C(74, 66, 13, "w"),
            L([(26, 66), (44, 42), (68, 42), (74, 66)], "a", 3.5), L([(44, 42), (52, 66), (68, 42)], "a", 3.5),
            L([(26, 66), (52, 66)], "a", 3.5), L([(42, 36), (50, 36)], "k", 4), L([(44, 42), (42, 36)], "a", 3),
            L([(68, 42), (66, 30), (74, 28)], "k", 3), C(52, 66, 3, "m")]


def scooter():
    return [L([(70, 22), (74, 70)], "m", 4), L([(64, 22), (78, 22)], "k", 5), R(18, 64, 54, 6, "a", 3),
            C(24, 76, 8, "k"), C(24, 76, 3.5, "m"), C(76, 76, 8, "k"), C(76, 76, 3.5, "m"), R(18, 60, 20, 4, "a2", 2)]


def plane():
    return [Pg([(8, 50), (18, 44), (84, 44), (94, 50), (84, 56), (18, 56)], "w"), Pg([(40, 46), (62, 46), (46, 22), (40, 22)], "a"),
            Pg([(40, 54), (62, 54), (46, 78), (40, 78)], "a2"), Pg([(12, 46), (20, 46), (16, 30), (10, 30)], "a"),
            R(80, 47, 8, 3, "g", 1)] + [C(30 + k * 8, 50, 1.8, "g") for k in range(6)]


def train():
    return [R(14, 20, 72, 54, "a", 10), R(14, 58, 72, 8, "a2"), R(22, 28, 56, 20, "g", 4), C(30, 60, 4, "y"), C(70, 60, 4, "y"),
            R(30, 74, 40, 4, "k"), L([(20, 82), (80, 82)], "m", 3), L([(28, 76), (22, 88)], "k", 3), L([(72, 76), (78, 88)], "k", 3)]


def ship():
    return [Pg([(6, 56), (94, 56), (84, 76), (16, 76)], "a"), R(24, 40, 46, 16, "w", 2), R(30, 26, 26, 14, "w", 2),
            R(60, 22, 8, 18, "b", 1), R(16, 56, 68, 4, "w")] + [R(28 + k * 10, 45, 6, 5, "g", 1) for k in range(4)] + \
           [L(arc(50, 92, 48, 200, 340), "g", 2.5)]


def helicopter():
    return [E(46, 56, 28, 18, "a"), Pg([(68, 52), (94, 46), (94, 52), (70, 62)], "a"), Pg([(32, 44), (46, 44), (46, 58), (24, 58)], "g"),
            L([(10, 30), (82, 30)], "k", 3), L([(46, 30), (46, 38)], "k", 3), L([(30, 76), (66, 76)], "k", 3),
            L([(36, 72), (36, 76)], "k", 2.5), L([(60, 72), (60, 76)], "k", 2.5), C(94, 44, 5, "m")]


def van():
    return [Pg([(8, 70), (8, 32), (60, 30), (78, 44), (92, 50), (92, 70)], "w"), Pg([(62, 34), (74, 46), (62, 46)], "g"),
            R(8, 52, 84, 6, "a"), R(12, 36, 22, 12, "g", 2), R(36, 36, 22, 12, "g", 2)] + wheel(26, 70, 9) + wheel(74, 70, 9)


def motorbike():
    return [C(22, 66, 14, "k"), C(22, 66, 6, "m"), C(78, 66, 14, "k"), C(78, 66, 6, "m"),
            Pg([(30, 58), (40, 44), (62, 42), (70, 56), (52, 60)], "a"), R(40, 38, 18, 6, "k", 3),
            L([(70, 56), (78, 66)], "m", 3.5), L([(62, 42), (68, 28), (76, 28)], "k", 3), L([(22, 66), (34, 56)], "m", 3)]


def box_cardboard():
    return [Pg([(14, 34), (50, 22), (86, 34), (50, 46)], "wd"), Pg([(14, 34), (50, 46), (50, 88), (14, 76)], "wd2"),
            Pg([(50, 46), (86, 34), (86, 76), (50, 88)], "wd"), Pg([(30, 28), (66, 40), (66, 50), (62, 48), (62, 42), (30, 31)], "l"),
            R(56, 60, 20, 12, "w", 1)]


def bottle():
    return [R(42, 10, 16, 8, "a2", 2), R(44, 16, 12, 12, "g"), Pg([(44, 28), (56, 28), (68, 42), (68, 86), (32, 86), (32, 42)], "g"),
            R(32, 50, 36, 22, "a", 2), R(38, 56, 24, 3, "w"), R(38, 62, 16, 2.5, "w")]


def jar():
    return [R(28, 18, 44, 12, "a", 3), R(24, 30, 52, 56, "g", 10), R(28, 46, 44, 24, "b", 2), C(50, 58, 7, "w")]


def can():
    return [E(50, 20, 20, 6, "m"), R(30, 20, 40, 62, "a"), E(50, 82, 20, 6, "a2"), R(30, 40, 40, 20, "b"), E(50, 20, 14, 3.5, "m2")]


def paper_bag():
    return [Pg([(22, 30), (78, 30), (82, 88), (18, 88)], "wd"), Pg([(22, 30), (78, 30), (74, 38), (26, 38)], "wd2"),
            L(arc(50, 30, 12, 180, 360), "k", 3), C(50, 62, 10, "a")]


def coffee_cup():
    return [R(30, 18, 40, 8, "k", 3), Pg([(32, 26), (68, 26), (62, 88), (38, 88)], "w"), Pg([(34, 44), (66, 44), (64, 64), (36, 64)], "a")]


def tube():
    return [R(42, 10, 16, 12, "k", 2), Pg([(36, 22), (64, 22), (70, 82), (30, 82)], "w"), R(28, 80, 44, 8, "a2", 1),
            R(36, 40, 28, 24, "a", 2)]


def pouch():
    return [Pg([(24, 20), (76, 20), (80, 86), (20, 86)], "a"), R(24, 20, 52, 6, "a2"), R(34, 44, 32, 26, "w", 4), C(50, 57, 6, "b")]


def milk_carton():
    return [Pg([(30, 30), (50, 18), (70, 30), (70, 88), (30, 88)], "w"), Pg([(30, 30), (50, 18), (70, 30)], "a"),
            R(46, 10, 8, 8, "a2"), R(30, 48, 40, 22, "a"), E(50, 59, 10, 6, "w")]


def gift():
    return [R(18, 40, 64, 48, "a"), R(14, 30, 72, 12, "a2"), R(45, 30, 10, 58, "b"), E(40, 24, 10, 7, "b"), E(60, 24, 10, 7, "b")]


def sofa():
    return [R(10, 36, 80, 28, "a", 6), R(6, 46, 16, 30, "a2", 5), R(78, 46, 16, 30, "a2", 5), R(20, 56, 60, 20, "a", 3),
            L([(50, 58), (50, 74)], "a2", 2), R(16, 76, 4, 10, "wd2"), R(80, 76, 4, 10, "wd2")]


def lamp():
    return [Pg([(30, 40), (70, 40), (62, 16), (38, 16)], "a"), R(48, 40, 4, 40, "m"), E(50, 84, 16, 5, "k")]


def chair():
    return [R(30, 14, 40, 40, "a", 6), R(26, 52, 48, 10, "a2", 3), L([(32, 62), (30, 90)], "wd2", 4), L([(68, 62), (70, 90)], "wd2", 4)]


def table():
    return [R(10, 40, 80, 8, "wd", 2), L([(18, 48), (16, 88)], "wd2", 5), L([(82, 48), (84, 88)], "wd2", 5), C(50, 32, 8, "a"), R(46, 32, 8, 8, "b")]


def plant_pot():
    return [Pg([(32, 60), (68, 60), (62, 90), (38, 90)], "a"), R(30, 56, 40, 6, "a2", 2),
            E(38, 40, 10, 18, "gr"), E(62, 40, 10, 18, "gr"), E(50, 30, 9, 24, "gr2")]


def kettle():
    return [Pg([(24, 84), (28, 40), (72, 40), (76, 84)], "a"), E(50, 40, 22, 6, "a2"), R(44, 28, 12, 8, "k", 3),
            L(arc(50, 40, 20, 200, 340), "k", 3.5), Pg([(76, 60), (90, 44), (92, 48), (78, 70)], "a")]


def mug():
    return [R(24, 30, 44, 54, "a", 6), L(arc(68, 56, 11, -80, 80), "a", 5), R(30, 46, 32, 10, "w", 2), L([(36, 16), (38, 24)], "m", 2), L([(50, 14), (52, 24)], "m", 2)]


def pan():
    return [E(40, 62, 30, 12, "k"), E(40, 60, 24, 8, "m2"), L([(68, 58), (94, 46)], "wd2", 6), C(40, 60, 6, "y")]


def fridge():
    return [R(26, 8, 48, 82, "w", 5), L([(26, 34), (74, 34)], "m", 2), R(66, 16, 3, 12, "m", 1), R(66, 42, 3, 18, "m", 1), R(30, 12, 10, 8, "a", 2)]


def washer():
    return [R(20, 12, 60, 76, "w", 5), R(20, 12, 60, 14, "l"), C(50, 56, 20, "m"), C(50, 56, 15, "g"), C(30, 19, 3, "a"), R(56, 17, 18, 4, "k", 1)]


def wall_clock():
    return [C(50, 50, 38, "a"), C(50, 50, 32, "w"), L([(50, 50), (50, 28)], "k", 3.5), L([(50, 50), (64, 56)], "k", 3.5), C(50, 50, 3, "a2")] + \
           [C(50 + 27 * math.cos(math.radians(a)), 50 + 27 * math.sin(math.radians(a)), 1.8, "k") for a in range(0, 360, 30)]


def tent():
    return [Pg([(6, 84), (50, 18), (94, 84)], "a"), Pg([(50, 18), (94, 84), (70, 84)], "a2"), Pg([(38, 84), (50, 52), (62, 84)], "k"),
            L([(50, 18), (50, 10)], "k", 2.5), L([(6, 84), (94, 84)], "k", 2.5)]


def campfire():
    return [L([(20, 84), (80, 70)], "wd2", 8), L([(20, 70), (80, 84)], "wd", 8), Pg([(32, 74), (36, 44), (44, 54), (50, 24), (58, 50), (64, 40), (68, 74)], "fire"),
            Pg([(40, 74), (44, 56), (50, 44), (56, 58), (60, 74)], "y")]


def backpack():
    return [R(22, 22, 56, 66, "a", 14), R(32, 50, 36, 28, "a2", 6), R(30, 14, 40, 16, "a2", 8), L(arc(50, 22, 10, 180, 360), "k", 3),
            R(40, 56, 20, 3, "k")]


def lantern():
    return [L(arc(50, 22, 10, 180, 360), "k", 3), R(34, 22, 32, 8, "k", 2), R(36, 30, 28, 40, "g", 4), C(50, 50, 8, "y"),
            R(34, 70, 32, 12, "k", 3), L([(36, 30), (36, 70)], "k", 2), L([(64, 30), (64, 70)], "k", 2)]


def axe():
    return [L([(28, 86), (66, 18)], "wd", 7), Pg([(56, 18), (80, 12), (88, 34), (68, 38)], "m"), Pg([(80, 12), (88, 34), (92, 24)], "m2")]


def compass():
    return [C(50, 52, 36, "a"), C(50, 52, 29, "w"), Pg([(50, 26), (56, 52), (50, 52)], "r"), Pg([(50, 78), (44, 52), (50, 52)], "k"),
            Pg([(50, 26), (44, 52), (50, 52)], "r2"), Pg([(50, 78), (56, 52), (50, 52)], "m2"), R(46, 10, 8, 8, "a2", 2)]


def canteen():
    return [R(44, 10, 12, 10, "k", 2), C(50, 54, 32, "gr"), C(50, 54, 24, "gr2"), L([(22, 40), (34, 22)], "wd2", 3)]


def binoculars():
    return [R(18, 30, 26, 50, "k", 10), R(56, 30, 26, 50, "k", 10), R(42, 40, 16, 18, "m2", 3), C(31, 70, 9, "g"), C(69, 70, 9, "g")]


def mountain():
    return [Pg([(4, 86), (38, 24), (72, 86)], "m2"), Pg([(38, 24), (48, 42), (40, 38), (34, 46), (30, 40)], "w"),
            Pg([(40, 86), (68, 40), (96, 86)], "gr2"), Pg([(68, 40), (76, 54), (68, 50), (62, 54)], "w")]


def pine():
    return [Pg([(50, 8), (74, 44), (26, 44)], "gr"), Pg([(50, 26), (80, 66), (20, 66)], "gr2"), R(45, 66, 10, 20, "wd2")]


def sleeping_bag():
    return [R(14, 30, 72, 52, "a", 24), R(14, 30, 28, 52, "a2", 24), L([(42, 34), (42, 78)], "k", 2), C(64, 56, 6, "b")]


def tractor():
    return [R(30, 38, 38, 24, "gr"), R(58, 22, 22, 40, "gr2", 3), R(62, 26, 14, 14, "g", 2), L([(38, 38), (38, 24)], "k", 3)] + \
           [C(70, 66, 18, "k"), C(70, 66, 8, "y"), C(28, 72, 11, "k"), C(28, 72, 5, "y")]


def barn():
    return [Pg([(14, 46), (50, 18), (86, 46), (86, 88), (14, 88)], "r"), Pg([(10, 48), (50, 14), (90, 48), (86, 50), (50, 20), (14, 50)], "w"),
            R(36, 56, 28, 32, "w"), R(39, 59, 22, 29, "r2"), L([(39, 59), (61, 88)], "w", 2.5), L([(61, 59), (39, 88)], "w", 2.5), R(44, 30, 12, 10, "w")]


def hay_bale():
    return [R(14, 40, 72, 44, "y", 6), L([(14, 54), (86, 54)], "wd", 2), L([(14, 68), (86, 68)], "wd", 2),
            L([(32, 40), (32, 84)], "wd2", 3), L([(68, 40), (68, 84)], "wd2", 3)]


def watering_can():
    return [R(28, 40, 40, 44, "a", 6), Pg([(68, 52), (90, 30), (94, 34), (70, 62)], "a"), E(92, 30, 5, 3, "a2"),
            L(arc(48, 40, 16, 180, 360), "a2", 5)]


def pitchfork():
    return [L([(50, 88), (50, 34)], "wd", 5), L([(34, 34), (66, 34)], "m", 4)] + [L([(x, 34), (x, 12)], "m", 3) for x in (36, 50, 64)]


def wheelbarrow():
    return [Pg([(14, 34), (80, 34), (70, 62), (26, 62)], "a"), L([(70, 50), (96, 40)], "wd2", 4), L([(30, 62), (26, 82)], "k", 3),
            C(66, 72, 11, "k"), C(66, 72, 4, "m")]


def sack():
    return [Pg([(30, 30), (70, 30), (78, 84), (22, 84)], "wd"), L([(32, 32), (68, 32)], "wd2", 4), Pg([(36, 30), (50, 18), (64, 30)], "wd"),
            R(36, 50, 28, 18, "w", 2)]


def sunflower():
    return [L([(50, 88), (50, 44)], "gr2", 4), E(40, 70, 10, 5, "gr"), E(60, 64, 10, 5, "gr")] + \
           [E(50 + 18 * math.cos(math.radians(a)), 34 + 18 * math.sin(math.radians(a)), 7, 7, "y") for a in range(0, 360, 30)] + [C(50, 34, 12, "wd2")]


def corn():
    return [Pg([(50, 10), (64, 30), (62, 80), (38, 80), (36, 30)], "y"), Pg([(34, 86), (30, 46), (48, 82)], "gr"), Pg([(66, 86), (70, 46), (52, 82)], "gr2")] + \
           [L([(42, 26 + k * 10), (58, 26 + k * 10)], "y2", 1.5) for k in range(5)]


def milk_can():
    return [R(36, 10, 28, 8, "m2", 3), Pg([(38, 18), (62, 18), (68, 36), (68, 86), (32, 86), (32, 36)], "m"), R(32, 48, 36, 6, "m2")]


def fire_truck():
    return [R(6, 30, 58, 40, "r"), R(64, 38, 28, 32, "r", 4), Pg([(68, 42), (84, 42), (88, 54), (68, 54)], "g"),
            L([(10, 26), (60, 22)], "m", 3), L([(10, 30), (60, 26)], "m", 3), R(6, 52, 86, 4, "w"), R(72, 32, 10, 6, "b", 2)] + \
           wheel(22, 72, 8) + wheel(50, 72, 8) + wheel(80, 72, 8)


def ambulance():
    return [R(6, 26, 60, 44, "w", 3), Pg([(66, 70), (66, 36), (80, 36), (92, 50), (92, 70)], "w"), Pg([(70, 40), (80, 40), (88, 52), (70, 52)], "g"),
            R(6, 54, 86, 5, "r"), R(30, 34, 8, 20, "r"), R(24, 40, 20, 8, "r"), R(40, 20, 10, 6, "b", 2)] + wheel(24, 72, 8) + wheel(74, 72, 8)


def police_car():
    return car_with("b", "w") + [R(44, 30, 16, 6, "r", 2), R(52, 30, 8, 6, "b", 2)]


def car_with(body, stripe):
    return [Pg([(10, 68), (14, 52), (30, 50), (40, 36), (66, 36), (78, 50), (90, 54), (92, 68)], body),
            Pg([(43, 40), (64, 40), (72, 50), (37, 50)], "g"), R(10, 56, 82, 6, stripe), R(10, 66, 82, 4, "k")] + wheel(28, 70, 9) + wheel(74, 70, 9)


def extinguisher():
    return [R(34, 30, 32, 58, "r", 12), R(42, 18, 16, 12, "k", 2), Pg([(56, 20), (78, 14), (80, 20), (58, 26)], "k"),
            L([(42, 24), (24, 40), (26, 60)], "k", 3), R(38, 52, 24, 16, "w", 2)]


def first_aid():
    return [R(14, 30, 72, 54, "w", 6), L(arc(50, 30, 12, 180, 360), "k", 4), R(44, 42, 12, 32, "r"), R(34, 52, 32, 12, "r")]


def hydrant():
    return [R(30, 34, 40, 50, "r", 4), E(50, 34, 22, 8, "r2"), C(50, 24, 12, "r"), R(18, 46, 14, 12, "r2", 2), R(68, 46, 14, 12, "r2", 2),
            R(24, 84, 52, 6, "r2", 2), C(50, 56, 5, "y")]


def traffic_cone():
    return [Pg([(42, 14), (58, 14), (74, 80), (26, 80)], "fire"), Pg([(38, 32), (62, 32), (66, 46), (34, 46)], "w"),
            Pg([(32, 58), (68, 58), (71, 68), (29, 68)], "w"), R(16, 80, 68, 8, "k", 2)]


def helmet():
    return [Pg(arc(50, 62, 34, 180, 360) + [(84, 62)], "y"), R(10, 60, 80, 8, "y2", 3), R(44, 26, 12, 34, "y2", 3), R(38, 46, 24, 10, "w", 2)]


def megaphone():
    return [Pg([(30, 40), (82, 18), (82, 82), (30, 60)], "a"), R(16, 38, 16, 24, "a2", 3), E(82, 50, 6, 32, "a2"), L([(36, 60), (40, 80)], "k", 4)]


def radio():
    return [R(30, 26, 40, 62, "k", 6), R(36, 34, 28, 16, "g", 2), L([(62, 26), (66, 6)], "k", 4)] + [C(40 + (k % 3) * 10, 60 + (k // 3) * 10, 3, "m") for k in range(6)]


def siren():
    return [Pg(arc(50, 62, 26, 180, 360) + [(76, 62)], "r"), R(18, 62, 64, 14, "k", 3), Pg([(40, 46), (50, 40), (50, 62), (40, 62)], "w")]


def laptop():
    return [R(18, 20, 64, 44, "k", 4), R(22, 24, 56, 36, "g"), Pg([(8, 66), (92, 66), (86, 76), (14, 76)], "m"), R(40, 66, 20, 3, "m2")]


def smartphone():
    return [R(30, 10, 40, 80, "k", 8), R(33, 18, 34, 62, "g", 2)] + [R(37 + (k % 3) * 10, 24 + (k // 3) * 12, 7, 7, ("a", "b", "c")[k % 3], 2) for k in range(9)]


def printer():
    return [R(24, 14, 52, 20, "w", 2), R(12, 32, 76, 34, "m", 6), R(24, 60, 52, 26, "w", 2), L([(32, 70), (66, 70)], "m", 2), L([(32, 78), (56, 78)], "m", 2), C(76, 42, 3, "gr")]


def desk_lamp():
    return [E(30, 86, 18, 5, "k"), L([(30, 84), (46, 52), (68, 34)], "a", 5), Pg([(60, 22), (86, 34), (80, 50), (58, 38)], "a"), C(46, 52, 4, "k")]


def stapler():
    return [Pg([(12, 66), (84, 60), (88, 72), (12, 78)], "k"), Pg([(14, 60), (80, 44), (86, 52), (86, 60), (14, 66)], "a"), R(12, 76, 78, 6, "m2", 2)]


def folder():
    return [Pg([(10, 28), (38, 28), (44, 34), (90, 34), (90, 82), (10, 82)], "a2"), R(16, 24, 60, 50, "w"), Pg([(10, 44), (90, 44), (90, 82), (10, 82)], "a")]


def clipboard():
    return [R(22, 14, 56, 76, "wd", 4), R(28, 22, 44, 62, "w"), R(38, 8, 24, 12, "m2", 3)] + [L([(34, 36 + k * 10), (66, 36 + k * 10)], "m", 2) for k in range(4)]


def calculator():
    return [R(26, 10, 48, 80, "k", 6), R(32, 16, 36, 16, "g", 2)] + [R(32 + (k % 3) * 13, 38 + (k // 3) * 13, 10, 10, "a" if k % 3 == 2 else "m", 2) for k in range(12)]


def briefcase():
    return [R(10, 32, 80, 52, "wd2", 6), R(38, 22, 24, 12, "k", 4), R(10, 50, 80, 4, "k"), R(44, 46, 12, 12, "y", 2)]


def pen_holder():
    return [R(32, 44, 36, 44, "a", 4), L([(40, 46), (36, 14)], "b", 4), L([(50, 46), (52, 10)], "k", 4), L([(60, 46), (66, 18)], "y", 4)]


def desk_calendar():
    return [R(16, 20, 68, 64, "w", 4), R(16, 20, 68, 18, "a", 4), R(16, 30, 68, 8, "a")] + \
           [R(22 + (k % 6) * 10, 44 + (k // 6) * 10, 6, 6, "m", 1) for k in range(18)] + [C(30, 16, 3, "k"), C(70, 16, 3, "k")]


def shovel():
    return [L([(50, 10), (50, 54)], "wd", 5), R(40, 6, 20, 6, "k", 3), Pg([(36, 54), (64, 54), (64, 74), (50, 90), (36, 74)], "m")]


def rake():
    return [L([(50, 10), (50, 64)], "wd", 5), R(24, 64, 52, 6, "m", 2)] + [L([(x, 70), (x, 86)], "m", 3) for x in range(28, 76, 8)]


def gloves():
    return [Pg([(24, 86), (22, 40), (30, 22), (36, 40), (40, 18), (46, 40), (52, 22), (56, 44), (64, 38), (60, 62), (54, 86)], "a"), R(22, 76, 34, 10, "a2", 2)]


def flower_pot():
    return [Pg([(32, 62), (68, 62), (62, 90), (38, 90)], "wd"), L([(50, 62), (50, 32)], "gr2", 3), E(40, 48, 8, 4, "gr")] + \
           [C(50 + 8 * math.cos(math.radians(a)), 26 + 8 * math.sin(math.radians(a)), 6, "a") for a in range(0, 360, 72)] + [C(50, 26, 5, "y")]


def hose():
    return [C(44, 56, 30, "gr"), C(44, 56, 20, "gr2"), C(44, 56, 12, "w"), L([(70, 70), (90, 84)], "gr", 6), R(86, 80, 10, 8, "y", 2)]


def birdhouse():
    return [Pg([(20, 40), (50, 14), (80, 40)], "r"), R(26, 38, 48, 40, "wd"), C(50, 54, 8, "k"), L([(50, 66), (50, 72)], "wd2", 3), L([(50, 78), (50, 92)], "wd2", 5)]


def seed_packet():
    return [R(26, 14, 48, 72, "w", 2), R(26, 14, 48, 10, "a"), C(50, 50, 14, "y"), C(50, 50, 6, "wd2"), R(32, 70, 36, 4, "m", 1)]


def shears():
    return [Pg([(48, 52), (60, 10), (64, 12), (54, 52)], "m"), Pg([(52, 52), (40, 10), (36, 12), (46, 52)], "m2"),
            L([(50, 54), (34, 88)], "a", 6), L([(50, 54), (66, 88)], "a", 6), C(50, 52, 3, "k")]


def lawnmower():
    return [R(20, 52, 54, 20, "a", 4), R(28, 44, 30, 10, "k", 3), L([(70, 54), (92, 16)], "k", 3), L([(84, 16), (96, 16)], "k", 4)] + \
           wheel(30, 76, 8) + wheel(66, 76, 8)


def boots():
    return [Pg([(20, 20), (42, 20), (42, 70), (58, 76), (58, 88), (20, 88)], "a"), R(20, 82, 38, 6, "a2", 2),
            Pg([(54, 20), (76, 20), (76, 70), (92, 76), (92, 88), (54, 88)], "a2"), R(54, 82, 38, 6, "k", 2)]


def tulip():
    return [L([(50, 88), (50, 40)], "gr2", 3.5), Pg([(50, 80), (34, 52), (38, 50), (50, 70)], "gr"), Pg([(50, 74), (66, 48), (62, 46), (50, 64)], "gr2"),
            Pg([(36, 22), (42, 34), (50, 20), (58, 34), (64, 22), (66, 40), (58, 48), (42, 48), (34, 40)], "a"), Pg([(50, 20), (58, 34), (50, 46), (42, 34)], "a2")]


def daisy():
    out = [L([(50, 88), (50, 50)], "gr2", 3), E(42, 74, 8, 3.5, "gr")]
    out += [E(50 + 15 * math.cos(math.radians(a)), 36 + 15 * math.sin(math.radians(a)), 7, 4.5, "w") for a in range(0, 360, 30)]
    return out + [C(50, 36, 8, "y")]


def daffodil():
    out = [L([(50, 88), (50, 52)], "gr2", 3), Pg([(50, 86), (40, 60), (44, 58)], "gr")]
    out += [Pg([(50, 38), (50 + 20 * math.cos(math.radians(a - 22)), 38 + 20 * math.sin(math.radians(a - 22))),
                (50 + 24 * math.cos(math.radians(a)), 38 + 24 * math.sin(math.radians(a))),
                (50 + 20 * math.cos(math.radians(a + 22)), 38 + 20 * math.sin(math.radians(a + 22)))], "y") for a in range(0, 360, 60)]
    return out + [C(50, 38, 10, "fire"), C(50, 38, 6, "y2")]


def lavender():
    out = []
    for dx in (-12, 0, 12):
        out.append(L([(50 + dx * 0.4, 88), (50 + dx, 24)], "gr2", 2.2))
        for k in range(6):
            out.append(E(50 + dx * (1 - k * 0.02) + (2 if k % 2 else -2), 26 + k * 7, 3.2, 4.4, "c" if dx else "b"))
    return out + [R(40, 78, 20, 6, "wd", 2)]


def butterfly():
    return [E(36, 38, 16, 14, "a"), E(64, 38, 16, 14, "a"), E(38, 62, 12, 11, "b"), E(62, 62, 12, 11, "b"),
            C(34, 38, 5, "y"), C(66, 38, 5, "y"), R(47, 30, 6, 42, "k", 3), L([(49, 30), (42, 16)], "k", 1.8), L([(51, 30), (58, 16)], "k", 1.8)]


def bee():
    return [E(40, 34, 14, 10, "g"), E(60, 32, 14, 10, "g"), E(50, 56, 24, 17, "y"), R(40, 42, 6, 28, "k", 2), R(54, 42, 6, 28, "k", 2),
            C(74, 54, 8, "k"), C(76, 52, 2, "w"), Pg([(26, 56), (18, 54), (26, 60)], "k")]


def sprig():
    out = [L([(26, 86), (40, 60), (56, 36), (72, 14)], "gr2", 3)]
    for k, (x, y) in enumerate(((36, 66), (46, 52), (56, 38), (64, 26))):
        out.append(E(x - 9, y - 2, 9, 4.5, "gr"))
        out.append(E(x + 7, y + 5, 9, 4.5, "gr2" if k % 2 else "gr"))
    return out


def blossom_branch():
    out = [L([(12, 70), (40, 56), (64, 50), (90, 34)], "wd2", 4), L([(40, 56), (50, 36)], "wd2", 3)]
    for (x, y) in ((50, 34), (66, 48), (84, 34), (30, 60)):
        out += [C(x + 6 * math.cos(math.radians(a)), y + 6 * math.sin(math.radians(a)), 5, "r" if False else "a") for a in range(0, 360, 72)]
        out.append(C(x, y, 3, "y"))
    return out


def bird():
    return [E(46, 54, 22, 16, "a"), C(68, 40, 11, "a"), Pg([(78, 38), (90, 41), (78, 44)], "y"), C(71, 37, 2, "k"),
            Pg([(36, 50), (56, 48), (44, 66)], "a2"), Pg([(24, 52), (8, 44), (12, 58)], "a2"), L([(44, 70), (42, 80)], "k", 2), L([(52, 70), (54, 80)], "k", 2)]


def watering_flowers():
    return [R(26, 50, 36, 34, "a", 5), Pg([(62, 58), (82, 40), (86, 44), (64, 68)], "a"), L(arc(44, 50, 13, 180, 360), "a2", 4),
            C(84, 26, 3, "g"), C(90, 32, 2.5, "g"), C(80, 20, 2, "g")]


# name -> (draw function, words used in titles and keywords)
PACKS = {
    "transport": ("Transport", [(car, "car"), (bus, "bus"), (truck, "truck"), (bicycle, "bicycle"), (scooter, "kick scooter"), (plane, "airplane"),
                                (train, "train"), (ship, "ship"), (helicopter, "helicopter"), (van, "delivery van"), (motorbike, "motorbike")],
                  ["vehicles", "transportation", "travel", "traffic", "commute", "logistics"]),
    "packaging": ("Packaging", [(box_cardboard, "cardboard box"), (bottle, "bottle"), (jar, "jar"), (can, "tin can"), (paper_bag, "paper bag"),
                                (coffee_cup, "coffee cup"), (tube, "cosmetic tube"), (pouch, "pouch"), (milk_carton, "milk carton"), (gift, "gift box")],
                  ["packaging", "product", "container", "branding", "retail", "mockup"]),
    "home": ("Home and Kitchen", [(sofa, "sofa"), (lamp, "floor lamp"), (chair, "chair"), (table, "table"), (plant_pot, "house plant"),
                                  (kettle, "kettle"), (mug, "mug"), (pan, "frying pan"), (fridge, "fridge"), (washer, "washing machine"),
                                  (wall_clock, "wall clock")],
             ["home", "furniture", "kitchen", "interior", "appliances", "household"]),
    "camping": ("Camping", [(tent, "tent"), (campfire, "campfire"), (backpack, "backpack"), (lantern, "lantern"), (axe, "axe"), (compass, "compass"),
                            (canteen, "canteen"), (binoculars, "binoculars"), (mountain, "mountains"), (pine, "pine tree"), (sleeping_bag, "sleeping bag")],
                ["camping", "hiking", "outdoor", "adventure", "travel", "nature"]),
    "farm": ("Farm", [(tractor, "tractor"), (barn, "barn"), (hay_bale, "hay bale"), (watering_can, "watering can"), (pitchfork, "pitchfork"),
                      (wheelbarrow, "wheelbarrow"), (sack, "grain sack"), (sunflower, "sunflower"), (corn, "corn"), (milk_can, "milk can")],
             ["farm", "agriculture", "farming", "rural", "harvest", "countryside"]),
    "emergency": ("Emergency Services", [(fire_truck, "fire truck"), (ambulance, "ambulance"), (police_car, "police car"), (extinguisher, "fire extinguisher"),
                                         (first_aid, "first aid kit"), (hydrant, "fire hydrant"), (traffic_cone, "traffic cone"), (helmet, "safety helmet"),
                                         (megaphone, "megaphone"), (radio, "walkie talkie"), (siren, "siren light")],
                  ["emergency", "rescue", "safety", "first responders", "fire department", "public service"]),
    "office": ("Office", [(laptop, "laptop"), (smartphone, "smartphone"), (printer, "printer"), (desk_lamp, "desk lamp"), (stapler, "stapler"),
                          (folder, "folder"), (clipboard, "clipboard"), (calculator, "calculator"), (briefcase, "briefcase"), (pen_holder, "pen holder"),
                          (desk_calendar, "desk calendar")],
               ["office", "business", "workplace", "stationery", "work", "supplies"]),
    "spring": ("Spring Flowers", [(tulip, "tulip"), (daisy, "daisy"), (daffodil, "daffodil"), (sunflower, "sunflower"), (lavender, "lavender"),
                                  (butterfly, "butterfly"), (bee, "bee"), (sprig, "leafy sprig"), (blossom_branch, "blossom branch"), (bird, "bird"),
                                  (flower_pot, "flower pot")],
               ["spring", "flowers", "floral", "botanical", "springtime", "garden"]),
    "garden": ("Gardening", [(watering_can, "watering can"), (shovel, "shovel"), (rake, "rake"), (gloves, "garden gloves"), (flower_pot, "flower pot"),
                             (hose, "garden hose"), (birdhouse, "birdhouse"), (seed_packet, "seed packet"), (shears, "pruning shears"),
                             (lawnmower, "lawn mower"), (boots, "rubber boots")],
               ["gardening", "garden", "landscaping", "spring", "plants", "yard work"]),
}
LOOKS = ["flat", "outline", "line", "duotone"]
LOOK_WORD = {"flat": "Flat", "outline": "Cartoon", "line": "Line Art", "duotone": "Duotone", "sticker": "Die Cut"}


# ----------------------------------------------------------------------------- colors and drawing
def roles(rng, pal, look, bg):
    acc = [c for c in pal.colors if 0.04 < luminance(c) < 0.8] or ["#4F86F7", "#F25F5C", "#FFB400"]
    acc = sorted(acc, key=lambda c: -contrast(c, bg))[:3]
    while len(acc) < 3:
        acc.append(shade(acc[0], 0.35 if len(acc) == 1 else -0.25))
    k = rng.choice(["#2B2D42", "#263238", "#3A2E39", "#1F2933"])
    r = {"a": acc[0], "b": acc[1], "c": acc[2], "k": k, "w": "#FFFFFF", "l": "#F1F1F1", "m": "#B8C2CC", "m2": "#7E8C99",
         "g": "#BFE6FA", "wd": "#D2A679", "wd2": "#8D6E63", "y": "#FFC93C", "y2": "#E0A800", "r": "#E5484D", "gr": "#6BBF59",
         "gr2": "#3E8E41", "fire": "#FF8A00"}
    if look == "duotone":           # everything in two hues: the main accent and the ink
        a = acc[0]
        for key in list(r):
            if key in ("w", "l", "g"):
                r[key] = mix(a, "#FFFFFF", 0.85)
            elif key in ("k", "m2", "wd2", "gr2", "y2"):
                r[key] = shade(a, -0.45)
            elif key != "a":
                r[key] = mix(a, "#FFFFFF", 0.45) if key in ("m", "wd", "y", "gr") else a
    for key in ("a", "b", "r", "gr", "wd", "y"):
        r.setdefault(key + "2", shade(r[key], -0.22))
    r["a2"], r["b2"], r["r2"] = shade(r["a"], -0.22), shade(r["b"], -0.22), shade(r["r"], -0.22)
    return r


def draw(doc, layer, items, cx, cy, size, look, cols, lw_unit=1.0):
    """Draw one object (a 100 x 100 drawing) centred on (cx, cy) at `size` pixels across."""
    s = size / 100.0
    X = lambda x: cx + (x - 50) * s
    Y = lambda y: cy + (y - 50) * s
    ink = cols["k"]
    ow = 2.2 * s * lw_unit
    shapes = []
    for it in items:
        kind = it[0]
        if kind == "L":
            _, pts, role, w = it
            col = ink if look == "line" else cols[role]
            shapes.append(Shape(polygon([(X(x), Y(y)) for x, y in pts], closed=False), stroke=col, width=w * s * (1.0 if look != "line" else 0.9),
                                cap="round", join="round"))
            continue
        if kind == "R":
            _, x, y, w, h, role, r = it
            path = rounded_rect(X(x), Y(y), w * s, h * s, r * s) if r else rect(X(x), Y(y), w * s, h * s)
        elif kind == "C":
            _, x, y, r, role = it
            path = circle(X(x), Y(y), r * s)
        elif kind == "E":
            _, x, y, rx, ry, role = it
            path = ellipse(X(x), Y(y), rx * s, ry * s)
        else:
            _, pts, role = it
            path = polygon([(X(x), Y(y)) for x, y in pts])
        fill = cols[role]
        if look != "line" and contrast(fill, doc.background or "#FFFFFF") < 1.12:     # white parts on a white page
            fill = mix(fill, "#9AA7B4", 0.28)
        if look == "line":
            fill = mix(fill, "#FFFFFF", 0.78) if role in ("a", "b", "c", "r", "y", "gr", "fire") else "#FFFFFF"
            shapes.append(Shape(path, fill=fill, stroke=ink, width=ow * 0.9))
        elif look == "outline":
            shapes.append(Shape(path, fill=fill, stroke=ink, width=ow))
        else:
            shapes.append(Shape(path, fill=fill))
    if look == "sticker":           # die-cut white border and a soft shadow behind the whole object
        halo = []
        for sh in shapes:
            w = 9.0 * s + (sh.width or 0)
            halo.append(Shape(sh.path, fill="#FFFFFF", stroke="#FFFFFF", width=w * 2, join="round", cap="round", evenodd=sh.evenodd))
        sh_col = mix(doc.background or "#FFFFFF", "#000000", 0.18)
        shadow = [Shape(h.path.translate(size * 0.012, size * 0.018), fill=sh_col, stroke=sh_col, width=h.width, join="round", cap="round")
                  for h in halo]
        shapes = shadow + halo + shapes
    for sh in shapes:
        doc.add(layer, sh)


# ----------------------------------------------------------------------------- sheets
def _grid(n, W, H):
    best = None
    for cols in range(2, 7):
        rows = math.ceil(n / cols)
        cell = min(W / cols, H / rows)
        if best is None or cell > best[0]:
            best = (cell, cols, rows)
    return best[1], best[2]


def sheet(rng, W, H, pal, pack, look=None):
    title, items, tags = PACKS[pack]
    look = look or rng.choice(LOOKS)
    light = rng.random() < 0.7
    bg = "#FFFFFF" if light else mix(rng.choice(pal.colors or ["#EEEEEE"]), "#FFFFFF", 0.82)
    if look == "sticker":
        bg = rng.choice(["#FFFFFF", mix(rng.choice(pal.colors or ["#EEEEEE"]), "#FFFFFF", 0.7), "#F3F0EA"])
    cols = roles(rng, pal, look, bg)
    n = min(len(items), rng.choice([6, 9, 9, 12]))
    chosen = rng.sample(items, n)
    doc = Doc(W, H, bg)
    m = min(W, H) * 0.06
    gc, gr = _grid(n, W - 2 * m, H - 2 * m)
    cw, ch = (W - 2 * m) / gc, (H - 2 * m) / gr
    size = min(cw, ch) * (0.72 if look == "sticker" else 0.78)
    oy = (H - 2 * m - gr * ch) / 2
    for i, (fn, name) in enumerate(chosen):
        c, r = i % gc, i // gc
        row_n = min(gc, n - r * gc)              # centre a short last row
        x0 = m + (W - 2 * m - row_n * cw) / 2
        draw(doc, "Objects", fn(), x0 + c * cw + cw / 2, m + oy + r * ch + ch / 2, size, look, cols)
    names = [nm for _, nm in chosen]
    lk = LOOK_WORD[look]
    noun = "Stickers" if look == "sticker" else "Illustrations"
    head = _join([x.title() for x in names[:4]])
    full = (f"{title} Vector Set, {n} {lk} {noun} of {head} and More Isolated on {'White' if bg == '#FFFFFF' else 'a Light'} Background, "
            f"{'Die Cut Stickers for Print on Demand and Planners' if look == 'sticker' else 'Icons for Web, Infographics and Print'}")
    shorts = [f"{title} {lk} {noun} Set with {head}", f"{title} {lk} {noun} Set with {_join([x.title() for x in names[:3]])}",
              f"{title} {lk} {noun} Set"]
    desc = (f"Set of {n} {lk.lower()} vector {noun.lower()} of {title.lower()}: {_join(names)}. Each object is a separate element, "
            f"isolated and easy to edit.")
    info = {"kind": "ornament", "style": pack if look != "sticker" else "stickers", "subject": f"{title} {lk} {noun} Set",
            "motifs": names[:6], "tags": tags + [f"{title.lower()} icons", f"{title.lower()} set", "collection", "isolated", "objects"] +
            (["stickers", "sticker sheet", "die cut", "print on demand", "planner stickers"] if look == "sticker" else [lk.lower(), "illustration set"]),
            "colors": [cols["a"], cols["b"]], "bg": bg, "size_class": "design_elements", "themed": True,
            "title_parts": (full, shorts, desc), "must": [f"{title.lower()} set" if pack != "home" else "home objects", "vector set",
                                                          "stickers" if look == "sticker" else "illustration"],
            "generic_key": "object",
            # what singles() needs to redraw each object on its own
            "pack": pack, "look": look, "roles": cols, "names": names, "pack_title": title}
    return doc, info


def _join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def singles(info, size=4000):
    """Every object of a sheet on its own square artboard, same look and colors, with its own title."""
    if info.get("pack") not in PACKS:
        return []
    title, items, tags = PACKS[info["pack"]]
    fns = dict((nm, fn) for fn, nm in items)
    look, cols = info["look"], info["roles"]
    out = []
    for nm in info["names"]:
        doc = Doc(size, size, "#FFFFFF" if look != "sticker" else info["bg"])
        draw(doc, "Object", fns[nm](), size / 2, size / 2, size * (0.66 if look == "sticker" else 0.74), look, cols)
        lk = LOOK_WORD[look]
        what = "Sticker" if look == "sticker" else ("Icon" if look == "line" else "Illustration")
        T = nm.title()
        full = (f"{T} {lk} Vector {what} Isolated on White Background, {title} Clip Art for Web, Infographics, Apps and Print"
                if look != "sticker" else f"{T} Die Cut Sticker with White Border, {lk} {title} Vector Clip Art for Print on Demand and Planners")
        shorts = [f"{T} {lk} Vector {what} Isolated on White", f"{T} {lk} {what}", T]
        desc = f"{lk.lower()} vector {what.lower()} of a {nm}, part of a {title.lower()} collection. Isolated, easy to edit and recolor."
        out.append((doc, {"kind": "ornament", "style": info["style"], "subject": f"{T} {what}", "motifs": [nm],
                          "tags": [nm, f"{nm} icon", f"{nm} illustration", "isolated", "clip art", "single object"] + tags[:5],
                          "colors": info["colors"], "bg": doc.background, "size_class": "design_elements", "themed": True,
                          "title_parts": (full, shorts, desc), "must": [nm, "vector", "isolated"], "generic_key": "object", "single": True}))
    return out


STYLES = {k: f"{v[0]} collection" for k, v in PACKS.items()}
STYLES["stickers"] = "Sticker sheet (any collection)"


def _mk(pack):
    return lambda rng, W, H, pal: sheet(rng, W, H, pal, pack)


GENERATORS = {k: _mk(k) for k in PACKS}
GENERATORS["stickers"] = lambda rng, W, H, pal: sheet(rng, W, H, pal, rng.choice(list(PACKS)), "sticker")


from . import retroshapes as _rs  # noqa: E402
STYLES.update(_rs.STYLES)
GENERATORS.update(_rs.GENERATORS)


from . import trends2 as _t2  # noqa: E402
STYLES["gems"] = "Rhinestones and gems (Y2K crystals)"
GENERATORS["gems"] = _t2.gems
STYLES["grunge_stars"] = "Grunge stars and starbursts"
GENERATORS["grunge_stars"] = _t2.grunge_stars


from . import trends3 as _t3  # noqa: E402
STYLES["halftone_collage"] = "Halftone collage stickers"
GENERATORS["halftone_collage"] = _t3.halftone_collage
STYLES["rhinestone_frame"] = "Rhinestone frames"
GENERATORS["rhinestone_frame"] = _t3.rhinestone_frame
STYLES["scrapbook_kit"] = "Scrapbook elements kit"
GENERATORS["scrapbook_kit"] = _t3.scrapbook_kit


from . import trends5 as _t5  # noqa: E402
STYLES["torn_paper"] = "Torn paper pieces"
GENERATORS["torn_paper"] = _t5.torn_paper
STYLES["marker_boxes"] = "Marker text boxes and doodles"
GENERATORS["marker_boxes"] = _t5.marker_boxes
STYLES["flame_stickers"] = "Racing flame stickers"
GENERATORS["flame_stickers"] = _t5.flame_stickers

from . import refs8 as _r8   # noqa: E402
_r8.register(STYLES, GENERATORS, ('card_suits',))


from . import retro3d as _r3  # noqa: E402,F401  (loaded first: its parts import each other)
from . import geoart54 as _g54  # noqa: E402
STYLES.update(_g54.SHEETS)
GENERATORS.update(_g54.SHEET_GEN)

from . import moods as _md  # noqa: E402
STYLES.update(_md.STYLES)
GENERATORS.update(_md.GENERATORS)
from . import geoart60 as _g60  # noqa: E402
STYLES["medieval_set"] = "Medieval fantasy set"
GENERATORS["medieval_set"] = _g60.medieval_set
GENERATORS["flame_stickers"] = _g60.flames
STYLES["flame_stickers"] = "Fire flames"
