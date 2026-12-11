"""Cyber attack alerts in perspective: browser windows standing at angles in a dark space, each showing a warning sign
(triangle, stop octagon, broken padlock, bug or skull) with a faint mirror image on the glossy floor, columns of
binary and blurred code behind, and a glowing wireframe keyboard on the floor in front."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, polygon, circle, ellipse, smooth_open, shade, mix, luminance
from .finance7 import Cam, panel_quad, place, homography
from .tech import _dark_bg

ALERTS = ["#FF2D2D", "#FF3B30", "#FF453A", "#FFB300", "#FF2E88", "#FF6A00"]
KEYS = ["#22D3EE", "#38BDF8", "#00E5FF", "#A78BFA", "#34D399"]


def _sign(kind, w, h, col, bg):
    """Shapes for one window's contents in a w x h box: title bar with buttons, and a big warning sign."""
    from .core import Doc as _D
    d = _D(w, h, bg)
    add = lambda sh: d.add("W", sh)                     # noqa: E731
    lw = h * 0.012
    add(Shape(rect(0, 0, w, h), fill=mix(bg, "#000000", 0.2)))
    add(Shape(rect(0, 0, w, h), stroke=col, width=lw))
    add(Shape(Path().M(0, h * 0.09).L(w, h * 0.09), stroke=col, width=lw))
    for k in range(3):
        add(Shape(rect(w * (0.82 + k * 0.055), h * 0.025, w * 0.04, h * 0.04), stroke=col, width=lw * 0.7))
    cx, cy, r = w / 2, h * 0.52, min(w, h) * 0.3
    if kind == "triangle":
        tri = [(cx, cy - r), (cx + r * 1.1, cy + r * 0.78), (cx - r * 1.1, cy + r * 0.78)]
        add(Shape(polygon(tri), fill="#000000", stroke="#FFFFFF", width=r * 0.2, join="round"))
        add(Shape(polygon(tri), stroke=col, width=r * 0.13, join="round"))
        add(Shape(rounded_rect(cx - r * 0.07, cy - r * 0.45, r * 0.14, r * 0.7, r * 0.06), fill=col))
        add(Shape(circle(cx, cy + r * 0.48, r * 0.09), fill=col))
    elif kind == "octagon":
        pts = [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        add(Shape(polygon(pts), fill=col, stroke="#FFFFFF", width=r * 0.08))
        for a in (0.785, -0.785):
            add(Shape(Path().M(cx - r * 0.42 * math.cos(a), cy - r * 0.42 * math.sin(a)).L(cx + r * 0.42 * math.cos(a), cy + r * 0.42 * math.sin(a)),
                      stroke="#FFFFFF", width=r * 0.16, cap="round"))
    elif kind == "lock":
        add(Shape(rounded_rect(cx - r * 0.6, cy - r * 0.1, r * 1.2, r * 0.9, r * 0.12), fill=col))
        add(Shape(Path().M(cx - r * 0.38, cy - r * 0.1).L(cx - r * 0.38, cy - r * 0.45).L(cx - r * 0.2, cy - r * 0.68).L(cx + r * 0.2, cy - r * 0.68)
                  .L(cx + r * 0.38, cy - r * 0.45).L(cx + r * 0.45, cy - r * 0.35), stroke=col, width=r * 0.16, cap="round", join="round"))
        add(Shape(circle(cx, cy + r * 0.25, r * 0.12), fill="#000000"))
        add(Shape(rect(cx - r * 0.04, cy + r * 0.3, r * 0.08, r * 0.25), fill="#000000"))
    elif kind == "bug":
        add(Shape(ellipse(cx, cy + r * 0.1, r * 0.45, r * 0.6), fill=col))
        add(Shape(circle(cx, cy - r * 0.55, r * 0.25), fill=col))
        add(Shape(Path().M(cx, cy - r * 0.4).L(cx, cy + r * 0.7), stroke="#000000", width=r * 0.06))
        for k in (-1, 0, 1):
            for sx in (-1, 1):
                add(Shape(Path().M(cx + sx * r * 0.4, cy + k * r * 0.3).L(cx + sx * r * 0.8, cy + k * r * 0.35 - r * 0.1), stroke=col, width=r * 0.08, cap="round"))
        for sx in (-1, 1):
            add(Shape(Path().M(cx + sx * r * 0.1, cy - r * 0.75).L(cx + sx * r * 0.3, cy - r * 0.98), stroke=col, width=r * 0.06, cap="round"))
    else:   # skull
        add(Shape(circle(cx, cy - r * 0.12, r * 0.55), fill=col))
        add(Shape(rounded_rect(cx - r * 0.32, cy + r * 0.25, r * 0.64, r * 0.35, r * 0.08), fill=col))
        for sx in (-1, 1):
            add(Shape(ellipse(cx + sx * r * 0.22, cy - r * 0.1, r * 0.15, r * 0.18), fill="#000000"))
        add(Shape(polygon([(cx, cy + r * 0.05), (cx - r * 0.07, cy + r * 0.2), (cx + r * 0.07, cy + r * 0.2)]), fill="#000000"))
        for k in range(3):
            add(Shape(rect(cx - r * 0.2 + k * r * 0.15, cy + r * 0.38, r * 0.05, r * 0.2), fill="#000000"))
    return [sh for _, shapes in d.layers for sh in shapes]


def alert_windows(rng, W, H, pal):
    bg = rng.choice(["#05070D", "#070B14", "#0A0A10", _dark_bg(pal)])
    col = rng.choice(ALERTS) if rng.random() < 0.75 else max(pal.colors, key=lambda c: luminance(c) * 0.3 + 0.7)
    kcol = rng.choice(KEYS)
    doc = Doc(W, H, bg)
    s = min(W, H)
    # binary columns and blurred code lines behind everything
    cw = s * 0.022
    for i in range(int(W / cw) + 1):
        if rng.random() < 0.45:
            continue
        x = i * cw
        y = rng.uniform(-H * 0.3, H * 0.2)
        L = rng.randint(10, 40)
        for k in range(L):
            yy = y + k * cw * 1.1
            if yy > H:
                break
            c = mix("#FFFFFF", bg, 0.55 + 0.4 * k / L)
            if rng.random() < 0.5:
                doc.add("Code", Shape(ellipse(x + cw * 0.5, yy, cw * 0.18, cw * 0.32), stroke=c, width=cw * 0.08))
            else:
                doc.add("Code", Shape(rect(x + cw * 0.45, yy - cw * 0.3, cw * 0.1, cw * 0.6), fill=c))
    code_cols = ["#F87171", "#FBBF24", "#60A5FA", "#34D399", "#E5E7EB", "#C084FC"]
    for _ in range(int(H / (s * 0.025))):
        if rng.random() < 0.5:
            continue
        y = rng.uniform(0, H)
        x = rng.uniform(0, W)
        for _ in range(rng.randint(3, 10)):
            w = s * rng.uniform(0.008, 0.04)
            doc.add("Code", Shape(rounded_rect(x, y, w, s * 0.008, s * 0.004), fill=mix(rng.choice(code_cols), bg, rng.uniform(0.55, 0.85))))
            x += w + s * 0.008
    cam = Cam(W, H, rng.uniform(48, 60))
    floor = 1.0
    n = rng.randint(3, 5)
    yaw = math.radians(rng.choice([-1, 1]) * rng.uniform(12, 28))
    kind_mode = rng.choice(["triangle", "triangle", "mixed"])
    wins = []
    for i in range(n):
        x = (i - (n - 1) / 2) * rng.uniform(1.6, 1.9)
        z = rng.uniform(5.6, 7.8)
        h = rng.uniform(1.6, 2.3)
        w = h * rng.uniform(0.65, 0.85)
        wins.append((z, x, h, w))
    wins.sort(reverse=True)
    for (z, x, h, w) in wins:
        kind = "triangle" if kind_mode == "triangle" else rng.choice(["triangle", "octagon", "lock", "bug", "skull"])
        cy = floor - h / 2
        q = panel_quad(cam, x, cy, z, w, h, yaw, 0, 0)
        shapes = _sign(kind, 400.0, 400.0 * h / w, col, bg)
        # mirror image on the floor, faded
        mq = panel_quad(cam, x, floor + h / 2, z, w, h, yaw, 0, 0)
        mq = [mq[3], mq[2], mq[1], mq[0]]
        place(doc, "Reflections", shapes, 400.0, 400.0 * h / w, mq, dim=0.72, bg=bg)
        place(doc, "Windows", shapes, 400.0, 400.0 * h / w, q)
    # wireframe keyboard on the floor plane
    if rng.random() < 0.8:
        kx, kz = rng.uniform(-0.6, 0.6), rng.uniform(2.6, 3.2)
        kw_, kd = 2.2, 0.8
        T = homography([cam.p(kx - kw_ / 2, floor - 0.25, kz + kd), cam.p(kx + kw_ / 2, floor - 0.25, kz + kd),
                        cam.p(kx + kw_ / 2, floor - 0.25, kz), cam.p(kx - kw_ / 2, floor - 0.25, kz)])
        rows = [14, 14, 13, 12, 9]
        lw = s * 0.0025
        for r, nk in enumerate(rows):
            v0, v1 = r / 5 + 0.02, (r + 1) / 5 - 0.02
            if r == 4:
                keys = [(0.0, 0.1), (0.11, 0.21), (0.22, 0.32), (0.33, 0.68), (0.69, 0.79), (0.8, 0.9), (0.91, 1.0)]
            else:
                keys = [(k / nk + 0.006, (k + 1) / nk - 0.006) for k in range(nk)]
            for (u0, u1) in keys:
                quad = [T(u0, v0), T(u1, v0), T(u1, v1), T(u0, v1)]
                doc.add("Keyboard", Shape(polygon(quad), fill=mix(kcol, bg, 0.88), stroke=mix(kcol, bg, 0.5), width=lw * 2.5))
                doc.add("Keyboard", Shape(polygon(quad), stroke=kcol, width=lw))
    kinds = "Warning Signs" if kind_mode == "triangle" else "Security Alerts"
    return doc, {"kind": "background", "style": "alert_windows", "subject": f"Cyber Attack {kinds} on Browser Windows in Perspective",
                 "motifs": ["warning sign", "alert windows", "binary code", "keyboard", "hacker attack"],
                 "tags": ["cyber security", "cyber attack", "malware", "virus", "hacking", "data breach", "vulnerability", "exploit",
                          "error", "threat", "phishing", "technology", "internet security"],
                 "colors": [col, kcol], "bg": bg, "size_class": "large_digital", "tech": True}


STYLES = {"alert_windows": "Alert windows in perspective (cyber attack)"}
GENERATORS = {"alert_windows": alert_windows}
