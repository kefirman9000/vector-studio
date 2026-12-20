"""Megaphones and speech bubbles: a big megaphone with sound waves and a speech bubble, a megaphone icon set, pop-art
comic bubbles on halftone dots, a set of flat chat bubbles and a pop-art megaphone with a comic burst. Words are short
generic ones (WOW, SALE, NEWS...) or none."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, polygon, circle, ellipse, smooth_open, smooth_closed, arc, mix, shade

WORDS_ANN = ["ANNOUNCEMENT", "BIG NEWS", "ATTENTION", "COMING SOON", "SALE", "NEW", "WE ARE HIRING", "DID YOU KNOW?", "JOIN US", "HELLO!"]
WORDS_COMIC = ["WOW!", "BOOM!", "OMG!", "POW!", "ZAP!", "YES!", "COOL!", "BANG!", "OOPS!", "HI!"]
PALS = [["#FF4E50", "#FC913A", "#F9D423", "#1FDDFF", "#4568DC"], ["#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#1D3557"],
        ["#FF006E", "#FB5607", "#FFBE0B", "#3A86FF", "#8338EC"], ["#2EC4B6", "#FF9F1C", "#E71D36", "#011627", "#FDFFFC"],
    ["#F72585", "#7209B7", "#4CC9F0", "#FFD60A", "#3A0CA3"],
    ["#FF5400", "#FF8500", "#FFBD00", "#00B4D8", "#0077B6"],
    ["#06D6A0", "#118AB2", "#EF476F", "#FFD166", "#073B4C"],
    ["#D00000", "#FFBA08", "#3F88C5", "#032B43", "#F8F9FA"]
]


def _rot(pts, x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]


def megaphone(doc, layer, x, y, L, a, body, dark, ink=None, line=False):
    """A megaphone pointing along angle a; (x, y) is the handle end, L its length. Pointing left it is mirrored, not
    turned upside down, so the handle always hangs below."""
    if math.cos(a) < 0:
        flip_a = math.pi - a
        def _rot(pts, x, y, a, _f=flip_a):
            ca, sa = math.cos(_f), math.sin(_f)
            return [(x - (px * ca - py * sa), y + (px * sa + py * ca)) for px, py in pts]
    else:
        _rot = globals()["_rot"]
    w0, w1 = L * 0.16, L * 0.42
    st = dict(stroke=ink, width=L * 0.025, join="round") if ink else {}
    if line:
        body_c, dark_c = None, None
    else:
        body_c, dark_c = body, dark
    def P(pts, col):
        if line:
            doc.add(layer, Shape(polygon(_rot(pts, x, y, a)), stroke=ink, width=L * 0.03, join="round"))
        else:
            doc.add(layer, Shape(polygon(_rot(pts, x, y, a)), fill=col, **st))
    P([(L * 0.05, -w0 * 0.75), (L * 0.22, -w0 * 0.75), (L * 0.22, w0 * 0.75), (L * 0.05, w0 * 0.75)], dark_c)          # back cap
    P([(L * 0.18, w0 * 0.6), (L * 0.3, w0 * 0.6), (L * 0.26, w0 * 2.2), (L * 0.16, w0 * 2.2)], dark_c)                 # handle
    P([(L * 0.2, -w0), (L, -w1), (L, w1), (L * 0.2, w0)], body_c)                                                       # cone
    mouth = [(L + math.cos(t) * L * 0.07, math.sin(t) * w1) for t in [math.tau * i / 30 for i in range(30)]]
    if line:
        doc.add(layer, Shape(smooth_closed(_rot(mouth, x, y, a), 0.6), stroke=ink, width=L * 0.03))
    else:
        doc.add(layer, Shape(smooth_closed(_rot(mouth, x, y, a), 0.6), fill=shade(body, -0.25), **st))
        doc.add(layer, Shape(polygon(_rot([(L * 0.3, -w0 * 1.1), (L * 0.95, -w1 * 0.95), (L * 0.95, -w1 * 0.62), (L * 0.3, -w0 * 0.55)], x, y, a)),
                             fill=mix(body, "#FFFFFF", 0.35)))
    return _rot([(L * 1.1, 0)], x, y, a)[0]


def waves(doc, layer, x, y, a, r0, col, w, n=3):
    for k in range(n):
        r = r0 * (1 + k * 0.45)
        doc.add(layer, Shape(arc(x - math.cos(a) * r0 * 0.2, y - math.sin(a) * r0 * 0.2, r, a - 0.5, a + 0.5), stroke=col, width=w, cap="round"))


def bubble(doc, layer, kind, x, y, w, h, col, ink=None, tail=(1, 1)):
    """A speech bubble centred at x, y of size w x h; tail points toward tail=(sx, sy)."""
    st = dict(stroke=ink, width=min(w, h) * 0.04, join="round") if ink else {}
    tx, ty = tail
    if kind == "round":
        doc.add(layer, Shape(polygon([(x + tx * w * 0.1, y + h * 0.35), (x + tx * w * 0.42, y + h * 0.62), (x + tx * w * 0.26, y + h * 0.28)]), fill=col, **st))
        doc.add(layer, Shape(ellipse(x, y, w / 2, h / 2), fill=col, **st))
        if ink:
            doc.add(layer, Shape(polygon([(x + tx * w * 0.12, y + h * 0.33), (x + tx * w * 0.26, y + h * 0.27), (x + tx * w * 0.17, y + h * 0.4)]), fill=col))
    elif kind == "rect":
        doc.add(layer, Shape(polygon([(x + tx * w * 0.05, y + h * 0.45), (x + tx * w * 0.3, y + h * 0.75), (x + tx * w * 0.25, y + h * 0.45)]), fill=col, **st))
        doc.add(layer, Shape(rounded_rect(x - w / 2, y - h / 2, w, h, min(w, h) * 0.25), fill=col, **st))
        if ink:
            doc.add(layer, Shape(rect(x + tx * w * 0.07 - (0 if tx > 0 else w * 0.17), y + h * 0.42, w * 0.17, h * 0.1), fill=col))
    elif kind == "cloud":                                    # a thought bubble with trailing dots
        pts = [(x + math.cos(t) * w / 2 * (1 + 0.1 * math.cos(9 * t)), y + math.sin(t) * h / 2 * (1 + 0.1 * math.cos(9 * t))) for t in [math.tau * i / 90 for i in range(90)]]
        doc.add(layer, Shape(smooth_closed(pts, 0.6), fill=col, **st))
        for k, r in enumerate((0.09, 0.06)):
            doc.add(layer, Shape(circle(x + tx * w * (0.4 + 0.12 * k), y + h * (0.6 + 0.2 * k), min(w, h) * r), fill=col, **st))
    else:                                                     # burst / shout
        n = 18
        pts = []
        for i in range(n * 2):
            t = math.tau * i / (n * 2)
            f = 1.0 if i % 2 == 0 else 0.74
            pts.append((x + math.cos(t) * w / 2 * f, y + math.sin(t) * h / 2 * f))
        doc.add(layer, Shape(polygon(pts), fill=col, **st))


def _halftone(doc, W, H, col, bg, cx, cy):
    step = min(W, H) * 0.03
    R = math.hypot(W, H)
    for j in range(int(H / step) + 2):
        for i in range(int(W / step) + 2):
            x, y = i * step + (step / 2 if j % 2 else 0), j * step
            f = 1 - math.hypot(x - cx, y - cy) / R
            r = step * 0.48 * max(0.05, f) ** 1.6
            if r > step * 0.04:
                doc.add("Dots", Shape(circle(x, y, r), fill=mix(bg, col, 0.35)))


def announce(rng, W, H, pal):
    from . import fonts
    s = min(W, H)
    cols = list(rng.choice(PALS))
    kind = rng.choice(["hero", "icons", "comic", "bubbles", "pop"])
    ink = "#111111"
    if kind == "hero":                                       # a megaphone, sound waves and a speech bubble
        bg = rng.choice(["#FFFFFF", "#F4F6FB", cols[3], "#FFF4D6"])
        doc = Doc(W, H, bg)
        side = rng.choice([1, -1])
        a = -0.4 if side > 0 else math.pi + 0.4
        x0 = W * (0.1 if side > 0 else 0.9)
        body = cols[0] if cols[0] != bg else cols[1]
        tip = megaphone(doc, "Megaphone", x0, H * 0.8, s * 0.5, a, body, shade(body, -0.35), ink if rng.random() < 0.5 else None)
        waves(doc, "Waves", tip[0], tip[1], a, s * 0.1, cols[2] if bg != cols[2] else cols[1], s * 0.02)
        bx, by = (W * 0.66, H * 0.32) if side > 0 else (W * 0.34, H * 0.32)
        bw, bh = W * 0.4, H * 0.34
        bubble(doc, "Bubble", rng.choice(["round", "rect", "cloud"]), bx, by, bw, bh, "#FFFFFF", ink, tail=(-side, 1))
        if rng.random() < 0.7:
            word = rng.choice(WORDS_ANN)
            for g in fonts.text("bebas", word, bx, by, bh * 0.28, bw * 0.72, ink, keep_case=True)[0]:
                doc.add("Words", g)
            what = f"Megaphone with Speech Bubble, {word.title().replace('?', '')} Announcement"
        else:
            what = "Megaphone with Blank Speech Bubble and Copy Space"
    elif kind == "icons":                                    # megaphone icon set: flat, line, solid, with bubbles
        bg = "#FFFFFF"
        doc = Doc(W, H, bg)
        n_c, n_r = 4, 2
        cw, ch = W / n_c, H / n_r
        cols = [c for c in cols if c not in ("#FDFFFC", "#F1FAEE")] * 2
        for i in range(n_c * n_r):
            cx, cy = (i % n_c + 0.45) * cw, (i // n_c + 0.55) * ch
            L = min(cw, ch) * 0.55
            style = i % 4
            a = -0.3
            x0, y0 = cx - L * 0.5, cy + L * 0.22
            if style == 0:
                tip = megaphone(doc, "Megaphone", x0, y0, L, a, cols[i % 5], shade(cols[i % 5], -0.35))
            elif style == 1:
                tip = megaphone(doc, "Megaphone", x0, y0, L, a, None, None, ink, line=True)
            elif style == 2:
                tip = megaphone(doc, "Megaphone", x0, y0, L, a, ink, shade(ink, 0.3))
            else:
                tip = megaphone(doc, "Megaphone", x0, y0, L, a, cols[(i + 2) % 5], shade(cols[(i + 2) % 5], -0.35), ink)
            if i >= 4:
                waves(doc, "Waves", tip[0], tip[1], a, L * 0.12, ink if style in (1, 2) else cols[(i + 1) % 5], L * 0.03)
            else:
                bubble(doc, "Bubble", "rect", tip[0] + L * 0.18, tip[1] - L * 0.28, L * 0.42, L * 0.28, cols[(i + 3) % 5], ink if style in (1, 3) else None, tail=(-1, 1))
        what = "Set of Megaphone Icons with Speech Bubbles and Sound Waves"
    elif kind == "comic":                                    # pop-art comic bubbles on halftone dots
        bg = rng.choice([cols[2], cols[3], "#FFE14D", "#5CE1FF"])
        doc = Doc(W, H, bg)
        _halftone(doc, W, H, shade(bg, -0.4), bg, W * rng.uniform(0.2, 0.8), H * rng.uniform(0.2, 0.8))
        spots = [(0.22, 0.3), (0.62, 0.26), (0.4, 0.68), (0.8, 0.66)]
        rng.shuffle(spots)
        for i, (u, v) in enumerate(spots):
            k = rng.choice(["burst", "round", "cloud", "burst"])
            bw, bh = W * rng.uniform(0.26, 0.34), H * rng.uniform(0.3, 0.4)
            fill = rng.choice(["#FFFFFF", "#FFE14D", "#FF5A4E", "#5CE1FF"])
            fill = fill if fill != bg else "#FFFFFF"
            bubble(doc, "Bubble", k, W * u + s * 0.012, H * v + s * 0.018, bw, bh, ink, None, tail=(rng.choice([-1, 1]), 1))
            bubble(doc, "Bubble", k, W * u, H * v, bw, bh, fill, ink, tail=(rng.choice([-1, 1]), 1))
            word = rng.choice(WORDS_COMIC)
            for g in fonts.text("shrikhand" if rng.random() < 0.5 else "bebas", word, W * u, H * v, bh * 0.3, bw * 0.62, ink, keep_case=True)[0]:
                doc.add("Words", g)
        what = "Pop Art Comic Speech Bubbles on Halftone Background"
    elif kind == "bubbles":                                  # a set of flat chat bubbles, empty
        bg = rng.choice(["#FFFFFF", "#F4F6FB"])
        doc = Doc(W, H, bg)
        n_c, n_r = 4, 3
        cw, ch = W / n_c, H / n_r
        outline = rng.random() < 0.4
        for i in range(n_c * n_r):
            cx, cy = (i % n_c + 0.5) * cw, (i // n_c + 0.45) * ch
            k = ["round", "rect", "cloud", "burst"][i % 4]
            bw, bh = cw * 0.72, ch * 0.62
            col = cols[i % 5] if cols[i % 5] not in (bg, "#FDFFFC", "#F1FAEE") else cols[(i + 1) % 5]
            bubble(doc, "Bubble", k, cx, cy, bw, bh, "#FFFFFF" if outline else col, ink if outline else None, tail=((-1) ** i, 1))
            if rng.random() < 0.5 and k != "burst":
                for d in range(3):
                    doc.add("Dots", Shape(circle(cx + (d - 1) * bw * 0.16, cy, min(bw, bh) * 0.06), fill=ink if outline else "#FFFFFF"))
        what = "Set of Colorful Speech Bubbles and Chat Message Icons" if not outline else "Set of Outline Speech Bubbles and Chat Icons"
    else:                                                    # pop art megaphone with a comic burst and rays
        bg = rng.choice(["#FFE14D", "#FF5A4E", "#5CE1FF", "#FF90E8"])
        doc = Doc(W, H, bg)
        cx, cy = W * 0.6, H * 0.45
        for k in range(24):                                   # sunburst rays
            t0, t1 = math.tau * k / 24, math.tau * (k + 0.5) / 24
            doc.add("Rays", Shape(polygon([(cx, cy), (cx + math.cos(t0) * W, cy + math.sin(t0) * W), (cx + math.cos(t1) * W, cy + math.sin(t1) * W)]),
                                  fill=mix(bg, "#FFFFFF", 0.25)))
        _halftone(doc, W, H, shade(bg, -0.35), bg, W * 0.1, H * 0.9)
        bubble(doc, "Bubble", "burst", cx + s * 0.015, cy + s * 0.02, W * 0.42, H * 0.6, ink)
        bubble(doc, "Bubble", "burst", cx, cy, W * 0.42, H * 0.6, "#FFFFFF", ink)
        word = rng.choice(WORDS_COMIC + ["SALE!", "NEWS!", "HEY!"])
        for g in fonts.text("shrikhand", word, cx, cy, H * 0.12, W * 0.3, ink, keep_case=True)[0]:
            doc.add("Words", g)
        megaphone(doc, "Megaphone", W * 0.08, H * 0.82, s * 0.55, -0.45, "#FF5A4E" if bg != "#FF5A4E" else "#3A86FF", ink, ink)
        what = "Pop Art Megaphone with Comic Speech Bubble Explosion"
    return doc, {"kind": "background", "style": "announce", "subject": what,
                 "motifs": ["megaphone", "speech bubble", "announcement", "loudspeaker"] + (["pop art", "comic", "halftone"] if kind in ("comic", "pop") else []),
                 "tags": ["megaphone", "loudspeaker", "speech bubble", "announcement", "marketing", "advertising", "promotion", "communication",
                          "news", "attention", "message", "chat", "vector"] + (["pop art", "comic", "halftone", "retro"] if kind in ("comic", "pop") else ["flat", "icon"]),
                 "colors": cols[:3], "bg": doc.background, "size_class": "large_digital"}


STYLES = {"announce": "Megaphones and speech bubbles (hero, icon set, pop-art comic, chat bubbles)"}
GENERATORS = {"announce": announce}
