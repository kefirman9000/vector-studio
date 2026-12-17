"""Music notes pack: a clip-art set of notes and signs, a heart made of notes, a tree with notes for leaves, rainbow
music-note borders, sheet-music page borders (top and bottom staves) and notes on a flowing stave over paint splashes."""
import math

from .core import Doc, Shape, Path, rect, polygon, circle, ellipse, smooth_open, smooth_closed, mix, shade

RAINBOW = ["#E53935", "#FB8C00", "#FDD835", "#43A047", "#1E88E5", "#5E35B1", "#D81B60"]


def glyph(doc, layer, kind, x, y, s, col):
    """One music symbol; (x, y) is the note head (or the sign's centre); s = head width."""
    lw = s * 0.13
    stem = s * 2.7
    hollow = kind in ("half", "whole")
    def head(hx, hy):
        if hollow:                                            # an open head: a thick ring
            doc.add(layer, Shape(ellipse(hx, hy, s * 0.43, s * 0.29, -0.4), stroke=col, width=s * 0.16))
        else:
            doc.add(layer, Shape(ellipse(hx, hy, s * 0.5, s * 0.36, -0.4), fill=col))
    def stem_up(hx, hy, top=None):
        top = hy - stem if top is None else top
        doc.add(layer, Shape(rect(hx + s * 0.38, top, lw, hy - top - s * 0.05), fill=col))
        return hx + s * 0.38 + lw / 2, top
    def flag(sx, sy, k=0):
        y0 = sy + k * s * 0.55
        doc.add(layer, Shape(smooth_closed([(sx - lw / 2, y0), (sx + s * 0.75, y0 + stem * 0.38), (sx + s * 0.55, y0 + stem * 0.62),
                                            (sx + s * 0.45, y0 + stem * 0.42), (sx - lw / 2, y0 + stem * 0.3)], 0.6), fill=col))
    if kind == "whole":
        doc.add(layer, Shape(ellipse(x, y, s * 0.62, s * 0.4, 0), stroke=col, width=s * 0.18))
    elif kind == "half":
        head(x, y)
        stem_up(x, y)
    elif kind == "quarter":
        head(x, y)
        stem_up(x, y)
    elif kind == "eighth":
        head(x, y)
        flag(*stem_up(x, y))
    elif kind == "sixteenth":
        head(x, y)
        sx, sy = stem_up(x, y)
        flag(sx, sy)
        flag(sx, sy, 1)
    elif kind in ("beam2", "beam16"):                        # two (or two double-beamed) notes joined by a beam
        x2, y2 = x + s * 1.9, y - s * 0.5
        head(x, y)
        head(x2, y2)
        top = min(y, y2) - stem
        a = stem_up(x, y, top + s * 0.25)
        b = stem_up(x2, y2, top - s * 0.25)
        for k in range(2 if kind == "beam16" else 1):
            off = k * s * 0.5
            doc.add(layer, Shape(polygon([(a[0] - lw / 2, a[1] + off), (b[0] + lw / 2, b[1] + off), (b[0] + lw / 2, b[1] + off + s * 0.32),
                                          (a[0] - lw / 2, a[1] + off + s * 0.32)]), fill=col))
    elif kind == "sharp":
        for dx in (-0.25, 0.25):
            doc.add(layer, Shape(rect(x + dx * s - lw / 2, y - s * 1.2, lw, s * 2.4), fill=col))
        for dy in (-0.4, 0.4):
            doc.add(layer, Shape(polygon([(x - s * 0.65, y + dy * s + s * 0.18), (x + s * 0.65, y + dy * s - s * 0.12), (x + s * 0.65, y + dy * s + s * 0.12),
                                          (x - s * 0.65, y + dy * s + s * 0.42)]), fill=col))
    elif kind == "flat":
        doc.add(layer, Shape(rect(x - s * 0.35, y - s * 1.7, lw, s * 2.2), fill=col))
        doc.add(layer, Shape(smooth_closed([(x - s * 0.3, y + s * 0.5), (x - s * 0.3, y - s * 0.1), (x + s * 0.2, y - s * 0.3), (x + s * 0.45, y - s * 0.05),
                                            (x + s * 0.1, y + s * 0.3)], 0.6), stroke=col, width=s * 0.14))
    else:                                                     # natural
        doc.add(layer, Shape(rect(x - s * 0.3, y - s * 1.3, lw, s * 1.7), fill=col))
        doc.add(layer, Shape(rect(x + s * 0.25, y - s * 0.5, lw, s * 1.7), fill=col))
        for dy in (-0.35, 0.3):
            doc.add(layer, Shape(polygon([(x - s * 0.3, y + dy * s), (x + s * 0.38, y + dy * s - s * 0.18), (x + s * 0.38, y + dy * s + s * 0.08),
                                          (x - s * 0.3, y + dy * s + s * 0.26)]), fill=col))


NOTES = ["quarter", "eighth", "sixteenth", "beam2", "beam16", "half"]
ALL = NOTES + ["whole", "sharp", "flat", "natural"]


def _staff(doc, y0, gap, W, col, lw, wave=0.0, ph=0.0, x0=-0.02, x1=1.02):
    ys = []
    for k in range(5):
        pts = [(W * (x0 + (x1 - x0) * i / 40), y0 + k * gap + math.sin(i / 40 * math.tau * 1.1 + ph) * wave) for i in range(41)]
        doc.add("Staff", Shape(smooth_open(pts), stroke=col, width=lw))
        ys.append(pts)
    return lambda x, k: y0 + k * gap + math.sin(((x / W) - x0) / (x1 - x0) * math.tau * 1.1 + ph) * wave


def music_notes_pack(rng, W, H, pal):
    s = min(W, H)
    kind = rng.choice(["set", "heart", "tree", "border", "sheet", "splash"])
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#FBF6EC", "#F4F1EA"]) if kind != "splash" or rng.random() < 0.7 else "#14141C"
    ink = "#111111" if bg != "#14141C" else "#F5F5F5"
    doc = Doc(W, H, bg)
    if kind == "set":                                         # a clip-art collection, in black or in colours
        colorful = rng.random() < 0.5
        items = ALL[:] + rng.sample(NOTES, 2)
        rng.shuffle(items)
        cols_n, rows_n = 6, 2
        cw, ch = W / cols_n, H / rows_n
        g = s * 0.07
        for i, k in enumerate(items[:cols_n * rows_n]):
            span = {"beam2": 2.3, "beam16": 2.3, "eighth": 1.25, "sixteenth": 1.25}.get(k, 0.9)   # the symbol's width in head widths
            x = (i % cols_n + 0.5) * cw - (span / 2 - 0.45) * g
            y = (i // cols_n + 0.68) * ch
            glyph(doc, "Notes", k, x, y, g, RAINBOW[i % len(RAINBOW)] if colorful else ink)
        what = "Set of Music Notes and Signs"
    elif kind == "heart":                                     # notes along and inside a heart
        cx, cy, size = W / 2, H * 0.47, s * 0.82
        pts = []
        for t in [math.tau * i / 44 for i in range(44)]:
            x = cx + 16 * math.sin(t) ** 3 * size / 32
            y = cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) - 2.5) * size / 32
            pts.append((x, y))
        colorful = rng.random() < 0.5
        for i, (x, y) in enumerate(pts):
            glyph(doc, "Notes", rng.choice(NOTES[:3] + ["sharp", "flat"]), x - s * 0.01, y + s * 0.03, s * 0.028,
                  RAINBOW[i % len(RAINBOW)] if colorful else ink)
        glyph(doc, "Notes", "beam16", cx - s * 0.06, cy + s * 0.15, s * 0.06, "#E53935" if not colorful else ink)
        what = "Heart Made of Music Notes"
    elif kind == "tree":                                      # a swirly tree whose leaves are notes
        bark = rng.choice([ink, "#5D4037"])
        base = (W / 2, H * 0.98)
        doc.add("Tree", Shape(polygon([(W / 2 - s * 0.05, H), (W / 2 + s * 0.05, H), (W / 2 + s * 0.02, H * 0.55), (W / 2 - s * 0.02, H * 0.55)]), fill=bark))
        tips = []
        for side in (-1, 1):
            for k, (ty, L, ang) in enumerate(((0.62, 0.32, 0.85), (0.56, 0.28, 0.5), (0.52, 0.22, 0.18))):
                a = -math.pi / 2 + side * ang
                x0, y0 = W / 2, H * ty
                pts = [(x0 + math.cos(a) * s * L * q + math.sin(q * 4) * s * 0.02 * side, y0 + math.sin(a) * s * L * q) for q in (0, 0.33, 0.66, 1.0)]
                pts.append((pts[-1][0] + side * s * 0.05, pts[-1][1] - s * 0.03))   # a little curl at the tip
                doc.add("Tree", Shape(smooth_open(pts), stroke=bark, width=s * (0.022 - 0.005 * k), cap="round"))
                tips.append(pts[-1])
        colorful = rng.random() < 0.6
        placed = []
        for _ in range(900):
            if len(placed) >= 46:
                break
            tx, ty = rng.choice(tips)
            x, y = tx + rng.gauss(0, s * 0.09), ty + rng.gauss(0, s * 0.07)
            if not (W * 0.05 < x < W * 0.95 and H * 0.05 < y < H * 0.75) or any(math.hypot(x - a, y - b) < s * 0.06 for a, b in placed):
                continue
            placed.append((x, y))
            glyph(doc, "Notes", rng.choice(NOTES), x, y + s * 0.03, s * rng.uniform(0.022, 0.032), rng.choice(RAINBOW) if colorful else ink)
        what = "Tree with Music Notes"
    elif kind == "border":                                    # rainbow note borders top and bottom, room for text between
        gap = s * 0.03
        for yb in (H * 0.08, H * 0.92 - gap * 4):
            f = _staff(doc, yb, gap, W, mix(ink, bg, 0.4), s * 0.002)
            n = 14
            for i in range(n):
                x = W * (i + 0.5) / n
                k = rng.choice(["quarter", "eighth", "half", "sixteenth"])
                glyph(doc, "Notes", k, x, f(x, rng.choice([1, 2, 3, 4])), gap * 1.05, RAINBOW[i % len(RAINBOW)])
        what = "Rainbow Music Notes Border"
    elif kind == "sheet":                                     # sheet-music page border, staves along the top and bottom
        doc.add("Paper", Shape(rect(W * 0.03, H * 0.04, W * 0.94, H * 0.92), fill="#FFFDF6", stroke=mix(ink, bg, 0.75), width=s * 0.002))
        gap = s * 0.018
        for yb in (H * 0.1, H * 0.1 + gap * 8, H * 0.9 - gap * 12, H * 0.9 - gap * 4):
            f = _staff(doc, yb, gap, W, ink, s * 0.0015, x0=0.06, x1=0.94)
            for bar in range(1, 4):
                xb = W * (0.06 + 0.88 * bar / 4)
                doc.add("Staff", Shape(rect(xb, yb, s * 0.0018, gap * 4), fill=ink))
            x = W * 0.1
            while x < W * 0.92:
                k = rng.choice(["quarter", "eighth", "half", "beam2", "quarter"])
                glyph(doc, "Notes", k, x, f(x, rng.choice([1, 1.5, 2, 2.5, 3, 3.5, 4])), gap * 1.0, ink)
                x += gap * (4.5 if k == "beam2" else 2.8)
        what = "Sheet Music Page Border"
    else:                                                     # notes on a flowing stave over colourful paint splashes
        for _ in range(rng.randint(5, 8)):
            cx, cy, r = rng.uniform(0.1, 0.9) * W, rng.uniform(0.25, 0.75) * H, s * rng.uniform(0.08, 0.18)
            col = rng.choice(RAINBOW)
            pts = [(cx + math.cos(t) * r * rng.uniform(0.75, 1.15), cy + math.sin(t) * r * rng.uniform(0.75, 1.15)) for t in [math.tau * i / 14 for i in range(14)]]
            doc.add("Splash", Shape(smooth_closed(pts, 0.5), fill=mix(col, bg, 0.25)))
            for _ in range(rng.randint(5, 10)):
                a, d = rng.uniform(0, math.tau), r * rng.uniform(1.2, 1.9)
                doc.add("Splash", Shape(circle(cx + math.cos(a) * d, cy + math.sin(a) * d, r * rng.uniform(0.04, 0.14)), fill=mix(col, bg, 0.25)))
        gap = s * 0.026
        f = _staff(doc, H * 0.42, gap, W, ink, s * 0.0022, wave=H * 0.08, ph=rng.uniform(0, 6))
        n = 16
        for i in range(n):
            x = W * (i + 0.5) / n
            glyph(doc, "Notes", rng.choice(NOTES), x, f(x, rng.choice([1, 2, 3, 4])), gap * 1.05, ink)
        what = "Music Notes on a Stave with Colorful Paint Splashes"
    return doc, {"kind": "background", "style": "music_notes_pack", "subject": what,
                 "motifs": ["music notes", what.lower(), "treble", "melody", "musical symbols"],
                 "tags": ["music", "music notes", "musical", "melody", "song", "sound", "notes", "symbol", "concert", "sheet music", "vector",
                          "isolated"], "colors": RAINBOW[:3], "bg": bg, "size_class": "large_digital", "adobe_category": 9,
                 "ss_categories": ["Arts", "Objects"]}


STYLES = {"music_notes_pack": "Music notes pack (note set, heart, tree, rainbow border, sheet border, splashes)"}
GENERATORS = {"music_notes_pack": music_notes_pack}
