"""Pop graffiti figures: chunky, faceless dancing people drawn with a heavy black outline in flat bright colour,
with short action marks round them - the bold street-art doodle look of 1980s pop art and subway chalk drawings.
Generic: no artist's own figures, symbols or name, no text. Built on the people engine (people.py) with one flat
colour per figure, no hair, no clothes detail and no shading."""
import math

from . import people as P
from .core import Doc, Shape, polygon, rect, circle, smooth_closed, smooth_open, mix, luminance

STYLES = {
    "tower": "One figure lifting another",
    "hug": "Two figures hugging",
    "dance": "Dancing crowd",
    "solo": "One big figure",
    "heart": "Two figures and a heart",
    "line_up": "A row of cheering figures",
    "duo": "Two figures high five",
}

PALETTES = [["#E63946", "#F4C20D", "#1D70B8", "#2BA84A", "#F28C28", "#E85AA8"],
            ["#FF3B30", "#FFCC00", "#007AFF", "#34C759", "#AF52DE"],
            ["#D7263D", "#F46036", "#2E294E", "#1B998B", "#C5D86D"],
            ["#EF476F", "#FFD166", "#06D6A0", "#118AB2", "#073B4C"]]

SUBJECTS = {
    "tower": ("Pop Art Doodle Figure Lifting Another Above Its Head", ["support", "teamwork", "strength", "together", "help"]),
    "hug": ("Pop Art Doodle People Hugging With Action Lines", ["hug", "love", "friendship", "embrace", "together"]),
    "dance": ("Pop Art Doodle People Dancing With Action Lines", ["dancing people", "party", "celebration", "crowd", "happy"]),
    "solo": ("Pop Art Doodle Figure Jumping With Action Lines", ["jumping", "energy", "happy person", "joy", "movement"]),
    "heart": ("Pop Art Doodle People Holding A Big Heart", ["love", "heart", "couple", "valentine", "friendship"]),
    "line_up": ("Pop Art Doodle People Cheering In A Row", ["crowd", "cheering", "community", "unity", "teamwork"]),
    "duo": ("Pop Art Doodle People Giving A High Five", ["high five", "friends", "teamwork", "success", "together"]),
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
    lines = [([hd], hr), ([_toward(hd, sh, 0.55), sh], 4.6 * u), ([body_top, _toward(sh, hp, 0.9)], 9.0 * u)]
    for side in ("b", "f"):
        lines.append(([_toward(sh, J[side + "_sh"], 0.6), J[side + "_el"], J[side + "_hand"]], lr))
        lines.append(([_toward(hp, J[side + "_hp"], 0.5), J[side + "_kn"], _toward(J[side + "_an"], J[side + "_toe"], 0.3)], lr * 1.12))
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
    _fit(doc)
    return doc, _info("dance", k.cols, k.bg)


def solo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.92
    _ground(doc, k, gy, W)
    J = _fig(doc, k, rng, W * 0.5, gy, rng.choice(["pop_jump", "pop_kick", "pop_bounce", "leap"]), rng.choice((1, -1)),
             scale=1.15)
    _marks(doc, k, rng, J, density=0.75)
    _fit(doc)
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
    _fit(doc)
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
    _fit(doc)
    return doc, _info("line_up", k.cols, k.bg)


def duo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    mx, my = W * 0.5, H * 0.3
    a = _fig(doc, k, rng, mx - W * 0.11, gy, rng.choice(["pop_step", "stand"]), 1, col=k.fig[0], reach={"f": (mx - k.u * 2, my + H * 0.06), "stay": True})
    b = _fig(doc, k, rng, mx + W * 0.11, gy, rng.choice(["pop_step", "stand"]), -1, col=k.fig[1 % len(k.fig)], reach={"f": (mx + k.u * 2, my + H * 0.06), "stay": True})
    _marks(doc, k, rng, [a, b], density=0.4)
    for i in range(7):                               # a burst where the hands meet
        ang = -math.pi / 2 + (i - 3) * 0.42
        r0, r1 = 7 * k.u, 13 * k.u
        doc.add("Marks", Shape(polygon([(mx + math.cos(ang) * r0, my + math.sin(ang) * r0), (mx + math.cos(ang) * r1, my + math.sin(ang) * r1)],
                                       closed=False), stroke=k.ink if luminance(k.bg) > 0.3 else "#FFFFFF", width=k.u * 1.6, cap="round"))
    _fit(doc)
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
    _fit(doc)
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
    _fit(doc)
    return doc, _info("hug", k.cols, k.bg)


def _fit(doc, margin=0.05):
    """Scale and centre everything (but the background) so the whole picture sits inside the frame with a margin."""
    boxes = [sh.bbox() for name, shapes in doc.layers if name != "Background" for sh in shapes]
    if not boxes:
        return
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    W, H = doc.width, doc.height
    s = min(1.0, W * (1 - 2 * margin) / max(1e-6, x1 - x0), H * (1 - 2 * margin) / max(1e-6, y1 - y0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = W / 2 - cx, H / 2 - cy
    for i, (name, shapes) in enumerate(doc.layers):
        if name == "Background":
            continue
        for j, sh in enumerate(shapes):
            shapes[j] = Shape(sh.path.scale(s, cx, cy).translate(dx, dy), sh.fill, sh.stroke, sh.width * s, sh.cap, sh.join,
                              sh.evenodd)


GENERATORS = {"tower": tower, "hug": hug, "dance": dance, "solo": solo, "heart": heart, "line_up": line_up, "duo": duo}
