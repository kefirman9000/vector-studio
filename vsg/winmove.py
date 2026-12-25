"""How trails of computer windows move in a video.

A trail is a list of places in a row. All the trails of a picture share one clock here: they start together, move together
and stop together, however many places each has. The window at the end of a trail glides from place to place and leaves its
copies behind, so nothing jumps, at any frame rate."""
import math
import random

from . import anim

TAU = math.tau
WAYS = {"auto": "Auto (another one for every design)", "grow": "Grow, then pull back in", "run": "Run through (the end chases the start)",
        "flow": "Windows stream along the trails", "colors": "Colors stream along the trails", "ripple": "Ripples run along the trails", "hover": "Hover and wiggle",
        "breathe": "Breathe in and out", "turn": "Turn round the middle", "mix": "Everything at once (stream, wiggle, colors)"}


def ease(x):
    """0..1, soft at both ends and even in between."""
    x = min(1.0, max(0.0, x))
    a = 0.16
    k = 1 / (1 - a)
    if x < a:
        return k * x * x / (2 * a)
    if x > 1 - a:
        return 1 - k * (1 - x) ** 2 / (2 * a)
    return k * (x - a / 2)


def soft(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def tri(x):
    """There and back again; tri(x) = x from 0 to 1."""
    x %= 2.0
    return x if x <= 1 else 2 - x


class Moves:
    """One picture's movement. rng is only looked at, so the design itself stays as it is.
    middle: the picture is built round its middle. colour: the trails have colours that can stream."""

    def __init__(o, rng, W, H, middle=False, colour=True, default=None):
        from .params import get
        o.T, o.W, o.H, o.middle = anim.t(), W, H, middle
        o.amt = {"calm": 0.55, "lively": 1.8}.get(anim._ACT.get(), 1.0)
        r = random.Random()
        r.setstate(rng.getstate())
        w = getattr(get(), "win_motion", "auto")
        if w not in WAYS or w == "auto":
            w = default or r.choice(["grow"] * 4 + ["run"] * 3 + ["flow"] * 2 + ["mix"] * 3 + ["ripple"] + ["hover"] * 3 + (["breathe", "breathe", "turn", "turn"] if middle else []))
        if w == "colors" and not colour:
            w = "flow"
        o.way, o.side = w, r.choice([-1, 1])
        secs = anim.seconds()
        o.lo, o.hi, o.open = 0.0, 1.0, 1.0
        T = o.T
        if T is None:
            return
        fast = o.amt ** 0.5
        if w == "grow":
            o.hi = ease((T - 0.05) / 0.48) if T < 0.61 else 1 - ease((T - 0.61) / 0.36)
        elif w == "run":
            o.hi, o.lo = ease((T - 0.05) / 0.48), ease((T - 0.47) / 0.48)
            o.open = soft(T / 0.045) * (1 - soft((T - 0.955) / 0.045))        # it opens where the trail begins and shuts where that ends
        # whole numbers of rounds in a loop, so that the last picture meets the first
        o.rounds = lambda period: anim.per_loop(period / fast)
        o.stream = w in ("flow", "mix")
        o.colours = colour and w in ("colors", "mix", "breathe", "turn", "hover")
        o.steps = max(1, round(secs * min(9.0, 5.5 * fast)))                  # places a window moves on in one loop

    def click(o):
        """The pointer presses the first window just before the trail sets off."""
        return o.T is not None and o.way in ("grow", "run") and 0.015 < o.T < 0.055

    def col(o, f):
        """Where in the run of colours the place f of a trail is now."""
        return f if o.T is None or not o.colours else tri(f + 2 * o.T * o.rounds(9))

    def spot(o, x, y, w, h, z, f, line=None, ring=0):
        """A place, moved. (x, y): upper left corner. line: the way the trail runs there."""
        if o.T is None or o.way in ("grow", "run", "flow", "colors"):
            return x, y, w, h, z
        T, W, H = o.T, o.W, o.H
        cx, cy = x + w / 2, y + h / 2
        if o.way in ("ripple", "mix"):
            a = (0.055 if o.way == "ripple" else 0.035) * o.amt ** 0.8 * math.sin(TAU * (1.6 * f - T * o.rounds(5)))
            if o.middle:
                k = 1 - 0.5 * abs(0.055 * o.amt ** 0.8) + a * 1.5
                cx, cy = W / 2 + (cx - W / 2) * k, H / 2 + (cy - H / 2) * k
            elif line:
                n = math.hypot(*line) or 1.0
                m = min(W, H) * a
                cx, cy = cx - line[1] / n * m, cy + line[0] / n * m
        elif o.way == "hover":                                                # the whole trail floats, and a wiggle runs through it
            m, p = min(W, H) * o.amt ** 0.8, TAU * T
            r = o.rounds
            wig = 0.020 * math.sin(TAU * 3.2 * f - p * r(2.4)) * (0.35 + 0.65 * math.sin(math.pi * min(1, f * 1.1)))
            if o.middle:
                k = 1 - 0.05 * o.amt ** 0.8 + 0.035 * o.amt ** 0.8 * math.sin(p * r(4)) + 2.2 * wig * o.amt ** 0.8
                a = 0.07 * o.amt ** 0.8 * math.sin(p * r(6.5) - 1.2 * f)
                u, v = (cx - W / 2) / W * k, (cy - H / 2) / H * k
                cx, cy = W * (0.5 + u * math.cos(a) - v * math.sin(a)), H * (0.5 + u * math.sin(a) + v * math.cos(a))
            else:
                if line:
                    n = math.hypot(*line) or 1.0
                    cx, cy = cx - line[1] / n * m * wig, cy + line[0] / n * m * wig
                cx, cy = cx + m * 0.012 * math.sin(p * r(6) + 1 + ring), cy + m * 0.026 * math.sin(p * r(3.6) - 1.5 * f)
        elif o.way == "breathe":
            k = 1 - min(0.75, 0.42 * o.amt ** 0.7) * (0.5 - 0.5 * math.cos(TAU * (T * o.rounds(8) - 0.10 * math.sin(math.pi * f))))
            g = 0.5 + 0.5 * k if o.middle else 1
            cx, cy = W / 2 + (cx - W / 2) * k, H / 2 + (cy - H / 2) * k
            w, h, z = w * g, h * g, z * g
        elif o.way == "turn":
            u, v = (cx - W / 2) / W, (cy - H / 2) / H
            if o.middle:
                a = TAU * T * o.side * (-1 if ring % 2 else 1) * (1 if o.amt < 1.5 else 2)
            else:
                a = 0.22 * o.amt ** 0.7 * math.sin(TAU * T * o.rounds(9)) * (0.6 + 0.4 * math.cos(TAU * f))
            c, s = math.cos(a), math.sin(a)
            u, v = u * c - v * s, u * s + v * c
            cx, cy = W * (0.5 + u), H * (0.5 + v)
        if not o.middle:                                                      # on the page, as in the still picture
            cx, cy = min(max(cx, w / 2), W - w / 2), min(max(cy, h / 2), H - h / 2)
        return cx - w / 2, cy - h / 2, w, h, z

    def along(o, n, f0=0.0):
        """The places of a trail of n windows that are taken now, 0..1, the lowest one first."""
        if n < 2:
            return [0.0]
        q = n - 1
        if o.T is None:
            return [j / q for j in range(n)]
        if o.stream:                                                          # both ends lie still; what comes and goes does so there, unseen
            d = (o.T * o.steps) % 1.0
            return [0.0] + [(j + d) / q for j in range(q) if j + d > 1e-6] + [1.0]
        lo, hi = o.lo, o.hi
        out = [j / q for j in range(n) if lo - 1e-9 <= j / q <= hi + 1e-9]
        if not out or out[-1] < hi - 1e-7:
            out.append(hi)                                                    # the one that moves
        if out[0] > lo + 1e-7:
            out.insert(0, lo)
        return out

    def draw(o, trails, nested=False, over=None):
        """What to draw, lowest first: (trail, f, place, is it the front one). trails: lists of places (x, y, w, h, z, colour);
        nested: trail by trail; otherwise all side by side. over(q, f): what lies on top among windows of the same moment."""
        out = []
        for q, P in enumerate(trails):
            F = o.along(len(P))
            for f in F:
                u = f * (len(P) - 1)
                i = min(len(P) - 1, int(u + 1e-9))
                k = min(len(P) - 1, i + 1)
                p = u - i if k > i else 0.0
                A, B = P[i], P[k]
                x, y, w, h, z, c = (a + (b - a) * p for a, b in zip(A, B))
                L = P[max(0, i - 1)]
                N = P[min(len(P) - 1, k + 1)]
                l0, l1 = (B[0] - L[0], B[1] - L[1]), (N[0] - A[0], N[1] - A[1])
                line = (l0[0] + (l1[0] - l0[0]) * p, l0[1] + (l1[1] - l0[1]) * p)
                x, y, w, h, z = o.spot(x, y, w, h, z, f, line, q)
                if o.open < 0.999:
                    k = max(0.02, o.open)
                    x, y, w, h, z = x + w * (1 - k) / 2, y + h * (1 - k) / 2, w * k, h * k, z * k
                out.append((q, f, (x, y, w, h, z, o.col(c)), f == F[-1]))
        if not nested:
            out.sort(key=lambda e: (round(e[1], 7), over(e[0], e[1]) if over else e[0]))
        return out
