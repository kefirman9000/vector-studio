"""Light and overlay effects (top sellers as overlays), drawn as stepped vector glows (no transparency):
  glitter_curtain - hanging strands of gold stars and dots of different lengths, sparkling at the ends
  confetti_fall   - confetti, stars and streamers falling from the top edge, thinning toward the middle
  prism_leak      - soft rainbow light streaks crossing the frame like a prism flare, on black
  lens_flare      - a lens flare: bright core, starburst rays, halo ring and coloured ghosts along a line
  tri_mosaic      - a colourful triangle mosaic: a triangle grid in bold random colours"""
import math

from .core import Doc, Shape, polygon, mix
from .refs7 import _info
from .retro3d import seal

GOLDS = ["#F7D774", "#E8B84A", "#FFF1B8", "#C9962E", "#FFE29A"]
DARKS = ["#07070C", "#0B1026", "#120A1F", "#0A1A1A"]


def _circle(cx, cy, r, n=48):
    return [(cx + r * math.cos(q * 2 * math.pi / n), cy + r * math.sin(q * 2 * math.pi / n)) for q in range(n)]


def _star4(cx, cy, r, k=0.18):
    pts = []
    for q in range(8):
        rr = r if q % 2 == 0 else r * k
        a = q * math.pi / 4 - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _star5(cx, cy, r):
    return [(cx + (r if q % 2 == 0 else r * 0.42) * math.cos(-math.pi / 2 + q * math.pi / 5),
             cy + (r if q % 2 == 0 else r * 0.42) * math.sin(-math.pi / 2 + q * math.pi / 5)) for q in range(10)]


def _glow(doc, layer, shape, col, bg, n=10, grow=3.0, power=2.0, t0=0.0):
    """A soft glow from stepped copies: shape(scale) gives the outline; big faint first, small bright last.
    t0 > 0 drops the faintest steps, so the glow does not paint a dark ring over what lies under it."""
    for k in range(n):
        t = t0 + (1 - t0) * k / (n - 1)
        doc.add(layer, Shape(polygon(shape(grow - (grow - 1) * (k / (n - 1)))), fill=mix(bg, col, t ** power)))


def glitter_curtain(rng, W, H, pal=None):
    bg = rng.choice(DARKS)
    doc = Doc(W, H, bg)
    doc.layer("Strands")
    doc.layer("Sparkles")
    m = min(W, H)
    n = rng.choice([24, 32, 44])
    shape = rng.choice(["wave", "v", "flat", "arch"])
    for i in range(n):
        x = W * (i + rng.uniform(0.2, 0.8)) / n
        t = x / W
        if shape == "wave":
            L = H * (0.35 + 0.25 * math.sin(t * math.pi * 2 + 1)) + rng.uniform(-0.06, 0.06) * H
        elif shape == "v":
            L = H * (0.25 + 0.5 * abs(2 * t - 1)) + rng.uniform(-0.05, 0.05) * H
        elif shape == "arch":
            L = H * (0.75 - 0.45 * math.sin(t * math.pi)) + rng.uniform(-0.05, 0.05) * H
        else:
            L = H * rng.uniform(0.3, 0.8)
        lw = m * 0.0015
        doc.add("Strands", Shape(polygon([(x - lw, 0), (x + lw, 0), (x + lw, L), (x - lw, L)]), fill=mix(bg, GOLDS[0], 0.45)))
        y = rng.uniform(0, m * 0.04)
        while y < L:                                         # beads and stars along the strand
            col = rng.choice(GOLDS)
            r = m * rng.uniform(0.004, 0.009)
            if rng.random() < 0.18:
                doc.add("Sparkles", Shape(polygon(_star5(x, y, r * 2.2)), fill=col))
            else:
                doc.add("Sparkles", Shape(polygon(_circle(x, y, r, 14)), fill=col))
            y += m * rng.uniform(0.02, 0.045)
        r = m * rng.uniform(0.016, 0.03)                     # a star at the end, with a soft glow
        col = rng.choice(GOLDS)
        _glow(doc, "Sparkles", lambda s, x=x, L=L, r=r: _circle(x, L, r * s * 0.8, 24), col, bg, n=5, grow=1.8, t0=0.45)
        doc.add("Sparkles", Shape(polygon(_star5(x, L, r) if rng.random() < 0.6 else _star4(x, L, r * 1.3)), fill=mix(col, "#FFFFFF", 0.3)))
    seal(doc, W, H)
    title = ("Golden Glitter Curtain, Hanging Strands of Gold Stars and Sparkling Beads on a Dark Background, "
             "Luxury Festive Christmas New Year Party Decoration")
    return doc, _info("glitter_curtain", "Golden Glitter Curtain", title, ["Golden Glitter Curtain", "Hanging Gold Stars", "Gold Star Strands"],
                      "Hanging strands of gold stars and beads of different lengths, glowing at the ends.",
                      ["glitter", "gold", "golden", "stars", "curtain", "hanging", "sparkle", "festive", "christmas", "new year",
                       "party", "luxury", "celebration", "decoration", "background"], GOLDS[:3], bg, element=False,
                      extra={"themed": True, "noun": ""})


def confetti_fall(rng, W, H, pal=None):
    gold = rng.random() < 0.55
    cols = GOLDS if gold else rng.choice([["#FF3D7F", "#FFD23F", "#3DCCC7", "#7B61FF", "#FF8A3D"],
                                          ["#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#F4A261"],
                                          ["#FF5AC8", "#8A3AFF", "#2A8AFF", "#7AF0FF", "#FFE14D"]])
    bg = rng.choice(DARKS) if gold or rng.random() < 0.5 else rng.choice(["#FFFFFF", "#FBF6EC"])
    doc = Doc(W, H, bg)
    doc.layer("Confetti")
    m = min(W, H)
    edge = rng.choice(["top", "top", "frame", "corners"])
    n = rng.choice([1800, 2600, 3400])
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if edge == "top":
            keep = math.exp(-y / (H * 0.28))
        elif edge == "frame":
            d = min(x, W - x, y, H - y) / m
            keep = math.exp(-d / 0.09)
        else:
            d = min(math.hypot(x, y), math.hypot(W - x, y), math.hypot(x, H - y), math.hypot(W - x, H - y)) / m
            keep = math.exp(-d / 0.22)
        if rng.random() > keep:
            continue
        col = rng.choice(cols)
        s = m * rng.uniform(0.006, 0.016)
        kind = rng.choice(["rect", "rect", "circle", "star", "streamer"])
        a = rng.uniform(0, math.pi)
        if kind == "rect":
            w, h = s * 0.6, s * 1.4
            pts = [(-w, -h), (w, -h), (w, h), (-w, h)]
            pts = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in pts]
        elif kind == "circle":
            pts = _circle(x, y, s * 0.7, 16)
        elif kind == "star":
            pts = _star5(x, y, s * 1.3)
        else:                                                # a curly streamer
            L, lw = s * rng.uniform(4, 7), s * 0.3
            ctr = [(x + L * q / 20 * math.cos(a) + s * math.sin(q / 20 * 3 * math.pi) * -math.sin(a),
                    y + L * q / 20 * math.sin(a) + s * math.sin(q / 20 * 3 * math.pi) * math.cos(a)) for q in range(21)]
            pts = [(px - lw * math.sin(a), py + lw * math.cos(a)) for px, py in ctr] + \
                  [(px + lw * math.sin(a), py - lw * math.cos(a)) for px, py in ctr[::-1]]
        doc.add("Confetti", Shape(polygon(pts), fill=col))
    seal(doc, W, H)
    lookw = "Gold" if gold else "Colorful"
    where = {"top": "Falling from the Top", "frame": "Framing the Edges", "corners": "Bursting from the Corners"}[edge]
    title = (f"{lookw} Confetti {where}, Stars, Streamers and Sparkle Pieces Overlay, Festive Celebration Party Background "
             f"with Copy Space")
    return doc, _info("confetti_fall", f"{lookw} Confetti Overlay", title, [f"{lookw} Confetti Overlay", "Falling Confetti Border", "Party Confetti Frame"],
                      f"{lookw} confetti, stars and streamers {where.lower()}, leaving space in the middle.",
                      ["confetti", "falling", "celebration", "party", "festive", "stars", "streamers", "birthday", "new year", "border",
                       "frame", "overlay", "copy space", "background", "sparkle"] + (["gold", "golden"] if gold else ["colorful"]),
                      cols[:3], bg, element=False, extra={"themed": True, "noun": ""})


PRISM = ["#FF3B3B", "#FF9A2E", "#FFE45C", "#5CFF8A", "#38C8FF", "#5B6CFF", "#B04BFF"]


def prism_leak(rng, W, H, pal=None):
    bg = rng.choice(["#050507", "#07070C"])
    doc = Doc(W, H, bg)
    doc.layer("Light")
    m = min(W, H)
    D = math.hypot(W, H)
    doc.layer("Streaks")
    fx, fy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
    _glow(doc, "Light", lambda k: _circle(fx, fy, m * 0.09 * k, 48), "#FFFFFF", bg, n=12, grow=4, power=2.4)
    n = rng.choice([1, 2, 2, 3])
    for _ in range(n):
        ang = rng.uniform(-0.9, 0.9) + rng.choice([0, math.pi / 2])
        cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
        width = m * rng.uniform(0.16, 0.28)
        c, s = math.cos(ang), math.sin(ang)
        seq = PRISM if rng.random() < 0.5 else PRISM[::-1]
        nb = len(seq) * 3
        cols = [mix(PRISM[0], PRISM[0], 0)] * 0
        from .spectrum import _ramp
        cols = _ramp(seq, nb)
        L = D * 0.7
        for k in range(nb):                                  # stepped colour bands across the streak, tapering at both ends
            v0, v1 = -width / 2 + width * k / nb, -width / 2 + width * (k + 1) / nb + width * 0.004
            edge = abs((k + 0.5) / nb - 0.5) * 2              # 0 in the middle, 1 at the sides
            col = mix(cols[k], "#FFFFFF", 0.25 * (1 - edge))
            col = mix(bg, col, 1 - 0.55 * edge ** 2)
            pts = []
            for q in range(25):
                u = -L + 2 * L * q / 24
                taper = math.cos(u / L * math.pi / 2) ** 0.6
                pts.append((u, v0 * taper))
            for q in range(24, -1, -1):
                u = -L + 2 * L * q / 24
                taper = math.cos(u / L * math.pi / 2) ** 0.6
                pts.append((u, v1 * taper))
            doc.add("Streaks", Shape(polygon([(cx + u * c - v * s, cy + u * s + v * c) for u, v in pts]), fill=col))
    seal(doc, W, H)
    title = ("Prism Light Leak, Rainbow Spectrum Flare Streaks Crossing a Black Background, Crystal Refraction Glow Overlay Effect, "
             "Abstract Light Background")
    return doc, _info("prism_leak", "Prism Light Leak", title, ["Prism Light Leak", "Rainbow Flare Overlay", "Spectrum Light Streaks"],
                      "Soft rainbow light streaks crossing a black background like a prism flare.",
                      ["light leak", "prism", "rainbow", "flare", "spectrum", "refraction", "glow", "light", "overlay", "effect",
                       "abstract", "background", "crystal", "lens"], PRISM[:3], bg, element=False, extra={"themed": True, "noun": ""})


def lens_flare(rng, W, H, pal=None):
    bg = rng.choice(DARKS)
    tint = rng.choice([("#FFD27A", "#FF8A3D"), ("#9FD8FF", "#3D7BFF"), ("#FFB3E6", "#B04BFF"), ("#FFFFFF", "#FFD27A")])
    doc = Doc(W, H, bg)
    for ln in ("Glow", "Rays", "Ghosts", "Core"):
        doc.layer(ln)
    m = min(W, H)
    cx, cy = W * rng.uniform(0.2, 0.45), H * rng.uniform(0.2, 0.45)
    _glow(doc, "Glow", lambda k: _circle(cx, cy, m * 0.12 * k, 60), tint[1], bg, n=12, grow=4, power=2.2)
    nr = rng.choice([8, 12, 16])
    for k in range(nr):                                      # starburst rays, alternating long and short
        a = 2 * math.pi * k / nr + rng.uniform(-0.05, 0.05)
        L = m * (0.55 if k % 2 == 0 else 0.28) * rng.uniform(0.8, 1.2)
        def ray(scale, a=a, L=L):                            # noqa: E306
            w = m * 0.006 * scale
            return [(cx - w * math.sin(a), cy + w * math.cos(a)), (cx + L * math.cos(a), cy + L * math.sin(a)),
                    (cx + w * math.sin(a), cy - w * math.cos(a))]
        _glow(doc, "Rays", ray, tint[0], bg, n=5, grow=3, power=1.5)
    # halo ring
    R = m * rng.uniform(0.22, 0.3)
    for k in range(6):
        t = k / 5
        w = m * 0.012 * (1 - t * 0.8)
        o = _circle(cx, cy, R + w, 120)
        i = _circle(cx, cy, R - w, 120)[::-1]
        doc.add("Ghosts", Shape(polygon(o + i), fill=mix(bg, tint[1], 0.15 + 0.25 * t)))
    # ghosts along the line through the centre of the frame
    dx, dy = W / 2 - cx, H / 2 - cy
    for k in range(rng.choice([4, 5, 6])):
        f = rng.uniform(0.5, 2.0)
        gx, gy = cx + dx * f, cy + dy * f
        r = m * rng.uniform(0.02, 0.07)
        col = rng.choice(PRISM)
        sides = rng.choice([6, 6, 0])
        shape = (lambda s, gx=gx, gy=gy, r=r: [(gx + r * s * math.cos(q * math.pi / 3), gy + r * s * math.sin(q * math.pi / 3)) for q in range(6)]) \
            if sides else (lambda s, gx=gx, gy=gy, r=r: _circle(gx, gy, r * s, 36))
        _glow(doc, "Ghosts", shape, mix(bg, col, 0.45), bg, n=5, grow=1.6, power=1.2)
    _glow(doc, "Core", lambda k: _circle(cx, cy, m * 0.02 * k, 40), "#FFFFFF", tint[0], n=8, grow=3, power=1.5)
    doc.add("Core", Shape(polygon(_star4(cx, cy, m * 0.09, 0.08)), fill="#FFFFFF"))
    seal(doc, W, H)
    title = ("Lens Flare Light Effect, Glowing Sun Starburst with Rays, Halo Ring and Colorful Hexagon Ghosts on a Dark Background, "
             "Optical Light Overlay")
    return doc, _info("lens_flare", "Lens Flare Light Effect", title, ["Lens Flare Light Effect", "Sun Starburst Flare", "Glowing Lens Flare"],
                      "A lens flare: bright core, starburst rays, halo ring and coloured ghosts along a line.",
                      ["lens flare", "flare", "light", "glow", "sun", "starburst", "rays", "halo", "optical", "effect", "overlay",
                       "sparkle", "shine", "background"], list(tint), bg, element=False, extra={"themed": True, "noun": ""})


MOSAIC = [["#FF2E63", "#08D9D6", "#252A34", "#FFD23F", "#7B61FF", "#FFFFFF"],
          ["#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#1D3557", "#F4A261"],
          ["#FF5AC8", "#8A3AFF", "#2A8AFF", "#7AF0FF", "#FFE14D", "#111111"],
          ["#264653", "#2A9D8F", "#E9C46A", "#F4A261", "#E76F51", "#FFFFFF"]]


def tri_mosaic(rng, W, H, pal=None):
    cols = rng.choice(MOSAIC)
    doc = Doc(W, H, cols[-1])
    doc.layer("Triangles")
    n = rng.choice([10, 14, 18, 24])
    cs = W / n
    rows = int(math.ceil(H / cs))
    by = {}
    for j in range(rows):
        for i in range(n):
            x0, y0 = i * cs, j * cs
            corners = [(x0, y0), (x0 + cs, y0), (x0 + cs, y0 + cs), (x0, y0 + cs)]
            if rng.random() < 0.5:
                tris = [[corners[0], corners[1], corners[2]], [corners[0], corners[2], corners[3]]]
            else:
                tris = [[corners[0], corners[1], corners[3]], [corners[1], corners[2], corners[3]]]
            for t in tris:
                by.setdefault(rng.choice(cols), []).append(t)
    for c, ts in by.items():
        for t in ts:
            doc.add("Triangles", Shape(polygon(t), fill=c))
    seal(doc, W, H)
    title = ("Colorful Triangle Mosaic Pattern, Geometric Grid of Bold Random Colored Triangles, Modern Abstract Seamless Background")
    return doc, _info("tri_mosaic", "Colorful Triangle Mosaic", title, ["Colorful Triangle Mosaic", "Geometric Triangle Pattern", "Bold Triangle Grid"],
                      "A grid of triangles in bold random colours.",
                      ["triangles", "mosaic", "geometric", "pattern", "colorful", "abstract", "modern", "grid", "background", "bold",
                       "memphis", "shapes", "tile", "vibrant"], cols[:3], cols[-1], element=False, extra={"repeats": (1, 1)})


STYLES = {"glitter_curtain": "Golden glitter curtain", "confetti_fall": "Confetti overlay", "prism_leak": "Prism light leak",
          "lens_flare": "Lens flare", "tri_mosaic": "Colourful triangle mosaic"}
GENERATORS = {k: globals()[k] for k in STYLES}
