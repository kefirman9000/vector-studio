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
                  ["art deco", "seamless pattern", "gatsby", "gold", "luxury", "1920s", "fan", "geometric",
                   "wallpaper", "elegant"]),
}


def _info(style, colors, bg, size_class="design_elements", extra=None):
    title, tags = SUBJECTS[style]
    d = {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
         "tags": tags + ["vector illustration", "set", "isolated", "trendy", "graphic design"],
         "colors": colors, "bg": bg, "size_class": size_class, "adobe_category": 8,
         "ss_categories": ["Backgrounds/Textures", "Objects"]}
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
