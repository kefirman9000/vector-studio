"""Trending element sets: design-element formats that sell steadily on the stock sites. All drawn from scratch with
simple geometry, not copies of any contributor's work:
  boho_prints  - three mid-century boho wall-art prints side by side: moon phases, sun, rainbow arches, organic shapes
  sparkles     - a sheet of doodle sparkles, twinkling stars and shining bursts, in ink on white or gold on black
  ribbons      - a set of flat ribbon banners: straight and arched, with folded swallowtail ends
  fireworks    - a set of firework pictograms: peony, ring, willow, starburst and crackle bursts
  deco_fans    - a seamless art deco fan pattern in gold line on a deep colour
"""
import math

from .core import Doc, Shape, circle, rect, polygon, smooth_open, star

STYLES = {
    "boho_prints": "Mid-century boho wall art prints (set of three)",
    "sparkles": "Doodle sparkles and twinkling stars set",
    "ribbons": "Flat ribbon banners set",
    "fireworks": "Firework bursts set",
    "deco_fans": "Art deco fan seamless pattern",
}

BOHO = [  # bg, then shape colours (light to dark)
    ["#F4EBDD", "#E3B58C", "#C9714B", "#7C8A6E", "#3D2B1F"],
    ["#F2E6D8", "#E8C07D", "#B5543C", "#A3A88E", "#4A3426"],
    ["#EFE4D6", "#D9A38B", "#A64B2A", "#6B7F6A", "#2F2A26"],
    ["#F5EFE6", "#EBC9A9", "#D08C60", "#8F9779", "#5C3D2E"],
    ["#EDE3D3", "#C9B79C", "#B8653D", "#526B5C", "#33261D"],
    ["#F6EDE3", "#F0B9A6", "#C1666B", "#D4A373", "#4B3832"],
]
SPARK = [  # bg, ink, accent
    ["#FFFFFF", "#111111", "#111111"],
    ["#111111", "#D4AF37", "#F3D98B"],
    ["#0E1A2B", "#F5D06F", "#FFFFFF"],
    ["#FFF8EC", "#2B2118", "#E0A458"],
]
RIBBON = [
    ["#E63946", "#F4A261", "#2A9D8F", "#457B9D", "#8E44AD", "#F6BD60"],
    ["#FF5A5F", "#FFB400", "#00A699", "#3D5A80", "#9B5DE5", "#F15BB5"],
    ["#D62828", "#F77F00", "#FCBF49", "#2A9D8F", "#1D3557", "#6A4C93"],
]
FIRE_BG = ["#0B1026", "#121212", "#1B1035", "#0D1B2A"]
FIRE = [["#FF4D6D", "#FFD166", "#06D6A0", "#4CC9F0", "#F72585", "#FFFFFF"],
        ["#FFBE0B", "#FB5607", "#FF006E", "#8338EC", "#3A86FF", "#FFFFFF"],
        ["#F9C74F", "#F94144", "#90BE6D", "#43AA8B", "#F8961E", "#FFFFFF"]]
DECO = [  # bg, line, fan fill
    ["#0F3D3E", "#D4AF37", "#0F3D3E"],
    ["#111111", "#C9A227", "#1A1A1A"],
    ["#1B2A41", "#E0B96A", "#1B2A41"],
    ["#3B1F2B", "#DDB76A", "#3B1F2B"],
    ["#F3ECDD", "#B08D3C", "#F3ECDD"],
]

SUBJECTS = {
    "boho_prints": ("Set Of Mid Century Modern Boho Wall Art Prints With Moon Phases, Sun And Rainbow",
                    ["boho", "mid century", "wall art", "moon phases", "minimalist", "printable", "earth tones",
                     "aesthetic", "home decor", "rainbow"]),
    "sparkles": ("Set Of Doodle Sparkles, Twinkling Stars And Shining Bursts",
                 ["sparkle", "stars", "twinkle", "shine", "doodle", "burst", "magic", "glitter", "design elements"]),
    "ribbons": ("Set Of Flat Colorful Ribbon Banners",
                ["ribbon", "banner", "label", "tape", "title", "flat design", "badge", "sale", "design elements"]),
    "fireworks": ("Set Of Colorful Firework Bursts For Celebration And New Year",
                  ["fireworks", "celebration", "new year", "festive", "party", "burst", "holiday", "4th of july"]),
    "deco_fans": ("Art Deco Fan Seamless Pattern In Gold Line",
                  ["art deco", "seamless pattern", "fan", "gold", "geometric", "luxury", "1920s", "gatsby",
                   "wallpaper", "elegant"]),
}


def _info(style, colors, bg, size_class="design_elements", extra=None):
    title, tags = SUBJECTS[style]
    d = {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
         "tags": tags + ["vector illustration", "set", "isolated", "trendy", "graphic design"],
         "colors": colors, "bg": bg, "size_class": size_class, "adobe_category": 8,
         "ss_categories": ["Backgrounds/Textures", "Objects"],
         "themed": True, "noun": ""}            # an element set, not a background: no "Background" on the title
    if extra:
        d.update(extra)
    return d


def _arc(cx, cy, rx, ry, a0, a1, n=48):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


# ---------------------------------------------------------------- boho prints
def _moon(doc, cx, cy, r, phase, lit, dark, outline=None):
    """One moon: the dark disc, then the lit part bounded by the limb and the terminator.
    phase -1..1: -1 new, 0 half (right lit), 1 full."""
    doc.add("Art", Shape(circle(cx, cy, r), fill=dark))
    if phase > -0.98:
        k = -phase   # terminator x-scale: +1 at new (sits on the right limb), -1 at full (left limb)
        pts = _arc(cx, cy, r, r, -math.pi / 2, math.pi / 2, 40)
        pts += [(cx + k * r * math.cos(a), cy + r * math.sin(a))
                for a in [math.pi / 2 - math.pi * i / 40 for i in range(41)]]
        doc.add("Art", Shape(polygon(pts), fill=lit))
    if outline:
        doc.add("Art", Shape(circle(cx, cy, r), stroke=outline, width=r * 0.04))


def _panel(doc, rng, x, y, w, h, pal, kind):
    bg, c1, c2, c3, ink = pal
    cx = x + w / 2
    s = w
    if kind == "moons":
        _moon(doc, cx, y + h * 0.5, s * 0.26, 1.0, c1, c1)
        n = 5
        for i in range(n):
            ph = -0.85 + 1.7 * i / (n - 1)
            _moon(doc, x + w * (0.14 + 0.72 * i / (n - 1)), y + h * 0.84, s * 0.055, ph, ink, c1)
        for i, (a, b) in enumerate([(0.18, 0.2), (0.8, 0.16), (0.3, 0.68), (0.74, 0.7)]):
            doc.add("Art", Shape(star(x + w * a, y + h * b, s * 0.03, s * 0.009, 4), fill=ink))
    elif kind == "sun":
        r = s * 0.24
        sy = y + h * 0.56
        rays = 13
        for i in range(rays):
            a = math.pi + math.pi * (i + 0.5) / rays
            doc.add("Art", Shape(polygon([(cx + math.cos(a) * r * 1.22, sy + math.sin(a) * r * 1.22),
                                          (cx + math.cos(a) * r * 1.62, sy + math.sin(a) * r * 1.62)], closed=False),
                                 stroke=c2, width=s * 0.014, cap="round"))
        doc.add("Art", Shape(polygon(_arc(cx, sy, r, r, math.pi, math.tau)), fill=c2))
        for j in range(4):
            yy = sy + s * 0.07 + j * s * 0.07
            pts = [(x + w * 0.12 + w * 0.76 * t / 40, yy + math.sin(t / 40 * math.tau * 2.5) * s * 0.015) for t in range(41)]
            doc.add("Art", Shape(smooth_open(pts), stroke=[c3, c1, ink, c3][j], width=s * 0.024, cap="round"))
    elif kind == "rainbow":
        base = y + h * 0.7
        cols = [c2, c1, c3, ink] if rng.random() < 0.5 else [c3, c2, c1]
        bw = s * 0.07
        r0 = s * 0.33
        for i, c in enumerate(cols):
            r = r0 - i * bw * 1.05
            if r < bw:
                break
            doc.add("Art", Shape(polygon(_arc(cx, base, r - bw / 2, r - bw / 2, math.pi, math.tau), closed=False),
                                 stroke=c, width=bw, cap="butt"))
        doc.add("Art", Shape(circle(x + w * 0.76, y + h * 0.24, s * 0.06), fill=c2))
        doc.add("Art", Shape(polygon([(x + w * 0.2, y + h * 0.84), (x + w * 0.8, y + h * 0.84)], closed=False),
                             stroke=ink, width=s * 0.006, cap="round"))
    elif kind == "arch":
        aw, ah = w * 0.5, h * 0.56
        ax, ay = cx - aw / 2, y + h * 0.2
        pts = _arc(cx, ay + aw / 2, aw / 2, aw / 2, math.pi, math.tau) + [(ax + aw, ay + ah), (ax, ay + ah)]
        doc.add("Art", Shape(polygon(pts), fill=c1))
        doc.add("Art", Shape(circle(cx, ay + aw * 0.55, aw * 0.22), fill=c2))
        blob = [(cx + math.cos(a) * aw * (0.55 + 0.08 * math.sin(3 * a + 1)), y + h * 0.8 + math.sin(a) * aw * 0.16)
                for a in [math.tau * i / 60 for i in range(60)]]
        doc.add("Art", Shape(polygon(blob), fill=c3))
        doc.add("Art", Shape(polygon([(x + w * 0.18, y + h * 0.88), (x + w * 0.82, y + h * 0.88)], closed=False),
                             stroke=ink, width=s * 0.008, cap="round"))
    elif kind == "organic":
        for i, (bx, by, br, c) in enumerate([(0.38, 0.4, 0.2, c1), (0.62, 0.6, 0.17, c3), (0.45, 0.72, 0.09, c2)]):
            ph = rng.uniform(0, 6)
            pts = [(x + w * bx + math.cos(a) * s * br * (1 + 0.12 * math.sin(2 * a + ph)),
                    y + h * by + math.sin(a) * s * br * (1 + 0.1 * math.cos(3 * a + ph)))
                   for a in [math.tau * j / 72 for j in range(72)]]
            doc.add("Art", Shape(polygon(pts), fill=c))
        pts = [(x + w * (0.2 + 0.6 * t / 40), y + h * 0.3 + math.sin(t / 40 * math.tau * 1.3) * h * 0.12 + t / 40 * h * 0.4)
               for t in range(41)]
        doc.add("Art", Shape(smooth_open(pts), stroke=ink, width=s * 0.008, cap="round"))
        for i in range(9):
            doc.add("Art", Shape(circle(x + w * (0.66 + (i % 3) * 0.05), y + h * (0.2 + (i // 3) * 0.05), s * 0.008), fill=ink))
    elif kind == "hills":
        doc.add("Art", Shape(circle(cx + w * 0.12, y + h * 0.36, s * 0.13), fill=c2))
        for j, c in enumerate([c1, c3, ink]):
            top = y + h * (0.52 + j * 0.1)
            ph = rng.uniform(0, 6)
            pts = [(x + w * t / 40, top + math.sin(t / 40 * math.pi * 1.4 + ph) * h * 0.05) for t in range(41)]
            pts += [(x + w, y + h * 0.9), (x, y + h * 0.9)]
            doc.add("Art", Shape(polygon(pts), fill=c))


def boho_prints(rng, W, H, pal=None):
    p = rng.choice(BOHO)
    doc = Doc(W, H, p[0])
    gap = W * 0.04
    pw = (W - gap * 4) / 3
    ph = min(H * 0.84, pw * 1.4)
    py = (H - ph) / 2
    kinds = ["moons", "sun", "rainbow", "arch", "organic", "hills"]
    rng.shuffle(kinds)
    if "moons" not in kinds[:3] and rng.random() < 0.6:
        kinds[0] = "moons"
    paper = "#FFFDF8" if p[0] != "#FFFDF8" else "#FFFFFF"
    for i in range(3):
        x = gap + i * (pw + gap)
        doc.add("Frames", Shape(rect(x + W * 0.006, py + W * 0.008, pw, ph), fill=_shade(p[0], 0.88)))
        doc.add("Frames", Shape(rect(x, py, pw, ph), fill=paper))
        m = pw * 0.07
        doc.add("Frames", Shape(rect(x + m, py + m, pw - 2 * m, ph - 2 * m), fill=p[0]))
        _panel(doc, rng, x + m, py + m, pw - 2 * m, ph - 2 * m, p, kinds[i])
    return doc, _info("boho_prints", p[1:], p[0], "large_digital")


def _shade(hx, f):
    r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


# ---------------------------------------------------------------- sparkles
def _sparkle(cx, cy, r, w=0.16, n=4, rot=0.0):
    """A sparkle with concave sides (each side bows in towards the centre)."""
    pts = []
    for i in range(n):
        a0 = rot + math.tau * i / n - math.pi / 2
        a1 = a0 + math.tau / n
        tip0 = (cx + math.cos(a0) * r, cy + math.sin(a0) * r)
        tip1 = (cx + math.cos(a1) * r, cy + math.sin(a1) * r)
        mid = (cx + math.cos((a0 + a1) / 2) * r * w, cy + math.sin((a0 + a1) / 2) * r * w)
        for t in [j / 12 for j in range(12)]:   # quadratic bezier tip0 -> mid -> tip1, pulled in
            q = ((1 - t) ** 2 * tip0[0] + 2 * (1 - t) * t * mid[0] + t * t * tip1[0],
                 (1 - t) ** 2 * tip0[1] + 2 * (1 - t) * t * mid[1] + t * t * tip1[1])
            pts.append(q)
    return polygon(pts)


def sparkles(rng, W, H, pal=None):
    bg, ink, acc = rng.choice(SPARK)
    doc = Doc(W, H, bg)
    cols, rows = 4, 3
    cw, ch = W / cols, H / rows
    kinds = ["spark", "spark_line", "cluster", "twinkle", "burst", "star5", "star_line", "shine", "spark8", "dots_ring",
             "spark_outline", "comet"]
    rng.shuffle(kinds)
    for idx in range(cols * rows):
        kind = kinds[idx % len(kinds)]
        cx, cy = (idx % cols + 0.5) * cw, (idx // cols + 0.5) * ch
        s = min(cw, ch) * 0.36
        lw = s * 0.05
        col = ink if rng.random() < 0.7 else acc
        if kind == "spark":
            doc.add("Art", Shape(_sparkle(cx, cy, s, 0.14), fill=col))
        elif kind == "spark8":
            doc.add("Art", Shape(_sparkle(cx, cy, s * 0.6, 0.2, 4, math.pi / 4), fill=col))
            doc.add("Art", Shape(_sparkle(cx, cy, s, 0.12, 4), fill=col))
        elif kind == "spark_outline":
            doc.add("Art", Shape(_sparkle(cx, cy, s, 0.16), stroke=col, width=lw, join="round"))
            doc.add("Art", Shape(_sparkle(cx, cy, s * 0.35, 0.16), fill=col))
        elif kind == "spark_line":
            doc.add("Art", Shape(_sparkle(cx, cy, s, 0.14), stroke=col, width=lw, join="round"))
        elif kind == "cluster":
            doc.add("Art", Shape(_sparkle(cx - s * 0.15, cy + s * 0.1, s * 0.75, 0.14), fill=col))
            doc.add("Art", Shape(_sparkle(cx + s * 0.6, cy - s * 0.55, s * 0.38, 0.14), fill=col))
            doc.add("Art", Shape(_sparkle(cx + s * 0.65, cy + s * 0.55, s * 0.22, 0.14), fill=acc))
        elif kind == "twinkle":
            doc.add("Art", Shape(_sparkle(cx, cy, s * 0.6, 0.14), fill=col))
            for i in range(8):
                a = math.tau * i / 8 + math.pi / 8
                r0, r1 = s * 0.72, s * (0.95 if i % 2 else 1.05)
                doc.add("Art", Shape(polygon([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                                              (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], closed=False),
                                     stroke=col, width=lw, cap="round"))
        elif kind == "burst":
            for i in range(12):
                a = math.tau * i / 12
                r0, r1 = s * 0.35, s * (1.0 if i % 2 == 0 else 0.7)
                doc.add("Art", Shape(polygon([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                                              (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], closed=False),
                                     stroke=col, width=lw * 1.1, cap="round"))
        elif kind == "star5":
            doc.add("Art", Shape(star(cx, cy, s * 0.9, s * 0.4, 5), fill=col, stroke=col, width=lw * 1.4, join="round"))
        elif kind == "star_line":
            doc.add("Art", Shape(star(cx, cy, s * 0.9, s * 0.42, 5), stroke=col, width=lw, join="round"))
            for (dx, dy, rr) in [(0.85, -0.7, 0.2), (-0.85, 0.65, 0.14)]:
                doc.add("Art", Shape(_sparkle(cx + s * dx, cy + s * dy, s * rr, 0.14), fill=col))
        elif kind == "shine":
            doc.add("Art", Shape(circle(cx, cy, s * 0.28), fill=col))
            for i in range(10):
                a = math.tau * i / 10
                doc.add("Art", Shape(polygon([(cx + math.cos(a) * s * 0.45, cy + math.sin(a) * s * 0.45),
                                              (cx + math.cos(a) * s * 0.85, cy + math.sin(a) * s * 0.85)], closed=False),
                                     stroke=col, width=lw, cap="round"))
        elif kind == "dots_ring":
            doc.add("Art", Shape(_sparkle(cx, cy, s * 0.55, 0.14), fill=col))
            for i in range(10):
                a = math.tau * i / 10
                doc.add("Art", Shape(circle(cx + math.cos(a) * s * 0.85, cy + math.sin(a) * s * 0.85, s * (0.05 if i % 2 else 0.08)), fill=col))
        elif kind == "comet":
            doc.add("Art", Shape(_sparkle(cx + s * 0.45, cy - s * 0.4, s * 0.5, 0.14), fill=col))
            for j, off in enumerate((-0.12, 0.0, 0.12)):
                pts = [(cx + s * 0.2 - t * s * 1.2 + off * s, cy - s * 0.15 + t * s * 1.0 + off * s) for t in (0.0, 0.5 + 0.2 * (j == 1))]
                doc.add("Art", Shape(polygon(pts, closed=False), stroke=col, width=lw, cap="round"))
    return doc, _info("sparkles", [ink, acc], bg)


# ---------------------------------------------------------------- ribbons
def _bend(pts, cx, cy, hw, amt):
    return [(x, y + amt * ((x - cx) / hw) ** 2) for x, y in pts]


def _dense(pts, n=24):
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        for i in range(n):
            out.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
    return out


def _ribbon(doc, cx, cy, w, h, col, bend, style):
    dark = _shade(col, 0.68)
    darker = _shade(col, 0.5)
    hw = w / 2
    tail = h * 0.9
    drop = h * 0.32
    B = lambda pts: polygon(_bend(_dense(pts), cx, cy, hw + tail, bend))
    # the two tails behind: lower, with a swallowtail notch
    for sgn in (-1, 1):
        x0 = cx + sgn * (hw - h * 0.35)
        x1 = cx + sgn * (hw + tail)
        y0, y1 = cy - h / 2 + drop, cy + h / 2 + drop
        notch = (x1 - sgn * h * 0.35, (y0 + y1) / 2) if style != "flat_end" else (x1, (y0 + y1) / 2)
        pts = [(x0, y0), (x1, y0), notch, (x1, y1), (x0, y1)]
        doc.add("Ribbons", Shape(B(pts), fill=dark))
        # the fold: a small dark triangle where the band turns back
        fx = cx + sgn * hw
        doc.add("Ribbons", Shape(B([(fx, cy + h / 2), (fx - sgn * h * 0.35, y1), (fx - sgn * h * 0.35, cy + h / 2)]), fill=darker))
    doc.add("Ribbons", Shape(B([(cx - hw, cy - h / 2), (cx + hw, cy - h / 2), (cx + hw, cy + h / 2), (cx - hw, cy + h / 2)]), fill=col))
    if style == "stitched":
        for yy in (cy - h * 0.32, cy + h * 0.32):
            pts = _bend([(cx - hw * 0.94 + i * hw * 1.88 / 60, yy) for i in range(61)], cx, cy, hw + tail, bend)
            for i in range(0, 60, 2):
                doc.add("Ribbons", Shape(polygon(pts[i:i + 2], closed=False), stroke="#FFFFFF", width=h * 0.03, cap="round"))
    elif style == "shine":
        pts = [(cx - hw, cy - h / 2), (cx + hw, cy - h / 2), (cx + hw, cy - h * 0.25), (cx - hw, cy - h * 0.25)]
        doc.add("Ribbons", Shape(B(pts), fill=_mix(col, "#FFFFFF", 0.22)))


def _mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(int(x + (y - x) * t) for x, y in zip(pa, pb))


def ribbons(rng, W, H, pal=None):
    cols = list(rng.choice(RIBBON))
    rng.shuffle(cols)
    bg = rng.choice(["#FFFFFF", "#FAF7F2", "#F4F6F8"])
    doc = Doc(W, H, bg)
    nx, ny = 2, 3
    cw, ch = W / nx, H / ny
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        w = cw * 0.56
        h = min(ch * 0.3, w * 0.22)
        bend = [0, -h * 0.9, h * 0.0, -h * 1.4, -h * 0.6, 0][i] * rng.uniform(0.8, 1.2)
        _ribbon(doc, cx, cy - h * 0.1, w, h, cols[i % len(cols)], bend, rng.choice(["plain", "stitched", "shine", "flat_end"]))
    return doc, _info("ribbons", cols, bg)


# ---------------------------------------------------------------- fireworks
def fireworks(rng, W, H, pal=None):
    bg = rng.choice(FIRE_BG)
    cols = rng.choice(FIRE)
    doc = Doc(W, H, bg)
    nx, ny = 3, 2
    cw, ch = W / nx, H / ny
    kinds = ["peony", "ring", "willow", "starburst", "crackle", "double"]
    rng.shuffle(kinds)
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        r = min(cw, ch) * 0.4
        c1, c2 = rng.sample(cols[:5], 2)
        lw = r * 0.03
        kind = kinds[i]
        if kind in ("peony", "double"):
            n = 24
            for j in range(n):
                a = math.tau * j / n
                r0, r1 = r * 0.22, r * (0.86 if j % 2 else 0.72)
                doc.add("Art", Shape(polygon([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                                              (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], closed=False),
                                     stroke=c1, width=lw, cap="round"))
                doc.add("Art", Shape(circle(cx + math.cos(a) * (r1 + r * 0.06), cy + math.sin(a) * (r1 + r * 0.06), lw * 1.2), fill=c1))
            if kind == "double":
                for j in range(12):
                    a = math.tau * j / 12 + 0.13
                    doc.add("Art", Shape(polygon([(cx + math.cos(a) * r * 0.1, cy + math.sin(a) * r * 0.1),
                                                  (cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42)], closed=False),
                                         stroke=c2, width=lw * 1.2, cap="round"))
            doc.add("Art", Shape(circle(cx, cy, r * 0.06), fill=cols[5]))
        elif kind == "ring":
            for ring, (rr, n, c) in enumerate([(0.9, 28, c1), (0.62, 20, c2), (0.36, 12, c1)]):
                for j in range(n):
                    a = math.tau * j / n + ring * 0.2
                    doc.add("Art", Shape(circle(cx + math.cos(a) * r * rr, cy + math.sin(a) * r * rr, r * (0.04 - ring * 0.006)), fill=c))
            doc.add("Art", Shape(_sparkle(cx, cy, r * 0.16, 0.14), fill=cols[5]))
        elif kind == "willow":
            n = 16
            for j in range(n):
                a = math.tau * j / n
                pts = []
                for t in range(13):
                    tt = t / 12
                    pts.append((cx + math.cos(a) * r * 0.75 * tt, cy - r * 0.15 + math.sin(a) * r * 0.75 * tt + (tt ** 2) * r * 0.35))
                doc.add("Art", Shape(smooth_open(pts), stroke=c1, width=lw, cap="round"))
                end = pts[-1]
                doc.add("Art", Shape(circle(end[0], end[1], lw * 1.3), fill=c2))
        elif kind == "starburst":
            doc.add("Art", Shape(star(cx, cy, r * 0.9, r * 0.32, 12), stroke=c1, width=lw, join="round"))
            doc.add("Art", Shape(star(cx, cy, r * 0.5, r * 0.2, 8, -math.pi / 2 + math.pi / 8), fill=c2))
            doc.add("Art", Shape(circle(cx, cy, r * 0.08), fill=cols[5]))
        elif kind == "crackle":
            for j in range(26):
                a = rng.uniform(0, math.tau)
                d = r * rng.uniform(0.25, 0.9)
                s = r * rng.uniform(0.06, 0.13)
                doc.add("Art", Shape(_sparkle(cx + math.cos(a) * d, cy + math.sin(a) * d, s, 0.14), fill=rng.choice([c1, c2, cols[5]])))
            doc.add("Art", Shape(_sparkle(cx, cy, r * 0.24, 0.14), fill=c1))
    return doc, _info("fireworks", cols[:5], bg)


# ---------------------------------------------------------------- art deco fans (seamless)
def deco_fans(rng, W, H, pal=None):
    bg, line, fill = rng.choice(DECO)
    doc = Doc(W, H, bg)
    ncol = rng.choice([6, 8, 10])
    fw = W / ncol
    rows = max(2, round(H / (fw * 0.5)))
    if rows % 2:
        rows += 1                                 # an even row count so the half-step offset lines up top and bottom
    fh = H / rows
    rx, ry = fw / 2, fh * 2 * 0.5 * 2          # each fan is as tall as two rows
    lw = fw * rng.choice([0.012, 0.016])
    arcs = rng.choice([3, 4, 5])
    spokes = rng.choice([0, 7, 9])
    # draw from the top row down (and one row past each edge) so each row's fans overlap the row above, as scales do
    for r in range(-2, rows + 2):
        off = (r % 2) * fw / 2
        by = (r + 1) * fh
        for c in range(-1, ncol + 1):
            cx = c * fw + off + fw / 2
            # a full circle, so the next row (half a step across) covers its lower half and only the fan shows
            outer = _arc(cx, by, rx, ry * 0.5, 0, math.tau, 72)[:-1]
            doc.add("Pattern", Shape(polygon(outer), fill=fill, stroke=line, width=lw, join="round"))
            for k in range(1, arcs):
                f = 1 - k / arcs
                doc.add("Pattern", Shape(polygon(_arc(cx, by, rx * f, ry * 0.5 * f, math.pi, math.tau, 32), closed=False),
                                         stroke=line, width=lw, cap="butt"))
            if spokes:
                inner = 1 / arcs
                for k in range(1, spokes):
                    a = math.pi + math.pi * k / spokes
                    doc.add("Pattern", Shape(polygon([(cx + math.cos(a) * rx * inner, by + math.sin(a) * ry * 0.5 * inner),
                                                      (cx + math.cos(a) * rx, by + math.sin(a) * ry * 0.5)], closed=False),
                                             stroke=line, width=lw * 0.8, cap="butt"))
            doc.add("Pattern", Shape(polygon(_arc(cx, by, rx / arcs, ry * 0.5 / arcs, math.pi, math.tau, 16)), fill=line))
    return doc, _info("deco_fans", [line], bg, extra={"repeats": (ncol // 2, rows // 2)})


GENERATORS = {"boho_prints": boho_prints, "sparkles": sparkles, "ribbons": ribbons, "fireworks": fireworks,
              "deco_fans": deco_fans}


# ================================================================ second batch (from the stock portfolio references)
from . import fonts as _F
from . import people as _P


def _capsule(a, b, r, n=10):
    """A rounded bar from a to b, radius r, as one ring."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = []
    for i in range(n + 1):
        t = ang + math.pi / 2 + math.pi * i / n
        pts.append((b[0] + math.cos(t - math.pi) * r, b[1] + math.sin(t - math.pi) * r))
    for i in range(n + 1):
        t = ang + math.pi / 2 + math.pi * i / n
        pts.append((a[0] + math.cos(t) * r, a[1] + math.sin(t) * r))
    return pts


def _ellipse(cx, cy, rx, ry, rot=0.0, n=48):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + math.cos(t) * rx * c - math.sin(t) * ry * s, cy + math.cos(t) * rx * s + math.sin(t) * ry * c)
            for t in [math.tau * i / n for i in range(n)]]


def _rp(rings):
    return _P._rings_path(rings)


# ---------------------------------------------------------------- paw prints
PAW = [  # bg, pad colours..., ink
    ["#FFF6EE", "#F4A7B9", "#8D6E63", "#F6C177", "#2B2B2B"],
    ["#F3F7F5", "#3A3A3A", "#B5838D", "#6D6875", "#3A3A3A"],
    ["#FFFFFF", "#111111", "#111111", "#FF6F91", "#111111"],
    ["#FDF0E3", "#C07A5A", "#7A8B6F", "#E9B872", "#3E2C23"],
]


def _paw(cx, cy, s, kind="cat", tilt=0.0):
    """Rings of one paw print: a main pad and four toe beans. kind cat = round beans, dog = oval beans, set wider."""
    c, sn = math.cos(tilt), math.sin(tilt)
    R = lambda x, y: (cx + x * c - y * sn, cy + x * sn + y * c)
    rings = []
    # the main pad: a rounded triangle with three soft lobes along the bottom
    pad = []
    for i in range(72):
        t = math.tau * i / 72
        r = 1 + 0.08 * math.cos(3 * t + math.pi / 2) if kind == "cat" else 1 + 0.05 * math.cos(3 * t + math.pi / 2)
        pad.append(R(math.cos(t) * s * 0.42 * r, s * 0.22 + math.sin(t) * s * 0.33 * r))
    rings.append(pad)
    toes = [(-0.47, -0.2, 0.15, 0.17, -0.35), (-0.18, -0.48, 0.15, 0.18, -0.1),
            (0.18, -0.48, 0.15, 0.18, 0.1), (0.47, -0.2, 0.15, 0.17, 0.35)]
    for x, y, rx, ry, rot in toes:
        if kind == "dog":
            ry *= 1.25
        pts = _ellipse(0, 0, rx * s, ry * s, rot)
        rings.append([R(x * s + p[0], y * s + p[1]) for p in pts])
    return rings


def paw_prints(rng, W, H, pal=None):
    bg, c1, c2, c3, ink = rng.choice(PAW)
    doc = Doc(W, H, bg)
    nx, ny = 4, 3
    cw, ch = W / nx, H / ny
    kinds = ["cat", "dog", "heart", "outline", "trail", "badge", "cat_tilt", "bean_pad", "dog_outline", "duo", "spots",
             "stamp"]
    rng.shuffle(kinds)
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        s = min(cw, ch) * 0.62
        kind = kinds[i]
        col = rng.choice([c1, c2, c3]) if c1 != c2 else c1
        lw = s * 0.035
        if kind in ("cat", "dog", "cat_tilt"):
            doc.add("Art", Shape(_rp(_paw(cx, cy, s, "dog" if kind == "dog" else "cat", 0.35 if kind == "cat_tilt" else 0)), fill=col))
        elif kind == "heart":
            rings = _paw(cx, cy, s, "cat")
            doc.add("Art", Shape(_rp(rings[1:]), fill=col))
            hx, hy, hs = cx, cy + s * 0.22, s * 0.36
            heart = [(hx + hs * 16 * math.sin(t) ** 3 / 17, hy - hs * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
                     for t in [math.tau * j / 80 for j in range(80)]]
            doc.add("Art", Shape(polygon(heart), fill=c3 if col != c3 else c1))
        elif kind in ("outline", "dog_outline"):
            rings = _paw(cx, cy, s, "dog" if kind == "dog_outline" else "cat")
            doc.add("Art", Shape(_rp(rings), stroke=ink, width=lw, join="round"))
        elif kind == "trail":
            for j in range(4):
                px = cx - s * 0.6 + j * s * 0.4
                py = cy + (s * 0.22 if j % 2 else -s * 0.22)
                doc.add("Art", Shape(_rp(_paw(px, py, s * 0.33, "cat", 1.25)), fill=col))
        elif kind == "badge":
            doc.add("Art", Shape(circle(cx, cy, s * 0.62), fill=col))
            doc.add("Art", Shape(_rp(_paw(cx, cy + s * 0.02, s * 0.7, "cat")), fill=bg))
        elif kind == "bean_pad":
            rings = _paw(cx, cy, s, "cat")
            doc.add("Art", Shape(_rp(rings), fill=c1, stroke=ink, width=lw * 0.8, join="round"))
            for r_ in rings[1:]:
                xs = [p[0] for p in r_]; ys = [p[1] for p in r_]
                doc.add("Art", Shape(circle(sum(xs) / len(xs) - s * 0.03, sum(ys) / len(ys) - s * 0.05, s * 0.035), fill="#FFFFFF"))
        elif kind == "duo":
            doc.add("Art", Shape(_rp(_paw(cx - s * 0.25, cy + s * 0.15, s * 0.55, "dog", -0.2)), fill=c2))
            doc.add("Art", Shape(_rp(_paw(cx + s * 0.28, cy - s * 0.2, s * 0.45, "cat", 0.25)), fill=c3))
        elif kind == "spots":
            doc.add("Art", Shape(_rp(_paw(cx, cy, s * 0.8, "cat")), fill=col))
            for j in range(6):
                a = math.tau * j / 6 + 0.3
                doc.add("Art", Shape(circle(cx + math.cos(a) * s * 0.62, cy + math.sin(a) * s * 0.62, s * 0.035), fill=c3))
        elif kind == "stamp":
            doc.add("Art", Shape(circle(cx, cy, s * 0.6), stroke=col, width=lw * 1.2))
            doc.add("Art", Shape(circle(cx, cy, s * 0.5), stroke=col, width=lw * 0.6))
            doc.add("Art", Shape(_rp(_paw(cx, cy, s * 0.55, "dog")), fill=col))
    return doc, _info("paw_prints", [c1, c2, c3], bg)


# ---------------------------------------------------------------- mystic boho line doodles
MYSTIC = [  # bg, ink, accent
    ["#F4EBDD", "#2E2A27", "#C9893B"],
    ["#111111", "#E9D8B4", "#D4AF37"],
    ["#1E2A3A", "#EADBC8", "#E0B96A"],
    ["#FFFFFF", "#1A1A1A", "#1A1A1A"],
]


def mystic_doodles(rng, W, H, pal=None):
    bg, ink, acc = rng.choice(MYSTIC)
    doc = Doc(W, H, bg)
    nx, ny = 4, 3
    cw, ch = W / nx, H / ny
    kinds = ["moon_face", "eye", "crystal", "hand_moon", "sun_face", "constellation", "cactus", "mushroom", "planet",
             "candle", "snake_moon", "phases"]
    rng.shuffle(kinds)
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        s = min(cw, ch) * 0.34
        lw = s * 0.045
        L = lambda pts, c=ink, w=lw: doc.add("Art", Shape(smooth_open(pts), stroke=c, width=w, cap="round", join="round"))
        P_ = lambda pts, c=ink, w=lw: doc.add("Art", Shape(polygon(pts), stroke=c, width=w, join="round"))
        F_ = lambda pts, c=acc: doc.add("Art", Shape(polygon(pts), fill=c))
        sp = lambda x, y, r, c=acc: doc.add("Art", Shape(_sparkle(x, y, r, 0.14), fill=c))
        kind = kinds[i]
        if kind == "moon_face":
            outer = _arc(cx, cy, s, s, math.pi * 0.35, math.pi * 1.65, 40)
            inner = _arc(cx + s * 0.45, cy, s * 0.75, s * 0.8, math.pi * 1.55, math.pi * 0.45, 40)
            P_(outer + inner)
            L([(cx - s * 0.55, cy - s * 0.15), (cx - s * 0.42, cy - s * 0.1), (cx - s * 0.3, cy - s * 0.15)], w=lw * 0.8)
            L([(cx - s * 0.6, cy + s * 0.25), (cx - s * 0.45, cy + s * 0.33), (cx - s * 0.32, cy + s * 0.28)], w=lw * 0.8)
            sp(cx + s * 0.75, cy - s * 0.6, s * 0.18); sp(cx + s * 0.5, cy + s * 0.75, s * 0.12)
        elif kind == "eye":
            top = [(cx - s, cy), (cx, cy - s * 0.55), (cx + s, cy)]
            bot = [(cx - s, cy), (cx, cy + s * 0.55), (cx + s, cy)]
            L(top); L(bot)
            doc.add("Art", Shape(circle(cx, cy, s * 0.3), stroke=ink, width=lw))
            doc.add("Art", Shape(circle(cx, cy, s * 0.13), fill=acc))
            for j in range(7):
                a = math.pi * (1.15 + 0.7 * j / 6)
                L([(cx + math.cos(a) * s * 0.72, cy + math.sin(a) * s * 0.62), (cx + math.cos(a) * s * 0.98, cy + math.sin(a) * s * 0.86)], w=lw * 0.8)
        elif kind == "crystal":
            pts = [(cx, cy - s), (cx + s * 0.4, cy - s * 0.45), (cx + s * 0.3, cy + s * 0.8), (cx - s * 0.3, cy + s * 0.8),
                   (cx - s * 0.4, cy - s * 0.45)]
            P_(pts)
            L([(cx - s * 0.4, cy - s * 0.45), (cx - s * 0.08, cy - s * 0.3), (cx + s * 0.4, cy - s * 0.45)])
            L([(cx - s * 0.08, cy - s * 0.3), (cx, cy - s)], w=lw * 0.8)
            L([(cx - s * 0.08, cy - s * 0.3), (cx - s * 0.05, cy + s * 0.8)], w=lw * 0.8)
            sp(cx + s * 0.7, cy - s * 0.5, s * 0.16); sp(cx - s * 0.7, cy + s * 0.2, s * 0.11)
        elif kind == "hand_moon":
            # an open palm: palm and five fingers as one outline
            rings = [_ellipse(cx, cy + s * 0.35, s * 0.42, s * 0.48)]
            for j, (dx, ln) in enumerate([(-0.3, 0.55), (-0.1, 0.68), (0.1, 0.7), (0.3, 0.58)]):
                rings.append(_capsule((cx + dx * s, cy + s * 0.05), (cx + dx * s * 1.15, cy - ln * s), s * 0.1))
            rings.append(_capsule((cx - s * 0.32, cy + s * 0.45), (cx - s * 0.72, cy + s * 0.05), s * 0.1))
            hand = _P._clip(rings, [], "or")
            doc.add("Art", Shape(_rp(hand), stroke=ink, width=lw, join="round"))
            mo = _arc(cx, cy + s * 0.35, s * 0.2, s * 0.2, math.pi * 0.3, math.pi * 1.7, 24)
            mi = _arc(cx + s * 0.09, cy + s * 0.35, s * 0.15, s * 0.16, math.pi * 1.55, math.pi * 0.45, 24)
            F_(mo + mi)
        elif kind == "sun_face":
            doc.add("Art", Shape(circle(cx, cy, s * 0.5), stroke=ink, width=lw))
            for j in range(16):
                a = math.tau * j / 16
                r1 = s * (0.95 if j % 2 == 0 else 0.78)
                if j % 2 == 0:
                    P_([(cx + math.cos(a - 0.12) * s * 0.6, cy + math.sin(a - 0.12) * s * 0.6), (cx + math.cos(a) * r1, cy + math.sin(a) * r1),
                        (cx + math.cos(a + 0.12) * s * 0.6, cy + math.sin(a + 0.12) * s * 0.6)])
                else:
                    L([(cx + math.cos(a) * s * 0.62, cy + math.sin(a) * s * 0.62), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], w=lw * 0.8)
            L([(cx - s * 0.26, cy - s * 0.05), (cx - s * 0.17, cy), (cx - s * 0.08, cy - s * 0.05)], w=lw * 0.8)
            L([(cx + s * 0.08, cy - s * 0.05), (cx + s * 0.17, cy), (cx + s * 0.26, cy - s * 0.05)], w=lw * 0.8)
            L([(cx - s * 0.12, cy + s * 0.2), (cx, cy + s * 0.26), (cx + s * 0.12, cy + s * 0.2)], w=lw * 0.8)
        elif kind == "constellation":
            pts = [(cx - s * 0.9, cy + s * 0.4), (cx - s * 0.4, cy + s * 0.1), (cx, cy + s * 0.3), (cx + s * 0.35, cy - s * 0.25),
                   (cx + s * 0.85, cy - s * 0.1), (cx + s * 0.2, cy - s * 0.8)]
            for a, b in [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5)]:
                doc.add("Art", Shape(polygon([pts[a], pts[b]], closed=False), stroke=ink, width=lw * 0.6, cap="round"))
            for j, p in enumerate(pts):
                sp(p[0], p[1], s * (0.16 if j in (1, 3) else 0.1), acc if j % 2 else ink)
        elif kind == "cactus":
            body = _P._clip([_capsule((cx, cy + s * 0.75), (cx, cy - s * 0.65), s * 0.24),
                             _capsule((cx - s * 0.2, cy + s * 0.1), (cx - s * 0.55, cy + s * 0.1), s * 0.13),
                             _capsule((cx - s * 0.55, cy + s * 0.1), (cx - s * 0.55, cy - s * 0.35), s * 0.13),
                             _capsule((cx + s * 0.2, cy + s * 0.3), (cx + s * 0.5, cy + s * 0.3), s * 0.13),
                             _capsule((cx + s * 0.5, cy + s * 0.3), (cx + s * 0.5, cy - s * 0.1), s * 0.13)], [], "or")
            doc.add("Art", Shape(_rp(body), stroke=ink, width=lw, join="round"))
            L([(cx, cy - s * 0.5), (cx, cy + s * 0.6)], w=lw * 0.6)
            L([(cx - s * 0.7, cy + s * 0.88), (cx + s * 0.7, cy + s * 0.88)])
            sp(cx + s * 0.65, cy - s * 0.65, s * 0.15)
        elif kind == "mushroom":
            cap_ = _arc(cx, cy, s * 0.8, s * 0.7, math.pi, math.tau, 32)
            P_(cap_)
            L([(cx - s * 0.25, cy), (cx - s * 0.3, cy + s * 0.8), (cx + s * 0.3, cy + s * 0.8), (cx + s * 0.25, cy)])
            for (dx, dy, r) in [(-0.4, -0.25, 0.1), (0.1, -0.45, 0.12), (0.45, -0.18, 0.08)]:
                doc.add("Art", Shape(circle(cx + dx * s, cy + dy * s, r * s), fill=acc))
        elif kind == "planet":
            rot = -0.35
            doc.add("Art", Shape(polygon(_ellipse(cx, cy, s * 0.95, s * 0.25, rot, 72)), stroke=ink, width=lw))
            doc.add("Art", Shape(circle(cx, cy, s * 0.48), fill=bg, stroke=ink, width=lw))
            c_, s_ = math.cos(rot), math.sin(rot)
            front = [(cx + math.cos(t) * s * 0.95 * c_ - math.sin(t) * s * 0.25 * s_,
                      cy + math.cos(t) * s * 0.95 * s_ + math.sin(t) * s * 0.25 * c_) for t in [math.pi * j / 36 for j in range(37)]]
            doc.add("Art", Shape(polygon(front, closed=False), stroke=ink, width=lw, cap="round"))
            L([(cx - s * 0.3, cy - s * 0.15), (cx + s * 0.25, cy - s * 0.32)], c=acc, w=lw * 0.8)
            sp(cx - s * 0.8, cy - s * 0.6, s * 0.14)
        elif kind == "candle":
            P_([(cx - s * 0.3, cy - s * 0.2), (cx + s * 0.3, cy - s * 0.2), (cx + s * 0.3, cy + s * 0.85), (cx - s * 0.3, cy + s * 0.85)])
            L([(cx - s * 0.3, cy - s * 0.05), (cx - s * 0.15, cy + s * 0.05), (cx - s * 0.15, cy + s * 0.3)], w=lw * 0.8)
            fl = [(cx + math.sin(t) * s * 0.17 * (1 - t / math.tau * 0.2), cy - s * 0.4 - (1 - math.cos(t)) * s * 0.0 + math.cos(t) * s * 0.17)
                  for t in [math.tau * j / 40 for j in range(40)]]
            fl = [(cx, cy - s * 0.85)] + [(cx + s * 0.18 * math.sin(t), cy - s * 0.42 + s * 0.15 * math.cos(t)) for t in [math.pi * (0.5 + j / 20) for j in range(21)]] + [(cx, cy - s * 0.85)]
            fl = [(cx, cy - s * 0.88)] + [(cx + s * 0.17 * math.cos(t), cy - s * 0.42 + s * 0.17 * math.sin(t)) for t in [math.pi * (j / 20) for j in range(21)]]
            F_(fl)
            L([(cx, cy - s * 0.2), (cx, cy - s * 0.3)], w=lw * 0.8)
        elif kind == "snake_moon":
            P_(_arc(cx, cy, s * 0.75, s * 0.75, math.pi * 0.35, math.pi * 1.65, 40) + _arc(cx + s * 0.35, cy, s * 0.55, s * 0.6, math.pi * 1.55, math.pi * 0.45, 40))
            for j in range(3):
                sp(cx + s * (0.5 + j * 0.2), cy + s * (-0.5 + j * 0.45), s * (0.18 - j * 0.04))
        elif kind == "phases":
            for j in range(5):
                ph = -0.9 + 1.8 * j / 4
                x = cx - s * 0.96 + j * s * 0.48
                _moon(doc, x, cy, s * 0.2, ph, acc, bg, outline=ink)
            L([(cx - s, cy + s * 0.5), (cx + s, cy + s * 0.5)], w=lw * 0.6)
            L([(cx - s, cy - s * 0.5), (cx + s, cy - s * 0.5)], w=lw * 0.6)
    return doc, _info("mystic_doodles", [ink, acc], bg)


# ---------------------------------------------------------------- bubble, cloud and rainbow alphabets
def _glyph_rings(key, ch, x, base, k, steps=10):
    f = _F.font(key)
    cmds = _F._glyph(f, ch)
    if not cmds:
        return []
    rings, cur, prev = [], None, None
    for op, n in cmds:
        if op == "M":
            cur = [(x + n[0] * k, base - n[1] * k)]
            rings.append(cur)
            prev = n[:2]
        elif op == "L":
            cur.append((x + n[0] * k, base - n[1] * k))
            prev = n[:2]
        elif op == "C":
            p0 = prev
            for i in range(1, steps + 1):
                t = i / steps
                mt = 1 - t
                px = mt ** 3 * p0[0] + 3 * mt * mt * t * n[0] + 3 * mt * t * t * n[2] + t ** 3 * n[4]
                py = mt ** 3 * p0[1] + 3 * mt * mt * t * n[1] + 3 * mt * t * t * n[3] + t ** 3 * n[5]
                cur.append((x + px * k, base - py * k))
            prev = n[4:6]
    return [r for r in rings if len(r) >= 3]


ALPHA_PALS = [
    ["#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF", "#B983FF"],
    ["#F7A1C4", "#FFD6A5", "#CAFFBF", "#9BF6FF", "#BDB2FF"],
    ["#E63946", "#F4A261", "#E9C46A", "#2A9D8F", "#264653"],
    ["#FF595E", "#FFCA3A", "#8AC926", "#1982C4", "#6A4C93"],
]


_FORCE_LOOK = None     # for testing one look


def bubble_alphabet(rng, W, H, pal=None):
    """A to Z in chubby letters. Looks: bubble (puffed, outlined, with a shine), cloud (white puffs on sky blue),
    rainbow (letters striped in rainbow bands)."""
    look = rng.choice(["bubble", "cloud", "rainbow"])
    look = _FORCE_LOOK or look
    cols = rng.choice(ALPHA_PALS)
    if look == "cloud":
        bg = rng.choice(["#8EC5FF", "#7FB7EA", "#A0D2EB"])
    else:
        bg = rng.choice(["#FFFFFF", "#FFF8EE", "#F4F1FA"])
    ink = "#2B2B3A"
    doc = Doc(W, H, bg)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    nx = 7
    ny = 4
    cw, ch = W / (nx + 0.6), H / (ny + 0.5)
    f = _F.font("fredoka")
    cap = min(cw, ch) * 0.6
    k = cap / f.CAP
    for i, L_ in enumerate(letters):
        row, col_ = i // nx, i % nx
        if row == 3:                                  # centre the short last row
            col_ += (nx - (len(letters) - 3 * nx)) / 2
        cx = (col_ + 0.8) * cw
        cy = (row + 0.75) * ch
        adv = f.ADV.get(L_, f.UPM * 0.6) * k
        rings = _glyph_rings("fredoka", L_, cx - adv / 2, cy + cap / 2, k)
        if not rings:
            continue
        g = _P._clip(rings, [], "or")
        c = cols[i % len(cols)]
        if look == "bubble":
            puff = _P._offset(g, cap * 0.07)
            doc.add("Art", Shape(_rp([[(p[0] + cap * 0.04, p[1] + cap * 0.05) for p in r] for r in puff]), fill=_shade(c, 0.7)))
            doc.add("Art", Shape(_rp(puff), fill=c, stroke=ink, width=cap * 0.035, join="round"))
            hi = _P._clip(_P._offset(g, -cap * 0.02), [[(p[0] + cap * 0.06, p[1] + cap * 0.07) for p in r] for r in _P._offset(g, -cap * 0.02)], "minus")
            doc.add("Art", Shape(_rp(hi), fill=_mix(c, "#FFFFFF", 0.55)))
        elif look == "cloud":
            puff = _P._offset(g, cap * 0.02)
            # soft scallops all round: big round puffs set just inside the letter's edge
            bumps = []
            for r in (_P._offset(g, -cap * 0.035) or g):
                per, last = cap, r[0]
                for p in r[1:] + r[:1]:
                    per += math.hypot(p[0] - last[0], p[1] - last[1])
                    if per >= cap * 0.16:
                        bumps.append(_ellipse(p[0], p[1], cap * 0.1, cap * 0.1, 0, 24))
                        per = 0.0
                    last = p
            cloud = _P._clip(puff + bumps, [], "or")
            # keep the letter's holes open
            gs = sum(_P._signed_area(r) for r in g)
            holes = [r for r in g if (_P._signed_area(r) > 0) != (gs > 0)]
            if holes:                                 # counters (A, B, O...) shrunk a little, then cut back out
                cut = _P._offset([list(reversed(h)) for h in holes], -cap * 0.01) or [list(reversed(h)) for h in holes]
                cloud = _P._clip(cloud, cut, "minus")
            doc.add("Art", Shape(_rp([[(p[0], p[1] + cap * 0.04) for p in r] for r in cloud]), fill="#D5E6F5"))
            doc.add("Art", Shape(_rp(cloud), fill="#FFFFFF"))
        else:  # rainbow stripes clipped to the letter
            puff = _P._offset(g, cap * 0.04)
            band = cap * 1.2 / len(cols)
            top = cy - cap * 0.62
            for j, cc in enumerate(cols):
                strip = [[(cx - cap, top + j * band), (cx + cap, top + j * band), (cx + cap, top + (j + 1) * band + 0.5), (cx - cap, top + (j + 1) * band + 0.5)]]
                piece = _P._clip(puff, strip, "and")
                if piece:
                    doc.add("Art", Shape(_rp(piece), fill=cc))
            doc.add("Art", Shape(_rp(puff), stroke=ink, width=cap * 0.03, join="round"))
    return doc, _info("bubble_alphabet", cols, bg, extra={"subject": {"bubble": "Bubble Alphabet Set, Chubby Colorful Letters A To Z",
                                                                     "cloud": "Cloud Font Alphabet, Fluffy White Letters In The Blue Sky",
                                                                     "rainbow": "Rainbow Alphabet, Letters A To Z With Colorful Stripes"}[look]})


# ---------------------------------------------------------------- hands counting
SKINS = ["#F6D0B1", "#E0AC69", "#C68642", "#8D5524", "#FFDBAC"]


def _hand(doc, cx, cy, s, n, skin, ink, cuff):
    """A cartoon hand, palm towards us, showing n fingers (0 = fist, 5 = open hand)."""
    rings = [P_rr(cx - s * 0.36, cy - s * 0.15, s * 0.72, s * 0.75, s * 0.28)]
    # which fingers are up: index, middle, ring, little, then the thumb for 5
    up = {0: [], 1: [0], 2: [0, 1], 3: [0, 1, 2], 4: [0, 1, 2, 3], 5: [0, 1, 2, 3]}[n]
    xs = [-0.25, -0.08, 0.09, 0.25]
    lens = [0.62, 0.7, 0.64, 0.5]
    fw = s * 0.085
    for j in range(4):
        x = cx + xs[j] * s
        if j in up:
            top = (x + xs[j] * s * 0.25, cy - s * 0.15 - lens[j] * s)
            rings.append(_capsule((x, cy - s * 0.05), top, fw))
        else:
            rings.append(_capsule((x, cy - s * 0.12), (x, cy - s * 0.22), fw))
    thumb_up = n == 5
    if thumb_up:
        rings.append(_capsule((cx - s * 0.3, cy + s * 0.25), (cx - s * 0.62, cy - s * 0.12), fw * 1.1))
    hand = _P._clip(rings, [], "or")
    # the sleeve cuff
    doc.add("Art", Shape(rect(cx - s * 0.33, cy + s * 0.55, s * 0.66, s * 0.3), fill=cuff, stroke=ink, width=s * 0.03))
    doc.add("Art", Shape(_rp(hand), fill=skin, stroke=ink, width=s * 0.03, join="round"))
    # folded fingers: little knuckle lines; thumb across the palm gets its own edge
    for j in range(4):
        if j not in up:
            x = cx + xs[j] * s
            doc.add("Art", Shape(polygon([(x - fw * 0.6, cy - s * 0.02), (x + fw * 0.6, cy - s * 0.02)], closed=False), stroke=ink, width=s * 0.02, cap="round"))
    if not thumb_up:
        # the thumb folded across the front of the palm: a short rounded bar with its own outline
        doc.add("Art", Shape(_rp([_capsule((cx - s * 0.34, cy + s * 0.2), (cx - s * 0.08, cy + s * 0.12), fw * 1.05)]),
                             fill=skin, stroke=ink, width=s * 0.025, join="round"))


def P_rr(x, y, w, h, r):
    pts = []
    for (ccx, ccy, a0) in [(x + w - r, y + r, -math.pi / 2), (x + w - r, y + h - r, 0), (x + r, y + h - r, math.pi / 2), (x + r, y + r, math.pi)]:
        pts += _arc(ccx, ccy, r, r, a0, a0 + math.pi / 2, 8)
    return pts


def hands_counting(rng, W, H, pal=None):
    bg = rng.choice(["#FFFFFF", "#FFF8EC", "#EEF6FB"])
    cols = rng.choice(ALPHA_PALS)
    ink = "#2B2B3A"
    doc = Doc(W, H, bg)
    skin = rng.choice(SKINS)
    n_ = 6 if rng.random() < 0.5 else 5
    start = 0 if n_ == 6 else 1
    cw = W / n_
    s = min(cw * 0.72, H * 0.4)
    for i in range(n_):
        n = start + i
        cx = (i + 0.5) * cw
        cy = H / 2 - s * 0.2
        _hand(doc, cx, cy, s, n, skin if rng.random() < 0.7 else rng.choice(SKINS), ink, cols[i % len(cols)])
        sh, w, cap_used, _ = _F.text("fredoka", str(n), cx, cy + s * 1.15, s * 0.36, cw * 0.8, cols[i % len(cols)], keep_case=True)
        for x in sh:
            doc.add("Numbers", x)
    return doc, _info("hands_counting", cols, bg)


# ---------------------------------------------------------------- continuous line florals
def _leaf(x, y, ln, ang, w=0.32):
    """An almond leaf from (x, y), pointing at angle ang: two arcs meeting at both tips."""
    pts = []
    for side in (1, -1):
        for j in range(17):
            t = j / 16 if side == 1 else 1 - j / 16
            off = math.sin(math.pi * t) * ln * w * side
            px, py = t * ln, off
            pts.append((x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)))
    return pts


def _flower_line(doc, rng, cx, cy, s, ink, lw):
    """One flower in a single flowing line: a stem with a leaf, ending in looping petals."""
    kind = rng.choice(["rose", "tulip", "branch", "bud"])
    base = (cx + s * rng.uniform(-0.1, 0.1), cy + s)
    head = (cx + s * rng.uniform(-0.15, 0.15), cy - s * 0.35)
    stem = [base, (cx - s * 0.12, cy + s * 0.45), (cx + s * 0.08, cy), head]
    pts = list(stem)
    # a leaf loop half way up
    lx, ly = cx - s * 0.02, cy + s * 0.4
    side = rng.choice([-1, 1])
    doc.add("Art", Shape(polygon(_leaf(lx, ly, s * 0.42, -math.pi / 2 + side * 0.9)), stroke=ink, width=lw, join="round"))
    hx, hy = head
    if kind == "rose":
        # a spiral rose head: the stem runs on into a widening spiral, then an outer cup underneath
        for j in range(1, 34):
            t = j / 33
            a = math.pi / 2 + t * math.tau * 2.1
            r = s * 0.06 + s * 0.28 * t
            pts.append((hx + math.cos(a) * r, hy - s * 0.12 + math.sin(a) * r * 0.85))
        doc.add("Art", Shape(smooth_open(_arc(hx, hy - s * 0.12, s * 0.38, s * 0.3, math.pi * 0.05, math.pi * 0.95, 20)), stroke=ink, width=lw, cap="round"))
    elif kind == "tulip":
        pts += [(hx - s * 0.3, hy - s * 0.1), (hx - s * 0.28, hy - s * 0.45), (hx - s * 0.1, hy - s * 0.25), (hx, hy - s * 0.5),
                (hx + s * 0.1, hy - s * 0.25), (hx + s * 0.28, hy - s * 0.45), (hx + s * 0.3, hy - s * 0.1), (hx, hy + s * 0.05)]
    elif kind == "branch":
        # leaves in pairs up the stem instead of a flower
        for j in range(4):
            t = 0.2 + j * 0.22
            bx = base[0] + (hx - base[0]) * t + math.sin(t * 3) * s * 0.05
            by = base[1] + (hy - base[1]) * t
            for sd in (-1, 1):
                doc.add("Art", Shape(polygon(_leaf(bx, by, s * (0.3 - j * 0.03), -math.pi / 2 + sd * 0.75)), stroke=ink, width=lw, join="round"))
        doc.add("Art", Shape(polygon(_leaf(hx, hy, s * 0.26, -math.pi / 2)), stroke=ink, width=lw, join="round"))
    elif kind == "bell":
        pts += [(hx + s * 0.2, hy + s * 0.1)]
        doc.add("Art", Shape(smooth_open([(hx + s * 0.2, hy + s * 0.1), (hx + s * 0.05, hy + s * 0.3), (hx - s * 0.2, hy + s * 0.3),
                                          (hx - s * 0.3, hy + s * 0.55), (hx - s * 0.12, hy + s * 0.48), (hx, hy + s * 0.6),
                                          (hx + s * 0.08, hy + s * 0.42), (hx + s * 0.22, hy + s * 0.45), (hx + s * 0.2, hy + s * 0.1)]),
                             stroke=ink, width=lw, cap="round", join="round"))
    else:
        pts += [(hx - s * 0.18, hy - s * 0.15), (hx, hy - s * 0.42), (hx + s * 0.18, hy - s * 0.15), (hx, hy), (hx - s * 0.05, hy - s * 0.2)]
    doc.add("Art", Shape(smooth_open(pts), stroke=ink, width=lw, cap="round", join="round"))


def line_florals(rng, W, H, pal=None):
    p = rng.choice(BOHO)
    bg, c1, c2, c3, ink = p
    doc = Doc(W, H, bg)
    nx, ny = 3, 2
    cw, ch = W / nx, H / ny
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        s = min(cw, ch) * 0.36
        # an organic shape or arch behind, slightly off centre
        ph = rng.uniform(0, 6)
        c = [c1, c2, c3][i % 3]
        kind = rng.choice(["blob", "arch", "circle"])
        ox, oy = cx + s * rng.uniform(-0.3, 0.3), cy + s * rng.uniform(-0.2, 0.2)
        if kind == "blob":
            shape = [(ox + math.cos(t) * s * 0.75 * (1 + 0.15 * math.sin(2 * t + ph)), oy + math.sin(t) * s * 0.7 * (1 + 0.12 * math.cos(3 * t + ph)))
                     for t in [math.tau * j / 72 for j in range(72)]]
        elif kind == "arch":
            shape = _arc(ox, oy - s * 0.2, s * 0.55, s * 0.55, math.pi, math.tau, 24) + [(ox + s * 0.55, oy + s * 0.9), (ox - s * 0.55, oy + s * 0.9)]
        else:
            shape = _ellipse(ox, oy, s * 0.62, s * 0.62)
        doc.add("Art", Shape(polygon(shape), fill=c))
        _flower_line(doc, rng, cx, cy, s, ink, s * 0.03)
        for j in range(rng.choice([0, 3, 5])):
            doc.add("Art", Shape(circle(cx + s * (0.6 + 0.1 * (j % 2)), cy - s * (0.7 - j * 0.12), s * 0.025), fill=ink))
    return doc, _info("line_florals", [c1, c2, c3, ink], bg)


STYLES.update({
    "paw_prints": "Cat and dog paw prints set",
    "mystic_doodles": "Boho mystic line art doodles (moon, eye, crystal, hand)",
    "bubble_alphabet": "Bubble, cloud or rainbow alphabet A to Z",
    "hands_counting": "Cartoon hands counting fingers",
    "line_florals": "Continuous line flowers with organic shapes",
})
SUBJECTS.update({
    "paw_prints": ("Set Of Cat And Dog Paw Prints", ["paw", "paw print", "cat", "dog", "pet", "animal", "footprint",
                                                     "cute", "veterinary", "pet shop"]),
    "mystic_doodles": ("Boho Mystic Line Art Doodles With Moon, Eye, Crystal And Stars",
                       ["mystic", "boho", "esoteric", "magic", "line art", "moon", "crystal", "celestial", "witchy", "tarot"]),
    "bubble_alphabet": ("Bubble Alphabet Set, Chubby Colorful Letters A To Z",
                        ["alphabet", "font", "letters", "abc", "typography", "bubble letters", "kids", "cartoon",
                         "type", "lettering"]),
    "hands_counting": ("Cartoon Hands Counting Fingers From One To Five",
                       ["counting", "fingers", "hands", "numbers", "math", "kids", "education", "gesture",
                        "preschool", "learning"]),
    "line_florals": ("Continuous Line Art Flowers With Organic Boho Shapes",
                     ["line art", "flowers", "one line", "boho", "minimalist", "botanical", "floral", "aesthetic",
                      "wall art", "organic shapes"]),
})
GENERATORS.update({"paw_prints": paw_prints, "mystic_doodles": mystic_doodles, "bubble_alphabet": bubble_alphabet,
                   "hands_counting": hands_counting, "line_florals": line_florals})


# ================================================================ third batch (VectorStock references)
from .core import smooth_closed as _smooth_closed


def _arc_text(doc, layer, text, cx, cy, r, mid_ang, cap, col, font="montserrat_bold", inside=False):
    """Text set along a circle, centred on angle mid_ang (radians, 0 = right, -pi/2 = top). inside=True reads
    along the bottom of the circle (letters upright, running left to right)."""
    f = _F.font(font)
    k = cap / f.CAP
    widths = [f.ADV.get(ch, f.UPM * 0.3) * k * 1.08 for ch in text]
    total = sum(widths)
    span = total / r
    a = mid_ang - span / 2 if not inside else mid_ang + span / 2
    for ch, w in zip(text, widths):
        step = w / r
        ac = a + step / 2 if not inside else a - step / 2
        x, y = cx + math.cos(ac) * r, cy + math.sin(ac) * r
        shapes, _, _, _ = _F.text(font, ch, x, y, cap, 0, col, keep_case=True)
        rot = ac + math.pi / 2 if not inside else ac - math.pi / 2
        for sh in shapes:
            sh.path = sh.path.rotate(rot, x, y)
            doc.add(layer, sh)
        a = a + step if not inside else a - step


# ---------------------------------------------------------------- photo booth props
BOOTH = [["#111111", "#F2C14E", "#F25F8E", "#E63946", "#FFFFFF"], ["#1B1B1B", "#D4AF37", "#FF8FAB", "#C1121F", "#FFFFFF"],
         ["#2B2D42", "#FFB703", "#FB6F92", "#E5383B", "#FFFFFF"]]


_BOOTH_THEME = None      # for testing one theme


def photo_booth(rng, W, H, pal=None):
    ink, gold, pink, red, white = rng.choice(BOOTH)
    theme = _BOOTH_THEME or rng.choice(["party", "party", "christmas", "newyear"])
    bg = rng.choice(["#FFFFFF", "#FFF6E9", "#F3EFFA"]) if theme != "newyear" else rng.choice(["#FFFFFF", "#F6F1E7"])
    doc = Doc(W, H, bg)
    doc.layer("Sticks")                               # created first, so every stick draws under its prop or sign
    nx, ny = 4, 3
    cw, ch = W / nx, H / ny
    green = "#1F6B3A"
    if theme == "christmas":
        red, pink = "#C8102E", "#C8102E"
        words = rng.sample(["HO HO HO", "MERRY XMAS", "NICE LIST", "JOY", "NAUGHTY"], 3)
        kinds = ["santa_hat", "beard", "antlers", "elf_hat", "red_nose", "mistletoe", "candy_cane", "glasses", "bowtie",
                 "bubble", "bubble2", "bubble3"]
    elif theme == "newyear":
        gold = "#D4AF37"
        words = rng.sample(["CHEERS!", "HELLO 2027", "NEW YEAR", "BYE 2026", "PARTY!"], 3)
        kinds = ["year_glasses", "year_crown", "party_hat", "bowtie", "mustache", "lips", "clock", "star_glasses", "tophat",
                 "bubble", "bubble2", "bubble3"]
    else:
        words = rng.sample(["LOL", "PARTY!", "CHEERS", "WOW!", "OMG", "SELFIE", "YAY!", "BESTIES", "HAPPY"], 3)
        kinds = ["mustache", "glasses", "lips", "bowtie", "tophat", "crown", "heart_glasses", "party_hat", "bubble", "bubble2",
                 "star_glasses", "bubble3"]
    rng.shuffle(kinds)
    wi = 0
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.42) * ch
        s = min(cw, ch) * 0.3
        k = kinds[i]
        top_y = cy + s * 0.35                        # where the stick starts
        if k == "mustache":
            half = [(0, -0.1), (0.18, -0.2), (0.42, -0.14), (0.6, -0.02), (0.8, -0.06), (0.95, -0.25), (1.0, -0.12), (0.88, 0.1),
                    (0.62, 0.2), (0.35, 0.16), (0.12, 0.08), (0, 0.06)]
            pts = [(cx + x * s * 1.1, cy + y * s * 1.1) for x, y in half] + [(cx - x * s * 1.1, cy + y * s * 1.1) for x, y in reversed(half)]
            doc.add("Props", Shape(_smooth_closed(pts, 0.8), fill=ink))
            top_y = cy + s * 0.15
        elif k in ("glasses", "heart_glasses", "star_glasses"):
            frame = {"glasses": ink, "heart_glasses": red, "star_glasses": gold}[k]
            lens = {"glasses": "#9AD1F5", "heart_glasses": pink, "star_glasses": "#FFE8A3"}[k]
            for sd in (-1, 1):
                ex = cx + sd * s * 0.55
                if k == "glasses":
                    ring = _ellipse(ex, cy, s * 0.4, s * 0.36)
                elif k == "heart_glasses":
                    ring = [(ex + s * 0.45 * 16 * math.sin(t) ** 3 / 17, cy + s * 0.05 - s * 0.45 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
                            for t in [math.tau * j / 80 for j in range(80)]]
                else:
                    ring = [(ex + math.cos(-math.pi / 2 + j * math.pi / 5) * s * (0.5 if j % 2 == 0 else 0.22), cy + math.sin(-math.pi / 2 + j * math.pi / 5) * s * (0.5 if j % 2 == 0 else 0.22)) for j in range(10)]
                doc.add("Props", Shape(polygon(ring), fill=lens, stroke=frame, width=s * 0.12, join="round"))
            doc.add("Props", Shape(smooth_open([(cx - s * 0.18, cy - s * 0.05), (cx, cy - s * 0.15), (cx + s * 0.18, cy - s * 0.05)]),
                                   stroke=frame, width=s * 0.1, cap="round"))
            top_y = cy + s * 0.4
            cx_stick = cx + s * 0.55
            doc.add("Sticks", Shape(rect(cx_stick - s * 0.035, top_y, s * 0.07, ch * 0.42), fill=gold))
            continue
        elif k == "lips":
            top = [(cx - s * 0.9, cy), (cx - s * 0.45, cy - s * 0.4), (cx - s * 0.12, cy - s * 0.32), (cx, cy - s * 0.2),
                   (cx + s * 0.12, cy - s * 0.32), (cx + s * 0.45, cy - s * 0.4), (cx + s * 0.9, cy), (cx + s * 0.45, cy + s * 0.38),
                   (cx, cy + s * 0.45), (cx - s * 0.45, cy + s * 0.38)]
            doc.add("Props", Shape(_smooth_closed(top, 0.6), fill=red))
            doc.add("Props", Shape(smooth_open([(cx - s * 0.85, cy + s * 0.0), (cx - s * 0.4, cy + s * 0.08), (cx, cy + s * 0.04),
                                                (cx + s * 0.4, cy + s * 0.08), (cx + s * 0.85, cy + s * 0.0)]), stroke=_shade(red, 0.6), width=s * 0.06, cap="round"))
            doc.add("Props", Shape(_smooth_closed([(cx - s * 0.35, cy + s * 0.2), (cx - s * 0.1, cy + s * 0.15), (cx - s * 0.2, cy + s * 0.28)], 0.6), fill=_mix(red, "#FFFFFF", 0.45)))
            top_y = cy + s * 0.42
        elif k == "bowtie":
            for sd in (-1, 1):
                doc.add("Props", Shape(_smooth_closed([(cx, cy), (cx + sd * s * 0.85, cy - s * 0.48), (cx + sd * s * 0.95, cy),
                                                       (cx + sd * s * 0.85, cy + s * 0.48)], 0.25), fill=pink))
            doc.add("Props", Shape(_smooth_closed([(cx - s * 0.17, cy - s * 0.2), (cx + s * 0.17, cy - s * 0.2), (cx + s * 0.17, cy + s * 0.2), (cx - s * 0.17, cy + s * 0.2)], 0.3), fill=_shade(pink, 0.8)))
            for j in range(6):
                doc.add("Props", Shape(circle(cx + (-0.6 + (j % 3) * 0.12 + (0.0 if j < 3 else 1.08)) * s, cy + (-0.15 + (j % 2) * 0.3) * s, s * 0.05), fill=white))
            top_y = cy + s * 0.3
        elif k == "tophat":
            doc.add("Props", Shape(rect(cx - s * 0.5, cy - s * 0.95, s * 1.0, s * 1.0), fill=ink))
            doc.add("Props", Shape(rect(cx - s * 0.5, cy - s * 0.2, s * 1.0, s * 0.2), fill=red))
            doc.add("Props", Shape(_smooth_closed([(cx - s * 0.95, cy + s * 0.05), (cx, cy - s * 0.02), (cx + s * 0.95, cy + s * 0.05), (cx, cy + s * 0.18)], 0.4), fill=ink))
            top_y = cy + s * 0.15
        elif k == "crown":
            pts = [(cx - s * 0.85, cy + s * 0.35), (cx - s * 0.95, cy - s * 0.55), (cx - s * 0.45, cy - s * 0.1), (cx, cy - s * 0.75),
                   (cx + s * 0.45, cy - s * 0.1), (cx + s * 0.95, cy - s * 0.55), (cx + s * 0.85, cy + s * 0.35)]
            doc.add("Props", Shape(polygon(pts), fill=gold))
            for (x_, y_) in [(-0.95, -0.55), (0, -0.75), (0.95, -0.55)]:
                doc.add("Props", Shape(circle(cx + x_ * s, cy + y_ * s, s * 0.1), fill=gold))
            for j, c_ in enumerate([red, pink, red]):
                doc.add("Props", Shape(circle(cx + (j - 1) * s * 0.45, cy + s * 0.12, s * 0.09), fill=c_))
            top_y = cy + s * 0.35
        elif k == "party_hat":
            doc.add("Props", Shape(polygon([(cx, cy - s * 0.95), (cx + s * 0.55, cy + s * 0.35), (cx - s * 0.55, cy + s * 0.35)]), fill=pink))
            for j in range(3):
                y_ = cy - s * 0.45 + j * s * 0.3
                w_ = (y_ - (cy - s * 0.95)) / (s * 1.3) * s * 0.55
                doc.add("Props", Shape(polygon([(cx - w_, y_), (cx + w_, y_)], closed=False), stroke=gold, width=s * 0.09))
            doc.add("Props", Shape(circle(cx, cy - s * 0.95, s * 0.14), fill=gold))
            top_y = cy + s * 0.35
        elif k == "santa_hat":
            hat = [(cx - s * 0.85, cy + s * 0.2), (cx - s * 0.6, cy - s * 0.4), (cx - s * 0.1, cy - s * 0.75), (cx + s * 0.55, cy - s * 0.7),
                   (cx + s * 0.9, cy - s * 0.35), (cx + s * 0.6, cy - s * 0.45), (cx + s * 0.3, cy - s * 0.3), (cx + s * 0.75, cy + s * 0.2)]
            doc.add("Props", Shape(_smooth_closed(hat, 0.5), fill=red))
            doc.add("Props", Shape(polygon(_rr(cx - s * 0.95, cy + s * 0.08, s * 1.9, s * 0.32, s * 0.16)), fill="#FFFFFF", stroke="#E3E3E3", width=s * 0.03))
            doc.add("Props", Shape(circle(cx + s * 0.92, cy - s * 0.32, s * 0.17), fill="#FFFFFF", stroke="#E3E3E3", width=s * 0.03))
            top_y = cy + s * 0.4
        elif k == "beard":
            # a big fluffy Santa beard: puffs round a U, with a mouth hole and a curly moustache on top
            puffs = [_ellipse(cx + math.cos(t) * s * 0.7, cy + s * 0.1 + math.sin(t) * s * 0.7, s * 0.3, s * 0.3, 0, 28)
                     for t in [math.pi * (-0.05 + 1.1 * j / 8) for j in range(9)]]
            body_ = _ellipse(cx, cy + s * 0.25, s * 0.72, s * 0.55)
            beard = _P._clip(puffs + [body_], [_ellipse(cx, cy + s * 0.05, s * 0.26, s * 0.14)], "minus")
            doc.add("Props", Shape(_rp(beard), fill="#FFFFFF", stroke="#D0D0D0", width=s * 0.035, join="round"))
            for sd in (-1, 1):
                doc.add("Props", Shape(polygon(_ellipse(cx + sd * s * 0.3, cy - s * 0.12, s * 0.36, s * 0.15, sd * 0.3)), fill="#FFFFFF", stroke="#D0D0D0", width=s * 0.035))
            top_y = cy + s * 0.95
        elif k == "antlers":
            brown = "#8B5A3C"
            doc.add("Props", Shape(polygon(_arc(cx, cy + s * 0.45, s * 0.75, s * 0.55, math.pi * 1.08, math.pi * 1.92, 24), closed=False), stroke=brown, width=s * 0.08, cap="round"))
            for sd in (-1, 1):
                for a, b in [((sd * 0.45, -0.0), (sd * 0.7, -0.85)), ((sd * 0.58, -0.4), (sd * 0.95, -0.55)), ((sd * 0.66, -0.65), (sd * 0.45, -0.95))]:
                    doc.add("Props", Shape(_rp([_capsule((cx + a[0] * s, cy + a[1] * s), (cx + b[0] * s, cy + b[1] * s), s * 0.06)]), fill=brown))
                doc.add("Props", Shape(polygon(_ellipse(cx + sd * s * 0.42, cy + s * 0.08, s * 0.16, s * 0.07, sd * 0.4)), fill="#C99A78"))
            top_y = cy - s * 0.1                       # the stick runs up to the headband
        elif k == "elf_hat":
            doc.add("Props", Shape(_smooth_closed([(cx - s * 0.65, cy + s * 0.2), (cx - s * 0.15, cy - s * 0.6), (cx + s * 0.7, cy - s * 0.95),
                                                   (cx + s * 0.25, cy - s * 0.35), (cx + s * 0.65, cy + s * 0.2)], 0.4), fill=green))
            for j in range(6):
                doc.add("Props", Shape(polygon([(cx - s * 0.7 + j * s * 0.24, cy + s * 0.1), (cx - s * 0.58 + j * s * 0.24, cy + s * 0.38),
                                                (cx - s * 0.46 + j * s * 0.24, cy + s * 0.1)]), fill=red if j % 2 else "#FFFFFF"))
            doc.add("Props", Shape(circle(cx + s * 0.72, cy - s * 0.95, s * 0.12), fill=gold))
            top_y = cy + s * 0.38
        elif k == "red_nose":
            doc.add("Props", Shape(circle(cx, cy, s * 0.42), fill=red))
            doc.add("Props", Shape(polygon(_ellipse(cx - s * 0.14, cy - s * 0.15, s * 0.12, s * 0.08, -0.5)), fill=_mix(red, "#FFFFFF", 0.6)))
            top_y = cy + s * 0.4
        elif k == "mistletoe":
            for j, a in enumerate((-0.9, -0.3, 0.3, 0.9)):
                doc.add("Props", Shape(polygon(_leaf(cx, cy - s * 0.15, s * 0.75, math.pi / 2 + a * 1.2 - math.pi, 0.38)), fill=green if j % 2 else _shade(green, 1.25)))
            for (dx, dy) in [(-0.1, -0.15), (0.1, -0.18), (0.0, -0.02)]:
                doc.add("Props", Shape(circle(cx + dx * s, cy + dy * s, s * 0.1), fill="#FFFFFF", stroke="#D9D9D9", width=s * 0.02))
            top_y = cy + s * 0.05
        elif k == "candy_cane":
            # a white cane with red stripes: the path resampled evenly, then red dashes every other step
            path = [(cx + s * 0.15, cy + s * 0.55), (cx + s * 0.15, cy - s * 0.25)] + _arc(cx - s * 0.15, cy - s * 0.25, s * 0.3, s * 0.3, 0, -math.pi, 24)[1:]
            even, step, acc_ = [path[0]], s * 0.09, 0.0
            for a_, b_ in zip(path, path[1:]):
                seg = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
                t = step - acc_
                while t <= seg:
                    even.append((a_[0] + (b_[0] - a_[0]) * t / seg, a_[1] + (b_[1] - a_[1]) * t / seg))
                    t += step
                acc_ = seg - (t - step)
            doc.add("Props", Shape(polygon(path, closed=False), stroke="#D0D0D0", width=s * 0.25, cap="round", join="round"))
            doc.add("Props", Shape(polygon(path, closed=False), stroke="#FFFFFF", width=s * 0.21, cap="round", join="round"))
            for j in range(0, len(even) - 1, 2):
                doc.add("Props", Shape(polygon([even[j], even[j + 1]], closed=False), stroke=red, width=s * 0.21, cap="butt"))
            top_y = cy + s * 0.55
        elif k == "year_glasses":
            for sd in (-1, 1):
                doc.add("Props", Shape(circle(cx + sd * s * 0.5, cy, s * 0.34), fill="#2B2B2B", stroke=gold, width=s * 0.1))
            doc.add("Props", Shape(smooth_open([(cx - s * 0.16, cy - s * 0.05), (cx, cy - s * 0.13), (cx + s * 0.16, cy - s * 0.05)]), stroke=gold, width=s * 0.09, cap="round"))
            _txt(doc, "Props", "montserrat_bold", "2027", cx, cy - s * 0.6, s * 0.36, s * 1.6, gold)
            top_y = cy + s * 0.34
            doc.add("Sticks", Shape(rect(cx + s * 0.5 - s * 0.035, top_y, s * 0.07, ch * 0.42), fill=gold))
            continue
        elif k == "year_crown":
            pts = [(cx - s * 0.85, cy + s * 0.35), (cx - s * 0.95, cy - s * 0.55), (cx - s * 0.45, cy - s * 0.1), (cx, cy - s * 0.75),
                   (cx + s * 0.45, cy - s * 0.1), (cx + s * 0.95, cy - s * 0.55), (cx + s * 0.85, cy + s * 0.35)]
            doc.add("Props", Shape(polygon(pts), fill=gold))
            _txt(doc, "Props", "montserrat_bold", "2027", cx, cy + s * 0.12, s * 0.3, s * 1.3, "#2B2B2B")
            top_y = cy + s * 0.35
        elif k == "clock":
            doc.add("Props", Shape(circle(cx, cy, s * 0.62), fill="#FFFFFF", stroke=gold, width=s * 0.1))
            for j in range(12):
                a = math.tau * j / 12
                doc.add("Props", Shape(polygon([(cx + math.cos(a) * s * 0.44, cy + math.sin(a) * s * 0.44), (cx + math.cos(a) * s * 0.52, cy + math.sin(a) * s * 0.52)], closed=False),
                                       stroke="#2B2B2B", width=s * 0.04, cap="round"))
            doc.add("Props", Shape(polygon([(cx, cy), (cx, cy - s * 0.42)], closed=False), stroke="#2B2B2B", width=s * 0.06, cap="round"))
            doc.add("Props", Shape(polygon([(cx, cy), (cx - s * 0.08, cy - s * 0.3)], closed=False), stroke="#2B2B2B", width=s * 0.08, cap="round"))
            doc.add("Props", Shape(circle(cx, cy, s * 0.05), fill=red))
            top_y = cy + s * 0.62
        else:  # speech bubbles
            word = words[wi % len(words)]
            wi += 1
            bw, bh = s * 1.9, s * 1.05
            col = {"bubble": white, "bubble2": gold, "bubble3": pink}[k]
            pts = [(cx - bw / 2, cy - bh / 2), (cx + bw / 2, cy - bh / 2), (cx + bw / 2, cy + bh / 2), (cx + s * 0.1, cy + bh / 2),
                   (cx - s * 0.25, cy + bh / 2 + s * 0.35), (cx - s * 0.25, cy + bh / 2), (cx - bw / 2, cy + bh / 2)]
            doc.add("Props", Shape(polygon(pts), fill=col, stroke=ink, width=s * 0.07, join="round"))
            shp, _, _, _ = _F.text("fredoka", word, cx, cy, bh * 0.42, bw * 0.82, ink, keep_case=True)
            for x in shp:
                doc.add("Props", x)
            top_y = cy + bh / 2 + s * 0.3
        doc.add("Sticks", Shape(rect(cx - s * 0.035, top_y, s * 0.07, (i // nx + 1) * ch - top_y - ch * 0.06), fill=gold))
    return doc, _info("photo_booth", [ink, gold, pink, red], bg)


# ---------------------------------------------------------------- disco ball
def disco_ball(rng, W, H, pal=None):
    look = rng.choice(["night", "rainbow", "pink"])
    bg = {"night": "#140B2E", "rainbow": "#1B1035", "pink": "#FFD6E8"}[look]
    doc = Doc(W, H, bg)
    cx, cy = W * rng.choice([0.5, 0.35, 0.65]), H * 0.52
    R = min(W, H) * 0.32
    # light rays behind
    ray_cols = {"night": ["#3A2A6B", "#2A1E52"], "rainbow": ["#FF595E", "#FFCA3A", "#8AC926", "#1982C4", "#6A4C93"], "pink": ["#FFC2DC", "#FFB0D2"]}[look]
    n = 24
    for j in range(n):
        a0, a1 = math.tau * j / n, math.tau * (j + 0.5) / n
        L = max(W, H) * 1.2
        doc.add("Rays", Shape(polygon([(cx, cy), (cx + math.cos(a0) * L, cy + math.sin(a0) * L), (cx + math.cos(a1) * L, cy + math.sin(a1) * L)]),
                              fill=ray_cols[j % len(ray_cols)]))
    # the string
    doc.add("Ball", Shape(rect(cx - R * 0.015, 0, R * 0.03, cy - R), fill="#BBBBBB"))
    doc.add("Ball", Shape(rect(cx - R * 0.08, cy - R * 1.06, R * 0.16, R * 0.1), fill="#9A9A9A"))
    # mirror tiles: a latitude/longitude grid on the sphere, each tile shaded by how it faces the light
    base = {"night": (200, 205, 220), "rainbow": (210, 210, 225), "pink": (235, 215, 230)}[look]
    lx, ly, lz = -0.5, -0.6, 0.62
    rows = 18
    for r in range(rows):
        t0 = -math.pi / 2 + math.pi * r / rows
        t1 = -math.pi / 2 + math.pi * (r + 1) / rows
        tm = (t0 + t1) / 2
        cols = max(3, int(round(rows * math.cos(tm))))          # square-ish tiles: fewer towards the poles
        for c in range(cols):
            p0 = -math.pi / 2 + math.pi * c / cols
            p1 = -math.pi / 2 + math.pi * (c + 1) / cols
            pm = (p0 + p1) / 2
            g = 0.06
            quad = []
            for (tt, pp) in [(t0 + g * (t1 - t0), p0 + g * (p1 - p0)), (t0 + g * (t1 - t0), p1 - g * (p1 - p0)),
                             (t1 - g * (t1 - t0), p1 - g * (p1 - p0)), (t1 - g * (t1 - t0), p0 + g * (p1 - p0))]:
                quad.append((cx + R * math.cos(tt) * math.sin(pp), cy + R * math.sin(tt)))
            nx_, ny_, nz_ = math.cos(tm) * math.sin(pm), math.sin(tm), math.cos(tm) * math.cos(pm)
            d = max(0.0, nx_ * lx + ny_ * ly + nz_ * lz)
            v = 0.35 + 0.6 * d + rng.uniform(-0.12, 0.12)
            if look == "rainbow" and rng.random() < 0.25:
                c_ = rng.choice(["#FF8FA3", "#FFD166", "#80ED99", "#7FC8F8", "#C77DFF"])
            else:
                c_ = "#%02X%02X%02X" % tuple(max(0, min(255, int(b * v))) for b in base)
            if rng.random() < 0.05 and d > 0.5:
                c_ = "#FFFFFF"
            doc.add("Ball", Shape(polygon(quad), fill=c_))
    doc.add("Ball", Shape(circle(cx, cy, R), stroke=_shade(bg, 0.7) if look != "pink" else "#C9A0B8", width=R * 0.012))
    # sparkles
    for j in range(rng.randint(6, 10)):
        a = rng.uniform(0, math.tau)
        d = R * rng.uniform(1.15, 1.9)
        doc.add("Sparkles", Shape(_sparkle(cx + math.cos(a) * d, cy + math.sin(a) * d, R * rng.uniform(0.05, 0.12), 0.14), fill="#FFFFFF"))
    doc.add("Sparkles", Shape(_sparkle(cx - R * 0.38, cy - R * 0.42, R * 0.16, 0.14), fill="#FFFFFF"))
    return doc, _info("disco_ball", ray_cols[:3], bg, "large_digital")


# ---------------------------------------------------------------- black and gold triangle mosaic
def gold_mosaic(rng, W, H, pal=None):
    dark = rng.choice([["#0E0E0E", "#161616", "#1F1F1F", "#262626"], ["#0B1320", "#101B2D", "#16243A", "#1C2C45"],
                       ["#0F1F17", "#14281E", "#1A3226", "#203C2E"]])
    gold = ["#B8892B", "#D4AF37", "#E8C766", "#F3DC8B", "#9C7420"]
    doc = Doc(W, H, dark[0])
    n = rng.choice([22, 28, 34])
    cs = W / n
    rows = int(math.ceil(H / (cs * 0.866))) + 1
    # a soft diagonal band where gold tiles gather
    ang = rng.uniform(-0.6, 0.6)
    band_c = rng.uniform(0.3, 0.7)
    jit = cs * 0.18
    pts = {}
    for r in range(rows + 1):
        for c in range(n + 2):
            x = (c - 0.5 + (0.5 if r % 2 else 0)) * cs
            y = r * cs * 0.866
            pts[(r, c)] = (x + rng.uniform(-jit, jit), y + rng.uniform(-jit, jit))
    for r in range(rows):
        for c in range(n + 1):
            if r % 2 == 0:
                tris = [((r, c), (r, c + 1), (r + 1, c)), ((r, c + 1), (r + 1, c + 1), (r + 1, c))]
            else:
                tris = [((r, c), (r, c + 1), (r + 1, c + 1)), ((r, c), (r + 1, c + 1), (r + 1, c))]
            for t in tris:
                q = [pts[k_] for k_ in t if k_ in pts]
                if len(q) < 3:
                    continue
                mx = sum(p[0] for p in q) / 3 / W
                my = sum(p[1] for p in q) / 3 / H
                d = abs((my - band_c) * math.cos(ang) - (mx - 0.5) * math.sin(ang))
                pg = max(0.0, 0.85 - d * 3.2)
                if rng.random() < pg:
                    col = rng.choice(gold)
                else:
                    col = rng.choice(dark)
                doc.add("Mosaic", Shape(polygon(q), fill=col, stroke=col, width=cs * 0.01))
    return doc, _info("gold_mosaic", gold[:3], dark[0], "large_digital", extra={"themed": False, "noun": " Background"})


STYLES.update({"photo_booth": "Photo booth props (mustache, glasses, lips, bubbles)",
               "disco_ball": "Disco ball with light rays", "gold_mosaic": "Black and gold triangle mosaic background"})
SUBJECTS.update({
    "photo_booth": ("Set Of Photo Booth Props: Mustache, Glasses, Lips, Hats And Speech Bubbles",
                    ["photo booth", "props", "party", "mustache", "glasses", "lips", "speech bubble", "birthday", "wedding", "selfie"]),
    "disco_ball": ("Disco Ball With Light Rays And Sparkles", ["disco ball", "disco", "party", "retro", "70s", "dance", "night club",
                                                               "mirror ball", "music", "celebration"]),
    "gold_mosaic": ("Black And Gold Triangle Mosaic", ["mosaic", "gold", "black", "luxury", "triangles", "geometric", "low poly",
                                                       "elegant", "premium", "abstract"]),
})
GENERATORS.update({"photo_booth": photo_booth, "disco_ball": disco_ball, "gold_mosaic": gold_mosaic})


# ================================================================ fourth batch
def _txt(doc, layer, font, s, cx, cy, cap, maxw, col, align="center"):
    shapes, w, c, _ = _F.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    dx = 0.0 if align == "center" else (w / 2 if align == "left" else -w / 2)
    for sh in shapes:
        if dx:
            sh.path = sh.path.translate(dx, 0)
        doc.add(layer, sh)
    return w


def _rr(x, y, w, h, r, n=8):
    pts = []
    for (ccx, ccy, a0) in [(x + w - r, y + r, -math.pi / 2), (x + w - r, y + h - r, 0), (x + r, y + h - r, math.pi / 2), (x + r, y + r, math.pi)]:
        pts += _arc(ccx, ccy, r, r, a0, a0 + math.pi / 2, n)
    return pts


def _plane(cx, cy, s, ang=0.0):
    """A small airliner silhouette pointing right."""
    body = [(-1.0, -0.09), (0.75, -0.09), (1.0, 0.0), (0.75, 0.09), (-1.0, 0.09)]
    wing = [(0.1, 0.0), (-0.35, 0.85), (-0.5, 0.85), (-0.25, 0.0), (-0.5, -0.85), (-0.35, -0.85)]
    tail = [(-0.75, 0.0), (-1.0, 0.35), (-1.1, 0.35), (-0.95, 0.0), (-1.1, -0.35), (-1.0, -0.35)]
    c, sn = math.cos(ang), math.sin(ang)
    T = lambda pts: [(cx + (x * c - y * sn) * s, cy + (x * sn + y * c) * s) for x, y in pts]
    return _P._clip([T(body), T(wing), T(tail)], [], "or")


# ---------------------------------------------------------------- boarding pass
TICKET = [["#1D3557", "#E63946", "#F1FAEE"], ["#0B6E4F", "#F4A259", "#FFFFFF"], ["#2B2D42", "#EF233C", "#FFFFFF"],
          ["#264653", "#E9C46A", "#FFFFFF"], ["#5B2A86", "#FF8FAB", "#FFFFFF"]]
ROUTES = [("JFK", "NEW YORK", "LHR", "LONDON"), ("CDG", "PARIS", "HND", "TOKYO"), ("LAX", "LOS ANGELES", "SYD", "SYDNEY"),
          ("FCO", "ROME", "BCN", "BARCELONA"), ("DXB", "DUBAI", "SIN", "SINGAPORE"), ("YYZ", "TORONTO", "MIA", "MIAMI")]


def boarding_pass(rng, W, H, pal=None):
    head, acc, paper = rng.choice(TICKET)
    bg = rng.choice(["#E9EEF3", "#F4EFE8", "#DDE7F0"])
    ink, grey = "#1F2430", "#8A93A3"
    doc = Doc(W, H, bg)
    n = 2
    tw, th = W * 0.84, H * 0.36
    for i in range(n):
        x0, y0 = (W - tw) / 2, H * (0.1 + i * 0.44)
        frm, fcity, to, tcity = rng.choice(ROUTES)
        stub = tw * 0.27
        sx = x0 + tw - stub
        body = _rr(x0, y0, tw, th, th * 0.08)
        notches = [_ellipse(sx, y0, th * 0.06, th * 0.06), _ellipse(sx, y0 + th, th * 0.06, th * 0.06)]
        ticket = _P._clip([body], notches, "minus")
        doc.add("Ticket", Shape(_rp([[(p[0] + th * 0.02, p[1] + th * 0.03) for p in r] for r in ticket]), fill=_shade(bg, 0.86)))
        doc.add("Ticket", Shape(_rp(ticket), fill=paper))
        band = _P._clip(ticket, [[(x0 - 1, y0 - 1), (x0 + tw + 1, y0 - 1), (x0 + tw + 1, y0 + th * 0.24), (x0 - 1, y0 + th * 0.24)]], "and")
        doc.add("Ticket", Shape(_rp(band), fill=head))
        _txt(doc, "Text", "montserrat_bold", "BOARDING PASS", x0 + th * 0.12, y0 + th * 0.12, th * 0.07, 0, "#FFFFFF", "left")
        doc.add("Text", Shape(_rp(_plane(x0 + tw * 0.62, y0 + th * 0.12, th * 0.07)), fill="#FFFFFF"))
        _txt(doc, "Text", "montserrat_bold", "ECONOMY", sx + stub / 2, y0 + th * 0.12, th * 0.055, 0, "#FFFFFF")
        # the perforation
        for j in range(14):
            yy = y0 + th * 0.1 + j * th * 0.06
            if yy < y0 + th * 0.92:
                doc.add("Ticket", Shape(rect(sx - th * 0.006, yy, th * 0.012, th * 0.03), fill="#C9CED8"))
        # route
        lx = x0 + th * 0.12
        _txt(doc, "Text", "montserrat_bold", frm, lx, y0 + th * 0.46, th * 0.16, 0, ink, "left")
        _txt(doc, "Text", "montserrat", fcity, lx, y0 + th * 0.62, th * 0.045, 0, grey, "left")
        rx = x0 + tw * 0.53
        _txt(doc, "Text", "montserrat_bold", to, rx, y0 + th * 0.46, th * 0.16, 0, ink, "left")
        _txt(doc, "Text", "montserrat", tcity, rx, y0 + th * 0.62, th * 0.045, 0, grey, "left")
        mx = (lx + th * 0.62 + rx) / 2
        for j in range(5):
            doc.add("Text", Shape(circle(mx - th * 0.3 + j * th * 0.07, y0 + th * 0.46, th * 0.012), fill=grey))
        doc.add("Text", Shape(_rp(_plane(mx + th * 0.12, y0 + th * 0.46, th * 0.07)), fill=acc))
        # fields
        fields = [("PASSENGER", "PASSENGER NAME"), ("FLIGHT", f"{rng.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}{rng.choice('ABCDEFGHJKLMNPRSTUVWXYZ')} {rng.randint(100, 989)}"),
                  ("GATE", f"{rng.choice('ABCDE')}{rng.randint(1, 40)}"), ("SEAT", f"{rng.randint(2, 38)}{rng.choice('ABCDEF')}"),
                  ("BOARDING", f"{rng.randint(6, 22):02d}:{rng.choice(['05', '15', '25', '35', '45', '55'])}")]
        fx = lx
        for j, (lab, val) in enumerate(fields):
            wcol = (tw - stub - th * 0.24) * ([0.34, 0.18, 0.14, 0.14, 0.2][j])
            _txt(doc, "Text", "montserrat", lab, fx, y0 + th * 0.76, th * 0.035, 0, grey, "left")
            _txt(doc, "Text", "montserrat_bold", val, fx, y0 + th * 0.86, th * 0.05, wcol * 0.95, ink, "left")
            fx += wcol
        # stub: seat, gate and a barcode
        _txt(doc, "Text", "montserrat", "SEAT", sx + stub * 0.18, y0 + th * 0.36, th * 0.035, 0, grey, "left")
        _txt(doc, "Text", "montserrat_bold", fields[3][1], sx + stub * 0.18, y0 + th * 0.46, th * 0.09, 0, acc, "left")
        _txt(doc, "Text", "montserrat", "GATE", sx + stub * 0.6, y0 + th * 0.36, th * 0.035, 0, grey, "left")
        _txt(doc, "Text", "montserrat_bold", fields[2][1], sx + stub * 0.6, y0 + th * 0.46, th * 0.09, 0, ink, "left")
        bx = sx + stub * 0.14
        while bx < sx + stub * 0.86:
            w_ = th * rng.choice([0.006, 0.01, 0.016, 0.022])
            doc.add("Barcode", Shape(rect(bx, y0 + th * 0.62, w_, th * 0.26), fill=ink))
            bx += w_ + th * rng.choice([0.006, 0.01, 0.014])
    return doc, _info("boarding_pass", [head, acc, paper], bg)


# ---------------------------------------------------------------- birthday number candles
CANDLE = [["#FF8FAB", "#FFD166", "#8BD3C7", "#A0C4FF", "#CDB4DB"], ["#E63946", "#F4A261", "#2A9D8F", "#457B9D", "#9B5DE5"],
          ["#F7B2BD", "#F9DCC4", "#B5E2FA", "#C3F0CA", "#FBE7A1"]]


def number_candles(rng, W, H, pal=None):
    cols = rng.choice(CANDLE)
    bg = rng.choice(["#FFFFFF", "#FFF8F0", "#F6F1FB"])
    ink = "#3A3042"
    doc = Doc(W, H, bg)
    f = _F.font("fredoka")
    nx, ny = 5, 2
    cw, ch = W / nx, H / ny
    cap = min(cw, ch) * 0.5
    k = cap / f.CAP
    for i, dch in enumerate("0123456789"):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.58) * ch
        adv = f.ADV.get(dch, f.UPM * 0.6) * k
        g = _P._clip(_glyph_rings("fredoka", dch, cx - adv / 2, cy + cap / 2, k), [], "or")
        if not g:
            continue
        g = _P._offset(g, cap * 0.03) or g
        c = cols[i % len(cols)]
        doc.add("Candles", Shape(_rp(g), fill=c))
        # white stripes running diagonally across the digit, as on real number candles
        stripes = []
        for j in range(-8, 9):
            x = cx + j * cap * 0.2
            stripes.append([(x, cy - cap), (x + cap * 0.07, cy - cap), (x + cap * 0.07 - cap * 0.6, cy + cap), (x - cap * 0.6, cy + cap)])
        cut = _P._clip(g, stripes, "and")
        if cut:
            doc.add("Candles", Shape(_rp(cut), fill=_mix(c, "#FFFFFF", 0.65)))
        doc.add("Candles", Shape(_rp(g), stroke=ink, width=cap * 0.025, join="round"))
        # wick and flame on top
        top = min(p[1] for r in g for p in r)
        doc.add("Flame", Shape(rect(cx - cap * 0.012, top - cap * 0.12, cap * 0.024, cap * 0.13), fill=ink))
        fl = [(cx, top - cap * 0.42)] + [(cx + cap * 0.08 * math.cos(t), top - cap * 0.2 + cap * 0.08 * math.sin(t)) for t in [math.pi * j / 20 for j in range(21)]]
        doc.add("Flame", Shape(_smooth_closed(fl[::3] + [fl[-1]], 0.6), fill="#FFB703"))
        fl2 = [(cx, top - cap * 0.33)] + [(cx + cap * 0.04 * math.cos(t), top - cap * 0.19 + cap * 0.04 * math.sin(t)) for t in [math.pi * j / 20 for j in range(21)]]
        doc.add("Flame", Shape(_smooth_closed(fl2[::3] + [fl2[-1]], 0.6), fill="#FB5607"))
    return doc, _info("number_candles", cols, bg)


# ---------------------------------------------------------------- street of townhouses
STREET = [["#F4A261", "#E76F51", "#2A9D8F", "#E9C46A", "#8AB17D", "#B56576"], ["#F7B2BD", "#A0C4FF", "#FFD6A5", "#CAFFBF", "#BDB2FF", "#FFADAD"],
          ["#D62828", "#F77F00", "#FCBF49", "#003049", "#669BBC", "#8D99AE"]]


def _cloud(cx, cy, s):
    return _P._clip([_ellipse(cx - s * 0.5, cy + s * 0.1, s * 0.45, s * 0.32), _ellipse(cx, cy - s * 0.12, s * 0.55, s * 0.45),
                     _ellipse(cx + s * 0.55, cy + s * 0.08, s * 0.42, s * 0.33),
                     [(cx - s * 0.9, cy + s * 0.15), (cx + s * 0.95, cy + s * 0.15), (cx + s * 0.95, cy + s * 0.42), (cx - s * 0.9, cy + s * 0.42)]], [], "or")


def _tree(doc, x, base, h, leaf, trunk, kind):
    doc.add("Trees", Shape(rect(x - h * 0.05, base - h * 0.45, h * 0.1, h * 0.45), fill=trunk))
    if kind == "round":
        crown = _P._clip([_ellipse(x, base - h * 0.72, h * 0.32, h * 0.3), _ellipse(x - h * 0.2, base - h * 0.55, h * 0.22, h * 0.2),
                          _ellipse(x + h * 0.2, base - h * 0.56, h * 0.22, h * 0.2)], [], "or")
        doc.add("Trees", Shape(_rp(crown), fill=leaf))
        doc.add("Trees", Shape(polygon(_ellipse(x - h * 0.1, base - h * 0.8, h * 0.1, h * 0.08)), fill=_mix(leaf, "#FFFFFF", 0.25)))
    else:                                             # a tall cone
        doc.add("Trees", Shape(polygon([(x, base - h * 1.05), (x + h * 0.24, base - h * 0.38), (x - h * 0.24, base - h * 0.38)]), fill=leaf))


def _lamp(doc, x, base, h, ink, glow):
    doc.add("Street", Shape(rect(x - h * 0.02, base - h, h * 0.04, h), fill=ink))
    doc.add("Street", Shape(rect(x - h * 0.05, base - h * 0.04, h * 0.1, h * 0.04), fill=ink))
    doc.add("Street", Shape(polygon([(x - h * 0.08, base - h), (x + h * 0.08, base - h), (x + h * 0.05, base - h * 1.12), (x - h * 0.05, base - h * 1.12)]), fill=glow, stroke=ink, width=h * 0.015))
    doc.add("Street", Shape(polygon([(x - h * 0.09, base - h * 1.12), (x + h * 0.09, base - h * 1.12), (x, base - h * 1.2)]), fill=ink))


def _window(doc, wx, wy, ww, wh, style, frame, glass, shut, box):
    if style == "arch":
        pts = _arc(wx + ww / 2, wy + ww / 2, ww / 2, ww / 2, math.pi, math.tau, 16) + [(wx + ww, wy + wh), (wx, wy + wh)]
        doc.add("Windows", Shape(polygon(pts), fill=glass, stroke=frame, width=ww * 0.1))
    elif style == "round":
        r = min(ww, wh) / 2
        doc.add("Windows", Shape(circle(wx + ww / 2, wy + wh / 2, r), fill=glass, stroke=frame, width=ww * 0.1))
        doc.add("Windows", Shape(polygon([(wx + ww / 2 - r, wy + wh / 2), (wx + ww / 2 + r, wy + wh / 2)], closed=False), stroke=frame, width=ww * 0.07))
        return
    else:
        doc.add("Windows", Shape(rect(wx, wy, ww, wh), fill=glass, stroke=frame, width=ww * 0.1))
    doc.add("Windows", Shape(polygon([(wx + ww / 2, wy + (ww / 2 if style == "arch" else 0)), (wx + ww / 2, wy + wh)], closed=False), stroke=frame, width=ww * 0.07))
    doc.add("Windows", Shape(polygon([(wx, wy + wh * 0.55), (wx + ww, wy + wh * 0.55)], closed=False), stroke=frame, width=ww * 0.07))
    if shut:
        for sd in (-1, 1):
            sx = wx - ww * 0.42 if sd < 0 else wx + ww * 1.02
            doc.add("Windows", Shape(rect(sx, wy, ww * 0.4, wh), fill=shut))
            for q in range(4):
                doc.add("Windows", Shape(polygon([(sx + ww * 0.06, wy + wh * (0.2 + q * 0.2)), (sx + ww * 0.34, wy + wh * (0.2 + q * 0.2))], closed=False),
                                         stroke=_shade(shut, 0.75), width=ww * 0.04))
    if box:
        doc.add("Windows", Shape(rect(wx - ww * 0.12, wy + wh, ww * 1.24, wh * 0.16), fill=_shade(frame, 0.85)))
        for q in range(5):
            doc.add("Windows", Shape(circle(wx + ww * (0.0 + q * 0.25), wy + wh * 0.98, ww * 0.1), fill=box[q % len(box)]))


def _townhouse(doc, rng, x, w, h, ground, c, glass, ink, flowers):
    top = ground - h
    dark = _shade(c, 0.72)
    trim = _mix(c, "#FFFFFF", 0.55)
    roof = rng.choice(["gable", "flat", "step", "round", "mansard"])
    doc.add("Houses", Shape(rect(x, top, w, h), fill=c))
    if roof == "gable":
        if rng.random() < 0.6:
            doc.add("Houses", Shape(rect(x + w * 0.65, top - w * 0.5, w * 0.12, w * 0.3), fill=dark))      # chimney
        doc.add("Houses", Shape(polygon([(x - w * 0.04, top + 1), (x + w / 2, top - w * 0.45), (x + w * 1.04, top + 1)]), fill=dark))
        doc.add("Houses", Shape(polygon([(x + w * 0.08, top), (x + w / 2, top - w * 0.33), (x + w * 0.92, top)]), fill=c))
        doc.add("Houses", Shape(circle(x + w / 2, top - w * 0.12, w * 0.07), fill=glass, stroke=trim, width=w * 0.02))
    elif roof == "flat":
        doc.add("Houses", Shape(rect(x - w * 0.03, top - h * 0.03, w * 1.06, h * 0.045), fill=trim))
        for q in range(6):
            doc.add("Houses", Shape(rect(x + w * (0.05 + q * 0.16), top + h * 0.015, w * 0.06, h * 0.025), fill=trim))
    elif roof == "step":
        for j in range(4):
            sw = w * (1 - j * 0.22)
            doc.add("Houses", Shape(rect(x + (w - sw) / 2, top - (j + 1) * w * 0.09, sw, w * 0.1), fill=c))
        doc.add("Houses", Shape(rect(x + w * 0.4, top - w * 0.36, w * 0.2, w * 0.08), fill=trim))
    elif roof == "round":
        doc.add("Houses", Shape(polygon(_arc(x + w / 2, top, w / 2, w * 0.3, math.pi, math.tau, 24)), fill=c))
        doc.add("Houses", Shape(polygon(_arc(x + w / 2, top, w / 2, w * 0.3, math.pi, math.tau, 24), closed=False), stroke=trim, width=w * 0.03))
        doc.add("Houses", Shape(circle(x + w / 2, top - w * 0.12, w * 0.08), fill=glass, stroke=trim, width=w * 0.02))
    else:  # mansard roof with dormers
        doc.add("Houses", Shape(polygon([(x - w * 0.03, top + 1), (x + w * 0.1, top - w * 0.32), (x + w * 0.9, top - w * 0.32), (x + w * 1.03, top + 1)]), fill=dark))
        for q in (0.3, 0.7):
            doc.add("Houses", Shape(rect(x + w * q - w * 0.08, top - w * 0.26, w * 0.16, w * 0.2), fill=glass, stroke=trim, width=w * 0.025))
    # floors: a cornice line between, one window style per house
    shop = rng.random() < 0.35
    style = rng.choice(["plain", "arch", "plain", "arch", "round"])
    shut = _shade(c, 0.6) if (style != "round" and rng.random() < 0.4) else None
    box = flowers if rng.random() < 0.45 else None
    base_h = h * (0.28 if shop else 0.22)
    floors = max(2, int((h - base_h) / (w * 0.5)))
    fh = (h - base_h) / floors
    wc = 2 if shut or w < doc.width * 0.12 else 3
    for fl in range(floors):
        fy = top + fl * fh
        if fl:
            doc.add("Houses", Shape(rect(x, fy - h * 0.006, w, h * 0.012), fill=trim))
        for cc in range(wc):
            ww = w * (0.15 if shut else 0.19)
            wh = fh * 0.58
            wx = x + w * (cc + 0.5) / wc - ww / 2
            _window(doc, wx, fy + fh * 0.2, ww, wh, style, trim, glass, shut, box if fl == floors - 1 else None)
    doc.add("Houses", Shape(rect(x - w * 0.02, ground - base_h - h * 0.012, w * 1.04, h * 0.024), fill=trim))
    if shop:
        # a shop front: a big window, a door and a striped awning
        sw_ = w * 0.84
        sx = x + w * 0.08
        sy = ground - base_h + base_h * 0.32
        doc.add("Shop", Shape(rect(sx, sy, sw_ * 0.62, base_h * 0.55), fill=glass, stroke=trim, width=w * 0.02))
        doc.add("Shop", Shape(rect(sx + sw_ * 0.7, sy, sw_ * 0.3, base_h * 0.68), fill=dark, stroke=trim, width=w * 0.02))
        aw_y = ground - base_h + base_h * 0.05
        stripes = 7
        awning = rng.choice(["#E63946", "#2A9D8F", "#264653", "#F4A261"])
        for q in range(stripes):
            ax = x + w * 0.02 + q * w * 0.96 / stripes
            col = "#FFFFFF" if q % 2 else awning
            doc.add("Shop", Shape(polygon([(ax, aw_y), (ax + w * 0.96 / stripes, aw_y), (ax + w * 0.96 / stripes, aw_y + base_h * 0.2),
                                           (ax + w * 0.48 / stripes, aw_y + base_h * 0.26), (ax, aw_y + base_h * 0.2)]), fill=col))
    else:
        dw, dh = w * 0.2, base_h * 0.8
        dx = x + w * rng.choice([0.3, 0.5, 0.7]) - dw / 2
        doc.add("Doors", Shape(rect(dx - w * 0.05, ground - h * 0.02, dw + w * 0.1, h * 0.02), fill=_shade(trim, 0.85)))     # step
        doc.add("Doors", Shape(polygon(_arc(dx + dw / 2, ground - dh + dw / 2, dw / 2, dw / 2, math.pi, math.tau, 16) + [(dx + dw, ground - h * 0.02), (dx, ground - h * 0.02)]),
                               fill=_shade(c, 0.5), stroke=trim, width=w * 0.02))
        doc.add("Doors", Shape(circle(dx + dw * 0.78, ground - dh * 0.45, w * 0.014), fill="#F2C14E"))
        wx2 = dx + dw + w * 0.08 if dx + dw / 2 < x + w * 0.6 else dx - w * 0.28
        _window(doc, wx2, ground - base_h + base_h * 0.2, w * 0.2, base_h * 0.5, "plain", trim, glass, None, None)


def _suburban(doc, rng, x, w, ground, c, roof_c, glass, ink):
    """A detached family house: pitched roof, a porch or garage, windows, a door."""
    h = w * rng.uniform(0.45, 0.6)
    two = rng.random() < 0.5
    if two:
        h *= 1.45
    top = ground - h
    trim = "#FFFFFF"
    doc.add("Houses", Shape(rect(x, top, w, h), fill=c))
    if rng.random() < 0.5:
        doc.add("Houses", Shape(rect(x + w * 0.7, top - w * 0.32, w * 0.1, w * 0.25), fill=_shade(roof_c, 0.85)))
    doc.add("Houses", Shape(polygon([(x - w * 0.07, top + 2), (x + w / 2, top - w * 0.36), (x + w * 1.07, top + 2)]), fill=roof_c))
    doc.add("Houses", Shape(circle(x + w / 2, top - w * 0.13, w * 0.05), fill=glass, stroke=trim, width=w * 0.015))
    garage = rng.random() < 0.5
    door_x = x + w * (0.22 if garage else 0.45)
    dw, dh = w * 0.13, min(h * 0.45, w * 0.24)
    doc.add("Doors", Shape(rect(door_x, ground - dh, dw, dh), fill=_shade(c, 0.5), stroke=trim, width=w * 0.012))
    doc.add("Doors", Shape(circle(door_x + dw * 0.8, ground - dh * 0.45, w * 0.01), fill="#F2C14E"))
    # porch roof over the door
    doc.add("Houses", Shape(polygon([(door_x - w * 0.06, ground - dh - w * 0.01), (door_x + dw / 2, ground - dh - w * 0.09),
                                     (door_x + dw + w * 0.06, ground - dh - w * 0.01)]), fill=roof_c))
    if garage:
        gx, gw, gh = x + w * 0.5, w * 0.42, min(h * 0.5, w * 0.27)
        doc.add("Doors", Shape(rect(gx, ground - gh, gw, gh), fill="#E9ECEF", stroke=trim, width=w * 0.012))
        for q in range(4):
            doc.add("Doors", Shape(polygon([(gx, ground - gh + gh * (q + 1) / 5), (gx + gw, ground - gh + gh * (q + 1) / 5)], closed=False),
                                   stroke="#C9CED6", width=w * 0.008))
    else:
        for q in (0.18, 0.76):
            _window(doc, x + w * q - w * 0.07, ground - h * (0.4 if not two else 0.27), w * 0.14, w * 0.13, "plain", trim, glass, None, None)
    if two:
        for q in (0.25, 0.5, 0.75):
            _window(doc, x + w * q - w * 0.06, top + h * 0.12, w * 0.12, w * 0.13, "plain", trim, glass,
                    _shade(c, 0.65) if q != 0.5 else None, None)
    return door_x + dw / 2                            # the door's centre, for the front path


_FORCE_STREET = None     # for testing one look


def street_houses(rng, W, H, pal=None):
    look = _FORCE_STREET or rng.choice(["town", "town", "suburb"])
    cols = list(rng.choice(STREET))
    rng.shuffle(cols)
    sky = rng.choice(["#CDEBF7", "#FDF0D5", "#E4E9F2", "#D7F0F5"])
    doc = Doc(W, H, sky)
    ink = "#2B2D42"
    glass = rng.choice(["#FFF3C4", "#DFF1FF", "#CFE8F7"])
    leaf = rng.choice(["#5C9E6E", "#7CB07F", "#4F8A5B"])
    trunk = "#7A5236"
    flowers = ["#E63946", "#F4A261", "#FFB4C2", "#FFFFFF"]
    # sky: a sun and a few clouds
    doc.add("Sky", Shape(circle(W * rng.uniform(0.7, 0.9), H * 0.14, H * 0.06), fill="#FFD166"))
    for j in range(rng.randint(2, 4)):
        doc.add("Sky", Shape(_rp(_cloud(W * rng.uniform(0.05, 0.95), H * rng.uniform(0.07, 0.25), H * rng.uniform(0.04, 0.07))), fill="#FFFFFF"))
    if look == "town":
        ground = H * 0.8
        x = 0.0
        i = 0
        while x < W:
            w = W * rng.uniform(0.11, 0.15)
            if W - x - w < W * 0.07:
                w = W - x
            h = H * rng.uniform(0.32, 0.5)
            _townhouse(doc, rng, x, w, h, ground, cols[i % len(cols)], glass, ink, flowers)
            x += w
            i += 1
        doc.add("Street", Shape(rect(0, ground, W, H * 0.045), fill="#D3D6DD"))
        doc.add("Street", Shape(rect(0, ground + H * 0.045, W, H * 0.01), fill="#A9AEB8"))
        doc.add("Street", Shape(rect(0, ground + H * 0.055, W, H), fill="#5C6270"))
        for j in range(12):
            doc.add("Street", Shape(rect(j * W / 12 + W * 0.02, ground + H * 0.12, W / 24, H * 0.012), fill="#F1F1F1"))
        # trees and lamps on the pavement
        for j in range(rng.randint(3, 5)):
            tx = W * (0.1 + j * 0.8 / 4) + rng.uniform(-0.03, 0.03) * W
            if j % 2:
                _lamp(doc, tx, ground + H * 0.03, H * 0.2, ink, "#FFE8A3")
            else:
                _tree(doc, tx, ground + H * 0.035, H * 0.15, leaf, trunk, "round")
    else:
        ground = H * 0.66
        doc.add("Lawn", Shape(rect(0, ground, W, H), fill="#9BCB7D"))
        n = 3 if W / H < 1.7 else 4
        gap = W * 0.05
        hw = (W - gap * (n + 1)) / n
        for i in range(n):
            x = gap + i * (hw + gap)
            hx0, hww = x + hw * 0.08, hw * 0.84
            dxc = _suburban(doc, rng, hx0, hww, ground, cols[i % len(cols)], _shade(cols[(i + 2) % len(cols)], 0.7), glass, ink)
            # a path from the front door down to the gate
            doc.add("Lawn", Shape(polygon([(dxc - hww * 0.06, ground), (dxc + hww * 0.06, ground), (dxc + hww * 0.1, ground + H * 0.13),
                                           (dxc - hww * 0.1, ground + H * 0.13)]), fill="#E6DCC8"))
            # bushes in front of each house, a tree between houses
            for q in range(3):
                doc.add("Lawn", Shape(polygon(_ellipse(x + hw * (0.15 + q * 0.32), ground + H * 0.005, hw * 0.08, hw * 0.06)), fill=leaf))
            if i < n - 1 and rng.random() < 0.75:
                _tree(doc, x + hw + gap / 2, ground + H * 0.03, H * 0.3, leaf, trunk, rng.choice(["round", "cone"]))
        # picket fence along the front, then the pavement and the street
        fy = ground + H * 0.13
        doc.add("Fence", Shape(rect(0, fy - H * 0.035, W, H * 0.008), fill="#FFFFFF"))
        doc.add("Fence", Shape(rect(0, fy - H * 0.015, W, H * 0.008), fill="#FFFFFF"))
        px_ = 0.0
        while px_ < W:
            doc.add("Fence", Shape(polygon([(px_, fy), (px_, fy - H * 0.05), (px_ + H * 0.007, fy - H * 0.058), (px_ + H * 0.014, fy - H * 0.05), (px_ + H * 0.014, fy)]), fill="#FFFFFF"))
            px_ += H * 0.026
        doc.add("Street", Shape(rect(0, fy, W, H * 0.04), fill="#D3D6DD"))
        doc.add("Street", Shape(rect(0, fy + H * 0.04, W, H), fill="#5C6270"))
        for j in range(12):
            doc.add("Street", Shape(rect(j * W / 12 + W * 0.02, fy + H * 0.12, W / 24, H * 0.012), fill="#F1F1F1"))
    return doc, _info("street_houses", cols[:4], sky, "large_digital",
                      extra={"subject": "Street With Row Of Colorful Townhouses" if look == "town" else "Suburban Street With Family Houses"})


# ---------------------------------------------------------------- pile of gifts
GIFTS = [["#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#1D3557", "#FFB703"], ["#FF8FAB", "#FFC2D1", "#CDB4DB", "#A2D2FF", "#FFE5A3", "#B8F2E6"],
         ["#C1121F", "#2D6A4F", "#D4A84B", "#F2E8D5", "#40916C", "#9D0208"]]


def _gift(doc, x, base, w, h, paper, rib, pattern):
    top = base - h
    doc.add("Gifts", Shape(rect(x, top + h * 0.18, w, h * 0.82), fill=paper))
    if pattern == "dots":
        for j in range(14):
            px = x + w * (0.12 + (j % 4) * 0.25 + (0.12 if (j // 4) % 2 else 0))
            py = top + h * (0.32 + (j // 4) * 0.2)
            if px < x + w * 0.95 and py < base - h * 0.05:
                doc.add("Gifts", Shape(circle(px, py, w * 0.035), fill=_mix(paper, "#FFFFFF", 0.5)))
    elif pattern == "stripes":
        st = []
        for j in range(-6, 12):
            sx = x + j * w * 0.16
            st.append([(sx, top + h * 0.18), (sx + w * 0.06, top + h * 0.18), (sx + w * 0.06 + h * 0.4, base), (sx + h * 0.4, base)])
        cut = _P._clip([[(x, top + h * 0.18), (x + w, top + h * 0.18), (x + w, base), (x, base)]], st, "and")
        if cut:
            doc.add("Gifts", Shape(_rp(cut), fill=_mix(paper, "#FFFFFF", 0.4)))
    doc.add("Gifts", Shape(rect(x - w * 0.04, top + h * 0.08, w * 1.08, h * 0.16), fill=_shade(paper, 0.85)))      # lid
    doc.add("Gifts", Shape(rect(x + w * 0.44, top + h * 0.08, w * 0.12, h * 0.92), fill=rib))
    doc.add("Gifts", Shape(rect(x - w * 0.04, top + h * 0.5, w * 1.08, h * 0.1), fill=rib)) if h > w * 0.9 else None
    for sd in (-1, 1):
        loop = _ellipse(x + w / 2 + sd * w * 0.14, top + h * 0.02, w * 0.16, w * 0.09, sd * -0.45, 32)
        doc.add("Gifts", Shape(polygon(loop), fill=rib))
        doc.add("Gifts", Shape(polygon(_ellipse(x + w / 2 + sd * w * 0.14, top + h * 0.02, w * 0.07, w * 0.035, sd * -0.45, 24)), fill=_shade(rib, 0.75)))
    doc.add("Gifts", Shape(circle(x + w / 2, top + h * 0.06, w * 0.06), fill=_shade(rib, 0.85)))


def gift_pile(rng, W, H, pal=None):
    cols = rng.choice(GIFTS)
    bg = rng.choice(["#FFFFFF", "#FDF6EC", "#EAF4F4"])
    doc = Doc(W, H, bg)
    base = H * 0.9
    doc.add("Floor", Shape(polygon(_ellipse(W / 2, base, W * 0.38, H * 0.035)), fill=_shade(bg, 0.9)))
    rows = [4, 3, 2, 1]
    unit = W * 0.15
    y = base
    for ri, n in enumerate(rows):
        ws = [unit * rng.uniform(0.75, 1.05) for _ in range(n)]
        hrow = unit * rng.uniform(0.62, 0.9) * (1 - ri * 0.08)
        hs = [hrow] * n                               # one height per row, so each row sits flat on the one below
        total = sum(ws) + unit * 0.04 * (n - 1)
        x = W / 2 - total / 2
        for j in range(n):
            paper = cols[(ri * 3 + j) % len(cols)]
            rib = cols[(ri * 3 + j + 2) % len(cols)]
            if rib == paper:
                rib = cols[(ri * 3 + j + 3) % len(cols)]
            _gift(doc, x, y, ws[j], hs[j], paper, rib, rng.choice(["plain", "dots", "stripes"]))
            x += ws[j] + unit * 0.04
        y -= hrow * 0.97
        unit *= 0.92
    return doc, _info("gift_pile", cols[:4], bg)


# ---------------------------------------------------------------- web buttons with a hand cursor
def _hand_cursor(cx, cy, s):
    """The pointing-hand cursor, as rings: index finger up, three folded fingers, thumb, cuff."""
    parts = [_capsule((cx, cy - s * 0.1), (cx, cy - s * 0.95), s * 0.13)]
    for j, dx in enumerate((0.26, 0.5, 0.72)):
        parts.append(_capsule((cx + dx * s, cy - s * 0.05), (cx + dx * s, cy - s * (0.38 - j * 0.04)), s * 0.12))
    parts.append(P_rr(cx - s * 0.14, cy - s * 0.3, s * 1.0, s * 0.85, s * 0.28))
    parts.append(_capsule((cx - s * 0.1, cy + s * 0.15), (cx - s * 0.42, cy - s * 0.12), s * 0.12))
    return _P._clip(parts, [], "or")


def web_buttons(rng, W, H, pal=None):
    cols = rng.choice([["#2563EB", "#16A34A", "#F97316", "#DC2626", "#7C3AED", "#0EA5E9"],
                       ["#FF5A5F", "#00A699", "#FC642D", "#484848", "#8E44AD", "#F7B731"]])
    bg = rng.choice(["#FFFFFF", "#F3F4F6"])
    ink = "#111827"
    doc = Doc(W, H, bg)
    labels = rng.sample(["CLICK HERE", "BUY NOW", "DOWNLOAD", "SUBSCRIBE", "LEARN MORE", "SIGN UP", "ORDER NOW", "GET STARTED",
                         "BOOK NOW", "JOIN NOW"], 6)
    nx, ny = 2, 3
    cw, ch = W / nx, H / ny
    for i, lab in enumerate(labels):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        bw, bh = cw * 0.62, ch * 0.36
        c = cols[i % len(cols)]
        style = ["solid", "solid", "outline", "shadow", "solid", "gradient"][i]
        x0, y0 = cx - bw / 2, cy - bh / 2
        if style == "shadow":
            doc.add("Buttons", Shape(polygon(_rr(x0 + bh * 0.08, y0 + bh * 0.12, bw, bh, bh / 2)), fill=_shade(c, 0.6)))
        if style == "outline":
            doc.add("Buttons", Shape(polygon(_rr(x0, y0, bw, bh, bh / 2)), fill=bg, stroke=c, width=bh * 0.08))
            tc = c
        else:
            doc.add("Buttons", Shape(polygon(_rr(x0, y0, bw, bh, bh / 2)), fill=c))
            if style == "gradient":
                doc.add("Buttons", Shape(polygon(_rr(x0, y0, bw, bh * 0.5, bh * 0.25)), fill=_mix(c, "#FFFFFF", 0.18)))
            tc = "#FFFFFF"
        _txt(doc, "Text", "montserrat_bold", lab, cx - bh * 0.15, cy, bh * 0.28, bw * 0.7, tc)
        # a small arrow at the right end
        ax = x0 + bw - bh * 0.42
        doc.add("Text", Shape(polygon([(ax - bh * 0.08, cy - bh * 0.14), (ax + bh * 0.08, cy), (ax - bh * 0.08, cy + bh * 0.14)], closed=False),
                              stroke=tc, width=bh * 0.07, cap="round", join="round"))
        if i in (0, 3):                               # the hand cursor clicking, with little click lines
            hx, hy = x0 + bw - bh * 0.42, y0 + bh * 1.35   # finger tip on the arrow, clear of the label
            hs = bh * 0.75
            hand = _hand_cursor(hx, hy, hs)
            doc.add("Cursor", Shape(_rp(hand), fill="#FFFFFF", stroke=ink, width=hs * 0.07, join="round"))
            tx, ty = hx, hy - hs * 1.08                # the fingertip
            for a in (-1.25, -0.6, 0.05):               # click lines fanning out to the right, clear of the label
                doc.add("Cursor", Shape(polygon([(tx + math.cos(a) * hs * 0.32, ty + math.sin(a) * hs * 0.32),
                                                 (tx + math.cos(a) * hs * 0.6, ty + math.sin(a) * hs * 0.6)], closed=False),
                                        stroke=ink, width=hs * 0.07, cap="round"))
    return doc, _info("web_buttons", cols[:4], bg)


STYLES.update({"boarding_pass": "Boarding pass ticket templates", "number_candles": "Birthday number candles 0 to 9",
               "street_houses": "Street of colorful townhouses", "gift_pile": "Pile of wrapped gift boxes",
               "web_buttons": "Web buttons with a hand cursor (Click here, Buy now...)"})
SUBJECTS.update({
    "boarding_pass": ("Boarding Pass Ticket Templates", ["boarding pass", "airline ticket", "flight", "travel", "airplane",
                                                         "ticket template", "airport", "vacation", "trip", "barcode"]),
    "number_candles": ("Birthday Number Candles Set From 0 To 9", ["birthday candles", "numbers", "birthday", "anniversary", "party",
                                                                   "cake", "celebration", "candle", "age", "flame"]),
    "street_houses": ("Street With Row Of Colorful Townhouses", ["houses", "street", "townhouses", "city", "town", "architecture",
                                                                 "building", "neighborhood", "real estate", "facade"]),
    "gift_pile": ("Pile Of Wrapped Gift Boxes With Bows", ["gift", "present", "gift box", "birthday", "christmas", "surprise",
                                                           "bow", "ribbon", "holiday", "celebration"]),
    "web_buttons": ("Web Buttons Set With Hand Cursor Click Here And Buy Now", ["button", "click here", "buy now", "web button",
                                                                                "call to action", "cursor", "ui", "website",
                                                                                "download", "subscribe"]),
})
GENERATORS.update({"boarding_pass": boarding_pass, "number_candles": number_candles, "street_houses": street_houses,
                   "gift_pile": gift_pile, "web_buttons": web_buttons})


# ================================================================ fifth batch
def _leaf_shape(cx, cy, s, ang=0.0):
    """A leaf with a centre vein, as (outline ring, vein line)."""
    pts = []
    for side in (1, -1):
        for j in range(21):
            t = j / 20 if side == 1 else 1 - j / 20
            off = math.sin(math.pi * t) ** 0.9 * s * 0.38 * side
            px, py = -s + 2 * s * t, off
            pts.append((cx + px * math.cos(ang) - py * math.sin(ang), cy + px * math.sin(ang) + py * math.cos(ang)))
    vein = [(cx + (-s * 0.85) * math.cos(ang), cy + (-s * 0.85) * math.sin(ang)), (cx + s * 0.8 * math.cos(ang), cy + s * 0.8 * math.sin(ang))]
    return pts, vein


ECO = [["#2D6A4F", "#95D5B2", "#F1FAEE"], ["#386641", "#A7C957", "#F2E8CF"], ["#1B4332", "#74C69D", "#FFFFFF"],
       ["#3A5A40", "#DAD7CD", "#FAF9F6"]]


def eco_badges(rng, W, H, pal=None):
    dark, light, paper = rng.choice(ECO)
    bg = rng.choice([paper, "#FFFFFF"])
    doc = Doc(W, H, bg)
    words = [("100% VEGAN", "PLANT BASED"), ("ORGANIC", "NATURAL PRODUCT"), ("GLUTEN FREE", "HEALTHY FOOD"),
             ("ECO FRIENDLY", "SAVE THE PLANET"), ("NON GMO", "NATURAL"), ("FRESH", "FARM PRODUCT")]
    nx, ny = 3, 2
    cw, ch = W / nx, H / ny
    for i, (top, bottom) in enumerate(words):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.5) * ch
        r = min(cw, ch) * 0.4
        filled = i % 2 == 0
        ring_c = dark
        if filled:
            doc.add("Badges", Shape(circle(cx, cy, r), fill=dark))
            doc.add("Badges", Shape(circle(cx, cy, r * 0.93), stroke=paper, width=r * 0.02))
            doc.add("Badges", Shape(circle(cx, cy, r * 0.62), fill=paper))
            tc, inner = paper, dark
        else:
            doc.add("Badges", Shape(circle(cx, cy, r), stroke=ring_c, width=r * 0.05))
            doc.add("Badges", Shape(circle(cx, cy, r * 0.62), stroke=ring_c, width=r * 0.025))
            tc, inner = dark, dark
        _arc_text(doc, "Text", top, cx, cy, r * 0.8, -math.pi / 2, r * 0.13, tc)
        _arc_text(doc, "Text", bottom, cx, cy, r * 0.8, math.pi / 2, r * 0.1, tc, font="montserrat", inside=True)
        for sd in (-1, 1):                            # small stars between the two lines of text
            doc.add("Badges", Shape(star(cx + sd * r * 0.8, cy, r * 0.05, r * 0.02, 5), fill=tc))
        # the middle: one or two leaves
        if i % 3 == 0:
            for sd in (-1, 1):
                leaf, vein = _leaf_shape(cx + sd * r * 0.16, cy - r * 0.05, r * 0.26, -math.pi / 2 + sd * 0.6)
                doc.add("Badges", Shape(polygon(leaf), fill=light if not filled else dark))
                doc.add("Badges", Shape(polygon(vein, closed=False), stroke=paper if not filled else light, width=r * 0.02, cap="round"))
            doc.add("Badges", Shape(polygon([(cx, cy + r * 0.12), (cx, cy + r * 0.32)], closed=False), stroke=inner, width=r * 0.035, cap="round"))
        else:
            leaf, vein = _leaf_shape(cx, cy, r * 0.38, -math.pi / 4)
            doc.add("Badges", Shape(polygon(leaf), fill=light if not filled else dark))
            doc.add("Badges", Shape(polygon(vein, closed=False), stroke=paper if not filled else light, width=r * 0.025, cap="round"))
    return doc, _info("eco_badges", [dark, light], bg)


# ---------------------------------------------------------------- food truck
def _food_icon(doc, kind, x, y, r, acc, body, ink):
    if kind == "burger":
        doc.add("Text", Shape(polygon(_arc(x, y - r * 0.05, r * 0.9, r * 0.75, math.pi, math.tau, 20)), fill="#E9A23B"))
        doc.add("Text", Shape(rect(x - r * 0.95, y + r * 0.05, r * 1.9, r * 0.18), fill="#6BBF59"))
        doc.add("Text", Shape(polygon(_rr(x - r * 0.9, y + r * 0.23, r * 1.8, r * 0.28, r * 0.12)), fill="#7B3F1E"))
        doc.add("Text", Shape(polygon(_rr(x - r * 0.9, y + r * 0.5, r * 1.8, r * 0.3, r * 0.14)), fill="#E9A23B"))
    elif kind == "ice cream":
        doc.add("Text", Shape(polygon([(x - r * 0.45, y), (x + r * 0.45, y), (x, y + r * 1.0)]), fill="#E9B872"))
        doc.add("Text", Shape(circle(x, y - r * 0.25, r * 0.5), fill="#F7A1C4"))
        doc.add("Text", Shape(circle(x, y - r * 0.8, r * 0.12), fill="#E63946"))
    elif kind == "coffee":
        doc.add("Text", Shape(polygon([(x - r * 0.55, y - r * 0.55), (x + r * 0.55, y - r * 0.55), (x + r * 0.42, y + r * 0.8), (x - r * 0.42, y + r * 0.8)]), fill="#FFFFFF", stroke=ink, width=r * 0.08))
        doc.add("Text", Shape(rect(x - r * 0.62, y - r * 0.75, r * 1.24, r * 0.22), fill="#6F4E37"))
        doc.add("Text", Shape(rect(x - r * 0.5, y - r * 0.05, r * 1.0, r * 0.3), fill=body))
    elif kind == "tacos":
        doc.add("Text", Shape(polygon(_arc(x, y + r * 0.45, r, r, math.pi, math.tau, 20)), fill="#F4C95D"))
        for q in range(5):
            doc.add("Text", Shape(circle(x - r * 0.7 + q * r * 0.35, y + r * 0.0 - (0.15 if q % 2 else 0) * r, r * 0.16), fill=["#6BBF59", "#E63946"][q % 2]))
    else:  # pizza slice
        doc.add("Text", Shape(polygon([(x - r * 0.8, y - r * 0.7), (x + r * 0.8, y - r * 0.7), (x, y + r * 0.95)]), fill="#F6C453"))
        doc.add("Text", Shape(rect(x - r * 0.85, y - r * 0.85, r * 1.7, r * 0.2), fill="#C8814A"))
        for (dx, dy) in [(-0.3, -0.35), (0.25, -0.3), (0.0, 0.15)]:
            doc.add("Text", Shape(circle(x + dx * r, y + dy * r, r * 0.13), fill="#D62828"))



TRUCK = [("#E63946", "#F1FAEE", "#FFB703"), ("#2A9D8F", "#FFFFFF", "#F4A261"), ("#FFB703", "#FFFFFF", "#E63946"),
         ("#264653", "#F1FAEE", "#E9C46A"), ("#F28482", "#FFFFFF", "#84A59D")]


def food_truck(rng, W, H, pal=None):
    body, white, acc = rng.choice(TRUCK)
    kind = rng.choice(["burger", "ice cream", "coffee", "tacos", "pizza"])
    bg = rng.choice(["#EAF4F4", "#FDF6EC", "#E8F1FB"])
    ink = "#2B2D42"
    doc = Doc(W, H, bg)
    s = min(W / 3.4, H / 2.0)
    x0, gy = W / 2 - s * 1.45, H / 2 + s * 0.62
    # ground shadow
    doc.add("Truck", Shape(polygon(_ellipse(W / 2, gy + s * 0.04, s * 1.6, s * 0.06)), fill=_shade(bg, 0.85)))
    # body: the box at the back, the cab at the front
    doc.add("Truck", Shape(polygon(_rr(x0, gy - s * 1.15, s * 2.1, s * 1.0, s * 0.08)), fill=body))
    cab = [(x0 + s * 2.05, gy - s * 0.95), (x0 + s * 2.55, gy - s * 0.95), (x0 + s * 2.85, gy - s * 0.55), (x0 + s * 2.9, gy - s * 0.15),
           (x0 + s * 2.9, gy - s * 0.15), (x0 + s * 2.05, gy - s * 0.15)]
    doc.add("Truck", Shape(polygon(cab), fill=body))
    doc.add("Truck", Shape(polygon([(x0 + s * 2.15, gy - s * 0.88), (x0 + s * 2.5, gy - s * 0.88), (x0 + s * 2.74, gy - s * 0.56), (x0 + s * 2.15, gy - s * 0.56)]), fill="#BFE3F2"))
    doc.add("Truck", Shape(rect(x0, gy - s * 0.3, s * 2.9, s * 0.14), fill=_shade(body, 0.75)))
    doc.add("Truck", Shape(rect(x0 + s * 2.82, gy - s * 0.38, s * 0.1, s * 0.08), fill="#FFE8A3"))
    # serving window with an awning and a counter
    wx, wy, ww, wh = x0 + s * 0.25, gy - s * 0.98, s * 1.45, s * 0.5
    doc.add("Truck", Shape(rect(wx, wy, ww, wh), fill="#3D3B4E"))
    doc.add("Truck", Shape(rect(wx, wy + wh * 0.55, ww, wh * 0.04), fill="#55536A"))           # a shelf
    for j in range(4):                                # cups and a plate stack on the shelf
        cxp = wx + ww * (0.14 + j * 0.24)
        if j % 2 == 0:
            doc.add("Truck", Shape(polygon([(cxp - ww * 0.04, wy + wh * 0.3), (cxp + ww * 0.04, wy + wh * 0.3), (cxp + ww * 0.03, wy + wh * 0.55),
                                            (cxp - ww * 0.03, wy + wh * 0.55)]), fill=white if j else acc))
        else:
            for q in range(3):
                doc.add("Truck", Shape(rect(cxp - ww * 0.06, wy + wh * (0.5 - q * 0.05), ww * 0.12, wh * 0.035), fill=white))
    doc.add("Truck", Shape(rect(wx - s * 0.05, wy + wh, ww + s * 0.1, s * 0.06), fill=white))
    stripes = 8
    for j in range(stripes):
        ax = wx - s * 0.1 + j * (ww + s * 0.2) / stripes
        sw = (ww + s * 0.2) / stripes
        doc.add("Truck", Shape(polygon([(ax, wy - s * 0.18), (ax + sw, wy - s * 0.18), (ax + sw, wy - s * 0.02), (ax + sw / 2, wy + s * 0.04),
                                        (ax, wy - s * 0.02)]), fill=white if j % 2 else acc))
    # string lights along the awning
    for j in range(11):
        lx = wx - s * 0.05 + j * (ww + s * 0.1) / 10
        ly = wy - s * 0.2 - math.sin(math.pi * (j % 5) / 5) * s * 0.02
        doc.add("Truck", Shape(circle(lx, ly, s * 0.022), fill=["#FFD166", "#EF476F", "#06D6A0", "#FFFFFF"][j % 4]))
    # cab details: door, handle, mirror, bumper, wheel arches
    doc.add("Truck", Shape(polygon([(x0 + s * 2.1, gy - s * 0.9), (x0 + s * 2.1, gy - s * 0.32), (x0 + s * 2.62, gy - s * 0.32)], closed=False),
                           stroke=_shade(body, 0.7), width=s * 0.015))
    doc.add("Truck", Shape(rect(x0 + s * 2.18, gy - s * 0.5, s * 0.1, s * 0.03), fill=_shade(body, 0.6)))
    doc.add("Truck", Shape(rect(x0 + s * 2.76, gy - s * 0.78, s * 0.05, s * 0.14), fill=ink))
    doc.add("Truck", Shape(polygon(_rr(x0 + s * 2.75, gy - s * 0.2, s * 0.22, s * 0.1, s * 0.04)), fill="#9AA0A6"))
    for wxp in (x0 + s * 0.55, x0 + s * 2.4):
        doc.add("Truck", Shape(polygon(_arc(wxp, gy - s * 0.12, s * 0.27, s * 0.27, math.pi, math.tau, 20)), fill=_shade(body, 0.55)))
    # the sign on the roof
    sx, sw_, sh_ = x0 + s * 0.35, s * 1.25, s * 0.32
    doc.add("Truck", Shape(polygon(_rr(sx, gy - s * 1.55, sw_, sh_, sh_ * 0.2)), fill=white, stroke=ink, width=s * 0.02))
    word = {"burger": "BURGERS", "ice cream": "ICE CREAM", "coffee": "COFFEE", "tacos": "TACOS", "pizza": "PIZZA"}[kind]
    _txt(doc, "Text", "fredoka", word, sx + sw_ * 0.58, gy - s * 1.55 + sh_ / 2, sh_ * 0.5, sw_ * 0.66, body)
    _food_icon(doc, kind, sx + sw_ * 0.13, gy - s * 1.55 + sh_ / 2, sh_ * 0.36, acc, body, ink)
    for q in (0.2, 0.8):
        doc.add("Truck", Shape(rect(sx + sw_ * q - s * 0.015, gy - s * 1.23, s * 0.03, s * 0.08), fill=ink))
    # the menu board on the side
    doc.add("Truck", Shape(rect(x0 + s * 1.78, gy - s * 0.98, s * 0.22, s * 0.5), fill="#2F3E46"))
    for j in range(4):
        doc.add("Truck", Shape(rect(x0 + s * 1.82, gy - s * (0.9 - j * 0.1), s * 0.14, s * 0.02), fill="#FFFFFF"))
    # wheels
    for wxp in (x0 + s * 0.55, x0 + s * 2.4):
        doc.add("Truck", Shape(circle(wxp, gy - s * 0.12, s * 0.2), fill=ink))
        doc.add("Truck", Shape(circle(wxp, gy - s * 0.12, s * 0.09), fill="#D6D6D6"))
    sold = {"burger": "Burgers", "ice cream": "Ice Cream", "coffee": "Coffee", "tacos": "Tacos", "pizza": "Pizza"}[kind]
    return doc, _info("food_truck", [body, white, acc], bg, extra={"subject": f"{sold} Food Truck"})


STYLES.update({"eco_badges": "Vegan, organic and eco badges (round)", "food_truck": "Food truck (burgers, ice cream, coffee, tacos, pizza)"})
SUBJECTS.update({
    "eco_badges": ("Set Of Vegan, Organic And Eco Friendly Badges", ["vegan", "organic", "eco friendly", "green leaves", "natural",
                                                                    "badge", "label", "gluten free", "plant based", "healthy"]),
    "food_truck": ("Food Truck", ["food truck", "street food", "string lights", "fast food", "festival", "truck", "van", "business",
                                  "takeaway", "kiosk"]),
})
GENERATORS.update({"eco_badges": eco_badges, "food_truck": food_truck})

from . import refs7 as _r7   # noqa: E402
_r7.register(STYLES, GENERATORS, ('gift_bows', 'rainbow_doodles'))

from . import refs8 as _r8   # noqa: E402
_r8.register(STYLES, GENERATORS, ('soap_bubbles', 'ink_splatters'))
