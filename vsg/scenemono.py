"""Scene monogram letters: each letter is cut out of a little landscape (pine forest, mountains, lake, sunset, night
sky, winter) so the letter shape is the hard edge of the picture. Full A-Z alphabets or one big letter. Ideas from
the "Forest / Mountain Monogram Letters" best sellers on Design Bundles."""
import math

from .core import Doc, Shape, Path, rect, circle, polygon, mix, shade

THEMES = {
    "forest": dict(sky=["#F4E9D8", "#F2D7B6", "#EFC39A"], sun="#F28C38", mts=["#8DB3A2", "#5E8C7A", "#3E6B5A"], trees="#1F3D33",
                   ground="#2C4A3E", water=None, line="#1F3D33"),
    "mountain": dict(sky=["#DCEBF5", "#C3DDEF", "#A9CDE8"], sun="#FFFFFF", mts=["#9DB4CC", "#6F8FB0", "#3F5F85"], trees="#22384F",
                     ground="#2E4A66", water="#7FA7CC", line="#22384F"),
    "sunset": dict(sky=["#FFD29D", "#FFA76B", "#F2727F", "#B05B8B"], sun="#FFF1C1", mts=["#8E4F7E", "#6A3D6E", "#45294F"],
                   trees="#2A1A35", ground="#2A1A35", water="#C06C8A", line="#2A1A35"),
    "night": dict(sky=["#1A2342", "#212C52", "#2A3866"], sun="#FFF3C4", mts=["#3A4A7A", "#2C3A63", "#1E2A4C"], trees="#0F1629",
                  ground="#0F1629", water="#33457A", line="#0F1629", stars=True),
    "winter": dict(sky=["#EAF2F8", "#D9E8F3", "#C7DDEE"], sun="#FFFFFF", mts=["#B8CCE0", "#93AECB", "#6E8FB3"], trees="#2E4D6B",
                   ground="#F7FBFF", water=None, line="#2E4D6B", snow=True),
}


def _scene(rng, x0, y0, x1, y1, T):
    """Shapes of one little landscape filling the box."""
    w, h = x1 - x0, y1 - y0
    out = []
    n = len(T["sky"])
    for i, c in enumerate(T["sky"]):                  # each band runs to the bottom, so no seams show between them
        out.append(Shape(rect(x0, y0 + h * 0.6 * i / n, w, y1 - (y0 + h * 0.6 * i / n)), fill=c))
    if T.get("stars"):
        for _ in range(14):
            out.append(Shape(circle(rng.uniform(x0, x1), rng.uniform(y0, y0 + h * 0.4), w * rng.uniform(0.008, 0.016)), fill="#FFFFFF"))
    out.append(Shape(circle(x0 + w * rng.uniform(0.25, 0.75), y0 + h * rng.uniform(0.2, 0.32), w * 0.13), fill=T["sun"]))
    for k, c in enumerate(T["mts"]):
        base = y0 + h * (0.55 + 0.1 * k)
        pts = [(x0 - w * 0.05, y1 + 1)]
        x = x0 - w * 0.05
        while x < x1 + w * 0.05:
            peak = base - h * rng.uniform(0.12, 0.3) * (1 - 0.25 * k)
            pw = w * rng.uniform(0.18, 0.32)
            pts += [(x + pw * 0.5, peak), (x + pw, base - h * rng.uniform(0.0, 0.05))]
            if T.get("snow") or k == 0:
                out_peak = (x + pw * 0.5, peak)
            x += pw
        pts.append((x1 + w * 0.05, y1 + 1))
        out.append(Shape(polygon(pts), fill=c))
        if T.get("snow") or (k == 0 and rng.random() < 0.6):        # snow caps on the far range
            for i in range(1, len(pts) - 2, 2):
                px, py = pts[i]
                ax, ay = pts[i - 1] if i > 1 else (px - w * 0.1, py + h * 0.2)
                bx, by = pts[i + 1]
                f = 0.28
                out.append(Shape(polygon([(px, py), (px + (bx - px) * f, py + (by - py) * f), (px + (bx - px) * f * 0.5, py + (by - py) * f * 0.8),
                                          (px, py + (by - py) * f * 0.6), (px + (ax - px) * f * 0.5, py + (ay - py) * f * 0.8),
                                          (px + (ax - px) * f, py + (ay - py) * f)]), fill="#FFFFFF"))
    gy = y0 + h * 0.8
    if T.get("water") and rng.random() < 0.7:
        out.append(Shape(rect(x0, gy, w, h), fill=T["water"]))
        for i in range(4):
            yy = gy + h * (0.04 + 0.04 * i)
            xx = x0 + w * rng.uniform(0.1, 0.6)
            out.append(Shape(rect(xx, yy, w * rng.uniform(0.15, 0.35), h * 0.008), fill=mix(T["water"], "#FFFFFF", 0.4)))
        gy = y0 + h * 0.95
    out.append(Shape(rect(x0, gy, w, y1 - gy + 1), fill=T["ground"]))
    # pine trees standing on the ground line
    nt = rng.randint(5, 9)
    for i in range(nt):
        tx = x0 + w * (i + rng.uniform(0.1, 0.9)) / nt
        th = h * rng.uniform(0.18, 0.34)
        tw = th * 0.32
        base = gy + h * 0.01
        pts = [(tx, base - th)]
        for j in range(4):
            f = (j + 1) / 4
            pts += [(tx + tw * f, base - th + th * f * 0.9), (tx + tw * f * 0.4, base - th + th * f * 0.9 - th * 0.05)]
        pts = pts[:-1] + [(tx + tw * 0.12, base), (tx - tw * 0.12, base)]
        mirror = [(2 * tx - px, py) for px, py in pts[1:-2]][::-1]
        out.append(Shape(polygon(pts + mirror), fill=T["trees"]))
    return out


def _letter_path(font, ch, cx, cy, cap):
    from . import fonts
    shapes = fonts.text(font, ch, cx, cy, cap, None, "#000000", keep_case=True)[0]
    p = Path()
    for g in shapes:
        p.cmds += g.path.cmds
    return p


def scene_letters(rng, W, H, pal):
    from .clipshape import clip
    key = rng.choice(list(THEMES))
    T = THEMES[key]
    font = rng.choice(["montserrat_bold", "abril", "shrikhand", "fredoka", "bebas"])
    single = rng.random() < 0.3
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#FAF7F2"])
    doc = Doc(W, H, bg)
    m = min(W, H) * 0.07
    outline = rng.random() < 0.5
    if single:
        letters = [rng.choice("ABCDEFGHIJKLMNOPRSTW")]
        cells = [(W / 2, H / 2, W - 2 * m, H - 2 * m)]
    else:
        letters = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        n = 26
        IW, IH = W - 2 * m, H - 2 * m
        best = None
        for cols in range(4, 14):
            rows = math.ceil(n / cols)
            cw, ch = IW / cols, IH / rows
            s = min(cw / 0.85, ch)
            if best is None or s > best[0]:
                best = (s, cols, rows, cw, ch)
        _s, cols, rows, cw, ch = best
        cells = []
        for i in range(n):
            r, c = divmod(i, cols)
            in_row = min(cols, n - r * cols)
            x0 = m + (IW - in_row * cw) / 2
            cells.append((x0 + (c + 0.5) * cw, m + (r + 0.5) * ch, cw, ch))
    from . import fonts
    ws = sorted(fonts.measure(font, c, 1.0, keep_case=True) for c in letters)
    typical = ws[int(len(ws) * 0.8)] if len(ws) > 1 else ws[0]
    cap0 = min(min(c[3] for c in cells) * 0.82, min(c[2] for c in cells) * 0.92 / max(0.4, typical))   # one height for nearly every letter
    for ch_, (cx, cy, cw, chh) in zip(letters, cells):
        wide = fonts.measure(font, ch_, cap0, keep_case=True)
        lp = _letter_path(font, ch_, cx, cy, cap0 * min(1.0, cw * 1.18 / max(wide, 1)))
        if not lp.cmds:
            continue
        x0, y0, x1, y1 = lp.bbox()
        for s in clip(_scene(rng, x0 - 2, y0 - 2, x1 + 2, y1 + 2, T), lp):
            doc.add("Scenes", s)
        if outline:                                   # the outline of the merged letter, so overlapping strokes leave no inner lines
            solid = clip([Shape(rect(x0 - 4, y0 - 4, x1 - x0 + 8, y1 - y0 + 8), fill="#000000")], lp)
            for sh in solid:
                doc.add("Outlines", Shape(sh.path, stroke=T["line"], width=cap0 * 0.012, evenodd=True))
    what = f"Letter {letters[0]}" if single else "Alphabet A-Z"
    theme_word = {"forest": "Pine Forest", "mountain": "Mountain Lake", "sunset": "Sunset Mountains", "night": "Night Sky Mountains",
                  "winter": "Snowy Winter Forest"}[key]
    title = (f"{theme_word} Monogram {what}, Landscape Inside Letter" + ("s" if not single else "") +
             ", Outdoor Adventure Typography Vector, Isolated on White")
    return doc, {"kind": "ornament", "style": "scene_letters", "subject": f"{theme_word} Monogram {what}",
                 "motifs": ["monogram letters", "landscape", theme_word.lower()],
                 "tags": ["monogram", "letter", "alphabet", "typography", "landscape", "mountains", "forest", "pine trees", "nature",
                          "outdoor", "adventure", "camping", "hiking", "initial", "font", "lettering", "scenery", "wilderness", "logo", "t-shirt"],
                 "colors": T["mts"][:2] + [T["trees"]], "bg": bg, "size_class": "design_elements",
                 "title_parts": (title, [f"{theme_word} Monogram {what}", "Landscape Monogram Letters"],
                                 f"{theme_word} landscape cut into the shape of {'the letter ' + letters[0] if single else 'every letter A to Z'}."),
                 "must": ["monogram", "landscape"], "generic_key": "logo"}


STYLES = {"scene_letters": "Landscape monogram letters (scene inside each letter)"}
GENERATORS = {"scene_letters": scene_letters}
