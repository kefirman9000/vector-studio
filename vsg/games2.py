"""More game-room themes for Casino & games: bingo, lottery and dominoes.
  bingo_set        - bingo balls with their letters and numbers, and a daubed bingo card
  lottery_tickets  - lottery tickets with numbered balls and barcodes, scratch cards half scratched, and lotto balls
  dominoes         - domino tiles with real pips: a scattered set, a train of matching ends, or the falling-domino effect
"""
import math

from .core import Doc, Shape, circle, ellipse, polygon, rect, rounded_rect, star, mix, shade
from .refs7 import _info, _grid

INK = "#1C1C1F"
LETTERS = [("B", "#1D6FD1", 1), ("I", "#D62839", 16), ("N", "#F2F2F2", 31), ("G", "#1E9E4A", 46), ("O", "#F28C28", 61)]


def _lotto_ball(doc, F, cx, cy, r, col, top, num, L="Balls", shadow=None):
    if shadow:
        doc.add(L, Shape(ellipse(cx + r * 0.1, cy + r * 0.95, r * 0.85, r * 0.18), fill=shadow))
    doc.add(L, Shape(circle(cx, cy, r), fill=col))
    from .games import _difference
    doc.add(L, Shape(_difference(circle(cx, cy, r), [circle(cx - r * 0.15, cy - r * 0.18, r * 1.0)]), fill=shade(col, -0.25), evenodd=True))
    doc.add(L, Shape(circle(cx, cy, r * 0.58), fill="#FFFFFF"))
    doc.add(L, Shape(circle(cx, cy, r * 0.58), fill=None, stroke=shade(col, -0.15), width=r * 0.03))
    if top:
        for sh in F.text("montserrat_bold", top, cx, cy - r * 0.24, r * 0.2, r * 0.5, INK, keep_case=True)[0]:
            doc.add(L, sh)
        for sh in F.text("montserrat_bold", str(num), cx, cy + r * 0.14, r * 0.34, r * 0.8, INK, keep_case=True)[0]:
            doc.add(L, sh)
    else:
        for sh in F.text("montserrat_bold", str(num), cx, cy, r * 0.4, r * 0.85, INK, keep_case=True)[0]:
            doc.add(L, sh)
    doc.add(L, Shape(ellipse(cx - r * 0.42, cy - r * 0.5, r * 0.2, r * 0.12, -0.6), fill=mix(col, "#FFFFFF", 0.7)))


def _bingo_card(doc, F, rng, x0, y0, w, dab, L="Card"):
    h = w * 1.2
    doc.add(L, Shape(rounded_rect(x0 + w * 0.02, y0 + w * 0.03, w, h, w * 0.04), fill=mix(doc.background or "#FFFFFF", "#000000", 0.25)))
    doc.add(L, Shape(rounded_rect(x0, y0, w, h, w * 0.04), fill="#FFFFFF", stroke="#D0D0D0", width=w * 0.004))
    cw = w * 0.88 / 5
    gx, gy = x0 + w * 0.06, y0 + w * 0.06
    for k, (letter, col, start) in enumerate(LETTERS):
        x = gx + k * cw
        doc.add(L, Shape(rect(x, gy, cw, cw), fill=col if letter != "N" else "#6B6B73"))
        for sh in F.text("bebas", letter, x + cw / 2, gy + cw / 2, cw * 0.55, cw * 0.8, "#FFFFFF", keep_case=True)[0]:
            doc.add(L, sh)
        nums = rng.sample(range(start, start + 15), 5)
        for row in range(5):
            y = gy + cw * (row + 1)
            doc.add(L, Shape(rect(x, y, cw, cw), fill="#FFFFFF", stroke="#C9C9CF", width=w * 0.004))
            if k == 2 and row == 2:
                doc.add(L, Shape(star(x + cw / 2, y + cw / 2, cw * 0.3, cw * 0.13, 5, -math.pi / 2), fill="#F2C14E"))
                for sh in F.text("montserrat_bold", "FREE", x + cw / 2, y + cw * 0.82, cw * 0.12, cw * 0.7, INK, keep_case=True)[0]:
                    doc.add(L, sh)
                continue
            for sh in F.text("montserrat_bold", str(nums[row]), x + cw / 2, y + cw / 2, cw * 0.3, cw * 0.7, INK, keep_case=True)[0]:
                doc.add("Nums", sh)
            if (k, row) in dab:
                doc.add("Daubs", Shape(circle(x + cw / 2 + cw * 0.03, y + cw / 2 + cw * 0.02, cw * 0.38), fill=dab[(k, row)]))
    return h


def bingo_set(rng, W, H, pal=None):
    from . import fonts as F
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#14213D", "#3A1D5C", "#0F5132"])
    doc = Doc(W, H, bg)
    for name in ("Card", "Daubs", "Nums", "Balls"):
        doc.layer(name)
    shadow = mix(bg, "#000000", 0.18 if bg in ("#FFFFFF", "#F4F1EA") else 0.4)
    layout = rng.choice(["card", "balls"]) if W > H * 1.15 else "balls"
    dcol = rng.choice(["#F15BB5", "#9B5DE5", "#FF6B35", "#00BBF9"])
    dcol = mix(dcol, "#FFFFFF", 0.25)
    if layout == "card":
        cw = min(H * 0.82 / 1.2, W * 0.42)
        x0, y0 = W * 0.06, (H - cw * 1.2) / 2
        line = rng.choice(["row", "col", "diag"])                 # a winning line plus a few stray daubs
        cells = {(2, 2)}
        if line == "row":
            r = rng.randrange(5)
            cells |= {(k, r) for k in range(5)}
        elif line == "col":
            c = rng.randrange(5)
            cells |= {(c, k) for k in range(5)}
        else:
            cells |= {(k, k) for k in range(5)}
        for _ in range(4):
            cells.add((rng.randrange(5), rng.randrange(5)))
        _bingo_card(doc, F, rng, x0, y0, cw, {c: dcol for c in cells if c != (2, 2)})
        bx0 = x0 + cw + W * 0.05
        r = min((W * 0.95 - bx0) / 8.0, H * 0.12)
        k = 0
        for j in range(3):
            for i in range(3):
                letter, col, start = LETTERS[(i + j * 3) % 5]
                x = bx0 + r * 1.1 + i * r * 2.35 + (j % 2) * r * 0.9
                y = H / 2 + (j - 1) * r * 2.6
                _lotto_ball(doc, F, x, y, r, col, letter, rng.randint(start, start + 14), shadow=shadow)
                k += 1
        title = ("Bingo Card with a Winning Line Daubed and Bingo Balls with Letters and Numbers, Lottery and Bingo Game Night Vector "
                 "Illustration")
        sub = "Bingo Card and Balls"
    else:
        for i, (cx, cy, cw, ch) in enumerate(_grid(12, W, H, 0.05)):
            letter, col, start = LETTERS[i % 5]
            _lotto_ball(doc, F, cx, cy, min(cw, ch) * 0.36, col, letter, rng.randint(start, start + 14), shadow=shadow)
        title = "Set of Bingo Balls with Letters B I N G O and Numbers, Colorful Lottery Balls, Bingo Game Night Vector Elements"
        sub = "Bingo Balls Set"
    return doc, _info("bingo_set", sub, title, [sub, "Bingo Balls Set", "Bingo Game Elements"],
                      "Bingo balls with their letters and numbers, and a bingo card with a winning line daubed.",
                      ["bingo", "bingo balls", "bingo card", "lottery", "lotto", "game night", "numbers", "win", "luck", "casino",
                       "gambling", "jackpot", "balls", "set", "illustration"], [c for _, c, _ in LETTERS[:3]], bg)


# ---------------------------------------------------------------- lottery
def _ticket(doc, F, rng, x0, y0, w, h, col, L="Tickets"):
    """A lottery ticket: a coloured header, a row of numbered balls, a barcode, and notched perforated ends."""
    from .games import _difference
    body = rounded_rect(x0, y0, w, h, h * 0.06)
    notches = [circle(x0, y0 + h / 2, h * 0.09), circle(x0 + w, y0 + h / 2, h * 0.09)]
    shape = _difference(body, notches)
    doc.add(L, Shape(shape, fill=mix(col, "#000000", 0.35), evenodd=True))
    sh2 = shape.translate(-w * 0.006, -h * 0.02)
    doc.add(L, Shape(sh2, fill="#FFFDF6", evenodd=True))
    from .clipshape import clip
    for sh in clip([Shape(rect(x0 - w, y0 - h, w * 3, h * 0.3 + h), fill=col)], sh2):
        doc.add(L, sh)
    for sh in F.text("bebas", rng.choice(["LOTTERY", "LOTTO", "MEGA LOTTO", "JACKPOT"]), x0 + w * 0.32, y0 + h * 0.12, h * 0.13, w * 0.5, "#FFFFFF",
                     keep_case=True)[0]:
        doc.add(L, sh.moved(-w * 0.006, -h * 0.02))
    for sh in F.text("montserrat_bold", "$" + rng.choice(["1", "2", "5"]), x0 + w * 0.86, y0 + h * 0.12, h * 0.12, w * 0.2, "#FFFFFF",
                     keep_case=True)[0]:
        doc.add(L, sh.moved(-w * 0.006, -h * 0.02))
    nums = sorted(rng.sample(range(1, 50), 6))
    rr = min(w / 16, h * 0.13)
    for k, n in enumerate(nums):
        x = x0 + w * 0.12 + k * (w * 0.76 / 5)
        y = y0 + h * 0.48
        c = col if k < 5 else "#F2C14E"
        doc.add(L, Shape(circle(x, y, rr), fill=c))
        doc.add(L, Shape(circle(x, y, rr * 0.7), fill="#FFFFFF"))
        for sh in F.text("montserrat_bold", f"{n:02d}", x, y, rr * 0.55, rr * 1.2, INK, keep_case=True)[0]:
            doc.add(L, sh)
    bx = x0 + w * 0.12
    k = 0
    while bx < x0 + w * 0.62:                                      # a barcode
        bw = w * rng.choice([0.004, 0.006, 0.01])
        doc.add(L, Shape(rect(bx, y0 + h * 0.7, bw, h * 0.16), fill=INK))
        bx += bw + w * rng.choice([0.004, 0.007])
        k += 1
    for sh in F.text("montserrat", f"No. {rng.randint(100000, 999999)}", x0 + w * 0.8, y0 + h * 0.78, h * 0.06, w * 0.3, "#55555C",
                     keep_case=True)[0]:
        doc.add(L, sh)
    for k in range(int(h / (h * 0.06))):                           # perforation dots near the right end
        y = y0 + h * 0.08 + k * h * 0.06
        if abs(y - (y0 + h / 2)) > h * 0.12 and y < y0 + h * 0.92:
            doc.add(L, Shape(circle(x0 + w * 0.93, y, h * 0.012), fill=mix(col, "#FFFFFF", 0.3)))


def _scratch(doc, F, rng, x0, y0, w, h, col, L="Tickets", word=None, prize=None):
    doc.add(L, Shape(rounded_rect(x0 + w * 0.015, y0 + w * 0.02, w, h, w * 0.05), fill=mix(col, "#000000", 0.4)))
    doc.add(L, Shape(rounded_rect(x0, y0, w, h, w * 0.05), fill=col))
    for k in range(10):
        a = math.tau * k / 10
        doc.add(L, Shape(polygon([(x0 + w / 2, y0 + h * 0.2), (x0 + w / 2 + math.cos(a) * w, y0 + h * 0.2 + math.sin(a) * w),
                                  (x0 + w / 2 + math.cos(a + 0.3) * w, y0 + h * 0.2 + math.sin(a + 0.3) * w)]), fill=shade(col, 0.12)))
    from .clipshape import clip
    rays = doc.layer(L)[-10:]
    del doc.layer(L)[-10:]
    for sh in clip(rays, rounded_rect(x0, y0, w, h, w * 0.05)):
        doc.add(L, sh)
    for sh in F.text("shrikhand", word or rng.choice(["LUCKY 7", "WIN BIG", "CASH", "BONUS"]), x0 + w / 2, y0 + h * 0.18, h * 0.1, w * 0.8, "#FFFFFF",
                     keep_case=True)[0]:
        doc.add(L, sh)
    sx, sy, sw, sh_ = x0 + w * 0.1, y0 + h * 0.34, w * 0.8, h * 0.52
    doc.add(L, Shape(rounded_rect(sx, sy, sw, sh_, w * 0.03), fill="#FFFFFF"))
    prize = prize or rng.choice(["$100", "$500", "WIN", "$1000"])
    for s2 in F.text("montserrat_bold", prize, sx + sw * 0.5, sy + sh_ * 0.5, sh_ * 0.22, sw * 0.8, "#D62839", keep_case=True)[0]:
        doc.add(L, s2)
    # silver foil over the right part, with a ragged scratched edge
    edge_x = sx + sw * rng.uniform(0.45, 0.6)
    pts = [(sx + sw, sy), (edge_x, sy)]
    for k in range(13):
        pts.append((edge_x + sw * 0.05 * math.sin(k * 1.9) + sw * 0.02 * ((k % 2) * 2 - 1), sy + sh_ * k / 12))
    pts += [(sx + sw, sy + sh_)]
    foil = clip([Shape(polygon(pts), fill="#B9BEC5")], rounded_rect(sx, sy, sw, sh_, w * 0.03))
    for s2 in foil:
        doc.add(L, s2)
    for k in range(18):
        x, y = sx + sw * (0.7 + 0.25 * ((k * 0.37) % 1)), sy + sh_ * ((k * 0.61) % 1)
        doc.add(L, Shape(rect(x, y, sw * 0.03, sh_ * 0.012), fill="#D8DCE1"))
    for k in range(9):                                            # scratched-off flakes
        x, y = edge_x - sw * rng.uniform(0.05, 0.35), sy + sh_ + h * rng.uniform(0.02, 0.1)
        doc.add(L, Shape(polygon([(x, y), (x + w * 0.02, y - h * 0.006), (x + w * 0.012, y + h * 0.01)]), fill="#B9BEC5"))
    for sh in F.text("montserrat_bold", "SCRATCH HERE", sx + sw * 0.82, sy + sh_ * 0.5, sh_ * 0.07, sw * 0.3, "#7C828B", keep_case=True)[0]:
        sh.path = sh.path.rotate(-math.pi / 2, sx + sw * 0.82, sy + sh_ * 0.5)
        doc.add(L, sh)


def lottery_tickets(rng, W, H, pal=None):
    from . import fonts as F
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#14213D", "#1F3A2E"])
    doc = Doc(W, H, bg)
    for name in ("Tickets", "Balls"):
        doc.layer(name)
    cols = rng.sample(["#D62839", "#1D6FD1", "#1E9E4A", "#7B2CBF", "#F28C28"], 3)
    shadow = mix(bg, "#000000", 0.18 if bg in ("#FFFFFF", "#F4F1EA") else 0.4)
    if W >= H:
        th = min(H * 0.34, W * 0.4 * 0.42)
        tw = th / 0.42
        gap = (H - 2 * th) / 3
        for k in range(2):
            _ticket(doc, F, rng, W * 0.05, gap + k * (th + gap), tw, th, cols[k])
        sh_ = min(H * 0.72, (W * 0.22) * 1.45)
        sw = sh_ / 1.45
        sx = W * 0.05 + tw + W * 0.05
        _scratch(doc, F, rng, sx, (H - sh_) / 2, sw, sh_, cols[2])
        bx0 = sx + sw + W * 0.04
        r = min((W * 0.97 - bx0) / 3.6, H * 0.11)
        for k in range(4):
            _lotto_ball(doc, F, bx0 + r * 1.1 + (k % 2) * r * 2.2, H / 2 + (k - 1.5) * r * 2.1, r,
                        rng.choice(["#F2C14E", "#D62839", "#1D6FD1", "#1E9E4A"]), None, rng.randint(1, 49), L="Balls", shadow=shadow)
    else:
        tw = W * 0.86
        th = tw * 0.42
        sw = W * 0.4
        sh_ = sw * 1.45
        r = W * 0.07
        scale = min(1.0, H * 0.9 / (th + sh_ + 2 * r))
        th, sh_, r = th * scale, sh_ * scale, r * scale
        tw, sw = th / 0.42, sh_ / 1.45
        g = (H - th - sh_ - 2 * r) / 4
        _ticket(doc, F, rng, (W - tw) / 2, g, tw, th, cols[0])
        words = rng.sample(["LUCKY 7", "WIN BIG", "CASH", "BONUS"], 2)
        prizes = rng.sample(["$100", "$500", "WIN", "$1000"], 2)
        _scratch(doc, F, rng, W / 2 - sw - W * 0.03, 2 * g + th, sw, sh_, cols[2], word=words[0], prize=prizes[0])
        _scratch(doc, F, rng, W / 2 + W * 0.03, 2 * g + th, sw, sh_, cols[1], word=words[1], prize=prizes[1])
        for k in range(5):
            _lotto_ball(doc, F, W / 2 + (k - 2) * r * 2.5, 3 * g + th + sh_ + r, r, rng.choice(["#F2C14E", "#D62839", "#1D6FD1", "#1E9E4A"]),
                        None, rng.randint(1, 49), L="Balls", shadow=shadow)
    title = ("Lottery Tickets with Lucky Numbers and Barcodes, Scratch Cards with a Prize Revealed and Lotto Balls, Lottery and "
             "Jackpot Vector Illustration Set")
    return doc, _info("lottery_tickets", "Lottery Tickets and Scratch Cards", title,
                      ["Lottery Tickets and Scratch Cards", "Lottery Ticket Set", "Scratch Card Set"],
                      "Lottery tickets with numbers and barcodes, scratch cards with a prize showing, and lotto balls.",
                      ["lottery", "lottery ticket", "scratch card", "lotto", "jackpot", "win", "prize", "luck", "numbers", "gambling",
                       "casino", "ticket", "money", "set", "illustration"], cols, bg)


# ---------------------------------------------------------------- dominoes
PIP3 = {0: [], 1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
TILE = {"white": ("#F7F5EE", INK, "#C9C3B4"), "black": ("#1E1E22", "#F7F5EE", "#000000"), "ivory": ("#EFE3C8", "#7A1626", "#BCA97F")}


def _domino(doc, cx, cy, a, b, s, ang, look, L="Tiles", shadow=None, depth=True):
    """A domino tile centred on (cx, cy), long side 2 s, turned ang radians; a on the top half, b on the bottom."""
    face, pip, edge = TILE[look]
    w, h = s, s * 2
    shapes = []
    if shadow:
        shapes.append(Shape(rounded_rect(cx - w / 2 + s * 0.06, cy - h / 2 + s * 0.1, w, h, s * 0.14), fill=shadow))
    if depth:
        shapes.append(Shape(rounded_rect(cx - w / 2 + s * 0.03, cy - h / 2 + s * 0.05, w, h, s * 0.14), fill=edge))
    shapes.append(Shape(rounded_rect(cx - w / 2, cy - h / 2, w, h, s * 0.14), fill=face))
    shapes.append(Shape(rect(cx - w * 0.38, cy - s * 0.018, w * 0.76, s * 0.036), fill=mix(pip, face, 0.35)))
    shapes.append(Shape(circle(cx, cy, s * 0.05), fill=mix(pip, face, 0.2)))
    for half, n in ((-1, a), (1, b)):
        for px, py in PIP3[n]:
            shapes.append(Shape(circle(cx + px * w * 0.27, cy + half * s * 0.5 + py * s * 0.27, s * 0.085), fill=pip))
    for sh in shapes:
        if ang:
            sh.path = sh.path.rotate(ang, cx, cy)
        doc.add(L, sh)


def dominoes(rng, W, H, pal=None):
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#0F5132", "#7A4A26", "#14213D"])
    look = rng.choice(["white", "white", "black", "ivory"])
    if look == "black" and bg in ("#14213D",):
        bg = "#F4F1EA"
    doc = Doc(W, H, bg)
    doc.layer("Tiles")
    shadow = mix(bg, "#000000", 0.15 if bg in ("#FFFFFF", "#F4F1EA") else 0.35)
    layout = rng.choice(["set", "train", "falling"])
    s_ = min(W, H)
    if layout == "set":
        tiles = rng.sample([(a, b) for a in range(7) for b in range(a, 7)], 12)
        for i, (cx, cy, cw, ch) in enumerate(_grid(12, W, H, 0.06)):
            s = min(cw * 0.42, ch * 0.32)
            _domino(doc, cx, cy, *tiles[i], s, rng.uniform(-0.35, 0.35), look, shadow=shadow)
        sub, what = "Set of Domino Tiles", "a set of domino tiles with real pips, turned this way and that"
        title = "Set of Domino Tiles with Pips, Classic Dominoes Board Game Pieces, Isolated Vector Elements"
    elif layout == "train":
        s = s_ * 0.09
        n = int(W * 0.86 / (s * 2.1))
        x = (W - n * s * 2.1) / 2 + s * 1.05
        prev = rng.randint(0, 6)
        for k in range(n):
            nxt = rng.randint(0, 6)
            y = H / 2 + math.sin(k * 0.7) * s * 1.2
            if k % 4 == 2:                                       # a double laid crosswise, as in a real game
                _domino(doc, x, y, prev, prev, s, 0, look, shadow=shadow)
                x += s * 1.6
                continue
            _domino(doc, x, y, prev, nxt, s, -math.pi / 2, look, shadow=shadow)
            prev = nxt
            x += s * 2.1
        sub, what = "Domino Game Line", "a line of dominoes laid end to end with matching numbers"
        title = "Line of Dominoes with Matching Ends, Domino Game in Play on the Table, Board Game Vector Illustration"
    else:
        n = 9
        s = min(W / (n * 1.75), H * 0.2)
        base = H / 2 + s
        x_start = (W - (n - 1) * s * 1.6 - s) / 2 + s * 0.5
        for k in range(n):                                       # standing tiles, the first ones already toppling
            x = x_start + k * s * 1.6
            tilt = [0.55, 0.42, 0.3, 0.16][k] if k < 4 else 0.0     # tipping to the right, each resting on the next
            px, py = x + s * 0.5, base                         # tip over the far bottom corner
            doc.layer("Tiles")
            _domino(doc, px - s * 0.5, base - s, rng.randint(0, 6), rng.randint(0, 6), s, 0, look, L=f"Tile {k}", depth=True)
            if tilt:
                for sh in doc.layer(f"Tile {k}"):
                    sh.path = sh.path.rotate(tilt, px, py)
        doc.add("Tiles", Shape(ellipse(W / 2, base + s * 0.05, (n - 1) * s * 0.85 + s, s * 0.12), fill=shadow))
        sub, what = "Falling Dominoes", "a row of dominoes toppling one after another"
        title = "Falling Dominoes, Domino Effect Chain Reaction Concept, Row of Toppling Domino Tiles, Business Concept Vector Illustration"
    return doc, _info("dominoes", sub, title, [sub, "Domino Tiles", "Dominoes"], what[0].upper() + what[1:] + ".",
                      ["dominoes", "domino", "domino tiles", "board game", "game", "pips", "domino effect", "chain reaction",
                       "strategy", "tiles", "leisure", "table game", "set", "illustration", "concept"], [TILE[look][0], TILE[look][1]], bg,
                      element=layout == "set", extra=None if layout == "set" else {"themed": True, "noun": ""})


STYLES = {"bingo_set": "Bingo balls and card", "lottery_tickets": "Lottery tickets and scratch cards", "dominoes": "Dominoes"}
GENERATORS = {k: globals()[k] for k in STYLES}
