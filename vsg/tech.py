"""Technology-style artwork: circuit boards, network plexus, synthwave grid,
flowing data lines and particle dot waves. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, circle, smooth_open, shade, mix, luminance, contrast
from .params import S, cells, count, spacing, var, blocked

STYLES = {
    "circuit": "Circuit board",
    "network": "Network plexus",
    "synthwave": "Synthwave grid",
    "datawave": "Flowing data lines",
    "dotwave": "Particle dot wave",
    "wavegrid": "3D wave grid surface",
}

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def _dark_bg(pal):
    if luminance(pal.bg) < 0.12:
        return pal.bg
    return shade(min(pal.colors + [pal.bg], key=luminance), -0.6)


def _bright(pal, bg, k=2):
    cs = sorted(pal.colors + [pal.bg], key=lambda c: -contrast(c, bg))
    return cs[:k] if len(cs) >= k else cs + cs


def circuit_shapes(rng, Wd, Ht, ink, accent, bg, g=None, traces=None):
    """Circuit traces on a grid, ending in pads, with a few chips."""
    g = g or S(min(Wd, Ht) / rng.randint(28, 40))
    nx, ny = int(Wd / g), int(Ht / g)
    used = set()
    shapes = []
    lw = g * 0.18
    n = traces or count(int(nx * ny / 18), 4, 2000)
    for _ in range(n):
        x, y = rng.randrange(nx), rng.randrange(ny)
        if (x, y) in used or blocked((x + 0.5) * g, (y + 0.5) * g, Wd, Ht):
            continue
        d = rng.randrange(0, 8, 2)  # start orthogonal
        pts = [(x, y)]
        used.add((x, y))
        for _step in range(rng.randint(3, 14)):
            if rng.random() < 0.35:
                d = (d + rng.choice([1, -1])) % 8
            dx, dy = DIRS[d]
            nxp, nyp = x + dx, y + dy
            if not (0 <= nxp < nx and 0 <= nyp < ny) or (nxp, nyp) in used or blocked((nxp + 0.5) * g, (nyp + 0.5) * g, Wd, Ht):
                break
            x, y = nxp, nyp
            used.add((x, y))
            if pts[-1] != (x, y):
                if len(pts) >= 2 and (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]) == (dx, dy):
                    pts[-1] = (x, y)
                else:
                    pts.append((x, y))
        if len(pts) < 2:
            continue
        P = [((px + 0.5) * g, (py + 0.5) * g) for px, py in pts]
        col = accent if rng.random() < 0.18 else ink
        shapes.append(Shape(polygon(P, closed=False), stroke=col, width=lw, cap="round", join="round"))
        for (px, py) in (P[0], P[-1]):
            shapes.append(Shape(circle(px, py, g * 0.32), fill=col))
            shapes.append(Shape(circle(px, py, g * 0.14), fill=bg))
    for _ in range(count(rng.randint(1, 4), 0, 40)):
        cw, ch = rng.randint(3, 6) * g, rng.randint(3, 6) * g
        x0, y0 = rng.uniform(0, Wd - cw), rng.uniform(0, Ht - ch)
        if blocked(x0 + cw / 2, y0 + ch / 2, Wd, Ht):
            continue
        shapes.append(Shape(rect(x0, y0, cw, ch), fill=bg, stroke=ink, width=lw))
        shapes.append(Shape(rect(x0 + g * 0.6, y0 + g * 0.6, cw - g * 1.2, ch - g * 1.2), fill=shade(ink, -0.35) if luminance(ink) > 0.3 else shade(ink, 0.3)))
        k = int(cw / g)
        for i in range(k):
            xx = x0 + (i + 0.5) * cw / k
            for yy, sgn in ((y0, -1), (y0 + ch, 1)):
                shapes.append(Shape(polygon([(xx, yy), (xx, yy + sgn * g * 0.6)], closed=False), stroke=ink, width=lw, cap="butt"))
    return shapes


def _info(style, subject, motifs, tags, colors, bg, size_class="large_digital", kind="background"):
    return {"kind": kind, "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors,
            "bg": bg, "size_class": size_class, "tech": True}


def circuit(rng, W, H, pal):
    bg = _dark_bg(pal) if rng.random() < 0.75 else pal.bg
    ink, accent = _bright(pal, bg, 2)
    if rng.random() < 0.5:
        ink = mix(ink, bg, 0.35)
    doc = Doc(W, H, bg)
    for sh in circuit_shapes(rng, W, H, ink, accent, bg):
        doc.add("Circuit", sh)
    return doc, _info("circuit", "Circuit Board Technology", ["circuit board", "electronic circuit", "pcb", "microchip", "traces"],
                      ["technology", "digital", "hardware", "electronics", "futuristic", "hi tech", "engineering"], [ink, accent], bg)


def network(rng, W, H, pal):
    bg = _dark_bg(pal) if rng.random() < 0.65 else pal.bg
    ink, accent = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    d = S(min(W, H) * rng.uniform(0.07, 0.11))
    pts = []
    tries = 0
    target = count(int(W * H / (d * d) * 0.9), 10, 1500)
    mode = rng.choice(["all", "band", "corner"])
    while len(pts) < target and tries < target * 40:
        tries += 1
        x, y = rng.uniform(-0.03, 1.03) * W, rng.uniform(-0.03, 1.03) * H
        if blocked(x, y, W, H):
            continue
        if mode == "band" and abs(y - (H * 0.5 + H * 0.25 * math.sin(x / W * math.pi * 2))) > H * 0.28 and rng.random() < 0.85:
            continue
        if mode == "corner" and (x / W + y / H) < rng.uniform(0.6, 1.2):
            continue
        if any((x - px) ** 2 + (y - py) ** 2 < spacing(d * 0.55) ** 2 for px, py in pts):
            continue
        pts.append((x, y))
    line_col = mix(ink, bg, 0.45)
    lw = min(W, H) * 0.0018
    link = d * 1.55
    for i, (x1, y1) in enumerate(pts):
        for (x2, y2) in pts[i + 1:]:
            if (x1 - x2) ** 2 + (y1 - y2) ** 2 < link * link:
                doc.add("Links", Shape(polygon([(x1, y1), (x2, y2)], closed=False), stroke=line_col, width=lw, cap="round"))
    for (x, y) in pts:
        big = rng.random() < 0.12
        doc.add("Nodes", Shape(circle(x, y, lw * (5 if big else rng.uniform(1.6, 3))), fill=accent if big else ink))
    return doc, _info("network", "Network Connection Plexus", ["network", "connections", "plexus", "nodes", "connected dots"],
                      ["technology", "data", "communication", "social network", "digital", "blockchain", "science"], [ink, accent], bg)


def synthwave(rng, W, H, pal):
    bg = _dark_bg(pal)
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    hz = H * rng.uniform(0.52, 0.62)
    # sun with cut bands
    R = S(min(W, H) * rng.uniform(0.2, 0.3))
    cx = W * rng.uniform(0.35, 0.65)
    doc.add("Sun", Shape(circle(cx, hz - R * 0.35, R), fill=c1))
    nb = 6
    for i in range(nb):
        y = hz - R * 0.35 + R * (i / nb) * 0.95
        h = R * 0.035 * (i + 1)
        doc.add("Sun", Shape(rect(cx - R * 1.1, y, R * 2.2, h), fill=bg))
    # mountains
    if rng.random() < 0.6:
        pts = [(-W * 0.02, hz)]
        x = 0
        while x < W:
            x += W * rng.uniform(0.05, 0.12)
            pts.append((x, hz - H * rng.uniform(0.03, 0.14)))
            x += W * rng.uniform(0.04, 0.1)
            pts.append((x, hz - H * rng.uniform(0.0, 0.04)))
        pts.append((W * 1.02, hz))
        doc.add("Mountains", Shape(polygon(pts), fill=shade(bg, 0.12)))
    doc.add("Floor", Shape(rect(0, hz, W, H - hz), fill=shade(bg, 0.05)))
    lw = min(W, H) * 0.003
    vpx = W / 2
    nlines = cells(24, 6, 80)
    for i in range(-nlines, nlines + 1):
        x_bottom = vpx + i * (W / nlines) * 1.6
        doc.add("Grid", Shape(polygon([(vpx + (x_bottom - vpx) * 0.02, hz), (x_bottom, H * 1.02)], closed=False), stroke=c2, width=lw, cap="butt"))
    k = cells(12, 4, 40)
    for j in range(1, k + 1):
        t = (j / k) ** 2.2
        y = hz + (H - hz) * t
        doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=c2, width=lw * (0.6 + t), cap="butt"))
    doc.add("Grid", Shape(polygon([(0, hz), (W, hz)], closed=False), stroke=c2, width=lw * 1.4, cap="butt"))
    return doc, _info("synthwave", "Retro Synthwave Grid", ["synthwave", "retrowave", "perspective grid", "neon sun", "80s"],
                      ["retro futuristic", "cyberpunk", "vaporwave", "arcade", "outrun", "technology"], [c1, c2], bg)


def datawave(rng, W, H, pal):
    bg = _dark_bg(pal) if rng.random() < 0.6 else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    n = count(rng.randint(30, 60), 5, 200)
    amp = var(H * rng.uniform(0.12, 0.25))
    f = rng.uniform(0.6, 1.4)
    tw = rng.uniform(0.5, 2.0)
    base = H * rng.uniform(0.35, 0.65)
    spread = H * rng.uniform(0.15, 0.35)
    lw = min(W, H) * 0.0016
    for i in range(n):
        t = i / (n - 1)
        pts = []
        for k in range(25):
            x = -W * 0.05 + W * 1.1 * k / 24
            u = x / W
            y = base + (t - 0.5) * spread * (1 + 0.8 * math.sin(math.tau * u * 0.7 + 1)) \
                + amp * math.sin(math.tau * (f * u) + t * tw) * (0.6 + 0.4 * math.cos(math.tau * u * 0.5))
            pts.append((x, y))
        doc.add("Lines", Shape(smooth_open(pts), stroke=mix(c1, c2, t), width=lw, cap="butt"))
    return doc, _info("datawave", "Flowing Digital Wave Lines", ["wave lines", "flowing lines", "digital wave", "line art", "data stream"],
                      ["technology", "futuristic", "sound wave", "motion", "energy", "science"], [c1, c2], bg)


def dotwave(rng, W, H, pal):
    bg = _dark_bg(pal) if rng.random() < 0.65 else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    nx = cells(rng.randint(60, 90), 15, 200)
    nz = cells(rng.randint(26, 40), 8, 120)
    hz = H * rng.uniform(0.3, 0.45)
    amp = var(H * rng.uniform(0.05, 0.1))
    ph = rng.uniform(0, math.tau)
    for j in range(nz):
        t = (j + 1) / nz            # depth 0 far -> 1 near
        persp = 0.25 + 0.75 * t
        for i in range(nx + 1):
            u = i / nx - 0.5
            x = W / 2 + u * W * (0.6 + 1.2 * t)
            y = hz + (H * 1.05 - hz) * t ** 1.6 + amp * persp * math.sin(u * 6 + j * 0.35 + ph) * math.cos(u * 3 - j * 0.2)
            if -W * 0.02 <= x <= W * 1.02 and y <= H * 1.02:
                r = min(W, H) * 0.0028 * persp
                doc.add("Particles", Shape(circle(x, y, r), fill=mix(c2, c1, t)))
    return doc, _info("dotwave", "Particle Dot Wave", ["particles", "dot wave", "dotted landscape", "data points", "3d wave"],
                      ["technology", "big data", "futuristic", "digital", "abstract science", "cyber"], [c1, c2], bg)


def wavegrid(rng, W, H, pal):
    """3D wireframe surface with ripples, seen in perspective; fills the frame."""
    bg = _dark_bg(pal) if rng.random() < 0.85 else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    nu, nv = cells(rng.randint(64, 96), 20, 260), cells(rng.randint(26, 36), 8, 100)
    amp = var(rng.uniform(0.35, 0.6))
    mode = rng.choice(["ripple", "waves", "dunes"])
    ph = rng.uniform(0, 6)
    horizon = H * rng.uniform(0.02, 0.12)
    def z(u, v):
        if mode == "ripple":
            d = math.hypot((u - 0.5) * 1.77, (v - 0.7) * 1.4)
            return amp * 0.4 * math.sin(d * 14 - ph) * math.exp(-d * 2.5)
        if mode == "waves":
            return amp * 0.55 * math.sin(u * 14 + ph) * math.cos(v * 4 + ph * 0.5)
        return amp * 0.7 * math.sin(u * 9 + v * 3 + ph) ** 2 - amp * 0.3
    def proj(u, v):
        depth = 1.0 + v * 2.6           # v = 0 near, 1 far
        x = W / 2 + (u - 0.5) * W * 4.6 / depth   # wide enough that the far corners stay outside the frame
        y = horizon + (1.0 - z(u, v) * (1 - v * 0.4)) * H * 0.95 / depth
        return x, y
    lw = min(W, H) * 0.0018
    near = -int(nv * 0.25)   # rows in front of the camera plane so the near edge never shows
    for j in range(near, nv + 1):
        v = j / nv
        pts = [proj(i / nu, v) for i in range(nu + 1)]
        if min(y for _, y in pts) > H * 1.05:
            continue
        doc.add("Grid", Shape(smooth_open(pts), stroke=mix(c1, c2, max(0.0, v)), width=lw * (1.3 - 0.6 * max(0.0, v)), cap="round"))
    for i in range(nu + 1):
        u = i / nu
        pts = [proj(u, j / nv) for j in range(near, nv + 1)]
        doc.add("Grid", Shape(smooth_open(pts), stroke=mix(c1, c2, 0.5), width=lw * 0.8, cap="round"))
    return doc, _info("wavegrid", "3D Wave Grid Surface", ["3d wave", "wireframe", "grid surface", "ripple effect", "mesh"],
                      ["technology", "futuristic", "digital landscape", "data", "cyber", "abstract science"], [c1, c2], bg)


GENERATORS = {"wavegrid": wavegrid, "circuit": circuit, "network": network, "synthwave": synthwave, "datawave": datawave, "dotwave": dotwave}

from . import tech2 as _t2      # noqa: E402  cloud, code editor, devices, chip, globe, signal, pixels
STYLES.update(_t2.STYLES)
GENERATORS.update(_t2.GENERATORS)
