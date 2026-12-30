"""More toy bricks, drawn with the engine of bricks.py (general shapes; blank studs, no figures, brands or known sets):
  brick_animals  - dinosaur, penguin, turtle, rabbit, fish, elephant
  brick_rides    - car, steam train, sailing boat, airplane, truck
  brick_holidays - Christmas tree, snowman, present, pumpkin, Easter egg
  brick_rooms    - a room seen from above: bedroom, living room, kitchen, office
  brick_shapes   - balls, rings, spiral stairs, pyramids, twisted towers, rainbows, cube fractals
  brick_frame    - bricks round the edge of the page, with room for words in the middle
  brick_kit      - a set of single bricks, plates, round ones and slopes, sorted
  brick_pattern  - seamless patterns (with the Seamless patterns)
What can be chosen on the Create page is in OPTIONS."""
import math

from . import anim, bricklight as light, iso, params
from .bricks import (_ANY, _BACK, _COLORS, _FINISH, _apart, _around, _ball, _colors, _ground, _known, _merge, _pick, _ramp_of, _say, _solid, BLACK, BRICK, Build, GLASS, joint, Kit, LEAF, PLATE, STONE,
                     TAGS, WHITE, WOOD)
from .core import Doc, Shape, circle, luminance, polygon, rect, rounded_rect, shade

TAU = math.tau
ORANGE, YELLOW, RED, BLUE, PINK = "#FF8A1E", "#F7C61A", "#D9262C", "#1C62C4", "#F78FA7"


def _put(v, x, y, z, dx, dy, dz, c):
    """A block of cells."""
    for i in range(dx):
        for j in range(dy):
            for k in range(dz):
                v[x + i, y + j, z + k] = c


# ------------------------------------------------------------------ animals
def _dinosaur(c):
    G = next((q for q in c if q in (LEAF, "#C6E8B5", "#2F8F83", "#6E7F45")), LEAF)

    def f(x, y, z):
        spot = math.sin(x * 1.7 + y) + math.sin(z * 1.9 - x * 0.6) > 1.25
        for lx in (-3.5, 2.5):
            if abs(x - lx) < 1.1 and 1 < abs(y) < 3 and z < 5:
                return shade(G, -0.15)
        if _ball(x, y, z, -0.5, 0, 6.4, 5.6, 3.4, 3.7):
            return shade(G, -0.25) if spot else shade(G, 0.3) if z < 4.9 else G
        if 14.4 < z < 18 and 4.5 < x < 9.2 and abs(y) < 2.1:
            if y > 1 and 6 < x < 7 and 15.6 < z < 16.8:
                return BLACK
            return G if z < 16.8 or x < 8 else None
        t = (z - 7) / 9
        if 7 < z < 16.6 and abs(x - (3.6 + 2.6 * t)) < 1.7 - 0.3 * t and abs(y) < 1.6:
            return shade(G, -0.25) if spot else G
        if -11.5 < x < -4 and abs(y) < 1.1 and abs(z - (6 + (x + 4) * 0.6)) < 1.5 + (x + 11.5) * 0.09 and z > 0:
            return G
    return _solid(24, 8, 15, f)


def _penguin(c):
    N = "#2E3A55"

    def f(x, y, z):
        a = abs(x)
        if z < 1.2:
            return ORANGE if 1 <= a < 3 and -1 < y < 5 else None
        if z < 8.4:                                                           # the body, its front flat
            if a < 4 and -4 < y < 3 and not (a > 3 and (y < -3 or y > 2 or z > 7.2)):
                return WHITE if y > 2 and a < 3 else N
            return shade(N, -0.15) if 4 < a < 5 and -2 < y < 1 and 2.4 < z < 7.2 else None
        if z < 9.6:                                                           # a scarf
            return RED if a < 4 and -3 < y < 4 and not (a > 3 and (y > 3 or y < -2)) else None
        if z < 14.4:
            if 3 < y < 5 and a < 1 and 10.8 < z < 12:
                return ORANGE
            if a < 4 and -3 < y < 3 and not (a > 3 and (y > 2 or y < -2 or z > 13.2)):
                if y > 2:
                    return BLACK if 1 < a < 2 and 12 < z < 13.2 else WHITE if a < 3 and z < 13.2 else N
                return N
    return _solid(12, 12, 13, f)


def _turtle(c):
    skin = "#8CC63F"

    def f(x, y, z):
        if 1.2 < z < 9 and _ball(x, y, z, -0.6, 0, 2.2, 6.4, 5.4, 6.0):
            if z < 2.4:
                return "#E8C77A"
            return "#1F7A44" if (int((x + 20) / 2) + int((y + 20) / 2) + int(z / 2.4)) % 3 else "#37A860"
        if 5 < x < 10 and abs(y) < 2.1 and 2.4 < z < 7.2 and not (x > 9 and (z > 6 or z < 3.6)):
            if y > 1 and 8 < x < 9 and 4.8 < z < 6:
                return BLACK
            return skin
        if z < 2.4 and any(_ball(x, y, 0, lx, ly, 0, 2.1, 1.6) for lx in (-4, 3.4) for ly in (-4.6, 4.6)):
            return skin
        if -8.6 < x < -6 and abs(y) < 0.8 and 1.2 < z < 2.4:
            return skin
    return _solid(20, 13, 8, f)


def _rabbit(c):
    F, IN = "#E9E4DC", PINK

    def f(x, y, z):
        a = abs(x)
        if z < 1.2 and 1 <= a < 3.1 and y > 1:
            return WHITE if y < 5 else None
        if a < 4 and -4 < y < 3 and z < 7.2 and not (a > 3 and (y > 2 or y < -3 or z > 6)):
            return WHITE if y > 2 and a < 2 else F
        if -6 < y < -4 and a < 1.1 and 1.2 < z < 3.6:
            return WHITE
        if a < 4 and -2 < y < 4 and 7.2 < z < 13.2 and not (a > 3 and (z > 12 or z < 8.4 or y > 3)):
            if y > 3:
                if 1 < a < 3 and 10.8 < z < 12:
                    return BLACK
                if a < 1 and 9.6 < z < 10.8:
                    return IN
                if a < 2 and z < 9.6:
                    return WHITE
            return F
        if 1 < a < 3 and 0 < y < 2 and 13.2 < z < 19.2:
            return IN if y > 1 and z < 18 and a < 2 else F
    return _solid(10, 12, 16, f)


def _fish(c):
    F = ORANGE

    def f(x, y, z):
        if z < 2.4 and math.hypot(x, y) < 2.1:
            return "#E86A92" if z > 1.2 else "#C94F7C"
        q = z - 7.2
        if _ball(x, y, q, 1, 0, 0, 7, 2.8, 4.9):
            if abs(y) > 1 and 4 < x < 6 and 0.6 < q < 2:
                return BLACK
            return WHITE if -0.6 < x < 1.2 or -4.4 < x < -3 else F
        if -10 < x < -5 and abs(y) < 1.1 and abs(q) < (-x - 4.4) * 0.95:
            return shade(F, -0.18) if x < -8 else F
        if -3 < x < 3 and abs(y) < 1.1 and 3.6 < q < 6.4 - abs(x) * 0.2:
            return shade(F, -0.18)
    return _solid(22, 7, 12, f)


def _elephant(c):
    E = "#93A1B5"

    def f(x, y, z):
        if z < 5 and any(abs(x - lx) < 1.6 for lx in (-4.5, 1.5)) and 1 < abs(y) < 4:
            return WHITE if z < 1.2 and x - (-4.5 if x < -1 else 1.5) > 0.6 else shade(E, -0.08)
        if _ball(x, y, z, -1.6, 0, 7.6, 5.8, 4.3, 4.3):
            return E
        if 3 < x < 5 and 3 < abs(y) < 6.1 and 6 < z < 12 and not (abs(y) > 5 and (z < 7.2 or z > 10.8)):
            return PINK if x > 4 and abs(y) < 5 and 7.2 < z < 10.8 else shade(E, -0.16)
        if _ball(x, y, z, 5.4, 0, 9.4, 3.3, 3.1, 3.4):
            if y > 1.6 and 6 < x < 7.6 and 9.6 < z < 10.8:
                return BLACK
            return E
        if 8 < x < 10 and abs(y) < 1.1 and 1.2 < z < 9.6 or 10 <= x < 11 and abs(y) < 1.1 and 1.2 < z < 2.4:
            return shade(E, 0.1) if int(z / BRICK) % 2 else E
        if 7 < x < 10 and 1 < abs(y) < 2.1 and 6 < z < 7.2:
            return WHITE
        if -9 < x < -7 and abs(y) < 0.8 and 6 < z < 8.4:
            return shade(E, -0.2)
    return _solid(24, 13, 11, f)


ANIMALS = {
    "dinosaur": ("Dinosaur", _dinosaur, ["dinosaur", "long neck", "prehistoric"]), "penguin": ("Penguin", _penguin, ["penguin", "winter animal", "bird"]), "turtle": ("Turtle", _turtle, ["turtle", "tortoise", "shell"]),
    "rabbit": ("Rabbit", _rabbit, ["rabbit", "bunny", "pet"]), "fish": ("Striped Fish", _fish, ["fish", "tropical fish", "ocean"]), "elephant": ("Elephant", _elephant, ["elephant", "safari", "wildlife"]),
}


# ------------------------------------------------------------------ things that go
def _wheel(x, y, z, cx, r, cz=None):
    return math.hypot(x - cx, z - (cz or r)) < r


def _car(c):
    def f(x, y, z):
        for cx in (-4, 4):
            if _wheel(x, y, z, cx, 2.3) and abs(y) > 2.6:
                return STONE if math.hypot(x - cx, z - 2.3) < 0.8 else BLACK
        if 1.2 < z < 4.8 and abs(x) < 8 and abs(y) < 4:
            if any(_wheel(x, y, z, cx, 2.9, 2.3) for cx in (-4, 4)) and abs(y) > 2.6:
                return None
            if x > 7 and 3.6 < z and abs(y) > 2:
                return "#FFE27A"
            if x > 7 and z < 2.4 or x < -7 and z < 2.4:
                return STONE
            return c[0]
        if 4.8 < z < 9.6 and -5 + (z - 4.8) * 0.2 < x < 3.4 - (z - 4.8) * 0.4 and abs(y) < 3.1:
            if z > 8.4:
                return c[0]
            return c[0] if -1.6 < x < -0.4 or x < -4 and abs(y) > 2 else GLASS
        if 9.6 < z < 10.8 and -3 < x < 1 and abs(y) < 2.1:                    # luggage on the roof
            return WOOD if x < -1 else c[1]
    return _solid(18, 9, 9, f)


def _train(c):
    def f(x, y, z):
        for cx, r in ((-6, 2.5), (-1, 1.7), (2.6, 1.7), (6.2, 1.7)):
            if _wheel(x, y, z, cx, r) and 2.6 < abs(y) < 4:
                return c[1] if math.hypot(x - cx, z - r) < 0.9 else BLACK
        if 2.4 < z < 3.6 and abs(x) < 9 and abs(y) < 3.1:
            return RED if c[0] != RED else BLACK
        if 8 < x < 10.4 and z < 2.6 and abs(y) < 3.1 - (x - 8) * 0.7:
            return STONE
        if x < -3 and x > -9 and abs(y) < 3.6 and 3.6 < z < 12:
            if 7.2 < z < 9.6 and (-7.4 < x < -4.6 and abs(y) > 2.6):
                return GLASS
            return c[0]
        if -10 < x < -2 and abs(y) < 4.2 and 12 < z < 13.2:
            return BLACK
        if -3 < x < 8 and math.hypot(y, z - 6.4) < 2.9:
            return YELLOW if abs(x - 0.5) < 0.6 or abs(x - 4.5) < 0.6 else STONE if x > 7 and math.hypot(y, z - 6.4) < 1.2 else c[2]
        if abs(x - 6) < (1.1 if z < 12 else 1.6) and abs(y) < (1.1 if z < 12 else 1.6) and 8.4 < z < 13.2:
            return BLACK
        if abs(x - 2) < 1.1 and abs(y) < 1.1 and 8.4 < z < 10.8:
            return YELLOW
    return _solid(22, 9, 11, f)


def _boat(c):
    def f(x, y, z):
        w = 3.6 * (1 - max(0, (x - 1) / 9.5) ** 2) - (2.4 - z) * 0.35
        if z < 3.6 and -7.5 < x < 9 and abs(y) < w:
            return WHITE if z > 2.4 else c[0]
        if -5 < x < -1.5 and abs(y) < 2 and 3.6 < z < 6:
            return GLASS if 4.8 > z and abs(y) > 1 and x > -4 else c[1]
        if abs(x) < 1 and abs(y) < 1 and 3.6 < z < 22.8:
            return WOOD if x > 0 else None
        if 1 <= x < 1.5 + (21.6 - z) * 0.42 and 0 <= y < 1 and 6 < z < 21.6:
            return c[0] if int(z / 2.4) % 3 == 1 else WHITE
        if -(1.2 + (19 - z) * 0.38) < x <= 0 and 0 <= y < 1 and 7.2 < z < 19:
            return c[1]
        if 22.8 < z < 24 and -2 < x < 1 and 0 <= y < 1:
            return RED
    return _solid(20, 9, 20, f)


def _plane(c):
    def f(x, y, z):
        if z < 3.6:
            return STONE if abs(x) < 1.1 and abs(y) < 1.1 else None
        q = z - 6.6
        r = 2.7 if -4 < x < 7 else 2.7 - (x - 7) * 0.8 if x >= 7 else 2.7 - (-4 - x) * 0.27
        if -10.4 < x < 9.6 and math.hypot(y, q - (0.6 if x < -4 else 0)) < r:
            if x > 5 and 0.6 < q and x < 8:
                return GLASS
            if -4 < x < 5 and int(x + 20) % 2 and 0 < q < 1.4 and abs(y) > 1:
                return GLASS
            return c[0] if q < -0.8 else WHITE
        if 5.2 < z < 6.4 and -1.6 - abs(y) * 0.22 < x < 2.8 - abs(y) * 0.32 and abs(y) < 11:
            return c[0] if abs(y) > 9 else c[1]
        if 3.8 < z < 5.2 and abs(abs(y) - 5) < 1.1 and -1 < x < 3:
            return STONE if x < 2 else BLACK
        if -10.4 < x < -7.4 + max(0, 10 - z) * 0.5 and abs(y) < 0.8 and 7.2 < z < 13.2:
            return c[0]
        if -10.4 < x < -7.6 and abs(y) < 4.2 and 7.6 < z < 8.6:
            return c[1]
    return _solid(22, 22, 11, f)


def _truck(c):
    def f(x, y, z):
        for cx in (-6, -2.4, 6):
            if _wheel(x, y, z, cx, 1.9) and abs(y) > 2.6:
                return STONE if math.hypot(x - cx, z - 1.9) < 0.7 else BLACK
        if 1.2 < z < 3.6 and abs(x) < 9 and abs(y) < 3.6:
            return BLACK if abs(y) < 2.6 or z > 2.4 else None
        if 3 < x < 9 and abs(y) < 4 and 3.6 < z < 10.8:
            if z > 7.2 and (x > 8):
                return None
            if 7.2 < z < 9.6 and (abs(y) > 3 and x < 7 and x > 4 or x > 7 and abs(y) < 3):
                return GLASS
            if x > 8 and 3.6 < z < 4.8 and abs(y) > 2:
                return "#FFE27A"
            return c[0]
        if -9 < x < 2 and abs(y) < 4 and 3.6 < z < 7.2:                       # an open box with a load of coloured bricks
            if x < -8 or x > 1 or abs(y) > 3 or z < 4.8:
                return c[1]
        if -8 < x < 1 and abs(y) < 3 and 4.8 < z < 9.6 - 0.35 * abs(x + 3.5) - 0.3 * abs(y):
            return [c[2], c[3], RED, YELLOW, BLUE, LEAF][(int(x + 20) // 2 * 7 + int(y + 20) // 2 * 3 + int(z / BRICK) * 5) % 6]
    return _solid(20, 9, 10, f)


RIDES = {
    "car": ("Car", _car, ["car", "road trip", "automobile"]), "train": ("Steam Train", _train, ["train", "steam train", "locomotive", "railway"]), "boat": ("Sailing Boat", _boat, ["sailboat", "sailing", "sea"]),
    "plane": ("Airplane", _plane, ["airplane", "travel", "flight"]), "truck": ("Truck", _truck, ["truck", "dump truck", "delivery"]),
}


# ------------------------------------------------------------------ holidays
def _xmas_tree(c):
    balls = [RED, YELLOW, BLUE, WHITE, PINK]

    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 2.4:
            for gx, gy, col, rib in ((6, 5, RED, YELLOW), (2.5, 7, BLUE, WHITE), (7, 1, YELLOW, RED)):
                if abs(x - gx) < 1.6 and abs(y - gy) < 1.6:
                    return rib if abs(x - gx) < 0.6 or abs(y - gy) < 0.6 else col
            return WOOD if r < 1.5 else None
        if z > 20.4:
            return YELLOW if (abs(x) < 1.1 and abs(y) < 1.1 and z < 22.8) or (z < 22 and abs(x) < 2.1 and abs(y) < 1.1) else None
        k = (z - 2.4) % 6 / 6
        R = 8.2 * (1 - (z - 2.4) / 20) + 1.4 * (0.5 - k)
        if r < R:
            if r > R - 1.3:
                q = int((a + math.pi) / TAU * 11 + int(z / BRICK) * 0.8)
                if (q * 5 + int(z / BRICK) * 3) % 7 == 0:
                    return balls[(q + int(z)) % 5]
            return "#1F8A3E" if int(z / BRICK) % 2 else "#238C3F"
    return _solid(19, 19, 19, f)


def _snowman(c):
    def f(x, y, z):
        a = abs(x)
        if 15.4 < z < 16.8 and a < 4 and abs(y) < 4 and math.hypot(x, y) < 4.2:
            return BLACK
        if 16.8 < z < 20.4 and math.hypot(x, y) < 2.8:
            return RED if z < 18 else BLACK
        if 13.2 < z < 14.4 and y > 2 and 1 < a < 2.1 and y < 3.6:
            return BLACK
        if 12 < z < 13.2 and a < 0.6 and 2 < y < 6:
            return ORANGE
        if 9.6 < z < 10.8 and math.hypot(x, y) < 3.9:
            return RED if (int(x + 20) + int(y + 20)) % 3 else WHITE
        if _ball(x, y, z, 0, 0, 13.4, 3.2, 3.2, 3):
            return WHITE
        if _ball(x, y, z, 0, 0, 7.6, 4.4, 4.4, 3.8):
            return BLACK if a < 0.6 and y > 3.4 and int(z / BRICK) % 2 else WHITE
        if _ball(x, y, z, 0, 0, 2.6, 5.7, 5.7, 4.6):
            return shade(WHITE, -0.05)
        if 3 < a < 8 and abs(y) < 0.8 and abs(z - (7.4 + (a - 4) * 0.8)) < 0.8:
            return WOOD
    return _solid(17, 13, 17, f)


def _present(c):
    def f(x, y, z):
        a, b = abs(x), abs(y)
        rib = a < 1 or b < 1
        if z < 9.6 and a < 6 and b < 6:
            return c[1] if rib else c[0]
        if 9.6 < z < 12 and a < 7 and b < 7:
            return c[1] if rib else shade(c[0], 0.14)
        for s in (-1, 1):
            if 12 < z < 16.8 and b < 1.1 and _ball(x, 0, z, s * 2.9, 0, 14.4, 2.9, 1, 2.3) and not _ball(x, 0, z, s * 3.0, 0, 14.4, 1.2, 1, 1.0):
                return c[1]
        if 12 < z < 14.4 and a < 1.1 and b < 1.1:
            return shade(c[1], -0.2)
    return _solid(14, 14, 14, f)


def _pumpkin(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if 11 < z < 14.4 and math.hypot(x, y) < 1.5:
            return "#3F7A3A"
        if 10.8 < z < 12 and 1 < x < 5 and abs(y - 1) < 1.1:
            return LEAF
        rib = 1 - 0.07 * (0.5 + 0.5 * math.cos(a * 9))
        if y < 5.6 and (r / (8 * rib)) ** 2 + ((z - 6) / 6.1) ** 2 < 1:
            if y > 4.4:
                X = abs(x)
                eye = 7.2 < z < 9.6 and 1.4 < X < (3.6 if z < 8.4 else 2.6)
                nose = 6 < z < 7.2 and X < 0.6
                mouth = 3.6 < z < 4.8 and X < 4.6 and X not in (1, 0) or 2.4 < z < 3.6 and X < 3.6
                if eye or nose or mouth:
                    return "#FFE14A"
            return "#E8741A" if math.cos(a * 9) > 0.35 else "#FF8F2B"
    return _solid(17, 17, 12, f)


def _egg(c):
    cols = [q for q in c if q not in (WHITE,)] or c

    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 3.6 and 3.4 < r < 8.2 - abs(z - 1.4) * 0.5:
            return ["#C9973F", "#E0B45A", "#A8752C"][(int(a * 9 + 40) + int(z / BRICK) * 2 + int(r)) % 3]
        q = (z - 9.4) / (8.6 if z > 9.4 else 8.0)
        R = 6.3 * math.sqrt(max(0, 1 - q * q)) * (1 - 0.12 * q)
        if r < R:
            k = int(z / BRICK)
            band = k // 3
            if k % 3 == 1 and band % 2 == 0:
                return WHITE if int((a + math.pi) / TAU * 16) % 2 else cols[(band + 1) % len(cols)]
            return cols[band % len(cols)]
    return _solid(17, 17, 15, f)


DAYS = {
    "tree": ("Christmas Tree", _xmas_tree, ["christmas tree", "christmas", "xmas", "winter holidays"]), "snowman": ("Snowman", _snowman, ["snowman", "winter", "christmas", "snow"]),
    "present": ("Gift Box", _present, ["gift", "present", "birthday", "christmas"]), "pumpkin": ("Halloween Pumpkin", _pumpkin, ["pumpkin", "halloween", "jack o lantern", "october"]),
    "egg": ("Easter Egg", _egg, ["easter egg", "easter", "spring", "nest"]),
}


# ------------------------------------------------------------------ the page for one thing
OLD = {"brk_animal": 6, "brk_ride": 5, "brk_day": 5}                              # how many there were at first


def _words(table, old):
    return {k: " ".join([table[k][0]] + table[k][2]) for k in _known(table, old)}


def peek_animals():
    return _words(ANIMALS, 6)


def peek_rides():
    return _words(RIDES, 5)


def peek_days():
    return _words(DAYS, 5)


WHEELS = {   # thing: (how wide and deep its grid is, [(x, radius)], where the tread shows from, where it ends)
    "car": (18, 9, [(-4, 2.3), (4, 2.3)], 3.5, 4.1), "truck": (20, 9, [(-6, 1.9), (-2.4, 1.9), (6, 1.9)], 3.5, 4.1), "bus": (21, 9, [(-5.5, 2.2), (5.5, 2.2)], 3.5, 4.1), "firetruck": (23, 9, [(-6, 2.2), (6, 2.2)], 3.5, 4.1),
    "tractor": (18, 11, [(-4, 4.4), (5, 2.6)], 2.6, 4.4), "train": (22, 9, [(-6, 2.5), (-1, 1.7), (2.6, 1.7), (6.2, 1.7)], 2.6, 3.5)}


def _round_wheels(vox, key):
    """The cells of a thing without its square wheels: (cells, wheels, the cells they took)."""
    nx, ny, L, v0, v1 = WHEELS[key]
    vox, wheels, gone = dict(vox), [], set()
    if key == "car":                                                          # the wings close over round wheels
        for i, j in ((i, j) for i in range(nx) for j in (1, ny - 2)):
            c = vox.get((i, 2 if j == 1 else ny - 3, 3))
            if c:
                vox.setdefault((i, j, 3), c)
    for cx, r in L:
        rim = None
        for (i, j, k), c in list(vox.items()):
            x, y, z = i + 0.5 - nx / 2, j + 0.5 - ny / 2, (k + 0.5) * BRICK
            if abs(y) > 2.6 and math.hypot(x - cx, z - r) < r and abs(y) < 5:
                if math.hypot(x - cx, z - r) < 1.1 and c != BLACK:
                    rim = c
                gone.add((i, j, k))
                del vox[i, j, k]
        u, m = cx + nx / 2, ny / 2
        wheels += [(u, r, r, m + v0, m + v1, rim or STONE), (u, r, r, m - v1, m - v0, rim or STONE)]
    return vox, wheels, gone


def _one(rng, W, H, pal, style, setting, table, kinds, plates=None, what="Toy Brick"):
    name, cols, bg = _colors(rng, pal, kinds)
    key = _pick(setting, params.subject(getattr(rng, "seed_no", 0), _known(table, OLD[setting])))
    key = key if key in table else next(iter(table))
    cols = (cols * 6)[:6]
    if rng.random() < 0.6 and style != "brick_holidays":
        k = rng.randrange(4)
        cols = cols[k:4] + cols[:k] + cols[4:]
    label, make, words = table[key]
    vox = make(cols)
    plate = (plates or {}).get(key) or rng.choice([LEAF, STONE, *cols[2:4]])
    near = sum(abs(int(plate[i:i + 2], 16) - int(bg[i:i + 2], 16)) for i in (1, 3, 5)) < 90
    plate = shade(plate, -0.35) if near else plate
    base, wheels, gone = _around(vox), (), frozenset()
    if light.real() and style == "brick_rides" and key in WHEELS:
        vox, wheels, gone = _round_wheels(vox, key)
    b = Build(vox, rng, base=base, base_col=plate)
    b.wheels, b.unseen = wheels, gone
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.84)
    _ground(doc, kit, b.base, bg, b)
    b.draw(kit, anim.t())
    title = f"{label} Built From {name} Toy Bricks on a Studded Baseplate, Isometric 3D Building Block {label}, Playful Construction Toy Illustration"
    return doc, _say(style, f"Toy Brick {label}", title, [f"{label} Made of Toy Bricks", f"Building Block {label}", f"Isometric Brick {label}"], f"A {label.lower()} built brick by brick on a studded plate.",
                     words + ["isometric", "baseplate"], cols, bg)


def brick_animals(rng, W, H, pal=None):
    return _one(rng, W, H, pal, "brick_animals", "brk_animal", ANIMALS, ("classic", "classic", "pastel", "candy", "retro", "earth", "ocean"),
                {"penguin": "#CFE8F5", "fish": "#2F8FE0", "dinosaur": "#E8C77A", "elephant": "#E8C77A", "turtle": "#F2D58A", "rabbit": LEAF, "dog": LEAF, "frog": "#2F8FE0", "owl": "#6E7F45", "bee": LEAF, "giraffe": "#E8C77A", "pig": "#A9713F", "panda": LEAF})


def brick_rides(rng, W, H, pal=None):
    return _one(rng, W, H, pal, "brick_rides", "brk_ride", RIDES, ("classic", "classic", "candy", "retro", "ocean", "neon"), {"boat": "#2F8FE0", "car": "#6B707C", "truck": "#6B707C", "plane": "#6BB8E8", "train": "#B98F5A", "bus": "#6B707C", "firetruck": "#6B707C", "tractor": "#A9713F", "helicopter": STONE, "balloon": LEAF, "ufo": "#6E7F45"})


def brick_holidays(rng, W, H, pal=None):
    return _one(rng, W, H, pal, "brick_holidays", "brk_day", DAYS, ("classic", "classic", "pastel", "candy", "retro"), {"tree": WHITE, "snowman": "#CFE8F5", "pumpkin": "#6E7F45", "egg": LEAF, "ghost": "#4B3A66", "shamrock": "#F2B91C", "cane": WHITE, "gingerbread": WHITE})


# ------------------------------------------------------------------ rooms
def _shell(v, n, h, wall, wall2, floor, floor2, tile):
    """Floor and the two far walls, each with a window or none."""
    for x in range(n):
        for y in range(n):
            k = {"checks": (x // 2 + y // 2) % 2, "boards": (y // 2) % 2, "plain": 0}[tile]
            v[x, y, 0] = floor2 if k else floor
    for k in range(h):
        for q in range(-1, n):
            v[q, -1, k] = v[-1, q, k] = wall if k > 1 else WHITE
            if k == h - 1:
                v[q, -1, k] = v[-1, q, k] = wall2


def _window(v, side, at, wide, z, tall, frame=WHITE, pane=GLASS):
    for i in range(-1, wide + 1):
        for k in range(-1, tall + 1):
            c = frame if i in (-1, wide) or k in (-1, tall) or i == wide // 2 and wide > 3 else pane
            v[(at + i, -1, z + k) if side == "back" else (-1, at + i, z + k)] = c


def _picture(v, side, at, z, cols):
    for i in range(4):
        for k in range(3):
            v[(at + i, -1, z + k) if side == "back" else (-1, at + i, z + k)] = BLACK if i in (0, 3) or k in (0, 2) else cols[i % len(cols)]


def _lamp(v, x, y, z, tall, shade_, foot=BLACK):
    _put(v, x, y, z, 1, 1, tall, foot)
    _put(v, x - 1, y - 1, z + tall, 3, 3, 1, shade_)
    _put(v, x, y, z + tall + 1, 1, 1, 1, shade_)


def _pot(v, x, y, z, col, leaf=LEAF):
    _put(v, x, y, z, 2, 2, 1, col)
    _put(v, x - 1, y - 1, z + 2, 4, 4, 1, leaf)
    _put(v, x, y, z + 1, 2, 2, 3, leaf)


def _bedroom(v, rng, n, c):
    _put(v, 4, 7, 0, 11, 9, 1, c[3])                                          # a rug
    _window(v, "back", 10, 5, 4, 3)
    _picture(v, "left", 11, 6, c)
    _put(v, 0, 2, 1, 1, 7, 4, WOOD)                                           # the bed, its head at the left wall
    _put(v, 1, 2, 1, 10, 7, 1, WOOD)
    _put(v, 1, 2, 2, 10, 7, 1, WHITE)
    _put(v, 1, 3, 3, 2, 2, 1, WHITE)
    _put(v, 1, 6, 3, 2, 2, 1, WHITE)
    _put(v, 4, 2, 3, 7, 7, 1, c[0])
    _put(v, 4, 2, 3, 1, 7, 1, shade(c[0], 0.4))
    _put(v, 0, 10, 1, 3, 3, 2, c[4])                                          # by the bed: a table with a lamp
    _lamp(v, 1, 11, 3, 1, "#FFE27A")
    _put(v, 13, 0, 1, 5, 3, 6, c[1])                                          # a wardrobe
    for k in range(1, 7):
        v[15, 2, k] = shade(c[1], -0.3)
    _put(v, 9, 12, 1, 2, 2, 1, c[2])                                          # toys on the floor
    _put(v, 9, 12, 2, 1, 1, 1, YELLOW)
    v[12, 14, 1] = RED


def _living(v, rng, n, c):
    _put(v, 5, 6, 0, 10, 9, 1, c[3])
    _window(v, "left", 6, 6, 4, 4)
    _picture(v, "back", 7, 6, c)
    _put(v, 4, 0, 1, 11, 4, 2, c[0])                                          # the sofa at the back wall
    _put(v, 4, 0, 3, 11, 1, 2, c[0])
    _put(v, 4, 0, 3, 1, 4, 1, shade(c[0], -0.12))
    _put(v, 14, 0, 3, 1, 4, 1, shade(c[0], -0.12))
    _put(v, 5, 1, 3, 2, 1, 1, c[1])
    _put(v, 12, 1, 3, 2, 1, 1, c[2])
    for x, y in ((7, 8), (12, 8), (7, 11), (12, 11)):                         # a low table
        v[x, y, 1] = WOOD
    _put(v, 7, 8, 2, 6, 4, 1, WOOD)
    _put(v, 8, 9, 3, 1, 1, 1, WHITE)
    _put(v, 10, 9, 3, 2, 2, 1, c[1])
    _put(v, 0, 13, 1, 2, 4, 5, WOOD)                                          # a bookcase
    for y in range(13, 17):
        for k in (2, 4):
            v[1, y, k] = c[(y + k) % len(c)]
    _lamp(v, 1, 1, 1, 6, "#FFE27A")
    _pot(v, 15, 14, 1, c[4])


def _kitchen(v, rng, n, c):
    _window(v, "back", 5, 5, 5, 3)
    top = STONE
    _put(v, 0, 0, 1, 14, 3, 3, c[0])                                          # cupboards along both walls
    _put(v, 0, 3, 1, 3, 9, 3, c[0])
    _put(v, 0, 0, 4, 14, 3, 1, top)
    _put(v, 0, 3, 4, 3, 9, 1, top)
    for x in range(4, 14, 2):
        v[x, 2, 3] = WHITE
    for y in range(4, 12, 2):
        v[2, y, 3] = WHITE
    _put(v, 6, 1, 4, 3, 1, 1, GLASS)                                          # sink, tap, stove
    v[7, 0, 5] = STONE
    _put(v, 0, 6, 1, 3, 4, 4, BLACK)
    for y in (6, 8):
        v[1, y, 5] = RED
    _put(v, 2, 7, 2, 1, 2, 2, "#5B5F69")
    _put(v, 0, 6, 8, 2, 4, 2, STONE)
    _put(v, 14, 0, 1, 4, 3, 8, WHITE)                                         # fridge
    _put(v, 14, 2, 5, 4, 1, 1, STONE)
    v[17, 2, 3] = v[17, 2, 6] = BLACK
    _put(v, 9, 9, 1, 2, 2, 3, WOOD)                                           # table with stools
    _put(v, 7, 7, 4, 6, 6, 1, WHITE)
    _put(v, 9, 9, 5, 2, 2, 1, c[1])
    v[9, 10, 6] = RED
    v[10, 9, 6] = ORANGE
    for x, y in ((9, 14), (14, 9), (5, 9)):
        _put(v, x, y, 1, 2, 2, 2, c[2])


def _office(v, rng, n, c):
    _put(v, 6, 5, 0, 10, 10, 1, c[3])
    _window(v, "back", 3, 6, 5, 4)
    _picture(v, "left", 5, 7, c)
    _put(v, 4, 2, 1, 1, 4, 3, WOOD)                                           # the desk
    _put(v, 13, 2, 1, 1, 4, 3, WOOD)
    _put(v, 11, 2, 1, 2, 4, 3, c[0])
    _put(v, 4, 2, 4, 10, 4, 1, WOOD)
    _put(v, 8, 3, 5, 1, 1, 1, BLACK)                                          # screen, keys, mug, lamp
    _put(v, 6, 3, 6, 5, 1, 3, BLACK)
    _put(v, 6, 4, 6, 5, 1, 3, BLUE)
    for q, k in enumerate((6, 7, 6, 8, 7)):
        v[6 + q, 4, k] = [YELLOW, LEAF, RED, WHITE, YELLOW][q]
    _put(v, 7, 5, 5, 3, 1, 1, WHITE)
    v[5, 4, 5] = c[1]
    _lamp(v, 12, 3, 5, 2, "#FFE27A")
    _put(v, 7, 9, 1, 3, 3, 1, BLACK)                                          # a chair
    _put(v, 8, 10, 2, 1, 1, 1, STONE)
    _put(v, 7, 9, 3, 3, 3, 1, c[1])
    _put(v, 7, 12, 3, 3, 1, 4, c[1])
    _put(v, 0, 9, 1, 2, 7, 7, WHITE)                                          # shelves with files
    for y in range(9, 16):
        for k in (2, 4, 6):
            v[1, y, k] = c[(y * 2 + k) % len(c)]
    _pot(v, 15, 1, 1, c[2])


ROOMS = {"bedroom": ("Bedroom", _bedroom, ["bedroom", "bed", "sleep"]), "living": ("Living Room", _living, ["living room", "sofa", "home"]), "kitchen": ("Kitchen", _kitchen, ["kitchen", "cooking", "fridge"]),
         "office": ("Home Office", _office, ["home office", "desk", "computer", "workspace"])}


def peek_rooms():
    return _words(ROOMS, 4)


def brick_rooms(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "pastel", "candy", "retro", "ocean", "earth"))
    key = _pick("brk_room", params.subject(getattr(rng, "seed_no", 0), _known(ROOMS, 4)))
    key = key if key in ROOMS else "bedroom"
    label, make, words = ROOMS[key]
    use = [c for c in cols if luminance(c) < 0.78] or cols
    rng.shuffle(use)
    c = (use * 6)[:5]
    n, v = 18, {}
    wall = shade(rng.choice(cols), 0.55)
    if key in ("kitchen", "bathroom", "cafe"):
        floor, tile = rng.choice([(WHITE, shade(c[3], 0.35)), (WHITE, STONE)]), "checks"
    else:
        floor, tile = rng.choice([("#C98F55", "#BC8149"), ("#D9A86C", "#CC9A5E"), ("#A9713F", "#9C6535")]), "boards"
    _shell(v, n, 11, wall, WHITE, *floor, tile)
    make(v, rng, n, c)
    b = Build(v, rng, base=(-1, -1, n, n), base_col=STONE)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.88)
    _ground(doc, kit, b.base, bg, b)
    b.draw(kit, anim.t())
    title = f"Isometric {label} Built From {name} Toy Bricks, Building Block Interior With Furniture, Cutaway 3D Room, Playful Dollhouse Scene"
    return doc, _say("brick_rooms", f"Toy Brick {label}", title, [f"Toy Brick {label}", f"Building Block {label} Interior", f"Isometric Brick {label}"], f"A {label.lower()} built from toy bricks, seen from above.",
                     words + ["interior", "room", "furniture", "isometric", "cutaway"], cols, bg)


# ------------------------------------------------------------------ abstract shapes
def _at(ramp, q):
    return ramp[int(q * len(ramp)) % len(ramp)]


def _shape(kind, ramp, rng):
    k, way = rng.choice([1, 2, 3]), rng.choice([-1, 1])
    if kind == "ball":
        look = rng.choice(["swirl", "bands", "quarters"])

        def f(x, y, z):
            if _ball(x, y, z, 0, 0, 9, 9, 9, 9):
                a = math.atan2(y, x) / TAU + 0.5
                return _at(ramp, a * k + way * z / 26 + 4) if look == "swirl" else _at(ramp, z / 18.1) if look == "bands" else _at(ramp, (int(a * 8) * 3 + int(z / 4.5) * 2) / len(ramp) + 0.01)
        return _solid(18, 18, 15, f)
    if kind == "ring":
        return _solid(22, 6, 18, lambda x, y, z: _at(ramp, (math.atan2(z - 10.5, x) / TAU + 0.5) * 0.999) if math.hypot(math.hypot(x, z - 10.5) - 7.6, y) < 2.8 else None)
    if kind == "stairs":
        v, m = {}, 17
        for q in range(m):
            a = way * TAU * q / 10
            for x in range(19):
                for y in range(19):
                    X, Y = x - 9, y - 9
                    r = math.hypot(X, Y)
                    d = abs((math.atan2(Y, X) - a + math.pi) % TAU - math.pi)
                    if 1.5 < r < 8.6 and d * r < 1.4 + r * 0.24:
                        v[x, y, q] = _at(ramp, q / m)
        _put(v, 8, 8, 0, 3, 3, 18, WHITE)
        return v
    if kind == "pyramid":
        v, m = {}, 10
        for q in range(m):
            for x in range(2 * (m - q)):
                for y in range(2 * (m - q)):
                    v[x + q, y + q, q] = _at(ramp, q / m) if q % 2 == 0 or k == 1 else shade(_at(ramp, q / m), 0.3)
        return v
    if kind == "twist":
        turn, n = rng.uniform(0.9, 1.7) * way, 17

        def f(x, y, z):
            a = turn * z / (n * BRICK)
            u, w = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
            r = 6.4 - 2.2 * math.sin(math.pi * z / (n * BRICK)) * (k == 2)
            if max(abs(u), abs(w)) < r:
                return _at(ramp, z / (n * BRICK) * 0.999)
        return _solid(20, 20, n, f)
    if kind == "rainbow":
        def f(x, y, z):
            r = math.hypot(x, z)
            for q in (-1, 1):                                                 # clouds at its feet
                if z < 4 and _ball(x, y, z, q * 9, 0, 0.6, 4.4, 4.2, 3.6):
                    return WHITE
            if abs(y) < 2 and 5 < r < 12.8:
                return ["#8A4FD0", BLUE, LEAF, YELLOW, ORANGE, RED][min(5, int((r - 5) / 1.3))]
        return _solid(28, 9, 12, f)
    # a cube with square holes through it, and holes through what is left
    v = {}
    for x in range(18):
        for y in range(18):
            for z in range(15):
                p = (x // 2, y // 2, int(z * 0.6))
                if all(sum(1 for q in p if q // s % 3 == 1) < 2 for s in (1, 3)):
                    v[x, y, z] = _at(ramp, (x + y + 2 * z) / 66.0)
    return v


SHAPES = {"ball": "Ball", "ring": "Ring", "stairs": "Spiral Staircase", "pyramid": "Step Pyramid", "twist": "Twisted Tower", "rainbow": "Rainbow", "cube": "Fractal Cube"}


def brick_shapes(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal)
    kind = _pick("brk_shape", rng.choice(list(SHAPES)))
    kind = kind if kind in SHAPES else "ball"
    ramp = _ramp_of(rng, _apart(cols, bg, 0.12))
    if rng.random() < 0.5 and name not in ("Black and White",):               # pure colours in place of steps
        ramp = _apart(cols, bg, 0.12)[:]
        rng.shuffle(ramp)
    v = _shape(kind, ramp, rng)
    plate = rng.choice(_apart([WHITE, BLACK, STONE, cols[-1]], bg, 0.12))
    b = Build(v, rng, base=_around(v), base_col=plate)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.84)
    _ground(doc, kit, b.base, bg, b)
    b.draw(kit, anim.t())
    label = SHAPES[kind]
    title = f"{label} Built From {name} Toy Bricks, Isometric 3D Geometric Building Block Sculpture, Playful Abstract Construction"
    return doc, _say("brick_shapes", f"Toy Brick {label}", title, [f"{name} Brick {label}", f"Building Block {label}", "Abstract Brick Sculpture"], f"A {label.lower()} built from toy bricks.",
                     [label.lower(), "geometric", "abstract", "sculpture", "isometric", "gradient", "geometry"], ramp, bg)


# ------------------------------------------------------------------ loose bricks
def _brick(kit, a, b, h, c, x=0, y=0, z=0):
    kit.box(x, y, z, a, b, h, c)
    for u in range(a):
        for w in range(b):
            kit.stud(x + u + 0.5, y + w + 0.5, z + h, c)



ALL = [(2, 4), (4, 2), (2, 4), (4, 2), (2, 2), (2, 3), (3, 2), (1, 2), (2, 1), (1, 4), (4, 1), (1, 1)]


def brick_frame(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal)
    use = _apart(cols, bg, 0.14)
    kind = _pick("brk_frame", rng.choice(["loose", "stacks", "corners"]))
    m, t = min(W, H), anim.t()
    doc = Doc(W, H, bg)
    if kind == "stacks":                                                      # seen from the front, stacked up at both sides
        s = m / params.cells(rng.choice([22, 26, 30]), 12, 60)
        n = math.ceil(W / s)
        ox, h = (W - n * s) / 2, s * BRICK
        rows = H / h
        ph, both = rng.uniform(0, TAU), rng.random() < 0.6
        tall = []
        for i in range(n):
            q = abs((i + 0.5) / n * 2 - 1)
            tall.append(max(1, int(rows * (0.09 + (0.72 if both else 0.5) * max(0.0, (q - 0.5) / 0.5) ** 1.3) + 1.2 * math.sin(i * 0.9 + ph) + rng.random())))
        layer = doc.layer("Bricks")
        b = Build({(0, 0, k): bg for k in range(max(tall))}, rng)             # (only its clock is used)
        rim = max(0.6, s * 0.02) * params.get().stroke
        prev = {}
        for k in range(max(tall)):
            i, last = 0, None
            while i < n:
                if tall[i] <= k:
                    i += 1
                    continue
                w = 1
                want = rng.choice([1, 2, 2, 3, 4, 4])
                while w < want and i + w < n and tall[i + w] > k:
                    w += 1
                c = rng.choice([q for q in use if q != last and q != prev.get(i)] or use)
                b.when[k, i] = rng.random()
                up = b.lift(k, i, t) * (H + 4 * h)
                x, y = ox + i * s, H - (k + 1) * h - up
                edge = joint(c)
                for q in range(w):
                    if t is not None or tall[i + q] <= k + 1:
                        layer.append(Shape(rounded_rect(x + (q + 0.2) * s, y - s * 0.2, s * 0.6, s * 0.3, s * 0.05), fill=shade(c, -0.1), stroke=edge, width=rim))
                layer.append(Shape(rect(x, y, w * s, h), fill=c, stroke=edge, width=rim, join="miter"))
                layer.append(Shape(rect(x + s * 0.08, y + s * 0.08, w * s - s * 0.16, s * 0.1), fill=shade(c, 0.3)))
                layer.append(Shape(rect(x + s * 0.02, y + h - s * 0.14, w * s - s * 0.04, s * 0.12), fill=shade(c, -0.14)))
                for q in range(w):
                    prev[i + q] = c
                last, i = c, i + w
    else:
        s = m / 26 * params.get().scale
        cx, cy = W / 2, H / 2

        def free(x, y, r):
            X, Y = abs(x - e - cx) + r * s * 0.8, abs(y - e - cy) + r * s * 0.8
            if kind == "corners":
                return (X / (W * 0.5)) ** 1.4 * 0.75 + (Y / (H * 0.5)) ** 1.4 * 0.75 > 0.92 and (x - e - cx) * (y - e - cy) < 0
            return (X / (W * 0.5)) > 0.80 or (Y / (H * 0.5)) > 0.76
        e = s * 2
        free_in = lambda x, y, r: free(x, y, r) and not (abs(x - e - cx) < W * 0.5 * 0.68 - r * s and abs(y - e - cy) < H * 0.5 * 0.60 - r * s)  # noqa: E731
        n = params.count(int(3.6 * (W + H) / m * 13), 12, 260)
        kinds = [(rng.choice(ALL), rng.choice([BRICK, BRICK, BRICK, PLATE]), rng.uniform(0.7, 1.35), rng.choice(use), rng.random()) for _ in range(n)]
        kinds.sort(key=lambda q: -(q[0][0] + q[0][1]) * q[2])
        L = []
        for (a, b), h, q, c, p in kinds:
            r = (a + b) * 0.40 * q
            best = None
            for _ in range(90):
                x, y = rng.uniform(0, W + 2 * e), rng.uniform(0, H + 2 * e)
                if not free_in(x, y, r):
                    continue
                d = min((math.hypot(x - o[0], y - o[1]) - (r + o[2]) * s for o in L), default=1e9)
                if best is None or d > best[0]:
                    best = (d, x, y)
            if best and best[0] > -0.30 * r * s:
                L.append((best[1], best[2], r, a, b, h, q, c, p))
        for x, y, r, a, b, h, q, c, p in sorted(L, key=lambda o: o[6]):
            z = s * q
            px, py = iso.P(a / 2, b / 2, h / 2)
            bob = 0.0 if t is None else math.sin(TAU * (t + p)) * s * 0.5
            _brick(Kit(doc, z, x - e - px * z, y - e - py * z + bob), a, b, h, c)
    title = f"{name} Toy Brick {'Stacks' if kind == 'stacks' else 'Border'} With Empty Space for Text, Building Block Frame, Playful Kids Background for Invitations and Posters"
    return doc, _say("brick_frame", "Toy Brick Frame", title, [f"{name} Brick Border", "Building Block Frame", "Toy Bricks With Copy Space"], "Toy bricks round the edge of the page, with room for words.",
                     ["frame", "border", "copy space", "background", "invitation", "poster", "birthday", "school"], cols, bg)


def _drum(kit, u, v, z, r, h, c):
    """A round brick."""
    lo = [kit.at(u + r * math.cos(TAU * i / 40), v + r * math.sin(TAU * i / 40), z) for i in range(40)]
    up = [kit.at(u + r * math.cos(TAU * i / 40), v + r * math.sin(TAU * i / 40), z + h) for i in range(40)]
    a, b = min(range(40), key=lambda i: lo[i][0]), max(range(40), key=lambda i: lo[i][0])
    ways = [[(a + k) % 40 for k in range((b - a) % 40 + 1)], [(a - k) % 40 for k in range((a - b) % 40 + 1)]]
    near = max(ways, key=lambda L: sum(lo[i][1] for i in L) / len(L))
    mid = len(near) // 2
    if kit.real:                                                              # rounded by the light: a bright band, and darker to the right
        n = len(near) - 1
        for i in range(8):
            p, q = round(n * i / 8), round(n * (i + 1) / 8)
            L = near[p:q + 1]
            kit.put(polygon([lo[k] for k in L] + [up[k] for k in reversed(L)]), shade(c, (-0.16, -0.05, 0.06, -0.06, -0.14, -0.22, -0.30, -0.36)[i]))
        kit.put(polygon(up), shade(c, 0.30))
        m = 0.95
        X, Y = sum(k[0] for k in up) / 40, sum(k[1] for k in up) / 40
        kit.put(polygon([(X + (k[0] - X) * m + kit.s * 0.01, Y + (k[1] - Y) * m + kit.s * 0.01) for k in up]), shade(c, 0.07))
        return
    kit.put(polygon([lo[i] for i in near] + [up[i] for i in reversed(near)]), shade(c, -0.26), joint(shade(c, -0.26)))
    kit.put(polygon([lo[i] for i in near[:mid + 1]] + [up[i] for i in reversed(near[:mid + 1])]), shade(c, -0.12))
    kit.put(polygon(up), shade(c, 0.05), joint(shade(c, 0.05)))


def _slope(kit, a, b, c):
    """A roof brick: high at the back, slanting to the front left, with one row of studs."""
    h, at = BRICK, kit.at
    kit.put(polygon([at(0, b, 0), at(a, b, 0), at(a, b, 0.25), at(0, b, 0.25)]), shade(c, -0.18), joint(shade(c, -0.18)))
    kit.put(polygon([at(0, 1, h), at(a, 1, h), at(a, b, 0.25), at(0, b, 0.25)]), shade(c, -0.05), joint(shade(c, -0.05)))
    kit.put(polygon([at(a, 0, 0), at(a, b, 0), at(a, b, 0.25), at(a, 1, h), at(a, 0, h)]), shade(c, -0.29), joint(shade(c, -0.29)))
    kit.put(polygon([at(0, 0, h), at(a, 0, h), at(a, 1, h), at(0, 1, h)]), shade(c, 0.05), joint(shade(c, 0.05)))
    if kit.real:
        light.edge(kit, (0, 1, h), (a, 1, h), shade(c, 0.34))
        light.edge(kit, (a, 1, h), (a, 0, h), shade(c, 0.2))
        light.edge(kit, (0, b, 0.25), (a, b, 0.25), shade(c, 0.22))
        light.edge(kit, (a, b, 0.25), (a, 1, h), shade(c, 0.12), 0.04)
    for u in range(a):
        kit.stud(u + 0.5, 0.5, h, c)


def brick_kit(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal)
    use = _apart(cols, bg, 0.14)
    n = params.items(rng.choice([12, 15, 20, 24]))
    nx = max(1, round(math.sqrt(n * W / H)))
    ny = max(1, math.ceil(n / nx))
    parts = [("brick", 2, 4), ("brick", 2, 2), ("brick", 1, 2), ("brick", 4, 2), ("plate", 2, 4), ("slope", 2, 3), ("brick", 1, 1), ("round", 2, 2), ("brick", 1, 4), ("plate", 4, 4), ("brick", 2, 3), ("cone", 1, 1), ("plate", 2, 2),
             ("slope", 4, 2), ("brick", 3, 2), ("round", 1, 1), ("plate", 1, 4), ("stack", 2, 2), ("brick", 4, 1), ("plate", 4, 2), ("brick", 2, 1), ("stack", 2, 4), ("slope", 1, 3), ("plate", 1, 2)]
    L = [parts[i % len(parts)] for i in range(nx * ny)]
    rng.shuffle(L)
    doc = Doc(W, H, bg)
    room = 0.90 / max(1.0, params.get().margin ** 0.3)
    cw, ch = W * room / nx, H * room / ny
    s = min(cw / 6.4, ch / 5.0)
    t = anim.t()
    last = None
    for i, (kind, a, b) in enumerate(L):
        x, y = W * (1 - room) / 2 + (i % nx + 0.5) * cw, H * (1 - room) / 2 + (i // nx + 0.5) * ch
        c = rng.choice([q for q in use if q != last] or use)
        more = rng.choice([q for q in use if q != c] or use)
        last = c
        h = {"plate": PLATE, "stack": 2 * BRICK}.get(kind, BRICK)
        z = s * (1.25 if a * b < 3 else 1.0)
        px, py = iso.P(a / 2, b / 2, h / 2)
        kit = Kit(doc, z, x - px * z, y - py * z)
        kit_up = 0.0 if t is None else max(0.0, math.sin(TAU * (t * 2 - (i % nx + i // nx) / (nx + ny)))) ** 2 * 1.1 * z
        flat = shade(bg, -0.10 if luminance(bg) > 0.05 else 0.06)
        if kit.real:
            up = kit_up / z
            light.soft(doc, kit, light.join([light.swept(0.05, 0.05, a - 0.05, b - 0.05, light.D, up, up + h)]), 0, bg, wide=0.45, layer="Shadows")
        else:
            doc.add("Shadows", Shape(polygon([kit.at(u, v, 0) for u, v in ((0.25, 0.3), (a + 0.45, 0.3), (a + 0.45, b + 0.4), (0.25, b + 0.4))]), fill=flat))
        kit.oy -= kit_up
        if kind in ("brick", "plate"):
            _brick(kit, a, b, h, c)
        elif kind == "stack":
            _brick(kit, a, b, BRICK, c)
            _brick(kit, a, b, BRICK, more, z=BRICK)
        elif kind == "slope":
            _slope(kit, a, b, c)
        elif kind == "round":
            _drum(kit, a / 2, b / 2, 0, a / 2, BRICK, c)
            for u in range(a):
                for v in range(b):
                    kit.stud(a / 2 + (u + 0.5 - a / 2) * 0.86, b / 2 + (v + 0.5 - b / 2) * 0.86, BRICK, c)
        else:
            for k in range(4):
                _drum(kit, 0.5, 0.5, k * 0.3, 0.5 - k * 0.055, 0.3, c)
            kit.stud(0.5, 0.5, 1.2, c)
    if "Shadows" in dict(doc.layers):
        doc.layers.sort(key=lambda q: q[0] != "Shadows")
    title = f"Set of {len(L)} {name} Toy Bricks, Plates, Slopes and Round Pieces, Isolated 3D Building Blocks With Round Studs, Isometric Construction Toy Collection"
    return doc, _say("brick_kit", "Toy Brick Set", title, [f"{name} Brick Set", "Building Block Collection", "Isolated Toy Brick Pieces"], "Single bricks, plates, slopes and round pieces, sorted.",
                     ["set", "collection", "isolated", "isometric", "pieces", "parts", "elements", "kit"], cols, bg, element=True)


# ------------------------------------------------------------------ seamless
def brick_pattern(rng, W, H, pal=None):
    from .patterns import _setup
    name, cols, bg = _colors(rng, pal)
    T, rx, ry, reps = _setup(rng, W, H)
    kind = _pick("brk_tile", rng.choice(["tossed", "tossed", "patches", "checks", "zigzag", "hearts", "plaid"]))
    doc = Doc(W, H, bg)
    if kind == "tossed":
        use = _apart(cols, bg, 0.14)
        n = params.count(rng.choice([9, 13, 18]), 3, 60)
        s = T / math.sqrt(n) / 3.9 * min(1.6, params.get().scale)
        L = []
        for i in range(n):
            a, b = ALL[(i * 5 + rng.randrange(3)) % len(ALL)]
            q = rng.uniform(0.8, 1.2)
            r = (a + b) * 0.36 * q * s
            far = lambda p: min((math.hypot(min(abs(p[0] - o[0]), T - abs(p[0] - o[0])), min(abs(p[1] - o[1]), T - abs(p[1] - o[1]))) - r - o[2] for o in L), default=0)  # noqa: B023, E731
            x, y = max(((rng.uniform(0, T), rng.uniform(0, T)) for _ in range(60)), key=far)
            L.append((x, y, r, a, b, q, rng.choice([BRICK, BRICK, PLATE]), use[i % len(use)]))
        groups = []
        for x, y, _r, a, b, q, h, c in sorted(L, key=lambda o: o[5]):
            one = Doc(T, T, bg)
            px, py = iso.P(a / 2, b / 2, h / 2)
            _brick(Kit(one, s * q, x - px * s * q, y - py * s * q), a, b, h, c)
            groups.append(one.layers[0][1])
        for g in groups:                                                      # brick by brick over the whole page, so that the same one lies on top everywhere
            x0, y0 = min(q.bbox()[0] for q in g), min(q.bbox()[1] for q in g)
            x1, y1 = max(q.bbox()[2] for q in g), max(q.bbox()[3] for q in g)
            for j in range(-1, ry + 1):
                for i in range(-1, rx + 1):
                    if x1 + i * T > 0 and x0 + i * T < W and y1 + j * T > 0 and y0 + j * T < H:
                        for sh in g:
                            doc.add("Bricks", sh.moved(i * T, j * T))
        tile = []
        what = "Tossed Bricks"
    else:
        n = params.cells({"hearts": 24, "zigzag": 16, "checks": 16, "plaid": 20, "patches": 16}[kind], 8, 48)
        unit = {"hearts": 24, "zigzag": 8, "checks": 8}.get(kind, 4)            # so that the colours meet again at the edge of the tile
        n = max(8, round(n / unit) * unit, unit)
        rng.shuffle(cols)
        k = max(1, len(cols))
        s = T / n
        if kind == "patches":
            laid = [(x, y, a, b, rng.choice(cols)) for x, y, a, b, _c in _merge({(i, j): 1 for i in range(n) for j in range(n)}, rng, 0)]
            what = "Mixed Bricks"
        else:
            HEART = ["01100110", "11111111", "11111111", "11111111", "01111110", "00111100", "00011000"]

            def f(i, j):
                if kind == "checks":
                    return cols[((i // 4 + j // 4) % 2) + (2 if k > 3 and (i // 4) % 2 and (j // 4) % 2 else 0)]
                if kind == "zigzag":
                    return cols[((j + abs(i % 8 - 4)) // 2) % (4 if k >= 4 else 2)]
                if kind == "plaid":
                    p = lambda q: {0: 1, 1: 1, 5: 2}.get(q % 10 if n % 10 == 0 else q % (n // 2), 0)  # noqa: E731
                    a, b = p(i), p(j)
                    return cols[a] if b == 0 else cols[b] if a == 0 else shade(cols[max(a, b)], -0.3)
                u, w = i % 12 - 2, j % 12 - 2
                odd = (i // 12 + j // 12) % 2
                on = 0 <= u < 8 and 0 <= w < 7 and HEART[w][u] == "1"
                return cols[1 + odd * (k > 2)] if on else cols[0]
            while len(cols) < 3:
                cols.append(shade(cols[-1], 0.35))
            k = len(cols)
            laid = _merge({(i, j): f(i, j) for i in range(n) for j in range(n)}, rng, 0, [(2, 4), (4, 2), (2, 2), (1, 2), (2, 1), (1, 1)])
            what = {"checks": "Checkerboard", "zigzag": "Zigzag", "hearts": "Hearts", "plaid": "Plaid"}[kind]
        rim, tile, studs = max(0.5, s * 0.024) * params.get().stroke, [], []
        for x, y, a, b, c in laid:
            tile.append(Shape(rect(x * s, y * s, a * s, b * s), fill=c, stroke=joint(c), width=rim, join="miter"))
            if light.real():
                light.plate_above(tile.append, x * s, y * s, a * s, b * s, s, c)
                for i in range(a):
                    for j in range(b):
                        light.stud_above(studs.append, (x + i + 0.5) * s, (y + j + 0.5) * s, s, c)
                continue
            for i in range(a):
                for j in range(b):
                    cx, cy = (x + i + 0.5) * s, (y + j + 0.5) * s
                    studs += [Shape(circle(cx + s * 0.055, cy + s * 0.075, s * 0.32), fill=shade(c, -0.26)), Shape(circle(cx, cy, s * 0.31), fill=shade(c, 0.10))]
        tile += studs
        bg = doc.background = laid[0][4]
    for j in range(ry):
        for i in range(rx):
            for sh in tile:
                doc.add("Bricks", sh.moved(i * T, j * T))
    from .patterns import _info
    return doc, _info("brick_pattern", f"{name} Toy Brick {what}", ["toy bricks", "building blocks", "studs"], TAGS + ["kids", "playful", "toys", "playroom", "3d", what.lower()], cols[:5], bg, reps)


STYLES = {"brick_animals": "Toy brick animals", "brick_rides": "Toy brick cars, trains, boats and planes", "brick_holidays": "Toy brick holidays (Christmas, Halloween, Easter)", "brick_rooms": "Toy brick rooms",
          "brick_shapes": "Toy brick shapes (ball, ring, stairs, fractal)", "brick_frame": "Toy brick frame with room for words", "brick_kit": "Set of single toy bricks"}
GENERATORS = {k: globals()[k] for k in STYLES}
TILES, TILE_GEN = {"brick_pattern": "Toy bricks"}, {"brick_pattern": brick_pattern}


def _names(table):
    return {**_ANY, **{k: v[0] if isinstance(v, tuple) else v for k, v in table.items()}}


OPTIONS = (
    (("brick_animals",), [("brk_animal", "Animal", _names(ANIMALS)), _COLORS, _BACK]),
    (("brick_rides",), [("brk_ride", "What is built", _names(RIDES)), _COLORS, _BACK]),
    (("brick_holidays",), [("brk_day", "What is built", _names(DAYS)), _COLORS, _BACK]),
    (("brick_rooms",), [("brk_room", "Room", _names(ROOMS)), _COLORS, _BACK]),
    (("brick_shapes",), [("brk_shape", "Shape", _names(SHAPES)), _COLORS, _BACK]),
    (("brick_frame",), [("brk_frame", "Bricks", {**_ANY, "loose": "All round the edge", "corners": "In two corners", "stacks": "Stacked at the sides"}), _COLORS, _BACK]),
    (("brick_kit",), [_COLORS, _BACK]),
    (("brick_pattern",), [("brk_tile", "Pattern", {**_ANY, "tossed": "Tossed bricks", "patches": "Mixed bricks", "checks": "Checkerboard", "zigzag": "Zigzag", "hearts": "Hearts", "plaid": "Plaid"}), _COLORS, _BACK]),
)
OPTIONS = tuple((styles, [*rows, _FINISH]) for styles, rows in OPTIONS)
