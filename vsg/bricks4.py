"""Still more toy bricks (engine: bricks.py; general shapes, no brands or known sets):
  more things for the styles of bricks.py and bricks2.py: burger, lighthouse, guitar, bee, owl, helicopter, ghost, a bathroom, a cafe ...
  brick_business - ideas for business: a chart, steps to a flag, the missing brick, a ring chart, an arrow going up
  brick_sign     - a word laid from studs with a frame round it, seen from above (type a word)
  brick_alphabet - all letters and numbers, each built from bricks
  brick_map      - the map of the world laid from studs
  brick_icons    - a set of icons, each on a little plate of studs
Designs made before (params.word_set below 7) choose from the things there were then."""
import math

from . import anim, bricklight as light, bricks, bricks2, params, pixelfont
from .bricks import (_ANY, _BACK, _COLORS, _FINISH, _apart, _around, _ball, _colors, _ground, _merge, _pick, _say, _solid, BLACK, BRICK, Build, GLASS, GREENS, joint, Kit, LEAF, STONE, WHITE, WOOD)
from .bricks2 import _picture, _pot, _put, _wheel, _window, BLUE, ORANGE, PINK, RED, YELLOW
from .core import Doc, Shape, circle, luminance, rect, shade
from .worldmask import land

TAU = math.tau
GOLD = "#F2B91C"


# ------------------------------------------------------------------ things
def _burger(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 2.4:
            return "#D99A4E" if r < 6.4 - (z < 1.2) * 0.6 else None
        if z < 4.8:
            return "#6B3A22" if r < 6.9 else None
        if z < 6:
            return YELLOW if abs(x) < 6.2 and abs(y) < 6.2 and r < 8 else None
        if z < 7.2:
            return RED if r < 5.6 else "#5DBB46" if r < 7 + 0.7 * math.sin(a * 9) else None
        if _ball(x, y, z, 0, 0, 7, 6.8, 6.8, 5.8):
            return "#FBE9C4" if z > 9 and (int(x + 20) * 3 + int(y + 20) * 5 + int(z)) % 11 == 0 else "#E0A050"
    return _solid(16, 16, 11, f)


def _cup(c):
    def f(x, y, z):
        r = math.hypot(x, y)
        if z < 1.2:
            return WHITE if r < 8.4 else None
        if r < 5.2 and z < 12 and not (z > 10.8 and r < 4.2):
            if z > 9.6 and r < 4.2:
                return "#6B3F24"
            return WHITE if 4.8 < z < 7.2 else c[0]
        q = math.hypot(x - 5, (z - 6.6) * 0.9)
        if abs(y) < 1.1 and x > 4 and 2 < q < 4.2:
            return c[0]
    return _solid(20, 17, 10, f)


def _lighthouse(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 2.4:
            return STONE if r < 7.4 + math.sin(a * 5) - z * 0.8 else None
        if z < 19:
            R = 4.6 - (z - 2.4) * 0.11
            if r < R:
                if y > 2 and abs(x) < 1.1 and z < 6:
                    return WOOD
                return c[0] if int((z - 2.4) / 3.6) % 2 == 0 else WHITE
        elif z < 20.4:
            return BLACK if r < 4.4 else None
        elif z < 24:
            return "#FFE27A" if r < 2.3 else None
        elif r < 3.4 - (z - 24) * 0.9:
            return c[0]
    return _solid(17, 17, 23, f)


def _windmill(c):
    def f(x, y, z):
        q = z - 15.6
        if 4 < y < 5 and max(abs(x), abs(q)) < 9.6:                            # the sails
            if min(abs(x), abs(q)) < 0.7:
                return WOOD
            if max(abs(x), abs(q)) > 2.6 and (0.7 < x < 3 and q > 0 or -3 < x < -0.7 and q < 0 or 0.7 < -q < 3 and x > 0 and abs(q) < 3 or 0.7 < q < 3 and x < 0 and abs(q) < 3):
                return WHITE if (int(x + 20) + int(z / BRICK)) % 2 else "#F2DDB0"
        if abs(x) < 1.1 and 3 < y < 4 and abs(q) < 1.2:
            return BLACK
        w = 5.4 - z * 0.15
        if z < 16.8 and abs(x) < w and abs(y) < w:
            if y > w - 1.2 and abs(x) < 1.1 and z < 4.8:
                return c[2]
            if y > w - 1.2 and abs(x) < 1.1 and 8.4 < z < 10.8:
                return GLASS
            return WHITE if z > 2.4 else STONE
        if 16.8 <= z < 21.6 and max(abs(x), abs(y)) < 4 - (z - 16.8) * 0.75:
            return c[0]
    return _solid(20, 12, 21, f)


def _trophy(c):
    def f(x, y, z):
        r = math.hypot(x, y)
        if z < 3.6:
            return (GOLD if z > 1.2 and z < 2.4 and y > 3 and abs(x) < 2.6 else BLACK) if max(abs(x), abs(y)) < 4.4 - (z > 2.4) else None
        if z < 7.2:
            return GOLD if r < 1.7 + max(0, z - 6) else None
        if z < 18:
            R = 2.8 + 3 * math.sqrt(min(1, (z - 7.2) / 7))
            if r < R and not (z > 16.8 and r < R - 1.2):
                if y > 2 and abs(x) + abs(z - 13.8) * 0.8 < 2.4:
                    return WHITE
                return GOLD
            q = math.hypot(abs(x) - 5.4, z - 13.2)
            if abs(y) < 1.1 and abs(x) > 5 and 2 < q < 3.6:
                return shade(GOLD, -0.18)
    return _solid(20, 13, 15, f)


def _camera(c):
    def f(x, y, z):
        r = math.hypot(x + 0.5, z - 5.4)
        if 2 < y < 6 and r < (4.2 if y < 5 else 3.4):
            return GLASS if r < 1.8 and y > 4 else "#3A3E48" if r < 3 or y < 4 else STONE
        if z < 10.8 and abs(x) < 8 and -2 < y < 2:
            if y > 1 and z > 8.4 and 4 < x < 7:
                return "#FFF3B8"
            return BLACK if 2.4 < z < 8.4 else c[0]
        if 10.8 < z < 13.2 and abs(x + 0.5) < 3 and -2 < y < 2:
            return c[0]
        if 10.8 < z < 12 and -7 < x < -5 and abs(y) < 1.1:
            return RED if c[0] != RED else YELLOW
    return _solid(17, 13, 11, f)


def _gamepad(c):
    def f(x, y, z):
        a = abs(x)
        if abs(y) < 1.6 and (a < 7.6 and 5 < z < 13.2 or math.hypot(a - 6.4, z - 8.4) < 4.6 or a > 5 and math.hypot(a - 7.6, z - 4) < 3.2):
            if y > 0.6:
                X, Z = x + 5.5, z - 10.2
                if abs(X) < 0.6 and abs(Z) < 1.9 or abs(Z) < 0.6 and abs(X) < 1.6:
                    return BLACK
                for bx, bz, col in ((5.5, 11.4, YELLOW), (5.5, 9.0, LEAF), (4.5, 10.2, BLUE), (6.5, 10.2, RED)):
                    if abs(x - bx) < 0.5 and abs(z - bz) < 0.6:
                        return col
                if a < 1.1 and 10 < z < 12:
                    return BLACK
            return c[0]
        if 1 < y < 3 and abs(a - 2.5) < 1.1 and 6 < z < 8.4:
            return "#3A3E48"
    return _solid(24, 5, 12, f)


def _crown(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), (math.atan2(y, x) + TAU) % TAU
        if 5.6 < r < 7.6:
            k = (a / TAU * 8 + 0.25) % 1
            tall = 4.8 + 6.6 * (1 - abs(k - 0.5) * 2)
            if z < 1.2:
                return WHITE
            if z < tall:
                if 2.4 < z < 3.6 and r > 6.2 and abs(k - 0.5) < 0.2:
                    return [RED, BLUE, "#2AA64A"][int(a / TAU * 8) % 3]
                return GOLD
        if r < 5.6 and z < 6 + 2.5 * (1 - r / 5.6):
            return c[0] if z > 1.2 else WHITE
    return _solid(17, 17, 10, f)


def _bulb(c):
    def f(x, y, z):
        r = math.hypot(x, y)
        if z < 6:
            return (BLACK if z < 1.2 else STONE if int(z / BRICK) % 2 else "#7F858F") if r < 2.7 - (z < 1.2) else None
        if z < 8.4:
            return "#FFE98F" if r < 3.4 else None
        if _ball(x, y, z, 0, 0, 13.2, 6.2, 6.2, 6.4):
            return "#FFF6C9" if x < -1 and y > 2 and z > 14 else "#FFD93B"
    return _solid(13, 13, 17, f)


def _pineapple(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 12 and _ball(x, y, z, 0, 0, 6, 5, 5, 6.8):
            return "#C9821F" if (int(a * 5 + 20) + int(z / BRICK)) % 3 == 0 else "#F5BE2B"
        if 12 < z < 21:
            q = (z - 12) / 9
            if r < 1.2 or r < 4.6 * (0.35 + q) * (1 - q * 0.55) and abs(math.sin(a * 2.5 + int(z / 2.4))) > 0.62 and r > q * 2.5:
                return GREENS[int(z / BRICK) % 3]
    return _solid(12, 12, 17, f)


def _guitar(c):
    def f(x, y, z):
        if abs(y) < 1.6 and z < 14.4:
            if math.hypot(x, (z - 5.2)) < 5.4 or math.hypot(x, z - 11) < 4:
                if y > 0.6:
                    if math.hypot(x, z - 9) < 1.7:
                        return BLACK
                    if abs(x) < 2.1 and 3.6 < z < 4.8:
                        return "#4A2A18"
                return "#D9853B" if y > 0.6 or y < -0.6 else "#8A4B22"
        if abs(x) < 1.1 and 0.6 < y < 2 and 10 < z < 25:
            return "#4A2A18" if int(z / BRICK) % 3 else "#E8D7B0"
        if abs(x) < 1.6 and -0.6 < y < 2 and 25 < z < 28.8:
            return "#8A4B22"
        if abs(x) < 2.6 and abs(y - 0.8) < 0.6 and z > 25 and int(z / BRICK) % 2 and z < 28.8:
            return STONE
    return _solid(13, 5, 24, f)


def _globe(c):
    def f(x, y, z):
        q = z - 12.6
        if z < 1.2:
            return WOOD if math.hypot(x, y) < 4.6 else None
        r = math.sqrt(x * x + y * y + q * q)
        if r < 8.2:
            lat = math.degrees(math.asin(max(-1, min(1, q / r))))
            lon = math.degrees(math.atan2(x, y)) - 60                          # Africa and the Americas to the viewer
            lon = (lon + 180) % 360 - 180
            return WHITE if abs(lat) > 72 else "#3FA957" if land(lon, lat) else "#2F8FE0"
        if z < 5 and math.hypot(x, y) < 1.2:
            return WOOD
    return _solid(18, 18, 18, f)


# ------------------------------------------------------------------ animals
def _dog(c):
    F, D = "#C98A4B", "#6E4423"

    def f(x, y, z):
        a = abs(x)
        if z < 8.4:
            if 4 < y < 6 and z < 1.2 and 1 < a < 3:
                return WHITE
            if a < 4 and -4 < y < 4 and not (a > 3 and (y > 3 or y < -3)):
                return WHITE if y > 2 and a < 2 else F
            return D if -6 < y < -4 and a < 1.1 and 3 < z < 7.2 else None
        if 8.4 < z < 9.6 and a < 3 and -2 < y < 4:
            return RED
        if 9.6 < z < 16.8:
            if 4 < a < 6 and -1 < y < 3 and z < 15.6 and not (a > 5 and z > 14.4):
                return D
            if a < 4 and -3 < y < 4:
                if y > 2 and 1 < a < 3 and 13.2 < z < 14.4:
                    return BLACK
                return D if 0 < x < 4 and z > 13.2 and y > 1 else F
            if a < 2 and 4 <= y < 6 and z < 13.2:
                return BLACK if y > 4 and a < 1 and z > 12 else WHITE
    return _solid(14, 13, 14, f)


def _frog(c):
    G = "#4DB848"

    def f(x, y, z):
        a = abs(x)
        for s in (-1, 1):
            if _ball(x, y, z, s * 3.2, 2.2, 9, 1.9, 1.9, 2.2):
                return BLACK if y > 3 and abs(x - s * 3.2) < 0.9 and 8.4 < z < 9.8 else WHITE if y > 3 else G
            if z < 5 and _ball(x, y, z, s * 5.4, -1, 1.6, 2.6, 4, 3.6):
                return shade(G, -0.14)
        if z < 1.2 and 3 < y < 7 and 2 < a < 6:
            return shade(G, -0.14)
        if _ball(x, y, z, 0, 0, 4.4, 5.6, 5, 4.6):
            if y > 2.6 and z < 3.6:
                return "#D8F0A8"
            if y > 3 and a < 3.6 and 4.8 < z < 6:
                return "#24592B"
            return G
    return _solid(17, 15, 10, f)


def _owl(c):
    B, L = "#8A5A33", "#E8C48A"

    def f(x, y, z):
        a = abs(x)
        if z < 1.2:
            return ORANGE if 1 < a < 3 and y > 1 and y < 5 else None
        if z < 15.6 and a < 5 and -4 < y < 4 and not (a > 4 and (y > 2 or y < -2)):
            if y > 2:
                if z > 9.6 and z < 14.4 and 0.9 < a < 4:
                    return BLACK if 1.9 < a < 3 and 10.8 < z < 13.2 else WHITE
                if z < 9.6 and a < 3:
                    return L if (int(x + 20) + int(z / BRICK)) % 2 else "#F6E2B8"
            return shade(B, -0.2) if a > 4 and z < 10.8 else B
        if 4 <= y < 5 and a < 1 and 9.6 < z < 12:
            return ORANGE
        if 15.6 < z < 18 and 3 < a < (5 if z < 16.8 else 4.01) and 0 < y < 3:
            return B
    return _solid(10, 11, 15, f)


def _bee(c):
    def f(x, y, z):
        if z < 2.4:
            return BLACK if abs(abs(y) - 1.5) < 0.6 and any(abs(x - q) < 0.6 for q in (-2.5, 0.5, 3.5)) else None
        if _ball(x, y, z, -0.6, 0, 6, 6.6, 4, 4.2):
            if x > 3.4:
                return BLACK if abs(y) > 1 and x > 4 and 6 < z < 7.4 else YELLOW
            return YELLOW if int((x + 20) / 2) % 2 else BLACK
        if -9 < x < -6 and abs(y) < 0.8 and abs(z - 6) < 0.8:
            return BLACK
        if 9.6 < z < 13.2 and 0.4 < abs(y) < 6 and _ball(x, abs(y), z, -0.6, 3.4, 10.8, 2.8, 3, 1.4):
            return "#DDF2FB"
        if 9 < z < 12 and abs(abs(y) - 1.5) < 0.6 and abs(x - 4 - (z - 9) * 0.4) < 0.7:
            return BLACK
    return _solid(19, 12, 11, f)


def _giraffe(c):
    F, D = "#F2BE4A", "#A8642A"

    def f(x, y, z):
        spot = math.sin(x * 1.9 + z * 0.9) * math.sin(z * 1.5 + y * 1.3) > 0.42
        if z < 8.4:
            return (BLACK if z < 1.2 else F) if any(abs(x - q) < 1.1 for q in (-3.5, 1.5)) and 1 < abs(y) < 3 else None
        if z < 13.2 and -5 < x < 3.6 and abs(y) < 3:
            return D if spot else F
        if 12 < z < 26 and abs(x - (2.4 + (z - 12) * 0.16)) < 1.3 and abs(y) < 1.1:
            return D if spot else F
        if 24 < z < 27.6 and 3.4 < x < 8.4 and abs(y) < 1.6 and not (x > 6.6 and z > 26.4):
            return BLACK if 5 < x < 6 and 25.2 < z < 26.4 and y > 0 and abs(y) > 0.6 else "#F8DDA0" if x > 6.6 else F
        if 27.6 < z < 30 and abs(x - 4.5) < 0.6 and 0.2 < abs(y) < 1.1:
            return D
        if -6.4 < x < -5 and abs(y) < 0.8 and 8 < z < 12:
            return D
    return _solid(18, 6, 25, f)


def _pig(c):
    F, D = "#F7A3B5", "#E57F97"

    def f(x, y, z):
        if z < 3.6 and any(abs(x - q) < 1.1 for q in (-4, 2)) and 1 < abs(y) < 3.6:
            return D if z < 1.2 else F
        if _ball(x, y, z, -1, 0, 6.4, 6.4, 4.4, 4.2):
            return F
        if _ball(x, y, z, 5, 0, 7.8, 3.3, 3.3, 3.3):
            return BLACK if abs(y) > 1.6 and 6 < x < 7.6 and 8.4 < z < 9.6 else F
        if 7 < x < 9.6 and abs(y) < 1.6 and 6 < z < 8.6:
            return D
        if 10.4 < z < 12.8 and 3 < x < 5.2 and 1 < abs(y) < 3:
            return D
        if -9 < x < -6.6 and abs(y) < 0.8 and 7 < z < 8.6:
            return D
    return _solid(20, 10, 11, f)


def _panda(c):
    def f(x, y, z):
        a = abs(x)
        if z < 7.2:
            if a < 4 and -4 < y < 3 and not (a > 3 and (y > 2 or y < -3)):
                return WHITE if z < 6 else BLACK
            if 3 <= y < 6 and 1 < a < 4 and z < 2.4:
                return "#4A4E58" if y > 4 and 1.2 < z else BLACK
            if 4 < a < 5 and -2 < y < 2 and 2.4 < z:
                return BLACK
            return "#5DBB46" if abs(x - 3.5) < 0.6 and 3 < y < 4 and z > 2.4 else None
        if z < 14.4 and a < 5 and -3 < y < 4 and not (a > 4 and (y > 2 or y < -2 or z > 13.2 or z < 8.4)):
            if y > 2:
                if 1 < a < 4 and 10.8 < z < 13.2:
                    return WHITE if 1.9 < a < 3 and z > 12 else BLACK
                if a < 1 and 9.6 < z < 10.8:
                    return BLACK
            return WHITE
        if 14.4 < z < 16.8 and 3 < a < (6 if z < 15.6 else 5) and 0 < y < 2:
            return BLACK
    return _solid(12, 13, 14, f)


# ------------------------------------------------------------------ things that go
def _bus(c):
    Y = "#F7B51A"

    def f(x, y, z):
        for cx in (-5.5, 5.5):
            if _wheel(x, y, z, cx, 2.2) and abs(y) > 2.6:
                return STONE if math.hypot(x - cx, z - 2.2) < 0.8 else BLACK
        if 1.2 < z < 12 and -10 < x < 7.4 and abs(y) < 4:
            if any(_wheel(x, y, z, q, 2.8, 2.2) for q in (-5.5, 5.5)) and abs(y) > 2.6:
                return None
            if 7.2 < z < 9.6:
                return GLASS if abs(y) > 2 and int(x + 20) % 3 and x < 6 or x > 6.4 and abs(y) < 3 else Y
            return BLACK if 4.8 < z < 6 else Y
        if 7.4 <= x < 10 and abs(y) < 3.6 and 1.2 < z < 6:
            return BLACK if z < 2.4 else "#FFF3B8" if x > 9 and abs(y) > 2 and 3.6 < z < 4.8 else Y
        if 12 < z < 13.2 and -9 < x < 6.4 and abs(y) < 3:
            return RED if x > 5 and abs(y) > 1.6 else WHITE
    return _solid(21, 9, 11, f)


def _tractor(c):
    def f(x, y, z):
        if _wheel(x, y, z, -4, 4.4) and 2.6 < abs(y) < 5:
            return YELLOW if math.hypot(x + 4, z - 4.4) < 1.9 else BLACK
        if _wheel(x, y, z, 5, 2.6) and 2.6 < abs(y) < 5:
            return YELLOW if math.hypot(x - 5, z - 2.6) < 1.1 else BLACK
        if 2.4 < z < 7.2 and -1 < x < 8 and abs(y) < 2.4:
            return BLACK if x > 7 and 3.6 < z < 6 and abs(y) < 1.6 else c[0]
        if 2.4 < z < 6 and -6 < x <= -1 and abs(y) < 2.6:
            return c[0]
        if 6 < z < 12 and -6 < x < -0.6 and abs(y) < 2.6:
            return GLASS if (abs(y) > 1.6 or x > -1.6) and -5 < x else c[0]
        if 12 < z < 13.2 and -7 < x < 0.6 and abs(y) < 3.2:
            return c[0]
        if abs(x - 4.5) < 0.6 and abs(y) < 0.6 and 7.2 < z < 12:
            return BLACK
    return _solid(18, 11, 11, f)


def _helicopter(c):
    def f(x, y, z):
        if z < 1.2:
            return BLACK if abs(abs(y) - 3) < 0.6 and -5 < x < 6 else None
        if z < 2.6 and abs(abs(y) - 3) < 0.6 and (abs(x + 2.5) < 0.6 or abs(x - 3.5) < 0.6):
            return BLACK
        if _ball(x, y, z, 1.6, 0, 6.2, 5.8, 3.7, 4.2):
            return GLASS if x > 3 and z > 5 else WHITE if 4.4 < z < 5.6 else c[0]
        if -12 < x < -2.6 and abs(y) < 1.1 and 6 < z < 8.6 - (x < -7):
            return c[0]
        if -13 < x < -10.4 and abs(y) < 0.6 and 6 < z < 12:
            return c[1]
        if 10 < z < 12 and abs(x - 1) < 1.1 and abs(y) < 1.1:
            return STONE
        if 12 < z < 13.2 and (abs(x - 1) < 11 and abs(y) < 1.1 or abs(y) < 11 and abs(x - 1) < 1.1):
            return "#3A3E48"
    return _solid(26, 23, 11, f)


def _balloon(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 4.8:
            return ("#A86B35" if z < 3.6 else "#C98A4B") if max(abs(x), abs(y)) < 2.6 else None
        if z < 9:
            return WOOD if abs(abs(x) - 2) < 0.6 and abs(abs(y) - 2) < 0.6 else None
        q = (z - 17.4) / 9
        R = 8.4 * math.sqrt(max(0, 1 - q * q)) if z > 17.4 else 8.4 * max(0, 1 - ((17.4 - z) / 11) ** 1.7)
        if r < R:
            if 16.2 < z < 18.6:
                return WHITE
            return [c[0], c[1], c[2], c[3]][int((a + math.pi) / TAU * 12 * 0.9999) % 4]
    return _solid(17, 17, 22, f)


def _firetruck(c):
    R = "#D9262C"

    def f(x, y, z):
        for cx in (-6, 6):
            if _wheel(x, y, z, cx, 2.2) and abs(y) > 2.6:
                return STONE if math.hypot(x - cx, z - 2.2) < 0.8 else BLACK
        if 1.2 < z < 8.4 and -10 < x < 10 and abs(y) < 4:
            if any(_wheel(x, y, z, q, 2.8, 2.2) for q in (-6, 6)) and abs(y) > 2.6:
                return None
            if x > 8 and abs(y) > 2 and 2.4 < z < 3.6:
                return "#FFF3B8"
            if 3.6 < z < 4.8:
                return WHITE
            return STONE if abs(y) > 2 and -9 < x < 2 and 4.8 < z < 7.2 and int(x + 20) % 3 else R
        if 8.4 < z < 12 and 3 < x < 10 and abs(y) < 4:
            return GLASS if z < 10.8 and (x > 8 and abs(y) < 3 or abs(y) > 2 and 5 < x < 8) else R
        if 12 < z < 13.2 and 6 < x < 8 and 1 < abs(y) < 3:
            return "#3F9BFF"
        h = 9.6 + (-x + 3) * 0.28                                             # the ladder
        if -11 < x < 3 and 1 < abs(y) < 2.1 and abs(z - h) < 0.7 or -11 < x < 3 and abs(y) <= 1 and abs(z - h) < 0.7 and int(x + 20) % 2:
            return "#E9ECF1"
        if 8.4 < z < 9.8 and -2 < x < 1 and abs(y) < 2.1:
            return "#3A3E48"
    return _solid(23, 9, 13, f)


def _ufo(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 3.6:
            return STONE if any(math.hypot(x - 4.4 * math.cos(q), y - 4.4 * math.sin(q)) < 1.1 for q in (0.5, 2.6, 4.7)) else None
        if z < 8.4:
            R = 9.6 - abs(z - 6) * 1.9
            if r < R:
                if 5 < z < 7 and r > R - 1.3 and int((a + math.pi) / TAU * 16) % 2:
                    return [c[1], c[0], c[3]][int((a + math.pi) / TAU * 16) // 2 % 3]
                return "#9AA3B5" if z < 7.2 else "#B9C1D0"
        elif _ball(x, y, z, 0, 0, 8.4, 4.4, 4.4, 5):
            return "#6FD66B" if r < 2.1 and z < 11 else GLASS
    return _solid(21, 21, 11, f)


# ------------------------------------------------------------------ holidays
def _ghost(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        wave = 1.8 + 1.5 * math.sin(a * 6)
        if (z > wave and z < 10 and r < 5.2 or _ball(x, y, z, 0, 0, 10, 5.2, 5.2, 5.8) and z >= 10) and y < 4.4:
            if y > 3.4:
                if 1 < abs(x) < 3 and 10.2 < z < 13.4:
                    return BLACK
                if abs(x) < 1.1 and 7.2 < z < 9.2:
                    return BLACK
                if 2 < abs(x) < 4 and 8.4 < z < 9.8:
                    return "#F9B4C4"
            return WHITE
        if 5 < abs(x) < 7 and abs(y) < 1.6 and 7 < z < 9.8:
            return WHITE
    return _solid(15, 11, 13, f)


def _shamrock(c):
    def f(x, y, z):
        if abs(y) > 1.6:
            return None
        for q in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 - TAU / 3):
            cx, cz = 4.7 * math.cos(q), 12 + 4.7 * math.sin(q)
            u, w = (x - cx) * math.sin(q) - (z - cz) * math.cos(q), (x - cx) * math.cos(q) + (z - cz) * math.sin(q)
            if math.hypot(abs(u) - 1.9, w - 0.9) < 2.7 or abs(u) < 2.4 + w * 0.55 and -4.4 < w < 1:
                return "#1F8A3E" if abs(u) < 0.6 and y > 0.4 else "#34B257"
        if z < 10 and abs(x - 1.4 * (1 - z / 10)) < 1.1 and abs(y) < 1.1:
            return "#1F8A3E"
    return _solid(18, 4, 18, f)


def _cane(c):
    def f(x, y, z):
        s = None
        if abs(y) < 1.6:
            if z < 15 and abs(x - 3) < 1.6:
                s = z
            elif z >= 15:
                r = math.hypot(x, z - 15)
                if 1.5 < r < 4.7:
                    s = 15 + math.atan2(z - 15, x) * 3.2
            elif x < 0 and abs(x + 3) < 1.6 and z > 11.4:
                s = 25 + (15 - z)
        if s is not None:
            return RED if int((s + (x + y) * 0.6 + 60) / 2.4) % 2 else WHITE
        if 5.6 < z < 8.6 and abs(y - 1.4) < 1.1 and (abs(x - 3) < 1.1 or 1 < abs(x - 3) < 4 and abs(z - 7.2) < abs(x - 3) * 0.5):
            return LEAF
    return _solid(16, 5, 17, f)


def _gingerbread(c):
    v, G = {}, "#B5713A"
    for k in range(5):
        for i in range(10):
            for j in range(9):
                if i in (0, 9) or j in (0, 8):
                    col = G
                    if j == 8 and i in (4, 5) and k < 3:
                        col = RED if k < 2 else WHITE
                    if (j == 8 and i in (2, 7) or i == 9 and j in (2, 6)) and k in (2, 3):
                        col = "#FFE27A"
                    if k == 4:
                        col = WHITE if (i + j) % 2 else G
                    v[i, j, k] = col
    sweets = [RED, "#34B257", YELLOW, PINK, BLUE]
    for k in range(6):
        for i in range(-1, 11):
            for j in range(-1 + k, 10 - k):
                if j in (-1 + k, 9 - k) or k == 5:
                    v[i, j, 5 + k] = sweets[(i * 2 + k) % 5] if (i + k * 2) % 4 == 0 else WHITE
                elif i in (0, 9):
                    v[i, j, 5 + k] = G
    for x, y in ((-2, 10), (11, 10)):                                         # lollipops by the door
        for k in range(3):
            v[x, y, k] = WHITE
        for i in (-1, 0, 1):
            for k in range(3):
                v[x + i, y, 3 + k] = RED if (i + k) % 2 else WHITE
    return v


# ------------------------------------------------------------------ rooms
def _bathroom(v, rng, n, c):
    _window(v, "back", 11, 4, 5, 3)
    _put(v, 0, 1, 1, 10, 6, 3, WHITE)                                         # the tub
    _put(v, 1, 2, 3, 8, 4, 1, GLASS)
    for x, y in ((3, 3), (4, 4), (6, 3), (5, 3), (7, 4)):
        v[x, y, 4] = WHITE
    v[6, 4, 4] = YELLOW                                                       # with a duck in it
    v[6, 4, 5] = YELLOW
    v[0, 3, 4] = v[0, 3, 5] = v[1, 3, 5] = STONE
    _put(v, 0, 9, 1, 3, 4, 3, c[0])                                           # washstand and mirror
    _put(v, 0, 9, 4, 3, 4, 1, WHITE)
    _put(v, 1, 10, 4, 1, 2, 1, GLASS)
    _window(v, "left", 9, 3, 6, 3, STONE, "#DDF2FB")
    _put(v, 13, 0, 1, 3, 2, 5, WHITE)                                         # the toilet
    _put(v, 13, 2, 1, 3, 3, 2, WHITE)
    _put(v, 13, 2, 3, 3, 3, 1, c[1])
    _put(v, 6, 9, 0, 7, 5, 1, c[2])                                           # a mat
    _put(v, 14, 13, 1, 3, 3, 3, "#D9A86C")                                    # a basket of towels
    _put(v, 14, 13, 4, 2, 3, 1, c[1])
    _put(v, 14, 13, 5, 2, 2, 1, c[0])
    _pot(v, 1, 15, 1, c[3])


def _cafe(v, rng, n, c):
    _window(v, "left", 10, 5, 4, 4)
    _picture(v, "back", 12, 6, c)
    _put(v, 0, 0, 5, 9, 1, 1, WOOD)                                           # shelves with cups
    for x in range(1, 9, 2):
        v[x, 0, 6] = c[x % len(c)]
    _put(v, 1, 4, 1, 9, 2, 4, c[0])                                           # the counter
    _put(v, 1, 5, 2, 9, 1, 1, shade(c[0], 0.3))
    _put(v, 1, 4, 5, 9, 2, 1, WOOD)
    _put(v, 1, 4, 6, 3, 2, 3, STONE)                                          # the machine
    v[2, 5, 6] = v[2, 5, 7] = BLACK
    v[1, 4, 9] = v[3, 4, 9] = WHITE
    _put(v, 6, 4, 6, 3, 2, 2, GLASS)                                          # cakes under glass
    v[6, 5, 6], v[7, 5, 6], v[8, 5, 6] = PINK, "#6B3F24", YELLOW
    for x, y in ((3, 12), (12, 5), (12, 13)):                                 # tables, cups and stools
        _put(v, x, y, 1, 1, 1, 3, BLACK)
        _put(v, x - 1, y - 1, 4, 3, 3, 1, WHITE)
        v[x, y, 5] = c[1]
        for sx, sy in ((x + 3, y), (x, y + 3)):
            if sx < n and sy < n:
                _put(v, sx, sy, 1, 1, 1, 2, WOOD)
                v[sx, sy, 3] = c[2]
    _pot(v, 15, 1, 1, c[3])


MORE = (
    (bricks.THINGS, bricks.OPTIONS, "brk_what", {
        "burger": ("Burger", _burger, ["burger", "hamburger", "fast food"]), "cup": ("Coffee Cup", _cup, ["coffee", "cup", "cafe"]), "lighthouse": ("Lighthouse", _lighthouse, ["lighthouse", "coast", "sea"]),
        "windmill": ("Windmill", _windmill, ["windmill", "farm", "countryside"]), "trophy": ("Trophy", _trophy, ["trophy", "winner", "award"]), "camera": ("Camera", _camera, ["camera", "photography", "photo"]),
        "gamepad": ("Game Controller", _gamepad, ["game controller", "gaming", "gamepad"]), "crown": ("Crown", _crown, ["crown", "king", "royal"]), "bulb": ("Light Bulb", _bulb, ["light bulb", "idea", "innovation"]),
        "pineapple": ("Pineapple", _pineapple, ["pineapple", "fruit", "summer"]), "guitar": ("Guitar", _guitar, ["guitar", "music", "instrument"]), "globe": ("Globe", _globe, ["globe", "earth", "world", "geography"])}),
    (bricks2.ANIMALS, bricks2.OPTIONS, "brk_animal", {
        "dog": ("Dog", _dog, ["dog", "puppy", "pet"]), "frog": ("Frog", _frog, ["frog", "pond", "amphibian"]), "owl": ("Owl", _owl, ["owl", "bird", "wisdom"]), "bee": ("Bee", _bee, ["bee", "honey bee", "insect"]),
        "giraffe": ("Giraffe", _giraffe, ["giraffe", "safari", "wildlife"]), "pig": ("Pig", _pig, ["pig", "farm animal", "piggy"]), "panda": ("Panda", _panda, ["panda", "bear", "bamboo"])}),
    (bricks2.RIDES, bricks2.OPTIONS, "brk_ride", {
        "bus": ("School Bus", _bus, ["school bus", "bus", "back to school"]), "tractor": ("Tractor", _tractor, ["tractor", "farm", "agriculture"]), "helicopter": ("Helicopter", _helicopter, ["helicopter", "flight", "rescue"]),
        "balloon": ("Hot Air Balloon", _balloon, ["hot air balloon", "travel", "adventure"]), "firetruck": ("Fire Truck", _firetruck, ["fire truck", "fire engine", "emergency"]), "ufo": ("Flying Saucer", _ufo, ["ufo", "flying saucer", "alien", "space"])}),
    (bricks2.DAYS, bricks2.OPTIONS, "brk_day", {
        "ghost": ("Halloween Ghost", _ghost, ["ghost", "halloween", "spooky"]), "shamrock": ("Shamrock", _shamrock, ["shamrock", "st patricks day", "clover", "lucky"]), "cane": ("Candy Cane", _cane, ["candy cane", "christmas", "sweets"]),
        "gingerbread": ("Gingerbread House", _gingerbread, ["gingerbread house", "christmas", "cookies", "sweets"])}),
    (bricks2.ROOMS, bricks2.OPTIONS, "brk_room", {"bathroom": ("Bathroom", _bathroom, ["bathroom", "bathtub", "hygiene"]), "cafe": ("Cafe", _cafe, ["cafe", "coffee shop", "restaurant"])}),
)
for _table, _opts, _key, _new in MORE:
    _table.update(_new)
    for _st, _rows in _opts:
        for _k, _lab, _names in _rows:
            if _k == _key:
                _names.update({k: q[0] for k, q in _new.items()})


# ------------------------------------------------------------------ ideas for business
def _scene(kind, c, rng):
    v = {}
    if kind == "bars":
        n, h = rng.choice([5, 6]), rng.uniform(2, 3)
        for i in range(n):
            tall = max(1, round(h + i * rng.uniform(1.7, 2.3) + rng.uniform(-0.8, 0.8)))
            _put(v, i * 4, 0, 0, 3, 3, tall, c[i % len(c)])
    elif kind == "steps":
        n = rng.choice([5, 6, 7])
        for i in range(n):
            _put(v, i * 3, 0, 0, 3, 4, i + 1, c[i % len(c)])
        x = (n - 1) * 3 + 1
        _put(v, x, 1, n, 1, 1, 7, WHITE)
        _put(v, x + 1, 1, n + 4, 4, 1, 3, RED if c[(n - 1) % len(c)] != RED else YELLOW)
        v.pop((x + 4, 1, n + 5))
    elif kind == "missing":
        for x in range(18):
            for z in range(9):
                for y in (0, 1):
                    if not (8 <= x < 12 and 4 <= z < 6):
                        v[x, y, z] = c[0]
        _put(v, 10, 8, 2, 4, 2, 2, c[1])
    elif kind == "ring":
        cuts = sorted(rng.sample(range(1, 12), 3))
        cuts = [q / 12 for q in cuts] + [1.0]
        for x in range(20):
            for y in range(20):
                X, Y = x - 9.5, y - 9.5
                r, a = math.hypot(X, Y), (math.atan2(Y, X) / TAU + 0.6) % 1
                if 4.2 < r < 9.8:
                    k = next(i for i, q in enumerate(cuts) if a < q)
                    for z in range(2 + (k * 2) % 5):
                        v[x, y, z] = c[k % len(c)]
    else:
        n = rng.choice([4, 5])                                                # an arrow going up behind rising blocks
        for i in range(n):
            _put(v, i * 4, 4, 0, 3, 3, 1 + i, c[1:][i % (len(c) - 1)] if len(c) > 2 else c[1])
        x = n * 4 + 1
        for z in range(17):
            half = 2 if z < 10 else 17 - z - 1 if z > 10 else 6
            for a in range(-half, half):
                for d in (0, 1, 2):
                    v[x + a, 4 + d, z] = c[0]
    return v


IDEAS = {"bars": ("Bar Chart", ["bar chart", "growth", "statistics"], "Growing Business Chart"), "steps": ("Steps to Success", ["steps", "success", "goal", "flag"], "Staircase With a Flag, Career and Goal Concept"),
         "missing": ("The Missing Piece", ["missing piece", "solution", "teamwork", "problem solving"], "Wall With a Gap and the Brick That Fits, Solution Concept"),
         "ring": ("Ring Chart", ["donut chart", "pie chart", "market share", "data"], "Donut Chart With Raised Parts"), "arrow": ("Growth Arrow", ["arrow", "growth", "profit", "increase"], "Rising Arrow, Profit Growth Concept")}


def brick_business(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "classic", "pastel", "candy", "neon", "ocean", "retro", "mono"))
    kind = _pick("brk_idea", rng.choice(list(IDEAS)))
    kind = kind if kind in IDEAS else "bars"
    use = [c for c in _apart(cols, bg, 0.14) if luminance(c) < 0.8] or cols
    rng.shuffle(use)
    use = use if len(use) > 1 else use + [shade(use[0], 0.4)]
    v = _scene(kind, use, rng)
    plate = rng.choice([q for q in _apart([WHITE, STONE, BLACK], bg, 0.12)])
    b = Build(v, rng, base=_around(v), base_col=plate)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.84)
    _ground(doc, kit, b.base, bg, b)
    b.draw(kit, anim.t())
    label, words, what = IDEAS[kind]
    title = f"{what} Built From {name} Toy Bricks, Isometric 3D Building Block Business Infographic, Playful Startup and Finance Illustration"
    return doc, _say("brick_business", f"Toy Brick {label}", title, [f"Toy Brick {label}", f"Building Block {label}", "Playful Business Concept"], f"{label}, built from toy bricks.",
                     words + ["business", "finance", "infographic", "strategy", "isometric", "startup"], cols, bg)


# ------------------------------------------------------------------ studs seen from above
def _studs(doc, grid, s, ox, oy, rng, big=((4, 4), (2, 4), (4, 2), (2, 2), (1, 2), (2, 1), (1, 1)), shine=True):
    """Plates and studs for cells {(i, j): colour}."""
    doc.layer("Plates")
    doc.layer("Studs")
    rim = max(0.5, s * 0.024) * params.get().stroke
    laid = _merge(grid, rng, 0, list(big)) if anim.t() is None else [(x, y, 1, 1, c) for (x, y), c in sorted(grid.items())]
    for x, y, a, b, c in laid:
        doc.add("Plates", Shape(rect(ox + x * s, oy + y * s, a * s, b * s), fill=c, stroke=joint(c), width=rim, join="miter"))
        if light.real() and len(grid) < 3000:
            light.plate_above(doc.layer("Plates").append, ox + x * s, oy + y * s, a * s, b * s, s, c)
    r, tone = s * 0.31, {c: (shade(c, -0.26), shade(c, 0.10), shade(c, 0.42)) for c in set(grid.values())}
    for (i, j), c in sorted(grid.items()):
        x, y = ox + (i + 0.5) * s, oy + (j + 0.5) * s
        if light.real():
            light.stud_above(doc.layer("Studs").append, x, y, s, c, shine and len(grid) < 3000)
            continue
        low, top, lit = tone[c]
        doc.add("Studs", Shape(circle(x + s * 0.055, y + s * 0.075, r * 1.03), fill=low))
        doc.add("Studs", Shape(circle(x, y, r), fill=top))
        if shine:
            q = [(x + math.cos(g) * r * 0.80, y + math.sin(g) * r * 0.80) for g in (3.3, 3.75, 4.2, 4.65)]
            from .core import Path
            doc.add("Studs", Shape(Path().M(*q[0]).C(*bricks._ctrl(q)), stroke=lit, width=s * 0.05))


SIGNS = ["SALE", "OPEN", "HELLO", "WELCOME", "PARTY", "NEW", "WOW", "PLAY", "BIG SALE", "HAPPY BIRTHDAY", "THANK YOU", "GAME ON", "LETS PLAY", "KIDS ZONE", "COMING SOON", "HAVE FUN", "GOOD JOB", "BACK TO SCHOOL"]


def brick_sign(rng, W, H, pal=None):
    name, cols, _bg = _colors(rng, pal)
    typed = "".join(q for q in params.typed() if q in pixelfont.G and q not in ".:-")[:30].strip()
    word = typed or rng.choice(SIGNS)
    words = [q[i:i + 10] for q in word.split() or ["HELLO"] for i in range(0, len(q), 10)]      # (a very long word goes on in the next line)
    best = None
    for n in range(1, len(words) + 1):                                        # as many lines as make it largest
        lines, i = [], 0
        want = sum(map(len, words)) / n
        while i < len(words):
            line = [words[i]]
            i += 1
            while i < len(words) and len(" ".join(line)) + len(words[i]) / 2 < want:
                line.append(words[i])
                i += 1
            lines.append(" ".join(line))
        wide, tall = max(len(q) for q in lines) * 6 - 1 + 8, len(lines) * 9 - 2 + 8
        s = min(W / wide, H / tall)
        if best is None or s > best[0]:
            best = (s, lines)
    s, lines = best
    s = min(s, min(W, H) / 16)
    nx, ny = math.ceil(W / s - 1e-6), math.ceil(H / s - 1e-6)
    ox, oy = (W - nx * s) / 2, (H - ny * s) / 2
    order = sorted(cols, key=luminance)
    dark = _pick("brk_back", "dark" if rng.random() < 0.5 else "light") == "dark"
    ground = order[0] if dark else order[-1]
    other = [q for q in cols if q != ground] or [WHITE if luminance(ground) < 0.4 else BLACK]
    ink = _apart(other, ground, 0.3)
    rng.shuffle(ink)
    each, frame = rng.random() < 0.6, rng.choice(["marquee", "marquee", "checks", "line"])
    ring = _apart(other, ground, 0.15)
    t = anim.t()
    grid = {(i, j): ground for i in range(nx) for j in range(ny)}
    run = [(i, 1) for i in range(1, nx - 1)] + [(nx - 2, j) for j in range(2, ny - 1)] + [(i, ny - 2) for i in range(nx - 3, 0, -1)] + [(1, j) for j in range(ny - 3, 1, -1)]
    go = 0 if t is None else int(t * 24)
    for k, at in enumerate(run):
        if frame == "marquee":
            grid[at] = ring[(k // 2 - go) % len(ring)] if ((k // 2) - go) % 2 == 0 else ground
        elif frame == "checks":
            grid[at] = ring[(k - go) % len(ring)]
        else:
            grid[at] = ring[0] if t is None or (k - go) % 12 > 2 else shade(ring[0], 0.55)      # lights run along it
    y0, k = (ny - (len(lines) * 9 - 2)) // 2, 0
    for m, line in enumerate(lines):
        x0 = (nx - (len(line) * 6 - 1)) // 2
        for q in line:
            for r, row in enumerate(pixelfont.G[q]):
                for a, on in enumerate(row):
                    if on == "1" and (x0 + a, y0 + m * 9 + r) in grid:
                        grid[x0 + a, y0 + m * 9 + r] = ink[(k if each else m) % len(ink)]
            x0, k = x0 + 6, k + (q != " ")
    doc = Doc(W, H, ground)
    _studs(doc, grid, s, ox, oy, rng, shine=len(grid) < 4000)
    nice = word.title()
    title = f"{nice} Sign Made of {name} Toy Brick Studs, Building Block Lettering With a Colorful Frame, Playful Banner and Poster Design"
    return doc, _say("brick_sign", f"Toy Brick Sign {nice}", title, [f"{nice} Brick Sign", "Building Block Banner", "Studded Lettering"], f"The words {nice}, laid from the studs of toy bricks.",
                     ["sign", "banner", "lettering", "typography", "poster", "pixel art", *[q.lower() for q in word.split()]], cols, ground)


# ------------------------------------------------------------------ letters and numbers
def brick_alphabet(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal)
    kind = _pick("brk_abc", rng.choice(["all", "all", "letters", "numbers"]))
    A, N = "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789"
    L = {"letters": A, "numbers": N}.get(kind, A + N)
    use = _apart(cols, bg, 0.16)
    rng.shuffle(use)
    deep, one = 1, rng.random() < 0.25
    n = len(L)
    nx = max(1, min(range(1, n + 1), key=lambda k: abs(math.log((W / k / 6.0) / (H / math.ceil(n / k) / 9.6)))))
    ny = math.ceil(n / nx)
    cw, ch = W * 0.92 / nx, H * 0.92 / ny
    doc, t = Doc(W, H, bg), anim.t()
    for i, q in enumerate(L):
        row = i // nx
        many = min(nx, n - row * nx)
        x, y = W / 2 + (i % nx - (many - 1) / 2) * cw, H * 0.04 + (row + 0.5) * ch
        c = use[0] if one else use[(i + row) % len(use)]
        vox = {(a, d, 6 - r): c for r, line in enumerate(pixelfont.G["O" if q == "0" else q]) for a, on in enumerate(line) if on == "1" for d in range(deep)}
        b = Build(vox, rng, hz=1.0)
        P = b.corners()
        x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
        s = min(cw / 6.4, ch / 10.6) * 0.95
        hop = 0.0 if t is None else max(0.0, math.sin(TAU * (2 * t - i / n))) ** 6 * s * 1.6
        b.draw(Kit(doc, s, x - (x0 + x1) / 2 * s, y - (y0 + y1) / 2 * s - hop, "Letters"))
    what = {"letters": "Alphabet", "numbers": "Numbers 0 to 9"}.get(kind, "Alphabet and Numbers")
    title = f"{name} Toy Brick {what} Set, Isolated Isometric 3D Building Block Letters With Studs, Playful Kids Typography for School and Party"
    return doc, _say("brick_alphabet", f"Toy Brick {what}", title, [f"{name} Brick {what}", "Building Block Letters", "Isometric Toy Font"], "Letters and numbers, each built from toy bricks.",
                     ["alphabet", "letters", "numbers", "abc", "font", "typography", "set", "isolated", "education", "school"], cols, bg, element=True)


# ------------------------------------------------------------------ the world
def brick_map(rng, W, H, pal=None):
    name, cols, _bg = _colors(rng, pal)
    look = _pick("brk_map", rng.choice(["one", "parts", "bands"]))
    order = sorted(cols, key=luminance)
    dark = _pick("brk_back", "dark" if rng.random() < 0.4 else "light") == "dark"
    sea = order[0] if dark else order[-1]
    ground = _apart([q for q in cols if q != sea] or [WHITE if luminance(sea) < 0.4 else BLACK], sea, 0.18)
    rng.shuffle(ground)
    nx = params.cells(92, 48, 130)
    s = W / nx
    ny = math.ceil(H / s)
    ny += (ny ^ nx) & 1
    oy = (H - ny * s) / 2
    per = 360 / (nx - 2)
    t = anim.t()

    def part(lon, lat):
        """Which part of the world, roughly."""
        if lon < -30 or lat > 59 and lon < -12:
            return 0 if lat > 12 else 1
        if lat < -10 and lon > 105:
            return 4
        if lat < 36 and lon < 52 and not (lat > 12 and lon > 43 or lat > 30 and lon > 34):
            return 2
        return 3 if lon < 42 and lat > 35 else 5
    grid, many = {}, 0
    for i in range(nx):
        for j in range(ny):
            lon, lat = (i + 0.5 - nx / 2) * per, -(j + 0.5 - ny / 2) * per + 14
            on = abs(lon) < 180 and -58 < lat < 84 and sum(land(lon + a * per, lat + b * per) for a in (-0.3, 0, 0.3) for b in (-0.3, 0, 0.3)) >= 5
            many += on
            if on:
                k = part(lon, lat) if look == "parts" else int((84 - lat) / 142 * len(ground) * 1.999) if look == "bands" else 0
                grid[i, j] = ground[k % len(ground)]
            else:
                deep = 0.0 if t is None else 0.5 + 0.5 * math.sin(TAU * (t + i / nx * 2 + j / ny))
                grid[i, j] = shade(sea, (0.14 if luminance(sea) < 0.2 else -0.12) * round(deep * 3) / 3) if t is not None else sea
    doc = Doc(W, H, sea)
    _studs(doc, grid, s, 0, oy, rng, shine=False)
    title = f"World Map Made of {name} Toy Brick Studs, Building Block Pixel Map of the Continents, Playful Geography Background for Kids and Classroom"
    return doc, _say("brick_map", "Toy Brick World Map", title, [f"{name} Brick World Map", "Building Block Map", "Studded World Map"], "The map of the world, laid from the studs of toy bricks.",
                     ["world map", "map", "continents", "geography", "travel", "earth", "education", "pixel art"], cols, sea)


# ------------------------------------------------------------------ icons
_I = {
    "heart": "..##.##..|.#######.|#########|#########|.#######.|..#####..|...###...|....#....|.........", "star": "....#....|....#....|...###...|#########|.#######.|..#####..|..#####..|.##...##.|.#.....#.",
    "check": ".........|........#|.......##|......##.|#....##..|##..##...|.####....|..##.....|.........", "home": "....#....|...###...|..#####..|.#######.|#########|.#######.|.###.###.|.###.###.|.###.###.",
    "mail": ".........|#########|##.....##|#.#...#.#|#..#.#..#|#...#...#|#.......#|#########|.........", "search": "..####...|.#....#..|#......#.|#......#.|#......#.|.#....#..|..#####..|......##.|.......##",
    "play": ".##......|.####....|.######..|.#######.|.########|.#######.|.######..|.####....|.##......", "bell": "....#....|...###...|..#####..|..#####..|..#####..|.#######.|#########|.........|...###...",
    "user": "...###...|..#####..|..#####..|..#####..|...###...|.........|..#####..|.#######.|#########", "lock": "...###...|..#...#..|..#...#..|.#######.|.#######.|.###.###.|.###.###.|.#######.|.#######.",
    "sun": "....#....|.#.....#.|...###...|..#####..|#.#####.#|..#####..|...###...|.#.....#.|....#....", "moon": "...###...|..###....|.###.....|.###.....|.###.....|.####...#|..#######|...#####.|.........",
    "bolt": ".....##..|....##...|...##....|..##.....|.#######.|.....##..|....##...|...##....|..##.....", "chat": ".........|.#######.|#########|#..#.#..#|#########|.#######.|..##.....|..#......|.........",
    "up": "....#....|...###...|..#####..|.#######.|...###...|...###...|...###...|...###...|.........", "cart": "##.......|.#.......|.########|.#######.|.#######.|.######..|.........|..#...#..|..#...#..",
    "plus": ".........|...###...|...###...|.#######.|.#######.|.#######.|...###...|...###...|.........", "note": "...######|...######|...#....#|...#....#|...#....#|.###..###|####.####|###..###.|.........",
    "cup": ".........|.######..|.#######.|.######.#|.######.#|.#######.|.######..|..####...|.........", "flag": ".##......|.######..|.########|.########|.######..|.##......|.##......|.##......|.##......",
    "camera": ".........|...###...|#########|###...###|##.###.##|##.###.##|###...###|#########|.........", "gift": "..#...#..|...#.#...|#########|#########|....#....|.###.###.|.###.###.|.###.###.|.###.###.",
    "leaf": "......###|...######|..######.|.######..|.#####...|.####....|.###.....|#........|.........", "wifi": "..#####..|.#.....#.|#.......#|..#####..|.#.....#.|....#....|...###...|....#....|.........",
}


def brick_icons(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal)
    n = params.items(rng.choice([9, 12, 12, 16, 20]))
    n = min(n, len(_I))
    nx = min(range(1, n + 1), key=lambda k: abs(math.log((W / k) / (H / math.ceil(n / k)))) + (0.5 if n % k else 0))
    ny = math.ceil(n / nx)
    keys = rng.sample(list(_I), n)
    use = _apart(cols, bg, 0.12)
    rng.shuffle(use)
    side = 13
    s = min(W * 0.92 / nx, H * 0.92 / ny) / (side + 2.4)
    doc = Doc(W, H, bg)
    doc.layer("Shadow")
    way = rng.choice(["plate", "plate", "white"])
    for i, key in enumerate(keys):
        cx, cy = W / 2 + (i % nx - (nx - 1) / 2) * s * (side + 2.4), H / 2 + (i // nx - (ny - 1) / 2) * s * (side + 2.4)
        ox, oy = cx - side * s / 2, cy - side * s / 2
        c = use[(i + i // nx) % len(use)]
        ink = (max(cols + [WHITE, BLACK], key=lambda q: abs(luminance(q) - luminance(c))) if way == "plate" else c)
        back = c if way == "plate" else (WHITE if luminance(c) < 0.55 else BLACK)
        P = _I[key].split("|")
        grid = {(a, b): back for a in range(side) for b in range(side) if not (a in (0, side - 1) and b in (0, side - 1))}
        for b, row in enumerate(P):
            for a, on in enumerate(row):
                if on == "#":
                    grid[a + 2, b + 2] = ink
        doc.add("Shadow", Shape(rect(ox + s * 0.45, oy + s * 0.55, side * s, side * s), fill=shade(bg, -0.12) if luminance(bg) > 0.05 else shade(bg, 0.07)))
        _studs(doc, grid, s, ox, oy, rng, shine=n * side * side < 2200)
    title = f"Set of {n} {name} Toy Brick Icons, Pixel Art App Symbols on Studded Plates, Playful Building Block User Interface Collection"
    return doc, _say("brick_icons", "Toy Brick Icon Set", title, [f"{name} Brick Icons", "Building Block Icon Set", "Studded Pixel Icons"], "Icons laid from the studs of toy bricks, each on a plate of its own.",
                     ["icons", "icon set", "app", "user interface", "pixel art", "symbols", "social media", "collection"], cols, bg, element=True)


STYLES = {"brick_business": "Toy brick business ideas (charts, steps, missing piece)", "brick_sign": "Toy brick sign (type a word)", "brick_alphabet": "Toy brick alphabet and numbers", "brick_map": "Toy brick world map",
          "brick_icons": "Toy brick icons on plates"}
GENERATORS = {k: globals()[k] for k in STYLES}
OPTIONS = (
    (("brick_business",), [("brk_idea", "Idea", {**_ANY, **{k: q[0] for k, q in IDEAS.items()}}), _COLORS, _BACK]),
    (("brick_sign", "brick_icons"), [_COLORS, _BACK]),
    (("brick_alphabet",), [("brk_abc", "Which", {**_ANY, "all": "Letters and numbers", "letters": "Letters", "numbers": "Numbers"}), _COLORS, _BACK]),
    (("brick_map",), [("brk_map", "The land", {**_ANY, "one": "One color", "parts": "Every continent its own", "bands": "In bands"}), _COLORS, _BACK]),
)
OPTIONS = tuple((styles, [*rows, _FINISH]) for styles, rows in OPTIONS)
