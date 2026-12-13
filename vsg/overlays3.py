"""Broadcast and social graphics for videos: a camera viewfinder (REC), a live-stream badge, a weather forecast strip,
a sports score bug, a subscribe button, a market index widget, a crypto ticker and two more news banners (Special
Report, Weather Alert). Every name, team, coin and number is generic or made up: no real brands, logos or people.

layer(kind, t, seed, secs, w, h) -> (rgb, alpha) uint8, like overlays2.layer."""
import math
import random

KINDS = ("viewfinder", "live_stream", "weather", "scoreboard", "subscribe", "market_widget", "crypto_ticker",
         "special_report", "weather_alert")
# these show a running clock or counter, so their clips are not sold as seamless loops
NOLOOP = {"viewfinder", "scoreboard"}

_TEXT = {}


def _loops(secs, period):
    return max(1, int(round(secs / max(0.1, period))))


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _text(key, s, cap, color):
    """A line of text as (rgb, alpha), cached (numbers that change each frame are small and quick to draw)."""
    k = (key, s, round(cap, 1), color)
    if k in _TEXT:
        return _TEXT[k]
    from . import fonts
    from .core import Doc
    from .overlays2 import _render_rgba
    w = fonts.measure(key, s, cap)
    pad = cap * 0.35
    shapes, w, _c, _s = fonts.text(key, s, pad + w / 2, cap * 0.9, cap, None, color)
    d = Doc(max(2, int(math.ceil(w + 2 * pad))), max(2, int(math.ceil(cap * 1.8))), "#000000")
    d.layers = [("T", shapes)]
    out = _render_rgba(d)
    if len(_TEXT) > 600:
        _TEXT.clear()
    _TEXT[k] = out
    return out


class Canvas:
    """An RGBA drawing surface: shapes and text composited 'over' (the result is the graphic on transparent)."""

    def __init__(self, w, h):
        import numpy as np
        self.np = np
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)

    def _over(self, cov, color, alpha=1.0, x0=0, y0=0):
        np = self.np
        hh, ww = cov.shape[:2]
        x1, y1 = min(self.w, x0 + ww), min(self.h, y0 + hh)
        sx, sy = max(0, -x0), max(0, -y0)
        x0, y0 = max(0, x0), max(0, y0)
        if x1 <= x0 or y1 <= y0:
            return
        m = cov[sy:sy + y1 - y0, sx:sx + x1 - x0].astype(np.float32) * (alpha / 255.0)
        col = color if isinstance(color, np.ndarray) else np.array(color, np.float32)
        if col.ndim == 3:
            col = col[sy:sy + y1 - y0, sx:sx + x1 - x0]
        R, A = self.rgb[y0:y1, x0:x1], self.a[y0:y1, x0:x1]
        na = m + A * (1 - m)
        safe = np.maximum(na, 1e-6)[..., None]
        R[:] = (col * m[..., None] + R * (A * (1 - m))[..., None]) / safe
        A[:] = na

    def shape(self, draw, color, alpha=1.0):
        """draw(mask) paints 255 on a uint8 mask with cv2 (anti-aliased)."""
        import cv2
        np = self.np
        if getattr(self, "_m", None) is None:
            self._m = np.zeros((self.h, self.w), np.uint8)      # one scratch mask, cleared after each shape
        mask = self._m
        draw(mask)
        x0, y0, bw, bh = cv2.boundingRect(mask)
        if bw == 0 or bh == 0:
            return
        crop = mask[y0:y0 + bh, x0:x0 + bw].copy()
        mask[y0:y0 + bh, x0:x0 + bw] = 0
        self._over(crop, _hex(color) if isinstance(color, str) else color, alpha, x0, y0)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0, r=0):
        import cv2
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        r = int(min(r, (x1 - x0) / 2, (y1 - y0) / 2))

        def d(m):
            if r <= 0:
                m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = 255
                return
            cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1)
            cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
            for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
                cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
        self.shape(d, color, alpha)

    def text(self, key, s, x, y, cap, color, anchor="l", alpha=1.0, shadow=False):
        """Text with its cap height centred on y; anchor l / c / r on x. Returns the text's width."""
        rgb, a = _text(key, s, cap, color)
        hh, ww = a.shape
        pad = cap * 0.35
        if anchor == "c":
            x -= ww / 2
        elif anchor == "r":
            x -= ww - pad
        else:
            x -= pad
        X, Y = int(round(x)), int(round(y - hh / 2))
        if shadow:
            import cv2
            sh = cv2.GaussianBlur(a, (0, 0), max(1, cap * 0.08))
            self._over(sh, (0, 0, 0), 0.55 * alpha, X + max(1, int(cap * 0.05)), Y + max(1, int(cap * 0.06)))
        self._over(a, rgb.astype(self.np.float32), alpha, X, Y)
        return ww - 2 * pad

    def out(self):
        np = self.np
        return np.clip(self.rgb, 0, 255).astype(np.uint8), np.clip(self.a * 255, 0, 255).astype(np.uint8)


def _unit(w, h):
    return min(w, h * 16 / 9) / 1920.0 * (1.7 if h > w else (1.25 if h == w else 1.0))


def _clock(sec):
    sec = int(sec)
    return f"{sec // 3600:02d}:{sec // 60 % 60:02d}:{sec % 60:02d}"


# ---------------------------------------------------------------------------------------------------- graphics
def _viewfinder(c, t, r, secs, w, h, u):
    import cv2
    white = (255, 255, 255)
    m = int(min(w, h) * 0.06)
    L, th = int(min(w, h) * 0.07), max(2, int(3 * u))
    for (x, y, dx, dy) in ((m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
        c.shape(lambda k: (cv2.line(k, (x, y), (x + dx * L, y), 255, th, cv2.LINE_AA),
                           cv2.line(k, (x, y), (x, y + dy * L), 255, th, cv2.LINE_AA)), white, 0.95)
    cx, cy, s = w // 2, h // 2, int(18 * u)
    c.shape(lambda k: (cv2.line(k, (cx - s, cy), (cx + s, cy), 255, max(1, th - 1), cv2.LINE_AA),
                       cv2.line(k, (cx, cy - s), (cx, cy + s), 255, max(1, th - 1), cv2.LINE_AA)), white, 0.8)
    if r.random() < 0.6:                                     # rule-of-thirds grid
        for i in (1, 2):
            X, Y = w * i // 3, h * i // 3
            c.shape(lambda k, X=X: cv2.line(k, (X, m), (X, h - m), 255, 1, cv2.LINE_AA), white, 0.22)
            c.shape(lambda k, Y=Y: cv2.line(k, (m, Y), (w - m, Y), 255, 1, cv2.LINE_AA), white, 0.22)
    ty = m + L * 0.55
    if (t * secs) % 1.0 < 0.55:                              # REC blinks once a second
        c.shape(lambda k: cv2.circle(k, (int(m + L * 0.45), int(ty)), int(11 * u), 255, -1, cv2.LINE_AA), (240, 40, 40))
    c.text("montserrat_bold", "REC", m + L * 0.45 + 22 * u, ty, 24 * u, "#FFFFFF", shadow=True)
    c.text("montserrat", _clock(t * secs + r.randrange(0, 400)), w / 2, ty, 24 * u, "#FFFFFF", "c", shadow=True)
    # battery, top right
    bx1, bw, bh = int(w - m - L * 0.4), int(54 * u), int(24 * u)
    c.rect(bx1 - bw, ty - bh / 2, bx1, ty + bh / 2, white, 0.0)
    c.shape(lambda k: cv2.rectangle(k, (bx1 - bw, int(ty - bh / 2)), (bx1, int(ty + bh / 2)), 255, max(1, int(2 * u)), cv2.LINE_AA), white)
    c.rect(bx1, ty - bh / 5, bx1 + 5 * u, ty + bh / 5, white)
    for i in range(3):
        c.rect(bx1 - bw + 5 * u + i * (bw - 10 * u) / 3, ty - bh / 2 + 5 * u, bx1 - bw + 5 * u + (i + 1) * (bw - 10 * u) / 3 - 3 * u,
               ty + bh / 2 - 5 * u, white)
    by = h - m - L * 0.45
    c.text("montserrat", r.choice(["4K  60FPS", "4K  30FPS", "UHD  24P", "HD  60FPS"]), m + L * 0.45, by, 22 * u, "#FFFFFF", shadow=True)
    c.text("montserrat", f"ISO {r.choice([100, 200, 400, 800])}   1/{r.choice([50, 60, 125])}   F{r.choice(['1.8', '2.8', '4.0'])}",
           w - m - L * 0.45, by, 22 * u, "#FFFFFF", "r", shadow=True)


def _live_stream(c, t, r, secs, w, h, u):
    import cv2
    x, y = int(40 * u), int(40 * u)
    c.rect(x, y, x + 92 * u, y + 44 * u, (230, 30, 50), r=8 * u)
    c.text("montserrat_bold", "LIVE", x + 46 * u, y + 22 * u, 22 * u, "#FFFFFF", "c")
    base = r.randrange(800, 40000)
    v = base + int(base * 0.04 * (math.sin(math.tau * t) + 0.5 * math.sin(math.tau * 3 * t + 1.3)))   # drifts, loops
    c.rect(x + 102 * u, y, x + 250 * u, y + 44 * u, (0, 0, 0), 0.55, r=8 * u)
    ex, ey = int(x + 124 * u), int(y + 22 * u)
    c.shape(lambda k: (cv2.ellipse(k, (ex, ey), (int(12 * u), int(7 * u)), 0, 0, 360, 255, max(1, int(2 * u)), cv2.LINE_AA),
                       cv2.circle(k, (ex, ey), int(3.5 * u), 255, -1, cv2.LINE_AA)), (255, 255, 255))
    c.text("montserrat_bold", f"{v:,}", x + 145 * u, y + 22 * u, 20 * u, "#FFFFFF")
    # hearts floating up the right side, as viewers react
    cols = [(255, 60, 90), (255, 120, 160), (255, 90, 60), (200, 90, 255), (255, 200, 60)]
    for i in range(16):
        rr = random.Random(i * 7 + 1)
        speed = _loops(secs, 2.5 + 1.5 * rr.random())
        u_ = (rr.random() + speed * t) % 1.0
        hx = w - 90 * u + math.sin(math.tau * (u_ * 1.3 + rr.random())) * 30 * u
        hy = h - 60 * u - u_ * h * 0.55
        sz = (14 + 10 * rr.random()) * u * (0.6 + 0.6 * min(1.0, u_ * 4))
        al = min(1.0, u_ * 6) * (1 - max(0.0, (u_ - 0.7) / 0.3))
        pts = []
        for j in range(24):
            q = math.tau * j / 24
            px = 16 * math.sin(q) ** 3
            py = -(13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))
            pts.append([int((hx + px * sz / 16) * 16), int((hy + py * sz / 16) * 16)])
        import numpy as np
        arr = np.array(pts, np.int32)
        c.shape(lambda k, arr=arr: cv2.fillPoly(k, [arr], 255, cv2.LINE_AA, shift=4), cols[i % len(cols)], al)


_DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]


def _weather_icon(c, kind, cx, cy, s, t, secs):
    import cv2
    sun, cloud, rain = (255, 196, 40), (235, 240, 248), (90, 170, 255)
    if kind in ("sun", "partly"):
        sx, sy = (cx, cy) if kind == "sun" else (cx - s * 0.25, cy - s * 0.2)
        rot = math.tau * _loops(secs, 12) * t / 8
        def d(k):
            cv2.circle(k, (int(sx), int(sy)), int(s * 0.32), 255, -1, cv2.LINE_AA)
            for i in range(8):
                a = rot + i * math.tau / 8
                cv2.line(k, (int(sx + math.cos(a) * s * 0.45), int(sy + math.sin(a) * s * 0.45)),
                         (int(sx + math.cos(a) * s * 0.62), int(sy + math.sin(a) * s * 0.62)), 255, max(1, int(s * 0.07)), cv2.LINE_AA)
        c.shape(d, sun)
    if kind in ("partly", "cloud", "rain"):
        ox = s * 0.1 if kind == "partly" else 0
        def d(k):
            for (dx, dy, rr) in ((-0.22, 0.08, 0.22), (0.02, -0.06, 0.3), (0.26, 0.08, 0.2)):
                cv2.circle(k, (int(cx + ox + dx * s), int(cy + dy * s)), int(rr * s), 255, -1, cv2.LINE_AA)
            cv2.rectangle(k, (int(cx + ox - 0.22 * s), int(cy + 0.05 * s)), (int(cx + ox + 0.26 * s), int(cy + 0.28 * s)), 255, -1)
        c.shape(d, cloud)
    if kind == "rain":
        for i in range(3):
            ph = (t * _loops(secs, 0.9) + i / 3) % 1.0
            x = cx - s * 0.2 + i * s * 0.2
            y = cy + s * 0.35 + ph * s * 0.35
            c.shape(lambda k, x=x, y=y: cv2.line(k, (int(x), int(y)), (int(x - s * 0.05), int(y + s * 0.12)), 255,
                                                 max(1, int(s * 0.06)), cv2.LINE_AA), rain, 1 - ph)


def _weather(c, t, r, secs, w, h, u):
    import cv2
    n = 5 if w >= h else 3
    cw, chh = 170 * u, 190 * u
    W = n * cw + 40 * u
    x0 = (w - W) / 2 if h > w else w - W - 60 * u
    y0 = h - chh - (260 if h > w else 70) * u
    acc = r.choice([(0, 120, 230), (0, 150, 140), (40, 90, 200)])
    c.rect(x0, y0 - 46 * u, x0 + 210 * u, y0 + 6 * u, acc, r=6 * u)
    c.text("bebas", "WEATHER", x0 + 105 * u, y0 - 20 * u, 30 * u, "#FFFFFF", "c")
    c.rect(x0, y0, x0 + W, y0 + chh, (12, 22, 40), 0.86, r=10 * u)
    start = r.randrange(7)
    hi = r.randrange(48, 88)
    for i in range(n):
        x = x0 + 20 * u + i * cw
        c.text("montserrat_bold", _DAYS[(start + i) % 7], x + cw / 2, y0 + 30 * u, 20 * u, "#FFFFFF", "c")
        kind = r.choice(["sun", "partly", "cloud", "rain", "sun", "partly"])
        _weather_icon(c, kind, x + cw / 2, y0 + 92 * u, 64 * u, t, secs)
        H = hi + r.randrange(-6, 7)
        Lo = H - r.randrange(8, 18)
        tw = c.text("montserrat_bold", str(H), x + cw / 2 - 26 * u, y0 + 158 * u, 26 * u, "#FFFFFF", "c")
        dx = int(x + cw / 2 - 26 * u + tw / 2 + 6 * u)
        c.shape(lambda k, dx=dx: cv2.circle(k, (dx, int(y0 + 146 * u)), max(2, int(4 * u)), 255, max(1, int(2 * u)), cv2.LINE_AA), (255, 255, 255))
        tw2 = c.text("montserrat", str(Lo), x + cw / 2 + 30 * u, y0 + 158 * u, 22 * u, "#9FB0C8", "c")
        dx2 = int(x + cw / 2 + 30 * u + tw2 / 2 + 5 * u)
        c.shape(lambda k, dx2=dx2: cv2.circle(k, (dx2, int(y0 + 148 * u)), max(2, int(3 * u)), 255, max(1, int(2 * u)), cv2.LINE_AA), (159, 176, 200))


_TEAMS = ["HWK", "BLZ", "RVN", "TGR", "WLF", "STR", "BOL", "FOX", "VPR", "KNG", "RCK", "SHK", "LNX", "MAV", "CMT", "TTN"]


def _scoreboard(c, t, r, secs, w, h, u):
    x, y = 48 * u, 48 * u
    a_, b_ = r.sample(_TEAMS, 2)
    ca, cb = r.sample([(200, 30, 45), (20, 80, 200), (240, 160, 0), (0, 140, 90), (120, 40, 170), (20, 20, 20)], 2)
    sa, sb = r.randrange(0, 5), r.randrange(0, 5)
    rowh, tw, sw = 52 * u, 110 * u, 64 * u
    c.rect(x, y, x + tw * 2 + sw * 2 + 160 * u, y + rowh, (14, 18, 28), 0.92, r=6 * u)
    c.rect(x, y, x + tw, y + rowh, ca, r=6 * u)
    c.text("bebas", a_, x + tw / 2, y + rowh / 2, 30 * u, "#FFFFFF", "c")
    c.text("montserrat_bold", str(sa), x + tw + sw / 2, y + rowh / 2, 26 * u, "#FFFFFF", "c")
    c.rect(x + tw + sw, y, x + tw * 2 + sw, y + rowh, cb)
    c.text("bebas", b_, x + tw * 1.5 + sw, y + rowh / 2, 30 * u, "#FFFFFF", "c")
    c.text("montserrat_bold", str(sb), x + tw * 2 + sw * 1.5, y + rowh / 2, 26 * u, "#FFFFFF", "c")
    per = r.choice(["1ST", "2ND", "3RD", "4TH", "Q2", "Q3"])
    left = r.randrange(120, 900) - t * secs
    clock = f"{int(left) // 60}:{int(left) % 60:02d}"
    c.text("montserrat_bold", per, x + tw * 2 + sw * 2 + 34 * u, y + rowh / 2, 20 * u, "#F5B700", "c")
    c.text("montserrat_bold", clock, x + tw * 2 + sw * 2 + 110 * u, y + rowh / 2, 22 * u, "#FFFFFF", "c")


def _subscribe(c, t, r, secs, w, h, u):
    import cv2
    import numpy as np
    k = _loops(secs, 5.0)
    p = (t * k) % 1.0                                        # one click cycle every ~5 s
    bw, bh = 340 * u, 78 * u
    cx, cy = w / 2, h * (0.8 if h > w else 0.78)
    pop = 1 + 0.08 * math.exp(-((p - 0.37) / 0.04) ** 2)
    done = p > 0.36                       # stays SUBSCRIBED while it fades out; the next cycle fades in fresh
    col = (120, 120, 128) if done else (230, 32, 40)
    fade = min(1.0, p / 0.06) * min(1.0, (1 - p) / 0.06)
    x0, x1 = cx - bw * pop / 2, cx + bw * pop / 2
    c.rect(x0, cy - bh * pop / 2, x1, cy + bh * pop / 2, col, fade, r=bh / 2)
    c.text("montserrat_bold", "SUBSCRIBED" if done else "SUBSCRIBE", cx, cy, 24 * u, "#FFFFFF", "c", fade)
    # the bell beside the button rings after the click
    bx, by = x1 + 56 * u, cy
    c.rect(bx - 40 * u, by - 40 * u, bx + 40 * u, by + 40 * u, (255, 255, 255), 0.95 * fade, r=40 * u)
    sw_ = 0.45 * math.sin(math.tau * 4 * (p - 0.45) / 0.25) * (1 - (p - 0.45) / 0.25) if 0.45 < p < 0.7 else 0.0
    pts = [(-14, 10), (-12, -4), (-8, -12), (0, -16), (8, -12), (12, -4), (14, 10)]
    ca, sa = math.cos(sw_), math.sin(sw_)
    poly = np.array([[int((bx + (px * ca - (py + 14) * sa) * u * 1.3) * 16), int((by - 14 * u * 1.3 + (px * sa + (py + 14) * ca) * u * 1.3) * 16)]
                     for px, py in pts], np.int32)
    c.shape(lambda m: (cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4),
                       cv2.circle(m, (int(bx + 20 * u * sa), int(by + 18 * u * ca)), int(5 * u), 255, -1, cv2.LINE_AA)),
            (30, 30, 36), fade)
    # the pointer comes in, clicks, and leaves
    if 0.15 < p < 0.85:
        q = (p - 0.15) / 0.2 if p < 0.35 else (1.0 if p < 0.6 else 1 - (p - 0.6) / 0.25)
        q = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, q)))
        px = cx + 60 * u + (1 - q) * w * 0.25
        py = cy + 10 * u + (1 - q) * h * 0.18
        press = 0.9 if 0.34 < p < 0.4 else 1.0
        arrow = [(0, 0), (0, 34), (9, 26), (16, 41), (22, 38), (15, 24), (27, 24)]
        poly2 = np.array([[int((px + ax * u * press) * 16), int((py + ay * u * press) * 16)] for ax, ay in arrow], np.int32)
        c.shape(lambda m: cv2.fillPoly(m, [poly2], 255, cv2.LINE_AA, shift=4), (255, 255, 255))
        c.shape(lambda m: cv2.polylines(m, [poly2], True, 255, max(1, int(2 * u)), cv2.LINE_AA, shift=4), (20, 20, 20))


def _market_widget(c, t, r, secs, w, h, u):
    import cv2
    import numpy as np
    pw, ph = 420 * u, 230 * u
    x0 = w - pw - 50 * u if w >= h else (w - pw) / 2
    y0 = 50 * u if w >= h else h * 0.12
    c.rect(x0, y0, x0 + pw, y0 + ph, (10, 16, 30), 0.9, r=12 * u)
    name = r.choice(["MARKET INDEX", "GLOBAL 500", "TECH INDEX", "WORLD SHARES", "COMPOSITE"])
    c.text("montserrat_bold", name, x0 + 24 * u, y0 + 32 * u, 18 * u, "#9FB0C8")
    # the price line: a loop of smooth waves (it wraps seamlessly), drawn growing to the right as it scrolls
    f = [(1, r.random(), 0.5), (2, r.random(), 0.3), (5, r.random(), 0.15), (11, r.random(), 0.08)]
    trend = r.choice((1, 1, -1))

    def val(x):
        return sum(a * math.sin(math.tau * (k * x + ph_)) for k, ph_, a in f)
    n = 90
    xs = np.linspace(0, 1, n)
    off = t
    ys = np.array([val((x * 0.5 + off) % 1.0) for x in xs]) * trend
    lo, hi = ys.min(), ys.max()
    gx0, gx1, gy0, gy1 = x0 + 24 * u, x0 + pw - 24 * u, y0 + 110 * u, y0 + ph - 22 * u
    pts = np.array([[int((gx0 + x * (gx1 - gx0)) * 16), int((gy1 - (y - lo) / max(1e-6, hi - lo) * (gy1 - gy0)) * 16)] for x, y in zip(xs, ys)], np.int32)
    up = ys[-1] >= ys[0]
    col = (43, 214, 123) if up else (255, 77, 94)
    fillpts = np.vstack([pts, [[int(gx1 * 16), int(gy1 * 16)], [int(gx0 * 16), int(gy1 * 16)]]])
    c.shape(lambda m: cv2.fillPoly(m, [fillpts], 255, cv2.LINE_AA, shift=4), col, 0.18)
    c.shape(lambda m: cv2.polylines(m, [pts], False, 255, max(1, int(3 * u)), cv2.LINE_AA, shift=4), col)
    base = r.uniform(1800, 9800)
    v = base * (1 + 0.004 * ys[-1])
    ch = (ys[-1] - ys[0]) * 0.6
    c.text("montserrat_bold", f"{v:,.2f}", x0 + 24 * u, y0 + 76 * u, 34 * u, "#FFFFFF")
    c.text("montserrat_bold", f"{'+' if up else ''}{ch:.2f}%", x0 + pw - 24 * u, y0 + 76 * u, 22 * u,
           "#2BD67B" if up else "#FF4D5E", "r")


def layer(kind, t, seed, secs, w, h):
    r = random.Random(f"{kind}|{seed}")
    u = _unit(w, h)
    if kind == "crypto_ticker":
        from . import overlays2
        return overlays2.layer("ticker", t, seed, secs, w, h, crypto=True)
    if kind in ("special_report", "weather_alert"):
        from . import overlays2
        return overlays2.layer("news", t, seed, secs, w, h, variant=kind)
    c = Canvas(w, h)
    {"viewfinder": _viewfinder, "live_stream": _live_stream, "weather": _weather, "scoreboard": _scoreboard,
     "subscribe": _subscribe, "market_widget": _market_widget}[kind](c, t, r, secs, w, h, u)
    return c.out()
