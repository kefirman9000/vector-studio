"""Bling that is all lettering: lines of which each is made of something else, letters that are half stones and half brushed gold, and one word as large as the page
with a small line across it."""
import copy
import math
import random

import pyclipper as pc

from . import japanese, params, realstones, slang
from .overprint import SC

BACKS = ["black"] * 5 + ["night", "smoke", "white", "gold", "fire", "rays", "burst", "storm"]
FONTS = ["arvo", "arvo", "abril", "shrikhand", "montserrat_bold", "montserrat_bold", "blackletter", "bebas", "lobster"]
GEMS = ["ruby", "sapphire", "emerald", "purple", "pink", "canary"]


def halves(doc, layer, rng, U, letters, L, h, box):
    """Stones above, brushed gold below (or the other way round), and a rail of metal where they meet."""
    from . import bling as B
    from .jewel import tube
    x0, y0, x1, y1 = box
    m = min(doc.width, doc.height)
    g = random.Random(f"{L.font}{L.metal}{L.stone}{L.arch}{L.back}")           # (every line of a design is cut alike)
    lean, at, wave, up = g.choice([0.0, 0.0, -0.10, 0.10]), g.uniform(0.46, 0.56), g.choice([0.0, 0.0, 0.05, 0.07]), g.random() < 0.7
    y = lambda x: y0 + (y1 - y0) * (at + lean * ((x - x0) / (x1 - x0) - 0.5) * 2 + wave * math.sin((x - x0) / h * 2.2))
    n = 2 if not wave else 90
    X = [x0 - h + (x1 - x0 + 2 * h) * i / (n - 1) for i in range(n)]
    far = (y0 - 2 * h) if up else (y1 + 2 * h)
    part = [[(int(x * SC), int(y(x) * SC)) for x in X] + [(int(X[-1] * SC), int(far * SC)), (int(X[0] * SC), int(far * SC))]]
    stones = [P for P in (B._clip(g, part, pc.CT_INTERSECTION) for g in letters) if P]
    rest = [P for P in (B._clip(g, part, pc.CT_DIFFERENCE) for g in letters) if P]
    seen = []
    if rest:
        seen += B._leaf(doc, layer, rng, B._join(rest), rest, L, h, box)
    if stones:
        M = copy.copy(L)
        M.face = "iced"
        doc.add(layer, B.Shape(B._to_path(B._join(stones)), fill=L.mt[0], evenodd=True))
        seen += realstones.face(doc, layer, rng, stones, M, h, box, max(0.35, min(2.6, L.gem)), m)
    w = 0.021 * h
    bar = [[(int(x * SC), int((y(x) - w) * SC)) for x in X] + [(int(x * SC), int((y(x) + w) * SC)) for x in X[::-1]]]
    bar = B._clip(bar, U, pc.CT_INTERSECTION)
    if bar:
        doc.add(layer, B.Shape(B._to_path(B._clip(B.off(bar, 0.010 * h), U, pc.CT_INTERSECTION)), fill=L.mt[0], evenodd=True))
        tube(B.Tones(), bar, 0.0, -0.95 * w, L.mt, h, 7, put=(doc, layer), wave=0.10)
    return seen


def _shift(L, face, rng):
    """The same lettering made of something else."""
    from . import bling as B
    N = copy.copy(L)
    N.face = face
    if face == "chrome":
        N.metal, N.mt = "silver", B.REAL["silver"]
        N.side = B.GLASS if L.side is B.GLASS else N.mt
    elif face in ("candy", "princess", "fine"):
        N.stone = rng.choice([q for q in GEMS if q != L.stone])
        N.st = B.STONE[N.stone]
    return N


def _done(doc, rng, L, glow, W, H, style, name, kind, extra):
    from . import bling as B
    B._light(doc, glow)
    B._orbs(doc, rng, W, H)
    B._sparkle(doc, L)
    B._rain(doc, rng, W, H)
    return B._tell(style, L, name, kind, W, H, doc, extra)


def _middle(G, L, W, H):
    """With its block a word stands in the middle of the page."""
    from . import bling as B
    if B.SOLID.get() or not G:
        return G
    d = -0.5 * L.lean[0] * min(max(h for _l, h in G), 0.32 * min(W, H))
    return [([B.move(g, d, 0) for g in letters], h) for letters, h in G]


def bling_lines(rng, W, H, pal=None):
    """A block of lettering, and every line of it made of something else."""
    from . import bling as B
    L = B._look(rng, ["diamonds"], ["gold"] * 6 + ["silver", "silver", "rose"], FONTS, ["straight", "straight", "bulge", "bulge", "bridge", "pinch"], ["down", "down", "left", "right", "deep"], BACKS, ["diamond"] * 8 + ["canary", "ruby", "sapphire"])
    lines = B._three(rng)
    if len(lines) == 1:
        lines = B._wrap(lines[0], 1.3)
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    G = _middle(B._stack(rng, lines[0], L, B._box(W, H, 0.84, 0.74, 0.49), lines if len(lines) > 1 else None), L, W, H)
    picked = params.get().bl_face not in ("auto", "")
    other = ["leaf", "candy", "chrome", "princess", "leaf", "fine", "steel"]
    if params.get().word_set >= 43:
        other += ["cash", "tread", "marble", "ember"]
    rng.shuffle(other)
    tall = max(h for _l, h in G) if G else 1
    main = next((i for i, (_l, h) in enumerate(G) if h == tall), 0)
    if len(G) > 2:
        main = rng.choice([main, 0])
    used = {L.face}
    for i, (letters, h) in enumerate(G):
        N = L
        if i != main and not picked:
            f = next((q for q in other if q not in used), "leaf")
            used.add(f)
            N = _shift(L, f, rng)
        B._word(doc, rng, letters, N, h, W, H)
    return _done(doc, rng, L, glow, W, H, "bling_lines", "Custom Logo" if B._own(rng) else " ".join(lines), "Stacked Letters in Mixed Metals and Stones", ["stacked", "metallic", "pave"])


def bling_halves(rng, W, H, pal=None):
    """Letters that are stones in their upper half and brushed gold in their lower."""
    from . import bling as B
    L = B._look(rng, ["halves"], ["gold"] * 6 + ["silver", "silver", "rose"], ["arvo", "arvo", "abril", "shrikhand", "montserrat_bold", "montserrat_bold", "bebas"], ["bridge", "arc", "bulge", "rise", "straight", "straight"], ["down", "left", "right", "deep"], BACKS,
                ["diamond"] * 7 + GEMS)
    return B._simple("bling_halves", "Letters Half Stones Half Brushed Metal", L, rng, W, H, B._box(W, H, 0.84, 0.64, 0.48), ["pave", "metallic", "split"])


def bling_giant(rng, W, H, pal=None):
    """One word as large as the page, and a small line that lies across its foot."""
    from . import bling as B
    L = B._look(rng, ["leaf", "leaf", "diamonds", "diamonds", "halves", "chrome", "candy"] + ["cash", "tread", "marble", "ember"] * (params.get().word_set >= 43), ["gold"] * 6 + ["silver", "silver", "rose"], ["montserrat_bold", "montserrat_bold", "bebas", "arvo", "arvo", "shrikhand", "abril"], ["straight", "straight", "bulge", "pinch", "bridge"],
                ["down", "left", "right", "deep"], BACKS, ["diamond"] * 7 + GEMS)
    lines, typed = B._lines(rng, 2)
    first = False                                                             # the small line is said first: it lies across the top
    if len(lines) == 1 and not B._own(rng):
        words = lines[0].split()
        if len(words) > 1:                                                    # the longest word is the large one: what stands before or after it is the small line
            i = max(range(len(words)), key=lambda q: len(words[q]))
            i = 0 if 0 < i < len(words) - 1 else i
            first = i > 0
            lines = [words[i], " ".join(words[:i] + words[i + 1:])]
        elif not typed:
            first = japanese.has(lines[0])                                    # ("the real ..", "our ..": in Japanese this comes first)
            lines = [lines[0], rng.choice(japanese.pool(slang.SMALL) if japanese.has(lines[0]) else [q for q in B.SMALL if q != "THE"])]
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    both = len(lines) > 1
    x0, y0, x1, y1 = B._box(W, H, 0.90, 0.62, (0.54 if first else 0.43) if both else 0.48)
    if B._own(rng):
        G = B._stack(rng, lines[0], L, (x0, y0, x1, y1), None)
    else:
        G = [B._set(lines[0], L.font, (x0, y0, x1, y1), L.bend, L.arch, L.lt)]
    G = _middle(G, L, W, H)
    for letters, h in G:
        B._word(doc, rng, letters, L, h, W, H)
    if both and G and not B._own(rng):
        foot = max(y for g in G[0][0] for r in g for _x, y in r) / SC
        q = " ".join(lines[1:])
        N = _shift(L, rng.choice([f for f in ("candy", "iced", "chrome", "leaf") if f != L.face]), rng) if params.get().bl_face in ("auto", "") else copy.copy(L)
        N.font, N.spark = rng.choice([L.font, "lobster", "montserrat_bold", "bebas"]) if params.get().bl_font in ("auto", "") else L.font, 0.7 * L.spark
        m = min(W, H)
        k = min(0.74 * W, 0.082 * m * len(q) + 0.16 * m)
        tall = min(0.20 * m, 0.30 * G[0][1])
        head = min(y for g in G[0][0] for r in g for _x, y in r) / SC
        y = max(head + 0.12 * G[0][1] - tall, 0.45 * tall) if first else min(foot - 0.12 * G[0][1], H - 1.45 * tall)
        letters, h = B._set(q, N.font, (W / 2 - k / 2, y, W / 2 + k / 2, y + tall), "straight", 1.0, L.lt + 0.006)
        B._word(doc, rng, letters, N, h, W, H)
    return _done(doc, rng, L, glow, W, H, "bling_giant", "Custom Logo" if B._own(rng) else " ".join(lines), "Giant Word With a Small Line Across It", ["poster", "headline", "metallic"])


STYLES = {"bling_lines": "Stacked lines, each of another metal or stone", "bling_halves": "Half diamonds, half brushed gold", "bling_giant": "One giant word, a small line across it"}
GENERATORS = {"bling_lines": bling_lines, "bling_halves": bling_halves, "bling_giant": bling_giant}
