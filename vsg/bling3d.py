"""Bling lettering in videos: letters that are really thick. Every letter is a body of metal with a ridge at its front edge, a rim that stands up and
a floor of stones that lies deeper; all of it turns in perspective, so the sides come and go and the rim slides over the stones."""
import math
import random

import numpy as np

from .core import Doc, Shape, hex_to_rgb
from .overprint import SC
from .sway import _flat

GAIN = {"hover": 2.7, "wiggle": 1.9, "float": 1.45, "sway": 1.45, "nod": 1.25, "circle": 1.35, "bang": 1.1, "quake": 1.5, "spin": 1.0, "spin_back": 1.0, "slam": 1.0, "beat": 1.0, "sweep": 1.2, "swing": 1.0, "screw": 1.0}      # a thick word can turn further than a thin one


class Solid:
    """One design, cut into its sheets once and then only turned."""

    def __init__(o, doc, w, h, reach=(0.28, 0.12), move="sway", speed=1.0, far=1.0):
        from . import anim, bling
        from .export import render
        cv = o.cv = anim.opencv()
        o.w, o.h, o.m, o.move = w, h, min(w, h), move
        k = w / doc.width
        o.bg = hex_to_rgb(doc.background or "#000000")
        o.far = 1.45 * max(w, h)
        S = doc.solid
        o.T, o.deep, o.gain = S["thick"] * k, S["deep"] * k, GAIN.get(move, 1.0)
        o.yaw0, o.pitch0 = S["view"]
        o.speed, o.reach_ = speed, far
        o.orbs = getattr(doc, "orbs", None)
        o.rain, o.unit = getattr(doc, "rain", None), (k, doc.width, doc.height)
        o.spin = move in ("spin", "spin_back")
        if o.spin:                                                            # all the way round, seen from a little above or below
            o.yaw0, o.pitch0 = 0.0, 0.17
            reach = (0.10, 0.05)
            o.far = 1.9 * max(w, h)
        o.G = 0.10 * o.m + o.T / 2
        o.parts = None                                                        # the letters one by one: [(line, body)]
        o.dim = 0.3 if getattr(doc, "shine", False) else 1.0
        o.lights = bling.lights(doc, k)
        fx = any("effect" in q[0] for q in doc.layers)
        o.field = getattr(doc, "field", None) if not fx else None

        def sheet(layers, over=0.0):
            """over: so much more of it above the page."""
            got = []
            for white in (False, True):
                d = Doc(doc.width, doc.height + over, "#000000")
                for n, shapes in layers:
                    d.layer(n).extend(Shape(s.path.map(lambda x, y: (x, y + over)) if over else s.path, "#FFFFFF" if white and s.fill else s.fill, "#FFFFFF" if white and s.stroke else s.stroke, s.width, s.cap, s.join, s.evenodd) for s in shapes)
                got.append(np.asarray(render(d, max(w, h + round(over * k))).convert("RGB")))
            return got[0], got[1][..., 0].copy()
        BACK = ("Behind", "Wall", "Page effect", "Glow")
        wall = [(q[0], q[1][o.field.n:] if o.field and q[0] == "Wall" else q[1]) for q in doc.layers if q[0] in BACK and q[0] != "Glow"]
        o.wall = sheet(wall) if any(q[1] for q in wall) else None
        glow = [q for q in doc.layers if q[0] == "Glow" and q[1]]
        o.glow = sheet(glow) if glow else None                                # (it goes with the letters)
        o.framed = getattr(doc, "framed", False)
        o.zones, o.unit_, o.per = doc.solid.get("zones", []), w / doc.width, w / doc.width / SC
        full = o.field is not None or o.wall is not None and bool(max(o.wall[1][0].max(), o.wall[1][-1].max(), o.wall[1][:, 0].max(), o.wall[1][:, -1].max()))
        turn = min(0.62, abs(o.yaw0) + reach[0] * o.gain), min(0.55, abs(o.pitch0) + reach[1] * o.gain)
        o.wide = 0.93 if o.framed else 1.0 if not full else 1.10 + 0.95 * max(turn[0] * w / h * 0.62, turn[1])
        parts = {n: L for n, L in doc.layers}
        o.bodies = []                                                         # (thickness, how deep the floor lies, the front, the floor)
        chain = [("Chain", parts["Chain"])] if parts.get("Chain") else []
        if chain:
            more = 0.4 * min(doc.width, doc.height)
            o.bodies.append(o._body(sheet(chain, more), None, S["link"] * k, 0.0, S["side"]))
            o.bodies[-1].y0 -= round(more * k)
        if parts.get("Disc"):                                                 # what the word lies on
            q = o._body(sheet([("Disc", parts["Disc"])]), sheet([("Disc stones", parts["Disc stones"])]) if parts.get("Disc stones") else None, S["disc"] * k, o.deep * 0.6, S["side"], 0.02 * o.m)
            q.z = -(o.T + q.T) / 2
            o.bodies.append(q)
            if chain:
                o.bodies[0].z = q.z
            o.G += q.T
        o.first = len(o.bodies)                                               # the word begins here
        rest = [q for q in doc.layers if q[0] not in (*BACK, "Chain", "Stones", "Sparkle", "Disc", "Disc stones", "Rain")]
        floor = [("Stones", parts["Stones"])] if parts.get("Stones") else []
        front, low = sheet(rest), sheet(floor) if floor else None
        apart = move in ("slam", "drop", "letters", "crash", "stomp") and not fx and S.get("cuts")
        mine = o._cut(S, front, low, k, True) if apart and move in ("slam", "drop", "stomp") else None
        if mine:                                                              # line by line
            o.bodies += [b for _no, b in mine]
        else:
            o.bodies.append(o._body(front, low, o.T, o.deep, S["side"], S["gem"] * k))
            if apart and move in ("letters", "crash"):
                o.parts = o._cut(S, front, low, k)
        o.back, b = None, o.bodies[-1]
        side = max(abs(b.x0 - w / 2), abs(b.x0 + b.whole.shape[1] - w / 2))
        tall = max(abs(b.y0 - h / 2), abs(b.y0 + b.whole.shape[0] - h / 2)) / (h / 2)
        o.zoom = max(0.6, min(0.88, 0.92 * (1 - side / o.far) / max(0.1, tall)))      # in a full turn its near end has to stay on the page
        o.mirrored = move == "spin_back"
        if o.spin:                                                            # the same body, mirrored: what is seen from behind, or the other half of one that can be read from both sides
            flip = lambda q: None if q is None else (q[0][:, ::-1].copy(), q[1][:, ::-1].copy())
            B = []
            if chain:
                B.append(o._body(flip(sheet(chain, more)), None, S["link"] * k, 0.0, S["side"]))
                B[-1].y0 -= round(more * k)
            B.append(o._body(flip(front), flip(sheet(floor)) if floor else None, o.T, o.deep, S["side"], S["gem"] * k))
            o.back = B, flip(o.glow)
        o.half = 0.5 if w > 2600 or h > 2600 else 0.67 if o.m > 900 else 1.0
        cv.setUseOptimized(True)

    def _body(o, front, floor, T, deep, side, gem=8.0):
        """Everything of a body that stays the same from frame to frame."""
        cv, m = o.cv, o.m
        h, w = front[1].shape
        b = type("Body", (), {})()
        b.T, b.deep, b.z = T, deep, 0.0
        col, a = front
        whole = cv.max(a, floor[1]) if floor else a
        ys, xs = np.nonzero(whole.max(1))[0], np.nonzero(whole.max(0))[0]
        x0, x1, y0, y1 = (int(xs[0]), int(xs[-1]) + 1, int(ys[0]), int(ys[-1]) + 1) if len(xs) else (0, w, 0, h)
        g = int(0.012 * m)
        b.x0, b.y0 = x0 - g, y0 - g                                           # (a chain runs off the page: its sheet goes on a little)
        box = (max(0, y0 - g), min(h, y1 + g), max(0, x0 - g), min(w, x1 + g))
        pad = (box[0] - b.y0, y1 + g - box[1], box[2] - b.x0, x1 + g - box[3])
        cut = lambda q: cv.copyMakeBorder(q[box[0]:box[1], box[2]:box[3]], *pad, cv.BORDER_REPLICATE)
        b.a, b.col, b.whole = cut(a), cut(col), cut(whole)
        b.floor = (cut(floor[0]), cut(floor[1])) if floor else None
        b.f = b.whole.astype(np.float32) / 255
        s = max(0.35, m / 1080)

        def normal(q, r):
            soft = cv.GaussianBlur(q, (0, 0), r * s)
            nx, ny = -cv.Sobel(soft, cv.CV_32F, 1, 0), -cv.Sobel(soft, cv.CV_32F, 0, 1)
            n = np.sqrt(nx * nx + ny * ny) + 1e-3
            k = np.clip(n * s / 0.30, 0, 1)
            return nx / n * k, ny / n * k
        b.nx, b.ny = normal(b.f, 2.4)
        H, W = b.f.shape
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        t = np.arctan2(b.ny, b.nx) * 2 + (X + 0.5 * Y) / m * 7.0              # what the sides mirror: it wanders as they turn
        b.mc, b.ms = np.cos(t), np.sin(t)
        b.shine = (0.15 * np.sin(Y / m * 15.0 + 0.8) + 0.07 * np.sin(Y / m * 41.0)).astype(np.float32)      # and light from above to below
        r = ((X + b.x0) + 0.45 * (Y + b.y0)) / m * 2.6
        b.gc, b.gs = np.cos(r), np.sin(r)
        b.along = ((X + b.x0) + 0.5 * (Y + b.y0 - o.h / 2)) / o.w             # where a light that sweeps over it is
        b.fx, b.fy = normal(b.a.astype(np.float32) / 255, 1.6)
        b.colf = b.col.astype(np.float32)
        if floor:                                                             # every stone has its own moment to light up
            z = max(3, int(gem * 1.7))
            g = np.random.default_rng(5)
            q = (g.random((H // z + 2, W // z + 2)) * 2 * math.pi).astype(np.float32)
            q = np.repeat(np.repeat(q, z, 0), z, 1)[:H, :W]
            for F, each in o.zones:                                           # every line has stones of its own size; paint and poured metal have none: a sheen glides over them
                M = np.zeros((H, W), np.uint8)
                cv.fillPoly(M, [np.round((np.array(r, float) * o.per - (b.x0, b.y0)) * 16).astype(np.int32) for r in F], 1, cv.LINE_8, 4)
                if each:
                    z = max(3, int(each * o.unit_ * 1.7))
                    p = (g.random((H // z + 2, W // z + 2)) * 2 * math.pi).astype(np.float32)
                    p = np.repeat(np.repeat(p, z, 0), z, 1)[:H, :W]
                else:
                    p = ((X + 0.7 * Y) / m * 7.5).astype(np.float32)
                q = np.where(M > 0, p, q).astype(np.float32)
            b.pc, b.ps = np.cos(q), np.sin(q)
            b.floorf = b.floor[0].astype(np.float32)
            inner = cv.GaussianBlur(b.a.astype(np.float32) / 255, (0, 0), max(1.0, deep * 0.55))      # the shade of the rim on them
            b.shade = cv.warpAffine(inner, np.float32([[1, 0, deep * 0.35], [0, 1, deep * 0.65]]), (W, H), borderMode=cv.BORDER_REPLICATE)
        C = np.array([hex_to_rgb(c) for c in side], np.float32)
        x = np.linspace(0, len(C) - 1.4, 256)
        b.lut = np.stack([np.interp(x, np.arange(len(C)), C[:, i]) for i in range(3)], 1).astype(np.uint8)[:, None]
        return b

    def _cut(o, S, front, floor, k, whole=False):
        """The word taken apart into its letters, or into whole lines: [(line, body)]."""
        cv, w, h = o.cv, o.w, o.h
        L = []                                                                # (line, middle, outline in points)
        for no, letters in enumerate(S["cuts"]):
            one = []
            for g in ([[r for g in letters for r in g]] if whole else letters):
                P = [np.array(r, float) * o.per for r in g if len(r) > 2]
                if P:
                    q = np.vstack(P)
                    one.append([no, *(q.min(0) + q.max(0)) / 2, P, float(np.prod(q.max(0) - q.min(0)))])
            big = [q for q in one if q[4] > 0.10 * max(e[4] for e in one)]
            for q in one:                                                     # dots and splinters go with their neighbour
                if q not in big:
                    min(big, key=lambda e: math.hypot(e[1] - q[1], e[2] - q[2]))[3].extend(q[3])
            L += sorted(big, key=lambda e: e[1])
        if not 1 < len(L) < 41:
            return None
        best, who = np.full((h, w), 1e9, np.float32), np.zeros((h, w), np.uint8)
        for i, q in enumerate(L):                                             # every point goes with the letter that is nearest to it
            M = np.full((h, w), 255, np.uint8)
            cv.fillPoly(M, [np.round(r * 16).astype(np.int32) for r in q[3]], 0, cv.LINE_8, 4)
            d = cv.distanceTransform(M, cv.DIST_L2, 3)
            near = d <= best                                                  # (what was drawn later lies over the rest)
            best[near], who[near] = d[near], i
        out = []
        for i, q in enumerate(L):
            M = np.where(who == i, 255, 0).astype(np.uint8)
            if not cv.bitwise_and(front[1], M).any():
                continue
            cut = lambda s: (cv.bitwise_and(s[0], s[0], mask=M), cv.bitwise_and(s[1], M))
            out.append((q[0], o._body(cut(front), cut(floor) if floor else None, o.T, o.deep, S["side"], S["gem"] * k)))
        return out

    def _over(o, page, col, a):
        cv = o.cv
        return cv.add(cv.multiply(page, cv.merge([cv.bitwise_not(a)] * 3), scale=1 / 255), col)

    def frame(o, yaw, pitch, high=0.0, up=0.0, tell=False, tt=0.0, secs=10.0):
        """One picture. In a full turn the back is drawn as a front that is turned less. Mirrored, it is seen as if one walked round it. To be read from
        both sides the body has a word on either side: the one that faces us takes up all of its thickness, and hands it over while it turns away."""
        if o.move == "screw":
            return o._screwed(tell, tt, secs)
        if not o.spin:
            return o._view(yaw, pitch, high, up, tell, tt, secs, None, False)
        a = yaw % math.tau
        behind = math.cos(a) < 0
        return o._view(a - math.pi if behind else a if a < math.pi else a - math.tau, pitch, high, up, tell, tt, secs, a, behind)

    def _screwed(o, tell, tt, secs):
        """Slowed down and chopped, as a tape is: it drags along, sinks and wavers; now and then a bit of it is said again, cut in strips and out of
        step, with its colours come apart."""
        cv, w, h, m = o.cv, o.w, o.h, o.m
        k = max(1, round(secs * o.speed / 9.0))
        chops = max(1, round(secs * o.speed / 2.6))
        u = (tt * chops) % 1.0
        no = int(tt * chops) % chops
        g = random.Random(f"chop{no}{o.m}")
        now, cut = tt, 0.0
        long = 0.30                                                           # how much of a turn is chopped
        if u > 1 - long:
            q = (u - (1 - long)) / long
            beat = int(q * 4)                                                 # the same bit, four times
            start = (int(tt * chops) + 1 - long) / chops
            now = start + (q * 4 - beat) * long / 4 / chops * 0.9
            cut = (1 - (q * 4 - beat)) ** 1.5 * (0.6 + 0.4 * (beat % 2))
        a = math.tau * k * now
        got = o._view(0.24 * math.sin(a) * o.reach_, 0.10 * math.sin(a + 1.2) * o.reach_, 0.35, 0.012 * math.sin(a * 2), tell, tt, secs, None, False)
        page, seen = got if tell else (got, None)
        y = np.arange(h, dtype=np.float32)
        wave = 0.0045 * m * np.sin(y / h * math.tau * 2.2 + math.tau * chops * tt)      # the tape wavers
        off_ = wave.copy()
        if cut > 0.02:
            edges = sorted(g.sample(range(1, 24), 6))
            y0 = 0
            for i, e in enumerate(edges + [24]):
                y1 = round(h * e / 24)
                off_[y0:y1] += cut * m * g.choice([-1, 1]) * g.uniform(0.015, 0.085)
                y0 = y1
        X = np.arange(w, dtype=np.float32)[None] + off_[:, None]
        Y = np.repeat(y[:, None], w, 1)
        bend = lambda img, dx: cv.remap(img, (X + dx).astype(np.float32), Y, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        d = (0.0016 + 0.013 * cut) * m
        R, G, B = (bend(c, dx) for c, dx in zip(cv.split(page), (-d, 0.0, d)))
        page = cv.merge([R, G, B])
        if cut > 0.02:                                                        # and it all goes purple for a moment
            t = 0.42 * cut
            page = cv.convertScaleAbs(page.astype(np.float32) * (1 - t) + np.array([150, 40, 235], np.float32) * t * (page.mean(2, keepdims=True) / 255 * 0.8 + 0.12))
        return (page, bend(seen, 0.0)) if tell else page

    def _act(o, tt, secs):
        """What the moves do that are more than turning: how each line stands (size, there or not), shaking, flashes, light."""
        A = dict(lines=None, shake=(0.0, 0.0), flash=0.0, band=None, puff=[], glow=1.0, zoom=1.0, swing=0.0, hits=[], shocks=[], parts=None, yaw=0.0, pitch=0.0, lights=1.0, wall=1.0)
        F = o.speed
        if o.move == "slam":
            n = len(o.bodies) - o.first
            total = secs
            fall, gap = 0.30 / F, 0.62 / F
            land = [0.35 / F + gap * i + fall for i in range(n)]
            leave = total - 0.45 / F
            t = ((tt + (land[-1] + 0.35) / total) % 1.0) * total              # a video begins with the word there: so its picture is no empty page
            L = []
            for i in range(n):
                u = (t - (land[i] - fall)) / fall
                if u <= 0:
                    L.append((0.0, 0.0))
                elif u < 1:
                    L.append((1 + 2.2 * (1 - u ** 2.2), min(1.0, u * 2.5)))
                else:
                    e = t - land[i]
                    L.append((1 - 0.055 * math.exp(-e * 9) * math.cos(e * 26), 1.0))
            for i in range(n):
                e = t - land[i]
                if 0 <= e < 0.8:
                    q = math.exp(-e * 8)
                    A["shake"] = (A["shake"][0] + 0.011 * q * math.sin(e * 71 + i), A["shake"][1] + 0.015 * q * math.cos(e * 57))
                    A["flash"] = max(A["flash"], 0.55 * math.exp(-e * 14))
                    A["puff"].append((i, e / 0.8))
                    b = o.bodies[o.first + i]
                    A["shocks"].append((i, e, 1.0, (b.x0, b.y0, b.x0 + b.whole.shape[1], b.y0 + b.whole.shape[0])))
            if t > leave:                                                     # and off it goes, far away
                u = (t - leave) / (total - leave)
                k = max(0.0, 1 - u ** 1.6)
                L = [(min(0.9, 0.02 + 0.98 * k) if k < 0.9 else a * k, c * min(1.0, 2.2 * (1 - u))) for a, c in L]
            A["lines"] = L
            there = min(1.0, max(0.0, (t - land[-1]) / 0.25)) * (1.0 if t < leave else max(0.0, 1 - (t - leave) / (total - leave) * 3))
            A["glow"] = A["lights"] = there
        elif o.move in ("drop", "letters", "crash"):
            m, total, first = o.m, secs, o.first
            B = [b for _no, b in o.parts] if o.parts else o.bodies[first:]
            n = len(B)
            mid = lambda b: b.x0 + b.whole.shape[1] / 2
            fall = {"drop": 0.34, "letters": 0.24, "crash": 0.30}[o.move] / F
            if o.move == "crash":                                             # line after line, both halves of each at once
                no = [q[0] for q in o.parts] if o.parts else list(range(n))
                at = [sorted(set(no)).index(q) * 0.62 / F for q in no]
            else:
                gap = 0.62 / F if o.move == "drop" else min(0.17 / F, 0.42 * total / n)
                turn_ = sorted(range(n), key=lambda i: -(B[i].y0 + B[i].whole.shape[0])) if o.move == "drop" else list(range(n))      # (the lowest first: they pile up)
                at = [gap * turn_.index(i) for i in range(n)]
            land = [0.30 / F + a + fall for a in at]
            last = max(land)
            leave = total - 0.50 / F
            t = ((tt + (last + 0.45) / total) % 1.0) * total
            g, L, rest = random.Random("flight"), [], True
            hits = {}
            for i, b in enumerate(B):
                hits.setdefault(round(land[i], 4), []).append(i)
                spin, side = g.uniform(-1, 1), (-1 if mid(b) < o.w / 2 else 1)
                if o.move == "crash" and not o.parts:
                    side = -1 if i % 2 else 1
                u = (t - (land[i] - fall)) / fall
                e = t - land[i]
                q = dict(sx=1.0, sy=1.0, there=1.0, dx=0.0, dy=0.0, rot=0.0)
                if u <= 0:
                    q["there"] = 0.0
                elif u < 1:
                    if o.move == "drop":                                      # out of the sky, faster and faster
                        q.update(dy=-(b.y0 + b.whole.shape[0] + 0.1 * m) * (1 - u * u), rot=0.12 * spin * (1 - u), sy=1.06, sx=0.98)
                    elif o.move == "letters":
                        z = 1 + 2.6 * (1 - u ** 2.2)
                        q.update(sx=z, sy=z, rot=0.35 * spin * (1 - u), there=min(1.0, 3 * u))
                    else:
                        q.update(dx=side * (o.w * 0.75 + b.whole.shape[1]) * (1 - u ** 1.7), rot=side * 0.16 * (1 - u))
                elif e < 1.1:                                                 # it squashes, springs up again and comes to rest
                    s = math.exp(-e * 9)
                    if o.move == "drop":
                        sy = 1 - 0.16 * s * math.cos(e * 24)
                        q.update(sy=sy, sx=1 + 0.07 * s * math.cos(e * 24), dy=(1 - sy) * b.whole.shape[0] / 2 - 0.045 * m * math.exp(-e * 6) * abs(math.sin(e * 13)), rot=0.03 * spin * s * math.cos(e * 20))
                    elif o.move == "letters":
                        z = 1 - 0.09 * s * math.cos(e * 26)
                        q.update(sx=z, sy=z, rot=0.05 * spin * s * math.cos(e * 22))
                    else:
                        q.update(dx=side * 0.055 * m * math.exp(-e * 6) * abs(math.sin(e * 12)), sx=1 - 0.05 * s, rot=side * 0.03 * s * math.cos(e * 18))
                    rest = rest and e > 0.75
                if t > leave:                                                 # and off again, the way it came
                    v = min(1.0, max(0.0, (t - leave) / (total - leave) * 1.35 - 0.35 * i / n))
                    if o.move == "drop":
                        q.update(dy=(o.h * 1.15 - b.y0 + 0.1 * m) * v * v, rot=0.25 * spin * v)
                    elif o.move == "letters":
                        q.update(sx=max(0.02, 1 - v), sy=max(0.02, 1 - v), there=min(1.0, 3 * (1 - v)), rot=0.6 * spin * v)
                    else:
                        q.update(dx=side * (o.w * 0.75 + b.whole.shape[1]) * v ** 1.8, rot=side * 0.12 * v)
                    if v >= 1:
                        q["there"] = 0.0
                if q["there"] <= 0 or u < 1 or t > leave:
                    rest = False
                L.append(q)
            many = max(1, len(hits))
            for j, (when, who) in enumerate(sorted(hits.items())):
                e = t - when
                hard = 1.0 if o.move != "letters" else 1.0 if j == many - 1 else 0.38
                if 0 <= e < 1.0:
                    q = math.exp(-e * 8) * hard
                    A["shake"] = (A["shake"][0] + 0.012 * q * math.sin(e * 71 + j), A["shake"][1] + (0.024 if o.move == "drop" else 0.013) * q * math.cos(e * 57))
                    A["flash"] = max(A["flash"], 0.50 * hard * math.exp(-e * 14))
                    B_ = [B[i] for i in who]
                    box = (min(b.x0 for b in B_), min(b.y0 for b in B_), max(b.x0 + b.whole.shape[1] for b in B_), max(b.y0 + b.whole.shape[0] for b in B_))
                    if o.move == "letters" and j == many - 1:
                        box = (min(b.x0 for b in B), min(b.y0 for b in B), max(b.x0 + b.whole.shape[1] for b in B), max(b.y0 + b.whole.shape[0] for b in B))
                    A["hits"].append((j, e, hard, box))
            A["lines"] = None if rest else L
            A["parts"] = None if rest or not o.parts else [b for _no, b in o.parts]
            there = min(1.0, max(0.0, (t - last) / 0.25)) * (1.0 if t < leave else max(0.0, 1 - (t - leave) / (total - leave) * 4))
            A["glow"] = A["lights"] = there
        elif o.move == "stomp":                                               # it lifts off, and stamps: line after line, then all at once
            B = o.bodies[o.first:]
            n = len(B)
            bar = (n if n > 1 else 1) + 1
            beats = max(bar, bar * max(1, round(secs * F * 104 / 60 / bar)))
            b_ = tt * beats
            L = [dict(sx=1.0, sy=1.0, there=1.0, dx=0.0, dy=0.0, rot=0.0) for _ in B]
            long = secs / beats
            for i in range(n):
                for all_ in (False, True):
                    mine = n if all_ else i
                    if n == 1 and not all_:
                        mine = 0
                    u = ((b_ - mine) / bar) % 1.0 * bar                       # beats since it landed
                    e, up = u * long, (u - (bar - 0.62)) / 0.62
                    high = 0.30 if all_ else 0.42
                    if up > 0:                                                # up towards us, and down in no time
                        z = 1 + high * (math.sin(math.pi / 2 * min(1.0, up / 0.72)) if up < 0.72 else 1 - ((up - 0.72) / 0.28) ** 2)
                        L[i]["sx"], L[i]["sy"] = L[i]["sx"] * z, L[i]["sy"] * z
                        L[i]["rot"] += (0.05 if i % 2 else -0.05) * (z - 1) / high
                    elif e < 0.8:
                        z = 1 - 0.075 * math.exp(-e * 9) * math.cos(e * 24)
                        L[i]["sx"], L[i]["sy"] = L[i]["sx"] * z, L[i]["sy"] * z
            for j in range(bar):
                e = ((b_ - j) / bar) % 1.0 * bar * long
                hard = 1.0 if j == bar - 1 or n == 1 else 0.7
                if e < 1.0:
                    q = math.exp(-e * 8) * hard
                    A["shake"] = (A["shake"][0] + 0.010 * q * math.sin(e * 71 + j), A["shake"][1] + 0.016 * q * math.cos(e * 57))
                    A["flash"] = max(A["flash"], 0.34 * hard * math.exp(-e * 13))
                    B_ = B if j == bar - 1 or n == 1 else [B[j]]
                    A["hits"].append((j, e, hard, (min(b.x0 for b in B_), min(b.y0 for b in B_), max(b.x0 + b.whole.shape[1] for b in B_), max(b.y0 + b.whole.shape[0] for b in B_))))
            A["lines"] = L
            A["glow"] = 0.55 + 0.45 / max(1.0, max(q["sx"] for q in L)) ** 6
        elif o.move == "beat":
            beats = 2 * max(1, round(secs * F * 100 / 60 / 2))
            b = tt * beats
            u = b % 1.0
            e = math.exp(-u * 4.2) * (1 - math.exp(-u * 38))
            hard = 1.0 if int(b) % 4 == 0 else 0.62
            A.update(zoom=1 + 0.115 * e * hard * o.reach_, glow=1.0, flash=0.16 * e if hard == 1.0 else 0.0, wall=1 + 0.35 * e * hard)
            A["yaw"], A["pitch"] = 0.20 * o.reach_ * math.sin(math.pi * b), -0.09 * o.reach_ * e * hard
        elif o.move == "sweep":
            k = max(1, round(secs * F / 3.2))
            u = (tt * k) % 1.0
            A["band"] = -0.45 + 1.9 * u / 0.55 if u < 0.55 else None
        elif o.move == "swing":
            k = max(1, round(secs * F / 3.4))
            a = math.tau * k * tt
            A["swing"], A["yaw"], A["pitch"] = 0.105 * o.reach_ * math.sin(a), 0.24 * o.reach_ * math.sin(a - 0.9), 0.05 * math.cos(2 * a)
        return A

    def _view(o, yaw, pitch, high, up, tell, tt, secs, turn, behind):
        """turn: how far round it is in a full turn (None in all other moves); behind: we see its back."""
        cv, w, h, m = o.cv, o.w, o.h, o.m
        A = o._act(tt, secs)
        ty, tp = yaw * o.gain + A["yaw"], pitch * o.gain + A["pitch"]
        yaw, pitch = o.yaw0 + ty, o.pitch0 + tp
        lim = lambda v, q: q * math.tanh(v / q)                               # (never so far that it can't be read)
        if turn is None:
            yaw = lim(yaw, 0.66)
        elif abs(yaw) > 1.5695:                                                # (a sheet that is seen exactly edge on is nothing at all)
            yaw = math.copysign(1.5695, yaw)
        pitch = lim(pitch, 0.56)
        wide = abs(math.cos(yaw)) if turn is not None else 1.0
        flip = behind and o.mirrored
        bodies, glow = o.back if flip else (o.bodies, o.glow)
        share = 1.0                                                           # how much of the thickness belongs to the word that faces us
        if turn is not None and not o.mirrored:
            q = min(1.0, wide / 0.90)
            share = 0.5 + 0.5 * q * q * (3 - 2 * q)
        lift = 0.10 * m * high if turn is None else 0.0                       # (it turns about its own middle: off it, it would swing from side to side and jump where its front changes)
        up = up * 1.5
        rise = np.array([[1, 0, 0], [0, 1, -up * m], [0, 0, 1.0]])
        if turn is not None:                                                  # room for the end that comes near
            rise = rise @ np.array([[o.zoom, 0, (1 - o.zoom) / 2 * w], [0, o.zoom, (1 - o.zoom) / 2 * h], [0, 0, 1.0]])
        sx, sy = A["shake"][0] * m, A["shake"][1] * m
        if A["zoom"] != 1 or sx or sy:
            z = A["zoom"]
            rise = np.array([[z, 0, (1 - z) / 2 * w + sx], [0, z, (1 - z) / 2 * h + sy], [0, 0, 1.0]]) @ rise
        if A["swing"]:                                                        # it hangs from a place above the page
            c, s, px, py = math.cos(A["swing"]), math.sin(A["swing"]), w / 2, -0.30 * h
            rise = np.array([[c, -s, px - c * px + s * py], [s, c, py - s * px - c * py], [0, 0, 1.0]]) @ rise
        page = np.empty((h, w, 3), np.uint8)
        page[:] = o.bg
        G = o.G                                                               # the wall turns less than the word: it stands before it
        wy = yaw * 0.5 if turn is None else 0.0
        shake = np.array([[1, 0, 0.5 * sx], [0, 1, 0.5 * sy], [0, 0, 1.0]])
        H = shake @ _flat(wy, pitch * 0.5, -G, w, h, o.far, (1 + G / o.far) * o.wide)
        if o.field:
            cv.warpPerspective(o.field.paint(w, h, tt, secs, cv), H, (w, h), dst=page, borderMode=cv.BORDER_TRANSPARENT)
        if o.wall:
            Q = H if o.framed or not o.field else _flat(wy, pitch * 0.5, -G, w, h, o.far, 1 + G / o.far)      # (sparks stay as large as they are)
            page = o._over(page, cv.warpPerspective(o.wall[0], Q, (w, h)), cv.warpPerspective(o.wall[1], Q, (w, h)))
        if A["wall"] != 1 and o.field:
            page = cv.convertScaleAbs(page, alpha=A["wall"])
        if o.rain:
            from . import moneyrain
            moneyrain.draw(page, [q for q in o.rain if q["near"] < 0], tt, *o.unit, secs, cv)
        if glow and A["glow"] > 0.01:
            z = -o.T / 2 - 0.02 * m + (o.bodies[o.first - 1].z * 2 if o.first and o.bodies[o.first - 1].z else 0)
            Q = rise @ _flat(yaw, pitch, z + lift, w, h, o.far, 1 - z / o.far)
            page = o._over(page, *(cv.warpPerspective(q if wide > 0.6 and A["glow"] > 0.99 else cv.convertScaleAbs(q, alpha=min(1.0, max(0.0, (wide - 0.08) / 0.52)) * A["glow"]), Q, (w, h)) for q in glow))
        if o.field or o.wall or sum(o.bg) > 90:                               # its shadow on the wall
            k = 8
            if not hasattr(o, "low"):
                full = np.zeros((h, w), np.uint8)
                for b in o.bodies:
                    y0, x0 = max(0, b.y0), max(0, b.x0)
                    q = b.whole[y0 - b.y0:, x0 - b.x0:][:h - y0, :w - x0]
                    full[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = cv.max(full[y0:y0 + q.shape[0], x0:x0 + q.shape[1]], q)
                o.low = cv.resize(full, (math.ceil(w / k), math.ceil(h / k)), interpolation=cv.INTER_AREA).astype(np.float32) / 255
            M = np.array([[wide, 0, (0.030 + 0.045 * high) * m / k + w / 2 / k * (1 - wide)], [0, 1, (0.050 + 0.070 * high) * m / k]], np.float32)
            sh = cv.GaussianBlur(cv.warpAffine(o.low, M, (o.low.shape[1], o.low.shape[0])), (0, 0), max(0.6, (0.016 + 0.024 * high) * m / k))
            sh = cv.resize(sh, (w, h), interpolation=cv.INTER_LINEAR) * (0.50 - 0.18 * high) * o.dim * A["glow"]
            page = cv.convertScaleAbs(cv.multiply(page.astype(np.float32), cv.merge([1 - sh] * 3)))
        for j, e, hard, box in A["hits"] + A["shocks"]:
            o._shock(page, j, e, hard, box, shake)
        if o.orbs:                                                            # they stand between the wall and the word
            from . import orbs
            orbs.draw(page, o.orbs, tt, o.unit[0], secs, cv, 1 + 0.9 * (A["zoom"] - 1))
        seen = np.zeros((h, w), np.uint8) if tell else None
        if A["parts"]:                                                        # in letters, while they fly: those still far from us first
            bodies = bodies[:o.first] + A["parts"]
        for i, b in enumerate(bodies):
            R = rise
            if A["lines"] and i >= o.first and i - o.first < len(A["lines"]) and isinstance(A["lines"][i - o.first], dict):
                q = A["lines"][i - o.first]
                if q["there"] <= 0 or min(q["sx"], q["sy"]) < 0.03:
                    continue
                px, py, c, s = b.x0 + b.whole.shape[1] / 2, b.y0 + b.whole.shape[0] / 2, math.cos(q["rot"]), math.sin(q["rot"])
                R = np.array([[1, 0, px + q["dx"]], [0, 1, py + q["dy"]], [0, 0, 1.0]]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ np.diag([q["sx"], q["sy"], 1.0]) @ np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1.0]]) @ rise
            elif A["lines"] and i >= o.first:                                 # every line falls by itself
                q, there = A["lines"][i - o.first]
                if there <= 0 or q < 0.03:
                    continue
                px, py = (b.x0 + b.whole.shape[1] / 2, b.y0 + b.whole.shape[0] / 2) if q > 0.9 else (w / 2, h / 2)      # (each on its own place; and away all together)
                R = np.array([[q, 0, (1 - q) * px], [0, q, (1 - q) * py], [0, 0, 1.0]]) @ rise
            o._lay(page, b, yaw, pitch, lift + b.z, R, seen, turn, o.back[0][i] if share < 0.999 else None, share, A["band"])
        if o.orbs and orbs.clear(o.orbs):
            page = orbs.lens(page, o.orbs, tt, o.unit[0], cv)
        for j, e, hard, box in A["hits"]:
            if e < 0.8:
                o._puff(page, box, j, e / 0.8, rise @ _flat(yaw, pitch, lift, w, h, o.far), 46 if hard > 0.5 else 16, o.move == "drop")
        for i, u in A["puff"]:
            o._puff(page, o.bodies[o.first + i], i, u, see=rise @ _flat(yaw, pitch, lift, w, h, o.far))
        if o.lights and wide > 0.12 and A["lights"] > 0.02:
            Z = rise @ _flat(yaw, pitch, o.T / 2 + lift, w, h, o.far)

            def at(x, y):
                q = Z @ np.array([w - x if flip else x, y, 1.0])
                return q[0] / q[2], q[1] / q[2]
            o.lights.on(page, None if o.move == "rest" else (ty / o.gain * 1.3, tp / o.gain * 1.3), tt, secs, at, turn, min(1.0, (wide - 0.12) / 0.4) * A["lights"], A["band"], w)
        if o.rain:
            moneyrain.draw(page, [q for q in o.rain if q["near"] > 0], tt, *o.unit, secs, cv)
        if A["flash"] > 0.01:
            page = cv.convertScaleAbs(page, alpha=1 - 0.6 * A["flash"], beta=255 * 0.6 * A["flash"])
        return (page, seen) if tell else page

    def _shock(o, page, no, e, hard, box, see):
        """What a hit does to the wall: a ring of light that runs outwards, and cracks that close again."""
        cv, w, h, m = o.cv, o.w, o.h, o.m
        cx, cy, rx, ry = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
        cx, cy = cx + see[0, 2], cy + see[1, 2]
        k = 4
        if e < 0.55:
            u = e / 0.55
            grow = (0.10 + 0.55 * (1 - (1 - u) ** 2.2)) * m * (0.6 + 0.4 * hard)
            ring = np.zeros((h // k, w // k), np.uint8)
            cv.ellipse(ring, (int(cx / k), int(cy / k)), (max(1, int((0.80 * rx + grow) / k)), max(1, int((0.80 * ry + grow) / k))), 0, 0, 360, 255, max(1, int(0.045 * m * (1 - 0.55 * u) / k)), cv.LINE_AA)
            ring = cv.GaussianBlur(ring, (0, 0), max(0.8, 0.012 * m / k))
            q = cv.resize(ring, (w, h), interpolation=cv.INTER_LINEAR)
            cv.add(page, cv.merge([cv.convertScaleAbs(q, alpha=c * 0.62 * hard * (1 - u) ** 1.3) for c in (1.0, 0.93, 0.78)]), dst=page)
        if hard > 0.5 and e < 0.95:
            g = random.Random(f"crack{no}")
            fade = min(1.0, (0.95 - e) / 0.45)
            out = min(1.0, e / 0.07)
            dark, light = [], []
            for i in range(17):
                a = math.tau * (i + g.uniform(-0.35, 0.35)) / 17
                x, y = cx + 0.86 * rx * math.cos(a), cy + 0.86 * ry * math.sin(a)
                far, a = m * g.uniform(0.10, 0.34) * hard * out, math.atan2(y - cy, x - cx)
                P, n = [(x, y)], 7
                for j in range(n):
                    a += g.uniform(-0.42, 0.42)
                    x, y = x + far / n * math.cos(a), y + far / n * math.sin(a)
                    P.append((x, y))
                    if j in (2, 4) and g.random() < 0.6:                       # a branch
                        c = a + g.choice([-1, 1]) * g.uniform(0.5, 0.9)
                        dark.append(([(x, y), (x + 0.22 * far * math.cos(c), y + 0.22 * far * math.sin(c)), (x + 0.4 * far * math.cos(c + 0.3), y + 0.4 * far * math.sin(c + 0.3))], 0.45))
                dark.append((P, 1.0))
            M = np.zeros((h, w), np.uint8)
            for P, wide in dark:                                              # each runs out into nothing
                for j, ((ax, ay), (bx, by)) in enumerate(zip(P, P[1:])):
                    cv.line(M, (int(ax * 16), int(ay * 16)), (int(bx * 16), int(by * 16)), 255, max(1, int(0.0085 * m * wide * (1 - j / len(P)))), cv.LINE_AA, 4)
            d = max(1, int(0.0022 * m))
            edge = cv.subtract(cv.warpAffine(M, np.float32([[1, 0, d], [0, 1, d]]), (w, h)), M)
            keep = cv.convertScaleAbs(M, alpha=0.80 * fade)
            page[:] = cv.multiply(page, cv.merge([cv.bitwise_not(keep)] * 3), scale=1 / 255)
            cv.add(page, cv.merge([cv.convertScaleAbs(edge, alpha=0.42 * fade)] * 3), dst=page)

    def _puff(o, page, b, no, u, see, many=46, low=False):
        """Sparks that a line throws up where it lands. u: 0 to 1."""
        from . import bling
        w, h, m = o.w, o.h, o.m
        x0, y0, x1, y1 = b if isinstance(b, tuple) else (b.x0, b.y0, b.x0 + b.whole.shape[1], b.y0 + b.whole.shape[0])
        g = random.Random(f"puff{no}{x0}")
        W_, H_ = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        P = []
        for _ in range(many):
            a = g.uniform(0, math.tau) if not low or g.random() < 0.3 else g.choice([0.0, math.pi]) + g.uniform(-0.5, 0.5)      # (from above: out to both sides)
            e = max(abs(math.cos(a)) / (W_ / 2), abs(math.sin(a)) / (H_ / 2))
            d = 1 / e + (0.05 + 0.34 * g.random() ** 1.5) * m * (1 - (1 - u) ** 3)
            x, y = cx + d * math.cos(a), cy + d * math.sin(a) + 0.16 * m * u * u
            q = see @ np.array([x, y, 1.0])
            P.append((q[0] / q[2], q[1] / q[2], m * g.uniform(0.008, 0.030) * (1 - 0.6 * u), (1 - u) ** 1.4 * g.uniform(0.5, 1.0)))
        bling.glow_at(page, P, (255, 226, 150))

    def _lay(o, page, b, yaw, pitch, lift, rise, seen, round_=None, other=None, share=1.0, band=None):
        """other: the word on the back of it, which has the rest of the thickness."""
        cv, w, h, m, T = o.cv, o.w, o.h, o.m, b.T
        H_, W_ = b.whole.shape
        see = lambda z: rise @ _flat(yaw, pitch, z + lift, w, h, o.far)
        P = [see(z) @ np.array([x, y, 1.0]) for z in (-T / 2, T / 2) for q in (b, other) if q for x in (q.x0, q.x0 + W_) for y in (q.y0, q.y0 + H_)]
        X, Y = [q[0] / q[2] for q in P], [q[1] / q[2] for q in P]
        u0, v0, u1, v1 = max(0, int(min(X)) - 3), max(0, int(min(Y)) - 3), min(w, int(max(X)) + 4), min(h, int(max(Y)) + 4)
        if u1 - u0 < 4 or v1 - v0 < 4:
            return
        to, back = np.array([[1, 0, -u0], [0, 1, -v0], [0, 0, 1.0]]), np.array([[1, 0, b.x0], [0, 1, b.y0], [0, 0, 1.0]])
        here = (u1 - u0, v1 - v0)
        # seen from the side a sheet is only a few points wide: it is made that narrow first, or the letters would fall to pieces
        thin = 1 if round_ is None else max(1, int(0.75 / max(0.02, abs(math.cos(yaw)))))
        slim = np.diag([W_ / max(1, W_ // thin), 1.0, 1.0])

        def turn(img, z):
            if thin > 1:
                img = cv.resize(img, (max(1, W_ // thin), H_), interpolation=cv.INTER_AREA)
            return cv.warpPerspective(img, to @ see(z) @ back @ slim if thin > 1 else to @ see(z) @ back, here, flags=cv.INTER_LINEAR)
        view = page[v0:v1, u0:u1]
        lx, ly = -0.50 * math.cos(yaw) - 0.9 * math.sin(yaw), -0.62 + 0.8 * math.sin(pitch)
        # ---- the sides: slices from the back to the front, each over the last
        t = yaw * 7 + pitch * 5 if round_ is None else 3 * round_
        c, s = math.cos(t), math.sin(t)
        if round_ is not None:
            c, s = c * abs(math.cos(yaw)), s * abs(math.cos(yaw))
        hf = o.half * (0.5 if round_ is None and math.hypot(rise[0, 0], rise[1, 0]) > 1.6 and min(w, h) > 700 else 1)
        size = (math.ceil(here[0] * hf), math.ceil(here[1] * hf))

        def slice_(b):
            """One slice of a body, and the way from it to the page."""
            lit = 0.47 + 0.24 * (b.nx * lx + b.ny * ly) + 0.19 * (b.mc * c - b.ms * s) + b.shine
            lit = cv.convertScaleAbs(cv.multiply(np.clip(lit, 0.06, 1.0).astype(np.float32), b.f, scale=200))
            E = cv.merge([lit, b.whole])
            if thin > 1:
                E = cv.dilate(E, np.ones((1, thin), np.uint8))
                E = cv.resize(E, (max(1, W_ // thin), H_), interpolation=cv.INTER_AREA)
            if hf < 1:
                E = cv.resize(E, None, fx=hf if thin == 1 else 1, fy=hf, interpolation=cv.INTER_AREA)
            return E, np.array([[1, 0, b.x0], [0, 1, b.y0], [0, 0, 1.0]]) @ np.diag([W_ / E.shape[1], H_ / E.shape[0], 1.0])
        mine, his = slice_(b), slice_(other) if other else None
        S = np.diag([size[0] / here[0], size[1] / here[1], 1.0]) @ to
        z0, z1 = see(-T / 2), see(T / 2)
        go = 0.0                                                              # how far its corners move from back to front: a slice for every step of it
        for x in (b.x0, b.x0 + W_):
            for y in (b.y0, b.y0 + H_):
                p, q = z0 @ np.array([x, y, 1.0]), z1 @ np.array([x, y, 1.0])
                go = max(go, math.hypot(p[0] / p[2] - q[0] / q[2], p[1] / p[2] - q[1] / q[2]))
        n = int(min(72, max(6, math.ceil(go * hf / 1.25))))
        if round_ is None and math.hypot(rise[0, 0], rise[1, 0]) > 1.25:      # it rushes past: nobody counts its slices
            n = min(n, 26)
        if round_ is not None:                                                # seen from the side, strokes are thin: the slices have to lie closer
            n = int(min(420, max(n, math.ceil(go * hf / min(2.6, max(0.9, 0.035 * m * hf * abs(math.cos(yaw))))))))
        acc = np.zeros((size[1], size[0], 2), np.uint8)
        order = list(range(n))
        if thin > 1:                                                          # we look in between the slices: from either end towards the one that is seen edge on
            ends = np.array([[b.x0, b.x0 + W_], [b.y0 + H_ / 2] * 2, [1.0, 1.0]])

            def faces(j):
                q = see(-T / 2 + T * j / (n - 1)) @ ends
                return q[0, 1] / q[2, 1] > q[0, 0] / q[2, 0]
            order = [j for j in order if faces(j)] + [j for j in order[::-1] if not faces(j)]
        for j in order:
            u = j / (n - 1)
            E, back2 = his if his and u < 1 - share else mine
            q = cv.warpPerspective(E, S @ see(-T / 2 + T * u) @ back2, size, flags=cv.INTER_LINEAR)
            k = 1.28 if u > 0.93 else 0.50 if u > 0.86 else 1.10 if u > 0.80 else 0.62 + 0.34 * u if u > 0.07 else 0.95      # a ridge, a groove, and the wall down to the back
            if round_ is not None:                                            # (both of its ends are fronts)
                e = 1 - abs(2 * u - 1)
                k = 1.28 if e < 0.10 else 0.50 if e < 0.20 else 1.10 if e < 0.28 else 0.80
            keep = cv.bitwise_not(cv.extractChannel(q, 1))
            acc = cv.add(cv.multiply(acc, cv.merge([keep, keep]), scale=1 / 255), cv.multiply(q, (k, 1.0, 0, 0)))
        if round_ is not None and abs(math.cos(yaw)) < 0.24:                  # one slice or another is seen exactly edge on and leaves a crack: it is closed
            k = max(1, int(0.022 * m * hf * min(1.0, (0.24 - abs(math.cos(yaw))) / 0.12))) | 1
            full = cv.morphologyEx(cv.copyMakeBorder(acc, 0, 0, k, k, cv.BORDER_CONSTANT), cv.MORPH_CLOSE, np.ones((1, k), np.uint8))[:, k:-k]
            crack = acc[..., 1] < 200
            acc[crack] = full[crack]
        e, a = cv.split(acc if hf == 1 else cv.resize(acc, here, interpolation=cv.INTER_LINEAR))
        a3 = cv.merge([a] * 3)
        body = cv.LUT(cv.merge([e] * 3), b.lut)
        view = o._over(view, cv.multiply(body, a3, scale=1 / 255), a)
        if round_ is not None:                                                # is its front to be seen at all? (from the side the near end hides it)
            q = z1 @ np.array([[b.x0, b.x0 + W_], [b.y0 + H_ / 2] * 2, [1.0, 1.0]])
            if q[0, 1] / q[2, 1] - q[0, 0] / q[2, 0] < 0.02 * m:
                page[v0:v1, u0:u1] = view
                if seen is not None:
                    seen[v0:v1, u0:u1] = cv.max(seen[v0:v1, u0:u1], a)
                return
        # ---- the light on the front
        g = 2.6 * yaw / 0.28 if round_ is None else 3 * round_
        beam = None if band is None else np.exp(-((b.along - band) / 0.070) ** 2) + 0.45 * np.exp(-((b.along - band + 0.115) / 0.022) ** 2)
        gleam = np.clip(b.gc * math.cos(g) + b.gs * math.sin(g), 0, 1).astype(np.float32) ** 6
        if b.floor:                                                           # the stones, a step down
            z = T / 2 - b.deep
            t = yaw * 34 + pitch * 27 if round_ is None else 14 * round_
            L = 1.03 + 0.24 * (b.pc * math.cos(t) - b.ps * math.sin(t)) + 0.24 * gleam - 0.42 * b.shade
            if beam is not None:
                L = L + 1.5 * beam
            q = cv.convertScaleAbs(cv.multiply(b.floorf, cv.merge([L.astype(np.float32)] * 3)))
            q = cv.min(q, cv.merge([b.floor[1]] * 3))
            view = o._over(view, turn(q, z), turn(b.floor[1], z))
            wall = cv.merge([cv.multiply(cv.convertScaleAbs(cv.multiply(np.clip(0.42 - 0.30 * (b.fx * lx + b.fy * ly), 0.05, 1).astype(np.float32), b.a.astype(np.float32), scale=0.8)), 1.0), b.a])
            k = max(3, min(9, math.ceil(b.deep * (abs(math.sin(yaw)) + abs(math.sin(pitch)) + 0.2) / 1.6)))
            for j in range(k):                                                # the inner sides of the rim
                q = turn(wall, z + b.deep * j / k)
                e, a_ = cv.split(q)
                view = o._over(view, cv.multiply(cv.LUT(cv.merge([e] * 3), b.lut), cv.merge([a_] * 3), scale=1 / 255), a_)
        L = 0.92 + 0.30 * (b.fx * lx + b.fy * ly) + 0.22 * gleam
        if beam is not None:
            L = L + 0.9 * beam
            gleam = gleam + 3.2 * beam.astype(np.float32)
        col = cv.add(cv.multiply(b.colf, cv.merge([L.astype(np.float32)] * 3)), cv.merge([cv.multiply(gleam, b.a.astype(np.float32) / 255, scale=30)] * 3))
        col = cv.min(cv.convertScaleAbs(cv.max(col, 0.0)), cv.merge([b.a] * 3))
        top = turn(b.a, T / 2)
        page[v0:v1, u0:u1] = o._over(view, turn(col, T / 2), top)
        if seen is not None:
            seen[v0:v1, u0:u1] = cv.max(seen[v0:v1, u0:u1], cv.max(a, top))
