"""Hobbies & lifestyle: stock niches the app had almost nothing for, drawn from simple geometry.
  western_set     - nine Wild West icons: sheriff star, horseshoe, cactus, cowboy hat, boot, lasso, cow skull, wanted poster,
                    wagon wheel
  bowling_darts   - bowling and darts: pins, balls, a strike, a dartboard with darts, trophies
  fishing_set     - fishing tackle: lures, a fly, a bobber, hooks, a reel, a rod and fish
  tattoo_flash    - old-school tattoo flash: swallow, anchor, rose, heart with a banner, nautical star, dagger, ship's wheel
"""
import math

from .core import Doc, Shape, circle, ellipse, polygon, rect, rounded_rect, smooth_closed, smooth_open, star, mix, shade
from .refs7 import _info, _grid
from .refs8 import _union_paths
from .games import _difference

INK = "#24201C"


def _put(doc, L, path, fill, line=None, lw=0.0, eo=False):
    doc.add(L, Shape(path, fill=fill, stroke=line, width=lw, evenodd=eo))


# ---------------------------------------------------------------- western
WEST = {"tan": "#D9B382", "leather": "#8A5A2B", "dark": "#4A2E1A", "red": "#B23A2E", "green": "#6E8B3D", "gold": "#D4A537",
        "paper": "#EFE2C4", "bone": "#F2EBDD", "steel": "#A3A9B0"}


def _west_item(doc, F, it, cx, cy, s, ink, line):
    L = "Icons"
    lw = s * 0.05 if line else 0
    W_ = WEST
    if it == "sheriff":
        pts = []
        for k in range(12):
            a = -math.pi / 2 + math.tau * k / 12
            r = s * (0.85 if k % 2 == 0 else 0.48)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        parts = [polygon(pts)] + [circle(cx + math.cos(-math.pi / 2 + math.tau * k / 6) * s * 0.85, cy + math.sin(-math.pi / 2 + math.tau * k / 6) * s * 0.85,
                                         s * 0.1) for k in range(6)]
        _put(doc, L, _union_paths(parts), W_["gold"], ink if line else None, lw, True)
        _put(doc, L, circle(cx, cy, s * 0.36), shade(W_["gold"], -0.15), ink if line else None, lw * 0.7)
        for sh in F.text("montserrat_bold", "SHERIFF", cx, cy, s * 0.11, s * 0.6, INK, keep_case=True)[0]:
            doc.add(L, sh)
    elif it == "horseshoe":
        from .outline import _stroke_polys, _to_path
        arc = [(cx + math.cos(a) * s * 0.58, cy - s * 0.05 + math.sin(a) * s * 0.62) for a in [math.pi * 0.85 + i * math.pi * 1.3 / 40 for i in range(41)]]
        shoe = _to_path(_stroke_polys(Shape(polygon(arc, closed=False), stroke="#000", width=s * 0.3, cap="butt"), 1.0))
        _put(doc, L, shoe, W_["steel"], ink if line else None, lw, True)
        for k in range(8):
            a = math.pi * 0.92 + k * math.pi * 1.16 / 7
            doc.add(L, Shape(rect(cx + math.cos(a) * s * 0.58 - s * 0.035, cy - s * 0.05 + math.sin(a) * s * 0.62 - s * 0.025, s * 0.07, s * 0.05), fill=INK))
    elif it == "cactus":
        arm_l = smooth_closed([(cx - s * 0.2, cy + s * 0.1), (cx - s * 0.55, cy + s * 0.1), (cx - s * 0.62, cy - s * 0.4), (cx - s * 0.48, cy - s * 0.42),
                               (cx - s * 0.42, cy - s * 0.05), (cx - s * 0.2, cy - s * 0.08)], 0.4)
        arm_r = smooth_closed([(cx + s * 0.2, cy - s * 0.15), (cx + s * 0.5, cy - s * 0.15), (cx + s * 0.58, cy - s * 0.6), (cx + s * 0.44, cy - s * 0.62),
                               (cx + s * 0.38, cy - s * 0.3), (cx + s * 0.2, cy - s * 0.32)], 0.4)
        trunk = rounded_rect(cx - s * 0.2, cy - s * 0.85, s * 0.4, s * 1.55, s * 0.2)
        _put(doc, L, _union_paths([trunk, arm_l, arm_r]), W_["green"], ink if line else None, lw, True)
        for x in (-0.07, 0.07):
            doc.add(L, Shape(polygon([(cx + x * s, cy - s * 0.7), (cx + x * s, cy + s * 0.6)], closed=False), stroke=shade(W_["green"], -0.25), width=s * 0.025))
        doc.add(L, Shape(polygon([(cx - s * 0.5, cy + s * 0.7), (cx + s * 0.5, cy + s * 0.7), (cx + s * 0.4, cy + s * 0.9), (cx - s * 0.4, cy + s * 0.9)]),
                         fill=W_["red"], stroke=ink if line else None, width=lw))
        doc.add(L, Shape(star(cx, cy - s * 0.88, s * 0.1, s * 0.05, 5, -math.pi / 2), fill="#E85D9E"))
    elif it == "hat":
        brim = smooth_closed([(cx - s * 0.95, cy + s * 0.05), (cx - s * 0.6, cy + s * 0.25), (cx, cy + s * 0.3), (cx + s * 0.6, cy + s * 0.25),
                              (cx + s * 0.95, cy + s * 0.05), (cx + s * 0.7, cy + s * 0.4), (cx, cy + s * 0.48), (cx - s * 0.7, cy + s * 0.4)], 0.4)
        crown = smooth_closed([(cx - s * 0.5, cy + s * 0.25), (cx - s * 0.48, cy - s * 0.35), (cx - s * 0.2, cy - s * 0.48), (cx, cy - s * 0.35),
                               (cx + s * 0.2, cy - s * 0.48), (cx + s * 0.48, cy - s * 0.35), (cx + s * 0.5, cy + s * 0.25)], 0.35)
        _put(doc, L, crown, W_["leather"], ink if line else None, lw)
        doc.add(L, Shape(polygon([(cx - s * 0.5, cy + s * 0.02), (cx + s * 0.5, cy + s * 0.02), (cx + s * 0.5, cy + s * 0.16), (cx - s * 0.5, cy + s * 0.16)]),
                         fill=W_["dark"]))
        _put(doc, L, brim, shade(W_["leather"], 0.1), ink if line else None, lw)
    elif it == "boot":
        pts = [(cx - s * 0.35, cy - s * 0.85), (cx + s * 0.15, cy - s * 0.85), (cx + s * 0.18, cy + s * 0.15), (cx + s * 0.75, cy + s * 0.35),
               (cx + s * 0.85, cy + s * 0.6), (cx + s * 0.25, cy + s * 0.62), (cx - s * 0.05, cy + s * 0.6), (cx - s * 0.1, cy + s * 0.75),
               (cx - s * 0.38, cy + s * 0.75), (cx - s * 0.4, cy + s * 0.2)]
        _put(doc, L, smooth_closed(pts, 0.2), W_["leather"], ink if line else None, lw)
        doc.add(L, Shape(smooth_open([(cx - s * 0.32, cy - s * 0.4), (cx - s * 0.1, cy - s * 0.2), (cx + s * 0.1, cy - s * 0.45)]), stroke=W_["tan"],
                         width=s * 0.05))
        doc.add(L, Shape(polygon([(cx - s * 0.36, cy - s * 0.85), (cx + s * 0.16, cy - s * 0.85), (cx + s * 0.16, cy - s * 0.7), (cx - s * 0.37, cy - s * 0.7)]),
                         fill=W_["dark"]))
        doc.add(L, Shape(star(cx - s * 0.55, cy + s * 0.6, s * 0.15, s * 0.05, 8, 0), fill=W_["steel"], stroke=ink if line else None, width=lw * 0.6))
    elif it == "lasso":
        for k in range(4):
            doc.add(L, Shape(ellipse(cx - s * 0.05 + k * s * 0.03, cy - s * 0.05, s * (0.75 - k * 0.06), s * (0.55 - k * 0.04)), fill=None,
                             stroke=W_["tan"], width=s * 0.07))
        doc.add(L, Shape(smooth_open([(cx + s * 0.45, cy + s * 0.4), (cx + s * 0.6, cy + s * 0.7), (cx + s * 0.3, cy + s * 0.85)]), stroke=W_["tan"],
                         width=s * 0.07, cap="round"))
        doc.add(L, Shape(rounded_rect(cx + s * 0.35, cy + s * 0.3, s * 0.2, s * 0.16, s * 0.04), fill=W_["leather"]))
    elif it == "skull":
        head = smooth_closed([(cx - s * 0.35, cy - s * 0.35), (cx + s * 0.35, cy - s * 0.35), (cx + s * 0.3, cy + s * 0.25), (cx + s * 0.15, cy + s * 0.7),
                              (cx - s * 0.15, cy + s * 0.7), (cx - s * 0.3, cy + s * 0.25)], 0.4)
        horns = [smooth_closed([(cx + d * s * 0.3, cy - s * 0.4), (cx + d * s * 0.75, cy - s * 0.45), (cx + d * s * 0.95, cy - s * 0.85),
                                (cx + d * s * 0.85, cy - s * 0.4), (cx + d * s * 0.3, cy - s * 0.2)], 0.4) for d in (-1, 1)]
        skull = _difference(_union_paths([head] + horns), [ellipse(cx + d * s * 0.15, cy - s * 0.08, s * 0.09, s * 0.12) for d in (-1, 1)]
                            + [ellipse(cx + d * s * 0.06, cy + s * 0.5, s * 0.04, s * 0.07) for d in (-1, 1)])
        _put(doc, L, skull, W_["bone"], ink, s * 0.04, True)
    elif it == "wanted":
        w, h = s * 1.2, s * 1.6
        x0, y0 = cx - w / 2, cy - h / 2
        edge = [(x0, y0)] + [(x0 + w * t, y0 + s * 0.03 * math.sin(t * 17)) for t in [i / 10 for i in range(1, 11)]] + \
               [(x0 + w + s * 0.03 * math.sin(t * 13), y0 + h * t) for t in [i / 10 for i in range(1, 11)]] + \
               [(x0 + w * (1 - t), y0 + h + s * 0.03 * math.sin(t * 11)) for t in [i / 10 for i in range(1, 11)]] + \
               [(x0 + s * 0.03 * math.sin(t * 19), y0 + h * (1 - t)) for t in [i / 10 for i in range(1, 10)]]
        _put(doc, L, polygon(edge), W_["paper"], ink if line else shade(W_["paper"], -0.25), s * 0.03)
        for sh in F.text("bebas", "WANTED", cx, y0 + h * 0.13, h * 0.1, w * 0.8, INK, keep_case=True)[0]:
            doc.add(L, sh)
        doc.add(L, Shape(rect(cx - w * 0.3, y0 + h * 0.25, w * 0.6, h * 0.42), fill=shade(W_["paper"], -0.1), stroke=INK, width=s * 0.02))
        for sh in F.text("bebas", "REWARD", cx, y0 + h * 0.77, h * 0.06, w * 0.6, W_["red"], keep_case=True)[0]:
            doc.add(L, sh)
        for sh in F.text("bebas", "$5,000", cx, y0 + h * 0.88, h * 0.09, w * 0.7, INK, keep_case=True)[0]:
            doc.add(L, sh)
        doc.add(L, Shape(circle(cx, y0 + h * 0.03, s * 0.03), fill=W_["steel"]))
    else:  # wagon wheel
        doc.add(L, Shape(circle(cx, cy, s * 0.8), fill=None, stroke=W_["leather"], width=s * 0.14))
        doc.add(L, Shape(circle(cx, cy, s * 0.8), fill=None, stroke=W_["dark"], width=s * 0.03))
        for k in range(12):
            a = math.tau * k / 12
            doc.add(L, Shape(polygon([(cx + math.cos(a) * s * 0.18, cy + math.sin(a) * s * 0.18), (cx + math.cos(a) * s * 0.75, cy + math.sin(a) * s * 0.75)],
                                     closed=False), stroke=W_["leather"], width=s * 0.07))
        doc.add(L, Shape(circle(cx, cy, s * 0.2), fill=W_["dark"]))
        doc.add(L, Shape(circle(cx, cy, s * 0.08), fill=W_["steel"]))


def western_set(rng, W, H, pal=None):
    from . import fonts as F
    line = rng.random() < 0.6
    bg = rng.choice(["#FFFFFF", "#F6EEDC", "#F3E7D3", "#2E2118"])
    doc = Doc(W, H, bg)
    doc.layer("Icons")
    items = ["sheriff", "horseshoe", "cactus", "hat", "boot", "lasso", "skull", "wanted", "wheel"]
    rng.shuffle(items)
    ink = INK if bg != "#2E2118" else "#F6EEDC"
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.05)):
        _west_item(doc, F, items[i], cx, cy, min(cw, ch) * 0.34, ink, line)
    title = ("Set of Wild West Icons, Sheriff Star Badge, Horseshoe, Cactus, Cowboy Hat and Boot, Lasso, Cow Skull, Wanted Poster and "
             "Wagon Wheel, Western Cowboy Vector Elements")
    return doc, _info("western_set", "Wild West Icons Set", title, ["Set of Wild West Icons", "Western Cowboy Elements", "Cowboy Icons Set"],
                      "Nine Wild West icons.",
                      ["western", "wild west", "cowboy", "sheriff", "horseshoe", "cactus", "cowboy hat", "boot", "lasso", "skull",
                       "wanted poster", "rodeo", "desert", "texas", "set"], [WEST["leather"], WEST["gold"], WEST["green"]], bg)


# ---------------------------------------------------------------- bowling and darts
def _pin(doc, L, cx, by, s, stripe="#D62839", ang=0.0):
    half = [(0.0, 0.0), (0.16, 0.0), (0.22, 0.1), (0.24, 0.25), (0.2, 0.42), (0.12, 0.56), (0.1, 0.62), (0.12, 0.7), (0.14, 0.8), (0.11, 0.9),
            (0.05, 0.96), (0.0, 0.97)]
    pts = [(cx + x * s, by - y * s) for x, y in half] + [(cx - x * s, by - y * s) for x, y in reversed(half)]
    body = smooth_closed(pts, 0.4)
    from .clipshape import clip
    shapes = [Shape(body, fill="#F7F5EE"), Shape(rect(cx - s, by - s * 0.66, s * 2, s * 0.035), fill=stripe),
              Shape(rect(cx - s, by - s * 0.61, s * 2, s * 0.035), fill=stripe), Shape(rect(cx + s * 0.05, by - s, s, s), fill="#E4E0D6")]
    out = clip(shapes, body) + [Shape(body, fill=None, stroke="#9C978C", width=s * 0.015)]
    for sh in out:
        if ang:
            sh.path = sh.path.rotate(ang, cx, by - s * 0.45)
        doc.add(L, sh)


def _bball(doc, L, cx, cy, r, col):
    doc.add(L, Shape(circle(cx, cy, r), fill=col))
    doc.add(L, Shape(_difference(circle(cx, cy, r), [circle(cx - r * 0.15, cy - r * 0.18, r)]), fill=shade(col, -0.3), evenodd=True))
    for dx, dy, rr in ((-0.18, -0.3, 0.1), (0.12, -0.32, 0.1), (-0.02, -0.02, 0.12)):
        doc.add(L, Shape(circle(cx + dx * r, cy + dy * r, rr * r), fill="#151515"))
    doc.add(L, Shape(ellipse(cx - r * 0.45, cy - r * 0.45, r * 0.2, r * 0.12, -0.7), fill=mix(col, "#FFFFFF", 0.6)))


def _dartboard(doc, F, cx, cy, R):
    L = "Board"
    doc.add(L, Shape(circle(cx, cy, R), fill="#1A1A1A"))
    seg = math.tau / 20
    for k in range(20):
        a0 = -math.pi / 2 - seg / 2 + k * seg
        a1 = a0 + seg
        dark = k % 2 == 0
        for r0, r1, col in ((0.1, 0.48, "#151515" if dark else "#F2E6C9"), (0.48, 0.54, "#D62839" if dark else "#1E9E4A"),
                            (0.54, 0.8, "#151515" if dark else "#F2E6C9"), (0.8, 0.86, "#D62839" if dark else "#1E9E4A")):
            outer = [(cx + math.cos(a0 + (a1 - a0) * i / 6) * R * r1, cy + math.sin(a0 + (a1 - a0) * i / 6) * R * r1) for i in range(7)]
            inner = [(cx + math.cos(a1 - (a1 - a0) * i / 6) * R * r0, cy + math.sin(a1 - (a1 - a0) * i / 6) * R * r0) for i in range(7)]
            doc.add(L, Shape(polygon(outer + inner), fill=col))
    doc.add(L, Shape(circle(cx, cy, R * 0.1), fill="#1E9E4A"))
    doc.add(L, Shape(circle(cx, cy, R * 0.045), fill="#D62839"))
    for k in range(20):
        a = -math.pi / 2 - seg / 2 + k * seg
        doc.add(L, Shape(polygon([(cx + math.cos(a) * R * 0.1, cy + math.sin(a) * R * 0.1), (cx + math.cos(a) * R * 0.86, cy + math.sin(a) * R * 0.86)],
                                 closed=False), stroke="#B9BEC5", width=R * 0.006))
    nums = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
    for k, n in enumerate(nums):
        a = -math.pi / 2 + k * seg
        tx, ty = cx + math.cos(a) * R * 0.93, cy + math.sin(a) * R * 0.93
        for sh in F.text("montserrat_bold", str(n), tx, ty, R * 0.06, R * 0.14, "#FFFFFF", keep_case=True)[0]:
            doc.add(L, sh)


def _dart(doc, L, x, y, s, ang, col):
    """A dart stuck in at (x, y), its tail pointing along ang."""
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux

    def seg(t0, t1, w0, w1, c):
        a, b = (x + ux * s * t0, y + uy * s * t0), (x + ux * s * t1, y + uy * s * t1)
        doc.add(L, Shape(polygon([(a[0] + px * w0, a[1] + py * w0), (b[0] + px * w1, b[1] + py * w1), (b[0] - px * w1, b[1] - py * w1),
                                  (a[0] - px * w0, a[1] - py * w0)]), fill=c))
    seg(0.0, 0.25, s * 0.008, s * 0.012, "#B9BEC5")
    seg(0.25, 0.55, s * 0.035, s * 0.035, "#3A3A3F")
    seg(0.55, 0.75, s * 0.012, s * 0.012, "#D9DDE2")
    for d in (-1, 1):
        doc.add(L, Shape(polygon([(x + ux * s * 0.72, y + uy * s * 0.72), (x + ux * s + px * d * s * 0.14, y + uy * s + py * d * s * 0.14),
                                  (x + ux * s * 1.02, y + uy * s * 1.02)]), fill=col))


def bowling_darts(rng, W, H, pal=None):
    from . import fonts as F
    theme = rng.choice(["bowling", "darts", "mixed"])
    bg = rng.choice(["#FFFFFF", "#F4F1EA", "#1D2B45", "#2B1B3D"])
    doc = Doc(W, H, bg)
    for name in ("Board", "Items", "Darts"):
        doc.layer(name)
    shadow = mix(bg, "#000000", 0.15 if bg in ("#FFFFFF", "#F4F1EA") else 0.35)
    s_ = min(W, H)
    if theme == "darts":
        R = s_ * 0.4
        cx = W / 2 if W < H * 1.2 else W * 0.4
        doc.add("Board", Shape(circle(cx + R * 0.03, H / 2 + R * 0.05, R * 1.02), fill=shadow))
        _dartboard(doc, F, cx, H / 2, R)
        for k, col in enumerate(rng.sample(["#D62839", "#1D6FD1", "#F2C14E", "#1E9E4A"], 3)):
            a = rng.uniform(0, math.tau)
            d = R * rng.choice([0.0, 0.2, 0.5, 0.65])
            _dart(doc, "Darts", cx + math.cos(a) * d, H / 2 + math.sin(a) * d, R * 0.55, -math.pi / 4 + rng.uniform(-0.2, 0.2), col)
        if W > H * 1.2:
            for k, col in enumerate(["#D62839", "#1D6FD1"]):
                _dart(doc, "Darts", W * 0.78 + k * R * 0.25, H * 0.7, R * 0.7, -math.pi / 2 + 0.15, col)
        title = "Dartboard with Darts in the Bullseye and Rings, Realistic Darts Game Board with Numbers, Pub Game Vector Illustration"
        sub = "Dartboard With Darts"
    elif theme == "bowling":
        bw = min(W * 0.9, H * 1.2)
        pin_s = bw * 0.16
        base = H * 0.72
        xs = [W / 2 + (k - 4.5) * pin_s * 0.42 for k in range(10)]
        for k, x in enumerate(xs):                                 # pins flying: a strike
            tilt = rng.uniform(-0.9, 0.9) if k not in (4, 5) else rng.uniform(-0.3, 0.3)
            y = base - abs(math.sin(k * 1.7)) * pin_s * 0.6
            _pin(doc, "Items", x, y, pin_s, ang=tilt)
        r = pin_s * 0.32
        _bball(doc, "Items", W / 2 - pin_s * 0.1, base - r * 0.2, r, rng.choice(["#1D6FD1", "#7B2CBF", "#D62839", "#151515"]))
        doc.add("Board", Shape(ellipse(W / 2, base + pin_s * 0.02, bw * 0.4, pin_s * 0.08), fill=shadow))
        for sh in F.text("shrikhand", "STRIKE!", W / 2, H * 0.18, s_ * 0.1, W * 0.6, "#F2C14E", keep_case=True)[0]:
            doc.add("Darts", sh)
        title = "Bowling Strike, Ball Crashing into Flying Pins, Bowling Alley Game Concept Vector Illustration"
        sub = "Bowling Strike"
    else:
        items = ["pin", "ball", "board", "darts", "pins", "trophy"]
        for i, (cx, cy, cw, ch) in enumerate(_grid(6, W, H, 0.05)):
            s = min(cw, ch) * 0.38
            it = items[i]
            if it == "pin":
                _pin(doc, "Items", cx, cy + s * 0.9, s * 1.8)
            elif it == "ball":
                _bball(doc, "Items", cx, cy, s * 0.8, "#1D6FD1")
            elif it == "board":
                _dartboard(doc, F, cx, cy, s * 0.95)
            elif it == "darts":
                for k, col in enumerate(["#D62839", "#F2C14E", "#1E9E4A"]):
                    _dart(doc, "Darts", cx - s * 0.5 + k * s * 0.5, cy + s * 0.7, s * 1.4, -math.pi / 2 + (k - 1) * 0.25, col)
            elif it == "pins":
                for k in range(3):
                    _pin(doc, "Items", cx + (k - 1) * s * 0.5, cy + s * 0.9, s * 1.4, ang=(k - 1) * 0.15)
                _bball(doc, "Items", cx + s * 0.55, cy + s * 0.65, s * 0.3, "#D62839")
            else:
                for d in (-1, 1):
                    doc.add("Items", Shape(ellipse(cx + d * s * 0.45, cy - s * 0.35, s * 0.2, s * 0.22), fill=None, stroke="#D4A537", width=s * 0.08))
                doc.add("Items", Shape(smooth_closed([(cx - s * 0.5, cy - s * 0.7), (cx + s * 0.5, cy - s * 0.7), (cx + s * 0.42, cy - s * 0.15),
                                                      (cx + s * 0.12, cy + s * 0.15), (cx - s * 0.12, cy + s * 0.15), (cx - s * 0.42, cy - s * 0.15)], 0.3),
                                       fill="#D4A537"))
                doc.add("Items", Shape(rect(cx - s * 0.08, cy + s * 0.1, s * 0.16, s * 0.3), fill="#A9832A"))
                doc.add("Items", Shape(rounded_rect(cx - s * 0.38, cy + s * 0.38, s * 0.76, s * 0.28, s * 0.05), fill="#3A2A20"))
                _pin(doc, "Items", cx, cy - s * 0.2, s * 0.45)
        title = ("Set of Bowling and Darts Icons, Bowling Pins and Ball, Dartboard and Darts, Trophy, Pub and Sports Bar Game Vector "
                 "Elements")
        sub = "Bowling and Darts Set"
    return doc, _info("bowling_darts", sub, title, [sub, "Bowling and Darts", "Bowling and Darts Icons"],
                      "Bowling and darts: pins, a ball, a dartboard, darts and a trophy.",
                      ["bowling", "darts", "dartboard", "bowling pin", "bowling ball", "strike", "bullseye", "pub", "sports bar", "game",
                       "leisure", "target", "trophy", "illustration", "set"], ["#D62839", "#1D6FD1", "#1E9E4A"], bg,
                      element=theme == "mixed", extra=None if theme == "mixed" else {"themed": True, "noun": ""})


# ---------------------------------------------------------------- fishing
def _treble(doc, L, x, y, s, col="#8A9099"):
    """A treble hook hanging from (x, y)."""
    doc.add(L, Shape(circle(x, y, s * 0.05), fill=None, stroke=col, width=s * 0.025))
    doc.add(L, Shape(polygon([(x, y + s * 0.05), (x, y + s * 0.4)], closed=False), stroke=col, width=s * 0.03))
    for d in (-1, 0, 1):
        pts = [(x, y + s * 0.4), (x + d * s * 0.12, y + s * 0.48), (x + d * s * 0.2 + (0.02 if d == 0 else 0) * s, y + s * 0.4),
               (x + d * s * 0.2, y + s * 0.28)]
        if d == 0:
            pts = [(x, y + s * 0.4), (x + s * 0.07, y + s * 0.5), (x + s * 0.15, y + s * 0.42), (x + s * 0.15, y + s * 0.3)]
        doc.add(L, Shape(smooth_open(pts), stroke=col, width=s * 0.03, cap="round"))
        tip = pts[-1]
        doc.add(L, Shape(polygon([tip, (tip[0] - s * 0.04 * (1 if d >= 0 else -1), tip[1] + s * 0.06), (tip[0], tip[1] + s * 0.03)]), fill=col))


def _fish_body(cx, cy, s, ang=0.0):
    pts = [(cx - s * 0.75, cy), (cx - s * 0.55, cy - s * 0.28), (cx - s * 0.1, cy - s * 0.36), (cx + s * 0.35, cy - s * 0.22), (cx + s * 0.5, cy - s * 0.08),
           (cx + s * 0.85, cy - s * 0.3), (cx + s * 0.78, cy), (cx + s * 0.85, cy + s * 0.3), (cx + s * 0.5, cy + s * 0.08), (cx + s * 0.35, cy + s * 0.2),
           (cx - s * 0.1, cy + s * 0.3), (cx - s * 0.55, cy + s * 0.22)]
    p = smooth_closed(pts, 0.3)
    return p.rotate(ang, cx, cy) if ang else p


def _fishing_item(doc, it, cx, cy, s, rng):
    L = "Icons"
    if it == "spoon":
        body = smooth_closed([(cx, cy - s * 0.55), (cx + s * 0.25, cy - s * 0.2), (cx + s * 0.28, cy + s * 0.25), (cx, cy + s * 0.5), (cx - s * 0.28, cy + s * 0.25),
                              (cx - s * 0.25, cy - s * 0.2)], 0.45)
        from .clipshape import clip
        doc.add(L, Shape(body, fill="#C9CED6"))
        for sh in clip([Shape(rect(cx - s, cy - s * 0.05, s * 2, s * 0.12), fill="#D62839"), Shape(rect(cx + s * 0.02, cy - s, s, s * 2), fill="#A7AEB8")], body):
            doc.add(L, sh)
        doc.add(L, Shape(body, fill=None, stroke="#6E747C", width=s * 0.02))
        doc.add(L, Shape(circle(cx, cy - s * 0.62, s * 0.06), fill=None, stroke="#8A9099", width=s * 0.025))
        _treble(doc, L, cx, cy + s * 0.5, s * 0.8)
    elif it == "crankbait":
        body = _fish_body(cx, cy - s * 0.15, s * 0.8)
        doc.add(L, Shape(body, fill="#B7D84B"))
        from .clipshape import clip
        bars = [Shape(rect(cx - s * 0.4 + k * s * 0.22, cy - s, s * 0.08, s * 2), fill="#1E3B23") for k in range(4)] + \
               [Shape(rect(cx - s, cy - s * 0.05, s * 2, s), fill="#F28C28")]
        for sh in clip(bars, body):
            doc.add(L, sh)
        doc.add(L, Shape(body, fill=None, stroke="#2B3A1E", width=s * 0.03))
        doc.add(L, Shape(polygon([(cx - s * 0.58, cy - s * 0.05), (cx - s * 0.95, cy + s * 0.12), (cx - s * 0.9, cy + s * 0.2), (cx - s * 0.5, cy + s * 0.05)]),
                         fill="#E8F1F6", stroke="#9DB3C2", width=s * 0.015))
        doc.add(L, Shape(circle(cx - s * 0.42, cy - s * 0.22, s * 0.07), fill="#F2C14E"))
        doc.add(L, Shape(circle(cx - s * 0.42, cy - s * 0.22, s * 0.035), fill=INK))
        _treble(doc, L, cx - s * 0.2, cy + s * 0.08, s * 0.7)
        _treble(doc, L, cx + s * 0.3, cy + s * 0.05, s * 0.7)
    elif it == "fly":
        doc.add(L, Shape(smooth_open([(cx - s * 0.5, cy - s * 0.1), (cx + s * 0.35, cy - s * 0.1), (cx + s * 0.5, cy + s * 0.25), (cx + s * 0.2, cy + s * 0.42),
                                      (cx, cy + s * 0.25)]), stroke="#8A9099", width=s * 0.035, cap="round"))
        doc.add(L, Shape(circle(cx - s * 0.55, cy - s * 0.1, s * 0.05), fill=None, stroke="#8A9099", width=s * 0.025))
        for k, col in enumerate(("#F2C14E", "#D62839", "#1D6FD1", "#1E9E4A", "#F28C28")):
            a = math.pi + 0.5 - k * 0.22
            from .refs7 import _lens
            doc.add(L, Shape(_lens(cx - s * 0.2, cy - s * 0.15, a + math.pi, s * 0.75, s * 0.08), fill=col))
        doc.add(L, Shape(ellipse(cx - s * 0.1, cy - s * 0.1, s * 0.3, s * 0.1), fill="#4A2E1A"))
        for k in range(4):
            doc.add(L, Shape(polygon([(cx - s * 0.3 + k * s * 0.13, cy - s * 0.18), (cx - s * 0.3 + k * s * 0.13, cy - s * 0.02)], closed=False), stroke="#F2C14E",
                             width=s * 0.02))
    elif it == "bobber":
        doc.add(L, Shape(polygon([(cx, cy - s * 0.85), (cx, cy + s * 0.8)], closed=False), stroke="#4A4A50", width=s * 0.04))
        doc.add(L, Shape(circle(cx, cy, s * 0.45), fill="#FFFFFF", stroke=INK, width=s * 0.03))
        from .clipshape import clip
        for sh in clip([Shape(rect(cx - s, cy - s, s * 2, s), fill="#D62839")], circle(cx, cy, s * 0.45)):
            doc.add(L, sh)
        doc.add(L, Shape(circle(cx, cy, s * 0.45), fill=None, stroke=INK, width=s * 0.03))
        doc.add(L, Shape(rect(cx - s * 0.45, cy - s * 0.02, s * 0.9, s * 0.04), fill=INK))
        doc.add(L, Shape(ellipse(cx - s * 0.2, cy - s * 0.22, s * 0.1, s * 0.06, -0.6), fill="#FFFFFF"))
    elif it == "hook":
        pts = [(cx + s * 0.1, cy - s * 0.75), (cx + s * 0.1, cy + s * 0.3), (cx - s * 0.05, cy + s * 0.65), (cx - s * 0.35, cy + s * 0.6), (cx - s * 0.42, cy + s * 0.3),
               (cx - s * 0.4, cy + s * 0.05)]
        doc.add(L, Shape(smooth_open(pts), stroke="#6E747C", width=s * 0.08, cap="round"))
        doc.add(L, Shape(polygon([(cx - s * 0.4, cy + s * 0.02), (cx - s * 0.48, cy + s * 0.2), (cx - s * 0.36, cy + s * 0.14)]), fill="#6E747C"))
        doc.add(L, Shape(circle(cx + s * 0.1, cy - s * 0.82, s * 0.09), fill=None, stroke="#6E747C", width=s * 0.05))
        doc.add(L, Shape(smooth_open([(cx + s * 0.1, cy - s * 0.9), (cx + s * 0.2, cy - s * 1.05), (cx + s * 0.4, cy - s * 1.1)]), stroke="#4A4A50", width=s * 0.015))
    elif it == "reel":
        doc.add(L, Shape(rounded_rect(cx - s * 0.55, cy - s * 0.35, s * 0.55, s * 0.7, s * 0.12), fill="#2E3440"))
        doc.add(L, Shape(rounded_rect(cx - s * 0.85, cy - s * 0.25, s * 0.35, s * 0.5, s * 0.06), fill="#B9BEC5"))
        for k in range(6):
            doc.add(L, Shape(rect(cx - s * 0.84, cy - s * 0.2 + k * s * 0.07, s * 0.33, s * 0.03), fill="#D9DDE2"))
        doc.add(L, Shape(smooth_open([(cx - s * 0.85, cy - s * 0.3), (cx - s * 0.95, cy), (cx - s * 0.85, cy + s * 0.3)]), stroke="#8A9099", width=s * 0.035))
        doc.add(L, Shape(polygon([(cx - s * 0.28, cy - s * 0.35), (cx - s * 0.2, cy - s * 0.75), (cx + s * 0.25, cy - s * 0.75)], closed=False), stroke="#2E3440",
                         width=s * 0.1, cap="round"))
        doc.add(L, Shape(rounded_rect(cx - s * 0.05, cy - s * 0.85, s * 0.6, s * 0.12, s * 0.06), fill="#2E3440"))
        doc.add(L, Shape(polygon([(cx, cy), (cx + s * 0.45, cy + s * 0.35)], closed=False), stroke="#B9BEC5", width=s * 0.06, cap="round"))
        doc.add(L, Shape(ellipse(cx + s * 0.5, cy + s * 0.42, s * 0.08, s * 0.14, -0.6), fill="#D62839"))
        doc.add(L, Shape(circle(cx - s * 0.02, cy, s * 0.1), fill="#B9BEC5"))
    elif it == "rod":
        a = -0.75
        x0, y0 = cx - s * 0.65, cy + s * 0.75
        x1, y1 = x0 + math.cos(a) * s * 1.7, y0 + math.sin(a) * s * 1.7
        doc.add(L, Shape(_taper_line(x0, y0, x1, y1, s * 0.07, s * 0.015), fill="#2E3440"))
        doc.add(L, Shape(_taper_line(x0, y0, x0 + math.cos(a) * s * 0.4, y0 + math.sin(a) * s * 0.4, s * 0.09, s * 0.08), fill="#8A5A2B"))
        for t in (0.45, 0.62, 0.78, 0.92):
            gx, gy = x0 + math.cos(a) * s * 1.7 * t, y0 + math.sin(a) * s * 1.7 * t
            doc.add(L, Shape(circle(gx + s * 0.03, gy + s * 0.04, s * 0.03), fill=None, stroke="#B9BEC5", width=s * 0.012))
        doc.add(L, Shape(circle(x0 + math.cos(a) * s * 0.5 + s * 0.08, y0 + math.sin(a) * s * 0.5 + s * 0.1, s * 0.12), fill="#B9BEC5"))
        doc.add(L, Shape(smooth_open([(x1, y1), (x1 + s * 0.12, y1 + s * 0.5), (x1 + s * 0.05, y1 + s * 0.95)]), stroke="#4A4A50", width=s * 0.012))
        doc.add(L, Shape(smooth_open([(x1 + s * 0.05, y1 + s * 0.95), (x1 + s * 0.05, y1 + s * 1.1), (x1 - s * 0.05, y1 + s * 1.15), (x1 - s * 0.08, y1 + s * 1.05)]),
                         stroke="#6E747C", width=s * 0.025))
    elif it == "fish":
        body = _fish_body(cx, cy, s, 0.0)
        col = rng.choice(["#6E8B3D", "#3F7F8C", "#8C6B3F"])
        from .clipshape import clip
        doc.add(L, Shape(body, fill=col))
        for sh in clip([Shape(rect(cx - s, cy + s * 0.02, s * 2, s), fill=mix(col, "#FFFFFF", 0.55))] +
                       [Shape(ellipse(cx - s * 0.2 + k * s * 0.2, cy - s * 0.05, s * 0.05, s * 0.12), fill=shade(col, -0.25)) for k in range(4)], body):
            doc.add(L, sh)
        doc.add(L, Shape(smooth_closed([(cx - s * 0.25, cy - s * 0.32), (cx - s * 0.05, cy - s * 0.55), (cx + s * 0.3, cy - s * 0.25)], 0.4), fill=shade(col, -0.2)))
        doc.add(L, Shape(body, fill=None, stroke=shade(col, -0.45), width=s * 0.025))
        doc.add(L, Shape(circle(cx - s * 0.5, cy - s * 0.08, s * 0.06), fill="#FFFFFF"))
        doc.add(L, Shape(circle(cx - s * 0.5, cy - s * 0.08, s * 0.03), fill=INK))
        doc.add(L, Shape(smooth_open([(cx - s * 0.35, cy - s * 0.2), (cx - s * 0.3, cy), (cx - s * 0.35, cy + s * 0.15)]), stroke=shade(col, -0.45), width=s * 0.02))
    else:  # soft plastic worm
        pts = [(cx - s * 0.7 + s * 1.4 * t, cy + math.sin(t * math.tau * 1.3) * s * 0.25) for t in [i / 30 for i in range(31)]]
        doc.add(L, Shape(_taper_pts(pts, s * 0.16, s * 0.05), fill="#7B2CBF"))
        for k in range(4):
            x, y = pts[6 + k]
            doc.add(L, Shape(circle(x, y, s * 0.085), fill=None, stroke="#9D5BD8", width=s * 0.015))


def _taper_pts(pts, w0, w1):
    from .refs8 import _taper
    return _taper(pts, w0, w1)


def _taper_line(x0, y0, x1, y1, w0, w1):
    return _taper_pts([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 10 for i in range(11)]], w0, w1)


def fishing_set(rng, W, H, pal=None):
    bg = rng.choice(["#FFFFFF", "#F3F6F4", "#E8F1F2", "#F6F1E7"])
    doc = Doc(W, H, bg)
    doc.layer("Tiles")
    doc.layer("Icons")
    items = ["spoon", "crankbait", "fly", "bobber", "hook", "reel", "rod", "fish", "worm"]
    rng.shuffle(items)
    tiles = rng.random() < 0.4
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.05)):
        s = min(cw, ch) * 0.36
        if tiles:
            doc.add("Tiles", Shape(circle(cx, cy, s * 1.3), fill=mix("#3F7F8C", bg, 0.88)))
        _fishing_item(doc, items[i], cx, cy, s, rng)
    title = ("Set of Fishing Tackle Icons, Spoon Lure, Crankbait, Fly, Bobber, Hook, Reel, Rod, Bass Fish and Soft Plastic Worm, Angling "
             "Vector Elements")
    return doc, _info("fishing_set", "Fishing Tackle Set", title, ["Set of Fishing Tackle", "Fishing Lures and Tackle", "Fishing Icons Set"],
                      "Nine pieces of fishing tackle and a fish.",
                      ["fishing", "fishing lure", "tackle", "bait", "hook", "bobber", "fishing rod", "reel", "fly fishing", "bass", "angling",
                       "fisherman", "outdoor", "set", "icons"], ["#3F7F8C", "#D62839", "#B7D84B"], bg)


# ---------------------------------------------------------------- tattoo flash
TAT = {"red": "#C8322B", "green": "#2E7D4F", "yellow": "#E8B83A", "teal": "#2A8C8C", "navy": "#1F3A5F", "skin": "#F3E9D2"}


def _tat_item(doc, F, it, cx, cy, s, word):
    L = "Flash"
    lw = s * 0.055
    T = TAT
    if it == "swallow":
        wing_l = smooth_closed([(cx - s * 0.05, cy - s * 0.1), (cx - s * 0.5, cy - s * 0.55), (cx - s * 0.95, cy - s * 0.62), (cx - s * 0.75, cy - s * 0.4),
                                (cx - s * 0.85, cy - s * 0.3), (cx - s * 0.5, cy - s * 0.15), (cx - s * 0.2, cy + s * 0.05)], 0.3)
        wing_r = smooth_closed([(cx + s * 0.05, cy - s * 0.05), (cx + s * 0.45, cy - s * 0.6), (cx + s * 0.9, cy - s * 0.75), (cx + s * 0.72, cy - s * 0.5),
                                (cx + s * 0.8, cy - s * 0.38), (cx + s * 0.45, cy - s * 0.2), (cx + s * 0.15, cy + s * 0.08)], 0.3)
        body = smooth_closed([(cx - s * 0.32, cy - s * 0.05), (cx - s * 0.12, cy - s * 0.2), (cx + s * 0.25, cy - s * 0.05), (cx + s * 0.45, cy + s * 0.3),
                              (cx + s * 0.7, cy + s * 0.75), (cx + s * 0.4, cy + s * 0.5), (cx + s * 0.35, cy + s * 0.78), (cx + s * 0.15, cy + s * 0.35),
                              (cx - s * 0.2, cy + s * 0.15)], 0.25)
        for p, c in ((wing_l, T["navy"]), (wing_r, T["navy"]), (body, T["navy"])):
            doc.add(L, Shape(p, fill=c, stroke=INK, width=lw, join="round"))
        doc.add(L, Shape(smooth_closed([(cx - s * 0.3, cy - s * 0.02), (cx - s * 0.05, cy + s * 0.05), (cx - s * 0.12, cy + s * 0.16)], 0.4), fill=T["red"]))
        doc.add(L, Shape(smooth_closed([(cx - s * 0.05, cy + s * 0.05), (cx + s * 0.3, cy + s * 0.2), (cx + s * 0.15, cy + s * 0.3), (cx - s * 0.1, cy + s * 0.18)], 0.4),
                         fill=T["skin"]))
        doc.add(L, Shape(polygon([(cx - s * 0.32, cy - s * 0.06), (cx - s * 0.45, cy - s * 0.02), (cx - s * 0.32, cy + s * 0.02)]), fill=INK))
        doc.add(L, Shape(circle(cx - s * 0.18, cy - s * 0.08, s * 0.035), fill=INK))
        for k in range(3):
            doc.add(L, Shape(smooth_open([(cx - s * (0.35 + k * 0.15), cy - s * (0.3 + k * 0.08)), (cx - s * (0.55 + k * 0.12), cy - s * (0.42 + k * 0.05))]),
                             stroke=T["teal"], width=lw * 0.6, cap="round"))
            doc.add(L, Shape(smooth_open([(cx + s * (0.3 + k * 0.15), cy - s * (0.3 + k * 0.1)), (cx + s * (0.5 + k * 0.12), cy - s * (0.45 + k * 0.07))]),
                             stroke=T["teal"], width=lw * 0.6, cap="round"))
    elif it == "anchor":
        parts = [rect(cx - s * 0.07, cy - s * 0.55, s * 0.14, s * 1.2), rect(cx - s * 0.4, cy - s * 0.42, s * 0.8, s * 0.11)]
        ring = _difference(circle(cx, cy - s * 0.7, s * 0.17), [circle(cx, cy - s * 0.7, s * 0.09)])
        from .outline import _stroke_polys, _to_path
        arc = [(cx + math.cos(a) * s * 0.6, cy + s * 0.05 + math.sin(a) * s * 0.6) for a in [math.pi * 0.1 + i * math.pi * 0.8 / 30 for i in range(31)]]
        arm = _to_path(_stroke_polys(Shape(polygon(arc, closed=False), stroke="#000", width=s * 0.13, cap="butt"), 1.0))
        flukes = [polygon([(x, y - s * 0.02), (x + d * s * 0.05, y - s * 0.3), (x - d * s * 0.22, y + s * 0.02)]) for x, y, d in
                  ((arc[0][0], arc[0][1], 1), (arc[-1][0], arc[-1][1], -1))]
        shape = _union_paths(parts + [ring, arm] + flukes + [circle(cx + d * s * 0.42, cy - s * 0.365, s * 0.08) for d in (-1, 1)])
        doc.add(L, Shape(shape, fill=T["teal"], stroke=INK, width=lw, evenodd=True, join="round"))
        rope = [(cx + math.sin(t * 9) * s * 0.18, cy - s * 0.5 + t * s * 0.95) for t in [i / 40 for i in range(41)]]
        doc.add(L, Shape(smooth_open(rope), stroke=INK, width=s * 0.07, cap="round"))
        doc.add(L, Shape(smooth_open(rope), stroke=T["yellow"], width=s * 0.04, cap="round"))
    elif it == "rose":
        for d in (-1, 1):
            from .refs7 import _lens
            leaf = _lens(cx + d * s * 0.3, cy + s * 0.35, math.pi / 2 - d * 0.9, s * 0.6, s * 0.16)
            doc.add(L, Shape(leaf, fill=T["green"], stroke=INK, width=lw))
            doc.add(L, Shape(polygon([(cx + d * s * 0.3, cy + s * 0.35), (cx + d * s * 0.3 + math.cos(math.pi / 2 - d * 0.9) * s * 0.5,
                                                                           cy + s * 0.35 + math.sin(math.pi / 2 - d * 0.9) * s * 0.5)], closed=False),
                             stroke=INK, width=lw * 0.5))
        doc.add(L, Shape(smooth_closed([(cx - s * 0.6, cy - s * 0.1), (cx - s * 0.45, cy - s * 0.55), (cx, cy - s * 0.62), (cx + s * 0.45, cy - s * 0.55),
                                        (cx + s * 0.6, cy - s * 0.1), (cx + s * 0.45, cy + s * 0.35), (cx, cy + s * 0.45), (cx - s * 0.45, cy + s * 0.35)], 0.35),
                         fill=T["red"], stroke=INK, width=lw))
        for k, (a0, r0) in enumerate(((0.3, 0.45), (2.4, 0.38), (4.3, 0.3), (0.9, 0.22))):
            pts = [(cx + math.cos(a0 + t * 2.2) * s * r0 * (1 - 0.25 * t), cy - s * 0.08 + math.sin(a0 + t * 2.2) * s * r0 * 0.85 * (1 - 0.25 * t))
                   for t in [i / 14 for i in range(15)]]
            doc.add(L, Shape(smooth_open(pts), stroke=INK, width=lw * 0.7, cap="round"))
        doc.add(L, Shape(smooth_open([(cx - s * 0.12, cy - s * 0.1), (cx, cy - s * 0.22), (cx + s * 0.1, cy - s * 0.06), (cx, cy + s * 0.02)]), stroke=INK,
                         width=lw * 0.7))
        doc.add(L, Shape(smooth_open([(cx - s * 0.3, cy - s * 0.4), (cx - s * 0.15, cy - s * 0.48)]), stroke="#FFFFFF", width=lw * 0.6, cap="round"))
    elif it == "heart":
        hp = [(cx + s * 0.75 * 16 * math.sin(t) ** 3 / 17, cy - s * 0.1 - s * 0.75 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
              for t in [math.tau * q / 80 for q in range(80)]]
        doc.add(L, Shape(polygon(hp), fill=T["red"], stroke=INK, width=lw))
        doc.add(L, Shape(smooth_open([(cx - s * 0.45, cy - s * 0.45), (cx - s * 0.3, cy - s * 0.58)]), stroke="#FFFFFF", width=lw * 0.8, cap="round"))
        y = cy + s * 0.05
        for d in (-1, 1):
            doc.add(L, Shape(polygon([(cx + d * s * 0.7, y - s * 0.05), (cx + d * s * 1.0, y - s * 0.05), (cx + d * s * 0.88, y + s * 0.1), (cx + d * s * 1.0, y + s * 0.25),
                                      (cx + d * s * 0.7, y + s * 0.25)]), fill=shade(T["skin"], -0.12), stroke=INK, width=lw * 0.8))
        band = smooth_closed([(cx - s * 0.8, y - s * 0.15), (cx, y - s * 0.22), (cx + s * 0.8, y - s * 0.15), (cx + s * 0.8, y + s * 0.15), (cx, y + s * 0.08),
                              (cx - s * 0.8, y + s * 0.15)], 0.3)
        doc.add(L, Shape(band, fill=T["skin"], stroke=INK, width=lw * 0.8))
        for sh in F.text("bebas", word, cx, y - s * 0.03, s * 0.2, s * 1.3, INK, keep_case=True)[0]:
            doc.add(L, sh)
    elif it == "star":
        for k in range(5):
            a = -math.pi / 2 + k * math.tau / 5
            tip = (cx + math.cos(a) * s * 0.85, cy + s * 0.05 + math.sin(a) * s * 0.85)
            for side, col in ((-1, T["red"]), (1, T["navy"])):
                b = a + side * math.pi / 5
                inner = (cx + math.cos(b) * s * 0.34, cy + s * 0.05 + math.sin(b) * s * 0.34)
                doc.add(L, Shape(polygon([(cx, cy + s * 0.05), tip, inner]), fill=col, stroke=INK, width=lw * 0.8, join="round"))
    elif it == "dagger":
        blade = polygon([(cx - s * 0.1, cy - s * 0.3), (cx + s * 0.1, cy - s * 0.3), (cx + s * 0.08, cy + s * 0.55), (cx, cy + s * 0.9), (cx - s * 0.08, cy + s * 0.55)])
        doc.add(L, Shape(blade, fill="#D9DDE2", stroke=INK, width=lw))
        doc.add(L, Shape(polygon([(cx, cy - s * 0.25), (cx, cy + s * 0.7)], closed=False), stroke="#9AA3AE", width=lw * 0.6))
        doc.add(L, Shape(smooth_closed([(cx - s * 0.45, cy - s * 0.35), (cx, cy - s * 0.28), (cx + s * 0.45, cy - s * 0.35), (cx + s * 0.4, cy - s * 0.25),
                                        (cx, cy - s * 0.2), (cx - s * 0.4, cy - s * 0.25)], 0.3), fill=T["yellow"], stroke=INK, width=lw))
        doc.add(L, Shape(rounded_rect(cx - s * 0.08, cy - s * 0.75, s * 0.16, s * 0.42, s * 0.05), fill=T["red"], stroke=INK, width=lw))
        doc.add(L, Shape(circle(cx, cy - s * 0.82, s * 0.1), fill=T["yellow"], stroke=INK, width=lw))
        for k in range(3):
            doc.add(L, Shape(polygon([(cx - s * 0.08, cy - s * (0.68 - k * 0.11)), (cx + s * 0.08, cy - s * (0.64 - k * 0.11))], closed=False), stroke=INK,
                             width=lw * 0.5))
        for d, ln in ((-1, 0.35), (1, 0.25)):                       # drops
            x, y = cx + d * s * 0.04, cy + s * 0.9 + ln * s
            doc.add(L, Shape(smooth_closed([(x, y - s * 0.12), (x + s * 0.06, y), (x, y + s * 0.06), (x - s * 0.06, y)], 0.5), fill=T["red"], stroke=INK, width=lw * 0.6))
    else:  # ship's wheel
        for k in range(8):
            a = math.tau * k / 8
            ex, ey = cx + math.cos(a) * s * 0.85, cy + math.sin(a) * s * 0.85
            doc.add(L, Shape(polygon([(cx, cy), (ex, ey)], closed=False), stroke=INK, width=s * 0.12, cap="round"))
            doc.add(L, Shape(polygon([(cx, cy), (ex, ey)], closed=False), stroke="#A86A32", width=s * 0.07, cap="round"))
        ring = _difference(circle(cx, cy, s * 0.62), [circle(cx, cy, s * 0.48)])
        doc.add(L, Shape(ring, fill="#A86A32", stroke=INK, width=lw, evenodd=True))
        doc.add(L, Shape(circle(cx, cy, s * 0.16), fill=T["yellow"], stroke=INK, width=lw))


def tattoo_flash(rng, W, H, pal=None):
    from . import fonts as F
    bg = rng.choice([TAT["skin"], "#FFFFFF", "#EFE6D2"])
    doc = Doc(W, H, bg)
    doc.layer("Flash")
    items = ["swallow", "anchor", "rose", "heart", "star", "dagger", "wheel"]
    rng.shuffle(items)
    items = items[:6]
    word = rng.choice(["MOM", "TRUE LOVE", "FOREVER", "LUCKY", "HOME"])
    for i, (cx, cy, cw, ch) in enumerate(_grid(6, W, H, 0.06)):
        s = min(cw, ch) * 0.36
        _tat_item(doc, F, items[i], cx, cy - s * 0.05, s, word)
    title = ("Old School Tattoo Flash Set, Swallow, Anchor, Rose, Heart with Banner, Nautical Star, Dagger and Ship's Wheel, Traditional "
             "Sailor Tattoo Vector Designs")
    return doc, _info("tattoo_flash", "Old School Tattoo Flash Set", title, ["Old School Tattoo Flash", "Traditional Tattoo Set",
                                                                            "Sailor Tattoo Designs"],
                      "Old-school tattoo flash: swallow, anchor, rose, heart with a banner, nautical star, dagger and ship's wheel.",
                      ["tattoo", "old school", "traditional tattoo", "tattoo flash", "swallow", "anchor", "rose", "heart", "nautical star",
                       "dagger", "sailor", "vintage", "retro", "set", "design"], [TAT["red"], TAT["teal"], TAT["yellow"]], bg)


STYLES = {"western_set": "Wild West icons", "bowling_darts": "Bowling and darts", "fishing_set": "Fishing tackle set",
          "tattoo_flash": "Old-school tattoo flash"}
GENERATORS = {k: globals()[k] for k in STYLES}
