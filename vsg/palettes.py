"""Curated color palettes plus generated harmonies, and color naming for metadata."""
import colorsys

from .core import hex_to_rgb, rgb_to_hex, luminance

# Each palette: light background first, then accents (dark accent last when present).
CURATED = [
    ("pastel", "soft pastel", ["#FFF7EE", "#F7C5CC", "#B8E0D2", "#FBE3A0", "#C9B6E4", "#95B8D1"]),
    ("pastel", "cotton candy", ["#FFF5FA", "#FFC6D9", "#BDE0FE", "#CDB4DB", "#FFAFCC", "#A2D2FF"]),
    ("pastel", "mint sorbet", ["#F6FFF8", "#A8E6CF", "#DCEDC1", "#FFD3B6", "#FFAAA5", "#7FB7A4"]),
    ("vintage", "retro sunset", ["#F4EBD9", "#D96C4F", "#E3A857", "#5B8C85", "#2E4A62", "#A44A3F"]),
    ("vintage", "mid century", ["#F2E8CF", "#E07A5F", "#3D405B", "#81B29A", "#F2CC8F", "#BC6C25"]),
    ("vintage", "seventies", ["#FAF0DC", "#E76F51", "#F4A261", "#E9C46A", "#2A9D8F", "#7A4419"]),
    ("earthy", "terracotta", ["#F5EFE6", "#C8553D", "#E8B27C", "#8E9B6E", "#5E4B3C", "#D9A384"]),
    ("earthy", "sage and clay", ["#F3F1EA", "#A3B18A", "#588157", "#DDA15E", "#BC6C25", "#3A5A40"]),
    ("earthy", "desert", ["#FBF3E4", "#DDA15E", "#BC6C25", "#606C38", "#283618", "#E9C891"]),
    ("bold", "primary pop", ["#FFFDF5", "#E63946", "#FFB703", "#219EBC", "#023047", "#FB8500"]),
    ("bold", "electric", ["#F8F7FF", "#7209B7", "#F72585", "#4CC9F0", "#3A0CA3", "#4361EE"]),
    ("bold", "citrus", ["#FFFBEA", "#FF7B00", "#FFB700", "#8AC926", "#1982C4", "#FF595E"]),
    ("ocean", "deep sea", ["#EEF6F7", "#0B3954", "#087E8B", "#BFD7EA", "#FF5A5F", "#4BA3C3"]),
    ("ocean", "coastal", ["#F4FAFB", "#2EC4B6", "#CBF3F0", "#FFBF69", "#FF9F1C", "#1D4E89"]),
    ("ocean", "nautical", ["#F7F9FB", "#1D3557", "#457B9D", "#A8DADC", "#E63946", "#F1FAEE"]),
    ("warm", "autumn", ["#FFF8F0", "#9C2C2C", "#D1603D", "#E9A03B", "#6B4226", "#C9A66B"]),
    ("warm", "peach", ["#FFF4EC", "#FFB4A2", "#E5989B", "#B5838D", "#6D6875", "#FFCDB2"]),
    ("cool", "nordic", ["#F4F6F8", "#2E3440", "#5E81AC", "#88C0D0", "#A3BE8C", "#BF616A"]),
    ("cool", "lavender fields", ["#F7F5FF", "#6A4C93", "#9D8DF1", "#B8CDF8", "#95F2D9", "#3E2F5B"]),
    ("monochrome", "graphite", ["#F5F5F5", "#222222", "#555555", "#888888", "#BBBBBB", "#3A3A3A"]),
    ("monochrome", "navy tones", ["#F3F6FA", "#14213D", "#2B4C7E", "#567EBB", "#A3BCE0", "#0B1426"]),
    ("dark", "midnight", ["#141B2D", "#F4D35E", "#EE964B", "#F95738", "#0D3B66", "#FAF0CA"]),
    ("dark", "night garden", ["#13201C", "#E9C46A", "#2A9D8F", "#F4A261", "#E76F51", "#8AB17D"]),
    ("dark", "neon night", ["#10002B", "#FF006E", "#FB5607", "#FFBE0B", "#3A86FF", "#8338EC"]),
    ("luxury", "gold and black", ["#111111", "#C9A227", "#E6C766", "#8C6B1F", "#F3E5AB", "#5A4612"]),
    ("luxury", "emerald gold", ["#0F3D2E", "#D4AF37", "#F1D98A", "#1F6E54", "#FAF3E0", "#9C7A1E"]),
    ("luxury", "ivory gold", ["#FBF7EE", "#B8902C", "#7A5C12", "#D9B95B", "#3B2F18", "#E8D7A6"]),
]

MOODS = sorted({m for m, _, _ in CURATED} | {"random"})

COLOR_NAMES = [
    ("white", "#FFFFFF"), ("cream", "#F8F1E0"), ("beige", "#E3D3B5"), ("ivory", "#FBF7EE"),
    ("light gray", "#D0D0D0"), ("gray", "#8C8C8C"), ("charcoal", "#3A3A3A"), ("black", "#111111"),
    ("red", "#D62828"), ("coral", "#F26B5B"), ("salmon", "#F4A095"), ("burgundy", "#7B1E2B"),
    ("orange", "#F28C28"), ("peach", "#FFC8A8"), ("terracotta", "#C8553D"), ("brown", "#6B4226"),
    ("mustard", "#D9A21B"), ("yellow", "#F7D73B"), ("gold", "#C9A227"), ("olive", "#7A7F3A"),
    ("green", "#3A9D4B"), ("sage", "#A3B18A"), ("mint", "#B8E8D0"), ("forest green", "#1F4D2B"),
    ("emerald", "#1F6E54"), ("teal", "#108A8A"), ("turquoise", "#3CC8C0"), ("sky blue", "#8EC9EE"),
    ("blue", "#2468C6"), ("navy", "#14213D"), ("lavender", "#C9B6E4"), ("purple", "#6A2C91"),
    ("violet", "#8A5CF6"), ("pink", "#F7A1C4"), ("hot pink", "#F72585"), ("magenta", "#C2187A"),
    ("dusty rose", "#C99197"),
]


class Palette:
    def __init__(self, mood, name, colors):
        self.mood, self.name = mood, name
        self.bg = colors[0]
        self.season = None
        self.colors = list(colors[1:])

    @property
    def dark_bg(self):
        return luminance(self.bg) < 0.2

    def pick(self, rng, k=None):
        if k is None:
            return rng.choice(self.colors)
        from .core import shade, luminance
        cs = self.colors[:]
        rng.shuffle(cs)
        out = cs[:k]
        i = 0
        while len(out) < k:          # fewer colors than asked (e.g. Max colors): add tints/shades of them
            base = out[i % len(out)] if out else self.bg
            out.append(shade(base, 0.35 if luminance(base) < 0.5 else -0.35) if i % 2 == 0 else shade(base, -0.2 if luminance(base) > 0.2 else 0.5))
            i += 1
        return out

    def ink(self):
        """Most contrasting accent against the background."""
        from .core import contrast
        return max(self.colors, key=lambda c: contrast(c, self.bg))


def _generated(rng):
    h = rng.random()
    scheme = rng.choice(["analogous", "complementary", "triadic", "split"])
    offs = {"analogous": [0, 0.06, -0.06, 0.12], "complementary": [0, 0.5, 0.04, 0.54],
            "triadic": [0, 1 / 3, 2 / 3, 0.05], "split": [0, 0.42, 0.58, 0.03]}[scheme]
    s = rng.uniform(0.45, 0.8)
    cols = []
    for i, o in enumerate(offs):
        l = [0.55, 0.45, 0.65, 0.35][i]
        r, g, b = colorsys.hls_to_rgb((h + o) % 1, l, s)
        cols.append(rgb_to_hex((r * 255, g * 255, b * 255)))
    r, g, b = colorsys.hls_to_rgb(h, 0.96, 0.4)
    bg = rgb_to_hex((r * 255, g * 255, b * 255))
    r, g, b = colorsys.hls_to_rgb(h, 0.18, 0.5)
    dark = rgb_to_hex((r * 255, g * 255, b * 255))
    return Palette("harmony", f"{scheme} harmony", [bg] + cols + [dark])


def choose(rng, mood="random", allow_dark=True, season=None):
    if season:
        from .seasons import SEASONS
        cs = rng.choice(SEASONS[season]["palettes"])
        p = Palette(season, f"{season} palette {SEASONS[season]['palettes'].index(cs) + 1}", cs)
        p.season = season
        return p
    pool = [p for p in CURATED if (mood == "random" or p[0] == mood)]
    if not allow_dark:
        pool = [p for p in pool if p[0] not in ("dark", "luxury")] or pool
    if mood == "random" and rng.random() < 0.25:
        return _generated(rng)
    m, n, c = rng.choice(pool)
    return Palette(m, n, c)


def color_name(hexc):
    r, g, b = hex_to_rgb(hexc)
    best, bd = None, 1e9
    for name, hx in COLOR_NAMES:
        r2, g2, b2 = hex_to_rgb(hx)
        rm = (r + r2) / 2
        d = (2 + rm / 256) * (r - r2) ** 2 + 4 * (g - g2) ** 2 + (2 + (255 - rm) / 256) * (b - b2) ** 2
        if d < bd:
            best, bd = name, d
    return best


def color_names(colors, limit=3):
    out = []
    for c in colors:
        n = color_name(c)
        if n not in out:
            out.append(n)
        if len(out) >= limit:
            break
    return out


def parse_hex_list(text):
    import re
    out = []
    for tok in re.split(r"[\s,;]+", text or ""):
        tok = tok.strip().lstrip("#")
        if re.fullmatch(r"[0-9A-Fa-f]{6}", tok):
            out.append("#" + tok.upper())
        elif re.fullmatch(r"[0-9A-Fa-f]{3}", tok):
            out.append("#" + "".join(ch * 2 for ch in tok.upper()))
    return out


def apply_overrides(pal, p, rng=None):
    """Apply the render settings' color options to a palette (in place) and return it."""
    from .core import shade, contrast, luminance, mix
    custom = parse_hex_list(p.custom_palette)
    if len(custom) >= 2:
        season = pal.season
        pal.mood, pal.name = "custom", "custom palette " + "-".join(c[1:] for c in custom[:3])
        pal.bg, pal.colors = custom[0], custom[1:]
        pal.season = season
    mode = p.background
    if mode != "palette":
        if mode == "white":
            bg = "#FFFFFF"
        elif mode == "light":
            bg = pal.bg if luminance(pal.bg) > 0.75 else mix(max(pal.colors + [pal.bg], key=luminance), "#FFFFFF", 0.85)
        elif mode == "dark":
            bg = pal.bg if luminance(pal.bg) < 0.06 else shade(min(pal.colors + [pal.bg], key=luminance), -0.55)
        else:
            bg = (parse_hex_list(p.bg_color) or ["#FFFFFF"])[0]
        old = pal.bg
        pal.bg = bg
        keep = [c for c in pal.colors if contrast(c, bg) >= 1.25]
        if old not in keep and contrast(old, bg) >= 1.25 and old.upper() != bg.upper():
            keep.append(old)
        while len(keep) < 2:
            base = keep[0] if keep else (old if contrast(old, bg) > 1.1 else "#777777")
            keep.append(shade(base, -0.35 if luminance(bg) > 0.4 else 0.45))
        pal.colors = keep
        pal.name += f" on {mode} background"
    if p.max_colors and p.max_colors > 0 and len(pal.colors) > p.max_colors:
        ink = pal.ink()
        rest = [c for c in pal.colors if c != ink]
        pal.colors = ([ink] + rest)[:max(1, int(p.max_colors))]
        pal.name += f" ({p.max_colors} colors)"
    return pal
