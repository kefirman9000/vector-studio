"""People & concept scenes: flat concept illustrations in the style of the big stock "concept illustration" sellers -
people working with a big prop (a dashboard, a shopping app, a laptop at a desk, a presentation board, puzzle pieces,
a growth chart, chat bubbles, a magnifier, code, a social feed) on a soft background shape with a few small
decorations. No text, no logos, no faces.

Every image takes one of the people looks from people.py (colour with one outline, flat, a single hue, or line-art
with one accent), and the props follow that look so the picture reads as one piece."""
import math

from . import people as P
from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, mix, luminance, blob

STYLES = {
    "dashboard": "Data analytics dashboard",
    "shopping": "Online shopping on a big phone",
    "remote_work": "Working from home at a desk",
    "presentation": "Business presentation",
    "teamwork": "Teamwork puzzle",
    "success": "Growth chart success",
    "support": "Customer support chat",
    "search": "Search with a magnifier",
    "coding": "Software development",
    "social": "Social media",
    "learning": "Online learning",
    "calendar": "Planning with a calendar",
    "email": "Email and messages",
    "finance": "Saving money",
    "meeting": "Team meeting at a table",
    "travel": "Travel with a suitcase",
    "security": "Data security shield",
    "cloud": "Cloud storage upload",
    "review": "Customer reviews and ratings",
    "delivery": "Parcel delivery",
    "spot": "One lively person with icons",
}

SUBJECTS = {
    "dashboard": ("Data Analytics Dashboard Concept With People Working On Charts",
                  ["data analytics", "dashboard", "business analysis", "charts", "statistics", "big data", "teamwork"]),
    "shopping": ("Online Shopping Concept With People And A Big Smartphone",
                 ["online shopping", "e-commerce", "mobile app", "smartphone", "delivery", "shopping cart", "customer"]),
    "remote_work": ("Remote Work Concept With A Person Working On A Laptop At Home",
                    ["remote work", "work from home", "freelancer", "home office", "laptop", "workspace", "productivity"]),
    "presentation": ("Business Presentation Concept With A Speaker And Audience",
                     ["business presentation", "meeting", "speaker", "training", "conference", "seminar", "strategy"]),
    "teamwork": ("Teamwork Concept With People Putting Puzzle Pieces Together",
                 ["teamwork", "collaboration", "partnership", "puzzle", "cooperation", "team building", "solution"]),
    "success": ("Business Growth Concept With A Rising Chart And Happy People",
                ["business growth", "success", "growth chart", "achievement", "progress", "career", "goal"]),
    "support": ("Customer Support Concept With Chat Bubbles And People",
                ["customer support", "customer service", "chat", "help desk", "communication", "call center", "feedback"]),
    "search": ("Search Concept With A Person Holding A Big Magnifying Glass",
               ["search", "magnifying glass", "research", "analysis", "seo", "investigation", "finding information"]),
    "coding": ("Software Development Concept With Programmers And Code Window",
               ["software development", "programming", "coding", "web development", "developer", "technology", "it"]),
    "social": ("Social Media Concept With People And A Big Phone With Likes",
               ["social media", "likes", "followers", "smartphone", "online community", "marketing", "notifications"]),
    "learning": ("Online Learning Concept With Students And A Video Lesson Screen",
                 ["online learning", "e-learning", "education", "online course", "video lesson", "study", "distance learning"]),
    "calendar": ("Planning Concept With People And A Big Calendar",
                 ["planning", "calendar", "schedule", "time management", "deadline", "organization", "appointment"]),
    "email": ("Email Marketing Concept With A Big Envelope And People",
              ["email", "email marketing", "newsletter", "inbox", "message", "communication", "mail"]),
    "finance": ("Saving Money Concept With Coins A Piggy Bank And People",
                ["saving money", "finance", "budget", "piggy bank", "coins", "investment", "personal finance"]),
    "meeting": ("Team Meeting Concept With People Around A Table And A Chart On The Wall",
                ["meeting", "teamwork", "business meeting", "brainstorming", "office", "collaboration", "discussion"]),
    "travel": ("Travel Concept With A Person Pulling A Suitcase And A Map Pin",
               ["travel", "vacation", "suitcase", "trip", "tourism", "journey", "holiday"]),
    "security": ("Data Security Concept With A Big Shield And Padlock And People",
                 ["cyber security", "data protection", "privacy", "shield", "padlock", "safety", "secure"]),
    "cloud": ("Cloud Storage Concept With People Uploading Files To A Cloud",
              ["cloud storage", "cloud computing", "upload", "data", "files", "backup", "technology"]),
    "review": ("Customer Review Concept With Five Star Rating And People",
               ["customer review", "rating", "feedback", "five stars", "testimonial", "satisfaction", "evaluation"]),
    "spot": ("Happy Energetic Person With Floating Business Icons",
             ["happy person", "energy", "success", "motivation", "business icons", "character", "lifestyle"]),
    "delivery": ("Parcel Delivery Concept With People And Boxes",
                 ["delivery", "parcel", "shipping", "package", "courier", "logistics", "online order"]),
}


# bright primary sets for the bold look (generic flat primaries: no one brand's palette)
BOLD_PALETTES = [["#F2C12E", "#E8423B", "#3E86C8", "#2E9E55", "#F28A2E"],
                 ["#FFC93C", "#F25C54", "#2B7BD6", "#25A55F", "#F78FB3"],
                 ["#F9C80E", "#EA3546", "#2E86AB", "#43BC6A", "#F86624"],
                 ["#FFD23F", "#EE4266", "#3BCEAC", "#540D6E", "#0EAD69"],
    ["#FFBE0B", "#FB5607", "#3A86FF", "#06D6A0", "#FF006E"],
    ["#F6AE2D", "#F26419", "#33658A", "#86BBD8", "#E84855"],
    ["#FFD000", "#D7263D", "#1B998B", "#2E86AB", "#F46036"],
    ["#FFC300", "#C70039", "#00A8E8", "#4CB944", "#FF5733"]
]


# flat sets for the long-limbed look: violet and lemon, or teal and coral with plum
FLAT_PALETTES = [["#6A0DAD", "#F9E21B", "#8FA8E0", "#7FD1B9", "#FFB38A"],
                 ["#22B5C8", "#F2545B", "#F9A826", "#5B3758", "#2FBF71"],
                 ["#3D348B", "#F7B801", "#F18701", "#7678ED", "#F35B04"],
    ["#5A189A", "#FFBA08", "#90E0EF", "#F48C06", "#9D4EDD"],
    ["#1D3557", "#E63946", "#F1FAEE", "#A8DADC", "#FFB703"],
    ["#2B9348", "#F9C74F", "#90BE6D", "#F94144", "#577590"],
    ["#7209B7", "#4CC9F0", "#F72585", "#FFD60A", "#3A0CA3"],
    ["#E07A5F", "#3D405B", "#81B29A", "#F2CC8F", "#F4F1DE"]
]
# the sketch look: black line, black and white clothes, two accents
SKETCH_PALETTES = [["#F26B5E", "#14A5A5"], ["#FF7A59", "#2D9CDB"], ["#EF476F", "#06A77D"], ["#F4A259", "#5B8E7D"],
    ["#E4572E", "#29335C"],
    ["#F7B32B", "#2D7DD2"],
    ["#D81159", "#218380"],
    ["#8F2D56", "#73D2DE"]
]


# ---------------------------------------------------------------- the look of one picture
class Kit:
    """Colours and line for the props, matching the people's look."""

    def __init__(self, rng, pal, H):
        cols = [c for c in pal.colors if 0.08 < luminance(c) < 0.85] or pal.colors[:] or ["#4F6BED"]
        rng.shuffle(cols)
        self.style = rng.choices(["color", "line", "mono", "retro", "pastel"], weights=[0.34, 0.2, 0.14, 0.16, 0.16])[0]
        self.outline = {"color": rng.choices(["clean", "none"], weights=[0.75, 0.25])[0], "line": "ink",
                        "mono": rng.choice(["clean", "none"]), "retro": "clean", "pastel": "none"}[self.style]
        # variants on the main looks, after popular illustration styles (generic, not copies):
        #   memphis   - long limbs, small heads, big hands and feet, flat bold colour, no outline
        #   silhouette - each person one deep tone with a darker crescent, no outline: elegant and abstract
        #   monoline  - an even line on white, no fills but one accent: light and editorial
        self.variant = self.style
        r_ = rng.random()
        if self.style == "color" and r_ < 0.32:
            self.variant, self.outline = "memphis", "none"
            cols = list(rng.choice(FLAT_PALETTES + BOLD_PALETTES[:2]))
            rng.shuffle(cols)
        elif self.style == "mono" and r_ < 0.5:
            self.variant, self.outline = "silhouette", "none"
        elif self.style == "line" and r_ < 0.2:
            self.variant = "monoline"
        elif self.style == "line" and r_ < 0.38:
            # sketch: an even black line, black or white clothes and two bright accents (editorial spot drawings)
            self.variant = "sketch"
            cols = list(rng.choice(SKETCH_PALETTES))
            self.cols = cols
        elif self.style == "line" and r_ < 0.7:
            # bold: a firm black line, bright primaries, big polka dots and stripes, no background shape
            self.variant = "bold"
            cols = list(rng.choice(BOLD_PALETTES))
            rng.shuffle(cols)
            self.cols = cols
        if self.style == "retro":
            cols = list(rng.choice(P.RETRO_PALETTES))
            rng.shuffle(cols)
        elif self.style == "pastel":
            cols = [mix(c, "#FFFFFF", 0.42) if luminance(c) < 0.72 else c for c in cols]
        self.accent = cols[0]
        self.cols = cols if self.style in ("color", "retro", "pastel") else [cols[0]]
        st = P.STYLES_PEOPLE[self.style]
        self.ink = st["ink"]
        if self.style == "mono":
            self.ink = mix(self.accent, "#000000", 0.72)
        if self.style == "line":                      # any dark ink and a second accent, not only black and one colour
            self.ink = rng.choice(P.LINE_INKS)
            if len(cols) > 1 and rng.random() < 0.6:
                self.cols = [cols[0], cols[1]]
        self.u = H * 0.5 / 100                       # people are about half the picture's height
        self.lw = st["lw"] * self.u * (1.0 if self.style == "line" else 1.15)
        self.flat = self.outline == "none"
        a = self.accent
        if self.style == "line":
            self.bg = rng.choice(["#FFFFFF", "#FFFFFF", "#FBF7F0", mix(a, "#FFFFFF", 0.95)])
            self.blob = mix(self.cols[-1], "#FFFFFF", 0.86)
            self.fill = ["#FFFFFF", mix(a, "#FFFFFF", 0.75), a] + self.cols[1:]
            self.dark = self.ink
        elif self.style == "retro":
            self.bg = rng.choice(["#F4EBDD", "#F7F0E3", "#EFE6D6"])
            self.blob = mix(cols[1], "#F4EBDD", 0.75)
            self.fill = ["#FBF6EC"] + cols[:4]
            self.dark = self.ink
        elif self.style == "pastel":
            self.bg = rng.choice(["#FFFFFF", mix(cols[-1], "#FFFFFF", 0.9)])
            self.blob = mix(cols[min(1, len(cols) - 1)], "#FFFFFF", 0.6)
            self.fill = ["#FFFFFF"] + cols[:4]
            self.dark = "#4A4458"
        elif self.style == "mono":
            self.bg = mix(a, "#FFFFFF", 0.94)
            self.blob = mix(a, "#FFFFFF", 0.8)
            self.fill = ["#FFFFFF", mix(a, "#FFFFFF", 0.6), a, mix(a, "#000000", 0.35)]
            self.dark = mix(a, "#000000", 0.55)
        else:
            self.bg = "#FFFFFF" if rng.random() < 0.5 else mix(cols[-1], "#FFFFFF", 0.93)
            self.blob = mix(cols[min(1, len(cols) - 1)], "#FFFFFF", 0.82)
            self.fill = ["#FFFFFF"] + cols[:4]
            self.dark = "#2A1E36"
        if self.variant == "sketch":
            self.cols = list(cols)
            self.ink = "#161616"
            self.bg = "#FFFFFF"
            self.blob = "#FFFFFF"
            self.fill = ["#FFFFFF", cols[0], cols[1], "#161616"]
            self.dark = "#161616"
            self.accent = cols[0]
        if self.variant == "bold":
            self.cols = list(cols)
            self.ink = "#111111"
            self.bg = "#FFFFFF"
            self.blob = "#FFFFFF"
            self.fill = ["#FFFFFF"] + self.cols[:5]
            self.dark = "#111111"
            self.accent = self.cols[0]
            self.lw *= 1.25
        if self.variant == "monoline":
            self.bg = "#FFFFFF"
            self.blob = mix(a, "#FFFFFF", 0.9)
            self.fill = ["#FFFFFF", "#FFFFFF", mix(a, "#FFFFFF", 0.7), a]
        elif self.variant == "memphis":
            self.bg = rng.choice(["#FFFFFF", mix(cols[-1], "#FFFFFF", 0.9), "#FFF7EC"])
        self.screen = mix(a, "#FFFFFF", 0.9) if self.style != "line" else "#FFFFFF"

    def c(self, i):
        """The i-th prop colour (0 = white/paper)."""
        return self.fill[i % len(self.fill)]

    def add(self, doc, layer, path, fill, w=None, stroke=True):
        flat = self.flat or not stroke
        doc.add(layer, Shape(path, fill=fill, stroke=None if flat else self.ink, width=0 if flat else (w or self.lw),
                             join="round", cap="round"))

    def line(self, doc, layer, pts, col=None, w=None):
        path = smooth_open(pts) if len(pts) > 2 else polygon(pts, closed=False)
        doc.add(layer, Shape(path, stroke=col or (self.ink if not self.flat else mix(self.accent, "#000000", 0.3)),
                             width=w or self.lw, cap="round", join="round"))

    def look(self, rng):
        lk = P.random_look(rng, self.cols, self.style, ink=self.ink if self.style in ("mono", "line") else None)
        lk["outline"] = self.outline
        if self.variant == "memphis":
            lk["arch"] = "memphis"
            lk["pattern"] = "none"
            cs = list(self.cols)
            rng.shuffle(cs)
            lk["c_top"], lk["c_bottom"] = cs[0], cs[1]
            lk["shoes"] = rng.choice([cs[2], cs[3 % len(cs)], "#FFFFFF"])
            if rng.random() < 0.6:
                lk["socks"] = rng.choice([cs[3 % len(cs)], cs[4 % len(cs)], "#FFFFFF"])
        elif self.variant == "silhouette":
            base = mix(rng.choice([self.accent, mix(self.accent, "#000000", 0.3)]), "#000000", 0.25)
            for key in ("skin", "c_top", "c_inner", "c_bottom", "shoes"):
                lk[key] = base
            lk["hair"] = mix(base, "#000000", 0.35)
            lk["pattern"], lk["hat"], lk["bag"] = "none", "none", "none"
        elif self.variant == "bold":
            cs = list(self.cols)
            rng.shuffle(cs)
            lk["c_top"], lk["c_bottom"], lk["shoes"] = cs[0], cs[1], rng.choice([cs[2], "#FFFFFF", "#111111"])
            lk["c_inner"] = rng.choice(["#FFFFFF", cs[3 % len(cs)]])
            lk["skin"] = rng.choice(P.SKINS)
            lk["hair"] = rng.choice([rng.choice(P.HAIRS), rng.choice(P.HAIRS), cs[2], cs[3 % len(cs)]])
            lk["lw_scale"] = 1.3
            r2 = rng.random()
            if r2 < 0.3 and lk["top"] in ("tee", "sweater", "shirt", "dress"):
                lk["pattern"], lk["pat_col"] = "bigdots", rng.choice(["#FFFFFF", cs[2], cs[3 % len(cs)]])
            elif r2 < 0.6 and lk.get("bottom") == "pants":
                lk["pat_bottom"] = rng.choice(["bigdots", "bigdots", "stripes"])
                lk["pat_bcol"] = rng.choice(["#FFFFFF", cs[2], cs[0]])
                lk["pattern"] = "none"
            else:
                lk["pattern"] = rng.choice(["none", "stripes"])
        elif self.variant == "sketch":
            a_, b_ = self.cols[0], self.cols[1]
            lk["skin"] = "#FFFFFF"
            lk["c_top"] = rng.choice(["#FFFFFF", "#FFFFFF", "#161616", a_, b_])
            lk["c_bottom"] = rng.choice(["#161616", "#FFFFFF", "#161616"] if lk["c_top"] != "#161616" else ["#FFFFFF", a_])
            lk["c_inner"] = rng.choice(["#FFFFFF", a_, b_])
            lk["shoes"] = rng.choice(["#FFFFFF", "#161616"])
            lk["hair"] = "#161616"
            lk["pattern"] = "none"
            lk["hat_col"] = lk["bag_col"] = rng.choice([a_, b_])
        elif self.variant == "monoline":
            for key in ("skin", "c_inner", "c_bottom", "shoes"):
                lk[key] = "#FFFFFF"
            lk["c_top"] = self.accent if rng.random() < 0.35 else "#FFFFFF"
            lk["hair"] = rng.choice([self.ink, "#FFFFFF"])
            lk["pattern"] = "none"
        lk["hat"] = "none" if rng.random() < 0.8 else lk.get("hat", "none")
        if lk.get("arch") not in P.BODY_TYPES and lk.get("arch") != "memphis":
            lk["arch"] = "standard"
        return apply_faces(lk, rng)


def apply_faces(lk, rng, default=False):
    """Faces on or off for one person, from the People faces setting (auto = `default`): simple dot or happy eyes
    and a smile. Off (or auto with no faces) leaves the look exactly as it was, so older designs don't change."""
    from . import params
    mode = getattr(params.get(), "people_faces", "auto") or "auto"
    on = default if mode == "auto" else mode == "on"
    if on:
        lk["face"] = "simple"
        lk["eyes"] = rng.choice(["dot", "dot", "happy"])
        lk["mouth"] = rng.choice(["smile", "smile", "small", "open"])
    else:
        lk["face"] = "none"
    return lk


_KIT = [None]                                         # the kit of the scene that was drawn last


def _new(rng, W, H, pal):
    k = Kit(rng, pal, H)
    _KIT[0] = k
    doc = Doc(W, H, k.bg)
    for name in ("Background", "Decor", "Props", "People", "Front", "Sparkles"):
        doc.layer(name)
    return doc, k


def _backdrop(doc, k, rng, W, H, cx=None, cy=None, r=None):
    """A soft blob behind everything and a floor line."""
    cx = W * 0.5 if cx is None else cx
    cy = H * 0.48 if cy is None else cy
    r = min(W, H) * 0.42 if r is None else r
    doc.add("Background", Shape(blob(rng, cx, cy, r, n=9, wobble=0.18).scale(1.0, cx, cy, sy=0.86) if hasattr(Path, "scale") else
                                blob(rng, cx, cy, r, n=9, wobble=0.18), fill=k.blob))
    if rng.random() < 0.6:
        doc.add("Background", Shape(ellipse(cx + r * 0.75, cy - r * 0.55, r * 0.09, r * 0.09), fill=mix(k.blob, k.bg, 0.4)))
    k.back = set(id(sh) for sh in doc.layer("Background"))                    # people_stage.py puts a place here instead
    return cx, cy, r


def _sparkles(doc, k, rng, W, H, n=None, avoid=None):
    """Small 4-point stars, dots and rings around the scene."""
    n = n or rng.randint(5, 9)
    s = min(W, H)
    for i in range(n):
        for _try in range(20):
            x, y = rng.uniform(W * 0.06, W * 0.94), rng.uniform(H * 0.06, H * 0.7)
            if not avoid or not any(a[0] < x < a[2] and a[1] < y < a[3] for a in avoid):
                break
        kind = rng.choice(["star", "star", "dot", "ring", "plus"])
        r = s * rng.uniform(0.008, 0.016)
        col = rng.choice(k.fill[1:] or [k.accent])
        if kind == "star":
            pts = []
            for j in range(8):
                a = math.pi / 4 * j
                rr = r * (1.6 if j % 2 == 0 else 0.42)
                pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
            doc.add("Sparkles", Shape(smooth_closed(pts, 0.25), fill=col))
        elif kind == "dot":
            doc.add("Sparkles", Shape(circle(x, y, r * 0.6), fill=col))
        elif kind == "ring":
            doc.add("Sparkles", Shape(circle(x, y, r * 0.8), stroke=col, width=r * 0.35))
        else:
            doc.add("Sparkles", Shape(polygon([(x - r, y), (x + r, y)], closed=False), stroke=col, width=r * 0.4, cap="round"))
            doc.add("Sparkles", Shape(polygon([(x, y - r), (x, y + r)], closed=False), stroke=col, width=r * 0.4, cap="round"))


def _plant(doc, k, rng, x, gy, h, layer="Decor"):
    """A potted plant standing on gy, h tall."""
    pw = h * 0.36
    green = ("#5FB37A" if k.style == "color" else "#81B29A" if k.style == "retro" else "#A8DDB5") if k.style in ("color", "retro", "pastel") else (k.c(2) if k.style == "mono" else "#FFFFFF")
    if k.variant in ("bold", "monoline"):             # line-drawn plants on white, like the people
        green = "#FFFFFF"
    leaf2 = mix(green, "#000000", 0.18) if k.style != "line" else ("#FFFFFF" if k.variant in ("bold", "monoline") else k.c(1))
    for j in range(rng.randint(4, 6)):
        a = math.radians(-90 + rng.uniform(-48, 48))
        L = h * rng.uniform(0.45, 0.75)
        tip = (x + math.cos(a) * L, gy - h * 0.38 + math.sin(a) * L)
        base = (x, gy - h * 0.38)
        nx, ny = -math.sin(a), math.cos(a)
        w = L * 0.22
        mid = ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2)
        k.add(doc, layer, smooth_closed([base, (mid[0] + nx * w, mid[1] + ny * w), tip, (mid[0] - nx * w, mid[1] - ny * w)], 0.8),
              green if j % 2 else leaf2)
    k.add(doc, layer, polygon([(x - pw / 2, gy - h * 0.42), (x + pw / 2, gy - h * 0.42), (x + pw * 0.38, gy), (x - pw * 0.38, gy)]),
          k.c(3) if k.style != "line" else k.c(2))


def _bars(doc, k, x0, y0, w, h, vals, layer="Props", cols=None):
    """A bar chart inside the box (x0, y0, w, h)."""
    n = len(vals)
    gap = w / (n * 3 + 1)
    bw = gap * 2
    for i, v in enumerate(vals):
        bx = x0 + gap + i * (bw + gap)
        bh = h * v
        k.add(doc, layer, rounded_rect(bx, y0 + h - bh, bw, bh, min(bw * 0.18, bh / 2)), (cols or k.fill[1:])[i % len(cols or k.fill[1:])])


def _line_chart(doc, k, x0, y0, w, h, vals, layer="Props", col=None):
    pts = [(x0 + w * i / (len(vals) - 1), y0 + h * (1 - v)) for i, v in enumerate(vals)]
    k.line(doc, layer, pts, col=col or k.accent if not k.flat else col or k.accent, w=k.lw * 1.8)
    for p in pts:
        k.add(doc, layer, circle(p[0], p[1], k.lw * 2.2), "#FFFFFF")


def _donut(doc, k, cx, cy, r, layer="Props"):
    k.add(doc, layer, circle(cx, cy, r), k.c(1))
    a0 = -math.pi / 2
    for j, frac in enumerate((0.42, 0.33)):
        a1 = a0 + math.tau * frac
        pts = [(cx, cy)] + [(cx + math.cos(a0 + (a1 - a0) * t / 16) * r, cy + math.sin(a0 + (a1 - a0) * t / 16) * r) for t in range(17)]
        k.add(doc, layer, polygon(pts), k.c(2 + j))
        a0 = a1
    k.add(doc, layer, circle(cx, cy, r * 0.5), k.screen if k.style != "line" else "#FFFFFF")


def _window(doc, k, x, y, w, h, layer="Props", dots=True):
    """An app window: rounded panel with a top bar. Returns the content box."""
    r = min(w, h) * 0.05
    k.add(doc, layer, rounded_rect(x, y, w, h, r), "#FFFFFF")
    bar = h * 0.09
    k.add(doc, layer, rounded_rect(x, y, w, bar, r), k.c(1) if k.style != "color" else mix(k.accent, "#FFFFFF", 0.55))
    if dots:
        for j in range(3):
            doc.add(layer, Shape(circle(x + bar * (0.6 + 0.55 * j), y + bar / 2, bar * 0.16),
                                 fill=k.dark if k.style != "color" else ["#F2685B", "#F7C548", "#5FB37A"][j]))
    return x + w * 0.06, y + bar + h * 0.06, w * 0.88, h - bar - h * 0.12


def _text_lines(doc, k, x, y, w, n, gap, layer="Props", col=None):
    """Placeholder lines (no real words)."""
    for i in range(n):
        ww = w * (0.55 + 0.45 * ((i * 37) % 7) / 7)
        k.add(doc, layer, rounded_rect(x, y + i * gap, ww, gap * 0.42, gap * 0.21), col or (k.c(1) if k.style != "line" else "#DDE1EA"),
              stroke=False)


def _seat(doc, k, J, layer="Props", kind="chair"):
    """A chair or cube under a seated person (from the skeleton's seat anchor)."""
    sx, sy = J["_anchors"]["seat"]
    gy = J["_anchors"]["ground"][1]
    u = J["_u"]
    d = J["_d"]
    if kind == "cube":
        w = 26 * u
        k.add(doc, layer, rounded_rect(sx - w / 2, sy, w, gy - sy, 2 * u), k.c(2))
        return
    w = 22 * u
    k.add(doc, layer, rounded_rect(sx - w * 0.55, sy, w, 3.2 * u, 1.4 * u), k.c(3) if k.style != "line" else k.c(1))
    bx = sx - d * w * 0.5
    k.add(doc, layer, rounded_rect(bx - 1.6 * u, sy - 26 * u, 3.4 * u, 28 * u, 1.6 * u), k.c(3) if k.style != "line" else k.c(1))
    k.line(doc, layer, [(sx, sy + 3 * u), (sx, gy - 4 * u)], w=k.lw * 2.2)
    k.line(doc, layer, [(sx - 9 * u, gy - 1 * u), (sx + 9 * u, gy - 1 * u)], w=k.lw * 2.2)


def _wheelchair(doc, k, J):
    """A wheelchair under a person in the "wheelchair" pose: frame and far wheel behind, near wheel in front."""
    u, d = J["_u"], J["_d"]
    hp, gy, hand = J["hip"], J["_anchors"]["ground"][1], J["f_hand"]
    top = hp[1] - 1.5 * u                              # the wheel's top comes up to the hip, where the hands rest
    R = (gy - top) / 2
    cx, cy = hp[0] - d * 2.0 * u, gy - R
    frame = k.dark if k.style != "pastel" else mix(k.dark, "#FFFFFF", 0.25)
    seat_c = k.c(2) if k.style != "line" else k.c(1)
    tyre = mix(k.dark, "#000000", 0.2) if k.style != "pastel" else "#5A566B"
    def ring(layer, x, y, r, col, w):
        doc.add(layer, Shape(circle(x, y, r), stroke=col, width=w))
    # far wheel, push handle, backrest and seat (behind the person)
    fx, fy = cx + d * 4.5 * u, cy - 0.6 * u
    ring("Background", fx, fy, R - 1.1 * u, mix(tyre, k.bg, 0.35), 2.2 * u)
    bx = hp[0] - d * 7.5 * u
    sh_y = J["shoulder"][1]
    k.add(doc, "Background", rounded_rect(bx - 2.2 * u, sh_y + 2 * u, 4.4 * u, hp[1] - sh_y, 1.6 * u), seat_c)
    k.line(doc, "Background", [(bx, hp[1] + 2 * u), (bx, sh_y - 1 * u), (bx - d * 4.5 * u, sh_y - 1.5 * u)], col=frame, w=1.2 * u)
    sx0 = hp[0] - d * 8 * u
    k.add(doc, "Background", rounded_rect(min(sx0, sx0 + d * 18 * u), hp[1] + 3.5 * u, 18 * u, 3.0 * u, 1.4 * u), seat_c)
    # leg frame to a footrest under the front foot, and a small front caster
    an, toe = J["f_an"], J["f_toe"]
    fr_x = hp[0] + d * 11 * u
    foot_y = max(an[1], toe[1]) + 2.0 * u
    k.line(doc, "Background", [(fr_x, hp[1] + 4 * u), (an[0] - d * 1 * u, foot_y)], col=frame, w=1.2 * u)
    k.line(doc, "Background", [(an[0] - d * 2 * u, foot_y), (toe[0] + d * 2 * u, foot_y)], col=frame, w=1.3 * u)
    cs_x = an[0] - d * 2.5 * u
    k.line(doc, "Background", [(fr_x, hp[1] + 5 * u), (cs_x, gy - 5.5 * u), (cs_x, gy - 3.2 * u)], col=frame, w=1.1 * u)
    k.add(doc, "Background", circle(cs_x, gy - 3.2 * u, 3.2 * u), tyre)
    k.add(doc, "Background", circle(cs_x, gy - 3.2 * u, 1.0 * u), "#FFFFFF", stroke=False)
    # near wheel: tyre, hand rim, spokes and hub, over the person (the hand rests on the rim)
    for i in range(6):
        a = math.pi / 6 * i
        doc.add("Front", Shape(polygon([(cx - math.cos(a) * (R - 2.5 * u), cy - math.sin(a) * (R - 2.5 * u)),
                                        (cx + math.cos(a) * (R - 2.5 * u), cy + math.sin(a) * (R - 2.5 * u))], closed=False),
                               stroke=mix(frame, k.bg, 0.45), width=0.45 * u))
    ring("Front", cx, cy, R - 1.1 * u, tyre, 2.2 * u)
    ring("Front", cx, cy, R - 3.4 * u, frame, 0.8 * u)
    k.add(doc, "Front", circle(cx, cy, 2.2 * u), seat_c)


def _people(doc, k, rng, specs):
    """specs: [(x, ground, pose, facing, reach or None)] -> skeletons."""
    out = []
    for x, gy, pose, d, reach in specs:
        lk = k.look(rng)
        if isinstance(pose, str) and pose.startswith("sit"):
            lk["bag"] = "none"
        if rng.random() < 0.14:                        # older people too: grey hair, sometimes a walking stick
            P.make_elder(rng, lk)
            if pose in ("stand", "phone_look", "think") and reach is None and rng.random() < 0.5:
                pose = "cane"
        if pose == "wheelchair":
            lk["bag"] = "none"
        J = P.person(doc, x, gy, k.u * 100, pose, lk, d, layer="People", reach=reach, hold_col=k.dark, screen_col=k.screen)
        if pose == "wheelchair":
            _wheelchair(doc, k, J)
        out.append(J)
    return out


def _info(style, colors, bg):
    title, tags = SUBJECTS[style]
    return {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
            "tags": tags + ["people", "concept illustration", "flat illustration", "vector illustration", "characters",
                            "business", "modern", "web banner", "landing page"],
            "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 3,
            "ss_categories": ["People", "Business/Finance"] if style not in ("coding", "social", "search") else ["People", "Technology"]}


# ---------------------------------------------------------------- the scenes
def dashboard(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    flip = rng.random() < 0.5
    sw, sh = W * 0.44, H * 0.5
    sx = W * 0.5 - sw * 0.35 if not flip else W * 0.5 - sw * 0.65
    sy = H * 0.12
    cx, cy, cw, ch = _window(doc, k, sx, sy, sw, sh)
    _bars(doc, k, cx, cy + ch * 0.45, cw * 0.48, ch * 0.55, [rng.uniform(0.3, 1) for _ in range(5)])
    _donut(doc, k, cx + cw * 0.78, cy + ch * 0.28, ch * 0.26)
    _line_chart(doc, k, cx + cw * 0.56, cy + ch * 0.62, cw * 0.42, ch * 0.32, [rng.uniform(0.1, 0.9) for _ in range(5)])
    _text_lines(doc, k, cx, cy, cw * 0.4, 3, ch * 0.11)
    # stand: one points at the screen, one holds a tablet
    left = sx - W * 0.08 if not flip else sx + sw + W * 0.08
    tgt = (sx + sw * 0.08, cy + ch * 0.62) if not flip else (sx + sw * 0.92, cy + ch * 0.5)
    other = sx + sw + W * 0.1 if not flip else sx - W * 0.1
    _people(doc, k, rng, [(left, gy, "stand", 1 if not flip else -1, {"f": tgt}),
                          (other, gy, rng.choice(["tablet", "laptop_stand", "cross_arms"]), -1 if not flip else 1, None)])
    _sparkles(doc, k, rng, W, H, avoid=[(sx, sy, sx + sw, sy + sh)])
    return doc, _info("dashboard", k.fill, k.bg)


def shopping(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    pw, ph = H * 0.38, H * 0.72
    px = W * 0.5 - pw / 2
    py = gy - ph - H * 0.02
    k.add(doc, "Props", rounded_rect(px, py, pw, ph, pw * 0.14), k.dark)
    ix, iy, iw, ih = px + pw * 0.06, py + pw * 0.08, pw * 0.88, ph - pw * 0.16
    k.add(doc, "Props", rounded_rect(ix, iy, iw, ih, pw * 0.1), "#FFFFFF")
    for j in range(2):                               # two product cards and a buy button
        by = iy + ih * (0.08 + 0.4 * j)
        k.add(doc, "Props", rounded_rect(ix + iw * 0.08, by, iw * 0.84, ih * 0.34, iw * 0.05), k.c(1 + j))
        k.add(doc, "Props", rounded_rect(ix + iw * 0.14, by + ih * 0.05, iw * 0.3, ih * 0.22, iw * 0.04), "#FFFFFF")
        _text_lines(doc, k, ix + iw * 0.5, by + ih * 0.07, iw * 0.34, 3, ih * 0.06, col="#FFFFFF")
    btn = (ix + iw * 0.2, iy + ih * 0.86, iw * 0.6, ih * 0.08)
    k.add(doc, "Props", rounded_rect(*btn, btn[3] / 2), k.c(3))
    # someone taps the phone, someone carries a parcel, bags float around
    _people(doc, k, rng, [(px - W * 0.12, gy, "stand", 1, {"f": (px + pw * 0.2, btn[1] + btn[3] / 2)}),
                          (px + pw + W * 0.2, gy, "carry", -1, None)])
    for j in range(rng.randint(2, 3)):                # shopping bags
        bx = W * rng.uniform(0.05, 0.15) if j < 2 else W * rng.uniform(0.78, 0.86)
        by = H * (rng.uniform(0.12, 0.42) if j < 2 else rng.uniform(0.08, 0.16))
        bw = H * 0.08
        k.add(doc, "Decor", rounded_rect(bx, by, bw, bw * 1.1, bw * 0.08), k.c(1 + j))
        k.line(doc, "Decor", [(bx + bw * 0.28, by), (bx + bw * 0.3, by - bw * 0.32), (bx + bw * 0.7, by - bw * 0.32), (bx + bw * 0.72, by)])
    _sparkles(doc, k, rng, W, H, avoid=[(px, py, px + pw, py + ph)])
    return doc, _info("shopping", k.fill, k.bg)


def remote_work(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    d = rng.choice((1, -1))
    u = k.u
    # window on the wall
    wx, wy, ww, wh = (W * 0.58 if d == 1 else W * 0.12), H * 0.12, W * 0.28, H * 0.3
    k.add(doc, "Background", rounded_rect(wx, wy, ww, wh, H * 0.01), k.screen if k.style != "line" else "#FFFFFF")
    # the view outside: a sun, a cloud and soft hills, cut to the window
    hill = mix(k.c(2), "#FFFFFF", 0.45) if k.variant not in ("monoline", "sketch") else "#FFFFFF"
    hp_ = [(wx, wy + wh * 0.72), (wx + ww * 0.3, wy + wh * 0.6), (wx + ww * 0.62, wy + wh * 0.74), (wx + ww, wy + wh * 0.58),
           (wx + ww, wy + wh), (wx, wy + wh)]
    k.add(doc, "Background", polygon(hp_), hill, stroke=k.style == "line")
    k.add(doc, "Background", circle(wx + ww * 0.75, wy + wh * 0.28, wh * 0.09), "#F6C744" if k.variant not in ("monoline", "sketch", "silhouette") else k.c(1),
          stroke=k.style == "line")
    doc.add("Background", Shape(rounded_rect(wx, wy, ww, wh, H * 0.01), stroke=k.ink if not k.flat else mix(k.accent, "#000000", 0.3), width=k.lw))
    k.line(doc, "Background", [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)])
    k.line(doc, "Background", [(wx, wy + wh / 2), (wx + ww, wy + wh / 2)])
    # desk
    dx = W * 0.5 + d * W * 0.08
    top = gy - 40 * u
    dw = W * 0.36
    k.add(doc, "Props", rounded_rect(dx - dw / 2, top, dw, 3.2 * u, 1.2 * u), k.c(3) if k.style != "line" else k.c(1))
    for sx in (dx - dw * 0.44, dx + dw * 0.44):
        k.line(doc, "Props", [(sx, top + 3 * u), (sx, gy)], w=k.lw * 2.4)
    # laptop on the desk, facing the person
    lx = dx + d * dw * 0.12
    lw_ = 26 * u
    k.add(doc, "Front", polygon([(lx - lw_ / 2, top), (lx + lw_ / 2, top), (lx + lw_ / 2 + d * 0 - d * 4 * u, top - 18 * u),
                                 (lx - lw_ / 2 - d * 4 * u, top - 18 * u)]), k.dark)
    k.add(doc, "Front", rounded_rect(lx - lw_ * 0.62, top - 1.6 * u, lw_ * 1.24, 1.8 * u, 0.8 * u), k.c(1))
    # the person sits on a chair in front of the desk, hands on the keyboard
    px = dx - d * dw * 0.36
    keys = (lx - d * lw_ * 0.45, top - 2.4 * u)
    J = _people(doc, k, rng, [(px, gy, "sit_type", d, {"f": keys, "b": (keys[0] - d * 3 * u, keys[1] + 0.5 * u)})])[0]
    _seat(doc, k, J, layer="Background")
    _plant(doc, k, rng, dx + d * dw * 0.36, top, H * 0.16, layer="Props")
    # a desk lamp
    lpx = dx + d * dw * 0.3
    k.line(doc, "Props", [(lpx, top), (lpx - d * 6 * u, top - 16 * u), (lpx + d * 2 * u, top - 26 * u)], w=k.lw * 1.8)
    k.add(doc, "Props", polygon([(lpx + d * 2 * u, top - 30 * u), (lpx + d * 10 * u, top - 24 * u), (lpx + d * 3 * u, top - 20 * u)]), k.c(2))
    k.add(doc, "Props", rounded_rect(lpx - 4 * u, top - 1.5 * u, 8 * u, 1.5 * u, 0.7 * u), k.c(2))
    _sparkles(doc, k, rng, W, H, n=4, avoid=[(wx, wy, wx + ww, wy + wh)])
    return doc, _info("remote_work", k.fill, k.bg)


def presentation(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    d = rng.choice((1, -1))
    bw, bh = W * 0.36, H * 0.42
    bx = W * 0.5 - bw / 2 + d * W * 0.12
    by = H * 0.12
    k.add(doc, "Props", rounded_rect(bx, by, bw, bh, H * 0.012), "#FFFFFF")
    for sx in (bx + bw * 0.25, bx + bw * 0.75):        # easel legs
        k.line(doc, "Background", [(sx, by + bh), (sx - (bw * 0.06 if sx < bx + bw / 2 else -bw * 0.06), gy)], w=k.lw * 2.2)
    cx, cy, cw, ch = bx + bw * 0.08, by + bh * 0.12, bw * 0.84, bh * 0.76
    if rng.random() < 0.5:
        _bars(doc, k, cx, cy + ch * 0.3, cw * 0.55, ch * 0.7, [0.35, 0.55, 0.45, 0.8])
        _donut(doc, k, cx + cw * 0.8, cy + ch * 0.55, ch * 0.28)
    else:
        _line_chart(doc, k, cx, cy + ch * 0.25, cw, ch * 0.7, [0.2, 0.45, 0.35, 0.7, 0.9])
    _text_lines(doc, k, cx, cy, cw * 0.4, 2, ch * 0.12)
    # the speaker points at the board from beside it; two listeners sit facing it
    sx = bx + (bw + W * 0.07 if d == 1 else -W * 0.07)
    tgt = (bx + bw * (0.85 if d == 1 else 0.15), cy + ch * 0.4)
    au = [W * 0.5 - d * W * 0.2, W * 0.5 - d * W * 0.39]
    wc = rng.random() < 0.35                          # sometimes one listener uses a wheelchair
    J = _people(doc, k, rng, [(sx, gy, "stand", -d, {"f": tgt}),
                              (au[0], gy, "sit", d, None), (au[1], gy, "wheelchair" if wc else "sit_relax", d, None)])
    for j in J[1:3 if not wc else 2]:
        _seat(doc, k, j, layer="Background")
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(bx, by, bx + bw, by + bh)])
    return doc, _info("presentation", k.fill, k.bg)


def _piece(cx, cy, s, knobs):
    """A puzzle piece (square with round knobs/holes): knobs = (top, right, bottom, left), 1 out, -1 in, 0 flat."""
    pts = []
    h = s / 2
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
    for e in range(4):
        (x0, y0), (x1, y1) = corners[e], corners[(e + 1) % 4]
        nx, ny = (y1 - y0) / s, -(x1 - x0) / s
        for t in (0.0, 0.36):
            pts.append((cx + x0 + (x1 - x0) * t, cy + y0 + (y1 - y0) * t))
        if knobs[e]:
            mx, my = x0 + (x1 - x0) * 0.5, y0 + (y1 - y0) * 0.5
            o = knobs[e] * s * 0.2
            for a in range(9):
                aa = math.pi * a / 8
                tx, ty = (x1 - x0) / s, (y1 - y0) / s
                px = mx - tx * math.cos(aa) * s * 0.14 + nx * (o * 0.5 + math.sin(aa) * o)
                py = my - ty * math.cos(aa) * s * 0.14 + ny * (o * 0.5 + math.sin(aa) * o)
                pts.append((cx + px, cy + py))
        pts.append((cx + x0 + (x1 - x0) * 0.64, cy + y0 + (y1 - y0) * 0.64))
    return polygon(pts)


def teamwork(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    s = H * 0.2
    cx, cy = W * 0.5, H * 0.36
    knobs = [(0, 1, -1, 0), (0, 0, 1, -1), (1, 1, 0, 0), (-1, 0, 0, -1)]
    offs = [(-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.62, 0.62)]   # the last piece is still being placed
    for j, ((ox, oy), kn) in enumerate(zip(offs, knobs)):
        k.add(doc, "Props", _piece(cx + ox * s, cy + oy * s, s, kn), k.c(1 + j))
    # three people: two reach up to hold the pieces, one carries the last one in
    _people(doc, k, rng, [(cx - s * 1.65, gy, "stand", 1, {"f": (cx - s * 0.95, cy + s * 0.2)}),
                          (cx + s * 1.75, gy, "stand", -1, {"f": (cx + s * 1.05, cy + s * 0.55)}),
                          (cx - s * 0.1, gy, "point_up", rng.choice((1, -1)), None)])
    _sparkles(doc, k, rng, W, H, avoid=[(cx - s * 1.2, cy - s * 1.2, cx + s * 1.3, cy + s * 1.3)])
    return doc, _info("teamwork", k.fill, k.bg)


def success(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    n = 4
    bw = W * 0.08
    x0 = W * 0.5 - (n * bw + (n - 1) * bw * 0.45) / 2
    tops = []
    for i in range(n):
        h = H * (0.14 + 0.1 * i)
        x = x0 + i * bw * 1.45
        k.add(doc, "Props", rounded_rect(x, gy - h, bw, h, bw * 0.12), k.c(1 + i))
        tops.append((x + bw / 2, gy - h))
    # an arrow sweeping up past the tallest bar
    pts = [(x0 - bw * 0.4, gy - H * 0.12), (tops[1][0], tops[1][1] - H * 0.08), (tops[2][0], tops[2][1] - H * 0.04),
           (tops[3][0] + bw * 0.9, tops[3][1] - H * 0.2)]
    k.line(doc, "Front", pts, col=k.dark if k.style != "color" else k.accent, w=k.lw * 3.2)
    ax, ay = pts[-1]
    k.add(doc, "Front", polygon([(ax + H * 0.03, ay - H * 0.03), (ax - H * 0.04, ay - H * 0.005), (ax + H * 0.005, ay + H * 0.04)]),
          k.dark if k.style != "color" else k.accent)
    # someone celebrates on top of the tallest bar, someone cheers from the floor
    k.u *= 0.62
    _people(doc, k, rng, [(tops[3][0], tops[3][1], "celebrate", -1, None)])
    k.u /= 0.62
    _people(doc, k, rng, [(x0 - W * 0.12, gy, rng.choice(["thumbs_up", "wave", "point_up"]), 1, None)])
    _sparkles(doc, k, rng, W, H, avoid=[(x0, tops[3][1] - H * 0.3, x0 + n * bw * 1.45, gy)])
    return doc, _info("success", k.fill, k.bg)


def _bubble(doc, k, x, y, w, h, tail, col, layer="Decor", dots=False):
    path = smooth_closed([(x, y + h * 0.5), (x + w * 0.08, y), (x + w * 0.92, y), (x + w, y + h * 0.5), (x + w * 0.92, y + h),
                          (x + w * (0.3 if tail < 0 else 0.78), y + h), (x + w * (0.18 if tail < 0 else 0.9), y + h * 1.35),
                          (x + w * (0.2 if tail < 0 else 0.66), y + h), (x + w * 0.08, y + h)], 0.35)
    k.add(doc, layer, path, col)
    if dots:
        for j in range(3):
            doc.add(layer, Shape(circle(x + w * (0.32 + 0.18 * j), y + h * 0.5, h * 0.09), fill=k.dark if luminance(col) > 0.5 else "#FFFFFF"))
    else:
        _text_lines(doc, k, x + w * 0.14, y + h * 0.28, w * 0.66, 2, h * 0.26, layer=layer,
                    col=mix(col, "#000000", 0.2) if luminance(col) > 0.4 else mix(col, "#FFFFFF", 0.5))


def support(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    floor = rng.random() < 0.35
    J = _people(doc, k, rng, [(W * 0.3, gy, "phone_call", 1, None), (W * 0.7, gy, "sit_floor" if floor else "sit_laptop", -1, None)])
    if not floor:
        _seat(doc, k, J[1], layer="Background", kind="cube")
    _bubble(doc, k, W * 0.34, H * 0.12, W * 0.18, H * 0.11, -1, k.c(1), dots=True)
    _bubble(doc, k, W * 0.5, H * 0.26, W * 0.2, H * 0.12, 1, k.c(2))
    _bubble(doc, k, W * 0.38, H * 0.42, W * 0.14, H * 0.09, -1, k.c(3) if len(k.fill) > 3 else k.c(1), dots=True)
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(W * 0.32, H * 0.1, W * 0.72, H * 0.55)])
    return doc, _info("support", k.fill, k.bg)


def search(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    d = rng.choice((1, -1))
    # documents / browser cards behind
    for j in range(3):
        x = W * 0.5 - d * W * (0.02 + 0.08 * j) - W * 0.11
        y = H * (0.14 + 0.06 * j)
        cx, cy, cw, ch = _window(doc, k, x, y, W * 0.22, H * 0.28, layer="Background", dots=j == 2)
        _text_lines(doc, k, cx, cy, cw, 4, ch * 0.2, layer="Background")
    # a big magnifier held up by one person
    mx, my, mr = W * 0.5 + d * W * 0.06, H * 0.36, H * 0.12
    hx = mx + d * mr * 1.5
    hy = my + mr * 1.5
    k.add(doc, "Front", polygon([(mx + d * mr * 0.66, my + mr * 0.66), (mx + d * mr * 0.8, my + mr * 0.52),
                                 (hx + d * mr * 0.12, hy - mr * 0.12), (hx - d * mr * 0.12, hy + mr * 0.12)]), k.dark)
    k.add(doc, "Front", circle(mx, my, mr * 1.12), k.c(2) if k.style != "line" else k.c(1))
    k.add(doc, "Front", circle(mx, my, mr * 0.9), mix(k.screen, "#FFFFFF", 0.4))
    k.line(doc, "Front", [(mx - mr * 0.5, my - mr * 0.2), (mx - mr * 0.2, my - mr * 0.52)], col="#FFFFFF", w=k.lw * 2.5)
    J = _people(doc, k, rng, [(hx + d * W * 0.1, gy, "stand", -d, {"f": (hx, hy), "b": (hx + d * mr * 0.12, hy + mr * 0.2), "stay": True}),
                              (W * 0.5 - d * W * 0.3, gy, "read", d, None)])
    _plant(doc, k, rng, W * 0.5 - d * W * 0.42, gy, H * 0.18)
    _sparkles(doc, k, rng, W, H, n=5)
    return doc, _info("search", k.fill, k.bg)


def coding(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    d = rng.choice((1, -1))
    wx, wy, ww, wh = W * 0.5 - W * 0.2 + d * W * 0.08, H * 0.1, W * 0.4, H * 0.46
    cx, cy, cw, ch = _window(doc, k, wx, wy, ww, wh)
    cols = k.fill[1:] or [k.accent]
    for i in range(7):                                  # coloured code lines with indents
        ind = [0, 1, 2, 2, 1, 2, 0][i]
        x = cx + cw * 0.08 * ind
        y = cy + i * ch * 0.13
        for j, frac in enumerate((0.18, 0.32, 0.14)[: 1 + (i * 7 + j if False else i) % 3]):
            k.add(doc, "Props", rounded_rect(x, y, cw * frac, ch * 0.06, ch * 0.03), cols[(i + j) % len(cols)], stroke=False)
            x += cw * (frac + 0.03)
    # </> badge
    bx, by = wx + (ww if d == -1 else 0) - W * 0.03, wy + wh * 0.7
    k.add(doc, "Front", circle(bx, by, H * 0.06), k.c(2))
    for sgn in (-1, 1):
        k.line(doc, "Front", [(bx + sgn * H * 0.012, by - H * 0.022), (bx + sgn * H * 0.032, by), (bx + sgn * H * 0.012, by + H * 0.022)],
               col="#FFFFFF", w=k.lw * 2)
    J = _people(doc, k, rng, [(W * 0.5 - d * W * 0.32, gy, "sit_laptop", d, None),
                              (wx + (ww + W * 0.055 if d == 1 else -W * 0.055), gy, "stand", -d,
                               {"f": (wx + (ww * 0.9 if d == 1 else ww * 0.1), cy + ch * 0.35)})])
    _seat(doc, k, J[0], layer="Background", kind="cube")
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(wx, wy, wx + ww, wy + wh)])
    return doc, _info("coding", k.fill, k.bg)


def _heart(cx, cy, r):
    pts = []
    for i in range(40):
        t = math.tau * i / 40
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    return polygon(pts)


def social(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    pw, ph = H * 0.36, H * 0.68
    px, py = W * 0.5 - pw / 2, gy - ph - H * 0.03
    k.add(doc, "Props", rounded_rect(px, py, pw, ph, pw * 0.14), k.dark)
    ix, iy, iw, ih = px + pw * 0.06, py + pw * 0.08, pw * 0.88, ph - pw * 0.16
    k.add(doc, "Props", rounded_rect(ix, iy, iw, ih, pw * 0.1), "#FFFFFF")
    k.add(doc, "Props", circle(ix + iw * 0.18, iy + ih * 0.08, iw * 0.08), k.c(2))
    _text_lines(doc, k, ix + iw * 0.32, iy + ih * 0.05, iw * 0.5, 2, ih * 0.035)
    k.add(doc, "Props", rounded_rect(ix + iw * 0.08, iy + ih * 0.16, iw * 0.84, ih * 0.42, iw * 0.05), k.c(1))
    k.add(doc, "Props", polygon([(ix + iw * 0.12, iy + ih * 0.55), (ix + iw * 0.4, iy + ih * 0.3), (ix + iw * 0.6, iy + ih * 0.46),
                                 (ix + iw * 0.72, iy + ih * 0.38), (ix + iw * 0.88, iy + ih * 0.55)]), k.c(3) if len(k.fill) > 3 else k.c(2))
    _text_lines(doc, k, ix + iw * 0.08, iy + ih * 0.64, iw * 0.84, 3, ih * 0.06)
    # floating likes
    hearts = [(px - W * 0.05, py + ph * 0.2, H * 0.05), (px + pw + W * 0.06, py + ph * 0.1, H * 0.06), (px + pw + W * 0.02, py + ph * 0.45, H * 0.035)]
    for j, (x, y, r) in enumerate(hearts):
        k.add(doc, "Decor", rounded_rect(x - r * 1.3, y - r * 1.2, r * 2.6, r * 2.4, r * 0.6), k.c(1 + j))
        k.add(doc, "Decor", _heart(x, y, r * 0.8), "#FFFFFF" if k.style != "line" else k.accent, stroke=False)
    _people(doc, k, rng, [(px - W * 0.15, gy, rng.choice(["phone_look", "wave", "walk_phone"]), 1, None),
                          (px + pw + W * 0.15, gy, "stand", -1, {"f": (px + pw * 0.85, py + ph * 0.6)})])
    _sparkles(doc, k, rng, W, H, avoid=[(px, py, px + pw, py + ph)])
    return doc, _info("social", k.fill, k.bg)


def learning(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    d = rng.choice((1, -1))
    wx, wy, ww, wh = W * 0.5 - W * 0.21 + d * W * 0.06, H * 0.1, W * 0.42, H * 0.44
    cx, cy, cw, ch = _window(doc, k, wx, wy, ww, wh)
    k.add(doc, "Props", rounded_rect(cx, cy, cw, ch * 0.7, ch * 0.04), k.c(1))
    px_, py_, pr = cx + cw / 2, cy + ch * 0.35, ch * 0.16                  # a play button
    k.add(doc, "Props", circle(px_, py_, pr), k.c(2))
    k.add(doc, "Props", polygon([(px_ - pr * 0.3, py_ - pr * 0.45), (px_ + pr * 0.5, py_), (px_ - pr * 0.3, py_ + pr * 0.45)]), "#FFFFFF", stroke=False)
    k.add(doc, "Props", rounded_rect(cx, cy + ch * 0.8, cw, ch * 0.06, ch * 0.03), k.c(1), stroke=False)
    k.add(doc, "Props", rounded_rect(cx, cy + ch * 0.8, cw * rng.uniform(0.3, 0.7), ch * 0.06, ch * 0.03), k.c(2), stroke=False)
    # a few books stacked on the floor
    bx = wx + ww / 2                                   # under the screen, clear of both people
    for i in range(3):
        bw_, bh_ = W * (0.1 - 0.012 * i), H * 0.035
        k.add(doc, "Props", rounded_rect(bx - bw_ / 2 + (i % 2) * W * 0.006, gy - bh_ * (i + 1), bw_, bh_, bh_ * 0.2), k.c(1 + i % 3))
    J = _people(doc, k, rng, [(W * 0.5 - d * W * 0.33, gy, "sit_laptop", d, None),
                              (wx + (ww + W * 0.05 if d == 1 else -W * 0.05), gy, rng.choice(["point", "present"]), -d, None)])
    _seat(doc, k, J[0], layer="Background", kind=rng.choice(["chair", "cube"]))
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(wx, wy, wx + ww, wy + wh)])
    return doc, _info("learning", k.fill, k.bg)


def calendar(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    d = rng.choice((1, -1))
    cw_, chh = W * 0.38, H * 0.5
    x0, y0 = W * 0.5 - cw_ / 2 + d * W * 0.05, H * 0.08
    k.add(doc, "Props", rounded_rect(x0, y0, cw_, chh, cw_ * 0.04), "#FFFFFF")
    k.add(doc, "Props", rounded_rect(x0, y0, cw_, chh * 0.16, cw_ * 0.04), k.c(2))
    for j in (0.25, 0.75):                              # binder rings
        k.add(doc, "Props", rounded_rect(x0 + cw_ * j - cw_ * 0.015, y0 - chh * 0.05, cw_ * 0.03, chh * 0.1, cw_ * 0.015), k.dark)
    gx, gy0 = x0 + cw_ * 0.07, y0 + chh * 0.24
    cell = (cw_ * 0.86) / 7
    marks = rng.sample(range(28), 4)
    for i in range(28):
        r_, c_ = divmod(i, 7)
        cx_, cy_ = gx + c_ * cell + cell / 2, gy0 + r_ * cell * 1.05 + cell / 2
        if i in marks:
            k.add(doc, "Props", circle(cx_, cy_, cell * 0.36), k.c(1 + marks.index(i) % 3), stroke=False)
        else:
            k.add(doc, "Props", rounded_rect(cx_ - cell * 0.18, cy_ - cell * 0.06, cell * 0.36, cell * 0.12, cell * 0.06),
                  mix(k.dark, "#FFFFFF", 0.75), stroke=False)
    # a check mark badge
    bx, by = x0 + (cw_ if d == 1 else 0), y0 + chh * 0.9
    k.add(doc, "Front", circle(bx, by, H * 0.055), k.c(3) if len(k.fill) > 3 else k.c(2))
    k.line(doc, "Front", [(bx - H * 0.022, by), (bx - H * 0.005, by + H * 0.018), (bx + H * 0.025, by - H * 0.017)], col="#FFFFFF", w=k.lw * 2.2)
    _people(doc, k, rng, [(x0 - W * 0.06 if d == 1 else x0 + cw_ + W * 0.06, gy, "stand", d,
                           {"f": (x0 + cw_ * (0.2 if d == 1 else 0.8), gy0 + cell * 1.5)}),
                          (W * 0.5 + d * W * 0.36, gy, rng.choice(["tablet", "cross_arms", "think"]), -d, None)])
    _plant(doc, k, rng, W * 0.5 - d * W * 0.44, gy, H * 0.16)
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(x0, y0, x0 + cw_, y0 + chh)])
    return doc, _info("calendar", k.fill, k.bg)


def email(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    ew, eh = W * 0.34, H * 0.36
    ex_, ey_ = W * 0.5 - ew / 2, H * 0.18
    k.add(doc, "Props", rounded_rect(ex_, ey_, ew, eh, ew * 0.04), k.c(1))
    # the letter sticking out
    k.add(doc, "Props", rounded_rect(ex_ + ew * 0.1, ey_ - eh * 0.28, ew * 0.8, eh * 0.75, ew * 0.03), "#FFFFFF")
    _text_lines(doc, k, ex_ + ew * 0.18, ey_ - eh * 0.18, ew * 0.64, 3, eh * 0.11)
    k.add(doc, "Props", polygon([(ex_, ey_ + eh * 0.12), (ex_ + ew / 2, ey_ + eh * 0.58), (ex_ + ew, ey_ + eh * 0.12),
                                 (ex_ + ew, ey_ + eh), (ex_, ey_ + eh)]), k.c(2))
    k.add(doc, "Props", polygon([(ex_, ey_ + eh), (ex_ + ew / 2, ey_ + eh * 0.52), (ex_ + ew, ey_ + eh)]),
          mix(k.c(2), "#000000", 0.1) if k.style != "line" else k.c(1))
    # notification badge and flying envelopes
    k.add(doc, "Front", circle(ex_ + ew, ey_ + eh * 0.12, H * 0.045), k.c(3) if len(k.fill) > 3 else k.dark)
    for j, (x, y, sc) in enumerate([(W * 0.2, H * 0.16, 0.5), (W * 0.82, H * 0.3, 0.42)]):
        w_, h_ = ew * sc * 0.5, eh * sc * 0.5
        k.add(doc, "Decor", rounded_rect(x - w_ / 2, y - h_ / 2, w_, h_, w_ * 0.06), "#FFFFFF")
        k.line(doc, "Decor", [(x - w_ / 2, y - h_ / 2), (x, y + h_ * 0.08), (x + w_ / 2, y - h_ / 2)], w=k.lw)
    _people(doc, k, rng, [(W * 0.18, gy, rng.choice(["phone_look", "walk_phone", "tablet"]), 1, None),
                          (W * 0.82, gy, "stand", -1, {"f": (ex_ + ew * 0.95, ey_ + eh * 0.8)})])
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(ex_, ey_ - eh * 0.3, ex_ + ew, ey_ + eh)])
    return doc, _info("email", k.fill, k.bg)


def finance(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    d = rng.choice((1, -1))
    gold, gold2 = ("#F2C94C", "#D9A92E") if k.style not in ("line", "mono") else (k.c(1), k.c(2))
    # coin stacks rising
    base_x = W * 0.5 - d * W * 0.02
    for j, n in enumerate((3, 5, 7)):
        x = base_x + d * (j - 1) * W * 0.09
        for i in range(n):
            y = gy - H * 0.035 * (i + 1)
            k.add(doc, "Props", ellipse(x, y + H * 0.012, W * 0.04, H * 0.016), gold2)
            k.add(doc, "Props", ellipse(x, y, W * 0.04, H * 0.016), gold)
    # a piggy bank (self-drawn: round body, snout, ear, legs, coin slot)
    pxb, pyb, pr = W * 0.5 + d * W * 0.24, gy - H * 0.17, H * 0.13
    pig = k.c(1) if k.style != "line" else "#FFFFFF"
    for sx in (-0.5, 0.45):
        k.add(doc, "Props", rounded_rect(pxb + sx * pr - pr * 0.12, pyb + pr * 0.55, pr * 0.24, pr * 0.55, pr * 0.08), pig)
    k.add(doc, "Props", ellipse(pxb, pyb, pr * 1.2, pr), pig)
    k.add(doc, "Props", ellipse(pxb + d * pr * 1.15, pyb + pr * 0.05, pr * 0.22, pr * 0.28), mix(pig, "#000000", 0.08))
    k.add(doc, "Props", polygon([(pxb + d * pr * 0.3, pyb - pr * 0.85), (pxb + d * pr * 0.65, pyb - pr * 1.15), (pxb + d * pr * 0.7, pyb - pr * 0.7)]), pig)
    k.add(doc, "Props", rounded_rect(pxb - pr * 0.3, pyb - pr * 0.78, pr * 0.6, pr * 0.1, pr * 0.05), k.dark, stroke=False)
    # a coin dropping in
    k.add(doc, "Front", circle(pxb, pyb - pr * 1.35, pr * 0.22), gold)
    _people(doc, k, rng, [(W * 0.5 - d * W * 0.34, gy, rng.choice(["thumbs_up", "celebrate", "point"]), d, None)])
    _sparkles(doc, k, rng, W, H, n=6)
    return doc, _info("finance", k.fill, k.bg)


def _star(cx, cy, r, inner=0.45):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + math.pi * i / 5
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return polygon(pts)


def _box(doc, k, x, y, w, h, layer="Props", col=None):
    """A parcel: box, a darker side and a tape strip."""
    col = col or ("#D9A46A" if k.style in ("color", "pastel", "retro") and k.variant != "memphis" else k.c(2))
    k.add(doc, layer, rounded_rect(x, y, w, h, w * 0.04), col)
    k.add(doc, layer, rect(x + w * 0.42, y, w * 0.16, h), mix(col, "#FFFFFF", 0.35), stroke=False)
    k.add(doc, layer, rect(x, y, w, h * 0.12), mix(col, "#000000", 0.12), stroke=False)


def meeting(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    u = k.u
    d = rng.choice((1, -1))
    # a chart on the wall
    wx, wy, ww, wh = W * 0.5 + d * W * 0.2 - W * 0.14, H * 0.08, W * 0.28, H * 0.3
    cx, cy, cw, ch = _window(doc, k, wx, wy, ww, wh, layer="Background")
    _bars(doc, k, cx + cw * 0.05, cy + ch * 0.15, cw * 0.45, ch * 0.75, [0.4, 0.65, 0.5, 0.9], layer="Background")
    _donut(doc, k, cx + cw * 0.78, cy + ch * 0.5, ch * 0.36, layer="Background")
    # two people sitting at the table, one on each side, and one standing at the end
    tc = W * 0.5 - d * W * 0.14
    tx0, tx1 = tc - W * 0.2, tc + W * 0.2
    ty = gy - 38 * u
    J = _people(doc, k, rng, [(tx0 - 4 * u, gy, "sit_type", 1, {"f": (tx0 + 15 * u, ty - 1 * u), "b": (tx0 + 18 * u, ty - 0.5 * u)}),
                              (tx1 + 4 * u, gy, "sit_type", -1, {"f": (tx1 - 15 * u, ty - 1 * u), "b": (tx1 - 18 * u, ty - 0.5 * u)})])
    for j in J:
        _seat(doc, k, j, layer="Background")
    k.add(doc, "Front", rounded_rect(tx0 + 6 * u, ty, tx1 - tx0 - 12 * u, 3.4 * u, 1.4 * u), k.c(3) if len(k.fill) > 3 else k.c(1))
    for lx in (tx0 + 14 * u, tx1 - 14 * u):
        k.add(doc, "Front", rect(lx - 1.2 * u, ty + 3.4 * u, 2.4 * u, gy - ty - 3.4 * u), k.dark, stroke=False)
    # laptops and a cup on the table
    for x_, dd in ((tx0 + 20 * u, 1), (tx1 - 20 * u, -1)):
        k.add(doc, "Front", polygon([(x_ - dd * 6 * u, ty), (x_ + dd * 4 * u, ty), (x_ + dd * 1 * u, ty - 11 * u), (x_ - dd * 9 * u, ty - 11 * u)]), k.dark)
    k.add(doc, "Front", rounded_rect(tc - 2.5 * u, ty - 6 * u, 5 * u, 6 * u, 1 * u), k.c(2))
    _people(doc, k, rng, [(wx + (ww + W * 0.06 if d == 1 else -W * 0.06), gy, "stand", -d, {"f": (wx + ww * (0.85 if d == 1 else 0.15), wy + wh * 0.65)})])
    _sparkles(doc, k, rng, W, H, n=4, avoid=[(wx, wy, wx + ww, wy + wh)])
    return doc, _info("meeting", k.fill, k.bg)


def travel(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    u = k.u
    d = rng.choice((1, -1))
    # a dotted route with a map pin and a small plane
    pts = [(W * 0.5 - d * W * 0.35, H * 0.3), (W * 0.5 - d * W * 0.1, H * 0.12), (W * 0.5 + d * W * 0.2, H * 0.22), (W * 0.5 + d * W * 0.36, H * 0.1)]
    for i in range(24):
        t = i / 23
        seg = min(int(t * 3), 2)
        f = t * 3 - seg
        x = pts[seg][0] + (pts[seg + 1][0] - pts[seg][0]) * f
        y = pts[seg][1] + (pts[seg + 1][1] - pts[seg][1]) * f
        if i % 2 == 0:
            doc.add("Decor", Shape(circle(x, y, 0.7 * u), fill=k.dark))
    px, py = pts[0]
    q = 2.0
    k.add(doc, "Decor", smooth_closed([(px, py + 9 * u * q), (px - 5.5 * u * q, py - 1 * u * q), (px - 4 * u * q, py - 6.5 * u * q), (px, py - 8.5 * u * q),
                                       (px + 4 * u * q, py - 6.5 * u * q), (px + 5.5 * u * q, py - 1 * u * q)], 0.3), k.c(2))
    k.add(doc, "Decor", circle(px, py - 2.8 * u * q, 2.1 * u * q), "#FFFFFF", stroke=False)
    ax, ay = pts[-1]
    u = k.u * 2.2                                      # a bigger plane
    half = [(8, 0), (6.5, -1.1), (1.5, -1.3), (-2.5, -8), (-4.6, -8), (-3, -1.3), (-6.5, -1.2), (-8.2, -3.8), (-9.6, -3.8), (-8.8, -0.6)]
    shape_ = half + [(a, -b) for a, b in reversed(half)]
    rot = -0.35                                        # climbing a little
    plane = [(ax + d * (a * math.cos(rot) - b * math.sin(rot)) * u, ay + (a * math.sin(rot) + b * math.cos(rot)) * u) for a, b in shape_]
    k.add(doc, "Decor", polygon(plane), k.c(1) if k.style != "line" else "#FFFFFF")
    u = k.u
    # the suitcase rolls behind the walker; the back hand holds its handle
    wxp = W * 0.5 + d * W * 0.05
    sw, sh = 17 * u, 24 * u
    sx = wxp - d * 17 * u - sw / 2
    sy = gy - sh - 2.5 * u
    k.add(doc, "Props", rounded_rect(sx + sw * 0.4, sy - 14 * u, 1.4 * u, 14 * u, 0.6 * u), k.dark, stroke=False)
    k.add(doc, "Props", rounded_rect(sx + sw * 0.4, sy - 15 * u, sw * 0.3, 2 * u, 1 * u), k.dark, stroke=False)
    k.add(doc, "Props", rounded_rect(sx, sy, sw, sh, 2.5 * u), k.c(1))
    for j in (0.3, 0.7):
        k.add(doc, "Props", rect(sx + sw * j - 0.8 * u, sy, 1.6 * u, sh), mix(k.c(1), "#000000", 0.15), stroke=False)
    for wx_ in (sx + 3 * u, sx + sw - 3 * u):
        k.add(doc, "Props", circle(wx_, gy - 1.6 * u, 1.6 * u), k.dark)
    _people(doc, k, rng, [(wxp, gy, "walk", d, {"b": (sx + sw * 0.55, sy - 14.5 * u)})])
    _people(doc, k, rng, [(W * 0.5 + d * W * 0.36, gy, rng.choice(["wave", "phone_look", "tablet"]), -d, None)])
    _sparkles(doc, k, rng, W, H, n=4)
    return doc, _info("travel", k.fill, k.bg)


def security(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    u = k.u
    cx, cy, s_ = W * 0.5, H * 0.38, H * 0.3
    shield = smooth_closed([(cx, cy - s_), (cx + s_ * 0.8, cy - s_ * 0.72), (cx + s_ * 0.72, cy + s_ * 0.2), (cx, cy + s_),
                            (cx - s_ * 0.72, cy + s_ * 0.2), (cx - s_ * 0.8, cy - s_ * 0.72)], 0.2)
    k.add(doc, "Props", shield, k.c(2))
    inner = smooth_closed([(cx, cy - s_ * 0.8), (cx + s_ * 0.62, cy - s_ * 0.56), (cx + s_ * 0.55, cy + s_ * 0.15), (cx, cy + s_ * 0.78),
                           (cx - s_ * 0.55, cy + s_ * 0.15), (cx - s_ * 0.62, cy - s_ * 0.56)], 0.2)
    k.add(doc, "Props", inner, k.c(1), stroke=False)
    # padlock
    lw_, lh_ = s_ * 0.5, s_ * 0.42
    lx, ly = cx - lw_ / 2, cy - lh_ * 0.2
    doc.add("Props", Shape(smooth_open([(lx + lw_ * 0.2, ly), (lx + lw_ * 0.2, ly - lh_ * 0.45), (cx, ly - lh_ * 0.75),
                                        (lx + lw_ * 0.8, ly - lh_ * 0.45), (lx + lw_ * 0.8, ly)]), stroke=k.dark, width=lw_ * 0.12, cap="round"))
    k.add(doc, "Props", rounded_rect(lx, ly, lw_, lh_, lw_ * 0.12), k.c(3) if len(k.fill) > 3 else k.dark)
    k.add(doc, "Props", circle(cx, ly + lh_ * 0.42, lw_ * 0.09), "#FFFFFF", stroke=False)
    k.add(doc, "Props", rect(cx - lw_ * 0.035, ly + lh_ * 0.45, lw_ * 0.07, lh_ * 0.3), "#FFFFFF", stroke=False)
    d = rng.choice((1, -1))
    _people(doc, k, rng, [(cx - d * W * 0.3, gy, rng.choice(["laptop_stand", "tablet", "cross_arms"]), d, None),
                          (cx + d * W * 0.25, gy, "stand", -d, {"f": (cx + d * s_ * 0.6, cy + s_ * 0.1)})])
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(cx - s_, cy - s_, cx + s_, cy + s_)])
    return doc, _info("security", k.fill, k.bg)


def cloud(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    u = k.u
    cx, cy, r = W * 0.5, H * 0.3, H * 0.13
    blobs = [(cx - r * 1.1, cy + r * 0.3, r * 0.75), (cx, cy - r * 0.15, r), (cx + r * 1.05, cy + r * 0.25, r * 0.8)]
    rings_ = [[(bx + math.cos(t * math.tau / 32) * br, by + math.sin(t * math.tau / 32) * br) for t in range(32)] for bx, by, br in blobs]
    rings_.append([(cx - r * 1.1, cy + r * 0.3), (cx + r * 1.05, cy + r * 0.3), (cx + r * 1.05, cy + r * 1.05), (cx - r * 1.1, cy + r * 1.05)])
    k.add(doc, "Props", P._rings_path(P._clip([q if P._signed_area(q) > 0 else q[::-1] for q in rings_], [], "or")), k.c(1) if k.style != "line" else "#FFFFFF")
    ax, ay = cx, cy + r * 0.45
    k.add(doc, "Props", polygon([(ax - r * 0.32, ay), (ax, ay - r * 0.4), (ax + r * 0.32, ay), (ax + r * 0.12, ay), (ax + r * 0.12, ay + r * 0.42),
                                 (ax - r * 0.12, ay + r * 0.42), (ax - r * 0.12, ay)]), k.c(2), stroke=False)
    # files floating up to it
    for j, (fx, fy) in enumerate([(cx - W * 0.2, cy + r * 1.6), (cx + W * 0.19, cy + r * 1.9)]):
        fw, fh = r * 0.5, r * 0.64
        k.add(doc, "Decor", polygon([(fx, fy), (fx + fw * 0.7, fy), (fx + fw, fy + fh * 0.25), (fx + fw, fy + fh), (fx, fy + fh)]), "#FFFFFF")
        _text_lines(doc, k, fx + fw * 0.15, fy + fh * 0.4, fw * 0.7, 3, fh * 0.18, layer="Decor", col=k.c(2 + j))
    d = rng.choice((1, -1))
    J = _people(doc, k, rng, [(cx - d * W * 0.28, gy, "sit_laptop", d, None), (cx + d * W * 0.28, gy, rng.choice(["tablet", "point_up", "phone_look"]), -d, None)])
    _seat(doc, k, J[0], layer="Background", kind="cube")
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(cx - r * 2, cy - r * 1.3, cx + r * 2, cy + r * 1.2)])
    return doc, _info("cloud", k.fill, k.bg)


def review(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    u = k.u
    cw_, chh = W * 0.5, H * 0.18
    x0, y0 = W * 0.5 - cw_ / 2, H * 0.12
    k.add(doc, "Props", rounded_rect(x0, y0, cw_, chh, chh * 0.2), "#FFFFFF")
    k.add(doc, "Props", circle(x0 + chh * 0.5, y0 + chh * 0.5, chh * 0.28), k.c(1))
    gold = "#F2C94C" if k.style not in ("line", "mono") or k.variant == "monoline" else k.c(2)
    n_on = rng.choice([4, 5, 5])
    for i in range(5):
        sx = x0 + chh * 1.15 + (i + 0.5) * (cw_ - chh * 1.4) / 5
        k.add(doc, "Props", _star(sx, y0 + chh * 0.38, chh * 0.24), gold if i < n_on else mix(k.dark, "#FFFFFF", 0.8))
    _text_lines(doc, k, x0 + chh * 0.9, y0 + chh * 0.68, cw_ * 0.55, 1, chh * 0.12)
    _bubble(doc, k, W * 0.06, H * 0.2, W * 0.14, H * 0.09, 1, k.c(2), dots=True)
    _bubble(doc, k, W * 0.8, H * 0.24, W * 0.13, H * 0.085, -1, k.c(3) if len(k.fill) > 3 else k.c(1))
    k.add(doc, "Decor", _heart(W * 0.865, H * 0.283, H * 0.024), "#FFFFFF", stroke=False)
    _people(doc, k, rng, [(W * 0.25, gy, "thumbs_up", 1, None), (W * 0.5, gy, rng.choice(["phone_look", "walk_phone", "coffee"]), 1, None),
                          (W * 0.76, gy, rng.choice(["wave", "celebrate", "tablet"]), -1, None)])
    _sparkles(doc, k, rng, W, H, n=5, avoid=[(x0, y0, x0 + cw_, y0 + chh)])
    return doc, _info("review", k.fill, k.bg)


def delivery(rng, W, H, pal):
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    _backdrop(doc, k, rng, W, H)
    u = k.u
    d = rng.choice((1, -1))
    # a door frame on the receiving side
    dx_ = W * 0.5 + d * W * 0.3
    dw, dh = 30 * u, 62 * u
    k.add(doc, "Background", rounded_rect(dx_ - dw / 2, gy - dh, dw, dh, 1.5 * u), k.c(1) if k.style != "line" else "#FFFFFF")
    k.add(doc, "Background", circle(dx_ - d * dw * 0.32, gy - dh * 0.48, 1.3 * u), k.dark)
    # a stack of boxes on the other side
    bx = W * 0.5 - d * W * 0.38
    for i, (w_, h_) in enumerate([(22, 16), (18, 13), (14, 11)]):
        yb = gy - sum(hh for _, hh in [(22, 16), (18, 13), (14, 11)][: i + 1]) * u
        _box(doc, k, bx - w_ * u / 2 + (i % 2) * 2 * u, yb, w_ * u, h_ * u)
    _people(doc, k, rng, [(W * 0.5 - d * W * 0.08, gy, "carry", d, None)])
    _people(doc, k, rng, [(dx_ - d * W * 0.12, gy, rng.choice(["wave", "phone_look", "thumbs_up"]), -d, None)])
    _sparkles(doc, k, rng, W, H, n=4)
    return doc, _info("delivery", k.fill, k.bg)


def _icon(doc, k, kind, x, y, r, layer="Decor"):
    """Small self-drawn icons that float around a spot figure."""
    c1, c2, c3 = k.c(1), k.c(2), k.c(3) if len(k.fill) > 3 else k.c(1)
    if kind == "coin":
        k.add(doc, layer, circle(x, y, r), "#F2C94C" if k.variant not in ("sketch", "monoline") else c1)
        k.add(doc, layer, circle(x, y, r * 0.72), mix("#F2C94C", "#FFFFFF", 0.35) if k.variant not in ("sketch", "monoline") else "#FFFFFF")
        k.line(doc, layer, [(x + r * 0.22, y - r * 0.32), (x - r * 0.05, y - r * 0.38), (x - r * 0.25, y - r * 0.18), (x, y), (x + r * 0.25, y + r * 0.18),
                            (x + r * 0.05, y + r * 0.38), (x - r * 0.22, y + r * 0.32)], w=r * 0.13)
        k.line(doc, layer, [(x, y - r * 0.55), (x, y + r * 0.55)], w=r * 0.11)
    elif kind == "gear":
        pts = []
        for i in range(32):
            a = math.tau * i / 32
            rr = r * (1.0 if (i // 2) % 2 == 0 else 0.78)
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        k.add(doc, layer, polygon(pts), c2)
        k.add(doc, layer, circle(x, y, r * 0.34), "#FFFFFF")
    elif kind == "check":
        k.add(doc, layer, rounded_rect(x - r * 1.2, y - r * 0.85, r * 2.4, r * 1.7, r * 0.4), c1)
        k.add(doc, layer, polygon([(x - r * 0.6, y + r * 0.8), (x - r * 0.1, y + r * 0.8), (x - r * 0.75, y + r * 1.35)]), c1, stroke=False)
        k.line(doc, layer, [(x - r * 0.5, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.55, y - r * 0.35)], col="#FFFFFF", w=r * 0.24)
    elif kind == "chart":
        k.add(doc, layer, rounded_rect(x - r * 1.2, y - r, r * 2.4, r * 2, r * 0.25), "#FFFFFF")
        for i, hh in enumerate((0.5, 0.9, 1.3)):
            k.add(doc, layer, rect(x - r * 0.8 + i * r * 0.6, y + r * 0.7 - hh * r, r * 0.38, hh * r), (c1, c2, c3)[i], stroke=False)
    elif kind == "bulb":
        k.add(doc, layer, circle(x, y - r * 0.2, r * 0.8), "#FFE27A" if k.variant not in ("sketch", "monoline") else "#FFFFFF")
        k.add(doc, layer, rounded_rect(x - r * 0.35, y + r * 0.5, r * 0.7, r * 0.55, r * 0.12), k.dark)
        for a in (-150, -90, -30):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.line(doc, layer, [(x + ca * r * 1.1, y - r * 0.2 + sa * r * 1.1), (x + ca * r * 1.45, y - r * 0.2 + sa * r * 1.45)], w=r * 0.12)
    elif kind == "heart":
        k.add(doc, layer, _heart(x, y, r), c2)
    elif kind == "star":
        k.add(doc, layer, _star(x, y, r), "#F2C94C" if k.variant not in ("sketch", "monoline") else c2)
    elif kind == "percent":
        k.add(doc, layer, circle(x, y, r), c3)
        k.line(doc, layer, [(x - r * 0.4, y + r * 0.45), (x + r * 0.4, y - r * 0.45)], col="#FFFFFF", w=r * 0.16)
        k.add(doc, layer, circle(x - r * 0.35, y - r * 0.3, r * 0.15), "#FFFFFF", stroke=False)
        k.add(doc, layer, circle(x + r * 0.35, y + r * 0.3, r * 0.15), "#FFFFFF", stroke=False)


def spot(rng, W, H, pal):
    """A single lively figure with a few icons around it, on a plain or softly tinted ground: the spot-illustration
    format popular for apps and websites."""
    doc, k = _new(rng, W, H, pal)
    gy = H * 0.9
    if rng.random() < 0.45 and k.variant not in ("bold", "sketch", "monoline"):
        _backdrop(doc, k, rng, W, H, r=min(W, H) * 0.36)
    k.u *= 1.35                                         # one big figure
    pose = rng.choice(["leap", "dance", "stride", "celebrate", "point_up", "thumbs_up", "laptop_stand", "wave", "walk_phone"])
    d = rng.choice((1, -1))
    J = _people(doc, k, rng, [(W * 0.5 - d * W * 0.04, gy, pose, d, None)])[0]
    k.u /= 1.35
    kinds = rng.sample(["coin", "gear", "check", "chart", "bulb", "heart", "star", "percent"], rng.randint(3, 5))
    spots = [(0.2, 0.24), (0.8, 0.22), (0.15, 0.56), (0.85, 0.54), (0.3, 0.13), (0.7, 0.13)]
    rng.shuffle(spots)
    for kind, (fx, fy) in zip(kinds, spots):
        _icon(doc, k, kind, W * fx, H * fy, H * rng.uniform(0.045, 0.065))
    if rng.random() < 0.6:
        _plant(doc, k, rng, W * 0.5 + d * W * 0.3, gy, H * 0.2)
    _sparkles(doc, k, rng, W, H, n=4)
    return doc, _info("spot", k.fill, k.bg)


GENERATORS = {"dashboard": dashboard, "shopping": shopping, "remote_work": remote_work, "presentation": presentation,
              "teamwork": teamwork, "success": success, "support": support, "search": search, "coding": coding, "social": social,
              "learning": learning, "calendar": calendar, "email": email, "finance": finance,
              "meeting": meeting, "travel": travel, "security": security, "cloud": cloud, "review": review, "delivery": delivery, "spot": spot}


def _placed(style, fn):
    """The scene in a place of its own; now and then on plain white, for those who cut the group out."""
    def make(rng, W, H, pal):
        from . import params
        from .people_stage import stage
        free = (params.get().copy_space or "none") == "none"
        slim = free and W < H * 1.2                                           # on narrow pages the group is drawn wide and then set in
        doc, info = fn(rng, W, int(W / 1.4) if slim else H, pal)
        doc.height = int(H)
        if free and (slim or rng.random() > 0.12):
            stage(doc, _KIT[0], rng, style, W, H)
            info["bg"] = doc.background
        return doc, info
    return make


GENERATORS = {name: _placed(name, fn) for name, fn in GENERATORS.items()}
