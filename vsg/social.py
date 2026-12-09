"""Social media: story highlight cover sets (round covers with a line icon and a label) for business, lifestyle, creator
and wellness accounts, in pastel, boho, outline, dark and gradient looks."""
import math

from .core import Doc, Shape, circle, ellipse, shade, mix, luminance
from .brand import Pen, _join
from .icons import icon

NICHES = {
    "business": [("ABOUT", "user"), ("SHOP", "bag"), ("REVIEWS", "star"), ("FAQ", "chat"), ("CONTACT", "mail"), ("NEW", "bell"),
                 ("SALE", "tag"), ("TIPS", "bulb"), ("BEHIND", "camera"), ("ORDERS", "truck"), ("GIFTS", "gift"), ("BOOKING", "calendar")],
    "lifestyle": [("TRAVEL", "plane"), ("FOOD", "forkknife"), ("FITNESS", "dumbbell"), ("HOME", "home"), ("COFFEE", "coffee"),
                  ("MUSIC", "music"), ("BOOKS", "book"), ("LOVE", "heart"), ("NATURE", "leaf"), ("PHOTOS", "camera"),
                  ("ADVENTURE", "mountain"), ("PLACES", "pin")],
    "creator": [("VLOG", "play"), ("PODCAST", "mic"), ("BLOG", "pencil"), ("LIVE", "camera"), ("COLLABS", "link"), ("EVENTS", "ticket"),
                ("MUSIC", "headphones"), ("STUDIO", "monitor"), ("GOALS", "target"), ("AWARDS", "trophy"), ("IDEAS", "bulb"), ("LINKS", "share")],
    "wellness": [("SELF CARE", "flower"), ("YOGA", "sun"), ("SLEEP", "moon"), ("WATER", "drop"), ("HEALTH", "pulse"), ("FITNESS", "dumbbell"),
                 ("RECIPES", "bowl"), ("JOURNAL", "book"), ("MINDSET", "bulb"), ("NATURE", "tree"), ("ROUTINE", "clock"), ("GOALS", "target")],
}
LOOKS = {
    "pastel": dict(bg="#FFFFFF", fills=["#F8C8DC", "#C8E7F8", "#D8F3DC", "#FFF1C1", "#E5D4F7", "#FFD8BE"], ink="#FFFFFF", label="#333333", ring=None),
    "boho": dict(bg="#F5EFE6", fills=["#C98B6B", "#D9B99B", "#A3B18A", "#E3C9A8", "#B5838D", "#8D6E63"], ink="#FFFFFF", label="#6B4F3F", ring=None),
    "outline": dict(bg="#FFFFFF", fills=["#FFFFFF"], ink="#222222", label="#222222", ring="#222222"),
    "dark": dict(bg="#111111", fills=["#1E1E1E"], ink="#E9D8A6", label="#E9D8A6", ring="#E9D8A6"),
    "neutral": dict(bg="#EDE8E2", fills=["#FFFFFF"], ink="#7D6B5D", label="#7D6B5D", ring="#CBBFB2"),
    "sage": dict(bg="#F1F3EC", fills=["#A3B18A", "#C5CFB3", "#7F9172", "#DDE3D0", "#B7C4A1", "#8FA58A"], ink="#FFFFFF", label="#4E5E48", ring=None),
    "blush": dict(bg="#FBF1EF", fills=["#E8B4B8", "#F2D0C9", "#D4A5A5", "#EBC7B9", "#C99A9E", "#F5DCD7"], ink="#FFFFFF", label="#7A4E55", ring=None),
    "ocean": dict(bg="#F2F8FA", fills=["#5FA8D3", "#62B6CB", "#1B4965", "#BEE9E8", "#4A90A4", "#88C9D4"], ink="#FFFFFF", label="#1B4965", ring=None),
    "black_gold": dict(bg="#0E0E0E", fills=["#1A1A1A"], ink="#D4AF37", label="#D4AF37", ring="#D4AF37"),
    "neon": dict(bg="#120B24", fills=["#FF2E88", "#00E5FF", "#B8FF3C", "#FFB800", "#9B5DE5", "#00F5A0"], ink="#120B24", label="#E9E3FF", ring=None),
    "earth": dict(bg="#F4EDE4", fills=["#8B5E3C", "#B07D62", "#6B705C", "#A5A58D", "#CB997E", "#DDBEA9"], ink="#FFFFFF", label="#5A4636", ring=None),
    "gradient": dict(bg="#FFFFFF", fills=[("#FF9A8B", "#FF6A88"), ("#A18CD1", "#FBC2EB"), ("#84FAB0", "#8FD3F4"), ("#FCCB90", "#D57EEB")],
                     ink="#FFFFFF", label="#333333", ring=None),
}


def _icon(pen, name, cx, cy, size, col, lw):
    k = size / 24.0
    for role, p in icon(name):
        q = p.scale(k).translate(cx - 12 * k, cy - 12 * k)
        if role == "knob":
            pen(q, fill=col)
        elif role == "fill":
            pen(q, fill=col)
        else:
            pen(q, stroke=col, width=lw)


def highlight_covers(rng, W, H, pal):
    niche = rng.choice(list(NICHES))
    lk = rng.choice(list(LOOKS))
    look = LOOKS[lk]
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    s = min(W, H)
    n = 12 if W != H else 9
    items = NICHES[niche][:]
    rng.shuffle(items)
    items = items[:n]
    cols = 4 if W > H else 3
    rows = math.ceil(n / cols)
    m = s * 0.05
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    r = min(gw, gh * 0.8) * 0.36
    labels = rng.random() < 0.85
    for i, (lab, ic) in enumerate(items):
        cx = m + gw * (i % cols + 0.5)
        cy = m + gh * (i // cols + 0.5) - (gh * 0.07 if labels else 0)
        f = look["fills"][i % len(look["fills"])]
        if isinstance(f, tuple):
            for k in range(30):                               # soft diagonal gradient made of shrinking discs
                t = k / 30
                pen(circle(cx + r * 0.25 * t, cy + r * 0.25 * t, r * (1 - t * 0.75)), fill=mix(f[0], f[1], t))
            pen(circle(cx, cy, r), stroke=look["bg"], width=0)
        else:
            pen(circle(cx, cy, r), fill=f)
        if look["ring"]:
            pen(circle(cx, cy, r), stroke=look["ring"], width=s * 0.003)
            if lk in ("dark", "neutral"):
                pen(circle(cx, cy, r * 0.9), stroke=look["ring"], width=s * 0.0012)
        ink = look["ink"]
        if not isinstance(f, tuple) and lk in ("pastel",) and luminance(f) > 0.5:
            ink = shade(f, -0.45)
        _icon(pen, ic, cx, cy, r * 0.95, ink, s * 0.0055)
        if labels:
            pen.text(lab, cx, cy + r + gh * 0.1, gh * 0.06, look["label"], gw * 0.85, 1.4)
    lw = {"pastel": "Pastel", "boho": "Boho Neutral", "outline": "Minimal Outline", "dark": "Dark Luxury Gold", "neutral": "Beige Minimal",
          "gradient": "Colorful Gradient", "sage": "Sage Green", "blush": "Blush Pink", "ocean": "Ocean Blue",
          "black_gold": "Black and Gold", "neon": "Neon", "earth": "Earthy Brown"}[lk]
    names = [l.title() for l, _ in items[:4]]
    full = (f"Story Highlight Covers Set, {n} {lw} {niche.title()} Icons for {_join(names)}, Round Social Media Highlight "
            f"Templates in Vector")
    shorts = [f"{lw} Story Highlight Covers Set", "Story Highlight Covers Set", "Highlight Covers"]
    desc = f"Set of {n} {lw.lower()} round story highlight covers for {niche} accounts: {', '.join(l.lower() for l, _ in items)}."
    return doc, {"kind": "ornament", "style": "highlight_covers", "subject": "Story Highlight Covers", "motifs": ["highlight covers", "icons"],
                 "tags": ["highlight covers", "story highlights", "social media", "story covers", "icons", "round icons",
                          "influencer", "blogger", "small business", "template", niche, lw.lower()] + [l.lower() for l, _ in items[:6]],
                 "colors": [look["bg"]] + [c if isinstance(c, str) else c[0] for c in look["fills"]], "bg": look["bg"],
                 "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": ["highlight covers", "social media", "icons"],
                 "generic_key": "logo"}


STYLES = {"highlight_covers": "Story highlight covers"}
GENERATORS = {"highlight_covers": highlight_covers}
