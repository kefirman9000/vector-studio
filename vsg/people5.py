"""People drawn in their own styles (not the people engine), attached to the Character styles category:
  riso_people - risograph-printed portraits: each part printed in one of two or three inks, mixing where they
                overlap, slightly off register and speckled with paper grain
Every portrait is put together at random (hair, build, features, clothes, glasses, beard), so sets don't repeat.
"""
import math

from .core import Doc, Shape, circle, luminance

STYLES = {
    "riso_people": "Risograph printed people portraits",
    "halftone_people": "CMYK halftone print people portraits",
}

SUBJECTS = {
    "halftone_people": ("CMYK Halftone Print People Portraits Retro Comic Style",
                        ["halftone", "cmyk", "pop art", "comic", "retro print", "portraits", "diverse people"]),
    "riso_people": ("Risograph Print People Portraits In Overlapping Inks",
                    ["risograph", "riso print", "overprint", "portraits", "diverse people", "grainy", "retro print"]),
}


def _info(style, colors, bg, layout):
    title, tags = SUBJECTS[style]
    extra = {"pattern": " Seamless Pattern", "row": "", "sheet": " Set", "crowd": " Crowd", "single": ""}[layout]
    d = {"kind": "background", "style": style, "subject": title + extra, "motifs": tags[:5],
         "tags": tags + ["people", "portrait", "characters", "vector illustration", "faces", "avatar set"],
         "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 3,
         "ss_categories": ["People", "Arts"]}
    if layout == "pattern":
        d["repeats"] = (1, 1)
    return d




def _ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=40):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


# ================================================================ riso people
RISO = [("#FF48B0", "#0078BF", "#FFE800"), ("#FF665E", "#3255A4", "#FFE800"), ("#00A95C", "#FF48B0", "#FFE800"),
        ("#F15060", "#00838A", "#FFB511"), ("#765BA7", "#FF6C2F", "#FFE800"), ("#0078BF", "#FF6C2F", "#FFE800")]
PAPERS = ["#F5EFE3", "#FBF7EF", "#F2EDE4"]


def _offset_line(pts, w):
    import pyclipper as pc
    from .overprint import SC
    o = pc.PyclipperOffset()
    o.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pc.JT_ROUND, pc.ET_OPENROUND)
    return o.Execute(w / 2 * SC)


def _poly(pts):
    from .overprint import SC
    import pyclipper as pc
    p = [(int(x * SC), int(y * SC)) for x, y in pts]
    if not pc.Orientation(p):
        p = p[::-1]
    return [p]


def _knock(disc, sil):
    """The disc with the portrait cut out of it, so faces print in their own ink and don't mix with the disc."""
    import pyclipper as pc
    from .overprint import _union
    c = pc.Pyclipper()
    c.AddPaths(disc, pc.PT_SUBJECT, True)
    c.AddPaths(_union(sil), pc.PT_CLIP, True)
    return c.Execute(pc.CT_DIFFERENCE, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _shift(polys, dx, dy):
    from .overprint import SC
    return [[(x + int(dx * SC), y + int(dy * SC)) for x, y in p] for p in polys]


def riso_people(rng, W, H, pal, halftone=False):
    from .overprint import _union, _draw_regions, SC
    from .retro3d import seal
    inks = list(rng.choice(RISO)) if not halftone else ["#EC008C", "#00AEEF", "#FFE600"]
    paper = rng.choice(PAPERS)
    doc = Doc(W, H, paper)
    plates = [[], [], []] + ([[]] if halftone else [])
    feat = 3 if halftone else None
    dark, mid, light = 1, 0, 2                          # ink order: (mid, dark, light) in each set
    if luminance(inks[0]) < luminance(inks[1]) and not halftone:   # halftone: magenta stays the mid ink (pink cheeks)
        dark, mid = 0, 1
    m = min(W, H)
    for _ in range(8):                                  # rolls kept so saved seeds still give the same picture
        rng.random()
    layout = rng.choice(["abs_single", "abs_duo", "abs_trio", "abs_grid", "abs_duo"])
    _abstract_page(rng, W, H, plates, dark, mid, light, feat, layout)
    layout = {"abs_single": "single", "abs_duo": "row", "abs_trio": "row", "abs_grid": "sheet"}[layout]
    plates = [_union(p) for p in plates]
    if halftone:
        key = plates.pop()
        plates = [_halftone_plate(rng, W, H, P, ang) for P, ang in zip(plates, (75, 15, 0))]
        _draw_regions(doc, W, H, plates, inks, paper, "multiply")
        doc.layer("Key")
        if key:
            from .overprint import _to_path
            doc.add("Key", Shape(evenodd=False, path=_to_path(key), fill="#231F20"))
        seal(doc, W, H)
        return doc, _info("halftone_people", inks, paper, layout)
    _draw_regions(doc, W, H, plates, inks, paper, "multiply")
    # paper grain: tiny specks of paper over the ink
    doc.layer("Grain")
    for _ in range(int(2600 * W * H / 4800 / 3600)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Grain", Shape(circle(x, y, m * rng.uniform(0.0007, 0.0018)), fill=paper))
    seal(doc, W, H)
    return doc, _info("riso_people", inks, paper, layout)


# ---------------------------------------------------------------- abstract portraits
def _arch(x0, y0, x1, y1, n=24):
    """A tall arch: a half circle on top of a rectangle."""
    r = (x1 - x0) / 2
    top = [(x0 + r + math.cos(math.pi + math.pi * i / n) * r, y0 + r + math.sin(math.pi + math.pi * i / n) * r) for i in range(n + 1)]
    return top + [(x1, y1), (x0, y1)]


def _abstract_bust(rng, cx, hy, r, plates, dark, mid, light, feat):
    """One portrait reduced to a few big flat shapes, each printed slightly out of place, so it reads as a collage:
    a two-tone split face, a hair shape, an echo of the head in another ink, and a handful of bold features."""
    fd = dark if feat is None else feat
    j = lambda: (rng.uniform(-0.2, 0.2) * r, rng.uniform(-0.16, 0.16) * r)    # every shape its own slip

    def put(pts, i, slip=True):
        ox, oy = j() if slip else (0, 0)
        plates[i].extend(_poly([(x + ox, y + oy) for x, y in pts]))

    def line(pts, i, w):
        plates[i].extend(_offset_line(pts, w))
    rx = r * rng.uniform(0.78, 0.92)
    ys = hy + r * 1.35
    bw = r * rng.uniform(1.4, 1.9)
    sil = _poly(_ell(cx, hy, rx * 1.15, r * 1.12)) + _poly(_arch(cx - bw * 1.1, ys - r * 0.1, cx + bw * 1.1, hy + r * 6))
    shirt = rng.choice([mid, dark])
    body = rng.choice(["arch", "slope", "round"])
    if body == "arch":
        put(_arch(cx - bw, ys, cx + bw, hy + r * 6), shirt)
    elif body == "slope":
        put([(cx - r * 0.4, ys - r * 0.05), (cx + r * 0.4, ys - r * 0.05), (cx + bw * 1.15, ys + r * 1.6), (cx + bw * 1.15, hy + r * 6),
             (cx - bw * 1.15, hy + r * 6), (cx - bw * 1.15, ys + r * 1.6)], shirt)
    else:
        put(_ell(cx, ys + r * 2.4, bw * 1.1, r * 2.6), shirt)
    if rng.random() < 0.5:                             # a second ink over half the body
        s_ = rng.choice((-1, 1))
        put([(cx, ys - r * 0.2), (cx + s_ * bw * 1.3, ys - r * 0.2), (cx + s_ * bw * 1.3, hy + r * 6), (cx, hy + r * 6)],
            light if shirt != light else mid)
    put([(cx - r * 0.3, hy + r * 0.6), (cx + r * 0.3, hy + r * 0.6), (cx + r * 0.32, ys + r * 0.3), (cx - r * 0.32, ys + r * 0.3)], light)
    hair_ink = rng.choice([k for k in (dark, mid) if k != shirt] + [dark])
    hk = rng.choice(["cap", "cloud", "long", "bun", "side", "none"])
    if hk in ("cloud", "long"):                        # hair behind the head, cut away where the face is
        shape = _ell(cx + rng.uniform(-0.2, 0.2) * r, hy - r * 0.35, rx * 1.55, r * 1.3) if hk == "cloud" else \
            _arch(cx - rx * 1.25, hy - r * 1.15, cx + rx * 1.25, hy + r * 1.8)
        ox, oy = j()
        plates[hair_ink].extend(_knock(_poly([(x + ox, y + oy) for x, y in shape]), _poly(_ell(cx, hy, rx, r))))
    elif hk == "bun":
        put(_ell(cx, hy - r * 1.25, r * 0.45, r * 0.45), hair_ink)
    # the face, then a second ink over part of it (left, right, top or a diagonal)
    put(_ell(cx, hy, rx, r), light, slip=False)
    split = rng.choice(["left", "right", "diag", "lower"])
    half = {"left": lambda a: math.cos(a) < 0, "right": lambda a: math.cos(a) > 0}
    if split in half:
        pts = [(cx, hy - r)] + [p for p in _ell(cx, hy, rx, r, n=48) if half[split](math.atan2(p[1] - hy, p[0] - cx))] + [(cx, hy + r)]
        pts = sorted(pts, key=lambda q: math.atan2(q[1] - hy, q[0] - cx))
        put(pts, mid)
    elif split == "diag":
        import pyclipper as pc
        from .overprint import SC
        c = pc.Pyclipper()
        c.AddPaths(_poly(_ell(cx, hy, rx, r)), pc.PT_SUBJECT, True)
        s_ = rng.choice((-1, 1))
        c.AddPaths(_poly([(cx - 3 * r, hy + s_ * 2 * r), (cx + 3 * r, hy - s_ * 2 * r), (cx + 3 * r, hy + 3 * r), (cx - 3 * r, hy + 3 * r)]), pc.PT_CLIP, True)
        plates[mid].extend(c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO))
    else:
        put(_ell(cx, hy + r * 0.55, rx * 0.9, r * 0.45), mid)
    if hk == "cap":
        put(_ell(cx, hy - r * 0.15, rx * 1.12, r * 1.0, math.pi, 2 * math.pi, 24), hair_ink)
    elif hk == "side":
        s_ = rng.choice((-1, 1))
        put([(cx - s_ * rx * 1.1, hy + r * 0.3)] + _ell(cx, hy - r * 0.1, rx * 1.12, r * 1.02, math.pi * (1.0 if s_ > 0 else 0.5), math.pi * (1.5 if s_ > 0 else 1.0) + math.pi * 0.5, 20)
            + [(cx + s_ * rx * 0.2, hy - r * 0.3)], hair_ink)
    if rng.random() < 0.45:                            # an echo of the head in another ink, off to one side
        ox, oy = rng.choice((-1, 1)) * r * rng.uniform(0.25, 0.5), -r * rng.uniform(0.05, 0.3)
        plates[rng.choice([dark, mid])].extend(_poly([(x + ox, y + oy) for x, y in _ell(cx, hy, rx * 0.9, r * 0.9, n=48)]))
    # no drawn features: at most one simple shape in a colour, or nothing at all
    fk = rng.choice(["none", "none", "dot", "dots", "moon", "oval", "bar", "cheek"])
    ink = rng.choice([dark, mid])
    ey = hy + r * rng.uniform(-0.05, 0.15)
    sp = rx * 0.42
    if fk == "dot":
        x = cx + rng.choice((-1, 1)) * sp
        put(_ell(x, ey, r * 0.17, r * 0.17, n=24), ink)
    elif fk == "dots":
        for s_ in (-1, 1):
            put(_ell(cx + s_ * sp, ey, r * 0.11, r * 0.11, n=20), ink)
    elif fk == "moon":
        a0 = rng.choice([0.0, math.pi])
        put(_ell(cx + rng.choice((-1, 1)) * sp * 0.8, ey, r * 0.3, r * 0.3, a0, a0 + math.pi, 20), ink)
    elif fk == "oval":
        put(_ell(cx + rng.uniform(-0.15, 0.15) * r, hy + r * 0.58, r * 0.26, r * 0.11, n=24), ink)
    elif fk == "bar":
        x = cx + rng.uniform(-0.2, 0.2) * r
        put([(x - r * 0.06, hy - r * 0.45), (x + r * 0.06, hy - r * 0.45), (x + r * 0.06, hy + r * 0.4), (x - r * 0.06, hy + r * 0.4)], ink)
    elif fk == "cheek":
        put(_ell(cx + rng.choice((-1, 1)) * rx * 0.5, hy + r * 0.35, r * 0.22, r * 0.22, n=24), mid)
    return sil


def _abstract_page(rng, W, H, plates, dark, mid, light, feat, layout):
    """Big colour blocks across the page, then one to six abstract portraits over them."""
    m = min(W, H)
    for _ in range(rng.randint(2, 3) if layout != "abs_grid" else 0):   # backdrop blocks that run through the portraits
        k = rng.choice(["half", "band", "quarter", "disc", "stripes"])
        ink = rng.choice([mid, dark, light])
        if k == "half":
            side = rng.choice(["l", "r", "t", "b"])
            R = m * rng.uniform(0.35, 0.6)
            cx, cy = {"l": (0, H * rng.uniform(0.3, 0.7)), "r": (W, H * rng.uniform(0.3, 0.7)),
                      "t": (W * rng.uniform(0.3, 0.7), 0), "b": (W * rng.uniform(0.3, 0.7), H)}[side]
            plates[ink].extend(_poly(_ell(cx, cy, R, R, n=60)))
        elif k == "band":
            x = W * rng.uniform(0.1, 0.8)
            w = W * rng.uniform(0.08, 0.2)
            plates[ink].extend(_poly([(x, 0), (x + w, 0), (x + w, H), (x, H)]))
        elif k == "quarter":
            corner = rng.choice([(0, 0), (W, 0), (0, H), (W, H)])
            R = m * rng.uniform(0.4, 0.7)
            plates[ink].extend(_poly(_ell(corner[0], corner[1], R, R, n=60)))
        elif k == "disc":
            R = m * rng.uniform(0.2, 0.32)
            plates[ink].extend(_poly(_ell(W * rng.uniform(0.2, 0.8), H * rng.uniform(0.2, 0.6), R, R, n=60)))
        else:
            n = rng.randint(4, 7)
            y0 = H * rng.uniform(0.0, 0.5)
            h = H * rng.uniform(0.025, 0.045)
            for i in range(n):
                y = y0 + i * h * 2
                plates[ink].extend(_poly([(0, y), (W, y), (W, y + h), (0, y + h)]))
    if layout == "abs_single":
        r = H * 0.25
        specs = [(W * rng.uniform(0.38, 0.62), H * 0.38, r)]
    elif layout == "abs_duo":
        r = min(W * 0.16, H * 0.22)
        specs = [(W * 0.32, H * 0.42, r), (W * 0.68, H * 0.42 + rng.uniform(-0.1, 0.1) * r, r)]
    elif layout == "abs_trio":
        r = min(W * 0.11, H * 0.2)
        specs = [(W * (0.2 + 0.3 * i), H * 0.45 + (r * 0.3 if i == 1 else 0), r) for i in range(3)]
    else:
        nc, nr = (3, 2) if W >= H else (2, 3)
        cw, ch = W / nc, H / nr
        r = min(cw, ch) * 0.2
        specs = []
        for jy in range(nr):
            for ix in range(nc):
                specs.append((cw * (ix + 0.5), ch * jy + ch * 0.4, r))
        from .overprint import _union
    for cx, hy, r in specs:
        if layout == "abs_grid":
            sub = [[] for _ in plates]
            sil = _abstract_bust(rng, cx, hy, r, sub, dark, mid, light, feat)
            ix, jy = int(cx // (W / (3 if W >= H else 2))), int(hy // (H / (2 if W >= H else 3)))
            cw, ch = W / (3 if W >= H else 2), H / (2 if W >= H else 3)
            box = _poly([(cw * ix + m * 0.012, ch * jy + m * 0.012), (cw * (ix + 1) - m * 0.012, ch * jy + m * 0.012),
                         (cw * (ix + 1) - m * 0.012, ch * (jy + 1) - m * 0.012), (cw * ix + m * 0.012, ch * (jy + 1) - m * 0.012)])
            import pyclipper as pc
            tile = rng.choice([mid, dark, light])
            sub[tile].extend(_knock(box, sil))          # the tile printed around the portrait, not under it
            for k in range(len(plates)):
                if sub[k]:
                    c = pc.Pyclipper()
                    c.AddPaths(_union(sub[k]), pc.PT_SUBJECT, True)
                    c.AddPaths(box, pc.PT_CLIP, True)
                    plates[k].extend(c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO))
        else:
            sub = [[] for _ in plates]
            _abstract_bust(rng, cx, hy, r, sub, dark, mid, light, feat)
            if rng.random() < 0.5:                       # sliced into strips, each nudged along
                import pyclipper as pc
                from .overprint import _union, SC
                n = rng.choice([2, 3, 4])
                vert = rng.random() < 0.6
                x0, x1, y0, y1 = cx - r * 3, cx + r * 3, hy - r * 2.5, H * 1.2
                for i in range(n):
                    if vert:
                        a_, b_ = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                        box = _poly([(a_, -H), (b_, -H), (b_, H * 2), (a_, H * 2)])
                        if i == 0:
                            box = _poly([(-W, -H), (b_, -H), (b_, H * 2), (-W, H * 2)])
                        if i == n - 1:
                            box = _poly([(a_, -H), (W * 2, -H), (W * 2, H * 2), (a_, H * 2)])
                        sx, sy = 0, rng.uniform(-0.25, 0.25) * r
                    else:
                        a_, b_ = y0 + (r * 4) * i / n, y0 + (r * 4) * (i + 1) / n
                        box = _poly([(-W, a_ if i else -H), (W * 2, a_ if i else -H), (W * 2, b_ if i < n - 1 else H * 2), (-W, b_ if i < n - 1 else H * 2)])
                        sx, sy = rng.uniform(-0.3, 0.3) * r, 0
                    for k in range(len(plates)):
                        if sub[k]:
                            c = pc.Pyclipper()
                            c.AddPaths(_union(sub[k]), pc.PT_SUBJECT, True)
                            c.AddPaths(box, pc.PT_CLIP, True)
                            plates[k].extend(_shift(c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO), sx, sy))
            else:
                for k in range(len(plates)):
                    plates[k].extend(sub[k])


def _halftone_plate(rng, W, H, polys, ang_deg):
    """A solid plate turned into round halftone dots on a screen at the given angle. The dots grow towards one side
    of the page, so each colour shades from light to full, like an old print."""
    import numpy as np
    from PIL import Image, ImageDraw
    import pyclipper as pc
    from .overprint import SC, _union
    if not polys:
        return []
    sp = min(W, H) / 105
    sc = 4.0 / sp                                       # mask resolution: four pixels per screen step
    mw, mh = int(W * sc) + 2, int(H * sc) + 2
    img = Image.new("1", (mw, mh), 0)
    dr = ImageDraw.Draw(img)
    for p in sorted(polys, key=lambda q: -abs(pc.Area(q))):
        dr.polygon([(x / SC * sc, y / SC * sc) for x, y in p], fill=1 if pc.Orientation(p) else 0)
    mask = np.array(img, bool)
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    g = rng.uniform(0, 2 * math.pi)
    gx, gy = math.cos(g), math.sin(g)
    n = int(math.hypot(W, H) / sp / 2) + 3
    dots = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x = W / 2 + (i * ca - j * sa) * sp
            y = H / 2 + (i * sa + j * ca) * sp
            if not (-sp < x < W + sp and -sp < y < H + sp):
                continue
            px, py = int(x * sc), int(y * sc)
            if not (0 <= px < mw and 0 <= py < mh) or not mask[py, px]:
                continue
            t = ((x - W / 2) * gx + (y - H / 2) * gy) / math.hypot(W, H) + 0.5
            dens = 0.22 + 0.78 * min(1.0, max(0.0, t)) ** 0.8
            rad = sp * 0.5 * math.sqrt(dens) * 1.18
            dots.append([(int((x + rad * math.cos(2 * math.pi * k / 14)) * SC), int((y + rad * math.sin(2 * math.pi * k / 14)) * SC)) for k in range(14)])
    return _union(dots)


def halftone_people(rng, W, H, pal):
    return riso_people(rng, W, H, pal, halftone=True)


GENERATORS = {"riso_people": riso_people, "halftone_people": halftone_people}
