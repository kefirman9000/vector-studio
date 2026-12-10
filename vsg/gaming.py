"""Video games: controller doodles, pixel-art items and a neon arcade poster. Generic designs only:
no characters, logos or anything resembling a real game."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance
from .params import S, cells, count, blocked, get
from .layout import points
from .lettering import text

STYLES = {
    "controllers": "Game controller doodles",
    "pixels": "Pixel art items",
    "arcade": "Neon arcade poster",
}

NEON = ["#FF2E88", "#00E5FF", "#B388FF", "#76FF03", "#FFEA00", "#FF6D00"]

# 8x8 / 9x9 pixel sprites: . empty, 1 main, 2 shade, 3 light
SPRITES = {
    "heart": ["..11.11..", ".1311111.", "113111111", "111111112", "111111112", ".1111112.", "..11112..", "...112...", "....1...."],
    "coin": ["..1111..", ".133211.", "13312211", "13312211", "13312211", "13312211", ".122211.", "..1111.."],
    "star": ["....1....", "....1....", "...131...", "111131111", ".1113111.", "..11111..", "..11.11..", ".11...11.", ".1.....1."],
    "gem": ["..1111..", ".133211.", "13332221", ".1322221", "..12221.", "...121..", "....1...", "........"],
    "potion": ["...22...", "...11...", "..1331..", ".133111.", "13311112", "13111112", ".111112.", "..2222.."],
    "key": ["..111....", ".1...1...", ".1...1...", "..111....", "...1.....", "...11....", "...1.....", "...111...", "........."],
    "sword": ["......11", ".....131", "....131.", "...131..", "2.131...", ".212....", ".22.....", "2..2...."],
    "shield": ["11111111", "13333331", "13311331", "13311331", "13333331", ".133331.", "..1331..", "...11..."],
}
SPRITE_COLORS = {"heart": "#FF1744", "coin": "#FFC400", "star": "#FFEA00", "gem": "#00E5FF", "potion": "#D500F9", "key": "#FFB300",
                 "sword": "#B0BEC5", "shield": "#2979FF"}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["video game", "gaming", "gamer", "retro game", "esports"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 9, "ss_categories": ["Technology", "Backgrounds/Textures"]}


def sprite(doc, name, x, y, px, col=None):
    rows = SPRITES[name]
    col = col or SPRITE_COLORS[name]
    pal = {"1": col, "2": shade(col, -0.3), "3": mix(col, "#FFFFFF", 0.55)}
    h, w = len(rows), len(rows[0])
    for j, row in enumerate(rows):
        i = 0
        while i < w:
            ch = row[i]
            if ch == ".":
                i += 1
                continue
            k = i
            while k < w and row[k] == ch:
                k += 1
            doc.add("Pixels", Shape(rect(x + (i - w / 2) * px, y + (j - h / 2) * px, (k - i) * px + 0.5, px + 0.5), fill=pal[ch]))
            i = k


def _R(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def gamepad(doc, x, y, s, a, col):
    T = _R(x, y, a)
    body = [T(-s * 0.45, s * 0.25), T(-s * 0.48, -s * 0.05), T(-s * 0.3, -s * 0.2), T(s * 0.3, -s * 0.2), T(s * 0.48, -s * 0.05), T(s * 0.45, s * 0.25),
            T(s * 0.3, s * 0.3), T(s * 0.15, s * 0.12), T(-s * 0.15, s * 0.12), T(-s * 0.3, s * 0.3)]
    doc.add("Pads", Shape(smooth_closed(body, tension=0.7), fill=col))
    cx, cy = T(-s * 0.25, -s * 0.02)
    doc.add("Pads", Shape(rect(cx - s * 0.03, cy - s * 0.09, s * 0.06, s * 0.18), fill=shade(col, -0.45)))
    doc.add("Pads", Shape(rect(cx - s * 0.09, cy - s * 0.03, s * 0.18, s * 0.06), fill=shade(col, -0.45)))
    for (u, v, c) in ((0.22, -0.08, "#FF5252"), (0.3, -0.0, "#FFEB3B"), (0.22, 0.06, "#69F0AE"), (0.14, -0.0, "#40C4FF")):
        doc.add("Pads", Shape(circle(*T(u * s, v * s), s * 0.035), fill=c))


def joystick(doc, x, y, s, a, col):
    doc.add("Pads", Shape(rounded_rect(x - s * 0.35, y + s * 0.1, s * 0.7, s * 0.28, s * 0.06), fill=col))
    doc.add("Pads", Shape(polygon([(x - s * 0.03, y + s * 0.12), (x - s * 0.03, y - s * 0.25), (x + s * 0.03, y - s * 0.25), (x + s * 0.03, y + s * 0.12)]),
                          fill="#37474F"))
    doc.add("Pads", Shape(circle(x, y - s * 0.3, s * 0.1), fill="#FF1744"))
    doc.add("Pads", Shape(circle(x + s * 0.2, y + s * 0.2, s * 0.05), fill="#FFEA00"))


def headset(doc, x, y, s, a, col):
    doc.add("Pads", Shape(smooth_open([(x - s * 0.28, y + s * 0.05), (x - s * 0.28, y - s * 0.15), (x, y - s * 0.35), (x + s * 0.28, y - s * 0.15),
                                       (x + s * 0.28, y + s * 0.05)]), stroke=shade(col, -0.3), width=s * 0.06, cap="round"))
    for sx in (-1, 1):
        doc.add("Pads", Shape(rounded_rect(x + sx * s * 0.3 - s * 0.1, y - s * 0.05, s * 0.2, s * 0.3, s * 0.08), fill=col))
    doc.add("Pads", Shape(smooth_open([(x - s * 0.3, y + s * 0.2), (x - s * 0.2, y + s * 0.35), (x - s * 0.05, y + s * 0.35)]), stroke=shade(col, -0.3),
                          width=s * 0.035, cap="round"))
    doc.add("Pads", Shape(circle(x - s * 0.04, y + s * 0.35, s * 0.04), fill=shade(col, -0.3)))


def vr(doc, x, y, s, a, col):
    doc.add("Pads", Shape(polygon([(x - s * 0.45, y - s * 0.02), (x + s * 0.45, y - s * 0.02)], closed=False), stroke="#37474F", width=s * 0.05))
    doc.add("Pads", Shape(rounded_rect(x - s * 0.36, y - s * 0.17, s * 0.72, s * 0.34, s * 0.1), fill=col))
    doc.add("Pads", Shape(rounded_rect(x - s * 0.3, y - s * 0.11, s * 0.6, s * 0.18, s * 0.07), fill=shade(col, -0.45)))
    doc.add("Pads", Shape(ellipse(x - s * 0.15, y - s * 0.05, s * 0.08, s * 0.025), fill=mix(col, "#FFFFFF", 0.6)))


PADS = [gamepad, gamepad, joystick, headset, vr]


def controllers(rng, W, H, pal):
    bg = rng.choice(["#1A1033", "#0F172A", "#F3F0FF", "#EDF7FF", "#111111"])
    cols = [c for c in NEON + pal.colors if contrast(c, bg) > 2.0] or NEON
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.14, 0.19))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        if rng.random() < 0.2:
            sprite(doc, rng.choice(list(SPRITES)), x, y, cell * 0.05)
        else:
            rng.choice(PADS)(doc, x, y, cell * 0.9, rng.uniform(-0.6, 0.6) * tilt, rng.choice(cols))
    return doc, _info("controllers", "Video Game Controllers Doodles", ["game controller", "gamepad", "joystick", "gaming headset", "vr headset"],
                      ["console", "play", "streaming", "virtual reality", "game night", "entertainment"], cols[:3], bg)


def pixels(rng, W, H, pal):
    bg = rng.choice(["#1B1B2F", "#2D1B4E", "#0E2A3B", "#F5F0E1", "#E8F4FF"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.11, 0.15))
    pts, tilt, _ = points(rng, W, H, cell, 400)
    names = list(SPRITES)
    for (x, y) in pts:
        sprite(doc, rng.choice(names), x, y, cell * 0.075)
    if luminance(bg) < 0.3:
        for _ in range(count(60, 0, 600)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if not blocked(x, y, W, H):
                p = cell * 0.04
                doc.add("Stars", Shape(rect(x, y, p, p), fill=mix("#FFFFFF", bg, 0.4)))
    return doc, _info("pixels", "Pixel Art Game Items", ["pixel art", "8 bit", "pixel heart", "coin", "game items"],
                      ["retro gaming", "arcade", "16 bit", "rpg", "old school", "pixelated"], ["#FF1744", "#FFC400"], bg)


def arcade(rng, W, H, pal):
    bg = rng.choice(["#0B0221", "#120024", "#05051A", "#140A2E"])
    doc = Doc(W, H, bg)
    c1, c2 = rng.sample(NEON, 2)
    hz = H * 0.62
    lw = min(W, H) * 0.003
    for i in range(-14, 15):
        doc.add("Grid", Shape(polygon([(W / 2 + i * W * 0.01, hz), (W / 2 + i * W * 0.16, H * 1.02)], closed=False), stroke=mix(c2, bg, 0.45), width=lw, cap="butt"))
    for j in range(1, 10):
        y = hz + (H - hz) * (j / 9) ** 2
        doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=mix(c2, bg, 0.45), width=lw, cap="butt"))
    word = rng.choice(["GAME OVER", "LEVEL UP", "PRESS START", "PLAYER 1", "GAME ON", "NEXT LEVEL", "HIGH SCORE"])
    cs = get().copy_space
    ty = {"top": 0.7, "bottom": 0.3}.get(cs, 0.36) * H
    hh = min(H * 0.18, W * 0.75 / max(5, len(word)) * 1.2)
    for k, (dx, col, sw) in enumerate(((hh * 0.07, c2, 2.4), (0, mix(c1, "#FFFFFF", 0.2), 2.0))):
        for sh in text(word, W / 2 + dx, ty + dx, hh, W * 0.82, col, sw)[0]:
            doc.add("Title" if k else "Glow", sh)
    for sh in text(rng.choice(["INSERT COIN", "1UP", "READY", "CONTINUE"]), W / 2, ty + hh * 1.1, hh * 0.3, W * 0.4, c2, 1.2)[0]:
        doc.add("Sub", sh)
    for _ in range(count(6, 0, 40)):
        x, y = rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.55) * H
        if abs(y - ty) < hh * 1.3 or blocked(x, y, W, H):
            continue
        sprite(doc, rng.choice(["heart", "coin", "star", "gem"]), x, y, min(W, H) * 0.008)
    return doc, _info("arcade", f"Neon Arcade {word.title()} Poster", [word.lower(), "neon arcade", "retro gaming", "pixel art", "synthwave grid"],
                      ["80s", "game screen", "cyberpunk", "gamer", "retro wave", "game room"], [c1, c2], bg)


GENERATORS = {"controllers": controllers, "pixels": pixels, "arcade": arcade}


from . import iso as _iso3      # noqa: E402  isometric scenes for this category
STYLES["iso_game_level"] = _iso3._i3.STYLES["iso_game_level"]
GENERATORS["iso_game_level"] = _iso3._i3.game_level


from . import gaming2 as _g2      # noqa: E402  arcade screens drawn with a real pixel font, five scene types
GENERATORS["arcade"] = _g2.game_screen

# more pixel sprites (9x9 or 8x8): . empty, 1 main, 2 shade, 3 light
SPRITES.update({
    "bomb": [".....2.3.", "....2....", "...111...", "..13111..", ".1311111.", ".1111112.", ".1111112.", "..11122..", "...222..."],
    "crown": ["1...1...1", "11.111.11", "131131131", "111111111", "122222221", "111111111", "........."],
    "apple": ["....2....", "...2.11..", "..111111.", ".13111112", ".11111112", ".11111112", "..111112.", "...1.12..", "........."],
    "skull": ["..11111..", ".1311111.", "113111111", "1..1.1..1", "1..1.1..1", "111111111", ".1111111.", "..1.1.1..", "..1.1.1.."],
    "bolt": ["....111", "...131.", "..131..", ".1111..", "...11..", "..12...", ".12....", ".2....."],
    "chest": [".2222222.", "211111112", "213333312", "222212222", "211131112", "211111112", "222222222"],
    "trophy": ["1.11111.1", "1.13111.1", ".1131111.", "..11111..", "...111...", "....1....", "...111...", "..22222.."],
    "flag": ["1.......", "13333...", "1333333.", "1333333.", "13333...", "1.......", "1.......", "2......."],
})
SPRITE_COLORS.update({"bomb": "#37474F", "crown": "#FFC400", "apple": "#E53935", "skull": "#ECEFF1", "bolt": "#FFEA00",
                      "chest": "#A1887F", "trophy": "#FFC400", "flag": "#7CB342"})
_pixels_classic = pixels


def _pixels(rng, W, H, pal):
    """Pixel items scattered (the classic look), laid out as an RPG inventory, or a few big sprites."""
    look = rng.choice(["scatter", "inventory", "big"])
    if look == "scatter":
        return _pixels_classic(rng, W, H, pal)
    bg = rng.choice(["#1B1B2F", "#2D1B4E", "#0E2A3B", "#F5F0E1", "#E8F4FF", "#102A43", "#2B2D42"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    names = list(SPRITES)
    rng.shuffle(names)
    if look == "inventory":
        cols = rng.choice([5, 6, 7])
        rows = 3 if H < W else 5
        cell = min(W * 0.86 / cols, H * 0.8 / rows)
        x0, y0 = W / 2 - cols * cell / 2, H / 2 - rows * cell / 2
        frame = mix("#FFFFFF", bg, 0.75) if luminance(bg) < 0.4 else shade(bg, -0.25)
        doc.add("Panel", Shape(rect(x0 - cell * 0.15, y0 - cell * 0.15, cols * cell + cell * 0.3, rows * cell + cell * 0.3), fill=shade(bg, 0.08 if luminance(bg) < 0.4 else -0.05)))
        for j in range(rows):
            for i in range(cols):
                x, y = x0 + i * cell, y0 + j * cell
                doc.add("Panel", Shape(rect(x + cell * 0.06, y + cell * 0.06, cell * 0.88, cell * 0.88), fill=frame))
                doc.add("Panel", Shape(rect(x + cell * 0.1, y + cell * 0.1, cell * 0.8, cell * 0.8), fill=bg))
                if rng.random() < 0.8:
                    nm = names[(i + j * cols) % len(names)]
                    sprite(doc, nm, x + cell / 2, y + cell / 2, cell * 0.075)
        subject = "Pixel Art RPG Inventory with Game Items"
    else:
        n = rng.choice([3, 4, 5])
        px = min(W / n, H) * 0.085
        for i in range(n):
            x, y = W * (i + 0.5) / n, H * 0.5
            doc.add("Shadow", Shape(rect(x - px * 4, y + px * 5.0, px * 8, px * 0.8), fill=shade(bg, -0.2) if luminance(bg) > 0.3 else shade(bg, 0.12)))
            sprite(doc, names[i], x, y, px)
        subject = "Big Pixel Art Game Items"
    return doc, _info("pixels", subject, ["pixel art", "8 bit", "game items", names[0], names[1]],
                      ["retro gaming", "arcade", "16 bit", "rpg", "old school", "pixelated"], ["#FF1744", "#FFC400"], bg)


GENERATORS["pixels"] = _pixels
