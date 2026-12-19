"""Pop graffiti figures: chunky, faceless dancing people drawn with a heavy black outline in flat bright colour,
with short action marks round them - the bold street-art doodle look of 1980s pop art and subway chalk drawings.
Generic: no artist's own figures, symbols or name, no text. Built on the people engine (people.py) with one flat
colour per figure, no hair, no clothes detail and no shading."""
import math

from . import people as P
from .core import Doc, Shape, polygon, rect, circle, smooth_closed, smooth_open, mix, luminance

STYLES = {
    "stack": "Figures climbing on each other",
    "doodle": "Outline figures in a doodle-filled poster",
    "tower": "One figure lifting another",
    "hug": "Two figures hugging",
    "dance": "Dancing crowd",
    "solo": "One big figure",
    "heart": "Two figures and a heart",
    "line_up": "A row of cheering figures",
    "duo": "Two figures high five",
    "crowd": "All-over crowd of busy figures",
}

PALETTES = [["#E63946", "#F4C20D", "#1D70B8", "#2BA84A", "#F28C28", "#E85AA8"],
            ["#FF3B30", "#FFCC00", "#007AFF", "#34C759", "#AF52DE"],
            ["#D7263D", "#F46036", "#2E294E", "#1B998B", "#C5D86D"],
            ["#EF476F", "#FFD166", "#06D6A0", "#118AB2", "#073B4C"]]

SUBJECTS = {
    "stack": ("Pop Art Doodle People Climbing On Each Other", ["teamwork", "acrobats", "support", "community", "together"]),
    "doodle": ("Doodle Art Poster With Outline Figures And Hand Drawn Patterns",
               ["doodle art", "hand drawn", "pattern", "poster", "abstract"]),
    "tower": ("Pop Art Doodle Figure Lifting Another Above Its Head", ["support", "teamwork", "strength", "together", "help"]),
    "hug": ("Pop Art Doodle People Hugging With Action Lines", ["hug", "love", "friendship", "embrace", "together"]),
    "dance": ("Pop Art Doodle People Dancing With Action Lines", ["dancing people", "party", "celebration", "crowd", "happy"]),
    "solo": ("Pop Art Doodle Figure Jumping With Action Lines", ["jumping", "energy", "happy person", "joy", "movement"]),
    "heart": ("Pop Art Doodle People Holding A Big Heart", ["love", "heart", "couple", "valentine", "friendship"]),
    "line_up": ("Pop Art Doodle People Cheering In A Row", ["crowd", "cheering", "community", "unity", "teamwork"]),
    "duo": ("Pop Art Doodle People Giving A High Five", ["high five", "friends", "teamwork", "success", "together"]),
    "crowd": ("Pop Art Doodle Crowd Of Busy Dancing People All Over", ["crowd", "busy", "party", "community", "dancing people"]),
}


def _info(style, colors, bg):
    title, tags = SUBJECTS[style]
    return {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
            "tags": tags + ["pop art", "doodle", "street art", "graffiti style", "bold outline", "figures", "people",
                            "vector illustration", "fun", "retro 80s", "flat colour", "abstract people"],
            "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 8,
            "ss_categories": ["Abstract", "People"]}


class _Kit:
    def __init__(self, rng, H):
        self.cols = list(rng.choice(PALETTES))
        rng.shuffle(self.cols)
        r = rng.random()
        if r < 0.45:
            self.bg = "#FFFFFF"
            self.fig = self.cols[:]
        elif r < 0.8:                                   # a bold colour ground with figures in the other colours
            self.bg = self.cols[0]
            self.fig = [c for c in self.cols[1:] if abs(luminance(c) - luminance(self.bg)) > 0.08] or ["#FFFFFF"]
        else:                                           # white figures on a colour ground
            self.bg = self.cols[0]
            self.fig = ["#FFFFFF"]
        self.ink = "#111111"
        self.u = H * 0.7 / 100

    def look(self, rng, col=None):
        c = col or rng.choice(self.fig)
        lk = P.random_look(rng, [c], "color")
        for key in ("skin", "c_top", "c_inner", "c_bottom", "shoes", "hair"):
            lk[key] = c
        lk.update(hair_style="bald", face="none", hat="none", bag="none", pattern="none", beard=False, top="sweater",
                  bottom="pants", sleeves="long", outline="clean", noshade=True, lw_scale=3.4, ink=self.ink,
                  noedges=True, shoe_kind="loafers", arch="chunky", back=lambda q: q)
        return lk


def _new(rng, W, H):
    k = _Kit(rng, H)
    doc = Doc(W, H, k.bg)
    for name in ("Background", "Marks", "Figures", "Front"):
        doc.layer(name)
    return doc, k


def _marks(doc, k, rng, figs, density=0.6):
    """Vibration marks round each figure, the signature of the style: little groups of two or three short thick
    strokes standing straight out from the outline, all the way round (thicker round the head and hands, sparser
    round the legs), never landing on another figure."""
    if isinstance(figs, dict):
        figs = [figs]
    allsil = [r for J in figs for r in J.get("_sil", [])]
    col = k.ink if luminance(k.bg) > 0.3 else "#FFFFFF"
    for J in figs:
        u = J["_u"]
        hip_y = J["hip"][1]
        for ring in J.get("_sil", []):
            if P._signed_area(ring) <= 0:
                continue
            # walk the outline in even steps
            pts = ring + [ring[0]]
            seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
            total = sum(seg)
            step = 11 * u
            t, idx, acc = rng.uniform(0, step), 0, 0.0
            skip = False
            while t < total:
                while idx < len(seg) - 1 and acc + seg[idx] < t:
                    acc += seg[idx]
                    idx += 1
                a, b = pts[idx], pts[idx + 1]
                f = (t - acc) / max(1e-9, seg[idx])
                px_, py_ = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                tx, ty = (b[0] - a[0]) / max(1e-9, seg[idx]), (b[1] - a[1]) / max(1e-9, seg[idx])
                t += step
                if skip:
                    skip = False
                    continue
                p_here = density * (0.45 if py_ > hip_y + 8 * u else 1.0)
                if rng.random() > p_here:
                    continue
                nx, ny = -ty, tx
                if P._inside_rings((px_ + nx * 1.5 * u, py_ + ny * 1.5 * u), allsil):
                    nx, ny = -nx, -ny
                if P._inside_rings((px_ + nx * 1.5 * u, py_ + ny * 1.5 * u), allsil):
                    continue                             # a crease between two figures
                n_ = rng.choice([2, 3, 3])
                strokes = []
                ok = True
                for m in range(n_):
                    o = (m - (n_ - 1) / 2) * 2.6 * u
                    bx, by = px_ + nx * 3.6 * u + tx * o, py_ + ny * 3.6 * u + ty * o
                    ln = rng.uniform(4.0, 5.5) * u
                    ex, ey = bx + nx * ln + tx * o * 0.25, by + ny * ln + ty * o * 0.25
                    if P._inside_rings((ex, ey), allsil) or P._inside_rings((bx, by), allsil):
                        ok = False
                        break
                    if not (0 < ex < doc.width and 0 < ey < doc.height):
                        ok = False
                        break
                    strokes.append([(bx, by), (ex, ey)])
                if not ok:
                    continue
                for st_ in strokes:
                    doc.add("Marks", Shape(polygon(st_, closed=False), stroke=col, width=1.7 * u, cap="round"))
                skip = True
        # motion arcs: two or three curved strokes like ripples off moving hands and feet, and over the head
        ends = [(J[sd + "_hand"], J[sd + "_el"]) for sd in ("f", "b")]
        ends += [(J[sd + "_an"], J[sd + "_kn"]) for sd in ("f", "b") if J[sd + "_an"][1] < J["_anchors"]["ground"][1] - 6 * u]
        ends.append((J["head"], J["hip"]))
        for end, base in ends:
            if rng.random() > density * 0.6:
                continue
            dx, dy = end[0] - base[0], end[1] - base[1]
            L_ = math.hypot(dx, dy) or 1.0
            a0 = math.atan2(dy, dx) + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0)   # off to one side of the movement
            r0 = (J.get("_hr", 6 * u) if end is J["head"] else 4.7 * u) + 4.0 * u
            arcs = []
            ok = True
            for m in range(rng.choice([2, 3])):
                rr = r0 + m * 2.9 * u
                pts_ = [(end[0] + math.cos(a0 + t) * rr, end[1] + math.sin(a0 + t) * rr) for t in [(-0.45 + 0.9 * j / 8) for j in range(9)]]
                if any(P._inside_rings(q, allsil) or not (0 < q[0] < doc.width and 0 < q[1] < doc.height) for q in pts_[::2]):
                    ok = False
                    break
                arcs.append(pts_)
            if ok:
                for a_ in arcs:
                    doc.add("Marks", Shape(smooth_open(a_), stroke=col, width=1.7 * u, cap="round"))

def _strokes(lines, arc=0.25):
    """Fat round-ended strokes along polylines (pyclipper offset of open paths): smooth limbs with round joints."""
    import pyclipper as pc
    SC = 100.0
    out = []
    for pts, rr in lines:
        o = pc.PyclipperOffset(arc_tolerance=arc * SC)
        if len(pts) == 1:
            pts = [pts[0], (pts[0][0] + 0.01, pts[0][1])]
        o.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pc.JT_ROUND, pc.ET_OPENROUND)
        out += [[(x / SC, y / SC) for x, y in q] for q in o.Execute(rr * SC)]
    return out


def _fig(doc, k, rng, x, gy, pose, d, col=None, reach=None, scale=1.0, rot=0.0, at=None):
    """One chunky figure: the skeleton from the people engine, drawn as a single smooth silhouette - a round head,
    a short neck, an oval body and thick round-ended limbs, no hands, feet or clothes - in one flat colour with a
    heavy black line. The pieces are fat strokes merged and then rounded off, so joints, armpits and the crotch
    curve smoothly instead of notching."""
    col = col or rng.choice(k.fig)
    J = P.skeleton(P.POSES[pose], x, gy, k.u * 100 * scale, d, "chunky", reach)
    u = J["_u"]
    if rot or at:                                    # turn the whole figure (someone held up flying) about its middle
        c0 = _toward(J["shoulder"], J["hip"], 0.5)
        tx, ty = at if at else c0
        ca, sa = math.cos(rot), math.sin(rot)
        for key, v in list(J.items()):
            if not key.startswith("_") and isinstance(v, tuple) and len(v) == 2 and all(isinstance(q, (int, float)) for q in v):
                dx, dy = v[0] - c0[0], v[1] - c0[1]
                J[key] = (tx + dx * ca - dy * sa, ty + dx * sa + dy * ca)
    Dm = J["_dims"]
    lr = 4.7 * u                                     # limb radius: thick, as wide as the neck
    nk, sh, hp, hd = J["neck"], J["shoulder"], J["hip"], J["head"]
    hr = Dm["head_r"] * u * 1.05
    body_top = _toward(sh, hp, 0.08)
    hd = _toward(hd, sh, 0.06)                         # the head sits low on a short thick neck
    lines = [([hd], hr), ([hd, sh], 4.9 * u), ([body_top, _toward(sh, hp, 0.45)], 9.6 * u),
             ([_toward(sh, hp, 0.4), _toward(sh, hp, 0.9)], 8.4 * u)]
    for side in ("b", "f"):
        lines.append(([_toward(sh, J[side + "_sh"], 0.6), J[side + "_el"], J[side + "_hand"]], lr))
        lines.append(([_toward(hp, J[side + "_hp"], 0.5), J[side + "_kn"], J[side + "_an"]], lr * 1.12))
        lines.append(([J[side + "_an"], _toward(J[side + "_an"], J[side + "_toe"], 0.75)], lr * 1.05))   # a rounded foot
    rings = _strokes(lines)
    rings = [r if P._signed_area(r) > 0 else r[::-1] for r in rings]
    sil = P._clip(rings, [], "or")
    g = 1.6 * u                                      # round off the inner corners (armpits, crotch, neck)
    sil = P._offset(P._offset(sil, g), -g) or sil
    # one solid silhouette: fill the little holes left where a limb crosses the body
    outer = [r for r in sil if P._signed_area(r) > 0]
    holes = [r for r in sil if P._signed_area(r) <= 0 and abs(P._signed_area(r)) > 260 * u * u]
    sil = outer + holes
    doc.add("Figures", Shape(P._rings_path(sil), fill=col, stroke=k.ink, width=2.6 * u, join="round"))
    J["_anchors"] = dict(head_top=(hd[0], hd[1] - hr), ground=(x, gy))
    J["head"] = hd
    J["_hr"] = hr
    J["_sil"] = sil
    return J


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _toward(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _ground(doc, k, gy, W):
    return
    doc.add("Background", Shape(rect(0, gy - 0.5, W, doc.height - gy + 1), fill=mix(k.bg, "#000000", 0.12)))


def dance(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    n = rng.randint(3, 4)
    figs = []
    poses = ["pop_bounce", "pop_shimmy", "pop_kick", "pop_step", "pop_jump", "pop_bounce", "dance", "pop_shimmy"]
    rng.shuffle(poses)
    for i in range(n):
        x = W * (0.12 + 0.76 * (i + 0.5) / n)
        figs.append(_fig(doc, k, rng, x, gy, poses[i], 1 if i % 2 == 0 else -1, col=k.fig[i % len(k.fig)], scale=1.0))
    _marks(doc, k, rng, figs, density=0.55)
    _finish(doc, k, rng)
    return doc, _info("dance", k.cols, k.bg)


def solo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.92
    _ground(doc, k, gy, W)
    J = _fig(doc, k, rng, W * 0.5, gy, rng.choice(["pop_jump", "pop_kick", "pop_bounce", "leap"]), rng.choice((1, -1)),
             scale=1.15)
    _marks(doc, k, rng, J, density=0.75)
    _finish(doc, k, rng)
    return doc, _info("solo", k.cols, k.bg)


def _heart_path(cx, cy, r):
    pts = []
    for i in range(48):
        t = math.tau * i / 48
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    return polygon(pts + [pts[0]])


def heart(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    hc = [c for c in k.cols if c != k.bg]
    hx, hy, hr = W * 0.5, H * 0.38, H * 0.2
    doc.add("Front", Shape(_heart_path(hx, hy, hr), fill=hc[0] if hc[0] not in k.fig[:1] else hc[-1], stroke=k.ink, width=k.u * 2.2,
                           join="round"))
    a = _fig(doc, k, rng, hx - hr * 1.6, gy, "stand", 1, col=k.fig[0], reach={"f": (hx - hr * 0.95, hy - hr * 0.1), "b": (hx - hr * 0.8, hy + hr * 0.45)})
    b = _fig(doc, k, rng, hx + hr * 1.6, gy, "stand", -1, col=k.fig[1 % len(k.fig)], reach={"f": (hx + hr * 0.95, hy - hr * 0.1), "b": (hx + hr * 0.8, hy + hr * 0.45)})
    _marks(doc, k, rng, [a, b], density=0.35)
    for i in range(10):                              # marks round the heart
        ang = math.tau * i / 10 - math.pi / 2
        r0, r1 = hr * 1.25, hr * 1.5
        doc.add("Marks", Shape(polygon([(hx + math.cos(ang) * r0, hy + math.sin(ang) * r0 * 0.95),
                                        (hx + math.cos(ang) * r1, hy + math.sin(ang) * r1 * 0.95)], closed=False),
                               stroke=k.ink if luminance(k.bg) > 0.3 else "#FFFFFF", width=k.u * 1.6, cap="round"))
    _finish(doc, k, rng)
    return doc, _info("heart", k.cols, k.bg)


def line_up(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.94
    _ground(doc, k, gy, W)
    n = rng.randint(4, 5)
    figs = []
    for i in range(n):
        x = W * (0.08 + 0.84 * (i + 0.5) / n)
        figs.append(_fig(doc, k, rng, x, gy, rng.choice(["pop_bounce", "pop_lift", "pop_bounce", "celebrate"]), 1 if i % 2 else -1,
                         col=k.fig[i % len(k.fig)], scale=0.85))
    _marks(doc, k, rng, figs, density=0.4)
    _finish(doc, k, rng)
    return doc, _info("line_up", k.cols, k.bg)


def duo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    # a high five: the two stand well apart, so their heads never clash, and lean in with one hand up high
    mx = W * 0.5
    sp = k.u * rng.uniform(27, 32)
    a = _fig(doc, k, rng, mx - sp, gy, rng.choice(["pop_step", "stand"]), 1, col=k.fig[0], reach={"f": (mx - k.u * 1.5, gy - k.u * 92), "stay": True})
    b = _fig(doc, k, rng, mx + sp, gy, rng.choice(["pop_step", "stand"]), -1, col=k.fig[1 % len(k.fig)], reach={"f": (mx + k.u * 1.5, gy - k.u * 92), "stay": True})
    my = min(a["f_hand"][1], b["f_hand"][1]) - k.u * 3
    _marks(doc, k, rng, [a, b], density=0.4)
    for i in range(7):                               # a burst where the hands meet
        ang = -math.pi / 2 + (i - 3) * 0.42
        r0, r1 = 7 * k.u, 13 * k.u
        doc.add("Marks", Shape(polygon([(mx + math.cos(ang) * r0, my + math.sin(ang) * r0), (mx + math.cos(ang) * r1, my + math.sin(ang) * r1)],
                                       closed=False), stroke=k.ink if luminance(k.bg) > 0.3 else "#FFFFFF", width=k.u * 1.6, cap="round"))
    _finish(doc, k, rng)
    return doc, _info("duo", k.cols, k.bg)


def tower(rng, W, H, pal=None):
    """A figure holding another up above its head; marks round both."""
    doc, k = _new(rng, W, H)
    gy = H * 0.97
    d = rng.choice((1, -1))
    a = _fig(doc, k, rng, W * 0.5, gy, "pop_lift", d, col=k.fig[0], scale=0.98)
    hx = (a["f_hand"][0] + a["b_hand"][0]) / 2
    hy = min(a["f_hand"][1], a["b_hand"][1]) - a["_u"] * 14
    # the one held up flies flat across the lifter's hands, arms out ahead
    b = _fig(doc, k, rng, hx, hy, rng.choice(["pop_kick", "leap", "pop_jump"]), 1, col=k.fig[1 % len(k.fig)], scale=0.86,
             rot=-d * math.pi / 2 * rng.uniform(0.85, 1.0), at=(hx, hy))
    _marks(doc, k, rng, [a, b], density=0.55)
    _finish(doc, k, rng)
    return doc, _info("tower", k.cols, k.bg)


def hug(rng, W, H, pal=None):
    """Two figures in a hug, arms round each other."""
    doc, k = _new(rng, W, H)
    gy = H * 0.92
    cx = W * 0.5
    sc = 1.15
    u = k.u * sc
    # the one behind is drawn first; the one in front wraps both arms round its back, across its body
    b = _fig(doc, k, rng, cx + 10 * u, gy, "stand", -1, col=k.fig[1 % len(k.fig)], reach={"f": (cx - 6 * u, gy - 50 * u), "stay": True}, scale=sc)
    a = _fig(doc, k, rng, cx - 10 * u, gy, "stand", 1, col=k.fig[0],
             reach={"f": (cx + 19 * u, gy - 62 * u), "b": (cx + 17 * u, gy - 50 * u), "stay": True}, scale=sc)
    _marks(doc, k, rng, [a, b], density=0.5)
    hx, hy = cx, gy - 98 * u
    doc.add("Front", Shape(_heart_path(hx, hy, 7 * u), fill=[c for c in k.cols if c != k.bg][-1], stroke=k.ink, width=2.0 * u, join="round"))
    _finish(doc, k, rng)
    return doc, _info("hug", k.cols, k.bg)


def _fit(doc, margin=0.05, floor=0.0):
    """Scale and centre everything (but the background) so the whole picture sits inside the frame with a margin.
    floor: the share of the height kept at the bottom for a floor band; the figures then stand right on it."""
    boxes = [sh.bbox() for name, shapes in doc.layers if name != "Background" for sh in shapes]
    if not boxes:
        return
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    W, H = doc.width, doc.height
    room_h = H * (1 - 2 * margin - floor)
    s = min(1.6, W * (1 - 2 * margin) / max(1e-6, x1 - x0), room_h / max(1e-6, y1 - y0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dx = W / 2 - cx
    if floor:                                        # bottom of the figures (not the marks) on the floor's top edge
        fb = [sh.bbox() for name, shapes in doc.layers if name == "Figures" for sh in shapes]
        fy1 = max(b[3] for b in fb) if fb else y1
        top = H * (1 - floor)
        dy = top + 1.5 - (cy + (fy1 - cy) * s)
    else:
        dy = H / 2 - cy
    for i, (name, shapes) in enumerate(doc.layers):
        if name == "Background":
            continue
        for j, sh in enumerate(shapes):
            shapes[j] = Shape(sh.path.scale(s, cx, cy).translate(dx, dy), sh.fill, sh.stroke, sh.width * s, sh.cap, sh.join,
                              sh.evenodd)


def _floor(doc, k, rng, frac):
    """A floor band in a contrasting colour, scattered with little black dots."""
    W, H = doc.width, doc.height
    y0 = H * (1 - frac)
    fc = rng.choice(["#7B5BC4", "#5B4FCF", "#3A86D8", "#2BA84A", "#E85AA8"] if luminance(k.bg) > 0.3 else ["#FFD23F", "#FFFFFF"])
    if abs(luminance(fc) - luminance(k.bg)) < 0.08:
        fc = mix(fc, "#000000", 0.3)
    doc.add("Background", Shape(rect(0, y0, W, H - y0 + 1), fill=fc))
    step = H * 0.035
    y = y0 + step * 0.6
    row = 0
    while y < H:
        x = (step * 0.5 if row % 2 else 0) + rng.uniform(0, step * 0.3)
        while x < W:
            w_ = step * rng.uniform(0.28, 0.4)
            doc.add("Background", Shape(polygon([(x, y), (x + w_, y + rng.uniform(-0.5, 0.5)), (x + w_, y + w_ * 0.8), (x, y + w_ * 0.8)]),
                                        fill="#111111"))
            x += step * rng.uniform(0.85, 1.15)
        y += step * 0.8
        row += 1


def _frame(doc, k, rng):
    """A poster frame: a thick black line and a colour band just inside it."""
    W, H = doc.width, doc.height
    m = min(W, H) * 0.035
    band = [c for c in k.cols if c != k.bg]
    doc.add("Front", Shape(rect(m * 0.5, m * 0.5, W - m, H - m), stroke=rng.choice(band), width=m))
    doc.add("Front", Shape(rect(m * 1.05, m * 1.05, W - m * 2.1, H - m * 2.1), stroke="#111111", width=m * 0.28))
    doc.add("Front", Shape(rect(m * 0.08, m * 0.08, W - m * 0.16, H - m * 0.16), stroke="#111111", width=m * 0.16))


def _finish(doc, k, rng, floor_ok=True):
    """Fit the picture, and sometimes stand it on a dotted floor and put it in a poster frame."""
    fl = 0.16 if (floor_ok and rng.random() < 0.45) else 0.0
    framed = rng.random() < 0.35
    _fit(doc, margin=0.08 if framed else 0.05, floor=fl)
    if fl:
        _floor(doc, k, rng, fl)
    if framed:
        _frame(doc, k, rng)


def stack(rng, W, H, pal=None):
    """Figures climbing on one another in a crooked column (or two), each crouched on the back of the one below."""
    doc, k = _new(rng, W, H)
    gy = H * 0.95
    cols_n = rng.choice([2, 2, 3])
    figs = []
    for c_ in range(cols_n):
        x = W * (0.2 + 0.6 * (c_ + 0.5) / cols_n)
        y = gy
        n = rng.randint(3, 4)
        for i in range(n):
            d = 1 if (i + c_) % 2 == 0 else -1
            pose = rng.choice(["pop_bounce", "pop_step", "pop_shimmy", "pop_kick"]) if i < n - 1 else rng.choice(["pop_bounce", "celebrate", "pop_jump"])
            J = _fig(doc, k, rng, x, y, pose, d, col=k.fig[(i + c_ * 2) % len(k.fig)], scale=0.62, rot=rng.uniform(-0.18, 0.18))
            figs.append(J)
            y = J["shoulder"][1] + J["_u"] * 6                    # the next one crouches on this one's back
            x += d * J["_u"] * rng.uniform(10, 16)                # a zigzag climb, not a straight pole
    _marks(doc, k, rng, figs, density=0.45)
    _finish(doc, k, rng, floor_ok=False)
    return doc, _info("stack", k.cols, k.bg)


def _doodle_bits(doc, k, rng, avoid, col, u, x0=0, y0=0, x1=None, y1=None):
    """Fill the empty space with black doodles: zigzags, squiggles, dashes, crosses, spirals, bars, rings."""
    W, H = doc.width, doc.height
    x1 = W if x1 is None else x1
    y1 = H if y1 is None else y1
    cell = 16 * u
    w_ = 2.2 * u
    gy_ = y0 + cell * 0.5
    while gy_ < y1 - cell * 0.3:
        gx = x0 + cell * 0.5 + rng.uniform(-0.2, 0.2) * cell
        while gx < x1 - cell * 0.3:
            cx, cy = gx + rng.uniform(-0.15, 0.15) * cell, gy_ + rng.uniform(-0.15, 0.15) * cell
            r = cell * 0.38
            kind = rng.choice(["zig", "zig", "squig", "dash", "cross", "spiral", "bars", "ring", "squig"])
            ang = rng.choice([0, math.pi / 2]) + rng.uniform(-0.25, 0.25)
            ca, sa = math.cos(ang), math.sin(ang)
            T = lambda a, b: (cx + a * ca - b * sa, cy + a * sa + b * ca)
            strokes = []
            if kind == "zig":
                strokes = [[T(-r + 2 * r * j / 6, (r * 0.35) * (1 if j % 2 else -1)) for j in range(7)]]
            elif kind == "squig":
                strokes = [[T(-r + 2 * r * j / 16, r * 0.3 * math.sin(j * math.pi / 4)) for j in range(17)]]
            elif kind == "dash":
                strokes = [[T(-r + j * r * 0.55, 0), T(-r + j * r * 0.55 + r * 0.25, 0)] for j in range(4)]
            elif kind == "cross":
                strokes = [[T(-r * 0.4, -r * 0.4), T(r * 0.4, r * 0.4)], [T(-r * 0.4, r * 0.4), T(r * 0.4, -r * 0.4)]]
            elif kind == "spiral":
                strokes = [[T(math.cos(t) * r * t / 12, math.sin(t) * r * t / 12) for t in [j * 0.35 for j in range(35)]]]
            elif kind == "bars":
                strokes = [[T(-r * 0.6, -r * 0.5 + j * r * 0.33), T(r * 0.6, -r * 0.5 + j * r * 0.33)] for j in range(4)]
            else:
                strokes = [[T(math.cos(t) * r * 0.5, math.sin(t) * r * 0.5) for t in [j * math.tau / 20 for j in range(21)]]]
            pts_ = [q for st_ in strokes for q in st_]
            if not any(P._inside_rings(q, avoid) for q in pts_[::2]):
                for st_ in strokes:
                    path = smooth_open(st_) if kind in ("squig", "spiral", "ring") else polygon(st_, closed=False)
                    doc.add("Marks", Shape(path, stroke=col, width=w_, cap="round", join="round"))
            gx += cell
        gy_ += cell


def doodle(rng, W, H, pal=None):
    """Big figures drawn as thick coloured outlines only, every gap round them packed with black doodles -
    the busy hand-drawn poster look."""
    doc, k = _new(rng, W, H)
    doc.background = rng.choice(["#FBF7EE", "#FFFFFF", "#FFF4E0"])
    k.bg = doc.background
    line = rng.choice(["#E0262F", "#E0262F", "#1D70B8", "#2BA84A"])
    gy = H * 0.97
    n = rng.choice([1, 2])
    figs = []
    for i in range(n):
        x = W * (0.5 if n == 1 else (0.3 if i == 0 else 0.7))
        J = _fig(doc, k, rng, x, gy, rng.choice(["pop_bounce", "pop_jump", "pop_kick", "leap", "pop_shimmy"]), 1 if i == 0 else -1,
                 col=k.bg, scale=1.25 if n == 1 else 1.0)
        figs.append(J)
    # recolour the figures: a thick coloured outline with an inner black line, background inside
    fig_layer = doc.layer("Figures")
    for j, sh in enumerate(list(fig_layer)):
        fig_layer[j] = Shape(sh.path, fill=k.bg, stroke=line, width=sh.width * 1.25, join="round")
    _fit(doc, margin=0.07)
    # (re-read the figure outlines after fitting, so the doodles keep clear of them)
    avoid = []
    for sh in doc.layer("Figures"):
        from .core import subpaths
        rr = [r for r in subpaths(sh.path, 6) if len(r) > 2]
        avoid += P._offset([q if P._signed_area(q) > 0 else q[::-1] for q in rr], sh.width * 1.2)
    mfr = min(W, H) * 0.045
    _doodle_bits(doc, k, rng, avoid, "#111111", k.u * (1.25 if n == 1 else 1.0) * 0.65, x0=mfr, y0=mfr, x1=W - mfr, y1=H - mfr)
    _frame_doodle(doc, line)
    return doc, _info("doodle", [line, "#111111"], k.bg)


def _frame_doodle(doc, col):
    W, H = doc.width, doc.height
    m = min(W, H) * 0.025
    doc.add("Front", Shape(rect(m, m, W - 2 * m, H - 2 * m), stroke=col, width=m * 0.9))


def crowd(rng, W, H, pal=None):
    """An all-over picture packed with small figures in mixed moves, rows offset like bricks, some upside down."""
    doc, k = _new(rng, W, H)
    rows = rng.choice([3, 3, 4])
    sc = {3: 0.4, 4: 0.31}[rows]
    rh = H / rows
    cols = max(4, int(W / (rh * 0.62)))
    poses = ["pop_bounce", "pop_shimmy", "pop_kick", "pop_step", "pop_jump", "leap", "dance", "stride", "hop", "wave"]
    figs = []
    for r in range(rows):
        for c in range(cols + 1):
            x = (c + (0.5 if r % 2 else 0.0) + rng.uniform(-0.12, 0.12)) * W / cols
            gy = (r + 0.92) * rh
            flip = rng.random() < 0.1
            col = k.fig[(c * 2 + r) % len(k.fig)]          # neighbours never share a colour, so they never melt together
            J = _fig(doc, k, rng, x, gy, rng.choice(poses), rng.choice((1, -1)), scale=sc, col=col,
                     rot=(math.pi if flip else rng.uniform(-0.25, 0.25)), at=(x, gy - rh * 0.42))
            figs.append(J)
    _marks(doc, k, rng, figs, density=0.18)
    if rng.random() < 0.3:
        _frame(doc, k, rng)
    return doc, _info("crowd", k.cols, k.bg)


GENERATORS = {"crowd": crowd, "stack": stack, "doodle": doodle, "tower": tower, "hug": hug, "dance": dance, "solo": solo, "heart": heart, "line_up": line_up, "duo": duo}
