"""How wax moves in a lava lamp.

Lumps go up on one side of a lane and come down on the other, so that two never run through each other. What meets, merges:
a small lump catches up with a large one, or comes down on it from above, is swallowed, and the large one grows and wobbles; or a
lump gets too big and lets a piece of itself sink back. Everything is a function of the place on the way alone, and in one loop
every lump moves on to the place of the next: so a video closes, however slow the wax is."""
import math

from . import anim

TAU = math.tau
SOFT = 0.0026                                                                 # how readily wax melts together (geoart62._melt), at scale 1


def soft01(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def drift(f, a=0.32, b=0.26):
    """The way of a lump from 0 to 1: it sets off slowly, drifts at one speed and settles softly. It never falls."""
    f = min(1.0, max(0.0, f))
    k = 1 / (1 - (a + b) / 2)
    return k * f * f / (2 * a) if f < a else 1 - k * (1 - f) ** 2 / (2 * b) if f > 1 - b else k * (f - a / 2)


def _lump(x, y, r, s, fast, wob=0.0):
    """One lump: a ball with a tail behind it (s: +1 while it rises); wob: how much wider than high it is just now."""
    # always the same five balls, even where they lie on one another: balls that melt together swell a little with every one more,
    # so none may come or go from one moment to the next
    a, q = r * 0.34 * wob, r * (1 - 0.16 * abs(wob))
    return [(x, y, r * (1 - 0.10 * abs(wob))), (x, y + s * r * 0.62 * fast, r * (1 - 0.26 * fast)), (x, y + s * r * 1.15 * fast, r * (1 - 0.50 * fast))] + ([(x - a, y, q), (x + a, y, q)] if wob > 0 else [(x, y - a, q), (x, y + a, q)])


def lamp(rng, w, h, m, size=1.0, busy=1.0, top=0.0, low=None, pace=1.0):
    """The free lumps in a box w x h at the present moment -> [(x, y, radius)]. m: the scale; top, low: where the wax of the pools begins."""
    v, ch, live = rng.uniform, rng.choice, anim.t() is not None
    t = anim.t() if live else 0.0
    low = h if low is None else low
    # lanes side by side, each as wide as its lumps need going up and coming down
    lanes, x, k = [], 0.0, m * size
    while x < w * 1.02 or not lanes:
        r = k * (ch([v(0.052, 0.070), v(0.080, 0.105), v(0.112, 0.145)]) if len(lanes) % 3 else v(0.105, 0.145))
        e = math.sqrt(r * r + 2.7 * SOFT * m * m) * 1.03                      # as near as another may come before the two melt together
        a = e * v(1.0, 1.08)
        lanes.append((x + a + e * 0.85, r * 0.86, a))                                   # room for what it swallows on the way
        x += 2 * (a + e) + k * v(0.0, 0.03) / busy
    fit = w / max(1e-6, x)                                                    # all of them over the whole width, none cut off
    if fit < 0.97 and len(lanes) > 1:
        lanes.pop()
        fit = w / (lanes[-1][0] + lanes[-1][2] + lanes[-1][1])
    shrink = min(1.0, fit)                                                    # a box too narrow for a lane has smaller lumps
    out = []
    start = v(0, 1)
    for n, (x, r, a) in enumerate(lanes):
        x, side = x * fit, ch([-1, 1])
        a, r = a * min(1.25, fit), r * shrink
        way = low - top
        deep = 3.0 * r
        period = (13 + 7.5 * way / m) * v(0.92, 1.12) / pace                  # seconds up and down again
        room = 2 * (way + 2 * deep) / (4.6 * r)                               # as many as have room behind one another
        many = max(2, min(9, round(room * 0.78 * busy)))
        what_up, what_down = ch(["catch", "catch", "meet", "meet", "meet", "shed"]), ch(["catch", "catch", "meet", "shed", "shed"])
        if many > 2 and rng.random() < (0.45 if 0.8 * m < way < 1.4 * m else 0.0):
            many = 2                                                          # room for a meeting: only one at a time on each side
        g, on = anim.relay(period, most=max(2, many), least=max(1, many - 1)) if live else (max(1, many), 0)
        crowd = g > 2
        ph = (start + n * 0.381966 + v(-0.07, 0.07)) / max(1, g)          # neighbours are never level
        small, at, wide, p1 = v(0.58, 0.95), v(0.62, 0.82), v(0.2, 0.5) * ch([-1, 1]), v(0, TAU)
        for i in range(g):
            q = (i / g + ph + t * on / g) % 1.0
            up = q < 0.47
            f = q / 0.47 if up else (q - 0.47) / 0.53
            s = 1 if up else -1                                               # which side its tail is on
            y0, y1 = (low + deep, top - deep) if up else (top - deep, low + deep)
            y = y0 + (y1 - y0) * drift(f)
            # deep in the pool it changes sides
            turn = soft01((f - 0.90) / 0.10) * 0.5 if f > 0.5 else 0.5 - soft01(f / 0.10) * 0.5
            c = (1 - 2 * turn) * (1 if up else -1)
            X = x + side * a * c + r * 0.06 * math.sin(TAU * q * 2 + p1)
            fast = 0.80 * math.sin(math.pi * f) ** 1.2
            what = what_up if up else what_down
            if crowd and what in ("meet", "shed"):                            # others are on this side too: only from behind
                what = "catch"
            z, wob, R = small * r, 0.0, r
            if what != "alone":
                # the gap between the two: large, then closing, then none (for "shed" the other way round)
                g0 = (1 - f) if what == "shed" else f
                e = max(0.0, 1 - g0 / at)
                far = (min(5.0 * r, abs(y1 - y0)) if what == "catch" else abs(y1 - y0)) if g0 < 1 else 0
                gap = far * e ** (1.35 if what == "catch" else 1.0) * (1 - 0.30 * (1 - e) ** 2)
                eaten = 1 - soft01(gap / (0.95 * r))
                R = (r ** 3 + eaten * z ** 3) ** (1 / 3)
                later = (g0 - at) * period * (0.47 if up else 0.53)           # seconds since they became one
                if later > -0.6:
                    wob = 0.55 * soft01((later + 0.6) / 0.9) * math.exp(-max(0.0, later) / 1.9) * math.cos(max(0.0, later) * 2.6)
                if eaten < 0.999:
                    # behind it (catch, shed) or in front of it (meet)
                    yy = y + s * gap if what in ("catch", "shed") else y - s * gap
                    touch = 1 - soft01((gap - 1.2 * r) / (1.4 * r))
                    xx = X + wide * r * (1 - touch * 0.6) * soft01(gap / r)
                    zz = max(1e-3 * r, z * (1 - 0.35 * eaten) * (1 - soft01((eaten - 0.55) / 0.445)))       # swallowed for good: nothing of it is left
                    away = 0.0 if what == "catch" else 1.0
                    out += _lump(xx, yy, zz, -s if away else s, 0.6 * fast * (1 - touch))
                    for u in (0.28, 0.5):                                     # the bridge between them: a horn grows out of each, tip to tip
                        q_ = 0.60 * zz * (1 - 0.35 * u * (1 - touch))
                        out += [(X + (xx - X) * u * touch, y + (yy - y) * u * touch, q_), (xx + (X - xx) * u * touch, yy + (y - yy) * u * touch, q_)]
            out += _lump(X, y, R, s, fast * (1 - 0.5 * abs(wob)), wob)
    return out
