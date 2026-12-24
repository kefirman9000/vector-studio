"""Flags where people put them (own designs):
  flag_fireworks - waving in front of fireworks
  flag_porch     - on the front porch of a wooden house
  flag_street    - along the main street of a small town
  flag_fans      - a crowd of fans with flags in a stadium
  flag_fan_set   - ball, scarf, pennant, jersey and the like in the colours of a flag"""
import math

from . import clipshape, flagcam, flags
from .core import Doc, Shape, circle, ellipse, luminance, mix, polygon, rect, rounded_rect, smooth_closed
from .flagcam import U
from .flags import _colours, _info, _name, _pick_fx, _wave_shapes, chosen, flag_shapes, ratio
from .flagart import HOLY, _kind, _main, _tags, _star

TAU = math.tau


def _own(rng, us=0.6):
    """Mostly the United States, unless a flag was picked."""
    return "US" if not chosen() and rng.random() < us else _pick_fx(rng)


def staffed(code, th, side=1, L=1.36, phase=0.0, waves=1.2, t=0.016, wood=("#5E3C1C", "#A8743A", "#E0B273", "#8A5A2A"), size=0.2, y0=0.05, tip=True):
    """A flag 1 wide on a staff that leans th to the side, its foot at (0, 0). -> [(path, fill, evenodd)]"""
    r = ratio(code)
    h = r

    def place(x, y):
        y -= L
        return side * (x * math.cos(th) - y * math.sin(th)), x * math.sin(th) + y * math.cos(th)
    F = clipshape.clip(flag_shapes(code, 0, 0, 1000), rect(0, 0, 1000, h * 1000))
    out = [(s.path.map(lambda x, y: place(t + x / 1000, y0 + y / 1000)), s.fill, s.evenodd) for s in _wave_shapes(F, 0, 0, 1000, h * 1000, 0.06, waves, phase, True, size=size)]
    for i in range(5):
        q = i / 4 * 3
        j = min(2, int(q))
        out.append((polygon([place(-t + 2 * t * i / 5 - (0.002 if i else 0), 0), place(t, 0), place(t, L), place(-t + 2 * t * i / 5 - (0.002 if i else 0), L)]), mix(wood[j], wood[j + 1], q - j), False))
    if tip:
        for i in range(5):
            x, y = place(-t * 0.3 * i / 5, -t * 0.8 - t * 0.3 * i / 5)
            out.append((circle(x, y, t * 2.0 * (1 - i / 5.5)), mix("#8A5A0E", "#FFE9A0", i / 4), False))
    return out


def _set(doc, layer, parts, x, y, k, tone=None):
    for p, c, eo in parts:
        doc.add(layer, Shape(p.map(lambda a, b: (a * k + x, b * k + y)), fill=tone(c) if tone else c, evenodd=eo))


# ---------------------------------------------------------------- fireworks
def _burst(doc, rng, x, y, r, col, kind):
    """One firework: thin tapering trails of sparks round a bright heart."""
    v = rng.uniform
    n = {"peony": 46, "willow": 34, "ring": 30, "palm": 13}[kind]
    white = mix(col, "#FFFFFF", 0.75)
    for ring in ((1.0, 0.62, 0.34) if kind == "peony" else (1.0, 0.55) if kind == "willow" else (1.0,)):
        a0 = v(0, TAU)
        for i in range(round(n * (0.5 + 0.5 * ring))):
            a = a0 + TAU * i / round(n * (0.5 + 0.5 * ring)) + v(-0.05, 0.05)
            R = r * ring * v(0.9, 1.04)
            sag = {"willow": 0.42, "palm": 0.3}.get(kind, 0.1) * r * ring
            s0 = 0.72 if kind == "ring" else 0.16 if kind != "palm" else 0.05
            w = r * (0.03 if kind == "palm" else 0.0125)
            P = [(x + R * t * math.cos(a), y + R * t * math.sin(a) + sag * t * t) for t in (s0 + (1 - s0) * j / 12 for j in range(13))]
            up, dn = [], []
            for j, (px, py) in enumerate(P):                                  # thin at the start, thickest near the end
                q = P[min(12, j + 1)], P[max(0, j - 1)]
                d = math.hypot(q[0][0] - q[1][0], q[0][1] - q[1][1]) or 1
                nx, ny = -(q[0][1] - q[1][1]) / d, (q[0][0] - q[1][0]) / d
                g = w * (0.15 + 0.85 * (j / 12) ** 1.4)
                up.append((px + nx * g, py + ny * g))
                dn.append((px - nx * g, py - ny * g))
            doc.add("Fireworks", Shape(polygon(up + dn[::-1]), fill=mix(col, "#140A2C", 0.12 + 0.5 * (1 - ring))))
            ex, ey = P[-1]
            doc.add("Fireworks", Shape(circle(ex, ey, w * (2.0 if kind != "palm" else 1.5)), fill=col))
            doc.add("Fireworks", Shape(circle(ex, ey, w * (1.0 if kind != "palm" else 0.7)), fill=white))
    if kind in ("peony", "willow"):
        for _ in range(40):                                                   # crackle round it
            a, q = v(0, TAU), r * v(0.3, 1.15)
            doc.add("Fireworks", Shape(circle(x + q * math.cos(a), y + q * math.sin(a), r * v(0.004, 0.011)), fill=mix(col, "#FFFFFF", v(0.2, 0.9))))


def flag_fireworks(rng, W, H, pal=None, code=None):
    code = code or _own(rng)
    v, m = rng.uniform, min(W, H)
    n, cols = _name(code), _colours(code)
    lively = [c for c in _main(flag_shapes(code, 0, 0, U), 4) if luminance(c) > 0.08] or ["#FFD27A"]
    sparks = [mix(c, "#FFFFFF", 0.25) for c in lively] + ["#FFD27A", "#FFF1C9"] + (["#7FB6FF", "#FF6B6B"] if code == "US" else [])

    def behind(doc):
        spots = []
        for _ in range(400):
            r = m * v(0.14, 0.36)
            x, y = v(0.04, 0.96) * W, v(0.08, 0.6) * H
            if all(math.hypot(x - a, y - b) > (r + q) * 0.8 for a, b, q in spots):
                spots.append((x, y, r))
            if len(spots) >= (7 if W > H else 6):
                break
        for i, (x, y, r) in enumerate(sorted(spots, key=lambda s: s[2])):
            _burst(doc, rng, x, y, r, sparks[i % len(sparks)], rng.choice(["peony", "peony", "willow", "willow", "ring", "palm"]))
            if y < H * 0.5 and rng.random() < 0.5:                            # the trail it climbed on
                doc.layer("Fireworks").insert(0, Shape(polygon([(x - m * 0.0012, y + r * 0.2), (x + m * 0.0012, y + r * 0.2), (x + m * 0.004, H), (x - m * 0.001, H)]), fill="#3A3150"))
    doc, _c, how = flagcam.sky(rng, W, H, [(flag_shapes(code, 0, 0, U), ratio(code))], "night", "low", behind)
    us = code == "US" or code.startswith("US-")
    end = "4th Of July Independence Day Celebration" if us else "National Day Celebration"
    title = rng.choice([f"{n} {_kind(code)} Waving With Colorful Fireworks In The Night Sky, {end}", f"Fireworks Behind {'American' if code == 'US' else n} {_kind(code)} At Night, {end} Background"])
    inf = _info("flag_fireworks", f"{n} flag and fireworks", ["fireworks", "waving flag"], _tags(code) + ["fireworks", "night", "celebration", "independence day", "party", "festive", "sparks", "holiday", "new year"] + (["4th of july", "fourth of july", "july 4"] if us else []),
                cols, title, [f"{n} Flag With Fireworks", f"{n} Flag Celebration"], f"The flag of {n} waving at night, fireworks behind it.", key="background", bg=doc.background)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- the front porch
TIMES = {"day": dict(sky=["#6FA8E0", "#A9CDEE", "#DCEBF5"], tint=None, much=0, glass="#A9C6DA", lit=False), "golden": dict(sky=["#8FA9CC", "#F0CFA0", "#F9D08A"], tint="#FFB45A", much=0.13, glass="#F3D9A8", lit=False),
         "dusk": dict(sky=["#24305F", "#6A5A94", "#DE9A8E"], tint="#2C2A5E", much=0.3, glass="#FFD98A", lit=True)}


def _grad(doc, layer, x, y, w, h, cols, n=60):
    for i in range(n):
        t = i / (n - 1) * (len(cols) - 1)
        j = min(len(cols) - 2, int(t))
        doc.add(layer, Shape(rect(x, y + h * i / n, w, h - h * i / n), fill=mix(cols[j], cols[j + 1], t - j)))


def _leaves(doc, layer, rng, x, y, rx, ry, cols, n, size):
    """A bush or a tree crown: many leaves, dark ones first, light ones where the sun is."""
    v = rng.uniform
    for i in range(n):
        t = i / n
        a, q = v(0, TAU), math.sqrt(v(0, 1)) * (1 - 0.25 * t)
        px, py = x + rx * q * math.cos(a) - rx * 0.16 * t, y + ry * q * math.sin(a) - ry * 0.2 * t
        s, b = size * v(0.7, 1.25), v(0, TAU)
        c, d = math.cos(b), math.sin(b)
        leaf = [(-1, 0), (-0.45, -0.42), (0.3, -0.42), (1, 0), (0.3, 0.42), (-0.45, 0.42)]
        j = min(len(cols) - 1, int(t * len(cols)))
        doc.add(layer, Shape(smooth_closed([(px + s * (p * c - q_ * d), py + s * (p * d + q_ * c)) for p, q_ in leaf]), fill=mix(cols[j], "#FFFFFF" if v(0, 1) < 0.5 else "#000000", v(0, 0.08))))


def _swag(doc, layer, code, x, y, w, tone):
    """A pleated half round of bunting in the flag's colours, hung by its straight side."""
    C = (_main(flag_shapes(code, 0, 0, U), 3) * 3)[:3]
    if code == "US" or code.startswith("US-"):
        C = ["#B22234", "#FFFFFF", "#3C3B6E"]
    n, r = 14, w / 2
    for band, c in enumerate(C):
        R = r * (1 - band * 0.3)
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n
            k = (0.0, 0.16)[i % 2]
            P = [(x + w / 2, y)] + [(x + w / 2 + R * math.cos(q) * 1.0, y + R * 0.92 * math.sin(q) * (1 + 0.025 * math.sin((q - a) / (b - a) * math.pi))) for q in (a + (b - a) * j / 5 for j in range(6))]
            doc.add(layer, Shape(polygon(P), fill=tone(mix(c, "#10142C", k))))


def flag_porch(rng, W, H, pal=None, code=None):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    code = code or _own(rng, 0.75)
    n = _name(code)
    when = ch(["day", "day", "golden", "golden", "dusk"])
    T = TIMES[when]
    tone = lambda c: mix(c, T["tint"], T["much"]) if T["tint"] else c
    doc = Doc(W, H, tone(T["sky"][0]))
    wall, door, trim = ch([("#F4F1E8", "#B3202C", "#FFFFFF"), ("#8FA6A0", "#7A2E22", "#F7F4EA"), ("#2F4660", "#D9A02C", "#F4F1E8"), ("#EAD9A6", "#22483C", "#FFFFFF"), ("#B9C6CF", "#1F3A5C", "#FFFFFF"), ("#7C2F2A", "#1D2A35", "#F6EFDF")])
    add = lambda L, p, c, **k: doc.add(L, Shape(p, fill=tone(c), **k))
    glow = lambda L, p, c: doc.add(L, Shape(p, fill=c if T["lit"] else tone(c)))      # lit from inside: the evening doesn't dim it
    floor, steps = H * 0.735, H * 0.93                                        # where the wall meets the floor, and the floor's front edge
    top = H * 0.17
    # ---- the wall: boards, each with a shadow under it
    add("Wall", rect(0, 0, W, H), wall)
    bh = m * 0.026
    y = top
    while y < floor:
        add("Wall", rect(0, y + bh * 0.86, W, bh * 0.14), mix(wall, "#1A2030", 0.22))
        add("Wall", rect(0, y, W, bh * 0.1), mix(wall, "#FFFFFF", 0.35))
        y += bh
    for i in range(14):                                                       # the roof keeps the light off the upper wall
        add("Wall", rect(0, top, W, (floor - top) * 0.2 * (1 - i / 14)), mix(wall, "#1A2030", 0.05 + 0.0 * i)) if i == 0 else None
    # ---- door
    dw, dh = min(W * 0.17, m * 0.27), (floor - top) * 0.84
    dx = W * (0.5 if W > H else 0.6) - dw / 2
    dy = floor - dh
    f = m * 0.02
    add("Door", rect(dx - f * 1.5, dy - f * 2.1, dw + 3 * f, dh + f * 2.1), trim)
    add("Door", rect(dx - f * 2.0, dy - f * 2.7, dw + 4 * f, f * 0.9), mix(trim, "#5A6478", 0.14))
    add("Door", rect(dx - f * 0.12, dy - f * 0.12, dw + f * 0.24, dh), mix(trim, "#2A3040", 0.4))
    add("Door", rect(dx, dy, dw, dh), door)
    glass = T["glass"] if T["lit"] or when == "golden" else "#8FB2C8"

    def pane(L, x, y, w, h, nx, ny, bar):
        glow(L, rect(x, y, w, h), glass)
        glow(L, polygon([(x, y + h * 0.55), (x + w * 0.62, y), (x + w * 0.86, y), (x, y + h * 0.78)]), mix(glass, "#FFFFFF", 0.32))
        for i in range(1, nx):
            add(L, rect(x + w * i / nx - f * 0.12, y, f * 0.24, h), bar)
        for i in range(1, ny):
            add(L, rect(x, y + h * i / ny - f * 0.12, w, f * 0.24), bar)
    pane("Door", dx + dw * 0.16, dy + dh * 0.07, dw * 0.68, dh * 0.4, 3, 3, door)
    for i in (0, 1):                                                          # two panels
        px, py, pw, ph = dx + dw * (0.16 + 0.36 * i), dy + dh * 0.56, dw * 0.32, dh * 0.34
        add("Door", rect(px, py, pw, ph), mix(door, "#000000", 0.28))
        add("Door", rect(px + f * 0.2, py + f * 0.2, pw - f * 0.2, ph - f * 0.2), mix(door, "#FFFFFF", 0.14))
        add("Door", rect(px + f * 0.45, py + f * 0.45, pw - f * 0.9, ph - f * 0.9), mix(door, "#FFFFFF", 0.04))
    for i in range(4):
        add("Door", circle(dx + dw * 0.9 - f * 0.04 * i, dy + dh * 0.53 - f * 0.04 * i, f * 0.36 * (1 - i / 5)), mix("#7A5210", "#FFEBA6", i / 3))
    # a wreath in the flag's colours
    C = [c for c in _main(flag_shapes(code, 0, 0, U), 3)]
    wx, wy, wr = dx + dw / 2, dy + dh * 0.27, dw * 0.25
    for i in range(70):
        a, q = TAU * i * 0.618, wr * v(0.82, 1.12)
        add("Door", circle(wx + q * math.cos(a), wy + q * math.sin(a), wr * v(0.1, 0.17)), mix(["#2E5A34", "#3F7A42", "#5A9450"][i % 3], "#000000", v(0, 0.12)))
    for i in range(15):
        a = TAU * i / 15
        add("Door", circle(wx + wr * math.cos(a), wy + wr * math.sin(a), wr * 0.11), C[i % len(C)])
        add("Door", circle(wx + wr * math.cos(a) - wr * 0.03, wy + wr * math.sin(a) - wr * 0.03, wr * 0.045), mix(C[i % len(C)], "#FFFFFF", 0.4))
    # ---- windows with shutters
    shutter = mix(door, "#000000", 0.15)
    wins = [W * 0.17, W * 0.83] if W > H * 1.05 else [W * 0.22]
    ww, wh = min(W * 0.13, m * 0.24), (floor - top) * 0.46
    for x in wins:
        x0, y0 = x - ww / 2, top + (floor - top) * 0.2
        add("Windows", rect(x0 - f * 1.1, y0 - f * 1.5, ww + 2.2 * f, wh + f * 3), trim)
        add("Windows", rect(x0 - f * 1.6, y0 + wh + f * 0.9, ww + 3.2 * f, f * 0.8), mix(trim, "#5A6478", 0.12))
        add("Windows", rect(x0 - f * 1.6, y0 + wh + f * 1.7, ww + 3.2 * f, f * 0.3), mix(wall, "#1A2030", 0.35))
        pane("Windows", x0, y0, ww, wh, 3, 4, trim)
        add("Windows", rect(x0 - f * 0.1, y0 + wh / 2 - f * 0.3, ww + f * 0.2, f * 0.6), trim)
        cur = mix("#FFFFFF", glass, 0.35)
        for s in (0, 1):                                                      # curtains
            P = [(0, 0), (ww * 0.42, 0), (ww * 0.34, wh * 0.4), (ww * 0.16, wh * 0.74), (ww * 0.18, wh), (0, wh)]
            Q = [(x0 + ww - a if s else x0 + a, y0 + b) for a, b in P]
            doc.layer("Windows").insert(-1, Shape(polygon(Q), fill=cur if T["lit"] else tone(cur)))
        for s in (-1, 1):
            sw = ww * 0.36
            sx = x0 - f * 1.4 - sw if s < 0 else x0 + ww + f * 1.4
            add("Windows", rect(sx, y0 - f * 1.1, sw, wh + f * 2.2), shutter)
            k = 16
            for i in range(k):
                yy = y0 - f * 0.5 + (wh + f) * i / k
                add("Windows", rect(sx + sw * 0.14, yy, sw * 0.72, (wh + f) / k * 0.42), mix(shutter, "#000000", 0.3))
    # ---- lamp beside the door
    lx, ly = dx - f * 4.2, dy + dh * 0.2
    if T["lit"]:
        for i in range(16):
            doc.add("Lamp", Shape(circle(lx, ly + f, f * 6.0 * (1 - i / 16)), fill=mix(tone(wall), "#FFDF9A", 0.045 * (i + 1))))
    add("Lamp", rect(lx - f * 0.3, ly - f * 1.8, f * 0.6, f * 1.2), "#22262E")
    add("Lamp", polygon([(lx - f * 0.95, ly - f * 0.5), (lx, ly - f * 1.4), (lx + f * 0.95, ly - f * 0.5)]), "#22262E")
    doc.add("Lamp", Shape(polygon([(lx - f * 0.75, ly - f * 0.5), (lx + f * 0.75, ly - f * 0.5), (lx + f * 0.5, ly + f * 1.7), (lx - f * 0.5, ly + f * 1.7)]), fill="#FFE7A8" if T["lit"] else tone("#F3EBD0")))
    for s in (-0.63, 0, 0.63):
        add("Lamp", polygon([(lx + f * s - f * 0.07, ly - f * 0.5), (lx + f * s + f * 0.07, ly - f * 0.5), (lx + f * s * 0.7 + f * 0.07, ly + f * 1.7), (lx + f * s * 0.7 - f * 0.07, ly + f * 1.7)]), "#22262E")
    add("Lamp", rect(lx - f * 0.7, ly + f * 1.6, f * 1.4, f * 0.35), "#22262E")
    # ---- the floor: boards that run towards us
    wood = ch(["#8E9AA3", "#A4754A", "#6E7F8A"])
    add("Floor", rect(0, floor, W, steps - floor), wood)
    k = 34
    for i in range(-10, k + 11):
        a, b = W * (i / k), W * (0.5 + (i / k - 0.5) * 1.55)
        if i % 2:
            a2, b2 = W * ((i + 1) / k), W * (0.5 + ((i + 1) / k - 0.5) * 1.55)
            add("Floor", polygon([(a, floor), (a2, floor), (b2, steps), (b, steps)]), mix(wood, "#FFFFFF", 0.05))
        add("Floor", polygon([(a, floor), (a + W * 0.0006, floor), (b + W * 0.0014, steps), (b, steps)]), mix(wood, "#10151E", 0.4))
    for i in range(8):
        add("Floor", rect(0, floor, W, (steps - floor) * 0.03 * (8 - i) / 2), mix(wood, "#10151E", 0.34 - 0.035 * i)) if i == 0 else None
    mw = dw * 1.15                                                            # a door mat
    yy = floor + (steps - floor) * 0.12
    yb = floor + (steps - floor) * 0.42
    xm = dx + dw / 2
    sp = lambda x, y: xm + (x - xm) * (1 + (y - floor) / (steps - floor) * 0.22)
    add("Floor", polygon([(sp(xm - mw / 2, yy), yy), (sp(xm + mw / 2, yy), yy), (sp(xm + mw / 2, yb), yb), (sp(xm - mw / 2, yb), yb)]), "#5B4028")
    add("Floor", polygon([(sp(xm - mw * 0.44, yy), yy + f * 0.35), (sp(xm + mw * 0.44, yy), yy + f * 0.35), (sp(xm + mw * 0.44, yb), yb - f * 0.4), (sp(xm - mw * 0.44, yb), yb - f * 0.4)]), "#8A6640")

    # ---- a rocking chair
    def chair(cx, base, s, flip):
        c0 = ch(["#FFFFFF", "#2A2F38", door])
        X = lambda x: cx + (-x if flip else x) * s
        Y = lambda y: base + y * s
        dark = mix(c0, "#141A28", 0.3)

        def bar(p, q, w, c):
            d = math.hypot(X(q[0]) - X(p[0]), Y(q[1]) - Y(p[1])) or 1
            a, b = -(Y(q[1]) - Y(p[1])) / d * w * s / 2, (X(q[0]) - X(p[0])) / d * w * s / 2
            add("Chair", polygon([(X(p[0]) + a, Y(p[1]) + b), (X(q[0]) + a, Y(q[1]) + b), (X(q[0]) - a, Y(q[1]) - b), (X(p[0]) - a, Y(p[1]) - b)]), c)
        add("Chair", ellipse(X(0.03), Y(0.03), 0.5 * s, 0.05 * s), mix(wood, "#10151E", 0.35))
        for dx_, c in ((0.1, dark), (0.0, c0)):                               # the far side, then the near one
            P = [(-0.52 + dx_ + 1.04 * i / 24, -0.0 - 0.1 * ((i / 12 - 1) ** 2) - dx_ * 0.35) for i in range(25)]
            add("Chair", polygon([(X(a), Y(b)) for a, b in P] + [(X(a), Y(b + 0.045)) for a, b in P[::-1]]), c)
            for p, q in (((-0.24 + dx_, -0.42 - dx_ * 0.35), (-0.28 + dx_, -0.03 - dx_ * 0.35)), ((0.26 + dx_, -0.66 - dx_ * 0.35), (0.3 + dx_, -0.03 - dx_ * 0.35)), ((-0.34 + dx_, -0.98 - dx_ * 0.35), (-0.2 + dx_, -0.4 - dx_ * 0.35)), ((-0.3 + dx_, -0.68 - dx_ * 0.35), (0.32 + dx_, -0.66 - dx_ * 0.35))):
                bar(p, q, 0.045, c)
            if dx_:
                for i in range(6):                                            # slats of the back
                    a = 0.1 * i / 5
                    bar((-0.33 + a, -0.96 - a * 0.35), (-0.2 + a, -0.42 - a * 0.35), 0.013, mix(c0, "#141A28", 0.12))
                add("Chair", polygon([(X(-0.24), Y(-0.42)), (X(0.28), Y(-0.4)), (X(0.38), Y(-0.44)), (X(-0.12), Y(-0.46))]), C[0])
                add("Chair", polygon([(X(-0.24), Y(-0.42)), (X(0.28), Y(-0.4)), (X(0.28), Y(-0.36)), (X(-0.24), Y(-0.38))]), mix(C[0], "#000000", 0.2))
        bar((-0.38, -1.0), (-0.24, -1.035), 0.07, c0)
    cs = m * 0.4
    chair(wins[-1] if len(wins) > 1 else W * 0.2, floor + (steps - floor) * 0.5, cs, True)
    if len(wins) > 1 and rng.random() < 0.6:
        chair(wins[0] + W * 0.03, floor + (steps - floor) * 0.5, cs, False)

    # ---- pots
    def pot(x, base, s):
        add("Pots", ellipse(x, base, s * 0.46, s * 0.07), mix(wood, "#10151E", 0.4))
        clay = ch(["#B5603A", "#3C4650", "#F1EDE2"])
        P = [(-0.34, -0.62), (0.34, -0.62), (0.25, 0), (-0.25, 0)]
        for i in range(8):
            t = i / 8
            add("Pots", polygon([(x + s * (P[0][0] + 0.68 * t), base + s * P[0][1]), (x + s * 0.34, base + s * P[1][1]), (x + s * 0.25, base), (x + s * (-0.25 + 0.5 * t), base)]), mix(mix(clay, "#FFFFFF", 0.18), mix(clay, "#000000", 0.35), abs(t - 0.25) * 1.3))
        add("Pots", rect(x - s * 0.38, base - s * 0.72, s * 0.76, s * 0.13), mix(clay, "#FFFFFF", 0.1))
        _leaves(doc, "Pots", rng, x, base - s * 1.05, s * 0.52, s * 0.42, [tone(q) for q in ("#234A2A", "#2F6636", "#4A8A45", "#6BA856")], 90, s * 0.12)
        for i in range(16):
            a, q = v(0, TAU), math.sqrt(v(0, 1))
            c = C[i % len(C)]
            fx, fy, fr = x + s * 0.46 * q * math.cos(a), base - s * 1.08 + s * 0.36 * q * math.sin(a), s * 0.075
            for j in range(5):
                add("Pots", circle(fx + fr * 0.62 * math.cos(TAU * j / 5), fy + fr * 0.62 * math.sin(TAU * j / 5), fr * 0.52), c)
            add("Pots", circle(fx, fy, fr * 0.3), "#F6C945" if luminance(c) < 0.55 or c.upper() == "#FFFFFF" else "#7A4A12")
    for s in (-1, 1):
        pot(xm + s * (dw * 0.5 + m * 0.12), floor + (steps - floor) * 0.42, m * 0.13)

    # ---- roof edge, columns, railing
    add("Roof", rect(0, 0, W, top), mix(trim, "#6B7690", 0.1))
    roof = ch(["#3B4048", "#5C3A32", "#46525C"])
    add("Roof", rect(0, 0, W, top * 0.3), roof)
    r_, y = 0, 0.0
    sh = top * 0.1
    while y < top * 0.3:
        x = -m * 0.05 * (r_ % 2) / 2
        while x < W:
            add("Roof", rect(x + m * 0.0015, y, m * 0.05 - m * 0.003, sh * 0.9), mix(roof, rng.choice(["#FFFFFF", "#000000"]), v(0.0, 0.1)))
            x += m * 0.05
        y += sh
        r_ += 1
    add("Roof", rect(0, top * 0.3, W, top * 0.12), trim)
    add("Roof", rect(0, top * 0.42, W, top * 0.03), mix(trim, "#2A3040", 0.35))
    add("Roof", rect(0, top * 0.45, W, top * 0.4), trim)
    add("Roof", rect(0, top * 0.85, W, top * 0.05), mix(trim, "#2A3040", 0.3))
    add("Roof", rect(0, top * 0.9, W, top * 0.1), mix(trim, "#2A3040", 0.12))
    cw = m * 0.046
    col = [W * 0.03, W * 0.335, W * 0.665, W * 0.97] if W > H * 1.05 else [W * 0.05, W * 0.39, W * 0.95]
    if W > H * 1.05 and abs(col[1] - dx) < cw * 2.4:
        col[1], col[2] = dx - f * 2 - cw * 3.2, dx + dw + f * 2 + cw * 3.2
    for a, b in zip(col, col[1:]):                                            # bunting between the columns
        nn = max(1, round((b - a) / (m * 0.3)))
        s = (b - a - cw) / nn
        for i in range(nn):
            _swag(doc, "Bunting", code, a + cw / 2 + s * i + s * 0.02, top * 0.97, s * 0.96, tone)
    rail = floor - (floor - top) * 0.02
    for i, (a, b) in enumerate(zip(col, col[1:])):
        if a < xm < b:
            continue                                                          # the way in
        y0, y1 = steps - (steps - top) * 0.34, steps - m * 0.022
        k = max(3, round((b - a) / (m * 0.036)))
        for j in range(1, k):
            x = a + (b - a) * j / k
            add("Railing", rect(x - m * 0.0055, y0, m * 0.011, y1 - y0), trim)
            add("Railing", rect(x + m * 0.0025, y0, m * 0.003, y1 - y0), mix(trim, "#39435A", 0.3))
        for yy, hh in ((y0 - m * 0.012, m * 0.024), (y1 - m * 0.008, m * 0.017)):
            add("Railing", rect(a, yy, b - a, hh), trim)
            add("Railing", rect(a, yy + hh * 0.72, b - a, hh * 0.28), mix(trim, "#39435A", 0.3))
    for x in col:
        for i in range(12):
            t = i / 12
            add("Columns", rect(x - cw / 2 + cw * t, top, cw * (1 - t), steps - top), mix(mix(trim, "#FFFFFF", 0.5), mix(trim, "#39435A", 0.42), max(0, abs(t - 0.3) * 1.5 - 0.1)))
        for yy, hh, ww_ in ((top, m * 0.03, 1.5), (top + m * 0.03, m * 0.012, 1.25), (steps - m * 0.045, m * 0.045, 1.5), (steps - m * 0.058, m * 0.013, 1.25)):
            add("Columns", rect(x - cw * ww_ / 2, yy, cw * ww_, hh), trim)
            add("Columns", rect(x + cw * ww_ * 0.22, yy, cw * ww_ * 0.28, hh), mix(trim, "#39435A", 0.18))
            add("Columns", rect(x - cw * ww_ / 2, yy + hh * 0.88, cw * ww_, hh * 0.12), mix(trim, "#39435A", 0.35))
    add("Front", rect(0, steps, W, m * 0.02), trim)
    add("Front", rect(0, steps + m * 0.02, W, H), mix(wall, "#1A2030", 0.4))
    grass = [tone(q) for q in ("#1F4426", "#2E6334", "#45853F", "#69A552")]
    sw_ = [c for c in col if c < xm][-1], [c for c in col if c > xm][0]
    for i in range(3):                                                        # the steps
        y = steps + (H - steps) * i / 3
        hh = (H - steps) / 3
        e = m * 0.02 * i
        add("Front", rect(sw_[0] - e, y, sw_[1] - sw_[0] + 2 * e, hh * 0.42), mix(wood, "#FFFFFF", 0.22))
        add("Front", rect(sw_[0] - e, y + hh * 0.42, sw_[1] - sw_[0] + 2 * e, hh * 0.6), mix(trim, "#39435A", 0.2))
    for a, b in ((0, sw_[0] - m * 0.03), (sw_[1] + m * 0.03, W)):
        x = a
        while x < b:
            r = m * v(0.045, 0.075)
            _leaves(doc, "Hedge", rng, x, H + m * 0.0, r * 1.5, r, grass, 60, m * 0.013)
            x += r * 1.35
    # ---- the flag, on a bracket at a column
    left = xm - dw * 0.5 > W * 0.3
    x = sw_[0] if left else sw_[1]
    side = -1 if left and code not in ("SA", "IQ", "IR", "AF") else 1
    x = sw_[1] if side > 0 else sw_[0]
    room = (W - x if side > 0 else x) * 0.98
    th = math.radians(v(46, 54))
    r = ratio(code)
    k = min(room / (math.cos(th) + 1.1 * math.sin(th)), (H * 0.5) / (math.sin(th) + r * math.cos(th)))
    y = steps - (steps - top) * 0.47
    for i in range(5):
        add("Flag", rounded_rect(x - cw * 0.34 + cw * 0.68 * i / 9, y - cw * 0.5, cw * 0.68 * (1 - i / 9), cw * 1.1, cw * 0.1), mix("#23272F", "#9AA2AE", i / 6))
    _set(doc, "Flag", staffed(code, th, side, L=1.16, phase=v(0, TAU), waves=v(1.0, 1.35), t=0.013, wood=("#8D949E", "#DDE1E7", "#FFFFFF", "#A4ABB6") if rng.random() < 0.6 else ("#5E3C1C", "#A8743A", "#E0B273", "#8A5A2A"), size=k / W), x, y, k, tone)
    us = code == "US" or code.startswith("US-")
    word = {"day": "Sunny Summer Day", "golden": "Golden Afternoon Light", "dusk": "Evening Light"}[when]
    who = "American" if code == "US" else n
    title = rng.choice([f"{who} {_kind(code)} On A Front Porch With Bunting And Rocking Chair, {word}", f"Country House Porch Decorated With {who} {_kind(code)}, Patriotic Bunting And Flowers, {word}"])
    inf = _info("flag_porch", f"{n} flag on a porch", ["porch", "house"], _tags(code) + ["porch", "front porch", "house", "home", "front door", "bunting", "rocking chair", "country house", "farmhouse", "small town", "summer", "wreath", "flowers"]
                + (["4th of july", "memorial day", "americana", "independence day"] if us else []), [wall, door, trim] + C[:2], title, [f"{who} Flag Front Porch", "Patriotic House Porch"], f"A wooden house with the flag of {n} on its porch.", key="background", bg=wall)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- main street
def flag_street(rng, W, H, pal=None, code=None):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    code = code or _own(rng, 0.75)
    n = _name(code)
    when = ch(["day", "day", "golden", "dusk", "dusk"])
    T = TIMES[when]
    tone = lambda c: mix(c, T["tint"], T["much"]) if T["tint"] else c
    doc = Doc(W, H, T["sky"][0])
    add = lambda L, p, c, **k: doc.add(L, Shape(p, fill=tone(c), **k))
    glow = lambda L, p, c: doc.add(L, Shape(p, fill=c if T["lit"] else tone(c)))      # lit from inside: the evening doesn't dim it
    walk, road = H * 0.8, H * 0.865
    _grad(doc, "Sky", 0, 0, W, walk, T["sky"])
    if when != "dusk":
        for _ in range(5):                                                    # flat bottomed clouds
            x, y, s = v(0, W), H * v(0.04, 0.22), m * v(0.05, 0.1)
            P = [(x + s * q * 1.0, y - s * b) for q, b in ((-1.5, 0), (-1.35, 0.35), (-0.9, 0.42), (-0.6, 0.85), (0, 1.0), (0.5, 0.72), (0.9, 0.66), (1.25, 0.3), (1.6, 0.22), (1.7, 0))]
            doc.add("Clouds", Shape(smooth_closed(P), fill=mix("#FFFFFF", T["sky"][1], 0.35)))
    else:
        for _ in range(50):
            doc.add("Clouds", Shape(circle(v(0, W), H * v(0, 0.3), m * v(0.0008, 0.002)), fill=mix(T["sky"][0], "#FFFFFF", v(0.4, 0.9))))
    x = -m * 0.05                                                             # trees behind the houses
    while x < W + m * 0.1:
        r = m * v(0.09, 0.15)
        _leaves(doc, "Trees", rng, x, walk - H * v(0.34, 0.42), r, r * 0.9, [tone(mix(q, T["sky"][1], 0.35)) for q in ("#2C5A3A", "#3F7A4A", "#5A9658")], 70, m * 0.022)
        x += r * 1.5
    # ---- the shops
    bricks = ["#9C4A36", "#B8694A", "#7E3B30", "#C89B6C", "#D9C3A0", "#8C5A4A", "#5F7378", "#A85B3E", "#E3D6BF"]
    shops = ["#1F4E46", "#8E2A2A", "#24406B", "#C98A2B", "#2B2F36", "#5B3A6B", "#3E6B3A"]
    rng.shuffle(bricks)
    rng.shuffle(shops)
    x, i, flagsat = 0.0, 0, []
    count = max(3, round(W / (m * 0.36)))
    ws = [v(0.85, 1.2) for _ in range(count)]
    ws = [w * W / sum(ws) for w in ws]
    for i, w in enumerate(ws):
        b, s = bricks[i % len(bricks)], shops[i % len(shops)]
        h = H * v(0.44, 0.62) if i % 2 else H * v(0.36, 0.5)
        y = walk - h
        trim = ch(["#F3EBDA", "#E2D3B8", mix(b, "#FFFFFF", 0.5)])
        L = f"House {i + 1}"
        add(L, rect(x, y, w, h), b)
        bh = m * 0.0125                                                       # courses of brick, here and there one of another shade
        for j in range(int(h / bh)):
            add(L, rect(x, y + j * bh, w, bh * 0.1), mix(b, "#FFFFFF", 0.2))
        for _ in range(int(w * h / (m * m) * 420)):
            j, q = rng.randrange(int(h / bh)), rng.randrange(int(w / (bh * 2.4)) + 1)
            bx = x + q * bh * 2.4 + (bh * 1.2 if j % 2 else 0)
            if bx + bh * 2.2 < x + w:
                add(L, rect(bx, y + j * bh + bh * 0.1, bh * 2.2, bh * 0.9), mix(b, ch(["#000000", "#FFFFFF"]), v(0.05, 0.14)))
        # the crown
        crown = ch(["flat", "steps", "arch", "gable"])
        if crown == "steps":
            for a, q in ((0.6, 0.05), (0.3, 0.095)):
                add(L, rect(x + w * (1 - a) / 2, y - m * q, w * a, m * q + 1), b)
                add(L, rect(x + w * (1 - a) / 2 - m * 0.006, y - m * q - m * 0.012, w * a + m * 0.012, m * 0.014), trim)
        elif crown == "arch":
            P = [(x + w * (0.5 - 0.3 * math.cos(math.pi * j / 30)), y - m * 0.085 * math.sin(math.pi * j / 30)) for j in range(31)]
            add(L, polygon([(p, q - m * 0.012) for p, q in P] + [(x + w * 0.8, y + 1), (x + w * 0.2, y + 1)]), trim)
            add(L, polygon(P + [(x + w * 0.8, y + 1), (x + w * 0.2, y + 1)]), b)
            add(L, circle(x + w / 2, y - m * 0.034, m * 0.021), trim)
            add(L, circle(x + w / 2, y - m * 0.034, m * 0.015), mix(b, "#000000", 0.45))
        elif crown == "gable":
            add(L, polygon([(x + w * 0.16, y + 1), (x + w / 2, y - m * 0.11), (x + w * 0.84, y + 1)]), trim)
            add(L, polygon([(x + w * 0.22, y + 1), (x + w / 2, y - m * 0.092), (x + w * 0.78, y + 1)]), b)
        add(L, rect(x - m * 0.004, y, w + m * 0.008, m * 0.026), trim)
        add(L, rect(x, y + m * 0.026, w, m * 0.008), mix(b, "#10121C", 0.5))
        k = max(5, int(w / (m * 0.026)))
        for j in range(k):
            add(L, rect(x + w * (j + 0.28) / k, y + m * 0.026, w / k * 0.45, m * 0.016), trim)
        # upper windows
        gy = walk - H * 0.215                                                 # where the shop front begins
        up0, up1 = y + m * 0.07, gy - m * 0.05
        nr = max(1, int((up1 - up0) / (m * 0.17)))
        nc = max(2, round(w / (m * 0.125)))
        rh = (up1 - up0) / nr
        arch = rng.random() < 0.5
        for a in range(nr):
            for c in range(nc):
                cx, wy = x + w * (c + 0.5) / nc, up0 + rh * a + rh * 0.12
                ww, wh = min(w / nc * 0.5, m * 0.062), min(rh * 0.72, m * 0.125)
                lit = T["lit"] and rng.random() < 0.6
                g = "#FFD98A" if lit else mix("#5B7686", "#22303C", v(0.1, 0.7)) if when != "dusk" else "#2A3550"
                o, put = m * 0.008, glow if lit else add
                if arch:
                    add(L, circle(cx, wy + ww * 0.3, ww / 2 + o), trim)
                    put(L, circle(cx, wy + ww * 0.3, ww / 2), g)
                    add(L, rect(cx - ww / 2 - o, wy + ww * 0.3, ww + 2 * o, wh - ww * 0.3 + o), trim)
                    put(L, rect(cx - ww / 2, wy + ww * 0.28, ww, wh - ww * 0.28), g)
                else:
                    add(L, rect(cx - ww / 2 - o * 1.6, wy - o * 2, ww + 3.2 * o, o * 2), trim)
                    add(L, rect(cx - ww / 2 - o, wy - o, ww + 2 * o, wh + 2 * o), trim)
                    put(L, rect(cx - ww / 2, wy, ww, wh), g)
                put(L, polygon([(cx - ww / 2, wy + wh * 0.8), (cx + ww * 0.3, wy + wh * 0.32), (cx + ww / 2, wy + wh * 0.32), (cx - ww / 2, wy + wh * 0.98)]), mix(g, "#FFFFFF", 0.14))
                add(L, rect(cx - m * 0.0018, wy, m * 0.0036, wh), trim)
                add(L, rect(cx - ww / 2, wy + wh * 0.52, ww, m * 0.004), trim)
                add(L, rect(cx - ww / 2 - o * 1.7, wy + wh, ww + 3.4 * o, o * 1.3), trim)
                if a == nr - 1 and rng.random() < 0.55:                       # a flower box
                    add(L, rect(cx - ww / 2 - o, wy + wh + o * 0.6, ww + 2 * o, o * 2.4), s)
                    for q in range(12):
                        add(L, circle(cx + ww * v(-0.52, 0.52), wy + wh - o * v(-0.4, 1.4), o * v(0.6, 1.0)), ch(["#3C7A3E", "#4E9450", "#E0455A", "#F6C945", "#FFFFFF"]))
        # the shop front
        fh = walk - gy
        add(L, rect(x, gy - m * 0.03, w, fh + m * 0.03), s)
        add(L, rect(x, gy - m * 0.036, w, m * 0.01), trim)
        add(L, rect(x + w * 0.08, gy - m * 0.02, w * 0.84, m * 0.032), mix(s, "#FFFFFF", 0.12))
        sign = mix("#F6D88A", "#FFFFFF", 0.2)
        k = ch(["dots", "lines", "bar"])
        for j in range(9 if k == "dots" else 3):                              # a sign with no words
            if k == "dots":
                add(L, circle(x + w * (0.2 + 0.075 * j), gy - m * 0.004, m * 0.0045), sign)
            elif k == "lines":
                add(L, rounded_rect(x + w * (0.2 + 0.21 * j), gy - m * 0.008, w * 0.17, m * 0.008, m * 0.003), sign)
        if k == "bar":
            add(L, rounded_rect(x + w * 0.24, gy - m * 0.009, w * 0.52, m * 0.01, m * 0.004), sign)
        dl = rng.random() < 0.5
        dw = min(w * 0.24, m * 0.085)
        dx = x + (w * 0.07 if dl else w * 0.93 - dw)
        g = "#FFE0A0" if T["lit"] else "#9FBCC8"
        dt = gy + m * 0.045
        add(L, rect(dx, dt, dw, walk - dt), mix(s, "#000000", 0.35))
        glow(L, rect(dx + dw * 0.15, dt + dw * 0.15, dw * 0.7, (walk - dt) * 0.62), g)
        add(L, circle(dx + dw * (0.88 if dl else 0.12), walk - (walk - dt) * 0.42, m * 0.004), "#F0CF7A")
        sx, sw = (dx + dw + w * 0.05, w * 0.93 - (dx + dw + w * 0.05 - x)) if dl else (x + w * 0.07, dx - x - w * 0.12)
        base = walk - m * 0.04
        add(L, rect(sx - m * 0.005, dt - m * 0.005, sw + m * 0.01, base - dt + m * 0.01), mix(s, "#FFFFFF", 0.35))
        glow(L, rect(sx, dt, sw, base - dt), g)
        good = ch(["bottles", "boxes", "plants"])                             # what they sell
        q = sx + sw * 0.06
        while q < sx + sw * 0.94 - m * 0.03:
            a = m * v(0.02, 0.034)
            c = ch(["#C8433C", "#2F6F8F", "#E0A33A", "#4C8A4E", "#8A5AA0", "#D9D2C0"])
            if T["lit"]:
                c = mix(c, "#7A4A1C", 0.35)
            if good == "bottles":
                add(L, rounded_rect(q, base - a * 1.5, a * 0.7, a * 1.5, a * 0.15), c)
                add(L, rect(q + a * 0.22, base - a * 2.1, a * 0.26, a * 0.7), mix(c, "#000000", 0.2))
            elif good == "boxes":
                add(L, rect(q, base - a, a * 1.1, a), c)
                add(L, rect(q + a * 0.45, base - a, a * 0.2, a), mix(c, "#FFFFFF", 0.5))
            else:
                add(L, polygon([(q, base - a * 0.7), (q + a, base - a * 0.7), (q + a * 0.8, base), (q + a * 0.2, base)]), "#B5603A")
                for j in range(7):
                    add(L, ellipse(q + a * v(0.1, 0.9), base - a * v(0.8, 1.7), a * 0.2, a * 0.3), ch(["#3C7A3E", "#5AA055", "#2F5F34"]))
            q += a * 1.5
        glow(L, polygon([(sx, dt + (base - dt) * 0.75), (sx + sw * 0.4, dt), (sx + sw * 0.56, dt), (sx, dt + (base - dt) * 1.0)]), mix(g, "#FFFFFF", 0.3))
        add(L, rect(sx + sw / 2 - m * 0.002, dt, m * 0.004, base - dt), mix(s, "#FFFFFF", 0.35))
        # the awning
        ac = ch([s, "#B3202C", "#24406B", "#2E6B4A"])
        k = max(6, round(w / (m * 0.03)))
        ay, ah = gy + m * 0.012, m * 0.055
        x0, x1 = x + w * 0.045, x + w * 0.955
        add(L, rect(x0, ay + ah * 1.2, x1 - x0, m * 0.012), mix(s, "#000000", 0.4))
        for j in range(k):
            a, b2 = x0 + (x1 - x0) * j / k, x0 + (x1 - x0) * (j + 1) / k
            sq = lambda q: (x0 + x1) / 2 + (q - (x0 + x1) / 2) * 0.95
            c = ac if j % 2 else "#F6F1E6"
            add(L, polygon([(sq(a), ay), (sq(b2), ay), (b2, ay + ah), (a, ay + ah)]), c)
            add(L, polygon([(a, ay + ah), (b2, ay + ah), (b2, ay + ah * 1.18)] + [((a + b2) / 2 + (b2 - a) / 2 * math.cos(math.pi * z / 10), ay + ah * 1.18 + m * 0.011 * math.sin(math.pi * z / 10)) for z in range(11)] + [(a, ay + ah * 1.18)]), mix(c, "#10121C", 0.16))
        flagsat.append((x + w * (0.5 if nc % 2 == 0 else 0.5 + 0.5 / nc), gy - m * 0.045, w))
        add(L, rect(x + w - m * 0.002, y + m * 0.03, m * 0.002, h - m * 0.03), mix(b, "#10121C", 0.45))
        x += w
    # ---- pavement and road
    add("Street", rect(0, walk, W, H - walk), "#C9C2B4")
    for j in range(int(W / (m * 0.09)) + 2):
        a = j * m * 0.09
        add("Street", polygon([(a, walk), (a + m * 0.0018, walk), (W / 2 + (a - W / 2) * 1.08 + m * 0.0018, road), (W / 2 + (a - W / 2) * 1.08, road)]), "#A39B8C")
    add("Street", rect(0, walk, W, m * 0.006), "#8E8678")
    add("Street", rect(0, road - m * 0.006, W, m * 0.016), "#E2DCCF")
    add("Street", rect(0, road + m * 0.01, W, H - road), "#4B4E56")
    add("Street", rect(0, road + m * 0.01, W, m * 0.008), "#34363D")
    for j in range(int(W / (m * 0.16)) + 1):
        add("Street", polygon([(j * m * 0.16 + m * 0.012, H - m * 0.052), (j * m * 0.16 + m * 0.092, H - m * 0.052), (j * m * 0.16 + m * 0.09, H - m * 0.038), (j * m * 0.16 + m * 0.006, H - m * 0.038)]), "#E9C75A")
    # ---- flags on the fronts
    k = m * 0.2
    for x, y, w in flagsat:
        s = min(k, w * 0.62)
        th = math.radians(v(38, 46))
        side = 1
        x = min(x - s * 0.62, W - s * 1.62)
        add("Flags", circle(x, y, m * 0.007), "#22262E")
        _set(doc, "Flags", staffed(code, th, side, L=1.2, phase=v(0, TAU), waves=v(0.95, 1.3), t=0.018, size=s / W), x, y, s, tone)
    # ---- strings of pennants over the street
    C = [c for c in _main(flag_shapes(code, 0, 0, U), 3)]
    for j in range(ch([1, 2])):
        ya, yb, dip = H * v(0.05, 0.14) + j * H * 0.09, H * v(0.05, 0.14) + j * H * 0.09, H * v(0.06, 0.1)
        nn = round(W / (m * 0.062))
        at = lambda t: (W * t, ya + (yb - ya) * t + dip * 4 * t * (1 - t))
        doc.add("Pennants", Shape(polygon([at(i / 60) for i in range(61)], closed=False), stroke=tone("#F4EFE2"), width=m * 0.0028))
        for i in range(nn):
            a, b = at((i + 0.08) / nn), at((i + 0.92) / nn)
            c = C[i % len(C)]
            add("Pennants", polygon([a, b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + m * 0.06)]), c)
            add("Pennants", polygon([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + m * 0.06)]), mix(c, "#10121C", 0.13))
    # ---- lamp posts with a banner, and trees in the pavement
    k = max(2, round(W / (m * 0.62)))
    for i in range(k):
        x = W * (i + 0.5) / k + v(-0.02, 0.02) * W
        y1, y0 = road - m * 0.008, road - H * 0.36
        iron = "#1E2A2E"
        if T["lit"]:
            pass
        for a, b, c in ((m * 0.013, 0.0, 0.05), (m * 0.008, 0.05, 0.12), (m * 0.0045, 0.12, 1.0)):
            add("Lamps", rect(x - a, y1 - (y1 - y0) * c, 2 * a, (y1 - y0) * (c - b)), iron)
            add("Lamps", rect(x - a * 0.7, y1 - (y1 - y0) * c, a * 0.5, (y1 - y0) * (c - b)), mix(iron, "#FFFFFF", 0.3))
        for i2 in range(5):
            doc.add("Lamps", Shape(circle(x - m * 0.002 * i2, y0 - m * 0.024 - m * 0.002 * i2, m * 0.024 * (1 - i2 / 6)), fill=mix("#FFD27A", "#FFFFFF", i2 / 5) if T["lit"] else tone(mix("#D8DCE0", "#FFFFFF", i2 / 5))))
        add("Lamps", rect(x - m * 0.012, y0 - m * 0.004, m * 0.024, m * 0.008), iron)
        add("Lamps", polygon([(x - m * 0.012, y0 - m * 0.045), (x + m * 0.012, y0 - m * 0.045), (x, y0 - m * 0.06)]), iron)
        add("Lamps", ellipse(x, y0 + (y1 - y0) * 0.6, m * 0.0001, m * 0.0001), iron)
        bx = x                                                                # a basket of flowers under the lamp
        for s in (-1, 1):
            cx, cy = bx + s * m * 0.045, y0 + m * 0.075
            add("Lamps", rect(min(bx, cx), y0 + m * 0.022, abs(cx - bx), m * 0.0035), iron)
            add("Lamps", rect(cx - m * 0.0012, y0 + m * 0.022, m * 0.0024, m * 0.035), iron)
            add("Lamps", polygon([(cx - m * 0.024, cy - m * 0.012)] + [(cx - m * 0.024 * math.cos(math.pi * z / 12), cy - m * 0.012 + m * 0.024 * math.sin(math.pi * z / 12)) for z in range(13)]), "#6B4A2C")
            for z in range(40):
                q, a = math.sqrt(v(0, 1)), v(0, TAU)
                add("Lamps", circle(cx + m * 0.032 * q * math.cos(a), cy - m * 0.014 + m * 0.018 * q * math.sin(a), m * v(0.004, 0.0075)), "#3F7F43" if z < 14 else C[z % len(C)] if z % 3 else "#57A052")
    us = code == "US" or code.startswith("US-")
    who = "American" if code == "US" else n
    word = {"day": "On A Sunny Day", "golden": "In Golden Light", "dusk": "At Dusk With Lit Windows"}[when]
    title = rng.choice([f"Small Town Main Street With {who} Flags And Brick Storefronts {word}", f"Downtown Shops Decorated With {who} Flags And Pennants, Historic Main Street {word}"])
    inf = _info("flag_street", f"main street with {n} flags", ["main street", "storefronts"], _tags(code) + ["main street", "small town", "downtown", "storefront", "shops", "brick building", "street", "town", "awning", "lamp post", "facade", "pennants", "parade", "local business"]
                + (["4th of july", "memorial day", "americana", "independence day"] if us else []), bricks[:3] + C[:2], title, [f"Main Street {who} Flags", "Small Town Storefronts"], f"Brick shops along a main street with the flag of {n}.", key="background", bg=T["sky"][1])
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- fans
SKIN = ["#F2C7A5", "#E3A77F", "#C98A5E", "#A0663F", "#7A4A2C", "#5A3420"]


def flag_fans(rng, W, H, pal=None, code=None):
    """Seen from the stand: heads, raised arms and flags against the lights of the stadium."""
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    code = code or _pick_fx(rng)
    n, C = _name(code), _main(flag_shapes(code, 0, 0, U), 3)
    lively = [c for c in C if 0.04 < luminance(c) < 0.9] or C
    night = ch([["#07102A", "#12305F", "#3F7FB5"], ["#0B0A24", "#2A2360", "#7A5AB0"], ["#06151F", "#0F3B4A", "#4FA08F"]])
    doc = Doc(W, H, night[0])
    far, near = H * 0.5, H * 0.62
    _grad(doc, "Sky", 0, 0, W, near, night, 90)
    # ---- the stand on the other side: a curve full of people
    curve = lambda x, y, d: y + d * (2 * x / W - 1) ** 2
    dark = mix(night[0], "#000000", 0.25)
    doc.add("Stand", Shape(polygon([(W * i / 60, curve(W * i / 60, H * 0.33, -H * 0.1)) for i in range(61)] + [(W, near), (0, near)]), fill=dark))
    for j in range(17):
        y = H * 0.345 + H * 0.0115 * j
        k = round(W / (m * 0.0145))
        for i in range(k):
            x = W * (i + v(0.2, 0.8)) / k
            c = ch(lively) if rng.random() < 0.6 else ch(["#D9DCE4", "#7E8AA6", "#4A5575"])
            doc.add("Stand", Shape(circle(x, curve(x, y, -H * 0.1 + H * 0.004 * j), m * v(0.0034, 0.005)), fill=mix(c, dark, v(0.1, 0.5))))
    doc.add("Stand", Shape(polygon([(W * i / 60, curve(W * i / 60, H * 0.318, -H * 0.1)) for i in range(61)] + [(W * (1 - i / 60), curve(W * (1 - i / 60), H * 0.333, -H * 0.1)) for i in range(61)]), fill=mix(night[2], "#FFFFFF", 0.45)))
    # ---- the lights
    for x in (W * 0.12, W * 0.37, W * 0.63, W * 0.88):
        y = H * (0.13 if W * 0.3 < x < W * 0.7 else 0.08)
        doc.add("Lights", Shape(polygon([(x - m * 0.004, y), (x + m * 0.004, y), (x + m * 0.008, curve(x, H * 0.32, -H * 0.1)), (x - m * 0.008, curve(x, H * 0.32, -H * 0.1))]), fill=dark))
        doc.add("Lights", Shape(rounded_rect(x - m * 0.062, y - m * 0.034, m * 0.124, m * 0.068, m * 0.006), fill=dark))
        for a in range(5):
            for b in range(3):
                for q in range(4):
                    doc.add("Lights", Shape(circle(x + m * 0.023 * (a - 2), y + m * 0.0205 * (b - 1), m * 0.0098 * (1 - q / 5)), fill=mix("#9FD0F5", "#FFFFFF", q / 3)))
    # ---- the pitch
    g0, g1 = "#2E8B46", "#37A052"
    top = H * 0.54
    doc.add("Pitch", Shape(rect(0, top, W, H - top), fill=g0))
    vx = W / 2
    for i in range(-9, 9, 2):
        a, b = vx + i * W * 0.075, vx + (i + 1) * W * 0.075
        fx = lambda x: vx + (x - vx) * 2.1
        doc.add("Pitch", Shape(polygon([(a, top), (b, top), (fx(b), H), (fx(a), H)]), fill=g1))
    doc.add("Pitch", Shape(rect(0, top, W, m * 0.004), fill="#E9F5EC"))
    yc = top + H * 0.075
    ring = lambda k: [(vx + (W * 0.13 + k) * math.cos(TAU * i / 80), yc + (H * 0.035 + k * 0.4) * math.sin(TAU * i / 80)) for i in range(80)]
    doc.add("Pitch", Shape(clipshape.polygon(ring(0)) if False else polygon(ring(m * 0.004)), fill="#E9F5EC"))
    doc.add("Pitch", Shape(polygon(ring(-m * 0.002)), fill=g1))
    doc.add("Pitch", Shape(polygon([(vx - m * 0.0022, top), (vx + m * 0.0022, top), (vx + m * 0.007, H), (vx - m * 0.007, H)]), fill="#E9F5EC"))
    # ---- paper in the air
    for _ in range(round(130 * max(W, H) / m)):
        x, y, a, s = v(0, W), H * v(0, 0.62), v(0, TAU), m * v(0.005, 0.011)
        P = [(-1, -0.5), (1, -0.5), (1, 0.5), (-1, 0.5)]
        q = v(0.35, 1)
        doc.add("Confetti", Shape(polygon([(x + s * (p * math.cos(a) - r_ * q * math.sin(a)), y + s * (p * math.sin(a) + r_ * q * math.cos(a))) for p, r_ in P]), fill=ch(C + ["#FFFFFF"])))

    # ---- the people in front of us, seen from behind
    def limb(L, P, w0, w1, c):
        """A smooth arm through three points, thinner at the hand."""
        (a, b), (c_, d), (e, f) = P
        up, dn = [], []
        S = [((1 - t) ** 2 * a + 2 * t * (1 - t) * c_ + t * t * e, (1 - t) ** 2 * b + 2 * t * (1 - t) * d + t * t * f) for t in (i / 14 for i in range(15))]
        for i, (x, y) in enumerate(S):
            p, q = S[min(14, i + 1)], S[max(0, i - 1)]
            k = math.hypot(p[0] - q[0], p[1] - q[1]) or 1
            w = (w0 + (w1 - w0) * i / 14) / 2
            up.append((x - (p[1] - q[1]) / k * w, y + (p[0] - q[0]) / k * w))
            dn.append((x + (p[1] - q[1]) / k * w, y - (p[0] - q[0]) / k * w))
        doc.add(L, Shape(polygon(up + dn[::-1]), fill=c))
        doc.add(L, Shape(circle(e, f, w1 * 0.62), fill=c))

    def person(L, x, y, u, dim, act):
        """x, y: between the shoulders; u: the height of a head."""
        shirt, skin = ch(lively + ["#F2F2EE"]), ch(SKIN)
        hair = ch(["#1C1512", "#2E2018", "#4A3020", "#8A5A2C", "#C99A54", "#15151A"])
        d = lambda c: mix(c, night[0], dim)
        body = [(x - u * 0.24, y - u * 0.1), (x + u * 0.24, y - u * 0.1), (x + u * 0.78, y + u * 0.16), (x + u * 0.98, y + u * 0.7), (x + u * 0.9, y + u * 2.0), (x + u * 0.86, y + u * 4.5), (x - u * 0.86, y + u * 4.5), (x - u * 0.9, y + u * 2.0), (x - u * 0.98, y + u * 0.7), (x - u * 0.78, y + u * 0.16)]
        hands = []
        for s in (-1, 1):
            if act == "up" or act == "flag" and s == 1 or act == "scarf":
                w = {"up": (1.25 + v(-0.2, 0.25), -1.55 + v(-0.3, 0.2)), "flag": (1.05, -1.0), "scarf": (1.45, -1.55)}[act]
                hx, hy = x + s * u * w[0], y + u * w[1]
                limb(L, [(x + s * u * 0.78, y + u * 0.42), (x + s * u * (1.45 if act != "scarf" else 1.35), y - u * 0.1), (hx, hy)], u * 0.44, u * 0.27, d(skin))
                limb(L, [(x + s * u * 0.66, y + u * 0.45), (x + s * u * 0.95, y + u * 0.26), (x + s * u * 1.12, y + u * 0.0)], u * 0.58, u * 0.5, d(shirt))
                hands.append((hx, hy))
        doc.add(L, Shape(smooth_closed(body), fill=d(shirt)))
        doc.add(L, Shape(polygon([(x - u * 0.2, y - u * 0.42), (x + u * 0.2, y - u * 0.42), (x + u * 0.25, y + u * 0.02), (x - u * 0.25, y + u * 0.02)]), fill=d(mix(skin, "#000000", 0.14))))
        k = ch(["short", "short", "long", "cap", "bun", "curly"])
        hy = y - u * 0.72
        for s in (-1, 1):
            doc.add(L, Shape(ellipse(x + s * u * 0.41, hy + u * 0.06, u * 0.08, u * 0.13), fill=d(skin)))
        doc.add(L, Shape(ellipse(x, hy, u * 0.4, u * 0.5), fill=d(hair if k != "cap" else mix(hair, "#000000", 0.1))))
        if k == "long":
            doc.add(L, Shape(smooth_closed([(x - u * 0.4, hy - u * 0.1), (x, hy - u * 0.5), (x + u * 0.4, hy - u * 0.1), (x + u * 0.46, hy + u * 0.55), (x + u * 0.36, hy + u * 1.05), (x, hy + u * 1.16), (x - u * 0.36, hy + u * 1.05), (x - u * 0.46, hy + u * 0.55)]), fill=d(hair)))
        elif k == "bun":
            doc.add(L, Shape(circle(x, hy - u * 0.5, u * 0.21), fill=d(mix(hair, "#FFFFFF", 0.06))))
        elif k == "curly":
            for i in range(16):
                a = TAU * i / 16
                doc.add(L, Shape(circle(x + u * 0.4 * math.cos(a), hy - u * 0.06 + u * 0.42 * math.sin(a) * (1 if math.sin(a) < 0 else 0.7), u * 0.17), fill=d(hair)))
        elif k == "cap":
            c = ch(lively)
            doc.add(L, Shape(polygon([(x + u * 0.43 * math.cos(math.pi + math.pi * i / 24), hy + u * 0.02 + u * 0.54 * math.sin(math.pi + math.pi * i / 24)) for i in range(25)]), fill=d(c)))
            doc.add(L, Shape(polygon([(x + u * 0.17 * math.cos(math.pi + math.pi * i / 12), hy + u * 0.03 + u * 0.16 * math.sin(math.pi + math.pi * i / 12)) for i in range(13)]), fill=d(hair)))
        # the light of the stadium on the shoulders
        doc.add(L, Shape(smooth_closed([(x - u * 0.8, y + u * 0.2), (x - u * 0.3, y - u * 0.08), (x + u * 0.3, y - u * 0.08), (x + u * 0.8, y + u * 0.2), (x + u * 0.3, y + u * 0.0), (x - u * 0.3, y + u * 0.0)]), fill=mix(d(shirt), "#FFFFFF", 0.3)))
        return hands
    held = []
    for row, (yy, u, dim) in enumerate(((0.76, 0.052, 0.42), (0.86, 0.072, 0.26), (1.0, 0.1, 0.1))):
        u *= m
        k = max(4, round(W / (u * 2.6)))
        acts = [ch(["up", "up", "flag", "none"]) for _ in range(k)]
        if row == 1:
            acts[rng.randrange(1, k - 1)] = "scarf"
        for i in range(k):
            x, y = W * (i + 0.5) / k + v(-0.25, 0.25) * u, H * yy + v(-0.25, 0.3) * u
            if acts[i] == "scarf" and any(q == "scarf" for q in acts[:i]):
                acts[i] = "up"
            if acts[i] == "flag" and any(abs(x - q) < W * 0.16 for q in held):  # flags need room
                acts[i] = "up"
            if acts[i] == "flag":
                held.append(x)
            hands = person(f"Row {row + 1}", x, y, u, dim, acts[i])
            tone = lambda c: mix(c, night[0], dim * 0.5)
            if acts[i] == "flag":
                hx, hy = hands[0]
                s = u * v(2.7, 3.3)
                side = 1 if hx < W * 0.6 or code in HOLY or "-" in code else -1
                th = math.radians(v(6, 24))
                _set(doc, f"Row {row + 1}", staffed(code, th, side, L=1.25, phase=v(0, TAU), waves=v(1.0, 1.4), t=0.014, size=s / W), hx - side * math.sin(th) * u * 0.5, hy + u * 0.5, s, tone)
                doc.add(f"Row {row + 1}", Shape(circle(hx, hy, u * 0.18), fill=tone(ch(SKIN[:4]))))
            elif acts[i] == "scarf":
                a, b = sorted(hands)
                hh, w = u * 0.62, (b[0] - a[0]) * 1.24
                x0, y0 = (a[0] + b[0]) / 2 - w / 2, a[1] - hh * 0.3
                bend = lambda p, q: (p, q + u * 0.22 * (1 - (2 * (p - x0) / w - 1) ** 2))
                for j in range(int(w / (u * 0.0 + hh * 0.62)) + 1):           # its stripes
                    p0, p1 = x0 + j * hh * 0.62, min(x0 + w, x0 + (j + 1) * hh * 0.62)
                    if p1 > p0:
                        P = [bend(p0 + (p1 - p0) * z / 6, y0) for z in range(7)] + [bend(p1 - (p1 - p0) * z / 6, y0 + hh) for z in range(7)]
                        doc.add(f"Row {row + 1}", Shape(polygon(P), fill=tone((C * 3)[j % max(2, len(C))] if len(C) > 1 else ch(C))))
                for hx, hy in hands:
                    doc.add(f"Row {row + 1}", Shape(circle(hx, hy, u * 0.19), fill=tone("#D79B74")))
    title = rng.choice([f"{n} Fans Waving Flags In A Football Stadium At Night, Cheering Crowd And Confetti", f"Crowd Of {n} Supporters With Flags And Scarves At The Match, Stadium Lights Background"])
    inf = _info("flag_fans", f"{n} fans in a stadium", ["fans", "stadium"], _tags(code) + ["fans", "supporters", "crowd", "stadium", "football", "soccer", "match", "championship", "tournament", "cheering", "confetti", "scarf", "sport", "game day", "celebration"], night[:2] + lively[:3], title,
                [f"{n} Football Fans", f"{n} Supporters In Stadium"], f"A crowd in a stadium waving the flag of {n}.", key="background", bg=night[0])
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- things fans carry
def _ball(code, R, rng):
    """A football of twelve five sided and twenty six sided pieces; the flag is painted over it."""
    f = (1 + math.sqrt(5)) / 2
    V = [(a, b, 0) for a in ()]
    V = [q for a in (-1, 1) for b in (-f, f) for q in ((0, a, b), (a, b, 0), (b, 0, a))]
    E = [(i, j) for i in range(12) for j in range(12) if i != j and abs(sum((p - q) ** 2 for p, q in zip(V[i], V[j])) - 4) < 1e-6]
    ax, ay, az = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, TAU)

    def turn(p):
        x, y, z = p
        y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
        x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
        return x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az), z
    out = []
    for i in range(12):
        c = V[i]
        pts = [tuple(c[k] + (V[j][k] - c[k]) / 3 for k in range(3)) for a, j in E if a == i]
        n_ = math.sqrt(sum(k * k for k in c))
        u = tuple(pts[0][k] - c[k] / n_ * sum(pts[0][q] * c[q] / n_ for q in range(3)) for k in range(3))
        l = math.sqrt(sum(k * k for k in u))
        u = tuple(k / l for k in u)
        w = (c[1] / n_ * u[2] - c[2] / n_ * u[1], c[2] / n_ * u[0] - c[0] / n_ * u[2], c[0] / n_ * u[1] - c[1] / n_ * u[0])
        pts.sort(key=lambda p: math.atan2(sum(a * b for a, b in zip(p, w)), sum(a * b for a, b in zip(p, u))))
        ring = []
        for a, b in zip(pts, pts[1:] + pts[:1]):                              # the seams run round the ball
            for t in range(6):
                p = [a[k] + (b[k] - a[k]) * t / 6 for k in range(3)]
                l = math.sqrt(sum(k * k for k in p))
                ring.append(turn([k / l for k in p]))
        out.append(ring)
    seams = []
    for i, j in E:                                                            # between two five sided pieces
        if i < j:
            a, b = [V[i][k] + (V[j][k] - V[i][k]) / 3 for k in range(3)], [V[j][k] + (V[i][k] - V[j][k]) / 3 for k in range(3)]
            L = []
            for t in range(9):
                p = [a[k] + (b[k] - a[k]) * t / 8 for k in range(3)]
                l = math.sqrt(sum(k * k for k in p))
                L.append(turn([k / l for k in p]))
            seams.append(L)
    return out, seams


def flag_fan_set(rng, W, H, pal=None, code=None):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    code = code or _pick_fx(rng)
    n, r = _name(code), ratio(code)
    C = _main(flag_shapes(code, 0, 0, U), 4)
    while len(C) < 2:
        C.append("#FFFFFF" if C[0].upper() != "#FFFFFF" else "#22262E")
    strong = max((c for c in C if luminance(c) < 0.75), key=lambda c: -C.index(c), default=C[0])
    other = next((c for c in C if c != strong), "#FFFFFF")
    third = next((c for c in C if c not in (strong, other)), other)
    bg = ch(["#FFFFFF"] * 4 + ["#F3EFE6", "#E8EEF5"])
    doc = Doc(W, H, bg)
    strong, other, third = (("#DDE2EB" if luminance(c) > 0.85 else c) for c in (strong, other, third))      # white things have to show on a white page

    def painted(L, region, x, y, w, h, dark=0.0):
        """The flag, large enough to cover the box, cut to a shape."""
        k = max(w, h / r)
        S = clipshape.clip(flag_shapes(code, x + (w - k) / 2, y + (h - k * r) / 2, k), region)
        for s in S:
            doc.add(L, Shape(s.path, fill=mix(s.fill, "#0E1226", dark) if dark else s.fill, evenodd=s.evenodd))

    def shade(L, region, part, dark, x, y, w, h):
        """The part of a painted shape that lies in the shadow."""
        k = max(w, h / r)
        for s in clipshape.clip(clipshape.clip(flag_shapes(code, x + (w - k) / 2, y + (h - k * r) / 2, k), region), part):
            doc.add(L, Shape(s.path, fill=mix(s.fill, "#0E1226", dark) if dark > 0 else mix(s.fill, "#FFFFFF", -dark), evenodd=s.evenodd))
    edge = "#1B2030"

    def ball(x, y, s):
        R = s * 0.44
        doc.add("Ball", Shape(circle(x, y, R + s * 0.008), fill=edge))
        rings, seams = _ball(code, R, rng)
        disc = circle(x, y, R)
        doc.add("Ball", Shape(disc, fill="#FBFAF6"))
        P = [polygon([(x + a * R, y + b * R) for a, b, z in q]) for q in rings if sum(p[2] for p in q) / len(q) > 0.05 and min(p[2] for p in q) > -0.12]
        for q in seams:
            q = [(a, b) for a, b, z in q if z > 0]
            if len(q) > 1:
                doc.add("Ball", Shape(polygon([(x + a * R, y + b * R) for a, b in q], closed=False), stroke="#5A6276", width=s * 0.008))
        for p in P:
            painted("Ball", p, x - R, y - R, 2 * R, 2 * R)
            doc.add("Ball", Shape(p, stroke="#3A4256", width=s * 0.007, join="round"))
        moon = [(x + R * math.cos(a), y + R * math.sin(a)) for a in (math.radians(-20 + 155 * i / 40) for i in range(41))] + [(x - R * 0.12 + R * 0.98 * math.cos(a), y - R * 0.16 + R * 0.98 * math.sin(a)) for a in (math.radians(135 - 155 * i / 40) for i in range(41))]
        lower = clipshape.clip([Shape(s_.path, s_.fill, s_.stroke, s_.width) for s_ in doc.layer("Ball")[1:]], polygon(moon))
        for q in clipshape.clip(lower, disc):
            doc.add("Ball", Shape(q.path, fill=mix(q.fill, "#0E1226", 0.24), evenodd=q.evenodd))
        doc.add("Ball", Shape(ellipse(x - R * 0.42, y - R * 0.5, R * 0.17, R * 0.1), fill="#FFFFFF"))

    def scarf(x, y, s):
        w = s * 0.17
        for side in (1, -1):
            top, bot = y - s * 0.33, y + s * (0.3 if side > 0 else 0.22)
            path = lambda t: (x + side * s * 0.02 + side * s * (0.13 * math.sin(t * 1.9) + 0.04 * t), top + (bot - top) * t)
            k = 9
            for i in range(k):
                a, b = i / k, (i + 1) / k
                L_, R_ = [], []
                for z in range(5):
                    t = a + (b - a) * z / 4 + (0.004 if z == 4 and i < k - 1 else 0)
                    px, py = path(t)
                    L_.append((px - w / 2, py + w * 0.12 * side))
                    R_.append((px + w / 2, py - w * 0.12 * side))
                c = [strong, other, strong, third][i % 4] if len(C) > 2 else [strong, other][i % 2]
                doc.add("Scarf", Shape(polygon(L_ + R_[::-1]), fill=mix(c, "#0E1226", 0.16 if side < 0 else 0)))
                doc.add("Scarf", Shape(polygon([(p + w * 0.78, q - w * 0.19 * side) for p, q in L_] + R_[::-1]), fill=mix(c, "#0E1226", 0.28)))
            px, py = path(1)
            for i in range(9):                                                # fringe
                fx = px - w / 2 + w * (i + 0.5) / 9
                fy = py + w * 0.12 * side * (1 - 2 * (i + 0.5) / 9)
                doc.add("Scarf", Shape(polygon([(fx - w * 0.035, fy - 1), (fx + w * 0.035, fy - 1), (fx + w * 0.05, fy + s * 0.06), (fx - w * 0.03, fy + s * 0.062)]), fill=[strong, other][i % 2]))
        k = 9
        for i in range(k):                                                    # round the neck
            a, b = math.pi + math.pi * i / k, math.pi + math.pi * (i + 1) / k + 0.02
            q = lambda t, R: (x + R * 1.2 * math.cos(t), y - s * 0.27 + R * 0.62 * math.sin(t))
            q2 = lambda t, R: (x + R * 1.2 * math.cos(t), y - s * 0.27 - R * 0.62 * math.sin(t) * 0.9)
            c = [strong, other][i % 2]
            doc.add("Scarf", Shape(polygon([q(a, s * 0.2), q(b, s * 0.2), q(b, s * 0.1), q(a, s * 0.1)]), fill=mix(c, "#0E1226", 0.32)))
        for i in range(k):
            a, b = math.pi + math.pi * i / k, math.pi + math.pi * (i + 1) / k + 0.02
            c = [strong, other][i % 2]
            doc.add("Scarf", Shape(polygon([q2(a, s * 0.21), q2(b, s * 0.21), q2(b, s * 0.09), q2(a, s * 0.09)]), fill=c))
            doc.add("Scarf", Shape(polygon([q2(a, s * 0.21), q2(b, s * 0.21), q2(b, s * 0.178), q2(a, s * 0.178)]), fill=mix(c, "#0E1226", 0.2)))

    def pennant(x, y, s):
        a = math.radians(-14)
        T = lambda p, q: (x + s * (p * math.cos(a) - q * math.sin(a)), y + s * (p * math.sin(a) + q * math.cos(a)))
        P = polygon([T(-0.4, -0.23), T(0.47, 0), T(-0.4, 0.23)])
        x0, y0 = x - s * 0.46, y - s * 0.32
        painted("Pennant", P, x0, y0, s * 0.92, s * 0.6)
        shade("Pennant", P, polygon([T(-0.4, 0.02), T(0.47, 0), T(-0.4, 0.23)]), 0.16, x0, y0, s * 0.92, s * 0.6)
        doc.add("Pennant", Shape(polygon([T(-0.45, -0.25), T(-0.37, -0.25), T(-0.37, 0.25), T(-0.45, 0.25)]), fill=strong))
        doc.add("Pennant", Shape(polygon([T(-0.45, -0.25), T(-0.43, -0.25), T(-0.43, 0.25), T(-0.45, 0.25)]), fill=mix(strong, "#FFFFFF", 0.3)))
        for q in (-0.17, 0.17):
            for d in (-1, 1):
                doc.add("Pennant", Shape(polygon([T(-0.45, q), T(-0.53, q + d * 0.05), T(-0.52, q + d * 0.066), T(-0.44, q + 0.012)]), fill=other if bg != other.upper() and other.upper() != "#FFFFFF" else strong))

    def jersey(x, y, s):
        B = [(-0.13, -0.38), (0.13, -0.38), (0.25, -0.34), (0.44, -0.14), (0.31, -0.02), (0.235, -0.1), (0.235, 0.38), (-0.235, 0.38), (-0.235, -0.1), (-0.31, -0.02), (-0.44, -0.14), (-0.25, -0.34)]
        p = polygon([(x + a * s, y + b * s) for a, b in B])
        doc.add("Jersey", Shape(p, fill=strong))
        q = lambda P, c: [doc.add("Jersey", Shape(z.path, fill=z.fill, evenodd=True)) for z in clipshape.clip([Shape(polygon([(x + a * s, y + b * s) for a, b in P]), fill=c)], p)]
        kind = ch(["sash", "hoops", "sleeves", "panel"])
        if kind == "sash":
            q([(-0.26, -0.4), (-0.1, -0.4), (0.26, 0.2), (0.26, 0.4), (0.2, 0.4)], other)
        elif kind == "hoops":
            for i in range(3):
                q([(-0.24, -0.08 + 0.15 * i), (0.24, -0.08 + 0.15 * i), (0.24, -0.01 + 0.15 * i), (-0.24, -0.01 + 0.15 * i)], other)
        elif kind == "panel":
            q([(-0.08, -0.4), (0.08, -0.4), (0.08, 0.4), (-0.08, 0.4)], other)
        for d in (-1, 1):
            q([(d * 0.44, -0.14), (d * 0.31, -0.02), (d * 0.275, -0.06), (d * 0.405, -0.18)], third if third != strong else other)
            if kind == "sleeves":
                q([(d * 0.25, -0.36), (d * 0.46, -0.14), (d * 0.31, 0.02), (d * 0.215, -0.1)], other)
        q([(-0.235, 0.35), (0.235, 0.35), (0.235, 0.39), (-0.235, 0.39)], other)
        neck = [(x + s * 0.13 * math.cos(math.pi * i / 20), y - s * 0.385 + s * 0.09 * math.sin(math.pi * i / 20)) for i in range(21)]
        doc.add("Jersey", Shape(polygon([(x + (a - x) * 1.25, y - s * 0.385 + (b - y + s * 0.385) * 1.3) for a, b in neck]), fill=other))
        doc.add("Jersey", Shape(polygon(neck), fill=mix(strong, "#0E1226", 0.5)))
        w = s * 0.1                                                           # the flag on the chest
        x0, y0 = x + s * 0.07, y - s * 0.2
        doc.add("Jersey", Shape(rect(x0 - w * 0.06, y0 - w * 0.06, w * 1.12, w * r + w * 0.12), fill="#FFFFFF"))
        painted("Jersey", rect(x0, y0, w, w * r), x0, y0, w, w * r)

    def hand(x, y, s):
        a = math.radians(12)
        T = lambda p, q: (x + s * (p * math.cos(a) - q * math.sin(a)), y + s * (p * math.sin(a) + q * math.cos(a)))
        P = [(-0.17, 0.42), (-0.19, 0.16), (-0.33, 0.04), (-0.36, -0.06), (-0.29, -0.09), (-0.17, -0.02), (-0.14, -0.05), (-0.1, -0.42), (-0.03, -0.47), (0.04, -0.42), (0.05, -0.1), (0.12, -0.13), (0.16, -0.07), (0.21, -0.07), (0.23, -0.01), (0.265, 0.0), (0.27, 0.1), (0.18, 0.2), (0.17, 0.42)]
        p = smooth_closed([T(*q) for q in P])
        doc.add("Foam hand", Shape(p, fill=strong))
        cut = lambda Q, c: [doc.add("Foam hand", Shape(z.path, fill=z.fill, evenodd=True)) for z in clipshape.clip([Shape(polygon([T(*q) for q in Q]), fill=c)], p)]
        cut([(0.12, 0.5), (0.13, 0.1), (0.2, -0.12), (0.4, -0.1), (0.4, 0.5)], mix(strong, "#0E1226", 0.2))
        cut([(0.0, -0.05), (0.01, -0.5), (0.1, -0.5), (0.1, -0.05)], mix(strong, "#0E1226", 0.2))
        cut([(-0.4, 0.33), (0.4, 0.33), (0.4, 0.5), (-0.4, 0.5)], other)
        for u0, u1, w in (((0.05, -0.1), (0.055, 0.03), 0.011), ((0.125, -0.09), (0.125, 0.04), 0.011), ((0.195, -0.03), (0.19, 0.06), 0.011)):
            A, B = T(*u0), T(*u1)
            doc.add("Foam hand", Shape(polygon([A, B], closed=False), stroke=mix(strong, "#0E1226", 0.45), width=s * w, cap="round"))
        w = s * 0.2
        c, d = T(-0.02, 0.16)
        doc.add("Foam hand", Shape(rect(c - w * 0.55, d - w * r / 2 - w * 0.05, w * 1.1, w * r + w * 0.1), fill="#FFFFFF"))
        painted("Foam hand", rect(c - w / 2, d - w * r / 2, w, w * r), c - w / 2, d - w * r / 2, w, w * r)

    def horn(x, y, s):
        a = math.radians(-32)
        T = lambda p, q: (x + s * (p * math.cos(a) - q * math.sin(a)), y + s * (p * math.sin(a) + q * math.cos(a)))
        half = lambda t: 0.018 + 0.05 * t + (0.13 * max(0, (t - 0.72) / 0.28) ** 2.4)
        k, L = 48, 0.94
        for i in range(k):
            t, u = i / k, (i + 1) / k + 0.003
            c = [strong, other, third][min(2, int(t * 3))] if len(C) > 2 else [strong, other, strong][min(2, int(t * 3))]
            for f0, f1, q in ((-1, -0.5, -0.22), (-0.5, 0.3, 0.0), (0.3, 1, 0.22)):
                doc.add("Horn", Shape(polygon([T(-L / 2 + L * t, half(t) * f0), T(-L / 2 + L * u, half(u) * f0), T(-L / 2 + L * u, half(u) * (f1 + 0.02)), T(-L / 2 + L * t, half(t) * (f1 + 0.02))]), fill=mix(c, "#FFFFFF" if q < 0 else "#0E1226", abs(q))))
        E = lambda R: polygon([T(L / 2 + R * 0.35 * math.cos(z), R * math.sin(z)) for z in (TAU * i / 40 for i in range(40))])
        doc.add("Horn", Shape(E(half(1)), fill=mix(third, "#FFFFFF", 0.25)))
        doc.add("Horn", Shape(E(half(1) * 0.86), fill=mix(third, "#0E1226", 0.6)))
        doc.add("Horn", Shape(polygon([T(-L / 2 - 0.03, -0.035), T(-L / 2 + 0.02, -0.022), T(-L / 2 + 0.02, 0.022), T(-L / 2 - 0.03, 0.035)]), fill="#2A3040"))

    def cap(x, y, s):
        dome = [(x + s * (0.3 * math.cos(math.pi + math.pi * i / 40)) - s * 0.06, y + s * 0.1 + s * 0.36 * math.sin(math.pi + math.pi * i / 40)) for i in range(41)]
        p = polygon(dome + [(x + s * 0.24, y + s * 0.14), (x - s * 0.36, y + s * 0.14)])
        brim = smooth_closed([(x - s * 0.06, y + s * 0.06), (x + s * 0.2, y + s * 0.03), (x + s * 0.41, y + s * 0.11), (x + s * 0.5, y + s * 0.22), (x + s * 0.4, y + s * 0.25), (x + s * 0.18, y + s * 0.2), (x - s * 0.08, y + s * 0.17)])
        doc.add("Cap", Shape(p, fill=strong))
        cx, by, tp = x - s * 0.06, y + s * 0.14, y - s * 0.26
        for f0, f1, c in ((-1, -0.55, mix(strong, "#0E1226", 0.22)), (0.5, 1, mix(strong, "#FFFFFF", 0.12))):
            rr = lambda f: [(cx + s * 0.3 * f * math.sin(math.pi / 2 * t), tp + (by - tp) * (1 - math.cos(math.pi / 2 * t))) for t in (i / 20 for i in range(21))]
            for z in clipshape.clip([Shape(polygon(rr(f0) + rr(f1)[::-1]), fill=c)], p):
                doc.add("Cap", Shape(z.path, fill=c, evenodd=True))
        doc.add("Cap", Shape(brim, fill=other))
        doc.add("Cap", Shape(smooth_closed([(x + s * 0.0, y + s * 0.165), (x + s * 0.25, y + s * 0.17), (x + s * 0.49, y + s * 0.225), (x + s * 0.4, y + s * 0.25), (x + s * 0.18, y + s * 0.2)]), fill=mix(other, "#0E1226", 0.3)))
        doc.add("Cap", Shape(ellipse(cx, tp + s * 0.004, s * 0.03, s * 0.016), fill=other))
        w = s * 0.17
        doc.add("Cap", Shape(rect(cx - w * 0.36, y - s * 0.07, w * 1.12, w * r + w * 0.12), fill="#FFFFFF"))
        painted("Cap", rect(cx - w * 0.3, y - s * 0.07 + w * 0.06, w, w * r), cx - w * 0.3, y - s * 0.07 + w * 0.06, w, w * r)

    def waver(x, y, s):
        k = s * 0.6
        side = 1
        _set(doc, "Hand flag", staffed(code, math.radians(14), side, L=1.42, phase=v(0, TAU), waves=1.2, t=0.018, size=k / W), x - s * 0.36, y + s * 0.44, k)

    def drum(x, y, s):
        w, h = s * 0.36, s * 0.34
        body = polygon([(x - w, y - h / 2), (x + w, y - h / 2)] + [(x + w * math.cos(z), y + h / 2 + s * 0.11 * math.sin(z)) for z in (math.pi * i / 30 for i in range(31))])
        painted("Drum", body, x - w, y - h / 2, 2 * w, h + s * 0.12)
        shade("Drum", body, rect(x + w * 0.5, y - h, w, h * 3), 0.25, x - w, y - h / 2, 2 * w, h + s * 0.12)
        shade("Drum", body, rect(x - w, y - h, w * 0.35, h * 3), 0.14, x - w, y - h / 2, 2 * w, h + s * 0.12)
        for i in range(9):                                                    # the ropes
            z = math.pi * (i + 0.5) / 9
            a = (x + w * math.cos(z), y - h / 2 + s * 0.11 * math.sin(z))
            for d in (-1, 1):
                z2 = z + d * math.pi / 18
                doc.add("Drum", Shape(polygon([a, (x + w * math.cos(z2), y + h / 2 + s * 0.11 * math.sin(z2))], closed=False), stroke="#F4EFE2", width=s * 0.009))
        for yy, c in ((y + h / 2, strong), (y - h / 2, strong)):
            band = [(x + w * 1.03 * math.cos(z), yy + s * 0.115 * math.sin(z)) for z in (math.pi * i / 30 for i in range(31))]
            doc.add("Drum", Shape(polygon([(a, b - s * 0.025) for a, b in band] + [(a, b + s * 0.025) for a, b in band[::-1]]), fill=c))
            doc.add("Drum", Shape(polygon([(a, b + s * 0.008) for a, b in band] + [(a, b + s * 0.025) for a, b in band[::-1]]), fill=mix(c, "#0E1226", 0.3)))
        doc.add("Drum", Shape(ellipse(x, y - h / 2 - s * 0.012, w * 1.03, s * 0.115), fill=mix(strong, "#FFFFFF", 0.15)))
        doc.add("Drum", Shape(ellipse(x, y - h / 2 - s * 0.012, w * 0.94, s * 0.098), fill="#F6F1E4"))
        for d in (-1, 1):                                                     # sticks
            A, B = (x + d * s * 0.42, y - s * 0.44), (x - d * s * 0.02, y - h / 2 - s * 0.02)
            doc.add("Drum", Shape(polygon([A, B], closed=False), stroke="#A8743A", width=s * 0.022, cap="round"))
            doc.add("Drum", Shape(circle(*B, s * 0.024), fill="#C9935A"))

    def medal(x, y, s):
        for d in (-1, 1):
            P = [(x + d * s * 0.2, y - s * 0.44), (x + d * s * 0.06, y - s * 0.44), (x - d * s * 0.05, y - s * 0.02), (x + d * s * 0.06, y + s * 0.0)]
            for j, c in enumerate((strong, other, strong)):
                q0, q1 = j / 3, (j + 1) / 3 + 0.01
                e = lambda t: ((P[0][0] + (P[1][0] - P[0][0]) * t, P[0][1]), (P[3][0] + (P[2][0] - P[3][0]) * t, P[3][1]))
                doc.add("Medal", Shape(polygon([e(q0)[0], e(q1)[0], e(q1)[1], e(q0)[1]]), fill=mix(c, "#0E1226", 0.2 if d > 0 else 0)))
        cy = y + s * 0.18
        for i in range(12):
            doc.add("Medal", Shape(circle(x - s * 0.012 * i / 12, cy - s * 0.02 * i / 12, s * 0.23 * (1 - 0.012 * i)), fill=mix("#9A6A12", "#F3C64A", i / 11)))
        doc.add("Medal", Shape(circle(x, cy, s * 0.175), fill="#B98420"))
        doc.add("Medal", Shape(circle(x - s * 0.004, cy - s * 0.005, s * 0.168), fill="#F6D368"))
        doc.add("Medal", Shape(_star(x, cy, s * 0.125), fill="#C08C1F"))
        doc.add("Medal", Shape(_star(x - s * 0.004, cy - s * 0.006, s * 0.108), fill="#FFF0B4"))
    things = [ball, scarf, jersey, pennant, hand, horn, cap, waver, drum, medal]
    A = W / H
    nx, ny = (4, 2) if A > 1.7 else (3, 3) if A > 0.75 else (2, 4)
    if A > 0.75 and A <= 1.7 and rng.random() < 0.35:
        nx, ny = (3, 2) if A > 1.1 else (2, 2)
    rest = [t for t in things if t not in (ball, waver)]
    pick = [ball, waver] + rng.sample(rest, nx * ny - 2)
    if code in HOLY:                                                          # holy words don't belong on a ball
        pick = ([waver] + rest)[:nx * ny]
    rng.shuffle(pick)
    s = min(W * 0.95 / nx, H * 0.95 / ny)
    for i, t in enumerate(pick):
        t(W * 0.5 + (i % nx - (nx - 1) / 2) * W * 0.95 / nx, H * 0.5 + (i // nx - (ny - 1) / 2) * H * 0.95 / ny, s * 0.92)
    white = "Isolated On White" if bg == "#FFFFFF" else "Vector Set"
    title = rng.choice([f"{n} Sports Fan Set, Football, Scarf, Jersey, Pennant And Flag In National Colors {white}", f"{n} Football Supporter Accessories Collection In Flag Colors {white}"])
    return doc, _info("flag_fan_set", f"{n} fan accessories", ["fan set", "football"], _tags(code) + ["fan", "fans", "supporter", "football", "soccer", "ball", "scarf", "jersey", "pennant", "sport", "championship", "tournament", "accessories", "set", "collection", "game day"], [strong, other, third], title,
                      [f"{n} Fan Set", f"{n} Football Fan Accessories"], f"Things fans carry, in the colours of the flag of {n}.", bg=bg)


STYLES = {"flag_fireworks": "Flag and fireworks", "flag_porch": "Flag on a front porch", "flag_street": "Flags on main street", "flag_fans": "Fans with flags in a stadium", "flag_fan_set": "Sports fan set in flag colors"}
GENERATORS = {"flag_fireworks": flag_fireworks, "flag_porch": flag_porch, "flag_street": flag_street, "flag_fans": flag_fans, "flag_fan_set": flag_fan_set}
