"""Cybersecurity artwork: shield and padlock, binary code rain, hexagon security grid,
fingerprint scan, secure network and a HUD radar. Flat colors only, no text or logos."""
import math

from . import anim as _A

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, smooth_open, regular_polygon, shade, mix, luminance
from .params import S, cells, count, spacing, var, blocked, get
from .tech import _dark_bg, _bright, circuit_shapes
from .icons import P, _draw_icon

STYLES = {
    "shield": "Shield and padlock",
    "binary": "Binary code rain",
    "hexgrid": "Hexagon security grid",
    "fingerprint": "Fingerprint scan",
    "securenet": "Secure network",
    "radar": "Security HUD radar",
}

SHIELD = "M12 2.5 L19.5 5.5 V11 C19.5 15.8 16.4 19.6 12 21.5 C7.6 19.6 4.5 15.8 4.5 11 V5.5 Z"


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["cyber security", "data protection", "technology"], "colors": colors,
            "bg": bg, "size_class": "large_digital", "tech": True}


def _focus(W, H):
    """Center of the main subject, kept out of the copy space."""
    cs = get().copy_space
    return {"left": (0.72 * W, 0.5 * H), "right": (0.28 * W, 0.5 * H), "center": (0.75 * W, 0.5 * H),
            "top": (0.5 * W, 0.68 * H), "bottom": (0.5 * W, 0.32 * H)}.get(cs, (0.5 * W, 0.5 * H))


def _colors(rng, pal, dark_p=0.85):
    bg = _dark_bg(pal) if rng.random() < dark_p else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    return bg, c1, c2


def _lock(doc, cx, cy, s, body, hole, layer="Lock"):
    """A solid padlock, s = body width."""
    sw = s * 0.16
    doc.add(layer, Shape(smooth_open([(cx - s * 0.3, cy), (cx - s * 0.3, cy - s * 0.42), (cx, cy - s * 0.68),
                                      (cx + s * 0.3, cy - s * 0.42), (cx + s * 0.3, cy)]), stroke=body, width=sw, cap="butt"))
    doc.add(layer, Shape(rounded_rect(cx - s / 2, cy - s * 0.05, s, s * 0.78, s * 0.12), fill=body))
    doc.add(layer, Shape(circle(cx, cy + s * 0.28, s * 0.1), fill=hole))
    doc.add(layer, Shape(rect(cx - s * 0.04, cy + s * 0.3, s * 0.08, s * 0.2), fill=hole))


def _rings(doc, rng, cx, cy, r0, col, lw, n=3):
    for k in range(n):
        r = r0 * (1 + 0.22 * k)
        segs = rng.randint(2, 6)
        a = rng.uniform(0, math.tau)
        for _ in range(segs):
            span = math.tau / segs * rng.uniform(0.4, 0.85)
            pts = [(cx + r * math.cos(a + span * t / 20), cy + r * math.sin(a + span * t / 20)) for t in range(21)]
            doc.add("Rings", Shape(smooth_open(pts), stroke=col, width=lw * (1.6 if k == 0 else 1), cap="round"))
            a += math.tau / segs
    for i in range(72):                 # tick marks
        a = math.tau * i / 72
        r1, r2 = r0 * 0.9, r0 * (0.86 if i % 6 else 0.8)
        doc.add("Ticks", Shape(polygon([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                                        (cx + r2 * math.cos(a), cy + r2 * math.sin(a))], closed=False), stroke=col, width=lw * 0.8, cap="butt"))


def shield(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal)
    doc = Doc(W, H, bg)
    lw = min(W, H) * 0.0025
    if rng.random() < 0.8:
        for sh in circuit_shapes(rng, W, H, mix(c1, bg, 0.8), mix(c2, bg, 0.7), bg):
            doc.add("Circuit", sh)
    cx, cy = _focus(W, H)
    s = S(min(W, H) * rng.uniform(0.022, 0.03))
    doc.add("Glow", Shape(circle(cx, cy, s * 15), fill=mix(bg, c1, 0.08)))
    _rings(doc, rng, cx, cy, s * 13, mix(c1, bg, 0.3), lw)
    sp = P(SHIELD).scale(s).translate(cx - 12 * s, cy - 12 * s)
    doc.add("Shield", Shape(sp, fill=bg, stroke=c1, width=s * 0.9))
    inner = P(SHIELD).scale(s * 0.78).translate(cx - 12 * s * 0.78, cy - 12 * s * 0.78 + s * 0.2)
    doc.add("Shield", Shape(inner, fill=mix(c1, bg, 0.75)))
    if rng.random() < 0.7:
        _lock(doc, cx, cy + s * 0.6, s * 7, c2, mix(c1, bg, 0.75))
    else:
        doc.add("Check", Shape(polygon([(cx - s * 3.2, cy + s * 0.2), (cx - s * 0.8, cy + s * 2.7), (cx + s * 3.6, cy - s * 2.4)],
                                       closed=False), stroke=c2, width=s * 1.3, cap="round", join="round"))
    return doc, _info("shield", "Cyber Security Shield With Padlock",
                      ["security shield", "padlock", "protection", "secure system", "firewall"],
                      ["privacy", "safety", "antivirus", "encryption", "safe internet", "digital security", "information security"],
                      [c1, c2], bg)


def _glyph(doc, x, y, h, bit, col, lw):
    if bit:
        doc.add("Code", Shape(polygon([(x - h * 0.15, y - h * 0.32), (x + h * 0.05, y - h * 0.5), (x + h * 0.05, y + h * 0.5)],
                                      closed=False), stroke=col, width=lw, cap="butt", join="miter"))
    else:
        doc.add("Code", Shape(rounded_rect(x - h * 0.24, y - h * 0.5, h * 0.48, h, h * 0.22), stroke=col, width=lw))


def binary(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.95)
    doc = Doc(W, H, bg)
    h = S(min(W, H) * rng.uniform(0.022, 0.032))
    gx, gy = h * 0.9, h * 1.45
    lw = h * 0.13
    if _A.t() is not None:                                 # videos: real digital rain (the light falls, not the digits)
        from . import rain
        seed = int(rng.random() * 1e9)
        glyphs = _A.variant(["01", "0123456789ABCDEF"])
        hot_cols = {int(rng.random() * 1e6) % 11}
        lock_on = rng.random() < 0.5
        cx, cy = _focus(W, H)
        ls = min(W, H) * 0.12

        def col_at(x, y):
            return c2 if (int(x / gx) % 11) in hot_cols else c1

        def put(d, layer, ch, x, y, size, col):
            if glyphs == "01":
                _glyph(d, x, y, size, ch == "1", col, size * 0.13)
            else:
                from .cyber3 import _put
                _put(d, layer, ch, x - size * 0.3, y + size * 0.45, size, 0, col, sx=0.85)
        skip = (lambda x, y: abs(x - cx) < ls * 1.0 and abs(y - cy) < ls * 1.1) if lock_on else None
        rain.draw(doc, _A.t(), W, H, h, seed, col_at, bg, chars=glyphs, put=put, layer="Code",
                  head_col="#FFFFFF" if luminance(bg) < 0.3 else c2, density=min(1.0, get().density), skip=skip)
        if lock_on:
            doc.add("Lock", Shape(rounded_rect(cx - ls * 0.85, cy - ls * 0.95, ls * 1.7, ls * 1.9, ls * 0.2), fill=bg))
            _lock(doc, cx, cy + ls * 0.05, ls, c2, bg)
        return doc, _info("binary", "Binary Code Data Stream",
                          ["binary code", "data stream", "digital rain", "code background", "zeros and ones"],
                          ["hacker", "programming", "falling code", "encryption", "big data", "cyberspace", "software"],
                          [c1, c2], bg)
    for i in range(int(W / gx) + 1):
        x = (i + 0.5) * gx
        if rng.random() > min(1.0, 0.8 * get().density):
            continue
        start = rng.uniform(-0.3, 0.9) * H
        length = rng.uniform(0.2, 0.9) * H
        hot = rng.random() < 0.12
        n = int(length / gy)
        live = _A.t() is not None
        period = H + n * gy + gy * 2                       # videos: each stream falls one period per loop
        for j in range(n):
            y = start + j * gy
            if live:
                bit = rng.random() < 0.5                    # same digits on every frame
                y = (y + _A.t() * period + n * gy + gy) % period - n * gy - gy
            if not (-gy < y < H + gy) or blocked(x, y, W, H, h):
                continue
            t = j / max(1, n - 1)       # fades in toward the head of each stream
            col = mix(bg, c2 if hot else c1, 0.15 + 0.85 * t)
            if j == n - 1:
                col = mix(c1, "#FFFFFF", 0.5) if luminance(bg) < 0.3 else c2
            _glyph(doc, x, y, h, bit if live else rng.random() < 0.5, col, lw)
    if rng.random() < 0.5:
        cx, cy = _focus(W, H)
        s = min(W, H) * 0.12
        doc.add("Lock", Shape(rounded_rect(cx - s * 0.85, cy - s * 0.95, s * 1.7, s * 1.9, s * 0.2), fill=bg))
        _lock(doc, cx, cy + s * 0.05, s, c2, bg)
    return doc, _info("binary", "Binary Code Data Stream",
                      ["binary code", "data stream", "digital rain", "code background", "zeros and ones"],
                      ["hacker", "programming", "matrix", "encryption", "big data", "cyberspace", "software"],
                      [c1, c2], bg)


def hexgrid(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.85)
    doc = Doc(W, H, bg)
    r = S(min(W, H) * rng.uniform(0.045, 0.07))
    dx, dy = r * math.sqrt(3), r * 1.5
    lw = r * 0.04
    icons_ = ["lock", "key", "shield", "fingerprint", "eye", "user", "cloudlock", "bug", "alert", "server", "wifi", "password"]
    edge = mix(c1, bg, 0.6)
    fade = rng.choice(["diag", "radial", "none"])
    cx0, cy0 = _focus(W, H)
    j = 0
    while j * dy < H + r:
        i = 0
        while i * dx < W + r:
            x, y = i * dx + (dx / 2 if j % 2 else 0), j * dy
            i += 1
            u = {"diag": (x / W + y / H) / 2, "radial": 1 - min(1, math.hypot(x - cx0, y - cy0) / (0.6 * max(W, H))),
                 "none": 0.6}[fade]
            if rng.random() > 0.25 + 0.75 * u * get().density or blocked(x, y, W, H, r):
                continue
            hexp = regular_polygon(x, y, r * 0.92, 6, rot=math.pi / 6)
            roll = rng.random()
            if roll < 0.08:
                doc.add("Cells", Shape(hexp, fill=c2))
                _draw_icon(doc, rng.choice(icons_), "line", 0, x, y, r, r * 0.95, bg, [c1], c2, False)
            elif roll < 0.2:
                doc.add("Cells", Shape(hexp, fill=mix(c1, bg, 0.75), stroke=c1, width=lw * 1.5))
                _draw_icon(doc, rng.choice(icons_), "line", 0, x, y, r, r * 0.9, c1, [c1], bg, True)
            else:
                if _A.t() is not None:                   # videos: cells light up and fade, at random or in a sweep
                    if _A.variant(["sweep", "twinkle"]) == "sweep":
                        g_ = max(0.0, _A.wave(1, -(x / W + y / H) / 2)) ** 6
                    else:
                        hh = (int(x * 7.1) * 31 + int(y * 3.3) * 17) % 1000 / 1000
                        g_ = max(0.0, _A.wave(1 + int(hh * 3), hh)) ** 12 if hh < 0.5 else 0.0
                    if g_ > 0.02:
                        doc.add("Cells", Shape(hexp, fill=mix(bg, c1, 0.35 * g_), stroke=mix(edge, c1, g_), width=lw * (1 + g_)))
                        continue
                doc.add("Cells", Shape(hexp, stroke=edge, width=lw))
        j += 1
    return doc, _info("hexgrid", "Hexagon Cyber Security Grid",
                      ["hexagon grid", "honeycomb", "security icons", "padlock", "network protection"],
                      ["cybersecurity", "encryption", "safety", "privacy", "futuristic", "data security", "internet"],
                      [c1, c2], bg)


def fingerprint(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.85)
    doc = Doc(W, H, bg)
    cx, cy = _focus(W, H)
    R = S(min(W, H) * rng.uniform(0.26, 0.34))
    n = cells(rng.randint(12, 18), 6, 40)
    lw = R / n * 0.32
    scan_y = None
    if _A.t() is not None:                            # videos: a scan line sweeps down, holds, and the print resets
        u = _A.frac(_A.per_loop(4.0))
        scan_y = cy - R * 1.15 + R * 2.4 * min(1.0, u / 0.75) if u < 0.92 else None
    for k in range(1, n + 1):
        rx, ry = R * k / n * 0.78, R * k / n
        a = rng.uniform(-0.6, 0.2) - math.pi / 2
        end = a + math.tau * rng.uniform(0.6, 0.92)
        while a < end:
            span = rng.uniform(0.6, 2.2)
            b = min(end, a + span)
            pts = []
            for t in range(16):
                q = a + (b - a) * t / 15
                wob = 1 + var(0.02) * math.sin(q * 5 + k)
                pts.append((cx + rx * wob * math.cos(q), cy + ry * wob * math.sin(q) + R * 0.08 * (k / n)))
            hot = cy + R * 0.08 > pts[0][1] - R * 0.1 and rng.random() < 0.2
            if _A.t() is not None:                    # videos: ridges light up as the scan line passes over them
                my = sum(p_[1] for p_ in pts) / len(pts)
                done = (my < scan_y) if scan_y is not None else False
                col_ = mix(c1, c2, 0.85) if done else mix(c1, bg, 0.45)
                doc.add("Ridges", Shape(smooth_open(pts), stroke=col_, width=lw, cap="round"))
            else:
                doc.add("Ridges", Shape(smooth_open(pts), stroke=c2 if hot else c1, width=lw, cap="round"))
            a = b + rng.uniform(0.12, 0.35)
    # scan line and corner brackets
    sy = cy + R * rng.uniform(-0.4, 0.4)
    if _A.t() is not None:
        if scan_y is not None and scan_y < cy + R * 1.2:
            doc.add("Scan", Shape(rect(cx - R * 1.15, scan_y - lw * 0.6, R * 2.3, lw * 1.2), fill=c2))
    else:
        doc.add("Scan", Shape(rect(cx - R * 1.15, sy - lw * 0.6, R * 2.3, lw * 1.2), fill=c2))
        doc.add("Scan", Shape(rect(cx - R * 1.15, sy - R * 0.25, R * 2.3, R * 0.25), fill=mix(c2, bg, 0.88)))
    b = R * 1.3
    L = R * 0.3
    for sx, sy2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x0, y0 = cx + sx * b, cy + sy2 * b
        doc.add("Frame", Shape(polygon([(x0, y0 - sy2 * L), (x0, y0), (x0 - sx * L, y0)], closed=False),
                               stroke=c1, width=lw * 1.4, cap="round", join="round"))
    return doc, _info("fingerprint", "Fingerprint Scan Biometric Security",
                      ["fingerprint", "biometric scan", "identity", "scanner", "authentication"],
                      ["access control", "identification", "touch id", "verification", "personal data", "login"],
                      [c1, c2], bg)


def securenet(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.85)
    doc = Doc(W, H, bg)
    d = S(min(W, H) * rng.uniform(0.11, 0.16))
    pts, tries = [], 0
    target = count(int(W * H / (d * d) * 0.7), 6, 600)
    while len(pts) < target and tries < target * 60:
        tries += 1
        x, y = rng.uniform(0.02, 0.98) * W, rng.uniform(0.02, 0.98) * H
        if blocked(x, y, W, H, d * 0.4) or any((x - a) ** 2 + (y - b) ** 2 < spacing(d * 0.7) ** 2 for a, b in pts):
            continue
        pts.append((x, y))
    lw = min(W, H) * 0.0018
    for i, (x1, y1) in enumerate(pts):
        for (x2, y2) in pts[i + 1:]:
            if (x1 - x2) ** 2 + (y1 - y2) ** 2 < (d * 1.5) ** 2:
                doc.add("Links", Shape(polygon([(x1, y1), (x2, y2)], closed=False), stroke=mix(c1, bg, 0.55), width=lw, cap="round"))
    for (x, y) in pts:
        roll = rng.random()
        if roll < 0.18:
            s = d * 0.3
            doc.add("Nodes", Shape(circle(x, y, s * 0.95), fill=c2))
            _lock(doc, x, y + s * 0.12, s * 0.75, bg, c2, layer="Nodes")
        elif roll < 0.3:
            doc.add("Nodes", Shape(circle(x, y, d * 0.22), fill=bg, stroke=c1, width=lw * 2))
            _draw_icon(doc, rng.choice(["shield", "key", "user", "server", "cloudlock", "fingerprint"]), "line", 0, x, y,
                       d * 0.4, d * 0.24, c1, [c1], bg, True)
        else:
            doc.add("Nodes", Shape(circle(x, y, lw * rng.uniform(2.5, 4.5)), fill=c1))
    return doc, _info("securenet", "Secure Network Connection",
                      ["secure network", "padlock nodes", "connections", "encrypted network", "cloud security"],
                      ["networking", "cybersecurity", "data privacy", "internet safety", "blockchain", "communication"],
                      [c1, c2], bg)


def radar(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.95)
    doc = Doc(W, H, bg)
    cx, cy = _focus(W, H)
    R = S(min(W, H) * rng.uniform(0.3, 0.4))
    lw = min(W, H) * 0.0034
    g = cells(20, 6, 80)
    step = max(W, H) / g
    gc = mix(c1, bg, 0.9)
    for i in range(int(W / step) + 2):
        doc.add("Grid", Shape(polygon([(i * step, 0), (i * step, H)], closed=False), stroke=gc, width=lw * 0.6, cap="butt"))
    for j in range(int(H / step) + 2):
        doc.add("Grid", Shape(polygon([(0, j * step), (W, j * step)], closed=False), stroke=gc, width=lw * 0.6, cap="butt"))
    doc.add("Grid", Shape(circle(cx, cy, R * 1.02), fill=mix(bg, c1, 0.07)))   # the scope face
    for k in range(120):                                       # a tick ring round the rim
        a_ = math.tau * k / 120
        L_ = R * (0.06 if k % 10 == 0 else 0.03)
        doc.add("Grid", Shape(polygon([(cx + math.cos(a_) * R, cy + math.sin(a_) * R), (cx + math.cos(a_) * (R - L_), cy + math.sin(a_) * (R - L_))],
                                      closed=False), stroke=mix(c1, bg, 0.3 if k % 10 == 0 else 0.55), width=lw * 0.8))
    for side in (-1, 1):                                       # HUD readout bars in the gap between the rings and the frame edge
        inner = cx + side * R * 1.68
        outer = W * 0.04 if side < 0 else W * 0.96
        gap = abs(outer - inner)
        if gap < R * 0.45:
            continue
        pw = min(gap * 0.75, R * 0.8)
        px = (inner + outer) / 2 - pw / 2
        for k in range(7):
            y_ = cy - R * 0.6 + k * R * 0.2
            doc.add("Hud", Shape(rect(px, y_, pw, R * 0.05), fill=mix(bg, c1, 0.12)))
            doc.add("Hud", Shape(rect(px, y_, pw * rng.uniform(0.25, 0.95), R * 0.05), fill=mix(c1 if k % 3 else c2, bg, 0.25)))
        doc.add("Hud", Shape(rect(px - R * 0.06, cy - R * 0.72, pw + R * 0.12, R * 1.5), stroke=mix(c1, bg, 0.5), width=lw))
    a0 = rng.uniform(0, math.tau)
    live = _A.t() is not None
    act = _A.variant(["sweep", "ping"]) if live else None
    if act == "sweep":                                   # videos: the beam turns once per loop with a fading trail
        lead = a0 + 0.9 + math.tau * _A.t()
        for k in range(16, 0, -1):
            f0, f1 = lead - 1.6 * k / 16, lead - 1.6 * (k - 1) / 16
            wedge = [(cx, cy)] + [(cx + R * math.cos(f0 + (f1 - f0) * q / 4), cy + R * math.sin(f0 + (f1 - f0) * q / 4)) for q in range(5)]
            doc.add("Sweep", Shape(polygon(wedge), fill=mix(c2, bg, 0.55 + 0.42 * k / 16)))
        doc.add("Sweep", Shape(polygon([(cx, cy), (cx + R * math.cos(lead), cy + R * math.sin(lead))], closed=False),
                               stroke=mix(c2, "#FFFFFF", 0.3), width=lw * 1.6))
    else:                                                # stills: the same fading beam, caught at one angle
        lead = a0 + 0.9
        for k in range(16, 0, -1):
            f0, f1 = lead - 1.6 * k / 16, lead - 1.6 * (k - 1) / 16
            wedge = [(cx, cy)] + [(cx + R * math.cos(f0 + (f1 - f0) * q / 4), cy + R * math.sin(f0 + (f1 - f0) * q / 4)) for q in range(5)]
            doc.add("Sweep", Shape(polygon(wedge), fill=mix(c2, bg, 0.5 + 0.47 * k / 16)))
        doc.add("Sweep", Shape(polygon([(cx, cy), (cx + R * math.cos(lead), cy + R * math.sin(lead))], closed=False),
                               stroke=mix(c2, "#FFFFFF", 0.3), width=lw * 1.6))
    if act == "ping":                                    # videos: rings of light travel out from the centre
        for q in range(3):
            f = _A.frac(1, q / 3)
            doc.add("Sweep", Shape(circle(cx, cy, R * f), stroke=mix(bg, c2, 0.8 * (1 - f)), width=lw * 2.5))
    for k in range(1, 5):
        doc.add("Radar", Shape(circle(cx, cy, R * k / 4), stroke=mix(c1, bg, 0.35), width=lw))
    for a in (0, math.pi / 2):
        doc.add("Radar", Shape(polygon([(cx - R * math.cos(a), cy - R * math.sin(a)), (cx + R * math.cos(a), cy + R * math.sin(a))],
                                       closed=False), stroke=mix(c1, bg, 0.35), width=lw, cap="butt"))
    _rings(doc, rng, cx, cy, R * 1.12, mix(c1, bg, 0.25), lw)
    for _ in range(count(rng.randint(5, 10), 1, 60)):
        a, rr = rng.uniform(0, math.tau), R * rng.uniform(0.15, 0.95)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        threat = rng.random() < 0.3
        col = c2 if threat else c1
        if act == "sweep":                               # a blip lights up as the beam passes, then fades
            d_ = (lead - math.atan2(y - cy, x - cx)) % math.tau
            col = mix(bg, col, 0.2 + 0.8 * math.exp(-d_ * 1.2))
        elif act == "ping":
            f_ = min(abs(rr - R * _A.frac(1, q / 3)) for q in range(3)) / R
            col = mix(bg, col, 0.35 + 0.65 * math.exp(-f_ * 12))
        doc.add("Blips", Shape(circle(x, y, lw * 4), fill=col))
        doc.add("Blips", Shape(circle(x, y, lw * 9), stroke=col, width=lw))
    s = R * 0.22
    doc.add("Center", Shape(circle(cx, cy, s * 0.95), fill=bg, stroke=c1, width=lw * 2))
    _lock(doc, cx, cy + s * 0.12, s * 0.7, c1, bg, layer="Center")
    return doc, _info("radar", "Security Radar Threat Detection",
                      ["radar screen", "hud interface", "threat detection", "scanning", "monitoring"],
                      ["surveillance", "antivirus", "futuristic interface", "sci fi", "defense", "control panel", "system scan"],
                      [c1, c2], bg)


GENERATORS = {"shield": shield, "binary": binary, "hexgrid": hexgrid, "fingerprint": fingerprint,
              "securenet": securenet, "radar": radar}

from . import cyber2 as _c2      # noqa: E402  warning windows in perspective
STYLES.update(_c2.STYLES)
GENERATORS.update(_c2.GENERATORS)

from . import people2 as _pp      # noqa: E402  raised hands with security icons
STYLES["hands_security"] = "Raised hands with security icons"
GENERATORS["hands_security"] = _pp.THEMED["security"]

STYLES["hacked_chip"] = "Hacked chip on circuit board (isometric)"


def _hacked_chip(rng, W, H, pal):
    from . import neon_iso as _ni           # imported here to avoid a circular import through finance
    return _ni.hacked_chip(rng, W, H, pal)


GENERATORS["hacked_chip"] = _hacked_chip
STYLES["chip_secure"] = "Secure chip with shield on circuit board (isometric)"


def _chip_secure(rng, W, H, pal):
    from . import neon_iso as _ni
    return _ni.chip_secure(rng, W, H, pal)


GENERATORS["chip_secure"] = _chip_secure

from . import cyber3 as _c3      # noqa: E402  binary lock tunnel, binary code with a hidden shape, password screen, malware room
STYLES.update(_c3.CYBER_STYLES)
GENERATORS.update(_c3.CYBER)

from . import cyber4 as _c4      # noqa: E402  flag made of binary code, Earth at night with alerts, keycaps, adult laptop
STYLES.update(_c4.CYBER_STYLES)
GENERATORS.update(_c4.CYBER)
from . import handart as _hand3d  # noqa: E402  the reference hand
STYLES["hand_scan"] = _hand3d.STYLES["hand_scan"]
GENERATORS["hand_scan"] = _hand3d.hand_scan
