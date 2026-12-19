"""Abstract face art: modern wall-art portraits built from a kit of hand-made face parts - eyes, brows, noses, lips,
profile lines - pieced together in different ways: a cubist split face (a profile on one side, a front eye on the
other), a continuous-line face over soft shapes, a paper collage of misaligned strips, and two profiles meeting.
Every part is drawn here as vector shapes; nothing is traced from photos or paintings. No text."""
import math

from .core import Doc, Shape, polygon, rect, circle, ellipse, smooth_closed, smooth_open, mix, luminance, blob

STYLES = {
    "cubist": "Cubist split face",
    "oneline": "Line face over soft shapes",
    "collage": "Paper collage face",
    "kiss": "Two profiles meeting",
}

PALETTES = [  # (background, shapes..., line)
    ["#F5EFE6", "#C8553D", "#8DA67E", "#E8C9A0", "#E7A9A0", "#D9A441"],
    ["#F3ECE2", "#B85C38", "#5C3D2E", "#E0C097", "#D7A49A", "#2D4263"],
    ["#FFF8F0", "#F26B5E", "#1F4E79", "#F2C14E", "#F7B2A7", "#7FB7BE"],
    ["#EFE9E1", "#A3B18A", "#588157", "#DAD7CD", "#E9C46A", "#BC6C25"],
    ["#F7F1EB", "#E07A5F", "#3D405B", "#81B29A", "#F2CC8F", "#F4D6CC"],
    ["#1F1D2B", "#E76F51", "#F4A261", "#2A9D8F", "#E9C46A", "#F1FAEE"],      # a dark one
]

SUBJECTS = {
    "cubist": ("Abstract Cubist Face Portrait With Profile And Organic Shapes",
               ["abstract face", "cubism", "portrait", "modern art", "profile"]),
    "oneline": ("Minimalist Line Art Face With Abstract Shapes",
                ["line art face", "minimalist portrait", "one line drawing", "abstract face", "boho"]),
    "collage": ("Abstract Paper Collage Face Portrait",
                ["collage", "abstract face", "paper cut", "portrait", "contemporary art"]),
    "kiss": ("Two Abstract Profiles Facing Each Other Line Art",
             ["two faces", "profiles", "love", "couple", "line art"]),
}


def _info(style, colors, bg):
    title, tags = SUBJECTS[style]
    return {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
            "tags": tags + ["abstract art", "wall art", "poster", "face", "modern", "aesthetic", "boho art",
                            "contemporary", "vector illustration", "minimalism", "feminine", "printable art"],
            "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 8,
            "ss_categories": ["Abstract", "Arts"]}


class _Kit:
    def __init__(self, rng, W, H):
        pal = list(rng.choice(PALETTES))
        self.bg = pal[0]
        self.cols = pal[1:]
        rng.shuffle(self.cols)
        self.dark = luminance(self.bg) < 0.3
        self.ink = "#F4EFE6" if self.dark else "#1E1C1C"
        self.s = min(W, H)
        self.lw = self.s * 0.0055

    def line(self, doc, layer, pts, w=None, col=None, closed=False):
        path = (smooth_closed(pts) if closed else smooth_open(pts)) if len(pts) > 2 else polygon(pts, closed=closed)
        doc.add(layer, Shape(path, stroke=col or self.ink, width=w or self.lw, cap="round", join="round"))

    def fill(self, doc, layer, path, col, stroke=False, w=None):
        doc.add(layer, Shape(path, fill=col, stroke=self.ink if stroke else None, width=(w or self.lw) if stroke else 0,
                             join="round"))


def _new(rng, W, H):
    k = _Kit(rng, W, H)
    doc = Doc(W, H, k.bg)
    for name in ("Background", "Shapes", "Face", "Lines", "Decor"):
        doc.layer(name)
    return doc, k


# ---------------------------------------------------------------- the parts kit
def eye(doc, k, x, y, s, kind="almond", layer="Lines", tilt=0.0, lid_col=None):
    """An eye about s wide, centred on (x, y)."""
    w, h = s * 0.5, s * 0.22
    ca, sa = math.cos(tilt), math.sin(tilt)
    R = lambda a, b: (x + a * ca - b * sa, y + a * sa + b * ca)
    if kind == "closed":                                  # a calm closed lid with lashes
        k.line(doc, layer, [R(-w, -h * 0.1), R(0, h * 0.7), R(w, -h * 0.1)], w=k.lw * 1.2)
        for i in range(4):
            t = -0.6 + i * 0.4
            bx, by = R(w * t, h * 0.62 - abs(t) * h * 0.35)
            ex, ey = R(w * t * 1.15, h * 1.25 - abs(t) * h * 0.3)
            k.line(doc, layer, [(bx, by), (ex, ey)], w=k.lw * 0.8)
        return
    if kind == "round":
        k.line(doc, layer, [R(math.cos(a) * w * 0.62, math.sin(a) * w * 0.62) for a in [i * math.tau / 24 for i in range(24)]],
               closed=True)
        k.fill(doc, layer, circle(*R(w * 0.08, w * 0.05), w * 0.28), k.ink)
        return
    up = [R(-w, 0), R(-w * 0.3, -h * 1.15), R(w * 0.35, -h * 1.0), R(w, 0)]
    lo = [R(w, 0), R(w * 0.3, h * 0.85), R(-w * 0.35, h * 0.8), R(-w, 0)]
    if lid_col:
        k.fill(doc, "Face", smooth_closed(up + lo[1:-1]), lid_col)
    k.line(doc, layer, up, w=k.lw * 1.3)
    if kind != "sleepy":
        k.line(doc, layer, lo, w=k.lw * 0.8)
        k.fill(doc, layer, circle(*R(w * 0.05, -h * 0.05), h * 0.62), k.ink)
    else:                                                 # heavy lid, half pupil
        k.line(doc, layer, [R(-w * 0.9, -h * 0.1), R(0, h * 0.35), R(w * 0.9, -h * 0.1)], w=k.lw * 0.8)
    if kind == "lashes":
        for t in (-0.55, -0.2, 0.15, 0.5):
            bx, by = R(w * t, -h * (1.0 - abs(t) * 0.5))
            k.line(doc, layer, [(bx, by), R(w * t * 1.2, -h * (1.7 - abs(t) * 0.6))], w=k.lw * 0.8)


def brow(doc, k, x, y, s, flip=1, layer="Lines"):
    w = s * 0.55
    k.line(doc, layer, [(x - flip * w * 0.55, y + s * 0.06), (x, y - s * 0.05), (x + flip * w * 0.6, y + s * 0.02)], w=k.lw * 1.4)


def brow_nose(doc, k, x, y, s, flip=1, layer="Lines"):
    """The line-art classic: one stroke from the brow down the side of the nose into a nostril hook."""
    k.line(doc, layer, [(x - flip * s * 0.42, y - s * 0.02), (x - flip * s * 0.05, y - s * 0.1), (x + flip * s * 0.06, y + s * 0.15),
                        (x + flip * s * 0.1, y + s * 0.72), (x + flip * s * 0.22, y + s * 0.9), (x + flip * s * 0.06, y + s * 0.98),
                        (x - flip * s * 0.06, y + s * 0.93)], w=k.lw * 1.2)


def lips(doc, k, x, y, s, kind="full", col=None, layer="Lines"):
    w = s * 0.42
    col = col or k.cols[0]
    if kind == "line":
        k.line(doc, layer, [(x - w, y), (x - w * 0.3, y + s * 0.03), (x + w * 0.3, y + s * 0.03), (x + w, y)], w=k.lw * 1.2)
        return
    top = [(x - w, y), (x - w * 0.55, y - s * 0.12), (x - w * 0.12, y - s * 0.1), (x, y - s * 0.06), (x + w * 0.12, y - s * 0.1),
           (x + w * 0.55, y - s * 0.12), (x + w, y)]
    bot = [(x + w * 0.7, y + s * 0.1), (x, y + s * 0.16), (x - w * 0.7, y + s * 0.1)]
    if kind == "small":
        top = [(px_ - (px_ - x) * 0.35, py_) for px_, py_ in top]
        bot = [(px_ - (px_ - x) * 0.35, py_) for px_, py_ in bot]
    k.fill(doc, "Face", polygon(top + bot), col)
    k.fill(doc, "Face", smooth_closed(top + bot, 0.4), col)
    k.line(doc, layer, [top[0], (x, y + s * 0.015), top[-1]], w=k.lw * 0.9)


def profile_pts(x, y, s, d=1):
    """The front edge of a face in profile, top of the forehead to the throat, facing d."""
    P = [(0.0, -0.55), (0.05, -0.32), (0.07, -0.16), (0.05, -0.08), (0.17, 0.05), (0.09, 0.09), (0.11, 0.14),
         (0.07, 0.17), (0.1, 0.21), (0.05, 0.26), (0.08, 0.34), (-0.02, 0.42), (-0.03, 0.62)]
    return [(x + d * a * s, y + b * s) for a, b in P]


def _shapes(doc, k, rng, W, H, n=None, avoid=None):
    """Big soft organic shapes, arches and circles behind the face (they bob gently in video)."""
    n = n or rng.randint(3, 5)
    for i in range(n):
        kind = rng.choice(["blob", "blob", "circle", "arch", "half"])
        cx, cy = rng.uniform(W * 0.15, W * 0.85), rng.uniform(H * 0.15, H * 0.85)
        r = k.s * rng.uniform(0.12, 0.3)
        col = k.cols[(i + 1) % len(k.cols)]
        if kind == "blob":
            k.fill(doc, "Shapes", blob(rng, cx, cy, r, n=7, wobble=0.22), col)
        elif kind == "circle":
            k.fill(doc, "Shapes", circle(cx, cy, r * 0.6), col)
        elif kind == "arch":                              # a rainbow-like arch
            pts = [(cx + math.cos(a) * r, cy - math.sin(a) * r) for a in [math.pi * j / 24 for j in range(25)]]
            inner = [(cx + math.cos(a) * r * 0.55, cy - math.sin(a) * r * 0.55) for a in [math.pi * j / 24 for j in range(24, -1, -1)]]
            k.fill(doc, "Shapes", polygon(pts + inner), col)
        else:                                             # a half disc
            pts = [(cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8) for a in [math.pi * j / 24 for j in range(25)]]
            k.fill(doc, "Shapes", polygon(pts), col)


def _dots(doc, k, rng, W, H, n=None):
    n = n or rng.randint(5, 10)
    for _ in range(n):
        x, y = rng.uniform(W * 0.05, W * 0.95), rng.uniform(H * 0.05, H * 0.95)
        k.fill(doc, "Decor", circle(x, y, k.s * rng.uniform(0.006, 0.014)), rng.choice([k.ink] + k.cols[:3]))
    if rng.random() < 0.7:                                # a leafy sprig
        x0, y0 = rng.choice([(W * 0.12, H * 0.85), (W * 0.88, H * 0.82)])
        stem = [(x0, y0), (x0 + k.s * 0.02, y0 - k.s * 0.12), (x0 - k.s * 0.01, y0 - k.s * 0.24)]
        k.line(doc, "Decor", stem, w=k.lw * 0.9)
        for j in range(5):
            t = 0.15 + j * 0.17
            px_, py_ = x0 + k.s * 0.005, y0 - k.s * 0.24 * t
            sgn = 1 if j % 2 else -1
            leaf = [(px_, py_), (px_ + sgn * k.s * 0.04, py_ - k.s * 0.035), (px_ + sgn * k.s * 0.075, py_ - k.s * 0.02),
                    (px_ + sgn * k.s * 0.04, py_ + k.s * 0.005)]
            k.fill(doc, "Decor", smooth_closed(leaf, 0.5), k.cols[2 % len(k.cols)])


# ---------------------------------------------------------------- the pictures
def cubist(rng, W, H, pal=None):
    """A face split down the middle: a profile on one side, a front-facing eye on the other, each half its own colour."""
    doc, k = _new(rng, W, H)
    _shapes(doc, k, rng, W, H)
    cx, cy, s = W * 0.5, H * 0.46, k.s * 0.62
    d = rng.choice((1, -1))
    prof = profile_pts(cx + d * s * 0.02, cy, s, d)
    back = [(cx - d * s * 0.36, cy + s * 0.62), (cx - d * s * 0.42, cy + s * 0.05), (cx - d * s * 0.34, cy - s * 0.38),
            (cx - d * s * 0.05, cy - s * 0.56)]
    head = prof + back
    a_col, b_col = k.cols[0], k.cols[1]
    # front half (profile side) and back half in two colours, split by a soft vertical curve
    k.fill(doc, "Face", smooth_closed(head, 0.5), b_col)
    split = [(cx - d * s * 0.02, cy - s * 0.6), (cx + d * s * 0.03, cy - s * 0.1), (cx - d * s * 0.04, cy + s * 0.3), (cx, cy + s * 0.7)]
    front = prof + split[::-1]
    k.fill(doc, "Face", smooth_closed(front, 0.4), a_col)
    k.line(doc, "Lines", prof, w=k.lw * 1.3)
    k.line(doc, "Lines", [prof[0]] + back[::-1], w=k.lw * 1.3)
    # hair: a big flat shape behind (bun or long sweep)
    hair_col = mix(k.cols[2], "#000000", 0.25) if not k.dark else k.cols[2]
    if rng.random() < 0.5:
        k.fill(doc, "Shapes", circle(cx - d * s * 0.32, cy - s * 0.5, s * 0.2), hair_col)
    else:
        k.fill(doc, "Shapes", smooth_closed([(cx - d * s * 0.1, cy - s * 0.62), (cx - d * s * 0.55, cy - s * 0.35),
                                             (cx - d * s * 0.62, cy + s * 0.45), (cx - d * s * 0.3, cy + s * 0.5)], 0.6), hair_col)
    # features: a front eye on the back half, a profile eye on the front half, at different heights
    eye(doc, k, cx - d * s * 0.17, cy - s * 0.12, s * 0.28, rng.choice(["almond", "lashes", "round"]), tilt=d * 0.08)
    eye(doc, k, cx + d * s * 0.04, cy - s * 0.18, s * 0.16, rng.choice(["almond", "sleepy", "closed"]))
    brow(doc, k, cx - d * s * 0.17, cy - s * 0.25, s * 0.28, flip=d)
    lips(doc, k, cx + d * s * 0.02, cy + s * 0.16, s * 0.28, rng.choice(["full", "small"]), col=k.cols[3 % len(k.cols)])
    # neck
    k.line(doc, "Lines", [(cx - d * s * 0.02, cy + s * 0.5), (cx - d * s * 0.04, cy + s * 0.85)], w=k.lw * 1.3)
    k.line(doc, "Lines", [(cx - d * s * 0.26, cy + s * 0.55), (cx - d * s * 0.26, cy + s * 0.85)], w=k.lw * 1.3)
    _dots(doc, k, rng, W, H)
    return doc, _info("cubist", k.cols, k.bg)


def oneline(rng, W, H, pal=None):
    """A face in a few continuous lines - contour, brow-and-nose, closed eyes, lips - over two soft shapes."""
    doc, k = _new(rng, W, H)
    cx, cy, s = W * 0.5, H * 0.53, k.s * 0.64
    k.fill(doc, "Shapes", blob(rng, cx - s * 0.18, cy - s * 0.05, s * 0.36, n=7, wobble=0.18), k.cols[0])
    k.fill(doc, "Shapes", blob(rng, cx + s * 0.22, cy + s * 0.25, s * 0.24, n=7, wobble=0.2), k.cols[1])
    flip = rng.choice((1, -1))
    lw = k.lw * 1.25
    # face contour: one side of the face and the jaw, then the neck
    k.line(doc, "Lines", [(cx - flip * s * 0.28, cy - s * 0.55), (cx - flip * s * 0.36, cy - s * 0.2), (cx - flip * s * 0.33, cy + s * 0.12),
                          (cx - flip * s * 0.18, cy + s * 0.34), (cx + flip * s * 0.02, cy + s * 0.42), (cx + flip * s * 0.16, cy + s * 0.36),
                          (cx + flip * s * 0.24, cy + s * 0.2)], w=lw)
    k.line(doc, "Lines", [(cx - flip * s * 0.12, cy + s * 0.4), (cx - flip * s * 0.14, cy + s * 0.75)], w=lw)
    k.line(doc, "Lines", [(cx + flip * s * 0.12, cy + s * 0.38), (cx + flip * s * 0.13, cy + s * 0.75)], w=lw)
    brow_nose(doc, k, cx - flip * s * 0.02, cy - s * 0.17, s * 0.22, flip=flip)
    eye(doc, k, cx - flip * s * 0.13, cy - s * 0.06, s * 0.2, "closed")
    eye(doc, k, cx + flip * s * 0.15, cy - s * 0.08, s * 0.18, "closed")
    lips(doc, k, cx + flip * s * 0.02, cy + s * 0.2, s * 0.2, rng.choice(["full", "small", "line"]), col=k.cols[2 % len(k.cols)])
    # hair: a few flowing lines
    for j in range(3):                                    # hair: strands sweeping over the crown and down one side
        o = j * 0.045
        k.line(doc, "Lines", [(cx - flip * s * (0.3 + o * 0.4), cy - s * (0.52 + o * 0.6)), (cx, cy - s * (0.62 + o)),
                              (cx + flip * s * (0.3 + o * 0.6), cy - s * (0.5 + o * 0.3)), (cx + flip * s * (0.4 + o), cy - s * 0.12),
                              (cx + flip * s * (0.34 + o * 1.2), cy + s * (0.3 + o * 0.5))], w=k.lw)
    _dots(doc, k, rng, W, H)
    return doc, _info("oneline", k.cols, k.bg)


def collage(rng, W, H, pal=None):
    """Cut-paper strips of a face, each slid sideways a little and in its own colour, with the features on them."""
    doc, k = _new(rng, W, H)
    _shapes(doc, k, rng, W, H, n=rng.randint(2, 3))
    cx, cy, s = W * 0.5, H * 0.48, k.s * 0.58
    rx, ry = s * 0.34, s * 0.46
    n = rng.choice([3, 4])
    bands = []
    for i in range(n):
        y0 = cy - ry + 2 * ry * i / n
        y1 = cy - ry + 2 * ry * (i + 1) / n
        dx = rng.uniform(-0.09, 0.09) * s if i else 0
        pts = []
        for j in range(25):                                  # the oval's edge between y0 and y1, slid by dx
            y = y0 + (y1 - y0) * j / 24
            t = max(0.0, 1 - ((y - cy) / ry) ** 2)
            pts.append((cx + dx + rx * math.sqrt(t), y))
        for j in range(24, -1, -1):
            y = y0 + (y1 - y0) * j / 24
            t = max(0.0, 1 - ((y - cy) / ry) ** 2)
            pts.append((cx + dx - rx * math.sqrt(t), y))
        col = k.cols[i % len(k.cols)]
        k.fill(doc, "Face", polygon(pts), col)
        bands.append((y0, y1, dx))
    # features on their strips: eyes on the upper, nose across the middle, lips on the lower
    eb = bands[min(1, n - 1)] if n > 3 else bands[0]
    ey = (eb[0] + eb[1]) / 2 + (s * 0.08 if n == 3 else 0)
    kinds = rng.sample(["almond", "lashes", "round", "sleepy", "closed"], 2)
    eye(doc, k, cx + eb[2] - s * 0.14, ey, s * 0.2, kinds[0])
    eye(doc, k, cx + eb[2] + s * 0.14, ey, s * 0.2 * rng.uniform(0.8, 1.25), kinds[1])
    mb = bands[n // 2]
    brow_nose(doc, k, cx + mb[2] - s * 0.02, ey - s * 0.08, s * 0.2, flip=rng.choice((1, -1)))
    lb = bands[-1] if n == 3 else bands[-2]
    lips(doc, k, cx + lb[2], (lb[0] + lb[1]) / 2 + (s * 0.0 if n == 3 else s * 0.05), s * 0.24, "full",
         col=mix(k.cols[-1], "#000000", 0.1))
    # neck strip and a few paper bits
    k.fill(doc, "Face", rect(cx - s * 0.12, cy + ry * 0.92, s * 0.24, s * 0.3), k.cols[(n + 1) % len(k.cols)])
    for _ in range(3):
        x, y = rng.uniform(W * 0.1, W * 0.9), rng.uniform(H * 0.1, H * 0.9)
        k.fill(doc, "Decor", polygon([(x, y), (x + k.s * 0.06, y + k.s * 0.01), (x + k.s * 0.05, y + k.s * 0.05), (x - k.s * 0.01, y + k.s * 0.04)]),
               k.cols[rng.randrange(len(k.cols))])
    _dots(doc, k, rng, W, H, n=rng.randint(4, 7))
    return doc, _info("collage", k.cols, k.bg)


def kiss(rng, W, H, pal=None):
    """Two profiles facing each other, lines over soft shapes."""
    doc, k = _new(rng, W, H)
    _shapes(doc, k, rng, W, H, n=rng.randint(2, 4))
    s = k.s * 0.6
    gap = s * 0.2
    for d, cx in ((1, W * 0.5 - gap), (-1, W * 0.5 + gap)):
        cy = H * 0.47 + (s * 0.03 if d < 0 else 0)
        prof = profile_pts(cx, cy, s, d)
        back = [(cx - d * s * 0.4, cy + s * 0.62), (cx - d * s * 0.45, cy + s * 0.05), (cx - d * s * 0.36, cy - s * 0.4),
                (cx - d * s * 0.05, cy - s * 0.58)]
        if rng.random() < 0.5:
            k.fill(doc, "Face", smooth_closed(prof + back, 0.5), k.cols[0 if d > 0 else 1])
        k.line(doc, "Lines", prof, w=k.lw * 1.3)
        k.line(doc, "Lines", [prof[0]] + back[::-1], w=k.lw * 1.3)
        eye(doc, k, cx + d * s * 0.0, cy - s * 0.14, s * 0.14, "closed", tilt=0)
        k.fill(doc, "Face", smooth_closed([(cx + d * s * 0.08, cy + s * 0.12), (cx + d * s * 0.115, cy + s * 0.15), (cx + d * s * 0.09, cy + s * 0.2),
                                           (cx + d * s * 0.06, cy + s * 0.16)], 0.5), k.cols[2 % len(k.cols)])
    _dots(doc, k, rng, W, H)
    return doc, _info("kiss", k.cols, k.bg)


GENERATORS = {"cubist": cubist, "oneline": oneline, "collage": collage, "kiss": kiss}
