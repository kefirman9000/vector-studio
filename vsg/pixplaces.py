"""More isometric pixel worlds (own designs; see pix, pixkit, pixrooms, pixiso):
  pixel_beach  - a boardwalk with shops, sand full of people, a pier with a big wheel, and the sea
  pixel_park   - an amusement park: coaster, wheel, carousel, tents, stalls and crowds
  pixel_subway - underground platforms with trains, some opened up so we see who rides
  pixel_xmas   - the town at Christmas: a great tree, a market, an ice rink, lights and a sleigh"""
import math

import numpy as np

from . import pixiso as I
from . import pixkit as K
from . import pixrooms as R_
from .geoart import _out
from .pix import Pix, letters, shade, text_cells, width

TAU = math.tau
BRIGHT = ["#F0483A", "#2E9BE8", "#FFC82E", "#5CC24A", "#F062A8", "#8A4AD8", "#22A884", "#F58A2A"]
I.THEMES["xmas"] = ("#98A4C0", "#FFFFFF", "#E4ECFA", "#F0F5FF", ("#7E88DC", 0.66))


# ---------------------------------------------------------------- pieces
def beam(p, a, b, r, c, shine=False):
    """A round bar from a to b."""
    n = max(1, int(math.dist(a, b) / (r * 1.1)))
    for i in range(n + 1):
        t = i / n
        p.ball(*[a[k] + (b[k] - a[k]) * t for k in range(3)], r, r, r, c, shine=shine)
        p.plain.add(p.pid)


def wedges(p, x, y, n, c, c2, turn=0.0):
    """A texture of stripes that run to the top of a round roof."""
    def tex(f, u, v, col, s):
        X, Y, _z = s.at
        k = np.floor((np.arctan2(Y - y, X - x) / TAU + turn) * n).astype(int) % 2 == 0
        a = np.array([s.col(shade(c, 0.24)), s.col(c), s.col(shade(c, -0.22))], np.int32)[f]
        b = np.array([s.col(shade(c2, 0.24)), s.col(c2), s.col(shade(c2, -0.22))], np.int32)[f]
        return np.where(k, a, b)
    return tex


def bust(p, rng, x, y, z, look=0, up=False, o=None):
    """Somebody down to the waist, for seats and boats."""
    o = o or K.outfit(rng)
    p.obj()
    A = K.At(p, x - 8, y - 8, 16, 16, look, z)
    A.box(5, 3, 0, 5.6, 10, 8, o["top"])
    for b in (0.6, 12.6):
        A.box(6, b, 1 if not up else 6, 3.4, 2.8, 6, o["top"])
        if up:
            A.box(6, b, 12, 3.4, 2.8, 7, o["skin"])
    K._head(p, A, o, 8.4, rng)


def stall(p, rng, x, y, look=0, text=None, z=2.2, c=None, c2="#FFFFFF", snow=False, night=False, goods=None):
    """A booth 40 wide and 26 deep with a striped roof, a keeper and things to buy."""
    c = c or rng.choice(BRIGHT)
    o = K.outfit(rng)
    if snow:
        o.update(cut="beanie", hat="#E8433A")
    A = K.At(p, x, y, 26, 40, look, z)
    a, b, _w, _d = A.xy(9, 20)
    K.person(p, rng, a, b, look, "stand", z, o)
    p.obj()
    for q in (0, 38):
        for d in (0, 22):
            A.box(d, q, 0, 2, 2, 38, "#8A5A34")
    A.box(0, 0, 0, 1.6, 40, 36, shade(c, -0.1))
    A.box(17, 0, 0, 7, 40, 15, "#B87A44", K.wall_tex("plank", "#B87A44", 0, 0, z))
    A.box(16, -1, 15, 9, 42, 2, "#F2E0C0")
    for i in range(6):
        g = rng.choice(goods or BRIGHT)
        r = rng.choice([2.0, 2.4])
        A.ball(20.5, 5 + 6 * i, 17 + r, r, r, r + 0.4, g)
    X, Y, dx, dy = A.xy(-2, -2, 32, 44)
    st = lambda f, u, v, col, s: np.where((np.where(f == 0, (u if look in (0, 2) else v), np.where(f == (1 if look in (0, 2) else 2), u, 0)) - int(X if look in (0, 2) else Y)) // 6 % 2 == 0, np.where(f == 2, s.col(shade(c, -0.24)), s.col(c)), np.where(f == 2, s.col(shade(c2, -0.2)), s.col(c2)))
    Z = z + 36
    k = 0.36
    if look in (0, 2):
        pl = [(0, k, 1, k * (Y + dy) + Z + 2), (0, -k, 1, -k * Y + Z + 2), (1, 0, 0, X + dx), (-1, 0, 0, -X), (0, 1, 0, Y + dy), (0, -1, 0, -Y), (0, 0, -1, -Z)]
        fc = [0, 0, 2, 2, 1, 1, 0]
    else:
        pl = [(k, 0, 1, k * (X + dx) + Z + 2), (-k, 0, 1, -k * X + Z + 2), (0, 1, 0, Y + dy), (0, -1, 0, -Y), (1, 0, 0, X + dx), (-1, 0, 0, -X), (0, 0, -1, -Z)]
        fc = [0, 0, 1, 1, 2, 2, 0]
    p.solid(pl, (X, Y, Z, X + dx, Y + dy, Z + 9), c, st if not snow else (lambda f, u, v, col, s: np.where(f == 0, s.col("#F4F8FF"), st(f, u, v, col, s))), faces=fc)
    if text and A.front:
        w = width(text) + 6
        if w <= 42:
            cells = {(i + 3, j + 2) for i, j in text_cells(text)}
            A.show(26.4, 20 - w / 2, 23, w, 9, letters(cells, w, 9), {"#": "#FFFFFF", ".": shade(c, -0.35), "base": shade(c, -0.35)}, "#" if night else "", 1.4)
    if night:
        p.lamps.append((x + 20, y + 20, 14, 44))


def wheel(p, rng, x, y, z=0.0, r=58, c=None, night=False, along="x"):
    """A big wheel standing in the plane of x and z (or y and z)."""
    c = c or rng.choice(BRIGHT)
    H = z + r + 20
    P = (lambda u, v, w: (x + u, y + v, H + w)) if along == "x" else (lambda u, v, w: (x + v, y + u, H + w))
    p.obj()
    for e in (-1, 1):
        for u in (-r * 0.42, r * 0.42):
            beam(p, P(u, 13 * e, z - H + 1), P(0, 9 * e, 0), 1.7, "#F2F2F6")
    p.box(x - 34, y - 20, z, 68, 40, 3, "#C8B8A8") if along == "x" else p.box(x - 20, y - 34, z, 40, 68, 3, "#C8B8A8")
    n = 12
    t0 = rng.uniform(0, 1)
    for e in (-5, 5):
        for i in range(n):
            a = (i + t0) * TAU / n
            beam(p, P(0, e, 0), P(r * math.cos(a), e, r * math.sin(a)), 0.9, shade(c, 0.3))
        m = int(TAU * r / 1.8)
        for i in range(m):
            a = i * TAU / m
            p.ball(*P(r * math.cos(a), e, r * math.sin(a)), 1.5, 1.5, 1.5, c)
            p.plain.add(p.pid)
        if e > 0:
            for i in range(n * 3):
                a = (i / 3 + t0) * TAU / n
                p.ball(*P(r * math.cos(a), e + 1.6, r * math.sin(a)), 1.7, 1.7, 1.7, ("#FFE04A", "#FFFFFF", "#FF7AB8")[i % 3], shine=night)
    p.ball(*P(0, 0, 0), 5, 9, 5, "#FFC82E")
    for i in range(n):
        a = (i + t0) * TAU / n
        X, Y, Z = P(r * math.cos(a), 0, r * math.sin(a))
        cc = BRIGHT[i % len(BRIGHT)]
        p.obj()
        for q in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
            p.box(X + q[0] - 0.6, Y + q[1] - 0.6, Z - 12, 1.2, 1.2, 10, "#FFFFFF")
        p.box(X - 6.5, Y - 6.5, Z - 19, 13, 13, 7, cc)
        p.tube(X, Y, Z - 2, 8.6, 4.6, cc, r2=1)
        if rng.random() < 0.8:
            p.ball(X, Y, Z - 8, 3.4, 3.4, 3.4, rng.choice(K.SKIN))
            p.ball(X - 0.8, Y - 0.8, Z - 6.8, 3.4, 3.4, 3, rng.choice(K.HAIR))


def carousel(p, rng, x, y, z=2.6, night=False):
    c = rng.choice(["#F0483A", "#2E9BE8", "#F062A8", "#8A4AD8"])
    p.obj()
    p.tube(x, y, z, 40, 4, "#F2D8A8", tex=lambda f, u, v, col, s: np.where((f > 0) & (v % 4 == 0), s.col(c), col))
    p.tube(x, y, z + 4, 9, 54, "#FFE6A0", tex=lambda f, u, v, col, s: np.where((v % 8 < 2), s.col("#E8A83A"), col))
    n = 8
    t0 = rng.uniform(0, 1)
    for i in range(n):
        a = (i + t0) * TAU / n
        X, Y = x + 28 * math.cos(a), y + 28 * math.sin(a)
        h = 7 + 5 * (i % 2)
        p.obj()
        p.tube(X, Y, z + 4, 0.8, 54, "#FFD24A")
        cc = rng.choice(["#FFFFFF", "#F6C8D8", "#C88A4A", "#8AD0F0", "#FFE6A0"])
        look = {0: 0, 1: 3, 2: 2, 3: 1}[int(((a % TAU) / TAU * 4 + 0.5)) % 4]
        A = K.At(p, X - 8, Y - 8, 16, 16, look, z + 4 + h)
        A.box(2, 5.6, 0, 11, 5, 5, cc)
        A.box(11, 6, 3, 4, 4, 7, cc)
        A.box(12, 6, 8, 6, 4, 4, cc)
        A.box(10.4, 6.8, 4, 2, 2.4, 8, rng.choice(BRIGHT))
        for q in (2.4, 10.6):
            for b in (5.8, 8.6):
                A.box(q, b, -4, 1.8, 1.8, 4, cc)
        A.box(5, 5, 5, 5, 6, 1.4, rng.choice(BRIGHT))
        if rng.random() < 0.75:
            bust(p, rng, X, Y, z + 9.5 + h, look)
    p.obj()
    r, Z = 37, z + 58
    p.tube(x, y, Z, r, 5, c, tex=wedges(p, x, y, 24, "#FFFFFF", c))
    p.tube(x, y, Z + 5, r, 18, c, tex=wedges(p, x, y, 16, c, "#FFF2D8"), r2=3)
    for i in range(24):
        a = i * TAU / 24
        p.ball(x + r * math.cos(a), y + r * math.sin(a), Z + 0.5, 1.7, 1.7, 1.7, ("#FFE04A", "#FFFFFF")[i % 2], shine=True)
    p.tube(x, y, Z + 23, 0.9, 9, "#FFD24A")
    p.ball(x, y, Z + 33, 2.8, 2.8, 2.8, "#FFD24A")
    if night:
        p.lamps.append((x + 20, y + 20, 10, 70))


def tent(p, rng, x, y, z=2.6, r=46):
    c = rng.choice(["#F0483A", "#2E6BE8", "#8A4AD8", "#22A884"])
    p.obj()

    def wall(f, u, v, col, s):
        X, Y, Z = s.at
        k = wedges(p, x, y, 20, c, "#FFF6E8")(f, u, v, col, s)
        a = np.arctan2(Y - y, X - x)
        d = abs(a - TAU / 8)
        return np.where((d < 0.2 * (1 - (Z - z) / 34)) & (Z < z + 32), s.col("#3A1E2E"), k)
    p.tube(x, y, z, r, 26, c, tex=wall)
    p.tube(x, y, z + 26, r + 4, 4, "#FFFFFF", tex=wedges(p, x, y, 40, "#FFC82E", c))
    p.tube(x, y, z + 30, r + 4, 40, c, tex=wedges(p, x, y, 20, c, "#FFF6E8"), r2=5)
    p.tube(x, y, z + 70, 6, 5, "#FFC82E")
    p.tube(x, y, z + 75, 0.9, 16, "#FFFFFF")
    p.box(x, y, z + 84, 12, 0.8, 7, "#FFC82E")


def drop(p, rng, x, y, z=2.6, night=False):
    """A tower with a ring of seats that falls."""
    c = rng.choice(["#F0483A", "#2E9BE8", "#8A4AD8"])
    H = 168
    p.obj()
    p.tube(x, y, z, 30, 4, "#D8D0E0")
    p.box(x - 7, y - 7, z, 14, 14, H, c, lambda f, u, v, col, s: np.where((f > 0) & ((abs((v - int(z)) % 14 - (u - int(np.floor(x if False else 0))) % 14) < 1) | ((v - int(z)) % 14 == 0)), s.col("#FFFFFF"), col))
    p.box(x - 10, y - 10, z + H, 20, 20, 7, "#FFC82E")
    p.ball(x, y, z + H + 11, 4, 4, 4, "#FF4A6A", shine=True)
    h = z + rng.uniform(40, 118)
    p.obj()
    p.box(x - 12, y - 12, h, 24, 24, 9, "#33364A")
    for i in range(3):
        bust(p, rng, x - 10 + 10 * i, y + 18, h - 2, 0, True)
        bust(p, rng, x + 18, y - 10 + 10 * i, h - 2, 1, True)
    p.obj()
    p.box(x - 16, y + 12, h - 4, 32, 13, 3, "#FFC82E")
    p.box(x + 12, y - 16, h - 4, 13, 32, 3, "#FFC82E")


def cups(p, rng, x, y, z=2.6):
    c = rng.choice(["#F6A8C8", "#8AD8E0", "#FFD88A"])
    p.obj()
    p.tube(x, y, z, 50, 4, c, tex=lambda f, u, v, col, s: np.where((f == 0) & ((np.hypot(u + 0.5 - x, v + 0.5 - y) // 6) % 3 == 0), s.col("#FFFFFF"), col))
    for i in range(6):
        a = i * TAU / 6 + 0.4
        X, Y = (x + 33 * math.cos(a), y + 33 * math.sin(a)) if i else (x, y)
        if i == 0:
            X, Y = x + 2, y + 2
        cc = BRIGHT[(i * 3) % 8]
        for q in ((-4, -4), (5, -3)):
            bust(p, rng, X + q[0], Y + q[1], z + 7, rng.randrange(2), rng.random() < 0.5)
        p.obj()
        p.tube(X, Y, z + 4, 9, 11, cc, r2=12.4, tex=lambda f, u, v, col, s, cc=cc: np.where((f > 0) & (v % 6 == 2), s.col("#FFFFFF"), col))
        beam(p, (X + 12, Y - 3, z + 12), (X + 16, Y - 6, z + 9), 1.4, cc)


def bumpers(p, rng, x, y, z=2.6, night=False):
    """Bumper cars on a floor of 112 x 112, its corner at (x, y)."""
    p.obj()
    fl = "#3A3E5A"
    p.box(x, y, z, 112, 112, 3, fl, R_.floor_tex("check", fl, "#4A5074"))
    for a, b, w, d in ((x, y, 112, 4), (x, y, 4, 112), (x, y + 108, 112, 4), (x + 108, y, 4, 112)):
        p.box(a, b, z + 3, w, d, 6, "#F0483A", lambda f, u, v, col, s: np.where((u // 8) % 2 == 0, col, np.where(f == 2, s.col("#D8D0D8"), s.col("#FFFFFF"))))
    D = []
    for _ in range(60):
        if len(D) >= 9:
            break
        a, b = x + rng.uniform(18, 94), y + rng.uniform(18, 94)
        if all(math.dist((a, b), q) > 25 for q in D):
            D.append((a, b))
    for a, b in D:
        c = rng.choice(BRIGHT)
        bust(p, rng, a - 1, b - 1, z + 7, rng.randrange(4), rng.random() < 0.3)
        p.obj()
        p.tube(a, b, z + 3, 11, 3.4, "#22242E")
        p.tube(a, b, z + 6.4, 10, 4.4, c)
        p.box(a - 7, b - 7, z + 6, 1, 1, 26, "#C8CEDC")
        p.ball(a - 6.5, b - 6.5, z + 33, 1.6, 1.6, 1.6, "#FFE04A", shine=True)


def slide(p, rng, x, y, z=2.6):
    """A tower with a slide that winds down round it."""
    c = rng.choice(["#F0483A", "#2E9BE8", "#22A884"])
    p.obj()
    p.tube(x, y, z, 22, 92, c, tex=lambda f, u, v, col, s: np.where((((v - int(z)) + (u // 2) * 0) // 9) % 2 == 0, np.where(f == 2, s.col("#D8D0DC"), s.col("#FFFFFF")), col), r2=13)
    p.tube(x, y, z + 92, 15, 3, "#FFC82E")
    for i in range(6):
        a = i * TAU / 6
        p.box(x + 12 * math.cos(a) - 1, y + 12 * math.sin(a) - 1, z + 95, 2, 2, 14, "#FFFFFF")
    p.tube(x, y, z + 108, 18, 20, "#FFC82E", r2=1, tex=wedges(p, x, y, 12, "#FFC82E", c))
    p.obj()
    n = 260
    for i in range(n):
        t = i / (n - 1)
        a = -0.6 + t * TAU * 2.6
        r = 19 + 12 * t
        q = 88 * (1 - t) + 3
        X, Y = x + r * math.cos(a), y + r * math.sin(a)
        p.tube(X, Y, z + q, 5.4, 2.4, "#FFE04A")
        p.plain.add(p.pid)
    for t in (0.3, 0.62, 0.9):
        a = -0.6 + t * TAU * 2.6
        r = 19 + 12 * t
        if math.cos(a - TAU / 8) > -0.3:
            bust(p, rng, x + r * math.cos(a), y + r * math.sin(a), z + 88 * (1 - t) + 6, rng.randrange(2), True)


def coaster(p, rng, x, y, z=2.2, a_=86, b_=86, night=False):
    """A track on posts, once round a rounded square, up and down, with a train on it."""
    c = rng.choice(["#F0483A", "#2E9BE8", "#8A4AD8", "#FFC82E", "#F062A8"])
    q0 = rng.uniform(0, TAU)
    e = 0.42

    def at(t):
        s, k = math.sin(t), math.cos(t)
        X, Y = a_ * math.copysign(abs(k) ** e, k), b_ * math.copysign(abs(s) ** e, s)
        return x + X, y + Y, z + 88 + 26 * math.sin(2 * t + q0) + 12 * math.sin(5 * t + q0 * 2)
    raw = [at(i * TAU / 2400) for i in range(2401)]
    L = [0.0]
    for i in range(2400):
        L.append(L[-1] + math.dist(raw[i], raw[i + 1]))
    N = int(L[-1] / 1.8)
    P, j = [], 0
    for i in range(N):                                                        # evenly spaced points
        while L[j + 1] < L[-1] * i / N:
            j += 1
        f = (L[-1] * i / N - L[j]) / max(1e-9, L[j + 1] - L[j])
        P.append(tuple(raw[j][k] + (raw[j + 1][k] - raw[j][k]) * f for k in range(3)))
    p.obj()
    G = []
    for i, (X, Y, Z) in enumerate(P):
        x1, y1, _q = P[(i + 1) % N]
        d = math.hypot(x1 - X, y1 - Y) or 1
        G.append((-(y1 - Y) / d, (x1 - X) / d))
    for i in range(0, N, 15):                                                 # posts with braces
        X, Y, Z = P[i]
        nx, ny = G[i]
        for s in (-1, 1):
            p.box(X + nx * 5 * s - 0.8, Y + ny * 5 * s - 0.8, z, 1.6, 1.6, Z - z - 2, "#FFFFFF")
        for h in range(int(z) + 24, int(Z) - 6, 24):
            beam(p, (X - nx * 5, Y - ny * 5, h), (X + nx * 5, Y + ny * 5, h + 8), 0.7, "#E4E4EE")
    for i in range(0, N, 3):
        X, Y, Z = P[i]
        nx, ny = G[i]
        beam(p, (X - nx * 5, Y - ny * 5, Z - 1.6), (X + nx * 5, Y + ny * 5, Z - 1.6), 0.8, "#6A6E88")
    for s in (-1, 1):
        for i, (X, Y, Z) in enumerate(P):
            nx, ny = G[i]
            p.ball(X + nx * 5 * s, Y + ny * 5 * s, Z, 1.5, 1.5, 1.5, c)
            p.plain.add(p.pid)
    # the train goes where we can see it: on the near side
    k0 = max(range(N), key=lambda i: P[i][0] + P[i][1] + rng.uniform(-40, 40))
    cc = rng.choice([q for q in BRIGHT if q != c])
    for k in range(6):
        i = (k0 + 9 * k) % N
        X, Y, Z = P[i]
        x1, y1, _q = P[(i + 4) % N]
        look = (1 if x1 > X else 3) if abs(x1 - X) > abs(y1 - Y) else (0 if y1 > Y else 2)
        for s in (-1, 1):
            nx, ny = G[i]
            bust(p, rng, X + nx * 3.6 * s, Y + ny * 3.6 * s, Z + 4, look, True)
        p.obj()
        p.box(X - 8, Y - 8, Z + 1.4, 16, 16, 7, cc if k else "#FFC82E")
        p.box(X - 8.4, Y - 8.4, Z + 6.6, 16.8, 16.8, 1.6, "#FFFFFF")


def boat(p, rng, x, y, z=0.0, kind=None):
    kind = kind or rng.choice(["sail", "sail", "row"])
    c = rng.choice(BRIGHT)
    p.obj()
    n = 34 if kind == "sail" else 26
    w = 13
    X1 = x + n
    hull = lambda z0, z1, col, g=0.0: p.solid([(0, 1, 0, y + w - g), (0, -1, 0, -y - g), (-1, 0, 0, -x - g), (0.62, 1, 0, 0.62 * X1 + y + w * 0.5 - g), (0.62, -1, 0, 0.62 * X1 - y - w * 0.5 - g), (0, 0, 1, z1), (0, 0, -1, -z0)], (x, y, z0, X1, y + w, z1), col, faces=[1, 1, 2, 1, 2, 0, 0])
    hull(z - 1, z + 7, c)
    hull(z + 5.4, z + 7.4, "#FFFFFF", -0.2)
    hull(z + 7, z + 7.6, "#C88A4A", 1.6)
    bust(p, rng, x + 9, y + w / 2, z + 5, rng.randrange(2))
    if kind == "sail":
        p.obj()
        mx, my = x + 17, y + w / 2
        p.box(mx - 0.8, my - 0.8, z + 6, 1.6, 1.6, 56, "#8A5A34")
        s2 = rng.choice(["#FFFFFF", "#FFF2D8", "#FFD0C0"])
        for i in range(44):                                                   # a sail is a stack of slats
            p.box(mx - 1 - 19 * (1 - i / 44), my - 0.4, z + 14 + i, 19 * (1 - i / 44), 1, 1, c if 12 < i < 19 else s2)
            p.plain.add(p.pid)
        for i in range(34):
            p.box(mx + 1.4, my - 0.4, z + 12 + i, 13 * (1 - i / 34), 1, 1, s2)
            p.plain.add(p.pid)


def towel(p, rng, x, y, z, someone=True):
    c, c2 = rng.choice(BRIGHT), rng.choice(["#FFFFFF", "#FFE6A0"])
    p.obj()
    p.box(x, y, z, 14, 30, 0.8, c, lambda f, u, v, col, s: np.where((f == 0) & (v % 6 < 2), s.col(c2), col))
    if someone:
        o = K.outfit(rng)
        sk = o["skin"]
        p.obj()
        for q in (3, 7.6):
            p.box(x + q, y + 18, z + 0.8, 3.4, 11, 3, sk)
        p.box(x + 2, y + 9, z + 0.8, 10, 10, 4, o["top"] if rng.random() < 0.6 else sk)
        p.box(x + 2, y + 16, z + 0.8, 10, 4, 4.4, rng.choice(BRIGHT))
        p.box(x, y + 9, z + 0.8, 2.4, 9, 2.6, sk)
        p.box(x + 11.6, y + 9, z + 0.8, 2.4, 9, 2.6, sk)
        p.ball(x + 7, y + 5, z + 5, 4.6, 4.6, 4.4, sk)
        p.ball(x + 7, y + 3, z + 5.2, 5, 4, 4.8, o["hair"])
        p.box(x + 3.6, y + 6.6, z + 7.4, 6.8, 1.6, 1.4, "#22242E") if rng.random() < 0.5 else None


def fir(p, rng, x, y, z, h=110, night=True):
    """The great tree, with lights, balls and a star."""
    p.obj()
    p.tube(x, y, z, 6, 12, "#7A4E2E")
    n = 6
    r0 = h * 0.33
    for i in range(n):
        t = i / n
        r = r0 * (1 - 0.86 * t)
        q = z + 9 + (h - 18) * t
        p.tube(x, y, q, r, (h - 18) / n * 1.55, "#2A8A54", tex=K._speck("#2A8A54", 0.2), r2=max(1, r * 0.42))
        p.tube(x, y, q, r + 0.6, 1.6, "#F4F8FF")
        m = max(5, int(r * 0.62))
        for k in range(m):
            a = (k + 0.5 * (i % 2)) * TAU / m
            if math.cos(a - TAU / 8) > -0.35:
                p.ball(x + (r + 0.6) * math.cos(a), y + (r + 0.6) * math.sin(a), q + 2, 2.2, 2.2, 2.2, ("#FF4A4A", "#FFE04A", "#5AC8FF", "#FF7AD0", "#FFFFFF")[(k + i) % 5], shine=(k + i) % 2 == 0)
        for k in range(int(m * 1.6)):
            a = k * TAU / (m * 1.6) + 0.2
            if math.cos(a - TAU / 8) > -0.35:
                rr = r * 0.72
                p.ball(x + rr * math.cos(a), y + rr * math.sin(a), q + (h - 18) / n * 0.78, 1.3, 1.3, 1.3, "#FFF0A0", shine=True)
    top = z + h
    p.obj()
    for q in range(5):
        a = TAU / 4 + q * TAU / 5
        d = (math.cos(a) * 0.707, -math.cos(a) * 0.707, math.sin(a))
        for t in range(12):
            r = 3.6 - 0.24 * t
            p.ball(x + t * d[0], y + t * d[1], top + t * d[2], r, r, r, "#FFE04A", shine=True)
            p.plain.add(p.pid)
    p.ball(x + 1, y + 1, top, 4, 4, 4, "#FFF6B0", shine=True)
    for _ in range(14):
        a = rng.uniform(-0.6, TAU / 4 + 0.6)
        gift(p, rng, x + (r0 + rng.uniform(4, 14)) * math.cos(a), y + (r0 + rng.uniform(4, 14)) * math.sin(a), z)
    p.lamps.append((x + 14, y + 14, 14, 78))


def gift(p, rng, x, y, z):
    c, k = rng.sample(["#E8433A", "#22A05A", "#2E9BE8", "#FFC82E", "#FFFFFF", "#F062A8"], 2)
    w, d, h = rng.choice([7, 9]), rng.choice([7, 9]), rng.choice([6, 8, 10])
    p.obj()
    X, Y = int(x), int(y)
    p.box(X, Y, z, w, d, h, c, lambda f, u, v, col, s: np.where((u - np.where(f == 2, Y, X)) == w // 2, s.col(k), np.where((f == 0) & (v - Y == d // 2), s.col(k), col)))
    p.ball(X + w / 2 - 1.4, Y + d / 2, z + h + 1, 1.6, 1.6, 1.4, k)
    p.ball(X + w / 2 + 1.4, Y + d / 2, z + h + 1, 1.6, 1.6, 1.4, k)


def snowman(p, rng, x, y, z):
    p.obj()
    p.ball(x, y, z + 6, 7.5, 7.5, 7, "#F6FAFF")
    p.ball(x, y, z + 15.5, 5.6, 5.6, 5.4, "#F6FAFF")
    c = rng.choice(["#E8433A", "#2E9BE8", "#22A05A"])
    p.tube(x, y, z + 18.6, 5, 2.4, c)
    p.ball(x, y, z + 24, 4.6, 4.6, 4.6, "#F6FAFF")
    look = rng.randrange(2)
    A = K.At(p, x - 8, y - 8, 16, 16, look, z)
    A.box(12, 7.4, 23.4, 5, 1.4, 1.4, "#FF8A2A")
    for b in (5.6, 9.4):
        A.box(11.6, b, 25.6, 1, 1.2, 1.4, "#1E1420")
    for q in (13, 16):
        A.box(13.2, 7.5, q, 0.8, 1.2, 1.2, "#1E1420")
    p.tube(x, y, z + 27, 6, 1.2, "#22242E")
    p.tube(x, y, z + 28.2, 4, 6, "#22242E")
    p.tube(x, y, z + 28.4, 4.2, 1.6, c)
    for e in (-1, 1):
        a = A.xy(8, 8 + 5 * e)
        b = A.xy(9, 8 + 13 * e)
        beam(p, (a[0], a[1], z + 16), (b[0], b[1], z + 22), 0.7, "#6A4428")


def reindeer(p, x, y, z, look=1, nose="#5A3A2A"):
    p.obj()
    A = K.At(p, x - 8, y - 8, 16, 16, look, z)
    c = "#A8683A"
    for a, b, k in ((-1, 5, -3), (-1, 9, 0), (11, 5, 3), (11, 9, 0)):
        A.box(a + k * 0.6, b, 0, 2, 2, 8, "#6A4428")
    A.box(-2, 4.4, 7, 16, 7, 7, c)
    A.box(-3.6, 6.6, 11, 2, 2.6, 3.4, "#F2E0C0")
    A.box(12, 5.4, 11, 4, 5, 8, c)
    A.box(12, 5, 17, 8, 6, 6, c)
    A.box(20, 6.6, 18, 1.6, 2.6, 2.4, nose, None, nose != "#5A3A2A")
    A.box(4, 4, 8, 3, 8, 6.4, "#E8433A")
    for b in (4.6, 10):
        A.box(13, b, 23, 1.3, 1.3, 7, "#F2D8A0")
        A.box(13, b - 1.6 if b < 8 else b + 1.6, 26, 1.3, 1.3, 5, "#F2D8A0")
        A.box(15, b, 25, 1.3, 1.3, 4, "#F2D8A0")
        A.box(19, b + (0.4 if b < 8 else -0.6), 20.6, 1, 1, 1.4, "#1E1420")


def santa(rng):
    return dict(K.outfit(rng), top="#E8433A", legs="#E8433A", shoe="#22242E", cut="beanie", hat="#E8433A", hair="#FFFFFF", beard=True, glasses=False, print="", dress=False, skin="#F6C194", alien=False)


def sleigh(p, rng, x, y, z):
    """Over the roofs: three pairs of reindeer and the sleigh, going down to the right."""
    p.cast = False
    for i in range(3):
        for e in (-1, 1):
            reindeer(p, x + 42 + 33 * i, y + 10 * e, z + 3 * i + (2 if e > 0 else 0), 1, "#FF3A3A" if i == 2 and e > 0 else "#5A3A2A")
    p.obj()
    beam(p, (x + 14, y + 1, z + 10), (x + 112, y + 1, z + 16), 0.7, "#8A2A2A")
    for q in range(5):                                                        # the sack
        p.ball(x - 13 + rng.uniform(-3, 3), y + rng.uniform(-3, 3), z + 15 + 2 * q, 7, 7, 6, "#A87A4A")
    for q in range(3):
        gift(p, rng, x - 18 + 5 * q, y - 5 + 4 * q, z + 23)
    K.person(p, rng, x + 4, y, 1, "sit", z + 9, santa(rng))
    p.obj()
    for e in (-9, 9):
        beam(p, (x - 20, y + e, z - 3), (x + 18, y + e, z - 3), 1.1, "#FFD24A")
        beam(p, (x + 18, y + e, z - 3), (x + 24, y + e, z + 5), 1.1, "#FFD24A")
    for q in range(46):                                                       # the glitter it leaves behind
        t = rng.random() ** 0.8
        s_ = 1.6 * (1 - t * 0.6)
        p.obj(False)
        p.ball(x - 26 - 130 * t, y + rng.uniform(-10, 10) * (0.5 + t), z + 4 - 16 * t + rng.uniform(-7, 7), s_, s_, s_, rng.choice(["#FFE04A", "#FFFFFF", "#FFD27A"]), shine=True)
    p.lamps.append((x + 40, y, z + 10, 110))
    p.obj()
    p.box(x - 22, y - 10, z, 36, 20, 3, "#B8242A")
    p.box(x - 22, y + 8, z + 3, 34, 2.4, 9, "#E8332E", lambda f, u, v, col, s: np.where((f == 1) & (v == int(z) + 10), s.col("#FFD24A"), col))
    p.box(x - 22, y - 10, z + 3, 34, 2.4, 9, "#E8332E")
    p.box(x + 11, y - 10, z + 3, 2.6, 20, 7, "#E8332E")
    p.cast = True


# ---------------------------------------------------------------- the beach
def pixel_beach(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    dusk = rng.random() < 0.3
    short = ch([330, 370, 410]) if min(W, H) / max(W, H) > 0.6 else ch([310, 350])
    cell, w, h = I._page(W, H, short)
    # y: shops | boardwalk 0..56 | sand 56..208 | sea
    y0 = 118 + rng.randint(-14, 20)
    p = Pix(w, h, w // 2 + y0, h // 2 - y0 // 2, ("#FFA690", 0.5) if dusk else None)
    far = int(w / 2 + h) + 80
    x0, x1 = -far, far + 60
    B = y0
    del B
    th = I.THEMES["summer"]
    t = I.Town(p, rng, "summer", ch([0, 0, 0, 0.08]))
    see = lambda x, y, m=60: -m < x - y + p.ox < w + m and -m < (x + y) / 2 + p.oy < h + m + 70
    # the ground
    p.obj(False)
    sand = "#F6DCA0"
    edge = lambda u: 206 + 7 * np.sin(u * 0.045) + 3 * np.sin(u * 0.11 + 1)

    def shore(f, u, vv, col, s):
        e = edge(u)
        d = vv - e
        deep, mid, near = s.col("#2E9BE0"), s.col("#4ABCEC"), s.col("#8AE0F0")
        r = np.where(d > 110, deep, np.where(d > 104, np.where((u + vv) % 2 == 0, deep, mid), np.where(d > 30, mid, np.where(d > 26, np.where((u + vv) % 2 == 0, mid, near), near))))
        wv = ((vv + np.round(3 * np.sin(u * 0.09 + vv * 0.03)).astype(int)) % 17 < 2) & ((u + vv * 3) % 46 < 26)
        r = np.where((d > 12) & wv, np.where(d > 60, s.col("#7AD4F6"), s.col("#C8F4FA")), r)
        r = np.where((d > 0) & (d <= 4) | (d > 9) & (d <= 11) & ((u // 9) % 3 > 0), s.col("#FFFFFF"), r)
        wet = (d <= 0) & (d > -12)
        spk = (u * 7 + vv * 13 + (u * vv) % 7) % 29
        g = np.where(wet, s.col("#DDB878"), np.where(spk == 0, s.col("#E4C482"), np.where(spk == 9, s.col("#FFF0C4"), col)))
        return np.where(f == 0, np.where(d > 0, r, g), col)
    p.box(x0, 56, -6, x1 - x0, far * 2, 6, sand, shore)
    wood = "#C8935A"
    p.box(x0, 0, -6, x1 - x0, 56, 10, wood, lambda f, u, vv, col, s: np.where((f == 0) & (u % 6 == 0), s.col(shade(wood, -0.2)), np.where((f == 0) & (((u // 6) * 31 + vv) % 60 == 0), s.col(shade(wood, -0.2)), np.where((f == 0) & ((u // 6 * 7) % 5 == 0), s.col(shade(wood, 0.12)), col))))
    Z = 4.0
    # behind: shops, a road, more houses
    front = []
    pave = th[2]
    p.box(x0, -far * 2, -6, x1 - x0, far * 2, 8, pave, lambda f, u, vv, col, s: np.where((f == 0) & ((u % 8 == 0) | (vv % 8 == 0)), s.col(shade(pave, -0.1)), col))
    for k in range(int(far * 2 // 200) + 1):                                    # streets behind the front
        yy = -146 - 200 * k
        p.obj(False)
        kk = p.col("#FFFFFF")
        p.box(x0, yy, 0, x1 - x0, 48, 2.05, th[0], lambda f, u, vv, col, s, yy=yy: np.where((f == 0) & (vv == yy + 23) & (u % 16 < 9), kk, np.where((u * 7 + vv * 13) % 41 == 0, s.col(shade(th[0], -0.1)), col)))
        x = x0 + rng.uniform(0, 30)
        while x < x1:
            if see(x, yy, 80):
                lane = ch([0, 1])
                K.car(p, rng, x, yy + (4 if lane == 0 else 27), 3 if lane == 0 else 1)
            x += v(46, 110)
    for k in range(int(far * 2 // 100) + 1):
        yb = -78 - 200 * (k // 2) - (84 if k % 2 else 0)                      # a row of fronts, and one across the street
        if k % 2:
            yb -= 48
        x = x0 + rng.uniform(-30, 0)
        while x < x1:
            n = ch([56, 60, 64, 76])
            if see(x + 30, yb, 190):
                if rng.random() < 0.84:
                    if len(t.signs) < 3:
                        t.signs += rng.sample(K.SIGNS, len(K.SIGNS))
                    if k == 0:
                        if not front:
                            front += rng.sample(["SURF", "ICE CREAM", "DINER", "ARCADE", "TACOS", "SHAKES", "FISH", "SUNSET", "SWIM", "BIKES", "KITES", "PIZZA", "SODA"], 13)
                        t.house(x, yb, n, 62, ch([1, 2, 2, 3]), 0, front.pop())
                    else:
                        t.house(x, yb, n, 56, ch([2, 3, 3, 4]), 0, t.signs.pop() if rng.random() < 0.5 else None, ch(["flat", "flat", "gable"]))
                else:
                    I._lawn(p, th, x, yb, n, 56)
                    t.tree(x + 14, yb + 20, 3, "palm")
                    t.tree(x + 40, yb + 38, 3, "palm")
            x += n + 6
    # the boardwalk
    for q in range(int(x0 // 16), int(x1 // 16)):
        x = q * 16
        if not see(x, 28):
            continue
        p.obj()
        if (q % 9) not in (3, 4):                                             # a rail, with gaps for the steps
            p.box(x, 53, Z, 2, 2, 12, "#FFFFFF")
            p.box(x, 53.4, Z + 10, 16, 1.2, 2, "#FFFFFF")
            p.box(x, 53.4, Z + 5, 16, 1.2, 1.4, "#FFFFFF")
        elif q % 9 == 3:
            for i in range(2):
                p.box(x, 56 + 6 * i, 0, 32, 6, 3 - 1.4 * i, "#B07C46")
        if q % 9 == 7:
            K.lamp(p, x + 8, 47, Z)
        if q % 9 == 1 and rng.random() < 0.8:
            K.bench(p, x, 36, 0, ch(["#2E9BE8", "#F0483A", "#22A884"]), Z)
        if q % 9 == 5 and rng.random() < 0.7:
            stall(p, rng, x - 6, 24, 0, ch(["ICE", "POP CORN", "HOT DOG", "SODA", "CHURROS", "LEMON"]), Z)
        elif rng.random() < 0.62:
            t.folk(x + 8, v(10, 30), Z, (1, 3, 1, 3, 0))
        if rng.random() < 0.2:
            K.pet(p, rng, x + 8, v(12, 40), rng.randrange(4), ch(["dog", "pigeon", "pigeon"])) if Z < 1 else None
    # the sand: a loose grid of groups
    used = []
    px = ch([-70, -30, 30, 70, 110])                                          # where the pier goes out
    for i in range(int(x0 // 36), int(x1 // 36)):
        for j in range(4):
            x, y = i * 36 + v(-5, 5), 74 + j * 33 + v(-3, 3)
            if not see(x, y) or px - 40 < x < px + 34:
                continue
            r = rng.random()
            used.append((x, y))
            if r < 0.3:
                towel(p, rng, x - 7, y - 15, 0, rng.random() < 0.8)
                if rng.random() < 0.6:
                    K.parasol(p, x + 11, y - 9, 0, ch(BRIGHT), h=34, r=15)
            elif r < 0.44:
                K.lounger(p, rng, x - 10, y - 12, 0, rng.random() < 0.7)
                K.lounger(p, rng, x + 4, y - 12, 0, rng.random() < 0.7)
                K.parasol(p, x + 1, y - 13, 0, ch(BRIGHT), h=36, r=16)
            elif r < 0.68:
                for _ in range(ch([1, 1, 2])):
                    o = K.outfit(rng)
                    o.update(top=ch([o["skin"], ch(BRIGHT)]), legs=ch(BRIGHT), shoe=o["skin"], print="")
                    K.person(p, rng, x + v(-10, 10), y + v(-8, 8), rng.randrange(4), ch(["stand", "walk", "wave", "dance"]), 0, o, ch([None, "ice", "drink", None]))
            elif r < 0.75:                                                    # a sandcastle
                p.obj()
                p.box(x - 7, y - 7, 0, 14, 14, 6, "#E8C07A")
                for a, b in ((-7, -7), (7, -7), (-7, 7), (7, 7)):
                    p.tube(x + a, y + b, 0, 3.6, 10, "#F0CC8A")
                    p.tube(x + a, y + b, 10, 3.6, 5, "#E8B868", r2=0.4)
                p.box(x, y, 6, 0.8, 0.8, 9, "#FFFFFF")
                p.box(x, y, 12, 5, 0.8, 3, ch(BRIGHT))
                p.obj()
                p.tube(x + 14, y + 2, 0, 2.6, 5, ch(BRIGHT), r2=3.2)
            elif r < 0.81:                                                    # boards in the sand
                for k in range(3):
                    c = ch(BRIGHT)
                    p.obj()
                    p.ball(x - 10 + 9 * k, y, 14, 4.4, 1.6, 17, c, tex=lambda f, u, vv, col, s, a=int(x - 10 + 9 * k): np.where(u == a, s.col("#FFFFFF"), col))
            elif r < 0.85:
                p.obj()
                p.ball(x, y, 4, 4.2, 4.2, 4.2, "#FFFFFF", tex=wedges(p, x, y, 6, ch(BRIGHT), "#FFFFFF"))
    # a lifeguard's tower
    for x in (px + ch([90, 110, -130]), px + ch([260, 300, -300])):
        if see(x, 170):
            y = 160
            p.obj()
            for a in (0, 18):
                for b in (0, 18):
                    p.box(x + a, y + b, 0, 2, 2, 24, "#FFFFFF")
            for i in range(6):
                p.box(x + 5, y + 22 + 2 * (6 - i), 0, 10, 2, 4 * i + 2, "#F2E8D8")
            p.box(x - 3, y - 3, 24, 26, 26, 2, "#FFFFFF")
            K.person(p, rng, x + 10, y + 12, 0, "stand", 26, dict(K.outfit(rng), top="#F0483A", legs="#F0483A"))
            p.obj()
            p.box(x - 1, y - 1, 26, 2, 22, 16, "#F0483A")
            p.box(x - 1, y - 1, 26, 22, 2, 16, "#F0483A")
            for a, b in ((-1, 19), (19, -1), (19, 19), (-1, -1)):
                p.box(x + a, y + b, 26, 2, 2, 42, "#FFFFFF")
            p.box(x - 4, y - 4, 68, 28, 28, 3, "#F0483A", lambda f, u, vv, col, s: np.where((f == 0) & ((u // 5) % 2 == 0), s.col("#FFFFFF"), col))
    # the pier
    end = 356
    p.obj()
    for y in range(80, end, 34):
        for a in (px - 21, px + 20):
            p.tube(a, y, -4, 2.2, 14, "#7A5230")
    p.box(px - 24, 56, 8, 48, end - 56, 3, wood, lambda f, u, vv, col, s: np.where((f == 0) & (vv % 6 == 0), s.col(shade(wood, -0.2)), col))
    p.box(px - 52, end, 8, 104, 92, 3, wood, lambda f, u, vv, col, s: np.where((f == 0) & (vv % 6 == 0), s.col(shade(wood, -0.2)), col))
    for a, b in ((-48, 20), (-48, 86), (48, 20), (48, 86), (0, 86)):
        p.tube(px + a, end + b, -4, 2.4, 13, "#7A5230")
    for y in range(66, end, 14):
        for a in (px - 23, px + 21.6):
            p.box(a, y, 11, 1.6, 1.6, 10, "#FFFFFF")
            p.box(a, y, 19, 1.6, 14, 1.6, "#FFFFFF")
    for y in range(90, end - 10, 62):
        K.lamp(p, px + 18, y, 11)
    for y in range(76, end, 22):
        if rng.random() < 0.8:
            t.folk(px + v(-12, 8), y, 11, (0, 2))
    if rng.random() < 0.7:
        wheel(p, rng, px, end + 42, 11, 56, None, dusk)
    else:
        carousel(p, rng, px, end + 46, 11, dusk)
    for a in (-42, 42):
        t.folk(px + a, end + 80, 11, (0, 1), ("stand", "wave"))
    # in the water
    Q = []
    for _ in range(int(260 * w * h / 200000)):
        x, y = v(x0, x1), v(226, far * 2 * 0.62)
        d = y - 206
        k = "swim" if d < 60 else ch(["boat", "boat", "swim", "surf"])
        r = {"swim": 26, "boat": 62, "surf": 34}[k]
        if not see(x, y, 10) or px - 70 < x < px + 70 and y < end + 120 or any(math.dist((x, y), q[:2]) < max(r, q[2]) for q in Q):
            continue
        Q.append((x, y, r))
        p.cast = False
        if k == "boat":
            boat(p, rng, x, y, 0)
        elif k == "surf":
            c = ch(BRIGHT)
            p.obj()
            p.ball(x, y, 0.6, 15, 4.4, 1.7, c, tones=(0.2, -0.5))
            o = K.outfit(rng)
            o.update(top="#33364A", legs="#33364A", print="", shoe=o["skin"], dress=False)
            K.person(p, rng, x, y, 1, "dance", 2, o)
        else:
            o = K.outfit(rng)
            o["top"], o["print"], o["suit"] = o["skin"], "", ch([None, ch(BRIGHT)])
            R_._bust(p, rng, x, y, 0, o, rng.randrange(2))
            if rng.random() < 0.55:
                p.obj()
                R_._ring(p, x, y, 1.4, 9, 3.2, ch(BRIGHT))
        p.cast = True
    p.finish()
    doc = I._doc(W, H, "#4ABCEC")
    p.draw(doc, "Art", cell)
    title = f"Isometric Pixel Art Beach Boardwalk {'At Sunset ' if dusk else ''}With Pier, Ferris Wheel, Shops, Swimmers And Tiny People, Summer 8 Bit Seaside Scene, Retro Game Style"
    return doc, _out("pixel_beach", "Isometric Pixel Beach Boardwalk", title, ["Pixel Art Beach Boardwalk", "8 Bit Seaside Pier", "Retro Summer Game Scene"], "A boardwalk, sand and sea in pixels.", ["isometric", "pixel art", "8 bit", "beach", "summer", "boardwalk", "pier", "ocean", "vacation", "retro game"], [sand, "#4ABCEC", wood], "#4ABCEC")


# ---------------------------------------------------------------- the park
def pixel_park(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    night = rng.random() < 0.35
    th = I.THEMES["night" if night else "summer"]
    short = ch([370, 420, 470]) if min(W, H) / max(W, H) > 0.6 else ch([330, 370])
    cell, w, h = I._page(W, H, short)
    p = Pix(w, h, w // 2 + rng.randint(-50, 50), h // 2 + 30 + rng.randint(-30, 30), ("#7C76D6", 0.72) if night else None)
    t = I.Town(p, rng, "summer", ch([0, 0, 0.06]))
    L = 176                                                                   # a lawn of 128 and a path of 48
    path = ch(["#F2D8B0", "#E8C8D0", "#D8D0E8"])
    far = int((w + h) * 0.9) // L + 1
    s0 = -far * L
    p.obj(False)

    def pave(f, u, vv, col, s):
        a = ((u // 8) + (vv // 8)) % 2 == 0
        return np.where((f == 0) & a, s.col(shade(path, -0.09)), col)
    p.box(s0, s0, -6, -2 * s0, -2 * s0, 8.2, path, pave)
    B = []
    for i in range(-far, far):
        for j in range(-far, far):
            x, y = i * L + 24, j * L + 24
            if -150 < x - y + p.ox < w + 150 and -100 < (x + y) / 2 + 64 + p.oy < h + 210:
                B.append((i, j))
    mid = lambda b: abs((b[0] - b[1]) * L + p.ox - w / 2) / w + abs((b[0] + b[1] + 1) * L / 2 + p.oy - h / 2) / h
    kinds = ["wheel", "carousel", "tent", "drop", "cups", "bumpers", "slide", "garden", "stalls"]
    rng.shuffle(kinds)
    kinds.remove("carousel")
    kinds.insert(rng.randrange(3), "carousel")
    done = {}
    order = sorted(B, key=mid)
    for i, j in order:
        near = {done.get((i + a, j + b)) for a in (-1, 0, 1) for b in (-1, 0, 1)}
        k = next((q for q in kinds if q not in near), kinds[0])
        kinds.remove(k)
        kinds.append(k)
        done[(i, j)] = k
        x, y = i * L + 24, j * L + 24
        I._lawn(p, th, x, y, 128, 128)
        cx, cy = x + 64, y + 64
        p.obj()
        for q in range(16):                                                   # a low hedge with a way in
            if q not in (7, 8):
                p.box(x + 8 * q, y + 122, 3, 8, 5, 6, "#3FA04A", K._speck("#3FA04A", 0.2))
                p.box(x + 122, y + 8 * q, 3, 5, 8, 6, "#3FA04A", K._speck("#3FA04A", 0.2))
        if k == "wheel":
            wheel(p, rng, cx, cy, 3, 60, None, night, ch(["x", "y"]))
        elif k == "carousel":
            carousel(p, rng, cx, cy, 3, night)
        elif k == "tent":
            tent(p, rng, cx - 2, cy - 2, 3)
        elif k == "drop":
            drop(p, rng, cx, cy, 3, night)
        elif k == "cups":
            cups(p, rng, cx, cy, 3)
        elif k == "bumpers":
            bumpers(p, rng, x + 6, y + 6, 3, night)
        elif k == "slide":
            slide(p, rng, cx - 6, cy - 6, 3)
        elif k == "garden":
            K.fountain(p, cx, cy, 3, 26)
            for a, b in ((18, 18), (108, 16), (16, 104), (60, 12), (12, 60)):
                t.tree(x + a, y + b, 3)
            for q in range(8):
                K.bush(p, rng, cx + 42 * math.cos(q * TAU / 8), cy + 42 * math.sin(q * TAU / 8), 3)
        else:
            N_, C_ = rng.sample(["PIZZA", "TOYS", "FISH", "RINGS", "DUCKS", "WAFFLE", "PRIZES", "CANDY", "BALLS", "MASKS"], 4), rng.sample(BRIGHT, 4)
            for q in range(2):
                stall(p, rng, x + 12 + 54 * q, y + 14, 0, N_[q], 3, C_[q], night=night)
                stall(p, rng, x + 12 + 54 * q, y + 72, 0, N_[2 + q], 3, C_[2 + q], night=night)
            for q in range(5):
                t.folk(x + 18 + 22 * q, y + v(46, 54), 3, (2, 2, 0, 1))
        if k in ("wheel", "tent", "drop", "slide"):
            for a, b in ((14, 14), (110, 12), (12, 110)):
                t.tree(x + a, y + b, 3, ch(["round", "blossom", "palm"]), 0.85)
            for q in range(5):                                                # a line of people waiting
                if rng.random() < 0.85:
                    t.folk(x + 64 + v(-3, 3), y + 150 - 9 * q if False else y + 116 - 1.5 * q, 3, (2,), ("stand",)) if q < 1 else None
        if k != "bumpers" and k != "stalls":
            for _ in range(4):
                a, b = ch([(v(100, 114), v(30, 114)), (v(20, 114), v(104, 114))])
                t.folk(x + a, y + b, 3)
        # the paths on its two near sides
        for q in range(11):
            a = x + 16 * q - 8
            b = y + 16 * q - 8
            for X, Y, lk in ((a, y + 128 + v(12, 38), (1, 3)), (x + 128 + v(12, 38), b, (0, 2))):
                if rng.random() < 0.4:
                    t.folk(X, Y, 2.2, lk)
        for q in (24, 104):
            K.lamp(p, x + q, y + 133, 2.2)
            K.lamp(p, x + 133, y + q, 2.2)
            if night:
                p.lamps += [(x + q, y + 133, 6, 48), (x + 133, y + q, 6, 48)]
        K.bench(p, x + 50, y + 130, 0, ch(BRIGHT), 2.2)
        K.bin_(p, x + 88, y + 134, 2.2)
        if rng.random() < 0.55:                                               # somebody with a great bunch of balloons
            X, Y = x + 152, y + 152
            K.person(p, rng, X, Y, 1, "wave", 2.2)
            p.obj()
            for q in range(13):
                a, r = q * 2.4, 2.9 * math.sqrt(q + 0.5)
                bx, by, bz = X + r * math.cos(a), Y + 6 + r * math.sin(a), 58 + 3 * (q % 3) - 0.6 * r
                p.box(bx, by, 32, 0.7, 0.7, bz - 34, "#FFFFFF")
                p.ball(bx, by, bz, 5, 5, 6, BRIGHT[q % 8])
    p.cast = False
    i, j = order[0]
    coaster(p, rng, i * L + 88, j * L + 88, 2.2, 88, 88, night)
    p.cast = True
    p.finish()
    doc = I._doc(W, H, path)
    p.draw(doc, "Art", cell)
    title = f"Isometric Pixel Art Amusement Park {'At Night ' if night else ''}With Roller Coaster, Ferris Wheel, Carousel, Circus Tent And Tiny People, Fun 8 Bit Theme Park Map, Retro Game"
    return doc, _out("pixel_park", "Isometric Pixel Amusement Park", title, ["Pixel Art Theme Park", "8 Bit Roller Coaster Park", "Retro Game Carnival"], "Rides, stalls and crowds in pixels.", ["isometric", "pixel art", "8 bit", "amusement park", "theme park", "roller coaster", "ferris wheel", "carnival", "fair", "retro game"], [path, "#F0483A", "#2E9BE8"], path)


# ---------------------------------------------------------------- under the ground
def train(p, rng, x, y, z, n, c, open_=False, line="A"):
    """A train of n cars along x, 40 wide; each car is 120 long. Open: without its roof, so that we see who rides."""
    for i in range(n):
        X = x + 124 * i
        p.obj()
        p.box(X + 4, y + 3, z - 8, 112, 34, 6, "#22242E")
        if i:
            p.box(X - 4, y + 12, z, 6, 16, 24, "#33364A")
        white = "#E8ECF4"
        H = 40
        last = i == n - 1

        def side(f, u, vv, col, s, X=X, last=last):
            a, b = u - int(X), vv - int(z)
            door = ((a >= 20) & (a < 36)) | ((a >= 52) & (a < 68)) | ((a >= 84) & (a < 100))
            win = ~door & (a > 4) & (a < 116) & (b >= 17) & (b <= 31) & (a % 16 != 4)
            r = np.where((b >= 9) & (b <= 13), s.col(c), np.where(b == 8, s.col(shade(c, -0.3)), col))
            r = np.where(win, np.where((a + b) % 13 < 3, s.col("#FFFFFF", True), s.col("#FFF0B8", True)), r)
            da = np.where(a < 40, a - 20, np.where(a < 72, a - 52, a - 84))
            r = np.where(door, np.where((da == 0) | (da == 15) | (da == 7) | (da == 8), s.col("#8A92A8"), np.where((b >= 14) & (b <= 32) & (da % 7 > 1), s.col("#FFF0B8", True), s.col("#C8D0E0"))), r)
            e = vv - int(z)                                                   # its face: a windscreen, lights, the colour of the line
            g = u - int(y)
            F_ = np.where((e >= 16) & (e <= 32) & (g >= 4) & (g <= 35) & (abs(g - 19.5) > 1), np.where((g + e) % 15 < 3, s.col("#8AB8E0"), s.col("#2A3450")), np.where((e >= 9) & (e <= 13), s.col(shade(c, -0.1)), np.where((e >= 4) & (e <= 6) & ((abs(g - 7) < 3) | (abs(g - 32) < 3)), s.col("#FFF6C0", True), col)))
            r = np.where((f == 2) & (b < H - 2 + 999), F_, r) if last else r
            return np.where((f == 1) & (b < H - 2) | (f == 2), r, col)
        if not open_:
            p.box(X, y, z, 120, 40, H, white, side)
            p.box(X + 2, y + 2, z + H, 116, 36, 3, "#C0C8D8")
            for q in (20, 74):
                p.box(X + q, y + 11, z + H + 3, 26, 18, 4, "#A8B0C4", lambda f, u, vv, col, s: np.where((f == 0) & (u % 4 == 0), s.col("#6A7288"), col))
            for q in range(7):                                                # heads behind the glass
                a = 8 + 16.4 * q
                if rng.random() < 0.7:
                    k1, k2 = p.col(rng.choice(K.HAIR)), p.col(rng.choice(K.SKIN))
                    p.box(X + a, y + 40, z + 18, 7, 0.3, 9, "#FFF0B8", lambda f, u, vv, col, s, k1=k1, k2=k2: np.where(vv > int(z) + 23, k1, k2))
        else:
            p.box(X, y, z, 120, 40, 2, "#B8BED0", R_.floor_tex("tile", "#B8BED0", "#A8AEC4"))
            p.box(X, y, z + 2, 120, 2.4, H - 4, white, lambda f, u, vv, col, s, X=X: np.where((f == 1) & ((u - int(X)) % 24 > 4) & (vv - z > 15) & (vv - z < 30), s.col("#2A2E48"), np.where((f == 1) & (vv - z > 31) & (vv - z < 36), s.col(c), col)))
            p.box(X, y + 3, z + 2, 2.4, 34, H - 4, white)
            p.box(X, y + 2.4, z + 2, 120, 9, 7, c)
            for q in range(6):
                if rng.random() < 0.85:
                    K.person(p, rng, X + 12 + 19 * q, y + 8, 0, "sit", z + 9, None, ch_(rng, [None, "phone", "bag", None]))
            for q in (28, 60, 92):
                p.obj(False)
                p.box(X + q, y + 23, z + 2, 2, 2, 34, "#FFD24A")
                if rng.random() < 0.8:
                    K.person(p, rng, X + q + 9, y + 25, rng.randrange(4), "stand", z + 2, None, ch_(rng, ["phone", None, "bag", "drink"]))
            p.obj()
            p.box(X, y + 38, z + 2, 120, 2, 8, white, lambda f, u, vv, col, s: np.where((f == 1) & (vv - z > 4) & (vv - z < 8), s.col(c), col))
            p.box(X + 118, y + 2, z + 2, 2, 36, 10, white)


def ch_(rng, L):
    return rng.choice(L)


def pixel_subway(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    short = ch([330, 370, 410]) if min(W, H) / max(W, H) > 0.6 else ch([310, 350])
    cell, w, h = I._page(W, H, short)
    p = Pix(w, h, w // 2 + rng.randint(-40, 40), h // 2 + 10 + rng.randint(-30, 30))
    al = ch([0, 0, 0, 0.08])
    fl, fl2 = ch([("#D8D4C8", "#B8B4A8"), ("#C8D4D8", "#A0B4BC"), ("#E0D0B8", "#C8A888"), ("#C8C4D8", "#A49EC0")])
    cols = rng.sample(["#E8433A", "#2E6BE8", "#22A05A", "#F58A2A", "#8A4AD8", "#FFC82E"], 4)
    far = int(w / 2 + h) + 100
    PLAT, PIT = 112, 100                                                      # an island platform, then two tracks
    per = PLAT + PIT
    see = lambda x, y, m=50: -m < x - y + p.ox < w + m and -m < (x + y) / 2 + p.oy < h + m + 60
    p.obj(False)
    p.box(-far, -far * 2, -30, 2 * far, 4 * far, 14, "#4A4656", lambda f, u, vv, col, s: np.where((u * 7 + vv * 13 + (u * vv) % 11) % 9 == 0, s.col("#3A3646"), np.where((u * 5 + vv * 11) % 13 == 0, s.col("#5E5A6C"), col)))
    NAMES = ["CENTRAL", "MARKET ST", "RIVER", "OLD TOWN", "HARBOR", "PARK", "UNION", "GRAND"]
    name = ch(NAMES)
    n0 = -far * 2 // per - 1
    y_mid = ch([-56, 0, 30, 60])
    for k in range(n0, -n0 + 1):
        y = k * per - 56 + y_mid
        if y + per < -far or y > far:
            continue
        # tracks
        for t in (0, 1):
            ty = y + PLAT + 5 + 48 * t
            if not any(see(x, ty) for x in range(-far, far, 60)):
                continue
            p.obj()
            for q in range(int(-far // 9), int(far // 9)):
                if see(q * 9, ty + 20, 20):
                    p.box(q * 9, ty + 6, -16, 4, 30, 1.6, "#6A4A38")
                    p.plain.add(p.pid)
            for r in (12, 28):
                p.box(-far, ty + r, -14.4, 2 * far, 1.8, 2.6, "#B8C0D0")
            if t == 1:                                                        # pillars between the two tracks
                pass
        for t, chance in ((0, 0.62), (1, 0.8)):
            ty = y + PLAT + 5 + 48 * t
            if rng.random() < chance:
                n = ch([2, 3, 4])
                c = cols[(k * 2 + t) % 4]
                X = v(-0.45, 0.1) * far
                X = max(-far, min(far - 124 * n, X)) if rng.random() < 0.5 else -int(n * 62) + v(-60, 60) + (ty)
                train(p, rng, X, ty, -6, n, c, rng.random() < 0.55)
        # the platform
        p.obj()

        def top(f, u, vv, col, s, y=y):
            b = vv - int(y)
            r = np.where((u % 8 == 0) | (vv % 8 == 0), s.col(shade(fl, -0.1)), np.where((u // 8 * 5 + vv // 8 * 3) % 7 == 0, s.col(fl2), col))
            ed = (b < 3) | (b > PLAT - 4)
            ye = ((b >= 4) & (b < 9)) | ((b > PLAT - 10) & (b <= PLAT - 5))
            r = np.where(ye, np.where((u % 3 == 1) & (vv % 3 == 1), s.col("#D8A01E"), s.col("#FFD23A")), np.where(ed, s.col("#F4F2EC"), r))
            wall = (f == 1)
            return np.where(f == 0, r, np.where(wall, np.where((vv % 5 == 0) | ((u + 5 * (vv // 5 % 2)) % 10 == 0), s.col("#8A8E9E"), s.col("#C8CCD8")), col))
        p.box(-far, y, -16, 2 * far, PLAT, 16, fl, top)
        x = int(-far // 96) * 96 + (48 if k % 2 else 0)
        z = 0.0
        while x < far:
            if see(x, y + 56, 90):
                c = cols[k % 4]
                p.obj()                                                       # a tiled pillar with the name of the station
                H_ = 58
                p.box(x - 7, y + 49, 0, 14, 14, H_, "#F2F2EC", lambda f, u, vv, col, s: np.where((f > 0) & ((vv % 5 == 0) | (u % 5 == 0)), s.col("#C8CCD8"), np.where((f > 0) & (vv < 8), s.col(c), col)))
                p.box(x - 9, y + 47, H_ - 3, 18, 18, 4, shade(c, -0.1))
                kind = rng.random()
                X = x + 26
                if kind < 0.4:
                    K.bench(p, X - 4, y + 60, 0, ch(["#C8843A", c]), z)
                    for q in range(ch([1, 2])):
                        K.person(p, rng, X + 3 + 13 * q, y + 66, 0, "sit", z + 9, K.outfit(rng, rng.random() < al), ch([None, "phone", "drink"]))
                    K.bench(p, X - 4, y + 38, 2, ch(["#C8843A", c]), z)
                elif kind < 0.55:
                    R_.vending(p, rng, X, y + 48, 0)
                    K.bin_(p, X + 26, y + 58, z)
                elif kind < 0.7:                                              # somebody plays for coins
                    o = K.outfit(rng, rng.random() < 0.3)
                    K.person(p, rng, X + 6, y + 62, 0, "stand", z, o, "phone")
                    p.obj()
                    p.ball(X + 5, y + 71, 13, 5, 2.2, 5.4, "#C86A2A")
                    p.ball(X + 11, y + 71, 16, 3.6, 2.2, 3.8, "#C86A2A")
                    beam(p, (X + 12, y + 72, 17), (X + 22, y + 72, 25), 1.0, "#6A3A22")
                    p.obj()
                    p.box(X - 2, y + 80, 0, 18, 8, 3, "#33222E")
                    p.box(X - 1, y + 81, 3, 16, 6, 0.4, "#B8323A", lambda f, u, vv, col, s: np.where((f == 0) & ((u * 5 + vv * 3) % 11 == 0), s.col("#FFD23A"), col))
                elif kind < 0.86:                                             # a map on a stand
                    p.obj()
                    M = ["wwwwwwwwwwwwwwwwwwwwwwww", "wrrrrrwwwwwwwwwwwwggwwww", "wwwwwwrrwwwwwwwwggwwwwww", "wwbbwwwwrrwwwwggwwwwwwww", "wwwwbbbbbbkkbbbbbbbbbwww", "wwwwwwwwwggrrwwwwwwwwwww", "wwwwwwggwwwwwrrrwwwwwwww", "wyyyyyyyyyyyyyyykkyyyyww", "wwwggwwwwwwwwwwwwwrrwwww", "wggwwwwwwwwwwwwwwwwwrrww", "wwwwwwwwwwwwwwwwwwwwwwww"]
                    A = K.At(p, X - 6, y + 52, 4, 28, 0, z)
                    A.box(0, 0, 0, 4, 2, 38, "#33364A")
                    A.box(0, 26, 0, 4, 2, 38, "#33364A")
                    A.box(0, 0, 14, 4, 28, 24, "#33364A")
                    A.show(4, 2, 17, 24, 11, M, {"w": "#FFFFFF", "r": "#E8433A", "g": "#22A05A", "b": "#2E6BE8", "y": "#FFC82E", "k": "#22242E", "base": "#FFFFFF"}, "", 0.5)
                    A.show(4, 2, 30, 24, 6, ["cccccccccccccccccccccccc"] * 6, {"c": c, "base": c}, "", 0.5)
                else:                                                         # stairs up and out
                    p.obj()
                    for q in range(14):
                        p.box(X + 4 * q, y + 44, 0, 4.4, 24, 4 * (q + 1), "#D8D8E0", lambda f, u, vv, col, s: np.where((f == 0) & (u % 4 == 0), s.col("#FFD23A"), col))
                    for e in (43, 67):
                        beam(p, (X, y + e, 16), (X + 56, y + e, 72), 1.1, "#E8433A")
                        for q in range(0, 15, 3):
                            p.box(X + 4 * q, y + e - 0.6, 4 * q, 1.2, 1.2, 16, "#C8CEDC")
                    K.person(p, rng, X + 22, y + 52, 1, "walk", 24)
                    K.person(p, rng, X + 38, y + 60, 3, "walk", 40)
                    x += 0
                if rng.random() < 0.5 and kind < 0.86:                        # a sign that hangs over the platform
                    tx = ch([name, "EXIT", "WAY OUT", "TRAINS", "UPTOWN", "DOWNTOWN", name])
                    ww = width(tx) + 16
                    p.obj()
                    p.cast = False
                    sx = int(x + 10)
                    for q in (4, ww - 5):
                        p.box(sx + q, y + 57, 62, 1.2, 1.2, 24, "#6A7088")
                    cells = {(i + 13, j + 4) for i, j in text_cells(tx)}
                    rows = letters(cells, ww, 13)
                    ring = {(i, j) for i in range(2, 11) for j in range(2, 11) if (i - 6) ** 2 + (j - 6) ** 2 < 17}
                    rows = ["".join("o" if (i, 12 - r_) in ring else q_ for i, q_ in enumerate(row)) for r_, row in enumerate(rows)]
                    from .pix import picture
                    pal_ = {"#": "#FFFFFF", ".": "#22243A", "o": c, "base": "#22243A"}
                    p.box(sx, y + 56, 50, ww, 3, 13, "#22243A", picture(p, 1, sx, 50, rows, pal_, "#"))
                    p.cast = True
                for _ in range(ch([2, 3, 3, 4])):                             # people waiting on both edges
                    e = rng.random() < 0.5
                    b = v(12, 34) if e else v(76, 100)
                    a = x + v(-44, 44)
                    o = K.outfit(rng, rng.random() < al)
                    K.person(p, rng, a, y + b, ch([2, 2, 1, 3]) if e else ch([0, 0, 1, 3]), ch(["stand", "stand", "walk"]), z, o, ch([None, "phone", "phone", "bag", "drink"]))
                if rng.random() < 0.18:
                    K.pet(p, rng, x + v(-30, 30), y + ch([24, 90]), rng.randrange(4), ch(["pigeon", "dog", "cat"]))
            x += 96
    p.finish()
    doc = I._doc(W, H, "#4A4656")
    p.draw(doc, "Art", cell)
    title = "Isometric Pixel Art Subway Station With Trains, Platforms, Commuters, Signs And Musicians, Busy 8 Bit Underground Metro Scene, Retro Video Game Style"
    return doc, _out("pixel_subway", "Isometric Pixel Subway Station", title, ["Pixel Art Metro Station", "8 Bit Subway Scene", "Retro Game Train Platform"], "Trains and commuters under the ground, in pixels.", ["isometric", "pixel art", "8 bit", "subway", "metro", "train", "station", "commute", "city", "retro game"], [fl, cols[0], cols[1]], "#4A4656")


# ---------------------------------------------------------------- Christmas
class Xmas(I.Town):
    def __init__(s, p, rng, name):
        super().__init__(p, rng, name, 0.0)
        s.night = name == "xmas"
        s.snow = True

    def folk(s, x, y, z=2.2, looks=(0, 1, 2, 3), poses=("walk", "walk", "stand", "wave")):
        rng = s.rng
        if rng.random() < I.THIN:
            return
        o = santa(rng) if rng.random() < 0.07 else K.outfit(rng)
        if o["top"] != "#E8433A" or not o["beard"]:
            if rng.random() < 0.16:
                o.update(cut="beanie", hat="#E8433A")
            else:
                o["cut"] = rng.choice(["beanie", "beanie", "long", "bob", "cap"])
        K.person(s.p, rng, x, y, rng.choice(looks), rng.choice(poses), z, o, rng.choice([None, None, "bag", "drink", None]))
        if rng.random() < 0.12:
            gift(s.p, rng, x + 6, y + 6, z)

    def house(s, x, y, w, d, floors, look, shop=None, roof="flat"):
        """A house, then lights along its eaves and a wreath."""
        super().house(x, y, w, d, floors, look, shop, roof)
        p = s.p
        z = 2 + 44 * floors + (0 if roof == "flat" else -3)
        o = 2 if roof == "flat" else 5
        p.obj()
        C = ("#FF4A4A", "#5AF07A", "#FFE04A", "#5AC8FF", "#FF7AD0")
        for i in range(int((w + 2 * o) // 6) + 1):
            q = -1.6 * math.sin(math.pi * ((i % 4) / 4))
            p.ball(x - o + 6 * i, y + d + o, z + q, 1.5, 1.5, 1.6, C[i % 5], shine=True)
        for i in range(int((d + 2 * o) // 6) + 1):
            q = -1.6 * math.sin(math.pi * ((i % 4) / 4))
            p.ball(x + w + o, y - o + 6 * i, z + q, 1.5, 1.5, 1.6, C[(i + 2) % 5], shine=True)
        if floors > 1:
            X, Y = (x + w / 2, y + d + 1.4) if s.rng.random() < 0.5 else (x + w + 1.4, y + d / 2)
            fx = X > x + w
            for i in range(14):
                a = i * TAU / 14
                p.ball(X + (0 if fx else 5 * math.cos(a)), Y + (5 * math.cos(a) if fx else 0), 2 + 44 * (floors - 1) + 37 + 5 * math.sin(a), 1.9, 1.9, 1.9, "#2E9C5A" if i % 4 else "#E8433A")
                p.plain.add(p.pid)
            p.ball(X + 0.6, Y + 0.6, 2 + 44 * (floors - 1) + 31.6, 2.4, 2.4, 1.8, "#E8433A")

    def green(s, x, y):
        """The square with the great tree."""
        p, rng = s.p, s.rng
        c = "#E8EEFA"
        p.obj(False)
        p.box(x, y, 0, 128, 128, 2.8, c, lambda f, u, v, col, s_: np.where((f == 0) & ((u // 8 + v // 8) % 2 == 0), s_.col("#D4DEF2"), col))
        fir(p, rng, x + 56, y + 56, 2.8, rng.choice([120, 136]), s.night)
        for q, (a, b) in enumerate(((104, 30), (108, 70), (30, 108), (72, 110), (104, 106))):
            if q % 2:
                snowman(p, rng, x + a, y + b, 2.8)
            else:
                s.folk(x + a, y + b, 2.8, (2, 3, 0, 1), ("wave", "stand"))
        for _ in range(7):
            a = rng.uniform(-0.5, TAU / 4 + 0.5)
            s.folk(x + 56 + 66 * math.cos(a), y + 56 + 66 * math.sin(a), 2.8, (2, 3), ("stand", "wave"))

    def market(s, x, y):
        p, rng = s.p, s.rng
        p.obj(False)
        p.box(x, y, 0, 128, 128, 2.8, "#E8EEFA", lambda f, u, v, col, s_: np.where((f == 0) & ((u % 10 == 0) | (v % 10 == 0)), s_.col("#CCD8EE"), col))
        T_ = rng.sample(["COCOA", "TOYS", "NUTS", "CANDLES", "SWEETS", "GIFTS", "PIES", "HATS", "COOKIES"], 6)
        for i in range(2):
            stall(p, rng, x + 10 + 60 * i, y + 6, 0, T_[i], 2.8, rng.choice(["#E8433A", "#22A05A"]), "#FFFFFF", True, s.night)
            stall(p, rng, x + 10 + 60 * i, y + 72, 0, T_[2 + i], 2.8, rng.choice(["#E8433A", "#22A05A"]), "#FFFFFF", True, s.night)
        for i in range(6):
            s.folk(x + 14 + 20 * i, y + 46 + rng.uniform(-3, 6), 2.8, (2, 2, 0, 1))
            s.folk(x + 14 + 20 * i, y + 112 + rng.uniform(-3, 6), 2.8, (2, 2, 0, 1))
        p.obj()                                                               # lights on a line over the way
        for q in range(27):
            a = q / 26
            p.ball(x + 4 + 120 * a, y + 58, 52 - 9 * math.sin(math.pi * ((a * 2) % 1)), 1.6, 1.6, 1.8, ("#FFE04A", "#FF6A5A", "#7AF09A", "#7AC8FF")[q % 4], shine=True)
        for a in (4, 64, 124):
            p.box(x + a - 0.8, y + 57.4, 2.8, 1.6, 1.6, 50, "#8A5A34")

    def rink(s, x, y):
        p, rng = s.p, s.rng
        s.p.obj(False)
        p.box(x, y, 0, 128, 128, 2.8, "#F2F6FF")
        p.obj()
        p.box(x + 5, y + 5, 2.8, 118, 118, 1, "#B8E8F8", lambda f, u, v, col, s_: np.where((f == 0) & (abs(np.sin(u * 0.05 + 1.3) * 26 + v - int(y) - 60) < 1) | (f == 0) & (abs(np.cos(v * 0.06) * 22 + u - int(x) - 70) < 1) | (f == 0) & ((u + v) % 37 == 0) & ((u - v) % 60 < 22), s_.col("#FFFFFF"), np.where((f == 0) & ((u - v) % 64 < 14), s_.col("#CCF0FC"), col)))
        for i in range(14):
            a, b = x + rng.uniform(16, 110), y + rng.uniform(16, 110)
            if all(math.dist((a, b), q) > 17 for q in s.spots[-13:]):
                s.spots.append((a, b))
                s.folk(a, b, 3.8, (0, 1, 2, 3), ("dance", "walk", "walk", "wave"))
        p.obj()
        for q in range(15):
            for a, b in ((x + 4 + 8 * q, y + 122), (x + 122, y + 4 + 8 * q), (x + 4 + 8 * q, y + 4), (x + 4, y + 4 + 8 * q)):
                p.box(a, b, 2.8, 2, 2, 9, "#E8433A" if q % 2 else "#FFFFFF")
        for a, b, w, d in ((x + 4, y + 122.4, 118, 1.4), (x + 122.4, y + 4, 1.4, 118), (x + 4, y + 4, 118, 1.4), (x + 4, y + 4, 1.4, 118)):
            p.box(a, b, 9.4, w, d, 2, "#FFFFFF")

    def edge(s, x, y):
        super().edge(x, y)
        for q in range(4):                                                    # canes and small snowmen between the lamps
            a = x + 14 + 38 * q + s.rng.uniform(-4, 4)
            if s.rng.random() < 0.4:
                s.cane(a, y + 156)
            if s.rng.random() < 0.4:
                s.cane(x + 156, y + 14 + 38 * q)

    def cane(s, x, y):
        p = s.p
        p.obj()
        for i in range(16):
            p.ball(x, y, 3 + 1.5 * i, 1.7, 1.7, 1.2, "#F0322E" if (i // 2) % 2 else "#FFFFFF")
            p.plain.add(p.pid)
        for i in range(9):
            a = math.pi * i / 8
            p.ball(x + 4 - 4 * math.cos(a), y, 26 + 4.4 * math.sin(a), 1.7, 1.7, 1.4, "#F0322E" if (i // 2) % 2 else "#FFFFFF")
            p.plain.add(p.pid)


def pixel_xmas(rng, W, H, pal=None):
    ch = rng.choice
    name = ch(["xmas", "xmas", "snow"])
    I._CLASS[0] = Xmas
    try:
        doc, p, done = I._town(rng, W, H, name, 0.0, 0, over=lambda q, w, h: _sky(q, rng, w, h))
    finally:
        I._CLASS[0] = None
    title = f"Isometric Pixel Art Christmas Town {'At Night ' if name == 'xmas' else ''}With Tree, Market, Ice Rink, Santa Sleigh, Snow And Tiny People, Cozy 8 Bit Winter Village, Retro Game Holiday"
    return doc, _out("pixel_xmas", "Isometric Pixel Christmas Town", title, ["Pixel Art Christmas Town", "8 Bit Winter Village", "Retro Game Holiday Market"], "The town at Christmas, in pixels.", ["isometric", "pixel art", "8 bit", "christmas", "winter", "snow", "santa", "holiday", "market", "village", "retro game"], ["#E8433A", "#2A8A54", "#E4ECFA"], I.THEMES[name][0])


def _sky(p, rng, w, h):
    """What is over the roofs: the sleigh, high up."""
    z = 215
    a, b = w * rng.uniform(0.22, 0.5), h * rng.uniform(0.1, 0.22)
    sx, sy = a - p.ox, b - p.oy + z
    sleigh(p, rng, sy + sx / 2, sy - sx / 2, z)


STYLES = {"pixel_beach": "Pixel art beach boardwalk (isometric)", "pixel_park": "Pixel art amusement park (isometric)", "pixel_subway": "Pixel art subway station (isometric)", "pixel_xmas": "Pixel art Christmas town (isometric)"}
GENERATORS = {"pixel_beach": pixel_beach, "pixel_park": pixel_park, "pixel_subway": pixel_subway, "pixel_xmas": pixel_xmas}
