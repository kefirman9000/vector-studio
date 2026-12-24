"""Natural textures as flat vectors: marble veins and speckled stone."""
import math

from .core import Doc, Shape, polygon, rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, luminance
from .params import S, cells, count, var

STYLES = {
    "marble": "Marble",
    "speckle": "Speckled stone and terrazzo",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["texture", "natural", "surface", "material", "backdrop"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 8, "ss_categories": ["Backgrounds/Textures", "Abstract"]}


def _ribbon(center, widths):
    """A closed outline around a centre line with a width at every point (tapered, smooth)."""
    L, R = [], []
    n = len(center)
    for i, (x, y) in enumerate(center):
        a = center[max(0, i - 1)]
        b = center[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        w = widths[i] / 2
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    return smooth_closed(L + R[::-1], tension=0.5)


def marble(rng, W, H, pal):
    bg, vein, accent = rng.choice([("#F7F5F2", "#9E9A94", "#C9A45C"), ("#FFFFFF", "#8F9399", "#D4AF37"), ("#1C1C1F", "#8A8A92", "#D4AF37"),
                                   ("#F3ECE7", "#B89384", "#B08D57"), ("#E9F1EF", "#6F9C8F", "#C9A45C"), ("#2B2236", "#9883AE", "#E0C07A"),
                                   ("#0F2A2A", "#5E9C8F", "#D9B46A"), ("#F6F1EA", "#7C6F64", "#C9A45C")])
    doc = Doc(W, H, bg)
    M = max(W, H)
    main = rng.uniform(-0.5, 0.5) + rng.choice([0, math.pi / 4, -math.pi / 5])
    f = [rng.uniform(1.2, 3.0) / M for _ in range(4)]
    p = [rng.uniform(0, math.tau) for _ in range(4)]

    def flow(x, y):                     # the direction the stone's grain runs at (x, y)
        return main + 0.55 * math.sin(x * f[0] + p[0]) * math.cos(y * f[1] + p[1]) + 0.35 * math.sin((x + y) * f[2] + p[2])

    def trace(x, y, L, n=60):
        pts = [(x, y)]
        step = L / n
        for _ in range(n):
            a = flow(x, y) + rng.gauss(0, 0.05)
            x, y = x + math.cos(a) * step, y + math.sin(a) * step
            pts.append((x, y))
        return pts

    def jag(x, y, L, n=70, wander=0.9):
        """A crack-like vein: follows the grain loosely, drifts off it, and kinks now and then."""
        pts = [(x, y)]
        step = L / n
        off = rng.uniform(-0.4, 0.4)
        for _ in range(n):
            off += rng.gauss(0, 0.16)
            if rng.random() < 0.09:
                off += rng.choice([-1, 1]) * rng.uniform(0.35, 0.8)
            off = max(-wander, min(wander, off))
            a = flow(x, y) + off
            x, y = x + math.cos(a) * step, y + math.sin(a) * step
            pts.append((x, y))
        return pts

    def start():
        # start upstream of a random point so lines cross the whole picture
        x, y = rng.uniform(-0.2, 1.2) * W, rng.uniform(-0.2, 1.2) * H
        for _ in range(40):
            a = flow(x, y)
            x, y = x - math.cos(a) * M * 0.02, y - math.sin(a) * M * 0.02
        return x, y

    # soft cloudy bands along the grain
    dark = luminance(bg) < 0.3
    for _ in range(count(rng.randint(10, 16), 3, 80)):
        c = trace(*start(), M * rng.uniform(1.2, 2.0), 50)
        wmax = M * rng.uniform(0.05, 0.18)
        ph = rng.uniform(0, math.tau)
        fr = rng.uniform(0.6, 1.2)
        ws = [wmax * (0.3 + 0.7 * abs(math.sin(i / 50 * math.pi * fr + ph))) for i in range(len(c))]
        tint = mix(bg, vein, rng.uniform(0.03, 0.1)) if rng.random() < 0.7 else mix(bg, "#000000" if not dark else "#FFFFFF", rng.uniform(0.02, 0.05))
        for fw, k in ((1.0, 0.3), (0.72, 0.65), (0.45, 1.0)):   # three widths, fading out: a soft edge instead of a hard band
            doc.add("Clouds", Shape(_ribbon(c, [w * fw for w in ws]), fill=mix(bg, tint, k)))

    def vein_line(c, wmax, col, depth=0):
        n = len(c)
        ph = rng.uniform(0, math.tau)
        ws = [wmax * (0.15 + 0.85 * abs(math.sin(i / n * math.pi * rng.uniform(1.5, 3.5) + ph))) * min(1, 3 * min(i, n - 1 - i) / n + 0.2)
              for i in range(n)]
        doc.add("Veins", Shape(_ribbon(c, ws), fill=col))
        if depth < 2:
            for _ in range(rng.randint(1, 3)):
                k = rng.randrange(5, n - 5)
                bx, by = c[k]
                a0 = math.atan2(c[k + 1][1] - by, c[k + 1][0] - bx) + rng.choice([-1, 1]) * rng.uniform(0.35, 0.8)
                L = M * rng.uniform(0.08, 0.3) / (depth + 1)
                pts = [(bx, by)]
                x, y, a = bx, by, a0
                for _ in range(24):
                    a += rng.gauss(0, 0.12) + (flow(x, y) - a) * 0.08
                    x, y = x + math.cos(a) * L / 24, y + math.sin(a) * L / 24
                    pts.append((x, y))
                vein_line(pts, wmax * 0.5, mix(col, bg, 0.2), depth + 1)

    for _ in range(count(rng.randint(2, 4), 1, 20)):           # main veins: a few jagged cracks, loosely bundled
        x0, y0 = start()
        a = flow(x0, y0) + math.pi / 2
        for j in range(rng.randint(1, 3)):
            off = rng.gauss(0, M * 0.02)
            vein_line(jag(x0 + math.cos(a) * off, y0 + math.sin(a) * off, M * rng.uniform(1.1, 1.8)),
                      M * rng.uniform(0.002, 0.008) * (1.0 if j == 0 else 0.55), mix(vein, bg, rng.uniform(0.0, 0.4)))
    for _ in range(count(rng.randint(18, 30), 2, 120)):        # hairline network: short kinked cracks at all angles
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        c = jag(x, y, M * rng.uniform(0.15, 0.5), 30, wander=1.6)
        doc.add("Hairlines", Shape(polygon(c, closed=False), stroke=mix(vein, bg, rng.uniform(0.4, 0.75)), width=M * rng.uniform(0.0005, 0.0011)))
    if rng.random() < 0.7:                                     # gold veins
        for _ in range(rng.randint(1, 2)):
            vein_line(jag(*start(), M * rng.uniform(1.0, 1.6)), M * rng.uniform(0.0025, 0.005), accent)
    return doc, _info("marble", "Luxury Marble Texture", ["marble", "marble texture", "stone veins", "gold veins", "luxury"],
                      ["elegant", "interior", "granite", "wedding", "premium", "backdrop"], [vein, accent], bg)


def _chip(rng, x, y, r):
    n = rng.randint(4, 7)
    a0 = rng.uniform(0, math.tau)
    return polygon([(x + math.cos(a0 + k * math.tau / n + rng.uniform(-0.3, 0.3)) * r * rng.uniform(0.55, 1.2),
                     y + math.sin(a0 + k * math.tau / n + rng.uniform(-0.3, 0.3)) * r * rng.uniform(0.55, 1.2)) for k in range(n)])


TERRAZZO = [("#F3EEE7", ["#E3A587", "#9DB5A0", "#F2C46D", "#C76B4E", "#3F4C5A", "#E8D5C4"]),
            ("#FAF7F2", ["#1F2937", "#9CA3AF", "#D1D5DB", "#F59E0B", "#6B7280"]),
            ("#EDE4F2", ["#B9A3D6", "#F4B6C2", "#8FB9A8", "#5B4B8A", "#FFFFFF"]),
            ("#E8EFEA", ["#2F5D50", "#A3C9A8", "#F1C27D", "#E07A5F", "#FFFFFF"]),
            ("#22252B", ["#F4F1EC", "#C9A45C", "#6B7280", "#E07A5F", "#9CA3AF"]),
            ("#F7E9E1", ["#D97D62", "#F2B8A2", "#7FA38A", "#2E3A46", "#FFFFFF"])]


def speckle(rng, W, H, pal):
    M = min(W, H)
    A = W * H / (M * M)
    if rng.random() < 0.55:                                    # terrazzo: stone chips of several sizes plus fine grit
        bg, cols = rng.choice(TERRAZZO)
        doc = Doc(W, H, bg)
        for _ in range(count(int(A * 60), 8, 1500)):            # faint mottling
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            doc.add("Base", Shape(_chip(rng, x, y, M * rng.uniform(0.03, 0.08)), fill=mix(bg, rng.choice(cols), 0.06)))
        for size, n in ((0.035, 70), (0.02, 160), (0.01, 380), (0.004, 900)):
            for _ in range(count(int(A * n), 5, 20000)):
                x, y = rng.uniform(-0.02, 1.02) * W, rng.uniform(-0.02, 1.02) * H
                c = rng.choice(cols)
                doc.add("Chips", Shape(_chip(rng, x, y, M * size * rng.uniform(0.6, 1.3) * S(1)), fill=c))
        title, motifs = "Terrazzo Texture", ["terrazzo", "stone chips", "speckled texture", "mosaic floor"]
        return doc, _info("speckle", title, motifs, ["terrazzo pattern", "floor", "interior", "modern", "colorful", "speckles"], cols[:3], bg)
    bg, cols = rng.choice([("#F4F1EC", ["#3C3C3C", "#8C8C8C", "#C8A27A"]), ("#2E2E30", ["#E8E6E1", "#9A9A9A", "#D1A054"]),
                           ("#EDE6DA", ["#6E5B4B", "#B49A7E", "#3D3229"]), ("#E9EEF0", ["#46535A", "#9AAAB2", "#C5CED2"]),
                           ("#F6EFE6", ["#2B2B2B", "#C46A44", "#9A8B7A"]), ("#E7E9E4", ["#384035", "#7B8A73", "#C9CFC2"])])
    doc = Doc(W, H, bg)
    for _ in range(count(int(A * 40), 5, 1200)):               # mottled base so it reads as stone, not a flat colour
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Base", Shape(ellipse(x, y, M * rng.uniform(0.04, 0.12), M * rng.uniform(0.03, 0.09), rng.uniform(0, math.pi)),
                              fill=mix(bg, rng.choice(cols), rng.uniform(0.03, 0.07))))
    for _ in range(count(int(A * 1800), 50, 30000)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = M * rng.choice([0.0008, 0.0012, 0.0012, 0.0018, 0.0025, 0.004, 0.006]) * S(1)
        col = rng.choice(cols)
        doc.add("Speckles", Shape(_chip(rng, x, y, r) if rng.random() < 0.5 else circle(x, y, r), fill=col))
    return doc, _info("speckle", "Speckled Stone Texture", ["speckled texture", "granite", "stone", "dots texture", "concrete"],
                      ["countertop", "minimal", "neutral", "surface", "speckles", "terrazzo"], cols[:2], bg)


GENERATORS = {"marble": marble, "speckle": speckle}


from . import trends2 as _t2  # noqa: E402
STYLES["star_confetti"] = "Star confetti overlay (gold, silver, holographic)"
GENERATORS["star_confetti"] = _t2.star_confetti


from . import trends5 as _t5  # noqa: E402
STYLES["cmyk_halftone"] = "CMYK / rainbow halftone dots"
GENERATORS["cmyk_halftone"] = _t5.cmyk_halftone
STYLES["geo_swatches"] = "Black and white geometric pattern swatches (set)"
GENERATORS["geo_swatches"] = _t5.geo_swatches

from . import refs7 as _r7   # noqa: E402
_r7.register(STYLES, GENERATORS, ('metal_plates',))

from . import retro3d as _r3  # noqa: E402,F401  (loaded first: its parts import each other)
from . import geoart60 as _g60  # noqa: E402
STYLES["pool_light"] = "Sunlit pool water"
GENERATORS["pool_light"] = _g60.pool_light
