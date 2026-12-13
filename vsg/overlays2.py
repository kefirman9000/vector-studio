"""More video extras: light leaks, soft bokeh, floating dust, rain, warp-speed stars, a lens flare, a breaking-news
lower third and a stock ticker. All loop seamlessly over the clip.

The glowing ones (light, bokeh, dust, rain, stars, flare) are light that adds onto the picture; light() gives that
light on black. The graphics (news, ticker) are opaque panels with text; layer() gives their colours and coverage.
News and ticker text is generic and invented: no real networks, logos, people or company tickers."""
import math
import random

GLOWS = ("light_leaks", "bokeh", "dust", "rain", "starfield", "lens_flare")
from .overlays3 import KINDS as _K3
GRAPHICS = ("news", "ticker") + _K3
KINDS = GLOWS + GRAPHICS

_CACHE = {}
# scrolling speeds in frame widths per second, about what TV news crawls and tickers do (slow enough to read)
NEWS_SPEED, TICKER_SPEED = 0.07, 0.09


def _loops(secs, period):
    return max(1, int(round(secs / max(0.1, period))))


# ----------------------------------------------------------------------------------------------- glowing extras
def light(kind, t, seed, secs, w, h):
    """The extra's light on black (uint8 RGB), to be added onto a frame."""
    import cv2
    import numpy as np
    r = random.Random(f"{kind}|{seed}")
    k = min(w, h * 16 / 9) / 1920.0
    S = 16
    if kind == "light_leaks":
        # big soft warm blooms drifting round slow loops, swelling and fading: drawn small, blurred, scaled up
        sw, sh = max(32, w // 8), max(18, h // 8)
        img = np.zeros((sh, sw, 3), np.float32)
        warm = [(255, 120, 40), (255, 70, 60), (255, 190, 80), (255, 60, 140), (255, 150, 30), (200, 80, 255)]
        side = r.choice((-1, 1))                       # leaks come in from one side, as from a gap in the camera
        for _ in range(3):
            col = np.array(warm[int(r.random() * len(warm))], np.float32)
            cx0 = (0.0 if side < 0 else 1.0) + side * 0.08 * r.random()
            cy0 = 0.15 + 0.7 * r.random()
            orb = _loops(secs, 8 + 6 * r.random())
            ph = r.random()
            a = math.tau * (orb * t + ph)
            cx = (cx0 - side * (0.12 + 0.12 * math.cos(a))) * sw
            cy = (cy0 + 0.18 * math.sin(a)) * sh
            rad = (0.16 + 0.14 * r.random()) * sw
            g = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(math.tau * (_loops(secs, 5 + 4 * r.random()) * t + ph))) ** 2
            blob = np.zeros((sh, sw), np.float32)
            cv2.circle(blob, (int(cx), int(cy)), int(rad), 1.0, -1)
            blob = cv2.GaussianBlur(blob, (0, 0), rad * 0.6)
            img += blob[..., None] * col * g * 0.6
        img = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
        return img
    if kind == "bokeh":
        # out-of-focus lights: soft-edged discs with a slightly brighter rim, drifting slowly and twinkling
        q = 4
        sw, sh = max(32, w // q), max(18, h // q)
        img = np.zeros((sh, sw, 3), np.float32)
        pal = r.choice([[(255, 196, 120), (255, 160, 80), (255, 230, 170)], [(120, 190, 255), (170, 140, 255), (90, 230, 230)],
                        [(255, 120, 170), (255, 190, 120), (190, 140, 255)], [(255, 240, 210), (255, 215, 150), (230, 230, 255)]])
        n = int(34 * (h / w) / (1080 / 1920)) + 10
        for _ in range(n):
            z = r.random()
            rad = max(2.0, (14 + 56 * z ** 1.6) * k / q)
            passes = _loops(secs, 26 - 10 * z)
            x0, y0, ph = r.random(), r.random(), r.random()
            span = sw + 4 * rad
            x = ((x0 + passes * t) % 1.0) * span - 2 * rad
            y = y0 * sh + math.sin(math.tau * (_loops(secs, 7 + 5 * r.random()) * t + ph)) * rad * 0.6
            g = 0.25 + 0.2 * z + 0.12 * math.sin(math.tau * (_loops(secs, 3 + 3 * r.random()) * t + ph))
            col = np.array(pal[int(r.random() * len(pal))], np.float32)
            disc = np.zeros((sh, sw), np.float32)
            cv2.circle(disc, (int(x * S), int(y * S)), int(rad * S), 1.0, -1, cv2.LINE_AA, shift=4)
            cv2.circle(disc, (int(x * S), int(y * S)), int(rad * 0.93 * S), 0.35, max(1, int(rad * 0.12)), cv2.LINE_AA, shift=4)
            disc = cv2.GaussianBlur(disc, (0, 0), max(0.6, rad * (0.06 + 0.12 * (1 - z))))
            img += disc[..., None] * col * g
        return cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_LINEAR)
    if kind == "dust":
        # motes in a light beam: tiny bright specks wandering on looping paths, some big and out of focus
        img = np.zeros((h, w), np.uint8)
        soft = np.zeros((h // 4 + 1, w // 4 + 1), np.uint8)
        n = int(220 * (h / w) / (1080 / 1920))
        for _ in range(n):
            z = r.random()
            x0, y0 = r.random() * w, r.random() * h
            fx, fy = _loops(secs, 6 + 8 * r.random()), _loops(secs, 5 + 9 * r.random())
            ph1, ph2 = r.random(), r.random()
            A = (20 + 60 * r.random()) * k
            x = x0 + A * math.sin(math.tau * (fx * t + ph1))
            y = y0 + A * 0.8 * math.sin(math.tau * (fy * t + ph2)) - A * 0.3 * math.cos(math.tau * (fx * t + ph2))
            tw = 0.5 + 0.5 * math.sin(math.tau * (_loops(secs, 2 + 3 * r.random()) * t + ph1))
            if z > 0.9:
                cv2.circle(soft, (int(x / 4), int(y / 4)), max(2, int((4 + 6 * r.random()) * k)), int(60 + 50 * tw), -1, cv2.LINE_AA)
            else:
                cv2.circle(img, (int(x * S), int(y * S)), max(1, int((0.8 + 1.8 * z) * k * S)), int(110 + 140 * tw * z),
                           -1, cv2.LINE_AA, shift=4)
        soft = cv2.resize(cv2.GaussianBlur(soft, (0, 0), 2.5), (w, h))
        m = cv2.add(cv2.GaussianBlur(img, (0, 0), 0.7 * k + 0.3), soft)
        return cv2.merge([m, (m.astype(np.float32) * 0.94).astype(np.uint8), (m.astype(np.float32) * 0.82).astype(np.uint8)])
    if kind == "rain":
        img = np.zeros((h, w), np.uint8)
        n = int(420 * (h / w) / (1080 / 1920))
        slant = 0.18
        for _ in range(n):
            z = r.random() ** 1.3
            L = (18 + 70 * z) * k
            passes = _loops(secs, 1.6 - 0.9 * z)
            x0, y0 = r.random(), r.random()
            u = (y0 + passes * t) % 1.0
            y = u * (h + 2 * L) - L
            x = (x0 * (w + h * slant) - y * slant) % (w + 20) - 10
            v = int(70 + 150 * z)
            cv2.line(img, (int(x * S), int(y * S)), (int((x + L * slant) * S), int((y + L) * S)), v,
                     max(1, int((0.6 + 1.6 * z) * k)), cv2.LINE_AA, shift=4)
        img = cv2.GaussianBlur(img, (0, 0), 0.5 * k + 0.2)
        f = img.astype(np.float32)
        return cv2.merge([(f * 0.86).astype(np.uint8), (f * 0.93).astype(np.uint8), img])
    if kind == "starfield":
        # flying through stars: they stream out from the middle, faster and longer as they come near
        img = np.zeros((h, w), np.uint8)
        cx, cy = w / 2, h / 2
        R = math.hypot(cx, cy) * 1.05
        n = int(380 * max(1.0, (h / w) / (1080 / 1920)))
        for _ in range(n):
            ang = r.random() * math.tau
            passes = _loops(secs, 2.5 + 4 * r.random())
            u = (r.random() + passes * t) % 1.0
            d0 = R * u ** 2.2
            d1 = R * max(0.0, u - 0.035) ** 2.2
            v = int(255 * min(1.0, 0.15 + u * 1.3))
            p0 = (int((cx + math.cos(ang) * d1) * S), int((cy + math.sin(ang) * d1) * S))
            p1 = (int((cx + math.cos(ang) * d0) * S), int((cy + math.sin(ang) * d0) * S))
            cv2.line(img, p0, p1, v, max(1, int((0.6 + 2.2 * u) * k)), cv2.LINE_AA, shift=4)
        glow = cv2.GaussianBlur(img, (0, 0), 2.5 * k + 0.5)
        m = cv2.add(img, glow)
        f = m.astype(np.float32)
        return cv2.merge([(f * 0.88).astype(np.uint8), (f * 0.94).astype(np.uint8), m])
    if kind == "lens_flare":
        # a light just off the frame's edge: glare, star streaks turning slowly, a horizontal anamorphic streak and a
        # row of coloured ghosts through the middle that drift as the light circles a little
        q = 2
        sw, sh = max(32, w // q), max(18, h // q)
        img = np.zeros((sh, sw, 3), np.float32)
        sx0, sy0 = r.choice((0.18, 0.82)), 0.2 + 0.15 * r.random()
        orb = _loops(secs, 10)
        a = math.tau * orb * t
        sx, sy = (sx0 + 0.04 * math.cos(a)) * sw, (sy0 + 0.03 * math.sin(a)) * sh
        g = 0.9 + 0.1 * math.sin(math.tau * _loops(secs, 2.5) * t)
        core = np.zeros((sh, sw), np.float32)
        cv2.circle(core, (int(sx), int(sy)), max(2, int(sw * 0.012)), 1.0, -1, cv2.LINE_AA)
        glare = cv2.GaussianBlur(core, (0, 0), sw * 0.05) * 18 + cv2.GaussianBlur(core, (0, 0), sw * 0.012) * 3
        img += glare[..., None] * np.array([255, 235, 200], np.float32) * g
        streak = np.zeros((sh, sw), np.float32)
        cv2.line(streak, (0, int(sy)), (sw, int(sy)), 1.0, max(1, int(sh * 0.004)), cv2.LINE_AA)
        streak = cv2.GaussianBlur(streak, (0, 0), sh * 0.006) * np.exp(-((np.arange(sw) - sx) / (sw * 0.35)) ** 2)[None, :]
        img += streak[..., None] * np.array([140, 190, 255], np.float32) * 0.9 * g
        rays = np.zeros((sh, sw), np.float32)
        rot = math.tau * _loops(secs, 40) * t / 6
        for i in range(6):
            aa = rot + i * math.pi / 3
            L = sw * (0.12 if i % 2 else 0.2)
            cv2.line(rays, (int(sx), int(sy)), (int(sx + math.cos(aa) * L), int(sy + math.sin(aa) * L)), 0.7, 1, cv2.LINE_AA)
        img += cv2.GaussianBlur(rays, (0, 0), 1.2)[..., None] * np.array([255, 240, 220], np.float32) * g
        cx, cy = sw / 2, sh / 2
        ghosts = [(-0.35, 0.03, (120, 255, 160)), (0.3, 0.05, (255, 150, 90)), (0.6, 0.02, (160, 140, 255)),
                  (0.9, 0.08, (90, 180, 255)), (1.25, 0.035, (255, 200, 120)), (1.6, 0.12, (120, 255, 230))]
        for f_, rr, col in ghosts:
            gx, gy = sx + (cx - sx) * (1 + f_), sy + (cy - sy) * (1 + f_)
            disc = np.zeros((sh, sw), np.float32)
            cv2.circle(disc, (int(gx), int(gy)), max(2, int(rr * sw)), 1.0, -1, cv2.LINE_AA)
            disc = cv2.GaussianBlur(disc, (0, 0), max(1.0, rr * sw * 0.25))
            img += disc[..., None] * np.array(col, np.float32) * 0.22 * g
        return cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_LINEAR)
    raise ValueError(kind)


# ------------------------------------------------------------------------------------------------ graphics
_HEADLINES = [
    "Storm system moves across the region", "Markets react to new economic report", "Officials announce new city plan",
    "Live coverage continues this hour", "Record crowds expected this weekend", "New study reveals surprising results",
    "Traffic delays reported downtown", "Tech sector leads afternoon gains", "Heat wave expected to continue",
    "Community celebrates new park opening", "Election results coming in tonight", "Rescue crews on the scene",
    "Breakthrough announced in clean energy", "Schools prepare for the new year", "Severe weather warning issued",
    "Local team wins championship", "Housing market shows signs of change", "Crowds gather for annual festival",
]
_WEATHER = [
    "Severe thunderstorm warning in effect", "Flash flood watch until midnight", "Heavy snow expected overnight",
    "Strong winds forecast through the weekend", "Heat advisory issued for the region", "Dense fog slowing morning traffic",
    "Freezing rain possible after sunset", "Storm tracking toward the coast", "Temperatures drop sharply tonight",
    "Hail possible with afternoon storms",
]
# made-up coin names for the crypto ticker (no real cryptocurrencies)
_COINS = ["NOVA", "QBIT", "LUMA", "ZEPH", "KRYO", "ORBX", "VANT", "HELX", "SOLR", "MIRA", "AXON", "PLXR", "TERA", "VYNE",
          "CRUX", "ONYX", "FLUX", "NEXA", "ARCX", "QORA"]
_BIG = {"AAPL", "MSFT", "GOOG", "AMZN", "TSLA", "META", "NVDA", "NFLX", "INTC", "ORCL", "IBM", "DIS", "BABA", "UBER", "LYFT",
        "SHOP", "PYPL", "ADBE", "CSCO", "AMD", "QCOM", "SBUX", "NKE", "KO", "PEP", "WMT", "COST", "JPM", "BAC", "GS", "XOM"}


def _symbols(r, n):
    out = []
    while len(out) < n:
        L = r.choice((3, 4, 4, 4))
        s = "".join(r.choice("BCDFGHJKLMNPQRSTVWXZ" if i else "QXZJVKWY") for i in range(L))
        if s not in _BIG and s not in out:
            out.append(s)
    return out


def _render_rgba(doc):
    """(rgb, alpha) of a vector doc drawn on transparent: colours over black, coverage from an all-white copy."""
    import numpy as np
    from .export import render
    side = max(doc.width, doc.height)
    bg = doc.background
    doc.background = "#000000"
    rgb = np.asarray(render(doc, side, supersample=2).convert("RGB"))
    saved = [(sh, sh.fill, sh.stroke) for _n, shapes in doc.layers for sh in shapes]
    for sh, f, s_ in saved:
        sh.fill = "#FFFFFF" if f else f
        sh.stroke = "#FFFFFF" if s_ else s_
    a = np.asarray(render(doc, side, supersample=2).convert("L"))
    for sh, f, s_ in saved:
        sh.fill, sh.stroke = f, s_
    doc.background = bg
    safe = np.maximum(a, 1).astype(np.float32)[..., None]
    rgb = np.clip(rgb.astype(np.float32) * 255.0 / safe, 0, 255).astype(np.uint8)
    return rgb, a


def _text_shapes(key, s, x, cy, cap, color):
    """Left-aligned line of text starting at x."""
    from . import fonts
    w = fonts.measure(key, s, cap)
    shapes, w, _c, _s = fonts.text(key, s, x + w / 2, cy, cap, None, color)
    return shapes, w


def _rect(x0, y0, x1, y1, color):
    from .core import Path, Shape
    p = Path()
    p.M(x0, y0).L(x1, y0).L(x1, y1).L(x0, y1).Z()
    return Shape(p, fill=color)


def _tri(cx, cy, s, up, color):
    from .core import Path, Shape
    p = Path()
    if up:
        p.M(cx - s, cy + s * 0.6).L(cx + s, cy + s * 0.6).L(cx, cy - s * 0.8).Z()
    else:
        p.M(cx - s, cy - s * 0.6).L(cx + s, cy - s * 0.6).L(cx, cy + s * 0.8).Z()
    return Shape(p, fill=color)


def _strip(items_fn, height, min_w):
    """A seamless scrolling strip: items laid end to end until it is at least min_w long. Returns (rgb, alpha)."""
    from .core import Doc
    parts, x = [], 0.0                    # parts: (shapes, end x) per item
    while x < min_w:
        sh, x = items_fn(x)
        parts.append((sh, x))
    # stop at whichever item count lands nearest the length asked for (items are long: overshooting by a whole
    # headline would make the loop scroll much faster than meant), but never shorter than half of it
    if len(parts) > 1:
        prev = parts[-2][1]
        if prev >= min_w * 0.5 and min_w - prev < x - min_w:
            parts = parts[:-1]
            x = prev
    shapes = [s_ for sh, _x in parts for s_ in sh]
    d = Doc(int(math.ceil(x)), int(height), "#000000")
    d.layers = [("Strip", shapes)]
    return _render_rgba(d)


def _scroll(strip, w, t):
    """The window of a looping strip at loop time t (it travels exactly its own length per loop)."""
    import numpy as np
    rgb, a = strip
    L = rgb.shape[1]
    pos = (t * L) % L                       # sub-pixel: blend the two nearest columns, so slow scrolling stays smooth
    off = int(pos)
    f = pos - off
    idx = (np.arange(w) + off) % L
    idx2 = (idx + 1) % L
    if f < 1e-3:
        return rgb[:, idx], a[:, idx]
    r_ = (rgb[:, idx].astype(np.float32) * (1 - f) + rgb[:, idx2].astype(np.float32) * f + 0.5).astype(np.uint8)
    a_ = (a[:, idx].astype(np.float32) * (1 - f) + a[:, idx2].astype(np.float32) * f + 0.5).astype(np.uint8)
    return r_, a_


def _news_parts(seed, w, h, secs=10.0, variant=None):
    from .overlays3 import _SCALE
    key = ("news", seed, w, h, secs, variant, _SCALE.get())
    if key in _CACHE:
        return _CACHE[key]
    from .core import Doc
    r = random.Random(f"news|{seed}")
    from .overlays3 import _unit
    u = _unit(w, h)                                              # bigger on tall frames (phones) and in Large
    red, dark, white, ink = r.choice([("#D0161E", "#0E1B33", "#FFFFFF", "#101828"), ("#C8102E", "#111111", "#F4F4F4", "#111111"),
                                     ("#E63312", "#0B2545", "#FFFFFF", "#0B2545")])
    if variant == "special_report":
        red, dark = r.choice([("#1652C8", "#0A1430"), ("#0B5FD7", "#101820")])
    elif variant == "weather_alert":
        red, dark = r.choice([("#F08A00", "#2A1A06"), ("#E8A400", "#1E1A10")])
    x0 = int(w * (0.04 if h > w else 0.06))
    y_bar = int(h * 0.7) if h > w else h - int(215 * u)          # on phones: above the captions / ticker area
    bh, ch = int(92 * u), int(52 * u)
    shapes = []
    label = {"special_report": "SPECIAL REPORT", "weather_alert": "WEATHER ALERT"}.get(variant, "BREAKING NEWS")
    lab_sh, lab_w = _text_shapes("bebas", label, x0 + 28 * u, y_bar + bh / 2, 46 * u, "#FFFFFF")
    red_w = lab_w + 56 * u
    head = r.choice(_WEATHER if variant == "weather_alert" else _HEADLINES).upper()
    room = w - x0 * 2 - red_w - 48 * u
    from . import fonts
    hc = 40 * u
    hw = fonts.measure("oswald", head, hc)
    if hw > room:
        hc *= room / hw
    shapes.append(_rect(x0 + red_w, y_bar, w - x0, y_bar + bh, white))
    shapes.append(_rect(x0, y_bar, x0 + red_w, y_bar + bh, red))
    shapes += lab_sh
    hs, _ = _text_shapes("oswald", head, x0 + red_w + 26 * u, y_bar + bh / 2, hc, ink)
    shapes += hs
    shapes.append(_rect(x0, y_bar + bh, w - x0, y_bar + bh + 6 * u, red))                # accent rule
    # LIVE tag above the bar (its dot blinks, drawn per frame)
    live_y = y_bar - 46 * u
    shapes.append(_rect(x0, live_y, x0 + 118 * u, y_bar - 8 * u, dark))
    ls, _ = _text_shapes("bebas", "LIVE", x0 + 44 * u, live_y + 19 * u, 26 * u, "#FFFFFF")
    shapes += ls
    d = Doc(w, h, "#000000")
    d.layers = [("Panel", shapes)]
    panel = _render_rgba(d)
    # the crawl: a dark band under the bar with headlines scrolling by
    cy0, cy1 = int(y_bar + bh + 6 * u), int(y_bar + bh + 6 * u + ch)
    heads = (_WEATHER if variant == "weather_alert" else _HEADLINES)[:]
    r.shuffle(heads)
    state = {"i": 0}

    def item(x):
        s = heads[state["i"] % len(heads)].upper()
        state["i"] += 1
        sh, tw = _text_shapes("oswald", s, x + 30 * u, ch / 2, 25 * u, "#FFFFFF")
        dot = _rect(x + 30 * u + tw + 26 * u, ch / 2 - 5 * u, x + 30 * u + tw + 36 * u, ch / 2 + 5 * u, red)
        return sh + [dot], x + 30 * u + tw + 62 * u
    crawl = _strip(item, ch, max(w * 0.7, NEWS_SPEED * w * secs))   # it travels its own length once per loop
    out = dict(panel=panel, crawl=crawl, band=(x0, cy0, w - x0, cy1), dark=dark, red=red, u=u,
               dot=(int(x0 + 22 * u), int(live_y + 19 * u), max(2, int(7 * u))), news_box=int(150 * u))
    nb = Doc(out["news_box"], cy1 - cy0, "#000000")
    ns, nw = _text_shapes("bebas", "NEWS", 0, (cy1 - cy0) / 2, 28 * u, "#FFFFFF")
    for s_ in ns:
        s_.path = s_.path.map(lambda X, Y, dx=(out["news_box"] - nw) / 2: (X + dx, Y))
    nb.layers = [("Box", [_rect(0, 0, out["news_box"], cy1 - cy0, red)] + ns)]
    out["box"] = _render_rgba(nb)
    _CACHE.clear()
    _CACHE[key] = out
    return out


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _ticker_parts(seed, w, h, secs=10.0, crypto=False):
    from .overlays3 import _SCALE
    key = ("ticker", seed, w, h, secs, crypto, _SCALE.get())
    if key in _CACHE:
        return _CACHE[key]
    from .core import Doc
    r = random.Random(f"ticker|{seed}")
    from .overlays3 import _unit
    u = _unit(w, h)
    bar_h = int(64 * u)
    y1 = h - int(40 * u) if h <= w else h - int(160 * u)
    y0 = y1 - bar_h
    syms = r.sample(_COINS, len(_COINS)) if crypto else _symbols(r, 24)
    green, red = "#2BD67B", "#FF4D5E"

    def item(x, state={"i": 0}):
        s = syms[state["i"] % len(syms)]
        state["i"] += 1
        price = r.uniform(0.05, 4800) if crypto else r.uniform(8, 640)
        ch = r.uniform(-4.5, 5.5)
        up = ch >= 0
        col = green if up else red
        sh, sw_ = _text_shapes("montserrat_bold", s, x + 34 * u, bar_h / 2, 22 * u, "#FFFFFF")
        x2 = x + 34 * u + sw_ + 16 * u
        ptxt = (f"${price:,.4f}" if price < 1 else f"${price:,.2f}") if crypto else f"{price:,.2f}"
        ps, pw = _text_shapes("montserrat", ptxt, x2, bar_h / 2, 21 * u, "#C9D2E3")
        x3 = x2 + pw + 22 * u
        tri = _tri(x3, bar_h / 2, 8 * u, up, col)
        cs, cw = _text_shapes("montserrat_bold", f"{'+' if up else ''}{ch:.2f}%", x3 + 16 * u, bar_h / 2, 21 * u, col)
        return sh + ps + [tri] + cs, x3 + 16 * u + cw + 30 * u
    strip = _strip(item, bar_h, max(w * 0.75, TICKER_SPEED * w * secs))
    lab = Doc(int(210 * u), bar_h, "#000000")
    acc = r.choice(["#F7931A", "#8C5CFF", "#00C2A8"]) if crypto else r.choice(["#F5B700", "#1E88FF", "#00C2A8"])
    ls, lw = _text_shapes("bebas", "CRYPTO" if crypto else "MARKETS", 0, bar_h / 2, 30 * u, "#0A0F1C")
    for s_ in ls:
        s_.path = s_.path.map(lambda X, Y, dx=(210 * u - lw) / 2: (X + dx, Y))
    lab.layers = [("Label", [_rect(0, 0, 210 * u, bar_h, acc)] + ls)]
    out = dict(strip=strip, label=_render_rgba(lab), y=(y0, y1), u=u, bg=_hex("#0A0F1C"), line=_hex(acc))
    _CACHE.clear()
    _CACHE[key] = out
    return out


def split(kind):
    """'weather_xl' -> ('weather', 1.7): the Large version of a graphic."""
    return (kind[:-3], 1.7) if kind.endswith("_xl") else (kind, 1.0)


def layer(kind, t, seed, secs, w, h, crypto=False, variant=None):
    """A graphic extra on its own: (rgb, alpha) uint8."""
    base, sc = split(kind)
    if sc != 1.0:
        from .overlays3 import _SCALE
        tok = _SCALE.set(sc)
        try:
            return layer(base, t, seed, secs, w, h, crypto, variant)
        finally:
            _SCALE.reset(tok)
    import cv2
    import numpy as np
    if kind not in ("news", "ticker"):
        from . import overlays3
        return overlays3.layer(kind, t, seed, secs, w, h)
    rgb = np.zeros((h, w, 3), np.uint8)
    a = np.zeros((h, w), np.uint8)

    def paste(src, x, y):
        sr, sa = src
        hh, ww = sa.shape[:2]
        x1, y1 = min(w, x + ww), min(h, y + hh)
        if x1 <= x or y1 <= y:
            return
        m = sa[:y1 - y, :x1 - x].astype(np.float32)[..., None] / 255.0
        rgb[y:y1, x:x1] = (sr[:y1 - y, :x1 - x] * m + rgb[y:y1, x:x1] * (1 - m)).astype(np.uint8)
        a[y:y1, x:x1] = np.maximum(a[y:y1, x:x1], sa[:y1 - y, :x1 - x])

    if kind == "news":
        p = _news_parts(seed, w, h, secs, variant)
        x0, cy0, x1, cy1 = p["band"]
        band_rgb = np.empty((cy1 - cy0, x1 - x0, 3), np.uint8)
        band_rgb[:] = _hex(p["dark"])
        paste((band_rgb, np.full((cy1 - cy0, x1 - x0), 235, np.uint8)), x0, cy0)
        cr, ca = _scroll(p["crawl"], x1 - x0 - p["news_box"], t)
        paste((cr, ca), x0 + p["news_box"], cy0 + (cy1 - cy0 - ca.shape[0]) // 2)
        paste(p["box"], x0, cy0)
        paste(p["panel"], 0, 0)
        # shine sweeping across the bar now and then, and the LIVE dot blinking
        dx, dy, dr = p["dot"]
        on = (t * _loops(secs, 1.0)) % 1.0 < 0.6
        if on:
            cv2.circle(rgb, (dx, dy), dr, _hex(p["red"]), -1, cv2.LINE_AA)
            cv2.circle(a, (dx, dy), dr, 255, -1, cv2.LINE_AA)
        return rgb, a
    if kind == "ticker":
        p = _ticker_parts(seed, w, h, secs, crypto)
        y0, y1 = p["y"]
        bar = np.empty((y1 - y0, w, 3), np.uint8)
        bar[:] = p["bg"]
        paste((bar, np.full((y1 - y0, w), 238, np.uint8)), 0, y0)
        line = np.empty((max(2, int(3 * p["u"])), w, 3), np.uint8)
        line[:] = p["line"]
        paste((line, np.full(line.shape[:2], 255, np.uint8)), 0, y0 - line.shape[0])
        sr, sa = _scroll(p["strip"], w, t)
        paste((sr, sa), 0, y0)
        paste(p["label"], 0, y0)
        return rgb, a
    raise ValueError(kind)


def apply(frame, kind, t, seed, secs):
    """Draw the extra onto an RGB uint8 frame."""
    import cv2
    import numpy as np
    h, w = frame.shape[:2]
    if split(kind)[0] in GLOWS:
        return cv2.add(frame, light(split(kind)[0], t, seed, secs, w, h))
    rgb, a = layer(kind, t, seed, secs, w, h)
    m = a.astype(np.float32)[..., None] / 255.0
    return (frame.astype(np.float32) * (1 - m) + rgb.astype(np.float32) * m).astype(np.uint8)
