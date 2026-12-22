"""Flat fashion profile portraits (attached to the Character styles category): a face in profile built from a few big
flat shapes, with a hat or hairdo, eyeshadow, lips, an earring and a patterned top. Drawn from scratch; every part varies."""
import math

import pyclipper as pc

from . import retro3d  # noqa: F401  (loads first: overprint is attached at its end)
from .core import Doc, Shape, luminance, mix
from .overprint import _clip, _polys, _to_path, _union

STYLES = {"hat_profile": "Flat fashion profile portraits"}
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


GENERATORS = {"hat_profile": hat_profile}
