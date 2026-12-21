"""People drawn in their own styles (not the people engine), attached to the Character styles category:
  pixel_people  - 8-bit pixel art characters: a sheet, a little pixel street scene or a seamless pattern
  chibi_people  - big-head kawaii characters with dot eyes and blush: a sheet, a group or a seamless pattern
Every character is put together at random from hair, skin, clothes, pose and a held object, so sets don't repeat.
"""
import math

from .core import Doc, Shape, circle, ellipse, rect, rounded_rect, polygon, smooth_closed, mix, luminance, Path

STYLES = {
    "pixel_people": "8-bit pixel art people",
    "chibi_people": "Cute big-head chibi people",
}

SUBJECTS = {
    "pixel_people": ("8 Bit Pixel Art People Characters Set",
                     ["pixel art", "8 bit", "retro game", "pixel characters", "video game", "sprites", "arcade"]),
    "chibi_people": ("Cute Kawaii Chibi People Characters Set",
                     ["chibi", "kawaii", "cute characters", "cartoon people", "big head", "children", "happy people"]),
}

SKINS = ["#FFE0CC", "#F6C8A6", "#E8B08A", "#C98A63", "#A86B4A", "#8A5236", "#6B3E28"]
HAIRS = ["#2A1D1A", "#4A2E22", "#7A4A2A", "#B5722F", "#E2B66A", "#C9432F", "#1F1B2E", "#D8D8E0", "#6E4FB0", "#F07AB0", "#3D7BD9"]
CLOTHES = ["#F2545B", "#22B5C8", "#F9A826", "#2FBF71", "#7B5CE0", "#FF7AB6", "#3D7BD9", "#FF8A3D", "#16A39A", "#E64980",
           "#FFD43B", "#5C7CFA", "#94D82D", "#845EF7"]
PANTS = ["#2F3A56", "#3D4A6B", "#4A2C4F", "#5B4636", "#1F6F8B", "#2B2233"]


def _info(style, colors, bg, layout):
    title, tags = SUBJECTS[style]
    extra = {"pattern": " Seamless Pattern", "scene": " In A Street Scene", "group": " Group", "sheet": ""}[layout]
    d = {"kind": "background", "style": style, "subject": title + extra, "motifs": tags[:5],
         "tags": tags + ["people", "characters", "vector illustration", "cartoon", "set", "collection"],
         "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 3,
         "ss_categories": ["People", "Objects"]}
    if layout == "pattern":
        d["repeats"] = (1, 1)
    return d


def _seal(doc, w):
    for _, shapes in doc.layers:
        for sh in shapes:
            if sh.fill and not sh.stroke:
                sh.stroke, sh.width, sh.join = sh.fill, w, "miter"


# ================================================================ pixel people
# a sprite is a dict {(col, row): colour} on a 14 x 22 grid, facing the viewer; an outline is added around it

def _sprite(rng):
    skin = rng.choice(SKINS)
    hair = rng.choice(HAIRS[:8] + HAIRS)
    shirt = rng.choice(CLOTHES)
    pants = rng.choice(PANTS + [c for c in CLOTHES if c != shirt][:3])
    shoes = rng.choice(["#2B2233", "#FFFFFF", "#8A5236", rng.choice(CLOTHES)])
    dark = lambda c, t=0.22: mix(c, "#000000", t)
    g = {}

    def put(cells, col):
        for c in cells:
            g[c] = col

    def box(c0, c1, r0, r1):
        return [(c, r) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1)]

    # head with the corners cut off
    head = [c for c in box(4, 9, 2, 8) if c not in ((4, 2), (9, 2), (4, 8), (9, 8))]
    put(head, skin)
    put([(6, 9), (7, 9)], dark(skin, 0.12))          # neck in shadow
    # face
    eye = "#1E1A2E"
    eyes = rng.choice(["dot", "tall", "happy"])
    if eyes == "tall":
        put([(5, 5), (5, 6), (8, 5), (8, 6)], eye)
    elif eyes == "happy":
        put([(5, 5), (8, 5)], eye)
        put([(4, 6), (6, 6)], mix(eye, skin, 0.35)) if False else None
    else:
        put([(5, 5), (8, 5)], eye)
    if rng.random() < 0.6:
        put([(4, 7), (9, 7)], mix(skin, "#FF5A7A", 0.45))   # blush
    put([(6, 7), (7, 7)], rng.choice([dark(skin, 0.35), "#C2414B"]))
    # hair
    hs = rng.choice(["short", "short", "long", "bob", "bun", "afro", "spiky", "pigtails", "cap", "bald", "beanie"])
    top = [(c, 1) for c in range(5, 9)] + [(c, 2) for c in range(4, 10)] + [(4, 3), (9, 3), (5, 3), (8, 3)]
    if hs in ("short", "long", "bob", "bun", "pigtails", "spiky"):
        put(top, hair)
        put([(6, 3), (7, 3)] if rng.random() < 0.5 else [], hair)
    if hs == "long":
        put(box(3, 3, 3, 11) + box(10, 10, 3, 11) + [(4, 4), (9, 4)], hair)
    elif hs == "bob":
        put(box(3, 3, 3, 8) + box(10, 10, 3, 8) + [(4, 4), (9, 4)], hair)
    elif hs == "bun":
        put(box(6, 7, -1, 0) + [(5, 0), (8, 0)], hair)
    elif hs == "pigtails":
        put(box(2, 3, 4, 7) + box(10, 11, 4, 7) + [(2, 8), (11, 8)], hair)
        put([(3, 3), (10, 3)], rng.choice(CLOTHES))
    elif hs == "spiky":
        put([(4, 0), (6, 0), (8, 0), (5, 0), (9, 0), (7, -1), (5, -1)], hair)
    elif hs == "afro":
        put(box(4, 9, -1, 2) + box(3, 10, 0, 3) + [(3, 4), (10, 4), (3, 5), (10, 5), (2, 2), (11, 2), (2, 3), (11, 3)], hair)
    elif hs == "cap":
        cc = rng.choice(CLOTHES)
        put([(c, 1) for c in range(5, 9)] + [(c, 2) for c in range(4, 10)], cc)
        put([(c, 3) for c in range(3, 11)], dark(cc, 0.25))
        put([(4, 4), (9, 4)], hair)
    elif hs == "beanie":
        cc = rng.choice(CLOTHES)
        put([(c, 0) for c in range(5, 9)] + [(c, 1) for c in range(4, 10)] + [(c, 2) for c in range(4, 10)], cc)
        put([(c, 3) for c in range(4, 10)], dark(cc, 0.2))
        put([(6, -1), (7, -1)], "#FFFFFF")
    if rng.random() < 0.18 and hs not in ("pigtails", "long", "bob"):     # a beard
        put([(4, 6), (9, 6), (4, 7), (9, 7), (5, 8), (6, 8), (7, 8), (8, 8), (5, 7), (8, 7)], hair)
    if rng.random() < 0.18:                          # glasses
        put([(4, 5), (6, 5), (7, 5), (9, 5)], "#1E1A2E")
    # body
    dress = rng.random() < 0.2
    put(box(4, 9, 10, 15) + [(3, 10), (10, 10)], shirt)
    put(box(9, 9, 11, 15), dark(shirt, 0.15))           # a shaded side
    neck = rng.choice(["v", "round", "collar", "stripe"])
    if neck == "v":
        put([(6, 10), (7, 10), (6, 11) if False else (6, 10)], "#FFFFFF")
    elif neck == "collar":
        put([(5, 10), (8, 10)], "#FFFFFF")
    elif neck == "stripe":
        put([(c, 12) for c in range(4, 10)] + [(c, 14) for c in range(4, 10)], mix(shirt, "#FFFFFF", 0.55))
    if rng.random() < 0.35:                          # a logo or heart on the chest
        put([(6, 12), (7, 12)], rng.choice(["#FFFFFF", "#FFD43B", "#F2545B"]))
    sleeve = rng.choice(["long", "short"])
    pose = rng.choice(["stand", "stand", "wave", "cheer", "hold"])
    holdc = None

    def arm(side, up):
        x = 3 if side < 0 else 10
        if not up:
            put([(x, 11), (x, 12)], shirt)
            put([(x, 13), (x, 14)], shirt if sleeve == "long" else skin)
            put([(x, 15)], skin)
        else:
            xo = x + side
            put([(x, 10), (xo, 9), (xo, 8)], shirt)
            put([(xo, 7), (xo, 6)], shirt if sleeve == "long" else skin)
            put([(xo, 5)], skin)
    arm(-1, pose == "cheer")
    arm(1, pose in ("wave", "cheer"))
    if pose == "hold":                                 # something held in front: a phone, a cup, a heart, a balloon
        holdc = rng.choice(["phone", "cup", "heart", "balloon"])
        if holdc == "phone":
            put([(10, 13), (11, 13), (11, 14), (10, 14)], "#2B2233")
            put([(11, 13)], "#7FD1F0")
        elif holdc == "cup":
            put([(11, 13), (11, 14), (12, 13), (12, 14)], "#FFFFFF")
            put([(11, 12), (12, 12)], "#8A5236")
        elif holdc == "heart":
            put([(10, 12), (12, 12), (10, 13), (11, 13), (12, 13), (11, 14)], "#F2545B")
        else:
            bc = rng.choice(["#F2545B", "#FFD43B", "#22B5C8", "#7B5CE0"])
            put(box(11, 12, 4, 6) + [(11, 3), (12, 3) if False else (11, 3)], bc)
            put([(11, 7), (11, 8), (11, 9), (11, 10), (11, 11), (11, 12)], "#8A8A99")
            put([(11, 13)], skin)
    # legs
    if dress:
        put(box(3, 10, 16, 17) + box(4, 9, 15, 15), shirt)
        put([(c, 17) for c in range(3, 11)], dark(shirt, 0.15))
        put(box(5, 5, 18, 19) + box(8, 8, 18, 19), skin)
        put([(4, 20), (5, 20), (8, 20), (9, 20)], shoes)
    else:
        shorts = rng.random() < 0.25
        put(box(4, 9, 16, 16) + box(4, 5, 17, 17) + box(8, 9, 17, 17), pants)
        put(box(4, 5, 18, 19) + box(8, 9, 18, 19), skin if shorts else pants)
        put([(3, 20), (4, 20), (5, 20), (8, 20), (9, 20), (10, 20)], shoes)
    return g


def _outline(g, col):
    out = {}
    for (c, r) in g:
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (c + dc, r + dr)
            if k not in g:
                out[k] = col
    return out


def _draw_cells(doc, layer, cells, x0, y0, px):
    """Merge each row's same-coloured runs into one rectangle; a hair of overlap so no seam shows."""
    rows = {}
    for (c, r), col in cells.items():
        rows.setdefault(r, []).append((c, col))
    for r, items in rows.items():
        items.sort()
        i = 0
        while i < len(items):
            c0, col = items[i]
            j = i
            while j + 1 < len(items) and items[j + 1][0] == items[j][0] + 1 and items[j + 1][1] == col:
                j += 1
            c1 = items[j][0]
            doc.add(layer, Shape(rect(x0 + c0 * px, y0 + r * px, (c1 - c0 + 1) * px + px * 0.03, px * 1.03), fill=col))
            i = j + 1


def _pixel_char(doc, rng, x, gy, px, ink, layer="People", flip=False):
    """One sprite standing with its feet on gy, centred on x (14 columns wide)."""
    g = _sprite(rng)
    if flip:
        g = {(13 - c, r): v for (c, r), v in g.items()}
    cells = dict(_outline(g, ink))
    cells.update(g)
    _draw_cells(doc, layer, cells, x - 7 * px, gy - 21 * px, px)


def _pixel_star(doc, layer, x, y, px, col):
    for c, r in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
        doc.add(layer, Shape(rect(x + c * px, y + r * px, px * 1.03, px * 1.03), fill=col))


def _pixel_heart(doc, layer, x, y, px, col):
    cells = [(0, 0), (1, 0), (3, 0), (4, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (2, 3)]
    for c, r in cells:
        doc.add(layer, Shape(rect(x + (c - 2) * px, y + (r - 1.5) * px, px * 1.03, px * 1.03), fill=col))


PIX_BGS = [("#2B1F4A", ["#FFD43B", "#FF7AB6", "#7FD1F0"]), ("#1B2A3A", ["#94D82D", "#FFD43B", "#22B5C8"]),
           ("#FFF3D6", ["#F2545B", "#22B5C8", "#7B5CE0"]), ("#E8F6FF", ["#5C7CFA", "#FF8A3D", "#F2545B"]),
           ("#FFE3EE", ["#E64980", "#845EF7", "#16A39A"]), ("#101418", ["#FF5A7A", "#4DD4FF", "#FFE066"])]


def pixel_people(rng, W, H, pal):
    layout = rng.choice(["sheet", "sheet", "scene", "pattern"])
    bg, deco = rng.choice(PIX_BGS)
    ink = "#141022" if luminance(bg) > 0.4 else "#05040A"
    doc = Doc(W, H, bg)
    for n in ("Background", "Decor", "People", "Front"):
        doc.layer(n)
    if layout == "sheet":
        cols, rows = rng.choice([(4, 2), (5, 2), (4, 3), (6, 3)])
        cw, ch = W / cols, H / rows
        px = min(cw / 18, ch / 26)
        tile = rng.random() < 0.5
        for j in range(rows):
            for i in range(cols):
                cx, gy = cw * (i + 0.5), ch * j + ch * 0.5 + 11 * px
                if tile:                                 # a rounded tile behind each character
                    tc = mix(rng.choice(deco), bg, 0.7)
                    doc.add("Background", Shape(rounded_rect(cx - 8.5 * px, gy - 23.5 * px, 17 * px, 25 * px, px * 1.5), fill=tc))
                else:                                    # a pixel shadow under the feet
                    sc = mix(bg, "#000000", 0.15) if luminance(bg) > 0.4 else mix(bg, "#FFFFFF", 0.12)
                    doc.add("Background", Shape(rect(cx - 5 * px, gy, 10 * px, px), fill=sc))
                    doc.add("Background", Shape(rect(cx - 3 * px, gy + px, 6 * px, px), fill=sc))
                _pixel_char(doc, rng, cx, gy, px, ink, flip=rng.random() < 0.5)
        _seal(doc, px * 0.02)
        return doc, _info("pixel_people", deco, bg, "sheet")
    if layout == "scene":
        px = H / 70
        # a stepped sky, pixel clouds, a skyline and a pavement
        sky = rng.choice([["#6EC6FF", "#8FD4FF", "#B5E3FF", "#D9F1FF"], ["#2B1F4A", "#4A2C6B", "#7A3B7E", "#C2557E"],
                          ["#FF9F68", "#FFB98A", "#FFD3AE", "#FFE9D6"]])
        bg = sky[0]
        doc.background = bg
        for i, c in enumerate(sky):
            doc.add("Background", Shape(rect(0, H * (0.18 * i), W, H), fill=c))
        for _ in range(rng.randint(3, 5)):
            cx, cy = rng.uniform(0, W), rng.uniform(H * 0.05, H * 0.3)
            for (c0, c1, r) in ((-3, 3, 0), (-5, 5, 1), (-6, 6, 2)):
                doc.add("Decor", Shape(rect(cx + c0 * px * 1.5, cy + r * px * 1.5, (c1 - c0) * px * 1.5, px * 1.55), fill="#FFFFFF"))
        bc = mix(sky[0], "#1E1A2E", 0.45)
        x = 0.0
        base = H * 0.72
        while x < W:
            w = px * rng.randint(8, 16)
            h = px * rng.randint(10, 26)
            doc.add("Decor", Shape(rect(x, base - h, w + px * 0.05, h), fill=bc))
            for wy in range(int(h / (px * 3)) - 1):
                for wx in range(int(w / (px * 3))):
                    if rng.random() < 0.5:
                        doc.add("Decor", Shape(rect(x + px + wx * 3 * px, base - h + px * 2 + wy * 3 * px, px, px * 1.5), fill="#FFE066"))
            x += w
        doc.add("Background", Shape(rect(0, base, W, H), fill="#8A8FA3"))
        doc.add("Background", Shape(rect(0, base, W, px * 1.03), fill="#B5BACB"))
        for i in range(0, int(W / px) + 1, 6):
            doc.add("Background", Shape(rect(i * px, base + px * 7, px * 3, px), fill="#B5BACB"))
        gy = H * 0.95
        x = rng.uniform(px * 6, px * 12)
        while x < W - px * 7:
            _pixel_char(doc, rng, x, gy - rng.choice([0, 0, px * 2]), px, ink, flip=rng.random() < 0.5)
            x += px * rng.uniform(15, 22)
        _seal(doc, px * 0.02)
        return doc, _info("pixel_people", sky, bg, "scene")
    # a seamless pattern: an offset grid of characters with stars and hearts between, nothing over the edge
    cols, rows = rng.choice([(4, 3), (5, 3), (6, 4)])
    cw, ch = W / cols, H / rows
    px = min(cw / 22, ch / 30)
    for j in range(rows):
        for i in range(cols):
            off = cw * 0.5 if j % 2 else 0.0
            cx = cw * (i + 0.5) + off
            if cx + 8 * px > W:
                continue
            gy = ch * (j + 0.5) + 11 * px
            _pixel_char(doc, rng, cx, gy, px, ink, flip=rng.random() < 0.5)
            dx, dy = cx + cw * 0.5, ch * j + ch * 0.1
            if px * 3 < dx < W - px * 3 and dy > px * 3:
                (_pixel_heart if rng.random() < 0.5 else _pixel_star)(doc, "Decor", dx, dy, px * 0.9, rng.choice(deco))
    _seal(doc, px * 0.02)
    return doc, _info("pixel_people", deco, bg, "pattern")


# ================================================================ chibi people
def _capsule(x0, y0, x1, y1, r, n=10):
    a = math.atan2(y1 - y0, x1 - x0)
    pts = []
    for i in range(n + 1):
        t = a + math.pi / 2 + math.pi * i / n
        pts.append((x0 + math.cos(t) * r, y0 + math.sin(t) * r))
    for i in range(n + 1):
        t = a - math.pi / 2 + math.pi * i / n
        pts.append((x1 + math.cos(t) * r, y1 + math.sin(t) * r))
    return polygon(pts)


def _ell_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


def _chibi(doc, rng, x, gy, R, ink, lw, cols, layer="People"):
    """One chibi standing on gy. R: head radius. Body about 1.5 R tall under a big head."""
    skin = rng.choice(SKINS)
    hair = rng.choice(HAIRS)
    if abs(luminance(hair) - luminance(skin)) < 0.15:
        hair = mix(hair, "#000000", 0.5)
    top = rng.choice(cols)
    bottom = rng.choice(PANTS + [c for c in cols if c != top])
    shoes = rng.choice(["#FFFFFF", "#2B2233", rng.choice(cols)])
    outfit = rng.choice(["tee", "tee", "dress", "hoodie", "overalls"])
    pose = rng.choice(["down", "wave", "cheer", "hold", "hips"])
    S = lambda path, fill, w=lw: Shape(path, fill=fill, stroke=ink, width=w, join="round")
    add = lambda path, fill, w=lw: doc.add(layer, S(path, fill, w))
    leg_h, body_h = R * 0.55, R * 1.0
    hip_y = gy - leg_h
    sh_y = hip_y - body_h
    hy = sh_y - R * 0.78
    hs = rng.choice(["bangs", "bangs", "side", "spiky", "curly", "long", "buns", "pigtails", "bald_cap"])
    # long hair and pigtails hang behind the body
    if hs == "long":
        add(rounded_rect(x - R * 1.02, hy - R * 0.3, R * 2.04, R * 1.95, R * 0.6), hair)
    if hs == "pigtails":
        for s in (-1, 1):
            add(smooth_closed([(x + s * R * 0.85, hy - R * 0.2), (x + s * R * 1.45, hy + R * 0.1), (x + s * R * 1.35, hy + R * 0.85),
                               (x + s * R * 1.0, hy + R * 0.7)], 0.4), hair)
    if hs == "buns":
        for s in (-1, 1):
            add(circle(x + s * R * 0.72, hy - R * 0.82, R * 0.36), hair)
    # legs and shoes
    for s in (-1, 1):
        lx = x + s * R * 0.24
        add(rounded_rect(lx - R * 0.15, hip_y - R * 0.1, R * 0.3, leg_h + R * 0.05, R * 0.12), skin if outfit == "dress" or rng.random() < 0.0 else bottom)
        add(ellipse(lx + s * R * 0.05, gy - R * 0.02, R * 0.24, R * 0.13), shoes)
    # body
    dress = rng.random() < 0.2
    put(box(4, 9, 10, 15) + [(3, 10), (10, 10)], shirt)
    put(box(9, 9, 11, 15), dark(shirt, 0.15))           # a shaded side
    neck = rng.choice(["v", "round", "collar", "stripe"])
    if neck == "v":
        put([(6, 10), (7, 10), (6, 11) if False else (6, 10)], "#FFFFFF")
    elif neck == "collar":
        put([(5, 10), (8, 10)], "#FFFFFF")
    elif neck == "stripe":
        put([(c, 12) for c in range(4, 10)] + [(c, 14) for c in range(4, 10)], mix(shirt, "#FFFFFF", 0.55))
    if rng.random() < 0.35:                          # a logo or heart on the chest
        put([(6, 12), (7, 12)], rng.choice(["#FFFFFF", "#FFD43B", "#F2545B"]))
    sleeve = rng.choice(["long", "short"])
    pose = rng.choice(["stand", "stand", "wave", "cheer", "hold"])
    holdc = None

    def arm(side, up):
        x = 3 if side < 0 else 10
        if not up:
            put([(x, 11), (x, 12)], shirt)
            put([(x, 13), (x, 14)], shirt if sleeve == "long" else skin)
            put([(x, 15)], skin)
        else:
            xo = x + side
            put([(x, 10), (xo, 9), (xo, 8)], shirt)
            put([(xo, 7), (xo, 6)], shirt if sleeve == "long" else skin)
            put([(xo, 5)], skin)
    arm(-1, pose == "cheer")
    arm(1, pose in ("wave", "cheer"))
    if pose == "hold":                                 # something held in front: a phone, a cup, a heart, a balloon
        holdc = rng.choice(["phone", "cup", "heart", "balloon"])
        if holdc == "phone":
            put([(10, 13), (11, 13), (11, 14), (10, 14)], "#2B2233")
            put([(11, 13)], "#7FD1F0")
        elif holdc == "cup":
            put([(11, 13), (11, 14), (12, 13), (12, 14)], "#FFFFFF")
            put([(11, 12), (12, 12)], "#8A5236")
        elif holdc == "heart":
            put([(10, 12), (12, 12), (10, 13), (11, 13), (12, 13), (11, 14)], "#F2545B")
        else:
            bc = rng.choice(["#F2545B", "#FFD43B", "#22B5C8", "#7B5CE0"])
            put(box(11, 12, 4, 6) + [(11, 3), (12, 3) if False else (11, 3)], bc)
            put([(11, 7), (11, 8), (11, 9), (11, 10), (11, 11), (11, 12)], "#8A8A99")
            put([(11, 13)], skin)
    # legs
    if dress:
        put(box(3, 10, 16, 17) + box(4, 9, 15, 15), shirt)
        put([(c, 17) for c in range(3, 11)], dark(shirt, 0.15))
        put(box(5, 5, 18, 19) + box(8, 8, 18, 19), skin)
        put([(4, 20), (5, 20), (8, 20), (9, 20)], shoes)
    else:
        shorts = rng.random() < 0.25
        put(box(4, 9, 16, 16) + box(4, 5, 17, 17) + box(8, 9, 17, 17), pants)
        put(box(4, 5, 18, 19) + box(8, 9, 18, 19), skin if shorts else pants)
        put([(3, 20), (4, 20), (5, 20), (8, 20), (9, 20), (10, 20)], shoes)
    return g


def _outline(g, col):
    out = {}
    for (c, r) in g:
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (c + dc, r + dr)
            if k not in g:
                out[k] = col
    return out


def _draw_cells(doc, layer, cells, x0, y0, px):
    """Merge each row's same-coloured runs into one rectangle; a hair of overlap so no seam shows."""
    rows = {}
    for (c, r), col in cells.items():
        rows.setdefault(r, []).append((c, col))
    for r, items in rows.items():
        items.sort()
        i = 0
        while i < len(items):
            c0, col = items[i]
            j = i
            while j + 1 < len(items) and items[j + 1][0] == items[j][0] + 1 and items[j + 1][1] == col:
                j += 1
            c1 = items[j][0]
            doc.add(layer, Shape(rect(x0 + c0 * px, y0 + r * px, (c1 - c0 + 1) * px + px * 0.03, px * 1.03), fill=col))
            i = j + 1


def _pixel_char(doc, rng, x, gy, px, ink, layer="People", flip=False):
    """One sprite standing with its feet on gy, centred on x (14 columns wide)."""
    g = _sprite(rng)
    if flip:
        g = {(13 - c, r): v for (c, r), v in g.items()}
    cells = dict(_outline(g, ink))
    cells.update(g)
    _draw_cells(doc, layer, cells, x - 7 * px, gy - 21 * px, px)


def _pixel_star(doc, layer, x, y, px, col):
    for c, r in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
        doc.add(layer, Shape(rect(x + c * px, y + r * px, px * 1.03, px * 1.03), fill=col))


def _pixel_heart(doc, layer, x, y, px, col):
    cells = [(0, 0), (1, 0), (3, 0), (4, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2), (2, 3)]
    for c, r in cells:
        doc.add(layer, Shape(rect(x + (c - 2) * px, y + (r - 1.5) * px, px * 1.03, px * 1.03), fill=col))


PIX_BGS = [("#2B1F4A", ["#FFD43B", "#FF7AB6", "#7FD1F0"]), ("#1B2A3A", ["#94D82D", "#FFD43B", "#22B5C8"]),
           ("#FFF3D6", ["#F2545B", "#22B5C8", "#7B5CE0"]), ("#E8F6FF", ["#5C7CFA", "#FF8A3D", "#F2545B"]),
           ("#FFE3EE", ["#E64980", "#845EF7", "#16A39A"]), ("#101418", ["#FF5A7A", "#4DD4FF", "#FFE066"])]


def pixel_people(rng, W, H, pal):
    layout = rng.choice(["sheet", "sheet", "scene", "pattern"])
    bg, deco = rng.choice(PIX_BGS)
    ink = "#141022" if luminance(bg) > 0.4 else "#05040A"
    doc = Doc(W, H, bg)
    for n in ("Background", "Decor", "People", "Front"):
        doc.layer(n)
    if layout == "sheet":
        cols, rows = rng.choice([(4, 2), (5, 2), (4, 3), (6, 3)])
        cw, ch = W / cols, H / rows
        px = min(cw / 18, ch / 26)
        tile = rng.random() < 0.5
        for j in range(rows):
            for i in range(cols):
                cx, gy = cw * (i + 0.5), ch * j + ch * 0.5 + 11 * px
                if tile:                                 # a rounded tile behind each character
                    tc = mix(rng.choice(deco), bg, 0.7)
                    doc.add("Background", Shape(rounded_rect(cx - 8.5 * px, gy - 23.5 * px, 17 * px, 25 * px, px * 1.5), fill=tc))
                else:                                    # a pixel shadow under the feet
                    sc = mix(bg, "#000000", 0.15) if luminance(bg) > 0.4 else mix(bg, "#FFFFFF", 0.12)
                    doc.add("Background", Shape(rect(cx - 5 * px, gy, 10 * px, px), fill=sc))
                    doc.add("Background", Shape(rect(cx - 3 * px, gy + px, 6 * px, px), fill=sc))
                _pixel_char(doc, rng, cx, gy, px, ink, flip=rng.random() < 0.5)
        _seal(doc, px * 0.02)
        return doc, _info("pixel_people", deco, bg, "sheet")
    if layout == "scene":
        px = H / 70
        # a stepped sky, pixel clouds, a skyline and a pavement
        sky = rng.choice([["#6EC6FF", "#8FD4FF", "#B5E3FF", "#D9F1FF"], ["#2B1F4A", "#4A2C6B", "#7A3B7E", "#C2557E"],
                          ["#FF9F68", "#FFB98A", "#FFD3AE", "#FFE9D6"]])
        bg = sky[0]
        doc.background = bg
        for i, c in enumerate(sky):
            doc.add("Background", Shape(rect(0, H * (0.18 * i), W, H), fill=c))
        for _ in range(rng.randint(3, 5)):
            cx, cy = rng.uniform(0, W), rng.uniform(H * 0.05, H * 0.3)
            for (c0, c1, r) in ((-3, 3, 0), (-5, 5, 1), (-6, 6, 2)):
                doc.add("Decor", Shape(rect(cx + c0 * px * 1.5, cy + r * px * 1.5, (c1 - c0) * px * 1.5, px * 1.55), fill="#FFFFFF"))
        bc = mix(sky[0], "#1E1A2E", 0.45)
        x = 0.0
        base = H * 0.72
        while x < W:
            w = px * rng.randint(8, 16)
            h = px * rng.randint(10, 26)
            doc.add("Decor", Shape(rect(x, base - h, w + px * 0.05, h), fill=bc))
            for wy in range(int(h / (px * 3)) - 1):
                for wx in range(int(w / (px * 3))):
                    if rng.random() < 0.5:
                        doc.add("Decor", Shape(rect(x + px + wx * 3 * px, base - h + px * 2 + wy * 3 * px, px, px * 1.5), fill="#FFE066"))
            x += w
        doc.add("Background", Shape(rect(0, base, W, H), fill="#8A8FA3"))
        doc.add("Background", Shape(rect(0, base, W, px * 1.03), fill="#B5BACB"))
        for i in range(0, int(W / px) + 1, 6):
            doc.add("Background", Shape(rect(i * px, base + px * 7, px * 3, px), fill="#B5BACB"))
        gy = H * 0.95
        x = rng.uniform(px * 6, px * 12)
        while x < W - px * 7:
            _pixel_char(doc, rng, x, gy - rng.choice([0, 0, px * 2]), px, ink, flip=rng.random() < 0.5)
            x += px * rng.uniform(15, 22)
        _seal(doc, px * 0.02)
        return doc, _info("pixel_people", sky, bg, "scene")
    # a seamless pattern: an offset grid of characters with stars and hearts between, nothing over the edge
    cols, rows = rng.choice([(4, 3), (5, 3), (6, 4)])
    cw, ch = W / cols, H / rows
    px = min(cw / 22, ch / 30)
    for j in range(rows):
        for i in range(cols):
            off = cw * 0.5 if j % 2 else 0.0
            cx = cw * (i + 0.5) + off
            if cx + 8 * px > W:
                continue
            gy = ch * (j + 0.5) + 11 * px
            _pixel_char(doc, rng, cx, gy, px, ink, flip=rng.random() < 0.5)
            dx, dy = cx + cw * 0.5, ch * j + ch * 0.1
            if px * 3 < dx < W - px * 3 and dy > px * 3:
                (_pixel_heart if rng.random() < 0.5 else _pixel_star)(doc, "Decor", dx, dy, px * 0.9, rng.choice(deco))
    _seal(doc, px * 0.02)
    return doc, _info("pixel_people", deco, bg, "pattern")


# ================================================================ chibi people
def _capsule(x0, y0, x1, y1, r, n=10):
    a = math.atan2(y1 - y0, x1 - x0)
    pts = []
    for i in range(n + 1):
        t = a + math.pi / 2 + math.pi * i / n
        pts.append((x0 + math.cos(t) * r, y0 + math.sin(t) * r))
    for i in range(n + 1):
        t = a - math.pi / 2 + math.pi * i / n
        pts.append((x1 + math.cos(t) * r, y1 + math.sin(t) * r))
    return polygon(pts)


def _ell_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


def _chibi(doc, rng, x, gy, R, ink, lw, cols, layer="People"):
    """One chibi standing on gy. R: head radius. Body about 1.5 R tall under a big head."""
    skin = rng.choice(SKINS)
    hair = rng.choice(HAIRS)
    if abs(luminance(hair) - luminance(skin)) < 0.15:
        hair = mix(hair, "#000000", 0.5)
    top = rng.choice(cols)
    bottom = rng.choice(PANTS + [c for c in cols if c != top])
    shoes = rng.choice(["#FFFFFF", "#2B2233", rng.choice(cols)])
    outfit = rng.choice(["tee", "tee", "dress", "hoodie", "overalls"])
    pose = rng.choice(["down", "wave", "cheer", "hold", "hips"])
    S = lambda path, fill, w=lw: Shape(path, fill=fill, stroke=ink, width=w, join="round")
    add = lambda path, fill, w=lw: doc.add(layer, S(path, fill, w))
    leg_h, body_h = R * 0.55, R * 1.0
    hip_y = gy - leg_h
    sh_y = hip_y - body_h
    hy = sh_y - R * 0.78
    hs = rng.choice(["bangs", "bangs", "side", "spiky", "curly", "long", "buns", "pigtails", "bald_cap"])
    # long hair and pigtails hang behind the body
    if hs == "long":
        add(rounded_rect(x - R * 1.02, hy - R * 0.3, R * 2.04, R * 1.95, R * 0.6), hair)
    if hs == "pigtails":
        for s in (-1, 1):
            add(smooth_closed([(x + s * R * 0.85, hy - R * 0.2), (x + s * R * 1.45, hy + R * 0.1), (x + s * R * 1.35, hy + R * 0.85),
                               (x + s * R * 1.0, hy + R * 0.7)], 0.4), hair)
    if hs == "buns":
        for s in (-1, 1):
            add(circle(x + s * R * 0.72, hy - R * 0.82, R * 0.36), hair)
    # legs and shoes
    for s in (-1, 1):
        lx = x + s * R * 0.24
        add(rounded_rect(lx - R * 0.15, hip_y - R * 0.1, R * 0.3, leg_h + R * 0.05, R * 0.12), skin if outfit == "dress" or rng.random() < 0.0 else bottom)
        add(ellipse(lx + s * R * 0.05, gy - R * 0.02, R * 0.24, R * 0.13), shoes)
    # arms (behind the body when down at the sides)
    hand = []
    arms = {"down": (200, 200), "wave": (200, 330), "cheer": (305, 235), "hold": (150, 30), "hips": (160, 20)}[pose]
    for s, ang in ((-1, arms[0]), (1, arms[1])):
        sx, sy = x + s * R * 0.42, sh_y + R * 0.18
        a = math.radians(ang) if s > 0 else math.radians(180 - ang)
        L = R * 0.62
        if pose == "hold":
            ex, ey = x + s * R * 0.12, sh_y + R * 0.55
        elif pose == "hips":
            ex, ey = x + s * R * 0.55, hip_y - R * 0.05
        else:
            ex, ey = sx + math.cos(a) * L * (1 if ang in (305, 235, 330) else 0.3) + (s * R * 0.18 if ang == 200 else 0), \
                sy + (math.sin(a) * L if ang in (305, 235, 330) else L * 0.9)
        hand.append((ex, ey))
        add(_capsule(sx, sy, ex, ey, R * 0.13), top if outfit != "dress" or True else skin)
    for ex, ey in hand:
        add(circle(ex, ey, R * 0.14), skin)
    # body
    if outfit == "dress":
        add(smooth_closed([(x - R * 0.42, sh_y), (x + R * 0.42, sh_y), (x + R * 0.78, hip_y + R * 0.12), (x - R * 0.78, hip_y + R * 0.12)], 0.12), top)
    else:
        add(rounded_rect(x - R * 0.5, sh_y, R * 1.0, body_h + R * 0.06, R * 0.28), top)
        if outfit == "overalls":
            add(rounded_rect(x - R * 0.36, sh_y + R * 0.38, R * 0.72, body_h - R * 0.3, R * 0.12), bottom)
            for s in (-1, 1):
                doc.add(layer, Shape(circle(x + s * R * 0.2, sh_y + R * 0.5, R * 0.05), fill="#FFD43B"))
        elif outfit == "hoodie":
            doc.add(layer, Shape(_capsule(x - R * 0.06, sh_y + R * 0.15, x - R * 0.06, sh_y + R * 0.4, R * 0.025), fill=ink))
            doc.add(layer, Shape(_capsule(x + R * 0.06, sh_y + R * 0.15, x + R * 0.06, sh_y + R * 0.4, R * 0.025), fill=ink))
            add(rounded_rect(x - R * 0.3, sh_y + R * 0.58, R * 0.6, R * 0.25, R * 0.08), mix(top, "#000000", 0.12), lw * 0.7)
        else:
            if rng.random() < 0.5:                       # a chest motif: a star, heart or stripe
                k = rng.choice(["stripe", "dot"])
                if k == "stripe":
                    doc.add(layer, Shape(rect(x - R * 0.48, sh_y + R * 0.45, R * 0.96, R * 0.14), fill=mix(top, "#FFFFFF", 0.55)))
                else:
                    doc.add(layer, Shape(circle(x, sh_y + R * 0.45, R * 0.12), fill="#FFFFFF"))
    # arms, over the sides of the body
    hand = []
    for s_ in (-1, 1):
        sx, sy = x + s_ * R * 0.4, sh_y + R * 0.2
        up = (pose == "cheer") or (pose == "wave" and s_ > 0)
        if up:
            pts = [(sx, sy), (x + s_ * R * 1.18, sh_y - R * 0.32)]
        elif pose == "hips":
            pts = [(sx, sy), (x + s_ * R * 0.85, sh_y + R * 0.45), (x + s_ * R * 0.5, hip_y - R * 0.12)]
        elif pose == "hold":
            pts = [(sx, sy), (x + s_ * R * 0.62, sh_y + R * 0.55), (x + s_ * R * 0.2, sh_y + R * 0.58)]
        else:
            pts = [(sx, sy), (x + s_ * R * 0.7, sh_y + R * 0.78)]
        for p0, p1 in zip(pts, pts[1:]):
            add(_capsule(p0[0], p0[1], p1[0], p1[1], R * 0.13), top if outfit != "dress" else mix(top, "#FFFFFF", 0.0))
        for p0, p1 in zip(pts, pts[1:]):             # joins without inner outlines
            doc.add(layer, Shape(_capsule(p0[0], p0[1], p1[0], p1[1], R * 0.13 - lw * 0.5), fill=top))
        hand.append(pts[-1])
    for ex, ey in hand:
        add(circle(ex, ey, R * 0.14), skin)
    # held objects
    if pose == "hold":
        k = rng.choice(["heart", "gift", "phone", "flower"])
        cx_, cy_ = x, sh_y + R * 0.5
        if k == "heart":
            r_ = R * 0.3
            pts = [(cx_ + 16 * math.sin(t) ** 3 * r_ / 16, cy_ - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * r_ / 16)
                   for t in [i / 40 * 2 * math.pi for i in range(40)]]
            add(polygon(pts), "#F2545B")
        elif k == "gift":
            add(rounded_rect(cx_ - R * 0.3, cy_ - R * 0.25, R * 0.6, R * 0.5, R * 0.05), rng.choice(cols))
            doc.add(layer, Shape(rect(cx_ - R * 0.05, cy_ - R * 0.25, R * 0.1, R * 0.5), fill="#FFFFFF"))
        elif k == "phone":
            add(rounded_rect(cx_ - R * 0.18, cy_ - R * 0.3, R * 0.36, R * 0.55, R * 0.06), "#2B2233")
            doc.add(layer, Shape(rect(cx_ - R * 0.12, cy_ - R * 0.23, R * 0.24, R * 0.38), fill="#7FD1F0"))
        else:
            doc.add(layer, Shape(rect(cx_ - R * 0.02, cy_ - R * 0.1, R * 0.04, R * 0.5), fill="#2FBF71"))
            for i in range(5):
                a = i / 5 * 2 * math.pi
                add(circle(cx_ + math.cos(a) * R * 0.12, cy_ - R * 0.2 + math.sin(a) * R * 0.12, R * 0.1), rng.choice(["#FF7AB6", "#FFD43B"]), lw * 0.6)
            doc.add(layer, Shape(circle(cx_, cy_ - R * 0.2, R * 0.08), fill="#FFD43B"))
        for ex, ey in hand:                              # hands over the object
            add(circle(ex, ey, R * 0.14), skin)
    # head
    add(ellipse(x, hy, R * 1.04, R * 0.96), skin)
    # hair over the top of the head
    if hs != "bald_cap":
        top_arc = _ell_pts(x, hy, R * 1.1, R * 1.04, math.pi * 1.02, math.pi * 1.98)
        if hs in ("bangs", "long", "buns", "pigtails"):
            n = rng.choice([3, 4, 5])
            edge = []
            x_r, x_l = x + R * 1.06, x - R * 1.06
            yb = hy - R * 0.18
            for i in range(n + 1):
                t = i / n
                edge.append((x_r - (x_r - x_l) * t, yb + R * 0.05 * math.sin(t * math.pi)))
                if i < n:
                    edge.append((x_r - (x_r - x_l) * (t + 0.5 / n), yb + R * 0.16))
            pts = top_arc + [(x + R * 1.08, hy + R * 0.25)] + edge[1:-1] + [(x - R * 1.08, hy + R * 0.25)]
            add(smooth_closed(pts, 0.2), hair)
        elif hs == "side":
            pts = top_arc + [(x + R * 1.08, hy + R * 0.1), (x + R * 0.2, hy - R * 0.38), (x - R * 0.7, hy - R * 0.05), (x - R * 1.06, hy + R * 0.2)]
            add(smooth_closed(pts, 0.25), hair)
        elif hs == "spiky":
            pts = []
            n = 12
            for i in range(n + 1):
                a = math.pi * (1.0 + i / n)
                rr = R * (1.26 if i % 2 else 1.04)
                pts.append((x + math.cos(a) * rr, hy - R * 0.02 + math.sin(a) * rr * 0.96))
            pts += [(x + R * 1.04, hy + R * 0.1), (x + R * 0.7, hy - R * 0.2), (x + R * 0.35, hy - R * 0.1), (x, hy - R * 0.3),
                    (x - R * 0.4, hy - R * 0.12), (x - R * 0.75, hy - R * 0.25), (x - R * 1.04, hy + R * 0.1)]
            add(polygon(pts), hair)
        elif hs == "curly":
            bumps = [(x + math.cos(a) * R * 0.98, hy - R * 0.08 + math.sin(a) * R * 0.92) for a in [math.pi * (1.0 + i / 8) for i in range(9)]]
            for bx, by in bumps:                         # outlines first, then fills: one bumpy outline
                add(circle(bx, by, R * 0.3), hair)
            for bx, by in bumps:
                doc.add(layer, Shape(circle(bx, by, R * 0.3 - lw * 0.5), fill=hair))
            doc.add(layer, Shape(polygon(_ell_pts(x, hy - R * 0.1, R * 0.98, R * 0.84, math.pi, 2 * math.pi)), fill=hair))
    else:
        cc = rng.choice(cols)
        add(smooth_closed(_ell_pts(x, hy - R * 0.02, R * 1.08, R * 1.04, math.pi * 1.06, math.pi * 1.94, 16) +
                          [(x + R * 0.6, hy - R * 0.3), (x - R * 0.6, hy - R * 0.3)], 0.1), cc)
        d_ = rng.choice((1, -1))
        add(smooth_closed([(x - d_ * R * 0.55, hy - R * 0.4), (x + d_ * R * 0.9, hy - R * 0.42), (x + d_ * R * 1.5, hy - R * 0.3),
                           (x + d_ * R * 0.9, hy - R * 0.22), (x - d_ * R * 0.55, hy - R * 0.25)], 0.2), mix(cc, "#000000", 0.15))
    # face: big shiny eyes, blush, a little mouth
    ey_ = hy + R * 0.18
    eyes = rng.choice(["shine", "shine", "happy", "dot"])
    for s in (-1, 1):
        ex = x + s * R * 0.36
        if eyes == "happy":
            doc.add(layer, Shape(Path().M(ex - R * 0.12, ey_ + R * 0.04).C(ex - R * 0.06, ey_ - R * 0.1, ex + R * 0.06, ey_ - R * 0.1, ex + R * 0.12, ey_ + R * 0.04),
                                 stroke=ink, width=lw * 1.1, cap="round"))
        elif eyes == "dot":
            doc.add(layer, Shape(circle(ex, ey_, R * 0.08), fill=ink))
        else:
            doc.add(layer, Shape(ellipse(ex, ey_, R * 0.11, R * 0.15), fill=ink))
            doc.add(layer, Shape(circle(ex + R * 0.04, ey_ - R * 0.06, R * 0.045), fill="#FFFFFF"))
        doc.add(layer, Shape(ellipse(x + s * R * 0.62, ey_ + R * 0.2, R * 0.14, R * 0.08), fill=mix(skin, "#FF5A7A", 0.4)))
    mouth = rng.choice(["smile", "open", "cat"])
    my = ey_ + R * 0.24
    if mouth == "open":
        doc.add(layer, Shape(Path().M(x - R * 0.11, my).C(x - R * 0.08, my + R * 0.18, x + R * 0.08, my + R * 0.18, x + R * 0.11, my).Z(), fill="#C2414B", stroke=ink, width=lw * 0.8))
    elif mouth == "cat":
        doc.add(layer, Shape(Path().M(x - R * 0.12, my).C(x - R * 0.1, my + R * 0.08, x - R * 0.02, my + R * 0.08, x, my)
                             .C(x + R * 0.02, my + R * 0.08, x + R * 0.1, my + R * 0.08, x + R * 0.12, my), stroke=ink, width=lw * 0.9, cap="round"))
    else:
        doc.add(layer, Shape(Path().M(x - R * 0.1, my).C(x - R * 0.05, my + R * 0.1, x + R * 0.05, my + R * 0.1, x + R * 0.1, my), stroke=ink, width=lw * 0.9, cap="round"))
    if rng.random() < 0.25 and hs not in ("bald_cap",):  # a bow or a flower clip
        bc = rng.choice(cols)
        bx, by = x + R * 0.6, hy - R * 0.72
        add(polygon([(bx, by), (bx - R * 0.28, by - R * 0.16), (bx - R * 0.28, by + R * 0.16)]), bc, lw * 0.8)
        add(polygon([(bx, by), (bx + R * 0.28, by - R * 0.16), (bx + R * 0.28, by + R * 0.16)]), bc, lw * 0.8)
        add(circle(bx, by, R * 0.08), bc, lw * 0.8)


CHIBI_BGS = [("#FFF1F5", ["#FF7AB6", "#7FD1F0", "#FFD43B", "#94D82D", "#B197FC"]),
             ("#FFF8E6", ["#FF8A3D", "#22B5C8", "#F2545B", "#2FBF71", "#7B5CE0"]),
             ("#EEF6FF", ["#5C7CFA", "#FF7AB6", "#FFD43B", "#16A39A", "#FF8A3D"]),
             ("#F2FFF4", ["#2FBF71", "#FF7AB6", "#FFB84D", "#5C7CFA", "#E64980"]),
             ("#F6F0FF", ["#845EF7", "#FF7AB6", "#4DD4FF", "#FFD43B", "#FF8A3D"])]


def _sparkle(doc, layer, x, y, r, col):
    pts = []
    for i in range(8):
        a = math.pi * i / 4
        rr = r if i % 2 == 0 else r * 0.3
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    doc.add(layer, Shape(smooth_closed(pts, 0.05), fill=col))


def chibi_people(rng, W, H, pal):
    layout = rng.choice(["sheet", "sheet", "group", "pattern"])
    bg, cols = rng.choice(CHIBI_BGS)
    ink = rng.choice(["#3A2A35", "#2B2233", "#4A3040"])
    doc = Doc(W, H, bg)
    for n in ("Background", "Decor", "People"):
        doc.layer(n)
    if layout == "sheet":
        nc, nr = rng.choice([(3, 2), (4, 2), (5, 2)])
        cw, ch = W / nc, H / nr
        R = min(cw * 0.3, ch * 0.2)
        for j in range(nr):
            for i in range(nc):
                cx = cw * (i + 0.5)
                gy = ch * j + ch * 0.5 + R * 1.55
                doc.add("Background", Shape(ellipse(cx, gy, R * 0.8, R * 0.13), fill=mix(bg, "#000000", 0.07)))
                _chibi(doc, rng, cx, gy, R, ink, R * 0.06, cols)
        for _ in range(rng.randint(6, 12)):
            _sparkle(doc, "Decor", rng.uniform(0, W), rng.uniform(0, H), R * rng.uniform(0.1, 0.2), rng.choice(cols))
        return doc, _info("chibi_people", cols, bg, "sheet")
    if layout == "group":
        n = rng.randint(5, 8)
        R = min(W / n * 0.42, H * 0.2)
        gy = H * 0.84
        doc.add("Background", Shape(ellipse(W / 2, gy + R * 0.05, W * 0.46, R * 0.3), fill=mix(cols[0], bg, 0.75)))
        if rng.random() < 0.6:                            # a garland of bunting above
            for i in range(14):
                t = i / 13
                bx = W * (0.04 + 0.92 * t)
                by = H * 0.1 + math.sin(t * math.pi) * H * 0.06
                doc.add("Decor", Shape(polygon([(bx - W * 0.025, by), (bx + W * 0.025, by), (bx, by + H * 0.07)]), fill=cols[i % len(cols)],
                                       stroke=ink, width=R * 0.04))
        xs = [W * (0.5 + (i - (n - 1) / 2) * 0.9 / n) for i in range(n)]
        order = list(range(n))
        for i in order:
            _chibi(doc, rng, xs[i], gy - (R * 0.15 if i % 2 else 0), R, ink, R * 0.06, cols)
        for _ in range(rng.randint(6, 10)):
            _sparkle(doc, "Decor", rng.uniform(0, W), rng.uniform(H * 0.05, H * 0.4), R * rng.uniform(0.12, 0.22), rng.choice(cols))
        return doc, _info("chibi_people", cols, bg, "group")
    nc, nr = rng.choice([(4, 3), (5, 3), (5, 4)])
    cw, ch = W / nc, H / nr
    R = min(cw * 0.24, ch * 0.17)
    for j in range(nr):
        for i in range(nc):
            cx = cw * (i + 0.5) + (cw * 0.25 if j % 2 else -cw * 0.0)
            cx = min(max(cx, R * 1.6), W - R * 1.6)
            gy = ch * (j + 0.5) + R * 1.5
            _chibi(doc, rng, cx, gy, R, ink, R * 0.06, cols)
            sx, sy = cw * i + cw * (0.95 if j % 2 == 0 else 0.15), ch * j + ch * 0.15
            if R * 0.3 < sx < W - R * 0.3:
                _sparkle(doc, "Decor", sx, sy, R * 0.18, rng.choice(cols))
    return doc, _info("chibi_people", cols, bg, "pattern")


GENERATORS = {"pixel_people": pixel_people, "chibi_people": chibi_people}
