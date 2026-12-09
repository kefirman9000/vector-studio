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
    """Bundles of thin flowing lines: one ribbon, two crossing ribbons, a ribbon sweeping in from a corner, a vertical
    ribbon, a fan opening out from one side, or warped contour rings. All lines share one even width."""
    a, b, c, name = _grad(rng, pal)
    dark = rng.random() < 0.6
    bg = rng.choice(["#0A0A14", "#0B1120", "#120A1E", "#06140F"]) if dark else mix(a, "#FFFFFF", 0.92)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    lw = s * rng.uniform(0.0012, 0.0018)          # one even width for every line: no lines that stand out or clump
    look = rng.choice(["ribbon", "ribbon", "twin", "corner", "vertical", "fan", "rings"])
    def colr(t, k=0):
        if k == 1:
            col = mix(mix(c, b, t), a, max(0.0, t - 0.5))
        else:
            col = mix(mix(a, b, t), c, max(0.0, t - 0.5)) if t < 1 else c
        return col if dark else shade(col, -0.1)
    def ribbon(k=0, n=None, ang=0.0, y0f=None, spread_f=None, amp_f=None, length=1.1):
        n = n or rng.randint(40, 70)
        amp, fr, ph = rng.uniform(0.12, 0.25) if amp_f is None else amp_f, rng.uniform(0.6, 1.4), rng.uniform(0, 6.28)
        tw = rng.uniform(0.8, 2.0)
        y0 = rng.uniform(0.3, 0.7) if y0f is None else y0f
        spread = rng.uniform(0.25, 0.5) if spread_f is None else spread_f
        L = math.hypot(W, H) if ang else W
        Hs = H if not ang else s
        ca, sa = math.cos(ang), math.sin(ang)
        for i in range(n):
            t = i / (n - 1)
            pts = []
            for q in range(51):
                u = q / 50
                y = (y0 - 0.5) * Hs + (t - 0.5) * spread * Hs * (0.4 + 0.6 * math.sin(u * math.pi * tw + t)) + amp * Hs * math.sin(u * math.pi * 2 * fr + ph + t * 1.5)
                x = (-0.5 * length + length * u) * L
                pts.append((W / 2 + x * ca - y * sa, H / 2 + x * sa + y * ca))
            pen(smooth_open(pts), stroke=colr(t, k), width=lw)
    if look == "ribbon":
        ribbon()
    elif look == "twin":
        ribbon(0, y0f=rng.uniform(0.35, 0.5))
        ribbon(1, y0f=rng.uniform(0.5, 0.65), n=rng.randint(30, 50))
    elif look == "corner":
        ribbon(ang=rng.choice([-1, 1]) * rng.uniform(0.35, 0.6), y0f=0.5, spread_f=rng.uniform(0.3, 0.5), length=1.2)
    elif look == "vertical":
        ribbon(ang=math.pi / 2 + rng.uniform(-0.15, 0.15), y0f=rng.uniform(0.35, 0.65), spread_f=rng.uniform(0.25, 0.45), amp_f=rng.uniform(0.15, 0.3))
    elif look == "fan":
        n = rng.randint(45, 80)
        side = rng.choice([-1, 1])
        ox, oy = (W * (-0.05) if side < 0 else W * 1.05), H * rng.uniform(0.2, 0.8)
        span = rng.uniform(0.6, 1.1)
        ph, fr = rng.uniform(0, 6.28), rng.uniform(1.0, 2.2)
        for i in range(n):
            t = i / (n - 1)
            a0 = (t - 0.5) * span + (0 if side < 0 else math.pi)
            pts = []
            for q in range(51):
                u = q / 50
                r = u * W * 1.25
                bend = math.sin(u * math.pi * fr + ph + t * 2) * 0.18 * u
                pts.append((ox + r * math.cos(a0 + bend), oy + r * math.sin(a0 + bend)))
            pen(smooth_open(pts), stroke=colr(t), width=lw)
    else:   # warped contour rings
        n = rng.randint(30, 55)
        cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.35, 0.65)
        waves = [(rng.randint(2, 5), rng.uniform(0.04, 0.12), rng.uniform(0, 6.28)) for _ in range(2)]
        for i in range(n):
            t = i / (n - 1)
            R = s * (0.06 + 0.9 * t)
            pts = []
            for q in range(97):
                th = q / 96 * math.tau
                rr = R * (1 + sum(amp * math.sin(k * th + ph + t * 3) for k, amp, ph in waves))
                pts.append((cx + rr * math.cos(th) * 1.3, cy + rr * math.sin(th)))
            pen(smooth_closed(pts[:-1]), stroke=colr(t), width=lw)
    what = {"ribbon": "Flowing Lines", "twin": "Crossing Flowing Lines", "corner": "Diagonal Flowing Lines", "vertical": "Vertical Flowing Lines",
            "fan": "Fanning Wavy Lines", "rings": "Warped Contour Rings"}[look]
    full = (f"Abstract {what} Background, {name} Line Art {'on Dark' if dark else 'on Light'}, Modern Digital Vector for "
            f"Technology, Music and Business Presentations")
    shorts = [f"Abstract {what} Background", "Flowing Lines Background", "Wavy Lines"]
    desc = f"Smooth {what.lower()} in a {name.lower()} gradient {'on a dark background' if dark else 'on a light background'}."
    extra = ["lines", "wavy", "flowing", "line art", "dynamic", "motion", "digital", "technology", "sound wave"]
    if look == "rings":
        extra = ["contour lines", "rings", "topographic", "line art", "ripple", "digital", "technology", "abstract"]
    info = _info("flow_lines", "Flowing Lines Background", full, shorts, desc, [a, b, c], bg, extra,
                 ["flowing lines", "abstract background", "wavy lines"] if look != "rings" else ["line art", "abstract background", "contour lines"])
    info["fixed_stroke"] = True
    return doc, info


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


def voronoi_cells(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    gap_col = rng.choice(["#111111", "#FFFFFF", mix(a, "#000000", 0.6)])
    doc = Doc(W, H, gap_col)
    pen = Pen(doc)
    s = min(W, H)
    n = rng.randint(40, 80)
    pts = [(rng.uniform(-0.05, 1.05) * W, rng.uniform(-0.05, 1.05) * H) for _ in range(n)]
    gap = s * rng.uniform(0.003, 0.008)
    ang = rng.uniform(0, math.pi)
    ca, sa = math.cos(ang), math.sin(ang)
    for i, (px, py) in enumerate(pts):                      # each cell: the box clipped by the half-planes nearer to its seed
        poly = [(-W, -H), (2 * W, -H), (2 * W, 2 * H), (-W, 2 * H)]
        for j, (qx, qy) in enumerate(pts):
            if i == j:
                continue
            nx, ny = qx - px, qy - py
            d = math.hypot(nx, ny)
            if d < 1e-6:
                continue
            nx, ny = nx / d, ny / d
            lim = d / 2 - gap / 2
            out = []
            for k in range(len(poly)):
                x0, y0 = poly[k]
                x1, y1 = poly[(k + 1) % len(poly)]
                d0 = (x0 - px) * nx + (y0 - py) * ny - lim
                d1 = (x1 - px) * nx + (y1 - py) * ny - lim
                if d0 <= 0:
                    out.append((x0, y0))
                if d0 * d1 < 0:
                    t = d0 / (d0 - d1)
                    out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
            poly = out
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        u = ((px / W) * ca + (py / H) * sa + 1) / 2
        col = mix(mix(a, b, u), c, max(0.0, rng.uniform(-0.3, 0.4)))
        pen(polygon(poly), fill=col)
    full = (f"Abstract Voronoi Cells Background, {name} Stained Glass Mosaic Pattern, Modern Geometric Vector Texture for Banners, "
            f"Covers and Presentations")
    shorts = ["Abstract Voronoi Mosaic Background", "Voronoi Cells Background", "Voronoi Mosaic"]
    desc = f"Voronoi cell mosaic in {name.lower()} with thin gaps, like stained glass."
    return doc, _info("voronoi_cells", "Voronoi Mosaic Background", full, shorts, desc, [a, b, c], gap_col,
                      ["voronoi", "mosaic", "cells", "stained glass", "geometric", "polygon", "crystal", "texture"],
                      ["voronoi", "mosaic background", "abstract"])


def spiral_swirl(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    bg = mix(rng.choice([a, b]), "#FFFFFF", rng.choice([0.0, 0.85]))
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    cx, cy = rng.uniform(0.35, 0.65) * W, rng.uniform(0.35, 0.65) * H
    arms = rng.choice([6, 8, 10, 12, 16])
    tw = rng.uniform(0.18, 0.32) * rng.choice([-1, 1])        # how tightly the arms wind
    R = math.hypot(W, H)
    cols = [a, b, c]
    for i in range(arms):
        a0 = i * 2 * math.pi / arms
        a1 = a0 + math.pi / arms
        edge0, edge1 = [], []
        for k in range(80):
            r = R * (k / 79) ** 1.4
            th = math.log1p(r / (0.02 * R)) / tw
            edge0.append((cx + r * math.cos(a0 + th), cy + r * math.sin(a0 + th)))
            edge1.append((cx + r * math.cos(a1 + th), cy + r * math.sin(a1 + th)))
        pen(polygon(edge0 + edge1[::-1]), fill=cols[i % len(cols)] if bg not in cols else mix(cols[i % 3], "#000000", 0.2))
    full = (f"Hypnotic Spiral Swirl Background, {name} Twisting Rays from the Center, Retro Psychedelic Abstract Vector for "
            f"Posters, Covers and Music Designs")
    shorts = ["Hypnotic Spiral Swirl Background", "Spiral Swirl Background", "Spiral Background"]
    desc = f"Spiral arms twisting out from the center in {name.lower()}."
    return doc, _info("spiral_swirl", "Spiral Swirl Background", full, shorts, desc, cols, bg,
                      ["spiral", "swirl", "vortex", "hypnotic", "twist", "psychedelic", "retro", "groovy", "rays"],
                      ["spiral", "swirl background", "abstract"])


def tunnel(rng, W, H, pal):
    a, b, c, name = _grad(rng, pal)
    dark = rng.random() < 0.5
    far = "#05050C" if dark else mix(a, "#FFFFFF", 0.85)
    doc = Doc(W, H, mix(a, far, 0.2))
    pen = Pen(doc)
    vx, vy = rng.uniform(0.35, 0.65) * W, rng.uniform(0.35, 0.65) * H
    n = rng.randint(22, 36)
    shape = rng.choice(["rect", "rounded", "circle", "hex"])
    rot = rng.uniform(-0.25, 0.25)
    for k in range(n):
        t = k / n
        f = (1 - t) ** 1.8                                    # rings shrink faster near the far end
        cx, cy = vx + (W / 2 - vx) * f, vy + (H / 2 - vy) * f
        w, h = W * 1.1 * f, H * 1.1 * f
        col = mix(mix(a, b, t), far, t ** 0.8) if k % 2 == 0 else mix(mix(b, c, t), far, t ** 0.8)
        if shape == "circle":
            p = ellipse(cx, cy, w * 0.62, h * 0.62)
        elif shape == "hex":
            r = max(w, h) * 0.6
            p = polygon([(cx + r * math.cos(rot * k + q * math.pi / 3), cy + r * math.sin(rot * k + q * math.pi / 3)) for q in range(6)])
        elif shape == "rounded":
            p = rounded_rect(cx - w / 2, cy - h / 2, w, h, min(w, h) * 0.18)
        else:
            p = rect(cx - w / 2, cy - h / 2, w, h).rotate(rot * k * 0.3, cx, cy)
        pen(p, fill=col)
    full = (f"3D Tunnel Background, {name} Nested {'Circles' if shape == 'circle' else 'Hexagons' if shape == 'hex' else 'Frames'} "
            f"Fading into Depth, Futuristic Abstract Vector for Tech, Gaming and Music Designs")
    shorts = ["3D Abstract Tunnel Background", "Abstract Tunnel Background", "3D Tunnel"]
    desc = f"Nested shapes shrinking toward a vanishing point, making a 3D tunnel in {name.lower()}."
    return doc, _info("tunnel", "3D Tunnel Background", full, shorts, desc, [a, b, c], far,
                      ["tunnel", "3d", "depth", "perspective", "portal", "vortex", "futuristic", "infinity", "frames"],
                      ["tunnel", "3d background", "abstract"])


def truchet(rng, W, H, pal):
    """Truchet tiles: quarter circle arcs (single or doubled into stripes), filled two-tone quarter circles, diagonal
    lines (a maze), or arcs on a hexagonal grid; tile size, line weight and colors vary."""
    a, b, c, name = _grad(rng, pal)
    bg = rng.choice([mix(a, "#FFFFFF", 0.9), "#111111", mix(a, "#000000", 0.55), mix(c, "#FFFFFF", 0.85)])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    look = rng.choice(["arcs", "arcs", "double", "filled", "diagonal", "hex"])
    t = s / rng.choice([6, 8, 10, 12, 14, 18, 24])
    lw = t * rng.uniform(0.12, 0.28)
    cols_n, rows_n = int(W / t) + 2, int(H / t) + 2
    grad = rng.choice(["diag", "diag", "radial", "flat"])
    def colat(x, y):
        if grad == "flat":
            return mix(a, b, 0.3)
        u = (x / W + y / H) / 2 if grad == "diag" else min(1.0, math.hypot(x - W / 2, y - H / 2) / (math.hypot(W, H) / 2))
        return mix(mix(a, b, u), c, max(0.0, u - 0.5))
    def qarc(ox, oy, r, a0, n=12):
        return [(ox + r * math.cos(a0 + q * math.pi / 2 / n), oy + r * math.sin(a0 + q * math.pi / 2 / n)) for q in range(n + 1)]
    if look in ("arcs", "double"):
        for j in range(rows_n):
            for i in range(cols_n):
                x, y = i * t, j * t
                col = colat(x, y)
                if rng.random() < 0.5:
                    arcs = [((x, y), 0.0), ((x + t, y + t), math.pi)]
                else:
                    arcs = [((x + t, y), math.pi / 2), ((x, y + t), -math.pi / 2)]
                for (ox, oy), a0 in arcs:
                    if look == "arcs":
                        pen(smooth_open(qarc(ox, oy, t / 2, a0)), stroke=col, width=lw, cap="butt")
                    else:
                        for f in (0.32, 0.5, 0.68):
                            pen(smooth_open(qarc(ox, oy, t * f, a0)), stroke=col, width=t * 0.07, cap="butt")
        if look == "arcs" and rng.random() < 0.3:        # dots where no line passes: the tile corners
            for j in range(rows_n):
                for i in range(cols_n):
                    pen(circle(i * t, j * t, lw * 0.45), fill=colat(i * t, j * t))
    elif look == "filled":
        other = mix(colat(W / 2, H / 2), bg, 0.55)
        for j in range(rows_n):
            for i in range(cols_n):
                x, y = i * t, j * t
                col = colat(x, y)
                corner = rng.randrange(4)
                ox, oy = [(x, y), (x + t, y), (x + t, y + t), (x, y + t)][corner]
                a0 = [0.0, math.pi / 2, math.pi, -math.pi / 2][corner]
                if rng.random() < 0.5:
                    pen(rect(x, y, t, t), fill=other)
                pts = [(ox, oy)] + qarc(ox, oy, t, a0, 16)
                pen(polygon(pts), fill=col)
    elif look == "diagonal":
        lw = t * rng.uniform(0.12, 0.22)
        for j in range(rows_n):
            for i in range(cols_n):
                x, y = i * t, j * t
                col = colat(x, y)
                if rng.random() < 0.5:
                    pen(polygon([(x, y), (x + t, y + t)], closed=False), stroke=col, width=lw, cap="round")
                else:
                    pen(polygon([(x + t, y), (x, y + t)], closed=False), stroke=col, width=lw, cap="round")
    else:    # hexagonal: each hexagon joins its six edge midpoints in pairs with arcs around three corners
        R = t * 0.75
        hw = math.sqrt(3) * R
        rows_h = int(H / (1.5 * R)) + 3
        cols_h = int(W / hw) + 3
        lw = R * rng.uniform(0.18, 0.3)
        for j in range(-1, rows_h):
            for i in range(-1, cols_h):
                cx = i * hw + (hw / 2 if j % 2 else 0)
                cy = j * 1.5 * R
                col = colat(cx, cy)
                rot = rng.randrange(2)
                for k in range(3):
                    v = 2 * k + rot
                    va = math.pi / 6 + v * math.pi / 3
                    vx, vy = cx + R * math.cos(va), cy + R * math.sin(va)
                    a0 = va + math.pi - math.pi / 3
                    pts = [(vx + R / 2 * math.cos(a0 + q * (2 * math.pi / 3) / 16), vy + R / 2 * math.sin(a0 + q * (2 * math.pi / 3) / 16)) for q in range(17)]
                    pen(smooth_open(pts), stroke=col, width=lw, cap="butt")
    what = {"arcs": "Interlocking Quarter Circle Arcs", "double": "Striped Quarter Circle Arcs", "filled": "Two Tone Quarter Circle Tiles",
            "diagonal": "Random Diagonal Line Maze", "hex": "Hexagonal Arc Tiles"}[look]
    full = (f"Truchet Tiles Background, {name} {what}, Modern Geometric Maze Pattern Vector for "
            f"Tech, Branding and Print Designs")
    shorts = ["Geometric Truchet Tiles Background", "Truchet Tiles Background", "Truchet Tiles"]
    desc = f"Truchet tiles of {what.lower()} making a winding maze pattern in {name.lower()}."
    extra = ["truchet", "tiles", "maze", "geometric", "labyrinth", "generative", "modern"]
    extra += {"arcs": ["arcs", "curves"], "double": ["arcs", "stripes"], "filled": ["quarter circles", "mid century"],
              "diagonal": ["diagonal lines", "10 print"], "hex": ["hexagon", "curves"]}[look]
    return doc, _info("truchet", "Truchet Tiles Background", full, shorts, desc, [a, b, c], bg, extra, ["truchet", "geometric background", "abstract"])


def boho_shapes(rng, W, H, pal):
    earthy = [("#C8775A", "#E3B48F", "#7A8B6F", "#F2D7B6", "#3E4A3D"), ("#D08C60", "#997B66", "#C9A690", "#797D62", "#F1DCA7"),
              ("#B5654A", "#E9C46A", "#264653", "#E7D8C9", "#8AB17D"), ("#A26769", "#D5B9B2", "#6D2E46", "#ECE2D0", "#CEBEBE")]
    cols = list(rng.choice(earthy))
    bg = rng.choice(["#F6EFE6", "#EFE6DA", "#FBF7F0", "#2E2A27"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    shapes, placed = [], []
    for _ in range(rng.randint(7, 12)):
        kind = rng.choice(["arch", "half", "circle", "rainbow", "blob", "dots"])
        for _t in range(60):                              # spread out, a little overlap at most
            x, y, r = rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.95) * H, s * rng.uniform(0.08, 0.2)
            if all(math.hypot(x - a_, y - b_) > (r + r_) * 0.85 for a_, b_, r_ in placed):
                break
        else:
            continue
        placed.append((x, y, r))
        col = rng.choice(cols)
        rot_ = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2])
        if kind == "arch":
            p = Path().M(x - r, y + r).L(x - r, y)
            p.C(x - r, y - r * 1.33, x + r, y - r * 1.33, x + r, y).L(x + r, y + r).Z()
            pen(p.rotate(rot_, x, y), fill=col)
        elif kind == "half":
            pts = [(x + r * math.cos(math.pi + q * math.pi / 30), y + r * math.sin(math.pi + q * math.pi / 30)) for q in range(31)]
            pen(polygon(pts).rotate(rot_, x, y), fill=col)
        elif kind == "circle":
            pen(circle(x, y, r * 0.6), fill=col)
        elif kind == "rainbow":                             # bands as thick arcs, so nothing behind gets painted over
            bw = r * 0.2
            for k in range(3):
                rr = r * (1 - 0.1) - k * bw * 1.05
                pts = [(x + rr * math.cos(math.pi + q * math.pi / 30), y + rr * math.sin(math.pi + q * math.pi / 30)) for q in range(31)]
                pen(smooth_open(pts).rotate(rot_, x, y), stroke=cols[(k + cols.index(col)) % len(cols)], width=bw, cap="butt")
        elif kind == "blob":
            pts = []
            ph = [rng.uniform(0, 6.28) for _ in range(2)]
            for q in range(36):
                t = q / 36 * 2 * math.pi
                rr = r * (0.8 + 0.15 * math.sin(3 * t + ph[0]) + 0.08 * math.sin(5 * t + ph[1]))
                pts.append((x + rr * math.cos(t), y + rr * math.sin(t)))
            pen(smooth_closed(pts), fill=col)
        else:
            for q in range(4):
                for k in range(4):
                    pen(circle(x + q * r * 0.3, y + k * r * 0.3, r * 0.06), fill=col)
        shapes.append(kind)
    full = ("Mid Century Boho Abstract Shapes Background, Earthy Arches, Rainbows, Half Circles and Organic Blobs, Modern Minimalist "
            "Vector Wall Art for Prints, Posters and Social Media")
    shorts = ["Boho Abstract Shapes Background", "Mid Century Boho Shapes", "Boho Shapes"]
    desc = "Earthy boho shapes: arches, rainbows, half circles, blobs and dots in a mid century modern style."
    return doc, _info("boho_shapes", "Boho Abstract Shapes", full, shorts, desc, cols, bg,
                      ["boho", "mid century", "abstract shapes", "arch", "rainbow", "minimalist", "earthy", "wall art", "organic"],
                      ["boho", "abstract shapes", "mid century"])


STYLES = {"fluid_waves": "Fluid gradient waves", "glass": "Glassmorphism", "aurora": "Aurora glow", "hex_tech": "Futuristic hexagon tech",
          "liquid_blobs": "3D liquid blobs", "pills": "Gradient pill shapes", "mesh_gradient": "Mesh gradient", "flow_lines": "Flowing lines",
          "paper_cut": "Paper cut layers", "neon_shapes": "Neon shapes", "gradient_orbs": "Gradient orbs", "op_art": "Op art optical illusion",
          "voronoi_cells": "Voronoi mosaic", "spiral_swirl": "Spiral swirl", "tunnel": "3D tunnel",
          "truchet": "Truchet arcs", "boho_shapes": "Boho mid century shapes"}
GENERATORS = {"fluid_waves": fluid_waves, "glass": glass, "aurora": aurora, "hex_tech": hex_tech, "liquid_blobs": liquid_blobs, "pills": pills,
              "mesh_gradient": mesh_gradient, "flow_lines": flow_lines, "paper_cut": paper_cut, "neon_shapes": neon_shapes,
              "gradient_orbs": gradient_orbs, "op_art": op_art, "voronoi_cells": voronoi_cells, "spiral_swirl": spiral_swirl,
              "tunnel": tunnel, "truchet": truchet, "boho_shapes": boho_shapes}
