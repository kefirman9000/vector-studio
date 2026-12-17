"""Music: flowing staff with notes, equalizer sound waves, and retro vinyl records with cassettes.
Flat colors only, no text."""
import math

from . import anim as _A

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance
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
        if _A.t() is not None:                           # videos: the bars dance to a beat, or a wave rolls along them
            if _A.variant(["wave", "dance"]) == "dance":
                h *= 0.35 + 0.65 * abs(math.sin(math.tau * ((1 + i * 7 % 3) * _A.t() + (i * 0.618) % 1)))
            else:
                h *= 0.45 + 0.55 * (0.5 + 0.5 * math.sin(math.tau * (2 * _A.t() - t * 1.5)))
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


RETRO = [["#F25F5C", "#FFE066", "#247BA0", "#70C1B3"], ["#E76F51", "#F4A261", "#E9C46A", "#2A9D8F"], ["#FF6B6B", "#4ECDC4", "#FFE66D", "#1A535C"],
         ["#D62828", "#F77F00", "#FCBF49", "#003049"], ["#EF476F", "#FFD166", "#06D6A0", "#118AB2"], ["#C8553D", "#F28F3B", "#FFD5C2", "#588B8B"]]


def _vinyl(doc, x, y, r, label, bg, label2=None, rng=None, layer="Vinyl"):
    """A record with fine grooves, two glossy highlights and a printed label."""
    doc.add(layer, Shape(circle(x + r * 0.03, y + r * 0.04, r), fill=shade(bg, -0.25)))
    doc.add(layer, Shape(circle(x, y, r), fill="#18181B"))
    for k in range(16):
        rr = r * (0.4 + 0.035 * k)
        doc.add(layer, Shape(circle(x, y, rr), stroke="#26262B" if k % 3 else "#303036", width=r * 0.006))
    for a0 in (-2.4, 0.75):                                   # glossy highlight wedges
        pts = [(x + math.cos(a0 + t * 0.55) * r * 0.97, y + math.sin(a0 + t * 0.55) * r * 0.97) for t in [i / 8 for i in range(9)]]
        pts += [(x + math.cos(a0 + 0.55 - t * 0.55) * r * 0.42, y + math.sin(a0 + 0.55 - t * 0.55) * r * 0.42) for t in [i / 8 for i in range(9)]]
        doc.add(layer, Shape(polygon(pts), fill="#2C2C32"))
    doc.add(layer, Shape(circle(x, y, r * 0.36), fill=label))
    l2 = label2 or shade(label, -0.2)
    spin = math.tau * _A.per_loop(1.8) * _A.t() if _A.t() is not None else 0.0     # videos: the record turns (33 rpm)
    ca_, sa_ = math.cos(spin), math.sin(spin)
    R_ = lambda px, py: (x + (px - x) * ca_ - (py - y) * sa_, y + (px - x) * sa_ + (py - y) * ca_)     # noqa: E731
    base_n = len(doc.layers[[n for n, _ in doc.layers].index(layer)][1]) if spin else 0
    doc.add(layer, Shape(Path().M(x - r * 0.36, y).C(x - r * 0.36, y + r * 0.2, x - r * 0.2, y + r * 0.36, x, y + r * 0.36)
                         .C(x + r * 0.2, y + r * 0.36, x + r * 0.36, y + r * 0.2, x + r * 0.36, y).L(x - r * 0.36, y).Z(), fill=l2))
    doc.add(layer, Shape(circle(x, y, r * 0.3), stroke=mix(label, "#FFFFFF", 0.5), width=r * 0.01))
    for k in range(3):
        w = r * (0.3 - 0.07 * k)
        doc.add(layer, Shape(rounded_rect(x - w / 2, y - r * 0.2 + k * r * 0.045, w, r * 0.02, r * 0.01), fill=mix(label, "#FFFFFF", 0.6)))
    if spin:                                          # turn the printed label with the record
        shapes = doc.layers[[n for n, _ in doc.layers].index(layer)][1]
        for sh in shapes[base_n:]:
            sh.path = sh.path.map(R_)
    doc.add(layer, Shape(circle(x, y, r * 0.035), fill=bg))


def _cassette(doc, x, y, w, col, a, stripe=None, layer="Tapes"):
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * w, y + (u * sa + v * ca) * w)     # noqa: E731
    out = []
    out.append((polygon([T(-0.49, -0.3), T(0.51, -0.3), T(0.51, 0.34), T(-0.49, 0.34)]), "#00000000"))
    body = Path().M(*T(-0.5, -0.27)).C(*T(-0.5, -0.32), *T(-0.5, -0.32), *T(-0.45, -0.32)).L(*T(0.45, -0.32))
    body.C(*T(0.5, -0.32), *T(0.5, -0.32), *T(0.5, -0.27)).L(*T(0.5, 0.27)).C(*T(0.5, 0.32), *T(0.5, 0.32), *T(0.45, 0.32))
    body.L(*T(-0.45, 0.32)).C(*T(-0.5, 0.32), *T(-0.5, 0.32), *T(-0.5, 0.27)).Z()
    doc.add(layer, Shape(body.translate(w * 0.02, w * 0.03), fill=shade(col, -0.45)))
    doc.add(layer, Shape(body, fill=col))
    doc.add(layer, Shape(polygon([T(-0.42, -0.25), T(0.42, -0.25), T(0.42, 0.1), T(-0.42, 0.1)]), fill="#FFF8E7"))
    st = stripe or shade(col, 0.25)
    doc.add(layer, Shape(polygon([T(-0.42, -0.19), T(0.42, -0.19), T(0.42, -0.15), T(-0.42, -0.15)]), fill=st))
    doc.add(layer, Shape(polygon([T(-0.42, 0.04), T(0.42, 0.04), T(0.42, 0.08), T(-0.42, 0.08)]), fill=st))
    doc.add(layer, Shape(polygon([T(-0.26, -0.1), T(0.26, -0.1), T(0.26, 0.02), T(-0.26, 0.02)]), fill="#3A3F47"))
    for u in (-0.15, 0.15):
        cx, cy = T(u, -0.04)
        doc.add(layer, Shape(circle(cx, cy, w * 0.055), fill="#F5F5F5"))
        for k in range(6):
            aa = a + k * math.pi / 3
            doc.add(layer, Shape(Path().M(cx, cy).L(cx + math.cos(aa) * w * 0.045, cy + math.sin(aa) * w * 0.045), stroke="#3A3F47", width=w * 0.008))
        doc.add(layer, Shape(circle(cx, cy, w * 0.018), fill="#3A3F47"))
    doc.add(layer, Shape(polygon([T(-0.3, 0.32), T(-0.22, 0.16), T(0.22, 0.16), T(0.3, 0.32)]), fill=shade(col, -0.18)))
    for u, v in ((-0.45, -0.27), (0.45, -0.27), (-0.45, 0.27), (0.45, 0.27), (0, 0.25)):
        doc.add(layer, Shape(circle(*T(u, v), w * 0.012), fill=shade(col, -0.35)))


def _sleeve(doc, x, y, sz, col, col2, rng, layer="Sleeve"):
    doc.add(layer, Shape(rect(x + sz * 0.02, y + sz * 0.03, sz, sz), fill=shade(col, -0.45)))
    doc.add(layer, Shape(rect(x, y, sz, sz), fill=col))
    kind = rng.choice(["sun", "stripes", "circles"])
    if kind == "sun":
        for k in range(5, 0, -1):
            doc.add(layer, Shape(circle(x + sz / 2, y + sz * 0.62, sz * 0.08 * k), fill=mix(col2, col, k / 6)))
        doc.add(layer, Shape(rect(x, y + sz * 0.62, sz, sz * 0.38), fill=col))
        for k in range(4):
            doc.add(layer, Shape(rect(x, y + sz * (0.66 + 0.07 * k), sz, sz * 0.03), fill=col2))
    elif kind == "stripes":
        for k in range(5):
            doc.add(layer, Shape(polygon([(x, y + sz * (0.3 + 0.12 * k)), (x + sz, y + sz * (0.1 + 0.12 * k)), (x + sz, y + sz * (0.16 + 0.12 * k)),
                                          (x, y + sz * (0.36 + 0.12 * k))]), fill=mix(col2, col, k / 5)))
    else:
        for k in range(3):
            doc.add(layer, Shape(circle(x + sz * (0.3 + 0.2 * k), y + sz * 0.5, sz * 0.18), stroke=mix(col2, col, k / 3), width=sz * 0.03))


def vinyl(rng, W, H, pal):
    cols = rng.choice(RETRO)
    if pal.colors and rng.random() < 0.3:
        cols = [c for c in pal.colors if contrast(c, "#18181B") > 2.0][:4] or cols
        while len(cols) < 4:                                  # a palette with few bright colours: reuse them (was a crash)
            cols = cols + [shade(cols[len(cols) % len(cols)], 0.2)]
    bg = rng.choice(["#F4E9DA", "#F7E6D4", "#FDF6EC", "#EAE4DA", "#1F2A44", "#2B2D42"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    dark = luminance(bg) < 0.3
    for k in range(rng.randint(3, 5)):                      # big soft retro shapes in the background
        c = mix(rng.choice(cols), bg, 0.8)
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Background", Shape(circle(cx, cy, s * rng.uniform(0.15, 0.35)), fill=c))
    layout = rng.choice(["sleeve", "scatter"])
    unit = s * rng.uniform(0.2, 0.25)
    if layout == "sleeve":                                  # hero: a record sliding out of its sleeve, with tapes around
        cx = W * rng.uniform(0.35, 0.5)
        cy = H * 0.5
        sz = s * 0.62
        _vinyl(doc, cx + sz * 0.42, cy, sz * 0.46, cols[0], bg, cols[1], rng, layer="Hero vinyl")
        _sleeve(doc, cx - sz * 0.62, cy - sz / 2, sz, cols[3], cols[2], rng, layer="Sleeve")
        spots = [(W * 0.85, H * 0.25), (W * 0.82, H * 0.78), (W * 0.12, H * 0.15), (W * 0.1, H * 0.85)]
        for i, (x, y) in enumerate(spots[:rng.randint(2, 4)]):
            if i % 2 == 0:
                _cassette(doc, x, y, unit * 1.1, cols[(i + 1) % 4], rng.uniform(-0.4, 0.4), cols[(i + 2) % 4], layer="Items")
            else:
                _vinyl(doc, x, y, unit * 0.6, cols[(i + 2) % 4], bg, cols[i % 4], rng, layer="Items")
        avoid = [(cx, cy, sz * 0.9)] + [(x, y, unit * 0.8) for x, y in spots]
    else:
        pts, tries = [], 0
        while tries < 5000 and len(pts) < count(rng.randint(6, 9), 2, 40):
            tries += 1
            x, y = rng.uniform(0.04, 0.96) * W, rng.uniform(0.06, 0.94) * H
            if blocked(x, y, W, H, unit * 0.5) or any(math.hypot(x - a, y - b) < spacing(unit * 1.75) for a, b in pts):
                continue
            pts.append((x, y))
        for i, (x, y) in enumerate(pts):
            if i % 3 == 2:
                _cassette(doc, x, y, unit * 1.3, cols[i % 4], rng.uniform(-0.5, 0.5), cols[(i + 1) % 4], layer=f"Items {i}")
            elif i % 5 == 4:
                _headphones(doc, x, y, unit * 1.3, rng.uniform(-0.4, 0.4), cols[i % 4])
            else:
                _vinyl(doc, x, y, unit * rng.uniform(0.75, 0.95), cols[i % 4], bg, cols[(i + 1) % 4], rng, layer=f"Items {i}")
        avoid = [(x, y, unit * 1.2) for x, y in pts]
    for _ in range(count(26, 0, 200)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H) or any(math.hypot(x - a, y - b) < r for a, b, r in avoid):
            continue
        _note(doc, x, y, unit * 0.12, mix(rng.choice(cols), bg, 0.1 if not dark else 0.0), rng.choice([0, 1]))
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
    cols = [c for c in pal.colors if contrast(c, bg) > 2.6]
    if len(cols) < 2:                                          # too few colours that stand out: use a bright set that does
        cols = [c for c in ["#FF7043", "#26A69A", "#FFCA28", "#5C6BC0", "#EC407A", "#29B6F6", "#263238"] if contrast(c, bg) > 2.6]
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
            _note(doc, x, y, cell * 0.26, rng.choice(cols), rng.choice([0, 1]))
    return doc, _info("instruments", "Music Instruments Doodles", ["guitar", "headphones", "microphone", "piano keys", "music notes"],
                      ["band", "karaoke", "music school", "live music", "studio", "festival"], cols[:3], bg)


GENERATORS = {"notes": notes, "equalizer": equalizer, "vinyl": vinyl, "instruments": instruments}


from . import iso as _iso3      # noqa: E402  isometric scenes for this category
STYLES["iso_concert"] = _iso3._i3.STYLES["iso_concert"]
GENERATORS["iso_concert"] = _iso3._i3.concert

from . import musicpack as _mp  # noqa: E402  music notes pack (set, heart, tree, borders, sheet, splashes)
STYLES.update(_mp.STYLES)
GENERATORS.update(_mp.GENERATORS)
