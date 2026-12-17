"""Dark, glowing cyber and crypto backgrounds:
- binary_lock: a wireframe padlock in the middle of a tunnel of binary digits laid round in rings;
- binary_shape: a sheet of binary code in perspective, brighter inside a hidden shape (padlock, shield, key or
  fingerprint) so the shape shows through the code;
- password_screen: a login form seen close up and at an angle (password dots, fields, a forgot-password link);
- malware_room: a red room of code panels in perspective with a window bar and a big warning sign;
- digital_chain: chain links made of rings of glowing dots, the last link breaking up into a network mesh;
- crypto_coin: a gold coin standing on a dark trading screen of LED dots, candles and bars, with its reflection;
- ink_concept: warm, hand-inked concept art: a brushy black line drawing (head, light bulb, plant) with a white
  network of nodes, on a flat earthy colour."""
import math

from . import anim as _A

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, shade, mix, luminance
from . import fonts as _F

_GLYPH = {}


def _glyph(ch, key="montserrat_bold"):
    """Filled outline shapes of one character, cap height 100, centred on (0, 0)."""
    k = (ch, key)
    if k not in _GLYPH:
        _GLYPH[k] = [sh for sh in _F.text(key, ch, 0, 0, 100, None, "#FFFFFF", keep_case=True)[0]]
    return _GLYPH[k]


def _put(doc, layer, ch, x, y, size, ang, col, key="montserrat_bold", sx=1.0, sy=1.0, map_fn=None):
    k = size / 100
    ca, sa = math.cos(ang), math.sin(ang)

    def m(px, py):
        u, v = px * k * sx, py * k * sy
        X, Y = x + u * ca - v * sa, y + u * sa + v * ca
        return map_fn(X, Y) if map_fn else (X, Y)
    for g in _glyph(ch, key):
        doc.add(layer, Shape(g.path.map(m), fill=col, evenodd=g.evenodd))


def _radial(doc, W, H, cx, cy, c_mid, c_edge, n=36, sq=1.0, layer="Backdrop"):
    R = max(math.hypot(cx - x, (cy - y) / sq) for x in (0, W) for y in (0, H)) * 1.02
    doc.add(layer, Shape(rect(0, 0, W, H), fill=c_edge))
    for k in range(n, 0, -1):
        t = k / n
        doc.add(layer, Shape(ellipse(cx, cy, R * t, R * t * sq), fill=mix(c_mid, c_edge, t ** 0.85)))


def _lock_lines(doc, cx, cy, s, col, bg, layer="Lock", solid=False):
    """A wireframe padlock: shackle drawn as several parallel arcs, the body as an outlined box with a grid."""
    bw, bh = s * 0.8, s * 0.62
    by = cy - bh * 0.15
    for k in range(5):
        r = s * (0.27 + 0.025 * k)
        p = Path().M(cx - r, by).L(cx - r, by - s * 0.32)
        p.C(cx - r, by - s * 0.32 - r * 1.33, cx + r, by - s * 0.32 - r * 1.33, cx + r, by - s * 0.32).L(cx + r, by)
        doc.add(layer, Shape(p, stroke=mix(col, bg, 0.15 * k), width=s * 0.008))
    if solid:
        doc.add(layer, Shape(rounded_rect(cx - bw / 2, by, bw, bh, s * 0.04), fill=mix(bg, col, 0.15)))
    doc.add(layer, Shape(rounded_rect(cx - bw / 2, by, bw, bh, s * 0.04), stroke=col, width=s * 0.012))
    for k in range(1, 12):
        x = cx - bw / 2 + bw * k / 12
        doc.add(layer, Shape(Path().M(x, by + s * 0.02).L(x, by + bh - s * 0.02), stroke=mix(col, bg, 0.45), width=s * 0.004))
    for k in range(1, 6):
        y = by + bh * k / 6
        doc.add(layer, Shape(Path().M(cx - bw / 2 + s * 0.02, y).L(cx + bw / 2 - s * 0.02, y), stroke=mix(col, bg, 0.6), width=s * 0.003))
    doc.add(layer, Shape(circle(cx, by + bh * 0.42, s * 0.05), stroke=col, width=s * 0.01))
    doc.add(layer, Shape(Path().M(cx, by + bh * 0.47).L(cx, by + bh * 0.7), stroke=col, width=s * 0.014))


def _icon_lines(doc, kind, cx, cy, s, col, bg, layer="Icon"):
    """Glowing line icons for the middle of the tunnel."""
    w = s * 0.012
    def ln(p, k=1.0):
        doc.add(layer, Shape(p, stroke=mix(bg, col, 0.35), width=w * 3.2 * k))
        doc.add(layer, Shape(p, stroke=col, width=w * k))
    if kind == "lock":
        _lock_lines(doc, cx, cy, s, col, bg, layer)
    elif kind == "shield":
        p = Path().M(cx, cy - s * 0.5).C(cx + s * 0.2, cy - s * 0.4, cx + s * 0.32, cy - s * 0.4, cx + s * 0.4, cy - s * 0.4)
        p.C(cx + s * 0.4, cy, cx + s * 0.25, cy + s * 0.32, cx, cy + s * 0.5).C(cx - s * 0.25, cy + s * 0.32, cx - s * 0.4, cy, cx - s * 0.4, cy - s * 0.4)
        p.C(cx - s * 0.32, cy - s * 0.4, cx - s * 0.2, cy - s * 0.4, cx, cy - s * 0.5).Z()
        ln(p)
        ln(polygon([(cx - s * 0.16, cy), (cx - s * 0.03, cy + s * 0.14), (cx + s * 0.18, cy - s * 0.12)], closed=False), 1.3)
    elif kind == "key":
        ln(circle(cx - s * 0.22, cy, s * 0.17))
        ln(circle(cx - s * 0.22, cy, s * 0.06))
        ln(polygon([(cx - s * 0.05, cy), (cx + s * 0.42, cy), (cx + s * 0.42, cy + s * 0.12), (cx + s * 0.32, cy + s * 0.12),
                    (cx + s * 0.32, cy + s * 0.05), (cx + s * 0.22, cy + s * 0.05), (cx + s * 0.22, cy + s * 0.12)], closed=False))
    elif kind == "finger":
        for k in range(7):
            r = s * (0.08 + 0.055 * k)
            a0, a1 = math.pi * (1.1 - 0.02 * k), math.pi * (1.95 + 0.03 * k)
            pts = [(cx + math.cos(a) * r * 0.8, cy + s * 0.1 + math.sin(a) * r) for a in [a0 + (a1 - a0) * i / 20 for i in range(21)]]
            pts += [(pts[-1][0], pts[-1][1] + r * 0.4 * (k % 3 != 0))]
            ln(smooth_open(pts), 0.8)
    elif kind == "eye":
        p = Path().M(cx - s * 0.45, cy).C(cx - s * 0.2, cy - s * 0.32, cx + s * 0.2, cy - s * 0.32, cx + s * 0.45, cy)
        p.C(cx + s * 0.2, cy + s * 0.32, cx - s * 0.2, cy + s * 0.32, cx - s * 0.45, cy).Z()
        ln(p)
        ln(circle(cx, cy, s * 0.15))
        doc.add(layer, Shape(circle(cx, cy, s * 0.06), fill=col))
    elif kind == "cloud":
        p = Path().M(cx - s * 0.38, cy + s * 0.15).C(cx - s * 0.5, cy + s * 0.15, cx - s * 0.5, cy - s * 0.08, cx - s * 0.32, cy - s * 0.08)
        p.C(cx - s * 0.3, cy - s * 0.3, cx - s * 0.02, cy - s * 0.35, cx + s * 0.06, cy - s * 0.18)
        p.C(cx + s * 0.2, cy - s * 0.28, cx + s * 0.38, cy - s * 0.15, cx + s * 0.34, cy - s * 0.02)
        p.C(cx + s * 0.5, cy, cx + s * 0.5, cy + s * 0.15, cx + s * 0.36, cy + s * 0.15).Z()
        ln(p)
        ln(polygon([(cx, cy + s * 0.05), (cx, cy + s * 0.3)], closed=False))
        ln(polygon([(cx - s * 0.07, cy + s * 0.12), (cx, cy + s * 0.04), (cx + s * 0.07, cy + s * 0.12)], closed=False))
    else:                                                     # hooded hacker with a plain mask
        _hacker(doc, cx, cy + s * 0.05, s * 0.95, col, bg, layer, line=True)


def _hacker(doc, cx, cy, s, col, bg, layer, line=False):
    """An original hooded figure: hood and shoulders, a smooth blank mask with two eye slits."""
    hood = Path().M(cx - s * 0.5, cy + s * 0.5).C(cx - s * 0.48, cy + s * 0.2, cx - s * 0.36, cy + s * 0.12, cx - s * 0.3, cy + s * 0.05)
    hood.C(cx - s * 0.36, cy - s * 0.3, cx - s * 0.2, cy - s * 0.5, cx, cy - s * 0.5).C(cx + s * 0.2, cy - s * 0.5, cx + s * 0.36, cy - s * 0.3, cx + s * 0.3, cy + s * 0.05)
    hood.C(cx + s * 0.36, cy + s * 0.12, cx + s * 0.48, cy + s * 0.2, cx + s * 0.5, cy + s * 0.5).Z()
    face = Path().M(cx, cy - s * 0.32).C(cx + s * 0.16, cy - s * 0.32, cx + s * 0.18, cy - s * 0.1, cx + s * 0.16, cy + s * 0.02)
    face.C(cx + s * 0.13, cy + s * 0.18, cx + s * 0.06, cy + s * 0.24, cx, cy + s * 0.24).C(cx - s * 0.06, cy + s * 0.24, cx - s * 0.13, cy + s * 0.18, cx - s * 0.16, cy + s * 0.02)
    face.C(cx - s * 0.18, cy - s * 0.1, cx - s * 0.16, cy - s * 0.32, cx, cy - s * 0.32).Z()
    eyes = [ellipse(cx + sx * s * 0.07, cy - s * 0.1, s * 0.045, s * 0.018, sx * 0.25) for sx in (-1, 1)]
    if line:
        for p_ in (hood, face):
            doc.add(layer, Shape(p_, stroke=mix(bg, col, 0.35), width=s * 0.036))
            doc.add(layer, Shape(p_, stroke=col, width=s * 0.012))
        for e in eyes:
            doc.add(layer, Shape(e, fill=col))
    else:
        doc.add(layer, Shape(hood, fill=shade(bg, -0.4)))
        doc.add(layer, Shape(face, fill=col))
        for e in eyes:
            doc.add(layer, Shape(e, fill=shade(bg, -0.5)))


SCHEMES = [("#030B1A", "#0A2A4A", "#7FF7FF"), ("#02061A", "#0B1E5B", "#5BA8FF"), ("#05080F", "#10304A", "#38F5C8"),
           ("#0B0418", "#2A0B4A", "#D58BFF"), ("#020D0A", "#0B3B2A", "#5CFF9D")]


# ======================================================================== binary lock
def binary_lock(rng, W, H, pal):
    bg, mid, ink = rng.choice(SCHEMES)
    doc = Doc(W, H, bg)
    s = min(W, H)
    cx, cy = W / 2, H / 2
    _radial(doc, W, H, cx, cy, mid, bg, sq=0.8)
    r0 = s * 0.21
    R = math.hypot(W, H) * 0.56
    r = r0
    ring = 0
    square = rng.random() < 0.3
    ink2 = rng.choice([None, None, "#FFFFFF", "#FF4FA3", "#FFD166"])
    swirl = rng.choice([0.0, 0.0, 0.08, -0.08])
    while r < R * (1.3 if square else 1.0):
        size = r * 0.085
        n = int(2 * math.pi * r / (size * 0.82))
        a0 = rng.uniform(0, math.tau)
        bright = 0.35 + 0.65 * min(1, (r - r0) / (s * 0.5))
        spin = 0.0
        if _A.t() is not None:                               # videos: neighbouring rings turn in opposite directions, light pulses outward
            spin = math.tau * _A.t() * (1 if ring % 2 == 0 else -1)
        for i in range(n):
            a = a0 + i * math.tau / n + ring * swirl + spin
            ch = "1" if rng.random() < 0.5 else "0"
            if rng.random() < 0.06:
                continue
            c = mix(ink, ink2, (r - r0) / R) if ink2 else ink
            col = mix(bg, c, bright * rng.uniform(0.75, 1.0))
            if _A.t() is not None:
                col = mix(col, mix(c, "#FFFFFF", 0.4), 0.55 * max(0.0, _A.wave(1, -(r - r0) / (s * 0.6))) ** 3)
            if square:                                     # rings as squares: points on a square of "radius" r
                t = (a % math.tau) / math.tau * 4
                side, f = int(t), t - int(t)
                px, py = [(-1 + 2 * f, -1), (1, -1 + 2 * f), (1 - 2 * f, 1), (-1, 1 - 2 * f)][side]
                ang = [0, math.pi / 2, math.pi, -math.pi / 2][side]
                _put(doc, f"Ring {ring % 3}", ch, cx + px * r * 0.85, cy + py * r * 0.85, size, ang, col)
            else:
                _put(doc, f"Ring {ring % 3}", ch, cx + math.cos(a) * r, cy + math.sin(a) * r, size, a + math.pi / 2, col)
        r += size * 1.35
        ring += 1
    for k in range(18, 0, -1):                                # dark well in the middle
        doc.add("Well", Shape(circle(cx, cy, r0 * 0.95 * k / 18 + r0 * 0.05), fill=mix(bg, mid, 0.25 * (k / 18) ** 3)))
    icon = rng.choice(["lock", "lock", "shield", "key", "finger", "eye", "cloud", "hacker"])
    _icon_lines(doc, icon, cx, cy, s * 0.26, mix(ink, "#FFFFFF", 0.4), bg)
    name = {"lock": "Padlock", "shield": "Shield", "key": "Key", "finger": "Fingerprint", "eye": "Eye", "cloud": "Cloud Upload",
            "hacker": "Hooded Hacker"}[icon]
    return doc, {"kind": "background", "style": "binary_lock", "subject": f"{name} in a Tunnel of Binary Code",
                 "motifs": [name.lower(), "binary code", "tunnel", "data protection"],
                 "tags": ["cyber security", "encryption", "data protection", "privacy", "binary", "lock", "network security", "technology"],
                 "colors": [ink, mid], "bg": bg, "size_class": "large_digital", "tech": True}


# ======================================================================== binary shape
def _shape_test(kind, s):
    """A test (u, v) -> inside? for a shape centred at 0 in plane units, size s."""
    if kind == "lock":
        def f(u, v):
            body = -0.4 * s < u < 0.4 * s and -0.05 * s < v < 0.55 * s
            r = math.hypot(u, v + 0.05 * s)
            shackle = v < -0.05 * s and 0.2 * s < r < 0.32 * s
            legs = (0.2 * s < abs(u) < 0.32 * s) and -0.05 * s <= v < 0.0
            hole = math.hypot(u, v - 0.2 * s) < 0.06 * s or (abs(u) < 0.025 * s and 0.2 * s < v < 0.38 * s)
            return (body and not hole) or shackle or legs
        return f
    if kind == "shield":
        def f(u, v):
            if v < -0.45 * s or v > 0.55 * s:
                return False
            half = 0.42 * s if v < 0.05 * s else 0.42 * s * (1 - ((v - 0.05 * s) / (0.5 * s)) ** 1.5)
            return abs(u) < half
        return f
    if kind == "key":
        def f(u, v):
            ring = 0.08 * s < math.hypot(u + 0.32 * s, v) < 0.22 * s
            shaft = -0.12 * s < u < 0.48 * s and abs(v) < 0.04 * s
            teeth = (0.28 * s < u < 0.34 * s or 0.4 * s < u < 0.46 * s) and 0.04 * s <= v < 0.14 * s
            return ring or shaft or teeth
        return f

    if kind == "hacker":                                     # hooded figure, blank mask with eye slits (the mask is code too)
        def f(u, v):
            hood = (u / (0.33 * s)) ** 2 + ((v + 0.05 * s) / (0.45 * s)) ** 2 < 1
            shoulders = v > 0.25 * s and abs(u) < 0.5 * s - (0.55 * s - v) * 0.0
            face = (u / (0.16 * s)) ** 2 + ((v + 0.03 * s) / (0.27 * s)) ** 2 < 1
            eye = any(((u - sx * 0.07 * s) / (0.05 * s)) ** 2 + ((v + 0.08 * s) / (0.02 * s)) ** 2 < 1 for sx in (-1, 1))
            return ((hood or shoulders) and not face) or (face and eye)
        return f
    if kind == "skull":
        def f(u, v):
            head = (u / (0.36 * s)) ** 2 + ((v + 0.08 * s) / (0.36 * s)) ** 2 < 1 and v < 0.2 * s
            jaw = abs(u) < 0.2 * s and 0.1 * s <= v < 0.42 * s
            eyes = any(((u - sx * 0.14 * s) / (0.1 * s)) ** 2 + ((v + 0.02 * s) / (0.1 * s)) ** 2 < 1 for sx in (-1, 1))
            nose = abs(u) < 0.04 * s * (1 - (v - 0.1 * s) / (0.12 * s)) and 0.1 * s < v < 0.22 * s
            teeth = 0.3 * s < v < 0.42 * s and int((u + 0.2 * s) / (0.08 * s)) % 2 == 1
            return (head or jaw) and not (eyes or nose or teeth)
        return f
    if kind == "eye":
        def f(u, v):
            lens = abs(v) < 0.25 * s * (1 - (u / (0.5 * s)) ** 2) if abs(u) < 0.5 * s else False
            r = math.hypot(u, v)
            return (lens and not (0.13 * s < r < 0.17 * s)) and not r < 0.06 * s
        return f
    if kind == "cloud":
        def f(u, v):
            blobs = [(-0.2, 0.05, 0.18), (0.0, -0.08, 0.24), (0.22, 0.04, 0.17)]
            return any(((u - bx * s) ** 2 + (v - by * s) ** 2) < (r * s) ** 2 for bx, by, r in blobs) or (abs(u) < 0.38 * s and 0.0 < v < 0.2 * s)
        return f

    def f(u, v):                                             # fingerprint: concentric ridges in an oval
        d = math.hypot(u / 0.75, v)
        if d > 0.5 * s:
            return False
        return int((d + 0.02 * s * math.sin(u / s * 9)) / (0.035 * s)) % 2 == 0
    return f


def binary_shape(rng, W, H, pal):
    bg, mid, ink = rng.choice(SCHEMES + [("#00041A", "#001A7A", "#3D7BFF"), ("#140202", "#4A0B0B", "#FF4D4D")])
    doc = Doc(W, H, bg)
    s = min(W, H)
    kind = rng.choice(["lock", "shield", "key", "finger", "hacker", "hacker", "skull", "eye", "cloud"])
    # plane: u to the right, v down, tilted back; camera from the front, a little above
    yaw = rng.uniform(-0.35, 0.35)
    pitch = rng.uniform(0.35, 0.7)
    f = W * 0.9
    dist = 2.6

    def proj(u, v):
        x = u * math.cos(yaw)
        z = dist + u * math.sin(yaw) - v * math.sin(pitch)        # the top of the sheet leans away from us
        y = v * math.cos(pitch)
        return W / 2 + x * f / z, H * 0.5 + y * f / z
    inside = _shape_test(kind, 1.75)
    du = 0.05
    nu, nv = int(7.0 / du), int(5.0 / (du * 1.4))
    off = (rng.uniform(-0.25, 0.25), rng.uniform(-0.1, 0.15))
    for j in range(nv):
        v = -2.3 + j * du * 1.4
        for i in range(nu):
            u = -3.5 + i * du
            x, y = proj(u, v)
            if not (-s * 0.05 < x < W + s * 0.05 and -s * 0.05 < y < H + s * 0.05):
                continue
            hit = inside(u - off[0], v - off[1])
            z = dist + u * math.sin(yaw) - v * math.sin(pitch)
            if z < 0.4:
                continue
            near = max(0.0, min(1.0, (dist + 1.6 - z) / 3.2))
            b = (1.0 if hit else 0.3) * (0.5 + 0.5 * near) * (rng.uniform(0.6, 1.0) if not hit else 1.0)
            col = mix(bg, mix(ink, "#FFFFFF", 0.3 if hit else 0.0), b)
            ch = "1" if rng.random() < 0.5 else "0"
            size = du * 0.85 * f / z
            _put(doc, "Code" if not hit else "Shape", ch, x, y, size, 0, col, sx=0.9, sy=1.0 * math.cos(pitch) + 0.25)
    return doc, {"kind": "background", "style": "binary_shape", "subject": f"Binary Code Background with Hidden {({'finger': 'Fingerprint', 'hacker': 'Hooded Hacker'}).get(kind, kind.title())} Shape",
                 "motifs": ["binary code", {"lock": "padlock", "shield": "shield", "key": "key", "finger": "fingerprint", "hacker": "hooded hacker",
                                            "skull": "skull", "eye": "eye", "cloud": "cloud"}[kind], "perspective"],
                 "tags": ["cyber security", "data", "encryption", "binary", "digital", "code", "privacy", "technology"],
                 "colors": [ink, mid], "bg": bg, "size_class": "large_digital", "tech": True}


# ======================================================================== password screen
def password_screen(rng, W, H, pal):
    from .finance7 import place
    bg0, bg1, ink = rng.choice([("#062A5C", "#0E4C9C", "#DDEBFF"), ("#081A33", "#174A7E", "#CFE6FF"), ("#14093A", "#3A1F8A", "#E6DCFF"),
                                ("#04263A", "#0D5C7A", "#D6F6FF"), ("#0D0D10", "#26262E", "#E8E8F0"), ("#E9EEF5", "#FFFFFF", "#1F3A5F")])
    doc = Doc(W, H, bg0)
    s = min(W, H)
    w, h = 2000.0, 1300.0
    ui = Doc(int(w), int(h), bg0)
    for k in range(30):
        ui.add("Screen", Shape(rect(0, h * k / 30, w, h - h * k / 30), fill=mix(bg1, bg0, k / 29)))
    for k in range(4):                                         # soft folds of light across the screen
        y0 = h * rng.uniform(0, 1)
        ui.add("Screen", Shape(polygon([(0, y0), (w, y0 - h * 0.3), (w, y0 - h * 0.3 + h * 0.12), (0, y0 + h * 0.12)]),
                               fill=mix(bg1, "#FFFFFF" if luminance(bg0) < 0.5 else "#000000", 0.04)))
    dot = mix(ink, "#FFFFFF", 0.5) if luminance(bg0) < 0.5 else ink
    layout = rng.choice(["form", "form", "card", "pin"])
    if layout == "form":
        labels = rng.choice([["Username", "Password"], ["Email", "Password"], ["Password", "Confirm password"]])
        acc = rng.choice(["#2F80ED", "#22C55E", "#7C3AED", "#F97316", "#EC4899"])
        x0, x1 = w * 0.3, w * 0.72                         # the tilted panel shows about 16-78% x 20-79%: stay inside
        for k, lab in enumerate(labels):
            y = h * (0.24 + 0.2 * k)
            tsh, tw_ = _F.text("josefin", lab, 0, 0, 38, 600, mix(ink, bg1, 0.15), keep_case=True)[:2]
            for sh in tsh:
                ui.add("Text", sh.moved(x0 + tw_ / 2, y))
            ui.add("Fields", Shape(rounded_rect(x0, y + 34, x1 - x0, 104, 22), fill=mix(bg1, ink, 0.06), stroke=mix(ink, bg1, 0.45), width=5))
            if "Password" in lab or "password" in lab:
                n = rng.randint(8, 12)
                for i in range(n):
                    ui.add("Dots", Shape(circle(x0 + 50 + i * 44, y + 86, 13), fill=dot))
                ui.add("Fields", Shape(rect(x0 + 50 + n * 44 - 10, y + 62, 5, 48), fill=acc))        # the text cursor
                ex, ey = x1 - 60, y + 86                    # the show-password eye
                ui.add("Fields", Shape(Path().M(ex - 30, ey).C(ex - 15, ey - 22, ex + 15, ey - 22, ex + 30, ey)
                                       .C(ex + 15, ey + 22, ex - 15, ey + 22, ex - 30, ey).Z(), stroke=mix(ink, bg1, 0.3), width=5))
                ui.add("Fields", Shape(circle(ex, ey, 9), fill=mix(ink, bg1, 0.3)))
            else:
                ui.add("Fields", Shape(rounded_rect(x0 + 40, y + 72, rng.randint(220, 380), 28, 8), fill=mix(ink, bg1, 0.55)))
        by = h * 0.66
        ui.add("Button", Shape(rounded_rect(x0, by, x1 - x0, 104, 52), fill=acc))
        for sh in _F.text("montserrat_bold", rng.choice(["LOG IN", "SIGN IN"]), (x0 + x1) / 2, by + 52, 36, 400, "#FFFFFF", keep_case=True)[0]:
            ui.add("Button text", sh)
    elif layout == "card":                                     # a sign-in card with a padlock, two fields and a button
        cx = w / 2
        ui.add("Card", Shape(rounded_rect(cx - 420, 120, 840, 1080, 40), fill=mix(bg1, "#FFFFFF" if luminance(bg0) < 0.5 else bg1, 0.08),
                             stroke=mix(ink, bg1, 0.6), width=4))
        _lock_lines(ui, cx, 300, 150, ink, bg1, "Card")
        for k, lab in enumerate(["Username", "Password"]):
            y = 520 + k * 210
            for sh in _F.text("josefin", lab, cx - 300 + len(lab) * 12, y, 34, 400, mix(ink, bg1, 0.2), keep_case=True)[0]:
                ui.add("Text", sh)
            ui.add("Card", Shape(rounded_rect(cx - 330, y + 30, 660, 100, 20), stroke=mix(ink, bg1, 0.4), width=4))
            if k == 1:
                for i in range(10):
                    ui.add("Dots", Shape(circle(cx - 280 + i * 50, y + 80, 15), fill=dot))
            else:
                ui.add("Card", Shape(rect(cx - 290, y + 62, 260, 36), fill=mix(ink, bg1, 0.55)))
        acc = rng.choice(["#2F80ED", "#22C55E", "#7C3AED", "#F97316"])
        ui.add("Card", Shape(rounded_rect(cx - 330, 1000, 660, 110, 55), fill=acc))
        for sh in _F.text("montserrat_bold", "SIGN IN", cx, 1055, 40, 400, "#FFFFFF", keep_case=True)[0]:
            ui.add("Text", sh)
    else:                                                      # PIN entry: four dots and a keypad
        cx = w / 2
        for i in range(6):
            filled = i < rng.randint(3, 5)
            ui.add("Dots", Shape(circle(cx - 300 + i * 120, 200, 32), fill=dot if filled else None, stroke=dot, width=6))
        for j in range(4):
            for i in range(3):
                n = "123456789*0#"[j * 3 + i]
                x, y = cx - 280 + i * 280, 420 + j * 220
                ui.add("Keys", Shape(circle(x, y, 90), stroke=mix(ink, bg1, 0.45), width=5))
                for sh in _F.text("josefin", n, x, y, 70, 200, ink, keep_case=True)[0]:
                    ui.add("Text", sh)
        for sh in _F.text("josefin", "Enter passcode", cx, 90, 44, 800, mix(ink, bg1, 0.15), keep_case=True)[0]:
            ui.add("Text", sh)
    shapes = [sh for _, ss in ui.layers for sh in ss]
    tilt = rng.uniform(0.15, 0.35)
    quad = [(-W * 0.25, -H * 0.35 - W * tilt * 0.2), (W * 1.35, -H * 0.1), (W * 1.2, H * 1.25), (-W * 0.15, H * 1.35 + W * tilt * 0.15)]
    if layout != "form":                                       # the card and keypad are seen whole, still at an angle
        quad = [(W * 0.08, H * 0.02), (W * 0.82, H * 0.1), (W * 0.86, H * 0.98), (W * 0.04, H * 1.06)]
    if rng.random() < 0.5:
        quad = [(W - x, y) for x, y in [quad[1], quad[0], quad[3], quad[2]]]
    place(doc, "Screen", shapes, w, h, quad)
    return doc, {"kind": "background", "style": "password_screen", "subject": "Password Login Screen Close Up",
                 "motifs": ["password field", "login form", "password dots", "screen"],
                 "tags": ["password", "login", "cyber security", "authentication", "privacy", "account", "sign in", "technology",
                          "pin code" if layout == "pin" else "login form"],
                 "colors": [bg1, ink], "bg": bg0, "size_class": "large_digital", "tech": True}


# ======================================================================== malware room
def malware_room(rng, W, H, pal):
    base = rng.choice(["#C4120E", "#B30F2A", "#D93A0B", "#8E0F3D", "#C4120E", "#6A1FB0", "#C25A00"])
    bg = shade(base, -0.55)
    word = rng.choice(["MALWARE", "VIRUS", "RANSOMWARE", "SPYWARE", "TROJAN", "HACKED", "WARNING", "SYSTEM ERROR", "DATA BREACH"])
    icon = rng.choice(["triangle", "triangle", "skull", "bug", "unlock", "hacker"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    cx, cy = W / 2, H * 0.48
    bw, bh = W * 0.36, H * 0.38                                 # back wall
    x0, y0, x1, y1 = cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2
    walls = {"top": [(0, 0), (W, 0), (x1, y0), (x0, y0)], "bottom": [(x0, y1), (x1, y1), (W, H), (0, H)],
             "left": [(0, 0), (x0, y0), (x0, y1), (0, H)], "right": [(x1, y0), (W, 0), (W, H), (x1, y1)]}
    tints = {"top": -0.25, "bottom": -0.2, "left": -0.05, "right": -0.12}
    for k, q in walls.items():
        doc.add("Room", Shape(polygon(q), fill=shade(base, -0.35 + tints[k])))
    doc.add("Room", Shape(rect(x0, y0, bw, bh), fill=shade(base, -0.15)))
    line = mix(base, "#FF8A80", 0.35)
    for k in range(1, 10):                                      # grid lines on the walls, converging
        t = k / 10
        for (a, b), (c, d) in ((((0, H * t), (x0, y0 + bh * t))), (((W, H * t), (x1, y0 + bh * t))), (((W * t, 0), (x0 + bw * t, y0))),
                               (((W * t, H), (x0 + bw * t, y1)))):
            doc.add("Grid", Shape(Path().M(a, b).L(c, d), stroke=mix(line, bg, 0.45), width=s * 0.0015))
        for pts in ([(0, 0), (x0, y0)], [(W, 0), (x1, y0)], [(0, H), (x0, y1)], [(W, H), (x1, y1)]):
            pass
    for k in range(1, 7):                                       # depth rings
        f = k / 7
        q = [(x0 * (1 - f), y0 * (1 - f)), (x1 + (W - x1) * f, y0 * (1 - f)), (x1 + (W - x1) * f, y1 + (H - y1) * f), (x0 * (1 - f), y1 + (H - y1) * f)]
        doc.add("Grid", Shape(polygon(q), stroke=mix(line, bg, 0.55), width=s * 0.0015))
    for _ in range(140):                                        # code panels on the walls
        side = rng.choice(["left", "right", "back", "back"])
        if side == "back":
            px, py = rng.uniform(x0, x1 - bw * 0.15), rng.uniform(y0, y1 - bh * 0.05)
            pw, ph = bw * rng.uniform(0.04, 0.15), bh * rng.uniform(0.008, 0.02)
            doc.add("Code", Shape(rect(px, py, pw, ph), fill=mix(base, "#FFB3A7", rng.uniform(0.1, 0.45))))
        else:
            t = rng.uniform(0.05, 0.9)
            v = rng.uniform(0.1, 0.9)
            L = rng.uniform(0.03, 0.12)
            if side == "left":
                a = (x0 * t, y0 * t + (y1 + (H - y1) * (1 - t) - y0 * t) * 0 + (y0 + (y1 - y0) * v) * 1 - y0 * t * 0)
                xa, xb = x0 * (1 - t), x0 * (1 - t - L)
            else:
                xa, xb = x1 + (W - x1) * t, x1 + (W - x1) * (t + L)
            ya = cy + (v - 0.5) * (bh + (H - bh) * (t if side == "right" else t))
            doc.add("Code", Shape(Path().M(xa, ya).L(xb, ya + (ya - cy) * L * 1.5), stroke=mix(base, "#FFB3A7", rng.uniform(0.1, 0.4)),
                                  width=s * rng.uniform(0.003, 0.008)))
    gp = 1.0
    if _A.t() is not None:                                      # videos: the red glow throbs, or blinks like an alarm
        gp = 0.55 + 0.45 * (0.5 + 0.5 * (math.tanh(5 * _A.wave(3)) if _A.variant(["throb", "alarm"]) == "alarm" else _A.wave(1)))
    for k in range(26, 0, -1):                                  # glow behind the sign, fading into the back wall
        t = k / 26
        doc.add("Glow", Shape(ellipse(cx, cy, bw * 0.5 * t, bh * 0.5 * t), fill=mix(shade(base, -0.15), "#FF6B4A", 0.55 * gp * (1 - t) ** 1.5)))
    by = y0 + bh * 0.08                                         # window bar
    doc.add("Window", Shape(rect(x0 + bw * 0.08, by, bw * 0.84, bh * 0.07), stroke=mix(base, "#FFD1C7", 0.4), width=s * 0.003))
    for k in range(3):
        bx = x0 + bw * (0.86 - 0.05 * k)
        doc.add("Window", Shape(rect(bx, by + bh * 0.015, bw * 0.035, bh * 0.04), stroke=mix(base, "#FFD1C7", 0.4), width=s * 0.002))
    yel = rng.choice(["#FFC93C", "#FFD54F", "#FFB300"])
    if _A.t() is not None:
        yel = mix(shade(base, -0.1), yel, 0.5 + 0.5 * gp)
    ts = s * 0.2
    if icon == "triangle":
        tri = [(cx, cy - ts * 0.75), (cx + ts * 0.75, cy + ts * 0.5), (cx - ts * 0.75, cy + ts * 0.5)]
        doc.add("Sign", Shape(polygon(tri), stroke=yel, width=s * 0.012, join="round"))
        doc.add("Sign", Shape(rounded_rect(cx - ts * 0.06, cy - ts * 0.38, ts * 0.12, ts * 0.52, ts * 0.06), fill=yel))
        doc.add("Sign", Shape(circle(cx, cy + ts * 0.32, ts * 0.075), fill=yel))
    elif icon == "skull":
        doc.add("Sign", Shape(circle(cx, cy - ts * 0.15, ts * 0.45), fill=yel))
        doc.add("Sign", Shape(rounded_rect(cx - ts * 0.25, cy + ts * 0.1, ts * 0.5, ts * 0.35, ts * 0.06), fill=yel))
        for sx in (-1, 1):
            doc.add("Sign", Shape(circle(cx + sx * ts * 0.17, cy - ts * 0.12, ts * 0.12), fill=shade(base, -0.2)))
        doc.add("Sign", Shape(polygon([(cx, cy + ts * 0.02), (cx + ts * 0.06, cy + ts * 0.12), (cx - ts * 0.06, cy + ts * 0.12)]), fill=shade(base, -0.2)))
        for k in range(3):
            doc.add("Sign", Shape(rect(cx - ts * 0.13 + k * ts * 0.1, cy + ts * 0.3, ts * 0.04, ts * 0.15), fill=shade(base, -0.2)))
    elif icon == "bug":
        doc.add("Sign", Shape(ellipse(cx, cy + ts * 0.05, ts * 0.28, ts * 0.4), fill=yel))
        doc.add("Sign", Shape(circle(cx, cy - ts * 0.4, ts * 0.17), fill=yel))
        doc.add("Sign", Shape(Path().M(cx, cy - ts * 0.3).L(cx, cy + ts * 0.42), stroke=shade(base, -0.2), width=ts * 0.035))
        for k in range(3):
            y = cy - ts * 0.15 + k * ts * 0.22
            for sx in (-1, 1):
                doc.add("Sign", Shape(Path().M(cx + sx * ts * 0.25, y).L(cx + sx * ts * 0.5, y - ts * 0.1 + k * ts * 0.1), stroke=yel, width=ts * 0.05))
        for sx in (-1, 1):
            doc.add("Sign", Shape(Path().M(cx + sx * ts * 0.08, cy - ts * 0.55).L(cx + sx * ts * 0.2, cy - ts * 0.72), stroke=yel, width=ts * 0.04))
    elif icon == "unlock":
        doc.add("Sign", Shape(rounded_rect(cx - ts * 0.4, cy - ts * 0.1, ts * 0.8, ts * 0.6, ts * 0.06), fill=yel))
        doc.add("Sign", Shape(Path().M(cx - ts * 0.25, cy - ts * 0.1).L(cx - ts * 0.25, cy - ts * 0.4).C(cx - ts * 0.25, cy - ts * 0.75, cx + ts * 0.25, cy - ts * 0.75,
                              cx + ts * 0.25, cy - ts * 0.45), stroke=yel, width=ts * 0.1))
        doc.add("Sign", Shape(circle(cx, cy + ts * 0.15, ts * 0.08), fill=shade(base, -0.2)))
        doc.add("Sign", Shape(rect(cx - ts * 0.03, cy + ts * 0.15, ts * 0.06, ts * 0.17), fill=shade(base, -0.2)))
    else:
        _hacker(doc, cx, cy - ts * 0.1, ts * 1.3, yel, shade(base, 0.1), "Sign")
    for sh in _F.text("cinzel", word, cx, cy + ts * 0.8, ts * 0.18, bw * 0.9, yel)[0]:
        doc.add("Sign", sh)
    return doc, {"kind": "background", "style": "malware_room", "subject": f"Red Cyber Attack Warning: {word.title()} Alert",
                 "motifs": [{"triangle": "warning sign", "skull": "skull", "bug": "computer bug", "unlock": "open padlock", "hacker": "hooded hacker"}[icon],
                            "malware", "code panels", "alert", word.lower()],
                 "tags": ["cyber attack", "malware", "virus", "hacking", "data breach", "warning", "cyber security", "ransomware"],
                 "colors": [base, yel], "bg": bg, "size_class": "large_digital", "tech": True}


# ======================================================================== digital chain
def digital_chain(rng, W, H, pal):
    bg, mid, ink = rng.choice(SCHEMES + [("#020818", "#0A2550", "#4FC3FF"), ("#0D0702", "#3A2108", "#FFC24B"), ("#0A0212", "#33104A", "#FF6AD5")])
    doc = Doc(W, H, bg)
    s = min(W, H)
    _radial(doc, W, H, W * 0.55, H * 0.45, mid, bg, sq=0.7)
    f = W * 1.25
    pts = []
    nlinks = rng.randint(5, 6)
    axis = rng.choice([(1.0, -0.32, 0.55), (1.0, -0.2, 0.5), (1.0, -0.42, 0.35)])
    L = math.sqrt(sum(a * a for a in axis))
    ax = tuple(a / L for a in axis)
    up = (0.0, 1.0, 0.0)
    side = (ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0])
    sl = math.sqrt(sum(a * a for a in side)) or 1
    side = tuple(a / sl for a in side)
    upv = (side[1] * ax[2] - side[2] * ax[1], side[2] * ax[0] - side[0] * ax[2], side[0] * ax[1] - side[1] * ax[0])
    start = (-2.9, 0.85, 2.6)
    pitch = 1.25
    broken = []
    for li in range(nlinks):
        c0 = tuple(start[i] + ax[i] * pitch * li for i in range(3))
        rot = li % 2
        e1 = upv if rot else side
        Ls, R, r = 0.55, 0.42, 0.12
        for a_i in range(56):
            t = a_i / 56
            per = 2 * Ls + 2 * math.pi * R
            d = t * per
            if d < Ls:
                cl = (d - Ls / 2, R, 0.0, 0.0, 1.0)
            elif d < Ls + math.pi * R:
                th = (d - Ls) / R
                cl = (Ls / 2 + R * math.sin(th), R * math.cos(th), math.sin(th), 0.0, math.cos(th))
            elif d < 2 * Ls + math.pi * R:
                cl = (Ls / 2 - (d - Ls - math.pi * R), -R, 0.0, 0.0, -1.0)
            else:
                th = (d - 2 * Ls - math.pi * R) / R
                cl = (-Ls / 2 - R * math.sin(th), -R * math.cos(th), -math.sin(th), 0.0, -math.cos(th))
            u, v, nu_, _, nv_ = cl
            for b_i in range(14):
                ph = b_i * math.tau / 14
                n_out = (nu_ * math.cos(ph), nv_ * math.cos(ph), math.sin(ph))
                lu, lv, lw = u + r * n_out[0], v + r * n_out[1], r * n_out[2]
                e2 = side if rot else upv
                ex = tuple(ax[i] * lu + e1[i] * lv + e2[i] * lw for i in range(3))
                P = tuple(c0[i] + ex[i] for i in range(3))
                if li == nlinks - 1 and rng.random() < 0.55:
                    broken.append(P)
                    continue
                pts.append(P)
    def proj(P):
        z = P[2] + 3.0
        return W * 0.5 + P[0] * f / z, H * 0.5 + P[1] * f / z, z
    pr = sorted((proj(P) for P in pts), key=lambda q: -q[2])
    for x, y, z in pr:
        near = max(0.0, min(1.0, (8.0 - z) / 3.5))
        col = mix(bg, mix(ink, "#FFFFFF", 0.35 * near ** 3), 0.25 + 0.75 * near)
        doc.add("Chain", Shape(circle(x, y, s * 0.0034 * (6.0 / z) ** 1.2), fill=col))
    # the broken link turns into a network mesh
    net = [proj(P) for P in rng.sample(broken, min(60, len(broken)))]
    for _ in range(30):
        bx, by, bz = rng.choice(net) if net else (W * 0.8, H * 0.4, 7)
        net.append((bx + rng.uniform(0.05, 0.35) * W, by + rng.uniform(-0.3, 0.3) * H, bz))
    for i, (x, y, z) in enumerate(net):
        near = sorted(net, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[1:4]
        for q in near:
            doc.add("Mesh", Shape(Path().M(x, y).L(q[0], q[1]), stroke=mix(bg, ink, 0.45), width=s * 0.0012))
    for x, y, z in net:
        doc.add("Mesh nodes", Shape(circle(x, y, s * rng.uniform(0.002, 0.005)), fill=mix(ink, "#FFFFFF", 0.6)))
    return doc, {"kind": "background", "style": "digital_chain", "subject": "Digital Blockchain Links Made of Glowing Dots",
                 "motifs": ["chain links", "blockchain", "network mesh", "particles"],
                 "tags": ["blockchain", "cryptocurrency", "network", "connection", "fintech", "digital", "security", "technology"],
                 "colors": [ink, mid], "bg": bg, "size_class": "large_digital", "tech": True}


# ======================================================================== crypto coin
def crypto_coin(rng, W, H, pal):
    from .finance7 import place
    bg = rng.choice(["#07070A", "#0A0A0F", "#0B0912"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    w, h = 2400.0, 1500.0
    sc = Doc(int(w), int(h), bg)
    up, down = rng.choice([("#16E08A", "#FF3B5C"), ("#2EE6A6", "#FF5A36"), ("#00D2FF", "#FF3B8D")])
    led = 9.0
    def dots(x0, y0, cols, rows, col_fn):
        for j in range(rows):
            for i in range(cols):
                c = col_fn(i, j)
                if c:
                    sc.add("LED", Shape(circle(x0 + i * led * 2.2, y0 + j * led * 2.2, led * 0.75), fill=c))
    for k in range(6):                                          # columns of numbers as LED dots
        x0 = rng.uniform(0, w)
        y0 = rng.uniform(0, h)
        col = rng.choice(["#FFFFFF", up, down, "#8A8FA8"])
        dots(x0, y0, rng.randint(6, 14), rng.randint(14, 40), lambda i, j, col=col: mix(bg, col, rng.uniform(0.3, 0.9)) if rng.random() < 0.45 else None)
    yb = h * 0.42                                               # a candle line across the middle
    v = 0.0
    for i in range(70):
        x = w * 0.15 + i * 22
        v += rng.gauss(0.02, 0.6)
        hgt = rng.uniform(1, 5) * led * 2
        c = up if rng.random() < 0.45 else down
        for j in range(int(hgt / (led * 2.2))):
            sc.add("Chart", Shape(circle(x, yb - v * 12 - j * led * 2.2, led * 0.8), fill=c))
    for (x0, y0, ww, c) in ((w * 0.12, h * 0.78, w * 0.3, up), (w * 0.55, h * 0.86, w * 0.3, down)):
        dots(x0, y0, int(ww / (led * 2.2)), 4, lambda i, j, c=c: c)
    shapes = [sh for _, ss in sc.layers for sh in ss]
    place(doc, "Screen", shapes, w, h, [(-W * 0.2, H * 0.02), (W * 1.2, H * 0.02), (W * 1.5, H * 1.15), (-W * 0.5, H * 1.15)], dim=0.15, bg=bg)
    # the coin, tilted towards us, with its edge and reflection
    gold, dark = rng.choice([("#E8B54A", "#8C5A10"), ("#F2C14E", "#9A6413"), ("#D9A441", "#7A4E0E")])
    metal = rng.random()
    if metal < 0.15:
        gold, dark = ("#C9CED6", "#4A5160")                     # silver
    elif metal < 0.25:
        gold, dark = ("#D9875A", "#6E3517")                     # copper
    tilt = 0.82
    layout = rng.choice(["one", "one", "three"])
    side = rng.choice([0.6, 0.4, 0.5])
    if layout == "one":
        coins = [(W * side, H * 0.5, s * 0.27)]
    elif layout == "three":
        coins = [(W * side - s * 0.42, H * 0.56, s * 0.18), (W * side + s * 0.42, H * 0.56, s * 0.18), (W * side, H * 0.5, s * 0.24)]
    else:                                                      # a short stack of coins with one standing in front
        coins = [(W * side + s * 0.05, H * 0.42 - k * s * 0.05, s * 0.22) for k in range(4)][::-1][::-1] + [(W * side - s * 0.18, H * 0.6, s * 0.2)]
    syms = ["B", "B", "B", "$"]
    if layout != "pile":
        coins.sort(key=lambda c: c[1])
    R = coins[0][2]
    thick = R * 0.22

    def coin(ox, oy, sgn, dimk):
        for k in range(14, 0, -1):                             # the edge, stacked (above, for the reflection)
            dy = thick * k / 14 * sgn
            doc.add("Coin", Shape(ellipse(ox, oy + dy, R, R * tilt), fill=mix(shade(gold, -0.25 if k % 3 else -0.4), bg, dimk)))
        doc.add("Coin", Shape(ellipse(ox, oy, R, R * tilt), fill=mix(gold, bg, dimk)))
        doc.add("Coin", Shape(ellipse(ox, oy, R * 0.86, R * 0.86 * tilt), fill=mix(shade(gold, -0.08), bg, dimk), stroke=mix(shade(gold, 0.2), bg, dimk),
                              width=R * 0.03))
        sym = coin.sym
        ink = mix(dark, bg, dimk)
        fl = -1 if sgn < 0 else 1
        for g in _glyph(sym):
            doc.add("Coin", Shape(g.path.map(lambda x, y: (ox + x * R * 0.0085, oy + fl * y * R * 0.0085 * tilt)), fill=ink, evenodd=g.evenodd))
        if sym == "B":
            for bx in (-0.11, 0.05):
                for by in (-0.58, 0.46):
                    yy = by if fl > 0 else -by - 0.12
                    doc.add("Coin", Shape(rect(ox + bx * R, oy + yy * R * tilt, R * 0.06, R * 0.12 * tilt), fill=ink))
    main_sym = rng.choice(syms)
    order = coins if layout == "pile" else sorted(coins, key=lambda c: c[2])
    for i, (cx, cy, rr) in enumerate(order):
        R = rr
        thick = R * 0.22
        coin.sym = main_sym if (i == len(order) - 1 or layout == "pile" or rng.random() < 0.5) else rng.choice(syms)
        coin(cx, cy + thick * 2 + R * tilt * 2.0, -1, 0.8)     # its reflection first, upside down
        coin(cx, cy, 1, 0.0)
    return doc, {"kind": "background", "style": "crypto_coin", "subject": "Gold Crypto Coin on a Digital Trading Screen",
                 "motifs": ["gold coin", "bitcoin", "trading screen", "candlestick chart", "led display"],
                 "tags": ["bitcoin", "cryptocurrency", "crypto", "trading", "blockchain", "investment", "finance", "stock market"],
                 "colors": [gold, up], "bg": bg, "size_class": "large_digital", "tech": True}


# ======================================================================== ink concept
def _brush(doc, pts, w, col, rng, layer="Ink"):
    """A brushy ink line along pts: width wobbles and tapers, edges slightly rough."""
    n = len(pts)
    ws = [w * (0.55 + 0.45 * math.sin(math.pi * min(1, (i + 0.5) / n * 1.15)) ** 0.4) * rng.uniform(0.75, 1.2) for i in range(n)]
    for i in range(2, n - 2):
        ws[i] = (ws[i - 1] + ws[i] + ws[i + 1]) / 3
    Lp, Rp = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        Lp.append((x + nx * ws[i] / 2, y + ny * ws[i] / 2))
        Rp.append((x - nx * ws[i] / 2, y - ny * ws[i] / 2))
    doc.add(layer, Shape(smooth_closed(Lp + Rp[::-1], tension=0.5), fill=col))


def _resample(ctrl, n):
    """A smooth curve through control points, n points long."""
    out = []
    m = len(ctrl)
    for k in range(n):
        t = k / (n - 1) * (m - 1)
        i = min(m - 2, int(t))
        u = t - i
        p0, p1, p2, p3 = ctrl[max(0, i - 1)], ctrl[i], ctrl[i + 1], ctrl[min(m - 1, i + 2)]
        out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(2)))
    return out


def _hand_ctrl(x, y, s, rng):
    """One continuous line: up the side of a hand, round four fingers and the thumb, then away as a long wavy arm."""
    pts = [(x - s * 0.1, y + s * 0.55)]
    fx = x
    for k in range(4):
        L = s * (0.42 + 0.06 * (k in (1, 2))) * rng.uniform(0.92, 1.05)
        bx = fx + k * s * 0.1
        pts += [(bx, y), (bx - s * 0.04, y - L * 0.6), (bx + s * 0.02, y - L), (bx + s * 0.07, y - L * 0.6), (bx + s * 0.06, y)]
    tx = fx + s * 0.42
    pts += [(tx + s * 0.08, y - s * 0.02), (tx + s * 0.22, y - s * 0.06), (tx + s * 0.25, y + s * 0.06), (tx + s * 0.12, y + s * 0.18)]
    pts += [(tx + s * 0.35, y + s * 0.42), (tx + s * 0.6, y + s * 0.5), (tx + s * 0.85, y + s * 0.38), (tx + s * 0.95, y + s * 0.05),
            (tx + s * 0.8, y - s * 0.25), (tx + s * 0.85, y - s * 0.55), (tx + s * 1.05, y - s * 0.8)]
    return pts


def _head_ctrl(x, y, s, rng):
    """A head in profile facing left, one line from the neck round the face to the back of the head."""
    return [(x + s * 0.15, y + s * 0.8), (x + s * 0.1, y + s * 0.45), (x - s * 0.12, y + s * 0.4), (x - s * 0.2, y + s * 0.28),
            (x - s * 0.14, y + s * 0.18), (x - s * 0.24, y + s * 0.1), (x - s * 0.18, y + s * 0.02), (x - s * 0.3, y - s * 0.08),
            (x - s * 0.22, y - s * 0.2), (x - s * 0.24, y - s * 0.4), (x, y - s * 0.62), (x + s * 0.35, y - s * 0.55),
            (x + s * 0.5, y - s * 0.2), (x + s * 0.42, y + s * 0.15), (x + s * 0.45, y + s * 0.5), (x + s * 0.6, y + s * 0.85)]


def _bulb_ctrl(x, y, s, rng):
    pts = [(x - s * 0.12, y + s * 0.5), (x - s * 0.13, y + s * 0.25), (x - s * 0.3, y + s * 0.05)]
    for k in range(13):
        a = math.pi * 0.85 + k * (math.pi * 1.3) / 12
        pts.append((x + math.cos(a) * s * 0.36, y - s * 0.22 + math.sin(a) * s * 0.36))
    pts += [(x + s * 0.3, y + s * 0.05), (x + s * 0.13, y + s * 0.25), (x + s * 0.12, y + s * 0.5), (x - s * 0.1, y + s * 0.6),
            (x + s * 0.1, y + s * 0.68), (x, y + s * 0.78)]
    return pts


def _plant_ctrl(x, y, s, rng):
    pts = [(x - s * 0.5, y + s * 0.6), (x - s * 0.1, y + s * 0.55), (x, y + s * 0.2), (x - s * 0.05, y - s * 0.1)]
    pts += [(x - s * 0.4, y - s * 0.3), (x - s * 0.55, y - s * 0.6), (x - s * 0.15, y - s * 0.45), (x, y - s * 0.2)]
    pts += [(x + s * 0.1, y - s * 0.5), (x + s * 0.5, y - s * 0.8), (x + s * 0.45, y - s * 0.35), (x + s * 0.05, y - s * 0.25)]
    pts += [(x + s * 0.02, y - s * 0.7), (x + s * 0.08, y - s * 0.95)]
    return pts


def _eye_ctrl(x, y, s, rng):
    pts = [(x - s * 0.55, y)]
    for k in range(1, 12):
        t = k / 11
        pts.append((x - s * 0.55 + s * 1.1 * t, y - s * 0.32 * math.sin(math.pi * t)))
    for k in range(1, 12):
        t = k / 11
        pts.append((x + s * 0.55 - s * 1.1 * t, y + s * 0.3 * math.sin(math.pi * t)))
    pts += [(x - s * 0.3, y + s * 0.02), (x - s * 0.1, y + s * 0.2)]
    for k in range(10):
        a = math.pi * 0.7 + k * math.tau * 0.85 / 9
        pts.append((x + math.cos(a) * s * 0.2, y + math.sin(a) * s * 0.2))
    return pts


def _rocket_ctrl(x, y, s, rng):
    return [(x - s * 0.5, y + s * 0.6), (x - s * 0.2, y + s * 0.55), (x - s * 0.12, y + s * 0.35), (x - s * 0.3, y + s * 0.35),
            (x - s * 0.15, y + s * 0.05), (x - s * 0.12, y - s * 0.35), (x, y - s * 0.62), (x + s * 0.12, y - s * 0.35), (x + s * 0.15, y + s * 0.05),
            (x + s * 0.3, y + s * 0.35), (x + s * 0.12, y + s * 0.35), (x + s * 0.05, y + s * 0.5), (x - s * 0.05, y + s * 0.7), (x + s * 0.1, y + s * 0.9)]


def _bubble_ctrl(x, y, s, rng):
    pts = []
    for k in range(18):
        a = math.pi * 0.62 + k * math.tau * 0.9 / 17
        pts.append((x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.36))
    pts += [(x - s * 0.45, y + s * 0.55), (x - s * 0.62, y + s * 0.7)]
    return pts


def _heart_ctrl(x, y, s, rng):
    pts = []
    for k in range(30):
        t = math.tau * k / 29 * 0.97
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x + hx * s / 34, y - hy * s / 34))
    pts += [(x + s * 0.1, y + s * 0.6), (x + s * 0.4, y + s * 0.75)]
    return pts


def _network(doc, rng, cx, cy, s, col, layer="Nodes"):
    n = rng.randint(5, 8)
    nodes = []
    for k in range(n):
        a = rng.uniform(0, math.tau)
        d = s * rng.uniform(0.1, 0.5)
        nodes.append((cx + math.cos(a) * d, cy + math.sin(a) * d * 0.9, s * rng.uniform(0.06, 0.1)))
    edges = set()
    order = sorted(range(n), key=lambda i: nodes[i][0])
    for a, b in zip(order, order[1:]):
        edges.add((a, b))
    for _ in range(rng.randint(1, 3)):
        a, b = rng.sample(range(n), 2)
        edges.add((min(a, b), max(a, b)))
    for a, b in edges:
        (x0, y0, r0), (x1, y1, r1) = nodes[a], nodes[b]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        wa, wm = min(r0, r1) * 0.55, min(r0, r1) * 0.22           # a bone: wide at the nodes, thin in the middle
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        p = Path().M(x0 + nx * wa, y0 + ny * wa).C(mx + nx * wm, my + ny * wm, mx + nx * wm, my + ny * wm, x1 + nx * wa, y1 + ny * wa)
        p.L(x1 - nx * wa, y1 - ny * wa).C(mx - nx * wm, my - ny * wm, mx - nx * wm, my - ny * wm, x0 - nx * wa, y0 - ny * wa).Z()
        doc.add(layer, Shape(p, fill=col))
    for x, y, r in nodes:
        doc.add(layer, Shape(smooth_closed([(x + math.cos(a) * r * rng.uniform(0.92, 1.06), y + math.sin(a) * r * rng.uniform(0.92, 1.06))
                                            for a in [k * math.tau / 9 for k in range(9)]], tension=0.8), fill=col))


def ink_concept(rng, W, H, pal):
    bg = rng.choice(["#D97757", "#CC785C", "#C9A26B", "#8FA48A", "#7D93A8", "#E3B04B", "#B5838D", "#6B8F71"])
    ink = rng.choice(["#141413", "#1A1A18", "#191512"])
    node = rng.choice(["#FAF9F5", "#F5F0E6", "#FFFFFF"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    kind = rng.choice(["head", "bulb", "plant", "eye", "rocket", "bubble", "heart"])
    cx, cy = W * rng.uniform(0.42, 0.58), H * 0.5
    sz = s * rng.uniform(0.55, 0.7)
    if kind == "head":
        ctrl = _head_ctrl(cx + sz * 0.1, cy, sz, rng)
        net_at = (cx + sz * 0.15, cy - sz * 0.15)
    elif kind == "bulb":
        ctrl = _bulb_ctrl(cx, cy, sz, rng)
        net_at = (cx, cy - sz * 0.22)
    elif kind == "plant":
        ctrl = _plant_ctrl(cx, cy + sz * 0.1, sz * 0.7, rng)
        net_at = (cx + sz * 0.45, cy - sz * 0.45)
    elif kind == "eye":
        ctrl = _eye_ctrl(cx, cy + sz * 0.1, sz, rng)
        net_at = (cx + sz * 0.35, cy - sz * 0.4)
    elif kind == "rocket":
        ctrl = _rocket_ctrl(cx - sz * 0.1, cy, sz * 0.8, rng)
        net_at = (cx + sz * 0.45, cy - sz * 0.3)
    elif kind == "bubble":
        ctrl = _bubble_ctrl(cx, cy, sz, rng)
        net_at = (cx, cy)
    else:
        ctrl = _heart_ctrl(cx, cy, sz * 0.9, rng)
        net_at = (cx, cy - sz * 0.05)
    ctrl = [(x + rng.uniform(-1, 1) * s * 0.006, y + rng.uniform(-1, 1) * s * 0.006) for x, y in ctrl]
    pts = _resample(ctrl, len(ctrl) * 10)
    _brush(doc, pts, s * rng.uniform(0.02, 0.028), ink, rng)
    _network(doc, rng, net_at[0], net_at[1], sz * (0.5 if kind in ("bulb", "bubble", "heart") else 0.62), node)
    return doc, {"kind": "background", "style": "ink_concept", "subject": f"Hand Drawn Ink {({'bulb': 'Light Bulb', 'bubble': 'Speech Bubble'}).get(kind, kind.title())} with Network Nodes",
                 "motifs": ["ink line drawing", "network nodes", kind, "concept art"],
                 "tags": ["artificial intelligence", "idea", "innovation", "connection", "minimal", "hand drawn", "creativity", "technology"],
                 "colors": [bg, ink, node], "bg": bg, "size_class": "large_digital", "tech": True}


CYBER = {"binary_lock": binary_lock, "binary_shape": binary_shape, "password_screen": password_screen, "malware_room": malware_room}
CYBER_STYLES = {"binary_lock": "Padlock in a binary tunnel", "binary_shape": "Binary code with a hidden shape",
                "password_screen": "Password login screen close up", "malware_room": "Red malware warning room"}
FINANCE = {"digital_chain": digital_chain, "crypto_coin": crypto_coin}
FINANCE_STYLES = {"digital_chain": "Digital blockchain links", "crypto_coin": "Gold crypto coin on a trading screen"}
AI = {"ink_concept": ink_concept}
AI_STYLES = {"ink_concept": "Hand-inked concept art with network nodes"}
