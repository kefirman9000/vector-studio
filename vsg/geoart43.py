"""story_city - a busy isometric city where something else happens on every block (own design):
a concert, a wedding, a film set, a bank robbery, a cat in a tree, a flying saucer..., with many different people"""
import math
from types import SimpleNamespace

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, _clip, _out, _page, _rot
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import Iso
from .geoart20 import _merge, _star
from .geoart5 import _off
from .core import Doc
from .retro3d import seal

SKIN = ["#FFE0C8", "#F6C8A0", "#E0A070", "#B87848", "#8A5432", "#5E3820"]
HAIR = ["#1E1614", "#3E2618", "#6E3E1E", "#A8642E", "#E8B858", "#C8502A", "#D8D4D0", "#F27AB0", "#4FA8D8"]
#        page (road), walk, line, lawn, water, walls (7), accents (5), glass, name
CITY = [("#5B6478", "#EEE9DD", "#1E2230", "#8CC97A", "#5FC0E0", ["#F2A07A", "#F6D08A", "#8FC4D8", "#E87A6A", "#C8B0E0", "#F7EFE0", "#7FB89A"], ["#E8404A", "#2F7FC8", "#F9C52E", "#2FA88A", "#8A5AD0"], "#BFE6F2", "Day"), ("#3A3560", "#8A82B8", "#14102A", "#4A9A7A", "#3F7FC0", ["#C85A8A", "#5A5AB0", "#E88A5A", "#3F8A9A", "#8A5AB0", "#E8C07A", "#4A4A8A"], ["#FF5F8F", "#4FD0E0", "#FFD84A", "#6AE09A", "#B08AFF"], "#FFE9A0", "Evening"), ("#D8A878", "#FFF3E0", "#3A1E18", "#A8C86A", "#7AC8C8", ["#F28A5A", "#FFD07A", "#E8604A", "#F6B8A0", "#5AA8A0", "#FFF6E6", "#C87A9A"], ["#D8343A", "#1F8A9A", "#F9B52E", "#4F9A4A", "#7A4AA8"], "#CFEFF0", "Sunny"),
        ("#7A8CA8", "#F4EFE4", "#26304A", "#A8DCB0", "#90D4EE", ["#FFB8C0", "#FFE0A0", "#B0D8F8", "#D0C0F6", "#B8ECD0", "#FFF4EC", "#FFC8A0"], ["#F0607A", "#4F9AF0", "#FFC83A", "#3FBF9A", "#9A7AF0"], "#D8F2FC", "Pastel")]
WINTER = [("#8296B2", "#EEF4FA", "#1E2A44", "#3F8F6A", "#A8DCF0", ["#D8605A", "#F2C46A", "#7FB0C8", "#F0E4D0", "#5A9A80", "#E89A80", "#B8707A"], ["#D8303A", "#2F6FB0", "#F7C23A", "#1F8A5A", "#A0508A"], "#FFE9A8", "Snow Day"), ("#2F3A68", "#93A6D6", "#0E1430", "#2F7A68", "#7FB8F0", ["#A8404E", "#4A5AA0", "#D89A5A", "#3F7F88", "#7A5AA0", "#E8C88A", "#3A4A80"], ["#F0404E", "#5FA8F0", "#FFD04A", "#3FB07A", "#C070C8"], "#FFE08A", "Winter Night")]
SPOOK = [("#2A2048", "#66589A", "#120A24", "#3F6A4A", "#4A5AB0", ["#8A3F7A", "#4A3F8A", "#D8703A", "#3F6A7A", "#6A4A9A", "#C89A5A", "#5A2F5A"], ["#F2702E", "#7A5FE0", "#FFC83A", "#6ACB5A", "#E0407A"], "#FFD25A", "Purple Night"), ("#5A3048", "#EBB083", "#24101E", "#8A8A3F", "#6A7AB0", ["#C8502E", "#7A3F6A", "#E89A3A", "#4A4A6A", "#A83A4A", "#F2D8A0", "#5A6A5A"], ["#E8562A", "#6A4AA8", "#FFC23A", "#5A9A4A", "#C8325A"], "#FFE07A", "Orange Dusk")]
SHOPS = ["SNACKS", "BOOKS", "TACOS", "CAFE", "PIZZA", "FLOWERS", "TOYS", "BARBER", "SUSHI", "VINYL", "BAKERY", "HOTEL", "BIKES", "CINEMA", "SHOES", "MARKET", "DONUTS", "OPTICS", "GYM", "TEA", "HATS", "PETS", "MUSIC", "RAMEN", "TAILOR", "POST", "LAUNDRY", "GAMES"]


def _city(rng, W, H, theme=None, pals=None, skins=None, hairs=None, zoom=1.0, giant=None, scene=None):
    """The city. giant: draws somebody very large on the middle block; scene: takes all the helpers and draws something else."""
    SK, HR = skins or SKIN, hairs or HAIR
    snow, eve = theme == "winter", theme == "spook"
    from .geoart28 import _auto, _sign, _wide
    road, walk, ink, lawn, water, walls, acc, glass, name = _colors(rng, pals or (WINTER if snow else SPOOK if eve else CITY))
    doc = Doc(W, H, road)
    doc.layer("City")
    m = min(W, H)
    k = Kit(doc, "City", ink)
    k.frame(0, 0, m, _page(W, H))
    X, Y = W / m, H / m
    v, ch = rng.uniform, rng.choice
    a1, a2, a3, a4, a5 = acc
    BL, RD = 7.8, 2.7
    PT = BL + RD
    s = zoom * 0.0435 * v(0.97, 1.05) * (1.22 if Y > 1.3 else 1.0 if X < 1.3 else 1.04)
    I = Iso(k, X / 2, Y / 2, s, ink, 0.00125)
    I.way = ch([1, -1])
    I.floor = walk
    F, B = I.face, I.box
    z0 = 0.1
    sh = lambda c, t=0.3: mix(c, ink, t)
    lt = lambda c, t=0.4: mix(c, WHITE, t)
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    wood = "#B87A48"
    on_page = lambda x, y, z=0.0, e=0.06: (lambda q: -e < q[0] < X + e and -e < q[1] < Y + e)(I.p(x, y, z))

    def add(x0, y0, z, x1, y1, z1, f):
        """Keep only what can be seen on the page."""
        P = [I.p(x, y, q) for x in (x0, x1) for y in (y0, y1) for q in (z, z1)]
        if max(p[0] for p in P) > -0.05 and min(p[0] for p in P) < X + 0.05 and max(p[1] for p in P) > -0.05 and min(p[1] for p in P) < Y + 0.05:
            I.add((x0, y0, z, x1, y1, z1), f)
    solid = lambda x, y, z, w, d, h, c, top=None: add(x, y, z, x + w, y + d, z + h, lambda: B(x, y, z, w, d, h, c, top=top))

    # ================================================================ people
    def folk(x, y, act="stand", z=z0, f=None, h=1.0, kid=False, **o):
        """Somebody. act: how they stand; o: top, legs, hat, hold, extra to fix a detail."""
        if not on_page(x, y, z, 0.1):
            return
        f = f or ch([1, -1])
        h = h * (v(0.62, 0.72) if kid else v(0.94, 1.08))
        skin, hair = ch(SK), ch(HR[:6] if rng.random() < 0.82 else HR)
        if o.get("stone"):
            skin, hair = o["stone"], mix(o["stone"], ink, 0.25)
        top = o.get("top") or ch(acc + [WHITE, ink] + walls[:3])
        wear = o.get("wear") or ch(["tee", "tee", "coat", "dress", "suit", "shorts", "skirt", "hood", "stripes", "vest"])
        legs = o.get("legs") or (ch([sh(a2, 0.45), mix(ink, WHITE, 0.12), "#6E5A48", sh(acc[4], 0.4), "#8A94A8"]))
        style = o.get("style") or ch(["short", "short", "long", "bun", "afro", "bob", "bald", "scarf", "tail", "spike"])
        hat = o.get("hat") if "hat" in o else ch([None] * 7 + ["cap", "beanie", "brim", "phones"])
        cos = o.get("costume") if "costume" in o else ch([None, None, "sheet", "witch", "pumpkin", "bones", "devil", "cape"]) if eve and "hat" not in o and "wear" not in o and hat is None else None
        if snow and "hat" not in o:
            hat = ch([None, "beanie", "beanie", "santa", "santa", "phones", "antlers"])
        if snow and "wear" not in o:
            wear = ch(["coat", "coat", "hood", "suit", "stripes", "vest"])
        if o.get("skin"):
            skin, hair = o["skin"], o.get("hair") or hair
        if cos in ("witch", "devil"):
            hat, wear, top = cos, "dress" if cos == "witch" else "tee", "#4A2F7A" if cos == "witch" else "#D8303A"
            legs = top if cos == "devil" else legs
        elif cos == "bones":
            top = legs = "#2A2438"
            wear = "tee"
        extra = o.get("extra") if "extra" in o else ch([None] * 6 + ["bag", "pack", "pack", "bag"])
        hold = o.get("hold")
        style = "short" if hat and style == "spike" else style
        c2 = ch([c for c in acc if c != top])
        jump = 0.16 if act == "jump" else 0.0

        def draw():
            u0, v0 = I.p(x, y, z + o.get("lift", 0.0))
            Hh = h * s * 1.12
            T = lambda pts: k.poly([(u0 + f * a * Hh, v0 - (b + jump) * Hh) for a, b in pts])
            L = lambda pts, w: pen(k, [(u0 + f * a * Hh, v0 - (b + jump) * Hh) for a, b in pts], w * Hh)
            C = lambda a, b, r, r2=None: k.ell(u0 + f * a * Hh, v0 - (b + jump) * Hh, r * Hh, (r2 or r) * Hh)
            M = lambda pts, n=5: T(smooth(pts, True, n))
            parts = []
            P = lambda S, c: parts.append((S, c))
            if act != "sit":
                k.put(k.ell(u0, v0, 0.19 * Hh, 0.075 * Hh), mix(o.get("floor", walk), ink, 0.3))
            sit = 0.0
            # ---------------- things behind the body
            if cos == "cape":
                P(M([(-0.1, 0.8), (0.08, 0.8), (0.0, 0.5), (-0.16, 0.16), (-0.36, 0.2), (-0.22, 0.6)]), a1)
            if extra == "pack":
                P(M([(-0.12, 0.8), (-0.24, 0.78), (-0.25, 0.52), (-0.12, 0.5)]), c2)
            if style == "long" and not hat == "helmet":
                P(M([(-0.12, 1.02), (0.0, 1.07), (0.08, 1.02), (0.06, 0.76), (-0.14, 0.72)]), hair)
            if act == "wheel":                                                # a wheelchair
                P(_clip(C(-0.06, 0.2, 0.22), C(-0.06, 0.2, 0.16), pc.CT_DIFFERENCE), mix(ink, WHITE, 0.25))
                P(L([(-0.2, 0.86), (-0.16, 0.36), (0.2, 0.34), (0.3, 0.06)], 0.045), mix(ink, WHITE, 0.45))
            if act in ("bike", "scoot"):
                for a in ((-0.34, 0.34) if act == "bike" else (-0.26, 0.28)):
                    r = 0.2 if act == "bike" else 0.07
                    P(_clip(C(a, r, r), C(a, r, r - 0.04), pc.CT_DIFFERENCE), ink)
                if act == "bike":
                    P(L([(-0.34, 0.2), (-0.1, 0.46), (0.24, 0.46), (0.02, 0.2), (-0.1, 0.46)], 0.035) + L([(-0.34, 0.2), (0.02, 0.2)], 0.035) + L([(0.34, 0.2), (0.24, 0.58), (0.16, 0.6)], 0.035), c2)
                else:
                    P(L([(-0.26, 0.09), (0.22, 0.09), (0.28, 0.72)], 0.045), c2)
            if act == "board":
                P(M([(-0.3, 0.1), (0.3, 0.1), (0.34, 0.06), (-0.34, 0.06)]), c2)
                P(C(-0.2, 0.03, 0.035) + C(0.2, 0.03, 0.035), WHITE)
            # ---------------- legs
            hem = 0.44
            if act in ("sit", "wheel"):
                q = 0.36 if act == "wheel" else 0.32
                sit = 0.1
                Lg = L([(-0.05, q), (0.2, q), (0.22, 0.04)], 0.1) + L([(-0.02, q), (0.13, q - 0.02), (0.14, 0.03)], 0.1)
                foot = [(0.25, 0.03), (0.17, 0.03)]
            elif act in ("walk", "carry", "sofa"):
                Lg = L([(-0.04, 0.45), (-0.1, 0.24), (-0.16, 0.05)], 0.1) + L([(0.04, 0.45), (0.1, 0.25), (0.14, 0.03)], 0.1)
                foot = [(-0.13, 0.03), (0.18, 0.025)]
            elif act in ("run", "chase"):
                Lg = L([(-0.03, 0.46), (-0.12, 0.27), (-0.3, 0.24)], 0.1) + L([(0.04, 0.46), (0.2, 0.32), (0.18, 0.06)], 0.1)
                foot = [(-0.32, 0.2), (0.22, 0.03)]
            elif act in ("dance", "jump"):
                Lg = L([(-0.05, 0.45), (-0.17, 0.26), (-0.12, 0.04)], 0.1) + L([(0.05, 0.45), (0.2, 0.3), (0.13, 0.12)], 0.1)
                foot = [(-0.09, 0.03), (0.18, 0.1)]
            elif act == "bike":
                Lg = L([(-0.1, 0.52), (0.1, 0.42), (0.03, 0.16)], 0.09) + L([(-0.1, 0.52), (0.06, 0.34), (-0.04, 0.24)], 0.09)
                foot = [(0.07, 0.13), (0.0, 0.22)]
            elif act == "board":
                Lg = L([(-0.05, 0.5), (-0.17, 0.3), (-0.15, 0.13)], 0.1) + L([(0.05, 0.5), (0.17, 0.32), (0.16, 0.13)], 0.1)
                foot = [(-0.11, 0.13), (0.2, 0.13)]
            elif act == "skate":
                Lg = L([(-0.04, 0.45), (-0.16, 0.27), (-0.3, 0.1)], 0.1) + L([(0.04, 0.45), (0.13, 0.27), (0.08, 0.05)], 0.1)
                foot = [(-0.3, 0.09), (0.11, 0.03)]
            elif act == "yoga":
                Lg = L([(0.0, 0.45), (0.0, 0.04)], 0.1) + L([(0.02, 0.45), (0.2, 0.33), (0.03, 0.24)], 0.1)
                foot = [(0.04, 0.025), (0.03, 0.24)]
            else:
                Lg = L([(-0.055, 0.45), (-0.065, 0.04)], 0.1) + L([(0.055, 0.45), (0.07, 0.04)], 0.1)
                foot = [(-0.04, 0.025), (0.1, 0.025)]
            bare = wear in ("shorts", "dress", "skirt")
            P(fix(Lg), skin if bare else legs)
            P(fix(sum((M([(a - 0.05, b - 0.025), (a + 0.06, b - 0.025), (a + 0.07, b + 0.01), (a - 0.04, b + 0.04)]) for a, b in foot), [])), o.get("shoe") or (WHITE if (int(h * 1000) % 3) else ink))
            up = 0.1 if act == "sit" or act == "wheel" else 0.0
            y_ = lambda b: b - up * 1.0
            if wear == "shorts" and act not in ("sit", "wheel"):
                P(M([(-0.11, 0.48), (0.11, 0.48), (0.13, 0.3), (0.0, 0.33), (-0.13, 0.3)]), legs)
            # ---------------- body
            if wear == "dress" and act not in ("sit", "wheel", "bike"):
                P(M([(-0.1, 0.8), (0.1, 0.8), (0.09, 0.62), (0.19, 0.27), (-0.19, 0.27), (-0.09, 0.62)]), top)
            else:
                b0 = 0.32 if wear == "coat" and act not in ("sit", "wheel", "bike") else hem
                P(M([(-0.13, y_(0.79)), (0.13, y_(0.79)), (0.135, y_(0.6)), (0.12 + (0.03 if b0 < 0.4 else 0), y_(b0)), (-0.12 - (0.03 if b0 < 0.4 else 0), y_(b0)), (-0.135, y_(0.6))]), top)
                if wear == "skirt" and act not in ("sit", "wheel", "bike"):
                    P(M([(-0.1, 0.5), (0.1, 0.5), (0.17, 0.3), (-0.17, 0.3)]), c2)
                if wear == "stripes":
                    for q in (0.7, 0.6, 0.5):
                        P(T([(-0.12, y_(q)), (0.12, y_(q)), (0.12, y_(q) - 0.04), (-0.12, y_(q) - 0.04)]), WHITE if top != WHITE else c2)
                elif wear == "suit":
                    P(T([(0.0, y_(0.8)), (0.07, y_(0.8)), (0.045, y_(0.58))]), WHITE)
                    P(T([(0.035, y_(0.77)), (0.055, y_(0.77)), (0.05, y_(0.6))]), c2)
                elif wear == "vest":
                    P(T([(-0.03, y_(0.79)), (0.05, y_(0.79)), (0.06, y_(0.46)), (-0.02, y_(0.46))]), WHITE if top != WHITE else c2)
                elif wear == "hood":
                    P(M([(-0.12, y_(0.84)), (0.04, y_(0.82)), (0.08, y_(0.76)), (-0.1, y_(0.74))]), sh(top, 0.18))
            if cos == "bones":
                for q in (0.7, 0.62, 0.54):
                    P(L([(-0.075, y_(q)), (0.085, y_(q))], 0.028), WHITE)
                P(L([(0.0, y_(0.76)), (0.0, y_(0.47))], 0.028), WHITE)
            sl = top if wear not in ("dress",) else skin
            hands = {"stand": [[(-0.13, 0.75), (-0.17, 0.6), (-0.15, 0.45)], [(0.13, 0.75), (0.18, 0.6), (0.17, 0.45)]], "walk": [[(-0.12, 0.75), (-0.2, 0.62), (-0.16, 0.48)], [(0.12, 0.75), (0.16, 0.6), (0.25, 0.54)]], "wave": [[(-0.13, 0.75), (-0.17, 0.6), (-0.15, 0.46)], [(0.13, 0.75), (0.26, 0.85), (0.27, 1.06)]], "cheer": [[(-0.13, 0.75), (-0.24, 0.9), (-0.22, 1.1)], [(0.13, 0.75), (0.24, 0.9), (0.23, 1.12)]], "point": [[(-0.13, 0.75), (-0.17, 0.6), (-0.15, 0.46)], [(0.13, 0.75), (0.27, 0.8), (0.42, 0.88)]], "photo": [[(-0.1, 0.75), (0.02, 0.68), (0.17, 0.84)], [(0.13, 0.75), (0.24, 0.72), (0.22, 0.86)]],
                     "phone": [[(-0.13, 0.75), (-0.17, 0.6), (-0.15, 0.46)], [(0.13, 0.75), (0.21, 0.66), (0.14, 0.86)]], "hold": [[(-0.1, 0.72), (0.0, 0.58), (0.2, 0.6)], [(0.13, 0.75), (0.18, 0.6), (0.27, 0.6)]], "dance": [[(-0.13, 0.75), (-0.27, 0.8), (-0.3, 0.98)], [(0.13, 0.75), (0.28, 0.66), (0.2, 0.55)]], "sit": [[(-0.1, 0.64), (-0.04, 0.48), (0.12, 0.42)], [(0.1, 0.64), (0.16, 0.5), (0.24, 0.44)]], "run": [[(-0.12, 0.76), (-0.25, 0.66), (-0.2, 0.52)], [(0.12, 0.76), (0.2, 0.6), (0.32, 0.72)]], "bike": [[(-0.08, 0.76), (0.04, 0.66), (0.18, 0.62)], [(0.1, 0.76), (0.16, 0.68), (0.22, 0.61)]], "guitar": [[(-0.1, 0.74), (-0.12, 0.6), (0.04, 0.58)], [(0.12, 0.75), (0.24, 0.68), (0.31, 0.76)]], "sing": [[(-0.13, 0.75), (-0.24, 0.86), (-0.34, 0.98)], [(0.13, 0.75), (0.2, 0.7), (0.13, 0.86)]],
                     "carry": [[(-0.1, 0.75), (0.05, 0.62), (0.2, 0.62)], [(0.13, 0.75), (0.2, 0.62), (0.3, 0.62)]], "yoga": [[(-0.12, 0.76), (-0.14, 0.95), (-0.01, 1.2)], [(0.12, 0.76), (0.14, 0.95), (0.01, 1.2)]], "board": [[(-0.13, 0.76), (-0.27, 0.72), (-0.36, 0.8)], [(0.13, 0.76), (0.27, 0.7), (0.37, 0.76)]], "jump": [[(-0.13, 0.75), (-0.24, 0.92), (-0.2, 1.1)], [(0.13, 0.75), (0.24, 0.92), (0.23, 1.12)]], "sofa": [[(-0.1, 0.74), (0.02, 0.6), (0.2, 0.56)], [(0.13, 0.74), (0.2, 0.6), (0.28, 0.56)]], "sweep": [[(-0.1, 0.74), (0.02, 0.64), (0.14, 0.7)], [(0.13, 0.74), (0.2, 0.6), (0.18, 0.54)]], "hug": [[(-0.08, 0.72), (0.06, 0.64), (0.22, 0.68)], [(0.1, 0.76), (0.2, 0.76), (0.26, 0.72)]]}
            hd = hands.get({"wheel": "sit", "scoot": "bike", "chase": "run", "read": "photo", "drink": "phone", "skate": "board"}.get(act, act), hands["stand"])
            far, near = [[(a, b) for a, b in q] for q in hd]
            P(L(far, 0.075), sh(sl, 0.14))
            P(C(*far[-1], 0.042), skin)
            hx, hy = (0.02 if act not in ("run", "chase", "bike") else 0.07), 0.93 - up
            # ---------------- head and hair
            P(T([(hx - 0.04, hy - 0.06), (hx + 0.035, hy - 0.06), (hx + 0.03, hy - 0.17), (hx - 0.045, hy - 0.17)]), sh(skin, 0.12))
            if style == "afro" and hat not in ("helmet", "beanie"):
                P(C(hx - 0.015, hy + 0.05, 0.155), hair)
            P(C(hx, hy, 0.105, 0.115), skin)
            cap = [(hx + 0.11 * math.cos(t), hy + 0.12 * math.sin(t)) for t in (0.35 + (math.pi + 0.5) * i / 14 for i in range(15))]
            if style in ("short", "tail", "bun", "long", "bob", "spike"):
                P(M(cap + [(hx - 0.045, hy + 0.0), (hx - 0.01, hy + 0.055)], 3), hair)
            if style == "bun":
                P(C(hx - 0.07, hy + 0.14, 0.055), hair)
            elif style == "tail":
                P(M([(hx - 0.1, hy + 0.06), (hx - 0.21, hy + 0.02), (hx - 0.2, hy - 0.13), (hx - 0.13, hy - 0.04)]), hair)
            elif style == "bob":
                P(M([(hx - 0.12, hy + 0.08), (hx - 0.03, hy + 0.05), (hx - 0.035, hy - 0.09), (hx - 0.13, hy - 0.1)]), hair)
            elif style == "spike":
                P(T([(hx - 0.1, hy + 0.06), (hx - 0.13, hy + 0.2), (hx - 0.05, hy + 0.13), (hx - 0.02, hy + 0.23), (hx + 0.03, hy + 0.13), (hx + 0.09, hy + 0.2), (hx + 0.095, hy + 0.06)]), hair)
            elif style == "scarf" and hat is None:
                P(M([(hx + 0.07, hy + 0.1), (hx - 0.04, hy + 0.14), (hx - 0.13, hy + 0.03), (hx - 0.13, hy - 0.13), (hx + 0.03, hy - 0.14), (hx - 0.01, hy + 0.03)]), c2)
            if hat != "mask" and not (act == "photo"):                        # eyes and a small smile
                for a in (0.012, 0.07):
                    P(C(hx + a, hy + 0.0, 0.0135, 0.017), "#1A1416")
                P(L([(hx + 0.015, hy - 0.05), (hx + 0.045, hy - 0.06), (hx + 0.07, hy - 0.048)], 0.012), mix(skin, "#4A1210", 0.72))
            if o.get("beard"):
                P(M([(hx - 0.02, hy - 0.04), (hx + 0.1, hy - 0.02), (hx + 0.07, hy - 0.14), (hx - 0.0, hy - 0.13)]) if not isinstance(o["beard"], str) else M([(hx - 0.07, hy - 0.02), (hx + 0.02, hy - 0.035), (hx + 0.115, hy - 0.02), (hx + 0.1, hy - 0.17), (hx + 0.02, hy - 0.27), (hx - 0.07, hy - 0.16)]), o["beard"] if isinstance(o["beard"], str) else hair)
            if snow and hat not in ("police", "hard", "veil", "helmet"):       # a scarf
                P(M([(hx - 0.1, hy - 0.1), (hx + 0.1, hy - 0.1), (hx + 0.11, hy - 0.17), (hx - 0.11, hy - 0.17)], 3), c2)
                P(T([(hx - 0.1, hy - 0.13), (hx - 0.02, hy - 0.13), (hx - 0.05, hy - 0.36), (hx - 0.13, hy - 0.35)]), c2)
            hc = o.get("hatc") or c2
            if cos == "bones":
                P(C(hx, hy, 0.108, 0.118), "#F6F2E8")
                for a in (0.0, 0.07):
                    P(C(hx + a, hy + 0.0, 0.028, 0.034), ink)
                P(L([(hx + 0.0, hy - 0.062), (hx + 0.075, hy - 0.062)], 0.016), ink)
            elif cos == "pumpkin":
                P(M([(hx, hy + 0.14), (hx + 0.15, hy + 0.1), (hx + 0.17, hy - 0.04), (hx + 0.08, hy - 0.13), (hx - 0.08, hy - 0.13), (hx - 0.17, hy - 0.04), (hx - 0.15, hy + 0.1)]), "#F2802A")
                P(T([(hx - 0.02, hy + 0.12), (hx + 0.03, hy + 0.12), (hx + 0.05, hy + 0.21), (hx + 0.0, hy + 0.21)]), "#5A7A3A")
                for a in (-0.03, 0.08):
                    P(T([(hx + a - 0.035, hy + 0.0), (hx + a + 0.035, hy + 0.0), (hx + a, hy + 0.06)]), "#FFE36A")
                P(T([(hx - 0.06, hy - 0.035), (hx + 0.12, hy - 0.035), (hx + 0.03, hy - 0.09)]), "#FFE36A")
            if hat == "santa":
                hc = o.get("hatc") or "#D8303A"
                P(M([(hx + 0.115, hy + 0.05), (hx + 0.06, hy + 0.17), (hx - 0.06, hy + 0.25), (hx - 0.22, hy + 0.13), (hx - 0.14, hy + 0.13), (hx - 0.12, hy + 0.05)], 4), hc)
                P(M([(hx - 0.14, hy + 0.03), (hx + 0.135, hy + 0.03), (hx + 0.13, hy + 0.09), (hx - 0.135, hy + 0.09)], 3), "#FFFFFF")
                P(C(hx - 0.21, hy + 0.11, 0.042), "#FFFFFF")
            elif hat == "antlers":
                for e in (-0.06, 0.05):
                    P(L([(hx + e, hy + 0.1), (hx + e * 1.8, hy + 0.27)], 0.026) + L([(hx + e * 1.4, hy + 0.18), (hx + e * 2.8, hy + 0.23)], 0.024), "#7A4828")
                P(C(hx + 0.1, hy - 0.02, 0.026), "#F0303A")
            elif hat == "witch":
                P(M([(hx - 0.24, hy + 0.05), (hx + 0.24, hy + 0.05), (hx + 0.2, hy + 0.09), (hx - 0.2, hy + 0.09)], 3), "#3A2A5A")
                P(T([(hx - 0.12, hy + 0.08), (hx + 0.12, hy + 0.08), (hx + 0.03, hy + 0.27), (hx - 0.09, hy + 0.38), (hx - 0.06, hy + 0.24)]), "#3A2A5A")
                P(T([(hx - 0.115, hy + 0.085), (hx + 0.115, hy + 0.085), (hx + 0.1, hy + 0.13), (hx - 0.1, hy + 0.13)]), a1)
            elif hat == "devil":
                for e in (-0.07, 0.07):
                    P(T([(hx + e - 0.03, hy + 0.09), (hx + e + 0.03, hy + 0.09), (hx + e * 1.5, hy + 0.2)]), "#D8303A")
            elif hat == "tophat":
                P(M([(hx - 0.18, hy + 0.07), (hx + 0.18, hy + 0.07), (hx + 0.18, hy + 0.1), (hx - 0.18, hy + 0.1)], 3), ink)
                P(T([(hx - 0.1, hy + 0.09), (hx + 0.1, hy + 0.09), (hx + 0.12, hy + 0.32), (hx - 0.12, hy + 0.32)]), ink)
                P(T([(hx - 0.1, hy + 0.1), (hx + 0.1, hy + 0.1), (hx + 0.105, hy + 0.14), (hx - 0.105, hy + 0.14)]), a1)
            if hat in ("cap", "police", "helmet", "hard"):
                hc = {"police": "#23305E", "hard": "#FFC92E"}.get(hat, hc)
                P(T([(hx + 0.12 * math.cos(math.pi * i / 12), hy + 0.035 + 0.105 * math.sin(math.pi * i / 12)) for i in range(13)] + [(hx - 0.12, hy + 0.02)] + [(hx + (0.21 if hat != "helmet" else 0.13), hy + 0.02)]), hc)
                if hat == "police":
                    P(C(hx + 0.05, hy + 0.08, 0.022), "#FFD23F")
            elif hat == "beanie":
                P(M([(hx + 0.115, hy + 0.03), (hx + 0.08, hy + 0.14), (hx - 0.05, hy + 0.17), (hx - 0.125, hy + 0.04)]), hc)
                P(C(hx - 0.01, hy + 0.17, 0.035), WHITE)
            elif hat in ("brim", "straw"):
                hc = "#F2D08A" if hat == "straw" else hc
                P(M([(hx - 0.21, hy + 0.045), (hx + 0.21, hy + 0.045), (hx + 0.19, hy + 0.08), (hx - 0.19, hy + 0.08)]), hc)
                P(M([(hx - 0.105, hy + 0.075), (hx + 0.105, hy + 0.075), (hx + 0.085, hy + 0.19), (hx - 0.085, hy + 0.19)]), hc)
            elif hat == "phones":
                P(L([(hx + 0.115 * math.cos(t), hy + 0.02 + 0.125 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], 0.03), hc)
                P(C(hx - 0.06, hy - 0.005, 0.036), hc)
            elif hat == "chef":
                P(M([(hx - 0.1, hy + 0.06), (hx + 0.1, hy + 0.06), (hx + 0.14, hy + 0.2), (hx, hy + 0.26), (hx - 0.14, hy + 0.2)]), WHITE)
            elif hat == "veil":
                P(M([(hx + 0.02, hy + 0.13), (hx - 0.12, hy + 0.08), (hx - 0.26, hy - 0.5), (hx - 0.12, hy - 0.5), (hx - 0.05, hy + 0.0)]), "#FFFFFF")
            elif hat == "crown":
                P(T([(hx - 0.1, hy + 0.08), (hx - 0.12, hy + 0.21), (hx - 0.05, hy + 0.14), (hx, hy + 0.23), (hx + 0.05, hy + 0.14), (hx + 0.12, hy + 0.21), (hx + 0.1, hy + 0.08)]), "#FFD23F")
            elif hat == "mask":
                P(T([(hx - 0.09, hy + 0.045), (hx + 0.105, hy + 0.045), (hx + 0.105, hy - 0.015), (hx - 0.09, hy - 0.015)]), ink)
            # ---------------- near arm and what it holds
            e = near[-1]
            if extra == "bag":
                P(L([(near[1][0], near[1][1]), (0.16, 0.42)], 0.022), sh(c2, 0.3))
                P(T([(0.07, 0.42), (0.25, 0.42), (0.27, 0.22), (0.05, 0.22)]), c2)
            if hold == "guitar" or act == "guitar":
                P(L([(0.03, 0.55), (0.4, 0.83)], 0.035), "#5A3420")
                P(C(-0.02, 0.51, 0.12) + C(0.07, 0.58, 0.085), c2)
                P(C(0.01, 0.535, 0.035), ink)
            P(L(near, 0.075), sl)
            P(C(*e, 0.044), skin)
            if act == "photo":
                P(T([(e[0] - 0.05, e[1] - 0.02), (e[0] + 0.08, e[1] - 0.02), (e[0] + 0.08, e[1] + 0.07), (e[0] - 0.05, e[1] + 0.07)]), ink)
                P(C(e[0] + 0.06, e[1] + 0.025, 0.026), glass)
            elif act == "phone":
                P(T([(e[0] - 0.02, e[1] - 0.05), (e[0] + 0.025, e[1] - 0.05), (e[0] + 0.025, e[1] + 0.06), (e[0] - 0.02, e[1] + 0.06)]), ink)
            elif act == "drink":
                P(T([(e[0] - 0.03, e[1] - 0.04), (e[0] + 0.03, e[1] - 0.04), (e[0] + 0.04, e[1] + 0.05), (e[0] - 0.04, e[1] + 0.05)]), WHITE)
            elif act == "read":
                P(T([(e[0] - 0.13, e[1] - 0.06), (e[0] - 0.01, e[1] - 0.09), (e[0] + 0.11, e[1] - 0.06), (e[0] + 0.11, e[1] + 0.09), (e[0] - 0.01, e[1] + 0.06), (e[0] - 0.13, e[1] + 0.09)]), WHITE)
            elif act == "sing":
                P(L([(e[0], e[1]), (e[0] + 0.03, e[1] + 0.05)], 0.05), ink)
            elif act == "sweep":
                P(L([(0.16, 0.78), (0.26, 0.05)], 0.03), wood)
                P(T([(0.2, 0.09), (0.32, 0.09), (0.37, 0.0), (0.17, 0.0)]), a3)
            if hold == "box":
                P(T([(0.12, 0.5), (0.42, 0.5), (0.42, 0.76), (0.12, 0.76)]), "#D8A868")
                P(T([(0.24, 0.5), (0.3, 0.5), (0.3, 0.76), (0.24, 0.76)]), "#F2D8A0")
            elif hold == "gift":
                gc = ch([a1, a2, a4])
                P(T([(0.12, 0.52), (0.4, 0.52), (0.4, 0.76), (0.12, 0.76)]), gc)
                P(T([(0.23, 0.52), (0.29, 0.52), (0.29, 0.76), (0.23, 0.76)]), WHITE)
                P(C(0.21, 0.79, 0.045, 0.03) + C(0.31, 0.79, 0.045, 0.03), WHITE)
            elif hold == "bucket":
                P(L([(e[0] - 0.08, e[1] - 0.14), (e[0], e[1]), (e[0] + 0.08, e[1] - 0.14)], 0.016), ink)
                P(C(e[0], e[1] - 0.2, 0.1, 0.09), "#F2802A")
                P(C(e[0] - 0.035, e[1] - 0.18, 0.017) + C(e[0] + 0.035, e[1] - 0.18, 0.017), ink)
            elif hold == "tray":
                P(T([(0.1, 0.62), (0.42, 0.62), (0.42, 0.655), (0.1, 0.655)]), WHITE)
                P(C(0.2, 0.7, 0.045), a1)
                P(C(0.32, 0.7, 0.045), a3)
            elif hold == "umbrella":
                P(L([(e[0], e[1] - 0.05), (e[0] + 0.01, 1.36)], 0.025), ink)
                P(T([(e[0] + 0.33 * math.cos(math.pi * i / 16), 1.2 + 0.24 * math.sin(math.pi * i / 16)) for i in range(17)]), c2)
                P(T([(e[0] + 0.11 * math.cos(math.pi * i / 16), 1.2 + 0.24 * math.sin(math.pi * i / 16)) for i in range(17)]), lt(c2))
            elif hold == "balloons":
                for q, (a, b) in enumerate(((0.12, 1.62), (0.3, 1.78), (0.46, 1.6), (0.28, 1.5))):
                    P(L([(e[0], e[1]), (a + 0.0, b - 0.12)], 0.012), ink)
                    P(C(a, b, 0.1, 0.125), acc[q])
            elif hold == "sign":
                P(L([(e[0], e[1] - 0.12), (e[0], 1.42)], 0.03), wood)
                P(T([(e[0] - 0.24, 1.3), (e[0] + 0.24, 1.3), (e[0] + 0.24, 1.62), (e[0] - 0.24, 1.62)]), WHITE)
                kd = int(x * 7 + y * 3) % 3
                if kd == 0:
                    P(T([(e[0] + p * 0.0085, 1.46 + q_ * 0.0085) for p, q_ in ((16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in (TAU * i / 30 for i in range(30)))]), a1)
                elif kd == 1:
                    P(T([(e[0] + p, 1.46 - q_) for p, q_ in _star(0, 0, 0.12, 5, 0.5)]), a3)
                else:
                    for q in (1.38, 1.46, 1.54):
                        P(T([(e[0] - 0.17, q), (e[0] + 0.17, q), (e[0] + 0.17, q + 0.03), (e[0] - 0.17, q + 0.03)]), a2)
            elif hold == "loot":
                P(M([(-0.3, 0.86), (-0.42, 0.74), (-0.36, 0.56), (-0.18, 0.56), (-0.14, 0.74)]), "#D8B878")
                P(T([(-0.3, 0.64), (-0.25, 0.64), (-0.25, 0.76), (-0.3, 0.76)]), ink)
            elif hold == "flowers":
                P(T([(e[0] - 0.03, e[1] - 0.1), (e[0] + 0.03, e[1] - 0.1), (e[0] + 0.08, e[1] + 0.06), (e[0] - 0.08, e[1] + 0.06)]), WHITE)
                for q, (a, b) in enumerate(((-0.06, 0.1), (0.0, 0.14), (0.06, 0.1), (0.0, 0.07))):
                    P(C(e[0] + a, e[1] + b, 0.045), acc[(q + 1) % 5])
            elif hold == "horn":
                P(T([(e[0] - 0.04, e[1] - 0.02), (e[0] + 0.02, e[1] - 0.05), (e[0] + 0.22, e[1] - 0.09), (e[0] + 0.22, e[1] + 0.13), (e[0] + 0.02, e[1] + 0.05)]), a3)
            elif hold == "ice":
                P(T([(e[0] - 0.03, e[1] + 0.07), (e[0] + 0.03, e[1] + 0.07), (e[0], e[1] - 0.04)]), "#E8A860")
                P(C(e[0], e[1] + 0.1, 0.045), a1)
            elif hold == "cane":
                P(L([(e[0], e[1]), (e[0] + 0.02, 0.02)], 0.026), wood)
            if cos == "sheet":                                                # a child under a sheet
                parts = parts[:2]
                P(M([(0.0, 1.08), (0.13, 1.0), (0.17, 0.75), (0.26, 0.24), (0.14, 0.17), (0.04, 0.24), (-0.07, 0.16), (-0.17, 0.24), (-0.27, 0.17), (-0.17, 0.75), (-0.13, 1.0)], 6), "#F6F4FF")
                for a in (0.0, 0.08):
                    P(C(a, 0.92, 0.028, 0.04), ink)
                if hold == "bucket":
                    P(C(0.24, 0.44, 0.1, 0.09), "#F2802A")
                    P(C(0.21, 0.46, 0.017) + C(0.28, 0.46, 0.017), ink)
            o_ = I.lw * 0.62 * k.U
            for S, _c in parts:
                if S:
                    k.put(_off(S, o_, pc.JT_ROUND), ink)
            for S, c in parts:
                if S:
                    k.put(S, c)
        r = 0.17
        add(x - r, y - r, z, x + r, y + r, z + h * 1.15 + jump, draw)

    def dog(x, y, z=z0, c=None, f=None):
        c, f = c or ch(["#C88A4A", "#F2E4CC", "#5A4034", "#E8E8E8", "#2A2628"]), f or ch([1, -1])

        def draw():
            u, w = I.p(x, y, z)
            q = 0.42 * s
            T = lambda pts, n=5: k.poly([(u + f * a * q, w - b * q) for a, b in smooth(pts, True, n)])
            A = T([(-0.5, 0.42), (0.35, 0.45), (0.45, 0.7), (0.4, 0.95), (0.62, 1.02), (0.95, 0.85), (0.92, 0.7), (0.62, 0.62), (0.5, 0.3), (-0.5, 0.25)]) + sum((pen(k, [(u + f * a * q, w - 0.35 * q), (u + f * a * q, w - 0.04 * q)], 0.15 * q) for a in (-0.42, -0.24, 0.24, 0.42)), []) + pen(k, [(u - f * 0.5 * q, w - 0.42 * q), (u - f * 0.78 * q, w - 0.78 * q)], 0.13 * q)
            A = fix(A)
            k.put(k.ell(u, w, 0.6 * q, 0.16 * q), mix(walk, ink, 0.3))
            k.put(_off(A, I.lw * 0.6 * k.U, pc.JT_ROUND), ink)
            k.put(A, c)
            k.put(T([(0.4, 0.95), (0.5, 0.62), (0.32, 0.66)]), sh(c, 0.3))
        add(x - 0.2, y - 0.12, z, x + 0.2, y + 0.12, z + 0.45, draw)

    # ================================================================ street furniture and vehicles
    def tree(x, y, q=1.0, z=z0, c=None, kind="round"):
        kind = "fir" if snow else "bare" if eve and kind == "round" and rng.random() < 0.7 else kind
        c = c or ch([lawn, mix(lawn, "#2F8A5A", 0.5), mix(lawn, a3, 0.25)])

        def draw():
            I.line([(x, y, z), (x, y, z + 0.75 * q)], 3.6 * q)
            u, w = I.p(x, y, z + 1.05 * q)
            r = 0.46 * q * s
            if kind == "bare":
                u, w = I.p(x, y, z)
                r = q * s
                for wd, cc in ((0.0, "#4A3040"),):
                    A = [t for P_, wt in (([(0, 0), (0.04, 0.6), (-0.02, 1.0)], 0.13), ([(0.02, 0.6), (0.3, 0.95), (0.34, 1.3)], 0.07), ([(0.0, 0.8), (-0.3, 1.1), (-0.32, 1.42)], 0.07), ([(-0.02, 1.0), (0.1, 1.4), (0.04, 1.65)], 0.06), ([(0.24, 0.88), (0.55, 1.0)], 0.045), ([(-0.22, 1.02), (-0.52, 1.08)], 0.045), ([(-0.02, 0.95), (-0.1, 1.5)], 0.05)) for t in pen(k, [(u + a * r, w - b * r) for a, b in P_], wt * r)]
                    A = fix(A)
                    k.put(_off(A, I.lw * 0.6 * k.U, pc.JT_ROUND), ink)
                    k.put(A, cc)
                return
            if kind == "fir":
                for i in range(3):
                    A = k.poly([(u - r * (1.05 - 0.22 * i), w + r * (0.7 - 0.62 * i)), (u + r * (1.05 - 0.22 * i), w + r * (0.7 - 0.62 * i)), (u, w - r * (0.55 + 0.62 * i))])
                    k.put(_off(A, I.lw * 0.6 * k.U, pc.JT_ROUND), ink)
                    k.put(A, mix(mix(c, ink, 0.2), WHITE, 0.1 * i))
                    if snow:
                        hr = r * (1.05 - 0.22 * i)
                        yb, yt = w + r * (0.7 - 0.62 * i), w - r * (0.55 + 0.62 * i)
                        k.put(k.poly([(u, yt), (u + hr * 0.55, yt + (yb - yt) * 0.55), (u + hr * 0.22, yt + (yb - yt) * 0.42), (u, yt + (yb - yt) * 0.6), (u - hr * 0.25, yt + (yb - yt) * 0.42), (u - hr * 0.55, yt + (yb - yt) * 0.55)]), WHITE)
                        for t in (-0.6, 0.0, 0.6):
                            k.put(k.ell(u + t * hr, yb - 0.1 * r, 0.09 * r), acc[(i + int(t * 5)) % 5] if (i + int(t * 5)) % 5 != 3 else a3)
                return
            A = fix(k.ell(u, w, r) + k.ell(u - 0.55 * r, w + 0.3 * r, 0.62 * r) + k.ell(u + 0.6 * r, w + 0.26 * r, 0.6 * r) + k.ell(u + 0.05 * r, w - 0.5 * r, 0.66 * r))
            k.put(_off(A, I.lw * 0.6 * k.U, pc.JT_ROUND), ink)
            k.put(A, sh(c, 0.16))
            k.put(_clip(A, k.ell(u - 0.25 * r, w - 0.35 * r, 1.08 * r), AND), lt(c, 0.12))
        add(x - 0.2, y - 0.2, z, x + 0.2, y + 0.2, z + 1.5 * q, draw)

    def bench(x, y, along="x", c=None):
        w, d = (1.1, 0.34) if along == "x" else (0.34, 1.1)
        c = c or wood
        add(x, y, z0, x + w, y + d, z0 + 0.36, lambda: (B(x, y, z0, w, d, 0.3, sh(c, 0.35)), B(x, y, z0 + 0.3, w, d, 0.06, c)))

    def parasol(x, y, c, z=z0, table=True):
        def draw():
            if table:
                I.tube((x, y, z), 0.36, 0.05, "z", mix(walk, ink, 0.2))
                I.tube((x, y, z), 0.05, 0.5, "z", ink)
                I.tube((x, y, z + 0.5), 0.36, 0.05, "z", WHITE)
            I.line([(x, y, z + 0.5), (x, y, z + 1.45)], 2.0, WHITE)
            u, w = I.p(x, y, z + 1.72)
            r = 0.72 * s
            D = [(u + r * math.cos(TAU * i / 48), w + 0.28 * s + 0.5 * r * math.sin(TAU * i / 48)) for i in range(48)]
            for i in range(8):
                k.put(_off(k.poly([(u, w)] + [D[(i * 6 + j) % 48] for j in range(7)]), I.lw * 0.5 * k.U, pc.JT_ROUND), ink)
            for i in range(8):
                k.put(k.poly([(u, w)] + [D[(i * 6 + j) % 48] for j in range(7)]), c if i % 2 else WHITE)
        add(x - 0.36, y - 0.36, z, x + 0.36, y + 0.36, z + 1.75, draw)

    def lamp(x, y):
        def draw():
            I.line([(x, y, z0), (x, y, z0 + 2.0)], 3.2)
            I.line([(x, y, z0), (x, y, z0 + 2.0)], 1.5, mix(ink, WHITE, 0.4))
            u, w = I.p(x, y, z0 + 2.1)
            k.put(k.ell(u, w, 0.14 * s + I.lw), ink)
            k.put(k.ell(u, w, 0.14 * s), "#FFF0B0")
        add(x - 0.07, y - 0.07, z0, x + 0.07, y + 0.07, z0 + 2.2, draw)

    def crate(x, y, c, z=z0, w=0.42, d=0.34):
        def draw():
            B(x, y, z, w, d, 0.2, wood)
            for i in range(3):
                for j in range(2):
                    u, q = I.p(x + w * (i + 0.5) / 3, y + d * (j + 0.5) / 2, z + 0.24)
                    k.put(k.ell(u, q, 0.085 * s + I.lw * 0.5), ink)
                    k.put(k.ell(u, q, 0.085 * s), c)
        add(x, y, z, x + w, y + d, z + 0.3, draw)

    def truck(x, y, along, c, c2, word=None, siren=False, z=0.0, box_h=1.25, L_=2.9):
        """A lorry or bus: a long body with a cab."""
        P3 = (lambda a, b, q: (x + a, y + b, z + q)) if along == "x" else (lambda a, b, q: (x + b, y + a, z + q))
        bx = lambda a, b, q, w, d, h, c_, top=None: B(*((x + a, y + b) if along == "x" else (x + b, y + a)), z + q, *((w, d) if along == "x" else (d, w)), h, c_, top=top)

        def draw():
            F([P3(-0.05, 0.05, 0.003), P3(L_ + 0.05, 0.05, 0.003), P3(L_ + 0.05, 1.18, 0.003), P3(-0.05, 1.18, 0.003)], sh(road, 0.35), False)
            bx(0, 0.02, 0.2, L_ - 0.75, 1.0, box_h, c)
            bx(L_ - 0.72, 0.05, 0.2, 0.72, 0.94, 0.82, c2)
            sd = "y" if along == "x" else "x"
            for a in (0.45, L_ - 0.4):
                I.disc(P3(a, 1.03, 0.22), 0.22, sd, ink, False)
                I.disc(P3(a, 1.034, 0.22), 0.1, sd, WHITE, False)
            F([P3(L_ - 0.6, 0.994, 0.6), P3(L_ - 0.12, 0.994, 0.6), P3(L_ - 0.12, 0.994, 0.94), P3(L_ - 0.6, 0.994, 0.94)], glass, lw=0.6)
            F([P3(L_ + 0.003, 0.14, 0.6), P3(L_ + 0.003, 0.9, 0.6), P3(L_ + 0.003, 0.9, 0.94), P3(L_ + 0.003, 0.14, 0.94)], glass, lw=0.6)
            for b in (0.2, 0.82):
                I.disc(P3(L_ + 0.004, b, 0.38), 0.07, "x" if along == "x" else "y", "#FFF3B0", lw=0.6)
            F([P3(0.12, 1.023, 0.42), P3(L_ - 0.87, 1.023, 0.42), P3(L_ - 0.87, 1.023, 0.5), P3(0.12, 1.023, 0.5)], c2, False)
            if word and along == "x":
                hh = min(0.5, (L_ - 1.1) / _wide(word, 1.0))
                _sign(I, word, "y", y + 1.024, x + (L_ - 0.75) / 2, z + 0.68, hh, WHITE if luminance(c) < 0.5 else ink)
            elif word:
                hh = min(0.5, (L_ - 1.1) / _wide(word, 1.0))
                _sign(I, word, "x", x + 1.024, y + (L_ - 0.75) / 2, z + 0.68, hh, WHITE if luminance(sh(c)) < 0.5 else ink)
            if siren:
                bx(L_ - 0.5, 0.2, 1.02, 0.2, 0.6, 0.12, "#3F7FF0")
        a, b = (L_, 1.05) if along == "x" else (1.05, L_)
        add(x, y, z, x + a, y + b, z + box_h + 0.2, draw)

    def bus(x, y, along, c):
        P3 = (lambda a, b, q: (x + a, y + b, q)) if along == "x" else (lambda a, b, q: (x + b, y + a, q))

        def draw():
            L_ = 3.9
            F([P3(-0.05, 0.05, 0.003), P3(L_ + 0.05, 0.05, 0.003), P3(L_ + 0.05, 1.18, 0.003), P3(-0.05, 1.18, 0.003)], sh(road, 0.35), False)
            B(x, y, 0.18, *((L_, 1.0) if along == "x" else (1.0, L_)), 1.3, c)
            sd = "y" if along == "x" else "x"
            for i in range(6):
                a = 0.2 + 0.6 * i
                F([P3(a, 1.003, 0.78), P3(a + 0.48, 1.003, 0.78), P3(a + 0.48, 1.003, 1.26), P3(a, 1.003, 1.26)], glass, lw=0.6)
                if rng.random() < 0.7:                                        # passengers
                    u, w = I.p(*P3(a + 0.24, 1.004, 0.93))
                    A = _clip(k.ell(u, w, 0.11 * s, 0.13 * s) + k.poly([(u - 0.15 * s, w + 0.13 * s), (u + 0.15 * s, w + 0.13 * s), (u + 0.12 * s, w + 0.09 * s), (u - 0.12 * s, w + 0.09 * s)]), k.poly([I.p(*P3(a, 1.003, 0.78)), I.p(*P3(a + 0.48, 1.003, 0.78)), I.p(*P3(a + 0.48, 1.003, 1.26)), I.p(*P3(a, 1.003, 1.26))]), AND)
                    if A:
                        k.put(A, ch(SK))
            F([P3(0.1, 1.003, 0.55), P3(L_ - 0.1, 1.003, 0.55), P3(L_ - 0.1, 1.003, 0.64), P3(0.1, 1.003, 0.64)], WHITE, False)
            F([P3(L_ + 0.003, 0.1, 0.72), P3(L_ + 0.003, 0.9, 0.72), P3(L_ + 0.003, 0.9, 1.3), P3(L_ + 0.003, 0.1, 1.3)], glass, lw=0.7)
            for a in (0.75, L_ - 0.75):
                I.disc(P3(a, 1.01, 0.2), 0.21, sd, ink, False)
                I.disc(P3(a, 1.014, 0.2), 0.09, sd, WHITE, False)
        a, b = (3.9, 1.05) if along == "x" else (1.05, 3.9)
        add(x, y, 0, x + a, y + b, 1.5, draw)
    car = lambda x, y, along, kind=None, c=None: _auto(I, x, y, along, kind or ch(["car", "car", "van", "pickup", "open"]), c or ch(acc + [WHITE, walls[0]]), WHITE, glass, ink, 0.0) if on_page(x, y, 0, 0.12) else None

    # ================================================================ houses along the back of a block
    names = rng.sample(SHOPS, len(SHOPS))
    if theme:
        own = ["GIFTS", "COCOA", "CANDY", "TOYLAND", "KNITS", "SKATES", "SWEETS"] if snow else ["POTIONS", "BOO", "CANDY", "MASKS", "BROOMS", "TREATS", "SPELLS"]
        names += rng.sample(own, len(own))
    last = []

    def pt(on, w_, a, q, e=0.0):
        return (a, w_ + e, q) if on == "y" else (w_ + e, a, q)

    def house(x, y, w, d, floors, on, word=None, c=None):
        """A house whose front with the shop looks to y or x."""
        c = c or ch([q for q in walls if q not in last[-3:]])
        last.append(c)
        trim = ch([WHITE, ink, a2, a1] if c != WHITE else [ink, a2])
        aw = ch([q for q in acc if q != c])
        g, fh = 1.9, 1.12                                                     # height of the shop, of a flat
        h = g + fh * floors + 0.12
        roof = ch(["tank", "garden", "party", "snowman", "snowman", "firs", "chimney", "ac"] if snow else ["tank", "party", "ghost", "ghost", "pumpkins", "pumpkins", "witch", "studio"] if eve else ["tank", "garden", "party", "solar", "laundry", "pool", "ac", "studio"])
        fr = (y + d) if on == "y" else (x + w)
        a0, a1_ = (x, x + w) if on == "y" else (y, y + d)
        W_ = a1_ - a0
        word = word if word is not None else (names.pop() if names else "")
        bay = ch(["balcony", "plain", "arch", "boxes", "escape"])

        def draw():
            B(x, y, z0, w, d, h, c)
            col = c if on == "y" else sh(c, 0.34)
            R = lambda u0, q0, u1, q1, cc, e=0.004, lw=0.7: F([pt(on, fr, u0, q0, e), pt(on, fr, u1, q0, e), pt(on, fr, u1, q1, e), pt(on, fr, u0, q1, e)], cc, lw > 0, lw or 1)
            gl = glass if on == "y" else mix(glass, ink, 0.12)
            R(a0, z0, a1_, z0 + g, sh(aw, 0.12) if on == "y" else sh(aw, 0.34), lw=0.8)       # shop front
            dw = 0.62
            dr = a0 + W_ * (0.5 if W_ < 2.2 else 0.72) - dw / 2
            for u0, u1 in ((a0 + 0.16, dr - 0.12), (dr + dw + 0.12, a1_ - 0.16)):
                if u1 - u0 > 0.3:
                    R(u0, z0 + 0.26, u1, z0 + 1.14, WHITE, 0.006)
                    R(u0 + 0.05, z0 + 0.31, u1 - 0.05, z0 + 1.09, gl, 0.007, 0.5)
                    for q0 in (0.34, 0.7):                                    # two shelves of goods
                        n = max(2, int((u1 - u0 - 0.1) / 0.19))
                        R(u0 + 0.06, z0 + q0 - 0.03, u1 - 0.06, z0 + q0, sh(aw, 0.35), 0.009, 0)
                        for i in range(n):
                            a, b = I.p(*pt(on, fr, u0 + 0.1 + (u1 - u0 - 0.2) * (i + 0.5) / n, z0 + q0 + 0.075, 0.01))
                            kd, r = (i + len(last) + int(q0 * 10)) % 3, 0.07 * s
                            k.put(k.ell(a, b, r) if kd == 0 else k.box(a - 0.6 * r, b - 1.5 * r, a + 0.6 * r, b + r, 0.4 * r) if kd == 1 else k.poly([(a - r, b + r), (a + r, b + r), (a, b - 1.3 * r)]), acc[(i * 2 + len(last)) % 5])
            R(dr, z0, dr + dw, z0 + 1.18, WHITE, 0.006)
            R(dr + 0.06, z0, dr + dw - 0.06, z0 + 1.12, sh(aw, 0.5), 0.007, 0.5)
            R(dr + 0.14, z0 + 0.45, dr + dw - 0.14, z0 + 1.02, gl, 0.009, 0)
            if word:
                hh = min(0.42, (W_ - 0.5) / _wide(word, 1.0))
                R(a0 + 0.06, z0 + 1.28, a1_ - 0.06, z0 + 1.28 + 0.56, ink if luminance(ink) < 0.05 else sh(aw, 0.6), 0.008)
                _sign(I, word, on, fr + 0.012, (a0 + a1_) / 2, z0 + 1.28 + (0.56 - hh) / 2, hh, ch([WHITE, a3, "#FFF0C0"]))
            nw = max(2, int(W_ / 0.78))
            for r in range(floors):
                q0 = z0 + g + fh * r + 0.2
                R(a0, q0 - 0.2, a1_, q0 - 0.13, lt(col, 0.3), 0.005, 0)
                for i in range(nw):
                    u = a0 + W_ * (i + 0.5) / nw
                    ww = 0.25
                    lit = rng.random() < (0.62 if name in ("Evening", "Winter Night", "Purple Night", "Orange Dusk") else 0.9)
                    gg = gl if lit else mix(gl, ink, 0.55)
                    if bay == "arch":
                        F([pt(on, fr, u - ww, q0, 0.006), pt(on, fr, u + ww, q0, 0.006)] + [pt(on, fr, u + ww * math.cos(math.pi * j / 10), q0 + 0.46 + ww * math.sin(math.pi * j / 10), 0.006) for j in range(11)], gg, lw=0.9)
                    else:
                        R(u - ww - 0.04, q0 - 0.03, u + ww + 0.04, q0 + 0.72, trim, 0.006, 0.6)
                        R(u - ww, q0 + 0.01, u + ww, q0 + 0.68, gg, 0.008, 0.4)
                        F([pt(on, fr, u - ww + 0.05, q0 + 0.02, 0.009), pt(on, fr, u - ww + 0.18, q0 + 0.02, 0.009), pt(on, fr, u + 0.12, q0 + 0.67, 0.009), pt(on, fr, u - 0.01, q0 + 0.67, 0.009)], lt(gg, 0.45), False)
                    t = rng.random()
                    if t < 0.3 and lit:                                       # somebody looks out
                        a, b = I.p(*pt(on, fr, u, q0 + 0.26, 0.01))
                        Cl = k.poly([I.p(*pt(on, fr, u + p, q0 + q_, 0.01)) for p, q_ in ((-ww, 0.0), (ww, 0.0), (ww, 0.7), (-ww, 0.7))])
                        A1, A2 = _clip(k.ell(a, b + 0.2 * s, 0.17 * s, 0.13 * s), Cl, AND), _clip(k.ell(a, b, 0.1 * s, 0.115 * s), Cl, AND)
                        A3 = _clip(k.ell(a, b - 0.05 * s, 0.11 * s, 0.085 * s), Cl, AND)
                        for A, cc in ((A1, ch(acc)), (A2, ch(SK)), (A3, ch(HR))):
                            if A:
                                k.put(_off(A, I.lw * 0.35 * k.U, pc.JT_ROUND), ink)
                                k.put(A, cc)
                    elif t < 0.38 and bay != "arch":                                            # curtains
                        R(u - ww + 0.01, q0 + 0.02, u - ww + 0.14, q0 + 0.66, a1, 0.01, 0)
                        R(u + ww - 0.14, q0 + 0.02, u + ww - 0.01, q0 + 0.66, a1, 0.01, 0)
                    if bay == "boxes" and i % 2 == r % 2:                     # flower boxes
                        for j in range(5):
                            a, b = I.p(*pt(on, fr, u - ww + 0.12 * j, q0 + 0.02, 0.05))
                            k.put(k.ell(a, b, 0.075 * s), (a1, lawn, a3, lawn, a5)[j])
                        R(u - ww - 0.05, q0 - 0.12, u + ww + 0.05, q0 + 0.0, "#B0603A", 0.05, 0.5)
            if bay == "balcony":
                for r in range(1, floors):                                    # never in front of the shop sign
                    q0 = z0 + g + fh * r + 0.12
                    u0, u1 = (a0 + 0.12, a0 + W_ * 0.5) if r % 2 else (a0 + W_ * 0.5, a1_ - 0.12)
                    F([pt(on, fr, u0, q0, 0.0), pt(on, fr, u1, q0, 0.0), pt(on, fr, u1, q0, 0.42), pt(on, fr, u0, q0, 0.42)], lt(col, 0.35))
                    F([pt(on, fr, u0, q0 - 0.07, 0.42), pt(on, fr, u1, q0 - 0.07, 0.42), pt(on, fr, u1, q0, 0.42), pt(on, fr, u0, q0, 0.42)], sh(col, 0.2))
                    n = int((u1 - u0) / 0.11)
                    if rng.random() < 0.6:                                    # a person or washing on it
                        a, b = I.p(*pt(on, fr, (u0 + u1) / 2, q0 + 0.52, 0.3))
                        for A, cc in ((k.ell(a, b + 0.24 * s, 0.13 * s, 0.24 * s), ch(acc)), (k.ell(a, b - 0.05 * s, 0.1 * s, 0.115 * s), ch(SK)), (k.ell(a, b - 0.11 * s, 0.108 * s, 0.075 * s), ch(HR))):
                            k.put(_off(A, I.lw * 0.4 * k.U, pc.JT_ROUND), ink)
                            k.put(A, cc)
                    for i in range(n + 1):
                        u = u0 + (u1 - u0) * i / n
                        I.line([pt(on, fr, u, q0, 0.42), pt(on, fr, u, q0 + 0.4, 0.42)], 0.7)
                    I.line([pt(on, fr, u0, q0 + 0.4, 0.0), pt(on, fr, u0, q0 + 0.4, 0.42), pt(on, fr, u1, q0 + 0.4, 0.42), pt(on, fr, u1, q0 + 0.4, 0.0)], 1.4)
            elif bay == "escape" and floors > 1:                              # fire stairs that zigzag
                u0, u1 = a0 + 0.2, a0 + 1.25
                for r in range(1, floors):
                    q0 = z0 + g + fh * r + 0.12
                    F([pt(on, fr, u0, q0, 0.0), pt(on, fr, u1, q0, 0.0), pt(on, fr, u1, q0, 0.3), pt(on, fr, u0, q0, 0.3)], mix(ink, WHITE, 0.25), lw=0.6)
                    I.line([pt(on, fr, u0, q0 + 0.36, 0.3), pt(on, fr, u1, q0 + 0.36, 0.3)], 1.0)
                    if r < floors - 1:
                        L_ = ((u0 + 0.1, q0), (u1 - 0.1, q0 + fh)) if r % 2 else ((u1 - 0.1, q0), (u0 + 0.1, q0 + fh))
                        for e in (0.12, 0.28):
                            I.line([pt(on, fr, L_[0][0], L_[0][1], e), pt(on, fr, L_[1][0], L_[1][1], e)], 1.0)
                        for j in range(1, 7):
                            u, q = L_[0][0] + (L_[1][0] - L_[0][0]) * j / 7, L_[0][1] + (L_[1][1] - L_[0][1]) * j / 7
                            I.line([pt(on, fr, u, q, 0.12), pt(on, fr, u, q, 0.28)], 0.9)
            # the other visible side: windows, or a big painting
            o2, f2 = ("x", x + w) if on == "y" else ("y", y + d)
            b0, b1 = (y, y + d) if on == "y" else (x, x + w)
            cs = sh(c, 0.34) if o2 == "x" else c
            if rng.random() < 0.4 and floors > 1 and b1 - b0 > 1.8:
                q0, q1 = z0 + 0.5, z0 + h - 0.45
                F([pt(o2, f2, b0 + 0.25, q0, 0.004), pt(o2, f2, b1 - 0.25, q0, 0.004), pt(o2, f2, b1 - 0.25, q1, 0.004), pt(o2, f2, b0 + 0.25, q1, 0.004)], a2 if c != a2 else a4, lw=0.8)
                cb, cq, r = (b0 + b1) / 2, (q0 + q1) / 2, min((b1 - b0) / 2 - 0.4, 0.95)
                O = lambda rr, du=0.0, dq=0.0, n=30: [pt(o2, f2, cb + du + rr * math.cos(TAU * i / n), cq + dq + rr * math.sin(TAU * i / n), 0.006) for i in range(n)]
                t = rng.randrange(4)
                if t == 0:
                    for rr, cc in ((r, WHITE), (r * 0.62, a1), (r * 0.34, ink)):
                        F(O(rr), cc, False)
                elif t == 1:
                    F([pt(o2, f2, cb + p, cq - q_, 0.006) for p, q_ in _star(0, 0, r, 5, 0.5)], a3, False)
                elif t == 2:
                    F(O(r, 0, 0.1), a3, False)
                    for i in range(3):
                        F([pt(o2, f2, b0 + 0.27 + (b1 - b0 - 0.54) * j / 16, cq - 0.35 - 0.24 * i + 0.09 * math.sin(j * 0.9 + i), 0.007) for j in range(17)] + [pt(o2, f2, b1 - 0.27, q0 + 0.02, 0.007), pt(o2, f2, b0 + 0.27, q0 + 0.02, 0.007)], (a1, WHITE, a5)[i], False)
                else:
                    F([pt(o2, f2, cb + r * 0.062 * 16 * math.sin(tt) ** 3, cq + r * 0.062 * (13 * math.cos(tt) - 5 * math.cos(2 * tt) - 2 * math.cos(3 * tt) - math.cos(4 * tt)), 0.006) for tt in (TAU * i / 40 for i in range(40))], a1, False)
            else:
                nn = max(1, int((b1 - b0) / 0.95))
                for r in range(floors + 1):
                    q0 = z0 + 0.45 if r == 0 else z0 + g + fh * (r - 1) + 0.2
                    for i in range(nn):
                        u = b0 + (b1 - b0) * (i + 0.5) / nn
                        gg = mix(glass, ink, 0.12 if rng.random() < 0.75 else 0.55)
                        F([pt(o2, f2, u - 0.24, q0, 0.004), pt(o2, f2, u + 0.24, q0, 0.004), pt(o2, f2, u + 0.24, q0 + 0.66, 0.004), pt(o2, f2, u - 0.24, q0 + 0.66, 0.004)], gg, lw=0.8)
                        I.line([pt(o2, f2, u, q0, 0.005), pt(o2, f2, u, q0 + 0.66, 0.005)], 0.7)
            del cs
            # roof
            t = z0 + h
            F([(x, y, t), (x + w, y, t), (x + w, y + d, t), (x, y + d, t)], lt(c, 0.35))
            F([(x + 0.12, y + 0.12, t), (x + w - 0.12, y + 0.12, t), (x + w - 0.12, y + d - 0.12, t), (x + 0.12, y + d - 0.12, t)], mix(lt(c, 0.1), ink, 0.24), lw=0.7)
            F([(x + 0.12, y + 0.26, t), (x + w - 0.12, y + 0.26, t), (x + w - 0.12, y + d - 0.12, t), (x + 0.12, y + d - 0.12, t)], "#FFFFFF" if snow else mix(walk, c, 0.3) if roof != "garden" else lawn, False)
            if snow:                                                          # snow hangs over the edge, lights below it
                for q, ff, b0, b1 in (("y", y + d, x, x + w), ("x", x + w, y, y + d)):
                    n = max(6, int((b1 - b0) * 7))
                    ph = b0 * 3.1
                    E = [(b0 + (b1 - b0) * i / n, t - 0.1 - 0.075 * abs(math.sin(i * 1.05 + ph)) - 0.05 * (i % 3 == 0)) for i in range(n + 1)]
                    F([pt(q, ff, b0, t, 0.006), *[pt(q, ff, a, b, 0.006) for a, b in smooth(E, False, 3)], pt(q, ff, b1, t, 0.006)], "#FFFFFF" if q == "y" else "#D8E4F4", lw=0.7)
                F([(x, y, t + 0.001), (x + w, y, t + 0.001), (x + w, y + d, t + 0.001), (x, y + d, t + 0.001)], "#FFFFFF", lw=0.8)
                F([(x + 0.12, y + 0.12, t + 0.002), (x + w - 0.12, y + 0.12, t + 0.002), (x + w - 0.12, y + 0.26, t + 0.002), (x + 0.12, y + 0.26, t + 0.002)], "#D8E4F4", False)
                n = max(5, int(W_ / 0.17))
                E = [(a0 + W_ * i / n, z0 + g - 0.03 - 0.0 * i) for i in range(n + 1)]
                I.line([pt(on, fr, a, b, 0.013) for a, b in E], 0.7)
                for i, (a, b) in enumerate(E):
                    u, q = I.p(*pt(on, fr, a, b - 0.02, 0.013))
                    k.put(k.ell(u, q, 0.042 * s), ("#FFE36A", a1, a4, a2)[i % 4])
                u, q = I.p(*pt(on, fr, dr + dw / 2, z0 + 0.92, 0.012))        # a wreath
                k.put(k.ell(u, q, 0.145 * s), ink)
                k.put(k.ell(u, q, 0.13 * s), "#1F7A4E")
                k.put(k.ell(u, q, 0.06 * s), gl)
                k.put(k.ell(u, q + 0.11 * s, 0.05 * s), "#D8303A")
            if eve:                                                           # cobwebs, and bats on the wall
                e0, e1 = a0 + 0.02, z0 + h - 0.04
                for i in range(4):
                    a = -math.pi / 2 * i / 3
                    I.line([pt(on, fr, e0, e1, 0.012), pt(on, fr, e0 + 0.62 * math.cos(a), e1 + 0.62 * math.sin(a), 0.012)], 0.9, "#F4F2FF")
                for rr in (0.22, 0.38, 0.54):
                    I.line([pt(on, fr, e0 + rr * (1 if i % 2 == 0 else 0.86) * math.cos(-math.pi / 2 * i / 6), e1 + rr * (1 if i % 2 == 0 else 0.86) * math.sin(-math.pi / 2 * i / 6), 0.012) for i in range(7)], 0.8, "#F4F2FF")
        add(x, y, z0, x + w, y + d, z0 + h, draw)
        # an awning over the shop windows
        if rng.random() < 0.72:
            def awn():
                n = max(4, round((W_ - 0.2) / 0.26))
                for i in range(n):
                    u0, u1 = a0 + 0.1 + (W_ - 0.2) * i / n, a0 + 0.1 + (W_ - 0.2) * (i + 1) / n
                    cc = aw if i % 2 else WHITE
                    cc = sh(cc, 0.14) if on == "x" else cc
                    F([pt(on, fr, u0, z0 + 1.27, 0.0), pt(on, fr, u1, z0 + 1.27, 0.0), pt(on, fr, u1, z0 + 1.04, 0.42), pt(on, fr, u0, z0 + 1.04, 0.42)], cc, lw=0.5)
                    F([pt(on, fr, u0, z0 + 1.04, 0.42)] + [pt(on, fr, u0 + (u1 - u0) * j / 6, z0 + 0.96 - 0.05 * math.sin(math.pi * j / 6), 0.42) for j in range(7)] + [pt(on, fr, u1, z0 + 1.04, 0.42)], sh(cc, 0.1), lw=0.5)
            if on == "y":
                add(x + 0.1, fr + 0.001, z0 + 0.95, x + w - 0.1, fr + 0.42, z0 + 1.27, awn)
            else:
                add(fr + 0.001, y + 0.1, z0 + 0.95, fr + 0.42, y + d - 0.1, z0 + 1.27, awn)
        # life on the roof
        t, mx, my = z0 + h, x + w / 2, y + d / 2
        fl = {"floor": mix(walk, c, 0.3)}
        if roof == "tank":
            def tank():
                for a, b in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)):
                    I.line([(mx + a, my + b, t), (mx + a, my + b, t + 0.55)], 2.2)
                I.tube((mx, my, t + 0.5), 0.5, 0.85, "z", wood)
                I.tube((mx, my, t + 1.35), 0.55, 0.38, "z", a1, r2=0.03)
            add(mx - 0.5, my - 0.5, t, mx + 0.5, my + 0.5, t + 1.75, tank)
        elif roof == "snowman":
            snowman(mx + 0.1, my - 0.1, 0.95, t)
            folk(mx - 0.55, my + 0.45, ch(["cheer", "point", "photo"]), t, floor="#FFFFFF", kid=True)
        elif roof == "firs":
            for a, b in ((0.28, 0.3), (0.7, 0.35), (0.35, 0.75)):
                tree(x + w * a, y + d * b, 0.8, t)
        elif roof == "chimney":                                               # he is on his way in
            add(mx - 0.3, my - 0.55, t, mx + 0.3, my - 0.05, t + 0.75, lambda: (B(mx - 0.3, my - 0.55, t, 0.6, 0.5, 0.65, "#B8604A"), B(mx - 0.35, my - 0.6, t + 0.65, 0.7, 0.6, 0.1, "#FFFFFF")))
            folk(mx - 0.1, my + 0.35, "wave", t, top="#D8303A", legs="#D8303A", wear="coat", hat="santa", beard="#FFFFFF", style="bald", extra="pack", floor="#FFFFFF")
            for i in range(2):
                gift(mx + 0.35, my + 0.2 + 0.45 * i, (a2, a4)[i], WHITE, 0.3, 0.26, t)
        elif roof == "ghost":
            ghost(mx + 0.2, my - 0.1, t + 0.25)
            pumpkin(x + w * 0.25, y + d * 0.75, 0.24, t)
        elif roof == "pumpkins":
            for a, b, q in ((0.3, 0.35, 0.3), (0.72, 0.4, 0.24), (0.5, 0.75, 0.36)):
                pumpkin(x + w * a, y + d * b, q, t)
        elif roof == "witch":
            folk(mx, my, "wave", t, hat="witch", wear="dress", top="#4A2F7A", style="long", extra=None, costume=None, **fl)
            pumpkin(x + w * 0.75, y + d * 0.75, 0.22, t)
        elif roof == "garden":
            for a, b in ((0.3, 0.3), (0.72, 0.28), (0.3, 0.72)):
                tree(x + w * a, y + d * b, 0.75, t)
            folk(x + w * 0.7, y + d * 0.72, "sweep", t, hat="beanie" if snow else "straw", floor="#FFFFFF" if snow else lawn)
        elif roof == "party":
            parasol(x + w * 0.32, y + d * 0.35, a2, t)
            for a, b, q in ((0.72, 0.35, "dance"), (0.3, 0.76, "drink"), (0.72, 0.75, "cheer")):
                folk(x + w * a, y + d * b, q, t, **fl)
        elif roof == "solar":
            def sol():
                for j in range(2):
                    for i in range(max(1, int((w - 0.5) / 0.75))):
                        a, b = x + 0.3 + 0.75 * i, y + 0.45 + 0.85 * j
                        if b + 0.5 < y + d:
                            F([(a, b, t + 0.36), (a + 0.62, b, t + 0.36), (a + 0.62, b + 0.5, t + 0.06), (a, b + 0.5, t + 0.06)], "#2F4F9A", lw=0.8)
                            I.line([(a + 0.31, b, t + 0.36), (a + 0.31, b + 0.5, t + 0.06)], 0.6, WHITE)
                            I.line([(a, b + 0.25, t + 0.21), (a + 0.62, b + 0.25, t + 0.21)], 0.6, WHITE)
            add(x + 0.3, y + 0.45, t, x + w - 0.2, y + d - 0.15, t + 0.4, sol)
        elif roof == "laundry":
            def wash():
                for b in (0.35, 0.7):
                    yy = y + d * b
                    for a in (x + 0.3, x + w - 0.3):
                        I.line([(a, yy, t), (a, yy, t + 0.85)], 1.6)
                    I.line([(x + 0.3, yy, t + 0.82), (x + w - 0.3, yy, t + 0.82)], 0.8)
                    n = int((w - 0.8) / 0.34)
                    for i in range(n):
                        a = x + 0.42 + 0.34 * i
                        F([(a, yy, t + 0.82), (a + 0.24, yy, t + 0.82), (a + 0.24, yy, t + 0.4 - 0.1 * (i % 2)), (a, yy, t + 0.4 - 0.1 * (i % 2))], (acc + [WHITE])[(i * 2 + int(b * 10)) % 6], lw=0.6)
            add(x + 0.3, y + d * 0.35, t, x + w - 0.3, y + d * 0.7 + 0.01, t + 0.86, wash)
            folk(x + w * 0.5, y + d * 0.88, "cheer", t, **fl)
        elif roof == "pool":
            add(x + 0.3, y + 0.35, t, x + w - 0.3, y + d - 0.6, t + 0.01, lambda: (F([(x + 0.3, y + 0.35, t + 0.002), (x + w - 0.3, y + 0.35, t + 0.002), (x + w - 0.3, y + d - 0.6, t + 0.002), (x + 0.3, y + d - 0.6, t + 0.002)], WHITE), F([(x + 0.42, y + 0.47, t + 0.003), (x + w - 0.42, y + 0.47, t + 0.003), (x + w - 0.42, y + d - 0.72, t + 0.003), (x + 0.42, y + d - 0.72, t + 0.003)], water, lw=0.6), I.disc((x + w * 0.4, y + d * 0.4, t + 0.01), 0.25, "z", a1, lw=0.7), I.disc((x + w * 0.4, y + d * 0.4, t + 0.012), 0.12, "z", water, lw=0.6)))
            folk(x + w * 0.7, y + d - 0.35, "jump", t, wear="shorts", **fl)
        elif roof == "studio":                                                # somebody paints up here
            def easel():
                I.line([(mx - 0.25, my, t), (mx, my - 0.1, t + 1.0), (mx + 0.25, my, t)], 1.6, wood)
                F([(mx - 0.3, my + 0.02, t + 0.35), (mx + 0.3, my + 0.02, t + 0.35), (mx + 0.3, my + 0.02, t + 0.9), (mx - 0.3, my + 0.02, t + 0.9)], WHITE)
                F([(mx - 0.22, my + 0.022, t + 0.42), (mx + 0.22, my + 0.022, t + 0.42), (mx + 0.05, my + 0.022, t + 0.8)], a1, False)
            add(mx - 0.3, my - 0.1, t, mx + 0.3, my + 0.03, t + 1.0, easel)
            folk(mx + 0.1, my + 0.55, "point", t, f=-1, **fl)
        else:
            for a, b in ((0.3, 0.3), (0.7, 0.65)):
                xx, yy = x + w * a, y + d * b
                add(xx - 0.3, yy - 0.26, t, xx + 0.3, yy + 0.26, t + 0.4, lambda xx=xx, yy=yy: (B(xx - 0.3, yy - 0.26, t, 0.6, 0.52, 0.4, lt(ink, 0.75)), I.disc((xx, yy, t + 0.402), 0.18, "z", mix(ink, WHITE, 0.35), lw=0.6)))
            folk(x + w * 0.3, y + d * 0.78, ch(["photo", "phone", "wave"]), t, **fl)

    def terrace(x, y, bank=False, tall=False):
        """The L of houses at the back of a block."""
        u = x + 0.15
        end = x + BL - 0.15
        i = 0
        while u < end - 1.2:
            w = min(end - u, v(2.1, 2.7))
            if end - u - w < 1.6:
                w = end - u
                if w > 3.4:
                    w = w / 2
            house(u, y + 0.15, w, 2.3, ch([0, 1, 1, 2, 2, 3]), "y", "BANK" if bank and i == 1 else "" if tall and i == 0 else None, "#F2EAD8" if bank and i == 1 else None)
            u += w
            i += 1
        if rng.random() < 0.5 and not tall:
            house(x + 0.15, y + 2.5, 2.1, 2.25, ch([0, 1, 1, 2]), "x")
            return 2.4
        return 0.2

    # ================================================================ what happens on the square in front
    def stage(x, y):
        """A band and people who dance."""
        solid(x + 0.2, y, z0, 3.0, 1.5, 0.3, sh(a5, 0.2), lt(wood, 0.2))
        for a in (0.25, 2.65):
            add(x + a, y + 0.1, z0 + 0.3, x + a + 0.5, y + 0.6, z0 + 1.6, lambda a=a: (B(x + a, y + 0.1, z0 + 0.3, 0.5, 0.5, 1.3, mix(ink, WHITE, 0.12)), [(I.disc((x + a + 0.25, y + 0.603, z0 + q), r, "y", mix(ink, WHITE, 0.35), lw=0.6), I.disc((x + a + 0.25, y + 0.606, z0 + q), r * 0.5, "y", a1, False)) for q, r in ((0.62, 0.18), (1.08, 0.18), (1.42, 0.1))]))

        def drums():
            I.tube((x + 1.45, y + 0.35, z0 + 0.3), 0.17, 0.3, "z", a1, cap=WHITE)
            I.tube((x + 1.95, y + 0.35, z0 + 0.3), 0.17, 0.3, "z", a1, cap=WHITE)
            I.disc((x + 1.7, y + 0.52, z0 + 0.53), 0.23, "y", a1)
            I.disc((x + 1.7, y + 0.524, z0 + 0.53), 0.19, "y", WHITE, False)
            for a in (1.3, 2.1):
                I.line([(x + a, y + 0.4, z0 + 0.3), (x + a, y + 0.4, z0 + 0.85)], 1.0)
                I.disc((x + a, y + 0.4, z0 + 0.86), 0.17, "z", a3, lw=0.6)
        folk(x + 1.7, y + 0.16, "cheer", z0 + 0.3, hat=None)
        add(x + 1.25, y + 0.3, z0 + 0.3, x + 2.2, y + 0.53, z0 + 0.9, drums)
        folk(x + 1.05, y + 1.05, "guitar", z0 + 0.3, extra=None, style="long")
        folk(x + 1.75, y + 1.15, "sing", z0 + 0.3, extra=None, wear=ch(["dress", "suit"]))
        folk(x + 2.45, y + 1.05, "guitar", z0 + 0.3, extra=None, hat="brim")
        for i in range(13):
            folk(x + 0.3 + (i % 5) * 0.75 + v(-0.1, 0.1), y + 2.1 + (i // 5) * 0.8 + v(-0.1, 0.1), ch(["dance", "cheer", "dance", "jump", "photo", "wave"]), kid=rng.random() < 0.15)

    def market(x, y):
        for q in range(4):
            a, b = x + 0.1 + 2.0 * (q % 2), y + 0.1 + 2.0 * (q // 2)
            c = acc[q]
            folk(a + 0.8, b + 0.15, ch(["stand", "wave", "point"]), wear="vest", hat=ch(["cap", "straw", None]), extra=None)

            def stall(a=a, b=b, c=c):
                B(a, b + 0.35, z0, 1.6, 0.6, 0.55, wood)
                for i in range(4):
                    cc = (a1, a3, "#7AC74F", "#F2843A")[(i + q) % 4]
                    for j in range(6):
                        u, w = I.p(a + 0.1 + 0.38 * i + 0.11 * (j % 3), b + 0.5 + 0.17 * (j // 3), z0 + 0.62)
                        k.put(k.ell(u, w, 0.075 * s + I.lw * 0.4), ink)
                        k.put(k.ell(u, w, 0.075 * s), cc)
                for e in (0.0, 1.6):
                    I.line([(a + e, b + 0.95, z0), (a + e, b + 0.95, z0 + 1.45)], 1.8, WHITE)
                n = 8
                for i in range(n):
                    u0, u1 = a - 0.08 + 1.76 * i / n, a - 0.08 + 1.76 * (i + 1) / n
                    F([(u0, b + 0.05, z0 + 1.85), (u1, b + 0.05, z0 + 1.85), (u1, b + 1.05, z0 + 1.42), (u0, b + 1.05, z0 + 1.42)], c if i % 2 else WHITE, lw=0.6)
                    F([(u0, b + 1.05, z0 + 1.42), (u1, b + 1.05, z0 + 1.42), (u1, b + 1.05, z0 + 1.3), (u0, b + 1.05, z0 + 1.3)], sh(c if i % 2 else WHITE, 0.12), lw=0.6)
            add(a - 0.08, b + 0.33, z0, a + 1.68, b + 1.05, z0 + 1.86, stall)
        for a, b, act in ((0.6, 1.55, "walk"), (1.5, 1.5, "point"), (2.6, 1.6, "stand"), (3.4, 1.45, "walk"), (0.5, 3.6, "hold"), (1.4, 3.65, "walk"), (2.5, 3.55, "point"), (3.5, 3.6, "stand"), (2.0, 4.2, "walk")):
            folk(x + a, y + b, act, extra=ch(["bag", "bag", "pack"]), hold=ch([None, None, "flowers", "ice"]))
        folk(x + 3.0, y + 4.2, "wheel", extra=None)

    def wedding(x, y):
        def arch():
            L_ = [(x + 1.95 + 0.62 * math.cos(math.pi * i / 20), y + 0.3, z0 + 1.0 + 0.62 * math.sin(math.pi * i / 20)) for i in range(21)]
            I.line([(x + 2.57, y + 0.3, z0), *L_, (x + 1.33, y + 0.3, z0)], 3.0, WHITE)
            for i, p in enumerate([(x + 2.57, y + 0.3, z0 + 0.06 + 0.19 * q) for q in range(5)] + L_[::2] + [(x + 1.33, y + 0.3, z0 + 0.06 + 0.19 * q) for q in range(5)]):
                u, w = I.p(*p)
                k.put(k.ell(u, w, 0.11 * s + I.lw * 0.5), ink)
                k.put(k.ell(u, w, 0.11 * s), (a1, WHITE, lawn, "#FFB8D0")[i % 4])
        add(x + 1.2, y + 0.25, z0, x + 2.7, y + 0.35, z0 + 1.75, arch)
        add(x + 1.6, y + 0.4, z0, x + 2.3, y + 4.4, z0 + 0.002, lambda: F([(x + 1.6, y + 0.4, z0 + 0.001), (x + 2.3, y + 0.4, z0 + 0.001), (x + 2.3, y + 4.4, z0 + 0.001), (x + 1.6, y + 4.4, z0 + 0.001)], a1, lw=0.6))
        folk(x + 1.78, y + 0.8, "hug", f=I.way, top="#23263A", legs="#23263A", wear="suit", hat=None, extra=None, style="short", floor=a1)
        folk(x + 2.12, y + 0.78, "hug", f=-I.way, top=WHITE, wear="dress", hat="veil", extra=None, floor=a1)
        folk(x + 1.95, y + 0.42, "read", top=ink, wear="coat", hat=None, extra=None, floor=a1)
        for r in range(3):
            for i in range(4):
                a = x + (0.3 + 0.62 * i if i < 2 else 1.4 + 0.62 * i)
                b = y + 1.6 + 0.72 * r
                solid(a - 0.17, b - 0.16, z0, 0.34, 0.32, 0.3, WHITE)
                folk(a, b + 0.02, "sit", z0 + 0.02, extra=None, hat=ch([None, None, "brim"]), f=ch([1, -1]))
        folk(x + 3.6, y + 3.9, "photo")
        folk(x + 1.6, y + 4.1, "walk", kid=True, hold="flowers", wear="dress", top="#FFB8D0", floor=a1)
        folk(x + 0.4, y + 4.1, "cheer")
        folk(x + 2.6, y + 4.35, "cheer")

    def film(x, y):
        def back():                                                           # a painted moon on a stand
            B(x + 0.3, y + 0.1, z0, 2.7, 0.12, 1.75, "#1E2450")
            I.disc((x + 2.3, y + 0.223, z0 + 1.35), 0.26, "y", "#FFF0B0", False)
            for i in range(12):
                I.disc((x + 0.5 + (i * 0.73) % 2.3, y + 0.224, z0 + 0.8 + (i * 0.37) % 0.9), 0.028, "y", WHITE, False)
            F([(x + 0.3, y + 0.225, z0 + 0.02)] + [(x + 0.3 + 2.7 * i / 16, y + 0.225, z0 + 0.45 + 0.14 * math.sin(i * 1.1)) for i in range(17)] + [(x + 3.0, y + 0.225, z0 + 0.02)], "#9AA0B8", False)
        add(x + 0.3, y + 0.1, z0, x + 3.0, y + 0.23, z0 + 1.76, back)
        folk(x + 1.2, y + 0.75, "wave", top=WHITE, legs=WHITE, wear="tee", hat="helmet", hatc=WHITE, extra="pack")
        folk(x + 2.0, y + 0.8, "cheer", top="#7AC74F", legs="#7AC74F", hat=None, style="bald", extra=None)

        def cam():
            for a, b in ((-0.25, 0.1), (0.25, 0.1), (0.0, -0.28)):
                I.line([(x + 1.7 + a, y + 2.2 + b, z0), (x + 1.7, y + 2.2, z0 + 0.85)], 1.8)
            B(x + 1.5, y + 1.95, z0 + 0.85, 0.4, 0.5, 0.3, mix(ink, WHITE, 0.15))
            I.tube((x + 1.6, y + 2.05, z0 + 1.27), 0.14, 0.08, "x", mix(ink, WHITE, 0.3))
            I.tube((x + 1.6, y + 2.33, z0 + 1.27), 0.14, 0.08, "x", mix(ink, WHITE, 0.3))
        add(x + 1.45, y + 1.9, z0, x + 1.95, y + 2.5, z0 + 1.45, cam)
        folk(x + 1.75, y + 2.85, "photo", extra=None, hat="cap")
        for a, b, d_ in ((0.45, 1.5, 1), (3.1, 1.5, -1)):                     # lights
            def light(a=a, b=b):
                I.line([(x + a, y + b, z0), (x + a, y + b, z0 + 1.7)], 2.0)
                B(x + a - 0.2, y + b - 0.2, z0 + 1.6, 0.4, 0.3, 0.36, mix(ink, WHITE, 0.2))
                F([(x + a - 0.15, y + b + 0.103, z0 + 1.65), (x + a + 0.15, y + b + 0.103, z0 + 1.65), (x + a + 0.15, y + b + 0.103, z0 + 1.91), (x + a - 0.15, y + b + 0.103, z0 + 1.91)], "#FFF6C0", False)
            add(x + a - 0.2, y + b - 0.2, z0, x + a + 0.2, y + b + 0.12, z0 + 1.98, light)
        solid(x + 2.75, y + 2.6, z0, 0.36, 0.34, 0.32, ink)
        folk(x + 2.9, y + 2.8, "sit", z0 + 0.02, hold="horn", hat="brim", f=-1, beard=True)
        folk(x + 0.6, y + 2.6, "hold", hold="tray")
        folk(x + 0.7, y + 3.6, "phone")
        for a in (1.6, 2.3, 3.0, 3.7):
            folk(x + a, y + 3.9 + v(-0.1, 0.2), ch(["photo", "point", "wave"]))
        def slate(a=x + 0.95, b=y + 1.6):
            pass
        del slate

    def works(x, y):
        """A building site: a pit, a digger, a crane."""
        def pit():
            F([(x + 0.1, y + 0.3, z0 + 0.001), (x + 3.0, y + 0.3, z0 + 0.001), (x + 3.0, y + 2.6, z0 + 0.001), (x + 0.1, y + 2.6, z0 + 0.001)], "#C89A62")
            F([(x + 0.4, y + 0.6, z0 + 0.002), (x + 2.1, y + 0.6, z0 + 0.002), (x + 2.1, y + 2.0, z0 + 0.002), (x + 0.4, y + 2.0, z0 + 0.002)], "#7A5430")
            F([(x + 0.4, y + 0.6, z0 + 0.003), (x + 2.1, y + 0.6, z0 + 0.003), (x + 2.1, y + 0.85, z0 + 0.003), (x + 0.65, y + 0.85, z0 + 0.003), (x + 0.65, y + 2.0, z0 + 0.003), (x + 0.4, y + 2.0, z0 + 0.003)], "#5A3C22", False)
        add(x + 0.1, y + 0.3, z0, x + 3.0, y + 2.6, z0 + 0.004, pit)

        def digger(a=x + 2.35, b=y + 1.2):
            c = "#FFC02E"
            B(a, b, z0, 0.95, 0.24, 0.24, ink)
            B(a, b + 0.5, z0, 0.95, 0.24, 0.24, ink)
            B(a + 0.05, b + 0.06, z0 + 0.24, 0.85, 0.62, 0.42, c)
            B(a + 0.4, b + 0.12, z0 + 0.66, 0.42, 0.5, 0.46, c)
            F([(a + 0.46, b + 0.623, z0 + 0.72), (a + 0.76, b + 0.623, z0 + 0.72), (a + 0.76, b + 0.623, z0 + 1.05), (a + 0.46, b + 0.623, z0 + 1.05)], glass, lw=0.6)
            for w, cc in ((5.4, ink), (3.4, c)):
                I.line([(a + 0.1, b + 0.36, z0 + 0.6), (a - 0.45, b + 0.36, z0 + 1.35), (a - 0.95, b + 0.36, z0 + 0.75)], w, cc)
            F([(a - 0.86, b + 0.5, z0 + 0.82), (a - 1.14, b + 0.5, z0 + 0.62), (a - 1.05, b + 0.5, z0 + 0.36), (a - 0.8, b + 0.5, z0 + 0.5)], mix(ink, WHITE, 0.3))
        add(x + 2.35, y + 1.2, z0, x + 3.3, y + 1.95, z0 + 1.4, digger)
        folk(x + 0.9, y + 1.45, "sweep", hat="hard", wear="vest", top="#F2843A", extra=None, floor="#7A5430")
        folk(x + 1.6, y + 2.3, "point", hat="hard", wear="vest", top="#F2843A", extra=None, floor="#C89A62")
        folk(x + 0.5, y + 2.35, "drink", hat="hard", wear="vest", top="#F2843A", extra=None, floor="#C89A62")
        for i in range(5):                                                    # fence
            a = x + 0.1 + 0.66 * i
            add(a, y + 2.85, z0, a + 0.6, y + 2.93, z0 + 0.62, lambda a=a: (I.line([(a + 0.08, y + 2.89, z0), (a + 0.08, y + 2.89, z0 + 0.5)], 1.6), I.line([(a + 0.52, y + 2.89, z0), (a + 0.52, y + 2.89, z0 + 0.5)], 1.6), B(a, y + 2.85, z0 + 0.36, 0.6, 0.08, 0.26, WHITE), [F([(a + 0.02 + 0.2 * q, y + 2.933, z0 + 0.36), (a + 0.12 + 0.2 * q, y + 2.933, z0 + 0.36), (a + 0.18 + 0.2 * q, y + 2.933, z0 + 0.62), (a + 0.08 + 0.2 * q, y + 2.933, z0 + 0.62)], "#E8404A", False) for q in range(3)]))
        for a, b in ((3.4, 2.4), (3.45, 0.9)):
            add(x + a - 0.12, y + b - 0.12, z0, x + a + 0.12, y + b + 0.12, z0 + 0.42, lambda a=a, b=b: (I.box(x + a - 0.13, y + b - 0.13, z0, 0.26, 0.26, 0.04, ink), I.tube((x + a, y + b, z0 + 0.04), 0.1, 0.36, "z", "#F2702E", r2=0.02)))
        for a, act in ((0.7, "photo"), (1.5, "point"), (2.4, "stand"), (3.3, "drink")):
            folk(x + a, y + 3.5 + v(0, 0.5), act)
        folk(x + 2.0, y + 3.35, "point", kid=True, extra="pack")

    def rescue(x, y):
        """A cat sits in a tree; the fire brigade has come."""
        tree(x + 0.9, y + 0.8, 1.75, c=lawn)

        def cat():
            u, w = I.p(x + 0.9, y + 0.8, z0 + 2.62)
            q = 0.3 * s
            A = fix(k.ell(u, w, 0.55 * q, 0.7 * q) + k.ell(u, w - 0.95 * q, 0.5 * q, 0.44 * q) + k.poly([(u - 0.48 * q, w - 1.0 * q), (u - 0.46 * q, w - 1.6 * q), (u - 0.1 * q, w - 1.3 * q)]) + k.poly([(u + 0.48 * q, w - 1.0 * q), (u + 0.46 * q, w - 1.6 * q), (u + 0.1 * q, w - 1.3 * q)]) + pen(k, [(u + 0.4 * q, w + 0.4 * q), (u + 1.0 * q, w + 0.1 * q), (u + 0.9 * q, w - 0.5 * q)], 0.2 * q))
            k.put(_off(A, I.lw * 0.6 * k.U, pc.JT_ROUND), ink)
            k.put(A, "#F2843A")
            for z in (-1, 1):
                k.put(k.ell(u + z * 0.2 * q, w - 0.98 * q, 0.09 * q), ink)
        add(x + 0.7, y + 0.7, z0 + 2.63, x + 1.1, y + 0.9, z0 + 3.1, cat)

        def ladder():
            for e in (0.0, 0.32):
                I.line([(x + 2.6, y + 1.55 + e, z0 + 1.4), (x + 1.35, y + 0.9 + e, z0 + 2.55)], 1.8, WHITE)
            for i in range(9):
                t = i / 8
                I.line([(x + 2.6 - 1.25 * t, y + 1.55 - 0.65 * t, z0 + 1.4 + 1.15 * t), (x + 2.6 - 1.25 * t, y + 1.87 - 0.65 * t, z0 + 1.4 + 1.15 * t)], 1.3, WHITE)
        truck(x + 1.3, y + 1.35, "x", "#E8363A", "#E8363A", None, True, z0, 0.95)
        add(x + 1.4, y + 1.4, z0 + 1.2, x + 2.65, y + 1.9, z0 + 2.6, ladder)
        folk(x + 1.8, y + 1.55, "cheer", z0 + 1.95, hat="hard", hatc="#E8363A", top="#3A3F52", legs="#3A3F52", wear="stripes", extra=None)
        folk(x + 0.6, y + 2.0, "point", hat="hard", top="#3A3F52", legs="#3A3F52", wear="stripes", extra=None)
        folk(x + 0.3, y + 1.5, "cheer", style="bun", hat=None, legs="#8A94A8", top=a5)
        for i in range(7):
            folk(x + 0.4 + 0.55 * i, y + 3.0 + 0.45 * (i % 2) + v(0, 0.2), ch(["point", "photo", "phone", "stand", "cheer", "point"]), kid=i in (2, 5))
        dog(x + 1.9, y + 3.95, f=I.way)
        folk(x + 1.55, y + 4.05, "stand")

    def robbery(x, y):
        """Somebody runs off with the money."""
        for i, (a, b) in enumerate(((1.0, 1.55), (1.45, 1.25), (1.9, 1.85), (0.55, 1.2), (2.3, 1.5), (1.65, 2.2), (1.15, 0.95))):       # notes in the air
            zz = z0 + 0.05 if i % 2 else z0 + 0.5 + 0.14 * i
            add(x + a, y + b, zz, x + a + 0.2, y + b + 0.12, zz + 0.02, lambda a=a, b=b, zz=zz, i=i: F([(x + a, y + b, zz), (x + a + 0.22, y + b + 0.03, zz + 0.05 * (i % 3)), (x + a + 0.2, y + b + 0.15, zz + 0.03), (x + a - 0.02, y + b + 0.12, zz)], "#7ACB7A", lw=0.7))
        f = I.way
        folk(x + 2.9, y + 1.9, "chase", f=f, top=WHITE, wear="stripes", hat="mask", hold="loot", extra=None, legs=ink)
        folk(x + 2.3, y + 1.2, "chase", f=f, top=WHITE, wear="stripes", hat="mask", hold="loot", extra=None, legs=ink)
        for a, b in ((1.0, 2.35), (0.4, 1.9)):
            folk(x + a, y + b, "chase", f=f, top="#2F4A9A", legs="#23305E", wear="tee", hat="police", extra=None)
        _auto(I, x + 1.35, y + 3.35, "x", "car", WHITE, "#2F4A9A", glass, ink, z0)
        add(x + 1.2, y + 3.1, z0 + 0.92, x + 1.5, y + 3.6, z0 + 1.1, lambda: (B(x + 1.22, y + 3.1, z0 + 0.86, 0.18, 0.25, 0.13, "#E8363A"), B(x + 1.22, y + 3.35, z0 + 0.86, 0.18, 0.25, 0.13, "#3F6FF0")))
        folk(x + 2.9, y + 3.6, "point", top="#2F4A9A", legs="#23305E", wear="tee", hat="police", extra=None)
        folk(x + 3.6, y + 3.1, "cheer", top="#2F4A9A", legs="#23305E", wear="tee", hat="police", extra=None)
        dog(x + 0.0, y + 2.6, c="#5A4034", f=f)
        for a, b, act in ((0.4, 0.55, "cheer"), (1.4, 0.45, "phone"), (3.5, 0.6, "photo"), (3.9, 4.2, "point"), (0.3, 4.2, "phone")):
            folk(x + a, y + b, act)

    def skate(x, y):
        add(x, y, z0, x + 4.0, y + 3.4, z0 + 0.002, lambda: F([(x, y, z0 + 0.001), (x + 4.0, y, z0 + 0.001), (x + 4.0, y + 3.4, z0 + 0.001), (x, y + 3.4, z0 + 0.001)], mix(walk, ink, 0.18)))

        def pipe(a, b, d_, c):
            """A quarter pipe that opens towards x."""
            q = [(a + 1.0 - 1.0 * math.sin(math.pi / 2 * i / 10), z0 + 0.95 * (1 - math.cos(math.pi / 2 * i / 10))) for i in range(11)]
            F([(a - 0.35, b + d_, z0), (a + 1.0, b + d_, z0)] + [(p, b + d_, r) for p, r in q] + [(a - 0.35, b + d_, z0 + 0.95)], c)
            for (p, r), (p2, r2) in zip(q, q[1:]):
                F([(p, b, r), (p, b + d_, r), (p2, b + d_, r2), (p2, b, r2)], mix(WHITE, ink, 0.1 + 0.2 * (r - z0)), False)
            I.line([(p, b + d_, r) for p, r in q], 1.0)
            I.line([(p, b, r) for p, r in q], 0.8)
            F([(a - 0.35, b, z0 + 0.95), (a, b, z0 + 0.95), (a, b + d_, z0 + 0.95), (a - 0.35, b + d_, z0 + 0.95)], lt(c, 0.4))
        add(x + 0.1, y + 0.2, z0, x + 1.45, y + 2.4, z0 + 0.95, lambda: pipe(x + 0.45, y + 0.2, 2.2, a2))
        folk(x + 0.27, y + 0.7, "wave", z0 + 0.95, hat="beanie", hold=None)
        folk(x + 1.1, y + 1.5, "board", z0 + 0.42, hat="cap", extra=None)
        solid(x + 2.2, y + 0.5, z0, 1.5, 0.55, 0.32, a1)
        folk(x + 2.9, y + 0.78, "board", z0 + 0.33, hat="helmet", extra=None)
        folk(x + 2.5, y + 2.0, "board", hat="helmet", extra=None, kid=True)
        folk(x + 3.4, y + 2.4, "scoot", hat="helmet", extra=None, kid=True)
        bench(x + 0.4, y + 3.6)
        folk(x + 0.7, y + 3.72, "sit", z0 + 0.05, hat="phones")
        folk(x + 1.15, y + 3.72, "sit", z0 + 0.05)
        for a, act in ((2.0, "photo"), (2.7, "cheer"), (3.6, "drink")):
            folk(x + a, y + 3.8, act)

    def cinema(x, y):
        def screen():
            for a in (0.4, 3.4):
                I.line([(x + a, y + 0.2, z0), (x + a, y + 0.2, z0 + 0.3)], 3.0)
            B(x + 0.2, y + 0.14, z0 + 0.25, 3.4, 0.12, 1.55, ink)
            F([(x + 0.32, y + 0.263, z0 + 0.35), (x + 3.48, y + 0.263, z0 + 0.35), (x + 3.48, y + 0.263, z0 + 1.7), (x + 0.32, y + 0.263, z0 + 1.7)], "#FFD9A0", False)
            I.disc((x + 1.9, y + 0.264, z0 + 1.02), 0.46, "y", "#F2643D", False)
            F([(x + 0.32, y + 0.265, z0 + 0.35)] + [(x + 0.32 + 3.16 * i / 12, y + 0.265, z0 + 0.66 + 0.2 * abs(math.sin(i * 0.9))) for i in range(13)] + [(x + 3.48, y + 0.265, z0 + 0.35)], "#7A2F5A", False)
            for a in (1.55, 2.2):                                             # two on the hill
                F([(x + a - 0.09, y + 0.267, z0 + 0.8), (x + a + 0.09, y + 0.267, z0 + 0.8), (x + a + 0.06, y + 0.267, z0 + 1.1), (x + a - 0.06, y + 0.267, z0 + 1.1)], ink, False)
                I.disc((x + a, y + 0.268, z0 + 1.18), 0.075, "y", ink, False)
        add(x + 0.2, y + 0.14, z0, x + 3.6, y + 0.27, z0 + 1.82, screen)
        for r in range(4):
            for i in range(6):
                a, b = x + 0.35 + 0.6 * i + 0.12 * (r % 2), y + 1.2 + 0.68 * r
                c = acc[(r + i) % 5]
                add(a - 0.2, b - 0.18, z0, a + 0.2, b + 0.18, z0 + 0.24, lambda a=a, b=b, c=c: I.tube((a, b, z0), 0.22, 0.2, "z", c))
                if rng.random() < 0.82:
                    folk(a, b, "sit", z0 + 0.0, f=ch([1, -1]), hold=ch([None, None, "ice"]), extra=None)

        def corn(a=x + 0.3, b=y + 4.0):
            B(a, b, z0 + 0.2, 0.8, 0.45, 0.45, "#E8363A")
            for q in (0.15, 0.65):
                I.disc((a + q, b + 0.453, z0 + 0.16), 0.16, "y", WHITE)
            for e in (0.03, 0.77):
                I.line([(a + e, b + 0.42, z0 + 0.65), (a + e, b + 0.42, z0 + 1.2)], 1.2, WHITE)
            F([(a - 0.06, b - 0.03, z0 + 1.2), (a + 0.86, b - 0.03, z0 + 1.2), (a + 0.86, b + 0.5, z0 + 1.2), (a - 0.06, b + 0.5, z0 + 1.2)], a3)
            for i in range(9):
                u, w = I.p(a + 0.1 + 0.075 * i, b + 0.25 + 0.05 * (i % 2), z0 + 0.72 + 0.05 * (i % 3))
                k.put(k.ell(u, w, 0.07 * s), "#FFF3C0")
        add(x + 0.3, y + 4.0, z0, x + 1.1, y + 4.48, z0 + 1.25, corn)
        folk(x + 1.45, y + 4.2, "wave", wear="stripes", hat="cap", extra=None)
        folk(x + 2.4, y + 4.25, "walk", hold="tray", extra=None)

    def parade(x, y):
        """A huge balloon dog on ropes with a band in front."""
        def dogb():
            u, w = I.p(x + 1.9, y + 1.8, z0 + 4.3)
            q = 1.0 * s
            for a, b in ((-1.1, 0.4), (1.0, 0.4), (0.0, 1.6), (0.1, -0.6)):
                e = I.p(x + 1.9 + a * 1.2, y + 1.9 + b * 0.9, z0 + 0.95)
                k.put(pen(k, [(u + a * 0.4 * q, w + 0.1 * q), e], I.lw * 0.8), ink)
            Bl = lambda a, b, r, r2, t=0.0: k.poly([(u + I.way * p * q, w + r_ * q) for p, r_ in ((a + c, b + d) for c, d in _rot([(r * math.cos(TAU * i / 40), r2 * math.sin(TAU * i / 40)) for i in range(40)], t))])
            for a, b, r, r2, t in ((-0.5, 0.52, 0.18, 0.44, 0.12), (0.62, 0.52, 0.18, 0.44, -0.12), (-0.84, -0.5, 0.13, 0.4, -0.45), (0.0, 0.0, 0.72, 0.25, 0.0), (-0.8, 0.44, 0.19, 0.46, 0.12), (0.34, 0.5, 0.19, 0.46, 0.12), (0.8, -0.42, 0.18, 0.42, 0.3), (0.72, -1.1, 0.14, 0.36, -0.35), (0.98, -1.14, 0.15, 0.36, 0.05), (1.3, -0.72, 0.4, 0.19, 0.12)):
                A = Bl(a, b, r, r2, t)
                k.put(_off(A, I.lw * 0.9 * k.U, pc.JT_ROUND), ink)
                k.put(A, a1)
                k.put(_clip(A, Bl(a - 0.04, b - r2 * 0.35, r * 0.8, r2 * 0.55, t), AND), lt(a1, 0.35))
        add(x + 0.7, y + 0.9, z0 + 1.5, x + 3.1, y + 2.7, z0 + 6.2, dogb)
        for a, b in ((0.7, 2.2), (3.1, 2.3), (1.9, 3.35), (2.0, 1.3)):
            folk(x + a, y + b, "cheer", top=a3, legs=a2, hat="cap", hatc=a2, extra=None)
        for i in range(4):                                                    # drums and horns
            folk(x + 0.6 + 0.85 * i, y + 3.0 + 0.35 * (i % 2), "carry" if i % 2 else "hold", f=I.way, top=a1, legs=WHITE, wear="suit", hat="police", hold="horn" if i % 2 == 0 else "box", extra=None)
        for i in range(7):
            folk(x + 0.15 + 0.62 * i, y + 4.2 + v(-0.1, 0.1), ch(["cheer", "wave", "photo", "jump"]), hold=ch([None, None, "balloons"]) if i % 3 == 0 else None, kid=i % 3 == 1)
        for i in range(5):
            folk(x + 0.4 + 0.75 * i, y + 0.35, ch(["cheer", "wave", "photo"]))

    def park(x, y):
        """Lawn, a pond, chess, a picnic, exercises."""
        add(x, y, z0, x + 4.3, y + 4.4, z0 + 0.003, lambda: (F([(x, y, z0 + 0.001), (x + 4.3, y, z0 + 0.001), (x + 4.3, y + 4.4, z0 + 0.001), (x, y + 4.4, z0 + 0.001)], lawn), F([(x + 1.35 + 1.05 * math.cos(t) * (1 + 0.1 * math.sin(3 * t)), y + 1.15 + 0.75 * math.sin(t) * (1 + 0.12 * math.cos(2 * t)), z0 + 0.002) for t in (TAU * i / 50 for i in range(50))], "#E8D8A8", lw=0.8), F([(x + 1.35 + 0.92 * math.cos(t) * (1 + 0.1 * math.sin(3 * t)), y + 1.15 + 0.63 * math.sin(t) * (1 + 0.12 * math.cos(2 * t)), z0 + 0.003) for t in (TAU * i / 50 for i in range(50))], water, lw=0.7),
                                                                   F([(x + 2.6, y + 2.7, z0 + 0.003), (x + 3.7, y + 2.7, z0 + 0.003), (x + 3.7, y + 3.7, z0 + 0.003), (x + 2.6, y + 3.7, z0 + 0.003)], a1, lw=0.7), [F([(x + 2.6 + 0.22 * i, y + 2.7 + 0.2 * j, z0 + 0.0035), (x + 2.82 + 0.22 * i, y + 2.7 + 0.2 * j, z0 + 0.0035), (x + 2.82 + 0.22 * i, y + 2.9 + 0.2 * j, z0 + 0.0035), (x + 2.6 + 0.22 * i, y + 2.9 + 0.2 * j, z0 + 0.0035)], WHITE, False) for i in range(5) for j in range(5) if (i + j) % 2]))
        for i in range(3):
            def duck(a=x + 0.9 + 0.4 * i, b=y + 1.0 + 0.2 * (i % 2)):
                u, w = I.p(a, b, z0 + 0.02)
                q = 0.17 * s
                A = fix(k.ell(u, w, q, 0.55 * q) + k.ell(u + 0.75 * q, w - 0.7 * q, 0.42 * q))
                k.put(_off(A, I.lw * 0.5 * k.U, pc.JT_ROUND), ink)
                k.put(A, WHITE if i else a3)
                k.put(k.poly([(u + 1.1 * q, w - 0.8 * q), (u + 1.6 * q, w - 0.62 * q), (u + 1.1 * q, w - 0.5 * q)]), "#F2843A")
            add(x + 0.8 + 0.4 * i, y + 0.9, z0 + 0.004, x + 1.1 + 0.4 * i, y + 1.3, z0 + 0.2, duck)
        folk(x + 0.6, y + 2.05, "hold", floor=lawn, style="bun", legs="#8A94A8")
        folk(x + 1.0, y + 2.1, "point", kid=True, floor=lawn)
        folk(x + 2.85, y + 3.0, "sit", z0 - 0.2, floor=lawn, extra=None)
        folk(x + 3.4, y + 3.35, "sit", z0 - 0.2, floor=lawn, extra=None, f=-1)
        crate(x + 3.0, y + 3.2, a3)

        def chess(a=x + 3.4, b=y + 0.75):
            I.tube((a, b, z0), 0.06, 0.45, "z", ink)
            B(a - 0.3, b - 0.3, z0 + 0.45, 0.6, 0.6, 0.06, WHITE)
            for i in range(4):
                for j in range(4):
                    if (i + j) % 2:
                        F([(a - 0.24 + 0.12 * i, b - 0.24 + 0.12 * j, z0 + 0.512), (a - 0.12 + 0.12 * i, b - 0.24 + 0.12 * j, z0 + 0.512), (a - 0.12 + 0.12 * i, b - 0.12 + 0.12 * j, z0 + 0.512), (a - 0.24 + 0.12 * i, b - 0.12 + 0.12 * j, z0 + 0.512)], ink, False)
        add(x + 3.1, y + 0.45, z0, x + 3.7, y + 1.05, z0 + 0.52, chess)
        folk(x + 2.85, y + 0.75, "sit", f=I.way, floor=lawn, style="bald", beard=True, extra=None)
        folk(x + 3.98, y + 0.8, "sit", f=-I.way, floor=lawn, hat="brim", extra=None)
        for i in range(3):
            add(x + 0.3 + 0.75 * i, y + 3.2, z0, x + 0.85 + 0.75 * i, y + 3.6, z0 + 0.01, lambda i=i: F([(x + 0.3 + 0.75 * i, y + 2.9, z0 + 0.004), (x + 0.85 + 0.75 * i, y + 2.9, z0 + 0.004), (x + 0.85 + 0.75 * i, y + 3.8, z0 + 0.004), (x + 0.3 + 0.75 * i, y + 3.8, z0 + 0.004)], acc[1 + i], lw=0.7))
            folk(x + 0.58 + 0.75 * i, y + 3.35, "yoga", floor=acc[1 + i], hat=None, extra=None, wear="tee", f=1)
        for a, b in ((0.3, 0.3), (2.5, 0.25), (4.05, 2.1), (2.3, 4.1), (4.0, 4.1)):
            tree(x + a, y + b, v(0.95, 1.25), kind=ch(["round", "round", "fir"]))
        folk(x + 2.3, y + 1.95, "run", floor=lawn, wear="shorts", hat="phones", extra=None)
        dog(x + 1.7, y + 2.35, f=I.way)

    def food(x, y):
        truck(x + 0.1, y + 0.45, "x", a3, WHITE, None, False, z0, 0.95)

        def board(word=ch(["TACOS", "WAFFLES", "NOODLES", "ICE CREAM", "BURGERS"])):          # stands on the roof, clear of the awning
            hh = min(0.36, 1.9 / _wide(word, 1.0))
            B(x + 0.12, y + 1.3, z0 + 1.16, 2.1, 0.1, hh + 0.14, ink)
            _sign(I, word, "y", y + 1.402, x + 1.17, z0 + 1.23, hh, WHITE)
        add(x + 0.12, y + 1.3, z0 + 1.16, x + 2.22, y + 1.41, z0 + 1.7, board)

        def hatch(c=a1):
            n = 7
            for i in range(n):
                u0, u1 = x + 0.25 + 1.75 * i / n, x + 0.25 + 1.75 * (i + 1) / n
                F([(u0, y + 1.5, z0 + 1.14), (u1, y + 1.5, z0 + 1.14), (u1, y + 1.86, z0 + 0.98), (u0, y + 1.86, z0 + 0.98)], c if i % 2 else WHITE, lw=0.6)
        add(x + 0.25, y + 1.51, z0 + 0.96, x + 2.0, y + 1.86, z0 + 1.15, hatch)
        for i in range(5):
            folk(x + 0.5 + 0.52 * i, y + 2.05 + 0.1 * (i % 2), ("point", "stand", "phone", "stand", "read")[i], f=-1, hold=None)
        for q, (a, b) in enumerate(((0.7, 3.0), (2.2, 3.1), (3.6, 2.7), (1.5, 4.1), (3.2, 4.1))):
            parasol(x + a, y + b, acc[q])
            folk(x + a - 0.52, y + b + 0.12, "sit", z0 + 0.02, f=I.way, extra=None)
            folk(x + a + 0.5, y + b + 0.16, "sit", z0 + 0.02, f=-I.way, extra=None)
        folk(x + 3.4, y + 1.6, "walk", hold="tray", extra=None)
        folk(x + 3.9, y + 1.2, "stand", hold="balloons", hat="brim", extra=None)

    def saucer(x, y):
        """It has come for the cow."""
        cxx, cyy = x + 1.9, y + 1.9
        add(cxx - 0.8, cyy - 0.8, z0, cxx + 0.8, cyy + 0.8, z0 + 0.004, lambda: (I.disc((cxx, cyy, z0 + 0.002), 0.95, "z", mix(walk, "#8CF0A0", 0.6), False), I.disc((cxx, cyy, z0 + 0.003), 0.7, "z", mix(walk, "#8CF0A0", 0.9), False)))

        def craft():
            u, w = I.p(cxx, cyy, z0 + 4.7)
            u1, w1 = I.p(cxx, cyy, z0)
            q = s
            Bm = k.poly([(u - 0.4 * q, w), (u + 0.4 * q, w), (u1 + 0.85 * q, w1), (u1 - 0.85 * q, w1)])
            for i in range(13):                                               # the beam, as slats of light
                t0, t1 = i / 13, (i + 0.55) / 13
                y0, y1 = w + (w1 - w) * t0, w + (w1 - w) * t1
                Z = _clip(Bm, k.poly([(u - 2 * q, y0), (u + 2 * q, y0), (u + 2 * q, y1), (u - 2 * q, y1)]), AND)
                if Z:
                    k.put(Z, "#A8F6B4")
            cu, cw = I.p(cxx, cyy, z0 + 1.7)                                  # the cow
            c = 0.42 * q
            Cw = fix(k.box(cu - 0.85 * c, cw - 0.45 * c, cu + 0.6 * c, cw + 0.35 * c, 0.3 * c) + k.box(cu + 0.45 * c, cw - 0.8 * c, cu + 1.15 * c, cw - 0.15 * c, 0.2 * c) + sum((pen(k, [(cu + a * c, cw + 0.25 * c), (cu + (a + e) * c, cw + 0.85 * c)], 0.18 * c) for a, e in ((-0.7, -0.2), (-0.4, 0.05), (0.2, -0.05), (0.45, 0.25))), []) + pen(k, [(cu - 0.8 * c, cw - 0.3 * c), (cu - 1.2 * c, cw - 0.7 * c)], 0.08 * c))
            k.put(_off(Cw, I.lw * 0.7 * k.U, pc.JT_ROUND), ink)
            k.put(Cw, WHITE)
            for a, b, r, r2 in ((-0.45, -0.1, 0.24, 0.2), (0.15, 0.08, 0.2, 0.17), (0.62, -0.62, 0.14, 0.12)):
                k.put(_clip(k.ell(cu + a * c, cw + b * c, r * c, r2 * c), Cw, AND), ink)
            k.put(k.box(cu + 0.88 * c, cw - 0.42 * c, cu + 1.18 * c, cw - 0.16 * c, 0.1 * c), "#FFB0B8")
            k.put(k.ell(cu + 0.86 * c, cw - 0.56 * c, 0.05 * c), ink)
            for A, cc in ((k.ell(u, w + 0.04 * q, 1.5 * q, 0.46 * q), mix(a5, WHITE, 0.2)), (k.ell(u, w - 0.06 * q, 1.18 * q, 0.28 * q), lt(a5, 0.55))):
                k.put(_off(A, I.lw * 0.9 * k.U, pc.JT_ROUND), ink)
                k.put(A, cc)
            D = k.poly([(u + 0.62 * q * math.cos(TAU * i / 60), w - 0.12 * q - (0.66 if i <= 30 else 0.15) * q * math.sin(TAU * i / 60)) for i in range(60)])
            k.put(_off(D, I.lw * 0.9 * k.U, pc.JT_ROUND), ink)
            k.put(D, mix(glass, WHITE, 0.2))
            k.put(_clip(D, k.ell(u, w - 0.02 * q, 0.34 * q, 0.2 * q), AND), a4)
            k.put(k.ell(u, w - 0.38 * q, 0.2 * q, 0.23 * q), "#7ACB5A")
            for z in (-1, 1):
                k.put(k.ell(u + z * 0.08 * q, w - 0.41 * q, 0.05 * q, 0.075 * q), ink)
            for i in range(9):
                a = math.pi * (0.08 + 0.84 * i / 8)
                k.put(k.ell(u + 1.3 * q * math.cos(a), w + 0.06 * q + 0.32 * q * math.sin(a), 0.07 * q), a3 if i % 2 else "#A8F6B4")
        add(cxx - 0.6, cyy - 0.6, z0 + 0.6, cxx + 0.6, cyy + 0.6, z0 + 5.7, craft)
        for i in range(9):
            t = TAU * i / 9 + 0.3
            a, b = cxx + 1.75 * math.cos(t), cyy + 1.6 * math.sin(t)
            folk(a, b, ("point", "photo", "cheer", "phone", "run", "photo", "point", "cheer", "run")[i], kid=i == 4)
        folk(x + 0.4, y + 4.0, "point", hat="straw", wear="vest")
        dog(x + 3.4, y + 4.0)

    def moving(x, y):
        """Moving day: a sofa, a piano, far too many boxes."""
        truck(x + 0.0, y + 0.2, "x", a2, WHITE, "MOVE", False, z0, 1.35, 3.1)

        def sofa(a=x + 1.3, b=y + 2.0):
            c = a1
            B(a, b, z0 + 0.52, 1.4, 0.55, 0.22, c)
            B(a, b, z0 + 0.74, 1.4, 0.18, 0.34, lt(c, 0.12))
            for e in (0.0, 1.24):
                B(a + e, b, z0 + 0.74, 0.16, 0.55, 0.2, lt(c, 0.12))
        folk(x + 1.1, y + 2.35, "sofa", f=I.way, extra=None, hat="cap")
        add(x + 1.3, y + 2.0, z0 + 0.5, x + 2.7, y + 2.56, z0 + 1.1, sofa)
        folk(x + 2.95, y + 2.35, "sofa", f=-I.way, extra=None, hat=None)
        for i, (a, b, q) in enumerate(((0.2, 2.0, 0), (0.2, 2.5, 0), (0.25, 2.05, 1), (3.5, 1.8, 0), (3.4, 2.4, 0), (3.5, 1.85, 1), (0.5, 3.2, 0))):
            c = "#D8A868"
            add(x + a, y + b, z0 + 0.42 * q, x + a + 0.46, y + b + 0.42, z0 + 0.42 * q + 0.4, lambda a=a, b=b, q=q, c=c: (B(x + a, y + b, z0 + 0.42 * q, 0.46, 0.42, 0.4, c), F([(x + a + 0.18, y + b, z0 + 0.42 * q + 0.401), (x + a + 0.28, y + b, z0 + 0.42 * q + 0.401), (x + a + 0.28, y + b + 0.42, z0 + 0.42 * q + 0.401), (x + a + 0.18, y + b + 0.42, z0 + 0.42 * q + 0.401)], "#F2DCA8", False)))

        def piano(a=x + 1.6, b=y + 3.4):
            B(a, b, z0, 1.1, 0.4, 0.85, "#3A2430")
            B(a, b + 0.4, z0 + 0.45, 1.1, 0.24, 0.08, "#3A2430")
            F([(a + 0.05, b + 0.42, z0 + 0.532), (a + 1.05, b + 0.42, z0 + 0.532), (a + 1.05, b + 0.62, z0 + 0.532), (a + 0.05, b + 0.62, z0 + 0.532)], WHITE, lw=0.5)
            for i in range(9):
                F([(a + 0.12 + 0.105 * i, b + 0.42, z0 + 0.533), (a + 0.17 + 0.105 * i, b + 0.42, z0 + 0.533), (a + 0.17 + 0.105 * i, b + 0.53, z0 + 0.533), (a + 0.12 + 0.105 * i, b + 0.53, z0 + 0.533)], ink, False)
        add(x + 1.6, y + 3.4, z0, x + 2.7, y + 4.04, z0 + 0.86, piano)
        folk(x + 2.1, y + 4.3, "hold", f=1, extra=None)
        folk(x + 3.3, y + 3.5, "carry", hold="box", extra=None)
        folk(x + 0.9, y + 1.55, "carry", hold="box", extra=None)
        folk(x + 0.5, y + 4.1, "point", style="bun")
        tree(x + 3.9, y + 3.9, 0.7)
        folk(x + 3.0, y + 4.3, "dance")

    def court(x, y):
        def ground():
            F([(x, y, z0 + 0.001), (x + 4.2, y, z0 + 0.001), (x + 4.2, y + 3.4, z0 + 0.001), (x, y + 3.4, z0 + 0.001)], a2 if name != "Evening" else a5)
            for L_ in ([(0.15, 0.15), (4.05, 0.15), (4.05, 3.25), (0.15, 3.25), (0.15, 0.15)], [(2.1, 0.15), (2.1, 3.25)], [(0.15, 1.1), (1.2, 1.1), (1.2, 2.3), (0.15, 2.3)], [(4.05, 1.1), (3.0, 1.1), (3.0, 2.3), (4.05, 2.3)], [(2.1 + 0.5 * math.cos(TAU * i / 40), 1.7 + 0.5 * math.sin(TAU * i / 40)) for i in range(41)]):
                I.line([(x + a, y + b, z0 + 0.002) for a, b in L_], 1.7, WHITE)
        add(x, y, z0, x + 4.2, y + 3.4, z0 + 0.003, ground)
        for a, g in ((0.12, 1), (4.08, -1)):
            def hoop(a=a, g=g):
                I.line([(x + a, y + 1.7, z0), (x + a, y + 1.7, z0 + 1.7)], 3.0)
                F([(x + a + 0.06 * g, y + 1.3, z0 + 1.45), (x + a + 0.06 * g, y + 2.1, z0 + 1.45), (x + a + 0.06 * g, y + 2.1, z0 + 2.05), (x + a + 0.06 * g, y + 1.3, z0 + 2.05)], WHITE)
                I.line([(x + a + 0.26 * g + 0.18 * math.cos(TAU * i / 24), y + 1.7 + 0.18 * math.sin(TAU * i / 24), z0 + 1.55) for i in range(25)], 2.0, "#F2502E")
            add(x + a - 0.06, y + 1.3, z0, x + a + 0.06, y + 2.1, z0 + 2.1, hoop)
        fl = {"floor": a2 if name != "Evening" else a5, "wear": "shorts", "extra": None, "hat": None}
        folk(x + 3.45, y + 1.7, "jump", top=a1, f=I.way, **fl)
        ub, wb = x + 3.7, y + 1.7
        add(ub - 0.1, wb - 0.1, z0 + 1.5, ub + 0.1, wb + 0.1, z0 + 1.75, lambda: (k.put(k.ell(*I.p(ub, wb, z0 + 1.62), 0.14 * s + I.lw * 0.7), ink), k.put(k.ell(*I.p(ub, wb, z0 + 1.62), 0.14 * s), "#F2843A")))
        for a, b, act, c in ((3.0, 1.1, "cheer", a3), (2.7, 2.2, "run", a1), (2.3, 1.2, "run", a3), (1.6, 2.4, "run", a1), (1.4, 1.2, "point", a3), (3.5, 2.7, "cheer", a3)):
            folk(x + a, y + b, act, top=c, **fl)
        for q in range(2):
            bench(x + 0.4 + 1.8 * q, y + 3.75)
            for a in (0.7, 1.2):
                folk(x + a + 1.8 * q, y + 3.86, "sit", z0 + 0.05, extra=None)
        folk(x + 3.9, y + 3.9, "cheer", hold="sign")

    def rally(x, y):
        """People with signs, one with a megaphone on a box."""
        solid(x + 1.7, y + 0.4, z0, 0.55, 0.5, 0.38, wood)
        folk(x + 1.95, y + 0.68, "point", z0 + 0.38, hold="horn", extra=None)

        def banner():
            for a in (0.4, 3.6):
                I.line([(x + a, y + 1.3, z0 + 0.5), (x + a, y + 1.3, z0 + 1.95)], 1.8, wood)
            F([(x + 0.4, y + 1.3, z0 + 1.35), (x + 3.6, y + 1.3, z0 + 1.35), (x + 3.6, y + 1.3, z0 + 1.95), (x + 0.4, y + 1.3, z0 + 1.95)], a3)
            _sign(I, ch(["MORE TREES", "BE KIND", "SAVE BEES", "FREE HUGS"]), "y", y + 1.302, x + 2.0, z0 + 1.46, 0.38, ink)
        for a in (0.4, 3.6):
            folk(x + a, y + 1.36, "cheer", extra=None)
        add(x + 0.38, y + 1.29, z0 + 1.2, x + 3.62, y + 1.31, z0 + 1.96, banner)
        for i in range(12):
            folk(x + 0.3 + (i % 5) * 0.8 + v(-0.1, 0.1), y + 2.1 + (i // 5) * 0.8 + v(-0.1, 0.1), ch(["wave", "cheer", "stand"]), hold=ch(["sign", "sign", None, "umbrella"]), extra=None)
        folk(x + 3.4, y + 4.1, "wheel", extra=None)
        dog(x + 2.7, y + 4.15)

    def corner(kd, x, y):
        if kd == "bench":
            bench(x - 0.17, y, "y")
            for a in (0.25, 0.8):
                folk(x, y + a, "sit", z0 + 0.05, f=I.way, extra=None, hold=ch([None, "ice", "flowers"]))
        elif kd == "bed":
            add(x - 0.35, y, z0, x + 0.35, y + 1.1, z0 + 0.3, lambda: (B(x - 0.35, y, z0, 0.7, 1.1, 0.22, lt(wood, 0.1), top=lawn), [k.put(k.ell(*I.p(x - 0.22 + 0.22 * (q % 3), y + 0.14 + 0.21 * (q // 3), z0 + 0.3), 0.075 * s), (a1, WHITE, a3, a5)[q % 4]) for q in range(15)]))
        elif kd == "statue":
            solid(x - 0.3, y + 0.2, z0, 0.6, 0.6, 0.5, "#B8B4AC")
            folk(x, y + 0.5, ch(["point", "wave", "read"]), z0 + 0.5, top="#8FA89A", legs="#7A9486", wear="coat", hat=None, extra=None, style="short", shoe="#7A9486", stone="#9DB5A6", floor="#B8B4AC")
            folk(x + 0.1, y + 1.2, "photo")
        elif kd == "kiosk":
            def kio():
                B(x - 0.4, y, z0, 0.8, 0.8, 1.05, a4)
                F([(x - 0.3, y + 0.803, z0 + 0.45), (x + 0.3, y + 0.803, z0 + 0.45), (x + 0.3, y + 0.803, z0 + 0.95), (x - 0.3, y + 0.803, z0 + 0.95)], "#FFF0B0", lw=0.7)
                for q in range(4):
                    F([(x + 0.403, y + 0.06 + 0.18 * q, z0 + 0.3), (x + 0.403, y + 0.2 + 0.18 * q, z0 + 0.3), (x + 0.403, y + 0.2 + 0.18 * q, z0 + 0.55), (x + 0.403, y + 0.06 + 0.18 * q, z0 + 0.55)], (a3, a1, WHITE, a2)[q], lw=0.5)
                    F([(x + 0.403, y + 0.06 + 0.18 * q, z0 + 0.62), (x + 0.403, y + 0.2 + 0.18 * q, z0 + 0.62), (x + 0.403, y + 0.2 + 0.18 * q, z0 + 0.87), (x + 0.403, y + 0.06 + 0.18 * q, z0 + 0.87)], (a2, WHITE, a3, a1)[q], lw=0.5)
                B(x - 0.48, y - 0.06, z0 + 1.05, 0.96, 0.98, 0.1, a3)
            add(x - 0.48, y - 0.06, z0, x + 0.48, y + 0.92, z0 + 1.15, kio)
            folk(x, y + 1.25, "read")
        elif kd == "racks":
            for q in range(3):
                def bk(q=q):
                    yy = y + 0.15 + 0.32 * q
                    c = acc[(q * 2 + 1) % 5]
                    for a in (-0.24, 0.24):
                        L_ = [(x + a + 0.17 * math.cos(TAU * i / 26), yy, z0 + 0.18 + 0.17 * math.sin(TAU * i / 26)) for i in range(27)]
                        I.line(L_, 1.7)
                    I.line([(x - 0.24, yy, z0 + 0.18), (x - 0.08, yy, z0 + 0.42), (x + 0.16, yy, z0 + 0.42), (x, yy, z0 + 0.18), (x - 0.08, yy, z0 + 0.42)], 1.8, c)
                    I.line([(x + 0.24, yy, z0 + 0.18), (x + 0.15, yy, z0 + 0.55), (x + 0.06, yy, z0 + 0.56)], 1.8, c)
                add(x - 0.41, y + 0.1 + 0.32 * q, z0, x + 0.41, y + 0.2 + 0.32 * q, z0 + 0.6, bk)
        elif kd == "dogs":
            folk(x, y + 0.4, "hold", hat=ch([None, "cap"]))
            for q in range(3):
                dog(x - 0.25 + 0.3 * q, y + 0.75 + 0.22 * q)
        elif kd == "busker":
            folk(x, y + 0.4, "guitar", extra=None, hat="brim")
            add(x - 0.15, y + 0.75, z0, x + 0.15, y + 1.0, z0 + 0.1, lambda: (I.tube((x, y + 0.88, z0), 0.17, 0.09, "z", ink, cap=mix(ink, WHITE, 0.3)), I.disc((x + 0.03, y + 0.88, z0 + 0.092), 0.06, "z", a3, lw=0.4)))
            folk(x, y + 1.35, ch(["photo", "dance"]), kid=True)
        else:
            folk(x - 0.25, y + 0.4, ch(["wave", "stand", "point"]), f=I.way)
            folk(x + 0.28, y + 0.45, ch(["stand", "drink", "hold"]), f=-I.way)
            folk(x, y + 1.0, "stand", kid=True, hold=ch([None, "balloons", "ice"]))

    # ================================================================ props for the newer stories and the holidays
    def stack(parts, w=0.62):
        """Shapes with one outline round the lot."""
        parts = [(S, c) for S, c in parts if S]
        for S, _c in parts:
            k.put(_off(S, I.lw * w * k.U, pc.JT_ROUND), ink)
        for S, c in parts:
            k.put(S, c)

    def flat(x, y, z, q, f=1):
        """Draw upright on the page at a place in the city: local units, up is up."""
        u, w = I.p(x, y, z)
        q *= s
        T = lambda pts, n=0: k.poly([(u + f * a * q, w - b * q) for a, b in (smooth(pts, True, n) if n else pts)])
        L = lambda pts, wd, n=0: pen(k, [(u + f * a * q, w - b * q) for a, b in (smooth(pts, False, n) if n else pts)], wd * q)
        C = lambda a, b, r, r2=None: k.ell(u + f * a * q, w - b * q, r * q, (r2 or r) * q)
        return T, L, C

    def ground(x0, y0, x1, y1, c, e=0.001):
        add(x0, y0, z0, x1, y1, z0, lambda: F([(x0, y0, z0 + e), (x1, y0, z0 + e), (x1, y1, z0 + e), (x0, y1, z0 + e)], c, lw=0.8))

    def pool_(cx, cy, r, r2, c, e=0.002, rim=None):
        O = lambda g: [(cx + g * r * math.cos(t) * (1 + 0.07 * math.sin(3 * t)), cy + g * r2 * math.sin(t) * (1 + 0.08 * math.cos(2 * t)), z0 + e) for t in (TAU * i / 60 for i in range(60))]
        add(cx - r, cy - r2, z0 if e < 0.003 else z0 + 0.0001, cx + r, cy + r2, z0 if e < 0.003 else z0 + 0.0001, lambda: (F(O(1.12), rim, lw=0.8) if rim else None, F(O(1.0), c, lw=0.7)))

    def gift(x, y, c, c2, w=0.36, h=0.32, z=z0):
        def draw():
            B(x, y, z, w, w, h, c)
            for q in ("y", "x"):
                e = (y if q == "y" else x) + w + 0.003
                F([pt(q, e, (x if q == "y" else y) + w * 0.4, z), pt(q, e, (x if q == "y" else y) + w * 0.6, z), pt(q, e, (x if q == "y" else y) + w * 0.6, z + h), pt(q, e, (x if q == "y" else y) + w * 0.4, z + h)], c2, False)
            F([(x + w * 0.4, y, z + h + 0.001), (x + w * 0.6, y, z + h + 0.001), (x + w * 0.6, y + w, z + h + 0.001), (x + w * 0.4, y + w, z + h + 0.001)], c2, False)
            F([(x, y + w * 0.4, z + h + 0.001), (x + w, y + w * 0.4, z + h + 0.001), (x + w, y + w * 0.6, z + h + 0.001), (x, y + w * 0.6, z + h + 0.001)], c2, False)
            T, L, C = flat(x + w / 2, y + w / 2, z + h, 1)
            stack([(C(-0.07, 0.05, 0.07, 0.045), c2), (C(0.07, 0.05, 0.07, 0.045), c2)], 0.4)
        add(x, y, z, x + w, y + w, z + h + 0.08, draw)

    def snowman(x, y, q=1.0, z=z0):
        def draw():
            T, L, C = flat(x, y, z, q)
            c = ch(acc)
            k.put(C(0, 0.0, 0.36, 0.13), mix(walk, ink, 0.25))
            sn, sd = "#FFFFFF", "#D4E2F2"
            stack([(L([(-0.2, 0.62), (-0.52, 0.84)], 0.045), "#6A4630"), (L([(0.2, 0.62), (0.52, 0.8)], 0.045), "#6A4630"), (C(0, 0.24, 0.33, 0.29), sn), (C(0, 0.64, 0.24, 0.22), sn), (C(0, 0.98, 0.18), sn)])
            for A, b in ((C(0, 0.24, 0.33, 0.29), C(-0.09, 0.32, 0.33, 0.29)), (C(0, 0.64, 0.24, 0.22), C(-0.07, 0.7, 0.24, 0.22))):
                D = _clip(A, b, pc.CT_DIFFERENCE)
                if D:
                    k.put(D, sd)
            stack([(T([(-0.17, 0.86), (0.17, 0.86), (0.17, 0.78), (-0.17, 0.78)]), c), (T([(0.06, 0.8), (0.16, 0.8), (0.18, 0.56), (0.08, 0.56)]), c), (T([(-0.22, 1.1), (0.22, 1.1), (0.22, 1.15), (0.14, 1.15), (0.13, 1.36), (-0.13, 1.36), (-0.14, 1.15), (-0.22, 1.15)]), ink), (T([(0.03, 0.99), (0.25, 0.94), (0.03, 0.92)]), "#F2843A")], 0.4)
            for a, b in ((-0.05, 1.03), (0.08, 1.03), (0.0, 0.7), (0.0, 0.58)):
                k.put(C(a, b, 0.024), ink)
        add(x - 0.28, y - 0.28, z, x + 0.28, y + 0.28, z + 1.4 * q, draw)

    def pumpkin(x, y, q=0.3, z=z0, face=True, glow=True):
        def draw():
            T, L, C = flat(x, y, z, q)
            o, d = "#F2802A", "#D4601E"
            k.put(C(0, 0.02, 1.1, 0.35), mix(walk, ink, 0.3))
            stack([(T([(-0.1, 1.45), (0.14, 1.45), (0.24, 1.86), (0.02, 1.88)]), "#5A7A3A"), (C(-0.62, 0.78, 0.55, 0.72), d), (C(0.62, 0.78, 0.55, 0.72), d), (C(-0.32, 0.78, 0.55, 0.78), o), (C(0.32, 0.78, 0.55, 0.78), o), (C(0, 0.78, 0.42, 0.8), mix(o, "#FFD070", 0.25))])
            if face:
                g = "#FFE36A" if glow else ink
                for e in (-1, 1):
                    k.put(T([(e * 0.18, 0.86), (e * 0.62, 0.92), (e * 0.42, 1.2)]), g)
                k.put(T([(-0.62, 0.62), (-0.36, 0.52), (-0.28, 0.62), (-0.14, 0.48), (0.14, 0.48), (0.28, 0.62), (0.36, 0.52), (0.62, 0.62), (0.4, 0.28), (0.18, 0.2), (0.1, 0.32), (-0.1, 0.32), (-0.18, 0.2), (-0.4, 0.28)]), g)
        add(x - q * 0.7, y - q * 0.7, z, x + q * 0.7, y + q * 0.7, z + 1.7 * q, draw)

    def ghost(x, y, z, q=1.0):
        def draw():
            T, L, C = flat(x, y, z, q, ch([1, -1]))
            A = T([(-0.3, 0.7), (-0.2, 1.02), (0.04, 1.12), (0.27, 0.98), (0.34, 0.66), (0.34, 0.3), (0.42, 0.06), (0.24, 0.16), (0.12, 0.02), (-0.02, 0.15), (-0.17, 0.02), (-0.24, 0.17), (-0.42, 0.12), (-0.32, 0.36)], 6)
            stack([(L([(-0.24, 0.62), (-0.5, 0.74)], 0.14), "#F4F2FF"), (L([(0.26, 0.6), (0.52, 0.76)], 0.14), "#F4F2FF"), (A, "#F4F2FF")])
            for a in (-0.02, 0.18):
                k.put(C(a, 0.8, 0.045, 0.07), ink)
            k.put(C(0.08, 0.6, 0.06, 0.08), ink)
        add(x - 0.25, y - 0.25, z, x + 0.25, y + 0.25, z + 1.15 * q, draw)

    def stag(x, y, z=z0, f=None, nose=False):
        f = f or I.way

        def draw():
            T, L, C = flat(x, y, z, 1.0, f)
            c, d = "#A86A3E", "#7A4828"
            k.put(C(0.0, 0.01, 0.42, 0.1), mix(walk, ink, 0.28))
            an = "#6A4630"
            stack([(L([(0.36, 1.0), (0.26, 1.2), (0.32, 1.42)], 0.035), an), (L([(0.27, 1.22), (0.14, 1.34)], 0.03), an), (L([(0.42, 1.0), (0.48, 1.2), (0.42, 1.42)], 0.035), an), (L([(0.47, 1.22), (0.6, 1.32)], 0.03), an)] + [(L([(a, 0.5), (a + e, 0.26), (a + e * 0.4, 0.04)], 0.075), d if i % 2 else c) for i, (a, e) in enumerate(((-0.28, -0.05), (-0.18, 0.04), (0.18, -0.04), (0.28, 0.05)))] + [(C(-0.4, 0.62, 0.07, 0.05), WHITE), (T([(-0.36, 0.68), (-0.1, 0.7), (0.2, 0.7), (0.3, 0.95), (0.33, 1.06), (0.46, 1.05), (0.64, 0.93), (0.6, 0.84), (0.45, 0.84), (0.36, 0.5), (0.0, 0.42), (-0.34, 0.45)], 4), c)])
            k.put(C(0.62, 0.9, 0.055 if nose else 0.035), "#F0303A" if nose else ink)
            k.put(C(0.45, 0.97, 0.018, 0.024), ink)
            k.put(T([(0.27, 0.8), (0.42, 0.74), (0.4, 0.66), (0.25, 0.72)]), a1)
        add(x - 0.3, y - 0.2, z, x + 0.3, y + 0.2, z + 1.45, draw)

    # ================================================================ more stories
    def hydrant(x, y):
        pool_(x + 2.0, y + 1.9, 1.55, 1.25, lt(water, 0.25))
        solid(x + 1.8, y + 0.95, z0 + 0.003, 0.36, 0.36, 0.12, sh(a1, 0.2))

        def spray():
            I.tube((x + 1.98, y + 1.13, z0 + 0.12), 0.14, 0.5, "z", a1)
            I.tube((x + 1.98, y + 1.13, z0 + 0.62), 0.17, 0.12, "z", a1, r2=0.05)
            T, L, C = flat(x + 1.98, y + 1.13, z0 + 0.7, 1.0)
            for a, h in ((-1.3, 1.25), (-0.8, 1.6), (-0.3, 1.85), (0.3, 1.85), (0.8, 1.6), (1.3, 1.25)):
                k.put(L([(0, 0), (a * 0.3, h * 0.8), (a * 0.65, h * 0.9), (a, h * 0.2), (a * 1.08, -0.5)], 0.1, 8), water)
                k.put(L([(0.0, 0.02), (a * 0.28, h * 0.78), (a * 0.62, h * 0.87)], 0.035, 8), WHITE)
            for i in range(14):
                k.put(C(1.5 * math.sin(i * 2.4), 0.2 + (i * 0.37) % 1.5, 0.045), lt(water, 0.5 * (i % 2)))
        add(x + 1.8, y + 0.96, z0 + 0.12, x + 2.16, y + 1.3, z0 + 2.6, spray)
        fl = {"floor": sh(water, 0.05), "extra": None}
        for a, b, act in ((0.9, 1.4, "jump"), (1.2, 2.4, "dance"), (2.0, 2.6, "cheer"), (2.8, 2.2, "jump"), (3.0, 1.4, "dance")):
            folk(x + a, y + b, act, kid=True, wear="shorts", hat=None, **fl)
        folk(x + 0.5, y + 3.4, "hold", hold="umbrella")
        folk(x + 1.4, y + 3.7, "photo")
        folk(x + 3.6, y + 3.2, "stand", hold="umbrella", hat="police", top="#2F4A9A", legs="#23305E", wear="tee")
        folk(x + 2.6, y + 3.8, "wave")
        dog(x + 2.0, y + 3.5)

    def octopus(x, y):
        """Something large lives in the drains."""
        cx, cy = x + 2.0, y + 1.7
        add(cx - 0.9, cy - 0.9, z0, cx + 0.9, cy + 0.9, z0, lambda: (I.disc((cx, cy, z0 + 0.001), 1.0, "z", sh(walk, 0.35)), I.disc((cx, cy, z0 + 0.002), 0.84, "z", ink, False)))

        def beast():
            T, L, C = flat(cx, cy, z0 + 0.1, 1.0, I.way)
            c = a5
            arms = ([(-0.3, 0.2), (-0.9, 0.7), (-1.3, 0.5), (-1.7, 0.9), (-1.55, 1.3), (-1.3, 1.2)], [(0.3, 0.2), (0.9, 0.75), (1.35, 0.5), (1.75, 1.0), (1.62, 1.6)], [(-0.3, 0.05), (-0.9, 0.05), (-1.3, -0.35), (-1.75, -0.15)], [(0.3, 0.05), (0.85, 0.0), (1.2, -0.42), (1.7, -0.25)], [(-0.1, 0.0), (-0.45, -0.3), (-0.3, -0.75), (-0.7, -0.95)], [(0.15, 0.0), (0.5, -0.35), (0.35, -0.8), (0.75, -1.0)])
            A = [r for q in arms for w_ in ((0.24,),) for r in _taper(L, q)]
            stack([(fix(A), sh(c, 0.12)), (C(0, 0.75, 0.66, 0.8), c), (C(0, 0.18, 0.5, 0.26), c)], 0.8)
            k.put(_clip(C(0, 0.75, 0.66, 0.8), C(-0.12, 0.86, 0.6, 0.72), AND), lt(c, 0.16))
            for q in arms:
                P = smooth(q, False, 6)[3::3]
                for i, (a, b) in enumerate(P):
                    k.put(C(a, b - 0.02, 0.05 * (1 - 0.6 * i / len(P))), lt(c, 0.6))
            for e in (-0.23, 0.25):
                stack([(C(e, 0.62, 0.19, 0.22), WHITE)], 0.5)
                k.put(C(e + 0.05, 0.6, 0.09, 0.12), ink)
                k.put(C(e + 0.02, 0.66, 0.035), WHITE)
            k.put(L([(-0.13, 0.27), (0.02, 0.2), (0.17, 0.28)], 0.045, 6), ink)
            for a, b, r in ((-0.32, 1.2, 0.1), (0.1, 1.36, 0.08), (0.36, 1.12, 0.07)):
                k.put(C(a, b, r, r * 0.8), sh(c, 0.18))
            stack([(T([(1.52, 1.62), (1.74, 1.62), (1.63, 1.22)]), "#E8A860"), (C(1.63, 1.74, 0.17), "#FFB0C8"), (C(1.63, 1.95, 0.14), WHITE)], 0.5)
            stack([(C(-1.3, 1.34, 0.26, 0.1), a3), (C(-1.3, 1.42, 0.15, 0.13), a3)], 0.5)
        add(cx - 0.8, cy - 0.8, z0 + 0.004, cx + 0.8, cy + 0.8, z0 + 2.2, beast)
        for a, b, act in ((0.3, 0.5, "run"), (3.8, 0.6, "run"), (0.2, 2.4, "photo"), (3.9, 2.2, "point"), (0.6, 3.6, "phone"), (1.5, 4.0, "cheer"), (2.4, 3.9, "photo"), (3.3, 3.6, "run"), (4.0, 3.6, "wave")):
            folk(x + a, y + b, act)
        folk(x + 2.0, y + 3.55, "stand", kid=True, hold="ice")

    def _taper(L, q):
        P = smooth(q, False, 10)
        n = len(P)
        return [r for i in range(n - 1) for r in L([P[i], P[i + 1]], 0.27 * (1 - 0.72 * i / n))]

    def chess(x, y):
        """A board as large as a room."""
        x, y = x + 0.3, y + 0.2
        d = 0.44

        def board():
            F([(x - 0.12, y - 0.12, z0 + 0.001), (x + 8 * d + 0.12, y - 0.12, z0 + 0.001), (x + 8 * d + 0.12, y + 8 * d + 0.12, z0 + 0.001), (x - 0.12, y + 8 * d + 0.12, z0 + 0.001)], wood)
            for i in range(8):
                for j in range(8):
                    F([(x + d * i, y + d * j, z0 + 0.002), (x + d * i + d, y + d * j, z0 + 0.002), (x + d * i + d, y + d * j + d, z0 + 0.002), (x + d * i, y + d * j + d, z0 + 0.002)], "#FFF6E4" if (i + j) % 2 == 0 else sh(a4, 0.25), False)
        add(x - 0.12, y - 0.12, z0, x + 8 * d + 0.12, y + 8 * d + 0.12, z0, board)

        def man(i, j, c, kind):
            cx, cy = x + d * (i + 0.5), y + d * (j + 0.5)

            def draw():
                T, L, C = flat(cx, cy, z0, 0.62 if kind else 0.5)
                st = [(T([(-0.27, 0.0), (0.27, 0.0), (0.22, 0.12), (0.11, 0.2), (0.09, 0.62), (0.17, 0.7), (-0.17, 0.7), (-0.09, 0.62), (-0.11, 0.2), (-0.22, 0.12)], 4), c)]
                if kind == 0:
                    st.append((C(0, 0.86, 0.17), c))
                elif kind == 1:                                               # rook
                    st.append((T([(-0.2, 0.68), (0.2, 0.68), (0.24, 1.08), (0.12, 1.08), (0.12, 0.98), (0.05, 0.98), (0.05, 1.08), (-0.05, 1.08), (-0.05, 0.98), (-0.12, 0.98), (-0.12, 1.08), (-0.24, 1.08)]), c))
                elif kind == 2:                                               # knight
                    st.append((T([(-0.2, 0.68), (0.18, 0.68), (0.16, 0.9), (0.34, 0.86), (0.36, 1.0), (0.14, 1.24), (0.04, 1.36), (0.0, 1.24), (-0.2, 1.1)], 3), c))
                elif kind == 3:                                               # queen
                    st += [(T([(-0.17, 0.68), (0.17, 0.68), (0.28, 1.14), (0.12, 1.0), (0.0, 1.2), (-0.12, 1.0), (-0.28, 1.14)]), c), (C(0, 1.26, 0.07), a1)]
                else:                                                         # king
                    st += [(T([(-0.15, 0.68), (0.15, 0.68), (0.23, 1.1), (-0.23, 1.1)]), c), (L([(0, 1.08), (0, 1.42)], 0.08), a3), (L([(-0.12, 1.28), (0.12, 1.28)], 0.08), a3)]
                stack(st)
            add(cx - 0.12, cy - 0.12, z0 + 0.004, cx + 0.12, cy + 0.12, z0 + 0.8, draw)
        wh, bl = "#FFFDF6", mix(ink, WHITE, 0.22)
        for i in range(8):
            if i != 4:
                man(i, 1, bl, 0)
            if i not in (3, 5):
                man(i, 6, wh, 0)
            man(i, 0, bl, (1, 2, 0, 3, 4, 0, 2, 1)[i])
            man(i, 7, wh, (1, 2, 0, 3, 4, 0, 2, 1)[i])
        man(4, 3, bl, 0)
        man(3, 4, wh, 0)
        folk(x + d * 5.5, y + d * 4.5, "hug", floor="#FFF6E4", f=-I.way)
        folk(x + d * 1.5, y + d * 3.5, "point", floor="#FFF6E4")
        folk(x + d * 7.4, y + d * 2.6, "stand", style="bald", beard=True, floor="#FFF6E4")
        for a, act in ((0.2, "point"), (1.0, "stand"), (2.0, "phone"), (3.0, "cheer")):
            folk(x + a, y + 4.0, act)

    def balloon(x, y):
        """A hot air balloon is about to leave."""
        cx, cy = x + 2.0, y + 2.0
        pool_(cx, cy, 1.0, 1.0, mix(walk, lawn, 0.75))

        def bag():
            T, L, C = flat(cx, cy, z0 + 1.0, 1.0)
            for a in (-0.34, 0.34):
                k.put(L([(a, -0.4), (a * 1.25, 1.1)], 0.022), ink)
            R = 1.42
            E = [(R * math.sin(t) * (1.0 if math.cos(t) > -0.1 else 1 - 0.32 * ((-0.1 - math.cos(t)) / 0.9) ** 1.4), 2.35 + R * 1.08 * math.cos(t)) for t in (TAU * i / 80 for i in range(80))]
            A = T(E)
            k.put(_off(A, I.lw * 0.9 * k.U, pc.JT_ROUND), ink)
            k.put(A, a1)
            for i, r in enumerate((1.12, 0.72, 0.28)):
                k.put(_clip(A, T([(a * r / R, b) for a, b in E]), AND), (a3, WHITE, a1)[i])
            k.put(_clip(A, T([(-2, 2.2), (2, 2.2), (2, 2.55), (-2, 2.55)]), AND), a2)
            stack([(T([(-0.13, 0.62), (0.0, 1.0), (0.13, 0.62)], 5), "#FF9A2E")], 0.4)
        folk(cx - 0.12, cy - 0.12, "wave", z0 + 0.2, extra=None, hat=None)
        folk(cx + 0.14, cy - 0.02, "cheer", z0 + 0.2, extra=None)

        def basket():
            for on in ("y", "x"):
                c = wood if on == "y" else sh(wood, 0.3)
                b = (cy if on == "y" else cx) + 0.36
                m0 = cx if on == "y" else cy
                F([pt(on, b, m0 - 0.36, z0 + 0.04), pt(on, b, m0 + 0.36, z0 + 0.04), pt(on, b, m0 + 0.36, z0 + 0.62), pt(on, b, m0 - 0.36, z0 + 0.62)], c)
                for q in range(1, 4):
                    I.line([pt(on, b, m0 - 0.36, z0 + 0.04 + 0.145 * q, 0.002), pt(on, b, m0 + 0.36, z0 + 0.04 + 0.145 * q, 0.002)], 0.6)
        add(cx - 0.36, cy + 0.2, z0, cx + 0.36, cy + 0.36, z0 + 0.62, basket)
        add(cx - 0.3, cy + 0.37, z0 + 0.63, cx + 0.3, cy + 0.38, z0 + 4.8, bag)
        for a, b in ((0.6, 0.9), (3.4, 1.0), (0.7, 3.2), (3.3, 3.2)):
            add(x + a - 0.1, y + b - 0.1, z0, x + a + 0.1, y + b + 0.1, z0 + 0.2, lambda a=a, b=b: B(x + a - 0.1, y + b - 0.1, z0, 0.2, 0.2, 0.16, "#C8A878"))
        for a, b, act in ((0.4, 2.2, "wave"), (3.8, 2.1, "photo"), (1.2, 3.8, "cheer"), (2.0, 3.6, "wave"), (2.8, 3.9, "point"), (3.7, 3.8, "phone"), (0.4, 3.9, "photo")):
            folk(x + a, y + b, act, kid=a == 2.0)

    def tug(x, y):
        ground(x + 0.0, y + 1.0, x + 4.2, y + 2.6, lawn)
        pool_(x + 2.1, y + 1.8, 0.55, 0.5, "#9A6A42", 0.003)
        for i in range(4):
            folk(x + 1.45 - 0.42 * i, y + 1.8, "sofa", f=I.way, top=a1, wear="tee", extra=None, floor=lawn, hat=None)
            folk(x + 2.75 + 0.42 * i, y + 1.8, "sofa", f=-I.way, top=a2, wear="tee", extra=None, floor=lawn, hat=None)
        add(x + 0.1, y + 1.98, z0 + 0.5, x + 4.1, y + 1.985, z0 + 0.7, lambda: (I.line([(x + 0.1, y + 1.98, z0 + 0.52), (x + 1.5, y + 1.98, z0 + 0.58), (x + 2.7, y + 1.98, z0 + 0.58), (x + 4.1, y + 1.98, z0 + 0.52)], 3.4), I.line([(x + 0.1, y + 1.98, z0 + 0.52), (x + 1.5, y + 1.98, z0 + 0.58), (x + 2.7, y + 1.98, z0 + 0.58), (x + 4.1, y + 1.98, z0 + 0.52)], 1.8, "#F2D8A0"), F([(x + 2.02, y + 1.981, z0 + 0.58), (x + 2.2, y + 1.981, z0 + 0.58), (x + 2.11, y + 1.981, z0 + 0.32)], a3, lw=0.7)))
        folk(x + 2.1, y + 1.1, "point", hold="horn", hat="cap", top=WHITE, wear="stripes", floor=lawn)
        for i in range(6):
            folk(x + 0.3 + 0.72 * i, y + 0.35, ch(["cheer", "wave", "jump", "photo"]))
            folk(x + 0.3 + 0.72 * i, y + 3.4 + 0.3 * (i % 2), ch(["cheer", "jump", "photo", "point"]), kid=i in (1, 4))

    def magic(x, y):
        solid(x + 0.3, y + 0.1, z0, 3.4, 1.7, 0.3, sh(a5, 0.25), sh(a1, 0.05))

        def halves():
            for a, e in ((x + 0.85, 0), (x + 1.95, 1)):
                B(a, y + 0.75, z0 + 0.62, 0.85, 0.42, 0.4, a3)
                for q in (0.08, 0.7):
                    I.line([(a + q, y + 1.17, z0 + 0.3), (a + q, y + 1.17, z0 + 0.62)], 2.0)
                F([(a + 0.42 + p * 0.13, y + 1.173, z0 + 0.82 - q * 0.13) for p, q in _star(0, 0, 1, 5, 0.5)], a5, False)
            T, L, C = flat(x + (0.85 if I.way > 0 else 0.85), y + 0.96, z0 + 0.84, 1.0, I.way)
            stack([(C(-0.12, 0.06, 0.13), "#C8502A"), (C(-0.1, 0.03, 0.1, 0.11), SK[1 % len(SK)])], 0.5)
            for e in (0.0, 0.05):
                k.put(C(-0.12 + e, 0.05, 0.013), ink)
            T, L, C = flat(x + 2.8, y + 0.96, z0 + 0.84, 1.0, I.way)
            stack([(L([(0, 0.02), (0.14, -0.05), (0.18, 0.08)], 0.08), a1), (L([(0, 0.12), (0.12, 0.05), (0.16, 0.18)], 0.08), a1)], 0.5)
        folk(x + 1.85, y + 0.45, "cheer", z0 + 0.3, top=ink, legs=ink, wear="suit", hat="tophat", extra=None, floor=a1)
        add(x + 0.7, y + 0.75, z0 + 0.3, x + 2.95, y + 1.18, z0 + 1.1, halves)
        folk(x + 3.3, y + 0.6, "wave", z0 + 0.3, wear="dress", top=a3, extra=None, hat=None, floor=a1)

        def hat_():
            T, L, C = flat(x + 0.55, y + 1.4, z0 + 0.3, 0.8)
            stack([(L([(-0.06, 0.6), (-0.1, 0.92)], 0.08), WHITE), (L([(0.06, 0.6), (0.1, 0.92)], 0.08), WHITE), (C(0, 0.5, 0.15), WHITE), (T([(-0.16, 0), (0.16, 0), (0.2, 0.36), (0.3, 0.36), (0.3, 0.42), (-0.3, 0.42), (-0.3, 0.36), (-0.2, 0.36)]), ink)], 0.5)
            for e in (-0.05, 0.05):
                k.put(C(e, 0.52, 0.02), ink)
        add(x + 0.45, y + 1.3, z0 + 0.3, x + 0.65, y + 1.5, z0 + 1.0, hat_)
        for r in range(3):
            for i in range(6):
                folk(x + 0.4 + 0.62 * i + 0.1 * (r % 2), y + 2.35 + 0.66 * r, ch(["sit", "sit", "sit", "cheer", "photo"]) if r < 2 else ch(["cheer", "photo", "wave"]), z0 if r == 2 else z0 - 0.08, kid=(i + r) % 4 == 0, extra=None)

    def dogshow(x, y):
        ground(x + 0.0, y + 0.3, x + 4.2, y + 3.2, lawn)
        for a, h, c in ((0.7, 0.35, a3), (0.0, 0.22, WHITE), (1.4, 0.14, a1)):
            solid(x + 0.1 + a, y + 0.5, z0, 0.66, 0.5, h, c)
            dog(x + 0.43 + a, y + 0.75, z0 + h + 0.001, f=I.way)
        for a, b, c in ((2.3, 1.0, a1), (3.3, 1.7, a2)):                      # hoops
            def ring(a=a, b=b, c=c):
                I.line([(x + a, y + b, z0), (x + a, y + b, z0 + 0.35)], 2.6)
                O = [(x + a, y + b + 0.34 * math.cos(TAU * i / 40), z0 + 0.68 + 0.34 * math.sin(TAU * i / 40)) for i in range(41)]
                I.line(O, 4.4)
                I.line(O, 2.6, c)
            add(x + a - 0.02, y + b - 0.34, z0, x + a + 0.02, y + b + 0.34, z0 + 1.05, ring)
        dog(x + 2.32, y + 1.36, z0 + 0.42, f=I.way)
        for i in range(4):                                                    # poles to weave through
            add(x + 0.9 + 0.5 * i, y + 2.3, z0, x + 0.95 + 0.5 * i, y + 2.35, z0 + 0.62, lambda i=i: (I.line([(x + 0.9 + 0.5 * i, y + 2.3, z0), (x + 0.9 + 0.5 * i, y + 2.3, z0 + 0.62)], 3.4), I.line([(x + 0.9 + 0.5 * i, y + 2.3, z0), (x + 0.9 + 0.5 * i, y + 2.3, z0 + 0.62)], 1.9, (a1, WHITE)[i % 2])))
        dog(x + 1.65, y + 2.55, f=I.way)
        folk(x + 2.0, y + 2.85, "run", f=I.way, floor=lawn, extra=None)
        folk(x + 3.0, y + 0.7, "cheer", floor=lawn, extra=None)
        folk(x + 1.0, y + 1.35, "hold", hold="flowers", floor=lawn, extra=None)
        for i in range(6):
            folk(x + 0.3 + 0.7 * i, y + 3.6 + 0.25 * (i % 2), ch(["photo", "cheer", "stand", "wave"]))
            if i % 2:
                dog(x + 0.65 + 0.7 * i, y + 4.05)

    def chalk(x, y):
        """An artist draws a sea on the pavement."""
        x0_, y0_, d, e = x + 0.2, y + 0.4, 3.7, 2.8

        def art():
            P3 = lambda a, b: (x0_ + d * a, y0_ + e * b, z0 + 0.002)
            F([P3(-0.02, -0.03), P3(1.02, -0.03), P3(1.02, 1.03), P3(-0.02, 1.03)], WHITE)
            F([P3(0, 0), P3(1, 0), P3(1, 1), P3(0, 1)], "#FFD59A", False)
            F([P3(0.68 + 0.17 * math.cos(TAU * i / 40), 0.32 + 0.22 * math.sin(TAU * i / 40)) for i in range(40)], "#F2643D", False)
            for i, c in enumerate(("#2F7FC8", "#4FA8D8", "#7FD0E0", "#2F5FA8")):
                F([P3(j / 30, 0.45 + 0.14 * i + 0.045 * math.sin(j * 0.75 + i * 1.7)) for j in range(31)] + [P3(1, 1), P3(0, 1)], c, False)
            F([P3(0.12 + a, 0.62 + b) for a, b in smooth([(0, 0.1), (0.12, -0.1), (0.3, -0.12), (0.42, 0.0), (0.54, -0.12), (0.52, 0.04), (0.56, 0.16), (0.42, 0.08), (0.2, 0.2)], True, 6)], "#F2A03A", False)
            for a, b in ((0.26, 0.56), (0.36, 0.55), (0.45, 0.58)):
                F([P3(a + p, b + q) for p, q in ((0, 0), (0.035, 0), (0.055, 0.19), (0.02, 0.19))], WHITE, False)
            F([P3(0.19 + 0.014 * math.cos(TAU * i / 14), 0.62 + 0.02 * math.sin(TAU * i / 14)) for i in range(14)], ink, False)
        add(x0_, y0_, z0, x0_ + d, y0_ + e, z0, art)
        folk(x + 3.0, y + 2.4, "sit", z0 - 0.2, f=-I.way, hat="beanie", extra=None)
        for i in range(5):
            add(x + 3.25 + 0.2 * (i % 3), y + 2.62 + 0.2 * (i // 3), z0 + 0.004, x + 3.4 + 0.2 * (i % 3), y + 2.76 + 0.2 * (i // 3), z0 + 0.2, lambda i=i: I.tube((x + 3.32 + 0.2 * (i % 3), y + 2.7 + 0.2 * (i // 3), z0), 0.08, 0.15, "z", WHITE, cap=acc[i]))
        folk(x + 1.6, y + 0.15, "photo")
        for i, act in enumerate(("photo", "point", "stand", "cheer", "phone", "photo")):
            folk(x + 0.3 + 0.7 * i, y + 3.7 + 0.25 * (i % 2), act, kid=i == 1)
        folk(x + 0.0, y + 1.7, "walk", floor=walk)

    def dino(x, y):
        """Bones: a museum day out."""
        solid(x + 0.4, y + 0.9, z0, 3.2, 1.5, 0.28, sh(wood, 0.2), lt(wood, 0.3))

        def bones():
            T, L, C = flat(x + 2.0, y + 1.7, z0 + 0.3, 1.15, -I.way)
            c, d = "#FFF4DC", "#E2CFA8"
            sp = smooth([(-1.55, 0.55), (-1.0, 0.92), (-0.45, 1.1), (0.1, 1.2), (0.5, 1.5), (0.72, 1.82)], False, 8)
            st = [(L([(-0.42, 1.02), (-0.18, 0.66), (-0.42, 0.36), (-0.3, 0.05), (-0.12, 0.03)], 0.1), d), (L([(-0.3, 1.02), (0.08, 0.7), (-0.12, 0.36), (0.08, 0.05), (0.28, 0.03)], 0.12), c)]
            for i in range(6):                                                # ribs
                a = -0.12 + 0.12 * i
                st.append((L([(a, 1.16 + 0.05 * i), (a + 0.12, 0.92 + 0.05 * i), (a + 0.02, 0.68 + 0.08 * i)], 0.055, 6), c))
            st.append((L([(0.46, 1.32), (0.66, 1.14), (0.82, 1.24)], 0.06), c))
            st.append((fix([r for i in range(len(sp) - 1) for r in L([sp[i], sp[i + 1]], 0.05 + 0.1 * min(1, i / 16))]), c))
            st += [(C(p[0], p[1] + 0.05, 0.05), c) for p in sp[4::3]]
            st += [(T([(0.62, 1.86), (0.72, 2.14), (1.0, 2.2), (1.48, 2.0), (1.5, 1.86), (0.96, 1.82)], 4), c), (T([(0.72, 1.8), (1.0, 1.76), (1.4, 1.72), (1.34, 1.62), (0.94, 1.6), (0.72, 1.7)], 3), c)]
            stack(st)
            k.put(C(0.88, 2.02, 0.08, 0.07), ink)
            k.put(C(1.32, 1.98, 0.03), ink)
            for i in range(6):
                k.put(T([(1.02 + 0.075 * i, 1.85), (1.08 + 0.075 * i, 1.85), (1.05 + 0.075 * i, 1.75)]), WHITE)
        add(x + 0.5, y + 1.5, z0 + 0.29, x + 3.5, y + 1.9, z0 + 2.9, bones)
        for i in range(5):                                                    # a class of children and their teacher
            folk(x + 0.6 + 0.55 * i, y + 2.95 + 0.2 * (i % 2), ch(["point", "cheer", "stand", "photo"]), kid=True, extra="pack", hat="cap", hatc=a3)
        folk(x + 3.4, y + 3.0, "point", f=-1, hold="sign")
        for a, b, act in ((0.1, 1.5, "photo"), (4.0, 1.6, "stand"), (1.2, 4.0, "read"), (2.2, 4.1, "point"), (3.0, 4.0, "photo"), (0.2, 3.7, "drink")):
            folk(x + a, y + b, act)

    # ---------------------------------------------------------------- winter
    def bigtree(x, y):
        cx, cy = x + 2.0, y + 1.9
        solid(cx - 0.6, cy - 0.6, z0, 1.2, 1.2, 0.24, a1)

        def tr():
            T, L, C = flat(cx, cy, z0 + 0.24, 1.0)
            stack([(T([(-0.13, 0), (0.13, 0), (0.13, 0.45), (-0.13, 0.45)]), "#7A4828")])
            g = "#1F7A4E"
            for i in range(5):
                w, b, h = 1.32 - 0.23 * i, 0.32 + 0.58 * i, 1.1 - 0.06 * i
                n = 7
                E = [(0, b + h)] + [(w * (1 - 2 * j / (2 * n)) * 1.0, b - (0.1 if j % 2 else 0.0) + 0.1 * abs(1 - j / n)) for j in range(2 * n + 1)]
                A = T(E)
                stack([(A, mix(g, WHITE, 0.05 * i))])
                Sn = _clip(A, T([(p, q + 0.1) for p, q in E]), pc.CT_DIFFERENCE)
                if Sn:
                    k.put(Sn, "#FFFFFF")
                P = [(w * 0.82 * (2 * j / 10 - 1), b + 0.16 + 0.12 * (2 * j / 10 - 1) ** 2 + 0.04) for j in range(11)]
                k.put(_clip(L(P, 0.05, 4), A, AND) or T([(0, 0), (0.001, 0), (0, 0.001)]), a3)
                for j in range(1, 10, 2):
                    stack([(C(P[j][0], P[j][1] + 0.16, 0.07), acc[(i + j) % 5] if (i + j) % 5 != 1 else WHITE)], 0.4)
            stack([(k.poly([(I.p(cx, cy, z0)[0] + p, I.p(cx, cy, z0 + 0.24 + 3.85)[1] + q) for p, q in _star(0, 0, 0.3 * s, 5, 0.5)]), "#FFD84A")])
        add(cx - 0.6, cy - 0.6, z0 + 0.25, cx + 0.6, cy + 0.6, z0 + 4.4, tr)
        for i, (a, b) in enumerate(((0.95, 1.3), (0.9, 1.9), (2.85, 1.2), (2.9, 1.75), (1.3, 2.65), (1.75, 2.75), (2.3, 2.7), (2.75, 2.4))):
            gift(x + a, y + b, acc[i % 5], (WHITE, a3)[i % 2] if i % 5 != 2 else a1, v(0.28, 0.42), v(0.24, 0.4))
        for i in range(5):                                                    # carol singers with their books
            folk(x + 0.7 + 0.5 * i, y + 3.45, "read", top=(a1, a2)[i % 2], wear="coat", hat="santa", extra=None, hold=None)
        for a, b, act in ((0.2, 0.8, "photo"), (3.9, 0.9, "cheer"), (4.0, 2.4, "point"), (0.1, 2.5, "wave"), (0.6, 4.2, "photo"), (1.6, 4.25, "cheer"), (2.6, 4.2, "wave"), (3.6, 4.0, "photo")):
            folk(x + a, y + b, act, kid=a in (4.0, 1.6))

    def rink(x, y):
        def ice():
            O = lambda g: [(x + 2.1 + g * 2.0 * abs(math.cos(t)) ** 0.6 * (1 if math.cos(t) > 0 else -1), y + 1.85 + g * 1.6 * abs(math.sin(t)) ** 0.6 * (1 if math.sin(t) > 0 else -1), z0 + 0.002) for t in (TAU * i / 72 for i in range(72))]
            F(O(1.06), a1)
            F(O(1.0), "#CFEFFA", lw=0.7)
            for q in range(5):
                I.line([(x + 1.0 + 0.4 * q + 0.7 * math.cos(t), y + 1.6 + 0.2 * (q % 3) + 0.45 * math.sin(t), z0 + 0.003) for t in (q + 2.6 * i / 14 for i in range(15))], 0.9, WHITE)
        add(x, y + 0.2, z0, x + 4.2, y + 3.5, z0, ice)
        fl = {"floor": "#CFEFFA", "shoe": WHITE}
        for a, b, act in ((0.8, 1.2, "skate"), (1.5, 0.8, "dance"), (2.3, 1.1, "skate"), (3.2, 1.0, "yoga"), (3.4, 2.0, "skate"), (2.6, 2.1, "skate"), (1.7, 1.9, "cheer"), (0.8, 2.3, "skate"), (1.4, 2.8, "skate"), (2.9, 2.8, "dance")):
            folk(x + a, y + b, act, extra=None, kid=rng.random() < 0.3, **fl)
        folk(x + 2.05, y + 2.7, "sit", z0 - 0.26, extra=None, **fl)           # somebody has sat down
        solid(x + 3.75, y + 3.6, z0, 0.5, 0.7, 0.75, a4, a3)
        for i in range(5):
            folk(x + 0.3 + 0.68 * i, y + 3.95, ch(["wave", "photo", "drink", "cheer"]))

    def snowfight(x, y):
        for a, b in ((0.4, 0.9), (3.1, 0.9)):                                 # two forts of snow
            for i in range(4):
                for j in range(2):
                    solid(x + a + 0.0, y + b + 0.42 * i, z0 + 0.26 * j, 0.36, 0.4, 0.26, "#EAF4FF", WHITE)
        for i, (a, b) in enumerate(((0.05, 1.1), (0.0, 1.8), (0.15, 2.5), (3.85, 1.1), (3.9, 1.8), (3.8, 2.5))):
            folk(x + a, y + b, ("wave", "cheer", "point")[i % 3], f=I.way if i < 3 else -I.way, kid=i % 3 != 1, extra=None)
        for i in range(8):
            a, b, z = 1.0 + 0.27 * i, 1.0 + (i * 0.7) % 1.6, 0.75 + 0.5 * math.sin(i * 1.3)
            add(x + a - 0.06, y + b - 0.06, z0 + z, x + a + 0.06, y + b + 0.06, z0 + z + 0.12, lambda a=a, b=b, z=z: stack([(k.ell(*I.p(x + a, y + b, z0 + z + 0.06), 0.085 * s), WHITE)], 0.5))
        folk(x + 1.8, y + 0.4, "run", hat="police", top="#2F4A9A", legs="#23305E", wear="tee", extra=None)
        snowman(x + 2.0, y + 2.2, 1.1)
        for i in range(5):
            folk(x + 0.5 + 0.75 * i, y + 3.6 + 0.3 * (i % 2), ch(["cheer", "photo", "wave", "jump"]), kid=i % 2 == 0)
        dog(x + 1.4, y + 3.1)

    def grotto(x, y):
        """Children wait to see him."""
        solid(x + 0.3, y + 0.2, z0, 2.0, 1.5, 0.24, a1, lt(a1, 0.15))

        def throne():
            B(x + 0.85, y + 0.4, z0 + 0.24, 0.85, 0.2, 1.35, a3)
            B(x + 0.85, y + 0.6, z0 + 0.24, 0.85, 0.5, 0.38, sh(a1, 0.25))
        add(x + 0.85, y + 0.4, z0 + 0.24, x + 1.7, y + 1.1, z0 + 1.6, throne)
        folk(x + 1.27, y + 1.13, "sit", z0 + 0.36, h=1.25, top="#D8303A", legs="#D8303A", wear="tee", hat="santa", extra=None, beard="#FFFFFF", style="bald", f=I.way, shoe=ink)
        folk(x + 0.55, y + 1.3, "hold", z0 + 0.24, hold="gift", top="#2F9A5A", legs=a1, wear="tee", hat="santa", hatc="#2F9A5A", kid=True, extra=None, floor=a1)
        folk(x + 2.05, y + 1.3, "wave", z0 + 0.24, top="#2F9A5A", legs=a1, wear="tee", hat="santa", hatc="#2F9A5A", kid=True, extra=None, floor=a1)
        for i, (a, b) in enumerate(((2.7, 0.3), (3.15, 0.35), (2.75, 0.75), (3.2, 0.85), (3.6, 0.5), (3.65, 1.0))):
            gift(x + a, y + b, acc[(i + 1) % 5], WHITE if i % 2 else a3 if (i + 1) % 5 != 2 else a1, 0.34, 0.24 + 0.1 * (i % 3))
        gift(x + 2.85, y + 0.5, a2, WHITE, 0.32, 0.3, z0 + 0.3)
        for i in range(8):                                                    # the queue bends
            a, b = (1.3 + 0.55 * i, 2.35) if i < 5 else (3.5 - 0.6 * (i - 5), 3.2)
            folk(x + a, y + b, ch(["stand", "wave", "jump", "stand"]), f=-I.way, kid=i % 2 == 0)
        folk(x + 1.5, y + 3.3, "photo")
        for a in (0.4, 1.2, 2.3, 3.3):
            folk(x + a, y + 4.1, ch(["walk", "phone", "drink"]), hold=ch(["gift", None]))
        snowman(x + 0.4, y + 3.1)

    def snowmen(x, y):
        """Whose is the best?"""
        for i in range(6):
            a, b = 0.6 + 1.4 * (i % 3), 0.7 + 1.5 * (i // 3)
            snowman(x + a, y + b, (1.0, 1.35, 0.8, 0.9, 1.15, 1.45)[i])
            folk(x + a + 0.6, y + b + 0.25, ch(["hug", "point", "cheer", "sweep"]), f=-I.way, kid=i % 2 == 0, extra=None)
        folk(x + 1.8, y + 3.2, "read", hat="brim", wear="coat")
        folk(x + 2.5, y + 3.3, "hold", hold="flowers")
        for i in range(5):
            folk(x + 0.3 + 0.8 * i, y + 4.0, ch(["photo", "cheer", "point"]))

    def sleigh(x, y):
        """A stop on the way."""
        for i in range(3):
            for e in (0.0, 0.75):
                stag(x + 2.35 + 0.85 * i, y + 1.0 + e, nose=i == 2 and e > 0)
        add(x + 1.7, y + 1.52, z0 + 0.5, x + 4.3, y + 1.53, z0 + 0.8, lambda: [I.line([(x + 1.7, y + 1.45 + e, z0 + 0.55), (x + 4.1, y + 1.45 + e, z0 + 0.72)], 1.2, a3) for e in (-0.02, 0.1)])

        def sl():
            for b in (y + 0.95, y + 1.9):
                I.line([(x + 0.15, b, z0 + 0.06), (x + 1.75, b, z0 + 0.06), (x + 1.95, b, z0 + 0.3)], 3.2, a3)
            B(x + 0.25, y + 1.0, z0 + 0.2, 1.4, 0.85, 0.42, "#D8303A")
            F([(x + 0.25, y + 1.853, z0 + 0.42), (x + 1.65, y + 1.853, z0 + 0.42), (x + 1.65, y + 1.853, z0 + 0.5), (x + 0.25, y + 1.853, z0 + 0.5)], a3, False)
        add(x + 0.2, y + 0.95, z0, x + 1.75, y + 1.9, z0 + 0.62, sl)

        def sack():
            T, L, C = flat(x + 0.65, y + 1.4, z0 + 0.62, 1.0)
            stack([(T([(-0.42, 0.0), (0.42, 0.0), (0.5, 0.4), (0.24, 0.78), (0.3, 0.98), (-0.3, 0.98), (-0.22, 0.78), (-0.5, 0.4)], 5), "#A8703E"), (T([(-0.24, 0.74), (0.24, 0.74), (0.24, 0.82), (-0.24, 0.82)]), a3), (T([(-0.24, 0.98), (0.02, 0.98), (0.02, 1.2), (-0.24, 1.2)]), a2), (C(0.16, 1.06, 0.12), a5)])
        add(x + 0.3, y + 1.2, z0 + 0.63, x + 1.0, y + 1.6, z0 + 1.8, sack)
        folk(x + 1.35, y + 1.45, "wave", z0 + 0.5, h=1.12, top="#D8303A", legs="#D8303A", wear="coat", hat="santa", extra=None, beard="#FFFFFF", style="bald", f=I.way, floor="#D8303A")
        for i in range(7):
            folk(x + 0.3 + 0.62 * i, y + 3.0 + 0.35 * (i % 2), ch(["cheer", "photo", "jump", "wave", "point"]), kid=i % 2 == 0)
        for i in range(4):
            folk(x + 0.6 + 1.0 * i, y + 4.1, ch(["cheer", "photo", "phone"]))

    # ---------------------------------------------------------------- the 31st of October
    def haunted(x, y):
        def hs():
            c, r = "#6A4A8A", "#3A2A5A"
            B(x + 0.5, y + 0.3, z0, 2.3, 1.6, 1.35, c)
            t = z0 + 1.35
            F([(x + 0.4, y + 2.0, t), (x + 2.9, y + 2.0, t), (x + 2.9, y + 1.1, t + 0.7), (x + 0.4, y + 1.1, t + 0.7)], r)
            F([(x + 2.9, y + 2.0, t), (x + 2.9, y + 0.2, t), (x + 2.9, y + 1.1, t + 0.7)], sh(c, 0.4))
            e = y + 1.903
            for a in (0.75, 1.95):                                            # windows for eyes, a door for a mouth
                F([(x + a, e, z0 + 0.72), (x + a + 0.5, e, z0 + 0.72), (x + a + (0.5 if a < 1 else 0.0), e, z0 + 1.02), (x + a + 0.25, e, z0 + 1.18), (x + a + (0.0 if a < 1 else 0.5), e, z0 + 1.18)], "#FFE36A")
                F([(x + a + 0.2, e + 0.001, z0 + 0.74), (x + a + 0.32, e + 0.001, z0 + 0.74), (x + a + 0.32, e + 0.001, z0 + 0.94), (x + a + 0.2, e + 0.001, z0 + 0.94)], ink, False)
            F([(x + 1.25, e, z0), (x + 2.05, e, z0), (x + 2.05, e, z0 + 0.5)] + [(x + 1.65 + 0.4 * math.cos(q), e, z0 + 0.42 + 0.22 * math.sin(q)) for q in (math.pi * i / 10 for i in range(11))], ink)
            for i in range(4):
                F([(x + 1.3 + 0.19 * i, e + 0.002, z0 + 0.56), (x + 1.46 + 0.19 * i, e + 0.002, z0 + 0.56), (x + 1.38 + 0.19 * i, e + 0.002, z0 + 0.4)], WHITE, False)
            F([(x + 2.803, y + 0.7, z0 + 0.5), (x + 2.803, y + 1.4, z0 + 0.5), (x + 2.803, y + 1.4, z0 + 1.1), (x + 2.803, y + 0.7, z0 + 1.1)], "#FFE36A")
            I.line([(x + 2.804, y + 1.05, z0 + 0.5), (x + 2.804, y + 1.05, z0 + 1.1)], 1.2)
            I.line([(x + 2.804, y + 0.7, z0 + 0.8), (x + 2.804, y + 1.4, z0 + 0.8)], 1.2)
        add(x + 0.4, y + 0.2, z0, x + 2.9, y + 2.0, z0 + 2.05, hs)
        add(x + 1.2, y + 2.0, z0, x + 2.1, y + 4.0, z0, lambda: F([(x + 1.25, y + 2.0, z0 + 0.001), (x + 2.05, y + 2.0, z0 + 0.001), (x + 2.05, y + 4.0, z0 + 0.001), (x + 1.25, y + 4.0, z0 + 0.001)], "#C8323A"))
        ghost(x + 3.4, y + 0.9, z0 + 0.5)
        for a in (0.95, 2.35):
            pumpkin(x + a, y + 2.3, 0.26)
        for i in range(4):
            folk(x + 1.65, y + 2.45 + 0.5 * i, ch(["stand", "walk"]), kid=i % 2 == 0, floor="#C8323A", hold="bucket")
        for a, b, act in ((3.2, 2.4, "run"), (3.8, 2.8, "cheer"), (3.0, 3.5, "photo"), (0.4, 3.2, "photo"), (0.5, 4.0, "point"), (3.6, 4.0, "run")):
            folk(x + a, y + b, act)

    def grave(x, y):
        ground(x + 0.0, y + 0.2, x + 4.2, y + 3.3, lawn)
        for i in range(8):
            a, b = 0.35 + 1.05 * (i % 4), 0.5 + 1.5 * (i // 4)

            def stone(a=a, b=b, i=i):
                c = "#A8A4B8"
                F([(x + a, y + b, z0 + 0.0), (x + a + 0.5, y + b, z0), (x + a + 0.5, y + b, z0 + 0.42)] + [(x + a + 0.25 + 0.25 * math.cos(q), y + b, z0 + 0.42 + (0.25 if i % 3 else 0.0) * math.sin(q)) for q in (math.pi * j / 10 for j in range(11))], c)
                F([(x + a + 0.1, y + b + 0.002, z0 + 0.3), (x + a + 0.4, y + b + 0.002, z0 + 0.3), (x + a + 0.4, y + b + 0.002, z0 + 0.35), (x + a + 0.1, y + b + 0.002, z0 + 0.35)], sh(c, 0.4), False)
                F([(x + a + 0.15, y + b + 0.002, z0 + 0.2), (x + a + 0.35, y + b + 0.002, z0 + 0.2), (x + a + 0.35, y + b + 0.002, z0 + 0.24), (x + a + 0.15, y + b + 0.002, z0 + 0.24)], sh(c, 0.4), False)
            add(x + a, y + b, z0 + 0.002, x + a + 0.5, y + b + 0.01, z0 + 0.7, stone)
        for i, (a, b) in enumerate(((0.6, 1.2), (1.5, 1.35), (2.5, 1.2), (3.4, 1.35), (1.0, 2.75), (2.0, 2.9), (3.0, 2.75))):      # they dance
            folk(x + a, y + b, "dance" if i % 2 else "cheer", skin="#9AC87A", hair="#4A5A3A", wear=ch(["suit", "coat", "dress", "stripes"]), extra=None, hat=None, floor=lawn, costume=None, style=ch(["spike", "short", "long"]))
        ghost(x + 2.1, y + 0.5, z0 + 0.7)
        tree(x + 4.0, y + 0.5, 1.2)
        for i in range(6):
            folk(x + 0.3 + 0.75 * i, y + 3.7 + 0.25 * (i % 2), ch(["photo", "dance", "run", "cheer"]))

    def coven(x, y):
        """Soup is nearly ready."""
        cx, cy = x + 2.0, y + 1.5

        def pot():
            for q in range(5):
                I.line([(cx - 0.4 + 0.2 * q, cy + 0.35, z0), (cx + 0.3 - 0.15 * q, cy + 0.1, z0 + 0.12)], 3.0, "#7A4828")
            T, L, C = flat(cx, cy, z0 + 0.1, 1.0)
            for a, h in ((-0.35, 0.4), (-0.12, 0.55), (0.12, 0.5), (0.35, 0.42)):
                k.put(T([(a - 0.14, 0), (a - 0.1, h * 0.6), (a, h), (a + 0.12, h * 0.5), (a + 0.14, 0)], 4), "#FF9A2E")
            stack([(T([(-0.62, 0.95), (-0.72, 0.55), (-0.5, 0.16), (0, 0.06), (0.5, 0.16), (0.72, 0.55), (0.62, 0.95)], 5), "#3A3450"), (C(0, 0.95, 0.7, 0.24), "#4A4462"), (C(0, 0.95, 0.58, 0.18), "#8AE05A")])
            for a, b, r in ((-0.25, 1.02, 0.12), (0.12, 1.08, 0.15), (0.34, 1.0, 0.09), (-0.05, 1.45, 0.08), (0.2, 1.62, 0.1), (-0.2, 1.8, 0.07), (0.05, 2.0, 0.09)):
                stack([(C(a, b, r), "#A8F07A")], 0.5)
        add(cx - 0.55, cy - 0.55, z0, cx + 0.55, cy + 0.55, z0 + 2.1, pot)
        for a, b, f in ((1.0, 1.5, 1), (2.0, 0.6, 1), (3.0, 1.5, -1)):
            folk(x + a, y + b, ch(["cheer", "point", "sweep"]), f=f * I.way, skin="#A8D07A" if a == 2.0 else ch(SK), wear="dress", top="#4A2F7A", hat="witch", style="long", extra=None, costume=None)
        for i in range(4):
            pumpkin(x + 0.4 + 1.1 * i, y + 2.5, (0.24, 0.3, 0.2, 0.28)[i])

        def cat():
            T, L, C = flat(x + 3.8, y + 2.0, z0, 0.6, -I.way)
            stack([(L([(-0.3, 0.2), (-0.6, 0.4), (-0.5, 0.8)], 0.12, 6), "#2A2438"), (C(0, 0.35, 0.32, 0.36), "#2A2438"), (C(0.08, 0.82, 0.25, 0.22), "#2A2438"), (T([(-0.14, 0.9), (-0.12, 1.2), (0.04, 1.02)]), "#2A2438"), (T([(0.3, 0.9), (0.3, 1.2), (0.12, 1.02)]), "#2A2438")])
            for e in (0.0, 0.18):
                k.put(C(e, 0.83, 0.05), "#FFE36A")
        add(x + 3.65, y + 1.9, z0, x + 3.95, y + 2.1, z0 + 0.7, cat)
        for i in range(6):
            folk(x + 0.3 + 0.75 * i, y + 3.5 + 0.3 * (i % 2), ch(["photo", "stand", "point", "run", "cheer"]), kid=i % 2 == 1, hold=ch([None, "bucket"]))

    def patch(x, y):
        """The largest pumpkin anybody has seen."""
        ground(x + 0.0, y + 0.2, x + 4.2, y + 3.2, mix("#8A6A42", lawn, 0.35))
        pumpkin(x + 1.9, y + 1.4, 1.15)

        def lad():
            for e in (0, 0.26):
                I.line([(x + 2.75 + e, y + 2.3, z0), (x + 2.35 + e, y + 2.0, z0 + 1.35)], 1.8, "#F2D8A0")
            for i in range(6):
                t = (i + 0.5) / 6
                I.line([(x + 2.75 - 0.4 * t, y + 2.3 - 0.3 * t, z0 + 1.35 * t), (x + 3.01 - 0.4 * t, y + 2.3 - 0.3 * t, z0 + 1.35 * t)], 1.4, "#F2D8A0")
        add(x + 2.35, y + 2.21, z0 + 0.01, x + 3.0, y + 2.31, z0 + 1.35, lad)
        folk(x + 2.75, y + 2.42, "cheer", z0 + 0.45, extra=None, hat="straw", costume=None)
        for i, (a, b, q) in enumerate(((0.4, 0.6, 0.24), (0.5, 2.2, 0.3), (0.95, 2.75, 0.22), (3.6, 0.8, 0.28), (3.8, 1.8, 0.24), (3.4, 2.8, 0.3), (1.7, 2.85, 0.2))):
            pumpkin(x + a, y + b, q, face=i % 2 == 0)
        folk(x + 0.3, y + 1.5, "photo", floor=lawn)
        for i in range(6):
            folk(x + 0.3 + 0.75 * i, y + 3.6 + 0.3 * (i % 2), ch(["photo", "point", "cheer", "hold"]), kid=i % 2 == 0, hold=ch([None, "bucket"]))

    def spider(x, y):
        cx, cy = x + 2.0, y + 1.7

        def web():
            P3 = lambda r, i: (cx + r * math.cos(TAU * i / 12), cy + r * math.sin(TAU * i / 12), z0 + 0.002)
            for i in range(12):
                I.line([(cx, cy, z0 + 0.002), P3(1.75, i)], 1.5, "#F4F2FF")
            for r in (0.5, 0.9, 1.3, 1.65):
                I.line([p for i in range(12) for p in (P3(r, i), P3(r * 0.92, i + 0.5))] + [P3(r, 0)], 1.3, "#F4F2FF")
        add(cx - 1.7, cy - 1.6, z0, cx + 1.7, cy + 1.6, z0, web)

        def sp():
            T, L, C = flat(cx, cy, z0 + 0.1, 1.0, I.way)
            c = "#4A3478"
            st = []
            for e in (-1, 1):
                for a, h, b in ((1.5, 1.25, -0.2), (1.25, 1.55, 0.25), (1.1, 1.05, -0.55), (0.75, 0.9, -0.75)):
                    st.append((L([(e * 0.2, 0.6), (e * a * 0.62, h), (e * a, b)], 0.1, 7), sh(c, 0.2)))
            stack(st + [(C(0, 0.95, 0.62, 0.55), c), (C(0, 0.42, 0.38, 0.34), lt(c, 0.12))])
            for i in range(3):
                k.put(_clip(C(0, 0.95, 0.62, 0.55), L([(-0.6, 1.0 + 0.2 * i), (0, 0.88 + 0.2 * i), (0.6, 1.0 + 0.2 * i)], 0.07, 6), AND), a1)
            for a, b, r in ((-0.14, 0.5, 0.11), (0.14, 0.5, 0.11), (-0.27, 0.62, 0.05), (0.27, 0.62, 0.05)):
                k.put(C(a, b, r), WHITE)
                k.put(C(a + 0.02, b - 0.02, r * 0.5), ink)
            for e in (-1, 1):
                k.put(T([(e * 0.05, 0.24), (e * 0.13, 0.24), (e * 0.08, 0.08)]), WHITE)
        add(cx - 0.6, cy - 0.6, z0 + 0.004, cx + 0.6, cy + 0.6, z0 + 1.7, sp)
        for a, b, act in ((0.2, 0.4, "run"), (3.9, 0.5, "run"), (0.1, 2.2, "photo"), (4.0, 2.4, "cheer"), (0.5, 3.5, "photo"), (1.3, 3.9, "run"), (2.2, 3.7, "point"), (3.0, 4.0, "photo"), (3.7, 3.5, "run")):
            folk(x + a, y + b, act)

    more = {"hydrant": hydrant, "octopus": octopus, "chess": chess, "balloon": balloon, "tug": tug, "magic": magic, "dogshow": dogshow, "chalk": chalk, "dino": dino}
    winter = {"bigtree": bigtree, "rink": rink, "snowfight": snowfight, "grotto": grotto, "snowmen": snowmen, "sleigh": sleigh}
    spooky = {"haunted": haunted, "grave": grave, "coven": coven, "patch": patch, "spider": spider}

    scenes = {"concert": stage, "market": market, "wedding": wedding, "film": film, "works": works, "rescue": rescue, "robbery": robbery, "skate": skate, "cinema": cinema, "parade": parade, "park": park, "food": food, "saucer": saucer, "moving": moving, "court": court, "rally": rally}
    if snow:
        scenes = {q: scenes[q] for q in ("concert", "market", "wedding", "film", "rescue", "robbery", "cinema", "parade", "food", "saucer", "moving")}
    elif eve:
        scenes = {q: scenes[q] for q in ("concert", "market", "film", "rescue", "robbery", "cinema", "parade", "food", "saucer", "moving")}
    first = list((winter if snow else spooky if eve else {}))
    rng.shuffle(first)
    scenes.update(winter if snow else spooky if eve else more)
    if theme:
        scenes.update({q: more[q] for q in ("magic", "octopus", "dogshow")})
    order = [q for q in scenes if q not in first]
    rng.shuffle(order)
    order = [q for p in zip(first, order) for q in p] + order[len(first):]    # a holiday story, then an everyday one
    if scene:
        return scene(SimpleNamespace(**locals()))
    # ================================================================ lay out the blocks round the middle of the page
    ox, oy = v(-1.5, 1.5) - BL / 2, v(-1.5, 1.5) - BL / 2
    if giant:                                                                 # it sits in the middle of the page
        ox, oy = v(1.2, 1.8) - BL / 2, v(1.2, 1.8) - BL / 2
        ns = SimpleNamespace(**locals())
    R_ = 6
    cells = [(i, j) for i in range(-R_, R_ + 1) for j in range(-R_, R_ + 1)]
    seen = []
    for i, j in cells:
        x, y = ox + i * PT, oy + j * PT
        P = [I.p(a, b, q) for a in (x, x + BL) for b in (y, y + BL) for q in (0, 5.5)]
        if max(p[0] for p in P) > 0 and min(p[0] for p in P) < X and max(p[1] for p in P) > 0 and min(p[1] for p in P) < Y:
            seen.append((i, j))
    seen.sort(key=lambda q: (lambda p: math.hypot(p[0] - X / 2, p[1] - Y / 2))(I.p(ox + q[0] * PT + BL * 0.6, oy + q[1] * PT + BL * 0.6)))
    told = []
    dash = mix(road, WHITE, 0.8)
    for i, j in seen:                                                         # roads first: marks and crossings
        x, y = ox + i * PT, oy + j * PT

        def marks(x=x, y=y):
            for q in range(6):
                a = 0.75 + 1.05 * q
                if a + 0.55 < BL:
                    F([(x + a, y + BL + RD / 2 - 0.035, 0.001), (x + a + 0.55, y + BL + RD / 2 - 0.035, 0.001), (x + a + 0.55, y + BL + RD / 2 + 0.035, 0.001), (x + a, y + BL + RD / 2 + 0.035, 0.001)], dash, False)
                    F([(x + BL + RD / 2 - 0.035, y + a, 0.001), (x + BL + RD / 2 + 0.035, y + a, 0.001), (x + BL + RD / 2 + 0.035, y + a + 0.55, 0.001), (x + BL + RD / 2 - 0.035, y + a + 0.55, 0.001)], dash, False)
            for q in range(7):                                                # zebras at the corner
                a = 0.15 + 0.36 * q
                F([(x + BL + a, y + BL - 0.85, 0.001), (x + BL + a + 0.2, y + BL - 0.85, 0.001), (x + BL + a + 0.2, y + BL - 0.1, 0.001), (x + BL + a, y + BL - 0.1, 0.001)], dash, False)
                F([(x + BL - 0.85, y + BL + a, 0.001), (x + BL - 0.1, y + BL + a, 0.001), (x + BL - 0.1, y + BL + a + 0.2, 0.001), (x + BL - 0.85, y + BL + a + 0.2, 0.001)], dash, False)
        add(x + BL * 0, y + BL * 0, -0.02, x + PT, y + PT, -0.01, marks)
    for n, (i, j) in enumerate(seen):
        x, y = ox + i * PT, oy + j * PT

        def plate(x=x, y=y, pav=ch([0, 0, 1, 1, 2]), pc_=mix(walk, ch(walls), 0.42)):
            B(x, y, 0, BL, BL, z0, mix(walk, ink, 0.1), top=walk)
            if pav:
                n = 10
                for a in range(n):
                    for b in range(3, n):
                        if (a + b) % 2 == 0 if pav == 1 else b % 2 == 0:
                            u, w, d = x + BL * a / n, y + BL * b / n, BL / n
                            F([(u, w, z0 + 0.0003), (u + d, w, z0 + 0.0003), (u + d, w + d, z0 + 0.0003), (u, w + d, z0 + 0.0003)], pc_, False)
            for q in range(1, int(BL / 0.74) + 1):
                I.line([(x + 0.74 * q, y, z0 + 0.0005), (x + 0.74 * q, y + BL, z0 + 0.0005)], 0.3, mix(walk, ink, 0.18))
                I.line([(x, y + 0.74 * q, z0 + 0.0005), (x + BL, y + 0.74 * q, z0 + 0.0005)], 0.3, mix(walk, ink, 0.18))
        add(x, y, 0, x + BL, y + BL, z0, plate)
        what = order[n % len(order)]
        if giant:
            if (i, j) == (0, 0):
                giant(ns, x + BL / 2, y + BL / 2)
                continue
            what = order[(n - 1) % len(order)]
        told.append(what)
        e = terrace(x, y, what == "robbery", what in ("saucer", "parade", "rescue", "balloon", "bigtree", "octopus", "hydrant", "dino"))
        a = max(e, 0.25) + (BL - max(e, 0.25) - 4.3) / 2
        a = min(a, BL - 4.55)
        scenes[what](x + a, y + 3.0)
        side = [x + BL - 0.62] + ([x + 0.62] if e < 1 else [])                # the edges of the square are lived in too
        for q, sx in enumerate(side):
            if snow or what in ("park", "skate", "court"):
                tree(sx, y + 4.6, v(0.9, 1.1))
            for t in range(2):
                sy = y + 3.35 + 1.75 * t + v(0, 0.3)
                if theme and rng.random() < 0.45:
                    if snow:
                        snowman(sx, sy + 0.5, v(0.8, 1.1)) if rng.random() < 0.5 else [gift(sx - 0.35 + 0.4 * (g_ % 2), sy + 0.2 + 0.42 * (g_ // 2), acc[(g_ * 2 + t) % 5], WHITE) for g_ in range(3)]
                    else:
                        [pumpkin(sx - 0.2 + 0.45 * (g_ % 2), sy + 0.3 + 0.35 * g_, (0.26, 0.2, 0.3)[g_]) for g_ in range(3)]
                    continue
                kd = ch(["bench", "bed", "statue", "kiosk", "racks", "dogs", "busker", "bench", "chat", "chat"])
                corner(kd, sx, sy)
        # passers-by, lamps and trees along the kerb
        for q in range(3):
            folk(x + v(0.4, BL - 0.4), y + BL - v(0.12, 0.3), ch(["walk", "walk", "phone", "walk", "run", "drink", "stand"]), hold=ch([None, None, None, "umbrella", "ice", "flowers", "cane"]), extra=ch([None, "bag", "pack"]))
        for a_, b_ in ((BL - 0.2, BL - 0.9), (0.3, BL - 0.2)):
            lamp(x + a_, y + b_)
        # traffic: x-road in front, y-road at the side; everybody drives on the right
        used = []
        yy = y + BL + RD * 0.27
        t = rng.random()
        run_ = (n == 2)                                                       # one street belongs to the runners
        if run_:
            def gate(x=x, y=y):
                for b in (0.12, RD - 0.12):
                    I.line([(x + 5.6, y + BL + b, 0), (x + 5.6, y + BL + b, 2.1)], 3.6, WHITE)
                F([(x + 5.6, y + BL + 0.12, 1.55), (x + 5.6, y + BL + RD - 0.12, 1.55), (x + 5.6, y + BL + RD - 0.12, 2.1), (x + 5.6, y + BL + 0.12, 2.1)], a1)
                _sign(I, "FINISH", "x", x + 5.603, y + BL + RD / 2, 1.64, 0.38, WHITE)
            add(x + 5.59, y + BL + 0.1, 0, x + 5.61, y + BL + RD - 0.1, 2.1, gate)
            for q in range(12):
                folk(x + 0.5 + 0.43 * q, y + BL + 0.4 + ((q * 7) % 5) * 0.45, "run", 0.0, f=I.way, wear=ch(["shorts", "tee"]), extra=None, hat=ch([None, "cap"]), hold=None, floor=road)
            folk(x + 6.2, y + BL + 1.2, "cheer", 0.0, f=I.way, wear="shorts", extra=None, floor=road)
        else:
            u = x + v(0.1, 0.8)
            for lane in (0.26, 0.74):
                u = x + v(0.0, 1.2)
                while u < x + BL - 1.2:
                    t = rng.random()
                    yy = y + BL + RD * lane
                    if t < 0.14:
                        bus(u, yy - 0.5, "x", ch(acc))
                        u += 4.4
                    elif t < 0.28:
                        truck(u, yy - 0.52, "x", ch(acc), ch([WHITE, a3]), ch(["POST", "MILK", "FISH", "BREAD", "TOYS"]))
                        u += 3.5
                    elif t < 0.7:
                        car(u + 1.1, yy, "x")
                        u += 2.6
                    elif t < 0.8:
                        folk(u + 0.4, yy, ch(["bike", "bike", "scoot"]), 0.0, f=I.way, hat=ch(["helmet", "cap", None]), extra=ch([None, "pack"]), floor=road)
                        u += 1.2
                    else:
                        u += v(1.0, 2.2)
        for lane in (0.26, 0.74):
            u = y + v(0.0, 1.4)
            while u < y + BL - 1.4:
                t = rng.random()
                xx = x + BL + RD * lane
                if t < 0.13:
                    bus(xx - 0.5, u, "y", ch(acc))
                    u += 4.4
                elif t < 0.65:
                    car(xx, u + 1.1, "y")
                    u += 2.6
                elif t < 0.76:
                    folk(xx, u + 0.4, "bike", 0.0, f=-I.way, hat=ch(["helmet", None]), floor=road)
                    u += 1.2
                else:
                    u += v(1.0, 2.4)
        for q in range(rng.choice([1, 2, 3])):                                # on the zebra
            folk(x + BL + v(0.4, RD - 0.4), y + BL - v(0.25, 0.7), "walk", 0.0, floor=road, hold=ch([None, "umbrella", None, "flowers"]), kid=q == 2)
        if rng.random() < 0.4:                                                # an officer directs the traffic
            cx, cy = x + BL + RD / 2, y + BL + RD / 2
            add(cx - 0.35, cy - 0.35, 0, cx + 0.35, cy + 0.35, 0.18, lambda cx=cx, cy=cy: I.tube((cx, cy, 0), 0.35, 0.18, "z", WHITE))
            folk(cx, cy, "point", 0.18, top="#2F4A9A", legs="#23305E", wear="tee", hat="police", extra=None, floor=WHITE)
    I.flush()
    if snow:                                                                  # snow in the air
        for _ in range(int(150 * X * Y)):
            k.put(k.ell(v(0, X), v(0, Y), ch([0.0016, 0.0022, 0.003])), "#FFFFFF")
    if eve:                                                                   # bats
        for _ in range(int(9 * X * Y)):
            x, y, r, t = v(0.03, X - 0.03), v(0.03, Y - 0.03), v(0.013, 0.02), v(-0.3, 0.3)
            half = [(0.0, -0.15), (0.12, -0.32), (0.16, -0.12), (0.45, -0.42), (1.0, -0.3), (0.86, 0.12), (0.66, 0.0), (0.5, 0.2), (0.32, 0.06), (0.14, 0.3), (0.0, 0.42)]
            A = k.poly([(x + a * r, y + b * r) for a, b in _rot(half + [(-a, b) for a, b in half[-2:0:-1]], t)])
            k.put(_off(A, 0.0011 * k.U, pc.JT_ROUND), "#F4E8FF")
            k.put(A, "#2A1840")
    seal(doc, W, H)
    nice = {"concert": "Street Concert", "market": "Market", "wedding": "Wedding", "film": "Film Set", "works": "Building Site", "rescue": "Cat Rescue", "robbery": "Bank Robbery", "skate": "Skate Park", "cinema": "Open Air Cinema", "parade": "Parade", "park": "Park", "food": "Food Truck", "saucer": "UFO", "moving": "Moving Day", "court": "Basketball Game", "rally": "Rally",
            "hydrant": "Water Fun", "octopus": "Giant Octopus", "chess": "Giant Chess", "balloon": "Hot Air Balloon", "tug": "Tug Of War", "magic": "Magic Show", "dogshow": "Dog Show", "chalk": "Chalk Art", "dino": "Dinosaur Bones", "bigtree": "Christmas Tree", "rink": "Ice Rink", "snowfight": "Snowball Fight", "grotto": "Santa", "snowmen": "Snowmen", "sleigh": "Reindeer Sleigh", "haunted": "Haunted House", "grave": "Graveyard Dance", "coven": "Witches", "patch": "Giant Pumpkin", "spider": "Giant Spider"}
    T3 = [nice[q] for q in told[:3]]
    key, what, tag = {"winter": ("story_winter", "Busy Christmas City In The Snow", ["christmas", "winter", "snow", "santa", "holiday", "gifts"]), "spook": ("story_spooky", "Busy Halloween City", ["halloween", "pumpkins", "costumes", "spooky", "ghosts", "trick or treat"])}.get(theme, ("story_city", "Busy Isometric City Full Of People And Stories", []))
    title = "%s With %s, %s And %s, Detailed %sSearch And Find Illustration" % (what, *T3, "Isometric " if theme else "")
    kind = {"winter": "Christmas City", "spook": "Halloween City"}.get(theme, "Busy City")
    return doc, _out(key, "%s: %s, %s, %s" % (kind, *T3), title, ["%s Isometric" % kind, "City Life With Many People", "Search And Find Illustration"], "Something else goes on at every corner: %s." % ", ".join(nice[q].lower() for q in told[:6]),
                     tag + ["isometric", "city", "people", "crowd", "street", "city life", "search and find", "busy", "detailed", "shops", "traffic", *[q.lower() for q in T3[:2]]], [walls[0], *acc[:3]], road)


def story_city(rng, W, H, pal=None):
    return _city(rng, W, H)


def story_winter(rng, W, H, pal=None):
    return _city(rng, W, H, "winter")


def story_spooky(rng, W, H, pal=None):
    return _city(rng, W, H, "spook")


STYLES = {"story_city": "Busy city, a story on every block (isometric)", "story_winter": "Busy Christmas city in the snow (isometric)", "story_spooky": "Busy Halloween city (isometric)"}
GENERATORS = {"story_city": story_city, "story_winter": story_winter, "story_spooky": story_spooky}
