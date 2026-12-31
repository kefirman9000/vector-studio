"""Colours the user picked by hand (params.picks), part by part: "logo=#..;liquid=#..;back=#..,#..;page=#..". A part that isn't named stays a surprise.

Styles that know their parts ask here while they draw (get, spread, loop). For all others vsg/batch.py makes a palette of the picks, and gives
designs with colours of their own that palette afterwards."""
import colorsys
import contextvars
import math

from . import params

ASKED = contextvars.ContextVar("vector_studio_picks_asked", default=None)     # a list: the style took what it needs, so nothing is to be recoloured
PARTS = ("logo", "liquid", "back", "page", "shine")


def parse(text):
    out = {}
    for q in (text or "").split(";"):
        k, _, v = q.partition("=")
        v = [c.strip().upper() for c in v.split(",") if len(c.strip()) == 7 and c.strip()[0] == "#" and all(z in "0123456789abcdefABCDEF" for z in c.strip()[1:])]
        if k.strip() in PARTS and v:
            out[k.strip()] = v
    return out


def pack(parts):
    return ";".join(f"{k}={','.join(v)}" for k, v in parts.items() if k in PARTS and v)


def shuffled(text):
    """The same colours, handed out in another order."""
    import random
    p = parse(text)
    q = p.get("back", [])
    if len(set(q)) > 1:
        was = list(q)
        while q == was:
            random.shuffle(q)
    return pack(p)


def _all():
    text = getattr(params.get(), "picks", "")
    return parse(text) if text else {}


def of_picture(img, n=4):
    """The main colours of a finished design, as picks: {"back": up to n of them, "page": what lies behind it}."""
    from collections import Counter

    from PIL import Image
    side = 200
    small = img.convert("RGB").resize((side, side), Image.NEAREST)            # (colours as they are, not mixed with those beside them)
    q = small.load()
    bins = {}
    for c, many in Counter(small.getdata()).items():
        bins.setdefault((c[0] // 22, c[1] // 22, c[2] // 22), []).append((many, c))
    lively = lambda c: (max(c) - min(c)) / 255
    inks = [(sum(m for m, _c in L) / side ** 2, max(L)[1]) for L in bins.values()]
    inks = [k for k in inks if k[0] > 0.0012] or inks
    away = lambda a, b: math.sqrt(2 * (a[0] - b[0]) ** 2 + 4 * (a[1] - b[1]) ** 2 + 3 * (a[2] - b[2]) ** 2)
    rim = [q[a, b] for a in range(side) for b in (2, side - 3)] + [q[b, a] for a in range(side) for b in (2, side - 3)]
    page = Counter(rim).most_common(1)[0][0]
    flat = sum(away(c, page) < 60 for c in rim) > 0.55 * len(rim)             # one colour all round: that is the page
    got, near = [], [page] if flat else []
    while len(got) < n:                                                       # what there is much of, what is bright, and unlike those before it
        best = max(inks, key=lambda k: k[0] ** 0.35 * (0.15 + lively(k[1])) * min(1.0, min([away(k[1], c) for c in near + got] or [999]) / 300) ** 1.5)[1]
        if min([away(best, c) for c in near + got] or [999]) < 70:
            break
        got.append(best)
    text = lambda c: "#%02X%02X%02X" % c
    got = got or [page]
    light = max(got, key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])    # letters: the lightest; what is on them: the brightest of the others
    rest = [c for c in got if c != light] or got
    return {"logo": [text(light)], "liquid": [text(max(rest, key=lively))], "back": [text(c) for c in got], **({"page": [text(page)]} if flat else {})}


def get(part):
    """The colours picked for this part, or []."""
    seen = ASKED.get()
    if seen is not None:
        seen.append(part)
    return _all().get(part, [])


def one(part):
    q = get(part)
    return q[0] if q else ""


def _shift(c, light, turn=0.0):
    h, s, v = colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    if light > 0:
        s, v = s * (1 - 0.55 * light), v + (1 - v) * light
    else:
        v = v * (1 + 0.62 * light)
    return "#%02X%02X%02X" % tuple(round(255 * q) for q in colorsys.hsv_to_rgb((h + turn) % 1.0, s, v))


def spread(C, n):
    """n colours of the picked ones: when there are fewer, they come back lighter and darker."""
    out = []
    for i in range(n):
        k = i // len(C)
        out.append(_shift(C[i % len(C)], (0, -0.45, 0.45, -0.75, 0.7, -0.25, 0.25, -0.9)[k % 8]))
    return out


def loop(C):
    """The picked colours as a round without an end, for styles whose colours run."""
    if len(C) == 1:
        return [_shift(C[0], q) for q in (-0.85, -0.45, 0, 0.45, 0.8, 0.45, 0, -0.45)]
    if len(C) == 2:
        return [_shift(C[0], -0.55), _shift(C[0], -0.2), C[0], _shift(C[0], 0.4), _shift(C[1], 0.4), C[1], _shift(C[1], -0.2), _shift(C[1], -0.55)]
    if len(C) == 3:
        return [q for c in C for q in (_shift(c, -0.4), c, _shift(c, 0.35))]
    return [q for c in C for q in (_shift(c, -0.4), c)]


def name(C):
    """What to call them in a title."""
    names = ["Red", "Orange", "Golden", "Lime", "Green", "Emerald", "Aqua", "Blue", "Indigo", "Violet", "Magenta", "Pink"]
    out = []
    for c in C:
        h, s, v = colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
        q = "Black" if v < 0.16 else ("White" if v > 0.85 else "Gray") if s < 0.12 else names[round(h * 12) % 12]
        if q not in out:
            out.append(q)
    return " And ".join(out[:2]) or "Custom"


def dress(got):
    """(name, page, colours) that were drawn, or those picked."""
    C, page = get("back"), one("page")
    if not C and not page:
        return got
    n, bg, own = got[0], got[1], got[2]
    return (name(C) if C else n, page or bg, spread(C, len(own)) if C else own) + tuple(got[3:])


def palette(pal):
    """The picks as the palette of a style that takes one."""
    p = _all()
    C = list(dict.fromkeys(p.get("back", []) + p.get("logo", []) + p.get("liquid", [])))
    if C:
        pal.colors = spread(C, max(5, len(C))) if len(C) < 4 else C
        pal.mood, pal.name = "custom", "custom palette " + "-".join(c[1:] for c in C[:3])
    if p.get("page"):
        pal.bg = p["page"][0]
    return pal


def used(doc, pal):
    """Are the colours of this palette in the design already?"""
    there = {c.upper() for _n, L in doc.layers for q in L for c in (q.fill, q.stroke) if isinstance(c, str)}
    want = {c.upper() for c in pal.colors}
    return len(there & want) >= min(2, len(want))
