"""Mosaic world maps: the continents built from a grid of small marks, each look different from the dotted and hex maps:
pixel squares, low-poly triangles, plus signs, halftone dots that swell toward a hot spot, tiny hearts, topographic
rings round the coasts, a city-lights night map and diagonal dashes. Colour runs as a gradient across the map."""
import math
from collections import deque

from .core import Doc, Shape, rect, polygon, circle, mix, shade, luminance, star
from .worldmask import land

GRADS = [["#00C9A7", "#3FA7D6", "#6A4C93"], ["#F94144", "#F9C74F", "#43AA8B"], ["#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF"],
         ["#0F4C5C", "#5F0F40", "#E36414"], ["#2EC4B6", "#CBF3F0", "#FF9F1C"], ["#7400B8", "#5390D9", "#56CFE1", "#80FFDB"]]


def _grad(cols, t):
    t = max(0.0, min(1.0, t)) * (len(cols) - 1)
    i = min(len(cols) - 2, int(t))
    return mix(cols[i], cols[i + 1], t - i)


def mosaic_map(rng, W, H, pal):
    from .maps import _frame, _info, LAT_TOP, LAT_BOT
    from .hearts2 import heart
    kind = rng.choice(["squares", "triangles", "plus", "halftone", "hearts", "contour", "night", "dashes"])
    dark = kind == "night" or rng.random() < 0.35
    bg = rng.choice(["#0B1320", "#111827", "#14141C", "#0F1F2E"]) if dark else rng.choice(["#FFFFFF", "#F6F7FB", "#FBF8F2", "#EEF4F7"])
    cols = list(rng.choice(GRADS))
    doc = Doc(W, H, bg)
    x0, y0, w, h = _frame(W, H)
    n = rng.choice([90, 120, 150]) if kind not in ("hearts", "plus", "triangles", "contour") else rng.choice([45, 55, 70] if kind == "triangles" else [70, 90, 110])
    step = w / n
    ny = int(h / step)

    def ll(i, j):
        x, y = x0 + (i + 0.5) * step, y0 + (j + 0.5) * step
        return x, y, (x - x0) / w * 360 - 180, LAT_TOP - (y - y0) / h * (LAT_TOP - LAT_BOT)
    grid = [[land(*ll(i, j)[2:]) for i in range(n)] for j in range(ny)]
    cells = [(i, j) for j in range(ny) for i in range(n) if grid[j][i]]
    if kind == "squares":
        for i, j in cells:
            x, y = ll(i, j)[:2]
            doc.add("Map", Shape(rect(x - step * 0.42, y - step * 0.42, step * 0.84, step * 0.84), fill=_grad(cols, i / n)))
        what = "Pixel World Map"
    elif kind == "triangles":                                 # each cell split into two triangles, shaded a little at random
        for i, j in cells:
            x, y = x0 + i * step, y0 + j * step
            base = _grad(cols, (i + j * 0.5) / (n + ny * 0.5))
            flip = (i + j) % 2
            tris = ([(x, y), (x + step, y), (x, y + step)], [(x + step, y), (x + step, y + step), (x, y + step)]) if flip else \
                   ([(x, y), (x + step, y), (x + step, y + step)], [(x, y), (x + step, y + step), (x, y + step)])
            for k, t in enumerate(tris):
                doc.add("Map", Shape(polygon(t), fill=shade(base, rng.uniform(-0.12, 0.1) + (0.05 if k else -0.03))))
        what = "Low Poly World Map"
    elif kind == "plus":
        for i, j in cells:
            x, y = ll(i, j)[:2]
            a, b = step * 0.36, step * 0.11
            doc.add("Map", Shape(polygon([(x - b, y - a), (x + b, y - a), (x + b, y - b), (x + a, y - b), (x + a, y + b), (x + b, y + b), (x + b, y + a),
                                          (x - b, y + a), (x - b, y + b), (x - a, y + b), (x - a, y - b), (x - b, y - b)]), fill=_grad(cols, i / n)))
        what = "World Map of Plus Signs"
    elif kind == "halftone":                                  # dots swell toward a few hot spots, like a data heat map
        hots = [rng.choice(cells) for _ in range(rng.randint(2, 4))]
        for i, j in cells:
            x, y = ll(i, j)[:2]
            d = min(math.hypot(i - a, j - b) for a, b in hots) / n
            f = max(0.4, 1 - d * 3.0)
            doc.add("Map", Shape(circle(x, y, step * 0.48 * f), fill=_grad(cols, f)))
        what = "Halftone World Map with Hot Spots"
    elif kind == "hearts":
        for i, j in cells:
            x, y = ll(i, j)[:2]
            doc.add("Map", Shape(heart(x, y, step * 0.82, 24), fill=_grad(cols, i / n)))
        what = "World Map Made of Hearts"
    elif kind == "contour":                                   # solid land, then rings of dots stepping out into the sea
        dist = [[0 if grid[j][i] else -1 for i in range(n)] for j in range(ny)]
        q = deque(cells)
        while q:
            i, j = q.popleft()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = i + di, j + dj
                if 0 <= a < n and 0 <= b < ny and dist[b][a] < 0:
                    dist[b][a] = dist[j][i] + 1
                    q.append((a, b))
        band = 2
        rings = 5
        for j in range(ny):
            for i in range(n):
                d = dist[j][i]
                x, y = ll(i, j)[:2]
                if d == 0:
                    doc.add("Map", Shape(rect(x - step * 0.52, y - step * 0.52, step * 1.04, step * 1.04), fill=cols[0]))
                elif 0 < d <= band * rings and d % band == 0:
                    k = d // band
                    doc.add("Rings", Shape(circle(x, y, step * 0.3), fill=mix(cols[1], bg, 0.05 + 0.15 * k)))
        what = "World Map with Topographic Coast Rings"
    elif kind == "night":                                     # dark land with clusters of city lights
        for i, j in cells:
            x, y = ll(i, j)[:2]
            doc.add("Map", Shape(rect(x - step * 0.5, y - step * 0.5, step * 1.02, step * 1.02), fill=mix(bg, "#3A4A63", 0.55)))
        warm = rng.choice(["#FFD27A", "#FFE9A8", "#7FDBFF"])
        hubs = [rng.choice(cells) for _ in range(40)]
        for _ in range(1400):
            a, b = rng.choice(hubs)
            i, j = int(a + rng.gauss(0, 2.2)), int(b + rng.gauss(0, 1.6))
            if 0 <= i < n and 0 <= j < ny and grid[j][i]:
                x, y = ll(i, j)[:2]
                x += rng.uniform(-0.4, 0.4) * step
                y += rng.uniform(-0.4, 0.4) * step
                r = step * rng.uniform(0.08, 0.3)
                doc.add("Lights", Shape(circle(x, y, r * 2.2), fill=mix(bg, warm, 0.25)))
                doc.add("Lights", Shape(circle(x, y, r), fill=warm))
        what = "World Map at Night with City Lights"
    else:                                                     # short diagonal dashes
        for i, j in cells:
            x, y = ll(i, j)[:2]
            a = step * 0.38
            doc.add("Map", Shape(polygon([(x - a, y + a), (x + a, y - a)], closed=False), stroke=_grad(cols, i / n), width=step * 0.22, cap="round"))
        what = "World Map of Diagonal Dashes"
    return doc, _info("mosaic_map", what, ["world map", what.lower()],
                      ["travel", "business", "international", "geography", "infographic", "modern", "abstract", "globalization"], cols[:3], bg)


STYLES = {"mosaic_map": "Mosaic world map (pixels, low poly, plus, halftone, hearts, coast rings, night lights)"}
GENERATORS = {"mosaic_map": mosaic_map}
