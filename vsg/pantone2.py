"""More from the Felipe Pantone references (general techniques, not copies of any work):
  fold_fan        - folded paper fans: blades in light and shadow halves, a pleated edge, sometimes a spectrum fan
  hanging_fringe  - hundreds of thin hanging lines whose coloured tips trace an arc, a wave or a slope
  spectrum_totems - tall columns of square pixels stepping through a spectrum, dissolving into the page at both ends"""
import math

from .core import Doc, Shape, polygon, rect, mix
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


def fold_fan(rng, W, H, pal=None):
    dark = rng.random() < 0.25
    bg = "#0B0B0E" if dark else rng.choice(PAPERS)
    doc = Doc(W, H, bg)
    doc.layer("Fans")
    m = max(W, H)
    n_fans = rng.choice([1, 2, 2, 3])
    spec_name = _vivid(rng)
    used = []
    anchors = rng.sample([(0, H), (W, H), (0, 0), (W, 0), (W * 0.5, H), (W * rng.uniform(0.3, 0.7), H * 1.02)], n_fans)
    for f, (ax, ay) in enumerate(anchors):
        # aim the fan into the page
        to_c = math.atan2(H * 0.5 - ay, W * 0.5 - ax)
        span = math.radians(rng.uniform(45, 110))
        a0 = to_c - span / 2 + math.radians(rng.uniform(-20, 20))
        n = rng.randint(5, 11)
        R = m * rng.uniform(0.55, 1.3)
        pleat = rng.uniform(0.86, 0.95)               # the edge zigzags in at each fold
        spectral = rng.random() < 0.35
        base = rng.choice([c for c in FAN_COLS if c not in used] or FAN_COLS)
        used.append(base)
        ramp = _ramp(SPECTRA[spec_name], n * 2) if spectral else None
        for i in range(n):
            t0, t1 = a0 + span * i / n, a0 + span * (i + 1) / n
            tm = (t0 + t1) / 2
            p0 = (ax + math.cos(t0) * R * pleat, ay + math.sin(t0) * R * pleat)
            pm = (ax + math.cos(tm) * R, ay + math.sin(tm) * R)
            p1 = (ax + math.cos(t1) * R * pleat, ay + math.sin(t1) * R * pleat)
            if spectral:
                c_lit, c_shade = ramp[2 * i], mix(ramp[2 * i + 1], "#000000", 0.18)
            else:
                g = i / max(1, n - 1)                  # the fan grows lighter towards one side
                tone = mix(base, "#FFFFFF", 0.45 * g) if not dark else mix(base, "#000000", 0.4 * (1 - g))
                c_lit, c_shade = mix(tone, "#FFFFFF", 0.18), mix(tone, "#000000", 0.16)
            doc.add("Fans", Shape(polygon([(ax, ay), p0, pm]), fill=c_lit))
            doc.add("Fans", Shape(polygon([(ax, ay), pm, p1]), fill=c_shade))
        if rng.random() < 0.5:                         # a thin shadow under the pleated edge
            pts = []
            for i in range(n + 1):
                t = a0 + span * i / n
                pts.append((ax + math.cos(t) * R * pleat, ay + math.sin(t) * R * pleat))
                if i < n:
                    tm = a0 + span * (i + 0.5) / n
                    pts.append((ax + math.cos(tm) * R, ay + math.sin(tm) * R))
            sh = [(x + m * 0.006, y + m * 0.008) for x, y in pts]
            doc.layers[0][1].insert(len(doc.layers[0][1]) - 2 * n,
                                    Shape(polygon([(ax, ay)] + sh), fill=mix(bg, "#000000", 0.12 if not dark else 0.0)))
    seal(doc, W, H)
    title = ("Folded Paper Fans, Pleated Triangular Planes in Light and Shadow, Minimal Geometric Abstract "
             f"{'Dark ' if dark else ''}Background")
    return doc, _info("fold_fan", "Folded Paper Fans", title, ["Folded Paper Fan Abstract", "Pleated Geometric Planes", "Origami Fan Shapes"],
                      "Folded paper fans opening from the edges of the page, each fold half in light and half in shadow.",
                      ["folded paper", "fan", "origami", "pleats", "geometric", "triangles", "minimal", "abstract", "paper art",
                       "shadow", "planes", "modern art"], used[:4], bg, element=False, extra={"themed": True, "noun": ""})


def hanging_fringe(rng, W, H, pal=None):
    dark = rng.random() < 0.4
    bg = "#0B0B0E" if dark else rng.choice(PAPERS)
    line_col = "#9A9AA2" if dark else "#6A6A72"
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    doc.layer("Tips")
    n = rng.choice([140, 180, 220, 260])
    x0, x1 = W * rng.uniform(0.04, 0.12), W * rng.uniform(0.88, 0.96)
    step = (x1 - x0) / (n - 1)
    lw = step * rng.uniform(0.22, 0.34)
    shape = rng.choice(["arc", "arc", "wave", "slope", "vee", "double"])
    top = H * rng.uniform(0.0, 0.08)
    tip_mode = rng.choice(["gold", "spectrum", "spectrum", "fade"])
    spec_name = _vivid(rng)
    ramp = _ramp(SPECTRA[spec_name], 48)
    gold = rng.choice(["#E8B321", "#F2C230", "#E5A623", "#F25F3A", "#2FB3B0"])
    L = H * rng.uniform(0.12, 0.26)
    ph = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        t = i / (n - 1)
        if shape == "arc":
            y = H * (0.42 + 0.42 * math.sin(math.pi * t))
        elif shape == "wave":
            y = H * (0.58 + 0.22 * math.sin(2 * math.pi * t * rng.choice([1]) + ph))
        elif shape == "slope":
            y = H * (0.35 + 0.55 * t)
        elif shape == "vee":
            y = H * (0.9 - 0.55 * abs(t - 0.5) * 2)
        else:
            y = H * (0.5 + 0.38 * abs(math.sin(2 * math.pi * t)))
        y = min(y, H * 0.96)
        x = x0 + i * step - lw / 2
        doc.add("Lines", Shape(rect(x, top, lw, y - L - top + lw), fill=line_col))
        if tip_mode == "gold":
            cols = [gold]
        elif tip_mode == "spectrum":
            cols = [ramp[int(t * (len(ramp) - 1))]]
        else:                                          # each tip a short stepped fade from the line colour to a spectrum colour
            c = ramp[int(t * (len(ramp) - 1))]
            cols = [mix(line_col, c, k / 4) for k in range(1, 5)]
        seg = L / len(cols)
        for k, c in enumerate(cols):
            doc.add("Tips", Shape(rect(x, y - L + k * seg, lw, seg * 1.02), fill=c))
    if rng.random() < 0.5:                             # a rod along the top
        doc.add("Lines", Shape(rect(x0 - step * 2, top - H * 0.008, x1 - x0 + step * 4, H * 0.012), fill="#2A2A30" if not dark else "#C8C8CE"))
    seal(doc, W, H)
    tip = {"gold": "Golden", "spectrum": "Spectrum", "fade": "Gradient"}[tip_mode]
    title = (f"Hanging Fringe Lines with {tip} Tips Tracing a {shape.title() if shape != 'vee' else 'V'} Curve, Minimal Kinetic Line Art "
             f"{'on Black ' if dark else ''}Abstract Background")
    return doc, _info("hanging_fringe", "Hanging Fringe Lines", title, ["Hanging Line Fringe", "Kinetic Line Curtain", "Minimal Thread Art"],
                      "Hundreds of thin hanging lines whose coloured tips trace a curve across the page.",
                      ["lines", "fringe", "threads", "curtain", "kinetic art", "minimal", "curve", "gradient", "spectrum",
                       "abstract", "modern art", "installation"], [gold] + ramp[::12], bg, element=False, extra={"themed": True, "noun": ""})


def spectrum_totems(rng, W, H, pal=None):
    dark = rng.random() < 0.4
    bg = "#0B0B0E" if dark else rng.choice(PAPERS)
    doc = Doc(W, H, bg)
    doc.layer("Pixels")
    spec_name = _vivid(rng)
    stops = SPECTRA[spec_name]
    ramp = _ramp(stops, 28)
    n = rng.randint(3, 7)
    widths = [rng.randint(3, 7) for _ in range(n)]
    gcells = rng.choice([2, 3, 4, 6])
    cells = sum(widths) + gcells * (n - 1)
    c = min(W * rng.uniform(0.55, 0.82) / cells, H / 34)
    gap = gcells * c
    total = sum(widths) * c + gap * (n - 1)
    x = (W - total) / 2
    for k in range(n):
        wcells = widths[k]
        h_cells = int(H / c * rng.uniform(0.6, 0.95))
        y0 = (H - h_cells * c) / 2 + rng.uniform(-0.08, 0.08) * H
        phase = rng.uniform(0, 1)
        drift = rng.uniform(0.3, 1.0)
        amp = rng.choice([0, 0, 1])
        rev = rng.random() < 0.5
        for j in range(h_cells):
            t = j / max(1, h_cells - 1)
            off = round(amp * math.sin(t * math.pi * drift * 2 + phase * 6))   # the column jogs left and right a cell at a time
            edge = min(t, 1 - t)                       # dissolve at both ends
            keep = min(1.0, edge / 0.14)
            run = []
            for i in range(wcells):
                if rng.random() > keep:
                    run.append(None)
                    continue
                q = ((t if not rev else 1 - t) * 1.6 + phase + i * 0.02) % 1.0
                col = ramp[int(q * (len(ramp) - 1))]
                if keep < 1:
                    col = mix(col, bg, (1 - keep) * 0.55)
                run.append(col)
            i = 0
            while i < wcells:                           # merge same-coloured neighbours into one rectangle
                if run[i] is None:
                    i += 1
                    continue
                j2 = i
                while j2 + 1 < wcells and run[j2 + 1] == run[i]:
                    j2 += 1
                yy = y0 + j * c
                if 0 <= yy < H:
                    doc.add("Pixels", Shape(rect(x + (i + off) * c, yy, (j2 - i + 1) * c + c * 0.03, c * 1.03), fill=run[i]))
                i = j2 + 1
        x += wcells * c + gap
    seal(doc, W, H)
    title = (f"Pixel Spectrum Totems, Tall Columns of Square Pixels Stepping Through {spec_name.title()} Colors and Dissolving at the Ends, "
             f"Digital Glitch Art {'on Black ' if dark else ''}Abstract Background")
    return doc, _info("spectrum_totems", "Pixel Spectrum Totems", title, ["Pixel Spectrum Columns", "Dissolving Pixel Totems", "Digital Spectrum Bars"],
                      "Tall columns of square pixels stepping through a spectrum, dissolving into the page at both ends.",
                      ["pixel", "pixel art", "spectrum", "gradient", "columns", "glitch", "digital art", "dither", "rainbow",
                       "abstract", "modern art", "colorful"], stops[1:6], bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"fold_fan": "Folded paper fans", "hanging_fringe": "Hanging fringe lines", "spectrum_totems": "Pixel spectrum totems"}
GENERATORS = {k: globals()[k] for k in STYLES}
