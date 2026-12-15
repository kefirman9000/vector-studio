"""Tech year and tech banner art: the coming year loading on a HUD screen, the year in glowing digits on a circuit
board with neon corner brackets, and tech news banners (glowing tile mosaic or diagonal stripes) with copy space.
The year digits are drawn by techdigits (six lettering styles), never taken from a font, and the year is always
still ahead (futuristic styles never show this year or a past one). Flat color only."""
import math

from . import fonts
from .core import Doc, Shape, polygon, rect, rounded_rect, circle, mix, shade
from .params import S, count, blocked
from . import aiflow as AF
from . import techdigits as TD

STYLES = {
    "year_loading": "The coming year loading on a futuristic HUD screen",
    "year_circuit": "The coming year in glowing digits on a circuit board",
    "tech_banner": "Tech news banner with glowing tiles or stripes and copy space",
}


def _info(style, subject, motifs, tags, colors, bg, focus_kw, short, noun=" Background"):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors,
            "bg": bg, "size_class": "large_digital", "themed": True, "noun": noun, "tech": True, "focus_kw": focus_kw,
            "short_subject": short,
            # a style without a noun would otherwise get the map keywords (map, vector, illustration)
            **({"must": ["vector", "illustration", "background"]} if noun == "" else {})}


# ------------------------------------------------------------------ HUD clutter
def _hud_clutter(doc, rng, W, H, c1, accent, bg, keep):
    """Small interface bits all over: rows of blocks, mini bar charts, waveforms, dials, dotted rows.
    keep: (x0, y0, x1, y1) left clear for the main panel."""
    m = min(W, H)
    u = m * 0.012
    kx0, ky0, kx1, ky1 = keep
    placed = []
    for _ in range(count(400, 80, 1500)):
        pw, ph = m * rng.uniform(0.06, 0.2), m * rng.uniform(0.03, 0.09)
        x, y = rng.uniform(0, W - pw), rng.uniform(0, H - ph)
        if x < kx1 and x + pw > kx0 and y < ky1 and y + ph > ky0:
            continue
        if any(x < a + aw + u and a < x + pw + u and y < b + bh + u and b < y + ph + u for a, b, aw, bh in placed):
            continue
        placed.append((x, y, pw, ph))
        dim = rng.uniform(0.35, 0.9)
        col = mix(bg, accent if rng.random() < 0.12 else c1, dim)
        kind = rng.choice(["blocks", "blocks", "bars", "wave", "dots", "frame", "lines"])
        if kind == "blocks":                                   # rows of little squares, some lit
            n = max(3, int(pw / (u * 1.6)))
            rows = max(1, int(ph / (u * 1.6)))
            for r in range(rows):
                for k in range(n):
                    if rng.random() < 0.75:
                        lit = accent if rng.random() < 0.06 else col
                        doc.add("HUD", Shape(rect(x + k * u * 1.6, y + r * u * 1.6, u * 1.1, u * 1.1), fill=lit))
        elif kind == "bars":
            n = max(4, int(pw / (u * 1.2)))
            for k in range(n):
                bh = ph * rng.uniform(0.15, 1)
                doc.add("HUD", Shape(rect(x + k * pw / n, y + ph - bh, pw / n * 0.6, bh), fill=col))
        elif kind == "wave":
            doc.add("HUD", Shape(rect(x, y, pw, ph), stroke=mix(bg, c1, 0.3), width=u * 0.2))
            pts = [(x + pw * i / 40, y + ph / 2 + ph * 0.35 * math.sin(i * rng.uniform(0.4, 0.9)) * math.sin(i / 40 * math.pi)) for i in range(41)]
            doc.add("HUD", Shape(polygon(pts, closed=False), stroke=col, width=u * 0.25))
        elif kind == "dots":
            n = max(4, int(pw / (u * 1.2)))
            for k in range(n):
                doc.add("HUD", Shape(circle(x + k * pw / n, y + ph / 2, u * rng.choice([0.25, 0.35, 0.5])), fill=col))
        elif kind == "frame":
            doc.add("HUD", Shape(rect(x, y, pw, ph), stroke=col, width=u * 0.22))
            doc.add("HUD", Shape(rect(x + u * 0.6, y + u * 0.6, pw * rng.uniform(0.2, 0.6), u * 0.6), fill=col))
        else:
            for k in range(max(2, int(ph / (u * 1.2)))):
                doc.add("HUD", Shape(rect(x, y + k * u * 1.2, pw * rng.uniform(0.3, 1), u * 0.45), fill=col))


# ------------------------------------------------------------------ 1. the year loading
def year_loading(rng, W, H, pal):
    orange = rng.random() < 0.3
    bg = rng.choice(["#040B1E", "#061229", "#050A18"])
    c1 = rng.choice(["#3FD0FF", "#38E1FF", "#4FC3F7"])
    accent = "#FF7A3D"
    digit_col = "#FFA552" if orange else mix(c1, "#FFFFFF", 0.15)
    doc = Doc(W, H, bg)
    m = min(W, H)
    year = str(TD.future_year(rng))
    font = rng.choice(TD.FONTS)
    cx, cy = AF._focus(W, H)
    dh = S(m * rng.uniform(0.15, 0.2))
    dw = TD.width(year, dh, font)
    bw = max(dw * 1.25, W * 0.42)
    keep = (cx - bw * 0.62, cy - dh * 1.25, cx + bw * 0.62, cy + dh * 1.6)
    AF._halo(doc, "Glow", cx, cy, max(W, H) * 0.6, c1, bg, 0.24, 10)
    _hud_clutter(doc, rng, W, H, c1, accent, bg, keep)
    TD.draw(doc, "Year", year, cx, cy - dh * 0.35, dh, digit_col, bg, font, rng, slashed=rng.random() < 0.3)
    # the progress bar
    by, bh = cy + dh * 0.55, dh * 0.32
    done = rng.uniform(0.62, 0.95)
    lw = dh * 0.035
    for wmul, t in ((6, 0.15), (3, 0.35)):
        doc.add("Bar", Shape(rounded_rect(cx - bw / 2, by, bw, bh, bh * 0.15), stroke=mix(bg, c1, t), width=lw * wmul))
    doc.add("Bar", Shape(rounded_rect(cx - bw / 2, by, bw, bh, bh * 0.15), stroke=mix(c1, "#FFFFFF", 0.4), width=lw))
    pad = bh * 0.18
    fw = (bw - 2 * pad) * done
    doc.add("Bar", Shape(rounded_rect(cx - bw / 2 + pad, by + pad, fw, bh - 2 * pad, bh * 0.08), fill=mix(c1, "#FFFFFF", 0.35)))
    doc.add("Bar", Shape(rect(cx - bw / 2 + pad, by + pad, fw, (bh - 2 * pad) * 0.3), fill=mix(c1, "#FFFFFF", 0.7)))
    word = rng.choice(["loading...", "loading...", "loading...", "coming soon"])
    shapes, tw, _, _ = fonts.text("montserrat", word, 0, 0, dh * 0.24, None, c1, keep_case=True)
    tx = cx - bw / 2 + tw / 2
    for wmul, t in ((1.0, 1.0),):
        shapes, _w, _, _ = fonts.text("montserrat", word, tx, by + bh + dh * 0.32, dh * 0.24, None, mix(c1, "#FFFFFF", 0.3), keep_case=True)
        for sh in shapes:
            doc.add("Text", sh)
    pct = f"{int(done * 100)}%"
    shapes, _w, _, _ = fonts.text("montserrat_bold", pct, cx + bw / 2 - dh * 0.25, by + bh + dh * 0.32, dh * 0.2, None, mix(c1, "#FFFFFF", 0.3), keep_case=True)
    for sh in shapes:
        doc.add("Text", sh)
    return doc, _info("year_loading", rng.choice([
        f"{year} Loading Progress Bar on Futuristic HUD Screen, New Year Technology Concept",
        f"New Year {year} Loading Bar with Glowing Digits on Digital Interface",
        f"Futuristic {year} Loading Screen with Progress Bar and Data Panels"]),
        ["year " + year, "loading bar", "progress bar", "hud screen", "data panels"],
        ["new year", "happy new year", "countdown", "future", "upcoming year", "technology", "digital", "interface",
         "screen", "cyber", "neon", "glowing"], [c1, digit_col, accent], bg,
        focus_kw=[year, f"{year} loading", f"new year {year}"], short=f"{year} Loading Progress Bar on Futuristic Screen")


# ------------------------------------------------------------------ 2. the year on a circuit board
def _trace(doc, rng, x, y, L, col, bg, w, pads=True):
    """An orthogonal / 45-degree circuit trace from (x, y), with a round pad at each end."""
    pts = [(x, y)]
    d = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
    for _ in range(rng.randint(2, 4)):
        seg = L * rng.uniform(0.3, 1)
        x, y = x + d[0] * seg, y + d[1] * seg
        pts.append((x, y))
        if rng.random() < 0.5:                                 # a 45-degree jog
            j = L * 0.2
            s = rng.choice([-1, 1])
            x, y = x + (d[0] or s) * j, y + (d[1] or s) * j
            pts.append((x, y))
        d = (d[1], d[0]) if rng.random() < 0.5 else (-d[1], -d[0]) if d[0] == 0 else (d[1], -d[0])
    doc.add("Traces", Shape(polygon(pts, closed=False), stroke=col, width=w, join="miter"))
    if pads:
        for p in (pts[0], pts[-1]):
            doc.add("Traces", Shape(circle(p[0], p[1], w * 2.4), fill=bg))
            doc.add("Traces", Shape(circle(p[0], p[1], w * 2.4), stroke=col, width=w * 0.8))
    return pts


def _bracket(doc, x, y, s, sx, sy, col, bg, w):
    pts = [(x + sx * s, y), (x, y), (x, y + sy * s)]
    for wmul, t in ((6, 0.15), (3, 0.35)):
        doc.add("Brackets", Shape(polygon(pts, closed=False), stroke=mix(bg, col, t), width=w * wmul, cap="butt", join="miter"))
    doc.add("Brackets", Shape(polygon(pts, closed=False), stroke=col, width=w, cap="butt", join="miter"))
    doc.add("Brackets", Shape(polygon(pts, closed=False), stroke=mix(col, "#FFFFFF", 0.6), width=w * 0.35, cap="butt", join="miter"))


def year_circuit(rng, W, H, pal):
    bg = rng.choice(["#05080F", "#060B14", "#070A12"])
    c1 = rng.choice(["#9FE8FF", "#7FDBFF", "#B0F0FF"])
    trace = mix(bg, "#C9D6DF", 0.55)
    doc = Doc(W, H, bg)
    m = min(W, H)
    year = str(TD.future_year(rng))
    font = rng.choice(TD.FONTS)
    cx, cy = AF._focus(W, H)
    dh = S(m * rng.uniform(0.2, 0.26))
    dw = TD.width(year, dh, font)
    AF._halo(doc, "Glow", cx, cy, max(W, H) * 0.5, c1, bg, 0.14, 10)
    # circuit traces and parts everywhere but behind the year
    w = S(m * 0.0028)
    kx0, ky0, kx1, ky1 = cx - dw * 0.7, cy - dh * 0.8, cx + dw * 0.7, cy + dh * 0.8
    for _ in range(count(70, 20, 250)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if kx0 < x < kx1 and ky0 < y < ky1 or blocked(x, y, W, H):
            continue
        col = trace if rng.random() < 0.85 else rng.choice(["#3DFF8A", "#FF3D6E", "#3FD0FF"])
        pts = _trace(doc, rng, x, y, m * rng.uniform(0.05, 0.12), col, bg, w)
        if any(kx0 < px < kx1 and ky0 < py < ky1 for px, py in pts):
            continue
        if rng.random() < 0.25:                                # a part on the trace: chip or resistor pills
            px, py = pts[len(pts) // 2]
            if rng.random() < 0.5:
                doc.add("Parts", Shape(rect(px - m * 0.02, py - m * 0.012, m * 0.04, m * 0.024), fill=bg))
                doc.add("Parts", Shape(rect(px - m * 0.02, py - m * 0.012, m * 0.04, m * 0.024), stroke=col, width=w))
            else:
                for k in range(4):
                    doc.add("Parts", Shape(rounded_rect(px - m * 0.03 + k * m * 0.016, py - m * 0.008, m * 0.012, m * 0.016, m * 0.006), stroke=col, width=w * 0.8))
    # neon corner brackets
    neon = ["#FF2FB3", "#FFE14D", "#3FD0FF", "#7A5CFF"]
    rng.shuffle(neon)
    corners = [(W * 0.08, H * 0.2, 1, -1), (W * 0.6, H * 0.08, 1, 1), (W * 0.88, H * 0.72, -1, 1), (W * 0.25, H * 0.9, 1, -1)]
    for (x, y, sx, sy), col in zip(rng.sample(corners, rng.randint(2, 4)), neon):
        if not blocked(x, y, W, H):
            _bracket(doc, x, y, m * rng.uniform(0.07, 0.12), sx, sy, col, bg, S(m * 0.007))
    TD.draw(doc, "Year", year, cx, cy, dh, c1, bg, font, rng)
    return doc, _info("year_circuit", rng.choice([
        f"{year} Glowing Digits on Dark Circuit Board with Neon Corner Brackets",
        f"New Year {year} Technology Background, Futuristic Digits over Electronic Circuits",
        f"Futuristic {year} Number with Circuit Board Traces and Glowing Neon Accents"]),
        ["year " + year, "circuit board", "neon brackets", "glowing digits", "electronic traces"],
        ["new year", "happy new year", "technology", "future", "digital", "electronics", "cyber", "innovation",
         "upcoming year", "hardware", "neon"], [c1, trace] + neon[:1], bg,
        focus_kw=[year, f"{year} technology", f"new year {year}"], short=f"{year} Glowing Digits on Circuit Board")


# ------------------------------------------------------------------ 3. tech news banner
def tech_banner(rng, W, H, pal):
    tiles = rng.random() < 0.65
    m = min(W, H)
    if tiles:
        bg = rng.choice(["#0A0F5C", "#0B1A6B", "#120B5E"])
        c1, c2 = rng.choice([("#3D6BFF", "#7FDBFF"), ("#5B4BFF", "#FF7AD9"), ("#2E7BFF", "#5CE1E6")])
        doc = Doc(W, H, bg)
        AF._halo(doc, "Glow", W * 0.75, H * 0.55, max(W, H) * 0.6, c1, bg, 0.3, 10)
        # a mosaic of rounded tiles on the right, brighter toward a horizontal light streak
        side = m * rng.uniform(0.09, 0.13)
        gap = side * 0.12
        sy = H * rng.uniform(0.45, 0.65)
        x = W * rng.uniform(0.4, 0.48)
        while x < W:
            y = (sy % (side + gap)) - side
            while y < H:
                right = (x - W * 0.45) / (W * 0.55)
                if rng.random() < 0.15 + 0.6 * min(1, right * 1.6):     # fewer tiles toward the copy space
                    d = abs(y + side / 2 - sy) / H
                    t = max(0.05, min(1, (1 - d * 2.2) * (0.3 + 0.7 * right) * rng.uniform(0.6, 1.2)))
                    doc.add("Tiles", Shape(rounded_rect(x, y, side, side, side * 0.18), fill=mix(bg, mix(c1, c2, rng.random() * 0.4), 0.15 + 0.6 * t)))
                y += side + gap
            x += side + gap
        lw = S(m * 0.004)
        for k in range(rng.randint(2, 4)):                     # light streaks shooting across
            y = sy + rng.uniform(-0.05, 0.05) * H
            x0 = W * rng.uniform(0.3, 0.6)
            AF._glow_line(doc, "Streaks", [(x0, y), (W * 1.02, y)], c2 if k else mix(c2, "#FFFFFF", 0.4), lw * rng.uniform(0.6, 1.4), bg)
        AF._dust(doc, rng, W, H, c2, bg, 40, area=(W * 0.45, 0, W, H))
        subject = rng.choice(["Tech News Banner Background with Glowing Blue Tiles, Light Streaks and Copy Space",
                              "Technology Header Background, Glowing Square Tile Mosaic with Light Beam and Copy Space",
                              "Digital Tech Banner with Glowing Rounded Tiles on Deep Blue and Space for Text"])
        motifs = ["glowing tiles", "light streak", "mosaic", "copy space"]
        colors = [c1, c2]
    else:
        bg = rng.choice(["#0E2A57", "#13306A", "#0B2348"])
        c1 = shade(bg, 0.18)
        doc = Doc(W, H, bg)
        stripe = m * rng.uniform(0.035, 0.06)
        x = W * rng.uniform(0.35, 0.55)
        k = 0
        while x < W + H:                                       # diagonal stripes on the right, fading in from the left
            if k % 2 == 0:
                t = min(1, (x - W * 0.35) / (W * 0.3))
                doc.add("Stripes", Shape(polygon([(x, 0), (x + stripe, 0), (x + stripe - H, H), (x - H, H)]), fill=mix(bg, c1, max(0.2, t))))
            x += stripe
            k += 1
        subject = rng.choice(["Tech News Banner Background with Bold Diagonal Stripes and Copy Space",
                              "Navy Blue Diagonal Stripe Header Background for News, Podcast or Tech Show",
                              "Bold Diagonal Stripes Banner on Blue with Copy Space for Headlines"])
        motifs = ["diagonal stripes", "copy space", "banner"]
        colors = [bg, c1]
    return doc, _info("tech_banner", subject, motifs,
                      ["tech news", "news banner", "header", "podcast cover", "technology", "digital", "blue", "website header",
                       "presentation background", "headline", "media"], colors, bg,
                      focus_kw=["tech news", "news banner", "tech banner"],
                      short="Tech News Banner Background with Copy Space", noun="")



# ------------------------------------------------------------------ 4. glitch screen (after xscreensaver's "nvidia")
def _glyphs(rng, n=5, gw=8, gh=18):
    """Corrupted character cells: each a scatter of 2x2 specks on an 8 x 18 cell (now and then blank), like a
    graphics card stuck in a broken text mode. Coordinates as fractions of the cell."""
    out = []
    for _ in range(n):
        if rng.random() < 1 / 40:
            out.append([])
            continue
        out.append([((rng.randrange(gw - 2) & ~1) / gw, (rng.randrange(gh - 2) & ~1) / gh) for _ in range(gw * gh // 16)])
    return out


def _spatter(rng, grid, rows, cols, ncolors, nglyphs, fill=False):
    """One burst of corruption (after jwz's nvspatter in xscreensaver's bsod.c): a run of cells takes one
    foreground, background and glyph; some runs are noisy (every cell random); some copy a stretch along."""
    mx = rows * cols
    frm = 0 if fill else rng.randrange(mx - 1)
    ln = mx if fill else rng.randrange(cols * 4)
    to = min(mx, frm + ln)
    noisy = rng.randrange(4) == 0
    diag = False if (noisy or fill) else rng.randrange(4) == 0
    fg, bgc, bit = rng.randrange(ncolors), rng.randrange(ncolors), rng.randrange(nglyphs)
    blink = rng.randrange(4) == 0
    if diag:
        src = rng.randrange(mx)
        ln2 = cols // 2 - rng.randrange(5)
        j = src
        for i in range(frm, to):
            if j > src + ln2 or j >= mx:
                j = src
            grid[j] = grid[i]
            j += 1
        return
    for i in range(frm, to):
        grid[i] = (fg, bgc, bit, blink)
        if noisy:
            fg, bgc = rng.randrange(ncolors), rng.randrange(ncolors)
            blink = rng.randrange(8) == 0


def _pal16(rng):
    """Sixteen colors: fully random like the original, or neon on near-black, or one hue's shades."""
    import colorsys
    mode = rng.choice(["random", "neon", "neon", "mono"])
    if mode == "random":
        return ["#%02X%02X%02X" % (rng.randrange(256), rng.randrange(256), rng.randrange(256)) for _ in range(16)]
    if mode == "neon":
        cols = ["#000000", "#05050A", "#0A0A14", "#101018"]
        for _ in range(12):
            r, g, b = colorsys.hsv_to_rgb(rng.random(), rng.uniform(0.6, 1), rng.uniform(0.75, 1))
            cols.append("#%02X%02X%02X" % (int(r * 255), int(g * 255), int(b * 255)))
        return cols
    h = rng.random()
    out = []
    for k in range(16):
        r, g, b = colorsys.hsv_to_rgb(h + rng.uniform(-0.04, 0.04), rng.uniform(0.4, 1), k / 15)
        out.append("#%02X%02X%02X" % (int(r * 255), int(g * 255), int(b * 255)))
    return out


def glitch_screen(rng, W, H, pal):
    cols = rng.choice([64, 80, 80, 96])
    cw = W / cols
    ch = cw * 18 / 8
    rows = int(H / ch) + 1
    colors = _pal16(rng)
    glyphs = _glyphs(rng)
    grid = [(0, 0, 0, False)] * (rows * cols)
    _spatter(rng, grid, rows, cols, 16, len(glyphs), fill=True)
    for _ in range(count(20, 8, 60)):
        _spatter(rng, grid, rows, cols, 16, len(glyphs))
    tick = rng.randrange(2)
    bgs, fgs = {}, {}                                          # one compound shape per color: small, fast files
    for r in range(rows):
        c = 0
        while c < cols:                                        # backgrounds as runs along each row
            fg, bgc, bit, blink = grid[r * cols + c]
            back = fg if blink and tick else bgc
            run = c
            while run + 1 < cols:
                f2, b2, _bt, bl2 = grid[r * cols + run + 1]
                if (f2 if bl2 and tick else b2) != back:
                    break
                run += 1
            bgs.setdefault(colors[back], []).append(rect(c * cw, r * ch, (run - c + 1) * cw + 0.5, ch + 0.5))
            c = run + 1
        for c in range(cols):
            fg, bgc, bit, blink = grid[r * cols + c]
            front = bgc if blink and tick else fg
            if colors[front] == colors[bgc if not (blink and tick) else fg]:
                continue
            for gx, gy in glyphs[bit]:
                fgs.setdefault(colors[front], []).append(rect(c * cw + gx * cw, r * ch + gy * ch, cw * 0.25, ch * 2 / 18))
    doc = Doc(W, H, colors[0])
    for layer, group in (("Bg", bgs), ("Glyphs", fgs)):
        for col, parts in group.items():
            path = parts[0]
            for p in parts[1:]:
                path = path.extend(p)
            doc.add(layer, Shape(path, fill=col))
    year = None
    if rng.random() < 0.6:                                     # the coming year breaking through on black bands
        year = str(TD.future_year(rng))
        font = rng.choice(["pixel", "dotmatrix", "segment", "techno"])
        m = min(W, H)
        dh = S(m * rng.uniform(0.18, 0.26))
        dw = TD.width(year, dh, font)
        cx, cy = AF._focus(W, H)
        y0 = int((cy - dh * 0.85) / ch)
        y1 = int((cy + dh * 0.85) / ch) + 1
        for r in range(y0, y1):                                # black bands, each shifted a little: torn scanlines
            off = rng.choice([0, 0, 1, -1, 2, -2]) * cw
            doc.add("Band", Shape(rect(cx - dw * 0.62 + off, r * ch, dw * 1.24, ch + 0.5), fill="#000000"))
        col = rng.choice(["#3DFF8A", "#3FD0FF", "#FF3DD6", "#FFE14D", "#FFFFFF"])
        TD.draw(doc, "Year", year, cx, cy, dh, col, "#000000", font, rng)
        for _ in range(rng.randint(2, 5)):                     # a few corrupted slices through the year
            r = rng.randrange(max(1, y0), y1)
            doc.add("Year", Shape(rect(cx - dw * 0.55 + rng.uniform(-0.1, 0.1) * dw, r * ch, dw * rng.uniform(0.2, 0.6), ch * 0.5),
                                  fill=rng.choice(colors[4:])))
    subject = (f"{year} Glitch Screen, Corrupted Pixel Text Mode Noise with the Year Breaking Through" if year else
               rng.choice(["Glitch Screen Background, Corrupted Graphics Card Text Mode with Colorful Pixel Noise",
                           "Digital Glitch Pixel Noise Background, Broken Screen Text Mode Corruption",
                           "Colorful Data Corruption Glitch Pattern, Retro Computer Screen Error Background"]))
    tags = ["glitch", "pixel noise", "data corruption", "screen error", "retro computer", "text mode", "digital art",
            "cyberpunk", "8 bit", "static", "malfunction", "abstract"]
    return doc, _info("glitch_screen", subject, ["glitch", "corrupted text mode", "pixel noise"] + (["year " + year] if year else []),
                      tags + (["new year", "future"] if year else []), [colors[5], colors[9]], colors[0],
                      focus_kw=([year, f"{year} glitch"] if year else []) + ["glitch", "pixel glitch"],
                      short=(f"{year} Glitch Screen with Pixel Noise" if year else "Glitch Screen Pixel Noise Background"), noun="")


GENERATORS = {"year_loading": year_loading, "year_circuit": year_circuit, "tech_banner": tech_banner,
              "glitch_screen": glitch_screen}
STYLES["glitch_screen"] = "Glitch screen: corrupted text-mode pixel noise (after xscreensaver's nvidia), sometimes with the year"


# ------------------------------------------------------------------ 5. Y2K "coming soon" promo screen
# name, background, bar, band, lines: the classic blue first, then other late-90s / 2000s looks
Y2K_SCHEMES = [
    ("Classic Blue", "#2A2FB0", "#E0408C", "#F5C542", "#F5C542"),
    ("Deep Violet", "#3A1C8C", "#FF5FA2", "#7FE7FF", "#7FE7FF"),
    ("Teal Orange", "#0B5E6E", "#FF7A3D", "#FFD166", "#FFD166"),
    ("Midnight Neon", "#12143A", "#FF2FB3", "#3FD0FF", "#3FD0FF"),
    ("Lime Purple", "#4B1E8C", "#2EC4B6", "#C6FF4D", "#C6FF4D"),
    ("Cherry Gold", "#7E1630", "#FF5C8A", "#FFC94D", "#FFC94D"),
    ("Emerald", "#0E4D3A", "#7CFFB2", "#FFE14D", "#FFE14D"),
    ("Sunset", "#3A1C71", "#FF6F61", "#FFB347", "#FFB347"),
    ("Chrome", "#4A5878", "#B8C6FF", "#E8ECF4", "#DDE3EE"),
    ("Aqua Pink", "#0A5D8C", "#FF8FC7", "#8FF0FF", "#8FF0FF"),
]
Y2K_TEXT = [("Coming Soon", ["TO OWN ON", "DVD & VIDEO"]), ("Coming Soon", ["STAY", "TUNED"]),
            ("Now Available", ["ON DVD", "& VIDEO"]), ("Coming Soon", ["ONLY IN", "THEATERS"]), ("Coming Soon", None)]


def y2k_promo(rng, W, H, pal):
    """A late-90s / 2000s home-video promo card: deep blue with soft blobs, see-through pink bar, yellow band and
    white glow block (their overlaps blended by hand, since vectors can't be see-through), thin yellow lines, a
    light 'Coming Soon' and caps lettering on the band."""
    scheme, bg, pink, yellow, line_col = rng.choice(Y2K_SCHEMES) if rng.random() > 0.3 else Y2K_SCHEMES[0]
    white = "#FFFFFF"
    doc = Doc(W, H, bg)
    m = min(W, H)
    for _ in range(rng.randint(4, 7)):                         # soft lighter and darker blobs of the background's own hue
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        col = rng.choice([shade(bg, 0.25), shade(bg, 0.4), shade(bg, -0.35), mix(bg, pink, 0.25)])
        AF._halo(doc, "Blobs", x, y, m * rng.uniform(0.25, 0.5), col, bg, rng.uniform(0.5, 0.8), 10)
    fl = rng.random() < 0.5                                    # mirror the layout now and then

    def X(v):
        return W - v * W if fl else v * W
    bar = sorted((X(rng.uniform(0.68, 0.74)), X(rng.uniform(0.8, 0.86))))
    glow = sorted((X(rng.uniform(0.6, 0.66)), X(0.99)))
    gy = (H * rng.uniform(0.06, 0.12), H * rng.uniform(0.34, 0.4))
    band = sorted((X(rng.uniform(0.1, 0.16)), X(rng.uniform(0.78, 0.82))))
    by = (H * rng.uniform(0.54, 0.58), H * rng.uniform(0.72, 0.76))

    def ramp(x, a, b, rising):
        t = (x - a) / max(1e-6, b - a)
        return t if rising else 1 - t

    def color(x, y):
        c, hit = bg, False
        if bar[0] <= x <= bar[1]:
            c, hit = mix(c, pink, 0.78), True
        if band[0] <= x <= band[1] and by[0] <= y <= by[1]:    # the band fades in from its outer end
            c, hit = mix(c, mix(yellow, "#FFF3C4", 0.25), 0.4 + 0.42 * ramp(x, band[0], band[1], not fl)), True
        if glow[0] <= x <= glow[1] and gy[0] <= y <= gy[1]:    # the glow block brightens toward the edge
            c, hit = mix(c, white, 0.85 * ramp(x, glow[0], glow[1], not fl) ** 1.3), True
        return c if hit else None
    xs = {0.0, W, *bar, *glow, *band}
    for a, b in (glow, band):                                  # strips across the fades
        for k in range(1, 72):
            xs.add(a + (b - a) * k / 72)
    xs = sorted(xs)
    ys = sorted({0.0, H, *gy, *by})
    ov = W * 0.0015                                            # each strip overlaps the next: no hairline seams
    for y0, y1 in zip(ys, ys[1:]):
        run = None
        for x0, x1 in zip(xs, xs[1:]):
            c = color((x0 + x1) / 2, (y0 + y1) / 2)
            if run and run[2] == c:
                run[1] = x1
                continue
            if run and run[2]:
                doc.add("Panels", Shape(rect(run[0], y0, run[1] - run[0] + ov, y1 - y0 + ov), fill=run[2]))
            run = [x0, x1, c]
        if run and run[2]:
            doc.add("Panels", Shape(rect(run[0], y0, run[1] - run[0] + 0.5, y1 - y0 + 0.5), fill=run[2]))
    lw = S(m * 0.003)                                          # thin yellow lines across it all
    lines = [[(X(0.09), 0), (X(0.09), H)], [(bar[1] + W * 0.01, 0), (bar[1] + W * 0.01, H)],
             [(X(0.38), gy[1] + H * 0.02), (X(1.0), gy[1] + H * 0.02)], [(X(0.0), by[1] + H * 0.1), (X(0.72), by[1] + H * 0.1)]]
    for pts in lines:
        doc.add("Lines", Shape(polygon(pts, closed=False), stroke=mix(bg, line_col, 0.45), width=lw * 3))
        doc.add("Lines", Shape(polygon(pts, closed=False), stroke=line_col, width=lw))
    if rng.random() < 0.35:                                    # a blank card: the buyer adds their own words
        return doc, _info("y2k_promo", rng.choice([
            "Retro Y2K Promo Screen Background with Copy Space, Late 90s Home Video Style Blue with Yellow Lines",
            "Blank 2000s Style Promo Card Background, Nostalgic VHS and DVD Era Light Bars with Space for Text",
            "Nostalgic 90s Video Promo Background with Pink and Yellow Light Panels and Copy Space"]),
            ["promo screen", "copy space", "yellow lines", "light bars", "blank card"],
            ["y2k", "2000s", "90s", "retro", "nostalgia", "vhs", "dvd", "home video", "promo", "trailer", "announcement",
             "template", "blue", "vintage tv"], [bg, pink, yellow], bg,
            focus_kw=["y2k", "retro promo background", "copy space"], short="Retro Y2K Promo Background with Copy Space", noun="")
    head, sub = rng.choice(Y2K_TEXT)
    if sub is None:
        sub = ["IN", str(TD.future_year(rng))]
    cap = m * rng.uniform(0.11, 0.14)
    tx = X(0.12)
    shapes, tw, _, _ = fonts.text("josefin", head, 0, 0, cap, W * 0.6, "#FFFFFF", keep_case=True)
    hx = tx + tw / 2 if not fl else tx - tw / 2
    for dx, col in ((lw * 1.5, mix(bg, "#9FB4FF", 0.6)), (0, "#E8EEFF")):
        shapes, _w, _, _ = fonts.text("josefin", head, hx + dx, H * 0.25 + dx, cap, W * 0.6, col, keep_case=True)
        for sh in shapes:
            doc.add("Title", sh)
    sc = (by[1] - by[0]) * 0.3
    for k, line in enumerate(sub):
        y = by[0] + (by[1] - by[0]) * (0.3 + 0.42 * k)
        shapes, sw, _, _ = fonts.text("montserrat_bold", line, 0, 0, sc, W * 0.6, "#FFFFFF", keep_case=True)
        lx = band[0] + (band[1] - band[0]) * 0.22 + sw / 2 + k * sc * 1.2 if not fl else band[1] - (band[1] - band[0]) * 0.22 - sw / 2 - k * sc * 1.2
        for dx, col in ((lw * 2, mix(bg, "#000000", 0.4)), (0, "#FFFFFF")):
            shapes, _w, _, _ = fonts.text("montserrat_bold", line, lx + dx, y + dx, sc, W * 0.6, col, keep_case=True)
            for sh in shapes:
                doc.add("Text", sh)
    words = f"{head} {' '.join(sub)}".title()
    return doc, _info("y2k_promo", rng.choice([
        f"Retro Y2K {head} Promo Screen, Late 90s Home Video Style Blue Background with Yellow Lines",
        f"2000s Style {head} Card, Nostalgic VHS and DVD Era Promo with Pink and Yellow Light Bars",
        f"Nostalgic 90s Video Promo Background, {words} on Blue with Soft Light Panels"]),
        ["coming soon" if head == "Coming Soon" else "now available", "promo screen", "yellow lines", "light bars"],
        ["y2k", "2000s", "90s", "retro", "nostalgia", "vhs", "dvd", "home video", "promo", "trailer", "announcement",
         "teaser", "blue", "vintage tv"], [bg, pink, yellow], bg,
        focus_kw=["y2k", "coming soon" if head == "Coming Soon" else "now available", "retro promo"],
        short=f"Retro Y2K {head} Promo Screen", noun="")


POSTER_STYLES = {"y2k_promo": "Y2K 'coming soon' home video promo screen"}
POSTER_GENERATORS = {"y2k_promo": y2k_promo}
