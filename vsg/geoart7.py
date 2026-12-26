"""Loud lettering (own words and designs, general techniques):
  cartoon_word - fat slanted rainbow letters with thick outlines, a smiley for an O, clouds and sparkles
  chrome_echo  - one word stacked again and again in chrome over a neon grid
  globe_echo   - two inks: words repeated solid and hollow behind a big wire globe
  arrow_map    - big words joined by striped arrows, with discs and wires between them
  warp_letters - a block of fat letters swelling in the middle
  slant_type   - a question and its answer, huge and slanted, edge to edge"""
import math
import random

import pyclipper as pc

from . import anim
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _rect
from .geoart4 import _pick
from .geoart5 import _letter, _off
from .geoart6 import _measure, _word
from .overprint import SC, _to_path, _union
from .retro3d import seal
from .spectrum import _ramp


def _ink(S):
    c = pc.Pyclipper()
    c.AddPaths(S, pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD)


def _dense(P, step):
    """Extra points along the edges, so a shape can be bent."""
    out = []
    for r in P:
        q = []
        for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / SC / step))
            q += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        out.append(q)
    return out


def _bend(P, f):
    return [[(int(a * SC), int(b * SC)) for a, b in (f(x / SC, y / SC) for x, y in r)] for r in P]


def _sweep(P, dx, dy, n=14):
    """The solid a shape leaves behind when it is pushed along (dx, dy)."""
    parts = []
    for r in P:
        for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
            q = [(x0, y0), (x1, y1), (int(x1 + dx * SC), int(y1 + dy * SC)), (int(x0 + dx * SC), int(y0 + dy * SC))]
            if abs(pc.Area(q)) > 4:
                parts.append(q if pc.Orientation(q) else q[::-1])
    moved = [[(int(x + dx * SC), int(y + dy * SC)) for x, y in r] for r in P]
    return _clip(_clip(_union(parts), P, pc.CT_UNION), moved, pc.CT_UNION)


# ---------------------------------------------------------------- cartoon word
TOON = [["GOOD", "VIBES"], ["MORE", "LOVE"], ["HELLO", "WORLD"], ["SO", "HAPPY"], ["COOL", "BEANS"], ["GOOD", "TIMES"], ["SMOOTH"], ["WOOHOO"], ["ENJOY", "TODAY"], ["LOL"], ["SOUL", "FOOD"], ["GOOD", "LUCK"], ["YOU", "ROCK"]]
RAIN = [["#0A3AA8", "#4A1A9A", "#E0145A", "#FF2A1E", "#FF9A1E", "#FFE01E", "#1EA83A"], ["#FF3EA5", "#FF7A3E", "#FFD23E", "#3EDC97", "#3EA5FF", "#8A5BFF"], ["#00C2FF", "#3A6BFF", "#8A3FFC", "#FF3FB4", "#FF6F61"], ["#FF9A3E", "#FF5A5F", "#C7368F", "#6A2FA0"]]


def cartoon_word(rng, W, H, pal=None):
    words = rng.choice(TOON)
    bow = rng.choice(RAIN)
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#FFF4D6", "#BFEBFF", "#FFD1E8", "#C9F7D9"])
    ink = "#0B0A10"
    doc = Doc(W, H, bg)
    for l in ("Clouds", "Letters", "Sparkles"):
        doc.layer(l)
    m = min(W, H)
    lw = m * 0.013
    page = _page(W, H)

    def put(P, c, layer="Letters"):
        _put(doc, layer, _clip(P, page, AND), c)

    def cloud(x, y, s):
        P = _union(_polys([_ell(x + a * s, y + b * s, r * s, r * s, n=60) for a, b, r in ((-1.5, 0.15, 0.5), (-0.8, -0.2, 0.72), (0.1, -0.35, 0.85), (0.95, -0.05, 0.65), (1.55, 0.2, 0.45), (0, 0.25, 0.6), (-0.8, 0.3, 0.5), (0.8, 0.32, 0.5))]))
        put(_off(P, lw * 0.9, pc.JT_ROUND), ink, "Clouds")
        put(P, "#FFFFFF" if bg != "#FFFFFF" else "#FFFFFF", "Clouds")
    maxw, tot = W * 0.8, H * 0.6
    mgx = (W - maxw) / 2
    hs = []
    for w in words:
        hs.append(min(maxw / _measure(w, "montserrat_bold", 40) * 1000, tot / len(words) * 1.25))
    f = min(1, tot / (sum(hs) + m * 0.05 * (len(hs) - 1)))
    hs = [h * f for h in hs]
    title_arc = rng.random() < 0.6
    y = (H - sum(hs) - m * 0.05 * (len(hs) - 1)) / 2 + (H * 0.045 if title_arc else 0)
    cloud(W * 0.13, y + sum(hs) * 0.95, m * 0.13)
    cloud(W * 0.87, y + hs[0] * 0.18, m * 0.14)
    if W > H * 1.2:
        cloud(W * 0.78, y + sum(hs) * 1.08, m * 0.09)
    slant = rng.choice([0.0, 0.12, 0.16])
    ramp = _ramp(bow, 80)
    swap = rng.random() < 0.5
    balls = []
    for wi, (w, h) in enumerate(zip(words, hs)):
        ww = min(maxw, _measure(w, "montserrat_bold", 40) * h / 1000)
        x0 = (W - ww) / 2 + slant * h / 2
        S, boxes = _word(w, "montserrat_bold", x0, y, x0 + ww, y + h, 40)
        wob = rng.uniform(0, 6)
        tilt = [rng.uniform(-0.05, 0.05) for _ in boxes]
        drop = [math.sin(q * 1.9 + wob) * h * 0.035 for q in range(len(boxes))]
        O = [q for q, b in enumerate(boxes) if b[0] == "O"]
        face = rng.choice(O) if O and not balls else None
        cols = []
        for q, (ch, a, b, c, d) in enumerate(boxes):
            L, _ = _word(ch, "montserrat_bold", a, b, c, d)
            cx, cy = (a + c) / 2, (b + d) / 2
            ca, sa = math.cos(tilt[q]), math.sin(tilt[q])
            L = _bend(_ink(L), lambda px, py: (cx + (px - cx) * ca - (py - cy) * sa - slant * (py - y - h), cy + (px - cx) * sa + (py - cy) * ca + drop[q]))
            if q == face:
                balls.append((cx - slant * (cy - y - h), cy + drop[q], max(c - a, d - b) * 0.56))
                continue
            cols.append((L, a, c))
        ex, ey = h * 0.085, h * 0.05
        for L, a, c in cols:                                          # outline round the whole solid, then side, then face
            put(_off(_sweep(L, ex, ey), lw, pc.JT_ROUND), ink)
        for L, a, c in cols:
            put(_off(_sweep(L, ex, ey), lw, pc.JT_ROUND), ink)
            t = ((a + c) / 2 - W * 0.1) / (W * 0.8)
            side = ramp[max(0, min(79, int(((t + 0.45) % 1.0) * 79)))]
            put(_sweep(L, ex, ey), mix(side, "#000000", 0.12))
            put(_off(L, lw * 0.75, pc.JT_ROUND), ink)
            tt = (lambda v: 1 - v) if swap and wi else (lambda v: v)
            g = [ramp[max(0, min(79, int(tt((a - W * 0.1 + (c - a) * z / 13) / (W * 0.8)) * 79)))] for z in range(14)]
            _grad(doc, "Letters", _clip(L, page, AND), (a, 0), (c, 0), g)
            hi = _clip(L, _bend(L, lambda px, py: (px + h * 0.022, py + h * 0.03)), SUB)                      # a light edge along the top left
            hi = _off(hi, -h * 0.004) if hi else []
            put(hi, mix("#FFFFFF", bow[0], 0.12))
        y += h + m * 0.05
    for x, yb, r in balls:
        kind = rng.choice(["shades", "smile", "flower", "wink"])
        sun = rng.choice(["#FFE21E", "#FFE21E", "#FF9EC8", "#7DE2FF"])
        if kind == "flower":
            pet = rng.choice([c for c in bow if luminance(c) > 0.15 and c != sun])
            P = _union(_polys([_ell(x + r * 0.95 * math.cos(q * math.pi / 4), yb + r * 0.95 * math.sin(q * math.pi / 4), r * 0.42, r * 0.42, n=50) for q in range(8)]))
            put(_off(P, lw, pc.JT_ROUND), ink)
            put(P, pet)
        put(_polys([_ell(x, yb, r + lw, r + lw, n=120)]), ink)
        B = _polys([_ell(x, yb, r, r, n=120)])
        put(B, sun)
        put(_clip(B, _polys([_ell(x - r * 0.12, yb - r * 0.12, r, r, n=120)]), SUB), mix(sun, "#D86A00", 0.35))
        put(_polys([[(x - r * 0.62 + r * 0.2 * math.cos(t) * 0.75 - r * 0.09 * math.sin(t) * -0.66, yb - r * 0.5 - r * 0.2 * math.cos(t) * 0.66 + r * 0.09 * math.sin(t) * 0.75) for t in (q / 30 * 6.283 for q in range(30))]]), "#FFFFFF")
        smile = _clip(_polys([_ell(x, yb + r * 0.12, r * 0.62, r * 0.6, 0, math.pi, 60)]), _polys([_ell(x, yb + r * 0.02, r * 0.66, r * 0.5, 0, math.pi, 60)]), SUB)
        if kind == "wink" or rng.random() < 0.4:                        # an open laughing mouth
            M = _polys([_ell(x, yb + r * 0.16, r * 0.55, r * 0.55, 0, math.pi, 60)])
            put(M, ink)
            put(_clip(_off(M, -r * 0.045), _polys([_ell(x, yb + r * 0.72, r * 0.36, r * 0.3, n=50)]), AND), "#F2334B")
        else:
            put(smile, ink)
        if kind == "shades":
            for d in (-1, 1):
                q = _union(_polys([_ell(x + d * r * 0.36, yb - r * 0.18, r * 0.3, r * 0.27, 0, math.pi, 40), _rect(x + d * r * 0.36 - r * 0.3, yb - r * 0.36, x + d * r * 0.36 + r * 0.3, yb - r * 0.16)]))
                put(q, ink)
                put(_polys([[(x + d * r * 0.36 - r * 0.2, yb - r * 0.3), (x + d * r * 0.36 - r * 0.06, yb - r * 0.3), (x + d * r * 0.36 - r * 0.14, yb - r * 0.06), (x + d * r * 0.36 - r * 0.24, yb - r * 0.12)]]), "#FFFFFF")
            put(_polys([_rect(x - r * 0.8, yb - r * 0.37, x + r * 0.8, yb - r * 0.28)]), ink)
        else:
            for d in (-1, 1):
                if kind == "wink" and d > 0:
                    put(_clip(_polys([_ell(x + r * 0.32, yb - r * 0.12, r * 0.2, r * 0.18, math.pi, 2 * math.pi, 40)]), _polys([_ell(x + r * 0.32, yb - r * 0.05, r * 0.17, r * 0.17, n=50)]), SUB), ink)
                else:
                    put(_polys([_ell(x + d * r * 0.3, yb - r * 0.26, r * 0.12, r * 0.26, n=50)]), ink)
                    put(_polys([_ell(x + d * r * 0.3 - r * 0.03, yb - r * 0.36, r * 0.045, r * 0.09, n=30)]), "#FFFFFF")
    if title_arc:                                                     # a small line of type arched over the top
        t = rng.choice(["GOOD DAYS AHEAD", "TODAY AND EVERY DAY", "MADE WITH JOY", "ALWAYS AND FOREVER", "STAY GOLDEN", "ONE MORE TIME"])
        R = W * 0.62
        hh = m * 0.05
        ln = _measure(t, "montserrat_bold", 90) * hh / 1000
        S, boxes = _word(t, "montserrat_bold", 0, 0, ln, hh, 90)
        top = max(H * 0.06, (H - sum(hs) - m * 0.05 * (len(hs) - 1)) / 2 + H * 0.045 - m * 0.2)
        S = _bend(_dense(_ink(S), m * 0.004), lambda px, py: (W / 2 + (R - py) * math.sin((px - ln / 2) / R), top + R - (R - py) * math.cos((px - ln / 2) / R)))
        _grad(doc, "Letters", _clip(S, page, AND), (W / 2 - ln / 2, 0), (W / 2 + ln / 2, 0), _ramp(bow, 40))
    for q in range(rng.choice([5, 6, 7])):                               # four-pointed glints, set around the word
        a = q / 6 * 2 * math.pi + rng.uniform(-0.3, 0.3)
        x, yb, s = W / 2 + W * 0.45 * math.cos(a), H * 0.53 + H * 0.42 * math.sin(a), m * rng.uniform(0.03, 0.06)
        if title_arc and yb < H * 0.36 and abs(x - W / 2) < W * 0.36:                   # not over the arched line
            continue
        P = _polys([[(x + s * (abs(math.cos(t)) ** 3) * math.copysign(0.62, math.cos(t)), yb + s * (abs(math.sin(t)) ** 3) * math.copysign(1.25, math.sin(t))) for t in (z / 64 * 6.283 for z in range(64))]])
        put(_off(P, lw * 0.55, pc.JT_ROUND), ink, "Sparkles")
        put(P, "#FFF01E", "Sparkles")
    seal(doc, W, H)
    tx = " ".join(words).title()
    title = f"{tx} Cartoon Lettering in Rainbow Gradient with Smiley Face, Clouds and Sparkles, Fun Bold Outline Retro Sticker Style Background"
    return doc, _out("cartoon_word", "Rainbow Cartoon Lettering", title, [f"{tx} Rainbow Lettering", "Smiley Cartoon Type", "Fun Retro Sticker Words"],
                     "Fat slanted letters in rainbow colours with thick outlines, a grinning O, puffy clouds and glints.",
                     ["lettering", "smiley", "rainbow", "cartoon", "retro", "sticker", "happy", "typography", "90s"], bow[:5], bg)


# ---------------------------------------------------------------- chrome echo
ECHO = [("HYPER DRIVE", ["SPEED", "SOUL", "SIGNAL", "ENGAGED"]), ("NIGHT MODE", ["SYSTEM", "READY", "GO", "ONLINE"]), ("FUTURE NOW", ["CYBER", "DREAM", "ENERGY", "LOADED"]), ("LEVEL UP", ["PLAYER", "ONE", "POWER", "MAX"]), ("NEON HEART", ["LOVE", "SIGNAL", "WIDE", "AWAKE"]),
        ("TURBO MIND", ["FOCUS", "BOOST", "FLOW", "ACTIVE"])]
CHROME = [("Blue", ["#EAFBFF", "#6FE3FF", "#1E9BFF", "#0A3AC8", "#071A6A", "#2A7CFF", "#9AF0FF"], "#FF7A1E", "#2A3BFF", "#07041C"), ("Gold", ["#FFFBE0", "#FFE27A", "#F5A81E", "#A8560A", "#4A1E05", "#D88A1E", "#FFE9A8"], "#FF3E8A", "#A01E5A", "#17040F"),
          ("Pink", ["#FFF0FA", "#FFA8DC", "#FF3EA8", "#A80A7A", "#3E064A", "#E03EB4", "#FFC8F0"], "#2AF0E0", "#7A2AFF", "#0D0420"), ("Green", ["#F4FFE8", "#B4FF7A", "#3EE04A", "#0A8A3A", "#04381E", "#2AC85A", "#D0FFB0"], "#FFE01E", "#0A8A6A", "#02120E")]


def chrome_echo(rng, W, H, pal=None):
    word, subs = rng.choice(ECHO)
    cname, chrome, glow, grid, dark = rng.choice(CHROME)
    doc = Doc(W, H, dark)
    for l in ("Back", "Words"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    cx, cy = W / 2, H * 0.5
    far = math.hypot(W, H) * 0.62
    for q in range(26, 0, -1):                                        # a warm glow at the end of the tunnel
        t = q / 26
        _put(doc, "Back", _clip(_polys([_ell(cx, cy, W * 0.62 * t, H * 0.62 * t, n=100)]), page, AND), mix(glow, dark, min(1, t ** 0.7 * 1.02)))
    col = mix(grid, dark, 0.15)
    lw = m * 0.0022
    for wall in range(4):                                             # four walls of grid running to the middle
        for z in range(-7, 8):
            u = z / 7
            p, q = {0: ((cx + u * W * 0.5, H), (cx + u * W * 0.07, cy + H * 0.07)), 1: ((cx + u * W * 0.5, 0), (cx + u * W * 0.07, cy - H * 0.07)), 2: ((0, cy + u * H * 0.5), (cx - W * 0.07, cy + u * H * 0.07)), 3: ((W, cy + u * H * 0.5), (cx + W * 0.07, cy + u * H * 0.07))}[wall]
            doc.add("Back", Shape(polygon([p, q], closed=False), stroke=col, width=lw))
    for z in range(13):
        s = 0.07 * (0.5 / 0.07) ** (z / 12)
        doc.add("Back", Shape(polygon(_rect(cx - W * s, cy - H * s, cx + W * s, cy + H * s)), stroke=mix(col, "#FFFFFF", 0.12 * (z % 3 == 0)), width=lw * (0.5 + z / 8)))
    for z in range(rng.choice([16, 22])):                                # bits of light flying past along the walls
        a = rng.uniform(0, 6.28)
        r0 = rng.uniform(0.25, 0.8)
        x, y = cx + W * 0.62 * r0 * math.cos(a), cy + H * 0.62 * r0 * math.sin(a)
        _put(doc, "Back", _clip(_polys([[(x, y), (x + (x - cx) * 0.22, y + (y - cy) * 0.22), (x + (x - cx) * 0.22, y + (y - cy) * 0.22 + m * 0.012 * r0), (x, y + m * 0.007 * r0)]]), page, AND), rng.choice([glow, mix(glow, "#FFFFFF", 0.4), grid]))
    n = rng.choice([4, 5, 5]) if W >= H * 0.9 else rng.choice([6, 7])
    ww = W * 0.86
    natural = _measure(word, "montserrat_bold", 70)
    rowh = H * 0.9 / n
    h = min(rowh * 0.56, ww / natural * 1000 * 0.95)
    sub_h = min(h * 0.4, (rowh - h) * 0.72)
    y0 = (H - (n * h + (n - 1) * (rowh - h))) / 2
    sl = 0.2
    stops = [0, 0.18, 0.4, 0.5, 0.52, 0.78, 1.0]
    for r in range(n):
        y = y0 + r * rowh
        x0 = (W - ww) / 2 + sl * h / 2
        S, _ = _word(word, "montserrat_bold", x0, y, x0 + ww, y + h, 70)
        S = _bend(_ink(S), lambda px, py: (px - sl * (py - y - h) - sl * h / 2 * 1.0, py))
        e = h * 0.07
        shade = r / max(1, n - 1)
        _put(doc, "Words", _off(_sweep(S, e * 0.8, e * 1.2), h * 0.05), mix(dark, "#000000", 0.4))
        _put(doc, "Words", _sweep(S, e * 0.8, e * 1.2), mix(chrome[3], dark, 0.25))
        _put(doc, "Words", _off(S, h * 0.022), chrome[0])
        cs = [mix(c, chrome[3], 0.5 * shade) for c in chrome]
        bands = 34
        g = []
        for q in range(bands):
            t = q / (bands - 1)
            i = max(0, min(5, sum(t >= s for s in stops[1:])))
            f = (t - stops[i]) / (stops[i + 1] - stops[i])
            g.append(mix(cs[i], cs[i + 1], max(0, min(1, f))))
        _grad(doc, "Words", S, (0, y), (0, y + h), g)
        inn = _off(S, -h * 0.028)
        if inn:
            hi = _clip(_clip(S, inn, SUB), _bend(S, lambda px, py: (px + h * 0.02, py + h * 0.03)), SUB)
            _put(doc, "Words", hi, "#FFFFFF")
        if r < n - 1:                                                 # a small glowing word in the gap
            t = subs[r % len(subs)]
            sw = _measure(t, "montserrat_bold", 90) * sub_h / 1000 * 1.35
            yy = y + h + (rowh - h - sub_h) / 2 + e * 0.6
            Q = _ink(_word(t, "montserrat_bold", cx - sw / 2, yy, cx + sw / 2, yy + sub_h, 90)[0])
            for z in range(5, 0, -1):
                _put(doc, "Words", _off(Q, sub_h * 0.05 * z, pc.JT_ROUND), mix(glow, dark, 0.35 + 0.1 * z))
            _put(doc, "Words", Q, mix(glow, "#FFFFFF", 0.35))
    seal(doc, W, H)
    title = f"{word.title()} Chrome Lettering Repeated over a Neon Grid Tunnel, {cname} Metallic Y2K Cyber Typography, Retro Futuristic Techno Background"
    return doc, _out("chrome_echo", "Chrome Echo Lettering", title, [f"{word.title()} Chrome Type", "Y2K Metallic Lettering", "Cyber Tunnel Typography"],
                     "The same two words stacked in shiny chrome, with small glowing words between them and a grid tunnel behind.",
                     ["chrome", "y2k", "typography", "cyber", "neon", "grid", "metallic", "retro futurism", "techno"], [chrome[1], chrome[2], chrome[3], glow], dark)


# ---------------------------------------------------------------- two inks and a globe
DUO = [("#EFFF0A", "#F5140A"), ("#FF5AC8", "#1B1464"), ("#F4F0E6", "#111114"), ("#14E07A", "#0A1E3C"), ("#FF6A1E", "#0B0B14"), ("#101018", "#E8FF3A"), ("#1E3CFF", "#F4F0FF"), ("#D8C8FF", "#D0122E")]
TWO = [("NIGHT RADIO", "ALL FREQUENCIES"), ("OTHER WORLDS", "NEARBY PLACES"), ("SLOW ORBIT", "SOFT LANDING"), ("OPEN SIGNAL", "LONG DISTANCE"), ("GLOBAL TASTE", "LOCAL NOISE"), ("LATE FLIGHT", "WINDOW SEAT"), ("NEW HORIZON", "SAME OLD SKY")]


def globe_echo(rng, W, H, pal=None):
    paper, ink = rng.choice(DUO)
    a, b = rng.choice(TWO)
    doc = Doc(W, H, paper)
    for l in ("Words", "Globe"):
        doc.layer(l)
    m = min(W, H)
    page = _page(W, H)
    mg = m * 0.055
    one = W < H * 0.95
    colw = (W - 2 * mg) if one else (W - 2 * mg - m * 0.05) / 2
    la, lb = _measure(a, "montserrat_bold", 45), _measure(b, "montserrat_bold", 45)
    h = colw / max(la, lb) * 1000
    lead = h * rng.uniform(1.3, 1.45)
    n = max(3, int((H - 2 * mg + lead - h) / lead))
    lead = (H - 2 * mg - h) / (n - 1)
    side = rng.random() < 0.5
    for r in range(n):                                               # solid, hollow, solid ... the two columns out of step
        y = mg + r * lead
        for c in range(1 if one else 2):
            t = (a, b)[(r if one else c) % 2]
            x = mg + c * (colw + m * 0.05)
            S = _ink(_word(t, "montserrat_bold", x, y, x + colw, y + h, 45)[0])
            if (r + c) % 2 == 0:
                _put(doc, "Words", S, ink)
            else:
                doc.add("Words", Shape(evenodd=True, path=_to_path(_off(S, -h * 0.012)), stroke=ink, width=h * 0.045, join="miter"))
    # the globe: circles of latitude and longitude on a tilted ball
    R = m * rng.uniform(0.3, 0.38)
    gx, gy = (W - R * 1.12 if side else R * 1.12) if W > H * 1.1 else W * rng.uniform(0.42, 0.62), H - R * 1.1 if rng.random() < 0.7 else R * 1.15

    def globe(gx, gy, R, lw, nl, nm, tx, tz):
        _put(doc, "Globe", _clip(_polys([_ell(gx, gy, R * 1.0, R * 1.0, n=160)]), page, AND), paper)
        ct, st, cz, sz = math.cos(tx), math.sin(tx), math.cos(tz), math.sin(tz)

        def pt(la, lo):
            x, y, z = math.cos(la) * math.cos(lo), math.sin(la), math.cos(la) * math.sin(lo)
            y, z = y * ct - z * st, y * st + z * ct
            x, y = x * cz - y * sz, x * sz + y * cz
            return gx + R * x, gy - R * y, z

        def run(P):
            cur = []
            for x, y, z in P:
                if z > -0.01:
                    cur.append((x, y))
                else:
                    if len(cur) > 1:
                        doc.add("Globe", Shape(polygon(cur, closed=False), stroke=ink, width=lw))
                    cur = []
            if len(cur) > 1:
                doc.add("Globe", Shape(polygon(cur, closed=False), stroke=ink, width=lw))
        cap = 0.42 * math.pi
        for q in range(nl):
            la = -math.pi / 2 + (cap + math.pi / 2) * (q + 1) / nl
            run([pt(la, z / 140 * 2 * math.pi) for z in range(141)])
        for q in range(nm):
            run([pt(-math.pi / 2 + (cap + math.pi / 2) * z / 80, q / nm * 2 * math.pi) for z in range(81)])
        doc.add("Globe", Shape(polygon(_ell(gx, gy, R, R, n=170)[:-1]), stroke=ink, width=lw * 1.9))
    tx, tz = rng.uniform(0.5, 0.95), rng.uniform(-0.5, 0.5)
    globe(gx, gy, R, m * 0.0042, 9, 22, tx, tz)
    if rng.random() < 0.6 and not one:
        r2 = R * 0.3
        x2 = W - mg - r2 if gx < W / 2 else mg + r2
        y2 = mg + r2 if gy > H / 2 else H - mg - r2
        globe(x2, y2, r2, m * 0.0022, 8, 18, tx, tz + 0.8)
    if rng.random() < 0.55:                                           # a few words blanked out with a printed screen
        for _ in range(rng.choice([2, 3])):
            r, c = rng.randrange(n), rng.randrange(1 if one else 2)
            x = mg + c * (colw + m * 0.05) + colw * rng.choice([0, 0.4])
            w = colw * rng.uniform(0.4, 0.6)
            y = mg + r * lead - h * 0.1
            if math.hypot(x + w / 2 - gx, y - gy) < R + w / 2:
                continue
            _put(doc, "Globe", _polys([_rect(x, y, x + w, y + h * 1.2)]), ink)
            st = h * 0.13
            _put(doc, "Globe", _clip(_polys([_ell(x + (i + 0.5 * (j % 2)) * st, y + j * st * 0.87, st * 0.32, st * 0.32, n=16) for i in range(int(w / st) + 2) for j in range(int(h * 1.2 / st / 0.87) + 2)]), _polys([_rect(x, y, x + w, y + h * 1.2)]), AND), paper)
    seal(doc, W, H)
    title = f"{a.title()} Repeated Type with Wireframe Globe, Two Color Risograph Style Poster, Bold Solid and Outline Lettering, Cassette Cover Background"
    return doc, _out("globe_echo", "Echo Type and Wire Globe", title, ["Wireframe Globe Poster", "Repeated Outline Type", "Two Color Riso Lettering"],
                     "Two inks only: words repeated solid and hollow down the page, and a big wire globe rolled on top.",
                     ["globe", "wireframe", "typography", "two color", "risograph", "poster", "repeat", "world", "cassette"], [paper, ink], paper)


# ---------------------------------------------------------------- arrows and words
ROUTE = [["LUCK", "HEART", "CURIOSITY", "PURPOSE", "CLARITY"], ["START", "TRY", "FAIL", "LEARN", "REPEAT"], ["IDEA", "SKETCH", "BUILD", "SHARE", "GROW"], ["LISTEN", "THINK", "SPEAK", "MOVE", "REST"], ["SIGNAL", "NOISE", "PATTERN", "MEANING"], ["DREAM", "PLAN", "ACT", "BECOME"]]
WIRE = [("#0A0A0C", "#F4F4F2", "#FF1EC8"), ("#0A0A0C", "#F4F4F2", "#FF3B1E"), ("#F3F1EA", "#111114", "#FF3B1E"), ("#0B1E5A", "#F4F6FF", "#FFE01E"), ("#C8141E", "#FFF4EA", "#111114"), ("#D8FF3A", "#111114", "#6A3AFF")]


SOFT = 26                                                              # steps from light to dark in a bar of an arrow


def arrow_map(rng, W, H, pal=None):
    bg, ink, pop = rng.choice(WIRE)
    words = rng.choice(ROUTE)
    doc = Doc(W, H, bg)
    for l in ("Wires", "Words", "Mix"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    mg = m * 0.06
    # rows of type; the room that is left over is filled by an arrow to the next word
    rows, line = [], []
    h = (H - 2 * mg) / (len(words) if W < H * 1.25 else max(3, len(words) - 1)) * 0.62
    avail = W - 2 * mg
    wd = lambda t: _measure(t, "montserrat_bold", 40) * h / 1000
    while max(wd(t) for t in words) > avail * 0.72:
        h *= 0.95
    for t in words:
        if line and sum(wd(q) for q in line) + wd(t) + h * 1.5 * len(line) <= avail and len(line) < 2:
            line.append(t)
        else:
            if line:
                rows.append(line)
            line = [t]
    rows.append(line)
    gap = (H - 2 * mg - h * len(rows)) / max(1, len(rows) - 1) if len(rows) > 1 else 0
    label = rng.random() < 0.35                                        # words cut out of solid bars
    T, arrows, discs = [], [], []
    pos = {}
    for r, ln in enumerate(rows):
        y = mg + r * (h + gap)
        if len(ln) == 2:
            pos[ln[0]] = (mg, y)
            pos[ln[1]] = (W - mg - wd(ln[1]), y)
            arrows.append([(mg + wd(ln[0]) + h * 0.3, y + h / 2), (W - mg - wd(ln[1]) - h * 0.3, y + h / 2)])
        else:
            left = r % 2 == 0
            w = wd(ln[0])
            pos[ln[0]] = (mg if left else W - mg - w, y)
            x = mg + w + h * 0.35 if left else W - mg - w - h * 0.35
            e = W - mg - h * 0.28 if left else mg + h * 0.28
            nxt = rows[r + 1] if r + 1 < len(rows) else None
            if abs(e - x) > h * 1.1:
                if nxt and gap > h * 0.25:                               # turn the corner down to the next line
                    arrows.append([(x, y + h / 2), (e, y + h / 2), (e, y + h + gap * 0.82)])
                else:
                    arrows.append([(e, y + h / 2), (x, y + h / 2)])
    for t, (x, y) in pos.items():
        S = _ink(_word(t, "montserrat_bold", x, y, x + wd(t), y + h, 40)[0])
        if label:
            B = _polys([_rect(x - h * 0.16, y - h * 0.16, x + wd(t) + h * 0.16, y + h * 1.16)])
            S = _clip(B, S, SUB)
        T += S
    for _ in range(80):                                                # discs of all sizes, wired to each other
        if len(discs) >= rng.choice([6, 7, 8]):
            break
        r = m * rng.choice([0.03, 0.045, 0.07, 0.1, 0.14])
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if all(math.hypot(x - a, y - b) > r + c + m * 0.08 for a, b, c in discs):
            discs.append((x, y, r))
    wires, rays = [], []
    for i in range(len(discs)):
        wires += [(i, discs.index(o)) for o in rng.sample(discs, min(3, len(discs))) if o != discs[i]]
        rays.append(rng.uniform(0, 6.3))
    if anim.t() is not None:                                           # every disc wanders on its own round and never as far as the next one; the wires hold on
        own = random.Random(round(sum(q[0] * 3 + q[1] for q in discs)))
        t, moved = math.tau * anim.t(), []
        for i, (x, y, r) in enumerate(discs):
            room = min([math.hypot(x - a, y - b) - r - c for k, (a, b, c) in enumerate(discs) if k != i] + [m]) * 0.48
            far = min(m * 0.13, room)
            k, z, o, s = anim.per_loop(own.uniform(8, 11)), own.uniform(0, 6.3), own.uniform(0, 3.2), own.choice([-1, 1])
            go = lambda q: (math.cos(k * q * s + z) * 0.86, math.sin(k * q * s + z + o * 0.4) * 0.5)
            u, w_ = go(t)
            moved.append((x + far * (u * math.cos(o) - w_ * math.sin(o)), y + far * (u * math.sin(o) + w_ * math.cos(o)), r))
            rays[i] += 0.16 * math.sin(k * t * s + z)
        discs = moved
    wires = [[discs[a][:2], discs[b][:2]] for a, b in wires] + [[(x, y), (x + 2 * W * math.cos(q), y + 2 * W * math.sin(q))] for (x, y, _r), q in zip(discs, rays)]
    lw = m * 0.0018
    line = lambda p, q, w: [(p[0] - (q[1] - p[1]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w, p[1] + (q[0] - p[0]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w), (q[0] - (q[1] - p[1]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w, q[1] + (q[0] - p[0]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w),
                               (q[0] + (q[1] - p[1]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w, q[1] - (q[0] - p[0]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w), (p[0] + (q[1] - p[1]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w, p[1] - (q[0] - p[0]) / (math.hypot(q[0] - p[0], q[1] - p[1]) or 1) * w)]
    WR = _clip(_union(_polys([line(p, q, lw) for p, q in wires])), page, AND)
    D = _clip(_union(_polys([_ell(x, y, r, r, n=110) for x, y, r in discs])), page, AND)
    G = _clip(WR, D, pc.CT_UNION)
    A = []
    w = h * 0.23
    for P in arrows:                                                  # the arrows, their bars fading in and out along the way
        body = [_polys([_rect(min(p[0], q[0]) - w * (p[0] == q[0]), min(p[1], q[1]) - w * (p[1] == q[1]), max(p[0], q[0]) + w * (p[0] == q[0]), max(p[1], q[1]) + w * (p[1] == q[1]))]) for p, q in zip(P, P[1:])]
        (x0, y0), (x1, y1) = P[-2], P[-1]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        hd = min(h * 0.42, d * 0.7)
        cutx, cuty = x1 - ux * hd, y1 - uy * hd
        head = [(x1, y1), (cutx - uy * w * 2, cuty + ux * w * 2), (cutx + uy * w * 2, cuty - ux * w * 2)]
        B = []
        for i, b in enumerate(body):
            if i < len(body) - 1:                                       # fill the elbow
                ex, ey = P[i + 1]
                b = b + _polys([_rect(ex - w, ey - w, ex + w, ey + w)])
            else:
                b = _clip(b, _polys([[(x1 + uy * 9 * w, y1 - ux * 9 * w), (x1 - uy * 9 * w, y1 + ux * 9 * w), (cutx - uy * 9 * w, cuty + ux * 9 * w), (cutx + uy * 9 * w, cuty - ux * 9 * w)]]), SUB)
            B += b
        S = _clip(_union(B), _polys([head]), pc.CT_UNION)
        A.append((S, P, hd))
    _put(doc, "Wires", G, ink)
    _put(doc, "Words", T, ink if not label else pop)
    _put(doc, "Mix", _clip(T, G, AND), pop if not label else mix(ink, pop, 0.45))
    for S, P, hd in A:
        _put(doc, "Mix", _off(S, h * 0.045), ink)
        _put(doc, "Mix", _off(S, h * 0.018), bg)
        _put(doc, "Mix", S, ink)
        legs = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(P, P[1:])]
        n = max(1, round(sum(legs) / (h * 0.95)))
        each = sum(legs) / n                                             # from one soft bar to the next, all the way along the arrow
        run = 0.0 if anim.t() is None else anim.t() * anim.per_loop(1.3)
        far = w * 1.05
        tracks, t0 = [], 0.0                                             # (where it starts, where it ends, how a stretch of it looks): legs and the bends between them
        for i, (p, q) in enumerate(zip(P, P[1:])):
            L = legs[i]
            ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            a0, a1 = (w if i else -far), (L - w if i < len(legs) - 1 else L + far)
            tracks.append((t0 + a0, t0 + a1, lambda c, d, p=p, ux=ux, uy=uy, t0=t0, far=far if i < len(legs) - 1 else w * 2.1: [(p[0] + ux * (f - t0) - uy * g, p[1] + uy * (f - t0) + ux * g) for f, g in ((c, -far), (d, -far), (d, far), (c, far))]))
            t0 += L
            if i < len(legs) - 1:                                        # round the bend the bars turn like the hands of a clock
                o = P[i + 2]
                l2 = legs[i + 1]
                vx, vy = (o[0] - q[0]) / l2, (o[1] - q[1]) / l2
                kx, ky = q[0] - ux * w + vx * w, q[1] - uy * w + vy * w  # the inner corner
                tracks.append((t0 - w, t0 + w, lambda c, d, kx=kx, ky=ky, ux=ux, uy=uy, vx=vx, vy=vy, t0=t0: [(kx, ky)] + [(kx + 3.2 * w * (-vx * math.cos(g) + ux * math.sin(g)), ky + 3.2 * w * (-vy * math.cos(g) + uy * math.sin(g))) for g in ((c + (d - c) * y / 6 - t0 + w) / (2 * w) * math.pi / 2 for y in range(7))]))
        for z in range(-2, n + 3):
            c = sum(legs) - hd * 0.5 + (z - n + run % 1.0) * each        # (at rest one bar fills the head)
            for s in range(SOFT):                                        # one soft dark bar, built from thinner and thinner bands
                f = (1 - s / SOFT) * each * 0.38
                G_ = []
                for lo, hi, shape in tracks:
                    e0, e1 = max(lo, c - f), min(hi, c + f)
                    if e1 > e0:
                        G_ += _polys([shape(e0, e1)])
                if G_:
                    G_ = _clip(_union([r if pc.Orientation(r) else r[::-1] for r in G_]), S, AND)
                    if G_:
                        _put(doc, "Mix", G_, mix(ink, bg, (s + 1) / SOFT))
    seal(doc, W, H)
    seq = ", ".join(w.title() for w in words[:3])
    title = f"{seq} Word Diagram with Striped Arrows and Connected Circles, Bold Modern Typography Diagram, Network Style Motivational Background"
    return doc, _out("arrow_map", "Word and Arrow Diagram", title, ["Typography Arrow Diagram", "Connected Words Poster", "Bold Network Lettering"],
                     "Big plain words with fat striped arrows leading from one to the next, wires and discs crossing behind.",
                     ["typography", "arrows", "network", "connection", "diagram", "process", "poster", "motivation", "modern"], [bg, ink, pop], bg)


# ---------------------------------------------------------------- swelling letters
WARP = [("#222222", ["#00984A", "#F36F21", "#FFC20E", "#F58CB9", "#0089CF", "#E4E4E4", "#EF3B2C"]), ("#F6EFE2", ["#1D3557", "#E63946", "#2A9D8F", "#F4A261", "#6A4C93"]), ("#1A1040", ["#FF5DA2", "#FFD23F", "#4CC9F0", "#7CF29A", "#FF8A3D", "#FFFFFF"]), ("#FF5A36", ["#FFF1DC", "#1B1464", "#FFC93C", "#FF9FBE"]),
        ("#0F3D3E", ["#F9E784", "#F48C6C", "#A8E6CF", "#FFFFFF", "#F25F5C"])]
FLOW = ["EVERYTHING MELTS", "WARM WAVES AHEAD", "SOFT FOCUS NIGHTS", "BEND THE RULES", "STRETCH YOUR MIND", "LIQUID SUNSHINE", "KEEP IT MOVING", "SLOW MOTION CITY", "ELASTIC HEARTS", "GOOD THINGS GROW"]


def warp_letters(rng, W, H, pal=None):
    bg, cols = rng.choice(WARP)
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    text = rng.choice(FLOW)
    chars = [c for c in text if c != " "]
    m = min(W, H)
    mg = m * 0.05
    turn = rng.random() < 0.45                                          # columns read sideways, or plain rows
    key = rng.choice(["fredoka", "montserrat_bold", "fredoka", "bebas"])
    asp = (W - 2 * mg) / (H - 2 * mg)
    best = min(((abs(math.log((c / r) / (asp * (1.15 if not turn else 0.85)))) + 0.35 * ((r * c) % len(chars) != 0 and r * c < len(chars) * 2), r, c) for r in range(2, 8) for c in range(2, 10) if len(chars) * 0.8 <= r * c <= 44))
    _, nr, nc = best
    kx, ky = rng.uniform(0.6, 1.3), rng.uniform(1.0, 1.9)
    cx0, cy0 = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)
    sg = lambda u, k: math.tanh(k * u) / math.tanh(k) if k > 1e-3 else u

    def lens(x, y):
        """Each column swells in its own middle, the middle columns most; the edges of the block stay straight."""
        u, v = (x - W / 2) / (W / 2 - mg), (y - H / 2) / (H / 2 - mg)
        fu, fv = max(0, 1 - (u - cx0) ** 2 / (1 + abs(cx0)) ** 2), max(0, 1 - (v - cy0) ** 2 / (1 + abs(cy0)) ** 2)
        a, b = kx * fv + 0.02, ky * fu + 0.02
        base = lambda t, k, c: (sg(t - c, k) - sg(-1 - c, k)) / (sg(1 - c, k) - sg(-1 - c, k)) * 2 - 1
        return W / 2 + base(u, a, cx0) * (W / 2 - mg), H / 2 + base(v, b, cy0) * (H / 2 - mg)
    cw, ch = (W - 2 * mg) / nc, (H - 2 * mg) / nr
    g = min(cw, ch) * 0.07
    prev = {}
    for i in range(nr * nc):
        r, c = divmod(i, nc) if not turn else divmod(i, nr)[::-1]
        t = chars[i % len(chars)]
        x, y = mg + c * cw, mg + r * ch
        S, _ = _word(t, key, 0, 0, 1000, 1000) if t != "I" else _word(t, key, 300, 0, 700, 1000)
        S = _ink(S)
        if turn:
            f = lambda px, py: (x + g / 2 + (cw - g) * (1 - py / 1000) if c % 2 else x + g / 2 + (cw - g) * py / 1000, y + g / 2 + (ch - g) * px / 1000 if c % 2 else y + g / 2 + (ch - g) * (1 - px / 1000))
        else:
            f = lambda px, py: (x + g / 2 + (cw - g) * px / 1000, y + g / 2 + (ch - g) * py / 1000)
        S = _bend(_dense(S, 14), lambda px, py: lens(*f(px, py)))
        col = _pick(rng, cols, prev.get((r - 1, c)), prev.get((r, c - 1)), prev.get((r + 1, c)))
        prev[r, c] = col
        doc.add("Letters", Shape(evenodd=True, path=_to_path(S), fill=col))
    title = f"{text.title()} Warped Lettering, Fat Liquid Letters Swelling in the Middle, Colorful Experimental Typography Poster Background"
    return doc, _out("warp_letters", "Swelling Letter Block", title, ["Warped Typography Poster", "Liquid Letter Pattern", "Experimental Type Art"],
                     "A solid block of fat letters bulging like a lens, every letter its own colour.",
                     ["typography", "warped", "letters", "liquid", "experimental", "poster", "groovy", "alphabet", "colorful"], cols[:5], bg)


# ---------------------------------------------------------------- slanted shout
SHOUT = [("LATER?", "NOW!"), ("MAYBE?", "YES!"), ("LOST?", "FOUND!"), ("TIRED?", "DANCE!"), ("QUIET?", "LOUD!"), ("STUCK?", "MOVE!"), ("RULES?", "PLAY!"), ("ENOUGH?", "MORE!"), ("BORED?", "BUILD!"), ("CLOUDY?", "SHINE!"), ("OVER?", "AGAIN!")]
SCREEN = [("#FF0A86", "#0A5CE8", "#E8FF3A"), ("#FFE01E", "#E8143C", "#1EC8F0"), ("#12D8A0", "#3A1ACB", "#FF8AD0"), ("#FF5A1E", "#101014", "#FFF0C8"), ("#C8B4FF", "#0A7A4A", "#FF4A3A"), ("#0E1030", "#FF3E6A", "#3AF0D8"), ("#F6F0E4", "#1A3AE0", "#FF6A2A"), ("#00B2FF", "#FFF200", "#E0125A")]


def slant_type(rng, W, H, pal=None):
    bg, ink, edge = rng.choice(SCREEN)
    a, b = rng.choice(SHOUT)
    doc = Doc(W, H, bg)
    doc.layer("Type")
    page = _page(W, H)
    m = min(W, H)
    sl = rng.uniform(0.28, 0.42) * rng.choice([1, 1, 1, -1])
    if W < H * 1.9:
        cells = [(a, 0, 0, W, H / 2), (b, 0, H / 2, W, H / 2)]
    else:                                                             # a very wide page: side by side
        cells = [(a, 0, 0, W / 2, H), (b, W / 2, 0, W / 2, H)]
    d = m * rng.uniform(0.009, 0.014)
    for i, (t, x, y, w, h) in enumerate(cells):
        key = "bebas" if w / _measure(t, "bebas", 25) > h / 1000 * 0.35 and w / _measure(t, "oswald", 25) < h / 1000 * 1.1 else "montserrat_bold"
        S = _ink(_word(t, key, x + w * 0.02 - abs(sl) * h * 0.16, y, x + w * 0.98 + abs(sl) * h * 0.16, y + h, 25)[0])
        S = _bend(S, lambda px, py: (px - sl * (py - y - h / 2), py))
        cell = _polys([_rect(x, y, x + w, y + h)])
        S = _clip(S, cell, AND)
        off = [[(int(px + d * SC * (1 if sl > 0 else -1)), int(py + d * 0.75 * SC)) for px, py in r] for r in S]
        _put(doc, "Type", _clip(_clip(off, S, SUB), page, AND), edge)
        g = [mix(ink, "#FFFFFF" if luminance(ink) < 0.5 else "#000000", 0.13 * abs(1 - 2 * q / 15)) for q in range(16)]
        _grad(doc, "Type", S, (x, y), (x + w, y + h), g)
    seal(doc, W, H)
    title = f"{a.title()} {b.title()} Giant Slanted Lettering Poster, Three Color Screen Print Style, Bold Question and Answer Typography Background"
    return doc, _out("slant_type", "Giant Slanted Lettering", title, ["Bold Slanted Typography", "Screen Print Type Poster", "Question and Answer Lettering"],
                     "Two words, one asking and one answering, stretched and slanted until they fill the whole page.",
                     ["typography", "slanted", "poster", "screen print", "bold", "lettering", "statement", "motivation", "neon"], [bg, ink, edge], bg)


STYLES = {"slant_type": "Giant slanted lettering", "cartoon_word": "Rainbow cartoon lettering", "chrome_echo": "Chrome echo lettering", "globe_echo": "Echo type and wire globe", "arrow_map": "Word and arrow diagram", "warp_letters": "Swelling letter block"}
GENERATORS = {k: globals()[k] for k in STYLES}
