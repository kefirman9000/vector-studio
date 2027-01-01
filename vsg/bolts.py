"""Lightning on a logo, a scene or a poster: bolts that strike its letters, arcs that crawl along them, bolts that shoot out of it.

It looks at the finished picture to see where the letters are, so it goes on every logo, also on one that turns in a video. A picture gets shapes; the
frames of a video get light. Big strikes come at least a second apart, and only their surroundings light up: a page that flashes quickly is
dangerous for some people, and video sites turn it down."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import anim, press

TAU = math.tau
KINDS = {"none": "None", "auto": "Random", "storm": "A whole storm", "strike": "Bolts that strike it", "arcs": "Arcs along the letters", "burst": "Bolts that shoot out of it",
         "balls": "From the balls or eyes to the logo", "links": "From ball to ball", "web": "Balls and logo, all linked", "laser": "Laser beams from the balls or eyes"}
COLORS = {"auto": "Random", "ice": "Ice blue", "purple": "Purple", "white": "White", "green": "Green", "orange": "Orange", "pink": "Pink", "red": "Red"}
MANY = {"auto": "Random", "few": "A little", "some": "Some", "many": "A lot"}
LOOKS = {"glow": "Glowing light", "auto": "Random", "dither": "Dithered pixels", "pixel": "Big pixels", "dots": "Printed dots", "lines": "Engraved lines", "ink": "Comic book ink", "glitch": "Glitch (colors torn apart)",
         "jpeg": "Saved at 5% quality", "mosh": "Datamoshed (melts in videos)", "mix": "Every bolt another one"}
#        the light far out, the light near by, the bolt itself; on a light page: the bolt, the light
LIGHT = {"ice": ("#1470E8", "#58C8FF", "#EAF9FF"), "purple": ("#6A1FE0", "#B070FF", "#F6ECFF"), "white": ("#7C8CB0", "#DCE6FF", "#FFFFFF"), "green": ("#12A040", "#6CFF6A", "#F2FFE4"), "orange": ("#E85A08", "#FFB040", "#FFF6DC"),
         "pink": ("#D81B8C", "#FF7AC8", "#FFEDF8"), "red": ("#C80A18", "#FF5A48", "#FFE9E0")}
ON = ("metal", "graffiti", "bling")
DIALS = {"size": (0.3, 3.0), "glow": (0.0, 2.5), "jag": (0.2, 1.8), "twigs": (0.0, 3.0), "speed": (0.4, 1.6)}
SEEN = {}                                                                     # what the design that was drawn last told of itself: its balls, its letters


NOW = [0.0]                                                                   # the moment of the loop that the frame shows


def tell(W, H, balls=None, letters=None, eyes=None, solid=False, stand=None, front=None):
    """A design says what is where on it. balls: [(x, y, radius, number)] on its page, or a function that gives them; letters(w, h): how much of each place
    is lettering, stand(w, h, balls): exactly what flames stand behind, front: the lowest layer that flames of a picture stay behind, solid: the glow goes behind everything there is, not only behind the letters, eyes: {number: (pupil x, y, a place before it x, y) or None} (asked only if there is lightning, after the design has been drawn)."""
    SEEN.clear()
    SEEN.update(W=W, H=H, balls=balls, letters=letters, eyes=eyes, turn=None, solid=solid, stand=stand, front=front)


def turned(M, big, frame):
    """The finished picture (big: its height) was turned as one card into a frame of this height by the matrix M."""
    if SEEN:
        SEEN["turn"] = np.asarray(M), big, frame


def _told():
    """(the balls in heights of the picture, the letters 220 rows high or None, where the eyes look)"""
    if not SEEN:
        return [], None, {}
    W, H, turn = SEEN["W"], SEEN["H"], SEEN["turn"]
    B = SEEN["balls"]
    B = [(x / H, y / H, r / H, no) for x, y, r, no in (B() if callable(B) else B or [])]
    E = {no: q and [v / H for v in q] for no, q in (SEEN["eyes"] or {}).items()}
    M = SEEN["letters"] and np.asarray(SEEN["letters"](round(220 * W / H), 220), np.float32)
    if turn:
        T, big, frame = turn
        T = np.diag([1 / frame, 1 / frame, 1]) @ T @ np.diag([big, big, 1])
        go = lambda x, y: (lambda q: (q[0] / q[2], q[1] / q[2]))(T @ np.array([x, y, 1.0]))
        B = [(*go(x, y), r * big / frame, no) for x, y, r, no in B]
        E = {no: q and [*go(*q[:2]), *go(*q[2:])] for no, q in E.items()}
        if M is not None:
            import cv2 as cv
            M = cv.warpPerspective(M, np.diag([220, 220, 1]) @ T @ np.diag([1 / 220, 1 / 220, 1]), M.shape[::-1])
    return B, M, E


def can(module, style=None):
    """Can lightning go on the designs of this module? On logos, and on whatever the wax goes on: scenes, posters and whole pages."""
    from . import geoart110
    return str(module).rsplit(".", 1)[-1] in ON or geoart110.can_top(module, style)


def asked(p, module, style=None):
    """What was asked for with these settings ("storm~ice~some~glow~1"; "~size=2.0,jag=0.5" before the last, when more than that was picked), or None.
    The last: 1 = the letters may tell where they are, 2 = it is no logo: look for what stands before the sky."""
    get = (lambda k, z: p.get(k, z)) if isinstance(p, dict) else (lambda k, z: getattr(p, k, z))
    top = get("bolt_top", "none") if p is not None else "none"
    if top in (None, "none") or top not in KINDS or not can(module, style):
        return None
    more = [f"{k}={round(float(get('bolt_' + k, 1.0)), 2)}" for k in DIALS if abs(float(get("bolt_" + k, 1.0)) - 1) > 0.004]
    more = "~" + ",".join(more) if more else ""
    return f"{top}~{get('bolt_color', 'auto')}~{get('bolt_many', 'auto')}~{get('bolt_look', 'glow')}{more}~{2 if str(module).rsplit('.', 1)[-1] not in ON else 1 if _new(p) else 0}"


def _dials(spec):
    """How thick, bright, jagged .. it was asked to be, 1 = as it is."""
    out = dict.fromkeys(DIALS, 1.0)
    q = spec.split("~")
    for z in q[4].split(",") if len(q) > 5 else ():
        k, _c, v = z.partition("=")
        out[k] = min(max(float(v), DIALS[k][0]), DIALS[k][1])
    return out


def _new(p):
    """Designs from before the letters told where they are keep their bolts."""
    from .params import RenderParams
    return (p.get("word_set", RenderParams.word_set) if isinstance(p, dict) else p.word_set) >= 12


def split(p, module, more=None, style=None):
    """(the settings without it, what a video lays on its frames: this, and what else there was)."""
    spec = asked(p, module, style)
    if not spec:
        return p, more
    aim = {"eye_aim": "logo"} if spec.split("~")[0] in ("balls", "web", "laser") else {}
    return press._with(p, {"bolt_top": "none", **aim}), "bolt:" + spec + (f"+{more}" if more else "")


def _chosen(spec, seed):
    kind, col, many, look = spec.split("~")[:4]
    g = random.Random(f"bolt{seed}")
    a, b, c = g.choice(["storm", "storm", "strike", "arcs", "burst"]), g.choice(["ice", "ice", "ice", "purple", "purple", *LIGHT]), g.choice(["few", "some", "some", "many"])
    d = g.choice([k for k in LOOKS if k != "auto"] + ["dither", "dither"])
    if kind == "auto" and spec.endswith("~1") and SEEN.get("balls") and random.Random(f"balls{seed}").random() < 0.6:
        a = g.choice(["balls", "balls", "links", "web", "laser"])
    return a if kind == "auto" else kind, b if col not in LIGHT else col, c if many == "auto" else many, d if look not in LOOKS or look == "auto" else look


def _scene(q):
    """What lightning would strike in a scene (q: rows x w x 3, small): what stands before the sky, or, where there is no sky, the shapes that stand out most."""
    import cv2 as cv
    rows, w = q.shape[:2]
    a = cv.GaussianBlur(q.astype(np.uint8), (0, 0), 0.8)
    sky = np.zeros((rows + 2, w + 2), np.uint8)
    for x in range(2, w - 2, 6):                                              # from the upper edge on, as far as the colours change softly
        if not sky[2, x + 1]:
            cv.floodFill(a.copy(), sky, (x, 1), 0, (5,) * 3, (5,) * 3, 4 | cv.FLOODFILL_MASK_ONLY | (1 << 8))
    sky = sky[1:-1, 1:-1]
    M = cv.morphologyEx(1 - sky, cv.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, of, stat, _c = cv.connectedComponentsWithStats(M, connectivity=8)      # stars and birds are not worth a bolt
    big = [i for i in range(1, n) if stat[i, cv.CC_STAT_AREA] > 0.004 * rows * w]
    M = np.isin(of, big).astype(np.uint8)
    if sky.mean() > 0.12 and 0.01 < M.mean() < 0.88 and M[:round(0.06 * rows)].mean() < 0.5:
        return M
    near, far = cv.GaussianBlur(q.astype(np.float32), (0, 0), 1.2), cv.GaussianBlur(q.astype(np.float32), (0, 0), 26)
    D = np.abs(near - far).max(2)
    y, x = np.mgrid[0:rows, 0:w]
    D *= np.exp(-1.2 * (((x + 0.5) / w * 2 - 1) ** 2 + ((y + 0.5) / rows * 2 - 1) ** 2))      # rather in the middle than at the edges of the page
    M = cv.morphologyEx((D > max(12.0, float(np.percentile(D, 78)))).astype(np.uint8), cv.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, of, stat, _c = cv.connectedComponentsWithStats(M, connectivity=8)
    big = sorted(range(1, n), key=lambda i: -stat[i, cv.CC_STAT_AREA])[:9]
    return np.isin(of, big).astype(np.uint8)


class Logo:
    """Where the letters are in a picture. Places are in heights of the picture."""

    def __init__(s, a, told=False, scene=False):
        h, w = a.shape[:2]
        s.w, rows = w / h, 220
        q = np.asarray(Image.fromarray(np.ascontiguousarray(a)).resize((max(8, round(rows * w / h)), rows), Image.BOX, reducing_gap=2.0)).astype(np.int16)
        rim = np.concatenate([q[:6].reshape(-1, 3), q[-6:].reshape(-1, 3), q[:, :6].reshape(-1, 3), q[:, -6:].reshape(-1, 3)])
        s.page = np.median(rim, 0)
        s.calm = float(np.abs(rim - s.page).max(1).mean()) < 22               # one colour behind it, not a scene
        M = (np.abs(q - s.page).max(2) > 70)
        B = np.pad(M[1:, 1:] & M[:-1, 1:] & M[1:, :-1] & M[:-1, :-1], 1)       # specks are not letters
        M = (B[1:, 1:] | B[:-1, 1:] | B[1:, :-1] | B[:-1, :-1]).astype(np.uint8)
        part = M.mean()
        if not s.calm or part < 0.006 or part > 0.7:                          # no telling: about where a logo stands
            y, x = np.mgrid[0:rows, 0:M.shape[1]]
            M = ((np.abs(x / rows - s.w / 2) < 0.36 * s.w) & (np.abs(y / rows - 0.5) < 0.17)).astype(np.uint8)
            if scene:
                Q = _scene(q)
                M = Q if Q.any() else M
        s.M, s.k, s.cover = M, 1 / rows, None
        N = np.pad(M, 1, mode="edge")
        s.balls, mine, s.eyes = _told() if told else ([], None, {})
        if told:                                                              # the letters of this very frame, as they stand now (videos of letters that turn)
            from . import mosh
            live = mosh.LETTERS.get()
            if live is not None and live.shape == (h, w):
                mine = np.asarray(Image.fromarray(live).resize((M.shape[1], rows), Image.BOX)).astype(np.float32) / 255
        if mine is not None and mine.shape == M.shape and (mine > 0.5).mean() > 0.004:
            M = s.M = (mine > 0.5).astype(np.uint8)
            s.cover = mine                                                    # how much of every place is letter: what stands on them moves as softly as they do
            N = np.pad(M, 1, mode="edge")
        edge = M & ~(N[1:-1, 2:] & N[1:-1, :-2] & N[2:, 1:-1] & N[:-2, 1:-1])
        y, x = np.nonzero(edge)
        s.P = np.stack([x + 0.5, y + 0.5], 1) * s.k
        x0, x1, y0, y1 = (*np.percentile(s.P[:, 0], (2, 98)), *np.percentile(s.P[:, 1], (3, 97)))
        s.box = x0, y0, x1, y1
        s.light = float(s.page @ (0.299, 0.587, 0.114)) > 150

    def near(s, u, v):
        """The place on an edge of the letters that is nearest to (u, v), 0..1 of the box round them: it stays there while the logo moves."""
        x0, y0, x1, y1 = s.box
        p = x0 + u * (x1 - x0), y0 + v * (y1 - y0)
        return tuple(s.P[np.argmin(((s.P - p) ** 2).sum(1))])

    def sight(s, no, r, far=9.0):
        """Eye no: (its pupil, the first letter in its line of sight or the end of the page, was it a letter), or None: it looks at you."""
        q = s.eyes.get(no)
        if not q:
            return None
        n = math.hypot(q[2] - q[0], q[3] - q[1]) or 1.0
        ux, uy = (q[2] - q[0]) / n, (q[3] - q[1]) / n
        R, C = s.M.shape
        d = r * 0.8 if "ride" not in SEEN else max(1.2 * r, 0.13)             # (eyes that pass close to the letters shoot past the nearest)
        while d < far:
            x, y = q[0] + ux * d, q[1] + uy * d
            if d > r * 1.2 and any(m != no and math.hypot(x - bx, y - by) < 0.9 * br for bx, by, br, m in s.balls):
                return tuple(q[:2]), (x, y), True                             # another ball stands in the way
            if not (-0.02 < x < s.w + 0.02 and -0.02 < y < 1.02):
                break
            if s.M[min(R - 1, max(0, int(y * R))), min(C - 1, max(0, int(x * R)))]:
                return tuple(q[:2]), (x + ux * 0.012, y + uy * 0.012), True
            d += 0.004
        return tuple(q[:2]), (q[0] + ux * d, q[1] + uy * d), False

    def top(s, u, low=False):
        """The highest (lowest) place of the letters at u of their width."""
        x = s.box[0] + u * (s.box[2] - s.box[0])
        Q = s.P[np.abs(s.P[:, 0] - x) < 0.02]
        Q = Q if len(Q) else s.P
        return tuple(Q[(np.argmax if low else np.argmin)(Q[:, 1])])


def _line(g, a, b, rough=0.2, least=0.012, bow=(0.0, 0.0)):
    """A jagged way from a to b. bow: which way its middle bends."""
    P, first, amp = [a, b], True, rough * getattr(g, "jag", 1.0)
    while True:
        out, d = [P[0]], 0.0
        for p, q in zip(P, P[1:]):
            n = math.dist(p, q)
            d = max(d, n)
            o = g.gauss(0, 1) * amp * n * 0.55
            mx, my = (p[0] + q[0]) / 2 - (q[1] - p[1]) / max(n, 1e-6) * o, (p[1] + q[1]) / 2 + (q[0] - p[0]) / max(n, 1e-6) * o
            out += [(mx + bow[0] * first, my + bow[1] * first), q]
        P, first, amp = out, False, amp * 0.97
        if d / 2 < least or len(P) > 200:
            return P


def _bolt(g, a, b, wide, twigs=4, rough=0.42, least=0.014):
    """A bolt with branches: [(points, width at its start, at its end)]."""
    P = _line(g, a, b, rough, least)
    out, long = [(P, wide, wide * 0.55)], math.dist(a, b)
    way = math.atan2(b[1] - a[1], b[0] - a[0])
    for _ in range(round(twigs * getattr(g, "twigs", 1.0))):
        i = g.randrange(max(1, len(P) // 8), max(2, len(P) * 4 // 5))
        n, t = long * g.uniform(0.12, 0.34), way + g.choice([-1, 1]) * g.uniform(0.35, 0.95)
        e = P[i][0] + n * math.cos(t), P[i][1] + n * math.sin(t)
        Q = _line(g, P[i], e, rough, least)
        out.append((Q, wide * 0.5, wide * 0.10))
        if g.random() < 0.5 and len(Q) > 6:
            j = len(Q) // 2
            t += g.choice([-1, 1]) * g.uniform(0.3, 0.8)
            out.append((_line(g, Q[j], (Q[j][0] + n * 0.45 * math.cos(t), Q[j][1] + n * 0.45 * math.sin(t)), rough, least), wide * 0.3, wide * 0.08))
    return out


def _sparks(g, p, wide, n=5):
    return [(_line(g, p, (p[0] + d * math.cos(t), p[1] + d * math.sin(t)), 0.4, 0.008), wide * 0.45, wide * 0.08) for t, d in ((g.uniform(0, TAU), g.uniform(0.03, 0.08)) for _ in range(n))]


def _slots(kind, many, still, balls=0):
    """[(what, how many side by side, seconds of a round, seconds it is there)]"""
    k = {"few": 0, "some": 1, "many": 2}[many]
    strike, arcs, burst = ("strike", (1, 1, 2)[k] if not still else (1, 2, 3)[k], 1.9 - 0.3 * k, 0.42), ("arc", (3, 6, 11)[k], 0.62, 0.44), ("burst", (2, 4, 7)[k], 0.9, 0.36)
    if kind in ("balls", "links", "web") and balls > (kind == "links"):
        some = min(balls, (3, 5, 9)[k]) if still else min(max(2, balls), (2, 4, 7)[k])
        to, link = ("ball", some, 0.95, 0.72), ("link", some, 0.95, 0.72)
        return {"balls": [to, ("arc", (0, 1, 2)[k], 0.8, 0.4)], "links": [link], "web": [to, link]}[kind]
    if kind == "laser" and balls:
        n = min(balls, (2, 4, 8)[k])
        return [("laser", n, 3.1, 2.55), ("arc", (0, 1, 2)[k], 0.8, 0.4)]
    kind = {"balls": "storm", "links": "arcs", "web": "storm", "laser": "burst"}.get(kind, kind)      # a logo without any balls
    return {"storm": [strike, (*arcs[:1], ((2, 4, 8) if not still else (1, 2, 4))[k], *arcs[2:])], "strike": [strike, ("arc", (0, 1, 2)[k], 0.8, 0.4)], "arcs": [arcs], "burst": [burst, ("arc", (1, 2, 4)[k], 0.7, 0.4)]}[kind]


def bolts(L, spec, seed, t, secs):
    """All that is there at a moment (t: 0..1 of the loop, None for a picture): [(points, width at the start, at the end, how bright, which bolt it belongs to)]."""
    kind, _col, many, _look = _chosen(spec, seed)
    dial = _dials(spec)

    def dice(text):
        g = random.Random(text)
        g.jag, g.twigs = dial["jag"], dial["twigs"]
        return g
    out = []
    for what, n, every, lasts in _slots(kind, many, t is None, len(L.balls)):
        fast = dial["speed"] if what == "arc" else min(1.0, dial["speed"])    # (only the small arcs get quicker, never what lights up much: see above)
        every, lasts = every / fast, lasts / (fast if what != "strike" else 1.0)
        for i in range(n):
            if t is None:
                turn, f, step = 0, 0.0, 0
            else:
                rounds = max(1, round(secs / every))
                u = t * rounds + (i / n if what != "strike" else i * 0.5)
                turn, into = int(u) % rounds, (u % 1.0) * secs / rounds
                if into >= lasts:
                    continue
                f, step = into / lasts, int(into * 16)                        # a new way 16 times a second
            g0 = random.Random(f"{seed}{what}{i}{turn}")                      # where it goes, for as long as it lasts
            if t is not None and what not in ("strike", "ball", "link", "laser") and g0.random() < 0.22:
                continue
            g = dice(f"{seed}{what}{i}{turn}{step}")
            first = len(out)
            if what == "strike":                                              # it comes, dies down, comes again, fades
                bright = 1.0 if t is None else float(np.interp(f, (0, 0.12, 0.34, 0.42, 0.62, 1.0), (1.0, 0.85, 0.28, 0.8, 0.45, 0.0)))
                g = dice(f"{seed}{what}{i}{turn}{0 if f < 0.38 else 1}")
                u = (i + g0.uniform(0.15, 0.85)) / n if t is None else g0.uniform(0.06, 0.94)
                b = L.top(u)
                a = (b[0] + g0.uniform(-0.45, 0.45), -0.03)
                out += [(*q, bright) for q in _bolt(g, a, b, 0.0095, g0.choice([4, 5, 6, 7])) + _sparks(g, b, 0.0085, 6)]
                for _ in range(1 if t is None else 2):                        # it runs on along the letters
                    c = L.near(min(1, max(0, u + g0.uniform(-0.2, 0.2))), g0.uniform(0, 0.6))
                    out.append((_line(g, b, c, 0.45), 0.0055, 0.002, bright * 0.9))
            elif what in ("ball", "link"):                                    # as in a plasma globe: it holds on, and wanders a little
                bright = 1.0 if t is None else min(1.0, 5 * f, 2.6 * (1 - f)) * (0.8 + 0.2 * g.random())
                P = sorted(L.balls, key=lambda q: random.Random(f"{seed}{turn}.{q[3]}").random())      # (each time others, and the same ones for as long as it lasts)
                if i >= len(P):
                    continue
                A, hit = P[i], True
                sees = L.sight(A[3], A[2], 9.0 if what == "laser" else 0.8) if A[3] in L.eyes and what != "link" else None
                if A[3] in L.eyes and what != "link" and not sees:            # it looks at you: nothing
                    continue
                if what == "ball":                                            # to the letters: a place on this side of them
                    b, z = sees[1] if sees else None, 0.0
                if what == "ball" and not sees:
                    near = L.P[np.argsort(((L.P - A[:2]) ** 2).sum(1))[:max(1, len(L.P) // 5)]]
                    b = tuple(near[int(g0.random() * (len(near) - 1))])
                    z = 0.0
                elif what == "link":
                    others = sorted((q for q in P if q is not A and math.dist(q[:2], A[:2]) > A[2] + q[2] + 0.015), key=lambda q: math.dist(q[:2], A[:2]))[:3]
                    if not others:
                        continue
                    b = g0.choice(others)
                    b, z = b[:2], b[2]
                d = math.dist(A[:2], b)
                if d < A[2] + z + 0.015 or d > 1.1:
                    continue
                ux, uy = (b[0] - A[0]) / d, (b[1] - A[1]) / d
                k0, k1 = 0.94 * A[2], 0.94 * z      # out of the pupil, or off the skin of a ball
                a, b = (A[0] + ux * k0, A[1] + uy * k0) if not sees else sees[0], (b[0] - ux * k1, b[1] - uy * k1)
                bow = g0.uniform(-0.10, 0.10) * d
                way = _line(g, a, b, 0.34, 0.013, (-uy * bow, ux * bow))
                out.append((way, 0.0078, 0.0050, bright))
                out.append((_line(g, a, b, 0.55, 0.013, (uy * bow * 0.7, -ux * bow * 0.7)), 0.0034, 0.0022, bright * 0.8))
                out += [(*q, bright) for q in _sparks(g, b, 0.0065, 5) + _sparks(g, a, 0.0055, 4)]
            elif what == "laser":                                             # a straight beam that cuts along the letters
                bright = 1.0 if t is None else min(1.0, 9 * f, 9 * (1 - f)) * (0.86 + 0.14 * g.random())
                P = sorted(L.balls, key=lambda q: random.Random(f"{seed}{turn}.{q[3]}").random())      # (each time others, and the same ones for as long as it lasts)
                if i >= len(P):
                    continue
                A, hit = P[i], True
                sees = L.sight(A[3], A[2], 9.0 if what == "laser" else 0.8) if A[3] in L.eyes and what != "link" else None
                if A[3] in L.eyes and what != "link" and not sees:            # it looks at you: nothing
                    continue
                u0 = min(1.0, max(0.0, (A[0] - L.box[0]) / max(1e-6, L.box[2] - L.box[0])))
                u1 = min(1.0, max(0.0, u0 + g0.choice([-1, 1]) * g0.uniform(0.20, 0.45)))
                low = A[1] > (L.box[1] + L.box[3]) / 2
                go = 0.35 if t is None else f * f * (3 - 2 * f)
                b = L.near(u0 + (u1 - u0) * go, 1.0 - g0.uniform(0, 0.25) if low else g0.uniform(0, 0.25))
                if sees:
                    b, hit = sees[1:]
                d = math.dist(A[:2], b)
                if d < A[2] + 0.01:
                    continue
                k0 = 0.94 * A[2]
                a = sees[0] if sees else (A[0] + (b[0] - A[0]) / d * k0, A[1] + (b[1] - A[1]) / d * k0)
                N = 24
                out.append(([(a[0] + (b[0] - a[0]) * j / N, a[1] + (b[1] - a[1]) * j / N) for j in range(N + 1)], *((min(0.0120, 0.36 * A[2]),) * 2 if sees else (0.0120, 0.0105)), bright))
                if sees:                                                      # its pupil glows
                    out.append(([(a[0] + 0.09 * A[2] * math.cos(TAU * j / 12), a[1] + 0.09 * A[2] * math.sin(TAU * j / 12)) for j in range(14)], 0.20 * A[2], 0.20 * A[2], bright))
                out += [(*q, bright) for q in _sparks(g, b, 0.0080, 9) if hit]
            elif what == "arc":
                bright = 1.0 if t is None else min(1.0, 4 * f, 2.2 * (1 - f)) * (0.75 + 0.25 * g.random())
                u, v = g0.random(), g0.choice([g0.uniform(0, 0.25), g0.uniform(0.75, 1), g0.random()])
                a, b = L.near(u, v), L.near(min(1, max(0, u + g0.choice([-1, 1]) * g0.uniform(0.07, 0.24))), min(1, max(0, v + g0.uniform(-0.3, 0.3))))
                if math.dist(a, b) < 0.02:
                    continue
                up = (-1 if v < 0.5 else 1) * g0.uniform(0.0, 0.07)
                out.append((_line(g, a, b, 0.42, 0.010, (0, up)), 0.0050, 0.0036, bright))
                out += [(*q, bright) for p in (a, b) for q in _sparks(g, p, 0.0045, 2)]
                if g0.random() < 0.5:
                    out.append((_line(g, a, b, 0.6, 0.010, (0, up * 1.6)), 0.0026, 0.0018, bright * 0.8))
            else:
                bright = 1.0 if t is None else min(1.0, 6 * f, 1.8 * (1 - f)) * (0.75 + 0.25 * g.random())
                low = g0.random() < 0.5
                a = L.top(g0.uniform(0.02, 0.98), low)
                x = (a[0] - L.w / 2) / (L.w / 2)
                th = math.atan2(0.9 if low else -0.9, 1.5 * x + g0.uniform(-0.3, 0.3))
                d = g0.uniform(0.18, 0.40)
                out += [(*q, bright) for q in _bolt(g, a, (a[0] + d * math.cos(th), a[1] + d * math.sin(th)), 0.0070, g0.choice([2, 3, 4])) + _sparks(g, a, 0.006, 3)]
            out[first:] = [(*q, f"{what}{i}.{turn}") for q in out[first:]]
    z = dial["size"]
    return out if z == 1 else [(P, a * z, b * z, *q) for P, a, b, *q in out]


def _rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def _field(B, rows, w, thin=1.0):
    """The bolts on a small picture, rows high and w heights wide: (the bolts, the light near them, the light far out), each 0..1."""
    k = 3
    cols = round(rows * w)
    I = Image.new("L", (cols * k, rows * k))
    D = ImageDraw.Draw(I)
    for P, w0, w1, bright, _i in sorted(B, key=lambda q: q[3]):
        m = max(1, len(P) // 5)
        for i in range(0, len(P) - 1, m):
            D.line([(x * rows * k, y * rows * k) for x, y in P[i:i + m + 1]], fill=int(255 * bright), width=max(2, round((w0 + (w1 - w0) * i / len(P)) * rows * k * thin)))
    I = I.resize((cols, rows), Image.BOX)
    blur = lambda q: np.asarray(I.filter(ImageFilter.GaussianBlur(q * rows)), np.float32) / 255
    return np.asarray(I, np.float32) / 255, np.minimum(1, 2.2 * blur(0.011)), np.minimum(1, 3.0 * blur(0.042))


def _bayer():
    M = np.zeros((1, 1))
    for _ in range(3):
        M = np.block([[4 * M, 4 * M + 2], [4 * M + 3, 4 * M + 1]])
    return ((M + 0.5) / 64).astype(np.float32)


BAYER = _bayer()


def _cells(L, B, look, cols, a):
    """Lightning made of pixels: (the colour of every cell, where there are any). The cells stay where they are on the page."""
    far, near, hot = (_rgb(c) for c in cols)
    if look == "jpeg":                                                        # the picture round the bolts, saved far too small
        rows, wide = 144, round(144 * L.w / 8) * 8
        core, close, glow = (np.asarray(Image.fromarray(q).resize((wide, rows))) for q in _field(B, rows, L.w, 1.3))
        q = np.asarray(Image.fromarray(a).resize((wide, rows), Image.BOX, reducing_gap=2.0)).astype(np.float32)
        for m, c in ((glow * 0.5, far), (close * 0.75, far if L.light else near), (np.minimum(1, core * 1.5), hot)):
            q += (c - q) * m[..., None]
        import io
        f = io.BytesIO()
        Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).save(f, "JPEG", subsampling=0, qtables=[[min(255, 36 + 17 * (i // 8 + i % 8)) for i in range(64)], [min(255, 26 + 22 * (i // 8 + i % 8)) for i in range(64)]])   # rough, but the colour stays
        on = glow.reshape(rows // 8, 8, wide // 8, 8).max((1, 3)) > 0.24
        return np.asarray(Image.open(f).convert("RGB")), np.repeat(np.repeat(on, 8, 0), 8, 1)
    rows = 90 if look == "pixel" else 216
    core, close, glow = _field(B, rows, L.w, 0.8 if look == "pixel" else 1.25)
    h, w = core.shape
    b = np.tile(BAYER, (h // 8 + 1, w // 8 + 1))[:h, :w] if look == "dither" else 0.5
    C = np.zeros((h, w, 3), np.float32)
    on = glow * 0.85 > b + 0.06 if look == "dither" else close > 0.42
    C[on] = near if L.light else far
    for m, c in ((close * 0.95 > b if look == "dither" else core > 0.12, far if L.light else near), (core > 0.36, hot)):
        C[m], on = c, on | m
    return C.astype(np.uint8), on


def _marks(L, B, look, cols):
    """Lightning printed as dots or engraved as lines: [(colour, [polygons])], in heights of the page."""
    far, near, hot = cols
    core, close, glow = _field(B, 240, L.w)
    v = np.maximum(np.maximum(glow - 0.15, 0) * 0.42, close ** 1.3 * 0.95)
    at = lambda x, y: float(v[min(239, max(0, int(y * 240))), min(v.shape[1] - 1, max(0, int(x * 240)))])
    out = []
    if look == "dots":
        d = 1 / 74
        ring = [(math.cos(i * TAU / 14), math.sin(i * TAU / 14)) for i in range(14)]
        for j in range(int(1 / d * 2) + 2):
            for i in range(int(L.w / d) + 2):
                x, y = (i + 0.5 * (j % 2)) * d, j * d / 2
                q = at(x, y)
                if q > 0.10:
                    m = d * 0.56 * math.sqrt(q)
                    out.append([(x + m * c, y + m * z) for c, z in ring])
    else:
        d, n = 1 / 96, round(L.w * 240)
        for j in range(97):
            y, run = (j + 0.5) * d, []
            for i in range(n + 1):
                q = at(i / 240, y)
                if q > 0.07 and i < n:
                    run.append((i / 240, d * 0.46 * min(1, q)))
                    continue
                if len(run) > 2:
                    out.append([(x, y - m) for x, m in run] + [(x, y + m) for x, m in run[::-1]])
                run = []
    return [(far, out)]


def _torn(B, seed, dx, much):
    """The bolts, moved aside, with some strips of the page pulled further than others."""
    def pull(y):
        g = random.Random(f"{seed}{int(y * 26)}")
        return dx + (g.uniform(-1, 1) * much if g.random() < 0.45 else 0)
    return [([(x + pull(y), y) for x, y in P], *q) for P, *q in B]


def _passes(L, B, look, cols, seed):
    """Lightning in flat colours: [(colour, the bolts, how much wider, wider by)]."""
    far, near, hot = cols
    if look == "ink":
        return [("#0A0A12", B, 2.1, 0.012), (far if L.light else near, B, 1.7, 0.0035), ("#FFFFFF", B, 0.75, 0.0)]
    n = B[0][4] if B else ""
    one, two = ("#FF1E50", "#00B4E6") if L.light else ("#FF2050", "#10E8FF")
    return [(one, _torn(B, f"{seed}{n}", -0.013, 0.030), 1.35, 0.001), (two, _torn(B, f"{seed}{n}", 0.013, 0.030), 1.35, 0.001), (far if L.light else hot, _torn(B, f"{seed}{n}", 0.0, 0.030), 1.0, 0.0)]


def _groups(B, look, seed):
    """[(look, its bolts)]: all in one look, or every bolt in another."""
    if look != "mix":
        return [(look, B)]
    out = {}
    for q in B:
        k = random.Random(f"{seed}{q[4]}look").choice([k for k in LOOKS if k not in ("auto", "mix")])
        out.setdefault(k, []).append(q)
    return sorted(out.items(), key=lambda q: list(LOOKS).index(q[0]) if q[0] != "jpeg" else -1)


def runs(C, on, wide):
    """Cells of one colour as rectangles: {colour: [polygons in heights of the page]}. C: their colours, on: where there are any, wide: the page's width."""
    code = np.where(on, (C.astype(np.int64) * (65536, 256, 1)).sum(2), -1)
    ch, cw, out = 1 / code.shape[0], wide / code.shape[1], {}
    e = ch * 0.02
    for j, row in enumerate(code):
        cut = [0, *(np.flatnonzero(np.diff(row)) + 1), len(row)]
        for i0, i1 in zip(cut, cut[1:]):
            if row[i0] >= 0:
                out.setdefault("#%06X" % row[i0], []).append([(i0 * cw - e, j * ch - e), (i1 * cw + e, j * ch - e), (i1 * cw + e, (j + 1) * ch + e), (i0 * cw - e, (j + 1) * ch + e)])
    return out


def over_frame(a, spec, seed, t, secs):
    """Lightning on a frame (h x w x 3) of a video."""
    NOW[0] = t or 0.0
    L = Logo(a, not spec.endswith("~0"), spec.endswith("~2"))
    L.glow = _dials(spec)["glow"]
    _kind, col, _many, look = _chosen(spec, seed)
    return lay_frame(a, L, bolts(L, spec, seed, t, secs), look, col, seed, t, secs)


def lay_frame(a, L, B, look, col, seed, t, secs):
    """These bolts on a frame."""
    import cv2 as cv
    h, w = a.shape[:2]
    for look, Q in _groups(B, look, seed) if B else ():
        if look == "glow":
            a = _glow(a, L, Q, LIGHT[col])
        elif look == "mosh":
            from . import mosh
            a = mosh.layer(a, _glow(a, L, Q, LIGHT[col]), seed, t, secs)
        elif look in ("dither", "pixel", "jpeg"):
            C, on = _cells(L, Q, look, LIGHT[col], a)
            y, x = np.arange(h) * C.shape[0] // h, np.arange(w) * C.shape[1] // w
            a = np.where(on[y][:, x][..., None], C[y][:, x], a)
        else:
            a = np.ascontiguousarray(a).copy()
            px = lambda P: np.round(np.array(P) * h * 16).astype(np.int32)
            if look in ("dots", "lines"):
                for c, R in _marks(L, Q, look, LIGHT[col]):
                    c = tuple(int(v) for v in _rgb(c))
                    for r in R:
                        cv.fillPoly(a, [px(r)], c, cv.LINE_AA, 4)
            for c, R, more, add in _passes(L, Q, look, LIGHT[col], seed) if look in ("ink", "glitch") else [(LIGHT[col][0 if L.light else 2], Q, 0.9, 0.0)]:
                c = tuple(int(v) for v in _rgb(c))
                for P, w0, w1, bright, _i in R:                               # it gets thinner instead of darker
                    m, thin = max(1, len(P) // 5), bright ** 0.7
                    for i in range(0, len(P) - 1, m):
                        wide = ((w0 + (w1 - w0) * i / len(P)) * more + add) * h * thin
                        if wide > 0.4:
                            cv.polylines(a, [px(P[i:i + m + 1])], False, c, max(1, round(wide)), cv.LINE_AA, 4)
    return a


def _glow(a, L, B, cols):
    """Lightning as light."""
    import cv2 as cv
    h, w = a.shape[:2]
    far, near, hot = (_rgb(c) for c in cols)

    def draw(k, more=1.0, add=0.0):
        """The bolts k times as large as the page is high: how bright, 0..1."""
        M = np.zeros((math.ceil(k), math.ceil(k * w / h)), np.uint8)
        for P, w0, w1, bright, _i in sorted(B, key=lambda q: q[3]):
            Q, m = np.round(np.array(P) * k * 16).astype(np.int32), max(1, len(P) // 5)
            for i in range(0, len(Q) - 1, m):                                 # thinner towards its end
                wide = (w0 + (w1 - w0) * i / len(Q)) * k * more + add
                cv.polylines(M, [Q[i:i + m + 1]], False, int(255 * bright * min(1.0, wide)), max(1, round(wide)), cv.LINE_AA, 4)
        return M
    fit = lambda A: cv.resize(A, (w, h), interpolation=cv.INTER_LINEAR)
    s = 270                                                                   # light is soft: a small picture will do
    G = draw(s, 1.3, 0.6).astype(np.float32) / 255
    wide_ = np.minimum(1.0, 2.6 * cv.GaussianBlur(G, (0, 0), 0.055 * s))
    close = np.minimum(1.0, 1.9 * cv.GaussianBlur(G, (0, 0), 0.012 * s))
    core, rim = draw(h).astype(np.float32) / 255, draw(h, 2.0, 0.8).astype(np.float32) / 255
    out = a.astype(np.float32)
    lit = lambda k: min(1.0, k * getattr(L, "glow", 1.0))
    if L.light:                                                               # light can't be seen on a white page: colour can
        for m, c, k in ((fit(wide_), near, lit(0.40)), (fit(close), far, lit(0.75)), (rim, far, 1.0), (core, hot, 1.0)):
            out += (c - out) * (m * k)[..., None]
    else:
        for m, c, k in ((fit(wide_), far, lit(0.62)), (fit(close), near, lit(0.80))):
            out = 255 - (255 - out) * (1 - (m * k)[..., None] * c / 255)
        for m, c, k in ((rim, near, 0.9), (core, hot, 1.0)):
            out += (c - out) * (m * k)[..., None]
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def dress(doc, info, spec, seed):
    """Lightning on a finished picture, in shapes."""
    from .export import render
    if info is not None:
        tags = list(info.get("tags", []))
        info["tags"] = tags[:4] + [q for q in ("lightning", "electricity", "electric", "thunder", "storm") if q not in tags] + tags[4:]
    look = getattr(doc, "paint", None)
    if look is not None:                                                      # a quick look at a design that is painted
        doc.paint = lambda w, h: Image.fromarray(over_frame(np.asarray(look(w, h).convert("RGB")), spec, seed, None, 10.0))
        return doc
    W, H = doc.width, doc.height
    side = round(max(W, H) / min(W, H) * 900)
    look_ = np.asarray(render(doc, side).convert("RGB"))
    L = Logo(look_, not spec.endswith("~0"), spec.endswith("~2"))
    L.H, L.glow = H, _dials(spec)["glow"]
    if spec.endswith("~2"):                                                   # the glow goes behind all that is drawn, small lettering too
        L.calm = L.calm and float(np.abs(np.concatenate([look_[:9].reshape(-1, 3), look_[-9:].reshape(-1, 3), look_[:, :9].reshape(-1, 3), look_[:, -9:].reshape(-1, 3)]).astype(int) - L.page).max(1).mean()) < 12
        if L.calm:
            on = Image.fromarray((np.abs(look_.astype(int) - np.asarray(L.page, int)[None, None]).max(2) > 14).astype(np.uint8) * 255)
            L.cover, L.cover_k = np.asarray(on.filter(ImageFilter.MaxFilter(3))).astype(np.float32) / 255, 1 / look_.shape[0]
    elif SEEN.get("solid"):                                                   # whatever isn't page, without the small specks
        from PIL import ImageFilter as f_
        on = Image.fromarray((np.abs(look_.astype(int) - np.asarray(L.page, int)[None, None]).max(2) > 26).astype(np.uint8) * 255).resize(L.M.shape[::-1], Image.BILINEAR)
        L.cover = np.asarray(on.filter(f_.MinFilter(3)).filter(f_.MaxFilter(5))) > 100
    _kind, col, _many, look = _chosen(spec, seed)
    return lay(doc, L, bolts(L, spec, seed, None, 10.0), look, col, seed, look_)


def lay(doc, L, B, look, col, seed, look_, name="Lightning"):
    """These bolts on a picture, in shapes. look_: how the picture looks."""
    import pyclipper as pc

    from .core import Shape
    from .geoart import AND
    from .geoart68 import _page
    from .overprint import SC, _clip, _to_path
    W, H = doc.width, doc.height
    if not B:
        return doc
    far, near, hot = LIGHT[col]
    page = _page(W, H)

    def body(more, add, B):
        """The bolts as one outline, wider by so much."""
        o = pc.PyclipperOffset(3.0, 0.25 * SC)
        R = []
        for P, w0, w1, _b, _i in B:
            m = max(1, len(P) // 5)
            for i in range(0, len(P) - 1, m):
                o.Clear()
                o.AddPath([(int(x * H * SC), int(y * H * SC)) for x, y in P[i:i + m + 1]], pc.JT_MITER if add < 0.004 else pc.JT_ROUND, pc.ET_OPENROUND if add >= 0.004 or i else pc.ET_OPENSQUARE)
                R += o.Execute(((w0 + (w1 - w0) * i / len(P)) * more + add) * H * SC / 2)
        return _clip(R, page, AND)
    called = name
    put = lambda name, G, col: G and doc.add(name.replace("Lightning", called, 1), Shape(_to_path(G), fill=col, evenodd=True))
    ints = lambda R: [[(int(x * H * SC), int(y * H * SC)) for x, y in r] for r in R]
    for look, Q in _groups(B, look, seed):
        if look in ("dither", "pixel", "jpeg"):
            C, on = _cells(L, Q, look, LIGHT[col], look_)
            if look == "jpeg":                                                # not a colour for every cell
                C = np.asarray(Image.fromarray(np.where(on[..., None], C, 0).astype(np.uint8)).quantize(40, Image.MEDIANCUT, dither=Image.NONE).convert("RGB"))
            for c, R in runs(C, on, L.w).items():
                put("Lightning", _clip(ints(R), page, AND), c)
        elif look in ("dots", "lines"):
            for c, R in _marks(L, Q, look, LIGHT[col]):
                put("Lightning", _clip(ints(R), page, AND), c)
            put("Lightning", body(0.9, 0.0, Q), far if L.light else hot)
        elif look in ("ink", "glitch"):
            for c, R, more, add in _passes(L, Q, look, LIGHT[col], seed):
                put("Lightning", body(more, add, R), c)
        else:
            _light(L, Q, LIGHT[col], put, body)
            if look == "mosh":
                from . import press
                press.vector(doc, {"page": "none", "logo": "none", "balls": ["none"] * 64, "grain": 1}, None, [], ("Page effect", "Lightning", "Lightning"), {"mosh": body(1.6, 0.0040, Q)})
    return doc


def _light(L, B, cols, put, body):
    """Glowing bolts in shapes."""
    import pyclipper as pc

    from .core import mix
    from .overprint import SC, _clip
    from .geoart import SUB
    far, near, hot = cols
    H = L.H
    if L.calm:                                                                # steps of light on the page, behind the letters
        from .geoart63 import _loops
        base = "#%02X%02X%02X" % tuple(int(v) for v in L.page)
        k = getattr(L, "cover_k", L.k) * H * SC
        letters = pc.SimplifyPolygons([[(int((x + 0.5) * k), int((y + 0.5) * k)) for x, y in r] for r in _loops(np.pad(getattr(L, "cover", L.M), 0).astype(np.float32), 0.5)], pc.PFT_EVENODD)
        glow = getattr(L, "glow", 1.0)
        for add, much in ((0.075, 0.10), (0.050, 0.20), (0.030, 0.34), (0.016, 0.52)) if glow > 0.02 else ():
            much = much if glow == 1 else min(0.85, much * glow)
            put("Lightning glow", _clip(body(1.0, add, B), letters, SUB), mix(base, far if not L.light else near, much))
    put("Lightning", body(1.6, 0.0040, B), far)
    if not L.light:
        put("Lightning", body(1.3, 0.0016, B), near)
    put("Lightning", body(0.8, 0.0, B), hot)
