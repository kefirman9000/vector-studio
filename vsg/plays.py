"""Real plays for the sports diagrams: proper formations (11 a side in football and soccer, 5 in basketball, 6 in
hockey and volleyball), named plays and the usual coaching symbols:

    O  offense (football and basketball number or letter them)      X  defense
    solid arrow   = run / cut / route          dashed arrow = pass
    zig-zag arrow = dribble                    line ending in a bar (T) = block or screen

Coordinates are in metres on the field object `f` from fields.py (u along the length, the offense attacking +u,
v across). Every play function returns its name for the title and keywords.
"""
import math

from .core import Path, circle, polygon, rect

Y = 0.9144          # one yard in metres


# ------------------------------------------------------------------ drawing
class Ink:
    def __init__(self, f, look, size, cap_m=None):
        self.f, self.look = f, look
        self.r = size * 0.62                               # player marker radius (px) ...
        if cap_m:                                          # ... never wider than the real spacing of the players allows
            self.r = min(self.r, cap_m * f.k)
        self.lw = max(1.0, self.r * 0.19)
        self.surface = look.get("field") or look["bg"]
        self.head = self.r * 1.05

    def px(self, u, v):
        return self.f.to(u, v)

    # players
    def o(self, u, v, label=None, col=None, square=False):
        x, y = self.px(u, v)
        col = col or self.look["o"]
        bg = self.surface
        if square:
            self.f.pen(rect(x - self.r, y - self.r, 2 * self.r, 2 * self.r), fill=bg)
            self.f.pen(rect(x - self.r, y - self.r, 2 * self.r, 2 * self.r), stroke=col, width=self.lw * 1.25)
        else:
            self.f.pen(circle(x, y, self.r), fill=bg)
            self.f.pen(circle(x, y, self.r), stroke=col, width=self.lw * 1.25)
        if label:
            self.f.pen.text(str(label), x, y, self.r * (1.0 if len(str(label)) == 1 else 0.72), col, self.r * 1.6, 1.6)

    def x(self, u, v, col=None):
        x, y = self.px(u, v)
        d = self.r * 0.78
        col = col or self.look["x"]
        self.f.pen(Path().M(x - d, y - d).L(x + d, y + d), stroke=col, width=self.lw * 1.5)
        self.f.pen(Path().M(x - d, y + d).L(x + d, y - d), stroke=col, width=self.lw * 1.5)

    def ball(self, u, v, du=0.9, dv=-0.9):
        x, y = self.px(u + du, v + dv)
        self.f.pen(circle(x, y, self.r * 0.42), fill=self.look.get("ball", self.look["arrow"]))

    # lines
    def _pts(self, pts, start_gap=True, end_gap=0.0):
        P = [self.px(u, v) for u, v in pts]
        if start_gap and len(P) > 1:                       # start at the edge of the player marker
            P[0] = _toward(P[0], P[1], self.r * 1.15)
        if end_gap and len(P) > 1:
            P[-1] = _toward(P[-1], P[-2], end_gap)
        return P

    def run(self, pts, col=None, kind="solid", end="arrow", smooth=True, end_gap=0.0, w=1.0):
        """kind: solid, dashed (pass), zigzag (dribble). end: arrow, bar (block / screen), none."""
        col = col or self.look["arrow"]
        P = self._pts(pts, True, end_gap)
        if len(P) < 2:
            return
        line = _sample(P, smooth)
        if kind == "zigzag":
            line = _zigzag(line, self.r * 0.45, self.r * 0.9)
        lw = self.lw * w
        if kind == "dashed":
            for seg in _dashes(line, self.r * 0.9, self.r * 0.6):
                self.f.pen(_poly(seg), stroke=col, width=lw, cap="round")
        else:
            self.f.pen(_poly(line), stroke=col, width=lw, cap="round", join="round")
        (ax, ay), (bx, by) = line[-2], line[-1]
        a = math.atan2(by - ay, bx - ax)
        if end == "arrow":
            h = self.head
            self.f.pen(polygon([(bx + h * 0.35 * math.cos(a), by + h * 0.35 * math.sin(a)),
                                (bx + h * 0.7 * math.cos(a + 2.55), by + h * 0.7 * math.sin(a + 2.55)),
                                (bx + h * 0.7 * math.cos(a - 2.55), by + h * 0.7 * math.sin(a - 2.55))]), fill=col)
        elif end == "bar":
            d = self.r * 0.8
            self.f.pen(Path().M(bx + d * math.cos(a + math.pi / 2), by + d * math.sin(a + math.pi / 2))
                       .L(bx + d * math.cos(a - math.pi / 2), by + d * math.sin(a - math.pi / 2)), stroke=col, width=lw * 1.3, cap="round")

    def passes(self, a, b):
        self.run([a, b], kind="dashed", smooth=False, end_gap=self.r * 1.2)


def _toward(p, q, d):
    L = math.dist(p, q) or 1
    return (p[0] + (q[0] - p[0]) * d / L, p[1] + (q[1] - p[1]) * d / L)


def _poly(P):
    p = Path().M(*P[0])
    for q in P[1:]:
        p.L(*q)
    return p


def _sample(P, smooth):
    """A dense polyline through the points (Catmull-Rom when smooth, so routes break crisply but curve naturally)."""
    if not smooth or len(P) < 3:
        out = []
        for a, b in zip(P, P[1:]):
            n = max(2, int(math.dist(a, b) / 4))
            out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        return out + [P[-1]]
    pts = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(4, int(math.dist(p1, p2) / 4))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out + [P[-1]]


def _dashes(line, on, off):
    out, cur, acc, drawing = [], [line[0]], 0.0, True
    for a, b in zip(line, line[1:]):
        seg = math.dist(a, b)
        pos = 0.0
        while seg - pos > 1e-9:
            left = (on if drawing else off) - acc
            step = min(left, seg - pos)
            pos += step
            acc += step
            pt = (a[0] + (b[0] - a[0]) * pos / seg, a[1] + (b[1] - a[1]) * pos / seg)
            if drawing:
                cur.append(pt)
            if acc >= (on if drawing else off) - 1e-9:
                if drawing and len(cur) > 1:
                    out.append(cur)
                drawing, acc, cur = not drawing, 0.0, [pt]
    if drawing and len(cur) > 1:
        out.append(cur)
    return out


def _zigzag(line, amp, wave):
    """A dribble line: zig-zags along the path, straight for its last stretch so the arrow head sits cleanly."""
    total = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
    out, s = [], 0.0
    for i, (a, b) in enumerate(zip(line, line[1:])):
        L = math.dist(a, b) or 1
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        k = amp * math.sin(s / wave * math.tau) * (1 if total - s > wave * 1.2 else 0)
        out.append((a[0] + nx * k, a[1] + ny * k))
        s += L
    return out + [line[-1]]


# ------------------------------------------------------------------ American football
# yards: u behind (-) / past (+) the line of scrimmage, v across (+ = offense's right). OL: C, guards, tackles.
OL = [(-0.6, -2.8), (-0.6, -1.4), (-0.6, 0.0), (-0.6, 1.4), (-0.6, 2.8)]
FORMATIONS = {   # QB, backs, skill players: name -> {tag: (u, v)}
    "Shotgun Spread": {"QB": (-5, 0), "RB": (-5, -1.6), "X": (-0.6, -19), "Y": (-1.5, -10), "H": (-1.5, 10), "Z": (-0.6, 19)},
    "Shotgun Trips": {"QB": (-5, 0), "RB": (-5, -1.6), "TE": (-0.6, -4.2), "X": (-0.6, 19), "H": (-1.5, 13), "Y": (-1.5, 8)},
    "Singleback": {"QB": (-1.6, 0), "RB": (-6.5, 0), "TE": (-0.6, 4.2), "X": (-0.6, -18), "Y": (-1.5, -10), "Z": (-1.5, 16)},
    "I-Formation": {"QB": (-1.6, 0), "FB": (-4.5, 0), "RB": (-7, 0), "TE": (-0.6, 4.2), "X": (-0.6, -18), "Z": (-1.5, 15)},
    "Pistol": {"QB": (-4, 0), "RB": (-7, 0), "TE": (-0.6, 4.2), "X": (-0.6, -18), "Y": (-1.5, -9), "Z": (-1.5, 17)},
}


def _side(v):
    return 1 if v >= 0 else -1


def _route(name, u, v, deep=1.0):
    """Waypoints (yards, from the player's spot) of a named route; 'in' is toward the middle of the field."""
    s = _side(v)
    i = -s                                       # inside direction
    d = deep
    R = {
        "go": [(u, v), (u + 6, v), (u + 22 * d, v + s * 1)],
        "slant": [(u, v), (u + 3, v), (u + 9, v + i * 6)],
        "post": [(u, v), (u + 11, v), (u + 22 * d, v + i * 8)],
        "corner": [(u, v), (u + 11, v), (u + 19, v + s * 7)],
        "out": [(u, v), (u + 10, v), (u + 10, v + s * 7)],
        "in": [(u, v), (u + 12, v), (u + 12, v + i * 12)],
        "curl": [(u, v), (u + 11, v), (u + 9, v + i * 1.5)],
        "hitch": [(u, v), (u + 6, v), (u + 5, v + i * 0.5)],
        "flat": [(u, v), (u + 2, v + s * 3), (u + 3, v + s * 10)],
        "seam": [(u, v), (u + 5, v), (u + 22 * d, v + i * 1.5)],
        "drag": [(u, v), (u + 2, v + i * 2), (u + 3, v + i * 16)],
        "wheel": [(u, v), (u + 1, v + s * 6), (u + 6, v + s * 9), (u + 20 * d, v + s * 9)],
        "fade": [(u, v), (u + 8, v + s * 2), (u + 22 * d, v + s * 3)],
        "dig": [(u, v), (u + 12, v), (u + 12, v + i * 10)],
        "swing": [(u, v), (u - 1, v + s * 3), (u + 1, v + s * 8)],
        "check": [(u, v), (u + 1.5, v + s * 1)],
    }
    return R[name]


PASS_PLAYS = {   # name -> (formations it fits, {tag: route}), primary read listed first
    "Slant-Flat": (("Shotgun Spread", "Singleback", "Pistol"), {"X": "slant", "Y": "flat", "Z": "go", "H": "seam", "RB": "check", "TE": "flat"}),
    "Four Verticals": (("Shotgun Spread",), {"X": "go", "Y": "seam", "H": "seam", "Z": "go", "RB": "check"}),
    "Smash": (("Shotgun Spread", "Singleback", "Shotgun Trips"), {"Z": "hitch", "H": "corner", "X": "hitch", "Y": "corner", "RB": "flat", "TE": "drag"}),
    "Mesh": (("Shotgun Spread", "Pistol"), {"Y": "drag", "H": "drag", "X": "post", "Z": "corner", "RB": "swing"}),
    "Flood": (("Shotgun Trips", "Singleback"), {"X": "go", "H": "out", "Y": "flat", "TE": "drag", "Z": "corner", "RB": "check"}),
    "Curl-Flat": (("Singleback", "I-Formation", "Pistol"), {"X": "curl", "Z": "curl", "Y": "flat", "TE": "flat", "FB": "flat", "RB": "check"}),
    "Post-Wheel": (("Shotgun Spread", "Pistol"), {"Z": "post", "RB": "wheel", "H": "out", "X": "dig", "Y": "drag"}),
    "Y-Cross": (("Singleback", "Shotgun Trips"), {"TE": "in", "Y": "go", "X": "post", "Z": "fade", "H": "curl", "RB": "check"}),
}
RUN_PLAYS = ("Inside Zone", "Power", "Outside Zone Stretch", "Counter Trey", "Toss Sweep", "Play-Action Bootleg")


def _football_defense(ink, u0, rec, rng):
    """A 4-3 or nickel 4-2-5 with corners on the widest receivers and Cover 2 or Cover 1 safeties."""
    wide = sorted(rec, key=lambda p: abs(p[1]), reverse=True)
    nickel = sum(1 for p in rec if abs(p[1]) > 7) >= 3
    for v in (-3.6, -1.0, 1.0, 3.6):                          # defensive line
        ink.x(u0 + 1.2 * Y, v * Y)
    lbs = (-2.5, 2.5) if nickel else (-5.0, 0.0, 5.0)
    for v in lbs:
        ink.x(u0 + 5.5 * Y, v * Y)
    for p in wide[:2]:                                        # corners
        ink.x(u0 + 6.5 * Y, p[1] * Y)
    if nickel:
        slot = next((p for p in rec if 7 < abs(p[1]) < 15), (0, 9))
        ink.x(u0 + 5.0 * Y, slot[1] * Y)
    two = rng.random() < 0.55                                 # Cover 2 (two deep safeties) or Cover 1
    for v in ((-10, 10) if two else (0,)):                    # safeties
        ink.x(u0 + 13 * Y, v * Y)
    if not two:
        ink.x(u0 + 8 * Y, -7 * Y)                             # a rover / robber


def football(ink, rng, L, Wd, yards=None):
    """One football play at a line of scrimmage near midfield. Returns its name."""
    u0 = rng.uniform(-12, 8) if yards is None else yards     # line of scrimmage (m from midfield)
    f = ink.f
    los = [(u0, -Wd / 2), (u0, Wd / 2)]
    p0, p1 = f.to(*los[0]), f.to(*los[1])
    f.pen(Path().M(*p0).L(*p1), stroke=ink.look.get("los", "#4FA3FF"), width=ink.lw * 0.9)     # line of scrimmage
    run_play = rng.random() < 0.4
    if run_play:
        name = rng.choice(RUN_PLAYS)
        form = {"Inside Zone": "Shotgun Spread", "Power": "I-Formation", "Outside Zone Stretch": "Singleback",
                "Counter Trey": "Pistol", "Toss Sweep": "I-Formation", "Play-Action Bootleg": "Singleback"}[name]
    else:
        name = rng.choice(list(PASS_PLAYS))
        form = rng.choice(PASS_PLAYS[name][0])
    flip = rng.choice((1, -1))                                 # play to the right or left
    spots = {k: (u, v * flip) for k, (u, v) in FORMATIONS[form].items()}
    ol = [(u, v * flip) for u, v in OL]

    def P(u, v):                                               # yards -> field metres
        return (u0 + u * Y, v * Y)

    defense = rng.random() < 0.7
    rec = [spots[k] for k in spots if k not in ("QB", "RB", "FB")]
    if defense:
        _football_defense(ink, u0, rec, rng)
    # routes / blocking first, players on top
    if run_play:
        s = flip
        rb = spots["RB"]
        if name == "Inside Zone":
            for u, v in ol:
                ink.run([P(u, v), P(u + 2.2, v + s * 1.5)], end="bar")
            ink.run([P(*rb), P(-3.5, s * 0.3), P(-0.5, s * 1.2), P(5, s * 0.6)], w=1.15)
        elif name == "Power":
            for (u, v), k in zip(ol, range(5)):
                if (v * s) < 0 and abs(v) == 1.4:              # backside guard pulls round to the play side
                    ink.run([P(u, v), P(u - 1.5, v + s * 1), P(u - 1.2, s * 3.5), P(u + 2.5, s * 4.3)], end="bar")
                else:
                    ink.run([P(u, v), P(u + 2, v - s * 1.4)], end="bar")
            ink.run([P(*spots["FB"]), P(-2.5, s * 3), P(0.5, s * 5.2)], end="bar")
            ink.run([P(*rb), P(-4.5, s * 1.5), P(-1, s * 3.6), P(5, s * 4.5)], w=1.15)
        elif name == "Outside Zone Stretch":
            for u, v in ol:
                ink.run([P(u, v), P(u + 1.2, v + s * 3)], end="bar")
            ink.run([P(*rb), P(-4, s * 4), P(-0.5, s * 8), P(6, s * 10)], w=1.15)
        elif name == "Counter Trey":
            for u, v in ol:
                if v * s < 0 and abs(v) in (1.4, 2.8):          # backside guard and tackle pull
                    ink.run([P(u, v), P(u - 1.4, v + s * 1.5), P(u - 1.1, s * (3.2 if abs(v) == 1.4 else 4.6)),
                             P(u + 2.2, s * (4 if abs(v) == 1.4 else 5.4))], end="bar")
                else:
                    ink.run([P(u, v), P(u + 2, v - s * 1.4)], end="bar")
            ink.run([P(*rb), P(-6, -s * 1.5), P(-3, s * 1.5), P(-0.5, s * 3.8), P(5, s * 4.6)], w=1.15)
        elif name == "Toss Sweep":
            for u, v in ol:
                ink.run([P(u, v), P(u + 1.3, v + s * 2.4)], end="bar")
            qb = spots["QB"]
            ink.run([P(*qb), P(-4.5, s * 3)], kind="dashed", smooth=False)
            ink.run([P(*spots["FB"]), P(-3, s * 6), P(0.5, s * 9)], end="bar")
            ink.run([P(*rb), P(-6, s * 5), P(-2, s * 11), P(6, s * 14)], w=1.15)
        else:                                                   # play-action bootleg: fake the run, QB rolls out
            for u, v in ol:
                ink.run([P(u, v), P(u + 1.5, v - s * 1.5)], end="bar")
            ink.run([P(*rb), P(-3.5, -s * 1), P(-0.5, -s * 3)], w=1.0)
            qb = spots["QB"]
            ink.run([P(*qb), P(-4, -s * 0.5), P(-5.5, s * 3), P(-4, s * 8)], kind="zigzag")
            for k in spots:
                if k in ("TE", "Y", "H"):
                    ink.run([P(*spots[k]), P(spots[k][0] + 2, spots[k][1] - s * 2), P(spots[k][0] + 5, s * 12)])
                elif k in ("X", "Z"):
                    r = _route("go" if spots[k][1] * s < 0 else "corner", *spots[k], deep=0.8)
                    ink.run([P(u, v) for u, v in r])
        hand = spots["QB"]
        ink.ball(*P(*hand))
    else:
        routes = PASS_PLAYS[name][1]
        first = next((k for k in routes if k in spots and routes[k] not in ("check",)), None)
        for k, (u, v) in spots.items():
            if k == "QB":
                continue
            rname = routes.get(k)
            if not rname:
                if k in ("TE", "FB", "RB"):
                    ink.run([P(u, v), P(u + 1.5, v * 0.9)], end="bar")
                continue
            r = _route(rname, u, v, deep=rng.uniform(0.75, 0.95))
            ink.run([P(a, b) for a, b in r], col=ink.look.get("hot") if k == first else None, w=1.15 if k == first else 1.0)
        for u, v in ol:                                         # pass protection: short steps back
            ink.run([P(u, v), P(u - 1.3, v * 1.15)], end="bar", smooth=False)
        qb = spots["QB"]
        drop = 2 if form.startswith("Shotgun") or form == "Pistol" else 5
        ink.run([P(*qb), P(qb[0] - drop, qb[1])], smooth=False, w=0.8)
        ink.ball(*P(qb[0] - drop, qb[1]))
    for u, v in ol:
        ink.o(*P(u, v), square=(v == 0))
    for k, (u, v) in spots.items():
        ink.o(*P(u, v), label=k if ink.look.get("labels", True) and len(k) <= 2 else None)
    return name, form


# ------------------------------------------------------------------ basketball (half court, basket at +u)
def basketball(ink, rng, L, Wd):
    B = (L / 2 - 1.575, 0.0)                                    # the basket we attack
    bx = B[0]
    spots = {"top": (bx - 7.6, 0), "lw": (bx - 5.6, -5.8), "rw": (bx - 5.6, 5.8), "lc": (bx + 0.3, -6.6), "rc": (bx + 0.3, 6.6),
             "le": (bx - 4.2, -2.45), "re": (bx - 4.2, 2.45), "lb": (bx - 0.3, -2.2), "rb": (bx - 0.3, 2.2),
             "ls": (bx - 6.4, -3.4), "rs": (bx - 6.4, 3.4), "rim": (bx - 0.9, 0.0)}
    s = rng.choice((1, -1))

    def S(name):                                                # mirror left / right
        u, v = spots[name]
        return (u, v * s)
    name = rng.choice(["Pick and Roll", "Give and Go", "Horns", "Backdoor Cut", "Pick and Pop", "Floppy", "Ball Reversal"])
    if name == "Pick and Roll":
        pos = {1: S("top"), 2: S("lc"), 3: S("rc"), 4: S("lw"), 5: (S("top")[0] + 0.9, 1.4 * s)}
        ink.run([pos[5], (pos[1][0] + 0.5, pos[1][1] + 0.9 * s)], end="bar")
        ink.run([pos[1], (pos[1][0] + 1.8, 2.6 * s), S("re")], kind="zigzag")
        ink.run([(pos[1][0] + 0.6, 1.0 * s), (bx - 3, 0.6 * s), S("rim")])
        ink.passes(S("re"), S("rim"))
    elif name == "Give and Go":
        pos = {1: S("top"), 2: S("rw"), 3: S("lw"), 4: S("lc"), 5: S("lb")}
        ink.passes(pos[1], pos[2])
        ink.run([pos[1], (pos[1][0] + 1.2, -1.2 * s), (bx - 2.8, 0.8 * s), S("rim")])
        ink.passes(pos[2], S("rim"))
    elif name == "Horns":
        pos = {1: S("top"), 2: S("lc"), 3: S("rc"), 4: S("le"), 5: S("re")}
        ink.passes(pos[1], pos[4])
        ink.run([pos[5], (bx - 3.2, -1.6 * s), (bx - 1.5, -3.2 * s)], end="bar")
        ink.run([pos[2], (bx - 1.0, -5.0 * s), (bx - 3.8, -5.6 * s)])
        ink.run([pos[1], (bx - 6.5, 2.5 * s), S("rw")])
    elif name == "Backdoor Cut":
        pos = {1: S("top"), 2: S("rw"), 3: S("lw"), 4: S("le"), 5: S("lb")}
        ink.run([pos[2], (pos[2][0] - 1.2, pos[2][1] + 0.3 * s), (bx - 2.5, 2.2 * s), S("rim")])
        ink.passes(pos[1], S("rim"))
        ink.run([pos[4], (bx - 6.8, -1.2 * s)])
    elif name == "Pick and Pop":
        pos = {1: S("top"), 2: S("rc"), 3: S("lc"), 4: (S("top")[0] + 0.9, -1.4 * s), 5: S("lb")}
        ink.run([pos[4], (pos[1][0] + 0.5, -0.9 * s)], end="bar")
        ink.run([pos[1], (pos[1][0] + 1.6, -2.8 * s), S("le")], kind="zigzag")
        ink.run([(pos[1][0] + 0.5, -0.8 * s), S("rs")])
        ink.passes(S("le"), S("rs"))
    elif name == "Floppy":
        pos = {1: S("top"), 2: (bx - 0.6, 0.0), 3: S("lw"), 4: S("lb"), 5: S("rb")}
        ink.run([pos[4], (bx - 1.0, -3.2 * s)], end="bar")
        ink.run([pos[5], (bx - 1.0, 3.2 * s)], end="bar")
        ink.run([pos[2], (bx - 0.4, 1.6 * s), (bx - 2.2, 4.0 * s), S("rw")])
        ink.passes(pos[1], S("rw"))
    else:                                                       # ball reversal: wing to top to the other wing,
        pos = {1: S("top"), 2: S("lw"), 3: S("rw"), 4: S("lb"), 5: S("rb")}     # the post follows the ball across
        ink.passes(pos[2], pos[1])
        ink.passes(pos[1], pos[3])
        ink.run([pos[4], (bx - 1.6, 0.4 * s), (bx - 0.6, 3.4 * s)])
        ink.run([pos[5], (bx - 3.6, 3.0 * s), (bx - 4.4, 1.2 * s)])
    if rng.random() < 0.65:                                     # defenders between their man and the basket
        for k, (u, v) in pos.items():
            du, dv = B[0] - u, B[1] - v
            L_ = math.hypot(du, dv) or 1
            ink.x(u + du / L_ * 1.3, v + dv / L_ * 1.3)
    for k, (u, v) in pos.items():
        ink.o(u, v, label=k)
    ink.ball(*(pos[2] if name == "Ball Reversal" else pos[1]), du=0.6, dv=-0.6)
    return name, "half court"


# ------------------------------------------------------------------ soccer (attacking +u)
SOCCER_FORM = {
    "4-3-3": [(-36, -24), (-38, -8), (-38, 8), (-36, 24), (-14, -14), (-18, 0), (-14, 14), (6, -24), (10, 0), (6, 24)],
    "4-4-2": [(-36, -24), (-38, -8), (-38, 8), (-36, 24), (-12, -24), (-16, -8), (-16, 8), (-12, 24), (8, -8), (8, 8)],
    "4-2-3-1": [(-36, -24), (-38, -8), (-38, 8), (-36, 24), (-22, -8), (-22, 8), (-4, -22), (-2, 0), (-4, 22), (12, 0)],
    "3-5-2": [(-38, -14), (-40, 0), (-38, 14), (-14, -27), (-20, -10), (-24, 0), (-20, 10), (-14, 27), (8, -7), (8, 7)],
}


def soccer(ink, rng, L, Wd):
    form = rng.choice(list(SOCCER_FORM))
    push = rng.uniform(4, 14)                                   # the team in possession steps up
    pts = [(u + push, v * Wd / 68) for u, v in SOCCER_FORM[form]]
    gk = (-L / 2 + 4, 0)
    name = rng.choice(["Overlap and Cross", "Through Ball", "One-Two", "Switch of Play", "Corner Kick", "Build-Up from the Back"])
    s = rng.choice((1, -1))
    pts = [(u, v * s) for u, v in pts]
    fb_r, w_r = pts[3], pts[{"4-3-3": 9, "4-4-2": 7, "4-2-3-1": 8, "3-5-2": 7}[form]]
    st = max(pts, key=lambda p: p[0] - abs(p[1]) * 0.3)
    cm = min(pts[4:8], key=lambda p: abs(p[1]))
    box = L / 2 - 11
    if name == "Overlap and Cross":
        ink.passes(fb_r, w_r)
        ink.run([w_r, (w_r[0] + 6, w_r[1] - 6 * s), (w_r[0] + 12, w_r[1] - 10 * s)])
        ink.run([fb_r, (fb_r[0] + 16, fb_r[1] + 4 * s), (box + 4, Wd / 2 * 0.85 * s)])
        ink.passes((box + 4, Wd / 2 * 0.85 * s), (L / 2 - 8, 2 * s))
        ink.run([st, (L / 2 - 9, 3 * s)])
    elif name == "Through Ball":
        ink.run([st, (st[0] + 6, st[1] + 3 * s), (L / 2 - 14, st[1] + 6 * s)])
        ink.passes(cm, (L / 2 - 14, st[1] + 6 * s))
    elif name == "One-Two":
        ink.passes(cm, st)
        ink.run([cm, (cm[0] + 10, cm[1] - 3 * s), (cm[0] + 22, cm[1] - 2 * s)])
        ink.passes(st, (cm[0] + 22, cm[1] - 2 * s))
    elif name == "Switch of Play":
        lw_ = pts[0]
        ink.passes(pts[1], pts[4])
        ink.passes(pts[4], (w_r[0] + 4, w_r[1]))
        ink.run([w_r, (w_r[0] + 4, w_r[1])])
        ink.run([lw_, (lw_[0] + 12, lw_[1] - 2 * s)])
    elif name == "Corner Kick":
        cu, cv = L / 2, Wd / 2 * s
        taker = (cu - 0.5, cv - 0.5 * s)
        box_pl = [(L / 2 - 14, -6 * s), (L / 2 - 12, 2 * s), (L / 2 - 16, 6 * s), (L / 2 - 9, -9 * s), (L / 2 - 20, 0)]
        targets = [(L / 2 - 4, 3 * s), (L / 2 - 8, -1 * s), (L / 2 - 6, -6 * s), (L / 2 - 3, 8 * s), (L / 2 - 17, 3 * s)]
        for a, b in zip(box_pl, targets):
            ink.run([a, ((a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2), b])
        ink.run([taker, (L / 2 - 4, cv * 0.5), (L / 2 - 7, -1 * s)], kind="dashed", end_gap=0)
        if rng.random() < 0.7:
            for v in (-6, -2, 2, 6, -9, 9):
                ink.x(L / 2 - 6 + (abs(v) % 3), v * s * 0.9)
            ink.x(L / 2 - 1, 0)
        for p in box_pl + [taker, (L / 2 - 26, -12 * s), (L / 2 - 30, 10 * s)]:
            ink.o(*p)
        ink.ball(*taker, du=0.6, dv=-0.6 * s)
        return name, "set piece"
    else:                                                       # build-up from the back
        ink.passes(gk, pts[1])
        ink.passes(pts[1], pts[5] if form != "3-5-2" else pts[4])
        mid = pts[5] if form != "3-5-2" else pts[4]
        ink.run([pts[4], (pts[4][0] - 4, pts[4][1] - 4 * s)])
        ink.passes(mid, w_r)
    if rng.random() < 0.65:                                     # the other team in a compact 4-4-2 block
        line = L / 2 - rng.uniform(16, 24)
        for v in (-21, -7, 7, 21):
            ink.x(line, v * Wd / 68)
        for v in (-21, -7, 7, 21):
            ink.x(line - 13, v * Wd / 68)
        for v in (-6, 6):
            ink.x(line - 26, v * Wd / 68)
        ink.x(L / 2 - 1.5, 0)
    ink.o(*gk, label="GK" if ink.look.get("labels", True) else None)
    for p in pts:
        ink.o(*p)
    carrier = {"Overlap and Cross": fb_r, "Through Ball": cm, "One-Two": cm, "Switch of Play": pts[1],
               "Build-Up from the Back": gk}[name]
    ink.ball(*carrier, du=1.2, dv=-1.2)
    return name, form


# ------------------------------------------------------------------ ice hockey (attacking zone at +u)
def hockey(ink, rng, L, Wd):
    gl = L / 2 - 4                                               # goal line
    blue = L / 2 - 4 - 17.5
    s = rng.choice((1, -1))
    name = rng.choice(["Umbrella Power Play", "Breakout", "Cycle Low", "Point Shot and Screen"])
    if name == "Umbrella Power Play":
        pos = [(blue + 2, 0), (blue + 4, -9 * s), (blue + 4, 9 * s), (gl - 6, 0), (gl - 3, 7 * s)]
        ink.passes(pos[0], pos[1])
        ink.passes(pos[1], pos[3])
        ink.run([pos[3], (gl - 2.5, 1.2 * s)], kind="dashed", end_gap=0)
        ink.run([pos[4], (gl - 1.2, 3 * s)])
        for p in ((gl - 8, -4 * s), (gl - 8, 4 * s), (gl - 3, -4 * s), (gl - 3, 4 * s)):
            ink.x(*p)
        carrier = pos[0]
    elif name == "Breakout":
        g = -gl
        pos = [(g - 1.5, 1 * s), (g + 3, -6 * s), (g + 12, -11 * s), (g + 7, 4 * s), (g + 14, 9 * s)]
        ink.passes(pos[0], pos[2])
        ink.run([pos[3], (g + 12, 0), (g + 20, -6 * s), (g + 28, -8 * s)])
        ink.passes(pos[2], (g + 28, -8 * s))
        ink.run([pos[4], (g + 26, 8 * s)])
        ink.run([pos[1], (g + 8, -3 * s)])
        for p in ((g + 6, -8 * s), (g + 14, 3 * s), (g + 18, -2 * s)):
            ink.x(*p)
        carrier = pos[0]
    elif name == "Cycle Low":
        pos = [(gl + 1.5, 6 * s), (gl - 6, 9 * s), (gl - 5, 0), (blue + 3, -7 * s), (blue + 3, 6 * s)]
        ink.run([pos[0], (gl + 2, 10 * s), (gl - 3, 11.5 * s)], kind="zigzag")
        ink.run([pos[1], (gl - 2, 10 * s), (gl + 1.5, 7 * s)])
        ink.passes((gl - 3, 11.5 * s), pos[2])
        ink.run([pos[2], (gl - 2.5, 1 * s)], kind="dashed", end_gap=0)
        for p in ((gl - 3, 4 * s), (gl - 7, -2 * s), (gl - 1, 9 * s)):
            ink.x(*p)
        carrier = pos[0]
    else:
        pos = [(blue + 2.5, -5 * s), (blue + 3, 6 * s), (gl - 2.5, 0.8 * s), (gl - 5, -7 * s), (gl - 5, 7 * s)]
        ink.passes(pos[1], pos[0])
        ink.run([pos[0], (gl - 1.5, 0)], kind="dashed", end_gap=0)
        ink.run([pos[3], (gl - 2, -3 * s)])
        for p in ((gl - 4, -1 * s), (gl - 8, -6 * s), (gl - 8, 6 * s)):
            ink.x(*p)
        carrier = pos[0]
    if name == "Breakout":
        ink.o(-gl - 0.5, 0, label="G" if ink.look.get("labels", True) else None)
    else:
        ink.x(gl + 0.8, 0)                                      # their goalie
    for p in pos:
        ink.o(*p)
    ink.ball(*carrier, du=0.7, dv=-0.7)
    return name, "5 on 4" if "Power" in name else "5 on 5"


# ------------------------------------------------------------------ volleyball (our side u < 0, net at u = 0)
def volleyball(ink, rng, L, Wd):
    s = rng.choice((1, -1))
    name = rng.choice(["Pass, Set, Spike", "Quick Middle Attack", "Back-Row Attack", "Serve Receive"])
    us = {"OH": (-3.0, -3.6 * s), "MB": (-3.4, 0.2 * s), "OPP": (-3.0, 3.6 * s), "S": (-6.5, 2.5 * s), "L": (-7, 0), "DS": (-7, -3 * s)}
    them = [(1.2, -3), (1.2, 0), (1.2, 3), (6.5, -3), (6.5, 0), (6.5, 3)]
    serve = (L / 2 + 1.5, rng.uniform(-3, 3))
    if name == "Serve Receive" or rng.random() < 0.5:
        ink.run([serve, (0.3, 0.5), (-6.8, us["L"][1] + 0.3)], kind="dashed", end_gap=0, smooth=False)
    setter_at = (-0.9, 1.2 * s)
    ink.run([us["S"], (-3.5, 2.2 * s), setter_at])
    ink.passes(us["L"], setter_at)
    if name in ("Pass, Set, Spike", "Serve Receive"):
        ink.passes(setter_at, (-1.2, -3.6 * s))
        ink.run([us["OH"], (-2.6, -4.2 * s), (-1.3, -3.6 * s)])
        ink.run([(-1.0, -3.6 * s), (5.5, 2.5 * s)], w=1.3)
        tag = "outside hitter"
    elif name == "Quick Middle Attack":
        ink.passes(setter_at, (-0.8, -0.4 * s))
        ink.run([us["MB"], (-2.0, -0.2 * s), (-0.9, -0.4 * s)])
        ink.run([(-0.7, -0.4 * s), (4.5, -3.2 * s)], w=1.3)
        tag = "middle blocker"
    else:
        ink.passes(setter_at, (-3.6, 0.5 * s))
        ink.run([us["DS"], (-5.5, -1 * s), (-3.6, 0.5 * s)])
        ink.run([(-3.4, 0.5 * s), (7, -3 * s)], w=1.3)
        tag = "back row"
    if rng.random() < 0.7:
        for p in them:
            ink.x(*p)
    for k, (u, v) in us.items():
        if k == "S":
            continue
        ink.o(u, v, label=k if ink.look.get("labels", True) else None)
    ink.o(*setter_at, label="S" if ink.look.get("labels", True) else None)
    ink.ball(*setter_at, du=0.4, dv=-0.4)
    return name, tag


# ------------------------------------------------------------------ tennis (server on the left half)
def tennis(ink, rng, L, Wd):
    """Server on the left baseline. Dashed = the ball's flight (hit to bounce), solid = a player moving."""
    s = rng.choice((1, -1))
    sw = 8.23 / 2                                                # singles sidelines
    svc = 6.4                                                    # service line, from the net
    hb = L / 2                                                   # baseline
    name = rng.choice(["Serve and Volley", "Wide Serve, Forehand Winner", "Inside-Out Forehand", "Serve to the T"])
    srv = (-hb - 0.3, 0.9 * s)                                   # right of the centre mark: serves into the deuce box
    wide = (svc - 1.0, -(sw - 0.5) * s)
    tee = (svc - 0.5, -0.4 * s)
    rec0 = (hb + 0.6, -2.6 * s)

    def shot(a, b):
        ink.run([a, b], kind="dashed", smooth=False, end_gap=0)
    if name == "Serve and Volley":
        shot(srv, wide)
        rec1 = (hb - 0.2, -(sw + 0.9) * s)
        ink.run([rec0, rec1])
        shot(rec1, (-3.6, -1.2 * s))                             # the return, dipping at the server's feet
        net = (-3.0, -0.8 * s)
        ink.run([srv, (-svc - 0.5, 0.2 * s), net])               # server follows the serve to the net
        shot(net, (hb - 2.5, 3.4 * s))                           # volley into the open court
        me, them = net, rec1
    elif name == "Wide Serve, Forehand Winner":
        shot(srv, wide)
        rec1 = (hb - 0.2, -(sw + 1.1) * s)
        ink.run([rec0, rec1])
        mid = (-hb + 2.2, 0.0)
        shot(rec1, mid)                                           # a neutral return down the middle
        me = (-hb + 0.9, 0.5 * s)
        ink.run([srv, me])
        shot(me, (hb - 2.0, (sw - 0.6) * s))                     # forehand into the open court
        them = rec1
    elif name == "Inside-Out Forehand":
        shot(srv, tee)
        rec1 = (hb + 0.4, -0.6 * s)
        ink.run([rec0, rec1])
        bh = (-hb + 1.8, -2.9 * s)
        shot(rec1, bh)                                            # the return to the server's backhand corner
        me = (-hb + 0.7, -3.6 * s)
        ink.run([srv, (-hb + 0.2, -1.5 * s), me])                # run around the backhand
        shot(me, (hb - 2.2, -(sw - 0.7) * s))                    # inside-out forehand, crosscourt
        them = rec1
    else:                                                       # serve to the T, short return, put-away
        shot(srv, tee)
        rec1 = (hb + 0.3, -0.5 * s)
        ink.run([rec0, rec1])
        short = (-svc + 0.8, 0.6 * s)
        shot(rec1, short)
        me = (-svc + 0.2, 0.3 * s)
        ink.run([srv, me])
        shot(me, (hb - 1.8, (sw - 0.8) * s))
        them = rec1
    ink.o(*me)
    ink.x(*them)
    ink.ball(*srv, du=0.5, dv=-0.5)
    return name, "singles"


PLAYERS = {"football": football, "basketball": basketball, "soccer": soccer, "hockey": hockey, "volleyball": volleyball,
           "tennis": tennis}


def draw(f, rng, sport, L, Wd, look, size):
    """Draw a real play on field f. Returns (play name, formation or detail)."""
    cap = {"football": 0.6 * Y, "basketball": 0.5, "soccer": 1.6, "hockey": 0.9, "volleyball": 0.5, "tennis": 0.6}[sport]
    if not look.get("field") and isinstance(look.get(sport), tuple):     # realistic look: grass, wood, ice
        from .core import luminance
        if luminance(look[sport][0]) > 0.6:                  # white ice: dark ink so the play shows
            look = dict(look, arrow="#1F2937", o="#C62828", x="#1E3A8A", hot="#C62828", ball="#111111")
    ink = Ink(f, look, size, cap)
    if not look.get("field") and isinstance(look.get(sport), tuple):
        ink.surface = look[sport][0]
    return PLAYERS[sport](ink, rng, L, Wd)
