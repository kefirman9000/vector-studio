"""Valentine's Day, batch two:
  candy_hearts      - conversation candy hearts (BE MINE, XOXO, LOVE YOU...) as a seamless pattern or a scattered pile
  groovy_valentine  - a 70s groovy Valentine poster: wavy checkerboard, retro daisies, a smiling heart, chunky lettering
"""
import math

from .core import Doc, Shape, polygon, circle, smooth_open, shade, mix
from . import fonts as _F
from . import people as _P
from .retro import _info, _daisy

WORDS = ["BE MINE", "XOXO", "LOVE YOU", "HUG ME", "CUTIE", "SWEET", "MY LOVE", "KISS ME", "TRUE LOVE", "BFF", "LOVE",
         "UR CUTE", "SOUL MATE", "HELLO", "YOU&ME", "BE TRUE"]
CANDY = [["#F8C8DC", "#FBE0A3", "#C8E7D3", "#D7C4F0", "#FFFFFF", "#FFC9B9"],
         ["#FFB3C6", "#FFE5A0", "#B9F3E4", "#CDB4DB", "#FDF7F2", "#FFCFD2"]]
INK = ["#D6336C", "#C2255C", "#E8590C", "#7048E8"]


def _heart(cx, cy, s, n=80):
    return [(cx + s * 16 * math.sin(t) ** 3 / 17, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
            for t in [math.tau * j / n for j in range(n)]]


def _candy(doc, rng, cx, cy, s, col, ink, word, ang):
    """One conversation heart: a puffy pastel heart with a slightly darker rim and a printed word, tilted by ang."""
    ring = _heart(cx, cy, s)
    c, sn = math.cos(ang), math.sin(ang)
    R = lambda pts: [(cx + (x - cx) * c - (y - cy) * sn, cy + (x - cx) * sn + (y - cy) * c) for x, y in pts]
    ring = R(ring)
    doc.add("Hearts", Shape(polygon(ring), fill=shade(col, -0.1)))
    inner = _P._offset([ring], -s * 0.07)
    if inner:
        doc.add("Hearts", Shape(_P._rings_path(inner), fill=col))
        hi = _P._clip(inner, [[(p[0] + s * 0.05, p[1] + s * 0.06) for p in r] for r in inner], "minus")
        if hi:
            doc.add("Hearts", Shape(_P._rings_path(hi), fill=mix(col, "#FFFFFF", 0.5)))
    lines = word.split(" ", 1) if " " in word else [word]   # two words go on two lines, so they print big enough
    cap = s * (0.26 if len(lines) == 1 else 0.21)
    # centre the words on the heart's middle of mass (its centroid), not on the drawing origin, which sits up near
    # the dip between the lobes
    flat = _heart(cx, cy, s)
    a2 = gx = gy = 0.0
    for (x1, y1), (x2, y2) in zip(flat, flat[1:] + flat[:1]):
        k = x1 * y2 - x2 * y1
        a2 += k
        gx += (x1 + x2) * k
        gy += (y1 + y2) * k
    mx, my = gx / (3 * a2), gy / (3 * a2) - s * 0.04
    for li, ln in enumerate(lines):
        ty = my + (li - (len(lines) - 1) / 2) * cap * 1.3
        shapes, w, _, _ = _F.text("montserrat_bold", ln, mx, ty, cap, s * 0.95, ink, keep_case=True)
        for sh in shapes:
            sh.path = sh.path.rotate(ang, cx, cy)
            doc.add("Words", sh)


_FORCE = None     # for testing one look


def candy_hearts(rng, W, H, pal=None):
    cols = rng.choice(CANDY)
    look = _FORCE or rng.choice(["pattern", "pile"])
    bg = rng.choice(["#FFF5F7", "#E63946", "#FDE2E4", "#FFFFFF"]) if look == "pile" else rng.choice(["#FFF5F7", "#E5383B", "#FAD2E1"])
    doc = Doc(W, H, bg)
    ink = rng.choice(INK)
    words = WORDS[:]
    rng.shuffle(words)
    if look == "pattern":
        n = rng.choice([5, 6, 7])
        cw = W / n
        rows = max(2, round(H / (cw * 0.85)))
        rows += rows % 2                              # even, so the half-step offset repeats top to bottom
        ch = H / rows
        s = min(cw, ch) * 0.42
        i = 0
        for r in range(rows):
            for c in range(n):
                x = (c + 0.5 + (0.5 if r % 2 else 0)) * cw
                y = (r + 0.5) * ch
                col = cols[(r * 2 + c) % len(cols)]
                ang = ((r * 7 + c * 3) % 5 - 2) * 0.12
                for ox in ((0, -W) if x + s > W else (0,)):
                    _candy(doc, rng, x + ox, y, s, col, ink, words[i % len(words)], ang)
                i += 1
        info = _info("candy_hearts", "Conversation Candy Hearts Seamless Pattern", ["candy hearts", "conversation hearts", "be mine"],
                     ["valentines day", "candy hearts", "conversation hearts", "seamless pattern", "be mine", "love", "sweet",
                      "pastel", "romantic", "february", "wrapping paper", "xoxo"], cols[:4], bg)
        info["repeats"] = (1, 1)
        info["noun"] = ""
    else:
        placed = []
        for _ in range(400):
            if len(placed) >= 34:
                break
            s = min(W, H) * rng.uniform(0.07, 0.11)
            x, y = rng.uniform(s, W - s), rng.uniform(s, H - s)
            if any(math.hypot(x - px, y - py) < (s + ps) * 0.82 for px, py, ps in placed):
                continue
            placed.append((x, y, s))
        for j, (x, y, s) in enumerate(placed):
            doc.add("Hearts", Shape(polygon(_heart(x + s * 0.06, y + s * 0.1, s)), fill=shade(bg, -0.12)))
            _candy(doc, rng, x, y, s, cols[j % len(cols)], ink, words[j % len(words)], rng.uniform(-0.45, 0.45))
        info = _info("candy_hearts", "Scattered Conversation Candy Hearts For Valentines Day", ["pastel colors", "sweet messages", "be mine"],
                     ["valentines day", "candy hearts", "conversation hearts", "be mine", "love", "sweet", "pastel", "romantic",
                      "february", "xoxo", "candy", "background"], cols[:4], bg)
    info["noun"] = ""
    return doc, info


def groovy_valentine(rng, W, H, pal=None):
    cols = rng.choice([["#FDF0F0", "#F7A1B5", "#E63946", "#FFB703", "#5C2A3E"], ["#FFF1E6", "#FF8FAB", "#D62246", "#F9C74F", "#4A1C40"],
                       ["#FCE8D8", "#F4978E", "#C9184A", "#FFD166", "#3D1F33"], ["#FFF4E0", "#FFB4A2", "#E5383B", "#9BD0B9", "#3A2E39"],
                       ["#F3E8FF", "#C8B6FF", "#FF5D8F", "#FFD670", "#3C1642"]])
    bg, pink, red, yellow, ink = cols
    doc = Doc(W, H, bg)
    # a warped checkerboard swirling out from the middle
    check = mix(rng.choice([pink, pink, yellow]), bg, 0.45)
    n = rng.choice([10, 12, 14])
    sz = max(W, H) / n
    cx, cy = W / 2, H / 2

    def warp(x, y):
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) / max(W, H)
        t = 0.45 * math.sin(d * 5.5)
        return cx + dx * math.cos(t) - dy * math.sin(t), cy + dx * math.sin(t) + dy * math.cos(t)
    for j in range(-3, n + 3):
        for i in range(-3, n + 3):
            if (i + j) % 2:
                continue
            x0, y0 = i * sz + (W - n * sz) / 2, j * sz + (H - n * sz) / 2
            edge = []
            for (ax, ay), (bx, by) in (((x0, y0), (x0 + sz, y0)), ((x0 + sz, y0), (x0 + sz, y0 + sz)), ((x0 + sz, y0 + sz), (x0, y0 + sz)), ((x0, y0 + sz), (x0, y0))):
                for t in range(10):
                    edge.append(warp(ax + (bx - ax) * t / 10, ay + (by - ay) * t / 10))
            doc.add("Checker", Shape(polygon(edge), fill=check))
    # the big heart with a smiley face and a thick outline
    s = min(W, H) * 0.3
    hx, hy = W / 2, H * 0.4
    heart = _heart(hx, hy, s)
    doc.add("Heart", Shape(polygon([(x + s * 0.05, y + s * 0.07) for x, y in heart]), fill=ink))
    doc.add("Heart", Shape(polygon(heart), fill=red, stroke=ink, width=s * 0.05, join="round"))
    for sd in (-1, 1):
        doc.add("Heart", Shape(polygon([(hx + sd * s * 0.2 + math.cos(t) * s * 0.055, hy - s * 0.12 + math.sin(t) * s * 0.1) for t in [math.tau * k / 20 for k in range(20)]]), fill=ink))
        doc.add("Heart", Shape(circle(hx + sd * s * 0.4, hy + s * 0.08, s * 0.07), fill=mix(red, "#FFFFFF", 0.4)))
    doc.add("Heart", Shape(smooth_open([(hx - s * 0.22, hy + s * 0.08), (hx, hy + s * 0.26), (hx + s * 0.22, hy + s * 0.08)]), stroke=ink, width=s * 0.05, cap="round"))
    doc.add("Heart", Shape(polygon([(hx - s * 0.62, hy - s * 0.42), (hx - s * 0.48, hy - s * 0.55)], closed=False), stroke="#FFFFFF", width=s * 0.06, cap="round"))
    # daisies round the heart
    spots = [(-0.95, -0.55, 0.22), (0.98, -0.42, 0.26), (-0.85, 0.55, 0.18), (0.9, 0.6, 0.2), (0.0, -1.08, 0.15), (-1.3, 0.0, 0.17), (1.32, 0.1, 0.16)]
    rng.shuffle(spots)
    for (dx, dy, r) in spots[:rng.randint(4, 6)]:
        _daisy(doc, hx + dx * s * 1.25, hy + dy * s, s * r * 1.3, "#FFFFFF", yellow, ink=ink, smile=False)
    # chunky retro lettering with an offset shadow
    word = rng.choice(["Love You", "Be Mine", "XOXO", "Lover", "Hey Cutie"])
    for dx, col in ((s * 0.03, ink), (0, yellow)):
        shapes, w, _, _ = _F.text("shrikhand", word, W / 2 + dx, H * 0.86 + dx, H * 0.12, W * 0.75, col, keep_case=True)
        for sh in shapes:
            if col == yellow:
                sh.stroke, sh.width = ink, H * 0.006
            doc.add("Text", sh)
    return doc, _info("groovy_valentine", "Groovy Retro Valentine Poster", ["smiling heart", "daisies", "checkerboard"],
                      ["valentines day", "groovy", "retro", "70s", "hippie", "love", "heart", "smiley", "daisy", "checkerboard",
                       "trendy", "poster", word.lower()], [pink, red, yellow], bg) | {"noun": "", "short_subject": f"Groovy {word} Valentine Poster"}


STYLES = {"candy_hearts": "Conversation candy hearts (pattern or pile)", "groovy_valentine": "Groovy retro Valentine poster"}
GENERATORS = {"candy_hearts": candy_hearts, "groovy_valentine": groovy_valentine}
