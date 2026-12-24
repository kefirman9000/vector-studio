"""Christmas: backgrounds, winter forests, tree sets, element sets, string lights, a lettering banner, a seamless
pattern and a seamless horizontal border. Everything is drawn here (no characters, no brands): fir branches with
needles, baubles, holly, pine cones, gifts, candy canes, bells, stars, snowflakes, string lights, stockings, Santa hats
and trees in seven looks. Ideas taken from the Christmas top listings on Dreamstime and Creative Market."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, star, arc, mix, shade

# ------------------------------------------------------------------ colour schemes
SCHEMES = {
    "classic": dict(bg="#FBF6EC", red="#C8102E", green="#1F6B3A", dark="#0F3D24", gold="#D4A84B", white="#FFFFFF", ink="#0F3D24",
                    extra=["#C8102E", "#D4A84B", "#1F6B3A", "#E8E1D3"]),
    "red": dict(bg="#B3122B", red="#E8283F", green="#1F6B3A", dark="#0F3D24", gold="#F1C66B", white="#FFFFFF", ink="#FFFFFF",
                extra=["#F1C66B", "#FFFFFF", "#1F6B3A", "#7A0A1C"]),
    "navy": dict(bg="#0E2240", red="#C8102E", green="#2E7D5B", dark="#0A1A30", gold="#D9B25F", white="#F5F1E6", ink="#F5F1E6",
                 extra=["#D9B25F", "#F5F1E6", "#C8102E", "#6C8EBF"]),
    "green": dict(bg="#123D2B", red="#D7263D", green="#2F8F5B", dark="#0B2A1D", gold="#E2B857", white="#FFFFFF", ink="#FFFFFF",
                  extra=["#E2B857", "#D7263D", "#FFFFFF", "#7FB685"]),
    "pastel": dict(bg="#F6EFE8", red="#D98A8F", green="#8DAA91", dark="#4E6E58", gold="#C9A66B", white="#FFFFFF", ink="#4E6E58",
                   extra=["#E8B4B8", "#8DAA91", "#C9A66B", "#A7C4D9"]),
    "winter": dict(bg="#DCE9F5", red="#C8102E", green="#2F6F73", dark="#1B3A6B", gold="#C9A66B", white="#FFFFFF", ink="#1B3A6B",
                   extra=["#1B3A6B", "#6C9BD2", "#FFFFFF", "#C9A66B"]),
    "white": dict(bg="#FFFFFF", red="#C8102E", green="#1F6B3A", dark="#0F3D24", gold="#D4A84B", white="#FFFFFF", ink="#0F3D24",
                  extra=["#C8102E", "#D4A84B", "#1F6B3A", "#2E5E8C"]),
    # 1.134: more schemes
    "burgundy": dict(bg="#4A0E1C", red="#C8102E", green="#2F6F4F", dark="#2B0710", gold="#E2B857", white="#FBF3E6", ink="#FBF3E6",
                     extra=["#E2B857", "#FBF3E6", "#7FA88A", "#D98E8E"]),
    "midnight": dict(bg="#0F2A33", red="#D7263D", green="#3C8D7A", dark="#081A20", gold="#E0B65A", white="#F4F1EA", ink="#F4F1EA",
                     extra=["#E0B65A", "#F4F1EA", "#D7263D", "#8FB8C9"]),
    "nordic": dict(bg="#F4F2EE", red="#B3202A", green="#4F6F5A", dark="#2B2B2B", gold="#BFA06A", white="#FFFFFF", ink="#2B2B2B",
                   extra=["#B3202A", "#2B2B2B", "#BFA06A", "#C8CED3"]),
    "blush": dict(bg="#FBF1EE", red="#D98E8E", green="#8DAA91", dark="#5A3A3A", gold="#C9A227", white="#FFFFFF", ink="#5A3A3A",
                  extra=["#E8B4B0", "#C9A227", "#8DAA91", "#F3D6C6"]),
}
# _scheme() with no list picks from every scheme; these are the light and the dark ones, for styles that need one kind
LIGHT_SCHEMES = ["classic", "pastel", "winter", "white", "nordic", "blush"]
DARK_SCHEMES = ["red", "navy", "green", "burgundy", "midnight"]


def _scheme(rng, keys=None):
    k = rng.choice(keys or list(SCHEMES))
    return k, dict(SCHEMES[k])


def _rot(pts, x, y, s, a=0.0):
    ca, sa = math.cos(a), math.sin(a)
    return [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]


def _poly(pts, col):
    return Shape(polygon(pts), fill=col)


def _smooth(pts, col, t=0.5):
    return Shape(smooth_closed(pts, t), fill=col)


def _line(pts, col, w, cap="round"):
    return Shape(polygon(pts, closed=False), stroke=col, width=w, cap=cap, join="round")


# ------------------------------------------------------------------ motifs (each returns a list of Shapes)
def fir_branch(rng, x, y, L, a, P, needles=True, twigs=True):
    """A fir branch from (x, y) pointing at angle a, with needles on both sides and a couple of side twigs."""
    out = []
    bend = rng.uniform(-0.18, 0.18)

    def stem(x0, y0, L0, a0, depth):
        pts = []
        n = 26
        for i in range(n + 1):
            t = i / n
            ang = a0 + bend * t
            pts.append((x0 + math.cos(ang) * L0 * t, y0 + math.sin(ang) * L0 * t))
        out.append(_line(pts, shade(P["dark"], -0.2), L0 * 0.018))
        if needles:
            cols = [P["green"], P["dark"], shade(P["green"], 0.15)]
            for i in range(2, n + 1):
                t = i / n
                px, py = pts[i]
                ang = a0 + bend * t
                ln = L0 * 0.13 * (1.0 - 0.55 * t) * (1.0 if depth == 0 else 0.8)
                for s in (-1, 1):
                    na = ang + s * rng.uniform(0.75, 1.05)
                    out.append(_line([(px, py), (px + math.cos(na) * ln, py + math.sin(na) * ln)], cols[(i + (s > 0)) % 3],
                                     L0 * 0.016, "round"))
        if twigs and depth == 0:
            for t in (0.35, 0.6):
                px, py = pts[int(t * n)]
                s = rng.choice((-1, 1))
                stem(px, py, L0 * 0.42, a0 + bend * t + s * 0.55, 1)
    stem(x, y, L, a, 0)
    return out


def bauble(rng, x, y, r, col, P, deco=None, hang=0.0):
    out = []
    cap_h = r * 0.24
    if hang > 0:
        out.append(_line([(x, y - r - cap_h - r * 0.18 - hang), (x, y - r - cap_h - r * 0.05)], P["gold"], r * 0.04))
    out.append(Shape(circle(x, y - r - cap_h - r * 0.06, r * 0.12), stroke=P["gold"], width=r * 0.045))
    out.append(Shape(rounded_rect(x - r * 0.24, y - r - cap_h * 0.85, r * 0.48, cap_h, r * 0.05), fill=P["gold"]))
    out.append(Shape(circle(x, y, r), fill=col))
    deco = deco or rng.choice(["plain", "band", "dots", "zigzag", "star", "stripes"])
    light = shade(col, 0.35) if col not in (P["white"], "#FFFFFF") else P["gold"]
    from .clipshape import clip
    body = circle(x, y, r)
    parts = []
    if deco == "band":
        parts = [Shape(rect(x - r, y - r * 0.16, 2 * r, r * 0.32), fill=P["gold"] if col != P["gold"] else P["white"])]
    elif deco == "dots":
        for k in range(-2, 3):
            parts.append(Shape(circle(x + k * r * 0.42, y + (k % 2) * r * 0.3 - r * 0.12, r * 0.09), fill=light))
    elif deco == "zigzag":
        zz = [(x - r + i * r * 0.25, y + (r * 0.12 if i % 2 else -r * 0.12)) for i in range(9)]
        parts = [_line(zz, light, r * 0.09, "butt"), _line([(px, py + r * 0.4) for px, py in zz], light, r * 0.06, "butt")]
    elif deco == "star":
        parts = [Shape(star(x, y + r * 0.05, r * 0.42, r * 0.18, 5), fill=light)]
    elif deco == "stripes":
        for k in range(-3, 4):
            parts.append(_line([(x + k * r * 0.34 - r, y + r), (x + k * r * 0.34 + r, y - r)], light, r * 0.1, "butt"))
    for p in parts:
        out += clip([p], body)
    out.append(Shape(ellipse(x - r * 0.38, y - r * 0.4, r * 0.2, r * 0.12).rotate(-0.7, x - r * 0.38, y - r * 0.4), fill=shade(col, 0.55)))
    return out


def holly(rng, x, y, s, a, P):
    out = []
    for side in (-1, 1):
        ang = a + side * 0.62
        pts = []
        for i in range(0, 13):
            u = i / 12
            w = 0.3 * math.sin(math.pi * u) ** 0.7 * (1.18 if i % 3 == 0 and 0 < i < 12 else 0.86)
            pts.append((u, w))
        pts += [(u, -w) for u, w in reversed(pts[1:-1])]
        leaf = _rot(pts, x, y, s, ang)
        out.append(_poly(leaf, P["green"] if side < 0 else P["dark"]))
        out.append(_line(_rot([(0.05, 0), (0.85, 0)], x, y, s, ang), shade(P["green"], 0.35), s * 0.025))
    for dx, dy in ((0, 0), (-0.13, 0.12), (0.13, 0.12)):
        bx, by = _rot([(dx - 0.05, dy)], x, y, s, a)[0]
        out.append(Shape(circle(bx, by, s * 0.11), fill=P["red"]))
        out.append(Shape(circle(bx - s * 0.035, by - s * 0.035, s * 0.03), fill=shade(P["red"], 0.5)))
    return out


def pine_cone(rng, x, y, s, a, P):
    out = []
    brown, dark = "#8A5A35", "#5C3A21"
    out.append(Shape(ellipse(x, y, s * 0.42, s * 0.62).rotate(a, x, y), fill=dark))
    for row in range(7):
        t = row / 6
        ry = -0.5 + t * 1.0
        hw = 0.38 * math.sin(math.pi * (0.1 + 0.85 * t)) + 0.05
        n = 3 if row in (0, 6) else 4
        for k in range(n):
            px = -hw + (k + 0.5) * 2 * hw / n
            sc = [(px - 0.12, ry - 0.06), (px + 0.12, ry - 0.06), (px + 0.1, ry + 0.06), (px, ry + 0.13), (px - 0.1, ry + 0.06)]
            out.append(_smooth(_rot(sc, x, y, s, a), brown if (row + k) % 2 else shade(brown, 0.12), 0.4))
    out.append(_line(_rot([(0, -0.62), (0, -0.78)], x, y, s, a), dark, s * 0.06))
    return out


def gift(rng, x, y, s, col, rib, P):
    out = []
    w, h = s * 1.7, s * 1.3
    out.append(Shape(rect(x - w / 2, y - h / 2, w, h), fill=col))
    out.append(Shape(rect(x - w / 2 - s * 0.08, y - h / 2 - s * 0.3, w + s * 0.16, s * 0.34), fill=shade(col, 0.12)))
    out.append(Shape(rect(x - s * 0.12, y - h / 2 - s * 0.3, s * 0.24, h + s * 0.3), fill=rib))
    if rng.random() < 0.5:
        out.append(Shape(rect(x - w / 2, y - s * 0.08, w, s * 0.16), fill=rib))
    by = y - h / 2 - s * 0.32
    for sd in (-1, 1):
        out.append(Shape(ellipse(x + sd * s * 0.28, by - s * 0.14, s * 0.3, s * 0.16).rotate(sd * 0.5, x + sd * s * 0.28, by - s * 0.14),
                         stroke=rib, width=s * 0.1))
    out.append(Shape(circle(x, by, s * 0.11), fill=rib))
    return out


def candy_cane(rng, x, y, s, a, P):
    pts = [(0.25, 1.0 - i * 0.1) for i in range(13)]
    pts += [(math.cos(t) * 0.25, -0.2 - math.sin(t) * 0.25) for t in [math.pi * i / 14 for i in range(1, 15)]]
    pts.append((-0.25, -0.05))
    pts = _rot([(px, py - 0.2) for px, py in pts], x, y, s, a)
    w = s * 0.16
    out = [_line(pts, shade(P["red"], -0.35), w * 1.18), _line(pts, "#FFFFFF", w)]
    acc, on = 0.0, False
    seg = [pts[0]]
    step = w * 0.9
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        d = math.hypot(x1 - x0, y1 - y0)
        k = 0
        while acc + d - k >= step:
            f = (step - acc + k) / d
            px, py = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            seg.append((px, py))
            if on:
                out.append(_line(seg, P["red"], w, "butt"))
            on = not on
            seg = [(px, py)]
            k += step - acc
            acc = 0.0
        acc += d - k
        seg.append((x1, y1))
    if on and len(seg) > 1:
        out.append(_line(seg, P["red"], w, "butt"))
    return out


def bell(rng, x, y, s, col, P):
    pts = [(0, -0.75), (0.22, -0.68), (0.32, -0.4), (0.38, 0.05), (0.5, 0.35), (0.62, 0.45), (-0.62, 0.45), (-0.5, 0.35), (-0.38, 0.05),
           (-0.32, -0.4), (-0.22, -0.68)]
    out = [Shape(circle(x, y + s * 0.5, s * 0.13), fill=shade(col, -0.3)), _smooth(_rot(pts, x, y, s), col, 0.4)]
    out.append(Shape(rounded_rect(x - s * 0.64, y + s * 0.38, s * 1.28, s * 0.12, s * 0.06), fill=shade(col, -0.18)))
    out.append(Shape(ellipse(x - s * 0.16, y - s * 0.2, s * 0.06, s * 0.22).rotate(0.15, x - s * 0.16, y - s * 0.2), fill=shade(col, 0.45)))
    out += holly(rng, x, y - s * 0.78, s * 0.45, -math.pi / 2, P)
    return out


def star5(x, y, s, col):
    return [Shape(star(x, y, s, s * 0.45, 5), fill=col)]


def sparkle(x, y, s, col):
    pts = []
    for i in range(8):
        a = -math.pi / 2 + math.pi / 4 * i
        r = s if i % 2 == 0 else s * 0.22
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    return [_poly(pts, col)]


def snowflake(x, y, s, col, w=None, rot=0.0):
    out = []
    w = w or s * 0.09
    for k in range(6):
        a = rot + math.pi / 3 * k
        ex, ey = math.cos(a) * s, math.sin(a) * s
        out.append(_line([(x, y), (x + ex, y + ey)], col, w))
        for f, L in ((0.5, 0.32), (0.75, 0.22)):
            bx, by = x + ex * f, y + ey * f
            for sd in (-1, 1):
                b = a + sd * 0.8
                out.append(_line([(bx, by), (bx + math.cos(b) * s * L, by + math.sin(b) * s * L)], col, w * 0.85))
    return out


def light_string(pts, P, bulb, cols, glow_bg=None):
    """A wire through pts with a bulb hanging every so often; glow rings when a dark background is given."""
    out = [Shape(smooth_open(pts), stroke="#2B2B2B" if not glow_bg else shade(glow_bg, -0.4), width=bulb * 0.12)]
    dense = []
    for i in range(len(pts) - 1):
        for k in range(10):
            t = k / 10
            dense.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t))
    dense.append(pts[-1])
    acc, nxt, ci = 0.0, bulb * 1.2, 0
    for i in range(1, len(dense)):
        acc += math.hypot(dense[i][0] - dense[i - 1][0], dense[i][1] - dense[i - 1][1])
        if acc >= nxt:
            x, y = dense[i]
            col = cols[ci % len(cols)]
            ang = (0.35 if ci % 2 else -0.35)
            if glow_bg:
                out.append(Shape(circle(x + math.sin(-ang) * bulb * 0.9, y + bulb * 0.9, bulb * 1.25), fill=mix(col, glow_bg, 0.75)))
            body = [(0, 0.25), (0.33, 0.55), (0.36, 0.95), (0, 1.45), (-0.36, 0.95), (-0.33, 0.55)]
            out.append(_smooth(_rot(body, x, y, bulb, ang), col, 0.5))
            out.append(_poly(_rot([(-0.22, 0.0), (0.22, 0.0), (0.22, 0.36), (-0.22, 0.36)], x, y, bulb, ang), "#3A3A3A"))
            out.append(Shape(ellipse(*_rot([(-0.12, 0.85)], x, y, bulb, ang)[0], bulb * 0.07, bulb * 0.18), fill=shade(col, 0.6)))
            ci += 1
            nxt = acc + bulb * 2.4
    return out


def santa_hat(rng, x, y, s, P):
    body = [(-0.85, 0.35), (-0.6, -0.2), (-0.1, -0.62), (0.45, -0.75), (0.95, -0.35), (1.0, 0.05), (0.72, -0.25), (0.45, -0.2),
            (0.6, 0.1), (0.8, 0.35)]
    out = [_smooth(_rot(body, x, y, s), P["red"], 0.45)]
    out.append(Shape(rounded_rect(x - s * 0.98, y + s * 0.25, s * 1.96, s * 0.38, s * 0.19), fill="#FFFFFF"))
    out.append(Shape(circle(x + s * 1.0, y + s * 0.1, s * 0.2), fill="#FFFFFF"))
    out.append(Shape(rounded_rect(x - s * 0.98, y + s * 0.25, s * 1.96, s * 0.38, s * 0.19), stroke="#E0E0E0", width=s * 0.03))
    return out


def stocking(rng, x, y, s, col, P):
    body = [(-0.35, -0.55), (0.25, -0.55), (0.25, 0.25), (0.55, 0.4), (0.62, 0.62), (0.4, 0.8), (-0.05, 0.75), (-0.35, 0.45)]
    out = [_smooth(_rot(body, x, y, s), col, 0.3)]
    out.append(_smooth(_rot([(0.3, 0.42), (0.6, 0.48), (0.62, 0.66), (0.42, 0.78), (0.3, 0.72)], x, y, s), "#FFFFFF", 0.4))
    out.append(Shape(rounded_rect(x - s * 0.45, y - s * 0.8, s * 0.82, s * 0.32, s * 0.08), fill="#FFFFFF"))
    out.append(Shape(rounded_rect(x - s * 0.45, y - s * 0.8, s * 0.82, s * 0.32, s * 0.08), stroke="#E0E0E0", width=s * 0.03))
    return out


# ------------------------------------------------------------------ trees
def tree(rng, x, base, h, P, look=None, deco=True):
    """A Christmas tree standing on (x, base), h tall, in one of seven looks."""
    look = look or rng.choice(["layered", "scallop", "swirl", "stars", "dots", "lowpoly", "lineart", "round"])
    out = []
    w = h * 0.36
    top = base - h
    gold = P["gold"]
    trunk_h = h * 0.08
    tb = base - trunk_h
    if look not in ("swirl", "lineart", "stars"):
        out.append(Shape(rect(x - h * 0.045, tb - h * 0.02, h * 0.09, trunk_h + h * 0.02), fill="#6B4226"))
    if look == "layered":
        tiers = rng.choice([3, 4])
        for i in range(tiers):
            t0 = i / tiers
            ty = top + (tb - top) * (t0 * 0.85)
            by = top + (tb - top) * min(1.0, (t0 + 1.0 / tiers) * 0.85 + 0.15)
            hw = w * (0.45 + 0.55 * (i + 1) / tiers)
            col = P["green"] if i % 2 == 0 else shade(P["green"], -0.12)
            out.append(_poly([(x, ty - h * 0.02), (x + hw, by), (x - hw, by)], col))
    elif look == "scallop":
        tiers = 4
        for i in range(tiers):
            ty = top + (tb - top) * (i / tiers) * 0.8
            by = top + (tb - top) * ((i + 1) / tiers)
            hw = w * (0.35 + 0.65 * (i + 1) / tiers)
            pts = [(x, ty)]
            n = 4 + i
            for k in range(n + 1):
                px = x + hw - 2 * hw * k / n
                pts.append((px, by))
                if k < n:
                    pts.append((px - hw / n, by + h * 0.035))
            out.append(_poly(pts, shade(P["green"], -0.08 * (i % 2))))
    elif look == "swirl":
        pts = []
        N = 220
        turns = rng.choice([4, 5, 6])
        for i in range(N + 1):
            t = i / N
            yy = tb - (tb - top - h * 0.05) * t
            pts.append((x + math.sin(t * turns * math.tau) * w * (1 - t) * 0.95, yy))
        out.append(Shape(smooth_open(pts), stroke=rng.choice([P["green"], gold, P["red"]]), width=h * 0.018))
    elif look == "stars":
        rows = 7
        for r in range(rows):
            t = (r + 0.5) / rows
            yy = top + h * 0.12 + (tb - top - h * 0.12) * t
            n = r + 1
            for k in range(n):
                xx = x + (k - (n - 1) / 2) * w * 0.3
                out += star5(xx, yy, h * 0.045 * rng.uniform(0.8, 1.15), rng.choice([gold, P["green"], P["red"], shade(gold, 0.3)]))
    elif look == "dots":
        out.append(_poly([(x, top), (x + w, tb), (x - w, tb)], P["green"]))
    elif look == "lowpoly":
        rows = 5
        for r in range(rows):
            y0 = top + (tb - top) * r / rows
            y1 = top + (tb - top) * (r + 1) / rows
            hw0, hw1 = w * r / rows, w * (r + 1) / rows
            n = r + 1
            for k in range(n):
                xa0 = x - hw0 + 2 * hw0 * k / max(n - 1, 1) if n > 1 else x
                xb0 = x - hw1 + 2 * hw1 * k / n
                xb1 = x - hw1 + 2 * hw1 * (k + 1) / n
                out.append(_poly([(xa0, y0), (xb0, y1), (xb1, y1)], shade(P["green"], rng.uniform(-0.25, 0.2))))
                if k < n - 1:
                    xa1 = x - hw0 + 2 * hw0 * (k + 1) / max(n - 1, 1)
                    out.append(_poly([(xa0, y0), (xa1, y0), (xb1, y1)], shade(P["green"], rng.uniform(-0.3, 0.1))))
    elif look == "lineart":
        col = P["ink"] if P["ink"] != P["bg"] else P["green"]
        for i in range(5):
            t = (i + 1) / 5
            yy = top + (tb - top) * t
            hw = w * t
            out.append(Shape(smooth_open([(x - hw, yy), (x - hw * 0.5, yy - h * 0.02), (x, yy - h * 0.08 - h * 0.02 * i / 5),
                                          (x + hw * 0.5, yy - h * 0.02), (x + hw, yy)]), stroke=col, width=h * 0.014))
        out.append(_line([(x, top + h * 0.06), (x, base)], col, h * 0.014))
    else:   # round
        pts = [(x, top), (x + w * 0.55, top + h * 0.35), (x + w * 0.85, tb - h * 0.12), (x + w * 0.5, tb), (x - w * 0.5, tb),
               (x - w * 0.85, tb - h * 0.12), (x - w * 0.55, top + h * 0.35)]
        out.append(_smooth(pts, P["green"], 0.45))
    if deco and look in ("layered", "scallop", "dots", "lowpoly", "round"):
        cols = [P["red"], gold, "#FFFFFF", P["extra"][3]]
        n = rng.randint(7, 13)
        for _ in range(n):
            t = rng.uniform(0.18, 0.95)
            yy = top + (tb - top) * t
            xx = x + rng.uniform(-0.8, 0.8) * w * t * 0.92
            out.append(Shape(circle(xx, yy, h * rng.uniform(0.02, 0.032)), fill=rng.choice(cols)))
        if look in ("layered", "dots") and rng.random() < 0.6:          # a garland across
            for t0 in (0.35, 0.6, 0.85):
                y0 = top + (tb - top) * t0
                hw = w * t0
                out.append(Shape(smooth_open([(x - hw * 0.85, y0 - h * 0.04), (x, y0 + h * 0.03), (x + hw * 0.85, y0 - h * 0.06)]),
                                 stroke=gold, width=h * 0.01))
    out += star5(x, top - h * 0.01, h * 0.07, gold)
    return out


# ------------------------------------------------------------------ helpers
def _snowfall(rng, doc, W, H, col, n, layer="Snow", top_bias=0.0):
    for _ in range(n):
        x = rng.uniform(0, W)
        y = H * (rng.random() ** (1 + top_bias))
        r = min(W, H) * rng.uniform(0.002, 0.007)
        if rng.random() < 0.18:
            for s in snowflake(x, y, r * 3.2, col, rot=rng.uniform(0, 1)):
                doc.add(layer, s)
        else:
            doc.add(layer, Shape(circle(x, y, r), fill=col))


def _text(doc, layer, s, cx, cy, cap, maxw, col, font):
    from . import fonts
    shapes, w, cap_used, _t = fonts.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for g in shapes:
        doc.add(layer, g)
    return w, cap_used


GREETINGS = ["Merry Christmas", "Happy Holidays", "Season's Greetings", "Merry Christmas and Happy New Year", "Joy to the World",
             "Happy New Year"]
SCRIPT_FONTS = ["great_vibes", "dancing_script", "pacifico", "lobster", "kaushan", "shrikhand"]


def _font(rng, kinds):
    from . import fonts
    have = [k for k in kinds if k in getattr(fonts, "FONTS", {})] or [k for k in kinds if _has_font(k)]
    return rng.choice(have or ["montserrat_bold"])


def _has_font(k):
    from . import fonts
    try:
        fonts.text(k, "A", 0, 0, 10, None, "#000000")
        return True
    except Exception:
        return False


def _info(style, subject, motifs, tags, colors, bg, key, title, short, desc, kind="background"):
    return {"kind": kind, "style": style, "subject": subject, "motifs": motifs, "season": "christmas",
            "tags": tags + ["christmas", "xmas", "holiday", "winter", "festive", "december", "celebration", "new year", "season"],
            "colors": colors, "bg": bg, "size_class": "large_digital",
            "title_parts": (title, short, desc), "must": ["christmas", motifs[0]], "generic_key": key}


# ------------------------------------------------------------------ backgrounds
def baubles_bg(rng, W, H, pal):
    sk, P = _scheme(rng, ["red", "navy", "green", "classic", "pastel", "winter"])
    doc = Doc(W, H, P["bg"])
    m = min(W, H)
    # fir branches along the top edge
    for i in range(int(W / (m * 0.16)) + 2):
        x = i * m * 0.16 + rng.uniform(-m * 0.04, m * 0.04)
        for s in fir_branch(rng, x, -m * 0.02, m * rng.uniform(0.18, 0.28), math.pi / 2 + rng.uniform(-0.7, 0.7), P):
            doc.add("Branches", s)
    cols = [P["red"], P["gold"], P["white"], P["extra"][3]]
    n = rng.randint(5, 9)
    xs = [(i + 0.5 + rng.uniform(-0.18, 0.18)) / n * 0.92 + 0.04 for i in range(n)]
    for i, fx in enumerate(xs):
        r = min(m * rng.uniform(0.05, 0.085), W * 0.92 / n * 0.36)
        y = m * (0.2 + 0.2 * ((i * 7) % 3) / 2 + rng.uniform(-0.03, 0.03))
        for s in bauble(rng, W * fx, y, r, cols[i % len(cols)], P, hang=y - r * 1.4):
            doc.add("Baubles", s)
    for _ in range(rng.randint(14, 28)):
        x, y = rng.uniform(0, W), rng.uniform(m * 0.1, H)
        for s in (sparkle(x, y, m * rng.uniform(0.008, 0.02), P["gold"]) if rng.random() < 0.5 else
                  snowflake(x, y, m * rng.uniform(0.01, 0.022), shade(P["bg"], 0.35) if sk != "pastel" else P["white"])):
            doc.add("Sparkles", s)
    words = rng.random() < 0.45
    if words:
        _text(doc, "Words", rng.choice(GREETINGS[:3]), W / 2, H * 0.74, m * 0.09, W * 0.7, P["ink"] if sk in ("classic", "pastel", "winter") else P["white"],
              _font(rng, SCRIPT_FONTS))
    title = (f"Christmas Background with Hanging Baubles and Fir Branches, {sk.title()} Holiday Banner" +
             (" with Merry Christmas Text" if words else " with Copy Space"))
    return doc, _info("baubles_bg", "Christmas Baubles Background", ["christmas baubles", "fir branches", "ornaments"],
                      ["baubles", "balls", "ornaments", "fir branches", "decoration", "background", "banner", "card", "copy space"],
                      [P["bg"], P["red"], P["gold"]], P["bg"], "background", title, ["Christmas Baubles Background", "Christmas Background"],
                      "Christmas background with hanging baubles under fir branches and space for text.")


def snow_border_bg(rng, W, H, pal):
    sk, P = _scheme(rng, ["red", "navy", "green", "red", "navy", "burgundy", "midnight"])
    if rng.random() < 0.25:
        sk, P["bg"] = "blue", "#1E4D8C"
    doc = Doc(W, H, P["bg"])
    m = min(W, H)
    edge = rng.choice(["top", "bottom", "both"])
    flake_col = "#FFFFFF"
    for _ in range(int(220 * W * H / (5600 * 3150))):
        x = rng.uniform(-m * 0.05, W + m * 0.05)
        d = rng.random() ** 2.2 * H * 0.42
        ys = []
        if edge in ("top", "both"):
            ys.append(d)
        if edge in ("bottom", "both"):
            ys.append(H - d)
        for y in ys:
            r = m * (0.012 + 0.05 * (1 - d / (H * 0.42)) ** 2 * rng.uniform(0.3, 1.0))
            if rng.random() < 0.55:
                for s in snowflake(x, y, r, flake_col, rot=rng.uniform(0, 1)):
                    doc.add("Snowflakes", s)
            else:
                doc.add("Snow", Shape(circle(x, y, r * 0.18), fill=flake_col))
    title = f"Abstract Christmas Snowflake Border Background, {sk.title()} Backdrop with White Snowflakes and Copy Space"
    return doc, _info("snow_border_bg", "Christmas Snowflake Border Background", ["snowflakes", "snowflake border", "snowfall"],
                      ["snowflakes", "snow", "border", "frame", "winter background", "copy space", "seasonal", "cold"],
                      [P["bg"], flake_col], P["bg"], "background", title, ["Christmas Snowflake Border", "Snowflake Background"],
                      "Christmas background with a border of white snowflakes and space for text.")


def gold_glitter_bg(rng, W, H, pal):
    bgc = rng.choice(["#0B1A33", "#0E2A1E", "#5A0B16", "#111111", "#1B1036"])
    P = dict(SCHEMES["navy"], bg=bgc)
    doc = Doc(W, H, bgc)
    m = min(W, H)
    gold = rng.choice(["#E3BC64", "#F1D08A", "#D9A441"])
    # bokeh
    for _ in range(rng.randint(30, 50)):
        r = m * rng.uniform(0.015, 0.07)
        doc.add("Bokeh", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), r), fill=mix(gold, bgc, rng.uniform(0.86, 0.94))))
    # glitter wave
    amp, ph = H * rng.uniform(0.12, 0.2), rng.uniform(0, math.tau)
    cy = H * rng.uniform(0.45, 0.6)
    for _ in range(int(1600 * W / 5600)):
        t = rng.random()
        x = t * W
        spread = (rng.random() - 0.5) * H * 0.22 * (1 - abs(t - 0.5))
        y = cy + math.sin(t * math.pi * 1.6 + ph) * amp + spread * (rng.random() ** 1.5) * 2
        r = m * 0.0035 * (rng.random() ** 2 * 3 + 0.4)
        doc.add("Glitter", Shape(circle(x, y, r), fill=rng.choice([gold, shade(gold, 0.4), shade(gold, -0.2), "#FFFFFF"])))
    for _ in range(rng.randint(10, 18)):
        t = rng.random()
        x, y = t * W, cy + math.sin(t * math.pi * 1.6 + ph) * amp + rng.uniform(-1, 1) * H * 0.08
        for s in sparkle(x, y, m * rng.uniform(0.012, 0.035), shade(gold, 0.5)):
            doc.add("Sparkles", s)
    title = "Golden Glitter Light and Star Wave, Christmas Banner with Glowing Particles and Gold Bokeh, Luxury New Year Background"
    return doc, _info("gold_glitter_bg", "Gold Glitter Christmas Background", ["gold glitter", "bokeh", "sparkles"],
                      ["gold", "glitter", "bokeh", "sparkle", "light", "luxury", "magic", "glow", "particles", "banner", "wave"],
                      [bgc, gold], bgc, "background", title, ["Gold Glitter Christmas Background", "Golden Sparkle Background"],
                      "Golden glitter wave with sparkles and bokeh lights on a dark festive background.")


def branch_frame_bg(rng, W, H, pal):
    sk, P = _scheme(rng, ["white", "classic", "pastel", "winter", "nordic", "blush"])
    doc = Doc(W, H, P["bg"])
    m = min(W, H)
    layout = rng.choice(["corners", "top_bottom", "left_right"])
    spots = {"corners": [(0, 0, 0.6), (W, 0, math.pi - 0.6), (0, H, -0.6), (W, H, math.pi + 0.6)],
             "top_bottom": [(W * f, 0, math.pi / 2) for f in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)] + [(W * f, H, -math.pi / 2) for f in (0.1, 0.3, 0.5, 0.7, 0.9)],
             "left_right": [(0, H * f, 0) for f in (0.0, 0.25, 0.5, 0.75, 1.0)] + [(W, H * f, math.pi) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]}[layout]
    for (x, y, a) in spots:
        for k in range(7 if layout == "corners" else 5):
            for s in fir_branch(rng, x, y, m * rng.uniform(0.3, 0.46) * (1 if layout == "corners" else 0.8), a + rng.uniform(-0.8, 0.8), P):
                doc.add("Branches", s)
    for (x, y, a) in spots:
        fx, fy = x + math.cos(a) * m * 0.14, y + math.sin(a) * m * 0.14
        for s in holly(rng, fx, fy, m * 0.07, a + rng.uniform(-1, 1), P):
            doc.add("Holly", s)
        if rng.random() < 0.7:
            for s in pine_cone(rng, fx + m * 0.05, fy + m * 0.04, m * 0.06, a + 0.8, P):
                doc.add("Cones", s)
        if rng.random() < 0.7:
            for s in bauble(rng, fx - m * 0.04, fy + m * 0.07, m * 0.035, rng.choice([P["red"], P["gold"]]), P):
                doc.add("Baubles", s)
    words = rng.random() < 0.5
    if words:
        _text(doc, "Words", rng.choice(GREETINGS), W / 2, H / 2, m * 0.08, W * 0.55, P["ink"], _font(rng, SCRIPT_FONTS))
    title = ("Christmas Frame with Fir Branches, Holly, Pine Cones and Baubles" +
             (", Greeting Card with Merry Christmas Lettering" if words else ", Holiday Card Template with Copy Space"))
    return doc, _info("branch_frame_bg", "Christmas Fir Branch Frame", ["fir branches", "holly", "pine cones"],
                      ["frame", "border", "fir", "evergreen", "holly", "pine cone", "berries", "greeting card", "invitation", "copy space"],
                      [P["bg"], P["green"], P["red"]], P["bg"], "background", title, ["Christmas Branch Frame", "Christmas Frame"],
                      "Christmas frame of fir branches, holly, pine cones and baubles with space for text.")


def winter_forest(rng, W, H, pal):
    night = rng.random() < 0.6
    sky = rng.choice(["#0B1F3A", "#13294B", "#1C1A3A"]) if night else rng.choice(["#BFD7EA", "#D6E6F2", "#F2D7C9"])
    P = dict(SCHEMES["winter"])
    doc = Doc(W, H, sky)
    m = min(W, H)
    for i in range(5):                                       # sky bands
        doc.add("Sky", Shape(rect(0, H * (0.12 * i), W, H * 0.12 + 1), fill=mix(sky, "#FFFFFF" if not night else "#2E4A7A", i * 0.05)))
    if night:
        for _ in range(140):
            r = m * rng.uniform(0.0015, 0.004)
            doc.add("Stars", Shape(circle(rng.uniform(0, W), rng.uniform(0, H * 0.55), r), fill="#FFFFFF"))
        mx, my = W * rng.uniform(0.15, 0.85), H * rng.uniform(0.12, 0.25)
        doc.add("Moon", Shape(circle(mx, my, m * 0.11), fill=mix("#FFF6D6", sky, 0.85)))
        doc.add("Moon", Shape(circle(mx, my, m * 0.065), fill="#FFF6D6"))
    layers = 4
    for L in range(layers):
        t = L / (layers - 1)
        base = H * (0.55 + 0.13 * L)
        far = mix("#FFFFFF", sky, 0.55 - 0.5 * t) if not night else mix("#DDE8F5", sky, 0.7 - 0.6 * t)
        treec = mix(rng.choice(["#123B3A", "#0F2E2A", "#1D3557"]), sky, 0.65 - 0.6 * t)
        hill = [(0, H)] + [(W * k / 30, base + math.sin(k / 30 * math.pi * 2 * (1 + L * 0.3) + L) * H * 0.03) for k in range(31)] + [(W, H)]
        nt = int(W / (m * (0.05 + 0.03 * (3 - L))))
        for k in range(nt):
            x = rng.uniform(0, W)
            yb = base + math.sin(x / W * math.pi * 2 * (1 + L * 0.3) + L) * H * 0.03 + H * 0.01
            h = m * (0.14 + 0.26 * t) * rng.uniform(0.7, 1.3)
            w = h * 0.3
            tiers = [(x, yb - h)]
            for j in range(4):
                f = (j + 1) / 4
                tiers += [(x + w * f, yb - h + h * f * 0.92), (x + w * f * 0.45, yb - h + h * f * 0.92 - h * 0.04)]
            pts = tiers + [(x - px + x, py) for px, py in reversed(tiers[1:])]
            doc.add(f"Trees {L + 1}", _poly(pts, treec))
            # snow caps on the tiers
            for j in range(4):
                f = (j + 1) / 4
                yy = yb - h + h * f * 0.92
                doc.add(f"Trees {L + 1}", _poly([(x - w * f * 0.45, yy - h * 0.04), (x, yy - h * 0.1), (x + w * f * 0.45, yy - h * 0.04),
                                        (x + w * f * 0.2, yy - h * 0.025), (x - w * f * 0.2, yy - h * 0.025)], mix("#FFFFFF", sky, 0.25 - 0.2 * t)))
        doc.add(f"Hills {L + 1}", _poly(hill, far))
    _snowfall(rng, doc, W, H, "#FFFFFF", int(260 * W * H / (5600 * 3150)))
    title = ("Winter Night Landscape with Snowy Fir Forest, Moon and Stars, Christmas Background" if night else
             "Christmas Winter Landscape with Snowy Coniferous Forest and Falling Snow, Holiday Background")
    return doc, _info("winter_forest", "Christmas Winter Forest Landscape", ["winter forest", "fir trees", "snow"],
                      ["landscape", "forest", "fir trees", "pine", "spruce", "snowy", "snowfall", "night", "nature", "scene"],
                      [sky, "#FFFFFF"], sky, "background", title, ["Winter Forest Landscape", "Christmas Landscape"],
                      "Snowy fir forest in layers under " + ("a night sky with moon and stars." if night else "falling snow."))


def lights_bg(rng, W, H, pal):
    sk, P = _scheme(rng, ["navy", "green", "red", "white", "classic"])
    doc = Doc(W, H, P["bg"])
    m = min(W, H)
    dark = sk in ("navy", "green", "red")
    cols = rng.choice([["#E63946", "#FFD166", "#06D6A0", "#118AB2", "#F78C6B"], ["#FFD166", "#FFE8A3", "#F1C66B"],
                       ["#E63946", "#FFFFFF", "#2A9D8F", "#FFD166"]])
    rows = rng.choice([2, 3])
    for r in range(rows):
        y0 = H * (0.05 + 0.13 * r)
        sag = H * rng.uniform(0.08, 0.16)
        nloops = rng.choice([2, 3])
        pts = []
        for k in range(nloops * 12 + 1):
            t = k / (nloops * 12)
            u = (t * nloops) % 1
            pts.append((W * (-0.02 + 1.04 * t), y0 + sag * 4 * u * (1 - u)))
        for s in light_string(pts, P, m * 0.03, cols[r % len(cols):] + cols[:r % len(cols)], P["bg"] if dark else None):
            doc.add("Lights", s)
    words = rng.random() < 0.6
    if words:
        _text(doc, "Words", rng.choice(GREETINGS), W / 2, H * 0.68, m * 0.1, W * 0.75, P["ink"], _font(rng, SCRIPT_FONTS))
    title = ("Colorful Retro Christmas String Lights Background" + (" with Merry Christmas Lettering" if words else " with Copy Space") +
             ", Holiday Garland Banner")
    return doc, _info("lights_bg", "Christmas String Lights Background", ["string lights", "christmas lights", "light garland"],
                      ["lights", "string lights", "garland", "bulbs", "glowing", "party", "retro", "banner", "decoration"],
                      [P["bg"]] + cols[:2], P["bg"], "background", title, ["Christmas Lights Background", "String Lights Banner"],
                      "Christmas string lights hanging in loops across the top, with space for text.")


def banner(rng, W, H, pal):
    sk, P = _scheme(rng, ["red", "white", "classic", "green", "navy"])
    doc = Doc(W, H, P["bg"])
    m = min(W, H)
    font = _font(rng, SCRIPT_FONTS)
    main = rng.choice(["Merry Christmas", "Happy Holidays", "Merry Christmas"])
    col = P["ink"] if sk in ("white", "classic") else P["white"]
    w, cap = _text(doc, "Words", main, W / 2, H * 0.47, m * 0.2, W * 0.72, col, font)
    if rng.random() < 0.7:
        _text(doc, "Words", rng.choice(["AND HAPPY NEW YEAR", "SEASON'S GREETINGS", "WISHING YOU JOY"]), W / 2, H * 0.47 + cap * 1.25,
              m * 0.045, W * 0.6, P["gold"], "montserrat_bold")
    for sx in (-1, 1):                                         # holly sprigs either side of the words
        hx = W / 2 + sx * (w / 2 + m * 0.08)
        for s in holly(rng, hx, H * 0.43, m * 0.09, -math.pi / 2 + sx * 0.5, P):
            doc.add("Holly", s)
    for _ in range(rng.randint(20, 40)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if abs(y - H * 0.47) < cap * 1.3 and abs(x - W / 2) < w * 0.6:
            continue
        for s in (sparkle(x, y, m * rng.uniform(0.006, 0.016), P["gold"]) if rng.random() < 0.5 else
                  snowflake(x, y, m * rng.uniform(0.008, 0.018), mix(col, P["bg"], 0.5))):
            doc.add("Sparkles", s)
    title = f"{main} Lettering Banner with Holly, Gold Sparkles and Snowflakes, Holiday Greeting Card Design"
    return doc, _info("banner", "Merry Christmas Lettering Banner", ["merry christmas lettering", "holly", "greeting"],
                      ["lettering", "typography", "calligraphy", "greeting", "banner", "card", "holly", "text", "headline"],
                      [P["bg"], col, P["gold"]], P["bg"], "background", title, [f"{main} Banner", "Christmas Lettering"],
                      f"{main} lettering with holly sprigs, gold sparkles and snowflakes.")


# ------------------------------------------------------------------ sets on white
def _grid(n, W, H, aspect=1.0):
    m = min(W, H) * 0.07
    IW, IH = W - 2 * m, H - 2 * m
    best = None
    for cols in range(1, n + 1):
        rows = math.ceil(n / cols)
        cw, ch = IW / cols, IH / rows
        s = min(cw, ch / aspect)
        if best is None or s > best[0]:
            best = (s, cols, rows, cw, ch)
    s, cols, rows, cw, ch = best
    out = []
    for i in range(n):
        r, c = divmod(i, cols)
        in_row = min(cols, n - r * cols)
        x0 = m + (IW - in_row * cw) / 2
        out.append((x0 + (c + 0.5) * cw, m + (r + 0.5) * ch, cw, ch))
    return out


def trees_set(rng, W, H, pal):
    sk, P = _scheme(rng, ["white", "white", "classic", "pastel"])
    doc = Doc(W, H, P["bg"])
    n = rng.choice([6, 8, 9, 10, 12, 15])
    same = rng.random() < 0.15
    looks = ["layered", "scallop", "swirl", "stars", "dots", "lowpoly", "lineart", "round"]
    look0 = rng.choice(looks)
    for i, (cx, cy, cw, ch) in enumerate(_grid(n, W, H, 1.4)):
        h = min(ch * 0.84, cw * 0.84 * 1.6)
        look = look0 if same else looks[i % len(looks)] if i < len(looks) else rng.choice(looks)
        Pi = dict(P)
        if same or rng.random() < 0.3:
            Pi["green"] = rng.choice(["#2E7D5B", "#1F6B3A", "#3A7D44", "#6C9BD2", "#C8102E"])
        for s in tree(rng, cx, cy + h / 2, h, Pi, look):
            doc.add("Trees", s)
    title = f"Set of {n} Different Modern Christmas Trees, Flat Vector Illustration" + (" Isolated on White Background" if P["bg"] == "#FFFFFF" else "")
    return doc, _info("trees_set", "Christmas Trees Set", ["christmas trees", "fir trees", "trees"],
                      ["christmas tree", "tree", "fir", "set", "collection", "flat", "modern", "isolated", "clip art", "icon"],
                      [P["green"], P["red"], P["gold"]], P["bg"], "object", title, [f"Set of {n} Christmas Trees", "Christmas Trees Set"],
                      f"A set of {n} modern Christmas trees in different flat styles.", kind="ornament")


ELEMENTS = ["bauble", "bauble2", "gift", "candy", "bell", "holly", "cone", "star", "stocking", "hat", "snow", "branch", "tree", "gift2",
            "sparkle"]


def _element(rng, k, x, y, s, P):
    if k in ("bauble", "bauble2"):
        return bauble(rng, x, y + s * 0.15, s * 0.6, P["red"] if k == "bauble" else P["gold"], P)
    if k in ("gift", "gift2"):
        return gift(rng, x, y + s * 0.15, s * 0.55, P["red"] if k == "gift" else P["green"], P["gold"] if k == "gift" else P["red"], P)
    if k == "candy":
        return candy_cane(rng, x, y, s * 0.8, 0.25, P)
    if k == "bell":
        return bell(rng, x, y + s * 0.1, s * 0.75, P["gold"], P)
    if k == "holly":
        return holly(rng, x - s * 0.1, y + s * 0.1, s * 0.9, -math.pi / 2, P)
    if k == "cone":
        return pine_cone(rng, x, y, s * 0.9, 0.3, P)
    if k == "star":
        return star5(x, y, s * 0.75, P["gold"])
    if k == "stocking":
        return stocking(rng, x - s * 0.1, y, s * 0.85, P["red"], P)
    if k == "hat":
        return santa_hat(rng, x - s * 0.1, y + s * 0.1, s * 0.65, P)
    if k == "snow":
        from .core import luminance
        c = P["extra"][3] if P["extra"][3] not in (P["bg"], "#FFFFFF") else "#6C9BD2"
        if abs(luminance(c) - luminance(P["bg"])) < 0.35:
            c = "#4A7FB5" if luminance(P["bg"]) > 0.5 else "#FFFFFF"
        return snowflake(x, y, s * 0.75, c)
    if k == "branch":
        return fir_branch(rng, x - s * 0.85, y + s * 0.45, s * 1.9, -0.45, P)
    if k == "tree":
        return tree(rng, x, y + s * 0.8, s * 1.6, P, rng.choice(["layered", "scallop", "round"]))
    return sparkle(x, y, s * 0.7, P["gold"])


def elements_set(rng, W, H, pal):
    sk, P = _scheme(rng, ["white", "white", "classic", "pastel"])
    doc = Doc(W, H, P["bg"])
    n = rng.choice([8, 9, 12, 15])
    ks = ELEMENTS[:] if n == 15 else rng.sample(ELEMENTS, n)
    for (cx, cy, cw, ch), k in zip(_grid(n, W, H), ks):
        s = min(cw, ch) * 0.44
        for sh in _element(rng, k, cx, cy, s, P):
            doc.add("Elements", sh)
    names = {"bauble": "Baubles", "bauble2": "Baubles", "gift": "Gift Boxes", "gift2": "Gift Boxes", "candy": "Candy Cane", "bell": "Bell",
             "holly": "Holly", "cone": "Pine Cone", "star": "Star", "stocking": "Stocking", "hat": "Santa Hat", "snow": "Snowflake",
             "branch": "Fir Branch", "tree": "Christmas Tree", "sparkle": "Sparkle"}
    seen = []
    for k in ks:
        if names[k] not in seen:
            seen.append(names[k])
    title = (f"Christmas Design Elements Set of {n}: {', '.join(seen[:6])} and More, Vector Clip Art" +
             (" Isolated on White" if P["bg"] == "#FFFFFF" else ""))
    return doc, _info("elements_set", "Christmas Elements Set", ["christmas elements", "decorations", "baubles"],
                      ["design elements", "decorations", "clip art", "set", "collection", "gift", "candy cane", "bell", "holly",
                       "pine cone", "stocking", "santa hat", "isolated", "icon", "sticker"],
                      [P["red"], P["green"], P["gold"]], P["bg"], "object", title, ["Christmas Elements Set", "Christmas Clip Art Set"],
                      f"A set of {n} Christmas decorations and symbols drawn as flat vector clip art.", kind="ornament")


# ------------------------------------------------------------------ seamless pattern (wraps on the tile)
def pattern(rng, W, H, pal):
    from .patterns import _setup, _repeat, _poisson_torus, _info as _pinfo
    from .patterns4 import _wrap_groups
    T, rx, ry, reps = _setup(rng, W, H)
    sk, P = _scheme(rng)
    doc = Doc(W, H, P["bg"])
    kinds = rng.sample(["bauble", "bauble2", "gift", "candy", "bell", "holly", "cone", "star", "stocking", "hat", "snow", "tree", "gift2"],
                       rng.randint(5, 8))
    s = T * rng.uniform(0.1, 0.135)
    groups = []
    for i, (x, y) in enumerate(_poisson_torus(rng, T, s * 2.6, 60)):
        k = kinds[i % len(kinds)]
        Pi = dict(P)
        if k == "snow" and sk in ("red", "navy", "green"):
            Pi["extra"] = P["extra"][:3] + ["#FFFFFF"]
        groups.append(_element(rng, k, x, y, s * rng.uniform(0.85, 1.1), Pi))
    fill = []
    for (x, y) in _poisson_torus(rng, T, s * 0.9, 160):
        fill.append(sparkle(x, y, s * 0.12, P["gold"]) if rng.random() < 0.5 else [Shape(circle(x, y, s * 0.05), fill=mix(P["ink"], P["bg"], 0.6))])
    # keep fillers off the motifs
    boxes = [(min(g.bbox()[0] for g in gr), min(g.bbox()[1] for g in gr), max(g.bbox()[2] for g in gr), max(g.bbox()[3] for g in gr)) for gr in groups]
    keep = []
    for f in fill:
        bx = f[0].bbox()
        cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
        if not any(b[0] - s * 0.2 < cx < b[2] + s * 0.2 and b[1] - s * 0.2 < cy < b[3] + s * 0.2 for b in boxes):
            keep.append(f)
    _repeat(doc, "Fill", _wrap_groups(keep, T), T, rx, ry)
    _repeat(doc, "Motifs", _wrap_groups(groups, T), T, rx, ry)
    info = _pinfo("xmas_pattern", "Christmas Seamless Pattern", ["christmas", "baubles", "gifts"],
                  ["christmas", "xmas", "seamless", "pattern", "holiday", "wrapping paper", "ornaments", "gift", "candy cane", "winter", "festive"],
                  [P["bg"], P["red"], P["gold"]], P["bg"], reps)
    info["generic_key"] = "pattern"
    info["season"] = "christmas"
    return doc, info


# ------------------------------------------------------------------ seamless horizontal border
def border(rng, W, H, pal):
    sk, P = _scheme(rng, ["white", "white", "classic", "pastel"])
    doc = Doc(W, H, P["bg"])
    reps = rng.choice([2, 3])
    TW = W / reps
    band = H * rng.uniform(0.24, 0.32)
    rows = rng.choice(["top", "bottom", "both"])
    groups = []
    m = band
    n = rng.randint(7, 10)
    for i in range(n):                          # branches laid along the band
        x = TW * (i + rng.uniform(0.1, 0.9)) / n
        a = rng.choice((0, math.pi)) + rng.uniform(-0.3, 0.3)
        groups.append(fir_branch(rng, x, band * rng.uniform(0.4, 0.6), min(m * rng.uniform(1.1, 1.5), TW * 0.32), a, P))
    nk = rng.randint(4, 6)
    for i in range(nk):
        x = TW * (i + rng.uniform(0.25, 0.75)) / nk
        k = rng.choice(["bauble", "bauble2", "cone", "holly", "holly", "bauble"])
        groups.append(_element(rng, k, x, band * rng.uniform(0.45, 0.6), m * 0.3, P))
    shapes = []
    for gr in groups:                           # wrap horizontally only
        x0 = min(g.bbox()[0] for g in gr)
        x1 = max(g.bbox()[2] for g in gr)
        for dx in [0.0] + ([TW] if x0 < 0 else []) + ([-TW] if x1 > TW else []):
            shapes += [g.moved(dx, 0) if dx else g for g in gr]
    ys = []
    if rows in ("top", "both"):
        ys.append(0.0)
    if rows in ("bottom", "both"):
        ys.append(H - band)
    for j, y in enumerate(ys):
        for i in range(reps):
            for s in shapes:
                if y > 0:                       # flip the bottom band so the branches point inward
                    p = s.path.map(lambda px, py: (px, band - py))
                    doc.add("Border", Shape(p.translate(i * TW, y), s.fill, s.stroke, s.width, s.cap, s.join, s.evenodd))
                else:
                    doc.add("Border", s.moved(i * TW, y))
    title = ("Seamless Christmas Border with Fir Branches, Baubles, Pine Cones and Holly, Horizontal Garland Isolated on White"
             if sk == "white" else "Seamless Christmas Border with Fir Branches, Baubles, Pine Cones and Holly, Horizontal Garland")
    return doc, _info("border", "Christmas Seamless Border", ["christmas border", "fir branches", "garland"],
                      ["border", "seamless border", "garland", "frame", "fir branches", "baubles", "pine cones", "holly", "header",
                       "divider", "repeat"], [P["green"], P["red"], P["gold"]], P["bg"], "ornament", title,
                      ["Seamless Christmas Border", "Christmas Garland Border"],
                      "A horizontal seamless Christmas border of fir branches, baubles, pine cones and holly.", kind="ornament")


STYLES = {"xmas_baubles": "Hanging baubles background", "xmas_snow_border": "Snowflake border background",
          "xmas_gold_glitter": "Gold glitter wave and bokeh", "xmas_branch_frame": "Fir branch frame (holly, cones)",
          "xmas_forest": "Winter forest landscape", "xmas_lights": "String lights background", "xmas_banner": "Merry Christmas lettering banner",
          "xmas_trees": "Christmas trees set", "xmas_elements": "Christmas elements set", "xmas_border": "Seamless Christmas border"}
GENERATORS = {"xmas_baubles": baubles_bg, "xmas_snow_border": snow_border_bg, "xmas_gold_glitter": gold_glitter_bg,
              "xmas_branch_frame": branch_frame_bg, "xmas_forest": winter_forest, "xmas_lights": lights_bg, "xmas_banner": banner,
              "xmas_trees": trees_set, "xmas_elements": elements_set, "xmas_border": border}


def _x2(name):
    def gen(rng, W, H, pal):
        from . import xmas2
        return getattr(xmas2, name)(rng, W, H, pal)
    return gen


for _k, _label in (("xmas_card_set", "Christmas card templates (set of four)"), ("xmas_village", "Paper-art snowy village banner (podium option)"),
                   ("candy_border", "Candy cane line borders"), ("xmas_stamps", "Christmas rubber stamps (Nice List...)"),
                   ("xmas_lux_card", "Luxury gold or retro lace Christmas card"), ("xmas_cutouts", "Vintage halftone paper cut-out ornaments")):
    STYLES[_k] = _label
    GENERATORS[_k] = _x2(_k)


def _x3(name):
    def gen(rng, W, H, pal):
        from . import xmas3
        return xmas3.GENERATORS[name](rng, W, H, pal)
    return gen


for _k, _label in (("gingerbread", "Iced gingerbread cookies set"), ("knit_sweater", "Ugly sweater knitted pattern (seamless)"),
                   ("snowflake_set", "Snowflake collection (twelve designs)"),
                   ("gingerbread_dance", "Dancing gingerbread men pattern (pop art, seamless)"),
                   ("nye_cheers", "New Year 2027: champagne glasses toast"), ("nye_balloons", "New Year 2027: foil balloon numbers")):
    STYLES[_k] = _label
    GENERATORS[_k] = _x3(_k)

from . import refs7 as _r7   # noqa: E402
_r7.register(STYLES, GENERATORS, ('xmas_wreaths', 'icicle_borders'))

from . import refs8 as _r8   # noqa: E402
_r8.register(STYLES, GENERATORS, ('candy_canes',))


def _again(name):
    """Made again in redo1: looked up when it is first drawn, as that module needs this one."""
    def gen(rng, W, H, pal=None):
        from . import redo1
        return getattr(redo1, name)(rng, W, H, pal)
    return gen


STYLES['xmas_snow_border'], GENERATORS['xmas_snow_border'] = 'Snowflake border background', _again('snow_border')
from . import moods as _md  # noqa: E402
STYLES["mood_xmas"], GENERATORS["mood_xmas"] = _md.STYLES["mood_xmas"], _md.GENERATORS["mood_xmas"]
