"""Retro and love: 70s groovy backgrounds (warped checkerboard, daisies, wavy stripes) and doodle hearts."""
import math

from .core import Doc, Shape, polygon, rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, smooth_area
from .params import S, cells, count, blocked, get
from .layout import points
from .lettering import text

STYLES = {
    "groovy": "70s groovy",
    "hearts": "Doodle hearts",
    "loveletters": "Love lettering",
}

GROOVY = [["#F3E3C3", "#E07A5F", "#F2CC8F", "#81B29A", "#3D405B"], ["#FDF0D5", "#C1121F", "#F4A259", "#669BBC", "#003049"],
          ["#FAEDCD", "#D4A373", "#E76F51", "#2A9D8F", "#264653"], ["#FFF1E6", "#FF8FAB", "#FFB703", "#8ECAE6", "#6D597A"],
          ["#F7EDE2", "#F28482", "#F6BD60", "#84A59D", "#2F3E46"], ["#FEF6E4", "#F582AE", "#8BD3DD", "#F3D2C1", "#001858"],
          ["#F4F1DE", "#E07A5F", "#3D405B", "#F2CC8F", "#81B29A"], ["#FFF8E7", "#FF6B35", "#F7C59F", "#004E89", "#1A659E"],
          ["#F2EFE9", "#BC4749", "#F2E8CF", "#A7C957", "#386641"], ["#FDF6EC", "#9B5DE5", "#F15BB5", "#FEE440", "#00BBF9"]]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags, "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 8,
            "ss_categories": ["Backgrounds/Textures", "Vintage" if style == "groovy" else "Holidays"]}


def _daisy(doc, x, y, r, petal, center, n=10):
    from .eco import leaf
    for k in range(n):
        a = k * math.tau / n
        doc.add("Daisies", Shape(leaf(x, y, r, a, 0.38), fill=petal))
    doc.add("Daisies", Shape(circle(x, y, r * 0.32), fill=center))


def groovy(rng, W, H, pal):
    cols = rng.choice(GROOVY)
    bg = cols[0]
    doc = Doc(W, H, bg)
    mode = rng.choice(["checker", "waves", "rainbow"])
    if mode == "checker":
        n = cells(10, 4, 40)
        sz = max(W, H) / n
        cx, cy = W / 2, H / 2
        def warp(x, y):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy) / max(W, H)
            t = 0.35 * math.sin(d * 6)
            return cx + dx * math.cos(t) - dy * math.sin(t), cy + dx * math.sin(t) + dy * math.cos(t)
        for j in range(-2, n + 2):
            for i in range(-2, n + 2):
                if (i + j) % 2:
                    continue
                x0, y0 = i * sz + (W - n * sz) / 2, j * sz + (H - n * sz) / 2
                edge = []
                for (ax, ay), (bx, by) in (((x0, y0), (x0 + sz, y0)), ((x0 + sz, y0), (x0 + sz, y0 + sz)), ((x0 + sz, y0 + sz), (x0, y0 + sz)), ((x0, y0 + sz), (x0, y0))):
                    for t in range(4):
                        edge.append(warp(ax + (bx - ax) * t / 4, ay + (by - ay) * t / 4))
                doc.add("Checker", Shape(polygon(edge), fill=mix(cols[1], bg, 0.15)))
    elif mode == "waves":
        k = cells(9, 4, 30)
        for i in range(k):
            y0 = H * (i - 0.5) / (k - 1)
            amp, f, ph = H * 0.06, rng.uniform(1, 2), rng.uniform(0, 6)
            top = [(x, y0 + amp * math.sin(x / W * math.tau * f + ph)) for x in [W * t / 30 for t in range(31)]]
            bot = [(x, y + H / (k - 1) * 0.55) for x, y in top]
            doc.add("Waves", Shape(smooth_area(top, (), bot[::-1]), fill=cols[1 + i % 4]))
    else:
        cx, cy = W * rng.choice([0.0, 1.0]), H * 1.05
        R = max(W, H) * 0.95
        for i, c in enumerate(cols[1:] * 2):
            r = R * (1 - i * 0.11)
            if r <= 0:
                break
            doc.add("Rainbow", Shape(circle(cx, cy, r), fill=c))
        doc.add("Rainbow", Shape(circle(cx, cy, R * 0.12), fill=bg))
    for (x, y) in points(rng, W, H, min(W, H) * 0.22, 30, rng.choice(["scatter", "corners", "border"]))[0][:count(rng.randint(5, 10), 0, 40)]:
        r = min(W, H) * rng.uniform(0.05, 0.09)
        _daisy(doc, x, y, r, "#FFFFFF" if rng.random() < 0.6 else cols[2], cols[2] if rng.random() < 0.5 else cols[3])
    if rng.random() < 0.45 and get().copy_space == "none":
        word = rng.choice(["STAY GROOVY", "GOOD VIBES", "PEACE", "FAR OUT", "RETRO VIBES"])
        for k, (dx, col) in enumerate(((min(W, H) * 0.012, cols[4]), (0, "#FFFFFF"))):
            for sh in text(word, W / 2 + dx, H / 2 + dx, min(W, H) * 0.14, W * 0.7, col, 2.0, slant=0.1)[0]:
                doc.add("Words" if k else "Shadow", sh)
    return doc, _info("groovy", "Retro 70s Groovy Background", ["groovy", "70s", "retro", "daisies", "hippie"],
                      ["vintage", "psychedelic", "boho", "checkerboard", "trippy", "y2k", "flower power", "abstract background"], cols[1:4], bg)


def _sketch_heart(doc, rng, x, y, s, col, fill, a):
    """Hand-drawn heart: a soft fill plus two slightly offset outlines."""
    ca, sa = math.cos(a), math.sin(a)
    def heart_pts(j):
        out = []
        for k in range(36):
            t = math.tau * k / 36
            hx = 16 * math.sin(t) ** 3
            hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            u, v = hx * s / 34 + rng.uniform(-j, j) * s, -hy * s / 34 + rng.uniform(-j, j) * s
            out.append((x + u * ca - v * sa, y + u * sa + v * ca))
        return out
    if fill:
        doc.add("Hearts", Shape(smooth_closed(heart_pts(0.0)), fill=fill))
    for j in (0.012, 0.02):
        doc.add("Hearts", Shape(smooth_closed(heart_pts(j)), stroke=col, width=s * 0.035, join="round"))


def hearts(rng, W, H, pal):
    bg = rng.choice(["#FFF5F7", "#FFFFFF", "#FDEFF4", "#2B1B24", "#FFF8F0"])
    reds = ["#E63946", "#FF4D6D", "#C9184A", "#FF8FA3", "#B5179E", "#F48C8C"]
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.12, 0.17))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        col = rng.choice(reds)
        fill = mix(col, bg, 0.55) if rng.random() < 0.6 else None
        _sketch_heart(doc, rng, x, y, cell * rng.uniform(0.55, 0.8), col, fill, rng.uniform(-0.4, 0.4) * max(tilt, 0.3))
    return doc, _info("hearts", "Hand Drawn Doodle Hearts", ["doodle hearts", "hand drawn hearts", "love", "valentines day", "romantic"],
                      ["heart shapes", "sketch", "wedding", "february", "affection", "valentine", "pattern"], reds[:3], bg)


def loveletters(rng, W, H, pal):
    bg = rng.choice(["#FFE5EC", "#FFF0F3", "#2B1B24", "#FDE2E4"])
    doc = Doc(W, H, bg)
    reds = ["#E63946", "#FF4D6D", "#C9184A", "#FF8FA3"]
    word = rng.choice(["LOVE", "LOVE YOU", "XOXO", "BE MINE", "MY LOVE", "HUGS", "SWEET HEART"])
    cs = get().copy_space
    cy = {"top": 0.68, "bottom": 0.32}.get(cs, 0.5) * H
    hh = min(H * 0.22, W * 0.7 / max(4, len(word)) * 1.2)
    for k, (dx, col) in enumerate(((hh * 0.06, shade(reds[2], -0.3)), (0, reds[0] if bg != "#2B1B24" else "#FF8FA3"))):
        for sh in text(word, W / 2 + dx, cy + dx, hh, W * 0.75, col, 2.0, slant=0.08)[0]:
            doc.add("Words" if k else "Shadow", sh)
    pts, tilt, _ = points(rng, W, H, min(W, H) * 0.12, 200, "border")
    for (x, y) in pts:
        if abs(y - cy) < hh * 0.9 and abs(x - W / 2) < W * 0.4:
            continue
        col = rng.choice(reds)
        _sketch_heart(doc, rng, x, y, min(W, H) * rng.uniform(0.05, 0.09), col, mix(col, bg, 0.4), rng.uniform(-0.4, 0.4))
    return doc, _info("loveletters", f"{word.title()} Lettering With Hearts", [word.lower(), "love lettering", "hearts", "valentines day", "typography"],
                      ["romantic", "greeting card", "february 14", "love card", "couple", "anniversary"], reds[:3], bg)


GENERATORS = {"groovy": groovy, "hearts": hearts, "loveletters": loveletters}

from . import people2 as _p2      # noqa: E402  raised hands for charity and volunteering
STYLES.update(_p2.STYLES)
GENERATORS.update(_p2.GENERATORS)
