"""Music: flowing staff with notes, equalizer sound waves, and retro vinyl records with cassettes.
Flat colors only, no text."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance
from .params import S, cells, count, spacing, blocked, get
from .tech import _dark_bg, _bright

STYLES = {
    "notes": "Flowing music notes",
    "equalizer": "Equalizer sound wave",
    "vinyl": "Retro vinyl and cassettes",
    "instruments": "Guitars, headphones and mics",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["music", "sound", "audio", "melody", "concert"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 9, "ss_categories": ["Arts", "Backgrounds/Textures"]}


def _note(doc, x, y, s, col, kind):
    """Note head at (x, y); s = head width."""
    doc.add("Notes", Shape(ellipse(x, y, s * 0.5, s * 0.36, -0.4), fill=col))
    stem = s * 2.6
    doc.add("Notes", Shape(polygon([(x + s * 0.44, y - s * 0.1), (x + s * 0.44, y - stem)], closed=False), stroke=col, width=s * 0.14, cap="butt"))
    if kind == 1:   # flag
        doc.add("Notes", Shape(smooth_closed([(x + s * 0.4, y - stem), (x + s * 1.0, y - stem * 0.6), (x + s * 0.85, y - stem * 0.35),
                                              (x + s * 0.8, y - stem * 0.6), (x + s * 0.44, y - stem * 0.72)], tension=0.6), fill=col))


def notes(rng, W, H, pal):
    bg = pal.bg if rng.random() < 0.5 else _dark_bg(pal)
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    base = {"top": 0.68, "bottom": 0.32}.get(cs, rng.uniform(0.42, 0.58)) * H
    gap = S(min(W, H) * 0.028)
    amp = H * rng.uniform(0.08, 0.16)
    f = rng.uniform(0.6, 1.2)
    ph = rng.uniform(0, 6)
    Y = lambda x, k: base + (k - 2) * gap + amp * math.sin(x / W * math.tau * f + ph)
    lw = gap * 0.08
    for k in range(5):
        pts = [(x, Y(x, k)) for x in [-W * 0.02 + W * 1.04 * i / 40 for i in range(41)]]
        doc.add("Staff", Shape(smooth_open(pts), stroke=c1, width=lw, cap="butt"))
    n = cells(rng.randint(14, 22), 4, 80)
    for i in range(n):
        x = W * (i + 0.5) / n + rng.uniform(-0.2, 0.2) * W / n
        if blocked(x, base, W, H):
            continue
        k = rng.uniform(0, 4)
        y = Y(x, k)
        _note(doc, x, y, gap * 1.05, c2 if rng.random() < 0.35 else c1, rng.choice([0, 1, 1]))
    for _ in range(count(12, 0, 120)):   # floating notes off the staff
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H) or abs(y - base) < amp + gap * 6:
            continue
        _note(doc, x, y, gap * rng.uniform(0.9, 1.6), mix(rng.choice([c1, c2]), bg, rng.uniform(0, 0.5)), rng.choice([0, 1]))
    return doc, _info("notes", "Flowing Music Notes", ["music notes", "musical staff", "melody", "sheet music", "flowing lines"],
                      ["classical music", "song", "rhythm", "piano", "orchestra", "musical background"], [c1, c2], bg)


def equalizer(rng, W, H, pal):
    bg = _dark_bg(pal) if rng.random() < 0.8 else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cy = {"top": 0.66, "bottom": 0.34}.get(cs, 0.5) * H
    n = cells(rng.choice([60, 80, 110]), 20, 300)
    step = W / n
    bw = step * rng.uniform(0.45, 0.7)
    mode = rng.choice(["mirror", "bottom", "dots"])
    env = lambda t: (0.25 + 0.75 * math.sin(math.pi * t) ** 1.5)
    ph = rng.uniform(0, 6)
    for i in range(n):
        x = (i + 0.5) * step
        t = i / (n - 1)
        h = H * 0.32 * env(t) * (0.35 + 0.65 * abs(math.sin(t * 17 + ph) * math.cos(t * 7 + ph * 0.5))) * rng.uniform(0.8, 1.1)
        col = mix(c1, c2, t)
        if mode == "mirror":
            doc.add("Bars", Shape(rounded_rect(x - bw / 2, cy - h, bw, 2 * h, bw / 2), fill=col))
        elif mode == "bottom":
            doc.add("Bars", Shape(rounded_rect(x - bw / 2, H * 0.9 - 2 * h, bw, 2 * h, bw * 0.2), fill=col))
            doc.add("Reflection", Shape(rounded_rect(x - bw / 2, H * 0.9 + bw * 0.4, bw, h * 0.25, bw * 0.2), fill=mix(col, bg, 0.7)))
        else:
            k = int(2 * h / (bw * 1.4))
            for j in range(-k // 2, k // 2 + 1):
                doc.add("Bars", Shape(circle(x, cy + j * bw * 1.4, bw * 0.45), fill=mix(col, bg, abs(j) / max(1, k) * 0.8)))
    return doc, _info("equalizer", "Sound Wave Equalizer", ["sound wave", "equalizer", "audio spectrum", "voice", "music visualizer"],
                      ["podcast", "radio", "frequency", "beat", "dj", "technology"], [c1, c2], bg)


def _vinyl(doc, x, y, r, label, bg):
    doc.add("Vinyl", Shape(circle(x, y, r), fill="#1C1C1E"))
    for k in range(1, 8):
        doc.add("Vinyl", Shape(circle(x, y, r * (0.42 + 0.075 * k)), stroke="#2E2E31", width=r * 0.012))
    doc.add("Vinyl", Shape(ellipse(x - r * 0.35, y - r * 0.35, r * 0.35, r * 0.08, -0.785), fill="#3A3A3E"))
    doc.add("Vinyl", Shape(circle(x, y, r * 0.34), fill=label))
    doc.add("Vinyl", Shape(circle(x, y, r * 0.26), stroke=shade(label, 0.25), width=r * 0.015))
    doc.add("Vinyl", Shape(circle(x, y, r * 0.04), fill=bg))


def _cassette(doc, x, y, w, col, a):
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * w, y + (u * sa + v * ca) * w)
    doc.add("Tapes", Shape(polygon([T(-0.5, -0.32), T(0.5, -0.32), T(0.5, 0.32), T(-0.5, 0.32)]), fill=col))
    doc.add("Tapes", Shape(polygon([T(-0.4, -0.24), T(0.4, -0.24), T(0.4, 0.06), T(-0.4, 0.06)]), fill="#FFF8E1"))
    doc.add("Tapes", Shape(polygon([T(-0.25, -0.12), T(0.25, -0.12), T(0.25, 0.02), T(-0.25, 0.02)]), fill="#37474F"))
    for u in (-0.15, 0.15):
        doc.add("Tapes", Shape(circle(*T(u, -0.05), w * 0.055), fill="#FFFFFF"))
    doc.add("Tapes", Shape(polygon([T(-0.3, 0.32), T(-0.22, 0.15), T(0.22, 0.15), T(0.3, 0.32)]), fill=shade(col, -0.2)))


def vinyl(rng, W, H, pal):
    bg = pal.bg if luminance(pal.bg) > 0.4 else rng.choice(["#F4E9DA", "#F7E6D4", "#EAE4DA"])
    cols = [c for c in pal.colors if contrast(c, "#1C1C1E") > 2.5] or ["#FF7043", "#FFCA28", "#26A69A"]
    doc = Doc(W, H, bg)
    unit = S(min(W, H) * rng.uniform(0.2, 0.26))
    pts, tries = [], 0
    while tries < 5000 and len(pts) < count(rng.randint(5, 8), 2, 40):
        tries += 1
        x, y = rng.uniform(0.05, 0.95) * W, rng.uniform(0.08, 0.92) * H
        if blocked(x, y, W, H, unit * 0.5) or any(math.hypot(x - a, y - b) < spacing(unit * 1.9) for a, b in pts):
            continue
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        if i % 3 == 2:
            _cassette(doc, x, y, unit * 1.3, rng.choice(cols), rng.uniform(-0.4, 0.4))
        else:
            _vinyl(doc, x, y, unit * rng.uniform(0.8, 1.0), rng.choice(cols), bg)
    for _ in range(count(20, 0, 200)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H) or any(math.hypot(x - a, y - b) < unit * 1.3 for a, b in pts):
            continue
        _note(doc, x, y, unit * 0.12, mix(rng.choice(cols), bg, 0.2), rng.choice([0, 1]))
    return doc, _info("vinyl", "Retro Vinyl Records and Cassettes", ["vinyl record", "cassette tape", "retro music", "lp", "mixtape"],
                      ["vintage", "80s", "90s", "party", "dj", "nostalgia"], cols[:3], bg)


def _R(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def _guitar(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(-s * 0.04, -s * 0.05), T(s * 0.04, -s * 0.05), T(s * 0.035, -s * 0.48), T(-s * 0.035, -s * 0.48)]), fill="#8D6E63"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.06, -s * 0.48), T(s * 0.06, -s * 0.48), T(s * 0.07, -s * 0.6), T(-s * 0.07, -s * 0.6)], tension=0.3),
                           fill="#5D4037"))
    body = [T(0, -s * 0.05), T(s * 0.15, -s * 0.06), T(s * 0.17, s * 0.08), T(s * 0.25, s * 0.25), T(s * 0.18, s * 0.42), T(0, s * 0.46),
            T(-s * 0.18, s * 0.42), T(-s * 0.25, s * 0.25), T(-s * 0.17, s * 0.08), T(-s * 0.15, -s * 0.06)]
    doc.add("Items", Shape(smooth_closed(body, tension=0.8), fill=col))
    doc.add("Items", Shape(circle(*T(0, s * 0.12), s * 0.07), fill="#3E2723"))
    doc.add("Items", Shape(polygon([T(-s * 0.08, s * 0.3), T(s * 0.08, s * 0.3), T(s * 0.08, s * 0.34), T(-s * 0.08, s * 0.34)]), fill="#3E2723"))
    for k in (-1, 0, 1):
        doc.add("Items", Shape(polygon([T(k * s * 0.015, -s * 0.55), T(k * s * 0.015, s * 0.32)], closed=False), stroke="#ECEFF1", width=s * 0.006))


def _headphones(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(smooth_open([T(-s * 0.3, s * 0.1), T(-s * 0.3, -s * 0.15), T(0, -s * 0.38), T(s * 0.3, -s * 0.15), T(s * 0.3, s * 0.1)]),
                           stroke=shade(col, -0.25), width=s * 0.07, cap="round"))
    for sx in (-1, 1):
        doc.add("Items", Shape(smooth_closed([T(sx * s * 0.22, s * 0.0), T(sx * s * 0.38, s * 0.0), T(sx * s * 0.38, s * 0.3), T(sx * s * 0.22, s * 0.3)], tension=0.5),
                               fill=col))
        doc.add("Items", Shape(smooth_closed([T(sx * s * 0.17, s * 0.04), T(sx * s * 0.24, s * 0.04), T(sx * s * 0.24, s * 0.26), T(sx * s * 0.17, s * 0.26)],
                                             tension=0.5), fill=shade(col, -0.3)))


def _mic(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(-s * 0.07, -s * 0.05), T(s * 0.07, -s * 0.05), T(s * 0.04, s * 0.45), T(-s * 0.04, s * 0.45)]), fill="#37474F"))
    doc.add("Items", Shape(circle(*T(0, -s * 0.2), s * 0.17), fill="#B0BEC5"))
    for k in range(-2, 3):
        doc.add("Items", Shape(polygon([T(k * s * 0.06, -s * 0.34), T(k * s * 0.06, -s * 0.06)], closed=False), stroke="#78909C", width=s * 0.015))
    doc.add("Items", Shape(polygon([T(-s * 0.09, -s * 0.06), T(s * 0.09, -s * 0.06), T(s * 0.09, s * 0.02), T(-s * 0.09, s * 0.02)]), fill=col))


def _keys(doc, x, y, s, a, col):
    T = _R(x, y, a)
    n = 7
    w = s * 0.9 / n
    for k in range(n):
        u = -s * 0.45 + k * w
        doc.add("Items", Shape(polygon([T(u, -s * 0.18), T(u + w * 0.94, -s * 0.18), T(u + w * 0.94, s * 0.22), T(u, s * 0.22)]), fill="#FFFFFF",
                               stroke="#90A4AE", width=s * 0.008))
    for k in (0, 1, 3, 4, 5):
        u = -s * 0.45 + (k + 1) * w - w * 0.3
        doc.add("Items", Shape(polygon([T(u, -s * 0.18), T(u + w * 0.6, -s * 0.18), T(u + w * 0.6, s * 0.05), T(u, s * 0.05)]), fill="#263238"))
    doc.add("Items", Shape(polygon([T(-s * 0.47, -s * 0.26), T(s * 0.47, -s * 0.26), T(s * 0.47, -s * 0.18), T(-s * 0.47, -s * 0.18)]), fill=col))


def instruments(rng, W, H, pal):
    bg = pal.bg if rng.random() < 0.6 else _dark_bg(pal)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.5] or ["#FF7043", "#26A69A", "#FFCA28"]
    doc = Doc(W, H, bg)
    from .layout import points
    cell = S(min(W, H) * rng.uniform(0.15, 0.2))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        f = rng.choice([_guitar, _headphones, _mic, _keys, _guitar, _headphones, None])
        a = rng.uniform(-0.7, 0.7) * tilt
        if f:
            f(doc, x, y, cell * 0.85, a, rng.choice(cols))
        else:
            _note(doc, x, y, cell * 0.12, rng.choice(cols), rng.choice([0, 1]))
    return doc, _info("instruments", "Music Instruments Doodles", ["guitar", "headphones", "microphone", "piano keys", "music notes"],
                      ["band", "karaoke", "music school", "live music", "studio", "festival"], cols[:3], bg)


GENERATORS = {"notes": notes, "equalizer": equalizer, "vinyl": vinyl, "instruments": instruments}


from . import iso as _iso3      # noqa: E402  isometric scenes for this category
STYLES["iso_concert"] = _iso3._i3.STYLES["iso_concert"]
GENERATORS["iso_concert"] = _iso3._i3.concert
