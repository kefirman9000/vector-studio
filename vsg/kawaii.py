"""Kawaii: cute characters with different emotions (sets and tossed backgrounds), built on the kids
outline style. Generic original characters only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix
from .params import S, count, blocked, get, items
from .layout import points
from .kids import _sticker, _blush, INK, _round_star, _cloud

STYLES = {
    "emotions": "Kawaii emotions set",
    "tossed": "Kawaii doodles",
}

PASTEL = ["#FFB3C7", "#FFD6A5", "#FDFFB6", "#CAFFBF", "#9BF6FF", "#A0C4FF", "#BDB2FF", "#FFC6FF", "#FFADAD",
          "#F1C0E8", "#CFBAF0", "#A3C4F3", "#90DBF4", "#8EECF5", "#98F5E1", "#B9FBC0", "#FBF8CC", "#FDE4CF", "#FFCFD2"]
EMOTIONS = ["happy", "love", "laugh", "wink", "sad", "angry", "surprised", "sleepy", "cool", "silly"]


def _info(style, subject, motifs, tags, colors, bg, kind="background"):
    return {"kind": kind, "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["kawaii", "cute", "cartoon", "emoji", "funny"], "colors": colors, "bg": bg,
            "size_class": "large_digital" if kind == "background" else "design_elements", "adobe_category": 8,
            "ss_categories": ["Signs/Symbols", "Backgrounds/Textures"]}


def face(doc, L, x, y, s, emotion, base):
    """A kawaii face centered at (x, y), s = face width."""
    lw = s * 0.06
    ey, ex = y - s * 0.05, s * 0.22
    def dot_eyes():
        for sx in (-1, 1):
            doc.add(L, Shape(circle(x + sx * ex, ey, s * 0.075), fill=INK))
            doc.add(L, Shape(circle(x + sx * ex + s * 0.025, ey - s * 0.025, s * 0.025), fill="#FFFFFF"))
    def arc_eyes(up=True):
        for sx in (-1, 1):
            d = -1 if up else 1
            doc.add(L, Shape(smooth_open([(x + sx * ex - s * 0.08, ey), (x + sx * ex, ey + d * s * 0.07), (x + sx * ex + s * 0.08, ey)]),
                             stroke=INK, width=lw, cap="round"))
    if emotion == "happy":
        dot_eyes()
        doc.add(L, Shape(smooth_open([(x - s * 0.1, y + s * 0.1), (x, y + s * 0.18), (x + s * 0.1, y + s * 0.1)]), stroke=INK, width=lw, cap="round"))
    elif emotion == "love":
        for sx in (-1, 1):
            hx = x + sx * ex
            doc.add(L, Shape(smooth_closed([(hx, ey + s * 0.07), (hx - s * 0.09, ey - s * 0.01), (hx - s * 0.05, ey - s * 0.07), (hx, ey - s * 0.03),
                                            (hx + s * 0.05, ey - s * 0.07), (hx + s * 0.09, ey - s * 0.01)], tension=0.6), fill="#FF4D6D"))
        doc.add(L, Shape(smooth_open([(x - s * 0.1, y + s * 0.1), (x, y + s * 0.18), (x + s * 0.1, y + s * 0.1)]), stroke=INK, width=lw, cap="round"))
    elif emotion == "laugh":
        arc_eyes(True)
        doc.add(L, Shape(smooth_closed([(x - s * 0.13, y + s * 0.08), (x + s * 0.13, y + s * 0.08), (x + s * 0.08, y + s * 0.22), (x - s * 0.08, y + s * 0.22)],
                                       tension=0.7), fill=INK))
        doc.add(L, Shape(ellipse(x, y + s * 0.18, s * 0.06, s * 0.03), fill="#FF6B81"))
    elif emotion == "wink":
        doc.add(L, Shape(circle(x - ex, ey, s * 0.075), fill=INK))
        doc.add(L, Shape(circle(x - ex + s * 0.025, ey - s * 0.025, s * 0.025), fill="#FFFFFF"))
        doc.add(L, Shape(smooth_open([(x + ex - s * 0.08, ey), (x + ex, ey - s * 0.05), (x + ex + s * 0.08, ey)]), stroke=INK, width=lw, cap="round"))
        doc.add(L, Shape(smooth_open([(x - s * 0.1, y + s * 0.1), (x, y + s * 0.18), (x + s * 0.1, y + s * 0.1)]), stroke=INK, width=lw, cap="round"))
        doc.add(L, Shape(ellipse(x + s * 0.06, y + s * 0.2, s * 0.04, s * 0.05), fill="#FF6B81"))
    elif emotion == "sad":
        dot_eyes()
        doc.add(L, Shape(smooth_open([(x - s * 0.09, y + s * 0.18), (x, y + s * 0.12), (x + s * 0.09, y + s * 0.18)]), stroke=INK, width=lw, cap="round"))
        doc.add(L, Shape(smooth_closed([(x + ex, ey + s * 0.08), (x + ex + s * 0.04, ey + s * 0.16), (x + ex, ey + s * 0.2), (x + ex - s * 0.04, ey + s * 0.16)],
                                       tension=0.8), fill="#5DADE2"))
    elif emotion == "angry":
        dot_eyes()
        for sx in (-1, 1):
            doc.add(L, Shape(polygon([(x + sx * (ex + s * 0.09), ey - s * 0.12), (x + sx * (ex - s * 0.07), ey - s * 0.07)], closed=False), stroke=INK, width=lw, cap="round"))
        doc.add(L, Shape(smooth_open([(x - s * 0.09, y + s * 0.18), (x, y + s * 0.13), (x + s * 0.09, y + s * 0.18)]), stroke=INK, width=lw, cap="round"))
    elif emotion == "surprised":
        dot_eyes()
        doc.add(L, Shape(ellipse(x, y + s * 0.15, s * 0.05, s * 0.065), fill=INK))
    elif emotion == "sleepy":
        arc_eyes(False)
        doc.add(L, Shape(ellipse(x, y + s * 0.14, s * 0.035, s * 0.025), fill=INK))
        doc.add(L, Shape(polygon([(x + s * 0.3, y - s * 0.35), (x + s * 0.42, y - s * 0.35), (x + s * 0.3, y - s * 0.23), (x + s * 0.42, y - s * 0.23)],
                                 closed=False), stroke="#7F8C8D", width=lw * 0.8, cap="round", join="round"))
    elif emotion == "cool":
        doc.add(L, Shape(rounded_rect(x - ex - s * 0.12, ey - s * 0.07, s * 0.22, s * 0.13, s * 0.05), fill=INK))
        doc.add(L, Shape(rounded_rect(x + ex - s * 0.1, ey - s * 0.07, s * 0.22, s * 0.13, s * 0.05), fill=INK))
        doc.add(L, Shape(polygon([(x - ex + s * 0.1, ey - s * 0.04), (x + ex - s * 0.1, ey - s * 0.04)], closed=False), stroke=INK, width=lw * 0.7))
        doc.add(L, Shape(smooth_open([(x - s * 0.06, y + s * 0.14), (x + s * 0.04, y + s * 0.17), (x + s * 0.1, y + s * 0.11)]), stroke=INK, width=lw, cap="round"))
    else:  # silly: tongue out
        arc_eyes(True)
        doc.add(L, Shape(smooth_open([(x - s * 0.1, y + s * 0.1), (x, y + s * 0.15), (x + s * 0.1, y + s * 0.1)]), stroke=INK, width=lw, cap="round"))
        doc.add(L, Shape(smooth_closed([(x - s * 0.04, y + s * 0.13), (x + s * 0.06, y + s * 0.13), (x + s * 0.05, y + s * 0.24), (x, y + s * 0.26)], tension=0.8),
                         fill="#FF6B81"))
    if emotion not in ("cool", "angry"):
        _blush(doc, L, x - s * 0.34, y + s * 0.08, s * 0.07, base)
        _blush(doc, L, x + s * 0.34, y + s * 0.08, s * 0.07, base)


def body(doc, L, kind, x, y, s, col):
    """Character body; returns the face center and size."""
    if kind == "blob":
        doc.add(L, Shape(smooth_closed([(x - s * 0.5, y + s * 0.4), (x - s * 0.52, y - s * 0.05), (x - s * 0.3, y - s * 0.42), (x, y - s * 0.5),
                                        (x + s * 0.3, y - s * 0.42), (x + s * 0.52, y - s * 0.05), (x + s * 0.5, y + s * 0.4)], tension=0.8), fill=col))
        return x, y + s * 0.05, s * 0.75
    if kind == "cloud":
        for dx, dy, r in ((-0.28, 0.08, 0.26), (0, -0.08, 0.34), (0.28, 0.08, 0.26), (0.14, 0.16, 0.24), (-0.14, 0.16, 0.24)):
            doc.add(L, Shape(circle(x + dx * s, y + dy * s, r * s), fill=col))
        return x, y + s * 0.06, s * 0.7
    if kind == "heart":
        doc.add(L, Shape(smooth_closed([(x, y + s * 0.42), (x - s * 0.48, y - s * 0.02), (x - s * 0.4, y - s * 0.38), (x - s * 0.12, y - s * 0.4), (x, y - s * 0.22),
                                        (x + s * 0.12, y - s * 0.4), (x + s * 0.4, y - s * 0.38), (x + s * 0.48, y - s * 0.02)], tension=0.65), fill=col))
        return x, y - s * 0.02, s * 0.62
    if kind == "star":
        doc.add(L, Shape(_round_star(x, y + s * 0.03, s * 0.55, 0), fill=col))
        return x, y + s * 0.06, s * 0.55
    if kind == "drop":
        doc.add(L, Shape(smooth_closed([(x, y - s * 0.55), (x + s * 0.38, y + s * 0.08), (x, y + s * 0.45), (x - s * 0.38, y + s * 0.08)], tension=0.9), fill=col))
        return x, y + s * 0.1, s * 0.6
    # fruit-ish round with a leaf
    doc.add(L, Shape(circle(x, y + s * 0.04, s * 0.44), fill=col))
    from .eco import leaf
    doc.add(L, Shape(leaf(x + s * 0.02, y - s * 0.38, s * 0.28, -0.5, 0.45), fill="#6BCB77"))
    return x, y + s * 0.06, s * 0.75


KINDS = ["blob", "cloud", "heart", "star", "drop", "fruit"]


def emotions(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFF7FB", "#F7FBFF", "#FFFDF4"])
    if max(W, H) > 4800:
        W, H = (4800, 3600) if W >= H else (3600, 4800)
    doc = Doc(W, H, bg)
    kind = rng.choice(KINDS)
    col = rng.choice(PASTEL)
    n = items(rng.choice([6, 8, 9, 10]))
    emos = (EMOTIONS * 2)[:n]
    rng.shuffle(emos)
    cols = {6: 3, 8: 4, 9: 3, 10: 5}.get(n, 4)
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.08 * get().margin
    cw, ch = (W - 2 * m) / cols, (H - 2 * m) / rows
    s = min(cw, ch) * 0.7
    for i, emo in enumerate(emos):
        x, y = m + (i % cols + 0.5) * cw, m + (i // cols + 0.5) * ch
        def draw(d, x=x, y=y, emo=emo):
            fx, fy, fs = body(d, "Characters", kind, x, y, s, col)
            face(d, "Characters", fx, fy, fs, emo, col)
        _sticker(doc, "Characters", draw, s * 0.035)
    name = {"blob": "Blob", "cloud": "Cloud", "heart": "Heart", "star": "Star", "drop": "Water Drop", "fruit": "Fruit"}[kind]
    return doc, _info("emotions", f"Kawaii {name} Character Emotions Set", ["kawaii", "emotions", "emoticons", f"cute {name.lower()}", "facial expressions"],
                      ["mood", "feelings", "stickers", "happy", "sad", "character set"], [col], bg, kind="ornament")


def tossed(rng, W, H, pal):
    bg = rng.choice(PASTEL + ["#FFFFFF", "#FFF7FB"])
    bg = mix(bg, "#FFFFFF", 0.6)
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.15, 0.2))
    pts, tilt, _ = points(rng, W, H, cell, 200)
    cols = [c for c in PASTEL if c != bg]
    for (x, y) in pts:
        kind, col, emo = rng.choice(KINDS), rng.choice(cols), rng.choice(EMOTIONS)
        s = cell * rng.uniform(0.62, 0.78)
        def draw(d, x=x, y=y, kind=kind, col=col, emo=emo, s=s):
            fx, fy, fs = body(d, "Characters", kind, x, y, s, col)
            face(d, "Characters", fx, fy, fs, emo, col)
        _sticker(doc, "Characters", draw, s * 0.035)
    for _ in range(count(40, 0, 300)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H) or any(math.hypot(x - a, y - b) < cell * 0.55 for a, b in pts):
            continue
        doc.add("Sparkles", Shape(_round_star(x, y, cell * rng.uniform(0.04, 0.07), rng.uniform(0, 1)), fill=rng.choice(cols)))
    return doc, _info("tossed", "Kawaii Characters Doodles", ["kawaii characters", "cute faces", "emoji", "doodles", "stickers"],
                      ["happy", "pastel", "kids", "funny faces", "emotions", "smile"], cols[:3], bg)


GENERATORS = {"emotions": emotions, "tossed": tossed}


from . import kawaii2 as _k2      # noqa: E402  animals, food, sky and garden characters
STYLES.update(_k2.STYLES)
GENERATORS.update(_k2.GENERATORS)
_emotions_classic = emotions


def _emotions(rng, W, H, pal):
    """Emotion sets now use any character: the original shapes, or an animal, food or sky friend."""
    if rng.random() < 0.4:
        return _emotions_classic(rng, W, H, pal)
    fn = rng.choice(_k2.ALL_BODIES)
    global body
    orig = body
    def one(doc, L, kind, x, y, s, col):
        return fn(doc, L, x, y, s, col)
    body = one
    try:
        doc, info = _emotions_classic(rng, W, H, pal)
    finally:
        body = orig
    nm = fn.__name__.replace("_", " ").title()
    info["subject"] = f"Kawaii {nm} Character Emotions Set"
    info["motifs"] = ["kawaii", "emotions", "emoticons", f"cute {nm.lower()}", "facial expressions"]
    return doc, info


GENERATORS["emotions"] = _emotions
_tossed_classic = tossed
GENERATORS["tossed"] = lambda rng, W, H, pal: (_tossed_classic if rng.random() < 0.35 else _k2.themed_tossed)(rng, W, H, pal)

from . import refs7 as _r7   # noqa: E402
_r7.register(STYLES, GENERATORS, ('llama_faces',))
