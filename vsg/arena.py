"""Two sports scenes:

  iso_stadium      an isometric stadium bowl: two tiers of seats full of a many-coloured crowd, aisles, a concourse,
                   staircases down the outside wall, a ring of flag poles, and a soccer pitch, American football field
                   or athletics track with tiny players. Everything is sorted back to front, so it overlaps correctly.
  sport_spotlight  a "hero" sports background: clusters of glowing stadium lights, strings of lights and sparkles over
                   a field in perspective, with the sport's ball (and a bat, tee or plate) in front.
Flat colour only: glows are rings of colour stepping toward the background.
"""
import math

from .core import Doc, Path, rect, circle, ellipse, polygon, star, smooth_closed, mix, shade
from .brand import Pen
from . import sports3 as S3

C30, S30 = math.cos(math.pi / 6), 0.5

# simple national flags that can be drawn exactly: (name, kind, colours)
FLAGS = [("France", "v3", ["#0055A4", "#FFFFFF", "#EF4135"]), ("Italy", "v3", ["#009246", "#FFFFFF", "#CE2B37"]),
         ("Ireland", "v3", ["#169B62", "#FFFFFF", "#FF883E"]), ("Belgium", "v3", ["#000000", "#FDDA24", "#EF3340"]),
         ("Nigeria", "v3", ["#008751", "#FFFFFF", "#008751"]), ("Peru", "v3", ["#D91023", "#FFFFFF", "#D91023"]),
         ("Germany", "h3", ["#000000", "#DD0000", "#FFCE00"]), ("Netherlands", "h3", ["#AE1C28", "#FFFFFF", "#21468B"]),
         ("Austria", "h3", ["#ED2939", "#FFFFFF", "#ED2939"]), ("Hungary", "h3", ["#CE2939", "#FFFFFF", "#477050"]),
         ("Estonia", "h3", ["#0072CE", "#000000", "#FFFFFF"]), ("Lithuania", "h3", ["#FDB913", "#006A44", "#C1272D"]),
         ("Colombia", "col", ["#FCD116", "#003893", "#CE1126"]), ("Poland", "h2", ["#FFFFFF", "#DC143C"]),
         ("Ukraine", "h2", ["#0057B7", "#FFD700"]), ("Indonesia", "h2", ["#FF0000", "#FFFFFF"]),
         ("Japan", "disc", ["#FFFFFF", "#BC002D"]), ("Bangladesh", "disc", ["#006A4E", "#F42A41"]),
         ("Switzerland", "swiss", ["#DA291C", "#FFFFFF"]), ("Denmark", "nordic", ["#C8102E", "#FFFFFF"]),
         ("Sweden", "nordic", ["#006AA7", "#FECC02"]), ("Finland", "nordic", ["#FFFFFF", "#002F6C"]),
         ("Norway", "nordic2", ["#BA0C2F", "#FFFFFF", "#00205B"]), ("Iceland", "nordic2", ["#02529C", "#FFFFFF", "#DC1E35"]),
         ("Chile", "chile", ["#FFFFFF", "#D52B1E", "#0039A6"]), ("Czechia", "czech", ["#FFFFFF", "#D7141A", "#11457E"]),
         ("Ivory Coast", "v3", ["#F77F00", "#FFFFFF", "#009E60"]), ("Mali", "v3", ["#14B53A", "#FCD116", "#CE1126"]),
         ("Romania", "v3", ["#002B7F", "#FCD116", "#CE1126"]), ("Bolivia", "h3", ["#D52B1E", "#F9E300", "#007934"]),
         ("Gabon", "h3", ["#009E60", "#FCD116", "#3A75C4"]), ("Sierra Leone", "h3", ["#1EB53A", "#FFFFFF", "#0072C6"])]


def _flag(pen, P, kind, cols):
    """P(u, v) maps the flag's own 0..1 square (u along, v down) to the page, so the flag can wave."""
    def quad(u0, v0, u1, v1, c):
        pts = [P(u0 + (u1 - u0) * t / 6, v0) for t in range(7)] + [P(u1, v0 + (v1 - v0) * t / 3) for t in range(1, 4)] + \
              [P(u1 - (u1 - u0) * t / 6, v1) for t in range(1, 7)] + [P(u0, v1 - (v1 - v0) * t / 3) for t in range(1, 3)]
        pen(polygon(pts), fill=c)
    if kind == "v3":
        for i, c in enumerate(cols):
            quad(i / 3, 0, (i + 1) / 3, 1, c)
    elif kind == "h3":
        for i, c in enumerate(cols):
            quad(0, i / 3, 1, (i + 1) / 3, c)
    elif kind == "h2":
        quad(0, 0, 1, 0.5, cols[0])
        quad(0, 0.5, 1, 1, cols[1])
    elif kind == "col":
        quad(0, 0, 1, 0.5, cols[0])
        quad(0, 0.5, 1, 0.75, cols[1])
        quad(0, 0.75, 1, 1, cols[2])
    elif kind == "disc":
        quad(0, 0, 1, 1, cols[0])
        cx, cy = 0.5 if cols[0] == "#FFFFFF" else 0.45, 0.5
        pen(polygon([P(cx + 0.18 * math.cos(a) * 0.66, cy + 0.3 * math.sin(a)) for a in [i / 24 * math.tau for i in range(24)]]), fill=cols[1])
    elif kind == "swiss":
        quad(0, 0, 1, 1, cols[0])
        quad(0.42, 0.18, 0.58, 0.82, cols[1])
        quad(0.3, 0.4, 0.7, 0.6, cols[1])
    elif kind in ("nordic", "nordic2"):
        quad(0, 0, 1, 1, cols[0])
        quad(0.28, 0, 0.42, 1, cols[1])
        quad(0, 0.42, 1, 0.58, cols[1])
        if kind == "nordic2":
            quad(0.31, 0, 0.39, 1, cols[2])
            quad(0, 0.46, 1, 0.54, cols[2])
    elif kind == "chile":
        quad(0, 0, 1, 0.5, cols[0])
        quad(0, 0.5, 1, 1, cols[1])
        quad(0, 0, 0.36, 0.5, cols[2])
        pen(star(*P(0.18, 0.25), 0.04 * abs(P(1, 0)[0] - P(0, 0)[0]) + 1, 0.016 * abs(P(1, 0)[0] - P(0, 0)[0]) + 0.4, 5), fill="#FFFFFF")
    elif kind == "czech":
        quad(0, 0, 1, 0.5, cols[0])
        quad(0, 0.5, 1, 1, cols[1])
        pen(polygon([P(0, 0), P(0.5, 0.5), P(0, 1)]), fill=cols[2])


# ================================================================== isometric stadium
STADIUM_LOOKS = [  # name, background, concrete, seat a, seat b, outer wall, wall dark, apron
    ("Classic", "#FFFFFF", "#D5D8DE", "#C4C8CF", "#B6BAC2", "#D9A877", "#B7814F", "#C98B5A"),
    ("Sky", "#E8F3FC", "#D5D8DE", "#C4C8CF", "#B6BAC2", "#CFD5DD", "#9AA4B1", "#C98B5A"),
    ("Night", "#0E1B33", "#59647A", "#4A5468", "#3F4859", "#3A4356", "#283043", "#6B4B34"),
    ("Sunset", "#FDE3C8", "#D9CFC6", "#C9BFB6", "#BCB1A8", "#C77B4A", "#94522B", "#C98B5A"),
    ("Mint", "#EAF7F1", "#D3DCD8", "#C1CBC6", "#B4BEB9", "#8FB9A8", "#5F8D7B", "#C98B5A"),
]
CROWD = ["#E53935", "#1E88E5", "#FDD835", "#43A047", "#FB8C00", "#8E24AA", "#FFFFFF", "#212121", "#00ACC1", "#F06292",
         "#6D4C41", "#C0CA33"]


def iso_stadium(rng, W, H, pal):
    lname, bg, conc, sa, sb, wall, wall_d, apron = rng.choice(STADIUM_LOOKS)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    kind = rng.choice(["soccer", "soccer", "football", "track"])
    L, Wd = (105.0, 68.0) if kind != "football" else (110.0, 49.0)
    ap = 9.0 if kind != "track" else 16.0                       # apron (or running track) round the field
    A0, B0 = L / 2 + ap, Wd / 2 + ap
    n_lo, n_hi, step_d, rise_lo, rise_hi = 12, 10, 1.6, 0.75, 1.1
    gap_d = 4.0                                                   # concourse between the tiers
    rows = []
    d, z = 0.0, 2.5
    for i in range(n_lo):
        rows.append((d, z))
        d += step_d
        z += rise_lo
    lo_top = (d, z)
    d += gap_d
    z += 3.0
    for i in range(n_hi + 1):
        rows.append((d, z))
        d += step_d
        z += rise_hi
    D, Z = rows[-1]
    expo = 4.0

    def ring(a, b, th):
        c, s = math.cos(th), math.sin(th)
        return (a * math.copysign(abs(c) ** (2 / expo), c), b * math.copysign(abs(s) ** (2 / expo), s))

    def proj(x, y, z):
        return ((x - y) * C30, (x + y) * S30 - z)
    # fit the whole thing to the page
    ext = []
    for th in [i / 64 * math.tau for i in range(64)]:
        x, y = ring(A0 + D + 6, B0 + D + 6, th)
        ext += [proj(x, y, 0), proj(x, y, Z + 22)]
    xs, ys = [p[0] for p in ext], [p[1] for p in ext]
    k = min(W * 0.92 / (max(xs) - min(xs)), H * 0.9 / (max(ys) - min(ys)))
    ox, oy = W / 2 - (max(xs) + min(xs)) / 2 * k, H / 2 - (max(ys) + min(ys)) / 2 * k

    def P(x, y, z=0.0):
        px, py = proj(x, y, z)
        return (ox + px * k, oy + py * k)
    items = []                                                    # (depth, draw function)
    # ---- the field (drawn first: it's the lowest thing, inside everything)
    gz = 2.0

    def field():
        pen(polygon([P(*ring(A0, B0, th), gz) for th in [i / 120 * math.tau for i in range(120)]]), fill=apron)
        grass = rng.choice(["#3E8E41", "#4A9B4E", "#2F7D3A"])
        hl, hw = L / 2, Wd / 2
        n = 12 if kind != "football" else 11
        for i in range(n):
            u0 = -hl + L * i / n
            pen(polygon([P(u0, -hw, gz), P(u0 + L / n, -hw, gz), P(u0 + L / n, hw, gz), P(u0, hw, gz)]),
                fill=grass if i % 2 else shade(grass, -0.07))
        lw = max(1.0, k * 0.22)

        def ln(pts, closed=False):
            p = Path().M(*P(*pts[0], gz))
            for q in pts[1:]:
                p.L(*P(*q, gz))
            if closed:
                p.Z()
            pen(p, stroke="#FFFFFF", width=lw)
        ln([(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)], True)
        if kind == "football":
            for yd in range(10, 101, 10):
                u = -hl + 5 + yd * 0.9144
                if u < hl - 5:
                    ln([(u, -hw), (u, hw)])
            for side in (-1, 1):
                ez = (side * hl, -hw), (side * (hl - 9.1), -hw), (side * (hl - 9.1), hw), (side * hl, hw)
                pen(polygon([P(*q, gz) for q in ez]), fill=rng.choice(["#1E3A8A", "#B91C1C", "#0F766E"]))
                ln([(side * (hl - 9.1), -hw), (side * (hl - 9.1), hw)])
        else:
            ln([(0, -hw), (0, hw)])
            ln([(9.15 * math.cos(a), 9.15 * math.sin(a)) for a in [i / 40 * math.tau for i in range(41)]])
            for side in (-1, 1):
                ln([(side * hl, -20.16), (side * (hl - 16.5), -20.16), (side * (hl - 16.5), 20.16), (side * hl, 20.16)])
                ln([(side * hl, -9.16), (side * (hl - 5.5), -9.16), (side * (hl - 5.5), 9.16), (side * hl, 9.16)])
        if kind == "track":                                       # running lanes on the apron
            for j in range(1, 7):
                a_, b_ = L / 2 + 2 + j * 1.9, Wd / 2 + 2 + j * 1.9
                p = [P(*ring(a_, b_, th), gz) for th in [i / 120 * math.tau for i in range(121)]]
                path = Path().M(*p[0])
                for q in p[1:]:
                    path.L(*q)
                pen(path, stroke="#F3E3D3", width=lw * 0.7)
        # players: two teams in formation, plus goals
        from .plays import SOCCER_FORM
        ta, tb = rng.sample(["#E53935", "#1E88E5", "#FDD835", "#FFFFFF", "#212121", "#FB8C00", "#8E24AA"], 2)
        form = rng.choice(list(SOCCER_FORM))
        for team, col, sgn in ((0, ta, 1), (1, tb, -1)):
            pts = SOCCER_FORM[form] if kind != "football" else [(-3 - 2 * (i % 3), -15 + 3 * i) for i in range(11)]
            for u, v in pts:
                u_ = sgn * (u * 0.48 * L / 105 - (2 if kind != "football" else 0)) + rng.uniform(-3, 3)
                v_ = v * Wd / 68 * sgn + rng.uniform(-2, 2)
                x, y = P(u_, v_, gz)
                h = k * 1.9
                pen(ellipse(x, y, k * 0.55, k * 0.25), fill=mix(grass, "#000000", 0.35))
                pen(rect(x - k * 0.35, y - h, k * 0.7, h), fill=col)
                pen(circle(x, y - h - k * 0.35, k * 0.38), fill="#8D5524")
        if kind != "football":
            for side in (-1, 1):
                gx = side * (L / 2)
                for v in (-3.66, 3.66):
                    pen(Path().M(*P(gx, v, gz)).L(*P(gx, v, gz + 2.44)), stroke="#FFFFFF", width=lw * 1.2)
                pen(Path().M(*P(gx, -3.66, gz + 2.44)).L(*P(gx, 3.66, gz + 2.44)), stroke="#FFFFFF", width=lw * 1.2)
        else:
            for side in (-1, 1):
                gx = side * (L / 2)
                pen(Path().M(*P(gx, 0, gz)).L(*P(gx, 0, gz + 3)), stroke="#FFD54F", width=lw * 1.4)
                pen(Path().M(*P(gx, -2.8, gz + 3)).L(*P(gx, 2.8, gz + 3)), stroke="#FFD54F", width=lw * 1.4)
                for v in (-2.8, 2.8):
                    pen(Path().M(*P(gx, v, gz + 3)).L(*P(gx, v, gz + 9)), stroke="#FFD54F", width=lw * 1.4)
    field()
    # ---- the seating bowl, in small pieces sorted back to front
    N = 132
    ths = [i / N * math.tau for i in range(N)]
    aisle_every = 11
    dens = rng.uniform(0.75, 1.0)
    for r in range(len(rows) - 1):
        (d0, z0), (d1, z1) = rows[r], rows[r + 1]
        if r == n_lo - 1:                                        # the concourse: a flat walkway
            z1 = z0 + 0.0
            continue
        for j in range(N):
            t0, t1 = ths[j], ths[(j + 1) % N] + (math.tau if j == N - 1 else 0)
            a = ring(A0 + d0, B0 + d0, t0)
            b = ring(A0 + d0, B0 + d0, t1)
            c = ring(A0 + d1, B0 + d1, t1)
            e = ring(A0 + d1, B0 + d1, t0)
            depth = (a[0] + a[1] + c[0] + c[1]) / 2 + (z0 + z1) * 0.01
            aisle = j % aisle_every == 0

            def seat(a=a, b=b, c=c, e=e, z0=z0, z1=z1, r=r, aisle=aisle):
                step_col = sa if r % 2 else sb
                quad = [P(*a, z0), P(*b, z0), P(*c, z1), P(*e, z1)]
                pen(polygon(quad), fill=mix(conc, "#FFFFFF", 0.25) if aisle else step_col)
                riser = [P(*a, z0), P(*b, z0), P(*b, z0 + (z1 - z0) * 0.55), P(*a, z0 + (z1 - z0) * 0.55)]
                pen(polygon(riser), fill=shade(step_col, -0.12) if not aisle else shade(conc, 0.05))
                if aisle:
                    return
                for q in range(3):                                # people: little coloured heads and shoulders
                    if rng.random() > dens:
                        continue
                    t = (q + 0.5 + rng.uniform(-0.2, 0.2)) / 3
                    x = a[0] + (b[0] - a[0]) * t
                    y = a[1] + (b[1] - a[1]) * t
                    dx, dy = (e[0] - a[0]) * 0.35, (e[1] - a[1]) * 0.35
                    px_, py_ = P(x + dx, y + dy, z0 + (z1 - z0) * 0.35)
                    s_ = k * 0.42
                    col = rng.choice(CROWD)
                    pen(rect(px_ - s_ * 0.6, py_ - s_ * 1.2, s_ * 1.2, s_ * 1.2), fill=col)
                    pen(circle(px_, py_ - s_ * 1.55, s_ * 0.45), fill=rng.choice(["#8D5524", "#C68642", "#E0AC69", "#F1C27D", "#5C3A21"]))
            items.append((depth, seat))
    # the concourse ring and the tunnel mouths (vomitories) on it
    dc, zc = lo_top
    for j in range(N):
        t0, t1 = ths[j], ths[(j + 1) % N] + (math.tau if j == N - 1 else 0)
        a, b = ring(A0 + dc, B0 + dc, t0), ring(A0 + dc, B0 + dc, t1)
        c, e = ring(A0 + dc + gap_d, B0 + dc + gap_d, t1), ring(A0 + dc + gap_d, B0 + dc + gap_d, t0)
        depth = (a[0] + a[1] + c[0] + c[1]) / 2 + zc * 0.01

        def conc_piece(a=a, b=b, c=c, e=e, j=j):
            pen(polygon([P(*a, zc), P(*b, zc), P(*c, zc), P(*e, zc)]), fill=conc)
            hz = zc + 3.0
            pen(polygon([P(*e, zc), P(*c, zc), P(*c, hz), P(*e, hz)]), fill=shade(conc, -0.08))   # wall up to the upper tier
            if j % aisle_every == aisle_every // 2:
                m_ = ((e[0] + c[0]) / 2, (e[1] + c[1]) / 2)
                x0, y0 = P(*m_, zc)
                pen(rect(x0 - k * 1.4, y0 - k * 2.2, k * 2.8, k * 2.2), fill="#3B3F47")
        items.append((depth, conc_piece))
    # the outer wall (only the faces turned toward us), its rim, external stairs
    Dw = D + 1.0
    for j in range(N):
        t0, t1 = ths[j], ths[(j + 1) % N] + (math.tau if j == N - 1 else 0)
        a, b = ring(A0 + Dw, B0 + Dw, t0), ring(A0 + Dw, B0 + Dw, t1)
        nx, ny = (b[1] - a[1]), -(b[0] - a[0])                   # outward normal
        if nx + ny <= 0:
            continue
        depth = (a[0] + a[1] + b[0] + b[1]) / 2 + 50

        def wall_piece(a=a, b=b, j=j, nx=nx, ny=ny):
            lit = 0.5 + 0.5 * (nx - ny) / (math.hypot(nx, ny) or 1)
            col = mix(wall_d, wall, lit)
            pen(polygon([P(*a, 0), P(*b, 0), P(*b, Z + 1.2), P(*a, Z + 1.2)]), fill=col)
            pen(polygon([P(*a, Z + 1.2), P(*b, Z + 1.2), P(*b, Z + 2.2), P(*a, Z + 2.2)]), fill=shade(col, 0.12))
            for zz in (Z * 0.33, Z * 0.66):                       # banding
                pen(Path().M(*P(*a, zz)).L(*P(*b, zz)), stroke=shade(col, -0.12), width=max(1.0, k * 0.25))
            if j % 9 == 4:                                        # a flight of stairs running down along the wall
                nl = math.hypot(nx, ny) or 1
                ox_, oy_ = nx / nl, ny / nl
                tx, ty = (b[0] - a[0]), (b[1] - a[1])
                tl = math.hypot(tx, ty) or 1
                tx, ty = tx / tl, ty / tl
                run, wdt, top_z = Z * 0.9, 3.0, Z * 0.5
                m_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                t0 = (m_[0] - tx * run / 2, m_[1] - ty * run / 2)           # top end (against the wall)
                t1 = (m_[0] + tx * run / 2, m_[1] + ty * run / 2)           # bottom end
                inner = lambda p, z: P(p[0] + ox_ * 0.2, p[1] + oy_ * 0.2, z)
                outer = lambda p, z: P(p[0] + ox_ * wdt, p[1] + oy_ * wdt, z)
                side = [outer(t0, top_z), outer(t1, 0), outer(t0, 0)]
                pen(polygon(side), fill=shade(wall, -0.25))
                pen(polygon([inner(t0, top_z), outer(t0, top_z), outer(t1, 0), inner(t1, 0)]), fill=mix(wall, "#FFFFFF", 0.4))
                for s_ in range(1, 12):
                    f_ = s_ / 12
                    p_ = (t0[0] + (t1[0] - t0[0]) * f_, t0[1] + (t1[1] - t0[1]) * f_)
                    pen(Path().M(*inner(p_, top_z * (1 - f_))).L(*outer(p_, top_z * (1 - f_))), stroke=shade(wall, -0.12),
                        width=max(0.8, k * 0.18))
                pen(Path().M(*outer(t0, top_z + 1.0)).L(*outer(t1, 1.0)), stroke="#9AA0A6", width=max(0.8, k * 0.2))   # rail
        items.append((depth, wall_piece))
    # flag poles round the rim
    nflags = rng.choice([16, 20, 24, 28])
    flags = rng.sample(FLAGS, min(nflags, len(FLAGS)))
    for i, (fname, fk, fc) in enumerate(flags):
        th = (i + 0.5) / len(flags) * math.tau
        x, y = ring(A0 + Dw + 0.5, B0 + Dw + 0.5, th)
        depth = x + y + 60

        def flag_piece(x=x, y=y, fk=fk, fc=fc, ph=rng.uniform(0, 6)):
            base_z, top_z = Z + 2.2, Z + 17
            pen(Path().M(*P(x, y, base_z)).L(*P(x, y, top_z)), stroke="#9AA0A6", width=max(1.0, k * 0.3))
            fw, fh = 8.0, 5.0
            x0, y0 = P(x, y, top_z)

            def Fp(u, v):                                         # the flag waves a little
                return (x0 + u * fw * k * C30, y0 + v * fh * k + math.sin(u * 4 + ph) * k * 0.6 * u)
            _flag(pen, Fp, fk, fc)
            edge = [Fp(t / 6, 0) for t in range(7)] + [Fp(1, t / 3) for t in range(1, 4)] + \
                   [Fp(1 - t / 6, 1) for t in range(1, 7)] + [Fp(0, 1 - t / 3) for t in range(1, 3)]
            pen(polygon(edge), stroke="#8A9099", width=max(0.8, k * 0.12))
        items.append((depth, flag_piece))
    items.sort(key=lambda t: t[0])
    for _, fn in items:
        fn()
    what = {"soccer": "Soccer", "football": "American Football", "track": "Athletics"}[kind]
    subj = (f"Isometric {what} Stadium Full of Fans with International Flags, Two Tier Stands, Pitch and Players, "
            f"3D Sports Arena Vector Illustration")
    return doc, S3._info("iso_stadium", subj, ["isometric stadium", "crowd", "flags", kind + " field"],
                         ["isometric", "stadium", "arena", "crowd", "fans", "flags", "international", "world", "championship",
                          "tournament", "match", "pitch", "3d", "spectators", "sports venue", kind],
                         [bg, wall, "#3E8E41"], bg, kind="background",
                         focus=["isometric stadium", f"{what.lower()} stadium", "stadium crowd"], short=f"Isometric {what} Stadium",
                         size="large_digital")


# ================================================================== sport spotlight hero
LIGHTS = [("Blue", "#020B2E", "#0A2A7A", "#3FA9FF", "#DDF2FF"), ("Purple", "#12052B", "#3A1478", "#B26BFF", "#F2E6FF"),
          ("Red", "#2A0508", "#6E0F17", "#FF4B55", "#FFE6E8"), ("Gold", "#1E1404", "#5C3D0A", "#FFC23F", "#FFF6DD"),
          ("Teal", "#03211F", "#0B5652", "#36E0D1", "#E1FFFC")]


def _glows(pen, lights, core, sky, steps=12):
    """Soft glows for many lights: every light's rings, from the widest in, then the bright centres on top, so no
    glow covers another light. Each ring is mixed with the sky colour where it sits, so the edges disappear."""
    for i in range(steps, 0, -1):
        f = i / steps
        for x, y, r, strength in lights:
            pen(circle(x, y, r * (1 + 2.6 * f)), fill=mix(sky(y), core, strength * (1 - f) ** 1.8))
    for x, y, r, _ in lights:
        pen(circle(x, y, r), fill="#FFFFFF")


def sport_spotlight(rng, W, H, pal):
    lname, deep, mid, glow, white = rng.choice(LIGHTS)
    doc = Doc(W, H, deep)
    pen = Pen(doc)
    m = min(W, H)
    hz = H * rng.uniform(0.52, 0.6)                              # horizon
    for i in range(30):                                          # sky: brighter toward the horizon
        y = hz * i / 30
        pen(rect(0, y, W, hz / 30 + 1), fill=mix(deep, mid, (i / 30) ** 1.4))
    for k in range(8):                                           # a soft glow above the field
        f = (8 - k) / 8
        pen(ellipse(W / 2, hz, W * 0.6 * f, H * 0.18 * f), fill=mix(mid, glow, 0.08 + 0.05 * (1 - f) * 4))
    def sky(y):
        return mix(deep, mid, (max(0.0, min(1.0, y / hz))) ** 1.4)
    lights = []
    for side in (-1, 1):                                         # two clusters of big floodlights
        cx = W / 2 + side * W * 0.36
        for row in range(3):
            for c in range(3 - row):
                x = cx - side * (c * m * 0.07 + row * m * 0.035)
                y = H * 0.07 + row * m * 0.09 + c * m * 0.015
                lights.append((x, y, m * rng.uniform(0.02, 0.027), 0.45))
    n = 28                                                       # a string of lights in a gentle curve
    for i in range(n):
        t = i / (n - 1)
        x = W * (0.02 + 0.96 * t)
        y = H * 0.26 + math.sin(t * math.pi) * H * 0.06
        lights.append((x, y, m * 0.006, 0.6))
    _glows(pen, lights, glow, sky)
    for _ in range(45):                                           # sparkles
        x, y = rng.uniform(0, W), rng.uniform(0, hz * 0.95)
        s = m * rng.uniform(0.006, 0.018)
        pen(star(x, y, s, s * 0.18, 4), fill=mix(glow, "#FFFFFF", 0.5))
    sport = rng.choice(["baseball", "baseball", "football", "soccer", "basketball"])
    ground_top, ground_bot = W * 0.38, W * 1.35                  # field in perspective
    if sport == "basketball":
        wood = "#C98F55"
        pen(polygon([(W / 2 - ground_top, hz), (W / 2 + ground_top, hz), (W / 2 + ground_bot, H), (W / 2 - ground_bot, H)]), fill=wood)
        for i in range(1, 26):
            t = i / 26
            x0, x1 = W / 2 - ground_top + 2 * ground_top * t, W / 2 - ground_bot + 2 * ground_bot * t
            pen(Path().M(x0, hz).L(x1, H), stroke=shade(wood, -0.07), width=max(1.0, m * 0.0015))
        pen(Path().M(W * 0.12, H * 0.82).C(W * 0.3, H * 0.66, W * 0.7, H * 0.66, W * 0.88, H * 0.82), stroke="#FFFFFF", width=m * 0.006)
        pen(Path().M(W / 2 - ground_top, hz + 2).L(W / 2 + ground_top, hz + 2), stroke="#FFFFFF", width=m * 0.004)
    else:
        grass = rng.choice(["#2E7D32", "#388E3C", "#33691E"])
        pen(polygon([(W / 2 - ground_top, hz), (W / 2 + ground_top, hz), (W / 2 + ground_bot, H), (W / 2 - ground_bot, H)]), fill=grass)
        for i in range(10):                                       # mowing stripes in perspective
            t0, t1 = i / 10, (i + 1) / 10
            if i % 2:
                continue
            q = [(W / 2 - ground_top + 2 * ground_top * t0, hz), (W / 2 - ground_top + 2 * ground_top * t1, hz),
                 (W / 2 - ground_bot + 2 * ground_bot * t1, H), (W / 2 - ground_bot + 2 * ground_bot * t0, H)]
            pen(polygon(q), fill=shade(grass, 0.08))
        if sport == "baseball":
            dirt = "#C77D3E"
            pen(polygon([(W / 2 - W * 0.62, H * 0.74), (W / 2, hz + (H - hz) * 0.08), (W / 2 + W * 0.62, H * 0.74), (W / 2 + W * 0.7, H),
                         (W / 2 - W * 0.7, H)]), fill=dirt)
            pen(polygon([(W / 2 - W * 0.38, H * 0.8), (W / 2, hz + (H - hz) * 0.22), (W / 2 + W * 0.38, H * 0.8), (W / 2, H * 1.2)]), fill=grass)
            pen(polygon([(W / 2 - m * 0.09, H * 0.9), (W / 2 + m * 0.09, H * 0.9), (W / 2 + m * 0.1, H * 0.93), (W / 2, H * 0.96),
                         (W / 2 - m * 0.1, H * 0.93)]), fill="#FFFFFF")                  # home plate
        elif sport == "football":
            for yd in range(1, 6):
                t = yd / 6
                y = hz + (H - hz) * t ** 1.6
                half = ground_top + (ground_bot - ground_top) * t ** 1.6
                pen(Path().M(W / 2 - half, y).L(W / 2 + half, y), stroke="#FFFFFF", width=m * 0.002 * (1 + 3 * t))
            gx, gy = W / 2, hz - m * 0.01                          # goal post far away
            pen(Path().M(gx, gy).L(gx, gy - m * 0.05), stroke="#FFD54F", width=m * 0.006)
            pen(Path().M(gx - m * 0.06, gy - m * 0.05).L(gx + m * 0.06, gy - m * 0.05), stroke="#FFD54F", width=m * 0.006)
            for s_ in (-1, 1):
                pen(Path().M(gx + s_ * m * 0.06, gy - m * 0.05).L(gx + s_ * m * 0.06, gy - m * 0.14), stroke="#FFD54F", width=m * 0.006)
        else:
            gx, gy, gw, gh = W / 2, hz + (H - hz) * 0.05, W * 0.2, m * 0.08     # goal and box
            pen(Path().M(gx - gw / 2, gy).L(gx - gw / 2, gy - gh).L(gx + gw / 2, gy - gh).L(gx + gw / 2, gy), stroke="#FFFFFF", width=m * 0.006)
            for i in range(1, 12):
                x = gx - gw / 2 + gw * i / 12
                pen(Path().M(x, gy - gh).L(x, gy), stroke=mix("#FFFFFF", grass, 0.5), width=m * 0.0012)
            pen(Path().M(W / 2 - W * 0.33, H * 0.64).L(W / 2 + W * 0.33, H * 0.64), stroke="#FFFFFF", width=m * 0.004)
            pen(Path().M(W / 2 - W * 0.4, hz + 2).L(W / 2 + W * 0.4, hz + 2), stroke="#FFFFFF", width=m * 0.003)
    by = H * 0.78                                                  # the hero objects
    r = m * rng.uniform(0.09, 0.12)
    surface = "#C98F55" if sport == "basketball" else ("#C77D3E" if sport == "baseball" else "#2E7D32")
    pen(ellipse(W / 2, by + r * 0.95, r * 1.3, r * 0.22), fill=shade(surface, -0.3))
    if sport == "baseball":
        bx0, bx1 = W / 2 - r * 3.4, W / 2 + r * 3.0
        bat = smooth_closed([(bx0, by + r * 0.2), (bx0 + r * 0.3, by - r * 0.05), (bx1 - r * 2.2, by + r * 0.25), (bx1, by + r * 0.38),
                             (bx1, by + r * 0.62), (bx1 - r * 2.2, by + r * 0.72), (bx0 + r * 0.3, by + r * 0.95), (bx0, by + r * 0.7)], tension=0.4)
        pen(bat, fill="#D9823B")
        for t in (0.8, 0.9):
            x = bx0 + (bx1 - bx0) * t
            pen(rect(x, by + r * 0.3, r * 0.22, r * 0.38), fill="#C62828")
        S3.SP.baseball(doc, W / 2, by, r, -0.3)
        title_sport = "Baseball"
    elif sport == "football":
        pen(polygon([(W / 2 - r * 0.5, by + r * 0.95), (W / 2 + r * 0.5, by + r * 0.95), (W / 2 + r * 0.25, by + r * 0.6),
                     (W / 2 - r * 0.25, by + r * 0.6)]), fill="#F97316")                   # kicking tee
        S3.SP.football(doc, W / 2, by - r * 0.1, r, -1.25)
        title_sport = "American Football"
    elif sport == "basketball":
        S3.SP.basketball(doc, W / 2, by, r, 0.4)
        title_sport = "Basketball"
    else:
        pen(ellipse(W / 2, by + r * 0.95, r * 0.25, r * 0.06), fill="#FFFFFF")              # penalty spot
        S3.SP.soccer(doc, W / 2, by, r, 0.3)
        title_sport = "Soccer"
    subj = f"{title_sport} Stadium Lights Background with Ball on the Field, Glowing {lname} Spotlights and Copy Space"
    return doc, S3._info("sport_spotlight", subj, [title_sport.lower(), "stadium lights", "spotlights", "field"],
                         [title_sport.lower(), "stadium", "lights", "spotlight", "floodlights", "night game", "background",
                          "banner", "poster", "copy space", "glowing", "arena", "match", "tournament", lname.lower()],
                         [deep, glow, "#2E7D32"], deep, kind="background",
                         focus=[f"{title_sport.lower()} background", "stadium lights", "sports background"],
                         short=f"{title_sport} Stadium Lights Background", size="large_digital")


STYLES = {"iso_stadium": "Isometric stadium with crowd and flags", "sport_spotlight": "Ball under stadium lights (hero background)"}
GENERATORS = {"iso_stadium": iso_stadium, "sport_spotlight": sport_spotlight}
