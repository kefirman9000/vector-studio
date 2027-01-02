"""Pages with the airbrushed skulls of airskull.py: one of them, a gang of three, and a wall full of them that repeats without a seam. In videos they turn their heads."""
import math
import random

import numpy as np

from . import airskull as A
from .core import Doc, Shape, mix

TAU, F = math.tau, np.float32
NAMES = {"clenched": "Clenched teeth", "scream": "Scream", "sneer": "Sneer", "laugh": "Evil laugh", "stare": "Crazy stare", "cracked": "Teeth missing", "devil": "Devil horns", "vampire": "Vampire", "third": "Third eye", "tongue": "Tongue out", "spikes": "Spikes", "hollow": "Glowing sockets", "glare": "Lean, side glare", "grin": "Lean grin", "howl": "Howl", "bug": "Bug eyes", "side": "From the side, mouth open", "under": "Glare from below the brow", "brute": "Brute with tusks", "ghoul": "Long ghoul", "ram": "Ram horns", "sharp": "Pointed teeth", "bare": "Bare skull, empty eyes", "cackle": "Cackle"}
SAID = {"clenched": "Angry Skull", "scream": "Screaming Skull", "sneer": "Sneering Skull", "laugh": "Laughing Evil Skull", "stare": "Crazy Staring Skull", "cracked": "Skull With Missing Teeth", "devil": "Devil Skull With Horns", "vampire": "Vampire Skull With Fangs", "third": "Three Eyed Skull", "tongue": "Skull With Tongue Out", "spikes": "Punk Skull With Spikes", "hollow": "Skull With Glowing Eyes", "glare": "Glaring Skull", "grin": "Grinning Skull", "howl": "Howling Skull", "bug": "Bug Eyed Skull", "side": "Side View Skull", "under": "Menacing Skull", "brute": "Brute Skull With Tusks", "ghoul": "Ghoul Skull", "ram": "Skull With Ram Horns", "sharp": "Skull With Pointed Teeth", "bare": "Bare Human Skull", "cackle": "Cackling Skull"}
FACES = {"auto": "Random", **NAMES}
HUES = {"auto": "Random", **{k: k.capitalize() for k in A.BONE}}
BACKS = {"auto": "Random", "smoke": "Smoke", "strokes": "Brush strokes", "rays": "Rays", "glow": "A glow", "black": "Plain black"}
RIMS = {"auto": "Random", "none": "None", "blue": "Blue", "purple": "Purple", "pink": "Pink", "red": "Red", "green": "Green", "gold": "Gold"}
RIM = {"blue": "#1E90FF", "purple": "#A030FF", "pink": "#FF2EA0", "red": "#FF2A1A", "green": "#3CFF3C", "gold": "#FFB020"}
HUE_SAID = {"toxic": "Toxic Green", "bone": "Bone", "fire": "Fiery Orange", "chrome": "Chrome", "gold": "Golden"}
PAIR = {"toxic": ["blue", "purple"], "green": ["purple", "blue"], "purple": ["blue", "pink", "green"], "red": ["blue", "gold"], "blue": ["pink", "purple", "red"], "bone": ["red", "blue", "green", "purple"], "pink": ["blue", "gold"], "fire": ["blue", "purple"], "chrome": ["red", "blue", "purple", "pink"], "gold": ["red", "purple", "blue"]}
EYES = {"toxic": ["#62BCE8", "#E02A1A"], "green": ["#62BCE8", "#62BCE8", "#F0D020"], "fire": ["#F0C020", "#62BCE8"], "red": ["#F0D020", "#62BCE8"], "bone": ["#62BCE8", "#E02A1A", "#4CD04C"], "blue": ["#F0D020", "#62E8D8"], "purple": ["#62E87A", "#62BCE8"], "pink": ["#62BCE8"], "chrome": ["#E02A1A", "#62BCE8"], "gold": ["#3CC0A0", "#E02A1A"]}


def _open(W, H, hue):
    doc = Doc(W, H, A.BONE[hue][0])
    for n in ("Smoke", "Skulls"):
        doc.layer(n)
    doc.gems, doc.stars, doc.lit, doc.fronts, doc.body, doc.skulls = [], [], [], [], [], []
    return doc


def _view(who, yaw=0.0, n=270):
    a, yw, pitch, _t = A.CAST[who]
    return A.seen(A.Skull(**a), yw + yaw, pitch, n)


def outline(who, yaw, turn, n=300):
    """Points all over one skull (r = 1, about its middle), as it lies on the page."""
    V = _view(who, yaw)
    R = V["grid"]
    j, i = np.nonzero(V["mask"])
    k = max(1, len(j) // (n * 40))
    u, v = (R.x0 + i * R.s)[::k], (R.y0 + j * R.s)[::k]
    t = turn + A.CAST[who][3]
    return u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)


def _put(doc, who, x, y, r, hue, yaw=0.0, turn=0.0, n=270, **how):
    a, yw, pitch, t = A.CAST[who]
    doc.skulls.append((who, yw + yaw, pitch, x, y, r, t + turn, hue, {k: v for k, v in how.items() if k != "levels"}))
    A.draw(doc, _view(who, yaw, n), x, y, r, t + turn, hue, **how)


def fitted(items, W, H, room=0.10):
    """[(who, x, y, r, yaw, turn)] as one group: as big as the page lets it, the same air left and right and above and below."""
    P = [(x + r * u, y + r * v) for who, x, y, r, yaw, turn in items for u, v in (outline(who, yaw, turn),)]
    x0, x1, y0, y1 = min(p[0].min() for p in P), max(p[0].max() for p in P), min(p[1].min() for p in P), max(p[1].max() for p in P)
    m = room * min(W, H)
    k = min((W - 2 * m) / (x1 - x0), (H - 2 * m) / (y1 - y0))
    return [(who, W / 2 + k * (x - (x0 + x1) / 2), H / 2 + k * (y - (y0 + y1) / 2), k * r, yaw, turn) for who, x, y, r, yaw, turn in items]


def beside(a, b, way, gap):
    """b slid toward a along way until there is just gap between the two."""
    thin = lambda it: np.stack([it[1] + it[3] * outline(it[0], it[4], it[5])[0], it[2] + it[3] * outline(it[0], it[4], it[5])[1]], 1)[::5]
    A, Q = thin(a).astype(F), thin(b).astype(F)

    def near(P):
        return math.sqrt(min(float(((p[:, None] - A[None]) ** 2).sum(2).min()) for p in np.array_split(P.astype(F), 8)))
    lo, hi = 0.0, 4.0
    for _ in range(18):
        q = (lo + hi) / 2
        if near(Q + np.array(way, F) * F(q)) < gap:
            lo = q
        else:
            hi = q
    return (b[0], b[1] + way[0] * hi, b[2] + way[1] * hi, *b[3:])


def _away(M):
    """How far every point is from the nearest one of the mask, on a page that goes on at its other side."""
    h, w = M.shape
    at = np.arange(3 * w)
    T = np.tile(M, (1, 3))
    left = np.maximum.accumulate(np.where(T, at, -10 ** 6), axis=1)
    right = np.minimum.accumulate(np.where(T, at, 10 ** 6)[:, ::-1], axis=1)[:, ::-1]
    row = np.minimum(at - left, right - at)[:, w:2 * w].astype(float) ** 2
    best = row.copy()
    for d in range(1, h // 2 + 1):
        np.minimum(best, np.minimum(np.roll(row, d, 0), np.roll(row, -d, 0)) + d * d, out=best)
    return np.sqrt(best)


def spread(items, W, H, g, gap, sizes, more, grow=230):
    """A page that repeats: each skull is moved to where the air round it is even, then smaller ones are laid in what holes are left."""
    s = max(W, H) / grow
    nx, ny = max(8, round(W / s)), max(8, round(H / s))
    def mask(it):
        M = np.zeros((ny, nx), bool)
        u, v = outline(it[0], it[4], it[5])
        M[np.floor((it[2] + it[3] * v) / H * ny).astype(int) % ny, np.floor((it[1] + it[3] * u) / W * nx).astype(int) % nx] = True
        return M
    def air(M):
        return _away(M) * s if M.any() else np.full(M.shape, 9e9)
    for again in range(9):
        Ms, low = [mask(it) for it in items], 9e9
        for turn in range(3):
            low = 9e9
            for i in range(len(items)):
                D = air(np.any([m for j, m in enumerate(Ms) if j != i], axis=0))
                it, best = items[i], None
                for dx, dy in [(0, 0)] + [(q * math.cos(a) * it[3], q * math.sin(a) * it[3]) for q in (0.05, 0.13, 0.24) for a in np.arange(8) * TAU / 8]:
                    o = (it[0], it[1] + dx, it[2] + dy, *it[3:])
                    M = mask(o)
                    E = D[M & ~(np.roll(M, 1, 0) & np.roll(M, -1, 0) & np.roll(M, 1, 1) & np.roll(M, -1, 1))]
                    score = E.min() + 0.35 * np.percentile(E, 10)
                    if best is None or score > best[0] + 1e-6:
                        best = (score, o, M, E.min())
                items[i], Ms[i] = best[1], best[2]
                low = min(low, best[3])
        if low >= 0.8 * gap:
            break
        items = [(*it[:3], 0.95 * it[3], *it[4:]) for it in items]            # no room for that: all of them smaller
    D = air(np.any(Ms, axis=0))
    for r in sizes:
        fail = 0
        while fail < 14:
            who, yaw, turn = more(r)
            u, v = outline(who, yaw, turn)
            k = max(1, len(u) // 500)
            u, v = u[::k] * r, v[::k] * r
            ok = np.argwhere(D > gap + 0.5 * r)
            if not len(ok):
                break
            C = ok[[g.randrange(len(ok)) for _ in range(60)]]
            best = (gap, None)
            for cy, cx in C:
                x, y = (cx + 0.5) * W / nx, (cy + 0.5) * H / ny
                d = D[np.floor((y + v) / H * ny).astype(int) % ny, np.floor((x + u) / W * nx).astype(int) % nx].min()
                if d > best[0]:
                    best = (d, (who, x, y, r, yaw, turn))
            if best[1] is None:
                fail += 1
                continue
            items.append(best[1])
            D = np.minimum(D, air(mask(best[1])))
    return [(a, x % W, y % H, *q) for a, x, y, *q in items]


def _back(doc, rng, kind, hue, x, y, r, rim):
    from .airbrush import Spray
    W, H, C = doc.width, doc.height, A.BONE[hue]
    g = random.Random(rng.getrandbits(32))
    if kind == "smoke":
        A.smoke(doc, g, hue, x, y, r, RIM.get(rim) if g.random() < 0.6 else None)
        return
    if kind == "black":
        return
    A.smoke(doc, g, hue, x, y, r, RIM.get(rim), 0.0)
    c = RIM.get(rim, C[3])
    if kind in ("glow", "rays"):                                              # laid on softly, like the smoke
        from . import bling as B
        from .neon90 import field
        doc.layers = [(n, [] if n == "Smoke" else q) for n, q in doc.layers]
        s = max(W, H) / (200 if kind == "glow" else 420)
        Y, X = np.mgrid[0:int(H / s) + 4, 0:int(W / s) + 4].astype(F)
        px, py = (X - 1.5) * s - x, (Y - 1.5) * s - y
        D = np.hypot(px, py) / r
        T = np.clip(1.12 - D / 2.5, 0, 1) ** 1.7 if kind == "glow" else (0.10 + 0.90 * np.clip(0.5 + 2.6 * np.sin(13 * np.arctan2(py, px) + 0.4) * np.clip(D, 0.2, 1), 0, 1)) * np.clip(1.20 - D / 3.0, 0, 1) ** 1.3
        field(doc, np.clip(0.9 * T, 0, 0.99), B._soft(A.ramp([C[0], mix(C[0], c, 0.16), mix(C[0], c, 0.36), mix(C[0], c, 0.60), mix(C[0], c, 0.85)], 46), 1.0, 130), s, "Smoke")
        S = Spray(doc, g.getrandbits(30))
        S.edge = True
        S.put(0.07 * np.clip(1 - np.hypot(S.X - x, S.Y - y) / (2.4 * r), 0, 1), c, "Smoke", 0.0008)
    else:
        S = Spray(doc, g.getrandbits(30))
        S.edge = True
        _strokes(S, g, W, H, [mix(C[1], C[2], 0.6), C[2]], x, y, r)


def _strokes(S, g, W, H, cols, x0, y0, r):
    """Strokes of the gun in rings round the middle, evenly apart, each ring set between the strokes of the last."""
    q, k = 1.42 * r, 0
    while q < 0.75 * math.hypot(W, H):
        n = max(8, round(TAU * q / (0.62 * r)))
        for i in range(n):
            t = TAU * (i + 0.5 * (k % 2) + g.uniform(-0.10, 0.10)) / n
            x, y, a, L, w = x0 + q * math.cos(t), y0 + q * math.sin(t), t + g.uniform(-0.25, 0.25), 0.19 * r, 0.030 * r
            if not (-L < x < W + L and -L < y < H + L):
                continue
            u = (S.X - x) * math.cos(a) + (S.Y - y) * math.sin(a)
            v = (S.Y - y) * math.cos(a) - (S.X - x) * math.sin(a) + 0.10 * u * u / L
            S.put(0.95 * np.clip(1.25 - (u / L) ** 2 - (v / w) ** 2, 0, 1), cols[(i + k) % len(cols)], "Smoke", 0.0011)
        q += 0.46 * r
        k += 1


def _done(doc, W, H, style, name, title, shorts, desc, tags, hue):
    from . import bling as B
    for n in [n for n, q in doc.layers if not q]:
        doc.layers = [e for e in doc.layers if e[0] != n]
    B._reach(doc, W, H)
    B.thin.drawing(doc)
    return doc, B._out(style, name, title, shorts, desc, ["skull", "airbrush", "airbrushed", *tags, "evil", "horror", "scary", "halloween", "gothic", "heavy metal", "tattoo", "biker", "dark", "death", hue], [A.BONE[hue][4], A.BONE[hue][2], A.BONE[hue][5]], doc.background)


def _choose(rng):
    from . import bling as B
    hue = B._pick("sk_hue", rng.choice(["green"] * 4 + ["toxic"] * 2 + ["bone"] * 2 + ["purple", "purple", "blue", "blue", "red", "fire", "fire", "pink", "chrome", "gold"]))
    hue = hue if hue in A.BONE else "green"
    rim = B._pick("sk_rim", rng.choice(["none", "none", *PAIR[hue]]))
    return hue, rim, B._pick("sk_back", rng.choice(["smoke"] * 5 + ["strokes"] * 2 + ["rays", "glow", "glow"])), rng.choice(EYES[hue])


def _one(rng, W, H, style):
    from . import bling as B
    hue, rim, back, iris = _choose(rng)
    who = B._pick("sk_face", rng.choice(list(NAMES)))
    who = who if who in NAMES else "clenched"
    doc = _open(W, H, hue)
    _w, x, y, r, yaw, turn = fitted([(who, 0, 0, 1, 0, 0)], W, H, 0.10 + 0.05 * (1 - min(1.3, B.size())))[0]
    _back(doc, rng, back, hue, W / 2, H / 2, 0.42 * min(H, 1.28 * W), rim)
    _put(doc, who, x, y, r, hue, iris=iris, rim=RIM.get(rim), fire=rng.choice(["#FF3A10", "#FF3A10", "#30E8FF", "#FFD020"]))
    h = HUE_SAID.get(hue, hue.title())
    name = f"{h} {SAID[who]}"
    return _done(doc, W, H, style, name, f"{name}, Airbrushed Evil Horror Illustration, Dark Heavy Metal T-Shirt Art", [name, f"Airbrushed {SAID[who]}", f"Evil {h} Skull Art"], f"{name}, sculpted and airbrushed.", ["illustration", "t shirt design", "portrait", *SAID[who].lower().split()[:2]], hue)


def _gang(rng, W, H, style):
    from . import bling as B
    hue, rim, back, iris = _choose(rng)
    doc = _open(W, H, hue)
    K = rng.sample([k for k in NAMES if k not in ("devil", "ram", "spikes", "side")], 3)
    mixed = rng.random() < 0.3
    hues = [hue, *rng.sample([q for q in A.BONE if q != hue], 2)] if mixed else [hue] * 3
    _back(doc, rng, back, hue, W / 2, H / 2, 0.42 * min(W, H), rim)
    mid = (K[0], 0.0, 0.0, 1.0, -0.75 * A.CAST[K[0]][1], -A.CAST[K[0]][3])
    side = lambda who, k: (who, 0.0, 0.0, 0.84, 0.32 * k - 0.75 * A.CAST[who][1], -0.10 * k - A.CAST[who][3])
    if W > 1.15 * H:                                                          # side by side, the same gap on both sides
        L = [beside(mid, side(K[1], 1), (-1, 0.05), 0.09), beside(mid, side(K[2], -1), (1, 0.05), 0.09), mid]
    elif H > 1.45 * W:                                                        # one below the other, to and fro
        a = (K[1], -0.30, 0.0, 0.9, 0.30 - 0.75 * A.CAST[K[1]][1], -0.08 - A.CAST[K[1]][3])
        b = beside(a, (K[0], 0.34, 0.0, 1.0, -0.28 - 0.75 * A.CAST[K[0]][1], 0.06 - A.CAST[K[0]][3]), (0, 1), 0.10)
        L = [a, beside(b, (K[2], -0.30, b[2], 0.9, 0.30 - 0.75 * A.CAST[K[2]][1], -0.08 - A.CAST[K[2]][3]), (0, 1), 0.10), b]
    else:                                                                     # two above, one below
        a = side(K[1], 1)
        b = beside(a, side(K[2], -1), (1, 0), 0.09)
        two = [(a[0], a[1] - b[1] / 2, *a[2:]), (b[0], b[1] / 2, *b[2:])]
        ends = [beside(t, mid, (0, 1), 0.09)[2] for t in two]
        L = [*two, (mid[0], 0.0, max(ends), *mid[3:])]
    for (who, x, y, r, yaw, turn), h in zip(fitted(L, W, H, 0.09), hues[1:] + hues[:1]):
        _put(doc, who, x, y, r, h, yaw, turn, iris=iris, rim=RIM.get(rim), levels=80)
    h = HUE_SAID.get(hue, hue.title())
    name = f"Three Evil {h if not mixed else 'Colorful'} Skulls"
    return _done(doc, W, H, style, name, f"{name}, Airbrushed Horror Illustration, {SAID[K[0]]}, Dark Heavy Metal Art", [name, "Airbrushed Evil Skulls", "Skull Gang Art"], f"Three mean skulls, sculpted and airbrushed.", ["three", "group", "illustration", "t shirt design"], hue)


def _wall(rng, W, H, style):
    """Skulls over skulls; what crosses an edge comes in again on the other side."""
    from . import bling as B
    from .airbrush import Spray
    hue, rim, _b, iris = _choose(rng)
    g = random.Random(rng.getrandbits(40))
    many = B._pick("sk_mix", rng.choice(["one"] * 4 + ["all"]))
    doc = _open(W, H, hue)
    m = math.sqrt(W * H)
    want = rng.choice([0.155, 0.17, 0.185]) * m
    nx, ny = max(2, round(W / (1.56 * want))), 2 * max(1, round(H / (3.7 * want)))   # rows like bricks to begin with
    r = min(math.sqrt(W * H / (nx * ny) / (1.56 * 1.92)), W / nx / 1.36, H / ny / 1.62)
    K = [k for k in NAMES if k not in ("devil", "ram")]
    g.shuffle(K)
    K = K[:13]                                                                # (each is sculpted once for the page, from one side)
    look = {k: (-0.28, 0.0, 0.28)[i % 3] * (k != "side") for i, k in enumerate(K)}
    gap, hues = 0.10 * r, list(A.BONE)
    big = [(K[(i + j * (nx // 2 + 1)) % len(K)], (i + 0.5 * (j % 2) + 0.25) * W / nx, (j + 0.5 + (0.11 if i % 2 else -0.11)) * H / ny, r * g.uniform(0.94, 1.06), look[K[(i + j * (nx // 2 + 1)) % len(K)]], g.uniform(-0.22, 0.22)) for j in range(ny) for i in range(nx)]
    small = [k for k in K if k not in ("spikes", "cracked", "side")]
    more = lambda _r: (lambda k: (k, look[k], g.uniform(-0.5, 0.5)))(g.choice(small))
    L = spread(big, W, H, g, gap, [0.62 * r, 0.50 * r, 0.40 * r, 0.31 * r], more)
    for i, (who, x, y, q, yaw, turn) in enumerate(L):
        h = hues[(i * 4 + i // len(hues)) % len(hues)] if many == "all" else hue
        for dx in (-W, 0, W):
            for dy in (-H, 0, H):
                if -1.7 * q < x + dx < W + 1.7 * q and -1.7 * q < y + dy < H + 1.7 * q:
                    _put(doc, who, x + dx, y + dy, q, h, yaw, turn, 200 if q > 0.8 * r else 120, iris=iris, rim=RIM.get(rim), levels=46 if q > 0.8 * r else 20)
    h = "Colorful" if many == "all" else HUE_SAID.get(hue, hue.title())
    name = f"{h} Evil Skulls Seamless Pattern"
    B.thin.drawing(doc)
    return doc, B._out(style, name, f"{name}, Airbrushed Horror Background, Dark Heavy Metal Skull Wallpaper", [name, f"Airbrushed {h} Skull Pattern", "Repeating Skull Background"], "A wall of mean skulls; the pattern repeats without a seam.", ["skull", "skulls", "seamless", "pattern", "repeating", "airbrush", "airbrushed", "evil", "horror", "halloween", "gothic", "heavy metal", "biker", "background", "fabric", "wallpaper", hue], [A.BONE[hue][4], A.BONE[hue][2], A.BONE[hue][5]], doc.background)


# ---------------------------------------------------------------- in videos: they turn their heads, and the smoke drifts
def _lut(C):
    from .film import colours
    return colours(C)


def face(view, ink, size, small=False):
    """One skull as a picture: (colours, how much covers), both as broad as size points for every unit."""
    from PIL import Image
    from .ugkit import gauss
    R = view["grid"]
    ny, nx = R.X.shape
    k = size * R.s
    w, h = max(2, round(nx * k)), max(2, round(ny * k))
    up = lambda q: np.asarray(Image.fromarray(np.asarray(q, F)).resize((w, h), Image.BICUBIC), F)
    step = lambda q, s=1.0: np.clip(q * max(6.0, s * k) + 0.5, 0, 1)[..., None]
    lut = {n: _lut(c) for n, c in ink.R.items()}
    tone = lambda n, T: lut[n][(np.clip(T, 0, 1) * 511).astype(np.int32)]
    rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], F)
    solid = A.filled(view["mask"]).astype(F)
    out = np.zeros((h, w, 3), F) + rgb(ink.line[1])
    near = [up(gauss(solid, s)) for s in ((3.2, 2.0, 1.6, 1.4) if not small else (2.6, 1.7, 1.4, 1.2))]
    cover = step(near[0] - 0.10, 2)
    for q, t, c in ((near[1], 0.14, ink.line[2]), (near[2], 0.30, ink.line[1])):
        out += (rgb(c) - out) * step(q - t, 2)
    body = step(near[3] - 0.5, 1.5)
    bone = up(view["bone"])
    out += (tone("bone", bone) - out) * body
    if ink.rim:
        q = np.clip((up(view["rim"]) - 0.14) * 1.7, 0, 1)[..., None]
        out += (rgb(ink.rim) * 1.05 - out) * q * 0.85 * body
    for name, c, role in (("bone", 3, "tongue"), ("tooth", 1, "tooth"), ("eye", 2, "eye")):
        here = (view["what"] == c).astype(F)
        if not here.any():
            continue
        out += (rgb(ink.line[1]) - out) * step(up(gauss(here, 0.9)) - 0.34, 1.5) * body
        part = step(up(gauss(here, 1.0)) - 0.5, 1.5)
        if c == 2 and view["ember"]:
            for sx in (-1, 1):
                u, v, z = view["turned"] @ A.V(sx * 0.225, 0.0, 0.40)
                if z < 0.05:
                    continue
                Y, X = np.mgrid[0:h, 0:w].astype(F)
                q = np.clip(1 - np.hypot(R.x0 + X / size - u, R.y0 + Y / size + v) / 0.20, 0, 1)
                L = np.array([rgb(ink("ember", i / 31)) for i in range(32)])
                out += (L[(q * 31).astype(int)] - out) * np.clip(q * 5, 0, 1)[..., None] * np.clip((0.24 + 0.6 * q - bone) * 9, 0, 1)[..., None] * body
            continue
        out += (tone(role, up(view[name]) * (1.15 if c == 3 else 1)) - out) * part
        if c == 2:
            P = up(np.minimum(view["pupil"], 1.2))
            for a, q in A.IRIS[view["look"]]:
                out += (rgb(ink.iris[q]) - out) * step(a - P, 3) * part
            out += (255 - out) * step(0.075 - np.hypot(up(view["spot"][0]), up(view["spot"][1])), 4) * part
    return out, cover


def turning(doc, key, w, h, t, secs):
    from PIL import Image
    from .film import picture
    from . import anim
    k = w / doc.width
    base = picture(doc, key, ("Smoke",), w, h)
    turns = max(1, round(secs / 6))
    cv = anim.opencv()
    if cv is not None:                                                        # the smoke drifts, and comes back
        y, x = np.mgrid[0:h, 0:w].astype(F)
        a = TAU * turns * t
        q = 0.022 * min(w, h)
        base = cv.remap(base, x + q * (np.sin(a + 5 * y / h) - np.sin(5 * y / h)), y + q * (np.sin(a + 4 * x / w + 1) - np.sin(4 * x / w + 1)), cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
    base = base.copy()
    for i, (who, yaw, pitch, x, y, r, roll, hue, how) in enumerate(doc.skulls):
        a = TAU * turns * t + 1.9 * i
        st = lambda v, n: round(v * n) / n
        view = A.seen(A.Skull(**A.CAST[who][0]), yaw + st(0.38 * math.sin(a), 60), pitch + 0.0 * a, 230, "airskull " + who)
        c, m = face(view, A.Paint(hue, how.get("iris", "#62BCE8"), how.get("fire", "#FF3A10"), how.get("rim")), r * k)
        R = view["grid"]
        roll = roll + 0.05 * math.sin(a + 1)
        y = y + 0.018 * r * math.sin(a + 2)
        # laid on, turned in the page
        co, si = math.cos(roll), math.sin(roll)
        L = 1.9 * r * k
        x0, x1, y0, y1 = max(0, int(x * k - L)), min(w, int(x * k + L) + 1), max(0, int(y * k - L)), min(h, int(y * k + L) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        im = np.concatenate([c, m * 255], 2).clip(0, 255).astype(np.uint8)
        q = r * k
        M = (co, si, -(x * k - x0) * co - (y * k - y0) * si - R.x0 * q, -si, co, (x * k - x0) * si - (y * k - y0) * co - R.y0 * q)
        im = np.asarray(Image.fromarray(im, "RGBA").transform((x1 - x0, y1 - y0), Image.AFFINE, M, Image.BICUBIC), F)
        sub = base[y0:y1, x0:x1]
        sub += (im[..., :3] - sub) * (im[..., 3:] / 255)
    return base


def _styled(make, style, still=False):
    def design(rng, W, H, pal=None):
        from . import film
        one = lambda rng, W, H: make(rng, W, H, style)
        one.__module__ = style                                                # (film.py keeps what it has drawn by this name)
        return (None if still else film.made(rng, W, H, one, turning)) or one(rng, W, H)
    return design


STYLES = {"skull_air": "Airbrushed evil skull", "skull_gang": "Three airbrushed skulls", "skull_wall": "Wall of airbrushed skulls (seamless)"}
GENERATORS = {"skull_air": _styled(_one, "skull_air"), "skull_gang": _styled(_gang, "skull_gang"), "skull_wall": _styled(_wall, "skull_wall", True)}
_c = [("sk_hue", "Color", HUES), ("sk_rim", "Light along the edge", RIMS)]
OPTIONS = ((("skull_air",), [("sk_face", "Skull", FACES), *_c, ("sk_back", "Behind it", BACKS)]), (("skull_gang",), [*_c, ("sk_back", "Behind them", BACKS)]), (("skull_wall",), [*_c, ("sk_mix", "Colors", {"auto": "Random", "one": "All alike", "all": "Every skull its own"})]))
