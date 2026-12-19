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
    """The shapes of these layers, leaving out any that fill the whole frame (a background inside a 'Design' layer
    must not turn, bob or flash with the rest)."""
    want = set(names)
    full = doc.width * doc.height * 0.92
    out = []
    for n, shapes in doc.layers:
        if n in want or "*" in want:                              # "*": every layer (seamless patterns)
            keep = []
            for sh in shapes:
                b = _bbox(sh)
                if b and (b[2] - b[0]) * (b[3] - b[1]) >= full:
                    continue
                keep.append(sh)
            out.append(keep)
    return out


def _groups(doc, layers, join=0.004):
    """Shapes that touch or overlap form one object (an icon, a heart with its shine, a note head and stem), so they
    move together. Returns [(shapes, bbox)], leaving out objects bigger than half the frame (those stay still)."""
    items = [(sh, _bbox(sh)) for shapes in _layers(doc, layers) for sh in shapes]
    big = doc.width * doc.height * 0.2       # backdrops (a panel, a glow, a gradient band) stay still and join nothing,
    items = [(sh, b) for sh, b in items if b and (b[2] - b[0]) * (b[3] - b[1]) < big   # or everything would be one object
             and b[2] - b[0] < doc.width * 0.85 and b[3] - b[1] < doc.height * 0.85]    # (gradient bands too)
    n = len(items)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    pad = min(doc.width, doc.height) * join
    cell = max(doc.width, doc.height) / 24
    grid = {}
    for i, (_, b) in enumerate(items):
        for gx in range(int((b[0] - pad) // cell), int((b[2] + pad) // cell) + 1):
            for gy in range(int((b[1] - pad) // cell), int((b[3] + pad) // cell) + 1):
                grid.setdefault((gx, gy), []).append(i)
    for idx in grid.values():
        if len(idx) > 400:                      # a crowded cell (a background texture): don't join it all up
            continue
        for a_ in range(len(idx)):
            i = idx[a_]
            bi = items[i][1]
            for j in idx[a_ + 1:]:
                bj = items[j][1]
                if bi[0] - pad <= bj[2] and bj[0] - pad <= bi[2] and bi[1] - pad <= bj[3] and bj[1] - pad <= bi[3]:
                    ri, rj = find(i), find(j)
                    if ri != rj:
                        parent[ri] = rj
    out = {}
    for i, (sh, b) in enumerate(items):
        out.setdefault(find(i), []).append((sh, b))
    res = []
    half = doc.width * doc.height * 0.5
    for members in out.values():
        x0 = min(b[0] for _, b in members); y0 = min(b[1] for _, b in members)
        x1 = max(b[2] for _, b in members); y1 = max(b[3] for _, b in members)
        if (x1 - x0) * (y1 - y0) < half:
            res.append(([sh for sh, _ in members], (x0, y0, x1, y1)))
    return res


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
            y1 = ((y0 + m) / (H + 2 * m) + k * t + (h >> 12) % 997 / 997) % 1.0 * (H + 2 * m) - m   # spread evenly
            sway = H * 0.012 * math.sin(math.tau * (k * t + (h >> 8) % 97 / 97))
            dy = y1 - y0
            sh.path = sh.path.map(lambda x, y: (x + sway, y + dy))


def _centre(doc, layers):
    bbs = [b for shapes in _layers(doc, layers) for b in (_bbox(sh) for sh in shapes) if b]
    if not bbs:
        return doc.width / 2, doc.height / 2, max(doc.width, doc.height) / 2
    x0, y0 = min(b[0] for b in bbs), min(b[1] for b in bbs)
    x1, y1 = max(b[2] for b in bbs), max(b[3] for b in bbs)
    return (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2 or 1


def wave(doc, layers, mode="x", bands=1, period=3.5, amount=0.6, dim=0.35, sharp=3, center=None, reverse=False):
    """Bands of light travel through the shapes: across (x), up or down (y), out from the centre (radial) or round it
    (angular: lights chasing round a ring). Shapes between the bands dim a little, so the light reads clearly."""
    t = _A.t()
    bg = doc.background or "#000000"
    cx, cy, R = _centre(doc, layers) if center is None else (center[0] * doc.width, center[1] * doc.height,
                                                             max(doc.width, doc.height) / 2)
    k = _A.per_loop(period)
    for shapes in _layers(doc, layers):
        for sh in shapes:
            b = _bbox(sh)
            if not b:
                continue
            x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            if mode == "x":
                q = x / doc.width
            elif mode == "y":
                q = 1 - y / doc.height                 # upwards
            elif mode == "radial":
                q = math.hypot(x - cx, y - cy) / R
            else:
                q = (math.atan2(y - cy, x - cx) / math.tau) % 1.0
            if reverse:
                q = -q
            g = (0.5 + 0.5 * math.sin(math.tau * (k * t - bands * q))) ** sharp
            _recolor(sh, lambda c: mix(mix(bg, c, 1 - dim * (1 - g)), "#FFFFFF", amount * g))


def flag_flutter(doc, layers, amp=0.018, waves=1.4, period=2.2):
    """A flag flutters in the wind: folds travel from the hoist (left edge, held still) to the fly. Long straight
    edges are cut into short ones first so they can bend."""
    t = _A.t()
    from .flags import _subdiv
    bbs = [b for shapes in _layers(doc, layers) for b in (_bbox(sh) for sh in shapes) if b]
    if not bbs:
        return
    x0, x1 = min(b[0] for b in bbs), max(b[2] for b in bbs)
    w = max(1.0, x1 - x0)
    A = doc.height * amp
    k = _A.per_loop(period)
    step = w / 50

    def fn(x, y):
        u = (x - x0) / w
        return x, y + A * u * math.sin(math.tau * (waves * u - k * t))

    for shapes in _layers(doc, layers):
        for sh in shapes:
            sh.path = _subdiv(sh.path, step).map(fn)


def hover(doc, layers, amp=0.012, period=3.0):
    """One big object (a badge, a map) floats gently up and down as a whole."""
    t = _A.t()
    dy = doc.height * amp * math.sin(math.tau * _A.per_loop(period) * t)
    for shapes in _layers(doc, layers):
        for sh in shapes:
            sh.path = sh.path.map(lambda x, y: (x, y + dy))


def blink(doc, layers, times=2, period=5.0):
    """Eyes blink: the shapes squash flat for a moment, a couple of times per loop."""
    t = _A.t()
    k = _A.per_loop(period)
    u = (k * t) % 1.0
    for j in range(times):
        at = 0.3 + 0.12 * j
        d = abs(u - at)
        if d < 0.025:
            f = 0.08 + 0.92 * (d / 0.025)
            for shapes in _layers(doc, layers):
                for sh in shapes:
                    b = _bbox(sh)
                    if b:
                        my = (b[1] + b[3]) / 2
                        sh.path = sh.path.map(lambda x, y: (x, my + (y - my) * f))


def bob(doc, layers, amp=0.012, period=3.0):
    """Floating things bob gently up and down, each object at its own moment (a whole object moves together)."""
    t = _A.t()
    A = doc.height * amp
    for shs, b in _groups(doc, layers):
        h = _hash(int(b[0]), int(b[1]))
        dy = A * math.sin(math.tau * (_A.per_loop(period * (0.8 + 0.4 * (h % 100) / 100)) * t + (h >> 8) % 97 / 97))
        for sh in shs:
            sh.path = sh.path.map(lambda x, y: (x, y + dy))


def spin(doc, layers, period=8.0, grouped=True, share=1.0):
    """Each object turns round its own centre, one way (half of them clockwise): confetti, stars, daisies, snowflakes."""
    t = _A.t()
    if grouped:
        objs = _groups(doc, layers)
    else:
        objs = [([sh], b) for shapes in _layers(doc, layers) for sh in shapes for b in (_bbox(sh),) if b]
    for shs, b in objs:
        h = _hash(int(b[0] * 7), int(b[1] * 3))
        if (h % 1000) / 1000 >= share:
            continue
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        k = _A.per_loop(period * (0.7 + 0.6 * ((h >> 10) % 100) / 100))
        a = math.tau * (k * t + (h >> 4) % 97 / 97) * (1 if (h >> 2) % 2 else -1)
        ca, sa = math.cos(a), math.sin(a)
        for sh in shs:
            sh.path = sh.path.map(lambda x, y: (cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca))


def flutter(doc, layers, period=1.6):
    """Paper confetti turning over as it falls: each piece spins and flattens edge-on now and then, the back a shade
    darker."""
    t = _A.t()
    bg = doc.background or "#000000"
    for shapes in _layers(doc, layers):
        for i, sh in enumerate(shapes):
            b = _bbox(sh)
            if not b:
                continue
            h = _hash(i, 91)
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            a = math.tau * (_A.per_loop(period * 2.2 * (0.7 + 0.6 * (h % 100) / 100)) * t + (h >> 8) % 97 / 97) * (1 if h % 2 else -1)
            fl = math.cos(math.tau * (_A.per_loop(period * (0.6 + 0.8 * ((h >> 4) % 100) / 100)) * t + (h >> 12) % 89 / 89))
            sq = 0.1 + 0.9 * abs(fl)
            ca, sa = math.cos(a), math.sin(a)

            def m(x, y):
                dx, dy = x - cx, y - cy
                u, v = dx * ca + dy * sa, (-dx * sa + dy * ca) * sq      # into the piece's own frame, flatten, back
                return cx + u * ca - v * sa, cy + u * sa + v * ca
            sh.path = sh.path.map(m)
            if fl < 0:
                _recolor(sh, lambda c: mix(c, "#000000", 0.18))


def beat(doc, layers, amount=0.08, period=1.4, together=False):
    """Hearts beat: each grows a little twice in quick succession (lub-dub), then rests."""
    t = _A.t()
    for shs, b in _groups(doc, layers):
        h = 0 if together else _hash(int(b[0]), int(b[1]))
        u = (_A.per_loop(period) * t + (h % 97) / 97) % 1.0
        g = math.exp(-((u - 0.12) / 0.045) ** 2) + 0.6 * math.exp(-((u - 0.3) / 0.045) ** 2)
        f = 1 + amount * g
        if f < 1.002:
            continue
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        for sh in shs:
            sh.path = sh.path.map(lambda x, y: (cx + (x - cx) * f, cy + (y - cy) * f))


def drift(doc, layers, period=24.0, direction=1, depth=True, start=0.0):
    """Objects drift sideways one way and come back round from the other edge (bokeh, clouds). Bigger ones drift
    faster, so they seem nearer."""
    t = _A.t()
    W = doc.width
    objs = _groups(doc, layers)
    if not objs:
        return
    big = max(b[2] - b[0] for _, b in objs) or 1
    for shs, b in objs:
        w = b[2] - b[0]
        m = w + W * 0.02
        laps = max(1, round(_A.per_loop(period) * (1 + (w / big if depth else 0))))
        x0 = (b[0] + b[2]) / 2
        lo = W * start - m                                    # objects loop between start and the far edge only
        span = W + m - lo
        x1 = ((x0 - lo) / span + direction * laps * t) % 1.0 * span + lo
        dx = x1 - x0
        for sh in shs:
            sh.path = sh.path.map(lambda x, y: (x + dx, y))


def glow(doc, layers, amount=0.35, period=3.0, dim=0.25):
    """The whole layer swells brighter and settles, together (neon shapes breathing)."""
    t = _A.t()
    bg = doc.background or "#000000"
    g = 0.5 + 0.5 * math.sin(math.tau * _A.per_loop(period) * t)
    for shapes in _layers(doc, layers):
        for sh in shapes:
            _recolor(sh, lambda c: mix(mix(bg, c, 1 - dim * (1 - g)), "#FFFFFF", amount * g * g))


def float_up(doc, layers, period=9.0):
    """Things rise slowly and come back round from the bottom (whole objects: a note keeps its stem)."""
    t = _A.t()
    H = doc.height
    for shs, b in _groups(doc, layers, join=0.0):
        h = _hash(int(b[0] * 5), int(b[1] * 3), 53)
        k = _A.per_loop(period * (0.7 + 0.6 * (h % 100) / 100))
        m = (b[3] - b[1]) / 2 + H * 0.01
        span = H + 2 * m
        y0 = (b[1] + b[3]) / 2
        y1 = ((y0 + m) / span - k * t) % 1.0 * span - m
        dy = y1 - y0
        for sh in shs:
            sh.path = sh.path.map(lambda x, y: (x, y + dy))


# --------------------------------------------------------------------------------------------- recipes by style
# A style's recipe is a list of effects, or a dict of named variants (calm first, lively last): a video picks one per
# design (or Calm / Lively from the Videos dialog), so two videos of the same style don't move the same way.
FX = {
    "circuit": {"pulses": [(pulses, ["Circuit"], dict(share=0.35))],
                "shockwave": [(wave, ["Circuit"], dict(mode="radial", bands=1.5, period=3.0))],
                "both": [(pulses, ["Circuit"], dict(share=0.3)), (wave, ["Circuit"], dict(mode="x", bands=1, amount=0.35, dim=0.2))]},
    "glow_circuits": {"pulses": [(pulses, ["Traces"], dict(share=0.7)), (twinkle, ["Sparkles"], dict(share=0.6))],
                      "surge": [(wave, ["Traces", "Pads"], dict(mode="x", bands=1.2, period=2.5, reverse=True)), (float_up, ["Sparkles"], {})]},
    "network": {"pulses": [(pulses, ["Links"], dict(share=0.14, size=1.2)), (twinkle, ["Nodes"], dict(share=0.35))],
                "shockwave": [(wave, ["Links", "Nodes"], dict(mode="radial", bands=1.2, period=3.5, dim=0.45))]},
    "securenet": {"pulses": [(pulses, ["Links"], dict(share=0.35, size=1.2)), (twinkle, ["Nodes"], dict(share=0.3)), (radial, ["Icons"], {})],
                  "shockwave": [(wave, ["Links", "Nodes", "Icons"], dict(mode="radial", bands=1.2, period=3.5, dim=0.45))]},
    "fiber": {"pulses": [(pulses, ["Strands"], dict(share=0.45, period=2.5)), (twinkle, ["Tips"], dict(share=0.5, period=1.8))],
              "surge": [(wave, ["Strands", "Tips"], dict(mode="radial", bands=2, period=2.0, dim=0.4))]},
    "flow_streams": {"ripple": [(ripple, ["Streams", "Dots"], dict(amp=0.015)), (twinkle, ["Sparkles"], dict(share=0.6))],
                     "glow": [(ripple, ["Streams", "Dots"], dict(amp=0.012)), (wave, ["Streams", "Dots"], dict(mode="x", bands=1.5, period=3.0, dim=0.3)),
                              (float_up, ["Sparkles"], {})]},
    "datawave": {"ripple": [(ripple, ["Lines"], dict(amp=0.02, wavelength=0.6))],
                 "glow": [(ripple, ["Lines"], dict(amp=0.016, wavelength=0.6)), (wave, ["Lines"], dict(mode="y", bands=1, amount=0.25, dim=0.15))]},
    "line_waves": {"ripple": [(ripple, ["Lines"], dict(amp=0.02, wavelength=0.6))],
                   "glow": [(ripple, ["Lines"], dict(amp=0.016, wavelength=0.6)), (wave, ["Lines"], dict(mode="y", bands=1, amount=0.25, dim=0.15))]},
    "wavegrid": {"ripple": [(ripple, ["Grid"], dict(amp=0.018, wavelength=0.35))],
                 "glow": [(ripple, ["Grid"], dict(amp=0.014, wavelength=0.35)), (wave, ["Grid"], dict(mode="x", bands=2, period=3.0, dim=0.4))]},
    "particle_mesh": {"ripple": [(ripple, ["Particles"], dict(amp=0.02, wavelength=0.4))],
                      "glow": [(ripple, ["Particles"], dict(amp=0.016, wavelength=0.4)), (wave, ["Particles"], dict(mode="x", bands=1.5, period=3.0, dim=0.45))]},
    "dot_torus": {"turn": [(rotate, ["Torus"], dict(period=24.0))],
                  "chase": [(wave, ["Torus"], dict(mode="angular", bands=3, period=3.0, dim=0.55, sharp=4))],
                  "pulse": [(wave, ["Torus"], dict(mode="radial", bands=2, period=2.0, dim=0.5, sharp=4, reverse=True))]},
    "dot_sphere": {"turn": [(rotate, ["Particles"], dict(period=24.0))],
                   "pulse": [(wave, ["Particles"], dict(mode="radial", bands=2, period=2.0, dim=0.5, sharp=4, reverse=True))]},
    "dot_wave": {"ripple": [(ripple, ["Particles"], dict(amp=0.02, wavelength=0.4))],
                 "glow": [(wave, ["Particles"], dict(mode="x", bands=1.5, period=3.0, dim=0.45))]},
    "dot_vortex": {"turn": [(rotate, ["Particles"], dict(period=30.0))],
                   "chase": [(wave, ["Particles"], dict(mode="angular", bands=3, period=3.0, dim=0.55, sharp=4))]},
    "swirl_arcs": {"turn": [(rotate, ["Arcs", "Tips"], dict(period=22.0, center_layer="Glow")), (twinkle, ["Tips"], dict(share=0.3))],
                   "chase": [(wave, ["Arcs", "Tips"], dict(mode="angular", bands=2, period=3.0, dim=0.45))]},
    "dot_helix": {"sweep": [(sweep, ["Helix"], dict(period=4.0)), (twinkle, ["Sparkles"], dict(share=0.6))],
                  "chase": [(wave, ["Helix"], dict(mode="x", bands=4, period=2.5, dim=0.5, sharp=4)), (float_up, ["Sparkles"], {})]},
    "hud_rings": {"turn": [(rotate, ["Dial"], dict(period=20.0)), (sweep, ["Streaks"], dict(period=3.0)), (twinkle, ["Sparkles"], dict(share=0.6))],
                  "scan": [(rotate, ["Dial"], dict(period=30.0, direction=-1)), (wave, ["Dial", "Lines"], dict(mode="angular", bands=1, period=2.5, dim=0.35))]},
    "server_aisle": {"blink": [(twinkle, ["Lights"], dict(share=0.65, period=1.2, amount=0.7, sharp=2))],
                     "chase": [(wave, ["Lights"], dict(mode="radial", bands=3, period=2.0, dim=0.6, sharp=4, reverse=True))]},
    "signal": [(radial, ["Waves"], dict(period=2.0)), (twinkle, ["Particles"], dict(share=0.6))],
    "globe": {"pulses": [(pulses, ["Arcs"], dict(share=1.0, size=1.3)), (twinkle, ["Nodes", "Particles"], dict(share=0.5))],
              "scan": [(wave, ["Grid", "Arcs", "Nodes"], dict(mode="x", bands=1, period=3.0, dim=0.4))]},
    "glow_globe": {"pulses": [(pulses, ["Lines"], dict(share=0.8)), (twinkle, ["Sparkles"], dict(share=0.6))],
                   "inflow": [(wave, ["Lines"], dict(mode="radial", bands=2, period=2.5, dim=0.45)), (wave, ["Lands"], dict(mode="x", bands=1, amount=0.3, dim=0.2))]},
    "pixels": {"twinkle": [(twinkle, ["Pixels"], dict(share=0.3, period=2.0, amount=0.5, sharp=6))],
               "sweep": [(wave, ["Pixels"], dict(mode="x", bands=1.5, period=3.0, amount=0.45, dim=0.35))]},
    "code": [(reveal, ["Back Code", "Code"], dict(mode="y", start=0.02, end=0.72))],
    "laptop_code": [(reveal, ["Code"], dict(mode="y", start=0.02, end=0.72)), (twinkle, ["Keys"], dict(share=0.15, period=1.0, sharp=8))],
    "cloud": [(pulses, ["Lines"], dict(share=1.0, period=1.8, size=1.4)), (twinkle, ["Particles"], dict(share=0.6))],
    "candles_3d": [(reveal, ["Candles"], dict(mode="x", grow=True, after=["Trend"]))],
    "chart_3d": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Trend"]))],
    "trading_app": [(reveal, ["Chart", "Volume"], dict(mode="x")), (twinkle, ["Book"], dict(share=0.35, period=1.2, amount=0.4))],
    "candles": [(reveal, ["Wicks", "Candles", "Price"], dict(mode="x", after=["Trend", "RSI"]))],
    "ticker_board": {"flash": [(twinkle, ["Tiles"], dict(share=0.3, period=1.6, amount=0.45, sharp=6))],
                     "rows": [(wave, ["Tiles"], dict(mode="y", bands=1, period=2.5, amount=0.35, dim=0.25, reverse=True))]},
    "heatmap": {"flash": [(twinkle, ["Design"], dict(share=0.25, period=1.8, amount=0.35, sharp=6))],
                "sweep": [(wave, ["Design"], dict(mode="x", bands=1, period=3.0, amount=0.3, dim=0.2))]},
    "blockchain": {"pulses": [(pulses, ["Links"], dict(share=1.0, size=1.5, period=2.2)), (twinkle, ["Blocks"], dict(share=0.4, amount=0.45))],
                   "shockwave": [(wave, ["Links", "Blocks"], dict(mode="radial", bands=1.5, period=3.0, dim=0.4, amount=0.45))]},
    "blockchain_iso": {"flash": [(twinkle, ["Blocks"], dict(share=0.35, amount=0.35, period=2.0))],
                       "chain": [(wave, ["Blocks"], dict(mode="angular", bands=1, period=3.0, amount=0.4, dim=0.25))]},
    "digital_chain": {"shine": [(shine, ["Chain"], {}), (twinkle, ["Mesh nodes"], dict(share=0.5))],
                      "flow": [(wave, ["Chain"], dict(mode="x", bands=2, period=2.5, dim=0.4)), (twinkle, ["Mesh nodes"], dict(share=0.5))]},
    "crypto_coin": [(shine, ["Coin"], dict(amount=0.32))],
    "crypto_3d": [(shine, ["Coins"], dict(amount=0.35)), (pulses, ["Circuit"], dict(share=0.4))],
    "crypto_coins": [(shine, ["Coins"], dict(amount=0.35)), (twinkle, ["Glow"], dict(share=1.0, amount=0.3, sharp=2))],
    "gold_bars": [(shine, ["Gold", "Coins"], dict(amount=0.4))],
    "bank_building": [(shine, ["Coins"], dict(amount=0.4)), (bob, ["Coins"], dict(amp=0.006))],
    "money_rain": [(fall, ["Money", "Coins"], {})],
    "growth_arrow": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Arrow"]))],
    "market_crash": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Arrow"]))],
    "growth": [(reveal, ["Bars"], dict(mode="x", grow=True, after=["Arrow"]))],
    "coins": [(reveal, ["Coins"], dict(mode="x", grow=True, after=["Arrow"]))],
    "exchange": [(rotate, ["Arrows"], dict(period=6.0))],
    "pos_terminal": [(radial, ["Waves"], dict(period=1.6))],
    "fintech_dashboard": [(reveal, ["Charts"], dict(mode="x")), (twinkle, ["KPI"], dict(share=0.5, amount=0.3, period=2.0))],
    "phone_wallet": [(reveal, ["UI"], dict(mode="y", start=0.03, end=0.5)), (shine, ["Coins"], dict(amount=0.4)), (bob, ["Coins"], dict(amp=0.008))],
    "chip": {"pulses": [(pulses, ["Circuit"], dict(share=0.4))],
             "shockwave": [(wave, ["Circuit", "Pins"], dict(mode="radial", bands=1.5, period=2.5, dim=0.4, reverse=True))]},
    "iso_pillars": [(wave, ["Isometric scene"], dict(mode="y", bands=1, period=3.0, amount=0.3, dim=0.15))],
    "cloud_datacenter": [(twinkle, ["Isometric scene"], dict(share=0.08, period=1.0, amount=0.5, sharp=6))],
    "ai_trading_iso": [(wave, ["Isometric scene"], dict(mode="y", bands=1, period=3.0, amount=0.25, dim=0.1)), (float_up, ["Sparks"], {})],
    "robot": [(blink, ["Eyes"], {}), (radial, ["Rings"], dict(period=2.5))],
    "hands_tech": [(bob, ["Floating"], {})],
    "hands_security": [(bob, ["Floating"], {})],
    "hands_finance": [(bob, ["Floating"], {})],
    "shield": {"pulses": [(pulses, ["Circuit"], dict(share=0.3)), (radial, ["Rings"], dict(period=2.5))],
               "scan": [(wave, ["Circuit"], dict(mode="radial", bands=1.5, period=3.0, dim=0.4, reverse=True)), (wave, ["Ticks"], dict(mode="angular", bands=1, period=2.0))]},
    "alert_windows": [(reveal, ["Windows"], dict(mode="x", start=0.05, end=0.45)), (twinkle, ["Code"], dict(share=0.08, period=1.0, sharp=6))],
    "binary_shape": {"sweep": [(sweep, ["Code"], dict(period=3.5, width=0.08, amount=0.5)), (twinkle, ["Shape"], dict(share=0.3, period=1.5))],
                     "scan": [(wave, ["Code"], dict(mode="y", bands=2, period=3.0, amount=0.4, dim=0.35, reverse=True)), (twinkle, ["Shape"], dict(share=0.3))]},
}


# style names used by more than one category: the recipe is for this one only
# Recipes for styles outside tech and finance, by category (several categories share style names: a seamless pattern
# called "waves" must not pick up the background's movement).
D = ["Design"]
FX_CAT = {
    "Abstract backgrounds": {
        "waves": {"ripple": [(ripple, ["Wave 1", "Wave 2", "Wave 3", "Wave 4"], dict(amp=0.014, wavelength=0.7, period=5.0))]},
        "confetti": [(flutter, ["Confetti"], {}), (fall, ["Confetti"], dict(period=9.0)),
                     (ripple, ["Streamers"], dict(amp=0.01, wavelength=0.5))],
        "memphis": {"spin": [(spin, ["Confetti"], dict(period=10.0))], "float": [(bob, ["Confetti"], dict(amp=0.01))]},
        "blobs": [(bob, ["Blobs"], dict(amp=0.008, period=5.0)), (twinkle, ["Accents"], dict(share=0.4, amount=0.4))],
        "arcs": {"chase": [(wave, ["Arcs"], dict(mode="angular", bands=1, period=4.0, amount=0.35, dim=0.25))],
                 "pulse": [(wave, ["Arcs"], dict(mode="radial", bands=1, period=3.0, amount=0.35, dim=0.25, reverse=True))]},
        "topo": [(wave, ["Contours"], dict(mode="radial", bands=2, period=4.0, amount=0.4, dim=0.3))],
        "lowpoly": {"shimmer": [(twinkle, ["Facets"], dict(share=0.25, amount=0.18, sharp=3, period=3.0))],
                    "sweep": [(wave, ["Facets"], dict(mode="x", bands=1, period=4.0, amount=0.2, dim=0.1))]},
    },
    "Modern abstract backgrounds": {
        "fluid_waves": [(ripple, D, dict(amp=0.01, wavelength=0.7, period=5.0))],
        "flow_lines": {"ripple": [(ripple, D, dict(amp=0.012, wavelength=0.6))],
                       "glow": [(ripple, D, dict(amp=0.01, wavelength=0.6)), (wave, D, dict(mode="x", bands=1, amount=0.25, dim=0.15))]},
        "grid_warp": [(ripple, D, dict(amp=0.012, wavelength=0.5))],
        "aurora": [(ripple, D, dict(amp=0.012, wavelength=0.8, period=6.0)), (wave, D, dict(mode="x", bands=1, period=5.0, amount=0.22, dim=0.05))],
        "hex_tech": {"twinkle": [(twinkle, D, dict(share=0.15, amount=0.4, sharp=5))],
                     "pulse": [(wave, D, dict(mode="radial", bands=1.5, period=3.0, amount=0.4, dim=0.3))]},
        "voronoi_cells": {"twinkle": [(twinkle, D, dict(share=0.2, amount=0.25, sharp=3))],
                          "pulse": [(wave, D, dict(mode="radial", bands=1, period=4.0, amount=0.25, dim=0.15))]},
        "liquid_blobs": [(bob, D, dict(amp=0.01, period=5.0))],
        "pills": [(bob, D, dict(amp=0.012, period=4.0))],
        "boho_shapes": [(bob, D, dict(amp=0.008, period=5.0))],
        "neon_shapes": {"breathe": [(glow, D, dict(amount=0.3, period=3.0))],
                        "spin": [(spin, D, dict(period=14.0)), (glow, D, dict(amount=0.2, period=3.0))]},
        "tunnel": {"turn": [(rotate, D, dict(period=30.0))],
                   "pulse": [(wave, D, dict(mode="radial", bands=2, period=2.5, amount=0.3, dim=0.25, reverse=True))]},
        "wire_shape": [(rotate, D, dict(period=36.0))],
        "glass": [(shine, D, dict(amount=0.25, period=5.0))],
        "mid_century": [(spin, ["Atomic"], dict(period=14.0)), (bob, ["Shapes"], dict(amp=0.006, period=5.0)), (twinkle, ["Dots"], dict(share=0.4))],
        "organic_cutouts": [(bob, ["Cutouts"], dict(amp=0.008, period=4.5))],
        "collage": [(bob, ["Motifs"], dict(amp=0.008, period=4.0))],
    },
    "Medical & science": {
        "dna": {"sweep": [(sweep, ["Rungs", "Beads"], dict(period=4.0)), (float_up, ["Particles"], {})],
                "chase": [(wave, ["Rungs", "Beads", "Strands"], dict(mode="x", bands=3, period=3.0, dim=0.35)), (float_up, ["Particles"], {})]},
        "molecules": [(bob, ["Rings"], dict(amp=0.01, period=4.0))],
        "cells": [(bob, ["Cells", "Nuclei", "Organelles"], dict(amp=0.008, period=5.0))],
        "lab": [(shine, ["Glass"], dict(amount=0.3))],
    },
    "World maps": {
        "dotmap": {"sweep": [(wave, ["Map"], dict(mode="x", bands=1, period=4.0, amount=0.4, dim=0.25))],
                   "twinkle": [(twinkle, ["Map"], dict(share=0.06, amount=0.6, sharp=6, period=2.0))]},
        "hexmap": {"sweep": [(wave, ["Map"], dict(mode="x", bands=1, period=4.0, amount=0.35, dim=0.2))],
                   "twinkle": [(twinkle, ["Map"], dict(share=0.06, amount=0.5, sharp=6, period=2.0))]},
        "connections": [(pulses, ["Routes"], dict(share=1.0, size=1.4)), (twinkle, ["Hubs"], dict(share=0.5))],
        "flights": [(pulses, ["Routes"], dict(share=1.0, size=1.3, period=4.0)), (twinkle, ["Hubs"], dict(share=0.8))],
        "bubbles": {"twinkle": [(twinkle, ["Bubbles"], dict(share=0.5, amount=0.35, sharp=3))],
                    "beat": [(beat, ["Bubbles"], dict(amount=0.12, period=2.0))]},
        "pins3d": [(reveal, ["Bars"], dict(mode="order", grow=True))],
    },
    "Kids": {
        "space": [(twinkle, ["Stars"], dict(share=0.5)), (bob, ["UFO", "Rockets", "Planets"], dict(amp=0.01))],
        "ocean": [(float_up, ["Bubbles"], dict(period=7.0)), (bob, ["Fish", "Octopus", "Starfish"], dict(amp=0.01))],
        "dinos": [(bob, ["Dinos"], dict(amp=0.006, period=2.5))],
    },
    "Retro & love": {
        "hearts": {"beat": [(beat, ["Hearts"], dict(amount=0.1))], "rise": [(float_up, ["Hearts"], dict(period=12.0))]},
        "raised_hands": [(bob, ["Hands"], dict(amp=0.008, period=3.0))],
        "groovy": [(spin, ["Daisies"], dict(period=12.0)), (ripple, ["Waves"], dict(amp=0.01, wavelength=0.8))],
        "groovy_smileys": {"beat": [(beat, ["Smileys"], dict(amount=0.05, period=2.0)), (spin, ["Flowers"], dict(period=10.0)),
                                    (twinkle, ["Sparkles"], dict(share=0.7))],
                           "groove": [(ripple, ["Waves"], dict(amp=0.01, wavelength=0.8, period=5.0)), (bob, ["Smileys"], dict(amp=0.008)),
                                      (twinkle, ["Sparkles"], dict(share=0.7))]},
        "rainbow_arches": [(wave, ["Arches"], dict(mode="x", bands=1, period=5.0, amount=0.25, dim=0.12))],
    },
    "Zodiac & astrology": {
        "constellation_poster": [(twinkle, D, dict(share=0.35, amount=0.6))],
        "zodiac_wheel": [(rotate, D, dict(period=60.0))],
    },
    "Mandalas & geometric": {
        "mandala": {"turn": [(rotate, D, dict(period=40.0))],
                    "pulse": [(wave, D, dict(mode="radial", bands=1.5, period=3.0, amount=0.3, dim=0.2))]},
        "sacred_geometry": {"turn": [(rotate, D, dict(period=50.0))],
                            "pulse": [(wave, D, dict(mode="radial", bands=1.5, period=3.0, amount=0.35, dim=0.25))]},
        "islamic_pattern": [(wave, D, dict(mode="x", bands=1, period=5.0, amount=0.2, dim=0.1))],
    },
    "Badges, frames, dividers": {
        "mandala": {"turn": [(rotate, ["Mandala"], dict(period=40.0))],
                    "pulse": [(wave, ["Mandala"], dict(mode="radial", bands=1.5, period=3.0, amount=0.3, dim=0.2))]},
    },
    "Cards & invitations": {
        "glossy_hearts": {"beat": [(beat, D, dict(amount=0.07))], "float": [(bob, D, dict(amp=0.01))]},
        "flow_lines": [(ripple, D, dict(amp=0.01, wavelength=0.6))],
    },
    "3D icons & shapes": {
        "icons_3d": [(bob, D, dict(amp=0.01, period=3.5))],
        "hero_3d": [(bob, D, dict(amp=0.012, period=4.0))],
    },
    "Sale banners & tags": {
        "blackfriday": [(twinkle, ["Light"], dict(share=0.6, amount=0.5)), (spin, ["Confetti"], dict(grouped=False, period=4.0))],
        "cybermonday": [(glow, ["Neon glow 0", "Neon glow 1", "Neon glow 2", "Neon 2 glow 0", "Neon 2 glow 1", "Neon 2 glow 2"],
                         dict(amount=0.25, period=2.5)), (twinkle, ["Grid"], dict(share=0.2, amount=0.3))],
    },
    "Music": {
        "notes": [(bob, ["Notes"], dict(amp=0.012, period=2.5))],
        "instruments": [(float_up, ["Notes"], dict(period=10.0))],
        "iso_concert": [(wave, ["Beams"], dict(mode="x", bands=1.5, period=2.5, amount=0.3, dim=0.4)), (bob, ["Crowd"], dict(amp=0.005, period=1.2))],
    },
    "Video games": {
        "pixels": [(twinkle, ["Pixels"], dict(share=0.2, amount=0.5, sharp=6))],
        "controllers": [(twinkle, ["Pixels"], dict(share=0.3, amount=0.5, sharp=5)), (bob, ["Pads"], dict(amp=0.006))],
        "arcade": [(twinkle, ["Level"], dict(share=0.15, amount=0.4, sharp=5)), (shine, ["Title"], dict(amount=0.35))],
    },
    "Emblems & certificates": {
        "medals": [(shine, D, dict(amount=0.4))],
        "trophies": [(shine, D, dict(amount=0.4))],
        "winner_emblem": [(shine, D, dict(amount=0.35))],
    },
    "Kawaii": {
        "tossed": [(bob, ["Characters"], dict(amp=0.008)), (twinkle, ["Sparkles"], dict(share=0.6))],
        "emotions": [(bob, ["Characters"], dict(amp=0.008, period=2.5))],
    },
    "Food & drink": {
        "coffee": [(ripple, ["Steam"], dict(amp=0.008, wavelength=0.2, period=3.0)), (wave, ["Steam"], dict(mode="y", bands=1, period=3.0, amount=0.3, dim=0.4))],
    },
    "Isometric": {
        "iso_moon_base": [(twinkle, ["Sky"], dict(share=0.5))],
        "city": [(drift, ["Clouds"], dict(period=40.0))],
    },
    "Tech news": {
        "ai_power": {"current": [(pulses, ["Lines"], dict(share=0.8, period=2.5, size=1.4)), (twinkle, ["Lights"], dict(share=0.3, amount=0.5))],
                     "surge": [(wave, ["Lines"], dict(mode="x", bands=2, period=2.0, amount=0.5, dim=0.3)),
                               (twinkle, ["Lights"], dict(share=0.3, amount=0.5)), (glow, ["Bolt"], dict(amount=0.3, period=2.0))]},
        "humanoid": [(glow, ["Glow", "Eyes"], dict(amount=0.4, period=2.5)), (radial, ["Rings"], dict(period=3.0))],
        "quantum": {"pulse": [(wave, ["Cables"], dict(mode="y", bands=2, period=2.5, amount=0.35, dim=0.2, reverse=True)),
                              (glow, ["Chip"], dict(amount=0.35, period=2.0)), (twinkle, ["Sparkles"], dict(share=0.6))],
                    "shine": [(shine, ["Plates"], dict(amount=0.3, period=4.0)), (glow, ["Chip"], dict(amount=0.35, period=2.0)),
                              (twinkle, ["Sparkles"], dict(share=0.6))]},
        "ai_sparkle": {"twinkle": [(glow, ["Sparkle"], dict(amount=0.25, period=3.0)), (twinkle, ["Small", "Dust"], dict(share=0.8, amount=0.6))],
                       "spin": [(beat, ["Sparkle"], dict(amount=0.05, period=2.5, together=True)), (spin, ["Small"], dict(period=6.0)),
                                (twinkle, ["Dust"], dict(share=0.8, amount=0.6))]},
        "memory_chips": [(wave, ["Dies"], dict(mode="x", bands=1, period=3.0, amount=0.45, dim=0.3)), (twinkle, ["Sparkles"], dict(share=0.6)),
                         (pulses, ["Arrow"], dict(share=1.0, period=2.0, size=1.6))],
        "data_breach": [(drift, ["Records", "Trails"], dict(period=16.0, depth=False, start=0.48)), (twinkle, ["Bits"], dict(share=0.5, amount=0.6)),
                        (glow, ["Warning"], dict(amount=0.3, period=1.2))],
        "smart_glasses": {"hud": [(twinkle, ["HUD"], dict(share=0.7, amount=0.5, period=1.6)), (bob, ["Cards"], dict(amp=0.012))],
                          "scan": [(wave, ["HUD"], dict(mode="y", bands=1, period=2.0, amount=0.5, dim=0.35)), (bob, ["Cards"], dict(amp=0.012))]},
        "earth_horizon": {"links": [(pulses, ["Arcs"], dict(share=1.0, period=3.0, size=1.4)), (twinkle, ["Hubs"], dict(share=0.6, amount=0.5)),
                                    (twinkle, ["Stars"], dict(share=0.3, amount=0.5))],
                          "dawn": [(glow, ["Sun", "Rim"], dict(amount=0.3, period=4.0)), (pulses, ["Arcs"], dict(share=1.0, period=3.5, size=1.3)),
                                   (twinkle, ["Stars"], dict(share=0.3, amount=0.5))]},
        "cyber_city": {"night": [(twinkle, ["Windows"], dict(share=0.25, amount=0.5, period=3.0)), (glow, ["Shield", "Lock"], dict(amount=0.3, period=2.5)),
                                 (twinkle, ["Sparkles"], dict(share=0.5))],
                       "scan": [(radial, ["Rings"], dict(period=3.0)), (wave, ["Beams"], dict(mode="y", bands=1, period=2.5, amount=0.45, dim=0.3, reverse=True)),
                                (twinkle, ["Windows"], dict(share=0.2, amount=0.5))]},
        "ai_hologram": {"think": [(pulses, ["Links"], dict(share=0.5, period=2.0, size=1.3)), (twinkle, ["Nodes"], dict(share=0.6, amount=0.6)),
                                  (bob, ["Panels"], dict(amp=0.01))],
                        "scan": [(wave, ["Links", "Nodes"], dict(mode="y", bands=1, period=3.0, amount=0.45, dim=0.3)), (glow, ["Beam"], dict(amount=0.3)),
                                 (twinkle, ["Sparkles"], dict(share=0.5))]},
        "finance_globe": {"trade": [(reveal, ["Trend"], dict(mode="x")), (twinkle, ["Land"], dict(share=0.06, amount=0.5, sharp=6, period=2.0)),
                                    (bob, ["Coins"], dict(amp=0.012))],
                          "orbit": [(pulses, ["Orbits"], dict(share=1.0, period=4.0, size=1.3)), (bob, ["Coins"], dict(amp=0.012)),
                                    (twinkle, ["Sparkles"], dict(share=0.5))]},
        "psy_finance": {"float": [(bob, ["Icons"], dict(amp=0.012, period=3.5)), (beat, ["Hero"], dict(amount=0.04, period=2.0)),
                                  (twinkle, ["Sparkles"], dict(share=0.7))],
                        "groove": [(ripple, ["Bands"], dict(amp=0.008, wavelength=0.8, period=5.0)), (bob, ["Icons", "Extras"], dict(amp=0.01)),
                                   (twinkle, ["Sparkles"], dict(share=0.7))]},
        "psy_tech": {"float": [(bob, ["Icons"], dict(amp=0.012, period=3.5)), (beat, ["Hero"], dict(amount=0.04, period=2.0)),
                               (twinkle, ["Sparkles"], dict(share=0.7))],
                     "groove": [(ripple, ["Bands"], dict(amp=0.008, wavelength=0.8, period=5.0)), (bob, ["Icons", "Extras"], dict(amp=0.01)),
                                (twinkle, ["Sparkles"], dict(share=0.7))]},
        "face_scan": {"scan": [(wave, ["Mesh", "Points"], dict(mode="y", bands=1, period=3.0, amount=0.5, dim=0.3)),
                               (glow, ["Scan"], dict(amount=0.3, period=1.5)), (twinkle, ["Panels"], dict(share=0.3, amount=0.4))],
                      "points": [(twinkle, ["Points"], dict(share=0.6, amount=0.7, period=1.6)), (glow, ["Brackets"], dict(amount=0.35, period=2.0))]},
        "satellite_link": [(twinkle, ["Pulses"], dict(share=1.0, amount=0.7, period=1.2)), (glow, ["Stations"], dict(amount=0.35, period=1.8)),
                           (bob, ["Satellite"], dict(amp=0.008, period=5.0)), (twinkle, ["Stars"], dict(share=0.3, amount=0.5))],
        "self_driving": [(radial, ["Lidar"], dict(period=2.5)), (wave, ["Sensors"], dict(mode="x", bands=2, period=2.0, amount=0.5, dim=0.3)),
                         (twinkle, ["Points"], dict(share=0.3, amount=0.6))],
        "hud_sphere": {"scan": [(wave, ["Particles"], dict(mode="x", bands=1, period=3.5, amount=0.45, dim=0.3)),
                                (twinkle, ["Specks"], dict(share=0.4)), (pulses, ["Callouts"], dict(share=1.0, period=2.5))],
                       "pulse": [(wave, ["Particles", "Wire"], dict(mode="radial", bands=1.5, period=3.0, amount=0.4, dim=0.3)),
                                 (glow, ["Ring"], dict(amount=0.3, period=2.0)), (twinkle, ["Specks"], dict(share=0.4))]},
    },
    "Retro posters": {
        "y2k": [(twinkle, D, dict(share=0.12, amount=0.4, sharp=5))],
        "psy_finance": {"float": [(bob, ["Icons"], dict(amp=0.012, period=3.5)), (beat, ["Hero"], dict(amount=0.04, period=2.0)),
                                  (twinkle, ["Sparkles"], dict(share=0.7))],
                        "groove": [(ripple, ["Bands"], dict(amp=0.008, wavelength=0.8, period=5.0)), (bob, ["Icons", "Extras"], dict(amp=0.01)),
                                   (twinkle, ["Sparkles"], dict(share=0.7))]},
        "psy_tech": {"float": [(bob, ["Icons"], dict(amp=0.012, period=3.5)), (beat, ["Hero"], dict(amount=0.04, period=2.0)),
                               (twinkle, ["Sparkles"], dict(share=0.7))],
                     "groove": [(ripple, ["Bands"], dict(amp=0.008, wavelength=0.8, period=5.0)), (bob, ["Icons", "Extras"], dict(amp=0.01)),
                                (twinkle, ["Sparkles"], dict(share=0.7))]},
        "psychedelic": {"groove": [(ripple, ["Bands", "Hills"], dict(amp=0.01, wavelength=0.8, period=5.0)), (spin, ["Flowers"], dict(period=12.0)),
                                   (twinkle, ["Sparkles"], dict(share=0.7))],
                        "sparkle": [(spin, ["Rays"], dict(period=16.0)), (beat, ["Flowers"], dict(amount=0.06, period=2.0)), (twinkle, ["Sparkles"], dict(share=0.8, amount=0.7)),
                                    (bob, ["Clouds"], dict(amp=0.008, period=4.0))]},
    },
}


def recipe_for(style, category=None, module=None):
    """This style's recipe in that category (or for the generator module a frame is drawn by), or None."""
    if category is None and module:
        from . import batch
        category = next((c for c, (_k, m) in batch.CATEGORIES.items() if m.__name__ == module and style in m.STYLES), None)
    if category in FX_CAT and style in FX_CAT[category]:
        return FX_CAT[category][style]
    if category == "Seamless patterns":                          # every pattern moves in place (no sliding tile)
        return PATTERN_FX
    if style in FX:
        if style in ONLY and category and ONLY[style] != category:
            return None
        return FX[style]
    return None


ONLY = {"circuit": "Tech & digital", "globe": "Tech & digital", "growth": "Finance & business", "pixels": "Tech & digital"}
# (chip is shared by Tech & digital and AI & futuristic: both are circuit-board chips, so the recipe fits both)
_MODULE = {"Tech & digital": "vsg.tech", "Finance & business": "vsg.finance"}


def pick(style, recipe=None):
    """Which of a style's movements a video uses, in recipe order. Calm: the first. Lively: the first and the last
    together (say, the torus turning while lights chase round it). Auto: one per design, and about two designs in five
    get a second one on top, so the same style moves in several ways across a batch."""
    names = list(recipe if recipe is not None else FX[style])
    act = _A._ACT.get()
    if len(names) < 2 or act == "calm":
        return names[:1]
    if act == "lively":
        return [names[0], names[-1]]
    import zlib
    h = zlib.crc32(f"{_A._SEED.get()}|{style}|fx".encode())
    one = names[h % len(names)]
    if (h >> 8) % 100 < 40:
        other = [n for n in names if n != one][(h >> 16) % (len(names) - 1)]
        return [n for n in names if n in (one, other)]
    return [one]


ALL = ["*"]


def _hue(col, deg):
    import colorsys
    if not isinstance(col, str) or not col.startswith("#") or len(col) != 7:
        return col
    r, g, b = (int(col[k:k + 2], 16) / 255 for k in (1, 3, 5))
    h, l, s_ = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb((h + deg / 360) % 1.0, l, s_)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def hue_glide(doc, layers, swing=40.0, period=10.0):
    """The whole palette glides round the colour wheel and back (background too), so a pattern changes colour in place
    and the clip still loops seamlessly. Nothing moves or slides."""
    t = _A.t()
    deg = swing * math.sin(math.tau * _A.per_loop(period) * t)
    if abs(deg) < 0.01:
        return
    doc.background = _hue(doc.background, deg)
    for _n, shapes in doc.layers:
        for sh in shapes:
            if getattr(sh, "fill", None):
                sh.fill = _hue(sh.fill, deg)
            if getattr(sh, "stroke", None):
                sh.stroke = _hue(sh.stroke, deg)


def _sat(col):
    import colorsys
    if not isinstance(col, str) or not col.startswith("#") or len(col) != 7:
        return 0.0
    r, g, b = (int(col[k:k + 2], 16) / 255 for k in (1, 3, 5))
    h, l, s_ = colorsys.rgb_to_hls(r, g, b)
    return s_ * (1 - abs(2 * l - 1))                             # chroma: how much colour there really is


def pattern_motion(doc, layers):
    """Seamless patterns never slide or scroll in videos: their colours glide round the wheel instead. Nearly
    colourless ones (black and cream, say) have nothing to turn, so their background breathes into a soft tint and back."""
    cols = [c for c in [doc.background] + [getattr(sh, a) for _n, ss in doc.layers for sh in ss for a in ("fill", "stroke")] if c]
    if max((_sat(c) for c in cols), default=0.0) >= 0.25:
        hue_glide(doc, layers)
        return
    import zlib
    from .core import mix
    tint = ("#F6C8C8", "#C8E2F6", "#CDEFD4", "#F6E6B8", "#DCCFF6")[zlib.crc32(f"{_A._SEED.get()}|tint".encode()) % 5]
    k = 0.45 * (1 - math.cos(math.tau * _A.per_loop(10.0) * _A.t())) / 2
    if k > 0.001:
        doc.background = mix(doc.background, tint, k)


PATTERN_FX = [(pattern_motion, ALL, {})]


def apply(style, doc, module=None):
    """Add this style's video movement to a finished design (only while a video frame is drawn)."""
    if _A.t() is None:
        return doc
    recipe = recipe_for(style, module=module)
    if recipe is None:
        return doc
    if isinstance(recipe, dict):
        recipe = [op for name in pick(style, recipe) for op in recipe[name]]
    for fn, layers, kw in recipe:
        fn(doc, layers, **kw)
    return doc


# psychedelic theme styles (crypto, gaming, health, food, shopping, eco, space): icons bob, the hero pulses, stripes ripple
_PSY_THEME_FX = {"float": [(bob, ["Icons"], dict(amp=0.012, period=3.5)), (beat, ["Hero"], dict(amount=0.04, period=2.0)),
                           (twinkle, ["Sparkles"], dict(share=0.7))],
                 "groove": [(ripple, ["Bands"], dict(amp=0.008, wavelength=0.8, period=5.0)), (bob, ["Icons", "Extras"], dict(amp=0.01)),
                            (twinkle, ["Sparkles"], dict(share=0.7))]}
for _cat, _keys in (("Retro posters", ("crypto", "gaming", "health", "food", "shopping", "eco", "space")),
                    ("Tech news", ("crypto", "space")),
                    ("Retro & love", ("gaming", "health", "food", "shopping", "eco"))):
    for _k in _keys:
        FX_CAT.setdefault(_cat, {})["psy_" + _k] = _PSY_THEME_FX


# headline-image tech backgrounds
FX_CAT.setdefault("Tech news", {}).update({
    "wire_globe": [(wave, ["Front"], dict(mode="x", bands=1, period=4.0, amount=0.5, dim=0.3))],
    "light_burst": {"flow": [(drift, ["Blocks"], dict(period=20.0, direction=1, start=0.45)), (twinkle, ["Dots"], dict(share=0.4, amount=0.6)),
                             (glow, ["Light"], dict(amount=0.3, period=2.0))],
                    "twinkle": [(twinkle, ["Blocks"], dict(share=0.4, amount=0.6, period=2.0)), (glow, ["Light"], dict(amount=0.3, period=2.0)),
                                (wave, ["Streams"], dict(mode="x", bands=2, period=2.5, amount=0.45, dim=0.25))]},
    "data_map": [(twinkle, ["Land"], dict(share=0.06, amount=0.5, sharp=6, period=2.0)), (pulses, ["Rings"], dict(share=0.6, period=2.5, size=1.4)),
                 (drift, ["Bokeh"], dict(period=30.0))],
    "chevrons": [(wave, ["Chevrons"], dict(mode="y", bands=1, period=3.0, amount=0.35, dim=0.15, reverse=True))],
    "plexus_flat": [(wave, ["Links", "Nodes"], dict(mode="x", bands=1, period=3.5, amount=0.6, dim=0.3)),
                    (pulses, ["Hubs"], dict(share=1.0, period=3.0, size=1.4))],
})


_FADE_FX = [(wave, ["Shapes"], dict(mode="radial", bands=1, period=3.5, amount=0.35, dim=0.12))]
FX_CAT.setdefault("Tech news", {})["fade_shapes"] = _FADE_FX
FX_CAT.setdefault("Modern abstract backgrounds", {})["fade_shapes"] = _FADE_FX
FX_CAT["Modern abstract backgrounds"]["chevrons"] = FX_CAT["Tech news"]["chevrons"]


# angled market screens, fintech dashboard scene, minimal tint shapes
_SCREEN_FX = {
    "sector_screen": [(wave, ["Sparks"], dict(mode="x", bands=1, period=2.5, amount=0.6, dim=0.3)),
                      (twinkle, ["Prices", "Changes"], dict(share=0.3, amount=0.35, period=1.8)), (glow, ["Arrows"], dict(amount=0.35, period=1.5))],
    "index_screen": [(reveal, ["Charts"], dict(mode="x")), (twinkle, ["Rows"], dict(share=0.4, amount=0.35, period=1.8)),
                     (glow, ["Arrows"], dict(amount=0.35, period=1.5))],
    "fintech_scene": [(twinkle, ["Binary"], dict(share=0.65, amount=0.85, period=1.2)), (wave, ["Signal", "Arrows"], dict(mode="x", bands=1, period=3.0, amount=0.6, dim=0.3)),
                      (twinkle, ["Dust", "Dots"], dict(share=0.3, amount=0.5)), (glow, ["Glow"], dict(amount=0.35, period=2.0))],
    "tint_shapes": [(wave, ["Shapes"], dict(mode="radial", bands=1, period=4.0, amount=0.25, dim=0.1))],
}
FX_CAT.setdefault("Tech news", {}).update(_SCREEN_FX)
_SCREEN_FX["market_board"] = [(twinkle, ["Figures"], dict(share=0.35, amount=0.45, period=1.6)), (reveal, ["Chart"], dict(mode="x"))]
FX_CAT["Tech news"]["market_board"] = _SCREEN_FX["market_board"]
for _k in ("market_board", "sector_screen", "index_screen", "fintech_scene"):
    FX_CAT.setdefault("Finance & business", {})[_k] = _SCREEN_FX[_k]
FX_CAT.setdefault("Modern abstract backgrounds", {})["tint_shapes"] = _SCREEN_FX["tint_shapes"]


# neon fintech scenes: hexagon globe, isometric bank, isometric phone
_NEON_FX = {
    "hex_globe": [(twinkle, ["Land"], dict(share=0.08, amount=0.5, sharp=6, period=2.0)), (twinkle, ["Icons", "Nodes"], dict(share=0.3, amount=0.5, period=2.5)),
                  (pulses, ["Links"], dict(share=0.6, period=2.5, size=1.3))],
    "iso_bank": [(glow, ["Pins", "Glow"], dict(amount=0.35, period=2.0)), (twinkle, ["Paths"], dict(share=0.15, amount=0.6, period=1.5)),
                 (bob, ["Card"], dict(amp=0.01, period=3.5))],
    "iso_phone": [(glow, ["Rings", "Glow"], dict(amount=0.35, period=2.0)), (bob, ["Holo"], dict(amp=0.01, period=3.5)),
                  (twinkle, ["Paths", "Sparks"], dict(share=0.15, amount=0.6, period=1.5))],
}
FX_CAT.setdefault("Tech news", {}).update(_NEON_FX)
FX_CAT.setdefault("Finance & business", {}).update(_NEON_FX)


# sports: flat gear, stadiums, bracket, low-poly ball, esports stage, collage poster (nothing scrolls)
_SPORT4_FX = {
    "gear_flatlay": [(bob, ["Gear"], dict(amp=0.008, period=3.5))],
    "stadium_city": [(bob, ["Clouds"], dict(amp=0.006, period=5.0)), (glow, ["Signs"], dict(amount=0.3, period=2.0))],
    "bracket_pitch": [(twinkle, ["Pills"], dict(share=0.35, amount=0.4, period=1.8)), (spin, ["Balls"], dict(period=8.0)), (glow, ["Rays"], dict(amount=0.25, period=3.0))],
    "lowpoly_rays": [(bob, ["Ball"], dict(amp=0.012, period=2.5)), (twinkle, ["Trail"], dict(share=0.6, amount=0.6, period=1.2))],
    "esports_stage": [(twinkle, ["Sparkles"], dict(share=1.0, amount=0.7, period=1.5)), (glow, ["Beams"], dict(amount=0.2, period=3.0)),
                      (bob, ["Gear"], dict(amp=0.006, period=3.0))],
    "stadium_collage": [(bob, ["Blobs"], dict(amp=0.008, period=4.0)), (twinkle, ["Scraps"], dict(share=0.4, amount=0.5, period=2.0))],
}
FX_CAT.setdefault("Sports & fitness", {}).update(_SPORT4_FX)
FX_CAT.setdefault("Retro posters", {})["stadium_collage"] = _SPORT4_FX["stadium_collage"]

# ---------------------------------------------------------------- new reference looks (art7)
_ART7_FX = {
    "neo_brutal": [(bob, ["Stickers"], dict(amp=0.01, period=3.0)), (twinkle, ["Sparkles"], dict(share=1.0, amount=0.7, period=1.4))],
    "origami": [(bob, ["Origami"], dict(amp=0.008, period=4.0)), (bob, ["Planes"], dict(amp=0.012, period=2.6))],
    "tarot_frames": [(glow, ["Motifs"], dict(amount=0.3, period=3.0)), (twinkle, ["Frames"], dict(share=0.25, amount=0.5, period=1.8))],
    "roadmap": [(wave, ["Pins", "Links"], dict(mode="x", bands=1, amount=0.35, period=3.0)), (bob, ["Pins"], dict(amp=0.006, period=2.2))],
    "botanical_engraving": [(bob, ["Engraving"], dict(amp=0.004, period=5.0))],
    "racing_flags": [(wave, ["Flags"], dict(mode="x", bands=1.5, amount=0.25, period=1.6)), (bob, ["Flags"], dict(amp=0.006, period=1.6))],
    "varsity_patches": [(bob, ["Patches"], dict(amp=0.008, period=3.0)), (twinkle, ["Letters"], dict(share=0.4, amount=0.25, period=2.5))],
}
FX_CAT.setdefault("Modern abstract backgrounds", {}).update({k: _ART7_FX[k] for k in ("neo_brutal", "origami")})
FX_CAT.setdefault("Zodiac & astrology", {})["tarot_frames"] = _ART7_FX["tarot_frames"]
FX_CAT.setdefault("Infographic elements", {})["roadmap"] = _ART7_FX["roadmap"]
FX_CAT.setdefault("Botanical", {})["botanical_engraving"] = _ART7_FX["botanical_engraving"]
FX_CAT.setdefault("Sports & fitness", {}).update({k: _ART7_FX[k] for k in ("racing_flags", "varsity_patches")})
FX_CAT["Modern abstract backgrounds"]["neo_brutal_subjects"] = [(bob, ["Stickers"], dict(amp=0.01, period=3.0)),
                                                                (twinkle, ["Sparkles"], dict(share=1.0, amount=0.7, period=1.4))]
FX_CAT.setdefault("Retro & love", {})["hands_unity"] = [(bob, ["Hands"], dict(amp=0.008, period=3.0)), (twinkle, ["Spatter"], dict(share=0.6, amount=0.5, period=1.6)),
                                                        (glow, ["Center", "Globe"], dict(amount=0.2, period=2.5))]
FX_CAT.setdefault("Sports fields & plays", {})["court_sheet"] = [(wave, ["Courts"], dict(mode="x", bands=1, amount=0.25, period=4.0))]
FX_CAT.setdefault("Retro & love", {})["heart_art"] = [(beat, ["Heart", "Balloons"], dict(amount=0.04, period=1.2, together=True)), (bob, ["Balloons", "Flowers"], dict(amp=0.01, period=3.0)),
                                                      (glow, ["Line"], dict(amount=0.3, period=2.0))]
FX_CAT.setdefault("World maps", {})["mosaic_map"] = [(wave, ["Map"], dict(mode="x", bands=1, amount=0.3, period=4.0)),
                                                     (twinkle, ["Lights"], dict(share=0.5, amount=0.7, period=1.5)),
                                                     (wave, ["Rings"], dict(mode="radial", bands=1.5, period=3.0))]
FX_CAT.setdefault("World maps", {})["region_map"] = [(twinkle, ["Lights"], dict(share=0.5, amount=0.7, period=1.5)), (bob, ["Pins"], dict(amp=0.006, period=2.4)),
                                                     (pulses, ["Cities"], dict(share=0.4, period=2.5)), (twinkle, ["Route"], dict(share=0.5, amount=0.4, period=1.6))]
FX_CAT.setdefault("Infographic elements", {})["word_cloud"] = [(twinkle, ["Words"], dict(share=0.3, amount=0.35, period=2.0))]
FX_CAT.setdefault("Music", {})["music_notes_pack"] = [(bob, ["Notes"], dict(amp=0.008, period=1.6)), (glow, ["Splash"], dict(amount=0.2, period=2.5))]
FX_CAT.setdefault("Sale banners & tags", {})["announce"] = [(beat, ["Bubble", "Words"], dict(amount=0.04, period=1.4, together=True)),
                                                            (pulses, ["Waves"], dict(share=1.0, period=1.2)), (glow, ["Rays"], dict(amount=0.15, period=2.0))]
for _k in ("funnel", "mix4p", "puzzle", "arrow_timeline", "target_arrows", "step_boxes"):      # parts appear one after another, left to right
    FX_CAT.setdefault("Infographic elements", {})[_k] = [(reveal, ["Funnel", "Steps", "Pieces", "Arrow", "Centre", "Icons", "Connectors",
                                                                   "Text placeholders", "Target", "Boxes"], {})]

# symbol sets: the symbols bob gently, their frames pulse in turn
FX_CAT.setdefault("Packaging labels", {})["symbol_set"] = [(bob, ["Symbols", "Captions"], dict(amp=0.006, period=3.2)), (pulses, ["Frames"], dict(share=0.5, period=3.0))]

# Christmas: baubles sway, sparkles and snow twinkle, lights and bokeh glow, branches and trees breathe
FX_CAT.setdefault("Christmas", {}).update({
    "xmas_baubles": [(bob, ["Baubles"], dict(amp=0.008, period=3.4)), (twinkle, ["Sparkles"], dict(share=0.4, period=2.4))],
    "xmas_snow_border": [(bob, ["Snowflakes", "Snow"], dict(amp=0.006, period=3.6)), (pulses, ["Snow"], dict(share=0.4, period=3.0))],
    "xmas_gold_glitter": [(twinkle, ["Glitter", "Sparkles"], dict(share=0.35, period=2.2)), (pulses, ["Bokeh"], dict(share=0.4, period=4.0))],
    "xmas_branch_frame": [(bob, ["Baubles", "Holly", "Cones"], dict(amp=0.005, period=3.6))],
    "xmas_forest": [(bob, ["Snow"], dict(amp=0.006, period=3.4)), (pulses, ["Stars"], dict(share=0.4, period=2.6))],
    "xmas_lights": [(twinkle, ["Lights"], dict(share=0.4, period=1.8))],
    "xmas_banner": [(twinkle, ["Sparkles"], dict(share=0.4, period=2.4)), (bob, ["Holly"], dict(amp=0.005, period=3.2))],
    "xmas_trees": [(bob, ["Trees"], dict(amp=0.006, period=3.0))],
    "xmas_elements": [(bob, ["Elements"], dict(amp=0.008, period=3.0))],
    "xmas_border": [(bob, ["Border"], dict(amp=0.004, period=3.6))],
})

# oil crisis: the price arrow draws itself; retro elements bob; scene letters reveal; paper cut holidays
FX_CAT.setdefault("Finance & business", {})["oil_crisis"] = [(reveal, ["Chart", "Arrow"], {}), (bob, ["Pumps", "Barrels", "Ship"], dict(amp=0.004, period=3.4))]
FX_CAT.setdefault("Collections & stickers", {})["retro_elements"] = [(bob, ["Elements"], dict(amp=0.008, period=3.0))]
FX_CAT.setdefault("Emblems & certificates", {})["scene_letters"] = [(reveal, ["Scenes", "Outlines"], {})]
FX_CAT.setdefault("Holidays (paper cut)", {}).update({
    "pc_lunar": [(bob, ["Lanterns"], dict(amp=0.008, period=3.4)), (twinkle, ["Fireworks"], dict(share=0.5, period=2.0))],
    "pc_valentine": [(beat, ["Hearts"], dict(amount=0.03, period=1.6, together=True)), (bob, ["Floating"], dict(amp=0.01, period=3.0))],
    "pc_womens_day": [(bob, ["Flowers", "Petals"], dict(amp=0.006, period=3.2))],
    "pc_ramadan": [(bob, ["Lanterns"], dict(amp=0.008, period=3.6)), (twinkle, ["Stars"], dict(share=0.4, period=2.4))],
})

# top sellers round 2
FX_CAT.setdefault("Japanese New Year & seasons", {}).update({
    "nengajo": [(bob, ["Sheep"], dict(amp=0.006, period=3.0)), (bob, ["Plum"], dict(amp=0.004, period=3.8)), (glow, ["Clouds"], dict(amount=0.15, period=4.0))],
    "setsubun": [(bob, ["Oni"], dict(amp=0.008, period=2.6)), (twinkle, ["Beans", "Plum"], dict(share=0.4, period=2.4))],
})
FX_CAT.setdefault("Collections & stickers", {}).update({
    "gems": [(twinkle, ["Glints"], dict(share=0.5, period=1.8)), (bob, ["Gems"], dict(amp=0.004, period=3.2))],
    "grunge_stars": [(bob, ["Stars", "Specks"], dict(amp=0.006, period=3.0))],
})
FX_CAT.setdefault("Textures", {})["star_confetti"] = [(twinkle, ["Stars", "Glitter", "Sparkles"], dict(share=0.4, period=2.0))]
FX_CAT.setdefault("Modern abstract backgrounds", {})["topo_lines"] = [(reveal, ["Contours"], {})]
FX_CAT.setdefault("Tech & digital", {})["hud_set"] = [(glow, ["HUD"], dict(amount=0.3, period=2.4))]

# top sellers round 3
FX_CAT.setdefault("World cultures", {}).update({
    "cny_elements": [(bob, ["Elements"], dict(amp=0.006, period=3.0))],
    "sankranti": [(bob, ["Kites"], dict(amp=0.012, period=3.4)), (glow, ["Sun"], dict(amount=0.2, period=4.0))],
})
FX_CAT.setdefault("Badges, frames, dividers", {}).update({
    "number_2027": [(bob, ["Numbers"], dict(amp=0.006, period=3.0))],
    "label_kit": [(bob, ["Labels", "Words"], dict(amp=0.005, period=3.2))],
})
FX_CAT.setdefault("Collections & stickers", {}).update({
    "halftone_collage": [(bob, ["Paper", "Fill", "Halftone"], dict(amp=0.006, period=3.0)), (twinkle, ["Doodles"], dict(share=0.5, period=2.0))],
    "rhinestone_frame": [(pulses, ["Glints"], dict(share=0.5, period=1.8)), (bob, ["Gems"], dict(amp=0.004, period=3.2))],
    "scrapbook_kit": [(bob, ["Tape", "Notes", "Clips", "Paper", "Doodles", "Photos"], dict(amp=0.005, period=3.4))],
})
FX_CAT.setdefault("Japanese New Year & seasons", {})["jp_sale"] = [(bob, ["Bag", "Sheep"], dict(amp=0.008, period=2.8)), (beat, ["Words"], dict(amount=0.03, period=1.6, together=True))]

# Adobe Stock newest and featured
FX_CAT.setdefault("World cultures", {}).update({
    "ramadan_cards": [(bob, ["Lanterns"], dict(amp=0.006, period=3.4)), (glow, ["Moon"], dict(amount=0.25, period=4.0))],
    "cny_modern": [(bob, ["Forms"], dict(amp=0.01, period=4.0)), (glow, ["Goat"], dict(amount=0.2, period=3.0))],
})
FX_CAT.setdefault("Modern abstract backgrounds", {})["pop_frame"] = [(twinkle, ["Sparkles"], dict(share=0.5, period=1.8)), (glow, ["Bands"], dict(amount=0.15, period=3.0))]
FX_CAT.setdefault("Sale banners & tags", {})["speed_lines"] = [(beat, ["Burst", "Words"], dict(amount=0.04, period=1.2, together=True)), (wave, ["Lines"], dict(mode="x", bands=3, period=2.0, amount=0.4))]
FX_CAT.setdefault("Badges, frames, dividers", {})["scallop_frames"] = [(bob, ["Frames", "Pattern", "Inner"], dict(amp=0.005, period=3.2))]

# more Christmas
FX_CAT.setdefault("Christmas", {}).update({
    "xmas_card_set": [(bob, ["Art"], dict(amp=0.006, period=3.2)), (twinkle, ["Words"], dict(share=0.3, period=2.4))],
    "xmas_village": [(bob, ["Baubles"], dict(amp=0.008, period=3.4)), (bob, ["Snow"], dict(amp=0.01, period=4.0))],
    "candy_border": [(wave, ["Border"], dict(mode="x", bands=3, period=2.4, amount=0.3)), (bob, ["Canes"], dict(amp=0.008, period=3.0))],
    "xmas_stamps": [(beat, ["Stamp 1", "Stamp 2", "Stamp 3", "Stamp 4", "Stamp 5", "Stamp 6", "Stamp 7", "Stamp 8", "Stamp 9"], dict(amount=0.04, period=1.6))],
    "xmas_lux_card": [(twinkle, ["Sparkles"], dict(share=0.4, period=2.2)), (glow, ["Tree", "Lace"], dict(amount=0.2, period=3.0))],
    "xmas_cutouts": [(bob, ["Paper", "Fill", "Halftone"], dict(amp=0.006, period=3.0))],
})

# Freepik / Shutterstock top portfolios
FX_CAT.setdefault("Badges, frames, dividers", {}).update({
    "gothic_frames": [(reveal, ["Frames", "Tracery"], {})],
    "lace_hearts": [(beat, ["Lace", "Inner"], dict(amount=0.03, period=1.6, together=True))],
})
FX_CAT.setdefault("Tech & digital", {}).update({
    "y2k_windows": [(bob, ["Window 1", "Window 2", "Window 3", "Window 4", "Window 5", "Window 6"], dict(amp=0.006, period=3.0)),
                    (twinkle, ["Pixels"], dict(share=0.5, period=1.6))],
    "mech_drawing": [(reveal, ["Parts", "Lines", "Labels"], {})],
})
FX_CAT.setdefault("Collections & stickers", {}).update({
    "torn_paper": [(bob, ["Paper"], dict(amp=0.006, period=3.2))],
    "marker_boxes": [(reveal, ["Marks"], {})],
    "flame_stickers": [(wave, ["Flames"], dict(mode="x", bands=3, period=1.6, amount=0.3))],
})
FX_CAT.setdefault("Textures", {}).update({
    "cmyk_halftone": [(wave, ["Ink 1", "Ink 2", "Ink 3", "Ink 4", "Dots"], dict(mode="x", bands=2, period=3.0, amount=0.3))],
    "geo_swatches": [(reveal, ["Swatches"], {})],
})

# Flags of the world
FX_CAT.setdefault("Flags of the world", {}).update({
    "flag_exact": [(flag_flutter, ["Flag"], dict(amp=0.02, period=2.2))],
    "flag_waving": [(flag_flutter, ["Flag"], dict(amp=0.014, period=2.0))],
    "flag_round": [(hover, ["Shadow", "Flag", "Rim"], dict(amp=0.012, period=3.0)), (shine, ["Flag"], dict(period=4.0, amount=0.35))],
    "flag_heart": [(beat, ["Flag"], dict(amount=0.05, period=1.2, together=True))],
    "flag_map": [(hover, ["Shadow", "Map", "Label"], dict(amp=0.01, period=3.2)), (shine, ["Map"], dict(period=4.5, amount=0.3))],
    "flag_set": [(reveal, ["Flags", "Names"], {})],
    "flag_round_set": [(reveal, ["Flags", "Names"], {})],
    "flag_bunting": [(ripple, ["String", "Pennants"], dict(amp=0.008, wavelength=0.6, period=3.0))],
    "us_historic": [(flag_flutter, ["Flag"], dict(amp=0.02, period=2.2))],
    "us_evolution": [(reveal, ["Flags", "Names"], {})],
    "signal_flags": [(reveal, ["Flags", "Letters"], {})],
    "flag_halftone": [(wave, ["Dots"], dict(mode="x", bands=2, period=3.0, amount=0.25))],
    "flag_pixel": [(wave, ["Pixels"], dict(mode="x", bands=2, period=3.0, amount=0.25))],
    "flag_lowpoly": [(wave, ["Facets"], dict(mode="x", bands=1, period=3.5, amount=0.2))],
    "flag_torn": [(hover, ["Paper", "Flag"], dict(amp=0.012, period=3.2))],
    "flag_stamp": [(hover, ["Stamp", "Flag", "Text"], dict(amp=0.012, period=3.2))],
    "flag_pin": [(hover, ["Pin", "Flag"], dict(amp=0.03, period=1.8))],
    "flag_shield": [(hover, ["Shadow", "Rim", "Flag"], dict(amp=0.012, period=3.0)), (shine, ["Flag"], dict(period=4.0, amount=0.35))],
    "flag_icon": [(hover, ["Shadow", "Flag"], dict(amp=0.012, period=3.0)), (shine, ["Flag"], dict(period=4.0, amount=0.35))],
    "flag_waving_set": [(flag_flutter, ["Flags"], dict(amp=0.012, waves=4.0, period=2.0)), (reveal, ["Flags", "Names"], {})],
    "flag_badge_set": [(reveal, ["Flags", "Names"], {})],
    "flag_bw": [(flag_flutter, ["Flag"], dict(amp=0.02, period=2.2))],
    "flag_bw_set": [(reveal, ["Flags", "Names"], {})],
    "flag_pair": [(flag_flutter, ["Flags"], dict(amp=0.016, waves=2.6, period=2.0))],
    "flag_closeup": [(wave, ["Flag"], dict(mode="x", bands=1, period=3.5, amount=0.18, dim=0.0, sharp=4))],
    "national_day": [(flag_flutter, ["Flag"], dict(amp=0.012, period=2.2)), (bob, ["Words"], dict(amp=0.004, period=3.0))],
    "pride_flag": [(flag_flutter, ["Flag"], dict(amp=0.018, period=2.2)), (hover, ["Shadow", "Flag", "Rim", "Pin"], dict(amp=0.012, period=3.0))],
    "pride_flags_set": [(reveal, ["Flags", "Names"], {})],
    "racing_flags": [(reveal, ["Flags", "Names"], {}), (flag_flutter, ["Flags"], dict(amp=0.012, waves=2.0, period=1.6))],
    "pirate_flag": [(flag_flutter, ["Flag"], dict(amp=0.02, period=2.2)), (hover, ["Shadow", "Flag", "Rim"], dict(amp=0.012, period=3.0))],
    "state_flag": [(flag_flutter, ["Flag"], dict(amp=0.018, period=2.2))],
    "state_map": [(hover, ["Shadow", "Map", "Label"], dict(amp=0.01, period=3.2)), (shine, ["Map"], dict(period=4.5, amount=0.3))],
    "state_flags_set": [(reveal, ["Flags", "Names"], {})],
})


# People & concept scenes: small things float and twinkle around the people; props and people stay put
_SCENE_FX = [(bob, ["Decor"], dict(amp=0.01, period=3.4)), (twinkle, ["Sparkles"], dict(share=0.6, amount=0.5, period=2.4))]
FX_CAT.setdefault("People & concept scenes", {}).update({st: _SCENE_FX for st in (
    "dashboard", "shopping", "remote_work", "presentation", "teamwork", "success", "support", "search", "coding", "social",
    "learning", "calendar", "email", "finance", "meeting", "travel", "security", "cloud", "review", "delivery", "spot")})


# Pop graffiti figures: the figures bounce to a beat and the action marks flash; Abstract face art: the soft shapes
# drift a little and the dots twinkle while the face stays still
FX_CAT.setdefault("Pop graffiti figures", {}).update({st: [(bob, ["Figures"], dict(amp=0.012, period=1.2)),
                                                            (twinkle, ["Marks"], dict(share=0.7, amount=0.8, period=1.2))]
                                                       for st in ("chain", "carry", "tumble", "lines", "crowd", "dance", "solo", "heart", "line_up", "duo", "tower", "hug", "stack", "doodle")})
FX_CAT.setdefault("Abstract face art", {}).update({st: [(bob, ["Shapes"], dict(amp=0.008, period=5.0)),
                                                         (twinkle, ["Decor"], dict(share=0.6, amount=0.5, period=3.0))]
                                                    for st in ("cubist", "oneline", "collage", "kiss", "geometric", "floral", "celestial", "double")})
