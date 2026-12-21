"""More people formats for the Character styles category (attached to characters.STYLES at the end of characters.py).
  walking_crowd  - a side view of a busy street: diverse people walking both ways at two depths, a simple city behind
  concert_crowd  - a crowd of silhouettes with hands up under coloured stage beams and confetti
  crowd_busts    - a packed, colourful crowd of head-and-shoulders portraits filling the frame (a community banner)
  people_frames  - a row of tall arched or rounded panels, each a different person in a different colour
"""
import math

from . import people as P
from . import people_scenes as PS
from . import characters as C
from .core import Shape, circle, rect, rounded_rect, mix, polygon, Path

STYLES = {
    "walking_crowd": "Diverse people walking on a city street",
    "concert_crowd": "Concert crowd silhouettes under stage lights",
    "crowd_busts": "Packed colourful crowd of diverse people",
    "people_frames": "People portraits in tall coloured arches",
}

SUBJECTS = {
    "walking_crowd": ("Diverse People Walking On A City Street Flat Illustration",
                      ["walking people", "crowd", "city street", "pedestrians", "diversity", "urban life", "commute"]),
    "concert_crowd": ("Concert Crowd Silhouettes With Raised Hands Under Colorful Stage Lights",
                      ["concert crowd", "silhouettes", "party", "music festival", "raised hands", "stage lights", "nightlife"]),
    "crowd_busts": ("Crowd Of Diverse Happy People Community Banner",
                    ["crowd", "community", "diversity", "multicultural", "group of people", "society", "inclusion"]),
    "people_frames": ("Diverse People Portraits In Colorful Arch Frames",
                      ["portraits", "arch frames", "diverse people", "team", "profile", "modern characters", "boho"]),
}


def _info(style, colors, bg):
    title, tags = SUBJECTS[style]
    return {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
            "tags": tags + ["people", "characters", "flat illustration", "vector illustration", "modern"],
            "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 3,
            "ss_categories": ["People", "Backgrounds/Textures"]}


def _bg(doc, col):
    doc.background = col


# ---------------------------------------------------------------- walking crowd
WALKS = ["walk", "walk", "walk", "stride", "walk_phone", "walk"]


def _skyline(doc, rng, W, base, col, hmin, hmax, layer="Background", windows=None):
    x = -W * 0.02
    while x < W * 1.02:
        w = rng.uniform(W * 0.045, W * 0.11)
        h = rng.uniform(hmin, hmax)
        top = base - h
        kind = rng.random()
        if kind < 0.18:                                 # a stepped top
            pts = [(x, base), (x, top + h * 0.12), (x + w * 0.2, top + h * 0.12), (x + w * 0.2, top), (x + w * 0.8, top),
                   (x + w * 0.8, top + h * 0.12), (x + w, top + h * 0.12), (x + w, base)]
            doc.add(layer, Shape(polygon(pts), fill=col))
        elif kind < 0.3:                                # a pointed roof
            doc.add(layer, Shape(polygon([(x, base), (x, top + w * 0.3), (x + w / 2, top), (x + w, top + w * 0.3), (x + w, base)]), fill=col))
        elif kind < 0.4:                                # a round top
            doc.add(layer, Shape(rect(x, top + w / 2, w, h - w / 2), fill=col))
            doc.add(layer, Shape(circle(x + w / 2, top + w / 2, w / 2), fill=col))
        else:
            doc.add(layer, Shape(rect(x, top, w, h), fill=col))
        if windows and rng.random() < 0.75 and kind >= 0.4:
            nx = max(2, int(w / (W * 0.016)))
            ny = max(2, int(h * 0.8 / (W * 0.022)))
            ww = w / (nx * 2 + 1)
            for i in range(nx):
                for j in range(ny):
                    if rng.random() < 0.7:
                        doc.add(layer, Shape(rect(x + ww * (1 + 2 * i), top + h * 0.08 + j * W * 0.022, ww, W * 0.011), fill=windows))
        x += w + rng.uniform(-W * 0.012, W * 0.01)


def walking_crowd(rng, W, H, pal):
    look = rng.choice(["vivid", "trio", "bold", "vivid"])
    doc, k = C._kit(rng, pal, W, H, look, faces=rng.random() < 0.5)
    sky = rng.choice(["#FFFFFF", mix(k.cols[min(2, len(k.cols) - 1)], "#FFFFFF", 0.86), "#FDF4E7", "#EEF4FB"])
    _bg(doc, sky)
    gy0, gy1 = H * 0.8, H * 0.95                       # back row and front row ground lines
    city = rng.random() < 0.8
    if city:
        far = mix(k.cols[0], sky, 0.78)
        near = mix(k.cols[min(1, len(k.cols) - 1)], sky, 0.6)
        _skyline(doc, rng, W, gy0 - H * 0.02, far, H * 0.25, H * 0.52)
        _skyline(doc, rng, W, gy0 - H * 0.02, near, H * 0.12, H * 0.3, windows=mix(near, "#FFFFFF", 0.45))
        if rng.random() < 0.6:                          # a few round trees along the pavement
            for _ in range(rng.randint(3, 6)):
                tx = rng.uniform(W * 0.05, W * 0.95)
                tr = H * rng.uniform(0.045, 0.07)
                doc.add("Decor", Shape(rect(tx - tr * 0.08, gy0 - tr * 1.6, tr * 0.16, tr * 1.6), fill=mix(k.cols[-1], "#000000", 0.2)))
                doc.add("Decor", Shape(circle(tx, gy0 - tr * 1.9, tr), fill=rng.choice([mix("#2FBF71", sky, 0.2), mix(k.cols[0], sky, 0.15)])))
    pave = mix(k.cols[min(1, len(k.cols) - 1)], "#FFFFFF", 0.82) if look != "bold" else "#EDEDED"
    doc.add("Background", Shape(rect(0, gy0 - H * 0.02, W, H * 0.25), fill=pave))
    doc.add("Background", Shape(rect(0, gy0 - H * 0.02, W, H * 0.006), fill=mix(pave, "#000000", 0.12)))
    # back row smaller, front row bigger; directions mixed, spacing uneven so it reads as a crowd, not a parade
    for gy, scale, n in ((gy0, 0.3, rng.randint(5, 6)), (gy1, 0.36, rng.randint(4, 5))):
        k.u = H * scale / 100
        xs = []
        x = rng.uniform(W * 0.02, W * 0.08)
        step = W * 0.96 / n
        for i in range(n):
            xs.append(x)
            x += step * rng.uniform(0.75, 1.25)
        specs = []
        for x in xs:
            if x > W * 0.97:
                continue
            pose = rng.choice(WALKS + (["wheelchair"] if rng.random() < 0.06 else []))
            specs.append((x, gy, pose, rng.choice((1, 1, -1)), None))
        PS._people(doc, k, rng, specs)
    return doc, _info("walking_crowd", k.cols, sky)


# ---------------------------------------------------------------- concert crowd
STAGES = [["#1A0B3B", "#4B1D8F", "#C2268E", "#FF6B5B", "#FFC15E"],     # sunset purple
          ["#06122E", "#0F3D8C", "#1E7FD6", "#38D1E0", "#B3FFF2"],     # electric blue
          ["#12051F", "#5A0F7A", "#B517B5", "#FF4FA3", "#FFD1F0"],     # magenta
          ["#0A1F14", "#0E5A47", "#13A57A", "#9BE564", "#F5FF8A"],     # green rave
          ["#200A0A", "#7A1010", "#E0331F", "#FF8A1F", "#FFE15A"]]     # fire
UP = ["celebrate", "celebrate", "celebrate", "point_up", "wave", "pop_lift", "stand", "reach", "dance"]


def _sil_look(rng, col):
    lk = P.random_look(rng, [col], "color")
    for key in ("skin", "c_top", "c_inner", "c_bottom", "shoes", "hair", "hat_col", "bag_col", "hold"):
        lk[key] = col
    lk.update(outline="none", pattern="none", face="none", hat="none", bag="none", arch=rng.choice(P.BODY_TYPES), back=lambda c: c)
    lk.pop("socks", None)
    return lk


def concert_crowd(rng, W, H, pal):
    st = list(rng.choice(STAGES))
    doc, k = C._kit(rng, pal, W, H, "vivid")
    _bg(doc, st[0])
    # a stepped gradient glow behind the stage: bands from the dark sky down to the light horizon
    n = 9
    for i in range(n):
        t = i / (n - 1)
        a = st[min(int(t * 3.999), 3)]
        b = st[min(int(t * 3.999) + 1, 4)]
        col = mix(a, b, (t * 4) % 1)
        y = H * (0.06 + 0.82 * i / n)
        doc.add("Background", Shape(rect(0, y, W, H), fill=col))
    # stage beams from points just under the bottom, fanning out
    beams = rng.randint(4, 7)
    for i in range(beams):
        ox = W * (0.12 + 0.76 * i / max(1, beams - 1)) + rng.uniform(-W * 0.04, W * 0.04)
        ang = math.radians(rng.uniform(-35, 35)) - math.pi / 2
        L = H * 1.4
        spread = math.radians(rng.uniform(3, 6))
        col = mix(st[4], "#FFFFFF", 0.3)
        for j, (f, tone) in enumerate(((1.0, 0.75), (0.55, 0.5), (0.22, 0.2))):
            a0, a1 = ang - spread * f, ang + spread * f
            pts = [(ox, H * 0.9), (ox + math.cos(a0) * L, H * 0.9 + math.sin(a0) * L), (ox + math.cos(a1) * L, H * 0.9 + math.sin(a1) * L)]
            doc.add("Decor", Shape(polygon(pts), fill=mix(col, st[2], tone)))
    # confetti and little stars in the light
    for _ in range(rng.randint(60, 110)):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.62)
        s = H * rng.uniform(0.004, 0.011)
        col = rng.choice([st[3], st[4], "#FFFFFF", st[2]])
        if rng.random() < 0.6:
            a = rng.uniform(0, math.pi)
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x + ca * s * 1.6 - sa * s * 0.5, y + sa * s * 1.6 + ca * s * 0.5), (x - ca * s * 1.6 - sa * s * 0.5, y - sa * s * 1.6 + ca * s * 0.5),
                   (x - ca * s * 1.6 + sa * s * 0.5, y - sa * s * 1.6 - ca * s * 0.5), (x + ca * s * 1.6 + sa * s * 0.5, y + sa * s * 1.6 - ca * s * 0.5)]
            doc.add("Sparkles", Shape(polygon(pts), fill=col))
        else:
            doc.add("Sparkles", Shape(circle(x, y, s * 0.7), fill=col))
    # the crowd: two or three rows of silhouettes, the front row darkest and biggest
    sil = mix(st[0], "#000000", 0.35)
    rows = [(H * 1.02, 0.4, mix(sil, st[1], 0.45)), (H * 1.1, 0.46, mix(sil, st[1], 0.2)), (H * 1.2, 0.54, sil)]
    for gy, sc, col in rows:
        k.u = H * sc / 100
        x = rng.uniform(-W * 0.03, W * 0.03)
        while x < W * 1.03:
            pose = rng.choice(UP)
            lk = _sil_look(rng, col)
            n0 = len(C._layer(doc, "People"))
            P.person(doc, x, gy, k.u * 100, pose, lk, rng.choice((1, -1)), layer="People")
            for sh in C._layer(doc, "People")[n0:]:     # one flat silhouette: no inner lines or highlights
                if sh.fill is not None:
                    sh.fill = col
                if sh.stroke is not None:
                    sh.stroke = col
            x += W * rng.uniform(0.05, 0.085) * sc / 0.5
    doc.add("Front", Shape(rect(0, H * 0.985, W, H * 0.03), fill=sil))
    return doc, _info("concert_crowd", st, st[0])


# ---------------------------------------------------------------- packed crowd of busts
BUST_BG = ["#FFF4E0", "#FFFFFF", "#F3EFFF", "#E8F7F2", "#FFE9EC"]


def crowd_busts(rng, W, H, pal):
    look = rng.choice(["vivid", "vivid", "trio", "bold"])
    doc, k = C._kit(rng, pal, W, H, look, faces=True)
    bg = rng.choice(BUST_BG) if look != "trio" else mix(k.cols[2], "#FFFFFF", 0.7)
    _bg(doc, bg)
    if rng.random() < 0.6:                              # a big soft shape behind the crowd
        doc.add("Background", Shape(circle(W * 0.5, H * 0.9, W * 0.46), fill=mix(k.cols[0], bg, 0.82)))
    # rows from back (small, high) to front (big, low); people overlap the row behind
    nrows = rng.choice([3, 4])
    for r in range(nrows):
        t = r / (nrows - 1)
        scale = 0.42 + 0.38 * t                         # body height as a share of H... head sizes grow towards the front
        k.u = H * scale / 100
        head_y = H * (0.2 + 0.52 * t)                   # where this row's heads sit
        n = int(round(W / (k.u * 100 * 0.24)))
        off = rng.uniform(0, 1) * W / n
        for i in range(n + 1):
            x = (i + 0.5) * W / n - off + rng.uniform(-0.12, 0.12) * W / n
            if x < -W * 0.04 or x > W * 1.04:
                continue
            gy = head_y + k.u * 100 * 0.93 + rng.uniform(-0.02, 0.02) * H
            pose = rng.choice(["stand", "relaxed", "wave", "pockets", "thumbs_up", "cross_arms", "coffee", "phone_look"] +
                              (["celebrate", "point_up"] if r < nrows - 1 else []))
            PS._people(doc, k, rng, [(x, gy, pose, rng.choice((1, -1)), None)])
    return doc, _info("crowd_busts", k.cols, bg)


# ---------------------------------------------------------------- people in arches
def _arch(x, y, w, h, kind):
    r = w / 2
    if kind == "arch":
        p = Path().M(x, y + h).L(x, y + r)
        n = 20
        for i in range(n + 1):
            a = math.pi + math.pi * i / n
            p.L(x + r + math.cos(a) * r, y + r + math.sin(a) * r)
        return p.L(x + w, y + h).Z()
    if kind == "pill":
        return rounded_rect(x, y, w, h, r)
    return rounded_rect(x, y, w, h, w * 0.14)


def people_frames(rng, W, H, pal):
    look = rng.choice(["vivid", "trio", "bold", "ink"])
    doc, k = C._kit(rng, pal, W, H, look, faces=True)
    bg = rng.choice(["#FFFFFF", "#FBF6EE", "#F4F1EA"])
    _bg(doc, bg)
    n = rng.choice([3, 4, 4, 5])
    kind = rng.choice(["arch", "pill", "round"])
    gap = W * 0.025
    fw = min((W * 0.9 - gap * (n - 1)) / n, H * 0.52)
    fh = min(H * 0.82, fw * 2.0)
    x0 = (W - (fw * n + gap * (n - 1))) / 2
    y0 = (H - fh) / 2
    tints = list(k.cols) if look != "ink" else [mix(c, "#FFFFFF", 0.55) for c in k.cols]
    rng.shuffle(tints)
    poses = ["stand", "relaxed", "wave", "pockets", "cross_arms", "thumbs_up", "coffee", "phone_look", "hands_hips", "think"]
    for i in range(n):
        x = x0 + i * (fw + gap)
        outline = _arch(x, y0, fw, fh, kind)
        fill = tints[i % len(tints)]
        if look in ("vivid", "trio"):
            fill = mix(fill, "#FFFFFF", 0.25)
        doc.add("Background", Shape(outline, fill=fill, stroke=None if k.flat else k.ink, width=k.lw * 0.8))
        if rng.random() < 0.5:                          # a little sun or disc behind the head
            doc.add("Background", Shape(circle(x + fw / 2, y0 + fh * 0.3, fw * 0.3), fill=mix(fill, "#FFFFFF", 0.4)))
        k.u = fh * 1.75 / 100                          # cut at the hips by the frame bottom
        n0 = len(C._layer(doc, "People"))
        J = PS._people(doc, k, rng, [(x + fw / 2, y0 + fh * 1.9, rng.choice(poses), rng.choice((1, -1)), None)])[0]
        shapes = C._layer(doc, "People")
        dy = y0 + fh * 0.16 - J["_anchors"]["head_top"][1]
        top = min(sh.bbox()[1] for sh in shapes[n0:]) + dy
        if top < y0 + fh * 0.04:
            dy += y0 + fh * 0.04 - top
        shapes[n0:] = [sh.moved(dy * 0, dy) for sh in shapes[n0:]]
        C._clip_new(doc, "People", n0, outline)
        if not k.flat:
            doc.add("Front", Shape(outline, stroke=k.ink, width=k.lw * 0.8))
    PS._sparkles(doc, k, rng, W, H, n=rng.randint(3, 6), avoid=[(x0, y0, x0 + n * (fw + gap), y0 + fh)])
    return doc, _info("people_frames", k.cols, bg)


GENERATORS = {"walking_crowd": walking_crowd, "concert_crowd": concert_crowd, "crowd_busts": crowd_busts, "people_frames": people_frames}
