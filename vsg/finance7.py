"""Stock charts seen at an angle: a trading screen floating tilted in space, layered glass panels, an open laptop, a
phone lying on a table, a hologram rising from a grid floor, and 3D bar and line charts on a perspective floor.
The charts are drawn flat first and then put through a true perspective mapping onto the screen's surface."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, luminance
from .finance import _info, _walk, _bright, _dark_bg

UP_DOWN = [("#22C55E", "#EF4444"), ("#26A69A", "#EF5350"), ("#00C087", "#F6465D"), ("#16A34A", "#DC2626"), ("#10B981", "#F43F5E")]
ALT_UP_DOWN = [("#3B82F6", "#F59E0B"), ("#2563EB", "#94A3B8"), ("#06B6D4", "#E11D48"), ("#8B5CF6", "#EC4899"), ("#0EA5E9", "#F97316"),
               ("#60A5FA", "#1E3A8A"), ("#22D3EE", "#A78BFA"), ("#FACC15", "#64748B")]


def updown(rng, pal):
    """Colours for rising and falling candles: the classic green and red about half the time, otherwise blue and
    orange, purple and pink and the like, or the palette's own colour against grey."""
    r = rng.random()
    if r < 0.5:
        return rng.choice(UP_DOWN)
    if r < 0.8 or not pal.colors:
        return rng.choice(ALT_UP_DOWN)
    c = max(pal.colors, key=lambda q: _sat(q) * (0.3 + luminance(q)))
    return c, rng.choice(["#94A3B8", "#64748B", shade(c, -0.45), mix(c, "#FFFFFF", 0.55)])


SPACE = [("#050816", "#0B1430"), ("#07060F", "#1A0F2E"), ("#04110F", "#0A2A26"), ("#0A0A0A", "#1B1B1F"), ("#060B14", "#13233F")]
GLOW = ["#3B82F6", "#22D3EE", "#A855F7", "#10B981", "#F59E0B", "#EC4899"]


def _sat(c):
    c = c.lstrip("#"); r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    mx, mn = max(r, g, b), min(r, g, b)
    return 0 if mx == 0 else (mx - mn) / mx


def _scene_colors(rng, pal):
    """Backdrop and glow colours: usually from the chosen palette, sometimes from the fixed set."""
    if rng.random() < 0.7:
        bg0 = _dark_bg(pal)
        glow = _bright(pal, bg0, 1)[0]
        if luminance(glow) > 0.75 or _sat(glow) < 0.25:
            glow = rng.choice(GLOW)
        return bg0, mix(glow, bg0, 0.82), glow
    bg0, bg1 = rng.choice(SPACE)
    return bg0, bg1, rng.choice(GLOW)


# ------------------------------------------------------------------ perspective helpers
def _solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[c][c]:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def homography(quad):
    """The projective map taking the unit square (0,0) (1,0) (1,1) (0,1) to the four points of `quad`."""
    src = [(0, 0), (1, 0), (1, 1), (0, 1)]
    A, b = [], []
    for (x, y), (u, v) in zip(src, quad):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = _solve(A, b)
    def T(x, y):
        d = h[6] * x + h[7] * y + 1
        return (h[0] * x + h[1] * y + h[2]) / d, (h[3] * x + h[4] * y + h[5]) / d
    return T


def place(doc, layer, shapes, w, h, quad, dim=0.0, bg="#000000"):
    """Put shapes drawn in a w x h box onto the quad in perspective. Line widths follow the local scale."""
    T = homography(quad)
    F = lambda x, y: T(x / w, y / h)          # noqa: E731
    for sh in shapes:
        x0, y0, x1, y1 = sh.path.bbox()
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        e = max(w, h) * 0.01
        a, b_, c = F(cx, cy), F(cx + e, cy), F(cx, cy + e)
        k = math.sqrt(abs((b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0]))) / e
        fill = mix(sh.fill, bg, dim) if (sh.fill and dim) else sh.fill
        stroke = mix(sh.stroke, bg, dim) if (sh.stroke and dim) else sh.stroke
        doc.add(layer, Shape(sh.path.map(lambda x, y: F(x, y)), fill, stroke, sh.width * k, sh.cap, sh.join, sh.evenodd))


class Cam:
    """A simple pinhole camera looking along +z; world y points down like the page."""
    def __init__(self, W, H, fov=55):
        self.W, self.H = W, H
        self.f = W / 2 / math.tan(math.radians(fov) / 2)

    def p(self, x, y, z):
        z = max(z, 0.05)
        return self.W / 2 + self.f * x / z, self.H / 2 + self.f * y / z


def panel_quad(cam, cx, cy, cz, w, h, yaw=0.0, pitch=0.0, roll=0.0):
    """Corners (top-left, top-right, bottom-right, bottom-left) of a w x h rectangle centred at (cx, cy, cz),
    turned by yaw (around the vertical), pitch (tipped back) and roll."""
    out = []
    for u, v in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
        x, y, z = u * w, v * h, 0.0
        x, y = x * math.cos(roll) - y * math.sin(roll), x * math.sin(roll) + y * math.cos(roll)
        y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
        x, z = x * math.cos(yaw) + z * math.sin(yaw), -x * math.sin(yaw) + z * math.cos(yaw)
        out.append(cam.p(cx + x, cy + y, cz + z))
    return out


# ------------------------------------------------------------------ the flat trading screen
def _chart_screen(rng, w, h, up, down, scr, accent, kind=None, ui=True):
    """Shapes for a trading screen w x h: optional top bar and side list, and a candle, line or area chart."""
    d = Doc(w, h, scr)
    add = lambda sh: d.add("S", sh)          # noqa: E731
    add(Shape(rect(0, 0, w, h), fill=scr))
    ink = mix("#FFFFFF", scr, 0.15) if luminance(scr) < 0.4 else "#1F2937"
    faint = mix(ink, scr, 0.85)
    x0, y0, x1, y1 = w * 0.04, h * 0.06, w * 0.96, h * 0.94
    if ui:
        add(Shape(rect(0, 0, w, h * 0.09), fill=shade(scr, 0.06) if luminance(scr) < 0.4 else shade(scr, -0.04)))
        add(Shape(rounded_rect(w * 0.02, h * 0.03, w * 0.1, h * 0.035, h * 0.017), fill=accent))
        for k in range(4):
            add(Shape(rounded_rect(w * (0.16 + k * 0.08), h * 0.038, w * 0.05, h * 0.02, h * 0.01), fill=faint))
        y0 = h * 0.14
        if rng.random() < 0.6:          # a watch list on the right
            x1 = w * 0.74
            for k in range(9):
                yy = h * (0.15 + k * 0.085)
                add(Shape(rounded_rect(w * 0.77, yy, w * 0.08, h * 0.022, h * 0.011), fill=mix(ink, scr, 0.6)))
                c = up if rng.random() < 0.6 else down
                add(Shape(rounded_rect(w * 0.9, yy, w * 0.06, h * 0.022, h * 0.011), fill=c))
                v = _walk(rng, 8, 0.2 if c == up else -0.2)
                lo, hi = min(v), max(v) + 1e-6
                add(Shape(polygon([(w * (0.865 + 0.03 * i / 7), yy + h * 0.03 - (q - lo) / (hi - lo) * h * 0.035) for i, q in enumerate(v)], closed=False),
                          stroke=c, width=h * 0.004))
    for i in range(7):
        yy = y0 + (y1 - y0) * i / 6
        add(Shape(rect(x0, yy, x1 - x0, h * 0.002), fill=faint))
    for i in range(9):
        xx = x0 + (x1 - x0) * i / 8
        add(Shape(rect(xx, y0, w * 0.0012, y1 - y0), fill=faint))
    kind = kind or rng.choice(["candles", "candles", "line", "area"])
    n = rng.randint(30, 55)
    trend = rng.choice([0.35, 0.25, 0.15, -0.2])
    v = _walk(rng, n + 1, trend)
    lo, hi = min(v) - 1.5, max(v) + 1.5
    vol_top = y1 - (y1 - y0) * 0.16
    Y = lambda q: vol_top - (y1 - y0) * 0.04 - (q - lo) / (hi - lo) * (vol_top - y0 - (y1 - y0) * 0.08)   # noqa: E731
    step = (x1 - x0) / (n + 1)
    if kind == "candles":
        bw = step * 0.62
        for i in range(n):
            o, c = v[i], v[i + 1]
            hh, ll = max(o, c) + abs(rng.gauss(0, 0.5)), min(o, c) - abs(rng.gauss(0, 0.5))
            x = x0 + step * (i + 1)
            col = up if c >= o else down
            add(Shape(rect(x - bw * 0.08, Y(hh), bw * 0.16, Y(ll) - Y(hh)), fill=col))
            add(Shape(rect(x - bw / 2, Y(max(o, c)), bw, max(h * 0.004, Y(min(o, c)) - Y(max(o, c)))), fill=col))
        k = 7
        ma = [(x0 + step * i, Y(sum(v[max(0, i - k):i + 1]) / len(v[max(0, i - k):i + 1]))) for i in range(1, n + 1)]
        add(Shape(smooth_open(ma), stroke=accent, width=h * 0.005))
    else:
        pts = [(x0 + step * (i + 0.5), Y(q)) for i, q in enumerate(v)]
        col = up if v[-1] >= v[0] else down
        if kind == "area":
            add(Shape(polygon(pts + [(pts[-1][0], vol_top), (pts[0][0], vol_top)]), fill=mix(col, scr, 0.75)))
        add(Shape(smooth_open(pts), stroke=col, width=h * 0.007))
        add(Shape(circle(*pts[-1], h * 0.012), fill=col))
    for i in range(n):                    # volume
        vh = (y1 - vol_top) * rng.uniform(0.2, 1.0)
        x = x0 + step * (i + 1)
        add(Shape(rect(x - step * 0.3, y1 - vh, step * 0.6, vh), fill=mix(up if v[i + 1] >= v[i] else down, scr, 0.55)))
    yc = Y(v[-1])
    add(Shape(rounded_rect(x1 - w * 0.07, yc - h * 0.02, w * 0.07, h * 0.04, h * 0.01), fill=up if v[-1] >= v[-2] else down))
    return [sh for _, shapes in d.layers for sh in shapes]


def _space_bg(doc, rng, W, H, bg0, bg1, glow):
    """A dark backdrop: soft rings of light behind the middle and a few specks."""
    s = min(W, H)
    doc.add("Backdrop", Shape(rect(0, 0, W, H), fill=bg0))
    cx, cy = W * rng.uniform(0.4, 0.6), H * rng.uniform(0.4, 0.55)
    n = 28                                    # a soft wide glow in many faint steps (no hard disc in the middle)
    for k in range(n, 0, -1):
        t = k / n
        doc.add("Backdrop", Shape(ellipse(cx, cy, s * 1.1 * t * 1.3, s * 1.1 * t * 0.8), fill=mix(bg1, bg0, 0.35 + 0.65 * t ** 0.7)))
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Backdrop", Shape(circle(x, y, s * rng.uniform(0.0006, 0.0018)), fill=mix(glow, bg0, rng.uniform(0.4, 0.8))))


def _floor_grid(doc, cam, W, H, col, y_floor, z0, z1, x_span, n=24, lw=1.0, bg=None):
    for i in range(-n, n + 1):
        x = x_span * i / n
        a, b = cam.p(x, y_floor, z0), cam.p(x, y_floor, z1)
        doc.add("Floor", Shape(Path().M(*a).L(*b), stroke=col, width=lw))
    z = z0
    while z < z1:
        a, b = cam.p(-x_span, y_floor, z), cam.p(x_span, y_floor, z)
        t = (z - z0) / (z1 - z0)
        doc.add("Floor", Shape(Path().M(*a).L(*b), stroke=mix(col, bg, t * 0.8) if bg else col, width=lw))
        z *= 1.18


# ------------------------------------------------------------------ angled screens
def screen_chart(rng, W, H, pal):
    """A stock chart seen at an angle: one big screen floating tilted in the dark, a row of layered glass panels,
    an open laptop on a desk, a phone lying on a table, or a hologram standing on a glowing grid floor."""
    up, down = updown(rng, pal)
    bg0, bg1, glow = _scene_colors(rng, pal)
    doc = Doc(W, H, bg0)
    s = min(W, H)
    look = rng.choice(["floating", "floating", "panels", "laptop", "phone", "holo"])
    cam = Cam(W, H, rng.uniform(45, 60))
    sw, sh_ = 1600.0, 1000.0
    scr = mix(rng.choice(["#0B1020", "#0F172A", "#111827", "#0A0F1A"]), glow, rng.uniform(0.0, 0.12))
    if look in ("floating", "panels", "holo"):
        _space_bg(doc, rng, W, H, bg0, bg1, glow)
    if look == "floating":
        yaw = math.radians(rng.choice([-1, 1]) * rng.uniform(18, 38))
        pitch = math.radians(rng.uniform(-12, 18))
        roll = math.radians(rng.uniform(-6, 6))
        cz = rng.uniform(4.6, 5.4)
        q = panel_quad(cam, rng.uniform(-0.15, 0.15), rng.uniform(-0.05, 0.08), cz, 3.2, 2.0, yaw, pitch, roll)
        qc = (sum(x for x, _ in q) / 4, sum(y for _, y in q) / 4)
        for k in range(10, 0, -1):                     # a soft glow round the screen, centred on it
            f = 1 + 0.012 * k
            qq = [(qc[0] + (x - qc[0]) * f, qc[1] + (y - qc[1]) * f) for x, y in q]
            doc.add("Glow", Shape(polygon(qq), fill=mix(glow, bg0, 0.8 + 0.018 * k)))
        doc.add("Screen", Shape(polygon(q), fill=shade(scr, 0.15)))
        inset = [(q[0][0] * 0.985 + q[2][0] * 0.015, q[0][1] * 0.985 + q[2][1] * 0.015), (q[1][0] * 0.985 + q[3][0] * 0.015, q[1][1] * 0.985 + q[3][1] * 0.015),
                 (q[2][0] * 0.985 + q[0][0] * 0.015, q[2][1] * 0.985 + q[0][1] * 0.015), (q[3][0] * 0.985 + q[1][0] * 0.015, q[3][1] * 0.985 + q[1][1] * 0.015)]
        place(doc, "Screen", _chart_screen(rng, sw, sh_, up, down, scr, glow), sw, sh_, inset)
        what = "Floating Tilted Trading Screen"
    elif look == "panels":
        yaw = math.radians(rng.choice([-1, 1]) * rng.uniform(20, 35))
        n = rng.choice([3, 3, 4])
        for k in range(n - 1, -1, -1):                       # back to front
            depth = 4.4 + k * 1.2
            x = (k - (n - 1) / 2) * 1.6 * (1 if yaw > 0 else -1)
            q = panel_quad(cam, x, rng.uniform(-0.2, 0.2), depth, 2.6, 1.6, yaw, 0.0, 0.0)
            dim = min(0.6, k * 0.22)
            doc.add(f"Panel {k}", Shape(polygon(q), fill=mix(glow, bg0, 0.9 - 0.1 * (1 - dim)), stroke=mix(glow, bg0, 0.3 + dim), width=s * 0.002))
            place(doc, f"Panel {k}", _chart_screen(rng, sw, sh_, up, down, mix(scr, glow, 0.08), glow, ui=k == 0), sw, sh_, q, dim=dim, bg=bg0)
        what = "Layered Glass Trading Screens"
    elif look == "laptop":
        wall = rng.choice(["#E9EEF5", "#F3EDE4", "#1E2433", "#2A2238", "#E6F0EC"])
        desk = rng.choice(["#C49A6C", "#8B6B4E", "#D9D4CC", "#3B3F4A"])
        doc.add("Backdrop", Shape(rect(0, 0, W, H), fill=wall))
        doc.add("Backdrop", Shape(polygon([(0, H * 0.62), (W, H * 0.62), (W, H), (0, H)]), fill=desk))
        yaw = math.radians(rng.choice([-1, 1]) * rng.uniform(20, 35))
        bz = 4.3
        base = panel_quad(cam, 0, 0.62, bz, 2.6, 1.7, yaw, math.radians(90), 0)
        # the screen stands on the base's back edge, leaning back a little
        lean = math.radians(rng.uniform(8, 18))
        hinge_z = bz + 0.85 * math.cos(yaw)
        hx = -0.85 * math.sin(yaw) * -1
        scrq = panel_quad(cam, hx * 0 + 0.85 * math.sin(yaw), 0.62 - 0.85 * math.cos(lean), hinge_z + 0.85 * math.sin(lean), 2.6, 1.7, yaw, -lean, 0)
        body = rng.choice(["#9CA3AF", "#D1D5DB", "#374151", "#1F2937"])
        doc.add("Laptop", Shape(polygon([(x + s * 0.01, y + s * 0.012) for x, y in base]), fill=mix(desk, "#000000", 0.25)))
        doc.add("Laptop", Shape(polygon(base), fill=body))
        kb = [(base[0][0] * 0.8 + base[2][0] * 0.2, base[0][1] * 0.8 + base[2][1] * 0.2)]
        T = homography(base)
        keys = [T(0.08, 0.1), T(0.92, 0.1), T(0.92, 0.55), T(0.08, 0.55)]
        doc.add("Laptop", Shape(polygon(keys), fill=shade(body, -0.25)))
        doc.add("Laptop", Shape(polygon([T(0.35, 0.65), T(0.65, 0.65), T(0.65, 0.9), T(0.35, 0.9)]), fill=shade(body, -0.1)))
        doc.add("Laptop", Shape(polygon(scrq), fill="#111111"))
        Ts = homography(scrq)
        inner = [Ts(0.03, 0.04), Ts(0.97, 0.04), Ts(0.97, 0.96), Ts(0.03, 0.96)]
        place(doc, "Laptop", _chart_screen(rng, sw, sh_, up, down, scr, glow), sw, sh_, inner)
        what = "Laptop with Stock Trading Chart"
        del kb
    elif look == "phone":
        table = rng.choice(["#E7E2DA", "#D8C3A5", "#2B2F38", "#F1F5F9", "#C9B79C"])
        doc.add("Backdrop", Shape(rect(0, 0, W, H), fill=table))
        yaw = math.radians(rng.uniform(-35, 35))
        q = panel_quad(cam, rng.uniform(-0.2, 0.2), 0.1, 4.2, 0.95, 1.95, 0.0, math.radians(rng.uniform(25, 38)), math.radians(rng.uniform(-16, 16)))
        doc.add("Phone", Shape(polygon([(x + s * 0.012, y + s * 0.015) for x, y in q]), fill=mix(table, "#000000", 0.25)))
        doc.add("Phone", Shape(polygon(q), fill="#111827"))
        T = homography(q)
        inner = [T(0.05, 0.03), T(0.95, 0.03), T(0.95, 0.97), T(0.05, 0.97)]
        pw_, ph_ = 600.0, 1240.0
        place(doc, "Phone", _chart_screen(rng, pw_, ph_, up, down, scr, glow, ui=False), pw_, ph_, inner)
        if rng.random() < 0.6:                 # a coffee cup or coins beside it
            cx_, cy_ = cam.p(rng.choice([-1.4, 1.4]), rng.uniform(-0.3, 0.4), 4.2)
            r = s * 0.08
            doc.add("Props", Shape(circle(cx_ + r * 0.1, cy_ + r * 0.12, r), fill=mix(table, "#000000", 0.2)))
            doc.add("Props", Shape(circle(cx_, cy_, r), fill="#FFFFFF"))
            doc.add("Props", Shape(circle(cx_, cy_, r * 0.8), fill="#6F4E37"))
        what = "Smartphone with Stock Chart on Table"
    else:   # hologram over a grid floor
        _floor_grid(doc, cam, W, H, mix(glow, bg0, 0.45), 0.9, 1.4, 14.0, 9.0, 22, s * 0.0012, bg0)
        bx, by = cam.p(0, 0.9, 4.6)
        for k in range(6, 0, -1):
            doc.add("Base", Shape(Path().M(bx - s * 0.04 * k, by).L(bx + s * 0.04 * k, by), stroke=mix(glow, bg0, 0.5 + k * 0.07), width=s * 0.006 * k))
        q = panel_quad(cam, 0, -0.1, 4.6, 2.4, 1.5, math.radians(rng.uniform(-15, 15)), math.radians(rng.uniform(-8, 4)), 0)
        doc.add("Holo", Shape(polygon([q[3], q[2], (bx + s * 0.2, by), (bx - s * 0.2, by)]), fill=mix(glow, bg0, 0.88)))
        doc.add("Holo", Shape(polygon(q), fill=mix(glow, bg0, 0.85), stroke=glow, width=s * 0.002))
        place(doc, "Holo", _chart_screen(rng, sw, sh_, mix(up, glow, 0.3), mix(down, glow, 0.2), mix(glow, bg0, 0.85), glow, ui=False), sw, sh_, q)
        what = "Holographic Stock Chart over Grid Floor"
    return doc, _info("screen_chart", what,
                      ["stock chart", "candlestick chart", "trading screen", "perspective", "screen", "trading platform"],
                      ["stock market", "trading", "investing", "fintech", "finance", "cryptocurrency", "technology", "data"],
                      [up, glow], bg0, tech=True)


# ------------------------------------------------------------------ 3D charts on a floor
def chart_3d(rng, W, H, pal):
    """3D bar charts standing on a perspective floor, rising toward the back or across, with a glowing trend line or
    arrow over the bars."""
    dark = rng.random() < 0.75
    bg0, bg1, glow = _scene_colors(rng, pal)
    if not dark:
        bg0, bg1 = mix(pal.bg, "#FFFFFF", 0.6) if luminance(pal.bg) > 0.5 else "#EEF2F7", "#FFFFFF"
        glow = _bright(pal, bg0, 1)[0]
    up, down = updown(rng, pal)
    doc = Doc(W, H, bg0)
    s = min(W, H)
    if dark:
        _space_bg(doc, rng, W, H, bg0, bg1, glow)
    cam = Cam(W, H, rng.uniform(45, 60))
    yf = rng.uniform(0.9, 1.2)                   # floor height below the eye
    _floor_grid(doc, cam, W, H, mix(glow, bg0, 0.55 if dark else 0.7), yf, 1.6, 16.0, 10.0, 20, s * 0.001, bg0)
    n = rng.randint(6, 10)
    layout = rng.choice(["across", "across", "diagonal"])
    trend = rng.choice(["up", "up", "down", "mixed"])
    hs = []
    v = rng.uniform(0.3, 0.6)
    for i in range(n):
        v += {"up": rng.uniform(0.05, 0.25), "down": -rng.uniform(0.05, 0.2), "mixed": rng.uniform(-0.25, 0.25)}[trend]
        hs.append(max(0.15, v))
    mx = max(hs)
    bars = []
    for i, hh in enumerate(hs):
        if layout == "across":
            x, z = -2.3 + 4.6 * i / (n - 1), 6.8
        else:
            x, z = -2.0 + 3.8 * i / (n - 1), 5.4 + 4.0 * i / (n - 1)
        bars.append((x, z, hh / mx * 1.8))
    cols = [glow, mix(glow, "#FFFFFF", 0.3), up] if trend != "down" else [down, mix(down, "#FFFFFF", 0.3), glow]
    bw = 0.42 if layout == "across" else 0.3
    tops = []
    for (x, z, hh) in sorted(bars, key=lambda b: -b[1]):          # far bars first
        c = cols[0] if rng.random() < 0.7 else cols[1]
        x0, x1, z0, z1 = x - bw / 2, x + bw / 2, z - bw / 2, z + bw / 2
        y0, y1 = yf, yf - hh
        P = cam.p
        front = [P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0)]
        side_x = x1 if x < 0 else x0                              # the side facing the middle of the view
        side = [P(side_x, y1, z0), P(side_x, y1, z1), P(side_x, y0, z1), P(side_x, y0, z0)]
        top = [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)]
        doc.add("Bars", Shape(polygon(side), fill=shade(c, -0.35)))
        doc.add("Bars", Shape(polygon(front), fill=c))
        doc.add("Bars", Shape(polygon(top), fill=mix(c, "#FFFFFF", 0.35)))
        tops.append((x, z, P(x, y1 - 0.25, z)))
    tops.sort(key=lambda t: t[0] if layout == "across" else t[1])
    line = [p for _, _, p in tops]
    lc = up if trend != "down" else down
    doc.add("Trend", Shape(smooth_open(line), stroke=mix(lc, bg0, 0.6), width=s * 0.012, cap="round"))
    doc.add("Trend", Shape(smooth_open(line), stroke=lc, width=s * 0.005, cap="round"))
    for p in line:
        doc.add("Trend", Shape(circle(*p, s * 0.008), fill=mix(lc, "#FFFFFF", 0.5)))
    (ax, ay), (bx, by) = line[-2], line[-1]
    d = math.hypot(bx - ax, by - ay) or 1
    ux, uy = (bx - ax) / d, (by - ay) / d
    a = s * 0.03
    doc.add("Trend", Shape(polygon([(bx + ux * a, by + uy * a), (bx - uy * a * 0.6, by + ux * a * 0.6), (bx + uy * a * 0.6, by - ux * a * 0.6)]), fill=lc))
    word = {"up": "Rising", "down": "Falling", "mixed": "3D"}[trend]
    return doc, _info("chart_3d", f"{word} 3D Bar Chart on Perspective Grid",
                      ["3d bar chart", "perspective grid", "trend line", "growth chart" if trend == "up" else "decline chart", "statistics"],
                      ["business growth", "finance", "stock market", "data", "investing", "success", "technology", "analytics"],
                      [glow, lc], bg0, tech=True)


def candles_3d(rng, W, H, pal):
    """Candlesticks as 3D blocks standing in a row on a perspective grid, seen from the front at an angle or
    running away into the distance, with a glowing moving-average line over them."""
    up, down = updown(rng, pal)
    bg0, bg1, glow = _scene_colors(rng, pal)
    doc = Doc(W, H, bg0)
    s = min(W, H)
    _space_bg(doc, rng, W, H, bg0, bg1, glow)
    cam = Cam(W, H, rng.uniform(45, 58))
    yf = 1.15
    n = rng.randint(16, 26)
    layout = "across"
    v = _walk(rng, n + 1, rng.choice([0.35, 0.25, -0.2]))
    lo, hi = min(v) - 0.6, max(v) + 0.6
    Y = lambda q: yf - 0.25 - (q - lo) / (hi - lo) * 2.0        # noqa: E731
    _floor_grid(doc, cam, W, H, mix(glow, bg0, 0.6), yf, 1.6, 18.0, 10.0, 22, s * 0.001, bg0)
    bow = rng.uniform(-1.5, 1.5)
    bw = 0.22
    items = []
    for i in range(n):
        if layout == "across":
            t = i / (n - 1)
            z = 6.8 + bow * (t - 0.5) * 2 + 0.8 * (1 - (2 * t - 1) ** 2)
            half = 0.82 * z * (W / 2) / cam.f                     # keep the row inside the frame at this depth
            x = -half + 2 * half * t
        else:
            x, z = -1.2 + 2.0 * i / (n - 1), 4.2 + 9.0 * i / (n - 1)
        items.append((x, z, v[i], v[i + 1]))
    pts_ma = []
    for (x, z, o, c) in sorted(items, key=lambda t: -t[1]):
        col = up if c >= o else down
        hh, ll = max(o, c) + abs(rng.gauss(0, 0.4)), min(o, c) - abs(rng.gauss(0, 0.4))
        P = cam.p
        doc.add("Candles", Shape(Path().M(*P(x, Y(hh), z)).L(*P(x, Y(ll), z)), stroke=shade(col, -0.2), width=s * 0.004 * 6 / z))
        y0, y1 = Y(max(o, c)), Y(min(o, c))
        if y1 - y0 < 0.04:
            y1 = y0 + 0.04
        x0, x1, z0, z1 = x - bw / 2, x + bw / 2, z - bw / 2, z + bw / 2
        front = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)]
        sx = x1 if x < 0 else x0
        side = [P(sx, y0, z0), P(sx, y0, z1), P(sx, y1, z1), P(sx, y1, z0)]
        top = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)]
        doc.add("Candles", Shape(polygon(side), fill=shade(col, -0.35)))
        doc.add("Candles", Shape(polygon(front), fill=col))
        doc.add("Candles", Shape(polygon(top), fill=mix(col, "#FFFFFF", 0.35)))
    k = 4
    for i, (x, z, o, c) in enumerate(items):
        seg = v[max(0, i - k):i + 2]
        pts_ma.append(cam.p(x, Y(sum(seg) / len(seg)), z - 0.2))
    doc.add("Trend", Shape(smooth_open(pts_ma), stroke=mix(glow, bg0, 0.6), width=s * 0.01, cap="round"))
    doc.add("Trend", Shape(smooth_open(pts_ma), stroke=glow, width=s * 0.004, cap="round"))
    return doc, _info("candles_3d", "3D Candlestick Chart on Perspective Grid", ["3d candlestick chart", "candlesticks", "perspective grid",
                      "moving average", "stock chart"], ["stock market", "trading", "investing", "crypto", "forex", "finance", "technology", "data"],
                      [up, glow], bg0, tech=True)


STYLES = {"candles_3d": "3D candlesticks on a grid floor", "screen_chart": "Stock chart on an angled screen", "chart_3d": "3D bar chart on a grid floor"}
GENERATORS = {"candles_3d": candles_3d, "screen_chart": screen_chart, "chart_3d": chart_3d}
