"""Toy bricks: pictures built from plastic building bricks with round studs (general shapes: the studs are blank, and there are no figures, brands or known sets).
  brick_models  - one thing built brick by brick on a baseplate: heart, rocket, duck, robot, castle ...
  brick_town    - a little town of bricks: houses, towers, trees and cars between the roads
  brick_land    - an island of flat plates: sea, beach, meadow, rock and snow
  brick_waves   - a whole page of studded columns that stand in waves, ripples or steps
  brick_mosaic  - a picture laid from studs, seen from above
  brick_letters - a word built from bricks (type a word)
  brick_rain    - loose bricks of all sizes, falling
What can be chosen on the Create page is in OPTIONS. In videos things build themselves and come apart again, the columns roll, the bricks fall.

World axes are those of iso.py: u runs to the lower right, v to the lower left, z up; one unit is the distance between two studs."""
import math
import random

import numpy as np

from . import tech  # noqa: F401  (loaded before iso, which leans on it)
from . import anim, bricklight as light, iso, params, pixelfont
from .core import Doc, Path, Shape, circle, luminance, mix, polygon, rect, shade, smooth_closed
from .refs7 import _info

TAU = math.tau
BRICK, PLATE = 1.2, 0.4                 # how high a brick and a flat plate are
STUD_R, STUD_H = 0.30, 0.2

SETS = {   # what the bricks are of: (name, colours, light grounds, dark grounds)
    "classic": ("Primary Color", ["#D9262C", "#F7C61A", "#1C62C4", "#2AA64A", "#FF8A1E", "#F4F3EE"], ["#FFE9A8", "#CFE8FA", "#F6F1E6", "#FFD23F"], ["#12305F", "#1B1E2B", "#8E1A22"]),
    "pastel": ("Pastel", ["#F7A8B8", "#A9D8F0", "#C6E8B5", "#FFE29A", "#CDB8EC", "#FFF8F0"], ["#FDEEF2", "#EAF6FB", "#FFF6E0"], ["#5B5480", "#3F5872"]),
    "candy": ("Candy", ["#FF4F9A", "#FF9BC9", "#7A5CFF", "#35C8F5", "#FFD84A", "#FFF3F8"], ["#FFE0EE", "#E3E0FF", "#D8F5FF"], ["#3A1259", "#5A0F48"]),
    "neon": ("Neon", ["#FF2E88", "#00E0C6", "#B6FF2E", "#FFE600", "#7B2FFF", "#FF6B1A"], ["#EDEBFF", "#E9FFF8"], ["#0B0B16", "#12082A", "#041C24"]),
    "ocean": ("Ocean Blue", ["#0B3C78", "#1577C2", "#35B6DB", "#8FE3E0", "#F3FBF7", "#FFB45A"], ["#E2F5F8", "#FCEBD2"], ["#06203F", "#0A3550"]),
    "earth": ("Earth Tone", ["#A8482C", "#D98A3A", "#EBC67C", "#6E7F45", "#3F5A4C", "#F3E6CF"], ["#F6EBD8", "#E4E2CC"], ["#2E241E", "#243029"]),
    "retro": ("Retro Seventies", ["#C8442A", "#F08A24", "#F6C445", "#2F8F83", "#7A3B2E", "#F8E7C6"], ["#FBEBCB", "#F9D98C"], ["#3B1F1C", "#174B49"]),
    "mono": ("Black and White", ["#1F2126", "#5B5F69", "#9BA0AB", "#D4D7DD", "#F7F7F5"], ["#ECEDEF", "#FFFFFF"], ["#101114", "#2A2C32"]),
    # since 1.287 (designs made before never get these: params.word_set)
    "sunset": ("Sunset", ["#E8447A", "#FF7A4D", "#FFB347", "#8E3B8C", "#4B2A6B", "#FFF0DC"], ["#FFE3D3", "#FFD9E2", "#FFF1D6"], ["#2A1440", "#3D1A3F"]),
    "forest": ("Forest Green", ["#2F6B3F", "#C99A3B", "#6FA04A", "#8A5230", "#1E4630", "#F2EBD5"], ["#E5EDD8", "#F3EBD9"], ["#14291E", "#2B2118"]),
    "berry": ("Berry", ["#B3123F", "#E5507E", "#6A2BA8", "#F6A6C1", "#3B1147", "#FFF0F4"], ["#FBE1EA", "#EFE2FA"], ["#2B0A26", "#1F1038"]),
    "tropical": ("Tropical", ["#FF5A4F", "#FFC22E", "#00A8A8", "#3CC46B", "#0B5E7A", "#FFF7E3"], ["#D6F5EF", "#FFF0CC"], ["#063B4A", "#0D4A3F"]),
    "arctic": ("Arctic Ice", ["#3E7CB8", "#A9D6EE", "#6FB3DC", "#D5ECF7", "#22456E", "#FFFFFF"], ["#EAF4FA", "#DDEBF3"], ["#10243D", "#1B3550"]),
    "autumn": ("Autumn", ["#C4471F", "#E9A23B", "#8C2F1B", "#7A7F35", "#4A2A1A", "#FBEFD9"], ["#F8E6C9", "#F3DDC4"], ["#2A1710", "#33291A"]),
    "sakura": ("Cherry Blossom", ["#F48FB1", "#FBD0DC", "#C2577A", "#9CC59A", "#6B4A57", "#FFF7F9"], ["#FDEBF0", "#EAF3E6"], ["#3E2430", "#2C3A33"]),
    "galaxy": ("Galaxy Purple", ["#7A3FF2", "#E24BD0", "#2BC4F0", "#3B1E8F", "#1A1B4B", "#EDE6FF"], ["#E9E2FF", "#DDF1FF"], ["#0B0A24", "#1A0B36"]),
    "mintchoc": ("Mint and Chocolate", ["#7ED0B0", "#5A3524", "#B8E8D5", "#8C5A3C", "#2F1B12", "#F5FBF6"], ["#E3F6EE", "#F1E6DB"], ["#24150E", "#123B30"]),
    "nordic": ("Muted Nordic", ["#C9705A", "#E0B95F", "#5E7F8C", "#A7B8A4", "#3C4650", "#F4F0E8"], ["#EFEAE0", "#E3E8E6"], ["#2A3138", "#3A3431"]),
    "luxury": ("Black and Gold", ["#D4A62A", "#1D1D22", "#F0D27A", "#8E6B16", "#3A3A42", "#FAF5E6"], ["#F5EFDF", "#ECE9E2"], ["#0C0C10", "#1A1712"]),
    "citrus": ("Citrus", ["#FF7F1F", "#FFD21F", "#9BCB2B", "#FF5C5C", "#3F8F3A", "#FFFBE6"], ["#FFF6CC", "#EFF9D6"], ["#1F3D1A", "#4A2206"]),
    "bubblegum": ("Bubblegum", ["#FF7AC6", "#7AD7F0", "#FFF07A", "#B28DFF", "#FF9E80", "#FFFFFF"], ["#FFE6F5", "#E3F7FC"], ["#40204F", "#1E3A56"]),
    "denim": ("Denim Blue", ["#2B4C7E", "#D9734E", "#567EBB", "#A9BCD6", "#1F2F4A", "#F3EDE2"], ["#E6ECF4", "#F6E9DD"], ["#141F33", "#2C2320"]),
    # since 1.310 (word_set 23)
    "rainbow": ("Rainbow", ["#E8322E", "#FF8A1E", "#FFD21F", "#35B44A", "#1C8CE0", "#7A3FD6"], ["#FFFDF6", "#E6F4FF"], ["#15132E", "#101018"]),
    "acid": ("Acid", ["#C6FF1A", "#FF2BD6", "#00F0FF", "#FF7A00", "#6A00FF", "#F6FFE0"], ["#F1FFD0", "#FFE3FA"], ["#0E0718", "#08140A"]),
    "vapor": ("Vaporwave", ["#FF71CE", "#01CDFE", "#B967FF", "#05FFA1", "#FFFB96", "#3B2A7A"], ["#FFE4F7", "#DDF6FF"], ["#1B1040", "#2A0F4A"]),
    "toxic": ("Toxic Green", ["#7DFF2A", "#1E8A2E", "#D8FF4A", "#5A2BC0", "#123018", "#EFFFE2"], ["#E9FBD8", "#ECE4FB"], ["#08130A", "#120A22"]),
    "ember": ("Glowing Ember", ["#FF4A12", "#FFB01E", "#B3180E", "#5A1A14", "#FFE48A", "#2A1412"], ["#FFE9D0", "#FFF3DC"], ["#140807", "#1E0B08"]),
    "fireice": ("Fire and Ice", ["#FF4B1F", "#1E9BFF", "#FFB22E", "#7FDCFF", "#8E1420", "#F2FBFF"], ["#EAF6FF", "#FFEFE2"], ["#0A1024", "#180A14"]),
    "cyber": ("Cyber City", ["#F9F002", "#00E5FF", "#FF2A6D", "#7A04EB", "#1B1F3B", "#E8F7FF"], ["#EAF3FF", "#FFFBD0"], ["#07070F", "#120458"]),
    "reef": ("Coral Reef", ["#FF6F61", "#12B5B0", "#FFD9A0", "#F9A1B0", "#0A6C8C", "#FFF9EE"], ["#DDF5F2", "#FFEDE4"], ["#04303F", "#1A2A4A"]),
    "peacock": ("Peacock", ["#0A7E8C", "#1F3FA8", "#5CC48A", "#D4AF37", "#5A2A82", "#EFF8F2"], ["#E0F2EC", "#F2ECD8"], ["#081E30", "#1B1036"]),
    "jewel": ("Jewel Tone", ["#0B7A4B", "#A3123A", "#1B3FA0", "#E0A526", "#6A1B8A", "#F6EFE0"], ["#EFE8DA", "#E4E9F2"], ["#0C1420", "#1C0C1E"]),
    "lavender": ("Lavender Field", ["#8E6BBF", "#C9B1E8", "#6E8F5B", "#F2C6DE", "#4A3570", "#FBF7FF"], ["#F0E9FB", "#EEF3E6"], ["#241A3E", "#22301F"]),
    "desert": ("Desert Clay", ["#C65D3B", "#E8A46A", "#F2D7A6", "#7C8F6A", "#7A3B2E", "#FBF3E4"], ["#F8E8D2", "#EFE6D6"], ["#331D18", "#2B2A20"]),
    "sherbet": ("Sherbet", ["#FF9A8B", "#FFD36E", "#A0E8AF", "#8FD3FE", "#F7A6E0", "#FFFDF5"], ["#FFF1E2", "#EAF9F0"], ["#4A2A4A", "#274456"]),
    "cotton": ("Cotton Candy", ["#FFB3DE", "#9FD8FF", "#E0C3FF", "#FF7FBF", "#6FB7F2", "#FFFFFF"], ["#FFEAF6", "#E6F4FF"], ["#3C2560", "#1F3B66"]),
    "matcha": ("Matcha", ["#7FA650", "#C6D9A0", "#F3EBD3", "#4C6B34", "#B98A5E", "#FFFDF4"], ["#EEF3DF", "#F6EEDF"], ["#1E2A16", "#2C2018"]),
    "royal": ("Royal Purple and Gold", ["#5B2AA0", "#E3B22E", "#8E5BD6", "#F7DE8A", "#2E1260", "#FBF6E8"], ["#F1E8FB", "#FAF2DA"], ["#150A2E", "#231008"]),
    "redblack": ("Red and Black", ["#D8141E", "#24262D", "#FF4A3A", "#6E0C12", "#8A8F9A", "#F6F3EE"], ["#F2EDE8", "#FFE1DC"], ["#0C0A0C", "#1E0A0C"]),
    "ukiyo": ("Indigo Woodblock", ["#1F3A5F", "#D9482B", "#E8D9B0", "#5F8FA8", "#8A9A5B", "#F7F0DF"], ["#F3E9D2", "#DCE6E8"], ["#101C30", "#2A1A16"]),
}
GREENS, LEAF = ["#2AA64A", "#3FBE5C", "#238C3F"], "#2AA64A"
WOOD, STONE, WHITE, BLACK, GLASS = "#8A5230", "#A7ACB5", "#F6F5F0", "#24262D", "#8AD4F2"
BIG = [(2, 4), (4, 2), (2, 3), (3, 2), (2, 2), (1, 4), (4, 1), (1, 3), (3, 1), (1, 2), (2, 1), (1, 1)]
TAGS = ["toy bricks", "building blocks", "plastic bricks", "construction toy", "studs"]


def _pick(key, rolled):
    """What was asked for on the Create page, else what the dice said."""
    v = getattr(params.get(), key)
    v = rolled if v == "auto" else v
    params.note(**{key: str(v)})
    return v


NEWER, LATEST = tuple(SETS)[8:22], tuple(SETS)[22:]
TONES = {"black": ("Black", "#0B0B12"), "navy": ("Navy", "#0E1C44"), "purple": ("Purple", "#2A1058"), "wine": ("Wine red", "#4A0E22"), "forest": ("Forest green", "#0E3324"), "teal": ("Teal", "#0B4A55"), "charcoal": ("Charcoal", "#2A2C33"), "red": ("Red", "#D0282C"),
         "orange": ("Orange", "#F58A1F"), "yellow": ("Yellow", "#FFD23F"), "lime": ("Lime", "#B8E62E"), "mint": ("Mint", "#BFEBDA"), "sky": ("Sky blue", "#A8DCF5"), "blue": ("Blue", "#2F7DE1"), "lilac": ("Lilac", "#D9C8F5"), "pink": ("Pink", "#FFB3D1"), "hotpink": ("Hot pink", "#FF3E93"),
         "peach": ("Peach", "#FFD8BF"), "cream": ("Cream", "#F8F0DC"), "white": ("White", "#FFFFFF")}


def _colors(rng, pal, kinds=tuple(SETS)[:8]):
    """(name, colours, ground)"""
    key = rng.choice(list(kinds))
    dark, i = rng.random() < 0.3, rng.random()
    if params.get().word_set >= 7:                                            # one of the newer sets more often than not
        r = random.Random((getattr(rng, "seed_no", 0) or 0) * 7919 + 17)
        key = r.choice(NEWER) if r.random() < 0.55 else key
        if params.get().word_set >= 23 and r.random() < 0.40:
            key = r.choice(LATEST)
    key = _pick("brk_colors", key)
    key = key if key in SETS else "classic"
    dark = _pick("brk_back", "dark" if dark else "light") == "dark"
    name, cols, light, night = SETS[key]
    if params.get().custom_palette and pal is not None:                       # the user's own colours
        return "Colorful", list(pal.colors), pal.bg
    if params.get().picks and params.get().word_set >= 23:
        from . import picks
        name, bg, cols = picks.dress((name, (night if dark else light)[0], list(cols)))[:3]
        return name, list(cols), bg
    L = night if dark else light
    tone = TONES.get(params.get().brk_tone)                                   # a ground of the user's choice
    return name, list(cols), tone[1] if tone else L[int(i * len(L))]


def _apart(cols, bg, least=0.10):
    """The colours that can be told from the ground."""
    far = [c for c in cols if sum(abs(int(c[i:i + 2], 16) - int(bg[i:i + 2], 16)) for i in (1, 3, 5)) > 765 * least]
    return far or cols


# ------------------------------------------------------------------ drawing
def joint(tone):
    """The fine line round a face, where bricks meet: hardly darker than the face itself (on black: a little lighter)."""
    return shade(tone, -0.11) if luminance(tone) > 0.03 else shade(tone, 0.07)


class Kit:
    """Draws bricks at a scale s with the origin at (ox, oy)."""

    def __init__(o, doc, s, ox, oy, layer="Bricks"):
        o.doc, o.s, o.ox, o.oy, o.layer = doc, s, ox, oy, layer
        doc.layer(layer)
        o.rim = max(0.5, s * 0.02) * params.get().stroke
        o.ring = [iso.P(STUD_R * math.cos(TAU * i / 12), STUD_R * math.sin(TAU * i / 12), 0) for i in range(12)]
        n = len(o.ring)
        a, b = min(range(n), key=lambda i: o.ring[i][0]), max(range(n), key=lambda i: o.ring[i][0])
        one, two = [o.ring[(a + k) % n] for k in range((b - a) % n + 1)], [o.ring[(a - k) % n] for k in range((a - b) % n + 1)]
        o.front = max(one, two, key=lambda L: sum(p[1] for p in L) / len(L))       # the near half of the ring, left to right
        o.up = iso.P(0, 0, STUD_H)[1]
        o.real, o.fine = light.real(), True                                    # fine: studs with all their tones

    def at(o, u, v, z):
        x, y = iso.P(u, v, z)
        return o.ox + x * o.s, o.oy + y * o.s

    def put(o, path, fill, stroke=None):
        o.doc.add(o.layer, Shape(path, fill=fill, stroke=stroke or fill, width=o.rim, join="round"))

    def box(o, u, v, z, du, dv, dz, col, left=True, right=True, top=True, lines=0.0, shine=True):
        """A brick without its studs. lines: a joint at every so much height (a column of several bricks). shine: with bright edges, where the light is worked out."""
        at, u1, v1, z1 = o.at, u + du, v + dv, z + dz
        for show, c, a, b in ((left, shade(col, -0.13), (u, v1), (u1, v1)), (right, shade(col, -0.29), (u1, v1), (u1, v))):
            if not show or dz <= 0:
                continue
            o.put(polygon([at(*a, z), at(*b, z), at(*b, z1), at(*a, z1)]), c, joint(c))
            k = 1
            while lines and k * lines < dz - 0.05:
                o.doc.add(o.layer, Shape(polygon([at(*a, z1 - k * lines), at(*b, z1 - k * lines)], closed=False), stroke=joint(c), width=o.rim))
                k += 1
        if top:
            o.put(polygon([at(u, v, z1), at(u1, v, z1), at(u1, v1, z1), at(u, v1, z1)]), shade(col, 0.05), joint(shade(col, 0.05)))
        if o.real and shine and top and dz > 0:
            if left:
                light.edge(o, (u, v1, z1), (u1, v1, z1), shade(col, 0.38))
            if right:
                light.edge(o, (u1, v1, z1), (u1, v, z1), shade(col, 0.20))
            if left and right:
                light.edge(o, (u1, v1, z), (u1, v1, z1), shade(col, 0.10), 0.04)

    def stud(o, u, v, z, col, shadow=True, dark=False):
        """A round stud with its middle at (u, v) on a face at height z. dark: it stands in the shadow of something."""
        if o.real:
            light.stud(o, u, v, z, col, dark)
            return
        x, y = o.at(u, v, z)
        s, up = o.s, o.up * o.s
        low = [(x + p[0] * s, y + p[1] * s) for p in o.front]
        if shadow:
            o.put(smooth_closed([(x + (p[0] * 1.1 + 0.05) * s, y + (p[1] * 1.1 + 0.03) * s) for p in o.ring]), shade(col, -0.12))
        o.put(polygon(low + [(low[-1][0], low[-1][1] + up), (low[0][0], low[0][1] + up)]), shade(col, -0.22))
        cut = len(low) // 2
        o.put(polygon(low[:cut + 1] + [(low[cut][0], low[cut][1] + up), (low[0][0], low[0][1] + up)]), shade(col, -0.08))
        o.put(smooth_closed([(x + p[0] * s, y + p[1] * s + up) for p in o.ring]), shade(col, 0.16), shade(col, 0.07))


def _merge(cells, rng, turn=0, big=BIG):
    """Cells {(x, y): colour} laid with as large bricks as fit: [(x, y, dx, dy, colour)]. turn: which way the long ones lie."""
    left, out = dict(cells), []
    order = sorted(big, key=lambda q: (-q[0] * q[1], (q[0] < q[1]) == bool(turn % 2)))
    for x, y in sorted(cells):
        c = left.get((x, y))
        if c is None:
            continue
        skip = rng.randrange(3) if len(order) > 3 else 0                       # not always the largest, so the joints do not line up
        for dx, dy in order[skip:]:
            if all(left.get((x + i, y + j)) == c for i in range(dx) for j in range(dy)):
                for i in range(dx):
                    for j in range(dy):
                        del left[x + i, y + j]
                out.append((x, y, dx, dy, c))
                break
    return out


def _sorted(R):
    """An order in which boxes (x0, y0, x1, y1) that stand side by side can be drawn, far ones first."""
    n = len(R)
    if n < 2:
        return list(range(n))
    a = np.array(R, float)
    x0, y0, x1, y1 = a.T
    fx, fy = x1[:, None] <= x0[None, :] + 1e-6, y1[:, None] <= y0[None, :] + 1e-6      # i lies behind j, seen along u and along v
    behind = (fx & ~fy.T) | (fy & ~fx.T)
    np.fill_diagonal(behind, False)
    wait = behind.sum(axis=0)
    ready, out = [int(i) for i in np.nonzero(wait == 0)[0]], []
    while ready:
        i = ready.pop()
        out.append(i)
        nxt = np.nonzero(behind[i])[0]
        wait[nxt] -= 1
        ready += nxt[wait[nxt] == 0].tolist()
    return out if len(out) == n else sorted(range(n), key=lambda i: a[i].sum())


class Build:
    """Cells {(x, y, z): colour} turned into bricks, on a baseplate."""

    def __init__(o, vox, rng, hz=BRICK, base=None, base_col=LEAF, solid=False):
        o.hz, o.vox, o.base, o.base_col = hz, vox, base, base_col
        seen = vox if solid else {p: c for p, c in vox.items() if (p[0] + 1, p[1], p[2]) not in vox or (p[0], p[1] + 1, p[2]) not in vox or (p[0], p[1], p[2] + 1) not in vox}
        o.floors = sorted({p[2] for p in vox})
        o.rows = {z: _merge({(x, y): c for (x, y, zz), c in seen.items() if zz == z}, rng, z) for z in o.floors}
        o.when = {(z, i): rng.random() for z in o.floors for i in range(len(o.rows[z]))}
        xs, ys = [p[0] for p in vox], [p[1] for p in vox]
        o.box = base or (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
        o.top = (max(o.floors) + 1) * hz

    def corners(o):
        x0, y0, x1, y1 = o.box
        if light.real():                                                      # room for the shadow on the table
            d = light.D
            far = [iso.P(x + 1 + d[0] * h, y + 1 + d[1] * h, -PLATE) for x, y, z in o.vox for h in ((z + 1) * o.hz + PLATE,)]
            x = max(far, key=lambda p: p[0])
            y = max(far, key=lambda p: p[1])
        else:
            x = y = iso.P(x1, y1, 0)
        return [x, y] + [iso.P(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in ((-PLATE, 0) if o.base else (0,))] + [iso.P(x1 + (x1 - x0) * 0.08, y1 + (x1 - x0) * 0.08, -PLATE * 2)] + [iso.P(x + i, y + j, (z + 1) * o.hz + STUD_H) for x, y, z in o.vox for i in (0, 1) for j in (0, 1)]

    def kit(o, doc, W, H, room=0.84, dy=0.0):
        pts = o.corners()
        x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
        s = min(W * room / (x1 - x0), H * room / (y1 - y0))
        return Kit(doc, s, W / 2 - (x0 + x1) / 2 * s, H * (0.5 + dy) - (y0 + y1) / 2 * s)

    def lift(o, z, i, t):
        """How far a brick is above its place at the moment t (None: in a still picture, all in place). 1 = out of the page."""
        if t is None:
            return 0.0
        q = (t + 0.5) % 1.0                                                    # whole at the start and the end of the loop
        done = min(1.0, q / 0.46) if q < 0.5 else min(1.0, max(0.0, (0.96 - q) / 0.30))
        n = len(o.floors)
        start = (o.floors.index(z) + 0.9 * o.when[z, i]) / n * 0.8
        k = min(1.0, max(0.0, (done - start) / 0.2))
        return (1 - k) ** 2

    def shadows(o, kit, t=None):
        """Where it is dark in the build at the moment t."""
        if getattr(o, "_dark", (None,))[0] != (t, kit.s):
            far, cells, air = kit.doc.height / kit.s + o.top + 10, o.vox, []
            if t is not None:
                cells = set()
                for (z, i), up in ((k, o.lift(*k, t)) for k in o.when):
                    x, y, dx, dy, _c = o.rows[z][i]
                    if up == 0:
                        cells |= {(x + a, y + b, z) for a in range(dx) for b in range(dy)}
                    elif up < 1:
                        e = up * far * 0.13                                    # the higher it still is, the fainter its shadow: it shrinks to nothing
                        if min(dx, dy) > 2 * e:
                            air.append((x + e, y + e, x + dx - e, y + dy - e, z * o.hz + up * far))
            o._dark = (t, kit.s), light.Shadows(set(cells) | o.unseen if t is None else cells, o.hz, air)
        return o._dark[1]

    def lit(o, kit, S, full, x, y, z, dx, dy, c, left, right, bare):
        """A brick that lies in its place, with the light on it: S are the shadows, full the cells that are filled, bare those of its own with nothing on them."""
        hz, h0, h1, x1, y1 = o.hz, z * o.hz, (z + 1) * o.hz, x + dx, y + dy
        pane, c = c == GLASS, shade(c, ((x * 31 + y * 17 + z * 53) % 7 - 3) * 0.007 - 0.07 * (1 - (z + 1) / (o.floors[-1] + 1)))      # no two bricks are quite alike, and it is darker down below
        kit.box(x, y, h0, dx, dy, hz, c, left, right, shine=False)
        lc, rc, tc = shade(c, -0.13), shade(c, -0.29), shade(c, 0.05)
        at, put = kit.at, kit.put
        rests = (lambda q: q in full) if z else (lambda q: o.base is not None or o.on_table)
        if left:
            seen = [a for a in range(x, x1) if (a, y1, z) not in full]
            for a, b in light.spans(a for a in seen if rests((a, y1, z - 1))):
                put(polygon([at(a, y1, h0), at(b, y1, h0), at(b, y1, h0 + 0.16), at(a, y1, h0 + 0.16)]), light.dim(lc, 0.15))
            for a in seen:
                if (a - 1, y1, z) in full:
                    put(polygon([at(a, y1, h0), at(a + 0.16, y1, h0), at(a + 0.16, y1, h1), at(a, y1, h1)]), light.dim(lc, 0.15))
            if seen:
                if pane and dx > 1:
                    light.glint(kit, lambda p, q: at(x + p * dx, y1, h0 + q * hz), lc)
                D = light.cut(S.on_wall(y1), x, h0, x1, h1)
                if D:
                    put(light.path(D, lambda a, b: at(a, y1, b)), light.dim(lc, light.SHADE * 0.8))
        if right:
            seen = [b for b in range(y, y1) if (x1, b, z) not in full]
            for a, b in light.spans(b for b in seen if rests((x1, b, z - 1))):
                put(polygon([at(x1, a, h0), at(x1, b, h0), at(x1, b, h0 + 0.16), at(x1, a, h0 + 0.16)]), light.dim(rc, 0.15))
            for b in seen:
                if (x1, b - 1, z) in full:
                    put(polygon([at(x1, b, h0), at(x1, b + 0.16, h0), at(x1, b + 0.16, h1), at(x1, b, h1)]), light.dim(rc, 0.18))
            if seen and pane and dy > 1:
                light.glint(kit, lambda p, q: at(x1, y1 - p * dy, h0 + q * hz), rc)
        if not bare:
            return
        up, free = z + 1, set(bare)
        for w, k in ((0.30, 0.08), (0.13, 0.17)):                              # dark where a wall stands behind
            for b in {q[1] for q in bare}:
                for p, q in light.spans(a for a, bb in bare if bb == b and (a, b - 1, up) in full):
                    put(polygon([at(p, b, h1), at(q, b, h1), at(q, b + w, h1), at(p, b + w, h1)]), light.dim(tc, k))
            for a in {q[0] for q in bare}:
                for p, q in light.spans(b for aa, b in bare if aa == a and (a - 1, b, up) in full):
                    put(polygon([at(a, p, h1), at(a, q, h1), at(a + w, q, h1), at(a + w, p, h1)]), light.dim(tc, k))
        rim_l = [a for a in range(x, x1) if (a, y1 - 1) in free and (a, y1, z) not in full] if left else []
        rim_r = [b for b in range(y, y1) if (x1 - 1, b) in free and (x1, b, z) not in full] if right else []
        for a, b in light.spans(rim_l):
            light.edge(kit, (a, y1, h1), (b, y1, h1), shade(c, 0.38))
        for a, b in light.spans(rim_r):
            light.edge(kit, (x1, b, h1), (x1, a, h1), shade(c, 0.20))
        if left and right and (x1 - 1, y1, z) not in full and (x1, y1 - 1, z) not in full:
            light.edge(kit, (x1, y1, h0), (x1, y1, h1), shade(c, 0.10), 0.04)
        D = light.cut(S.bit(up, x, y) if o.quick else S.on(up), x, y, x1, y1)
        if D:
            put(light.path(D, lambda a, b: at(a, b, h1)), light.dim(tc))

    thin = False                                                               # small studs far away, of a few shapes each: files stay small
    quick = False                                                              # studs of one colour are drawn once and set down again and again
    on_table, wheels, unseen = True, (), frozenset()                           # wheels: (u, z, radius, from v, to v, colour of the rim); unseen: cells they take the place of

    def draw(o, kit, t=None, shadow=True):
        far = kit.doc.height / kit.s + o.top + 10
        if o.base:
            x0, y0, x1, y1 = o.base
            kit.box(x0, y0, -PLATE, x1 - x0, y1 - y0, PLATE, o.base_col)
        S = o.shadows(kit, t) if kit.real else None
        if S and o.base:
            tc, ground = shade(o.base_col, 0.05), o.vox if t is None else {k: 1 for k in o.vox if k[2] == 0 and t is None}
            for w, k in ((0.42, 0.07), (0.20, 0.13)):                          # dark round the foot of what stands on it
                D = light.grown(light.join([light.swept(*r, (0, 0), 0, 0) for r in light._runs([q[:2] for q in ground if q[2] == 0])]), w)
                if D:
                    kit.put(light.path(light.cut(D, x0, y0, x1, y1), lambda a, b: kit.at(a, b, 0)), light.dim(tc, k))
            D = light.cut(S.on(0), x0, y0, x1, y1)
            if D:
                kit.put(light.path(D, lambda a, b: kit.at(a, b, 0)), light.dim(tc))
        lifts = {k: o.lift(*k, t) for k in o.when}
        down = {(x + a, y + b, z) for z in o.floors for i, (x, y, dx, dy, _c) in enumerate(o.rows[z]) if lifts[z, i] == 0 for a in range(dx) for b in range(dy)}      # the cells that are filled now
        studs = {}                                                             # height -> studs that stand in it
        if kit.real:
            kit.fine = len(o.vox) < 9000
            kit.__dict__["cast"] = {} if o.quick else None
            kit.__dict__["thin"] = o.thin
        if o.base:
            studs[0] = [(x, y, 0.0, o.base_col) for x in range(o.base[0], o.base[2]) for y in range(o.base[1], o.base[3]) if (x, y, 0) not in (o.vox if t is None else down)]
        roll = 0.0
        if o.wheels and t is not None:
            q = (t + 0.5) % 1.0
            done = min(1.0, q / 0.46) if q < 0.5 else min(1.0, max(0.0, (0.96 - q) / 0.30))
            roll = (1 - min(1.0, done / 0.2)) ** 2 * far
        middle = (y0 + y1) / 2 if o.base else 0
        if roll < far * 0.99:
            for w in sorted((w for w in o.wheels if w[4] < middle), key=lambda w: w[0]):
                light.wheel(kit, *w, up=roll)
        for z in range(0, max(o.floors) + 2):
            items = [(x, y, x + 1, y + 1, ("stud", h, c)) for x, y, h, c in studs.get(z, [])]
            for i, (x, y, dx, dy, c) in enumerate(o.rows.get(z, [])):
                up = lifts[z, i]
                if up >= 1:
                    continue
                cells = [(x + a, y + b) for a in range(dx) for b in range(dy)]
                full = o.vox if t is None else down
                left = up > 0 or any((a, y + dy, z) not in full for a in range(x, x + dx))
                right = up > 0 or any((x + dx, b, z) not in full for b in range(y, y + dy))
                bare = [q for q in cells if (*q, z + 1) not in full] if up == 0 else cells
                if left or right or bare:
                    items.append((x, y, x + dx, y + dy, ("brick", z * o.hz + up * far, c, left, right, up, bare)))
                for a, b in bare:
                    studs.setdefault(z + 1, []).append((a, b, (z + 1) * o.hz + up * far, c))
            on = [it for it in items if it[4][0] == "stud"]
            if t is not None:                                                  # studs under a brick that is still on its way: before all the bricks of this height
                over = {(a, b) for it in items if it[4][0] == "brick" for a in range(it[0], it[2]) for b in range(it[1], it[3])}
                for x, y, _x, _y, (_k, h, c) in sorted((it for it in on if (it[0], it[1]) in over), key=lambda it: it[0] + it[1]):
                    kit.stud(x + 0.5, y + 0.5, h, c, shadow)
                items = [it for it in items if it[4][0] == "brick" or (it[0], it[1]) not in over]
            for q in _sorted([it[:4] for it in items]):
                x, y, x1, y1, what = items[q]
                if what[0] == "stud":
                    lies = S and abs(what[1] - z * o.hz) < 1e-6
                    kit.stud(x + 0.5, y + 0.5, what[1], shade(what[2], 0.03) if S else what[2], shadow, bool(lies and light.inside(S.bit(z, x, y) if o.quick else S.on(z), x + 0.5, y + 0.5)))
                elif S and what[5] == 0:
                    o.lit(kit, S, o.vox if t is None else down, x, y, z, x1 - x, y1 - y, *what[2:5], what[6])
                else:
                    kit.box(x, y, what[1], x1 - x, y1 - y, o.hz, what[2], what[3], what[4])
        if roll < far * 0.99:
            for w in sorted((w for w in o.wheels if w[4] > middle), key=lambda w: w[0]):
                light.wheel(kit, *w, up=roll)


def _ground(doc, kit, b, bg, build=None, low=PLATE):
    """The shadow the baseplate throws on the table, and with it what stands on it. low: how far the table lies below."""
    x0, y0, x1, y1 = b
    if kit.real:
        D = [light.swept(x0, y0, x1, y1, light.D, 0, low)]
        if build is not None:
            D += light.moved(build.shadows(kit, anim.t()).on(0), light.D[0] * low, light.D[1] * low)
        light.soft(doc, kit, light.join(D), -low, bg)
        return
    e = (x1 - x0) * 0.05
    pts = [(x0 + e, y0 + e), (x1 + e * 1.6, y0 + e), (x1 + e * 1.6, y1 + e * 1.6), (x0 + e, y1 + e * 1.6)]
    doc.layers.insert(0, ("Shadow", []))
    doc.add("Shadow", Shape(polygon([kit.at(x, y, -PLATE * 2) for x, y in pts]), fill=mix(bg, "#000000", 0.16)))


def _say(style, subject, title, shorts, desc, tags, cols, bg, element=False):
    return _info(style, subject, title, shorts, desc, tags + TAGS + ["toys", "3d", "kids", "playful"], cols, bg, element=element, extra={"themed": True, "noun": ""})


# ------------------------------------------------------------------ things
def _solid(nx, ny, nz, f):
    """Cells of a grid where f(x, y, z) gives a colour; x and y from the middle in studs, z from the ground in studs."""
    out = {}
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                c = f(i + 0.5 - nx / 2, j + 0.5 - ny / 2, (k + 0.5) * BRICK)
                if c:
                    out[i, j, k] = c
    return out


def _ball(x, y, z, cx, cy, cz, rx, ry=None, rz=None):
    return ((x - cx) / rx) ** 2 + ((y - cy) / (ry or rx)) ** 2 + ((z - cz) / (rz or rx)) ** 2 <= 1


def _heart(c):
    def f(x, y, z):
        X, Z = x / 7.6, (z - 8.0) / 7.2
        d = (X * X + Z * Z - 1) ** 3 - X * X * Z ** 3
        if d <= 0 and abs(y) < 2:
            return shade(c[0], 0.5) if y > 1 and _ball(x, 0, z, -4.4, 0, 11.6, 1.7, 1, 1.9) else c[0]
    return _solid(18, 4, 14, f)


def _rocket(c):
    def f(x, y, z):
        r = math.hypot(x, y)
        if z < 2.4:
            if r < 1.6:
                return "#FF8A1E" if z > 1.2 else "#F7C61A"
        if 2.4 <= z < 14.4 and r < 3.1:
            if _ball(x, y, z, 0, 3, 10.2, 1.6, 2, 1.6) or _ball(x, y, z, 3, 0, 10.2, 2, 1.6, 1.6):
                return GLASS
            return c[1] if 4.8 < z < 6 else WHITE
        if z >= 14.4 and r < 3.1 * (1 - (z - 14.4) / 7.5) ** 0.7:
            return c[0]
        if 1.2 < z < 7.2 and r < 3 + (7.2 - z) * 0.55 and min(abs(x), abs(y)) < 1:
            return c[0]
    return _solid(14, 14, 18, lambda x, y, z: f(x, y, min(z, 21.8)) if z < 21.8 else None)


def _duck(c):
    Y = "#F7C61A"

    def f(x, y, z):
        if abs(abs(y) - 1.5) < 0.6 and abs(x - 5.5) < 0.6 and 9.6 < z < 10.8:
            return BLACK
        if 5.6 < x < 8.2 and abs(y) < 2 and 7.2 < z < 9.6:
            return "#FF8A1E"
        if _ball(x, y, z, 2.8, 0, 9.2, 3.4, 3.1, 3.6) or _ball(x, y, z, -1, 0, 3.4, 6.2, 4.2, 3.6) or _ball(x, y, z, -6, 0, 5.6, 2, 2, 1.8):
            return shade(Y, -0.12) if abs(y) > 3 and -4 < x < 1 and 2.4 < z < 4.8 else Y
    return _solid(18, 10, 11, f)


def _mushroom(c):
    spots = [(0.1, 0.1, 1.0), (0.8, 0.1, 0.45), (0.1, 0.8, 0.45), (0.62, 0.62, 0.3), (-0.6, 0.6, 0.5), (0.6, -0.6, 0.5), (-0.7, -0.2, 0.6)]

    def f(x, y, z):
        if z < 8.4 and math.hypot(x, y) < (3.2 if z < 1.2 else 2.4):
            return "#F6E9D2"
        if z > 7.2 and _ball(x, y, z, 0, 0, 7.2, 7.4, 7.4, 7.0):
            q = math.sqrt(x * x + y * y + (z - 7.2) ** 2) or 1
            for a, b, h in spots:
                n = math.sqrt(a * a + b * b + h * h)
                if (x * a + y * b + (z - 7.2) * h) / q / n > 0.965:
                    return WHITE
            return c[0]
    return _solid(15, 15, 12, f)


def _tree(c):
    def f(x, y, z):
        if z < 6 and math.hypot(x, y) < 1.3:
            return WOOD
        if _ball(x, y, z, 0, 0, 9.6, 5.6, 5.6, 4.8) or _ball(x, y, z, 1.8, 2.2, 7, 3.6, 3.6, 2.6) or _ball(x, y, z, -1, 0, 13.4, 3.4, 3.4, 2.8):
            n = math.sin(x * 2.3 + z) + math.sin(y * 1.9 - z * 1.4)
            return c[0] if n > 1.62 else GREENS[int(n * 1.5 + 9) % 3]
    return _solid(13, 13, 14, f)


def _house(c):
    v = {}
    for k in range(6):
        for i in range(12):
            for j in range(10):
                if i in (0, 11) or j in (0, 9):
                    col = c[1]
                    if j == 9 and 5 <= i <= 6 and k < 4:
                        col = c[2]
                    if j == 9 and i in (2, 3, 8, 9) and k in (2, 3) or i == 11 and j in (2, 3, 6, 7) and k in (2, 3):
                        col = GLASS
                    if k == 0 and col == c[1]:
                        col = STONE
                    v[i, j, k] = col
    for k in range(6):
        for i in range(-1, 13):
            for j in range(-1 + k, 11 - k):
                gable = i in (0, 11)
                if j in (-1 + k, 10 - k) or k == 5:
                    v[i, j, 6 + k] = c[0]
                elif gable:
                    v[i, j, 6 + k] = c[1]
    for k in range(8, 13):
        for i in (2, 3):
            for j in (2, 3):
                v[i, j, k] = shade(c[0], -0.3) if k < 12 else WHITE
    return v


def _cactus(c):
    G = "#2AA64A"

    def f(x, y, z):
        r = math.hypot(x, y)
        if z < 4.8:
            return c[4] if r < (3.7 if z > 3.6 else 3.1) else None
        if r < 2.1 and z < 18:
            return shade(G, 0.18) if (int(x + 9) + int(y + 9)) % 3 == 0 else G
        if _ball(x, y, z, 0, 0, 18.6, 2.1, 2.1, 1.6):
            return c[0]
        for side, h, tall in ((1, 9, 14.4), (-1, 11.4, 16.8)):
            q = x * side
            if h - 1.2 < z < h + 1.2 and 0 < q < 5.4 and abs(y) < 1.1 or h - 1.2 < z < tall and 3.2 < q < 5.4 and abs(y) < 1.1:
                return G
    return _solid(12, 9, 17, f)


def _robot(c):
    def f(x, y, z):
        if z < 3.6:
            return BLACK if 1 < abs(x) < 3.1 and abs(y) < (2.6 if z < 1.2 else 1.6) else None
        if z < 10.8:
            if abs(x) < 4 and abs(y) < 2.6:
                if y > 2 and abs(x) < 2.1 and 6 < z < 9.6:
                    return [c[1], c[0], c[3]][int(x + 2.5) % 3] if z < 8.4 else WHITE
                return c[2]
            if 4 < abs(x) < 6 and abs(y) < 1.1 and z > 4.8:
                return STONE if z > 6 else c[1]
            return None
        if z < 12:
            return STONE if abs(x) < 1.1 and abs(y) < 1.1 else None
        if z < 18:
            if abs(x) < 4 and abs(y) < 3.1:
                if y > 2 and 1 < abs(x) < 3 and 14.4 < z < 16.8:
                    return WHITE if z > 15.6 and abs(x) > 2 else BLACK
                if y > 2 and abs(x) < 2.1 and 12.6 < z < 13.8:
                    return c[0]
                return shade(c[2], 0.2)
            return c[1] if 4 < abs(x) < 5 and abs(y) < 1.1 and 14 < z < 16.4 else None
        return (c[0] if z > 20.4 else STONE) if abs(x) < 1.1 and abs(y) < 1.1 and z < 21.6 else None
    return _solid(12, 8, 18, f)


def _castle(c):
    v = {}

    def ring(x0, y0, n, m, h, col, crown=True):
        for k in range(h + 1):
            for i in range(n):
                for j in range(m):
                    if (i in (0, n - 1) or j in (0, m - 1)) and (k < h or crown and (i + j) % 2 == 0):
                        v[x0 + i, y0 + j, k] = col if k not in (h - 1,) else shade(col, 0.12)
    ring(1, 1, 14, 14, 6, STONE)
    for x, y in ((0, 0), (12, 0), (0, 12), (12, 12)):
        for k in range(9):
            for i in range(4):
                for j in range(4):
                    v[x + i, y + j, k] = shade(STONE, 0.1)
        for k in range(3):
            for i in range(k, 4 - k) if k < 2 else (1,):
                for j in range(k, 4 - k) if k < 2 else (1,):
                    v[x + i, y + j, 9 + k] = c[0]
        v[x + 1, y + 3, 6] = v[x + 3, y + 1, 6] = BLACK
    ring(5, 5, 6, 6, 11, shade(STONE, 0.2))
    for i in range(6, 10):
        for k in range(4 if i in (7, 8) else 3):
            v[i, 14, k] = WOOD
    for k in range(12, 16):
        v[7, 7, k] = WOOD if k < 14 else c[1]
    for k in (14, 15):
        v[8, 7, k] = v[9, 7, k] = c[1]
    return v


def _whale(c):
    B = c[2] if c[2] == "#1C62C4" else "#2F7FD0"

    def f(x, y, z):
        if 3.8 < y < 5.2 and 3 < x < 5 and 3.6 < z < 4.8:
            return BLACK
        if abs(y) < 4.9 and _ball(x, y, z, 1.6, 0, 4.2, 7.6, 5.6, 5.4):
            return WHITE if z < 2.4 else B
        if -9 < x < -4 and abs(y) < 1.6 and abs(z - (3.6 + (-x - 4) * 0.8)) < 1.4:
            return B
        if -10 < x < -7.4 and 0.4 < abs(y) < 4.2 and 7.2 < z < 8.4:
            return B
        if abs(x - 1.5) < 0.6 and abs(y - 0.5) < 0.6 and 8.4 < z < 12 or 12 < z < 13.2 and abs(x - 1.5) < 1.6 and abs(y - 0.5) < 0.6:
            return GLASS
        if 12 < z < 14.4 and abs(abs(x - 1.5) - 2) < 0.6 and abs(y - 0.5) < 0.6 and z > 13.2:
            return GLASS
    return _solid(20, 11, 12, f)


def _cat(c):
    F, D = "#F08A24", "#B96418"

    def f(x, y, z):
        a = abs(x)
        if z < 7.2:                                                           # sitting: chest, paws, back
            if 4 <= y + 1 and y < 5 and z < 1.2 and 1 < a < 3:
                return WHITE
            if a < 4 and -4 < y < 4 and not (a > 3 and (y > 3 or y < -3)):
                return WHITE if y > 3 and a < 2 and z > 1.2 else D if int(z / BRICK) % 2 and y < 1 else F
            return D if 4 < x < 5 and -4 < y < 3 and z < 1.2 else None
        if z < 14.4:
            if a < 5 and -2 < y < 5 and not (a > 4 and (y > 4 or z > 13.2 or z < 8.4)):
                if y > 4:
                    if 2 < a < 3 and 9.6 < z < 12:
                        return BLACK
                    if a < 1 and 9.6 < z < 10.8:
                        return "#F78FA7"
                    if a < 2 and z < 9.6:
                        return WHITE
                return D if a < 1 and z > 13.2 or a > 4 and int(z / BRICK) % 2 else F
            return None
        if 0 < y < 2 and 2 < a < (5 if z < 15.6 else 4):
            return F
    return _solid(12, 12, 14, f)


def _icecream(c):
    def f(x, y, z):
        r = math.hypot(x, y)
        if z < 9.6:
            return (("#D98A3A" if (int(x + 20) + int(y + 20) + int(z / BRICK)) % 3 else "#B96A24") if r < 1.1 + z * 0.33 else None)
        if _ball(x, y, z, 2.4, 1.6, 21, 1.4):
            return "#D9262C"
        for cz, rr, col in ((11.6, 4.7, c[0]), (16, 4, c[5])):
            if _ball(x, y, z, 0, 0, cz, rr, rr, rr * 0.86):
                n = math.sin(x * 5.1 + z * 3) * math.sin(y * 4.3 - z)
                return c[1] if n > 0.72 else c[3] if n < -0.76 else shade(col, -0.04) if col == WHITE else col
    return _solid(11, 11, 19, f)


def _cake(c):
    def f(x, y, z):
        r, a = math.hypot(x, y), math.atan2(y, x)
        if z < 1.2:
            return WHITE if r < 8.2 else None
        if z < 6:
            return (c[5] if z > 4.8 or z > 3.6 and math.sin(a * 9) > 0 else c[0]) if r < 6.8 else None
        if z < 10.8:
            return (c[5] if z > 9.6 or z > 8.4 and math.sin(a * 7) > 0 else c[1]) if r < 4.4 else None
        if z < 15.6:
            for q in range(5):
                b = TAU * q / 5 + 0.3
                if abs(x - 2.8 * math.cos(b)) < 0.55 and abs(y - 2.8 * math.sin(b)) < 0.55:
                    return "#FF8A1E" if z > 14.4 else c[2 + q % 2]
    return _solid(17, 17, 13, f)


def _flower(c):
    petal = next((q for q in c if q not in (LEAF, "#F4F3EE", c[4]) and luminance(q) < 0.6 and not (int(q[3:5], 16) > int(q[1:3], 16) and int(q[3:5], 16) > int(q[5:], 16))), "#FF4F9A")

    def f(x, y, z):
        if z < 4.8:
            return c[4] if math.hypot(x, y) < (3.2 if z > 3.6 else 2.7) else None
        Z = z - 16.2
        if 0 < y < 2 and math.hypot(x, Z) < 2.5:
            return "#F7C61A" if petal != "#F7C61A" else "#FF8A1E"
        if -1 < y < 1 and any(math.hypot(x - 4.3 * math.cos(q), Z - 4.3 * math.sin(q)) < 2.55 for q in (math.pi / 2 + TAU * k / 5 for k in range(5))):
            return petal if y > 0 else shade(petal, -0.15)
        if abs(x) < 1.1 and -1 < y < 1 and z < 14:
            return LEAF
        if -1 < y < 1 and (_ball(x, 0, z, 3, 0, 7.8, 2.8, 1, 1.3) or _ball(x, 0, z, -3, 0, 9, 2.8, 1, 1.3)):
            return GREENS[2]
    return _solid(16, 8, 20, f)


THINGS = {   # key: (name, what draws it, words)
    "heart": ("Heart", _heart, ["heart", "love", "valentine"]),
    "rocket": ("Rocket", _rocket, ["rocket", "space", "launch", "startup"]),
    "duck": ("Duck", _duck, ["duck", "yellow duck", "bath toy"]),
    "mushroom": ("Mushroom", _mushroom, ["mushroom", "toadstool", "forest"]),
    "tree": ("Tree", _tree, ["tree", "nature", "ecology"]),
    "house": ("House", _house, ["house", "home", "real estate"]),
    "cactus": ("Cactus", _cactus, ["cactus", "succulent", "plant pot"]),
    "robot": ("Robot", _robot, ["robot", "bot", "technology"]),
    "castle": ("Castle", _castle, ["castle", "fortress", "fairy tale"]),
    "whale": ("Whale", _whale, ["whale", "ocean animal", "sea"]),
    "cat": ("Cat", _cat, ["cat", "kitten", "pet"]),
    "icecream": ("Ice Cream", _icecream, ["ice cream", "dessert", "summer"]),
    "cake": ("Birthday Cake", _cake, ["birthday cake", "birthday", "party"]),
    "flower": ("Flower", _flower, ["flower", "flower pot", "spring"]),
}


def _around(vox, pad=2, even=True):
    x0, y0 = min(p[0] for p in vox) - pad, min(p[1] for p in vox) - pad
    x1, y1 = max(p[0] for p in vox) + 1 + pad, max(p[1] for p in vox) + 1 + pad
    return x0, y0, x1 + ((x1 - x0) % 2 if even else 0), y1 + ((y1 - y0) % 2 if even else 0)


def _known(table, old):
    """The things a design may choose from: all, or as many as there were when it was made."""
    return list(table) if params.get().word_set >= 7 else list(table)[:old]


def peek():
    """What a design may show, for the search (find.PEEK)."""
    return {k: " ".join([THINGS[k][0]] + THINGS[k][2]) for k in _known(THINGS, 14)}


def brick_models(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "classic", "pastel", "candy", "neon", "retro", "earth"))
    key = _pick("brk_what", params.subject(getattr(rng, "seed_no", 0), _known(THINGS, 14)))
    key = key if key in THINGS else "heart"
    cols = (cols * 6)[:6]
    if name == "Primary Color" and rng.random() < 0.5 and key not in ("heart", "mushroom"):             # not always red first
        k = rng.randrange(4)
        cols = cols[k:4] + cols[:k] + cols[4:]
    label, make, words = THINGS[key]
    vox = make(cols)
    plate = rng.choice(_apart([LEAF, STONE, cols[3], cols[2], WHITE], bg, 0.12))
    plate = plate if name in ("Primary Color", "Retro Seventies", "Earth Tone", "Forest Green", "Autumn", "Tropical", "Citrus") else rng.choice(_apart(cols[2:], bg, 0.12))
    b = Build(vox, rng, base=_around(vox), base_col=plate)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.82)
    _ground(doc, kit, b.base, bg, b)
    b.draw(kit, anim.t())
    title = f"{label} Built From {name} Toy Bricks on a Studded Baseplate, Isometric 3D Building Block {label}, Playful Construction Toy Illustration"
    return doc, _say("brick_models", f"Toy Brick {label}", title, [f"{label} Made of Toy Bricks", f"Building Block {label}", f"Isometric Brick {label}"], f"A {label.lower()} built brick by brick on a studded plate.",
                     words + ["isometric", "baseplate"], cols, bg)


# ------------------------------------------------------------------ town
def _tower(v, x, y, n, m, h, wall, trim, pane, kind):
    for k in range(h):
        for i in range(n):
            for j in range(m):
                if i not in (0, n - 1) and j not in (0, m - 1) and k < h - 1:
                    continue
                c = wall
                side = j == m - 1 and 0 < i < n - 1 or i == n - 1 and 0 < j < m - 1
                along = i if j == m - 1 else j
                if side and 0 < k < h - 1 and (kind == "bands" and k % 2 or kind == "grid" and along % 2 and k % 3 or kind == "strips" and along % 2):
                    c = pane
                if k == 0 or k == h - 1:
                    c = trim
                v[x + i, y + j, k] = c
    if kind == "strips":                                                      # something on the roof
        for i in range(1, 3):
            for j in range(1, 3):
                v[x + i, y + j, h] = trim


def _cottage(v, x, y, n, m, wall, roof, door):
    for k in range(3):
        for i in range(n):
            for j in range(m):
                c = wall
                if j == m - 1 and i == n // 2 and k < 2:
                    c = door
                elif j == m - 1 and i in (1, n - 2) and k == 1 or i == n - 1 and k == 1 and j % 2:
                    c = GLASS
                v[x + i, y + j, k] = c
    for k in range((m + 1) // 2):
        for i in range(n):
            for j in range(k, m - k):
                v[x + i, y + j, 3 + k] = roof if j in (k, m - 1 - k) or k == (m + 1) // 2 - 1 or 0 < i < n - 1 else wall


def _plant(v, rng, x, y, tone=GREENS, tall=None):
    h = tall or rng.choice([2, 2, 3])
    for k in range(h):
        v[x, y, k] = WOOD
    if rng.random() < 0.4:                                                    # a fir
        for k in range(3):
            for i in range(-1, 2):
                for j in range(-1, 2):
                    if k == 0 or abs(i) + abs(j) <= 2 - k:
                        v[x + i, y + j, h - 1 + k] = tone[2]
        return
    c = rng.choice(tone[:2])
    for k in range(3):
        for i in range(-1, 2):
            for j in range(-1, 2):
                if k < 2 or abs(i) + abs(j) < 2:
                    v[x + i, y + j, h + k - 1] = c


def brick_town(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "classic", "pastel", "candy", "retro", "ocean", "neon"))
    lot, road = 8, 4
    n = 3 if params.get().density >= 0.7 else 2
    size = n * lot + (n - 1) * road
    v = {}
    walls = [c for c in cols if luminance(c) > 0.05] or cols
    pane = GLASS if name not in ("Neon",) else "#FFE600"
    grass, tar = ("#3FA957", "#4A4E58") if name != "Pastel" else ("#A8DBA0", "#8C8FA3")
    spot = [(i, j) for i in range(n) for j in range(n)]
    park = set(rng.sample(spot, max(1, n - 1)))
    ground = {}
    for x in range(size):
        for y in range(size):
            a, b = x % (lot + road), y % (lot + road)
            inlot = a < lot and b < lot
            line = (a in (lot + 1,) and b < lot and b % 4 in (1, 2)) or (b in (lot + 1,) and a < lot and a % 4 in (1, 2))
            ground[x, y] = (grass if (x // (lot + road), y // (lot + road)) in park else "#C9CDD4") if inlot else WHITE if line else tar
    for i, j in spot:
        x, y = i * (lot + road), j * (lot + road)
        c = rng.choice(walls)
        rest = [q for q in cols if q != c] or cols
        if (i, j) in park:
            if rng.random() < 0.6:
                _cottage(v, x + 1, y + 1, 5, 4, c, rng.choice(rest), rng.choice(rest))
                for a, b in ((6, 6), (1, 6)):
                    _plant(v, rng, x + a, y + b)
            else:
                for a, b in ((1, 1), (5, 2), (2, 5), (6, 6)):
                    _plant(v, rng, x + a, y + b)
            continue
        back = 1.3 - 0.45 * (i + j) / max(1, 2 * n - 2)                       # high ones behind
        kind = rng.choice(["bands", "grid", "strips"])
        if rng.random() < 0.6:
            _tower(v, x + 1, y + 1, 6, 6, max(4, round(rng.uniform(6, 13) * back)), c, rng.choice(rest), pane, kind)
        else:
            _tower(v, x + 1, y + 1, 6, 3, max(4, round(rng.uniform(7, 14) * back)), c, rng.choice(rest), pane, kind)
            _tower(v, x + 1, y + 5, 6, 3, max(3, round(rng.uniform(3, 5) * back)), rng.choice(rest), c, pane, rng.choice(["bands", "grid"]))
    for q in range(n - 1):                                                    # cars
        at = q * (lot + road) + lot
        for along in range(n):
            if rng.random() < 0.8:
                c, p = rng.choice(cols), along * (lot + road) + rng.randrange(1, 4)
                flip = rng.random() < 0.5
                for a in range(4):
                    for b in range(2):
                        cell = (at + 2 + b, p + a) if flip else (p + a, at + 2 + b)
                        v[cell[0], cell[1], 0] = c
                        if a in (1, 2):
                            v[cell[0], cell[1], 1] = GLASS if a == 1 else shade(c, 0.25)
    b = Build(v, rng, base=(-1, -1, size + 1, size + 1), base_col=tar)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.9)
    _ground(doc, kit, b.base, bg, b, 2 * PLATE)
    kit.box(-1, -1, -PLATE * 2, size + 2, size + 2, PLATE, shade(grass, -0.1))
    b.base = None                                                             # laid by hand: roads and lots in plates of their own
    kit.box(-1, -1, -PLATE, size + 2, size + 2, PLATE, "#C9CDD4")
    lay = _merge(ground, rng, 0, [(4, 4), (2, 4), (4, 2), (2, 2), (1, 2), (2, 1), (1, 1)])
    t = anim.t()
    S = b.shadows(kit, t).on(0) if kit.real else []
    for x, y, dx, dy, c in lay:
        kit.box(x, y, -PLATE, dx, dy, PLATE, c, False, False)
        D = light.cut(S, x, y, x + dx, y + dy)
        if D:
            kit.put(light.path(D, lambda a, b_: kit.at(a, b_, 0)), light.dim(shade(c, 0.05)))
    if params.get().word_set >= 10:                                           # studs all over: streets, pavements and the rim, not only the lawns
        on = {(x + i, y + j) for q, (x, y, dx, dy, _c) in enumerate(b.rows.get(0, [])) if b.lift(0, q, t) == 0 for i in range(dx) for j in range(dy)}
        flat = {(x, y): ground.get((x, y), "#C9CDD4") for x in range(-1, size + 1) for y in range(-1, size + 1) if (x, y) not in on}
        for q in ((-1, -1, size + 1, 0), (-1, size, size + 1, size + 1), (-1, 0, 0, size), (size, 0, size + 1, size)):      # the shadow on the rim
            D = light.cut(S, *q)
            if D:
                kit.put(light.path(D, lambda a, b_: kit.at(a, b_, 0)), light.dim(shade("#C9CDD4", 0.05)))
        kit.fine = False                                                      # (they are small, and many)
    else:
        flat = {(x, y): c for (x, y), c in ground.items() if c == grass and (t is not None or (x, y, 0) not in v)}
    for (x, y), c in sorted(flat.items(), key=lambda q: q[0][0] + q[0][1]):
        kit.stud(x + 0.5, y + 0.5, 0, c, dark=bool(S and light.inside(S, x + 0.5, y + 0.5)))
    b.draw(kit, t)
    title = f"Isometric Toy Brick Town in {name} Colors, Building Block City With Houses, Towers, Trees and Cars, Playful Construction Toy Cityscape"
    return doc, _say("brick_town", "Toy Brick Town", title, [f"{name} Brick City", "Building Block Town", "Isometric Toy City"], "A little town of toy bricks with houses, towers, trees and cars.",
                     ["city", "town", "isometric", "buildings", "cityscape", "architecture", "cars", "urban"], cols, bg)


# ------------------------------------------------------------------ island
LANDS = {   # name: (sea deep, sea, beach, meadow, wood, rock, top)
    "Island": ("#1C62C4", "#2F8FE0", "#F2D58A", "#4DB85A", "#2F9147", "#8D929C", "#F6F5F0"),
    "Autumn": ("#1F4E79", "#3C7FA8", "#E8CC96", "#D98A3A", "#B5502B", "#7C6E66", "#F3E6CF"),
    "Desert": ("#12899A", "#3CC0C2", "#F6DDA0", "#EBB765", "#D98548", "#B4552F", "#8A3A28"),
    "Winter": ("#1B4C80", "#5FA9D6", "#C9DCE8", "#E9F1F5", "#CFE0E8", "#8595A6", "#FFFFFF"),
    "Volcano": ("#0E3B66", "#1F78A8", "#5A5560", "#3F8F4F", "#2A6B3C", "#3A353F", "#FF5A1F"),
    "Candy": ("#7A5CFF", "#9FB4FF", "#FFE3A8", "#FF9BC9", "#FF6FAE", "#B48CF2", "#FFF3F8"),
}


def brick_land(rng, W, H, pal=None):
    land = _pick("brk_land", rng.choice(list(LANDS)))
    land = land if land in LANDS else "Island"
    c = LANDS[land]
    dark = _pick("brk_back", "dark" if rng.random() < 0.25 else "light") == "dark"
    bg = rng.choice(["#101B3A", "#2A1440", "#0C2B33"] if dark else ["#FFE9C4", "#FBDDE0", "#DDF1F7", "#F6F1E6", "#FFD98A"])
    n = params.cells(26, 14, 40)
    high = rng.uniform(9, 14)
    ph = [(rng.uniform(0.18, 0.5), rng.uniform(0.18, 0.5), rng.uniform(0, TAU), rng.uniform(0.4, 1.0)) for _ in range(4)]
    peaks = [(rng.uniform(0.25, 0.6) * n, rng.uniform(0.25, 0.6) * n, rng.uniform(0.18, 0.34) * n, rng.uniform(0.7, 1.0)) for _ in range(rng.choice([1, 2, 2, 3]))]
    sea = 2
    tall = {}
    for x in range(n):
        for y in range(n):
            q = sum(h * math.exp(-((x - a) ** 2 + (y - b) ** 2) / (2 * r * r)) for a, b, r, h in peaks)
            q += 0.13 * sum(w * math.sin(x * a + y * b * s + p) for s, (a, b, p, w) in zip((1, -1, 1, -1), ph))
            edge = min(x, y, n - 1 - x, n - 1 - y) / (n * 0.2)
            tall[x, y] = max(0, int(round(q * min(1.0, 0.35 + 0.65 * edge) * high)))
    peak = max(tall.values())
    vox = {}
    for (x, y), h in tall.items():
        top = max(h, sea)
        for k in range(top + 1):
            f = k / peak
            if k <= sea and h <= sea:
                col = c[0] if h < sea - 1 else c[1]
            elif k <= sea + 1:
                col = c[2]
            else:
                col = c[3] if f < 0.42 else c[4] if f < 0.6 else c[5] if f < 0.84 else c[6]
            vox[x, y, k] = col
    if land == "Volcano":
        col = {p: q for p, q in vox.items()}
        for (x, y), h in tall.items():
            if h > peak * 0.45 and math.sin(x * 1.7 + math.sin(y)) > 0.86:
                col[x, y, max(h, sea)] = c[6]
        vox = col
    hz = PLATE * 1.25
    trees = {}
    for (x, y), h in sorted(tall.items()):                                    # little trees: a trunk and round tops, taller than a plate
        if sea + 2 <= h < peak * 0.6 and rng.random() < 0.07 * params.get().density and 0 < x < n - 1 and 0 < y < n - 1 and not any((x + i, y + j) in trees for i in range(-2, 3) for j in range(-2, 3)):
            trees[x, y] = h
    for (x, y), h in trees.items():
        k0, flat = h + 1, {"Winter": "#2F7D5B", "Candy": "#7A5CFF", "Autumn": "#D9262C", "Desert": "#2F9147"}.get(land, "#1F8A3E")
        for k in range(k0, k0 + 2):
            vox[x, y, k] = WOOD
        for k in range(k0 + 2, k0 + 6):
            r = 1 if k < k0 + 4 else 0
            for i in range(-r, r + 1):
                for j in range(-r, r + 1):
                    if k == k0 + 3 and abs(i) + abs(j) > 1:
                        continue
                    vox[x + i, y + j, k] = flat
    b = Build(vox, rng, hz=hz, base=(0, 0, n, n), base_col=c[0], solid=anim.t() is not None)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.88)
    _ground(doc, kit, (0, 0, n, n), bg, b)
    b.draw(kit, anim.t())
    what = {"Island": "Tropical Island", "Autumn": "Autumn Hills", "Desert": "Desert Oasis", "Winter": "Snowy Winter Mountains", "Volcano": "Volcano Island", "Candy": "Candy Colored Fantasy Island"}[land]
    title = f"{what} Built From Toy Bricks, Isometric 3D Landscape of Studded Plates With Sea, Hills and Trees, Building Block Terrain"
    return doc, _say("brick_land", f"Toy Brick {what}", title, [f"Toy Brick {what}", "Building Block Landscape", "Isometric Brick Terrain"], "A landscape of flat studded plates, from the sea up to the peaks.",
                     ["landscape", "island", "terrain", "isometric", "mountains", "nature", "trees", "map", land.lower()], list(c), bg)


# ------------------------------------------------------------------ waves
def _ramp_of(rng, cols):
    """A few of the colours, from dark to light, with steps between them."""
    L = sorted(rng.sample(cols, min(len(cols), rng.choice([3, 4, 5]))), key=luminance)
    if len(L) < 2:
        L = [shade(L[0], -0.4), L[0], shade(L[0], 0.4)]
    out = []
    for a, b in zip(L, L[1:]):
        out += [a, mix(a, b, 0.5)]
    return out + [L[-1]]


def _lit_column(kit, cell, u, v, z, lo, ro, c):
    """The light on one column of the field: what its neighbours throw on it, dark corners, bright edges, and its stud."""
    at, tc = kit.at, shade(c, 0.05)
    for back, x0, y0, x1, y1 in ((cell.get((u - 1, v)), 0, 0, 0.2, 1), (cell.get((u, v - 1)), 0, 0, 1, 0.2)):
        if back and back[0] > z + 0.05:
            kit.put(polygon([at(u + x0, v + y0, z), at(u + x1, v + y0, z), at(u + x1, v + y1, z), at(u + x0, v + y1, z)]), light.dim(tc, 0.14))
    if z - lo > 0.05:
        light.edge(kit, (u, v + 1, z), (u + 1, v + 1, z), shade(c, 0.38))
    if z - ro > 0.05:
        light.edge(kit, (u + 1, v + 1, z), (u + 1, v, z), shade(c, 0.20))
    for low, a, b, tone in ((lo, (u, v + 1), (u + 1, v + 1), -0.13), (ro, (u + 1, v + 1), (u + 1, v), -0.29)):
        if z - low > 0.3:
            kit.put(polygon([at(*a, low), at(*b, low), at(*b, low + 0.16), at(*a, low + 0.16)]), light.dim(shade(c, tone), 0.16))
    rings = []
    for i in range(0, 5):
        for j in range(0, 3):
            q = cell.get((u - i, v + j)) if i or j else None
            if q and q[0] - z > max(0.0, (i - 1) / light.D[0], (j - 1) / -light.D[1]) + 0.02:
                rings.append(light.swept(u - i, v + j, u - i + 1, v + j + 1, light.D, 0, q[0] - z))
    D = light.cut(light.join(rings), u, v, u + 1, v + 1) if rings else []
    if D:
        kit.put(light.path(D, lambda a, b: at(a, b, z)), light.dim(tc))
    kit.stud(u + 0.5, v + 0.5, z, shade(c, 0.03), dark=bool(D and light.inside(D, u + 0.5, v + 0.5)))


def brick_waves(rng, W, H, pal=None):
    if params.get().word_set >= 21 and params.get().brk_rise != "smooth":     # real bricks (the first ones were smooth columns)
        from .bricks8 import waves
        return waves(rng, W, H, pal)
    name, cols, bg = _colors(rng, pal)
    ramp = _ramp_of(rng, cols)
    kind = _pick("brk_wave", rng.choice(["swell", "swell", "ripple", "hills", "steps"]))
    cells = params.cells(22, 10, 44) * rng.choice([0.8, 1.0, 1.0, 1.25])
    s = max(W, H) / cells / 1.1
    s = max(s, min(W, H) / 34)
    high = rng.uniform(2.0, 3.6) * params.get().variation
    t = anim.t()
    run = 0.0 if t is None else TAU * t
    a, b, p, q = rng.uniform(0.22, 0.42), rng.uniform(-0.2, 0.32), rng.uniform(0, TAU), rng.uniform(0.15, 0.35)
    cu, cv = rng.uniform(-5, 5), rng.uniform(-5, 5)
    speed = [rng.choice([1, 1, 2]), rng.choice([-1, 1])]

    def lift(u, v):
        """-1 ... 1"""
        if kind == "ripple":
            r = math.hypot(u - cu, v - cv)
            return math.cos(r * (a + 0.25) - run * speed[0]) * (1 / (1 + r * 0.02))
        if kind == "hills":
            return 0.5 * (math.sin(u * a + p + run) + math.sin(v * (a + 0.05) - p + run * speed[1]))
        if kind == "steps":
            r = max(abs(u - cu), abs(v - cv))
            return math.cos(r * 0.42 - run * speed[0])
        return 0.68 * math.sin(u * a + v * b + p + run) + 0.32 * math.sin(v * q - u * 0.1 + p * 2 + run * speed[1])
    doc = Doc(W, H, ramp[0])
    kit = Kit(doc, s, W / 2, H / 2)
    step = PLATE if t is None else 0.0                                         # still: whole plates high; in videos they glide
    reach = int((W / iso.C30 + 2 * H) / s / 2) + int(high * 2) + 8
    cell = {}
    pad = high * 2 + 3
    for u in range(-reach, reach):
        for v in range(-reach, reach):
            x, y = kit.at(u + 0.5, v + 0.5, 0)
            if -s * 1.5 < x < W + s * 1.5 and -s * pad < y < H + s * pad:
                h = lift(u, v)
                z = h * high
                cell[u, v] = (round(z / step) * step if step else z, h)
    for (u, v), (z, h) in sorted(cell.items(), key=lambda q: (q[0][0] + q[0][1], q[0][0])):
        c = ramp[min(len(ramp) - 1, max(0, int((h + 1) / 2 * len(ramp))))]
        lo, ro = cell.get((u, v + 1), (z - 2, 0))[0], cell.get((u + 1, v), (z - 2, 0))[0]
        if kit.at(u, v, z + STUD_H)[1] - s > H:
            continue
        if z - lo > 0.01:
            kit.box(u, v, lo, 1, 1, z - lo, c, True, False, False, PLATE * 3)
        if z - ro > 0.01:
            kit.box(u, v, ro, 1, 1, z - ro, c, False, True, False, PLATE * 3)
        kit.box(u, v, z, 1, 1, 0, c, False, False, True)
        if kit.real:
            _lit_column(kit, cell, u, v, z, lo, ro, c)
        else:
            kit.stud(u + 0.5, v + 0.5, z, c)
    what = {"swell": "Rolling Waves", "ripple": "Round Ripples", "hills": "Soft Hills", "steps": "Stepped Pyramids"}.get(kind, "Rolling Waves")
    title = f"{name} Toy Brick Field in {what}, Isometric 3D Building Block Pattern With Round Studs, Playful Abstract Background"
    return doc, _say("brick_waves", "Field of Toy Bricks", title, [f"{name} Brick Waves", "Building Block Background", f"Toy Bricks in {what}"], "A page full of studded columns that stand in waves.",
                     ["waves", "isometric", "background", "abstract", "pattern", "columns", "steps", "gradient", what.lower()], ramp, doc.background)


# ------------------------------------------------------------------ mosaics from above
def _pictures(rng, cols):
    """{name: f(x, y, t) -> colour}; x and y in halves of the short side, from the middle, y down."""
    a, b, p = rng.uniform(1.5, 3), rng.uniform(2, 4), rng.uniform(0, TAU)
    many = rng.choice([5, 6, 7, 8])
    ring = cols * 2

    def band(q):
        return cols[int(math.floor(q)) % len(cols)]

    def sunset(x, y, t):
        sky = ["#2B1B5A", "#6A2A7E", "#B93A78", "#F0634F", "#FF9A3D", "#FFD05A"]
        if y > 0.32:                                                          # the sea, with the light of the sun on it
            lit = abs(x + 0.10 * math.sin(y * 34 + TAU * 2 * t)) < 0.30 - (y - 0.32) * 0.16 and int(y * 26 + 0.5) % 2
            return "#FFD98A" if lit else ["#173A6B", "#1C4C86", "#2560A0"][int(y * 9 + math.sin(x * 5 + TAU * t) * 0.8) % 3]
        if math.hypot(x, y - 0.12) < 0.46:
            return "#FFF1B8" if math.hypot(x, y - 0.12) < 0.34 else "#FFD84A"
        return sky[min(5, max(0, int((y + 1.0) / 1.32 * 6)))]

    def heart(x, y, t):
        k = 1 + 0.05 * math.sin(TAU * 2 * t)
        X, Y = x / 0.68 / k, -(y - 0.04) / 0.68 / k
        d = (X * X + Y * Y - 1) ** 3 - X * X * Y ** 3
        if d <= 0:
            return shade(cols[0], 0.5) if math.hypot(X + 0.55, Y - 0.55) < 0.2 else cols[0]
        return cols[-1] if d < 1.6 else band(math.hypot(x, y) * 5 - t * len(cols))

    def rainbow(x, y, t):
        r = math.hypot(x, y - 0.75)
        for cx, cy in ((-1.0, 0.62), (1.0, 0.62)):
            for ex, ey, q in ((0, 0, 0.26), (-0.24, 0.08, 0.19), (0.25, 0.07, 0.2)):
                if math.hypot(x - cx - ex, y - cy - ey) < q:
                    return WHITE
        k = (r - 0.55) / 0.11
        if 0 <= k < 6 and y < 0.72:
            return ["#8A4FD0", "#1C62C4", "#2AA64A", "#F7C61A", "#FF8A1E", "#D9262C"][int(k)]
        return "#58B7EA" if y > 0 else "#3FA3DF" if y > -0.5 else "#2E8BCB"

    def flower(x, y, t):
        r, q = math.hypot(x, y), math.atan2(y, x) + TAU * t / many
        if r < 0.22:
            return cols[1]
        if r < 0.62 + 0.24 * math.cos(many * q):
            return cols[0] if r > 0.42 + 0.14 * math.cos(many * q) else shade(cols[0], 0.35)
        return cols[2]

    def swirl(x, y, t):
        r, q = math.hypot(x, y), math.atan2(y, x)
        return band(len(cols) * (q / TAU + r * 0.9 - t) + 50 * len(cols))

    def waves(x, y, t):
        return band((y + 0.22 * math.sin(x * a + p + TAU * t)) * b * 1.6 + 60)

    def rings(x, y, t):
        X, Y = (x + 9) % 1.0 - 0.5, (y + 9) % 1.0 - 0.5
        k = int(x + 9) + int(y + 9)
        return ring[(k + int(math.hypot(X, Y) * 7.5 - t * len(cols) + 40 * len(cols))) % len(cols)]

    def smile(x, y, t):
        r = math.hypot(x, y)
        if r < 0.82:
            if math.hypot((abs(x) - 0.28) / 0.09, (y + 0.2) / 0.17) < 1 or 0.40 < math.hypot(x, y - 0.02) < 0.54 and y > 0.14:
                return BLACK
            return "#F7C61A"
        return band((math.atan2(y, x) / TAU + 1 + t / 6) * 12) if len(cols) > 1 else cols[0]

    def mountains(x, y, t):
        for k, (base, amp, col) in enumerate(((0.62, 0.22, "#1F4D3A"), (0.36, 0.42, "#2F7D5B"), (0.08, 0.62, "#6C7FA6"))):
            z = base - amp * (1 - abs(((x * (1.0 + 0.25 * k) + p * (k + 1)) % 1.3) / 0.65 - 1)) * 1.1
            if y > z:
                return "#FFFFFF" if k == 2 and y < z + 0.16 and base - z > 0.25 else col
        if math.hypot(x - 0.45, y + 0.55) < 0.24:
            return "#FFE27A"
        return ["#9AD7F0", "#BDE7F2", "#FCE3C4"][min(2, max(0, int((y + 1) * 1.8)))]

    return {"sunset": sunset, "heart": heart, "rainbow": rainbow, "flower": flower, "swirl": swirl, "waves": waves, "rings": rings, "smile": smile, "mountains": mountains}


PICTURES = {"sunset": ("Sunset Over the Sea", ["sunset", "sea", "sun", "summer"]), "heart": ("Heart", ["heart", "love", "valentine"]), "rainbow": ("Rainbow and Clouds", ["rainbow", "clouds", "sky"]),
            "flower": ("Flower", ["flower", "bloom", "spring"]), "swirl": ("Swirl", ["swirl", "spiral", "hypnotic"]), "waves": ("Waves", ["waves", "stripes", "retro"]), "rings": ("Rings", ["rings", "circles", "geometric"]),
            "smile": ("Smiling Face", ["smile", "happy face", "smiley"]), "mountains": ("Mountains", ["mountains", "landscape", "nature"])}


def brick_mosaic(rng, W, H, pal=None):
    name, cols, _bg = _colors(rng, pal)
    rng.shuffle(cols)
    pics = _pictures(rng, cols)
    key = _pick("brk_picture", rng.choice(list(PICTURES)))
    key = key if key in pics else "sunset"
    f = pics[key]
    m = min(W, H)
    n = params.cells(rng.choice([26, 32, 32, 40]), 14, 64)
    s = m / n
    nx, ny = math.ceil(W / s / 2) * 2, math.ceil(H / s / 2) * 2
    ox, oy = (W - nx * s) / 2, (H - ny * s) / 2
    t = anim.t() or 0.0
    grid = {(i, j): f((ox + (i + 0.5) * s - W / 2) / (m / 2), (oy + (j + 0.5) * s - H / 2) / (m / 2), t) for i in range(nx) for j in range(ny)}
    doc = Doc(W, H, BLACK)
    doc.layer("Plates")
    doc.layer("Studs")
    rim = max(0.6, s * 0.024) * params.get().stroke
    for x, y, dx, dy, c in _merge(grid, rng, 0, [(4, 4), (2, 4), (4, 2), (2, 2), (1, 2), (2, 1), (1, 1)]) if anim.t() is None else [(x, y, 1, 1, c) for (x, y), c in sorted(grid.items())]:
        doc.add("Plates", Shape(rect(ox + x * s, oy + y * s, dx * s, dy * s), fill=c, stroke=joint(c), width=rim, join="miter"))
        if light.real():
            light.plate_above(doc.layer("Plates").append, ox + x * s, oy + y * s, dx * s, dy * s, s, c)
    r = s * 0.31
    shine = {c: (shade(c, -0.26), shade(c, 0.10), shade(c, 0.42)) for c in set(grid.values())}
    for (i, j), c in sorted(grid.items()):
        cx, cy = ox + (i + 0.5) * s, oy + (j + 0.5) * s
        if light.real():
            light.stud_above(doc.layer("Studs").append, cx, cy, s, c, len(grid) < 3000)
            continue
        low, top, lit = shine[c]
        doc.add("Studs", Shape(circle(cx + s * 0.055, cy + s * 0.075, r * 1.03), fill=low))
        doc.add("Studs", Shape(circle(cx, cy, r), fill=top))
        q = [(cx + math.cos(g) * r * 0.80, cy + math.sin(g) * r * 0.80) for g in (3.3, 3.75, 4.2, 4.65)]
        doc.add("Studs", Shape(Path().M(*q[0]).C(*_ctrl(q)), stroke=lit, width=s * 0.05))
    label, words = PICTURES[key]
    title = f"{label} Mosaic Made of Toy Brick Studs, {name + ' ' if key in ('heart', 'flower', 'swirl', 'waves', 'rings', 'smile') else ''}Building Block Pixel Art Seen From Above, Playful Studded Background"
    return doc, _say("brick_mosaic", f"Toy Brick {label} Mosaic", title, [f"{label} Stud Mosaic", f"Building Block {label} Pixel Art", f"Toy Brick {label} Picture"], "A picture laid from the round studs of toy bricks.",
                     words + ["mosaic", "pixel art", "background", "dots"], list(shine)[:8], doc.background)


def _ctrl(q):
    """One curve through four points of a short arc."""
    p0, p1, p2, p3 = q
    c1 = tuple((-5 * a + 18 * b - 9 * c + 2 * d) / 6 for a, b, c, d in zip(p0, p1, p2, p3))
    c2 = tuple((2 * a - 9 * b + 18 * c - 5 * d) / 6 for a, b, c, d in zip(p0, p1, p2, p3))
    return (*c1, *c2, *p3)


# ------------------------------------------------------------------ letters
WORDS = ["PLAY", "BUILD", "HELLO", "FUN", "WOW", "CREATE", "TOYS", "DREAM", "HAPPY", "IDEAS", "MAKE", "SMILE", "PARTY", "TEAM", "START", "LETS PLAY", "GOOD VIBES", "HAPPY DAYS", "PLAY TIME", "DREAM BIG", "BUILD IT"]


def brick_letters(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "classic", "candy", "pastel", "neon", "retro"))
    typed = "".join(q for q in params.typed() if q in pixelfont.G and q not in ".:-")[:24].strip()
    word = typed or rng.choice(WORDS)
    lines = word.split()
    if len(lines) > 3:                                                        # three lines at most, about as long as one another
        want, out = len(word) / 3, [""]
        for q in lines:
            if len(out) < 3 and out[-1] and len(out[-1]) + len(q) > want + 1:
                out.append("")
            out[-1] = (out[-1] + " " + q).strip()
        lines = out
    wall = rng.choice(_apart([WHITE, WHITE, BLACK, *cols], bg, 0.14))
    use = _apart(cols, wall, 0.25)
    if len(use) < 2:
        use = [BLACK if luminance(wall) > 0.3 else WHITE]
    rng.shuffle(use)
    how = rng.choice(["each", "each", "line"])
    wide, tall = max(len(q) * 6 - 1 for q in lines) + 4, len(lines) * 8 + 2
    vox, k = {(x, y, z): wall for x in range(wide) for y in (0, 1) for z in range(tall)}, 0
    for i, line in enumerate(lines):
        x0, low = (wide - (len(line) * 6 - 1)) // 2, (len(lines) - 1 - i) * 8 + 2
        for q in line:
            for r, row in enumerate(pixelfont.G[q]):
                for c, on in enumerate(row):
                    if on == "1":
                        vox[x0 + c, 2, low + 6 - r] = use[(k if how == "each" else i) % len(use)]
            x0, k = x0 + 6, k + (q != " ")
    plate = rng.choice([c for c in _apart(cols + [LEAF, STONE], bg, 0.12) if c != wall] or [STONE])
    b = Build(vox, rng, base=(-2, -3, wide + 2, 6), base_col=plate)
    doc = Doc(W, H, bg)
    kit = b.kit(doc, W, H, 0.88)
    _ground(doc, kit, b.base, bg, b)
    b.draw(kit, anim.t())
    nice = word.title()
    title = f"{nice} in Letters Built From {name} Toy Bricks, Isometric 3D Building Block Typography on a Studded Brick Wall, Playful Lettering"
    return doc, _say("brick_letters", f"Toy Brick Letters {nice}", title, [f"{nice} Toy Brick Letters", "Building Block Typography", "3D Brick Lettering"], f"The word {nice} built from toy bricks.",
                     ["lettering", "typography", "word", "letters", "isometric", "alphabet", *[q.lower() for q in lines]], cols, bg)


# ------------------------------------------------------------------ loose bricks
def brick_rain(rng, W, H, pal=None):
    if params.get().word_set >= 21:                                           # in many layers
        from .bricks8 import rain
        return rain(rng, W, H, pal)
    name, cols, bg = _colors(rng, pal)
    use = _apart(cols, bg, 0.12)
    n = params.count(rng.choice([34, 46, 64]), 6, 200)
    s0 = math.sqrt(W * H / n) / 4.4 * params.get().scale
    doc = Doc(W, H, bg)
    t = anim.t()
    edge = s0 * 3.5
    tall, wide = H + 2 * edge, W + 2 * edge                                   # what falls out below comes in again above
    L = []
    for _ in range(int(n * tall * wide / (W * H))):                           # each where it is farthest from the others (up and down they meet again)
        a, b = rng.choice([(2, 4), (4, 2), (2, 4), (4, 2), (2, 2), (2, 3), (3, 2), (1, 2), (2, 1), (1, 4), (4, 1), (1, 1)])
        q = rng.uniform(0.62, 1.3)
        r = (a + b) * 0.33 * q
        best = max(((rng.uniform(0, wide), rng.uniform(0, tall)) for _k in range(24)), default=None,
                   key=lambda p: min((math.hypot(p[0] - x, min(abs(p[1] - y), tall - abs(p[1] - y))) / s0 - r - rr for x, y, _a, _b, _h, _c, _q, rr in L), default=0))
        L.append((*best, a, b, rng.choice([BRICK, BRICK, BRICK, PLATE]), rng.choice(use), q, r))
    for x, y, a, b, h, c, q, _r in sorted(L, key=lambda it: it[6]):
        y = (y + (t or 0.0) * tall * (2 if q > 1.05 else 1)) % tall             # near ones fall faster
        s = s0 * q
        px, py = iso.P(a / 2, b / 2, h / 2)
        kit = Kit(doc, s, x - edge - px * s, y - edge - py * s)
        kit.box(0, 0, 0, a, b, h, c)
        for u in range(a):
            for v in range(b):
                kit.stud(u + 0.5, v + 0.5, h, c)
    title = f"Falling {name} Toy Bricks in Many Sizes, Loose 3D Building Blocks With Round Studs, Playful Isometric Kids Background"
    return doc, _say("brick_rain", "Falling Toy Bricks", title, [f"{name} Loose Bricks", "Falling Building Blocks", "Scattered Toy Bricks"], "Loose toy bricks of all sizes in the air.",
                     ["falling", "scattered", "isometric", "background", "confetti", "childhood", "playroom", "kindergarten"], cols, bg)


STYLES = {"brick_models": "Things built from toy bricks", "brick_town": "Toy brick town", "brick_land": "Toy brick landscapes", "brick_waves": "Toy brick field in waves", "brick_mosaic": "Toy brick mosaic pictures",
          "brick_letters": "Toy brick letters (type a word)", "brick_rain": "Falling toy bricks"}
GENERATORS = {k: globals()[k] for k in STYLES}

# what can be chosen for them on the Create page: (styles, [(setting, what it is called, {value: name})])
_ANY = {"auto": "Random"}
_COLORS = ("brk_colors", "Bricks", {**_ANY, "classic": "Classic bright", "pastel": "Pastel", "candy": "Candy", "neon": "Neon", "ocean": "Ocean", "earth": "Earth", "retro": "Seventies", "mono": "Black and white", **{k: SETS[k][0] for k in NEWER + LATEST}})
_TONE = ("brk_tone", "Background color", {**_ANY, **{k: v[0] for k, v in TONES.items()}})
PAINTS = {"height": "By height", "foam": "White tops, like foam", "courses": "Every layer another color", "confetti": "Every brick another color", "fade": "Fades across the page", "land": "Sea, beach, grass, snow", "lava": "Hot lava below", "night": "Glowing tops"}
EXTRAS = {"none": "Nothing", "bricks": "Loose bricks above them", "balls": "Balls that ride on them", "clay": "Clay blobs that ride on them", "mixed": "A mix"}
HIGHS = {"low": "Low", "medium": "Medium", "high": "High"}
_FINISH = ("brk_finish", "Finish", {"auto": "Like real plastic", "flat": "Clean and flat"})
_BACK = ("brk_back", "Background", {**_ANY, "light": "Light", "dark": "Dark"})
OPTIONS = (
    (("brick_models",), [("brk_what", "What is built", {**_ANY, **{k: v[0] for k, v in THINGS.items()}}), _COLORS, _BACK]),
    (("brick_town", "brick_letters"), [_COLORS, _BACK]),
    (("brick_rain",), [("brk_layers", "Depth", {**_ANY, "few": "3 layers", "some": "5 layers", "many": "8 layers"}), ("brk_film", "Movement (video)", {**_ANY, "hand": "Stop motion, moved by hand", "twos": "Stop motion, finer steps", "smooth": "Smooth"}), ("brk_fall", "What falls", {**_ANY, "bricks": "Bricks", "shapes": "Hearts, stars, planets", "mixed": "Bricks and shapes"}), _COLORS, _BACK, _TONE]),
    (("brick_land",), [("brk_land", "Land", {**_ANY, "Island": "Green island", "Autumn": "Autumn", "Desert": "Desert", "Winter": "Winter", "Volcano": "Volcano", "Candy": "Candy"}), _BACK]),
    (("brick_waves",), [("brk_wave", "They stand in", {**_ANY, "swell": "Waves", "ripple": "Ripples", "hills": "Hills", "steps": "Pyramids", "spiral": "A whirl", "zigzag": "Zigzag", "drops": "Drops that cross", "bars": "Equalizer", "canyon": "Terraces", "heart": "Hearts that spread", "star": "Stars that spread", "weave": "Woven bumps"}),
                        ("brk_rise", "Built from", {**_ANY, "bricks": "Real bricks", "plates": "Flat plates (finer steps)", "towers": "Towers of bricks", "smooth": "Smooth columns (as before)"}),
                        ("brk_paint", "Colored", {**_ANY, **PAINTS}), ("brk_high", "How high", {**_ANY, **HIGHS}), ("brk_extra", "On the waves", {**_ANY, **EXTRAS}),
                        ("brk_film", "Movement (video)", {**_ANY, "hand": "Stop motion, moved by hand", "twos": "Stop motion, finer steps", "smooth": "Smooth"}), _COLORS]),
    (("brick_mosaic",), [("brk_picture", "Picture", {**_ANY, **{k: v[0] for k, v in PICTURES.items()}}), _COLORS]),
)
OPTIONS = tuple((styles, [*rows, _FINISH]) for styles, rows in OPTIONS)
