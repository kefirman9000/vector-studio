"""Flowing line waves: dozens of thin lines blended between two smooth curves, the way blend tools make them.
Looks: a single blend, a twisting ribbon, crossing ribbons, a vertical or diagonal sweep, distorted rings, a wire
mesh surface and dotted lines. Colours run through two or three palette colours."""
import math

from .core import Doc, Shape, circle, smooth_open, smooth_closed, mix, luminance, contrast, shade
from .tech import _dark_bg, _bright


def _curve(rng, amp, n_terms=3):
    """A smooth function of u in 0..1 made of a few sine terms."""
    terms = [(rng.uniform(0.3, 1.6) * (k + 1) ** 0.6, rng.uniform(0, 6.28), amp * rng.uniform(0.4, 1.0) / (k + 1)) for k in range(n_terms)]
    return lambda u: sum(a * math.sin(math.tau * f * u + p) for f, p, a in terms)


def _grad(cols, t):
    if len(cols) == 2:
        return mix(cols[0], cols[1], t)
    if t < 0.5:
        return mix(cols[0], cols[1], t * 2)
    return mix(cols[1], cols[2], (t - 0.5) * 2)


def _ribbon(rng, W, H, cy, spread, amp, n, cols, lw, out, twist=False, pinch=True, dots=False, rot=0.0, mesh=False):
    A = _curve(rng, amp)
    B = _curve(rng, amp)
    s0, s1 = rng.uniform(0.2, 1.0), rng.uniform(0.2, 1.0)
    wfun = (lambda u: 0.3 + 0.7 * abs(math.sin(math.pi * (u * rng_k + ph))))
    rng_k, ph = rng.uniform(0.6, 1.4), rng.uniform(0, 1)
    tw = _curve(rng, math.pi * 1.2, 2)
    L = max(W, H) * 1.5
    ca, sa = math.cos(rot), math.sin(rot)
    cx0, cy0 = W / 2, cy
    rows = []
    for i in range(n):
        t = i / (n - 1)
        pts = []
        npt = 200 if dots else 61
        for k in range(npt):
            u = k / (npt - 1)
            x = -L / 2 + L * u
            a, b = A(u) - spread * s0, B(u) + spread * s1
            if twist:
                mid = (a + b) / 2
                y = mid + (b - a) / 2 * math.cos(tw(u) + math.pi * t)
            else:
                y = a + (b - a) * t
                if pinch:
                    mid = (a + b) / 2
                    y = mid + (y - mid) * wfun(u)
            X, Y = cx0 + x * ca - y * sa, cy0 + x * sa + y * ca
            pts.append((X, Y))
        rows.append(pts)
        col = _grad(cols, t)
        if dots:
            for k in range(npt):
                out.append(Shape(circle(*pts[k], lw * 1.5), fill=col))
        else:
            out.append(Shape(smooth_open(pts), stroke=col, width=lw, cap="butt"))
    if mesh:                                     # cross lines join the rows into a wire surface
        for k in range(0, 61, 2):
            out.append(Shape(smooth_open([r[k] for r in rows]), stroke=_grad(cols, k / 60), width=lw * 0.6, cap="butt"))


def line_waves(rng, W, H, pal):
    dark = rng.random() < 0.5
    bg = _dark_bg(pal) if dark else (pal.bg if luminance(pal.bg) > 0.75 else mix(pal.bg, "#FFFFFF", 0.85))
    cs = sorted(pal.colors, key=lambda c: -contrast(c, bg))
    cols = cs[:3] if len(cs) >= 3 and rng.random() < 0.6 else _bright(pal, bg, 2)
    if not dark and rng.random() < 0.3:
        cols = [shade(cols[0], -0.4), cols[-1]]
    doc = Doc(W, H, bg)
    s = min(W, H)
    look = rng.choice(["blend", "blend", "twist", "cross", "vertical", "diagonal", "rings", "mesh", "dots"])
    lw = s * rng.uniform(0.0011, 0.0022)
    out = []
    n = rng.randint(45, 90)
    if look == "blend":
        _ribbon(rng, W, H, H * rng.uniform(0.4, 0.6), H * rng.uniform(0.12, 0.25), H * rng.uniform(0.1, 0.2), n, cols, lw, out)
    elif look == "twist":
        _ribbon(rng, W, H, H * rng.uniform(0.42, 0.58), H * rng.uniform(0.1, 0.18), H * rng.uniform(0.08, 0.16), n, cols, lw, out, twist=True)
    elif look == "cross":
        k = rng.choice([2, 3])
        sets = [cols, cols[::-1]] + [[cols[0], cols[-1]]]
        for j in range(k):
            _ribbon(rng, W, H, H * (0.3 + 0.4 * j / max(1, k - 1)) + rng.uniform(-0.05, 0.05) * H, H * rng.uniform(0.08, 0.16),
                    H * rng.uniform(0.12, 0.22), int(n * 0.7), sets[j % len(sets)], lw, out, twist=rng.random() < 0.5)
    elif look == "vertical":
        _ribbon(rng, W, H, H / 2, W * rng.uniform(0.1, 0.2), W * rng.uniform(0.08, 0.15), n, cols, lw, out, rot=math.pi / 2 + rng.uniform(-0.25, 0.25))
    elif look == "diagonal":
        _ribbon(rng, W, H, H / 2 + rng.uniform(-0.15, 0.15) * H, s * rng.uniform(0.12, 0.22), s * rng.uniform(0.1, 0.18), n, cols, lw, out,
                twist=rng.random() < 0.4, rot=rng.choice([-1, 1]) * rng.uniform(0.35, 0.7))
    elif look == "mesh":
        _ribbon(rng, W, H, H * rng.uniform(0.42, 0.58), H * rng.uniform(0.12, 0.22), H * rng.uniform(0.1, 0.18), int(n * 0.55), cols, lw, out,
                twist=rng.random() < 0.5, mesh=True)
    elif look == "dots":
        _ribbon(rng, W, H, H * rng.uniform(0.42, 0.58), H * rng.uniform(0.12, 0.22), H * rng.uniform(0.1, 0.18), int(n * 0.3), cols, lw * 1.4, out,
                twist=rng.random() < 0.5, dots=True)
    else:   # rings: blended between two distorted closed curves
        cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.35, 0.65)
        R0, R1 = s * rng.uniform(0.08, 0.18), s * rng.uniform(0.55, 0.85)
        def ring_fn(amp):
            ts = [(rng.randint(2, 5), rng.uniform(0, 6.28), amp * rng.uniform(0.4, 1.0)) for _ in range(3)]
            return lambda u: sum(a * math.sin(f * math.tau * u + p) for f, p, a in ts) / 2
        fa, fb = ring_fn(0.15), ring_fn(0.25)
        for i in range(n):
            t = i / (n - 1)
            pts = []
            for k in range(72):
                a = 2 * math.pi * k / 72
                u = k / 72
                r = (R0 * (1 + fa(u)) * (1 - t) + R1 * (1 + fb(u)) * t)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            out.append(Shape(smooth_closed(pts), stroke=_grad(cols, t), width=lw, cap="butt"))
    for sh in out:
        doc.add("Lines", sh)
    nm = {"blend": "Flowing Blend Lines", "twist": "Twisted Ribbon Lines", "cross": "Crossing Wave Ribbons", "vertical": "Vertical Flowing Lines",
          "diagonal": "Diagonal Flowing Lines", "rings": "Distorted Ring Lines", "mesh": "Wireframe Wave Surface", "dots": "Dotted Wave Lines"}[look]
    from .tech import _info
    return doc, _info("line_waves", f"Abstract {nm} Background", ["wave lines", "blend lines", "flowing lines", "line art", "abstract waves"],
                      ["technology", "modern", "elegant", "motion", "energy", "minimal", "presentation", "business"], cols[:2], bg)


STYLES = {"line_waves": "Flowing blend line waves"}
GENERATORS = {"line_waves": line_waves}
