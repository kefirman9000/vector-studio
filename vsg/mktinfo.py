"""Marketing infographics (no text, placeholder bars): a sales funnel, the 4P marketing mix, a jigsaw puzzle and an
arrow timeline. Built on the same icons, placeholder bars and colours as the other infographic elements."""
import math

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, arc, shade, mix
from .params import items
from .infographics import _icon, _bars, _setup, _info, _light_on


def funnel(rng, W, H, pal):
    n = items(rng.choice([4, 5, 6]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    three_d = rng.random() < 0.5
    cx = W * 0.36
    top, bot = H * 0.1, H * 0.9
    hw0, hw1 = W * 0.28, W * 0.06
    lh = (bot - top) / n
    for i in range(n):
        y0, y1 = top + i * lh, top + (i + 1) * lh - lh * 0.08
        w0 = hw0 + (hw1 - hw0) * (i / n)
        w1 = hw0 + (hw1 - hw0) * ((i + 0.92) / n)
        col = seq[i]
        doc.add("Funnel", Shape(polygon([(cx - w0, y0), (cx + w0, y0), (cx + w1, y1), (cx - w1, y1)]), fill=col))
        if three_d:                                       # an elliptic rim on each band
            doc.add("Funnel", Shape(ellipse(cx, y0, w0, lh * 0.12), fill=shade(col, 0.2)))
            doc.add("Funnel", Shape(ellipse(cx, y0, w0 * 0.92, lh * 0.08), fill=shade(col, -0.15)))
        ym = (y0 + y1) / 2 + (lh * 0.05 if three_d else 0)
        _icon(doc, names[i], cx, ym, min(lh * 0.5, w1 * 0.9), _light_on(col, pal.bg), col)
        # leader line and number disc, then placeholder text on the right
        lx = cx + (w0 + w1) / 2 + W * 0.02
        doc.add("Connectors", Shape(polygon([(lx, ym), (W * 0.64, ym)], closed=False), stroke=col, width=H * 0.004, cap="round"))
        doc.add("Steps", Shape(circle(W * 0.66, ym, lh * 0.22), fill=col))
        from . import fonts
        for g in fonts.text("montserrat_bold", f"{i + 1:02d}", W * 0.66, ym, lh * 0.15, None, _light_on(col, pal.bg), keep_case=True)[0]:
            doc.add("Steps", g)
        _bars(doc, W * 0.7, ym - lh * 0.12, W * 0.24, H * 0.016, 2, ph)
    return doc, _info("funnel", f"{n} Stage Marketing Funnel", ["sales funnel", "marketing funnel", "conversion", f"{n} stages", "lead generation"],
                      n, seq, pal.bg)


def mix4p(rng, W, H, pal):
    seq, ph, _ = _setup(rng, pal, 4)
    names = ["coins", "briefcase", "chat", "globe"]               # price, product, promotion, place
    doc = Doc(W, H, pal.bg)
    cx, cy = W / 2, H / 2
    R = min(W, H) * 0.3
    from . import fonts
    for i in range(4):                                         # four quarters of a ring, slightly apart
        a0 = -math.pi / 2 + i * math.pi / 2 + 0.05
        a1 = a0 + math.pi / 2 - 0.1
        p = arc(cx, cy, R, a0, a1)
        p.L(cx + R * 0.5 * math.cos(a1), cy + R * 0.5 * math.sin(a1))
        arc(cx, cy, R * 0.5, a1, a0, path=p, move=False)
        p.Z()
        col = seq[i]
        doc.add("Steps", Shape(p, fill=col))
        am = (a0 + a1) / 2
        ix, iy = cx + math.cos(am) * R * 0.75, cy + math.sin(am) * R * 0.75
        _icon(doc, names[i], ix, iy, R * 0.26, _light_on(col, pal.bg), col)
        # placeholder text outside each quarter
        tx = cx + math.cos(am) * R * 1.35
        ty = cy + math.sin(am) * R * 1.05
        left = math.cos(am) > 0
        bx = tx if left else tx - W * 0.2
        _bars(doc, bx, ty - H * 0.02, W * 0.2, H * 0.016, 3, ph, "left" if left else "right")
        doc.add("Steps", Shape(circle(tx - (W * 0.015 if left else -W * 0.015), ty - H * 0.045, H * 0.018), fill=col))
    doc.add("Centre", Shape(circle(cx, cy, R * 0.42), fill=shade(pal.bg, -0.06) if pal.bg.upper() != "#FFFFFF" else "#F1F3F6"))
    for g in fonts.text("bebas", "4P", cx, cy, R * 0.32, None, seq[0], keep_case=True)[0]:
        doc.add("Centre", g)
    return doc, _info("mix4p", "Marketing Mix 4P Model", ["marketing mix", "4p", "price product promotion place", "4 options", "strategy"], 4, seq, pal.bg)


def _piece(x, y, s, tabs):
    """A jigsaw piece occupying the square (x, y, s, s); tabs = (top, right, bottom, left), each +1 out, -1 in, 0 flat."""
    k = s * 0.18
    p = Path()
    p.M(x, y)
    def edge(ax, ay, bx, by, t, nx, ny):
        if t == 0:
            p.L(bx, by)
            return
        mx, my = (ax + bx) / 2, (ay + by) / 2
        dx, dy = (bx - ax) / s, (by - ay) / s
        p.L(mx - dx * k * 0.6, my - dy * k * 0.6)
        p.C(mx - dx * k * 0.9 + nx * t * k * 0.2, my - dy * k * 0.9 + ny * t * k * 0.2,
            mx - dx * k * 1.2 + nx * t * k * 1.3, my - dy * k * 1.2 + ny * t * k * 1.3,
            mx + nx * t * k * 1.3, my + ny * t * k * 1.3)
        p.C(mx + dx * k * 1.2 + nx * t * k * 1.3, my + dy * k * 1.2 + ny * t * k * 1.3,
            mx + dx * k * 0.9 + nx * t * k * 0.2, my + dy * k * 0.9 + ny * t * k * 0.2,
            mx + dx * k * 0.6, my + dy * k * 0.6)
        p.L(bx, by)
    t, r, b, l = tabs
    edge(x, y, x + s, y, t, 0, -1)
    edge(x + s, y, x + s, y + s, r, 1, 0)
    edge(x + s, y + s, x, y + s, b, 0, 1)
    edge(x, y + s, x, y, l, -1, 0)
    return p.Z()


def puzzle(rng, W, H, pal):
    layout = rng.choice(["row", "grid"])
    n = 4 if layout == "grid" else items(rng.choice([4, 5, 6]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    gap = 0.0
    if layout == "grid":
        s = min(W, H) * 0.3
        x0, y0 = W * 0.5 - s, H * 0.5 - s
        cells = [(x0, y0, (0, 1, 1, 0)), (x0 + s, y0, (0, 0, -1, -1)), (x0, y0 + s, (-1, -1, 0, 0)), (x0 + s, y0 + s, (1, 0, 0, 1))]
        for i, (x, y, tabs) in enumerate(cells):
            col = seq[i]
            doc.add("Pieces", Shape(_piece(x, y, s, tabs).translate((x - W / 2 + s / 2) * 0.04, (y - H / 2 + s / 2) * 0.04), fill=col))
            _icon(doc, names[i], x + s / 2, y + s / 2, s * 0.32, _light_on(col, pal.bg), col)
            left = x < W / 2
            bx = W * 0.05 if left else W * 0.75
            _bars(doc, bx, y + s * 0.4, W * 0.2, H * 0.016, 3, ph, "right" if left else "left")
    else:
        s = min(W * 0.84 / n, H * 0.34)
        x0 = W / 2 - s * n / 2
        y = H * 0.38 - s / 2
        for i in range(n):
            right = (1 if i % 2 == 0 else -1) if i < n - 1 else 0          # neighbours get opposite tabs, so they interlock
            left = -(1 if (i - 1) % 2 == 0 else -1) if i > 0 else 0
            tabs = (0, right, 0, left)
            col = seq[i]
            x = x0 + i * s
            doc.add("Pieces", Shape(_piece(x, y, s, tabs), fill=col))
            _icon(doc, names[i], x + s / 2, y + s / 2, s * 0.32, _light_on(col, pal.bg), col)
            _bars(doc, x + s * 0.1, H * 0.72, s * 0.8, H * 0.016, 3, ph, "center")
    return doc, _info("puzzle", f"{n} Piece Jigsaw Puzzle", ["puzzle", "jigsaw", "teamwork", f"{n} options", "solution"], n, seq, pal.bg)


def arrow_timeline(rng, W, H, pal):
    n = items(rng.choice([4, 5, 6]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    y = H * 0.5
    th = H * 0.09
    x0, x1 = W * 0.05, W * 0.88
    seg = (x1 - x0) / n
    from . import fonts
    for i in range(n):                                         # chevron segments forming one long arrow
        a, b = x0 + i * seg, x0 + (i + 1) * seg
        tip = th * 0.6
        pts = [(a, y - th / 2), (b, y - th / 2), (b + tip, y), (b, y + th / 2), (a, y + th / 2)] if i < n - 1 else \
              [(a, y - th / 2), (b, y - th / 2), (b, y + th / 2), (a, y + th / 2)]
        if i > 0:
            pts.append((a + tip, y))
        doc.add("Arrow", Shape(polygon(pts), fill=seq[i]))
        mx = (a + b) / 2 + tip * 0.3
        up = i % 2 == 0
        py = y - th * 2.2 if up else y + th * 2.2
        doc.add("Connectors", Shape(polygon([(mx, y + (-1 if up else 1) * th / 2), (mx, py)], closed=False), stroke=seq[i], width=H * 0.004))
        doc.add("Steps", Shape(circle(mx, py, th * 0.75), fill=seq[i]))
        _icon(doc, names[i], mx, py, th * 0.8, _light_on(seq[i], pal.bg), seq[i])
        for g in fonts.text("montserrat_bold", f"{i + 1:02d}", mx, y, th * 0.32, None, _light_on(seq[i], pal.bg), keep_case=True)[0]:
            doc.add("Arrow", g)
        by = py - th * 2.1 if up else py + th * 1.1
        _bars(doc, mx - seg * 0.42, by, seg * 0.84, H * 0.016, 2, ph, "center")
    head = [(x1 - 1, y - th * 1.1), (x1 + th * 1.6, y), (x1 - 1, y + th * 1.1)]
    doc.add("Arrow", Shape(polygon(head), fill=seq[-1]))
    return doc, _info("arrow_timeline", f"{n} Step Arrow Timeline", ["arrow timeline", "roadmap", "milestones", f"{n} steps", "progress"], n, seq, pal.bg)


def target_arrows(rng, W, H, pal):
    """A bullseye seen at an angle with curved arrows sweeping in to the centre (marketing goal / success concept)."""
    seq, ph, names = _setup(rng, pal, 3)
    doc = Doc(W, H, pal.bg)
    from .core import luminance as lum
    dark_bg = lum(pal.bg) < 0.4
    ring = rng.choice(["#F2F2F2", "#FFD166", "#E63946"] if dark_bg else ["#0E3B43", "#1B2A49", "#B71C1C", "#222222"])
    cx, cy = W * 0.33, H * 0.5
    ry = H * 0.4
    rx = ry * rng.uniform(0.62, 1.0)
    nr = rng.choice([3, 4])
    for k in range(nr * 2 + 1):                          # rings alternate, ending on a solid bullseye; nothing stacked twice
        f = 1 - k / (nr * 2 + 1)
        doc.add("Target", Shape(ellipse(cx, cy, rx * f, ry * f), fill=ring if k % 2 == 0 else pal.bg))
    na = rng.choice([1, 3, 3, 4])
    cols = seq if na <= 3 else seq + [rng.choice(pal.colors)]
    upper = rng.random() < 0.7
    for j in range(na):
        ty = cy + (j - (na - 1) / 2) * H * 0.07
        tx = cx + rx * 0.12
        sx = W * rng.uniform(0.8, 0.92)
        sx = W * (0.9 - 0.035 * j)
        sy = H * (0.1 + 0.07 * j) if upper else H * (0.62 + 0.07 * j)
        # quadratic sweep from (sx,sy) to the head at (tx,ty), tapering toward the tail
        mx, my = (tx + sx) / 2 + W * 0.02, ty
        pts = []
        N = 40
        for t in [i / N for i in range(N + 1)]:
            x = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t * t * (tx + W * 0.06)
            y = (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t * t * ty
            pts.append((x, y))
        wmax = H * 0.028
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            a = pts[min(i + 1, N)]; b = pts[max(i - 1, 0)]
            dx, dy = a[0] - b[0], a[1] - b[1]
            L = math.hypot(dx, dy) or 1
            w = wmax * (0.15 + 0.85 * i / N)
            left.append((x - dy / L * w, y + dx / L * w)); right.append((x + dy / L * w, y - dx / L * w))
        col = cols[j % len(cols)]
        doc.add("Arrows", Shape(polygon(left + right[::-1]), fill=col))
        hx = tx + W * 0.06
        doc.add("Arrows", Shape(polygon([(tx - W * 0.012, ty), (hx + W * 0.012, ty - H * 0.05), (hx + W * 0.012, ty + H * 0.05)]), fill=col))
    return doc, _info("target_arrows", "Target with Arrows Marketing Success Concept",
                      ["target", "bullseye", "arrows", "goal", "success", "aim", "marketing strategy", "achievement"], 3, seq, pal.bg)


def step_boxes(rng, W, H, pal):
    """Rounded outline boxes, each with a number disc on top and an arrow out of its right side into the next."""
    n = items(rng.choice([3, 4, 4, 5]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    gap = W * 0.05
    bw = (W * 0.9 - gap * (n - 1)) / n
    bh = min(H * 0.62, bw * 1.5)
    y0 = H * 0.55 - bh / 2
    lw = bw * 0.06
    from . import fonts
    for i in range(n):
        x = W * 0.05 + i * (bw + gap)
        col = seq[i]
        doc.add("Boxes", Shape(rounded_rect(x, y0, bw, bh, bw * 0.14), stroke=col, width=lw))
        r = bw * 0.2
        doc.add("Steps", Shape(circle(x + bw / 2, y0 - r * 0.15, r), fill=col))
        for g in fonts.text("montserrat_bold", str(i + 1), x + bw / 2, y0 - r * 0.15, r * 0.9, None, _light_on(col, pal.bg), keep_case=True)[0]:
            doc.add("Steps", g)
        if i < n - 1:
            ay = y0 + bh * 0.55
            doc.add("Arrows", Shape(polygon([(x + bw, ay), (x + bw + gap * 0.6, ay)], closed=False), stroke=col, width=lw * 0.8))
            doc.add("Arrows", Shape(polygon([(x + bw + gap * 0.55, ay - lw * 1.6), (x + bw + gap * 0.95, ay), (x + bw + gap * 0.55, ay + lw * 1.6)]), fill=col))
        if rng.random() < 0.6:
            _icon(doc, names[i], x + bw / 2, y0 + bh * 0.32, bw * 0.32, col, pal.bg)
            _bars(doc, x + bw * 0.18, y0 + bh * 0.58, bw * 0.64, H * 0.014, 3, ph)
    return doc, _info("step_boxes", f"{n} Steps Boxes Work Progress Template", ["steps", "boxes", "progress", "workflow", "numbered", "template",
                                                                             "marketing communication"], n, seq, pal.bg)


STYLES = {"funnel": "Marketing funnel", "mix4p": "Marketing mix 4P", "puzzle": "Jigsaw puzzle", "arrow_timeline": "Arrow timeline", "target_arrows": "Target with arrows", "step_boxes": "Numbered step boxes"}
GENERATORS = {"funnel": funnel, "mix4p": mix4p, "puzzle": puzzle, "arrow_timeline": arrow_timeline, "target_arrows": target_arrows, "step_boxes": step_boxes}
