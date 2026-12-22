"""More from the Felipe Pantone references (general techniques, not copies of any work):
  fold_fan        - folded paper fans: blades in light and shadow halves, a pleated edge, sometimes a spectrum fan
  hanging_fringe  - hundreds of thin hanging lines whose coloured tips trace an arc, a wave or a slope
  spectrum_totems - tall columns of square pixels stepping through a spectrum, dissolving into the page at both ends"""
import math

from .core import Doc, Shape, polygon, rect, mix, luminance
from .refs7 import _info
from .retro3d import seal
from .spectrum import SPECTRA, _ramp, spec_pick

PAPERS = ["#F6F4F1", "#FFFFFF", "#F1EFEC"]
FAN_COLS = ["#B55FC9", "#8E5BD9", "#E2589B", "#2FB3B0", "#F28C38", "#3C6FE0", "#E8C33A", "#D9465A", "#5AB26E"]


def _vivid(rng):
    from . import params
    name = spec_pick(rng)
    if params.get().spectrum not in SPECTRA and name in ("mono",):
        name = rng.choice(["spectrum", "fire", "holo", "rainbow"])
    return name


def _fan(doc, ax, ay, R, a0, span, n, cols, pleat=0.9, layer="Fans"):
    """One pleated fan: n folds from angle a0 over span, each fold a lit half and a shaded half.
    cols: one colour per fold."""
    for i in range(n):
        t0, t1 = a0 + span * i / n, a0 + span * (i + 1) / n
        tm = (t0 + t1) / 2
        p0 = (ax + math.cos(t0) * R * pleat, ay + math.sin(t0) * R * pleat)
        pm = (ax + math.cos(tm) * R, ay + math.sin(tm) * R)
        p1 = (ax + math.cos(t1) * R * pleat, ay + math.sin(t1) * R * pleat)
        doc.add(layer, Shape(polygon([(ax, ay), p0, pm]), fill=mix(cols[i], "#FFFFFF", 0.16)))
        doc.add(layer, Shape(polygon([(ax, ay), pm, p1]), fill=mix(cols[i], "#000000", 0.18)))


def _fan_cols(rng, n, mode, spec_name, base):
    if mode == "spectrum":
        return _ramp(SPECTRA[spec_name], n)
    if mode == "tone":                                 # one colour, lightening fold by fold
        return [mix(base, "#FFFFFF", 0.5 * i / max(1, n - 1)) for i in range(n)]
    b2 = rng.choice([c for c in FAN_COLS if c != base])  # two colours blending fold by fold
    return [mix(base, b2, i / max(1, n - 1)) for i in range(n)]


def fold_fan(rng, W, H, pal=None):
    dark = rng.random() < 0.3
    bg = "#0B0B0E" if dark else rng.choice(PAPERS)
    doc = Doc(W, H, bg)
    doc.layer("Fans")
    m = min(W, H)
    spec_name = _vivid(rng)
    mode = rng.choice(["spectrum", "spectrum", "tone", "blend"])
    base = rng.choice(FAN_COLS)
    layout = rng.choice(["rosette", "half", "mirror", "row"])
    used = []
    if layout == "rosette":                            # a full pleated disc in the middle
        n = rng.choice([16, 20, 24, 28])
        cols = _fan_cols(rng, n, mode, spec_name, base)
        _fan(doc, W / 2, H / 2, m * 0.44, -math.pi / 2, 2 * math.pi, n, cols, pleat=rng.uniform(0.86, 0.93))
        doc.add("Fans", Shape(_circle(W / 2, H / 2, m * 0.035), fill=bg))
        used = cols
    elif layout == "half":                             # a half disc rising from the bottom edge
        n = rng.choice([12, 14, 16, 18])
        cols = _fan_cols(rng, n, mode, spec_name, base)
        _fan(doc, W / 2, H * 0.92, min(W * 0.46, H * 0.8), math.pi, math.pi, n, cols, pleat=rng.uniform(0.86, 0.93))
        used = cols
    elif layout == "mirror":                           # two fans opening out of the bottom corners, meeting in the middle
        n = rng.choice([8, 10, 12])
        cols = _fan_cols(rng, n, mode, spec_name, base)
        R = math.hypot(W / 2, H) * 0.98
        _fan(doc, 0, H, R, -math.pi / 2, math.pi / 2, n, cols)
        _fan(doc, W, H, R, -math.pi, math.pi / 2, n, cols[::-1])
        used = cols
    elif layout == "row":                              # a row of small half fans, colours stepping along
        k = rng.choice([2, 3, 3])
        n = rng.choice([9, 11, 13])
        R = min(W / k * 0.48, H * 0.62)
        spec = _ramp(SPECTRA[spec_name], k * n)
        for j in range(k):
            cx = W * (j + 0.5) / k
            cols = spec[j * n:(j + 1) * n] if mode == "spectrum" else _fan_cols(rng, n, "tone", spec_name, FAN_COLS[(FAN_COLS.index(base) + j) % len(FAN_COLS)])
            _fan(doc, cx, H * 0.5 + R * 0.5, R, math.pi, math.pi, n, cols)
            used += cols[:1]
    else:                                              # nested fans from one corner, each smaller and a new colour
        corner = rng.choice([(0, H), (W, H)])
        a0 = -math.pi / 2 if corner[0] == 0 else -math.pi
        k = rng.choice([3, 4, 5])
        n = rng.choice([8, 10])
        spec = _ramp(SPECTRA[spec_name], k)
        for j in range(k):
            R = math.hypot(W, H) * (0.95 - 0.8 * j / k)
            colr = spec[j] if mode == "spectrum" else FAN_COLS[(FAN_COLS.index(base) + j) % len(FAN_COLS)]
            _fan(doc, corner[0], corner[1], R, a0, math.pi / 2, n, _fan_cols(rng, n, "tone", spec_name, colr))
            used.append(colr)
    seal(doc, W, H)
    what = {"rosette": "Pleated Rosette", "half": "Half Fan", "mirror": "Mirrored Fans", "row": "Row of Paper Fans", "nested": "Nested Fans"}[layout]
    title = (f"Folded Paper {what}, Pleated Planes in Light and Shadow{', ' + spec_name.title() + ' Spectrum' if mode == 'spectrum' else ''}, "
             f"Geometric Abstract {'Dark ' if dark else ''}Background")
    return doc, _info("fold_fan", "Folded Paper Fans", title, ["Folded Paper Fan Abstract", "Pleated Geometric Planes", "Origami Fan Shapes"],
                      "Pleated paper fans, each fold half in light and half in shadow.",
                      ["folded paper", "fan", "origami", "pleats", "geometric", "triangles", "minimal", "abstract", "paper art",
                       "shadow", "rosette", "modern art"], used[::max(1, len(used) // 4)][:5], bg, element=False, extra={"themed": True, "noun": ""})


def _circle(cx, cy, r, n=48):
    return polygon([(cx + math.cos(2 * math.pi * i / n) * r, cy + math.sin(2 * math.pi * i / n) * r) for i in range(n)])


def hanging_fringe(rng, W, H, pal=None):
    dark = rng.random() < 0.45
    bg = "#0B0B0E" if dark else rng.choice(PAPERS)
    line_col = "#8C8C94" if dark else "#7A7A82"
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    doc.layer("Tips")
    from . import params
    spec_name = spec_pick(rng)
    if params.get().spectrum not in SPECTRA and spec_name in ("mono", "candy", "ice") and not dark:
        spec_name = rng.choice(["spectrum", "fire", "rainbow"])
    ramp = _ramp(SPECTRA[spec_name], 64)
    if not dark:                                       # pale colours vanish on paper
        ramp = [c for c in ramp if luminance(c) < 0.72] or ramp
    else:
        ramp = [c for c in ramp if luminance(c) > 0.12] or ramp
    n = rng.choice([120, 150, 180])
    x0, x1 = W * 0.08, W * 0.92
    step = (x1 - x0) / (n - 1)
    lw = step * 0.3
    L = H * rng.uniform(0.07, 0.11)
    tip = rng.choice(["spectrum", "fade"]) if not dark else "spectrum"
    layout = rng.choice(["circle", "circle", "tiers", "wave"])

    def strand(x, y_from, y_to, col):
        """A line from y_from to y_to whose last L (towards y_to) is coloured."""
        up = y_to < y_from
        a, b = sorted((y_from, y_to))
        if b - a < L * 1.05:                          # too short for a grey part: all tip
            doc.add("Tips", Shape(rect(x, a, lw, b - a), fill=col))
            return
        if not up:
            doc.add("Lines", Shape(rect(x, a, lw, b - L - a + lw * 0.5), fill=line_col))
            t0 = b - L
        else:
            doc.add("Lines", Shape(rect(x, a + L - lw * 0.5, lw, b - a - L + lw * 0.5), fill=line_col))
            t0 = a
        cols = [col] if tip == "spectrum" else [mix(line_col, col, k / 4) for k in (range(1, 5) if not up else range(4, 0, -1))]
        seg = L / len(cols)
        for k, c in enumerate(cols):
            doc.add("Tips", Shape(rect(x, t0 + k * seg, lw, seg * 1.03), fill=c))
    top, bot = H * 0.06, H * 0.94
    if layout == "circle":                             # lines from the top and bottom stop at a circle: a round window
        cx, cy, R = W / 2, H / 2, min(W * 0.3, H * 0.28)
        for i in range(n):
            x = x0 + i * step
            t = i / (n - 1)
            col = ramp[int(t * (len(ramp) - 1))]
            dx = x - cx
            if abs(dx) < R:
                h = math.sqrt(R * R - dx * dx)
                strand(x, top, cy - h, col)
                strand(x, bot, cy + h, ramp[int((1 - t) * (len(ramp) - 1))])
            else:                                      # beside the circle: plain lines top to bottom
                doc.add("Lines", Shape(rect(x, top, lw, bot - top), fill=line_col))
        for y in (top, bot):
            doc.add("Lines", Shape(rect(x0 - step * 2, y - H * 0.012 if y == top else y, x1 - x0 + step * 4, H * 0.012), fill="#C8C8CE" if dark else "#2A2A30"))
    elif layout == "tiers":                            # two or three curtains one under another, each a shallower arc
        k = rng.choice([2, 3])
        sub = [ramp[int(i / (k * 2 - 1) * (len(ramp) - 1))] for i in range(k * 2)]
        for j in range(k):
            yt = top + j * H * 0.26
            depth = H * (0.18 + 0.04 * j)
            bar = "#C8C8CE" if dark else "#2A2A30"
            doc.add("Lines", Shape(rect(x0 - step * 2, yt - H * 0.008, x1 - x0 + step * 4, H * 0.008), fill=bar))
            for i in range(0, n, 2 if j else 1):
                x = x0 + i * step
                t = i / (n - 1)
                yb = yt + L * 1.3 + depth * math.sin(math.pi * t)
                col = mix(sub[2 * j], sub[2 * j + 1], abs(t - 0.5) * 2)
                strand(x, yt, yb, col)
    else:                                              # lines from top and bottom meeting along a wave, tips facing
        ph = rng.uniform(0, 2 * math.pi)
        for i in range(n):
            x = x0 + i * step
            t = i / (n - 1)
            y = H / 2 + H * 0.16 * math.sin(2 * math.pi * t + ph)
            strand(x, top, y - lw * 2, ramp[int(t * (len(ramp) - 1))])
            strand(x, bot, y + lw * 2, ramp[int((1 - t) * (len(ramp) - 1))])
        for y in (top, bot):
            doc.add("Lines", Shape(rect(x0 - step * 2, y - H * 0.012 if y == top else y, x1 - x0 + step * 4, H * 0.012), fill="#C8C8CE" if dark else "#2A2A30"))
    seal(doc, W, H)
    what = {"circle": "a Round Window", "tiers": "Layered Arcs", "wave": "a Wave"}[layout]
    title = (f"Hanging Fringe Lines with {spec_name.title()} Spectrum Tips Forming {what}, Minimal Kinetic Line Art "
             f"{'on Black ' if dark else ''}Abstract Background")
    return doc, _info("hanging_fringe", "Hanging Fringe Lines", title, ["Hanging Line Fringe", "Kinetic Line Curtain", "Minimal Thread Art"],
                      "Hundreds of thin lines whose coloured tips draw a shape across the page.",
                      ["lines", "fringe", "threads", "curtain", "kinetic art", "minimal", "circle", "gradient", "spectrum",
                       "abstract", "modern art", "installation"], ramp[::13], bg, element=False, extra={"themed": True, "noun": ""})


def spectrum_totems(rng, W, H, pal=None):
    dark = rng.random() < 0.45
    bg = "#0B0B0E" if dark else rng.choice(PAPERS)
    doc = Doc(W, H, bg)
    doc.layer("Pixels")
    spec_name = _vivid(rng)
    ramp = _ramp(SPECTRA[spec_name], 32)
    n = rng.choice([5, 7, 9, 11, 13])
    gc = rng.choice([1, 2, 3])                          # gap in cells
    c = H / rng.choice([26, 32, 40])
    wc = max(1, min(10, int((W * 0.78 / c + gc) / n) - gc))   # columns wide enough to fill most of the page
    cells_x = n * wc + (n - 1) * gc
    if cells_x * c > W * 0.9:
        c = W * 0.9 / cells_x
    total_rows = int(H * 0.86 / c)
    x0 = (W - cells_x * c) / 2
    env = rng.choice(["arch", "valley", "wave", "even", "steps"])
    flow = rng.choice([0.08, 0.12, 0.18]) * rng.choice((1, -1))   # how far the colour shifts from column to column
    dissolve = rng.choice([3, 4, 6])
    for k in range(n):
        u = k / max(1, n - 1)
        if env == "arch":
            hf = 0.35 + 0.65 * math.sin(math.pi * u)
        elif env == "valley":
            hf = 1.0 - 0.6 * math.sin(math.pi * u)
        elif env == "wave":
            hf = 0.6 + 0.35 * math.sin(2 * math.pi * u)
        elif env == "steps":
            hf = 0.4 + 0.6 * u
        else:
            hf = 1.0
        rows = max(dissolve * 2 + 3, int(total_rows * hf))
        y0 = (H - rows * c) / 2
        x = x0 + k * (wc + gc) * c
        for j in range(rows):
            edge = min(j, rows - 1 - j)
            if edge < dissolve:                        # the ends break up into scattered pixels
                keep = (edge + 1) / (dissolve + 1)
                cells = [i for i in range(wc) if rng.random() < keep]
            else:
                cells = list(range(wc))
            if not cells:
                continue
            q = (j / rows * 1.4 + k * flow) % 1.0
            col = ramp[int(q * (len(ramp) - 1))]
            # runs of neighbouring cells
            runs, start = [], cells[0]
            for a_, b_ in zip(cells, cells[1:] + [None]):
                if b_ != a_ + 1:
                    runs.append((start, a_))
                    start = b_
            for i0, i1 in runs:
                doc.add("Pixels", Shape(rect(x + i0 * c, y0 + j * c, (i1 - i0 + 1) * c + c * 0.03, c * 1.03), fill=col))
    seal(doc, W, H)
    title = (f"Pixel Spectrum Totems, Columns of Square Pixels in Flowing {spec_name.title()} Colors Dissolving at the Ends, "
             f"Digital Glitch Art {'on Black ' if dark else ''}Abstract Background")
    return doc, _info("spectrum_totems", "Pixel Spectrum Totems", title, ["Pixel Spectrum Columns", "Dissolving Pixel Totems", "Digital Spectrum Bars"],
                      "Columns of square pixels whose spectrum flows from one column to the next, dissolving into the page at both ends.",
                      ["pixel", "pixel art", "spectrum", "gradient", "columns", "glitch", "digital art", "dither", "rainbow",
                       "abstract", "modern art", "colorful"], ramp[::7], bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"fold_fan": "Folded paper fans", "hanging_fringe": "Hanging fringe lines", "spectrum_totems": "Pixel spectrum totems"}
GENERATORS = {k: globals()[k] for k in STYLES}
