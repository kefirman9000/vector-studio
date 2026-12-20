"""Isometric scenes, batch five: presents and parties.
  iso_gifts     - a set of six isometric gift boxes (cube, tall, flat, round hat box...) with ribbons and bows,
                  or the same presents stacked on a round podium
  iso_xmas_tree - a decorated Christmas tree on a round snowy platform with presents around it
  iso_birthday  - a layered birthday cake with candles, presents and balloons on a round platform
"""
import math

from .core import Shape, polygon, circle, ellipse, shade, mix, rect
from .iso import Scene, P, _frame, C30, S30
from .iso2 import _iinfo

PAPERS = [["#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#FFB703", "#2A9D8F"],
          ["#FF8FAB", "#CDB4DB", "#A2D2FF", "#FFD6A5", "#B9FBC0", "#FFC8DD"],
          ["#C1121F", "#2D6A4F", "#D4A84B", "#F2E8D5", "#1B4332", "#9D0208"],
          ["#7B2CBF", "#FF9E00", "#00B4D8", "#F15BB5", "#06D6A0", "#FEE440"]]
BGS = ["#FDF6EC", "#EAF4F4", "#F3EFFA", "#FFF0F3", "#E8F1FB"]


def _bow(it, x, y, s, col):
    """A bow standing on a box top, in screen space: two upright loops leaning out, two short tails and a knot."""
    dark = shade(col, -0.28)
    for sd in (-1, 1):
        it.add("Bows", Shape(polygon([(x + sd * s * 0.05, y), (x + sd * s * 0.42, y + s * 0.32), (x + sd * s * 0.28, y + s * 0.4)]), fill=dark))
    for sd in (-1, 1):
        # a teardrop loop from the knot up and out
        loop = []
        for j in range(33):
            t = math.tau * j / 32
            lx = math.cos(t) * s * 0.36
            ly = math.sin(t) * s * 0.26
            a = sd * 0.75                              # lean outwards
            loop.append((x + sd * s * 0.36 + lx * math.cos(a) - ly * math.sin(a), y - s * 0.3 + lx * math.sin(a) + ly * math.cos(a)))
        it.add("Bows", Shape(polygon(loop), fill=col if sd < 0 else shade(col, -0.12)))
        hole = [(x + sd * s * 0.36 + (math.cos(t) * s * 0.17) * math.cos(sd * 0.75) - (math.sin(t) * s * 0.09) * math.sin(sd * 0.75),
                 y - s * 0.3 + (math.cos(t) * s * 0.17) * math.sin(sd * 0.75) + (math.sin(t) * s * 0.09) * math.cos(sd * 0.75))
                for t in [math.tau * j / 24 for j in range(24)]]
        it.add("Bows", Shape(polygon(hole), fill=dark))
    it.add("Bows", Shape(ellipse(x, y - s * 0.06, s * 0.15, s * 0.13), fill=shade(col, -0.05)))


def _gift(sc, u, v, z, du, dv, dz, paper, rib, pattern, bow=True):
    """An isometric wrapped present with a lid, a ribbon round every face and a bow on top."""
    lid = min(0.25, dz * 0.22)
    o = 0.06
    it = sc.box(u, v, z, du, dv, dz - lid, paper, "Gifts")
    # paper pattern on the two visible sides
    if pattern == "dots":
        for i in range(4):
            for j in range(3):
                for face in ("l", "r"):
                    if face == "l":
                        a = u + du * (0.12 + i * 0.25)
                        b = z + (dz - lid) * (0.2 + j * 0.3)
                        sc.quad(it, [(a, v + dv, b), (a + 0.08, v + dv, b), (a + 0.08, v + dv, b + 0.08), (a, v + dv, b + 0.08)], mix(paper, "#FFFFFF", 0.5))
                    else:
                        a = v + dv * (0.12 + i * 0.25)
                        b = z + (dz - lid) * (0.2 + j * 0.3)
                        sc.quad(it, [(u + du, a, b), (u + du, a + 0.08, b), (u + du, a + 0.08, b + 0.08), (u + du, a, b + 0.08)], shade(mix(paper, "#FFFFFF", 0.5), -0.2))
    elif pattern == "stripes":
        for i in range(6):
            a = u + du * (i / 6)
            sc.quad(it, [(a, v + dv, z), (a + du / 12, v + dv, z), (a + du / 12, v + dv, z + dz - lid), (a, v + dv, z + dz - lid)], mix(paper, "#FFFFFF", 0.35))
            a = v + dv * (i / 6)
            sc.quad(it, [(u + du, a, z), (u + du, a + dv / 12, z), (u + du, a + dv / 12, z + dz - lid), (u + du, a, z + dz - lid)], shade(mix(paper, "#FFFFFF", 0.35), -0.22))
    # ribbon down the middle of each side
    rw = min(du, dv) * 0.14
    sc.on_left(it, v + dv + 0.001, u + du / 2 - rw / 2, z, u + du / 2 + rw / 2, z + dz - lid, shade(rib, -0.12))
    sc.on_right(it, u + du + 0.001, v + dv / 2 - rw / 2, z, v + dv / 2 + rw / 2, z + dz - lid, shade(rib, -0.3))
    # the lid, a little wider, with its own ribbon cross on top
    sc.box(u - o, v - o, z + dz - lid, du + 2 * o, dv + 2 * o, lid, shade(paper, 0.04), "Gifts", it=it)
    zt = z + dz + 0.002
    sc.on_left(it, v + dv + o + 0.001, u + du / 2 - rw / 2, z + dz - lid, u + du / 2 + rw / 2, z + dz, shade(rib, -0.12))
    sc.on_right(it, u + du + o + 0.001, v + dv / 2 - rw / 2, z + dz - lid, v + dv / 2 + rw / 2, z + dz, shade(rib, -0.3))
    sc.on_top(it, zt, u + du / 2 - rw / 2, v - o, u + du / 2 + rw / 2, v + dv + o, rib)
    sc.on_top(it, zt, u - o, v + dv / 2 - rw / 2, u + du + o, v + dv / 2 + rw / 2, rib)
    if bow:
        x, y = P(u + du / 2, v + dv / 2, zt)
        it.grow(u, v, z, u + du, v + dv, z + dz + min(du, dv) * 0.5)
        _bow(it, x, y, min(du, dv) * 0.7, rib)
    return it


def _hatbox(sc, u, v, z, r, h, paper, rib):
    it = sc.cyl(u, v, z, r, h * 0.8, paper, "Gifts")
    sc.cyl(u, v, z + h * 0.8, r * 1.06, h * 0.2, shade(paper, 0.05), "Gifts", it=it)
    x, y = P(u, v, z + h)
    rx, ry = r * 1.06 * math.sqrt(2) * C30, r * 1.06 * math.sqrt(2) * S30
    it.add("Gifts", Shape(polygon([(x - rx * 0.12, y - ry), (x + rx * 0.12, y - ry), (x + rx * 0.12, y + ry), (x - rx * 0.12, y + ry)]), fill=rib))
    bx, by = P(u, v, z)
    it.add("Gifts", Shape(polygon([(bx - rx * 0.12, y + ry * 0.9), (bx + rx * 0.12, y + ry * 0.9), (bx + rx * 0.12, by + ry * 0.95), (bx - rx * 0.12, by + ry * 0.95)]),
                          fill=shade(rib, -0.15)))
    _bow(it, x, y, r * 1.1, rib)
    it.grow(u - r, v - r, z, u + r, v + r, z + h + r)
    return it


def _platform(sc, r, col, h=0.35):
    return sc.cyl(0, 0, -h, r, h, col, "Ground")


_FORCE = None     # for testing one layout


def iso_gifts(rng, W, H, pal=None, style="iso_gifts"):
    cols = rng.choice(PAPERS)
    bg = rng.choice(BGS)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    layout = _FORCE or rng.choice(["set", "pile"])
    pick = lambda i: (cols[i % len(cols)], cols[(i + 2) % len(cols)])
    shapes = [(1.4, 1.4, 1.4), (1.0, 1.0, 1.9), (1.8, 1.3, 0.7), (1.2, 1.2, 1.2), (1.5, 1.0, 1.1), "hat"]
    if layout == "set":
        for i, shp in enumerate(shapes):
            gu, gv = (i % 3) * 3.2, (i // 3) * 3.2
            paper, rib = pick(i)
            if rib == paper:
                rib = cols[(i + 3) % len(cols)]
            sh = sc.item(gu - 0.3, gv - 0.3, -0.01, gu + 2.3, gv + 2.3, -0.005)
            sc.quad(sh, [(gu - 0.2, gv - 0.2, 0), (gu + 2.1, gv - 0.2, 0), (gu + 2.1, gv + 2.1, 0), (gu - 0.2, gv + 2.1, 0)], shade(bg, -0.06), "Shadow")
            if shp == "hat":
                _hatbox(sc, gu + 0.95, gv + 0.95, 0, 0.85, 1.0, paper, rib)
            else:
                du, dv, dz = shp
                _gift(sc, gu + (1.9 - du) / 2, gv + (1.9 - dv) / 2, 0, du, dv, dz, paper, rib, rng.choice(["plain", "dots", "stripes"]))
    else:
        _platform(sc, 4.2, shade(bg, -0.08))
        spots = [(-2.2, -0.6, 0, (1.6, 1.6, 1.3)), (-0.4, -2.3, 0, (1.4, 1.4, 1.0)), (0.6, 0.6, 0, (1.7, 1.7, 1.6)),
                 (-1.5, 1.4, 0, (1.2, 1.2, 0.8)), (1.6, -1.6, 0, (1.2, 1.2, 1.9)), (0.9, 0.9, 1.6, (1.1, 1.1, 0.9))]
        for i, (gu, gv, gz, (du, dv, dz)) in enumerate(spots):
            paper, rib = pick(i)
            if rib == paper:
                rib = cols[(i + 3) % len(cols)]
            _gift(sc, gu, gv, gz, du, dv, dz, paper, rib, rng.choice(["plain", "dots", "stripes"]))
        _hatbox(sc, 2.3, 1.9, 0, 0.7, 0.9, cols[4 % len(cols)], cols[0])
    sc.render(doc, box, fill=0.9)
    title_motifs = ["gift boxes", "presents", "ribbons and bows"]
    return doc, _iinfo(style, "Isometric Gift Boxes Set" if layout == "set" else "Pile Of Isometric Gift Boxes", title_motifs,
                       ["gift", "present", "box", "birthday", "christmas", "holiday", "surprise", "ribbon", "bow", "celebration"],
                       cols[:4], bg, ("Holidays", "Objects"))


def iso_xmas_tree(rng, W, H, pal=None, style="iso_xmas_tree"):
    cols = rng.choice(PAPERS)
    bg = rng.choice(["#E8F1FB", "#FDF6EC", "#16324F", "#1B2A41"])
    doc, box = _frame(W, H, bg)
    sc = Scene()
    _platform(sc, 4.4, "#FFFFFF" if bg.startswith("#1") else "#F4F7FA", 0.45)
    green = rng.choice(["#2D6A4F", "#40916C", "#1B4332"])
    # the tree: three stacked cones, drawn as one item so presents in front sort over it
    it = sc.item(-1.6, -1.6, 0, 1.6, 1.6, 5.8)
    sc.box(-0.18, -0.18, 0, 0.36, 0.36, 0.7, "#7A5236", "Tree", it=it)
    for j, (zb, rr, hh) in enumerate([(0.6, 1.9, 2.0), (1.8, 1.5, 1.9), (3.0, 1.1, 2.0)]):
        bx, by = P(0, 0, zb)
        ax, ay = P(0, 0, zb + hh)
        w = rr * math.sqrt(2) * C30
        ry = rr * math.sqrt(2) * S30
        base = [(bx + w * math.cos(t), by + ry * math.sin(t)) for t in [math.pi * k / 24 for k in range(25)]]
        it.add("Tree", Shape(polygon([(ax, ay)] + base[12:]), fill=shade(green, -0.15)))
        it.add("Tree", Shape(polygon([(ax, ay)] + base[:13]), fill=green))
        for k in range(6):                            # baubles
            t = math.pi * (0.1 + 0.8 * k / 5)
            fx = bx + w * 0.85 * math.cos(t)
            fy = by + ry * 0.85 * math.sin(t) - hh * 0.15
            it.add("Tree", Shape(circle(fx, fy, rr * 0.13), fill=cols[(j * 3 + k) % len(cols)]))
    sx, sy = P(0, 0, 5.15)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = 0.45 if k % 2 == 0 else 0.2
        pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr))
    it.add("Tree", Shape(polygon(pts), fill="#FFD166"))
    spots = [(1.6, 0.2, (1.1, 1.1, 1.0)), (0.3, 1.7, (1.3, 1.0, 0.7)), (1.9, 1.7, (0.9, 0.9, 1.3)), (-1.5, 2.0, (1.0, 1.0, 0.8)),
             (2.2, -1.5, (1.0, 1.2, 0.75))]
    for i, (gu, gv, (du, dv, dz)) in enumerate(spots):
        paper, rib = cols[i % len(cols)], cols[(i + 2) % len(cols)]
        _gift(sc, gu, gv, 0, du, dv, dz, paper, rib, rng.choice(["plain", "dots", "stripes"]))
    sc.render(doc, box, fill=0.9)
    if bg.startswith("#1"):
        for k in range(60):
            doc.add("Snow", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.002, 0.005) * H), fill="#FFFFFF"))
    return doc, _iinfo(style, "Isometric Christmas Tree With Presents", ["christmas tree", "presents", "ornaments"],
                       ["christmas", "christmas tree", "gift", "present", "holiday", "xmas", "winter", "festive", "decoration", "new year"],
                       [green] + cols[:3], bg, ("Holidays", "Objects"))


def iso_birthday(rng, W, H, pal=None, style="iso_birthday"):
    cols = rng.choice(PAPERS)
    bg = rng.choice(BGS)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    _platform(sc, 3.6, shade(bg, -0.07), 0.4)
    # the cake: three tiers with icing bands and candles on top
    cake = rng.choice(["#F7C6D0", "#FBE7C6", "#CDE7F0", "#8B5E3C"])
    icing = "#FFFFFF" if cake != "#FBE7C6" else "#F4A6B7"
    z = 0.0
    tiers = [(1.9, 1.0), (1.45, 0.9), (1.0, 0.8)]
    it = None
    for j, (r, h) in enumerate(tiers):
        it = sc.cyl(-0.6, -0.6, z, r, h, cake, "Cake", it=it)
        sc.cyl(-0.6, -0.6, z + h - 0.12, r * 1.02, 0.12, icing, "Cake", it=it)
        x, y = P(-0.6, -0.6, z + h * 0.45)
        rx, ry = r * math.sqrt(2) * C30, r * math.sqrt(2) * S30
        for k in range(9):
            t = math.pi * (0.08 + 0.84 * k / 8)
            it.add("Cake", Shape(circle(x + rx * math.cos(t), y + ry * math.sin(t), r * 0.08), fill=cols[(j + k) % len(cols)]))
        z += h
    tx, ty = P(-0.6, -0.6, z)
    for k in range(5):
        t = math.tau * k / 5 + 0.3
        cx_, cy_ = tx + 0.55 * math.cos(t), ty + 0.27 * math.sin(t)
        it.add("Cake", Shape(rect(cx_ - 0.05, cy_ - 0.55, 0.1, 0.55), fill=cols[k % len(cols)]))
        it.add("Cake", Shape(polygon([(cx_, cy_ - 0.85), (cx_ + 0.09, cy_ - 0.62), (cx_, cy_ - 0.55), (cx_ - 0.09, cy_ - 0.62)]), fill="#FFB703"))
    it.grow(-2.5, -2.5, 0, 1.3, 1.3, z + 1.0)
    for i, (gu, gv, (du, dv, dz)) in enumerate([(1.5, -0.9, (1.2, 1.2, 1.0)), (-0.4, 1.6, (1.0, 1.4, 0.7)), (1.4, 1.2, (0.9, 0.9, 1.2))]):
        paper, rib = cols[(i + 1) % len(cols)], cols[(i + 3) % len(cols)]
        _gift(sc, gu, gv, 0, du, dv, dz, paper, rib, rng.choice(["plain", "dots", "stripes"]))
    # balloons on strings, tied to the present on the right
    bx, by = P(1.95, -0.3, 1.0)
    for k in range(3):
        ex, ey = bx - 0.8 + k * 0.8, by - 6.2 - (k % 2) * 0.7
        c = cols[(k * 2) % len(cols)]
        sc.back.append(("Balloons", Shape(polygon([(bx, by), (ex, ey + 0.95)], closed=False), stroke="#8A8F98", width=0.04)))
        sc.back.append(("Balloons", Shape(ellipse(ex, ey, 0.75, 0.95), fill=c)))
        sc.back.append(("Balloons", Shape(ellipse(ex - 0.25, ey - 0.35, 0.16, 0.24), fill=mix(c, "#FFFFFF", 0.5))))
        sc.back.append(("Balloons", Shape(polygon([(ex - 0.1, ey + 1.05), (ex + 0.1, ey + 1.05), (ex, ey + 0.92)]), fill=c)))
    sc.render(doc, box, fill=0.9)
    return doc, _iinfo(style, "Isometric Birthday Cake With Presents And Balloons", ["birthday cake", "presents", "balloons"],
                       ["birthday", "cake", "party", "celebration", "gift", "balloons", "candles", "anniversary", "surprise", "dessert"],
                       [cake] + cols[:3], bg, ("Holidays", "Objects"))


STYLES = {"iso_gifts": "Gift boxes set or pile (isometric)", "iso_xmas_tree": "Christmas tree with presents (isometric)",
          "iso_birthday": "Birthday cake, presents and balloons (isometric)"}
GENERATORS = {"iso_gifts": iso_gifts, "iso_xmas_tree": iso_xmas_tree, "iso_birthday": iso_birthday}
