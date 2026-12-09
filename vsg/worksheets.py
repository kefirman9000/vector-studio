"""Kids worksheets: letter tracing, number tracing with counting, shape tracing, math practice (addition and
subtraction), mazes and count-and-write pages. Printable pages with a title band and a name line."""
import math

from .core import luminance, Doc, Path, rect, rounded_rect, circle, ellipse, polygon, star, regular_polygon, smooth_closed, shade, mix
from .brand import Pen
from .export import _flatten
from . import lettering as L

INK = "#2B2D42"
GUIDE = "#9AA5B1"
BRIGHT = ["#FF6B6B", "#FFB703", "#06D6A0", "#118AB2", "#8338EC", "#FB8500", "#EF476F", "#3A86FF"]


PACK = {}      # set while building a printable pack so every page shares one look: {"style": ..., "acc": ...}


def _page(rng, W, H, title, sub=None):
    doc = Doc(W, H, "#FFFFFF")
    pen = Pen(doc)
    s = min(W, H)
    acc = PACK.get("acc") or rng.choice(BRIGHT)
    m = s * 0.05
    style = PACK.get("style") or rng.choice(["band", "frame", "dots"])
    if style == "frame":
        pen(rounded_rect(m * 0.5, m * 0.5, W - m, H - m, s * 0.03), stroke=acc, width=s * 0.008)
    elif style == "dots":
        k = 0
        x = m
        while x < W - m:
            for y in (m * 0.6, H - m * 0.6):
                pen(circle(x, y, s * 0.006), fill=BRIGHT[k % len(BRIGHT)])
            k += 1
            x += s * 0.03
    hb = s * 0.11
    pen(rounded_rect(m, m, W - 2 * m, hb, hb * 0.3), fill=acc)
    pen.text(title, W / 2, m + hb * (0.42 if sub else 0.5), hb * 0.36, "#FFFFFF", (W - 2 * m) * 0.8, 2.2)
    if sub:
        pen.text(sub, W / 2, m + hb * 0.8, hb * 0.13, "#FFFFFF", (W - 2 * m) * 0.8, 1.5)
    ny = m + hb + s * 0.045
    pen.text("NAME", m + s * 0.05, ny, s * 0.022, INK, None, 1.6)
    pen(Path().M(m + s * 0.1, ny + s * 0.012).L(W * 0.62, ny + s * 0.012), stroke=GUIDE, width=s * 0.002)
    pen.text("DATE", W * 0.68, ny, s * 0.022, INK, None, 1.6)
    pen(Path().M(W * 0.72, ny + s * 0.012).L(W - m - s * 0.02, ny + s * 0.012), stroke=GUIDE, width=s * 0.002)
    return doc, pen, acc, ny + s * 0.05, m


def _dotted(pen, txt, cx, cy, h, col, stroke=1.6, gap=None, r=None):
    """Draw text as a row of dots along each stroke, for tracing."""
    shapes, w, _ = L.text(txt, cx, cy, h, None, col, stroke, font=False)
    gap = gap or h * 0.06
    r = r or h * 0.022
    for sh in shapes:
        for pts, closed in _flatten(sh.path, 1.0, tol=0.3):
            seq = pts + ([pts[0]] if closed else [])
            acc = gap
            for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
                L_ = math.hypot(x1 - x0, y1 - y0)
                t = 0.0
                while acc + (L_ - t) >= gap:
                    t += gap - acc
                    acc = 0.0
                    pen(circle(x0 + (x1 - x0) * t / L_, y0 + (y1 - y0) * t / L_, r), fill=col)
                acc += L_ - t
    return w


def _dotted_path(pen, path, col, gap, r):
    for pts, closed in _flatten(path, 1.0, tol=0.3):
        seq = pts + ([pts[0]] if closed else [])
        acc = gap
        for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
            L_ = math.hypot(x1 - x0, y1 - y0) or 1e-9
            t = 0.0
            while acc + (L_ - t) >= gap:
                t += gap - acc
                acc = 0.0
                pen(circle(x0 + (x1 - x0) * t / L_, y0 + (y1 - y0) * t / L_, r), fill=col)
            acc += L_ - t


def _tw(t, h, st, font=None):
    return L.measure(t, h, st, font)


def _guides(pen, x0, x1, top, h, s):
    pen(Path().M(x0, top).L(x1, top), stroke=GUIDE, width=s * 0.0022)
    pen(Path().M(x0, top + h).L(x1, top + h), stroke=INK, width=s * 0.0028)
    x = x0
    while x < x1:                                      # dashed midline
        pen(Path().M(x, top + h / 2).L(min(x1, x + s * 0.012), top + h / 2), stroke=GUIDE, width=s * 0.0018)
        x += s * 0.022


def _info(style, subj, full, shorts, desc, tags, acc, must):
    return {"kind": "calendar", "style": style, "subject": subj, "motifs": [subj.lower()],
            "tags": ["worksheet", "printable", "kids", "preschool", "kindergarten", "education", "activity page"] + tags,
            "colors": ["#FFFFFF", acc, INK], "bg": "#FFFFFF", "size_class": "design_elements",
            "title_parts": (full, shorts, desc), "must": must, "generic_key": "worksheet"}


# ------------------------------------------------------------------ letters
def letter_tracing(rng, W, H, pal, letters=None):
    if not letters:
        start = rng.randint(0, 21)
        letters = [chr(65 + start + k) for k in range(rng.choice([4, 5]))]
    doc, pen, acc, y, m = _page(rng, W, H, "TRACE THE LETTERS", f"{letters[0]} TO {letters[-1]}")
    s = min(W, H)
    rows = len(letters)
    room = H - m - y - s * 0.03
    rh = room / rows
    lh = rh * 0.55
    for i, ch in enumerate(letters):
        top = y + rh * i + rh * 0.22
        _guides(pen, m + s * 0.02, W - m - s * 0.02, top, lh, s)
        col = BRIGHT[i % len(BRIGHT)]
        x = m + s * 0.08
        pen.text(ch, x, top + lh / 2, lh, col, None, 1.9, font=False)
        step = lh * 1.0
        x += step * 1.35
        while x < W - m - step * 0.4:
            _dotted(pen, ch, x, top + lh / 2, lh, mix(INK, "#FFFFFF", 0.35), 1.9)
            x += step
    full = (f"Letter Tracing Worksheet {letters[0]} to {letters[-1]}, Printable Alphabet Handwriting Practice Page for Preschool "
            f"and Kindergarten with Dotted Letters and Guide Lines")
    shorts = [f"Letter Tracing Worksheet {letters[0]} to {letters[-1]}", "Letter Tracing Worksheet", "Tracing Worksheet"]
    desc = f"Printable alphabet tracing worksheet for letters {', '.join(letters)}, each with a colored example and dotted copies on guide lines."
    return doc, _info("letter_tracing", "Letter Tracing Worksheet", full, shorts, desc,
                      ["letter tracing", "alphabet", "handwriting", "abc", "writing practice", "tracing", "dotted letters"] + [l.lower() for l in letters],
                      acc, ["letter tracing", "worksheet", "alphabet"])


# ------------------------------------------------------------------ numbers with counting
def _thing(pen, kind, x, y, r, col):
    if kind == "apple":
        pen(circle(x - r * 0.35, y, r * 0.7), fill=col)
        pen(circle(x + r * 0.35, y, r * 0.7), fill=col)
        pen(Path().M(x, y - r * 0.55).L(x + r * 0.1, y - r * 1.0), stroke="#6B4226", width=r * 0.15)
        pen(ellipse(x + r * 0.35, y - r * 0.85, r * 0.3, r * 0.14, -0.5), fill="#2A9D50")
    elif kind == "star":
        pen(star(x, y, r, r * 0.45, 5), fill=col)
    elif kind == "heart":
        p = Path().M(x, y + r * 0.85)
        p.C(x - r * 1.2, y, x - r * 0.8, y - r * 0.95, x, y - r * 0.4)
        p.C(x + r * 0.8, y - r * 0.95, x + r * 1.2, y, x, y + r * 0.85)
        pen(p.Z(), fill=col)
    elif kind == "balloon":
        pen(ellipse(x, y - r * 0.2, r * 0.7, r * 0.85), fill=col)
        pen(Path().M(x, y + r * 0.65).C(x - r * 0.2, y + r * 0.9, x + r * 0.2, y + r * 1.0, x, y + r * 1.25), stroke=INK, width=r * 0.06)
    elif kind == "fish":
        pen(ellipse(x, y, r * 0.75, r * 0.45), fill=col)
        pen(polygon([(x + r * 0.6, y), (x + r * 1.1, y - r * 0.4), (x + r * 1.1, y + r * 0.4)]), fill=col)
        pen(circle(x - r * 0.4, y - r * 0.08, r * 0.09), fill=INK)
    else:                                              # flower
        for k in range(5):
            a = k * 2 * math.pi / 5
            pen(circle(x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a), r * 0.38), fill=col)
        pen(circle(x, y, r * 0.3), fill="#FFD166")


THINGS = ["apple", "star", "heart", "balloon", "fish", "flower"]


def number_tracing(rng, W, H, pal, nums=None):
    start = rng.choice([1, 1, 4, 6])
    if not nums:
        nums = list(range(start, start + rng.choice([4, 5])))
        nums = [n for n in nums if n <= 10]
    else:
        start = nums[0]
    doc, pen, acc, y, m = _page(rng, W, H, "TRACE AND COUNT", f"NUMBERS {nums[0]} TO {nums[-1]}")
    s = min(W, H)
    rows = len(nums)
    room = H - m - y - s * 0.03
    rh = room / rows
    lh = rh * 0.5
    for i, n in enumerate(nums):
        top = y + rh * i + rh * 0.25
        col = BRIGHT[(i + 2) % len(BRIGHT)]
        kind = THINGS[(i + start) % len(THINGS)]
        # objects to count
        pen(rounded_rect(m + s * 0.01, top - rh * 0.12, W * 0.36, lh + rh * 0.24, s * 0.02), stroke=GUIDE, width=s * 0.0025)
        per = 5
        r = min(lh * 0.22, W * 0.32 / (per * 2.4))
        for k in range(n):
            cx = m + s * 0.04 + r * 1.3 + (k % per) * r * 2.5
            cy = top + (lh * 0.28 if n > per else lh * 0.5) + (k // per) * lh * 0.48
            _thing(pen, kind, cx, cy, r, col)
        x0 = m + W * 0.4
        _guides(pen, x0, W - m - s * 0.02, top, lh, s)
        x = x0 + lh * 0.45
        w_ = _tw(str(n), lh, 2.4, False)
        pen.text(str(n), x + w_ / 2, top + lh / 2, lh, col, None, 2.4, font=False)
        step = max(lh * 0.85, w_ + lh * 0.35)
        x += step + w_ * 0.2
        while x + w_ < W - m - s * 0.02:
            _dotted(pen, str(n), x + w_ / 2, top + lh / 2, lh, mix(INK, "#FFFFFF", 0.35), 2.4)
            x += step
    full = (f"Number Tracing and Counting Worksheet {nums[0]} to {nums[-1]}, Printable Math Page for Preschool and Kindergarten "
            f"with Dotted Numbers and Cute Objects to Count")
    shorts = [f"Number Tracing Worksheet {nums[0]} to {nums[-1]}", "Number Tracing Worksheet", "Counting Worksheet"]
    desc = f"Printable number tracing and counting worksheet for {nums[0]} to {nums[-1]}: count the pictures, then trace the dotted numbers."
    return doc, _info("number_tracing", "Number Tracing Worksheet", full, shorts, desc,
                      ["number tracing", "counting", "numbers", "math", "123", "early math", "tracing"], acc,
                      ["number tracing", "worksheet", "counting"])


# ------------------------------------------------------------------ shapes
def _shape_path(kind, x, y, r):
    if kind == "circle":
        return circle(x, y, r)
    if kind == "square":
        return rect(x - r, y - r, 2 * r, 2 * r)
    if kind == "triangle":
        return regular_polygon(x, y + r * 0.15, r * 1.1, 3)
    if kind == "star":
        return star(x, y, r * 1.05, r * 0.45, 5)
    if kind == "heart":
        p = Path().M(x, y + r * 0.9)
        p.C(x - r * 1.3, y, x - r * 0.85, y - r * 1.05, x, y - r * 0.45)
        p.C(x + r * 0.85, y - r * 1.05, x + r * 1.3, y, x, y + r * 0.9)
        return p.Z()
    if kind == "diamond":
        return regular_polygon(x, y, r * 1.05, 4)
    if kind == "hexagon":
        return regular_polygon(x, y, r, 6)
    return ellipse(x, y, r * 1.2, r * 0.75)


def shape_tracing(rng, W, H, pal):
    kinds = rng.sample(["circle", "square", "triangle", "star", "heart", "diamond", "hexagon", "oval"], rng.choice([4, 5]))
    doc, pen, acc, y, m = _page(rng, W, H, "TRACE THE SHAPES")
    s = min(W, H)
    rows = len(kinds)
    rh = (H - m - y - s * 0.03) / rows
    for i, k in enumerate(kinds):
        cy = y + rh * (i + 0.5)
        r = rh * 0.32
        col = BRIGHT[i % len(BRIGHT)]
        pen(_shape_path(k, m + s * 0.08, cy, r), fill=col)
        pen.text(k.upper(), m + s * 0.08, cy + r * 1.45, rh * 0.11, INK, s * 0.2, 1.6)
        x = m + s * 0.08 + r * 3.2
        while x < W - m - r * 1.2:
            _dotted_path(pen, _shape_path(k, x, cy, r), mix(INK, "#FFFFFF", 0.35), s * 0.012, s * 0.0028)
            x += r * 2.9
    names = ", ".join(k.title() for k in kinds[:-1]) + " and " + kinds[-1].title()
    full = (f"Shape Tracing Worksheet with {names}, Printable Preschool Activity Page for Fine Motor Skills "
            f"and Learning Basic Shapes")
    shorts = ["Shape Tracing Worksheet for Preschool", "Shape Tracing Worksheet", "Shapes Worksheet"]
    desc = f"Printable shape tracing worksheet: a colored {', '.join(kinds)} with dotted copies to trace."
    return doc, _info("shape_tracing", "Shape Tracing Worksheet", full, shorts, desc,
                      ["shapes", "shape tracing", "geometry", "fine motor", "tracing", "basic shapes"] + kinds, acc,
                      ["shape tracing", "worksheet", "shapes"])


# ------------------------------------------------------------------ math
def math_practice(rng, W, H, pal, op=None, top_n=None):
    op = op or rng.choice(["+", "-", "mixed"])
    top_n = top_n or rng.choice([10, 10, 20])
    title = {"+": "ADDITION", "-": "SUBTRACTION", "mixed": "ADD AND SUBTRACT"}[op]
    doc, pen, acc, y, m = _page(rng, W, H, title, f"NUMBERS UP TO {top_n}")
    s = min(W, H)
    cols = 4 if W < H * 1.1 else 5
    rows = 5 if H > W else 4
    cw = (W - 2 * m) / cols
    rh = (H - m - y - s * 0.02) / rows
    th = min(cw, rh) * 0.16
    probs = []
    for i in range(rows * cols):
        o = op if op != "mixed" else rng.choice("+-")
        a = rng.randint(1, top_n - 1)
        b = rng.randint(1, top_n - a) if o == "+" else rng.randint(0, a)
        probs.append((a, o, b))
    for k, (a, o, b) in enumerate(probs):
        cx = m + cw * (k % cols + 0.5)
        cy = y + rh * (k // cols) + rh * 0.42
        box = rounded_rect(cx - cw * 0.4, cy - rh * 0.36, cw * 0.8, rh * 0.8, s * 0.015)
        pen(box, fill=mix(BRIGHT[k % len(BRIGHT)], "#FFFFFF", 0.88))
        rx = cx + cw * 0.14
        y1, y2 = cy - rh * 0.23, cy + rh * 0.06
        pen.text(str(a), rx - _tw(str(a), th, 2.0) / 2, y1, th, INK, None, 2.0)
        pen.text(str(b), rx - _tw(str(b), th, 2.0) / 2, y2, th, INK, None, 2.0)
        pen.text(o, cx - cw * 0.22, y2, th, BRIGHT[k % len(BRIGHT)], None, 2.2)
        yl = y2 + th * 0.8
        pen(Path().M(cx - cw * 0.3, yl).L(cx + cw * 0.28, yl), stroke=INK, width=s * 0.003)
        pen(rounded_rect(cx - cw * 0.12, yl + rh * 0.04, cw * 0.4, rh * 0.17, s * 0.008), fill="#FFFFFF")
        pen(rounded_rect(cx - cw * 0.12, yl + rh * 0.04, cw * 0.4, rh * 0.17, s * 0.008), stroke=GUIDE, width=s * 0.0022)
    word = {"+": "Addition", "-": "Subtraction", "mixed": "Addition and Subtraction"}[op]
    full = (f"{word} Worksheet up to {top_n}, Printable Math Practice Page with {rows * cols} Problems for Kindergarten "
            f"and First Grade Kids")
    shorts = [f"{word} Worksheet up to {top_n}", f"{word} Worksheet", "Math Worksheet"]
    desc = f"Printable {word.lower()} worksheet with {rows * cols} vertical problems using numbers up to {top_n} and answer boxes."
    return doc, _info("math_practice", f"{word} Worksheet", full, shorts, desc,
                      ["math", "addition" if op != "-" else "subtraction", "arithmetic", "first grade", "numbers", "practice",
                       "homework", "math facts"], acc, ["math worksheet", word.lower().split(" and ")[0], "worksheet"])


# ------------------------------------------------------------------ maze
def maze(rng, W, H, pal, level=None):
    doc, pen, acc, y, m = _page(rng, W, H, "FIND THE WAY", rng.choice(["HELP THE BEE FIND THE FLOWER", "START AT THE ARROW",
                                                                        "CAN YOU REACH THE END"]))
    s = min(W, H)
    level = level or rng.choice(["easy", "medium", "hard"])
    cols = {"easy": 9, "medium": 14, "hard": 20}[level]
    avail_w, avail_h = W - 2 * m - s * 0.08, H - y - m - s * 0.12
    cell = avail_w / cols
    rows = max(5, int(avail_h / cell))
    ox = (W - cols * cell) / 2
    oy = y + s * 0.07 + (avail_h - rows * cell) / 2
    seen = [[False] * cols for _ in range(rows)]
    walls_r = [[True] * cols for _ in range(rows)]          # wall on the right of cell
    walls_b = [[True] * cols for _ in range(rows)]          # wall below cell
    stack = [(0, 0)]
    seen[0][0] = True
    while stack:
        c, r = stack[-1]
        nb = [(c + dc, r + dr) for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))
              if 0 <= c + dc < cols and 0 <= r + dr < rows and not seen[r + dr][c + dc]]
        if not nb:
            stack.pop()
            continue
        nc, nr = rng.choice(nb)
        if nc > c:
            walls_r[r][c] = False
        elif nc < c:
            walls_r[r][nc] = False
        elif nr > r:
            walls_b[r][c] = False
        else:
            walls_b[nr][c] = False
        seen[nr][nc] = True
        stack.append((nc, nr))
    col = rng.choice([INK, shade(acc, -0.35)])
    lw = cell * (0.12 if level == "easy" else 0.1)
    p = Path()
    # outer walls with an opening top-left and bottom-right
    p.M(ox + cell, oy).L(ox + cols * cell, oy)
    p.M(ox + cols * cell, oy).L(ox + cols * cell, oy + (rows - 1) * cell)
    p.M(ox + (cols - 1) * cell, oy + rows * cell).L(ox, oy + rows * cell)
    p.M(ox, oy + rows * cell).L(ox, oy)
    p.M(ox, oy).L(ox + 0.0001, oy)
    for r in range(rows):
        for c in range(cols):
            x, yy = ox + c * cell, oy + r * cell
            if walls_r[r][c] and c < cols - 1:
                p.M(x + cell, yy).L(x + cell, yy + cell)
            if walls_b[r][c] and r < rows - 1:
                p.M(x, yy + cell).L(x + cell, yy + cell)
    pen(p, stroke=col, width=lw, cap="round")
    a = cell * 0.35
    pen(polygon([(ox + cell * 0.5 - a, oy - a * 2.2), (ox + cell * 0.5 + a, oy - a * 2.2), (ox + cell * 0.5, oy - a * 0.6)]), fill=BRIGHT[2])
    lab = max(a * 0.9, s * 0.022)
    pen.text("START", ox + cell * 0.5 + a * 1.4 + lab * 2.0, oy - a * 1.5, lab, INK, None, 1.8)
    ex, ey = ox + (cols - 0.5) * cell, oy + rows * cell
    pen(star(ex, ey + a * 1.6, a * 1.1, a * 0.48, 5), fill=BRIGHT[1])
    pen.text("END", ex - a * 1.3 - lab, ey + a * 1.6, lab, INK, None, 1.8)
    full = (f"{level.title()} Maze Worksheet for Kids, Printable Labyrinth Puzzle Page with Start and End, "
            f"Fun Activity for Preschool and School Children")
    shorts = [f"{level.title()} Maze Worksheet for Kids", "Maze Puzzle Worksheet", "Kids Maze"]
    desc = f"Printable {level} rectangular maze ({cols} by {rows} cells) with a start arrow and an end star, for kids."
    return doc, _info("maze", "Maze Worksheet", full, shorts, desc,
                      ["maze", "labyrinth", "puzzle", "brain teaser", "logic", "game", "problem solving", level], acc,
                      ["maze", "worksheet", "puzzle"])


# ------------------------------------------------------------------ count and write
def count_and_write(rng, W, H, pal):
    doc, pen, acc, y, m = _page(rng, W, H, "COUNT AND WRITE", "HOW MANY CAN YOU SEE")
    s = min(W, H)
    kinds = rng.sample(THINGS, 6 if H > W else 4)
    cols = 2
    rows = math.ceil(len(kinds) / cols)
    cw = (W - 2 * m) / cols
    rh = (H - m - y - s * 0.02) / rows
    for k, kind in enumerate(kinds):
        x0 = m + cw * (k % cols) + s * 0.01
        y0 = y + rh * (k // cols) + s * 0.01
        bw, bh = cw - s * 0.02, rh - s * 0.02
        col = BRIGHT[k % len(BRIGHT)]
        pen(rounded_rect(x0, y0, bw, bh, s * 0.02), fill=mix(col, "#FFFFFF", 0.9))
        pen(rounded_rect(x0, y0, bw, bh, s * 0.02), stroke=mix(col, "#FFFFFF", 0.4), width=s * 0.003)
        n = rng.randint(2, 10)
        r = min(bw, bh) * 0.085
        placed = []
        for _ in range(400):
            if len(placed) >= n:
                break
            px, py = rng.uniform(x0 + r * 1.5, x0 + bw * 0.68), rng.uniform(y0 + r * 1.6, y0 + bh - r * 1.6)
            if all((px - qx) ** 2 + (py - qy) ** 2 > (r * 2.5) ** 2 for qx, qy in placed):
                placed.append((px, py))
        for px, py in placed:
            _thing(pen, kind, px, py, r, col)
        bx = x0 + bw * 0.78
        pen(rounded_rect(bx, y0 + bh / 2 - bh * 0.18, bw * 0.18, bh * 0.36, s * 0.012), fill="#FFFFFF")
        pen(rounded_rect(bx, y0 + bh / 2 - bh * 0.18, bw * 0.18, bh * 0.36, s * 0.012), stroke=INK, width=s * 0.003)
    full = ("Count and Write Worksheet, Printable Counting Activity Page with Apples, Stars, Hearts and Balloons, "
            "Early Math Practice for Preschool and Kindergarten")
    shorts = ["Count and Write Counting Worksheet", "Counting Worksheet", "Count and Write"]
    desc = f"Printable count-and-write worksheet: count the {', '.join(k + 's' for k in kinds)} in each box and write the number."
    return doc, _info("count_and_write", "Counting Worksheet", full, shorts, desc,
                      ["counting", "count and write", "numbers", "early math", "how many", "math"] + kinds, acc,
                      ["counting", "worksheet", "math"])


# ------------------------------------------------------------------ alphabet posters and flashcards
ABC_WORDS = {"A": ("APPLE", "m:apple"), "B": ("BOOK", "book"), "C": ("CAR", "car"), "D": ("DOOR", "door"), "E": ("EYE", "eye"),
             "F": ("FLOWER", "flower"), "G": ("GIFT", "gift"), "H": ("HEART", "heart"), "I": ("ICE CREAM", "m:icecream"),
             "K": ("KEY", "key"), "L": ("LEAF", "leaf"), "M": ("MOON", "moon"), "N": ("NOTE", "music"), "O": ("ORNAMENT", "m:ornament"),
             "P": ("PIZZA", "pizza"), "R": ("ROCKET", "rocket"), "S": ("SUN", "sun"), "T": ("TREE", "tree"), "U": ("UMBRELLA", "umbrella"),
             "V": ("VAN", "truck"), "W": ("WATERMELON", "m:watermelon")}
FLASH_SETS = [list("ABCDEFGHI"), list("KLMNOP"), list("RSTUVW")]


def abc_chart(rng, W, H, pal):
    """Kids room alphabet poster: 26 colorful letter blocks."""
    bg = rng.choice(["#FFFFFF", "#FFF8EC", "#F2F7FB", "#FDF2F6"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.05
    top = m + s * 0.13
    pen.text("ABC", W / 2, m + s * 0.05, s * 0.07, INK, W * 0.5, 2.4)
    cols = 6 if W >= H else 5
    rows = math.ceil(26 / cols)
    gw, gh = (W - 2 * m) / cols, (H - top - m) / rows
    shape = rng.choice(["rounded", "circle", "blob"])
    pal_ = rng.choice([BRIGHT, ["#E07A5F", "#81B29A", "#F2CC8F", "#3D405B", "#A8DADC", "#E5989B"],
                       ["#F4A261", "#2A9D8F", "#E9C46A", "#264653", "#E76F51", "#8AB17D"]])
    for i in range(26):
        ch = chr(65 + i)
        row, colno = i // cols, i % cols
        left = 26 - row * cols
        shift = (cols - left) / 2 if left < cols else 0          # centre a short last row
        cx, cy = m + gw * (colno + 0.5 + shift), top + gh * (row + 0.5)
        r = min(gw, gh) * 0.43
        col = pal_[i % len(pal_)]
        if shape == "circle":
            pen(circle(cx, cy, r), fill=col)
        elif shape == "rounded":
            pen(rounded_rect(cx - r, cy - r, 2 * r, 2 * r, r * 0.3), fill=col)
        else:
            pts = [(cx + r * (1 + 0.08 * math.sin(k * 1.7 + i)) * math.cos(k * math.pi / 6), cy + r * (1 + 0.08 * math.cos(k * 2.1 + i)) * math.sin(k * math.pi / 6)) for k in range(12)]
            pen(smooth_closed(pts), fill=col)
        pen.text(ch, cx, cy, r * 1.0, "#FFFFFF" if luminance(col) < 0.55 else INK, r * 1.5, 2.0)
    sw = {"circle": "Circle", "rounded": "Rounded Square", "blob": "Organic Blob"}[shape]
    full = (f"Alphabet Poster for Kids Room, Colorful ABC Chart with {sw} Letter Blocks A to Z, Printable Nursery and "
            f"Classroom Wall Art in Vector")
    shorts = ["Colorful Alphabet Poster for Kids Room", "Alphabet Poster", "ABC Poster"]
    desc = f"Colorful A to Z alphabet poster with {sw.lower()} letter blocks, for a nursery, playroom or classroom wall."
    return doc, _info("abc_chart", "Alphabet Poster", full, shorts, desc,
                      ["alphabet", "abc", "alphabet poster", "nursery", "wall art", "classroom decor", "letters", "kids room", "playroom"],
                      pal_[0], ["alphabet poster", "abc", "kids"])


def abc_flashcards(rng, W, H, pal):
    """Picture flashcards: a letter, a picture and the word."""
    from .social import _icon
    letters = rng.choice(FLASH_SETS)
    bg = rng.choice(["#F7F4EF", "#EEF4F8", "#FFF7EC"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    n = len(letters)
    cols = 3 if n == 9 or W <= H else (6 if W > H * 1.6 else 3)
    rows = math.ceil(n / cols)
    m = s * 0.04
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    for i, ch in enumerate(letters):
        word, ic = ABC_WORDS[ch]
        x0, y0 = m + gw * (i % cols) + s * 0.01, m + gh * (i // cols) + s * 0.01
        cw, chh = gw - s * 0.02, gh - s * 0.02
        col = BRIGHT[i % len(BRIGHT)]
        pen(rounded_rect(x0 + s * 0.004, y0 + s * 0.006, cw, chh, s * 0.02), fill=mix(col, "#000000", 0.25))
        pen(rounded_rect(x0, y0, cw, chh, s * 0.02), fill="#FFFFFF")
        pen(rounded_rect(x0, y0, cw, chh * 0.3, s * 0.02), fill=col)
        pen(rect(x0, y0 + chh * 0.2, cw, chh * 0.1), fill=col)
        u = min(cw, chh)
        pen.text(ch, x0 + cw / 2, y0 + chh * 0.15, chh * 0.17, "#FFFFFF", cw * 0.5, 2.1)
        _icon(pen, ic, x0 + cw / 2, y0 + chh * 0.57, u * 0.5, col, u * 0.026)
        pen.text(word, x0 + cw / 2, y0 + chh * 0.88, chh * 0.07, INK, cw * 0.85, 1.8)
    words = [ABC_WORDS[c][0].title() for c in letters]
    full = (f"Alphabet Flashcards {letters[0]} to {letters[-1]}, Printable ABC Picture Cards with {', '.join(words[:3])} and More, "
            f"Preschool Learning Vector Set")
    shorts = [f"Alphabet Flashcards {letters[0]} to {letters[-1]}", "Alphabet Flashcards", "ABC Flashcards"]
    desc = f"Printable alphabet picture flashcards {letters[0]} to {letters[-1]}: {', '.join(f'{c} for {w.lower()}' for c, w in zip(letters, words))}."
    return doc, _info("abc_flashcards", "Alphabet Flashcards", full, shorts, desc,
                      ["flashcards", "alphabet", "abc", "phonics", "picture cards", "letters", "vocabulary"] + [w.lower() for w in words[:5]],
                      BRIGHT[0], ["alphabet flashcards", "flashcards", "abc"])


STYLES = {"letter_tracing": "Letter tracing", "number_tracing": "Number tracing and counting", "shape_tracing": "Shape tracing",
          "math_practice": "Addition and subtraction", "maze": "Mazes", "count_and_write": "Count and write",
          "abc_chart": "Alphabet poster (A to Z)", "abc_flashcards": "Alphabet picture flashcards"}
GENERATORS = {"letter_tracing": letter_tracing, "number_tracing": number_tracing, "shape_tracing": shape_tracing,
              "math_practice": math_practice, "maze": maze, "count_and_write": count_and_write,
              "abc_chart": abc_chart, "abc_flashcards": abc_flashcards}
