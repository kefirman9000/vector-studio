"""People drawn in their own styles (not the people engine), attached to the Character styles category:
  ink_people  - loose hand-drawn ink portraits: a wobbly black line, solid black or scribbled hair, and flat colour
                fills printed a little off the line (the trendy misregistered look)
  riso_people - risograph-printed portraits: each part printed in one of two or three inks, mixing where they
                overlap, slightly off register and speckled with paper grain
Every portrait is put together at random (hair, build, features, clothes, glasses, beard), so sets don't repeat.
"""
import math

from .core import Doc, Shape, Path, polygon, smooth_open, smooth_closed, circle, rect, mix, luminance

STYLES = {
    "riso_people": "Risograph printed people portraits",
    "halftone_people": "CMYK halftone print people portraits",
}

SUBJECTS = {
    "ink_people": ("Hand Drawn Ink People Portraits With Colorful Offset Fills",
                   ["hand drawn people", "ink sketch", "doodle portraits", "avatars", "diverse people", "line art", "sketchy"]),
    "halftone_people": ("CMYK Halftone Print People Portraits Retro Comic Style",
                        ["halftone", "cmyk", "pop art", "comic", "retro print", "portraits", "diverse people"]),
    "riso_people": ("Risograph Print People Portraits In Overlapping Inks",
                    ["risograph", "riso print", "overprint", "portraits", "diverse people", "grainy", "retro print"]),
}


def _info(style, colors, bg, layout):
    title, tags = SUBJECTS[style]
    extra = {"pattern": " Seamless Pattern", "row": "", "sheet": " Set", "crowd": " Crowd", "single": ""}[layout]
    d = {"kind": "background", "style": style, "subject": title + extra, "motifs": tags[:5],
         "tags": tags + ["people", "portrait", "characters", "vector illustration", "faces", "avatar set"],
         "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 3,
         "ss_categories": ["People", "Arts"]}
    if layout == "pattern":
        d["repeats"] = (1, 1)
    return d


# ---------------------------------------------------------------- one bust, as geometry in head units
HAIRS = ["short", "short", "side", "long", "bob", "bun", "afro", "curly", "bald", "buzz", "ponytail", "beanie"]


def _ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=40):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


def _wob(rng, pts, amt, closed=False):
    out = []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        if not closed and (i == 0 or i == n - 1):
            out.append((x, y))
            continue
        out.append((x + rng.uniform(-amt, amt), y + rng.uniform(-amt, amt)))
    return out


def _bust(rng, cx, hy, r):
    """A portrait as named point lists (closed rings unless noted). r: head height half."""
    rx = r * rng.uniform(0.84, 0.94)
    build = rng.uniform(1.35, 1.75)
    hs = rng.choice(HAIRS)
    g = {"hs": hs, "behind": [], "hair": [], "extra": []}
    ys = hy + r * 1.38
    bot = hy + r * 3.6
    w = r * build
    g["body"] = [(cx - w, bot), (cx - w, ys + r * 0.6), (cx - w * 0.92, ys + r * 0.2), (cx - w * 0.7, ys), (cx - r * 0.34, ys - r * 0.06),
                 (cx + r * 0.34, ys - r * 0.06), (cx + w * 0.7, ys), (cx + w * 0.92, ys + r * 0.2), (cx + w, ys + r * 0.6), (cx + w, bot)]
    g["neck"] = [(cx - r * 0.28, hy + r * 0.7), (cx - r * 0.3, ys + r * 0.08), (cx + r * 0.3, ys + r * 0.08), (cx + r * 0.28, hy + r * 0.7)]
    g["head"] = _ell(cx, hy, rx, r)
    g["ears"] = [_ell(cx + s * rx * 0.98, hy + r * 0.08, r * 0.14, r * 0.2) for s in (-1, 1)]
    top = _ell(cx, hy - r * 0.04, rx * 1.1, r * 1.08, math.pi * 0.96, math.pi * 2.04, 30)
    line_y = hy - r * rng.uniform(0.3, 0.45)
    if hs in ("short", "side", "long", "bob", "bun", "ponytail"):
        if hs == "side":
            hl = [(cx + rx * 1.05, hy - r * 0.1), (cx + rx * 0.3, line_y - r * 0.05), (cx - rx * 0.35, line_y + r * 0.12), (cx - rx * 1.06, hy - r * 0.05)]
        else:
            hl = [(cx + rx * 1.06, hy - r * 0.08), (cx + rx * 0.4, line_y), (cx - rx * 0.1, line_y - r * 0.04), (cx - rx * 0.6, line_y + r * 0.02), (cx - rx * 1.06, hy - r * 0.08)]
        g["hair"].append(top + hl)
        if hs in ("long", "bob"):
            L = r * (2.0 if hs == "long" else 1.05)
            for s in (-1, 1):
                x0 = cx + s * rx * 1.08
                g["behind"].append([(x0, hy - r * 0.3), (x0 + s * r * 0.08, hy + L * 0.5), (x0 + s * r * 0.02, hy + L), (cx + s * rx * 0.55, hy + L),
                                    (cx + s * rx * 0.62, hy + r * 0.2), (cx + s * rx * 0.8, hy - r * 0.4)])
        if hs == "bun":
            g["hair"].append(_ell(cx, hy - r * 1.2, r * 0.42, r * 0.36))
        if hs == "ponytail":
            s = rng.choice((-1, 1))
            g["behind"].append([(cx + s * rx * 0.7, hy - r * 0.8), (cx + s * rx * 1.6, hy - r * 0.3), (cx + s * rx * 1.5, hy + r * 1.0),
                                (cx + s * rx * 1.2, hy + r * 0.4), (cx + s * rx * 0.9, hy - r * 0.2)])
    elif hs == "afro":
        g["behind"].append(_ell(cx, hy - r * 0.28, rx * 1.65, r * 1.4))
        g["hair"].append(_ell(cx, hy - r * 0.04, rx * 1.1, r * 1.08, math.pi * 0.96, math.pi * 2.04, 30) +
                         [(cx + rx, hy - r * 0.2), (cx, line_y + r * 0.05), (cx - rx, hy - r * 0.2)])
    elif hs == "curly":
        bumps = []
        for i in range(9):
            a = math.pi * (0.92 + 1.16 * i / 8)
            bumps.append(_ell(cx + math.cos(a) * rx * 1.0, hy - r * 0.1 + math.sin(a) * r * 0.98, r * 0.3, r * 0.3, n=16))
        g["hair"].extend(bumps)
        g["hair"].append(_ell(cx, hy - r * 0.15, rx * 1.02, r * 0.9, math.pi, 2 * math.pi, 20) + [(cx + rx, hy - r * 0.2), (cx - rx, hy - r * 0.2)])
    elif hs == "buzz":
        g["hair"].append(_ell(cx, hy - r * 0.02, rx * 1.03, r * 1.02, math.pi * 1.02, math.pi * 1.98, 24) +
                         [(cx + rx * 0.9, hy - r * 0.45), (cx, hy - r * 0.62), (cx - rx * 0.9, hy - r * 0.45)])
    elif hs == "beanie":
        g["hat"] = _ell(cx, hy - r * 0.1, rx * 1.12, r * 1.1, math.pi, 2 * math.pi, 24) + [(cx + rx * 1.12, hy - r * 0.32), (cx - rx * 1.12, hy - r * 0.32)]
        g["hat_band"] = [(cx - rx * 1.16, hy - r * 0.55), (cx + rx * 1.16, hy - r * 0.55), (cx + rx * 1.16, hy - r * 0.25), (cx - rx * 1.16, hy - r * 0.25)]
        g["pom"] = _ell(cx, hy - r * 1.28, r * 0.22, r * 0.22, n=16)
    # features (open lines unless noted), all smooth curves
    ey = hy + r * 0.1
    sp = rx * 0.4
    arc = lambda x0, x1, y, h, n=8: [(x0 + (x1 - x0) * i / n, y - h * math.sin(math.pi * i / n)) for i in range(n + 1)]
    g["eyes"] = [(cx - sp, ey), (cx + sp, ey)]
    g["eye_kind"] = rng.choice(["dot", "dot", "dot", "happy", "calm"])
    g["eye_arcs"] = {"happy": [arc(x - r * 0.11, x + r * 0.11, ey + r * 0.03, r * 0.09) for x, _ in g["eyes"]],
                     "calm": [arc(x - r * 0.11, x + r * 0.11, ey - r * 0.01, -r * 0.06) for x, _ in g["eyes"]]}
    lift = rng.uniform(-0.03, 0.04) * r                # brows a touch raised or level
    g["brows"] = [arc(x - r * 0.12, x + r * 0.12, ey - r * 0.21 - lift, r * 0.045, 6) for x, _ in g["eyes"]]
    nd = rng.choice((-1, 1))
    nk = rng.choice(["hook", "hook", "dot"])
    g["nose_kind"] = nk
    g["nose"] = [(cx + nd * r * 0.02, ey + r * 0.12), (cx + nd * r * 0.0, ey + r * 0.24), (cx - nd * r * 0.03, ey + r * 0.31),
                 (cx + nd * r * 0.02, ey + r * 0.35), (cx + nd * r * 0.08, ey + r * 0.33)]
    mk = rng.choice(["smile", "smile", "smile", "small", "open", "grin"])
    my = hy + r * 0.56
    g["mouth_kind"] = mk
    if mk == "small":
        g["mouth"] = arc(cx - r * 0.09, cx + r * 0.09, my, -r * 0.035, 6)
    elif mk in ("open", "grin"):
        w_ = r * (0.13 if mk == "open" else 0.18)
        d_ = r * (0.15 if mk == "open" else 0.12)
        g["mouth"] = [(cx - w_, my)] + [(cx + math.cos(math.pi * i / 10) * -w_, my + math.sin(math.pi * i / 10) * d_) for i in range(1, 10)] + [(cx + w_, my)]
    else:
        g["mouth"] = arc(cx - r * 0.16, cx + r * 0.16, my - r * 0.02, -r * 0.08)
    g["freckles"] = rng.random() < 0.15
    g["glasses"] = rng.random() < 0.25
    g["glass_rings"] = [_ell(cx + s * sp, ey, r * 0.22, r * 0.18, n=20) for s in (-1, 1)]
    g["beard"] = None
    g["moustache"] = None
    if rng.random() < 0.2 and hs not in ("long", "bob", "bun", "ponytail"):
        g["beard"] = [(cx - rx * 0.98, hy + r * 0.05), (cx - rx * 0.8, hy + r * 0.65), (cx - rx * 0.3, hy + r * 1.02), (cx, hy + r * 1.08),
                      (cx + rx * 0.3, hy + r * 1.02), (cx + rx * 0.8, hy + r * 0.65), (cx + rx * 0.98, hy + r * 0.05),
                      (cx + rx * 0.72, hy + r * 0.35), (cx + r * 0.3, my + r * 0.2), (cx - r * 0.3, my + r * 0.2), (cx - rx * 0.72, hy + r * 0.35)]
        g["moustache"] = [(cx - r * 0.26, my - r * 0.04), (cx - r * 0.1, my - r * 0.16), (cx, my - r * 0.1), (cx + r * 0.1, my - r * 0.16),
                          (cx + r * 0.26, my - r * 0.04), (cx, my - r * 0.06)] if rng.random() < 0.7 else None
    top = rng.choice(["tee", "collar", "turtle", "stripes", "jacket", "hoodie"])
    g["top"] = top
    g["cx"], g["hy"], g["r"], g["rx"], g["ys"], g["bot"], g["w"] = cx, hy, r, rx, ys, bot, w
    return g


# ================================================================ ink people
INK_SETS = [["#FF6B5B", "#FFC94D", "#4DA8DA", "#7ED6A5", "#F7A8C4"], ["#F25F5C", "#FFE066", "#247BA0", "#70C1B3"],
            ["#FF8FAB", "#FFD166", "#06D6A0", "#118AB2", "#C77DFF"], ["#E76F51", "#F4A261", "#2A9D8F", "#E9C46A"],
            ["#FF5D8F", "#FFB627", "#6C63FF", "#2EC4B6"]]
INK_SKINS = ["#FFE3D3", "#F5C6A5", "#E0A57E", "#B97A56", "#8D5524", "#6B3E26", None, None]


def _ink_bust(doc, rng, g, ink, lw, cols, fill_layer="Fills", line_layer="Lines"):
    r = g["r"]
    off = (rng.uniform(-0.12, 0.12) * r, rng.uniform(-0.08, 0.1) * r)    # the colour plate a little off the line
    wob = r * 0.025
    F = lambda pts, col: doc.add(fill_layer, Shape(smooth_closed([(x + off[0], y + off[1]) for x, y in pts], 0.25), fill=col))
    Lc = lambda pts, w=lw: doc.add(line_layer, Shape(smooth_closed(_wob(rng, pts, wob, True), 0.25), stroke=ink, width=w, join="round"))
    Lo = lambda pts, w=lw: doc.add(line_layer, Shape(smooth_open(_wob(rng, pts, wob)), stroke=ink, width=w, cap="round", join="round"))
    Solid = lambda pts: doc.add(line_layer, Shape(smooth_closed(_wob(rng, pts, wob, True), 0.25), fill=ink, stroke=ink, width=lw, join="round"))
    shirt = rng.choice(cols)
    skin = rng.choice(INK_SKINS)
    hair_solid = rng.random() < 0.7
    hair_col = rng.choice(cols) if not hair_solid else None
    # colour plate
    F(g["body"], shirt)
    if skin:
        F(g["head"], skin)
        F(g["neck"], skin)
    if hair_col:
        for h in g["behind"] + g["hair"]:
            F(h, hair_col)
    # white under the line work so the body's line doesn't show through the face
    doc.add(line_layer, Shape(smooth_closed(g["body"], 0.25), fill=None, stroke=ink, width=lw, join="round"))
    for h in g["behind"]:
        (Solid if hair_solid else Lc)(h)
    if g["top"] == "hoodie":
        cx, ys, r_ = g["cx"], g["ys"], r
        Lc([(cx - r_ * 0.75, ys + r_ * 0.05), (cx - r_ * 0.9, ys - r_ * 0.5), (cx, ys - r_ * 0.2), (cx + r_ * 0.9, ys - r_ * 0.5),
            (cx + r_ * 0.75, ys + r_ * 0.05), (cx, ys + r_ * 0.55)])
    doc.add(line_layer, Shape(smooth_closed(g["neck"], 0.1), fill=skin or "#FFFFFF"))
    Lo(g["neck"])
    for e in g["ears"]:
        Lc(e)
    head_fill = skin or "#FFFFFF"
    doc.add(line_layer, Shape(smooth_closed(_wob(rng, g["head"], wob, True), 0.25), fill=head_fill, stroke=ink, width=lw, join="round"))
    if skin:                                           # re-lay the face colour inside the line (the plate is offset)
        pass
    for h in g["hair"]:
        (Solid if hair_solid else Lc)(h)
    if not hair_solid:                                 # a few strands drawn in
        cx, hy = g["cx"], g["hy"]
        for i in range(3):
            x0 = cx + (i - 1) * g["rx"] * 0.45
            Lo([(x0, hy - r * 0.95), (x0 + r * 0.12, hy - r * 0.7), (x0 + r * 0.05, hy - r * 0.45)], lw * 0.7)
    if "hat" in g:
        hc = rng.choice(cols)
        F(g["hat"], hc)
        doc.add(line_layer, Shape(smooth_closed(g["hat"], 0.2), fill="#FFFFFF", stroke=ink, width=lw))
        F(g["hat_band"], mix(hc, "#000000", 0.15))
        Lc(g["hat_band"])
        Lc(g["pom"])
        for i in range(5):
            x = g["cx"] - g["rx"] + g["rx"] * 2 * (i + 0.5) / 5
            Lo([(x, g["hy"] - r * 0.53), (x, g["hy"] - r * 0.28)], lw * 0.7)
    if g["beard"]:
        Solid(g["beard"]) if hair_solid else Lc(g["beard"])
        if g.get("moustache"):
            Solid(g["moustache"]) if hair_solid else Lc(g["moustache"])
    # face
    Ln = lambda pts, w: doc.add(line_layer, Shape(smooth_open(pts), stroke=ink, width=w, cap="round", join="round"))
    if g["eye_kind"] == "dot":
        for (x, y) in g["eyes"]:
            doc.add(line_layer, Shape(circle(x, y, r * 0.085), fill=ink))
            doc.add(line_layer, Shape(circle(x + r * 0.03, y - r * 0.03, r * 0.025), fill="#FFFFFF"))
    else:
        for a_ in g["eye_arcs"][g["eye_kind"]]:
            Ln(a_, lw * 1.1)
    for b in g["brows"]:
        Ln(b, lw * 0.9)
    if g["nose_kind"] == "dot":
        for s_ in (-1, 1):
            doc.add(line_layer, Shape(circle(g["cx"] + s_ * r * 0.05, g["eyes"][0][1] + r * 0.3, r * 0.022), fill=ink))
    else:
        Ln(g["nose"], lw * 0.8)
    m = g["mouth"]
    if g["mouth_kind"] in ("open", "grin"):
        doc.add(line_layer, Shape(polygon(m), fill="#7A1F2B" if g["mouth_kind"] == "open" else "#FFFFFF", stroke=ink, width=lw * 0.9, join="round"))
        if g["mouth_kind"] == "open":
            doc.add(line_layer, Shape(circle(g["cx"], m[0][1] + r * 0.1, r * 0.05), fill="#F28B9B"))
    else:
        Ln(m, lw * 0.9)
    if g["freckles"]:
        for s_ in (-1, 1):
            for k_ in range(3):
                doc.add(line_layer, Shape(circle(g["cx"] + s_ * (r * 0.42 + k_ * r * 0.07), g["eyes"][0][1] + r * (0.22 + (k_ % 2) * 0.05), r * 0.014), fill=ink))
    if g["glasses"]:
        for ring in g["glass_rings"]:
            doc.add(line_layer, Shape(smooth_closed(ring, 0.2), stroke=ink, width=lw * 0.9))
        e0, e1 = g["eyes"]
        Lo([(e0[0] + r * 0.22, e0[1]), (e1[0] - r * 0.22, e1[1])], lw * 0.8)
    # clothes details
    cx, ys, w, bot = g["cx"], g["ys"], g["w"], g["bot"]
    t = g["top"]
    if t == "collar":
        for s in (-1, 1):
            Lc([(cx + s * r * 0.05, ys + r * 0.3), (cx + s * r * 0.45, ys - r * 0.08), (cx + s * r * 0.55, ys + r * 0.3)], lw * 0.9)
        for i in range(3):
            doc.add(line_layer, Shape(circle(cx, ys + r * (0.6 + 0.45 * i), r * 0.05), fill=ink))
    elif t == "turtle":
        Lo([(cx - r * 0.42, ys - r * 0.1), (cx - r * 0.45, ys + r * 0.25), (cx + r * 0.45, ys + r * 0.25), (cx + r * 0.42, ys - r * 0.1)], lw * 0.9)
    elif t == "stripes":
        for i in range(4):
            y = ys + r * (0.7 + 0.5 * i)
            Lo([(cx - w * 0.98, y), (cx, y + r * 0.04), (cx + w * 0.98, y)], lw * 0.9)
    elif t == "jacket":
        for s in (-1, 1):
            Lo([(cx + s * r * 0.32, ys - r * 0.04), (cx + s * r * 0.15, ys + r * 1.2), (cx + s * r * 0.1, bot)], lw * 0.9)
            Lo([(cx + s * r * 0.32, ys - r * 0.04), (cx + s * r * 0.7, ys + r * 0.55), (cx + s * r * 0.2, ys + r * 0.9)], lw * 0.9)
    else:
        Lo([(cx - r * 0.34, ys - r * 0.04), (cx, ys + r * 0.3), (cx + r * 0.34, ys - r * 0.04)], lw * 0.9)


def _clip_rect_layers(doc, names, box):
    from . import clipshape
    for n, shapes in doc.layers:
        if n in names:
            shapes[:] = clipshape.clip(shapes, rect(*box))


def ink_people(rng, W, H, pal):
    cols = list(rng.choice(INK_SETS))
    bg = rng.choice(["#FFFFFF", "#FFFDF7", "#FBF7EE"])
    ink = rng.choice(["#161616", "#1B1B2F", "#222222"])
    doc = Doc(W, H, bg)
    for n in ("Background", "Fills", "Lines"):
        doc.layer(n)
    layout = rng.choice(["sheet", "sheet", "row", "crowd", "pattern"])
    if layout in ("sheet", "pattern"):
        nc, nr = rng.choice([(3, 2), (4, 2), (4, 3), (5, 3)])
        cw, ch = W / nc, H / nr
        r = min(cw * 0.2, ch * 0.16)
        lw = r * 0.06
        tiles = layout == "sheet" and rng.random() < 0.5
        for j in range(nr):
            for i in range(nc):
                cx, cy = cw * (i + 0.5), ch * (j + 0.5)
                hy = cy - r * 0.9
                box = (cx - cw * 0.42, cy - ch * 0.44, cw * 0.84, ch * 0.88)
                if tiles:
                    doc.add("Background", Shape(rect(*box), fill=mix(cols[(i + j) % len(cols)], bg, 0.65)))
                elif layout == "sheet":
                    doc.add("Background", Shape(circle(cx, cy, min(cw, ch) * 0.4), fill=mix(cols[(i + 2 * j) % len(cols)], bg, 0.7)))
                n0 = [len(s) for _, s in doc.layers]
                g = _bust(rng, cx, hy, r)
                g["bot"] = cy + ch * 0.44
                g["body"][0] = (g["body"][0][0], g["bot"])
                g["body"][-1] = (g["body"][-1][0], g["bot"])
                _ink_bust(doc, rng, g, ink, lw, cols)
                from . import clipshape
                clipbox = box if tiles else (cx - cw * 0.5, cy - ch * 0.5, cw, ch * 0.94)
                if layout == "sheet" and not tiles:
                    clip = circle(cx, cy, min(cw, ch) * 0.4)
                else:
                    clip = rect(*clipbox)
                for (name, shapes), k in zip(doc.layers, n0):
                    if name in ("Fills", "Lines"):
                        shapes[k:] = clipshape.clip(shapes[k:], clip)
        return doc, _info("ink_people", cols, bg, layout)
    if layout == "row":
        n = rng.randint(4, 6)
        r = min(W / n * 0.38, H * 0.21)
        lw = r * 0.06
        for i in range(n):
            cx = W * (i + 0.5) / n
            hy = H - r * 2.75 + rng.uniform(-0.1, 0.1) * r
            g = _bust(rng, cx, hy, r)
            g["body"] = [(x, H + r if y > g["ys"] + r else y) for x, y in g["body"]]
            _ink_bust(doc, rng, g, ink, lw, cols)
        return doc, _info("ink_people", cols, bg, "row")
    # a crowd: rows of portraits overlapping, back rows smaller
    nrows = 3
    for k in range(nrows):
        t = k / (nrows - 1)
        r = H * (0.07 + 0.05 * t)
        lw = r * 0.06
        n = int(W / (r * 2.6)) + 1
        off = rng.uniform(0, r * 2.6)
        hy = H * (0.22 + 0.33 * t) + r
        for i in range(n + 1):
            cx = i * r * 2.6 - off + rng.uniform(-0.3, 0.3) * r
            g = _bust(rng, cx, hy + rng.uniform(-0.15, 0.15) * r, r)
            g["body"] = [(x, H * 1.2 if y > g["ys"] + r else y) for x, y in g["body"]]
            # paper colour behind each portrait so the rows behind don't show through
            doc.add("Lines", Shape(smooth_closed(g["body"], 0.25), fill=bg))
            doc.add("Lines", Shape(smooth_closed(g["head"], 0.25), fill=bg))
            sub = Doc(W, H, bg)
            for nm in ("Fills", "Lines"):
                sub.layer(nm)
            _ink_bust(sub, rng, g, ink, lw, cols)
            for nm, shapes in sub.layers:                 # fills then lines of this portrait over everything behind
                for sh in shapes:
                    doc.add("Lines", sh)
    return doc, _info("ink_people", cols, bg, "crowd")


# ================================================================ riso people
RISO = [("#FF48B0", "#0078BF", "#FFE800"), ("#FF665E", "#3255A4", "#FFE800"), ("#00A95C", "#FF48B0", "#FFE800"),
        ("#F15060", "#00838A", "#FFB511"), ("#765BA7", "#FF6C2F", "#FFE800"), ("#0078BF", "#FF6C2F", "#FFE800")]
PAPERS = ["#F5EFE3", "#FBF7EF", "#F2EDE4"]


def _offset_line(pts, w):
    import pyclipper as pc
    from .overprint import SC
    o = pc.PyclipperOffset()
    o.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pc.JT_ROUND, pc.ET_OPENROUND)
    return o.Execute(w / 2 * SC)


def _poly(pts):
    from .overprint import SC
    import pyclipper as pc
    p = [(int(x * SC), int(y * SC)) for x, y in pts]
    if not pc.Orientation(p):
        p = p[::-1]
    return [p]


def _riso_bust(rng, g, plates, dark, light, mid, dx, dy, avoid=None, feat=None):
    """Add one portrait's parts to the ink plates (lists of clipper polygons), each plate shifted by its own offset."""
    import pyclipper as pc
    r = g["r"]
    sh = lambda pts, i: [(x + dx[i], y + dy[i]) for x, y in pts]

    def put(pts, i):
        plates[i].extend(_poly(sh(pts, i)))

    def line(pts, i, w):
        plates[i].extend(_offset_line(sh(pts, i), w))
    shirt = rng.choice([k for k in (mid, dark) if k != avoid] or [mid])
    put(g["body"], shirt)
    if rng.random() < 0.45:                            # light-ink stripes printed over the shirt
        for k in range(4):
            y = g["ys"] + r * (0.6 + 0.55 * k)
            put([(g["cx"] - g["w"], y), (g["cx"] + g["w"], y), (g["cx"] + g["w"], y + r * 0.25), (g["cx"] - g["w"], y + r * 0.25)], light)
    skin = light
    put(g["neck"], skin)
    put(g["head"], skin)
    for e in g["ears"]:
        put(e, skin)
    hair = rng.choice([k for k in (dark, dark, mid) if k not in (skin, avoid)] or [dark])
    if g["behind"]:                                    # hair behind the head is cut away where the face is
        import pyclipper as pc
        c = pc.Pyclipper()
        c.AddPaths([q for h in g["behind"] for q in _poly(sh(h, hair))], pc.PT_SUBJECT, True)
        c.AddPaths(_poly(sh(g["head"], hair)) + _poly(sh(g["neck"], hair)) + [q for e in g["ears"] for q in _poly(sh(e, hair))], pc.PT_CLIP, True)
        plates[hair].extend(c.Execute(pc.CT_DIFFERENCE, pc.PFT_NONZERO, pc.PFT_NONZERO))
    for h in g["hair"]:
        put(h, hair)
    if "hat" in g:
        put(g["hat"], mid)
        put(g["hat_band"], dark)
        put(g["pom"], mid)
    if g["beard"]:
        put(g["beard"], hair)
        if g.get("moustache"):
            put(g["moustache"], hair)
    lw = r * 0.08
    fd = dark if feat is None else feat
    fm = mid if feat is None else feat
    if g["eye_kind"] == "dot":
        for (x, y) in g["eyes"]:
            put(_ell(x, y, r * 0.085, r * 0.095, n=16), fd)
    else:
        for a_ in g["eye_arcs"][g["eye_kind"]]:
            line(a_, fd, lw)
    for b in g["brows"]:
        line(b, fd, lw * 0.85)
    if g["nose_kind"] == "dot":
        for s_ in (-1, 1):
            put(_ell(g["cx"] + s_ * r * 0.05, g["eyes"][0][1] + r * 0.3, r * 0.025, r * 0.025, n=10), fm)
    else:
        line(g["nose"], fm, lw * 0.8)
    if g["mouth_kind"] in ("open", "grin"):
        put(g["mouth"], fm)
    else:
        line(g["mouth"], fm, lw)
    if g["glasses"]:
        for ring in g["glass_rings"]:
            line(ring, fd, lw * 0.8)
    # cheeks: a little round blush in the mid ink
    if rng.random() < 0.6:
        for s in (-1, 1):
            put(_ell(g["cx"] + s * g["rx"] * 0.6, g["hy"] + r * 0.35, r * 0.14, r * 0.1, n=14), mid if skin != mid else dark)
    sil = []
    for k in ("body", "neck", "head"):
        sil += _poly(g[k])
    for h in g["ears"] + g["behind"] + g["hair"] + ([g["hat"], g["pom"]] if "hat" in g else []):
        sil += _poly(h)
    return sil


def _knock(disc, sil):
    """The disc with the portrait cut out of it, so faces print in their own ink and don't mix with the disc."""
    import pyclipper as pc
    from .overprint import _union
    c = pc.Pyclipper()
    c.AddPaths(disc, pc.PT_SUBJECT, True)
    c.AddPaths(_union(sil), pc.PT_CLIP, True)
    return c.Execute(pc.CT_DIFFERENCE, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _shift(polys, dx, dy):
    from .overprint import SC
    return [[(x + int(dx * SC), y + int(dy * SC)) for x, y in p] for p in polys]


def riso_people(rng, W, H, pal, halftone=False):
    from .overprint import _union, _draw_regions, SC
    from .retro3d import seal
    inks = list(rng.choice(RISO)) if not halftone else ["#EC008C", "#00AEEF", "#FFE600"]
    paper = rng.choice(PAPERS)
    doc = Doc(W, H, paper)
    plates = [[], [], []] + ([[]] if halftone else [])
    feat = 3 if halftone else None
    dark, mid, light = 1, 0, 2                          # ink order: (mid, dark, light) in each set
    if luminance(inks[0]) < luminance(inks[1]) and not halftone:   # halftone: magenta stays the mid ink (pink cheeks)
        dark, mid = 0, 1
    m = min(W, H)
    dx = [rng.uniform(-1, 1) * m * 0.006 for _ in range(4)]   # each plate a touch off register
    dy = [rng.uniform(-1, 1) * m * 0.006 for _ in range(4)]
    layout = rng.choice(["abs_single", "abs_duo", "abs_trio", "abs_grid", "abs_duo"])
    if layout.startswith("abs_"):
        _abstract_page(rng, W, H, plates, dark, mid, light, feat, layout)
        layout = {"abs_single": "single", "abs_duo": "row", "abs_trio": "row", "abs_grid": "sheet"}[layout]
    elif layout == "single":
        r = H * 0.2
        cx = W * rng.uniform(0.4, 0.6)
        sun = rng.choice([mid, dark])
        g = _bust(rng, cx, H * 0.36, r)
        g["body"] = [(x, H * 1.05 if y > g["ys"] + r else y) for x, y in g["body"]]
        sil = _riso_bust(rng, g, plates, dark, light, mid, dx, dy, avoid=sun, feat=feat)
        plates[sun].extend(_shift(_knock(_poly(_ell(cx + r * 0.6, H * 0.42, r * 2.1, r * 2.1)), sil), dx[sun], dy[sun]))
    elif layout == "row":
        n = rng.randint(3, 4)
        r = min(W / n * 0.32, H * 0.21)
        for i in range(n):
            cx = W * (i + 0.5) / n
            disc = rng.choice([mid, dark]) if rng.random() < 0.6 else None
            hy = H - r * 2.75
            g = _bust(rng, cx, hy, r)
            g["body"] = [(x, H * 1.05 if y > g["ys"] + r else y) for x, y in g["body"]]
            sil = _riso_bust(rng, g, plates, dark, light, mid, dx, dy, avoid=disc, feat=feat)
            if disc is not None:
                plates[disc].extend(_shift(_knock(_poly(_ell(cx, hy, r * 1.7, r * 1.7)), sil), dx[disc], dy[disc]))
    elif layout == "sheet":
        nc, nr = rng.choice([(3, 2), (4, 2), (4, 3)])
        cw, ch = W / nc, H / nr
        r = min(cw * 0.19, ch * 0.15)
        import pyclipper as pc
        for j in range(nr):
            for i in range(nc):
                cx, cy = cw * (i + 0.5), ch * (j + 0.5)
                rad = min(cw, ch) * 0.42
                disc = _poly(_ell(cx, cy, rad, rad, n=48))
                sub = [[] for _ in plates]
                bgk = rng.choice([mid, dark])
                g = _bust(rng, cx, cy - r * 0.7, r)
                sil = _riso_bust(rng, g, sub, dark, light, mid, [0] * 4, [0] * 4, avoid=bgk, feat=feat)
                sub[bgk].extend(_knock(disc, sil))
                for k in range(len(plates)):             # each portrait cut to its disc
                    if sub[k]:
                        c = pc.Pyclipper()
                        c.AddPaths(_union(sub[k]), pc.PT_SUBJECT, True)
                        c.AddPaths(disc, pc.PT_CLIP, True)
                        res = c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO)
                        plates[k].extend([[(x + int(dx[k] * SC), y + int(dy[k] * SC)) for x, y in p] for p in res])
    else:
        for k in range(3):
            t = k / 2
            r = H * (0.07 + 0.05 * t)
            n = int(W / (r * 2.7)) + 2
            off = rng.uniform(0, r * 2.7)
            for i in range(n):
                cx = i * r * 2.7 - off
                g = _bust(rng, cx, H * (0.22 + 0.33 * t) + r, r)
                g["body"] = [(x, H * 1.2 if y > g["ys"] + r else y) for x, y in g["body"]]
                _riso_bust(rng, g, plates, dark, light, mid, dx, dy)
    plates = [_union(p) for p in plates]
    if halftone:
        key = plates.pop()
        plates = [_halftone_plate(rng, W, H, P, ang) for P, ang in zip(plates, (75, 15, 0))]
        _draw_regions(doc, W, H, plates, inks, paper, "multiply")
        doc.layer("Key")
        if key:
            from .overprint import _to_path
            doc.add("Key", Shape(evenodd=False, path=_to_path(key), fill="#231F20"))
        seal(doc, W, H)
        return doc, _info("halftone_people", inks, paper, layout)
    _draw_regions(doc, W, H, plates, inks, paper, "multiply")
    # paper grain: tiny specks of paper over the ink
    doc.layer("Grain")
    for _ in range(int(2600 * W * H / 4800 / 3600)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Grain", Shape(circle(x, y, m * rng.uniform(0.0007, 0.0018)), fill=paper))
    seal(doc, W, H)
    return doc, _info("riso_people", inks, paper, layout)


# ---------------------------------------------------------------- abstract portraits
def _arch(x0, y0, x1, y1, n=24):
    """A tall arch: a half circle on top of a rectangle."""
    r = (x1 - x0) / 2
    top = [(x0 + r + math.cos(math.pi + math.pi * i / n) * r, y0 + r + math.sin(math.pi + math.pi * i / n) * r) for i in range(n + 1)]
    return top + [(x1, y1), (x0, y1)]


def _abstract_bust(rng, cx, hy, r, plates, dark, mid, light, feat):
    """One portrait reduced to a few big flat shapes, each printed slightly out of place, so it reads as a collage:
    a two-tone split face, a hair shape, an echo of the head in another ink, and a handful of bold features."""
    fd = dark if feat is None else feat
    j = lambda: (rng.uniform(-0.2, 0.2) * r, rng.uniform(-0.16, 0.16) * r)    # every shape its own slip

    def put(pts, i, slip=True):
        ox, oy = j() if slip else (0, 0)
        plates[i].extend(_poly([(x + ox, y + oy) for x, y in pts]))

    def line(pts, i, w):
        plates[i].extend(_offset_line(pts, w))
    rx = r * rng.uniform(0.78, 0.92)
    ys = hy + r * 1.35
    bw = r * rng.uniform(1.4, 1.9)
    sil = _poly(_ell(cx, hy, rx * 1.15, r * 1.12)) + _poly(_arch(cx - bw * 1.1, ys - r * 0.1, cx + bw * 1.1, hy + r * 6))
    shirt = rng.choice([mid, dark])
    body = rng.choice(["arch", "slope", "round"])
    if body == "arch":
        put(_arch(cx - bw, ys, cx + bw, hy + r * 6), shirt)
    elif body == "slope":
        put([(cx - r * 0.4, ys - r * 0.05), (cx + r * 0.4, ys - r * 0.05), (cx + bw * 1.15, ys + r * 1.6), (cx + bw * 1.15, hy + r * 6),
             (cx - bw * 1.15, hy + r * 6), (cx - bw * 1.15, ys + r * 1.6)], shirt)
    else:
        put(_ell(cx, ys + r * 2.4, bw * 1.1, r * 2.6), shirt)
    if rng.random() < 0.5:                             # a second ink over half the body
        s_ = rng.choice((-1, 1))
        put([(cx, ys - r * 0.2), (cx + s_ * bw * 1.3, ys - r * 0.2), (cx + s_ * bw * 1.3, hy + r * 6), (cx, hy + r * 6)],
            light if shirt != light else mid)
    put([(cx - r * 0.3, hy + r * 0.6), (cx + r * 0.3, hy + r * 0.6), (cx + r * 0.32, ys + r * 0.3), (cx - r * 0.32, ys + r * 0.3)], light)
    hair_ink = rng.choice([k for k in (dark, mid) if k != shirt] + [dark])
    hk = rng.choice(["cap", "cloud", "long", "bun", "side", "none"])
    if hk in ("cloud", "long"):                        # hair behind the head, cut away where the face is
        shape = _ell(cx + rng.uniform(-0.2, 0.2) * r, hy - r * 0.35, rx * 1.55, r * 1.3) if hk == "cloud" else \
            _arch(cx - rx * 1.25, hy - r * 1.15, cx + rx * 1.25, hy + r * 1.8)
        ox, oy = j()
        plates[hair_ink].extend(_knock(_poly([(x + ox, y + oy) for x, y in shape]), _poly(_ell(cx, hy, rx, r))))
    elif hk == "bun":
        put(_ell(cx, hy - r * 1.25, r * 0.45, r * 0.45), hair_ink)
    # the face, then a second ink over part of it (left, right, top or a diagonal)
    put(_ell(cx, hy, rx, r), light, slip=False)
    split = rng.choice(["left", "right", "diag", "lower"])
    half = {"left": lambda a: math.cos(a) < 0, "right": lambda a: math.cos(a) > 0}
    if split in half:
        pts = [(cx, hy - r)] + [p for p in _ell(cx, hy, rx, r, n=48) if half[split](math.atan2(p[1] - hy, p[0] - cx))] + [(cx, hy + r)]
        pts = sorted(pts, key=lambda q: math.atan2(q[1] - hy, q[0] - cx))
        put(pts, mid)
    elif split == "diag":
        import pyclipper as pc
        from .overprint import SC
        c = pc.Pyclipper()
        c.AddPaths(_poly(_ell(cx, hy, rx, r)), pc.PT_SUBJECT, True)
        s_ = rng.choice((-1, 1))
        c.AddPaths(_poly([(cx - 3 * r, hy + s_ * 2 * r), (cx + 3 * r, hy - s_ * 2 * r), (cx + 3 * r, hy + 3 * r), (cx - 3 * r, hy + 3 * r)]), pc.PT_CLIP, True)
        plates[mid].extend(c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO))
    else:
        put(_ell(cx, hy + r * 0.55, rx * 0.9, r * 0.45), mid)
    if hk == "cap":
        put(_ell(cx, hy - r * 0.15, rx * 1.12, r * 1.0, math.pi, 2 * math.pi, 24), hair_ink)
    elif hk == "side":
        s_ = rng.choice((-1, 1))
        put([(cx - s_ * rx * 1.1, hy + r * 0.3)] + _ell(cx, hy - r * 0.1, rx * 1.12, r * 1.02, math.pi * (1.0 if s_ > 0 else 0.5), math.pi * (1.5 if s_ > 0 else 1.0) + math.pi * 0.5, 20)
            + [(cx + s_ * rx * 0.2, hy - r * 0.3)], hair_ink)
    if rng.random() < 0.45:                            # an echo of the head in another ink, off to one side
        ox, oy = rng.choice((-1, 1)) * r * rng.uniform(0.25, 0.5), -r * rng.uniform(0.05, 0.3)
        plates[rng.choice([dark, mid])].extend(_poly([(x + ox, y + oy) for x, y in _ell(cx, hy, rx * 0.9, r * 0.9, n=48)]))
    # no drawn features: at most one simple shape in a colour, or nothing at all
    fk = rng.choice(["none", "none", "dot", "dots", "moon", "oval", "bar", "cheek"])
    ink = rng.choice([dark, mid])
    ey = hy + r * rng.uniform(-0.05, 0.15)
    sp = rx * 0.42
    if fk == "dot":
        x = cx + rng.choice((-1, 1)) * sp
        put(_ell(x, ey, r * 0.17, r * 0.17, n=24), ink)
    elif fk == "dots":
        for s_ in (-1, 1):
            put(_ell(cx + s_ * sp, ey, r * 0.11, r * 0.11, n=20), ink)
    elif fk == "moon":
        a0 = rng.choice([0.0, math.pi])
        put(_ell(cx + rng.choice((-1, 1)) * sp * 0.8, ey, r * 0.3, r * 0.3, a0, a0 + math.pi, 20), ink)
    elif fk == "oval":
        put(_ell(cx + rng.uniform(-0.15, 0.15) * r, hy + r * 0.58, r * 0.26, r * 0.11, n=24), ink)
    elif fk == "bar":
        x = cx + rng.uniform(-0.2, 0.2) * r
        put([(x - r * 0.06, hy - r * 0.45), (x + r * 0.06, hy - r * 0.45), (x + r * 0.06, hy + r * 0.4), (x - r * 0.06, hy + r * 0.4)], ink)
    elif fk == "cheek":
        put(_ell(cx + rng.choice((-1, 1)) * rx * 0.5, hy + r * 0.35, r * 0.22, r * 0.22, n=24), mid)
    return sil


def _abstract_page(rng, W, H, plates, dark, mid, light, feat, layout):
    """Big colour blocks across the page, then one to six abstract portraits over them."""
    m = min(W, H)
    for _ in range(rng.randint(2, 3) if layout != "abs_grid" else 0):   # backdrop blocks that run through the portraits
        k = rng.choice(["half", "band", "quarter", "disc", "stripes"])
        ink = rng.choice([mid, dark, light])
        if k == "half":
            side = rng.choice(["l", "r", "t", "b"])
            R = m * rng.uniform(0.35, 0.6)
            cx, cy = {"l": (0, H * rng.uniform(0.3, 0.7)), "r": (W, H * rng.uniform(0.3, 0.7)),
                      "t": (W * rng.uniform(0.3, 0.7), 0), "b": (W * rng.uniform(0.3, 0.7), H)}[side]
            plates[ink].extend(_poly(_ell(cx, cy, R, R, n=60)))
        elif k == "band":
            x = W * rng.uniform(0.1, 0.8)
            w = W * rng.uniform(0.08, 0.2)
            plates[ink].extend(_poly([(x, 0), (x + w, 0), (x + w, H), (x, H)]))
        elif k == "quarter":
            corner = rng.choice([(0, 0), (W, 0), (0, H), (W, H)])
            R = m * rng.uniform(0.4, 0.7)
            plates[ink].extend(_poly(_ell(corner[0], corner[1], R, R, n=60)))
        elif k == "disc":
            R = m * rng.uniform(0.2, 0.32)
            plates[ink].extend(_poly(_ell(W * rng.uniform(0.2, 0.8), H * rng.uniform(0.2, 0.6), R, R, n=60)))
        else:
            n = rng.randint(4, 7)
            y0 = H * rng.uniform(0.0, 0.5)
            h = H * rng.uniform(0.025, 0.045)
            for i in range(n):
                y = y0 + i * h * 2
                plates[ink].extend(_poly([(0, y), (W, y), (W, y + h), (0, y + h)]))
    if layout == "abs_single":
        r = H * 0.25
        specs = [(W * rng.uniform(0.38, 0.62), H * 0.38, r)]
    elif layout == "abs_duo":
        r = min(W * 0.16, H * 0.22)
        specs = [(W * 0.32, H * 0.42, r), (W * 0.68, H * 0.42 + rng.uniform(-0.1, 0.1) * r, r)]
    elif layout == "abs_trio":
        r = min(W * 0.11, H * 0.2)
        specs = [(W * (0.2 + 0.3 * i), H * 0.45 + (r * 0.3 if i == 1 else 0), r) for i in range(3)]
    else:
        nc, nr = (3, 2) if W >= H else (2, 3)
        cw, ch = W / nc, H / nr
        r = min(cw, ch) * 0.2
        specs = []
        for jy in range(nr):
            for ix in range(nc):
                specs.append((cw * (ix + 0.5), ch * jy + ch * 0.4, r))
        from .overprint import _union
    for cx, hy, r in specs:
        if layout == "abs_grid":
            sub = [[] for _ in plates]
            sil = _abstract_bust(rng, cx, hy, r, sub, dark, mid, light, feat)
            ix, jy = int(cx // (W / (3 if W >= H else 2))), int(hy // (H / (2 if W >= H else 3)))
            cw, ch = W / (3 if W >= H else 2), H / (2 if W >= H else 3)
            box = _poly([(cw * ix + m * 0.012, ch * jy + m * 0.012), (cw * (ix + 1) - m * 0.012, ch * jy + m * 0.012),
                         (cw * (ix + 1) - m * 0.012, ch * (jy + 1) - m * 0.012), (cw * ix + m * 0.012, ch * (jy + 1) - m * 0.012)])
            import pyclipper as pc
            tile = rng.choice([mid, dark, light])
            sub[tile].extend(_knock(box, sil))          # the tile printed around the portrait, not under it
            for k in range(len(plates)):
                if sub[k]:
                    c = pc.Pyclipper()
                    c.AddPaths(_union(sub[k]), pc.PT_SUBJECT, True)
                    c.AddPaths(box, pc.PT_CLIP, True)
                    plates[k].extend(c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO))
        else:
            sub = [[] for _ in plates]
            _abstract_bust(rng, cx, hy, r, sub, dark, mid, light, feat)
            if rng.random() < 0.5:                       # sliced into strips, each nudged along
                import pyclipper as pc
                from .overprint import _union, SC
                n = rng.choice([2, 3, 4])
                vert = rng.random() < 0.6
                x0, x1, y0, y1 = cx - r * 3, cx + r * 3, hy - r * 2.5, H * 1.2
                for i in range(n):
                    if vert:
                        a_, b_ = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                        box = _poly([(a_, -H), (b_, -H), (b_, H * 2), (a_, H * 2)])
                        if i == 0:
                            box = _poly([(-W, -H), (b_, -H), (b_, H * 2), (-W, H * 2)])
                        if i == n - 1:
                            box = _poly([(a_, -H), (W * 2, -H), (W * 2, H * 2), (a_, H * 2)])
                        sx, sy = 0, rng.uniform(-0.25, 0.25) * r
                    else:
                        a_, b_ = y0 + (r * 4) * i / n, y0 + (r * 4) * (i + 1) / n
                        box = _poly([(-W, a_ if i else -H), (W * 2, a_ if i else -H), (W * 2, b_ if i < n - 1 else H * 2), (-W, b_ if i < n - 1 else H * 2)])
                        sx, sy = rng.uniform(-0.3, 0.3) * r, 0
                    for k in range(len(plates)):
                        if sub[k]:
                            c = pc.Pyclipper()
                            c.AddPaths(_union(sub[k]), pc.PT_SUBJECT, True)
                            c.AddPaths(box, pc.PT_CLIP, True)
                            plates[k].extend(_shift(c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO), sx, sy))
            else:
                for k in range(len(plates)):
                    plates[k].extend(sub[k])


def _halftone_plate(rng, W, H, polys, ang_deg):
    """A solid plate turned into round halftone dots on a screen at the given angle. The dots grow towards one side
    of the page, so each colour shades from light to full, like an old print."""
    import numpy as np
    from PIL import Image, ImageDraw
    import pyclipper as pc
    from .overprint import SC, _union
    if not polys:
        return []
    sp = min(W, H) / 105
    sc = 4.0 / sp                                       # mask resolution: four pixels per screen step
    mw, mh = int(W * sc) + 2, int(H * sc) + 2
    img = Image.new("1", (mw, mh), 0)
    dr = ImageDraw.Draw(img)
    for p in sorted(polys, key=lambda q: -abs(pc.Area(q))):
        dr.polygon([(x / SC * sc, y / SC * sc) for x, y in p], fill=1 if pc.Orientation(p) else 0)
    mask = np.array(img, bool)
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    g = rng.uniform(0, 2 * math.pi)
    gx, gy = math.cos(g), math.sin(g)
    n = int(math.hypot(W, H) / sp / 2) + 3
    dots = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x = W / 2 + (i * ca - j * sa) * sp
            y = H / 2 + (i * sa + j * ca) * sp
            if not (-sp < x < W + sp and -sp < y < H + sp):
                continue
            px, py = int(x * sc), int(y * sc)
            if not (0 <= px < mw and 0 <= py < mh) or not mask[py, px]:
                continue
            t = ((x - W / 2) * gx + (y - H / 2) * gy) / math.hypot(W, H) + 0.5
            dens = 0.22 + 0.78 * min(1.0, max(0.0, t)) ** 0.8
            rad = sp * 0.5 * math.sqrt(dens) * 1.18
            dots.append([(int((x + rad * math.cos(2 * math.pi * k / 14)) * SC), int((y + rad * math.sin(2 * math.pi * k / 14)) * SC)) for k in range(14)])
    return _union(dots)


def halftone_people(rng, W, H, pal):
    return riso_people(rng, W, H, pal, halftone=True)


GENERATORS = {"riso_people": riso_people, "halftone_people": halftone_people}
