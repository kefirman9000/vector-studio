"""Things for isometric pixel scenes: people, pets, furniture, plants, cars, buildings. All are built of solids (see pix), so each can
stand anywhere and look any of four ways: 0 down to the left, 1 down to the right, 2 up to the right, 3 up to the left."""
import math

import numpy as np

from .pix import letters, mixc, picture, shade, text_cells, width

SKIN = ["#FFD9B8", "#F6C194", "#E0A070", "#C07E50", "#96593A", "#6E3F2A"]
HAIR = ["#2A1A1E", "#4E2E1E", "#8A5226", "#E0A83A", "#F6E08A", "#D8542A", "#8A8E9A", "#3AC0D8", "#F06AB0", "#7A4AE0", "#6AD05A"]
CLOTH = ["#E8433A", "#F58A2A", "#FFC82E", "#5CC24A", "#22A884", "#2E9BE8", "#3E5AD8", "#8A4AD8", "#F062A8", "#FFFFFF", "#33364A", "#A8643A"]
LEAF = ["#3FAE49", "#58B83A", "#2E9C5A", "#7CC23A"]


class At:
    """A thing's own frame: a runs forward from its back, b along its width. D deep, S wide, its corner at (x, y)."""

    def __init__(s, p, x, y, D, S, look=0, z=0.0):
        s.p, s.x, s.y, s.D, s.S, s.look, s.z = p, x, y, D, S, look, z

    def xy(s, a, b, da=0.0, db=0.0):
        if s.look == 0:
            return s.x + b, s.y + a, db, da
        if s.look == 1:
            return s.x + a, s.y + b, da, db
        if s.look == 2:
            return s.x + b, s.y + s.D - a - da, db, da
        return s.x + s.D - a - da, s.y + b, da, db

    def box(s, a, b, z, da, db, h, c, tex=None, shine=False):
        x, y, w, d = s.xy(a, b, da, db)
        s.p.box(x, y, s.z + z, w, d, h, c, tex, shine)

    def ball(s, a, b, z, ra, rb, rz, c, **k):
        x, y, _w, _d = s.xy(a, b)
        s.p.ball(x, y, s.z + z, *((rb, ra) if s.look in (0, 2) else (ra, rb)), rz, c, **k)

    def tube(s, a, b, z, r, h, c, **k):
        x, y, _w, _d = s.xy(a, b)
        s.p.tube(x, y, s.z + z, r, h, c, **k)

    @property
    def front(s):
        """The face number of the front, or None where it looks away."""
        return {0: 1, 1: 2}.get(s.look)

    def show(s, a, b, z, w, h, rows, pal, shine=(), thick=1.0, side=False):
        """A thin plate on the front with a picture on it: b, z its lower corner as seen from in front."""
        if s.front is None:
            return
        f = s.front
        x, y, dx, dy = s.xy(a, b, thick, w)
        u0 = x if f == 1 else y + dy - 1
        s.p.box(x, y, s.z + z, dx, dy, h, pal.get("base", "#8890A0"), picture(s.p, f, u0, s.z + z, rows, pal, shine))


# ---------------------------------------------------------------- people
def outfit(rng, alien=False):
    ch = rng.choice
    o = dict(skin=ch(SKIN), hair=ch(HAIR[:7] if rng.random() < 0.72 else HAIR), top=ch(CLOTH), legs=ch(["#33364A", "#2E56A8", "#5A4636", "#7A7E8E", "#E8E2D2", "#8A2E3E", "#22604E"]), shoe=ch(["#F2F2F2", "#2A2630", "#D83A3A", "#6A4428"]), cut=ch(["short", "short", "long", "bob", "bun", "spike", "afro", "cap", "beanie", "tail", "mohawk", "bald"]), hat=ch(CLOTH), print=ch(["", "", "band", "band", "zip", "dot", "bib"]), dress=rng.random() < 0.16, glasses=rng.random() < 0.14, beard=False, alien=alien)
    if o["cut"] in ("short", "bald", "beanie", "cap") and rng.random() < 0.22:
        o["beard"] = True
    if o["legs"] == o["top"]:
        o["legs"] = "#33364A"
    if alien:
        o.update(skin=ch(["#7EDB3A", "#7EDB3A", "#5CCB5A", "#A6E83A"]), cut="none", beard=False, glasses=False, egg=(rng.uniform(6.1, 7.5), rng.uniform(6.5, 8.6), rng.uniform(3.6, 5.2)))
    return o


def hop(x, y, fast=False):
    """In a video everybody bounces a little, each at a time of their own, as people in old games do."""
    from . import anim
    if anim.t() is None:
        return 0.0
    a = (int(x) * 0.137 + int(y) * 0.291) % 1.0
    return 1.0 + (1.0 if fast else 0.0) if anim.wave(anim.per_loop(0.75 if fast else 1.1), a) > 0.1 else 0.0


def flicker(x, y, z):
    """In a video a few windows go dark or light up for a while."""
    from . import anim
    t = anim.t()
    if t is None:
        return False
    q = (int(x) * 73 + int(y) * 179 + int(z) * 283) % 997
    return q % 5 == 0 and ((t + q / 997.0) % 1.0) < 0.4


def person(p, rng, x, y, look=0, pose="stand", z=0.0, o=None, hold=None):
    """Someone about 33 pixels tall, standing with the feet round (x, y). pose: stand, walk, sit, wave, dance, lie. Sitting: z is the seat."""
    o = o or outfit(rng)
    p.obj()
    if pose != "sit":
        z += hop(x, y, pose == "dance")
    A = At(p, x - 8, y - 8, 16, 16, look, z)
    sk, top, legs = o["skin"], o["top"], o["legs"]
    B = 0.0
    if pose == "sit":
        for b in (3.6, 8.4):
            A.box(6, b, 0, 8.5, 4, 4, legs)
            A.box(11, b, -8, 3.5, 4, 8, legs)
            A.box(11, b, -10, 5, 4, 2.5, o["shoe"])
        B = -8.0
    else:
        st = {"walk": (3.2, -3.2), "dance": (1.5, -1.0)}.get(pose, (0, 0))
        if rng.random() < 0.5:
            st = st[::-1]
        for b, k in ((3.6, st[0]), (8.4, st[1])):
            lift = 2.0 if pose == "dance" and k > 0 else 0.0
            A.box(5.6 + k, b, 2 + lift, 4.4, 4, 9 - lift, sk if o["dress"] else legs)
            A.box(5.2 + k, b, lift, 6.4, 4, 2.6, o["shoe"])
        if o["dress"]:
            A.box(4.6, 2.4, 6, 6.6, 11.2, 6, top)
    pr = o["print"]
    f = A.front
    c2 = "#FFFFFF" if top != "#FFFFFF" else "#E8433A"

    def shirt(fa, u, v, col, s):
        if pr == "band":
            return np.where((fa > 0) & (v % 4 == int(z + 17 + B) % 4), s.col(c2), col)
        if f is None or not pr:
            return col
        m0 = (x if f == 1 else y)
        q = u - int(math.floor(m0))
        if pr == "zip":
            return np.where((fa == f) & (q == 0), s.col(c2), col)
        if pr == "dot":
            return np.where((fa == f) & (abs(q) <= 1) & (abs(v - int(z + 16 + B)) <= 1), s.col(c2), col)
        return np.where((fa == f) & (abs(q) <= 2) & (v < z + 19 + B), s.col(o["legs"]), col)
    A.box(5, 3, 10.5 + B, 5.6, 10, 11, top, shirt)
    up = {"wave": (0, 1), "dance": (1, 1)}.get(pose, (0, 0))
    for i, b in enumerate((0.4, 13.0)):                                       # arms
        if up[i] and o["alien"]:                                              # a wide head: the arm goes out before it goes up
            q = b - 3.6 if i == 0 else b + 3.6
            A.box(6, min(b, q), 17 + B, 3.4, 6.4, 3, top)
            A.box(6, q, 19 + B, 3.4, 2.8, 5, o["skin"])
            A.box(5.6, q - 0.4, 24 + B, 4, 3.6, 3, o["skin"])
        elif up[i]:
            A.box(6, b, 19 + B, 3.4, 2.8, 3, top)
            A.box(6, b, 22 + B, 3.4, 2.8, 7, sk)
        elif pose in ("sit",) or (hold and i == 1):
            A.box(6, b, 15 + B, 3.6, 2.8, 5.6, top)
            A.box(6.4, b, 12.6 + B, 7.4, 2.8, 3, sk)
        else:
            k = 2.4 * (1 if i else -1) if pose == "walk" else 0
            A.box(6 + k * 0.5, b, 14 + B, 3.6, 2.8, 6.8, top)
            A.box(6 + k, b, 10 + B, 3.4, 2.8, 4.2, sk)
    if hold:
        _hold(A, hold, B, rng)
    _head(p, A, o, 21.5 + B, rng)
    p.heads.append((p.oid, x - y + p.ox, (x + y) / 2 - (z + B + 28) + p.oy))
    return o


def _hold(A, what, B, rng):
    z = 13 + B
    if what == "phone":
        A.box(13.4, 12.6, z + 2, 1.4, 3, 5, "#22242E", None)
    elif what == "drink":
        A.tube(14, 14.4, z + 2.4, 1.8, 5, rng.choice(["#FF6A5A", "#FFD23A", "#6AE0F0"]))
    elif what == "balloon":
        A.box(13.6, 14, z + 2, 0.8, 0.8, 26, "#FFFFFF")
        A.ball(14, 14.4, z + 33, 5.5, 5.5, 6.5, rng.choice(["#F0483A", "#2E9BE8", "#FFC82E", "#F062A8"]))
    elif what == "bag":
        A.box(6, 12.8, 3, 5, 3.4, 8, rng.choice(["#F0D8A0", "#F062A8", "#5CC2E0"]))
    elif what == "ice":
        A.tube(14, 14.4, z + 2, 0.6, 5, "#D8984A", r2=1.8)
        A.ball(14, 14.4, z + 8, 2.4, 2.4, 2.4, rng.choice(["#FFB0D0", "#FFF2D0", "#8AE0C0"]))


def _head(p, A, o, z, rng):
    """A blocky head with soft corners, hair over it and a small face."""
    sk = o["skin"]
    al = o["alien"]
    x, y, _w, _d = A.xy(8, 8)
    r, q, h = (6.6, 10.0, 12.5) if al else (5.8, 8.6, 11.4)
    z += A.z

    def block(r, q, z0, z1, c, tex=None, back=None):
        X, Y = x, y
        if back is not None:                                                  # only the part behind: b.p <= back
            bx, by = {0: (0, 1), 1: (1, 0), 2: (0, -1), 3: (-1, 0)}[A.look]
            more, tone = [(bx, by, 0, bx * X + by * Y + back)], [1 if by > 0 else 2]
        else:
            more, tone = [], []
        p.solid(more + [(1, 0, 0, X + r), (-1, 0, 0, r - X), (0, 1, 0, Y + r), (0, -1, 0, r - Y), (1, 1, 0, X + Y + q), (-1, -1, 0, q - X - Y), (1, -1, 0, X - Y + q), (-1, 1, 0, q - X + Y), (0, 0, 1, z1), (0, 0, -1, -z0), (1, 0, 1, X + r + z1 - 2), (0, 1, 1, Y + r + z1 - 2)], (X - r, Y - r, z0, X + r, Y + r, z1), c, tex, faces=tone + [2, 2, 1, 1, 1, 1, 2, 1, 0, 0, 0, 0])
        p.plain.add(p.pid)
    f = A.front

    def face(fa, u, v, col, s):
        if f is None:
            return col
        X, Y, Z = s.at                                                        # the face is turned a little towards us: placed by where it shows
        d = np.floor(X - Y - (x - y)).astype(int)
        d = (d + 3) if f == 1 else (-d + 2)
        w = np.floor(Z - z).astype(int)
        dark = s.col("#1E1420")
        on = fa > 0
        if o["beard"]:
            col = np.where(on & (w <= 3) & ~((w == 3) & (abs(d) <= 1)), s.col(o["hair"]), col)
        col = np.where(on & ((d == -2) | (d == 2)) & (w >= 4) & (w <= 6), dark, col)
        if o["glasses"]:
            col = np.where(on & (w >= 4) & (w <= 7) & (abs(d) <= 4) & ((w == 4) | (w == 7) | (abs(d) == 4) | (d == 0) & (w == 6)), s.col("#3A2A5A"), col)
        else:
            col = np.where(on & (abs(d) == 4) & (w == 3), s.col(mixc(sk, "#FF5A5A", 0.4)), col)
        return np.where(on & (w == 2) & (abs(d) <= 1), s.col(shade(sk, -0.45)), col)
    if al:                                                                    # an egg on its point, with great dark eyes
        def look(fa, u, v, col, s):
            if f is None:
                return col
            X, Y, Z = s.at
            d = np.floor(X - Y - (x - y)).astype(int)
            d = (d + 2) if f == 1 else (-d + 1)
            fr = (Y - y) if f == 1 else (X - x)
            e = np.where(d >= 0, d, -d - 1)
            w = np.floor(Z - z).astype(int)
            on = fr > -1
            m_ = w == 2
            w = w - 2                                                         # the eyes a little over the middle
            col = np.where(on & (e >= 1) & (e <= 4) & (w >= 4 + e // 2) & (w <= 7 + e // 2), s.col("#17101E"), col)
            col = np.where(on & (e == 3) & (w == 8), s.col("#FFFFFF"), col)
            return np.where(on & m_ & (e <= 0), s.col(shade(sk, -0.5)), col)
        a_, b_, c_ = o.get("egg", (6.9, 7.2, 4.2))                            # how wide, how tall, how broad the chin
        p.ball(x, y, z + 1.2 + b_, a_, a_, b_, sk, tex=look, tones=(0.55, -0.25))
        p.ball(x, y, z + 4.2, c_, c_, 5, sk, tex=look, tones=(0.55, -0.25))
        h = 14.5
    else:
        block(r, q, z, z + h, sk, face)
    cut, hc = o["cut"], o["hair"]
    ax, ay = {0: (0, -1), 1: (-1, 0), 2: (0, 1), 3: (1, 0)}[A.look]           # towards the back of the head
    R, Q = r + 0.55, q + 0.8
    if cut in ("short", "long", "bob", "bun", "spike", "tail", "mohawk"):
        if cut == "mohawk":
            A.box(3, 7, z - A.z + h - 0.5, 10, 2.4, 5, hc)
        else:
            low = {"short": 5, "spike": 6, "bun": 5, "tail": 5, "bob": 0, "long": -6}[cut]
            block(R, Q, z + low, z + h, hc, back=-0.5 if low > 3 else 1.0)
            block(R, Q, z + h - 2.4, z + h + 0.6, hc)
            block(R - 1.2, Q - 1.8, z + h, z + h + 2.2, hc)
            if cut == "bun":
                p.ball(x + ax * 2, y + ay * 2, z + h + 3, 3.2, 3.2, 3, hc)
            elif cut == "tail":
                p.ball(x + ax * 7.5, y + ay * 7.5, z + h - 5, 2.6, 2.6, 5, hc)
            elif cut == "spike":
                for i in range(4):
                    A.tube(4 + 2.6 * i, 5.5 + 5 * (i % 2), z - A.z + h + 1, 2.2, 3.6, hc, r2=0.4)
    elif cut == "afro":
        p.ball(x + ax * 1.5, y + ay * 1.5, z + h - 0.5, 8.2, 8.2, 7.4, hc)
        block(R, Q, z + 3, z + h, hc, back=-0.5)
    elif cut == "topper":                                                     # a tall hat with a band and a buckle
        hat = o["hat"]
        block(R, Q, z + 4, z + h - 1, hc, back=-0.5)
        p.tube(x, y, z + h - 2.4, 9.2, 1.6, hat)
        p.tube(x, y, z + h - 0.8, 6.2, 3, "#22242E")
        p.tube(x, y, z + h + 2.2, 6.2, 7, hat, r2=6.8)
        if f:
            A.box(13.4, 6, z - A.z + h - 0.6, 1.6, 4, 3, "#FFC82E")
    elif cut in ("cap", "beanie"):
        block(R, Q, z + h - 3.4, z + h + (2.4 if cut == "cap" else 3.4), o["hat"])
        if cut == "cap":
            A.box(13.4, 3.6, z - A.z + h - 3.4, 4.2, 8.8, 1.4, shade(o["hat"], -0.15))
        else:
            block(R + 0.5, Q + 0.6, z + h - 3.6, z + h - 1.4, shade(o["hat"], 0.35))
            p.ball(x, y, z + h + 4.6, 2, 2, 2, "#FFFFFF")
        if not al and cut == "cap":
            block(R - 0.2, Q - 0.3, z + 4, z + h - 3, hc, back=-1.5)


def pet(p, rng, x, y, look=0, kind=None):
    ch = rng.choice
    kind = kind or ch(["dog", "dog", "cat", "pigeon", "pigeon", "duck"])
    p.obj()
    A = At(p, x - 8, y - 8, 16, 16, look)
    if kind in ("dog", "cat"):
        c = ch(["#C8843A", "#F2E8D8", "#4A3A3A", "#E8A85A"] if kind == "dog" else ["#F0943A", "#8A8E9A", "#2E2A36", "#F6EFE0"])
        for a, b in ((3, 5.5), (3, 8.5), (10, 5.5), (10, 8.5)):
            A.box(a, b, 0, 2, 2, 4, c)
        A.box(2.5, 5, 3.5, 10, 6, 5, c)
        A.box(10.5, 4.6, 7, 6, 6.8, 6, c)
        for b in (4.6, 9.4):
            A.box(11.5, b, 13, 2, 2, 2.4 if kind == "dog" else 3, shade(c, -0.3))
        A.box(16, 6.4, 7.4, 2 if kind == "dog" else 0.8, 3.2, 2.6, shade(c, 0.4))
        A.box(1, 7, 7, 1.8, 1.8, 5, c)
        A.box(16.6, 5.4, 10, 0.4, 1.2, 1.2, "#1E1420")
        A.box(16.6, 9.4, 10, 0.4, 1.2, 1.2, "#1E1420")
    elif kind == "cow":
        spot = lambda f, u, v, col, s: np.where((np.sin(u * 0.7 + 1) * np.sin(v * 0.9 + 0.5) + 0.3 * np.sin(u * 1.9) > 0.32), s.col("#2A2630"), col)
        for a, b in ((0, 4), (0, 9.5), (13, 4), (13, 9.5)):
            A.box(a, b, 0, 3, 3, 7, "#FFFFFF")
        A.box(-1, 3, 6.5, 18, 10, 9, "#FFFFFF", spot)
        A.box(15, 4.4, 11, 7, 7.4, 7.5, "#FFFFFF", spot)
        A.box(21.5, 4.8, 11, 2.4, 6.6, 3.6, "#FFB0B8")
        for b in (3, 11.4):
            A.box(16, b, 17, 2, 1.6, 2.6, "#E8D8A8")
    else:
        c = "#8A92A8" if kind == "pigeon" else "#FFE04A"
        A.ball(7.5, 8, 3.4, 4, 2.8, 2.8, c)
        A.ball(10.5, 8, 7, 2.1, 2.1, 2.1, "#5A6AA0" if kind == "pigeon" else c)
        A.box(12.2, 7.4, 6.2, 2, 1.4, 1.2, "#FF9A2E")


# ---------------------------------------------------------------- green things
def _speck(c, k=0.18, n=5):
    a, b = shade(c, k), shade(c, -k)

    def tex(f, u, v, col, s):
        q = (u * 7 + v * 13 + (u * v) % 5) % 17
        return np.where((q == 0) & (f != 2), s.col(a), np.where((q == 9) & (f != 0), s.col(b), col))
    return tex


def tree(p, rng, x, y, z=0, kind=None, snow=False, k=1.0):
    ch = rng.choice
    kind = kind or ch(["round", "round", "round", "pine", "blossom"])
    p.obj()
    if kind == "pine":
        c = ch(["#2E8C5A", "#23785A", "#3E9C4A"])
        p.tube(x, y, z, 2.4, 7, "#7A4E2E")
        for i in range(4):
            r = (13 - 2.7 * i) * k
            p.tube(x, y, z + 6 + 9 * i * k, r, 13 * k, "#EAF4FF" if snow and i % 2 else c, tex=_speck(c), r2=max(0.5, r * 0.22))
        return
    if kind == "palm":
        for i in range(6):
            p.tube(x + i * 0.5, y, z + 6.5 * i, 2.4 - 0.12 * i, 7, "#C09050" if i % 2 else "#A87A40")
        for i in range(7):
            a = i * math.tau / 7 + 0.3
            for q in range(1, 11):
                r = 1.75 * q
                p.ball(x + 3 + r * math.cos(a), y + r * math.sin(a), z + 41 + 3.5 * math.sin(q * 0.36) - 0.085 * q * q, 2.9 - 0.15 * q, 2.9 - 0.15 * q, 1.7, "#4CBB4F" if i % 2 else "#2FA05A")
        p.ball(x + 3, y + 2, z + 37, 2.4, 2.4, 2.4, "#8A5226")
        return
    c = ch(["#FF9AC4", "#FFB8D8"]) if kind == "blossom" else "#E8F2FF" if snow else ch(LEAF)
    if kind == "autumn":
        c = ch(["#F08A2A", "#E8542E", "#F6B82E"])
    p.tube(x, y, z, 2.6, 16 * k, "#8A5A34")
    for dx, dy, dz, r in ((-5, 2, 19, 8), (5, -3, 20, 8.5), (3, 5, 18, 7.5), (0, 0, 28, 9.5)):
        p.ball(x + dx * k, y + dy * k, z + dz * k, r * k, r * k, r * 0.92 * k, c, tex=_speck(c))


def bush(p, rng, x, y, z=0, flowers=True, c=None):
    c = c or rng.choice(LEAF)
    p.obj()
    k = p.col(rng.choice(["#FF5A7A", "#FFFFFF", "#FFD23A", "#C88AFF"]))
    tex = (lambda f, u, v, col, s: np.where((u * 5 + v * 11) % 23 == 0, k, col)) if flowers else _speck(c)
    p.ball(x, y, z + 4, 6, 6, 5.6, c, tex=tex)
    p.ball(x + 4, y - 3, z + 3, 4.6, 4.6, 4.4, c, tex=tex)


def hedge(p, x, y, w, d, z=0, h=9, c="#3FA04A"):
    p.obj()
    p.box(x, y, z, w, d, h, c, _speck(c, 0.22))


def plant(p, rng, x, y, z=0, pot=None, big=False):
    p.obj()
    pot = pot or rng.choice(["#E8743A", "#FFFFFF", "#2E9BE8", "#FFC82E", "#F062A8"])
    p.tube(x, y, z, 3.6, 7, pot, r2=4.8)
    c = rng.choice(LEAF)
    if big:
        for i in range(7):
            a = i * 0.9
            p.ball(x + 4.6 * math.cos(a), y + 4.6 * math.sin(a), z + 13 + 3 * (i % 3), 3.2, 3.2, 6, c if i % 2 else shade(c, 0.15))
        p.ball(x, y, z + 21, 3.4, 3.4, 7, c)
    else:
        p.ball(x, y, z + 11, 5, 5, 5, c, tex=_speck(c))


# ---------------------------------------------------------------- the street
WHEEL = [" ### ", "#ooo#", "#ogo#", "#ooo#", " ### "]


def car(p, rng, x, y, look=0, kind=None, c=None):
    """A car in a space 2 tiles long and 1 wide, its corner at (x, y)."""
    ch = rng.choice
    kind = kind or ch(["car", "car", "car", "taxi", "van", "mini", "pickup"])
    c = c or ch(["#E8433A", "#2E9BE8", "#FFFFFF", "#5CC24A", "#F58A2A", "#F062A8", "#33364A", "#8AE0D0", "#8A4AD8"])
    if kind == "taxi":
        c = "#FFC81E"
    L = {"van": 38, "bus": 66, "mini": 26, "ice": 40, "pickup": 38}.get(kind, 34)
    W = {"bus": 19, "van": 17, "ice": 18}.get(kind, 16)
    p.obj()
    A = At(p, x, y, L, W, look)
    glass, dark = "#8ED8F0", "#22242E"
    tyre = {"#": "#1E1C26", "o": "#4A4C58", "g": "#D8DCE4"}
    long_face = 2 if look in (0, 2) else 1                                    # the side of the car we see

    def paint(fa, u, v, col, s):
        w = v - 0
        if long_face == 1:
            q = u - int(x)
        else:
            q = int(y) + L - 1 - u
        for k in (5, L - 11):                                                 # wheels
            for j, row in enumerate(WHEEL):
                for i, t in enumerate(row):
                    if t in tyre:
                        col = np.where((fa == long_face) & (q == k + i) & (w == 5 - j), s.col(tyre[t]), col)
        if kind == "taxi":
            col = np.where((fa == long_face) & (w == 7) & (q % 4 < 2), s.col(dark), col)
        f = A.front
        if f:
            e = (u - int(x)) if f == 1 else int(y) + W - 1 - u
            on = fa == f
            col = np.where(on & (w >= 5) & (w <= 7) & ((e <= 3) | (e >= W - 4)), s.col("#FFF6C0", True), col)
            col = np.where(on & (w == 5) & (e > 4) & (e < W - 5), s.col(dark), col)
        else:                                                                 # driving away: its tail lights
            f = 1 if look == 2 else 2
            e = (u - int(x)) if f == 1 else int(y) + W - 1 - u
            on = fa == f
            col = np.where(on & (w >= 5) & (w <= 7) & ((e <= 2) | (e >= W - 3)), s.col("#FF3A3A", True), col)
            col = np.where(on & (w >= 4) & (w <= 5) & (abs(e - W // 2) <= 2), s.col("#F2F2E8"), col)
        return col

    def back(fa, u, v, col, s):
        return paint(fa, u, v, col, s)
    A.box(0, 0, 1, L, W, 1.2, dark)
    if kind in ("van", "bus", "ice"):
        H = {"van": 17, "bus": 26, "ice": 20}[kind]

        def win(fa, u, v, col, s):
            col = paint(fa, u, v, col, s)
            q = (u - int(x)) if long_face == 1 else int(y) + L - 1 - u
            zz = v
            f = A.front
            lo, hi = (H - 8, H - 1)
            if kind == "bus":
                col = np.where((fa == long_face) & (zz >= lo - 3) & (zz <= hi) & (q % 9 > 1) & (q > 3) & (q < L - 3), s.col(glass if not s.night else "#FFE89A", bool(s.night)), col)
                col = np.where((fa > 0) & (zz == 10), s.col("#FFFFFF"), col)
            elif kind == "van":
                d = q if look in (2, 3) else L - 1 - q
                col = np.where((fa == long_face) & (zz >= lo) & (zz <= hi - 1) & (d >= 3) & (d <= 11), s.col(glass), col)
            else:
                d = q if look in (2, 3) else L - 1 - q
                col = np.where((fa == long_face) & (zz >= lo - 1) & (zz <= hi - 1) & (d >= 3) & (d <= 9), s.col(glass), col)
                col = np.where((fa == long_face) & (zz >= 10) & (zz <= hi - 2) & (d >= 14) & (d <= 33), s.col("#3A2A4A"), col)
                col = np.where((fa == long_face) & (zz >= hi - 3) & (zz <= hi) & (d >= 13) & (d <= 34), np.where(q % 4 < 2, s.col("#FFFFFF"), s.col("#F0483A")), col)
            if f:
                e = (u - int(x)) if f == 1 else int(y) + W - 1 - u
                col = np.where((fa == f) & (zz >= lo - 1) & (zz <= hi) & (e >= 2) & (e <= W - 3), s.col(glass), col)
                col = np.where((fa == f) & (zz >= lo - 1) & (zz <= hi) & (e - zz + 20) % 40 == 5, s.col("#FFFFFF"), col) if False else col
            return col
        A.box(0, 0, 2.2, L, W, H, c, win)
        if kind == "ice":
            A.tube(L * 0.45, W / 2, H + 2, 1.6, 9, "#E0A050", r2=4)
            A.ball(L * 0.45, W / 2, H + 13, 4.6, 4.6, 4.6, "#FF9AC4")
        if kind == "bus":
            A.box(8, 4, H + 2, 14, 10, 3, shade(c, -0.1))
        return
    A.box(0, 0, 2.2, L, W, 7.4, c, paint)
    a0, a1 = {"mini": (3, 20), "pickup": (15, 29)}.get(kind, (6, 25))
    z0, z1 = 9.6, 16.5
    # the cabin narrows to its roof
    X0, Y0, w, d = A.xy(a0, 1, a1 - a0, W - 2)
    X1, Y1 = X0 + w, Y0 + d
    kx, ky = (0.18, 0.62) if look in (0, 2) else (0.62, 0.18)

    def cab(fa, u, v, col, s):
        zz = v
        q = u - np.where(fa == 1, X0, Y0)
        n = np.where(fa == 1, w, d)
        g = (fa > 0) & (zz >= 10) & (zz <= 14) & (q >= 2) & (q < n - 2)
        mid = (fa == long_face) & (abs(q - n / 2) < 1)
        col = np.where(g & ~mid, s.col(glass), col)
        return np.where(g & ~mid & ((q + zz) % 11 < 2), s.col("#E6FAFF"), col)
    p.solid([(1, 0, kx, X1 + kx * z0), (-1, 0, kx, -X0 + kx * z0), (0, 1, ky, Y1 + ky * z0), (0, -1, ky, -Y0 + ky * z0), (0, 0, 1, z1), (0, 0, -1, -z0)], (X0, Y0, z0, X1, Y1, z1), c, cab, faces=[2, 2, 1, 1, 0, 0])
    if kind == "taxi":
        A.box((a0 + a1) / 2 - 2, W / 2 - 4, z1, 3, 8, 3, "#FFFFFF")
    if kind == "pickup":
        A.box(1.5, 1.6, 9.7, 12, W - 3.2, 0.2, "#3A3C48")
        for i in range(3):
            A.box(2 + 3.8 * i, 3 + (i % 2) * 4, 9.7, 4, 5, 4, ch(["#D8984A", "#5CC24A", "#F0483A"]))


def lamp(p, x, y, z=0, look=1, on=False):
    p.obj()
    p.tube(x, y, z, 2.6, 3, "#3A3E50")
    p.tube(x, y, z + 3, 1.1, 38, "#4A4E62")
    p.box(x - 3, y - 3, z + 40, 6, 6, 1.6, "#3A3E50")
    p.box(x - 2, y - 2, z + 41.6, 4, 4, 5, "#FFF0A0", None, True)
    p.box(x - 3, y - 3, z + 46.4, 6, 6, 1.6, "#3A3E50")


def bench(p, x, y, look=0, c="#C8843A", z=0):
    p.obj()
    A = At(p, x, y, 12, 28, look, z)
    for b in (2, 23):
        A.box(2, b, 0, 9, 2.4, 7, "#3A3E50")
    for i in range(2):
        A.box(3 + 4.6 * i, 0, 7, 4, 28, 1.8, c)
    for i in range(2):
        A.box(0.5, 0, 11 + 4.6 * i, 1.8, 28, 3.4, c)


def bin_(p, x, y, z=0, c="#2E8C6A"):
    p.obj()
    p.tube(x, y, z, 3.6, 9, c, r2=4)
    p.tube(x, y, z + 9, 4.4, 1.6, "#3A3E50")


def hydrant(p, x, y, z=0):
    p.obj()
    p.tube(x, y, z, 2.4, 8, "#E8433A")
    p.ball(x, y, z + 8.4, 2.6, 2.6, 2.4, "#E8433A")
    p.box(x - 1, y - 4, z + 4.6, 2, 8, 2, "#FFC82E")


def mailbox(p, x, y, z=0, look=1):
    p.obj()
    p.box(x - 1, y - 1, z, 2, 2, 7, "#3A3E50")
    A = At(p, x - 5, y - 4, 9, 8, look, z)
    A.box(0, 0, 7, 9, 8, 9, "#2E6BE8")
    A.show(9, 1, 11, 6, 2, ["######", "######"], {"#": "#14203E", "base": "#2E6BE8"}, thick=0.4)


def traffic(p, x, y, z=0, look=1):
    p.obj()
    p.tube(x, y, z, 1.2, 28, "#3A3E50")
    A = At(p, x - 3, y - 3, 6, 6, look, z)
    A.box(0, 0, 28, 5, 6, 15, "#2A2C38")
    A.show(5, 0, 28, 6, 15, ["      ", " rrrr ", " rrrr ", " rrrr ", "      ", " yyyy ", " yyyy ", " yyyy ", "      ", " gggg ", " gggg ", " gggg ", "      ", "      ", "      "], {"r": "#FF4A3A", "y": "#6A5A2A", "g": "#1E5A3A", " ": "#2A2C38", "base": "#2A2C38"}, "r", 0.5)


def parasol(p, x, y, z=0, c="#F0483A", c2="#FFFFFF", h=30, r=15):
    p.obj()
    p.tube(x, y, z, 0.9, h, "#E8E2D2")

    p.tube(x, y, z + h, r, 8, c, r2=0.6)
    p.tube(x, y, z + h, r + 0.4, 2, c2)
    p.tube(x, y, z + h + 7.6, 1.2, 2.4, c2)


def cafe_table(p, rng, x, y, z=0, sit=True, c=None, shade_=None):
    """A round table with two chairs, perhaps with company, in a space of 3 x 1 tiles round (x, y)."""
    ch = rng.choice
    c = c or ch(["#FFFFFF", "#FFC82E", "#F062A8", "#5CC2E0"])
    along = 1
    for e in (-1, 1):
        look = 1 if e < 0 else 3
        chair(p, x + e * 16 - 6, y - 6, look, c, z)
        if sit and rng.random() < 0.7:
            person(p, rng, x + e * 15, y, look, "sit", z + 9)
    p.obj()
    p.tube(x, y, z, 4, 1.6, "#3A3E50")
    p.tube(x, y, z + 1.6, 1.2, 11, "#3A3E50")
    p.tube(x, y, z + 12.6, 8.4, 1.8, c)
    p.tube(x - 3, y + 2, z + 14.4, 1.6, 3.4, ch(["#FFFFFF", "#FF6A5A", "#6AE0F0"]))
    p.tube(x + 3, y - 2, z + 14.4, 1.6, 3.4, ch(["#FFFFFF", "#FFD23A", "#B06AF0"]))
    if shade_:
        parasol(p, x, y, z, *shade_, h=36, r=17)
    del along


def chair(p, x, y, look=0, c="#C8843A", z=0, soft=None):
    p.obj()
    A = At(p, x, y, 12, 12, look, z)
    for a in (1, 9.4):
        for b in (0.6, 9.8):
            A.box(a, b, 0, 1.6, 1.6, 8, shade(c, -0.3))
    A.box(0.6, 0, 7, 11, 12, 2, soft or c)
    A.box(0.2, 0, 9, 1.8, 12, 11, c)


def fountain(p, x, y, z=0, r=26):
    p.obj()
    ring = lambda f, u, v, col, s: np.where((f == 0) & ((u + 0.5 - x) ** 2 + (v + 0.5 - y) ** 2 < (r - 4) ** 2), np.where(((u - v) + 3 * ((u + v) // 7)) % 13 < 2, s.col("#C8F4FF"), s.col("#4AB8E8")), col)
    p.tube(x, y, z, r, 7, "#D8D2C8", tex=ring)
    p.tube(x, y, z + 6, 5, 14, "#E8E2D8", r2=3.4)
    p.tube(x, y, z + 20, 4, 4, "#D8D2C8", r2=12, tex=lambda f, u, v, col, s: np.where((f == 0) & ((u + 0.5 - x) ** 2 + (v + 0.5 - y) ** 2 < 90), s.col("#7AD4F4"), col))
    p.ball(x, y, z + 28, 3.4, 3.4, 5, "#D8F8FF")
    p.obj(False)
    p.cast = False
    for i in range(14):
        a = i * math.tau / 14
        for q in range(3):
            p.box(x + (11 + 2.6 * q) * math.cos(a), y + (11 + 2.6 * q) * math.sin(a), z + 20 - 5.4 * q, 1, 1, 4, "#D8F8FF")
    p.cast = True


# ---------------------------------------------------------------- buildings
def wall_tex(kind, c, x, y, z):
    a, b = shade(c, -0.16), shade(c, 0.16)
    if kind == "brick":
        def tex(f, u, v, col, s):
            r = (v - int(z)) // 4
            m = (f > 0) & (((v - int(z)) % 4 == 0) | ((u + 4 * (r % 2)) % 8 == 0) & ((v - int(z)) % 4 > 0))
            hi = (f > 0) & ~m & ((u // 8 * 7 + r * 5) % 11 == 0)
            col = np.where(m, np.where(f == 1, s.col(a), s.col(shade(a, -0.24))), col)
            return np.where(hi, np.where(f == 1, s.col(b), s.col(shade(b, -0.24))), col)
    elif kind == "plank":
        def tex(f, u, v, col, s):
            return np.where((f > 0) & ((v - int(z)) % 5 == 0), np.where(f == 1, s.col(a), s.col(shade(a, -0.24))), col)
    elif kind == "panel":
        def tex(f, u, v, col, s):
            return np.where((f > 0) & (((v - int(z)) % 21 == 0) | (u % 16 == 0)), np.where(f == 1, s.col(a), s.col(shade(a, -0.24))), col)
    else:
        def tex(f, u, v, col, s):
            return np.where((f > 0) & ((u * 13 + v * 29 + (u // 5) * v) % 97 == 0), np.where(f == 1, s.col(a), s.col(shade(a, -0.24))), col)
    return tex


def roof_tex(c):
    a = shade(c, -0.25)

    def tex(f, u, v, col, s):
        return np.where((f != 2) & (f != 0) & (v % 5 == 0), s.col(shade(c, -0.18)), np.where((f == 0) & (v % 5 == 0), s.col(shade(c, 0.05)), np.where((f == 2) & (v % 5 == 0), s.col(shade(a, -0.2)), col)))
    return tex


def window_rows(w, h, lit, rng, style="grid", curtain=None):
    """A window as letters: # frame, g glass, h glint, c curtain, l light."""
    R = []
    for j in range(h):
        r = ""
        for i in range(w):
            if i in (0, w - 1) or j in (0, h - 1):
                r += "#"
            elif style == "grid" and (i == w // 2 or j == h // 2) and w > 6:
                r += "#"
            elif style == "half" and j == h // 2:
                r += "#"
            elif curtain and (i <= 1 + (j < h // 2) or i >= w - 2 - (j < h // 2)):
                r += "c"
            elif (i + j) % 9 in (3, 4) and not lit:
                r += "h"
            else:
                r += "l" if lit else "g"
        R.append(r)
    return R


SIGNS = ["PIZZA", "CAFE", "BOOKS", "ARCADE", "BAKERY", "RECORDS", "TACOS", "RAMEN", "CINEMA", "FLOWERS", "PETS", "TOYS", "DONUTS", "SUSHI", "HOTEL", "MUSIC", "GAMES", "TEA", "BIKES", "BURGERS", "COMICS", "VINYL", "DISCO", "MARKET", "SODA", "WAFFLES"]


def building(p, rng, x, y, w, d, floors, c, look=0, shop=None, wall=None, trim=None, roof="flat", rc=None, night=False, snow=False, z=2, fh=44, big=False):
    """A house or a shop w x d with its fronts to both sides we see. look: the side with the door and the sign."""
    ch = rng.choice
    p.obj()
    wall = wall or ch(["brick", "plank", "plain", "panel", "brick"])
    trim = trim or ch(["#FFFFFF", "#FFF2D8", "#33364A", "#FFE6A0"])
    if trim == c:
        trim = "#33364A"
    H = floors * fh
    tex = wall_tex(wall, c, x, y, z)
    p.box(x, y, z, w, d, H, c, tex)
    p.box(x - 1, y - 1, z, w + 2, d + 2, 4, shade(c, -0.45))
    if floors > 1:
        for f in range(1, floors):
            if f == 1 or not big:
                p.box(x - 1, y - 1, z + f * fh - 1, w + 2, d + 2, 2.2, trim)
    glass = ch(["#7CCBEA", "#8AD8E0", "#6AB4E0"])
    st = ch(["grid", "half", "plain", "grid"])
    ww, wh = ch([(11, 17), (13, 17), (9, 19), (17, 15)])
    cur = ch([None, "#FF8AA0", "#FFF6E0", "#FFC85A", "#8AD8A0"])
    for face in (1, 2):
        L = w if face == 1 else d
        n = max(1, int(L // (ww + 9)))
        for f in range(floors):
            if f == 0 and (shop or face == (1 if look == 0 else 2)):
                continue
            for i in range(n):
                m = (i + 0.5) * L / n
                lit = night and rng.random() < 0.62
                lit = lit != (night and flicker(x + m, y + face, f * 7 + i))
                pal = {"#": trim, "g": glass if not night else "#2A3A6A", "h": "#D8F6FF", "c": cur or "#FFFFFF", "l": ch(["#FFE27A", "#FFD25A", "#FFEFA8", "#FFB86A"]), "base": trim}
                rows = window_rows(ww, wh, lit, rng, st, cur if rng.random() < 0.7 else None)
                zz = z + f * fh + 11
                if face == 1:
                    X = int(x + m - ww / 2)
                    p.box(X, y + d, zz, ww, 1, wh, trim, picture(p, 1, X, zz, rows, pal, "l" if lit else ""))
                    p.box(X - 1, y + d, zz - 2, ww + 2, 3, 2, trim)
                    if rng.random() < 0.2:
                        p.box(X, y + d, zz, ww, 3, 3, ch(["#E8743A", "#A8643A"]))
                        for q in range(4):
                            p.ball(X + 2 + q * (ww - 4) / 3, y + d + 1.6, zz + 4.4, 2, 2, 2, ch(["#FF5A7A", "#FFD23A", "#3FAE49", "#FFFFFF"]))
                else:
                    Y = int(y + m - ww / 2)
                    p.box(x + w, Y, zz, 1, ww, wh, trim, picture(p, 2, Y + ww - 1, zz, rows, pal, "l" if lit else ""))
                    p.box(x + w, Y - 1, zz - 2, 3, ww + 2, 2, trim)
                    if rng.random() < 0.12 and not (f == 1 and shop):                                   # an air conditioner
                        p.box(x + w, Y + 1, zz - 9, 5, 9, 7, "#D8DCE4", lambda fa, u, vv, col, s: np.where((fa == 2) & (vv % 2 == 0), s.col("#8A90A0"), col))
    _door(p, rng, x, y, w, d, z, look, trim, shop, night, c)
    top = z + H
    if roof == "flat":
        _flat_roof(p, rng, x, y, w, d, top, c, trim, snow, night, floors)
    else:
        rc = rc or ch(["#D8503A", "#A84A3A", "#3E6AA8", "#5A6478", "#2E8C7A", "#8A4A6A"])
        if snow:
            rc = "#EEF4FF"
        al = "x" if (w >= d) else "y"
        h = min(w, d) * 0.46
        p.gable(x, y, top, w, d, h, rc, al, wall=c, over=4, tex=roof_tex(rc))
        cx, cy = x + w * 0.28, y + d * 0.3
        p.box(cx, cy, top + h * 0.4, 8, 8, h * 0.6 + 10, "#B8583A", wall_tex("brick", "#B8583A", 0, 0, 0))
        p.box(cx - 1, cy - 1, top + h + 10, 10, 10, 2.4, "#E8E2D2")
    return top


def _door(p, rng, x, y, w, d, z, look, trim, shop, night, c):
    """The ground floor: a door, and for a shop great windows, an awning and a sign."""
    ch = rng.choice
    A = At(p, x, y, d if look == 0 else w, w if look == 0 else d, look, z)
    S, D = A.S, A.D
    dc = ch(["#E8433A", "#2E9BE8", "#22A884", "#FFC82E", "#8A4AD8", "#A8643A", "#F062A8"])
    if not shop:
        b = S / 2 - 7 if S < 70 else S * 0.3
        rows = ["#" * 14] + ["#" + ("d" + "g" * 10 + "d" if 2 <= j <= 9 else "d" * 12) + "#" for j in range(27)]
        rows[15] = "#" + "d" * 10 + "kk#"
        A.show(D, b, 4, 14, 28, rows, {"#": trim, "d": dc, "g": "#8ED8F0" if not night else "#FFE27A", "k": "#FFE27A", "base": trim}, "g" if night else "")
        A.box(D, b - 3, 0, 7, 20, 2, "#C8C2B8")
        A.box(D, b - 2, 0, 4, 18, 4, "#D8D2C8")
        A.box(D, b - 3, 34, 8, 20, 2.4, dc)
        if S > 60:                                                            # a great window beside it
            for q in range(2):
                bb = b + 24 + 26 * q
                if bb + 22 < S - 3:
                    A.show(D, bb, 10, 21, 19, window_rows(21, 19, night, rng, "grid"), {"#": trim, "g": "#7CCBEA", "h": "#D8F6FF", "l": "#FFE27A", "base": trim}, "l" if night else "")
        return
    aw, aw2 = ch([("#F0483A", "#FFFFFF"), ("#2E9BE8", "#FFFFFF"), ("#22A884", "#FFF2D8"), ("#FFC82E", "#FFFFFF"), ("#F062A8", "#FFFFFF"), ("#8A4AD8", "#FFE6A0"), ("#33364A", "#FFC82E")])
    db = 4 if rng.random() < 0.5 else S - 20
    A.show(D, db, 3, 16, 27, ["#" * 16] + ["#" + "g" * 6 + "##" + "g" * 6 + "#" for _ in range(25)] + ["#" * 16], {"#": aw, "g": "#9AE0F0" if not night else "#FFE89A", "base": aw}, "g" if night else "")
    b0, b1 = (24, S - 4) if db < 10 else (4, S - 24)
    ww = int(b1 - b0)
    if ww > 10:                                                               # the shop window with its goods
        goods = ["#" * ww]
        cs = "abcde"
        for j in range(19):
            r = "#"
            for i in range(1, ww - 1):
                if j >= 13 and (i // 5) % 2 == 0 and (i % 5 not in (0,)) and j > 13 + (i // 5 * 7) % 3:
                    r += cs[(i // 5) % 5]
                elif j == 18:
                    r += "w"
                else:
                    r += "l" if night else "h" if (i + j) % 17 in (4, 5) else "g"
            goods.append(r + "#")
        goods.append("#" * ww)
        A.show(D, b0, 6, ww, 21, goods, {"#": trim, "g": "#A8E4F0", "h": "#E6FAFF", "l": "#FFE89A", "w": "#A8643A", "a": "#F0483A", "b": "#FFC82E", "c": "#5CC24A", "d": "#F062A8", "e": "#2E6BE8", "base": trim}, "labcde" if night else "")
    # the awning slopes down from the wall
    X, Y, dx, dy = A.xy(D, 1, 8, S - 2)                                       # it ends before the kerb, where people and lamps stand
    n = 6
    x0, y0 = X, Y
    st = lambda f, u, v, col, s: np.where((np.where(f == 0, (u if look == 0 else v), u) - int(x0 if look == 0 else y0)) // n % 2 == 0, np.where(f == 2, s.col(shade(aw, -0.24)), s.col(aw)), np.where(f == 2, s.col(shade(aw2, -0.2)), s.col(aw2)))
    zz = z + 27
    if look == 0:
        pl = [(0, 0.8, 1, 0.8 * Y + zz + 9), (1, 0, 0, X + dx), (-1, 0, 0, -X), (0, 1, 0, Y + dy), (0, -1, 0, -Y), (0, 0, -1, -zz)]
        fc = [0, 2, 2, 1, 1, 0]
    else:
        pl = [(0.8, 0, 1, 0.8 * X + zz + 9), (0, 1, 0, Y + dy), (0, -1, 0, -Y), (1, 0, 0, X + dx), (-1, 0, 0, -X), (0, 0, -1, -zz)]
        fc = [0, 1, 1, 2, 2, 0]
    p.solid(pl, (X, Y, zz, X + dx, Y + dy, zz + 9), aw, st, faces=fc, shadow=False)
    p._stamp(X, Y, X + dx, Y + dy, zz + 2)
    big = width(shop, True) + 8 <= S
    tw = width(shop, big)
    hh = 13 if big else 9
    if tw + 6 <= S:
        W_ = int(max(tw + 6, min(S - 4, tw + 14)))
        cells = {(i + (W_ - tw) // 2, j + 3) for i, j in text_cells(shop, big)}
        rows = letters(cells, W_, hh)
        bg, fg = ch([("#33364A", "#FFE27A"), ("#FFFFFF", "#E8433A"), (aw, "#FFFFFF"), ("#1E1C36", "#5AF0E0"), ("#1E1C36", "#FF6AC0")])
        if fg == bg or (bg in ("#FFC82E",) and fg == "#FFFFFF"):
            fg = "#33364A"
        A.show(D, (S - W_) / 2, 37, W_, hh, rows, {"#": fg, ".": bg, "base": bg}, "#" if night else "", 2.2)


def _flat_roof(p, rng, x, y, w, d, top, c, trim, snow, night, floors):
    ch = rng.choice
    rc = "#EEF4FF" if snow else ch(["#8A8E9E", "#B8A890", "#6A7088", "#C8785A"])
    p.box(x - 1, y - 1, top, w + 2, d + 2, 5, trim)
    p.box(x + 3, y + 3, top + 5, w - 6, d - 6, 0.2, rc, _speck(rc, 0.12))     # set in: a low wall runs round it
    p.box(x + w - 3, y - 1, top + 5, 4, d + 2, 3, trim)
    p.box(x - 1, y + d - 3, top + 5, w + 2, 4, 3, trim)
    p.box(x - 1, y - 1, top + 5, 4, d + 2, 3, trim)
    p.box(x - 1, y - 1, top + 5, w + 2, 4, 3, trim)
    z = top + 5.2
    U = [(x + 8 + i * 20, y + 8 + j * 20) for i in range(int((w - 14) // 20)) for j in range(int((d - 14) // 20))]
    rng.shuffle(U)
    for i, (a, b) in enumerate(U[:rng.randint(2, 5)]):
        k = ch(["ac", "ac", "tank", "vent", "garden", "sun", "dish", "box"])
        if k == "ac":
            p.obj()
            p.box(a, b, z, 13, 11, 9, "#D8DCE4", lambda f, u, vv, col, s: np.where((f == 1) & (vv % 2 == 0), s.col("#9AA0B0"), col))
            p.tube(a + 6.5, b + 5.5, z + 9, 4, 0.6, "#4A4E62")
        elif k == "tank":
            p.obj()
            for q in ((1, 1), (9, 1), (1, 9), (9, 9)):
                p.box(a + q[0], b + q[1], z, 1.6, 1.6, 8, "#5A3A2A")
            p.tube(a + 6, b + 6, z + 8, 7, 13, "#B87A4A", tex=lambda f, u, vv, col, s: np.where((f > 0) & (vv % 5 == 0), s.col("#6A4428"), col))
            p.tube(a + 6, b + 6, z + 21, 7.6, 6, "#8A5A34", r2=0.6)
        elif k == "vent":
            p.obj()
            p.tube(a + 5, b + 5, z, 2.6, 9, "#A8AEBE")
            p.ball(a + 5, b + 5, z + 10, 3.6, 3.6, 3, "#C8CEDC")
        elif k == "garden":
            p.obj()
            p.box(a, b, z, 15, 12, 4, "#A8643A")
            k_ = p.col(ch(["#FF5A7A", "#FFFFFF", "#FFD23A"]))
            p.box(a + 1, b + 1, z + 4, 13, 10, 5, "#4AAE49", lambda f, u, vv, col, s, k_=k_: np.where((u * 5 + vv * 11) % 13 == 0, k_, col))
        elif k == "sun" and not snow and not night:
            lounger(p, rng, a, b, z, someone=rng.random() < 0.7)
        elif k == "dish":
            p.obj()
            p.box(a + 4.4, b + 4.4, z, 1.4, 1.4, 26, "#6A7088")
            for q in range(3):
                p.box(a + 1 + q, b + 4.6, z + 12 + 5 * q, 8.4 - 2 * q, 1, 1, "#8A90A8")
            p.ball(a + 5, b + 5, z + 27, 1.6, 1.6, 1.6, "#FF4A4A", shine=night)
        else:
            p.obj()
            p.box(a, b, z, 16, 14, 17, shade(c, 0.1), wall_tex("plain", c, 0, 0, 0))
            p.box(a - 1, b - 1, z + 17, 18, 16, 2, trim)


def lounger(p, rng, x, y, z=0, someone=True, c=None):
    c = c or rng.choice(["#F0483A", "#2E9BE8", "#FFC82E", "#F062A8", "#22A884"])
    p.obj()
    p.box(x, y, z + 2, 9, 24, 2, "#FFFFFF")
    p.box(x + 0.6, y + 6, z + 4, 7.8, 18, 1.4, c, lambda f, u, v, col, s: np.where((f == 0) & (v % 6 < 2), s.col("#FFFFFF"), col))
    p.solid([(0, 1, 0.9, y + 8 + 0.9 * (z + 4)), (1, 0, 0, x + 9), (-1, 0, 0, -x), (0, -1, 0, -y), (0, 0, -1, -(z + 4))], (x, y, z + 4, x + 9, y + 8, z + 13), c, faces=[0, 2, 2, 1, 0])
    if someone:
        sk = rng.choice(SKIN)
        p.obj()
        p.box(x + 1.4, y + 14, z + 5.4, 2.6, 10, 2.6, sk)
        p.box(x + 4.8, y + 14, z + 5.4, 2.6, 10, 2.6, sk)
        p.box(x + 1, y + 6, z + 5.4, 7, 8.4, 3.4, rng.choice(CLOTH))
        p.ball(x + 4.4, y + 3.4, z + 12, 4, 4, 4, sk)
        p.ball(x + 4.4, y + 1.6, z + 13, 4.4, 3.6, 4.4, rng.choice(HAIR))


def ufo(p, x, y, z, beam=None, r=26, c="#C8D0E8"):
    """A saucer with a glass dome. beam: where its light ends."""
    if beam is not None:
        p.obj(False)
        p.cast = False
        k = p.col("#E8FF8A", True)
        k2 = p.col("#B8F05A", True)
        p.tube(x, y, beam, r * 0.95, z - beam, "#D8FF7A", tex=lambda f, u, v, col, s: np.where(_scr(s, col) == 0, k, np.where(_scr(s, col) == 2, k2, -1)), r2=r * 0.3)
        p.cast = True
    p.obj()
    p.ball(x, y, z + 11, r * 0.46, r * 0.46, 13, "#8AF0E8", tex=lambda f, u, v, col, s: np.where(f == 0, s.col("#E6FFFF", True), col))
    p.ball(x, y, z + 5, r, r, 7.5, c)
    for i in range(12):
        a = i * math.tau / 12
        p.ball(x + (r - 1) * math.cos(a), y + (r - 1) * math.sin(a), z + 5, 2.4, 2.4, 2.2, ("#FF4A6A", "#FFE04A", "#5AF07A")[i % 3], shine=True, tones=(-9, -9))
    p.ball(x, y, z - 1.5, r * 0.45, r * 0.45, 3.4, "#FFF6A0", shine=True)


def _scr(s, col):
    """A screen pattern for light: 0, 1 or 2 by the place of the pixel."""
    n = col.shape
    j, i = np.mgrid[0:n[0], 0:n[1]]
    return np.where((i + j) % 2 == 0, np.where(j % 4 == 0, 0, 2), 1)
