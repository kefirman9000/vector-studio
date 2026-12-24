"""Sticker animals with moods: one small animal, drawn again and again in another temper (own designs).

Every animal is built from the same kit: a big head, a small round body, arms that take a pose, a face that takes a mood and
something to hold. Units: the head sits round (0, -0.42), the feet stand at y = 1."""
import math

from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _polys
from .geoart5 import _off
from .geoart16 import _colors
from .overprint import SC, _to_path, _union
from .refs7 import _info

TAU = math.tau
#       fur, light parts, darker parts, accent
KINDS = {"duck": ("#FFCF3F", "#FFE58A", "#F0A81F", "#FF7A2A"), "capybara": ("#C98A55", "#E5B380", "#8A5636", "#6E4028"), "frog": ("#7CC84A", "#D8F0A0", "#4F9A36", "#F2688A"), "cat": ("#F59A45", "#FFE9CF", "#D9702A", "#F2849A"),
         "croc": ("#4FAF5A", "#F3EB9A", "#2F8048", "#F2688A"), "goat": ("#C4CBE6", "#EEF1FB", "#5A5F86", "#F2A0B4"), "bear": ("#A9714A", "#E8C49C", "#7A4B30", "#4A2A1E"), "penguin": ("#3A4672", "#FFFFFF", "#262F54", "#FFA52E"),
         "bunny": ("#F6EDF2", "#FFFFFF", "#D9C6D6", "#FF9CB6"), "pig": ("#FFB1C1", "#FFD3DC", "#EE8AA2", "#E26B8A"), "axolotl": ("#FFC2D6", "#FFE3EC", "#F48BB0", "#E9558F"), "koala": ("#A7B0C2", "#E4E8F0", "#7A849C", "#3A3F52")}
KINDS.update(dog=("#EE9A4A", "#FFF6E8", "#C76F2A", "#3A2A2A"), panda=("#FFFFFF", "#FFFFFF", "#D5D8E2", "#39364A"), fox=("#F2793A", "#FFF4E6", "#C95420", "#3E2A2E"), raccoon=("#9AA0AE", "#E9ECF2", "#6E7484", "#3A3A4A"),
             sloth=("#B59A7C", "#EBD9BC", "#8C7257", "#5E4A38"), cow=("#FFFFFF", "#FFC3CB", "#D9DBE4", "#3B3644"), monkey=("#9A6240", "#F4CFA4", "#6F4229", "#4A2A1E"))
FOLK = {"alien": ("#86DB57", "#CFF3A8", "#55AE3C", "#17141F"), "devil": ("#EA3B4C", "#FF8F8C", "#B4213A", "#3B1622"), "robot": ("#B9C6DA", "#E8EEF6", "#8493AE", "#FF7A45"), "skeleton": ("#F6F3E8", "#FFFFFF", "#D2CCBA", "#2E2838"), "astronaut": ("#F4F7FC", "#FFFFFF", "#CBD5E6", "#FF8A3D"),
        "ghost": ("#FFFFFF", "#FFFFFF", "#D3DAF2", "#8FA0D8"), "brain": ("#FF9FB4", "#FFC4D0", "#E8708E", "#C94A70"), "heart": ("#F4425F", "#FF8FA0", "#C42645", "#8A1430"), "pumpkin": ("#FF9130", "#FFB765", "#DD6A17", "#4E8A3A"), "cactus": ("#5CB56A", "#8FD892", "#3A8C50", "#FF7FA2")}
ONE = ("ghost", "brain", "heart", "pumpkin", "cactus")                         # these are all in one piece: the face sits on the body
FOLKS = {"alien": "Alien", "devil": "Little Devil", "robot": "Robot", "skeleton": "Skeleton", "astronaut": "Astronaut", "ghost": "Ghost", "brain": "Brain", "heart": "Heart", "pumpkin": "Pumpkin", "cactus": "Cactus"}
NAMES = {"dog": "Dog", "panda": "Panda", "fox": "Fox", "raccoon": "Raccoon", "sloth": "Sloth", "cow": "Cow", "monkey": "Monkey", "duck": "Duck", "capybara": "Capybara", "frog": "Frog", "cat": "Cat", "croc": "Crocodile", "goat": "Goat", "bear": "Bear", "penguin": "Penguin", "bunny": "Bunny", "pig": "Pig", "axolotl": "Axolotl", "koala": "Koala"}
MOODS = ["happy", "laugh", "love", "sleepy", "cry", "angry", "shock", "party", "cool", "coffee", "think", "shy", "music", "dizzy", "reading", "gift", "phone", "pizza", "gaming"]
SAY = {"happy": "Happy", "laugh": "Laughing", "love": "In Love", "sleepy": "Sleepy", "cry": "Crying", "angry": "Angry", "shock": "Shocked", "party": "Partying", "cool": "Cool", "coffee": "Drinking Coffee", "think": "Thinking", "shy": "Shy", "music": "Listening To Music", "dizzy": "Dizzy", "reading": "Reading", "gift": "With A Gift", "phone": "On The Phone", "pizza": "Eating Pizza", "gaming": "Gaming"}
# a mood that is a face and something to hold
COMBO = {"reading": ("coffee", "book"), "gift": ("happy", "gift"), "phone": ("laugh", "phone"), "pizza": ("love", "pizza"), "gaming": ("angry", "pad")}
GROUND = [("#FFFFFF", ["#FFE3A8", "#CDEBFF", "#FFD3DE", "#D9F2C8", "#E6DAFF"]), ("#FFF4E3", ["#FFD98F", "#B9E3E8", "#FFC3BC", "#CDE6B5", "#D9CCF5"]), ("#DFF3FF", ["#FFFFFF", "#FFF0B8", "#FFD6E4", "#C9F0D6", "#BFDFFF"]), ("#FFE1EA", ["#FFFFFF", "#FFC4D6", "#FFEFB8", "#D6ECFF", "#E5D6FF"]),
          ("#2A2550", ["#4A3F8A", "#2F6A8A", "#8A3F6E", "#3F7A5E", "#8A6A2F"]), ("#FFD84A", ["#FFFFFF", "#FFEFA0", "#FF9E7A", "#8AD8E6", "#FFB8D0"]), ("#C9EFD9", ["#FFFFFF", "#FFF0B0", "#FFC9D2", "#A8DCEB", "#E0D2FA"])]


def curve(P, closed=True, k=8):
    """A smooth line through the points."""
    n = len(P)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (P[(i + q) % n] for q in (-1, 0, 1, 2)) if closed else (P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)])
        for j in range(k):
            t = j / k
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3) for q in (0, 1)))
    return out if closed else out + [P[-1]]


def oval(x, y, rx, ry=None, rot=0.0, n=56):
    ry = rx if ry is None else ry
    c, s = math.cos(rot), math.sin(rot)
    return [(x + rx * math.cos(t) * c - ry * math.sin(t) * s, y + rx * math.cos(t) * s + ry * math.sin(t) * c) for t in (TAU * i / n for i in range(n))]


def _union_pts(*R):
    """Several overlapping rings as one outline."""
    P = max(_union(_polys(list(R))), key=len)
    return [(a / SC, b / SC) for a, b in P]


def star(x, y, r, a=0.0, n=5, k=0.5):
    return [(x + (r if i % 2 == 0 else r * k) * math.sin(a + math.pi * i / n), y - (r if i % 2 == 0 else r * k) * math.cos(a + math.pi * i / n)) for i in range(2 * n)]


def heart(x, y, r, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    P = [(r * 0.062 * 16 * math.sin(t) ** 3, -r * 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(60))]
    return [(x + a * c - b * s, y + a * s + b * c) for a, b in P]


def limb(P, w0, w1):
    """A bent arm or leg: round at both ends, w0 wide at the start and w1 at the end."""
    L = curve(P, False, 8)
    n = len(L) - 1
    a, b = [], []
    for i, (x, y) in enumerate(L):
        p, q = L[max(0, i - 1)], L[min(n, i + 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        w = (w0 + (w1 - w0) * i / n) / 2
        a.append((x - (q[1] - p[1]) / d * w, y + (q[0] - p[0]) / d * w))
        b.append((x + (q[1] - p[1]) / d * w, y - (q[0] - p[0]) / d * w))
    t = math.atan2(L[-1][1] - L[-2][1], L[-1][0] - L[-2][0])
    s = math.atan2(L[0][1] - L[1][1], L[0][0] - L[1][0])
    end = [(L[-1][0] + w1 / 2 * math.cos(t + math.pi / 2 - math.pi * i / 10), L[-1][1] + w1 / 2 * math.sin(t + math.pi / 2 - math.pi * i / 10)) for i in range(1, 10)]
    top = [(L[0][0] + w0 / 2 * math.cos(s + math.pi / 2 - math.pi * i / 10), L[0][1] + w0 / 2 * math.sin(s + math.pi / 2 - math.pi * i / 10)) for i in range(1, 10)]
    return a + end + b[::-1] + top


def bent(P, w0, w1):
    """The same arm as many overlapping pieces: a sharp elbow leaves no hole."""
    L = curve(P, False, 9)
    n = len(L) - 1
    out = []
    for i, (x, y) in enumerate(L):
        r = (w0 + (w1 - w0) * i / n) / 2
        out.append(oval(x, y, r, None, 0, 36))
        if i:
            (a, b), q = L[i - 1], (w0 + (w1 - w0) * (i - 1) / n) / 2
            d = math.hypot(x - a, y - b) or 1
            u, w = -(y - b) / d, (x - a) / d
            out.append([(a + u * q, b + w * q), (x + u * r, y + w * r), (x - u * r, y - w * r), (a - u * q, b - w * q)])
    return out


class Toon:
    """Draws in the animal's own units and keeps everything, so a white rim can go underneath."""

    def __init__(o, x, y, s, ink, flip=False, tilt=0.0):
        o.x, o.y, o.s, o.ink, o.f, o.c, o.n = x, y, s, ink, -1 if flip else 1, math.cos(tilt), math.sin(tilt)
        o.w = s * 0.034
        o.L, o.sil, o.free = [], [], False

    def at(o, p):
        a, b = p[0] * o.f, p[1]
        return o.x + (a * o.c - b * o.n) * o.s, o.y + (a * o.n + b * o.c) * o.s

    def ps(o, R):
        return _polys([[o.at(p) for p in r] if r else None for r in R])

    def _add(o, P, fill=None, line=None, w=0.0, rim=True):
        if P:
            o.L.append(Shape(evenodd=True, path=_to_path(P), fill=fill, stroke=line, width=w))
            if rim and fill:
                o.sil.extend(P)

    def flat(o, R, c, rim=False):
        """A plain patch without a line. R is one ring."""
        o._add(o.ps([R]), c, rim=rim)

    def part(o, R, c, dark=None, lift=(0.09, 0.1), w=1.0, only=None):
        """A shape with a shadow along its lower edge and an outline."""
        P = o.ps([R]) if not isinstance(R, list) or not R or not isinstance(R[0], list) else _union(o.ps(R))
        if only:
            P = _clip(P, only, AND)
        o._add(P, c)
        if dark:
            d = (int(-lift[0] * o.s * o.f * SC), int(-lift[1] * o.s * SC))
            o._add(_clip(P, [[(a + d[0], b + d[1]) for a, b in r] for r in P], SUB), dark, rim=False)
        o._add(P, None, o.ink, o.w * w)
        return P

    def line(o, P, w=1.0, c=None):
        """A pen line."""
        Q = [o.at(p) for p in P]
        if o.free:                                                            # loose signs get a rim as well
            r = max(0.02, 0.017 * w)
            for i, (x, y) in enumerate(P):
                o.sil.extend(o.ps([oval(x, y, r, None, 0, 14)]))
                if i:
                    a, b = P[i - 1]
                    d = math.hypot(x - a, y - b) or 1
                    u, z = -(y - b) / d * r, (x - a) / d * r
                    o.sil.extend(o.ps([[(a + u, b + z), (x + u, y + z), (x - u, y - z), (a - u, b - z)]]))
        from .core import polyline
        o.L.append(Shape(polyline(Q), stroke=c or o.ink, width=o.w * w, cap="round", join="round"))

    def out(o, doc, rim=None, layer="Animals"):
        if rim:
            P = _off(_off(_union(o.sil), o.s * 0.13, 1), -o.s * 0.035, 1)                          # round joins, small gaps closed
            P = [r for r in P if len(r) > 2]
            import pyclipper as pc
            P = [r for r in P if pc.Orientation(r)]
            sh = [[(a, b + int(o.s * 0.035 * SC)) for a, b in r] for r in P]
            doc.add("Rims", Shape(evenodd=True, path=_to_path(sh), fill=rim[1]))
            doc.add("Rims", Shape(evenodd=True, path=_to_path(P), fill=rim[0]))
        for s in o.L:
            doc.add(layer, s)


ARMS = {"down": [(-0.34, 0.24), (-0.53, 0.46), (-0.5, 0.68)], "up": [(-0.34, 0.26), (-0.66, 0.16), (-0.86, -0.14)], "hold": [(-0.36, 0.28), (-0.5, 0.54), (-0.2, 0.6)], "hip": [(-0.34, 0.24), (-0.74, 0.42), (-0.4, 0.62)],
        "face": [(-0.36, 0.3), (-0.72, 0.2), (-0.52, -0.1)], "chin": [(-0.36, 0.3), (-0.6, 0.34), (-0.2, 0.12)]}


def _spec(kind):
    """Where the face sits: eyes (half distance, height, size), mouth (height, width), blush height."""
    e = {"duck": (0.2, -0.56, 0.082), "capybara": (0.34, -0.62, 0.066), "frog": (0.3, -0.87, 0.1), "cat": (0.25, -0.46, 0.088), "croc": (0.24, -0.9, 0.094), "goat": (0.25, -0.6, 0.085), "bear": (0.25, -0.55, 0.078),
         "penguin": (0.21, -0.52, 0.082), "bunny": (0.24, -0.44, 0.086), "pig": (0.27, -0.55, 0.078), "axolotl": (0.36, -0.44, 0.074), "koala": (0.27, -0.5, 0.074), "dog": (0.25, -0.52, 0.082), "panda": (0.25, -0.5, 0.078), "fox": (0.26, -0.46, 0.082), "raccoon": (0.25, -0.5, 0.078), "sloth": (0.26, -0.5, 0.07), "cow": (0.26, -0.62, 0.08), "monkey": (0.2, -0.54, 0.078),
         "alien": (0.3, -0.52, 0.125), "devil": (0.25, -0.5, 0.088), "robot": (0.24, -0.52, 0.088), "skeleton": (0.23, -0.52, 0.074), "astronaut": (0.2, -0.5, 0.08), "ghost": (0.21, -0.46, 0.092), "brain": (0.24, -0.26, 0.09), "heart": (0.25, -0.28, 0.092), "pumpkin": (0.28, -0.24, 0.095), "cactus": (0.17, -0.3, 0.082)}[kind]
    m = {"duck": (-0.3, 0.2), "capybara": (-0.13, 0.15), "frog": (-0.42, 0.34), "cat": (-0.23, 0.13), "croc": (-0.24, 0.3), "goat": (-0.16, 0.13), "bear": (-0.24, 0.13), "penguin": (-0.32, 0.14), "bunny": (-0.21, 0.13),
         "pig": (-0.13, 0.15), "axolotl": (-0.28, 0.17), "koala": (-0.13, 0.14), "dog": (-0.2, 0.15), "panda": (-0.23, 0.13), "fox": (-0.15, 0.13), "raccoon": (-0.17, 0.12), "sloth": (-0.2, 0.17), "cow": (-0.15, 0.17), "monkey": (-0.26, 0.2),
         "alien": (-0.17, 0.12), "devil": (-0.26, 0.18), "robot": (-0.31, 0.16), "skeleton": (-0.17, 0.17), "astronaut": (-0.31, 0.13), "ghost": (-0.22, 0.15), "brain": (-0.04, 0.16), "heart": (-0.03, 0.17), "pumpkin": (-0.02, 0.2), "cactus": (-0.1, 0.13)}[kind]
    b = {"frog": -0.52, "croc": -0.6, "capybara": -0.4, "goat": -0.38, "axolotl": -0.26, "cow": -0.42, "alien": -0.24, "ghost": -0.27, "brain": -0.08, "heart": -0.09, "pumpkin": -0.06, "cactus": -0.14, "robot": -0.36, "astronaut": -0.34, "skeleton": -0.3}.get(kind, -0.3)
    return e, m, b


def _hat(t, y, c1, c2):
    P = [(-0.2, y + 0.04), (0.02, y - 0.5), (0.2, y + 0.02), (0.0, y + 0.08)]
    C = t.part([(-0.2, y + 0.03), (0.02, y - 0.48), (0.2, y + 0.01), (0.1, y + 0.06), (0.0, y + 0.075), (-0.1, y + 0.06)], c1)
    for k in (0.1, 0.27, 0.42):
        S = t.ps([[(-0.3, y - k + 0.05), (0.3, y - k - 0.06), (0.3, y - k + 0.0), (-0.3, y - k + 0.11)]])
        t._add(_clip(S, C, AND), c2, rim=False)
    t._add(C, None, t.ink, t.w)
    t.part(oval(0.02, y - 0.49, 0.07), "#FFFFFF")
    return P


def _wear(t, wear, kind, top, A, ink, left=False):
    """Hats, scarves and bows for the holidays."""
    white, y = "#FFFFFF", top + 0.1
    w = {"goat": 0.36, "cow": 0.4, "duck": 0.4, "capybara": 0.46, "heart": 0.4}.get(kind, 0.46)
    if "scarf" in wear:
        t.part(curve([(0.14, 0.06), (0.34, 0.1), (0.38, 0.5), (0.18, 0.54)], True, 5), "#2FA36B", "#1F7C4E", (0.03, 0.03))
        t.part(curve([(-0.38, 0.0), (0, 0.09), (0.38, 0.0), (0.4, 0.16), (0, 0.25), (-0.4, 0.16)]), "#2FA36B", "#1F7C4E", (0.0, 0.05))
    if "bow" in wear:
        for q in (-1, 1):
            t.part(curve([(0, 0.13), (q * 0.24, 0.02), (q * 0.27, 0.15), (q * 0.24, 0.28)]), "#F2304F", "#C41638", (0.02, 0.03))
        t.part(oval(0, 0.14, 0.065), "#F2304F", None)
    if "santa" in wear:
        z = -1 if left else 1                                                 # the tip hangs away from the signs
        t.part(curve([(z * a, b) for a, b in ((-w, y), (-w * 0.7, y - 0.36), (-0.02, y - 0.6), (0.44, y - 0.5), (0.7, y - 0.16), (0.56, y - 0.16), (0.42, y - 0.3), (w, y))]), "#E8283C", "#B8182C", (0.05, 0.05))
        t.part(oval(z * 0.66, y - 0.1, 0.13), white, "#D5DCEC", (0.02, 0.03))
        t.part(bent([(-w - 0.02, y + 0.03), (0, y - 0.05), (w + 0.02, y + 0.03)], 0.19, 0.19), white, "#D5DCEC", (0.0, 0.04))
    if "deer" in wear:
        for q in (-1, 1):
            t.part(bent([(q * 0.24, y), (q * 0.32, y - 0.26), (q * 0.56, y - 0.5)], 0.09, 0.075) + bent([(q * 0.34, y - 0.28), (q * 0.6, y - 0.26)], 0.08, 0.07) + bent([(q * 0.41, y - 0.37), (q * 0.36, y - 0.58)], 0.08, 0.07), "#9A6238", "#74451F", (0.02, 0.02))
        t.part(bent([(-0.4, y + 0.06), (0, y - 0.04), (0.4, y + 0.06)], 0.09, 0.09), "#2FA36B", None)
    if "witch" in wear:
        t.part(oval(0, y, 0.68, 0.13), "#3A2A5E", "#241839", (0.0, 0.05))
        c = t.part(curve([(-0.36, y - 0.02), (-0.2, y - 0.4), (-0.06, y - 0.7), (0.24, y - 0.84), (0.16, y - 0.66), (0.24, y - 0.4), (0.36, y - 0.02), (0, y + 0.05)]), "#3A2A5E", "#241839", (0.05, 0.02))
        t._add(_clip(t.ps([curve([(-0.5, y - 0.2), (0, y - 0.12), (0.5, y - 0.2), (0.5, y - 0.05), (0, y + 0.02), (-0.5, y - 0.05)])]), c, AND), "#FF9130", ink, t.w * 0.7, rim=False)
        t.part([(-0.08, y - 0.14), (0.08, y - 0.14), (0.08, y - 0.01), (-0.08, y - 0.01)], "#FFD23F", None, w=0.7)
    if "ears" in wear:
        for q in (-1, 1):
            t.part(curve([(q * 0.1, y), (q * 0.08, y - 0.46), (q * 0.22, y - 0.7), (q * 0.36, y - 0.46), (q * 0.32, y)]), white, "#E3D5E4", (0.03, 0.03))
            t.flat(curve([(q * 0.17, y - 0.06), (q * 0.16, y - 0.42), (q * 0.22, y - 0.56), (q * 0.29, y - 0.42), (q * 0.27, y - 0.06)]), "#FF9CB6")
        t.part(bent([(-0.42, y + 0.06), (0, y - 0.04), (0.42, y + 0.06)], 0.09, 0.09), "#FF9CB6", None)
    if "wings" in wear:
        y -= 0.12 if kind not in ("frog", "croc") else 0.3
        t.part([oval(0, y - 0.24, 0.36, 0.085)[i] for i in range(56)], "#FFD84A", None)
        t.flat(oval(0, y - 0.24, 0.24, 0.042), "#E0A41C")


def _hold(t, what, ink):
    """Something between both hands, round (0, 0.55)."""
    white = "#FFFFFF"
    if what == "book":
        for q in (-1, 1):
            t.part([(0, 0.4), (q * 0.4, 0.3), (q * 0.4, 0.74), (0, 0.84)], "#4F8DF7" if q < 0 else "#3A74DB", None)
            t.flat([(q * 0.09, 0.47), (q * 0.31, 0.415), (q * 0.31, 0.47), (q * 0.09, 0.525)], "#FFD84A")
        for q in (-1, 1):
            t.part([(0, 0.4), (q * 0.4, 0.3), (q * 0.37, 0.24), (0, 0.34)], white, None, w=0.7)
    elif what in ("gift", "love_gift"):
        a, b, c = ("#4CB6E8", "#2F8FC0", "#FF5A7A") if what == "gift" else ("#FFFFFF", "#F3CFDA", "#F2304F")
        t.part([(-0.28, 0.42), (0.28, 0.42), (0.28, 0.86), (-0.28, 0.86)], a, b, (0.05, 0.04))
        t.flat([(-0.055, 0.43), (0.055, 0.43), (0.055, 0.85), (-0.055, 0.85)], c)
        t.part([(-0.34, 0.32), (0.34, 0.32), (0.34, 0.45), (-0.34, 0.45)], a, b, (0.0, 0.04))
        t.flat([(-0.055, 0.33), (0.055, 0.33), (0.055, 0.44), (-0.055, 0.44)], c)
        for q in (-1, 1):
            t.part(curve([(0, 0.31), (q * 0.09, 0.17), (q * 0.24, 0.16), (q * 0.2, 0.29)]), c, None, w=0.8)
        t.part(oval(0, 0.29, 0.05), c, None, w=0.8)
    elif what == "phone":
        t.part(curve([(-0.16, 0.28), (0.16, 0.28), (0.16, 0.8), (-0.16, 0.8)], True, 4), "#4A4470", "#2E2A4C", (0.03, 0.03))
        t.part(oval(-0.07, 0.38, 0.035), "#8A86B8", None, w=0.6)
        t.flat(heart(0, 0.58, 0.08), "#FF5A7A")
    elif what == "pizza":
        S = t.part([(-0.3, 0.36), (0.3, 0.36), (0.02, 0.9)], "#FFC93F", "#F0A32A", (0.04, 0.02))
        for x, y, r in ((-0.1, 0.48, 0.065), (0.12, 0.5, 0.06), (0.01, 0.66, 0.06)):
            t._add(_clip(t.ps([oval(x, y, r)]), S, AND), "#E0402F", ink, t.w * 0.6, rim=False)
        t.part(bent([(-0.32, 0.34), (0, 0.29), (0.32, 0.34)], 0.13, 0.13), "#D98A45", "#B56A2C", (0.0, 0.04))
    elif what == "pad":
        t.part(curve([(-0.24, 0.42), (0, 0.44), (0.24, 0.42), (0.4, 0.56), (0.42, 0.78), (0.3, 0.8), (0.16, 0.68), (-0.16, 0.68), (-0.3, 0.8), (-0.42, 0.78), (-0.4, 0.56)]), "#6C5CE7", "#4B3DB8", (0.0, 0.05))
        t.flat([(-0.18, 0.49), (-0.13, 0.49), (-0.13, 0.61), (-0.18, 0.61)], white)
        t.flat([(-0.215, 0.525), (-0.095, 0.525), (-0.095, 0.575), (-0.215, 0.575)], white)
        for x, y, c in ((0.1, 0.55, "#8AD8FF"), (0.2, 0.55, "#7BE58F"), (0.15, 0.5, "#FFD84A"), (0.15, 0.6, "#FF8A8A")):
            t.flat(oval(x, y, 0.028), c)
    elif what == "cane":
        L = [(0.02, 0.92), (0.02, 0.3)] + [(-0.12 + 0.14 * math.cos(a), 0.3 - 0.16 * math.sin(a)) for a in (math.pi * i / 6 for i in range(1, 7))] + [(-0.26, 0.4)]
        S = t.part(bent(L, 0.13, 0.13), white, None)
        for y in (0.88, 0.72, 0.56, 0.4):
            t._add(_clip(t.ps([[(-0.08, y + 0.05), (0.12, y - 0.07), (0.12, y - 0.0), (-0.08, y + 0.12)]]), S, AND), "#E8283C", rim=False)
        for a in (0.9, 1.9, 2.8):
            c, s = -0.12 + 0.0, 0.3
            t._add(_clip(t.ps([[(c + r * math.cos(a + d), s - r * 1.1 * math.sin(a + d)) for r, d in ((0.03, -0.1), (0.26, -0.18), (0.26, 0.18), (0.03, 0.1))]]), S, AND), "#E8283C", rim=False)
        t._add(S, None, ink, t.w)
    elif what == "letter":
        t.part([(-0.34, 0.34), (0.34, 0.34), (0.34, 0.8), (-0.34, 0.8)], white, "#F3D5DD", (0.04, 0.04))
        t.line([(-0.33, 0.35), (0, 0.62), (0.33, 0.35)], 0.9)
        t.part(heart(0, 0.6, 0.11), "#F2304F", None, w=0.7)
    elif what == "rose":
        t.line(curve([(0.0, 0.98), (0.03, 0.6), (0.0, 0.32)], False), 2.0, "#3E9A4E")
        for q in (-1, 1):
            t.part(curve([(0.02, 0.8), (q * 0.12, 0.66), (q * 0.24, 0.68), (q * 0.14, 0.8)]), "#55B85F", None, w=0.6)
        t.part(curve([(-0.15, 0.2), (0, 0.14), (0.15, 0.2), (0.14, 0.38), (0, 0.46), (-0.14, 0.38)]), "#F2304F", "#C41638", (0.04, 0.05))
        t.line([(0.0 + 0.1 * i / 26 * math.cos(i * 0.42), 0.27 + 0.085 * i / 26 * math.sin(i * 0.42)) for i in range(27)], 0.7, "#8A1024")
    elif what == "bucket":
        t.line([(0.3 * math.cos(a), 0.52 - 0.24 * math.sin(a)) for a in (math.pi * i / 14 for i in range(15))], 1.4)
        for x, y, c in ((-0.14, 0.46, "#FF5A7A"), (0.02, 0.42, "#6EC6F5"), (0.16, 0.47, "#8AD85A")):
            t.part(oval(x, y, 0.085), c, None, w=0.7)
        t.part(curve([(-0.3, 0.5), (0, 0.54), (0.3, 0.5), (0.35, 0.72), (0.2, 0.92), (-0.2, 0.92), (-0.35, 0.72)]), "#FF9130", "#DD6A17", (0.05, 0.04))
        for q in (-1, 1):
            t.flat([(q * 0.18, 0.7), (q * 0.12, 0.6), (q * 0.05, 0.7)], ink)
        t.flat(curve([(-0.17, 0.76), (0, 0.8), (0.17, 0.76), (0.09, 0.86), (0, 0.88), (-0.09, 0.86)]), ink)
    elif what == "egg":
        E = t.part(curve([(0, 0.18), (0.2, 0.32), (0.29, 0.58), (0.2, 0.82), (0, 0.9), (-0.2, 0.82), (-0.29, 0.58), (-0.2, 0.32)]), "#8AD8F0", None)
        for y, c in ((0.4, "#FFE36E"), (0.6, "#FF9CC4")):
            n = 24
            up = [(-0.4 + 0.8 * i / n, y - 0.05 + 0.035 * (1 if i % 4 < 2 else -1) * (1 - abs(i % 2 - 0.0))) for i in range(n + 1)]
            up = [(-0.4 + 0.8 * i / n, y - 0.05 + 0.03 * math.sin(i * TAU / 6)) for i in range(n + 1)]
            t._add(_clip(t.ps([up + [(a, b + 0.1) for a, b in up[::-1]]]), E, AND), c, rim=False)
        t._add(E, None, ink, t.w)
    elif what == "basket":
        t.line([(0.34 * math.cos(a), 0.56 - 0.38 * math.sin(a)) for a in (math.pi * i / 16 for i in range(17))], 2.6, "#B5793C")
        for x, y, c, r in ((-0.17, 0.5, "#FF9CC4", -0.2), (0.17, 0.5, "#FFD84A", 0.2), (0.0, 0.46, "#8AD8F0", 0.0)):
            t.part(oval(x, y, 0.1, 0.135, r), c, None, w=0.7)
        S = t.part(curve([(-0.36, 0.56), (0.36, 0.56), (0.28, 0.9), (-0.28, 0.9)], True, 4), "#E0A860", "#B5793C", (0.05, 0.04))
        for y in (0.68, 0.79):
            t.line([(-0.31, y), (0.31, y)], 0.7, "#A0682E")


def animal(kind, mood, x, y, s, ink, flip=False, tilt=0.0, col=None, wear=(), hold=None):
    """One animal in one mood, as a Toon that still has to be put on the page."""
    A, B, D, E = col or KINDS.get(kind) or FOLK[kind]
    if mood in COMBO:
        mood, hold = COMBO[mood]
    one = kind in ONE
    t = Toon(x, y, s, ink, flip, tilt)
    (ex, ey, er), (my, mw), by = _spec(kind)
    white = "#FFFFFF"
    beak = kind in ("duck", "penguin")
    pose = {"happy": ("up", "down"), "laugh": ("hip", "up"), "love": ("hold", "hold"), "sleepy": ("down", "down"), "cry": ("face", "face"), "angry": ("hip", "hip"), "shock": ("face", "face"), "party": ("up", "up"), "cool": ("hip", "down"),
            "coffee": ("hold", "hold"), "think": ("chin", "hip"), "shy": ("hold", "hold"), "music": ("up", "down"), "dizzy": ("down", "down")}[mood]
    if hold:
        pose = ("hold", "hold")
    # ---- behind everything
    if kind == "cat":
        t.part(limb([(0.3, 0.75), (0.72, 0.78), (0.76, 0.4), (0.92, 0.2)], 0.17, 0.15), A, D, (0.03, 0.05))
    elif kind == "croc":
        t.part(curve([(0.2, 0.4), (0.62, 0.72), (0.98, 0.66), (1.12, 0.4), (1.1, 0.8), (0.78, 1.02), (0.2, 0.98)]), A, D, (0.03, 0.07))
        for q, r in ((0.66, 0.68), (0.88, 0.64)):
            t.part([(q - 0.08, r + 0.03), (q + 0.03, r - 0.11), (q + 0.1, r - 0.01)], D)
    elif kind == "axolotl":
        t.part(curve([(0.2, 0.55), (0.6, 0.72), (0.95, 0.5), (0.98, 0.82), (0.6, 0.98), (0.2, 0.95)]), B, D, (0.02, 0.05))
    elif kind == "bunny":
        t.part(oval(0.44, 0.8, 0.14), white)
    elif kind == "pig":
        t.line([(0.42 + 0.07 * q / 10 + 0.06 * math.cos(q * 0.62), 0.7 - q * 0.004 + 0.07 * math.sin(q * 0.62)) for q in range(18)], 1.6, D)
    elif kind == "duck":
        t.part(curve([(0.3, 0.55), (0.62, 0.5), (0.76, 0.32), (0.74, 0.66), (0.4, 0.9)]), A, D, (0.03, 0.05))
    elif kind == "dog":
        t.part(curve([(0.34, 0.62), (0.56, 0.5), (0.72, 0.36), (0.74, 0.56), (0.6, 0.74), (0.38, 0.82)]), B, D, (0.02, 0.04))
    elif kind == "panda":
        t.part(oval(0.42, 0.8, 0.12), E)
    elif kind in ("fox", "raccoon"):
        R = curve([(0.26, 0.86), (0.6, 0.94), (0.98, 0.72), (1.06, 0.34), (0.92, 0.12), (0.76, 0.36), (0.6, 0.56), (0.3, 0.6)])
        G = t.part(R, A, D, (0.03, 0.06))
        if kind == "fox":
            t._add(_clip(t.ps([curve([(0.62, 0.3), (0.86, 0.4), (1.2, 0.36), (1.1, 0.0), (0.8, 0.0)])]), G, AND), B, rim=False)
        else:
            for a, b in ((0.5, 0.8), (0.76, 0.66), (0.92, 0.42)):
                t._add(_clip(t.ps([limb([(a - 0.16, b - 0.3), (a + 0.12, b + 0.24)], 0.12, 0.12)]), G, AND), E, rim=False)
            t._add(_clip(t.ps([oval(0.94, 0.16, 0.16, 0.12)]), G, AND), E, rim=False)
        t._add(G, None, ink, t.w)
    elif kind == "monkey":
        t.part(bent([(0.3, 0.8), (0.72, 0.9), (0.98, 0.62), (0.8, 0.36), (0.66, 0.54)], 0.12, 0.1), A, D, (0.02, 0.03))
    elif kind == "cow":
        t.line(curve([(0.36, 0.6), (0.62, 0.62), (0.7, 0.84)], False), 1.6)
        t.part(oval(0.71, 0.9, 0.06, 0.1), E)
    elif kind == "devil":
        t.part(bent([(0.3, 0.78), (0.66, 0.88), (0.86, 0.6), (0.78, 0.34), (0.94, 0.16)], 0.085, 0.075), A, D, (0.02, 0.02))
        t.part([(0.8, 0.14), (1.06, -0.08), (1.08, 0.26), (0.95, 0.19)], D)
    elif kind == "astronaut":
        t.part(curve([(-0.52, 0.1), (0.52, 0.1), (0.56, 0.7), (-0.56, 0.7)], True, 5), D, mix(D, ink, 0.25))
    if "cape" in wear:
        t.part(curve([(-0.3, 0.0), (0.3, 0.0), (0.62, 0.5), (0.72, 0.94), (0.36, 0.86), (0, 0.96), (-0.36, 0.86), (-0.72, 0.94), (-0.62, 0.5)]), "#2A2038", "#14101E", (0.05, 0.05))
    # ---- legs and feet
    fc = {"duck": E, "penguin": E, "goat": D, "capybara": D, "axolotl": A, "panda": E, "fox": E, "raccoon": E, "cow": E, "brain": "#FFFFFF", "heart": "#FFFFFF", "pumpkin": D, "cactus": "#E5784A", "skeleton": A, "robot": D, "astronaut": A}.get(kind, A)
    for q in (-1, 1) if kind != "ghost" else ():
        if one:
            t.part(bent([(q * 0.2, 0.5), (q * 0.21, 0.92)], 0.12, 0.12), D, None)
        if beak:
            t.part(curve([(q * 0.2 - 0.02, 0.86), (q * 0.2 + 0.13, 0.94), (q * 0.2 + 0.17, 1.04), (q * 0.2, 1.05), (q * 0.2 - 0.17, 1.04), (q * 0.2 - 0.14, 0.94)]), fc, mix(fc, ink, 0.2), (0.0, 0.05))
        else:
            t.part(oval(q * 0.22, 0.94, 0.175, 0.115), fc, mix(fc, ink, 0.18), (0.02, 0.05))
    # ---- body
    wide = {"capybara": 1.14, "bear": 1.08, "pig": 1.12, "penguin": 1.1, "goat": 0.94, "bunny": 0.92, "axolotl": 0.9, "alien": 0.78, "panda": 1.08, "sloth": 1.05, "cow": 1.08, "devil": 0.92}.get(kind, 1.0)
    if one:
        body = []
    elif kind == "robot":
        body = t.part(curve([(-0.4, 0.06), (0, 0.04), (0.4, 0.06), (0.44, 0.45), (0.4, 0.86), (0, 0.9), (-0.4, 0.86), (-0.44, 0.45)], True, 6), A, D, (0.1, 0.05))
        t.part(curve([(-0.24, 0.3), (0.24, 0.3), (0.24, 0.66), (-0.24, 0.66)], True, 4), B, None, w=0.8)
        for i, c in enumerate(("#FF5A5A", "#FFC83A", "#4CC76A")):
            t._add(t.ps([oval(-0.14 + 0.14 * i, 0.4, 0.045)]), c, ink, t.w * 0.6, rim=False)
        t.line([(-0.16, 0.56), (-0.06, 0.56), (-0.01, 0.5), (0.05, 0.61), (0.09, 0.56), (0.17, 0.56)], 0.8)
    elif kind == "skeleton":
        body = t.part(curve([(-0.3, 0.12), (0, 0.06), (0.3, 0.12), (0.34, 0.36), (0.22, 0.58), (0.3, 0.74), (0.2, 0.9), (0, 0.92), (-0.2, 0.9), (-0.3, 0.74), (-0.22, 0.58), (-0.34, 0.36)]), E, None)
        t._add(_clip(t.ps([[(-0.045, 0.0), (0.045, 0.0), (0.045, 0.8), (-0.045, 0.8)]]), body, AND), A, rim=False)
        for q in (-1, 1):
            for i in range(3):
                t._add(_clip(_union(t.ps(bent([(q * 0.02, 0.2 + i * 0.125), (q * 0.2, 0.18 + i * 0.125), (q * (0.29 - 0.03 * i), 0.27 + i * 0.12)], 0.065, 0.055))), body, AND), A, rim=False)
            t._add(_clip(t.ps([oval(q * 0.13, 0.75, 0.12, 0.09, q * -0.3)]), body, AND), A, rim=False)
        t._add(body, None, ink, t.w)
    else:
        body = t.part(curve([(0, -0.02), (0.3 * wide, 0.12), (0.44 * wide, 0.5), (0.36 * wide, 0.86), (0, 0.97), (-0.36 * wide, 0.86), (-0.44 * wide, 0.5), (-0.3 * wide, 0.12)]), A, D, (0.1, 0.05))
        if kind == "astronaut":
            t.part(curve([(-0.22, 0.3), (0.22, 0.3), (0.22, 0.6), (-0.22, 0.6)], True, 4), D, None, w=0.8)
            for i, c in enumerate(("#FF5A5A", "#FFC83A", "#4F8DF7")):
                t._add(t.ps([oval(-0.12 + 0.12 * i, 0.45, 0.042)]), c, ink, t.w * 0.6, rim=False)
        elif kind == "cow":
            for R in (curve([(0.1, 0.1), (0.5, 0.2), (0.5, 0.5), (0.24, 0.46)]), curve([(-0.5, 0.5), (-0.26, 0.56), (-0.24, 0.84), (-0.5, 0.86)])):
                t._add(_clip(t.ps([R]), body, AND), E, rim=False)
        elif kind not in ("capybara", "goat"):
            b = _clip(t.ps([oval(0, 0.6, 0.27 * wide, 0.34)]), body, AND)
            t._add(b, B, rim=False)
            if kind == "croc":
                for q in (0.42, 0.55, 0.68, 0.81):
                    t.line([(-0.2, q), (0, q + 0.02), (0.2, q)], 0.55, D)
        elif kind == "goat":
            t.line([(-0.06, 0.4), (0.0, 0.47), (0.05, 0.4), (0.1, 0.45)], 0.8)
        else:
            for q in ((-0.24, 0.34), (0.26, 0.5), (-0.1, 0.72), (0.18, 0.78)):
                t.line([q, (q[0] + 0.05, q[1] + 0.05)], 0.6, D)
        t._add(body, None, ink, t.w)
    front = []

    def arm(side, how, w0=0.19):
        P = list(ARMS[how])
        if one:                                                               # they start at the rim of a wide body
            r = {"ghost": 0.46, "brain": 0.66, "heart": 0.56, "pumpkin": 0.72, "cactus": 0.36}[kind]
            y0 = {"ghost": 0.12, "brain": 0.12, "heart": 0.12, "pumpkin": 0.2, "cactus": 0.12}[kind]
            P[0] = (-r + 0.04, y0)
            if how in ("up", "down", "hip"):
                P = [P[0]] + [(p[0] - (r - 0.36), p[1] - 0.06) for p in P[1:]]
            elif how in ("hold", "grip"):
                P[1] = (-r - 0.06, 0.44)
            else:
                P[1] = (-r - 0.2, 0.16 if how == "face" else 0.34)
                P[2] = {"face": (-r + 0.04, by + 0.06), "chin": (-0.2, my + 0.3)}[how]
        P = [(p[0] * (1 if side < 0 else -1), p[1]) for p in P]
        if beak:
            t.part(bent(P, 0.23, 0.15), A if kind == "duck" else D, mix(A, ink, 0.18) if kind == "duck" else None, (0.03, 0.04))
        else:
            c, w1 = {"panda": E, "fox": A, "raccoon": A, "cow": A}.get(kind, A), {"skeleton": 0.1, "robot": 0.13, "alien": 0.13, "brain": 0.12, "heart": 0.12, "cactus": 0.2, "devil": 0.16}.get(kind, w0)
            t.part(bent(P, w1, w1 * 0.95), c if kind not in ("brain", "heart") else D, D if c == A else mix(c, ink, 0.3), (0.03, 0.045))
            if kind in ("fox", "raccoon", "cow", "robot", "brain", "heart", "astronaut", "skeleton"):                # paws, gloves, grippers
                a = P[-1]
                t.part(oval(a[0], a[1], {"skeleton": 0.085, "robot": 0.1, "brain": 0.1, "heart": 0.1}.get(kind, 0.105)), {"brain": white, "heart": white, "robot": E, "skeleton": A, "astronaut": E}.get(kind, E))
            if kind == "goat":
                a = P[-1]
                t.part(oval(a[0], a[1], 0.1), D)
    for side, how in zip((-1, 1), pose):
        if one or how in ("hold", "face", "chin"):
            front.append((side, how))
        else:
            arm(side, how)
    # ---- ears, horns and the like, then the head
    if kind == "cat":
        for q in (-1, 1):
            t.part(curve([(q * 0.56, -0.5), (q * 0.6, -1.0), (q * 0.36, -0.98), (q * 0.12, -0.86)], True, 6), A, D, (0.02, 0.03))
            t.flat(curve([(q * 0.48, -0.72), (q * 0.52, -0.92), (q * 0.36, -0.9), (q * 0.28, -0.82)]), E)
    elif kind in ("bear", "capybara"):
        r, ux, uy = (0.19, 0.44, -0.88) if kind == "bear" else (0.125, 0.4, -0.92)
        for q in (-1, 1):
            t.part(oval(q * ux, uy, r), A, D, (0.02, 0.03))
            t.flat(oval(q * ux, uy + 0.01, r * 0.55), D if kind == "capybara" else B)
    elif kind == "koala":
        for q in (-1, 1):
            t.part(curve([(q * 0.42, -0.98), (q * 0.7, -1.02), (q * 0.86, -0.8), (q * 0.82, -0.56), (q * 0.6, -0.44), (q * 0.4, -0.6)]), A, D, (0.03, 0.05))
            t.flat(curve([(q * 0.52, -0.88), (q * 0.68, -0.9), (q * 0.75, -0.74), (q * 0.7, -0.6), (q * 0.52, -0.62)]), B)
    elif kind == "bunny":
        for q in (-1, 1):
            bend = mood in ("sleepy", "cry", "shy") and q == 1
            P = [(q * 0.12, -0.86), (q * 0.14, -1.3), (q * 0.26, -1.52), (q * 0.4, -1.3), (q * 0.36, -0.84)] if not bend else [(q * 0.12, -0.86), (q * 0.2, -1.22), (q * 0.44, -1.32), (q * 0.74, -1.1), (q * 0.82, -0.86), (q * 0.64, -0.96), (q * 0.38, -0.84)]
            t.part(curve(P), A, D, (0.03, 0.03))
            t.flat(curve([(q * 0.2, -0.92), (q * 0.21, -1.24), (q * 0.27, -1.38), (q * 0.33, -1.24), (q * 0.3, -0.92)]) if not bend else curve([(q * 0.22, -0.94), (q * 0.29, -1.14), (q * 0.44, -1.22), (q * 0.66, -1.06), (q * 0.42, -1.04), (q * 0.33, -0.92)]), E)
    elif kind == "goat":
        for q in (-1, 1):
            t.part(curve([(q * 0.4, -0.72), (q * 0.7, -0.86), (q * 0.86, -0.7), (q * 0.66, -0.58), (q * 0.42, -0.56)]), A, D, (0.02, 0.04))
            h = t.part(curve([(q * 0.1, -0.88), (q * 0.16, -1.24), (q * 0.4, -1.5), (q * 0.5, -1.44), (q * 0.38, -1.22), (q * 0.32, -0.9)]), D, mix(D, ink, 0.4), (0.03, 0.03))
            for k in (-1.0, -1.12, -1.24):
                t._add(_clip(t.ps([[(q * 0.02, k), (q * 0.6, k - 0.05), (q * 0.6, k - 0.025), (q * 0.02, k + 0.025)]]), h, AND), ink, rim=False)
    elif kind == "pig":
        for q in (-1, 1):
            t.part(curve([(q * 0.2, -0.9), (q * 0.46, -1.08), (q * 0.64, -1.0), (q * 0.6, -0.72), (q * 0.44, -0.72)]), A, D, (0.02, 0.05))
    elif kind == "axolotl":
        for q in (-1, 1):
            for a, L in ((-0.62, 0.42), (-0.12, 0.46), (0.36, 0.4)):
                b0 = (q * 0.5, -0.46 + a * 0.32)
                tip = (b0[0] + q * L * math.cos(a), b0[1] + L * math.sin(a))
                n = (-(tip[1] - b0[1]) * 0.24, (tip[0] - b0[0]) * 0.24)
                t.part(curve([b0, ((b0[0] + tip[0]) / 2 + n[0], (b0[1] + tip[1]) / 2 + n[1]), tip, ((b0[0] + tip[0]) / 2 - n[0], (b0[1] + tip[1]) / 2 - n[1])]), E, mix(E, ink, 0.25), (0.0, 0.03))
    elif kind == "duck":
        t.part(curve([(-0.1, -0.92), (-0.2, -1.14), (-0.02, -1.1), (0.04, -1.3), (0.14, -1.1), (0.28, -1.08), (0.12, -0.9)]), A, D, (0.02, 0.02))
    elif kind == "dog":
        for q in (-1, 1):
            t.part(curve([(q * 0.54, -0.52), (q * 0.74, -0.98), (q * 0.66, -1.26), (q * 0.44, -1.16), (q * 0.14, -0.84)]), A, D, (0.03, 0.03))
            t.flat(curve([(q * 0.48, -0.72), (q * 0.61, -0.98), (q * 0.59, -1.12), (q * 0.46, -1.04), (q * 0.3, -0.82)]), "#FFC2B0")
    elif kind == "panda":
        for q in (-1, 1):
            t.part(oval(q * 0.46, -0.88, 0.19), E, None)
    elif kind in ("fox", "raccoon"):
        for q in (-1, 1):
            hi = 1.22 if kind == "fox" else 1.08
            R = t.part(curve([(q * 0.6, -0.5), (q * 0.66, -hi + 0.08), (q * 0.54, -hi), (q * 0.36, -1.02), (q * 0.12, -0.84)], True, 6), A, D, (0.02, 0.03))
            t._add(_clip(t.ps([oval(q * 0.6, -hi, 0.24, 0.2 if kind == "fox" else 0.1)]), R, AND), E, rim=False)
            t._add(R, None, ink, t.w)
            t.flat(curve([(q * 0.5, -0.7), (q * 0.54, -0.94), (q * 0.42, -0.94), (q * 0.28, -0.84)]), B)
    elif kind == "cow":
        for q in (-1, 1):
            t.part(curve([(q * 0.42, -0.74), (q * 0.7, -0.92), (q * 0.92, -0.78), (q * 0.74, -0.6), (q * 0.46, -0.56)]), E if q > 0 else A, D, (0.02, 0.04))
            t.part(curve([(q * 0.2, -0.88), (q * 0.24, -1.1), (q * 0.42, -1.24), (q * 0.44, -1.04), (q * 0.4, -0.86)]), "#F2DDB4", "#CDB07E", (0.03, 0.03))
    elif kind == "monkey":
        for q in (-1, 1):
            t.part(oval(q * 0.62, -0.5, 0.2), A, D, (0.02, 0.04))
            t.flat(oval(q * 0.63, -0.49, 0.11), B)
        t.part(curve([(-0.14, -0.92), (-0.12, -1.12), (0.02, -1.06), (0.12, -1.18), (0.18, -1.0), (0.16, -0.9)]), A, D, (0.02, 0.02))
    elif kind == "alien":
        for q in (-1, 1):
            t.line(curve([(q * 0.2, -0.98), (q * 0.26, -1.2), (q * 0.4, -1.32)], False), 1.5)
            t.part(oval(q * 0.42, -1.35, 0.075), B, D, (0.02, 0.02))
    elif kind == "devil":
        for q in (-1, 1):
            t.part(curve([(q * 0.16, -0.86), (q * 0.3, -1.16), (q * 0.5, -1.34), (q * 0.52, -1.06), (q * 0.44, -0.76)]), "#FFE6B8", "#D9B074", (0.03, 0.03))
            t.part(curve([(q * 0.5, -0.56), (q * 0.86, -0.74), (q * 0.74, -0.46), (q * 0.54, -0.34)], True, 6), A, D, (0.02, 0.03))
    elif kind == "robot":
        t.line([(0, -0.96), (0, -1.18)], 1.8)
        t.part(oval(0, -1.24, 0.085), E, mix(E, ink, 0.25), (0.02, 0.02))
        for q in (-1, 1):
            t.part(curve([(q * 0.56, -0.66), (q * 0.7, -0.64), (q * 0.7, -0.34), (q * 0.56, -0.32)], True, 4), E, mix(E, ink, 0.25), (0.02, 0.03))
    elif kind == "astronaut":
        for q in (-1, 1):
            t.part(oval(q * 0.62, -0.46, 0.12, 0.17), E, mix(E, ink, 0.25), (0.02, 0.03))
        t.line([(0.5, -0.86), (0.66, -1.16)], 1.5)
        t.part(oval(0.67, -1.2, 0.065), E)
    elif kind == "cactus":
        for i in range(6):
            t.part(oval(0.0 + 0.11 * math.cos(TAU * i / 6 - 0.5), -1.12 + 0.085 * math.sin(TAU * i / 6 - 0.5), 0.085), E, None, w=0.7)
        t.part(oval(0, -1.12, 0.06), "#FFD84A", None, w=0.6)
    elif kind == "pumpkin":
        t.part(curve([(-0.08, -0.58), (-0.1, -0.8), (-0.02, -0.98), (0.14, -1.0), (0.1, -0.82), (0.1, -0.58)]), E, mix(E, ink, 0.3), (0.03, 0.02))
        t.part(curve([(0.08, -0.7), (0.32, -0.92), (0.54, -0.8), (0.4, -0.66)]), E, mix(E, ink, 0.3), (0.02, 0.03))
    HEAD = {"duck": [(0, -1.02), (0.36, -0.92), (0.56, -0.6), (0.5, -0.24), (0.28, -0.02), (0, 0.05)], "capybara": [(0, -0.98), (0.4, -0.96), (0.56, -0.74), (0.6, -0.4), (0.5, -0.02), (0, 0.08)],
            "frog": [(0, -0.84), (0.42, -0.84), (0.7, -0.58), (0.68, -0.26), (0.42, -0.02), (0, 0.04)], "cat": [(0, -1.0), (0.36, -0.92), (0.64, -0.56), (0.6, -0.22), (0.34, 0.0), (0, 0.05)],
            "croc": [(0, -0.82), (0.36, -0.86), (0.56, -0.62), (0.66, -0.3), (0.5, 0.0), (0, 0.08)], "goat": [(0, -0.94), (0.34, -0.9), (0.48, -0.62), (0.4, -0.24), (0.26, 0.02), (0, 0.08)],
            "bear": [(0, -1.03), (0.36, -0.93), (0.64, -0.56), (0.6, -0.22), (0.34, 0.01), (0, 0.06)], "penguin": [(0, -1.02), (0.4, -0.92), (0.6, -0.56), (0.56, -0.2), (0.32, 0.0), (0, 0.05)],
            "bunny": [(0, -0.99), (0.34, -0.9), (0.6, -0.52), (0.58, -0.2), (0.34, 0.0), (0, 0.05)], "pig": [(0, -1.0), (0.37, -0.91), (0.66, -0.54), (0.62, -0.18), (0.36, 0.02), (0, 0.07)],
            "axolotl": [(0, -0.89), (0.4, -0.83), (0.72, -0.5), (0.68, -0.2), (0.4, 0.0), (0, 0.04)], "koala": [(0, -1.03), (0.35, -0.93), (0.6, -0.56), (0.58, -0.2), (0.34, 0.02), (0, 0.07)],
            "dog": [(0, -0.98), (0.36, -0.9), (0.6, -0.54), (0.56, -0.2), (0.32, 0.02), (0, 0.07)], "panda": [(0, -1.03), (0.38, -0.93), (0.67, -0.54), (0.62, -0.18), (0.36, 0.02), (0, 0.07)], "fox": [(0, -0.98), (0.36, -0.9), (0.62, -0.54), (0.56, -0.24), (0.24, 0.0), (0, 0.07)],
            "raccoon": [(0, -0.98), (0.36, -0.9), (0.64, -0.5), (0.56, -0.2), (0.28, 0.0), (0, 0.06)], "sloth": [(0, -1.0), (0.38, -0.9), (0.62, -0.54), (0.58, -0.18), (0.34, 0.02), (0, 0.07)], "cow": [(0, -0.98), (0.34, -0.94), (0.5, -0.66), (0.46, -0.3), (0.4, -0.02), (0, 0.08)],
            "monkey": [(0, -0.98), (0.36, -0.9), (0.56, -0.56), (0.52, -0.2), (0.3, 0.02), (0, 0.07)], "alien": [(0, -1.08), (0.46, -0.98), (0.72, -0.64), (0.56, -0.24), (0.22, 0.02), (0, 0.07)], "devil": [(0, -0.98), (0.36, -0.9), (0.6, -0.54), (0.56, -0.2), (0.32, 0.01), (0, 0.06)],
            "robot": [(0, -0.98), (0.48, -0.96), (0.6, -0.84), (0.6, -0.12), (0.48, 0.0), (0, 0.02)], "skeleton": [(0, -1.04), (0.4, -0.94), (0.6, -0.6), (0.48, -0.3), (0.32, -0.18), (0.27, 0.0), (0, 0.04)], "astronaut": [(0, -1.08), (0.44, -0.94), (0.64, -0.5), (0.48, -0.1), (0.24, 0.05), (0, 0.08)],
            "ghost": [(0, -0.98), (0.36, -0.86), (0.54, -0.44), (0.52, 0.2), (0.6, 0.86), (0.42, 0.94), (0.28, 0.78), (0.14, 0.96), (0, 0.8)], "brain": [(0, -0.84), (0.2, -0.92), (0.4, -0.86), (0.54, -0.7), (0.7, -0.58), (0.76, -0.34), (0.72, -0.1), (0.72, 0.16), (0.56, 0.34), (0.34, 0.42), (0.14, 0.46), (0, 0.42)],
            "heart": [(0, -0.6), (0.18, -0.82), (0.44, -0.88), (0.7, -0.7), (0.76, -0.38), (0.62, 0.02), (0.32, 0.4), (0, 0.66)], "pumpkin": [(0, -0.62), (0.2, -0.7), (0.5, -0.64), (0.78, -0.38), (0.84, 0.04), (0.74, 0.44), (0.46, 0.66), (0.2, 0.7), (0, 0.64)],
            "cactus": [(0, -1.02), (0.26, -0.94), (0.4, -0.66), (0.42, -0.1), (0.42, 0.4), (0.3, 0.68), (0, 0.76)]}[kind]
    ring = curve(HEAD + [(-a, b) for a, b in HEAD[-2:0:-1]])
    if kind in ("frog", "croc"):                                              # eyes stand up on the head
        head = t.part([ring] + [oval(q * ex, ey, er + 0.1) for q in (-1, 1)], A, D, (0.09, 0.07))
    else:
        head = t.part(ring, A, D, (0.09, 0.07))
    patch = lambda R, c: t._add(_clip(t.ps([R]), head, AND), c, rim=False)
    # ---- marks on the face
    if kind == "penguin":
        P = _clip(_union(t.ps([oval(-0.2, -0.46, 0.27, 0.34), oval(0.2, -0.46, 0.27, 0.34), oval(0, -0.22, 0.38, 0.24)])), head, AND)
        t._add(P, B, rim=False)
    elif kind == "cat":
        patch(curve([(-0.3, -0.1), (-0.12, -0.36), (0.12, -0.36), (0.3, -0.1), (0, 0.1)]), B)
        for q in (-0.15, 0, 0.15):
            patch(limb([(q, -1.0), (q * 0.75, -0.78)], 0.08, 0.045), D)
        for q in (-1, 1):
            patch(limb([(q * 0.7, -0.44), (q * 0.5, -0.4)], 0.07, 0.03), D)
            patch(limb([(q * 0.7, -0.3), (q * 0.5, -0.28)], 0.07, 0.03), D)
    elif kind == "goat":
        patch(curve([(-0.24, -0.02), (-0.28, -0.3), (0, -0.42), (0.28, -0.3), (0.24, -0.02), (0, 0.14)]), B)
        t.part(curve([(-0.1, 0.04), (0.1, 0.04), (0.06, 0.2), (0.0, 0.3), (-0.05, 0.2)]), B)
    elif kind == "koala":
        patch(curve([(-0.24, -0.02), (-0.3, -0.18), (0, -0.24), (0.3, -0.18), (0.24, -0.02), (0, 0.1)]), B)
    elif kind == "croc":
        patch(curve([(-0.62, -0.14), (-0.3, -0.2), (0, -0.17), (0.3, -0.2), (0.62, -0.14), (0.5, 0.2), (-0.5, 0.2)]), B)
    elif kind == "frog":
        patch(curve([(-0.62, -0.2), (-0.3, -0.24), (0, -0.2), (0.3, -0.24), (0.62, -0.2), (0.5, 0.2), (-0.5, 0.2)]), B)
    elif kind == "axolotl":
        for q in ((-0.2, -0.72), (0.12, -0.76), (0.26, -0.66)):
            patch(oval(*q, 0.025), D)
    elif kind == "dog":
        patch(curve([(-0.09, -1.02), (0.09, -1.02), (0.12, -0.6), (0.34, -0.3), (0.34, 0.1), (-0.34, 0.1), (-0.34, -0.3), (-0.12, -0.6)]), B)
    elif kind == "panda":
        for q in (-1, 1):
            patch(oval(q * 0.26, -0.48, 0.17, 0.21, q * 0.5), E)
    elif kind == "fox":
        for q in (-1, 1):
            patch(curve([(0, 0.12), (q * 0.03, -0.24), (q * 0.3, -0.36), (q * 0.66, -0.4), (q * 0.6, 0.0), (q * 0.2, 0.12)]), B)
    elif kind == "raccoon":
        for q in (-1, 1):
            patch(curve([(q * 0.02, -0.98), (q * 0.1, -0.7), (q * 0.4, -0.76), (q * 0.7, -0.62), (q * 0.5, -0.46), (0, -0.4)]), B)
            patch(curve([(q * 0.06, -0.56), (q * 0.28, -0.7), (q * 0.6, -0.56), (q * 0.7, -0.3), (q * 0.4, -0.3), (q * 0.12, -0.38)]), E)
        patch(curve([(0, -1.0), (0.06, -0.7), (0.03, -0.44), (-0.03, -0.44), (-0.06, -0.7)]), E)
        patch(curve([(-0.24, -0.02), (-0.22, -0.26), (0, -0.36), (0.22, -0.26), (0.24, -0.02), (0, 0.1)]), B)
    elif kind == "sloth":
        patch(curve([(0, -0.84), (0.34, -0.76), (0.5, -0.48), (0.44, -0.16), (0.2, -0.02), (0, 0.0), (-0.2, -0.02), (-0.44, -0.16), (-0.5, -0.48), (-0.34, -0.76)]), B)
        for q in (-1, 1):
            patch(limb([(q * 0.14, -0.54), (q * 0.3, -0.5), (q * 0.54, -0.32)], 0.15, 0.1), E)
    elif kind == "cow":
        patch(curve([(0.02, -1.0), (0.5, -1.0), (0.6, -0.56), (0.34, -0.44), (0.1, -0.62)]), E)
    elif kind == "monkey":
        patch(_union_pts(oval(-0.18, -0.54, 0.24, 0.27), oval(0.18, -0.54, 0.24, 0.27), oval(0, -0.2, 0.4, 0.27)), B)
    elif kind == "robot":
        patch(curve([(0, -0.84), (0.42, -0.82), (0.47, -0.72), (0.47, -0.24), (0.42, -0.14), (0, -0.12), (-0.42, -0.14), (-0.47, -0.24), (-0.47, -0.72), (-0.42, -0.82)]), "#1E2440")
        patch([(-0.38, -0.78), (-0.24, -0.78), (-0.4, -0.5), (-0.44, -0.5), (-0.44, -0.74)], "#3A4470")
    elif kind == "astronaut":
        patch(curve([(0, -0.86), (0.34, -0.78), (0.48, -0.5), (0.38, -0.2), (0, -0.1), (-0.38, -0.2), (-0.48, -0.5), (-0.34, -0.78)]), "#3B2A6E")
        patch(oval(-0.26, -0.7, 0.1, 0.045, -0.6), "#8A78D0")
    elif kind == "skeleton":
        for q in (-1, 1):
            patch(oval(q * 0.23, -0.52, 0.155, 0.18, q * 0.15), E)
            patch(limb([(q * 0.62, -0.3), (q * 0.42, -0.24)], 0.02, 0.05), D)
        patch(curve([(0, -0.38), (0.06, -0.26), (0.02, -0.28), (-0.02, -0.28), (-0.06, -0.26)]), E)
        for q in (-0.14, 0, 0.14):
            patch([(q - 0.012, -0.06), (q + 0.012, -0.06), (q + 0.012, 0.06), (q - 0.012, 0.06)], E)
    elif kind == "brain":
        for P in ([(0, -0.82), (0.03, -0.62), (-0.02, -0.46)], [(-0.5, -0.72), (-0.34, -0.6), (-0.44, -0.46), (-0.3, -0.4)], [(0.46, -0.76), (0.3, -0.62), (0.44, -0.5), (0.34, -0.42)], [(-0.2, -0.84), (-0.24, -0.68), (-0.12, -0.6)], [(0.18, -0.84), (0.14, -0.7), (0.22, -0.6)],
                  [(-0.72, -0.12), (-0.58, -0.06), (-0.64, 0.08)], [(0.7, -0.06), (0.56, 0.0), (0.6, 0.14)], [(-0.4, 0.4), (-0.34, 0.26), (-0.2, 0.28)], [(0.36, 0.4), (0.3, 0.26), (0.16, 0.3)], [(-0.74, -0.38), (-0.6, -0.34), (-0.56, -0.22)], [(0.74, -0.34), (0.6, -0.32)]):
            t.line(curve(P, False), 1.1, mix(D, ink, 0.3))
    elif kind == "heart":
        patch(oval(-0.46, -0.6, 0.075, 0.15, 0.7), B)
    elif kind == "pumpkin":
        for q in (-1, 1):
            for r, w_ in ((0.3, 0.9), (0.62, 0.8)):
                t.line(curve([(q * r * 0.7, -0.66 + r * 0.08), (q * r * 1.12, 0.0), (q * r * 0.72, 0.68 - r * 0.1)], False), w_, D)
    elif kind == "cactus":
        for q in (-0.22, 0.0, 0.22):
            t.line(curve([(q * 0.8, -0.84 - 0.1 * (q == 0)), (q, -0.62), (q * 1.05, -0.56)], False) if q else [(0, -0.92), (0, -0.66)], 0.9, D)
            t.line(curve([(q * 1.05, 0.08), (q * 1.05, 0.4), (q * 0.8, 0.64)], False), 0.9, D)
        for a, b in ((-0.34, -0.5), (0.35, -0.44), (-0.12, 0.2), (0.12, 0.4), (-0.32, 0.3), (0.33, 0.16)):
            t.line([(a - 0.025, b - 0.03), (a, b), (a + 0.025, b - 0.03)], 0.7, B)
    elif kind == "ghost":
        patch(oval(-0.3, -0.76, 0.05, 0.09, 0.6), D)
    t._add(head, None, ink, t.w)
    if kind == "raccoon" or kind == "fox":
        for q in (-1, 1):
            t.line([(q * 0.4, -0.18), (q * 0.7, -0.2)], 0.55)
    if kind == "cat":
        for q in (-1, 1):
            for k in (0, 0.09):
                t.line([(q * 0.42, -0.24 + k), (q * 0.76, -0.28 + k * 1.7)], 0.55)
    # ---- muzzle and nose
    if kind == "bear":
        t.part(oval(0, -0.24, 0.25, 0.19), B, None, w=0.7)
        t.flat(oval(0, -0.35, 0.095, 0.065), E)
        t.flat(oval(-0.03, -0.37, 0.025, 0.016), white)
    elif kind == "capybara":
        t.part(curve([(-0.24, -0.52), (0, -0.56), (0.24, -0.52), (0.33, -0.26), (0.24, -0.03), (0, 0.0), (-0.24, -0.03), (-0.33, -0.26)]), D, None, w=0.8)
        for q in (-1, 1):
            t.flat(oval(q * 0.12, -0.42, 0.05, 0.034, q * 0.4), ink)
    elif kind == "pig":
        t.part(oval(0, -0.33, 0.2, 0.135), mix(A, E, 0.45), None, w=0.8)
        for q in (-1, 1):
            t.flat(oval(q * 0.075, -0.33, 0.03, 0.05), mix(E, ink, 0.45))
    elif kind == "koala":
        t.part(curve([(0, -0.52), (0.115, -0.46), (0.125, -0.28), (0, -0.2), (-0.125, -0.28), (-0.115, -0.46)]), E, None, w=0.6)
        t.flat(oval(-0.04, -0.42, 0.03, 0.05, 0.2), mix(E, white, 0.55))
    elif kind in ("cat", "bunny"):
        t.flat(curve([(-0.065, my - 0.12), (0.065, my - 0.12), (0, my - 0.055)]), E if kind == "bunny" else mix(E, ink, 0.12))
    elif kind == "goat":
        for q in (-1, 1):
            t.line([(q * 0.05, -0.28), (q * 0.1, -0.31)], 1.1)
    elif kind in ("frog", "croc", "axolotl"):
        z = {"frog": -0.6, "croc": -0.62, "axolotl": -0.4}[kind]
        for q in (-1, 1):
            t.flat(oval(q * (0.05 if kind != "croc" else 0.12), z, 0.018 if kind != "croc" else 0.03, 0.013 if kind != "croc" else 0.045), mix(D, ink, 0.6))
    elif kind in ("dog", "panda", "fox", "raccoon"):
        y0 = {"dog": -0.34, "panda": -0.36, "fox": -0.27, "raccoon": -0.3}[kind]
        t.flat(curve([(-0.09, y0 - 0.03), (0, y0 - 0.06), (0.09, y0 - 0.03), (0.05, y0 + 0.05), (0, y0 + 0.07), (-0.05, y0 + 0.05)]), E)
        t.flat(oval(-0.03, y0 - 0.02, 0.022, 0.014), white)
    elif kind == "sloth":
        t.flat(curve([(-0.11, -0.37), (0, -0.4), (0.11, -0.37), (0.08, -0.27), (0, -0.25), (-0.08, -0.27)]), mix(E, ink, 0.4))
    elif kind == "cow":
        t.part(curve([(-0.3, -0.36), (0, -0.42), (0.3, -0.36), (0.4, -0.16), (0.28, 0.02), (0, 0.06), (-0.28, 0.02), (-0.4, -0.16)]), B, None, w=0.8)
        for q in (-1, 1):
            t.flat(oval(q * 0.14, -0.27, 0.04, 0.055, q * 0.2), mix(B, ink, 0.5))
    elif kind == "monkey":
        for q in (-1, 1):
            t.flat(oval(q * 0.04, -0.34, 0.02, 0.014), D)
    # ---- mouth
    pen = {"robot": "#5CF2FF", "astronaut": "#CDEBFF"}.get(kind, ink)
    dot = pen if pen != ink else "#1C1622"
    red, tongue = "#8A1F35", "#FF7F92"
    how = {"happy": "open", "laugh": "wide", "love": "smile", "sleepy": "oh", "cry": "wail", "angry": "grit", "shock": "gasp", "party": "wide", "cool": "smirk", "coffee": "smile", "think": "flat", "shy": "small", "music": "smile", "dizzy": "wavy"}[mood]
    mc = white if kind == "capybara" else pen                                 # a dark snout needs a light line

    def mouth(y, w):
        k = w
        if how in ("open", "wide", "wail"):
            h = {"open": 0.85, "wide": 1.25, "wail": 1.0}[how] * w
            top = -0.02
            R = curve([(-k, y + top), (0, y + top + 0.02), (k, y + top), (k * 0.72, y + h * 0.7), (0, y + h), (-k * 0.72, y + h * 0.7)]) if how != "wail" else curve([(-k * 0.9, y + h * 0.85), (-k * 0.62, y + 0.1 * h), (0, y - 0.1 * h), (k * 0.62, y + 0.1 * h), (k * 0.9, y + h * 0.85), (0, y + h * 0.7)])
            M = t.ps([R])
            t._add(M, red, rim=False)
            t._add(_clip(t.ps([oval(0, y + h * (1.0 if how != "wail" else 0.85), k * 0.6, h * 0.42)]), M, AND), tongue, rim=False)
            t._add(M, None, pen, t.w * 0.9)
        elif how in ("oh", "gasp"):
            z = 0.42 if how == "oh" else 0.7
            M = t.ps([oval(0, y + 0.04, w * z * 0.8, w * z)])
            t._add(M, red, pen, t.w * 0.8, rim=False)
        elif how == "grit":
            R = [(-k, y + 0.1), (-k * 0.6, y), (k * 0.6, y), (k, y + 0.1), (k * 0.7, y + 0.12), (-k * 0.7, y + 0.12)]
            t._add(t.ps([curve(R)]), white, pen, t.w * 0.8, rim=False)
            for q in (-0.35, 0, 0.35):
                t.line([(q * k, y + 0.0), (q * k, y + 0.115)], 0.55, pen)
        elif how == "wavy":
            t.line([(k * (i / 12 - 1), y + 0.05 + 0.03 * math.sin(i * 0.8)) for i in range(25)], 1.1, mc)
        elif how == "smirk":
            t.line(curve([(-k * 0.8, y + 0.03), (0, y + 0.075), (k * 0.8, y + 0.0), (k * 1.0, y - 0.05)], False), 1.0, mc)
        elif how == "flat":
            t.line([(-k * 0.55, y + 0.05), (k * 0.5, y + 0.02)], 1.0, mc)
        else:
            z = 0.55 if how == "small" else 1.0
            if kind in ("cat", "bunny", "bear", "koala", "pig", "capybara", "goat"):
                t.line(curve([(-k * z, y - 0.02), (-k * 0.55 * z, y + 0.055), (0, y - 0.02)], False), 1.0, mc)
                t.line(curve([(0, y - 0.02), (k * 0.55 * z, y + 0.055), (k * z, y - 0.02)], False), 1.0, mc)
            else:
                t.line(curve([(-k * z, y - 0.03), (-k * 0.5 * z, y + 0.06), (0, y + 0.085), (k * 0.5 * z, y + 0.06), (k * z, y - 0.03)], False), 1.0, mc)
    if beak:
        y, w = my - 0.05, mw * 1.25
        deep = mix(E, "#A02A10", 0.35)
        if how in ("open", "wide", "wail", "gasp", "oh"):
            h = {"open": 0.2, "wide": 0.28, "wail": 0.24, "gasp": 0.24, "oh": 0.12}[how]
            M = t.part(curve([(-w * 0.8, y), (0, y + 0.02), (w * 0.8, y), (w * 0.55, y + h * 0.8), (0, y + h), (-w * 0.55, y + h * 0.8)]), red)
            t._add(_clip(t.ps([oval(0, y + h * 0.85, w * 0.5, h * 0.42)]), M, AND), tongue, rim=False)
            t._add(M, None, deep, t.w * 1.2)
            t._add(M, None, pen, t.w * 0.8)
        elif how == "grit":
            t.part(curve([(-w * 0.75, y + 0.09), (0, y + 0.03), (w * 0.75, y + 0.09), (w * 0.4, y + 0.13), (0, y + 0.12), (-w * 0.4, y + 0.13)]), deep)
        else:
            t.part(curve([(-w * 0.66, y + 0.01), (0, y + 0.03), (w * 0.66, y + 0.01), (w * 0.4, y + 0.1), (0, y + 0.12), (-w * 0.4, y + 0.1)]), deep)
        up = -0.03 if how in ("smile", "small", "open", "wide", "smirk") else 0.05
        t.part(curve([(-w, y + up * 0.6), (-w * 0.5, y - 0.07), (0, y - 0.115), (w * 0.5, y - 0.07), (w, y + up * 0.6), (w * 0.5, y + 0.035), (0, y + 0.05), (-w * 0.5, y + 0.035)]), E, mix(E, "#A02A10", 0.2), (0.0, 0.05))
        for q in (-1, 1):
            t.line([(q * 0.045, y - 0.055), (q * 0.055, y - 0.045)], 0.8, pen)
    else:
        mouth(my, mw)
        if kind == "croc" and how in ("smile", "smirk", "flat", "small", "open", "wide"):          # two teeth
            for q in (-1, 1):
                t._add(t.ps([[(q * mw * 0.62, my - 0.005 + (0.04 if how in ("smile",) else 0)), (q * mw * 0.36, my + (0.06 if how == "smile" else 0.0)), (q * mw * 0.48, my + 0.12)]]), white, pen, t.w * 0.55, rim=False)
        if kind == "bunny" and how in ("smile", "small", "smirk", "flat"):
            t._add(t.ps([[(-0.045, my + 0.0), (0.045, my + 0.0), (0.04, my + 0.09), (-0.04, my + 0.09)]]), white, pen, t.w * 0.6, rim=False)
    # ---- blush
    if mood in ("happy", "love", "shy", "party", "coffee", "laugh", "music", "sleepy"):
        bx = ex + {"frog": 0.2, "croc": 0.2, "axolotl": 0.12, "capybara": 0.1}.get(kind, 0.16)
        r = 0.1 if mood in ("shy", "love") else 0.075
        c = mix("#1E2440" if kind == "robot" else "#3B2A6E" if kind == "astronaut" else A if kind != "penguin" else B, "#FF5A7A", 0.55 if mood in ("shy", "love") else 0.42)
        for q in (-1, 1):
            patch(oval(q * bx, by, r * 1.25, r * 0.78), c)
    # ---- eyes
    up = kind in ("frog", "croc")
    look = {"happy": "dot", "laugh": "arc", "love": "heart", "sleepy": "shut", "cry": "squeeze", "angry": "mad", "shock": "round", "party": "wink", "cool": "glasses", "coffee": "arc", "think": "upward", "shy": "aside", "music": "shut", "dizzy": "spiral"}[mood]
    pen0, dim = pen, kind in ("panda", "raccoon", "skeleton", "sloth")
    for q in (-1, 1):
        x0 = q * ex
        pen = pen0
        k = look
        if k == "wink":
            k = "arc" if q == 1 else "dot"
        if dim and k in ("arc", "shut", "squeeze"):
            pen = "#FFF8EC"
        if dim and k in ("dot", "mad"):
            t.flat(oval(x0, ey, er * 1.28, er * 1.5), white)
        if up and k in ("dot", "mad", "round", "upward", "aside"):
            t._add(t.ps([oval(x0, ey, er * 1.2)]), white, pen, t.w * 0.7, rim=False)
        if k in ("dot", "upward", "aside", "mad"):
            dx, dy = {"upward": (0.03, -0.04), "aside": (0.04, 0.03), "mad": (-q * 0.015, 0.01)}.get(k, (0, 0))
            r = er * (0.78 if up else 1.0)
            if not up and k in ("upward", "aside"):
                t._add(t.ps([oval(x0, ey, er * 1.35, er * 1.5)]), white, pen, t.w * 0.7, rim=False)
                r = er * 0.85
            t.flat(oval(x0 + dx, ey + dy, r * 0.92, r * 1.18), dot)
            t.flat(oval(x0 + dx - r * 0.3, ey + dy - r * 0.45, r * 0.34, r * 0.4), white)
            t.flat(oval(x0 + dx + r * 0.32, ey + dy + r * 0.45, r * 0.16), white)
        elif k in ("arc", "shut"):
            d = -1 if k == "arc" else 1
            t.line([(x0 + er * 1.15 * math.cos(a), ey + 0.02 * d + d * er * 0.8 * math.sin(a)) for a in (math.pi * i / 12 for i in range(13))], 1.35, pen)
            if k == "shut":
                t.line([(x0 + q * er * 1.0, ey + er * 0.5), (x0 + q * er * 1.45, ey + er * 0.85)], 1.0, pen)
        elif k == "heart":
            t.part(heart(x0, ey, er * 1.65, q * 0.1), "#F2304F", None, w=0.7)
            t.flat(oval(x0 - er * 0.65, ey - er * 0.6, er * 0.24, er * 0.32, 0.5), "#FFC2CE")
        elif k == "spiral":
            t._add(t.ps([oval(x0, ey, er * 1.6)]), white, pen if pen == ink else None, t.w * 0.7, rim=False)
            t.line([(x0 + er * 1.25 * i / 40 * math.cos(q * i * 0.36), ey + er * 1.25 * i / 40 * math.sin(q * i * 0.36)) for i in range(41)], 0.9, dot if pen == ink else ink)
        elif k == "squeeze":
            t.line([(x0 + q * er * 1.0, ey - er * 0.85), (x0 - q * er * 0.8, ey), (x0 + q * er * 1.0, ey + er * 0.85)], 1.35, pen)
        elif k == "round":
            t._add(t.ps([oval(x0, ey, er * 1.55, er * 1.75)]), white, pen, t.w * 0.8, rim=False)
            t.flat(oval(x0, ey, er * 0.42), dot)
        pen = pen0
        if mood == "angry":
            t.line([(x0 - q * er * 1.3, ey - er * 0.75), (x0 + q * er * 1.3, ey - er * 1.75)], 2.0, pen)
        elif mood in ("cry", "shock", "shy"):
            h = 2.1 if mood != "shock" else 2.5
            t.line([(x0 - q * er * 0.9, ey - er * (h + 0.35)), (x0 + q * er * 0.9, ey - er * h * 0.86)], 1.2, pen)
        elif mood == "think":
            t.line([(x0 - er * 0.9, ey - er * (2.3 if q > 0 else 1.8)), (x0 + er * 0.9, ey - er * (2.5 if q > 0 else 1.8))], 1.2, pen)
    if look == "glasses":
        W = ex + er * 2.1
        z = ey
        t.part(curve([(-W, z - 0.12), (-W * 0.5, z - 0.13), (0, z - 0.09), (W * 0.5, z - 0.13), (W, z - 0.12), (W * 0.94, z + 0.07), (W * 0.62, z + 0.16), (W * 0.28, z + 0.1), (0, z - 0.02), (-W * 0.28, z + 0.1), (-W * 0.62, z + 0.16), (-W * 0.94, z + 0.07)]), "#241F3A", None)
        for q in (-0.62, 0.42):
            t.flat([(q * W, z - 0.08), (q * W + 0.08, z - 0.08), (q * W - 0.02, z + 0.08), (q * W - 0.09, z + 0.07)], "#8F9BE8")
    # ---- things
    t.free = mood in ("sleepy", "music", "shock", "laugh", "angry", "coffee")
    drop = lambda x, y, r, a=0.0: [(x + (px * math.cos(a) - py * math.sin(a)) * r, y + (px * math.sin(a) + py * math.cos(a)) * r) for px, py in curve([(0, -1.5), (0.55, -0.3), (0.72, 0.4), (0, 1.0), (-0.72, 0.4), (-0.55, -0.3)])]
    blue = "#6EC6F5"
    top = {"bunny": -1.0, "goat": -1.0, "duck": -1.12, "frog": -0.88, "croc": -0.86, "axolotl": -0.86, "heart": -0.74, "brain": -0.88, "pumpkin": -0.66, "alien": -1.05, "astronaut": -1.05}.get(kind, -0.99)
    if mood == "cry":
        for q in (-1, 1):
            t.part(curve([(q * (ex - 0.05), ey + 0.1), (q * (ex + 0.07), ey + 0.09), (q * (ex + 0.15), by + 0.12), (q * (ex + 0.12), by + 0.26), (q * (ex - 0.02), by + 0.22)]), blue, None, w=0.7)
            t.part(drop(q * 0.82, -0.66, 0.075, q * 0.6), blue, None, w=0.7)
    elif mood == "laugh":
        hat = any(q in wear for q in ("santa", "deer", "witch", "ears"))
        for q in (-1, 1):
            t.part(drop(q * (ex + 0.24), ey - 0.02, 0.06, q * 1.1), blue, None, w=0.7)
            for k in (0, 1) if hat else (0, 1, 2):
                a = (-0.12 if hat else -0.5) - k * 0.32
                t.line([(q * 0.84 * math.cos(a), -0.5 + 0.86 * math.sin(a)), (q * 0.97 * math.cos(a), -0.5 + 1.0 * math.sin(a))], 1.1)
    elif mood == "sleepy":
        for i, (x1, y1, r) in enumerate(((0.76, -0.98, 0.065), (0.92, -1.17, 0.09), (1.1, -1.42, 0.12))):
            t.line([(x1 - r, y1 - r), (x1 + r, y1 - r), (x1 - r, y1 + r), (x1 + r, y1 + r)], 1.3 + i * 0.25)
    elif mood == "angry":
        cx, cy = 0.8, -1.08
        for q in range(4):
            a = q * TAU / 4 + 0.4
            u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            t.line(curve([(cx + u[0] * 0.17 + w[0] * 0.05, cy + u[1] * 0.17 + w[1] * 0.05), (cx + u[0] * 0.055 + w[0] * 0.055, cy + u[1] * 0.055 + w[1] * 0.055), (cx + u[0] * 0.05 + w[0] * 0.17, cy + u[1] * 0.05 + w[1] * 0.17)], False), 1.7, "#E8263F")
        for q in (-1, 1):
            t.part(curve([(q * 0.74, -0.5), (q * 0.9, -0.62), (q * 1.04, -0.5), (q * 1.02, -0.36), (q * 0.84, -0.36)]), white, None, w=0.7)
    elif mood == "shock":
        for a in ((-2.35, -1.95, -1.2, -0.8) if kind not in ("bunny", "goat") and not wear else (-2.9, -2.6, -0.54, -0.24)):
            t.line([(0.92 * math.cos(a), -0.5 + 0.8 * math.sin(a)), (1.14 * math.cos(a), -0.5 + 1.02 * math.sin(a))], 1.6)
    elif mood == "dizzy":
        for i in range(5):
            a = 0.35 + TAU * i / 5
            t.part(star(0.62 * math.cos(a), top - 0.1 + 0.17 * math.sin(a), 0.12 + 0.02 * math.sin(a), a), "#FFD23F", None, w=0.7)
    elif mood == "love":
        for x1, y1, r, a in ((-0.8, -0.86, 0.13, -0.3), (0.86, -0.98, 0.17, 0.3), (0.96, -0.5, 0.09, 0.2), (-0.98, -0.5, 0.08, -0.2)):
            t.part(heart(x1, y1, r, a), "#FF5A7A", None, w=0.7)
        if not hold:
            t.part(heart(0, 0.5, 0.36), "#F2304F", "#C41638", (0.05, 0.06))
            t.flat(oval(-0.17, 0.36, 0.045, 0.085, 0.7), "#FFB3C1")
    elif mood == "party":
        _hat(t, top + 0.08, "#7A4BE0", "#FFD84A")
        cs = ["#FF4F6E", "#2FB7E8", "#FFC21F", "#4CC76A", "#A05AF0"]
        for i, (x1, y1) in enumerate(((-0.62, -1.2), (-0.96, -0.72), (0.6, -1.26), (1.02, -0.62), (0.92, -1.02), (-0.4, -1.42), (-1.04, 0.2), (1.06, 0.14), (0.36, -1.5))):
            a = i * 1.3
            c, s_ = math.cos(a), math.sin(a)
            t.part([(x1 + (u * c - w * s_), y1 + (u * s_ + w * c)) for u, w in ((-0.07, -0.035), (0.07, -0.035), (0.07, 0.035), (-0.07, 0.035))], cs[i % 5], None, w=0.55)
    elif mood == "coffee" and not hold:
        t.part(curve([(0.16, 0.42), (0.36, 0.4), (0.36, 0.64), (0.16, 0.66)]) , white, None, w=0.9)
        t._add(t.ps([curve([(0.17, 0.48), (0.28, 0.475), (0.28, 0.575), (0.17, 0.59)])]), B if kind not in ("capybara", "goat") else A, ink, t.w * 0.7, rim=False)
        t.part([(-0.22, 0.32), (0.22, 0.32)] + curve([(0.22, 0.32), (0.19, 0.66), (0.1, 0.76), (-0.1, 0.76), (-0.19, 0.66), (-0.22, 0.32)], False), "#FF6A5A", "#D9443A", (0.06, 0.03))
        t.part(oval(0, 0.32, 0.22, 0.05), "#6E3B22", None, w=0.9)
        t.flat(heart(0, 0.54, 0.09), white)
        for q in (-0.09, 0.09):
            t.line(curve([(q + 0.55, 0.1), (q + 0.6, 0.0), (q + 0.52, -0.08), (q + 0.58, -0.18)], False), 1.1, mix(ink, white, 0.4))
    elif mood == "think":
        from .geoart5 import _letter
        for x1, y1, h, a in ((0.78, -1.02, 0.46, 0.18), (1.04, -0.62, 0.28, 0.3)):
            P = _letter("?", "fredoka")[0]
            xs = [p[0] / SC for r in P for p in r]
            mx, k = (min(xs) + max(xs)) / 2, h / 1000
            c, s_ = math.cos(a), math.sin(a)
            Q = [[tuple(int(z * SC) for z in t.at((x1 + ((u / SC - mx) * c - (w / SC - 500) * s_) * k * t.f, y1 + ((u / SC - mx) * s_ * 1 + (w / SC - 500) * c) * k))) for u, w in r] for r in P]
            t._add(Q, "#4F8DF7", ink, t.w * 0.8)
    elif mood == "shy" and not hold:
        t.line([(0.0, 0.92), (0.02, 0.5), (0.0, 0.34)], 1.8, "#3E9A4E")
        t.flat(curve([(0.01, 0.74), (0.12, 0.64), (0.2, 0.68), (0.1, 0.76)]), "#55B85F")
        for i in range(6):
            t.part(oval(0.0 + 0.1 * math.cos(TAU * i / 6), 0.3 + 0.1 * math.sin(TAU * i / 6), 0.07), "#FF8FB3" if kind != "pig" else "#8FB8FF", None, w=0.6)
        t.part(oval(0, 0.3, 0.06), "#FFD84A", None, w=0.6)
    elif mood == "music":
        hx = max(p[0] for p in HEAD) + 0.02
        ty = min(p[1] for p in HEAD) - 0.04
        z = min(-0.4, ey + 0.08) if one else -0.4
        L = [(hx * math.cos(a), z - 0.08 + (0.08 - z + ty) * math.sin(a)) for a in (math.pi * i / 24 for i in range(25))]
        t.part(limb(L[::3], 0.11, 0.11), "#FF5A7A", None)
        for q in (-1, 1):
            t.part(oval(q * (hx + 0.01), z, 0.1, 0.19), "#3A2F6B", None)
            t.part(oval(q * (hx + 0.08), z, 0.065, 0.15), "#FF5A7A", None)
        for x1, y1, r in ((-0.96, -1.0, 0.075), (1.0, -1.08, 0.09)):
            t.part([oval(x1, y1, r, r * 0.8, -0.3)], ink)
            t.line([(x1 + r * 0.85, y1 - r * 0.1), (x1 + r * 0.95, y1 - r * 3.6), (x1 + r * 2.4, y1 - r * 2.8)], 1.5)
    t.free = False
    _wear(t, [q for q in wear if not (one and q in ("bow", "scarf"))], kind, top, A, ink, mood in ("think", "sleepy", "angry", "shock"))
    if hold:
        _hold(t, hold, ink)
    if hold == "pad":                                                         # hands at the two grips
        ARMS["grip"] = [(-0.36, 0.28), (-0.56, 0.5), (-0.36, 0.68)]
        front = [(q, "grip") for q in (-1, 1)]
    for side, how in front:
        arm(side, how)
    return t


def _page(rng, W, H, key, cast, names, grounds=GROUND, outfits=None, what="Animal", moods=MOODS):
    """A sheet of small characters. outfits: (what they wear, what they hold) to pick from, for the holiday ones."""
    bg, spots = _colors(rng, grounds)
    doc = Doc(W, H, bg)
    ch, v = rng.choice, rng.uniform
    dark = luminance(bg) < 0.2
    ink = "#2A1B2E"
    r = W / H
    n, nx = ch([(6, 3), (8, 4), (12, 4)]) if r > 1.2 else ch([(6, 2), (6, 2), (12, 3)]) if r < 0.85 else ch([(4, 2), (9, 3), (9, 3)])
    ny = math.ceil(n / nx)
    how = ch(["one", "one", "one", "mood", "mix"]) if not outfits else ch(["one", "mix", "mix"])
    K = rng.sample(list(cast), len(cast))
    M = rng.sample(list(moods), len(moods))
    F = rng.sample(outfits, len(outfits)) if outfits else None
    if how == "one":
        L = [(K[0], q) for q in M[:n]]
    elif how == "mood":
        L = [(k, M[0]) for k in (K * 2)[:n]]
    else:
        L = [((K * 2)[i], (M * 2)[i]) for i in range(n)]
    cw, chh = W / nx, H / ny
    s = min(cw / 2.75, chh / (2.95 if not outfits else 3.3))
    rim = ch([None, ("#FFFFFF", mix(bg, "#000000", 0.16)), ("#FFFFFF", mix(bg, "#000000", 0.16))]) if not dark else ("#FFFFFF", mix(bg, "#000000", 0.3))
    back = ch(["disc", "blob", "none"]) if rim is None else ch(["none", "none", "disc"])
    for i, (k, q) in enumerate(L):
        wear, hold = F[i % len(F)] if F else ((), None)
        if k == "heart" and hold == "rose":
            hold = "letter"
        if hold and q in ("cry", "shock", "think", "party", "gift"):
            hold = None
        x, y = cw * (i % nx + 0.5), chh * (i // nx + 0.5) + s * (0.22 if not outfits else 0.36)
        c = spots[i % len(spots)]
        if back == "disc":
            doc.add("Spots", Shape(polygon(oval(x, y - s * 0.12, s * 1.12, None, 0, 90)), fill=c))
        elif back == "blob":
            w = [1.12 + 0.12 * math.sin(3 * a + i) for a in (TAU * j / 14 for j in range(14))]
            doc.add("Spots", Shape(polygon(curve([(x + s * e * math.cos(TAU * j / 14), y - s * 0.12 + s * e * math.sin(TAU * j / 14)) for j, e in enumerate(w)])), fill=c))
        if rim is None:
            doc.add("Spots", Shape(polygon(oval(x, y + s * 1.03, s * 0.56, s * 0.075)), fill=mix(c if back != "none" else bg, "#000000", 0.14)))
        animal(k, q, x, y, s, ink, rng.random() < 0.5 and q not in ("sleepy", "music"), v(-0.05, 0.05), wear=wear, hold=hold).out(doc, rim)
    return doc, how, K, M, [mix(spots[0], "#000000", 0.0)] + spots[1:3], bg


def _tell(key, how, K, M, names, spots, bg, what, kinds, extra=""):
    if how == "one":
        nm = names[K[0]]
        title = f"Cute Cartoon {nm} Character Sticker Set{extra}, {SAY[M[0]]}, {SAY[M[1]]}, {SAY[M[2]]} And More Moods"
        words = [f"Cute {nm} Stickers", f"{nm} Emotions Set", f"Funny {nm} Character"]
        tags = [nm.lower()]
    else:
        title = f"Cute Cartoon {what} Sticker Set{extra}, {names[K[0]]}, {names[K[1]]}, {names[K[2]]} And Friends " + (f"All {SAY[M[0]]}" if how == "mood" else "In Different Moods")
        words, tags = [f"Cute {what} Stickers", f"{what} Emotions Set", f"Funny {what} Characters"], [names[k].lower() for k in K[:3]]
    return _info(key, words[0], title, words, "Little characters, each in another mood.", tags + kinds + ["cute", "cartoon", "sticker", "emotion", "kawaii", "funny", "expression", "character", "mascot", "feelings"], spots, bg)


def mood_animals(rng, W, H, pal=None):
    doc, how, K, M, sp, bg = _page(rng, W, H, "mood_animals", KINDS, NAMES)
    return doc, _tell("mood_animals", how, K, M, NAMES, sp, bg, "Animal", ["animals", "kids"])


def mood_folk(rng, W, H, pal=None):
    doc, how, K, M, sp, bg = _page(rng, W, H, "mood_folk", FOLK, FOLKS)
    return doc, _tell("mood_folk", how, K, M, FOLKS, sp, bg, "Monster And Robot", ["monster", "creature"])


FUR = ("bear", "cat", "dog", "panda", "fox", "penguin", "raccoon", "pig", "koala", "bunny", "cow", "frog", "capybara", "duck", "sloth")
HOLIDAY = {
    "mood_xmas": ("Christmas Animal", " In Santa Hats And Scarves", FUR, NAMES, [("#D93A3F", ["#F06A62", "#B82832", "#E8584F"]), ("#1F6B4F", ["#2F8A66", "#17553E", "#3F9A74"]), ("#DCEFFA", ["#FFFFFF", "#BFE0F2", "#FFD9D6"]), ("#FFF4E3", ["#F7C9C0", "#C5E3CB", "#FFE0A0"])],
                  [(("santa", "scarf"), "cane"), (("deer", "scarf"), None), (("santa",), "gift"), (("santa", "scarf"), None), (("deer", "bow"), "gift"), (("scarf",), "cane")], ["happy", "laugh", "love", "sleepy", "coffee", "shy", "shock", "cry", "angry", "cool", "music", "think"],
                  ["christmas", "santa hat", "reindeer antlers", "holiday", "winter", "xmas"]),
    "mood_love": ("Valentine Animal", " With Roses And Love Letters", FUR + ("heart",), {**NAMES, "heart": "Heart"}, [("#FFD6E0", ["#FFFFFF", "#FFB3C6", "#FFE9B8"]), ("#F2304F", ["#FF6A80", "#D11E3E", "#FF8FA0"]), ("#FFF1F4", ["#FFC9D6", "#FFE0A8", "#E3D3FA"]), ("#5A1F4A", ["#8A2F6A", "#A83A5E", "#73306E"])],
                  [(("bow",), "letter"), (("wings",), None), (("bow",), "rose"), (("wings",), "letter"), (("bow",), "love_gift"), ((), "rose")], ["happy", "laugh", "love", "shy", "coffee", "cry", "sleepy", "angry", "shock", "think", "cool"],
                  ["valentines day", "love", "heart", "love letter", "rose", "romantic"]),
    "mood_spooky": ("Halloween Character", " In Witch Hats", ("ghost", "pumpkin", "skeleton", "devil", "cat", "frog", "raccoon", "brain", "alien", "fox", "panda", "bunny"), {**NAMES, **FOLKS}, [("#2A1B45", ["#4A2F78", "#FF9130", "#3A6A58"]), ("#FF9130", ["#FFB45E", "#E8701C", "#FFD27A"]), ("#1E2A44", ["#34507A", "#6A3F8A", "#8A5A2F"]), ("#D8C8F5", ["#FFFFFF", "#BCA3EC", "#FFD9A8"])],
                    [(("witch", "cape"), "bucket"), ((), "bucket"), (("witch",), None), (("cape",), None), (("witch",), "bucket"), ((), None)], ["happy", "laugh", "love", "sleepy", "cry", "angry", "shock", "cool", "shy", "coffee", "music", "dizzy"],
                    ["halloween", "spooky", "witch hat", "trick or treat", "october"]),
    "mood_easter": ("Easter Animal", " With Bunny Ears And Eggs", tuple(k for k in FUR if k != "bunny"), NAMES, [("#D9F2C8", ["#FFFFFF", "#FFE98F", "#FFC9DC"]), ("#FFEFA8", ["#FFFFFF", "#FFC9DC", "#BFE8F2"]), ("#CDEBFF", ["#FFFFFF", "#FFE98F", "#D9F2C8"]), ("#E6DAFF", ["#FFFFFF", "#FFD3DE", "#D9F2C8"])],
                    [(("ears", "bow"), "egg"), (("ears",), "basket"), (("ears", "bow"), None), (("ears",), "egg"), (("ears", "bow"), "basket")], ["happy", "laugh", "love", "shy", "coffee", "shock", "sleepy", "angry", "cool", "think"],
                    ["easter", "bunny ears", "easter eggs", "spring", "egg hunt"])}


def _holiday(key):
    what, extra, cast, names, grounds, fits, moods, tags = HOLIDAY[key]

    def make(rng, W, H, pal=None):
        doc, how, K, M, sp, bg = _page(rng, W, H, key, cast, names, grounds, fits, what, moods)
        return doc, _tell(key, how, K, M, names, sp, bg, what, tags, extra)
    return make


STYLES = {"mood_animals": "Animals with moods (stickers)", "mood_folk": "Monsters and robots with moods", "mood_xmas": "Christmas animals with moods", "mood_love": "Valentine animals with moods", "mood_spooky": "Halloween characters with moods", "mood_easter": "Easter animals with moods"}
GENERATORS = {"mood_animals": mood_animals, "mood_folk": mood_folk, **{k: _holiday(k) for k in HOLIDAY}}
