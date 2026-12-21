"""Isometric CMYK print: an isometric structure printed with dithered ink plates.
Each face direction gets its own mix of cyan, magenta, yellow (and black) ink; the ink thins across the structure as a
dithered gradient; each plate is laid a few pixels out of register, so the inks mix and fringe at the edges."""
import math

import numpy as np

from .core import Doc, Shape, circle
from .refs7 import _info
from .retro3d import BAYER, _blend, _emit, seal
from .opart import _boxes

C30 = math.cos(math.pi / 6)
INKSETS = {
    "CMYK": (["#00AEEF", "#EC008C", "#FFE600", "#231F20"], "multiply", ["#FFFFFF", "#FBF8F2", "#F5F0E6"]),
    "Risograph": (["#0078BF", "#FF48B0", "#FFE800", "#00A95C"], "multiply", ["#F5EFE3", "#F7F3EC"]),
    "RGB": (["#FF3355", "#2EE87A", "#3D6BFF", "#FFFFFF"], "screen", ["#07070A", "#0B0B1A"]),
}


def _faces(rng):
    mode, boxes = _boxes(rng, rng.choice(["beams", "frames", "stairs", "stack", "pillars", "arches", "cross", "ziggurat", "field"]))
    cells = {}
    for bi, (x0, y0, z0, sx, sy, sz) in enumerate(boxes):
        for i in range(int(x0), int(x0 + sx)):
            for j in range(int(y0), int(y0 + sy)):
                for k in range(int(z0), int(z0 + sz)):
                    cells.setdefault((i, j, k), bi)
    return mode, cells


def iso_cmyk(rng, W, H, pal=None):
    from PIL import Image, ImageDraw
    name = rng.choice(["CMYK", "CMYK", "Risograph", "RGB"])
    inks, mode, papers = INKSETS[name]
    paper = rng.choice(papers)
    kind, cells = _faces(rng)

    def iso(x, y, z):
        return ((x - y) * C30, (x + y) * 0.5 - z)
    pts = [iso(i + a, j + b, k + c) for (i, j, k) in cells for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    dots = rng.random() < 0.25                               # round halftone dots (a coarser grid keeps the file light)
    cols_n = rng.choice([120, 140, 160]) if dots else rng.choice([180, 220, 260, 300])
    px = W / cols_n
    rows_n = int(math.ceil(H / px))
    zoom = 1.6 if kind == "field" else rng.choice([0.8, 0.8, 1.15])
    fit = zoom * min(cols_n / (maxx - minx), rows_n / (maxy - miny))
    ox, oy = cols_n / 2 - (minx + maxx) / 2 * fit, rows_n / 2 - (miny + maxy) / 2 * fit

    def scr(x, y, z):
        a, b = iso(x, y, z)
        return (ox + a * fit, oy + b * fit)
    img = Image.new("L", (cols_n, rows_n), 0)                 # 0 paper, 1 top, 2 right (x) side, 3 left (y) side
    d = ImageDraw.Draw(img)
    for (i, j, k) in sorted(cells, key=lambda c: (c[0] + c[1] + c[2], c[2])):
        if (i, j, k + 1) not in cells:
            d.polygon([scr(i, j, k + 1), scr(i + 1, j, k + 1), scr(i + 1, j + 1, k + 1), scr(i, j + 1, k + 1)], fill=1)
        if (i + 1, j, k) not in cells:
            d.polygon([scr(i + 1, j, k), scr(i + 1, j + 1, k), scr(i + 1, j + 1, k + 1), scr(i + 1, j, k + 1)], fill=2)
        if (i, j + 1, k) not in cells:
            d.polygon([scr(i, j + 1, k), scr(i + 1, j + 1, k), scr(i + 1, j + 1, k + 1), scr(i, j + 1, k + 1)], fill=3)
    face = np.array(img)
    n_ink = 4 if rng.random() < 0.4 else 3
    # ink density per face direction (rows: paper, top, right, left; columns: inks)
    base = np.array([[0, 0, 0, 0],
                     [rng.uniform(0, .25), rng.uniform(0, .2), rng.uniform(.5, .9), 0],
                     [rng.uniform(.6, .95), rng.uniform(.1, .4), rng.uniform(0, .2), rng.uniform(0, .15)],
                     [rng.uniform(.1, .35), rng.uniform(.6, .95), rng.uniform(0, .3), rng.uniform(.1, .35)]])
    perm = rng.sample(range(3), 3)                           # which ink plays which role
    base[:, :3] = base[:, perm]
    for f in (1, 2, 3):                                      # every face keeps one strong ink, so the shape always reads
        k = int(np.argmax(base[f, :3]))
        base[f, k] = max(base[f, k], 0.8)
    noise = rng.random() < 0.4
    if rng.random() < 0.35 and not noise:                    # a faint halftone wash on the paper (ordered dither only)
        base[0, rng.randrange(3)] = rng.uniform(0.06, 0.14)
    yy, xx = np.mgrid[0:rows_n, 0:cols_n]
    g_ang = rng.uniform(0, 2 * math.pi)
    grad = ((xx / cols_n - 0.5) * math.cos(g_ang) + (yy / rows_n - 0.5) * math.sin(g_ang)) * 1.4 + 0.5
    grad = np.clip(grad, 0, 1)
    lo = rng.uniform(0.55, 0.75) if noise else rng.uniform(0.3, 0.5)
    nrs = np.random.default_rng(rng.randrange(1 << 30))
    idx = np.zeros((rows_n, cols_n), int)
    shift = rng.choice([0, 1, 2, 2, 3])
    for p in range(n_ink):
        dens = base[face, p] * (lo + (1 - lo) * (grad if p % 2 == 0 else 1 - grad))
        if noise:
            th = nrs.random((rows_n, cols_n))
        else:
            oy_, ox_ = (p * 3) % 8, (p * 5) % 8
            th = np.tile(BAYER, (rows_n // 8 + 2, cols_n // 8 + 2))[oy_:oy_ + rows_n, ox_:ox_ + cols_n]
        plate = dens > th
        if shift and p:                                      # out of register
            a = p * math.pi * 2 / 3
            plate = np.roll(plate, (int(round(math.sin(a) * shift)), int(round(math.cos(a) * shift))), axis=(0, 1))
        idx |= plate.astype(int) << p
    colours = [_blend(paper, inks[:n_ink], c, mode) for c in range(1 << n_ink)]
    doc = Doc(W, H, paper)
    doc.layer("Ink")
    if dots:
        for y, x in zip(*np.nonzero(idx)):
            doc.add("Ink", Shape(circle((x + 0.5) * px, (y + 0.5) * px, px * 0.5), fill=colours[idx[y, x]]))
    else:
        _emit(doc, "Ink", idx, px, colours, skip=0)
    seal(doc, W, H)
    what = {"beams": "Turning Beam", "frames": "Frames", "stairs": "Staircase", "stack": "Stacked Blocks", "pillars": "Pillars",
            "arches": "Arches", "cross": "Cross", "ziggurat": "Stepped Tower", "field": "Block City"}.get(kind, "Structure")
    title = (f"Isometric {what} in Dithered {name} Print, Retro 3D Geometric Shape with Overlapping Ink Plates Out of Register, "
             f"{'Halftone Dot' if dots else 'Pixel'} Dither Gradients, Abstract Background")
    return doc, _info("iso_cmyk", f"Isometric {name} Dither Print", title,
                      [f"Isometric {name} Dither Print", "Retro 3D CMYK Isometric", "Dithered Isometric Print"],
                      f"An isometric {what.lower()} printed in dithered {name} ink plates, slightly out of register.",
                      ["isometric", "3d", "cmyk", "dither", "dithered", "pixel", "print", "risograph", "overprint", "misregistration",
                       "retro", "geometric", "abstract", "lo-fi", "halftone", "gradient"], inks[:3], paper, element=False,
                      extra={"themed": True, "noun": ""})


STYLES = {"iso_cmyk": "Isometric CMYK dither print"}
GENERATORS = {k: globals()[k] for k in STYLES}
