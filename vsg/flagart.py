"""More ways with flags (own designs), on top of vsg/flags and the cloth of vsg/flagcam:
  flag_half    - at half mast
  flag_crossed - two flags on crossed staffs
  flag_merge   - two flags run into one
  flag_old     - historic flags in the wind
  flag_dither  - a waving flag in a pixel dither
  flag_cmyk    - a waving flag printed in four halftone inks
  flag_brutal  - brutalist posters with a dithered flag"""
import math
from fractions import Fraction

import numpy as np

from . import clipshape, flagcam, flags
from .core import Doc, Path, Shape, mix, polygon, rect, circle
from .flagcam import U
from .flags import (_colours, _country_tags, _info, _is_state, _name, _pick_fx, _state_tags, _wave_shapes, chosen, flag_shapes, info, ratio, sub_word)

TAU = math.tau


def _tags(code):
    return _state_tags(code) if _is_state(code) else _country_tags(code)


def _kind(code):
    return f"{sub_word(code)} Flag" if _is_state(code) else "Flag"


# ---------------------------------------------------------------- half mast
def flag_half(rng, W, H, pal=None, code=None):
    from . import params
    code = code or ("US" if not chosen() and rng.random() < 0.55 else _pick_fx(rng))
    n, k = _name(code), _kind(code)
    light = params.get().flag_sky or rng.choice(["overcast", "overcast", "twilight", "sunset", "sunset", "golden", "day", "storm"])
    doc = flagcam.half(rng, W, H, flag_shapes(code, 0, 0, U), ratio(code), light)
    us = code == "US" or code.startswith("US-")
    sky = {"overcast": "Gray Sky", "twilight": "Twilight Sky", "sunset": "Sunset Sky", "golden": "Golden Hour Sky", "day": "Clear Blue Sky", "storm": "Dark Stormy Sky", "night": "Night Sky"}[light]
    who = "American" if code == "US" else n
    ends = ["Memorial Day Remembrance", "Patriot Day September 11 Tribute", "Honoring The Fallen", "National Mourning"] if us else ["National Day Of Mourning", "Remembrance And Tribute", "State Of Mourning"]
    title = rng.choice([f"{who} {k} At Half Mast Against A {sky}, {rng.choice(ends)}", f"{who} {k} Flying At Half Staff, {rng.choice(ends)}, {sky} Background"])
    tags = _tags(code) + ["half mast", "half staff", "mourning", "remembrance", "tribute", "memorial", "grief", "loss", "honor", "flagpole", "lowered flag"]
    if us:
        tags += ["memorial day", "patriot day", "september 11", "9 11", "never forget", "veterans", "fallen heroes"]
    inf = _info("flag_half", f"{n} flag at half mast", ["flag at half mast", "mourning"], tags, _colours(code), title, [f"{who} Flag At Half Mast", f"{n} Flag Half Staff"],
                f"The flag of {n} lowered to half mast.", key="background", bg=doc.background)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- two flags
ONE_WAY = {"SA", "IQ", "IR", "AF", "BR", "SV", "NI", "DO", "HT", "BN", "PY", "ET"}        # writing on them: never shown from behind


HOLY = {"SA", "AF", "IQ", "IR", "BN"}                                         # holy words on them: never cut or broken up


def _two(rng, ok=lambda c: True, ban=()):
    """Two countries: those picked under Customize, else neighbours, partners and rivals, or any two."""
    mine = [c for c in chosen()]
    if len(mine) >= 2:
        a, b = rng.sample(mine, 2)
    elif rng.random() < 0.6 and not mine:
        a, b = rng.choice(flags.PAIRS)
    else:
        a = mine[0] if mine else _pick_fx(rng)
        b = a
        while flags.group_of(b) != flags.group_of(a) or b == a:
            b = rng.choice(flags.state_codes(flags.group_of(a))) if flags.group_of(a) else rng.choice(flags.POPULAR + flags.codes())
    if rng.random() < 0.5:
        a, b = b, a
    if not mine and (a in ban or b in ban or set(_main(flag_shapes(a, 0, 0, U), 2)) == set(_main(flag_shapes(b, 0, 0, U), 2))):
        return _two(rng, ok, ban)                                                  # they would look alike
    return (a, b) if ok(a) else (b, a)


def _pair_info(style, a, b, motif, title, shorts, desc, extra, bg="#FFFFFF", key="object"):
    na, nb = _name(a), _name(b)
    tags = [f"{na.lower()} flag", f"{nb.lower()} flag", na.lower(), nb.lower(), f"{na.lower()} {nb.lower()}", "two flags", "friendship", "bilateral relations", "diplomacy", "partnership", "international relations",
            "alliance", "cooperation"] + extra
    return _info(style, f"{na} and {nb} flags", ["two flags", motif], tags, _colours(a)[:2] + _colours(b)[:2], title, shorts, desc, key=key, bg=bg)


def flag_crossed(rng, W, H, pal=None):
    """Two flags on staffs that cross at the foot. The left one is seen from behind, as it really is when it flies that way."""
    a, b = _two(rng, lambda c: c not in ONE_WAY)
    na, nb = _name(a), _name(b)
    v = rng.uniform
    bg = rng.choice(["#FFFFFF"] * 4 + ["#F3EFE6", "#E9EEF5", "#14213D"])
    doc = Doc(W, H, bg)
    th = math.radians(v(22, 32))
    wood = rng.choice([("#5E3C1C", "#A8743A", "#E0B273", "#8A5A2A"), ("#8D6A16", "#DDB23A", "#FFF0B0", "#A87E1C"), ("#6D747E", "#C3C9D2", "#FFFFFF", "#8E96A2")])
    parts, phase, waves = [], v(0, TAU), v(1.05, 1.5)
    for side, code in ((-1, a), (1, b)):
        r = ratio(code)
        w = 1.0 if r > 0.45 else 1.12
        h = w * r
        L, foot, t = 1.36, 0.15, 0.021                                       # the staff: length, foot beside the middle, half its width

        def place(x, y, side=side, L=L):
            y -= L
            return side * (x * math.cos(th) - y * math.sin(th) - foot), x * math.sin(th) + y * math.cos(th)
        F = [Shape(s.path, s.fill, s.stroke, s.width, evenodd=s.evenodd, cap=s.cap, join=s.join) for s in flag_shapes(code, 0, 0, w * 1000)]
        F = clipshape.clip(F, rect(0, 0, w * 1000, h * 1000))
        cloth = _wave_shapes(F, 0, 0, w * 1000, h * 1000, 0.055, waves, phase + (0.5 if side > 0 else 0), True, size=0.42)
        y0 = 0.07
        S = []
        for s in cloth:
            S.append((s.path.map(lambda x, y: place(t + 0.004 + x / 1000, y0 + y / 1000)), s.fill, s.evenodd))
        pole = []
        for i in range(9):
            q = i / 8
            c = mix(wood[min(2, int(q * 3))], wood[min(3, int(q * 3) + 1)], q * 3 - min(2, int(q * 3)))
            pole.append((polygon([place(-t + 2 * t * i / 9 - (0.002 if i else 0), -0.02), place(t, -0.02), place(t, L), place(-t + 2 * t * i / 9 - (0.002 if i else 0), L)]), c, False))
        for i in range(10):                                                   # the finial: a gold spear
            q = 1 - i / 10
            c = mix("#8A5A0E", "#FFE9A0", i / 9)
            pole.append((polygon([place(-0.012 * i / 10 + 0.045 * q * k, -0.03 + yy) for k, yy in ((0, -0.15 * (0.4 + 0.6 * q)), (0.75, -0.05), (0.45, 0.0), (-0.45, 0.0), (-0.75, -0.05))]), c, False))
        for i in range(5):
            q = 1 - i / 6
            pole.append((polygon([place(kx * 0.034 * q, -0.022 + ky * 0.013 * q) for kx, ky in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), mix("#8A5A0E", "#FFE9A0", i / 4), False))
        ring = [polygon([place(-0.028, y0 + yy), place(t + 0.05, y0 + yy), place(t + 0.05, y0 + yy + 0.02), place(-0.028, y0 + yy + 0.02)]) for yy in (h * 0.05, h * 0.95 - 0.02)]
        parts.append(S + pole + [(p, mix(wood[0], "#000000", 0.25), False) for p in ring])
    pts = [p for S in parts for path, _c, _e in S for p in (path.bbox()[:2], path.bbox()[2:])]
    x0, x1, y0_, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    k = min(W * 0.88 / (x1 - x0), H * 0.88 / (y1 - y0_))
    dx, dy = W / 2 - (x0 + x1) / 2 * k, H / 2 - (y0_ + y1) / 2 * k
    for S in parts:
        for path, c, eo in S:
            doc.add("Flags", Shape(path.map(lambda x, y: (x * k + dx, y * k + dy)), fill=c, evenodd=eo))
    cx, cy = dx, dy + (-0.15 / math.tan(th)) * k                              # a knot where they cross
    for i in range(8):
        doc.add("Flags", Shape(circle(cx - 0.012 * k * i / 8, cy - 0.014 * k * i / 8, 0.052 * k * (1 - i / 9)), fill=mix("#8A5A0E", "#FFE9A0", i / 7)))
    ground = "Isolated On White" if bg == "#FFFFFF" else "Vector Illustration"
    title = rng.choice([f"{na} And {nb} Crossed Flags On Poles, Friendship And Diplomacy Symbol {ground}", f"Crossed Flags Of {na} And {nb}, International Partnership Emblem {ground}"])
    return doc, _pair_info("flag_crossed", a, b, "crossed flags", title, [f"{na} {nb} Crossed Flags", f"{na} And {nb} Friendship"], f"The flags of {na} and {nb} on crossed staffs.",
                           ["crossed flags", "crossed", "friendship pin", "emblem", "summit", "trade", "match"], bg)


def _cover(code, r, side):
    """The flag large enough to fill a field U wide and r * U high, held at the left or the right."""
    f = ratio(code)
    w = max(U, r * U / f)
    return flag_shapes(code, 0 if side == "left" else U - w, (r * U - w * f) / 2, w)


def _merged(rng, a, b, r, how):
    """Shapes of a field U wide that is a on the left and b on the right."""
    import pyclipper as pc
    v, h = rng.uniform, r * U
    lean = rng.choice([-1, 1]) * v(0.16, 0.3) * U
    page = rect(0, 0, U, h)
    B = clipshape.clip(_cover(b, r, "right"), page)
    A = clipshape.clip(_cover(a, r, "left"), page)
    at = lambda t: U / 2 + lean * (0.5 - t)
    edge = None
    if how == "diagonal":
        L = [(at(-0.1), -0.1 * h), (at(1.1), 1.1 * h)]
        edge = U * 0.012
    elif how == "wave":
        p, q = v(0, TAU), v(0.05, 0.08) * U
        L = [(at(t) + q * math.sin(TAU * t * 1.15 + p), t * h) for t in (i / 60 * 1.2 - 0.1 for i in range(61))]
        edge = U * 0.012
    elif how == "crack":
        n, L = rng.randrange(6, 9), []
        for i in range(n + 1):
            t = i / n * 1.2 - 0.1
            L.append((at(t) + (1 if i % 2 else -1) * v(0.03, 0.075) * U, t * h + (v(-0.02, 0.02) * h if 0 < i < n else 0)))
        edge = U * 0.011
    elif how == "torn":
        L, y, off = [], -0.1 * h, 0.0
        while y < 1.1 * h:
            off = off * 0.72 + v(-1, 1) * 0.013 * U
            L.append((at(y / h) + off + v(-1, 1) * 0.0035 * U, y))
            y += v(0.004, 0.012) * U
        edge = 0
    if how == "pixels":
        n = rng.choice([30, 38, 46])
        s = U / n
        m = math.ceil(h / s)
        lo, hi = v(0.22, 0.32), v(0.68, 0.78)
        cells = []
        for j in range(m):
            for i in range(n):
                q = min(1.0, ((i + 0.5) / n - lo) / (hi - lo))
                if q <= 0 or rng.random() > q * q * (3 - 2 * q):
                    e = 0.4
                    cells.append([(int((i * s - e) * 100), int((j * s - e) * 100)), (int(((i + 1) * s + e) * 100), int((j * s - e) * 100)), (int(((i + 1) * s + e) * 100), int(((j + 1) * s + e) * 100)), (int((i * s - e) * 100), int(((j + 1) * s + e) * 100))])
        c = pc.Pyclipper()
        c.AddPaths(cells, pc.PT_SUBJECT, True)
        from .outline import _to_path
        zone = _to_path(c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO))
        return B + clipshape.clip(A, zone)
    left = lambda d: polygon([(-U * 0.1, -0.1 * h)] + [(x + d, y) for x, y in L] + [(-U * 0.1, 1.1 * h)])
    if how == "torn":                                                         # the white core of the paper shows along the tear
        far = [(x + U * v(0.008, 0.03), y) for x, y in L]
        dark = polygon([(-U * 0.1, -0.1 * h)] + [(x + U * 0.012, y + U * 0.008) for x, y in far] + [(-U * 0.1, 1.1 * h)])
        return B + clipshape.clip([Shape(dark, fill="#2A2E38"), Shape(polygon([(-U * 0.1, -0.1 * h)] + far + [(-U * 0.1, 1.1 * h)]), fill="#F7F4EC")], page) + clipshape.clip(A, left(0))
    out = B
    if edge and rng.random() < 0.8:
        out = out + clipshape.clip([Shape(left(edge), fill="#FFFFFF")], page)
    return out + clipshape.clip(A, left(-edge if edge else 0))


def flag_merge(rng, W, H, pal=None):
    a, b = _two(rng, ban=HOLY)
    na, nb = _name(a), _name(b)
    how = rng.choice(["diagonal", "wave", "crack", "torn", "pixels", "pixels"] if not {a, b} & HOLY else ["diagonal", "wave"])
    look = rng.choice(["silk", "silk", "flat", "sky"]) if how != "torn" else "flat"
    if look == "flat":
        r = H / W
        doc = Doc(W, H, "#FFFFFF")
        k = W / U
        for s in _merged(rng, a, b, r, how):
            doc.add("Flags", Shape(s.path.map(lambda x, y: (x * k, y * k)), fill=s.fill, evenodd=s.evenodd))
    else:
        r = 0.62
        S = _merged(rng, a, b, r, how)
        if look == "silk":
            doc, _h = flagcam.closeup(rng, W, H, S, r, _colours(a)[0])
        else:
            doc, _c, _h = flagcam.sky(rng, W, H, [(S, r)], rng.choice(["day", "sunset", "twilight"]), "whole")
    word = {"diagonal": "Split Diagonally", "wave": "Joined In A Wave", "crack": "Divided By A Crack", "torn": "Torn Paper Effect", "pixels": "Dissolving Into Each Other In Pixels"}[how]
    rel = {"crack": "Conflict, Tariff And Trade War Concept", "torn": "Conflict And Negotiation Concept"}.get(how, "Friendship And Diplomacy Concept")
    title = rng.choice([f"{na} And {nb} Flags Merged Into One, {word}, {rel}", f"{na} Vs {nb} Flag Background, {word}, {rel}"])
    inf = _pair_info("flag_merge", a, b, "merged flags", title, [f"{na} {nb} Merged Flags", f"{na} Vs {nb} Flags"], f"The flags of {na} and {nb} run into one.",
                     ["merged flags", "half and half", "versus", "vs", "split", "politics", "trade", "news", "background"] + (["trade war", "tariff", "conflict", "crisis"] if how in ("crack", "torn") else ["unity", "agreement"])
                     + (["pixel", "dissolve"] if how == "pixels" else []), doc.background, "background")
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- historic flags on cloth
def _star(cx, cy, r, a=0.0, q=0.382):
    return polygon([(cx + r * (1 if i % 2 == 0 else q) * math.sin(a + math.pi * i / 5), cy - r * (1 if i % 2 == 0 else q) * math.cos(a + math.pi * i / 5)) for i in range(10)])


def _bars(cols, h, at=None):
    at = at or [i / len(cols) for i in range(len(cols) + 1)]
    return [Shape(rect(0, h * at[i], 1000, h * (1 - at[i])), fill=c) for i, c in enumerate(cols)]


SOVIET = [('#FFD700', 0, 'M 159.7 51.2 L 137.2 51.2 L 155.3 64.5 L 148.5 85.8 L 166.7 72.7 L 184.8 85.8 L 178 64.5 L 196.2 51.2 L 173.7 51.2 L 166.7 29.7 L 159.7 51.2 Z M 166.7 43 L 170.7 55.3 L 183.5 55.3 L 173.2 62.8 L 177.1 75.1 L 166.7 67.5 L 156.2 75.1 L 160.2 62.8 L 149.8 55.3 L 162.7 55.3 L 166.7 43 Z'),
          ('#FFD700', 1, 'M 138.8 115.5 L 110.5 142.5 L 125.6 157.6 L 138.6 144.5 C 164.1 170.3 183.8 190.4 208.4 215.3 C 215.2 222.4 227 212.8 219.5 204.6 C 193.5 179.3 175.5 161.1 148.5 134.6 L 164.5 118.4 Z'),
          ('#FFD700', 1, 'M 137.9 191.2 C 188.5 238.2 270.6 153.5 165.7 92 C 243.8 178.8 168.8 205.4 141.7 178.6 L 140.3 177.5 C 139.2 178.7 138.1 180 137 181.2 C 134.9 179.2 131.6 178.7 130.6 182.1 C 126.5 181.8 124.1 184.1 123 188.3 C 115.3 193.4 107 197.9 102.2 205.9 C 99.4 214.4 104.9 218 111 217.3 C 121 213.2 124.1 204.2 129.5 196.7 C 133.3 195.5 136.5 193.9 137.1 190.5')]


def _soviet(h):
    return [Shape(rect(0, 0, 1000, h), fill="#CC0000")] + [Shape(flags._parse(d), fill=f, evenodd=bool(e)) for f, e, d in SOVIET]


def _crescent(h):
    out = [Shape(rect(0, 0, 1000, h), fill="#006233")]
    c = clipshape.clip([Shape(circle(500, h * 0.42, h * 0.35), fill="#FFC400")], rect(0, 0, 1000, h))
    outer = [(500 + h * 0.36 * math.cos(math.pi * i / 60), h * 0.44 + h * 0.36 * math.sin(math.pi * i / 60)) for i in range(61)]
    inner = [(500 - h * 0.36 * math.cos(math.pi * i / 60), h * 0.44 + h * 0.2 * math.sin(math.pi * i / 60)) for i in range(61)]
    return out + [Shape(polygon(outer + inner), fill="#FFC400"), Shape(_star(500, h * 0.34, h * 0.115), fill="#FFC400")] if c else out


#       name, years, height to width, its shapes for 1000 wide, words
WORLD_OLD = {"SU": ("Soviet Union", "1955-1991", 0.5, _soviet, ["soviet union", "ussr", "cccp", "cold war", "hammer and sickle", "communism"]),
             "YU": ("Yugoslavia", "1946-1992", 0.5, lambda h: _bars(["#003893", "#FFFFFF", "#DE0000"], h) + [Shape(_star(500, h / 2, h * 0.36), fill="#FCD115"), Shape(_star(500, h / 2 + h * 0.002, h * 0.305), fill="#DE0000")], ["yugoslavia", "balkans", "cold war", "red star"]),
             "VS": ("South Vietnam", "1949-1975", 2 / 3, lambda h: [Shape(rect(0, 0, 1000, h), fill="#FFDD00")] + [Shape(rect(0, h * (5 + 2 * i) / 15, 1000, h / 15), fill="#DA251D") for i in range(3)], ["south vietnam", "republic of vietnam", "vietnam war", "vietnamese heritage"]),
             "GE": ("Georgia (First Republic)", "1990-2004", 0.6, lambda h: [Shape(rect(0, 0, 1000, h), fill="#7B1F33"), Shape(rect(0, 0, 380, h * 0.19), fill="#000000"), Shape(rect(0, h * 0.19, 380, h * 0.19), fill="#FFFFFF")], ["georgia", "caucasus", "democratic republic of georgia"]),
             "MR": ("Mauritania", "1959-2017", 2 / 3, _crescent, ["mauritania", "africa", "crescent and star"]),
             "SY": ("Syria (Former Flag)", "1980-2024", 2 / 3, lambda h: _bars(["#CE1126", "#FFFFFF", "#000000"], h) + [Shape(_star(x, h / 2, h * 0.12), fill="#007A3D") for x in (333, 667)], ["syria", "united arab republic", "middle east"]),
             "IQ": ("Iraq", "1963-1991", 2 / 3, lambda h: _bars(["#CE1126", "#FFFFFF", "#000000"], h) + [Shape(_star(x, h / 2, h * 0.115), fill="#007A3D") for x in (250, 500, 750)], ["iraq", "middle east", "baghdad"]),
             "LY": ("Libya", "1977-2011", 0.5, lambda h: [Shape(rect(0, 0, 1000, h), fill="#149414")], ["libya", "green flag", "north africa"])}


# more of them, drawn in flagdata2 as "H-..." (so not on the phone page): years, words
MORE_OLD = {"H-XAH": ("1869-1918", ["austria-hungary", "habsburg", "dual monarchy", "civil ensign"]), "H-XOT": ("1844-1922", ["ottoman empire", "ottoman", "turkey", "crescent and star"]),
            "H-XKR": ("1897-1910", ["korean empire", "korea", "joseon", "taegeuk"]), "H-XQI": ("1889-1912", ["qing dynasty", "china", "yellow dragon flag", "dragon", "imperial china"]),
            "H-XSM": ("1855-1916", ["siam", "thailand", "white elephant", "elephant flag"]), "H-YDYE": ("1967-1990", ["south yemen", "yemen", "aden"]), "H-ZRCD": ("1971-1997", ["zaire", "congo", "torch", "africa"]),
            "H-ANHH": ("1986-2010", ["netherlands antilles", "caribbean", "dutch caribbean"]), "H-WIF": ("1958-1962", ["west indies federation", "caribbean", "west indies"]),
            "H-XIT": ("1861-1946", ["kingdom of italy", "italy", "savoy"]), "H-DDDE": ("1959-1990", ["east germany", "gdr", "ddr", "german democratic republic", "cold war"])}


def _historic(rng):
    """(name, years, ratio, shapes U wide, tags, colours, American?)"""
    if rng.random() < 0.6:
        key = rng.choice(list(flags.HISTORIC))
        name, r, _f, _e, tags, yr = flags.HISTORIC[key]
        d = Doc(U, U * r, "#FFFFFF")
        flags.draw_historic(d, "Flag", key, 0, 0, U, rng)
        S = [s for _n, L in _layers(d) for s in L]
        return name, yr, r, S, tags, ["#B22234", "#FFFFFF", "#3C3B6E"], True
    more = [c for c in MORE_OLD if c in flags.flagdata.table()]
    key = rng.choice(list(WORLD_OLD) + more)
    if key in MORE_OLD:
        yr, tags = MORE_OLD[key]
        return info(key)[0], yr, ratio(key), flag_shapes(key, 0, 0, U), tags, _colours(key), False
    name, yr, r, fn, tags = WORLD_OLD[key]
    k = U / 1000
    S = [Shape(s.path.map(lambda x, y: (x * k, y * k)), fill=s.fill, evenodd=s.evenodd) for s in fn(r * 1000)]
    return name, yr, r, S, tags, list(dict.fromkeys(s.fill for s in S))[:4], False


def _layers(doc):
    L = doc.layers
    return list(L.items()) if isinstance(L, dict) else [(getattr(q, "name", ""), getattr(q, "shapes", q[1] if isinstance(q, tuple) else q)) for q in L]


def flag_old(rng, W, H, pal=None):
    from . import params
    name, yr, r, S, tags, cols, us = _historic(rng)
    p = params.get()
    if rng.random() < 0.66 or p.flag_sky or p.flag_shot:
        doc, _c, how = flagcam.sky(rng, W, H, [(S, r)], p.flag_sky or rng.choice(["day", "day", "sunset", "sunset", "golden", "twilight", "storm", "overcast", "night"]), p.flag_shot if p.flag_shot in ("whole", "near", "end") else None)
        what = {"day": "Against A Blue Sky", "sunset": "Against A Sunset Sky", "golden": "At Golden Hour", "twilight": "At Dusk", "storm": "Under A Stormy Sky", "overcast": "Under A Gray Sky", "night": "At Night"}[doc.light]
    else:
        doc, how = flagcam.closeup(rng, W, H, S, r, cols[0], us)
        what = "Close Up, Silk Fabric Folds"
    full = name if "Flag" in name or us else f"{name} Flag"
    if "(" in name:
        full = name.replace(" (", " Flag (")
    title = rng.choice([f"{full} ({yr}) Waving {what}, {'American Revolution History' if us and yr[:2] == '17' else 'Historical Flag'} Vector", f"Waving {full} {what}, Historic {'American ' if us else ''}Flag From {yr}"])
    inf = _info("flag_old", full.lower(), ["historical flag", "waving flag"], tags + ["historical flag", "historic", "history", "vintage flag", "waving flag", "flagpole", "former flag", "education"]
                + (["american flag", "american history", "usa", "united states", "4th of july", "patriotic", "250th anniversary"] if us else ["old flag", "former country"]), cols, title, [full, f"Waving {full}"], f"The {full} waving in the wind.",
                key="background", bg=doc.background)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- flags as pictures: which colour and how light every cell is
class Raster:
    """A waving flag seen by the camera, cell by cell. on: where it is, which: the number of its colour, lit: 0..1, 0.55 = plain."""

    def __init__(o, rng, code, cols, rows, box, shapes=None, r=None):
        """box: x0, y0, x1, y1 in cells that the flag fills."""
        from .export import render
        from PIL import Image
        shapes, r = shapes or flag_shapes(code, 0, 0, U), r or ratio(code)
        v, d = rng.uniform, math.radians
        C = flagcam.Cloth(rng, r, d(rng.choice([-1, 1]) * v(8, 30)), d(rng.choice([-1, 1]) * v(6, 24)), d(rng.choice([-1, 1]) * v(3, 15)), v(1.8, 3.2), False, 1.3)
        P = [C.see(i / 30, r * j / 16) for i in range(31) for j in range(17)]
        x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
        k = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
        dx, dy = (box[0] + box[2]) / 2 - (x0 + x1) / 2 * k, (box[1] + box[3]) / 2 - (y0 + y1) / 2 * k

        def shot(S, gain, n, bg):
            z = 8                                                             # the pages have the shape of the grid, 8 to a cell
            doc = Doc(cols * z, rows * z, bg)
            doc.light = "day"
            C.gain = gain
            flagcam._draw(doc, cols * z, rows * z, S, C, k * z, dx * z, dy * z, rough=1.4)
            im = render(doc, max(cols, rows) * n).convert("RGB")
            if im.size != (cols * n, rows * n):
                im = im.resize((cols * n, rows * n), Image.NEAREST)
            return np.asarray(im, float)
        g = C.gain
        grey = shot([Shape(rect(0, 0, U, r * U), fill="#808080")], g * 1.25, 2, "#808080")
        flat = shot([Shape(rect(0, 0, U, r * U), fill=_colours_first(shapes))] + shapes, 0.0, 4, "#FF00FF")
        half = grey.reshape(rows, 2, cols, 2, 3).mean((1, 3))
        o.on = ((flat[..., 0] - flat[..., 1] > 200) & (flat[..., 2] - flat[..., 1] > 200)).reshape(rows, 4, cols, 4).mean((1, 3)) < 0.5
        o.lit = np.clip(0.55 + (half[..., 1] - 128) / 118 * 0.62, 0, 1)
        o.colors = _main(shapes)
        pal = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in o.colors], float)
        D = np.stack([((flat - q) ** 2).sum(-1) for q in pal])
        near = D.argmin(0)
        pure = D.min(0) < 900                                                 # edge pixels are blends of two colours: they have no say
        votes = np.stack([(pure & (near == q)).reshape(rows, 4, cols, 4).sum((1, 3)) for q in range(len(pal))])
        o.which = votes.argmax(0)
        lost = votes.max(0) == 0
        for _ in range(3):                                                    # nothing but edge: as next to it
            for a, b in ((0, 1), (0, -1), (1, 1), (1, -1)):
                q = np.roll(lost, b, a)
                take = lost & ~q
                o.which[take] = np.roll(o.which, b, a)[take]
                lost = lost & ~take
        o.rgb = pal


def _colours_first(shapes):
    return next((s.fill for s in shapes if s.fill), "#FFFFFF")


def _main(shapes, n=9):
    """The colours that matter, the largest first; near twins count once."""
    area = {}
    for s in shapes:
        c = s.fill or s.stroke
        if c:
            x0, y0, x1, y1 = s.path.bbox()
            area[c.upper()] = area.get(c.upper(), 0) + ((x1 - x0) * (y1 - y0) if s.fill else (x1 - x0 + y1 - y0) * s.width)
    out = []
    for c in sorted(area, key=lambda c: -area[c]):
        p = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        if all(sum(abs(a - int(q[i:i + 2], 16)) for a, i in zip(p, (1, 3, 5))) > 60 for q in out):
            out.append(c)
    return out[:n]


def _pure(p):
    """The same hue as light as it gets."""
    k = 255 / max(max(p), 1)
    return "#%02X%02X%02X" % tuple(int(min(255, q * k * 0.9 + 18)) for q in p)


def _shades(c, night="#0B0824"):
    """A colour from deep shadow to shine; 0.55 is the colour itself."""
    from .core import luminance
    L = luminance(c)
    q = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    if L > 0.75 and max(q) - min(q) > 60:                                     # yellow has a shadow of its own
        return ["#3A2405", "#8A5A0A", mix(c, "#B07A10", 0.4), c, mix(c, "#FFFFFF", 0.45), "#FFFFFF"]
    if L > 0.8:
        return ["#23243C", "#767C9E", "#C9CDDE", "#F7F5EF", "#FFFFFF", "#FFFFFF"]
    p = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    if L < 0.06 and max(p) - min(p) > 40:                                     # navy and the like: dark, but a colour
        return [mix(c, "#02020A", 0.75), mix(c, "#02020A", 0.4), c, mix(c, _pure(p), 0.28), mix(c, _pure(p), 0.6), mix(_pure(p), "#FFFFFF", 0.5)]
    if L < 0.03:
        return ["#000000", "#0B0B12", "#191922", "#2B2B38", "#5C5C70", "#A9A9BC"]
    return [mix(c, night, 0.82), mix(c, night, 0.5), mix(c, night, 0.12), c, mix(c, "#FFFFFF", 0.36), mix(c, "#FFFFFF", 0.78)]


def _lay(g, R, x=0, y=0, shades=_shades):
    for i, c in enumerate(R.colors):
        M = R.on & (R.which == i)
        if M.any():
            g.put(M, x, y, shades(c), R.lit)


def _off(M, dx, dy):
    """The mask moved over the page."""
    out = np.zeros_like(M)
    h, w = M.shape
    x0, x1, y0, y1 = max(0, dx), min(w, w + dx), max(0, dy), min(h, h + dy)
    if x1 > x0 and y1 > y0:
        out[y0:y1, x0:x1] = M[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    return out


def flag_dither(rng, W, H, pal=None, code=None):
    from .geoart62 import Grid
    v, ch = rng.uniform, rng.choice
    code = code or _pick_fx(rng)
    n, kd, cols = _name(code), _kind(code), _colours(code)
    look = ch(["echo", "echo", "disc", "sky", "plain", "glow"])
    strong = [c for c in _main(flag_shapes(code, 0, 0, U)) if 0.03 < flags.luminance(c) < 0.75] or ["#E4322B"]
    bg = {"echo": ch(["#F1EDE2", "#0D0B16", "#E6E3DA"]), "disc": ch(["#F4EFE3", "#0E0C18"]), "sky": "#101A3C", "plain": ch(["#F1EDE2", "#0D0B16", "#C9D6E8", "#F3C9A8"]), "glow": "#07070F"}[look]
    g = Grid(W, H, bg, ch([170, 200, 230]), 105000)
    a, b = g.cols, g.rows
    pad = 0.13 if look == "echo" else 0.07
    R = Raster(rng, code, a, b, (a * pad, b * pad, a * (1 - pad), b * (1 - pad)))
    yy, xx = np.mgrid[0:b, 0:a].astype(float)
    if look == "sky":
        S = ch(flagcam.SUNSETS)
        g.put(np.ones((b, a), bool), 0, 0, list(S), (yy + (xx - a / 2) * v(-0.12, 0.12)) / b * 0.98 + 0.01)
    elif look == "disc":
        r, cx, cy = g.m * v(0.36, 0.46), a * v(0.4, 0.6), b * v(0.4, 0.55)
        c, c2 = ch(strong), bg
        D = (xx - cx) ** 2 + (yy - cy) ** 2 < r * r
        g.put(D, 0, 0, [c2, c, mix(c, "#FFE08A", 0.55)], np.clip(1.05 - (yy - cy + r) / (2 * r), 0, 1))
    elif look == "glow":
        from .geoart61 import _soft
        q = max(2, round(g.m * 0.05))
        F = _soft(np.pad(R.on.astype(float), 5 * q), q * 2)[5 * q:-5 * q, 5 * q:-5 * q]
        c = strong[0]
        g.put(np.ones((b, a), bool), 0, 0, [bg, mix(bg, c, 0.45), c], np.clip(F * 1.3, 0, 0.94))
    elif look == "echo":                                                      # copies of its outline behind it, one colour each
        n_, s = ch([5, 7, 9]), ch([-1, 1])
        ex, ey = s * a * v(0.012, 0.02), b * v(-0.028, 0.028) or 1
        C2 = (strong * 9)[:n_]
        for i in range(n_, 0, -1):
            M = _off(R.on, round(ex * i), round(ey * i))
            M2 = _off(R.on, round(ex * (i - 0.45)), round(ey * (i - 0.45)))
            g.put(M, 0, 0, [C2[i - 1]] * 2)
            g.put(M2, 0, 0, [bg] * 2)
    if look in ("plain", "disc", "sky"):
        g.cast(R.on, 0, 0, a * 0.02, b * 0.035, max(1, round(g.m * 0.012)), 0.5)
    _lay(g, R)
    doc = Doc(W, H, bg)
    g.finish(doc)
    what = {"echo": "Echo Trail", "disc": "Retro Sun Disc", "sky": "Sunset Gradient", "plain": "Minimal", "glow": "Neon Glow"}[look]
    title = rng.choice([f"Dithered {n} {kd} Waving, {what} Background, Retro Pixel Art Poster", f"{n} {kd} In Bitmap Dither Style, {what}, Lo-Fi Y2K Pixel Texture"])
    inf = _info("flag_dither", f"dithered {n} flag", ["dithered flag", "pixel art"], _tags(code) + ["dither", "dithered", "pixel", "pixel art", "bitmap", "retro", "y2k", "8bit", "waving flag", "poster", "lofi"], cols, title,
                [f"Dithered {n} Flag", f"{n} Flag Pixel Art"], f"The flag of {n} waving, shaded with an ordered dither.", key="background", bg=bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- four inks
CMYK = ["#00A3DD", "#E5007D", "#FFE500", "#1C1B1F"]


def flag_cmyk(rng, W, H, pal=None, code=None):
    from . import overprint as op
    v, ch = rng.uniform, rng.choice
    code = code or _pick_fx(rng)
    n, kd = _name(code), _kind(code)
    paper = ch(["#FFFFFF", "#F6F1E6", "#FBF7EF"])
    m, big = min(W, H), max(W, H)
    s = big / 640                                                             # cells for looking colours up
    a, b = math.ceil(W / s), math.ceil(H / s)
    R = Raster(rng, code, a, b, (a * 0.05, b * 0.06, a * 0.95, b * 0.94))
    light = R.lit[..., None]
    base = R.rgb[R.which] / 255.0
    rgb = np.where(light > 0.55, base + (1 - base) * np.clip((light - 0.55) / 0.45, 0, 1) * 0.75, base * (0.38 + 0.62 * np.clip(light / 0.55, 0, 1)))
    c = 1 - rgb * 0.93                                                        # white cloth keeps a few small dots
    vivid = (base.max(-1) - base.min(-1)) / np.maximum(base.max(-1), 0.05)
    least = c.min(-1)
    k = np.clip((least - 0.18) / 0.82, 0, 1) * 0.9 * (1 - 0.35 * vivid)
    c = np.where(c <= least[..., None] + 1e-9, c * (1 - 0.75 * vivid)[..., None], c)       # navy is blue, not mud
    ink = [np.clip((c[..., i] - k) / np.maximum(1 - k, 0.05), 0, 1) for i in range(3)] + [k]
    sp = max(m / ch([74, 90, 108]), math.sqrt(W * H / 8000))
    ang = [15, 75, 0, 45]
    drift = m * ch([0, 0.002, 0.004])
    plates = []
    for i in range(4):
        t = math.radians(ang[i])
        ca, sa = math.cos(t), math.sin(t)
        ox, oy = (drift * math.cos(i * 2.1 + 1), drift * math.sin(i * 2.1 + 1)) if i < 3 else (0, 0)
        N = int(math.hypot(W, H) / sp / 2) + 2
        dots = []
        for p in range(-N, N + 1):
            for q in range(-N, N + 1):
                x, y = W / 2 + (p * ca - q * sa) * sp, H / 2 + (p * sa + q * ca) * sp
                u, w = int(x / s), int(y / s)
                if 0 <= u < a and 0 <= w < b and R.on[w, u]:
                    d = ink[i][w, u]
                    if d > 0.035:
                        rad = sp * (0.5 * math.sqrt(d) * 1.13 if d < 0.78 else 0.5 + (d - 0.78) * 1.0)
                        dots.append(op._dot_ring(x + ox, y + oy, rad, 12 if rad < sp * 0.3 else 18))
        plates.append(op._union(dots))
    extra = []
    if rng.random() < 0.65:                                                   # what a printer leaves at the edge of the sheet
        q = m * 0.022
        for i in range(4):
            x, y = W - m * 0.045 - (3 - i) * q * 1.25, H - m * 0.045
            plates[i] = op._union(plates[i] + [op._dot_ring(x, y, q * 0.5, 40)])
        for x, y in ((m * 0.045, m * 0.045), (W - m * 0.045, m * 0.045), (m * 0.045, H - m * 0.045)):
            extra.append((x, y))
    doc = Doc(W, H, paper)
    op._draw_regions(doc, W, H, plates, CMYK, paper, "multiply")
    for x, y in extra:
        w, r = m * 0.0014, m * 0.011
        doc.add("Marks", Shape(circle(x, y, r), stroke=CMYK[3], width=w))
        doc.add("Marks", Shape(polygon([(x - r * 1.7, y), (x + r * 1.7, y)], closed=False), stroke=CMYK[3], width=w))
        doc.add("Marks", Shape(polygon([(x, y - r * 1.7), (x, y + r * 1.7)], closed=False), stroke=CMYK[3], width=w))
    title = rng.choice([f"{n} {kd} In CMYK Halftone Print, Four Overprinted Ink Screens, Retro Pop Art Poster", f"Waving {n} {kd}, Offset Print Dots In Cyan Magenta Yellow And Black, Vintage Print Texture"])
    inf = _info("flag_cmyk", f"{n} flag halftone print", ["cmyk flag", "halftone"], _tags(code) + ["cmyk", "halftone", "overprint", "offset print", "print dots", "screen print", "pop art", "retro", "comic", "waving flag", "poster"], CMYK, title,
                [f"{n} Flag CMYK Halftone", f"{n} Flag Pop Art Print"], f"The flag of {n} printed in four halftone inks.", key="background", bg=paper)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- brutalist posters
def flag_brutal(rng, W, H, pal=None, code=None):
    import unicodedata
    from . import geoart51 as b
    from .geoart62 import Grid
    v, ch = rng.uniform, rng.choice
    code = code or _pick_fx(rng)
    n, kd = _name(code), _kind(code)
    plain = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().upper()
    strong = [c for c in _main(flag_shapes(code, 0, 0, U)) if 0.03 < flags.luminance(c) < 0.6]
    own = ch(strong) if (strong := [c for c in strong if flags.luminance(c) < 0.33]) else "#D8281C"
    from . import params
    mono = rng.random() < 0.25 and not params.get().flag_look
    paper, ink = ch([("#E9E6DC", "#141316"), ("#D8DAD6", "#141316"), ("#0F0E13", "#F1EFE6"), ("#F0E9DA", "#141316") if not mono else (own, "#F4F0E4" if flags.luminance(own) < 0.35 else "#121114"), ("#F0E9DA", own)])
    p = b.Page(W, H, paper, ink)
    m, tall = p.m, H > W * 1.1
    g = Grid(W, H, paper, ch([170, 200, 230]), 100000)
    M_, h = m * 0.05, m * 0.0165
    deep, pale = (ink, paper) if flags.luminance(ink) < flags.luminance(paper) else (paper, ink)

    def one(c):                                                               # in one ink: the lightness of the flag's own colour, dithered
        L = flags.luminance(c) ** 0.45
        q = [mix(deep, pale, min(1, max(0, e))) for e in (L * 0.1, L * 0.45, L * 0.8, L, L + (1 - L) * 0.5, 1)]
        return [deep if flags.luminance(x) < 0 else x for x in q]

    from types import SimpleNamespace
    from . import flaglook
    look = "dither" if mono else flaglook.pick(rng, code)

    def flag(x0, y0, x1, y1):
        if look != "dither":
            return flaglook.draw(SimpleNamespace(rng=rng, p=p, W=W, H=H, m=m, ink=ink, paper=paper), look, code, (x0, y0, x1, y1))
        R = Raster(rng, code, g.cols, g.rows, (x0 / g.px, y0 / g.px, x1 / g.px, y1 / g.px))
        if mono:
            tone = np.zeros(R.on.shape)
            for i, c in enumerate(R.colors):
                L = 0.12 + 0.76 * flags.luminance(c) ** 0.5
                q = L * np.clip(R.lit / 0.55, 0, 1) ** 1.2 + (1 - L) * np.clip((R.lit - 0.55) / 0.45, 0, 1) * 0.7
                tone = np.where(R.which == i, q, tone)
            g.put(R.on, 0, 0, [deep, pale], np.clip(tone, 0.02, 0.98))
            E = R.on & ~(_off(R.on, 1, 0) & _off(R.on, -1, 0) & _off(R.on, 0, 1) & _off(R.on, 0, -1))
            g.put(E, 0, 0, [ink] * 2)
        else:
            _lay(g, R)
        g.finish(p.doc, "Flag")
    r = ratio(code)
    cs = _main(flag_shapes(code, 0, 0, U), 4)
    reg = info(code)[1] if not _is_state(code) else flags.GROUPS[flags.group_of(code)]["country"]
    facts = [f"FLAG OF {plain}", str(reg).upper(), f"{len(cs)} COLORS" if len(cs) > 1 else "1 COLOR", " / ".join(cs[:3]), "RATIO %d TO %d" % Fraction(r).limit_denominator(30).as_integer_ratio(), code.replace("CITY-", "").replace("-", " "), "IN THE WIND", "STAND TALL"]
    lay = ch(["echo", "echo", "title", "title", "side"])
    words = plain.split()
    if len(plain) > 11 and len(words) > 1:                                    # two lines of about the same length
        i = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
        lines = [" ".join(words[:i]), " ".join(words[i:])]
    else:
        lines = [plain]
    foot = lambda y, L: [p.text(t, M_ + (W - 2 * M_) * i / len(L), y, p.fits(t, (W - 2 * M_) / len(L) * 0.92, h)) for i, t in enumerate(L)]
    if lay == "echo":
        k = ch([5, 6, 7]) if tall else ch([4, 5])
        top, bot = M_ + h * 2.4, H - M_ - h * 2.4
        rh = (bot - top) / k
        solid = rng.randrange(2)
        for i in range(k):
            P = p.word(plain, M_, top + i * rh + rh * 0.05, W - M_, top + (i + 1) * rh - rh * 0.05)
            p.put(P) if i % 2 == solid else p.hollow(P, m * 0.003)
        s = 0.86
        flag(W * (1 - s) / 2, H * 0.17, W * (1 + s) / 2, H * 0.83)
        p.doc.layer("Type")
        foot(M_, facts[:3])
        foot(H - M_ - h, [facts[3], facts[4], facts[5]])
    elif lay == "title":
        lh = (H * 0.17 if tall else H * 0.24) / (1 if len(lines) == 1 else 1.55)
        th = lh * len(lines) + (m * 0.014 if len(lines) > 1 else 0)
        flip = rng.random() < 0.5
        ty = M_ + h * 2.6 if not flip else H - M_ - h * 2.6 - th
        for i, t in enumerate(lines):
            p.put(p.word(t, M_, ty + i * (lh + m * 0.014), W - M_, ty + i * (lh + m * 0.014) + lh))
        y0, y1 = (ty + th * (0.72 if W > H else 0.95), H - M_ - h * 2.4) if not flip else (M_ + h * 2.4, ty + th * (0.28 if W > H else 0.05))
        flag(M_ * 0.6, y0, W - M_ * 0.6, y1)
        p.doc.layer("Type")
        foot(M_, facts[:3])
        foot(H - M_ - h, facts[3:6])
        x = W - M_ - m * 0.03 * len(cs)
        for i, c in enumerate(cs):                                            # its colours
            yy = (H - M_ - h * 2.4 - m * 0.03) if not flip else M_ + h * 2.4
            p.box(x + i * m * 0.03, yy, x + (i + 1) * m * 0.03, yy + m * 0.03, ink)
            p.box(x + i * m * 0.03 + m * 0.002, yy + m * 0.002, x + (i + 1) * m * 0.03 - m * 0.002, yy + m * 0.028, c)
    else:
        bw = W * 0.2 if tall else W * 0.15
        q = p.word(plain, 0, 0, H - 2 * M_, bw)
        p.put(b._bend(q, lambda x, y: (M_ + y, H - M_ - x)))
        x0 = M_ + bw + m * 0.045
        p.frame(x0, M_, W - M_, H - M_, m * 0.004)
        flag(x0 + m * 0.025, M_ + (H - 2 * M_) * 0.12, W - M_ - m * 0.025, M_ + (H - 2 * M_) * 0.86)
        p.doc.layer("Type")
        for i, t in enumerate(facts[:3]):
            p.text(t, x0 + m * 0.03, M_ + m * 0.03 + i * h * 1.6, h)
        p.text(facts[5], W - M_ - m * 0.03, M_ + m * 0.03, h, right=True)
        for i, t in enumerate(facts[3:5]):
            p.text(t, x0 + m * 0.03, H - M_ - m * 0.03 - h * 1.6 * (2 - i) + h * 0.6, h)
        b._bars(p, rng, W - M_ - m * 0.2, H - M_ - m * 0.075, W - M_ - m * 0.03, H - M_ - m * 0.03, ink)
    title = f"{n} {kd} Brutalist Poster, {flaglook.WORDS[look][0]} Waving Flag And {'Repeated ' if lay == 'echo' else ''}Heavy Typography, Modern Graphic Design"
    inf = _info("flag_brutal", f"{n} flag brutalist poster", ["brutalist flag poster", "typography"], _tags(code) + ["brutalism", "brutalist", "poster", "typography", "techno", "modern", "graphic design", "waving flag", "print"] + flaglook.WORDS[look][1], [paper, ink] + strong[:2], title,
                [f"{n} Brutalist Flag Poster", f"{n} {flaglook.WORDS[look][0]} Flag Print"], f"A brutalist poster with the flag of {n}.", key="poster", bg=paper)
    inf["own_page"] = True
    return p.doc, inf


STYLES = {"flag_half": "Flag at half mast (Memorial Day, 9/11, mourning)", "flag_crossed": "Two crossed flags (any pair)", "flag_merge": "Two flags blended into one (any pair)", "flag_old": "Historic flags waving",
          "flag_dither": "Dithered flag", "flag_cmyk": "CMYK halftone flag", "flag_brutal": "Brutalist flag poster"}
GENERATORS = {"flag_half": flag_half, "flag_crossed": flag_crossed, "flag_merge": flag_merge, "flag_old": flag_old, "flag_dither": flag_dither, "flag_cmyk": flag_cmyk, "flag_brutal": flag_brutal}
