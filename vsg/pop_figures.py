"""Pop graffiti figures: chunky, faceless dancing people drawn with a heavy black outline in flat bright colour,
with short action marks round them - the bold street-art doodle look of 1980s pop art and subway chalk drawings.
Generic: no artist's own figures, symbols or name, no text. Built on the people engine (people.py) with one flat
colour per figure, no hair, no clothes detail and no shading."""
import math

from . import people as P
from .core import Doc, Shape, polygon, rect, circle, smooth_closed, smooth_open, mix, luminance

STYLES = {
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
        self.u = H * 0.62 / 100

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


def _marks(doc, k, rng, J, n=None):
    """Short thick action marks round a figure: pairs of dashes off the head and the raised hands."""
    u = J["_u"]
    spots = [(J["_anchors"]["head_top"], -90)]
    for side in ("f", "b"):
        hd = J[side + "_hand"]
        if hd[1] < J["shoulder"][1]:
            spots.append((hd, -90 + (35 if hd[0] > J["shoulder"][0] else -35)))
    if len(spots) < 2:
        spots.append((J["hip"], 0 if J["_d"] > 0 else 180))
    for (cx, cy), base in spots:
        for off in (-38, 0, 38):
            a = math.radians(base + off + rng.uniform(-6, 6))
            r0, r1 = 7.5 * u, 13 * u
            doc.add("Marks", Shape(polygon([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                                            (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], closed=False),
                                   stroke=k.ink if luminance(k.bg) > 0.3 else "#FFFFFF", width=2.0 * u, cap="round"))


def _fig(doc, k, rng, x, gy, pose, d, col=None, reach=None, scale=1.0):
    """One chunky figure: the skeleton from the people engine, drawn as a single rounded silhouette - round head,
    thick tube limbs with round ends, no hands, feet or clothes - in one flat colour with a heavy black line."""
    col = col or rng.choice(k.fig)
    J = P.skeleton(P.POSES[pose], x, gy, k.u * 100 * scale, d, "chunky", reach)
    u = J["_u"]
    Dm = J["_dims"]
    T, C = P._tube_pts, P._circle_pts
    lw_ = 7.6 * u                                    # limb thickness: chunky
    rings = [C(J["head"][0], J["head"][1], Dm["head_r"] * u * 1.12, 40)]
    nk, sh, hp = J["neck"], J["shoulder"], J["hip"]
    rings.append(T(_mid(J["head"], nk), sh, 5.0 * u, 6.0 * u))
    rings += [T(sh, hp, 17.0 * u, 14.0 * u), C(sh[0], sh[1] + 3.0 * u, 8.4 * u, 28), C(hp[0], hp[1], 7.0 * u, 28)]
    for side in ("b", "f"):
        chain = [J[side + "_sh"], J[side + "_el"], J[side + "_hand"]]
        legc = [J[side + "_hp"], J[side + "_kn"], _toward(J[side + "_an"], J[side + "_toe"], 0.35)]
        for ch, w in ((chain, lw_), (legc, lw_ * 1.15)):
            for a_, b_ in zip(ch, ch[1:]):
                rings.append(T(a_, b_, w, w))
            for q in ch:
                rings.append(C(q[0], q[1], w / 2, 20))
    path = P._union(rings)
    doc.add("Figures", Shape(path, fill=col, stroke=k.ink, width=2.4 * u, join="round"))
    J["_anchors"] = dict(head_top=(J["head"][0], J["head"][1] - Dm["head_r"] * u * 1.2), ground=(x, gy))
    return J


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _toward(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _ground(doc, k, gy, W):
    if k.bg == "#FFFFFF":
        return
    doc.add("Background", Shape(rect(0, gy - 0.5, W, doc.height - gy + 1), fill=mix(k.bg, "#000000", 0.12)))


def dance(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    n = rng.randint(3, 5)
    poses = ["dance", "leap", "celebrate", "stride", "wave", "dance", "point_up", "leap"]
    rng.shuffle(poses)
    for i in range(n):
        x = W * (0.12 + 0.76 * (i + 0.5) / n)
        J = _fig(doc, k, rng, x, gy, poses[i], 1 if i % 2 == 0 else -1, col=k.fig[i % len(k.fig)], scale=0.95)
        _marks(doc, k, rng, J)
    return doc, _info("dance", k.cols, k.bg)


def solo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.92
    _ground(doc, k, gy, W)
    J = _fig(doc, k, rng, W * 0.5, gy, rng.choice(["leap", "dance", "celebrate", "point_up", "stride"]), rng.choice((1, -1)),
             scale=1.2)
    _marks(doc, k, rng, J)
    return doc, _info("solo", k.cols, k.bg)


def _heart_path(cx, cy, r):
    pts = []
    for i in range(48):
        t = math.tau * i / 48
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    return polygon(pts)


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
    for i in range(10):                              # marks round the heart
        ang = math.tau * i / 10 - math.pi / 2
        r0, r1 = hr * 1.25, hr * 1.5
        doc.add("Marks", Shape(polygon([(hx + math.cos(ang) * r0, hy + math.sin(ang) * r0 * 0.95),
                                        (hx + math.cos(ang) * r1, hy + math.sin(ang) * r1 * 0.95)], closed=False),
                               stroke=k.ink if luminance(k.bg) > 0.3 else "#FFFFFF", width=k.u * 1.6, cap="round"))
    return doc, _info("heart", k.cols, k.bg)


def line_up(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.94
    _ground(doc, k, gy, W)
    n = rng.randint(5, 7)
    for i in range(n):
        x = W * (0.08 + 0.84 * (i + 0.5) / n)
        J = _fig(doc, k, rng, x, gy, rng.choice(["celebrate", "wave", "point_up", "celebrate"]), 1 if i % 2 else -1,
                 col=k.fig[i % len(k.fig)], scale=0.82)
        if i % 2 == 0:
            _marks(doc, k, rng, J)
    return doc, _info("line_up", k.cols, k.bg)


def duo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    mx, my = W * 0.5, H * 0.3
    a = _fig(doc, k, rng, mx - W * 0.11, gy, rng.choice(["stride", "stand"]), 1, col=k.fig[0], reach={"f": (mx - k.u * 2, my + H * 0.06), "stay": True})
    b = _fig(doc, k, rng, mx + W * 0.11, gy, rng.choice(["stride", "stand"]), -1, col=k.fig[1 % len(k.fig)], reach={"f": (mx + k.u * 2, my + H * 0.06), "stay": True})
    for i in range(7):                               # a burst where the hands meet
        ang = -math.pi / 2 + (i - 3) * 0.42
        r0, r1 = 7 * k.u, 13 * k.u
        doc.add("Marks", Shape(polygon([(mx + math.cos(ang) * r0, my + math.sin(ang) * r0), (mx + math.cos(ang) * r1, my + math.sin(ang) * r1)],
                                       closed=False), stroke=k.ink if luminance(k.bg) > 0.3 else "#FFFFFF", width=k.u * 1.6, cap="round"))
    return doc, _info("duo", k.cols, k.bg)


GENERATORS = {"dance": dance, "solo": solo, "heart": heart, "line_up": line_up, "duo": duo}
