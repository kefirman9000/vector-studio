"""Two looks in one, and new looks for the holidays (own designs):
  filled_letters - block letters with a moving picture inside
  foil_cone      - puffed foil letters that float over rings winding into the dark
  glass_orbs     - soft balls of light behind ribbed glass
  love_foil, luck_foil - foil letters with puffed hearts or shamrocks
  love_beams     - beams of light in the figure of a heart
  love_flowers, luck_prism - glossy flowers in pinks, kaleidoscopes in greens"""
import math

import numpy as np

from . import wordbank as _wb
from . import anim, params
from .core import Doc, luminance, mix
from .geoart import AND, SUB, _out, _put
from .geoart5 import _off
from .geoart67 import _turn, ball_field, color_flower, stripe_cloth
from .geoart68 import POP, _far, _page, _word, prism_burst, prism_tiles, ring_cone, wave_tiles
from .geoart69 import CLOTH, FOILS, _fat, _foil, _orbs, _ramp, _set_words, beam_dots
from .geoart70 import _clover, _shape, liquid_lava, liquid_page, liquid_silk
from .overprint import SC, _clip, _polys, _union

TAU = math.tau
LOVE = ["LOVE", "XOXO", "MWAH", "BE MINE", "KISS ME", "MY LOVE", "HUG ME", "LOVE YOU", "SWEET", "CRUSH", "AMOUR", "TRUE LOVE", "HEY CUTIE", "FOREVER"]
LOVE = _wb.plus(LOVE, _wb.fit(_wb.LOVE, 13))
LUCK = ["LUCKY", "LUCK", "SO LUCKY", "CHEERS", "GO GREEN", "GOOD LUCK", "MARCH 17", "GET LUCKY", "CLOVER", "LUCKY ME"]
LUCK = _wb.plus(LUCK, _wb.fit(_wb.LUCK, 13))
PINK_LOOPS = [("Pink", ["#FF5FA8", "#FFC2DC", "#C81F5A", "#FF8A9A", "#FFE8F0", "#8A0F4A"]), ("Red", ["#C4163A", "#FF4A6A", "#FFD0DA", "#FF7A5A", "#7A0F2A"]), ("Rose", ["#FF9AC0", "#FFF0E0", "#FF5F8A", "#D83A9A", "#FFC0A8"])]
HOT = [("Hot Pink", ["#FF2A7A", "#FF7AB4", "#FF2A4A", "#E01F9A"]), ("Red", ["#FF1E3C", "#FF5A6A", "#D8102A", "#FF7A5A"]), ("Magenta", ["#FF3CA8", "#B02AE0", "#FF5F7A", "#FF9AD0"])]


# ---------------------------------------------------------------- a picture inside letters
INSIDE = {"stripes": ("Folded Stripes", stripe_cloth), "liquid": ("Flowing Liquid", liquid_page), "lava": ("Lava Lamp Wax", liquid_lava), "silk": ("Liquid Silk", liquid_silk), "waves": ("Wavy Gradient Tiles", wave_tiles), "prism": ("Prism Pattern", prism_tiles), "balls": ("3D Balls", ball_field)}


def filled_letters(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    word = _word(rng)
    what = ch(["stripes", "stripes", "liquid", "liquid", "liquid", "lava", "silk", "silk", "waves", "prism", "balls"])
    say, make = INSIDE[what]
    want = params.get().background
    doc, info = make(rng, W, H)
    bg = "#FFFFFF" if want == "white" else ch(["#0A0A0C", "#120A22"]) if want == "dark" else "#F6EDE0" if want == "light" else ch(["#F6EDE0", "#F6EDE0", "#0A0A0C", "#0A0A0C", "#FFD62E", "#5A1FE0", "#FF5FC0", "#10C46A"])
    deep, key = m * v(0.05, 0.09), ch(["montserrat_bold", "montserrat_bold", "fredoka", "bebas"])
    L = _set_words(word, key, W, H, gap=0.09, lead=0.12, tall=1.9, wide=0.90 - deep / W, room=0.88 - deep / H, narrow=0.55, broad=1.5)
    a = ch([-1, 1]) * 0.75 + (0.0 if anim.t() is None else 0.45 * math.sin(TAU * _turn(8)))
    dx, dy = deep * math.sin(a), deep * math.cos(a)
    G = [[(x + int(-dx / 2 * SC), y + int(-dy / 2 * SC)) for x, y in r] for q in L for r in q[0]]
    page = _page(W, H)
    doc.layer("Ground")
    _put(doc, "Ground", _clip(page, _union(G), SUB), bg)                      # the page lies over the picture, the letters are cut out of it
    sides = [c for c in POP[:6] if _far(c, bg) > 170] if rng.random() < 0.45 or luminance(bg) <= 0.1 else [mix(bg, "#000000", 0.55), mix(bg, "#000000", 0.75)]
    if len(sides) > 2:
        i = rng.randrange(len(sides))
        sides = [sides[i], sides[(i + 2) % len(sides)], sides[(i + 3) % len(sides)]]
    ux, uy = dx / deep, dy / deep
    walls = []
    for z in G:                                                               # the sides of the blocks
        for e, p0 in enumerate(z):
            p0, p1 = (p0[0] / SC, p0[1] / SC), (z[(e + 1) % len(z)][0] / SC, z[(e + 1) % len(z)][1] / SC)
            d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            if d < 1e-6:
                continue
            nx, ny = (p1[1] - p0[1]) / d, -(p1[0] - p0[0]) / d
            if nx * ux + ny * uy <= 0.001:
                continue
            c = sides[int(round(math.atan2(ny, nx) / TAU * 8)) % len(sides)]
            n = max(1, math.ceil(d / (m * 0.03)))
            for b in range(n):
                a0 = (p0[0] + (p1[0] - p0[0]) * b / n, p0[1] + (p1[1] - p0[1]) * b / n)
                a1 = (p0[0] + (p1[0] - p0[0]) * (b + 1) / n, p0[1] + (p1[1] - p0[1]) * (b + 1) / n)
                walls.append(((a0[0] + a1[0]) * ux + (a0[1] + a1[1]) * uy, [a0, a1, (a1[0] + dx, a1[1] + dy), (a0[0] + dx, a0[1] + dy)], c))
    doc.layer("Sides")
    S = {}
    solid = _union(G)
    for _z, P, c in sorted(walls, key=lambda q: q[0]):                        # but never over a letter that stands in front
        R = _clip(_polys([P]), solid, SUB)
        if R:
            S.setdefault(c, None)
            _put(doc, "Sides", R, c)
    for _n, Q in doc.layers:
        if _n == "Sides":
            for sh in Q:
                sh.stroke, sh.width, sh.join = sh.fill, m * 0.0020, "round"
    doc.layer("Edge")
    edge = "#0A0A0C" if luminance(bg) > 0.1 else "#F6EDE0"
    _put(doc, "Edge", _clip(_clip(_off(solid, m * 0.0035), _off(solid, -m * 0.0035), SUB), page, AND), edge)
    nice = word.title()
    title = f"{nice} In Block Letters Filled With {say}, Bold 3D Typography With A Colorful Pattern Inside, Playful Modern Poster Lettering"
    inf = _out("filled_letters", f"{nice} Filled With {say}", title, [f"{nice} Filled Letters", f"{say} Lettering", "Bold Pattern Typography"], f"The word {nice} cut out of the page, with {say.lower()} behind it.",
               ["typography", "3d letters", "lettering", "bold", "pattern", "colorful", "poster", "word", "block letters", "modern", "psychedelic"] + say.lower().split() + word.lower().split(), list(info["palette"].accents[:3]) if hasattr(info.get("palette"), "accents") else [sides[0], bg, edge], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- foil over a cone of rings
def foil_cone(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    word = _word(rng)
    fn, F = ch(FOILS)
    doc, info = ring_cone(rng, W, H)
    key = ch(["fredoka", "fredoka", "montserrat_bold"])
    L = _set_words(word, key, W, H, wide=0.80, room=0.72, tall=1.7)
    lift = m * 0.012 * (0.0 if anim.t() is None else math.sin(TAU * _turn(6)))
    G = _fat([r for q in L for r in q[0]], min(q[4] for q in L))
    a = v(-0.5, 0.5) + 0.7 * math.sin(TAU * _turn(8))
    page = _page(W, H)
    doc.layer("Shadow")
    black = doc.background
    for k in range(9):                                                        # a soft shadow on the rings behind
        g = k / 8
        D = [[(x - int(math.sin(a) * m * 0.05 * SC), y + int((m * 0.055 + lift * 0) * SC)) for x, y in r] for r in _off(G, m * 0.012 * (1 - g * 1.6))]
        if D:
            _put(doc, "Shadow", _clip(D, page, AND), black) if k == 0 else None
    _foil(doc, W, H, [(G, F)], None, a, ("cone", word, key))
    nice = word.title()
    title = f"{nice} In Puffy {fn} Foil Letters Floating Over A Hypnotic Ring Tunnel, Inflated 3D Metallic Typography, Retro Optical Illusion Poster"
    inf = _out("foil_cone", f"{fn} Foil {nice} Over Rings", title, [f"{nice} Foil Over Rings", "Hypnotic Tunnel Lettering", "Floating Metal Letters"], f"The word {nice} in puffed foil, floating over rings that wind into the dark.",
               ["typography", "3d letters", "foil", "balloon", "inflated", "metallic", fn.lower(), "hypnotic", "tunnel", "rings", "optical illusion", "poster", "retro"] + word.lower().split(), [F[2], F[3], F[4]], black)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- orbs behind glass
PANES = {"ribs": "Ribbed Glass", "across": "Blinds Glass", "slant": "Slanted Glass", "tiles": "Tiled Glass", "rings": "Ring Glass"}


def glass_orbs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    kind, g, pull = ch(["ribs", "ribs", "across", "slant", "tiles", "rings"]), 1 / ch([8, 10, 13]), v(2.2, 4.0)
    an = {"ribs": 0.0, "across": math.pi / 2, "slant": ch([-1, 1]) * v(0.45, 0.8)}.get(kind, 0.0)

    def glass(X, Y, w, h):
        rib = lambda q: q / g - np.floor(q / g) - 0.5
        if kind == "tiles":
            a, b = rib(X), rib(Y)
            return X + a * g * pull, Y + b * g * pull, np.where(np.abs(a) > np.abs(b), a, b)
        if kind == "rings":
            r = np.hypot(X - w / 2, Y - h / 2) + 1e-6
            u = rib(r)
            return X + (X - w / 2) / r * u * g * pull, Y + (Y - h / 2) / r * u * g * pull, u
        u = rib(X * math.cos(an) + Y * math.sin(an))
        return X + u * g * pull * math.cos(an), Y + u * g * pull * math.sin(an), u
    doc, (how, nm, bg, C) = _orbs(rng, W, H, glass)
    title = f"Glowing Orbs Behind {PANES[kind]}, {nm} Gradient Colors, Dithered Refraction Blur, Modern Frosted Fluted Abstract Background"
    inf = _out("glass_orbs", f"Orbs Behind {PANES[kind]} {nm}", title, [f"{PANES[kind]} Orbs {nm}", "Refracted Light Spheres", "Fluted Glass Gradient"], "Soft balls of light behind ribbed glass.",
               ["glass", "ribbed", "fluted", "refraction", "orb", "sphere", "gradient", "glow", "dither", "blur", "modern", "abstract", "light", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- holidays
def _day_foil(rng, W, H, key_, words, foils, cloths, charm, noun, day, tags):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    lay = ch(["word", "word", "word", "grid"])
    fn, F = ch(foils)
    want = params.get().background
    cn, C = ch([c for c in CLOTH if (c[0] == "Black" if want == "dark" else c[0] in ("Cream", "Silver") if want in ("white", "light") else c[0] in cloths and c[0] != fn)] or CLOTH[:1])
    F2 = ch([f for n, f in foils if n != fn] or [F])
    a = v(-0.5, 0.5) + 0.75 * math.sin(TAU * _turn(8))
    page = _page(W, H)
    typed = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:24].strip()
    if typed:
        lay = "word"
    word, parts = typed or ch(words), []
    put = lambda x, y, R, n=0: [[(p + int(x * SC), q + int(y * SC)) for p, q in z] for z in charm(R, n)]
    if lay == "word":
        key = ch(["fredoka", "fredoka", "montserrat_bold"])
        L = _set_words(word, key, W, H, wide=0.80, room=0.58, tall=1.6, lead=0.2)
        G = _fat([r for q in L for r in q[0]], min(q[4] for q in L))
        boxes = [(q[1] - m * 0.03, q[2] - m * 0.03, q[1] + q[3] + m * 0.03, q[2] + q[4] + m * 0.03) for q in L]
        K = []
        for n in range(900):                                                  # small ones in the room that is left
            R = m * (v(0.055, 0.085) if n < 500 else v(0.028, 0.045))
            x, y = v(R * 1.3, W - R * 1.3), v(R * 1.3, H - R * 1.3)
            if any(p - R < x < q + R and s - R < y < e + R for p, s, q, e in boxes) or any(math.hypot(x - p, y - q) < (R + s) * 1.18 for p, q, s in K):
                continue
            K.append((x, y, R))
            if len(K) > 26:
                break
        parts = [(G, F), ([r for i, (x, y, R) in enumerate(K) for r in _fat(put(x, y, R, i), R * 1.2)], F2)]
    else:
        k = ch([2, 3])
        A = W / H
        nx, ny = (max(k, round(k * A)), k) if A >= 1 else (k, max(k, round(k / A)))
        d = min(W / (nx + 0.3), H / (ny + 0.3))
        Q = [[], []]
        for j in range(ny):
            for i in range(nx):
                Q[(i + j) % 2] += _fat(put(W / 2 + (i - (nx - 1) / 2) * d, H / 2 + (j - (ny - 1) / 2) * d, d * 0.39, i + j), d * 0.4)
        parts, word = [(Q[0], F), (Q[1], F2)], ""
    parts = [(_clip(G, page, AND), R) for G, R in parts if G]
    doc = Doc(W, H, _ramp(C, 0.5))
    _foil(doc, W, H, parts, C, a, (key_, word, tuple(len(G) for G, _r in parts), sum(p[0] for G, _r in parts for z in G for p in z[:2])))
    nice = word.title()
    title = f"{nice + ' In ' if nice else ''}Puffy {fn} Foil {'Letters With ' if nice else ''}Balloon {noun} On A Soft {cn} Cushion, {day} 3D Metallic Greeting, Shiny Inflated {'Typography' if nice else 'Pattern'}"
    inf = _out(key_, f"{fn} Foil {nice or noun}", title, [f"{nice or noun} {fn} Foil", f"{day} Foil Balloons", f"Puffy 3D {noun}"], f"{day} in puffed foil.", tags + ["foil", "balloon", "inflated", "puffy", "metallic", "3d", "greeting card", fn.lower()] + word.lower().split(), [F[2], F[3], C[3]], doc.background)
    inf["own_page"] = True
    return doc, inf


def love_foil(rng, W, H, pal=None):
    return _day_foil(rng, W, H, "love_foil", LOVE, [FOILS[0], FOILS[3], FOILS[4], FOILS[7], FOILS[2]], ("Cream", "Pink", "Red", "Lilac"), lambda R, n: _polys([_shape("heart", R)]), "Hearts", "Valentine's Day", ["valentines day", "love", "heart", "romantic"])


def luck_foil(rng, W, H, pal=None):
    return _day_foil(rng, W, H, "luck_foil", LUCK, [FOILS[0], FOILS[6], FOILS[6], FOILS[2]], ("Cream", "Mint", "Black"), lambda R, n: _clover(R * 1.05, 4 if n % 4 == 0 else 3), "Shamrocks", "St Patrick's Day", ["st patricks day", "lucky", "irish", "green", "shamrock", "clover"])


def love_beams(rng, W, H, pal=None):
    k = rng.uniform(0.41, 0.44)

    def heart(x, y, s):
        x, y = x / k, -(y + 0.02) / k + 0.12
        d = (x * x + y * y - 0.62) ** 3 - x * x * y ** 3 * 1.9
        f = 1 / (1 + math.exp(max(-40, min(40, d * 34))))
        return -0.30 + 1.40 * f * (0.84 + 0.16 * s)
    return _again(beam_dots(rng, W, H, None, HOT, heart), "love_beams", "Heart Of Light Beams", "Heart Made Of 3D Light Beams, Glowing Rods Shooting Out Of The Dark, Valentine's Day Neon Love Background, Futuristic Romantic Poster", ["valentines day", "love", "heart", "romantic"])


def love_flowers(rng, W, H, pal=None):
    return _again(color_flower(rng, W, H, None, PINK_LOOPS), "love_flowers", "Valentine Glossy Flowers", "Glossy 3D Flowers In Pink And Red Gradients, Valentine's Day Floral Greeting, Round Plastic Petals On Curved Stems, Modern Romantic Botanical", ["valentines day", "love", "romantic", "pink", "mothers day"])


def luck_prism(rng, W, H, pal=None):
    want = params.get().background
    light = want in ("white", "light") or (want == "palette" and rng.random() < 0.4)
    three = (("#FFFFFF" if want == "white" else "#F4F8E6"), ["#8AE07A", "#0FA05A", "#FFD23C"], "multiply") if light else (rng.choice(["#02120A", "#04200F"]), ["#0A8A3A", "#1FD85A", "#E8A81E"], "screen")
    return _again(prism_burst(rng, W, H, None, three), "luck_prism", "Lucky Green Kaleidoscope", "Green And Gold Kaleidoscope Burst, St Patrick's Day Geometric Mandala, Lucky Irish Symmetrical Pattern, Retro Prism Edges", ["st patricks day", "lucky", "irish", "green", "gold"])


def _again(got, key, name, title, tags):
    """A design of another style under a name of its own."""
    doc, info = got
    new = _out(key, name, title, [name] + [f"{name} Design", f"{name} Art"], name + ".", tags + list(info.get("keywords", []))[:14], ["#FF5FA8", "#C81F5A", "#FFC2DC"] if "love" in key else ["#1FA64A", "#E8B43C", "#0A4A2A"], doc.background)
    new["own_page"] = True
    return doc, new


STYLES = {"filled_letters": "Letters with a moving picture inside (type a word)", "foil_cone": "Foil letters over a ring tunnel (type a word)", "glass_orbs": "Orbs behind ribbed glass"}
GENERATORS = {"filled_letters": filled_letters, "foil_cone": foil_cone, "glass_orbs": glass_orbs}
LOVE_S = {"love_foil": "Foil hearts and love words (type a word)", "love_beams": "Heart of light beams", "love_flowers": "Glossy flowers in pinks"}
LUCK_S = {"luck_foil": "Foil shamrocks and lucky words (type a word)", "luck_prism": "Green kaleidoscopes"}
LOVE_G = {"love_foil": love_foil, "love_beams": love_beams, "love_flowers": love_flowers}
LUCK_G = {"luck_foil": luck_foil, "luck_prism": luck_prism}
