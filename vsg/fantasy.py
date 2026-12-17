"""Fantasy & treasure maps: procedural islands (smooth noise + coastline contours) with mountains, forests, rivers that
run downhill to the sea, castles and towns with invented names, a compass rose, title banner and border; and treasure
maps on torn parchment with a dashed trail to a red X. Every map is different."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, star, smooth_closed, smooth_open, shade, mix
from .brand import Pen, _ribbon, _cols_txt

LOOKS = {
    "sepia_teal": {"paper": "#E8DCC2", "sea": "#A9C4BC", "land": "#EADFC4", "ink": "#3A3326", "forest": "#4D6B4F",
                   "mount": "#5A4A3A", "river": "#4E8B8A", "accent": "#9B3D2C", "wave": "#86A9A0"},
    "pastel": {"paper": "#FBF4E8", "sea": "#BFD8E8", "land": "#E9EDCF", "ink": "#4A4A5E", "forest": "#8DB596",
               "mount": "#9C8AA5", "river": "#7FA7C9", "accent": "#D9798B", "wave": "#A5C4DA"},
    "ice": {"paper": "#EAF1F5", "sea": "#BCD3E0", "land": "#F7FAFC", "ink": "#2E4057", "forest": "#4F6D7A",
            "mount": "#2E4057", "river": "#5E8CA8", "accent": "#7A4B8C", "wave": "#9DB9CB"},
    "ink_blue": {"paper": "#F2EEE3", "sea": "#F2EEE3", "land": "#F7F3E9", "ink": "#1F3B63", "forest": "#1F3B63",
                 "mount": "#1F3B63", "river": "#1F3B63", "accent": "#A33B2B", "wave": "#7E93B0"},
    "parchment": {"paper": "#EAD9B0", "sea": "#E3CFA0", "land": "#F1E3BD", "ink": "#4A3420", "forest": "#4A3420",
                  "mount": "#4A3420", "river": "#4A3420", "accent": "#8C2F1B", "wave": "#B89B6A"},
    "aged": {"paper": "#DCC59A", "sea": "#D2B987", "land": "#E8D3A6", "ink": "#3B2A1A", "forest": "#3B2A1A",
             "mount": "#3B2A1A", "river": "#3B2A1A", "accent": "#7A2614", "wave": "#A88A5A"},
    "color": {"paper": "#F3E9CF", "sea": "#9CC6D6", "land": "#CFD9A4", "ink": "#33402E", "forest": "#4F7A3A",
              "mount": "#6B5444", "river": "#4C8DB0", "accent": "#B23A2A", "wave": "#7FAFC2"},
    "night": {"paper": "#1C2433", "sea": "#22304A", "land": "#3A4A5E", "ink": "#E8D9B0", "forest": "#9DB58A",
              "mount": "#E8D9B0", "river": "#8EC3E0", "accent": "#E0B84F", "wave": "#3E5578"},
}
SYL = ["el", "dor", "ma", "rin", "thal", "gar", "ven", "mor", "sil", "ka", "bran", "ys", "wyn", "ost", "lor", "an", "ia", "eth",
       "val", "cor", "dun", "fen", "har", "is", "nor", "ra", "tor", "ul", "vel", "zar", "mir", "ald", "bel", "dra"]


# names from well-known books, films and games are never used
TAKEN = {"MORDOR", "GONDOR", "ROHAN", "NARNIA", "ERIADOR", "WESTEROS", "ESSOS", "TAMRIEL", "SKYRIM", "HYRULE", "AZEROTH",
         "MORIA", "ISENGARD", "ARDA", "DORAN", "VALYRIA", "BRAAVOS", "THEDAS", "FAERUN", "EBERRON", "KRYNN", "ORTHANC",
         "RIVENDELL", "LOTHLORIEN", "DORNE", "WINTERFELL", "ANDOR", "ARNOR", "NUMENOR", "MORDORAN", "KALIMDOR", "MIRKWOOD"}


def _name(rng, k=None):
    for _ in range(50):
        kk = k or rng.choice([2, 2, 3])
        s = "".join(rng.choice(SYL) for _ in range(kk)).upper()[:10]
        if s not in TAKEN and not any(t in s for t in ("MORDOR", "GONDOR", "NARNIA", "HYRULE", "SKYRIM", "ROHAN")):
            return s
    return "ELDARIN"


class Noise:
    """Smooth value noise with octaves."""

    def __init__(self, rng, size=64):
        self.size = size
        self.v = [[rng.random() for _ in range(size)] for _ in range(size)]

    def at(self, x, y):
        n = self.size
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        v = self.v
        a = v[y0 % n][x0 % n] * (1 - sx) + v[y0 % n][(x0 + 1) % n] * sx
        b = v[(y0 + 1) % n][x0 % n] * (1 - sx) + v[(y0 + 1) % n][(x0 + 1) % n] * sx
        return a * (1 - sy) + b * sy

    def fbm(self, x, y, oct=5):
        t, amp, f, norm = 0.0, 1.0, 1.0, 0.0
        for _ in range(oct):
            t += self.at(x * f, y * f) * amp
            norm += amp
            amp *= 0.5
            f *= 2.03
        return t / norm


def _contours(g, level):
    """Closed loops (grid coordinates) where the field crosses level. The field must be below level on its border."""
    ny, nx = len(g) - 1, len(g[0]) - 1
    adj = {}
    for j in range(ny):
        for i in range(nx):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            ins = [g[y][x] > level for x, y in c]
            edges = [tuple(sorted((c[k], c[(k + 1) % 4]))) for k in range(4) if ins[k] != ins[(k + 1) % 4]]
            if len(edges) == 2:
                pairs = [(0, 1)]
            elif len(edges) == 4:
                mid = sum(g[y][x] for x, y in c) / 4 > level
                pairs = [(0, 1), (2, 3)] if mid == ins[0] else [(0, 3), (1, 2)]
            else:
                pairs = []
            for a, b in pairs:
                adj.setdefault(edges[a], []).append(edges[b])
                adj.setdefault(edges[b], []).append(edges[a])

    def pt(e):
        (x0, y0), (x1, y1) = e
        a, b = g[y0][x0], g[y1][x1]
        t = (level - a) / ((b - a) or 1e-12)
        return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
    left, loops = set(adj), []
    while left:
        start = left.pop()
        line, cur = [start], start
        while True:
            nxt = [n for n in adj[cur] if n in left]
            if not nxt:
                break
            cur = nxt[0]
            left.discard(cur)
            line.append(cur)
        if len(line) >= 6:
            loops.append([pt(e) for e in line])
    return loops


def _area(pts):
    return 0.5 * sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))


def _inside_is_land(g, loop):
    """Is the ground just inside this contour above sea level? (Lakes are loops with water inside.)"""
    xs, ys = [p[0] for p in loop], [p[1] for p in loop]
    poly = loop[::2] if len(loop) > 40 else loop
    tot, n = 0.0, 0
    for j in range(int(min(ys)) + 1, int(max(ys)) + 1):
        for i in range(int(min(xs)) + 1, int(max(xs)) + 1):
            inside = False
            for k in range(len(poly)):
                x0, y0 = poly[k - 1]
                x1, y1 = poly[k]
                if (y0 > j) != (y1 > j) and i < x0 + (j - y0) * (x1 - x0) / (y1 - y0):
                    inside = not inside
            if inside:
                tot += g[j][i]
                n += 1
                if n > 60:
                    return tot > 0
    return tot > 0 if n else True


def _terrain(rng, nx, ny, kind):
    """Height field in [-1, 1]-ish; sea below 0. kind: island, archipelago or continent."""
    nz = Noise(rng)
    ox, oy = rng.uniform(0, 50), rng.uniform(0, 50)
    sc = rng.uniform(5.0, 7.0) / nx
    blobs = []
    if kind == "island":
        blobs = [(0.5 + rng.uniform(-0.05, 0.05), 0.52 + rng.uniform(-0.04, 0.04), rng.uniform(0.24, 0.3), 1.0)]
        blobs += [(rng.uniform(0.3, 0.7), rng.uniform(0.35, 0.7), rng.uniform(0.12, 0.18), 0.6) for _ in range(2)]
    elif kind == "archipelago":
        blobs = []
        while len(blobs) < rng.randint(4, 6):
            b = (rng.uniform(0.18, 0.82), rng.uniform(0.25, 0.8), rng.uniform(0.07, 0.13), 1.0)
            if all(math.hypot(b[0] - c[0], b[1] - c[1]) > 0.24 for c in blobs):
                blobs.append(b)
    else:
        blobs = [(rng.uniform(0.35, 0.65), rng.uniform(0.4, 0.6), rng.uniform(0.32, 0.38), 1.0),
                 (rng.uniform(0.25, 0.75), rng.uniform(0.3, 0.75), rng.uniform(0.16, 0.24), 0.8)]
    asp = nx / ny
    g = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            base = max(a * math.exp(-(((u - bx) * asp) ** 2 + (v - by) ** 2) / (2 * (r * asp * 0.75) ** 2)) for bx, by, r, a in blobs)
            n = nz.fbm(i * sc + ox, j * sc + oy)
            h = base * 1.15 + (n - 0.5) * 1.7 - 0.55
            edge = min(i, j, nx - i, ny - j) / (min(nx, ny) * 0.16)
            if edge < 1:
                h = h - (1 - edge) ** 2 * 1.4
            row.append(h)
        g.append(row)
    return g


def _mountain(pen, x, y, s, look, rng):
    h = s * rng.uniform(0.9, 1.25)
    w = s * rng.uniform(0.75, 1.0)
    pk = x + rng.uniform(-0.1, 0.1) * w
    pen(polygon([(x - w, y), (pk, y - h), (x + w, y)]), fill=look["land"])
    pen(polygon([(pk, y - h), (x + w, y), (pk + w * 0.15, y)]), fill=mix(look["mount"], look["land"], 0.65))
    pen(Path().M(x - w, y).L(pk, y - h).L(x + w, y), stroke=look["mount"], width=s * 0.12)
    for k in range(2):
        yy = y - h * (0.25 + 0.2 * k)
        pen(Path().M(pk + w * (0.25 + 0.15 * k), yy).L(pk + w * (0.45 + 0.15 * k), yy + h * 0.12), stroke=look["mount"], width=s * 0.07)


def _tree(pen, x, y, s, look, pine):
    if pine:
        pen(polygon([(x, y - s * 1.3), (x + s * 0.55, y), (x - s * 0.55, y)]), fill=look["forest"])
        pen(Path().M(x, y).L(x, y + s * 0.3), stroke=look["forest"], width=s * 0.15)
    else:
        pen(Path().M(x, y - s * 0.2).L(x, y + s * 0.35), stroke=look["forest"], width=s * 0.15)
        pen(circle(x, y - s * 0.55, s * 0.5), fill=look["forest"])
        pen(circle(x - s * 0.15, y - s * 0.7, s * 0.16), fill=mix(look["forest"], "#FFFFFF", 0.25))


def _castle(pen, x, y, s, look):
    ink, acc = look["ink"], look["accent"]
    pen(rect(x - s * 0.7, y - s * 0.8, s * 1.4, s * 0.8), fill=look["land"])
    pen(rect(x - s * 0.7, y - s * 0.8, s * 1.4, s * 0.8), stroke=ink, width=s * 0.1)
    for dx in (-0.7, 0.7):
        pen(rect(x + dx * s - s * 0.22, y - s * 1.25, s * 0.44, s * 1.25), fill=look["land"])
        pen(rect(x + dx * s - s * 0.22, y - s * 1.25, s * 0.44, s * 1.25), stroke=ink, width=s * 0.1)
        pen(polygon([(x + dx * s - s * 0.3, y - s * 1.25), (x + dx * s, y - s * 1.75), (x + dx * s + s * 0.3, y - s * 1.25)]), fill=acc)
    pen(Path().M(x - s * 0.18, y).L(x - s * 0.18, y - s * 0.35).C(x - s * 0.18, y - s * 0.55, x + s * 0.18, y - s * 0.55, x + s * 0.18, y - s * 0.35).L(x + s * 0.18, y),
        fill=ink)


def _compass(pen, cx, cy, r, look, fancy=True):
    ink, acc = look["ink"], look["accent"]
    pen(circle(cx, cy, r * 0.82), stroke=ink, width=r * 0.03)
    pen(circle(cx, cy, r * 0.74), stroke=ink, width=r * 0.015)
    if fancy:
        for k in range(32):
            a = k * math.pi / 16
            r0 = r * (0.74 if k % 4 else 0.68)
            pen(Path().M(cx + r0 * math.cos(a), cy + r0 * math.sin(a)).L(cx + r * 0.82 * math.cos(a), cy + r * 0.82 * math.sin(a)),
                stroke=ink, width=r * 0.012)
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4
        L = r * (1.0 if k % 2 == 0 else 0.55)
        w = r * (0.14 if k % 2 == 0 else 0.1)
        tip = (cx + L * math.cos(a), cy + L * math.sin(a))
        l = (cx + w * math.cos(a - math.pi / 2), cy + w * math.sin(a - math.pi / 2))
        rr = (cx + w * math.cos(a + math.pi / 2), cy + w * math.sin(a + math.pi / 2))
        pen(polygon([(cx, cy), l, tip]), fill=acc if k == 0 else ink)
        pen(polygon([(cx, cy), tip, rr]), fill=look["paper"])
        pen(polygon([(cx, cy), l, tip, rr]), stroke=ink, width=r * 0.02)
    pen(circle(cx, cy, r * 0.06), fill=ink)
    pen.text("N", cx, cy - r * 1.18, r * 0.24, ink, None, 2.0)


def _dashes(pen, pts, col, w, dash, gap):
    seg, d, on = [], 0.0, True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        t = 0.0
        while t < L:
            step = min((dash if on else gap) - d, L - t)
            if on:
                a = (x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L)
                b = (x0 + (x1 - x0) * (t + step) / L, y0 + (y1 - y0) * (t + step) / L)
                pen(Path().M(*a).L(*b), stroke=col, width=w)
            t += step
            d += step
            if d >= (dash if on else gap) - 1e-9:
                d, on = 0.0, not on


def _poisson(rng, cands, mind, cap):
    out = []
    rng.shuffle(cands)
    for p in cands:
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= mind * mind for q in out):
            out.append(p)
            if len(out) >= cap:
                break
    return out


def _sample(curve, n=600):
    pts = []
    for c in curve.cmds:
        pts += [(c[i], c[i + 1]) for i in range(1, len(c) - 1, 2)]
    return pts


def _draw_map(pen, rng, X, Y, Wm, Hm, look, kind, detail=1.0, labels=True):
    """Terrain inside the box (X, Y, Wm, Hm). Returns (towns, land test function, coast loops)."""
    nx = 150
    ny = max(40, int(nx * Hm / Wm))
    g = _terrain(rng, nx, ny, kind)
    sx, sy = Wm / nx, Hm / ny
    to = lambda p: (X + p[0] * sx, Y + p[1] * sy)
    s = min(Wm, Hm)
    pen(rect(X, Y, Wm, Hm), fill=look["sea"])
    # sea ripples: coast offsets at lower levels
    loops0 = [l for l in _contours(g, 0.0) if abs(_area(l)) > 6]
    for lvl, a in ((-0.06, 0.55), (-0.13, 0.75)):
        for l in _contours(g, lvl):
            if abs(_area(l)) > 6:
                pen(smooth_closed([to(p) for p in l[::2]]), stroke=mix(look["wave"], look["sea"], a - 0.3), width=s * 0.0018)
    for l in sorted(loops0, key=lambda l: -abs(_area(l))):
        pts = [to(p) for p in l[::2]]
        if len(pts) < 4:
            continue
        pen(smooth_closed(pts), fill=look["land"] if _inside_is_land(g, l) else look["sea"])
    # coastlines (and lake shores)
    for l in loops0:
        pts = [to(p) for p in l[::2]]
        if len(pts) >= 4:
            pen(smooth_closed(pts), stroke=look["ink"], width=s * 0.0035)

    def h_at(x, y):
        i = min(nx, max(0, int(round((x - X) / sx))))
        j = min(ny, max(0, int(round((y - Y) / sy))))
        return g[j][i]
    # little waves in open sea
    for _ in range(int(40 * detail)):
        x, y = rng.uniform(X + s * 0.05, X + Wm - s * 0.05), rng.uniform(Y + s * 0.05, Y + Hm - s * 0.05)
        if h_at(x, y) < -0.25:
            w = s * 0.012
            pen(smooth_open([(x - w, y), (x - w / 2, y - w * 0.4), (x, y), (x + w / 2, y - w * 0.4), (x + w, y)]),
                stroke=look["wave"], width=s * 0.0018)
    # rivers from high ground downhill
    nzf = Noise(rng)
    highs = [(i, j) for j in range(2, ny - 2, 3) for i in range(2, nx - 2, 3) if g[j][i] > 0.35]
    rivers = 0
    for (i, j) in _poisson(rng, highs[:], 18, rng.randint(2, 4)):
        path = [(i, j)]
        seen = {(i, j)}
        for _ in range(400):
            ci, cj = path[-1]
            if g[cj][ci] < 0:
                break
            nb = [(ci + di, cj + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
                  if 0 <= ci + di <= nx and 0 <= cj + dj <= ny and (ci + di, cj + dj) not in seen]
            if not nb:
                break
            n2 = min(nb, key=lambda q: g[q[1]][q[0]] + 0.002 * rng.random())
            if g[n2[1]][n2[0]] > g[cj][ci] + 0.02 and len(path) > 3:
                break
            path.append(n2)
            seen.add(n2)
        if len(path) > 8 and g[path[-1][1]][path[-1][0]] < 0.02:
            raw = path[::3] + [path[-1]]
            pts = []
            for k, (pi, pj) in enumerate(raw):                # wiggle sideways so rivers meander
                wig = 0 if k in (0, len(raw) - 1) else (nzf.at(pi * 0.4, pj * 0.4) - 0.5) * 3.0
                pts.append(to((pi + wig, pj - wig * 0.6)))
            rc = mix(look["river"], look["land"], 0.15) if look["river"] != look["ink"] else look["ink"]
            n_ = len(pts)
            for k in range(1, n_):                          # thin at the source, wider at the mouth
                seg = pts[max(0, k - 2):k + 1]
                pen(smooth_open(seg) if len(seg) > 2 else Path().M(*seg[0]).L(*seg[-1]), stroke=rc,
                    width=s * (0.0018 + 0.0034 * k / n_))
            rivers += 1
    # mountains and forests
    mcands = [(X + (i + rng.uniform(-0.4, 0.4)) * sx, Y + (j + rng.uniform(-0.4, 0.4)) * sy)
              for j in range(2, ny - 1) for i in range(2, nx - 1) if g[j][i] > 0.32]
    mts = _poisson(rng, mcands, s * 0.036, int(45 * detail))
    fcands = [(X + (i + rng.uniform(-0.4, 0.4)) * sx, Y + (j + rng.uniform(-0.4, 0.4)) * sy)
              for j in range(2, ny - 1) for i in range(2, nx - 1)
              if 0.06 < g[j][i] < 0.3 and nzf.fbm(i * 0.06, j * 0.06, 3) > 0.52]
    trees = _poisson(rng, fcands, s * 0.017, int(170 * detail))
    pine = rng.random() < 0.5
    items = [(y, "m", x) for x, y in mts] + [(y, "t", x) for x, y in trees]
    items.sort()
    for y, k, x in items:
        if k == "m":
            _mountain(pen, x, y, s * 0.03, look, rng)
        else:
            _tree(pen, x, y, s * 0.012, look, pine or rng.random() < 0.3)
    # towns
    tc = [(X + i * sx, Y + j * sy) for j in range(4, ny - 4, 2) for i in range(4, nx - 4, 2) if 0.03 < g[j][i] < 0.25]
    towns = _poisson(rng, tc, s * 0.14, rng.randint(4, 7))
    names = []
    for k, (x, y) in enumerate(towns):
        if any(abs(x - mx) < s * 0.03 and abs(y - my) < s * 0.03 for mx, my in mts):
            continue
        if k == 0:
            _castle(pen, x, y, s * 0.018, look)
        else:
            pen(circle(x, y, s * 0.007), fill=look["land"])
            pen(circle(x, y, s * 0.007), stroke=look["ink"], width=s * 0.0025)
            pen(circle(x, y, s * 0.003), fill=look["accent"])
        if labels:
            nm = _name(rng)
            names.append(nm)
            ty = y + s * (0.034 if k == 0 else 0.024)
            tw = len(nm) * s * 0.0135 + s * 0.02            # a small label plate so names stay readable over the terrain
            pen(rounded_rect(x - tw / 2, ty - s * 0.014, tw, s * 0.028, s * 0.006), fill=look["land"])
            pen(rounded_rect(x - tw / 2, ty - s * 0.014, tw, s * 0.028, s * 0.006), stroke=mix(look["ink"], look["land"], 0.5), width=s * 0.0015)
            pen.text(nm, x, ty, s * 0.016, look["ink"], tw - s * 0.016, 1.6)
    return towns, h_at, names, rivers, len(mts)


def fantasy_map(rng, W, H, pal):
    look_n = rng.choice(list(LOOKS))
    look = LOOKS[look_n]
    doc = Doc(W, H, look["paper"])
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.045
    kind = rng.choice(["island", "archipelago", "continent"])
    pen(rect(m * 0.5, m * 0.5, W - m, H - m), stroke=look["ink"], width=s * 0.006)
    towns, h_at, names, rivers, nm = _draw_map(pen, rng, m, m, W - 2 * m, H - 2 * m, look, kind)
    grid = rng.choices(["none", "square", "hex"], [55, 20, 25])[0]
    if grid != "none":                                   # tabletop grid over the whole map
        gc = mix(look["ink"], look["sea"], 0.55)
        gw_ = s * 0.0014
        if grid == "square":
            cell = s * rng.choice([0.035, 0.045])
            x = m
            while x <= W - m:
                pen(Path().M(x, m).L(x, H - m), stroke=gc, width=gw_)
                x += cell
            y = m
            while y <= H - m:
                pen(Path().M(m, y).L(W - m, y), stroke=gc, width=gw_)
                y += cell
        else:
            r = s * rng.choice([0.02, 0.026])
            dx, dy = 1.5 * r, math.sqrt(3) * r
            col = 0
            x = m
            while x < W - m + r:
                y = m + (dy / 2 if col % 2 else 0)
                while y < H - m + dy:
                    pen(polygon([(x + r * math.cos(k * math.pi / 3), y + r * math.sin(k * math.pi / 3)) for k in range(6)]),
                        stroke=gc, width=gw_)
                    y += dy
                x += dx
                col += 1
            for rx, ry, rw, rh in ((0, 0, W, m), (0, H - m, W, m), (0, 0, m, H), (W - m, 0, m, H)):   # trim to the frame
                pen(rect(rx, ry, rw, rh), fill=look["paper"])
            pen(rect(m * 0.5, m * 0.5, W - m, H - m), stroke=look["ink"], width=s * 0.006)
    # frame with ticks
    pen(rect(m, m, W - 2 * m, H - 2 * m), stroke=look["ink"], width=s * 0.004)
    tk = s * 0.012
    n = 24
    for i in range(n + 1):
        for (x0, y0, x1, y1) in ((m + (W - 2 * m) * i / n, m, None, None),):
            pass
    for i in range(n):
        if i % 2 == 0:
            x = m + (W - 2 * m) * i / n
            pen(rect(x, m - tk * 0.9, (W - 2 * m) / n, tk * 0.5), fill=look["ink"])
            pen(rect(x, H - m + tk * 0.4, (W - 2 * m) / n, tk * 0.5), fill=look["ink"])
    nv = max(6, int(n * (H - 2 * m) / (W - 2 * m)))
    for i in range(nv):
        if i % 2 == 0:
            y = m + (H - 2 * m) * i / nv
            pen(rect(m - tk * 0.9, y, tk * 0.5, (H - 2 * m) / nv), fill=look["ink"])
            pen(rect(W - m + tk * 0.4, y, tk * 0.5, (H - 2 * m) / nv), fill=look["ink"])
    # compass in the emptiest corner
    corners = [(m + s * 0.13, m + s * 0.16), (W - m - s * 0.13, m + s * 0.16), (m + s * 0.13, H - m - s * 0.13), (W - m - s * 0.13, H - m - s * 0.13)]
    sea_score = lambda c: sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if h_at(c[0] + dx * s * 0.07, c[1] + dy * s * 0.07) < 0)
    best = max(corners, key=sea_score)
    _compass(pen, best[0], best[1], s * 0.085, look)
    # title banner at the top centre (or the other top corner)
    title = rng.choice(["THE KINGDOM OF ", "ISLES OF ", "LAND OF ", "REALM OF ", "THE ", ""]) + _name(rng, 2)
    if not title.startswith(("THE KINGDOM", "ISLES", "LAND", "REALM")) and not title.startswith("THE "):
        title = title + " ISLAND" if kind == "island" else title
    rib = look["accent"] if look_n != "night" else "#8C2F1B"
    _ribbon(pen, W / 2, m + s * 0.065, min(W * 0.5, s * 0.75), s * 0.06, rib, shade(rib, -0.3), title, "#FFF6E0", curve=s * 0.012, stroke=1.6)
    # a sea name and a ship
    for _ in range(30):
        x, y = rng.uniform(W * 0.2, W * 0.8), rng.uniform(H * 0.25, H * 0.85)
        if all(h_at(x + dx * s * 0.06, y + dy * s * 0.02) < -0.1 for dx in (-2, -1, 0, 1, 2) for dy in (-1, 0, 1)):
            pen.text(rng.choice(["SEA OF ", "THE ", "GULF OF "]) + _name(rng, 2), x, y, s * 0.02, mix(look["ink"], look["sea"], 0.25), s * 0.3, 1.4)
            break
    for _ in range(30):
        x, y = rng.uniform(W * 0.15, W * 0.85), rng.uniform(H * 0.2, H * 0.85)
        if all(h_at(x + dx * s * 0.03, y + dy * s * 0.03) < -0.15 for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            k = s * 0.02
            pen(Path().M(x - k * 1.2, y).L(x + k * 1.2, y).L(x + k * 0.8, y + k * 0.5).L(x - k * 0.8, y + k * 0.5).Z(), fill=look["ink"])
            pen(polygon([(x, y - k * 1.6), (x + k * 0.9, y - k * 0.2), (x, y - k * 0.2)]), fill=look["land"])
            pen(polygon([(x, y - k * 1.6), (x + k * 0.9, y - k * 0.2), (x, y - k * 0.2)]), stroke=look["ink"], width=k * 0.1)
            pen(Path().M(x, y - k * 1.8).L(x, y), stroke=look["ink"], width=k * 0.12)
            break
    kw = {"island": "Island", "archipelago": "Archipelago", "continent": "Continent"}[kind]
    lw_ = {"parchment": "Parchment", "aged": "Old Parchment", "color": "Colorful", "night": "Dark", "sepia_teal": "Sepia and Teal",
           "pastel": "Pastel", "ice": "Icy Blue", "ink_blue": "Blue Ink"}[look_n]
    feats = ["Mountains", "Forests", "Rivers" if rivers else "Coastline", "Castle", "Compass Rose", "Sailing Ship", "Title Banner"]
    rng.shuffle(feats)
    gtxt = {"none": "", "square": " with Square Grid", "hex": " with Hex Grid"}[grid]
    full = (f"Fantasy {kw} Map{gtxt}, {lw_} Hand Drawn Style with {', '.join(feats[:3])} and {feats[3]}, "
            + rng.choice(["Vector Adventure Map for RPG Games, Books and Posters", "Vector Illustration for Tabletop Games and Book Covers",
                          "Medieval Vector Map for Game Design, Kids Rooms and Prints"]))
    shorts = [f"Fantasy {kw} Map{gtxt or ' with Mountains and Compass'}", f"Fantasy {kw} Map", "Fantasy Map"]
    desc = (f"{lw_.lower()} fantasy {kw.lower()} map with {nm} mountains, forests, {rivers} rivers, towns with invented names, "
            f"a castle, compass rose and title banner.").capitalize()
    return doc, {"kind": "ornament", "style": "fantasy_map", "subject": f"Fantasy {kw} Map",
                 "motifs": ["fantasy map", "mountains", "forest", "river", "castle", "compass rose"],
                 "tags": ["fantasy map", "map", "island", "kingdom", "rpg", "dnd", "tabletop", "game map", "adventure", "medieval",
                          "mountains", "forest", "river", "castle", "compass rose", "cartography", kw.lower()]
                 + (["hex grid", "battle map", "tabletop grid", "hex map"] if grid == "hex" else ["square grid", "battle map", "grid map"] if grid == "square" else []),
                 "colors": [look["paper"], look["sea"], look["land"], look["ink"]], "bg": look["paper"], "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": ["fantasy map", "map", "adventure"], "generic_key": "map"}


def _torn_edge(rng, W, H, inset, jag):
    pts = []
    n = 60
    for side in range(4):
        for i in range(n):
            t = i / n
            if side == 0:
                x, y = inset + (W - 2 * inset) * t, inset
            elif side == 1:
                x, y = W - inset, inset + (H - 2 * inset) * t
            elif side == 2:
                x, y = W - inset - (W - 2 * inset) * t, H - inset
            else:
                x, y = inset, H - inset - (H - 2 * inset) * t
            d = rng.uniform(-jag, jag)
            nx_, ny_ = ((0, 1), (-1, 0), (0, -1), (1, 0))[side]
            pts.append((x + nx_ * d, y + ny_ * d))
    return polygon(pts)


def treasure_map(rng, W, H, pal):
    look = dict(LOOKS[rng.choice(["parchment", "aged", "color", "sepia_teal", "pastel"])])
    table = rng.choice(["#3B2A1A", "#2B1D12", "#5A3E2B", "#1F2A36"])
    doc = Doc(W, H, table)
    pen = Pen(doc)
    s = min(W, H)
    inset = s * 0.05
    edge = _torn_edge(rng, W, H, inset, s * 0.012)
    pen(edge.translate(s * 0.008, s * 0.012), fill=shade(table, -0.35))
    pen(edge, fill=look["paper"])
    X, Y, Wm, Hm = inset + s * 0.06, inset + s * 0.06, W - 2 * inset - s * 0.12, H - 2 * inset - s * 0.12
    towns, h_at, names, rivers, nm = _draw_map(pen, rng, X, Y, Wm, Hm, look, "island", detail=0.55, labels=False)
    pen(rect(X, Y, Wm, Hm), stroke=look["ink"], width=s * 0.004)
    # palms on the shore
    land = [(rng.uniform(X, X + Wm), rng.uniform(Y, Y + Hm)) for _ in range(900)]
    shore = [p for p in land if 0.0 < h_at(*p) < 0.07]
    for x, y in _poisson(rng, shore, s * 0.05, 9):
        k = s * 0.018
        pen(smooth_open([(x, y), (x + k * 0.15, y - k * 0.6), (x + k * 0.05, y - k * 1.3)]), stroke=look["mount"], width=k * 0.16)
        for a in (-2.6, -2.0, -1.2, -0.6, 0.0):
            tx, ty = x + k * 0.05, y - k * 1.3
            pen(smooth_open([(tx, ty), (tx + k * 0.5 * math.cos(a), ty + k * 0.5 * math.sin(a) - k * 0.15),
                             (tx + k * 0.85 * math.cos(a), ty + k * 0.85 * math.sin(a) + k * 0.15)]), stroke=look["forest"], width=k * 0.14)
    # trail from a landing point to the X
    inland = [p for p in land if 0.12 < h_at(*p) < 0.3]
    beach = [p for p in land if 0.0 < h_at(*p) < 0.04]
    if inland and beach:
        xm = rng.choice(inland)
        b = max(beach, key=lambda p: (p[0] - xm[0]) ** 2 + (p[1] - xm[1]) ** 2)
        pts = [b]
        for k in range(1, 6):
            t = k / 6
            pts.append((b[0] + (xm[0] - b[0]) * t + rng.uniform(-1, 1) * s * 0.06, b[1] + (xm[1] - b[1]) * t + rng.uniform(-1, 1) * s * 0.06))
        pts.append(xm)
        curve = smooth_open(pts)
        _dashes(pen, _sample(curve), look["accent"], s * 0.005, s * 0.018, s * 0.012)
        k = s * 0.03
        for a in (1, -1):
            pen(Path().M(xm[0] - k, xm[1] - a * k).L(xm[0] + k, xm[1] + a * k), stroke=look["accent"], width=s * 0.009)
        # skull near the start
        bx, by = b
        sk = s * 0.018
        pen(circle(bx, by - sk * 1.6, sk), fill=look["paper"])
        pen(circle(bx, by - sk * 1.6, sk), stroke=look["ink"], width=sk * 0.12)
        for dx in (-0.4, 0.4):
            pen(circle(bx + dx * sk, by - sk * 1.7, sk * 0.25), fill=look["ink"])
        pen(rect(bx - sk * 0.45, by - sk * 0.9, sk * 0.9, sk * 0.35), stroke=look["ink"], width=sk * 0.12)
    corners = [(X + s * 0.12, Y + s * 0.12), (X + Wm - s * 0.12, Y + s * 0.12), (X + s * 0.12, Y + Hm - s * 0.12), (X + Wm - s * 0.12, Y + Hm - s * 0.12)]
    best = max(corners, key=lambda c: sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if h_at(c[0] + dx * s * 0.06, c[1] + dy * s * 0.06) < 0))
    _compass(pen, best[0], best[1], s * 0.075, look, fancy=False)
    def sea(c):                                                # share of open sea under the whole title block
        pts = [(c[0] + dx * s * 0.13, c[1] + dy * s * 0.05) for dx in (-1, -0.5, 0, 0.5, 1) for dy in (-1, -0.3, 0.4, 1)]
        return sum(1 for p in pts if h_at(*p) < -0.02) / len(pts)
    spots = sorted([c for c in corners if c != best], key=sea, reverse=True)
    if rng.random() < 0.7 and spots and sea(spots[0]) > 0.95:
        c = spots[0]
        pen.text("TREASURE", c[0], c[1] - s * 0.024, s * 0.03, look["ink"], s * 0.22, 1.8)
        pen.text("ISLAND", c[0], c[1] + s * 0.036, s * 0.022, look["ink"], s * 0.2, 1.6)
    paper_w = {"#EAD9B0": "Torn Parchment", "#DCC59A": "Aged Torn Paper", "#F3E9CF": "Colorful Torn Paper"}.get(look["paper"], "Torn Parchment")
    bits = ["Red X", "Palm Trees", "Skull", "Compass Rose", "Mountains", "Hidden Trail"]
    rng.shuffle(bits)
    full = (f"Pirate Treasure Map on {paper_w}, Old Island Map with Dashed Trail, {', '.join(bits[:3])} and {bits[3]}, "
            + rng.choice(["Vector Adventure Illustration for Kids Party, Games and Posters", "Vector Treasure Hunt Design for Birthday Invitations",
                          "Vector Pirate Adventure Background for Games and Kids Rooms"]))
    shorts = ["Pirate Treasure Map with Dashed Trail and Red X", "Pirate Treasure Map", "Treasure Map"]
    desc = "Old pirate treasure map on torn parchment: an island with palm trees, a dashed trail from a skull to a red X, and a compass rose."
    return doc, {"kind": "ornament", "style": "treasure_map", "subject": "Treasure Map",
                 "motifs": ["treasure map", "red x", "dashed trail", "palm trees", "skull", "compass rose"],
                 "tags": ["treasure map", "pirate", "treasure", "map", "island", "x marks the spot", "adventure", "parchment", "old map",
                          "kids party", "treasure hunt", "palm tree", "skull", "compass", "vintage"],
                 "colors": [table, look["paper"], look["sea"], look["accent"]], "bg": table, "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": ["treasure map", "pirate", "map"], "generic_key": "map"}


STYLES = {"fantasy_map": "Fantasy map (island, archipelago, continent)", "treasure_map": "Pirate treasure map"}
GENERATORS = {"fantasy_map": fantasy_map, "treasure_map": treasure_map}
