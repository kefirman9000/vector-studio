"""Word clouds: a theme's key word big in the middle and its related words packed round it (biggest first, some turned
on their side), inside an oval, a heart, a cloud, a Christmas tree or the whole frame. No two words overlap: each word's
box is tested against every word already placed and against the outline."""
import math

from .core import Doc, Shape, Path, polygon, mix

THEMES = {
    "marketing": ("MARKETING", "advertising strategy branding promotion customer content social media seo campaign audience target sales "
                  "analytics email brand engagement market research digital online growth leads conversion budget product price "
                  "placement communication message mobile video blog influencer website traffic funnel planning creative public relations "
                  "awareness loyalty"),
    "business": ("BUSINESS", "strategy management success teamwork growth leadership finance planning marketing goals innovation profit "
                 "investment customer company vision mission solution development partnership meeting market sales project analysis "
                 "budget performance organization corporate startup plan idea team value quality network opportunity revenue"),
    "education": ("EDUCATION", "learning knowledge school student teacher study university reading books science math classroom college "
                  "lesson training skills research homework library exam graduation curriculum literacy online learning tutor "
                  "development history art language teaching ideas creativity future success growth course degree"),
    "music": ("MUSIC", "melody rhythm song harmony sound concert guitar piano jazz rock pop classical band orchestra singer notes beat "
              "dance tempo chords lyrics festival vinyl drums violin album studio radio blues soul folk hip hop tune choir live acoustic"),
    "technology": ("TECHNOLOGY", "innovation digital data cloud internet software network computer artificial intelligence mobile security "
                   "coding automation robotics devices future connectivity app platform analytics machine learning hardware server "
                   "smart system online wireless virtual reality startup engineering electronics cyber web"),
    "health": ("HEALTH", "wellness fitness nutrition exercise healthy lifestyle care sleep mind body balance energy diet vitamins medicine "
               "prevention doctor heart strength yoga hydration happiness recovery immune mental health habits life vitality protein "
               "fruit vegetables walking relax"),
    "travel": ("TRAVEL", "adventure vacation holiday journey explore destination tourism passport beach flight hotel world culture trip "
               "map sightseeing backpack road trip cruise mountains island discover booking luggage tour city summer camping memories "
               "guide abroad nature"),
    "christmas": ("CHRISTMAS", "merry joy peace love gifts family snow santa tree star noel holiday season winter carols wishes cheer "
                  "celebrate ornaments candles reindeer bells warmth hope magic presents cookies festive december wonder sleigh angel "
                  "happiness"),
    "love": ("LOVE", "romance heart kiss together forever happiness valentine passion care hug sweet darling soulmate devotion trust "
             "friendship family joy smile affection dream couple wedding cherish adore honey beloved promise"),
}
PALS = [["#1F4E79", "#2E86C1", "#F39C12", "#C0392B", "#27AE60"], ["#264653", "#2A9D8F", "#E9C46A", "#F4A261", "#E76F51"],
        ["#3D348B", "#7678ED", "#F7B801", "#F18701", "#F35B04"], ["#0B132B", "#1C2541", "#3A506B", "#5BC0BE", "#6FFFE9"],
        ["#6A040F", "#9D0208", "#D00000", "#E85D04", "#FAA307"], ["#22223B", "#4A4E69", "#9A8C98", "#C9ADA7", "#E07A5F"],
        ["#005F73", "#0A9396", "#94D2BD", "#EE9B00", "#CA6702"], ["#2B2D42", "#EF233C", "#8D99AE", "#D90429", "#5C677D"]]


def _mask(kind, W, H):
    """-> the outline as a polygon (list of points) or None for the whole frame."""
    cx, cy = W / 2, H / 2
    s = min(W, H)
    if kind == "oval":
        return [(cx + math.cos(t) * W * 0.46, cy + math.sin(t) * H * 0.44) for t in [math.tau * i / 90 for i in range(90)]]
    if kind == "heart":
        k = s * 0.98 / 32
        return [(cx + 16 * math.sin(t) ** 3 * k * 1.15, cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) - 2.5) * k)
                for t in [math.tau * i / 120 for i in range(120)]]
    if kind == "cloud":
        pts = []
        bumps = [(-0.32, 0.12, 0.2), (-0.12, -0.08, 0.27), (0.14, -0.12, 0.25), (0.34, 0.08, 0.2)]
        for i in range(200):
            t = math.tau * i / 200
            dx, dy = math.cos(t), math.sin(t)
            best = 0
            for bx, by, br in bumps:                         # farthest reach of the bump circles in this direction
                ux, uy = bx * W, by * H
                b = ux * dx + uy * dy
                c = ux * ux + uy * uy - (br * s * 1.6) ** 2
                disc = b * b - c
                if disc > 0:
                    best = max(best, b + math.sqrt(disc))
            r = min(best, H * 0.36 / max(0.05, abs(dy))) if dy > 0 else best    # flat bottom
            pts.append((cx + dx * r, cy + dy * r))
        return pts
    if kind == "tree":
        h = H * 0.92
        top = cy - h / 2
        return [(cx, top), (cx + s * 0.18, top + h * 0.28), (cx + s * 0.1, top + h * 0.28), (cx + s * 0.3, top + h * 0.58), (cx + s * 0.18, top + h * 0.58),
                (cx + s * 0.42, top + h * 0.88), (cx + s * 0.06, top + h * 0.88), (cx + s * 0.06, top + h), (cx - s * 0.06, top + h), (cx - s * 0.06, top + h * 0.88),
                (cx - s * 0.42, top + h * 0.88), (cx - s * 0.18, top + h * 0.58), (cx - s * 0.3, top + h * 0.58), (cx - s * 0.1, top + h * 0.28),
                (cx - s * 0.18, top + h * 0.28)]
    return None


def _inside(x, y, poly):
    hit = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def word_cloud(rng, W, H, pal):
    from . import fonts
    theme = rng.choice(list(THEMES))
    key, rest = THEMES[theme]
    words = []
    for w in rest.split():
        words.append(w)
    # two-word terms come in as single words; that's fine for a cloud and keeps every word readable
    shape = rng.choice(["oval", "oval", "heart", "cloud", "rect"] + (["tree", "tree"] if theme == "christmas" else []) + (["heart"] if theme == "love" else []))
    dark = rng.random() < 0.2
    bg = rng.choice(["#0F172A", "#111827", "#1B1B26"]) if dark else rng.choice(["#FFFFFF", "#FFFFFF", "#FBFAF7", "#F5F7FA"])
    cols = list(rng.choice(PALS))
    if dark:
        cols = [mix(c, "#FFFFFF", 0.35) for c in cols]
    font = rng.choice(["montserrat_bold", "oswald", "bebas", "montserrat_bold"])
    upper = font in ("oswald", "bebas") or rng.random() < 0.4
    doc = Doc(W, H, bg)
    mask = _mask(shape, W, H)
    s = min(W, H)
    R = s / 160                                               # the outline as a lookup grid: inside tests cost nothing
    nx, ny = int(W / R) + 2, int(H / R) + 2
    inside = None
    if mask:
        inside = [[_inside((i + 0.5) * R, (j + 0.5) * R, mask) for i in range(nx)] for j in range(ny)]

    def ins(x, y):
        i, j = int(x / R), int(y / R)
        return 0 <= j < ny and 0 <= i < nx and inside[j][i]
    boxes = []
    G = s * 0.05
    grid = {}

    def cells(x0, y0, x1, y1):
        for gx in range(int(x0 // G), int(x1 // G) + 1):
            for gy in range(int(y0 // G), int(y1 // G) + 1):
                yield (gx, gy)

    def fits(x0, y0, x1, y1):
        if x0 < W * 0.02 or y0 < H * 0.02 or x1 > W * 0.98 or y1 > H * 0.98:
            return False
        for c in cells(x0, y0, x1, y1):
            for b in grid.get(c, ()):
                if not (x1 < b[0] or x0 > b[2] or y1 < b[1] or y0 > b[3]):
                    return False
        if mask and not all(ins(px, py) for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1))):
            return False
        return True

    def place(word, cap, col, rot_ok=True, first=False):
        txt = word.upper() if upper else word
        sh, w, cap_used, _ = fonts.text(font, txt, 0, 0, cap, None, col, keep_case=True)
        hgt = cap_used * (1.0 if upper else 1.32)
        pad = cap_used * 0.12
        vertical = rot_ok and not first and rng.random() < 0.28
        bw, bh = (hgt, w) if vertical else (w, hgt)
        cx, cy = (W / 2, H / 2) if not mask else (sum(p[0] for p in mask) / len(mask), sum(p[1] for p in mask) / len(mask))
        if shape == "tree":
            cy = H * 0.6
        a = rng.uniform(0, math.tau)
        for i in range(2400):
            t = i * 0.06
            r = s * 0.004 * t
            x = cx + math.cos(t + a) * r * W / H
            y = cy + math.sin(t + a) * r
            x0, y0, x1, y1 = x - bw / 2 - pad, y - bh / 2 - pad, x + bw / 2 + pad, y + bh / 2 + pad
            if fits(x0, y0, x1, y1):
                boxes.append((x0, y0, x1, y1))
                for c in cells(x0, y0, x1, y1):
                    grid.setdefault(c, []).append((x0, y0, x1, y1))
                for g in sh:
                    p = g.path
                    if vertical:
                        p = p.rotate(-math.pi / 2, 0, 0)
                    yoff = (cap_used * 0.16 if not upper else 0) * (0 if vertical else 1)
                    xoff = (cap_used * 0.16 if not upper else 0) * (1 if vertical else 0)
                    g.path = p.translate(x + xoff, y - yoff)
                    doc.add("Words", g)
                return True
            if r > s * 0.8:
                break
        return False
    big = s * (0.13 if shape in ("rect", "oval") else 0.1) * (0.75 if len(key) > 8 else 1.0)
    place(key.title() if not upper else key, big, cols[0], first=True)
    order = words[:]
    rng.shuffle(order)
    sizes = [big * 0.5] * 4 + [big * 0.38] * 8 + [big * 0.28] * 14 + [big * 0.2] * 30 + [big * 0.15] * 60 + [big * 0.11] * 120 + [big * 0.08] * 220
    misses = 0
    for i, cap in enumerate(sizes):
        w = order[i % len(order)]
        if place(w, cap * rng.uniform(0.9, 1.1), cols[1 + i % (len(cols) - 1)] if rng.random() < 0.85 else cols[0]):
            misses = 0
        else:
            misses += 1
            if misses > 40:
                break
    what = f"{key.title()} Word Cloud" + {"heart": " in a Heart Shape", "cloud": " in a Cloud Shape", "tree": " in a Christmas Tree Shape"}.get(shape, "")
    return doc, {"kind": "background", "style": "word_cloud", "subject": what,
                 "motifs": ["word cloud", "tag cloud", f"{theme} words", "typography"],
                 "tags": ["word cloud", "tag cloud", "words", "typography", "concept", "text", "collage", theme, key.lower(), "vector", "isolated"]
                 + rest.split()[:6], "colors": cols[:3], "bg": bg, "size_class": "large_digital",
                 "title_parts": (f"{key.title()} Word Cloud Concept Illustration" + ({"heart": " in Heart Shape", "cloud": " in Cloud Shape", "tree": " in Christmas Tree Shape"}.get(shape, ""))
                                 + (", Isolated on White Background" if bg == "#FFFFFF" else "") + f", {', '.join(w.title() for w in rest.split()[:3])} and Related Words",
                                 [f"{key.title()} Word Cloud", f"{key.title()} Tag Cloud", f"{key.title()} Words Concept"], f"Word cloud of {theme} words."),
                 "must": ["word cloud", theme], "generic_key": "infographic"}


STYLES = {"word_cloud": "Word cloud (marketing, business, education, music, tech, health, travel, Christmas, love)"}
GENERATORS = {"word_cloud": word_cloud}
