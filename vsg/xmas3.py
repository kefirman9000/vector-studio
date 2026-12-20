"""More Christmas element sets, from the formats that fill the stock sites' Christmas pages each December:
  gingerbread    - a set of iced gingerbread cookies: man, star, heart, tree, mitten, house, snowflake...
  knit_sweater   - a seamless ugly-sweater knit pattern: V stitches in bands of trees, snowflakes, hearts and zigzags
  snowflake_set  - a collection of twelve different geometric snowflakes
All drawn from scratch with simple geometry.
"""
import math

from .core import Doc, Shape, rect, circle, polygon, smooth_open, star
from .xmas2 import _info
from . import people as _P

def _rp(rings):
    return _P._rings_path(rings)


def _ell(cx, cy, rx, ry, n=48, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + math.cos(t) * rx * c - math.sin(t) * ry * s, cy + math.cos(t) * rx * s + math.sin(t) * ry * c)
            for t in [math.tau * i / n for i in range(n)]]


def _cap(a, b, r, n=10):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = []
    for i in range(n + 1):
        t = ang - math.pi / 2 + math.pi * i / n
        pts.append((b[0] + math.cos(t) * r, b[1] + math.sin(t) * r))
    for i in range(n + 1):
        t = ang + math.pi / 2 + math.pi * i / n
        pts.append((a[0] + math.cos(t) * r, a[1] + math.sin(t) * r))
    return pts


def _heart(cx, cy, s, n=80):
    return [(cx + s * 16 * math.sin(t) ** 3 / 17, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
            for t in [math.tau * j / n for j in range(n)]]


# ---------------------------------------------------------------- gingerbread cookies
GINGER = [("#FBF3E6", "#B5713D", "#FFFFFF", "#D62839"), ("#2E1F1A", "#C27C44", "#FFFFFF", "#E63946"),
          ("#E9F1F2", "#A9653A", "#FFFFFF", "#2A9D8F"), ("#F7E1D7", "#B86F3C", "#FFFFFF", "#C1121F")]


def gingerbread(rng, W, H, pal=None):
    bg, dough, icing, cand = rng.choice(GINGER)
    doc = Doc(W, H, bg)
    nx, ny = 4, 3
    cw, ch = W / nx, H / ny
    kinds = ["man", "star", "heart", "tree", "mitten", "house", "snowflake", "circle", "woman", "bell", "stocking", "man"]
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        s = min(cw, ch) * 0.38
        k = kinds[i]
        if k in ("man", "woman"):
            parts = _ginger_man(cx, cy, s, k == "woman")
        elif k == "star":
            parts = _P._offset([_pts(star(cx, cy, s * 0.88, s * 0.42, 5))], s * 0.08)      # rounded points, as a cutter leaves them
        elif k == "heart":
            parts = [_heart(cx, cy + s * 0.05, s * 0.95)]
        elif k == "tree":
            parts = [[(cx, cy - s * 0.95), (cx + s * 0.55, cy - s * 0.25), (cx + s * 0.3, cy - s * 0.25), (cx + s * 0.75, cy + s * 0.45),
                      (cx + s * 0.12, cy + s * 0.45), (cx + s * 0.12, cy + s * 0.85), (cx - s * 0.12, cy + s * 0.85), (cx - s * 0.12, cy + s * 0.45),
                      (cx - s * 0.75, cy + s * 0.45), (cx - s * 0.3, cy - s * 0.25), (cx - s * 0.55, cy - s * 0.25)]]
        elif k == "mitten":
            parts = [_cap((cx + s * 0.05, cy + s * 0.3), (cx + s * 0.05, cy - s * 0.45), s * 0.42),
                     _cap((cx - s * 0.35, cy + s * 0.1), (cx - s * 0.6, cy - s * 0.3), s * 0.17),
                     [(cx - s * 0.38, cy + s * 0.5), (cx + s * 0.48, cy + s * 0.5), (cx + s * 0.48, cy + s * 0.9), (cx - s * 0.38, cy + s * 0.9)]]
        elif k == "house":
            parts = [[(cx - s * 0.65, cy - s * 0.1), (cx, cy - s * 0.8), (cx + s * 0.65, cy - s * 0.1), (cx + s * 0.55, cy - s * 0.1),
                      (cx + s * 0.55, cy + s * 0.85), (cx - s * 0.55, cy + s * 0.85), (cx - s * 0.55, cy - s * 0.1)]]
        elif k == "snowflake":
            parts = [_cap((cx + math.cos(a) * s * 0.85, cy + math.sin(a) * s * 0.85), (cx - math.cos(a) * s * 0.85, cy - math.sin(a) * s * 0.85), s * 0.2)
                     for a in [math.pi / 6 + math.pi * j / 3 for j in range(3)]]
        elif k == "circle":
            parts = [[(cx + math.cos(t) * s * (0.85 + 0.05 * math.cos(12 * t)), cy + math.sin(t) * s * (0.85 + 0.05 * math.cos(12 * t)))
                      for t in [math.tau * j / 120 for j in range(120)]]]
        elif k == "bell":
            parts = [[(cx - s * 0.75, cy + s * 0.6)] + [(cx + math.cos(t) * s * 0.45, cy - s * 0.25 + math.sin(t) * s * 0.55) for t in [math.pi * (1 + j / 20) for j in range(21)]]
                     + [(cx + s * 0.75, cy + s * 0.6)], _ell(cx, cy + s * 0.7, s * 0.16, s * 0.16), _ell(cx, cy - s * 0.85, s * 0.12, s * 0.12)]
        else:  # stocking
            parts = [_cap((cx - s * 0.05, cy - s * 0.65), (cx - s * 0.05, cy + s * 0.35), s * 0.3),
                     _cap((cx - s * 0.05, cy + s * 0.45), (cx + s * 0.5, cy + s * 0.55), s * 0.3),
                     [(cx - s * 0.42, cy - s * 0.95), (cx + s * 0.32, cy - s * 0.95), (cx + s * 0.32, cy - s * 0.6), (cx - s * 0.42, cy - s * 0.6)]]
        cookie = _P._clip(parts, [], "or")
        if not cookie:
            continue
        doc.add("Cookies", Shape(_rp([[(p[0] + s * 0.04, p[1] + s * 0.06) for p in r] for r in cookie]), fill=_shade(dough, 0.72)))
        # baked look: the edge a shade darker than the middle
        doc.add("Cookies", Shape(_rp(cookie), fill=_shade(dough, 0.88)))
        doc.add("Cookies", Shape(_rp(_P._offset(cookie, -s * 0.05) or cookie), fill=dough))
        inner = _P._offset(cookie, -s * 0.1) if k not in ("man", "woman") else []
        # icing: a wavy line just inside the edge (the men get cuffs, a face and buttons instead)
        for r in inner:
            n = len(r)
            if n < 6:
                continue
            wav = []
            for j in range(n):
                wav.append(r[j])
            doc.add("Icing", Shape(polygon(_wiggle(wav, s * 0.035, s * 0.12)), stroke=icing, width=s * 0.05, join="round"))
        if k in ("man", "woman"):
            _ginger_icing(doc, rng, cx, cy, s, icing, cand, k == "woman", outline=rng.random() < 0.4, cookie=cookie)
        elif k in ("heart", "circle", "star", "bell"):
            doc.add("Icing", Shape(circle(cx, cy + (s * 0.1 if k == "bell" else 0), s * 0.12), fill=cand))
        elif k == "tree":
            for (dx, dy) in [(-0.25, 0.25), (0.2, 0.2), (0, -0.2), (0.08, 0.45), (-0.1, -0.5)]:
                doc.add("Icing", Shape(circle(cx + dx * s, cy + dy * s, s * 0.06), fill=cand))
        elif k == "house":
            doc.add("Icing", Shape(rect(cx - s * 0.12, cy + s * 0.4, s * 0.24, s * 0.35), stroke=icing, width=s * 0.04))
            for sd in (-1, 1):
                doc.add("Icing", Shape(rect(cx + sd * s * 0.3 - s * 0.1, cy, s * 0.2, s * 0.2), fill=cand))
        elif k == "mitten":
            doc.add("Icing", Shape(_rp([_heart(cx + s * 0.05, cy - s * 0.1, s * 0.22)]), fill=cand))
    title = "Christmas Gingerbread Cookies Set with White Icing: Gingerbread Man, Star, Heart, Tree, Mitten, House and Snowflake"
    return doc, _info("gingerbread", "Christmas Gingerbread Cookies Set", ["gingerbread", "christmas cookies", "icing"],
                      ["gingerbread", "cookie", "gingerbread man", "baking", "icing", "sweets", "biscuit", "dessert", "homemade",
                       "set", "food"], [dough, icing, cand], bg, title, ["Christmas Gingerbread Cookies Set", "Gingerbread Cookies"],
                      "A set of twelve iced Christmas gingerbread cookies.", kind="ornament")


def _gm_joints(cx, cy, s, pose=None):
    """Joint positions of a gingerbread man. pose: arm and leg angles in degrees from straight out / straight down,
    plus a tilt of the whole cookie. None = the classic cutter pose (arms a little down, legs apart)."""
    p = {"arm_l": 18, "arm_r": 18, "leg_l": 22, "leg_r": 22, "tilt": 0.0}
    if pose:
        p.update(pose)
    t = math.radians(p["tilt"])
    ct, st = math.cos(t), math.sin(t)
    R = lambda x, y: (cx + (x * ct - y * st) * s, cy + (x * st + y * ct) * s)
    j = {"head": R(0, -0.56), "neck": R(0, -0.3), "body": R(0, 0.06)}
    for side, sd in (("l", -1), ("r", 1)):
        sh = (sd * 0.24, -0.18)
        a = math.radians(p["arm_" + side])            # 0 = straight out, positive = down
        hand = (sh[0] + sd * math.cos(a) * 0.52, sh[1] + math.sin(a) * 0.52)
        hip = (sd * 0.17, 0.34)
        lg = math.radians(p["leg_" + side])           # 0 = straight down, positive = outwards
        foot = (hip[0] + sd * math.sin(lg) * 0.52, hip[1] + math.cos(lg) * 0.52)
        j["sh_" + side], j["hand_" + side] = R(*sh), R(*hand)
        j["hip_" + side], j["foot_" + side] = R(*hip), R(*foot)
    j["_tilt"] = t
    return j


def _ginger_man(cx, cy, s, woman=False, pose=None):
    """A cookie-cutter gingerbread man: a round head on a short neck, a chunky body, short thick arms and legs
    with round hands and feet, every inside corner softly rounded."""
    j = _gm_joints(cx, cy, s, pose)
    parts = [_ell(j["head"][0], j["head"][1], s * 0.3, s * 0.3),
             _cap(j["head"], j["neck"], s * 0.17),
             _ell(j["body"][0], j["body"][1], s * 0.31, s * 0.4, rot=j["_tilt"])]
    for side in ("l", "r"):
        parts.append(_cap(j["sh_" + side], j["hand_" + side], s * 0.16))
        parts.append(_ell(j["hand_" + side][0], j["hand_" + side][1], s * 0.18, s * 0.18))
        parts.append(_cap(j["hip_" + side], j["foot_" + side], s * 0.18))
        parts.append(_ell(j["foot_" + side][0], j["foot_" + side][1], s * 0.2, s * 0.2))
    if woman:                                         # a flared skirt
        b = j["body"]
        parts.append([(b[0] - s * 0.28, b[1]), (b[0] + s * 0.28, b[1]), (b[0] + s * 0.52, b[1] + s * 0.5), (b[0] - s * 0.52, b[1] + s * 0.5)])
    body = _P._clip(parts, [], "or")
    return _P._offset(_P._offset(body, s * 0.06) or body, -s * 0.06) or body


def _zig(doc, a, b, n, amp, col, w):
    """A zigzag of icing from a to b, n peaks, amp high, across a limb."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    nx_, ny_ = -dy / L, dx / L
    pts = [(a[0] + dx * j / (2 * n) + nx_ * (amp if j % 2 else -amp), a[1] + dy * j / (2 * n) + ny_ * (amp if j % 2 else -amp))
           for j in range(2 * n + 1)]
    doc.add("Icing", Shape(polygon(pts, closed=False), stroke=col, width=w, cap="round", join="round"))


def _ginger_icing(doc, rng, cx, cy, s, icing, cand, woman, pose=None, outline=None, cookie=None):
    w = s * 0.045
    j = _gm_joints(cx, cy, s, pose)
    hx, hy = j["head"]
    if outline and cookie:                            # a wavy line of icing just inside the edge
        for r in _P._offset(cookie, -s * 0.07):
            if len(r) > 6:
                doc.add("Icing", Shape(polygon(_wiggle(r, s * 0.025, s * 0.1)), stroke=icing, width=w * 0.8, join="round"))
    # face: two eyes and a smile
    for sd in (-1, 1):
        doc.add("Icing", Shape(circle(hx + sd * s * 0.11, hy - s * 0.04, s * 0.05), fill=icing))
    doc.add("Icing", Shape(smooth_open([(hx - s * 0.13, hy + s * 0.08), (hx, hy + s * 0.16), (hx + s * 0.13, hy + s * 0.08)]),
                           stroke=icing, width=w, cap="round"))
    if rng.random() < 0.5:
        for sd in (-1, 1):
            doc.add("Icing", Shape(circle(hx + sd * s * 0.2, hy + s * 0.06, s * 0.035), fill=cand))
    if not outline:
        # zigzag cuffs across both wrists and both ankles
        for side in ("l", "r"):
            for (a_, b_, rad) in (("sh_" + side, "hand_" + side, 0.16), ("hip_" + side, "foot_" + side, 0.18)):
                A, B = j[a_], j[b_]
                t = 0.62
                px_, py_ = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t
                dx, dy = B[0] - A[0], B[1] - A[1]
                L = math.hypot(dx, dy) or 1.0
                nx_, ny_ = -dy / L, dx / L
                half = rad * s * 0.85
                _zig(doc, (px_ - nx_ * half, py_ - ny_ * half), (px_ + nx_ * half, py_ + ny_ * half), 3, s * 0.04, icing, w)
    bx, by = j["body"]
    if woman:
        doc.add("Icing", Shape(_rp([_heart(bx, by - s * 0.08, s * 0.14)]), fill=cand))
        pts = [(bx - s * 0.46 + s * 0.92 * q / 16, by + s * 0.44 + (s * 0.035 if q % 2 else -s * 0.035)) for q in range(17)]
        doc.add("Icing", Shape(smooth_open(pts), stroke=icing, width=w, cap="round"))
    else:
        if rng.random() < 0.6:                        # a bow tie under the chin
            nx, ny = j["neck"]
            for sd in (-1, 1):
                doc.add("Icing", Shape(polygon([(nx, ny + s * 0.02), (nx + sd * s * 0.12, ny - s * 0.05), (nx + sd * s * 0.12, ny + s * 0.09)]), fill=cand))
            doc.add("Icing", Shape(circle(nx, ny + s * 0.02, s * 0.035), fill=icing))
        for q in range(3):
            c = [cand, icing, cand][q] if rng.random() < 0.5 else icing
            doc.add("Icing", Shape(circle(bx, by - s * 0.08 + q * s * 0.15, s * 0.055), fill=c))


def _pts(path):
    return [(c[1], c[2]) for c in path.cmds if c[0] in ("M", "L")]


def _wiggle(ring, amp, period):
    """A closed ring resampled with a small sideways wave, like piped icing."""
    n = len(ring)
    pts, acc = [], 0.0
    for j in range(n):
        a, b = ring[j], ring[(j + 1) % n]
        seg = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-9
        nx_, ny_ = -(b[1] - a[1]) / seg, (b[0] - a[0]) / seg
        steps = max(1, int(seg / (period / 4)))
        for t in range(steps):
            f = t / steps
            w = math.sin((acc + seg * f) / period * math.tau) * amp
            pts.append((a[0] + (b[0] - a[0]) * f + nx_ * w, a[1] + (b[1] - a[1]) * f + ny_ * w))
        acc += seg
    return pts


def _shade(hx, f):
    r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


# ---------------------------------------------------------------- ugly sweater knit pattern (seamless)
KNIT = [("#B3121F", "#FFFFFF", "#1F6B3A"), ("#1F3B2D", "#F2E8D5", "#C8102E"), ("#1D3557", "#FFFFFF", "#E63946"),
        ("#F2E8D5", "#C8102E", "#1F6B3A"), ("#2E4A62", "#F6EFE3", "#D4A84B")]

# 12-wide motifs, '1' = light, '2' = accent, '.' = ground
_TREE = [".....1......", "....111.....", "...11111....", "....111.....", "...11111....", "..1111111...", ".111111111..",
         ".....2......"]
_FLAKE = ["....1.1.....", ".1...1...1..", "..1.111.1...", "...11211....", "111121211...", "...11211....", "..1.111.1...",
          ".1...1...1..", "....1.1....."]
_HEART = ["............", "..11...11...", ".1111.1111..", ".111111111..", "..1111111...", "...11111....", "....111.....",
          ".....1......"]
_DEER = ["..1.1.......", "...1........", "...11.......", "....1111111.", "....1111111.", "....1.....1.", "....1.....1."]
_ZIG = ["1.....1.....", ".1...1.1...1", "..1.1...1.1.", "...1.....1.."]
_DOTS = ["1..2..1..2..", "............"]
_BAND = ["222222222222"]


def knit_sweater(rng, W, H, pal=None):
    ground, light, acc = rng.choice(KNIT)
    doc = Doc(W, H, ground)
    bands = [_BAND, ["." * 12], _ZIG, ["." * 12], rng.choice([_TREE, _DEER]), ["." * 12], _DOTS, _BAND, ["." * 12],
             rng.choice([_FLAKE, _HEART]), ["." * 12], _ZIG, ["." * 12]]
    rows = [r for b in bands for r in b]
    R = len(rows)
    reps = rng.choice([4, 5, 6])                      # motif repeats across
    C = 12 * reps
    cw = W / C
    chh = H / R
    col_of = {".": ground, "1": light, "2": acc}
    # stitches: each cell is a V of two slanted petals
    for ri, row in enumerate(rows):
        y = ri * chh
        for ci in range(C):
            ch_ = row[ci % 12]
            c = col_of[ch_]
            x = ci * cw
            for sd in (-1, 1):
                xa = x + cw / 2
                pts = [(xa, y + chh * 1.0), (xa + sd * cw * 0.03, y + chh * 0.45), (xa + sd * cw * 0.36, y + chh * 0.0),
                       (xa + sd * cw * 0.5, y + chh * 0.12), (xa + sd * cw * 0.5, y + chh * 0.55), (xa + sd * cw * 0.12, y + chh * 1.02)]
                doc.add("Knit", Shape(polygon(pts), fill=c if ch_ != "." else _shade(ground, 0.9)))
    title = "Ugly Christmas Sweater Seamless Knitted Pattern with Trees, Snowflakes, Deer and Zigzag, Nordic Knit Texture"
    return doc, _info("knit_sweater", "Ugly Christmas Sweater Knitted Pattern", ["ugly sweater", "knitted pattern", "nordic"],
                      ["ugly sweater", "knit", "knitted", "sweater", "jumper", "nordic", "fair isle", "seamless pattern", "texture",
                       "wool", "cozy", "pixel"], [ground, light, acc], ground, title,
                      ["Ugly Christmas Sweater Knit Pattern", "Christmas Knitted Seamless Pattern"],
                      "A seamless knitted ugly Christmas sweater pattern with bands of motifs.", kind="background") | {"repeats": (reps, 1)}


# ---------------------------------------------------------------- snowflake collection
FLAKE = [("#0F2A44", "#FFFFFF", "#9FD3F2"), ("#FFFFFF", "#2E6FA8", "#9FC5E8"), ("#123524", "#D4AF37", "#F2E8D5"),
         ("#DCEFF7", "#1D4E89", "#FFFFFF"), ("#B3121F", "#FFFFFF", "#F2D6A2")]


def _flake(doc, rng, cx, cy, r, col, lw):
    """A six-fold snowflake from one randomly designed arm, rotated six times."""
    branches = []
    for _ in range(rng.choice([1, 2, 3])):
        branches.append((rng.uniform(0.3, 0.8), rng.uniform(0.15, 0.4), rng.choice([math.pi / 3, math.pi / 4])))
    tip = rng.choice(["round", "diamond", "fork", "none"])
    center = rng.choice(["hex", "ring", "dot", "star"])
    for j in range(6):
        a = math.tau * j / 6 - math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        e = (cx + ca * r, cy + sa * r)
        doc.add("Flakes", Shape(polygon([(cx, cy), e], closed=False), stroke=col, width=lw, cap="round"))
        for (t, ln, ang) in branches:
            m = (cx + ca * r * t, cy + sa * r * t)
            for sd in (-1, 1):
                b = a + sd * ang
                doc.add("Flakes", Shape(polygon([m, (m[0] + math.cos(b) * r * ln, m[1] + math.sin(b) * r * ln)], closed=False),
                                        stroke=col, width=lw * 0.85, cap="round"))
        if tip == "round":
            doc.add("Flakes", Shape(circle(e[0], e[1], lw * 1.3), fill=col))
        elif tip == "diamond":
            q = r * 0.12
            doc.add("Flakes", Shape(polygon([(e[0] + ca * q, e[1] + sa * q), (e[0] - sa * q * 0.6, e[1] + ca * q * 0.6),
                                             (e[0] - ca * q, e[1] - sa * q), (e[0] + sa * q * 0.6, e[1] - ca * q * 0.6)]), fill=col))
        elif tip == "fork":
            m = (cx + ca * r * 0.88, cy + sa * r * 0.88)
            for sd in (-1, 1):
                b = a + sd * math.pi / 5
                doc.add("Flakes", Shape(polygon([m, (m[0] + math.cos(b) * r * 0.16, m[1] + math.sin(b) * r * 0.16)], closed=False),
                                        stroke=col, width=lw * 0.8, cap="round"))
    if center == "hex":
        doc.add("Flakes", Shape(polygon([(cx + math.cos(math.tau * j / 6) * r * 0.2, cy + math.sin(math.tau * j / 6) * r * 0.2) for j in range(6)]),
                                stroke=col, width=lw * 0.8, join="round"))
    elif center == "ring":
        doc.add("Flakes", Shape(circle(cx, cy, r * 0.18), stroke=col, width=lw * 0.8))
    elif center == "dot":
        doc.add("Flakes", Shape(circle(cx, cy, r * 0.1), fill=col))
    else:
        doc.add("Flakes", Shape(star(cx, cy, r * 0.25, r * 0.1, 6), fill=col))


def snowflake_set(rng, W, H, pal=None):
    bg, c1, c2 = rng.choice(FLAKE)
    doc = Doc(W, H, bg)
    nx, ny = 4, 3
    cw, ch = W / nx, H / ny
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        r = min(cw, ch) * 0.36
        _flake(doc, rng, cx, cy, r, c1 if i % 3 else c2, r * rng.choice([0.06, 0.08, 0.1]))
    title = "Snowflakes Collection, Set of Twelve Different Geometric Snowflake Icons for Christmas and Winter Design"
    return doc, _info("snowflake_set", "Snowflakes Collection", ["snowflake", "winter", "snow"],
                      ["snowflake", "snowflakes", "snow", "winter", "frost", "ice", "crystal", "cold", "icon", "set",
                       "decoration", "geometric"], [c1, c2], bg, title, ["Snowflakes Collection", "Set of Twelve Snowflakes"],
                      "A collection of twelve different geometric snowflakes.", kind="ornament")


STYLES = {"gingerbread": "Iced gingerbread cookies set", "knit_sweater": "Ugly sweater knitted pattern (seamless)",
          "snowflake_set": "Snowflake collection (twelve designs)"}
GENERATORS = {"gingerbread": gingerbread, "knit_sweater": knit_sweater, "snowflake_set": snowflake_set}


# ---------------------------------------------------------------- dancing gingerbread crowd (seamless, pop-art style)
DANCE_POSES = [
    {"arm_l": -40, "arm_r": -40, "leg_l": 25, "leg_r": 25},              # both arms up
    {"arm_l": -45, "arm_r": 40, "leg_l": 15, "leg_r": 35, "tilt": -12},  # waving
    {"arm_l": -35, "arm_r": -35, "leg_l": 45, "leg_r": 45},              # star jump
    {"arm_l": 10, "arm_r": -45, "leg_l": 10, "leg_r": 70, "tilt": 15},   # kick
    {"arm_l": 65, "arm_r": 65, "leg_l": 20, "leg_r": 20},                # hands on hips
    {"arm_l": -42, "arm_r": 30, "leg_l": 60, "leg_r": 5, "tilt": -20},   # dance step
    {"arm_l": 0, "arm_r": 0, "leg_l": 30, "leg_r": 30, "tilt": 25},      # tumbling
    {"arm_l": -48, "arm_r": -20, "leg_l": 35, "leg_r": 10, "tilt": 8},
]
DANCE_BG = [("#C8102E", "#FFFFFF", "#1F6B3A"), ("#1F6B3A", "#FFFFFF", "#C8102E"), ("#F6E7D2", "#5A3A22", "#C8102E"),
            ("#F7C6D0", "#FFFFFF", "#C8102E"), ("#1D3557", "#FFFFFF", "#E63946"), ("#7FC8F8", "#FFFFFF", "#C8102E")]


def _ticks(doc, x, y, ang, s, col, w):
    """Three short parallel dashes pointing away from the figure at angle ang, like the pop-art dancers' motion lines."""
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = -sa, ca
    for q, ln in ((-1, 0.14), (0, 0.19), (1, 0.14)):
        ox, oy = x + px * q * s * 0.1, y + py * q * s * 0.1
        doc.add("Ticks", Shape(polygon([(ox, oy), (ox + ca * s * ln, oy + sa * s * ln)], closed=False), stroke=col, width=w, cap="round"))


def gingerbread_dance(rng, W, H, pal=None):
    bg, tick_c, cand = rng.choice(DANCE_BG)
    doc = Doc(W, H, bg)
    doughs = ["#B5713D", "#C27C44", "#A9653A", "#BE7A48"]
    icing = "#FFFFFF"
    nx = rng.choice([4, 5])
    cw = W / nx
    ny = max(2, round(H / cw))
    chh = H / ny
    s = min(cw, chh) * 0.4
    figs = []
    for r in range(ny):
        for c in range(nx):
            x = (c + 0.5 + (0.5 if r % 2 else 0.0)) * cw + rng.uniform(-0.08, 0.08) * cw
            y = (r + 0.5) * chh + rng.uniform(-0.08, 0.08) * chh
            pose = dict(rng.choice(DANCE_POSES))
            pose["tilt"] = pose.get("tilt", 0) + rng.uniform(-10, 10)
            if rng.random() < 0.5:                    # mirror
                pose["arm_l"], pose["arm_r"] = pose["arm_r"], pose["arm_l"]
                pose["leg_l"], pose["leg_r"] = pose["leg_r"], pose["leg_l"]
                pose["tilt"] = -pose["tilt"]
            figs.append((x, y, pose, rng.choice(doughs), rng.random() < 0.25, rng.random()))
    # draw each figure, plus wrapped copies where it crosses an edge, so the tile repeats seamlessly
    for (x, y, pose, dough, woman, seed) in figs:
        for ox in (-W, 0, W):
            for oy in (-H, 0, H):
                X, Y = x + ox, y + oy
                if X < -s * 1.5 or X > W + s * 1.5 or Y < -s * 1.5 or Y > H + s * 1.5:
                    continue
                r2 = __import__("random").Random(seed)
                cookie = _ginger_man(X, Y, s, woman, pose)
                doc.add("Cookies", Shape(_rp([[(p[0] + s * 0.05, p[1] + s * 0.07) for p in rr] for rr in cookie]), fill=_shade(bg, 0.8)))
                doc.add("Cookies", Shape(_rp(cookie), fill=_shade(dough, 0.88)))
                doc.add("Cookies", Shape(_rp(_P._offset(cookie, -s * 0.05) or cookie), fill=dough))
                _ginger_icing(doc, r2, X, Y, s, icing, cand, woman, pose, outline=r2.random() < 0.3, cookie=cookie)
                j = _gm_joints(X, Y, s, pose)
                for limb in r2.sample(["hand_l", "hand_r", "foot_l", "foot_r", "head"], 3):
                    px_, py_ = j[limb]
                    a = math.atan2(py_ - Y, px_ - X)
                    _ticks(doc, px_ + math.cos(a) * s * 0.22, py_ + math.sin(a) * s * 0.22, a, s, tick_c, s * 0.045)
    title = "Seamless Pattern of Dancing Gingerbread Men with Motion Lines, Fun Pop Art Christmas Cookie Background"
    return doc, _info("gingerbread_dance", "Dancing Gingerbread Men Pattern", ["gingerbread man", "seamless pattern", "dancing"],
                      ["gingerbread", "gingerbread man", "dancing", "party", "fun", "pop art", "cookie", "seamless pattern",
                       "wrapping paper", "festive", "cute", "characters"], [cand, tick_c], bg, title,
                      ["Dancing Gingerbread Men Pattern", "Gingerbread Men Seamless Pattern"],
                      "A seamless pattern of dancing gingerbread men with little motion lines, in a fun pop art style.") | {"repeats": (1, 1)}


STYLES["gingerbread_dance"] = "Dancing gingerbread men pattern (pop art, seamless)"
GENERATORS["gingerbread_dance"] = gingerbread_dance


# ================================================================ New Year's Eve
from . import fonts as _F
from .element_sets import _glyph_rings, _sparkle, _mix

NYE = [  # bg, gold, light gold, accent
    ("#0B1B33", "#D4AF37", "#F6E27F", "#E8E8E8"),
    ("#111111", "#C9A227", "#F3DC8B", "#B76E79"),
    ("#2B0F1E", "#D8A657", "#F5D9A3", "#F2B8C6"),
    ("#0F2A2A", "#D4AF37", "#F6E27F", "#9FD3C7"),
]
NEW_YEAR = 2027


def _place(doc, layer, shapes, dx=0.0):
    for sh in shapes:
        if dx:
            sh.path = sh.path.translate(dx, 0)
        doc.add(layer, sh)


def _confetti(doc, rng, W, H, cols, n, avoid=None):
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3]:
            continue
        s = min(W, H) * rng.uniform(0.006, 0.014)
        c = rng.choice(cols)
        k = rng.random()
        a = rng.uniform(0, math.pi)
        if k < 0.4:
            pts = [(-s, -s * 0.4), (s, -s * 0.4), (s, s * 0.4), (-s, s * 0.4)]
            doc.add("Confetti", Shape(polygon([(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)) for px, py in pts]), fill=c))
        else:
            doc.add("Confetti", Shape(circle(x, y, s * 0.55), fill=c))


def _flute(cx, cy, s, ang):
    """A champagne flute (bowl, liquid, stem, foot) as (rings, liquid rings), standing on (cx, cy), rotated by ang."""
    c, sn = math.cos(ang), math.sin(ang)
    T = lambda pts: [(cx + x * c - y * sn, cy + x * sn + y * c) for x, y in pts]
    bowl = [(-0.22, -2.0), (0.22, -2.0)] + [(0.22 - 0.06 * t, -2.0 + t * 1.25) for t in (0.3, 0.6, 0.85)] + \
           [(0.12 * math.cos(t), -0.75 + 0.18 * math.sin(t)) for t in [math.pi * j / 12 for j in range(13)]] + \
           [(-0.22 + 0.06 * t, -2.0 + t * 1.25) for t in (0.85, 0.6, 0.3)]
    stem = [(-0.03, -0.6), (0.03, -0.6), (0.035, -0.08), (-0.035, -0.08)]
    foot = [(0.3 * math.cos(t), -0.05 + 0.07 * math.sin(t)) for t in [math.tau * j / 32 for j in range(32)]]
    liquid = [(-0.205, -1.55), (0.205, -1.55)] + [(0.2 - 0.06 * t, -1.55 + t * 0.8) for t in (0.3, 0.6, 0.9)] + \
             [(0.105 * math.cos(t), -0.78 + 0.15 * math.sin(t)) for t in [math.pi * j / 12 for j in range(13)]] + \
             [(-0.2 + 0.06 * t, -1.55 + t * 0.8) for t in (0.9, 0.6, 0.3)]
    S_ = lambda pts: [(x * s, y * s) for x, y in pts]
    glass = _P._clip([T(S_(bowl)), T(S_(stem)), T(S_(foot))], [], "or")
    return glass, [T(S_(liquid))], T


def nye_cheers(rng, W, H, pal=None):
    bg, gold, light, acc = rng.choice(NYE)
    doc = Doc(W, H, bg)
    s = H * 0.28
    cx = W * 0.5
    base = H * 0.96
    tilt = 0.32
    glass_c = _mix(bg, "#FFFFFF", 0.82)
    for sd in (-1, 1):
        ang = -sd * tilt                              # both lean in, so the rims meet in the middle
        gx = cx + sd * s * (2 * math.sin(tilt) + 0.2)
        glass, liquid, T = _flute(gx, base, s, ang)
        doc.add("Glasses", Shape(_P._rings_path(glass), fill=_mix(bg, "#FFFFFF", 0.18), stroke=glass_c, width=s * 0.018, join="round"))
        doc.add("Glasses", Shape(_P._rings_path(liquid), fill=gold))
        doc.add("Glasses", Shape(_P._rings_path(_P._clip(liquid, [T([(x * s, y * s) for x, y in [(-0.3, -1.6), (0.3, -1.6), (0.3, -1.45), (-0.3, -1.45)]])], "and")), fill=light))
        for j in range(9):                            # bubbles rising in the wine
            bx, by = T([(rng.uniform(-0.12, 0.12) * s, rng.uniform(-1.4, -0.85) * s)])[0]
            doc.add("Glasses", Shape(circle(bx, by, s * rng.uniform(0.008, 0.016)), fill=light))
        hx = T([(-0.15 * s, -1.9 * s), (-0.12 * s, -1.0 * s)])
        doc.add("Glasses", Shape(polygon(hx, closed=False), stroke="#FFFFFF", width=s * 0.025, cap="round"))
    # the splash where the rims meet
    tx, ty = cx, base - s * 2.0 * math.cos(tilt)
    for j in range(16):
        a = -math.pi / 2 + (j / 15 - 0.5) * 2.4
        d = s * rng.uniform(0.14, 0.32)
        doc.add("Splash", Shape(circle(tx + math.cos(a) * d, ty + math.sin(a) * d, s * rng.uniform(0.012, 0.03)), fill=light))
    for j in range(5):
        a = -math.pi / 2 + (j / 4 - 0.5) * 1.8
        doc.add("Splash", Shape(_sparkle(tx + math.cos(a) * s * 0.42, ty + math.sin(a) * s * 0.42, s * rng.uniform(0.05, 0.09), 0.14), fill=light))
    # the greeting
    sh, w, _, _ = _F.text("great_vibes", "Happy New Year", W / 2, H * 0.1, H * 0.085, W * 0.8, gold, keep_case=True)
    _place(doc, "Text", sh)
    sh, w, _, _ = _F.text("montserrat_bold", str(NEW_YEAR), W / 2, H * 0.22, H * 0.085, W * 0.5, light, keep_case=True)
    _place(doc, "Text", sh)
    _confetti(doc, rng, W, H, [gold, light, acc], 140, avoid=(W * 0.2, H * 0.05, W * 0.8, H * 0.36))
    title = f"Happy New Year {NEW_YEAR} Greeting Card with Champagne Glasses Clinking, Golden Confetti and Sparkles"
    return doc, _info("nye_cheers", f"Happy New Year {NEW_YEAR} Champagne Toast", ["champagne", "new year", "cheers"],
                      ["happy new year", str(NEW_YEAR), "champagne", "cheers", "toast", "celebration", "party", "glasses",
                       "confetti", "gold", "new years eve", "greeting card"], [gold, light, acc], bg, title,
                      [f"Happy New Year {NEW_YEAR} Champagne Toast", "New Year Champagne Cheers"],
                      f"Two champagne glasses clinking for a happy new year {NEW_YEAR}, with golden confetti and sparkles.")


def _foil(doc, rings, cap, base, light, dark):
    """A shiny foil balloon look for a filled outline: puffed edge, darker rim, light streaks on the upper left."""
    puff = _P._offset(rings, cap * 0.06) or rings
    doc.add("Balloons", Shape(_P._rings_path(puff), fill=dark))
    inner = _P._offset(puff, -cap * 0.035) or puff
    doc.add("Balloons", Shape(_P._rings_path(inner), fill=base))
    core = _P._offset(puff, -cap * 0.1)
    if core:
        hi = _P._clip(core, [[(p[0] + cap * 0.06, p[1] + cap * 0.07) for p in r] for r in core], "minus")
        if hi:
            doc.add("Balloons", Shape(_P._rings_path(hi), fill=light))
    return puff


def nye_balloons(rng, W, H, pal=None):
    bg, gold, light, acc = rng.choice(NYE)
    look = rng.choice(["gold", "silver", "rose"])
    base, hi, dark = {"gold": (gold, light, _mix(gold, "#000000", 0.35)),
                      "silver": ("#C9CCD3", "#F4F5F8", "#8B9099"),
                      "rose": ("#E0A899", "#F8DCD3", "#A86A5C")}[look]
    doc = Doc(W, H, bg)
    f = _F.font("fredoka")
    text = str(NEW_YEAR)
    cap = min(H * 0.42, W * 0.19)
    k = cap / f.CAP
    widths = [f.ADV.get(ch, f.UPM * 0.6) * k for ch in text]
    gap = cap * 0.08
    total = sum(widths) + gap * (len(text) - 1)
    x = W / 2 - total / 2
    cy = H * 0.52
    for j, ch in enumerate(text):
        rings = _P._clip(_glyph_rings("fredoka", ch, x, cy + cap / 2 + (cap * 0.04 if j % 2 else -cap * 0.04), k), [], "or")
        if rings:
            puff = _foil(doc, rings, cap, base, hi, dark)
            # a ribbon string hanging from the bottom of each number
            by = max(p[1] for r in puff for p in r)
            bx = x + widths[j] / 2
            pts = [(bx + math.sin(t * 1.5) * cap * 0.05, by + t * cap * 0.12) for t in range(5)]
            doc.add("Strings", Shape(smooth_open(pts), stroke=hi, width=cap * 0.012, cap="round"))
        x += widths[j] + gap
    sh, w, _, _ = _F.text("great_vibes", "Happy New Year", W / 2, H * 0.14, H * 0.085, W * 0.8, hi, keep_case=True)
    _place(doc, "Text", sh)
    # streamers and confetti
    for j in range(5):                                # gentle streamers across the bottom
        sx = W * (j / 5) + rng.uniform(-0.03, 0.03) * W
        sy = H * rng.uniform(0.86, 0.95)
        pts = [(sx + t * W * 0.035, sy + math.sin(t * 0.9 + j) * H * 0.02) for t in range(7)]
        doc.add("Confetti", Shape(smooth_open(pts), stroke=rng.choice([base, acc, hi]), width=H * 0.007, cap="round"))
    _confetti(doc, rng, W, H, [base, hi, acc], 160, avoid=(W * 0.1, H * 0.22, W * 0.9, H * 0.8))
    title = f"Happy New Year {NEW_YEAR}, Shiny {look.title()} Foil Balloon Numbers with Confetti and Streamers"
    return doc, _info("nye_balloons", f"Happy New Year {NEW_YEAR} Foil Balloons", ["foil balloons", "new year", str(NEW_YEAR)],
                      ["happy new year", str(NEW_YEAR), "balloons", "foil balloon", look, "numbers", "party", "celebration",
                       "confetti", "new years eve", "banner", "greeting"], [base, hi, acc], bg, title,
                      [f"Happy New Year {NEW_YEAR} Balloons", f"{NEW_YEAR} Foil Balloon Numbers"],
                      f"Shiny {look} foil balloon numbers {NEW_YEAR} with confetti and streamers for a happy new year.")


STYLES["nye_cheers"] = f"New Year {NEW_YEAR}: champagne glasses toast"
STYLES["nye_balloons"] = f"New Year {NEW_YEAR}: foil balloon numbers"
GENERATORS["nye_cheers"] = nye_cheers
GENERATORS["nye_balloons"] = nye_balloons
