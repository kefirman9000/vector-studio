"""Long-limbed figures (attached to the Character styles category): giant bodies, tiny heads, no faces. Every limb keeps its
length and bends at a real joint, so a pose can be nudged at random and still hold together. Clothes, shoes, hair, props and
the scene are picked to go with the pose."""
import math

import pyclipper as pc

from . import retro3d  # noqa: F401  (loads first)
from .core import Doc, Shape, luminance, mix
from .overprint import _clip, _polys, _to_path, _union
from .profiles import AND, SUB, _curve, _ell

STYLES = {"long_limbs": "Long-limbed figures in motion"}

#        page, floor, shirt, trousers, accent, hair
LOOKS = [("#0F4C5C", "#0B3A47", "#FB8B7A", "#FFB703", "#FFF3DC", "#1B1B2F"), ("#FF5B50", "#E0463E", "#FFE9D2", "#3B212D", "#F7B32B", "#24121A"), ("#2F2A6B", "#241F55", "#FFE8C8", "#FF8FA3", "#5DD9C1", "#15122E"),
         ("#BFE3E0", "#A3D0CC", "#E4572E", "#2B2D42", "#FFF8EA", "#2B2D42"), ("#F6C945", "#E8B52C", "#FFF6E3", "#1F3A5F", "#E4572E", "#1A2338"), ("#F3E9DC", "#E3D3BE", "#1E6F5C", "#F29559", "#23314A", "#3A2218"),
         ("#FFB3C1", "#F797AA", "#5A189A", "#FFF0D0", "#FF5400", "#2A0E45"), ("#E9F0F7", "#CFDDEA", "#E63946", "#1D3557", "#F4A261", "#14213D"), ("#CDE7B0", "#B2D48E", "#264653", "#F4F1DE", "#E76F51", "#2A1B18"),
         ("#1D2B4F", "#152042", "#F4A261", "#E9ECF5", "#E76F51", "#0C1226"), ("#F7D9C4", "#EFC3A4", "#3D5A80", "#EE6C4D", "#293241", "#4A2511"), ("#D9CCF2", "#C3B1E8", "#FF7F51", "#32246B", "#FFE066", "#22183F")]
SKIN = ["#FFD9C0", "#F2BC94", "#D99A6C", "#B87546", "#8A5232", "#5C3420"]
ARM, LEG, G, A = (2.25, 2.15), (2.85, 2.8), 5.0, 4.36                # limb lengths, the floor, and the ankle of a standing foot

# hip, shoulder, near arm, far arm, near leg, far leg. A limb is (target x, y, bend) or ((joint), (end)); a leg adds the angle of the foot
POSES = {
    "walking": dict(H=(0, -.75), S=(.4, -3.4), na=(-1.9, -.7, 1), fa=(2.6, -1.5, 1), nl=(2.35, A, -1, 0), fl=(-2.7, 3.95, -1, 42), props=("bag", "umbrella", "none", "coffee")),
    "running": dict(H=(0, -.1), S=(1.15, -2.5), na=(-1.7, -1.1, 1), fa=(4.0, -3.0, 1), nl=(2.2, 2.75, -1, 12), fl=(-4.7, 2.3, -1, 78), air=1, props=("none", "none", "kite")),
    "leaping": dict(H=(0, .1), S=(.35, -2.6), na=(3.5, -4.9, 1), fa=(-3.0, -4.7, -1), nl=(5.0, 1.0, -1, -12), fl=(-4.9, 1.7, -1, 112), air=1, props=("scarf", "none", "star")),
    "dancing": dict(H=(-.1, -.5), S=(-.5, -3.2), na=(2.9, -4.7, -1), fa=(-3.7, -1.5, 1), nl=(2.7, 1.2, -1, 58), fl=(-.6, A, -1, 0), props=("notes", "none", "scarf")),
    "stretching in a lunge": dict(H=(-.6, 1.5), S=(-.2, -1.25), na=(4.0, -1.35, 1), fa=(-4.4, -1.6, -1), nl=(3.0, A, -1, 0), fl=(-5.4, 4.15, -1, 28), props=("mat", "none")),
    "balancing on one leg": dict(H=(0, -.95), S=(0, -3.65), na=(.2, -7.3, 1), fa=(-.2, -7.3, -1), wide=1, nl=((2.55, .5), (.45, 1.75), 72), fl=(-.05, A, -1, 0), props=("mat", "none")),
    "sitting and hugging the knees": dict(H=(-1.6, 3.95), S=(-1.0, 1.2), na=(1.75, 2.5, 1), fa=(2.1, 2.3, 1), nl=(1.7, A, -1, 0), fl=(2.25, A, -1, 0), tilt=22, sit=1, props=("cat", "plant", "mug")),
    "leaning back": dict(H=(-.9, 3.95), S=(-2.1, 1.45), na=((-3.9, 2.6), (-4.0, 4.55)), fa=(1.2, 1.25, 1), nl=(2.3, A, -1, 0), fl=((1.7, 3.3), (4.4, 4.15), -48), tilt=-14, sit=1, flat=1, props=("plant", "drink", "cat")),
    "meditating": dict(H=(0, 3.85), S=(0, 1.05), na=((2.05, 2.35), (2.85, 3.75)), fa=((-2.05, 2.35), (-2.85, 3.75)), nl=((3.1, 4.05), (.1, 4.45), 182), fl=((-3.1, 4.05), (-.2, 4.3), 0), sit=1, front=1, wide=1, props=("mat", "halo", "plant")),
    "tending a plant": dict(H=(-.9, 1.9), S=(.5, -.5), na=(3.3, 1.5, 1), fa=(3.7, .6, 1), nl=((-.4, 4.35), (-3.1, 4.5), 168), fl=(1.9, A, -1, 0), tilt=16, props=("bigplant",)),
    "carrying a giant ball": dict(H=(0, -.75), S=(.05, -3.45), na=(1.75, -6.5, 1), fa=(-1.65, -6.5, -1), wide=1, nl=(1.5, A, -1, 0), fl=(-1.5, 4.2, -1, 18), props=("globe",)),
    "lying down with a book": dict(H=(.7, 4.0), S=(-2.05, 3.25), na=((-.55, 2.75), (-.35, .85)), fa=((-.25, 2.55), (.1, .75)), nl=(3.6, A, -1, 0), fl=((3.0, 1.85), (5.3, 2.75), -12), tilt=-62, sit=1, props=("book",)),
    "doing a handstand": dict(H=(.15, -1.95), S=(-.1, .7), na=(1.15, 4.62, -1), fa=(-1.35, 4.62, 1), wide=1.7, nl=(3.4, -5.6, -1, -150), fl=(-2.3, -6.6, 1, -95), flat=2, props=("none", "mat")),
    "folding forward": dict(H=(-1.1, -.85), S=(1.35, .15), na=(1.55, 4.3, 1), fa=(2.15, 4.25, 1), nl=(-.7, A, -1, 0), fl=(-1.55, A, -1, 0), tilt=125, flat=1, props=("mat", "cat", "plant")),
    "flying": dict(H=(-.9, .1), S=(1.7, -.75), na=(-1.7, 1.3, 1), fa=(5.8, -1.9, 1), nl=(-6.2, 1.1, -1, 160), fl=(-5.9, -.6, -1, 165), tilt=38, air=2, props=("clouds",)),
    "skateboarding": dict(H=(-.5, .75), S=(.6, -1.8), na=(-2.7, -2.7, -1), fa=(4.2, -2.7, 1), nl=(1.6, 3.72, -1, 0), fl=(-2.0, 3.72, -1, 0), props=("board",)),
    "waving": dict(H=(0, -.95), S=(-.3, -3.6), na=(2.6, -6.3, 1), fa=(-1.05, -1.2, 1), nl=(1.0, A, -1, 0), fl=(-1.2, A, -1, 0), props=("bag", "dog", "none")),
    "reaching for the moon": dict(H=(-.2, -.75), S=(.35, -3.45), na=(2.6, -7.0, 1), fa=(-2.5, -1.8, 1), nl=(.5, A, -1, 0), fl=(-2.6, 3.7, -1, 50), props=("moon",)),
}


def _ik(R, limb, ln):
    """Root, target, which way to bend -> joint and end, at fixed lengths."""
    if isinstance(limb[0], tuple):
        return limb[0], limb[1]
    x, y, s = limb[:3]
    a, b = ln
    d = math.hypot(x - R[0], y - R[1])
    t = math.atan2(y - R[1], x - R[0])
    d2 = min(d, (a + b) * 0.985)
    f = math.acos(max(-1, min(1, (a * a + d2 * d2 - b * b) / (2 * a * d2))))
    return (R[0] + a * math.cos(t + s * f), R[1] + a * math.sin(t + s * f)), (R[0] + d2 * math.cos(t), R[1] + d2 * math.sin(t))


class _Tube:
    """A limb: a soft path with a width along it. Any stretch of it can be cut out, straight across, as sleeves and hems are."""

    def __init__(self, pts, ws, soft=7):
        P = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            P += [(x0 + (x1 - x0) * q / 24, y0 + (y1 - y0) * q / 24) for q in range(24)]
        P.append(pts[-1])
        for _ in range(soft * 6):                                     # round the joint off, the ends stay where they are
            P = [P[0]] + [((P[i - 1][0] + 2 * P[i][0] + P[i + 1][0]) / 4, (P[i - 1][1] + 2 * P[i][1] + P[i + 1][1]) / 4) for i in range(1, len(P) - 1)] + [P[-1]]
        self.P, self.ws = P, ws
        self.n = len(P) - 1
        self.len = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:]))

    def at(self, t):
        f = max(0, min(self.n, t * self.n))
        i = min(self.n - 1, int(f))
        f -= i
        (x0, y0), (x1, y1) = self.P[i], self.P[i + 1]
        a, b = self.P[max(0, i - 1)], self.P[min(self.n, i + 2)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, (b[0] - a[0]) / d, (b[1] - a[1]) / d

    def w(self, t, grow=0.0):
        k = t * (len(self.ws) - 1)
        i = min(len(self.ws) - 2, int(k))
        return self.ws[i] + (self.ws[i + 1] - self.ws[i]) * (k - i) + grow

    def cut(self, t0=0.0, t1=1.0, grow=0.0, r0=False, r1=False, bow=0.0):
        """The piece from t0 to t1 as polygons; r0/r1: round ends; bow: a hem curving round the limb."""
        m = max(2, int((t1 - t0) * 44))
        T = [t0 + (t1 - t0) * i / m for i in range(m + 1)]
        L, R = [], []
        for t in T:
            x, y, dx, dy = self.at(t)
            h = self.w(t, grow) / 2
            L.append((x - dy * h, y + dx * h))
            R.append((x + dy * h, y - dx * h))
        out = [[L[i], L[i + 1], R[i + 1], R[i]] for i in range(m)]
        for i in range(0, m + 1, 2):                                    # fills the tight inside of a bend
            if 0 < i < m:
                x, y, _, _ = self.at(T[i])
                h = self.w(T[i], grow) / 2
                e = min(h, min(T[i] - t0, t1 - T[i]) * self.len * 0.9)
                if e > 0.08:
                    out.append(_ell(x, y, e, e, n=24))
        for on, t in ((r0, t0), (r1, t1)):
            if on:
                x, y, _, _ = self.at(t)
                out.append(_ell(x, y, self.w(t, grow) / 2, self.w(t, grow) / 2, n=40))
        if bow:
            x, y, dx, dy = self.at(t1)
            h = self.w(t1, grow) / 2
            out.append(_ell(x, y, bow, h, tilt=math.atan2(dy, dx), n=36))
        return out


def long_limbs(rng, W, H, pal=None):
    bg, floor, shirt, pants, acc, hair = rng.choice(LOOKS)
    skin = rng.choice([s for s in SKIN if abs(luminance(s) - luminance(bg)) > 0.05 and abs(luminance(s) - luminance(shirt)) > 0.035 and abs(luminance(s) - luminance(pants)) > 0.02] or SKIN)
    if rng.random() < 0.3 and abs(luminance(acc) - luminance(bg)) > 0.05:
        shirt, acc = acc, shirt
    if abs(luminance(hair) - luminance(bg)) < 0.02:
        hair = rng.choice([acc, "#D9793B", "#F1C27D"])
    if abs(luminance(hair) - luminance(skin)) < 0.02:
        hair = acc if abs(luminance(acc) - luminance(skin)) > 0.05 else "#1B1420"
    dk = lambda c, f=0.2: mix(c, mix(bg, "#120A24", 0.75), f)           # the far side of the body, a tone deeper
    name = rng.choice(list(POSES))
    p = POSES[name]
    fl = rng.choice((1, -1))
    j = 0.0 if p.get("front") or name == "balancing on one leg" else 0.22
    J = lambda q, f=1.0: (q[0] + rng.uniform(-j, j) * f, q[1] + rng.uniform(-j, j) * f)
    Hp, S = p["H"], J(p["S"], 0.6)

    def limb(q, free=True):
        if isinstance(q[0], tuple):
            return q
        return (*(J(q) if free else (q[0] + rng.uniform(-j, j), q[1])), *q[2:])
    grounded = lambda q: not p.get("air") and q[-1] in (0, 18) and not isinstance(q[0], tuple)
    wd = 0.42 * p.get("wide", 0)
    SN, SF = ((S[0] + wd, S[1] + 0.12), (S[0] - wd, S[1] + 0.12)) if wd else (S, S)
    na = _ik(SN, limb(p["na"], not p.get("flat")), ARM)
    fa = _ik(SF, limb(p["fa"], not p.get("flat")), ARM)
    ql, qf = p["nl"], p["fl"]
    nl, ff = _ik(Hp, limb(ql, not grounded(ql)), LEG), _ik(Hp, limb(qf, not grounded(qf)), LEG)
    prop = rng.choice(p["props"])
    # how much room it all takes
    X = [q[0] for q in (Hp, S, *na, *fa, *nl, *ff)]
    Y = [q[1] for q in (Hp, S, *na, *fa, *nl, *ff)]
    ax, ay = S[0] - Hp[0], S[1] - Hp[1]
    L = math.hypot(ax, ay)
    tilt = math.radians(p.get("tilt", 0) + (0 if p.get("tilt") else rng.uniform(-8, 12))) if name != "doing a handstand" else math.pi
    # the neck follows the spine, the head follows the tilt
    ux, uy = math.sin(tilt * 0.6), -math.cos(tilt * 0.6)
    if name == "doing a handstand":
        ux, uy = 0.12, 1.0
    if name == "flying":
        ux, uy = 0.75, -0.66
    hx, hy = S[0] + ux * 1.62 + ax / L * 0.12, S[1] + uy * 1.62 + ay / L * 0.12
    x0, x1, y0, y1 = min(X + [hx]) - 1.35, max(X + [hx]) + 1.55, min(Y + [hy]) - 1.15, max(Y) + 0.75
    if prop == "globe":
        y0 -= 3.1
    if prop in ("bigplant",):
        x1 = max(x1, 7.2)
    if prop in ("umbrella", "moon"):
        y0 -= 1.6
    air = p.get("air", 0)
    if air != 2:
        y1 = G + 0.55 if not air else G + 1.1
    k = min(W * 0.9 / (x1 - x0), H * 0.88 / (y1 - y0))
    k = min(k, min(W, H) / 9.2)
    ox = W / 2 - fl * k * (x0 + x1) / 2
    oy = H * 0.955 - k * y1 if air != 2 and W > H * 0.62 else H / 2 - k * (y0 + y1) / 2
    doc = Doc(W, H, bg)
    for n in ("Background", "Figure"):
        doc.layer(n)
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    T = lambda q: [(ox + fl * x * k, oy + y * k) for x, y in q]
    P = lambda q: _union(_polys([T(c) for c in q]))

    def put(Q, c, inside=None, layer="Figure"):
        if Q and isinstance(Q[0][0], tuple):
            Q = P(Q)
        Q = _clip(Q, page, AND)
        if inside is not None:
            Q = _clip(Q, inside, AND) if inside else []
        if Q:
            doc.add(layer, Shape(evenodd=True, path=_to_path(Q), fill=c))
        return Q
    back = lambda Q, c, inside=None: put(Q, c, inside, "Background")
    ux0, ux1 = (0 - ox) / k * fl, (W - ox) / k * fl                      # the page in body units
    uL, uR = min(ux0, ux1), max(ux0, ux1)
    uT = -oy / k
    soft = mix(bg, "#FFFFFF" if luminance(bg) < 0.45 else floor, 0.12 if luminance(bg) < 0.45 else 0.55)
    mid = (x0 + x1) / 2
    # ------------------------------------------------------------ the scene
    scene = rng.choice(["disc", "disc", "arch", "window", "hills", "leaves", "blocks"]) if air != 2 else "sky"
    if scene == "disc":
        r = rng.uniform(3.3, 4.6)
        back([_ell(mid + rng.uniform(-1.4, 1.4), min(G - r * 0.9, (y0 + G) / 2), r, r, n=130)], soft)
    elif scene == "arch":
        r, t = rng.uniform(3.0, 4.0), max(uT + 1, y0 + 0.4)
        back([[(mid - r, G)] + _ell(mid, t + r, r, r, math.pi, 2 * math.pi, n=90) + [(mid + r, G)]], soft)
    elif scene == "window":
        a, b, t = mid - 3.6, mid + 3.6, max(uT + 0.8, y0)
        back([[(a, t), (b, t), (b, G - 2.4), (a, G - 2.4)]], soft)
        for q in ([(mid - 0.09, t), (mid + 0.09, t), (mid + 0.09, G - 2.4), (mid - 0.09, G - 2.4)], [(a, (t + G - 2.4) / 2 - 0.09), (b, (t + G - 2.4) / 2 - 0.09), (b, (t + G - 2.4) / 2 + 0.09), (a, (t + G - 2.4) / 2 + 0.09)]):
            back([q], bg)
    elif scene == "hills":
        for q in range(3):
            back([_ell(uL + (uR - uL) * (0.12 + 0.38 * q), G + 1.2, (uR - uL) * 0.27, rng.uniform(2.6, 4.6), n=90)], mix(soft, floor, 0.2 * q))
        back([_ell(mid + rng.choice([-1, 1]) * 3.6, uT + 2.6, 1.1, 1.1, n=70)], mix(bg, acc, 0.55))
    elif scene == "blocks":
        back([[(uL, uT - 1), (mid + rng.uniform(-1, 1), uT - 1), (mid - rng.uniform(1, 3), G), (uL, G)]], soft)
    elif scene == "sky":
        back([_ell(mid - 1.5, -0.4, 4.4, 4.4, n=130)], soft)

    def leaf(x, y, a, ln, w, c, layer="Background"):
        t = _Tube([(x, y), (x + math.cos(a) * ln * 0.5, y + math.sin(a) * ln * 0.5), (x + math.cos(a + 0.35 * (1 if math.cos(a) > 0 else -1)) * ln, y + math.sin(a + 0.35 * (1 if math.cos(a) > 0 else -1)) * ln)], (0.06, w, w * 0.9, 0.04), 3)
        put(t.cut(), c, None, layer)

    def pot(x, s=1.0, n=7, layer="Background", big=False):
        c = acc if abs(luminance(acc) - luminance(bg)) > 0.04 else shirt
        lc = [mix("#1F7A5A", bg, 0.12), mix("#2F9E77", bg, 0.1)] if luminance(bg) > 0.12 else ["#2FA37C", "#57C79B"]
        y = G - 1.15 * s
        for q in range(n):
            a = -math.pi / 2 + (q - (n - 1) / 2) * (1.9 / n) + rng.uniform(-0.08, 0.08)
            leaf(x, y, a, s * rng.uniform(1.7, 2.5) * (1.45 if big else 1), 0.55 * s, lc[q % 2], layer)
        put([[(x - 0.72 * s, y), (x + 0.72 * s, y), (x + 0.52 * s, G), (x - 0.52 * s, G)]], c, None, layer)
        put([[(x - 0.82 * s, y - 0.05), (x + 0.82 * s, y - 0.05), (x + 0.8 * s, y + 0.3 * s), (x - 0.8 * s, y + 0.3 * s)]], mix(c, "#120A24", 0.16), None, layer)
    if air != 2:
        back([[(uL - 1, G), (uR + 1, G), (uR + 1, G + 60), (uL - 1, G + 60)]], floor)
        sx = [q[0] for q in (nl[1], ff[1])] + ([Hp[0]] if p.get("sit") else []) + ([na[1][0], fa[1][0]] if p.get("flat") else [])
        if not air:                                                      # one soft shadow that ties the feet to the floor
            back([_ell((min(sx) + max(sx)) / 2 + 0.3, G + 0.05, (max(sx) - min(sx)) / 2 + 1.5, 0.3, n=80)], mix(floor, "#120A24", 0.2))
        else:
            back([_ell(Hp[0], G + 0.5, 2.6, 0.26, n=80)], mix(floor, "#120A24", 0.2))
    if scene == "leaves":
        for sd in (-1, 1):
            bx = (uL if sd < 0 else uR)
            for q in range(5):
                leaf(bx + sd * 0.2, G + 0.3, -math.pi / 2 - sd * (0.1 + q * 0.27), rng.uniform(3.2, 5.6), rng.uniform(0.8, 1.2), mix(soft, floor, 0.25 * (q % 2)))
            back([[(uL - 1, G), (uR + 1, G), (uR + 1, G + 60), (uL - 1, G + 60)]], floor)
    if prop == "mat":
        back([[(x0 - 0.1, G - 0.02), (x1 + 0.1, G - 0.02), (x1 + 0.4, G + 0.34), (x0 - 0.4, G + 0.34)]], mix(acc, floor, 0.25))
    elif prop == "halo":
        back([_ell(hx, hy + 0.1, 2.0, 2.0, n=90)], mix(bg, acc, 0.6))
        back([_ell(hx, hy + 0.1, 1.6, 1.6, n=90)], mix(bg, acc, 0.35))
    elif prop == "clouds":
        for cx, cy, s in ((x0 + 0.8, y1 + 1.3, 1.1), (x1 - 0.6, y0 - 0.6, 0.85), (mid + 0.5, y1 + 2.4, 1.35), (x0 + 2.0, y0 - 1.6, 0.7)):
            back([_ell(cx + a * s, cy + b * s, r * s, r * s, n=50) for a, b, r in ((-1.1, 0.12, 0.55), (-0.35, -0.2, 0.8), (0.5, -0.05, 0.7), (1.15, 0.18, 0.48))] + [[(cx - 1.2 * s, cy + 0.1 * s), (cx + 1.2 * s, cy + 0.1 * s), (cx + 1.2 * s, cy + 0.66 * s), (cx - 1.2 * s, cy + 0.66 * s)]], mix(bg, "#FFFFFF", 0.75))
    elif prop == "plant":
        pot(uL + 1.7 if x0 - uL > uR - x1 else uR - 1.7, 1.0)
    elif prop == "notes":
        for q in range(4):
            a, b = x0 + (x1 - x0) * rng.choice([0.02, 0.1, 0.9, 0.98]), y0 + 0.8 + q * 1.5
            back([_ell(a, b, 0.3, 0.22, tilt=-0.35, n=30), [(a + 0.2, b - 1.1), (a + 0.3, b - 1.1), (a + 0.3, b), (a + 0.2, b)], [(a + 0.2, b - 1.1), (a + 0.72, b - 0.85), (a + 0.72, b - 0.6), (a + 0.2, b - 0.85)]], mix(bg, acc, 0.75))
    # ------------------------------------------------------------ clothes
    cutl = rng.choice(["wide", "slim", "flare", "shorts", "crop"])
    lw = {"wide": (1.75, 1.6, 1.5), "slim": (1.7, 1.3, 0.92), "flare": (1.65, 1.15, 1.55), "shorts": (1.75, 1.7, 1.6), "crop": (1.72, 1.45, 1.25)}[cutl]
    hem = {"wide": 0.93, "slim": 0.93, "flare": 0.95, "shorts": 0.4, "crop": 0.74}[cutl]
    slv = rng.choice(["long", "long", "tee", "rolled", "wide"])
    aw = {"long": (1.32, 1.02, 0.78), "tee": (1.4, 1.35, 1.3), "rolled": (1.35, 1.1, 1.0), "wide": (1.32, 1.25, 1.45)}[slv]
    cuff = {"long": 0.93, "tee": 0.36, "rolled": 0.6, "wide": 0.86}[slv]
    fab = rng.choice(["plain", "stripes", "stripes", "dots", "block"])
    lfab = rng.choice(["plain", "plain", "side", "checks"]) if not p.get("front") else "plain"
    s2 = acc if abs(luminance(acc) - luminance(shirt)) > 0.06 else mix(shirt, pants, 0.6)
    shoe = rng.choice([c for c in (acc, shirt, "#FFFFFF", hair) if abs(luminance(c) - luminance(pants)) > 0.04 and abs(luminance(c) - luminance(floor)) > 0.02] or [acc])
    sole = "#FFFFFF" if luminance(shoe) < 0.6 else dk(shoe, 0.45)

    def pattern(tube, base, second, t0, t1, far, kind, Q):
        """Stripes and dots run round the limb, not across the page."""
        c = dk(second) if far else second
        if kind == "stripes":
            n = max(2, round((t1 - t0) * 11))
            for q in range(n):
                a = t0 + (t1 - t0) * (q + 0.5) / n
                put(tube.cut(a, a + (t1 - t0) / n * 0.42), c, Q)
        elif kind == "dots":
            n = max(2, round((t1 - t0) * 10))
            for q in range(n):
                x, y, dx, dy = tube.at(t0 + (t1 - t0) * (q + 0.5) / n)
                w = tube.w(t0 + (t1 - t0) * (q + 0.5) / n)
                put([_ell(x - dy * o * w, y + dx * o * w, 0.1, 0.1, n=20) for o in ((-0.33, 0, 0.33) if q % 2 else (-0.17, 0.17, 0.5, -0.5))], c, Q)
        elif kind == "block":
            put(tube.cut(t0 + (t1 - t0) * 0.62, t1), c, Q)

    def foot(end, ang, far, tube):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        R = lambda q: [(end[0] + x * ca - y * sa, end[1] + x * sa + y * ca) for x, y in q]
        c, s = (dk(shoe), dk(sole)) if far else (shoe, sole)
        up = _curve((-0.42, -0.42), ((-0.5, -0.1), (-0.52, 0.2), (-0.5, 0.5)), (1.42, 0.5), ((1.5, 0.12), (1.15, 0.02), (0.92, -0.02)), ((0.62, -0.08), (0.46, -0.2), (0.4, -0.42)))
        put([R(up)], c)
        put([R([(-0.54, 0.46), (1.46, 0.46), (1.44, 0.62), (1.3, 0.66), (-0.44, 0.66), (-0.54, 0.6)])], s)
        put([R([(0.42, -0.2), (0.56, -0.27), (0.76, 0.04), (0.62, 0.1)]), R([(0.68, -0.08), (0.82, -0.13), (1.0, 0.1), (0.86, 0.16)])], s)

    def leg(q, ang, far):
        t = _Tube([Hp, q[0], q[1]], lw)
        sk = _Tube([Hp, q[0], q[1]], (1.1, 0.86, 0.5))
        put(sk.cut(0.3, 1, r1=True), dk(skin) if far else skin)
        if hem > 0.9 and rng_sock:
            put(sk.cut(0.86, 0.985, 0.08), dk(acc) if far else acc)
        foot(q[1], ang, far, t)
        c = dk(pants, 0.26) if far else pants
        Q = put(t.cut(0, hem, r0=True, bow=0.1), c)
        if lfab == "side" and not far:
            for off in (0.0,):
                put([[(x - dy * w * 0.16, y + dx * w * 0.16) for x, y, dx, dy, w in ((*t.at(z / 30 * hem), t.w(z / 30 * hem)) for z in range(31))] +
                     [(x + dy * w * 0.0, y - dx * w * 0.0) for x, y, dx, dy, w in ((*t.at(z / 30 * hem), t.w(z / 30 * hem)) for z in range(30, -1, -1))]], mix(pants, acc, 0.85), Q)
        elif lfab == "checks":
            pattern(t, pants, mix(pants, acc, 0.35), 0.0, hem, far, "stripes", Q)
        return Q

    def hand(end, a, far, kind):
        """A simple hand: open, relaxed, gripping, or flat on the floor."""
        ca, sa = math.cos(a), math.sin(a)
        R = lambda q: [(end[0] + x * ca - y * sa * sd, end[1] + x * sa + y * ca * sd) for x, y in q]
        sd = -1 if far else 1
        c = dk(skin) if far else skin
        if kind == "grip":
            put([R(_ell(0.22, 0, 0.42, 0.4, n=40))], c)
            return
        spread, ln = {"open": (0.2, 0.62), "relaxed": (0.05, 0.56), "flat": (0.1, 0.55)}[kind]
        curl = {"open": 0.0, "relaxed": 0.35, "flat": 0.0}[kind]
        q = [_ell(0.24, 0, 0.42, 0.36, n=40)]
        for z in range(4):
            o = (z - 1.5)
            b = o * spread + curl * 0.5
            x, y = 0.45, o * 0.185
            f = _Tube([(x, y), (x + math.cos(b) * ln * 0.55, y + math.sin(b) * ln * 0.55), (x + math.cos(b) * ln * 0.55 + math.cos(b + curl) * ln * (0.5, 0.6, 0.55, 0.38)[z], y + math.sin(b) * ln * 0.55 + math.sin(b + curl) * ln * (0.5, 0.6, 0.55, 0.38)[z])], (0.19, 0.19, 0.17), 2)
            q += f.cut(r0=True, r1=True)
        b = -0.95 if kind == "open" else -0.5
        f = _Tube([(0.05, -0.2), (0.05 + math.cos(b) * 0.4, -0.2 + math.sin(b) * 0.4), (0.05 + math.cos(b) * 0.4 + math.cos(b + 0.45) * 0.28, -0.2 + math.sin(b) * 0.4 + math.sin(b + 0.45) * 0.28)], (0.24, 0.22, 0.18), 2)
        put([R(c_) for c_ in q + f.cut(r0=True, r1=True)], c)

    def arm(q, far, kind, ha=None):
        R0 = SF if far else SN
        t = _Tube([R0, q[0], q[1]], aw)
        sk = _Tube([R0, q[0], q[1]], (0.95, 0.7, 0.48))
        x, y, dx, dy = sk.at(1)
        put(sk.cut(0.2, 1, r1=True), dk(skin) if far else skin)
        hand(q[1], math.atan2(dy, dx) if ha is None else ha, far, kind)
        c = dk(shirt, 0.24) if far else shirt
        Q = put(t.cut(0, cuff, r0=True, bow=0.08), c)
        if fab != "block":
            pattern(t, shirt, s2, 0.16, cuff, far, fab, Q)
        else:
            pattern(t, shirt, s2, 0.1, cuff, far, fab, Q)
        return t, Q
    rng_sock = rng.random() < 0.6
    flat = p.get("flat")
    kinds = ["open", "relaxed"]
    hf = "flat" if flat else ("grip" if prop in ("book", "globe") else rng.choice(kinds))
    hn = "flat" if flat else ("grip" if prop in ("book", "globe", "umbrella", "kite", "coffee", "bigplant") else rng.choice(kinds))
    if name in ("waving", "reaching for the moon", "leaping"):
        hn = "open"
    if name.startswith("sitting"):
        hf = hn = "relaxed"
    if name == "leaning back":
        hf = "relaxed"
    if name == "meditating":
        hf = hn = "relaxed"
    dirn = fl                                                          # the page direction the hand faces
    # ------------------------------------------------------------ far side, then near side
    ang_n, ang_f = ql[-1], qf[-1]
    flat_a = 0.0 if flat else None
    if prop == "book":
        bk = [(-0.95, -0.35), (1.35, -0.75), (1.35, 0.75), (-0.95, 1.05)]
    if prop == "globe":
        gx, gy = (na[1][0] + fa[1][0]) / 2, min(na[1][1], fa[1][1]) - 1.55
        B = put([_ell(gx, gy, 2.15, 2.15, n=120)], acc)
        w = rng.choice(["stripes", "segments", "dots"])
        c2 = mix(acc, pants, 0.8) if abs(luminance(acc) - luminance(pants)) > 0.05 else shirt
        if w == "stripes":
            put([[(gx - 3, gy - 1.5 + q * 0.9), (gx + 3, gy - 1.2 + q * 0.9), (gx + 3, gy - 0.8 + q * 0.9), (gx - 3, gy - 1.1 + q * 0.9)] for q in range(4)], c2, B)
        elif w == "segments":
            put([[(gx, gy)] + _ell(gx, gy, 2.3, 2.3, q * math.pi / 3, (q + 0.5) * math.pi / 3, n=16) for q in range(6)], c2, B)
        else:
            put([_ell(gx + a * 0.75 + (b % 2) * 0.37, gy + b * 0.62, 0.17, 0.17, n=20) for a in range(-3, 4) for b in range(-3, 4)], c2, B)
    if prop == "moon":
        mx, my = na[1][0] + 1.3, na[1][1] - 1.1
        put(_clip(P([_ell(mx, my, 1.25, 1.25, n=90)]), P([_ell(mx + 0.55, my - 0.32, 1.05, 1.05, n=90)]), SUB), acc if luminance(acc) > 0.4 else "#FFF1C2")
    arm(fa, True, hf, flat_a if name != "leaning back" else None)
    if p.get("front"):
        leg(ff, ang_f, True)
        Qn = None
    else:
        Qf = leg(ff, ang_f, True)
    # the torso ends in a straight hem over the trousers
    tb = _Tube([S, ((S[0] + Hp[0]) / 2 + (0.18 if ay < 0 else 0), (S[1] + Hp[1]) / 2), Hp], (1.62, 1.5, 1.62), 5)
    belly = P(_Tube([S, Hp], (1.4, 1.6), 1).cut(0.7, 1, r1=True))
    NL = leg(nl, ang_n, False)
    put(belly, pants)
    # head: a small skull with a nose to show where it looks, and hair. No face.
    a = tilt
    if name == "doing a handstand":
        a = math.pi - 0.15
    ca, sa = math.cos(a), math.sin(a)
    R = lambda q: [(hx + x * ca - y * sa, hy + x * sa + y * ca) for x, y in q]
    nk = _Tube([S, ((S[0] + hx) / 2, (S[1] + hy) / 2), (hx - 0.05 * ca, hy + 0.1)], (0.66, 0.5, 0.46), 3)
    hs = rng.choice(["bun", "bob", "afro", "crop", "tail", "beanie", "long", "cap"])
    if hs == "long" and not (0.6 < abs(a) and a > 0):
        put([R(_curve((-0.1, -0.5), ((-0.9, -0.5), (-0.85, 0.4), (-0.95, 1.5)), ((-0.5, 1.7), (-0.2, 1.4), (0.1, 0.9)), (0.1, -0.2)))], hair)
    if hs == "tail":
        wv = 0.25 if air else 0
        t = _Tube([R([(-0.45, -0.25)])[0], R([(-1.0, -0.15 - wv)])[0], R([(-1.25, 0.8 - 3 * wv)])[0]], (0.3, 0.48, 0.12), 3)
        put(t.cut(r0=True, r1=True), hair)
    if hs == "afro":
        put([R(_ell(-0.12, -0.2, 0.86, 0.82, n=60))], hair)
    put(nk.cut(), mix(skin, "#4A1030", 0.16))
    face = put([R(_curve((-0.5, 0.0), ((-0.55, -0.75), (0.5, -0.8), (0.52, -0.12)), (0.7, 0.12), (0.52, 0.2), ((0.52, 0.5), (0.35, 0.66), (0.1, 0.62)), ((-0.25, 0.58), (-0.48, 0.4), (-0.5, 0.0))))], skin)
    cap = _curve((0.5, -0.22), ((0.6, -0.85), (-0.72, -0.98), (-0.62, 0.12)), ((-0.5, 0.36), (-0.3, 0.3), (-0.26, 0.02)), ((-0.2, -0.2), (0.1, -0.3), (0.5, -0.22)))
    if hs in ("bun", "crop", "tail", "long"):
        put([R(cap)], hair)
        if hs == "bun":
            put([R(_ell(-0.42, -0.86, 0.3, 0.3, n=36))], hair)
    elif hs == "bob":
        put([R(_curve((0.5, -0.2), ((0.65, -0.95), (-0.8, -1.0), (-0.72, 0.1)), (-0.78, 0.66), (-0.12, 0.66), ((-0.02, 0.3), (-0.05, -0.05), (0.02, -0.2))))], hair)
    elif hs == "afro":
        put([R(_curve((0.42, -0.42), ((0.1, -0.35), (-0.15, -0.1), (-0.22, 0.25)), (-0.6, 0.2), ((-0.8, -0.8), (0.1, -1.0), (0.42, -0.42))))], hair)
    else:
        put([R(_curve((-0.2, 0.0), (-0.2, 0.3), ((-0.45, 0.35), (-0.6, 0.2), (-0.56, -0.2)), (-0.2, -0.2)))], hair)
        hc = acc if abs(luminance(acc) - luminance(bg)) > 0.04 and acc != shirt else pants
        put([R(_curve((0.56, -0.2), ((0.62, -1.02), (-0.7, -1.02), (-0.64, -0.12)), (0.56, -0.2)))], hc)
        if hs == "cap":
            put([R(_curve((0.4, -0.34), ((0.8, -0.36), (1.0, -0.3), (1.12, -0.16)), (0.4, -0.16)))], dk(hc, 0.25))
        else:
            put([R([(0.62, -0.36), (0.6, -0.14), (-0.68, -0.02), (-0.68, -0.26)])], dk(hc, 0.25))
            put([R(_ell(-0.06, -0.98, 0.19, 0.19, n=30))], dk(hc, 0.25))
    put([R(_ell(-0.14, 0.12, 0.1, 0.14, n=24))], mix(skin, "#4A1030", 0.2))
    B = put(tb.cut(0, 0.93, r0=True, bow=0.12), shirt)
    pattern(tb, shirt, s2, 0.12 if fab != "block" else 0.3, 0.93, False, fab, B)
    if prop == "bag":                                                    # a strap across the body and the bag behind the hip
        put(_Tube([(S[0] - 0.35, S[1] - 0.5), (Hp[0] - 0.75, Hp[1] - 0.1)], (0.17, 0.17), 1).cut(), dk(acc, 0.35), B)
        put([_curve((Hp[0] - 1.65, Hp[1] - 0.35), (Hp[0] - 0.35, Hp[1] - 0.35), (Hp[0] - 0.4, Hp[1] + 0.85), ((Hp[0] - 0.6, Hp[1] + 1.1), (Hp[0] - 1.4, Hp[1] + 1.1), (Hp[0] - 1.6, Hp[1] + 0.85)))], dk(acc, 0.15))
        put([[(Hp[0] - 1.65, Hp[1] - 0.35), (Hp[0] - 0.35, Hp[1] - 0.35), (Hp[0] - 0.4, Hp[1] + 0.2), (Hp[0] - 1.6, Hp[1] + 0.2)]], dk(acc, 0.4))
    if prop == "scarf":
        sc = acc if acc != shirt else pants
        d = -1
        t = _Tube([(S[0] - 0.1, S[1] - 0.75), (S[0] - 1.5, S[1] - 1.2), (S[0] - 2.4, S[1] - 0.4), (S[0] - 3.6, S[1] - 1.0)], (0.45, 0.55, 0.6, 0.75), 3)
        put(t.cut(), sc)
        put([_ell(S[0] + 0.05, S[1] - 0.72, 0.62, 0.34, tilt=0.2, n=40)], dk(sc, 0.15))
    if p.get("front"):
        put(P(_Tube([Hp, nl[0], nl[1]], lw).cut(0, hem, r0=True, bow=0.1)), pants)
    # the near arm drops a soft shadow on the body, so it reads as lying in front of it
    t = _Tube([SN, na[0], na[1]], aw)
    Sh = [[(x + 0.12, y + 0.24) for x, y in q] for q in t.cut(0.18, cuff)]
    if prop == "book":
        cx, cy = (na[1][0] + fa[1][0]) / 2 + 0.1, na[1][1] - 0.75
        put([[(cx + x, cy + y) for x, y in ((-1.25, -0.55), (0.0, -0.3), (0.0, 0.95), (-1.25, 0.7))]], acc if acc != shirt else pants)
        put([[(cx + x, cy + y) for x, y in ((0.0, -0.3), (1.25, -0.55), (1.25, 0.7), (0.0, 0.95))]], dk(acc if acc != shirt else pants, 0.25))
    put(Sh, dk(shirt, 0.3), B)
    if NL:
        put(Sh, dk(pants, 0.3), _clip(NL, B, SUB))
    x, y = na[1]
    if prop == "umbrella":
        put([[(x + 0.18, y + 0.5), (x + 0.32, y + 0.5), (x + 0.32, y0 + 1.6), (x + 0.18, y0 + 1.6)]], hair)
    if prop == "kite" and True:
        kx, ky = x0 + 0.4, y0 - 0.2
        put(_Tube([(x, y), ((x + kx) / 2, (y + ky) / 2 + 0.8), (kx, ky)], (0.05, 0.05), 4).cut(), mix(bg, hair, 0.6))
        put([[(kx, ky - 1.0), (kx + 0.8, ky), (kx, ky + 1.2), (kx - 0.8, ky)]], acc)
        put([[(kx, ky - 1.0), (kx + 0.8, ky), (kx, ky)], [(kx, ky + 1.2), (kx - 0.8, ky), (kx, ky)]], dk(acc, 0.25))
    arm(na, False, hn, flat_a if name != "leaning back" else math.pi)
    put(nk.cut(0.34, 0.56, 0.2), mix(shirt, "#120A24", 0.2) if fab != "plain" else s2)       # the collar
    # ------------------------------------------------------------ small things in front
    if prop == "board":
        put([_curve((-3.1, 4.1), ((-2.8, 4.45), (-2.6, 4.42), (-2.3, 4.42)), (2.8, 4.42), ((3.1, 4.42), (3.3, 4.45), (3.6, 4.1)), (3.75, 4.25), ((3.4, 4.68), (3.1, 4.66), (2.8, 4.66)), (-2.3, 4.66), ((-2.6, 4.66), (-2.9, 4.68), (-3.25, 4.25)))], acc if acc != shoe else shirt)
        put([_ell(a_, 4.8, 0.24, 0.24, n=36) for a_ in (-1.9, 2.4)], hair if abs(luminance(hair) - luminance(floor)) > 0.02 else "#FFFFFF")
    elif prop == "bigplant":
        pot(5.0, 1.35, 9, "Figure", big=False)
    elif prop in ("cat", "dog"):
        bx = (x1 + 0.7 if uR - x1 > 1.6 else x0 - 0.6) if prop == "cat" else (max(X) + 2.0 if uR - max(X) > 3 else min(X) - 1.6)
        c = hair if abs(luminance(hair) - luminance(bg)) > 0.05 else acc
        if prop == "cat":                                                  # sitting, seen from behind
            put([_ell(bx, G - 0.75, 0.62, 0.8, n=50), _ell(bx, G - 1.75, 0.45, 0.4, n=40), [(bx - 0.44, G - 1.8), (bx - 0.36, G - 2.4), (bx - 0.05, G - 2.05)], [(bx + 0.44, G - 1.8), (bx + 0.36, G - 2.4), (bx + 0.05, G - 2.05)]] +
                _Tube([(bx + 0.35, G - 0.15), (bx + 1.1, G - 0.2), (bx + 1.25, G - 0.95)], (0.22, 0.2, 0.16), 3).cut(r1=True), c)
        else:                                                              # a long low dog looking up
            put(_Tube([(bx - 1.0, G - 1.0), (bx + 1.0, G - 1.0)], (0.75, 0.8), 1).cut(r0=True, r1=True) + _Tube([(bx - 1.0, G - 1.0), (bx - 1.3, G - 1.75), (bx - 1.45, G - 1.95)], (0.6, 0.5, 0.5), 2).cut(r1=True) +
                [_ell(bx - 1.75, G - 1.95, 0.4, 0.2, n=30), _ell(bx - 1.2, G - 1.75, 0.2, 0.42, tilt=0.3, n=30)] + _Tube([(bx + 1.2, G - 1.1), (bx + 1.7, G - 1.6), (bx + 1.8, G - 2.1)], (0.22, 0.16, 0.1), 2).cut(r1=True) +
                [[(bx + d_ - 0.13, G - 0.9), (bx + d_ + 0.13, G - 0.9), (bx + d_ + 0.13, G + 0.05), (bx + d_ - 0.13, G + 0.05)] for d_ in (-1.1, -0.75, 0.8, 1.15)], c)
    elif prop in ("mug", "drink"):
        bx = max(nl[1][0], ff[1][0]) + 2.3
        put([[(bx - 0.32, G - 0.75), (bx + 0.32, G - 0.75), (bx + 0.27, G), (bx - 0.27, G)]], acc)
        if prop == "mug":
            put(_clip(P([_ell(bx + 0.38, G - 0.42, 0.24, 0.24, n=30)]), P([_ell(bx + 0.38, G - 0.42, 0.13, 0.13, n=30)]), SUB), acc)
        else:
            put([[(bx + 0.02, G - 0.75), (bx + 0.1, G - 0.75), (bx + 0.34, G - 1.35), (bx + 0.26, G - 1.38)]], hair)
    elif prop == "coffee":
        put([[(x - 0.02, y - 0.62), (x + 0.6, y - 0.62), (x + 0.52, y + 0.35), (x + 0.06, y + 0.35)], [(x - 0.07, y - 0.76), (x + 0.65, y - 0.76), (x + 0.65, y - 0.6), (x - 0.07, y - 0.6)]], acc if acc != shirt else "#FFFFFF")
    elif prop == "umbrella":
        cx, cy = x + 0.25, y0 + 2.7
        D = put([_ell(cx, cy, 3.0, 1.75, math.pi, 2 * math.pi, n=80)], acc)
        put([_ell(cx, cy, 1.35, 1.75, math.pi, 2 * math.pi, n=60)], dk(acc, 0.25), D)
        put([_ell(cx + (q - 1) * 2.0, cy + 0.02, 1.0, 0.3, math.pi, 2 * math.pi, n=40) for q in range(3)], bg if scene not in ("disc", "arch", "window", "blocks") else soft)
        put([[(cx - 0.07, cy - 2.1), (cx + 0.07, cy - 2.1), (cx + 0.07, cy - 1.7), (cx - 0.07, cy - 1.7)]], hair)
        hand(na[1], -math.pi / 2, False, "grip")
    elif prop == "star":
        sx, sy = na[1][0] + 0.9, na[1][1] - 1.2
        put([[(sx + (0.8 if q % 2 == 0 else 0.36) * math.cos(-math.pi / 2 + q * math.pi / 5), sy + (0.8 if q % 2 == 0 else 0.36) * math.sin(-math.pi / 2 + q * math.pi / 5)) for q in range(10)]], acc)
    what = name[0].upper() + name[1:]
    d = {"kind": "background", "style": "long_limbs", "subject": f"Long Limbed Person {what} Bold Flat Character Poster",
         "motifs": ["person", name.split(" ")[0], "long limbs", "flat character", "movement"],
         "tags": ["person", name.split(" ")[0], "long limbs", "flat character", "movement", "modern illustration", "lifestyle", "body", "freedom", "minimal", "bold colors", "editorial illustration", "wellbeing", "vector illustration"],
         "colors": [shirt, pants, acc, hair], "bg": bg, "size_class": "large_digital", "adobe_category": 3, "ss_categories": ["People", "Healthcare/Medical"] if "med" in name else ["People", "Sports/Recreation"]}
    return doc, d


GENERATORS = {"long_limbs": long_limbs}
