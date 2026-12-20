"""From the Freepik (Upklyak, Macrovector) and Shutterstock (Sylverarts) top portfolios (December 2026):
- gothic_frames: medieval gothic arch window frames with tracery, black on white or gold on black
- lace_hearts: whimsical lace heart frames with scalloped edges and eyelet holes
- y2k_windows: Y2K retro computer interface windows (pop-ups, buttons, progress bars, hearts and stars)
- torn_paper: bright or pastel torn paper sheets with ripped edges
- cmyk_halftone: CMYK halftone dot patterns, rainbow gradients of dots
- marker_boxes: black marker text boxes, circles, arrows and underlines, hand drawn
- mech_drawing: mechanical engineering drawing backgrounds (gears, circles, dimension lines)
- flame_stickers: fiery flame stickers for racing cars and motorcycles
- geo_swatches: sets of black and white geometric seamless pattern swatches"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, arc, mix, shade
from .trends2 import _grid, _info


def _text(doc, layer, s, cx, cy, cap, maxw, col, font):
    from . import fonts
    shapes, w, cap_used, _t = fonts.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for g in shapes:
        doc.add(layer, g)
    return w, cap_used


# ---------------------------------------------------------------- gothic frames
def _pointed_arch(cx, top, w, h, n=30):
    """Outline of a pointed (equilateral gothic) arch window, w wide and h tall with its point at top: two arcs of
    radius w, each centred on the opposite springing point, meeting at the apex, then straight sides down."""
    yb = top + w * 0.866
    pts = [(cx + w / 2, top + h), (cx + w / 2, yb)]
    for k in range(1, n + 1):                                 # right half: arc centred on the left springing point
        a = -math.pi / 3 * k / n
        pts.append((cx - w / 2 + w * math.cos(a), yb + w * math.sin(a)))
    for k in range(1, n + 1):                                 # left half: arc centred on the right springing point
        a = -2 * math.pi / 3 - math.pi / 3 * k / n
        pts.append((cx + w / 2 + w * math.cos(a), yb + w * math.sin(a)))
    pts.append((cx - w / 2, top + h))
    return pts


def gothic_frames(rng, W, H, pal):
    look = rng.choice([("#FFFFFF", "#111111"), ("#0B0B0B", "#D4AF37"), ("#F3EEE3", "#2B2B2B"), ("#14141F", "#C0C0D0")])
    bg, ink = look
    doc = Doc(W, H, bg)
    n = rng.choice([3, 4, 6])
    m = min(W, H)
    for i, (cx, cy, t) in enumerate(_grid(n, W, H)):
        w = t * 0.62
        h = t * 0.9
        top = cy - h / 2
        lw = w * 0.025
        outer = _pointed_arch(cx, top, w, h)
        inner = _pointed_arch(cx, top + w * 0.08, w * 0.84, h - w * 0.08)
        doc.add("Frames", Shape(polygon(outer), stroke=ink, width=lw * 1.6))
        doc.add("Frames", Shape(polygon(inner), stroke=ink, width=lw))
        kind = i % 3
        if kind == 0:                     # two lancets and a rose window
            for sx in (-1, 1):
                doc.add("Tracery", Shape(polygon(_pointed_arch(cx + sx * w * 0.2, top + w * 0.55, w * 0.32, h - w * 0.62)), stroke=ink, width=lw))
            rc = (cx, top + w * 0.38)
            doc.add("Tracery", Shape(circle(*rc, w * 0.16), stroke=ink, width=lw))
            for k in range(6):
                a = math.tau * k / 6
                doc.add("Tracery", Shape(circle(rc[0] + math.cos(a) * w * 0.08, rc[1] + math.sin(a) * w * 0.08, w * 0.06), stroke=ink, width=lw * 0.6))
        elif kind == 1:                   # trefoil and a cross bar
            rc = (cx, top + w * 0.42)
            for k in range(3):
                a = -math.pi / 2 + math.tau * k / 3
                doc.add("Tracery", Shape(circle(rc[0] + math.cos(a) * w * 0.1, rc[1] + math.sin(a) * w * 0.1, w * 0.09), stroke=ink, width=lw))
            doc.add("Tracery", Shape(polygon([(cx, top + w * 0.6), (cx, top + h)], closed=False), stroke=ink, width=lw))
            doc.add("Tracery", Shape(polygon([(cx - w * 0.42, top + h * 0.62), (cx + w * 0.42, top + h * 0.62)], closed=False), stroke=ink, width=lw))
        else:                             # crockets: small leaves along the arch
            for k, (x, y) in enumerate(outer[2:-2:5]):
                doc.add("Tracery", Shape(circle(x, y, w * 0.025), fill=ink))
            doc.add("Tracery", Shape(polygon([(cx, top - w * 0.15), (cx + w * 0.05, top - w * 0.02), (cx - w * 0.05, top - w * 0.02)]), fill=ink))
        doc.add("Frames", Shape(rect(cx - w * 0.6, top + h, w * 1.2, w * 0.08), fill=ink))
    word = "Gold" if ink == "#D4AF37" else "Silver" if ink == "#C0C0D0" else "Black"
    title = (f"Set of {n} Gothic Arch Window Frames with Medieval Tracery, Rose Windows and Trefoils, {word} Ornate Cathedral Borders "
             f"{'on Black Background' if bg in ('#0B0B0B', '#14141F') else 'Isolated on White'}")
    return doc, _info("gothic_frames", "Gothic Arch Window Frames", ["gothic frames", "medieval arch", "cathedral window"],
                      ["gothic", "medieval", "frame", "arch", "window", "cathedral", "church", "tracery", "rose window", "ornate", "border",
                       "dark academia", "fantasy", "vintage", "set", "label"], [ink, bg], bg, title, [f"Set of {n} Gothic Frames", "Gothic Arch Frames"],
                      f"A set of {n} gothic arch window frames.")


# ---------------------------------------------------------------- lace hearts
def _resample(pts, n):
    """n points spaced evenly along a closed outline."""
    seg = [math.hypot(pts[(i + 1) % len(pts)][0] - pts[i][0], pts[(i + 1) % len(pts)][1] - pts[i][1]) for i in range(len(pts))]
    total = sum(seg)
    out, i, acc = [], 0, 0.0
    for k in range(n):
        target = total * k / n
        while acc + seg[i] < target:
            acc += seg[i]
            i += 1
        t = (target - acc) / seg[i] if seg[i] else 0
        a, b = pts[i], pts[(i + 1) % len(pts)]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _heart(cx, cy, r, n=200):
    return [(cx + 16 * math.sin(t) ** 3 * r / 17, cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * r / 17 - r * 0.1)
            for t in [math.tau * i / n for i in range(n)]]


def lace_hearts(rng, W, H, pal):
    bg = rng.choice(["#F7C6D0", "#C9184A", "#FADADD", "#A4133C", "#FFFFFF", "#E0C3FC", "#FFD6C2", "#6D2E46"])
    lace = "#FFFFFF" if bg != "#FFFFFF" else "#F48FB1"
    doc = Doc(W, H, bg)
    n = rng.choice([1, 4, 6])
    cells = [(W / 2, H / 2, min(W, H) * 1.0)] if n == 1 else _grid(n, W, H)
    for (cx, cy, t) in cells:
        r = t * 0.42
        base = _resample(_heart(cx, cy, r, 400), 240)
        mx = sum(p[0] for p in base) / len(base)
        my = sum(p[1] for p in base) / len(base)
        sc = []
        N = len(base)
        for k in range(N):                                   # scalloped outer edge
            x, y = base[k]
            dx, dy = x - mx, y - my
            L = math.hypot(dx, dy) or 1
            amp = r * 0.06 * abs(math.sin(math.pi * 40 * k / N))
            sc.append((x + dx / L * amp, y + dy / L * amp))
        doc.add("Lace", Shape(polygon(sc), fill=lace))
        for ring, f in enumerate((0.9, 0.8)):                 # eyelet holes in two rings
            pts = [(mx + (x - mx) * f, my + (y - my) * f) for x, y in base]
            for k in range(0, len(pts), 6 if ring == 0 else 8):
                doc.add("Lace", Shape(circle(pts[k][0], pts[k][1], r * (0.028 if ring == 0 else 0.02)), fill=bg))
        inner = [(mx + (x - mx) * 0.7, my + (y - my) * 0.7) for x, y in base]
        doc.add("Inner", Shape(polygon(inner), fill=lace, stroke=bg, width=r * 0.012))
        doc.add("Inner", Shape(polygon([(mx + (x - mx) * 0.66, my + (y - my) * 0.66) for x, y in base]), stroke=bg, width=r * 0.006))
    title = (f"{'Set of ' + str(n) + ' ' if n > 1 else ''}Whimsical Lace Heart Frame{'s' if n > 1 else ''} with Scalloped Borders and Eyelet Holes, "
             "Vintage Valentine's Day Doily with Copy Space")
    return doc, _info("lace_hearts", "Lace Heart Frames", ["lace heart", "doily", "valentine frame"],
                      ["lace", "heart", "frame", "doily", "valentine", "love", "scalloped", "vintage", "romantic", "wedding", "border",
                       "copy space", "paper lace", "coquette", "cute", "card"], [bg, lace], bg, title,
                      ["Lace Heart Frames" if n > 1 else "Lace Heart Frame", "Valentine Lace Doily"], "Lace heart frames with scalloped edges.")


# ---------------------------------------------------------------- Y2K windows
def y2k_windows(rng, W, H, pal):
    look = rng.choice([("#F9D5E5", "#FF6FB5", "#B5EAD7", "#6C63FF"), ("#C9E4FF", "#3A86FF", "#FFD6E8", "#FF5DA2"), ("#EDE7F6", "#8E5CFF", "#FFF3B0", "#FF6FB5"),
                       ("#111111", "#C6FF3D", "#FF5DA2", "#6C63FF"),
                       ("#FFE8D6", "#FF7A5C", "#9AD1D4", "#5B5F97"), ("#E3F6F5", "#2EC4B6", "#FFBF69", "#FF5DA2"),
                       ("#F1E3FF", "#B15EFF", "#C6FF3D", "#3A86FF"), ("#1B1035", "#FF5DA2", "#7CF6FF", "#FFE45C")])
    bg, a1, a2, a3 = look
    ink = "#111111"
    doc = Doc(W, H, bg)
    m = min(W, H)
    wins = [("love.exe", "ERROR: too much love", "heart"), ("message", "You've got a new message!", "mail"), ("loading", "Loading dreams...", "bar"),
            ("system", "Are you sure?", "buttons"), ("stars.jpg", "", "stars"), ("music.mp3", "Now playing", "music")]
    rng.shuffle(wins)
    n = rng.choice([4, 6])
    cells = _grid(n, W, H, 0.05)
    boxes = []
    for i in range(n):
        name, msg, kind = wins[i]
        ccx, ccy, t = cells[i]
        cw = (W - min(W, H) * 0.1) / (2 if n == 4 else 3)
        chh = (H - min(W, H) * 0.1) / 2
        w = min(cw * 0.86, chh * 0.86 / 0.62)
        h = w * 0.62
        x = ccx - w / 2 + rng.uniform(-1, 1) * (cw - w) * 0.3
        y = ccy - h / 2 + rng.uniform(-1, 1) * (chh - h) * 0.3
        boxes.append((x - m * 0.02, y - m * 0.02, x + w + m * 0.03, y + h + m * 0.03))
        lw = m * 0.004
        col = [a1, a2, a3][i % 3]
        layer = f"Window {i + 1}"
        doc.add(layer, Shape(rect(x + lw * 3, y + lw * 3, w, h), fill=ink))
        doc.add(layer, Shape(rect(x, y, w, h), fill="#FFFFFF", stroke=ink, width=lw))
        tb = h * 0.14
        doc.add(layer, Shape(rect(x, y, w, tb), fill=col, stroke=ink, width=lw))
        _text(doc, layer, name, x + w * 0.22, y + tb / 2, tb * 0.42, w * 0.4, ink, "montserrat_bold")
        for k, sym in enumerate(("x", "box", "line")):
            bx = x + w - tb * (0.85 + 0.9 * k)
            doc.add(layer, Shape(rect(bx - tb * 0.33, y + tb * 0.17, tb * 0.66, tb * 0.66), fill="#FFFFFF", stroke=ink, width=lw * 0.8))
            if sym == "x":
                doc.add(layer, Shape(polygon([(bx - tb * 0.18, y + tb * 0.32), (bx + tb * 0.18, y + tb * 0.68)], closed=False), stroke=ink, width=lw))
                doc.add(layer, Shape(polygon([(bx + tb * 0.18, y + tb * 0.32), (bx - tb * 0.18, y + tb * 0.68)], closed=False), stroke=ink, width=lw))
            elif sym == "box":
                doc.add(layer, Shape(rect(bx - tb * 0.15, y + tb * 0.35, tb * 0.3, tb * 0.3), stroke=ink, width=lw * 0.8))
            else:
                doc.add(layer, Shape(polygon([(bx - tb * 0.15, y + tb * 0.62), (bx + tb * 0.15, y + tb * 0.62)], closed=False), stroke=ink, width=lw))
        cy = y + tb + (h - tb) * 0.42
        if msg:
            _text(doc, layer, msg, x + w / 2, y + tb + (h - tb) * 0.25, h * 0.07, w * 0.85, ink, "montserrat_bold")
        if kind == "heart":
            pts = _heart(x + w / 2, cy + h * 0.12, h * 0.2, 60)
            doc.add(layer, Shape(polygon(pts), fill=a1, stroke=ink, width=lw))
        elif kind == "bar":
            doc.add(layer, Shape(rect(x + w * 0.1, cy + h * 0.1, w * 0.8, h * 0.12), stroke=ink, width=lw))
            for k in range(int(rng.uniform(5, 11))):
                doc.add(layer, Shape(rect(x + w * 0.11 + k * w * 0.065, cy + h * 0.115, w * 0.055, h * 0.09), fill=col))
        elif kind == "buttons":
            for k, lab in enumerate(("YES", "NO")):
                bx = x + w * (0.3 + 0.4 * k)
                doc.add(layer, Shape(rect(bx - w * 0.14, cy + h * 0.1, w * 0.28, h * 0.14), fill="#FFFFFF", stroke=ink, width=lw))
                _text(doc, layer, lab, bx, cy + h * 0.17, h * 0.06, w * 0.24, ink, "montserrat_bold")
        elif kind == "mail":
            ex, ey, ew, eh = x + w / 2 - w * 0.18, cy + h * 0.02, w * 0.36, h * 0.28
            doc.add(layer, Shape(rect(ex, ey, ew, eh), fill=a2, stroke=ink, width=lw))
            doc.add(layer, Shape(polygon([(ex, ey), (ex + ew / 2, ey + eh * 0.55), (ex + ew, ey)], closed=False), stroke=ink, width=lw))
        elif kind == "stars":
            doc.add(layer, Shape(rect(x + w * 0.06, y + tb + h * 0.06, w * 0.88, h * 0.72), fill=a3))
            for _ in range(8):
                sx, sy = x + w * rng.uniform(0.12, 0.88), y + tb + h * rng.uniform(0.12, 0.72)
                r = h * rng.uniform(0.03, 0.07)
                doc.add(layer, Shape(polygon([(sx, sy - r), (sx + r * 0.2, sy - r * 0.2), (sx + r, sy), (sx + r * 0.2, sy + r * 0.2), (sx, sy + r),
                                              (sx - r * 0.2, sy + r * 0.2), (sx - r, sy), (sx - r * 0.2, sy - r * 0.2)]), fill="#FFFFFF"))
        else:   # music
            for k in range(12):
                bh = h * rng.uniform(0.05, 0.25)
                doc.add(layer, Shape(rect(x + w * 0.15 + k * w * 0.06, cy + h * 0.28 - bh, w * 0.04, bh), fill=col, stroke=ink, width=lw * 0.6))
    # pixel sparkles
    for _ in range(rng.randint(10, 18)):
        x, y, p = rng.uniform(0, W), rng.uniform(0, H), m * 0.008
        if any(b[0] < x < b[2] and b[1] < y < b[3] for b in boxes):
            continue
        for dx, dy in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (-1, 0), (1, 0), (2, 0)):
            doc.add("Pixels", Shape(rect(x + dx * p, y + dy * p, p, p), fill=ink if bg != "#111111" else "#FFFFFF"))
    title = "Y2K Retro Computer Interface Windows Collage with Pop-Up Messages, Error Love Window, Loading Bar and Pixel Sparkles, Nostalgic 2000s UI"
    return doc, _info("y2k_windows", "Y2K Retro Interface Windows", ["y2k interface", "retro windows", "pop-up"],
                      ["y2k", "retro", "interface", "window", "pop up", "computer", "ui", "error", "2000s", "nostalgic", "pixel", "browser",
                       "desktop", "message", "love", "aesthetic", "vaporwave"], [bg, a1, a2], bg, title,
                      ["Y2K Retro Interface Windows", "Retro Computer Pop-Ups"], "Y2K retro computer windows and pop-ups.",
                      kind="background", key="background")


# ---------------------------------------------------------------- torn paper
def _torn_rect(rng, x, y, w, h, rough):
    pts = []
    for side in range(4):
        steps = 26
        for k in range(steps):
            t = k / steps
            if side == 0:
                px, py = x + w * t, y
            elif side == 1:
                px, py = x + w, y + h * t
            elif side == 2:
                px, py = x + w * (1 - t), y + h
            else:
                px, py = x, y + h * (1 - t)
            j = rough * (rng.random() - 0.5)
            if side in (0, 2):
                py += j
            else:
                px += j
            pts.append((px, py))
    return pts


def torn_paper(rng, W, H, pal):
    tone = rng.choice(["bright", "pastel", "kraft"])
    cols = {"bright": ["#FF5DA2", "#3A86FF", "#FFD23F", "#00C2A8", "#FF7A3D", "#8E5CFF"],
            "pastel": ["#FFC8DD", "#BDE0FE", "#FFF3B0", "#CDEAC0", "#E4C1F9", "#FFD6A5"],
            "kraft": ["#D2B48C", "#C4A77D", "#E8D9C0", "#B38B59", "#F2E6D0"]}[tone]
    bg = "#FFFFFF" if rng.random() < 0.6 else "#F2F2F2"
    doc = Doc(W, H, bg)
    n = rng.choice([6, 8, 9])
    for i, (cx, cy, t) in enumerate(_grid(n, W, H)):
        w, h = t * rng.uniform(0.6, 0.85), t * rng.uniform(0.35, 0.75)
        a = rng.uniform(-0.25, 0.25)
        pts = _torn_rect(rng, cx - w / 2, cy - h / 2, w, h, t * 0.03)
        p = polygon(pts).rotate(a, cx, cy)
        doc.add("Paper", Shape(p.translate(t * 0.015, t * 0.02), fill=shade(bg, -0.12)))
        col = cols[i % len(cols)]
        doc.add("Paper", Shape(p, fill=col))
        # a white torn fibre edge along one side
        edge = _torn_rect(rng, cx - w / 2, cy + h / 2 - t * 0.02, w, t * 0.035, t * 0.02)
        doc.add("Paper", Shape(polygon(edge).rotate(a, cx, cy), fill=mix(col, "#FFFFFF", 0.7)))
    word = {"bright": "Bright Colorful", "pastel": "Pastel", "kraft": "Kraft"}[tone]
    title = f"Set of {n} {word} Torn Paper Sheets with Ripped Edges, Paper Scraps for Collage, Scrapbook and Text Notes Isolated on White"
    return doc, _info("torn_paper", f"{word} Torn Paper Pieces", ["torn paper", "ripped edges", "paper scraps"],
                      ["torn paper", "ripped", "paper", "scrap", "piece", "collage", "scrapbook", "note", "sticker", "texture", "edge", "craft",
                       "set", "isolated", tone], cols[:3], bg, title, [f"Set of {n} Torn Paper Pieces", "Torn Paper Collection"],
                      f"A set of {n} torn paper pieces with ripped edges.")


# ---------------------------------------------------------------- CMYK halftone
def cmyk_halftone(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#111111"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    kind = rng.choice(["cmyk", "rainbow"])
    step = m * rng.uniform(0.02, 0.035)
    cx0, cy0 = W * rng.uniform(0.2, 0.8), H * rng.uniform(0.2, 0.8)
    inks = [("#00AEEF", 0.26), ("#EC008C", 1.31), ("#FFF200", 0.0), ("#231F20", 0.79)] if kind == "cmyk" else None
    maxd = math.hypot(W, H) * 0.7
    if kind == "cmyk":
        for k, (col, ang) in enumerate(inks[:3] if bg == "#111111" else inks):
            ca, sa = math.cos(ang), math.sin(ang)
            nx = int(maxd * 2 / step)
            off = (k - 1.5) * step * 0.3
            for i in range(-nx // 2, nx // 2):
                for j in range(-nx // 2, nx // 2):
                    x = W / 2 + (i * ca - j * sa) * step + off
                    y = H / 2 + (i * sa + j * ca) * step + off
                    if -step < x < W + step and -step < y < H + step:
                        d = math.hypot(x - cx0, y - cy0) / maxd
                        r = step * 0.5 * max(0.0, 1 - d * (1.2 + 0.3 * k))
                        if r > step * 0.05:
                            doc.add(f"Ink {k + 1}", Shape(circle(x, y, r), fill=col))
    else:
        hues = ["#FF3B3B", "#FF9F1C", "#FFE45C", "#3BD16F", "#3A86FF", "#8E5CFF", "#FF5DA2"]
        j = 0
        y = -step
        while y < H + step:
            x = -step + (step / 2 if j % 2 else 0)
            band = y / H * (len(hues) - 1)
            col = hues[min(len(hues) - 1, max(0, int(round(band))))]
            while x < W + step:
                r = step * 0.48 * (0.25 + 0.75 * abs(math.sin(x / W * math.pi)))
                doc.add("Dots", Shape(circle(x, y, r), fill=col))
                x += step
            y += step * 0.866
            j += 1
    title = ("CMYK Halftone Dot Pattern Background, Offset Print Rosette with Cyan, Magenta, Yellow and Black Dots, Retro Pop Art Texture"
             if kind == "cmyk" else "Rainbow Gradient Halftone Dots Background, Colorful Pop Art Dot Pattern Texture, Retro Comic Print Effect")
    return doc, _info("cmyk_halftone", "CMYK Halftone Pattern" if kind == "cmyk" else "Rainbow Halftone Dots",
                      ["halftone", "cmyk dots" if kind == "cmyk" else "rainbow dots", "pop art"],
                      ["halftone", "dots", "cmyk", "print", "offset", "pop art", "comic", "retro", "texture", "pattern", "gradient", "rainbow",
                       "background", "risograph", "screen print"], ["#00AEEF", "#EC008C", "#FFF200"], bg, title,
                      ["CMYK Halftone Background", "Halftone Dots Texture"], "Halftone dot pattern background.", kind="background", key="background")


# ---------------------------------------------------------------- marker boxes and doodles
def _wobble(rng, pts, amt):
    return [(x + rng.uniform(-amt, amt), y + rng.uniform(-amt, amt)) for x, y in pts]


def marker_boxes(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#FFF9E6"])
    ink = rng.choice(["#111111", "#111111", "#1D3557"])
    doc = Doc(W, H, bg)
    n = rng.choice([9, 12])
    kinds = ["box", "circle", "speech", "arrow", "underline", "star", "cloud", "double", "scribble", "brackets", "check", "heart"]
    rng.shuffle(kinds)
    for i, (cx, cy, t) in enumerate(_grid(n, W, H)):
        k = kinds[i % len(kinds)]
        s = t * 0.4
        lw = s * 0.05
        if k == "box":
            pts = [(cx - s, cy - s * 0.55), (cx + s, cy - s * 0.6), (cx + s * 1.02, cy + s * 0.55), (cx - s * 0.98, cy + s * 0.58), (cx - s * 1.02, cy - s * 0.45)]
            doc.add("Marks", Shape(smooth_open(_wobble(rng, pts, s * 0.03)), stroke=ink, width=lw, cap="round"))
        elif k == "double":
            for o in (0, s * 0.07):
                pts = [(cx - s + o, cy - s * 0.5), (cx + s, cy - s * 0.55 + o), (cx + s - o, cy + s * 0.5), (cx - s, cy + s * 0.55 - o), (cx - s + o, cy - s * 0.5)]
                doc.add("Marks", Shape(polygon(_wobble(rng, pts, s * 0.02), closed=False), stroke=ink, width=lw * 0.8, cap="round", join="round"))
        elif k == "circle":
            pts = [(cx + math.cos(a) * s * (1 + 0.03 * math.sin(a * 3)), cy + math.sin(a) * s * 0.6) for a in [math.tau * j / 40 * 1.12 for j in range(41)]]
            doc.add("Marks", Shape(smooth_open(pts), stroke=ink, width=lw, cap="round"))
        elif k == "speech":
            pts = [(cx + math.cos(a) * s, cy - s * 0.1 + math.sin(a) * s * 0.55) for a in [math.tau * j / 36 for j in range(36)]]
            doc.add("Marks", Shape(smooth_closed(_wobble(rng, pts, s * 0.015), 0.5), stroke=ink, width=lw))
            doc.add("Marks", Shape(polygon([(cx - s * 0.35, cy + s * 0.38), (cx - s * 0.55, cy + s * 0.8), (cx - s * 0.05, cy + s * 0.43)], closed=False),
                                   stroke=ink, width=lw, join="round"))
        elif k == "arrow":
            pts = [(cx - s, cy + s * 0.3), (cx - s * 0.3, cy - s * 0.2), (cx + s * 0.3, cy + s * 0.15), (cx + s * 0.9, cy - s * 0.3)]
            doc.add("Marks", Shape(smooth_open(pts), stroke=ink, width=lw, cap="round"))
            doc.add("Marks", Shape(polygon([(cx + s * 0.55, cy - s * 0.38), (cx + s * 0.9, cy - s * 0.3), (cx + s * 0.78, cy + s * 0.02)], closed=False),
                                   stroke=ink, width=lw, cap="round", join="round"))
        elif k == "underline":
            for j in range(2):
                yy = cy + j * s * 0.2
                doc.add("Marks", Shape(smooth_open([(cx - s, yy), (cx - s * 0.3, yy - s * 0.06), (cx + s * 0.4, yy + s * 0.03), (cx + s, yy - s * 0.04)]),
                                       stroke=ink, width=lw * (1.2 - 0.4 * j), cap="round"))
        elif k == "star":
            pts = [(cx + math.cos(-math.pi / 2 + math.pi / 5 * j) * (s * 0.8 if j % 2 == 0 else s * 0.35), cy + math.sin(-math.pi / 2 + math.pi / 5 * j) * (s * 0.8 if j % 2 == 0 else s * 0.35))
                   for j in range(11)]
            doc.add("Marks", Shape(polygon(_wobble(rng, pts, s * 0.03), closed=False), stroke=ink, width=lw, join="round", cap="round"))
        elif k == "cloud":
            for (dx, dy, r) in ((-0.5, 0.05, 0.35), (-0.1, -0.2, 0.45), (0.4, -0.05, 0.38), (0.0, 0.25, 0.35)):
                doc.add("Marks", Shape(arc(cx + dx * s, cy + dy * s, r * s, math.pi * 0.8, math.pi * 2.2), stroke=ink, width=lw, cap="round"))
        elif k == "scribble":
            pts = [(cx - s + j * s * 0.1, cy + (s * 0.3 if j % 2 else -s * 0.3) + rng.uniform(-1, 1) * s * 0.05) for j in range(21)]
            doc.add("Marks", Shape(smooth_open(pts), stroke=ink, width=lw * 0.8, cap="round"))
        elif k == "brackets":
            for sx in (-1, 1):
                doc.add("Marks", Shape(polygon([(cx + sx * s * 0.7, cy - s * 0.6), (cx + sx * s, cy - s * 0.6), (cx + sx * s, cy + s * 0.6), (cx + sx * s * 0.7, cy + s * 0.6)],
                                               closed=False), stroke=ink, width=lw, cap="round", join="round"))
        elif k == "check":
            doc.add("Marks", Shape(polygon(_wobble(rng, [(cx - s * 0.6, cy), (cx - s * 0.15, cy + s * 0.45), (cx + s * 0.7, cy - s * 0.5)], s * 0.02), closed=False),
                                   stroke=ink, width=lw * 1.3, cap="round", join="round"))
        else:
            doc.add("Marks", Shape(smooth_closed(_heart(cx, cy, s * 0.75, 24), 0.3), stroke=ink, width=lw))
    title = (f"Set of {n} Hand Drawn Black Marker Text Boxes, Circles, Speech Bubbles, Arrows, Underlines and Doodles, Sketch Frames and Highlights")
    return doc, _info("marker_boxes", "Marker Text Boxes and Doodles", ["marker doodles", "text boxes", "hand drawn frames"],
                      ["hand drawn", "marker", "doodle", "text box", "frame", "circle", "arrow", "underline", "speech bubble", "sketch",
                       "scribble", "highlight", "note", "set", "black", "brush"], [ink], bg, title, [f"Set of {n} Marker Doodle Frames", "Hand Drawn Text Boxes"],
                      f"A set of {n} hand-drawn marker text boxes and doodles.")


# ---------------------------------------------------------------- mechanical drawing
def _gear(cx, cy, r, teeth):
    pts = []
    for k in range(teeth * 4):
        a = math.tau * k / (teeth * 4)
        rr = r if (k % 4) in (1, 2) else r * 0.86
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return pts


def mech_drawing(rng, W, H, pal):
    look = rng.choice([("#FFFFFF", "#111111"), ("#0F3057", "#E8F1FF"), ("#F3EEE3", "#2B2B2B"), ("#0B0B0B", "#3DE6FF"),
                       ("#1B3B2F", "#E6F2E8"), ("#F6F1E7", "#7A2E1F"), ("#20232A", "#F2C14E")])
    bg, ink = look
    doc = Doc(W, H, bg)
    m = min(W, H)
    thin, thick = m * 0.0012, m * 0.003
    for k in range(int(W / (m * 0.05)) + 1):                       # faint grid
        doc.add("Grid", Shape(polygon([(k * m * 0.05, 0), (k * m * 0.05, H)], closed=False), stroke=mix(ink, bg, 0.88), width=thin))
    for k in range(int(H / (m * 0.05)) + 1):
        doc.add("Grid", Shape(polygon([(0, k * m * 0.05), (W, k * m * 0.05)], closed=False), stroke=mix(ink, bg, 0.88), width=thin))
    placed = []
    for _try in range(200):
        if len(placed) >= rng.randint(6, 9):
            break
        r = m * rng.uniform(0.08, 0.24)
        cx, cy = W * rng.uniform(0.08, 0.92), H * rng.uniform(0.1, 0.82)
        if cx - r * 1.3 < 0 or cx + r * 1.3 > W or cy - r * 1.3 < 0 or cy + r * 1.6 > H:
            continue
        if any(math.hypot(cx - px, cy - py) < (r + pr) * 1.3 for px, py, pr in placed):
            continue
        placed.append((cx, cy, r))
        kind = rng.choice(["gear", "rings", "flange", "gear"])
        if kind == "gear":
            doc.add("Parts", Shape(polygon(_gear(cx, cy, r, rng.choice([12, 16, 20, 24]))), stroke=ink, width=thick))
            doc.add("Parts", Shape(circle(cx, cy, r * 0.35), stroke=ink, width=thin * 1.5))
            doc.add("Parts", Shape(circle(cx, cy, r * 0.12), stroke=ink, width=thick))
        elif kind == "rings":
            for f in (1.0, 0.8, 0.45):
                doc.add("Parts", Shape(circle(cx, cy, r * f), stroke=ink, width=thick if f == 1 else thin * 1.5))
        else:
            doc.add("Parts", Shape(circle(cx, cy, r), stroke=ink, width=thick))
            for k in range(6):
                a = math.tau * k / 6
                doc.add("Parts", Shape(circle(cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7, r * 0.09), stroke=ink, width=thin * 1.5))
            doc.add("Parts", Shape(circle(cx, cy, r * 0.35), stroke=ink, width=thick))
        # centre lines and a dimension line
        for (dx, dy) in ((1, 0), (0, 1)):
            doc.add("Lines", Shape(polygon([(cx - dx * r * 1.2, cy - dy * r * 1.2), (cx + dx * r * 1.2, cy + dy * r * 1.2)], closed=False), stroke=ink, width=thin))
        dy = cy + r * 1.35
        doc.add("Lines", Shape(polygon([(cx - r, dy), (cx + r, dy)], closed=False), stroke=ink, width=thin))
        for sx in (-1, 1):
            doc.add("Lines", Shape(polygon([(cx + sx * r, dy), (cx + sx * r * 0.92, dy - r * 0.04), (cx + sx * r * 0.92, dy + r * 0.04)]), fill=ink))
            doc.add("Lines", Shape(polygon([(cx + sx * r, cy), (cx + sx * r, dy + r * 0.06)], closed=False), stroke=ink, width=thin))
        _text(doc, "Labels", f"Ø{int(r / m * 400)}", cx, dy - r * 0.08, r * 0.1, r, ink, "montserrat_bold")
    title = ("Mechanical Engineering Drawing Background with Gears, Circles, Center Lines and Dimension Marks, Technical Blueprint Scheme"
             if bg != "#0F3057" else "Blueprint Engineering Drawing Background with Gears and Dimension Lines, Technical Mechanical Scheme on Blue")
    return doc, _info("mech_drawing", "Mechanical Engineering Drawing", ["engineering drawing", "gears", "blueprint"],
                      ["engineering", "mechanical", "drawing", "blueprint", "technical", "scheme", "gear", "cog", "machine", "industrial",
                       "dimension", "cad", "design", "background", "construction", "precision"], [bg, ink], bg, title,
                      ["Mechanical Engineering Drawing", "Technical Blueprint Background"], "Mechanical engineering drawing with gears.",
                      kind="background", key="background")


# ---------------------------------------------------------------- flame stickers
def _flame_strip(x0, y0, w, h, n, rng):
    """Flames licking right: a rounded base on the left and n long tongues, each with deep troughs between them and
    a tip that curls up a little."""
    band = h / n
    pts = [(x0 + w * 0.08, y0 + h), (x0, y0 + h * 0.75), (x0, y0 + h * 0.25), (x0 + w * 0.08, y0)]
    for k in range(n):                                       # top to bottom
        yt = y0 + band * k
        yc = yt + band * 0.5
        L = w * (0.62 + 0.38 * math.sin(math.pi * (k + 0.5) / n)) * rng.uniform(0.88, 1.05)
        trough = x0 + w * rng.uniform(0.2, 0.3)
        pts += [(trough, yt + band * 0.05), (x0 + L * 0.7, yc - band * 0.35), (x0 + L, yc - band * 0.25), (x0 + L * 0.82, yc + band * 0.05),
                (x0 + L * 0.6, yc + band * 0.3)]
    pts.append((x0 + w * 0.25, y0 + h))
    return pts


def flame_stickers(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#111111"])
    doc = Doc(W, H, bg)
    pool = [("#FF3B00", "#FF9F1C", "#FFE45C"), ("#3A86FF", "#5EE6EB", "#FFFFFF"), ("#8E5CFF", "#FF5DA2", "#FFE45C"), ("#111111", "#555555", "#AAAAAA"),
            ("#E40046", "#FF7A00", "#FFD000"), ("#00B37E", "#9CFF57", "#F4FFB0"), ("#FF2E93", "#FF9BD2", "#FFFFFF"), ("#0057FF", "#8A5BFF", "#E6F0FF"),
            ("#B8860B", "#F2C14E", "#FFF1B8"),
            ("#2ED3B7", "#C6FF3D", "#FFFFFF")]
    others = rng.sample([p for k_, p in enumerate(pool) if k_ != 3], 4)
    sets = others[:3] + [pool[3]] + others[3:]          # the black set stays fourth: on a black ground it's swapped out below
    n = rng.choice([4, 6])
    for i, (cx, cy, t) in enumerate(_grid(n, W, H)):
        c1, c2, c3 = sets[i % len(sets)] if not (bg == "#111111" and i % len(sets) == 3) else sets[0]
        w, h = t * 0.85, t * 0.55
        x0, y0 = cx - w / 2, cy - h / 2
        outline = "#FFFFFF" if bg == "#111111" else "#111111"
        layers = []
        for k, (col, sc) in enumerate(((c1, 1.0), (c2, 0.74), (c3, 0.48))):
            pts = _flame_strip(x0, y0 + h * (1 - sc) / 2, w * sc, h * sc, 4 - k if k < 2 else 2, rng)
            layers.append((smooth_closed(pts, 0.5), col))
        doc.add("Flames", Shape(layers[0][0], fill=outline, stroke=outline, width=t * 0.04, join="round"))
        for p, col in layers:
            doc.add("Flames", Shape(p, fill=col))
    title = f"Set of {n} Fiery Flame Stickers for Racing Cars and Motorcycles, Hot Rod Fire Decals in Red, Blue, Purple and Green"
    return doc, _info("flame_stickers", "Racing Flame Stickers", ["flame stickers", "hot rod flames", "fire decals"],
                      ["flame", "fire", "sticker", "decal", "racing", "hot rod", "car", "motorcycle", "tribal", "burning", "speed", "biker",
                       "tattoo", "set", "vector"], [sets[0][0], sets[1][0]], bg, title, [f"Set of {n} Flame Stickers", "Hot Rod Flame Decals"],
                      f"A set of {n} racing flame stickers.")


# ---------------------------------------------------------------- geometric swatches
def geo_swatches(rng, W, H, pal):
    bg = "#FFFFFF"
    ink = rng.choice(["#111111", "#111111", "#1D3557"])
    doc = Doc(W, H, bg)
    from .clipshape import clip
    n = rng.choice([9, 12, 16])
    kinds = ["dots", "stripes", "diag", "checks", "triangles", "waves", "circles", "plus", "zigzag", "diamonds", "half", "squares", "hex", "arcs", "grid", "chevron"]
    rng.shuffle(kinds)
    for i, (cx, cy, t) in enumerate(_grid(n, W, H, 0.06)):
        s = t * 0.44
        box = rect(cx - s, cy - s, 2 * s, 2 * s)
        k = kinds[i % len(kinds)]
        d = s / rng.choice([3, 4])
        shapes = []
        for j in range(-1, int(2 * s / d) + 2):
            for q in range(-1, int(2 * s / d) + 2):
                x, y = cx - s + q * d, cy - s + j * d
                if k == "dots":
                    shapes.append(Shape(circle(x + d / 2, y + d / 2, d * 0.22), fill=ink))
                elif k == "stripes" and q == 0:
                    shapes.append(Shape(rect(cx - s, y, 2 * s, d * 0.4), fill=ink))
                elif k == "diag" and j == 0:
                    shapes.append(Shape(polygon([(x, cy - s), (x + d * 0.4, cy - s), (x + d * 0.4 + 2 * s, cy + s), (x + 2 * s, cy + s)]), fill=ink))
                elif k == "checks" and (j + q) % 2 == 0:
                    shapes.append(Shape(rect(x, y, d, d), fill=ink))
                elif k == "triangles":
                    shapes.append(Shape(polygon([(x, y + d), (x + d / 2, y), (x + d, y + d)]), fill=ink if (j + q) % 2 else mix(ink, bg, 0.6)))
                elif k == "waves" and q == 0:
                    shapes.append(Shape(smooth_open([(cx - s + kk * d / 2, y + (d * 0.25 if kk % 2 else -d * 0.25)) for kk in range(int(4 * s / d) + 3)]), stroke=ink, width=d * 0.12))
                elif k == "circles":
                    shapes.append(Shape(circle(x + d / 2, y + d / 2, d * 0.4), stroke=ink, width=d * 0.08))
                elif k == "plus":
                    shapes.append(Shape(rect(x + d * 0.42, y + d * 0.2, d * 0.16, d * 0.6), fill=ink))
                    shapes.append(Shape(rect(x + d * 0.2, y + d * 0.42, d * 0.6, d * 0.16), fill=ink))
                elif k == "zigzag" and q == 0:
                    shapes.append(Shape(polygon([(cx - s + kk * d / 2, y + (d * 0.3 if kk % 2 else 0)) for kk in range(int(4 * s / d) + 3)], closed=False), stroke=ink, width=d * 0.12))
                elif k == "diamonds":
                    shapes.append(Shape(polygon([(x + d / 2, y), (x + d, y + d / 2), (x + d / 2, y + d), (x, y + d / 2)]), fill=ink if (j + q) % 2 else bg, stroke=ink, width=d * 0.04))
                elif k == "half":
                    p = Path()
                    p.M(x, y + d)
                    arc(x + d / 2, y + d, d / 2, math.pi, math.tau, path=p, move=False)
                    p.Z()
                    shapes.append(Shape(p, fill=ink))
                elif k == "squares":
                    shapes.append(Shape(rect(x + d * 0.2, y + d * 0.2, d * 0.6, d * 0.6), stroke=ink, width=d * 0.08))
                elif k == "hex":
                    shapes.append(Shape(polygon([(x + d / 2 + math.cos(math.pi / 3 * kk) * d * 0.42, y + d / 2 + math.sin(math.pi / 3 * kk) * d * 0.42) for kk in range(6)]),
                                        stroke=ink, width=d * 0.06))
                elif k == "arcs":
                    shapes.append(Shape(arc(x, y, d * 0.5, 0, math.pi / 2), stroke=ink, width=d * 0.1))
                elif k == "grid" and j == 0:
                    shapes.append(Shape(rect(x, cy - s, d * 0.06, 2 * s), fill=ink))
                    shapes.append(Shape(rect(cx - s, cy - s + q * d, 2 * s, d * 0.06), fill=ink))
                elif k == "chevron" and q == 0:
                    shapes.append(Shape(polygon([(cx - s + kk * d / 2, y + (d * 0.4 if kk % 2 else 0)) for kk in range(int(4 * s / d) + 3)], closed=False), stroke=ink,
                                        width=d * 0.2, join="miter"))
        for sh in clip(shapes, box):
            doc.add("Swatches", sh)
        doc.add("Swatches", Shape(box, stroke=mix(ink, bg, 0.7), width=s * 0.01))
    title = f"Set of {n} Black and White Geometric Seamless Patterns, Simple Monochrome Fabric Prints and Vector Background Collection"
    return doc, _info("geo_swatches", "Black and White Geometric Patterns Set", ["geometric patterns", "monochrome", "seamless swatches"],
                      ["geometric", "seamless", "pattern", "black and white", "monochrome", "swatch", "texture", "fabric", "print", "minimal",
                       "dots", "stripes", "checks", "waves", "set", "collection", "background"], [ink], bg, title,
                      [f"Set of {n} Geometric Patterns", "Monochrome Geometric Patterns"], f"A set of {n} black and white geometric pattern swatches.")
