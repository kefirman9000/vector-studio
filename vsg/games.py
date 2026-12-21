"""Game-room themes for the Casino & games category: chess and billiards, drawn from simple geometry.
  chess_pieces   - the six chess pieces in white and black: solid silhouettes, wooden pieces with shading, or line icons
  chess_board    - a chess diagram: the board with coordinates and pieces in the opening or a mid-game position
  chess_pattern  - a seamless repeat of chess pieces
  pool_balls     - a set of the sixteen pool balls, as a grid or racked in a triangle
  pool_table     - a top-down pool table with rails, pockets, sights, racked balls, the cue ball and a cue
"""
import math

from .core import Doc, Shape, circle, polygon, rect, rounded_rect, mix, shade
from .refs7 import _info
from .refs8 import _union_paths


# ---------------------------------------------------------------- chess pieces
BASE = [(0.36, 0.0), (0.36, 0.06), (0.3, 0.09), (0.3, 0.12), (0.24, 0.15)]


def _mirror(half):
    """A symmetric outline from its right half, listed bottom to top."""
    return half + [(-x, y) for x, y in reversed(half)]


def _xf(pts, cx, by, s):
    """Unit piece coordinates (y up from the base) to the page."""
    return [(cx + x * s, by - y * s) for x, y in pts]


def _difference(path, holes):
    from .outline import _fill_polys, _to_path
    import pyclipper as pc
    p = pc.Pyclipper()
    p.AddPaths(_fill_polys(path, 1.0), pc.PT_SUBJECT, True)
    for h in holes:
        p.AddPaths(_fill_polys(h, 1.0), pc.PT_CLIP, True)
    return _to_path(p.Execute(pc.CT_DIFFERENCE, pc.PFT_NONZERO, pc.PFT_NONZERO))


def _flare(x0, y0, x1, y1, n=8, p=2.2):
    """A concave curve from the base (x0, y0) up to the neck (x1, y1), like a turned wooden piece."""
    return [(x1 + (x0 - x1) * (1 - t) ** p, y0 + (y1 - y0) * t) for t in [i / n for i in range(1, n + 1)]]


def _arc(cx, cy, rx, ry, a0, a1, n=10):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


def piece_path(kind, cx, by, s):
    """The outline of a chess piece standing on (cx, by), s = its height scale (a king is about 1.05 s tall)."""
    P = lambda pts: polygon(_xf(pts, cx, by, s))      # noqa: E731
    C = lambda x, y, r: circle(cx + x * s, by - y * s, r * s)      # noqa: E731
    if kind == "pawn":
        body = _mirror(BASE + _flare(0.24, 0.15, 0.1, 0.45) + [(0.21, 0.47), (0.21, 0.51), (0.09, 0.53)])
        return _union_paths([P(body), C(0, 0.65, 0.15)])
    if kind == "rook":
        body = _mirror(BASE + _flare(0.24, 0.15, 0.17, 0.56, p=1.6) + [(0.26, 0.6), (0.26, 0.8)])
        top = _xf([(-0.26, 0.6), (0.26, 0.6), (0.26, 0.8), (-0.26, 0.8)], cx, by, s)
        notches = [polygon(_xf([(x - 0.05, 0.7), (x + 0.05, 0.7), (x + 0.05, 0.85), (x - 0.05, 0.85)], cx, by, s)) for x in (-0.11, 0.11)]
        return _difference(_union_paths([P(body), polygon(top)]), notches)
    if kind == "bishop":
        body = _mirror(BASE + _flare(0.24, 0.15, 0.09, 0.52) + [(0.21, 0.55), (0.21, 0.59), (0.1, 0.61)])
        head = [(0, 0.58)] + [(math.sin(a) * 0.16 * (1 - 0.25 * (math.cos(a) < 0)), 0.75 - math.cos(a) * 0.17 + 0.05 * max(0, math.cos(a)) ** 3)
                              for a in [math.tau * i / 40 for i in range(41)]]
        shape = _union_paths([P(body), P(head), C(0, 0.95, 0.045)])
        slit = polygon(_xf([(0.02, 0.76), (0.13, 0.86), (0.155, 0.83), (0.045, 0.73)], cx, by, s))
        return _difference(shape, [slit])
    if kind == "queen":
        body = _mirror(BASE + _flare(0.24, 0.15, 0.1, 0.56) + [(0.2, 0.59), (0.2, 0.63), (0.11, 0.65)] + _flare(0.11, 0.65, 0.25, 0.86, 6, 0.6))
        crown = [C(-0.25 + k * 0.125, 0.91, 0.045) for k in range(5)]
        parts = [P(body), P([(-0.25, 0.86), (-0.25, 0.9), (-0.19, 0.83), (-0.125, 0.9), (-0.06, 0.83), (0, 0.9), (0.06, 0.83), (0.125, 0.9),
                             (0.19, 0.83), (0.25, 0.9), (0.25, 0.86), (0, 0.8)]), C(0, 0.94, 0.05)] + crown
        return _union_paths(parts)
    if kind == "king":
        crown = _flare(0.11, 0.67, 0.22, 0.82, 6, 0.6) + [(0.22, 0.85)] + [(x, y) for x, y in _arc(0, 0.85, 0.22, 0.07, 0, math.pi / 2, 8)][1:]
        body = BASE + _flare(0.24, 0.15, 0.1, 0.58) + [(0.21, 0.61), (0.21, 0.65), (0.11, 0.67)] + crown
        body = body[:-1] + [(0.0, 0.92)]
        outline = body + [(-x, y) for x, y in reversed(body[:-1])]
        cross = P([(-0.035, 0.9), (0.035, 0.9), (0.035, 0.96), (0.1, 0.96), (0.1, 1.02), (0.035, 1.02), (0.035, 1.09), (-0.035, 1.09),
                   (-0.035, 1.02), (-0.1, 1.02), (-0.1, 0.96), (-0.035, 0.96)])
        return _union_paths([P(outline), cross])
    # knight: a horse's head facing left, on the usual base
    from .core import smooth_closed
    head = [(0.25, 0.14), (0.28, 0.3), (0.28, 0.46), (0.25, 0.6), (0.19, 0.72), (0.13, 0.8), (0.1, 0.91), (0.03, 0.84), (-0.04, 0.83),
            (-0.14, 0.76), (-0.25, 0.66), (-0.33, 0.56), (-0.32, 0.5), (-0.24, 0.47), (-0.13, 0.51), (-0.05, 0.49), (-0.1, 0.38),
            (-0.17, 0.28), (-0.22, 0.2), (-0.25, 0.14)]
    base = _xf([(-0.36, 0.0), (0.36, 0.0), (0.36, 0.06), (0.3, 0.09), (0.3, 0.12), (0.24, 0.15), (-0.24, 0.15), (-0.3, 0.12), (-0.3, 0.09),
                (-0.36, 0.06)], cx, by, s)
    shape = _union_paths([polygon(base), smooth_closed(_xf(head, cx, by, s), 0.35)])
    return _difference(shape, [C(-0.08, 0.71, 0.03)])


KINDS = ["king", "queen", "rook", "bishop", "knight", "pawn"]


def _piece(doc, L, kind, cx, by, s, look, side, ink):
    """One piece in a look: solid (silhouette with an outline), wood (shaded) or line (outline only)."""
    path = piece_path(kind, cx, by, s)
    lw = s * 0.03
    if look == "line":
        doc.add(L, Shape(path, fill=None if side == "white" else ink, stroke=ink, width=lw, evenodd=True))
        if side == "white":
            doc.add(L, Shape(path, fill=None, stroke=ink, width=lw, evenodd=True))
        return
    if look == "wood":
        base = "#E9D2A6" if side == "white" else "#5A3620"
        doc.add(L, Shape(path, fill=base, stroke=shade(base, -0.35), width=lw * 0.7, evenodd=True))
        from .clipshape import clip
        light = [Shape(rect(cx - s * 0.5, by - s * 1.2, s * 0.32, s * 1.25), fill=shade(base, 0.25)),
                 Shape(rect(cx + s * 0.14, by - s * 1.2, s * 0.4, s * 1.25), fill=shade(base, -0.18))]
        for sh in clip(light, path):
            doc.add(L, sh)
        doc.add(L, Shape(path, fill=None, stroke=shade(base, -0.45), width=lw * 0.7, evenodd=True))
        return
    fill = "#F7F4EC" if side == "white" else "#1C1C1F"
    doc.add(L, Shape(path, fill=fill, stroke=ink, width=lw, evenodd=True))


def chess_pieces(rng, W, H, pal=None):
    look = rng.choice(["solid", "solid", "wood", "line"])
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#E8E2D6"]) if look != "solid" or rng.random() < 0.6 else rng.choice(["#2B4B3C", "#5E6B75", "#B58863"])
    ink = "#1C1C1F"
    doc = Doc(W, H, bg)
    doc.layer("Pieces")
    order = list(KINDS)
    for row, side in enumerate(("white", "black")):
        for i, kind in enumerate(order):
            cw = W * 0.9 / 6
            cx = W * 0.05 + cw * (i + 0.5)
            s = min(cw * 1.2, H * 0.38)
            by = H * 0.5 - s * 0.08 if row == 0 else H * 0.93
            dark_bg = bg in ("#2B4B3C", "#5E6B75")
            _piece(doc, "Pieces", kind, cx, by, s, look, side, "#F7F4EC" if dark_bg and side == "black" else ink)
    word = {"solid": "Black and White", "wood": "Wooden", "line": "Outline"}[look]
    title = (f"Set of {word} Chess Pieces, King, Queen, Rook, Bishop, Knight and Pawn in White and Black, Chess Game Icons, Isolated "
             f"Vector Silhouettes")
    return doc, _info("chess_pieces", f"{word} Chess Pieces Set", title, [f"Set of {word} Chess Pieces", "Chess Pieces Set", "Chess Icons"],
                      "The six chess pieces in white and black.",
                      ["chess", "chess pieces", "king", "queen", "rook", "bishop", "knight", "pawn", "strategy", "board game", "game",
                       "icon", "silhouette", "set", "isolated"], ["#1C1C1F", "#F7F4EC"], bg)


BOARDS = [("#EED8B5", "#B58863", "#6B4226"), ("#EEEED2", "#769656", "#3E4A2E"), ("#DEE3E6", "#8CA2AD", "#3B4A55"),
          ("#F0F0F0", "#2B2B2B", "#121212"), ("#F3E3C3", "#8B5A2B", "#4A2C12")]
OPENING = {0: ["rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook"], 1: ["pawn"] * 8}


def _midgame(rng):
    """A believable mid-game: kings safe, some pieces traded, pawns advanced. Returns {(file, rank): (kind, side)}."""
    pos = {}
    for side, home, pawn_rank, step in (("white", 0, 1, 1), ("black", 7, 6, -1)):
        pos[(rng.choice([6, 2, 6]), home)] = ("king", side)
        for kind, n in (("queen", rng.choice([0, 1, 1])), ("rook", rng.randint(1, 2)), ("bishop", rng.randint(0, 2)), ("knight", rng.randint(0, 2))):
            for _ in range(n):
                for _try in range(30):
                    f, r = rng.randrange(8), home + step * rng.randint(0, 4)
                    if (f, r) not in pos:
                        pos[(f, r)] = (kind, side)
                        break
        for f in rng.sample(range(8), rng.randint(4, 7)):
            r = pawn_rank + step * rng.choice([0, 0, 1, 2])
            if (f, r) not in pos:
                pos[(f, r)] = ("pawn", side)
    return pos


def chess_board(rng, W, H, pal=None):
    from . import fonts as F
    light, dark, frame = rng.choice(BOARDS)
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#2A2A2E", "#1F3A2E"])
    doc = Doc(W, H, bg)
    for name in ("Board", "Text", "Pieces"):
        doc.layer(name)
    size = min(W, H) * 0.84
    x0, y0 = (W - size) / 2, (H - size) / 2
    mid = rng.random() < 0.5
    if mid and W > H * 1.2:
        x0 = (W - size) / 2
    m = size * 0.06                                          # the frame, with coordinates
    doc.add("Board", Shape(rect(x0 - m + size * 0.01, y0 - m + size * 0.015, size + 2 * m, size + 2 * m), fill=mix(bg, "#000000", 0.25)))
    doc.add("Board", Shape(rect(x0 - m, y0 - m, size + 2 * m, size + 2 * m), fill=frame))
    q = size / 8
    for f in range(8):
        for r in range(8):
            doc.add("Board", Shape(rect(x0 + f * q, y0 + (7 - r) * q, q, q), fill=light if (f + r) % 2 else dark))
    lab = mix(frame, "#FFFFFF", 0.75)
    for k in range(8):
        for sh in F.text("montserrat_bold", "abcdefgh"[k], x0 + (k + 0.5) * q, y0 + size + m * 0.5, m * 0.38, q, lab, keep_case=True)[0]:
            doc.add("Text", sh)
        for sh in F.text("montserrat_bold", str(k + 1), x0 - m * 0.5, y0 + (7.5 - k) * q, m * 0.38, m, lab, keep_case=True)[0]:
            doc.add("Text", sh)
    if mid:
        pos = _midgame(rng)
    else:
        pos = {}
        for side, ranks in (("white", (0, 1)), ("black", (7, 6))):
            for row, r in zip((0, 1), ranks):
                for f, kind in enumerate(OPENING[row]):
                    pos[(f, r)] = (kind, side)
    look = rng.choice(["solid", "solid", "wood"])
    for (f, r), (kind, side) in pos.items():
        _piece(doc, "Pieces", kind, x0 + (f + 0.5) * q, y0 + (8 - r) * q - q * 0.1, q * 0.78, look, side, "#1C1C1F")
    if mid and W > H * 1.25:                                 # captured pieces beside the board
        lost = {"white": [], "black": []}
        for side in lost:
            have = [k for (k, sd) in pos.values() if sd == side]
            for kind, n in (("queen", 1), ("rook", 2), ("bishop", 2), ("knight", 2), ("pawn", 8)):
                lost[side] += [kind] * max(0, n - have.count(kind))
        for side, xs in (("black", x0 - m - (x0 - m) / 2), ("white", x0 + size + m + (W - x0 - size - m) / 2)):
            for k, kind in enumerate(lost[side][:12]):
                _piece(doc, "Pieces", kind, xs + (k % 2 - 0.5) * q * 0.55, y0 + q * (0.9 + (k // 2) * 0.85), q * 0.5, look, side, "#1C1C1F")
    title = ("Chess Board with Pieces in a Mid Game Position, Top View Chess Diagram with Coordinates, Strategy Board Game Vector Illustration"
             if mid else "Chess Board with Pieces in the Starting Position, Chess Diagram with Coordinates, Strategy Board Game Vector Illustration")
    return doc, _info("chess_board", "Chess Board With Pieces", title, ["Chess Board With Pieces", "Chess Diagram", "Chessboard"],
                      "A chess board with coordinates and pieces.",
                      ["chess", "chessboard", "chess board", "chess pieces", "strategy", "board game", "checkmate", "king", "queen",
                       "tournament", "game", "diagram", "checkered", "illustration"], [light, dark, frame], bg,
                      element=False, extra={"themed": True, "noun": ""})


def chess_pattern(rng, W, H, pal=None):
    bg, ink2 = rng.choice([("#F4F1EA", "#1C1C1F"), ("#1F3A2E", "#F4F1EA"), ("#FFFFFF", "#1C1C1F"), ("#B58863", "#1C1C1F"), ("#2A2A2E", "#F4F1EA")])
    doc = Doc(W, H, bg)
    doc.layer("Pattern")
    cols = rng.choice([6, 8])
    rows = max(2, round(cols * H / W))
    rows += rows % 2
    dx, dy = W / cols, H / rows
    s = min(dx, dy) * 0.62
    for j in range(rows):
        for i in range(cols):
            kind = KINDS[(i + j * 2) % 6]
            side = "white" if (i + j) % 2 else "black"
            cx, cy = (i + 0.5 * (j % 2) + 0.25) * dx, (j + 0.5) * dy
            ang = rng.uniform(-0.35, 0.35)
            tmp = Doc(10, 10, None)
            tmp.layer("P")
            _piece(tmp, "P", kind, cx, cy + s * 0.5, s, "solid", side, ink2 if side == "black" and ink2 != "#1C1C1F" else "#1C1C1F")
            for ox in (-W, 0, W):
                for oy in (-H, 0, H):
                    x, y = cx + ox, cy + oy
                    if -s < x < W + s and -s < y < H + s:
                        for sh in tmp.layer("P"):
                            sh2 = sh.moved(ox, oy)
                            sh2.path = sh2.path.rotate(ang, x, y)
                            doc.add("Pattern", sh2)
            for ox in (-W, 0, W):
                for oy in (-H, 0, H):
                    x, y = cx + dx * 0.5 + ox, cy + dy * 0.5 + oy
                    if -s < x < W + s and -s < y < H + s:
                        doc.add("Pattern", Shape(rect(x - s * 0.06, y - s * 0.06, s * 0.12, s * 0.12), fill=mix(ink2, bg, 0.6)))
    title = "Chess Pieces Seamless Pattern, King, Queen, Rook, Bishop, Knight and Pawn in Black and White, Board Game Vector Background"
    return doc, _info("chess_pattern", "Chess Pieces Seamless Pattern", title, ["Chess Seamless Pattern", "Chess Pieces Pattern",
                                                                               "Chess Background"],
                      "A seamless repeat of black and white chess pieces.",
                      ["chess", "seamless", "pattern", "chess pieces", "king", "queen", "knight", "board game", "strategy", "repeat",
                       "wallpaper", "background", "black and white", "game", "textile"], [bg, ink2], bg,
                      element=False, extra={"repeats": (1, 1)})


# ---------------------------------------------------------------- billiards
BALL = {1: "#F2C200", 2: "#1D4FA3", 3: "#D3202A", 4: "#5B2C83", 5: "#F07F13", 6: "#127A3D", 7: "#7A1C1C", 8: "#141414"}


def _ball(doc, F, n, cx, cy, r, L="Balls", shadow=None):
    from .clipshape import clip
    if shadow:
        doc.add(L, Shape(circle(cx + r * 0.12, cy + r * 0.18, r), fill=shadow))
    disc = circle(cx, cy, r)
    shapes = []
    if n == 0:
        shapes.append(Shape(disc, fill="#F7F5EE"))
    elif n <= 8:
        shapes.append(Shape(disc, fill=BALL[n]))
    else:
        shapes.append(Shape(disc, fill="#F7F5EE"))
        shapes.append(Shape(rect(cx - r, cy - r * 0.48, r * 2, r * 0.96), fill=BALL[n - 8]))
    for sh in clip(shapes, disc):
        doc.add(L, sh)
    shade_ring = _difference(disc, [circle(cx - r * 0.18, cy - r * 0.2, r * 1.02)])   # the lower-right crescent in shadow
    doc.add(L, Shape(shade_ring, fill=mix(BALL.get(n if n <= 8 else n - 8, "#F7F5EE") if n else "#F7F5EE", "#000000", 0.35), evenodd=True))
    if n:
        doc.add(L, Shape(circle(cx, cy, r * 0.42), fill="#FFFFFF"))
        for sh in F.text("montserrat_bold", str(n), cx, cy, r * 0.36, r * 0.62, "#141414", keep_case=True)[0]:
            doc.add(L, sh)
    from .core import ellipse
    doc.add(L, Shape(ellipse(cx - r * 0.38, cy - r * 0.45, r * 0.22, r * 0.13, -0.6), fill="#FFFFFF"))


def pool_balls(rng, W, H, pal=None):
    from . import fonts as F
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#0F5132", "#14532D", "#1D3557", "#7A1626"])
    doc = Doc(W, H, bg)
    doc.layer("Balls")
    shadow = mix(bg, "#000000", 0.2 if bg in ("#FFFFFF", "#F4F1EA") else 0.4)
    layout = rng.choice(["grid", "rack"])
    if layout == "grid":
        for i, (cx, cy, cw, ch) in enumerate(_grid16(W, H)):
            _ball(doc, F, i, cx, cy, min(cw, ch) * 0.36, shadow=shadow)
        sub = "Set of 16 Billiard Balls"
    else:
        r = min(W, H) * 0.075
        tx, ty = W * 0.62 if W > H else W / 2, H / 2 if W > H else H * 0.42
        order = [1, 9, 2, 10, 8, 3, 11, 7, 14, 4, 5, 13, 15, 6, 12]
        k = 0
        for row in range(5):
            for j in range(row + 1):
                if W > H:
                    x, y = tx + row * r * 1.75 - r * 3.5, ty + (j - row / 2) * r * 2.02
                else:
                    x, y = tx + (j - row / 2) * r * 2.02, ty - row * r * 1.75 + r * 3.5
                _ball(doc, F, order[k], x, y, r, shadow=shadow)
                k += 1
        if W > H:
            _ball(doc, F, 0, W * 0.2, H / 2, r, shadow=shadow)
        else:
            _ball(doc, F, 0, W / 2, H * 0.82, r, shadow=shadow)
        sub = "Racked Billiard Balls"
    title = (f"{sub}, Numbered Pool Balls 1 to 15 with Solids, Stripes, the Black 8 Ball and the Cue Ball, Snooker and Billiards Vector "
             f"Elements")
    return doc, _info("pool_balls", sub, title, [sub, "Billiard Balls Set", "Pool Balls Set"],
                      "The fifteen numbered pool balls, solids and stripes, and the white cue ball.",
                      ["billiards", "pool", "billiard balls", "pool balls", "8 ball", "snooker", "cue ball", "game", "sport", "bar",
                       "stripes", "solids", "set", "isolated", "realistic"], [BALL[1], BALL[3], BALL[6]], bg)


def _grid16(W, H):
    cols = 4 if W <= H * 1.6 else 8
    rows = 16 // cols
    mx, my = W * 0.06, H * 0.06
    cw, ch = (W - 2 * mx) / cols, (H - 2 * my) / rows
    return [(mx + (i % cols + 0.5) * cw, my + (i // cols + 0.5) * ch, cw, ch) for i in range(16)]


CLOTH = ["#0E7A3D", "#1565A8", "#8E1B26", "#2E7D6E", "#4A2F6B"]


def pool_table(rng, W, H, pal=None):
    from . import fonts as F
    cloth = rng.choice(CLOTH)
    wood, wood_d = rng.choice([("#7A4A26", "#4A2A14"), ("#3E2A1E", "#1E140D"), ("#9C6B3A", "#5E3B1A")])
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#1E1E22", "#2B2622"])
    doc = Doc(W, H, bg)
    for name in ("Table", "Balls", "Cue"):
        doc.layer(name)
    vertical = H > W
    if vertical:
        th = min(H * 0.88, W * 0.86 * 2)
        tw = th / 2
    else:
        tw = min(W * 0.88, H * 0.84 * 2)
        th = tw / 2
    x0, y0 = (W - tw) / 2, (H - th) / 2
    rail = min(tw, th) * 0.08
    cush = min(tw, th) * 0.035
    doc.add("Table", Shape(rounded_rect(x0 + rail * 0.15, y0 + rail * 0.3, tw, th, rail * 0.6), fill=mix(bg, "#000000", 0.3)))
    doc.add("Table", Shape(rounded_rect(x0, y0, tw, th, rail * 0.6), fill=wood))
    doc.add("Table", Shape(rounded_rect(x0 + rail * 0.15, y0 + rail * 0.15, tw - rail * 0.3, th - rail * 0.3, rail * 0.5), fill=None,
                           stroke=shade(wood, 0.25), width=rail * 0.06))
    ix, iy, iw, ih = x0 + rail, y0 + rail, tw - 2 * rail, th - 2 * rail
    doc.add("Table", Shape(rect(ix, iy, iw, ih), fill=shade(cloth, -0.25)))
    doc.add("Table", Shape(rect(ix + cush, iy + cush, iw - 2 * cush, ih - 2 * cush), fill=cloth))
    pr = rail * 0.55
    pockets = [(ix, iy), (ix + iw, iy), (ix, iy + ih), (ix + iw, iy + ih)]
    pockets += [(ix + iw / 2, iy), (ix + iw / 2, iy + ih)] if not vertical else [(ix, iy + ih / 2), (ix + iw, iy + ih / 2)]
    for px, py in pockets:
        doc.add("Table", Shape(circle(px, py, pr * 1.25), fill=wood_d))
        doc.add("Table", Shape(circle(px, py, pr), fill="#0B0B0B"))
    for k in range(1, 8):                                    # sights on the rails
        if k == 4:
            continue
        t = k / 8
        for side in (0, 1):
            if not vertical:
                x, y = ix + iw * t, y0 + rail * 0.5 if side == 0 else y0 + th - rail * 0.5
            else:
                x, y = x0 + rail * 0.5 if side == 0 else x0 + tw - rail * 0.5, iy + ih * t
            d = rail * 0.12
            doc.add("Table", Shape(polygon([(x, y - d), (x + d * 0.7, y), (x, y + d), (x - d * 0.7, y)]), fill="#F2EBD9"))
        if k in (2, 4, 6):
            for side in (0, 1):
                if not vertical:
                    x, y = x0 + rail * 0.5 if side == 0 else x0 + tw - rail * 0.5, iy + ih * (k / 8)
                else:
                    x, y = ix + iw * (k / 8), y0 + rail * 0.5 if side == 0 else y0 + th - rail * 0.5
                d = rail * 0.12
                doc.add("Table", Shape(polygon([(x, y - d), (x + d * 0.7, y), (x, y + d), (x - d * 0.7, y)]), fill="#F2EBD9"))
    r = min(iw, ih) * 0.045
    shadow = mix(cloth, "#000000", 0.35)
    order = [1, 9, 2, 10, 8, 3, 11, 7, 14, 4, 5, 13, 15, 6, 12]
    k = 0
    if not vertical:
        fx, fy = ix + iw * 0.72, iy + ih / 2
        for row in range(5):
            for j in range(row + 1):
                _ball(doc, F, order[k], fx + row * r * 1.75, fy + (j - row / 2) * r * 2.02, r, shadow=shadow)
                k += 1
        cx_, cy_ = ix + iw * 0.25, iy + ih / 2
        doc.add("Table", Shape(polygon([(ix + iw * 0.25, iy + cush), (ix + iw * 0.25, iy + ih - cush)], closed=False), stroke=mix(cloth, "#FFFFFF", 0.25),
                               width=r * 0.06))
    else:
        fx, fy = ix + iw / 2, iy + ih * 0.28
        for row in range(5):
            for j in range(row + 1):
                _ball(doc, F, order[k], fx + (j - row / 2) * r * 2.02, fy - row * r * 1.75, r, shadow=shadow)
                k += 1
        cx_, cy_ = ix + iw / 2, iy + ih * 0.75
    _ball(doc, F, 0, cx_, cy_, r, shadow=shadow)
    # the cue, lined up behind the cue ball
    ang = math.pi + rng.uniform(-0.25, 0.25) if not vertical else math.pi / 2 + rng.uniform(-0.25, 0.25)
    ux, uy = math.cos(ang), math.sin(ang)
    start = (cx_ + ux * r * 1.6, cy_ + uy * r * 1.6)
    L = min(iw, ih) * 1.25
    for _ in range(40):                                      # keep the whole cue on the page
        ex, ey = start[0] + ux * L, start[1] + uy * L
        if W * 0.02 < ex < W * 0.98 and H * 0.02 < ey < H * 0.98:
            break
        L *= 0.95
    px, py = -uy, ux
    w0, w1 = r * 0.22, r * 0.62

    def seg(t0, t1, a0, a1, col):
        p0 = (start[0] + ux * L * t0, start[1] + uy * L * t0)
        p1 = (start[0] + ux * L * t1, start[1] + uy * L * t1)
        doc.add("Cue", Shape(polygon([(p0[0] + px * a0, p0[1] + py * a0), (p1[0] + px * a1, p1[1] + py * a1), (p1[0] - px * a1, p1[1] - py * a1),
                                      (p0[0] - px * a0, p0[1] - py * a0)]), fill=col))
    wl = lambda t: w0 + (w1 - w0) * t      # noqa: E731
    seg(0.0, 0.015, wl(0), wl(0.015), "#2F6FB5")
    seg(0.015, 0.035, wl(0.015), wl(0.035), "#F2EBD9")
    seg(0.035, 0.62, wl(0.035), wl(0.62), "#E3C08D")
    seg(0.62, 0.66, wl(0.62), wl(0.66), "#1A1A1A")
    seg(0.66, 1.0, wl(0.66), wl(1.0), "#3A2414")
    for t in (0.72, 0.8, 0.88):
        seg(t, t + 0.025, wl(t), wl(t + 0.025), "#C9A227")
    title = ("Pool Table Top View with Racked Billiard Balls, Cue Ball and Cue Stick, Wooden Rails, Pockets and Sights, Billiards and "
             "Snooker Vector Illustration")
    return doc, _info("pool_table", "Pool Table Top View", title, ["Pool Table Top View", "Billiard Table", "Pool Table With Balls"],
                      "A top-down pool table with rails, pockets and sights, racked balls, the cue ball and a cue.",
                      ["pool table", "billiards", "pool", "snooker", "billiard table", "cue", "balls", "8 ball", "game", "bar", "sport",
                       "top view", "green cloth", "pockets", "illustration"], [cloth, wood, BALL[1]], bg,
                      element=False, extra={"themed": True, "noun": ""})


STYLES = {"chess_pieces": "Chess pieces set", "chess_board": "Chess board with pieces", "chess_pattern": "Chess seamless pattern",
          "pool_balls": "Billiard balls set", "pool_table": "Pool table (top view)"}
GENERATORS = {k: globals()[k] for k in STYLES}
