"""Holiday versions of the patterned scenes: the city, the hills, the still life and the animals, dressed for ten occasions.

A Theme holds the colours of one occasion and draws its things: what hangs on roofs and between houses, what grows as trees,
what stands on the ground and what is in the sky. The scenes themselves live in geoart12 and geoart13 and ask the theme."""
import math

from .core import Doc, luminance, mix
from . import retro3d as _r3  # noqa: F401  (loaded first: the drawing helpers lean on it)
from .geoart import AND, _clip, _ell, _polys
from .geoart12 import PATS, Kit, _heart_at, _join
from .geoart3 import _rect

TAU = 2 * math.pi
WHITE = "#FFFFFF"

# (ink, sky top and bottom, sun or moon, six colours, ground)
COLORS = {
    "christmas": [("#0E1B2A", ["#14284A", "#4A7C9E"], "#FFE9A8", ["#C8102E", "#1E6B45", "#E8B04A", "#F4E6CF", "#8E1B2E", "#5FA38A"], "#F4F8FB"), ("#3A1418", ["#F7EBD8", "#F6CFC2"], "#D7263D", ["#C8102E", "#2E7D5B", "#E9A93B", "#F0908A", "#7E1F2E", "#8DB8A2"], "#FFFFFF"),
                  ("#0F2A22", ["#0F3B30", "#3F8A6E"], "#FFE3A0", ["#D3233B", "#F4E6CF", "#E8B04A", "#1A5A42", "#E8707A", "#7DB79A"], "#F6FAF7")],
    "winter": [("#14233F", ["#D5E8F4", "#F9E6EA"], "#FFD2A0", ["#3F6FA8", "#8FB8D8", "#5B4F8C", "#E39AA8", "#2F4A78", "#79AEB9"], "#FFFFFF"), ("#0B1530", ["#101D3C", "#5566A8"], "#F7F1DC", ["#4E7DBF", "#A9C6E8", "#7A66B0", "#E2A5B8", "#2E4A86", "#6FA9B8"], "#EAF2FB"),
               ("#2A2348", ["#F6D9DE", "#FDF1E0"], "#F28C6E", ["#6A7FB8", "#C9A2C8", "#3E5488", "#F0B5A0", "#8FC0CF", "#58457E"], "#FFFFFF")],
    "newyear": [("#0A0A18", ["#0E1030", "#4A2C7A"], "#FFE08A", ["#E8B04A", "#7A4CC8", "#2E6FD0", "#E0457A", "#F4E3B0", "#26306A"], "#1A1A40"), ("#08101C", ["#0B1A2E", "#1F5A78"], "#FFE6A8", ["#E9B949", "#2A8FA0", "#F3E6C4", "#1D3F66", "#D9634A", "#7FC4C0"], "#10243C")],
    "valentine": [("#4F1319", ["#FBE3DC", "#F6B8B4"], "#C4283E", ["#8E1F35", "#D9596E", "#F0A08E", "#E9A94B", "#B23A52", "#F4BCC4"], "#FFF3EE"), ("#2B0A1C", ["#4A1638", "#D0567A"], "#FFD27A", ["#8A1F4A", "#E0566A", "#F2A0AC", "#5C2A6A", "#F08A5C", "#B83058"], "#F7C3CE"),
                  ("#3A1420", ["#D6EAF2", "#FBE4DF"], "#E0405E", ["#C8263E", "#F0788C", "#7FB6C9", "#F2B45A", "#8A2A4A", "#F9B7BE"], "#FFF6F2")],
    "lunar": [("#2A0808", ["#8E1010", "#E0502E"], "#FFD35A", ["#C81E1E", "#F0A020", "#F7DFA0", "#7A1010", "#E8603A", "#1E6A5E"], "#5A0C0C"), ("#3A0E0A", ["#FFF0D4", "#FBC98F"], "#D7261E", ["#C81E1E", "#E8962A", "#8E1616", "#2A7A6A", "#F0B85A", "#E2583A"], "#F3D9A8")],
    "stpatrick": [("#0E2A1E", ["#D3EEDD", "#FFF6D8"], "#F5B82E", ["#1E7A48", "#4CAF6A", "#0F5A3A", "#F2C14A", "#A6D89A", "#F08A3C"], "#8CCB7E"), ("#06201A", ["#0C3A2E", "#2F8A5A"], "#FFE08A", ["#4CAF6A", "#F2C14A", "#A6D89A", "#1E6A44", "#F3F0D8", "#EE8E3E"], "#2F7A4A")],
    "easter": [("#4A3558", ["#C5E6F4", "#FFF2DC"], "#FFD65A", ["#F29BB4", "#8CCBB0", "#B79AD8", "#FFC077", "#7FBDE0", "#F0DC7A"], "#A9D69A"), ("#5A3A4E", ["#FDE3EA", "#FFF6E0"], "#FFB85A", ["#9ACBE8", "#F2A0B8", "#A8D5A2", "#F6D06A", "#C3A5E0", "#F08A7A"], "#B8DDA0")],
    "july4": [("#0B1536", ["#101C4A", "#4A62B0"], "#FFF3D0", ["#D0202E", "#F5EFE2", "#2A52A8", "#8FB4E0", "#A01826", "#E8B04A"], "#1A2A5E"), ("#101C44", ["#F7F1E3", "#CFE0F2"], "#D0202E", ["#C81E2C", "#24489A", "#7FA8DA", "#E8B04A", "#F0A09A", "#16306E"], "#9CC08A")],
    "halloween": [("#140A1E", ["#2A1250", "#EE6A2A"], "#FFC24A", ["#F07A1E", "#6A2E9A", "#4A2270", "#8CC63A", "#B84A1A", "#C89AE0"], "#2E1548"), ("#0C0A14", ["#14122A", "#4A3A7E"], "#FFE3A0", ["#F2811D", "#7A3FB0", "#2E8A6A", "#E8C04A", "#A8461E", "#5A4A8E"], "#221A3E")],
    "autumn": [("#3A1E14", ["#FBE6C4", "#F5B98A"], "#E8602A", ["#C8501E", "#E8A030", "#8E2E1E", "#6E7A3A", "#D97B4A", "#7A4E5E"], "#E3B45E"), ("#2E1A20", ["#F3D9C4", "#E59A7E"], "#F6C35A", ["#A83A22", "#E08A2E", "#5E6A34", "#D65A3A", "#F0BE6A", "#6E3A4A"], "#C98A48")],
}
NAMES = {"christmas": "Christmas", "winter": "Winter", "newyear": "New Year", "valentine": "Valentine's Day", "lunar": "Lunar New Year", "stpatrick": "St Patrick's Day", "easter": "Easter", "july4": "Fourth Of July", "halloween": "Halloween", "autumn": "Autumn"}
TAGS = {"christmas": ["christmas", "xmas", "holiday", "festive", "winter", "december", "snow"], "winter": ["winter", "snow", "snowy", "cold", "january", "seasonal", "cozy"], "newyear": ["new year", "new years eve", "fireworks", "celebration", "party", "midnight", "2027"],
        "valentine": ["valentine", "valentines day", "love", "romantic", "heart", "february"], "lunar": ["lunar new year", "chinese new year", "spring festival", "lantern", "red and gold", "asian holiday"], "stpatrick": ["st patricks day", "irish", "shamrock", "clover", "green", "march", "lucky"],
        "easter": ["easter", "easter egg", "spring", "bunny", "pastel", "april"], "july4": ["fourth of july", "independence day", "4th of july", "patriotic", "fireworks", "american", "red white and blue"], "halloween": ["halloween", "spooky", "pumpkin", "october", "bats", "trick or treat"],
        "autumn": ["autumn", "fall", "thanksgiving", "harvest", "leaves", "pumpkin", "november"]}
SNOWY = ("christmas", "winter")


class Theme:
    def __init__(self, key, rng):
        self.key, self.rng = key, rng
        from . import params
        import random
        cs = params.get().color_seed                                         # New colors: another of the occasion's schemes
        first = rng.choice(COLORS[key])
        self.ink, self.sky, self.sun, cols, self.ground = random.Random(cs).choice(COLORS[key]) if cs else first
        self.cols = cols[:]
        self.night = luminance(self.sky[0]) < 0.15
        self.snow = "#FFFFFF" if not self.night else "#F2F7FC"
        self.land = [(self.ink, self.sky, self.sun, self.cols)]
        self.water = key in ("newyear", "july4", "lunar", "valentine") and rng.random() < 0.6

    # ------------------------------------------------------------ small things; x, y is the foot, s the height unless said
    def fir(self, k, x, y, s, dressed=True):
        rng, g = self.rng, {"christmas": "#1E6B45", "winter": "#3F7F8C", "newyear": "#2A8FA0"}.get(self.key, "#2E7D5B")
        if self.key == "winter":
            g = rng.choice(self.cols[:3])
        if self.key == "christmas" and not self.night and rng.random() < 0.25:
            g = "#C8102E"
        dk = mix(g, self.ink, 0.35)
        k.put(k.poly(_rect(x - s * 0.035, y - s * 0.14, x + s * 0.035, y)), mix("#6A3B22", self.ink, 0.2))
        for q in range(3):
            w, y0, y1 = s * (0.3 - 0.065 * q), y - s * (0.1 + 0.24 * q), y - s * (0.48 + 0.23 * q)
            T = k.poly([(x - w, y0), (x + w, y0), (x, y1)])
            k.put(T, g)
            k.put(_clip(T, k.poly(_rect(x, y1, x + w, y0)), AND), dk, "lines" if q % 2 == 0 else None, s=s * 0.11)
            if self.key in SNOWY:                                            # snow on every tier
                n = 5
                low = [(x - w * 0.52 + w * 1.04 * i / 24, y1 + (y0 - y1) * (0.44 + 0.09 * math.sin(i / 24 * n * TAU))) for i in range(25)]
                k.put(_clip(T, k.poly([(x - w, y1 - s)] + [(x + w, y1 - s)] + [(x + w, low[-1][1])] + low[::-1] + [(x - w, low[0][1])]), AND), self.snow)
        if dressed and self.key in ("christmas", "newyear"):
            for q in range(3):
                w, yy = s * (0.22 - 0.05 * q), y - s * (0.14 + 0.24 * q)
                for i in range(4 - q):
                    k.put(k.ell(x - w + 2 * w * (i + 0.5) / (4 - q), yy + s * 0.012 * (i % 2), s * 0.026), [self.cols[0] if g != "#C8102E" else "#E8B04A", "#E8B04A", "#F4E6CF"][(i + q) % 3])
            self.star(k, x, y - s * 0.95, s * 0.085, "#FFD35A")

    def star(self, k, x, y, r, c, n=5):
        k.put(k.poly([(x + (r if q % 2 == 0 else r * 0.44) * math.sin(q * math.pi / n), y - (r if q % 2 == 0 else r * 0.44) * math.cos(q * math.pi / n)) for q in range(2 * n)]), c)

    def heart(self, k, x, y, s, c, pat=None):
        k.put(_heart_at(k, x, y, s), c, pat, s=s * 0.2)

    def flake(self, k, x, y, r, c):
        A = []
        for q in range(6):
            t = q * math.pi / 3
            for (u, v), (a, b) in (((0, 0), (0, 1)), ((0, 0.5), (0.26, 0.76)), ((0, 0.5), (-0.26, 0.76))):
                P = [(u, v), (a, b)]
                P = [(x + r * (p * math.cos(t) - w * math.sin(t)), y + r * (p * math.sin(t) + w * math.cos(t))) for p, w in P]
                dx, dy = P[1][0] - P[0][0], P[1][1] - P[0][1]
                L = math.hypot(dx, dy) or 1
                nx, ny = -dy / L * r * 0.055, dx / L * r * 0.055
                A += k.poly([(P[0][0] + nx, P[0][1] + ny), (P[1][0] + nx, P[1][1] + ny), (P[1][0] - nx, P[1][1] - ny), (P[0][0] - nx, P[0][1] - ny)])
        k.put(_join(A), c)

    def pumpkin(self, k, x, y, s, face=None):
        o = self.rng.choice(["#F07A1E", "#E8602A", "#F2943A"])
        face = self.key == "halloween" and self.rng.random() < 0.65 if face is None else face
        k.put(k.box(x - s * 0.05, y - s * 0.86, x + s * 0.06, y - s * 0.66, s * 0.02), "#5E6A34")
        for dx, w, c in ((-0.3, 0.24, mix(o, self.ink, 0.22)), (0.3, 0.24, mix(o, self.ink, 0.22)), (-0.16, 0.26, mix(o, self.ink, 0.1)), (0.16, 0.26, mix(o, self.ink, 0.1)), (0, 0.22, o)):
            k.put(k.ell(x + dx * s, y - s * 0.36, w * s, s * 0.36), c)
        if face:
            g = "#FFE27A"
            for q in (-1, 1):
                k.put(k.poly([(x + q * s * 0.1, y - s * 0.4), (x + q * s * 0.32, y - s * 0.4), (x + q * s * 0.2, y - s * 0.57)]), g)
            k.put(k.poly([(x - s * 0.3, y - s * 0.29), (x - s * 0.16, y - s * 0.24), (x - s * 0.1, y - s * 0.3), (x, y - s * 0.23), (x + s * 0.1, y - s * 0.3), (x + s * 0.16, y - s * 0.24), (x + s * 0.3, y - s * 0.29), (x + s * 0.16, y - s * 0.12), (x, y - s * 0.09), (x - s * 0.16, y - s * 0.12)]), g)

    def snowman(self, k, x, y, s):
        c = self.rng.choice([q for q in self.cols if luminance(q) < 0.5])
        for yy, r in ((0.24, 0.25), (0.56, 0.18), (0.82, 0.13)):
            k.put(k.ell(x, y - s * yy, s * r), mix(self.snow, "#8FB0D0", 0.16))
            k.put(_clip(k.ell(x, y - s * yy, s * r), k.ell(x - s * r * 0.22, y - s * yy - s * r * 0.12, s * r), AND), self.snow)
        k.put(k.box(x - s * 0.15, y - s * 0.735, x + s * 0.15, y - s * 0.67, s * 0.03), c, "bars", s=s * 0.07)
        k.put(k.box(x + s * 0.05, y - s * 0.7, x + s * 0.12, y - s * 0.44, s * 0.015), c, "bars", s=s * 0.07)
        k.put(k.poly(_rect(x - s * 0.17, y - s * 0.94, x + s * 0.17, y - s * 0.91)) + k.poly(_rect(x - s * 0.105, y - s * 1.12, x + s * 0.105, y - s * 0.92)), self.ink)
        k.put(k.poly(_rect(x - s * 0.105, y - s * 0.985, x + s * 0.105, y - s * 0.945)), c)
        for q in (-1, 1):
            k.put(k.ell(x + q * s * 0.045, y - s * 0.85, s * 0.016), self.ink)
        k.put(k.poly([(x, y - s * 0.82), (x, y - s * 0.785), (x + s * 0.13, y - s * 0.795)]), "#F0872E")
        for q in (0.6, 0.51, 0.3):
            k.put(k.ell(x - s * 0.01, y - s * q, s * 0.018), self.ink)

    def gift(self, k, x, y, s):
        a, b = self.rng.sample(self.cols, 2)
        w = s * self.rng.uniform(0.42, 0.6)
        k.put(k.poly(_rect(x - w, y - s * 0.78, x + w, y)), a, self.rng.choice([None, "dots", "zig", "bars"]), s=s * 0.24)
        k.put(k.poly(_rect(x - w * 1.08, y - s * 0.8, x + w * 1.08, y - s * 0.6)), mix(a, self.ink, 0.18))
        k.put(k.poly(_rect(x - s * 0.08, y - s * 0.8, x + s * 0.08, y)), b)
        for q in (-1, 1):
            k.put(k.ell(x + q * s * 0.15, y - s * 0.89, s * 0.15, s * 0.085, rot=q * -0.45), b)
        k.put(k.ell(x, y - s * 0.84, s * 0.06), mix(b, self.ink, 0.25))

    def egg(self, k, x, y, s, rot=0.0):
        c, d = self.rng.sample(self.cols, 2)
        E = k.poly([(x + (s * 0.36 * math.cos(t) * (1 - 0.16 * math.sin(-t))) * 1.0, y - s * 0.5 - s * 0.5 * math.sin(t)) for t in (TAU * i / 60 for i in range(60))])
        k.put(E, c)
        w = self.rng.choice(["zig", "dots", "scales"])
        k.put(_clip(E, k.poly(_rect(x - s, y - s * 0.66, x + s, y - s * 0.34)), AND), d, w, s=s * 0.17)
        for v in (0.72, 0.28):
            k.put(_clip(E, k.poly(_rect(x - s, y - s * (v + 0.028), x + s, y - s * (v - 0.028))), AND), WHITE)

    def bunny(self, k, x, y, s):
        c = self.rng.choice(["#FFFFFF", "#F6E6D8", "#D9B79A", "#C9C2CF"])
        p = "#F2A0B8"
        for q in (-1, 1):
            k.put(k.ell(x + q * s * 0.09, y - s * 0.82, s * 0.06, s * 0.2, rot=q * 0.14), c)
            k.put(k.ell(x + q * s * 0.09, y - s * 0.81, s * 0.028, s * 0.145, rot=q * 0.14), p)
        k.put(k.ell(x, y - s * 0.2, s * 0.21, s * 0.22), c)
        k.put(k.ell(x, y - s * 0.17, s * 0.12, s * 0.14), mix(c, p, 0.25))
        k.put(k.ell(x, y - s * 0.5, s * 0.18, s * 0.165), c)
        for q in (-1, 1):
            k.put(k.ell(x + q * s * 0.075, y - s * 0.52, s * 0.022), self.ink)
            k.put(k.ell(x + q * s * 0.11, y - s * 0.45, s * 0.03), mix(p, c, 0.25))
            k.put(k.ell(x + q * s * 0.1, y - s * 0.02, s * 0.08, s * 0.045), c)
        k.put(k.ell(x, y - s * 0.465, s * 0.022, s * 0.016), "#E0708E")

    def lantern(self, k, x, y, s, c=None, tail=True):
        """Hangs from x, y; s is its width."""
        c = c or self.rng.choice(["#D7261E", "#D7261E", "#F0A020"])
        g = "#FFD35A" if c != "#F0A020" else "#C81E1E"
        k.put(k.poly(_rect(x - s * 0.02, y, x + s * 0.02, y + s * 0.3)), self.ink)
        yy = y + s * 0.62
        k.put(k.ell(x, yy, s * 0.5, s * 0.4), c)
        for q in (0.34, 0.15):
            k.put(k.ell(x, yy, s * q, s * 0.4), mix(c, g, 0.22 if q > 0.2 else 0.5))
        for v in (-1, 1):
            k.put(k.poly(_rect(x - s * 0.2, yy + v * s * 0.37 - s * 0.05, x + s * 0.2, yy + v * s * 0.37 + s * 0.05)), g)
        if tail:
            for q in (-1, 0, 1):
                k.put(k.poly(_rect(x + q * s * 0.08 - s * 0.018, yy + s * 0.4, x + q * s * 0.08 + s * 0.018, yy + s * (0.78 if q == 0 else 0.7))), g)

    def clover(self, k, x, y, r, c, n=3):
        k.put(k.poly([(x - r * 0.06, y), (x + r * 0.06, y), (x + r * 0.3, y + r * 1.15), (x + r * 0.16, y + r * 1.18)]), mix(c, self.ink, 0.2))
        for q in range(n):
            t = -math.pi / 2 + (q - (n - 1) / 2) * TAU / (n if n == 4 else 3.4)
            H = _heart_at(k, 0, 0, r * 1.02)
            from .overprint import SC
            u, v = x + r * 0.56 * math.cos(t), y + r * 0.56 * math.sin(t)
            a = t - math.pi / 2 + math.pi
            H = [[(int(((k.cx + (u + ((px / SC - k.cx) / k.U) * math.cos(a) - ((py / SC - k.cy) / k.U) * math.sin(a)) * k.U)) * SC), int((k.cy + (v + ((px / SC - k.cx) / k.U) * math.sin(a) + ((py / SC - k.cy) / k.U) * math.cos(a)) * k.U) * SC)) for px, py in ring] for ring in H]
            k.put(H, c if q % 2 else mix(c, WHITE, 0.12))

    def bat(self, k, x, y, s, c):
        half = [(0, -0.1), (0.05, -0.17), (0.09, -0.08), (0.2, -0.13), (0.5, -0.12), (0.42, 0.0), (0.4, 0.09), (0.31, 0.03), (0.22, 0.11), (0.14, 0.05), (0.07, 0.16), (0, 0.18)]
        k.put(k.poly([(x + s * a, y + s * b) for a, b in half] + [(x - s * a, y + s * b) for a, b in half[::-1]]), c)

    def ghost(self, k, x, y, s):
        w = s * 0.32
        P = [(x - w, y)] + [(x - w, y - s * 0.6)] + _ell(x, y - s * 0.6, w, s * 0.36, math.pi, TAU, 30) + [(x + w, y)]
        P += [(x + w - 2 * w * i / 30, y - s * 0.055 + s * 0.055 * math.cos(i / 30 * 3 * TAU)) for i in range(1, 30)]
        k.put(k.poly(P), "#F6F0FA")
        for q in (-1, 1):
            k.put(k.ell(x + q * w * 0.36, y - s * 0.62, w * 0.14, w * 0.2), self.ink)
            k.put(k.ell(x + q * w * 0.66, y - s * 0.48, w * 0.13, w * 0.08), "#F0A0B8")
        k.put(k.ell(x, y - s * 0.46, w * 0.14, w * 0.17), self.ink)

    def leaf(self, k, x, y, r, c, rot):
        P = [(0, -1), (0.2, -0.52), (0.5, -0.66), (0.42, -0.26), (0.95, -0.2), (0.6, 0.12), (0.68, 0.42), (0.1, 0.36), (0.05, 0.9)]
        P = P + [(-a, b) for a, b in P[::-1]]
        k.put(k.poly([(x + r * (a * math.cos(rot) - b * math.sin(rot)), y + r * (a * math.sin(rot) + b * math.cos(rot))) for a, b in P]), c)

    def burst(self, k, x, y, r, c1, c2):
        n = self.rng.choice([14, 16, 18])
        for ring, c, a, b, w in ((0, c1, 0.3, 1.0, 0.026), (1, c2, 0.22, 0.68, 0.022)):
            P = []
            for q in range(n):
                t = TAU * (q + 0.5 * ring) / n
                P += k.poly([(x + r * (a * math.cos(t) + w * 0.3 * math.sin(t)), y + r * (a * math.sin(t) - w * 0.3 * math.cos(t))), (x + r * (b * math.cos(t) + w * math.sin(t)), y + r * (b * math.sin(t) - w * math.cos(t))),
                             (x + r * (b * math.cos(t) - w * math.sin(t)), y + r * (b * math.sin(t) + w * math.cos(t))), (x + r * (a * math.cos(t) - w * 0.3 * math.sin(t)), y + r * (a * math.sin(t) + w * 0.3 * math.cos(t)))])
                P += k.ell(x + r * (b + 0.07) * math.cos(t), y + r * (b + 0.07) * math.sin(t), r * 0.034)
            k.put(_join(P), c)
        k.put(k.ell(x, y, r * 0.07), c2)

    def candle(self, k, x, y, s):
        c = self.rng.choice(self.cols)
        k.put(k.box(x - s * 0.24, y - s * 0.08, x + s * 0.24, y, s * 0.03), self.cols[2])
        k.put(k.box(x - s * 0.1, y - s * 0.72, x + s * 0.1, y - s * 0.06, s * 0.02), c, "bars", s=s * 0.14)
        k.put(k.ell(x, y - s * 0.86, s * 0.085, s * 0.15), "#FFB52E")
        k.put(k.ell(x, y - s * 0.82, s * 0.045, s * 0.085), "#FFF0B0")

    def cane(self, k, x, y, s):
        c = "#C8102E"
        P = [(x + s * 0.12, y)] + [(x + s * 0.12, y - s * 0.72)] + [(x + s * 0.12 * math.cos(t), y - s * 0.72 - s * 0.17 * math.sin(t)) for t in (math.pi * i / 16 for i in range(17))] + [(x - s * 0.12, y - s * 0.6)]
        d = [0.0]
        for a, b in zip(P, P[1:]):
            d.append(d[-1] + math.dist(a, b))
        n, pts = 90, []
        j = 0
        for i in range(n + 1):
            g = d[-1] * i / n
            while j < len(P) - 2 and d[j + 1] < g:
                j += 1
            f = (g - d[j]) / max(1e-9, d[j + 1] - d[j])
            pts.append((P[j][0] + (P[j + 1][0] - P[j][0]) * f, P[j][1] + (P[j + 1][1] - P[j][1]) * f))
        k.put(_join([r for a in pts for r in k.ell(a[0], a[1], s * 0.05)]), WHITE)
        for q in range(0, n, 15):
            k.put(_join([r for a in pts[q:q + 7] for r in k.ell(a[0], a[1], s * 0.05)]), c)

    def pot(self, k, x, y, s):
        for q, (dx, dy) in enumerate(((-0.24, 0), (0, 0.03), (0.24, 0), (-0.12, 0.12), (0.13, 0.12), (0, 0.2))):
            k.put(k.ell(x + dx * s, y - s * (0.62 + dy), s * 0.12), mix("#F5B82E", self.ink, 0.12) if q % 2 else "#FFD35A")
        k.put(_clip(k.ell(x, y - s * 0.32, s * 0.44, s * 0.36), k.poly(_rect(x - s, y - s * 0.56, x + s, y)), AND), mix(self.ink, WHITE, 0.08))
        k.put(k.box(x - s * 0.46, y - s * 0.63, x + s * 0.46, y - s * 0.52, s * 0.05), self.ink)
        self.clover(k, x, y - s * 0.34, s * 0.13, "#4CAF6A")

    def tulip(self, k, x, y, s):
        c = self.rng.choice(self.cols)
        k.put(k.poly(_rect(x - s * 0.025, y - s * 0.7, x + s * 0.025, y)), "#5C9A5E")
        for q in (-1, 1):
            k.put(k.ell(x + q * s * 0.13, y - s * 0.24, s * 0.05, s * 0.24, rot=q * 0.45), "#6FAF6A")
        k.put(k.ell(x, y - s * 0.78, s * 0.17, s * 0.2, 0, math.pi) + k.poly([(x - s * 0.17, y - s * 0.78), (x - s * 0.15, y - s * 1.02), (x - s * 0.06, y - s * 0.88), (x, y - s * 1.05), (x + s * 0.06, y - s * 0.88), (x + s * 0.15, y - s * 1.02), (x + s * 0.17, y - s * 0.78)]), c)

    # ------------------------------------------------------------ what a scene asks for
    def tree(self, k, x, y, s, far=False):
        rng, key = self.rng, self.key
        if key in SNOWY and rng.random() < 0.85:
            return self.fir(k, x, y, s * 1.1, not far)
        c = rng.choice(self.cols)
        bark = mix(self.ink, "#6A3B22", 0.4)
        if key in ("halloween", "winter", "christmas"):                      # bare branches
            def limb(x0, y0, a, L, w, n):
                x1, y1 = x0 + math.cos(a) * L, y0 + math.sin(a) * L
                nx, ny = -math.sin(a) * w, math.cos(a) * w
                P.extend(k.poly([(x0 + nx, y0 + ny), (x1 + nx * 0.6, y1 + ny * 0.6), (x1 - nx * 0.6, y1 - ny * 0.6), (x0 - nx, y0 - ny)]))
                if n:
                    for d in (-1, 1):
                        limb(x1, y1, a + d * rng.uniform(0.35, 0.75), L * rng.uniform(0.6, 0.78), w * 0.62, n - 1)
            P = []
            limb(x, y, -math.pi / 2, s * 0.32, s * 0.03, 4)
            return k.put(_join(P), self.ink if key == "halloween" else bark)
        k.put(k.poly(_rect(x - s * 0.028, y - s * 0.5, x + s * 0.028, y)), bark)
        if key == "valentine":
            return k.put(_heart_at(k, x, y - s * 0.66, s * 0.62), c, rng.choice(["scales", "dots", "lines", None]), s=s * 0.13)
        r = s * 0.27
        if key == "easter":                                                  # a round blossom tree with eggs in it
            k.put(k.ell(x, y - s * 0.66, r * 1.05, r * 1.15), mix(c, WHITE, 0.25), "scales", s=s * 0.12)
            for a, b in ((-0.4, 0.2), (0.35, -0.1), (0.0, 0.6), (-0.1, -0.5)):
                self.egg(k, x + a * r, y - s * 0.72 + b * r, s * 0.12)
            return
        if key == "stpatrick":
            c = rng.choice(["#1E7A48", "#4CAF6A", "#0F5A3A"])
            return self.clover(k, x, y - s * 0.6, s * 0.3, c, rng.choice([3, 3, 4]))
        if key == "lunar":                                                   # plum blossom
            k.put(k.ell(x, y - s * 0.66, r * 1.1, r), mix(c, self.ink, 0.1), "lines", s=s * 0.1)
            for a in range(9):
                t, v = a * 2.4, 0.25 + 0.7 * (a / 9) ** 0.5
                u, w = x + r * v * math.cos(t), y - s * 0.66 + r * 0.9 * v * math.sin(t)
                k.put(_join([q for z in range(5) for q in k.ell(u + s * 0.022 * math.cos(z * TAU / 5), w + s * 0.022 * math.sin(z * TAU / 5), s * 0.018)]), "#FFE3DC")
                k.put(k.ell(u, w, s * 0.01), "#FFD35A")
            return
        k.put(k.ell(x, y - s * 0.66, r, r * rng.choice([1, 1.4])), c, rng.choice(["scales", "dots", "lines"]), s=s * 0.13)

    def thing(self, k, x, y, s):
        """Something that stands on the ground in front."""
        rng = self.rng
        f = {"christmas": [self.snowman, self.gift, self.gift, self.cane, lambda k, x, y, s: self.fir(k, x, y, s * 1.5)], "winter": [self.snowman, lambda k, x, y, s: self.fir(k, x, y, s * 1.45, False), lambda k, x, y, s: self.fir(k, x, y, s * 1.1, False)],
             "newyear": [self.gift, lambda k, x, y, s: self.star(k, x, y - s * 0.45, s * 0.42, "#FFD35A")], "valentine": [lambda k, x, y, s: self.heart(k, x, y - s * 0.44, s * 0.95, rng.choice(self.cols), rng.choice(PATS)), self.gift],
             "lunar": [self.candle, self.gift], "stpatrick": [self.pot, lambda k, x, y, s: self.clover(k, x, y - s * 0.66, s * 0.36, rng.choice(["#1E7A48", "#4CAF6A"]), 4)], "easter": [self.egg, self.egg, self.bunny, self.tulip],
             "july4": [lambda k, x, y, s: self.star(k, x, y - s * 0.42, s * 0.45, rng.choice(["#D0202E", "#F5EFE2", "#2A52A8"])), self.gift], "halloween": [self.pumpkin, self.pumpkin, self.ghost], "autumn": [self.pumpkin, self.pumpkin, lambda k, x, y, s: self.leaf(k, x, y - s * 0.4, s * 0.45, rng.choice(self.cols), rng.uniform(-0.5, 0.5))]}[self.key]
        rng.choice(f)(k, x, y, s)

    def roof(self, k, pts, far=False, thick=0.026):
        """Snow, lights or bunting along a roof line (points from left to right)."""
        rng, key = self.rng, self.key
        d = [0.0]
        for a, b in zip(pts, pts[1:]):
            d.append(d[-1] + math.dist(a, b))

        def at(v):
            j = 0
            while j < len(pts) - 2 and d[j + 1] < v:
                j += 1
            f = (v - d[j]) / max(1e-9, d[j + 1] - d[j])
            return pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
        L = d[-1]
        if key in SNOWY:
            n = 48
            up = [at(L * i / n) for i in range(n + 1)]
            wob, waves = rng.uniform(0, 6), max(2, round(L / 0.035))
            lo = [(x, y + thick * (0.62 + 0.38 * math.sin(wob + i / n * waves * TAU)) * min(1, 6 * i / n + 0.25, 6 * (n - i) / n + 0.25)) for i, (x, y) in enumerate(up)]
            k.put(k.poly([(x, y - thick * 0.32) for x, y in up] + lo[::-1]), mix(self.snow, self.sky[1], 0.4) if far else self.snow)
        if far or key == "winter":
            return
        n = max(3, round(L / 0.026))
        for i in range(n):
            x, y = at(L * (i + 0.5) / n)
            y += thick * 1.05 if key in SNOWY else 0.012
            if key in ("christmas", "newyear"):
                k.put(k.ell(x, y, 0.0062), ["#FFD35A", "#E0405E", "#6FD0A0", "#FFF3D0"][i % 4])
            elif key == "valentine" and i % 2 == 0:
                self.heart(k, x, y, 0.024, [self.cols[0], WHITE][i // 2 % 2])
            elif key in ("easter", "july4", "stpatrick", "lunar") and i % 2 == 0:
                c = {"easter": self.cols, "july4": ["#D0202E", "#F5EFE2", "#2A52A8"], "stpatrick": ["#1E7A48", "#F5EFD8", "#F08A3C"], "lunar": ["#FFD35A", "#D7261E"]}[key]
                k.put(k.poly([(x - 0.011, y - 0.008), (x + 0.011, y - 0.008), (x, y + 0.017)]), c[i // 2 % len(c)])

    def swag(self, k, x0, y0, x1, y1, dip, big=1.0):
        """A line that sags between two points, with the occasion's lights or flags on it."""
        key, rng = self.key, self.rng
        n = 60
        P = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + dip * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        col = self.ink if not self.night else mix(self.ink, WHITE, 0.45)
        w = 0.0018 * big
        k.put(k.poly([(x, y - w) for x, y in P] + [(x, y + w) for x, y in P[::-1]]), col)
        step = {"lunar": 0.1, "valentine": 0.055, "halloween": 0.075, "autumn": 0.05, "easter": 0.06, "stpatrick": 0.06, "july4": 0.05}.get(key, 0.042) * big
        m = max(3, int(math.dist((x0, y0), (x1, y1)) / step))
        for i in range(m):
            t = (i + 0.5) / m
            x, y = P[int(t * n)]
            if key == "lunar":
                self.lantern(k, x, y, 0.062 * big, ["#D7261E", "#F0A020"][i % 2])
            elif key == "valentine":
                self.heart(k, x, y + 0.018 * big, 0.04 * big, self.cols[i % len(self.cols)])
            elif key == "halloween":
                (lambda: self.pumpkin(k, x, y + 0.042 * big, 0.044 * big, True))() if i % 2 == 0 else self.bat(k, x, y + 0.02 * big, 0.075 * big, self.cols[1] if self.night else self.ink)
            elif key == "autumn":
                self.leaf(k, x, y + 0.018 * big, 0.026 * big, self.cols[i % len(self.cols)], rng.uniform(2.6, 3.7))
            elif key in ("easter", "july4", "stpatrick"):
                c = {"easter": self.cols, "july4": ["#D0202E", "#F5EFE2", "#2A52A8"], "stpatrick": ["#1E7A48", "#FFF6E0", "#F08A3C"]}[key]
                k.put(k.poly([(x - 0.019 * big, y), (x + 0.019 * big, y), (x, y + 0.042 * big)]), c[i % len(c)], "dots" if key == "easter" and i % 2 else None, s=0.022 * big)
            else:
                k.put(k.poly(_rect(x - 0.003 * big, y, x + 0.003 * big, y + 0.008 * big)), self.ink)
                k.put(k.ell(x, y + 0.018 * big, 0.008 * big, 0.011 * big), ["#FFD35A", "#E0405E", "#6FD0A0", "#7FB8F0"][i % 4] if key != "winter" else "#FFE9A8")

    def air(self, k, X, y1, sun=(9, 9, 0), front=False):
        """What is in the sky, or, in front, what falls over the whole scene."""
        rng, key = self.rng, self.key
        clear = lambda x, y, r: math.hypot(x - sun[0], y - sun[1]) > sun[2] + r
        if key in SNOWY:
            n = int((60 if front else 45) * X * y1)
            for _ in range(n):
                x, y = rng.uniform(0, X), rng.uniform(0, y1)
                k.put(k.ell(x, y, rng.choice([0.003, 0.0045, 0.0065] if front else [0.0025, 0.004])), self.snow if self.night or front else WHITE)
            if not front:
                for _ in range(int(6 * X)):
                    x, y = rng.uniform(0.03, X - 0.03), rng.uniform(0.03, y1 * 0.55)
                    if clear(x, y, 0.06):
                        self.flake(k, x, y, rng.uniform(0.016, 0.032), WHITE if self.night else mix(self.cols[0], WHITE, 0.25))
            return
        if front:
            if key in ("autumn",):
                for _ in range(int(13 * X)):
                    self.leaf(k, rng.uniform(0, X), rng.uniform(0, y1), rng.uniform(0.012, 0.024), rng.choice(self.cols), rng.uniform(0, 6))
            return
        got = []

        def spots(n, r, lo=0.05):
            for _ in range(n * 12):
                x, y = rng.uniform(r * 0.6, X - r * 0.6), rng.uniform(lo, max(lo + 0.02, y1 * 0.72))
                if clear(x, y, r * 0.7) and all(math.hypot(x - a, y - b) > (r + c) * 0.95 for a, b, c in got):
                    got.append((x, y, r))
                    yield x, y
                    if len(got) >= n:
                        return
        if key in ("newyear", "july4") and (self.night or key == "newyear"):
            pal = ["#FFD35A", "#FF6F91", "#7FD0F0", "#FFFFFF", "#B79AF0"] if key == "newyear" else ["#FF5A5A", "#FFFFFF", "#8FC0FF"]
            for x, y in spots(max(4, round(4.5 * X)), 0.15, 0.1):
                a, b = rng.sample(pal, 2)
                self.burst(k, x, y, rng.uniform(0.085, 0.16), a, b)
            for _ in range(int(40 * X)):
                k.put(k.ell(rng.uniform(0, X), rng.uniform(0, y1 * 0.8), rng.choice([0.0025, 0.004])), WHITE)
        elif key == "lunar":
            for x, y in spots(round(4 * X), 0.1, 0.03):
                self.lantern(k, x, y, rng.uniform(0.05, 0.085))
        elif key == "halloween":
            for x, y in spots(round(6 * X), 0.09):
                self.bat(k, x, y, rng.uniform(0.07, 0.15), self.ink if not self.night or y > y1 * 0.3 else mix(self.ink, self.cols[1], 0.5))
        elif key == "valentine":
            for x, y in spots(round(7 * X), 0.08):
                self.heart(k, x, y, rng.uniform(0.035, 0.085), rng.choice(self.cols))
        elif key == "stpatrick":                                             # a rainbow
            cx, r = X * rng.uniform(0.3, 0.7), min(0.75, X * 0.5)
            for q, c in enumerate(["#E8534A", "#F2944A", "#F7CF56", "#5DB56A", "#4C9AD0", "#8A6CC0", None]):
                k.put(k.ell(cx, y1 * 1.02, r - q * 0.026, (r - q * 0.026) * 0.98, math.pi, TAU), c or [mix(self.sky[0], self.sky[1], 0.5), self.sky[1]])
        else:
            c = mix(self.sky[1], WHITE, 0.7)
            for x, y in spots(round(3 * X), 0.17):
                s = rng.uniform(0.7, 1.1)
                k.put(_join(k.box(x - 0.13 * s, y, x + 0.13 * s, y + 0.045 * s) + k.box(x - 0.06 * s, y - 0.032 * s, x + 0.17 * s, y + 0.013 * s) + k.box(x - 0.17 * s, y + 0.032 * s, x + 0.05 * s, y + 0.075 * s)), c)

    def disc(self, k, x, y, r):
        """The sun or moon of the occasion."""
        c = [mix(self.sun, WHITE, 0.3), self.sun]
        if self.key == "valentine":
            return k.put(_heart_at(k, x, y, r * 2.3), c)
        k.put(k.ell(x, y, r), c)

    def hat(self, k, kind):
        """Something on an animal's head; the frame is that of the animal."""
        y = {"owl": -0.32, "lion": -0.215, "rabbit": -0.17, "bear": -0.25, "cat": -0.225, "tiger": -0.225, "fox": -0.235}.get(kind, -0.23)
        key, rng = self.key, self.rng
        if key in SNOWY:
            c = "#C8102E" if key == "christmas" else rng.choice(self.cols[:5])
            bez = lambda p, q, r: [tuple((1 - t) ** 2 * p[z] + 2 * t * (1 - t) * q[z] + t * t * r[z] for z in (0, 1)) for t in (i / 16 for i in range(17))]
            if key == "christmas":                                           # a pointed cap that flops to one side
                C = k.poly(bez((-0.165, y), (-0.13, y - 0.26), (0.05, y - 0.255)) + bez((0.05, y - 0.255), (0.24, y - 0.24), (0.275, y - 0.02)) + bez((0.275, y - 0.02), (0.21, y - 0.13), (0.16, y - 0.09)) + [(0.165, y)])
                k.put(C, c)
                k.put(_clip(C, k.poly(bez((0.05, y - 0.255), (0.02, y - 0.13), (0.1, y)) + [(0.4, y), (0.4, y - 0.4)]), AND), mix(c, self.ink, 0.18))
                k.put(k.ell(0.272, y - 0.005, 0.04), WHITE)
            else:                                                            # a knitted bobble hat
                C = k.poly(_ell(0, y, 0.165, 0.2, math.pi, TAU, 40))
                k.put(C, c, "zig", s=0.07)
                k.put(k.ell(0, y - 0.205, 0.048), WHITE)
            k.put(k.box(-0.185, y - 0.045, 0.185, y + 0.03, 0.037), WHITE)
        elif key == "halloween":
            k.put(k.ell(0, y - 0.005, 0.27, 0.05), self.ink)
            k.put(k.poly([(-0.145, y - 0.01), (-0.03, y - 0.27), (0.06, y - 0.36), (0.045, y - 0.25), (0.145, y - 0.01)]), self.ink)
            k.put(k.poly([(-0.138, y - 0.025), (-0.115, y - 0.075), (0.117, y - 0.075), (0.138, y - 0.025)]), self.cols[0])
            k.put(k.box(-0.028, y - 0.082, 0.028, y - 0.02, 0.006), "#FFD35A")
        elif key == "stpatrick":
            g = "#1E7A48"
            k.put(k.box(-0.25, y - 0.03, 0.25, y + 0.015, 0.02), g)
            k.put(k.poly([(-0.145, y - 0.02), (-0.165, y - 0.23), (0.165, y - 0.23), (0.145, y - 0.02)]), g)
            k.put(k.poly([(-0.147, y - 0.03), (-0.153, y - 0.09), (0.153, y - 0.09), (0.147, y - 0.03)]), self.ink)
            k.put(k.box(-0.04, y - 0.105, 0.04, y - 0.018, 0.008), "#FFD35A")
            k.put(k.box(-0.02, y - 0.083, 0.02, y - 0.04, 0.004), self.ink)
        elif key in ("newyear", "july4"):
            a, b = (("#E8B04A", "#7A4CC8") if key == "newyear" else ("#D0202E", "#F5EFE2"))
            T = k.poly([(-0.125, y + 0.01), (0, y - 0.29), (0.125, y + 0.01)])
            k.put(T, a)
            for q in range(3):
                k.put(_clip(T, k.poly([(-0.2, y - 0.02 - q * 0.09), (0.2, y - 0.075 - q * 0.09), (0.2, y - 0.115 - q * 0.09), (-0.2, y - 0.06 - q * 0.09)]), AND), b)
            self.star(k, 0, y - 0.3, 0.05, "#FFD35A" if key == "newyear" else "#2A52A8")
        elif key == "easter":
            for q in range(7):                                               # a crown of flowers
                t = (q - 3) / 3
                u, v = 0.21 * t, y - 0.03 + 0.05 * t * t
                c = self.cols[q % 6]
                k.put(_join([r for z in range(5) for r in k.ell(u + 0.024 * math.cos(z * TAU / 5), v + 0.024 * math.sin(z * TAU / 5), 0.02)]), c)
                k.put(k.ell(u, v, 0.013), "#FFD65A" if c != "#FFD65A" else WHITE)
        elif key == "autumn":
            for q in range(7):
                t = (q - 3) / 3
                self.leaf(k, 0.21 * t, y - 0.03 + 0.05 * t * t, 0.05, self.cols[q % 6], t * 0.9)
        elif key == "lunar":
            k.put(k.ell(0, y, 0.17, 0.13, math.pi, TAU), "#C81E1E", "scales", s=0.05)
            k.put(k.box(-0.18, y - 0.02, 0.18, y + 0.02, 0.018), "#FFD35A")
            k.put(k.ell(0, y - 0.135, 0.026), "#FFD35A")
        elif key == "valentine":
            for q in (-1, 1):
                k.put(k.poly([(q * 0.07 - 0.004, y + 0.01), (q * 0.13 - 0.004, y - 0.13), (q * 0.13 + 0.004, y - 0.13), (q * 0.07 + 0.004, y + 0.01)]), self.ink)
                self.heart(k, q * 0.13, y - 0.15, 0.085, "#D7263D")


# ---------------------------------------------------------------- the scenes
def _finish(info, style, key, name, title, shorts, desc, extra):
    info = dict(info)
    info.update(style=style, subject=f"{NAMES[key]} {name}", title_parts=(title, shorts, desc), must=[TAGS[key][0]], motifs=[name.lower()] + TAGS[key][:3])
    drop = () if "Fireworks" in title or key not in ("july4", "newyear") else ("fireworks",)
    info["tags"] = [t for t in TAGS[key] if t not in drop] + extra + [t for t in info.get("tags", []) if t not in TAGS[key] + extra][:14]
    return info


WHAT = {"christmas": "Snowy Roofs, String Lights And Decorated Trees", "winter": "Snow Covered Roofs, Fir Trees And Falling Snow", "newyear": "Fireworks And String Lights", "valentine": "Heart Trees And Heart Garlands", "lunar": "Red Lanterns And Plum Blossom", "stpatrick": "Shamrocks And A Rainbow",
        "easter": "Painted Eggs, Bunnies And Bunting", "july4": "Fireworks And Red White And Blue Bunting", "halloween": "Pumpkins, Bats And Bare Trees", "autumn": "Pumpkins And Falling Leaves"}


def _what(th):
    return "Stars And Red White And Blue Bunting" if th.key == "july4" and not th.night else WHAT[th.key]


def _city(key):
    def gen(rng, W, H, pal=None):
        from .geoart13 import pattern_city
        th = Theme(key, rng)
        doc, info = pattern_city(rng, W, H, hol=th)
        title = f"{NAMES[key]} City Skyline With {_what(th)}, Patterned Folk Art Houses And Towers, Festive Flat Illustration"
        return doc, _finish(info, "city_" + key, key, "City", title, [f"{NAMES[key]} City", f"{NAMES[key]} Town Skyline", f"Festive {NAMES[key]} Cityscape"], f"A crowded patterned skyline dressed for {NAMES[key]}: {_what(th).lower()}.", ["city", "town", "skyline", "houses", "cityscape", "folk art"])
    return gen


def _hills(key):
    def gen(rng, W, H, pal=None):
        from .geoart12 import pattern_hills
        th = Theme(key, rng)
        doc, info = pattern_hills(rng, W, H, hol=th)
        w = {"christmas": "Snowy Cottages, Fir Trees And Snowmen", "winter": "Snowy Cottages And Fir Trees", "newyear": "Fireworks Over The Hills"}.get(key, _what(th))
        title = f"{NAMES[key]} Countryside With {w}, Rolling Patterned Hills, Festive Folk Art Landscape Illustration"
        return doc, _finish(info, "hills_" + key, key, "Countryside", title, [f"{NAMES[key]} Countryside", f"{NAMES[key]} Village Hills", f"Folk Art {NAMES[key]} Landscape"], f"Round patterned hills with little houses, dressed for {NAMES[key]}.", ["landscape", "hills", "village", "countryside", "folk art"])
    return gen


def _still(key):
    def gen(rng, W, H, pal=None):
        from .geoart13 import pattern_still
        th = Theme(key, rng)
        doc, info = pattern_still(rng, W, H, hol=th)
        title = f"{NAMES[key]} Table With Vases, A Cat And {dict(christmas='Gifts Under Snowy Window', halloween='Pumpkins', autumn='Pumpkins And Autumn Leaves', easter='Painted Eggs', valentine='Hearts', lunar='Red Lanterns', stpatrick='Shamrocks', winter='A Snowy Window', newyear='Party Lights', july4='Bunting')[key]}, Patterned Folk Art Interior, Cozy Holiday Still Life"
        return doc, _finish(info, "still_" + key, key, "Still Life", title, [f"{NAMES[key]} Table", f"{NAMES[key]} Still Life", f"Cozy {NAMES[key]} Interior"], f"A patterned table scene dressed for {NAMES[key]}.", ["still life", "table", "interior", "cat", "home", "folk art"])
    return gen


FUR = [["#E8743C", "#F2B04A"], ["#8A5A44", "#C98A5E"], ["#6B7FA3", "#A9BBD6"], ["#D9A066", "#F0CDA0"], ["#7A7F8C", "#B9BEC9"], ["#C98F5A", "#8A5A3A"], ["#A9826A", "#E0C2A4"]]


def _beasts(key):
    def gen(rng, W, H, pal=None):
        from .geoart12 import _beast, _cells
        from .retro3d import seal
        from .valentines import _Fixed
        th = Theme(key, rng)
        doc = Doc(W, H, th.sky[1])
        doc.layer("Animals")
        k = Kit(doc, "Animals", th.ink)
        cells = _cells(rng, W, H, [1, 2, 2, 2])
        kinds = ["cat", "fox", "rabbit", "bear", "owl", "tiger", "lion"]
        rng.shuffle(kinds)
        gr = [c for c in dict.fromkeys(th.cols + [th.sky[0], th.sky[1]])]
        rng.shuffle(gr)
        used = []
        nx = len({c[0] for c in cells})
        for i, (x, y, w, h) in enumerate(cells):
            kind = kinds[i % 7]
            used.append(kind)
            U = min(w * 0.98, h * 0.84)
            mid = max(h * 0.58, h - U * 0.52) if h > w * 1.08 else h - U * 0.47
            cell = _polys([_rect(x, y, x + w, y + h)])
            g = gr[(i % nx + (i // nx) * 3) % len(gr)]
            k.frame(x, y, min(w, h), cell)
            m = min(w, h)
            a, b = w / m, h / m
            k.put(cell, g)
            c = mix(g, WHITE if luminance(g) < 0.5 else th.ink, 0.16)
            cy = mid / m
            style = rng.choice(["disc", "rays", "rings"])
            if style == "rays":
                n = 16
                k.put(k.poly(*[[(a / 2, cy), (a / 2 + 2 * math.cos((q - 0.25) / n * TAU), cy + 2 * math.sin((q - 0.25) / n * TAU)), (a / 2 + 2 * math.cos((q + 0.25) / n * TAU), cy + 2 * math.sin((q + 0.25) / n * TAU))] for q in range(n)]), c)
            elif style == "rings":
                for q, r in enumerate((0.6, 0.5, 0.4)):
                    k.put(k.ell(a / 2, cy, r), (c, g)[q % 2])
            else:
                k.put(k.ell(a / 2, cy, 0.44), c)
            near = []
            for _ in range(60):                                              # the occasion's small things round the head
                u, v = rng.uniform(0.05, a - 0.05), rng.uniform(0.04, b * 0.62)
                if (abs(u - a / 2) < 0.4 and v > cy - 0.62 * U / m) or any(math.hypot(u - p, v - q) < 0.1 for p, q in near):
                    continue
                near.append((u, v))
                s = rng.uniform(0.022, 0.038)
                pale = WHITE if luminance(g) < 0.72 else mix(th.cols[0], WHITE, 0.2)
                {"christmas": lambda: th.flake(k, u, v, s, pale), "winter": lambda: th.flake(k, u, v, s, pale), "newyear": lambda: th.star(k, u, v, s * 0.8, "#FFD35A"), "july4": lambda: th.star(k, u, v, s * 0.8, pale), "valentine": lambda: th.heart(k, u, v, s * 2, pale),
                 "lunar": lambda: th.star(k, u, v, s * 0.8, "#FFD35A" if g != "#FFD35A" else "#C81E1E", 4), "stpatrick": lambda: th.clover(k, u, v, s * 1.0, pale), "easter": lambda: th.egg(k, u, v + s, s * 2.2), "halloween": lambda: th.bat(k, u, v, s * 2.8, th.ink if luminance(g) > 0.05 else "#C89AE0"),
                 "autumn": lambda: th.leaf(k, u, v, s * 1.1, rng.choice([q for q in th.cols if q != g]), rng.uniform(0, 6))}[key]()
            k.frame(x + w / 2, y + mid, U, cell)
            f1, f2 = FUR[(i * 3 + i // 3) % len(FUR)]
            cols = [f1, f2, th.cols[0] if kind in ("lion",) else "#E8B04A" if kind not in ("bear", "rabbit") else th.cols[1], "#D7485C" if kind != "lion" else "#5E6B3C"]
            _beast(k, _Fixed(rng, cols, f1), cols + [th.cols[2], th.cols[1]], kind)
            th.hat(k, kind)
        seal(doc, W, H)
        N = {"cat": "Cat", "fox": "Fox", "rabbit": "Bunny", "bear": "Bear", "owl": "Owl", "tiger": "Tiger", "lion": "Lion"}
        who = [N[q] for q in dict.fromkeys(used)]
        hats = {"christmas": "Santa Hats", "winter": "Knitted Hats", "newyear": "Party Hats", "valentine": "Heart Headbands", "lunar": "Red Silk Caps", "stpatrick": "Green Top Hats", "easter": "Flower Crowns", "july4": "Party Hats", "halloween": "Witch Hats", "autumn": "Leaf Crowns"}[key]
        title = f"{NAMES[key]} Animals In {hats}, {', '.join(who[:3])}, Cute Patterned Folk Art Portraits, Festive Illustration For Cards And Kids"
        info = {"kind": "background", "size_class": "scene", "colors": th.cols, "bg": th.sky[1], "themed": True, "tags": []}
        return doc, _finish(info, "beasts_" + key, key, "Animals", title, [f"{NAMES[key]} Animals", f"Animals In {hats}", f"Cute {NAMES[key]} Portraits"], f"Patterned animals wearing {hats.lower()}.", ["animals", "cute", "portrait", "hat", "kids", "greeting card", "folk art"] + [w.lower() for w in who[:5]])
    return gen


STYLES, GENERATORS = {}, {}
for _n, _label, _f in (("city", "city", _city), ("hills", "village and hills", _hills), ("still", "table scene", _still), ("beasts", "animals in hats", _beasts)):
    for _k in COLORS:
        STYLES[f"{_n}_{_k}"], GENERATORS[f"{_n}_{_k}"] = f"{NAMES[_k]} {_label}", _f(_k)
for _k in ("brutal_luck", "echo_luck", "luck_panels", "luck_crowd"):               # these are listed here too
    STYLES[_k], GENERATORS[_k] = _r3.STYLES[_k], _r3.GENERATORS[_k]
from . import pixdays as _pd, pixplaces as _pp  # noqa: E402
STYLES["pixel_luck"], GENERATORS["pixel_luck"] = _pd.STYLES["pixel_luck"], _pd.GENERATORS["pixel_luck"]
STYLES["pixel_xmas"], GENERATORS["pixel_xmas"] = _pp.STYLES["pixel_xmas"], _pp.GENERATORS["pixel_xmas"]
from . import retro_os6 as _ros6  # noqa: E402
from . import geoart70 as _g70, geoart71 as _g71  # noqa: E402
STYLES["luck_liquid"], GENERATORS["luck_liquid"] = _g70.DAY["luck_liquid"], _g70.DAY_GEN["luck_liquid"]
STYLES.update(_g71.LUCK_S)
GENERATORS.update(_g71.LUCK_G)
STYLES["os_luck"], GENERATORS["os_luck"] = _ros6.DAY["os_luck"], _ros6.DAY_GEN["os_luck"]
from . import moods as _md  # noqa: E402
STYLES["mood_spooky"], GENERATORS["mood_spooky"] = _md.STYLES["mood_spooky"], _md.GENERATORS["mood_spooky"]
from . import geoart79 as _g79  # noqa: E402
STYLES.update(_g79.LUCK_S)
GENERATORS.update(_g79.LUCK_G)
from . import geoart95 as _g95  # noqa: E402  pots of gold, pumpkins, fireworks that seem to move
for _k in ("luck_trance", "spook_trance", "july_trance"):
    STYLES[_k], GENERATORS[_k] = _g95.STYLES[_k], _g95.GENERATORS[_k]
from . import geoart103 as _g103  # noqa: E402  fractal tunnels
_s, _g = _g103.feast("spook", "frost", "luck", "july")
STYLES.update(_s)
GENERATORS.update(_g)
