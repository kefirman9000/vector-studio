"""More art styles: retro rainbow arches, a bold abstract collage, dense risograph shapes, psychedelic 70s posters
and a Swiss grid poster."""
import math

from .core import (Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc,
                   star, shade, mix, luminance, hex_to_rgb, rgb_to_hex, blob)


def _bg_info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors,
            "bg": bg, "size_class": "large_digital"}


def _speckle(doc, rng, W, H, col, n=500, layer="Grain"):
    s = min(W, H)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = s * rng.uniform(0.0007, 0.0028)
        if rng.random() < 0.7:
            doc.add(layer, Shape(circle(x, y, r), fill=col))
        else:
            a = rng.uniform(0, math.tau)
            pts = [(x + math.cos(a + k * 2.2) * r * rng.uniform(0.8, 2.2), y + math.sin(a + k * 2.2) * r * rng.uniform(0.6, 1.4)) for k in range(3)]
            doc.add(layer, Shape(polygon(pts), fill=col))


# ============================================================================== retro rainbow arches
def _u(cx, top, R, bottom):
    p = Path()
    p.M(cx - R, bottom)
    p.L(cx - R, top + R)
    arc(cx, top + R, R, math.pi, 2 * math.pi, path=p, move=False)
    p.L(cx + R, bottom)
    return p


def rainbow_arches(rng, W, H, pal):
    s = min(W, H)
    sets = [["#F47B3A", "#D96C5F", "#F09B6B", "#E8E3D3", "#8FA3A3", "#C4776A", "#F2C9A5"],
            ["#E4572E", "#F3A65C", "#E9D8A6", "#94A89A", "#B05B3B", "#F5CBA7", "#6D8A96"],
            ["#D4A373", "#CCD5AE", "#E9EDC9", "#FAEDCD", "#B5838D", "#6B705C", "#E07A5F"],
            ["#FF6B35", "#F7C59F", "#EFEFD0", "#004E89", "#1A659E", "#D1495B", "#EDAE49"],
            ["#5B8E7D", "#BC4B51", "#F4E285", "#F4A259", "#8CB369", "#3D5A80", "#E0FBFC"],      # garden
            ["#F7AEF8", "#B388EB", "#8093F1", "#72DDF7", "#FDC5F5", "#F4F4F4", "#6A4C93"],      # pastel dream
            ["#2A9D8F", "#264653", "#E9C46A", "#F4A261", "#E76F51", "#8AB17D", "#EDE0D4"],      # desert teal
            ["#A44A3F", "#D4A373", "#C9ADA7", "#9A8C98", "#4A4E69", "#F2E9E4", "#22223B"]]      # dusty mauve
    cols = rng.choice(sets)
    dark = rng.random() < 0.6
    bg0 = (rng.choice(["#232323", "#1F1B1A", "#22262B", "#1D2B35", "#2B1E2F"]) if dark
           else rng.choice(["#F6EFE4", "#FBF4EA", "#EFE6D8", "#E8F0EC", "#F7E8E4"]))
    mixed = rng.random() < 0.45                                 # some layouts flip arches and add ring cells
    line = "#FFDCC0" if dark else "#FFFFFF"
    doc = Doc(W, H, bg0)
    m = s * 0.08
    ncol = rng.randint(6, 8) if W > H else rng.randint(4, 5)
    gap = (W - 2 * m) / ncol * 0.12
    cw = ((W - 2 * m) - gap * (ncol - 1)) / ncol
    def draw_arch(cx, y, R, hh, bands, hole_k):
        hole = R * hole_k
        bw = (R - hole) / bands
        palette = rng.sample(cols, min(bands, len(cols)))
        mid = y + hh / 2
        if mixed and hh <= R * 2.3 and rng.random() < 0.2:      # a ring cell: concentric circles
            rr = min(R, hh / 2)
            bw2 = rr * (1 - hole_k) / bands
            for k in range(bands):
                doc.add("Arches", Shape(circle(cx, mid, rr - bw2 * (k + 0.5)), stroke=palette[k % len(palette)], width=bw2))
            for k in range(bands + 1):
                doc.add("Lines", Shape(circle(cx, mid, rr - bw2 * k), stroke=line, width=s * 0.0018))
            return
        flip = mixed and rng.random() < 0.3                     # upside-down arch

        def F(p_):
            return p_.map(lambda px, py: (px, 2 * mid - py)) if flip else p_
        for k in range(bands):
            r = R - bw * (k + 0.5)
            doc.add("Arches", Shape(F(_u(cx, y + (R - r), r, y + hh)), stroke=palette[k % len(palette)], width=bw, cap="butt"))
        for k in range(bands + 1):                             # thin light lines between the stripes
            r = R - bw * k
            if r > 0:
                doc.add("Lines", Shape(F(_u(cx, y + (R - r), r, y + hh)), stroke=line, width=s * 0.0018, cap="butt"))

    start = [m] * ncol
    c = 0
    while c < ncol - 1:                                        # some wide arches spanning two columns, at the top
        if rng.random() < 0.35:
            ww = cw * 2 + gap
            hh = ww * rng.choice([0.55, 0.62, 0.75])
            draw_arch(m + c * (cw + gap) + ww / 2, m, ww / 2, hh, rng.randint(4, 6), rng.uniform(0.18, 0.3))
            start[c] = start[c + 1] = m + hh + gap
            c += 2
        else:
            c += 1
    for c in range(ncol):
        x0 = m + c * (cw + gap)
        y = start[c]
        while y < H - m - cw * 0.6:
            hh = min(H - m - y, cw * rng.choice([0.55, 0.75, 1.0, 1.0, 1.4, 1.9, 2.6]))
            if H - m - (y + hh) < cw * 0.5:
                hh = H - m - y
            w_ = cw * rng.choice([1.0, 1.0, 1.0, 0.92])
            draw_arch(x0 + cw / 2, y, w_ / 2, hh, rng.randint(3, 6), rng.uniform(0.12, 0.3))
            y += hh + gap
    _speckle(doc, rng, W, H, "#FFFFFF" if dark else mix(bg0, "#000000", 0.25), n=int(700 * W * H / (5600 * 3150) + 200))
    return doc, _bg_info("rainbow_arches", "Retro Boho Rainbow Arches", ["rainbow arches", "striped arches", "boho rainbow", "70s rainbow"],
                         ["retro", "boho", "70s", "mid century", "groovy", "minimal", "grain texture", "wall art", "rainbow"], cols, bg0)


# ============================================================================== bold abstract collage
def _clip(poly, a, b, c):
    """The part of a convex polygon where a*x + b*y + c >= 0."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))) / 2


def _hand(cx, cy, s, a):
    """A flat open hand (palm and four fingers and a thumb), pointing up, turned by a."""
    parts = [rounded_rect(-0.5, -0.1, 1.0, 1.0, 0.35)]
    for k, (fx, L) in enumerate(((-0.4, 0.8), (-0.13, 0.95), (0.14, 0.9), (0.4, 0.72))):
        parts.append(rounded_rect(fx - 0.11, -0.1 - L, 0.22, L + 0.2, 0.11))
    out = []
    for p in parts:
        out.append(p.scale(s, 0, 0).rotate(a, 0, 0).translate(cx, cy))
    th = rounded_rect(-0.11, -0.55, 0.22, 0.7, 0.11).rotate(-0.9, 0, 0).translate(-0.55, 0.45)
    out.append(th.scale(s, 0, 0).rotate(a, 0, 0).translate(cx, cy))
    return out


def collage(rng, W, H, pal):
    s = min(W, H)
    inks = rng.choice([["#E5242C", "#F7941D", "#00A99D", "#2E3192", "#662D91", "#111111", "#FFFFFF", "#808080", "#3B0A2A"],
                       ["#FF5A5F", "#FFB400", "#007A87", "#1B1F3B", "#8CE071", "#FFFFFF", "#F2F2F2", "#E85D9F", "#111111"],
                       ["#F94144", "#F3722C", "#F9C74F", "#43AA8B", "#277DA1", "#577590", "#111111", "#FFFFFF", "#4D194D"],
                       ["#F4ACB7", "#9D8189", "#FFE5D9", "#6D597A", "#B56576", "#E8E8E4", "#FFF8F0", "#355070", "#EAAC8B"],   # soft pastel
                       ["#BC6C25", "#DDA15E", "#606C38", "#283618", "#FEFAE0", "#9B2226", "#F7F1E3", "#3D405B", "#81B29A"]])  # earthy
    doc = Doc(W, H, inks[6])
    polys = [[(0, 0), (W, 0), (W, H), (0, H)]]
    for _ in range(rng.randint(9, 13)):                        # cut the frame into a few big angular pieces
        polys.sort(key=_area)
        p = polys.pop()
        cx = sum(q[0] for q in p) / len(p)
        cy = sum(q[1] for q in p) / len(p)
        ang = rng.uniform(0, math.pi)
        a, b = math.cos(ang), math.sin(ang)
        c = -(a * (cx + rng.uniform(-0.15, 0.15) * s) + b * (cy + rng.uniform(-0.15, 0.15) * s))
        p1, p2 = _clip(p, a, b, c), _clip(p, -a, -b, -c)
        polys += [q for q in (p1, p2) if len(q) >= 3]
    last = None
    for p in polys:
        col = rng.choice([c for c in inks if c != last])
        last = col
        doc.add("Pieces", Shape(polygon(p), fill=col))
    for _ in range(rng.randint(2, 3)):                         # a few big soft shapes cutting across the pieces
        doc.add("Blobs", Shape(blob(rng, rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.9) * H, s * rng.uniform(0.2, 0.32), n=6, wobble=0.3),
                               fill=rng.choice(inks)))
    # one hero motif (eye, face or bust) big and central, others in the cells of a loose 3 x 2 grid around it
    hero = rng.choice(["eye", "face", "bust"])
    rest = rng.sample([m for m in ["hand", "burst", "dots", "bolt", "half", "ball", "bust", "face"] if m != hero], 4)
    cells = [(0.17, 0.27), (0.5, 0.2), (0.83, 0.27), (0.17, 0.75), (0.83, 0.75), (0.5, 0.82)]
    rng.shuffle(cells)
    motifs = [hero] + rest
    spots = [(W * rng.uniform(0.42, 0.58), H * rng.uniform(0.42, 0.55))] + [(W * cx_ + rng.uniform(-0.04, 0.04) * W, H * cy_ + rng.uniform(-0.05, 0.05) * H)
                                                                         for cx_, cy_ in cells[:4]]
    for n_, (mtf, (x, y)) in enumerate(zip(motifs, spots)):
        col = rng.choice(inks)
        k = s * (rng.uniform(0.24, 0.3) if n_ == 0 else rng.uniform(0.13, 0.18))
        if mtf == "eye":
            p = Path()
            p.M(x - k, y)
            p.C(x - k * 0.4, y - k * 0.75, x + k * 0.4, y - k * 0.75, x + k, y)
            p.C(x + k * 0.4, y + k * 0.75, x - k * 0.4, y + k * 0.75, x - k, y)
            p.Z()
            doc.add("Motifs", Shape(p, fill="#FFFFFF"))
            doc.add("Motifs", Shape(circle(x, y, k * 0.36), fill="#111111"))
        elif mtf == "face":                                     # a profile head
            pts = [(-0.5, -1), (0.35, -1), (0.45, -0.6), (0.7, -0.35), (0.48, -0.25), (0.62, 0.05), (0.45, 0.1), (0.5, 0.35),
                   (0.3, 0.45), (0.3, 0.8), (-0.5, 0.8)]
            doc.add("Motifs", Shape(polygon([(x + px * k * 1.4, y + py * k * 1.4) for px, py in pts]), fill=col))
            p = Path()
            ex, ey = x + 0.15 * k * 1.4, y - 0.5 * k * 1.4
            p.M(ex - k * 0.25, ey)
            p.C(ex - k * 0.1, ey - k * 0.15, ex + k * 0.1, ey - k * 0.15, ex + k * 0.25, ey)
            p.C(ex + k * 0.1, ey + k * 0.12, ex - k * 0.1, ey + k * 0.12, ex - k * 0.25, ey)
            p.Z()
            doc.add("Motifs", Shape(p, fill="#FFFFFF" if col != "#FFFFFF" else "#111111"))
        elif mtf == "hand":
            for part in _hand(x, y, k * 0.9, rng.uniform(-0.6, 0.6)):
                doc.add("Motifs", Shape(part, fill=col))
        elif mtf == "burst":
            doc.add("Motifs", Shape(star(x, y, k * 1.2, k * 0.95, rng.choice([18, 22, 26])), fill=col))
        elif mtf == "bust":
            doc.add("Motifs", Shape(circle(x, y - k * 0.75, k * 0.42), fill=col))
            doc.add("Motifs", Shape(smooth_closed([(x - k * 0.9, y + k * 1.2), (x - k * 0.55, y), (x, y - k * 0.25), (x + k * 0.55, y),
                                                   (x + k * 0.9, y + k * 1.2)], 0.4), fill=col))
        elif mtf == "dots":
            for i in range(4):
                for j in range(3):
                    doc.add("Motifs", Shape(circle(x + (i - 1.5) * k * 0.45 + (j % 2) * k * 0.2, y + (j - 1) * k * 0.45, k * 0.08), fill="#FFFFFF"))
        elif mtf == "bolt":
            pts = [(0.15, -1), (-0.35, 0.1), (0.0, 0.1), (-0.15, 1), (0.4, -0.15), (0.05, -0.15)]
            doc.add("Motifs", Shape(polygon([(x + px * k, y + py * k) for px, py in pts]), fill="#FFFFFF"))
        elif mtf == "half":
            p = Path()
            p.M(x - k, y)
            arc(x, y, k, math.pi, 2 * math.pi, path=p, move=False)
            p.Z()
            doc.add("Motifs", Shape(p, fill=col))
            q = Path()
            q.M(x + k, y)
            arc(x, y, k, 0, math.pi, path=q, move=False)
            q.Z()
            doc.add("Motifs", Shape(q, fill=rng.choice(inks)))
        else:
            doc.add("Motifs", Shape(circle(x, y, k * 0.6), fill="#111111"))
    return doc, _bg_info("collage", "Bold Abstract Collage with Eye, Faces and Hands", ["abstract collage", "eye", "profile face", "hand",
                         "starburst", "geometric pieces"], ["abstract", "bold", "colorful", "modern art", "contemporary", "editorial",
                         "pop art", "flat", "expression", "creativity"], inks[:5], inks[6])


# ============================================================================== dense risograph shapes
def _multiply(a, b):
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return rgb_to_hex(tuple(int(x * y / 255) for x, y in zip(ra, rb)))


def _convex(kind, x, y, k, rng):
    if kind == "circle":
        return [(x + math.cos(a) * k, y + math.sin(a) * k) for a in [math.tau * i / 64 for i in range(64)]]
    if kind == "tri":
        a = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2])
        return [(x + math.cos(a + i * math.tau / 3) * k, y + math.sin(a + i * math.tau / 3) * k * 0.8) for i in range(3)]
    if kind == "right":
        sx, sy = rng.choice((-1, 1)), rng.choice((-1, 1))
        return [(x - k * sx, y + k * sy), (x + k * sx, y + k * sy), (x - k * sx, y - k * sy)]
    if kind == "rect":
        w_, h_ = k * rng.uniform(0.5, 1.2), k * rng.uniform(0.5, 1.4)
        return [(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)]
    if kind == "bar":
        w_, h_ = k * rng.uniform(1.2, 2.0), k * 0.16
        sk = h_ * rng.choice([0, 1.5])
        return [(x - w_, y - h_), (x + w_ + sk, y - h_), (x + w_, y + h_), (x - w_ - sk, y + h_)]
    if kind == "tall":
        w_, h_ = k * 0.22, k * rng.uniform(1.4, 2.2)
        return [(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)]
    r = k * 0.8                                                # diamond
    return [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]


def _intersect(p, q):
    """Intersection of two convex polygons (q's edges clip p)."""
    out = p[:]
    n = len(q)
    sgn = 1 if sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n)) > 0 else -1
    for i in range(n):
        a_, b_ = q[i], q[(i + 1) % n]
        A, B = -(b_[1] - a_[1]) * sgn, (b_[0] - a_[0]) * sgn
        C = -(A * a_[0] + B * a_[1])
        out = _clip(out, A, B, C)
        if len(out) < 3:
            return []
    return out


def riso_shapes(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#F9E6E0", "#FBF3E4", "#F3F0EA", "#FFF7EE", "#E9F1EE", "#EFEAF6", "#1E1E24"])
    inks = rng.choice([["#E83FA5", "#3B8FE0", "#E2C319", "#3E8A2F"], ["#FF48B0", "#0078BF", "#FFE800", "#00A95C"],
                       ["#F15060", "#3D5588", "#FFB511", "#00838A"], ["#FF665E", "#5EC8E5", "#FFE800", "#765BA7"], ["#FF7477", "#00A95C", "#F7B500", "#2E3A87"],
                       ["#D9A3C3", "#6CA0DC", "#F2C14E", "#F78154"]])
    doc = Doc(W, H, bg0)
    shapes = []
    if rng.random() < 0.35:                                     # a frieze: anchors in one row across the middle
        anchors = [(W * (0.14 + 0.24 * i) + rng.uniform(-0.04, 0.04) * W, H * 0.5 + rng.uniform(-0.12, 0.12) * H) for i in range(4)]
    else:
        anchors = [(W * (0.22 + 0.56 * (i % 2)) + rng.uniform(-0.08, 0.08) * W, H * (0.32 + 0.38 * (i // 2)) + rng.uniform(-0.08, 0.08) * H)
                   for i in range(4)]
    rng.shuffle(anchors)
    for i, (ax, ay) in enumerate(anchors[:rng.randint(3, 4)]):   # big anchor shapes
        shapes.append((_convex(rng.choice(["circle", "circle", "tri", "right"]), ax, ay, s * rng.uniform(0.15, 0.24), rng), inks[i % 4]))
    for _ in range(rng.randint(2, 3)):                         # groups: a stack of bars or a pair of tall bars
        gx, gy = rng.uniform(0.15, 0.85) * W, rng.uniform(0.2, 0.8) * H
        col = rng.choice(inks)
        if rng.random() < 0.6:
            for j in range(rng.randint(3, 4)):
                shapes.append((_convex("bar", gx + j * s * 0.02, gy + j * s * 0.055, s * 0.11, rng), col if j % 2 == 0 else rng.choice(inks)))
        else:
            for j in range(2):
                shapes.append((_convex("tall", gx + j * s * 0.055, gy, s * 0.16, rng), col))
    for _ in range(rng.randint(8, 12)):                        # small accents tucked near the big shapes
        ax, ay = rng.choice(anchors)
        x, y = ax + rng.uniform(-0.3, 0.3) * s, ay + rng.uniform(-0.3, 0.3) * s
        shapes.append((_convex(rng.choice(["circle", "circle", "tri", "rect", "diamond"]), x, y, s * rng.uniform(0.025, 0.07), rng),
                       rng.choice(inks)))
    for poly, col in shapes:
        doc.add("Shapes", Shape(polygon(poly), fill=col))
    for i in range(len(shapes)):                               # where two inks overlap they multiply, as in real riso
        for j in range(i + 1, len(shapes)):
            (pi_, ci), (pj, cj) = shapes[i], shapes[j]
            if ci == cj:
                continue
            ov = _intersect(pi_, pj)
            if ov and _area(ov) > 1:
                doc.add("Overprint", Shape(polygon(ov), fill=_multiply(ci, cj)))
    _speckle(doc, rng, W, H, mix(bg0, "#FFFFFF", 0.6), n=int(1600 * W * H / (5600 * 3150) + 300))
    return doc, _bg_info("riso_shapes", "Risograph Geometric Shapes with Overprint and Speckle Texture",
                         ["circles", "triangles", "bars", "overprint", "speckle grain"],
                         ["risograph", "riso", "geometric", "abstract", "colorful", "print texture", "modern", "playful",
                          "composition", "shapes"], inks, bg0)


# ============================================================================== psychedelic 70s posters
_PSY = ["#F46BA6", "#F2E52B", "#33C24D", "#2DB7E6", "#F25C2A", "#8E3B9E", "#FFFFFF", "#9ACD32"]


def _sparkle4(x, y, r):
    p = Path()
    tips = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
    p.M(*tips[0])
    for i in range(4):
        a, b = tips[i], tips[(i + 1) % 4]
        q = (x + (a[0] + b[0] - 2 * x) * 0.12, y + (a[1] + b[1] - 2 * y) * 0.12)
        p.C(a[0] + 2 / 3 * (q[0] - a[0]), a[1] + 2 / 3 * (q[1] - a[1]), b[0] + 2 / 3 * (q[0] - b[0]), b[1] + 2 / 3 * (q[1] - b[1]), *b)
    p.Z()
    return p


def _flower(doc, x, y, r, c1, c2, ink, w, petals=8, kind="round"):
    """A 70s flower: round petals, or pointed daisy petals, with an outlined centre."""
    if kind == "daisy":
        for k in range(petals + 4):
            a = math.tau * k / (petals + 4)
            tip = (x + math.cos(a) * r, y + math.sin(a) * r)
            l_ = (x + math.cos(a - 0.22) * r * 0.45, y + math.sin(a - 0.22) * r * 0.45)
            r_ = (x + math.cos(a + 0.22) * r * 0.45, y + math.sin(a + 0.22) * r * 0.45)
            doc.add("Flowers", Shape(smooth_closed([(x, y), l_, tip, r_], 0.4), fill=c1, stroke=ink, width=w))
    else:
        for k in range(petals):
            a = math.tau * k / petals
            doc.add("Flowers", Shape(circle(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, r * 0.42), fill=c1, stroke=ink, width=w))
    doc.add("Flowers", Shape(circle(x, y, r * 0.42), fill=c2, stroke=ink, width=w))
    doc.add("Flowers", Shape(circle(x - r * 0.12, y - r * 0.12, r * 0.1), fill=mix(c2, "#FFFFFF", 0.5)))


def _cloud(doc, x, y, r, ink, w, fill="#FFFFFF"):
    """A puffy outlined cloud: overlapping circles on a flat base, one outline round the whole."""
    puffs = [(-1.1, 0.15, 0.55), (-0.45, -0.25, 0.7), (0.35, -0.35, 0.8), (1.05, 0.05, 0.6)]
    base = rounded_rect(x - r * 1.6, y - r * 0.05, r * 3.2, r * 0.7, r * 0.35)
    for dx, dy, rr in puffs:
        doc.add("Clouds", Shape(circle(x + dx * r, y + dy * r, rr * r), fill=fill, stroke=ink, width=w))
    doc.add("Clouds", Shape(base, fill=fill, stroke=ink, width=w))
    for dx, dy, rr in puffs:                                    # cover the inner outlines
        doc.add("Clouds", Shape(circle(x + dx * r, y + dy * r, rr * r - w * 0.6), fill=fill))
    doc.add("Clouds", Shape(rect(x - r * 1.6 + w, y - r * 0.05 + w * 0.6, r * 3.2 - 2 * w, r * 0.62 - w), fill=fill))


def psychedelic(rng, W, H, pal):
    s = min(W, H)
    ink = "#1B1530"
    lw = s * 0.004
    cols = rng.choice([_PSY, _PSY, ["#F7A8C4", "#FFE29A", "#A8E6CF", "#9AD0F5", "#FFB38A", "#C3A6FF", "#FFFFFF", "#D4F0A0"],
                       ["#E07A2F", "#F2C14E", "#8A9A3B", "#C8553D", "#6B3E26", "#F4E1C1", "#FFFFFF", "#D98E73"],
                       ["#FF4F79", "#FFB0CC", "#7B2CBF", "#3A86FF", "#FFBE0B", "#FB5607", "#FFFFFF", "#06D6A0"]])[:]
    rng.shuffle(cols)
    doc = Doc(W, H, cols[0])
    scene = rng.choice(["sun", "rainbow", "mushroom", "waves"])

    def band(pts_top, pts_bot, col, layer="Bands"):
        doc.add(layer, Shape(polygon(pts_top + pts_bot[::-1]), fill=col, stroke=ink, width=lw))

    def wavy(y0, amp, freq, ph):
        return [(x, y0 + amp * math.sin(freq * x / W * math.tau + ph)) for x in [W * i / 60 for i in range(-1, 62)]]

    if scene in ("waves", "mushroom"):                          # stacked wavy stripes filling the frame
        n = rng.randint(9, 14)
        amp, fr, ph = H * rng.uniform(0.03, 0.06), rng.uniform(0.8, 1.6), rng.uniform(0, 6)
        for i in range(n + 1):
            y0 = -H * 0.1 + i * H * 1.2 / n
            top = wavy(y0, amp, fr, ph + i * 0.25)
            bot = wavy(y0 + H * 1.2 / n + 2, amp, fr, ph + (i + 1) * 0.25)
            band(top, bot, cols[i % len(cols)])
    if scene == "waves":                                       # a big groovy orb: rainbow rings with an outlined sun core
        ox, oy, orr = W * rng.choice([0.68, 0.72]), H * rng.uniform(0.2, 0.28), s * rng.uniform(0.17, 0.21)
        ring_cols = rng.sample(cols, 5)
        for k in range(14):                                     # pointed sun rays round the orb, two colours, outlined
            a = math.tau * k / 14 + 0.1
            da = math.tau / 14 * 0.3
            ray = [(ox + math.cos(a - da) * orr * 0.95, oy + math.sin(a - da) * orr * 0.95),
                   (ox + math.cos(a) * orr * 1.42, oy + math.sin(a) * orr * 1.42),
                   (ox + math.cos(a + da) * orr * 0.95, oy + math.sin(a + da) * orr * 0.95)]
            doc.add("Rays", Shape(polygon(ray), fill=ring_cols[k % 2], stroke=ink, width=lw))
        for k in range(5):
            doc.add("Orb", Shape(circle(ox, oy, orr * (1 - 0.15 * k)), fill=ring_cols[k], stroke=ink, width=lw))
        _flower(doc, W * 0.3, H * 0.6, s * 0.16, cols[1], cols[2], ink, lw, kind=rng.choice(["round", "daisy"]))
        _flower(doc, W * 0.72, H * 0.82, s * 0.11, cols[3], cols[4], ink, lw)
        _cloud(doc, W * 0.22, H * 0.16, s * 0.07, ink, lw)
    if scene == "sun":                                         # rays, a big setting sun, clouds and a wavy road
        cx, cy = W * 0.5, H * 0.42
        n = 18
        for k in range(n):
            a0, a1 = math.pi + math.pi * k / n, math.pi + math.pi * (k + 1) / n
            R = max(W, H) * 1.5
            doc.add("Rays", Shape(polygon([(cx, cy), (cx + math.cos(a0) * R, cy + math.sin(a0) * R), (cx + math.cos(a1) * R, cy + math.sin(a1) * R)]),
                                  fill=[cols[1], cols[3]][k % 2], stroke=ink, width=lw))
        p = Path()
        p.M(cx - s * 0.24, cy)
        arc(cx, cy, s * 0.24, math.pi, 2 * math.pi, path=p, move=False)
        p.Z()
        doc.add("Sun", Shape(p, fill="#F2E52B", stroke=ink, width=lw))
        for i in range(5):
            y0 = cy + i * (H - cy) / 5
            band(wavy(y0, H * 0.015, 1.2, i), wavy(y0 + (H - cy) / 5 + 2, H * 0.015, 1.2, i + 1), cols[(i + 2) % len(cols)])
        road = [(W * 0.45, cy), (W * 0.55, cy), (W * 0.85, H), (W * 0.15, H)]
        doc.add("Road", Shape(polygon(road), fill="#F25C2A", stroke=ink, width=lw))
        for side in (-1, 1):
            bx, by, br = cx + side * s * 0.3, cy - s * 0.02, s * 0.06
            _cloud(doc, bx, by - br * 0.3, br, ink, lw)
        for (fx, fy) in ((0.14, 0.84), (0.86, 0.8), (0.3, 0.95), (0.72, 0.96)):
            _flower(doc, W * fx, H * fy, s * rng.uniform(0.08, 0.12), rng.choice(cols), rng.choice(cols), ink, lw,
                    kind=rng.choice(["round", "daisy"]))
    if scene == "rainbow":
        cx, cy = W * 0.5, H * 0.55
        for k in range(7):
            r = s * (0.48 - 0.055 * k)
            p = Path()
            p.M(cx - r, cy)
            arc(cx, cy, r, math.pi, 2 * math.pi, path=p, move=False)
            p.Z()
            doc.add("Rainbow", Shape(p, fill=cols[k % len(cols)] if k < 6 else "#FFFFFF", stroke=ink, width=lw))
        for i in range(6):                                     # striped hills in front, starting right at the rainbow's foot
            hx = W * (i % 3) / 2 + (W * 0.25 if i >= 3 else 0)
            hy = cy - s * 0.04 + H * 0.1 * (i // 3)
            for j in range(5):
                rr = s * (0.5 - 0.07 * j)
                doc.add("Hills", Shape(ellipse(hx, hy + s * 0.5, rr * 1.3, rr), fill=cols[(i + j) % len(cols)], stroke=ink, width=lw))
        for side in (-1, 1):
            bx, by, br = cx + side * s * 0.38, cy - s * 0.02, s * 0.07
            _cloud(doc, bx, by - br * 0.3, br, ink, lw)
        _flower(doc, W * 0.22, H * 0.86, s * 0.1, cols[1], cols[4], ink, lw, kind="daisy")
        _flower(doc, W * 0.78, H * 0.92, s * 0.08, cols[2], cols[5], ink, lw)
    if scene == "mushroom":
        mx, my = W * 0.5, H * 0.58
        for k in range(6, 0, -1):                              # outlines rippling out round the mushroom
            pad = s * 0.035 * k
            doc.add("Halo", Shape(rounded_rect(mx - s * 0.2 - pad, my - s * 0.34 - pad, s * 0.4 + 2 * pad, s * 0.62 + 2 * pad, s * 0.18 + pad),
                                  fill=cols[k % len(cols)], stroke=ink, width=lw))
        doc.add("Mushroom", Shape(smooth_closed([(mx - s * 0.06, my + s * 0.26), (mx - s * 0.04, my), (mx + s * 0.04, my),
                                                 (mx + s * 0.07, my + s * 0.26)], 0.3), fill="#FFE3EC", stroke=ink, width=lw))
        p = Path()
        p.M(mx - s * 0.2, my)
        arc(mx, my, s * 0.2, math.pi, 2 * math.pi, path=p, move=False)
        p.Z()
        doc.add("Mushroom", Shape(p, fill="#F25C2A", stroke=ink, width=lw))
        _flower(doc, W * 0.15, H * 0.9, s * 0.09, cols[1], cols[3], ink, lw, kind="daisy")
        _flower(doc, W * 0.85, H * 0.92, s * 0.08, cols[2], cols[4], ink, lw)
        for (dx, dy, r) in ((-0.1, -0.06, 0.03), (0.0, -0.13, 0.025), (0.1, -0.05, 0.028), (-0.03, -0.03, 0.02), (0.06, -0.12, 0.018)):
            doc.add("Mushroom", Shape(circle(mx + dx * s, my + dy * s, r * s), fill="#FFFFFF", stroke=ink, width=lw * 0.7))
    from .art5 import sprinkle                                   # small groovy extras in the free spots
    avoid = {"waves": [(W * 0.7, H * 0.24, s * 0.3), (W * 0.3, H * 0.6, s * 0.2), (W * 0.72, H * 0.82, s * 0.14), (W * 0.22, H * 0.16, s * 0.15)],
             "sun": [(W * 0.5, H * 0.42, s * 0.3), (W * 0.5, H * 0.75, s * 0.25), (W * 0.2, H * 0.4, s * 0.12), (W * 0.8, H * 0.4, s * 0.12)],
             "rainbow": [(W * 0.5, H * 0.45, s * 0.5), (W * 0.22, H * 0.86, s * 0.12), (W * 0.78, H * 0.92, s * 0.1)],
             "mushroom": [(W * 0.5, H * 0.55, s * 0.45), (W * 0.15, H * 0.9, s * 0.11), (W * 0.85, H * 0.92, s * 0.1)]}[scene]
    sprinkle(doc, rng, W, H, cols, lw, avoid, rng.randint(3, 5))
    for _ in range(rng.randint(6, 10)):
        x, y, r = rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.6) * H, s * rng.uniform(0.02, 0.04)
        doc.add("Sparkles", Shape(_sparkle4(x, y, r), fill="#FFFFFF", stroke=ink, width=lw * 0.8))
    info = {"kind": "calendar", "style": "psychedelic", "subject": "Psychedelic 70s Groovy Poster", "bg": cols[0],
            "colors": cols[:5], "size_class": "design_elements",
            "motifs": ["rainbow", "flowers", "mushroom", "sun rays", "groovy sun", "sparkles", "wavy stripes", "hearts", "stars", "smiley faces"],
            "tags": ["psychedelic", "groovy", "70s", "hippie", "trippy", "retro", "poster", "colorful", "y2k", "wall art"],
            "title_parts": ({"sun": "Psychedelic 70s Poster with Sun Rays, Clouds, Flowers and Wavy Road, Groovy Retro Hippie Art",
                             "rainbow": "Psychedelic 70s Poster with Rainbow, Clouds and Striped Hills, Groovy Retro Hippie Art",
                             "mushroom": "Psychedelic Mushroom Poster with Rippling Rainbow Outlines, Groovy 70s Trippy Art",
                             "waves": "Psychedelic Wavy Stripes Poster with Rainbow Sun Orb and Flowers, Groovy 70s Trippy Art"}[scene]
                            + " with Sparkles, Bold Outlines and Bright Colors",
                            ["Psychedelic 70s Poster", "Groovy Psychedelic Poster", "Trippy Retro Poster"],
                            "Bright psychedelic 70s style poster with bold black outlines, rainbow colours and sparkles."),
            "must": ["psychedelic", "poster", "groovy"], "generic_key": "poster"}
    return doc, info


# ============================================================================== Swiss grid poster
_SWISS_HEAD = [("MODERN DESIGN:", "FORM, COLOR", "& TYPOGRAPHY"), ("VISUAL CULTURE:", "THE GRID", "& THE PAGE"),
               ("INTERNATIONAL", "TYPOGRAPHIC", "STYLE"), ("NEW GRAPHIC", "DESIGN IN", "THE MODERN AGE"),
               ("FORM FOLLOWS", "FUNCTION:", "A RETROSPECTIVE")]
_SWISS_SUB = ["EXHIBITION THROUGH OCTOBER 31", "OPENING FRIDAY 7 PM", "LECTURE SERIES SPRING", "ON VIEW ALL SUMMER",
              "DESIGN WEEK FESTIVAL"]
_SWISS_VENUE = ["CITY GALLERY, MAIN STREET 1", "MUSEUM OF DESIGN, HALL 3", "ART SCHOOL AUDITORIUM", "THE DESIGN CENTER, LEVEL 2"]


def swiss_grid(rng, W, H, pal):
    from . import fonts
    s = min(W, H)
    paper = rng.choice(["#F7F6F2", "#F2EFE6", "#EDEDED", "#F6F0DA"])
    doc = Doc(W, H, paper)
    red, blue, black = rng.choice([("#E1251B", "#1F5AA6", "#111111"), ("#E63946", "#1D3557", "#0B0B0B"),
                                   ("#F25C05", "#1B4F9C", "#141414"), ("#F2B705", "#0D7C66", "#141414"),
                                   ("#FF6F91", "#2D3A8C", "#151515"), ("#D7263D", "#F4A300", "#1B1B1B")])
    dots = rng.random() < 0.35                                  # circles in the cells instead of solid blocks
    m = s * 0.05
    gx0, gy0, gx1, gy1 = m, m, W - m, H - m
    rows = 4 if W > H else 6
    split = gx0 + (gx1 - gx0) * (0.5 if W > H else 0.45)
    lw = s * 0.0016
    doc.add("Grid", Shape(rect(gx0, gy0, gx1 - gx0, gy1 - gy0), stroke=black, width=lw))
    doc.add("Grid", Shape(polygon([(split, gy0), (split, gy1)], closed=False), stroke=black, width=lw))
    rh = (gy1 - gy0) / rows
    for r in range(1, rows):
        doc.add("Grid", Shape(polygon([(gx0, gy0 + r * rh), (split, gy0 + r * rh)], closed=False), stroke=black, width=lw))
    # colour blocks on the right half's grid, in a connected cluster
    cols_n, rows_n = 4, int(rows * 1.5)
    cw, ch = (gx1 - split) / cols_n, (gy1 - gy0) / rows_n
    cells, cur = set(), (rng.randrange(cols_n), rng.randrange(rows_n))
    for _ in range(rng.randint(26, 38)):
        cells.add(cur)
        dx, dy = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1), (0, 1)])
        cur = (min(cols_n - 1, max(0, cur[0] + dx)), min(rows_n - 1, max(0, cur[1] + dy)))
    for (c, r) in cells:
        col = rng.choice([red, red, blue, black])
        if dots:
            doc.add("Blocks", Shape(circle(split + (c + 0.5) * cw, gy0 + (r + 0.5) * ch, min(cw, ch) * 0.46), fill=col))
        else:
            doc.add("Blocks", Shape(rect(split + c * cw, gy0 + r * ch, cw, ch), fill=col))
    for c in range(1, cols_n):
        doc.add("Grid", Shape(polygon([(split + c * cw, gy0), (split + c * cw, gy1)], closed=False), stroke=black, width=lw * 0.6))
    # big number, headline, sub line and a vertical venue line
    num = str(rng.choice([rng.randint(1919, 1999), rng.randint(10, 99)]))
    cap = rh * 0.92
    sh, w, _, _ = fonts.text("montserrat_bold", num, 0, 0, cap, None, black, keep_case=True)
    k = min(1.0, (split - gx0 - s * 0.02) / max(1.0, w))
    for g in sh:
        g.path = g.path.scale(k, 0, 0).translate(gx0 + w * k / 2 + s * 0.005, gy0 + rh * 0.52)
        doc.add("Type", g)
    head = rng.choice(_SWISS_HEAD)
    hc = rh * 0.16
    for i, line in enumerate(head):
        sh, w, _, _ = fonts.text("montserrat_bold", line, 0, 0, hc, split - gx0 - s * 0.04, black, keep_case=True)
        for g in sh:
            g.path = g.path.translate(split - s * 0.015 - w / 2, gy0 + rh * 1.42 + i * hc * 1.25)
            doc.add("Type", g)
    sub = rng.choice(_SWISS_SUB)
    sh, w, _, _ = fonts.text("montserrat_bold", sub, 0, 0, hc * 0.42, split - gx0 - s * 0.04, black, keep_case=True)
    for g in sh:
        g.path = g.path.translate(split - s * 0.015 - w / 2, gy0 + rh * 1.42 + 3 * hc * 1.25 + hc * 0.2)
        doc.add("Type", g)
    venue = rng.choice(_SWISS_VENUE)
    sh, w, _, _ = fonts.text("montserrat_bold", venue, 0, 0, hc * 0.38, None, black, keep_case=True)
    for g in sh:
        g.path = g.path.rotate(-math.pi / 2, 0, 0).translate(split - s * 0.03, gy1 - w / 2 - s * 0.01)
        doc.add("Type", g)
    info = {"kind": "calendar", "style": "swiss_grid", "subject": "Swiss Style Grid Poster", "bg": paper,
            "colors": [red, blue, black], "size_class": "design_elements",
            "motifs": ["grid", "color blocks", "large number", "sans serif headline"],
            "tags": ["swiss style", "international typographic style", "modernist", "poster", "bauhaus", "minimal",
                     "typography", "grid layout", "exhibition", "color blocks"],
            "title_parts": ("Swiss Style Poster with Large Number, Grid Lines and Bold Color Blocks, "
                            "International Typographic Style Exhibition Poster Template",
                            ["Swiss Style Grid Poster", "Swiss Style Poster", "Modernist Poster"],
                            "Swiss style poster on a strict grid: a big number, a bold sans serif headline and color blocks."),
            "must": ["swiss style", "poster", "modernist"], "generic_key": "poster"}
    return doc, info


RETRO = {"rainbow_arches": ("Retro rainbow arches", rainbow_arches)}
MODERN = {"collage": ("Bold abstract collage", collage), "riso_shapes": ("Risograph shapes, dense", riso_shapes)}
POSTERS = {"psychedelic": ("Psychedelic 70s poster", psychedelic), "swiss_grid": ("Swiss grid poster, big number", swiss_grid)}
