"""Modern abstract backgrounds: fluid gradient waves, glassmorphism (frosted panels over soft blobs), aurora glow on dark,
a dark futuristic hexagon interface with glowing particles, puffy 3D liquid blobs, and gradient pill shapes.
Gradients are drawn as fine bands, so files stay plain vector."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, shade, mix, luminance
from .brand import Pen, _cols_txt
from .three_d import R3

GRADS = [("#7F5AF0", "#2CB1BC", "#F7B2D9", "Purple and Teal"), ("#FF6B6B", "#FFD93D", "#6BCB77", "Coral and Yellow"),
         ("#4361EE", "#4CC9F0", "#F72585", "Blue and Pink"), ("#FF9A8B", "#FF6A88", "#FFE29F", "Peach and Pink"),
         ("#00C9A7", "#845EC2", "#FFC75F", "Mint and Violet"), ("#F15BB5", "#9B5DE5", "#00BBF9", "Pink and Purple"),
         ("#0F4C75", "#3282B8", "#BBE1FA", "Navy and Sky Blue"), ("#FF8C42", "#FF3C38", "#A23E48", "Orange and Red"),
         ("#B5179E", "#7209B7", "#4CC9F0", "Magenta and Cyan"), ("#F9C80E", "#F86624", "#EA3546", "Sunset Orange"),
         ("#43AA8B", "#90BE6D", "#F9C74F", "Green and Yellow"), ("#2B2D42", "#8D99AE", "#EDF2F4", "Slate Gray"),
         ("#E0AFA0", "#BCB8B1", "#8A817C", "Neutral Beige"), ("#06D6A0", "#118AB2", "#073B4C", "Teal and Navy"),
         ("#FFAFCC", "#CDB4DB", "#A2D2FF", "Pastel Rainbow"), ("#D00000", "#FFBA08", "#3F88C5", "Primary Colors"),
         ("#5F0F40", "#9A031E", "#FB8B24", "Burgundy and Orange"), ("#9EF01A", "#38B000", "#007200", "Lime Green")]


def _grad(rng, pal):
    if pal is not None and rng.random() < 0.35 and len(pal.colors) >= 3:
        from .palettes import color_name
        cols = rng.sample(pal.colors[:5], 3)
        return (*cols, " and ".join(dict.fromkeys(color_name(c).title() for c in cols[:2])))
    return rng.choice(GRADS)


def _vgrad(pen, x, y, w, h, c0, c1, n=40):
    for k in range(n):
        pen(rect(x, y + h * k / n, w, h / n + 1), fill=mix(c0, c1, k / (n - 1)))


def _info(style, subj, full, shorts, desc, cols, bg, extra, must):
    return {"kind": "background", "style": style, "subject": subj, "motifs": [subj.lower()],
            "tags": ["abstract", "background", "modern", "gradient", "wallpaper", "banner", "cover", "trendy", "design"] + extra,
            "colors": [bg] + list(cols), "bg": bg, "size_class": "large_digital", "title_parts": (full, shorts, desc),
            "must": must, "generic_key": "geometric"}


def fluid_waves(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    dark = rng.random() < 0.35
    bg = mix(a, "#0B0B1A", 0.75) if dark else mix(c, "#FFFFFF", 0.7)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    _vgrad(pen, 0, 0, W, H, bg, mix(bg, a, 0.25))
    n = rng.randint(5, 8)
    diag = rng.random() < 0.5
    for i in range(n):
        t = i / (n - 1)
        col = mix(mix(a, b, t), c, 0.25 * math.sin(t * math.pi))
        base = H * (0.15 + 0.85 * t)
        amp = H * rng.uniform(0.06, 0.14)
        ph = rng.uniform(0, 6.28)
        fr = rng.uniform(0.8, 1.6)
        pts = []
        for k in range(25):
            x = -W * 0.05 + W * 1.1 * k / 24
            y = base + amp * math.sin(k / 24 * math.pi * 2 * fr + ph) - (W * 0.25 * (k / 24 - 0.5) if diag else 0)
            pts.append((x, y))
        top = smooth_open(pts)
        def band(off, colr):
            p = Path().M(-W * 0.1, H * 1.2)
            q = [(x, y + off) for x, y in pts]
            p.L(*q[0])
            for k in range(1, len(q)):
                p.L(*q[k])
            p.L(W * 1.1, H * 1.2).Z()
            pen(p, fill=colr)
        band(-H * 0.006, mix(col, "#000000", 0.08))        # soft shadow edge
        band(0, col)
        for k, f in enumerate((0.25, 0.5, 0.75)):          # inner gradient
            band(H * 0.03 * (k + 1), mix(col, shade(col, -0.25 if not dark else 0.2), f * 0.5))
    full = (f"Fluid Gradient Waves Background, {name} Flowing Layered Curves, Modern Abstract Vector Wallpaper for Banners, "
            f"Covers and Presentations")
    shorts = ["Fluid Gradient Waves Background", "Fluid Waves Background", "Gradient Waves"]
    desc = f"Layered fluid waves with soft gradients in {name.lower()}{', on a dark background' if dark else ''}."
    return doc, _info("fluid_waves", "Fluid Gradient Waves", full, shorts, desc, [a, b, c], bg,
                      ["waves", "fluid", "flowing", "curves", "layered", "liquid", "dynamic", "smooth"], ["fluid waves", "gradient background", "abstract"])


def glass(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    bg = mix(b, "#FFFFFF", 0.82)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    for col in (a, b, c, a):                               # soft colour blobs
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.25, 0.45)
        for k in range(24):
            pen(circle(x, y, r * (1 - k / 24)), fill=mix(bg, col, 0.05 + 0.75 * (k / 24) ** 1.3))
    panels = []
    for _ in range(rng.randint(2, 4)):
        for _t in range(30):
            w, h = s * rng.uniform(0.28, 0.5), s * rng.uniform(0.2, 0.38)
            x, y = rng.uniform(W * 0.05, W * 0.95 - w), rng.uniform(H * 0.05, H * 0.95 - h)
            if all(x + w < px or px + pw < x or y + h < py or py + ph < y for px, py, pw, ph in panels) or not panels:
                panels.append((x, y, w, h))
                break
    for x, y, w, h in panels:
        r = s * 0.035
        pen(rounded_rect(x + s * 0.008, y + s * 0.014, w, h, r), fill=mix(bg, "#000000", 0.06))
        tint = mix("#FFFFFF", bg, 0.25)
        pen(rounded_rect(x, y, w, h, r), fill=tint)
        for k in range(10):                                # frosted gradient: brighter at the top left
            pen(rounded_rect(x + w * 0.02 * k, y + h * 0.02 * k, w * (1 - 0.06 * k), h * (1 - 0.06 * k), r), fill=mix(tint, "#FFFFFF", 0.06 * k))
        pen(rounded_rect(x, y, w, h, r), stroke="#FFFFFF", width=s * 0.003)
        pen(rounded_rect(x + w * 0.08, y + h * 0.15, w * 0.3, h * 0.08, h * 0.04), fill=mix(a, "#FFFFFF", 0.35))
        for k in range(2):
            pen(rounded_rect(x + w * 0.08, y + h * (0.35 + 0.12 * k), w * (0.6 - 0.15 * k), h * 0.05, h * 0.025), fill=mix(bg, "#FFFFFF", 0.4))
    for _ in range(rng.randint(2, 4)):                    # floating glass balls
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.03, 0.07)
        for k in range(12):
            pen(circle(x - r * 0.3 * k / 12, y - r * 0.3 * k / 12, r * (1 - k / 14)), fill=mix(mix(c, bg, 0.3), "#FFFFFF", 0.07 * k))
    full = (f"Glassmorphism Background with Frosted Glass Panels, {name} Soft Gradient Blobs, Modern UI Style Abstract Vector "
            f"for Apps, Websites and Presentations")
    shorts = ["Glassmorphism Frosted Glass Background", "Glassmorphism Background", "Frosted Glass"]
    desc = f"Frosted glass panels and glass balls floating over soft {name.lower()} gradient blobs, in the glassmorphism style."
    return doc, _info("glass", "Glassmorphism Background", full, shorts, desc, [a, b, c], bg,
                      ["glassmorphism", "frosted glass", "glass", "ui", "transparent", "blur", "soft", "app", "website"],
                      ["glassmorphism", "glass", "abstract background"])


def aurora(rng, W, H, pal):
    bg = rng.choice(["#050816", "#0B1026", "#060B1A", "#0A0A12"])
    a, b, c, name = _grad(rng, pal)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    for _ in range(160):
        pen(circle(rng.uniform(0, W), rng.uniform(0, H * 0.7), s * rng.uniform(0.0006, 0.002)), fill=mix("#FFFFFF", bg, rng.uniform(0.0, 0.6)))
    curtains = rng.randint(3, 5)
    for i in range(curtains):
        col = [a, b, c][i % 3]
        base = H * rng.uniform(0.35, 0.6)
        ph, amp = rng.uniform(0, 6.28), H * rng.uniform(0.05, 0.12)
        hgt = H * rng.uniform(0.25, 0.45)
        for k in range(18):                                # glow: layered, fading upward
            t = k / 17
            pts_top, pts_bot = [], []
            for j in range(31):
                x = W * j / 30
                y = base + amp * math.sin(j / 30 * math.pi * 2.2 + ph)
                pts_top.append((x, y - hgt * (1 - t * 0.85)))
                pts_bot.append((x, y + H * 0.02 * (1 - t)))
            p = smooth_open(pts_top)
            path = Path().M(*pts_top[0])
            for q in pts_top[1:]:
                path.L(*q)
            for q in reversed(pts_bot):
                path.L(*q)
            path.Z()
            pen(path, fill=mix(bg, col, 0.06 + 0.5 * t ** 2))
    # mountains silhouette
    pts = [(0, H)]
    x = 0
    while x < W:
        pts.append((x, H * rng.uniform(0.78, 0.9)))
        x += W * rng.uniform(0.05, 0.12)
    pts += [(W, H * 0.85), (W, H)]
    pen(polygon(pts), fill=mix(bg, a, 0.18))
    pen(polygon([(x, y + H * 0.03) for x, y in pts]), fill=mix(bg, "#000000", 0.3))
    full = (f"Aurora Borealis Glow Background, {name} Northern Lights Over Mountains on a Starry Night Sky, "
            f"Abstract Dark Vector Wallpaper for Covers and Banners")
    shorts = ["Aurora Borealis Night Sky Background", "Aurora Glow Background", "Aurora Background"]
    desc = f"Glowing aurora curtains in {name.lower()} over dark mountains, with stars on a night sky."
    return doc, _info("aurora", "Aurora Background", full, shorts, desc, [a, b, c], bg,
                      ["aurora", "northern lights", "night sky", "stars", "glow", "dark", "mountains", "cosmic"], ["aurora", "northern lights", "background"])


def hex_tech(rng, W, H, pal):
    bg = rng.choice(["#040B1A", "#06121F", "#0A0F24", "#0B0B16"])
    glow = rng.choice(["#22D3EE", "#38BDF8", "#A78BFA", "#34D399", "#F472B6"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    cx, cy = W * rng.uniform(0.35, 0.65), H * rng.uniform(0.4, 0.6)
    for k in range(20):                                    # central glow
        pen(circle(cx, cy, s * 0.6 * (1 - k / 20)), fill=mix(bg, glow, 0.02 + 0.13 * (k / 20) ** 2))
    r = s * rng.choice([0.04, 0.05, 0.06])
    dx, dy = 1.5 * r, math.sqrt(3) * r
    col = 0
    x = -r
    lit = []
    while x < W + r:
        y = -dy + (dy / 2 if col % 2 else 0)
        while y < H + dy:
            d = math.hypot(x - cx, y - cy) / (s * 0.75)
            f = max(0.0, 1 - d)
            hexp = polygon([(x + r * 0.92 * math.cos(k * math.pi / 3), y + r * 0.92 * math.sin(k * math.pi / 3)) for k in range(6)])
            if f > 0.02:
                pen(hexp, stroke=mix(bg, glow, 0.08 + 0.45 * f), width=s * 0.0016)
                if rng.random() < 0.05 * f + 0.01:
                    lit.append((hexp, f))
            y += dy
        x += dx
        col += 1
    for hexp, f in lit:
        pen(hexp, fill=mix(bg, glow, 0.15 + 0.35 * f))
    for k, rr in enumerate((0.2, 0.26, 0.34)):            # HUD rings
        R = s * rr
        a0 = rng.uniform(0, 6.28)
        span = rng.uniform(2.5, 5.2)
        pts = [(cx + R * math.cos(a0 + span * i / 60), cy + R * math.sin(a0 + span * i / 60)) for i in range(61)]
        pen(smooth_open(pts), stroke=mix(glow, "#FFFFFF", 0.2), width=s * (0.006 if k == 1 else 0.0025))
        for i in range(0, 60, 6):
            a = a0 + span * i / 60
            pen(Path().M(cx + R * 1.03 * math.cos(a), cy + R * 1.03 * math.sin(a)).L(cx + R * 1.07 * math.cos(a), cy + R * 1.07 * math.sin(a)),
                stroke=glow, width=s * 0.002)
    for _ in range(140):                                    # particles
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        pen(circle(x, y, s * rng.uniform(0.001, 0.004)), fill=mix(glow, "#FFFFFF", rng.uniform(0, 0.6)))
    for _ in range(rng.randint(4, 8)):                      # light streaks
        y = rng.uniform(0, H)
        x0 = rng.uniform(-W * 0.2, W * 0.6)
        ln = W * rng.uniform(0.2, 0.5)
        for k in range(6):
            t = k / 6
            pen(Path().M(x0 + ln * t * 0.5, y).L(x0 + ln * (1 - t * 0.3), y), stroke=mix(bg, glow, 0.15 + 0.15 * k), width=s * 0.0015 * (6 - k) * 0.6)
    full = ("Futuristic Hexagon Technology Background, Dark Sci Fi Interface with Glowing Hex Grid, HUD Rings and Particles, "
            "Abstract Digital Vector for Cyber, Gaming and Tech Presentations")
    shorts = ["Futuristic Hexagon Technology Background", "Hexagon Tech Background", "Hex Tech"]
    desc = "Dark futuristic background with a glowing hexagon grid, HUD rings, particles and light streaks."
    return doc, _info("hex_tech", "Hexagon Tech Background", full, shorts, desc, [glow], bg,
                      ["technology", "futuristic", "hexagon", "hud", "sci fi", "digital", "cyber", "dark", "glow", "particles", "gaming"],
                      ["technology background", "hexagon", "futuristic"])


def liquid_blobs(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    dark = rng.random() < 0.3
    bg = "#0E0B1E" if dark else mix(a, "#FFFFFF", 0.88)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    _vgrad(pen, 0, 0, W, H, bg, mix(bg, b, 0.2))
    s = min(W, H)
    r3 = R3(pen, bg, depth=0.03, steps=18)
    for i in range(rng.randint(4, 7)):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        R = s * rng.uniform(0.12, 0.3)
        pts = []
        k = rng.randint(5, 8)
        ph = [rng.uniform(0, 6.28) for _ in range(3)]
        for j in range(48):
            t = j / 48 * 2 * math.pi
            rr = R * (1 + 0.18 * math.sin(3 * t + ph[0]) + 0.1 * math.sin(5 * t + ph[1]) + 0.06 * math.sin(k * t + ph[2]))
            pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t) * 0.85))
        r3.part(smooth_closed(pts), [a, b, c][i % 3], R * 2.0)
    full = (f"3D Liquid Blobs Background, Glossy {name} Organic Fluid Shapes, Modern Abstract Vector Wallpaper for Social Media, "
            f"Banners and Covers")
    shorts = ["3D Liquid Blobs Abstract Background", "Liquid Blobs Background", "Fluid Shapes"]
    desc = f"Glossy 3D style liquid blobs in {name.lower()}{', on dark' if dark else ''}."
    return doc, _info("liquid_blobs", "Liquid Blobs Background", full, shorts, desc, [a, b, c], bg,
                      ["liquid", "blobs", "fluid", "3d", "organic", "glossy", "shapes", "colorful"], ["liquid", "abstract background", "fluid shapes"])


def pills(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    bg = rng.choice([mix(c, "#FFFFFF", 0.8), "#111122", mix(a, "#000000", 0.6)])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    ang = rng.choice([-math.pi / 4, math.pi / 4, -math.pi / 6])
    ca, sa = math.cos(ang), math.sin(ang)
    for i in range(rng.randint(8, 13)):
        L, w = s * rng.uniform(0.35, 0.8), s * rng.uniform(0.07, 0.14)
        cx, cy = rng.uniform(-W * 0.1, W * 1.1), rng.uniform(-H * 0.1, H * 1.1)
        c0, c1 = rng.sample([a, b, c], 2)
        steps = 16
        for k in range(steps):                              # gradient along the pill
            t = k / steps
            x = cx + (t - 0.5) * L * ca
            y = cy + (t - 0.5) * L * sa
            seg = L / steps * 1.25
            p = rounded_rect(-seg / 2, -w / 2, seg, w, 0).map(lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca))
            if k in (0, steps - 1):
                p = circle(x, y, w / 2)
            pen(p, fill=mix(c0, c1, t))
        pen(circle(cx - (L / 2 - w * 0.2) * ca - w * 0.15, cy - (L / 2 - w * 0.2) * sa - w * 0.15, w * 0.1), fill=mix(c0, "#FFFFFF", 0.5))
    full = (f"Modern Gradient Pill Shapes Background, {name} Diagonal Rounded Bars, Abstract Geometric Vector for Tech Banners, "
            f"Posters and Social Media")
    shorts = ["Modern Gradient Pill Shapes Background", "Gradient Pill Shapes", "Pill Shapes Background"]
    desc = f"Diagonal rounded pill shapes with {name.lower()} gradients."
    return doc, _info("pills", "Gradient Pill Shapes", full, shorts, desc, [a, b, c], bg,
                      ["geometric", "pills", "rounded", "diagonal", "shapes", "colorful", "dynamic", "tech"], ["gradient background", "geometric", "abstract"])


def mesh_gradient(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    extra = mix(a, c, 0.5)
    base = mix(rng.choice([a, b, c]), "#FFFFFF", rng.choice([0.0, 0.2, 0.5]))
    doc = Doc(W, H, base)
    pen = Pen(doc)
    s = max(W, H)
    from .core import hex_to_rgb, rgb_to_hex
    pts = [(rng.uniform(-0.1, 1.1) * W, rng.uniform(-0.1, 1.1) * H, hex_to_rgb(col))
           for col in (a, b, c, extra, base, rng.choice([a, b, c]))]
    nx = 96
    ny = max(24, round(nx * H / W))
    cw, ch = W / nx, H / ny
    for j in range(ny):                                    # a smooth colour field: each cell blends the colour points by distance
        for i in range(nx):
            x, y = (i + 0.5) * cw, (j + 0.5) * ch
            tw, acc = 0.0, [0.0, 0.0, 0.0]
            for px, py, rgb in pts:
                w = 1.0 / ((math.hypot(x - px, y - py) / s) ** 2.4 + 0.004)
                tw += w
                for q in range(3):
                    acc[q] += rgb[q] * w
            pen(rect(i * cw - 0.5, j * ch - 0.5, cw + 1, ch + 1), fill=rgb_to_hex(tuple(v / tw for v in acc)))
    if rng.random() < 0.5:                                 # fine grain dots for the trendy noise look
        for _ in range(int(900 * rng.uniform(0.6, 1.4))):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            pen(circle(x, y, s * 0.0009), fill=mix("#FFFFFF", base, rng.uniform(0.2, 0.8)))
    full = (f"Mesh Gradient Background, Soft Blurred {name} Color Blend, Modern Abstract Vector Wallpaper for Social Media, "
            f"Website Headers and Presentations")
    shorts = ["Soft Mesh Gradient Background", "Mesh Gradient Background", "Mesh Gradient"]
    desc = f"Smooth mesh gradient with soft blurred blends of {name.lower()}."
    return doc, _info("mesh_gradient", "Mesh Gradient Background", full, shorts, desc, [a, b, c], base,
                      ["mesh gradient", "blur", "soft", "smooth", "color blend", "aura", "holographic", "dreamy"],
                      ["mesh gradient", "gradient background", "abstract"])


def flow_lines(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    dark = rng.random() < 0.6
    bg = rng.choice(["#0A0A14", "#0B1120", "#120A1E"]) if dark else mix(a, "#FFFFFF", 0.92)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    n = rng.randint(40, 70)
    amp, fr, ph = H * rng.uniform(0.12, 0.25), rng.uniform(0.6, 1.4), rng.uniform(0, 6.28)
    tw = rng.uniform(0.8, 2.0)
    y0 = H * rng.uniform(0.3, 0.7)
    spread = H * rng.uniform(0.25, 0.5)
    for i in range(n):
        t = i / (n - 1)
        col = mix(mix(a, b, t), c, max(0.0, t - 0.5)) if t < 1 else c
        pts = []
        for k in range(41):
            u = k / 40
            y = y0 + (t - 0.5) * spread * (0.4 + 0.6 * math.sin(u * math.pi * tw + t)) + amp * math.sin(u * math.pi * 2 * fr + ph + t * 1.5)
            pts.append((-W * 0.05 + W * 1.1 * u, y))
        pen(smooth_open(pts), stroke=col if dark else shade(col, -0.1), width=s * rng.uniform(0.0012, 0.0024))
    full = (f"Abstract Flowing Lines Background, {name} Wavy Line Art {'on Dark' if dark else 'on Light'}, Modern Digital Vector for "
            f"Technology, Music and Business Presentations")
    shorts = ["Abstract Flowing Lines Background", "Flowing Lines Background", "Wavy Lines"]
    desc = f"Smooth flowing wavy lines in a {name.lower()} gradient {'on a dark background' if dark else 'on a light background'}."
    return doc, _info("flow_lines", "Flowing Lines Background", full, shorts, desc, [a, b, c], bg,
                      ["lines", "wavy", "flowing", "line art", "dynamic", "motion", "digital", "technology", "sound wave"],
                      ["flowing lines", "abstract background", "wavy lines"])


def paper_cut(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    top = mix(a, "#FFFFFF", 0.75)
    doc = Doc(W, H, top)
    pen = Pen(doc)
    n = rng.randint(5, 8)
    vert = rng.random() < 0.25
    for i in range(n):
        t = i / (n - 1)
        col = mix(mix(top, a, 0.35 + 0.65 * t), b, t * 0.5)
        base = 0.2 + 0.8 * t
        ph, fr, amp = rng.uniform(0, 6.28), rng.uniform(1.0, 2.2), rng.uniform(0.03, 0.08)
        pts = []
        for k in range(33):
            u = k / 32
            v = base + amp * math.sin(u * math.pi * 2 * fr + ph) + amp * 0.4 * math.sin(u * math.pi * 5 + ph * 2)
            pts.append((u, v))
        def to_xy(u, v, off=0.0):
            return (W * (v + off), H * u) if vert else (W * u, H * (v + off))
        prev = mix(mix(top, a, 0.35 + 0.65 * max(0, t - 1 / (n - 1))), b, max(0, t - 1 / (n - 1)) * 0.5)
        for off, colr in ((-0.022, mix(prev, "#000000", 0.05)), (-0.014, mix(prev, "#000000", 0.1)), (-0.007, mix(prev, "#000000", 0.16)),
                          (0, col)):   # soft shadow on the layer behind, then the paper layer
            p = Path()
            q = [to_xy(-0.05 + 1.1 * u, v, off) for u, v in pts]
            p.M(*q[0])
            for xy in q[1:]:
                p.L(*xy)
            p.L(*((W * 1.2, H * 1.1) if vert else (W * 1.1, H * 1.2)))
            p.L(*((W * 1.2, -H * 0.1) if vert else (-W * 0.1, H * 1.2)))
            p.Z()
            pen(p, fill=colr)
    full = (f"Paper Cut Layers Background, {name} Layered Wavy Paper Shapes with Soft Shadows, 3D Papercraft Style Abstract Vector "
            f"for Banners and Covers")
    shorts = ["Paper Cut Layered Waves Background", "Paper Cut Background", "Paper Cut Layers"]
    desc = f"Layered paper cut waves with soft shadows in {name.lower()}."
    return doc, _info("paper_cut", "Paper Cut Background", full, shorts, desc, [a, b, c], top,
                      ["paper cut", "papercraft", "layers", "layered", "waves", "3d", "depth", "craft", "origami"],
                      ["paper cut", "layered background", "abstract"])


def neon_shapes(rng, W, H, pal):
    bg = rng.choice(["#07070F", "#0D0221", "#0A1128", "#120012"])
    cols = rng.choice([["#FF2E88", "#00E5FF", "#B8FF3C"], ["#F72585", "#4CC9F0", "#FFD60A"], ["#FF6EC7", "#7DF9FF", "#FFF01F"],
                       ["#FF3864", "#2DE2E6", "#F6019D"], ["#9D4EDD", "#00F5D4", "#FEE440"]])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    def glow(path, col, w):
        for k, (ww, f) in enumerate(((5.0, 0.07), (3.2, 0.12), (2.0, 0.25), (1.2, 0.55))):
            pen(path, stroke=mix(bg, col, f), width=w * ww)
        pen(path, stroke=mix(col, "#FFFFFF", 0.55), width=w * 0.6)
    used = []
    for _ in range(rng.randint(8, 14)):
        kind = rng.choice(["circle", "triangle", "square", "zigzag", "ring", "line"])
        x, y, r = rng.uniform(0.08, 0.92) * W, rng.uniform(0.1, 0.9) * H, s * rng.uniform(0.05, 0.14)
        col = rng.choice(cols)
        w = s * 0.004
        a0 = rng.uniform(0, 6.28)
        if kind in ("circle", "ring"):
            glow(circle(x, y, r), col, w)
        elif kind == "triangle":
            glow(polygon([(x + r * math.cos(a0 + k * 2.094), y + r * math.sin(a0 + k * 2.094)) for k in range(3)]), col, w)
        elif kind == "square":
            glow(polygon([(x + r * math.cos(a0 + k * 1.571), y + r * math.sin(a0 + k * 1.571)) for k in range(4)]), col, w)
        elif kind == "zigzag":
            p = Path().M(x - r * 1.5, y)
            for k in range(1, 7):
                p.L(x - r * 1.5 + k * r * 0.5, y + (r * 0.35 if k % 2 else 0) * (1 if k % 2 else 0) - (r * 0.0))
            glow(p, col, w)
        else:
            glow(Path().M(x - r * math.cos(a0), y - r * math.sin(a0)).L(x + r * math.cos(a0), y + r * math.sin(a0)), col, w)
        used.append(kind)
    for _ in range(60):
        pen(circle(rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.001, 0.003)), fill=mix(rng.choice(cols), bg, 0.3))
    full = ("Neon Glowing Geometric Shapes Background, Bright Neon Light Circles, Triangles and Lines on Dark, Retro Futuristic Vector "
            "for Party, Music and Gaming Designs")
    shorts = ["Neon Glowing Geometric Shapes Background", "Neon Shapes Background", "Neon Shapes"]
    desc = "Glowing neon geometric shapes and lines on a dark background."
    return doc, _info("neon_shapes", "Neon Shapes Background", full, shorts, desc, cols, bg,
                      ["neon", "glow", "glowing", "geometric", "dark", "night", "party", "retro futuristic", "club", "gaming"],
                      ["neon", "glowing shapes", "dark background"])


def gradient_orbs(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    dark = rng.random() < 0.4
    bg = "#0C0A18" if dark else mix(b, "#FFFFFF", 0.9)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    orbs = []
    for _ in range(rng.randint(4, 8)):
        r = s * rng.uniform(0.06, 0.24)
        orbs.append((rng.uniform(0, W), rng.uniform(0, H), r))
    orbs.sort(key=lambda o: o[2])
    for x, y, r in orbs:
        c0, c1 = rng.sample([a, b, c], 2)
        for k in range(10):                                     # glow
            pen(circle(x, y, r * (1.6 - 0.06 * k)), fill=mix(bg, c0, 0.02 * (k + 1)))
        n = 28
        lx, ly = x - r * 0.35, y - r * 0.4
        for k in range(n):                                      # sphere with a two colour gradient
            t = k / n
            pen(circle(x + (lx - x) * t, y + (ly - y) * t, r * (1 - 0.8 * t)), fill=mix(c1, mix(c0, "#FFFFFF", 0.35), t ** 0.9))
    full = (f"Gradient Orbs Background, Glowing {name} Spheres Floating {'on Dark' if dark else 'on Light'}, Modern Abstract Vector "
            f"for Tech, Crypto and App Designs")
    shorts = ["Glowing Gradient Orbs Background", "Gradient Orbs Background", "Gradient Spheres"]
    desc = f"Glowing gradient spheres in {name.lower()} floating {'on a dark background' if dark else 'on a light background'}."
    return doc, _info("gradient_orbs", "Gradient Orbs Background", full, shorts, desc, [a, b, c], bg,
                      ["orbs", "spheres", "glow", "gradient", "floating", "bubbles", "3d", "futuristic", "crypto"],
                      ["gradient orbs", "abstract background", "spheres"])


def op_art(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    mono = rng.random() < 0.4
    c0, c1 = ("#111111", "#F5F5F5") if mono else (shade(a, -0.15), mix(c, "#FFFFFF", 0.6))
    doc = Doc(W, H, c1)
    pen = Pen(doc)
    n = rng.randint(28, 46)
    cx, cy = rng.uniform(0.3, 0.7) * W, rng.uniform(0.3, 0.7) * H
    R = max(W, H) * rng.uniform(0.25, 0.45)
    bulge = rng.uniform(0.6, 1.4)
    for i in range(n):
        if i % 2:
            continue
        y0, y1 = H * i / n, H * (i + 1) / n
        def wy(x, y):
            d = math.hypot(x - cx, y - cy)
            f = math.exp(-(d / R) ** 2) * bulge
            return y + (y - cy) * f * 0.9
        top = [(W * k / 60, wy(W * k / 60, y0)) for k in range(61)]
        bot = [(W * k / 60, wy(W * k / 60, y1)) for k in reversed(range(61))]
        pen(polygon(top + bot), fill=c0)
    full = (f"Op Art Optical Illusion Background, {'Black and White' if mono else name} Warped Stripes with a 3D Bulge Effect, "
            f"Psychedelic Abstract Vector Pattern for Posters and Covers")
    shorts = ["Op Art Optical Illusion Stripes Background", "Optical Illusion Background", "Op Art Stripes"]
    desc = f"Warped stripes that bulge out like a sphere, in {'black and white' if mono else name.lower()}."
    return doc, _info("op_art", "Optical Illusion Background", full, shorts, desc, [c0, c1], c1,
                      ["op art", "optical illusion", "stripes", "warped", "psychedelic", "illusion", "distortion", "hypnotic", "groovy"],
                      ["optical illusion", "op art", "abstract background"])


STYLES = {"fluid_waves": "Fluid gradient waves", "glass": "Glassmorphism", "aurora": "Aurora glow", "hex_tech": "Futuristic hexagon tech",
          "liquid_blobs": "3D liquid blobs", "pills": "Gradient pill shapes", "mesh_gradient": "Mesh gradient", "flow_lines": "Flowing lines",
          "paper_cut": "Paper cut layers", "neon_shapes": "Neon shapes", "gradient_orbs": "Gradient orbs", "op_art": "Op art optical illusion"}
GENERATORS = {"fluid_waves": fluid_waves, "glass": glass, "aurora": aurora, "hex_tech": hex_tech, "liquid_blobs": liquid_blobs, "pills": pills,
              "mesh_gradient": mesh_gradient, "flow_lines": flow_lines, "paper_cut": paper_cut, "neon_shapes": neon_shapes,
              "gradient_orbs": gradient_orbs, "op_art": op_art}
