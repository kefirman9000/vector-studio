"""Technology-style artwork: circuit boards, network plexus, synthwave grid,
flowing data lines and particle dot waves. Flat colors only."""
import math

from . import anim as _A

from .core import Doc, Shape, Path, polygon, rect, circle, smooth_open, shade, mix, luminance, contrast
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
    ph_ = _A.frac(_A.per_loop(0.9)) if _A.t() is not None else 0.0    # videos: the floor glides towards you
    for j in range(0 if ph_ else 1, k + 1):
        t = ((j + ph_) / k) ** 2.2
        if t > 1.0:
            continue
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
    ph = rng.uniform(0, math.tau) + math.tau * (_A.t() or 0.0)      # videos: the wave rolls through once per loop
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


def _union_quads(quads, shrink=0.0):
    """Union of small quads into a few clean polygons (a folded strip of a surface would otherwise cancel
    itself out under nonzero fill)."""
    import pyclipper
    SC = 64.0
    pc = pyclipper.Pyclipper()
    n = 0
    for q in quads:
        ip = [(int(x * SC), int(y * SC)) for x, y in q]
        if abs(pyclipper.Area(ip)) < 4:
            continue
        if not pyclipper.Orientation(ip):
            ip = ip[::-1]
        try:
            pc.AddPath(ip, pyclipper.PT_SUBJECT, True); n += 1
        except pyclipper.ClipperException:
            pass
    if not n:
        return []
    polys = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
    if shrink > 0 and polys:            # pulled in a little so the edges shared with the next strip stay visible
        co = pyclipper.PyclipperOffset()
        co.AddPaths(polys, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        polys = co.Execute(-shrink * SC)
    return [[(x / SC, y / SC) for x, y in poly] for poly in polys]


def wavegrid(rng, W, H, pal):
    """3D wireframe surface seen through a real camera: the horizon height, the viewing angle, the lens, the
    camera height, the grid size and how far the surface runs all vary, so it can reach the horizon and fade
    out, or end in a floating edge. The surface is drawn strip by strip from far to near, each strip painted
    in the background color first, so ridges hide the lines behind them."""
    bg = _dark_bg(pal) if rng.random() < 0.85 else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    look = rng.choice(["grid", "grid", "grid", "rows", "rows", "dots"])
    mode = rng.choice(["ripple", "waves", "dunes", "hills", "mountains", "swell"])
    # ---- camera
    fov = math.radians(rng.uniform(48, 82))
    f = W / 2 / math.tan(fov / 2)
    cx, cy = W / 2, H / 2
    hy = H * rng.choice([rng.uniform(-0.25, 0.02), rng.uniform(0.05, 0.3), rng.uniform(0.05, 0.3), rng.uniform(0.3, 0.5)])
    pitch = math.atan((cy - hy) / f)               # looking down: the horizon sits above the middle
    cam_h = rng.uniform(1.5, 6.0)
    reach = rng.choice(["horizon", "horizon", "far", "mid", "near"])
    far = {"horizon": rng.uniform(60, 120), "far": rng.uniform(28, 50), "mid": rng.uniform(14, 26), "near": rng.uniform(7, 12)}[reach] * cam_h / 3
    cp, sp = math.cos(pitch), math.sin(pitch)
    yaw = math.radians(rng.choice([0, 0, rng.uniform(-35, 35)]))          # camera turned to the side
    roll = math.radians(rng.choice([0, 0, 0, rng.uniform(-12, 12)]))      # tilted horizon
    cyw, syw, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(roll), math.sin(roll)
    def proj(x, d, zz):
        """Screen point, or None behind the camera."""
        x, d = x * cyw - d * syw, x * syw + d * cyw
        Z = zz - cam_h
        dc = d * cp - Z * sp
        if dc < 0.05:
            return None
        up = d * sp + Z * cp
        u, v = f * x / dc, -f * up / dc
        return cx + u * cr - v * sr, cy + u * sr + v * cr
    def depth(d, zz=0.0):
        return d * cp - (zz - cam_h) * sp
    def low(d):          # lowest point of a flat row across the frame
        ys = []
        for k in range(21):
            q = proj((-1 + k / 10) * d * 2, d, 0)
            if q and -W * 0.2 < q[0] < W * 1.2:
                ys.append(q[1])
        return min(ys) if ys else H * 2
    # nearest row: just below the bottom edge (all along it, when the horizon is tilted)
    d_near = 0.2
    while low(d_near) > H * 1.12 and d_near < far * 0.5:
        d_near *= 1.08
    d_near /= 1.08 ** 2
    # grid size: denser for a far-reaching surface so the near cells are not huge
    def high(d):          # highest point of a flat row across the frame
        ys = []
        for k in range(21):
            q = proj((-1 + k / 10) * d * 2, d, 0)
            if q and -W * 0.2 < q[0] < W * 1.2:
                ys.append(q[1])
        return max(ys) if ys else -H
    d_top = d_near
    while d_top < far and high(d_top) > -H * 0.1:     # looking down: rows past the top edge are never seen
        d_top *= 1.05
    rows_target = {"grid": rng.randint(34, 60), "dots": rng.randint(30, 50), "rows": rng.randint(50, 90)}[look]
    if d_top < far:                      # looking down: size the cells to what is on screen
        far = d_top * 1.1
        cell = (far - d_near) / cells(rows_target, 10, 200)
    elif reach == "horizon":             # cells sized near the camera; they shrink toward the horizon by themselves
        cell = max(d_near * rng.uniform(0.25, 0.6) * 40 / rows_target, (far - d_near) / 260)
    else:
        cell = (far - d_near) / cells(rows_target, 10, 200)
    nrows = int((far - d_near) / cell)
    # columns wide enough to fill the frame at the far edge
    X = (W / 2 + W * 0.1) * depth(far) / f / max(0.5, cyw) + abs(syw) * far + abs(sr) * H * depth(far) / f
    ncols = int(2 * X / cell)
    if ncols > 180:          # very wide: thin out the columns (rows stay dense)
        ccell = 2 * X / 180
    else:
        ccell = cell
    ncols = int(2 * X / ccell)
    # ---- surface
    L = cell * rng.uniform(5, 14)                  # feature size
    amp = var(rng.uniform(0.3, 0.8)) * cam_h
    ph = rng.uniform(0, 6)
    span = far - d_near
    bumps = [(rng.uniform(-0.6, 0.6) * X, d_near + rng.uniform(0.15, 0.95) * span, L * rng.uniform(0.8, 1.8), rng.uniform(0.5, 1.0))
             for _ in range(rng.randint(4, 9))]
    rc = (rng.uniform(-0.2, 0.2) * X, d_near + span * rng.uniform(0.3, 0.6))
    def z0(x, d):
        if mode == "ripple":
            r = math.hypot(x - rc[0], d - rc[1]) / L
            return 0.6 * math.sin(r * 3.0 - ph) * math.exp(-r * 0.35)
        if mode == "waves":
            return 0.6 * math.sin(x / L * 1.6 + ph) * math.cos(d / L * 0.9 + ph * 0.5)
        if mode == "dunes":
            return 0.9 * math.sin(x / L + d / L * 0.35 + ph) ** 2 - 0.4
        if mode == "hills":
            return sum(hh * math.exp(-((x - bx) ** 2 + (d - by) ** 2) / (2 * r * r)) for bx, by, r, hh in bumps) - 0.15
        if mode == "mountains":
            t = sum(hh * math.exp(-((x - bx) ** 2 + (d - by) ** 2 * 0.6) / (2 * r * r)) for bx, by, r, hh in bumps)
            return 1.2 * t + 0.12 * t * math.sin(x / L * 7 + ph) * math.sin(d / L * 5) - 0.1
        return 0.5 * math.sin(x / L * 0.8 + ph) * math.sin(d / L * 0.6 + ph * 0.7)
    # keep the surface from turning edge-on to the camera: rows would pile up into a thick band there
    flat = 1.0
    js = list(range(0, nrows, max(1, nrows // 40)))
    xs = [(-0.5 + i / 30) * 2 * X * 0.6 for i in range(31)]
    for _ in range(14):
        worst = 9.0
        for j in js:
            d0, d1 = d_near + j * cell, d_near + (j + 1) * cell
            for x in xs:
                za, zb = flat * amp * z0(x, d0), flat * amp * z0(x, d1)
                A, B, A0, B0 = proj(x, d0, za), proj(x, d1, zb), proj(x, d0, 0), proj(x, d1, 0)
                C, C0 = proj(x + ccell, d1, flat * amp * z0(x + ccell, d1)), proj(x + ccell, d1, 0)
                if not (A and B and A0 and B0 and C and C0) or not (-W * 0.1 < A[0] < W * 1.1 and -H * 0.1 < A[1] < H * 1.1):
                    continue
                def across(P, Q, R):     # distance from P to the row through Q and R
                    tx, ty = R[0] - Q[0], R[1] - Q[1]
                    return abs((P[0] - Q[0]) * ty - (P[1] - Q[1]) * tx) / (math.hypot(tx, ty) or 1.0)
                nominal = across(A0, B0, C0)
                if nominal <= min(W, H) * 0.004:     # far away rows close up naturally (and fade out)
                    continue
                worst = min(worst, across(A, B, C) / nominal)
        if __import__("os").environ.get("VS_DEBUG"):
            print("  worst", round(worst, 3), round(flat, 2))
        if worst >= 0.35:
            break
        flat *= 0.85
    if __import__("os").environ.get("VS_DEBUG"):
        print("wavegrid", mode, look, reach, "flat", round(flat, 2), "rows", nrows, "cols", ncols, "yaw", round(math.degrees(yaw)), "roll", round(math.degrees(roll)))
    zf = lambda x, d: flat * amp * z0(x, d)      # noqa: E731
    lw = min(W, H) * 0.0018 * rng.uniform(0.8, 1.3)
    fade = reach == "horizon" or rng.random() < 0.4     # lines melt into the background far away
    if luminance(bg) > 0.55:                            # light backgrounds: strong, dark-enough lines and dots
        c1 = c1 if luminance(c1) < 0.45 else shade(c1, -0.45)
        c2 = c2 if luminance(c2) < 0.5 else shade(c2, -0.4)
        lw *= 1.3
    dref = depth(d_near + span * 0.1)
    sub = 4
    def row_pts(d):
        n = ncols * sub
        return [proj(-X + 2 * X * i / n, d, zf(-X + 2 * X * i / n, d)) for i in range(n + 1)]
    def style(d):
        t = (d - d_near) / span
        col = mix(c1, c2, min(1.0, t * 1.3))
        if fade:
            col = mix(col, bg, max(0.0, (t - 0.35) / 0.65) ** 1.4 * (0.92 if luminance(bg) < 0.55 else 0.7))
        w = lw * max(0.3, min(1.4, (dref / depth(d)) ** 0.5))
        return col, w
    rows = [row_pts(d_near + j * cell) for j in range(nrows + 1)]
    def lines(pts):         # a row split where it goes behind the camera
        out, cur = [], []
        for q in pts:
            if q is None:
                if len(cur) > 1:
                    out.append(cur)
                cur = []
            else:
                cur.append(q)
        if len(cur) > 1:
            out.append(cur)
        return out
    def ys(pts):
        return [q[1] for q in pts if q]
    for j in range(nrows, 0, -1):           # strip between row j (far) and row j - 1 (near), far to near
        fr, nr = rows[j], rows[j - 1]
        yn, yf = ys(nr), ys(fr)
        if not yn or not yf or (min(yn) > H * 1.05 and min(yf) > H * 1.05) or max(yn) < -H * 0.05:
            continue
        dj = d_near + (j - 1) * cell
        col, w = style(dj)
        if j == nrows:                       # the far edge: nothing behind it to hide
            c0, w0 = style(d_near + j * cell)
            for ln in lines(fr):
                doc.add("Grid", Shape(polyline_path(ln), stroke=c0, width=w0, cap="round"))
        quads = [(fr[i], fr[i + 1], nr[i + 1], nr[i]) for i in range(len(fr) - 1)
                 if fr[i] and fr[i + 1] and nr[i] and nr[i + 1]]
        for poly in _union_quads(quads, w * 0.55):
            doc.add("Grid", Shape(polygon(poly), fill=bg))
        if look == "grid":
            seg = Path()
            for i in range(0, ncols * sub + 1, sub):
                x = -X + 2 * X * i / (ncols * sub)
                pts = [proj(x, dj + cell * t / 4, zf(x, dj + cell * t / 4)) for t in range(5)]
                if any(q is None for q in pts) or all(not (-W * 0.05 < px < W * 1.05) for px, _ in pts):
                    continue
                seg.M(*pts[0])
                for p in pts[1:]:
                    seg.L(*p)
            if seg.cmds:
                doc.add("Grid", Shape(seg, stroke=mix(col, c2, 0.3), width=w * 0.7, cap="round"))
        if look == "dots":
            dots = Path()
            r = w * 2.4
            for i in range(0, ncols * sub + 1, sub):       # on the far edge of the strip: the next strip can't cover them
                if not fr[i]:
                    continue
                x, y = fr[i]
                if -r < x < W + r and -r < y < H + r:
                    dots.extend(circle(x, y, r))
            if dots.cmds:
                doc.add("Grid", Shape(dots, fill=col))
        else:
            for ln in lines(nr):
                doc.add("Grid", Shape(polyline_path(ln), stroke=col, width=w, cap="round"))
    subj = {"grid": "3D Wave Grid Surface", "rows": "3D Wave Line Landscape", "dots": "3D Particle Dot Surface"}[look]
    motifs = {"grid": ["3d wave", "wireframe", "grid surface", "perspective grid", "mesh"],
              "rows": ["3d wave", "line landscape", "terrain lines", "sound wave", "flowing lines"],
              "dots": ["3d dots", "particle surface", "dot grid", "digital wave", "point cloud"]}[look]
    if mode in ("hills", "mountains"):
        motifs = motifs + ["terrain", "mountains"]
    if mode == "ripple":
        motifs = motifs + ["ripple effect"]
    return doc, _info("wavegrid", subj, motifs,
                      ["technology", "futuristic", "digital landscape", "data", "cyber", "abstract science"], [c1, c2], bg)


def polyline_path(pts):
    p = Path().M(*pts[0])
    for x, y in pts[1:]:
        p.L(x, y)
    return p


GENERATORS = {"wavegrid": wavegrid, "circuit": circuit, "network": network, "synthwave": synthwave, "datawave": datawave, "dotwave": dotwave}

from . import tech2 as _t2      # noqa: E402  cloud, code editor, devices, chip, globe, signal, pixels
STYLES.update(_t2.STYLES)
GENERATORS.update(_t2.GENERATORS)

from . import waves2 as _w2      # noqa: E402  blend-line waves (twist, cross, rings, mesh, dots)
STYLES.update(_w2.STYLES)
GENERATORS.update(_w2.GENERATORS)
_datawave_classic = datawave


def _datawave(rng, W, H, pal):
    """The classic wave lines, or one of the newer blend-line looks."""
    if rng.random() < 0.4:
        return _datawave_classic(rng, W, H, pal)
    doc, info = _w2.line_waves(rng, W, H, pal)
    info["style"] = "datawave"
    return doc, info


GENERATORS["datawave"] = _datawave

from . import tech3 as _t3      # noqa: E402  data centre aisle, fibre optics
STYLES.update(_t3.STYLES)
GENERATORS.update(_t3.GENERATORS)

from . import people2 as _pp      # noqa: E402  raised hands with tech icons
STYLES["hands_tech"] = "Raised hands with tech icons"
GENERATORS["hands_tech"] = _pp.THEMED["tech"]

from . import tech4 as _t4      # noqa: E402  cloud data centre (isometric), laptop with code
STYLES.update(_t4.STYLES)
GENERATORS.update(_t4.GENERATORS)

from . import outline2 as _o2      # noqa: E402
STYLES["outline_tech"] = "Flat outline tech illustration"
GENERATORS["outline_tech"] = _o2.GENERATORS["outline_tech"]

STYLES["data_city"] = "Neon data city (isometric)"


def _data_city(rng, W, H, pal):
    from . import neon_iso as _ni           # imported here: neon_iso needs finance, which itself loads tech
    return _ni.data_city(rng, W, H, pal)


GENERATORS["data_city"] = _data_city


def _lazy_t5(name):
    def gen(rng, W, H, pal):
        from . import tech5 as _t5          # imported on use: tech5 pulls in iso, which loads tech
        return _t5.GENERATORS[name](rng, W, H, pal)
    return gen


for _k, _v in {"glow_circuits": "Circuit line bundles on a gradient", "swirl_arcs": "Swirling glowing arcs", "flow_streams": "Data flow streams",
               "dot_helix": "Glowing DNA helix of dots", "hud_rings": "HUD dials with glowing streaks", "particle_mesh": "Particle wave mesh",
               "dot_torus": "Particle torus tunnel", "glow_globe": "Glowing globe with circuit lines",
               "dot_sphere": "Particle sphere with orbit ring", "dot_wave": "Flowing particle wave",
               "dot_vortex": "Particle vortex / spiral galaxy",
               "iso_pillars": "Isometric glowing pillars",
               "iso_growth": "Isometric glowing growth pillars with coins and a leader"}.items():
    STYLES[_k] = _v
    GENERATORS[_k] = _lazy_t5(_k)

from . import xsaver as _xs      # noqa: E402  xscreensaver-inspired: digital code rain
STYLES.update(_xs.TECH_STYLES)
GENERATORS.update(_xs.TECH)


from . import trends2 as _t2  # noqa: E402
STYLES["hud_set"] = "HUD elements (crosshairs, radar, gauges)"
GENERATORS["hud_set"] = _t2.hud_set


from . import trends5 as _t5  # noqa: E402
STYLES["y2k_windows"] = "Y2K retro computer windows"
GENERATORS["y2k_windows"] = _t5.y2k_windows
STYLES["mech_drawing"] = "Mechanical engineering drawing"
GENERATORS["mech_drawing"] = _t5.mech_drawing


from . import retro_os as _ros  # noqa: E402  classic grey 90s desktop windows, frames and kits
STYLES.update(_ros.STYLES)
GENERATORS.update(_ros.GENERATORS)
from . import retro_os2 as _ros2  # noqa: E402  many small programs, pop ups without end
STYLES.update(_ros2.STYLES)
GENERATORS.update(_ros2.GENERATORS)
from . import retro_os3 as _ros3  # noqa: E402  windows without end
STYLES.update(_ros3.STYLES)
GENERATORS.update(_ros3.GENERATORS)
from . import retro_os4 as _ros4  # noqa: E402  what a hung computer paints
STYLES.update(_ros4.STYLES)
GENERATORS.update(_ros4.GENERATORS)
from . import retro_os5 as _ros5  # noqa: E402  windows and dithered 3D things
STYLES.update(_ros5.STYLES)
GENERATORS.update(_ros5.GENERATORS)
