"""Seamless heart patterns: polka hearts, line-art outlines with dots, hearts on stripes or gingham, a heart
checkerboard, concentric groovy hearts, tossed doodle hearts with sparkles, interlocking geometric hearts and glossy
candy hearts. Every tile repeats cleanly (motifs that cross a tile edge are copied whole to the other side)."""
import math

from .core import Shape, Path, rect, polygon, circle, ellipse, smooth_open, shade, mix, star
from .hearts2 import heart

LOOKS = [("#FFF1F3", ["#FF5D8F", "#C9184A", "#FFB3C6"]), ("#FFFFFF", ["#E53935", "#F48FB1", "#B71C1C"]),
         ("#FDF6EE", ["#E76F51", "#F4A261", "#2A9D8F"]), ("#1A1423", ["#FF5D8F", "#FFB3C6", "#FFD6E0"]),
         ("#F4F1FA", ["#7209B7", "#F72585", "#4CC9F0"]), ("#FFF8E7", ["#D00000", "#FFBA08", "#3F88C5"]),
         ("#E8F1F2", ["#B5838D", "#E5989B", "#6D6875"]), ("#C9184A", ["#FFFFFF", "#FFB3C6", "#FF8FAB"])]


def heart_patterns(rng, W, H, pal):
    from .patterns import _setup, _place, _repeat, _info
    from .patterns4 import _wrap_groups
    from .core import Doc
    from .params import get as get_params
    T, rx, ry, reps = _setup(rng, W, H)
    bg, cols = rng.choice(LOOKS)
    kind = rng.choice(["polka", "outline", "stripes", "checker", "groovy", "doodle", "geometric", "candy",
                       "mixed", "garland", "pixel", "flowers", "scales", "lace"])
    dens = rng.choice([0.4, 0.55, 0.75, 1.0])                 # big, medium-big, medium, small motifs

    if dens <= 0.55 and not get_params().repeats:           # big motifs: bigger tiles too, so the hearts really are big
        reps = rng.choice([1, 2, 2])
        T = min(W, H) / reps
        rx, ry = int(round(W / T)), int(round(H / T))

    def N(choices, even=False):
        n = max(2, round(rng.choice(choices) * dens))
        return n + (n % 2) if even else n
    doc = Doc(W, H, bg)
    groups, back = [], []
    if kind == "polka":                                       # half-drop hearts in two sizes
        n = N([4, 5, 6])
        st = T / n
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5) * st, (j + 0.5 + (0.5 if i % 2 else 0)) * st
                big = (i + j) % 2 == 0
                groups.append([Shape(heart(x % T, y % T, st * (0.55 if big else 0.32), 60), fill=cols[0] if big else cols[1])])
        what = "Polka Dot Hearts"
    elif kind == "outline":                                   # line-art heart outlines with little dots between
        n = N([4, 5])
        st = T / n
        lw = st * 0.035
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, (j + 0.5) * st
                a = rng.uniform(-0.35, 0.35)
                groups.append([Shape(heart(x % T, y, st * 0.5, 60).rotate(a, x % T, y), stroke=cols[0], width=lw)])
                groups.append([Shape(circle((x + st / 2) % T, (y + st / 2) % T, st * 0.045), fill=cols[1])])
        what = "Line Art Heart Outlines"
    elif kind == "stripes":                                   # hearts on soft stripes or gingham
        n = N([8, 10, 12], even=True)
        gingham = rng.random() < 0.5
        band = T / n
        tint = mix(bg, cols[2], 0.45)
        for i in range(0, n, 2):
            back.append(Shape(rect(i * band, 0, band, T), fill=tint))
            if gingham:
                back.append(Shape(rect(0, i * band, T, band), fill=tint))
                for j in range(0, n, 2):
                    back.append(Shape(rect(i * band, j * band, band, band), fill=mix(bg, cols[2], 0.75)))
        m = n // 2
        st = T / m
        for j in range(m):
            for i in range(m):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, (j + 0.5) * st
                groups.append([Shape(heart(x % T, y, st * 0.42, 60), fill=cols[0])])
        what = "Hearts on Gingham" if gingham else "Hearts on Stripes"
    elif kind == "checker":                                   # a checkerboard with a heart on every other square
        n = N([4, 6, 8], even=True)
        st = T / n
        for j in range(n):
            for i in range(n):
                if (i + j) % 2:
                    back.append(Shape(rect(i * st, j * st, st, st), fill=cols[2]))
                else:
                    groups.append([Shape(heart((i + 0.5) * st, (j + 0.5) * st, st * 0.6, 60), fill=cols[0])])
        what = "Heart Checkerboard"
    elif kind == "groovy":                                    # concentric retro hearts
        n = N([2, 3])
        st = T / n
        rings = rng.choice([3, 4])
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, (j + 0.5) * st
                g = []
                for k in range(rings):
                    g.append(Shape(heart(x % T, y, st * (0.85 - 0.18 * k), 80), fill=cols[k % len(cols)] if k % 2 == 0 else mix(cols[1], bg, 0.3)))
                groups.append(g)
        what = "Groovy Retro Hearts"
    elif kind == "doodle":                                    # tossed hand-drawn hearts, sparkles and dots
        sz = T * rng.uniform(0.07, 0.1) / dens
        for (x, y, k, a, filler) in _place(rng, T, sz * 1.9, 200, "tossed"):
            a = rng.uniform(-0.5, 0.5)
            r = rng.random()
            col = rng.choice(cols)
            if r < 0.45:
                groups.append([Shape(heart(x, y, sz, 50).rotate(a, x, y), fill=col)])
            elif r < 0.7:
                groups.append([Shape(heart(x, y, sz * 0.9, 50).rotate(a, x, y), stroke=col, width=sz * 0.08)])
            elif r < 0.85:
                groups.append([Shape(star(x, y, sz * 0.35, sz * 0.1, 4), fill=col)])
            else:
                groups.append([Shape(circle(x, y, sz * 0.12), fill=col)])
        what = "Doodle Hearts and Sparkles"
    elif kind == "geometric":                                 # the classic construction: a diamond and two circles, in a checker of colours
        n = N([4, 5, 6])
        st = T / n
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5) * st, (j + 0.55) * st
                k = st * 0.32
                col = cols[(i + j) % 2]
                g = [Shape(polygon([(x, y - k), (x + k, y), (x, y + k), (x - k, y)]), fill=col)]
                for sx in (-1, 1):
                    g.append(Shape(circle(x + sx * k / 2, y - k / 2, k / math.sqrt(2)), fill=col))
                groups.append(g)
        what = "Geometric Hearts"
    elif kind == "mixed":                                     # big, medium and small hearts together
        placed = []
        for size_f, tries in ((0.22, 60), (0.12, 200), (0.06, 500)):
            for _ in range(tries):
                x, y = rng.uniform(0, T), rng.uniform(0, T)
                r = T * size_f * rng.uniform(0.85, 1.15) * (0.6 + 0.4 * dens)
                ok = True
                for px, py, pr in placed:
                    dx = min(abs(x - px), T - abs(x - px))
                    dy = min(abs(y - py), T - abs(y - py))
                    if math.hypot(dx, dy) < (r + pr) * 0.62:
                        ok = False
                        break
                if ok:
                    placed.append((x, y, r))
                    groups.append([Shape(heart(x, y, r, 60).rotate(rng.uniform(-0.4, 0.4), x, y), fill=rng.choice(cols))])
        what = "Hearts in Mixed Sizes"
    elif kind == "garland":                                   # rows of hearts hanging on a wavy string
        n = N([3, 4, 5])
        st = T / n
        lw = st * 0.02
        for j in range(n):
            y0 = (j + 0.35) * st
            pts = [(T * q / 32, y0 + math.sin(math.tau * q / 32 * 2) * st * 0.08) for q in range(33)]
            back.append(Shape(smooth_open(pts), stroke=mix(cols[1], bg, 0.3), width=lw))
            m = 2 * N([3, 4])
            for i in range(m):
                x = T * (i + 0.5) / m
                y = y0 + math.sin(math.tau * x / T * 2) * st * 0.08
                groups.append([Shape(heart(x, y + st * 0.22, st * 0.34, 50), fill=cols[i % 2 * 2 if len(cols) > 2 else 0]),
                               Shape(polygon([(x, y), (x, y + st * 0.08)], closed=False), stroke=mix(cols[1], bg, 0.3), width=lw)])
        what = "Heart Garland"
    elif kind == "pixel":                                     # 8-bit pixel hearts
        n = N([4, 5, 6])
        st = T / n
        grid = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, (j + 0.5) * st
                px = st * 0.09
                col = cols[(i + j) % 2]
                g = []
                for r_, row in enumerate(grid):
                    for c_, ch in enumerate(row):
                        if ch == "1":
                            g.append(Shape(rect(x % T + (c_ - 3.5) * px, y + (r_ - 3) * px, px * 1.02, px * 1.02), fill=col))
                g.append(Shape(rect(x % T - 2.5 * px, y - 2 * px, px, px), fill=mix(col, "#FFFFFF", 0.6)))
                groups.append(g)
        what = "Pixel Art Hearts"
    elif kind == "flowers":                                   # four-heart clovers and five-heart flowers
        n = N([3, 4, 5])
        st = T / n
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, (j + 0.5) * st
                petals = 4 if (i + j) % 2 else 5
                col = cols[(i + j) % 2]
                g = []
                for k in range(petals):
                    a = math.tau * k / petals
                    off, hs = (0.15, 0.3) if petals == 4 else (0.21, 0.25)
                    hx, hy = x % T + math.sin(a) * st * off, y - math.cos(a) * st * off
                    g.append(Shape(heart(hx, hy, st * hs, 50).rotate(a, hx, hy), fill=col))
                g.append(Shape(circle(x % T, y, st * 0.05), fill=cols[2]))
                groups.append(g)
        what = "Heart Flowers and Clovers"
    elif kind == "scales":                                    # overlapping hearts like fish scales
        n = N([4, 5, 6, 8])
        st = T / n
        for j in range(2 * n):
            for i in range(n):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, j * st * 0.5
                groups.append([Shape(heart(x % T, y % T, st * 0.98, 60), fill=cols[(j // 2 + i) % 2] if j % 2 else cols[2]),
                               Shape(heart(x % T, y % T, st * 0.7, 60), fill=mix(cols[(j // 2 + i) % 2] if j % 2 else cols[2], bg, 0.35))])
        what = "Heart Scales"
    elif kind == "lace":                                      # hearts with a dotted lace border and a scalloped edge
        n = N([3, 4, 5])
        st = T / n
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, (j + 0.5) * st
                hp = heart(x % T, y, st * 0.58, 60)
                g = [Shape(hp, fill=cols[0])]
                ring = [(c[1], c[2]) for c in heart(x % T, y, st * 0.72, 36).cmds if len(c) >= 3]
                for (rx_, ry_) in ring:
                    g.append(Shape(circle(rx_, ry_, st * 0.022), fill=cols[1]))
                g.append(Shape(heart(x % T, y, st * 0.42, 60), stroke=mix(cols[0], "#FFFFFF", 0.6), width=st * 0.012))
                groups.append(g)
        what = "Lace Hearts"
    else:                                                     # glossy candy hearts with a shine
        n = N([4, 5])
        st = T / n
        for j in range(n):
            for i in range(n):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * st, (j + 0.5) * st
                c = cols[(i + j) % len(cols)]
                a = rng.uniform(-0.4, 0.4)
                g = [Shape(heart(x % T, y + st * 0.03, st * 0.52, 60).rotate(a, x % T, y), fill=shade(c, -0.25)),
                     Shape(heart(x % T, y, st * 0.5, 60).rotate(a, x % T, y), fill=c),
                     Shape(ellipse(x % T - st * 0.1, y - st * 0.08, st * 0.06, st * 0.03, -0.6 + a), fill=mix(c, "#FFFFFF", 0.65))]
                groups.append(g)
        what = "Glossy Candy Hearts"
    if back:
        _repeat(doc, "Background", back, T, rx, ry)
    _repeat(doc, "Hearts", _wrap_groups(groups, T), T, rx, ry)
    return doc, _info("heart_patterns", what, ["hearts", what.lower()],
                      ["hearts", "love", "valentine", "romantic", "seamless", "pattern", "wrapping paper", "fabric", "cute", "valentines day"],
                      cols[:3], bg, reps)


STYLES = {"heart_patterns": "Heart patterns (polka, outline, gingham, checker, groovy, candy...)"}
GENERATORS = {"heart_patterns": heart_patterns}
