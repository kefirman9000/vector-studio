"""Retro posters: halftone dot posters, Swiss grid posters, Y2K chrome stars, vaporwave sunset with perspective grid,
and grainy gradient posters. Short generic words as headlines."""
import math

from .core import Doc, Path, rect, circle, ellipse, polygon, star, smooth_closed, smooth_open, shade, mix, luminance
from .brand import Pen, _cols_txt

WORDS = ["GOOD VIBES", "STAY WILD", "NEW WAVE", "SUMMER", "FUTURE", "DREAM ON", "SOUND WAVES", "NIGHT DRIVE", "RETRO",
         "HELLO WORLD", "ELECTRIC", "SUNSET", "FREEDOM", "CREATE", "DAYDREAM", "MOONLIGHT", "OPEN MIND", "HEAT WAVE"]
SUBS = ["LIVE MUSIC NIGHT", "SPRING COLLECTION", "SUMMER FESTIVAL", "VOLUME ONE", "EST 1987", "DESIGN WEEK", "ART EXHIBITION",
        "SEASON TWO", "SOUND SYSTEM", "COLLECTION 2027"]


def _info(style, subj, full, shorts, desc, cols, bg, extra, must):
    return {"kind": "calendar", "style": style, "subject": subj, "motifs": [subj.lower()],
            "tags": ["poster", "retro", "vintage", "design", "print", "cover", "flyer", "aesthetic"] + extra,
            "colors": [bg] + cols, "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc),
            "must": must, "generic_key": "poster"}


def halftone(rng, W, H, pal):
    paper = rng.choice(["#F4ECD8", "#F2E8D5", "#111111", "#FFF4E0"])
    ink = rng.choice(["#E63946", "#1D3557", "#F77F00", "#2A9D8F", "#7209B7"])
    ink2 = rng.choice([c for c in ["#FFB703", "#E63946", "#1D3557", "#06D6A0", "#111111"] if c != ink])
    if luminance(paper) < 0.2:
        ink2 = "#F4ECD8"
    doc = Doc(W, H, paper)
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.06
    shape = rng.choice(["circle", "sun", "wave", "ring", "planet", "spiral", "spiral", "diagonal", "triangle", "burst", "split"])
    top_text = rng.random() < 0.25
    cx, cy = W / 2, H * (0.61 if top_text else 0.42)
    R = s * 0.38
    step = s * rng.choice([0.022, 0.028, 0.034])
    ang = rng.choice([0, math.pi / 4, math.pi / 12])
    ca, sa = math.cos(ang), math.sin(ang)
    square = rng.random() < 0.15 and shape != "spiral"
    dot_r = lambda t: step * 0.5 * (0.15 + 0.85 * t)          # noqa: E731
    def dot(x, y, r, col):
        if square:
            pen(rect(x - r * 0.9, y - r * 0.9, r * 1.8, r * 1.8), fill=col)
        else:
            pen(circle(x, y, r), fill=col)
    def tone(x, y):
        """0..1 dot size at (x, y), or None outside the shape."""
        d = math.hypot(x - cx, y - cy) / R
        if shape == "circle":
            return None if d > 1 else (y - (cy - R)) / (2 * R)
        if shape == "sun":
            return None if d > 1 or (y > cy and int((y - cy) / (R * 0.12)) % 2 == 1) else 1 - d
        if shape == "ring":
            return None if d > 1 or d < 0.45 else 1 - abs(d - 0.72) / 0.28
        if shape == "planet":               # a lit sphere: big dots on the shadow side
            if d > 1:
                return None
            lx, ly = (x - cx) / R + 0.45, (y - cy) / R + 0.45
            return min(1.0, max(0.0, math.hypot(lx, ly) / 1.5))
        if shape == "diagonal":
            if not (m < x < W - m and cy - R * 1.1 < y < cy + R * 1.1):
                return None
            u = ((x - cx) + (y - cy)) / (R * 1.6)
            return None if abs(u) > 1 else 1 - abs(u)
        if shape == "triangle":
            if y > cy + R * 0.8 or y < cy - R:
                return None
            half = (y - (cy - R)) / (1.8 * R) * R * 1.1
            if abs(x - cx) > half:
                return None
            return 1 - (y - (cy - R)) / (1.8 * R)
        if shape == "burst":                # from a corner of the art area
            if not (m < x < W - m and cy - R * 1.1 < y < cy + R * 1.1):
                return None
            dd = math.hypot(x - m, y - (cy + R * 1.1)) / (R * 2.4)
            return None if dd > 1 else 1 - dd
        if shape == "split":                # two dense bands with an empty stripe between them
            if not (m < x < W - m and cy - R * 1.1 < y < cy + R * 1.1):
                return None
            u = ((x - cx) * 0.8 - (y - cy) * 0.5) / R
            return max(0.0, min(1.0, abs(u) * 1.1 - 0.15)) if abs(u) < 1.3 else 1.0
        if not (m < x < W - m and cy - R < y < cy + R):
            return None
        return 0.5 + 0.5 * math.sin((x - m) / (W - 2 * m) * math.pi * 2.2 + (y - cy) / R * 1.5)
    if shape == "spiral":                   # sunflower spiral of dots growing toward one side
        n = int((R / step) ** 2 * 2.6)
        golden = math.pi * (3 - math.sqrt(5))
        gx, gy = rng.uniform(-1, 1), rng.uniform(-1, 1)
        for i in range(n):
            rr = R * math.sqrt((i + 0.5) / n)
            th = i * golden
            x, y = cx + rr * math.cos(th), cy + rr * math.sin(th)
            t = 0.5 + 0.5 * ((x - cx) * gx + (y - cy) * gy) / R / max(0.3, math.hypot(gx, gy))
            pen(circle(x, y, step * 0.55 * (0.12 + 0.88 * max(0.0, min(1.0, t)))), fill=ink)
    else:
        n = int(R * 2.6 / step)
        two = rng.random() < 0.25 and luminance(paper) > 0.2
        layers = [(ink, 0.0)] + ([(ink2, 0.33)] if two else [])
        for col, off in layers:
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    x = cx + (i * ca - j * sa) * step + off * step
                    y = cy + (i * sa + j * ca) * step + off * step
                    t = tone(x, y)
                    if t is None:
                        continue
                    if off:
                        t = 1 - t
                    dot(x, y, dot_r(max(0.0, min(1.0, t))), col)
    word = rng.choice(WORDS)
    if top_text:
        pen(Path().M(m, H * 0.06).L(W - m, H * 0.06), stroke=ink2, width=s * 0.003)
        pen.text(word, W / 2, H * 0.135, s * 0.1, ink2, W - 2 * m, 2.2)
        pen.text(rng.choice(SUBS), W / 2, H * 0.245, s * 0.028, ink if luminance(paper) > 0.2 else "#F4ECD8", W * 0.6, 1.5)
    else:
        pen.text(word, W / 2, H * 0.82, s * 0.1, ink2, W - 2 * m, 2.2)
        pen.text(rng.choice(SUBS), W / 2, H * 0.9, s * 0.028, ink if luminance(paper) > 0.2 else "#F4ECD8", W * 0.6, 1.5)
        pen(Path().M(m, H * 0.94).L(W - m, H * 0.94), stroke=ink2, width=s * 0.003)
    sw = {"circle": "Halftone Circle", "sun": "Halftone Sun", "wave": "Halftone Wave", "ring": "Halftone Ring", "planet": "Halftone Planet",
          "spiral": "Dotted Spiral", "diagonal": "Halftone Diagonal", "triangle": "Halftone Triangle", "burst": "Halftone Burst",
          "split": "Halftone Split"}[shape]
    cn = _cols_txt([ink, paper])
    full = (f"Retro {sw} Poster, {cn} Dot Pattern Design with Bold {word.title()} Headline, Vintage Pop Art Vector Print "
            f"for Flyers, Covers and Wall Art")
    shorts = [f"Retro {sw} Poster with Bold Headline", f"Retro {sw} Poster", "Halftone Poster"]
    desc = f"Retro poster with a {sw.lower()} made of dots in {cn.lower()} and a bold {word.lower()} headline."
    return doc, _info("halftone", "Halftone Poster", full, shorts, desc, [ink, ink2], paper,
                      ["halftone", "dots", "pop art", "dot pattern", "screen print", "comic"], ["halftone", "poster", "retro"])


def swiss(rng, W, H, pal):
    bg = rng.choice(["#F2F0EB", "#FFFFFF", "#EDE8DF"])
    red = rng.choice(["#E3301C", "#FF4F00", "#0047AB", "#111111"])
    blk = "#111111"
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.07
    cols = 6
    gw = (W - 2 * m) / cols
    lay = rng.choice(["circles", "bars", "diagonal", "blocks", "arcs", "stripes", "dotgrid", "rings"])
    if lay == "circles":
        R = gw * rng.uniform(1.6, 2.2)
        pen(circle(m + gw * 2, H * 0.36, R), fill=red)
        pen(circle(m + gw * 4.2, H * 0.36 + R * 0.4, R * 0.62), fill=blk)
        pen(circle(m + gw * 4.2, H * 0.36 + R * 0.4, R * 0.2), fill=bg)
    elif lay == "bars":
        for k in range(cols):
            hh = H * rng.uniform(0.15, 0.5)
            pen(rect(m + gw * k + gw * 0.08, H * 0.62 - hh, gw * 0.84, hh), fill=red if k % 2 == 0 else blk)
    elif lay == "diagonal":
        for k in range(9):
            off = k * s * 0.06
            pen(Path().M(m - s * 0.2 + off, H * 0.6).L(m + s * 0.5 + off, H * 0.08), stroke=red if k % 3 else blk, width=s * 0.022)
        pen(rect(m, H * 0.6, W - 2 * m, s * 0.008), fill=blk)
    elif lay == "blocks":
        for k in range(rng.randint(3, 5)):
            c0, c1_ = sorted(rng.sample(range(cols + 1), 2))
            y0 = H * rng.uniform(0.08, 0.4)
            hh = H * rng.uniform(0.08, 0.25)
            pen(rect(m + gw * c0, y0, gw * max(1, c1_ - c0), min(hh, H * 0.62 - y0)), fill=[red, blk, mix(red, bg, 0.5)][k % 3])
    elif lay == "arcs":          # a 3 x 2 grid of quarter circles, each turned its own way
        cs = gw * 2
        for i in range(3):
            for j in range(2):
                x, y = m + i * cs, H * 0.1 + j * cs
                corner = rng.randrange(4)
                ox, oy = [(x, y), (x + cs, y), (x + cs, y + cs), (x, y + cs)][corner]
                a0 = [0.0, 0.5, 1.0, 1.5][corner] * math.pi
                if rng.random() < 0.35:
                    pen(rect(x, y, cs, cs), fill=mix(red, bg, 0.55))
                pts = [(ox, oy)] + [(ox + cs * math.cos(a0 + q / 20 * math.pi / 2), oy + cs * math.sin(a0 + q / 20 * math.pi / 2)) for q in range(21)]
                pen(polygon(pts), fill=red if (i + j) % 2 == 0 else blk)
    elif lay == "stripes":
        n = rng.randint(6, 10)
        for k in range(n):
            y = H * 0.08 + k * H * 0.5 / n
            pen(rect(m + gw * rng.choice([0, 1, 2]), y, gw * rng.choice([3, 4, 5, 6]), H * 0.5 / n * 0.55), fill=red if k % 3 == 0 else blk)
    elif lay == "dotgrid":
        n = cols
        for i in range(n):
            for j in range(5):
                rr = gw * 0.45 * (0.25 + 0.75 * abs(math.sin(i * 0.7 + j * 0.9)))
                pen(circle(m + gw * (i + 0.5), H * 0.1 + j * gw * 1.0, rr), fill=red if (i + j) % 4 == 0 else blk)
    else:   # concentric rings
        cx_, cy_ = m + gw * 3, H * 0.34
        for k in range(7, 0, -1):
            pen(circle(cx_, cy_, gw * 0.41 * k), fill=red if k % 2 else bg)
        pen(circle(cx_, cy_, gw * 0.25), fill=blk)
    for k in range(cols + 1):                              # thin grid lines
        pen(Path().M(m + gw * k, m).L(m + gw * k, H - m), stroke=mix(blk, bg, 0.88), width=s * 0.0012)
    big = str(rng.randint(10, 99)) if rng.random() < 0.5 else rng.choice(["NO 7", "VOL 3", "1968", "2027"])
    pen.text(big, m + gw * 1.35, H * 0.73, s * 0.13, blk, gw * 2.5, 2.2)
    word = rng.choice(WORDS)
    pen.text(word, m + gw * 4.5, H * 0.71, s * 0.04, blk, gw * 2.8, 1.8)
    pen.text(rng.choice(SUBS), m + gw * 4.5, H * 0.75, s * 0.022, red, gw * 2.8, 1.4)
    for k in range(4):
        ww = gw * (2.6 - 0.4 * (k % 2))
        pen(rect(m + gw * 3.1, H * 0.8 + k * s * 0.022, ww, s * 0.006), fill=mix(blk, bg, 0.6))
    pen(rect(m, H - m - s * 0.012, W - 2 * m, s * 0.004), fill=blk)
    lname = {"circles": "Circles", "bars": "Bars", "diagonal": "Diagonal Lines", "blocks": "Color Blocks", "arcs": "Quarter Circles",
             "stripes": "Stripes", "dotgrid": "Dot Grid", "rings": "Concentric Rings"}[lay]
    full = (f"Swiss Style Poster with {lname}, Minimal International Typographic "
            f"Grid Layout in {_cols_txt([red, bg])}, Modernist Vector Design for Exhibitions and Events")
    shorts = ["Swiss Style Grid Poster", "Swiss Style Poster", "Modernist Poster"]
    desc = f"Swiss style modernist poster on a six-column grid with {lname.lower()}, a large number and the headline {word.lower()}."
    return doc, _info("swiss", "Swiss Style Poster", full, shorts, desc, [red, blk], bg,
                      ["swiss style", "bauhaus", "modernist", "grid", "typographic", "minimal", "geometric", "mid century"],
                      ["swiss style", "poster", "modernist"])


def y2k(rng, W, H, pal):
    dark = rng.random() < 0.5
    bg = rng.choice(["#0B0B14", "#14002B", "#001A33"]) if dark else rng.choice(["#E8E4FF", "#FFE4F2", "#DFF6FF"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    chrome = ["#FFFFFF", "#D9DEE7", "#A9B1C2", "#6E7891", "#C9D2E3", "#F4F6FA", "#8C96AE"]
    tint = rng.choice(["#B8F2FF", "#FFC2F0", "#D4C2FF", "#C2FFD8"])
    # wireframe globe
    gx, gy, gr = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.35, 0.55), s * 0.34
    lc = mix(tint, bg, 0.5)
    pen(circle(gx, gy, gr), stroke=lc, width=s * 0.002)
    for k in range(1, 6):
        pen(ellipse(gx, gy, gr * k / 6, gr), stroke=lc, width=s * 0.0015)
        yy = gy - gr + 2 * gr * k / 6
        hw = math.sqrt(max(0.0, gr * gr - (yy - gy) ** 2))
        pen(ellipse(gx, yy, hw, hw * 0.12), stroke=lc, width=s * 0.0015)
    stars = []
    for _ in range(rng.randint(5, 8)):
        for _t in range(40):
            x, y, r = rng.uniform(W * 0.1, W * 0.9), rng.uniform(H * 0.08, H * 0.75), s * rng.uniform(0.04, 0.13)
            if all(math.hypot(x - a, y - b) > (r + c) * 0.9 for a, b, c in stars):
                stars.append((x, y, r))
                break
    for x, y, r in stars:
        pts = rng.choice([4, 4, 8])
        for k in range(7):                                 # nested stars as chrome bands
            f = 1 - k * 0.13
            pen(star(x, y, r * f, r * f * (0.18 if pts == 4 else 0.4), pts), fill=mix(chrome[k % len(chrome)], tint, 0.2 if k % 2 else 0.0))
        pen(star(x - r * 0.08, y - r * 0.08, r * 0.25, r * 0.05, 4), fill="#FFFFFF")
    word = rng.choice(WORDS)
    tc = "#FFFFFF" if dark else "#1A1A2E"
    for k, dy in enumerate((0.006, 0.003, 0.0)):
        pen.text(word, W / 2 + s * dy, H * 0.84 + s * dy, s * 0.1, [tint, mix(tint, "#000000", 0.3), tc][k], W * 0.86, 2.3)
    pen.text(rng.choice(SUBS), W / 2, H * 0.92, s * 0.026, tc, W * 0.6, 1.4)
    full = (f"Y2K Chrome Stars Poster with Wireframe Globe, {'Dark' if dark else 'Pastel'} Futuristic 2000s Aesthetic Design "
            f"with Metallic Sparkles and {word.title()} Headline, Vector Print")
    shorts = ["Y2K Chrome Stars Poster with Wireframe Globe", "Y2K Chrome Poster", "Y2K Poster"]
    desc = f"Y2K aesthetic poster with chrome sparkle stars, a wireframe globe and the headline {word.lower()}."
    return doc, _info("y2k", "Y2K Chrome Poster", full, shorts, desc, chrome[:3] + [tint], bg,
                      ["y2k", "chrome", "metallic", "2000s", "futuristic", "sparkle", "stars", "cyber", "wireframe"],
                      ["y2k", "chrome", "poster"])


def vaporwave(rng, W, H, pal):
    top, bot = rng.choice([("#120136", "#FF2E97"), ("#0D0221", "#FF6B35"), ("#1A0B3D", "#F72585"), ("#03001C", "#00F0FF")])
    doc = Doc(W, H, top)
    pen = Pen(doc)
    s = min(W, H)
    hz = H * 0.6
    n = 40
    for k in range(n):                                     # sky gradient bands
        y0 = hz * k / n
        pen(rect(0, y0, W, hz / n + 1), fill=mix(top, bot, (k / n) ** 1.6))
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, hz * 0.6)
        pen(circle(x, y, s * rng.uniform(0.0008, 0.0025)), fill="#FFFFFF")
    sun_r = s * 0.27
    sc0, sc1 = rng.choice([("#FFE45E", "#FF2E97"), ("#FFD166", "#F72585"), ("#FDF500", "#FF5F1F")])
    nb = 96
    for k in range(nb):
        y0 = hz - sun_r * 2 + k * sun_r * 2 / nb
        if y0 >= hz:
            break
        if y0 > hz - sun_r * 0.9 and (k // 4) % 2 == 1:   # slits in the lower half
            continue
        hy = (y0 + sun_r / nb) - (hz - sun_r)
        half = math.sqrt(max(0.0, sun_r * sun_r - hy * hy))
        pen(rect(W / 2 - half, y0, 2 * half, sun_r * 2 / nb + 0.6), fill=mix(sc0, sc1, k / nb))
    # wireframe mountains
    mc = "#2B0F54"
    for side in (-1, 1):
        pts = [(W / 2 + side * W * 0.18, hz)]
        x = W / 2 + side * W * 0.18
        while abs(x - W / 2) < W * 0.62:
            x += side * W * rng.uniform(0.05, 0.1)
            pts.append((x, hz - H * rng.uniform(0.05, 0.16)))
        pts.append((W / 2 + side * W * 0.65, hz))
        pen(polygon(pts), fill=mc)
        pen(polygon(pts), stroke=bot, width=s * 0.002)
    pen(rect(0, hz, W, H - hz), fill="#0B0221")
    gc = rng.choice(["#FF2E97", "#00F0FF", "#B967FF"])
    for k in range(-14, 15):                               # floor grid in perspective
        pen(Path().M(W / 2 + k * W * 0.012, hz).L(W / 2 + k * W * 0.2, H), stroke=gc, width=s * 0.002)
    y = hz
    gap = (H - hz) * 0.02
    while y < H:
        pen(Path().M(0, y).L(W, y), stroke=gc, width=s * 0.002)
        gap *= 1.35
        y += gap
    if rng.random() < 0.7:                                 # palm silhouettes
        for side in (-1, 1):
            px, py = W / 2 + side * W * 0.38, hz + (H - hz) * 0.2
            pen(smooth_open([(px, py), (px - side * W * 0.02, py - H * 0.2), (px + side * W * 0.01, py - H * 0.38)]), stroke="#0B0221", width=s * 0.012)
            tx, ty = px + side * W * 0.01, py - H * 0.38
            for a in (-2.8, -2.2, -1.6, -1.0, -0.4, 0.2):
                L = s * 0.13
                pen(smooth_open([(tx, ty), (tx + L * 0.55 * math.cos(a), ty + L * 0.55 * math.sin(a) - L * 0.1),
                                 (tx + L * math.cos(a), ty + L * math.sin(a) + L * 0.2)]), stroke="#0B0221", width=s * 0.01)
    word = rng.choice(WORDS)
    pen.text(word, W / 2, H * 0.14, s * 0.085, "#FFFFFF", W * 0.85, 2.0)
    full = (f"Vaporwave Sunset Poster with Neon Perspective Grid, Retro 80s Synthwave Sun, Mountains and Palm Trees, "
            f"{word.title()} Headline, Vector Background for Music Covers and Flyers")
    shorts = ["Vaporwave Sunset Poster with Neon Grid", "Vaporwave Sunset Poster", "Synthwave Poster"]
    desc = f"80s synthwave poster: a striped neon sun over wireframe mountains, a perspective grid floor and the headline {word.lower()}."
    return doc, _info("vaporwave", "Vaporwave Poster", full, shorts, desc, [bot, sc0, gc], top,
                      ["vaporwave", "synthwave", "80s", "retrowave", "neon", "sunset", "grid", "outrun", "palm trees", "cyberpunk"],
                      ["vaporwave", "synthwave", "poster"])


def grainy(rng, W, H, pal):
    cols = pal.pick(rng, 3)
    bg = mix(pal.bg, cols[0], 0.2)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    blobs = [(rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.8) * H, s * rng.uniform(0.35, 0.6), cols[k % len(cols)]) for k in range(4)]
    for x, y, r, c in blobs:                               # soft blobs: stacked circles fading out
        for k in range(44):
            f = 1 - k / 44
            pen(circle(x, y, r * f), fill=mix(c, bg, 0.985 - 0.95 * (k / 44) ** 0.6))
    for _ in range(int(3200 * (W * H) / (4800 * 3400))):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        light = rng.random() < 0.5
        pen(circle(x, y, s * rng.uniform(0.0005, 0.0014)), fill="#FFFFFF" if light else "#000000")
    word = rng.choice(WORDS)
    tc = "#FFFFFF" if luminance(bg) < 0.45 else "#151515"
    pen.text(word, W / 2, H * 0.5, s * 0.11, tc, W * 0.8, 1.6)
    pen.text(rng.choice(SUBS), W / 2, H * 0.58, s * 0.026, tc, W * 0.6, 1.3)
    cn = _cols_txt(cols[:2])
    full = (f"Grainy Gradient Poster, {cn} Soft Blurred Blobs with Noise Texture and {word.title()} Headline, Modern Aesthetic "
            f"Vector Background for Covers and Social Media")
    shorts = ["Grainy Gradient Poster with Noise Texture", "Grainy Gradient Poster", "Gradient Poster"]
    desc = f"Modern grainy gradient poster with soft {cn.lower()} blobs, a noise texture and the headline {word.lower()}."
    return doc, _info("grainy", "Grainy Gradient Poster", full, shorts, desc, cols, bg,
                      ["gradient", "grainy", "noise", "blur", "mesh gradient", "soft", "aura", "modern", "minimal"],
                      ["gradient", "poster", "grainy"])


STYLES = {"halftone": "Halftone dot poster", "swiss": "Swiss grid poster", "y2k": "Y2K chrome stars", "vaporwave": "Vaporwave sunset",
          "grainy": "Grainy gradient"}
GENERATORS = {"halftone": halftone, "swiss": swiss, "y2k": y2k, "vaporwave": vaporwave, "grainy": grainy}
