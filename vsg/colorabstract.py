"""Colourful abstracts:
  contour_blobs   - organic shapes built from nested contour rings, each ring a step along a vivid ramp (topographic heat map)
  ribbon_flow     - thick flowing ribbons, each a stepped gradient along its length, crossing over each other
  shard_glass     - the page shattered into irregular cells (Voronoi), each cell its own stepped gradient"""
import math

from .core import Doc, Shape, polygon
from .refs7 import _info
from .retro3d import seal
from .overprint import _union, _polys, _clip, _to_path, SC
from .spectrum import _ramp

PALETTES = {
    "sunset": ["#2B0F54", "#AB1F65", "#FF4F5A", "#FF9E3D", "#FFE66D"],
    "lagoon": ["#05204A", "#0B6E99", "#1FC8C8", "#9BF0D9", "#F6FFF2"],
    "candy": ["#5B2BFF", "#C13BFF", "#FF5AC8", "#FFB3E1", "#FFF1A8"],
    "citrus": ["#1E4D2B", "#3FA34D", "#C6E85A", "#FFD23F", "#FF7B1C"],
    "heat": ["#0B0B3B", "#3A1CA8", "#D7263D", "#F46036", "#FFE74C"],
    "aurora": ["#101D42", "#2E5CFF", "#18D6C4", "#B8F25C", "#FF6AD5"],
    "pop": ["#FF2E63", "#FF9A00", "#FFE600", "#00C2A8", "#3D5AFE", "#9B5DE5"],
}


def _pal(rng):
    name = rng.choice(list(PALETTES))
    p = PALETTES[name]
    return name, (p if rng.random() < 0.5 else p[::-1])


def _blob(rng, cx, cy, r, k=7):
    """A smooth closed blob: a circle wobbled by a few random sine harmonics."""
    hs = [(rng.randint(2, 5), rng.uniform(0.05, 0.18), rng.uniform(0, 2 * math.pi)) for _ in range(k // 2)]
    pts = []
    for q in range(180):
        a = 2 * math.pi * q / 180
        rr = r * (1 + sum(amp * math.sin(f * a + ph) for f, amp, ph in hs))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _offset(polys, d):
    import pyclipper as pc
    co = pc.PyclipperOffset(arc_tolerance=max(1.0, abs(d) * 0.01))
    co.AddPaths(polys, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    return co.Execute(d)


# ---------------------------------------------------------------- contour blobs
def contour_blobs(rng, W, H, pal=None):
    name, p = _pal(rng)
    m = min(W, H)
    full = rng.random() < 0.45                               # blobs filling the page, or a few on a plain ground
    bg = p[0] if full else rng.choice(["#FBF6EC", "#FFFFFF", "#111118"])
    doc = Doc(W, H, bg)
    doc.layer("Contours")
    n = rng.choice([2, 3, 4]) if not full else rng.choice([5, 7, 9])
    blobs = []
    for _ in range(n):
        r = m * (rng.uniform(0.18, 0.32) if not full else rng.uniform(0.2, 0.4))
        e = r * 0.6 if full else r * 1.1
        cx, cy = rng.uniform(e, max(e + 1, W - e)), rng.uniform(e, max(e + 1, H - e))
        blobs.append(_blob(rng, cx, cy, r))
    shape = _union(_polys(blobs))
    steps = rng.choice([8, 10, 12, 14])
    ramp = _ramp(p, steps)
    step = m * rng.uniform(0.018, 0.03)
    if full:                                                 # contours grow outward over the whole page too
        grow = []
        for k in range(1, 14):
            grow.append(_offset(shape, k * step * SC))
        page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
        import pyclipper as pc
        for k in range(len(grow) - 1, -1, -1):
            R = _clip(grow[k], page, pc.CT_INTERSECTION)
            if R:
                doc.add("Contours", Shape(evenodd=True, path=_to_path(R), fill=ramp[0] if k % 2 else _ramp(p, 3)[0]))
    k = 0
    cur = shape
    while cur and k < 60:                                    # each ring inward is the next step of the ramp (cycling)
        doc.add("Contours", Shape(evenodd=True, path=_to_path(cur), fill=ramp[k % (2 * steps - 2) if k % (2 * steps - 2) < steps
                                                                                 else 2 * steps - 2 - k % (2 * steps - 2)]))
        cur = _offset(cur, -step * SC)
        k += 1
    seal(doc, W, H)
    title = (f"Colorful Contour Blobs, Organic Shapes in Nested {name.title()} Rings Like a Topographic Heat Map, "
             f"Groovy Abstract Background")
    return doc, _info("contour_blobs", "Colorful Contour Blobs", title, ["Colorful Contour Blobs", "Topographic Color Rings", "Heat Map Blobs"],
                      "Organic shapes built from nested contour rings, each ring a step of a vivid ramp.",
                      ["contour", "topographic", "blobs", "organic", "rings", "heat map", "gradient", "colorful", "abstract",
                       "groovy", "psychedelic", "fluid", "background", "modern"], p[:3], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- flowing ribbons
def _bez(p0, p1, p2, p3, n=120):
    out = []
    for q in range(n + 1):
        t = q / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def ribbon_flow(rng, W, H, pal=None):
    name, p = _pal(rng)
    bg = rng.choice(["#FBF6EC", "#FFFFFF", "#0E0E16", "#F2ECFF"])
    doc = Doc(W, H, bg)
    doc.layer("Ribbons")
    m = min(W, H)
    nr = rng.choice([3, 4, 5, 6])
    steps = 240
    for i in range(nr):
        side = rng.choice(["lr", "tb"])
        if side == "lr":
            p0, p3 = (-W * 0.1, rng.uniform(0, H)), (W * 1.1, rng.uniform(0, H))
        else:
            p0, p3 = (rng.uniform(0, W), -H * 0.1), (rng.uniform(0, W), H * 1.1)
        p1 = (rng.uniform(-0.2, 1.2) * W, rng.uniform(-0.2, 1.2) * H)
        p2 = (rng.uniform(-0.2, 1.2) * W, rng.uniform(-0.2, 1.2) * H)
        line = _bez(p0, p1, p2, p3, 960)
        w0 = m * rng.uniform(0.07, 0.14)
        stops = rng.sample(p, min(len(p), rng.choice([3, 4])))
        ramp = _ramp(stops + stops[-2::-1] if rng.random() < 0.5 else stops, steps)
        twist = rng.random() < 0.5                           # the ribbon narrows where it turns over
        norms = []
        for k in range(len(line)):
            a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            norms.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
        per = len(line) // steps
        for s in range(steps):
            k0, k1 = s * per, min(len(line) - 1, (s + 1) * per + 1)
            side_a, side_b = [], []
            for k in range(k0, k1 + 1):
                t = k / (len(line) - 1)
                w = w0 * (abs(math.cos(t * math.pi * 2.2)) * 0.8 + 0.2 if twist else 1.0)
                side_a.append((line[k][0] + norms[k][0] * w / 2, line[k][1] + norms[k][1] * w / 2))
                side_b.append((line[k][0] - norms[k][0] * w / 2, line[k][1] - norms[k][1] * w / 2))
            doc.add("Ribbons", Shape(polygon(side_a + side_b[::-1]), fill=ramp[s]))
    seal(doc, W, H)
    title = (f"Flowing Gradient Ribbons, Twisting {name.title()} Color Bands Crossing over Each Other, "
             f"Vibrant Abstract Fluid Background")
    return doc, _info("ribbon_flow", "Flowing Gradient Ribbons", title, ["Flowing Gradient Ribbons", "Twisting Color Ribbons", "Gradient Band Flow"],
                      "Thick flowing ribbons, each a stepped gradient along its length, crossing over each other.",
                      ["ribbons", "flowing", "gradient", "twist", "bands", "colorful", "abstract", "fluid", "curves", "vibrant",
                       "modern", "background", "motion", "dynamic"], p[:3], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- shattered glass
def _half(poly, a, b):
    """Keep the part of poly nearer to point a than to point b."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    nx, ny = b[0] - a[0], b[1] - a[1]
    f = lambda p: (p[0] - mx) * nx + (p[1] - my) * ny      # noqa: E731  (< 0 on a's side)
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = f(p), f(q)
        if fp <= 0:
            out.append(p)
        if (fp < 0) != (fq < 0) and fp != fq:
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def shard_glass(rng, W, H, pal=None):
    name, p = _pal(rng)
    doc = Doc(W, H, "#111118")
    doc.layer("Shards")
    n = rng.choice([24, 36, 48, 64])
    focus = (W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7))
    seeds = []
    for _ in range(n):                                       # seeds crowd toward a point of impact
        r = (rng.random() ** 1.6) * math.hypot(W, H) * 0.7
        a = rng.uniform(0, 2 * math.pi)
        seeds.append((min(max(focus[0] + r * math.cos(a), 0), W), min(max(focus[1] + r * math.sin(a), 0), H)))
    steps = rng.choice([10, 14, 18]) * 6
    gap = min(W, H) * rng.choice([0, 0.003, 0.006])
    for i, s in enumerate(seeds):
        cell = [(0, 0), (W, 0), (W, H), (0, H)]
        for j, t in enumerate(seeds):
            if i != j:
                cell = _half(cell, s, t)
                if len(cell) < 3:
                    break
        if len(cell) < 3:
            continue
        P = _polys([cell])
        if gap:
            P = _offset(P, -gap * SC)
            if not P:
                continue
        xs = [q[0] for q in cell]
        ys = [q[1] for q in cell]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        ang = rng.uniform(0, math.pi)
        c, s_ = math.cos(ang), math.sin(ang)
        stops = rng.sample(p, 2) if rng.random() < 0.7 else rng.sample(p, 3)
        ramp = _ramp(stops, steps)
        D = math.hypot(x1 - x0, y1 - y0)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        import pyclipper as pc
        for k in range(steps):                               # stepped bands across the cell at its own angle
            a0, a1 = -D / 2 + D * k / steps, -D / 2 + D * (k + 1) / steps + D * 0.004
            band = [(mx + u * c - v * s_, my + u * s_ + v * c) for u, v in ((a0, -D), (a1, -D), (a1, D), (a0, D))]
            R = _clip(_polys([band]), P, pc.CT_INTERSECTION)
            if R:
                doc.add("Shards", Shape(evenodd=True, path=_to_path(R), fill=ramp[k]))
    seal(doc, W, H)
    title = (f"Shattered Gradient Glass, Irregular Shards Each a Stepped {name.title()} Gradient Radiating from a Point of Impact, "
             f"Vibrant Geometric Abstract Background")
    return doc, _info("shard_glass", "Shattered Gradient Glass", title, ["Shattered Gradient Glass", "Gradient Shard Mosaic", "Broken Glass Gradients"],
                      "The page shattered into irregular cells, each its own stepped gradient.",
                      ["shattered", "glass", "shards", "voronoi", "mosaic", "gradient", "colorful", "geometric", "abstract",
                       "crystal", "stained glass", "vibrant", "background", "modern"], p[:3], "#111118", element=False,
                      extra={"themed": True, "noun": ""})


STYLES = {"contour_blobs": "Colourful contour blobs", "ribbon_flow": "Flowing gradient ribbons", "shard_glass": "Shattered gradient glass"}
GENERATORS = {k: globals()[k] for k in STYLES}
