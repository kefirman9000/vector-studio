"""Letters that hit the page (bling3d.py): they fly in from behind the camera, in true perspective and blurred by their speed, with their shadows racing
towards them. Where they land the wall breaks into plates, rubble and sparks fly, dust rolls out and catches the light, and the camera is thrown about."""
import functools
import math
import random

import numpy as np

SHUTTER = 1 / 52                                                              # how long a picture is exposed, in seconds
HOLD = 0.045                                                                  # and how long everything stands still when it hits


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _spin(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    return np.array([[cy, 0, sy], [sp * sy, cp, -sp * cy], [-cp * sy, sp, cp * cy]]) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1.0]])


@functools.lru_cache(maxsize=96)
def _ball(r):
    q = np.arange(-r, r + 1, dtype=np.float32) / max(1, r)
    d = np.clip(1 - (q[None] ** 2 + q[:, None] ** 2), 0, 1)
    return d * d * (3 - 2 * d)


class Impact:
    def __init__(o, s):
        """s: the solid word (bling3d.Solid)."""
        o.s, o.cv = s, s.cv
        o.w, o.h, o.m, o.move, o.F = s.w, s.h, s.m, s.move, s.speed
        o.B = [b for _no, b in s.parts] if s.parts else s.bodies[s.first:]
        o.no = [no for no, _b in s.parts] if s.parts else list(range(len(o.B)))
        o.mid = [(b.x0 + b.whole.shape[1] / 2, b.y0 + b.whole.shape[0] / 2) for b in o.B]
        o.g = [random.Random(f"flight{i}") for i in range(len(o.B))]
        o.dice = [[g.uniform(-1, 1) for _ in range(8)] for g in o.g]
        o.broken = {}
        o.size = (math.ceil(o.w / 8), math.ceil(o.h / 8))
        for b in o.B:                                                         # small, for its shadow
            b.little = o.cv.resize(b.whole, (max(1, round(b.whole.shape[1] / 8)), max(1, round(b.whole.shape[0] / 8))), interpolation=o.cv.INTER_AREA).astype(np.float32) / 255
        g = np.random.default_rng(3)
        lw, lh = o.w // 4 + 1, o.h // 4 + 1
        o.grain = np.zeros((lh, lw), np.float32)
        for k, a in ((0.16, 0.5), (0.075, 0.3), (0.035, 0.2)):
            q = max(2, int(k * o.m / 4))
            o.grain += a * o.cv.resize(g.random((lh // q + 3, lw // q + 3)).astype(np.float32), (lw, lh), interpolation=o.cv.INTER_CUBIC)

    # ---------------------------------------------------------------- when what happens
    def plan(o, secs):
        if getattr(o, "for_", None) == secs:
            return
        o.for_, n, F = secs, len(o.B), o.F
        fall = {"slam": 0.52, "drop": 0.44, "letters": 0.50, "crash": 0.44, "stomp": 0.3}[o.move] / F
        if o.move == "crash":
            order = [sorted(set(o.no)).index(q) for q in o.no]
            gap = min(0.80 / F, 0.42 * secs / max(1, len(set(order))))
        elif o.move == "drop":
            low = sorted(range(n), key=lambda i: -(o.B[i].y0 + o.B[i].whole.shape[0]))
            order, gap = [low.index(i) for i in range(n)], min(0.78 / F, 0.42 * secs / max(1, n))
        else:
            order, gap = list(range(n)), min((0.80 if o.move == "slam" else 0.20) / F, 0.42 * secs / max(1, n))
        o.fall = fall
        o.land = [0.25 / F + gap * k + fall for k in order]
        o.last = max(o.land)
        o.leave = max(o.last + 0.3, secs - 0.70 / F)
        o.start = o.last + min(1.15, 0.55 * (o.leave - o.last))               # a video begins with the word there
        o.hits = []                                                           # (when, how hard, where)
        box = lambda I: (min(o.B[i].x0 for i in I), min(o.B[i].y0 for i in I), max(o.B[i].x0 + o.B[i].whole.shape[1] for i in I), max(o.B[i].y0 + o.B[i].whole.shape[0] for i in I))
        if o.move == "stomp":
            o.bar = n + 1 if n > 1 else 2
            o.beats = max(o.bar, o.bar * max(1, round(secs * F * 100 / 60 / o.bar)))
            o.beat = secs / o.beats
            return
        by = {}
        for i, q in enumerate(o.land):
            by.setdefault(round(q, 4), []).append(i)
        for k, (when, I) in enumerate(sorted(by.items())):
            if o.move == "letters":
                o.hits.append((when, 0.42, box(I)))
                if k == len(by) - 1:
                    o.hits.append((when, 1.0, box(range(n))))
            else:
                o.hits.append((when, 0.85 if k < len(by) - 1 else 1.0, box(I)))

    def pose(o, i, t):
        """Where body i is at the time t: (how much of it there is, dx, dy, height over the page, yaw, pitch, roll), its own middle at rest at 0."""
        s, m, far, d = o.s, o.m, o.s.far, o.dice[i]
        side = -1 if o.mid[i][0] < o.w / 2 else 1
        if o.move == "crash" and not s.parts:
            side = -1 if o.no[i] % 2 else 1
        if o.move == "stomp":
            z = yl = pl = rl = 0.0
            for whole in ((False, True) if len(o.B) > 1 else (True,)):
                mine = len(o.B) if whole and len(o.B) > 1 else i
                u = ((t / o.beat - mine) / o.bar) % 1.0 * o.bar
                up, e = (u - (o.bar - 0.74)) / 0.74, u * o.beat - HOLD
                high = 0.17 if whole else 0.21
                if up > 0:                                                    # it is heaved up, hangs for a moment, and comes down in no time
                    q = ease(up / 0.55) if up < 0.68 else 1 - ((up - 0.68) / 0.32) ** 3
                    z += high * far * q
                    pl += -0.30 * q
                    rl += (0.10 if i % 2 else -0.10) * q
                    yl += 0.16 * d[0] * q
                elif e < 1.0:
                    z, pl, rl, yl = (a + b for a, b in zip((z, pl, rl, yl), o._settle(max(0.0, e), d, 0.8)))
            return 1.0, 0.0, 0.0, z, yl, pl, rl
        u = (t - (o.land[i] - o.fall)) / o.fall
        if u <= 0:
            return 0.0, 0, 0, 0, 0, 0, 0
        if t > o.leave:                                                       # off again
            total = max(1e-6, o.for_ - o.leave)
            v = min(1.0, max(0.0, (t - o.leave) / total * 1.30 - 0.30 * i / max(1, len(o.B))))
            if v >= 1:
                return 0.0, 0, 0, 0, 0, 0, 0
            if o.move == "drop":                                              # the wall lets go of it
                return 1.0, 0.05 * m * d[1] * v, 1.45 * o.h * v ** 2.2, 0.16 * far * v, 0.3 * d[2] * v, -1.0 * v ** 1.3, 0.55 * d[0] * v ** 1.5
            if o.move == "crash":
                q = v ** 2.2
                return 1.0, side * 1.3 * o.w * q, 0.0, 0.24 * far * q, side * -0.9 * q, 0.0, 0.2 * d[0] * q
            q = v ** 2.6
            return min(1.0, 5 * (1 - v)), 0.5 * o.w * d[1] * q, 0.5 * o.h * d[2] * q, 0.80 * far * q, 0.9 * d[3] * q, 0.8 * d[4] * q, 0.8 * d[5] * q
        if u < 1:
            q = 1 - u ** 2.3                                                  # slowly at first, then with all its weight
            there = min(1.0, u / 0.10)
            if o.move == "slam":
                return there, 0.07 * o.w * (-1 if i % 2 else 1) * q ** 1.5, -0.10 * o.h * q ** 1.5, 0.80 * far * q, 0.55 * (-1 if i % 2 else 1) * q, 0.75 * q, 0.22 * d[0] * q
            if o.move == "drop":
                return 1.0, 0.04 * m * d[1] * q, -(o.B[i].y0 + o.B[i].whole.shape[0] + 0.45 * o.h) * q, 0.26 * far * q, 0.35 * d[2] * q, -0.85 * q, 0.20 * d[0] * q
            if o.move == "letters":
                return there, 0.13 * o.w * d[1] * q, 0.13 * o.h * d[2] * q, 0.80 * far * q, 1.05 * d[3] * q, 0.95 * d[4] * q, 1.3 * d[5] * q
            return 1.0, side * (0.85 * o.w + 0.5 * o.B[i].whole.shape[1]) * q, 0.10 * o.h * d[1] * q, 0.24 * far * q, side * -0.95 * q, 0.15 * d[2] * q, 0.14 * d[0] * q
        e = max(0.0, t - o.land[i] - HOLD)
        z, pl, rl, yl = o._settle(e, d, 0.55 if o.move == "letters" else 1.0)
        dx = side * 0.05 * m * math.exp(-7 * e) * math.sin(min(math.pi, 9 * e)) if o.move == "crash" else 0.0
        return 1.0, dx, 0.0, z, yl, pl, rl

    def _settle(o, e, d, much):
        """It digs in, rocks, and comes to rest: (height, pitch, roll, yaw)."""
        a = math.exp(-8.5 * e) * much
        if a < 0.004:
            return 0.0, 0.0, 0.0, 0.0
        return (0.055 * o.m * a * math.sin(27 * e) - 0.045 * o.m * a, 0.17 * a * math.sin(25 * e) * (1 if d[6] > 0 else -1), 0.035 * a * math.sin(21 * e) * d[7], 0.14 * a * math.sin(23 * e + 0.6) * d[5])

    def shocks(o, t):
        """What has been hit: [(number, seconds since then, how hard, where, how far it is healed 0..1)]."""
        if o.move != "stomp":
            heal = ease((t - o.leave) / max(1e-6, o.for_ - o.leave) * 1.15)
            return [(j, t - when, hard, box, heal) for j, (when, hard, box) in enumerate(o.hits) if t >= when]
        out, n = [], len(o.B)
        for j in range(o.bar if n > 1 else 1):
            e = ((t / o.beat - j) / o.bar) % 1.0 * o.bar * o.beat
            I = range(n) if j == n or n == 1 else [j]
            B = [o.B[i] for i in I]
            out.append((j, e, 1.0 if len(I) == n else 0.7, (min(b.x0 for b in B), min(b.y0 for b in B), max(b.x0 + b.whole.shape[1] for b in B), max(b.y0 + b.whole.shape[0] for b in B)), ease((e - 0.7) / max(0.3, o.bar * o.beat - 0.9))))
        return out

    # ---------------------------------------------------------------- the wall
    def _break(o, no, hard, box):
        """How the wall breaks round a hit, in half the points: (its corner, how the plates are pushed, how each leans, the cracks)."""
        key = (no, box)
        if key in o.broken:
            return o.broken[key]
        cv, k = o.cv, 2
        g = np.random.default_rng(100 + no)
        cx, cy = (box[0] + box[2]) / 2 / k, (box[1] + box[3]) / 2 / k
        rx, ry, m = (box[2] - box[0]) / 2 / k, (box[3] - box[1]) / 2 / k, o.m / k
        far = (0.20 + 0.20 * hard) * m
        x0, y0, x1, y1 = max(0, int(cx - rx - far)), max(0, int(cy - ry - far)), min(o.w // k, int(cx + rx + far)), min(o.h // k, int(cy + ry + far))
        if x1 - x0 < 8 or y1 - y0 < 8:
            o.broken[key] = None
            return None
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        P = []                                                                # the plates: small where it was hit, larger further out
        around = 2 * (rx + ry) + 1
        for ring, (out, many, wild) in enumerate(((-0.10, 0.075, 0.03), (0.06, 0.085, 0.03), (0.15, 0.12, 0.045), (0.28, 0.17, 0.06), (0.46, 0.24, 0.08))):
            n = max(7, int((around + 6 * out * m) / (many * m * 1.25)))
            a = (np.arange(n) + g.random(n) * 0.7) / n * math.tau
            c, s = np.cos(a), np.sin(a)
            e = 1 / np.maximum(np.maximum(np.abs(c) / max(1, rx), np.abs(s) / max(1, ry)), 1e-6)
            e = 0.6 * e + 0.4 * np.hypot(rx * c, ry * s)
            r = e + out * m + g.normal(0, wild * m, n)
            P += list(zip(cx + r * c, cy + r * s))
        P = np.array(P, np.float32)
        q = max(3, int(0.030 * m))
        noise = lambda: cv.resize(g.random(((y1 - y0) // q + 3, (x1 - x0) // q + 3)).astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv.INTER_LINEAR) - 0.5
        A, B = X + noise() * 0.060 * m, Y + noise() * 0.060 * m               # (nothing breaks along a ruler)
        d1, d2 = np.full(A.shape, 1e9, np.float32), np.full(A.shape, 1e9, np.float32)
        who = np.zeros(A.shape, np.int16)
        for i, (px, py) in enumerate(P):
            d = np.sqrt((A - px) ** 2 + (B - py) ** 2)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            d1 = np.where(near, d, d1)
            who[near] = i
        off = np.hypot(np.maximum(np.abs(X - cx) - 0.86 * rx, 0), np.maximum(np.abs(Y - cy) - 0.86 * ry, 0)) / far      # 0 at the hit, 1 where nothing is felt any more
        near = np.clip(1 - off, 0, 1) ** 1.25
        lean = g.normal(0, 1, (len(P), 2)).astype(np.float32)
        go = np.stack([P[:, 0] - cx, P[:, 1] - cy], 1)
        go /= np.linalg.norm(go, axis=1, keepdims=True) + 1e-6
        push = (go * g.uniform(0.2, 1.0, (len(P), 1)) + 0.5 * g.normal(0, 1, (len(P), 2))).astype(np.float32) * 0.0085 * o.m * hard
        shade = 0.20 * (-0.45 * lean[who, 0] - 0.75 * lean[who, 1]) + 0.004 * 540 / m * ((X - P[who, 0]) * lean[who, 0] + (Y - P[who, 1]) * lean[who, 1])
        gone = g.random(len(P))[who] * 0.42                                   # (cracks further out run out by and by)
        wide = 0.0062 * m * np.clip(near * 1.35 - gone, 0, 1)
        crack = np.clip((wide - (d2 - d1) * 0.5) / 0.9 + 0.5, 0, 1) * (wide > 0.10)
        soft = cv.GaussianBlur(crack.astype(np.float32), (0, 0), max(0.8, 0.005 * m))
        got = (x0, y0, push[who, 0] * near, push[who, 1] * near, (np.clip(shade, -0.45, 0.45) * near * 0.85 * min(1.0, hard + 0.2)).astype(np.float32), np.clip(0.92 * crack + 0.65 * soft, 0, 1).astype(np.float32), off)
        o.broken[key] = got
        return got

    def wall(o, page, S):
        """The broken wall, and the wave that runs through it."""
        cv, k = o.cv, 2
        W, H = o.w // k, o.h // k
        live = [q for q in S if q[4] < 1]
        if not live:
            return page
        key = tuple((j, round(1.0 if e > 0.16 else e, 4), round(heal, 4)) for j, e, _a, _b, heal in live)
        if getattr(o, "kept", (None,))[0] != key:
            dx, dy, sh, cr = (np.zeros((H, W), np.float32) for _ in range(4))
            for j, e, hard, box, heal in live:
                got = o._break(j, hard, box)
                if not got:
                    continue
                x0, y0, a, b, c, d, off = got
                run = np.clip((e / 0.10 * 1.25 - off) / 0.25, 0, 1) if e < 0.16 else 1.0      # it runs outwards
                s = np.s_[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
                f = run * (1 - heal)
                dx[s] += a * f
                dy[s] += b * f
                sh[s] += c * f
                cr[s] = np.maximum(cr[s], d * f)
            big = lambda q: cv.resize(q, (o.w, o.h), interpolation=cv.INTER_LINEAR)
            light = np.clip(cv.warpAffine(cr, np.float32([[1, 0, 1.4], [0, 1, 1.8]]), (W, H)) - cr, 0, 1)      # the far lip of every crack catches light
            o.kept = key, big(dx), big(dy), np.clip(1 + big(sh), 0.3, 1.6) * (1 - 0.86 * big(cr)), 74 * big(light)
        _key, dx, dy, mul, add = o.kept
        for j, e, hard, box, _h in live:
            if e < 0.55 and hard > 0.6:                                       # the air itself is pushed outwards
                Y, X = o._grid()
                cx, cy = (box[0] + box[2]) / 2 / k, (box[1] + box[3]) / 2 / k
                rx, ry = (box[2] - box[0]) / 2 / k, (box[3] - box[1]) / 2 / k
                u, v = X - cx, Y - cy
                r = np.hypot(u, v) + 1e-3
                d = r - np.hypot(rx * u / r, ry * v / r) * 0.9
                at, wide = (0.02 + 0.95 * (1 - math.exp(-4.2 * e))) * o.m / k, 0.045 * o.m / k * (1 + 2 * e)
                q = (np.exp(-((d - at) / wide) ** 2) * 0.020 * o.m * hard * math.exp(-5.5 * e)).astype(np.float32)
                dx, dy = dx - cv.resize(q * u / r, (o.w, o.h)), dy - cv.resize(q * v / r, (o.w, o.h))
        Y, X = o._full()
        out = cv.remap(page, X + dx, Y + dy, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        out = cv.multiply(out.astype(np.float32), cv.merge([mul] * 3))
        return cv.convertScaleAbs(cv.add(out, cv.merge([add] * 3)))

    def _grid(o):
        if not hasattr(o, "g2"):
            o.g2 = np.mgrid[0:o.h // 2, 0:o.w // 2].astype(np.float32)
        return o.g2

    def _full(o):
        if not hasattr(o, "g1"):
            o.g1 = np.mgrid[0:o.h, 0:o.w].astype(np.float32)
        return o.g1

    # ---------------------------------------------------------------- what flies about
    def dust(o, page, S, front):
        """Clouds that roll out from under it, lit from above."""
        cv, k = o.cv, 4
        W, H = o.w // k + 1, o.h // k + 1
        D, m, any_ = np.zeros((H, W), np.float32), o.m / k, False
        for j, e, hard, box, _heal in S:
            if e > 2.6:
                continue
            g = random.Random(f"dust{j}{front}")
            cx, cy, rx, ry = (box[0] + box[2]) / 2 / k, (box[1] + box[3]) / 2 / k, (box[2] - box[0]) / 2 / k, (box[3] - box[1]) / 2 / k
            for _ in range(int((14 if front else 58) * (0.35 + 0.65 * hard) * (1 if hard > 0.5 else 0.45))):
                a = g.uniform(0, math.tau)
                if o.move in ("drop", "stomp") and g.random() < 0.55:         # most of it from under its foot
                    x, y = cx + g.uniform(-1.05, 1.05) * rx, cy + ry * g.uniform(0.85, 1.0)
                    vx, vy = (0.9 if x > cx else -0.9) * g.uniform(0.2, 1.0) + g.uniform(-0.2, 0.2), g.uniform(-0.25, 0.30)
                else:
                    c, s = math.cos(a), math.sin(a)
                    q = 1 / max(abs(c) / rx, abs(s) / ry)
                    x, y, vx, vy = cx + c * q, cy + s * q, c, s
                go, big, last = m * g.uniform(0.08, 0.42) * hard, g.uniform(0.55, 1.25), g.uniform(0.8, 1.6)
                f = 1 - math.exp(-3.4 * e)
                x, y = x + vx * go * f, y + vy * go * f - 0.05 * m * e * g.uniform(0.3, 1)
                r = int(m * (0.030 + 0.105 * (1 - math.exp(-2.4 * e))) * big * (0.6 + 0.4 * hard))
                den = (0.42 if front else 0.80) * min(1.0, e / 0.03) * math.exp(-(e / (0.62 * last)) ** 1.4)
                if den < 0.01 or r < 1:
                    continue
                x, y = int(x), int(y)
                x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(W, x + r + 1), min(H, y + r + 1)
                if x0 < x1 and y0 < y1:
                    D[y0:y1, x0:x1] += den * _ball(r)[y0 - y + r:y1 - y + r, x0 - x + r:x1 - x + r]
                    any_ = True
        if not any_:
            return page
        D *= np.clip(0.10 + 1.75 * (o.grain[:H, :W] - 0.12), 0.10, 1.9)
        D = cv.GaussianBlur(D, (0, 0), max(0.7, 0.006 * m))
        a = 1 - np.exp(-1.25 * D)
        d = max(1, int(0.022 * m))
        lit = np.clip(0.62 + 0.85 * (D - cv.warpAffine(D, np.float32([[1, 0, d], [0, 1, 1.5 * d]]), (W, H), borderMode=cv.BORDER_REPLICATE)), 0.28, 1.25)
        c = o.tone * lit[..., None]
        q = cv.resize(np.dstack([c * a[..., None], a]).astype(np.float32), (o.w, o.h), interpolation=cv.INTER_LINEAR)
        return cv.convertScaleAbs(cv.add(cv.multiply(page.astype(np.float32), cv.merge([1 - q[..., 3]] * 3)), q[..., :3]))

    def rubble(o, page, S):
        """Lumps of the wall, tumbling, and hot sparks that draw streaks."""
        cv, m = o.cv, o.m
        k = 2 if o.m > 500 else 1
        hot = None
        for j, e, hard, box, _heal in S:
            if e > 1.7:
                continue
            cx, cy, rx, ry = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
            g = random.Random(f"rubble{j}")

            def rim():
                a = g.uniform(0, math.tau)
                c, s = math.cos(a), math.sin(a)
                q = 1 / max(abs(c) / rx, abs(s) / ry)
                return cx + c * q, cy + s * q, c, s
            for _ in range(int(34 * hard * (1 if hard > 0.5 else 0.5))):
                x, y, c, s = rim()
                v, r, near, up = m * g.uniform(0.25, 1.15) * hard, m * 0.0060 * g.uniform(0.7, 1.4) * 2 ** g.uniform(0, 2.0), g.uniform(0, 1.3), g.uniform(0.1, 0.6)
                spin, turn = g.uniform(-9, 9), g.uniform(0, math.tau)
                n = g.choice([5, 6, 7])
                P = [(math.cos(math.tau * i / n) * g.uniform(0.65, 1.1), math.sin(math.tau * i / n) * g.uniform(0.6, 1.0)) for i in range(n)]
                ox, oy = g.uniform(-0.35, 0.35), g.uniform(-0.35, 0.35)
                x, y = x + c * v * (1 - math.exp(-1.5 * e)) / 1.5, y + (s * v - up * m) * (1 - math.exp(-1.5 * e)) / 1.5 + 1.75 * m * e * e
                r *= 1 + near * e
                fade = min(1.0, max(0.0, (1.15 - e) / 0.4))
                if y > o.h + r or fade <= 0:
                    continue
                r *= fade ** 0.5
                a, b = math.cos(turn + spin * e), math.sin(turn + spin * e)
                tip = abs(math.cos(turn * 2 + spin * 0.7 * e)) * 0.6 + 0.4      # (it turns over as well)
                Q = [(x + r * (u * a - w * tip * b), y + r * (u * b + w * tip * a)) for u, w in P]
                mid = (x + r * (ox * a - oy * b), y + r * (ox * b + oy * a))
                for (ax, ay), (bx, by) in zip(Q, Q[1:] + Q[:1]):
                    nx, ny = (ax + bx) / 2 - mid[0], (ay + by) / 2 - mid[1]
                    d = math.hypot(nx, ny) + 1e-6
                    lit = 0.78 - 0.46 * (0.45 * nx + 0.8 * ny) / d
                    cv.fillPoly(page, [np.int32([(mid[0] * 16, mid[1] * 16), (ax * 16, ay * 16), (bx * 16, by * 16)])], tuple(float(min(255, q * lit)) for q in o.tone * 0.95), cv.LINE_AA, 4)
            if hot is None:
                hot = np.zeros((o.h // k + 1, o.w // k + 1, 3), np.uint8)
            for _ in range(int(120 * hard * (1 if hard > 0.5 else 0.5))):
                x, y, c, s = rim()
                a = math.atan2(s, c) + g.uniform(-0.5, 0.5)
                v, life = m * g.uniform(0.35, 1) ** 2 * 3.4 * hard, g.uniform(0.22, 1.0)
                if e > life:
                    continue
                at = lambda q: (x + math.cos(a) * v * (1 - math.exp(-3.2 * q)) / 3.2, y + math.sin(a) * v * (1 - math.exp(-3.2 * q)) / 3.2 + 0.55 * m * q * q)
                (ax, ay), (bx, by) = at(e), at(max(0.0, e - 0.030))
                u = e / life
                col = np.array([255, 250, 225]) * (1 - u) + np.array([255, 120, 26]) * u
                cv.line(hot, (int(ax * 16 / k), int(ay * 16 / k)), (int(bx * 16 / k), int(by * 16 / k)), tuple(float(q) for q in col * (1 - u ** 3)), max(1, round(0.0032 * m / k * g.uniform(0.5, 1.2))), cv.LINE_AA, 4)
        if hot is not None:
            glow = cv.GaussianBlur(hot, (0, 0), 0.007 * m / k)
            hot = cv.addWeighted(hot, 1.0, glow, 1.9, 0)
            page = cv.add(page, cv.resize(hot, (o.w, o.h), interpolation=cv.INTER_LINEAR))
        return page

    # ---------------------------------------------------------------- a picture
    def frame(o, yaw, pitch, high, up, tell, tt, secs):
        from . import moneyrain, orbs
        s, cv, w, h, m = o.s, o.cv, o.w, o.h, o.m
        o.plan(secs)
        t = tt * secs if o.move == "stomp" else (tt * secs + o.start) % secs
        S = o.shocks(t)
        yaw = s.yaw0 + yaw * s.gain
        yaw, pitch = 0.66 * math.tanh(yaw / 0.66), 0.56 * math.tanh((s.pitch0 + pitch * s.gain) / 0.56)
        if o.move == "stomp":
            up = max(o.pose(i, t)[3] for i in range(len(o.B))) / s.far
            there, push = 1 - ease(up / 0.11), 1.0                            # (the light goes with it as it lifts off)
        else:
            there = ease((t - o.last) / 0.45) * (1 - ease((t - o.leave) / 0.18))
            push = 1 + 0.045 * ease(t / o.leave) * (1 - ease((t - o.leave) / (secs - o.leave)))      # the camera creeps closer
        rise = np.array([[push, 0, (1 - push) / 2 * w], [0, push, (1 - push) / 2 * h], [0, 0, 1.0]])
        lift = 0.02 * m
        from .sway import _flat
        page = np.empty((h, w, 3), np.uint8)
        page[:] = s.bg
        G = s.G
        H = rise @ _flat(yaw * 0.5, pitch * 0.5, -G, w, h, s.far, (1 + G / s.far) * s.wide)
        if s.field:
            cv.warpPerspective(s.field.paint(w, h, tt, secs, cv), H, (w, h), dst=page, borderMode=cv.BORDER_TRANSPARENT)
        if s.wall:
            Q = H if s.framed or not s.field else rise @ _flat(yaw * 0.5, pitch * 0.5, -G, w, h, s.far, 1 + G / s.far)
            page = s._over(page, cv.warpPerspective(s.wall[0], Q, (w, h)), cv.warpPerspective(s.wall[1], Q, (w, h)))
        if s.rain:
            moneyrain.draw(page, [q for q in s.rain if q["near"] < 0], tt, *s.unit, secs, cv)
        tone = np.array(cv.mean(page)[:3], np.float32)                        # dust and rubble are of the colour of the wall
        o.tone = np.clip(tone * 0.75 + np.array([92, 86, 80], np.float32), 60, 232)
        page = o.wall(page, S)
        # ---- light
        z = -s.T / 2 - 0.02 * m + (s.bodies[s.first - 1].z * 2 if s.first and s.bodies[s.first - 1].z else 0)
        if s.glow and there > 0.01:
            Q = rise @ _flat(yaw, pitch, z + lift, w, h, s.far, 1 - z / s.far)
            page = s._over(page, *(cv.warpPerspective(cv.convertScaleAbs(q, alpha=there), Q, (w, h)) for q in s.glow))
        burst = 0.75 * sum(hard * math.exp(-11 * e) for _j, e, hard, _b, _h in S if hard > 0.5)      # (small hits come fast, one after another: they never flash)
        for j, e, hard, box, _heal in S:
            if e < 0.42 and hard > 0.5:                                       # light bursts out behind it
                Y, X = np.mgrid[0:o.size[1], 0:o.size[0]].astype(np.float32) * 8
                rx, ry = (box[2] - box[0]) / 2 + 0.16 * m, (box[3] - box[1]) / 2 + 0.16 * m
                q = np.exp(-((X - (box[0] + box[2]) / 2) / rx) ** 4 - ((Y - (box[1] + box[3]) / 2) / ry) ** 4) * 0.62 * hard * math.exp(-9.5 * e)
                q = cv.resize(q.astype(np.float32), (w, h), interpolation=cv.INTER_LINEAR)
                page = cv.convertScaleAbs(cv.add(cv.multiply(page.astype(np.float32), cv.merge([1 + 2.3 * q] * 3)), cv.merge([q * c for c in (96, 78, 52)])))
        # ---- where everybody is
        base = _spin(yaw, pitch, 0.0)

        def see_at(b, mid, p):
            """The way from a sheet of this body at the height z to the page."""
            _there, dx, dy, dz, yl, pl, rl = p
            R = base @ _spin(yl, pl, rl)
            c = base @ np.array([mid[0] - w / 2 + dx, mid[1] - h / 2 + dy, lift + b.z + dz])

            def see(z):
                A = np.column_stack([R[:, 0], R[:, 1], c + R[:, 2] * z])
                M = np.array([A[0], A[1], np.array([0, 0, 1.0]) - A[2] / s.far])
                return rise @ np.array([[1, 0, w / 2], [0, 1, h / 2], [0, 0, 1.0]]) @ M @ np.array([[1, 0, -mid[0]], [0, 1, -mid[1]], [0, 0, 1.0]])
            return see
        P = [o.pose(i, t) for i in range(len(o.B))]
        rest = all(p[0] == 1.0 and not any(p[1:]) for p in P)
        # ---- shadows: far away and faint while it flies, sharp and dark where it lands
        W, H_ = o.size
        sh = np.zeros((H_, W), np.float32)
        for b, mid, p in zip(o.B, o.mid, P):
            if p[0] <= 0:
                continue
            z = max(0.0, p[3]) / m
            Q = see_at(b, mid, (1.0, p[1], p[2], 0.0, p[4], p[5], p[6]))(0.0) @ np.array([[1, 0, b.x0], [0, 1, b.y0], [0, 0, 1.0]]) @ np.diag([b.whole.shape[1] / b.little.shape[1], b.whole.shape[0] / b.little.shape[0], 1.0])
            Q = np.diag([1 / 8, 1 / 8, 1.0]) @ np.array([[1, 0, (0.030 + 0.34 * z) * m], [0, 1, (0.050 + 0.46 * z) * m], [0, 0, 1.0]]) @ Q
            q = cv.warpPerspective(b.little, Q, (W, H_))
            q = cv.GaussianBlur(q, (0, 0), max(0.6, (0.012 + 0.16 * z) * m / 8))
            sh = np.maximum(sh, q * p[0] * 0.66 / (1 + 3.2 * z))
        sh *= 1 - (1 - s.dim) * there
        page = cv.convertScaleAbs(cv.multiply(page.astype(np.float32), cv.merge([1 - cv.resize(sh, (w, h), interpolation=cv.INTER_LINEAR)] * 3)))
        if s.orbs:                                                            # what hovers there is thrown back
            kicks = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 0.075 * m * hard * math.exp(-3.6 * e) * math.sin(min(math.pi / 2, 14 * e)) * math.cos(6.5 * e)) for _j, e, hard, b, _h in S if e < 1.6 and hard > 0.5]
            orbs.draw(page, s.orbs, tt, s.unit[0], secs, cv, push, kicks, s.word(), there, 0)
        if s.bust:                                                            # the head behind the word nods with every hit
            page = s.head(page, yaw, pitch + 0.16 * sum(hard * math.exp(-7 * e) for _j, e, hard, _b, _h in S), 0.0)
        page = o.dust(page, S, False)
        # ---- the bodies
        seen = np.zeros((h, w), np.uint8) if tell else None
        band = -0.45 + 1.95 * (t - o.last - 0.30) / 0.80 if o.move != "stomp" and 0.30 < t - o.last < 1.10 else None      # when all of it is there, light sweeps over it
        for b in s.bodies[:s.first]:
            s._lay(page, b, yaw, pitch, lift + b.z, rise, seen, None, None, 1.0, None)
        if rest:
            for b in s.bodies[s.first:]:
                s._lay(page, b, yaw, pitch, lift + b.z, rise, seen, None, None, 1.0, band)
        else:
            way = {}
            for i, (b, p) in enumerate(zip(o.B, P)):
                if p[0] <= 0:
                    continue
                see = see_at(b, o.mid[i], p)
                corners = np.array([[b.x0, b.x0 + b.whole.shape[1], b.x0, b.x0 + b.whole.shape[1], o.mid[i][0]], [b.y0, b.y0, b.y0 + b.whole.shape[0], b.y0 + b.whole.shape[0], o.mid[i][1]], [1.0] * 5])
                ends = []
                for q in (-0.5, 0.5):                                         # how far it gets while the shutter is open
                    p_ = o.pose(i, t + q * SHUTTER)
                    ends.append(see_at(b, o.mid[i], p_)(0.0) @ corners if p_[0] > 0 else see(0.0) @ corners)
                gone = float(np.max(np.hypot(*((ends[1] / ends[1][2])[:2] - (ends[0] / ends[0][2])[:2]))))
                at_ = base @ np.array([o.mid[i][0] - w / 2 + p[1], o.mid[i][1] - h / 2 + p[2], lift + b.z + p[3]])
                way[i] = see, gone, float(np.linalg.norm(at_ - (0, 0, s.far)))
            for I in o.floors(way, P):                                        # those that hang nearer to us later
                still = [i for i in I if way[i][1] < 0.0035 * m and P[i][0] >= 1]
                for i in I:                                                   # who stands side by side: first the sides of all, the farthest from our eye first ..
                    see, gone, _far = way[i]
                    if i in still:
                        s._lay(page, o.B[i], yaw + P[i][4], pitch + P[i][5], 0.0, rise, seen, None, None, 1.0, band, see, part="sides")
                    else:
                        page = o._blurred(page, o.B[i], i, t, P[i], see, see_at, yaw, pitch, gone, seen)
                for i in still:                                               # .. then the fronts: no side ever lies over the front of its neighbour
                    s._lay(page, o.B[i], yaw + P[i][4], pitch + P[i][5], 0.0, rise, seen, None, None, 1.0, band, way[i][0], part="front")
        page = o.rubble(page, S)
        page = o.dust(page, S, True)
        if s.orbs and orbs.clear(s.orbs):
            page = orbs.lens(page, s.orbs, tt, s.unit[0], cv, 1)
        elif s.orbs and orbs.before(s.orbs):
            page = np.ascontiguousarray(page)
            orbs.draw(page, s.orbs, tt, s.unit[0], secs, cv, push, kicks, None, 1.0, 1)
        if s.lights and there > 0.02 and o.move != "stomp" or s.lights and rest:
            Z = rise @ _flat(yaw, pitch, s.T / 2 + lift, w, h, s.far)

            def at(x, y):
                q = Z @ np.array([x, y, 1.0])
                return q[0] / q[2], q[1] / q[2]
            s.lights.on(page, ((yaw - s.yaw0) / s.gain * 1.3, (pitch - s.pitch0) / s.gain * 1.3), tt, secs, at, None, there, band, w)
        if s.syrup and rest:                                                  # once all of it has landed it is poured over, and it is gone before the letters go
            a = 1.0 if o.move == "stomp" else min((t - o.last - 0.15) / min(3.0, 0.5 * (o.leave - o.last)), 1.0)
            b = there if o.move == "stomp" else 1 - ease((t - o.leave + 0.75) / 0.70)
            if a > 0 and b > 0.01:
                q = s.syrup.held(a, tt, secs)
                q["drain"], q["gone"] = 1.05 * (1 - b), max(q["gone"], 1 - b)
                q["flow"] *= 1.0 if b > 0.9 else b
                q["tail"] = 0.0 if b > 0.97 else 1.0
                page, wet = s.syrup.lay(page, s.unit[0], tt, secs, rise @ _flat(yaw, pitch, s.T / 2 + lift, w, h, s.far), "steady", q)
                if tell:
                    seen[:] = cv.max(seen, wet)
        if s.rain:
            moneyrain.draw(page, [q for q in s.rain if q["near"] > 0], tt, *s.unit, secs, cv)
        # ---- the lens: what is bright spills over, and the camera is thrown about
        if burst > 0.02:
            q = cv.resize(page, (w // 4, h // 4), interpolation=cv.INTER_AREA)
            q = cv.GaussianBlur(cv.convertScaleAbs(cv.subtract(q, (128, 128, 128, 0)), alpha=1.6), (0, 0), 0.030 * m / 4)
            page = cv.addWeighted(page, 1 + 0.16 * min(1.0, burst), cv.resize(q, (w, h), interpolation=cv.INTER_LINEAR), min(1.0, 1.1 * burst), 0)
        dx = dy = turn = 0.0
        zoom = 1.0
        for j, e, hard, _box, _heal in S:
            if e < 1.1:
                f, g = hard * math.exp(-6.2 * e), 1.7 * j
                n = lambda q, p_: math.sin(q * e + p_) * 0.6 + math.sin(q * 1.73 * e + 2.1 * p_ + 1) * 0.4      # (no swing like another)
                dx += 0.0135 * m * f * n(61, g)
                dy += 0.0150 * m * f * n(53, g + 2) + (0.030 * m * hard * math.exp(-13 * e) if o.move in ("drop", "stomp") else 0)
                turn += 0.0085 * f * n(43, g + 4)
                zoom += 0.040 * f
        if abs(dx) + abs(dy) + abs(turn) * m > 0.25:
            zoom += 2 * max(abs(dx) / w, abs(dy) / h) + abs(turn) * max(w / h, h / w)
            M = cv.getRotationMatrix2D((w / 2, h / 2), math.degrees(turn), zoom) + np.array([[0, 0, dx], [0, 0, dy]])
            page = cv.warpAffine(page, M, (w, h), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
            if tell:
                seen = cv.warpAffine(seen, M, (w, h))
        return (page, seen) if tell else page

    def floors(o, way, P):
        """The bodies that are there, in groups that stand at about the same height: the low ones first, in each the farthest from our eye first."""
        out = []
        for i in sorted(way, key=lambda i: P[i][3]):
            if out and P[i][3] - P[out[-1][0]][3] < 0.6 * max(o.B[i].T, 0.06 * o.m):
                out[-1].append(i)
            else:
                out.append([i])
        return [sorted(I, key=lambda i: -way[i][2]) for I in out]

    def _blurred(o, page, b, i, t, p, see, see_at, yaw, pitch, gone, seen):
        """A body on its way: drawn once, and smeared along the way it goes while the shutter is open."""
        s, cv, w, h, m = o.s, o.cv, o.w, o.h, o.m
        k = 1 if gone < 0.02 * m or m < 500 else 2 if gone < 0.12 * m or m < 900 else 3      # (what is smeared needs no fine points)
        W, H = math.ceil(w / k), math.ceil(h / k)
        a = np.zeros((h, w), np.uint8)
        pic = np.zeros((h, w, 3), np.uint8)
        s._lay(pic, b, yaw + p[4], pitch + p[5], 0.0, np.eye(3) * 1.0, a, None, None, 1.0, None, see, 22 if k > 1 else 40)
        full = cv.merge([*cv.split(pic), a])
        if k > 1:
            full = cv.resize(full, (W, H), interpolation=cv.INTER_AREA)
        n = max(1, min(18, int(gone / (0.011 * m)) + 2))
        small, back = np.diag([1 / k, 1 / k, 1.0]), np.linalg.inv(np.diag([1 / k, 1 / k, 1.0]) @ see(0.0))
        acc = np.zeros((H, W, 4), np.float32)
        for j in range(n):
            p_ = o.pose(i, t + ((j + 0.5) / n - 0.5) * SHUTTER)
            if p_[0] <= 0:
                continue
            M = small @ see_at(b, o.mid[i], p_)(0.0) @ back
            cv.accumulate(cv.warpPerspective(full, M, (W, H), flags=cv.INTER_LINEAR), acc)
        acc *= p[0] / n
        if k > 1:
            acc = cv.resize(acc, (w, h), interpolation=cv.INTER_LINEAR)
        if seen is not None:
            np.maximum(seen, cv.convertScaleAbs(acc[..., 3]), out=seen)
        return cv.convertScaleAbs(cv.add(cv.multiply(page.astype(np.float32), cv.merge([1 - acc[..., 3] / 255] * 3)), acc[..., :3]))
