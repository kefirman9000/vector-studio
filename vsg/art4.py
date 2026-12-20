"""Even more art styles in the same spirit: a 70s striped sunset, groovy smiley faces, mid-century atomic shapes,
organic paper cut-outs and a vintage national-park style travel poster (made-up places only)."""
import math

from .core import (Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc,
                   star, shade, mix, luminance)
from .art3 import _bg_info, _speckle, _flower, _sparkle4


def _hband(cx, cy, r, y0, y1, n=24):
    """The part of the circle (cx, cy, r) between heights y0 < y1, as a polygon."""
    y0, y1 = max(y0, cy - r), min(y1, cy + r)
    if y1 <= y0:
        return None
    left, right = [], []
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n
        dx = math.sqrt(max(0.0, r * r - (y - cy) ** 2))
        left.append((cx - dx, y))
        right.append((cx + dx, y))
    return polygon(left + right[::-1])


# ============================================================================== 70s striped sunset
_SUNSETS = [["#F6E7C1", "#F2B33D", "#EE8A2D", "#D95D27", "#A8402A", "#5E2C25"],
            ["#FBEBD0", "#F6C65B", "#F29E4C", "#E2703A", "#9C3D54", "#3E2A47"],
            ["#F3E3C3", "#E9C46A", "#F4A261", "#E76F51", "#2A9D8F", "#264653"],
            ["#FFF1D6", "#FFC857", "#FF8C42", "#E4572E", "#8C2F39", "#2E1F27"],
            ["#FDE2E4", "#FAD2E1", "#F28482", "#C94C7C", "#6D3B7D", "#2D1E3E"],      # dusk pink and purple
            ["#E8F6F3", "#F6D186", "#F7A072", "#3D8B8B", "#22577A", "#14213D"],      # teal evening
            ["#FFF3E2", "#FFD6A5", "#FF9F68", "#D1495B", "#00798C", "#003D5B"]]


def retro_sunset(rng, W, H, pal):
    s = min(W, H)
    cols = rng.choice(_SUNSETS)
    sky_top, ink = cols[0], cols[-1]
    doc = Doc(W, H, sky_top)
    hy = H * rng.uniform(0.58, 0.66)                            # the horizon
    nb = rng.randint(4, 6)                                      # sky bands, light at the top, warmer down to the horizon
    for k in range(nb):
        y = hy * k / nb
        doc.add("Sky", Shape(rect(0, y, W, hy - y + 2), fill=mix(cols[0], cols[1], k / nb * 0.8)))
    cx, r = W * rng.uniform(0.38, 0.62), s * rng.uniform(0.3, 0.38)
    cy = hy - r * rng.uniform(0.55, 0.75)
    if cy - r < H * 0.06:
        r = (hy - H * 0.06) / 1.7
        cy = hy - r * 0.7
    for k in range(3):                                          # flat halo rings round the sun
        rr = r * (1.12 + 0.1 * k)
        doc.add("Halo", Shape(circle(cx, cy, rr), stroke=mix(cols[1], cols[2], 0.45 - 0.12 * k), width=r * 0.045))
    # the sun: stacked colour bands, with gaps that widen towards the bottom (the classic 70s cut)
    top = cy - r
    n = rng.randint(5, 7)                                      # solid top, then bands with gaps growing downwards
    solid = r * rng.uniform(0.6, 0.75)
    doc.add("Sun", Shape(_hband(cx, cy, r, top, top + solid), fill=cols[2]))
    y = top + solid
    rest = (cy + r) - y
    gsum = sum(0.4 + 0.25 * i for i in range(n))
    unit = rest / (n * 1.0 + gsum)
    for i in range(n):
        y += unit * (0.4 + 0.25 * i)                            # the gap shows the sky behind
        band = _hband(cx, cy, r, y, y + unit)
        if band is not None:
            doc.add("Sun", Shape(band, fill=mix(cols[2], cols[3], (i + 1) / n)))
        y += unit
    # mountains or dunes in front, then the ground or water
    scene = rng.choice(["mountains", "desert", "sea"])
    if scene == "sea":
        doc.add("Ground", Shape(rect(0, hy, W, H - hy), fill=cols[4]))
        for k in range(rng.randint(5, 8)):                      # sun reflection: stripes shrinking downwards
            yy = hy + (H - hy) * (k + 0.5) / 9
            ww = r * (1.5 - 0.15 * k) * rng.uniform(0.8, 1.1)
            doc.add("Reflection", Shape(rounded_rect(cx - ww / 2, yy, ww, (H - hy) * 0.035, (H - hy) * 0.017), fill=mix(cols[2], cols[4], 0.15 * k)))
        for side in (-1, 1):                                    # palm silhouettes on the edges
            if rng.random() < 0.8:
                _palm(doc, rng, W * (0.5 + side * rng.uniform(0.33, 0.44)), H * 1.02, s * rng.uniform(0.5, 0.7), ink, side)
    elif scene == "desert":
        for k, c in enumerate([cols[3], cols[4], ink]):
            base = hy + (H - hy) * (0.05 + 0.4 * k)
            pts = [(-W * 0.05, base + s * 0.1)]
            for i in range(7):
                pts.append((W * i / 6, base - s * rng.uniform(0.02, 0.09) * (1.4 - 0.3 * k)))
            pts += [(W * 1.05, base + s * 0.1), (W * 1.05, H * 1.2), (-W * 0.05, H * 1.2)]
            doc.add("Land", Shape(smooth_closed(pts, 0.5), fill=c))
        for _ in range(rng.randint(1, 3)):                      # a few saguaro-like cactus silhouettes
            _cactus(doc, rng.uniform(0.08, 0.92) * W, H * rng.uniform(0.92, 1.0), s * rng.uniform(0.18, 0.3), ink)
    else:
        for k, c in enumerate([cols[3], cols[4], ink]):
            base = hy + (H - hy) * 0.3 * k
            amp = s * (0.22 - 0.05 * k)
            n = rng.randint(3, 5)
            pts = [(-W * 0.05, base)]
            for i in range(n):
                x = W * (i + 0.5) / n + rng.uniform(-0.25, 0.25) * W / n
                pts.append((x, base - amp * rng.uniform(0.55, 1.0)))
                pts.append((x + W / n * 0.5, base - amp * rng.uniform(0.0, 0.25)))
            pts += [(W * 1.05, base), (W * 1.05, H * 1.2), (-W * 0.05, H * 1.2)]
            doc.add("Land", Shape(polygon(pts), fill=c))
            if k < 2:                                           # snow caps or light sides on the first ridges
                for (px, py) in pts[1:-3:2]:
                    doc.add("Land", Shape(polygon([(px, py), (px + amp * 0.2, py + amp * 0.3), (px - amp * 0.05, py + amp * 0.22)]),
                                          fill=mix(c, cols[0], 0.35)))
    for _ in range(rng.randint(2, 4)):                          # birds
        bx, by, bs = rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.35) * H, s * rng.uniform(0.012, 0.02)
        p = Path()
        p.M(bx - bs, by)
        p.C(bx - bs * 0.6, by - bs * 0.6, bx - bs * 0.2, by - bs * 0.5, bx, by)
        p.C(bx + bs * 0.2, by - bs * 0.5, bx + bs * 0.6, by - bs * 0.6, bx + bs, by)
        doc.add("Birds", Shape(p, stroke=ink, width=s * 0.003))
    _speckle(doc, rng, W, H, mix(cols[0], "#FFFFFF", 0.4), n=700)
    return doc, _bg_info("retro_sunset", "Retro 70s Striped Sunset",
                         ["striped sun", "sunset", "mountains" if scene == "mountains" else "desert" if scene == "desert" else "sea",
                          "sky bands", "birds"],
                         ["retro", "70s", "vintage", "sunset", "groovy", "boho", "summer", "landscape", "warm colors", "nostalgic",
                          "adventure", "outdoor"], cols[1:5], sky_top)


def _palm(doc, rng, x, foot, h, ink, side):
    """A palm silhouette leaning inwards: a curved trunk and a crown of drooping fronds."""
    lean = -side * h * 0.25
    top = (x + lean, foot - h)
    p = Path()
    p.M(x - h * 0.02, foot)
    p.C(x - h * 0.02, foot - h * 0.5, top[0] - h * 0.02 - lean * 0.2, top[1] + h * 0.3, top[0] - h * 0.012, top[1])
    p.L(top[0] + h * 0.012, top[1])
    p.C(top[0] + h * 0.02 - lean * 0.2, top[1] + h * 0.3, x + h * 0.02, foot - h * 0.5, x + h * 0.02, foot)
    p.Z()
    doc.add("Palms", Shape(p, fill=ink))
    for k in range(8):                                          # long drooping fronds, arching out then down
        d = -1 if k < 4 else 1
        spread = (k % 4) / 3
        L = h * rng.uniform(0.3, 0.42)
        ang = -math.pi / 2 + d * (0.35 + spread * 1.25)
        tip = (top[0] + math.cos(ang) * L, top[1] + math.sin(ang) * L + L * 0.55 * (0.4 + spread))
        ctrl = (top[0] + math.cos(ang) * L * 0.6, top[1] + math.sin(ang) * L * 0.75 - L * 0.15)
        nx, ny = -(ctrl[1] - top[1]), ctrl[0] - top[0]
        nl = math.hypot(nx, ny) or 1
        nx, ny = nx / nl * L * 0.09, ny / nl * L * 0.09
        p = Path()
        p.M(*top)
        p.C(ctrl[0] + nx, ctrl[1] + ny, tip[0] + nx * 0.3, tip[1] + ny * 0.3, *tip)
        p.C(tip[0] - nx * 0.3, tip[1] - ny * 0.3, ctrl[0] - nx, ctrl[1] - ny, *top)
        p.Z()
        doc.add("Palms", Shape(p, fill=ink))
    doc.add("Palms", Shape(circle(top[0], top[1] + h * 0.01, h * 0.03), fill=ink))


def _cactus(doc, x, foot, h, ink, rng=None):
    """A saguaro silhouette: a round-topped trunk with arms that curve smoothly out and up, and faint ribs."""
    import random as _r
    rng = rng or _r.Random(int(x * 7 + h))
    w = h * 0.13
    arms = []
    for side in rng.sample([-1, 1], rng.choice([1, 2, 2])):
        y_join = foot - h * rng.uniform(0.38, 0.55)              # where the arm leaves the trunk
        out = w * rng.uniform(1.3, 1.7)                          # how far out it goes before turning up
        up = h * rng.uniform(0.18, 0.3)                          # how far it then rises
        p = Path()
        p.M(x, y_join)
        p.C(x + side * out * 0.6, y_join, x + side * out, y_join - w * 0.1, x + side * out, y_join - w * 0.9)
        p.L(x + side * out, y_join - up)
        arms.append(p)
    trunk = Path()
    trunk.M(x, foot + w)
    trunk.L(x, foot - h + w * 0.5)
    for p in arms:
        doc.add("Cactus", Shape(p, stroke=ink, width=w * 0.78, cap="round", join="round"))
    doc.add("Cactus", Shape(trunk, stroke=ink, width=w, cap="round"))
    rib = mix(ink, "#FFFFFF", 0.12)
    for dx in (-0.22, 0.22):                                      # faint ribs down the trunk
        p = Path()
        p.M(x + dx * w, foot - h + w * 0.7)
        p.L(x + dx * w, foot)
        doc.add("Cactus", Shape(p, stroke=rib, width=w * 0.07, cap="round"))


# ============================================================================== groovy smiley faces
_GROOVY = [["#FFC93C", "#FF6F3C", "#FF9A3C", "#F06292", "#5DB7A8", "#7A4B94"],
           ["#F9D74C", "#F28C28", "#E94F37", "#A0C55F", "#3E8EDE", "#F5A6C8"],
           ["#FFD166", "#EF476F", "#06D6A0", "#118AB2", "#F78C6B", "#B388EB"],
    ["#F4A259", "#BC4B51", "#8CB369", "#F4E285", "#5B8E7D", "#E07A9F"],
    ["#FFB4A2", "#E5989B", "#B5838D", "#FFCB77", "#17C3B2", "#FE6D73"],
    ["#F7B801", "#F18701", "#F35B04", "#7678ED", "#3D348B", "#A1C181"]
]


def _smiley(doc, x, y, r, face, ink, kind, layer="Smileys"):
    doc.add(layer, Shape(circle(x, y, r), fill=face, stroke=ink, width=r * 0.06))
    if kind == "wink":
        p = Path()
        p.M(x - r * 0.42, y - r * 0.22)
        p.C(x - r * 0.38, y - r * 0.34, x - r * 0.18, y - r * 0.34, x - r * 0.14, y - r * 0.22)
        doc.add(layer, Shape(p, stroke=ink, width=r * 0.08, cap="round"))
    elif kind == "stars":
        doc.add(layer, Shape(star(x - r * 0.3, y - r * 0.25, r * 0.2, r * 0.09, 5), fill=ink))
    else:
        doc.add(layer, Shape(ellipse(x - r * 0.3, y - r * 0.25, r * 0.09, r * 0.16), fill=ink))
    if kind == "stars":
        doc.add(layer, Shape(star(x + r * 0.3, y - r * 0.25, r * 0.2, r * 0.09, 5), fill=ink))
    else:
        doc.add(layer, Shape(ellipse(x + r * 0.3, y - r * 0.25, r * 0.09, r * 0.16), fill=ink))
    p = Path()                                                  # the smile
    p.M(x - r * 0.52, y + r * 0.08)
    p.C(x - r * 0.4, y + r * 0.62, x + r * 0.4, y + r * 0.62, x + r * 0.52, y + r * 0.08)
    if kind == "open":
        p.C(x + r * 0.2, y + r * 0.2, x - r * 0.2, y + r * 0.2, x - r * 0.52, y + r * 0.08)
        p.Z()
        doc.add(layer, Shape(p, fill=ink))
    else:
        doc.add(layer, Shape(p, stroke=ink, width=r * 0.08, cap="round"))


def groovy_smileys(rng, W, H, pal):
    s = min(W, H)
    cols = rng.choice(_GROOVY)
    bg0 = rng.choice(["#FFF4E0", "#FDEBD3", "#F7E8FF", "#E9F6EF"])
    ink = rng.choice(["#2B1B17", "#1F1A2E"])
    doc = Doc(W, H, bg0)
    # wavy stripes flowing across the back
    nb = rng.randint(5, 7)
    amp, ph = H * 0.04, rng.uniform(0, math.tau)
    for k in range(nb + 1):
        y0 = H * (-0.05 + 1.0 * k / nb)
        pts = [(W * i / 24, y0 + math.sin(i / 24 * math.tau * 1.3 + ph + k * 0.4) * amp) for i in range(25)]
        doc.add("Waves", Shape(smooth_closed(pts + [(W * 1.05, H * 1.2), (-W * 0.05, H * 1.2)], 0.4),
                               fill=mix(cols[(k + 1) % len(cols)], bg0, 0.55)))
    # smileys of different sizes in a loose grid, with daisies and sparkles between
    nx = rng.randint(4, 6) if W > H else 3
    ny = max(2, round(nx * H / W))
    cw, ch = W / nx, H / ny
    kinds = ["smile", "smile", "open", "wink", "stars"]
    for j in range(ny):
        for i in range(nx):
            x = (i + 0.5 + rng.uniform(-0.18, 0.18)) * cw
            y = (j + 0.5 + rng.uniform(-0.18, 0.18)) * ch
            if (i + j) % 2 == 0:
                _smiley(doc, x, y, min(cw, ch) * rng.uniform(0.3, 0.38), rng.choice(cols[:3] + [cols[0]]), ink, rng.choice(kinds))
            else:
                _flower(doc, x, y, min(cw, ch) * rng.uniform(0.22, 0.3), rng.choice(cols), rng.choice(cols), ink, s * 0.004,
                        kind=rng.choice(["round", "daisy"]))
    for _ in range(rng.randint(10, 16)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Sparkles", Shape(_sparkle4(x, y, s * rng.uniform(0.012, 0.024)), fill=ink))
    return doc, _bg_info("groovy_smileys", "Groovy Retro Smiley Faces with Daisies",
                         ["smiley faces", "daisies", "wavy stripes", "sparkles"],
                         ["groovy", "retro", "70s", "happy", "smile", "positive vibes", "hippie", "fun", "cheerful",
                          "good vibes", "y2k", "trendy"], cols[:4], bg0)


# ============================================================================== mid-century atomic shapes
_MCM = [["#F4EBD9", "#E07A3F", "#2F8F83", "#E9B44C", "#1F2421", "#C8553D"],
        ["#F2E8CF", "#BC4749", "#386641", "#F2A541", "#262626", "#6A994E"],
        ["#EFE6D2", "#D1603D", "#4C9A9A", "#E6B655", "#22223B", "#8E9AAF"],
    ["#F6EEDF", "#D97B29", "#3E7C6E", "#EDC15A", "#1E1E24", "#B5473A"],
    ["#F3EAD8", "#C1666B", "#48A9A6", "#E4C48A", "#2D2A32", "#D4B483"],
    ["#F1E7D4", "#A44200", "#69995D", "#D58936", "#242424", "#3C6E71"]
]


def _starburst(doc, x, y, r, col, w, rays=8):
    for k in range(rays):
        a = math.tau * k / rays
        rr = r * (1.0 if k % 2 == 0 else 0.62)
        doc.add("Atomic", Shape(polygon([(x, y), (x + math.cos(a) * rr, y + math.sin(a) * rr)], closed=False), stroke=col, width=w))
        doc.add("Atomic", Shape(circle(x + math.cos(a) * rr, y + math.sin(a) * rr, w * 1.6), fill=col))
    doc.add("Atomic", Shape(circle(x, y, w * 2.2), fill=col))


def _boomerang(x, y, r, a):
    pts = [(-1.0, 0.2), (-0.5, -0.25), (0.0, -0.55), (0.5, -0.25), (1.0, 0.2), (0.55, 0.0), (0.0, -0.18), (-0.55, 0.0)]
    ca, sa = math.cos(a), math.sin(a)
    return smooth_closed([(x + (px * ca - py * sa) * r, y + (px * sa + py * ca) * r) for px, py in pts], 0.35)


def mid_century(rng, W, H, pal):
    s = min(W, H)
    cols = rng.choice(_MCM)
    bg0, ink = cols[0], cols[4]
    inks = [cols[1], cols[2], cols[3], cols[5]]
    doc = Doc(W, H, bg0)
    nx = rng.randint(4, 5) if W > H else 3
    ny = max(2, round(nx * H / W))
    cw, ch = W / nx, H / ny
    cells = [((i + 0.5) * cw, (j + 0.5) * ch) for j in range(ny) for i in range(nx)]
    rng.shuffle(cells)
    k = min(cw, ch)
    for n, (x, y) in enumerate(cells):                          # a big flat shape per cell
        x += rng.uniform(-0.15, 0.15) * cw
        y += rng.uniform(-0.15, 0.15) * ch
        kind = ["kidney", "boomerang", "oval", "sun", "kidney", "boomerang"][n % 6]
        col = inks[n % len(inks)]
        if kind == "kidney":
            doc.add("Shapes", Shape(blob_kidney(x, y, k * rng.uniform(0.38, 0.46), rng.uniform(-0.5, 0.5)), fill=col))
        elif kind == "boomerang":
            doc.add("Shapes", Shape(_boomerang(x, y, k * rng.uniform(0.4, 0.5), rng.uniform(-0.6, 0.6)), fill=col))
        elif kind == "oval":
            doc.add("Shapes", Shape(ellipse(x, y, k * 0.36, k * 0.2), fill=col))
            for d in range(5):
                doc.add("Shapes", Shape(circle(x - k * 0.24 + d * k * 0.12, y, k * 0.03), fill=bg0))
        else:
            doc.add("Shapes", Shape(circle(x, y, k * 0.22), fill=col))
            for d in range(12):
                a = math.tau * d / 12
                doc.add("Shapes", Shape(polygon([(x + math.cos(a - 0.12) * k * 0.26, y + math.sin(a - 0.12) * k * 0.26),
                                                 (x + math.cos(a) * k * 0.36, y + math.sin(a) * k * 0.36),
                                                 (x + math.cos(a + 0.12) * k * 0.26, y + math.sin(a + 0.12) * k * 0.26)]), fill=col))
    for _ in range(rng.randint(8, 12)):                         # atomic starbursts and sparkles on top
        x, y = rng.uniform(0.04, 0.96) * W, rng.uniform(0.06, 0.94) * H
        if rng.random() < 0.6:
            _starburst(doc, x, y, s * rng.uniform(0.035, 0.07), ink, s * 0.0028, rays=rng.choice([8, 10, 12]))
        else:
            doc.add("Atomic", Shape(_sparkle4(x, y, s * rng.uniform(0.018, 0.03)), fill=ink))
    for _ in range(rng.randint(3, 5)):                          # orbit ellipses: the atom symbol, loosely
        x, y = rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.9) * H
        r = s * rng.uniform(0.05, 0.08)
        for a in (0, math.pi / 3, -math.pi / 3):
            e = ellipse(0, 0, r, r * 0.32).rotate(a, 0, 0).translate(x, y)
            doc.add("Atomic", Shape(e, stroke=ink, width=s * 0.0024))
        doc.add("Atomic", Shape(circle(x, y, r * 0.12), fill=rng.choice(inks)))
    for _ in range(rng.randint(30, 50)):                        # confetti dots
        doc.add("Dots", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.003, 0.007)), fill=rng.choice(inks + [ink])))
    return doc, _bg_info("mid_century", "Mid Century Modern Atomic Shapes",
                         ["boomerangs", "kidney shapes", "atomic starbursts", "atom orbits", "dotted ovals"],
                         ["mid century modern", "atomic age", "retro", "50s", "60s", "vintage", "abstract", "geometric",
                          "space age", "googie", "pattern"], inks, bg0)


def blob_kidney(x, y, r, a):
    """A bean / kidney shape: an oval with a smooth dent in one long side."""
    pts = []
    for k in range(28):
        t = math.tau * k / 28
        dent = 0.42 * max(0.0, -math.sin(t)) ** 4
        pts.append((math.cos(t) * r, math.sin(t) * r * 0.58 * (1 - dent) - dent * r * 0.05))
    ca, sa = math.cos(a), math.sin(a)
    return smooth_closed([(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts], 0.5)


# ============================================================================== organic paper cut-outs
_CUT = [["#F5F0E6", "#1D3A8A", "#E94F2E", "#F2C230", "#2E8B57", "#111111", "#F28AB2"],
        ["#FAF3E3", "#0B4F6C", "#F25F5C", "#FFE066", "#247BA0", "#70C1B3", "#1B1B1E"],
        ["#F2EDE4", "#C0392B", "#2C3E50", "#F1C40F", "#16A085", "#E67E22", "#8E44AD"],
    ["#F7F3EC", "#264653", "#E76F51", "#E9C46A", "#2A9D8F", "#1D1D1D", "#F4A261"],
    ["#FBF5EF", "#5F0F40", "#FB8B24", "#FFD449", "#0F4C5C", "#E36414", "#9A031E"],
    ["#F4F1EA", "#3A5A40", "#DDA15E", "#F2C14E", "#6B9080", "#1F1F1F", "#E5989B"]
]


def _seaweed(doc, x, y, L, a, rng, col, layer="Cutouts"):
    """An organic cut-out frond: a curving stem with rounded lobes alternating up both sides, all one colour."""
    ca, sa = math.cos(a), math.sin(a)

    def T(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    n = rng.randint(5, 7)
    bend = rng.uniform(-0.12, 0.12)
    spine = [(math.sin(t * 2.4) * L * 0.05 + bend * L * t * t, -t * L) for t in [i / 20 for i in range(21)]]
    doc.add(layer, Shape(smooth_open([T(*p) for p in spine]), stroke=col, width=L * 0.05, cap="round"))
    for i in range(n):
        t = 0.12 + 0.82 * i / n
        sx, sy = spine[int(t * 20)]
        side = 1 if i % 2 else -1
        lw = L * 0.2 * (1 - t * 0.55)
        lh = lw * rng.uniform(0.5, 0.7)
        tilt = side * 0.5 - 0.3
        lobe = ellipse(0, 0, lw, lh).rotate(tilt, 0, 0).translate(sx + side * lw * 0.85, sy - lh * 0.3)
        doc.add(layer, Shape(lobe.map(lambda px, py: T(px, py)), fill=col))
    doc.add(layer, Shape(circle(*T(spine[-1][0], spine[-1][1]), L * 0.07), fill=col))


def _starfish(x, y, r, a, rng):
    pts = []
    for k in range(10):
        rr = r * (1.0 if k % 2 == 0 else rng.uniform(0.35, 0.5))
        ang = a + math.tau * k / 10
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    return smooth_closed(pts, 0.3)


def organic_cutouts(rng, W, H, pal):
    s = min(W, H)
    cols = rng.choice(_CUT)
    bg0 = cols[0]
    inks = cols[1:]
    doc = Doc(W, H, bg0)
    if rng.random() < 0.6:                                      # big colour panels behind, like pasted paper
        n = rng.randint(2, 3)
        for i in range(n):
            x0 = W * i / n + rng.uniform(-0.02, 0.02) * W
            doc.add("Panels", Shape(rect(x0, H * rng.uniform(0.0, 0.08), W / n * rng.uniform(0.9, 1.0), H * rng.uniform(0.84, 1.0)),
                                    fill=mix(rng.choice(inks), bg0, 0.65)))
    nx = rng.randint(4, 6) if W > H else 3
    ny = max(2, round(nx * H / W))
    cw, ch = W / nx, H / ny
    k = min(cw, ch)
    for j in range(ny):
        for i in range(nx):
            x = (i + 0.5 + rng.uniform(-0.15, 0.15)) * cw
            y = (j + 0.5 + rng.uniform(-0.1, 0.1)) * ch
            col = rng.choice(inks)
            kind = rng.choice(["frond", "frond", "frond", "star", "blob", "leaf"])
            if kind == "frond":
                _seaweed(doc, x, y + k * 0.42, k * rng.uniform(0.8, 0.95), rng.uniform(-0.35, 0.35), rng, col)
            elif kind == "star":
                doc.add("Cutouts", Shape(_starfish(x, y, k * 0.36, rng.uniform(0, math.tau), rng), fill=col))
            elif kind == "leaf":
                a = rng.uniform(-0.5, 0.5)
                L = k * 0.42
                pts = [(0, L), (L * 0.45, L * 0.2), (L * 0.35, -L * 0.5), (0, -L), (-L * 0.35, -L * 0.5), (-L * 0.45, L * 0.2)]
                ca, sa = math.cos(a), math.sin(a)
                doc.add("Cutouts", Shape(smooth_closed([(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts], 0.4), fill=col))
            else:
                from .core import blob
                doc.add("Cutouts", Shape(blob(rng, x, y, k * 0.3, n=7, wobble=0.3), fill=col))
    for _ in range(rng.randint(14, 22)):                        # small cut dots and drops
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = s * rng.uniform(0.008, 0.02)
        doc.add("Dots", Shape(circle(x, y, r) if rng.random() < 0.6 else smooth_closed([(x, y - r * 1.6), (x + r, y), (x, y + r), (x - r, y)], 0.4),
                              fill=rng.choice(inks)))
    return doc, _bg_info("organic_cutouts", "Organic Paper Cut Out Shapes in Bold Colors",
                         ["cut out shapes", "seaweed fronds", "starfish shapes", "leaves", "dots"],
                         ["abstract", "organic shapes", "paper cut", "modern art", "bold colors", "contemporary", "hand cut",
                          "mid century", "minimal", "wall art", "botanical"], inks[:4], bg0)


# ============================================================================== vintage travel poster
_PLACES = ["BRAMBLE PEAK", "LAKE MARROW", "FERNREACH", "MOUNT ARDENT", "HOLLOW PINE", "STONEWATER", "GLIMMER LAKE",
           "RAVEN HOLLOW", "SILVERBIRCH", "TALLGRASS VALLEY", "EMBER RIDGE", "WILLOWMERE"]
_TOP = ["VISIT", "EXPLORE", "DISCOVER", "ADVENTURE AWAITS IN", "SEE"]
_BOTTOM = ["NATIONAL PARK", "STATE FOREST", "WILDERNESS AREA", "LAKE DISTRICT", "MOUNTAIN TRAIL", "VALLEY PRESERVE"]
_POSTER_COLS = [["#F3E6C9", "#E8A33D", "#C8553D", "#2F6E62", "#1E3D3A", "#8FB8B0", "#F2C57C"],
                ["#F4E9D8", "#F2B134", "#ED553B", "#20639B", "#173F5F", "#3CAEA3", "#F7D08A"],
                ["#EFE3C8", "#D9A441", "#A23E48", "#4A6C6F", "#2B2D42", "#8D99AE", "#EDB98A"],
    ["#F2E8D5", "#F4B942", "#D1495B", "#4A7C59", "#1D3B2A", "#A3C4A8", "#F5C98B"],
    ["#F5EBDD", "#FFB347", "#E4572E", "#2E86AB", "#1B3B5A", "#A9D3E8", "#F9CB8F"],
    ["#F0E6D2", "#E9B44C", "#9B2915", "#50A2A7", "#24384A", "#A6CFD5", "#E4C590"]
]


def travel_poster(rng, W, H, pal):
    from . import fonts
    s = min(W, H)
    cols = rng.choice(_POSTER_COLS)
    paper, sun, red, mid, dark, pale, warm = cols
    doc = Doc(W, H, paper)
    m = s * 0.05
    fx0, fy0, fx1, fy1 = m, H * 0.17, W - m, H * 0.83             # the picture frame
    fw, fh = fx1 - fx0, fy1 - fy0
    # sky: banded gradient from warm at the horizon to pale at the top
    hy = fy0 + fh * rng.uniform(0.54, 0.6)
    top_sky = mix(pale, "#FFFFFF", 0.2)
    glow = mix(warm, paper, 0.25)
    for k in range(9):
        y = fy0 + (hy - fy0) * k / 9
        doc.add("Sky", Shape(rect(fx0, y, fw, hy - y + 2), fill=mix(top_sky, glow, (k / 8) ** 1.2)))
    sr = fw * rng.uniform(0.13, 0.17)
    sx = 0.0
    scene = rng.choice(["lake", "lake", "coast", "desert", "falls", "aurora"])
    if scene == "falls":
        _poster_falls(doc, rng, fx0, fx1, fy0, fy1, fw, fh, hy, sr, cols)
    elif scene == "aurora":
        _poster_aurora(doc, rng, fx0, fx1, fy0, fy1, fw, fh, hy, sr, cols)
    elif scene == "lake":
        _poster_lake(doc, rng, fx0, fx1, fy1, fw, fh, hy, sx, sr, cols)
    elif scene == "coast":
        _poster_coast(doc, rng, fx0, fx1, fy1, fw, fh, hy, sx, sr, cols)
    else:
        _poster_desert(doc, rng, fx0, fx1, fy1, fw, fh, hy, sx, sr, cols)
    flock_x, flock_y = fx0 + fw * rng.choice([0.25, 0.7]), fy0 + fh * rng.uniform(0.12, 0.2)
    for _ in range(rng.randint(2, 4) if scene != "aurora" else 0):                          # a small flock of birds
        bx, by, bs = flock_x + fw * rng.uniform(-0.08, 0.08), flock_y + fh * rng.uniform(-0.04, 0.04), fw * rng.uniform(0.014, 0.022)
        p = Path()
        p.M(bx - bs, by)
        p.C(bx - bs * 0.6, by - bs * 0.6, bx - bs * 0.2, by - bs * 0.5, bx, by)
        p.C(bx + bs * 0.2, by - bs * 0.5, bx + bs * 0.6, by - bs * 0.6, bx + bs, by)
        doc.add("Birds", Shape(p, stroke=dark, width=fw * 0.004))
    # frame mask: paper outside the picture, a dark keyline round it
    if rng.random() < 0.35:                                     # an arch-topped window instead of a square picture
        R = fw / 2
        mask = Path()
        mask.M(0, 0)
        mask.L(W, 0)
        mask.L(W, fy0 + R)
        mask.L(fx1, fy0 + R)
        steps = 24
        for i in range(steps + 1):
            a_ = -math.pi * i / steps
            mask.L(fx0 + R + math.cos(a_) * R, fy0 + R + math.sin(a_) * R)
        mask.L(0, fy0 + R)
        mask.Z()
        doc.add("Frame", Shape(mask, fill=paper))
        keyline = Path()
        keyline.M(fx0, fy1)
        keyline.L(fx0, fy0 + R)
        for i in range(steps + 1):
            a_ = math.pi + math.pi * i / steps
            keyline.L(fx0 + R + math.cos(a_) * R, fy0 + R + math.sin(a_) * R)
        keyline.L(fx1, fy1)
        keyline.Z()
        arch_line = keyline
    else:
        arch_line = None
    doc.add("Frame", Shape(rect(0, 0, W, fy0), fill=paper))
    doc.add("Frame", Shape(rect(0, fy1, W, H - fy1), fill=paper))
    doc.add("Frame", Shape(rect(0, 0, fx0, H), fill=paper))
    doc.add("Frame", Shape(rect(fx1, 0, W - fx1, H), fill=paper))
    doc.add("Frame", Shape(arch_line if arch_line is not None else rounded_rect(fx0, fy0, fw, fh, 0), stroke=dark, width=s * 0.006))
    # lettering
    top, place, bottom = rng.choice(_TOP), rng.choice(_PLACES), rng.choice(_BOTTOM)
    for text, cy, cap, col in ((top, H * 0.045, H * 0.03, red), (place, H * 0.115, H * 0.068, dark),
                               (bottom, H * 0.895, H * 0.045, dark)):
        sh, w, _, _ = fonts.text("montserrat_bold", text, W / 2, cy, cap, W - 2 * m * 1.4, col, keep_case=True)
        for g in sh:
            doc.add("Type", g)
    tag = rng.choice(["EST. " + str(rng.randint(1905, 1960)), "OPEN ALL YEAR", "HIKE  CAMP  PADDLE", "BY RAIL AND TRAIL"])
    sh, w, _, _ = fonts.text("montserrat_bold", tag, W / 2, H * 0.95, H * 0.018, None, red, keep_case=True)
    for g in sh:
        doc.add("Type", g)
    info = {"kind": "calendar", "style": "travel_poster", "subject": "Vintage National Park Travel Poster", "bg": paper,
            "colors": [sun, red, mid, dark], "size_class": "design_elements",
            "motifs": {"lake": ["mountains", "lake", "pine trees"], "coast": ["sea cliffs", "lighthouse", "waves"],
                       "desert": ["desert mesas", "cactus", "canyon"], "falls": ["waterfall", "canyon cliffs", "pine trees"],
                       "aurora": ["northern lights", "snowy mountains", "frozen lake", "stars"]}[scene] + ["birds" if scene != "aurora" else "moon", "retro lettering"],
            "tags": ["vintage travel poster", "national park", "retro"] + {"lake": ["mountains", "lake", "pine forest"],
                     "coast": ["coast", "lighthouse", "ocean"], "desert": ["desert", "canyon", "southwest"],
                     "falls": ["waterfall", "canyon", "forest"], "aurora": ["northern lights", "aurora borealis", "winter", "night sky"]}[scene] + ["adventure",
                     "outdoors", "hiking", "wanderlust", "screen print", "wpa style", "nature"],
            "title_parts": ("Vintage National Park Travel Poster with " + {"lake": "Mountains, Lake, Pine Forest",
                            "coast": "Sea Cliffs, Lighthouse, Ocean Waves", "desert": "Desert Mesas, Canyon, Cactus",
                            "falls": "Waterfall, Canyon Cliffs, Pine Forest", "aurora": "Northern Lights over Snowy Mountains"}[scene]
                            + (" and Moon" if scene == "aurora" else " and Sun") + ", Retro Screen Print Style Adventure Poster Template",
                            ["Vintage Travel Poster", "National Park Poster", "Retro Mountain Poster"],
                            "Vintage style travel poster: a landscape under a big sun, with retro lettering."),
            "must": ["travel poster", "vintage", "landscape"], "generic_key": "poster"}
    return doc, info



def _poster_lake(doc, rng, fx0, fx1, fy1, fw, fh, hy, sx, sr, cols):
    """One hero peak a little off centre, the sun beside it, a calm lake and pines framing both sides."""
    paper, sun, red, mid, dark, pale, warm = cols
    side = rng.choice([-1, 1])
    px = fx0 + fw * (0.5 - side * rng.uniform(0.08, 0.14))       # hero peak
    sx = fx0 + fw * (0.5 + side * 0.26)                          # sun on the other side
    doc.add("Sun", Shape(circle(sx, hy - fh * rng.uniform(0.2, 0.26), sr), fill=sun))
    ridge = sorted([(fx0 + fw * 0.12, hy - fh * 0.13), (px - fw * 0.2, hy - fh * 0.07), (px, hy - fh * 0.48), (px + fw * 0.19, hy - fh * 0.13),
                    (fx0 + fw * (0.5 + side * 0.36), hy - fh * 0.2)])
    ridge = [q for k_, q in enumerate(ridge) if k_ == 0 or q[0] - ridge[k_ - 1][0] > fw * 0.06]
    back = [(fx0, hy)] + ridge + [(fx1, hy - fh * 0.05), (fx1, hy + fh * 0.1), (fx0, hy + fh * 0.1)]
    doc.add("Mountains", Shape(polygon(back), fill=mix(pale, mid, 0.55)))
    peak = (px, hy - fh * 0.48)
    lft = [q for q in ridge if q[0] < px][-1] if any(q[0] < px for q in ridge) else (fx0, hy)
    rgt = [q for q in ridge if q[0] > px][0] if any(q[0] > px for q in ridge) else (fx1, hy)

    def along(q, t):
        return (peak[0] + (q[0] - peak[0]) * t, peak[1] + (q[1] - peak[1]) * t)
    l1, r1 = along(lft, 0.28), along(rgt, 0.24)
    snow = [peak, r1, along(rgt, 0.16), (px + (r1[0] - px) * 0.35, r1[1] - fh * 0.005), (px, l1[1] - fh * 0.02),
            (px - (px - l1[0]) * 0.45, l1[1] + fh * 0.012), l1]
    shade_face = [peak, rgt, (px + (rgt[0] - px) * 0.35, hy + fh * 0.02)]
    doc.add("Mountains", Shape(polygon(shade_face), fill=mix(mid, dark, 0.25)))
    doc.add("Mountains", Shape(polygon(snow), fill=paper))
    doc.add("Mountains", Shape(polygon([peak, r1, along(rgt, 0.16), (px + (r1[0] - px) * 0.35, r1[1] - fh * 0.005)]), fill=mix(paper, pale, 0.35)))
    front = [(fx0, hy + fh * 0.02), (fx0 + fw * 0.2, hy - fh * 0.12), (fx0 + fw * 0.38, hy - fh * 0.02), (fx0 + fw * 0.55, hy - fh * 0.08),
             (fx0 + fw * 0.75, hy + fh * 0.0), (fx0 + fw * 0.88, hy - fh * 0.1), (fx1, hy - fh * 0.02), (fx1, hy + fh * 0.1), (fx0, hy + fh * 0.1)]
    doc.add("Mountains", Shape(polygon(front), fill=mid))
    ly = hy + fh * 0.04
    water = mix(mid, pale, 0.45)
    doc.add("Lake", Shape(rect(fx0, ly, fw, fy1 - ly), fill=water))
    refl = [(fx0, ly)] + [(qx, ly + (ly - qy) * 0.55) for qx, qy in ridge] + [(fx1, ly)]
    doc.add("Lake", Shape(polygon(refl), fill=mix(water, mix(pale, mid, 0.55), 0.6)))      # the mountains mirrored, soft
    for k in range(3):                                          # calm ripple lines
        yy = ly + (fy1 - ly) * (0.3 + 0.12 * k)
        doc.add("Lake", Shape(rounded_rect(fx0 + fw * (0.2 + 0.15 * k), yy, fw * 0.25, fh * 0.004, fh * 0.002), fill=mix(water, paper, 0.3)))
    for k in range(5):                                          # sun reflection under the sun
        yy = ly + (fy1 - ly) * (0.06 + 0.1 * k)
        ww = sr * (1.5 - 0.22 * k)
        doc.add("Lake", Shape(rounded_rect(sx - ww / 2, yy, ww, fh * 0.011, fh * 0.0055), fill=mix(sun, pale, 0.3)))
    shore = [(fx0, fy1 - fh * 0.14), (fx0 + fw * 0.3, fy1 - fh * 0.1), (fx0 + fw * 0.5, fy1 - fh * 0.07), (fx0 + fw * 0.7, fy1 - fh * 0.1),
             (fx1, fy1 - fh * 0.15), (fx1, fy1), (fx0, fy1)]
    doc.add("Forest", Shape(smooth_closed(shore, 0.3), fill=dark))
    for sd in (-1, 1):                                          # pines framing both sides, tallest at the edges
        for i in range(rng.randint(3, 5)):
            x = (fx0 + fw * (0.03 + 0.07 * i)) if sd < 0 else (fx1 - fw * (0.03 + 0.07 * i))
            _pine(doc, x, fy1 + fh * 0.01, fh * (0.5 - 0.08 * i) * rng.uniform(0.9, 1.05), dark if i % 2 else shade(dark, -0.15))


def _pine(doc, x, foot, th, col):
    """A clean screen-print pine: stacked tiers with slightly hollow sides, no trunk stub."""
    tiers = 5
    for j in range(tiers):
        y0 = foot - th * (0.08 + 0.85 * j / tiers)
        y1 = foot - th * (0.08 + 0.85 * (j + 1.5) / tiers)
        y1 = max(y1, foot - th)
        w = th * 0.2 * (1 - j / tiers * 0.8)
        p = Path()
        p.M(x - w, y0)
        p.C(x - w * 0.55, y0 - (y0 - y1) * 0.25, x - w * 0.2, y1 + (y0 - y1) * 0.35, x, y1)
        p.C(x + w * 0.2, y1 + (y0 - y1) * 0.35, x + w * 0.55, y0 - (y0 - y1) * 0.25, x + w, y0)
        p.C(x + w * 0.5, y0 - (y0 - y1) * 0.06, x - w * 0.5, y0 - (y0 - y1) * 0.06, x - w, y0)
        p.Z()
        doc.add("Pines", Shape(p, fill=col))
    doc.add("Pines", Shape(rect(x - th * 0.014, foot - th * 0.1, th * 0.028, th * 0.1), fill=col))


def _poster_coast(doc, rng, fx0, fx1, fy1, fw, fh, hy, sx, sr, cols):
    """A headland on one third with a lighthouse, the sun setting over the sea on the other side."""
    paper, sun, red, mid, dark, pale, warm = cols
    side = rng.choice([-1, 1])                                  # +1: land on the right
    sx = fx0 + fw * (0.5 - side * 0.22)
    doc.add("Sun", Shape(circle(sx, hy - sr * 0.35, sr), fill=sun))
    doc.add("Sea", Shape(rect(fx0, hy, fw, fy1 - hy), fill=mid))
    for k in range(5):                                          # sun path on the water
        yy = hy + (fy1 - hy) * (0.05 + 0.08 * k)
        ww = sr * (1.7 - 0.25 * k)
        doc.add("Sea", Shape(rounded_rect(sx - ww / 2, yy, ww, fh * 0.01, fh * 0.005), fill=mix(sun, mid, 0.35)))
    for k in range(5):                                          # rows of stylised waves towards the front
        y = hy + (fy1 - hy) * (0.5 + 0.1 * k)
        n = 6 + k
        p = Path()
        p.M(fx0, y)
        for i in range(n):
            x0_, x1_ = fx0 + fw * i / n, fx0 + fw * (i + 1) / n
            p.C(x0_ + (x1_ - x0_) * 0.3, y - fh * 0.014 * (1 + k * 0.2), x0_ + (x1_ - x0_) * 0.7, y - fh * 0.014 * (1 + k * 0.2), x1_, y)
        doc.add("Waves", Shape(p, stroke=mix(mid, pale, 0.3 + 0.08 * k), width=fh * 0.004))

    def X(t):                                                   # 0 = frame edge on the land side, 1 = towards the sea
        return fx1 - t * fw if side > 0 else fx0 + t * fw
    top = hy - fh * 0.06
    land = [(X(0), top - fh * 0.05), (X(0.12), top - fh * 0.04), (X(0.24), top - fh * 0.015), (X(0.32), top + fh * 0.01),
            (X(0.34), top + fh * 0.06), (X(0.31), hy + fh * 0.08), (X(0.36), hy + fh * 0.16), (X(0.33), fy1 - fh * 0.1),
            (X(0.4), fy1), (X(0), fy1)]
    doc.add("Cliffs", Shape(polygon(land), fill=red))
    doc.add("Cliffs", Shape(polygon([(X(0.3), top + fh * 0.04), (X(0.34), top + fh * 0.06), (X(0.31), hy + fh * 0.08), (X(0.36), hy + fh * 0.16),
                                     (X(0.33), fy1 - fh * 0.1), (X(0.4), fy1), (X(0.3), fy1), (X(0.26), hy + fh * 0.1)]),
                            fill=shade(red, -0.2)))                                  # shaded cliff face
    doc.add("Cliffs", Shape(smooth_closed([(X(0), top - fh * 0.05), (X(0.12), top - fh * 0.04), (X(0.24), top - fh * 0.015), (X(0.32), top + fh * 0.012),
                                           (X(0.3), top + fh * 0.035), (X(0.15), top + fh * 0.0), (X(0), top - fh * 0.01)], 0.3),
                            fill=mix(mid, dark, 0.35)))                              # grass on top
    for k in range(3):                                          # rocks in the surf at the cliff foot
        rx_ = X(0.42 + 0.05 * k)
        ry_ = fy1 - fh * (0.05 + 0.03 * k)
        doc.add("Cliffs", Shape(smooth_closed([(rx_ - fw * 0.025, ry_), (rx_ - fw * 0.01, ry_ - fh * 0.03), (rx_ + fw * 0.015, ry_ - fh * 0.025),
                                               (rx_ + fw * 0.025, ry_)], 0.3), fill=shade(red, -0.3)))
    lx = X(0.18)
    lh, lw = fh * 0.26, fw * 0.05
    base = top - fh * 0.035
    doc.add("Lighthouse", Shape(polygon([(lx - lw * 0.6, base), (lx - lw * 0.42, base - lh), (lx + lw * 0.42, base - lh), (lx + lw * 0.6, base)]), fill=paper))
    for k in range(2):
        y0 = base - lh * (0.2 + 0.35 * k)
        doc.add("Lighthouse", Shape(polygon([(lx - lw * 0.56, y0), (lx - lw * 0.5, y0 - lh * 0.15), (lx + lw * 0.5, y0 - lh * 0.15), (lx + lw * 0.56, y0)]), fill=dark))
    lamp_y = base - lh - lh * 0.07
    for k in range(8):                                          # short light rays round the lamp, no long beam
        a = math.tau * k / 8
        doc.add("Lighthouse", Shape(polygon([(lx + math.cos(a) * lw * 0.6, lamp_y + math.sin(a) * lw * 0.6),
                                             (lx + math.cos(a) * lw * 1.1, lamp_y + math.sin(a) * lw * 1.1)], closed=False),
                                    stroke=sun, width=fw * 0.005))
    doc.add("Lighthouse", Shape(rect(lx - lw * 0.35, base - lh - lh * 0.14, lw * 0.7, lh * 0.14), fill=sun))
    doc.add("Lighthouse", Shape(polygon([(lx - lw * 0.5, base - lh - lh * 0.14), (lx, base - lh - lh * 0.3), (lx + lw * 0.5, base - lh - lh * 0.14)]), fill=dark))
    bx, by = fx0 + fw * (0.5 - side * 0.05), hy + (fy1 - hy) * rng.uniform(0.22, 0.32)   # one sailboat between the sun and the cliff
    bs = fw * 0.045
    doc.add("Boats", Shape(polygon([(bx - bs, by), (bx + bs, by), (bx + bs * 0.7, by + bs * 0.3), (bx - bs * 0.7, by + bs * 0.3)]), fill=dark))
    doc.add("Boats", Shape(polygon([(bx, by - bs * 1.8), (bx, by - bs * 0.1), (bx + bs * 0.9, by - bs * 0.1)]), fill=paper))
    doc.add("Boats", Shape(polygon([(bx - bs * 0.1, by - bs * 1.5), (bx - bs * 0.1, by - bs * 0.1), (bx - bs * 0.7, by - bs * 0.1)]), fill=paper))


def _poster_desert(doc, rng, fx0, fx1, fy1, fw, fh, hy, sx, sr, cols):
    """A road running straight to the horizon, a big low sun at its end, mesas either side and cacti in front."""
    paper, sun, red, mid, dark, pale, warm = cols
    cx = fx0 + fw * 0.5
    doc.add("Sun", Shape(circle(cx, hy - sr * 0.2, sr * 1.25), fill=sun))
    doc.add("Plain", Shape(rect(fx0, hy, fw, fy1 - hy), fill=mix(warm, red, 0.3)))
    for k, (col, base) in enumerate([(mix(red, pale, 0.45), hy), (red, hy + fh * 0.04)]):
        for sd in (-1, 1):                                       # buttes sitting on the horizon, clear of the sun
            x_in = cx + sd * fw * (0.2 + 0.1 * k) * rng.uniform(0.95, 1.05)
            x_out = cx + sd * fw * rng.uniform(0.5, 0.56)
            h = fh * rng.uniform(0.24, 0.3) * (1 - 0.3 * k)
            a_, b_ = min(x_in, x_out), max(x_in, x_out)
            w_ = b_ - a_
            top = base - h
            doc.add("Mesas", Shape(polygon([(a_, base + 2), (a_ + w_ * 0.12, base - h * 0.4), (a_ + w_ * 0.2, top + h * 0.05), (a_ + w_ * 0.22, top),
                                            (b_ - w_ * 0.22, top), (b_ - w_ * 0.2, top + h * 0.05), (b_ - w_ * 0.12, base - h * 0.4), (b_, base + 2)]),
                                   fill=col))
            for st in range(2):                                  # rock strata on the cliff band
                yy = top + h * (0.18 + 0.2 * st)
                doc.add("Mesas", Shape(rect(a_ + w_ * 0.21, yy, w_ * 0.58, h * 0.05), fill=shade(col, -0.12)))
            doc.add("Mesas", Shape(polygon([(a_ + w_ * 0.22, top), (a_ + w_ * 0.2, top + h * 0.05), (a_ + w_ * 0.12, base - h * 0.4), (a_, base + 2),
                                            (a_ + w_ * 0.3, base + 2), (a_ + w_ * 0.3, top)]) if sd > 0 else
                                   polygon([(b_ - w_ * 0.22, top), (b_ - w_ * 0.2, top + h * 0.05), (b_ - w_ * 0.12, base - h * 0.4), (b_, base + 2),
                                            (b_ - w_ * 0.3, base + 2), (b_ - w_ * 0.3, top)]), fill=shade(col, -0.18)))   # shadow side away from the sun
    doc.add("Ground", Shape(rect(fx0, hy + fh * 0.12, fw, fy1 - hy), fill=mix(warm, red, 0.5)))
    vy = hy + fh * 0.03
    road = [(cx - fw * 0.008, vy), (cx + fw * 0.008, vy), (cx + fw * 0.22, fy1), (cx - fw * 0.22, fy1)]
    doc.add("Road", Shape(polygon(road), fill=dark))
    for k in range(7):                                          # centre line dashes getting longer towards the front
        t0, t1 = (k + 0.25) / 7, (k + 0.65) / 7
        y0, y1 = vy + (fy1 - vy) * t0 ** 1.6, vy + (fy1 - vy) * t1 ** 1.6
        w0, w1 = fw * 0.006 * t0 ** 1.6 + 1, fw * 0.006 * t1 ** 1.6 + 1
        doc.add("Road", Shape(polygon([(cx - w0, y0), (cx + w0, y0), (cx + w1, y1), (cx - w1, y1)]), fill=sun))
    for sd in (-1, 1):                                          # big cacti framing the road
        _cactus(doc, cx + sd * fw * rng.uniform(0.34, 0.4), fy1 + fh * 0.01, fh * rng.uniform(0.3, 0.38), dark)
    for sd in (-1, 1):
        if rng.random() < 0.7:
            _cactus(doc, cx + sd * fw * rng.uniform(0.15, 0.2), hy + fh * 0.13, fh * 0.08, shade(dark, 0.15))


def _poster_falls(doc, rng, fx0, fx1, fy0, fy1, fw, fh, hy, sr, cols):
    """A waterfall dropping between two canyon walls into a pool, the sun above the gap, pines on the rims."""
    paper, sun, red, mid, dark, pale, warm = cols
    cx = fx0 + fw * rng.uniform(0.45, 0.55)
    doc.add("Sun", Shape(circle(fx0 + fw * rng.choice([0.25, 0.75]), fy0 + fh * 0.16, sr * 0.85), fill=sun))
    back = [(fx0, hy - fh * 0.1), (fx0 + fw * 0.3, hy - fh * 0.2), (fx0 + fw * 0.6, hy - fh * 0.12), (fx1, hy - fh * 0.22), (fx1, fy1), (fx0, fy1)]
    doc.add("Mountains", Shape(polygon(back), fill=mix(pale, mid, 0.5)))
    lip = fy0 + fh * 0.4                                         # the top of the falls
    gap = fw * 0.12
    pool = fy1 - fh * 0.18
    doc.add("Falls", Shape(polygon([(cx - gap / 2, lip), (cx + gap / 2, lip), (cx + gap * 0.8, pool + fh * 0.02), (cx - gap * 0.8, pool + fh * 0.02)]),
                           fill=mix(pale, "#FFFFFF", 0.5)))
    for k in range(5):                                           # falling streaks, fanning out
        t = (k + 0.5) / 5 - 0.5
        doc.add("Falls", Shape(polygon([(cx + t * gap - gap * 0.02, lip + fh * 0.03 * (k % 2)), (cx + t * gap + gap * 0.02, lip + fh * 0.03 * (k % 2)),
                                        (cx + t * gap * 1.6 + gap * 0.03, pool - fh * 0.02), (cx + t * gap * 1.6 - gap * 0.03, pool - fh * 0.02)]),
                               fill=mix(pale, mid, 0.35)))
    doc.add("Pool", Shape(ellipse(cx, pool + fh * 0.04, fw * 0.32, fh * 0.07), fill=mix(mid, pale, 0.3)))
    for k in range(5):                                           # mist puffs at the foot
        doc.add("Pool", Shape(circle(cx + (k - 2) * gap * 0.35, pool, gap * 0.28), fill=mix(pale, "#FFFFFF", 0.6)))
    for side in (-1, 1):                                         # canyon walls: sloping rims, light strata, green ledges
        edge = cx + side * gap / 2
        outer = fx0 if side < 0 else fx1
        rim_out = lip + fh * 0.08
        wall = [(edge, lip), (edge + side * fw * 0.04, lip + fh * 0.12), (edge + side * fw * 0.02, lip + fh * 0.25),
                (edge + side * fw * 0.07, pool - fh * 0.02), (edge + side * fw * 0.14, fy1), (outer, fy1), (outer, rim_out)]
        doc.add("Cliffs", Shape(polygon(wall), fill=red))
        for k in range(4):                                       # strata bands following the rim's slope
            y_in, y_out = lip + fh * (0.07 + 0.11 * k), rim_out + fh * (0.07 + 0.11 * k)
            x_in = edge + side * fw * (0.05 + 0.012 * k)
            doc.add("Cliffs", Shape(polygon([(x_in, y_in), (outer, y_out), (outer, y_out + fh * 0.03), (x_in, y_in + fh * 0.03)]),
                                    fill=mix(red, warm, 0.35) if k % 2 == 0 else shade(red, -0.1)))
        doc.add("Cliffs", Shape(polygon([(edge, lip), (edge + side * fw * 0.04, lip + fh * 0.12), (edge + side * fw * 0.02, lip + fh * 0.25),
                                         (edge + side * fw * 0.07, pool - fh * 0.02), (edge + side * fw * 0.14, fy1),
                                         (edge + side * fw * 0.2, fy1), (edge + side * fw * 0.1, lip + fh * 0.1)]), fill=shade(red, -0.22)))
        doc.add("Cliffs", Shape(polygon([(edge, lip - fh * 0.015), (outer, rim_out - fh * 0.02), (outer, rim_out + fh * 0.01), (edge, lip + fh * 0.012)]),
                                fill=mix(mid, dark, 0.35)))      # grassy rim
        for k in range(rng.randint(3, 5)):                       # bushes on the ledges
            t = rng.uniform(0.25, 0.9)
            x = edge + (outer - edge) * t
            yy = lip + (rim_out - lip) * t + fh * (0.07 + 0.11 * rng.randint(0, 3))
            for j in range(3):
                doc.add("Cliffs", Shape(circle(x + (j - 1) * fw * 0.018, yy - fh * 0.008 * (j % 2), fw * 0.02), fill=mix(mid, dark, 0.3 + 0.1 * j)))
        for i in range(rng.randint(3, 4)):                       # pines on the rim, taller at the outside
            x = outer - side * fw * (0.04 + 0.08 * i)
            t = abs(x - edge) / abs(outer - edge)
            _pine(doc, x, lip + (rim_out - lip) * t - fh * 0.005, fh * (0.2 - 0.03 * i), dark if i % 2 else shade(dark, -0.15))
    for side in (-1, 1):                                         # a big framing pine at each front corner
        _pine(doc, (fx0 if side < 0 else fx1) - side * fw * 0.02, fy1 + fh * 0.01, fh * 0.45, shade(dark, -0.2))


def _poster_aurora(doc, rng, fx0, fx1, fy0, fy1, fw, fh, hy, sr, cols):
    """Night: aurora curtains over snowy peaks, a moon, stars, and a frozen lake with pines."""
    paper, sun, red, mid, dark, pale, warm = cols
    night = mix(dark, "#0B1026", 0.5)
    for k in range(6):                                           # night sky bands, darkest at the top
        y = fy0 + (hy - fy0) * k / 6
        doc.add("Night", Shape(rect(fx0, y, fw, hy - y + 2), fill=mix(night, mid, 0.08 * k)))
    for _ in range(70):
        doc.add("Stars", Shape(circle(fx0 + fw * rng.random(), fy0 + (hy - fy0) * rng.random() * 0.9, fw * rng.uniform(0.002, 0.005)),
                               fill=mix(paper, night, rng.uniform(0, 0.4))))
    green, teal, pink = "#5CE1A8", "#3BB8C6", rng.choice(["#C77DFF", "#FF8FB1"])
    ph = rng.uniform(0, 6)
    for b, (col, y0, amp) in enumerate([(pink, 0.16, 0.045), (teal, 0.24, 0.055), (green, 0.3, 0.065)]):   # smooth flowing ribbons
        n = 30
        xs = [fx0 - fw * 0.05 + fw * 1.1 * i / n for i in range(n + 1)]
        tops = [fy0 + fh * y0 + math.sin((x - fx0) / fw * math.tau * 1.2 + ph + b * 0.9) * fh * amp for x in xs]
        thick = [fh * (0.06 + 0.035 * math.sin((x - fx0) / fw * math.tau * 2.1 + ph * 1.7 + b)) for x in xs]
        for layer_k, (f0, f1, c) in enumerate([(0.0, 1.0, mix(col, night, 0.55)), (0.0, 0.7, mix(col, night, 0.3)), (0.0, 0.35, col)]):
            top = [(x, t + th * f0) for x, t, th in zip(xs, tops, thick)]
            bot = [(x, t + th * f1 * (1.6 if layer_k == 0 else 1.0)) for x, t, th in zip(xs, tops, thick)]
            doc.add("Aurora", Shape(smooth_closed(top + bot[::-1], 0.25), fill=c))
    mx, my = fx0 + fw * rng.choice([0.2, 0.8]), fy0 + fh * 0.1
    doc.add("Moon", Shape(circle(mx, my, sr * 0.45), fill=paper))
    doc.add("Moon", Shape(circle(mx + sr * 0.18, my - sr * 0.08, sr * 0.4), fill=mix(night, mid, 0.08)))
    for k, (c, amp, base) in enumerate([(mix(pale, night, 0.3), 0.3, hy), (mix(mid, night, 0.4), 0.2, hy + fh * 0.04)]):
        n = rng.randint(3, 4)
        pts = [(fx0, base)]
        for i in range(n):
            x = fx0 + fw * (i + 0.5) / n + rng.uniform(-0.15, 0.15) * fw / n
            py = base - fh * amp * rng.uniform(0.6, 1.0)
            pts.append((x, py))
            pts.append((x + fw / n * 0.5, base - fh * amp * rng.uniform(0.1, 0.3)))
        pts += [(fx1, base), (fx1, fy1), (fx0, fy1)]
        doc.add("Mountains", Shape(polygon(pts), fill=c))
        for j in range(1, len(pts) - 3, 2):                      # snowy upper halves
            x, py = pts[j]
            capd = (base - py) * 0.45
            doc.add("Mountains", Shape(polygon([(x, py), (x + capd * 0.8, py + capd), (x + capd * 0.3, py + capd * 0.8), (x, py + capd * 1.05),
                                                (x - capd * 0.3, py + capd * 0.85), (x - capd * 0.8, py + capd)]), fill=mix(paper, pale, 0.2)))
    ly = hy + fh * 0.1
    doc.add("Lake", Shape(rect(fx0, ly, fw, fy1 - ly), fill=mix(night, mid, 0.25)))
    for k in range(6):                                           # aurora glow reflected on the ice
        yy = ly + (fy1 - ly) * (0.08 + 0.11 * k)
        doc.add("Lake", Shape(rounded_rect(fx0 + fw * rng.uniform(0.15, 0.35), yy, fw * rng.uniform(0.3, 0.5), fh * 0.008, fh * 0.004),
                              fill=mix(green, night, 0.45)))
    for sd in (-1, 1):
        for i in range(rng.randint(3, 5)):
            x = (fx0 + fw * (0.03 + 0.07 * i)) if sd < 0 else (fx1 - fw * (0.03 + 0.07 * i))
            _pine(doc, x, fy1 + fh * 0.01, fh * (0.42 - 0.07 * i) * rng.uniform(0.9, 1.05), shade(night, -0.3) if i % 2 else night)


RETRO = {"retro_sunset": ("70s striped sunset", retro_sunset), "groovy_smileys": ("Groovy smiley faces", groovy_smileys)}
MODERN = {"mid_century": ("Mid-century atomic shapes", mid_century), "organic_cutouts": ("Organic paper cut-outs", organic_cutouts)}
POSTERS = {"travel_poster": ("Vintage travel poster", travel_poster)}
