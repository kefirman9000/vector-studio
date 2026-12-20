"""Character styles: people illustration formats that sell well on the stock sites,
built on the people engine (people.py) and the scene kit (people_scenes.py). Generic, not copies of any pack:
  vivid_set   - a sheet of six lively flat characters, no outline, saturated colours, each with a floating icon
  trio        - long-limbed characters in a tight three-colour palette, big hands and feet, bright socks
  ink_bust    - a waist-up character in an even black line with two spot colours and little sparkles
  big_prop    - a small character with a giant object (bulb, coin, tick, chart, gear), bold line and patterns
  avatars     - a 3 x 3 set of round profile avatars, each a different person
  empty_state - a UI empty-state scene: 404, no results or offline, a character and a big simple sign
  people_pattern - a seamless pattern of small characters (nothing crosses the tile's edge, so it repeats cleanly)
  onboarding  - three matching app onboarding screens side by side, page dots under each
  doodle_kit  - a sheet of hand-drawn elements: arrows, underlines, scribble circles, stars, hearts, bubbles
  office_set  - four small office-life scenes on one sheet (desk work, coffee break, presenting, celebrating...)
  pose_sheet  - one character in six poses (a character design sheet buyers can animate or reuse)
  team_group  - a diverse group portrait: two rows of people standing together
  conversation - two or three people talking, with big speech bubbles holding icons, dots or text lines
  shape_people - geometric people: round heads, bodies made of one bold shape, thick rounded limbs
"""
import math

from . import people as P
from . import people_scenes as PS
from . import clipshape
from .core import Doc, Shape, circle, rect, rounded_rect, mix, polygon, smooth_open, star, luminance

STYLES = {
    "vivid_set": "Set of six lively flat characters",
    "trio": "Long-limbed characters in three colours",
    "ink_bust": "Waist-up line character with spot colours",
    "big_prop": "Small character with a giant object",
    "avatars": "Set of round profile avatars",
    "empty_state": "UI empty state: 404, no results, offline",
    "people_pattern": "Seamless pattern of small characters",
    "onboarding": "Three app onboarding screens",
    "doodle_kit": "Hand-drawn doodle elements kit",
    "office_set": "Office life scene set (four scenes)",
    "pose_sheet": "One character in six poses",
    "team_group": "Diverse team group portrait",
    "conversation": "People talking with speech bubbles",
    "shape_people": "Geometric shape people",
}

VIVID = [["#F2545B", "#22B5C8", "#F9A826", "#2FBF71", "#5B3758"],
         ["#FF5A5F", "#1FB6C9", "#FFB400", "#7B61FF", "#3B2A4A"],
         ["#EF476F", "#118AB2", "#FFD166", "#06D6A0", "#46324F"]]
VIVID_PANTS = ["#4A2C4F", "#3B2A4A", "#2F3A56", "#46324F"]
TRIOS = [["#6A0DAD", "#F9E21B", "#8FA8E0"], ["#1F3C88", "#FF8A5B", "#9BD3E5"], ["#0B6E4F", "#F4D35E", "#F5A3B7"],
         ["#5B2A86", "#FFB627", "#7FD1B9"]]
TRIO_SKINS = ["#F4B89A", "#C98A63", "#8D5A3B", "#FFD7BF"]

SUBJECTS = {
    "vivid_set": ("Set Of Happy Flat Characters Jumping And Celebrating With Business Icons",
                  ["character set", "people set", "happy people", "celebration", "business icons"]),
    "trio": ("Modern Flat Characters With Long Limbs In A Bold Three Color Palette",
             ["modern people", "trendy characters", "long legs", "flat design", "business people"]),
    "ink_bust": ("Hand Drawn Line Art Character Portrait With Spot Colors",
                 ["line art", "portrait", "hand drawn", "character", "doodle"]),
    "big_prop": ("Tiny Character With Giant Object Concept Illustration",
                 ["concept", "big idea", "scale", "creative", "business concept"]),
    "avatars": ("Set Of Diverse People Avatars For Profile Pictures",
                ["avatar", "profile picture", "user", "diverse people", "set"]),
    "empty_state": ("Empty State Illustration For Website And App",
                    ["empty state", "404 error", "no results", "ui illustration", "website"]),
    "people_pattern": ("Happy Flat Characters",
                       ["seamless pattern", "people pattern", "characters", "repeat", "textile"]),
    "onboarding": ("Set Of Three App Onboarding Screens With Flat Characters",
                   ["onboarding", "mobile app", "ui design", "screens", "welcome"]),
    "doodle_kit": ("Hand Drawn Doodle Elements Set Arrows Underlines And Sparkles",
                   ["doodle", "hand drawn", "arrows", "design elements", "scribble"]),
    "office_set": ("Set Of Office Life Scenes With Flat Characters Working, Meeting And Celebrating",
                   ["office life", "working people", "teamwork", "workplace", "scene set"]),
    "pose_sheet": ("Character Design Sheet With One Person In Different Poses",
                   ["character design", "different poses", "character set", "constructor", "animation"]),
    "team_group": ("Diverse Group Of People Standing Together Team Portrait",
                   ["diverse people", "team", "group", "community", "diversity"]),
    "conversation": ("People Talking With Speech Bubbles Communication Concept",
                     ["conversation", "speech bubble", "communication", "chat", "talking"]),
    "shape_people": ("Geometric Abstract People Made Of Simple Shapes",
                     ["geometric people", "abstract characters", "simple shapes", "minimal", "modern"]),
}


def _info(style, colors, bg):
    title, tags = SUBJECTS[style]
    return {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
            "tags": tags + ["people", "characters", "flat illustration", "vector illustration", "modern", "web design"],
            "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 3,
            "ss_categories": ["People", "Business/Finance"]}


# ---------------------------------------------------------------- forcing one look on the scene kit
def _kit(rng, pal, W, H, look, faces=False):
    """A scene kit (people_scenes.Kit) set to one look, whatever it would have picked by chance.
    faces: give everyone simple eyes and a smile (the engine's people are faceless by default)."""
    k = PS.Kit(rng, pal, H)
    base_look = k.look
    if look == "vivid":
        cols = list(rng.choice(VIVID))
        k.style, k.variant, k.outline, k.flat = "color", "vivid", "none", True
        k.cols, k.accent, k.bg = cols, cols[0], "#FFFFFF"
        k.fill = ["#FFFFFF"] + cols
        k.dark, k.ink = cols[-1], cols[-1]

        def look_(r):
            lk = P.random_look(r, k.cols, "color")
            lk.update(outline="none", arch=r.choice(["memphis", "tall", "tall"]), pattern="none", hat="none")
            lk["c_top"] = r.choice(k.cols[:4])
            lk["c_bottom"] = r.choice(VIVID_PANTS + [c for c in k.cols[:4] if c != lk["c_top"]])
            lk["c_inner"] = r.choice(["#FFFFFF", mix(lk["c_top"], "#FFFFFF", 0.5)])
            lk["shoes"] = r.choice(["#2B2233", "#FFFFFF", k.cols[-1]])
            lk["hair"] = r.choice(["#2B2233", "#3B2A2A", "#5A3A2A"])
            return lk
    elif look == "trio":
        cols = list(rng.choice(TRIOS))
        k.style, k.variant, k.outline, k.flat = "color", "trio", "none", True
        k.cols, k.accent, k.bg = cols, cols[0], "#FFFFFF"
        k.fill = ["#FFFFFF", cols[2], cols[1], cols[0]]
        k.dark, k.ink = cols[0], mix(cols[0], "#000000", 0.3)

        def look_(r):
            a, b, c = k.cols
            lk = P.random_look(r, k.cols, "color")
            lk.update(outline="none", arch="memphis", pattern="none", hat="none", bag="none")
            lk["c_top"], lk["c_bottom"] = r.choice([(a, c), (b, a), (c, a), (a, b), (b, c)])
            lk["c_inner"] = r.choice(["#FFFFFF", b if lk["c_top"] != b else c])
            lk["shoes"] = r.choice([a, c, "#FFFFFF"])
            lk["socks"] = r.choice([b, c, "#7FD1B9"])
            lk["skin"] = r.choice(TRIO_SKINS)
            lk["hair"] = r.choice(["#24183A", mix(a, "#000000", 0.4), "#3B2A2A"])
            return lk
    elif look == "ink":
        k.variant, k.style, k.outline, k.flat = "sketch", "line", "ink", False
        k.cols = list(rng.choice(PS.SKETCH_PALETTES))
        k.ink, k.bg, k.blob, k.dark, k.accent = "#161616", "#FFFFFF", "#FFFFFF", "#161616", k.cols[0]
        k.fill = ["#FFFFFF", k.cols[0], k.cols[1], "#161616"]
        look_ = base_look
    elif look == "bold":
        k.variant, k.style, k.outline, k.flat = "bold", "line", "ink", False
        k.cols = list(rng.choice(PS.BOLD_PALETTES))
        rng.shuffle(k.cols)
        k.ink, k.bg, k.blob, k.dark, k.accent = "#111111", "#FFFFFF", "#FFFFFF", "#111111", k.cols[0]
        k.fill = ["#FFFFFF"] + k.cols[:5]
        k.lw = P.STYLES_PEOPLE["line"]["lw"] * k.u * 1.25
        look_ = base_look
    else:
        look_ = base_look
    k.look = lambda r, f=look_: PS.apply_faces(f(r), r, faces)      # the People faces setting decides, `faces` is its auto
    if look in ("vivid", "trio"):
        k.lw = P.STYLES_PEOPLE["color"]["lw"] * k.u * 1.15
    doc = Doc(W, H, k.bg)
    for name in ("Background", "Decor", "Props", "People", "Front", "Sparkles"):
        doc.layer(name)
    return doc, k


def _layer(doc, name):
    for n, shapes in doc.layers:
        if n == name:
            return shapes
    return []


def _clip_new(doc, name, start, outline):
    """Cut the shapes added to a layer since `start` to an outline (real geometry, no clipping mask)."""
    shapes = _layer(doc, name)
    cut = clipshape.clip(shapes[start:], outline)
    del shapes[start:]
    shapes.extend(cut)


def _keep_inside(doc, name, start, W, H, m):
    """Move the shapes added to a layer since `start` back inside the picture (m from each edge), so a seamless tile
    never has a figure crossing its edge."""
    shapes = _layer(doc, name)
    if len(shapes) <= start:
        return
    boxes = [sh.bbox() for sh in shapes[start:]]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    dx = (m - x0) if x0 < m else (W - m - x1) if x1 > W - m else 0.0
    dy = (m - y0) if y0 < m else (H - m - y1) if y1 > H - m else 0.0
    if dx or dy:
        shapes[start:] = [sh.moved(dx, dy) for sh in shapes[start:]]


# ---------------------------------------------------------------- the ideas
LIVELY = ["leap", "jump", "celebrate", "dance", "run", "point_up", "hop", "thumbs_up", "wave", "stride"]


def vivid_set(rng, W, H, pal):
    """Six lively characters on white, two rows of three, each with one icon over a raised hand."""
    doc, k = _kit(rng, pal, W, H, "vivid")
    poses = rng.sample(LIVELY, 6)
    kinds = ["coin", "gear", "check", "chart", "bulb", "heart", "star", "percent"]
    rng.shuffle(kinds)
    for i, pose in enumerate(poses):
        cx = W * (0.18 + 0.32 * (i % 3))
        gy = H * (0.47 if i < 3 else 0.94)
        k.u = H * 0.33 / 100
        d = rng.choice((1, -1))
        J = PS._people(doc, k, rng, [(cx, gy, pose, d, None)])[0]
        ht = J["_anchors"]["head_top"]
        PS._icon(doc, k, kinds[i % len(kinds)], cx + d * W * 0.09, ht[1] + H * 0.02, H * 0.028)
        if rng.random() < 0.5:
            PS._plant(doc, k, rng, cx - d * W * 0.1, gy, H * 0.07)
    return doc, _info("vivid_set", k.cols, k.bg)


def trio(rng, W, H, pal):
    """Two long-limbed characters in a tight palette doing something together (a laptop, a chart, a high step)."""
    doc, k = _kit(rng, pal, W, H, "trio")
    gy = H * 0.92
    k.u = H * 0.62 / 100
    a, b, c = k.cols
    scene = rng.choice(["chart", "laptop", "walk"])
    if scene == "chart":
        bx, by, bw, bh = W * 0.4, H * 0.16, W * 0.22, H * 0.4
        doc.add("Props", Shape(rect(bx, by, bw, bh), fill=mix(c, "#FFFFFF", 0.55)))
        for i, v in enumerate([0.35, 0.55, 0.8]):
            doc.add("Props", Shape(rect(bx + bw * (0.14 + 0.27 * i), by + bh * (0.9 - v * 0.75), bw * 0.18, bh * v * 0.75), fill=[a, b, a][i]))
        PS._people(doc, k, rng, [(W * 0.27, gy, "point_up", 1, {"f": (bx + bw * 0.1, by + bh * 0.4)}),
                                 (W * 0.76, gy, rng.choice(["laptop_stand", "tablet", "think"]), -1, None)])
    elif scene == "laptop":
        PS._people(doc, k, rng, [(W * 0.32, gy, "laptop_stand", 1, None), (W * 0.68, gy, rng.choice(["wave", "point", "phone_look"]), -1, None)])
    else:
        PS._people(doc, k, rng, [(W * 0.33, gy, "stride", 1, None), (W * 0.67, gy, rng.choice(["walk_phone", "coffee", "stride"]), 1, None)])
    for _ in range(rng.randint(3, 5)):                 # a few flat shapes in the palette, no outlines
        x, y, r = rng.uniform(W * 0.08, W * 0.92), rng.uniform(H * 0.06, H * 0.3), H * rng.uniform(0.012, 0.025)
        doc.add("Decor", Shape(circle(x, y, r), fill=rng.choice([b, c])))
    return doc, _info("trio", k.cols, k.bg)


def ink_bust(rng, W, H, pal):
    """A big character cut off at the waist, holding something, with spot-colour shapes and sparkles behind."""
    doc, k = _kit(rng, pal, W, H, "ink", faces=True)
    k.u = H * 1.65 / 100                               # a big figure: only the top half fits
    gy = H * 1.62
    pose = rng.choice(["coffee", "phone_look", "tablet", "thumbs_up", "wave", "think", "present", "read", "point_up"])
    d = rng.choice((1, -1))
    a_, b_ = k.cols[0], k.cols[1]
    # spot-colour shapes behind: a panel, a leaf pair or a few confetti strips
    kind = rng.choice(["panel", "leaves", "confetti"])
    if kind == "panel":
        px = W * (0.5 + d * 0.12)
        doc.add("Background", Shape(rect(px - W * 0.2, H * 0.1, W * 0.4, H * 0.5), fill="#FFFFFF", stroke=k.ink, width=k.lw * 0.8))
        for i in range(3):
            doc.add("Background", Shape(rect(px - W * 0.16, H * (0.17 + 0.1 * i), W * (0.32 - 0.08 * i), H * 0.035), fill=[a_, b_, a_][i]))
    elif kind == "leaves":
        for sx in (-1, 1):
            cx_, cy_ = W * (0.5 + sx * 0.3), H * 0.75
            pts = [(cx_, cy_), (cx_ + sx * W * 0.08, cy_ - H * 0.22), (cx_ + sx * W * 0.02, cy_ - H * 0.3), (cx_ - sx * W * 0.03, cy_ - H * 0.12)]
            doc.add("Background", Shape(polygon(pts), fill=rng.choice([a_, b_]), stroke=k.ink, width=k.lw * 0.8))
    else:
        for _ in range(7):
            x, y = rng.uniform(W * 0.1, W * 0.9), rng.uniform(H * 0.08, H * 0.45)
            ang = rng.uniform(0, math.pi)
            L = H * 0.03
            doc.add("Background", Shape(polygon([(x - math.cos(ang) * L, y - math.sin(ang) * L), (x + math.cos(ang) * L, y + math.sin(ang) * L)], closed=False),
                                        stroke=rng.choice([a_, b_]), width=k.lw * 2.2, cap="round"))
    n0 = len(_layer(doc, "People"))
    J = PS._people(doc, k, rng, [(W * 0.5, gy, pose, d, None)])[0]
    # every portrait framed the same: the top of the head near the top, cut at the waist, whatever the build or pose
    dy = H * 0.13 - J["_anchors"]["head_top"][1]
    shapes = _layer(doc, "People")
    top = min(sh.bbox()[1] for sh in shapes[n0:]) + dy
    if top < H * 0.04:                                 # a hand raised high: bring the whole figure down so it stays in
        dy += H * 0.04 - top
    shapes[n0:] = [sh.moved(0, dy) for sh in shapes[n0:]]
    frame = rect(0, 0, W, H * 0.97)
    _clip_new(doc, "People", n0, frame)
    PS._sparkles(doc, k, rng, W, H, n=rng.randint(3, 5))
    return doc, _info("ink_bust", k.cols, k.bg)


def big_prop(rng, W, H, pal):
    """A small person next to a giant icon, reaching up to it, leaning on it or pushing it."""
    doc, k = _kit(rng, pal, W, H, "bold")
    gy = H * 0.9
    k.u = H * 0.42 / 100
    kind = rng.choice(["bulb", "coin", "check", "chart", "gear", "heart", "star", "percent"])
    side = rng.choice((1, -1))
    r = H * 0.27
    ix, iy = W * 0.5 + side * W * 0.12, gy - r * 1.15
    doc.add("Background", Shape(rect(W * 0.08, gy, W * 0.84, k.lw * 1.0), fill=k.ink))
    PS._icon(doc, k, kind, ix, iy, r, layer="Props")
    px = ix - side * (r + W * 0.1)
    act = rng.choice(["reach", "push", "point"])
    if act == "reach":
        PS._people(doc, k, rng, [(px, gy, "reach", side, {"f": (ix - side * r * 0.9, iy - r * 0.2)})])
    elif act == "push":
        PS._people(doc, k, rng, [(px + side * W * 0.03, gy, "stride", side, {"f": (ix - side * r * 0.95, iy + r * 0.3), "b": (ix - side * r * 0.95, iy + r * 0.45)})])
    else:
        PS._people(doc, k, rng, [(px, gy, "point_up", side, {"f": (ix - side * r * 0.7, iy - r * 0.5)})])
    PS._sparkles(doc, k, rng, W, H, n=rng.randint(4, 6), avoid=[(ix - r, iy - r, ix + r, iy + r)])
    if rng.random() < 0.6:
        PS._plant(doc, k, rng, ix + side * (r + W * 0.06), gy, H * 0.16)
    return doc, _info("big_prop", k.cols, k.bg)


def avatars(rng, W, H, pal):
    """Nine round avatars: head and shoulders of nine different people, each on a tinted disc."""
    look = rng.choice(["vivid", "bold", "ink"])
    doc, k = _kit(rng, pal, W, H, look, faces=True)
    s = min(W, H)
    rad = s * 0.135
    tints = [mix(c, "#FFFFFF", 0.7) for c in (k.cols if len(k.cols) > 2 else k.cols + ["#E9EEF5"])]
    for i in range(9):
        cx, cy = W * 0.5 + (i % 3 - 1) * s * 0.31, H * 0.5 + (i // 3 - 1) * s * 0.31
        disc = circle(cx, cy, rad)
        doc.add("Background", Shape(disc, fill=tints[i % len(tints)], stroke=None if k.flat else k.ink, width=k.lw * 0.8))
        k.u = rad * 5.6 / 100                         # head and shoulders fill the disc
        n0 = len(_layer(doc, "People"))
        PS._people(doc, k, rng, [(cx, cy + rad * 5.05, rng.choice(["stand", "relaxed", "pockets", "cross_arms"]), rng.choice((1, -1)), None)])
        _clip_new(doc, "People", n0, circle(cx, cy, rad - (0 if k.flat else k.lw * 0.4)))
        if not k.flat:
            doc.add("Front", Shape(circle(cx, cy, rad), stroke=k.ink, width=k.lw * 0.8))
    return doc, _info("avatars", k.cols, k.bg)


def empty_state(rng, W, H, pal):
    """An app or website empty state: a big simple sign (404, an empty magnifier, a cloud with a slash) and a person."""
    look = rng.choice(["vivid", "trio", "ink", "bold"])
    doc, k = _kit(rng, pal, W, H, look)
    gy = H * 0.88
    k.u = H * 0.5 / 100
    kind = rng.choice(["404", "search", "offline"])
    side = rng.choice((1, -1))
    a = k.cols[0]
    b = k.cols[1] if len(k.cols) > 1 else mix(a, "#FFFFFF", 0.5)
    soft = mix(b, "#FFFFFF", 0.75)
    cx, cy = W * 0.5 + side * W * 0.1, H * 0.42
    doc.add("Background", Shape(circle(cx, cy, H * 0.3), fill=soft))
    stroke = None if k.flat else k.ink
    lw = k.lw * 1.2
    if kind == "404":
        from . import fonts
        try:
            sh, _w, _c, _s = fonts.text(rng.choice(["fredoka", "montserrat_bold", "shrikhand"]), "404", cx, cy, H * 0.24, W * 0.38, a)
        except Exception:
            sh = []
        for g in sh:
            g.stroke, g.width = stroke, lw if stroke else 0
            doc.add("Props", g)
        pose = rng.choice(["shrug", "think", "phone_look"])
    elif kind == "search":
        r = H * 0.15
        doc.add("Props", Shape(polygon([(cx + r * 0.65, cy + r * 0.65), (cx + r * 1.5, cy + r * 1.5)], closed=False), stroke=k.ink if stroke else mix(a, "#000000", 0.3),
                               width=r * 0.28, cap="round"))
        doc.add("Props", Shape(circle(cx, cy, r), fill="#FFFFFF", stroke=k.ink if stroke else a, width=r * 0.16))
        doc.add("Props", Shape(polygon([(cx - r * 0.35, cy - r * 0.05), (cx - r * 0.1, cy - r * 0.05)], closed=False), stroke=b, width=r * 0.1, cap="round"))
        doc.add("Props", Shape(polygon([(cx + r * 0.1, cy - r * 0.05), (cx + r * 0.35, cy - r * 0.05)], closed=False), stroke=b, width=r * 0.1, cap="round"))
        doc.add("Props", Shape(smooth_open([(cx - r * 0.3, cy + r * 0.38), (cx, cy + r * 0.22), (cx + r * 0.3, cy + r * 0.38)]), stroke=b, width=r * 0.1, cap="round"))
        pose = rng.choice(["shrug", "think"])
    else:
        r = H * 0.1
        pts = [(cx - r * 2.0, cy + r * 0.8), (cx + r * 2.0, cy + r * 0.8)]
        cloud = [circle(cx - r * 1.1, cy + r * 0.2, r * 0.8), circle(cx, cy - r * 0.3, r * 1.1), circle(cx + r * 1.1, cy + r * 0.15, r * 0.85)]
        for c_ in cloud:
            doc.add("Props", Shape(c_, fill="#FFFFFF", stroke=stroke, width=lw if stroke else 0))
        doc.add("Props", Shape(rect(cx - r * 1.9, cy + r * 0.1, r * 3.8, r * 0.95), fill="#FFFFFF"))
        doc.add("Props", Shape(polygon(pts, closed=False), stroke=k.ink if stroke else a, width=lw))
        doc.add("Front", Shape(polygon([(cx - r * 1.4, cy - r * 1.2), (cx + r * 1.4, cy + r * 1.2)], closed=False), stroke=a, width=r * 0.22, cap="round"))
        pose = rng.choice(["phone_look", "shrug", "laptop_stand"])
    PS._people(doc, k, rng, [(W * 0.5 - side * W * 0.27, gy, pose, side, None)])
    PS._plant(doc, k, rng, W * 0.5 + side * W * 0.36, gy, H * 0.15)
    doc.add("Background", Shape(rect(W * 0.1, gy, W * 0.8, H * 0.006), fill=mix(b, "#000000", 0.15) if k.flat else k.ink))
    return doc, _info("empty_state", k.cols, k.bg)


def people_pattern(rng, W, H, pal):
    """Small characters on a jittered grid, each kept inside its own cell, with dots in the gaps: a seamless tile."""
    look = rng.choice(["vivid", "trio", "bold", "ink"])
    doc, k = _kit(rng, pal, W, H, look)
    if rng.random() < 0.5:                             # a soft tinted ground now and then
        k.bg = mix(k.cols[min(2, len(k.cols) - 1)], "#FFFFFF", 0.85)
        doc.background = k.bg
    n = rng.choice([3, 4])
    cw, ch = W / n, H / n
    k.u = ch * 0.72 / 100
    poses = LIVELY + ["walk", "phone_look", "coffee", "laptop_stand", "read"]
    for i in range(n):
        for j in range(n):
            x0, y0 = i * cw, j * ch
            cx = x0 + cw * 0.5 + rng.uniform(-0.06, 0.06) * cw     # a little jitter; neighbours never touch
            gy = y0 + ch * 0.9
            n0 = len(_layer(doc, "People"))
            PS._people(doc, k, rng, [(cx, gy, rng.choice(poses), rng.choice((1, -1)), None)])
            _keep_inside(doc, "People", n0, W, H, ch * 0.03)
            for _ in range(2):
                dx, dy = rng.uniform(0.08, 0.92) * cw, rng.uniform(0.08, 0.35) * ch
                col = rng.choice(k.cols)
                doc.add("Decor", Shape(circle(x0 + dx, y0 + dy, ch * 0.018), fill=col))
    info = _info("people_pattern", k.cols, k.bg)
    info["kind"] = "pattern"
    return doc, info


def onboarding(rng, W, H, pal):
    """Three phone screens in a row, each a step of an app's welcome: a person, a big icon and page dots."""
    look = rng.choice(["vivid", "trio", "bold", "ink"])
    doc, k = _kit(rng, pal, W, H, look)
    doc.background = k.bg = mix(k.cols[0], "#FFFFFF", 0.92)
    ph, pw = H * 0.84, H * 0.84 * 0.5
    gap = (W - 3 * pw) / 4
    kinds = rng.sample(["bulb", "chart", "check", "coin", "gear", "heart", "star", "percent"], 3)
    poses = rng.sample(["wave", "point_up", "laptop_stand", "thumbs_up", "celebrate", "phone_look", "tablet"], 3)
    stroke = None if k.flat else k.ink
    for i in range(3):
        x0, y0 = gap + i * (pw + gap), (H - ph) / 2
        doc.add("Background", Shape(rounded_rect(x0, y0, pw, ph, pw * 0.12), fill="#FFFFFF", stroke=stroke or mix(k.cols[0], "#000000", 0.2),
                                    width=k.lw * (1.0 if stroke else 0.8)))
        cx = x0 + pw / 2
        doc.add("Background", Shape(circle(cx, y0 + ph * 0.42, pw * 0.36), fill=mix(k.cols[i % len(k.cols)], "#FFFFFF", 0.75)))
        k.u = ph * 0.42 / 100
        PS._people(doc, k, rng, [(cx - pw * 0.1, y0 + ph * 0.66, poses[i], 1, None)])
        PS._icon(doc, k, kinds[i], cx + pw * 0.22, y0 + ph * 0.24, pw * 0.1)
        for t in range(3):                              # text placeholder bars, then the page dots
            w_ = pw * (0.6 if t == 0 else 0.45 if t == 1 else 0.5)
            doc.add("Props", Shape(rounded_rect(cx - w_ / 2, y0 + ph * (0.72 + 0.045 * t), w_, ph * 0.022, ph * 0.011),
                                   fill=k.cols[0] if t == 0 else mix(k.cols[0], "#FFFFFF", 0.6)))
        for t in range(3):
            doc.add("Props", Shape(circle(cx + (t - 1) * pw * 0.07, y0 + ph * 0.9, pw * 0.022 if t == i else pw * 0.016),
                                   fill=k.cols[0] if t == i else mix(k.cols[0], "#FFFFFF", 0.6)))
    return doc, _info("onboarding", k.cols, k.bg)


def _wobble(rng, pts, amt):
    return [(x + rng.uniform(-amt, amt), y + rng.uniform(-amt, amt)) for x, y in pts]


def doodle_kit(rng, W, H, pal):
    """A 4 x 4 sheet of hand-drawn elements in an ink and one or two accents."""
    doc, k = _kit(rng, pal, W, H, rng.choice(["ink", "bold"]))
    ink = k.ink
    acc = [c for c in k.cols[:3]]
    cw, ch = W / 4, H / 4
    lw = min(cw, ch) * 0.035
    kinds = ["arrow_curve", "arrow_loop", "underline", "circle", "star", "sparkle", "heart", "bubble", "burst", "swirl",
             "zigzag", "arrow_straight", "highlight", "tick", "lines3", "dots"]
    rng.shuffle(kinds)
    for idx, kind in enumerate(kinds):
        cx, cy = (idx % 4 + 0.5) * cw, (idx // 4 + 0.5) * ch
        s = min(cw, ch) * 0.36
        col = ink if rng.random() < 0.55 else rng.choice(acc)
        w = lw * rng.uniform(0.8, 1.2)
        def line(pts, c=col, ww=w):
            doc.add("Props", Shape(smooth_open(_wobble(rng, pts, s * 0.02)), stroke=c, width=ww, cap="round", join="round"))
        if kind == "arrow_curve":
            pts = [(cx - s, cy + s * 0.5), (cx - s * 0.2, cy - s * 0.4), (cx + s * 0.7, cy - s * 0.2)]
            line(pts)
            line([(cx + s * 0.4, cy - s * 0.5), (cx + s * 0.7, cy - s * 0.2), (cx + s * 0.35, cy + s * 0.05)])
        elif kind == "arrow_loop":
            pts = [(cx - s, cy), (cx - s * 0.3, cy - s * 0.3), (cx - s * 0.1, cy + s * 0.3), (cx - s * 0.45, cy + s * 0.25),
                   (cx - s * 0.2, cy - s * 0.1), (cx + s * 0.8, cy - s * 0.1)]
            line(pts)
            line([(cx + s * 0.5, cy - s * 0.35), (cx + s * 0.8, cy - s * 0.1), (cx + s * 0.5, cy + s * 0.15)])
        elif kind == "arrow_straight":
            line([(cx - s, cy + s * 0.3), (cx + s * 0.8, cy - s * 0.2)])
            line([(cx + s * 0.45, cy - s * 0.35), (cx + s * 0.8, cy - s * 0.2), (cx + s * 0.5, cy + s * 0.08)])
        elif kind == "underline":
            line([(cx - s, cy), (cx, cy - s * 0.08), (cx + s, cy + s * 0.02)], ww=w * 1.4)
            line([(cx - s * 0.8, cy + s * 0.22), (cx + s * 0.7, cy + s * 0.16)], ww=w * 1.1)
        elif kind == "circle":
            pts = [(cx + math.cos(a) * s * 1.05, cy + math.sin(a) * s * 0.6) for a in [math.tau * t / 14 - 0.4 for t in range(17)]]
            line(pts)
        elif kind == "star":
            doc.add("Props", Shape(star(cx, cy, s * 0.8, s * 0.36, 5), fill=rng.choice(acc), stroke=ink, width=w, join="round"))
        elif kind == "sparkle":
            for (ox, oy, r_) in ((0, 0, 0.7), (s * 0.7, -s * 0.5, 0.3), (-s * 0.6, s * 0.5, 0.25)):
                pts = []
                for i in range(8):
                    a = math.pi / 4 * i - math.pi / 2
                    rr = s * r_ * (1.0 if i % 2 == 0 else 0.22)
                    pts.append((cx + ox + math.cos(a) * rr, cy + oy + math.sin(a) * rr))
                doc.add("Props", Shape(polygon(pts), fill=rng.choice(acc + [ink])))
        elif kind == "heart":
            pts = [(cx, cy + s * 0.7), (cx - s * 0.8, cy - s * 0.05), (cx - s * 0.5, cy - s * 0.6), (cx, cy - s * 0.3),
                   (cx + s * 0.5, cy - s * 0.6), (cx + s * 0.8, cy - s * 0.05)]
            from .core import smooth_closed
            doc.add("Props", Shape(smooth_closed(pts), fill=rng.choice(acc), stroke=ink, width=w))
        elif kind == "bubble":
            doc.add("Props", Shape(rounded_rect(cx - s, cy - s * 0.55, s * 2, s * 0.95, s * 0.3), fill="#FFFFFF", stroke=ink, width=w))
            doc.add("Props", Shape(polygon([(cx - s * 0.5, cy + s * 0.38), (cx - s * 0.7, cy + s * 0.8), (cx - s * 0.15, cy + s * 0.38)]),
                                   fill="#FFFFFF", stroke=ink, width=w, join="round"))
            for t in range(3):
                doc.add("Props", Shape(circle(cx + (t - 1) * s * 0.4, cy - s * 0.08, s * 0.09), fill=rng.choice(acc)))
        elif kind == "burst":
            for i in range(9):
                a = math.tau * i / 9
                line([(cx + math.cos(a) * s * 0.35, cy + math.sin(a) * s * 0.35), (cx + math.cos(a) * s * 0.9, cy + math.sin(a) * s * 0.9)])
        elif kind == "swirl":
            pts = [(cx + math.cos(t) * s * 0.09 * t, cy + math.sin(t) * s * 0.09 * t) for t in [i * 0.45 for i in range(24)]]
            line(pts)
        elif kind == "zigzag":
            line([(cx - s + i * s * 0.25, cy + (s * 0.2 if i % 2 else -s * 0.2)) for i in range(9)])
        elif kind == "highlight":
            doc.add("Props", Shape(rounded_rect(cx - s, cy - s * 0.18, s * 2, s * 0.36, s * 0.1), fill=mix(rng.choice(acc), "#FFFFFF", 0.35)))
            line([(cx - s * 0.85, cy), (cx + s * 0.85, cy - s * 0.03)], c=ink, ww=w * 0.8)
        elif kind == "tick":
            line([(cx - s * 0.7, cy), (cx - s * 0.2, cy + s * 0.5), (cx + s * 0.8, cy - s * 0.6)], ww=w * 1.5)
        elif kind == "lines3":
            for t in range(3):
                a = -0.6 + t * 0.6
                line([(cx + math.sin(a) * s * 0.3, cy - math.cos(a) * s * 0.3), (cx + math.sin(a) * s * 0.85, cy - math.cos(a) * s * 0.85)])
        else:
            for t in range(9):
                doc.add("Props", Shape(circle(cx + (t % 3 - 1) * s * 0.5, cy + (t // 3 - 1) * s * 0.5, s * 0.08), fill=rng.choice(acc + [ink])))
    info = _info("doodle_kit", k.cols, k.bg)
    info["kind"] = "ornament"
    return doc, info


def _desk_scene(doc, k, rng, x0, y0, w, h):
    """One person at a desk with a laptop, a lamp or a plant on it."""
    u = k.u
    gy = y0 + h * 0.9
    d = rng.choice((1, -1))
    tx = x0 + w * 0.5 + d * w * 0.08                       # the desk's middle
    ty = gy - 38 * u
    px = tx - d * 22 * u
    J = PS._people(doc, k, rng, [(px, gy, "sit_type", d, {"f": (tx - d * 4 * u, ty - 1 * u), "b": (tx - d * 1 * u, ty - 0.5 * u)})])[0]
    PS._seat(doc, k, J, layer="Background")
    k.add(doc, "Front", rounded_rect(tx - 22 * u, ty, 44 * u, 3.4 * u, 1.4 * u), k.c(3) if len(k.fill) > 3 else k.c(1))
    for lx in (tx - 18 * u, tx + 18 * u):
        k.add(doc, "Front", rect(lx - 1.2 * u, ty + 3.4 * u, 2.4 * u, gy - ty - 3.4 * u), k.dark, stroke=False)
    x_ = tx + d * 2 * u
    k.add(doc, "Front", polygon([(x_ - d * 6 * u, ty), (x_ + d * 4 * u, ty), (x_ + d * 1 * u, ty - 11 * u), (x_ - d * 9 * u, ty - 11 * u)]), k.dark)
    if rng.random() < 0.5:
        PS._plant(doc, k, rng, tx + d * 15 * u, ty, 14 * u, layer="Front")
    else:
        k.add(doc, "Front", rounded_rect(tx + d * 14 * u - 2.5 * u, ty - 6 * u, 5 * u, 6 * u, 1 * u), k.c(2))


def office_set(rng, W, H, pal):
    """Four small scenes of one working day, each on a soft rounded panel, all in the same look."""
    look = rng.choice(["vivid", "trio", "bold", "ink"])
    doc, k = _kit(rng, pal, W, H, look)
    scenes = ["desk", "coffee", "present", "celebrate", "phone", "high_five"]
    rng.shuffle(scenes)
    pw, ph = W * 0.44, H * 0.42
    tints = [mix(c, "#FFFFFF", 0.82) for c in (k.cols + k.cols)[:4]]
    for i in range(4):
        x0 = W * (0.04 + 0.48 * (i % 2))
        y0 = H * (0.05 + 0.48 * (i // 2))
        doc.add("Background", Shape(rounded_rect(x0, y0, pw, ph, ph * 0.08), fill=tints[i],
                                    stroke=None if k.flat else k.ink, width=0 if k.flat else k.lw * 0.6))
        k.u = ph * 0.74 / 100
        gy = y0 + ph * 0.9
        cx = x0 + pw / 2
        kind = scenes[i]
        if kind == "desk":
            _desk_scene(doc, k, rng, x0, y0, pw, ph)
        elif kind == "coffee":
            PS._people(doc, k, rng, [(cx - pw * 0.16, gy, "coffee", 1, None), (cx + pw * 0.16, gy, rng.choice(["coffee", "phone_look", "wave"]), -1, None)])
        elif kind == "present":
            bx, by, bw, bh = x0 + pw * 0.45, y0 + ph * 0.12, pw * 0.42, ph * 0.42
            k.add(doc, "Background", rect(bx, by, bw, bh), "#FFFFFF")
            PS._bars(doc, k, bx + bw * 0.12, by + bh * 0.15, bw * 0.76, bh * 0.7, [0.35, 0.6, 0.45, 0.85], layer="Background")
            PS._people(doc, k, rng, [(x0 + pw * 0.28, gy, "point_up", 1, {"f": (bx + bw * 0.1, by + bh * 0.5)})])
        elif kind == "celebrate":
            PS._people(doc, k, rng, [(cx - pw * 0.15, gy, "celebrate", 1, None), (cx + pw * 0.16, gy, rng.choice(["jump", "dance", "celebrate"]), -1, None)])
            for _ in range(8):
                fx, fy = x0 + pw * rng.uniform(0.1, 0.9), y0 + ph * rng.uniform(0.08, 0.35)
                doc.add("Decor", Shape(rect(fx, fy, ph * 0.02, ph * 0.035), fill=rng.choice(k.cols)))
        elif kind == "phone":
            PS._people(doc, k, rng, [(cx - pw * 0.05, gy, rng.choice(["phone_call", "walk_phone"]), 1, None)])
            PS._icon(doc, k, rng.choice(["heart", "check", "star"]), cx + pw * 0.22, y0 + ph * 0.25, ph * 0.07)
        else:
            PS._people(doc, k, rng, [(cx - pw * 0.14, gy, "point_up", 1, {"f": (cx, y0 + ph * 0.22)}),
                                     (cx + pw * 0.14, gy, "point_up", -1, {"f": (cx, y0 + ph * 0.22)})])
        if kind not in ("desk",) and rng.random() < 0.5:
            PS._plant(doc, k, rng, x0 + pw * (0.1 if rng.random() < 0.5 else 0.9), gy, ph * 0.22)
    return doc, _info("office_set", k.cols, k.bg)


STILL = ["stand", "relaxed", "pockets", "cross_arms", "hands_hips", "wave", "think", "thumbs_up", "phone_look", "coffee"]


def _ellipse(cx, cy, rx, ry):
    from .core import ellipse
    return ellipse(cx, cy, rx, ry)


def pose_sheet(rng, W, H, pal):
    """The same person, outfit and colours in six poses, three across and two down, each on a soft floor ellipse."""
    look = rng.choice(["vivid", "trio", "bold", "ink"])
    doc, k = _kit(rng, pal, W, H, look, faces=True)
    lk = k.look(rng)
    lk["bag"] = "none"
    poses = rng.sample(["stand", "wave", "point_up", "thumbs_up", "walk", "run", "celebrate", "think", "phone_look",
                        "cross_arms", "laptop_stand", "jump", "coffee", "shrug"], 6)
    k.u = H * 0.36 / 100
    floor = mix(k.cols[0], "#FFFFFF", 0.8)
    for i, pose in enumerate(poses):
        cx = W * (0.18 + 0.32 * (i % 3))
        gy = H * (0.45 if i < 3 else 0.93)
        doc.add("Background", Shape(_ellipse(cx, gy, W * 0.08, H * 0.012), fill=floor))
        P.person(doc, cx, gy, k.u * 100, pose, dict(lk), rng.choice((1, -1)), layer="People", hold_col=k.dark, screen_col=k.screen)
    return doc, _info("pose_sheet", k.cols, k.bg)


def team_group(rng, W, H, pal):
    """A group portrait: a back row standing and a front row a little bigger and lower, everyone different."""
    look = rng.choice(["vivid", "trio", "bold", "ink"])
    doc, k = _kit(rng, pal, W, H, look, faces=True)
    if rng.random() < 0.6:
        doc.add("Background", Shape(_ellipse(W * 0.5, H * 0.52, W * 0.44, H * 0.42), fill=mix(k.cols[min(1, len(k.cols) - 1)], "#FFFFFF", 0.82)))
    nb, nf = rng.choice([(5, 4), (6, 5), (4, 3)])
    k.u = H * 0.5 / 100
    back = [(W * 0.5 + (i - (nb - 1) / 2) * W * 0.8 / nb, H * 0.74, rng.choice(STILL), rng.choice((1, -1)), None) for i in range(nb)]
    PS._people(doc, k, rng, back)
    k.u = H * 0.56 / 100
    front = [(W * 0.5 + (i - (nf - 1) / 2) * W * 0.8 / nb, H * 0.95, rng.choice(STILL), rng.choice((1, -1)), None) for i in range(nf)]
    PS._people(doc, k, rng, front)
    return doc, _info("team_group", k.cols, k.bg)


def _plain_bubble(doc, k, x, y, w, h, tail, col, layer="Decor"):
    """A speech bubble with its tail on one side and nothing inside (the scene fills it)."""
    from .core import smooth_closed
    path = smooth_closed([(x, y + h * 0.5), (x + w * 0.08, y), (x + w * 0.92, y), (x + w, y + h * 0.5), (x + w * 0.92, y + h),
                          (x + w * (0.3 if tail < 0 else 0.78), y + h), (x + w * (0.18 if tail < 0 else 0.9), y + h * 1.35),
                          (x + w * (0.2 if tail < 0 else 0.66), y + h), (x + w * 0.08, y + h)], 0.35)
    k.add(doc, layer, path, col)


def conversation(rng, W, H, pal):
    """Two (or three) people facing each other, each with a speech bubble: an icon, typing dots or text lines."""
    look = rng.choice(["vivid", "trio", "bold", "ink"])
    doc, k = _kit(rng, pal, W, H, look, faces=True)
    gy = H * 0.94
    k.u = H * 0.56 / 100
    n = rng.choice([2, 2, 3])
    xs = [W * 0.3, W * 0.7] if n == 2 else [W * 0.2, W * 0.5, W * 0.8]
    poses = ["wave", "point", "phone_look", "think", "stand", "thumbs_up", "shrug"]
    specs = [(x, gy, rng.choice(poses), 1 if x < W * 0.5 else -1, None) for x in xs]
    J = PS._people(doc, k, rng, specs)
    bw, bh = W * (0.22 if n == 2 else 0.18), H * 0.17
    for i, j in enumerate(J):
        ht = j["_anchors"]["head_top"]
        side = 1 if xs[i] < W * 0.5 else -1
        bx = ht[0] - bw * 0.5 + side * bw * 0.25
        bx = max(W * 0.03, min(W * 0.97 - bw, bx))
        by = ht[1] - bh * 1.55 - (i % 2) * H * 0.04
        col = k.cols[i % len(k.cols)]
        if look in ("ink", "bold"):
            col = "#FFFFFF" if i % 2 == 0 else mix(k.cols[0], "#FFFFFF", 0.4)
        _plain_bubble(doc, k, bx, by, bw, bh, -side, col)
        what = rng.choice(["dots", "icon", "lines", "icon"])
        fg = "#FFFFFF" if look in ("vivid", "trio") else k.ink
        cx_, cy_ = bx + bw / 2, by + bh / 2
        if what == "dots":
            for t in range(3):
                doc.add("Front", Shape(circle(cx_ + (t - 1) * bw * 0.16, cy_, bh * 0.09), fill=fg))
        elif what == "lines":
            for t in range(2):
                ww = bw * (0.6 if t == 0 else 0.4)
                doc.add("Front", Shape(rounded_rect(cx_ - bw * 0.3, cy_ - bh * 0.18 + t * bh * 0.3, ww, bh * 0.12, bh * 0.06), fill=fg))
        else:
            PS._icon(doc, k, rng.choice(["heart", "check", "star", "bulb", "coin", "percent"]), cx_, cy_, bh * 0.3, layer="Front")
    return doc, _info("conversation", k.cols, k.bg)


SHAPE_PALS = [["#FF6B6B", "#4ECDC4", "#FFD166", "#5D5FEF", "#2B2D42"], ["#F28482", "#84A59D", "#F6BD60", "#3D405B", "#F5CAC3"],
              ["#EF476F", "#118AB2", "#FFD166", "#06D6A0", "#073B4C"], ["#E76F51", "#2A9D8F", "#E9C46A", "#264653", "#F4A261"]]
# arm and leg angles in degrees from straight down: left arm, right arm, left leg, right leg
SHAPE_POSES = {"stand": (8, 8, 4, 4), "wave": (10, 150, 4, 4), "cheer": (145, 145, 10, 10), "point": (12, 88, 4, 4),
               "walk": (28, -28, -18, 18), "jump": (130, 135, 28, 32), "hips": (40, 40, 6, 6), "shrug": (60, 60, 4, 4)}


def _shape_person(doc, x, gy, s, rng, cols, skin, face, layer="People"):
    """A geometric person about s tall: legs, a body made of one shape, arms and a round head with a hair shape."""
    def arc_points(cx, cy, r, a0, a1, n=24):            # plain points round a circle, from a0 to a1
        return [(cx + math.cos(a0 + (a1 - a0) * i / n) * r, cy + math.sin(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]
    body_c = rng.choice(cols[:4])
    leg_c = min(cols, key=luminance)                     # legs in the palette's darkest colour, never skin-like
    la, ra, ll, rl = SHAPE_POSES[rng.choice(list(SHAPE_POSES))]
    lw = s * 0.075
    hip_y, sh_y = gy - s * 0.42, gy - s * 0.74
    for ang, sx in ((ll, -1), (rl, 1)):
        a = math.radians(ang) * sx
        hx = x + sx * s * 0.06
        doc.add(layer, Shape(polygon([(hx, hip_y), (hx + math.sin(a) * s * 0.4, hip_y + math.cos(a) * s * 0.4)], closed=False),
                             stroke=leg_c, width=lw, cap="round"))
    kind = rng.choice(["rect", "triangle", "circle", "pill", "semi", "trap"])
    bw = s * 0.3
    top, bot = sh_y, hip_y + s * 0.04
    if kind == "rect":
        path = rounded_rect(x - bw / 2, top, bw, bot - top, s * 0.05)
    elif kind == "triangle":
        path = polygon([(x, top - s * 0.02), (x + bw * 0.75, bot), (x - bw * 0.75, bot)])
    elif kind == "circle":
        path = circle(x, (top + bot) / 2, (bot - top) * 0.58)
    elif kind == "pill":
        path = rounded_rect(x - bw * 0.42, top, bw * 0.84, bot - top, bw * 0.42)
    elif kind == "semi":
        path = polygon(arc_points(x, bot, bw * 0.62, math.pi, math.tau))
    else:
        path = polygon([(x - bw * 0.35, top), (x + bw * 0.35, top), (x + bw * 0.6, bot), (x - bw * 0.6, bot)])
    for ang, sx in ((la, -1), (ra, 1)):
        a = math.radians(ang) * sx
        shx = x + sx * bw * 0.36
        y0 = sh_y + s * 0.04
        doc.add(layer, Shape(polygon([(shx, y0), (shx + math.sin(a) * s * 0.25, y0 + math.cos(a) * s * 0.25)], closed=False),
                             stroke=skin, width=lw * 0.85, cap="round"))
    doc.add(layer, Shape(path, fill=body_c))
    hr = s * 0.11
    hy = sh_y - hr * 1.25
    hair = rng.choice(["cap", "bun", "none", "long", "cap"])
    hair_c = rng.choice(["#2B2D42", "#4A3022", "#1E1A1C", "#A0632F", cols[3] if len(cols) > 3 else "#2B2D42"])
    if hair == "long":
        doc.add(layer, Shape(rounded_rect(x - hr * 1.12, hy - hr * 1.0, hr * 2.24, hr * 2.4, hr), fill=hair_c))
    doc.add(layer, Shape(circle(x, hy, hr), fill=skin))
    if hair in ("cap", "bun", "long"):
        doc.add(layer, Shape(polygon(arc_points(x, hy - hr * 0.05, hr * 1.06, math.pi, math.tau)), fill=hair_c))
    if hair == "bun":
        doc.add(layer, Shape(circle(x, hy - hr * 1.25, hr * 0.45), fill=hair_c))
    if face:
        for ex in (-0.36, 0.36):
            doc.add(layer, Shape(circle(x + ex * hr, hy + hr * 0.15, hr * 0.11), fill="#2B2D42"))
        doc.add(layer, Shape(smooth_open([(x - hr * 0.3, hy + hr * 0.45), (x, hy + hr * 0.62), (x + hr * 0.3, hy + hr * 0.45)]),
                             stroke="#2B2D42", width=hr * 0.09, cap="round"))


def shape_people(rng, W, H, pal):
    """A row (or two) of geometric people on white or a soft tint, no outlines."""
    from . import params
    cols = list(rng.choice(SHAPE_PALS))
    bg = rng.choice(["#FFFFFF", "#FFFFFF", mix(cols[2], "#FFFFFF", 0.85), "#F6F1EA"])
    doc = Doc(W, H, bg)
    for name in ("Background", "People", "Decor"):
        doc.layer(name)
    mode = getattr(params.get(), "people_faces", "auto") or "auto"
    face = mode != "off" and (mode == "on" or rng.random() < 0.5)
    skins = ["#F6D2B5", "#EBB892", "#D49A6A", "#B8784A", "#8C5A36", "#6B4226"]
    rows = rng.choice([1, 2])
    n = rng.choice([3, 4, 4]) if rows == 1 else rng.choice([4, 5])
    gap = W * 0.86 / n
    s_ = min(H * (0.62 if rows == 1 else 0.36), gap * 1.25)      # as big as fits without arms touching
    tops = []
    for r in range(rows):
        if rows == 1:
            gy = H * 0.5 + s_ * 0.52                   # the figure (feet to hair, about s tall) centred
        else:
            gy = H * (0.47 if r == 0 else 0.94)
        tops.append(gy - s_ * 1.05)
        for i in range(n):
            x = W * 0.5 + (i - (n - 1) / 2) * gap
            _shape_person(doc, x, gy, s_, rng, cols, rng.choice(skins), face)
    for _ in range(rng.randint(4, 8)):                  # confetti dots in the space above the heads
        x, y = rng.uniform(W * 0.05, W * 0.95), rng.uniform(H * 0.04, max(H * 0.06, tops[0] - H * 0.03))
        doc.add("Decor", Shape(circle(x, y, H * 0.012), fill=rng.choice(cols[:4])))
    return doc, _info("shape_people", cols, bg)


GENERATORS = {"vivid_set": vivid_set, "trio": trio, "ink_bust": ink_bust, "big_prop": big_prop, "avatars": avatars,
              "empty_state": empty_state, "people_pattern": people_pattern, "onboarding": onboarding, "doodle_kit": doodle_kit, "office_set": office_set,
              "pose_sheet": pose_sheet, "team_group": team_group, "conversation": conversation, "shape_people": shape_people}
