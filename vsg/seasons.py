"""Seasonal packs: motifs, palettes, keywords and a make-ahead calendar.

Stock buyers shop for seasonal content weeks to months early, so the calendar
suggests seasons whose peak is 1-3 months away.
"""
import math

from .core import Path, polygon, rect, circle, ellipse, star, smooth_closed, smooth_open, arc

# ---------------------------------------------------------------- motifs
# Centered at (0, 0), about 1 unit across. Roles: fill (main color), accent
# (second color), ink (high-contrast color), light (light color), leaf (green),
# line / inkline (strokes), thick (heavy stroke), vein (background-colored stroke).


def mo_tree(rot=0):
    body = polygon([(0, -0.5), (0.27, -0.12), (0.14, -0.12), (0.4, 0.28), (-0.4, 0.28), (-0.14, -0.12), (-0.27, -0.12)])
    return [("leaf", body), ("ink", rect(-0.06, 0.28, 0.12, 0.16)), ("accent", star(0, -0.5, 0.11, 0.05, 5))], "christmas trees"


def mo_ornament(rot=0):
    out = [("fill", circle(0, 0.08, 0.36)), ("ink", rect(-0.09, -0.36, 0.18, 0.1))]
    for x, y in ((-0.14, 0.02), (0.14, 0.02), (0, 0.2), (0, -0.14)):
        out.append(("light", circle(x, y, 0.055)))
    return out, "christmas ornaments"


def mo_gift(rot=0):
    return [("fill", rect(-0.36, -0.14, 0.72, 0.56)), ("accent", rect(-0.07, -0.14, 0.14, 0.56)),
            ("fill", rect(-0.42, -0.3, 0.84, 0.17)), ("accent", rect(-0.07, -0.3, 0.14, 0.17)),
            ("accent", ellipse(-0.13, -0.37, 0.13, 0.07, 0.3)), ("accent", ellipse(0.13, -0.37, 0.13, 0.07, -0.3))], "gift boxes"


def mo_candy(rot=0):
    p = Path().M(0.12, 0.5).L(0.12, -0.2).C(0.12, -0.5, -0.28, -0.5, -0.28, -0.2)
    return [("thick", p.rotate(rot * 0.3, 0, 0))], "candy canes"


def mo_snowflake(rot=0):
    out = []
    for k in range(3):
        a = rot + k * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        out.append(("line", polygon([(0.48 * ca, 0.48 * sa), (-0.48 * ca, -0.48 * sa)], closed=False)))
        for sgn in (1, -1):
            bx, by = sgn * 0.3 * ca, sgn * 0.3 * sa
            for d in (0.75, -0.75):
                b = a + (math.pi if sgn > 0 else 0) + d
                out.append(("line", polygon([(bx, by), (bx + 0.14 * math.cos(b), by + 0.14 * math.sin(b))], closed=False)))
    return out, "snowflakes"


def mo_star(rot=0):
    return [("accent", star(0, 0, 0.45, 0.2, 5, -math.pi / 2 + rot * 0.3))], "stars"


def mo_dot(rot=0):
    return [("accent", circle(0, 0, 0.22))], "dots"


def mo_heart(rot=0):
    p = Path().M(0, 0.45)
    p.C(-0.1, 0.38, -0.55, 0.1, -0.55, -0.15).C(-0.55, -0.38, -0.38, -0.5, -0.22, -0.5)
    p.C(-0.1, -0.5, -0.02, -0.43, 0, -0.32).C(0.02, -0.43, 0.1, -0.5, 0.22, -0.5)
    p.C(0.38, -0.5, 0.55, -0.38, 0.55, -0.15).C(0.55, 0.1, 0.1, 0.38, 0, 0.45).Z()
    return [("fill", p.rotate(rot * 0.4, 0, 0))], "hearts"


def mo_envelope(rot=0):
    body = rect(-0.42, -0.28, 0.84, 0.56)
    flap = polygon([(-0.42, -0.28), (0, 0.06), (0.42, -0.28)], closed=False)
    h = mo_heart()[0][0][1].scale(0.28).translate(0, 0.1)
    return [("light", body), ("inkline", body), ("inkline", flap), ("fill", h)], "love letters"


def mo_egg(rot=0):
    out = [("fill", ellipse(0, 0.04, 0.3, 0.42).rotate(rot * 0.3, 0, 0))]
    for x, y in ((-0.12, -0.08), (0.12, -0.08), (0, 0.12), (-0.13, 0.26), (0.13, 0.26)):
        out.append(("light", circle(x, y, 0.05).rotate(rot * 0.3, 0, 0)))
    return out, "easter eggs"


def mo_bunny(rot=0):
    return [("fill", ellipse(-0.12, -0.24, 0.09, 0.26, -0.15)), ("fill", ellipse(0.12, -0.24, 0.09, 0.26, 0.15)),
            ("light", ellipse(-0.12, -0.24, 0.04, 0.17, -0.15)), ("light", ellipse(0.12, -0.24, 0.04, 0.17, 0.15)),
            ("fill", circle(0, 0.16, 0.27)), ("ink", circle(-0.09, 0.12, 0.03)), ("ink", circle(0.09, 0.12, 0.03))], "bunnies"


def mo_tulip(rot=0):
    p = Path().M(-0.25, -0.35).L(-0.12, -0.2).L(0, -0.4).L(0.12, -0.2).L(0.25, -0.35)
    p.C(0.3, -0.05, 0.18, 0.08, 0, 0.08).C(-0.18, 0.08, -0.3, -0.05, -0.25, -0.35).Z()
    stem = polygon([(0, 0.08), (0, 0.5)], closed=False)
    leaf = Path().M(0, 0.4).C(0.12, 0.2, 0.28, 0.18, 0.32, 0.22).C(0.25, 0.35, 0.12, 0.42, 0, 0.4).Z()
    r = rot * 0.2
    return [("fill", p.rotate(r, 0, 0)), ("leafline", stem.rotate(r, 0, 0)), ("leaf", leaf.rotate(r, 0, 0))], "tulips"


def mo_flower(rot=0):
    out = []
    for k in range(5):
        a = rot + k * math.tau / 5
        out.append(("fill", ellipse(0.26 * math.cos(a), 0.26 * math.sin(a), 0.22, 0.16, a)))
    out.append(("accent", circle(0, 0, 0.13)))
    return out, "flowers"


def mo_daisy(rot=0):
    out = []
    for k in range(10):
        a = rot + k * math.tau / 10
        out.append(("light", ellipse(0.3 * math.cos(a), 0.3 * math.sin(a), 0.22, 0.07, a)))
    out.append(("accent", circle(0, 0, 0.12)))
    return out, "daisies"


def mo_leaf(rot=0):
    p = Path().M(0, -0.55).C(0.32, -0.3, 0.32, 0.25, 0, 0.55).C(-0.32, 0.25, -0.32, -0.3, 0, -0.55).Z()
    vein = polygon([(0, -0.35), (0, 0.42)], closed=False)
    return [("leaf", p.rotate(rot, 0, 0)), ("vein", vein.rotate(rot, 0, 0))], "leaves"


def mo_maple(rot=0):
    pts = []
    n = 5
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n
        r = 0.46 if i % 2 == 0 else 0.2
        pts.append((r * math.cos(a), r * math.sin(a) - 0.04))
    body = smooth_closed(pts, tension=0.45)
    stem = polygon([(0, 0.1), (0.06, 0.52)], closed=False)
    return [("fill", body.rotate(rot, 0, 0)), ("inkline", stem.rotate(rot, 0, 0))], "autumn leaves"


def mo_acorn(rot=0):
    nut = ellipse(0, 0.12, 0.22, 0.3)
    cap = arc(0, -0.04, 0.29, math.pi, math.tau).Z()
    return [("fill", nut.rotate(rot * 0.3, 0, 0)), ("accent", cap.rotate(rot * 0.3, 0, 0)),
            ("inkline", polygon([(0, -0.33), (0.05, -0.45)], closed=False).rotate(rot * 0.3, 0, 0))], "acorns"


def mo_mushroom(rot=0):
    cap = arc(0, 0.02, 0.42, math.pi, math.tau).Z()
    return [("light", rect(-0.11, 0.0, 0.22, 0.38)), ("fill", cap), ("light", circle(-0.18, -0.14, 0.06)),
            ("light", circle(0.05, -0.25, 0.07)), ("light", circle(0.22, -0.1, 0.05))], "mushrooms"


def mo_sun(rot=0):
    out = [("fill", circle(0, 0, 0.24))]
    for k in range(8):
        a = rot + k * math.tau / 8
        out.append(("accent", polygon([(0.32 * math.cos(a - 0.18), 0.32 * math.sin(a - 0.18)),
                                       (0.5 * math.cos(a), 0.5 * math.sin(a)),
                                       (0.32 * math.cos(a + 0.18), 0.32 * math.sin(a + 0.18))])))
    return out, "suns"


def mo_watermelon(rot=0):
    rind = arc(0, -0.15, 0.46, 0, math.pi).Z()
    flesh = arc(0, -0.15, 0.38, 0, math.pi).Z()
    out = [("leaf", rind.rotate(rot * 0.3, 0, 0)), ("fill", flesh.rotate(rot * 0.3, 0, 0))]
    for x, y in ((-0.15, 0.0), (0.0, 0.08), (0.15, 0.0)):
        out.append(("ink", ellipse(x, y, 0.03, 0.05).rotate(rot * 0.3, 0, 0)))
    return out, "watermelons"


def mo_icecream(rot=0):
    return [("accent", polygon([(-0.2, -0.02), (0.2, -0.02), (0, 0.55)])),
            ("fill", circle(0, -0.18, 0.24)), ("light", circle(0.08, -0.26, 0.05))], "ice cream cones"


def mo_pumpkin(rot=0):
    return [("leaf", rect(-0.04, -0.4, 0.08, 0.16)),
            ("fill", ellipse(-0.18, 0.08, 0.22, 0.32)), ("fill", ellipse(0.18, 0.08, 0.22, 0.32)),
            ("fillvein", ellipse(0, 0.08, 0.22, 0.34))], "pumpkins"


def mo_bat(rot=0):
    half = [(0.05, -0.2), (0.09, -0.08), (0.24, -0.14), (0.52, -0.22), (0.46, 0.02), (0.36, 0.0),
            (0.28, 0.13), (0.18, 0.05), (0.09, 0.16), (0, 0.11)]
    pts = half + [(-x, y) for x, y in reversed(half[:-1])]
    return [("ink", polygon(pts).rotate(rot * 0.3, 0, 0))], "bats"


def mo_ghost(rot=0):
    p = Path().M(-0.3, 0.45).L(-0.3, -0.1).C(-0.3, -0.42, 0.3, -0.42, 0.3, -0.1).L(0.3, 0.45)
    p.L(0.2, 0.36).L(0.1, 0.45).L(0, 0.36).L(-0.1, 0.45).L(-0.2, 0.36).Z()
    r = rot * 0.25
    return [("light", p.rotate(r, 0, 0)), ("dark", ellipse(-0.1, -0.08, 0.045, 0.075).rotate(r, 0, 0)),
            ("dark", ellipse(0.1, -0.08, 0.045, 0.075).rotate(r, 0, 0))], "ghosts"


def crescent(R=0.45, a=1.1, cx=0.25):
    """Crescent opening to the right: outer arc through the left side, inner arc back."""
    p = Path()
    arc(0, 0, R, -a, a - math.tau, path=p)
    bx, by = R * math.cos(a) - cx, R * math.sin(a)
    r2 = math.hypot(bx, by)
    bb = math.atan2(by, bx)
    arc(cx, 0, r2, bb, math.tau - bb, path=p, move=False)
    return p.Z()


def mo_moon(rot=0):
    return [("accent", crescent().rotate(-0.5 + rot * 0.2, 0, 0))], "moons"


# ---------------------------------------------------------------- international holiday motifs

def mo_lantern(rot=0):
    r = rot * 0.15
    out = [("accent", rect(-0.14, -0.48, 0.28, 0.08)), ("accent", rect(-0.14, 0.32, 0.28, 0.08)),
           ("fill", ellipse(0, -0.04, 0.3, 0.34)), ("vein", ellipse(0, -0.04, 0.12, 0.34)),
           ("accent", polygon([(0, 0.4), (0, 0.55)], closed=False)), ("inkline", polygon([(0, -0.48), (0, -0.56)], closed=False))]
    return [(k, p.rotate(r, 0, 0)) for k, p in out], "lanterns"


def mo_coin(rot=0):
    return [("accent", circle(0, 0, 0.36)), ("vein", circle(0, 0, 0.28)), ("light", rect(-0.08, -0.08, 0.16, 0.16))], "lucky coins"


def mo_blossom(rot=0):
    out = []
    for k in range(5):
        a = rot + k * math.tau / 5 - math.pi / 2
        out.append(("fill", circle(0.2 * math.cos(a), 0.2 * math.sin(a), 0.17)))
    out.append(("accent", circle(0, 0, 0.1)))
    return out, "plum blossoms"


def mo_firecracker(rot=0):
    r = rot * 0.3
    return [("fill", rect(-0.12, -0.3, 0.24, 0.6).rotate(r, 0, 0)), ("accent", rect(-0.12, -0.3, 0.24, 0.07).rotate(r, 0, 0)),
            ("accent", rect(-0.12, 0.23, 0.24, 0.07).rotate(r, 0, 0)),
            ("inkline", Path().M(0, -0.3).C(0.05, -0.4, -0.05, -0.45, 0.04, -0.52).rotate(r, 0, 0)),
            ("accent", star(0.04, -0.54, 0.09, 0.04, 5).rotate(r, 0, 0))], "firecrackers"


def mo_diya(rot=0):
    bowl = arc(0, 0.05, 0.42, 0, math.pi).Z()
    flame = Path().M(0, -0.5).C(0.04, -0.4, 0.16, -0.25, 0.16, -0.12).C(0.16, -0.02, 0.08, 0.04, 0, 0.04)
    flame.C(-0.08, 0.04, -0.16, -0.02, -0.16, -0.12).C(-0.16, -0.25, -0.04, -0.4, 0, -0.5).Z()
    return [("fill", bowl), ("vein", arc(0, 0.05, 0.3, 0.3, math.pi - 0.3)), ("accent", flame),
            ("light", flame.scale(0.45, 0, 0.0))], "diya lamps"


def mo_rangoli(rot=0):
    out = []
    for k in range(8):
        a = rot + k * math.tau / 8
        out.append(("fill", ellipse(0.28 * math.cos(a), 0.28 * math.sin(a), 0.18, 0.08, a)))
        out.append(("accent", circle(0.47 * math.cos(a + math.pi / 8), 0.47 * math.sin(a + math.pi / 8), 0.04)))
    out.append(("accent", circle(0, 0, 0.13)))
    out.append(("light", circle(0, 0, 0.06)))
    return out, "rangoli"


def mo_crescent_star(rot=0):
    return [("accent", crescent(0.4).rotate(-0.4, 0, 0)), ("accent", star(0.22, -0.22, 0.12, 0.05, 5))], "crescent moons"


def mo_fanous(rot=0):
    r = rot * 0.15
    body = polygon([(-0.2, -0.22), (0.2, -0.22), (0.26, 0.2), (0.14, 0.34), (-0.14, 0.34), (-0.26, 0.2)])
    dome = arc(0, -0.22, 0.2, math.pi, math.tau).Z()
    out = [("fill", dome), ("fill", body), ("light", rect(-0.08, -0.14, 0.16, 0.36)), ("inkline", polygon([(0, -0.42), (0, -0.55)], closed=False)),
           ("accent", circle(0, -0.43, 0.04))]
    return [(k, p.rotate(r, 0, 0)) for k, p in out], "ramadan lanterns"


def mo_menorah(rot=0):
    out = [("thick", polygon([(0, -0.15), (0, 0.42)], closed=False)), ("thick", polygon([(-0.2, 0.45), (0.2, 0.45)], closed=False))]
    for i in range(1, 5):
        w = 0.1 * i
        out.append(("line", Path().M(-w, -0.15).C(-w, 0.1, w, 0.1, w, -0.15)))
    for i in range(-4, 5):
        x = i * 0.1
        out.append(("accent", Path().M(x, -0.33).C(x + 0.04, -0.27, x + 0.03, -0.22, x, -0.2).C(x - 0.03, -0.22, x - 0.04, -0.27, x, -0.33).Z()))
    return out, "menorahs"


def mo_dreidel(rot=0):
    r = rot * 0.3
    body = polygon([(-0.25, -0.2), (0.25, -0.2), (0.25, 0.15), (0, 0.48), (-0.25, 0.15)])
    return [("fill", body.rotate(r, 0, 0)), ("accent", rect(-0.05, -0.45, 0.1, 0.25).rotate(r, 0, 0)),
            ("vein", polygon([(-0.25, 0.15), (0.25, 0.15)], closed=False).rotate(r, 0, 0))], "dreidels"


def mo_david_star(rot=0):
    from .core import regular_polygon
    return [("line", regular_polygon(0, 0, 0.42, 3, -math.pi / 2)), ("line", regular_polygon(0, 0, 0.42, 3, math.pi / 2))], "stars of david"


def mo_splash(rot=0):
    pts = []
    n = 14
    for i in range(n):
        a = i * math.tau / n
        rr = 0.3 + 0.12 * math.sin(i * 2.7 + rot * 5) + (0.1 if i % 3 == 0 else 0)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    out = [("fill", smooth_closed(pts, tension=0.8))]
    for i in range(4):
        a = rot * 3 + i * 1.7
        out.append(("fill", circle(0.48 * math.cos(a), 0.48 * math.sin(a), 0.05)))
    return out, "color splashes"


def mo_shamrock(rot=0):
    out = []
    heart = mo_heart()[0][0][1].scale(0.5)
    for k in range(3):
        a = k * math.tau / 3
        out.append(("leaf", heart.translate(0, -0.225).rotate(a, 0, 0).translate(0, -0.05)))
    out.append(("leaf", circle(0, -0.05, 0.07)))          # fills the gap where the leaves meet
    out.append(("leafline", Path().M(0, 0.05).C(0.05, 0.25, 0.12, 0.4, 0.2, 0.5)))
    return [(k, p.rotate(rot * 0.3, 0, 0)) for k, p in out], "shamrocks"


def mo_horseshoe(rot=0):
    p = Path().M(-0.25, 0.4).L(-0.25, 0.0)
    arc(0, 0.0, 0.25, math.pi, math.tau, path=p, move=False)
    p.L(0.25, 0.4)
    return [("thick", p.rotate(math.pi + rot * 0.3, 0, 0)) ], "horseshoes"


def mo_rainbow(rot=0):
    return [("fill", arc(0, 0.2, 0.45, math.pi, math.tau).Z()), ("accent", arc(0, 0.2, 0.34, math.pi, math.tau).Z()),
            ("leaf", arc(0, 0.2, 0.23, math.pi, math.tau).Z()), ("light", arc(0, 0.2, 0.12, math.pi, math.tau).Z()),
            ("light", circle(-0.36, 0.22, 0.1)), ("light", circle(0.36, 0.22, 0.1))], "rainbows"


def mo_wheat(rot=0):
    out = [("inkline", Path().M(0, 0.5).C(0.02, 0.1, 0, -0.2, 0, -0.45))]
    for i in range(5):
        y = -0.38 + i * 0.14
        out.append(("accent", ellipse(-0.07, y, 0.05, 0.1, -0.5)))
        out.append(("accent", ellipse(0.07, y, 0.05, 0.1, 0.5)))
    return [(k, p.rotate(rot * 0.3, 0, 0)) for k, p in out], "wheat"


def mo_firework(rot=0):
    out = []
    n = 12
    for k in range(n):
        a = rot + k * math.tau / n
        out.append(("line", polygon([(0.12 * math.cos(a), 0.12 * math.sin(a)), (0.42 * math.cos(a), 0.42 * math.sin(a))], closed=False)))
        out.append(("accent", circle(0.5 * math.cos(a), 0.5 * math.sin(a), 0.035)))
    return out, "fireworks"


def mo_confetti(rot=0):
    out = []
    for i in range(5):
        a = rot * 7 + i * 1.3
        x, y = 0.35 * math.cos(a * 1.7), 0.35 * math.sin(a)
        out.append(("fill" if i % 2 else "accent", rect(x - 0.06, y - 0.025, 0.12, 0.05).rotate(a, x, y)))
    return out, "confetti"


def mo_bunting(rot=0):
    out = [("inkline", Path().M(-0.5, -0.3).C(-0.2, -0.1, 0.2, -0.1, 0.5, -0.3))]
    for i, x in enumerate((-0.33, 0, 0.33)):
        y = -0.22 if i != 1 else -0.15
        out.append(("fill" if i % 2 == 0 else "accent", polygon([(x - 0.12, y), (x + 0.12, y), (x, y + 0.32)])))
    return out, "bunting flags"


def mo_earth(rot=0):
    land1 = smooth_closed([(-0.22, -0.2), (-0.02, -0.3), (0.05, -0.1), (-0.1, 0.05), (-0.25, 0.0)])
    land2 = smooth_closed([(0.08, 0.05), (0.28, 0.0), (0.25, 0.22), (0.05, 0.3)])
    return [("fill", circle(0, 0, 0.42)), ("leaf", land1), ("leaf", land2)], "planet earth"


def mo_drop(rot=0):
    p = Path().M(0, -0.5).C(0.05, -0.42, 0.36, -0.06, 0.36, 0.15).C(0.36, 0.38, 0.2, 0.5, 0, 0.5)
    p.C(-0.2, 0.5, -0.36, 0.38, -0.36, 0.15).C(-0.36, -0.06, -0.05, -0.42, 0, -0.5).Z()
    return [("fill", p)], "water drops"


def mo_sparkle_s(rot=0):
    p = Path().M(0, -0.5)
    for k in range(4):
        a = -math.pi / 2 + k * math.pi / 2
        b = a + math.pi / 2
        p.C(0.07 * math.cos(a + 0.6), 0.07 * math.sin(a + 0.6), 0.07 * math.cos(b - 0.6), 0.07 * math.sin(b - 0.6),
            0.5 * math.cos(b), 0.5 * math.sin(b))
    return [("accent", p.Z().rotate(rot * 0.3, 0, 0))], "sparkles"


def mo_apple(rot=0):
    body = smooth_closed([(0, -0.24), (0.2, -0.33), (0.38, -0.1), (0.3, 0.26), (0.1, 0.38), (0, 0.34), (-0.1, 0.38), (-0.3, 0.26),
                          (-0.38, -0.1), (-0.2, -0.33)], tension=0.8)
    leafp = smooth_closed([(0.02, -0.32), (0.18, -0.48), (0.3, -0.42), (0.16, -0.32)], tension=0.7)
    return [("fill", body.rotate(rot * 0.3, 0, 0)), ("inkline", polygon([(0, -0.25), (0.02, -0.42)], closed=False)), ("leaf", leafp),
            ("light", ellipse(-0.18, -0.08, 0.05, 0.1))], "apples"


def mo_honey(rot=0):
    pot = smooth_closed([(-0.3, -0.12), (0.3, -0.12), (0.36, 0.14), (0.24, 0.36), (-0.24, 0.36), (-0.36, 0.14)], tension=0.7)
    return [("accent", pot), ("dark", rect(-0.26, -0.24, 0.52, 0.12)), ("light", rect(-0.16, 0.04, 0.32, 0.14)),
            ("accent", smooth_closed([(-0.06, -0.12), (0.06, -0.12), (0.03, 0.05), (0, 0.1), (-0.03, 0.05)], tension=0.8))], "honey jars"


def mo_pomegranate(rot=0):
    body = circle(0, 0.05, 0.34)
    crown = polygon([(-0.12, -0.26), (-0.14, -0.42), (-0.05, -0.32), (0, -0.44), (0.05, -0.32), (0.14, -0.42), (0.12, -0.26)])
    return [("fill", body), ("fill", crown), ("light", ellipse(-0.14, -0.04, 0.05, 0.1))], "pomegranates"


def mo_shofar(rot=0):
    horn = smooth_closed([(-0.42, 0.22), (-0.2, 0.1), (0.1, -0.05), (0.32, -0.28), (0.44, -0.4), (0.4, -0.18), (0.2, 0.05), (-0.1, 0.25),
                          (-0.38, 0.34)], tension=0.7)
    return [("accent", horn), ("dark", ellipse(0.42, -0.3, 0.05, 0.11, 0.6))], "shofars"


def mo_sheep(rot=0):
    out = []
    for dx, dy in ((-0.18, -0.05), (0.0, -0.12), (0.18, -0.05), (-0.12, 0.1), (0.1, 0.1)):
        out.append(("light", circle(dx, dy, 0.17)))
    out += [("ink", ellipse(0.32, -0.02, 0.12, 0.14)), ("ink", rect(-0.18, 0.2, 0.06, 0.18)), ("ink", rect(0.1, 0.2, 0.06, 0.18))]
    return out, "sheep"


def mo_marigold(rot=0):
    out = []
    for ring, (n, r, pr) in enumerate(((12, 0.3, 0.12), (10, 0.2, 0.11), (8, 0.1, 0.09))):
        for k in range(n):
            t = rot + k * math.tau / n + ring * 0.2
            out.append(("fill" if ring != 1 else "accent", circle(r * math.cos(t), r * math.sin(t), pr)))
    out.append(("accent", circle(0, 0, 0.08)))
    return out, "marigold flowers"


def mo_skull(rot=0):
    head = smooth_closed([(-0.34, -0.05), (-0.3, -0.32), (0, -0.44), (0.3, -0.32), (0.34, -0.05), (0.22, 0.12), (0.18, 0.32),
                          (-0.18, 0.32), (-0.22, 0.12)], tension=0.8)
    out = [("light", head), ("ink", circle(-0.13, -0.08, 0.09)), ("ink", circle(0.13, -0.08, 0.09)),
           ("ink", polygon([(0, 0.04), (-0.04, 0.12), (0.04, 0.12)])), ("accent", circle(0, -0.3, 0.05))]
    for k in range(5):
        x = -0.12 + k * 0.06
        out.append(("ink", rect(x - 0.012, 0.2, 0.024, 0.08)))
    for sx in (-1, 1):
        out.append(("accent", circle(sx * 0.13, -0.08, 0.035)))
    return out, "sugar skulls"


def mo_candle(rot=0):
    return [("fill", rect(-0.12, -0.1, 0.24, 0.48)), ("light", rect(-0.08, -0.06, 0.06, 0.4)),
            ("accent", smooth_closed([(0, -0.42), (0.08, -0.22), (0, -0.12), (-0.08, -0.22)], tension=0.9)),
            ("inkline", polygon([(0, -0.1), (0, -0.16)], closed=False))], "candles"


def mo_pretzel(rot=0):
    p = smooth_open([(-0.05, 0.3), (-0.3, 0.05), (-0.25, -0.28), (0, -0.2), (0.1, 0.05), (0.25, 0.32)])
    q = smooth_open([(0.05, 0.3), (0.3, 0.05), (0.25, -0.28), (0, -0.2), (-0.1, 0.05), (-0.25, 0.32)])
    return [("thick", p.rotate(rot * 0.3, 0, 0)), ("thick", q.rotate(rot * 0.3, 0, 0))], "pretzels"


def mo_beermug(rot=0):
    return [("accent", rect(-0.24, -0.2, 0.4, 0.56)), ("light", smooth_closed([(-0.28, -0.18), (-0.2, -0.38), (0, -0.4), (0.12, -0.34),
                                                                                  (0.22, -0.38), (0.2, -0.18)], tension=0.8)),
            ("line", smooth_open([(0.16, -0.08), (0.36, -0.06), (0.36, 0.2), (0.16, 0.22)])), ("light", rect(-0.16, -0.1, 0.05, 0.38))], "beer mugs"


def mo_gradcap(rot=0):
    return [("ink", polygon([(-0.48, -0.08), (0, -0.3), (0.48, -0.08), (0, 0.14)])), ("ink", polygon([(-0.26, 0.02), (0.26, 0.02), (0.24, 0.28),
                                                                                                         (-0.24, 0.28)])),
            ("accent", polygon([(0.34, -0.03), (0.34, 0.3)], closed=False)), ("accent", circle(0.34, 0.32, 0.05))], "graduation caps"


def mo_diploma(rot=0):
    return [("light", rect(-0.42, -0.14, 0.84, 0.28).rotate(-0.4 + rot * 0.2, 0, 0)), ("fill", circle(-0.42 * 0.92, 0.17, 0.06)),
            ("accent", rect(-0.06, -0.16, 0.12, 0.32).rotate(-0.4, 0, 0))], "diplomas"


def mo_pencil(rot=0):
    body = polygon([(-0.4, -0.08), (0.22, -0.08), (0.22, 0.08), (-0.4, 0.08)])
    tip = polygon([(0.22, -0.08), (0.42, 0), (0.22, 0.08)])
    return [("fill", body.rotate(-0.6 + rot * 0.3, 0, 0)), ("light", tip.rotate(-0.6 + rot * 0.3, 0, 0)),
            ("accent", rect(-0.46, -0.08, 0.08, 0.16).rotate(-0.6 + rot * 0.3, 0, 0))], "pencils"


def mo_book(rot=0):
    return [("fill", rect(-0.3, -0.36, 0.6, 0.72)), ("dark", rect(-0.3, -0.36, 0.1, 0.72)), ("light", rect(-0.08, -0.2, 0.3, 0.12))], "books"


def mo_ballot_heart(rot=0):
    return mo_heart(rot)


SEASONS = {
    "christmas": {
        "label": "Christmas", "peak": [12], "event": "Christmas",
        "motifs": [mo_tree, mo_gift, mo_ornament, mo_star, mo_snowflake, mo_candy, mo_dot],
        "keywords": ["christmas", "xmas", "holiday", "festive", "merry christmas", "winter", "new year", "noel", "december", "seasonal"],
        "palettes": [["#FBF6EE", "#C1272D", "#1F6E43", "#D4A537", "#0F3D2A", "#E8B4B0"],
                     ["#1F3D2B", "#C1272D", "#F4E9D8", "#D4A537", "#7FA88A", "#FFFFFF"],
                     ["#B3202A", "#FFFFFF", "#1F6E43", "#E9C46A", "#F4E9D8", "#0F3D2A"],
                     ["#F7F4EF", "#B3202A", "#E8E1D5", "#2F5233", "#C9A227", "#1C1C1C"],
                     ["#FFF8F4", "#D98E8E", "#C9A227", "#7FA88A", "#F3D6C6", "#5A3A3A"],
                     ["#0E2240", "#E8EEF5", "#C0C9D9", "#9FB7D9", "#D4AF37", "#5A7CA6"]],
    },
    "winter": {
        "label": "Winter", "peak": [12, 1, 2], "event": "winter",
        "motifs": [mo_snowflake, mo_star, mo_tree, mo_dot, mo_snowflake],
        "keywords": ["winter", "snow", "snowy", "cold", "frosty", "seasonal", "january", "holiday season", "ice", "cozy"],
        "palettes": [["#EAF2F8", "#2B4C7E", "#8EB8E5", "#5E81AC", "#C9D6DF", "#1B2A41"],
                     ["#1B2A41", "#FFFFFF", "#8EB8E5", "#C9D6DF", "#5E81AC", "#F4D35E"],
                     ["#F2F6FA", "#6C8EBF", "#B8CCE4", "#E3EDF7", "#3E5C76", "#9DB4C0"],
                     ["#F7F3FA", "#B8A1D9", "#D8CCE8", "#9BB7D4", "#E8D7F1", "#4B3F72"],
                     ["#14213D", "#E5E5E5", "#A3BCE0", "#FCA311", "#6C8EBF", "#FFFFFF"]],
    },
    "valentine": {
        "label": "Valentine's Day", "peak": [2], "event": "Valentine's Day",
        "motifs": [mo_heart, mo_envelope, mo_heart, mo_flower, mo_dot],
        "keywords": ["valentines day", "valentine", "love", "romantic", "romance", "february", "sweetheart", "anniversary", "be mine", "holiday"],
        "palettes": [["#FFF0F3", "#E63950", "#FF8FA3", "#C9184A", "#FFB3C1", "#590D22"],
                     ["#FDF6F0", "#D1495B", "#EDAE49", "#F4A6B5", "#7A1F3D", "#FFD6DD"],
                     ["#7A1F3D", "#FF8FA3", "#FFD6DD", "#E63950", "#FFFFFF", "#EDAE49"],
                     ["#FFF4F0", "#F08080", "#F4978E", "#F8AD9D", "#C9184A", "#6D2E46"],
                     ["#1B1B1B", "#E63950", "#FF8FA3", "#FFFFFF", "#C9184A", "#FFB3C1"],
                     ["#FBF2FF", "#B5179E", "#F72585", "#E0AAFF", "#7209B7", "#FFC8DD"]],
    },
    "easter": {
        "label": "Easter", "peak": [3, 4], "event": "Easter",
        "motifs": [mo_egg, mo_bunny, mo_tulip, mo_flower, mo_egg, mo_dot],
        "keywords": ["easter", "easter egg", "spring", "springtime", "holiday", "april", "pastel", "bunny", "celebration", "seasonal"],
        "palettes": [["#FFFBF0", "#F49CB0", "#7FC8A9", "#F6C85F", "#A58BD6", "#6FA8DC"],
                     ["#F2FBF6", "#FF8F7A", "#6FB7E0", "#F2C94C", "#8CCB8C", "#B08BD9"],
                     ["#FFFDF2", "#FFE680", "#C8B6E2", "#A8E6CF", "#FFB7B2", "#7D6B91"],
                     ["#F6FFF8", "#FFDAB9", "#B5EAD7", "#E2F0CB", "#C7CEEA", "#6B8F71"],
                     ["#FBF8F2", "#A3B18A", "#F2C6C2", "#F7E1A0", "#D4C1EC", "#5C6B4F"]],
    },
    "spring": {
        "label": "Spring", "peak": [3, 4, 5], "event": "spring",
        "motifs": [mo_tulip, mo_flower, mo_daisy, mo_leaf, mo_dot],
        "keywords": ["spring", "springtime", "floral", "blossom", "bloom", "garden", "fresh", "nature", "botanical", "seasonal"],
        "palettes": [["#FAFFF5", "#F28FAD", "#FFD166", "#06A77D", "#A8DADC", "#3D405B"],
                     ["#F7FBEF", "#E9806E", "#F5CB5C", "#8AB17D", "#6CA6C1", "#2A9D8F"],
                     ["#F8FFF2", "#8AC926", "#FFCA3A", "#FF99C8", "#6A994E", "#386641"],
                     ["#FBF7FF", "#C8B6FF", "#FFD6E0", "#B8E0D2", "#F7A8C4", "#5E4B8B"],
                     ["#F2FCFB", "#4ECDC4", "#FF6B6B", "#FFE66D", "#A8E6CF", "#1A535C"]],
    },
    "summer": {
        "label": "Summer", "peak": [6, 7, 8], "event": "summer",
        "motifs": [mo_sun, mo_watermelon, mo_icecream, mo_sun, mo_dot],
        "keywords": ["summer", "summertime", "sunny", "beach", "vacation", "holiday", "tropical", "fruit", "fun", "seasonal"],
        "palettes": [["#FFF9EC", "#FF6B6B", "#FFB703", "#2BB673", "#1A936F", "#FF9F1C"],
                     ["#E9F8F9", "#F94144", "#F9A03F", "#43AA8B", "#277DA1", "#F8961E"],
                     ["#F0FBFA", "#00B4D8", "#FF5D8F", "#FFD166", "#06D6A0", "#023E8A"],
                     ["#FFF6EC", "#FF7B54", "#FFB26B", "#FFD56F", "#939B62", "#6B2737"],
                     ["#FFFEF0", "#FFE74C", "#6BF178", "#35A7FF", "#FF5964", "#1D3557"]],
    },
    "autumn": {
        "label": "Autumn", "peak": [9, 10, 11], "event": "autumn",
        "motifs": [mo_maple, mo_leaf, mo_acorn, mo_mushroom, mo_dot],
        "keywords": ["autumn", "fall", "thanksgiving", "harvest", "foliage", "september", "october", "november", "cozy", "seasonal"],
        "palettes": [["#FBF3E8", "#C8553D", "#E9A03B", "#7A4419", "#6B8F4E", "#D9A384"],
                     ["#2D2018", "#E07A2F", "#E9C46A", "#B5523B", "#8AB17D", "#F4E9D8"],
                     ["#FAF3EB", "#6A2C70", "#E9A03B", "#B83B5E", "#F08A5D", "#3B1F2B"],
                     ["#F8F1E9", "#B5541F", "#2A7F7F", "#E9C46A", "#8C5E3C", "#264653"],
                     ["#F6F2E8", "#606C38", "#DDA15E", "#BC6C25", "#FEFAE0", "#283618"]],
    },
    "lunar_new_year": {
        "label": "Lunar New Year", "peak": [1, 2], "event": "Lunar New Year",
        "motifs": [mo_lantern, mo_coin, mo_blossom, mo_firecracker, mo_dot],
        "keywords": ["lunar new year", "chinese new year", "spring festival", "lantern", "asian holiday", "red and gold", "luck", "prosperity", "festival", "celebration"],
        "palettes": [["#B3121F", "#F4C542", "#FFE7A3", "#7A0C14", "#F28C28", "#FFF5E1"],
                     ["#FFF4E6", "#C8102E", "#E8B04B", "#8C1C13", "#F28C28", "#2B2B2B"],
                     ["#FFF5E6", "#C8102E", "#F2B705", "#00785A", "#E8A33D", "#5C0A12"],
                     ["#FCE8E6", "#E63946", "#F4C542", "#F7A1A1", "#B5121B", "#7A0C14"],
                     ["#6B0F1A", "#F4C542", "#FFE7A3", "#E85D04", "#FFFFFF", "#3D0A10"]],
    },
    "diwali": {
        "label": "Diwali", "peak": [10, 11], "event": "Diwali",
        "motifs": [mo_diya, mo_rangoli, mo_sparkle_s, mo_dot],
        "keywords": ["diwali", "deepavali", "festival of lights", "diya", "indian festival", "rangoli", "hindu", "celebration", "lights", "holiday"],
        "palettes": [["#2A0E3F", "#F7A928", "#FFD166", "#E4572E", "#C71F66", "#FFF3D6"],
                     ["#FFF7E8", "#E85D04", "#F48C06", "#9D0208", "#6A040F", "#FFBA08"],
                     ["#FFF4E0", "#F77F00", "#D62828", "#FCBF49", "#7B2CBF", "#3C1642"],
                     ["#1B0B33", "#FF9E00", "#FF5400", "#FFD60A", "#C9184A", "#06D6A0"],
                     ["#FFF8EE", "#E36414", "#FB8B24", "#9A031E", "#0F4C5C", "#5F0F40"]],
    },
    "ramadan": {
        "label": "Ramadan and Eid", "peak": [2, 3], "event": "Ramadan",
        "motifs": [mo_crescent_star, mo_fanous, mo_star, mo_dot],
        "keywords": ["ramadan", "eid", "eid mubarak", "ramadan kareem", "islamic", "crescent moon", "lantern", "muslim holiday", "iftar", "holiday"],
        "palettes": [["#0B2E3A", "#E9C46A", "#F4E3B5", "#2A9D8F", "#C9A227", "#FFFFFF"],
                     ["#F7F3E9", "#1B4332", "#C9A227", "#40916C", "#D4A373", "#081C15"],
                     ["#1D1340", "#E9C46A", "#F6E7B4", "#7B5EA7", "#C9A227", "#FFFFFF"],
                     ["#FBF7EE", "#1F6E5C", "#C9A227", "#E9D8A6", "#2A9D8F", "#0B2E3A"],
                     ["#0A1F44", "#D4AF37", "#F5E6C4", "#3A6EA5", "#9E7B2F", "#EAF2F8"]],
    },
    "high_holidays": {
        "label": "Rosh Hashanah", "peak": [8, 9], "event": "Rosh Hashanah",
        "motifs": [mo_apple, mo_honey, mo_pomegranate, mo_shofar, mo_dot],
        "keywords": ["rosh hashanah", "jewish new year", "shana tova", "high holidays", "apple and honey", "pomegranate", "shofar", "jewish holiday", "september", "celebration"],
        "palettes": [["#FFF8EC", "#C62828", "#F2A900", "#4E7D32", "#7B1F1F", "#F7D9A8"],
                     ["#1E2A44", "#E0B04A", "#C0392B", "#F5E6C8", "#6D8B3A", "#FFFFFF"],
                     ["#FDF6E9", "#A4161A", "#E9B949", "#6A994E", "#7B1F1F", "#F6D59A"],
                     ["#0E2240", "#D4AF37", "#C1121F", "#F4E3B5", "#6C8EBF", "#FFFFFF"],
                     ["#F8F3EA", "#9D0208", "#F48C06", "#386641", "#DC2F02", "#FAE1B9"]],
    },
    "eid_al_adha": {
        "label": "Eid al-Adha", "peak": [4, 5], "event": "Eid al-Adha",
        "motifs": [mo_crescent_star, mo_fanous, mo_sheep, mo_star, mo_dot],
        "keywords": ["eid al adha", "eid mubarak", "eid ul adha", "islamic holiday", "crescent moon", "lantern", "sheep", "muslim", "celebration", "holiday"],
        "palettes": [["#0F3B3A", "#E9C46A", "#F4E3B5", "#2A9D8F", "#C9A227", "#FFFFFF"],
                     ["#FBF6EC", "#14532D", "#D4A017", "#3F7D5C", "#B08968", "#1F2937"],
                     ["#F7F3EA", "#1B5E4F", "#C9A227", "#E9D8A6", "#2A9D8F", "#0B2E2D"],
                     ["#26103B", "#E9C46A", "#F4E3B5", "#8E5CB8", "#C9A227", "#FFFFFF"],
                     ["#EAF4F4", "#0F4C5C", "#D4AF37", "#5FA8A8", "#F5E6C4", "#073B3A"]],
    },
    "dia_muertos": {
        "label": "Day of the Dead", "peak": [10, 11], "event": "Day of the Dead",
        "motifs": [mo_marigold, mo_skull, mo_candle, mo_dot],
        "keywords": ["day of the dead", "dia de los muertos", "dia de muertos", "sugar skull", "marigold", "mexican holiday", "calavera", "november", "celebration", "festival"],
        "palettes": [["#2A1A3A", "#F59E0B", "#EC4899", "#14B8A6", "#FDE68A", "#F8FAFC"],
                     ["#FFF7ED", "#EA580C", "#DB2777", "#7C3AED", "#0D9488", "#1F2937"],
                     ["#FFF7E6", "#FF7B00", "#E4007C", "#7B2CBF", "#00A6A6", "#2A1A3A"],
                     ["#111111", "#FFB400", "#FF3D7F", "#00C2D1", "#7BE495", "#FFFFFF"],
                     ["#FAF3E3", "#F4A300", "#D7263D", "#2E86AB", "#8338EC", "#1B1B3A"]],
    },
    "juneteenth": {
        "label": "Juneteenth", "peak": [6], "event": "Juneteenth",
        "motifs": [mo_star, mo_firework, mo_heart, mo_dot],
        "keywords": ["juneteenth", "freedom day", "emancipation day", "june 19", "african american", "black history", "celebration", "freedom", "holiday", "1865"],
        "palettes": [["#111111", "#C8102E", "#1E8C45", "#F2C14E", "#FFFFFF", "#2D2D2D"],
                     ["#FFF8EC", "#B91C1C", "#15803D", "#111827", "#F59E0B", "#FDE68A"],
                     ["#FBF5EA", "#C8102E", "#1E8C45", "#F2C14E", "#111111", "#7A4B2A"],
                     ["#1E1E1E", "#E03C31", "#2E9D5B", "#F6C445", "#FFFFFF", "#8C5A36"],
                     ["#F6EFE3", "#9E1B32", "#14532D", "#E0A526", "#2D2D2D", "#C9A27E"]],
    },
    "pride": {
        "label": "Pride Month", "peak": [6], "event": "Pride",
        "motifs": [mo_heart, mo_rainbow, mo_star, mo_dot],
        "keywords": ["pride month", "pride", "lgbtq", "rainbow", "equality", "love is love", "diversity", "inclusion", "june", "celebration"],
        "palettes": [["#FFFFFF", "#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"],
                     ["#1F1B2E", "#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"],
                     ["#111111", "#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"],
                     ["#FFFFFF", "#FF9AA2", "#FFB7B2", "#FFDAC1", "#E2F0CB", "#B5EAD7", "#C7CEEA"],
                     ["#FFFFFF", "#5BCEFA", "#F5A9B8", "#784F17", "#000000", "#E40303", "#24408E"]],
    },
    "oktoberfest": {
        "label": "Oktoberfest", "peak": [9, 10], "event": "Oktoberfest",
        "motifs": [mo_pretzel, mo_beermug, mo_dot],
        "keywords": ["oktoberfest", "beer festival", "bavarian", "pretzel", "beer", "germany", "munich", "autumn", "festival", "celebration"],
        "palettes": [["#FFFFFF", "#1E5AA8", "#7DB4E6", "#C98B2C", "#F4C542", "#5A3A1A"],
                     ["#F4F7FB", "#2563EB", "#93C5FD", "#B7791F", "#F6C343", "#78350F"],
                     ["#F7F3EA", "#1E5AA8", "#E8B13A", "#FFFFFF", "#7DB4E6", "#4A2C17"],
                     ["#FFFDF7", "#2D6A4F", "#C98B2C", "#F4C542", "#8B5A2B", "#1B3A2B"],
                     ["#EAF2FB", "#3A6EB5", "#F2C14E", "#B5651D", "#FFFFFF", "#24395C"]],
    },
    "back_to_school": {
        "label": "Back to School", "peak": [7, 8], "event": "Back to School",
        "motifs": [mo_apple, mo_pencil, mo_book, mo_star, mo_dot],
        "keywords": ["back to school", "school", "education", "september", "pencil", "books", "apple", "classroom", "student", "learning"],
        "palettes": [["#FFFBEB", "#EF4444", "#F59E0B", "#3B82F6", "#10B981", "#1F2937"],
                     ["#EFF6FF", "#2563EB", "#F97316", "#FACC15", "#22C55E", "#111827"],
                     ["#2F4F3E", "#FFFFFF", "#F4D35E", "#EE964B", "#8ECAE6", "#F28482"],
                     ["#FFFDF6", "#FFADAD", "#FFD6A5", "#CAFFBF", "#9BF6FF", "#7B6D8D"],
                     ["#F7F9FC", "#2563EB", "#F97316", "#FACC15", "#22C55E", "#111827"]],
    },
    "graduation": {
        "label": "Graduation", "peak": [5, 6], "event": "Graduation",
        "motifs": [mo_gradcap, mo_diploma, mo_star, mo_confetti, mo_dot],
        "keywords": ["graduation", "class of 2027", "graduate", "grad cap", "diploma", "congratulations", "commencement", "school", "university", "celebration"],
        "palettes": [["#111827", "#F2C14E", "#FFFFFF", "#9CA3AF", "#D4AF37", "#1F2937"],
                     ["#FFFFFF", "#1E3A8A", "#F2C14E", "#111827", "#93C5FD", "#D4AF37"],
                     ["#0B1F3A", "#D4AF37", "#FFFFFF", "#6C8EBF", "#F3E5AB", "#162B4D"],
                     ["#111111", "#C0C0C0", "#FFFFFF", "#8A8A8A", "#E5E5E5", "#2D2D2D"],
                     ["#FBF6EE", "#7B1F2F", "#D4AF37", "#2D2D2D", "#F3E5AB", "#4A1220"]],
    },
    "hanukkah": {
        "label": "Hanukkah", "peak": [12], "event": "Hanukkah",
        "motifs": [mo_menorah, mo_dreidel, mo_david_star, mo_star, mo_dot],
        "keywords": ["hanukkah", "chanukah", "menorah", "dreidel", "jewish holiday", "festival of lights", "star of david", "december", "celebration", "holiday"],
        "palettes": [["#0D2C54", "#F6C343", "#FFFFFF", "#6CA0DC", "#C0C9D9", "#F6E7B4"],
                     ["#F4F7FB", "#1F4E8C", "#D4A72C", "#6CA0DC", "#0D2C54", "#AFC6E9"],
                     ["#F2F6FC", "#1D4E89", "#C0C9D9", "#4A90D9", "#F6C343", "#0D2C54"],
                     ["#0A1A33", "#E6E9EF", "#9DB4D6", "#F6C343", "#4F7CAC", "#FFFFFF"],
                     ["#FFFFFF", "#3A86FF", "#A0C4FF", "#BDB2FF", "#C9A227", "#1D3557"]],
    },
    "holi": {
        "label": "Holi", "peak": [3], "event": "Holi",
        "motifs": [mo_splash, mo_splash, mo_dot],
        "keywords": ["holi", "festival of colors", "indian festival", "color splash", "spring festival", "colorful", "powder", "hindu", "celebration", "holiday"],
        "palettes": [["#FFFFFF", "#FF006E", "#FB5607", "#FFBE0B", "#3A86FF", "#8338EC", "#06D6A0"],
                     ["#FFF9F0", "#FF4D6D", "#FF9E00", "#FFD60A", "#06D6A0", "#4361EE", "#9D4EDD"],
                     ["#FFFFFF", "#FF8FAB", "#FFC971", "#FDFFB6", "#9BF6FF", "#A0C4FF", "#BDB2FF"],
                     ["#1A1A2E", "#FF0A54", "#FF7F11", "#FFE600", "#00F5D4", "#3A86FF", "#B5179E"]],
    },
    "st_patricks": {
        "label": "St. Patrick's Day", "peak": [3], "event": "St. Patrick's Day",
        "motifs": [mo_shamrock, mo_horseshoe, mo_rainbow, mo_coin, mo_dot],
        "keywords": ["st patricks day", "saint patrick", "shamrock", "clover", "irish", "lucky", "march", "green", "celebration", "holiday"],
        "palettes": [["#F3FBF4", "#2D6A4F", "#E9C46A", "#52B788", "#1B4332", "#95D5B2"],
                     ["#1B4332", "#95D5B2", "#E9C46A", "#52B788", "#FFFFFF", "#D8F3DC"],
                     ["#FBFDF8", "#1B7F3B", "#7BC67B", "#F2C14E", "#0B4F2A", "#D9EAD3"],
                     ["#0B3D24", "#F2C14E", "#52B788", "#FFFFFF", "#95D5B2", "#C9A227"],
                     ["#F4F1E8", "#2D6A4F", "#E07A5F", "#F2CC8F", "#81B29A", "#1B4332"]],
    },
    "thanksgiving": {
        "label": "Thanksgiving", "peak": [11], "event": "Thanksgiving",
        "motifs": [mo_pumpkin, mo_maple, mo_wheat, mo_acorn, mo_dot],
        "keywords": ["thanksgiving", "harvest", "autumn", "fall", "gratitude", "november", "thankful", "pumpkin", "family", "holiday"],
        "palettes": [["#FBF3E8", "#C8553D", "#E9A03B", "#7A4419", "#6B8F4E", "#D9A384"],
                     ["#FAF2E6", "#A0522D", "#E3A857", "#6B8E23", "#8B2E16", "#F4D19B"],
                     ["#F7EFE3", "#C46D2C", "#8C3B1E", "#D9B44A", "#5F7347", "#3E2414"],
                     ["#3B2416", "#E9A03B", "#D1603D", "#F4E3C1", "#8A9A5B", "#FFF8EE"]],
    },
    "new_year": {
        "label": "New Year", "peak": [12, 1], "event": "New Year",
        "motifs": [mo_firework, mo_confetti, mo_star, mo_sparkle_s, mo_dot],
        "keywords": ["new year", "happy new year", "new years eve", "fireworks", "party", "celebration", "confetti", "countdown", "december", "holiday"],
        "palettes": [["#0B132B", "#F4D35E", "#EE964B", "#F95738", "#5BC0EB", "#FFFFFF"],
                     ["#111111", "#D4AF37", "#F1D98A", "#C0C0C0", "#FFFFFF", "#8C6B1F"],
                     ["#111111", "#D4AF37", "#F3E5AB", "#FFFFFF", "#8C6B1F", "#3A3A3A"],
                     ["#1A1033", "#FF5DA2", "#C77DFF", "#FFD60A", "#4CC9F0", "#FFFFFF"],
                     ["#0E1A33", "#C0C0C0", "#E6E9EF", "#5E81AC", "#F4D35E", "#FFFFFF"]],
    },
    "independence": {
        "label": "Independence Day", "peak": [7], "event": "Independence Day",
        "motifs": [mo_firework, mo_star, mo_bunting, mo_dot],
        "keywords": ["independence day", "fourth of july", "4th of july", "patriotic", "fireworks", "stars", "july", "celebration", "national holiday", "summer"],
        "palettes": [["#FFFFFF", "#B22234", "#3C3B6E", "#6C8EBF", "#E63946", "#1D3557"],
                     ["#1D3557", "#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#FFFFFF"],
                     ["#0B1F4B", "#FFFFFF", "#C8102E", "#6C8EBF", "#F2C14E", "#E63946"],
                     ["#F5EFE3", "#9E2A2B", "#1D3557", "#E9D8A6", "#457B9D", "#2B2D42"],
                     ["#F7FAFF", "#E63946", "#1D4ED8", "#93C5FD", "#FCA5A5", "#0B1F4B"]],
    },
    "earth_day": {
        "label": "Earth Day", "peak": [4], "event": "Earth Day",
        "motifs": [mo_earth, mo_leaf, mo_drop, mo_tree, mo_dot],
        "keywords": ["earth day", "environment", "ecology", "planet", "green", "sustainability", "nature", "save the planet", "april", "eco friendly"],
        "palettes": [["#F1F8F4", "#2A9D8F", "#52B788", "#1B4332", "#90E0EF", "#E9C46A"],
                     ["#F0F9F4", "#2D6A4F", "#40916C", "#74C69D", "#0077B6", "#1B4332"],
                     ["#EAF6FB", "#0096C7", "#48CAE4", "#52B788", "#FFD166", "#023E8A"],
                     ["#F6F1E7", "#606C38", "#A3B18A", "#DDA15E", "#3A86FF", "#283618"]],
    },
    "mothers_day": {
        "label": "Mother's Day", "peak": [5], "event": "Mother's Day",
        "motifs": [mo_heart, mo_flower, mo_tulip, mo_daisy, mo_dot],
        "keywords": ["mothers day", "mom", "mother", "love", "flowers", "may", "family", "greeting", "spring", "holiday"],
        "palettes": [["#FFF5F7", "#E5989B", "#B5838D", "#FFB4A2", "#6D6875", "#9DC183"],
                     ["#FFF7F9", "#F4A6B8", "#C9A7D9", "#A3C4A8", "#F7D6A0", "#6D597A"],
                     ["#FBF6F1", "#E9A6A6", "#D4A373", "#CCD5AE", "#FAEDCD", "#7F5539"],
                     ["#F8F4FF", "#B79CED", "#F7AEF8", "#FCD5CE", "#B9E3C6", "#4A3F6B"]],
    },
    "halloween": {
        "label": "Halloween", "peak": [10], "event": "Halloween",
        "motifs": [mo_pumpkin, mo_bat, mo_ghost, mo_moon, mo_star, mo_dot],
        "keywords": ["halloween", "spooky", "october", "trick or treat", "scary", "pumpkin", "holiday", "autumn", "night", "seasonal"],
        "palettes": [["#1A1423", "#F28C28", "#E9C46A", "#7B2CBF", "#4C8C4A", "#F4F1DE"],
                     ["#231B1B", "#FF7518", "#F4F1DE", "#6A994E", "#9D4EDD", "#FFD166"],
                     ["#FBF3E6", "#F28C28", "#2B2B2B", "#7B2CBF", "#6A994E", "#E9C46A"],
                     ["#111111", "#FF7518", "#FFB347", "#FFFFFF", "#6A0DAD", "#2E2E2E"],
                     ["#FFF7EE", "#F4A261", "#B8A1D9", "#A8D5BA", "#3D3D3D", "#F7C6C7"],
                     ["#1E0B2E", "#9BE564", "#FF8C42", "#B983FF", "#F5F5F5", "#2B1340"]],
    },
}

ICON_THEMES = {
    "lunar_new_year": ["m:lantern", "m:coin", "m:blossom", "m:firecracker", "gift", "star", "moon", "heart", "flower"],
    "diwali": ["m:diya", "m:rangoli", "star", "gift", "moon", "flower", "heart", "bulb", "home"],
    "ramadan": ["m:fanous", "moon", "star", "home", "clock", "calendar", "heart", "gift", "coffee"],
    "dia_muertos": ["m:marigold", "m:skull", "m:candle", "flower", "heart", "music", "star", "moon", "gift"],
    "juneteenth": ["star", "heart", "flag", "music", "calendar", "sun", "home", "gift", "m:firework"],
    "pride": ["heart", "m:rainbow", "star", "flag", "music", "sun", "chat", "user", "gift"],
    "oktoberfest": ["m:pretzel", "m:beermug", "music", "flag", "leaf", "calendar", "home", "heart", "star"],
    "back_to_school": ["book", "gradcap", "pencil", "m:apple", "calendar", "bulb", "globe", "clock", "laptop"],
    "graduation": ["gradcap", "m:diploma", "star", "book", "calendar", "gift", "heart", "camera", "music"],
    "high_holidays": ["m:apple", "m:honey", "m:pomegranate", "m:shofar", "star", "heart", "calendar", "gift", "home"],
    "eid_al_adha": ["m:fanous", "m:sheep", "moon", "star", "home", "heart", "gift", "calendar", "coffee"],
    "hanukkah": ["m:menorah", "m:dreidel", "m:david", "star", "gift", "heart", "calendar", "moon", "m:coin"],
    "holi": ["m:splash", "flower", "sun", "heart", "drop", "music", "star", "leaf", "camera"],
    "st_patricks": ["m:shamrock", "m:horseshoe", "m:rainbow", "m:coin", "heart", "star", "music", "gift", "flag"],
    "thanksgiving": ["m:pumpkin", "m:maple", "m:wheat", "m:acorn", "leaf", "home", "heart", "coffee", "calendar"],
    "new_year": ["m:firework", "star", "gift", "clock", "calendar", "music", "heart", "bell", "m:confetti"],
    "independence": ["m:firework", "star", "flag", "m:bunting", "sun", "music", "heart", "calendar", "home"],
    "earth_day": ["m:earth", "leaf", "tree", "drop", "sun", "globe", "flower", "wind", "home"],
    "mothers_day": ["heart", "flower", "m:tulip", "gift", "mail", "home", "coffee", "camera", "star"],
    "christmas": ["m:tree", "m:ornament", "gift", "star", "snow", "m:candy", "bell", "heart", "moon"],
    "winter": ["snow", "star", "tree", "coffee", "thermo", "cloud", "moon", "wind", "home"],
    "valentine": ["heart", "gift", "mail", "flower", "star", "music", "coffee", "camera", "chat"],
    "easter": ["m:egg", "m:bunny", "flower", "m:tulip", "leaf", "sun", "heart", "gift", "star"],
    "spring": ["flower", "leaf", "sun", "drop", "rain", "tree", "umbrella", "cloud", "m:tulip"],
    "summer": ["sun", "umbrella", "drop", "camera", "pin", "m:icecream", "m:watermelon", "leaf", "flag"],
    "autumn": ["leaf", "m:maple", "m:acorn", "m:mushroom", "umbrella", "rain", "wind", "coffee", "cloud"],
    "halloween": ["m:pumpkin", "m:bat", "m:ghost", "moon", "star", "eye", "cloud", "bolt", "m:mushroom"],
}

MOTIF_BY_NAME = {"tree": mo_tree, "ornament": mo_ornament, "gift": mo_gift, "candy": mo_candy, "egg": mo_egg,
                 "bunny": mo_bunny, "tulip": mo_tulip, "maple": mo_maple, "acorn": mo_acorn, "mushroom": mo_mushroom,
                 "icecream": mo_icecream, "watermelon": mo_watermelon, "pumpkin": mo_pumpkin, "bat": mo_bat,
                 "ghost": mo_ghost, "lantern": mo_lantern, "coin": mo_coin, "blossom": mo_blossom, "firecracker": mo_firecracker,
                 "diya": mo_diya, "rangoli": mo_rangoli, "fanous": mo_fanous, "menorah": mo_menorah, "dreidel": mo_dreidel,
                 "david": mo_david_star, "splash": mo_splash, "shamrock": mo_shamrock, "horseshoe": mo_horseshoe, "rainbow": mo_rainbow,
                 "wheat": mo_wheat, "firework": mo_firework, "confetti": mo_confetti, "bunting": mo_bunting, "earth": mo_earth,
                 "apple": mo_apple, "honey": mo_honey, "pomegranate": mo_pomegranate, "shofar": mo_shofar, "sheep": mo_sheep,
                 "marigold": mo_marigold, "skull": mo_skull, "candle": mo_candle, "pretzel": mo_pretzel, "beermug": mo_beermug,
                 "gradcap": mo_gradcap, "diploma": mo_diploma, "pencil": mo_pencil, "book": mo_book}

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


LEAD_MONTHS = (2, 6)   # stock agencies advise uploading holiday content up to ~6 months ahead


def make_now(month, lo=None, hi=None):
    """Seasons whose peak falls lo..hi months after `month` (1-12)."""
    lo = LEAD_MONTHS[0] if lo is None else lo
    hi = LEAD_MONTHS[1] if hi is None else hi
    ahead = {((month - 1 + k) % 12) + 1 for k in range(lo, hi + 1)}
    return [k for k, s in SEASONS.items() if ahead & set(s["peak"])]


def calendar_hint(month, lo=None, hi=None):
    keys = make_now(month, lo, hi)
    labels = [SEASONS[k]["label"] for k in keys]
    return f"Make now for upcoming demand ({MONTHS[month - 1]}): " + (", ".join(labels) if labels else "evergreen content")


# ---------------------------------------------------------------- painting motifs

def context(pal, rng):
    """Resolve motif roles to concrete colors for a palette."""
    from .core import contrast, shade, luminance
    from .palettes import color_name
    greens = ("green", "sage", "olive", "forest green", "emerald", "mint", "teal")
    leaf = next((c for c in pal.colors if color_name(c) in greens), None) or "#4C8C4A"
    ink = pal.ink()
    light = "#FFFFFF" if luminance(pal.bg) < 0.5 else shade(pal.bg, -0.06)
    if contrast(light, pal.bg) < 1.15:
        light = "#FFFFFF" if luminance(pal.bg) < 0.85 else shade(pal.bg, -0.12)
    dark = "#1E1E1E" if luminance(pal.bg) < 0.5 else ink
    return {"leaf": leaf, "ink": ink, "light": light, "dark": dark, "bg": pal.bg}


def paint(parts, s, x, y, col, accent, ctx):
    from .core import Shape
    out = []
    for role, p in parts:
        p = p.scale(s).translate(x, y)
        if role == "fill":
            out.append(Shape(p, fill=col))
        elif role == "fillvein":
            out.append(Shape(p, fill=col, stroke=ctx["bg"], width=s * 0.03))
        elif role in ("accent", "center"):
            out.append(Shape(p, fill=accent))
        elif role == "ink":
            out.append(Shape(p, fill=ctx["ink"]))
        elif role == "dark":
            out.append(Shape(p, fill=ctx["dark"]))
        elif role == "light":
            out.append(Shape(p, fill=ctx["light"]))
        elif role == "leaf":
            out.append(Shape(p, fill=ctx["leaf"]))
        elif role in ("leafline", "stemline"):
            out.append(Shape(p, stroke=ctx["leaf"], width=s * 0.06))
        elif role == "inkline":
            out.append(Shape(p, stroke=ctx["ink"], width=s * 0.05))
        elif role == "vein":
            out.append(Shape(p, stroke=ctx["bg"], width=s * 0.05))
        elif role == "thick":
            out.append(Shape(p, stroke=col, width=s * 0.16))
        else:  # line
            out.append(Shape(p, stroke=col, width=s * 0.08))
    return out
