"""Medical and science artwork: DNA helix, molecules, cells, heartbeat lines and lab doodles.
Flat colors only, no text."""
import math

from . import anim as _A

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, smooth_open, smooth_closed, regular_polygon, \
    blob, shade, mix, luminance, contrast
from .params import S, cells, count, spacing, var, blocked, get
from .tech import _bright, _dark_bg

STYLES = {
    "dna": "DNA double helix",
    "molecules": "Molecule structures",
    "cells": "Cells under a microscope",
    "heartbeat": "Heartbeat line",
    "lab": "Science lab doodles",
}


def _info(style, subject, motifs, tags, colors, bg, medical=True):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["science", "medicine" if medical else "research", "healthcare"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 16,
            "ss_categories": ["Healthcare/Medical", "Science"]}


def _colors(rng, pal, dark_p):
    bg = _dark_bg(pal) if rng.random() < dark_p else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    return bg, c1, c2


def _focus_band(W, H):
    cs = get().copy_space
    return {"left": (0.48, 1), "right": (0, 0.52), "center": (0.55, 1)}.get(cs, (0, 1))


def dna(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.7)
    doc = Doc(W, H, bg)
    diag = rng.random() < 0.6
    a0, a1 = _focus_band(W, H)
    L = math.hypot(W, H) * 1.1 if diag else W * (a1 - a0) * 1.05
    ang = math.atan2(-H, W) * rng.uniform(0.5, 0.9) if diag else 0
    cx, cy = (W * (a0 + a1) / 2, H / 2)
    amp = S(min(W, H) * rng.uniform(0.12, 0.17))
    turns = L / (amp * rng.uniform(4.5, 6.5))
    n = 240
    lw = amp * 0.09
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca)
    s1, s2, zs = [], [], []
    for k in range(n + 1):
        u = -L / 2 + L * k / n
        ph = turns * math.tau * k / n
        s1.append((P(u, amp * math.sin(ph)), math.cos(ph)))
        s2.append((P(u, amp * math.sin(ph + math.pi)), -math.cos(ph)))
    dark = luminance(bg) < 0.35
    if dark:                                      # a soft glow along the helix
        for g in range(48, 0, -1):                                    # in steps too small to see
            doc.add("Glow", Shape(Path().M(*P(-L / 2, 0)).L(*P(L / 2, 0)), stroke=mix(bg, c1, 0.13 * (1 - g / 49)), width=amp * (1.2 + g / 48 * 3.0)))
    bases = rng.choice([("#FF5C8A", "#FFC145", "#3DDC97", "#4CC9F0"), ("#F94144", "#F9C74F", "#90BE6D", "#577590"),
                        ("#EF476F", "#FFD166", "#06D6A0", "#118AB2"), (c1, mix(c1, "#FFFFFF", 0.45), c2, mix(c2, "#FFFFFF", 0.45))])
    rungs = int(turns * 10)
    for k in range(rungs):                        # base pairs: A with T, C with G, each half in its own colour
        t = k / rungs
        i = int(t * n)
        (p1, z1), (p2, z2) = s1[i], s2[i]
        mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        pair = rng.choice([(0, 1), (1, 0), (2, 3), (3, 2)])
        far = (z1 + z2) / 2 < 0
        ca_, cb_ = bases[pair[0]], bases[pair[1]]
        if far:
            ca_, cb_ = mix(ca_, bg, 0.35), mix(cb_, bg, 0.35)
        doc.add("Rungs", Shape(polygon([p1, mid], closed=False), stroke=ca_, width=lw * 0.95, cap="round"))
        doc.add("Rungs", Shape(polygon([mid, p2], closed=False), stroke=cb_, width=lw * 0.95, cap="round"))

    def strand(pts, col, front):
        seg = []
        for (p, z) in pts:
            if (z >= 0) == front:
                seg.append(p)
            elif len(seg) > 1:
                doc.add("Strands" if front else "Back", Shape(smooth_open(seg), stroke=col if front else mix(col, bg, 0.5),
                                                             width=lw * (1.4 if front else 1.0), cap="round"))
                seg = []
            else:
                seg = []
        if len(seg) > 1:
            doc.add("Strands" if front else "Back", Shape(smooth_open(seg), stroke=col if front else mix(col, bg, 0.5),
                                                         width=lw * (1.4 if front else 1.0), cap="round"))
    strand(s1, c1, False)
    strand(s2, c2, False)
    strand(s1, c1, True)
    strand(s2, c2, True)
    for (p, z) in s1[::8] + s2[::8]:
        if z > 0.3:
            doc.add("Beads", Shape(circle(p[0], p[1], lw * 1.6), fill=mix(c1, "#FFFFFF", 0.4)))
    if rng.random() < 0.6:   # floating particles
        for _ in range(count(60, 0, 800)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if not blocked(x, y, W, H):
                doc.add("Particles", Shape(circle(x, y, lw * rng.uniform(0.3, 1.1)), fill=mix(c1, bg, rng.uniform(0.3, 0.8))))
    return doc, _info("dna", "DNA Double Helix", ["dna", "double helix", "genetics", "genome", "chromosome"],
                      ["biology", "biotechnology", "genetic engineering", "research", "laboratory", "molecular"], [c1, c2], bg)


def _molecule(doc, rng, x, y, s, cols, bond, lw):
    """Ball-and-stick molecule: a small random tree of atoms."""
    atoms = [(x, y, s)]
    bonds = []
    for _ in range(rng.randint(4, 9)):
        for _try in range(30):                   # atoms never pile on top of each other
            px, py, pr = atoms[rng.randrange(len(atoms))]
            a = rng.uniform(0, math.tau)
            d = s * rng.uniform(2.2, 2.9)
            r = s * rng.uniform(0.55, 1.0)
            nx, ny = px + d * math.cos(a), py + d * math.sin(a)
            if all(math.hypot(nx - qx, ny - qy) > (r + qr) * 1.35 for qx, qy, qr in atoms):
                atoms.append((nx, ny, r))
                bonds.append(((px, py), (nx, ny)))
                break
    for a, b in bonds:
        if rng.random() < 0.3:                   # a double bond: two thin lines side by side
            dx, dy = b[0] - a[0], b[1] - a[1]
            L_ = math.hypot(dx, dy) or 1
            ox, oy = -dy / L_ * lw * 1.4, dx / L_ * lw * 1.4
            for sg in (-1, 1):
                doc.add("Bonds", Shape(polygon([(a[0] + ox * sg, a[1] + oy * sg), (b[0] + ox * sg, b[1] + oy * sg)], closed=False),
                                       stroke=bond, width=lw * 0.7, cap="round"))
        else:
            doc.add("Bonds", Shape(polygon([a, b], closed=False), stroke=bond, width=lw, cap="round"))
    for (ax, ay, r) in atoms:                    # flat two-tone spheres: a darker crescent on the shadow side
        col = rng.choice(cols)
        doc.add("Atoms", Shape(circle(ax, ay, r), fill=shade(col, -0.22)))
        doc.add("Atoms", Shape(circle(ax - r * 0.1, ay - r * 0.1, r * 0.88), fill=col))


def _hexring(doc, x, y, s, col, lw, rot):
    doc.add("Rings", Shape(regular_polygon(x, y, s, 6, rot=rot), stroke=col, width=lw))
    for k in range(6):
        a = rot + k * math.pi / 3
        vx, vy = x + s * math.cos(a), y + s * math.sin(a)
        doc.add("Rings", Shape(circle(vx, vy, lw * 1.6), fill=col))


def molecules(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.55)
    doc = Doc(W, H, bg)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.5] or [c1, c2]
    lw = min(W, H) * 0.0035
    mode = rng.choice(["balls", "hex", "mix"])
    s = S(min(W, H) * rng.uniform(0.022, 0.035))
    placed = []
    if mode != "hex":                            # one big hero molecule, the rest smaller round it
        hx, hy = W * rng.choice([0.5, 0.64, 0.36]), H * 0.5
        for _k in range(3):
            doc.add("Glow", Shape(circle(hx, hy, min(W, H) * (0.42 - _k * 0.09)), fill=mix(bg, c1, 0.05 + _k * 0.03)))
        _molecule(doc, rng, hx, hy, min(W, H) * 0.08, cols, mix(c1, bg, 0.3), lw * 3.5)
        placed.append((hx, hy))
    for _ in range(count(rng.randint(6, 12), 1, 120) * 20):
        if len(placed) >= count(rng.randint(6, 12), 1, 120):
            break
        x, y = rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.95) * H
        if blocked(x, y, W, H, s * 6) or any(math.hypot(x - a, y - b) < spacing(s * 9) * (2.6 if i_ == 0 and mode != "hex" else 1)
                                              for i_, (a, b) in enumerate(placed)):
            continue
        placed.append((x, y))
        if mode == "balls" or (mode == "mix" and rng.random() < 0.5):
            _molecule(doc, rng, x, y, s * rng.uniform(0.8, 1.3), cols, mix(c1, bg, 0.4), lw)
        else:   # benzene-like chain of hexagon rings
            rot = rng.choice([0, math.pi / 6])
            hs = s * 2.2
            px, py = x, y
            for k in range(rng.randint(2, 5)):
                _hexring(doc, px, py, hs, rng.choice(cols), lw, rot)
                a = rot + rng.choice([0, 1, 2]) * math.pi / 3 + math.pi / 6
                px, py = px + hs * math.sqrt(3) * math.cos(a), py + hs * math.sqrt(3) * math.sin(a)
    return doc, _info("molecules", "Molecular Structure", ["molecules", "atoms", "chemical structure", "molecular model", "chemistry"],
                      ["research", "pharmaceutical", "biochemistry", "formula", "laboratory", "education"], [c1, c2], bg, False)


def cells_bg(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.45)
    doc = Doc(W, H, bg)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.3] or [c1, c2]
    placed = []
    base = S(min(W, H) * rng.uniform(0.05, 0.09))
    for _ in range(4000):
        r = base * rng.uniform(0.5, 1.4)
        x, y = rng.uniform(-0.05, 1.05) * W, rng.uniform(-0.05, 1.05) * H
        if blocked(x, y, W, H, r) or any(math.hypot(x - a, y - b) < spacing(r + c) * 1.05 for a, b, c in placed):
            continue
        placed.append((x, y, r))
        if len(placed) > count(70, 4, 600):
            break
    for (x, y, r) in placed:
        col = rng.choice(cols)
        body = blob(rng, x, y, r, n=9, wobble=var(0.12))
        doc.add("Cells", Shape(body, fill=mix(col, bg, 0.55)))
        doc.add("Cells", Shape(body, stroke=col, width=r * 0.06))
        nx, ny = x + r * rng.uniform(-0.25, 0.25), y + r * rng.uniform(-0.25, 0.25)
        doc.add("Nuclei", Shape(circle(nx, ny, r * rng.uniform(0.28, 0.38)), fill=shade(col, -0.15)))
        doc.add("Nuclei", Shape(circle(nx - r * 0.07, ny - r * 0.07, r * 0.09), fill=mix(col, "#FFFFFF", 0.5)))
        for _ in range(rng.randint(2, 6)):
            a, d = rng.uniform(0, math.tau), r * rng.uniform(0.5, 0.75)
            doc.add("Organelles", Shape(ellipse(x + d * math.cos(a), y + d * math.sin(a), r * 0.1, r * 0.06, a), fill=col))
    return doc, _info("cells", "Biological Cells Under Microscope", ["cells", "microscope", "biology", "bacteria", "cell nucleus"],
                      ["microbiology", "stem cells", "medical research", "organism", "anatomy", "virology"], [c1, c2], bg)


def _heart(cx, cy, s):
    pts = []
    for k in range(48):
        t = math.tau * k / 48
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 17, cy - y * s / 17))
    return smooth_closed(pts)


def _clip_x(pts, xa, xb):
    """The part of a left-to-right polyline between x = xa and x = xb."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x1 < xa or x0 > xb or x1 == x0 and not (xa <= x0 <= xb):
            continue
        def at(x):
            return (x, y0 + (y1 - y0) * ((x - x0) / (x1 - x0) if x1 != x0 else 0))
        p0 = (x0, y0) if x0 >= xa else at(xa)
        p1 = (x1, y1) if x1 <= xb else at(xb)
        if not out or out[-1] != p0:
            out.append(p0)
        out.append(p1)
    return out


def _y_at(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return None


def heartbeat(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.5)
    doc = Doc(W, H, bg)
    lw = min(W, H) * rng.uniform(0.006, 0.01)
    cs = get().copy_space
    y0 = {"top": 0.68, "bottom": 0.32}.get(cs, rng.uniform(0.45, 0.6)) * H
    if rng.random() < 0.5:   # monitor grid
        g = cells(28, 8, 90)
        step = W / g
        for i in range(g + 1):
            doc.add("Grid", Shape(polygon([(i * step, 0), (i * step, H)], closed=False), stroke=mix(c1, bg, 0.88), width=lw * 0.15, cap="butt"))
        for j in range(int(H / step) + 1):
            doc.add("Grid", Shape(polygon([(0, j * step), (W, j * step)], closed=False), stroke=mix(c1, bg, 0.88), width=lw * 0.15, cap="butt"))
    beat = S(W * rng.uniform(0.2, 0.3))
    amp = H * rng.uniform(0.18, 0.26)
    heart_at = rng.random() < 0.55
    pts = [(-W * 0.02, y0)]
    x = 0
    hx = None
    while x < W * 1.02:
        if heart_at and hx is None and x > W * 0.4:
            hx = x + beat * 0.3
            pts += [(x + beat * 0.05, y0), (hx - amp * 0.75, y0)]
            x = hx + amp * 0.75
            pts.append((x, y0))
            continue
        pts += [(x + beat * 0.30, y0), (x + beat * 0.34, y0 - amp * 0.12), (x + beat * 0.38, y0),
                (x + beat * 0.44, y0), (x + beat * 0.47, y0 + amp * 0.18), (x + beat * 0.52, y0 - amp),
                (x + beat * 0.57, y0 + amp * 0.45), (x + beat * 0.61, y0), (x + beat * 0.72, y0),
                (x + beat * 0.78, y0 - amp * 0.2), (x + beat * 0.86, y0), (x + beat, y0)]
        x += beat
    if _A.t() is not None:                               # videos: a monitor trace, a bright head sweeping left to right
        trail = W * 0.4
        head = -W * 0.05 + _A.t() * (W * 1.1 + trail)
        doc.add("Pulse", Shape(polygon(pts, closed=False), stroke=mix(bg, c1, 0.22), width=lw, cap="round", join="round"))
        for q in range(12):
            xa, xb = head - trail * (q + 1) / 12, head - trail * q / 12
            seg = _clip_x(pts, xa, xb)
            if len(seg) > 1:
                doc.add("Pulse", Shape(polygon(seg, closed=False), stroke=mix(bg, c1, 0.25 + 0.75 * (1 - q / 12) ** 1.3),
                                       width=lw * (1.15 - 0.15 * q / 12), cap="round", join="round"))
        hy = _y_at(pts, head)
        if hy is not None:
            doc.add("Pulse", Shape(circle(head, hy, lw * 1.6), fill=mix(c1, "#FFFFFF", 0.6)))
    else:
        doc.add("Pulse", Shape(polygon(pts, closed=False), stroke=c1, width=lw, cap="round", join="round"))
    if hx is not None:
        doc.add("Heart", Shape(_heart(hx, y0 - amp * 0.05, amp * 0.72), stroke=c1, width=lw, join="round"))
        if rng.random() < 0.5:
            doc.add("Heart", Shape(_heart(hx, y0 - amp * 0.05, amp * 0.5), fill=c2))
    if rng.random() < 0.5:
        s = min(W, H) * 0.05
        cx, cy = W * rng.choice([0.12, 0.88]), H * rng.choice([0.18, 0.82])
        if not blocked(cx, cy, W, H):
            doc.add("Cross", Shape(rounded_rect(cx - s * 0.32, cy - s, s * 0.64, s * 2, s * 0.12), fill=c2))
            doc.add("Cross", Shape(rounded_rect(cx - s, cy - s * 0.32, s * 2, s * 0.64, s * 0.12), fill=c2))
    return doc, _info("heartbeat", "Heartbeat Pulse Line", ["heartbeat", "pulse", "ekg", "cardiogram", "heart rate"],
                      ["cardiology", "health", "medical", "hospital", "fitness", "life", "rhythm"], [c1, c2], bg)


def _flask(doc, x, y, s, glass, liquid, lw):
    neck = s * 0.22
    pts = [(x - neck, y - s), (x - neck, y - s * 0.35), (x - s * 0.6, y + s * 0.7), (x + s * 0.6, y + s * 0.7),
           (x + neck, y - s * 0.35), (x + neck, y - s)]
    doc.add("Glass", Shape(polygon([(x - s * 0.42, y + s * 0.25), (x - s * 0.6, y + s * 0.7), (x + s * 0.6, y + s * 0.7),
                                    (x + s * 0.42, y + s * 0.25)]), fill=liquid))
    doc.add("Glass", Shape(polygon(pts), stroke=glass, width=lw, join="round"))
    doc.add("Glass", Shape(polygon([(x - neck * 1.5, y - s), (x + neck * 1.5, y - s)], closed=False), stroke=glass, width=lw))


def _tube(doc, x, y, s, glass, liquid, lw):
    w = s * 0.32
    doc.add("Glass", Shape(rounded_rect(x - w / 2, y - s * 0.1, w, s * 0.9, w / 2), fill=liquid))
    doc.add("Glass", Shape(rounded_rect(x - w / 2, y - s, w, s * 1.8, w / 2), stroke=glass, width=lw))


def _microscope(doc, x, y, s, glass, liquid, lw):
    doc.add("Glass", Shape(rounded_rect(x - s * 0.6, y + s * 0.65, s * 1.2, s * 0.18, s * 0.06), fill=glass))
    doc.add("Glass", Shape(smooth_open([(x - s * 0.1, y + s * 0.65), (x + s * 0.45, y + s * 0.2), (x + s * 0.2, y - s * 0.5)]),
                           stroke=glass, width=lw * 2, cap="round"))
    doc.add("Glass", Shape(rounded_rect(x - s * 0.35, y - s * 0.95, s * 0.28, s * 0.95, s * 0.08), fill=liquid, stroke=glass, width=lw))
    doc.add("Glass", Shape(rect(x - s * 0.45, y + s * 0.15, s * 0.6, s * 0.08), fill=glass))


def _pill(doc, x, y, s, glass, liquid, lw, a):
    ca, sa = math.cos(a), math.sin(a)
    half = rounded_rect(-s * 0.6, -s * 0.22, s * 0.6, s * 0.44, 0).map(lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca))
    doc.add("Glass", Shape(rounded_rect(-s * 0.6, -s * 0.22, s * 1.2, s * 0.44, s * 0.22).map(
        lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca)), fill=liquid, stroke=glass, width=lw))
    doc.add("Glass", Shape(half, fill=glass))


def lab(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.3)
    doc = Doc(W, H, bg)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.4] or [c2]
    cell = S(min(W, H) * rng.uniform(0.1, 0.14))
    lw = cell * 0.035
    from .layout import points
    pts, tilt, _ = points(rng, W, H, cell * 1.05, 300)
    draw = [_flask, _tube, _microscope, _pill]
    for (x, y) in pts:
        f = rng.choice(draw + [None])
        s = cell * rng.uniform(0.32, 0.42)
        if f is _pill:
            f(doc, x, y, s, c1, rng.choice(cols), lw, rng.uniform(0, math.pi) * tilt + 0.7 * (1 - tilt))
        elif f:
            f(doc, x, y, s, c1, rng.choice(cols), lw)
        else:   # atom
            doc.add("Glass", Shape(circle(x, y, s * 0.16), fill=rng.choice(cols)))
            for k in range(3):
                doc.add("Glass", Shape(ellipse(x, y, s * 0.75, s * 0.26, k * math.pi / 3), stroke=c1, width=lw))
    return doc, _info("lab", "Science Laboratory Doodles", ["laboratory", "flask", "test tube", "microscope", "chemistry"],
                      ["education", "school", "experiment", "pharmacy", "research", "biology"], [c1, c2], bg, False)


GENERATORS = {"dna": dna, "molecules": molecules, "cells": cells_bg, "heartbeat": heartbeat, "lab": lab}

from . import science2 as _s2      # noqa: E402  periodic table, atom, solar system, formulas
STYLES.update(_s2.STYLES)
GENERATORS.update(_s2.GENERATORS)
