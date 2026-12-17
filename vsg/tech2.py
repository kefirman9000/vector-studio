"""More tech designs: cloud computing, code editor, devices, microchip, digital globe, wireless signal, pixel mosaic."""
import math

from .core import Doc, Shape, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, contrast, luminance
from .params import S, var, get
from . import lettering as L
from .tech import _dark_bg, _bright, circuit_shapes
from .tech import _info as _tinfo

SCENES = {"cloud", "code", "devices", "chip", "signal"}      # pictures of things, not abstract backgrounds


def _info(style, subject, motifs, tags, colors, bg):
    info = _tinfo(style, subject, motifs, tags, colors, bg)
    if style in SCENES:
        info.update(themed=True, noun=" Illustration")
    return info


def _area(W, H):
    cs = get().copy_space
    return {"left": (0.5 * W, 0, W, H), "right": (0, 0, 0.5 * W, H), "center": (0.52 * W, 0, W, H),
            "top": (0, 0.45 * H, W, H), "bottom": (0, 0, W, 0.55 * H)}.get(cs, (0, 0, W, H))


def _cols(rng, pal, dark_p=0.6):
    bg = _dark_bg(pal) if rng.random() < dark_p else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    return bg, c1, c2


def _glow_dots(doc, rng, W, H, col, n, layer="Particles"):
    for _ in range(n):
        doc.add(layer, Shape(circle(rng.uniform(0, W), rng.uniform(0, H), min(W, H) * rng.uniform(0.0015, 0.004)),
                             fill=mix(col, doc.background, rng.uniform(0.2, 0.7))))


def _cloud_path(cx, cy, w):
    """A flat cloud made of circles and a base."""
    h = w * 0.42
    parts = [circle(cx - w * 0.22, cy + h * 0.05, h * 0.42), circle(cx + w * 0.02, cy - h * 0.18, h * 0.6),
             circle(cx + w * 0.26, cy + h * 0.08, h * 0.4), rounded_rect(cx - w * 0.42, cy + h * 0.02, w * 0.84, h * 0.46, h * 0.23)]
    return parts


def cloud(rng, W, H, pal):
    bg, c1, c2 = _cols(rng, pal, 0.55)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    cx, cy = (ax0 + ax1) / 2, ay0 + (ay1 - ay0) * 0.4
    cw = min(ax1 - ax0, (ay1 - ay0) * 1.6) * 0.5
    line = mix(c1, bg, 0.35)
    lw = S(min(W, H) * 0.004)
    # devices around the cloud, wired to it
    icons = ["laptop", "phone", "server", "database", "monitor", "tablet"]
    n = rng.choice([4, 5, 6])
    base_y = cy + cw * 0.62
    span = (ax1 - ax0) * 0.8
    pts = []
    for i in range(n):
        x = (ax0 + ax1) / 2 - span / 2 + span * (i + 0.5) / n
        y = base_y + (cw * 0.12 if i % 2 else 0)
        pts.append((x, y, icons[i % len(icons)]))
    for x, y, _ in pts:
        mid = (cy + cw * 0.2 + y) / 2
        doc.add("Lines", Shape(polygon([(cx + (x - cx) * 0.15, cy + cw * 0.18), (cx + (x - cx) * 0.15, mid), (x, mid), (x, y - cw * 0.12)], closed=False),
                               stroke=line, width=lw, join="round"))
        doc.add("Lines", Shape(circle(x, mid, lw * 1.8), fill=c2))
    for p in _cloud_path(cx, cy, cw):
        doc.add("Cloud", Shape(p, fill=c1))
    arrow = "#FFFFFF" if contrast("#FFFFFF", c1) > 1.8 else shade(c1, -0.6)
    a = cw * 0.1
    for dx, up in ((-a * 1.2, True), (a * 1.2, False)):       # upload / download arrows
        x = cx + dx
        y0, y1 = cy + a * 1.4, cy - a * 0.6
        if not up:
            y0, y1 = y1, y0
        doc.add("Cloud", Shape(polygon([(x, y0), (x, y1)], closed=False), stroke=arrow, width=a * 0.35, cap="round"))
        tip = y1
        dirn = -1 if up else 1
        doc.add("Cloud", Shape(polygon([(x - a * 0.55, tip - dirn * a * 0.1), (x, tip + dirn * a * 0.55), (x + a * 0.55, tip - dirn * a * 0.1)]), fill=arrow))
    s = cw * 0.17
    for x, y, kind in pts:
        _device(doc, kind, x, y, s, c2, bg)
    _glow_dots(doc, rng, W, H, c1, int(40 * var(1)))
    return doc, _info("cloud", "Cloud Computing Network", ["cloud", "connected devices", "server", "database", "laptop", "smartphone"],
                      ["cloud computing", "cloud storage", "data transfer", "hosting", "network", "technology", "saas", "upload"], [c1, c2], bg)


def _device(doc, kind, x, y, s, col, bg):
    lc = mix(col, "#FFFFFF", 0.75)
    if kind in ("laptop", "monitor"):
        doc.add("Devices", Shape(rounded_rect(x - s * 0.7, y - s * 0.55, s * 1.4, s * 0.9, s * 0.08), fill=col))
        doc.add("Devices", Shape(rect(x - s * 0.6, y - s * 0.46, s * 1.2, s * 0.72), fill=lc))
        if kind == "laptop":
            doc.add("Devices", Shape(polygon([(x - s * 0.85, y + s * 0.35), (x + s * 0.85, y + s * 0.35), (x + s * 0.7, y + s * 0.47), (x - s * 0.7, y + s * 0.47)]), fill=col))
        else:
            doc.add("Devices", Shape(rect(x - s * 0.08, y + s * 0.35, s * 0.16, s * 0.2), fill=col))
            doc.add("Devices", Shape(rect(x - s * 0.35, y + s * 0.53, s * 0.7, s * 0.08), fill=col))
    elif kind in ("phone", "tablet"):
        w = s * (0.55 if kind == "phone" else 0.85)
        doc.add("Devices", Shape(rounded_rect(x - w / 2, y - s * 0.6, w, s * 1.15, s * 0.1), fill=col))
        doc.add("Devices", Shape(rect(x - w / 2 + s * 0.06, y - s * 0.5, w - s * 0.12, s * 0.9), fill=lc))
    elif kind == "server":
        for k in range(3):
            yy = y - s * 0.55 + k * s * 0.38
            doc.add("Devices", Shape(rounded_rect(x - s * 0.6, yy, s * 1.2, s * 0.32, s * 0.05), fill=col))
            doc.add("Devices", Shape(circle(x + s * 0.42, yy + s * 0.16, s * 0.05), fill=lc))
            doc.add("Devices", Shape(rect(x - s * 0.45, yy + s * 0.13, s * 0.5, s * 0.06), fill=lc))
    else:  # database
        for k in range(3):
            yy = y - s * 0.4 + k * s * 0.32
            doc.add("Devices", Shape(rect(x - s * 0.55, yy, s * 1.1, s * 0.3), fill=col))
            doc.add("Devices", Shape(ellipse(x, yy + s * 0.3, s * 0.55, s * 0.13), fill=col))
            doc.add("Devices", Shape(ellipse(x, yy, s * 0.55, s * 0.13), fill=lc))


SYNTAX = ["#FF7AB6", "#7AD7F0", "#C3E88D", "#FFCB6B", "#C792EA", "#F78C6C", "#89DDFF"]


def _code_lines(doc, rng, x0, y0, w, h, lh, syn, ed, gutter=True, lp=""):
    """Lines of syntax-coloured pills in the box, with indentation and blank lines."""
    ty = y0 + lh
    indent = 0
    while ty < y0 + h - lh * 0.6:
        if gutter:
            doc.add(lp + "Gutter", Shape(rect(x0 + w * 0.012, ty - lh * 0.18, w * 0.012, lh * 0.36), fill=mix(ed, "#888888", 0.5)))
        if rng.random() < 0.12:
            ty += lh
            indent = max(0, indent - 1)
            continue
        x = x0 + w * (0.05 if gutter else 0.02) + indent * w * 0.03
        for _ in range(rng.randint(1, 5)):
            seg = w * rng.uniform(0.03, 0.12)
            if x + seg > x0 + w * 0.95:
                break
            doc.add(lp + "Code", Shape(rounded_rect(x, ty - lh * 0.2, seg, lh * 0.4, lh * 0.2), fill=rng.choice(syn)))
            x += seg + w * 0.012
        r_ = rng.random()
        indent = min(4, indent + 1) if r_ < 0.25 else (max(0, indent - 1) if r_ < 0.45 else indent)
        ty += lh


def _editor(doc, rng, x0, y0, w, h, dark_ed, ed, syn, bg, opts, lp=""):
    """One editor window: title bar, optional tabs, file tree, minimap, terminal, split panes and status bar."""
    r = min(w, h) * 0.03
    tint = "#FFFFFF" if dark_ed else "#000000"
    doc.add(lp + "Shadow", Shape(rounded_rect(x0 + r, y0 + r * 1.4, w, h, r), fill=mix(bg, "#000000", 0.25)))
    doc.add(lp + "Window", Shape(rounded_rect(x0, y0, w, h, r), fill=ed))
    bar = h * 0.08
    doc.add(lp + "Window", Shape(rounded_rect(x0, y0, w, bar, r), fill=mix(ed, tint, 0.08)))
    doc.add(lp + "Window", Shape(rect(x0, y0 + bar * 0.6, w, bar * 0.4), fill=mix(ed, tint, 0.08)))
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        doc.add(lp + "Window", Shape(circle(x0 + bar * (0.6 + k * 0.55), y0 + bar / 2, bar * 0.17), fill=col))
    top = y0 + bar
    if "tabs" in opts:
        th = bar * 0.75
        doc.add(lp + "Window", Shape(rect(x0, top, w, th), fill=mix(ed, tint, 0.04)))
        tx = x0 + (w * 0.2 if "tree" in opts else 0)
        for k in range(rng.randint(2, 4)):
            tw = w * rng.uniform(0.1, 0.15)
            if k == 0:
                doc.add(lp + "Window", Shape(rect(tx, top, tw, th), fill=ed))
                doc.add(lp + "Window", Shape(rect(tx, top + th - th * 0.07, tw, th * 0.07), fill=syn[1]))
            doc.add(lp + "Window", Shape(rounded_rect(tx + tw * 0.15, top + th * 0.42, tw * 0.6, th * 0.16, th * 0.08), fill=mix(syn[1], ed, 0.4 if k == 0 else 0.7)))
            tx += tw
        top += th
    bot = y0 + h
    if "status" in opts:
        sh_ = bar * 0.45
        doc.add(lp + "Window", Shape(rounded_rect(x0, bot - sh_, w, sh_, r * 0.5), fill=syn[1] if rng.random() < 0.5 else mix(ed, tint, 0.1)))
        doc.add(lp + "Window", Shape(rect(x0, bot - sh_, w, sh_ * 0.5), fill=syn[1] if False else mix(ed, tint, 0.1)))
        bot -= sh_
    gx = x0
    if "tree" in opts:          # file tree
        doc.add(lp + "Window", Shape(rect(x0, y0 + bar, w * 0.2, bot - y0 - bar), fill=mix(ed, tint, 0.04)))
        for k in range(int((bot - top) / (h * 0.06)) - 1):
            yy = top + h * 0.04 + k * h * 0.06
            ind = (k % 3) * w * 0.012
            doc.add(lp + "Tree", Shape(rounded_rect(x0 + w * 0.02 + ind, yy, w * rng.uniform(0.07, 0.13), h * 0.022, h * 0.01),
                                  fill=mix(syn[1], ed, 0.45)))
        gx = x0 + w * 0.2
    gx1 = x0 + w
    if "minimap" in opts:
        mw = w * 0.07
        mx = x0 + w - mw
        doc.add(lp + "Window", Shape(rect(mx, top, mw, bot - top), fill=mix(ed, tint, 0.03)))
        yy = top + h * 0.02
        while yy < bot - h * 0.02:
            doc.add(lp + "Minimap", Shape(rect(mx + mw * 0.12 + rng.uniform(0, mw * 0.2), yy, mw * rng.uniform(0.2, 0.6), h * 0.006),
                                     fill=mix(rng.choice(syn), ed, 0.45)))
            yy += h * 0.012
        doc.add(lp + "Minimap", Shape(rect(mx, top + (bot - top) * 0.1, mw, (bot - top) * 0.22), fill=mix(ed, tint, 0.08)))
        gx1 = mx
    lh = h * rng.uniform(0.042, 0.058)
    if "terminal" in opts:
        tth = (bot - top) * rng.uniform(0.28, 0.36)
        ty0 = bot - tth
        term = shade(ed, -0.25) if dark_ed else "#1E1E2E"
        doc.add(lp + "Terminal", Shape(rect(gx, ty0, gx1 - gx, tth), fill=term))
        doc.add(lp + "Terminal", Shape(rect(gx, ty0, gx1 - gx, h * 0.004), fill=mix(ed, tint, 0.15)))
        yy = ty0 + lh * 0.9
        while yy < bot - lh * 0.5:
            x = gx + w * 0.02
            doc.add(lp + "Terminal", Shape(rounded_rect(x, yy - lh * 0.15, w * 0.015, lh * 0.3, lh * 0.15), fill="#28C840"))
            doc.add(lp + "Terminal", Shape(rounded_rect(x + w * 0.025, yy - lh * 0.15, (gx1 - gx) * rng.uniform(0.15, 0.6), lh * 0.3, lh * 0.15),
                                      fill=mix("#E5E7EB", term, 0.35)))
            yy += lh * 0.8
        bot = ty0
    if "split" in opts:
        mid = (gx + gx1) / 2
        doc.add(lp + "Window", Shape(rect(mid - w * 0.002, top, w * 0.004, bot - top), fill=mix(ed, tint, 0.12)))
        _code_lines(doc, rng, gx, top, mid - gx, bot - top, lh, syn, ed, lp=lp)
        _code_lines(doc, rng, mid, top, gx1 - mid, bot - top, lh, syn, ed, lp=lp)
    else:
        _code_lines(doc, rng, gx, top, gx1 - gx, bot - top, lh, syn, ed, lp=lp)


def code(rng, W, H, pal):
    """Code editor windows with syntax-coloured lines of (unreadable) code: one window or two overlapping, with tabs,
    file tree, minimap, terminal, split panes or a status bar, flat or tilted, over stars, brackets or a soft grid."""
    bg, c1, c2 = _cols(rng, pal, 0.5)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    deco = rng.choice(["stars", "stars", "brackets", "grid", "none"])
    if deco == "grid":
        gs = min(W, H) / rng.randint(14, 24)
        gcol = mix(bg, c1, 0.12)
        for i in range(int(W / gs) + 1):
            doc.add("Deco", Shape(rect(i * gs, 0, min(W, H) * 0.0012, H), fill=gcol))
        for j in range(int(H / gs) + 1):
            doc.add("Deco", Shape(rect(0, j * gs, W, min(W, H) * 0.0012), fill=gcol))
    elif deco == "brackets":
        for _ in range(rng.randint(8, 16)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            sz = min(W, H) * rng.uniform(0.03, 0.08)
            col = mix(rng.choice([c1, c2]), bg, rng.uniform(0.5, 0.8))
            lw = sz * 0.12
            kind = rng.choice(["angle", "curly", "slash"])
            if kind == "angle":
                doc.add("Deco", Shape(polygon([(x - sz * 0.25, y - sz * 0.4), (x - sz * 0.6, y), (x - sz * 0.25, y + sz * 0.4)], closed=False),
                                      stroke=col, width=lw, cap="round", join="round"))
                doc.add("Deco", Shape(polygon([(x + sz * 0.25, y - sz * 0.4), (x + sz * 0.6, y), (x + sz * 0.25, y + sz * 0.4)], closed=False),
                                      stroke=col, width=lw, cap="round", join="round"))
                doc.add("Deco", Shape(polygon([(x + sz * 0.12, y - sz * 0.45), (x - sz * 0.12, y + sz * 0.45)], closed=False), stroke=col, width=lw, cap="round"))
            elif kind == "curly":
                for sgn in (-1, 1):
                    xx = x + sgn * sz * 0.35
                    pts = [(xx, y - sz * 0.5), (xx - sgn * sz * 0.12, y - sz * 0.35), (xx - sgn * sz * 0.1, y - sz * 0.1), (xx - sgn * sz * 0.25, y),
                           (xx - sgn * sz * 0.1, y + sz * 0.1), (xx - sgn * sz * 0.12, y + sz * 0.35), (xx, y + sz * 0.5)]
                    doc.add("Deco", Shape(smooth_open(pts), stroke=col, width=lw, cap="round"))
            else:
                doc.add("Deco", Shape(polygon([(x + sz * 0.25, y - sz * 0.45), (x - sz * 0.25, y + sz * 0.45)], closed=False), stroke=col, width=lw, cap="round"))
    dark_ed = rng.random() < 0.75
    ed = rng.choice(["#1E1E2E", "#282C34", "#1B2B34", "#0F111A", "#21222C"]) if dark_ed else "#FAFAFA"
    syn = SYNTAX[:] if dark_ed else [shade(c, -0.35) for c in SYNTAX]
    rng.shuffle(syn)
    pool = ["tree", "tabs", "minimap", "terminal", "split", "status"]
    opts = set(rng.sample(pool, rng.randint(1, 3)))
    if "split" in opts and "tree" in opts and rng.random() < 0.5:
        opts.discard("tree")
    two = rng.random() < 0.3
    m = min(ax1 - ax0, ay1 - ay0) * (0.1 if not two else 0.08)
    x0, y0 = ax0 + m, ay0 + m
    w, h = ax1 - ax0 - 2 * m, ay1 - ay0 - 2 * m
    if two:          # a second window behind, offset up and to the side
        side = rng.choice([-1, 1])
        bw, bh = w * 0.72, h * 0.72
        bx = x0 + (w - bw if side > 0 else 0)
        _editor(doc, rng, bx, y0, bw, bh, dark_ed, shade(ed, 0.06) if dark_ed else "#F1F1F1", syn, bg, {rng.choice(["tree", "minimap", "tabs"])}, lp="Back ")
        _editor(doc, rng, x0 + (0 if side > 0 else w * 0.28), y0 + h * 0.28, w * 0.72, h * 0.72, dark_ed, ed, syn, bg, opts)
    else:
        _editor(doc, rng, x0, y0, w, h, dark_ed, ed, syn, bg, opts)
    if deco == "stars":
        _glow_dots(doc, rng, W, H, c1, int(30 * var(1)))
    if rng.random() < 0.3:             # tilted in perspective
        side = rng.choice([-1, 1])
        k = rng.uniform(0.1, 0.18)
        cxw, cyw = W / 2, H / 2
        def T(x, y):
            u = (x - cxw) / (W / 2)
            return cxw + (x - cxw) * (1 - k * 0.15), cyw + (y - cyw) * (1 - k * 0.5 * (1 + side * u))
        for name, shapes in doc.layers:
            if name in ("Deco", "Particles"):
                continue
            for i, sh in enumerate(shapes):
                shapes[i] = Shape(sh.path.map(T), sh.fill, sh.stroke, sh.width, sh.cap, sh.join, sh.evenodd)
        opts.add("perspective")
    motifs = ["code editor", "source code", "syntax highlighting", "window"]
    motifs += [{"terminal": "terminal", "split": "split screen", "minimap": "minimap", "tabs": "tabs", "tree": "file tree"}[o]
               for o in sorted(opts) if o in ("terminal", "split", "minimap", "tabs", "tree")][:2]
    return doc, _info("code", "Programming Code Editor Window", motifs,
                      ["programming", "coding", "software development", "developer", "web development", "script", "computer", "technology"]
                      + (["dark mode"] if dark_ed else []), [c1, c2], bg)


def devices(rng, W, H, pal):
    """Laptop, tablet and phone showing the same app: responsive design."""
    bg, c1, c2 = _cols(rng, pal, 0.35)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    u = min(ax1 - ax0, (ay1 - ay0) * 1.5) / 100
    cx, cy = (ax0 + ax1) / 2, (ay0 + ay1) / 2 + u * 6
    body = rng.choice(["#2B2D42", "#1F2937", "#E5E7EB"])
    scr = "#FFFFFF"

    def screen(x, y, w, h):
        doc.add("Devices", Shape(rect(x, y, w, h), fill=scr))
        doc.add("Devices", Shape(rect(x, y, w, h * 0.12), fill=c1))
        cols = 3 if w > h else 2
        gw = (w - h * 0.06 * (cols + 1)) / cols
        yy = y + h * 0.18
        doc.add("Devices", Shape(rounded_rect(x + h * 0.06, yy, w - h * 0.12, h * 0.22, h * 0.02), fill=mix(c2, scr, 0.55)))
        yy += h * 0.28
        for k in range(cols):
            xx = x + h * 0.06 + k * (gw + h * 0.06)
            doc.add("Devices", Shape(rounded_rect(xx, yy, gw, h * 0.32, h * 0.02), fill=mix(c1, scr, 0.82)))
            doc.add("Devices", Shape(rect(xx + gw * 0.1, yy + h * 0.22, gw * 0.6, h * 0.03), fill=mix(c1, scr, 0.4)))
    # laptop
    lw_, lh_ = u * 58, u * 36
    lx, ly = cx - lw_ / 2 - u * 6, cy - lh_ / 2 - u * 6
    doc.add("Devices", Shape(rounded_rect(lx, ly, lw_, lh_, u * 1.5), fill=body))
    screen(lx + u * 2, ly + u * 2, lw_ - u * 4, lh_ - u * 4)
    doc.add("Devices", Shape(polygon([(lx - u * 5, ly + lh_), (lx + lw_ + u * 5, ly + lh_), (lx + lw_ + u * 2, ly + lh_ + u * 3),
                                     (lx - u * 2, ly + lh_ + u * 3)]), fill=mix(body, "#9AA0A6", 0.4)))
    # tablet
    tw, th = u * 22, u * 30
    tx, ty = lx + lw_ - u * 2, ly + lh_ - th + u * 4
    doc.add("Devices", Shape(rounded_rect(tx, ty, tw, th, u * 2), fill=body))
    screen(tx + u * 1.5, ty + u * 2, tw - u * 3, th - u * 4)
    # phone
    pw, ph = u * 11, u * 22
    px, py = lx - u * 3, ly + lh_ - ph + u * 5
    doc.add("Devices", Shape(rounded_rect(px, py, pw, ph, u * 2), fill=body))
    screen(px + u * 1, py + u * 2, pw - u * 2, ph - u * 4)
    if rng.random() < 0.6:
        for k in range(int(6 * var(1))):
            r = u * rng.uniform(1.5, 4)
            doc.add("Devices", Shape(circle(rng.uniform(ax0, ax1), rng.uniform(ay0, ay1), r), fill=mix(c2, bg, 0.6)))
    return doc, _info("devices", "Responsive Web Design on Laptop, Tablet and Smartphone", ["laptop", "tablet", "smartphone", "app screens"],
                      ["responsive design", "web design", "website", "devices", "mobile app", "user interface", "ux", "technology"],
                      [c1, c2], bg)


def chip(rng, W, H, pal):
    """A processor chip in the centre with traces running out to the edges."""
    bg, c1, c2 = _cols(rng, pal, 0.8)
    doc = Doc(W, H, bg)
    ink = mix(c1, bg, 0.3)
    for sh in circuit_shapes(rng, W, H, mix(ink, bg, 0.55), mix(c2, bg, 0.4), bg):
        doc.add("Circuit", sh)
    ax0, ay0, ax1, ay1 = _area(W, H)
    cx, cy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
    s = min(ax1 - ax0, ay1 - ay0) * 0.34
    pins = rng.choice([8, 10, 12])
    pin_w, pin_l = s / (pins * 2), s * 0.12
    for k in range(pins):
        o = -s / 2 + s * (k + 0.5) / pins
        for (x, y, w, h) in ((cx + o - pin_w / 2, cy - s / 2 - pin_l, pin_w, pin_l), (cx + o - pin_w / 2, cy + s / 2, pin_w, pin_l),
                             (cx - s / 2 - pin_l, cy + o - pin_w / 2, pin_l, pin_w), (cx + s / 2, cy + o - pin_w / 2, pin_l, pin_w)):
            doc.add("Chip", Shape(rect(x, y, w, h), fill=c2))
    doc.add("Chip", Shape(rounded_rect(cx - s / 2 - s * 0.02, cy - s / 2 - s * 0.02, s * 1.04, s * 1.04, s * 0.06), fill=mix(c1, bg, 0.6)))
    doc.add("Chip", Shape(rounded_rect(cx - s / 2, cy - s / 2, s, s, s * 0.05), fill=shade(bg, 0.12) if luminance(bg) < 0.2 else "#263238"))
    doc.add("Chip", Shape(rounded_rect(cx - s * 0.32, cy - s * 0.32, s * 0.64, s * 0.64, s * 0.04), stroke=c1, width=s * 0.02))
    label = rng.choice(["CPU", "AI", "GPU", "IOT", ""])
    if label:
        shapes, _, _ = L.text(label, cx, cy, s * 0.17, s * 0.5, c1, 1.6)
        for sh in shapes:
            doc.add("Chip", sh)
    else:
        for k in range(4):
            doc.add("Chip", Shape(rect(cx - s * 0.2, cy - s * 0.15 + k * s * 0.1, s * 0.4, s * 0.03), fill=c1))
    what = {"CPU": "CPU Processor", "AI": "AI Chip", "GPU": "GPU Graphics Processor", "IOT": "IoT Chip"}.get(label, "Microchip Processor")
    info = _info("chip", f"{what} on Circuit Board", ["processor", "microchip", "circuit board", "pins"] + ([label.lower()] if label else []),
                 ["cpu", "semiconductor", "hardware", "artificial intelligence", "computer chip", "electronics", "technology", "engineering"],
                 [c1, c2], bg)
    info["focus_kw"] = {"CPU": ["cpu", "central processing unit"], "AI": ["ai chip", "ai processor", "artificial intelligence"],
                        "GPU": ["gpu", "graphics card", "graphics processor"], "IOT": ["iot", "internet of things", "iot chip"]}.get(label, [])
    return doc, info


def globe(rng, W, H, pal):
    """A wireframe globe of dots and meridians with glowing connection arcs."""
    bg, c1, c2 = _cols(rng, pal, 0.85)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    cx, cy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
    R = min(ax1 - ax0, ay1 - ay0) * 0.39
    tilt = rng.uniform(0.25, 0.45)
    rot = rng.uniform(0, math.pi)
    for k, f in enumerate((1.45, 1.3, 1.18)):                  # a soft glow halo
        doc.add("Globe", Shape(circle(cx, cy, R * f), fill=mix(bg, c1, 0.04 + 0.03 * k)))
    doc.add("Globe", Shape(circle(cx, cy, R * 1.04), fill=mix(c1, bg, 0.9)))
    lw = R * 0.006

    def proj(lat, lon):
        x, y, z = math.cos(lat) * math.sin(lon + rot), math.sin(lat), math.cos(lat) * math.cos(lon + rot)
        y2 = y * math.cos(tilt) - z * math.sin(tilt)
        z2 = y * math.sin(tilt) + z * math.cos(tilt)
        return cx + x * R, cy - y2 * R, z2
    grid_col = mix(c1, bg, 0.55)
    for k in range(-5, 6):            # parallels
        lat = k * math.pi / 12
        pts = [proj(lat, i * math.pi / 40) for i in range(81)]
        _front_line(doc, pts, grid_col, lw)
    for k in range(12):               # meridians
        lon = k * math.pi / 6
        pts = [proj(-math.pi / 2 + i * math.pi / 60, lon) for i in range(61)]
        _front_line(doc, pts, grid_col, lw)
    from .worldmask import land as _land                      # dotted continents on the visible side
    nlat, dlat = 70, math.pi / 70
    for i in range(nlat):
        lat = -math.pi / 2 + (i + 0.5) * dlat
        nlon = max(6, int(140 * math.cos(lat)))
        for j in range(nlon):
            lon = j * math.tau / nlon
            x, y, z = proj(lat, lon)
            if z > 0.02 and _land(((math.degrees(lon) + 180) % 360) - 180, math.degrees(lat)):
                doc.add("Land", Shape(circle(x, y, R * 0.009 * (0.6 + 0.4 * z)), fill=mix(c1, bg, 0.45 - 0.25 * z)))
    nodes = []
    tries = 0
    while len(nodes) < int(18 * var(1)) and tries < 600:      # only points on the visible side
        tries += 1
        lat, lon = rng.uniform(-1.1, 1.1), rng.uniform(0, 2 * math.pi)
        x, y, z = proj(lat, lon)
        if z > 0.25:
            nodes.append((lat, lon))
            doc.add("Nodes", Shape(circle(x, y, R * 0.05), fill=mix(c2, bg, 0.7)))
            doc.add("Nodes", Shape(circle(x, y, R * 0.022), fill=c2))
    done = set()
    for i, a in enumerate(nodes):        # short arcs to the nearest neighbours, lifted above the surface
        near = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - a[0]) ** 2 + (((nodes[j][1] - a[1] + math.pi) % (2 * math.pi)) - math.pi) ** 2)
        for j in near[1:3]:
            if (min(i, j), max(i, j)) in done or rng.random() < 0.3:
                continue
            done.add((min(i, j), max(i, j)))
            (x0, y0, _), (x1, y1, _) = proj(*a), proj(*nodes[j])
            d = math.hypot(x1 - x0, y1 - y0)
            if d < R * 0.08:
                continue
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            ox, oy = mx - cx, my - cy                   # bow outwards, away from the globe's centre
            ol = math.hypot(ox, oy) or 1.0
            qx, qy = mx + ox / ol * d * 0.35, my + oy / ol * d * 0.35
            pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * qx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * qy + t * t * y1)
                   for t in [k / 24 for k in range(25)]]
            doc.add("Arcs", Shape(polygon(pts, closed=False), stroke=c2, width=lw * 2.4, cap="round", join="round"))
    _glow_dots(doc, rng, W, H, c1, int(60 * var(1)))
    return doc, _info("globe", "Digital Globe with Global Network Connections", ["wireframe globe", "connection arcs", "network nodes"],
                      ["global network", "worldwide", "internet", "connectivity", "global business", "data transfer", "technology", "planet"],
                      [c1, c2], bg)


def _front_line(doc, pts, col, lw):
    run = []
    for x, y, z in pts + [(0, 0, -1)]:
        if z >= 0:
            run.append((x, y))
        else:
            if len(run) > 1:
                doc.add("Grid", Shape(polygon(run, closed=False), stroke=col, width=lw, cap="round"))
            run = []


def signal(rng, W, H, pal):
    """A transmission tower sending wireless waves to phones and devices."""
    bg, c1, c2 = _cols(rng, pal, 0.6)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    u = min(ax1 - ax0, ay1 - ay0) / 100
    cx, base = (ax0 + ax1) / 2, ay1 - u * 10
    top = base - u * 58
    lw = u * 1.2
    tc = mix(c1, bg, 0.15)
    for side in (-1, 1):            # lattice tower
        doc.add("Tower", Shape(polygon([(cx + side * u * 12, base), (cx + side * u * 2, top)], closed=False), stroke=tc, width=lw * 1.4, cap="round"))
    for k in range(6):
        t0, t1 = k / 6, (k + 1) / 6
        w0, w1 = 12 - 10 * t0, 12 - 10 * t1
        y0, y1 = base - (base - top) * t0, base - (base - top) * t1
        doc.add("Tower", Shape(polygon([(cx - u * w0, y0), (cx + u * w1, y1)], closed=False), stroke=tc, width=lw * 0.8))
        doc.add("Tower", Shape(polygon([(cx + u * w0, y0), (cx - u * w1, y1)], closed=False), stroke=tc, width=lw * 0.8))
    doc.add("Tower", Shape(circle(cx, top - u * 2, u * 2.6), fill=c2))
    for k in range(1, 5):            # waves
        r = u * (6 + k * 7)
        col = mix(c2, bg, 0.15 + k * 0.15)
        for a0 in (0, 180):            # to the right and to the left of the antenna
            pts = [(cx + r * math.cos(math.radians(a)), top - u * 2 + r * math.sin(math.radians(a))) for a in range(a0 - 38, a0 + 39, 4)]
            doc.add("Waves", Shape(polygon(pts, closed=False), stroke=col, width=lw * 1.3, cap="round"))
    label = rng.choice(["5G", "WIFI", "LTE", "6G", ""])
    if label:
        shapes, _, _ = L.text(label, cx, top - u * 46, u * 10, u * 40, c2, 1.8)
        for sh in shapes:
            doc.add("Label", sh)
    for side in (-1, 1):
        _device(doc, rng.choice(["phone", "laptop", "tablet"]), cx + side * u * 36, base - u * 8, u * 10, c1, bg)
    _glow_dots(doc, rng, W, H, c2, int(40 * var(1)))
    return doc, _info("signal", f"{label + ' ' if label else ''}Wireless Network Tower with Signal Waves".replace("WIFI", "WiFi"),
                      ["cell tower", "signal waves", "smartphone"] + ([label.lower()] if label else []),
                      ["wireless", "telecommunication", "mobile network", "connectivity", "internet", "broadband", "antenna", "technology"],
                      [c1, c2], bg)


def pixels(rng, W, H, pal):
    """A pixel mosaic that dissolves across the canvas: digital transformation."""
    bg, c1, c2 = _cols(rng, pal, 0.55)
    doc = Doc(W, H, bg)
    n = max(8, int(rng.choice([28, 36, 46]) * max(0.5, var(1))))
    cs = W / n
    rows = int(H / cs) + 1
    direction = rng.choice(["left", "right", "diag", "center"])
    cols = [c1, c2, mix(c1, c2, 0.5), shade(c1, 0.25)]
    for i in range(n):
        for j in range(rows):
            if direction == "left":
                t = 1 - i / n
            elif direction == "right":
                t = i / n
            elif direction == "diag":
                t = (i / n + j / rows) / 2
            else:
                t = 1 - min(1, math.hypot(i / n - 0.5, j / rows - 0.5) * 2)
            if rng.random() > t * 1.15 - 0.1:
                continue
            g = cs * (0.06 + 0.25 * (1 - t))
            col = rng.choice(cols)
            if rng.random() < 0.25:
                col = mix(col, bg, 0.5)
            doc.add("Pixels", Shape(rect(i * cs + g / 2, j * cs + g / 2, cs - g, cs - g), fill=col))
    return doc, _info("pixels", "Digital Pixel Mosaic Background", ["pixels", "squares", "mosaic"],
                      ["digital transformation", "pixel art", "technology", "data", "modern", "geometric", "abstract", "digital"],
                      [c1, c2], bg)


# ------------------------------------------------------------------ website mockups
def _img_ph(doc, layer, x, y, w, h, col, bg, r, rng):
    """An image placeholder: a soft tinted box with a sun and hills, or abstract shapes."""
    doc.add(layer, Shape(rounded_rect(x, y, w, h, r), fill=mix(col, bg, 0.72)))
    k = rng.random()
    if k < 0.6 and w > 0 and h > 0:
        m = min(w, h)
        doc.add(layer, Shape(circle(x + w * 0.72, y + h * 0.32, m * 0.1), fill=mix(col, bg, 0.4)))
        hills = [(x, y + h), (x, y + h * 0.75), (x + w * 0.3, y + h * 0.45), (x + w * 0.55, y + h * 0.72), (x + w * 0.75, y + h * 0.55),
                 (x + w, y + h * 0.8), (x + w, y + h)]
        doc.add(layer, Shape(polygon(hills), fill=mix(col, bg, 0.35)))
    else:
        m = min(w, h)
        doc.add(layer, Shape(circle(x + w * 0.4, y + h * 0.55, m * 0.28), fill=mix(col, bg, 0.45)))
        doc.add(layer, Shape(rounded_rect(x + w * 0.5, y + h * 0.25, w * 0.3, h * 0.5, m * 0.05), fill=mix(col, bg, 0.25)))


def _page(doc, rng, kind, x, y, w, h, c1, c2, page, ink, lp="Page "):
    """One web page with no real text (placeholder bars), clipped to (x, y, w, h)."""
    L = lp + "Content"
    u = w / 100
    r = u * rng.choice([0.4, 1.0, 1.6])
    bot = y + h
    soft = mix(ink, page, 0.8)
    mid = mix(ink, page, 0.55)
    def bar(xx, yy, ww, hh, col=None):
        if yy + hh <= bot:
            doc.add(L, Shape(rounded_rect(xx, yy, ww, hh, hh / 2), fill=col or soft))
    def btn(xx, yy, ww, col, outline=False):
        hh = u * 3.2
        if yy + hh > bot:
            return
        if outline:
            doc.add(L, Shape(rounded_rect(xx, yy, ww, hh, r * 1.5), stroke=col, width=u * 0.25))
            bar(xx + ww * 0.25, yy + hh * 0.42, ww * 0.5, hh * 0.16, col)
        else:
            doc.add(L, Shape(rounded_rect(xx, yy, ww, hh, r * 1.5), fill=col))
            bar(xx + ww * 0.25, yy + hh * 0.42, ww * 0.5, hh * 0.16, "#FFFFFF")
    def img(xx, yy, ww, hh, col=c1):
        hh = min(hh, bot - yy)
        if hh > u:
            _img_ph(doc, L, xx, yy, ww, hh, col, page, r, rng)
    pad = u * 6
    # nav bar
    nh = u * 6
    dark_nav = rng.random() < 0.25
    if dark_nav:
        doc.add(L, Shape(rect(x, y, w, nh), fill=shade(c1, -0.35)))
    doc.add(L, Shape(circle(x + pad + u * 1.2, y + nh / 2, u * 1.2), fill=c1 if not dark_nav else "#FFFFFF"))
    bar(x + pad + u * 3.2, y + nh / 2 - u * 0.6, u * 8, u * 1.2, ink if not dark_nav else "#FFFFFF")
    for k in range(rng.randint(3, 5)):
        bar(x + w * 0.45 + k * u * 8, y + nh / 2 - u * 0.35, u * 5.5, u * 0.7, mid if not dark_nav else mix("#FFFFFF", c1, 0.3))
    btn(x + w - pad - u * 11, y + nh / 2 - u * 1.6, u * 11, c2)
    yy = y + nh + u * 6
    if kind in ("landing", "saas"):
        if kind == "landing" and rng.random() < 0.7:          # split hero: words left, picture right
            bar(x + pad, yy, u * 10, u * 1.2, c1)
            for k in range(2):
                bar(x + pad, yy + u * 3.5 + k * u * 5.5, u * (38 if k == 0 else 28), u * 3.6, ink)
            for k in range(3):
                bar(x + pad, yy + u * 16 + k * u * 2.2, u * 36 * (1 if k < 2 else 0.6), u * 1.0)
            btn(x + pad, yy + u * 24, u * 14, c1)
            btn(x + pad + u * 16, yy + u * 24, u * 14, c1, outline=True)
            img(x + w * 0.52, yy - u * 2, w * 0.42, u * 32, c2)
            yy += u * 36
        else:                                                   # centred hero with a screenshot under it
            bar(x + w / 2 - u * 6, yy, u * 12, u * 1.2, c1)
            bar(x + w / 2 - u * 30, yy + u * 3.5, u * 60, u * 4, ink)
            bar(x + w / 2 - u * 22, yy + u * 9.5, u * 44, u * 4, ink)
            bar(x + w / 2 - u * 25, yy + u * 16, u * 50, u * 1.1)
            btn(x + w / 2 - u * 15, yy + u * 20, u * 14, c1)
            btn(x + w / 2 + u * 1, yy + u * 20, u * 14, c1, outline=True)
            yy += u * 28
            sx, sw = x + w * 0.14, w * 0.72
            if yy < bot:
                doc.add(L, Shape(rounded_rect(sx, yy, sw, min(u * 36, bot - yy), r * 1.5), fill=mix(c1, page, 0.88), stroke=soft, width=u * 0.2))
                for k in range(3):
                    if yy + u * 4 + k * u * 10 + u * 8 < bot:
                        doc.add(L, Shape(rounded_rect(sx + u * 3, yy + u * 4 + k * u * 10, sw * 0.25, u * 8, r), fill=page))
                        doc.add(L, Shape(rounded_rect(sx + sw * 0.32, yy + u * 4 + k * u * 10, sw * 0.62, u * 8, r), fill=page))
            yy += u * 40
        if yy + u * 6 < bot:                                    # logo strip
            for k in range(5):
                bar(x + pad + k * (w - 2 * pad) / 5 + u * 3, yy, u * 10, u * 1.6, mix(ink, page, 0.7))
            yy += u * 8
        cw = (w - 2 * pad - u * 6) / 3
        for k in range(3):                                      # feature cards
            cx_ = x + pad + k * (cw + u * 3)
            if yy + u * 22 > bot:
                break
            doc.add(L, Shape(rounded_rect(cx_, yy, cw, u * 22, r * 1.5), fill=mix(ink, page, 0.95)))
            doc.add(L, Shape(rounded_rect(cx_ + u * 3, yy + u * 3, u * 5, u * 5, r * 1.5), fill=[c1, c2, mix(c1, c2, 0.5)][k]))
            bar(cx_ + u * 3, yy + u * 11, cw * 0.55, u * 1.6, ink)
            for j in range(2):
                bar(cx_ + u * 3, yy + u * 15 + j * u * 2.2, cw * (0.8 if j == 0 else 0.55), u * 1.0)
    elif kind == "shop":
        img(x + pad, yy, w - 2 * pad, u * 22, c2)
        if yy + u * 14 < bot:
            bar(x + pad + u * 5, yy + u * 6, u * 30, u * 3.6, ink)
            btn(x + pad + u * 5, yy + u * 13, u * 14, c1)
        yy += u * 27
        bar(x + pad, yy, u * 18, u * 2, ink)
        yy += u * 5
        n = rng.choice([3, 4])
        cw = (w - 2 * pad - u * 3 * (n - 1)) / n
        while yy < bot:
            for k in range(n):
                cx_ = x + pad + k * (cw + u * 3)
                img(cx_, yy, cw, cw * 0.95, rng.choice([c1, c2]))
                bar(cx_, yy + cw + u * 1.5, cw * 0.7, u * 1.2, ink)
                bar(cx_, yy + cw + u * 4, cw * 0.3, u * 1.2, c1)
            yy += cw + u * 9
    elif kind == "blog":
        mw = (w - 2 * pad) * 0.66
        img(x + pad, yy, mw, u * 26, c1)
        bar(x + pad, yy + u * 29, mw * 0.8, u * 2.6, ink)
        bar(x + pad, yy + u * 33.5, mw * 0.6, u * 2.6, ink)
        for j in range(2):
            bar(x + pad, yy + u * 38 + j * u * 2.2, mw * (0.95 if j == 0 else 0.7), u * 1.0)
        sx = x + pad + mw + u * 4
        sw = w - pad - sx + x
        ty = yy
        bar(sx, ty, sw * 0.5, u * 1.6, ink)
        ty += u * 4
        for k in range(5):
            if ty + u * 7 > bot:
                break
            img(sx, ty, u * 9, u * 7, rng.choice([c1, c2]))
            bar(sx + u * 11, ty + u * 1, sw - u * 11, u * 1.2, ink)
            bar(sx + u * 11, ty + u * 3.6, (sw - u * 11) * 0.6, u * 1.0)
            ty += u * 10
        yy += u * 46
        n = 3
        cw = (mw - u * 3 * (n - 1)) / n
        for k in range(n):
            cx_ = x + pad + k * (cw + u * 3)
            img(cx_, yy, cw, cw * 0.6, rng.choice([c1, c2]))
            bar(cx_, yy + cw * 0.6 + u * 2, cw * 0.9, u * 1.4, ink)
            bar(cx_, yy + cw * 0.6 + u * 5, cw * 0.6, u * 1.0)
    elif kind == "pricing":
        bar(x + w / 2 - u * 20, yy, u * 40, u * 3.6, ink)
        bar(x + w / 2 - u * 15, yy + u * 6, u * 30, u * 1.1)
        yy += u * 12
        n = 3
        cw = (w - 2 * pad - u * 4 * (n - 1)) / n
        for k in range(n):
            hi = k == 1
            cx_ = x + pad + k * (cw + u * 4)
            ch = u * 46 if hi else u * 42
            cy_ = yy - (u * 2 if hi else 0)
            if cy_ + ch > bot:
                ch = bot - cy_
            doc.add(L, Shape(rounded_rect(cx_, cy_, cw, ch, r * 2), fill=c1 if hi else mix(ink, page, 0.95)))
            fg = "#FFFFFF" if hi else ink
            bar(cx_ + u * 4, cy_ + u * 4, cw * 0.35, u * 1.4, fg)
            bar(cx_ + u * 4, cy_ + u * 8, cw * 0.45, u * 4.4, fg)
            for j in range(5):
                if cy_ + u * 17 + j * u * 3.4 + u * 1.6 < cy_ + ch - u * 6:
                    doc.add(L, Shape(circle(cx_ + u * 5, cy_ + u * 17.8 + j * u * 3.4, u * 0.9), fill=c2 if not hi else "#FFFFFF"))
                    bar(cx_ + u * 7.5, cy_ + u * 17.2 + j * u * 3.4, cw * rng.uniform(0.4, 0.65), u * 1.1, mix(fg, page if not hi else c1, 0.4))
            btn(cx_ + u * 4, cy_ + ch - u * 7, cw - u * 8, "#FFFFFF" if hi else c1, outline=False)
    else:   # portfolio: a masonry grid of pictures
        bar(x + pad, yy, u * 34, u * 4.2, ink)
        bar(x + pad, yy + u * 6.5, u * 24, u * 1.1)
        yy += u * 12
        n = 3
        cw = (w - 2 * pad - u * 2.5 * (n - 1)) / n
        for k in range(n):
            cx_ = x + pad + k * (cw + u * 2.5)
            ty = yy + (u * 6 if k == 1 else 0)
            while ty < bot:
                hh = cw * rng.choice([0.7, 1.0, 1.3])
                img(cx_, ty, cw, hh, rng.choice([c1, c2, mix(c1, c2, 0.5)]))
                ty += hh + u * 2.5


def website(rng, W, H, pal):
    """Website mockups with no real text: a landing page, a SaaS home page, a shop, a blog, a pricing page or a
    portfolio, in a browser window, beside a phone (responsive), as a fanned stack of pages, or tilted."""
    bg, c1, c2 = _cols(rng, pal, 0.35)
    if contrast(c1, "#FFFFFF") < 1.5:
        c1 = shade(c1, -0.35)
    doc = Doc(W, H, bg)
    page = "#FFFFFF" if rng.random() < 0.8 else "#0F172A"
    ink = "#1F2937" if page == "#FFFFFF" else "#E5E7EB"
    kind = rng.choice(["landing", "landing", "saas", "shop", "blog", "pricing", "portfolio"])
    frame = rng.choice(["browser", "browser", "responsive", "stack", "tilt"])
    ax0, ay0, ax1, ay1 = _area(W, H)
    AW, AH = ax1 - ax0, ay1 - ay0
    def window(x, y, w, h, lp, kind_=kind, bar_col=None):
        r = min(w, h) * 0.02
        tb = h * 0.06
        doc.add(lp + "Shadow", Shape(rounded_rect(x + w * 0.012, y + h * 0.025, w, h, r), fill=mix(bg, "#000000", 0.22)))
        doc.add(lp + "Frame", Shape(rounded_rect(x, y, w, h, r), fill=bar_col or ("#E5E7EB" if page == "#FFFFFF" else "#1E293B")))
        for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            doc.add(lp + "Frame", Shape(circle(x + tb * (0.7 + k * 0.6), y + tb / 2, tb * 0.17), fill=col))
        doc.add(lp + "Frame", Shape(rounded_rect(x + w * 0.25, y + tb * 0.22, w * 0.5, tb * 0.56, tb * 0.28),
                                    fill="#FFFFFF" if page == "#FFFFFF" else "#0F172A"))
        doc.add(lp + "Frame", Shape(rect(x, y + tb, w, h - tb - r), fill=page))
        doc.add(lp + "Frame", Shape(rounded_rect(x, y + h - r * 2, w, r * 2, r), fill=page))
        _page(doc, rng, kind_, x, y + tb, w, h - tb - r * 0.5, c1, c2, page, ink, lp=lp)
    if frame == "responsive":
        ww, wh = AW * 0.7, AH * 0.78
        wx, wy = ax0 + AW * 0.06, ay0 + (AH - wh) / 2
        window(wx, wy, ww, wh, "A ")
        pw_, ph_ = AH * 0.36, AH * 0.72
        px_, py_ = ax0 + AW * 0.94 - pw_, ay0 + (AH - ph_) / 2 + AH * 0.06
        rr = pw_ * 0.14
        doc.add("B Shadow", Shape(rounded_rect(px_ + pw_ * 0.05, py_ + ph_ * 0.03, pw_, ph_, rr), fill=mix(bg, "#000000", 0.25)))
        doc.add("B Frame", Shape(rounded_rect(px_, py_, pw_, ph_, rr), fill="#111827"))
        inset = pw_ * 0.05
        doc.add("B Frame", Shape(rounded_rect(px_ + inset, py_ + inset, pw_ - 2 * inset, ph_ - 2 * inset, rr * 0.75), fill=page))
        _page(doc, rng, kind if kind not in ("pricing",) else "landing", px_ + inset, py_ + inset * 2.5, pw_ - 2 * inset, ph_ - inset * 4.5,
              c1, c2, page, ink, lp="B ")
        doc.add("B Frame", Shape(rounded_rect(px_ + pw_ * 0.35, py_ + inset * 0.9, pw_ * 0.3, inset * 0.7, inset * 0.35), fill="#111827"))
    elif frame == "stack":
        kinds = [kind] + rng.sample([k for k in ("landing", "saas", "shop", "blog", "pricing", "portfolio") if k != kind], 2)
        ww, wh = AW * 0.5, AH * 0.82
        for i, kk in enumerate(reversed(kinds)):
            off = (1 - i) * AW * 0.2
            window(ax0 + (AW - ww) / 2 + off, ay0 + (AH - wh) / 2 + abs(1 - i) * AH * 0.04, ww, wh, f"{i} ", kind_=kk)
    else:
        ww, wh = AW * 0.8, AH * 0.84
        window(ax0 + (AW - ww) / 2, ay0 + (AH - wh) / 2, ww, wh, "A ")
    if frame == "tilt":
        side = rng.choice([-1, 1])
        k = rng.uniform(0.12, 0.2)
        cxw, cyw = W / 2, H / 2
        def T(x, y):
            u = (x - cxw) / (W / 2)
            return cxw + (x - cxw) * (1 - k * 0.15), cyw + (y - cyw) * (1 - k * 0.5 * (1 + side * u))
        for _, shapes in doc.layers:
            for i, sh in enumerate(shapes):
                shapes[i] = Shape(sh.path.map(T), sh.fill, sh.stroke, sh.width, sh.cap, sh.join, sh.evenodd)
    what = {"landing": "Landing Page", "saas": "SaaS Website Home Page", "shop": "Online Shop Website", "blog": "Blog Website",
            "pricing": "Pricing Page", "portfolio": "Portfolio Website"}[kind]
    how = {"browser": "in Browser Window", "responsive": "on Desktop and Mobile", "stack": "Pages Set", "tilt": "in Perspective Browser Window"}[frame]
    motifs = ["website", "web page", what.lower(), "browser window", "wireframe", "ui design"]
    if frame == "responsive":
        motifs += ["responsive design", "smartphone"]
    return doc, _tinfo("website", f"{what} Mockup {how}", motifs,
                       ["web design", "ui ux", "website template", "user interface", "landing page", "web development", "layout", "mockup"],
                       [c1, c2], bg)


STYLES = {"cloud": "Cloud computing", "code": "Code editor window", "devices": "Laptop, tablet and phone",
          "chip": "Microchip / processor", "globe": "Digital globe network", "signal": "Wireless tower and signal waves",
          "pixels": "Pixel mosaic", "website": "Website mockup"}
GENERATORS = {"cloud": cloud, "code": code, "devices": devices, "chip": chip, "globe": globe, "signal": signal, "pixels": pixels, "website": website}
