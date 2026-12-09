"""Printable PDF packs: multi-page worksheet packs (alphabet A to Z, numbers and counting, math practice, mazes from easy
to hard, a preschool mix) and mandala coloring books, as one print-ready PDF on Letter or A4 paper, with an optional
cover and 'this book belongs to' page, plus a preview image of the pages for shop listings."""
import datetime
import math
import os
import random
import re

from .core import Doc, Path, rect, rounded_rect, circle, star
from .brand import Pen
from . import worksheets as WS, geometric, palettes
from .export import to_pdf_pages, render

PAPER = {"letter": ("Letter 8.5 x 11 in", (612, 792), (3400, 4400)), "a4": ("A4", (595.3, 841.9), (3307, 4677))}
PACKS = {
    "alphabet": ("Alphabet tracing A to Z", "letter tracing pages for every letter"),
    "numbers": ("Numbers and counting", "number tracing 1 to 10, count and write, shapes"),
    "math": ("Math practice", "addition and subtraction pages"),
    "mazes": ("Mazes, easy to hard", "mazes that get harder page by page"),
    "preschool": ("Preschool mix", "letters, numbers, shapes, counting and mazes"),
    "coloring": ("Mandala coloring book", "black and white mandala pages"),
}


def _cover(W, H, title, sub, rng, line_art=False):
    doc = Doc(W, H, "#FFFFFF")
    pen = Pen(doc)
    s = min(W, H)
    if line_art:
        geometric._mandala(pen, W / 2, H * 0.45, s * 0.36, True, s * 0.003, ["#FFFFFF"], rng)
        pen(rounded_rect(W * 0.1, H * 0.78, W * 0.8, H * 0.13, s * 0.03), fill="#FFFFFF")
        pen(rounded_rect(W * 0.1, H * 0.78, W * 0.8, H * 0.13, s * 0.03), stroke="#111111", width=s * 0.004)
        pen.text(title, W / 2, H * 0.825, s * 0.06, "#111111", W * 0.74, 1.8)
        pen.text(sub, W / 2, H * 0.875, s * 0.025, "#444444", W * 0.7, 1.3)
        return doc
    acc = WS.PACK.get("acc") or WS.BRIGHT[0]
    band = s * 0.09
    for k in range(70):                                   # confetti in a band around the edge
        side = k % 4
        t = rng.uniform(0.03, 0.97)
        d = rng.uniform(s * 0.025, band)
        x, y = [(t * W, d), (W - d, t * H), (t * W, H - d), (d, t * H)][side]
        pen(star(x, y, s * 0.018, s * 0.008, 5) if k % 3 == 0 else circle(x, y, s * rng.uniform(0.007, 0.012)),
            fill=WS.BRIGHT[k % len(WS.BRIGHT)])
    pen(rounded_rect(W * 0.12, H * 0.3, W * 0.76, H * 0.3, s * 0.05), fill=acc)
    words = title.split()
    half = (len(words) + 1) // 2
    pen.text(" ".join(words[:half]), W / 2, H * 0.4, s * 0.08, "#FFFFFF", W * 0.68, 2.2)
    pen.text(" ".join(words[half:]), W / 2, H * 0.5, s * 0.08, "#FFFFFF", W * 0.68, 2.2)
    pen.text(sub, W / 2, H * 0.68, s * 0.03, WS.INK, W * 0.7, 1.6)
    pen.text("NAME", W * 0.3, H * 0.8, s * 0.03, WS.INK, None, 1.6)
    pen(Path().M(W * 0.38, H * 0.81).L(W * 0.78, H * 0.81), stroke=WS.GUIDE, width=s * 0.003)
    return doc


def _belongs(W, H, line_art):
    doc = Doc(W, H, "#FFFFFF")
    pen = Pen(doc)
    s = min(W, H)
    pen(rounded_rect(W * 0.12, H * 0.32, W * 0.76, H * 0.3, s * 0.04), stroke="#111111" if line_art else WS.INK, width=s * 0.004)
    pen.text("THIS BOOK", W / 2, H * 0.4, s * 0.06, "#111111", W * 0.6, 1.8)
    pen.text("BELONGS TO", W / 2, H * 0.47, s * 0.06, "#111111", W * 0.6, 1.8)
    pen(Path().M(W * 0.22, H * 0.56).L(W * 0.78, H * 0.56), stroke="#111111", width=s * 0.003)
    return doc


def build(kind, pages=12, paper="letter", cover=True, belongs=True, blank_backs=False, seed=None, out_root=".", progress=None):
    """Make one pack. Returns (pdf path, preview png path, number of pages)."""
    rng = random.Random(seed if seed is not None else random.randrange(10 ** 9))
    label, (pw, ph), (W, H) = PAPER[paper]
    pal = palettes.choose(rng, "random")
    docs = []
    WS.PACK.clear()
    WS.PACK.update({"style": rng.choice(["band", "frame", "dots"]), "acc": rng.choice(WS.BRIGHT)})
    try:
        if kind == "alphabet":
            title, sub = "ALPHABET TRACING", "LETTERS A TO Z"
            letters = [chr(65 + i) for i in range(26)]
            for i in range(0, 26, 4):
                docs.append(WS.letter_tracing(rng, W, H, pal, letters[i:i + 4])[0])
        elif kind == "numbers":
            title, sub = "NUMBERS AND COUNTING", "TRACE, COUNT AND WRITE"
            for nums in ([1, 2, 3, 4, 5], [6, 7, 8, 9, 10]):
                docs.append(WS.number_tracing(rng, W, H, pal, nums)[0])
            for _ in range(max(1, pages - 4)):
                docs.append(rng.choice([WS.count_and_write, WS.shape_tracing])(rng, W, H, pal)[0])
            docs.append(WS.shape_tracing(rng, W, H, pal)[0])
        elif kind == "math":
            title, sub = "MATH PRACTICE", "ADDITION AND SUBTRACTION"
            plan = ["+"] * (pages // 3) + ["-"] * (pages // 3)
            plan += ["mixed"] * (pages - len(plan))
            for i, op in enumerate(plan):
                docs.append(WS.math_practice(rng, W, H, pal, op, 10 if i < pages // 2 else 20)[0])
        elif kind == "mazes":
            title, sub = "MAZE PUZZLES", "FROM EASY TO HARD"
            for i in range(pages):
                lvl = "easy" if i < pages / 3 else "medium" if i < 2 * pages / 3 else "hard"
                docs.append(WS.maze(rng, W, H, pal, lvl)[0])
        elif kind == "preschool":
            title, sub = "PRESCHOOL ACTIVITIES", "LETTERS, NUMBERS, SHAPES AND MAZES"
            makers = [lambda: WS.letter_tracing(rng, W, H, pal)[0], lambda: WS.number_tracing(rng, W, H, pal)[0],
                      lambda: WS.shape_tracing(rng, W, H, pal)[0], lambda: WS.count_and_write(rng, W, H, pal)[0],
                      lambda: WS.maze(rng, W, H, pal, "easy")[0], lambda: WS.math_practice(rng, W, H, pal, "+", 10)[0]]
            for i in range(pages):
                docs.append(makers[i % len(makers)]())
        else:                                             # coloring book
            title, sub = "MANDALA COLORING BOOK", f"{pages} DETAILED DESIGNS TO COLOR"
            for i in range(pages):
                docs.append(geometric.mandala(rng, W, H, pal, line_art=True)[0])
                if progress:
                    progress(i + 1, pages)
        line_art = kind == "coloring"
        front = []
        if cover:
            front.append(_cover(W, H, title, sub, rng, line_art))
        if belongs:
            front.append(_belongs(W, H, line_art))
        docs = front + docs
    finally:
        WS.PACK.clear()
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = os.path.join(out_root, "packs")
    os.makedirs(folder, exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    pdf_path = os.path.join(folder, f"{name}_{paper}_{stamp}.pdf")
    with open(pdf_path, "wb") as f:
        f.write(to_pdf_pages(docs, (pw, ph), margin=36 if kind != "coloring" else 27, title=title.title(),
                             blank_backs=blank_backs and kind == "coloring"))
    # preview image of up to 9 pages for a listing
    from PIL import Image
    n = min(9, len(docs))
    cols = 3 if n > 4 else 2
    rows = math.ceil(n / cols)
    tw = 600
    th = int(tw * H / W)
    sheet = Image.new("RGB", (cols * (tw + 30) + 30, rows * (th + 30) + 30), "#E9ECEF")
    for i in range(n):
        im = render(docs[i], tw, supersample=2).convert("RGB")
        sheet.paste(im, (30 + (i % cols) * (tw + 30), 30 + (i // cols) * (th + 30)))
    png_path = pdf_path[:-4] + "_preview.png"
    sheet.save(png_path)
    total = len(docs) * (2 if blank_backs and kind == "coloring" else 1)
    return pdf_path, png_path, total
