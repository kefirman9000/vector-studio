"""Retro posters: halftone dot posters, Swiss grid posters, Y2K chrome stars, vaporwave sunset with perspective grid,
and grainy gradient posters. Short generic words as headlines."""
import math

from . import anim as _A

from .core import Doc, Path, rect, circle, ellipse, polygon, star, smooth_closed, smooth_open, shade, mix, luminance, contrast, smooth_area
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
        pen(rect(0, y0, W, hz - y0 + 1), fill=mix(top, bot, (k / n) ** 1.6))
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
    g0, rr = (H - hz) * 0.02, 1.35
    if _A.t() is None:
        y = hz
        gap = g0
        while y < H:
            pen(Path().M(0, y).L(W, y), stroke=gc, width=s * 0.002)
            gap *= rr
            y += gap
    else:                                                  # videos: the floor glides towards you, line by line
        ph_ = _A.frac(_A.per_loop(0.9))
        m = 0
        while True:
            q = m - 1 + ph_
            y = hz + g0 * rr * (rr ** q - 1) / (rr - 1)
            if y >= H:
                break
            if y >= hz:
                pen(Path().M(0, y).L(W, y), stroke=gc, width=s * 0.002)
            m += 1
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


GRAINY_SETS = [  # background, three blob colours: vivid aura gradients
    ("#FDE7E4", ["#FF6B6B", "#FFB347", "#C77DFF"]), ("#E8ECFF", ["#5B7CFA", "#B388FF", "#FF9AA2"]),
    ("#FFF1E6", ["#FF7B54", "#FFB26B", "#FFD56F"]), ("#E9FFF7", ["#2EC4B6", "#A0E7E5", "#B4A7F5"]),
    ("#1A1033", ["#7B2CBF", "#FF4D6D", "#4CC9F0"]), ("#0E1726", ["#3A86FF", "#8338EC", "#FF006E"]),
    ("#FFF5F9", ["#FF8FAB", "#FFC2D1", "#A2D2FF"]), ("#F4F0FF", ["#9D4EDD", "#F72585", "#FFBE0B"]),
]


def grainy(rng, W, H, pal):
    if rng.random() < 0.75:                                # curated vivid aura colours most of the time
        bg, cols = rng.choice(GRAINY_SETS)
        cols = cols[:]
        rng.shuffle(cols)
    else:
        cols = pal.pick(rng, 3)
        bg = mix(pal.bg, cols[0], 0.2)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    blobs = [(rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.8) * H, s * rng.uniform(0.45, 0.75), cols[k % len(cols)]) for k in range(4)]
    drawn = []

    def colour_at(px, py):
        """The colour already painted at a point (background, then each blob drawn so far)."""
        col = bg
        for (x0, y0, r0, rings) in drawn:
            d = math.hypot(px - x0, py - y0)
            if d < r0:
                col = rings[min(len(rings) - 1, int((1 - d / r0) * len(rings)))]
        return col
    for x, y, r, c in blobs:                               # soft blobs: stacked circles fading into what is under them
        rings = []
        for k in range(44):
            f = 1 - k / 44
            ra = r * (f - 0.5 / 44)
            under = [colour_at(x + math.cos(a) * ra, y + math.sin(a) * ra) for a in [i * math.tau / 12 for i in range(12)]]
            from .core import hex_to_rgb, rgb_to_hex
            rgb = [sum(hex_to_rgb(u)[i] for u in under) / len(under) for i in range(3)]
            u_avg = rgb_to_hex(tuple(int(round(v)) for v in rgb))
            col = mix(c, u_avg, 0.985 - 0.95 * (k / 44) ** 0.6)
            rings.append(col)
        for k, col in enumerate(rings):
            pen(circle(x, y, r * (1 - k / 44)), fill=col)
        drawn.append((x, y, r, rings))
    for _ in range(int(3200 * (W * H) / (4800 * 3400))):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        light = rng.random() < 0.5
        pen(circle(x, y, s * rng.uniform(0.0005, 0.0014)), fill="#FFFFFF" if light else "#000000")
    word = rng.choice(WORDS)
    behind = [colour_at(W * fx, H * fy) for fx in (0.3, 0.5, 0.7) for fy in (0.48, 0.52, 0.58)]   # what is behind the text
    tc = "#FFFFFF" if sum(luminance(c) for c in behind) / len(behind) < 0.5 else "#151515"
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


# ------------------------------------------------------------------ event posters with made-up acts
_BAND_ADJ = ["Velvet", "Neon", "Paper", "Golden", "Silver", "Midnight", "Electric", "Lunar", "Wild", "Crystal", "Hollow", "Static",
             "Copper", "Violet", "Northern", "Lazy", "Atomic", "Cosmic", "Wandering", "Quiet", "Saffron", "Tidal", "Amber", "Polar",
             "Feral", "Hazy", "Rusty", "Sleepy", "Glass", "Marble"]
_BAND_NOUN = ["Owls", "Harbor", "Satellites", "Tigers", "Echoes", "Lanterns", "Rivers", "Foxes", "Comets", "Machines", "Gardens",
              "Parade", "Ghosts", "Pilots", "Waves", "Horses", "Mirrors", "Dunes", "Signals", "Orchard", "Moths", "Canyons",
              "Lagoon", "Arcade", "Meadows", "Engines", "Herons", "Cassettes", "Valleys", "Sirens"]
_FEST = ["Sunwave", "Echo Fields", "Golden Hour", "Night Bloom", "Wildwood", "Riverside Sound", "Neon Valley", "Moon Harbor",
         "Summer Static", "Dune Days", "High Tide", "Lantern Lights", "Northern Lights", "Velvet Sky"]
_MONTHS = ["JUNE", "JULY", "AUGUST", "SEPTEMBER", "MAY", "OCTOBER"]
_VENUES = ["THE RIVERSIDE ARENA", "CITY PARK GROUNDS", "THE OLD MILL", "HARBOR STAGE", "THE GRAND HALL", "WAREHOUSE 9",
           "SUNSET BEACH", "THE ROUNDHOUSE STAGE", "MAIN SQUARE", "THE VELVET ROOM"]


def _band(rng, used):
    """A made-up act name (never a real band on purpose)."""
    for _ in range(40):
        k = rng.random()
        if k < 0.35:
            n = f"THE {rng.choice(_BAND_ADJ)} {rng.choice(_BAND_NOUN)}"
        elif k < 0.7:
            n = f"{rng.choice(_BAND_ADJ)} {rng.choice(_BAND_NOUN)}"
        elif k < 0.85:
            n = f"{rng.choice(_BAND_NOUN)} & {rng.choice(_BAND_NOUN)}"
        else:
            n = f"{rng.choice(_BAND_ADJ)} {rng.choice(_BAND_ADJ)}"
        n = n.upper()
        if n not in used and len(n) <= 22:
            used.add(n)
            return n
    return "THE " + rng.choice(_BAND_NOUN).upper()


def _measure(t, h, role):
    from . import lettering as Lt
    return Lt.text(t, 0, 0, h, None, "#000000", 1.6, role=role)[1]


def _row(pen, names, cx, cy, h, col, sep_col, maxw, role="body"):
    """Names in one centered line with small dots between them, shrunk together to fit maxw."""
    ws = [_measure(n, h, role) for n in names]
    gap = h * 1.6
    tot = sum(ws) + gap * (len(names) - 1)
    k = min(1.0, maxw / tot) if tot else 1.0
    x = cx - tot * k / 2
    for i, (n, w) in enumerate(zip(names, ws)):
        pen.text(n, x + w * k / 2, cy, h * k, col, w * k * 1.02, 1.6, role=role)
        x += w * k
        if i < len(names) - 1:
            pen(circle(x + gap * k / 2, cy, h * k * 0.13), fill=sep_col)
            x += gap * k


def _poster_art(pen, rng, kind, W, H, x0, y0, x1, y1, cols, bg):
    """The picture on an event poster, inside (x0, y0)-(x1, y1)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = x1 - x0, y1 - y0
    a, b, c = cols
    if kind == "sunset":                  # a striped setting sun over the horizon
        R = min(w, h) * 0.48
        hy = cy + R * 0.35
        pen(circle(cx, hy, R), fill=a)
        n = 6
        for k in range(n):
            yy = hy - R * 0.05 + k * R * 0.22
            pen(rect(cx - R * 1.1, yy, R * 2.2, R * 0.06 + k * R * 0.02), fill=bg)
        pen(rect(x0 - W, hy + R * 0.02, w + 2 * W, R * 1.5), fill=bg)
        for k in range(4):
            pen(rect(cx - R * (1.3 - k * 0.15), hy + R * 0.12 + k * R * 0.13, R * 2 * (1.3 - k * 0.15), R * 0.05), fill=b)
    elif kind == "rainbow":               # nested arcs
        R = min(w / 2, h) * 0.95
        base = y1
        cl = [a, b, c, mix(a, b, 0.5), bg]
        for k in range(5):
            r = R * (1 - k * 0.17)
            pts = [(cx + r * math.cos(math.pi + q / 40 * math.pi), base + r * math.sin(math.pi + q / 40 * math.pi)) for q in range(41)]
            pen(polygon(pts), fill=cl[k])
    elif kind == "rays":
        n = rng.choice([16, 20, 24])
        R = math.hypot(w, h)
        ox, oy = cx, y1
        for k in range(n):
            if k % 2:
                continue
            a0, a1 = math.pi + k * math.pi / n, math.pi + (k + 1) * math.pi / n
            pen(polygon([(ox, oy), (ox + R * math.cos(a0), oy + R * math.sin(a0)), (ox + R * math.cos(a1), oy + R * math.sin(a1))]), fill=mix(a, bg, 0.55))
        pen(circle(ox, oy, min(w, h) * 0.32), fill=a)
        pen(circle(ox, oy, min(w, h) * 0.22), fill=b)
        pen(rect(x0 - W, oy, w + 2 * W, H), fill=bg)        # only the half above the line shows
    elif kind == "halftone":
        R = min(w, h) * 0.48
        step = R / 14
        n = 16
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                x, y = cx + i * step, cy + j * step
                d = math.hypot(x - cx, y - cy) / R
                if d <= 1:
                    pen(circle(x, y, step * 0.5 * (0.15 + 0.85 * (1 - (y - cy + R) / (2 * R)))), fill=a)
    elif kind == "mountains":
        pen(circle(cx + w * 0.18, y0 + h * 0.35, min(w, h) * 0.16), fill=c)
        for k, col in enumerate([mix(a, bg, 0.5), a, b]):
            pts = [(x0 - w * 0.1, y1)]
            nn = 5 + k
            for i in range(nn + 1):
                pts.append((x0 - w * 0.1 + (w * 1.2) * i / nn, y1 - h * (0.25 + 0.15 * k) * rng.uniform(0.6, 1.0) * (1.2 if i % 2 else 0.6)))
            pts.append((x1 + w * 0.1, y1))
            pen(polygon(pts), fill=col)
    else:   # waves: stacked wavy bands
        for k in range(6):
            col = [a, b, c][k % 3]
            yy = y0 + h * (0.2 + k * 0.14)
            pts = [(x0 - w * 0.1 + w * 1.2 * q / 40, yy + h * 0.06 * math.sin(q / 40 * math.pi * 3 + k)) for q in range(41)]
            pen(smooth_area(pts, [(x1 + w * 0.1, y1), (x0 - w * 0.1, y1)]), fill=col)


def _event_colors(rng, pal):
    looks = [("#1B1B3A", ["#FF6B6B", "#FFD166", "#06D6A0"], "#FFF4E0"), ("#F4ECD8", ["#E63946", "#F4A261", "#2A9D8F"], "#1D3557"),
             ("#0B0B14", ["#FF2E88", "#7B2FF7", "#00E5FF"], "#F5F5F5"), ("#FFF1E0", ["#FF7B54", "#FFB26B", "#939B62"], "#3D2B1F"),
             ("#13315C", ["#F4D35E", "#EE964B", "#F95738"], "#FAF0CA"), ("#2B2D42", ["#EF233C", "#EDF2F4", "#8D99AE"], "#EDF2F4"),
             ("#FDF6EC", ["#264653", "#E9C46A", "#E76F51"], "#264653"), ("#101820", ["#FEE715", "#F97316", "#FB7185"], "#FEE715")]
    if pal.colors and rng.random() < 0.3:
        cs = sorted(pal.colors, key=luminance)
        bg = shade(cs[0], -0.5) if luminance(cs[0]) < 0.4 else mix(cs[-1], "#FFFFFF", 0.8)
        ink = "#F5F5F5" if luminance(bg) < 0.35 else "#1F1F1F"
        return bg, (cs + cs)[:3], ink
    return rng.choice(looks)


def lineup(rng, W, H, pal):
    """A music festival lineup poster: picture on top, festival name and dates, three headliners, then rows of
    smaller made-up acts with dots between them, and the venue at the bottom."""
    bg, cols, ink = _event_colors(rng, pal)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.07
    used = set()
    art = rng.choice(["sunset", "rainbow", "rays", "halftone", "mountains", "waves"])
    art_bottom = H * rng.uniform(0.36, 0.44)
    _poster_art(pen, rng, art, W, H, m, m * 0.8, W - m, art_bottom, cols, bg)
    fest = rng.choice(_FEST).upper()
    suffix = rng.choice(["FESTIVAL", "FEST", "MUSIC FESTIVAL", "SOUND FESTIVAL"])
    y = art_bottom + s * 0.07
    pen.text(fest, W / 2, y, s * 0.085, cols[0] if contrast(cols[0], bg) > 2 else ink, W - 2 * m, 2.2, role="heading")
    y += s * 0.088
    pen.text(suffix, W / 2, y, s * 0.03, ink, W * 0.6, 1.6, role="body")
    month, d0 = rng.choice(_MONTHS), rng.randint(3, 24)
    y += s * 0.05
    pen.text(f"{month} {d0} - {d0 + rng.randint(1, 3)} 2027", W / 2, y, s * 0.026, cols[1] if contrast(cols[1], bg) > 2 else ink, W * 0.7, 1.6, role="body")
    y += s * 0.035
    pen(rect(W / 2 - s * 0.15, y, s * 0.3, s * 0.004), fill=ink)
    y += s * 0.06
    heads = [_band(rng, used) for _ in range(3)]
    hc = ink
    if rng.random() < 0.5:                     # headliners stacked, one per line
        for k, n in enumerate(heads):
            pen.text(n, W / 2, y, s * (0.052 if k == 0 else 0.042), hc, W - 2 * m, 2.0, role="heading")
            y += s * (0.07 if k == 0 else 0.06)
    else:
        _row(pen, heads, W / 2, y, s * 0.045, hc, cols[0], W - 2 * m, role="heading")
        y += s * 0.075
    rows_left = max(1, int((H - m * 2.2 - y) / (s * 0.05)))
    for r_ in range(min(rows_left, rng.randint(2, 4))):
        names = [_band(rng, used) for _ in range(rng.randint(3, 4))]
        _row(pen, names, W / 2, y, s * (0.028 - r_ * 0.002), ink if r_ == 0 else mix(ink, bg, 0.2), cols[r_ % 3], W - 2 * m)
        y += s * 0.05
    pen.text(rng.choice(_VENUES), W / 2, H - m * 1.25, s * 0.024, cols[2] if contrast(cols[2], bg) > 2 else ink, W * 0.8, 1.6, role="body")
    pen.text(rng.choice(["TICKETS ON SALE NOW", "EARLY BIRD TICKETS AVAILABLE", "ALL AGES WELCOME", "CAMPING AND DAY PASSES"]),
             W / 2, H - m * 0.75, s * 0.016, mix(ink, bg, 0.3), W * 0.8, 1.4, role="body")
    cn = _cols_txt([cols[0], bg])
    full = (f"Music Festival Lineup Poster, {fest.title()} {suffix.title()} with Band Names and Dates, {cn} Retro Event Flyer "
            f"Vector Template for Concerts and Summer Festivals")
    shorts = ["Music Festival Lineup Poster", "Festival Lineup Poster", "Festival Poster"]
    desc = f"Music festival lineup poster with a {art} picture, festival name, dates, headliners and rows of band names (all made up)."
    return doc, _info("lineup", "Festival Lineup Poster", full, shorts, desc, cols, bg,
                      ["festival", "lineup", "music festival", "concert", "band names", "event flyer", "live music", "summer festival", "gig"],
                      ["festival poster", "lineup", "music"])


def gig(rng, W, H, pal):
    """A gig poster for one made-up band: big band name, special guests, date, venue and door times, over a bold
    picture (vinyl record, halftone sun, rays, waves, mountains or a sunset)."""
    bg, cols, ink = _event_colors(rng, pal)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.07
    used = set()
    art = rng.choice(["vinyl", "vinyl", "halftone", "rays", "waves", "sunset", "mountains"])
    top_name = rng.random() < 0.5
    ax0, ay0, ax1, ay1 = m, H * (0.3 if top_name else 0.08), W - m, H * (0.68 if top_name else 0.52)
    if art == "vinyl":
        cx, cy, R = W / 2, (ay0 + ay1) / 2, min(ax1 - ax0, ay1 - ay0) * 0.48
        pen(circle(cx, cy, R), fill="#111111" if luminance(bg) > 0.2 else "#000000")
        for k in range(1, 9):
            pen(circle(cx, cy, R * (0.42 + k * 0.065)), stroke=mix("#111111", "#FFFFFF", 0.18), width=s * 0.0015)
        pen(circle(cx, cy, R * 0.34), fill=cols[0])
        pen(circle(cx, cy, R * 0.03), fill=bg)
        pen(polygon([(cx + R * 0.55 * math.cos(a), cy + R * 0.55 * math.sin(a)) for a in [-0.9 + q * 0.03 for q in range(11)]] +
                    [(cx + R * 0.9 * math.cos(a), cy + R * 0.9 * math.sin(a)) for a in [-0.6 - q * 0.03 for q in range(11)]]),
            fill=mix("#FFFFFF", "#111111", 0.75))
    else:
        _poster_art(pen, rng, art, W, H, ax0, ay0, ax1, ay1, cols, bg)
    band = _band(rng, used)
    hy = H * 0.16 if top_name else H * 0.62
    pen.text(rng.choice(["LIVE", "IN CONCERT", "ONE NIGHT ONLY", "LIVE ON TOUR"]), W / 2, hy - s * 0.075, s * 0.026, cols[1] if contrast(cols[1], bg) > 2 else ink,
             W * 0.6, 1.6, role="body")
    pen.text(band, W / 2, hy, s * 0.1, ink, W - 2 * m, 2.4, role="heading")
    y = (H * 0.75) if top_name else (H * 0.72)
    pen.text("WITH SPECIAL GUESTS", W / 2, y, s * 0.02, mix(ink, bg, 0.3), W * 0.6, 1.4, role="body")
    _row(pen, [_band(rng, used) for _ in range(2)], W / 2, y + s * 0.045, s * 0.032, ink, cols[0], W - 2 * m, role="body")
    month = rng.choice(_MONTHS)
    day = rng.randint(1, 28)
    wk = rng.choice(["FRIDAY", "SATURDAY", "THURSDAY", "SUNDAY"])
    bx = H * 0.86
    pen(rect(m, bx - s * 0.05, W - 2 * m, s * 0.004), fill=ink)
    pen.text(f"{wk} {month} {day}", W * 0.3, bx, s * 0.026, ink, W * 0.38, 1.6, role="body")
    pen.text(rng.choice(_VENUES), W * 0.7, bx, s * 0.026, ink, W * 0.38, 1.6, role="body")
    pen.text(f"DOORS {rng.choice([7, 8, 9])} PM", W * 0.3, bx + s * 0.045, s * 0.018, mix(ink, bg, 0.3), W * 0.38, 1.4, role="body")
    pen.text(rng.choice(["TICKETS AT THE DOOR", "ALL AGES", "FREE ENTRY", "LIMITED TICKETS"]), W * 0.7, bx + s * 0.045, s * 0.018, mix(ink, bg, 0.3),
             W * 0.38, 1.4, role="body")
    cn = _cols_txt([cols[0], bg])
    full = (f"Live Music Gig Poster with Band Name, Date and Venue, {cn} Retro Concert Flyer Vector Template for Bands, Bars and "
            f"Music Events")
    shorts = ["Live Music Gig Poster", "Concert Poster Template", "Gig Poster"]
    desc = f"Concert poster for a made-up band with a {art} picture, special guests, date, venue and door times."
    return doc, _info("gig", "Concert Gig Poster", full, shorts, desc, cols, bg,
                      ["concert", "gig", "live music", "band", "event flyer", "tour poster", "music night", "vinyl" if art == "vinyl" else "retro"],
                      ["concert poster", "gig", "music"])


def club(rng, W, H, pal):
    """A club night poster: neon shapes over a dark ground, the night's name, and DJ set times."""
    bg = rng.choice(["#0B0B14", "#100720", "#05121B", "#111111"])
    neon = rng.choice([["#FF2E88", "#00E5FF", "#FFE600"], ["#7CFF6B", "#FF4FD8", "#4D9DFF"], ["#FF6A00", "#FF0080", "#FFD300"],
                       ["#00FFC6", "#7B61FF", "#FF5F5F"]])
    ink = "#F5F5F5"
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.07
    used = set()
    art = rng.choice(["grid", "rings", "bars", "triangles"])
    cx, cy = W / 2, H * 0.3
    if art == "grid":                    # a perspective floor and a sun
        hz = H * 0.36
        pen(circle(cx, hz, s * 0.28), fill=neon[0])
        for k in range(5):
            pen(rect(cx - s * 0.3, hz - s * 0.04 - k * s * 0.05, s * 0.6, s * 0.012 + k * 0.003 * s), fill=bg)
        pen(rect(0, hz, W, H * 0.22), fill=bg)
        for k in range(-12, 13):
            pen(Path().M(cx + k * s * 0.03, hz).L(cx + k * s * 0.35, hz + H * 0.22), stroke=neon[1], width=s * 0.002)
        for k in range(8):
            yy = hz + H * 0.22 * (k / 8) ** 1.8
            pen(Path().M(0, yy).L(W, yy), stroke=neon[1], width=s * 0.002)
    elif art == "rings":
        for k in range(9, 0, -1):
            pen(circle(cx, cy, s * 0.034 * k), stroke=neon[k % 3], width=s * 0.006)
    elif art == "bars":                  # an equalizer
        n = 21
        for k in range(n):
            hh = s * 0.35 * (0.2 + 0.8 * abs(math.sin(k * 0.6 + rng.uniform(0, 0.4)))) * rng.uniform(0.6, 1.0)
            x = m + (W - 2 * m) * (k + 0.2) / n
            seg = s * 0.018
            nseg = int(hh / (seg * 1.4))
            for j in range(nseg):
                pen(rect(x, H * 0.48 - j * seg * 1.4, (W - 2 * m) / n * 0.6, seg), fill=neon[0] if j < nseg * 0.6 else (neon[2] if j < nseg * 0.85 else neon[1]))
    else:
        for k in range(6, 0, -1):
            r = s * 0.05 * k
            pts = [(cx + r * math.cos(-math.pi / 2 + i * math.tau / 3), cy + s * 0.05 + r * math.sin(-math.pi / 2 + i * math.tau / 3)) for i in range(3)]
            pen(polygon(pts), stroke=neon[k % 3], width=s * 0.006)
    night = rng.choice(["NIGHT SHIFT", "BASS CLUB", "AFTER DARK", "DEEP HOUSE", "NEON NIGHTS", "SUBSONIC", "PULSE", "MOONRISE"])
    pen.text(night, W / 2, H * 0.58, s * 0.1, ink, W - 2 * m, 2.4, role="heading")
    pen.text(rng.choice(["CLUB NIGHT", "ALL NIGHT LONG", "TECHNO AND HOUSE", "DJ SETS", "WAREHOUSE PARTY"]), W / 2, H * 0.66, s * 0.026,
             neon[1], W * 0.6, 1.6, role="body")
    y = H * 0.71
    h0 = rng.choice([22, 21, 23])
    for k in range(rng.randint(3, 5)):
        t = f"{(h0 + k) % 24:02d}:00"
        dj = ("DJ " if rng.random() < 0.5 else "") + _band(rng, used).replace("THE ", "")
        pen.text(t, W * 0.24, y, s * 0.024, neon[k % 3], W * 0.2, 1.6, role="body")
        w = min(_measure(dj, s * 0.03, "body"), W * 0.55)         # names left-aligned after the times
        pen.text(dj, W * 0.34 + w / 2, y, s * 0.03, ink, W * 0.55, 1.6, role="body")
        y += s * 0.055
    pen.text(f"{rng.choice(['SATURDAY', 'FRIDAY'])} {rng.choice(_MONTHS)} {rng.randint(1, 28)}  {rng.choice(_VENUES)}", W / 2, H - m * 0.9,
             s * 0.02, mix(ink, bg, 0.25), W * 0.85, 1.4, role="body")
    full = (f"Club Night Poster with DJ Lineup and Set Times, Neon {art.title()} on Dark Background, Party Flyer Vector Template for "
            f"Nightclubs, Raves and Music Events")
    shorts = ["Club Night DJ Lineup Poster", "Club Night Poster", "Party Flyer"]
    desc = f"Neon club night poster with {art} shapes, the night's name and DJ set times (all names made up)."
    return doc, _info("club", "Club Night Poster", full, shorts, desc, neon, bg,
                      ["club night", "dj", "party", "nightclub", "rave", "techno", "house music", "neon", "event flyer", "lineup"],
                      ["party poster", "dj", "club"])


STYLES = {"halftone": "Halftone dot poster", "swiss": "Swiss grid poster", "y2k": "Y2K chrome stars", "vaporwave": "Vaporwave sunset",
          "grainy": "Grainy gradient", "lineup": "Festival lineup poster", "gig": "Concert gig poster", "club": "Club night DJ poster"}
GENERATORS = {"halftone": halftone, "swiss": swiss, "y2k": y2k, "vaporwave": vaporwave, "grainy": grainy, "lineup": lineup, "gig": gig, "club": club}

from . import art3 as _a3     # noqa: E402  more art styles
for _k, (_label, _fn) in _a3.POSTERS.items():
    STYLES[_k] = _label
    GENERATORS[_k] = _fn

from . import art4 as _a4     # noqa: E402  even more art styles
for _k, (_label, _fn) in _a4.POSTERS.items():
    STYLES[_k] = _label
    GENERATORS[_k] = _fn

from . import art5 as _a5     # noqa: E402  psychedelic finance and tech posters
for _k, (_label, _fn) in _a5.POSTERS.items():
    STYLES[_k] = _label
    GENERATORS[_k] = _fn

from . import trend26 as _t26      # noqa: E402  2026 trend picks
STYLES.update(_t26.POSTER_STYLES)
GENERATORS.update(_t26.POSTERS)

from . import techyear as _ty      # noqa: E402  Y2K coming soon promo
STYLES.update(_ty.POSTER_STYLES)
GENERATORS.update(_ty.POSTER_GENERATORS)

from . import sports4 as _s4p  # noqa: E402  sport posters: collage stadium, Swiss modernist
for _k, (_label, _fn) in _s4p.POSTERS.items():
    STYLES[_k] = _label
    GENERATORS[_k] = _fn
from . import handart as _hand3d  # noqa: E402  the reference hand
STYLES["hand_poster"] = _hand3d.STYLES["hand_poster"]
GENERATORS["hand_poster"] = _hand3d.hand_poster
