"""Broadcast and social graphics for videos: a camera viewfinder (REC), a live-stream badge, a weather forecast strip,
a sports score bug, a subscribe button, a market index widget, a crypto ticker and two more news banners (Special
Report, Weather Alert). Every name, team, coin and number is generic or made up: no real brands, logos or people.

layer(kind, t, seed, secs, w, h) -> (rgb, alpha) uint8, like overlays2.layer."""
import math
import random

KINDS = ("viewfinder", "live_stream", "weather", "scoreboard", "subscribe", "market_widget", "crypto_ticker",
         "special_report", "weather_alert", "lower_third", "notifications", "like_button", "live_chat", "on_air",
         "swipe_up", "loading", "countdown", "sale_badge", "rating_stars", "location_pin", "chat_bubbles",
         "battery_charge", "audio_player", "kpi_ring", "speed_gauge")
# these show a running clock or counter, so their clips are not sold as seamless loops
NOLOOP = {"viewfinder", "scoreboard"}

_TEXT = {}
import contextvars
_SCALE = contextvars.ContextVar("overlay_scale", default=1.0)     # the Large versions draw everything bigger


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
    w = fonts.measure(key, s, cap, keep_case=True)           # as written: messages read in normal case
    pad = cap * 0.35
    shapes, w, _c, _s = fonts.text(key, s, pad + w / 2, cap * 0.9, cap, None, color, keep_case=True)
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
    return min(w, h * 16 / 9) / 1920.0 * (1.7 if h > w else (1.25 if h == w else 1.0)) * _SCALE.get()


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


def _cursor(c, px, py, u, press=1.0):
    import cv2
    import numpy as np
    arrow = [(0, 0), (0, 34), (9, 26), (16, 41), (22, 38), (15, 24), (27, 24)]
    poly = np.array([[int((px + ax * u * press) * 16), int((py + ay * u * press) * 16)] for ax, ay in arrow], np.int32)
    c.shape(lambda m: cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4), (255, 255, 255))
    c.shape(lambda m: cv2.polylines(m, [poly], True, 255, max(1, int(2 * u)), cv2.LINE_AA, shift=4), (20, 20, 20))


def _heart_poly(cx, cy, size):
    import numpy as np
    pts = []
    for j in range(32):
        q = math.tau * j / 32
        px = 16 * math.sin(q) ** 3
        py = -(13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))
        pts.append([int((cx + px * size / 16) * 16), int((cy + py * size / 16) * 16)])
    return np.array(pts, np.int32)


_FIRST = ["Jordan", "Alex", "Taylor", "Morgan", "Casey", "Riley", "Jamie", "Avery", "Quinn", "Drew", "Sam", "Robin"]
_LAST = ["Ellison", "Marlow", "Hayes", "Bennett", "Calloway", "Reyes", "Whitaker", "Lindqvist", "Okafor", "Delgado"]
_ROLES = ["Reporter", "Senior Correspondent", "Market Analyst", "Meteorologist", "Founder & CEO", "Head Chef",
          "Travel Host", "Sports Editor", "Lead Designer", "Science Writer", "Fitness Coach", "Product Manager"]


def _lower_third(c, t, r, secs, w, h, u):
    acc = r.choice([(0, 132, 255), (230, 40, 70), (0, 170, 140), (250, 170, 0), (140, 80, 230)])
    name = f"{r.choice(_FIRST)} {r.choice(_LAST)}".upper()
    role = r.choice(_ROLES).upper()
    x0 = 90 * u if w >= h else 50 * u
    y0 = h - (230 if w >= h else 420) * u
    from . import fonts
    nw = fonts.measure("montserrat_bold", name, 38 * u, keep_case=True)
    rw_ = fonts.measure("montserrat", role, 22 * u, keep_case=True)
    W = max(nw, rw_) + 70 * u
    c.rect(x0, y0, x0 + 12 * u, y0 + 132 * u, acc)
    c.rect(x0 + 12 * u, y0, x0 + 12 * u + W, y0 + 80 * u, (255, 255, 255), 0.97)
    c.text("montserrat_bold", name, x0 + 40 * u, y0 + 40 * u, 38 * u, "#111827")
    c.rect(x0 + 12 * u, y0 + 80 * u, x0 + 12 * u + rw_ + 60 * u, y0 + 132 * u, acc)
    c.text("montserrat", role, x0 + 40 * u, y0 + 106 * u, 22 * u, "#FFFFFF")
    k = _loops(secs, 5.0)                                     # a light sweeps across now and then
    p = (t * k) % 1.0
    if p < 0.25:
        sx = x0 + (W + 40 * u) * (p / 0.25)
        import cv2
        import numpy as np
        poly = np.array([[int((sx) * 16), int(y0 * 16)], [int((sx + 40 * u) * 16), int(y0 * 16)],
                         [int((sx + 10 * u) * 16), int((y0 + 80 * u) * 16)], [int((sx - 30 * u) * 16), int((y0 + 80 * u) * 16)]], np.int32)
        clip_x1 = int(x0 + 12 * u + W)
        def d(m):
            cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4)
            m[:, clip_x1:] = 0
            m[:, :int(x0 + 12 * u)] = 0
        c.shape(d, acc, 0.25)


_NOTES = [("Messages", "New message", "Are we still on for tonight?", (52, 199, 89), "chat"),
          ("Bank", "Payment received", "$250.00 was added to your account", (0, 122, 255), "money"),
          ("Delivery", "Your order has shipped", "Arriving tomorrow by 8 PM", (255, 149, 0), "box"),
          ("Social", "New follower", "Someone started following you", (255, 45, 85), "heart"),
          ("Calendar", "Meeting in 10 minutes", "Weekly team sync", (175, 82, 222), "cal"),
          ("Fitness", "Goal reached", "You hit 10,000 steps today", (255, 59, 48), "bolt")]


def _notifications(c, t, r, secs, w, h, u):
    import cv2
    notes = _NOTES[:]
    r.shuffle(notes)
    dark = r.random() < 0.5
    k = _loops(secs, 2.5)
    i = int(t * k) % len(notes)
    p = (t * k) % 1.0
    app, title, body, col, icon = notes[i]
    cw, ch = min(w * 0.9, 760 * u), 132 * u
    x0 = (w - cw) / 2 if h >= w else w - cw - 40 * u
    slide = min(1.0, p / 0.12) if p < 0.5 else min(1.0, (1 - p) / 0.12)
    slide = 0.5 - 0.5 * math.cos(math.pi * slide)
    y0 = 40 * u - (1 - slide) * (ch + 60 * u)
    bg = (38, 38, 42) if dark else (250, 250, 252)
    c.rect(x0, y0, x0 + cw, y0 + ch, bg, 0.96 * slide + 0.04, r=26 * u)
    ix, iy, isz = x0 + 26 * u, y0 + 28 * u, 76 * u
    c.rect(ix, iy, ix + isz, iy + isz, col, r=18 * u)
    gx, gy = int(ix + isz / 2), int(iy + isz / 2)
    s_ = isz * 0.28
    if icon == "chat":
        c.shape(lambda m: cv2.ellipse(m, (gx, gy - 2), (int(s_ * 1.2), int(s_)), 0, 0, 360, 255, -1, cv2.LINE_AA), (255, 255, 255))
    elif icon == "heart":
        poly = _heart_poly(gx, gy + s_ * 0.1, s_ * 1.1)
        c.shape(lambda m: cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4), (255, 255, 255))
    elif icon == "money":
        c.text("montserrat_bold", "$", gx, gy, s_ * 1.8, "#FFFFFF", "c")
    elif icon == "box":
        c.shape(lambda m: cv2.rectangle(m, (int(gx - s_), int(gy - s_)), (int(gx + s_), int(gy + s_)), 255, max(1, int(4 * u)), cv2.LINE_AA), (255, 255, 255))
        c.shape(lambda m: cv2.line(m, (int(gx - s_), int(gy - s_ * 0.2)), (int(gx + s_), int(gy - s_ * 0.2)), 255, max(1, int(4 * u)), cv2.LINE_AA), (255, 255, 255))
    elif icon == "cal":
        c.text("montserrat_bold", str(r.randrange(1, 29)), gx, gy + 3 * u, s_ * 1.4, "#FFFFFF", "c")
    else:
        import numpy as np
        bolt = np.array([[int((gx + dx * s_) * 16), int((gy + dy * s_) * 16)] for dx, dy in
                         ((0.2, -1.1), (-0.6, 0.15), (-0.05, 0.15), (-0.25, 1.1), (0.6, -0.15), (0.05, -0.15))], np.int32)
        c.shape(lambda m: cv2.fillPoly(m, [bolt], 255, cv2.LINE_AA, shift=4), (255, 255, 255))
    fg, sub = ("#FFFFFF", "#B9BCC6") if dark else ("#111111", "#5B5E66")
    tx = ix + isz + 24 * u
    c.text("montserrat", app.upper(), tx, y0 + 36 * u, 16 * u, sub)
    c.text("montserrat", "now", x0 + cw - 30 * u, y0 + 36 * u, 16 * u, sub, "r")
    c.text("montserrat_bold", title, tx, y0 + 70 * u, 24 * u, fg)
    c.text("montserrat", body, tx, y0 + 104 * u, 20 * u, sub)


def _like_button(c, t, r, secs, w, h, u):
    import cv2
    k = _loops(secs, 5.0)
    p = (t * k) % 1.0
    fade = min(1.0, p / 0.06) * min(1.0, (1 - p) / 0.06)
    liked = p > 0.36
    base = r.randrange(1200, 98000)
    n = base + (1 if liked else 0)
    def short(v):
        return f"{v / 1000:.1f}K" if v >= 10000 else f"{v:,}"
    bw, bh = 300 * u, 84 * u
    cx, cy = w / 2, h * (0.78 if h > w else 0.75)
    pop = 1 + 0.12 * math.exp(-((p - 0.37) / 0.035) ** 2)
    c.rect(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, (255, 255, 255), 0.96 * fade, r=bh / 2)
    hx, hy = cx - bw / 2 + 58 * u, cy + 2 * u
    poly = _heart_poly(hx, hy, 26 * u * pop)
    if liked:
        c.shape(lambda m: cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4), (240, 40, 70), fade)
    else:
        c.shape(lambda m: cv2.polylines(m, [poly], True, 255, max(2, int(4 * u)), cv2.LINE_AA, shift=4), (40, 40, 48), fade)
    if 0.36 < p < 0.6:                                        # a little burst when it's liked
        q = (p - 0.36) / 0.24
        for j in range(10):
            a = math.tau * j / 10
            d0, d1 = 34 * u + q * 30 * u, 42 * u + q * 44 * u
            c.shape(lambda m, a=a, d0=d0, d1=d1: cv2.line(m, (int(hx + math.cos(a) * d0), int(hy + math.sin(a) * d0)),
                                                         (int(hx + math.cos(a) * d1), int(hy + math.sin(a) * d1)), 255,
                                                         max(1, int(4 * u)), cv2.LINE_AA), (240, 40, 70), (1 - q) * fade)
    c.text("montserrat_bold", "LIKED" if liked else "LIKE", hx + 50 * u, cy - 14 * u, 20 * u, "#E62846" if liked else "#282830", alpha=fade)
    c.text("montserrat", short(n), hx + 50 * u, cy + 16 * u, 20 * u, "#55555F", alpha=fade)
    if 0.15 < p < 0.85:
        q = (p - 0.15) / 0.2 if p < 0.35 else (1.0 if p < 0.6 else 1 - (p - 0.6) / 0.25)
        q = 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, q)))
        _cursor(c, hx + 6 * u + (1 - q) * w * 0.25, hy + 4 * u + (1 - q) * h * 0.18, u, 0.9 if 0.34 < p < 0.4 else 1.0)


_CHAT = ["Hello everyone!", "This is amazing", "Great stream today", "Let's go!", "First time here", "Love this",
         "So cool", "Can't wait for the next one", "Wow", "Hi from the coast", "Best part so far", "Agreed!",
         "Turn it up", "Ha ha nice", "Where can I learn more?", "Incredible view", "Happy Friday!", "Thanks for sharing"]


def _live_chat(c, t, r, secs, w, h, u):
    import numpy as np
    pw = min(w * 0.42 if w >= h else w * 0.84, 620 * u)
    ph = min(h * 0.55, 520 * u)
    x0 = 40 * u if w >= h else (w - pw) / 2
    y1 = h - 60 * u if w >= h else h * 0.8
    y0 = y1 - ph
    c.rect(x0, y0 - 54 * u, x0 + pw, y1, (12, 14, 20), 0.72, r=16 * u)
    c.text("montserrat_bold", "LIVE CHAT", x0 + 24 * u, y0 - 26 * u, 18 * u, "#FFFFFF")
    c.rect(x0 + pw - 70 * u, y0 - 36 * u, x0 + pw - 24 * u, y0 - 16 * u, (230, 30, 50), r=5 * u)
    c.text("montserrat_bold", "LIVE", x0 + pw - 47 * u, y0 - 26 * u, 11 * u, "#FFFFFF", "c")
    lines = []
    cols = ["#FF7A90", "#7AC8FF", "#9BE38A", "#FFD36B", "#C59BFF", "#FFA36B", "#6BE3D7"]
    for i in range(14):
        lines.append((f"{r.choice(['user', 'viewer', 'fan', 'guest'])}{r.randrange(10, 9999)}", r.choice(_CHAT), r.choice(cols)))
    lh = 44 * u
    L = lh * len(lines)
    k = _loops(secs, 2.2 * len(lines))                         # one message scrolls in about every 2 s
    off = (t * k * L) % L
    # draw onto a sub canvas the size of the panel, fade the top
    sub = Canvas(int(pw), int(ph))
    for j in range(len(lines) * 2):
        nm, msg, col = lines[j % len(lines)]
        y = ph - 24 * u - (j * lh - off) if False else ph - 24 * u - j * lh + off
        if y < -lh or y > ph + lh:
            continue
        tw = sub.text("montserrat_bold", nm, 22 * u, y, 18 * u, col)
        sub.text("montserrat", msg, 22 * u + tw + 12 * u, y, 18 * u, "#FFFFFF")
    rgb, a = sub.out()
    fade = np.clip(np.linspace(0, 1, a.shape[0]) * 4, 0, 1)[:, None]
    c._over((a * fade).astype(np.uint8), rgb.astype(np.float32), 1.0, int(x0), int(y0))


def _on_air(c, t, r, secs, w, h, u):
    import cv2
    x0 = 60 * u if w >= h else (w - 360 * u) / 2
    y0 = 60 * u if w >= h else h * 0.1
    g = 0.75 + 0.25 * (0.5 + 0.5 * math.sin(math.tau * _loops(secs, 2.0) * t))
    glow = Canvas(c.w, c.h)
    glow.rect(x0 - 10 * u, y0 - 10 * u, x0 + 370 * u, y0 + 130 * u, (255, 40, 40), r=26 * u)
    gr, ga = glow.out()
    ga = cv2.GaussianBlur(ga, (0, 0), 18 * u)
    c._over(ga, gr.astype("float32"), 0.55 * g)
    c.rect(x0, y0, x0 + 360 * u, y0 + 120 * u, (int(200 * g + 30), 20, 28), r=22 * u)
    c.rect(x0 + 8 * u, y0 + 8 * u, x0 + 352 * u, y0 + 112 * u, (int(235 * g + 20), 36, 44), r=16 * u)
    c.text("montserrat_bold", "ON AIR", x0 + 180 * u, y0 + 60 * u, 50 * u, "#FFFFFF", "c")
    # live audio bars under the sign
    bars = 24
    bw = 360 * u / bars
    fs = [(r.randrange(1, 4), r.random()) for _ in range(bars)]
    for i in range(bars):
        f1, ph = fs[i]
        v = 0.25 + 0.75 * abs(math.sin(math.tau * (_loops(secs, 0.9) * f1 * t + ph))) * (0.6 + 0.4 * math.sin(math.tau * (i / bars + t)))
        bh = max(4 * u, v * 70 * u)
        x = x0 + i * bw
        c.rect(x + bw * 0.2, y0 + 210 * u - bh, x + bw * 0.8, y0 + 210 * u, (255, 255, 255), 0.92, r=bw * 0.3)


def _swipe_up(c, t, r, secs, w, h, u):
    import cv2
    label = r.choice(["SWIPE UP", "LEARN MORE", "SHOP NOW", "LINK IN BIO", "WATCH NOW"])
    cx = w / 2
    yb = h - (200 if h > w else 120) * u
    k = _loops(secs, 1.4)
    p = (t * k) % 1.0
    bounce = math.sin(math.pi * p) ** 2
    for j in range(3):                                        # chevrons light up one after another, moving up
        q = (p * 3 - j) % 3
        a = max(0.25, 1 - abs(q - 0.5))
        y = yb - 70 * u - j * 34 * u - bounce * 14 * u
        c.shape(lambda m, y=y: cv2.polylines(m, [__import__("numpy").array([[int((cx - 34 * u) * 16), int((y + 16 * u) * 16)],
                                                                             [int(cx * 16), int((y - 16 * u) * 16)],
                                                                             [int((cx + 34 * u) * 16), int((y + 16 * u) * 16)]], "int32")],
                                             False, 255, max(2, int(7 * u)), cv2.LINE_AA, shift=4), (255, 255, 255), a)
    from . import fonts
    tw = fonts.measure("montserrat_bold", label, 28 * u, keep_case=True)
    c.rect(cx - tw / 2 - 34 * u, yb - 30 * u, cx + tw / 2 + 34 * u, yb + 30 * u, (255, 255, 255), 0.96, r=30 * u)
    c.text("montserrat_bold", label, cx, yb, 28 * u, "#111111", "c")


def _loading(c, t, r, secs, w, h, u):
    k = _loops(secs, 5.0)
    p = (t * k) % 1.0
    q = min(1.0, max(0.0, (p - 0.05) / 0.75))
    q = q * q * (3 - 2 * q)                                   # eases in and out
    fade = min(1.0, p / 0.05) * min(1.0, (1 - p) / 0.08)
    bw, bh = min(w * 0.6, 900 * u), 26 * u
    x0, y0 = (w - bw) / 2, h / 2 + 20 * u
    acc = r.choice([(0, 150, 255), (0, 200, 140), (255, 170, 0), (170, 90, 255)])
    c.text("montserrat_bold", r.choice(["LOADING", "UPLOADING", "DOWNLOADING", "INSTALLING"]), x0, y0 - 34 * u, 24 * u, "#FFFFFF", alpha=fade)
    c.text("montserrat_bold", f"{int(round(q * 100))}%", x0 + bw, y0 - 34 * u, 24 * u, "#FFFFFF", "r", fade)
    c.rect(x0, y0, x0 + bw, y0 + bh, (255, 255, 255), 0.25 * fade, r=bh / 2)
    if q > 0.01:
        c.rect(x0, y0, x0 + max(bh, bw * q), y0 + bh, acc, fade, r=bh / 2)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _cycle(t, secs, period):
    """(cycle number, position 0..1 in the cycle) for things that repeat every `period` seconds."""
    k = _loops(secs, period)
    return int(t * k), (t * k) % 1.0


def _fade(p, a=0.05, b=0.06):
    return min(1.0, p / a) * min(1.0, (1 - p) / b)


def _countdown(c, t, r, secs, w, h, u):
    import cv2
    n, p = _cycle(t, secs, 5.0)                     # 5, 4, 3, 2, 1 — one a second — then again
    sec = int(p * 5)
    q = (p * 5) % 1.0
    num = 5 - sec
    cx, cy, R = w / 2, h / 2, 170 * u
    acc = r.choice([(255, 70, 70), (0, 170, 255), (255, 190, 0), (0, 210, 140), (190, 90, 255)])
    c.shape(lambda m: cv2.circle(m, (int(cx), int(cy)), int(R), 255, -1, cv2.LINE_AA), (14, 16, 24), 0.8)
    c.shape(lambda m: cv2.circle(m, (int(cx), int(cy)), int(R), 255, max(2, int(12 * u)), cv2.LINE_AA), (255, 255, 255), 0.18)
    ang = 360 * (1 - q)
    c.shape(lambda m: cv2.ellipse(m, (int(cx), int(cy)), (int(R), int(R)), -90, 0, ang, 255, max(2, int(12 * u)), cv2.LINE_AA), acc)
    pop = 1 + 0.25 * math.exp(-(q / 0.08) ** 2)
    c.text("montserrat_bold", str(num), cx, cy, 150 * u * pop, "#FFFFFF", "c", alpha=min(1.0, (1 - q) / 0.12 + 0.2))


def _starburst(cx, cy, r0, r1, n, rot):
    import numpy as np
    pts = []
    for i in range(n * 2):
        a = rot + math.pi * i / n
        rr = r1 if i % 2 == 0 else r0
        pts.append([int((cx + math.cos(a) * rr) * 16), int((cy + math.sin(a) * rr) * 16)])
    return np.array(pts, np.int32)


def _sale_badge(c, t, r, secs, w, h, u):
    import cv2
    col = r.choice([(230, 30, 50), (255, 120, 0), (240, 190, 0), (20, 20, 20), (0, 150, 255)])
    pct = r.choice([10, 15, 20, 25, 30, 40, 50, 60, 70])
    top = r.choice(["SALE", "SAVE", "DEAL", "OFFER"])
    cx, cy = (w - 260 * u, 260 * u) if w >= h else (w / 2, h * 0.22)
    rot = math.tau * _loops(secs, 20) * t / 16
    beat = 1 + 0.05 * math.sin(math.tau * _loops(secs, 1.2) * t) ** 2
    R = 190 * u * beat
    poly = _starburst(cx, cy, R * 0.86, R, 16, rot)
    c.shape(lambda m: cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4), col)
    c.shape(lambda m: cv2.circle(m, (int(cx), int(cy)), int(R * 0.72), 255, max(2, int(4 * u)), cv2.LINE_AA), (255, 255, 255), 0.85)
    ink = "#111111" if col == (240, 190, 0) else "#FFFFFF"
    c.text("bebas", top, cx, cy - 68 * u * beat, 32 * u * beat, ink, "c")
    c.text("bebas", f"{pct}%", cx, cy + 2 * u * beat, 76 * u * beat, ink, "c")
    c.text("bebas", "OFF", cx, cy + 72 * u * beat, 30 * u * beat, ink, "c")


def _star(cx, cy, R):
    import numpy as np
    pts = []
    for i in range(10):
        a = -math.pi / 2 + math.pi * i / 5
        rr = R if i % 2 == 0 else R * 0.42
        pts.append([int((cx + math.cos(a) * rr) * 16), int((cy + math.sin(a) * rr) * 16)])
    return np.array(pts, np.int32)


def _rating_stars(c, t, r, secs, w, h, u):
    import cv2
    n, p = _cycle(t, secs, 5.0)
    score = r.choice([4.5, 4.6, 4.7, 4.8, 4.9, 5.0])
    reviews = r.randrange(120, 9800)
    fade = _fade(p)
    pw, ph = 620 * u, 190 * u
    x0, y0 = (w - pw) / 2, h * (0.72 if w >= h else 0.7) - ph / 2
    c.rect(x0, y0, x0 + pw, y0 + ph, (255, 255, 255), 0.96 * fade, r=24 * u)
    gold, grey = (255, 184, 0), (220, 222, 228)
    for i in range(5):
        cx, cy = x0 + 70 * u + i * 82 * u, y0 + 70 * u
        fill = max(0.0, min(1.0, score - i))
        on = _ease((p - 0.1 - i * 0.07) / 0.06)               # stars fill one after another
        pop = 1 + 0.22 * math.exp(-(((p - 0.13 - i * 0.07)) / 0.03) ** 2)
        poly = _star(cx, cy, 34 * u * pop)
        c.shape(lambda m, poly=poly: cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4), grey, fade)
        if on * fill > 0:
            clip = int(cx - 34 * u * pop + 68 * u * pop * fill)
            def d(m, poly=poly, clip=clip):
                cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4)
                m[:, clip:] = 0
            c.shape(d, gold, fade * on)
    c.text("montserrat_bold", f"{score:.1f}", x0 + pw - 60 * u, y0 + 70 * u, 46 * u, "#111827", "r", fade)
    c.text("montserrat", f"Based on {reviews:,} reviews", x0 + 36 * u, y0 + 145 * u, 22 * u, "#5B5E66", alpha=fade)


def _location_pin(c, t, r, secs, w, h, u):
    import cv2
    import numpy as np
    n, p = _cycle(t, secs, 4.0)
    col = r.choice([(234, 67, 53), (0, 122, 255), (255, 45, 85), (52, 199, 89), (255, 149, 0)])
    cx, cy = w / 2, h / 2 + 60 * u
    for j in range(3):                                         # ripples spreading from where it lands
        q = (p * 1.0 - 0.25 - j * 0.15)
        if 0 < q < 0.6:
            rr = q / 0.6
            c.shape(lambda m, rr=rr: cv2.ellipse(m, (int(cx), int(cy)), (int(40 * u + rr * 160 * u), int(12 * u + rr * 48 * u)),
                                                 0, 0, 360, 255, max(2, int(4 * u)), cv2.LINE_AA), col, (1 - rr) * 0.8)
    drop = 1 - _ease(p / 0.22)
    bounce = abs(math.sin(math.tau * min(1.0, max(0.0, (p - 0.22) / 0.18)) * 0.75)) * (1 - min(1.0, (p - 0.22) / 0.18)) if p > 0.22 else 0
    py = cy - drop * h * 0.5 - bounce * 40 * u
    fade = _fade(p, 0.02, 0.08)
    c.shape(lambda m: cv2.ellipse(m, (int(cx), int(cy)), (int(26 * u * (1 - drop * 0.6)), int(8 * u)), 0, 0, 360, 255, -1, cv2.LINE_AA), (0, 0, 0), 0.35 * fade)
    R = 46 * u
    pts = [[int((cx + math.cos(a) * R) * 16), int((py - 82 * u + math.sin(a) * R) * 16)] for a in np.linspace(math.pi * 0.82, math.pi * 2.18, 30)]
    pts.append([int(cx * 16), int(py * 16)])
    poly = np.array(pts, np.int32)
    c.shape(lambda m: cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, shift=4), col, fade)
    c.shape(lambda m: cv2.circle(m, (int(cx), int(py - 82 * u)), int(R * 0.42), 255, -1, cv2.LINE_AA), (255, 255, 255), fade)
    lab = r.choice(["YOU ARE HERE", "LOCATION", "DESTINATION", "STORE", "MEETING POINT"])
    la = _ease((p - 0.4) / 0.1) * fade
    if la > 0:
        from . import fonts
        tw = fonts.measure("montserrat_bold", lab, 22 * u, keep_case=True)
        lx, ly = cx + 70 * u, py - 100 * u
        c.rect(lx, ly - 26 * u, lx + tw + 44 * u, ly + 26 * u, (255, 255, 255), 0.97 * la, r=26 * u)
        c.text("montserrat_bold", lab, lx + 22 * u, ly, 22 * u, "#111111", alpha=la)


_CONVO = [("in", "Hey! Are you free later?"), ("out", "Yes! What's up?"), ("in", "Want to grab coffee?"),
          ("out", "Sounds great"), ("in", "See you at 5"), ("out", "Perfect, see you then!")]


def _chat_bubbles(c, t, r, secs, w, h, u):
    """A text conversation building up. The other person's replies start as typing dots that turn into the message
    in place; your own messages just appear. Each new bubble grows in and gently pushes the older ones up."""
    import cv2
    from . import fonts
    k = _loops(secs, 10.0)
    T = (t * k) % 1.0 * 10.0                                  # seconds into this 10 s cycle
    blue = r.choice([(0, 122, 255), (52, 199, 89), (124, 77, 255)])
    grey = (229, 229, 234)
    pw = min(w * 0.8, 760 * u) if w >= h else w * 0.86
    x0 = (w - pw) / 2
    y_bottom = h * (0.82 if w >= h else 0.76)
    fade = min(1.0, T / 0.3) * min(1.0, (10.0 - T) / 0.5)
    cap, bh, th_, gap = 26 * u, 70 * u, 64 * u, 16 * u
    # timeline: (side, text, slot start, message shown at)
    slots, at = [], 0.4
    for side, txt in _CONVO:
        if side == "in":
            slots.append((side, txt, at, at + 0.9))           # typing for 0.9 s first
            at += 1.65
        else:
            slots.append((side, txt, at, at))
            at += 1.15
    y = y_bottom
    for side, txt, s0, s1 in reversed(slots):
        if T < s0:
            continue
        grow = _ease((T - s0) / 0.28)                         # the slot opening up
        shown = T >= s1
        col = grey if side == "in" else blue
        tw = fonts.measure("montserrat", txt, cap, keep_case=True)
        full_w = tw + 56 * u
        if shown:
            q = _ease((T - s1) / 0.22)                        # typing dots widen into the message
            bw = (110 * u) * (1 - q) + full_w * q if side == "in" and s1 > s0 else full_w
            hh = th_ * (1 - q) + bh * q if side == "in" and s1 > s0 else bh
        else:
            q, bw, hh = 0.0, 110 * u, th_
        sc = 0.6 + 0.4 * grow
        bx = x0 if side == "in" else x0 + pw - bw * sc
        top = y - hh * sc
        c.rect(bx, top, bx + bw * sc, y, col, fade * grow, r=hh * sc / 2)
        if not shown:
            for j in range(3):
                a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(math.tau * (T / 0.7 - j * 0.15)))
                cxj = bx + (32 + j * 23) * u * sc
                c.shape(lambda m, cxj=cxj: cv2.circle(m, (int(cxj), int(y - hh * sc / 2)), max(1, int(7 * u * sc)), 255, -1,
                                                      cv2.LINE_AA), (120, 120, 128), a * fade * grow)
        else:
            ta = _ease((q - 0.5) / 0.5) if side == "in" and s1 > s0 else 1.0
            c.text("montserrat", txt, bx + 28 * u * sc, y - hh * sc / 2, cap * sc,
                   "#111111" if side == "in" else "#FFFFFF", alpha=fade * grow * ta)
        y -= (hh * sc + gap) * grow
        if y < h * 0.08:
            break


def _battery_charge(c, t, r, secs, w, h, u):
    import cv2
    import numpy as np
    n, p = _cycle(t, secs, 6.0)
    q = _ease((p - 0.05) / 0.8)
    pct = int(round(q * 100))
    fade = _fade(p)
    bw, bh = 520 * u, 240 * u
    x0, y0 = w / 2 - bw / 2, h / 2 - bh / 2
    col = (255, 59, 48) if pct < 20 else ((255, 204, 0) if pct < 50 else (52, 199, 89))
    c.shape(lambda m: cv2.rectangle(m, (int(x0), int(y0)), (int(x0 + bw), int(y0 + bh)), 255, max(3, int(10 * u)), cv2.LINE_AA), (255, 255, 255), fade)
    c.rect(x0 + bw + 8 * u, y0 + bh * 0.32, x0 + bw + 30 * u, y0 + bh * 0.68, (255, 255, 255), fade, r=6 * u)
    pad = 20 * u
    if q > 0.005:
        c.rect(x0 + pad, y0 + pad, x0 + pad + (bw - 2 * pad) * q, y0 + bh - pad, col, fade, r=8 * u)
    bolt = np.array([[int((w / 2 + dx * 40 * u) * 16), int((h / 2 + dy * 40 * u) * 16)] for dx, dy in
                     ((0.25, -1.4), (-0.75, 0.2), (-0.05, 0.2), (-0.3, 1.4), (0.75, -0.2), (0.05, -0.2))], np.int32)
    g = 0.8 + 0.2 * math.sin(math.tau * t * _loops(secs, 1.0))
    c.shape(lambda m: cv2.fillPoly(m, [bolt], 255, cv2.LINE_AA, shift=4), (255, 255, 255), fade * g)
    c.text("montserrat_bold", f"{pct}%", w / 2, y0 + bh + 70 * u, 48 * u, "#FFFFFF", "c", fade, shadow=True)


def _audio_player(c, t, r, secs, w, h, u):
    import cv2
    pw, ph = min(w * 0.86, 860 * u), 170 * u
    x0 = (w - pw) / 2
    y0 = h - ph - (90 if w >= h else 300) * u
    acc = r.choice([(30, 215, 96), (255, 85, 0), (124, 77, 255), (0, 170, 255), (255, 45, 85)])
    c.rect(x0, y0, x0 + pw, y0 + ph, (16, 18, 26), 0.92, r=24 * u)
    art = 122 * u
    c.rect(x0 + 24 * u, y0 + 24 * u, x0 + 24 * u + art, y0 + 24 * u + art, acc, r=14 * u)
    ax, ay = int(x0 + 24 * u + art / 2), int(y0 + 24 * u + art / 2)
    c.shape(lambda m: cv2.circle(m, (ax, ay), int(art * 0.3), 255, max(2, int(6 * u)), cv2.LINE_AA), (255, 255, 255), 0.85)
    c.shape(lambda m: cv2.circle(m, (ax, ay), int(art * 0.08), 255, -1, cv2.LINE_AA), (255, 255, 255), 0.85)
    title = r.choice(["Morning Drive", "Deep Focus", "Weekend Vibes", "Episode 42: Big Ideas", "Night Lights", "The Daily Brief"])
    who = r.choice(["Podcast", "Now playing", "Radio", "Audio"])
    tx = x0 + 24 * u + art + 30 * u
    c.text("montserrat_bold", title, tx, y0 + 50 * u, 28 * u, "#FFFFFF")
    c.text("montserrat", who, tx, y0 + 88 * u, 20 * u, "#9AA0AE")
    # waveform moving through, played part in colour
    wx0, wx1, wy = tx, x0 + pw - 120 * u, y0 + 132 * u
    bars = 48
    prog = t                                                  # the playhead travels once per loop
    for i in range(bars):
        f = i / bars
        v = 0.25 + 0.75 * abs(math.sin(i * 1.7 + 0.6) * math.sin(math.tau * (t * _loops(secs, 1.0) + i * 0.13)) * 0.6 +
                              math.sin(i * 0.37 + 1.1) * 0.4)
        bx = wx0 + f * (wx1 - wx0)
        bh = max(3 * u, v * 34 * u)
        c.rect(bx, wy - bh / 2, bx + (wx1 - wx0) / bars * 0.55, wy + bh / 2, acc if f < prog else (90, 96, 112), r=2 * u)
    # play / pause button
    px, py = int(x0 + pw - 62 * u), int(y0 + ph / 2)
    c.shape(lambda m: cv2.circle(m, (px, py), int(40 * u), 255, -1, cv2.LINE_AA), (255, 255, 255))
    c.rect(px - 13 * u, py - 15 * u, px - 4 * u, py + 15 * u, (16, 18, 26))
    c.rect(px + 4 * u, py - 15 * u, px + 13 * u, py + 15 * u, (16, 18, 26))


def _kpi_ring(c, t, r, secs, w, h, u):
    import cv2
    n, p = _cycle(t, secs, 5.0)
    goal = r.randrange(62, 97)
    q = _ease((p - 0.05) / 0.6) * goal / 100
    fade = _fade(p)
    acc = r.choice([(0, 170, 255), (52, 199, 89), (255, 149, 0), (175, 82, 222), (255, 59, 92)])
    cx, cy, R = w / 2, h / 2, 190 * u
    th = max(4, int(30 * u))
    c.shape(lambda m: cv2.circle(m, (int(cx), int(cy)), int(R), 255, th, cv2.LINE_AA), (255, 255, 255), 0.18 * fade)
    if q > 0.003:
        c.shape(lambda m: cv2.ellipse(m, (int(cx), int(cy)), (int(R), int(R)), -90, 0, 360 * q, 255, th, cv2.LINE_AA), acc, fade)
    c.text("montserrat_bold", f"{int(round(q * 100))}%", cx, cy - 6 * u, 84 * u, "#FFFFFF", "c", fade, shadow=True)
    c.text("montserrat", r.choice(["Completed", "Goal reached", "Growth", "Satisfaction", "Progress", "Market share"]),
           cx, cy + 66 * u, 24 * u, "#DDE3EE", "c", fade, shadow=True)


def _speed_gauge(c, t, r, secs, w, h, u):
    import cv2
    cx, cy, R = w / 2, h / 2 + 90 * u, 240 * u
    acc = r.choice([(255, 59, 48), (0, 170, 255), (255, 149, 0), (52, 199, 89)])
    th = max(4, int(22 * u))
    c.shape(lambda m: cv2.ellipse(m, (int(cx), int(cy)), (int(R), int(R)), 0, 150, 390, 255, th, cv2.LINE_AA), (255, 255, 255), 0.2)
    v = 0.55 + 0.3 * math.sin(math.tau * _loops(secs, 5.0) * t) + 0.08 * math.sin(math.tau * _loops(secs, 1.3) * t)
    v = max(0.02, min(0.98, v))
    c.shape(lambda m: cv2.ellipse(m, (int(cx), int(cy)), (int(R), int(R)), 0, 150, 150 + 240 * v, 255, th, cv2.LINE_AA), acc)
    for i in range(11):                                        # ticks
        a = math.radians(150 + 24 * i)
        r0, r1 = R - 40 * u, R - (62 if i % 5 == 0 else 52) * u
        c.shape(lambda m, a=a, r0=r0, r1=r1: cv2.line(m, (int(cx + math.cos(a) * r0), int(cy + math.sin(a) * r0)),
                                                     (int(cx + math.cos(a) * r1), int(cy + math.sin(a) * r1)), 255,
                                                     max(1, int(4 * u)), cv2.LINE_AA), (255, 255, 255), 0.8)
    a = math.radians(150 + 240 * v)
    c.shape(lambda m: cv2.line(m, (int(cx), int(cy)), (int(cx + math.cos(a) * (R - 70 * u)), int(cy + math.sin(a) * (R - 70 * u))),
                               255, max(2, int(8 * u)), cv2.LINE_AA), (255, 255, 255))
    c.shape(lambda m: cv2.circle(m, (int(cx), int(cy)), int(18 * u), 255, -1, cv2.LINE_AA), acc)
    unit = r.choice([("MBPS", 1000), ("KM/H", 240), ("MPH", 160), ("RPM x100", 80)])
    c.text("montserrat_bold", str(int(v * unit[1])), cx, cy + 90 * u, 64 * u, "#FFFFFF", "c", shadow=True)
    c.text("montserrat", unit[0], cx, cy + 146 * u, 22 * u, "#C9D2E3", "c", shadow=True)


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
     "subscribe": _subscribe, "market_widget": _market_widget, "lower_third": _lower_third,
     "notifications": _notifications, "like_button": _like_button, "live_chat": _live_chat, "on_air": _on_air,
     "swipe_up": _swipe_up, "loading": _loading, "countdown": _countdown, "sale_badge": _sale_badge,
     "rating_stars": _rating_stars, "location_pin": _location_pin, "chat_bubbles": _chat_bubbles,
     "battery_charge": _battery_charge, "audio_player": _audio_player, "kpi_ring": _kpi_ring,
     "speed_gauge": _speed_gauge}[kind](c, t, r, secs, w, h, u)
    return c.out()
