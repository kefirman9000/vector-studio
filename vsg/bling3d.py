"""Bling lettering in videos: letters that are really thick. Every letter is a body of metal with a ridge at its front edge, a rim that stands up and
a floor of stones that lies deeper; all of it turns in perspective, so the sides come and go and the rim slides over the stones."""
import math
import random

import numpy as np

from .core import Doc, Shape, hex_to_rgb
from .overprint import SC
from .sway import _flat

WORD = (("Logo",), ("Stones",))                                                # the layers of the word: its front, and what lies in it
DISC = (("Disc",), ("Disc stones",))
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
        o.syrup = None
        o.bust = getattr(doc, "bust", None)
        if getattr(doc, "syrup", None):
            from . import drank
            o.syrup, o.pours = drank.Syrup(doc.width, doc.height, doc.syrup, min(620, max(240, 0.62 * o.m))), doc.syrup["show"]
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
            for white in (False, True):                                       # (their colours reach a little under their neighbours: no seams where two of them meet)
                d = Doc(doc.width, doc.height + over, "#000000")
                for n, shapes in layers:
                    d.layer(n).extend(Shape(s.path.map(lambda x, y: (x, y + over)) if over else s.path, "#FFFFFF" if white and s.fill else s.fill, "#FFFFFF" if white and s.stroke else s.stroke or (None if white else s.fill), s.width if s.stroke else 0.8 / k, s.cap, s.join, s.evenodd) for s in shapes)
                got.append(np.asarray(render(d, max(w, h + round(over * k))).convert("RGB")))
            return cv.multiply(got[0], got[1], scale=1 / 255), got[1][..., 0].copy()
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
        o.scratch, o.lit_, o.rock = S.get("scratch", []), {}, {}

        def rocking(names):
            """The sheets of the front and of the floor, as their stones look while the light goes round in them: {0: [..], 1: [..]}."""
            out = {}
            for at in (0, 1):
                R = {id(last): more for layer, last, more in S.get("rock", []) if layer in names[at]}
                if not R:
                    continue
                L = []
                for i in range(len(next(iter(R.values())))):
                    d = Doc(doc.width, doc.height, "#000000")
                    for n, shapes in (q for q in doc.layers if q[0] in names[at]):
                        for s in shapes:
                            d.layer(n).append(s)
                            d.layer(n).extend(R[id(s)][i] if id(s) in R else ())
                    L.append(np.asarray(render(d, max(w, h)).convert("RGB")).copy())
                out[at] = L
            o.rock[names] = out
        parts = {n: L for n, L in doc.layers}
        o.bodies = []                                                         # (thickness, how deep the floor lies, the front, the floor)
        chain = [("Chain", parts["Chain"])] if parts.get("Chain") else []
        if chain:
            more = 0.4 * min(doc.width, doc.height)
            o.bodies.append(o._body(sheet(chain, more), None, S["link"] * k, 0.0, S["side"]))
            o.bodies[-1].y0 -= round(more * k)
        rocking(WORD)
        if parts.get("Disc"):
            rocking(DISC)
        if parts.get("Disc"):                                                 # what the word lies on
            q = o._body(sheet([("Disc", parts["Disc"])]), sheet([("Disc stones", parts["Disc stones"])]) if parts.get("Disc stones") else None, S["disc"] * k, o.deep * 0.6, S["side"], 0.02 * o.m, DISC)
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
            o.bodies.append(o._body(front, low, o.T, o.deep, S["side"], S["gem"] * k, WORD))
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
            B.append(o._body(flip(front), flip(sheet(floor)) if floor else None, o.T, o.deep, S["side"], S["gem"] * k, WORD, True))
            o.back = B, flip(o.glow)
        o.half = 0.5 if w > 2600 or h > 2600 else 0.67 if o.m > 900 else 1.0
        cv.setUseOptimized(True)
        from . import impact, sway
        o.hit = impact.Impact(o) if move in sway.SLAMS else None              # those that hit the page have an engine of their own

    def head(o, page, yaw=0.0, pitch=0.0, up=0.0):
        """The head behind the word (goldhead.py). It turns less than the word, and lies in its shade."""
        cv = o.cv
        if not hasattr(o, "dark"):
            full = np.zeros((o.h, o.w), np.uint8)
            for b in o.bodies:
                y0, x0 = max(0, b.y0), max(0, b.x0)
                q = b.whole[y0 - b.y0:, x0 - b.x0:][:o.h - y0, :o.w - x0]
                full[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = cv.max(full[y0:y0 + q.shape[0], x0:x0 + q.shape[1]], q)
            k = 4
            low = cv.resize(full, (o.w // k + 1, o.h // k + 1), interpolation=cv.INTER_AREA).astype(np.float32) / 255
            low = np.minimum(1.0, 1.7 * cv.GaussianBlur(low, (0, 0), 0.020 * o.m / k))
            o.dark = 0.88 * cv.resize(low, (o.w, o.h), interpolation=cv.INTER_LINEAR)
        return o.bust.lay(page, 0.62 * yaw, 0.5 * pitch, cv, 0.6 * up, o.dark)

    def word(o):
        """The letters as the mirror balls see them: small, from the front."""
        from . import orbs
        if not orbs.mirrors(o.orbs):
            return None
        if not hasattr(o, "small"):
            cv, w, h = o.cv, o.w, o.h
            col, a = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), np.uint8)
            for b in o.bodies:
                y0, x0 = max(0, b.y0), max(0, b.x0)
                cut = lambda q: q[y0 - b.y0:, x0 - b.x0:][:h - y0, :w - x0]
                for c, m in ([b.floor] if b.floor else []) + [(b.col, b.a)]:
                    c, m = cut(c), cut(m)
                    S = np.s_[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
                    col[S] = np.where(m[..., None] > 127, c, col[S])
                    a[S] = cv.max(a[S], m)
            z = 72 / min(w, h)
            at = lambda q: cv.resize(q, (max(1, round(w * z)), max(1, round(h * z))), interpolation=cv.INTER_AREA).astype(np.float32) / 255
            c, m = at(col), at(a)
            o.small = c / np.maximum(m, 0.05)[..., None], m
        return o.small

    def _scratches(o, cut, names, mirror):
        """The fine scratches of a body (bling.scratched), for its front and for its floor: how much of each place lights up, and when: a*cos(t) + b*sin(t); and its broad light."""
        cv, out = o.cv, o.lit_.get(names, {})                                # (the letters one by one share them)
        for s in o.scratch if names not in o.lit_ else ():
            at = next((k for k in (0, 1) if s["layer"] in names[k]), None)
            if at is None:
                continue
            k, (x0, y0, x1, y1) = o.unit_, s["box"]
            if at not in out:
                out[at] = [np.zeros((o.h, o.w), np.float32), np.zeros((o.h, o.w), np.float32), None]
            on = np.zeros((o.h, o.w), np.uint8)
            cv.fillPoly(on, [np.round(np.array(r, float) * o.per * 16).astype(np.int32) for r in s["U"]], 255, cv.LINE_AA, 4)
            d = np.stack([np.cos(s["a"]), np.sin(s["a"])], 1) * s["long"][:, None]
            L = np.round(np.stack([s["P"] - d, s["P"] + d], 1) * k * 16).astype(np.int32)
            n = 12
            no = (s["tip"] / (2 * math.pi) * n).astype(int) % n
            for i in range(n):
                m = np.zeros((o.h, o.w), np.uint8)
                cv.polylines(m, list(L[no == i]), False, 255, 1, cv.LINE_AA, 4)
                m = cv.multiply(m, on, scale=1 / 255).astype(np.float32) / 255
                out[at][0] += m * math.cos((i + 0.5) / n * 2 * math.pi)
                out[at][1] += m * math.sin((i + 0.5) / n * 2 * math.pi)
            if s["hot"]:
                if out[at][2] is None:
                    out[at][2] = [np.full((o.h, o.w), 9.0, np.float32), s["hot"][2]]
                Y, X = np.mgrid[0:o.h, 0:o.w].astype(np.float32)
                way = (Y / k - y0) / max(1, y1 - y0) + s["hot"][1] * ((X / k - x0) / max(1, x1 - x0) - 0.5) - s["hot"][0]
                out[at][2][0] = np.where(on > 0, way, out[at][2][0])
        o.lit_[names] = out
        fit = lambda q: cut(q[:, ::-1].copy() if mirror else q)
        return {at: (fit(q[0]), fit(q[1]), (fit(q[2][0]), q[2][1]) if q[2] else None) for at, q in out.items()}

    def _rocked(o, b, at, yaw, pitch, round_):
        """The front (0) or the floor (1) of a body, its stones as the light goes through them just now."""
        first = b.colf if at == 0 else b.floorf
        L = b.rock.get(at)
        if not L:
            return first
        n = len(L) + 1
        u = (n * ((15 * yaw + 12 * pitch if round_ is None else 9 * round_) / (2 * math.pi))) % n
        i, f = int(u) % n, u - int(u)
        f = f * f * (3 - 2 * f)                                               # (a flash comes quickly and stays a moment)
        A, B = (first if k == 0 else L[k - 1].astype(np.float32) for k in (i, (i + 1) % n))
        return o.cv.addWeighted(A, 1 - f, B, f, 0)

    def _glints(o, b, at, yaw, pitch, round_, gleam, beam):
        """What its scratches add to a surface just now: (how much lighter all of it is, the light on single scratches), or None."""
        if at not in b.scr:
            return None
        C, S, hot = b.scr[at]
        t = 15 * yaw + 19 * pitch if round_ is None else 9 * round_
        lit = np.maximum(0.0, C * math.cos(t) + S * math.sin(t))
        here, more = 0.30 + 0.75 * gleam, 0.0
        if hot is not None:                                                   # the broad light wanders up and down as it tips, and its scratches burn in it
            way, wide = hot
            go = 2.3 * (pitch - o.pitch0) + 0.9 * (yaw - o.yaw0) if round_ is None else 0.55 * math.sin(round_)
            peak = np.exp(-((way - go) / wide) ** 2).astype(np.float32)
            under = np.exp(-((way - go - 2.0 * wide) / (0.85 * wide)) ** 2).astype(np.float32)
            more = 0.62 * peak - 0.34 * under
            here = 0.10 + 1.05 * peak + 0.35 * gleam
        if beam is not None:
            here = here + 1.4 * beam
        return more, (lit * here * 150).astype(np.float32)

    def _body(o, front, floor, T, deep, side, gem=8.0, names=((), ()), mirror=False):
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
            soft = cv.GaussianBlur(q, (0, 0), max(1.5, r * s))         # (never finer than the points of the picture, or the light goes up and down their stairs)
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
        b.scr = o._scratches(cut, names, mirror)
        b.rock = {at: [cut(q[:, ::-1].copy() if mirror else q) for q in L] for at, L in o.rock.get(names, {}).items()}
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
            out.append((q[0], o._body(cut(front), cut(floor) if floor else None, o.T, o.deep, S["side"], S["gem"] * k, WORD)))
        return out

    def _over(o, page, col, a):
        cv = o.cv
        return cv.add(cv.multiply(page, cv.merge([cv.bitwise_not(a)] * 3), scale=1 / 255), col)

    def frame(o, yaw, pitch, high=0.0, up=0.0, tell=False, tt=0.0, secs=10.0):
        """One picture. In a full turn the back is drawn as a front that is turned less. Mirrored, it is seen as if one walked round it. To be read from
        both sides the body has a word on either side: the one that faces us takes up all of its thickness, and hands it over while it turns away."""
        if o.move == "screw":
            return o._screwed(tell, tt, secs)
        if o.hit:
            return o.hit.frame(yaw, pitch, high, up, tell, tt, secs)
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
        A = dict(lines=None, shake=(0.0, 0.0), flash=0.0, band=None, puff=[], glow=1.0, zoom=1.0, swing=0.0, yaw=0.0, pitch=0.0, lights=1.0, wall=1.0)
        F = o.speed
        if o.move == "beat":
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
        if o.orbs:                                                            # they stand between the wall and the word
            from . import orbs
            if orbs.clear(o.orbs):
                page = orbs.lens(page, o.orbs, tt, o.unit[0], cv, 0)
            orbs.draw(page, o.orbs, tt, o.unit[0], secs, cv, 1 + 0.9 * (A["zoom"] - 1), (), o.word(), 1.0 if A["glow"] > 0.99 else A["glow"], 0)
        if o.bust:
            page = o.head(page, yaw - o.yaw0 if turn is None else 0.5 * math.sin(turn), pitch - o.pitch0, up)
        seen = np.zeros((h, w), np.uint8) if tell else None
        for i, b in enumerate(bodies):
            R = rise
            o._lay(page, b, yaw, pitch, lift + b.z, R, seen, turn, o.back[0][i] if share < 0.999 else None, share, A["band"])
        if o.orbs and orbs.clear(o.orbs):
            page = orbs.lens(page, o.orbs, tt, o.unit[0], cv, 1)
        elif o.orbs and orbs.before(o.orbs):                                  # those that fly round it are before it now
            page = np.ascontiguousarray(page)
            orbs.draw(page, o.orbs, tt, o.unit[0], secs, cv, 1 + 0.9 * (A["zoom"] - 1), (), None, 1.0, 1)
        if o.lights and wide > 0.12 and A["lights"] > 0.02:
            Z = rise @ _flat(yaw, pitch, o.T / 2 + lift, w, h, o.far)

            def at(x, y):
                q = Z @ np.array([w - x if flip else x, y, 1.0])
                return q[0] / q[2], q[1] / q[2]
            o.lights.on(page, None if o.move == "rest" else (ty / o.gain * 1.3, tp / o.gain * 1.3), tt, secs, at, turn, min(1.0, (wide - 0.12) / 0.4) * A["lights"], A["band"], w)
        if o.syrup and wide > 0.12:                                           # it runs down their fronts, and turns with them
            Z = rise @ _flat(yaw, pitch, o.T / 2 + lift, w, h, o.far)
            Z = Z @ np.array([[-1, 0, w], [0, 1, 0], [0, 0, 1.0]]) if flip else Z
            page, wet = o.syrup.lay(page, o.unit[0], tt, secs, Z, o.pours, turn=turn)
            if tell:
                seen[:] = cv.max(seen, wet)
        if o.rain:
            moneyrain.draw(page, [q for q in o.rain if q["near"] > 0], tt, *o.unit, secs, cv)
        if A["flash"] > 0.01:
            page = cv.convertScaleAbs(page, alpha=1 - 0.6 * A["flash"], beta=255 * 0.6 * A["flash"])
        return (page, seen) if tell else page

    def _lay(o, page, b, yaw, pitch, lift, rise, seen, round_=None, other=None, share=1.0, band=None, see=None, most=72, part=None):
        """see: another way to the page than by turning about its middle. other: the word on the back of it, which has the rest of the thickness.
        part: only its "sides", or only its "front" (letters that stand side by side: the sides of all come before the first front)."""
        cv, w, h, m, T = o.cv, o.w, o.h, o.m, b.T
        H_, W_ = b.whole.shape
        see = see or (lambda z: rise @ _flat(yaw, pitch, z + lift, w, h, o.far))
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
        way = (lambda z: to @ see(z) @ back) if thin == 1 else None           # (for the graphics card)
        view = page[v0:v1, u0:u1]
        lx, ly = -0.50 * math.cos(yaw) - 0.9 * math.sin(yaw), -0.62 + 0.8 * math.sin(pitch)
        # ---- the sides: slices from the back to the front, each over the last
        t = yaw * 7 + pitch * 5 if round_ is None else 3 * round_
        c, s = math.cos(t), math.sin(t)
        if round_ is not None:
            c, s = c * abs(math.cos(yaw)), s * abs(math.cos(yaw))
        hf = o.half * (0.5 if most < 30 and o.m > 700 else 1)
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
        if part == "front":
            return o._front(page, b, T, yaw, pitch, lx, ly, turn, seen, round_, band, None, (u0, v0, u1, v1), way)
        mine, his = slice_(b), slice_(other) if other else None
        S = np.diag([size[0] / here[0], size[1] / here[1], 1.0]) @ to
        z0, z1 = see(-T / 2), see(T / 2)
        go = 0.0                                                              # how far its corners move from back to front: a slice for every step of it
        for x in (b.x0, b.x0 + W_):
            for y in (b.y0, b.y0 + H_):
                p, q = z0 @ np.array([x, y, 1.0]), z1 @ np.array([x, y, 1.0])
                go = max(go, math.hypot(p[0] / p[2] - q[0] / q[2], p[1] / p[2] - q[1] / q[2]))
        n = int(min(most, max(6, math.ceil(go * hf / 1.0))))
        if round_ is not None:                                                # seen from the side, strokes are thin: the slices have to lie closer
            n = int(min(420, max(n, math.ceil(go * hf / min(2.6, max(0.9, 0.035 * m * hf * abs(math.cos(yaw))))))))
        acc = np.zeros((size[1], size[0], 2), np.uint8)
        edge = np.zeros((size[1], size[0]), np.uint8)                         # where many slices end at the same place their soft edges would add up to a hard one: the outline is that of the fullest
        order = list(range(n))
        if thin > 1:                                                          # we look in between the slices: from either end towards the one that is seen edge on
            ends = np.array([[b.x0, b.x0 + W_], [b.y0 + H_ / 2] * 2, [1.0, 1.0]])

            def faces(j):
                q = see(-T / 2 + T * j / (n - 1)) @ ends
                return q[0, 1] / q[2, 1] > q[0, 0] / q[2, 0]
            order = [j for j in order if faces(j)] + [j for j in order[::-1] if not faces(j)]
        def gain(u):
            """How bright a slice is: a ridge, a groove, and the wall down to the back."""
            if round_ is None:
                return 1.28 if u > 0.93 else 0.50 if u > 0.86 else 1.10 if u > 0.80 else 0.62 + 0.34 * u if u > 0.07 else 0.95
            e = 1 - abs(2 * u - 1)                                            # (both of its ends are fronts)
            return 1.28 if e < 0.10 else 0.50 if e < 0.20 else 1.10 if e < 0.28 else 0.80
        from . import card
        gpu, done = card.now(), None
        if gpu:                                                               # all of them in one go
            us = [j / (n - 1) for j in order]
            back_ = [bool(his) and u < 1 - share for u in us]
            try:
                done = gpu.slices(mine[0], his[0] if his else None, [S @ see(-T / 2 + T * u) @ (his if q else mine)[1] for u, q in zip(us, back_)], [gain(u) for u in us], back_, size)
                acc, edge = done[..., :2].copy(), done[..., 2].copy()
            except Exception:
                card.lost()
                done = None
        for j in order if done is None else ():
            u = j / (n - 1)
            E, back2 = his if his and u < 1 - share else mine
            q = cv.warpPerspective(E, S @ see(-T / 2 + T * u) @ back2, size, flags=cv.INTER_LINEAR)
            k = gain(u)
            keep = cv.extractChannel(q, 1)
            edge = cv.max(edge, keep)
            keep = cv.bitwise_not(keep)
            acc = cv.add(cv.multiply(acc, cv.merge([keep, keep]), scale=1 / 255), cv.multiply(q, (k, 1.0, 0, 0)))
        if round_ is not None and abs(math.cos(yaw)) < 0.24:                  # one slice or another is seen exactly edge on and leaves a crack: it is closed
            k = max(1, int(0.022 * m * hf * min(1.0, (0.24 - abs(math.cos(yaw))) / 0.12))) | 1
            full = cv.morphologyEx(cv.copyMakeBorder(acc, 0, 0, k, k, cv.BORDER_CONSTANT), cv.MORPH_CLOSE, np.ones((1, k), np.uint8))[:, k:-k]
            crack = acc[..., 1] < 200
            acc[crack] = full[crack]
        e, a = cv.split(acc)
        if thin == 1:                                                         # its colour goes on past the edge, the edge itself is soft
            e, a = cv.divide(e, cv.max(a, 1), scale=255), edge
        if hf != 1:
            e, a = (cv.resize(q, here, interpolation=cv.INTER_LINEAR) for q in (e, a))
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
        if part == "sides":
            page[v0:v1, u0:u1] = view
            if seen is not None:
                seen[v0:v1, u0:u1] = cv.max(seen[v0:v1, u0:u1], a)
            return
        page[v0:v1, u0:u1] = view
        o._front(page, b, T, yaw, pitch, lx, ly, turn, seen, round_, band, a, (u0, v0, u1, v1), way)

    def _front(o, page, b, T, yaw, pitch, lx, ly, turn, seen, round_, band, a, box, way=None):
        """The light on the front, and its stones."""
        cv, (u0, v0, u1, v1) = o.cv, box
        view = page[v0:v1, u0:u1]
        g = 2.6 * yaw / 0.28 if round_ is None else 3 * round_
        beam = None if band is None else np.exp(-((b.along - band) / 0.070) ** 2) + 0.45 * np.exp(-((b.along - band + 0.115) / 0.022) ** 2)
        from . import card
        gpu = card.now() if way else None                                     # the graphics card puts it all together at the end
        low = wall = None
        ways = [None]
        gleam = np.clip(b.gc * math.cos(g) + b.gs * math.sin(g), 0, 1).astype(np.float32) ** 6
        if b.floor:                                                           # the stones, a step down
            z = T / 2 - b.deep
            t = yaw * 34 + pitch * 27 if round_ is None else 14 * round_
            L = 1.03 + (0.10 if 1 in b.rock else 0.24) * (b.pc * math.cos(t) - b.ps * math.sin(t)) + 0.24 * gleam - 0.42 * b.shade
            if beam is not None:
                L = L + 1.5 * beam
            spark = o._glints(b, 1, yaw, pitch, round_, gleam, beam)
            if spark is not None:
                L = L + spark[0]
            q = cv.multiply(o._rocked(b, 1, yaw, pitch, round_), cv.merge([L.astype(np.float32)] * 3))
            if spark is not None:
                q = cv.add(q, cv.merge([spark[1], spark[1] * 0.97, spark[1] * 0.86]))
            q = cv.convertScaleAbs(cv.max(q, 0.0))
            q = cv.min(q, cv.merge([b.floor[1]] * 3))
            if gpu:
                low, ways = (q, b.floor[1]), [way(z)]
            else:
                view = o._over(view, turn(q, z), turn(b.floor[1], z))
            wall = cv.merge([cv.convertScaleAbs(np.clip(0.42 - 0.30 * (b.fx * lx + b.fy * ly), 0.05, 1).astype(np.float32), alpha=204), b.a])
            k = max(3, min(9, math.ceil(b.deep * (abs(math.sin(yaw)) + abs(math.sin(pitch)) + 0.2) / 1.6)))
            if gpu:
                ways += [way(z + b.deep * j / k) for j in range(k)]
            for j in () if gpu else range(k):                                 # the inner sides of the rim
                q = turn(wall, z + b.deep * j / k)
                e, a_ = cv.split(q)
                view = o._over(view, cv.multiply(cv.LUT(cv.merge([e] * 3), b.lut), cv.merge([a_] * 3), scale=1 / 255), a_)
        L = 0.92 + 0.30 * (b.fx * lx + b.fy * ly) + 0.22 * gleam
        if beam is not None:
            L = L + 0.9 * beam
            gleam = gleam + 3.2 * beam.astype(np.float32)
        col = cv.add(cv.multiply(o._rocked(b, 0, yaw, pitch, round_), cv.merge([L.astype(np.float32)] * 3)), cv.merge([cv.multiply(gleam, b.a.astype(np.float32) / 255, scale=30)] * 3))
        spark = o._glints(b, 0, yaw, pitch, round_, gleam, beam)
        if spark is not None:
            col = cv.add(col, cv.merge([spark[1], spark[1] * 0.97, spark[1] * 0.86]))
        col = cv.min(cv.convertScaleAbs(cv.max(col, 0.0)), cv.merge([b.a] * 3))
        done = None
        if gpu:
            ways.append(way(T / 2))
            ways[0] = ways[-1] if ways[0] is None else ways[0]
            try:
                done = gpu.front(view, (col, b.a), low, wall, b.lut, ways)
            except Exception:                                                 # (the processor does it all again, and the rest of the video)
                card.lost()
                return o._front(page, b, T, yaw, pitch, lx, ly, turn, seen, round_, band, a, box)
        if done:
            page[v0:v1, u0:u1], top = done
        else:
            top = turn(b.a, T / 2)
            page[v0:v1, u0:u1] = o._over(view, turn(col, T / 2), top)
        if seen is not None:
            seen[v0:v1, u0:u1] = cv.max(seen[v0:v1, u0:u1], top if a is None else cv.max(a, top))
