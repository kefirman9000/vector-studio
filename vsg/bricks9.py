"""More for the toy bricks: what goes on behind the letters afloat, more patterns and more balls for them, lightning by itself, and a word that rises
out of a field of bricks in waves and sinks back into it (type a word)."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import anim, bolts, glide, iso, params, pixelfont
from .bricks import BRICK, EXTRAS, HIGHS, PAINTS, PLATE, WORDS, _ANY, _COLORS, _FINISH, _apart, _colors, _pick, _ramp_of, _say, Build, Kit
from .core import Doc, Shape, luminance, mix, polygon, shade, smooth_closed
from .glide import ONLY

TAU = math.tau
SCENES = {"plain": "Plain", "rays": "Sun rays", "swirl": "Swirling rays", "rings": "Rings that grow", "tunnel": "Square tunnel", "dots": "Printed dots", "nebula": "Space clouds", "grid": "Retro grid and sun", "speed": "Comic speed lines",
          "clouds": "Puffy clouds", "ribbons": "Clay ribbons", "studs": "Studded wall", "bubbles": "Bubbles", "shatter": "Shattered glass"}
SKINS = {"rainbow": "Rainbow", "iced": "Iced out, set with stones", "chrome": "Chrome", "goldbar": "Gold", "oil": "Oil slick", "hazard": "Hazard stripes", "hotrod": "Hot rod flames", "cow": "Cow", "circuit": "Glowing circuits", "lights": "Rows of lights", "melon": "Watermelon"}
BALLS = {"bolts": "Lightning bolts of bricks", "donuts": "Donuts", "smileys": "Smileys", "mirror": "Mirror balls", "gems": "Gems", "clouds": "Clouds", "flowers": "Flowers", "rings": "Rings", "all": "A bit of everything, clay too"}
VOLTS = {"none": "None", "storm": "A whole storm", "strike": "Bolts that strike it", "arcs": "Arcs along the letters", "burst": "Bolts that shoot out of it", "balls": "From the balls to the letters", "links": "From ball to ball", "web": "Balls and letters, all linked"}
BURNS = {"none": "None", "letters": "Burning letters", "both": "Letters and balls on fire", "balls": "Burning balls", "floor": "Fire from below", "embers": "Flying sparks", "inferno": "Inferno"}


# ------------------------------------------------------------------ lightning and fire by themselves
OWN = ("brick_drift", "brick_volt", "brick_fire", "brick_surge", "brick_orbit", "brick_echo", "brick_burst", "brick_skyline", "brick_train", "brick_sea", "brick_rows", "brick_balloons", "brick_cake", "brick_bloom", "brick_parade")

FLAT = ("brick_surge", "brick_skyline", "brick_echo", "brick_burst", "brick_train", "brick_rows", "brick_cake", "brick_bloom", "brick_parade")          # no balls to strike from


def charged(p, style, seed):
    """The settings with the lightning and the fire that such a design brings along, if nobody asked for others."""
    if style not in OWN or p is None:
        return p
    get = (lambda k, z: p.get(k, z)) if isinstance(p, dict) else (lambda k, z: getattr(p, k, z))
    if get("word_set", params.RenderParams.word_set) < 23:
        return p
    g, out = random.Random(f"volt{seed}"), {}
    volt, burn, a, b = get("brk_volt", "auto"), get("brk_burn", "auto"), g.random(), g.random()
    if volt == "auto":
        volt = g.choice(["storm", "arcs", "strike"] if style in FLAT else ["balls", "balls", "web", "links", "arcs", "arcs", "storm", "burst"])
        volt = volt if a < {"brick_volt": 1.0, "brick_fire": 0.12, "brick_surge": 0.25, "brick_echo": 0.10, "brick_burst": 0.22, "brick_skyline": 0.30, "brick_train": 0.0, "brick_rows": 0.10, "brick_sea": 0.10, "brick_balloons": 0.05, "brick_cake": 0.0, "brick_bloom": 0.0, "brick_parade": 0.0}.get(style, 0.16) else "none"
    if burn == "auto":
        burn = g.choice(["letters", "letters", "letters", "both", "floor", "inferno", "embers"] if style not in FLAT else ["letters", "embers"])
        burn = burn if b < {"brick_volt": 0.08, "brick_fire": 1.0, "brick_surge": 0.12, "brick_echo": 0.08, "brick_skyline": 0.10, "brick_orbit": 0.0, "brick_train": 0.0, "brick_rows": 0.06, "brick_sea": 0.0, "brick_balloons": 0.0, "brick_cake": 0.0, "brick_bloom": 0.0, "brick_parade": 0.0}.get(style, 0.20) and (volt == "none" or style in ("brick_volt", "brick_fire")) else "none"
    old = lambda k: get(k, "none") in (None, "none")
    if volt in VOLTS and volt != "none" and old("bolt_top"):
        out["bolt_top"] = volt
        if get("bolt_color", "auto") == "auto":
            out["bolt_color"] = g.choice(["ice", "ice", "ice", "purple", "purple", "white", "pink", "green", "orange"])
        if get("bolt_many", "auto") == "auto":
            out["bolt_many"] = g.choice(["some", "some", "many"])
    if burn in BURNS and burn != "none" and old("fire_top"):
        out["fire_top"] = burn
        if get("fire_color", "auto") == "auto":
            out["fire_color"] = g.choice(["fire", "fire", "fire", "fire", "blue", "purple", "green", "pink"])
    if not out:
        return p
    from . import press
    return press._with(p, out)


# ------------------------------------------------------------------ behind the letters
def scene(doc, kind, film, g, bg, use, W, H):
    """Quiet enough that the word before it is still read: every tone stays near the ground."""
    if kind in ("plain", None) or ONLY.get():
        return
    doc.layer("Scene")
    dark = luminance(bg) < 0.25
    put = lambda pts, c: doc.add("Scene", Shape(polygon(pts), fill=c))
    dot = lambda x, y, r, c, n=20: doc.add("Scene", Shape(smooth_closed([(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]), fill=c))
    hues = sorted(use, key=lambda c: abs(luminance(c) - luminance(bg)))[:4]
    hue = lambda i: hues[i % len(hues)]
    tone = lambda i, k: mix(bg, hue(i), k * (1.0 if dark else 0.85))
    m, D, cx, cy = min(W, H), math.hypot(W, H), W / 2, H / 2
    turn = lambda secs, w=1: film.round(secs, w) if film.live else 0.0
    if kind in ("rays", "swirl"):
        n = g.choice([14, 18, 22])
        a0 = g.uniform(0, TAU) + (turn(24) / (n // 2) * max(1, round(n / 8)) if film.live else 0.0)      # it goes on by whole rays: the loop closes
        two = g.random() < 0.5
        bend = g.choice([-1, 1]) * g.uniform(1.1, 1.9) if kind == "swirl" else 0.0
        for i in range(0, n, 2):
            a, b = a0 + TAU * i / n, a0 + TAU * (i + 1) / n
            R = [D * 0.56 * j / 26 for j in range(27)] if bend else [0, D * 0.56]
            at = lambda t, r: (cx + r * math.cos(t + bend * r / (D * 0.5)), cy + r * math.sin(t + bend * r / (D * 0.5)))
            put([at(a, r) for r in R] + [at(b, r) for r in reversed(R)], tone(i // 2 if two and n % 4 == 0 else 0, 0.26))
        for k, r in enumerate((0.40, 0.31, 0.22)):                            # light behind the word
            dot(cx, cy, r * m * (1 + 0.03 * math.sin(turn(4) + k)), mix(bg, mix(hue(0), "#FFFFFF", 0.35), 0.20 + 0.07 * k), 40)
    elif kind in ("rings", "tunnel"):
        n = 9
        f = (turn(6) / TAU) % 1.0 if film.live else 0.0
        step = 2                                                              # two tones by turns: after two rings it is as before
        L = sorted(((i + f * step) / n for i in range(-step, n + 1)), reverse=True)
        for q in L:
            if q <= 0:
                continue
            i = round(q * n - f * step)
            r = D * 0.62 * q ** 1.5
            c = tone(i // 2 % 2 * 0, 0.13 + 0.17 * (i % 2)) if i % 2 else mix(bg, hue(0), 0.07)
            if kind == "rings":
                dot(cx, cy, r, c, 48)
            else:
                a = 0.5 * q * math.pi / 4 + math.pi / 4
                put([(cx + r * 1.25 * math.cos(a + TAU * j / 4), cy + r * 1.25 * math.sin(a + TAU * j / 4)) for j in range(4)], c)
    elif kind == "dots":
        p = m / 26
        go, a = turn(8), g.uniform(0, TAU)
        for j in range(-1, int(H / p * 1.16) + 2):
            for i in range(-1, int(W / p) + 2):
                x, y = (i + 0.5 * (j % 2)) * p, j * p * 0.866
                k = 0.5 + 0.5 * math.sin(((x * math.cos(a) + y * math.sin(a)) / m) * 4.2 - go)
                k *= min(1.0, math.hypot((x - cx) / W, (y - cy) / H) * 2.6)
                if k > 0.10:
                    dot(x, y, p * 0.46 * k, tone(0, 0.40), 10)
    elif kind == "nebula":
        from .geoart63 import _loops
        n = 90
        h, w = (round(n * H / D * 1.4), round(n * W / D * 1.4))
        Y, X = np.mgrid[0:h, 0:w] / (n * 0.5)
        o = [g.uniform(0, TAU) for _ in range(8)]
        t = turn(12)
        for i in range(3):
            q = 1.4 * i
            f = np.sin(2.1 * X + o[i] + q + 1.5 * np.sin(1.9 * Y + o[i + 1] + 0.5 * math.sin(t + i))) + np.sin(2.6 * Y + o[i + 3] + 1.6 * np.sin(1.6 * X + o[i + 4] + 0.5 * math.cos(t + i))) + 0.35 * np.sin(6 * X + 4.4 * Y + o[i + 2])
            F = np.pad(f, 1, constant_values=-9)
            for s, lv in enumerate((0.35, 0.75, 1.15, 1.5)):
                cmds = []
                for r in _loops(F, lv):
                    if len(r) > 6:
                        P = [(((x - 1) / (w - 1) * 1.04 - 0.02) * W, ((y - 1) / (h - 1) * 1.04 - 0.02) * H) for x, y in r[::2]]
                        cmds += smooth_closed(P).cmds
                if cmds:
                    from .core import Path
                    doc.add("Scene", Shape(Path(cmds), fill=mix(bg, hue(i), (0.10 + 0.08 * s) * (1.15 if dark else 0.7)), evenodd=True))
        for _ in range(int(60 * W * H / m / m)):
            dot(g.uniform(0, W), g.uniform(0, H), m * g.choice([0.0012, 0.0016, 0.0028]), mix(bg, "#FFFFFF", g.uniform(0.5, 0.95)), 8)
    elif kind == "grid":
        hz = H * 0.60
        for k in range(5):
            dot(cx, hz, m * (0.40 - 0.045 * k), tone(k // 2, 0.18 + 0.055 * k), 48)
        for k in range(5):                                                    # the sun lies in slices
            y = hz - m * 0.045 * (k + 1) * (1 + 0.16 * k)
            put([(cx - m * 0.45, y), (cx + m * 0.45, y), (cx + m * 0.45, y + m * 0.016 * (1 - 0.16 * k)), (cx - m * 0.45, y + m * 0.016 * (1 - 0.16 * k))], bg)
        put([(0, hz), (W, hz), (W, H), (0, H)], mix(bg, hue(0), 0.09))
        line, t = tone(1, 0.55), m * 0.0022
        for i in range(-16, 17):
            a, b = cx + i * W * 0.045, cx + i * W * 0.30
            put([(a - t * 0.4, hz), (a + t * 0.4, hz), (b + t * 1.6, H), (b - t * 1.6, H)], line)
        f = (turn(1.2) / TAU) % 1.0
        for i in range(12):
            z = 1 / (1 + 11 - i - f)
            y, q = hz + (H - hz) * z * 1.06, t * (0.4 + 2.2 * z)
            put([(0, y - q), (W, y - q), (W, y + q), (0, y + q)], line)
    elif kind == "speed":
        n = 84
        h = random.Random(g.random() + film.n % 3 if film.live else g.random())       # drawn anew three times over, as in a comic
        for i in range(n):
            a, w_ = TAU * (i + h.uniform(-0.4, 0.4)) / n, TAU / n * h.uniform(0.16, 0.50)
            r = h.uniform(0.52, 0.86)
            x, y = cx + W * 0.62 * r * math.cos(a), cy + H * 0.62 * r * math.sin(a)
            put([(x, y), (cx + D * 0.7 * math.cos(a - w_), cy + D * 0.7 * math.sin(a - w_)), (cx + D * 0.7 * math.cos(a + w_), cy + D * 0.7 * math.sin(a + w_))], tone(i % 5 // 4, 0.42))
    elif kind == "clouds":
        for i in range(9):
            q = (i + 1) / 9
            r = m * (0.05 + 0.075 * q)
            span = W + 8 * r
            x = (g.uniform(0, span) + (film.t * span if film.live else 0) * 1) % span - 4 * r
            y = H * (g.uniform(0.02, 0.22) if i % 2 else g.uniform(0.78, 0.98))
            c = mix(bg, "#FFFFFF" if g.random() < 0.6 else hue(i), (0.12 + 0.20 * q) * (1.0 if dark else 1.4))
            puffs = [(dx, dy, k) for dx, dy, k in ((-1.6, 0.25, 0.62), (-0.8, -0.25, 0.9), (0.15, -0.5, 1.12), (1.05, -0.1, 0.86), (1.75, 0.3, 0.55), (0.1, 0.25, 0.95))]
            for low, col in ((0.14, shade(c, -0.10)), (0.0, c), (-0.12, mix(c, "#FFFFFF", 0.22))):
                for dx, dy, k in puffs:
                    k_ = k * (1 if low >= 0 else 0.72)
                    dot(x + dx * r, y + (dy + low) * r, r * k_, col, 18)
    elif kind == "ribbons":
        n = 8
        o = g.uniform(0, TAU)
        for i in range(n):
            y0 = H * (i + 0.1) / n
            f = lambda x: y0 + m * 0.055 * math.sin(x / W * TAU * 1.0 + o + i * 0.8 + turn(7)) + m * 0.022 * math.sin(x / W * TAU * 2.3 + i * 1.7 - turn(5)) + film.off(0.0016) * m
            X = [W * k / 34 for k in range(-1, 36)]
            top = [(x, f(x)) for x in X]
            c = tone(i, 0.17 + 0.05 * (i % 3))
            put(top + [(W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], shade(c, 0.16))                      # a bright rim, as on rolled clay
            put([(x, y + m * 0.012) for x, y in top] + [(W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], c)
    elif kind == "studs":
        p = m / 15
        c = tone(0, 0.20)
        doc.add("Scene", Shape(polygon([(0, 0), (W, 0), (W, H), (0, H)]), fill=c))
        for j in range(int(H / p) + 1):
            for i in range(int(W / p) + 1):
                x, y = (i + 0.5) * p, (j + 0.5) * p
                k = 0.06 * math.sin(i * 0.5 + j * 0.4 - turn(5))
                dot(x + p * 0.05, y + p * 0.07, p * 0.32, shade(c, -0.24), 14)
                dot(x, y, p * 0.31, shade(c, 0.15 + k), 14)
                dot(x + p * 0.012, y + p * 0.016, p * 0.275, shade(c, 0.05 + k), 14)
    elif kind == "shatter":                                                   # shards with dark joints, light that wanders over them
        p = m / 6.5
        nx, ny = int(W / p) + 3, int(H / p) + 3
        pt = {(i, j): ((i - 1 + g.uniform(-0.36, 0.36) + 0.5 * (j % 2)) * p, (j - 1 + g.uniform(-0.36, 0.36)) * p) for i in range(-1, nx + 1) for j in range(-1, ny + 1)}
        doc.add("Scene", Shape(polygon([(0, 0), (W, 0), (W, H), (0, H)]), fill=mix(bg, "#000000", 0.55 if dark else 0.16)))
        for (i, j), a in sorted(pt.items()):
            if i >= nx or j >= ny:
                continue
            b, c, d = pt[i + 1, j], pt[i, j + 1], pt[i + 1, j + 1]
            for no, T in enumerate(((a, b, c), (b, d, c)) if g.random() < 0.5 else ((a, b, d), (a, d, c))):
                x, y = sum(q[0] for q in T) / 3, sum(q[1] for q in T) / 3
                small = lambda k: [(x + (u - x) * k, y + (v - y) * k) for u, v in T]
                lit = 0.5 + 0.5 * math.sin(x / m * 5 + y / m * 3.1 + i * 1.7 + j * 2.3 + no - turn(5))
                q = tone(0, 0.24 + 0.30 * lit)
                put(small(0.91), shade(q, 0.22))
                put(small(0.84), q)
    elif kind == "bubbles":
        for i in range(int(34 * W * H / m / m)):
            r = m * g.uniform(0.012, 0.075)
            x, y0, w_ = g.uniform(0, W), g.uniform(0, 1), g.choice([1, 1, 2])
            y = H + r - ((y0 + film.t * w_ if film.live else y0) % 1.0) * (H + 2 * r)
            x += r * 0.5 * math.sin(turn(3) + i)
            c = tone(i, 0.30)
            dot(x, y, r, c, 22)
            dot(x, y, r * 0.86, tone(i, 0.17), 22)
            dot(x - r * 0.36, y - r * 0.38, r * 0.17, mix(c, "#FFFFFF", 0.55), 10)


# ------------------------------------------------------------------ more patterns on the letters
def skin(kind, on, Q, tall, wide, c, use, bg, seed, film):
    """(which colour, the colours), as bricks7._more_skin."""
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    g = random.Random(seed)
    whole = lambda q: np.floor(q).astype(int)
    dice = lambda *k: (sum(q * m for q, m in zip(k, (73856093, 19349663, 83492791))) ^ seed * 40503) % 997
    go = film.round(5) / TAU if film.live else 0.0
    if kind == "rainbow":
        L = ["#E8322E", "#FF8A1E", "#FFD21F", "#35B44A", "#1C8CE0", "#6A3FD6", "#E24BA8"]
        return whole((z / tall * 0.75 + x / tall * 0.55 + go) * 7) % 7, L
    if kind == "iced":                                                        # a face packed with stones that sparkle by turns, sides of metal
        i, j, k = whole(x), whole(y), whole(z / 0.8)
        d = dice(i, j, k)
        flash = (d + int(film.n) * 37) % 41 < 3
        front = np.where(flash, 5, np.array([1, 2, 2, 3, 3, 4, 4, 5])[d % 8])
        tint = lambda q: mix(q, c, 0.16)
        return np.where(y > 0, front, np.where((whole(z / 1.6) % 5) == 0, 6, 0)), ["#6B7688", tint("#8F9BB0"), tint("#B4C0D2"), tint("#D3DCEA"), tint("#EDF3FB"), "#FFFFFF", "#8C98AB"]
    if kind in ("chrome", "goldbar"):                                         # sky, a dark horizon, and the ground again
        L = ["#20242E", "#5C6678", "#98A4B8", "#D6DDE8", "#FFFFFF", "#AFC4DC"] if kind == "chrome" else ["#4A2E08", "#94650F", "#CF9A1E", "#F2C840", "#FFF0A8", "#E2AE2C"]
        if luminance(bg) < 0.12:
            L[0] = shade(L[0], 0.16)
        k = z / tall + 0.5 + 0.045 * np.sin(x * 0.7 + TAU * go) + 0.03 * y
        i = np.digitize(k, (0.10, 0.22, 0.36, 0.47, 0.54, 0.60, 0.70, 0.82, 0.93))
        i = np.array([2, 3, 4, 3, 2, 0, 1, 5, 3, 4])[i]
        return np.where(np.abs((x * 0.8 + z - tall * 1.6 * (2 * go - 1)) % (tall * 3.2)) < 1.0, 4, i) if film.live else i, L
    if kind == "oil":
        f = np.sin(0.45 * x + 1.8 * np.sin(0.4 * z + TAU * go) + g.uniform(0, 6)) + np.sin(0.6 * z + 1.5 * np.sin(0.35 * x + 0.5 * y))
        L = ["#1B1440", "#5B2BC0", "#C438C8", "#FF6FA0", "#FFC46B", "#58E0B8", "#22A0E0", "#2A3FB8"]
        return whole((f + 2) / 4 * 11) % 8, L
    if kind == "hazard":
        return (whole((x + z * 0.95 + y * 0.4) / 3.0) % 2).astype(int), ["#F7C61A", "#24262D"]
    if kind == "hotrod":                                                      # flames painted on from below
        tongue = 0.42 + 0.24 * np.sin(x * 1.05 + g.uniform(0, 6)) + 0.13 * np.sin(x * 2.3 + g.uniform(0, 6) + TAU * go)
        k = (z / tall + 0.5) / np.maximum(0.10, tongue + 0.22)
        return np.digitize(k, (0.45, 0.80, 1.0, 1.14)), ["#FFE45A", "#FF9A1E", "#E8321A", "#FFFFFF", c if _far(c, "#E8321A") > 170 else "#24262D"]
    if kind == "cow":
        f = np.sin(0.62 * x + g.uniform(0, 6) + 1.2 * np.sin(0.5 * z)) + np.sin(0.70 * z + g.uniform(0, 6) + 1.1 * np.sin(0.55 * x + 0.5 * y))
        return (f > 0.55).astype(int), ["#FBFAF5", "#2A2526"]
    if kind == "circuit":                                                     # traces of light on a dark board, with a pulse that runs
        i, k = whole(x / 1.0), whole(z / 0.8)
        lane, bar = dice(whole(i / 9.0), 0 * i, k) % 5 == 0, dice(i, 1 + 0 * i, whole(k / 8.0)) % 6 == 0
        trace = lane | bar
        pulse = ((i + k + whole(np.full(x.shape, go * 24))) % 24) < 5
        glow = c if luminance(c) > 0.18 else "#39E0FF"
        base = "#123A32" if luminance(bg) > 0.03 else "#1B4C42"
        return np.where(trace, np.where(pulse, 2, 1), 0), [base, glow, mix(glow, "#FFFFFF", 0.65)]
    if kind == "lights":                                                      # bulbs in rows that light up by turns
        i, k = whole(x / 1.0), whole(z / 1.2)
        bulb = (i % 3 == 0) & (k % 3 == 0) & (y > 0)
        lit = (i // 3 + k // 3 + whole(np.full(x.shape, go * 8))) % 2 == 0
        return np.where(bulb, np.where(lit, 1, 2), 0), [c if luminance(c) < 0.5 else shade(c, -0.25), "#FFF6C4", mix(c, "#FFE48A", 0.45)]
    seeds = (dice(whole(x / 1.5), whole(y), whole(z / 2.0)) % 9 == 0)         # a slice of melon: rind below, seeds in the red
    k = z / tall + 0.5 + 0.02 * np.sin(x)
    return np.where(k < 0.10, 0, np.where(k < 0.17, 1, np.where(k < 0.23, 2, np.where(seeds, 4, 3)))), ["#1F7A3A", "#7FC64A", "#F3F7DC", "#F0404E", "#2A1A1E"]


def _far(a, b):
    return sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))


# ------------------------------------------------------------------ more balls
_BOLT = [(0.10, 1.0), (0.62, 1.0), (0.24, 0.22), (0.66, 0.22), (-0.42, -1.0), (-0.10, -0.12), (-0.56, -0.12)]


def ball(kind, film, R, c, use, own, ph, turn):
    """(cells, middle) as bricks7._ball."""
    from .bricks5 import _cells, _grid, _turn
    n = int(math.ceil(R * 2.3 / 2)) * 2
    P = _grid(n, R * 2.3)
    up = P.shape[2] * PLATE / 2
    mid = (n / 2, n / 2, up)
    V = P - [0, 0, up]
    face = math.pi / 4 * 0 + 0.45 * math.sin(film.round(5, 1, ph)) + film.off(0.04)
    Q = V @ _turn(face, 0)
    x, y, z = Q[..., 0] / R, Q[..., 1] / R, Q[..., 2] / R
    far = np.sqrt((V ** 2).sum(-1)) / R
    if kind == "bolts":
        M = Image.new("1", (128, 128))
        ImageDraw.Draw(M).polygon([(64 + a * 60, 64 - b * 60) for a, b in _BOLT], fill=1)
        A = np.asarray(M, bool)
        i, j = np.clip((64 + x * 60).astype(int), 0, 127), np.clip((64 - z * 60).astype(int), 0, 127)
        on = A[j, i] & (np.abs(y) < 0.24) & (np.abs(x) < 1) & (np.abs(z) < 1)
        base = "#FFD21F" if ph < 0.7 else c
        return _cells(on, np.where(z > 0.45, 1, np.where(z < -0.45, 2, 0)), [base, mix(base, "#FFFFFF", 0.35), shade(base, -0.10) if ph >= 0.7 else "#FF9A1E"]), mid
    if kind == "donuts":                                                      # standing, a little turned, icing in front
        r = np.sqrt(x ** 2 + z ** 2)
        on = (r - 0.62) ** 2 + y ** 2 < 0.36 ** 2
        ice = y > 0.02 + 0.09 * np.sin(np.arctan2(z, x) * 7)
        bit = (np.floor(x * R).astype(int) * 7 + np.floor(z * R / 0.8).astype(int) * 13) % 11
        return _cells(on, np.where(ice, np.where(bit < 3, 2 + bit, 1), 0), ["#D9974A", c if luminance(c) > 0.06 else "#FF7AB8", "#FFFFFF", "#FFD21F", "#2FB5E8"]), mid
    if kind == "smileys":
        eye = (np.minimum((x - 0.30) ** 2, (x + 0.30) ** 2) * 2.2 + (z - 0.24) ** 2 < 0.035) & (y > 0)
        q = np.hypot(x, z + 0.02)
        grin = (np.abs(q - 0.56) < 0.12) & (z < -0.14) & (y > 0)
        return _cells(far < 1, np.where(eye | grin, 1, 0), ["#FFD21F" if ph < 0.6 else c if luminance(c) > 0.2 else mix(c, "#FFFFFF", 0.4), "#24262D"]), mid
    if kind == "mirror":
        a, b = np.arctan2(V[..., 1], V[..., 0]) + turn, np.arcsin(np.clip(V[..., 2] / R / np.maximum(far, 1e-6), -1, 1))
        i, j = np.floor(a / TAU * 14).astype(int) % 14, np.floor(b * 4.4).astype(int)
        bit = (i * 71 + j * 113 + int(film.n) // 2 * 31) % 9
        return _cells(far < 1, np.where(bit < 3, 0, np.where(bit < 6, 1, np.where(bit < 8, 2, 3))), ["#8E9AB0", "#C6D0E0", mix(c, "#FFFFFF", 0.3), "#FFFFFF"]), mid
    if kind == "gems":
        r = np.abs(V[..., 0]) + np.abs(V[..., 1])
        T = V @ _turn(turn, 0)
        r = np.maximum(np.abs(T[..., 0]), np.abs(T[..., 1])) * 1.25 / R
        k = V[..., 2] / R
        on = r < np.where(k > 0.28, 0.92 - (k - 0.28) * 1.1, 0.92 * (k + 1) / 1.28)
        on &= (k > -1) & (k < 0.72)
        i = np.where(k > 0.28, 2, np.where(np.abs(T[..., 0]) > np.abs(T[..., 1]), 0, 1))
        return _cells(on, i, [shade(c, -0.12), shade(c, 0.12), mix(c, "#FFFFFF", 0.45)]), mid
    if kind == "clouds":
        on = np.zeros(far.shape, bool)
        for a, b, d, r in ((-0.52, 0, -0.15, 0.40), (0.02, 0, 0.12, 0.52), (0.50, 0.05, -0.12, 0.42), (0.05, 0.25, -0.18, 0.42)):
            on |= (x - a) ** 2 + (y - b) ** 2 + ((z - d) * 1.1) ** 2 < (r + 0.03 * math.sin(film.round(4, 1, ph + a))) ** 2
        return _cells(on & (z > -0.46), np.where(z < -0.22, 1, 0), ["#FBFCFF", "#CFDDF0"]), mid
    if kind == "flowers":
        a, r = np.arctan2(z, x) + 0.3 * math.sin(film.round(5, 1, ph)), np.hypot(x, z)
        on = (r < 0.62 + 0.32 * np.cos(a * 5)) & (np.abs(y) < 0.20) | (r < 0.32) & (np.abs(y) < 0.32)
        core = r < 0.32
        return _cells(on, np.where(core, 1, 0), [c, "#FFD21F" if _far(c, "#FFD21F") > 150 else "#8A4A20"]), mid
    T = V @ _turn(turn, 0.5) / R                                              # rings
    on = (np.sqrt(T[..., 0] ** 2 + T[..., 2] ** 2) - 0.72) ** 2 + T[..., 1] ** 2 < 0.21 ** 2
    return _cells(on, (np.floor(np.arctan2(T[..., 2], T[..., 0]) / TAU * 8).astype(int) % 2), [c, mix(c, own if isinstance(own, str) else "#FFFFFF", 0.6)]), mid


# ------------------------------------------------------------------ how a field of bricks may be coloured, and what is on it
MORE_KINDS = {"drops": "Drops that cross", "bars": "Equalizer", "canyon": "Terraces", "heart": "Hearts that spread", "star": "Stars that spread", "weave": "Woven bumps"}


def lift(kind, u, v, run, own):
    """-1 .. 1, for the kinds of MORE_KINDS. run(seconds, way): how far on it is."""
    if kind == "drops":
        return max(-1.0, min(1.0, 0.62 * sum(math.cos(math.hypot(u - a, v - b) * 0.46 - run(3.4) + c) * math.exp(-math.hypot(u - a, v - b) / 17) for a, b, c in own["drops"])))
    if kind == "bars":
        i, j = math.floor(u / 4), math.floor(v / 4)
        h = random.Random(i * 911 + j * 131 + own["no"])
        return 0.95 * math.sin(run(h.choice([1.6, 2.2, 3.0])) + h.uniform(0, TAU)) * h.uniform(0.35, 1.0)
    if kind == "canyon":
        q = u * 0.16 + v * 0.05 + 1.5 * math.sin(v * 0.11 + own["ph"] + 0.5 * math.sin(run(7))) + 0.7 * math.sin(u * 0.21 - v * 0.13 + run(9))
        return round(math.sin(q) * 2.4) / 2.4
    if kind in ("heart", "star"):
        x, y = (u - v) * 1.05, (u + v) * 0.62                                 # as it is seen on the page
        if kind == "heart":
            r = 1.05 * math.hypot(x, 0.72 * abs(x) + (y - 2.2) * 1.15)
        else:
            r = math.hypot(x, y) * (1.0 - 0.27 * math.cos(5 * math.atan2(x, -y)))
        return math.cos(r * 0.42 - run(4))
    k = math.sin(u * 0.42 + own["ph"]) * math.sin(v * 0.42)                   # over and under by turns
    return max(-1.0, min(1.0, 1.25 * k * math.cos(run(5)) + 0.75 * math.sin((u + v) * 0.21 + run(5))))


def painter(kind, shades, cols, bg, n, W, s, plan, seed):
    """-> colour(u, v, z, level of the column)"""
    from .bricks8 import _bond
    top = len(shades) - 1
    if kind == "foam":
        return lambda u, v, z, k: "#FBFDFF" if z == k and z >= n - max(0, n // 5) else mix(shades[z], "#FFFFFF", 0.35) if z == k and z == n - 1 - n // 5 else shades[z]
    if kind == "courses":
        many = len(cols)
        return lambda u, v, z, k: cols[z % many]
    if kind == "confetti":
        many = len(cols)
        return lambda u, v, z, k: cols[(hash((plan[u, v], 7) if plan else _bond(z, u, v)) ^ seed) % 9973 % many]
    if kind == "fade":
        L = [mix(cols[i], cols[i + 1], q / 5) for i in range(len(cols) - 1) for q in range(5)]
        half = W / s / iso.C30 / 2 + 1
        return lambda u, v, z, k: shade(L[min(len(L) - 1, max(0, int(((math.floor(u / 2) * 2 - math.floor(v / 2) * 2) / half + 1) / 2 * len(L))))], 0.16 * (z / max(1, top) - 0.5))
    if kind == "land":
        L = ["#0F4C8A", "#1C7FC4", "#4FC3DC", "#F0DDA0", "#7CC24A", "#4B9A3A", "#8C8F96", "#FBFDFF"]
        return lambda u, v, z, k: L[min(7, int(z / (top + 1) * 8))]
    if kind == "lava":
        L = ["#FFE45A", "#FF9A1E", "#E8431A", "#6A2320", "#3E2628", "#2E2226"]
        return lambda u, v, z, k: L[min(5, int(z / (top + 1) * 6.5))]
    if kind == "night":
        lit = max(cols, key=luminance)
        glow = lit if luminance(lit) < 0.85 else "#FFE07A"
        return lambda u, v, z, k: mix("#141A34", shades[z], 0.22 + 0.1 * (z % 2)) if z < k or z < n * 0.55 else mix(glow, "#FFFFFF", 0.35 * (z / max(1, n)))
    return lambda u, v, z, k: shades[z]


def riders(doc, film, kind, g, use, bg, W, H, s, kit, height, keep=None):
    """Things over the field: loose bricks that hover, balls and blobs that go up and down with it. height(u, v): of the field there, without steps in time."""
    from .bricks5 import _set, _soft
    from .bricks7 import _ball, _clay
    from .bricks8 import SIZES, brick
    if kind in ("none", None):
        return []
    out, m = [], min(W, H)
    want = {"bricks": 15, "balls": 8, "clay": 7, "mixed": 13}[kind]
    R0 = min(3.4, m / s / 9)
    at = []
    for _ in range(400):
        if len(at) >= want * max(1.0, (W * H / m / m) ** 0.7):
            break
        X, Y = g.uniform(0.04, 0.96) * W, g.uniform(0.06, 0.95) * H
        if all(math.hypot(X - a, Y - b) > (0.20 if kind != "bricks" else 0.16) * m for a, b in at) and not (keep and keep(X, Y)):
            at.append((X, Y))
    at.sort(key=lambda q: q[1])
    for i, (X, Y) in enumerate(at):
        x, y = (X - kit.ox) / s, (Y - kit.oy) / s
        u, v = x / (2 * iso.C30) + y, y - x / (2 * iso.C30)
        u, v = u + 1.5, v + 1.5
        ph, c = g.random(), g.choice(use)
        what = {"bricks": "brick", "clay": "clay"}.get(kind) or (g.choice(["brick", "brick", "clay", "ball"]) if kind == "mixed" else "ball")
        z = height(u, v)
        if what == "brick":
            a, b, h = *g.choice(SIZES[:8]), g.choice([BRICK, BRICK, PLATE])
            z += 2.6 + 1.1 * math.sin(film.glide(4, 1, ph))
            px, py = kit.at(u, v, z)
            stud = s * 1.12
            if ONLY.get():
                glide.tell(doc, film.n, f"Thing {i}", px, py, stud, "Front")
            else:
                brick(doc, film, a, b, h, c, px, py, stud, i, "Front")
            out.append((px, py, 1.6 * s, i))
            continue
        R = R0 * g.uniform(0.75, 1.2)
        px, py = kit.at(u, v, z + R * 0.78)
        out.append((px, py, R * s * 0.92, i))
        if ONLY.get():
            glide.tell(doc, film.n, f"Thing {i}", px, py, s if what == "clay" else s * 0.55, "Front")
            [g.random() for _ in range(3)]
            continue
        g2 = random.Random(g.random())
        [g.random() for _ in range(2)]
        film.dice = random.Random(film.seed + 7919 * film.n + 104729 * i)
        if what == "clay":
            name = f"Thing {i}" if film.live else "Front"
            if film.live:
                glide.tell(doc, film.n, name, px, py, s, "Front")
            _clay(film, _soft(g2), ph, R, c, False, film.round(7, 1, ph))(doc, name, px, py, s)
            continue
        which = g2.choice(["planets", "mirror", "smileys", "eyes", "donuts", "stripes"])
        vox, mid = ball(which, film, R / 0.55, c, use, c, ph, film.round(6, 1, ph)) if which in BALLS else _ball("planets" if which == "stripes" else which, film, min(4.4, R / 0.55) if which == "stripes" else R / 0.55, c, use, g2.choice(use), ph, film.round(6, 1, ph))
        if vox:
            _set(doc, film, vox, mid, px, py, s * 0.55, i, "Front")
    return out


# ------------------------------------------------------------------ a word that rises out of the waves
RISING = {"turns": "Letter by letter", "together": "All at once", "middle": "From the middle", "still": "It stays up"}
INKS = {"one": "One color", "each": "Every letter another color", "fade": "Fades through the word", "gold": "Gold", "white": "White"}
FACES = {"block": "Square blocks", "chunky": "Chunky sans", "round": "Round balloon", "slab": "Slab serif", "groovy": "Groovy seventies", "fat": "Fat display"}


def _cells_of(lines, face, logo, pitch):
    """{(u, v): number of the letter}, middle at (0, 0): the word lies on the ground and is read along u."""
    from .bricks7 import FINE, _letter, _look_up
    out, no = {}, 0
    tall = 7 * pitch if not logo else 30
    lead = tall + 3 * pitch
    for i, L in enumerate(lines):
        x, cells = 0, []
        for q in L:
            if q == " ":
                x += 4 * pitch
                continue
            D = pixelfont.G.get(q)
            if face == "block" and D and not logo:
                P = [(c, r) for r, row in enumerate(D) for c, on in enumerate(row) if on == "1"]
                x0 = min(p[0] for p in P)
                w = max(p[0] for p in P) - x0 + 1
                cells += [(x + (c - x0) * pitch + a, r * pitch + b, no) for c, r in P for a in range(pitch) for b in range(pitch)]
                x += (w + 1) * pitch
            else:
                A, wide, foot, room = _letter(q, face if face != "block" else "chunky", tall)
                high = A.shape[0] / FINE - 2 * room if logo else tall
                w = int(math.ceil(wide))
                a, b = np.meshgrid(np.arange(w) + 0.5, np.arange(-1, int(math.ceil(high)) + (3 if not logo else 0)) + 0.5)
                on = _look_up(A, (a + room) * FINE - 0.5, (high - b + foot) * FINE - 0.5) > -0.12
                cells += [(x + int(e), int(math.floor(f)), no) for e, f in zip(a[on], b[on])]
                x += w + max(1, pitch)
            no += 1
        wide = max((c[0] for c in cells), default=0) + 1
        for a, b, k in cells:
            out[a - wide // 2, b + i * lead - ((len(lines) - 1) * lead + tall) // 2] = k
    return out, no


def brick_surge(rng, W, H, pal=None):
    from .bricks5 import Film
    from .bricks7 import _in_lines
    from .bricks8 import _laid, height_of
    p = params.get()
    name, cols, bg = _colors(rng, pal)
    typed = " ".join("".join(q for q in params.typed() if q in pixelfont.G and q not in ".:-" or q in "!?&'+")[:24].split())
    word = typed or rng.choice([w for w in WORDS if len(w) <= 8] or WORDS)
    logo = None
    if p.logo:
        from . import ownlogo
        logo = p.logo if ownlogo.rings(p.logo) else None
    lines = [[f"logo:{logo}"]] if logo else _in_lines(word)
    kind = _pick("brk_wave", rng.choice(["swell", "swell", "ripple", "ripple", "hills", "drops", "spiral", "canyon", "bars"]))
    how = _pick("brk_rise", rng.choice(["bricks", "bricks", "bricks", "plates"]))
    how = "bricks" if how in ("smooth", "towers") else how
    paint = _pick("brk_paint", rng.choice(["height", "height", "height", "foam", "night", "fade"]))
    ink = _pick("brk_ink", rng.choice(["one", "one", "each", "white", "gold"] if paint != "foam" else ["one", "one", "each"]))
    face = _pick("brk_face", rng.choice(["block", "block", "chunky", "round"]))
    go = _pick("brk_up", rng.choice(["turns", "turns", "middle", "together"]))
    extra = _pick("brk_extra", rng.choice(["none", "none", "bricks", "bricks", "clay", "mixed"]))
    film = Film(rng)
    longest = max(len(L) for L in lines)
    pitch = 1 if longest > 7 and not logo else 2
    if pitch == 1:
        face = "block"                                                        # too small for anything finer
    cells, many = _cells_of(lines, face, logo, pitch)
    X = [(u - v) * iso.C30 for u, v in cells] or [0]
    Y = [(u + v) * iso.S30 for u, v in cells] or [0]
    hz = PLATE if how == "plates" else BRICK
    n = {"low": 2, "medium": 3, "high": 5}.get(_pick("brk_high", rng.choice(["low", "medium", "medium"])), 3) * (3 if hz == PLATE else 1)
    rise = n + (3 if hz == BRICK else 7)
    s = min(W * 0.86 / (max(X) - min(X) + 2), H * 0.74 / (max(Y) - min(Y) + 2 + rise * hz)) * min(1.5, max(0.4, p.logo_size))
    s = min(s, min(W, H) / 26)
    dice = random.Random(rng.random())
    L_ = [c for c in cols]
    solid = max(L_ + ["#FBFAF5", "#24262D"], key=lambda c: min([_far(c, q) for q in cols if q != c] or [0]) + dice.random() * 60)
    ramp = _ramp_of(rng, [c for c in cols if c != solid] or cols)
    if ink == "white":
        ramp = [mix(c, "#1B2A4A", 0.25 + 0.5 * max(0.0, luminance(c) - 0.35)) for c in ramp]
        solid = "#FBFAF5"
    elif ink == "gold":
        ramp = [mix(c, "#1A1A2A", 0.30 + 0.5 * max(0.0, luminance(c) - 0.3)) for c in ramp]
        solid = "#F2C230"
    else:                                                                     # the field stands back a little, the letters don't
        light = luminance(solid) > 0.32
        ramp = [mix(c, "#141C38", 0.10 + 0.55 * max(0.0, luminance(c) - 0.30)) if light else mix(c, "#FFFFFF", 0.20 + 0.5 * max(0.0, 0.35 - luminance(c))) for c in ramp]
    shades = [ramp[min(len(ramp) - 1, int(i / (n + 1) * len(ramp)))] for i in range(n + 1)]
    shades = [shade(c, 0.05 * ((i % 2) - 0.5)) if i and shades[i - 1] == c else c for i, c in enumerate(shades)]
    field = sum(luminance(c) for c in shades) / len(shades)
    inks = [c for c in cols if abs(luminance(c) - field) > 0.13 and min(_far(c, q) for q in shades) > 110] or [solid]
    look = {"each": lambda k: inks[k % len(inks)], "fade": lambda k: mix(inks[0], inks[-1] if len(inks) > 1 else mix(inks[0], "#FFFFFF", 0.6), k / max(1, many - 1))}.get(ink, lambda k: solid)
    if ink == "one" and paint in ("night", "land", "lava", "confetti", "courses"):
        look = lambda k: "#FBFAF5" if paint != "land" else "#E8322E"
    deep = height_of(kind, rng, film)
    t = film.t if film.live else 0.0

    def up(k):
        """How far letter k is out of the field: 1 .. 0 .. 1 in the loop, which starts with the word up."""
        if not film.live or go == "still":
            return 1.0
        at = {"turns": k / max(1, many - 1), "middle": abs(k - (many - 1) / 2) / max(1.0, (many - 1) / 2)}.get(go, 0.0) if many > 1 else 0.0
        ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
        return 1.0 - ease((t - 0.26 - 0.14 * at) / 0.12) + ease((t - 0.58 - 0.16 * at) / 0.14)
    doc = Doc(W, H, shades[0])
    glide.tell(doc, film.n)
    mx, my = (max(X) + min(X)) / 2, (max(Y) + min(Y)) / 2
    kit = Kit(doc, s, W / 2 - mx * s, H / 2 - my * s + rise * hz * s * 0.62)
    outs = [up(k) for k in range(many)]
    top_of = lambda u, v: round((deep(u + 0.5, v + 0.5) + 1) / 2 * n)
    levels = {c: (lambda low: round(low + (rise - low) * outs[k]))(top_of(*c)) for c, k in cells.items()}

    def cover(w, h, win=None):
        """How much of each place belongs to the letters."""
        x0, y0, wide = win or (0, 0, W)
        q = w / wide
        pic = Image.new("L", (w, h))
        d = ImageDraw.Draw(pic)
        for (u, v), z in levels.items():
            if outs[cells[u, v]] > 0.35:
                up_, low = z * hz + hz, top_of(u, v) * hz + hz
                d.polygon([((a - x0) * q, (b - y0) * q) for a, b in (kit.at(u, v, up_), kit.at(u + 1, v, up_), kit.at(u + 1, v, low), kit.at(u + 1, v + 1, low), kit.at(u, v + 1, low), kit.at(u, v + 1, up_))], fill=255)
        return np.asarray(pic, np.float32) / 255
    if not ONLY.get():
        reach = int((W / iso.C30 + 2 * H) / s / 2) + int(rise * hz) + 12
        vox = {}
        seed = dice.randrange(10 ** 6)
        color = painter(paint, shades, _apart(cols, solid, 0.2), bg, n, W, s, None, seed)
        for u in range(-reach, reach):
            for v in range(-reach, reach):
                x, y = kit.at(u + 0.5, v + 0.5, 0)
                if not (-s * 3.5 < x < W + s * 3.5 and -s * 4 < y < H + s * (rise * hz + 4)):
                    continue
                low = top_of(u, v)
                k = cells.get((u, v))
                if k is None:
                    for z in range(low + 1):
                        vox[u, v, z] = color(u, v, z, low)
                else:
                    c, z1 = look(k), levels[u, v]
                    for z in range(z1 + 1):
                        vox[u, v, z] = color(u, v, z, z1) if z <= low and (z1 > low or outs[k] < 0.02) else c if z == z1 else shade(c, -0.06 if z % 2 else -0.13)
        lay = _laid(Build(vox, random.Random(1), hz=hz))
        lay.quick = True
        lay.thin = p.word_set >= 25 and len(vox) > 15000                      # (or the file grows too large)
        doc.fine = film.live
        if len(vox) > 9000 and kit.real:
            kit.fine = True
        still = anim._T.set(None)
        try:
            lay.draw(kit, None)
        finally:
            anim._T.reset(still)
    smooth = height_of(kind, None, film, deep, True)
    bx = (min(X) - 3) * s + kit.ox, (max(X) + 3) * s + kit.ox
    still = anim._T.set(None)
    try:
        near = cover(60, max(8, round(60 * H / W)))
        wide_ = np.pad(near, 4)[4:-4, 4:-4]
        busy = lambda x, y: bx[0] < x < bx[1] and _near(wide_, x / W, y / H, 7)
        round_ = riders(doc, film, extra, random.Random(dice.random()), _apart(cols, shades[n // 2], 0.2), bg, W, H, s, kit, lambda u, v: (smooth(u, v) + 1) / 2 * n * hz + hz, busy if not film.live or min(outs) >= 1 else _still_busy(cells, kit, rise, hz, W, H))
    finally:
        anim._T.reset(still)
    doc.parts = {"logo": cover, "round": round_, "own": cover}
    bolts.tell(W, H, round_, cover, solid=True, stand=lambda w, h, balls=False: cover(w, h))
    what = "Logo" if logo else word.title()
    title = f"{what} Rising Out of {name} Toy Brick Waves, Isometric 3D Building Block Typography, Playful Lettering in a Field of Studded Bricks"
    return doc, _say("brick_surge", f"{what} in Toy Brick Waves", title, [f"{what} in Brick Waves", "Word Built From Toy Bricks", "Isometric Brick Lettering"], f"{'A logo' if logo else 'The word ' + what} that rises out of a field of toy bricks in waves.",
                     ["lettering", "typography", "word", "waves", "isometric", "background", "stacked", "3d text", *([] if logo else [q.lower() for q in lines])], [*{solid: 1, **{c: 1 for c in ramp}}][:6], doc.background)


def _near(A, x, y, r):
    h, w = A.shape
    i, j = int(y * h), int(x * w)
    return bool((A[max(0, i - r):i + r + 1, max(0, j - r):j + r + 1] > 0.2).any())


def _still_busy(cells, kit, rise, hz, W, H):
    """Where the word is when it is up: nothing else goes there, in no picture of the video."""
    A = np.zeros((max(8, round(60 * H / W)), 60), np.float32)
    for u, v in cells:
        x, y = kit.at(u + 0.5, v + 0.5, rise * hz + hz)
        i, j = int(y / H * A.shape[0]), int(x / W * 60)
        if 0 <= i < A.shape[0] and 0 <= j < 60:
            A[i, j] = 1
    return lambda x, y: _near(A, x / W, y / H, 7)


STYLES = {"brick_surge": "A word rising out of toy brick waves (type a word)"}
GENERATORS = {"brick_surge": brick_surge}
OPTIONS = (
    (("brick_surge",), [("brk_face", "Letters", {**_ANY, **FACES}), ("brk_ink", "Their color", {**_ANY, **INKS}), ("brk_up", "They rise (video)", {**_ANY, **RISING}),
                        ("brk_wave", "The field stands in", {**_ANY, "swell": "Waves", "ripple": "Ripples", "hills": "Hills", "steps": "Pyramids", "spiral": "A whirl", "zigzag": "Zigzag", **MORE_KINDS}), ("brk_rise", "Built from", {**_ANY, "bricks": "Real bricks", "plates": "Flat plates (finer steps)"}),
                        ("brk_paint", "Colored", {**_ANY, **PAINTS}), ("brk_high", "How high", {**_ANY, **HIGHS}), ("brk_extra", "On the waves", {**_ANY, **EXTRAS}), ("brk_volt", "Lightning", {**_ANY, **{k: v for k, v in VOLTS.items() if k in ("none", "storm", "strike", "arcs", "burst")}}),
                        ("brk_burn", "Fire", {**_ANY, **{k: v for k, v in BURNS.items() if k in ("none", "letters", "floor", "embers", "inferno")}}), ("brk_film", "Movement (video)", {**_ANY, "hand": "Stop motion, moved by hand", "twos": "Stop motion, finer steps", "smooth": "Smooth"}), _COLORS, _FINISH]),
)
