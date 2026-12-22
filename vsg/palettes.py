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
    # 1.33: more variety
    ("pastel", "digital lavender", ["#F6F3FF", "#B79CED", "#E2CFEA", "#A0E7E5", "#FFD6E0", "#6C5B9E"]),
    ("pastel", "peach fuzz", ["#FFF6F0", "#FFBE98", "#F9D8C3", "#B6D7C9", "#F2A7A0", "#8C6A5D"]),
    ("pastel", "baby blue", ["#F5FAFF", "#A9D6F5", "#CDE8F6", "#F7D9E3", "#FFE9B0", "#5B7FA3"]),
    ("pastel", "lemon sorbet", ["#FFFEF2", "#FFF07C", "#B9F2D0", "#FFC8DD", "#C3B1E1", "#7C8C5A"]),
    ("vintage", "faded denim", ["#F1EFE9", "#5D7B9D", "#A9BCD0", "#D8B48B", "#B5651D", "#2C3E50"]),
    ("vintage", "old poster", ["#F3E7D3", "#C0392B", "#E6A23C", "#2E6171", "#1B2A33", "#8E7C68"]),
    ("vintage", "diner", ["#FDF5E6", "#D7263D", "#1B998B", "#F46036", "#2E294E", "#C5D86D"]),
    ("earthy", "olive grove", ["#F4F1E6", "#6B7041", "#A3A380", "#D6CE93", "#BB8A52", "#3F4228"]),
    ("earthy", "clay pot", ["#F7EEE7", "#B4654A", "#D4A373", "#7A6C5D", "#E9C9A8", "#4A3B32"]),
    ("earthy", "moss", ["#F1F4EC", "#4F6D3A", "#8DA66A", "#C9B88A", "#6E5D4A", "#2F3D24"]),
    ("bold", "tropical", ["#FFFCF2", "#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF", "#2C2C54"]),
    ("bold", "pop art", ["#FFFFFF", "#FF0054", "#FFBD00", "#00B4D8", "#390099", "#9E0059"]),
    ("bold", "carnival", ["#FFF8F0", "#E71D36", "#FF9F1C", "#2EC4B6", "#011627", "#7B2CBF"]),
    ("bold", "sporty", ["#F7F7F7", "#E4572E", "#29335C", "#F3A712", "#669BBC", "#0B1320"]),
    ("ocean", "lagoon", ["#F0FBFA", "#00A6A6", "#5FD3C6", "#F4D35E", "#EE964B", "#0D3B4C"]),
    ("ocean", "arctic", ["#F4F8FB", "#2E5E8C", "#7FB3D5", "#D6EAF8", "#F5B7B1", "#16324F"]),
    ("warm", "spice market", ["#FFF7EC", "#B23A48", "#F28F3B", "#C8553D", "#588B8B", "#4A1C1C"]),
    ("warm", "sunset glow", ["#FFF5EE", "#FF7E5F", "#FEB47B", "#E36588", "#6A4C93", "#3A2449"]),
    ("warm", "honey", ["#FFFAF0", "#E1A140", "#F5D491", "#A0522D", "#6B8F71", "#3E2723"]),
    ("cool", "glacier", ["#F2F7F9", "#3F72AF", "#8FB8DE", "#DBE2EF", "#6C9A8B", "#112D4E"]),
    ("cool", "mint and navy", ["#F3FBF8", "#3EB489", "#9AE3C6", "#1F3A5F", "#F2C14E", "#0E1C2F"]),
    ("cool", "periwinkle", ["#F5F6FF", "#6667AB", "#9FA0FF", "#C9CBFF", "#FFC2D1", "#2D2E5F"]),
    ("monochrome", "forest tones", ["#F2F5F1", "#1B4332", "#2D6A4F", "#52B788", "#B7E4C7", "#081C15"]),
    ("monochrome", "rose tones", ["#FFF5F7", "#7F1D3A", "#B3446C", "#E07A9F", "#F7C1D3", "#4A0E22"]),
    ("monochrome", "rust tones", ["#FBF4EE", "#7F2F10", "#B5541F", "#E08A4F", "#F4C7A1", "#4A1A08"]),
    ("dark", "deep space", ["#0B0C1E", "#7B5CFF", "#22D3EE", "#F472B6", "#FBBF24", "#E2E8F0"]),
    ("dark", "charcoal citrus", ["#1C1C1E", "#FFB000", "#FE6100", "#9EC1A3", "#CFE8EF", "#F5F5F5"]),
    ("dark", "moody teal", ["#0F2027", "#2C7873", "#6FB98F", "#E6B655", "#F2E8CF", "#D96459"]),
    ("dark", "plum night", ["#1E0F2B", "#C77DFF", "#FF9E00", "#4CC9F0", "#F15BB5", "#E0AAFF"]),
    ("luxury", "rose gold", ["#FBF3F0", "#B76E79", "#E8C4B8", "#D4AF7A", "#5E3A3E", "#F3DCD4"]),
    ("luxury", "navy gold", ["#0E1A33", "#C9A227", "#E9D69A", "#3B5B8C", "#F5EFE0", "#8C6E1E"]),
    ("luxury", "burgundy gold", ["#3B0D18", "#D4AF37", "#F0D98C", "#8E2C40", "#FAF0E6", "#A4823A"]),
    # 1.134: more palettes for the thinner moods
    ("ocean", "reef", ["#F2FAFB", "#FF6F59", "#43AA8B", "#B2DBBF", "#F3D250", "#12355B"]),
    ("ocean", "harbour", ["#F5F8FA", "#264653", "#2A9D8F", "#8AB6D6", "#E9C46A", "#173540"]),
    ("ocean", "seaglass", ["#F3FAF7", "#6FB3B8", "#BADFDB", "#F6E2B3", "#F4A896", "#2F4858"]),
    ("ocean", "tidepool", ["#F1F8FB", "#0077B6", "#00B4D8", "#90E0EF", "#F77F00", "#03045E"]),
    ("warm", "saffron", ["#FFF6EC", "#E9A23B", "#BC4B51", "#F4E285", "#8CB369", "#5B3A29"]),
    ("warm", "golden hour", ["#FFF8EE", "#F28F3B", "#C8553D", "#F6C177", "#588B8B", "#4A2C2A"]),
    ("warm", "cinnamon", ["#FBF2E9", "#A44A3F", "#D4A373", "#E9C46A", "#CCD5AE", "#4E342E"]),
    ("warm", "apricot", ["#FFF5EC", "#F79256", "#FBD1A2", "#7DCFB6", "#00B2CA", "#1D4E89"]),
    ("cool", "slate blue", ["#F3F5F8", "#4A6FA5", "#9DB4C0", "#C2DFE3", "#E8C547", "#253237"]),
    ("cool", "evergreen", ["#F2F6F3", "#2D6A4F", "#52B788", "#95D5B2", "#B7C4CF", "#1B4332"]),
    ("cool", "twilight", ["#F5F3FA", "#5E548E", "#9F86C0", "#BE95C4", "#7BC0D9", "#231942"]),
    ("cool", "frost", ["#F4F8FB", "#3D5A80", "#98C1D9", "#E0FBFC", "#EE6C4D", "#293241"]),
    ("monochrome", "brick tones", ["#FBF4EF", "#6F1D1B", "#99582A", "#BB9457", "#FFE6A7", "#432818"]),
    ("monochrome", "terracotta tones", ["#FBF3EE", "#7F2F1A", "#B5532F", "#D98C5F", "#F0C3A4", "#4A1A0E"]),
    ("monochrome", "plum tones", ["#F8F3F8", "#3C1642", "#6A2C70", "#9D4EDD", "#D7B9E8", "#240A28"]),
    ("monochrome", "teal tones", ["#F1F9F9", "#0B4F4F", "#127B7B", "#3FB0AC", "#A7DDD9", "#062E2E"]),
    ("pastel", "macaron", ["#FFF9F5", "#F6B8C1", "#B9E3C6", "#FDE2A7", "#B5C7F2", "#7A6E8F"]),
    ("pastel", "spring meadow", ["#F8FFF6", "#C7E9B0", "#FFD6A5", "#FDFFB6", "#CAFFBF", "#6B8F71"]),
    ("vintage", "old postcard", ["#F3EBDD", "#C05746", "#E3B23C", "#6B9AC4", "#3C5A73", "#8E6C4E"]),
    ("vintage", "travel poster", ["#F4ECDC", "#E4572E", "#17BEBB", "#FFC914", "#2E282A", "#76B041"]),
    ("earthy", "mushroom", ["#F5F1EB", "#8D6E63", "#BCAAA4", "#A3B18A", "#D7CCC8", "#3E2C23"]),
    ("earthy", "canyon", ["#FAF1E6", "#9C4A1A", "#D08C60", "#E9C891", "#7C8363", "#3E2723"]),
    ("bold", "festival", ["#FFFDF7", "#F94144", "#F9C74F", "#43AA8B", "#577590", "#F3722C"]),
    ("bold", "arcade", ["#FCFBFF", "#FF206E", "#41EAD4", "#FBFF12", "#0C0F0A", "#7B2CBF"]),
    ("dark", "deep forest", ["#0F1F17", "#E9C46A", "#95D5B2", "#F4A261", "#52B788", "#F1FAEE"]),
    ("dark", "ink and coral", ["#1A1A2E", "#FF6B6B", "#FFD166", "#4ECDC4", "#E0E1DD", "#C06C84"]),
    ("luxury", "champagne", ["#FAF6EF", "#BFA06A", "#E6D5B8", "#8A7350", "#2F2A24", "#D9C3A0"]),
    ("luxury", "onyx silver", ["#121212", "#C0C0C0", "#E5E5E5", "#8C8C8C", "#F5F5F5", "#5E5E5E"]),
]

# Valentine colours: only used when asked for by name, so "random" keeps giving the same colours as before
VALENTINE = [
    ("valentine", "rose and burgundy", ["#FBE9EA", "#C2183C", "#F28BA0", "#E9B3B8", "#8E1F35", "#4F1319"]),
    ("valentine", "candy hearts", ["#FFF1F4", "#FF4F7B", "#FF9DB5", "#FFC83D", "#D7263D", "#7A1238"]),
    ("valentine", "chocolate box", ["#F7E9D7", "#D8434E", "#F2A0A4", "#B5715A", "#8A3B32", "#3B1D16"]),
    ("valentine", "love letter", ["#FFF6EC", "#D62839", "#F4A6A0", "#E8B04A", "#A4243B", "#5A0F24"]),
    ("valentine", "pink and red", ["#FFD3DE", "#E5173F", "#FF6F91", "#FFF3EE", "#B80C3A", "#6A0A26"]),
    ("valentine", "berry night", ["#3A0A20", "#FF4D7E", "#FFB0BF", "#C2185B", "#FFD9C7", "#8A1240"]),
    ("valentine", "velvet", ["#5C1022", "#F0567A", "#FFB9C0", "#E0A04A", "#FBEBDD", "#A31B3A"]),
    ("valentine", "retro diner", ["#FFF4E2", "#D7263D", "#FF8FA8", "#9CD3E3", "#F5B83D", "#6A1230"]),
    ("valentine", "rose garden", ["#FCEBE8", "#C91F45", "#F497A8", "#A9BF96", "#FFD9CF", "#4A1326"]),
    ("valentine", "sunset love", ["#FFE3CF", "#FF3F72", "#FF8A5C", "#A05BC0", "#FFC2CF", "#4A124A"]),
    ("valentine", "orange crush", ["#FFF0E4", "#F2453D", "#FF9EB8", "#FF9A3D", "#C2185B", "#5A0E2A"]),
    ("valentine", "lilac kiss", ["#FFF0F6", "#E0368C", "#F7A1C4", "#B784D6", "#C81D4E", "#5B1247"]),
]

MOODS = sorted({m for m, _, _ in CURATED} | {"random", "valentine"})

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
    scheme = rng.choice(["analogous", "complementary", "triadic", "split", "tetradic", "monochrome", "pastel", "jewel"])
    offs = {"analogous": [0, 0.06, -0.06, 0.12], "complementary": [0, 0.5, 0.04, 0.54],
            "triadic": [0, 1 / 3, 2 / 3, 0.05], "split": [0, 0.42, 0.58, 0.03], "tetradic": [0, 0.25, 0.5, 0.75],
            "monochrome": [0, 0.01, -0.01, 0.02], "pastel": [0, 0.15, 0.4, 0.65], "jewel": [0, 0.3, 0.55, 0.8]}[scheme]
    s = {"pastel": rng.uniform(0.5, 0.75), "jewel": rng.uniform(0.6, 0.85)}.get(scheme, rng.uniform(0.45, 0.8))
    ls = {"monochrome": [0.3, 0.45, 0.6, 0.75], "pastel": [0.8, 0.75, 0.82, 0.7], "jewel": [0.35, 0.3, 0.4, 0.28]}.get(scheme, [0.55, 0.45, 0.65, 0.35])
    cols = []
    for i, o in enumerate(offs):
        r, g, b = colorsys.hls_to_rgb((h + o) % 1, ls[i], s)
        cols.append(rgb_to_hex((r * 255, g * 255, b * 255)))
    r, g, b = colorsys.hls_to_rgb(h, 0.96, 0.4)
    bg = rgb_to_hex((r * 255, g * 255, b * 255))
    if scheme == "jewel" and rng.random() < 0.6:          # jewel tones look best on dark
        r, g, b = colorsys.hls_to_rgb(h, 0.08, 0.35)
        bg = rgb_to_hex((r * 255, g * 255, b * 255))
        cols = [rgb_to_hex(tuple(v * 255 for v in colorsys.hls_to_rgb((h + o) % 1, 0.55, s))) for o in offs]
    r, g, b = colorsys.hls_to_rgb(h, 0.18, 0.5)
    dark = rgb_to_hex((r * 255, g * 255, b * 255))
    if luminance(bg) < 0.2:
        dark = "#F5F0E6"
    return Palette("harmony", f"{scheme} harmony", [bg] + cols + [dark])


def choose(rng, mood="random", allow_dark=True, season=None):
    if season:
        from .seasons import SEASONS
        cs = rng.choice(SEASONS[season]["palettes"])
        p = Palette(season, f"{season} palette {SEASONS[season]['palettes'].index(cs) + 1}", cs)
        p.season = season
        return p
    pool = [p for p in (VALENTINE if mood == "valentine" else CURATED) if (mood == "random" or p[0] == mood)]
    if not allow_dark:
        pool = [p for p in pool if p[0] not in ("dark", "luxury")] or pool
    if mood == "random" and rng.random() < 0.3:
        return _generated(rng)
    m, n, c = rng.choice(pool)
    c = list(c)
    if len(c) > 3 and rng.random() < 0.6:         # lead with a different accent now and then (the dark accent stays last)
        acc = c[1:-1]
        k = rng.randrange(len(acc))
        c = [c[0]] + acc[k:] + acc[:k] + [c[-1]]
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
