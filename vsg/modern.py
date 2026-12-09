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
         ("#0F4C75", "#3282B8", "#BBE1FA", "Navy and Sky Blue"), ("#FF8C42", "#FF3C38", "#A23E48", "Orange and Red")]


def _vgrad(pen, x, y, w, h, c0, c1, n=40):
    for k in range(n):
        pen(rect(x, y + h * k / n, w, h / n + 1), fill=mix(c0, c1, k / (n - 1)))


def _info(style, subj, full, shorts, desc, cols, bg, extra, must):
    return {"kind": "background", "style": style, "subject": subj, "motifs": [subj.lower()],
            "tags": ["abstract", "background", "modern", "gradient", "wallpaper", "banner", "cover", "trendy", "design"] + extra,
            "colors": [bg] + list(cols), "bg": bg, "size_class": "large_digital", "title_parts": (full, shorts, desc),
            "must": must, "generic_key": "geometric"}


def fluid_waves(rng, W, H, pal):
    a, b, c, name = rng.choice(GRADS)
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
    a, b, c, name = rng.choice(GRADS)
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
    a, b, c, name = rng.choice([g for g in GRADS if g[3] != "Orange and Red"])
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
    a, b, c, name = rng.choice(GRADS)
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
    a, b, c, name = rng.choice(GRADS)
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


STYLES = {"fluid_waves": "Fluid gradient waves", "glass": "Glassmorphism", "aurora": "Aurora glow", "hex_tech": "Futuristic hexagon tech",
          "liquid_blobs": "3D liquid blobs", "pills": "Gradient pill shapes"}
GENERATORS = {"fluid_waves": fluid_waves, "glass": glass, "aurora": aurora, "hex_tech": hex_tech, "liquid_blobs": liquid_blobs, "pills": pills}
