"""Arcade and game screens with a real pixel font: a neon grid horizon, a pixel sunset over stepped mountains,
an old CRT television, a game HUD over a tiled level, and a starfield with pixel planets. Titles can be plain,
drop-shadowed, extruded in 3D or outlined. All designs are generic: no real games, characters or logos."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, polygon, shade, mix, luminance
from .params import get, blocked
from . import pixelfont as PF

NEON = ["#FF2E88", "#00E5FF", "#B388FF", "#76FF03", "#FFEA00", "#FF6D00", "#FF1744", "#18FFFF"]
DARKS = ["#0B0221", "#120024", "#05051A", "#140A2E", "#0A1020", "#000000", "#1A0B2E"]
WORDS = ["GAME OVER", "LEVEL UP", "PRESS START", "PLAYER 1", "GAME ON", "NEXT LEVEL", "HIGH SCORE", "YOU WIN", "READY?",
         "BOSS FIGHT", "NEW RECORD", "CONTINUE?", "STAGE 1", "1UP", "LEVEL 99", "WINNER"]
SUBS = ["INSERT COIN", "PRESS ANY KEY", "PLAYER ONE", "TRY AGAIN", "SCORE 000990", "LIVES x3", "LOADING...", "PRESS START"]
# subtitles that make sense under each title
SUB_FOR = {"GAME OVER": ["TRY AGAIN", "CONTINUE?", "INSERT COIN"], "LEVEL UP": ["SCORE 000990", "LIVES x3", "PRESS START"],
           "PRESS START": ["INSERT COIN", "PLAYER ONE", "PRESS ANY KEY"], "PLAYER 1": ["PRESS START", "READY", "LIVES x3"],
           "GAME ON": ["PRESS START", "PLAYER ONE", "LOADING..."], "NEXT LEVEL": ["LOADING...", "STAGE 2", "SCORE 000990"],
           "HIGH SCORE": ["SCORE 999990", "NEW RECORD", "PLAYER ONE"], "YOU WIN": ["SCORE 999990", "PLAY AGAIN", "STAGE CLEAR"],
           "READY?": ["PRESS START", "PLAYER ONE", "3 2 1 GO"], "BOSS FIGHT": ["LIVES x3", "READY", "STAGE 9"],
           "NEW RECORD": ["SCORE 999990", "HIGH SCORE", "PLAYER ONE"], "CONTINUE?": ["INSERT COIN", "9 8 7 6", "PRESS START"],
           "STAGE 1": ["READY", "PRESS START", "LIVES x3"], "1UP": ["LIVES x4", "EXTRA LIFE", "SCORE 000990"],
           "LEVEL 99": ["MAX LEVEL", "SCORE 999990", "LIVES x9"], "WINNER": ["PLAYER ONE", "SCORE 999990", "PLAY AGAIN"]}
INVADER = ["..1.....1..", "...1...1...", "..1111111..", ".11.111.11.", "11111111111", "1.1111111.1", "1.1.....1.1", "...11.11..."]
SHIP = [".....1.....", "....111....", "....111....", ".111111111.", "11111111111", "11111111111"]


def _pix(doc, layer, rows, x, y, px, col):
    """A pixel sprite centred on x, y."""
    h, w = len(rows), len(rows[0])
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "1":
                doc.add(layer, Shape(rect(x + (i - w / 2) * px, y + (j - h / 2) * px, px * 1.02, px * 1.02), fill=col))


def _neon(rng, pal):
    if rng.random() < 0.4 and pal.colors:
        from .core import contrast
        cs = sorted(pal.colors, key=lambda c: -contrast(c, "#000000"))
        return [mix(c, "#FFFFFF", 0.1) for c in cs[:2]] if len(cs) >= 2 else rng.sample(NEON, 2)
    return rng.sample(NEON, 2)


def _title(doc, rng, word, cx, cy, maxw, c1, c2, bg):
    px = maxw / max(8, PF.measure(word, 1) * 1.05)
    px = min(px, min(doc.width, doc.height) * 0.032)
    eff = rng.choice(["3d", "3d", "shadow", "outline", "plain"])
    PF.draw(doc, "Title", word, cx, cy, px, c1, eff, depth=4, shadow=c2 if eff != "outline" else shade(c2, -0.4), gap=rng.choice([0, 0, 0.12]))
    return px


def _hud(doc, rng, W, H, c1, c2, bg):
    s = min(W, H)
    px = s * 0.007
    for k in range(3):                               # hearts
        x0, y0 = s * 0.05 + k * px * 10, s * 0.05
        heart = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
        for j, row in enumerate(heart):
            for i, ch in enumerate(row):
                if ch == "1":
                    doc.add("HUD", Shape(rect(x0 + i * px, y0 + j * px, px, px), fill="#FF1744" if k < 2 else mix("#FF1744", bg, 0.6)))
    PF.draw(doc, "HUD", f"SCORE {rng.randint(1, 99) * 1000 + rng.randint(0, 9) * 10:06d}", W / 2, s * 0.07, px * 0.9, c2)
    coin_x = W - s * 0.2
    doc.add("HUD", Shape(circle(coin_x, s * 0.07, px * 3), fill="#FFD600"))
    doc.add("HUD", Shape(rect(coin_x - px * 0.6, s * 0.07 - px * 2, px * 1.2, px * 4), fill=shade("#FFD600", -0.3)))
    PF.draw(doc, "HUD", f"x{rng.randint(10, 99)}", coin_x + px * 12, s * 0.07, px * 0.9, "#FFFFFF")


def game_screen(rng, W, H, pal):
    look = rng.choice(["grid", "sunset", "crt", "hud", "space"])
    bg = rng.choice(DARKS)
    c1, c2 = _neon(rng, pal)
    doc = Doc(W, H, bg)
    s = min(W, H)
    word = rng.choice(WORDS)
    cs = get().copy_space
    ty = {"top": 0.7, "bottom": 0.3}.get(cs, 0.38) * H
    if look == "grid":
        hz = H * 0.62
        lw = s * 0.003
        for i in range(-16, 17):
            doc.add("Grid", Shape(polygon([(W / 2 + i * W * 0.01, hz), (W / 2 + i * W * 0.16, H * 1.02)], closed=False), stroke=mix(c2, bg, 0.45), width=lw, cap="butt"))
        for j in range(1, 11):
            y = hz + (H - hz) * (j / 10) ** 2
            doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=mix(c2, bg, 0.45), width=lw, cap="butt"))
        doc.add("Grid", Shape(rect(0, hz - s * 0.004, W, s * 0.008), fill=c2))
    elif look == "sunset":
        hz = H * 0.74
        R = s * 0.24
        sx = W / 2
        bands = 12
        for k in range(bands):                       # a striped pixel sun
            y0 = hz - R + 2 * R * k / bands
            if y0 > hz:
                break
            hh = 2 * R / bands * (1 - 0.06 * k)
            dy = abs(y0 + hh / 2 - hz)
            half = math.sqrt(max(0, R * R - (y0 + hh / 2 - (hz)) ** 2)) if dy < R else 0
            step = s * 0.012
            half = round(half / step) * step
            doc.add("Sun", Shape(rect(sx - half, y0, 2 * half, hh * (0.85 - 0.04 * k)), fill=mix("#FFEA00", c1, k / bands)))
        for layer, (col, base, amp) in enumerate(((mix(c2, bg, 0.55), hz, 0.18), (mix(c2, bg, 0.3), hz + s * 0.04, 0.12))):
            step = s * 0.03
            x = 0
            h = 0
            while x < W:
                h = max(0.0, min(amp, h + rng.choice([-1, 0, 1]) * 0.03))
                doc.add("Mountains", Shape(rect(x, base - h * s, step, H - base + h * s), fill=col))
                x += step
        doc.add("Ground", Shape(rect(0, hz + s * 0.05, W, H), fill=shade(bg, 0.06)))
        for j in range(6):
            doc.add("Ground", Shape(rect(0, hz + s * 0.07 + j * s * 0.05 * (1 + j * 0.3), W, s * 0.006), fill=mix(c2, bg, 0.5)))
    elif look == "crt":
        doc.background = rng.choice(["#2B2B2B", "#3E2723", "#263238", "#F1E3C6"])
        doc.add("TV", Shape(rect(0, 0, W, H), fill=doc.background))
        tw, th = min(W * 0.78, H * 1.15), min(H * 0.8, W * 0.62)
        tx, ty0 = W / 2 - tw / 2, H / 2 - th / 2 - H * 0.02
        body = rng.choice(["#8D6E63", "#C0392B", "#5D4037", "#ECEFF1", "#37474F", "#F2C14E", "#2E86AB"])
        doc.add("TV", Shape(rounded_rect(tx, ty0, tw, th, s * 0.05), fill=body))
        doc.add("TV", Shape(rounded_rect(tx + tw * 0.05, ty0 + th * 0.07, tw * 0.72, th * 0.84, s * 0.06), fill="#111111"))
        sx0, sy0, sw, sh = tx + tw * 0.07, ty0 + th * 0.1, tw * 0.68, th * 0.78
        bg = rng.choice(DARKS)
        doc.add("TV", Shape(rounded_rect(sx0, sy0, sw, sh, s * 0.05), fill=bg))
        for k in range(int(sh / (s * 0.008))):        # scan lines
            doc.add("TV", Shape(rect(sx0 + s * 0.01, sy0 + k * s * 0.008, sw - s * 0.02, s * 0.0025), fill=mix(c2, bg, 0.9)))
        for k in range(2):
            doc.add("TV", Shape(circle(tx + tw * 0.885, ty0 + th * (0.3 + k * 0.2), s * 0.035), fill=shade(body, -0.35)))
        for k in range(6):
            doc.add("TV", Shape(rect(tx + tw * 0.83, ty0 + th * (0.65 + k * 0.04), tw * 0.11, s * 0.006), fill=shade(body, -0.3)))
        for sxx in (0.2, 0.8):
            doc.add("TV", Shape(rect(tx + tw * sxx - s * 0.02, ty0 + th, s * 0.04, H * 0.06), fill=shade(body, -0.4)))
        for k in range(5, 0, -1):                     # the screen glows onto the bezel
            doc.add("TV", Shape(rounded_rect(sx0 - k * s * 0.006, sy0 - k * s * 0.006, sw + k * s * 0.012, sh + k * s * 0.012, s * 0.05),
                                fill=mix("#111111", c2, 0.05 * (6 - k))))
        doc.add("TV", Shape(rounded_rect(sx0, sy0, sw, sh, s * 0.05), fill=bg))
        for k in range(int(sh / (s * 0.008))):        # scan lines
            doc.add("TV", Shape(rect(sx0 + s * 0.01, sy0 + k * s * 0.008, sw - s * 0.02, s * 0.0025), fill=mix(c2, bg, 0.9)))
        ipx = sw / 150                                # a row of invaders above, the player's ship below
        inv = rng.choice(["#76FF03", "#FF4081", "#00E5FF", "#FFEA00"])
        for i in range(5):
            _pix(doc, "Sprites", INVADER, sx0 + sw * (0.22 + 0.14 * i), sy0 + sh * 0.14, ipx, inv if i % 2 else mix(inv, "#FFFFFF", 0.3))
        _pix(doc, "Sprites", SHIP, sx0 + sw * rng.uniform(0.3, 0.7), sy0 + sh * 0.88, ipx, c2)
        doc.add("Sprites", Shape(rect(sx0 + sw * 0.05, sy0 + sh * 0.94, sw * 0.9, ipx * 0.8), fill=mix(c2, bg, 0.4)))
        _title(doc, rng, word, sx0 + sw / 2, sy0 + sh * 0.44, sw * 0.85, c1, c2, bg)
        PF.draw(doc, "Title", rng.choice(SUB_FOR.get(word, SUBS)), sx0 + sw / 2, sy0 + sh * 0.68, s * 0.006, c2)
        return doc, _ginfo(word, "Retro CRT Television Screen", c1, c2, bg)
    elif look == "hud":
        _hud(doc, rng, W, H, c1, c2, bg)
        t = s * 0.06
        gy = H - t * 2
        ground = rng.choice(["#8D6E63", "#5D4037", "#455A64", "#6D4C41"])
        for i in range(int(W / t) + 1):
            for j in range(2):
                doc.add("Level", Shape(rect(i * t, gy + j * t, t, t), fill=shade(ground, -0.08 * ((i + j) % 2))))
                doc.add("Level", Shape(rect(i * t, gy + j * t, t, t * 0.12), fill=shade(ground, 0.15) if j else "#7CB342"))
        for _ in range(rng.randint(3, 5)):          # floating brick platforms with coins
            n = rng.randint(2, 4)
            x0, y0 = rng.uniform(0.05, 0.8) * W, rng.uniform(0.62, 0.74) * H
            for k in range(n):
                doc.add("Level", Shape(rect(x0 + k * t, y0, t * 0.96, t * 0.96), fill=rng.choice(["#E65100", "#BF360C", "#FFB300"])))
                doc.add("Level", Shape(rect(x0 + k * t + t * 0.1, y0 + t * 0.45, t * 0.76, t * 0.06), fill="#3E2723"))
                doc.add("Level", Shape(circle(x0 + k * t + t * 0.48, y0 - t * 0.6, t * 0.22), fill="#FFD600"))
        bg2 = "#5C94FC" if rng.random() < 0.5 else bg
        if bg2 != bg:
            doc.background = bg2
            doc.layers.insert(0, ("Sky", [Shape(rect(0, 0, W, H), fill=bg2)]))
            for _ in range(4):
                cx, cy = rng.uniform(0, W), rng.uniform(0.15, 0.4) * H
                for dx in (-1, 0, 1):
                    doc.add("Sky", Shape(rect(cx + dx * t * 0.9, cy - (t * 0.4 if dx == 0 else 0), t * 1.1, t * 0.8), fill="#FFFFFF"))
    else:   # space
        for _ in range(160):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            p = s * rng.choice([0.003, 0.003, 0.005, 0.008])
            doc.add("Stars", Shape(rect(x, y, p, p), fill=mix("#FFFFFF", bg, rng.uniform(0, 0.6))))
        for _ in range(rng.randint(2, 3)):         # pixel planets
            cx, cy, R = rng.uniform(0.1, 0.9) * W, rng.uniform(0.55, 0.9) * H, s * rng.uniform(0.06, 0.14)
            px = s * 0.012
            col = rng.choice(NEON)
            for j in range(-int(R / px), int(R / px) + 1):
                for i in range(-int(R / px), int(R / px) + 1):
                    if (i * px) ** 2 + (j * px) ** 2 <= R * R:
                        lit = (i + j) / (R / px) < -0.3
                        doc.add("Planets", Shape(rect(cx + i * px, cy + j * px, px, px), fill=mix(col, "#FFFFFF", 0.3) if lit else (shade(col, -0.35) if (i - j) / (R / px) > 0.5 else col)))
    if look in ("sunset", "hud"):
        ty = min(ty, H * (0.22 if look == "sunset" else 0.3))
    px = _title(doc, rng, word, W / 2, ty, W * 0.82, c1, c2, bg)
    PF.draw(doc, "Title", rng.choice(SUB_FOR.get(word, SUBS)), W / 2, ty + px * 5.5 + s * 0.04, s * 0.008, c2)
    return doc, _ginfo(word, {"grid": "Neon Grid", "sunset": "Pixel Sunset", "hud": "Game Level", "space": "Pixel Space"}[look], c1, c2, bg)


def _ginfo(word, scene, c1, c2, bg):
    from .gaming import _info
    return _info("arcade", f"{word.title().rstrip('?')} {scene} Screen with Pixel Font", [word.lower().rstrip("?"), "pixel font", "arcade", scene.lower(), "8 bit"],
                 ["80s", "retro gaming", "game screen", "pixel art", "gamer", "game room"], [c1, c2], bg)
