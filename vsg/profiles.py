"""Flat fashion profile portraits (attached to the Character styles category): a face in profile built from a few big
flat shapes, with a hat or hairdo, eyeshadow, lips, an earring and a patterned top. Drawn from scratch; every part varies."""
import math

import pyclipper as pc

from . import retro3d  # noqa: F401  (loads first: overprint is attached at its end)
from .core import Doc, Shape, luminance, mix
from .overprint import _clip, _polys, _to_path, _union

STYLES = {"hat_profile": "Flat fashion profile portraits", "shades_portrait": "Flat portraits in big sunglasses"}
AND, SUB = pc.CT_INTERSECTION, pc.CT_DIFFERENCE
#        background, second background, hat/lips, eyeshadow/shadow, hair
SETS = [("#14141C", "#FDFBF6", "#E8262E", "#3F7CF0", "#14141C"), ("#F6B7C6", "#FFF3E4", "#C2185B", "#2A9D8F", "#2B1B2E"),
        ("#F2B632", "#FFF6DD", "#0F4C5C", "#E36414", "#231815"), ("#0B7A75", "#F4EFE1", "#FF6B4A", "#F7C548", "#17202A"),
        ("#3B2BB5", "#FFE9F3", "#FF4F8B", "#29C5D6", "#15102E"), ("#EF5B3C", "#FFF1DE", "#16324F", "#F9C22E", "#2A1414")]
SKINS = ["#FFFFFF", "#FFE2CF", "#F2BE98", "#C98458", "#8E5638", "#5E3524"]


def _bez(p0, p1, p2, p3, n=14):
    return [tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * p1[k] + 3 * (1 - t) * t * t * p2[k] + t ** 3 * p3[k] for k in (0, 1))
            for t in [i / n for i in range(n)]]


def _curve(start, *segs):
    """start, then (c1, c2, end) curves or single end points for straight lines -> a list of points."""
    out, p = [], start
    for g in segs:
        if isinstance(g[0], tuple):
            out += _bez(p, *g)
            p = g[2]
        else:
            out.append(p)
            p = g
    out.append(p)
    return out


def _ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, tilt=0.0, n=60):
    c, s = math.cos(tilt), math.sin(tilt)
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def hat_profile(rng, W, H, pal=None):
    b1, b2, hot, cool, hair = rng.choice(SETS)
    skin = rng.choice(SKINS)
    if rng.random() < 0.4:
        b1, b2 = b2, b1
    if abs(luminance(skin) - luminance(b1)) < 0.12:         # the profile line needs contrast behind it
        b1, b2 = b2, b1
    if abs(luminance(skin) - luminance(b1)) < 0.12:
        b1 = mix(cool, "#FFFFFF", 0.1) if luminance(skin) < 0.4 else mix(cool, "#000000", 0.15)
    if luminance(skin) < 0.12:
        hair = "#0E0A0C"
    if abs(luminance(hair) - luminance(b1)) < 0.03:         # dark hair would vanish into a dark page
        hair = rng.choice(["#8C2F1B", "#C9782B", "#E8C37A"]) if luminance(skin) > 0.2 else mix(cool, "#FFFFFF", 0.1)
        if luminance(skin) <= 0.2:
            b1, hair = mix(cool, "#FFFFFF", 0.25), "#0E0A0C"
    shadow = mix(skin, cool, 0.85) if skin == "#FFFFFF" else mix(skin, "#3A1030", 0.3)
    doc = Doc(W, H, b1)
    for n in ("Background", "Figure", "Details"):
        doc.layer(n)
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    k = min(H / 13.6, W / 8.6)
    flip = rng.random() < 0.5
    shift = W / 2 - 4.7 * k
    # unit space (about 9.5 wide, 12 high, facing right) -> page
    T = lambda pts: [((W - (shift + x * k)) if flip else shift + x * k, H - (12 - y) * k) for x, y in pts]

    def put(polys, col, layer="Figure", inside=None):
        q = _clip(polys, page, AND)
        if inside is not None:
            q = _clip(q, inside, AND)
        if q:
            doc.add(layer, Shape(evenodd=True, path=_to_path(q), fill=col))
        return q
    P = lambda pts: _polys([T(pts)])
    # behind the figure: a split page, a sun or an arch
    look = rng.choice(["split", "sun", "plain", "bars"])
    if look == "split":
        put(P([(-30, -30), (4.2, -30), (4.2, 40), (-30, 40)]), b2, "Background")
    elif look == "sun":
        put(P(_ell(5.4, 5.6, 4.1, 4.1)), mix(b1, cool, 0.75) if luminance(skin) > 0.5 else mix(b1, "#FFFFFF", 0.35), "Background")
    elif look == "bars":
        for i in range(-6, 14, 2):
            put(P([(-30, i), (30, i), (30, i + 1), (-30, i + 1)]), mix(b1, b2, 0.13), "Background")

    nose, lip, chin = rng.uniform(-0.12, 0.14), rng.uniform(-0.05, 0.08), rng.uniform(-0.12, 0.1)
    # the head: forehead, nose, lips, chin, jaw, and round the back
    face = _curve((5.7, 1.3), ((6.35, 1.7), (6.62, 2.5), (6.52, 3.25)), ((6.48, 3.6), (6.22, 3.75), (6.24, 4.1)),
                  ((6.3, 4.6), (6.85, 5.15), (7.2 + nose, 5.62)), ((7.36 + nose, 5.86), (7.12 + nose, 6.12), (6.72, 6.1)),
                  ((6.5, 6.12), (6.52, 6.35), (6.56, 6.5)), ((6.84 + lip, 6.62), (6.98 + lip, 6.86), (6.62, 7.0)),
                  ((6.92 + lip, 7.12), (6.86 + lip, 7.44), (6.5, 7.46)), ((6.3, 7.52), (6.4, 7.72), (6.48 + chin, 7.95)),
                  ((6.6 + chin, 8.5), (6.1, 8.82), (5.6, 8.74)), ((4.7, 8.6), (3.7, 8.0), (3.25, 7.1)), ((2.4, 5.6), (2.2, 3.4), (3.1, 2.0)),
                  ((3.8, 1.0), (5.0, 0.9), (5.7, 1.3)))
    neck = _curve((2.75, 6.2), ((3.0, 8.2), (2.7, 9.6), (1.6, 10.4)), (1.6, 13), (6.6, 13), (6.6, 11.1), ((5.4, 10.8), (4.95, 9.8), (5.05, 8.3)), (4.4, 7.0))
    head, neck_p = P(face), P(neck)
    hs = rng.choice(["bob", "bun", "long", "short"])
    hat = rng.choice(["brim", "brim", "beret", "cloche", "scarf", "none"])
    if hat in ("scarf",):
        hs = "none"
    if hs == "long":                                          # hair falling down the back
        put(P(_curve((4.4, 1.0), ((1.6, 0.6), (0.9, 3.0), (1.3, 6.0)), ((1.6, 8.4), (0.6, 9.6), (0.9, 11.6)), (0.9, 13), (3.4, 13), ((3.3, 10.6), (3.5, 9.0), (3.4, 7.6)), (4.6, 5.0))), hair)
    # shoulders and top
    top = _curve((0.2, 13), ((-0.2, 11.4), (0.6, 10.6), (2.1, 10.1)), ((3.2, 10.9), (4.6, 11.0), (5.5, 10.35)), ((6.9, 10.7), (7.8, 11.4), (8.0, 13)))
    turtle = rng.random() < 0.3
    put(neck_p, skin)
    put(neck_p, shadow, inside=P(_curve((2.4, 6.0), (4.9, 7.4), (6.4, 8.5), ((5.4, 9.2), (4.3, 9.0), (3.5, 10.2)), ((3.0, 9.4), (2.7, 8.0), (2.4, 7.4)))))
    tcol = rng.choice([c for c in (hot, cool, b2, hair) if c != b1 and c != skin])
    tp = P(top)
    if turtle:
        tp = _union(tp + P(_curve((2.4, 8.9), ((3.3, 9.5), (4.3, 9.6), (5.1, 9.25)), ((5.1, 10.0), (5.3, 10.4), (5.8, 10.8)), (2.0, 11.0), ((2.6, 10.2), (2.6, 9.6), (2.4, 8.9)))))
    tp = put(tp, tcol)
    pat = rng.choice(["stripes", "stripes", "dots", "plain"])
    pc2 = rng.choice([c for c in (b2, hot, cool, "#FFFFFF") if c != tcol])
    if pat == "stripes":
        for i in range(7):
            put(P([(-3, 9.0 + i * 0.72), (10, 9.0 + i * 0.72), (10, 9.36 + i * 0.72), (-3, 9.36 + i * 0.72)]), pc2, inside=tp)
    elif pat == "dots":
        for i in range(-2, 15):
            for j in range(8):
                put(P(_ell(i * 0.75 + (j % 2) * 0.375, 9.3 + j * 0.62, 0.15, 0.15, n=20)), pc2, inside=tp)
    put(head, skin)
    # hair on the head
    if hs == "bob":
        put(P(_curve((6.5, 2.3), ((6.2, 0.2), (1.5, -0.7), (1.55, 4.0)), ((1.4, 5.8), (1.2, 6.8), (1.9, 7.5)), ((3.0, 7.9), (4.2, 7.6), (4.95, 6.75)),
                     ((4.1, 6.7), (3.8, 5.8), (4.0, 4.9)), ((4.15, 3.7), (5.4, 3.3), (6.5, 2.3)))), hair)
    elif hs in ("bun", "short", "long"):
        put(P(_curve((6.35, 2.1), ((5.6, 0.6), (3.0, 0.2), (2.05, 2.3)), ((1.6, 3.8), (2.0, 5.4), (2.7, 6.5)), ((3.1, 6.0), (2.9, 5.2), (3.3, 4.6)), ((3.9, 4.6), (3.8, 3.8), (4.2, 3.3)),
                     ((5.0, 3.0), (5.8, 2.9), (6.35, 2.1)))), hair)
        if hs == "bun" and hat in ("none", "brim"):
            put(P(_ell(1.55, 5.2 if hat == "brim" else 2.0, 1.05, 0.98)), hair)
    # ear, tucked at the edge of the hair
    ear = hs in ("bun", "short") and hat != "cloche"
    if ear:
        put(P(_curve((3.95, 4.85), ((3.55, 4.25), (3.0, 4.6), (3.12, 5.3)), ((3.2, 5.8), (3.45, 6.3), (3.8, 6.1)), ((4.02, 5.95), (3.86, 5.6), (3.95, 4.85)))), mix(skin, hot if skin == "#FFFFFF" else "#7A2A2A", 0.14))
        put(P(_curve((3.72, 4.95), ((3.45, 4.7), (3.25, 5.0), (3.4, 5.4)), ((3.4, 5.2), (3.5, 5.05), (3.72, 4.95)))), mix(skin, "#7A2A2A", 0.4))
    # hat
    band = rng.choice([c for c in (cool, b2, hair) if c != hot])
    if hat == "brim":
        tl = -rng.uniform(0.3, 0.5)
        put(P(_curve((1.6, 3.0), ((1.4, -0.4), (4.4, -1.5), (5.7, 0.9)), (5.0, 2.4), (2.2, 3.6))), hot)
        put(P(_ell(3.75, 2.15, 4.7, 1.05, tilt=tl)), hot)
        crown = P(_curve((1.55, 2.4), ((1.4, -0.4), (4.4, -1.5), (5.7, 0.7)), (5.5, 1.2), ((4.2, 1.4), (2.8, 2.2), (1.75, 3.1))))
        put(P(_curve((1.5, 2.2), ((2.8, 1.5), (4.2, 0.6), (5.45, 0.3)), (5.75, 1.0), ((4.4, 1.3), (3.0, 2.1), (1.7, 3.0)))), band, inside=crown)
    elif hat == "beret":
        put(P(_curve((6.5, 2.1), ((6.6, 0.2), (3.6, -1.0), (1.4, 0.4)), ((-0.4, 1.5), (0.4, 3.6), (2.0, 3.5)), ((3.6, 3.2), (5.2, 2.7), (6.5, 2.1)))), hot)
        put(P(_curve((6.55, 2.0), (6.45, 2.45), ((5.2, 3.1), (3.6, 3.6), (2.1, 3.9)), (1.95, 3.4), ((3.6, 3.1), (5.2, 2.6), (6.55, 2.0)))), mix(hot, "#000000", 0.3))
        put(P([(3.0, -0.75), (3.25, -0.8), (3.35, -0.1), (3.1, -0.05)]), hot)
    elif hat == "cloche":
        put(P(_curve((6.95, 3.35), ((6.7, 0.8), (4.6, -0.3), (3.0, 0.2)), ((1.0, 0.8), (1.1, 3.6), (1.5, 5.3)), ((2.6, 5.5), (4.0, 4.6), (4.9, 3.7)), ((5.6, 3.3), (6.3, 3.2), (6.95, 3.35)))), hot)
        put(P(_curve((6.72, 2.55), ((5.2, 2.2), (3.2, 3.2), (1.2, 4.3)), (1.35, 5.0), ((3.2, 4.0), (5.2, 2.8), (6.85, 3.0)))), band)
    elif hat == "scarf":
        sc = P(_curve((6.45, 2.35), ((5.8, 0.5), (3.2, -0.1), (1.9, 1.6)), ((0.9, 3.2), (1.6, 6.0), (2.6, 7.6)), ((3.6, 8.7), (4.8, 9.1), (5.6, 8.95)), (5.35, 8.6),
                        ((4.4, 7.9), (3.9, 6.6), (4.1, 5.2)), ((4.3, 3.8), (5.4, 3.0), (6.45, 2.35))))
        sc = put(sc, hot)
        for i in range(-1, 14):
            for j in range(-1, 14):
                if rng.random() < 0.97:
                    put(P(_ell(i * 0.8 + (j % 2) * 0.4, j * 0.7, 0.13, 0.13, n=16)), b2 if b2 != hot else cool, inside=sc)
        put(P(_curve((5.35, 8.7), ((5.9, 9.0), (6.5, 9.4), (6.4, 10.0)), ((5.8, 9.8), (5.3, 9.4), (5.1, 8.95)))), hot)
    D = "Details"
    ink = "#14141C" if luminance(skin) > 0.12 else "#050305"
    # eye: a lowered lid with shadow, a lash line with a flick, and a brow
    if rng.random() < 0.2 and hat != "cloche":                # sunglasses instead
        put(P(_curve((6.32, 3.72), ((5.7, 3.5), (5.0, 3.55), (4.75, 3.85)), ((4.7, 4.7), (5.0, 5.15), (5.55, 5.1)), ((6.1, 5.05), (6.4, 4.6), (6.32, 3.72)))), ink, D)
        put(P([(4.85, 3.82), (3.2, 4.4), (3.2, 4.62), (4.8, 4.12)]), ink, D)
        put(P(_curve((5.2, 4.0), ((5.0, 4.4), (5.1, 4.8), (5.3, 4.85)), ((5.2, 4.5), (5.3, 4.2), (5.5, 3.95)), (5.2, 4.0))), mix(ink, "#FFFFFF", 0.4), D)
    else:
        lid = _curve((4.85, 4.35), ((5.1, 3.85), (5.75, 3.72), (5.98, 4.12)), ((5.98, 4.35), (5.92, 4.5), (5.86, 4.62)), ((5.5, 4.75), (5.1, 4.65), (4.85, 4.35)))
        put(P(lid), cool, D)
        put(P(_curve((4.72, 4.3), ((5.1, 4.62), (5.5, 4.68), (5.88, 4.58)), ((6.0, 4.62), (6.12, 4.62), (6.26, 4.56)), ((6.05, 4.86), (5.8, 4.92), (5.62, 4.92)), ((5.2, 4.95), (4.9, 4.7), (4.72, 4.3)))), ink, D)
        if hat != "cloche":
            put(P(_curve((4.75, 3.5), ((5.2, 3.0), (5.85, 2.85), (6.2, 3.2)), ((6.2, 3.32), (6.16, 3.4), (6.08, 3.5)), ((5.8, 3.12), (5.3, 3.2), (4.75, 3.5)))), ink, D)
    put(P(_curve((6.52, 5.86), ((6.62, 5.7), (6.86, 5.72), (6.9, 5.88)), ((6.8, 5.86), (6.66, 5.86), (6.52, 5.86)))), ink if luminance(skin) > 0.3 else mix(skin, "#000000", 0.6), D)
    warm = int(hot[1:3], 16) > int(hot[5:7], 16) + 30
    lips = hot if warm and abs(luminance(hot) - luminance(skin)) > 0.06 else rng.choice(["#D7263D", "#C2185B", "#B3123A"] if luminance(skin) > 0.15 else ["#E8364A", "#F0527D"])
    mouth = P(_curve((5.78, 7.06), ((6.1, 6.78), (6.35, 6.55), (6.56, 6.48)), ((6.86 + lip, 6.62), (7.0 + lip, 6.86), (6.62, 7.0)), ((6.94 + lip, 7.12), (6.88 + lip, 7.44), (6.5, 7.47)), ((6.2, 7.42), (6.0, 7.24), (5.78, 7.06))))
    put(mouth, lips, D, inside=head)
    put(P(_curve((5.78, 7.06), ((6.1, 6.98), (6.4, 6.93), (6.75, 7.0)), ((6.4, 7.04), (6.1, 7.08), (5.78, 7.06)))), mix(lips, "#000000", 0.45), D, inside=head)
    if rng.random() < 0.45:
        put(P(_ell(4.75, 6.05, 0.62, 0.5)), mix(skin, lips, 0.3), D, inside=head)
    if ear or hat == "scarf":
        e = rng.choice(["hoop", "drop", "pearl"])
        ec = rng.choice([c for c in (cool, "#F7C548", b2) if c != skin])
        y0 = 6.2
        if e == "hoop":
            put(_clip(P(_ell(3.45, y0 + 0.62, 0.62, 0.62)), P(_ell(3.45, y0 + 0.62, 0.45, 0.45)), SUB), ec, D)
        elif e == "drop":
            put(P(_ell(3.45, y0 + 0.05, 0.16, 0.16, n=24)), ec, D)
            put(P([(3.45, y0 + 0.2), (3.75, y0 + 1.15), (3.15, y0 + 1.15)]), ec, D)
        else:
            put(P(_ell(3.45, y0 + 0.2, 0.3, 0.3, n=30)), ec, D)
    names = {"brim": "Wide Brim Hat", "beret": "Beret", "cloche": "Cloche Hat", "scarf": "Headscarf", "none": "Elegant Hairstyle"}
    d = {"kind": "background", "style": "hat_profile", "subject": f"Flat Fashion Portrait Of A Woman In Profile With {names[hat]} Retro Poster",
         "motifs": ["woman", "profile", "fashion", "portrait", names[hat].lower()],
         "tags": ["woman", "profile", "fashion", "portrait", names[hat].lower(), "retro poster", "minimal", "flat illustration", "beauty", "elegant",
                  "makeup", "french style", "side view", "bold colors", "vector illustration"],
         "colors": [hot, cool, hair, b2], "bg": b1, "size_class": "large_digital", "adobe_category": 3, "ss_categories": ["People", "Beauty/Fashion"]}
    return doc, d


def shades_portrait(rng, W, H, pal=None):
    """A face from the front in a few flat shapes: big hair or a wrap, large sunglasses with a scene in the lenses, bold lips."""
    b1, b2, hot, cool, hair = rng.choice(SETS)
    skin = rng.choice(SKINS[1:])
    if luminance(b1) < 0.03:
        b1 = mix(cool, "#000000", 0.25)
    if abs(luminance(hair) - luminance(b1)) < 0.03:
        b1 = mix(cool, "#FFFFFF", 0.2)
    if abs(luminance(skin) - luminance(b1)) < 0.04:
        b1 = b2 if abs(luminance(skin) - luminance(b2)) > 0.08 else mix(cool, "#FFFFFF", 0.3)
    shadow = mix(skin, "#4A1030", 0.28)
    warm = int(hot[1:3], 16) > int(hot[5:7], 16) + 30
    lips = hot if warm else rng.choice(["#D7263D", "#C2185B", "#E8364A"])
    ink = "#15131C"
    doc = Doc(W, H, b1)
    for n in ("Background", "Figure", "Details"):
        doc.layer(n)
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    k = min(H / 14.4, W / 9.8)
    flip = rng.choice((1, -1))
    T = lambda pts: [(W / 2 + flip * x * k, H - (13 - y) * k) for x, y in pts]
    P = lambda pts: _polys([T(pts)])
    sym = lambda pts: pts + [(-x, y) for x, y in pts[::-1]]

    def put(polys, col, layer="Figure", inside=None):
        q = _clip(polys, page, AND)
        if inside is not None:
            q = _clip(q, inside, AND)
        if q:
            doc.add(layer, Shape(evenodd=True, path=_to_path(q), fill=col))
        return q
    look = rng.choice(["sun", "split", "rays", "plain", "arch"])
    soft = mix(b1, b2, 0.35)
    if look == "sun":
        put(P(_ell(0, 5.4, 5.2, 5.2)), soft, "Background")
    elif look == "split":
        put(P([(0, -30), (60, -30), (60, 40), (0, 40)]), soft, "Background")
    elif look == "rays":
        for i in range(0, 24, 2):
            a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
            put(P([(0, 5.4), (60 * math.cos(a), 5.4 + 60 * math.sin(a)), (60 * math.cos(b), 5.4 + 60 * math.sin(b))]), mix(b1, b2, 0.2), "Background")
    elif look == "arch":
        put(P([(-4.6, 14)] + _ell(0, 5.2, 4.6, 4.6, math.pi, 2 * math.pi) + [(4.6, 14)]), soft, "Background")
    hs = rng.choice(["bob", "afro", "long", "bun", "wrap", "wrap", "crop"])
    # hair behind
    if hs == "afro":
        put(P(_ell(0, 4.1, 3.75, 3.5)), hair)
    elif hs == "bob":
        put(P(sym(_curve((0, 1.2), ((2.6, 1.0), (3.2, 3.0), (3.05, 5.2)), ((3.0, 6.6), (3.5, 7.6), (3.3, 8.3)), ((2.6, 8.6), (1.8, 8.4), (0, 8.3))))), hair)
    elif hs == "long":
        put(P(sym(_curve((0, 1.2), ((2.7, 1.0), (3.2, 3.2), (2.9, 5.4)), ((2.7, 7.6), (3.9, 9.2), (3.5, 11.6)), ((3.2, 12.4), (2.4, 12.4), (0, 12.2))))), hair)
    elif hs == "bun":
        put(P(_ell(0, 1.0, 1.5, 1.25)), hair)
    # shoulders, neck, top
    tcol = rng.choice([c for c in (hot, cool, b2, hair) if c != b1 and abs(luminance(c) - luminance(skin)) > 0.05])
    body = P(sym(_curve((0, 10.6), (1.2, 10.35), ((2.6, 10.9), (4.4, 11.2), (4.7, 13.2)), (0, 13.2))))
    neck = P([(-1.05, 7.4), (1.05, 7.4), (1.12, 10.0), (1.9, 10.75), (0, 11.9), (-1.9, 10.75), (-1.12, 10.0)])
    tp = put(body, tcol)
    neck_v = rng.random() < 0.6
    put(neck if neck_v else _clip(neck, P([(-3, 6), (3, 6), (3, 10.9), (-3, 10.9)]), AND), skin)
    put(neck, shadow, inside=P(_curve((-1.2, 8.0), (1.2, 8.0), (1.2, 8.7), ((0.8, 9.6), (-0.4, 9.7), (-1.2, 9.2)))))
    pat = rng.choice(["stripes", "dots", "plain", "halves"])
    pc2 = rng.choice([c for c in (b2, hot, cool, "#FFFFFF") if c != tcol])
    vis = _clip(tp, neck if neck_v else _clip(neck, P([(-3, 6), (3, 6), (3, 10.9), (-3, 10.9)]), AND), SUB)
    if pat == "stripes":
        for i in range(8):
            put(P([(-6, 10.2 + i * 0.6), (6, 10.2 + i * 0.6), (6, 10.5 + i * 0.6), (-6, 10.5 + i * 0.6)]), pc2, inside=vis)
    elif pat == "dots":
        for i in range(-9, 10):
            for j in range(7):
                put(P(_ell(i * 0.62 + (j % 2) * 0.31, 10.4 + j * 0.5, 0.13, 0.13, n=18)), pc2, inside=vis)
    elif pat == "halves":
        put(P([(0, 9), (8, 9), (8, 14), (0, 14)]), pc2, inside=vis)
    # ears and face, with one side in soft shadow
    ears = hs in ("bun", "wrap", "crop", "afro")
    if ears:
        for s_ in (1, -1):
            put(P(_ell(s_ * 2.12, 5.35, 0.34, 0.62, tilt=s_ * 0.12)), shadow if s_ > 0 else skin)
    face = P(sym(_curve((0, 1.75), ((1.5, 1.75), (2.15, 3.0), (2.12, 4.6)), ((2.1, 6.4), (1.5, 7.6), (0.75, 8.35)), ((0.45, 8.62), (0.2, 8.68), (0, 8.68)))))
    put(face, skin)
    put(P(_curve((0.1, 1.5), (3, 1.5), (3, 9), (0.0, 9), (0.0, 8.0), ((0.55, 7.9), (0.6, 7.4), (0.25, 7.1)), ((0.05, 6.8), (0.7, 6.5), (0.5, 6.15)), ((0.25, 5.4), (0.2, 4.6), (0.35, 4.0)), ((0.6, 3.2), (0.5, 2.2), (0.1, 1.5)))), shadow, inside=face)
    # hair in front
    if hs in ("bob", "long"):
        if rng.random() < 0.5:                                 # a straight fringe
            put(P(sym(_curve((0, 1.2), ((2.3, 1.0), (2.75, 2.8), (2.75, 5.2)), (2.05, 6.4 if hs == "bob" else 5.8), ((2.15, 5.0), (2.05, 4.2), (1.95, 3.55)), ((1.2, 3.75), (0.6, 3.8), (0, 3.8))))), hair)
        else:                                                  # a side parting
            for s_ in (1, -1):
                put(P([(s_ * x if s_ > 0 else s_ * x, y) for x, y in _curve((-0.5 * s_, 1.2), ((1.6, 0.9), (2.75, 2.4), (2.75, 5.2)), (2.05, 6.6), ((2.25, 4.6), (1.9, 3.2), (-0.5 * s_, 1.75)))]), hair)
    elif hs == "bun" or hs == "crop":
        put(P(sym(_curve((0, 1.35), ((1.6, 1.3), (2.4, 2.4), (2.3, 4.7)), ((2.05, 4.0), (1.9, 3.3), (1.45, 2.9)), ((1.0, 2.6), (0.5, 2.5), (0, 2.5))))), hair)
    elif hs == "afro":
        put(P(sym(_curve((0, 1.1), ((1.9, 1.1), (2.6, 2.6), (2.35, 4.6)), ((2.0, 3.6), (1.5, 2.9), (0, 2.85))))), hair)
    else:                                                      # a head wrap with folds and a knot
        wcol = hot if hot != tcol else cool
        put(P(_ell(0.0, 0.15, 1.15, 0.8)), mix(wcol, "#000000", 0.18))
        wrap = put(P(sym(_curve((0, -0.1), ((1.9, -0.2), (2.9, 1.4), (2.4, 3.9)), ((1.7, 3.1), (0.9, 2.75), (0, 2.75))))), wcol)
        w2 = rng.choice([c for c in (b2, cool, "#F7C548") if c != wcol])
        for i in range(5):
            x = -2.6 + i * 1.15
            put(P(_curve((x, 3.9), ((x + 0.4, 2.2), (x * 0.4 + 0.4, 0.9), (x * 0.2 + 0.2, -0.3)), (x * 0.2 + 0.42, -0.3), ((x * 0.4 + 0.8, 0.9), (x + 0.95, 2.2), (x + 0.5, 3.9)))), w2, inside=wrap)
    D = "Details"
    # nose and lips
    put(P(_curve((-0.42, 6.2), ((-0.3, 6.02), (-0.18, 6.1), (-0.1, 6.22)), ((-0.2, 6.3), (-0.34, 6.3), (-0.42, 6.2)))), mix(shadow, "#2A0A18", 0.45), D)
    put(P(_curve((0.42, 6.2), ((0.3, 6.02), (0.18, 6.1), (0.1, 6.22)), ((0.2, 6.3), (0.34, 6.3), (0.42, 6.2)))), mix(shadow, "#2A0A18", 0.6), D)
    up = sym(_curve((0, 6.98), ((0.12, 6.86), (0.28, 6.82), (0.42, 6.9)), ((0.62, 7.0), (0.8, 7.14), (0.98, 7.22)), ((0.6, 7.24), (0.3, 7.28), (0, 7.3))))
    lo = sym(_curve((0, 7.3), ((0.3, 7.28), (0.6, 7.24), (0.98, 7.22)), ((0.72, 7.62), (0.4, 7.78), (0, 7.78))))
    put(P(up), mix(lips, "#000000", 0.2), D)
    put(P(lo), lips, D)
    put(P(_ell(-0.3, 7.5, 0.2, 0.06, n=20)), mix(lips, "#FFFFFF", 0.55), D)
    if rng.random() < 0.5:
        for s_ in (1, -1):
            put(P(_ell(s_ * 1.32, 6.35, 0.42, 0.32, n=30)), mix(shadow if s_ > 0 else skin, lips, 0.28), D, inside=face)
    # sunglasses: a frame, lenses with a scene, a glint
    shape = rng.choice(["round", "cat", "square", "heart"])
    lens = {"round": _ell(1.12, 4.72, 0.98, 0.98),
            "cat": _curve((0.3, 4.35), ((0.9, 4.0), (1.7, 3.85), (2.35, 3.55)), ((2.4, 4.6), (1.9, 5.45), (1.2, 5.45)), ((0.6, 5.45), (0.25, 5.0), (0.3, 4.35))),
            "square": _curve((0.32, 3.95), ((1.0, 3.82), (1.6, 3.82), (2.2, 3.92)), ((2.3, 4.8), (2.15, 5.55), (1.5, 5.6)), ((0.8, 5.65), (0.35, 5.4), (0.32, 3.95))),
            "heart": [(1.15 + 0.066 * 16 * math.sin(t) ** 3, 4.72 - 0.066 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [i / 60 * 2 * math.pi for i in range(60)]]}[shape]
    fr = rng.choice([ink, ink, hot, "#FFFFFF" if luminance(skin) < 0.5 else ink])
    lensc = rng.choice(["sunset", "stripes", "plain", "sunset"])
    grow = pc.PyclipperOffset()
    both = P(lens) + P([(-x, y) for x, y in lens])
    grow.AddPaths(both, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    rim = grow.Execute(0.15 * k * 100)
    put(rim, fr, D)
    put(P([(-0.45, 4.3), (0.45, 4.3), (0.45, 4.52), (-0.45, 4.52)]), fr, D)
    if hs not in ("bob", "long"):
        for s_ in (1, -1):
            put(P([(s_ * 1.9, 4.2), (s_ * 2.3, 4.35), (s_ * 2.3, 4.62), (s_ * 1.9, 4.5)]), fr, D)
    g = [cool, mix(cool, hot, 0.5), hot, "#FFB347", "#FFE29A"] if lensc == "sunset" else [mix(ink, cool, 0.55), mix(ink, cool, 0.35), mix(ink, cool, 0.2), ink]
    for s_ in (1, -1):
        L = P([(s_ * x, y) for x, y in lens])
        if lensc == "stripes":
            put(L, b2, D)
            for i in range(8):
                put(P([(-3, 3.5 + i * 0.36), (3, 3.5 + i * 0.36), (3, 3.68 + i * 0.36), (-3, 3.68 + i * 0.36)]), hot if luminance(b2) > 0.4 else ink, D, inside=L)
        else:
            for i, c in enumerate(g):
                y0, y1 = 3.4 + 2.4 * i / len(g), 3.4 + 2.4 * (i + 1) / len(g) + (3 if i == len(g) - 1 else 0)
                put(P([(-4, y0 - (1 if i == 0 else 0)), (4, y0 - (1 if i == 0 else 0)), (4, y1), (-4, y1)]), c, D, inside=L)
            if lensc == "sunset":
                put(P(_ell(s_ * 1.12, 4.95, 0.42, 0.42)), "#FFF4D0", D, inside=L)
                put(P([(-4, 5.05), (4, 5.05), (4, 7), (-4, 7)]), mix(cool, ink, 0.55), D, inside=L)
        put(P([(s_ * 1.12 - 0.62, 3.4), (s_ * 1.12 - 0.34, 3.4), (s_ * 1.12 - 1.1, 6.0), (s_ * 1.12 - 1.38, 6.0)]), mix("#FFFFFF", cool, 0.35), D, inside=L)
    if shape != "cat" and hs not in ("bob", "long") or rng.random() < 0.3:     # brows over the frame
        for s_ in (1, -1):
            put(P([(s_ * x, y) for x, y in _curve((0.45, 3.5), ((0.95, 3.05), (1.5, 3.0), (1.95, 3.35)), ((1.5, 3.2), (0.95, 3.28), (0.45, 3.5)))]), hair, D, inside=face)
    if ears or hs == "bob":
        e = rng.choice(["hoop", "ball", "tri", "stack"])
        ec = rng.choice([c for c in (cool, "#F7C548", hot, b2) if abs(luminance(c) - luminance(hair)) > 0.05])
        for s_ in (1, -1):
            x = s_ * 2.3
            if e == "hoop":
                put(_clip(P(_ell(x, 7.0, 0.8, 0.8)), P(_ell(x, 7.0, 0.6, 0.6)), SUB), ec, D)
            elif e == "ball":
                put(P(_ell(x, 6.45, 0.36, 0.36, n=36)), ec, D)
            elif e == "tri":
                put(P([(x, 6.1), (x + 0.5, 7.4), (x - 0.5, 7.4)]), ec, D)
            else:
                for i, r in enumerate((0.2, 0.3, 0.42)):
                    put(P(_ell(x, 6.2 + i * 0.55 + r * 0.3, r, r, n=30)), [ec, "#FFFFFF", ec][i], D)
    names = {"bob": "Bob Hair", "afro": "Afro Hair", "long": "Long Hair", "bun": "Top Bun", "wrap": "Colorful Head Wrap", "crop": "Short Hair"}
    d = {"kind": "background", "style": "shades_portrait", "subject": f"Flat Portrait Of A Woman With {names[hs]} In Big Sunglasses Pop Art Poster",
         "motifs": ["woman", "sunglasses", "fashion", "portrait", names[hs].lower()],
         "tags": ["woman", "sunglasses", "fashion", "portrait", names[hs].lower(), "pop art", "poster", "summer", "minimal", "flat illustration", "beauty",
                  "red lips", "retro", "bold colors", "vector illustration"],
         "colors": [hot, cool, hair, b2], "bg": b1, "size_class": "large_digital", "adobe_category": 3, "ss_categories": ["People", "Beauty/Fashion"]}
    return doc, d


GENERATORS = {"hat_profile": hat_profile, "shades_portrait": shades_portrait}
