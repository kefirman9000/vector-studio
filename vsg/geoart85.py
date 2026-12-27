"""Rings of silk (own designs): soft round sheets are born in the middle one after another, grow, crumple into folds and drift out of the page.
  silk_rings - with fine lines along every round edge"""
import math

import numpy as np
import pyclipper as pc

from . import anim, params
from .core import Doc, Shape, hex_to_rgb
from .geoart import AND, _out, _put
from .geoart68 import _page
from .geoart69 import _areas, _blur
from .overprint import SC, _clip, _to_path

TAU = math.tau
#        name, the sheets as they follow one another (dark, middle, light)
SILKS = [("Fire", [("#3A0400", "#D80A00", "#FF2A14"), ("#3A0800", "#E02400", "#FF4A1F"), ("#3A1C00", "#D86A00", "#FF9A1F"), ("#3A3400", "#C8B400", "#FFF01F"), ("#3A2E00", "#D0A800", "#FFE81F"), ("#3A1C00", "#D06000", "#FF8A14")]),
         ("Ultraviolet", [("#0A0430", "#3A1FD0", "#7A5AFF"), ("#1A0438", "#7A1FD0", "#B85AFF"), ("#300430", "#D01FA8", "#FF5AD0"), ("#04142E", "#0F6AD0", "#3AB8FF"), ("#042A30", "#0FA8C0", "#5AF0FF"), ("#0A0430", "#4A2AE0", "#8A7AFF")]),
         ("Tropical", [("#002A20", "#00A070", "#2AF0B0"), ("#00242E", "#0088A8", "#2AD8F0"), ("#30240A", "#E0901F", "#FFD05A"), ("#300A14", "#E03A5A", "#FF8A9A"), ("#30140A", "#F0602A", "#FFA070"), ("#0A2A10", "#3AA83A", "#A0F06A")]),
         ("Rose", [("#30040F", "#C01040", "#FF4A78"), ("#300A1C", "#E04A80", "#FF9AC0"), ("#2A1420", "#E8A0B8", "#FFE0EA"), ("#30040F", "#A00A30", "#F03A60"), ("#301008", "#F07A60", "#FFC0A8"), ("#300A1C", "#D03A70", "#FF80AC")]),
         ("Ocean", [("#02101E", "#0A3A7A", "#2A7AD0"), ("#021A22", "#0A6A8A", "#2AC0D8"), ("#02241E", "#0F9A8A", "#5AF0D8"), ("#141E2A", "#8AB8D8", "#F0FAFF"), ("#02101E", "#0F4AA0", "#3A9AF8"), ("#021A22", "#0A5A80", "#1FA8D0")]),
         ("Silver", [("#060608", "#4A4A54", "#A8A8B4"), ("#08080A", "#8A8A94", "#F0F0F6"), ("#060608", "#2A2A32", "#7A7A88"), ("#08080A", "#A8A8B0", "#FFFFFF"), ("#060608", "#5A5A66", "#C0C0CC"), ("#060608", "#34343E", "#90909C")]),
         ("Gold", [("#1A0E00", "#A86A0A", "#FFC83A"), ("#1A1000", "#D09A2A", "#FFF0A0"), ("#140800", "#7A3A08", "#D88A2A"), ("#1A1204", "#E8C880", "#FFFAE0"), ("#140A00", "#8A4A0A", "#F0A83A"), ("#1A0E00", "#C0801A", "#FFD860")])]


def _hex(c):
    return "#%02X%02X%02X" % tuple(int(round(min(255, max(0, z)))) for z in c)


def _tone(cols, f):
    C = [np.array(hex_to_rgb(c), float) for c in cols]
    f = min(1.0, max(0.0, f)) * (len(C) - 1)
    i = min(int(f), len(C) - 2)
    return C[i] + (C[i + 1] - C[i]) * (f - i)


def _flow(st, n, lo, hi):
    """Slow waves over the plane."""
    return [(st.uniform(lo, hi), st.uniform(0, TAU), st.uniform(0, TAU), 0.8 ** i, int(st.choice([-1, 1]))) for i in range(n)]


def _wave(K, x, y, z):
    return sum(k * np.sin(q * (x * math.cos(d) + y * math.sin(d)) + p + g * z) for q, d, p, k, g in K) / sum(k for *_a, k, _g in K)


def silk_rings(rng, W, H, pal=None):
    return silk(rng, W, H)


def silk(rng, W, H, love=None):
    """love: (colours, how far out the edge of a heart lies in direction a) - the sheets are hearts then."""
    ch, v = rng.choice, rng.uniform
    want = params.get().background
    pool = [q for q in SILKS if q[0] in ("Silver", "Rose", "Ocean")] if want in ("white", "light") else SILKS
    pool = love[0] if love else pool
    nm, C = ch(pool)
    m = min(W, H)
    still = anim.t() is None
    t = anim.t() or 0.0
    step = math.sqrt(W * H / 170000)
    rim = 3
    cols, rows = math.ceil(W / step) + 1 + 2 * rim, math.ceil(H / step) + 1 + 2 * rim
    cx, cy = W / 2 + v(-0.10, 0.10) * W * (1 if W > H else 0.4), H / 2 + v(-0.08, 0.08) * H
    X, Y = np.meshgrid(((np.arange(cols) - rim) * step - cx) / m, ((np.arange(rows) - rim) * step - cy) / m)
    o, u = -rim * step, step / m
    page = _page(W, H)
    area = lambda F, lv=0.0: _clip([r for r in _areas(F, lv, step, o, o) if len(r) > 3 and abs(pc.Area(r)) > 4], page, AND)
    far = max(math.hypot(a, b) for a in (cx / m, (W - cx) / m) for b in (cy / m, (H - cy) / m))
    r = np.hypot(X, Y)
    if love:
        r = r / love[1](np.arctan2(Y, X))
        far *= 1.10
    n = len(C)                                                                # so many sheets are born in one round of a video
    turns = max(1, round(anim.per_loop(13.0))) if not still else 1
    births = n * turns
    life = n * 1.28                                                           # how many births a sheet lives through
    now = (t * births + (v(0.15, 0.85) if still else 0.0))
    seeds = [rng.getrandbits(32) for _ in range(n)]
    turn = ch([-1, 1])
    lines = ch([22, 28, 34])
    sheets = []
    for k in range(math.floor(now), math.floor(now - life), -1):              # the youngest first
        age = (now - k) / life                                                # 0 .. 1
        if not 0 < age < 1:
            continue
        R = far * 1.55 * (0.10 * age + 0.90 * age ** 1.35) + 0.001
        sheets.append((k, age, R, np.random.default_rng(seeds[k % n])))
    sheets.reverse()                                                          # the oldest lie at the bottom
    made = []
    for k, age, R, st in sheets:
        a = turn * 0.55 * age                                                 # it turns a little as it grows
        size = R ** 0.72                                                      # folds grow with the sheet, but more slowly: there are more of them on a large one
        ca, sa = math.cos(a), math.sin(a)
        x, y = (X * ca + Y * sa) / size, (Y * ca - X * sa) / size
        z = 2.4 * age * math.pi
        A, B_, D, E = _flow(st, 4, 2.0, 5.0), _flow(st, 4, 2.0, 5.0), _flow(st, 5, 2.4, 6.0), _flow(st, 4, 5.0, 11.0)
        x2, y2 = x + 0.26 * _wave(A, x, y, z), y + 0.26 * _wave(B_, x, y, z + 1)
        x3, y3 = x2 + 0.16 * _wave(E, x2, y2, z), y2 + 0.16 * _wave(E[::-1], y2, x2, z + 2)
        # its edge: round, but where a fold runs over it, silk sticks out or is missing
        w = _wave(D, x3, y3, z)
        # what sticks out is read off along the edge and swept round a little, so that no scrap comes loose
        an = np.arctan2(Y, X) + 0.9 * turn * np.clip(r / R - 1, -0.5, 1.5)
        ex, ey = R * np.cos(an), R * np.sin(an)
        ex, ey = (ex * ca + ey * sa) / size, (ey * ca - ex * sa) / size
        ex, ey = ex + 0.26 * _wave(A, ex, ey, z), ey + 0.26 * _wave(B_, ex, ey, z + 1)
        we = _wave(D, ex, ey, z)
        worn = min(1.0, 1.5 * age + 0.30)                                     # the older, the more torn
        tip = (1 - np.abs(_wave(E, ex * 0.9, ey * 0.9, z + 0.7))) ** 3        # drawn out to points
        reach = np.clip(we + 0.30 * age - 0.26, 0, 1)
        edge = R * (1 + worn * reach * (0.10 + 1.05 * tip) - 0.55 * worn * np.clip(-we - 0.46, 0, 1) * (0.4 + tip))
        F = edge - r
        made.append([k, age, R, F, x3, y3, w, _wave(A, y3, x3, z * 0.7), _wave(B_, x3 * 1.3, y3 * 1.3, z)])
    bg = _hex(np.array(hex_to_rgb(C[0][0]), float) * 0.5)
    doc = Doc(W, H, bg)
    doc.layer("Silk")
    for i, (k, age, R, F, x3, y3, w, f1, f2) in enumerate(made):
        row = C[k % n]
        # folds: soft on one side, sharp on the other
        ph = 1.55 * f1 + 0.75 * f2
        saw = np.mod(ph + 0.13 * (k % n), 1.0)
        soft = np.where(saw < 0.90, saw / 0.90, (1 - saw) / 0.10)
        fine = np.mod(1.9 * f2 - 1.2 * f1 + 0.37 * (k % n), 1.0)                    # smaller folds between them
        fine = np.where(fine < 0.84, fine / 0.84, (1 - fine) / 0.16)
        L = 0.20 + 0.48 * soft ** 1.6 + 0.24 * fine ** 2 * (0.4 + 0.6 * soft) + 0.22 * w
        hole = np.clip((f2 - 0.16) / 0.12, 0, 1) * np.clip(1.5 - soft, 0, 1)  # thin places, nearly dark
        L = L * (1 - 0.80 * hole)
        L = L + 0.34 * np.exp(-np.clip(F, 0, 9) / (0.030 * R ** 0.6 + 0.004)) * (F > -0.02)      # a bright hem
        for q in made[i + 1:]:                                                # what lies on it throws a shadow
            L = L * (1 - 0.50 * np.exp(-np.clip(-q[3], 0, 9) / 0.030))
        L = np.clip(_blur(L, 2), 0, 1)
        top = np.maximum.reduce([q[3] for q in made[i + 1:]]) if made[i + 1:] else np.full(F.shape, -9.0)
        seen = np.minimum(F, 2.5 * u - top)                                   # only what shows
        body = area(seen)
        if not body:
            continue
        N = 40
        _put(doc, "Silk", body, _hex(_tone(row, 0.0)))
        lv = [(j / N) for j in range(1, N)]
        for f in lv:
            P = area(np.minimum((L - f) * 0.25, seen))
            if P:
                _put(doc, "Silk", P, _hex(_tone(row, f)))
        # fine lines that follow the round edge and are bent by the folds: where they come close they shimmer
        if R < far * 1.35:
            q = TAU * np.arange(560) / 560
            rho = love[1](q) if love else 1.0
            G = []
            bend = f1 * 0.6 + f2 * 0.4
            for j in range(lines):
                d = (j + 0.35) * 0.0078 * R ** 0.55
                if d > 0.30 * R:
                    break
                rr = (R - d) * rho
                much = 0.075 * R ** 0.7 * min(1.0, (j / lines) * 1.6)
                gx, gy = (rr * np.cos(q) * m + cx) / step + rim, (rr * np.sin(q) * m + cy) / step + rim
                ix, iy = np.clip(gx, 0, cols - 1.001), np.clip(gy, 0, rows - 1.001)
                a, b = ix.astype(int), iy.astype(int)
                fx, fy = ix - a, iy - b
                look = lambda M: (M[b, a] * (1 - fx) + M[b, a + 1] * fx) * (1 - fy) + (M[b + 1, a] * (1 - fx) + M[b + 1, a + 1] * fx) * fy
                rr = rr + (much * look(bend) * 1.0 - much * 0.3) * rho
                wd = 0.00062 * (1 - 0.55 * j / lines) * min(1.0, 3.0 * R + 0.2)
                fade = np.clip((0.26 - 0.5 * j / lines - look(w)) * 5, 0, 1)            # they thin out where the silk is bunched
                wd = wd * fade
                on = (look(top) < 0) & (look(F) > 0) & (fade > 0.06) & (gx > 0) & (gx < cols) & (gy > 0) & (gy < rows)
                P0 = np.stack([cx + (rr + wd) * np.cos(q) * m, cy + (rr + wd) * np.sin(q) * m], 1)
                P1 = np.stack([cx + (rr - wd) * np.cos(q) * m, cy + (rr - wd) * np.sin(q) * m], 1)
                ok = np.concatenate([on, on[:1]])
                at = 0
                while at < 560:                                               # the pieces of it that show
                    if not ok[at]:
                        at += 1
                        continue
                    e = at
                    while e < 560 and ok[e]:
                        e += 1
                    if e - at > 2:
                        ii = np.arange(at, e + (1 if e == 560 and ok[560] else 0)) % 560
                        G.append([(int(p[0] * SC), int(p[1] * SC)) for p in np.concatenate([P0[ii], P1[ii][::-1]])])
                    at = e
            if G:
                doc.add("Silk", Shape(_to_path(G), fill=_hex(_tone(row, 1.0) * 0.72 + np.array([255, 235, 190]) * 0.28)))
    if love:
        return doc, nm, C, bg
    title = f"Expanding Rings Of Flowing Silk, {nm} Colors, Abstract Smoke Flower With Fine Lines, Hypnotic Concentric Background, Modern Digital Art"
    inf = _out("silk_rings", f"{nm} Silk Rings", title, [f"{nm} Smoke Flower", "Concentric Flowing Fabric", "Abstract Silk Rings"], "Round sheets of silk open one inside another and drift outwards.",
               ["silk", "smoke", "rings", "concentric", "flow", "fabric", "petals", "flower", "hypnotic", "expanding", "circles", "waves", "liquid", "moire", nm.lower()], [C[0][1], C[2][1], C[3][2]], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"silk_rings": "Rings of flowing silk that open from the middle"}
GENERATORS = {"silk_rings": silk_rings}
