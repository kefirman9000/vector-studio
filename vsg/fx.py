"""Video movement added on top of a finished design, by layer, without touching the design code.

Each style that moves this way has a short recipe in FX: which of its layers get which effect. The effects work on the
shapes of a design for one video frame (anim.t() gives the loop time):

  pulses   bright dots of data travel along the lines (circuit traces, network links, fibre strands)
  ripple   a travelling wave bends the shapes (flowing lines, wave grids, particle meshes)
  rotate   the shapes turn round a centre (dials, tunnels of dots, swirls, exchange arrows)
  twinkle  some shapes light up now and then (lights, nodes, ticker tiles, pixels)
  sweep    a band of light moves across (DNA helix, hidden-shape code)
  shine    a glint slides over metal (coins, chains)
  radial   light ripples outward from a centre (signal waves, shield rings)
  reveal   the shapes appear left to right (charts), top to bottom (code being typed) or grow up from their base (bars,
           candles), hold, then fade, so the loop starts again
  fall     the shapes fall and come back round from the top (money rain)

Everything repeats a whole number of times per loop, or finishes and fades inside it, so videos loop seamlessly."""
import math

from . import anim as _A
from .core import Path, Shape, circle, mix


def _hash(*a):
    x = 0x811C9DC5
    for v in a:
        x = (x ^ (int(v) & 0xFFFFFFFF)) * 0x01000193 & 0xFFFFFFFF
        x ^= x >> 15
        x = x * 0x2C1B3C6D & 0xFFFFFFFF
        x ^= x >> 12
    return x


def _layers(doc, names):
    want = set(names)
    return [shapes for n, shapes in doc.layers if n in want]


def _bbox(sh):
    try:
        return sh.path.bbox()
    except Exception:
        return None


def _polyline(path, steps=6):
    pts, cur = [], None
    for c in path.cmds:
        op = c[0]
        if op == "M" or op == "L":
            cur = (c[1], c[2])
            pts.append(cur)
        elif op == "C" and cur is not None:
            x0, y0 = cur
            for k in range(1, steps + 1):
                t = k / steps
                u = 1 - t
                pts.append((u ** 3 * x0 + 3 * u * u * t * c[1] + 3 * u * t * t * c[3] + t ** 3 * c[5],
                            u ** 3 * y0 + 3 * u * u * t * c[2] + 3 * u * t * t * c[4] + t ** 3 * c[6]))
            cur = (c[5], c[6])
    return pts


def _point_at(pts, f):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    if L[-1] <= 0:
        return pts[0]
    d = f * L[-1]
    for k in range(len(pts) - 1):
        if L[k] <= d <= L[k + 1]:
            g = (d - L[k]) / ((L[k + 1] - L[k]) or 1)
            return pts[k][0] + (pts[k + 1][0] - pts[k][0]) * g, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * g
    return pts[-1]


def _recolor(sh, fn):
    if sh.fill:
        sh.fill = fn(sh.fill)
    if sh.stroke:
        sh.stroke = fn(sh.stroke)


def pulses(doc, layers, share=0.4, period=3.0, size=1.0):
    t = _A.t()
    s = min(doc.width, doc.height)
    bg = doc.background or "#000000"
    out = []
    for shapes in _layers(doc, layers):
        for i, sh in enumerate(shapes):
            if not sh.stroke or sh.width <= 0:
                continue
            h = _hash(i, len(shapes), int(sh.width * 1000))
            if (h % 1000) / 1000 >= share:
                continue
            pts = _polyline(sh.path)
            if len(pts) < 2:
                continue
            f = (_A.per_loop(period * (0.75 + 0.5 * ((h >> 10) % 100) / 100)) * t + (h >> 3) % 997 / 997) % 1.0
            if (h >> 7) % 2:
                f = 1 - f
            x, y = _point_at(pts, f)
            fade = math.sin(math.pi * f) ** 0.6
            r = min(max(sh.width * 1.6, s * 0.0018), s * 0.0045) * size     # glow strokes are wide: keep dots small
            hot = mix(sh.stroke, "#FFFFFF", 0.6)
            # just a hot core: the video's bloom gives it its glow (drawn halos showed as grey discs)
            if fade > 0.08:
                out.append(Shape(circle(x, y, r * 1.2), fill=mix(sh.stroke, mix(hot, "#FFFFFF", 0.4), fade)))
    for sh in out:
        doc.add("FX pulses", sh)


def ripple(doc, layers, amp=0.012, wavelength=0.45, period=4.0):
    t = _A.t()
    A = doc.height * amp
    lam = doc.width * wavelength
    k = _A.per_loop(period)
    for shapes in _layers(doc, layers):
        for sh in shapes:
            sh.path = sh.path.map(lambda x, y: (x, y + A * math.sin(math.tau * (k * t - x / lam))))


def rotate(doc, layers, center=None, period=20.0, direction=1, center_layer=None):
    t = _A.t()
    if center is None:
        bbs = [b for shapes in _layers(doc, [center_layer] if center_layer else layers) for b in (_bbox(sh) for sh in shapes) if b]
        if not bbs:
            return
        cx = (min(b[0] for b in bbs) + max(b[2] for b in bbs)) / 2
        cy = (min(b[1] for b in bbs) + max(b[3] for b in bbs)) / 2
    else:
        cx, cy = center[0] * doc.width, center[1] * doc.height
    a = math.tau * _A.per_loop(period) * t * direction
    ca, sa = math.cos(a), math.sin(a)
    for shapes in _layers(doc, layers):
        for sh in shapes:
            sh.path = sh.path.map(lambda x, y: (cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca))


def twinkle(doc, layers, share=0.3, period=2.5, amount=0.6, sharp=4):
    t = _A.t()
    for shapes in _layers(doc, layers):
        for i, sh in enumerate(shapes):
            h = _hash(i, 77)
            if (h % 1000) / 1000 >= share:
                continue
            g = max(0.0, _A.wave(_A.per_loop(period * (0.7 + 0.6 * ((h >> 9) % 100) / 100)), (h >> 3) % 997 / 997)) ** sharp
            if g > 0.01:
                _recolor(sh, lambda c: mix(c, "#FFFFFF", amount * g))


def sweep(doc, layers, period=4.0, width=0.12, amount=0.6):
    t = _A.t()
    pos = _A.frac(_A.per_loop(period)) * (1 + 2 * width) - width
    for shapes in _layers(doc, layers):
        for sh in shapes:
            b = _bbox(sh)
            if not b:
                continue
            d = ((b[0] + b[2]) / 2) / doc.width - pos
            g = math.exp(-(d / width) ** 2)
            if g > 0.02:
                _recolor(sh, lambda c: mix(c, "#FFFFFF", amount * g))


def shine(doc, layers, period=4.5, amount=0.55):
    t = _A.t()
    pos = _A.frac(_A.per_loop(period)) * 1.6 - 0.3
    for shapes in _layers(doc, layers):
        for sh in shapes:
            b = _bbox(sh)
            if not b:
                continue
            d = ((b[0] + b[2]) / 2 / doc.width + (b[1] + b[3]) / 2 / doc.height) / 2 - pos
            g = math.exp(-(d / 0.05) ** 2)
            if g > 0.02 and sh.fill:
                sh.fill = mix(sh.fill, "#FFFFFF", amount * g)


def radial(doc, layers, center=None, period=2.5, amount=0.7):
    t = _A.t()
    bg = doc.background or "#000000"
    bbs = [(sh, _bbox(sh)) for shapes in _layers(doc, layers) for sh in shapes]
    bbs = [(sh, b) for sh, b in bbs if b]
    if not bbs:
        return
    if center is None:
        cx = sum((b[0] + b[2]) / 2 for _, b in bbs) / len(bbs)
        cy = max(b[3] for _, b in bbs) if False else sum((b[1] + b[3]) / 2 for _, b in bbs) / len(bbs)
    else:
        cx, cy = center[0] * doc.width, center[1] * doc.height
    R = max(math.hypot((b[0] + b[2]) / 2 - cx, (b[1] + b[3]) / 2 - cy) for _, b in bbs) or 1
    k = _A.per_loop(period)
    for sh, b in bbs:
        r = math.hypot((b[0] + b[2]) / 2 - cx, (b[1] + b[3]) / 2 - cy) / R
        g = max(0.0, _A.wave(k, -r * 0.8)) ** 2
        _recolor(sh, lambda c: mix(mix(bg, c, 0.35 + 0.65 * g), "#FFFFFF", amount * 0.35 * g))


def reveal(doc, layers, mode="x", start=0.04, end=0.7, hold=0.88, grow=False, after=None):
    """Shapes appear one after another between start and end (by x, by reading order or by list order), stay until
    hold, then everything fades out before the loop ends."""
    t = _A.t()
    bg = doc.background or "#000000"
    vis_all = 1.0 if t < hold else max(0.0, 1 - (t - hold) / (0.985 - hold))
    groups = [(n, shapes) for n, shapes in doc.layers if n in set(layers)]
    items = []
    for n, shapes in groups:
        for i, sh in enumerate(shapes):
            b = _bbox(sh)
            if b:
                items.append((sh, b, len(items)))
    if not items:
        return
    if mode == "x":
        keys = [b[0] for _, b, _ in items]
    elif mode == "y":                                   # reading order: line by line, then left to right
        lh = max(1e-6, sorted(b[3] - b[1] for _, b, _ in items)[len(items) // 2])
        keys = [round(b[1] / lh) * 1e6 + b[0] for _, b, _ in items]
    else:
        keys = [k for _, _, k in items]
    lo, hi = min(keys), max(keys)
    span = (hi - lo) or 1
    keep = []
    for (sh, b, _), kk in zip(items, keys):
        at = start + (end - start) * (kk - lo) / span
        a = min(1.0, max(0.0, (t - at) / 0.05))
        if a <= 0 or vis_all <= 0:
            keep.append((sh, False))
            continue
        if grow and a < 1:                              # grow up from the base
            base = b[3]
            sh.path = sh.path.map(lambda x, y: (x, base - (base - y) * a))
        v = a * vis_all if not grow else vis_all
        if v < 1:
            _recolor(sh, lambda c: mix(bg, c, v))
        keep.append((sh, True))
    shown = {id(sh) for sh, ok in keep if ok}
    for i, (n, shapes) in enumerate(doc.layers):
        if n in set(layers):
            doc.layers[i] = (n, [sh for sh in shapes if id(sh) in shown])
    if after:                                           # layers that appear once the reveal is done (a trend line, an arrow)
        a = min(1.0, max(0.0, (t - end) / 0.08)) * vis_all
        for j, (n, shapes) in enumerate(doc.layers):
            if n in set(after):
                if a <= 0:
                    doc.layers[j] = (n, [])
                elif a < 1:
                    for sh in shapes:
                        _recolor(sh, lambda c: mix(bg, c, a))


def fall(doc, layers, period=7.0):
    t = _A.t()
    H = doc.height
    m = H * 0.15
    for shapes in _layers(doc, layers):
        for i, sh in enumerate(shapes):
            b = _bbox(sh)
            if not b:
                continue
            h = _hash(i, 31)
            k = _A.per_loop(period * (0.75 + 0.5 * (h % 100) / 100))
            y0 = (b[1] + b[3]) / 2
            y1 = ((y0 + m) / (H + 2 * m) + k * t) % 1.0 * (H + 2 * m) - m
            sway = H * 0.012 * math.sin(math.tau * (k * t + (h >> 8) % 97 / 97))
            dy = y1 - y0
            sh.path = sh.path.map(lambda x, y: (x + sway, y + dy))


# --------------------------------------------------------------------------------------------- recipes by style
FX = {
    "circuit": [(pulses, ["Circuit"], dict(share=0.35))],
    "glow_circuits": [(pulses, ["Traces"], dict(share=0.7)), (twinkle, ["Sparkles"], dict(share=0.6))],
    "network": [(pulses, ["Links"], dict(share=0.14, size=1.2)), (twinkle, ["Nodes"], dict(share=0.35))],
    "securenet": [(pulses, ["Links"], dict(share=0.35, size=1.2)), (twinkle, ["Nodes"], dict(share=0.3)), (radial, ["Icons"], {})],
    "fiber": [(pulses, ["Strands"], dict(share=0.45, period=2.5)), (twinkle, ["Tips"], dict(share=0.5, period=1.8))],
    "flow_streams": [(ripple, ["Streams", "Dots"], dict(amp=0.015)), (twinkle, ["Sparkles"], dict(share=0.6))],
    "datawave": [(ripple, ["Lines"], dict(amp=0.02, wavelength=0.6))],
    "line_waves": [(ripple, ["Lines"], dict(amp=0.02, wavelength=0.6))],
    "wavegrid": [(ripple, ["Grid"], dict(amp=0.018, wavelength=0.35))],
    "particle_mesh": [(ripple, ["Particles"], dict(amp=0.02, wavelength=0.4))],
    "dot_torus": [(rotate, ["Torus"], dict(period=24.0))],
    "swirl_arcs": [(rotate, ["Arcs", "Tips"], dict(period=22.0, center_layer="Glow")), (twinkle, ["Tips"], dict(share=0.3))],
    "dot_helix": [(sweep, ["Helix"], dict(period=4.0)), (twinkle, ["Sparkles"], dict(share=0.6))],
    "hud_rings": [(rotate, ["Dial"], dict(period=20.0)), (sweep, ["Streaks"], dict(period=3.0)), (twinkle, ["Sparkles"], dict(share=0.6))],
    "server_aisle": [(twinkle, ["Lights"], dict(share=0.65, period=1.2, amount=0.7, sharp=2))],
    "signal": [(radial, ["Waves"], dict(period=2.0)), (twinkle, ["Particles"], dict(share=0.6))],
    "globe": [(pulses, ["Arcs"], dict(share=1.0, size=1.3)), (twinkle, ["Nodes", "Particles"], dict(share=0.5))],
    "glow_globe": [(pulses, ["Lines"], dict(share=0.8)), (twinkle, ["Sparkles"], dict(share=0.6))],
    "pixels": [(twinkle, ["Pixels"], dict(share=0.3, period=2.0, amount=0.5, sharp=6))],
    "code": [(reveal, ["Back Code", "Code"], dict(mode="y", start=0.02, end=0.72))],
    "laptop_code": [(reveal, ["Code"], dict(mode="y", start=0.02, end=0.72)), (twinkle, ["Keys"], dict(share=0.15, period=1.0, sharp=8))],
    "cloud": [(pulses, ["Lines"], dict(share=1.0, period=1.8, size=1.4)), (twinkle, ["Particles"], dict(share=0.6))],
    "candles_3d": [(reveal, ["Candles"], dict(mode="x", grow=True, after=["Trend"]))],
    "chart_3d": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Trend"]))],
    "trading_app": [(reveal, ["Chart", "Volume"], dict(mode="x")), (twinkle, ["Book"], dict(share=0.35, period=1.2, amount=0.4))],
    "candles": [(reveal, ["Wicks", "Candles", "Price"], dict(mode="x", after=["Trend", "RSI"]))],
    "ticker_board": [(twinkle, ["Tiles"], dict(share=0.3, period=1.6, amount=0.45, sharp=6))],
    "heatmap": [(twinkle, ["Design"], dict(share=0.25, period=1.8, amount=0.35, sharp=6))],
    "blockchain": [(pulses, ["Links"], dict(share=1.0, size=1.5, period=2.2)), (twinkle, ["Blocks"], dict(share=0.4, amount=0.45))],
    "blockchain_iso": [(twinkle, ["Blocks"], dict(share=0.35, amount=0.35, period=2.0))],
    "digital_chain": [(shine, ["Chain"], {}), (twinkle, ["Mesh nodes"], dict(share=0.5))],
    "crypto_coin": [(shine, ["Coin"], dict(amount=0.32))],
    "crypto_3d": [(shine, ["Coins"], dict(amount=0.35)), (pulses, ["Circuit"], dict(share=0.4))],
    "money_rain": [(fall, ["Money", "Coins"], {})],
    "growth_arrow": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Arrow"]))],
    "market_crash": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Arrow"]))],
    "growth": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Arrow"]))],
    "coins": [(reveal, ["Coins"], dict(mode="x", grow=True, after=["Arrow"]))],
    "exchange": [(rotate, ["Arrows"], dict(period=6.0))],
    "pos_terminal": [(radial, ["Waves"], dict(period=1.6))],
    "shield": [(pulses, ["Circuit"], dict(share=0.3)), (radial, ["Rings"], dict(period=2.5))],
    "alert_windows": [(reveal, ["Windows"], dict(mode="x", start=0.05, end=0.45)), (twinkle, ["Code"], dict(share=0.08, period=1.0, sharp=6))],
    "binary_shape": [(sweep, ["Code"], dict(period=3.5, width=0.08, amount=0.5)), (twinkle, ["Shape"], dict(share=0.3, period=1.5))],
}


# style names used by more than one category: the recipe is for this one only
ONLY = {"circuit": "Tech & digital", "globe": "Tech & digital", "growth": "Finance & business", "pixels": "Tech & digital"}
_MODULE = {"Tech & digital": "vsg.tech", "Finance & business": "vsg.finance"}


def apply(style, doc, module=None):
    """Add this style's video movement to a finished design (only while a video frame is drawn)."""
    if _A.t() is None or style not in FX:
        return doc
    if style in ONLY and module and _MODULE.get(ONLY[style]) and not module.startswith(_MODULE[ONLY[style]]):
        return doc
    for fn, layers, kw in FX[style]:
        fn(doc, layers, **kw)
    return doc
