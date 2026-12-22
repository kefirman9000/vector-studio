"""Approved new looks (all generic, original drawings):
- neo_brutal: neo-brutalist layout: flat bright blocks with thick black outlines and hard offset shadows
- tarot_frames: three ornate mystic card frames (sun, moon, star, eye) with blank name plates
- coquette: seamless coquette pattern: bows, pearls, little hearts and sparkles, optionally on stripes
- roadmap: a winding road with milestone pins, blank label cards, a start and a finish flag
- botanical_engraving: vintage hatched line-drawing sprigs, leaves and flowers in sepia or green ink
- origami: a folded-paper animal (fox, bird or whale) made of shaded facets, with paper planes
- racing_flags: waving checkered flags over diagonal speed stripes and a finish line
- varsity_patches: chenille-style letter and number patches with felt borders, star and ball patches with stitching"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc, star, shade, mix


def _rot(pts, x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]


def _bg(style, subject, motifs, tags, colors, bg, adobe=8):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": adobe, "ss_categories": ["Backgrounds/Textures", "Abstract"]}


# ============================================================================== neo-brutalism
def _neo_ui(rng, W, H, pal, bg0=None, cols=None):
    s = min(W, H)
    bg0 = bg0 or rng.choice(["#FFF4D6", "#F3EDFF", "#E9FBEF", "#FFE8E0", "#FDF6C3"])
    cols = cols or rng.sample(["#FF6B9E", "#B8F25C", "#5CE1FF", "#FFB23F", "#A78BFA", "#FF5A4E", "#FFE14D"], 5)
    ink = "#111111"
    doc = Doc(W, H, bg0)
    lw, sh = s * 0.008, s * 0.022
    if rng.random() < 0.6:                                         # a dot grid behind
        step = s * 0.06
        for j in range(int(H / step) + 1):
            for i in range(int(W / step) + 1):
                doc.add("Grid", Shape(circle(i * step, j * step, s * 0.0035), fill=mix(bg0, ink, 0.18)))

    def block(x, y, w, h, col, r=None, layer="Blocks"):
        r = s * 0.025 if r is None else r
        doc.add(layer, Shape(rounded_rect(x + sh, y + sh, w, h, r), fill=ink))
        doc.add(layer, Shape(rounded_rect(x, y, w, h, r), fill=col, stroke=ink, width=lw))
    side = rng.choice([1, -1])                                     # shapes fill one half, the other half is copy space
    x0h = W * 0.5 if side > 0 else W * 0.04
    hw = W * 0.46
    L = lambda u: x0h + u * hw                                     # half-local x
    # window card, large, top of the half
    w, h = hw * 0.62, H * 0.5
    x, y = L(0.04 if side > 0 else 0.34), H * 0.1
    bar = H * 0.075
    doc.add("Blocks", Shape(rounded_rect(x + sh, y + sh, w, h, s * 0.025), fill=ink))
    doc.add("Blocks", Shape(rounded_rect(x, y, w, h, s * 0.025), fill="#FFFFFF", stroke=ink, width=lw))
    tb = Path()
    tb.M(x, y + bar); tb.L(x, y + s * 0.025); tb.C(x, y + s * 0.011, x + s * 0.011, y, x + s * 0.025, y)
    tb.L(x + w - s * 0.025, y); tb.C(x + w - s * 0.011, y, x + w, y + s * 0.011, x + w, y + s * 0.025); tb.L(x + w, y + bar); tb.Z()
    doc.add("Blocks", Shape(tb, fill=cols[0], stroke=ink, width=lw, join="round"))
    for i in range(3):
        doc.add("Blocks", Shape(circle(x + w * 0.07 + i * w * 0.07, y + bar / 2, s * 0.012), fill="#FFFFFF", stroke=ink, width=lw * 0.7))
    for k in range(3):
        doc.add("Blocks", Shape(rounded_rect(x + w * 0.08, y + bar + h * (0.12 + 0.14 * k), w * (0.8 - 0.22 * (k % 2)), h * 0.065, s * 0.01),
                                fill=mix(bg0, ink, 0.12)))
    block(x + w * 0.08, y + h - h * 0.2, w * 0.4, h * 0.12, cols[1], r=h * 0.06)
    # starburst sticker overlapping the card's corner on purpose
    bx, by, br = (x + w if side > 0 else x), y + h * 0.05, s * 0.12
    pts = [(bx + math.cos(math.pi * i / 10) * br * (1 if i % 2 == 0 else 0.72), by + math.sin(math.pi * i / 10) * br * (1 if i % 2 == 0 else 0.72)) for i in range(20)]
    doc.add("Stickers", Shape(polygon([(px + sh, py + sh) for px, py in pts]), fill=ink))
    doc.add("Stickers", Shape(polygon(pts), fill=cols[2], stroke=ink, width=lw))
    doc.add("Stickers", Shape(star(bx, by, br * 0.38, br * 0.12, 4), fill=ink))
    # bottom row: circle with arrow, long pill, small square
    row = H * 0.78
    cr = s * 0.1
    cx_ = L(0.14) if side > 0 else L(0.86)
    doc.add("Stickers", Shape(circle(cx_ + sh, row + sh, cr), fill=ink))
    doc.add("Stickers", Shape(circle(cx_, row, cr), fill=cols[3], stroke=ink, width=lw))
    doc.add("Stickers", Shape(polygon([(cx_ - cr * 0.42, row + cr * 0.42), (cx_ + cr * 0.42, row - cr * 0.42)], closed=False), stroke=ink, width=lw * 1.5, cap="round"))
    doc.add("Stickers", Shape(polygon([(cx_ - cr * 0.05, row - cr * 0.42), (cx_ + cr * 0.42, row - cr * 0.42), (cx_ + cr * 0.42, row + cr * 0.05)], closed=False),
                              stroke=ink, width=lw * 1.5, cap="round", join="round"))
    pw = hw * 0.42
    px0 = L(0.32) if side > 0 else L(0.68) - pw
    block(px0, row - H * 0.06, pw, H * 0.12, cols[4], r=H * 0.06)
    for k in range(3):                                             # stripes inside the pill
        doc.add("Stickers", Shape(circle(px0 + pw * (0.2 + 0.12 * k), row, H * 0.018), fill=ink))
    sq = s * 0.11
    block(L(0.82) - sq / 2 if side > 0 else L(0.18) - sq / 2, row - sq / 2, sq, sq, cols[0], r=s * 0.012)
    # a squiggle beside the card and a few sparkles in the gaps
    qx = L(0.75) if side > 0 else L(0.06)
    q = [(qx + hw * 0.2 * i / 14, H * 0.42 + math.sin(i * 1.35) * H * 0.03) for i in range(15)]
    doc.add("Stickers", Shape(smooth_open(q), stroke=ink, width=lw * 1.6, cap="round"))
    for (u, v) in ((0.8, 0.12), (0.92, 0.62), (0.7, 0.95)) if side > 0 else ((0.2, 0.12), (0.08, 0.62), (0.3, 0.95)):
        doc.add("Sparkles", Shape(star(L(u), H * v, s * 0.022, s * 0.006, 4), fill=ink))
    return doc, cols, _bg("neo_brutal", "Neo Brutalism Design Background with Bold Outlined Blocks and Hard Shadows",
                    ["neo brutalism blocks", "window card", "starburst sticker", "pill button", "arrow circle", "squiggle", "dot grid"],
                    ["neo brutalism", "brutalist", "bold", "web design", "ui", "trendy", "flat", "colorful", "outline", "banner",
                     "modern", "copy space"], cols[:4], bg0)


# ============================================================================== tarot / mystic card frames
def _card_motif(doc, kind, x, y, r, gold, lw):
    if kind == "sun":
        doc.add("Motifs", Shape(circle(x, y, r * 0.42), stroke=gold, width=lw))
        doc.add("Motifs", Shape(circle(x, y, r * 0.3), fill=gold))
        for k in range(16):
            a = math.tau * k / 16
            L = r * (0.95 if k % 2 == 0 else 0.7)
            if k % 2 == 0:
                doc.add("Motifs", Shape(polygon([(x + math.cos(a - 0.08) * r * 0.5, y + math.sin(a - 0.08) * r * 0.5), (x + math.cos(a) * L, y + math.sin(a) * L),
                                                 (x + math.cos(a + 0.08) * r * 0.5, y + math.sin(a + 0.08) * r * 0.5)]), fill=gold))
            else:
                doc.add("Motifs", Shape(polygon([(x + math.cos(a) * r * 0.52, y + math.sin(a) * r * 0.52), (x + math.cos(a) * L, y + math.sin(a) * L)], closed=False),
                                        stroke=gold, width=lw))
    elif kind == "moon":
        outer = [(x + math.cos(t) * r * 0.6, y + math.sin(t) * r * 0.6) for t in [math.pi * 0.3 + math.pi * 1.4 * i / 24 for i in range(25)]]
        inner = [(x + r * 0.22 + math.cos(t) * r * 0.48, y + math.sin(t) * r * 0.48) for t in [math.pi * 1.62 - math.pi * 1.24 * i / 24 for i in range(25)]]
        doc.add("Motifs", Shape(smooth_closed(outer + inner, 0.2), fill=gold))
        for k in range(5):                                         # moon phases in an arc above
            px = x - r * 0.8 + k * r * 0.4
            py = y - r * 0.95 + abs(k - 2) * r * 0.08
            doc.add("Motifs", Shape(circle(px, py, r * 0.08), stroke=gold, width=lw * 0.8))
            if k != 2:
                doc.add("Motifs", Shape(ellipse(px + (k - 2) * r * 0.025, py, r * 0.08 * (abs(k - 2) / 2), r * 0.08), fill=gold))
            else:
                doc.add("Motifs", Shape(circle(px, py, r * 0.08), fill=gold))
    elif kind == "star":
        doc.add("Motifs", Shape(star(x, y, r * 0.75, r * 0.2, 8), fill=gold))
        doc.add("Motifs", Shape(star(x, y, r * 0.45, r * 0.12, 8).rotate(math.pi / 8, x, y), fill=mix(gold, "#FFFFFF", 0.3)))
        for (dx, dy, k) in ((-0.75, -0.7, 0.14), (0.8, -0.5, 0.1), (-0.6, 0.75, 0.1), (0.7, 0.8, 0.13)):
            doc.add("Motifs", Shape(star(x + dx * r, y + dy * r, r * k, r * k * 0.3, 4), fill=gold))
    else:                                                          # an eye in a triangle with rays
        tri = [(x, y - r * 0.75), (x + r * 0.75, y + r * 0.55), (x - r * 0.75, y + r * 0.55)]
        for k in range(12):
            a = -math.pi / 2 + (k - 5.5) * 0.25
            doc.add("Motifs", Shape(polygon([(x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85 + r * 0.1), (x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05 + r * 0.1)],
                                            closed=False), stroke=gold, width=lw))
        doc.add("Motifs", Shape(polygon(tri), stroke=gold, width=lw * 1.3))
        eye = [(x - r * 0.38, y + r * 0.08), (x, y - r * 0.12), (x + r * 0.38, y + r * 0.08), (x, y + r * 0.28)]
        doc.add("Motifs", Shape(smooth_closed(eye, 0.4), stroke=gold, width=lw))
        doc.add("Motifs", Shape(circle(x, y + r * 0.08, r * 0.12), fill=gold))


def tarot_frames(rng, W, H, pal):
    s = min(W, H)
    bg0, card, gold = rng.choice([("#F3ECDD", "#14112B", "#D9B15A"), ("#141414", "#1F1A2E", "#E2C47A"), ("#EFE6F3", "#2B1E3F", "#E6C27A"),
                                  ("#0F1B2D", "#F4EAD5", "#9B6B2C")])
    doc = Doc(W, H, bg0)
    motifs = rng.sample(["sun", "moon", "star", "eye"], 3)
    cw, ch = W * 0.26, W * 0.26 * 1.7
    if ch > H * 0.9:
        ch = H * 0.9
        cw = ch / 1.7
    gap = (W - 3 * cw) / 4
    lw = s * 0.004
    for i, m in enumerate(motifs):
        x0, y0 = gap + i * (cw + gap), (H - ch) / 2
        doc.add("Cards", Shape(rounded_rect(x0, y0, cw, ch, cw * 0.05), fill=card))
        doc.add("Frames", Shape(rounded_rect(x0 + cw * 0.04, y0 + cw * 0.04, cw * 0.92, ch - cw * 0.08, cw * 0.035), stroke=gold, width=lw * 1.4))
        doc.add("Frames", Shape(rounded_rect(x0 + cw * 0.07, y0 + cw * 0.07, cw * 0.86, ch - cw * 0.14, cw * 0.025), stroke=gold, width=lw * 0.7))
        ax, ay, ar = x0 + cw / 2, y0 + ch * 0.45, cw * 0.36            # an arch window for the motif
        p = Path()
        p.M(ax - ar, ay + ar * 1.1)
        p.L(ax - ar, ay - ar * 0.2)
        arc(ax, ay - ar * 0.2, ar, math.pi, math.tau, path=p, move=False)
        p.L(ax + ar, ay + ar * 1.1)
        p.Z()
        doc.add("Frames", Shape(p, stroke=gold, width=lw))
        for (cx_, cy_) in ((x0 + cw * 0.13, y0 + cw * 0.13), (x0 + cw * 0.87, y0 + cw * 0.13), (x0 + cw * 0.13, y0 + ch - cw * 0.13), (x0 + cw * 0.87, y0 + ch - cw * 0.13)):
            doc.add("Frames", Shape(star(cx_, cy_, cw * 0.04, cw * 0.012, 4), fill=gold))
        for k in range(5):                                         # little dots along the top
            doc.add("Frames", Shape(circle(x0 + cw * (0.3 + 0.1 * k), y0 + cw * 0.13, cw * 0.008), fill=gold))
        _card_motif(doc, m, ax, ay, ar * 0.9, gold, lw)
        py = y0 + ch - cw * 0.3                                    # blank name plate
        doc.add("Frames", Shape(rounded_rect(x0 + cw * 0.18, py, cw * 0.64, cw * 0.12, cw * 0.02), stroke=gold, width=lw))
        doc.add("Frames", Shape(polygon([(x0 + cw * 0.12, py + cw * 0.06), (x0 + cw * 0.18, py + cw * 0.02), (x0 + cw * 0.18, py + cw * 0.1)]), fill=gold))
        doc.add("Frames", Shape(polygon([(x0 + cw * 0.88, py + cw * 0.06), (x0 + cw * 0.82, py + cw * 0.02), (x0 + cw * 0.82, py + cw * 0.1)]), fill=gold))
    return doc, {"kind": "ornament", "style": "tarot_frames", "subject": "Mystic Tarot Style Card Frames",
                 "motifs": ["card frames", "sun", "moon phases", "stars", "all seeing eye", "arch", "name plate"],
                 "tags": ["tarot", "mystic", "celestial", "occult", "esoteric", "witchy", "boho", "card frame", "astrology", "magic", "gold", "template"],
                 "colors": [card, gold], "bg": bg0, "size_class": "design_elements",
                 "title_parts": ("Set of Three Mystic Tarot Style Card Frames with Sun, Moon, Stars and Eye in Gold Line Art, Blank Name Plates",
                                 ["Tarot Card Frames", "Mystic Card Frames", "Celestial Card Templates"],
                                 "Three ornate mystic card frames in gold line art with blank name plates."),
                 "must": ["tarot", "card frames", "mystic"], "generic_key": "geometric"}


# ============================================================================== coquette bows pattern
def _bow(x, y, r, a, col, dark, knot):
    shapes = []
    for side in (-1, 1):                                           # tails
        tail = [(side * 0.08, 0.05), (side * 0.35, 0.9), (side * 0.22, 0.82), (side * 0.12, 0.95), (side * 0.02, 0.1)]
        shapes.append(Shape(polygon(_rot([(px * r, py * r) for px, py in tail], x, y, a)), fill=dark))
    for side in (-1, 1):                                           # loops
        loop = [(0, 0), (side * 0.35, -0.42), (side * 0.85, -0.38), (side * 0.9, 0.0), (side * 0.75, 0.32), (side * 0.3, 0.2)]
        shapes.append(Shape(smooth_closed(_rot([(px * r, py * r) for px, py in loop], x, y, a), 0.35), fill=col))
        fold = [(side * 0.15, -0.08), (side * 0.55, -0.22), (side * 0.6, 0.05)]
        shapes.append(Shape(smooth_open(_rot([(px * r, py * r) for px, py in fold], x, y, a)), stroke=dark, width=r * 0.05, cap="round"))
    shapes.append(Shape(ellipse(0, 0, r * 0.16, r * 0.2).rotate(a, 0, 0).translate(x, y), fill=knot))
    return shapes


def coquette(rng, W, H, pal):
    from .patterns import _setup, _place, _repeat, _info
    from .patterns4 import _wrap_groups
    T, rx, ry, reps = _setup(rng, W, H)
    bg0, bow, dark, accent = rng.choice([("#FFF1F3", "#F4A6B8", "#D97A92", "#FFFFFF"), ("#FDF6EE", "#E8A0B4", "#C46F87", "#F7D8DF"),
                                         ("#F7E6EA", "#FFFFFF", "#E6B8C3", "#F4A6B8"), ("#EAF2FB", "#A8C8EC", "#7FA6D6", "#FFFFFF"),
                                         ("#FBEFF2", "#C9304C", "#9B1E37", "#F4A6B8")])
    from .params import S, count, spacing
    size = S(T * rng.uniform(0.08, 0.1))
    stripes = rng.random() < 0.4
    groups = []
    for (x, y, k, a, filler) in _place(rng, T, spacing(size * 2.4), count(140, 4, 600), "tossed"):
        roll = rng.random()
        if filler:
            groups.append([Shape(star(x, y, size * 0.18, size * 0.05, 4), fill=dark)])
        elif roll < 0.55:
            groups.append(_bow(x, y, size, rng.uniform(-0.35, 0.35), bow, dark, mix(bow, dark, 0.5)))
        elif roll < 0.75:                                          # a little string of pearls
            n = rng.randint(3, 5)
            ang = rng.uniform(0, math.pi)
            g = []
            for i in range(n):
                px, py = x + math.cos(ang) * (i - n / 2) * size * 0.34, y + math.sin(ang) * (i - n / 2) * size * 0.34 + ((i - n / 2) ** 2) * size * 0.05
                g.append(Shape(circle(px, py, size * 0.15), fill=mix(bg0, "#FFFFFF", 0.6), stroke=mix(dark, bg0, 0.35), width=size * 0.03))
                g.append(Shape(circle(px - size * 0.05, py - size * 0.05, size * 0.04), fill="#FFFFFF"))
            groups.append(g)
        else:
            hr = size * 0.35
            pts = [(0.0589 * 16 * math.sin(q) ** 3, 0.03 - 0.0589 * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))) for q in (math.tau * i / 60 for i in range(60))]
            groups.append([Shape(smooth_closed([(x + px * hr, y + py * hr) for px, py in pts]), fill=accent if accent != "#FFFFFF" or stripes else dark)])
    doc = Doc(W, H, bg0)
    if stripes:                                                    # soft vertical stripes behind, repeating with the tile
        n = rng.choice([8, 10, 12])
        for i in range(0, int(W / (T / n)) + 2, 2):
            doc.add("Stripes", Shape(rect(i * T / n, 0, T / n, H), fill=mix(bg0, bow, 0.35)))
    _repeat(doc, "Bows", _wrap_groups(groups, T), T, rx, ry)
    return doc, _info("coquette", "Coquette Bows, Pearls and Hearts", ["bows", "ribbons", "pearls", "hearts", "sparkles"] + (["stripes"] if stripes else []),
                      ["coquette", "girly", "feminine", "pink", "cute", "romantic", "soft girl", "valentine", "vintage", "aesthetic"],
                      [bow, dark], bg0, reps)


# ============================================================================== roadmap infographic
def roadmap(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#F5F7FA", "#FFFFFF", "#F3F0E8", "#0F1B2D"])
    dark = bg0 == "#0F1B2D"
    road, line = ("#2B3442", "#FFFFFF") if not dark else ("#3A4A63", "#F2C14E")
    cols = rng.choice([["#FF6B6B", "#FFB23F", "#3FC1C9", "#5B8DEF", "#9B5DE5", "#2EC27E"], ["#264653", "#2A9D8F", "#E9C46A", "#F4A261", "#E76F51", "#8AB17D"],
                       ["#0077B6", "#00B4D8", "#90E0EF", "#F77F00", "#D62828", "#FCBF49"]])
    text = "#2B3442" if not dark else "#E8EEF4"
    doc = Doc(W, H, bg0)
    n = rng.randint(4, 6)
    pts = []                                                       # a gentle wave road through the middle band
    ph = rng.uniform(0, math.tau)
    for i in range(80):
        t = i / 79
        pts.append((W * (0.06 + 0.88 * t), H * (0.52 + 0.1 * math.sin(t * math.tau * 1.25 + ph))))
    rw = s * 0.065
    doc.add("Road", Shape(smooth_open(pts), stroke=shade(road, -0.2), width=rw * 1.15, cap="round"))
    doc.add("Road", Shape(smooth_open(pts), stroke=road, width=rw, cap="round"))
    for i in range(0, 79, 3):                                      # dashed centre line
        doc.add("Road", Shape(polygon([pts[i], pts[i + 1]], closed=False), stroke=line, width=rw * 0.08, cap="round"))
    from . import fonts
    gap = 0.88 / n
    cw = min(W * gap * 1.7, W * 0.3)
    ch = H * 0.2
    for i in range(n):                                             # milestone pins, cards alternate above and below the road
        t = (i + 0.5) / n
        x, y = pts[int(round(t * 79))]
        col = cols[i % len(cols)]
        up = i % 2 == 0
        pr = s * 0.04
        py = y - rw * 0.5 - pr * 1.6
        cx0 = min(max(x - cw / 2, W * 0.02), W * 0.98 - cw)
        cy = H * 0.05 if up else H * 0.95 - ch
        ly0, ly1 = (cy + ch, py - pr) if up else (y + rw * 0.6, cy)
        doc.add("Links", Shape(polygon([(x, ly0), (x, ly1)], closed=False), stroke=col, width=s * 0.004, cap="round"))
        doc.add("Links", Shape(circle(x, ly0 if up else ly1, s * 0.008), fill=col))
        pin = [(x, y - rw * 0.15), (x - pr * 0.75, py + pr * 0.5), (x - pr, py), (x - pr * 0.7, py - pr * 0.75), (x, py - pr), (x + pr * 0.7, py - pr * 0.75),
               (x + pr, py), (x + pr * 0.75, py + pr * 0.5)]
        doc.add("Pins", Shape(smooth_closed(pin, 0.3), fill=col))
        doc.add("Pins", Shape(circle(x, py, pr * 0.58), fill="#FFFFFF"))
        sh, _, _, _ = fonts.text("montserrat_bold", f"{i + 1:02d}", x, py, pr * 0.45, None, col, keep_case=True)
        for g in sh:
            doc.add("Pins", g)
        doc.add("Cards", Shape(rounded_rect(cx0, cy, cw, ch, s * 0.015), fill="#FFFFFF" if not dark else mix(bg0, "#FFFFFF", 0.08),
                               stroke=mix(col, bg0, 0.3), width=s * 0.003))
        doc.add("Cards", Shape(rounded_rect(cx0 + cw * 0.07, cy + ch * 0.18, cw * 0.5, ch * 0.16, ch * 0.08), fill=col))
        for k in range(2):
            doc.add("Cards", Shape(rounded_rect(cx0 + cw * 0.07, cy + ch * (0.48 + 0.2 * k), cw * (0.85 - 0.25 * k), ch * 0.08, ch * 0.04), fill=mix(bg0, text, 0.2)))
    for (x, y), flag in ((pts[0], "start"), (pts[-1], "finish")):  # start and finish flags
        fx, fy = x + (s * 0.02 if flag == "start" else -s * 0.02), y - rw * 0.5
        doc.add("Flags", Shape(rect(fx - s * 0.004, fy - s * 0.16, s * 0.008, s * 0.16), fill=text))
        if flag == "finish":
            k = s * 0.022
            for i in range(4):
                for j in range(3):
                    doc.add("Flags", Shape(rect(fx + i * k, fy - s * 0.16 + j * k, k, k), fill=text if (i + j) % 2 == 0 else "#FFFFFF"))
        else:
            doc.add("Flags", Shape(polygon([(fx, fy - s * 0.16), (fx + s * 0.09, fy - s * 0.13), (fx, fy - s * 0.1)]), fill=cols[0]))
    return doc, {"kind": "infographic", "style": "roadmap", "subject": "Roadmap Infographic with Milestones", "motifs": ["winding road", "milestone pins", "label cards", "start flag", "finish flag"],
                 "count": n, "tags": ["infographic", "template", "business", "presentation", "roadmap", "timeline", "milestones", "journey", "strategy", "planning"],
                 "colors": cols[:4], "bg": bg0, "size_class": "large_digital"}


# ============================================================================== botanical engraving
def _eng_leaf(doc, x, y, L, a, ink, lw, rng):
    pts = [(0, 0), (L * 0.22, -L * 0.18), (L * 0.6, -L * 0.2), (L, 0), (L * 0.6, L * 0.17), (L * 0.22, L * 0.16)]
    doc.add("Engraving", Shape(smooth_closed(_rot(pts, x, y, a), 0.4), stroke=ink, width=lw))
    doc.add("Engraving", Shape(polygon(_rot([(0, 0), (L * 0.97, 0)], x, y, a), closed=False), stroke=ink, width=lw * 0.8))
    for k in range(1, 7):                                          # veins
        u = L * k / 7.5
        w = L * 0.19 * math.sin(math.pi * u / L)
        for side in (-1, 1):
            doc.add("Engraving", Shape(polygon(_rot([(u, 0), (u + L * 0.08, side * w * 0.9)], x, y, a), closed=False), stroke=ink, width=lw * 0.5))
    for k in range(1, 16):                                         # hatching on the shaded half
        u = L * k / 16
        w = L * 0.17 * math.sin(math.pi * u / L)
        doc.add("Engraving", Shape(polygon(_rot([(u, w * 0.25), (u - L * 0.02, w * 0.92)], x, y, a), closed=False), stroke=ink, width=lw * 0.35))


def _eng_sprig(doc, x, y, L, a, ink, lw, rng):
    stem = [(x + math.cos(a) * L * t + math.sin(t * 3) * L * 0.03, y + math.sin(a) * L * t) for t in [i / 12 for i in range(13)]]
    doc.add("Engraving", Shape(smooth_open(stem), stroke=ink, width=lw * 1.1))
    for i in range(2, 13):
        px, py = stem[i]
        side = 1 if i % 2 else -1
        _eng_leaf(doc, px, py, L * (0.3 - 0.014 * i), a + side * 0.7, ink, lw, rng)
    _eng_leaf(doc, stem[-1][0], stem[-1][1], L * 0.14, a, ink, lw, rng)


def _eng_flower(doc, x, y, r, ink, lw, rng, petals=6):
    for k in range(petals):
        a = math.tau * k / petals + rng.uniform(-0.1, 0.1)
        pts = [(0, 0), (r * 0.45, -r * 0.35), (r, -r * 0.25), (r * 1.05, 0), (r, r * 0.25), (r * 0.45, r * 0.35)]
        doc.add("Engraving", Shape(smooth_closed(_rot(pts, x, y, a), 0.35), stroke=ink, width=lw))
        for j in range(1, 6):                                      # fine lines down each petal
            t = j / 6
            doc.add("Engraving", Shape(polygon(_rot([(r * 0.2, (t - 0.5) * r * 0.2), (r * 0.85, (t - 0.5) * r * 0.4)], x, y, a), closed=False), stroke=ink, width=lw * 0.35))
    doc.add("Engraving", Shape(circle(x, y, r * 0.22), stroke=ink, width=lw))
    for _ in range(14):                                            # stippled centre
        a, d = rng.uniform(0, math.tau), rng.uniform(0, r * 0.18)
        doc.add("Engraving", Shape(circle(x + math.cos(a) * d, y + math.sin(a) * d, lw * 0.6), fill=ink))


def botanical_engraving(rng, W, H, pal):
    s = min(W, H)
    bg0, ink = rng.choice([("#F4ECD8", "#3B2A1A"), ("#F2EEE3", "#2F4A35"), ("#EFE6D2", "#4A3426"), ("#1E2420", "#D9CBA8"),
                           ("#F3EFE7", "#1F3A5F"), ("#F6EDE3", "#7A2E1F"), ("#E8EFE7", "#26432F"), ("#16202B", "#E3D7B8")])
    doc = Doc(W, H, bg0)
    lw = s * 0.0028
    layout = rng.choice(["corners", "sides", "spray"])
    if layout == "corners":
        anchors = [(W * 0.02, H * 0.98, -0.9), (W * 0.98, H * 0.02, math.pi - 0.9)]
    elif layout == "sides":
        anchors = [(W * 0.03, H * 0.95, -1.25), (W * 0.97, H * 0.95, math.pi + 1.25)]
    else:
        anchors = [(W * 0.75, H * 1.02, -1.9), (W * 0.82, H * 1.02, -1.45), (W * 0.9, H * 1.02, -1.15)]
    for (x, y, a) in anchors:
        for k in range(3):
            _eng_sprig(doc, x, y, s * rng.uniform(0.45, 0.65), a + (k - 1) * 0.35, ink, lw, rng)
        fx, fy = x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.5
        _eng_flower(doc, fx, fy, s * rng.uniform(0.07, 0.1), ink, lw, rng, petals=rng.choice([5, 6, 8]))
        if rng.random() < 0.7:
            _eng_flower(doc, x + math.cos(a + 0.4) * s * 0.35, y + math.sin(a + 0.4) * s * 0.35, s * 0.05, ink, lw, rng, petals=5)
    return doc, {"kind": "background", "style": "botanical_engraving", "subject": "Vintage Botanical Engraving Background",
                 "motifs": ["engraved leaves", "sprigs", "flowers", "hatching", "line art"],
                 "tags": ["vintage", "engraving", "botanical", "line art", "hand drawn", "etching", "antique", "herbal", "floral", "elegant",
                          "wedding", "copy space"], "colors": [ink], "bg": bg0, "size_class": "large_digital", "adobe_category": 14,
                 "ss_categories": ["Nature", "Backgrounds/Textures"]}


# ============================================================================== origami animals
def _facets(doc, tris, base, light_dir=(-0.6, -0.8)):
    """Fill triangles in tones of one colour by which way each one faces (a folded paper look)."""
    for tri in tris:
        (x0, y0), (x1, y1), (x2, y2) = tri
        nx, ny = (y1 - y0) - (y2 - y0), (x2 - x0) - (x1 - x0)
        L = math.hypot(nx, ny) or 1
        k = (nx * light_dir[0] + ny * light_dir[1]) / L
        doc.add("Origami", Shape(polygon(tri), fill=mix(shade(base, -0.28), mix(base, "#FFFFFF", 0.3), (k + 1) / 2)))


def origami(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#F4EFE6", "#E8F1F2", "#FBEDE7", "#EDEAF6", "#22304A"])
    base = rng.choice(["#F2783C", "#E94F64", "#3E8ED0", "#2EAA8A", "#F2B134", "#8A5CD1"])
    doc = Doc(W, H, bg0)
    animal = rng.choice(["fox", "bird", "whale"])
    cx, cy, k = W * rng.choice([0.62, 0.68]), H * 0.55, s * 0.36
    P = lambda u, v: (cx + u * k, cy + v * k)
    if animal == "fox":
        tris = [(P(-0.6, -0.9), P(-0.25, -0.2), P(-0.85, -0.05)), (P(0.6, -0.9), P(0.85, -0.05), P(0.25, -0.2)),
                (P(-0.85, -0.05), P(-0.25, -0.2), P(0, 0.75)), (P(0.85, -0.05), P(0, 0.75), P(0.25, -0.2)),
                (P(-0.25, -0.2), P(0.25, -0.2), P(0, 0.75)), (P(-0.6, -0.9), P(-0.45, -0.45), P(-0.25, -0.2))]
        _facets(doc, tris, base)
        doc.add("Origami", Shape(polygon([P(-0.85, -0.05), P(-0.25, 0.18), P(0, 0.75)]), fill=mix(base, "#FFFFFF", 0.75)))
        doc.add("Origami", Shape(polygon([P(0.85, -0.05), P(0, 0.75), P(0.25, 0.18)]), fill=mix(base, "#FFFFFF", 0.6)))
        doc.add("Origami", Shape(polygon([P(-0.08, 0.62), P(0.08, 0.62), P(0, 0.75)]), fill="#1E1E1E"))
        for ex in (-0.3, 0.3):
            doc.add("Origami", Shape(polygon([P(ex - 0.08, 0.1), P(ex + 0.08, 0.1), P(ex, 0.16)]), fill="#1E1E1E"))
    elif animal == "bird":                                         # a paper crane: body diamond, two raised wings, neck, head, tail
        tris = [(P(-0.35, 0.15), P(0.0, -0.05), P(0.0, 0.45)), (P(0.0, -0.05), P(0.35, 0.15), P(0.0, 0.45)),
                (P(0.0, -0.05), P(-0.55, -0.85), P(-0.2, 0.08)), (P(-0.55, -0.85), P(-0.95, -0.45), P(-0.2, 0.08)),
                (P(0.0, -0.05), P(0.2, 0.08), P(0.45, -0.95)), (P(0.2, 0.08), P(0.95, -0.55), P(0.45, -0.95)),
                (P(0.3, 0.2), P(0.75, -0.25), P(0.4, 0.28)), (P(0.75, -0.25), P(0.95, -0.2), P(0.78, -0.17)),
                (P(-0.3, 0.2), P(-0.4, 0.28), P(-0.85, -0.1))]
        _facets(doc, tris, base)
    else:
        tris = [(P(-0.9, 0.0), P(-0.3, -0.4), P(-0.2, 0.3)), (P(-0.3, -0.4), P(0.5, -0.35), P(-0.2, 0.3)), (P(-0.2, 0.3), P(0.5, -0.35), P(0.6, 0.25)),
                (P(0.5, -0.35), P(0.95, -0.1), P(0.6, 0.25)), (P(0.6, 0.25), P(0.95, -0.1), P(0.85, 0.3)),
                (P(-0.9, 0.0), P(-1.2, -0.45), P(-0.85, -0.15)), (P(-0.9, 0.0), P(-1.25, 0.2), P(-0.85, 0.05)),
                (P(-0.1, 0.3), P(0.15, 0.55), P(0.25, 0.28))]
        _facets(doc, tris, base)
        doc.add("Origami", Shape(polygon([P(-0.2, 0.3), P(0.6, 0.25), P(0.3, 0.38)]), fill=mix(base, "#FFFFFF", 0.65)))
        doc.add("Origami", Shape(circle(*P(0.62, -0.05), k * 0.035), fill="#1E1E1E"))
    for _ in range(rng.randint(3, 5)):                             # paper planes and folded stars
        x, y, r = rng.uniform(0.05, 0.45) * W, rng.uniform(0.1, 0.9) * H, s * rng.uniform(0.04, 0.08)
        a = rng.uniform(-0.6, 0.2)
        col = rng.choice([base, mix(base, "#FFFFFF", 0.5), "#FFFFFF", mix(base, bg0, 0.5)])
        if rng.random() < 0.6:
            plane = [(-1, 0), (1, -0.35), (-0.2, 0.1)], [(-0.2, 0.1), (1, -0.35), (-0.35, 0.45)]
            for k_, tri in enumerate(plane):
                doc.add("Planes", Shape(polygon(_rot([(px * r, py * r) for px, py in tri], x, y, a)), fill=col if k_ == 0 else shade(col, -0.15)))
            trail = [(x - math.cos(a) * r * (1.1 + 0.6 * i), y - math.sin(a) * r * (1.1 + 0.6 * i) + math.sin(i * 1.2) * r * 0.25) for i in range(6)]
            doc.add("Planes", Shape(smooth_open(trail), stroke=mix(bg0, base, 0.4), width=s * 0.003))
        else:
            tris = [((x, y), (x + math.cos(a + i * math.tau / 5) * r, y + math.sin(a + i * math.tau / 5) * r),
                     (x + math.cos(a + (i + 0.5) * math.tau / 5) * r * 0.45, y + math.sin(a + (i + 0.5) * math.tau / 5) * r * 0.45)) for i in range(5)]
            tris += [((x, y), (x + math.cos(a + (i + 0.5) * math.tau / 5) * r * 0.45, y + math.sin(a + (i + 0.5) * math.tau / 5) * r * 0.45),
                      (x + math.cos(a + (i + 1) * math.tau / 5) * r, y + math.sin(a + (i + 1) * math.tau / 5) * r)) for i in range(5)]
            _facets(doc, tris, col)
    return doc, _bg("origami", f"Origami Paper {animal.title()} with Paper Planes",
                    [f"origami {animal}", "folded paper facets", "paper planes", "folded stars"],
                    ["origami", "paper craft", "folded paper", "geometric", animal, "polygonal", "japanese art", "creative", "minimal", "copy space"],
                    [base], bg0)


# ============================================================================== racing flags
def _wave_flag(doc, x0, y0, w, h, cols_n, rows_n, amp, phase, dark, light, a=0.0):
    """A checkered flag waving: a grid of quads displaced by a travelling sine, shaded by its slope."""
    def pt(i, j):
        u, v = i / cols_n, j / rows_n
        dy = math.sin(u * math.tau * 1.2 + phase) * amp * u
        px, py = x0 + u * w, y0 + v * h + dy
        ca, sa = math.cos(a), math.sin(a)
        return (x0 + (px - x0) * ca - (py - y0) * sa, y0 + (px - x0) * sa + (py - y0) * ca)
    for i in range(cols_n):
        slope = math.cos((i + 0.5) / cols_n * math.tau * 1.2 + phase)
        for j in range(rows_n):
            col = dark if (i + j) % 2 == 0 else light
            doc.add("Flags", Shape(polygon([pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]), fill=mix(col, "#808080", 0.12 * (1 - slope) / 2) if col == light else
                                   mix(col, "#555555", 0.25 * (1 + slope) / 2)))


def racing_flags(rng, W, H, pal):
    s = min(W, H)
    bg0, c1, c2 = rng.choice([("#C8102E", "#111111", "#F2C14E"), ("#111111", "#E10600", "#F5F5F5"), ("#F2C230", "#111111", "#E10600"), ("#0B1F3A", "#E10600", "#F5F5F5")])
    doc = Doc(W, H, bg0)
    for k in range(rng.randint(5, 8)):                             # diagonal speed stripes
        x = W * rng.uniform(-0.2, 1.0)
        w = W * rng.uniform(0.02, 0.08)
        col = rng.choice([c1, c2, mix(bg0, "#FFFFFF", 0.15), shade(bg0, -0.2)])
        doc.add("Speed", Shape(polygon([(x, H), (x + w, H), (x + w + H * 0.7, 0), (x + H * 0.7, 0)]), fill=col))
    layout = rng.choice(["crossed", "single", "pair"])
    dark, light = "#111111", "#F5F5F5"
    if layout == "crossed":
        for side in (-1, 1):
            px, py = W * 0.5 - side * W * 0.12, H * 0.9
            a = -math.pi / 2 + side * 0.5
            tx, ty = px + math.cos(a) * H * 0.75, py + math.sin(a) * H * 0.75
            doc.add("Poles", Shape(polygon([(px, py), (tx, ty)], closed=False), stroke="#C9CED6", width=s * 0.012, cap="round"))
            fw, fh = s * 0.42, s * 0.28
            if side < 0:
                _wave_flag(doc, tx, ty, -fw, fh, 10, 7, fh * 0.12, rng.uniform(0, 6), dark, light, a=0.25)
            else:
                _wave_flag(doc, tx, ty, fw, fh, 10, 7, fh * 0.12, rng.uniform(0, 6), dark, light, a=-0.25)
            doc.add("Poles", Shape(circle(tx, ty, s * 0.014), fill=c2))
    elif layout == "single":
        doc.add("Poles", Shape(rect(W * 0.08 - s * 0.008, H * 0.08, s * 0.016, H * 0.76), fill="#C9CED6"))
        doc.add("Poles", Shape(circle(W * 0.08, H * 0.08, s * 0.016), fill=c2))
        _wave_flag(doc, W * 0.08, H * 0.1, W * 0.8, H * 0.5, 16, 9, H * 0.08, rng.uniform(0, 6), dark, light)
    else:
        for k, (x, y) in enumerate(((W * 0.1, H * 0.1), (W * 0.55, H * 0.2))):
            doc.add("Poles", Shape(rect(x - s * 0.007, y - H * 0.02, s * 0.014, H * 0.84 - y), fill="#C9CED6"))
            doc.add("Poles", Shape(circle(x, y - H * 0.02, s * 0.014), fill=c2))
            _wave_flag(doc, x, y, W * 0.33, H * 0.36, 10, 8, H * 0.06, rng.uniform(0, 6) + k, dark, light)
    gy = H * 0.84                                                  # a finish line strip along the bottom
    k = H * 0.04
    for i in range(int(W / k) + 1):
        for j in range(2):
            doc.add("Finish", Shape(rect(i * k, gy + j * k, k, k), fill=dark if (i + j) % 2 == 0 else light))
    doc.add("Finish", Shape(rect(0, gy + 2 * k, W, H - gy - 2 * k), fill=shade(bg0, -0.35)))
    return doc, _info_sport("racing_flags", "Waving Checkered Racing Flags over Speed Stripes and a Finish Line",
                            ["checkered flags", "finish line", "speed stripes", "flag poles"],
                            ["racing", "motorsport", "checkered flag", "finish line", "race", "speed", "victory", "grand prix", "rally", "start"], [c1, c2], bg0)


def _info_sport(style, subject, motifs, tags, colors, bg):
    from .sports import _info
    return _info(style, subject, motifs, tags, colors, bg)


# ============================================================================== varsity patches
def _stitch_ring(doc, x, y, r, col, w):
    n = max(12, int(r / (w * 4)))
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 0.5) / n
        doc.add("Patches", Shape(polygon([(x + math.cos(a0) * r, y + math.sin(a0) * r), (x + math.cos(a1) * r, y + math.sin(a1) * r)], closed=False), stroke=col, width=w, cap="round"))


def varsity_patches(rng, W, H, pal):
    from . import fonts
    s = min(W, H)
    wool, felt, trim, cream = rng.choice([("#5A1E2E", "#C8102E", "#F2C14E", "#F4EAD5"), ("#14233F", "#F2C14E", "#C8102E", "#F4EAD5"),
                                          ("#1E3B2A", "#2E8B57", "#F4EAD5", "#F4EAD5"), ("#2B2B2B", "#E86A1A", "#F4EAD5", "#F4EAD5"),
                                          ("#3A1F5D", "#7B4FBF", "#F2C14E", "#F4EAD5")])
    doc = Doc(W, H, wool)
    for _ in range(600):                                           # wool speckle
        doc.add("Wool", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), s * 0.0016), fill=mix(wool, "#FFFFFF", rng.uniform(0.04, 0.1))))
    def chenille(txt, x, y, cap, ang=0.0):
        """Chenille letters: felt fill, a cream border and a trim-coloured outer edge."""
        sh, _w, _, _ = fonts.text("oswald", txt, x, y, cap, None, felt, keep_case=True)
        for col, wk in ((trim, 0.22), (cream, 0.13), (None, 0)):
            for g in sh:
                path = g.path.rotate(ang, x, y) if ang else g.path
                doc.add("Letters", Shape(path, fill=col or felt, stroke=col, width=cap * wk, join="round") if col else
                        Shape(path, fill=felt))

    def stitched_poly(pts, fill, edge, inset_pts=None):
        doc.add("Patches", Shape(polygon(pts), fill=edge))
        doc.add("Patches", Shape(polygon(inset_pts), fill=fill))
        ip = inset_pts + inset_pts[:1]
        for i in range(len(ip) - 1):                               # dashed stitching just inside the edge
            (x0, y0), (x1, y1) = ip[i], ip[i + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(2, int(L / (s * 0.018)))
            for j in range(n):
                t0, t1 = j / n + 0.15 / n, (j + 0.6) / n
                cx_, cy_ = sum(p[0] for p in inset_pts) / len(inset_pts), sum(p[1] for p in inset_pts) / len(inset_pts)
                f = 0.9
                doc.add("Patches", Shape(polygon([(cx_ + (x0 + (x1 - x0) * t0 - cx_) * f, cy_ + (y0 + (y1 - y0) * t0 - cy_) * f),
                                                  (cx_ + (x0 + (x1 - x0) * t1 - cx_) * f, cy_ + (y0 + (y1 - y0) * t1 - cy_) * f)], closed=False),
                                         stroke=edge, width=s * 0.004, cap="round"))

    def rot(pts, x, y, a):
        ca, sa = math.cos(a), math.sin(a)
        return [(x + (px - x) * ca - (py - y) * sa, y + (px - x) * sa + (py - y) * ca) for px, py in pts]
    # one big monogram letter in the middle, then a ring of patches packed round it
    big = rng.choice(list("ABCDEHKMRSTVW"))
    cx, cy = W / 2, H / 2
    chenille(big, cx, cy + s * 0.02, s * 0.5, rng.uniform(-0.08, 0.08))
    words = rng.sample(["VARSITY", "CHAMPS", "MVP", "TEAM", "GO TEAM", "SPIRIT", "LEAGUE", "WIN"], 2)
    year = str(rng.choice(range(1950, 2027)))
    kinds = ["number", "pennant", "pennant2", "year", "star", "lightning", "basketball", "baseball", "football", "soccer", "shield"]
    rng.shuffle(kinds)
    cols_n = 7 if W > H * 1.3 else 5
    rows_n = 4 if W > H * 1.3 else 6
    cw, ch = W / cols_n, H / rows_n
    r0 = min(cw, ch) * 0.4
    bw_, bh_ = s * 0.17 + r0, s * 0.28 + r0 * 0.6           # keep the patches clear of the big letter
    cells = [(i, j) for i in range(cols_n) for j in range(rows_n)
             if not (abs(cw * (i + 0.5) - cx) < bw_ and abs(ch * (j + 0.5) - cy) < bh_)]
    for (i, j), kind in zip(cells, kinds * 2):
        x = cw * (i + 0.5) + rng.uniform(-0.08, 0.08) * cw
        y = ch * (j + 0.5) + rng.uniform(-0.08, 0.08) * ch
        a = rng.uniform(-0.25, 0.25)
        r = r0 * rng.uniform(0.9, 1.1)
        if kind == "number":
            outer = rot([(x - r * 0.8, y - r), (x + r * 0.8, y - r), (x + r * 0.8, y + r), (x - r * 0.8, y + r)], x, y, a)
            inner = rot([(x - r * 0.7, y - r * 0.9), (x + r * 0.7, y - r * 0.9), (x + r * 0.7, y + r * 0.9), (x - r * 0.7, y + r * 0.9)], x, y, a)
            stitched_poly(outer, cream, trim, inner)
            sh, _w, _, _ = fonts.text("oswald", str(rng.randint(1, 99)), x, y, r * 1.1, r * 1.3, felt, keep_case=True)
            for g in sh:
                doc.add("Patches", Shape(g.path.rotate(a, x, y), fill=felt))
        elif kind in ("pennant", "pennant2"):
            w_ = r * 2.4
            outer = rot([(x - w_ / 2, y - r * 0.55), (x + w_ / 2, y), (x - w_ / 2, y + r * 0.55)], x, y, a)
            inner = rot([(x - w_ / 2 + r * 0.08, y - r * 0.45), (x + w_ / 2 - r * 0.25, y), (x - w_ / 2 + r * 0.08, y + r * 0.45)], x, y, a)
            stitched_poly(outer, felt, cream, inner)
            doc.add("Patches", Shape(polygon(rot([(x - w_ / 2 - r * 0.12, y - r * 0.6), (x - w_ / 2, y - r * 0.6), (x - w_ / 2, y + r * 0.6),
                                                  (x - w_ / 2 - r * 0.12, y + r * 0.6)], x, y, a)), fill=trim))
            word = words[0 if kind == "pennant" else 1]
            sh, _w, _, _ = fonts.text("oswald", word, x - w_ * 0.12, y, r * 0.26, w_ * 0.5, cream, keep_case=True)
            for g in sh:
                doc.add("Patches", Shape(g.path.rotate(a, x, y), fill=cream))
        elif kind == "year":
            doc.add("Patches", Shape(ellipse(x, y, r * 1.2, r * 0.75, a), fill=trim))
            doc.add("Patches", Shape(ellipse(x, y, r * 1.08, r * 0.64, a), fill=felt))
            sh, _w, _, _ = fonts.text("oswald", year, x, y, r * 0.55, r * 1.7, cream, keep_case=True)
            for g in sh:
                doc.add("Patches", Shape(g.path.rotate(a, x, y), fill=cream))
        elif kind == "shield":
            pts = [(x - r * 0.8, y - r * 0.9), (x + r * 0.8, y - r * 0.9), (x + r * 0.8, y + r * 0.1), (x, y + r), (x - r * 0.8, y + r * 0.1)]
            inn = [(x + (px - x) * 0.86, y + (py - y) * 0.86) for px, py in pts]
            stitched_poly(rot(pts, x, y, a), felt, trim, rot(inn, x, y, a))
            sh, _w, _, _ = fonts.text("oswald", big, x, y - r * 0.05, r * 0.9, None, cream, keep_case=True)
            for g in sh:
                doc.add("Patches", Shape(g.path.rotate(a, x, y), fill=cream))
        else:                                                      # round felt patches with stitched rings
            doc.add("Patches", Shape(circle(x, y, r), fill=trim))
            doc.add("Patches", Shape(circle(x, y, r * 0.88), fill=cream))
            _stitch_ring(doc, x, y, r * 0.8, trim, s * 0.004)
            if kind == "star":
                doc.add("Patches", Shape(star(x, y, r * 0.55, r * 0.23, 5, rot=-math.pi / 2 + a), fill=felt))
            elif kind == "lightning":
                doc.add("Patches", Shape(polygon(rot([(x + r * 0.1, y - r * 0.6), (x - r * 0.35, y + r * 0.05), (x - r * 0.02, y + r * 0.05),
                                                      (x - r * 0.15, y + r * 0.6), (x + r * 0.35, y - r * 0.1), (x + r * 0.03, y - r * 0.1)], x, y, a)),
                                         fill=felt))
            elif kind == "megaphone":
                doc.add("Patches", Shape(polygon(rot([(x - r * 0.5, y - r * 0.15), (x + r * 0.45, y - r * 0.5), (x + r * 0.45, y + r * 0.5),
                                                      (x - r * 0.5, y + r * 0.15)], x, y, a)), fill=felt))
                doc.add("Patches", Shape(polygon(rot([(x - r * 0.62, y - r * 0.15), (x - r * 0.5, y - r * 0.15), (x - r * 0.5, y + r * 0.15),
                                                      (x - r * 0.62, y + r * 0.15)], x, y, a)), fill=trim))
            else:
                from . import sports
                fn = {"basketball": sports.basketball, "baseball": sports.baseball, "football": sports.football, "soccer": sports.soccer}[kind]
                fn(doc, x, y, r * 0.58, rng.uniform(-0.3, 0.3))
    return doc, _info_sport("varsity_patches", "Varsity Chenille Letter Patches and Sport Ball Patches on Wool",
                            ["chenille letters", "felt patches", "stitched patches", "stars", "sport balls"],
                            ["varsity", "college", "letterman", "chenille", "patches", "retro", "athletic", "school spirit", "team", "vintage"],
                            [felt, trim], wool)



# ---------------------------------------------------------------- neo-brutalism: more layouts
_NB_BRIGHT = ["#FF6B9E", "#B8F25C", "#5CE1FF", "#FFB23F", "#A78BFA", "#FF5A4E", "#FFE14D", "#FF90E8", "#23A094", "#FFFFFF"]
_NB_BGS = ["#FFF4D6", "#F3EDFF", "#E9FBEF", "#FFE8E0", "#FDF6C3", "#C6F432", "#FF90E8", "#A0D8FF", "#FFC900", "#90A8ED", "#F4F4F0"]


def _nb_path(kind, x, y, r, a=0.0):
    """One bold sticker shape as a path, centred at x, y with radius r."""
    if kind == "circle":
        p = circle(x, y, r)
    elif kind == "star":
        p = star(x, y, r, r * 0.48, 5)
    elif kind == "burst":
        p = polygon([(x + math.cos(math.pi * i / 12) * r * (1 if i % 2 == 0 else 0.76), y + math.sin(math.pi * i / 12) * r * (1 if i % 2 == 0 else 0.76)) for i in range(24)])
    elif kind == "flower":
        p = smooth_closed([(x + math.cos(t) * r * (0.72 + 0.28 * math.cos(8 * t)), y + math.sin(t) * r * (0.72 + 0.28 * math.cos(8 * t)))
                           for t in [math.tau * i / 64 for i in range(64)]], 0.5)
    elif kind == "arch":
        p = Path()
        p.M(x - r * 0.75, y + r)
        p.L(x - r * 0.75, y - r * 0.25)
        arc(x, y - r * 0.25, r * 0.75, math.pi, math.tau, path=p, move=False)
        p.L(x + r * 0.75, y + r)
        p.Z()
    elif kind == "half":
        p = Path()
        p.M(x - r, y + r * 0.35)
        arc(x, y + r * 0.35, r, math.pi, math.tau, path=p, move=False)
        p.Z()
    elif kind == "heart":
        p = Path()
        p.M(x, y + r * 0.9)
        p.C(x - r * 0.25, y + r * 0.65, x - r, y + r * 0.2, x - r, y - r * 0.3)
        p.C(x - r, y - r * 0.85, x - r * 0.3, y - r * 1.0, x, y - r * 0.5)
        p.C(x + r * 0.3, y - r * 1.0, x + r, y - r * 0.85, x + r, y - r * 0.3)
        p.C(x + r, y + r * 0.2, x + r * 0.25, y + r * 0.65, x, y + r * 0.9)
        p.Z()
    elif kind == "plus":
        k = r * 0.36
        p = polygon([(x - k, y - r), (x + k, y - r), (x + k, y - k), (x + r, y - k), (x + r, y + k), (x + k, y + k), (x + k, y + r), (x - k, y + r),
                     (x - k, y + k), (x - r, y + k), (x - r, y - k), (x - k, y - k)])
    elif kind == "squircle":
        p = rounded_rect(x - r * 0.85, y - r * 0.85, r * 1.7, r * 1.7, r * 0.45)
    elif kind == "triangle":
        p = smooth_closed([(x, y - r), (x + r * 0.95, y + r * 0.7), (x - r * 0.95, y + r * 0.7)], 0.08)
    elif kind == "cursor":
        p = polygon([(x - r * 0.5, y - r), (x + r * 0.6, y + r * 0.15), (x + r * 0.05, y + r * 0.2), (x + r * 0.35, y + r * 0.85),
                     (x + r * 0.1, y + r * 0.95), (x - r * 0.2, y + r * 0.3), (x - r * 0.5, y + r * 0.6)])
    else:                                                          # pill
        p = rounded_rect(x - r, y - r * 0.42, r * 2, r * 0.84, r * 0.42)
    return p.rotate(a, x, y) if a else p


_NB_KINDS = ["circle", "star", "burst", "flower", "arch", "half", "heart", "plus", "squircle", "triangle", "pill"]


def _nb_draw(doc, layer, path, col, ink, lw, sh, face=None):
    doc.add(layer, Shape(path.translate(sh, sh), fill=ink))
    doc.add(layer, Shape(path, fill=col, stroke=ink, width=lw, join="round"))
    if face:                                                       # a simple smiley face on some circles and flowers
        x, y, r = face
        for ex in (-0.28, 0.28):
            doc.add(layer, Shape(ellipse(x + ex * r, y - r * 0.15, r * 0.08, r * 0.14), fill=ink))
        doc.add(layer, Shape(arc(x, y + r * 0.02, r * 0.42, 0.35, math.pi - 0.35), stroke=ink, width=lw, cap="round"))


def _nb_decor(doc, kind, x, y, r, col, ink, lw, rng):
    """A shape plus its inner detail (dots on a pill, a star inside a burst...)."""
    a = rng.uniform(-0.35, 0.35) if kind not in ("circle", "flower") else 0.0
    face = (x, y, r * 0.6) if kind in ("circle", "flower") and rng.random() < 0.35 else None
    _nb_draw(doc, "Stickers", _nb_path(kind, x, y, r, a), col, ink, lw, max(lw * 2.2, r * 0.1), face)
    if kind == "burst" and rng.random() < 0.6:
        doc.add("Stickers", Shape(star(x, y, r * 0.35, r * 0.11, 4), fill=ink))
    elif kind == "pill" and rng.random() < 0.6:
        for k in range(3):
            doc.add("Stickers", Shape(circle(x + (k - 1) * r * 0.3, y, r * 0.09).rotate(a, x, y), fill=ink))
    elif kind == "squircle" and rng.random() < 0.5:
        doc.add("Stickers", Shape(polygon([(x - r * 0.35, y + r * 0.35), (x + r * 0.35, y - r * 0.35)], closed=False).rotate(a, x, y), stroke=ink, width=lw * 1.3, cap="round"))
        doc.add("Stickers", Shape(polygon([(x - r * 0.05, y - r * 0.35), (x + r * 0.35, y - r * 0.35), (x + r * 0.35, y + r * 0.05)], closed=False).rotate(a, x, y),
                                  stroke=ink, width=lw * 1.3, cap="round", join="round"))


def _nb_zigzag(doc, x, y, w, h, ink, lw, n=7, smooth=False):
    pts = [(x + w * i / n, y + (h if i % 2 else -h)) for i in range(n + 1)]
    doc.add("Stickers", Shape(smooth_open(pts) if smooth else polygon(pts, closed=False), stroke=ink, width=lw * 1.6, cap="round", join="round"))


def _nb_frame(doc, rng, W, H, s, cols, ink, lw):
    """Stickers all round the edges, bleeding off the frame; the middle stays clear for copy."""
    placed = []
    for _ in range(400):
        if len(placed) >= 22:
            break
        t = rng.uniform(0, math.tau)
        d = rng.uniform(0.72, 1.0)
        x, y = W / 2 + math.cos(t) * W * 0.5 * d, H / 2 + math.sin(t) * H * 0.5 * d
        r = s * rng.uniform(0.06, 0.11)
        if all(math.hypot(x - a, y - b) > (r + c) * 1.05 for a, b, c in placed):
            placed.append((x, y, r))
    for i, (x, y, r) in enumerate(placed):
        _nb_decor(doc, rng.choice(_NB_KINDS), x, y, r, cols[i % len(cols)], ink, lw, rng)
    for _ in range(5):
        t = rng.uniform(0, math.tau)
        doc.add("Sparkles", Shape(star(W / 2 + math.cos(t) * W * 0.36, H / 2 + math.sin(t) * H * 0.34, s * 0.022, s * 0.006, 4), fill=ink))


def _nb_big(doc, rng, W, H, s, cols, ink, lw):
    """A few huge overlapping shapes bleeding off one side; the other side is copy space."""
    side = rng.choice([1, -1])
    kinds = rng.sample(["flower", "arch", "half", "star", "burst", "circle", "squircle", "heart"], 4)
    spots = [(0.76, 0.34, 0.25), (0.9, 0.8, 0.27), (0.6, 0.76, 0.16), (0.92, 0.1, 0.15)]
    for i, (kind, (u, v, rr)) in enumerate(zip(kinds, spots)):
        x = W * u if side > 0 else W * (1 - u)
        _nb_decor(doc, kind, x, H * v, s * rr, cols[i % len(cols)], ink, lw * 1.3, rng)
    zx = W * 0.47 if side > 0 else W * 0.33
    _nb_zigzag(doc, zx, H * 0.5, W * 0.2, H * 0.03, ink, lw, n=8, smooth=rng.random() < 0.5)
    for (u, v) in ((0.55, 0.2), (0.6, 0.92), (0.5, 0.75)):
        doc.add("Sparkles", Shape(star(W * u if side > 0 else W * (1 - u), H * v, s * 0.025, s * 0.007, 4), fill=ink))


def _nb_chat(doc, rng, W, H, s, cols, ink, lw):
    """Chat bubbles, a toggle, a search bar, a like button and a cursor on one side."""
    sh = s * 0.02
    side = rng.choice([1, -1])
    x0 = W * 0.5 if side > 0 else W * 0.05
    hw = W * 0.45
    for i, (u, v, w) in enumerate(((0.0, 0.1, 0.7), (0.28, 0.33, 0.62), (0.05, 0.56, 0.5))):   # three bubbles, one from the other side
        bx, by, bw, bh = x0 + hw * u, H * v, hw * w, H * 0.16
        right = i == 1
        p = rounded_rect(bx, by, bw, bh, bh * 0.35)
        tx = bx + (bw - bh * 0.4 if right else bh * 0.4)
        tail = polygon([(tx - bh * 0.15, by + bh - 2), (tx + bh * 0.15, by + bh - 2), (tx + (bh * 0.25 if right else -bh * 0.25), by + bh * 1.3)])
        _nb_draw(doc, "Blocks", tail, cols[i], ink, lw, sh)
        _nb_draw(doc, "Blocks", p, cols[i], ink, lw, sh)
        doc.add("Blocks", Shape(rect(tx - bh * 0.13, by + bh - lw * 2.5, bh * 0.26, lw * 2), fill=cols[i]))
        for k in range(2):
            doc.add("Blocks", Shape(rounded_rect(bx + bw * 0.08, by + bh * (0.28 + 0.26 * k), bw * (0.8 - 0.3 * k), bh * 0.15, bh * 0.075), fill=mix(cols[i], ink, 0.25)))
    ty = H * 0.84                                                  # toggle switch
    tw, th = hw * 0.26, H * 0.1
    tx = x0 + hw * 0.02
    _nb_draw(doc, "Stickers", rounded_rect(tx, ty - th / 2, tw, th, th / 2), cols[3], ink, lw, sh * 0.7)
    doc.add("Stickers", Shape(circle(tx + tw - th / 2, ty, th * 0.36), fill="#FFFFFF", stroke=ink, width=lw))
    sx, sw = x0 + hw * 0.34, hw * 0.5                              # search bar with magnifier
    _nb_draw(doc, "Stickers", rounded_rect(sx, ty - th / 2, sw, th, th / 2), "#FFFFFF", ink, lw, sh * 0.7)
    doc.add("Stickers", Shape(circle(sx + sw - th * 0.6, ty - th * 0.06, th * 0.2), stroke=ink, width=lw))
    doc.add("Stickers", Shape(polygon([(sx + sw - th * 0.46, ty + th * 0.08), (sx + sw - th * 0.3, ty + th * 0.24)], closed=False), stroke=ink, width=lw, cap="round"))
    doc.add("Stickers", Shape(rounded_rect(sx + th * 0.4, ty - th * 0.06, sw * 0.4, th * 0.12, th * 0.06), fill=mix("#FFFFFF", ink, 0.15)))
    hx, hy, hr = x0 + hw * 0.9, H * 0.18, s * 0.07                 # like button and cursor
    _nb_draw(doc, "Stickers", circle(hx, hy, hr), cols[4], ink, lw, sh * 0.7)
    doc.add("Stickers", Shape(_nb_path("heart", hx, hy, hr * 0.45), fill="#FFFFFF", stroke=ink, width=lw * 0.7))
    cx_, cy_ = x0 + hw * 0.92, H * 0.5
    _nb_draw(doc, "Stickers", _nb_path("cursor", cx_, cy_, s * 0.06, -0.2), "#FFFFFF", ink, lw, sh * 0.5)
    for (u, v) in ((0.82, 0.68), (0.97, 0.36), (0.62, 0.05)):
        doc.add("Sparkles", Shape(star(x0 + hw * u, H * v, s * 0.022, s * 0.006, 4), fill=ink))


def _nb_sheet(doc, rng, W, H, s, cols, ink, lw):
    """A full sticker sheet: a loose grid of mixed shapes, each nudged and tilted."""
    nx = rng.choice([6, 7])
    ny = max(3, round(nx * H / W))
    cw, ch = W / nx, H / ny
    k = 0
    for j in range(ny):
        for i in range(nx):
            if rng.random() < 0.12:
                continue
            x = (i + 0.5) * cw + rng.uniform(-0.12, 0.12) * cw
            y = (j + 0.5) * ch + rng.uniform(-0.12, 0.12) * ch
            _nb_decor(doc, rng.choice(_NB_KINDS), x, y, min(cw, ch) * rng.uniform(0.3, 0.38), cols[k % len(cols)], ink, lw, rng)
            k += 1


def neo_brutal(rng, W, H, pal):
    s = min(W, H)
    layout = rng.choice(["ui", "frame", "big", "chat", "sheet"])
    bg0 = rng.choice(_NB_BGS)
    cols = rng.sample([c for c in _NB_BRIGHT if c.lower() != bg0.lower()], 6)
    if layout == "ui":
        doc, cols, info = _neo_ui(rng, W, H, pal, bg0, cols)
        return doc, info
    ink = "#111111"
    doc = Doc(W, H, bg0)
    lw = s * 0.008
    if rng.random() < 0.5:                                         # dot grid or line grid behind
        step = s * 0.06
        if rng.random() < 0.6:
            for j in range(int(H / step) + 1):
                for i in range(int(W / step) + 1):
                    doc.add("Grid", Shape(circle(i * step, j * step, s * 0.0035), fill=mix(bg0, ink, 0.18)))
        else:
            for i in range(int(W / step) + 1):
                doc.add("Grid", Shape(rect(i * step, 0, s * 0.0015, H), fill=mix(bg0, ink, 0.12)))
            for j in range(int(H / step) + 1):
                doc.add("Grid", Shape(rect(0, j * step, W, s * 0.0015), fill=mix(bg0, ink, 0.12)))
    {"frame": _nb_frame, "big": _nb_big, "chat": _nb_chat, "sheet": _nb_sheet}[layout](doc, rng, W, H, s, cols, ink, lw)
    motifs = {"frame": ["sticker border", "bold shapes", "smiley flowers", "starbursts"], "big": ["giant bold shapes", "flower", "arch", "zigzag"],
              "chat": ["chat bubbles", "toggle switch", "search bar", "like button", "cursor"], "sheet": ["sticker sheet", "bold shapes", "starbursts", "hearts", "stars"]}[layout]
    copy = layout in ("frame", "big", "chat")
    return doc, _bg("neo_brutal", "Neo Brutalism Background with Bold Outlined Shapes and Hard Shadows", motifs,
                    ["neo brutalism", "brutalist", "bold", "web design", "ui", "trendy", "flat", "colorful", "outline", "banner", "modern",
                     "stickers", "y2k", "playful"] + (["copy space"] if copy else []), cols[:4], bg0)

MODERN = {"neo_brutal": ("Neo-brutalism blocks", neo_brutal), "origami": ("Origami paper animal", origami)}
SPORTS = {"racing_flags": ("Racing checkered flags", racing_flags), "varsity_patches": ("Varsity chenille patches", varsity_patches)}


# ---------------------------------------------------------------- neo-brutalism subjects: themed sticker icons
def _nbi(doc, kind, x, y, r, cols, ink, lw, rng, sh=None):
    """One themed icon in neo-brutal style: outlined parts, one hard shadow under the whole thing.
    Every icon fits roughly inside a circle of radius r around x, y."""
    from . import fonts
    sh = lw * 2.4 if sh is None else sh
    c0, c1, c2 = cols[0], cols[1], cols[2]
    parts = []                                                     # (path, fill) drawn in order; the first ones cast the shadow
    def P(path, col):
        parts.append((path, col))
    def line(pts, w=1.0):
        parts.append((("line", pts, w), None))
    def label(txt, cx, cy, cap, col):
        parts.append((("text", txt, cx, cy, cap, col), None))
    shadow_n = 1
    if kind == "coin":
        P(circle(x, y, r * 0.9), c0); P(circle(x, y, r * 0.66), mix(c0, "#FFFFFF", 0.35)); label("$", x, y, r * 0.75, ink)
    elif kind == "chart":
        P(rounded_rect(x - r * 0.95, y - r * 0.8, r * 1.9, r * 1.6, r * 0.15), "#FFFFFF")
        for i, hgt in enumerate((0.45, 0.8, 1.15)):
            P(rect(x - r * 0.65 + i * r * 0.48, y + r * 0.55 - r * hgt, r * 0.34, r * hgt), (c0, c1, c2)[i])
        line([(x - r * 0.7, y - r * 0.1), (x - r * 0.2, y - r * 0.35), (x + r * 0.15, y - r * 0.2), (x + r * 0.7, y - r * 0.65)], 1.2)
    elif kind == "wallet":
        P(rounded_rect(x - r * 0.95, y - r * 0.6, r * 1.9, r * 1.4, r * 0.18), c0)
        P(rounded_rect(x - r * 0.85, y - r * 0.85, r * 1.5, r * 0.45, r * 0.1), c1)
        P(rounded_rect(x + r * 0.35, y - r * 0.15, r * 0.7, r * 0.5, r * 0.15), mix(c0, "#FFFFFF", 0.4)); P(circle(x + r * 0.62, y + r * 0.1, r * 0.09), ink)
    elif kind == "card":
        P(rounded_rect(x - r, y - r * 0.62, r * 2, r * 1.24, r * 0.14), c0); P(rect(x - r, y - r * 0.32, r * 2, r * 0.25), ink)
        P(rounded_rect(x - r * 0.75, y + r * 0.05, r * 0.38, r * 0.28, r * 0.05), c1)
    elif kind == "laptop":
        P(rounded_rect(x - r * 0.8, y - r * 0.75, r * 1.6, r * 1.1, r * 0.1), c0)
        P(rounded_rect(x - r * 0.66, y - r * 0.62, r * 1.32, r * 0.84, r * 0.05), "#FFFFFF")
        P(polygon([(x - r * 1.0, y + r * 0.42), (x + r * 1.0, y + r * 0.42), (x + r * 0.88, y + r * 0.62), (x - r * 0.88, y + r * 0.62)]), c1)
        label("</>", x, y - r * 0.2, r * 0.38, ink)
        shadow_n = 3
    elif kind == "phone":
        P(rounded_rect(x - r * 0.52, y - r * 0.95, r * 1.04, r * 1.9, r * 0.2), c0)
        P(rounded_rect(x - r * 0.4, y - r * 0.78, r * 0.8, r * 1.4, r * 0.1), "#FFFFFF")
        P(rounded_rect(x - r * 0.15, y - r * 0.9, r * 0.3, r * 0.07, r * 0.035), ink)
        P(_nb_path("heart", x, y - r * 0.1, r * 0.25), c1)
    elif kind == "cloud":
        pts = []
        for (cx, cy, cr) in ((-0.45, 0.15, 0.42), (0.0, -0.2, 0.55), (0.48, 0.1, 0.45)):
            pass
        p = Path()
        p.M(x - r * 0.85, y + r * 0.5)
        arc(x - r * 0.5, y + r * 0.15, r * 0.45, math.pi * 0.75, math.pi * 1.6, path=p, move=False)
        arc(x, y - r * 0.15, r * 0.55, math.pi * 1.15, math.pi * 1.95, path=p, move=False)
        arc(x + r * 0.5, y + r * 0.18, r * 0.42, math.pi * 1.45, math.pi * 2.3, path=p, move=False)
        p.Z()
        P(p, c0)
        line([(x, y + r * 0.6), (x, y + r * 0.1)], 1.2); line([(x - r * 0.2, y + r * 0.3), (x, y + r * 0.1), (x + r * 0.2, y + r * 0.3)], 1.2)
    elif kind == "wifi":
        P(circle(x, y, r * 0.95), c0)
        for k in (0.62, 0.42, 0.22):
            parts.append((("arc", x, y + r * 0.35, r * k * 1.1), None))
        P(circle(x, y + r * 0.35, r * 0.09), ink)
    elif kind == "burger":
        P(smooth_closed([(x - r * 0.9, y - r * 0.15), (x - r * 0.7, y - r * 0.7), (x, y - r * 0.9), (x + r * 0.7, y - r * 0.7), (x + r * 0.9, y - r * 0.15)], 0.9), c0)
        P(rounded_rect(x - r * 0.95, y - r * 0.12, r * 1.9, r * 0.3, r * 0.12), "#7ED957")
        P(rounded_rect(x - r * 0.9, y + r * 0.12, r * 1.8, r * 0.32, r * 0.16), "#7A4A2A")
        P(rounded_rect(x - r * 0.88, y + r * 0.45, r * 1.76, r * 0.4, r * 0.18), c0)
        for (u, v) in ((-0.4, -0.5), (0.0, -0.62), (0.35, -0.45)):
            P(ellipse(x + u * r, y + v * r, r * 0.07, r * 0.04), "#FFF4D6")
    elif kind == "coffee":
        P(polygon([(x - r * 0.65, y - r * 0.4), (x + r * 0.55, y - r * 0.4), (x + r * 0.42, y + r * 0.85), (x - r * 0.52, y + r * 0.85)]), c0)
        P(rounded_rect(x - r * 0.75, y - r * 0.6, r * 1.4, r * 0.25, r * 0.08), c1)
        P(rect(x - r * 0.58, y + r * 0.0, r * 1.06, r * 0.35), "#FFFFFF")
        for dx in (-0.25, 0.15):
            parts.append((("wave", x + dx * r, y - r * 0.75, r), None))
    elif kind == "pizza":
        P(polygon([(x, y + r * 0.95), (x - r * 0.8, y - r * 0.6), (x + r * 0.8, y - r * 0.6)]), "#FFD166")
        P(rounded_rect(x - r * 0.9, y - r * 0.85, r * 1.8, r * 0.32, r * 0.16), "#E39B53")
        for (u, v) in ((-0.25, -0.25), (0.25, -0.2), (0.0, 0.3)):
            P(circle(x + u * r, y + v * r, r * 0.13), "#E4572E")
    elif kind == "donut":
        P(circle(x, y, r * 0.9), "#E8B27A")
        P(smooth_closed([(x + math.cos(t) * r * (0.72 + 0.06 * math.sin(7 * t)), y + math.sin(t) * r * (0.72 + 0.06 * math.sin(7 * t))) for t in [math.tau * i / 42 for i in range(42)]], 0.5), c0)
        P(circle(x, y, r * 0.27), "#FFFFFF")
        for i in range(8):
            a = math.tau * i / 8 + 0.3
            d = r * (0.45 if i % 2 else 0.55)
            P(rounded_rect(x + math.cos(a) * d - r * 0.07, y + math.sin(a) * d - r * 0.025, r * 0.14, r * 0.05, r * 0.025).rotate(a + 1, x + math.cos(a) * d, y + math.sin(a) * d), (c1, c2)[i % 2])
    elif kind == "vinyl":
        P(circle(x, y, r * 0.95), "#1E1E1E")
        for k in (0.75, 0.6):
            parts.append((("ring", x, y, r * k), None))
        P(circle(x, y, r * 0.35), c0); P(circle(x, y, r * 0.07), "#FFFFFF")
    elif kind == "headphones":
        parts.append((("band", x, y, r), None))
        P(rounded_rect(x - r * 0.95, y - r * 0.05, r * 0.42, r * 0.85, r * 0.18), c0)
        P(rounded_rect(x + r * 0.53, y - r * 0.05, r * 0.42, r * 0.85, r * 0.18), c0)
        shadow_n = 2
    elif kind == "note":
        P(ellipse(x - r * 0.35, y + r * 0.55, r * 0.35, r * 0.27, -0.35), c0)
        P(rect(x - r * 0.06, y - r * 0.85, r * 0.14, r * 1.4), ink)
        P(polygon([(x + r * 0.06, y - r * 0.85), (x + r * 0.7, y - r * 0.55), (x + r * 0.7, y - r * 0.2), (x + r * 0.06, y - r * 0.5)]), c1)
    elif kind == "mic":
        P(rounded_rect(x - r * 0.35, y - r * 0.95, r * 0.7, r * 1.1, r * 0.35), c0)
        for k in range(3):
            line([(x - r * 0.35, y - r * 0.55 + k * r * 0.2), (x + r * 0.35, y - r * 0.55 + k * r * 0.2)], 0.6)
        parts.append((("cup", x, y, r), None))
        P(rect(x - r * 0.05, y + r * 0.45, r * 0.1, r * 0.3), ink); P(rounded_rect(x - r * 0.35, y + r * 0.72, r * 0.7, r * 0.14, r * 0.07), c1)
    elif kind == "bag":
        parts.append((("handle", x, y - r * 0.35, r * 0.32), None))
        P(polygon([(x - r * 0.75, y - r * 0.35), (x + r * 0.75, y - r * 0.35), (x + r * 0.85, y + r * 0.9), (x - r * 0.85, y + r * 0.9)]), c0)
        P(_nb_path("star", x, y + r * 0.25, r * 0.3), c1)
    elif kind == "tag":
        P(polygon([(x - r * 0.95, y - r * 0.45), (x + r * 0.45, y - r * 0.45), (x + r * 0.95, y), (x + r * 0.45, y + r * 0.45), (x - r * 0.95, y + r * 0.45)]).rotate(-0.5, x, y), c0)
        P(circle(x + r * 0.45, y - r * 0.25, r * 0.1), "#FFFFFF"); label("%", x - r * 0.25, y + r * 0.12, r * 0.45, ink)
    elif kind == "cart":
        line([(x - r * 0.95, y - r * 0.75), (x - r * 0.65, y - r * 0.75), (x - r * 0.4, y + r * 0.35), (x + r * 0.7, y + r * 0.35)], 1.6)
        P(polygon([(x - r * 0.6, y - r * 0.5), (x + r * 0.9, y - r * 0.5), (x + r * 0.72, y + r * 0.18), (x - r * 0.45, y + r * 0.18)]), c0)
        P(circle(x - r * 0.25, y + r * 0.65, r * 0.15), c1); P(circle(x + r * 0.55, y + r * 0.65, r * 0.15), c1)
        shadow_n = 2
    elif kind == "gift":
        P(rect(x - r * 0.8, y - r * 0.2, r * 1.6, r * 1.05), c0); P(rect(x - r * 0.9, y - r * 0.5, r * 1.8, r * 0.35), c0)
        P(rect(x - r * 0.12, y - r * 0.5, r * 0.24, r * 1.35), c1)
        for side in (-1, 1):
            P(ellipse(x + side * r * 0.28, y - r * 0.7, r * 0.28, r * 0.17, side * 0.4), c1)
        shadow_n = 2
    elif kind == "plane":
        body = polygon([(x - r * 0.95, y + r * 0.05), (x + r * 0.75, y - r * 0.12), (x + r * 0.98, y), (x + r * 0.75, y + r * 0.12), (x - r * 0.95, y + r * 0.15)])
        P(polygon([(x - r * 0.05, y - r * 0.05), (x - r * 0.45, y - r * 0.85), (x - r * 0.2, y - r * 0.85), (x + r * 0.35, y - r * 0.05)]), c1)
        P(polygon([(x - r * 0.05, y + r * 0.1), (x - r * 0.45, y + r * 0.85), (x - r * 0.2, y + r * 0.85), (x + r * 0.35, y + r * 0.1)]), c1)
        P(body.rotate(0, x, y), c0)
        P(polygon([(x - r * 0.9, y + r * 0.05), (x - r * 1.0, y - r * 0.4), (x - r * 0.78, y - r * 0.4), (x - r * 0.62, y + r * 0.0)]), c1)
        shadow_n = 3
    elif kind == "suitcase":
        parts.append((("handle", x, y - r * 0.5, r * 0.25), None))
        P(rounded_rect(x - r * 0.85, y - r * 0.5, r * 1.7, r * 1.3, r * 0.15), c0)
        for u in (-0.4, 0.4):
            P(rect(x + u * r - r * 0.08, y - r * 0.5, r * 0.16, r * 1.3), c1)
    elif kind == "pin":
        P(smooth_closed([(x, y + r * 0.95), (x - r * 0.45, y + r * 0.2), (x - r * 0.65, y - r * 0.3), (x - r * 0.45, y - r * 0.8), (x, y - r * 0.95),
                         (x + r * 0.45, y - r * 0.8), (x + r * 0.65, y - r * 0.3), (x + r * 0.45, y + r * 0.2)], 0.3), c0)
        P(circle(x, y - r * 0.3, r * 0.25), "#FFFFFF")
    elif kind == "globe":
        P(circle(x, y, r * 0.9), c0)
        P(ellipse(x, y, r * 0.38, r * 0.9), None); line([(x - r * 0.9, y), (x + r * 0.9, y)])
        line([(x - r * 0.75, y - r * 0.45), (x + r * 0.75, y - r * 0.45)]); line([(x - r * 0.75, y + r * 0.45), (x + r * 0.75, y + r * 0.45)])
    elif kind == "camera":
        P(rounded_rect(x - r * 0.95, y - r * 0.5, r * 1.9, r * 1.3, r * 0.2), c0); P(rounded_rect(x - r * 0.35, y - r * 0.75, r * 0.7, r * 0.3, r * 0.08), c0)
        P(circle(x, y + r * 0.15, r * 0.45), "#FFFFFF"); P(circle(x, y + r * 0.15, r * 0.25), c1)
        shadow_n = 2
    elif kind == "dumbbell":
        P(rounded_rect(x - r * 0.6, y - r * 0.1, r * 1.2, r * 0.2, r * 0.08), "#C9CED6")
        for side in (-1, 1):
            P(rounded_rect(x + side * r * 0.75 - r * 0.15, y - r * 0.55, r * 0.3, r * 1.1, r * 0.1), c0)
            P(rounded_rect(x + side * r * 0.98 - r * 0.08, y - r * 0.32, r * 0.16, r * 0.64, r * 0.06), c0)
        shadow_n = 5
    elif kind == "kettlebell":
        parts.append((("handle", x, y - r * 0.2, r * 0.42), None))
        P(smooth_closed([(x - r * 0.8, y + r * 0.2), (x - r * 0.55, y - r * 0.35), (x, y - r * 0.45), (x + r * 0.55, y - r * 0.35), (x + r * 0.8, y + r * 0.2),
                         (x + r * 0.6, y + r * 0.85), (x - r * 0.6, y + r * 0.85)], 0.9), c0)
        label("16", x, y + r * 0.25, r * 0.4, ink)
    elif kind == "bottle":
        P(rounded_rect(x - r * 0.4, y - r * 0.55, r * 0.8, r * 1.5, r * 0.2), c0); P(rounded_rect(x - r * 0.22, y - r * 0.85, r * 0.44, r * 0.35, r * 0.08), c1)
        P(rect(x - r * 0.4, y - r * 0.05, r * 0.8, r * 0.4), "#FFFFFF")
    elif kind == "stopwatch":
        P(rect(x - r * 0.12, y - r * 0.95, r * 0.24, r * 0.2), c1); P(circle(x, y + r * 0.1, r * 0.82), c0); P(circle(x, y + r * 0.1, r * 0.62), "#FFFFFF")
        line([(x, y + r * 0.1), (x, y - r * 0.32)], 1.3); line([(x, y + r * 0.1), (x + r * 0.28, y + r * 0.25)], 1.3)
    elif kind == "book":
        P(polygon([(x, y - r * 0.6), (x - r * 0.95, y - r * 0.8), (x - r * 0.95, y + r * 0.7), (x, y + r * 0.9)]), c0)
        P(polygon([(x, y - r * 0.6), (x + r * 0.95, y - r * 0.8), (x + r * 0.95, y + r * 0.7), (x, y + r * 0.9)]), c1)
        for k in range(3):
            line([(x - r * 0.75, y - r * (0.35 - 0.25 * k)), (x - r * 0.2, y - r * (0.25 - 0.25 * k))], 0.7)
        shadow_n = 2
    elif kind == "pencil":
        P(polygon([(x - r * 0.95, y + r * 0.95), (x - r * 0.8, y + r * 0.5), (x + r * 0.55, y - r * 0.85), (x + r * 0.85, y - r * 0.55), (x - r * 0.5, y + r * 0.8)]), c0)
        P(polygon([(x - r * 0.95, y + r * 0.95), (x - r * 0.8, y + r * 0.5), (x - r * 0.5, y + r * 0.8)]), "#F4D7A8")
        P(polygon([(x + r * 0.55, y - r * 0.85), (x + r * 0.85, y - r * 0.55), (x + r * 0.95, y - r * 0.65), (x + r * 0.65, y - r * 0.95)]), c1)
    elif kind == "gradcap":
        P(polygon([(x - r * 0.55, y - r * 0.05), (x + r * 0.55, y - r * 0.05), (x + r * 0.5, y + r * 0.55), (x - r * 0.5, y + r * 0.55)]), c0)
        P(polygon([(x, y - r * 0.75), (x + r, y - r * 0.25), (x, y + r * 0.2), (x - r, y - r * 0.25)]), c0)
        line([(x + r * 0.55, y - r * 0.2), (x + r * 0.7, y + r * 0.55)], 1.1); P(circle(x + r * 0.7, y + r * 0.6, r * 0.1), c1)
        shadow_n = 2
    elif kind == "bulb":
        P(smooth_closed([(x - r * 0.3, y + r * 0.35), (x - r * 0.65, y - r * 0.2), (x - r * 0.5, y - r * 0.75), (x, y - r * 0.95), (x + r * 0.5, y - r * 0.75),
                         (x + r * 0.65, y - r * 0.2), (x + r * 0.3, y + r * 0.35)], 0.9), c0)
        P(rounded_rect(x - r * 0.3, y + r * 0.35, r * 0.6, r * 0.45, r * 0.1), "#C9CED6")
        for k in range(2):
            line([(x - r * 0.3, y + r * (0.5 + 0.15 * k)), (x + r * 0.3, y + r * (0.5 + 0.15 * k))], 0.7)
    elif kind == "bell":
        P(smooth_closed([(x - r * 0.75, y + r * 0.45), (x - r * 0.55, y - r * 0.4), (x, y - r * 0.8), (x + r * 0.55, y - r * 0.4), (x + r * 0.75, y + r * 0.45)], 0.9), c0)
        P(rounded_rect(x - r * 0.85, y + r * 0.4, r * 1.7, r * 0.2, r * 0.1), c0); P(circle(x, y + r * 0.75, r * 0.15), c1)
        P(circle(x + r * 0.6, y - r * 0.6, r * 0.25), "#FF5A4E")
    elif kind == "play":
        P(rounded_rect(x - r * 0.95, y - r * 0.68, r * 1.9, r * 1.36, r * 0.35), c0)
        P(smooth_closed([(x - r * 0.25, y - r * 0.38), (x + r * 0.42, y), (x - r * 0.25, y + r * 0.38)], 0.1), "#FFFFFF")
    elif kind == "chat":
        P(rounded_rect(x - r * 0.95, y - r * 0.75, r * 1.9, r * 1.2, r * 0.3), c0)
        P(polygon([(x - r * 0.45, y + r * 0.4), (x - r * 0.1, y + r * 0.4), (x - r * 0.5, y + r * 0.85)]), c0)
        for k in range(3):
            P(circle(x - r * 0.4 + k * r * 0.4, y - r * 0.15, r * 0.1), ink)
        shadow_n = 2
    else:
        P(_nb_path(kind if kind in _NB_KINDS else "circle", x, y, r * 0.9), c0)

    def geom(item):
        if isinstance(item, Path):
            return item
        return None
    # shadow under the body parts
    for path, col in parts[:shadow_n]:
        if isinstance(path, Path):
            doc.add("Stickers", Shape(path.translate(sh, sh), fill=ink))
    for path, col in parts:
        if isinstance(path, Path):
            if col is None:
                doc.add("Stickers", Shape(path, stroke=ink, width=lw))
            else:
                doc.add("Stickers", Shape(path, fill=col, stroke=ink, width=lw, join="round"))
            continue
        tag = path[0]
        if tag == "line":
            doc.add("Stickers", Shape(polygon(path[1], closed=False), stroke=ink, width=lw * path[2], cap="round", join="round"))
        elif tag == "text":
            _, txt, cx, cy, cap, col = path
            for g in fonts.text("montserrat_bold", txt, cx, cy, cap, None, col, keep_case=True)[0]:
                doc.add("Stickers", g)
        elif tag == "arc":
            _, cx, cy, rr = path
            doc.add("Stickers", Shape(arc(cx, cy, rr, math.pi * 1.25, math.pi * 1.75), stroke=ink, width=lw * 1.3, cap="round"))
        elif tag == "ring":
            _, cx, cy, rr = path
            doc.add("Stickers", Shape(circle(cx, cy, rr), stroke="#555555", width=lw * 0.5))
        elif tag == "wave":
            _, cx, cy, rr = path
            doc.add("Stickers", Shape(smooth_open([(cx + math.sin(i) * rr * 0.06, cy - i * rr * 0.07) for i in range(5)]), stroke=ink, width=lw * 0.9, cap="round"))
        elif tag == "band":
            _, cx, cy, rr = path
            doc.add("Stickers", Shape(arc(cx, cy + rr * 0.05, rr * 0.75, math.pi, math.tau), stroke=ink, width=lw * 3.2, cap="round"))
            doc.add("Stickers", Shape(arc(cx, cy + rr * 0.05, rr * 0.75, math.pi, math.tau), stroke=cols[1], width=lw * 1.4, cap="round"))
        elif tag == "handle":
            _, cx, cy, rr = path
            doc.add("Stickers", Shape(arc(cx, cy, rr, math.pi, math.tau), stroke=ink, width=lw * 2.4, cap="round"))
        elif tag == "cup":
            _, cx, cy, rr = path
            doc.add("Stickers", Shape(arc(cx, cy - rr * 0.2, rr * 0.55, 0.15, math.pi - 0.15), stroke=ink, width=lw * 1.2, cap="round"))


NB_THEMES = {
    "finance": (["coin", "chart", "wallet", "card"], ["finance", "money", "fintech", "banking", "investment", "business"]),
    "tech": (["laptop", "phone", "cloud", "wifi"], ["technology", "digital", "gadgets", "internet", "app", "software"]),
    "food": (["burger", "coffee", "pizza", "donut"], ["food", "fast food", "cafe", "snacks", "restaurant", "menu"]),
    "music": (["vinyl", "headphones", "note", "mic"], ["music", "audio", "podcast", "playlist", "sound", "party"]),
    "shopping": (["bag", "tag", "cart", "gift"], ["shopping", "sale", "ecommerce", "discount", "retail", "store"]),
    "travel": (["plane", "suitcase", "pin", "globe", "camera"], ["travel", "vacation", "tourism", "trip", "adventure", "holiday"]),
    "fitness": (["dumbbell", "kettlebell", "bottle", "stopwatch"], ["fitness", "gym", "workout", "sport", "training", "health"]),
    "school": (["book", "pencil", "gradcap", "bulb"], ["education", "school", "learning", "study", "back to school", "ideas"]),
    "social": (["phone", "bell", "play", "chat", "camera"], ["social media", "influencer", "content", "notification", "video", "marketing"]),
}


def neo_brutal_subjects(rng, W, H, pal):
    s = min(W, H)
    theme = rng.choice(list(NB_THEMES))
    icons, tags = NB_THEMES[theme]
    bg0 = rng.choice(_NB_BGS)
    palette = [c for c in _NB_BRIGHT if c.lower() != bg0.lower() and c != "#FFFFFF"]
    ink = "#111111"
    doc = Doc(W, H, bg0)
    lw = s * 0.008
    if rng.random() < 0.6:
        step = s * 0.06
        for j in range(int(H / step) + 1):
            for i in range(int(W / step) + 1):
                doc.add("Grid", Shape(circle(i * step, j * step, s * 0.0035), fill=mix(bg0, ink, 0.18)))
    cols3 = lambda: rng.sample(palette, 3)
    layout = rng.choice(["hero", "sheet", "frame", "row"])
    if layout == "hero":                                           # one big icon, smaller icons and shapes around it, copy space on the other side
        side = rng.choice([1, -1])
        X = lambda u: W * u if side > 0 else W * (1 - u)
        big = rng.choice(icons)
        doc.add("Stickers", Shape(_nb_path("burst" if rng.random() < 0.5 else "circle", X(0.72), H * 0.5, s * 0.42), fill=mix(bg0, "#FFFFFF", 0.35),
                                  stroke=ink, width=lw))
        _nbi(doc, big, X(0.72), H * 0.5, s * 0.27, cols3(), ink, lw * 1.3, rng, sh=lw * 3.2)
        others = [k for k in icons if k != big]
        for (u, v, rr), k in zip(((0.5, 0.2, 0.085), (0.9, 0.18, 0.08), (0.91, 0.82, 0.09), (0.52, 0.82, 0.08)), others + others):
            _nbi(doc, k, X(u), H * v, s * rr, cols3(), ink, lw, rng)
        for (u, v) in ((0.6, 0.5), (0.86, 0.06), (0.83, 0.95)):
            doc.add("Sparkles", Shape(star(X(u), H * v, s * 0.025, s * 0.007, 4), fill=ink))
    elif layout == "sheet":                                        # grid of icons mixed with plain shapes
        nx = rng.choice([5, 6])
        ny = max(3, round(nx * H / W))
        cw, ch = W / nx, H / ny
        for j in range(ny):
            for i in range(nx):
                x = (i + 0.5) * cw + rng.uniform(-0.08, 0.08) * cw
                y = (j + 0.5) * ch + rng.uniform(-0.08, 0.08) * ch
                r = min(cw, ch) * 0.33
                if (i + j) % 3 == 2:
                    _nb_decor(doc, rng.choice(["star", "burst", "heart", "flower", "plus", "circle"]), x, y, r * 0.75, rng.choice(palette), ink, lw, rng)
                else:
                    _nbi(doc, icons[(i + j * nx) % len(icons)], x, y, r, cols3(), ink, lw, rng)
    elif layout == "frame":                                        # icons around the edge, clear middle
        placed = []
        for _ in range(500):
            if len(placed) >= 18:
                break
            t = rng.uniform(0, math.tau)
            d = rng.uniform(0.72, 0.92)
            x, y = W / 2 + math.cos(t) * W * 0.5 * d, H / 2 + math.sin(t) * H * 0.5 * d
            r = s * rng.uniform(0.07, 0.1)
            if all(math.hypot(x - a, y - b) > (r + c) * 1.15 for a, b, c in placed):
                placed.append((x, y, r))
        for i, (x, y, r) in enumerate(placed):
            if i % 3 == 2:
                _nb_decor(doc, rng.choice(["star", "burst", "heart", "flower", "plus"]), x, y, r * 0.75, rng.choice(palette), ink, lw, rng)
            else:
                _nbi(doc, icons[i % len(icons)], x, y, r, cols3(), ink, lw, rng)
    else:                                                          # a row of icon cards along the bottom, banner space on top
        n = len(icons)
        cw = W * 0.82 / n
        for i, k in enumerate(icons):
            x = W * 0.09 + cw * (i + 0.5)
            y = H * 0.62
            col = rng.choice(palette)
            doc.add("Blocks", Shape(rounded_rect(x - cw * 0.42 + lw * 3, y - cw * 0.42 + lw * 3, cw * 0.84, cw * 0.84, s * 0.03), fill=ink))
            doc.add("Blocks", Shape(rounded_rect(x - cw * 0.42, y - cw * 0.42, cw * 0.84, cw * 0.84, s * 0.03), fill=col, stroke=ink, width=lw))
            _nbi(doc, k, x, y, cw * 0.27, cols3(), ink, lw, rng)
        bw = W * 0.5                                               # a blank title bar for copy
        doc.add("Blocks", Shape(rounded_rect(W / 2 - bw / 2 + lw * 3, H * 0.12 + lw * 3, bw, H * 0.16, H * 0.08), fill=ink))
        doc.add("Blocks", Shape(rounded_rect(W / 2 - bw / 2, H * 0.12, bw, H * 0.16, H * 0.08), fill="#FFFFFF", stroke=ink, width=lw))
        for (u, v) in ((0.2, 0.18), (0.8, 0.22), (0.5, 0.95)):
            doc.add("Sparkles", Shape(star(W * u, H * v, s * 0.025, s * 0.007, 4), fill=ink))
    return doc, _bg("neo_brutal_subjects", f"Neo Brutalism {theme.title()} Background with Bold Outlined Icons and Hard Shadows",
                    [f"{theme} icons", "neo brutalism stickers", "bold outlines", "hard shadows"],
                    ["neo brutalism", "brutalist", "bold", "flat", "colorful", "outline", "stickers", "trendy", "icons", "banner"] + tags
                    + (["copy space"] if layout in ("hero", "frame", "row") else []), palette[:4], bg0)


MODERN["neo_brutal_subjects"] = ("Neo-brutalism subjects (finance, tech, food, music...)", neo_brutal_subjects)
