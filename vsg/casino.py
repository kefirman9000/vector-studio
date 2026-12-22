"""Casino & games: a category of its own for the casino formats that sell steadily on the stock sites, all drawn from
simple geometry:
  dice_set        - 3D dice in white, red, black or gold, single and in pairs, every face showing true pips
  roulette_wheel  - a top-down European roulette wheel with numbered pockets, wooden rim and gold turret, plus chips
  casino_icons    - nine flat casino icons: dice, slot machine, roulette, chip stack, cards, money bag, coins, gem, crown
  casino_pattern  - a seamless repeat of chips, dice, card suits, coins and lucky sevens
The card suits, poker chips and ace cards come from refs8 (the playing card symbols set)."""
import math

from .core import Doc, Shape, circle, ellipse, polygon, rect, rounded_rect, smooth_closed, star, mix, shade
from .refs7 import _info, _grid
from .refs8 import _add_suit, _chip, _ace, _union_paths, SUIT_RED, SUIT_BLACK

GOLD, GOLD_D, GOLD_L = "#D4A537", "#9C7A22", "#F2D57E"
FELT = ["#0F5132", "#14532D", "#0B3D2E", "#7A1626", "#14213D", "#101010"]

# pip positions on a face, in 0..1 face coordinates
PIPS = {1: [(0.5, 0.5)], 2: [(0.25, 0.25), (0.75, 0.75)], 3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
        4: [(0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)],
        5: [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)],
        6: [(0.25, 0.22), (0.75, 0.22), (0.25, 0.5), (0.75, 0.5), (0.25, 0.78), (0.75, 0.78)]}
DICE = {"white": ("#FFFFFF", "#1B1B1F"), "red": ("#D62839", "#FFFFFF"), "black": ("#232327", "#FFFFFF"), "gold": (GOLD, "#3A2A08"),
        "ivory": ("#F6EFDF", "#B0161E"), "blue": ("#2E6DB4", "#FFFFFF")}


def _faces(cx, cy, a, turn):
    """The three visible faces of a cube (top and the two facing us) as 3D (origin, e1, e2), plus the projection."""
    c, s_ = math.cos(turn), math.sin(turn)

    def proj(p):
        x, y, z = p
        x, y = x * c - y * s_, x * s_ + y * c
        return (cx + (x - y) * a * 0.866, cy + (x + y) * a * 0.5 - z * a + a * 0.1)

    top = ((-0.5, -0.5, 0.5), (1, 0, 0), (0, 1, 0))
    left = ((-0.5, 0.5, 0.5), (1, 0, 0), (0, 0, -1))
    right = ((0.5, 0.5, 0.5), (0, -1, 0), (0, 0, -1))
    return [(f, proj) for f in (top, left, right)]


def _fpt(face, u, v):
    (o, e1, e2), proj = face
    return proj((o[0] + e1[0] * u + e2[0] * v, o[1] + e1[1] * u + e2[1] * v, o[2] + e1[2] * u + e2[2] * v))


def _die(doc, cx, cy, a, top_n, left_n, right_n, look, turn=0.0, layer="Dice", shadow=None):
    from .clipshape import clip
    body, pip = DICE[look]
    faces = _faces(cx, cy, a, turn)
    polys = [polygon([_fpt(f, 0, 0), _fpt(f, 1, 0), _fpt(f, 1, 1), _fpt(f, 0, 1)]) for f in faces]
    sil = _union_paths(polys)
    from .outline import _fill_polys, _to_path, SC
    import pyclipper as pc
    d = a * 0.14 * SC                                   # round the cube's corners: shrink, then grow back round
    co = pc.PyclipperOffset(arc_tolerance=max(1.0, d * 0.01))
    co.AddPaths(_fill_polys(sil, 1.0), pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    small = co.Execute(-d)
    co = pc.PyclipperOffset(arc_tolerance=max(1.0, d * 0.01))
    co.AddPaths(small, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    rounded = _to_path(co.Execute(d))
    if shadow:
        doc.add("Shadows", Shape(ellipse(cx + a * 0.1, cy + a * 1.12, a * 0.95, a * 0.2), fill=shadow))
    tones = [shade(body, 0.12), shade(body, -0.08), shade(body, -0.22)] if look != "white" else ["#FFFFFF", "#ECECEC", "#D6D6D6"]
    shapes = []
    for face, poly, tone, n in zip(faces, polys, tones, (top_n, left_n, right_n)):
        shapes.append(Shape(poly, fill=tone))
        for u, v in PIPS[n]:
            pts = [_fpt(face, u + math.cos(t) * 0.09, v + math.sin(t) * 0.09) for t in [math.tau * k / 24 for k in range(24)]]
            shapes.append(Shape(polygon(pts), fill=pip if tone != pip else "#000000"))
    for sh in clip(shapes, rounded):
        doc.add(layer, sh)
    doc.add(layer, Shape(rounded, fill=None, stroke=shade(body, -0.4) if look != "white" else "#9A9A9A", width=a * 0.025))
    hl = [_fpt(faces[0], 0.15, 0.08), _fpt(faces[0], 0.55, 0.06)]
    doc.add(layer, Shape(polygon(hl, closed=False), stroke=mix(tones[0], "#FFFFFF", 0.7), width=a * 0.04, cap="round"))


def _roll(rng):
    """Three faces that can really meet on one die (opposite faces sum to 7)."""
    t = rng.randint(1, 6)
    left = rng.choice([n for n in range(1, 7) if n not in (t, 7 - t)])
    right = rng.choice([n for n in range(1, 7) if n not in (t, 7 - t, left, 7 - left)])
    return t, left, right


def dice_set(rng, W, H, pal=None):
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#0F5132", "#14213D", "#101010"])
    doc = Doc(W, H, bg)
    for name in ("Shadows", "Dice"):
        doc.layer(name)
    looks = list(DICE)
    sh_col = mix(bg, "#000000", 0.18 if bg in ("#FFFFFF", "#F4F1EA") else 0.4)
    theme = rng.choice(["mixed", "mixed", "red", "white"])
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.05)):
        a = min(cw, ch) * 0.24
        look = {"red": "red", "white": "white"}.get(theme, looks[i % len(looks)])
        if theme == "mixed" and look == "white" and bg == "#FFFFFF":
            look = "ivory"
        if i % 3 == 1:                                  # a pair
            _die(doc, cx - a * 0.75, cy + a * 0.2, a * 0.75, *_roll(rng), look, rng.uniform(-0.3, 0.3), shadow=sh_col)
            _die(doc, cx + a * 0.75, cy - a * 0.1, a * 0.75, *_roll(rng), look, rng.uniform(-0.3, 0.3), shadow=sh_col)
        else:
            _die(doc, cx, cy, a, *_roll(rng), look, rng.uniform(-0.35, 0.35), shadow=sh_col)
    word = {"red": "Red", "white": "White"}.get(theme, "Colorful")
    title = (f"Set of {word} 3D Dice, Single Dice and Pairs Showing All Faces, Casino, Craps and Board Game Gambling Vector Elements")
    return doc, _info("dice_set", f"{word} 3D Dice Set", title, [f"Set of {word} 3D Dice", "3D Dice Set", "Casino Dice Collection"],
                      "Nine 3D dice and dice pairs with true pips on every face.",
                      ["dice", "3d dice", "casino", "gambling", "craps", "board game", "luck", "game", "chance", "roll", "cube",
                       "las vegas", "set", "isolated", "icon"], [DICE[looks[0]][0], SUIT_RED, GOLD], bg)


# ---------------------------------------------------------------- roulette
EURO = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3,
        26]
REDS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}


def _sector(cx, cy, r0, r1, a0, a1, n=6):
    outer = [(cx + math.cos(a0 + (a1 - a0) * i / n) * r1, cy + math.sin(a0 + (a1 - a0) * i / n) * r1) for i in range(n + 1)]
    inner = [(cx + math.cos(a1 - (a1 - a0) * i / n) * r0, cy + math.sin(a1 - (a1 - a0) * i / n) * r0) for i in range(n + 1)]
    return polygon(outer + inner)


def _wheel(doc, F, cx, cy, R, rng, numbers=True, layer="Wheel", shadow=None):
    L = layer
    wood, wood_d = rng.choice([("#7A4A26", "#3E2412"), ("#6B4226", "#2E1B0E"), ("#8C5A2B", "#4A2C12")])
    if shadow:                                                   # a soft shadow straight below, in a few steps
        for k in range(6):
            doc.add(L, Shape(circle(cx, cy + R * 0.04, R * (1.05 - k * 0.012)), fill=mix(shadow, doc.background or "#FFFFFF", 0.85 - k * 0.15)))
    for k in range(14):                                          # the wooden rim, lit from the top
        t = k / 13
        doc.add(L, Shape(circle(cx, cy, R * (1 - t * 0.1)), fill=mix(wood_d, wood, 0.25 + 0.75 * math.sin(t * math.pi * 0.5))))
    doc.add(L, Shape(circle(cx, cy, R), fill=None, stroke=GOLD_D, width=R * 0.012))
    for k in range(8):                                           # the polished ball track
        t = k / 7
        doc.add(L, Shape(circle(cx, cy, R * (0.9 - t * 0.05)), fill=mix(shade(wood, 0.25), wood_d, t * 0.8)))
    for k in range(8):                                           # gold deflectors on the track
        a = math.tau * k / 8 + math.pi / 8
        x, y = cx + math.cos(a) * R * 0.875, cy + math.sin(a) * R * 0.875
        long_ = R * (0.035 if k % 2 else 0.022)
        ca, sa = math.cos(a), math.sin(a)
        doc.add(L, Shape(polygon([(x + ca * long_, y + sa * long_), (x - sa * R * 0.012, y + ca * R * 0.012), (x - ca * long_, y - sa * long_),
                                  (x + sa * R * 0.012, y - ca * R * 0.012)]), fill=GOLD_L, stroke=GOLD_D, width=R * 0.003))
    doc.add(L, Shape(circle(cx, cy, R * 0.85), fill="#151515"))
    seg = math.tau / 37
    off = -math.pi / 2 - seg / 2
    for i, n in enumerate(EURO):
        a0, a1 = off + i * seg, off + (i + 1) * seg
        col = "#1E9E4A" if n == 0 else (SUIT_RED if n in REDS else "#161616")
        doc.add(L, Shape(_sector(cx, cy, R * 0.7, R * 0.84, a0, a1), fill=col))
        doc.add(L, Shape(_sector(cx, cy, R * 0.56, R * 0.7, a0, a1), fill=shade(col, -0.3) if n else shade(col, -0.2)))
        doc.add(L, Shape(_sector(cx, cy, R * 0.56, R * 0.6, a0, a1), fill=shade(col, -0.5)))     # the pocket's floor in shadow
        if numbers:
            am = (a0 + a1) / 2
            tx, ty = cx + math.cos(am) * R * 0.77, cy + math.sin(am) * R * 0.77
            shapes, *_ = F.text("montserrat_bold", str(n), tx, ty, R * 0.042, R * 0.1, "#FFFFFF", keep_case=True)
            for sh in shapes:
                sh.path = sh.path.rotate(am + math.pi / 2, tx, ty)
                doc.add(L, sh)
    for i in range(37):                                          # frets
        a = off + i * seg
        for r0, r1, w in ((0.56, 0.7, 0.007), (0.7, 0.84, 0.004)):
            doc.add(L, Shape(polygon([(cx + math.cos(a) * R * r0, cy + math.sin(a) * R * r0), (cx + math.cos(a) * R * r1, cy + math.sin(a) * R * r1)],
                                     closed=False), stroke=GOLD_L if w > 0.005 else GOLD, width=R * w))
    for r_, w in ((0.84, 0.01), (0.7, 0.008), (0.56, 0.01)):
        doc.add(L, Shape(circle(cx, cy, R * r_), fill=None, stroke=GOLD, width=R * w))
    for k in range(12):                                          # the cone, darker at its foot, lighter near the top
        t = k / 11
        doc.add(L, Shape(circle(cx, cy, R * (0.55 - t * 0.33)), fill=mix(wood_d, shade(wood, 0.15), t)))
    for k in range(8):                                           # inlaid gold lines on the cone
        a = math.tau * k / 8
        doc.add(L, Shape(polygon([(cx + math.cos(a) * R * 0.24, cy + math.sin(a) * R * 0.24), (cx + math.cos(a) * R * 0.53, cy + math.sin(a) * R * 0.53)],
                                 closed=False), stroke=mix(GOLD, wood_d, 0.4), width=R * 0.006))
    # the turret, all centred: a stepped gold base, four arms with round finials, and a domed knob
    for r_, c in ((0.17, GOLD_D), (0.15, GOLD), (0.12, GOLD_D), (0.105, GOLD)):
        doc.add(L, Shape(circle(cx, cy, R * r_), fill=c))
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        arm = [(cx - sa * R * 0.022, cy + ca * R * 0.022), (cx + ca * R * 0.3 - sa * R * 0.012, cy + sa * R * 0.3 + ca * R * 0.012),
               (cx + ca * R * 0.3 + sa * R * 0.012, cy + sa * R * 0.3 - ca * R * 0.012), (cx + sa * R * 0.022, cy - ca * R * 0.022)]
        doc.add(L, Shape(polygon(arm), fill=GOLD, stroke=GOLD_D, width=R * 0.004))
        ex, ey = cx + ca * R * 0.32, cy + sa * R * 0.32
        doc.add(L, Shape(circle(ex, ey, R * 0.03), fill=GOLD_D))
        doc.add(L, Shape(circle(ex, ey, R * 0.022), fill=GOLD))
        doc.add(L, Shape(circle(ex, ey, R * 0.01), fill=GOLD_L))
    for r_, c in ((0.075, GOLD_D), (0.065, GOLD), (0.045, mix(GOLD, GOLD_L, 0.5)), (0.025, GOLD_L)):
        doc.add(L, Shape(circle(cx, cy, R * r_), fill=c))
    k = rng.randrange(37)                                        # the ball, resting in a pocket
    am = off + (k + 0.5) * seg
    bx, by = cx + math.cos(am) * R * 0.63, cy + math.sin(am) * R * 0.63
    doc.add(L, Shape(circle(bx + R * 0.006, by + R * 0.008, R * 0.03), fill="#000000"))
    doc.add(L, Shape(circle(bx, by, R * 0.03), fill="#ECECEC"))
    doc.add(L, Shape(circle(bx - R * 0.009, by - R * 0.009, R * 0.012), fill="#FFFFFF"))


def _table(doc, F, x0, y0, w, h, rng, chips=True):
    """A roulette betting layout: zero, the 3 x 12 number grid, 2 to 1 columns, dozens and the even-money bets."""
    L = "Table"
    line = "#F4F1E8"
    lw = min(w, h) * 0.006
    cw = w / 14
    ch = h / 4.8
    felt = mix(doc.background or "#0F5132", "#000000", 0.0)
    # zero, a pointed cell across the three rows
    zx = x0 + cw
    doc.add(L, Shape(polygon([(x0, y0 + ch * 1.5), (x0 + cw * 0.35, y0), (zx, y0), (zx, y0 + ch * 3), (x0 + cw * 0.35, y0 + ch * 3)]),
                     fill="#1E9E4A", stroke=line, width=lw))
    for sh in F.text("montserrat_bold", "0", x0 + cw * 0.58, y0 + ch * 1.5, ch * 0.38, cw * 0.6, "#FFFFFF", keep_case=True)[0]:
        doc.add("Text", sh)
    centres = {}
    for col in range(12):
        for row in range(3):
            n = col * 3 + (3 - row)
            x, y = zx + col * cw, y0 + row * ch
            doc.add(L, Shape(rect(x, y, cw, ch), fill=felt, stroke=line, width=lw))
            doc.add(L, Shape(ellipse(x + cw / 2, y + ch / 2, cw * 0.36, ch * 0.36), fill=SUIT_RED if n in REDS else "#161616"))
            for sh in F.text("montserrat_bold", str(n), x + cw / 2, y + ch / 2, ch * 0.26, cw * 0.55, "#FFFFFF", keep_case=True)[0]:
                doc.add("Text", sh)
            centres[n] = (x + cw / 2, y + ch / 2)
    for row in range(3):
        x, y = zx + 12 * cw, y0 + row * ch
        doc.add(L, Shape(rect(x, y, cw, ch), fill=felt, stroke=line, width=lw))
        for sh in F.text("montserrat_bold", "2 TO 1", x + cw / 2, y + ch / 2, min(ch * 0.17, cw * 0.32), ch * 0.72, line, keep_case=True)[0]:
            sh.path = sh.path.rotate(-math.pi / 2, x + cw / 2, y + ch / 2)
            doc.add("Text", sh)
    yd = y0 + 3 * ch
    for k, lab in enumerate(("1st 12", "2nd 12", "3rd 12")):
        x = zx + k * 4 * cw
        doc.add(L, Shape(rect(x, yd, cw * 4, ch * 0.9), fill=felt, stroke=line, width=lw))
        for sh in F.text("montserrat_bold", lab.upper(), x + cw * 2, yd + ch * 0.45, ch * 0.24, cw * 3, line, keep_case=True)[0]:
            doc.add("Text", sh)
    yo = yd + ch * 0.9
    for k, lab in enumerate(("1-18", "EVEN", "RED", "BLACK", "ODD", "19-36")):
        x = zx + k * 2 * cw
        doc.add(L, Shape(rect(x, yo, cw * 2, ch * 0.9), fill=felt, stroke=line, width=lw))
        mx, my = x + cw, yo + ch * 0.45
        if lab in ("RED", "BLACK"):
            c = SUIT_RED if lab == "RED" else "#161616"
            doc.add(L, Shape(polygon([(mx - cw * 0.6, my), (mx, my - ch * 0.3), (mx + cw * 0.6, my), (mx, my + ch * 0.3)]), fill=c, stroke=line, width=lw * 0.6))
        else:
            for sh in F.text("montserrat_bold", lab, mx, my, ch * 0.24, cw * 1.6, line, keep_case=True)[0]:
                doc.add("Text", sh)
    if chips:
        cols = ["#D62839", "#1B1B1F", "#2E86DE", "#2E8B57", GOLD]
        kinds = ["heart", "spade", "club", "diamond"]
        for k, n in enumerate(rng.sample(range(1, 37), rng.randint(4, 6))):
            x, y = centres[n]
            if k % 2:                                            # some bets sit on a line between two numbers
                x += cw / 2 if n <= 33 else -cw / 2
            _chip(doc, kinds[k % 4], x, y, ch * 0.4, cols[k % len(cols)])


def roulette_wheel(rng, W, H, pal=None):
    from . import fonts as F
    bg = rng.choice(FELT[:3] + ["#7A1626", "#14213D", "#101010", "#FFFFFF"])
    doc = Doc(W, H, bg)
    for name in ("Felt", "Wheel", "Table", "Text", "Cards", "Suits"):
        doc.layer(name)
    layout = rng.choice(["center", "side", "table", "both"])
    if layout == "table" and W < H * 1.3:                         # the betting layout is long: on a tall or square page, pair it with the wheel
        layout = "both"
    s = min(W, H)
    shadow = mix(bg, "#000000", 0.5)
    if layout in ("table", "both") and bg in ("#FFFFFF", "#101010", "#14213D"):
        bg = doc.background = rng.choice(FELT[:3])
        shadow = mix(bg, "#000000", 0.5)
    if layout == "center":
        _wheel(doc, F, W / 2, H / 2, s * 0.44, rng, shadow=shadow)
        extras, sub = "Top View", "Casino Roulette Wheel"
    elif layout == "side":
        cols = ["#D62839", "#1B1B1F", "#2E86DE", "#2E8B57"]
        if W >= H * 1.15:                                         # wheel on the left, chips in the space to its right
            R = min(H * 0.42, W * 0.3)
            wx = W * 0.05 + R
            _wheel(doc, F, wx, H / 2, R, rng, shadow=shadow)
            x0, x1 = wx + R + W * 0.04, W * 0.95
            cs = min((x1 - x0) / 3.4, H * 0.14)
            for j in range(3):
                _chip_stack(doc, x0 + (x1 - x0) * (j + 0.5) / 3, H * (0.45 + 0.07 * (j % 2)), cs, [cols[j], cols[(j + 1) % 4]], L="Cards",
                            n=rng.randint(4, 7))
            _chip(doc, "spade", x0 + (x1 - x0) * 0.4, H * 0.8, cs * 0.75, cols[3])
        else:                                                     # wheel on top, chips along the bottom
            R = min(W * 0.42, H * 0.3)
            wy = H * 0.05 + R
            _wheel(doc, F, W / 2, wy, R, rng, shadow=shadow)
            y0 = wy + R + H * 0.05
            cs = min(W * 0.14, (H * 0.95 - y0) * 0.4)
            for j in range(3):
                _chip_stack(doc, W * (0.22 + 0.28 * j), y0 + cs * 0.9 + (j % 2) * cs * 0.3, cs, [cols[j], cols[(j + 1) % 4]], L="Cards",
                            n=rng.randint(3, 5))
        extras, sub = "with Poker Chips", "Casino Roulette Wheel"
    elif layout == "table":
        tw = W * 0.9
        th = min(H * 0.8, tw / 14 * 4.8 * 1.25)
        _table(doc, F, (W - tw) / 2, (H - th) / 2, tw, th, rng)
        extras, sub = "Betting Table Layout", "Roulette Betting Table"
    else:
        if W >= H * 1.3:
            R = min(H * 0.4, W * 0.2)
            _wheel(doc, F, W * 0.04 + R, H / 2, R, rng, shadow=shadow)
            tx = W * 0.08 + 2 * R
            tw = W * 0.96 - tx
            th = min(H * 0.7, tw / 14 * 4.8 * 1.3)
            _table(doc, F, tx, (H - th) / 2, tw, th, rng)
        else:
            tw = W * 0.92
            th = min(H * 0.4, tw / 14 * 4.8 * 1.4)
            R = min(W * 0.4, (H * 0.9 - th) * 0.46)
            gap = (H - 2 * R - th) / 3
            _wheel(doc, F, W / 2, gap + R, R, rng, shadow=shadow)
            _table(doc, F, W * 0.04, gap * 2 + 2 * R, tw, th, rng)
        extras, sub = "and Betting Table", "Roulette Wheel and Betting Table"
    title = (f"European Roulette Wheel {extras}, Realistic Casino Roulette with Numbered Red, Black and Green Pockets, Gold Turret and "
             f"Ball, Gambling Vector Illustration") if layout != "table" else \
            ("Roulette Betting Table Layout on Green Felt with Numbers 0 to 36, Dozens, Red, Black, Odd and Even Bets and Poker Chips, "
             "Casino Gambling Vector Illustration")
    return doc, _info("roulette_wheel", sub, title, [sub, "European Roulette Wheel", "Casino Roulette"],
                      "A European roulette wheel with numbered pockets, a gold turret and the ball, and the betting layout.",
                      ["roulette", "roulette wheel", "casino", "gambling", "bet", "luck", "las vegas", "jackpot", "game", "wheel",
                       "poker chips", "red and black", "win", "betting table", "felt"], [SUIT_RED, "#151515", GOLD], bg,
                      element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- casino icons
def _slot(doc, F, cx, cy, s, L="Icons"):
    w, h = s * 1.2, s * 1.55
    x0, y0 = cx - w / 2, cy - h / 2
    doc.add(L, Shape(rounded_rect(x0 + w * 0.9, y0 + h * 0.3, w * 0.12, h * 0.08, w * 0.03), fill="#8A8F98"))
    doc.add(L, Shape(polygon([(x0 + w * 1.0, y0 + h * 0.34), (x0 + w * 1.12, y0 + h * 0.34), (x0 + w * 1.1, y0 + h * 0.05)], closed=False),
                     stroke="#8A8F98", width=w * 0.04, cap="round"))
    doc.add(L, Shape(circle(x0 + w * 1.1, y0 + h * 0.04, w * 0.07), fill=SUIT_RED))
    doc.add(L, Shape(rounded_rect(x0, y0 + h * 0.12, w, h * 0.88, w * 0.1), fill=SUIT_RED))
    doc.add(L, Shape(rounded_rect(x0 + w * 0.08, y0, w * 0.84, h * 0.22, w * 0.1), fill=GOLD))
    shapes, *_ = F.text("bebas", "JACKPOT", cx, y0 + h * 0.11, h * 0.1, w * 0.72, "#7A1626", keep_case=True)
    for sh in shapes:
        doc.add(L, sh)
    doc.add(L, Shape(rounded_rect(x0 + w * 0.08, y0 + h * 0.3, w * 0.84, h * 0.34, w * 0.05), fill="#2A2A2E"))
    for k in range(3):
        rx = x0 + w * 0.12 + k * w * 0.27
        doc.add(L, Shape(rounded_rect(rx, y0 + h * 0.33, w * 0.22, h * 0.28, w * 0.03), fill="#FFFFFF"))
        shapes, *_ = F.text("abril", "7", rx + w * 0.11, y0 + h * 0.47, h * 0.17, w * 0.2, SUIT_RED, keep_case=True)
        for sh in shapes:
            doc.add(L, sh)
    doc.add(L, Shape(rounded_rect(x0 + w * 0.2, y0 + h * 0.74, w * 0.6, h * 0.08, w * 0.03), fill="#7A1626"))
    doc.add(L, Shape(rect(x0, y0 + h * 0.9, w, h * 0.1), fill="#7A1626"))


def _chip_stack(doc, cx, cy, s, cols, L="Icons", n=6):
    """A stack of poker chips seen from the side, with the top chip's face showing."""
    h = s * 0.17
    w = s * 1.1
    base = cy + s * 0.55
    for k in range(n):
        y = base - k * h
        c = cols[k % len(cols)]
        doc.add(L, Shape(ellipse(cx, y, w / 2, s * 0.2), fill=shade(c, -0.35)))
        doc.add(L, Shape(rect(cx - w / 2, y - h, w, h), fill=shade(c, -0.12)))
        doc.add(L, Shape(ellipse(cx, y - h, w / 2, s * 0.2), fill=c))
        off = 0.5 if k % 2 else 0.0
        for q in range(4):                                   # white edge inserts, staggered from chip to chip
            t = (q + off) / 4 - 0.5 + 0.125
            x = cx + t * w * 0.92
            ww = w * 0.07 * math.cos(t * math.pi) + w * 0.01
            doc.add(L, Shape(rect(x - ww / 2, y - h * 0.85, ww, h * 0.7), fill="#FFFFFF"))
    top = base - n * h
    c = cols[(n - 1) % len(cols)]
    doc.add(L, Shape(ellipse(cx, top, w / 2, s * 0.2), fill=c))
    for q in range(8):
        a = math.tau * q / 8 + 0.2
        x, y = cx + math.cos(a) * w * 0.43, top + math.sin(a) * s * 0.17
        doc.add(L, Shape(ellipse(x, y, w * 0.045, s * 0.03), fill="#FFFFFF"))
    doc.add(L, Shape(ellipse(cx, top, w * 0.3, s * 0.11), fill=shade(c, -0.12)))
    doc.add(L, Shape(ellipse(cx, top, w * 0.3, s * 0.11), fill=None, stroke="#FFFFFF", width=s * 0.025))


def _money_bag(doc, F, cx, cy, s, L="Icons"):
    body = [(cx, cy - s * 0.35), (cx + s * 0.35, cy - s * 0.15), (cx + s * 0.62, cy + s * 0.35), (cx + s * 0.45, cy + s * 0.72),
            (cx - s * 0.45, cy + s * 0.72), (cx - s * 0.62, cy + s * 0.35), (cx - s * 0.35, cy - s * 0.15)]
    doc.add(L, Shape(smooth_closed(body, 0.5), fill="#C79A55"))
    doc.add(L, Shape(polygon([(cx - s * 0.22, cy - s * 0.38), (cx - s * 0.4, cy - s * 0.72), (cx - s * 0.1, cy - s * 0.58), (cx, cy - s * 0.78),
                              (cx + s * 0.1, cy - s * 0.58), (cx + s * 0.4, cy - s * 0.72), (cx + s * 0.22, cy - s * 0.38)]), fill="#B5874A"))
    doc.add(L, Shape(rounded_rect(cx - s * 0.3, cy - s * 0.42, s * 0.6, s * 0.1, s * 0.05), fill="#7A5226"))
    shapes, *_ = F.text("montserrat_bold", "$", cx, cy + s * 0.3, s * 0.42, s * 0.6, "#5A3A14", keep_case=True)
    for sh in shapes:
        doc.add(L, sh)


def _coins(doc, F, cx, cy, s, L="Icons"):
    for k in range(5):
        y = cy + s * 0.5 - k * s * 0.15
        doc.add(L, Shape(rounded_rect(cx - s * 0.62 - s * 0.05 * (k % 2), y - s * 0.07, s * 0.7, s * 0.14, s * 0.07), fill=GOLD_D))
        doc.add(L, Shape(rect(cx - s * 0.58 - s * 0.05 * (k % 2), y - s * 0.07, s * 0.62, s * 0.03), fill=GOLD_L))
    for dx, dy, r in ((0.35, 0.2, 0.42), (0.05, -0.25, 0.36)):
        x, y = cx + dx * s, cy + dy * s
        doc.add(L, Shape(circle(x, y, s * r), fill=GOLD_D))
        doc.add(L, Shape(circle(x, y, s * r * 0.88), fill=GOLD))
        doc.add(L, Shape(circle(x, y, s * r * 0.72), fill=None, stroke=GOLD_D, width=s * 0.03))
        shapes, *_ = F.text("montserrat_bold", "$", x, y, s * r * 0.7, s * r, GOLD_D, keep_case=True)
        for sh in shapes:
            doc.add(L, sh)


def _gem(doc, cx, cy, s, col="#4FC3F7", L="Icons"):
    top, mid, bot = cy - s * 0.45, cy - s * 0.15, cy + s * 0.6
    xs = [cx - s * 0.7, cx - s * 0.35, cx, cx + s * 0.35, cx + s * 0.7]
    doc.add(L, Shape(polygon([(xs[1], top), (xs[3], top), (xs[4], mid), (cx, bot), (xs[0], mid)]), fill=col))
    doc.add(L, Shape(polygon([(xs[1], top), (xs[2], mid), (xs[0], mid)]), fill=shade(col, 0.45)))
    doc.add(L, Shape(polygon([(xs[3], top), (xs[4], mid), (xs[2], mid)]), fill=shade(col, 0.2)))
    doc.add(L, Shape(polygon([(xs[1], top), (xs[3], top), (xs[2], mid)]), fill=shade(col, 0.6)))
    doc.add(L, Shape(polygon([(xs[0], mid), (xs[2], mid), (cx, bot)]), fill=shade(col, -0.1)))
    doc.add(L, Shape(polygon([(xs[2], mid), (xs[4], mid), (cx, bot)]), fill=shade(col, -0.3)))


def _crown(doc, cx, cy, s, L="Icons"):
    base = cy + s * 0.45
    pts = [(cx - s * 0.7, base), (cx - s * 0.78, cy - s * 0.3), (cx - s * 0.38, cy + s * 0.05), (cx, cy - s * 0.55), (cx + s * 0.38, cy + s * 0.05),
           (cx + s * 0.78, cy - s * 0.3), (cx + s * 0.7, base)]
    doc.add(L, Shape(polygon(pts), fill=GOLD))
    doc.add(L, Shape(rounded_rect(cx - s * 0.72, base - s * 0.05, s * 1.44, s * 0.2, s * 0.06), fill=GOLD_D))
    for x, y in ((cx - s * 0.78, cy - s * 0.3), (cx, cy - s * 0.55), (cx + s * 0.78, cy - s * 0.3)):
        doc.add(L, Shape(circle(x, y - s * 0.06, s * 0.09), fill=GOLD_L))
    for k, c in enumerate((SUIT_RED, "#2E86DE", SUIT_RED)):
        doc.add(L, Shape(circle(cx + (k - 1) * s * 0.4, base + s * 0.05, s * 0.06), fill=c))


def _card_fan(doc, F, cx, cy, s):
    cw_, ch_ = s * 0.7, s * 1.0
    for j, kind in enumerate(["heart", "spade", "diamond"]):
        name = f"Fan {cx:.0f} {j}"
        doc.layer(name)
        _ace(doc, F, kind, cx - cw_ / 2, cy - ch_ * 0.75, cw_, ch_, SUIT_RED if kind != "spade" else SUIT_BLACK, "#FFFFFF", "#CFCFCF",
             None, (j - 1) * 0.35, (cx, cy + ch_ * 0.35), own_layer=name)


def casino_icons(rng, W, H, pal=None):
    from . import fonts as F
    bg = rng.choice(["#FFFFFF", "#F6F2EA", "#0F5132", "#14213D", "#101010"])
    doc = Doc(W, H, bg)
    for name in ("Shadows", "Dice", "Wheel", "Icons", "Cards", "Suits"):
        doc.layer(name)
    items = ["dice", "slot", "roulette", "chips", "cards", "bag", "coins", "gem", "crown"]
    rng.shuffle(items)
    badge = rng.random() < 0.5
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.04)):
        s = min(cw, ch) * 0.38
        if badge:
            doc.add("Shadows", Shape(circle(cx, cy, s * 1.45), fill=mix(bg, "#FFFFFF" if bg in FELT + ["#101010", "#14213D"] else "#000000", 0.08)))
        it = items[i]
        if it == "dice":
            _die(doc, cx - s * 0.45, cy + s * 0.15, s * 0.5, *_roll(rng), "red", -0.2)
            _die(doc, cx + s * 0.45, cy - s * 0.1, s * 0.5, *_roll(rng), "white", 0.2)
        elif it == "slot":
            _slot(doc, F, cx - s * 0.06, cy, s)
        elif it == "roulette":
            _wheel(doc, F, cx, cy, s * 1.1, rng, numbers=False)
        elif it == "chips":
            _chip_stack(doc, cx - s * 0.4, cy + s * 0.05, s * 0.75, [SUIT_RED, "#1B1B1F"])
            _chip(doc, "spade", cx + s * 0.5, cy + s * 0.35, s * 0.45, "#2E86DE")
        elif it == "cards":
            _card_fan(doc, F, cx, cy, s)
        elif it == "bag":
            _money_bag(doc, F, cx, cy, s)
        elif it == "coins":
            _coins(doc, F, cx, cy, s)
        elif it == "gem":
            _gem(doc, cx, cy, s, rng.choice(["#4FC3F7", "#E53935", "#43A047", "#AB47BC"]))
        else:
            _crown(doc, cx, cy, s)
    title = ("Set of 9 Casino Icons, Dice, Slot Machine with Jackpot 777, Roulette Wheel, Poker Chips, Playing Cards, Money Bag, Gold "
             "Coins, Diamond and Crown, Gambling Vector Elements")
    return doc, _info("casino_icons", "Casino Icons Set", title, ["Set of Casino Icons", "Casino and Gambling Icons", "Casino Elements Set"],
                      "Nine casino icons: dice, a slot machine, a roulette wheel, chips, cards, a money bag, coins, a gem and a crown.",
                      ["casino", "gambling", "slot machine", "jackpot", "777", "roulette", "dice", "poker chips", "playing cards", "money",
                       "coins", "las vegas", "win", "icons", "set"], [SUIT_RED, GOLD, "#1B1B1F"], bg)


# ---------------------------------------------------------------- seamless pattern
def casino_pattern(rng, W, H, pal=None):
    from . import fonts as F
    bg = rng.choice(FELT + ["#FFFFFF", "#F6F2EA"])
    dark = bg not in ("#FFFFFF", "#F6F2EA")
    doc = Doc(W, H, bg)
    doc.layer("Pattern")
    cols = rng.choice([5, 6, 8])
    rows = max(2, round(cols * H / W))
    rows += rows % 2
    dx, dy = W / cols, H / rows
    s = min(dx, dy) * 0.47
    kinds = ["heart", "diamond", "club", "spade"]
    items = ["chip", "die", "suit", "coin", "seven", "suit", "chip", "die"]
    chip_cols = ["#D62839", "#1B1B1F", "#2E86DE", "#2E8B57"] if not dark else ["#D62839", GOLD, "#2E86DE", "#F2F2F2"]
    ink_dark = "#F5F1E8" if dark else SUIT_BLACK
    for j in range(rows):
        for i in range(cols):
            cx, cy = (i + 0.5 * (j % 2) + 0.25) * dx, (j + 0.5) * dy
            it = items[(i * 3 + j * 5) % len(items)]
            ang = rng.uniform(-0.5, 0.5)
            tmp = Doc(10, 10, None)
            for name in ("Shadows", "Dice", "Cards", "Suits", "P"):
                tmp.layer(name)
            k = (i + j) % 4
            if it == "chip":
                _chip(tmp, kinds[k], cx, cy, s * 0.9, chip_cols[k])
            elif it == "die":
                _die(tmp, cx, cy, s * 0.6, *_roll(rng), rng.choice(["red", "white"]), rng.uniform(-0.3, 0.3))
            elif it == "suit":
                _add_suit(tmp, "Suits", kinds[k], cx, cy, s * 0.6, SUIT_RED if k < 2 else ink_dark)
            elif it == "coin":
                tmp.add("P", Shape(circle(cx, cy, s * 0.6), fill=GOLD_D))
                tmp.add("P", Shape(circle(cx, cy, s * 0.52), fill=GOLD))
                for sh in F.text("montserrat_bold", "$", cx, cy, s * 0.45, s * 0.6, GOLD_D, keep_case=True)[0]:
                    tmp.add("P", sh)
            else:
                for sh in F.text("abril", "7", cx, cy, s * 1.2, s * 1.2, SUIT_RED if not dark else GOLD, keep_case=True)[0]:
                    tmp.add("P", sh)
            for ox in (-W, 0, W):
                for oy in (-H, 0, H):
                    x, y = cx + ox, cy + oy
                    if -s * 1.6 < x < W + s * 1.6 and -s * 1.6 < y < H + s * 1.6:
                        for _n, shapes in tmp.layers:
                            for sh in shapes:
                                sh2 = sh.moved(ox, oy)
                                sh2.path = sh2.path.rotate(ang, x, y)
                                doc.add("Pattern", sh2)
            for ox in (-W, 0, W):
                for oy in (-H, 0, H):
                    x, y = cx + dx * 0.5 + ox, cy + dy * 0.5 + oy
                    if -s < x < W + s and -s < y < H + s:
                        doc.add("Pattern", Shape(star(x, y, s * 0.12, s * 0.05, 4, 0), fill=mix(GOLD, bg, 0.25)))
    title = ("Casino Seamless Pattern, Poker Chips, Dice, Card Suits, Gold Coins and Lucky Sevens, Gambling and Las Vegas Background, "
             "Vector Repeat Wallpaper")
    return doc, _info("casino_pattern", "Casino Seamless Pattern", title, ["Casino Seamless Pattern", "Gambling Seamless Pattern",
                                                                            "Poker Seamless Pattern"],
                      "A seamless repeat of poker chips, dice, card suits, gold coins and lucky sevens.",
                      ["casino", "seamless", "pattern", "poker chips", "dice", "card suits", "coins", "lucky seven", "gambling",
                       "las vegas", "repeat", "wallpaper", "background", "poker", "jackpot"], [SUIT_RED, GOLD, bg], bg,
                      element=False, extra={"repeats": (1, 1)})


STYLES = {"dice_set": "3D dice set", "roulette_wheel": "Roulette wheel (top view)", "casino_icons": "Casino icons set",
          "casino_pattern": "Casino seamless pattern"}
GENERATORS = {k: globals()[k] for k in STYLES}

from . import games as _games   # noqa: E402
STYLES.update(_games.STYLES)
GENERATORS.update(_games.GENERATORS)
from . import games2 as _games2   # noqa: E402
STYLES.update(_games2.STYLES)
GENERATORS.update(_games2.GENERATORS)
