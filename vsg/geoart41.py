"""After the references (own designs):
  word_town - a word as a small town: giant letters with doors, windows and people on top (isometric)
  fun_fair  - a fun fair at night in many layers, with a clown gate
  tall_ship - a sailing ship between waves, cliffs and a lighthouse"""
import math

import pyclipper as pc

from . import wordbank as _wb
from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import C30, SKINS, Iso, _ladder, _worker
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart32 import _limb
from .geoart5 import _letter, _off
from .overprint import SC
from .retro3d import seal

# ---------------------------------------------------------------- the word
#        page, plate, line, letters (5), glass, green
TOWN = [("#CDEEF6", "#F4FBFD", "#16264A", ["#3E7BFA", "#22B8CF", "#5A5FE0", "#2F9BEA", "#7A6FF0"], "#FFE28A", "#4FC08D"), ("#FFD7C2", "#FFF4EA", "#3A1626", ["#F2545B", "#FF8A3D", "#F9B52E", "#E8407A", "#B04AA8"], "#BFEFF5", "#5AB58A"), ("#1B1B46", "#2B2B66", "#0A0A24", ["#FF5FA2", "#FFB43A", "#3FD8D0", "#8A6FF8", "#5AA0FF"], "#FFF0A8", "#3FC08A"), ("#F9CE4A", "#FFF3CF", "#2A1A1A", ["#E8432E", "#1F8A9E", "#FFFFFF", "#3F4FA0", "#F2843A"], "#CFF2F6", "#4FA860"), ("#CFE9C8", "#F6FBEA", "#173028", ["#2F9E7A", "#F2643D", "#F6BE3A", "#3F7FBF", "#E87AA0"], "#FFF3B0", "#7ABF4A")]
WORDS = ["HELLO", "DREAM", "PLAY", "PARTY", "MUSIC", "IDEAS", "TEAM", "LOVE", "COFFEE", "GAMES", "SUMMER", "HOLIDAY", "FUTURE", "BUILD", "FUN", "CITY", "ART", "WORK", "SALE", "HAPPY", "COOL"]
WORDS = _wb.plus(WORDS, _wb.fit(_wb.SHORT, 8, 3))


def word_town(rng, W, H, pal=None):
    import unicodedata
    from . import params
    bg, plate, ink, cs, glass, green = _colors(rng, TOWN)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    typed = "".join(c for c in unicodedata.normalize("NFKD", params.get().word or "").upper() if c.isascii() and (c.isalnum() or c == " ")).strip()[:16]
    tall = Y > 1.3 or X < 1.2
    word = typed or rng.choice([w for w in WORDS if (len(w) <= 6)] if tall else WORDS)
    rows = word.split() if " " in word else [word]
    if tall and len(rows) == 1 and len(word) >= 4:
        h_ = (len(word) + 1) // 2
        rows = [word[:h_], word[h_:]]
    LH, h, gap = 8.0, 2.1, 0.85                                               # letter height on the ground, how tall they stand
    f = LH / 1000
    items, y, wmax = [], 0.0, 0.0
    for r, w in enumerate(rows):
        x = 0.0
        for i, ch in enumerate(w):
            P, wd = _letter(ch, "bebas")
            P = _off(P, 14, pc.JT_MITER)                                 # a little bolder
            items.append((P, x, y, wd * f, ch))
            x += wd * f + gap
        wmax = max(wmax, x - gap)
        y += LH + 2.6
    # centre the rows
    out, n = [], 0
    for r, w in enumerate(rows):
        L = [q for q in items if abs(q[2] - r * (LH + 2.6)) < 0.01]
        off = (wmax - (L[-1][1] + L[-1][3])) / 2
        out += [(P, a + off, b, c, ch) for P, a, b, c, ch in L]
    del n
    TW, TD = wmax, y - 2.6
    e = 1.9
    s = min(X * 0.95 / ((TW + TD + 4 * e) * C30), Y * 0.93 / ((TW + TD + 4 * e) / 2 + h + 1.4))
    I = Iso(k, X / 2 - (TW - TD) * C30 * s / 2, Y / 2 - ((TW + TD) / 2 + 0.5 - h) * s / 2, s, ink, 0.0015)
    I.floor = plate
    F = I.face
    I.box(-e, -e, -0.5, TW + 2 * e, TD + 2 * e, 0.5, mix(plate, ink, 0.12), top=plate)
    g = 1.0                                                                   # paving
    for i in range(1, int((TW + 2 * e) / g) + 1):
        I.line([(-e + i * g, -e, 0.001), (-e + i * g, TD + e, 0.001)], 0.35, mix(plate, ink, 0.12))
    for j in range(1, int((TD + 2 * e) / g) + 1):
        I.line([(-e, -e + j * g, 0.001), (TW + e, -e + j * g, 0.001)], 0.35, mix(plate, ink, 0.12))
    look = ([c for c in cs] + [WHITE], ink if luminance(ink) > 0.02 else mix(ink, bg, 0.2), None, SKINS)
    who = lambda x, y, z=0.0, pose=None, H_=1.15: _worker(I, rng, x, y, z, H_, look, pose)

    def tree(x, y, z, q):
        def f_():
            I.tube((x, y, z), 0.06 * q, 0.45 * q, "z", mix(ink, "#B8703A", 0.7))
            for dz, r, c in ((0.75, 0.42, green), (1.0, 0.3, mix(green, WHITE, 0.22))):
                u, v = I.p(x, y, z + dz * q)
                k.put(k.ell(u, v, r * q * s + I.lw * 0.7), ink)
                k.put(k.ell(u, v, r * q * s), c)
        I.add((x - 0.4 * q, y - 0.4 * q, z, x + 0.4 * q, y + 0.4 * q, z + 1.35 * q), f_)
    order = list(range(len(cs)))
    rng.shuffle(order)
    for n, (P, ox, oy, wd, ch) in enumerate(out):
        c = cs[order[n % len(cs)]]
        rings = [[(ox + u / SC * f, oy + v / SC * f) for u, v in R] for R in P]
        rings = [[p for i, p in enumerate(R) if math.hypot(p[0] - R[i - 1][0], p[1] - R[i - 1][1]) > 0.012] for R in rings]
        rings = [R for R in rings if len(R) > 2]

        def letter(rings=rings, c=c, P=P, ox=ox, oy=oy, n=n):
            top, left, right = mix(c, WHITE, 0.34), c, mix(c, ink, 0.36)
            sh = [[(a + 0.55, b + 0.5) for a, b in R] for R in rings]         # shadow on the paving
            k.put(pc.SimplifyPolygons(k.poly(*[[I.p(a, b, 0.002) for a, b in R] for R in sh]), pc.PFT_EVENODD), mix(plate, ink, 0.2))
            W_ = []
            for R in rings:
                area = sum(R[i][0] * R[(i + 1) % len(R)][1] - R[(i + 1) % len(R)][0] * R[i][1] for i in range(len(R)))
                hole = any(R is not Q and abs(sum(Q[i][0] * Q[(i + 1) % len(Q)][1] - Q[(i + 1) % len(Q)][0] * Q[i][1] for i in range(len(Q)))) > abs(area) for Q in rings)
                sg = (1 if area > 0 else -1) * (-1 if hole else 1)
                for i in range(len(R)):
                    a, b = R[i], R[(i + 1) % len(R)]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    L = math.hypot(dx, dy)
                    if L < 1e-6:
                        continue
                    nx, ny = dy / L * sg, -dx / L * sg                        # outward
                    if nx + ny > 1e-6:
                        W_.append(((a[0] + a[1] + b[0] + b[1]), a, b, nx, ny, L))
            for _d, a, b, nx, ny, L in sorted(W_, key=lambda q: q[0]):
                t = max(0.0, min(1.0, (nx - ny) / 1.414 * 0.5 + 0.5))          # 0 left side, 1 right side
                F([(*a, 0), (*b, 0), (*b, h), (*a, h)], mix(left, right, t), False)
                # a pale band round the foot and a row of windows on the long straight sides
                pt = lambda u, z: (a[0] + (b[0] - a[0]) * u / L + nx * 0.004, a[1] + (b[1] - a[1]) * u / L + ny * 0.004, z)
                F([pt(0, 0), pt(L, 0), pt(L, 0.14), pt(0, 0.14)], mix(mix(left, right, t), ink, 0.3), False)
                if L > 1.0 and (abs(nx) > 0.98 or abs(ny) > 0.98):
                    q = int((L - 0.2) / 0.62)
                    m0 = (L - q * 0.62) / 2
                    door = rng.randrange(q) if q and (ny > 0.9 or rng.random() < 0.4) else -1
                    for j in range(q):
                        u = m0 + 0.62 * j + 0.12
                        for r_, z in enumerate((0.42, 1.18)):
                            if j == door and r_ == 0:
                                F([pt(u - 0.02, 0), pt(u + 0.4, 0), pt(u + 0.4, 0.86), pt(u - 0.02, 0.86)], mix(c, ink, 0.62), lw=0.6)
                                F([pt(u + 0.05, 0.45), pt(u + 0.33, 0.45), pt(u + 0.33, 0.78), pt(u + 0.05, 0.78)], glass, False)
                                continue
                            lit = (j * 7 + r_ * 3 + n) % 4 != 0
                            F([pt(u, z), pt(u + 0.38, z), pt(u + 0.38, z + 0.48), pt(u, z + 0.48)], glass if lit else mix(glass, ink, 0.45), lw=0.55)
                            F([pt(u + 0.06, z + 0.02), pt(u + 0.15, z + 0.02), pt(u + 0.26, z + 0.46), pt(u + 0.17, z + 0.46)], mix(glass if lit else mix(glass, ink, 0.45), WHITE, 0.5), False)
            for _d, a, b, nx, ny, L in W_:                                    # vertical edges at real corners only
                if L > 0.5:
                    for p in (a, b):
                        I.line([(*p, 0), (*p, h)], 0.8)
            T_ = pc.SimplifyPolygons(k.poly(*[[I.p(a, b, h) for a, b in R] for R in rings]), pc.PFT_EVENODD)
            k.put(_off(T_, I.lw * k.U / 2, pc.JT_ROUND), ink)
            k.put(T_, mix(c, WHITE, 0.62))
            In = _off(P, -26, pc.JT_ROUND)                               # a rim round a sunken roof
            ir = [[I.p(ox + u / SC * f, oy + v / SC * f, h) for u, v in R] for R in In if len(R) > 2]
            if ir:
                Z = pc.SimplifyPolygons(k.poly(*ir), pc.PFT_EVENODD)
                k.put(_off(Z, I.lw * 0.35 * k.U, pc.JT_ROUND), mix(c, ink, 0.4))
                k.put(Z, mix(c, ink, 0.16))
                Z2 = _clip(Z, [[(int(u), int(v + 0.16 * s * k.U * SC)) for u, v in R] for R in Z], AND)
                if Z2:
                    k.put(Z2, top)
        x0, x1 = min(p[0] for R in rings for p in R), max(p[0] for R in rings for p in R)
        y0, y1 = min(p[1] for R in rings for p in R), max(p[1] for R in rings for p in R)
        I.add((x0, y0, 0, x1, y1, h), letter)
        # people, trees and things on the roof
        In = _off(P, -58, pc.JT_MITER)
        sp, tries = [], 0
        want = rng.choice([4, 5, 6])
        while len(sp) < want and tries < 300 and In:
            tries += 1
            a, b = rng.uniform(x0, x1), rng.uniform(y0, y1)
            q = (int((a - ox) / f * SC), int((b - oy) / f * SC))
            if sum(1 for R in In if pc.PointInPolygon(q, R) != 0) % 2 == 1 and all(math.hypot(a - u, b - v_) > 1.35 for u, v_ in sp):
                sp.append((a, b))
        for i, (a, b) in enumerate(sp):
            what = rng.choice(["who", "who", "tree", "sun", "table", "who", "ac", "dog"])
            if what == "who":
                who(a, b, h)
            elif what == "tree":
                tree(a, b, h, 0.85)
            elif what == "sun":                                               # a parasol
                def para(a=a, b=b, c2=rng.choice([z for z in cs if z != c])):
                    I.tube((a, b, h), 0.035, 0.95, "z", WHITE)
                    u, v_ = I.p(a, b, h + 1.18)
                    r = 0.55 * s
                    D = [(u + r * math.cos(TAU * i / 48), v_ + 0.24 * s + 0.5 * r * math.sin(TAU * i / 48)) for i in range(48)]
                    for i in range(8):
                        S_ = k.poly([(u, v_)] + [D[(i * 6 + j) % 48] for j in range(7)])
                        k.put(_off(S_, I.lw * 0.35 * k.U, pc.JT_ROUND), ink)
                    for i in range(8):
                        k.put(k.poly([(u, v_)] + [D[(i * 6 + j) % 48] for j in range(7)]), c2 if i % 2 else WHITE)
                I.add((a - 0.5, b - 0.5, h, a + 0.5, b + 0.5, h + 1.2), para)
            elif what == "table":
                I.add((a - 0.3, b - 0.3, h, a + 0.3, b + 0.3, h + 0.6), lambda a=a, b=b: (I.tube((a, b, h), 0.05, 0.4, "z", mix(ink, WHITE, 0.5)), I.tube((a, b, h + 0.4), 0.3, 0.06, "z", WHITE), I.tube((a + 0.08, b, h + 0.46), 0.06, 0.14, "z", c)))
            elif what == "ac":
                I.add((a - 0.28, b - 0.25, h, a + 0.28, b + 0.25, h + 0.4), lambda a=a, b=b: (I.box(a - 0.28, b - 0.25, h, 0.56, 0.5, 0.4, mix(WHITE, ink, 0.14)), I.disc((a, b, h + 0.402), 0.17, "z", mix(ink, WHITE, 0.3), lw=0.6)))
            else:
                def dog(a=a, b=b, z=h, c2=rng.choice(["#C8783A", "#F2E2C8", "#4A3A34"])):
                    I.box(a - 0.2, b - 0.09, z + 0.14, 0.4, 0.18, 0.18, c2)
                    for q in (-0.18, 0.1):
                        I.box(a + q, b - 0.07, z, 0.07, 0.14, 0.15, c2)
                    I.box(a + 0.14, b - 0.1, z + 0.26, 0.2, 0.2, 0.2, c2)
                I.add((a - 0.25, b - 0.12, h, a + 0.35, b + 0.12, h + 0.5), dog)
        # a ladder against the foot of the letter
        if rng.random() < 0.5:
            for R in rings:
                E_ = [(a, b) for a, b in zip(R, R[1:] + R[:1]) if abs(a[1] - y1) < 0.02 and abs(b[1] - y1) < 0.02 and abs(a[0] - b[0]) > 0.9]
                if E_:
                    a, b = E_[0]
                    x = a[0] + (b[0] - a[0]) * rng.choice([0.25, 0.75])
                    _ladder(I, x, y1 + 0.01, 0, h * 1.02, WHITE if c != WHITE else mix(ink, WHITE, 0.4))
                    break
    # ------------------------------------------------ on the street round the word
    for i in range(int((TW + 2 * e) / 1.5)):
        x = -e + 0.7 + 1.5 * i + rng.uniform(-0.3, 0.3)
        q = rng.random()
        if q < 0.68:
            who(x, TD + rng.uniform(0.75, 1.45), 0)
        elif q < 0.9:
            tree(x, TD + 1.3, 0, 1.0)
    for i in range(int((TD + e) / 1.7)):
        yy = 0.4 + 1.7 * i + rng.uniform(-0.3, 0.3)
        if rng.random() < 0.5:
            who(TW + rng.uniform(0.7, 1.4), yy, 0)
        elif rng.random() < 0.6:
            tree(TW + 1.3, yy, 0, 1.0)

    def van(x, y, c):
        def f_():
            for a in (0.28, 1.15):
                I.tube((x + a, y + 0.62, 0.16), 0.16, 0.1, "y", ink)
            I.box(x, y, 0.14, 1.05, 0.7, 0.72, c)
            I.box(x + 1.05, y, 0.14, 0.42, 0.7, 0.46, mix(c, WHITE, 0.25))
            F([(x + 0.85, y + 0.703, 0.5), (x + 1.04, y + 0.703, 0.5), (x + 1.04, y + 0.703, 0.78), (x + 0.85, y + 0.703, 0.78)], glass, lw=0.5)
            for a in (0.28, 1.15):
                I.disc((x + a, y + 0.722, 0.16), 0.07, "y", WHITE, False)
        I.add((x, y, 0, x + 1.47, y + 0.72, 0.86), f_)
    if TW > 6:
        van(TW * rng.uniform(0.2, 0.6), -1.5, cs[0])
    if len(rows) > 1:                                                         # a street between the rows
        for r in range(len(rows) - 1):
            y0 = (r + 1) * (LH + 2.6) - 1.7
            for i in range(int(TW / 1.6)):
                if rng.random() < 0.7:
                    who(0.6 + 1.6 * i, y0 + rng.uniform(0, 0.7), 0)
    I.flush()
    # ------------------------------------------------ hot air balloons and clouds in the free corners
    lv = rng.uniform
    spots = [(0.86, 0.15, 1.0), (0.12, 0.83, 0.85), (0.71, 0.09, 0.6), (0.3, 0.93, 0.5)] if X > 1.2 else [(0.2, 0.13, 1.0), (0.8, 0.12, 0.8), (0.2, 0.87, 0.85), (0.82, 0.88, 1.0)] if Y > 1.3 else [(0.12, 0.12, 0.8), (0.88, 0.88, 0.7)]
    for i, (u, w_, q) in enumerate(spots):
        x, y, r = X * u, Y * w_, 0.075 * q * (1.35 if Y > 1.3 else 1)
        if i % 2 == 0 or Y > 1.3 and i < 3:
            c1, c2 = cs[i % 5], WHITE if cs[i % 5] != WHITE else cs[(i + 1) % 5]
            prof = lambda z: smooth([(x, y - r), (x + z * r * 0.72, y - r * 0.72), (x + z * r, y - r * 0.05), (x + z * r * 0.62, y + r * 0.72), (x + z * r * 0.24, y + r * 1.12)], False, 10)
            A = k.poly(prof(-1) + prof(1)[::-1])
            k.put(_off(A, 0.0016 * k.U, pc.JT_ROUND), ink)
            k.put(A, c1)
            for a, b in ((-0.72, -0.36), (0.0, 0.36), (0.72, 1.0)):
                k.put(k.poly(prof(a) + prof(b)[::-1]), c2)
            for a in (-0.2, 0.2):
                k.put(pen(k, [(x + a * r * 1.1, y + 1.12 * r), (x + a * r * 0.8, y + 1.5 * r)], 0.0016), ink)
            for e_, c3 in ((0.0014, ink), (0, "#C8843E")):
                k.put(k.box(x - 0.19 * r - e_, y + 1.48 * r - e_, x + 0.19 * r + e_, y + 1.78 * r + e_, 0.05 * r), c3)
        else:
            Z = _merge([z for a, b, p in ((-0.8, 0.1, 0.4), (-0.2, -0.15, 0.6), (0.5, 0.0, 0.48), (1.0, 0.2, 0.3)) for z in k.ell(x + a * r, y + b * r, p * r)] + k.box(x - 1.2 * r, y + 0.1 * r, x + 1.3 * r, y + 0.5 * r, 0.2 * r))
            k.put(Z, mix(bg, WHITE, 0.6))
    del lv
    seal(doc, W, H)
    nm = " ".join(rows) if " " in word else word
    title = "The Word %s As Giant Isometric Letters With Doors, Windows And Tiny People, Small Town Built From Type" % nm.title()
    return doc, _out("word_town", "Isometric Word Town: %s" % nm.title(), title, ["Isometric Letter Town", "Giant Letters With People", "%s Isometric Typography" % nm.title()], "Letters as tall as houses spell %s; people walk, sit and work on their roofs." % nm.title(),
                     ["typography", "isometric", "letters", nm.lower(), "word", "people", "town", "3d type", "business", "concept", "teamwork", "building", "text"], cs[:4], bg)


# ---------------------------------------------------------------- the fair
#        sky top, sky low, dark, lights (4), name
FAIR = [("#1B1450", "#E8579A", "#120A30", ["#FFD85A", "#FF5F7A", "#5CE0E0", "#FFFFFF"], "Night"), ("#1C2F6E", "#F98A6A", "#14122E", ["#FFE07A", "#F2545B", "#6FE0C0", "#FFF6E0"], "Dusk"), ("#F28A5A", "#FFE2A0", "#4A1530", ["#FFFFFF", "#E8304E", "#2F9FA8", "#FFC83A"], "Sunset"), ("#5FC4CF", "#FDF1CC", "#1E3A4E", ["#FFFFFF", "#E8432E", "#F6BE3A", "#F27AA0"], "Summer Day"), ("#2A0E3E", "#B04AE0", "#140622", ["#FFE05A", "#FF4FA0", "#5AF0D0", "#FFFFFF"], "Violet Night")]


def fun_fair(rng, W, H, pal=None):
    top, low, dark, lt, name = _colors(rng, FAIR)
    doc, k, X, Y, m = _start(W, H, low, dark)
    v = rng.uniform
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    night = luminance(top) < 0.15
    gy = Y * 0.88 if Y < 1.3 else Y * 0.86
    tall = Y > 1.3
    U = 1.0 if not tall else 1.08
    n = 80
    for i in range(n):
        y = -0.02 + (Y + 0.04) * i / n
        k.put(k.poly([(-0.1, y), (X + 0.1, y), (X + 0.1, y + Y / n + 0.004), (-0.1, y + Y / n + 0.004)]), mix(top, low, min(1, (i / (n * 0.86)) ** 1.1)))
    sky = lambda y: mix(top, low, min(1, (max(0, y) / (Y * 0.86)) ** 1.1))
    layer = lambda t: mix(mix(top, low, 0.62), dark, t)                       # how far a thing stands back
    if night:
        for _ in range(int(90 * X * Y)):
            x, y, r = v(0, X), v(0, Y * 0.62), v(0.001, 0.0026)
            k.put(k.ell(x, y, r), mix(sky(y), WHITE, 0.75))
    mx = X * v(0.12, 0.88)
    k.put(k.ell(mx, Y * 0.17, 0.07), mix(lt[0], WHITE, 0.45))
    if night:
        k.put(_clip(k.ell(mx, Y * 0.17, 0.07), k.ell(mx + 0.03, Y * 0.155, 0.062), AND), sky(Y * 0.16))
    for _ in range(4 if not tall else 6):                                     # flat clouds
        x, y, w = v(0, X), v(0.06, Y * 0.5), v(0.07, 0.15)
        k.put(k.box(x - w, y, x + w, y + 0.018, 0.009) + k.box(x - w * 0.5, y - 0.018, x + w * 0.7, y + 0.004, 0.009), mix(sky(y), WHITE, 0.16 if night else 0.5))
    if night:                                                                 # fireworks
        for _ in range(3 if not tall else 4):
            x, y, r, c = X * v(0.08, 0.92), Y * v(0.08, 0.34), v(0.05, 0.1), rng.choice(lt)
            for q in range(3):
                for i in range(14 - 3 * q):
                    a = TAU * i / (14 - 3 * q) + q * 0.2
                    r0, r1 = r * (0.3 - 0.08 * q + 0.32 * (2 - q) * 0.6), r * (0.58 - 0.1 * q + 0.32 * (2 - q) * 0.62)
                    k.put(pen(k, [(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a) + 0.004)], 0.0026), mix(sky(y), c, 0.85))
                    k.put(k.ell(x + r1 * math.cos(a), y + r1 * math.sin(a) + 0.004, 0.0032), mix(c, WHITE, 0.4))
    bulb = lambda x, y, r, c: (k.put(k.ell(x, y, r * 2.0), mix(c, layer(0.5), 0.62)), k.put(k.ell(x, y, r), mix(c, WHITE, 0.35))) if night else k.put(k.ell(x, y, r * 1.2), c)
    # ------------------------------------------------ far: town and hills
    c = layer(0.1)
    P = [(-0.1, Y + 0.1)]
    x = -0.1
    while x < X + 0.1:
        w, h_ = v(0.03, 0.08), v(0.1, 0.24)
        P += [(x, gy - h_), (x + w, gy - h_)]
        x += w
    k.put(k.poly(P + [(X + 0.1, Y + 0.1)]), c)
    k.put(k.poly([(-0.1, Y + 0.1)] + [(-0.1 + (X + 0.2) * i / 50, gy - 0.1 - 0.035 * math.sin(i * 0.3 + 1) - 0.02 * math.sin(i * 0.72)) for i in range(51)] + [(X + 0.1, Y + 0.1)]), layer(0.2))
    # ------------------------------------------------ the big wheel
    side = rng.choice([-1, 1])
    R = 0.3 * U if not tall else min(0.4, X * 0.52)
    wx, wy = X / 2 + side * X * (0.27 if X > 1.2 else 0.18), gy - R - 0.12
    c, c2 = layer(0.42), layer(0.6)
    for z in (-1, 1):
        k.put(k.poly([(wx - 0.008, wy), (wx + 0.008, wy), (wx + z * R * 0.52 + 0.011, gy + 0.02), (wx + z * R * 0.52 - 0.011, gy + 0.02)]), c2)
    ring = lambda r, w, col: k.put(pen(k, [(wx + r * math.cos(TAU * i / 120), wy + r * math.sin(TAU * i / 120)) for i in range(120)], w, True), col)
    N = 16
    a0 = v(0, 1)
    S = []
    for i in range(N):
        a = a0 + TAU * i / N
        S += pen(k, [(wx, wy), (wx + R * math.cos(a), wy + R * math.sin(a))], 0.0042)
        S += pen(k, [(wx + R * 0.72 * math.cos(a), wy + R * 0.72 * math.sin(a)), (wx + R * math.cos(a + TAU / N), wy + R * math.sin(a + TAU / N))], 0.0026)
    k.put(fix(S), c)
    for r, w in ((1.0, 0.011), (0.93, 0.004), (0.72, 0.006), (0.3, 0.005)):
        ring(R * r, w, c)
    for i in range(N * 3):
        a = a0 + TAU * i / (N * 3)
        bulb(wx + R * math.cos(a), wy + R * math.sin(a), 0.0034, lt[i % 3])
    for i in range(N):
        a = a0 + TAU * i / N
        for q in (0.3, 0.5, 0.72):
            bulb(wx + R * q * math.cos(a), wy + R * q * math.sin(a), 0.0026, lt[(i + int(q * 10)) % 3])
        gx, gy_ = wx + R * math.cos(a), wy + R * math.sin(a)                  # cabins hang straight down
        g = 0.034 * (R / 0.3)
        cc = mix(lt[1 + i % 2], c2, 0.15)
        k.put(pen(k, [(gx, gy_), (gx, gy_ + 0.4 * g)], 0.004), c2)
        k.put(k.poly([(gx - 0.62 * g, gy_ + 0.55 * g), (gx, gy_ + 0.12 * g), (gx + 0.62 * g, gy_ + 0.55 * g)]), cc)
        k.put(k.poly([(gx - 0.5 * g, gy_ + 0.55 * g), (gx + 0.5 * g, gy_ + 0.55 * g), (gx + 0.5 * g, gy_ + 0.95 * g), (gx - 0.5 * g, gy_ + 0.95 * g)]), mix(lt[0], WHITE, 0.3))
        k.put(k.poly([(gx - 0.56 * g, gy_ + 0.9 * g), (gx + 0.56 * g, gy_ + 0.9 * g), (gx + 0.4 * g, gy_ + 1.35 * g), (gx - 0.4 * g, gy_ + 1.35 * g)]), cc)
        k.put(k.ell(gx, gy_ + 0.75 * g, 0.12 * g), c2)
    k.put(k.poly(_star(wx, wy, R * 0.2, 10, 0.62)), lt[1])
    k.put(k.ell(wx, wy, R * 0.09), lt[0])
    # ------------------------------------------------ the coaster on the other side
    c = layer(0.5)
    f = -side
    ex = X / 2 + f * X * 0.02
    far = X / 2 + f * (X / 2 + 0.1)
    span = abs(far - ex)
    hgt = 0.42 * U if not tall else 0.5
    q = [(0.0, 0.1), (0.1, 0.3), (0.24, 0.96), (0.36, 0.86), (0.48, 0.2), (0.57, 0.24), (0.68, 0.7), (0.79, 0.6), (0.88, 0.26), (1.0, 0.44)]
    L = smooth([(ex + f * a * span, gy - 0.03 - b * hgt) for a, b in q], False, 18)
    S = []
    for i in range(0, len(L), 4):
        S += pen(k, [L[i], (L[i][0], gy + 0.02)], 0.0045)
        if i + 4 < len(L):
            for z in range(1, 6):
                y = gy + 0.02 - z * 0.085 * U
                if y > max(L[i][1], L[i + 4][1]):
                    S += pen(k, [(L[i][0], y), (L[i + 4][0], y)], 0.0028)
                    S += pen(k, [(L[i][0], y), (L[i + 4][0], y + 0.085 * U)], 0.0024)
    k.put(fix(S), mix(c, layer(0.2), 0.35))
    k.put(pen(k, L, 0.012), c)
    k.put(pen(k, [(a, b - 0.016) for a, b in L], 0.0045), lt[1] if not night else mix(lt[2], c, 0.2))
    for i in range(2, len(L), 5):
        bulb(L[i][0], L[i][1] + 0.0, 0.003, lt[i % 3])
    j = int(len(L) * 0.17)                                                    # a train on its way down
    for z in range(5):
        a, b = L[j + z * 3], L[j + z * 3 + 2]
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        flip = -1 if math.cos(t) > 0 else 1
        Q = lambda pts: k.poly([(mid[0] + p, mid[1] + r) for p, r in _rot([(p, r * -flip) for p, r in pts], t)])
        k.put(Q([(-0.017, -0.006), (0.017, -0.006), (0.017, -0.03), (0.006, -0.034), (-0.017, -0.026)]), lt[1] if z else lt[0])
        for u in (-0.006, 0.008):
            k.put(Q([(u + 0.0062 * math.cos(TAU * i / 12), -0.042 + 0.0062 * math.sin(TAU * i / 12)) for i in range(12)]), dark)
            k.put(Q([(u - 0.001, -0.04), (u + 0.003, -0.04), (u - 0.004, -0.064), (u - 0.008, -0.062)]), dark)
    # ------------------------------------------------ tents and stalls
    def tent(x, w, h, c1, c2_, t):
        """A round striped tent with a flag and scalloped edge, w wide."""
        d = lambda c: mix(c, dark, t)
        y0, ye = gy + 0.02, gy - h * 0.5
        n_ = 9
        B = k.poly([(x - w * 0.46, ye), (x + w * 0.46, ye), (x + w * 0.5, y0), (x - w * 0.5, y0)])
        k.put(B, d(c2_))
        for i in range(n_):
            if i % 2 == 0:
                a, b = math.sin(math.pi * (i / n_ - 0.5)), math.sin(math.pi * ((i + 1) / n_ - 0.5))
                k.put(k.poly([(x + a * w * 0.46, ye), (x + b * w * 0.46, ye), (x + b * w * 0.5, y0), (x + a * w * 0.5, y0)]), d(c1))
        k.put(_clip(B, k.poly([(x + w * 0.2, 0), (x + w, 0), (x + w, Y), (x + w * 0.24, Y)]), AND), d(mix(c1, dark, 0.35))) if False else None
        door = k.poly(smooth([(x - w * 0.085, y0), (x - w * 0.06, ye + h * 0.2), (x, ye + h * 0.1)], False, 8) + smooth([(x, ye + h * 0.1), (x + w * 0.06, ye + h * 0.2), (x + w * 0.085, y0)], False, 8))
        k.put(door, mix(lt[0], WHITE, 0.2) if night else d(dark))
        roof = lambda u: smooth([(x + u * w * 0.03, gy - h), (x + u * w * 0.24, gy - h * 0.74), (x + u * w * 0.54, ye)], False, 10)
        A, Bz = roof(-1), roof(1)
        k.put(k.poly(A + Bz[::-1]), d(c2_))
        for i in range(n_):
            if i % 2 == 0:
                a, b = math.sin(math.pi * (i / n_ - 0.5)), math.sin(math.pi * ((i + 1) / n_ - 0.5))
                k.put(k.poly(roof(a) + roof(b)[::-1]), d(c1))
        for i in range(n_ * 2):
            a, b = -0.54 + 1.08 * i / (n_ * 2), -0.54 + 1.08 * (i + 1) / (n_ * 2)
            k.put(k.poly([(x + a * w, ye - 0.002)] + [(x + (a + (b - a) * q_ / 8) * w, ye + h * 0.055 * math.sin(math.pi * q_ / 8) + 0.004) for q_ in range(9)] + [(x + b * w, ye - 0.002)]), d(c1 if i % 2 else c2_))
            bulb(x + b * w, ye, 0.0026, lt[0])
        k.put(pen(k, [(x, gy - h + 0.01), (x, gy - h - h * 0.2)], 0.004), d(dark))
        k.put(k.poly(smooth([(x, gy - h - h * 0.2), (x + h * 0.12, gy - h - h * 0.17), (x + h * 0.24, gy - h - h * 0.15)], False, 6) + smooth([(x + h * 0.24, gy - h - h * 0.12), (x + h * 0.12, gy - h - h * 0.13), (x, gy - h - h * 0.08)], False, 6)), d(lt[1]))
    red, cream = lt[1], "#FFF6E0"
    alt = lt[2]
    if X > 1.2:
        tent(X * 0.5 - side * X * 0.36, 0.36 * U, 0.3 * U, red, cream, 0.16)
        tent(X * 0.5 + side * X * 0.42, 0.32 * U, 0.25 * U, alt, cream, 0.2)
        tent(X * 0.5 - side * X * 0.19, 0.21 * U, 0.19 * U, lt[0], red, 0.08)
    else:
        tent(X * 0.16, 0.34 * U, 0.26 * U, red, cream, 0.16)
        tent(X * 0.86, 0.32 * U, 0.24 * U, alt, cream, 0.16)
    # ------------------------------------------------ the gate: a giant clown whose mouth is the way in
    gx = X / 2 + (side * X * 0.1 if X > 1.2 else 0)
    r = 0.155 * U
    cy = gy - r * 1.18
    E = lambda a, b, p, q_=None: k.ell(gx + a * r, cy + b * r, p * r, (q_ or p) * r)
    M = lambda pts, nn=10: k.poly(smooth([(gx + a * r, cy + b * r) for a, b in pts], True, nn))
    ol = lambda A, c, w=0.0032: (k.put(_off(A, w * k.U, pc.JT_ROUND), dark), k.put(A, c))
    for z in (-1, 1):                                                         # posts with a striped roof
        ol(k.poly([(gx + z * 1.55 * r - 0.018, cy - 0.45 * r), (gx + z * 1.55 * r + 0.018, cy - 0.45 * r), (gx + z * 1.55 * r + 0.018, gy + 0.03), (gx + z * 1.55 * r - 0.018, gy + 0.03)]), cream)
        for i in range(5):
            y = cy - 0.3 * r + i * 0.36 * r
            if y < gy:
                k.put(k.poly([(gx + z * 1.55 * r - 0.018, y + 0.014), (gx + z * 1.55 * r + 0.018, y - 0.014), (gx + z * 1.55 * r + 0.018, y + 0.004), (gx + z * 1.55 * r - 0.018, y + 0.032)]), red)
        ol(k.ell(gx + z * 1.55 * r, cy - 0.56 * r, 0.026), lt[0])
    hc = lt[2] if lt[2] != WHITE else lt[0]
    for z in (-1, 1):
        ol(fix([q_ for a, b, p in ((1.02, -0.5, 0.36), (1.22, -0.12, 0.38), (1.05, 0.25, 0.34)) for q_ in E(z * a, b, p)]), hc)
    ol(M([(0, -1.02), (0.5, -0.9), (0.9, -0.45), (0.98, 0.1), (0.97, 0.75), (0.95, 1.9), (-0.95, 1.9), (-0.97, 0.75), (-0.98, 0.1), (-0.9, -0.45), (-0.5, -0.9)]), cream)
    k.put(k.poly([(gx - 1.2 * r, gy + 0.02), (gx + 1.2 * r, gy + 0.02), (gx + 1.2 * r, gy + r), (gx - 1.2 * r, gy + r)]), layer(0.78))
    for z in (-1, 1):
        k.put(E(z * 0.4, -0.3, 0.24, 0.34), alt if alt != hc else lt[0])
        ol(E(z * 0.38, -0.24, 0.17, 0.22), WHITE, 0.002)
        k.put(E(z * 0.36, -0.19, 0.085, 0.12), dark)
        k.put(E(z * 0.36 - 0.03, -0.24, 0.03), WHITE)
        k.put(E(z * 0.7, 0.22, 0.14), mix(red, cream, 0.55))
        k.put(pen(k, [(gx + (z * 0.22) * r, cy - 0.66 * r), (gx + z * 0.42 * r, cy - 0.8 * r), (gx + z * 0.62 * r, cy - 0.66 * r)], 0.055 * r), dark)
    Mo = M([(-0.78, 0.36), (-0.35, 0.46), (0.35, 0.46), (0.78, 0.36), (0.8, 0.75), (0.72, 1.3), (-0.72, 1.3), (-0.8, 0.75)])
    ol(_clip(Mo, k.poly([(0, 0), (X, 0), (X, gy + 0.02), (0, gy + 0.02)]), AND), red)
    In = _clip(M([(-0.6, 0.52), (-0.3, 0.6), (0.3, 0.6), (0.6, 0.52), (0.6, 0.9), (0.54, 1.5), (-0.54, 1.5), (-0.6, 0.9)]), k.poly([(0, 0), (X, 0), (X, gy + 0.02), (0, gy + 0.02)]), AND)
    k.put(In, mix(dark, lt[0], 0.12))
    k.put(_clip(In, k.ell(gx, gy + 0.02, 0.42 * r, 0.62 * r), AND), mix(lt[0], WHITE, 0.25))
    for i in range(5):                                                        # teeth
        a = -0.4 + 0.2 * i
        k.put(_clip(k.box(gx + (a - 0.085) * r, cy + 0.42 * r, gx + (a + 0.085) * r, cy + 0.72 * r, 0.04 * r), In, AND), WHITE)
    ol(E(0, 0.12, 0.2), red)
    k.put(E(-0.06, 0.05, 0.055), WHITE)
    ol(k.poly([(gx - 0.36 * r, cy - 0.92 * r), (gx + 0.04 * r, cy - 1.72 * r), (gx + 0.4 * r, cy - 0.9 * r)]), alt if alt != hc else red)
    for t in (0.3, 0.6):
        k.put(k.ell(gx + (0.02 + 0.02 * t) * r, cy - (0.92 + 0.5 * t) * r, 0.055 * r), lt[0])
    ol(k.ell(gx + 0.04 * r, cy - 1.74 * r, 0.1 * r), lt[0])
    # ------------------------------------------------ strings of light, people and the ground
    for z in range(3 if not tall else 4):
        x0, x1, y0, y1 = -0.05, X + 0.05, Y * v(0.44, 0.56), Y * v(0.44, 0.56)
        if z % 2:
            x0, x1 = (gx + 1.55 * r, X + 0.05)
            y0 = cy - 0.56 * r
        elif z == 2:
            x0, x1 = -0.05, gx - 1.55 * r
            y1 = cy - 0.56 * r
        if z == 0:
            continue
        L = [(x0 + (x1 - x0) * i / 40, y0 + (y1 - y0) * i / 40 + 0.07 * math.sin(math.pi * i / 40)) for i in range(41)]
        k.put(pen(k, L, 0.0022), dark)
        for i in range(2, 40, 3):
            a, b = L[i]
            c = lt[i % 4]
            k.put(k.poly([(a - 0.011, b), (a + 0.011, b), (a, b + 0.026)]), c) if z == 1 else bulb(a, b + 0.007, 0.005, c)
    G = [(-0.1 + (X + 0.2) * i / 50, gy + 0.012 + 0.006 * math.sin(i * 0.5)) for i in range(51)]
    k.put(k.poly(G + [(X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), layer(0.78))
    for q_ in range(9):                                                       # the way that leads in
        w0 = 0.5 * r + 0.012 * q_
        y = gy + 0.02 + (Y - gy) * (q_ / 9) ** 1.2
        k.put(k.ell(gx, y, w0 * (1 + q_ * 0.28), 0.006 + 0.002 * q_), mix(layer(0.78), lt[0], 0.2 if night else 0.4))

    def folk(x, y, h, c, kind):
        """A small dark figure: walking, with a child, or with a balloon."""
        f_ = rng.choice([1, -1])
        Q = lambda pts: k.poly([(x + f_ * a * h, y + b * h) for a, b in pts])
        B = Q(smooth([(-0.09, -0.8), (0.07, -0.8), (0.13, -0.5), (0.12, -0.34), (-0.13, -0.34), (-0.13, -0.5)], True, 6)) + k.ell(x + f_ * 0.01 * h, y - 0.9 * h, 0.085 * h)
        st = v(0.06, 0.13)
        for z in (-1, 1):
            B += k.poly([(x + (p) * h * f_, y + q_ * h) for p, q_ in _limb([(z * 0.04, -0.4), (z * 0.05 + 0.01, -0.2), (z * st, 0.0)], 0.12, 0.07)[0]])
        if kind == 1:
            B += Q([(0.05, -0.74), (0.09, -0.76), (0.27, -0.98), (0.24, -1.01)])
            k.put(pen(k, [(x + f_ * 0.25 * h, y - 0.98 * h), (x + f_ * 0.3 * h, y - 1.55 * h)], 0.0018), dark)
            bc = rng.choice(lt[:3])
            k.put(k.ell(x + f_ * 0.3 * h, y - 1.75 * h, 0.17 * h, 0.21 * h), bc)
            k.put(k.ell(x + f_ * 0.24 * h, y - 1.83 * h, 0.04 * h, 0.06 * h), mix(bc, WHITE, 0.6))
        elif kind == 2:
            B += k.poly([(x + f_ * a * h, y + b * h) for a, b in smooth([(0.23, -0.44), (0.33, -0.44), (0.35, -0.2), (0.21, -0.2)], True, 5)]) + k.ell(x + f_ * 0.28 * h, y - 0.51 * h, 0.07 * h) + Q([(0.24, -0.22), (0.28, -0.22), (0.27, 0.0), (0.23, 0.0)]) + Q([(0.3, -0.22), (0.34, -0.22), (0.35, 0.0), (0.31, 0.0)]) + Q([(0.09, -0.7), (0.13, -0.68), (0.26, -0.4), (0.22, -0.39)])
        k.put(fix(B), c)
    for q_, (y, h, c, n_) in enumerate(((gy + 0.03, 0.06, layer(0.95), int(9 * X)), (gy + 0.075, 0.085, mix(dark, "#000000", 0.2), int(6 * X)))):
        for i in range(n_):
            x = X * (i + v(0.15, 0.85)) / n_
            if q_ and abs(x - gx) < 0.09:
                continue
            folk(x, y + v(-0.006, 0.006), h * v(0.88, 1.08) * U, c, rng.choice([0, 0, 1, 2]))
    k.put(k.poly([(-0.1, Y + 0.1)] + [(-0.1 + (X + 0.2) * i / 60, Y - 0.012 - 0.008 * math.sin(i * 0.8)) for i in range(61)] + [(X + 0.1, Y + 0.1)]), mix(dark, "#000000", 0.35))
    for _ in range(4):                                                        # balloons that got away
        x, y, r_ = X * v(0.05, 0.95), Y * v(0.12, 0.5), v(0.014, 0.024)
        c = rng.choice(lt[:3])
        k.put(pen(k, [(x, y + r_), (x + 0.006, y + r_ * 2), (x - 0.004, y + r_ * 3.2)], 0.0014), mix(sky(y), dark, 0.5))
        k.put(k.ell(x, y, r_, r_ * 1.2), c)
        k.put(k.ell(x - r_ * 0.35, y - r_ * 0.45, r_ * 0.2, r_ * 0.3), mix(c, WHITE, 0.6))
    seal(doc, W, H)
    title = "Fun Fair On A %s With Ferris Wheel, Roller Coaster, Circus Tents And Giant Clown Gate, Layered Carnival Scene" % name.replace("Dusk", "Dusky Evening").replace("Sunset", "Sunset Evening")
    return doc, _out("fun_fair", "%s Carnival" % name, title, ["Carnival Night Scene", "Fun Fair Background", "Clown Gate Amusement Park"], "A Ferris wheel, a roller coaster and striped tents glow behind a gate in the shape of a clown's face.",
                     ["carnival", "fun fair", "amusement park", "ferris wheel", "roller coaster", "circus", "clown", "tent", "fireworks" if night else "summer", "crowd", "festival", "layers", "lights"], [top, *lt[:3]], low)


# ---------------------------------------------------------------- the sea
#        sky top, sky low, sea, dark, sun, name
SEAS = [("#F2643D", "#FFE08A", "#C8385A", "#2E0F34", "#FFF6C8", "Sunset"), ("#1E2C6E", "#F2A0A8", "#2F4FA0", "#0C1236", "#FFE9C0", "Dawn"), ("#4FB8D0", "#EAF8E8", "#1F7FA0", "#0A2A44", "#FFFBE0", "Bright"), ("#0B1A3E", "#4FA0C0", "#153A66", "#050C22", "#F6F9E0", "Moonlit"), ("#6A2F8E", "#FFB46A", "#8A3A8E", "#1E0A38", "#FFEBAA", "Violet"), ("#1F7A6E", "#F6E8A8", "#1A6A6A", "#07262C", "#FFF8D0", "Emerald")]


def tall_ship(rng, W, H, pal=None):
    top, low, sea, dark, sun, name = _colors(rng, SEAS)
    doc, k, X, Y, m = _start(W, H, low, dark)
    v = rng.uniform
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    tall = Y > 1.3
    hz = Y * (0.6 if not tall else 0.62)
    n = 80
    for i in range(n):
        k.put(k.poly([(-0.1, -0.02 + hz * i / n), (X + 0.1, -0.02 + hz * i / n), (X + 0.1, hz * (i + 1) / n + 0.02), (-0.1, hz * (i + 1) / n + 0.02)]), mix(top, low, (i / (n - 1)) ** 0.9))
    sky = lambda y: mix(top, low, min(1, max(0, y / hz)) ** 0.9)
    f = rng.choice([1, -1])                                                   # the ship heads this way
    sx, sr = X / 2 - f * X * (0.05 if X > 1.2 else 0.02), 0.27 if not tall else 0.34
    sy = hz - sr * 0.62
    for i in range(5):
        k.put(_clip(k.ell(sx, sy, sr * (1.75 - 0.16 * i)), k.poly([(-1, -1), (X + 1, -1), (X + 1, hz), (-1, hz)]), AND), mix(sky(sy), sun, 0.09 * (i + 1)))
    k.put(_clip(k.ell(sx, sy, sr), k.poly([(-1, -1), (X + 1, -1), (X + 1, hz), (-1, hz)]), AND), sun)
    if name == "Moonlit":
        for a, b, r in ((-0.4, -0.3, 0.16), (0.3, -0.5, 0.1), (0.45, 0.05, 0.14), (-0.1, 0.15, 0.09), (-0.6, 0.2, 0.08)):
            k.put(k.ell(sx + a * sr, sy + b * sr, r * sr), mix(sun, sky(sy), 0.18))
        for _ in range(int(80 * X * Y)):
            x, y, r = v(0, X), v(0, hz * 0.8), v(0.001, 0.0028)
            if math.hypot(x - sx, y - sy) > sr * 1.1:
                k.put(k.ell(x, y, r), mix(sky(y), WHITE, 0.8))
    for _ in range(6 if not tall else 9):                                     # clouds: rounds on a flat foot
        x, y, w = v(-0.05, X + 0.05), v(0.05, hz * 0.66), v(0.08, 0.17)
        Z = []
        for i in range(5):
            u = -0.8 + 0.4 * i
            r = w * (0.2 + 0.16 * math.cos(u * 1.4)) * v(0.8, 1.15)
            Z += k.ell(x + u * w, y - r * 0.3, r)
        Z = _clip(fix(Z + k.box(x - w * 1.1, y - 0.004, x + w * 1.1, y + 0.02, 0.01)), k.poly([(-1, -1), (X + 1, -1), (X + 1, y + 0.008), (-1, y + 0.008)]), AND)
        c = mix(sky(y), WHITE, v(0.25, 0.5))
        k.put(Z, c)
        k.put(_clip(Z, k.poly([(-1, y - 0.012), (X + 1, y - 0.012), (X + 1, Y), (-1, Y)]), AND), mix(c, sky(y), 0.35))
    # ------------------------------------------------ far coast
    for j in range(2):
        c = mix(low, sea, 0.35 + 0.25 * j)
        P = [(-0.1, hz + 0.01)]
        s1 = v(0, 6)
        for i in range(61):
            x = -0.1 + (X + 0.2) * i / 60
            e = max(0, abs(x - sx) / X - 0.16 + 0.05 * j)
            P.append((x, hz - e * (0.34 - 0.1 * j) * (1 + 0.35 * math.sin(i * 0.5 + s1) + 0.2 * math.sin(i * 1.3 + s1))))
        k.put(k.poly(P + [(X + 0.1, hz + 0.01)]), c)
    # ------------------------------------------------ water: level bands and the path of the sun
    for i in range(46):
        y = hz + (Y - hz + 0.05) * i / 46
        k.put(k.poly([(-0.1, y), (X + 0.1, y), (X + 0.1, y + (Y - hz) / 46 + 0.006), (-0.1, y + (Y - hz) / 46 + 0.006)]), mix(mix(low, sea, 0.7), mix(sea, dark, 0.45), i / 45))
    for i in range(30):
        t = i / 30
        y = hz + 0.006 + (Y - hz) * t ** 1.25
        w = sr * (0.75 + 0.5 * t) * v(0.35, 1.0)
        k.put(k.ell(sx + v(-0.1, 0.1) * (0.4 + t), y, w, 0.0018 + 0.0045 * t), mix(mix(low, sea, 0.6 + 0.4 * t), sun, 0.6 - 0.3 * t))

    def wave(y, amp, wl, c, c2, ph, foam):
        """A row of curling waves; every crest rolls over the way the wind blows."""
        P = []
        x = -wl * 1.5 + ph * wl
        while x < X + wl:
            q = [(0.0, 0.0), (0.2, -0.12), (0.38, -0.42), (0.55, -0.86), (0.74, -1.0), (0.9, -0.88), (0.94, -0.7), (0.83, -0.76), (0.74, -0.62), (0.76, -0.36), (0.88, -0.1), (1.0, 0.0)]
            P.append([(x + a * wl, y + b * amp) for a, b in smooth(q, False, 7)])
            x += wl
        if f < 0:
            P = [[(X - a, b) for a, b in L] for L in P]
        A = []
        for L in P:
            A += k.poly(L + [(L[-1][0], Y + 0.1), (L[0][0], Y + 0.1)])
        k.put(fix(A), c)
        for L in P:
            n_ = len(L)
            i0, i1 = int(n_ * 0.1), int(n_ * 0.52)
            Q = L[i0:i1]
            k.put(pen(k, [(a, b + 0.006 + 0.02 * amp) for a, b in Q], amp * 0.055), c2)
            k.put(pen(k, [(a + f * 0.0, b + amp * 0.24) for a, b in L[int(n_ * 0.14):int(n_ * 0.44)]], amp * 0.035), c2)
            if foam:
                for i in range(int(n_ * 0.42), int(n_ * 0.62), 3):
                    k.put(k.ell(L[i][0], L[i][1], amp * v(0.05, 0.1)), mix(c2, WHITE, 0.55))
    c_ = lambda t: mix(mix(low, sea, 0.75), dark, t)
    foe = rng.choice(["none", "whale", "kraken", "none", "dolphins"])
    wave(hz + 0.055, 0.026, 0.13, c_(0.1), mix(c_(0.1), sun, 0.3), v(0, 1), False)
    # ------------------------------------------------ lighthouse on its rock
    lx = X / 2 + f * X * (0.37 if X > 1.2 else 0.34)
    u = 0.34 if not tall else 0.4
    ly = hz + 0.05
    c = c_(0.55)
    if rng.random() < 0.85:
        by = ly - u * 0.98
        if name in ("Moonlit", "Dawn", "Violet"):                             # its light sweeps over the ship
            for q in range(4):
                w = 0.2 - 0.045 * q
                k.put(k.poly([(lx, by), (lx - f * 2, by - 0.95 - w), (lx - f * 2, by - 0.95 + w)]), mix(sky(by * 0.6), sun, 0.1 * (q + 1)))
        Rk = [(-0.42, 0.12), (-0.36, 0.0), (-0.27, -0.06), (-0.2, -0.17), (-0.1, -0.2), (0.08, -0.21), (0.16, -0.15), (0.26, -0.12), (0.33, -0.02), (0.44, 0.03), (0.5, 0.12)]
        k.put(k.poly([(lx + a * u, ly + b * u) for a, b in Rk]), c)
        for q in ([(-0.36, 0.0), (-0.27, -0.06), (-0.2, -0.17), (-0.17, -0.04), (-0.24, 0.08)], [(-0.1, -0.2), (0.0, -0.205), (-0.02, -0.08), (-0.09, -0.02)], [(0.16, -0.15), (0.26, -0.12), (0.2, 0.0), (0.12, -0.04)]):
            k.put(k.poly([(lx + a * u, ly + b * u) for a, b in q]), mix(c, sun, 0.2))
        tw = [(-0.085, -0.19), (-0.055, -0.86), (0.055, -0.86), (0.085, -0.19)]
        Tw = k.poly([(lx + a * u, ly + b * u) for a, b in tw])
        k.put(Tw, mix(WHITE, sky(ly - 0.2), 0.12))
        for i in range(3):
            y = ly - (0.32 + 0.21 * i) * u
            k.put(_clip(Tw, k.poly([(0, y), (X + 1, y), (X + 1, y - 0.105 * u), (0, y - 0.105 * u)]), AND), "#E0483E" if name != "Moonlit" else "#B83A4E")
        k.put(_clip(Tw, k.poly([(lx + 0.028 * u * f, 0), (lx + f, 0), (lx + f, Y), (lx + 0.04 * u * f, Y)]), AND), mix(dark, "#E0483E", 0.35)) if False else None
        for b in (-0.36, -0.6):
            k.put(k.box(lx - 0.014 * u, ly + (b - 0.05) * u, lx + 0.014 * u, ly + b * u, 0.013 * u), dark)
        k.put(k.poly([(lx - 0.085 * u, ly - 0.855 * u), (lx + 0.085 * u, ly - 0.855 * u), (lx + 0.075 * u, ly - 0.89 * u), (lx - 0.075 * u, ly - 0.89 * u)]), dark)
        k.put(k.poly([(lx - 0.045 * u, ly - 0.89 * u), (lx + 0.045 * u, ly - 0.89 * u), (lx + 0.045 * u, ly - 1.0 * u), (lx - 0.045 * u, ly - 1.0 * u)]), mix(sun, WHITE, 0.3))
        for a in (-0.045, 0.0, 0.045):
            k.put(k.poly([(lx + (a - 0.005) * u, ly - 0.89 * u), (lx + (a + 0.005) * u, ly - 0.89 * u), (lx + (a + 0.005) * u, ly - 1.0 * u), (lx + (a - 0.005) * u, ly - 1.0 * u)]), dark)
        k.put(k.poly([(lx - 0.07 * u, ly - 0.995 * u), (lx + 0.07 * u, ly - 0.995 * u), (lx, ly - 1.1 * u)]), "#E0483E")
        k.put(k.poly([(lx + 0.13 * u, ly - 0.15 * u), (lx + 0.13 * u, ly - 0.27 * u), (lx + 0.19 * u, ly - 0.33 * u), (lx + 0.25 * u, ly - 0.27 * u), (lx + 0.25 * u, ly - 0.11 * u)]), mix(c, WHITE, 0.35))
        k.put(k.poly([(lx + 0.115 * u, ly - 0.265 * u), (lx + 0.19 * u, ly - 0.345 * u), (lx + 0.265 * u, ly - 0.265 * u)]), dark)
        k.put(k.box(lx + 0.17 * u, ly - 0.24 * u, lx + 0.21 * u, ly - 0.19 * u, 0.002), sun)
    # ------------------------------------------------ the ship
    q = 0.46 if not tall else min(0.6, X * 0.86)
    ox, oy = sx - f * (0.06 if X > 1.2 else 0.0), hz + 0.1 * (1 if not tall else 1.3)
    tl = v(-0.05, 0.03) * f
    G = lambda pts: [(ox + a, oy + b) for a, b in _rot([(f * a * q, b * q) for a, b in pts], tl)]
    P_ = lambda pts: k.poly(G(pts))
    S_ = lambda pts, n_=10: P_(smooth(pts, True, n_))
    Ln = lambda pts, w: pen(k, G(pts), w * q)
    hull = mix("#7A3A24", dark, 0.35) if name not in ("Moonlit",) else mix("#4A4A6E", dark, 0.3)
    sail = mix(WHITE, low, 0.12)
    shade = mix(sail, mix(sea, dark, 0.3), 0.3)
    masts = [(-0.3, 0.84), (0.02, 1.0), (0.32, 0.86)]
    rope = mix(dark, hull, 0.3)
    for a, b in ((masts[0], masts[1]), (masts[1], masts[2])):
        k.put(Ln([(a[0], -a[1]), (b[0], -b[1])], 0.004), rope)
    k.put(Ln([(-0.3, -0.84), (-0.52, -0.2)], 0.004) + Ln([(0.32, -0.86), (0.72, -0.24)], 0.004) + Ln([(0.32, -0.6), (0.64, -0.2)], 0.004), rope)
    k.put(P_([(0.42, -0.1), (0.76, -0.27), (0.765, -0.255), (0.44, -0.06)]), hull)                       # bowsprit
    for j, (a, b, c3) in enumerate((((0.36, -0.74), (0.72, -0.25), (0.42, -0.16)), ((0.35, -0.52), (0.62, -0.2), (0.4, -0.13)))):         # foresails
        k.put(P_(smooth([a, ((a[0] + b[0]) / 2 + 0.05, (a[1] + b[1]) / 2 - 0.02), b], False, 10) + smooth([b, ((b[0] + c3[0]) / 2, (b[1] + c3[1]) / 2 + 0.03), c3], False, 8)[1:] + smooth([c3, ((a[0] + c3[0]) / 2 + 0.03, (a[1] + c3[1]) / 2), a], False, 8)[1:]), sail if j else shade)
    for n_, (x, h) in enumerate(masts):
        k.put(P_([(x - 0.012, 0), (x - 0.006, -h), (x + 0.006, -h), (x + 0.012, 0)]), hull)
        R = [(0.16, 0.245, 0.165), (0.43, 0.2, 0.145), (0.655, 0.155, 0.12)]
        for j, (z0, w, h1) in enumerate(R):                                   # square sails, full of wind
            z0, w, h1 = z0 * h, w * (0.72 + 0.28 * h), h1 * 1.38 * h
            y0, y1 = -z0 - h1, -z0
            A = smooth([(x - w * 0.42, y0), (x + 0.0, y0 - 0.008), (x + w * 0.42, y0)], False, 8) + smooth([(x + w * 0.42, y0), (x + w * 0.66, (y0 + y1) / 2), (x + w * 0.58, y1)], False, 8)[1:] + smooth([(x + w * 0.58, y1), (x + 0.06 * w, y1 - 0.045), (x - w * 0.5, y1)], False, 8)[1:] + smooth([(x - w * 0.5, y1), (x - w * 0.3, (y0 + y1) / 2), (x - w * 0.42, y0)], False, 8)[1:-1]
            Z = P_(A)
            k.put(_off(Z, 0.0016 * k.U, pc.JT_ROUND), mix(dark, hull, 0.4))
            k.put(Z, sail)
            k.put(_clip(Z, P_(smooth([(x - w * 0.8, y0 - 0.02), (x - w * 0.06, (y0 + y1) / 2 - 0.02), (x - w * 0.26, y1 + 0.02)], False, 8) + [(x - w, y1 + 0.03), (x - w, y0 - 0.03)]), AND), shade)
            for z in (0.33, 0.66):
                k.put(_clip(Ln([(x - w * (0.42 - 0.84 * z), y0), (x - w * (0.5 - 1.08 * z) + 0.05 * w, y1)], 0.0032), Z, AND), mix(shade, dark, 0.15))
            if n_ == 1 and j == 0:                                            # a mark on the big sail
                k.put(_clip(P_(_star(x + w * 0.1, (y0 + y1) / 2, 0.055, 5, 0.5)), Z, AND), "#E0483E")
            k.put(Ln([(x - w * 0.46, y0), (x + w * 0.46, y0)], 0.012), hull)
        fl = smooth([(x, -h), (x - 0.05, -h + 0.012 - 0.03), (x - 0.12, -h + 0.0)], False, 8)
        k.put(P_(fl + [(a, b + 0.045 - 0.012 * i / len(fl)) for i, (a, b) in reversed(list(enumerate(fl)))]), "#E0483E")
    k.put(P_(smooth([(-0.32, -0.36), (-0.46, -0.3), (-0.58, -0.17)], False, 8) + [(-0.33, -0.12)]), shade)       # spanker
    Hl = P_([(-0.56, -0.2), (-0.47, -0.19), (-0.46, -0.11), (-0.3, -0.095), (0.18, -0.085), (0.34, -0.1), (0.36, -0.135), (0.53, -0.16), (0.47, -0.02), (0.36, 0.09), (-0.4, 0.1), (-0.5, 0.02)])
    k.put(Hl, hull)
    k.put(_clip(P_([(-0.6, -0.055), (-0.2, -0.045), (0.3, -0.05), (0.6, -0.1), (0.6, -0.06), (0.3, -0.012), (-0.2, -0.005), (-0.6, -0.015)]), Hl, AND), mix(sun, WHITE, 0.3))
    for i in range(9):
        k.put(P_([(-0.4 + 0.085 * i, -0.038), (-0.375 + 0.085 * i, -0.038), (-0.375 + 0.085 * i, -0.016), (-0.4 + 0.085 * i, -0.016)]), dark)
    k.put(_clip(P_([(-0.6, 0.03), (0.6, 0.02), (0.6, 0.2), (-0.6, 0.2)]), Hl, AND), mix(hull, dark, 0.45))
    for i in range(3):
        k.put(P_([(-0.535 + 0.03 * i, -0.165), (-0.518 + 0.03 * i, -0.165), (-0.518 + 0.03 * i, -0.13), (-0.535 + 0.03 * i, -0.13)]) if i < 2 else k.ell(*G([(-0.565, -0.24)])[0], 0.012 * q), mix(sun, WHITE, 0.2))
    # ------------------------------------------------ whatever else lives here
    if foe == "kraken":
        c = mix("#C8385A" if name not in ("Sunset", "Violet") else "#2F8F8A", dark, 0.28)
        for a, h, t, w in ((-0.66, 0.62, 1, 0.085), (-0.5, 0.36, -1, 0.06), (0.56, 0.5, -1, 0.075), (0.78, 0.34, 1, 0.055)):
            b0 = (a, 0.24)
            L = smooth([b0, (a - t * 0.05, -h * 0.35), (a + t * 0.02, -h * 0.75), (a + t * 0.14, -h * 0.98), (a + t * 0.24, -h * 0.86), (a + t * 0.2, -h * 0.72)], False, 10)
            T_ = P_(_limb(L, w, w * 0.16)[0])
            k.put(T_, c)
            for i in range(4, len(L) - 6, 5):                                 # suckers
                p, r = L[i], L[i + 1]
                d = math.hypot(r[0] - p[0], r[1] - p[1]) or 1
                ww = (w + (w * 0.16 - w) * i / len(L)) * 0.3 * t
                k.put(_clip(k.ell(*G([(p[0] - (r[1] - p[1]) / d * ww, p[1] + (r[0] - p[0]) / d * ww)])[0], (w * 0.17 * (1 - 0.7 * i / len(L))) * q), T_, AND), mix(c, WHITE, 0.5))
    c1, c2, c3 = c_(0.32), c_(0.55), c_(0.8)
    h1 = (Y - hz)
    wave(hz + 0.115 * (1 if not tall else 1.35) + 0.03, 0.05, 0.24, c1, mix(c1, sun, 0.32), v(0, 1), True)
    if foe == "whale":
        wx, wy, r = X / 2 - f * X * 0.33, hz + 0.2 * (1 if not tall else 1.4), 0.15
        d = mix(dark, sea, 0.25)
        k.put(k.poly([(wx + a * r, wy + b * r) for a, b in smooth([(-0.16, 0.7), (-0.1, 0.1), (-0.14, -0.28), (-0.6, -0.62), (-0.95, -0.52), (-0.72, -0.86), (-0.3, -0.8), (0.0, -0.52), (0.3, -0.8), (0.72, -0.86), (0.95, -0.52), (0.6, -0.62), (0.14, -0.28), (0.1, 0.1), (0.16, 0.7)], True, 8)]), d)
        for a, b, t in ((-0.35, 0.05, 0.05), (0.32, 0.0, 0.04), (-0.55, 0.2, 0.03), (0.5, 0.18, 0.035)):
            k.put(k.ell(wx + a * r, wy + b * r, t * r * 1.6, t * r * 2.4), mix(sun, WHITE, 0.5))
    elif foe == "dolphins":
        d = mix(dark, sea, 0.3)
        for a, b, r in ((-0.4, 0.13, 0.13), (-0.27, 0.17, 0.1)):
            wx, wy = X / 2 + f * a * X * 0.8, hz + b * (1 if not tall else 1.4)
            D = k.poly([(wx + f * p * r, wy + s_ * r) for p, s_ in smooth([(-1.0, 0.42), (-0.62, -0.06), (-0.1, -0.32), (0.45, -0.2), (0.78, 0.06), (1.04, 0.16), (0.8, 0.22), (0.45, 0.16), (0.0, 0.08), (-0.5, 0.2), (-0.86, 0.5)], True, 8)]) + k.poly([(wx + f * p * r, wy + s_ * r) for p, s_ in ((-0.12, -0.28), (-0.22, -0.62), (0.16, -0.27))]) + k.poly([(wx + f * p * r, wy + s_ * r) for p, s_ in ((-0.88, 0.36), (-1.28, 0.36), (-0.98, 0.5), (-1.04, 0.82), (-0.8, 0.52))]) + k.poly([(wx + f * p * r, wy + s_ * r) for p, s_ in ((0.1, 0.05), (0.02, 0.4), (0.32, 0.1))])
            k.put(fix(D), d)
            k.put(k.ell(wx + f * 0.62 * r, wy - 0.0 * r, 0.03 * r), WHITE)
    wave(hz + 0.56 * h1, 0.085, 0.37, c2, mix(c2, sun, 0.3), v(0, 1), True)
    wave(hz + 0.84 * h1, 0.12, 0.52, c3, mix(c3, sun, 0.24), v(0, 1), True)
    for _ in range(7 if not tall else 10):                                    # gulls
        x, y, r = v(0.05, X - 0.05), v(0.06, hz * 0.72), v(0.012, 0.026)
        k.put(k.poly([(x + a * r, y + b * r) for a, b in smooth([(-1.2, -0.25), (-0.6, -0.62), (0, 0.0)], False, 6) + smooth([(0, 0.0), (0.6, -0.62), (1.2, -0.25)], False, 6)[1:] + smooth([(1.2, -0.25), (0.6, -0.42), (0, 0.24)], False, 6)[1:] + smooth([(0, 0.24), (-0.6, -0.42), (-1.2, -0.25)], False, 6)[1:-1]]), mix(dark, sky(y), 0.25))
    seal(doc, W, H)
    nm = {"none": "", "whale": " And A Whale", "kraken": " And A Giant Kraken", "dolphins": " And Dolphins"}[foe]
    title = "Tall Ship Under Full Sail With Lighthouse, Curling Waves%s, %s Layered Seascape Adventure Poster" % (nm, name)
    return doc, _out("tall_ship", "%s Tall Ship%s" % (name, nm), title, ["Sailing Ship Seascape", "Vintage Adventure Poster", "%s Ocean Landscape" % name], "A ship with three masts sails past a lighthouse through rows of rolling waves.",
                     ["ship", "sailing ship", "sea", "ocean", "waves", "lighthouse", "adventure", "pirate", "seascape", "layers", "sunset" if name != "Moonlit" else "moon", "nautical", foe if foe != "none" else "travel"], [top, sea, sun, dark], low)


STYLES = {"word_town": "Giant word as a town (isometric)", "fun_fair": "Carnival with a clown gate", "tall_ship": "Tall ship, waves and lighthouse"}
GENERATORS = {k: globals()[k] for k in STYLES}
