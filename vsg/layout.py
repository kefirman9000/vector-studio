"""Where to put items in doodle-style designs (food, school, eco, finance, lab...).

points() returns the item centers and a tilt factor (how much items may rotate: 1 = freely, 0 = upright),
so the same items can be tossed, lined up in a grid, set in offset rows, kept to a border or corners,
run along a diagonal band, or set as a wreath around a clear center."""
import math

from .params import get, blocked, spacing, count

MODES = ["scatter", "grid", "rows", "border", "corners", "diagonal", "wreath"]


def pick_mode(rng):
    m = get().layout
    if m in MODES:
        return m
    return rng.choices(MODES, weights=[5, 2, 2, 2, 1, 1, 1])[0]


def _scatter(rng, W, H, cell, cap, keep=lambda x, y: True):
    pts, tries = [], 0
    limit = count(cap, 4, 3000)
    while tries < 9000 and len(pts) < limit:
        tries += 1
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if not keep(x, y) or blocked(x, y, W, H, cell * 0.5):
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < spacing(cell) ** 2 for a, b in pts):
            continue
        pts.append((x, y))
    return pts


def points(rng, W, H, cell, cap=400, mode=None):
    """-> (points, tilt, mode)."""
    mode = mode or pick_mode(rng)
    M = min(W, H)
    if mode in ("grid", "rows"):
        step = spacing(cell) * 1.08
        nx, ny = max(1, round(W / step)), max(1, round(H / step))
        dx, dy = W / nx, H / ny
        pts = []
        for j in range(ny + (1 if mode == "rows" else 0)):
            off = dx / 2 if (mode == "rows" and j % 2) else 0
            for i in range(nx + (1 if off else 0)):
                x, y = (i + 0.5) * dx - off, (j + 0.5) * dy
                if not blocked(x, y, W, H, cell * 0.5):
                    pts.append((x, y))
        return pts, (0.0 if mode == "grid" else 0.25), mode
    if mode == "border":
        band = M * 0.24
        keep = lambda x, y: min(x, y, W - x, H - y) < band
        return _scatter(rng, W, H, cell * 0.9, cap, keep), 1.0, mode
    if mode == "corners":
        flip = rng.random() < 0.5
        cs = [(0, 0), (W, H)] if not flip else [(W, 0), (0, H)]
        R = M * 0.55
        keep = lambda x, y: any(math.hypot(x - cx, y - cy) < R for cx, cy in cs)
        return _scatter(rng, W, H, cell * 0.9, cap, keep), 1.0, mode
    if mode == "diagonal":
        anti = rng.random() < 0.5
        keep = lambda x, y: abs((x / W) - ((1 - y / H) if anti else (y / H))) < 0.22
        return _scatter(rng, W, H, cell * 0.9, cap, keep), 1.0, mode
    if mode == "wreath":
        cx, cy = W / 2, H / 2
        pts = []
        for ring, r in enumerate((M * 0.34, M * 0.34 + cell * 0.95)):
            n = max(6, int(math.tau * r / (cell * 1.05)))
            a0 = rng.uniform(0, math.tau) + ring * math.pi / n
            for k in range(n):
                a = a0 + k * math.tau / n
                x, y = cx + math.cos(a) * r * (W / M) ** 0.35, cy + math.sin(a) * r
                if 0 <= x <= W and 0 <= y <= H and not blocked(x, y, W, H, cell * 0.4):
                    pts.append((x, y))
        return pts, 0.6, mode
    return _scatter(rng, W, H, cell, cap), 1.0, "scatter"
