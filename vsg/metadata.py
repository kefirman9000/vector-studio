"""Title, description and keyword builder.

Rules applied (Adobe Stock + the user's standing keyword rules):
- Title in Title Case, descriptive, <= 200 characters (Adobe's limit), no brand,
  artist or "in the style of" wording.
- 30-40 unique lowercase keywords, letters/digits/spaces only, most relevant
  first (Adobe weighs the first 10 most), no word repeated in more than 3 keywords.
- Adobe allows at most 49 keywords, so 40 is always under the cap.
"""
import re

from .palettes import color_names

BANNED = {"logo", "logos", "brand", "trademark", "style of", "inspired by", "ai", "generative", "copyright"}

GENERIC = {
    "background": ["background", "backdrop", "wallpaper", "banner", "cover", "poster", "template", "modern",
                   "flat design", "graphic", "decoration", "presentation", "website", "web banner", "social media",
                   "flyer", "brochure", "header", "colorful", "simple", "trendy", "vector", "illustration", "design",
                   "card", "advertising", "landing page", "desktop wallpaper", "copy space"],
    "pattern": ["seamless", "pattern", "repeat", "tile", "wallpaper", "fabric", "textile", "print",
                "wrapping paper", "gift wrap", "surface design", "decor", "scrapbook", "packaging",
                "endless", "vector", "illustration", "graphic", "decorative", "background", "cloth", "apparel",
                "stationery", "modern", "flat", "backdrop", "seamless background", "swatch", "textile print",
                "fabric print", "repeating pattern", "digital paper"],
    "icons": ["icon", "icon set", "collection", "symbol", "sign", "pictogram", "ui", "ux", "web", "app",
              "interface", "button", "website", "mobile", "minimal", "simple", "vector", "illustration",
              "isolated", "element", "graphic", "design", "pack", "set", "modern", "web icons", "app icons",
              "ui icons", "symbols", "signs", "user interface"],
    "infographic": ["infographic", "template", "diagram", "options", "steps", "process", "business", "presentation", "chart", "data", "report", "layout",
                    "elements", "design", "graphic", "workflow", "strategy", "plan", "analysis", "concept", "corporate",
                    "marketing", "information", "modern", "flat", "icons", "web", "banner", "brochure", "annual report",
                    "data visualization", "management", "success", "growth", "steps"],
    "calendar": ["calendar", "planner", "template", "printable", "schedule", "organizer", "date", "days", "month",
                 "week", "year", "agenda", "office", "desk calendar", "wall calendar", "event", "reminder", "time",
                 "vector", "design", "layout", "print", "page", "grid", "plan", "diary", "numbers", "simple"],
    "logo": ["emblem", "symbol", "icon", "sign", "badge", "vector", "design", "insignia", "identity", "business", "company",
             "corporate", "modern", "minimal", "creative", "graphic", "element", "label", "editable", "isolated", "flat", "set",
             "collection", "geometric", "abstract", "stamp", "seal", "classic", "elegant", "simple"],
    "geometric": ["geometric", "pattern", "ornament", "symmetry", "design", "vector", "decorative", "abstract", "circle", "round",
                  "spiritual", "ethnic", "tribal", "oriental", "elegant", "art", "graphic", "element", "illustration", "detailed",
                  "intricate", "traditional", "motif", "isolated", "print", "background", "texture", "shape", "line", "classic"],
    "map": ["map", "fantasy", "adventure", "island", "vintage", "old", "parchment", "cartography", "compass", "exploration",
            "treasure", "illustration", "vector", "game", "rpg", "medieval", "ancient", "legend", "journey", "travel", "sea",
            "ocean", "coast", "mountains", "forest", "drawing", "background", "design", "fantasy world", "kingdom"],
    "worksheet": ["worksheet", "printable", "kids", "children", "preschool", "kindergarten", "education", "learning", "activity",
                  "school", "homework", "practice", "page", "teacher", "classroom", "early learning", "educational", "fun", "game",
                  "exercise", "vector", "template", "student", "lesson", "skills", "elementary", "child", "simple", "page design", "study"],
    "wedding": ["wedding", "invitation", "card", "template", "stationery", "save the date", "rsvp", "menu", "elegant", "romantic",
                "floral", "greenery", "botanical", "ceremony", "celebration", "marriage", "bride", "groom", "love", "printable",
                "design", "vector", "frame", "event", "reception", "party", "engagement", "watercolor style", "modern", "set"],
    "poster": ["poster", "retro", "vintage", "design", "background", "abstract", "graphic", "print", "cover", "flyer", "art",
               "modern", "trendy", "aesthetic", "vector", "wallpaper", "banner", "music", "event", "colorful", "shapes",
               "geometric", "layout", "composition", "style", "illustration", "creative", "minimal", "bold", "template"],
    "sports_field": ["sports", "field", "court", "diagram", "playbook", "strategy", "coach", "tactics", "game", "team", "training",
                     "plan", "lines", "top view", "vector", "illustration", "play", "formation", "match", "competition", "board",
                     "template", "arrows", "marking", "pitch", "stadium", "athletic", "coaching", "infographic", "layout"],
    "label": ["label", "packaging", "template", "product", "sticker", "tag", "design", "vector", "shop", "handmade",
              "homemade", "natural", "organic", "premium", "badge", "emblem", "jar", "bottle", "package", "artisan", "craft",
              "store", "retail", "print", "printable", "minimal", "elegant", "vintage", "modern", "set"],
    "certificate": ["certificate", "award", "diploma", "template", "seal", "badge", "ribbon", "achievement", "winner", "prize",
                    "vector", "design", "printable", "official", "recognition", "honor", "success", "elegant", "gold", "border",
                    "frame", "emblem", "label", "quality", "premium", "best", "isolated", "set", "collection"],
    "card": ["card", "greeting card", "invitation", "template", "vector", "design", "print", "postcard", "celebration",
             "holiday", "festive", "decoration", "elegant", "party", "poster", "flyer", "social media", "banner", "cover",
             "printable", "editable", "layout", "frame", "background", "illustration", "season", "event"],
    "object": ["vector", "illustration", "isolated", "clip art", "icon", "object", "flat design", "graphic", "element",
               "cartoon", "set", "collection", "simple", "colorful", "design", "web", "infographic", "sign", "symbol",
               "drawing", "isolated on white", "app", "editable", "print", "sticker", "modern", "cute"],
    "planner": ["planner", "printable", "template", "organizer", "checklist", "list", "page", "worksheet", "journal",
                "productivity", "notes", "schedule", "routine", "goals", "self care", "minimalist", "a4", "letter size",
                "stationery", "notebook", "bullet journal", "organization", "home", "office", "vector", "layout", "print", "design"],
    "ornament": ["vector", "illustration", "design element", "decorative", "ornament", "isolated", "graphic",
                 "template", "copy space", "classic", "elegant", "label", "emblem", "badge", "sticker",
                 "certificate", "stamp", "retro", "vintage", "premium", "quality", "award", "seal", "decoration",
                 "border", "invitation", "wedding", "greeting card", "flat", "simple", "collection", "set"],
}

# what buyers use each kind for: shown at the end of long titles and added as keywords
USES = {
    "background": ["Banner", "Poster", "Wallpaper", "Presentation", "Social Media Post", "Website Header", "Cover", "Flyer"],
    "pattern": ["Fabric", "Wrapping Paper", "Wallpaper", "Textile Print", "Scrapbook Paper", "Packaging", "Stationery"],
    "icons": ["Web", "Mobile App", "UI Design", "Infographics", "Presentations"],
    "infographic": ["Presentation", "Business Report", "Workflow", "Web Design", "Annual Report"],
    "ornament": ["Labels", "Stickers", "Invitations", "Certificates", "Greeting Cards", "Packaging"],
    "calendar": ["Office", "Home", "School", "Printing", "Planning"],
    "planner": ["Home", "Office", "Printing", "Bullet Journal", "Students", "Family"],
    "object": ["Web", "Infographics", "Apps", "Print", "Presentations", "Stickers"],
    "card": ["Greeting Cards", "Invitations", "Posters", "Social Media", "Print"],
    "logo": ["Business Cards", "Packaging", "Websites", "Merchandise", "Signage", "Stationery"],
    "geometric": ["Coloring Books", "Wall Art", "Textiles", "Tattoo Designs", "Yoga Studios", "Backgrounds"],
    "map": ["Board Games", "Book Covers", "RPG and Tabletop Games", "Posters", "Kids Rooms", "Party Invitations"],
    "worksheet": ["Classrooms", "Homeschool", "Activity Books", "Printables", "Tutoring", "Early Learning"],
    "wedding": ["Wedding Invitations", "Save the Dates", "Menus", "Table Cards", "Thank You Cards", "Stationery"],
    "poster": ["Posters", "Album Covers", "Flyers", "Social Media", "Wall Art", "Event Promotion"],
    "sports_field": ["Coaching", "Team Playbooks", "Sports Apps", "Training Plans", "Presentations", "Infographics"],
    "label": ["Product Packaging", "Jars and Bottles", "Candles and Soap", "Coffee Bags", "Craft Shops", "Etsy Products"],
    "certificate": ["Certificates", "Diplomas", "Awards", "Product Labels", "School", "Business"],
}
USE_HINTS = [   # (whole tags / motifs / subject words, uses to put first); the best-matching row wins
    ({"subway map", "metro map", "transit lines", "public transport", "city transit", "railway", "train"}, ["Transport Infographic", "City Guide", "Travel Brochure"]),
    ({"city map", "street map", "navigation", "gps", "gps route", "directions", "delivery", "location"}, ["Navigation App", "Delivery Service Banner", "Location Page"]),
    ({"political map", "atlas", "country map", "administrative map", "world map", "regional map"}, ["Classroom Decor", "Atlas Page", "Business Presentation"]),
    ({"location map", "locator map", "news graphic"}, ["News Graphic", "Travel Guide", "Presentation"]),
    ({"gaming", "video game", "gamer", "esports", "arcade", "retro gaming"}, ["Gaming Banner", "Stream Overlay", "Game Poster"]),
    ({"ramadan", "eid mubarak", "culture", "traditional", "ethnic", "oriental"}, ["Greeting Card", "Cultural Event Poster", "Invitation"]),
    ({"kids", "nursery", "baby", "childish", "cartoon"}, ["Kids Room Decor", "Nursery", "Birthday Card"]),
    ({"sale", "discount", "promo", "promotion"}, ["Store Promotion", "Social Media Ad", "Web Banner"]),
    ({"wedding", "elegant", "luxury"}, ["Wedding Invitation", "Greeting Card", "Luxury Packaging"]),
    ({"technology", "digital", "cyber", "futuristic", "hi tech", "data"}, ["Tech Presentation", "Website Header", "App Background"]),
    ({"finance", "business", "investment", "banking"}, ["Business Presentation", "Financial Report", "Website Header"]),
    ({"food", "menu", "restaurant", "cafe", "bakery"}, ["Menu", "Restaurant Banner", "Food Packaging"]),
    ({"school", "education", "student"}, ["School Poster", "Classroom Decor", "Education Banner"]),
    ({"music", "party", "concert"}, ["Party Flyer", "Event Poster", "Album Cover"]),
    ({"travel", "vacation", "summer", "tourism"}, ["Travel Agency Banner", "Summer Poster", "Postcard"]),
    ({"sports", "fitness", "gym", "workout"}, ["Gym Poster", "Sports Event Banner", "Social Media Post"]),
    ({"beauty", "spa", "cosmetics", "skincare"}, ["Beauty Salon Banner", "Cosmetics Packaging", "Social Media Post"]),
    ({"medical", "healthcare", "science", "research"}, ["Medical Presentation", "Science Poster", "Healthcare Website"]),
]
LAYOUT_WORD = {"tossed": "Tossed", "grid": "Grid", "brick": "Staggered", "halfdrop": "Half Drop", "rows": "Rows",
               "tilted": "Diagonal", "ditsy": "Ditsy"}
ACRONYMS = {"Xxx": "XXX", "Ui": "UI", "Hud": "HUD", "Saas": "SaaS", "Y2k": "Y2K", "Rsvp": "RSVP", "Rpg": "RPG", "80s": "80s", "Dnd": "DnD", "Ux": "UX", "Ai": "AI", "Abc": "ABC", "Dna": "DNA", "3d": "3D", "Led": "LED", "5g": "5G", "6g": "6G", "Iot": "IoT", "Lte": "LTE", "Cpu": "CPU", "Gpu": "GPU", "Wifi": "WiFi", "To-do": "To-Do", "Xoxo": "XOXO", "2d": "2D", "Diy": "DIY",
            "Lp": "LP", "Dj": "DJ", "Cpu": "CPU", "Rpg": "RPG", "Vr": "VR", "Usa": "USA", "Uk": "UK", "Eu": "EU",
            "Kpi": "KPI", "Qr": "QR", "Nft": "NFT", "Usa": "USA", "Gps": "GPS", "Ui/ux": "UI/UX",
            "Valentine'S": "Valentine's", "Al-adha": "al-Adha"}

KIND_NOUN = {"background": "Background", "pattern": "Seamless Pattern", "icons": "", "ornament": ""}

SMALL = {"and", "or", "on", "in", "of", "the", "a", "an", "with", "for", "to", "at"}



ICON_STYLE_SINGLE = {"line": "Line", "circle": "Circle", "square": "Rounded Square", "duotone": "Duotone", "ring": "Ring Outline",
                     "color": "Colorful Line", "twotone": "Two Tone Line", "bold": "Bold Line", "thin": "Thin Line",
                     "fill": "Filled Outline", "offset": "Offset Fill", "hex": "Hexagon Line", "dashed": "Dotted Circle"}
ICON_STYLE_SET = {"line": "Line", "circle": "Circle Line", "square": "Rounded Square Line", "duotone": "Duotone Line",
                  "ring": "Ring Outline", "color": "Colorful Line", "twotone": "Two Tone Line", "bold": "Bold Line",
                  "thin": "Thin Line", "fill": "Filled Outline", "offset": "Offset Fill", "hex": "Hexagon Line",
                  "dashed": "Dotted Circle"}

def title_case(s):
    """Every word capitalized (the user's preference: small words like 'and', 'with', 'for' too).
    Hyphenated words capitalize each part: 'Hand-Drawn'."""
    out = []
    for w in s.split():
        out.append("-".join(p if (p.isupper() and len(p) <= 4) else p[:1].upper() + p[1:].lower() for p in w.split("-")))   # 4P, SEO, USA, 3D stay
    return " ".join(out)


def _clean_kw(k):
    k = re.sub(r"[^a-z0-9 ]", "", k.lower())
    return re.sub(r"\s+", " ", k).strip()


def _join(names):
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def _fix_case(t):
    words = t.split(" ")
    return " ".join(ACRONYMS.get(w.rstrip(","), w.rstrip(",")) + ("," if w.endswith(",") else "") for w in words)


def _dedupe_words(title):
    return re.sub(r"\b(\w+) (\w+ )?\1\b", lambda mm: mm.group(0) if mm.group(1).lower() in ("and", "of") or (mm.group(2) or "").strip().lower() in ("to", "by", "after") else mm.group(1) + " " + (mm.group(2) or ""), title).replace("  ", " ")


def _article(word):
    return "an" if word[:1].lower() in "aeiou" else "a"


def _uses(kind, info, rng, subject, motifs):
    words = {t.lower() for t in info.get("tags", []) + motifs + [info.get("theme", "")]} | set(subject.lower().split())
    first = []
    if kind not in ("infographic", "icons"):
        best = max(USE_HINTS, key=lambda h: len(h[0] & words))
        if best[0] & words:
            first = best[1][:]
        elif "isometric" in words:
            first = rng.sample(["Landing Page", "Presentation", "Website Header", "App Onboarding Screen"], 2)
    rest = USES[info.get("generic_key") or ("planner" if info.get("planner") else kind)][:]
    rng.shuffle(rest)
    out = []
    sw = {w for w in subject.lower().split() if len(w) > 3}
    for u in first[:1 if kind == "pattern" else 2] + rest:
        last = u.split()[-1].lower().rstrip("s")
        if set(u.lower().split()) & sw:
            continue
        if u not in out and not any(last == o.split()[-1].lower().rstrip("s") for o in out):
            out.append(u)
    return out[:3]


NOT_PICTURED = {   # motif words that describe a mood or concept rather than something drawn
    "wavy", "fluid", "smooth", "dynamic", "liquid", "protection", "secure system", "money", "savings", "promo", "love",
    "valentines day", "8 bit", "16 bit", "happy", "pastel", "relaxation", "wellness", "nostalgia", "party", "sketch",
    "romantic", "luxury", "elegant", "organic", "natural", "fresh", "eco", "minimal", "modern", "retro", "vintage", "cute",
    "kawaii", "funny", "colorful map", "education", "geography", "research", "privacy", "safety", "technology",
    "digital", "futuristic", "data", "cyber", "innovation", "finance", "investment", "economy", "growth", "profit",
    "success", "celebration", "holiday", "festive", "seasonal", "flight", "adventure", "festival", "freedom", "dream",
    "fast food", "retro music", "abstract", "geometric", "decorative", "playful", "copy space", "dots", "border",
    "frame", "pattern", "background", "texture", "doodles", "stickers", "emotions", "kids", "wedding", "interior",
    "pop art", "comic", "curvy", "grainy", "glossy", "shiny", "dreamy", "groovy", "psychedelic", "trendy", "boho style",
    "mid century", "y2k", "70s", "80s", "90s", "floral", "flowers", "shapes", "animals", "items", "objects", "elements", "gradient effect", "minimalist", "aesthetic", "hand drawn style",
}


def _extra_motifs(subject, motifs, n, skip=()):
    sw = set(re.sub(r"[^a-z ]", " ", subject.lower()).split())
    out = []
    if " with " in f" {subject.lower()} ":
        return out
    def one(w):
        return w[:-3] + "y" if w.endswith("ies") else w.rstrip("s")
    sw1 = {one(x) for x in sw}
    for m in motifs:
        mw = set(m.lower().split())
        if any(one(w) in sw1 for w in mw if len(w) >= 3) or (len(mw) > 1 and mw & NOT_PICTURED):
            continue
        if any({one(w) for w in mw} & {one(w) for w in o.lower().split()} for o in out):
            continue
        if m.lower() in NOT_PICTURED or m in skip or (" " not in m and m.lower().endswith("ed")) or mw <= sw or any(w.rstrip("s") in {x.rstrip("s") for x in sw} for w in mw if len(w) > 3):
            continue
        if any(set(m.lower().split()) & set(o.lower().split()) for o in out):
            continue
        out.append(m)
        if len(out) >= n:
            break
    return out


TAIL_SMALL = {"and", "or", "on", "in", "of", "the", "a", "an", "with", "for", "to", "at", "showing", "by", "from"}


def _clean_cut(t, limit):
    """t cut to at most `limit` characters at a natural break: the last comma if that keeps most of it, otherwise a
    word, never ending on a dangling small word (with, and, for...) or a comma."""
    t = " ".join(t.split())
    if len(t) <= limit:
        return t
    head = t[:limit + 1]
    comma = head.rfind(",")
    cut = head[:comma] if comma > limit * 0.55 else head.rsplit(" ", 1)[0]
    words = cut.rstrip(" ,;:-").split()
    while len(words) > 2 and words[-1].lower().strip(",") in TAIL_SMALL:
        words.pop()
    return " ".join(words).rstrip(" ,;:-")


def _fit(cands, limit=70, rng=None):
    """A candidate that fits Adobe's 70 characters (commas are removed later). The first that fits, or with rng, now
    and then the next one that fits if it's nearly as long, so a batch of one style doesn't all share one title."""
    fitting = [" ".join(c.split()) for c in cands if c and len(" ".join(c.split()).replace(",", "")) <= limit]
    if fitting:
        if rng is not None and len(fitting) > 1 and len(fitting[1]) >= len(fitting[0]) - 14 and rng.random() < 0.4:
            return fitting[1]
        return fitting[0]
    return _clean_cut(cands[-1], limit)


# Wording pools: every design draws its own, so titles in a batch read differently.
LEADS_ABSTRACT = ["Minimal", "Modern", "Elegant", "Dynamic", "Contemporary", "Sleek", "Stylish", "Clean"]
LEADS_GEOMETRIC = ["Modern", "Geometric", "Bold", "Contemporary", "Clean", "Graphic"]
LEADS_THEMED = ["Modern", "Colorful", "Bright", "Trendy", "Vibrant", "Stylish", "Fresh", "Detailed"]
LEADS_PATTERN = ["Cute", "Modern", "Trendy", "Decorative", "Charming", "Stylish", "Playful", "Elegant"]
LEADS_CLASSIC = ["Classic", "Modern", "Geometric", "Timeless", "Clean"]
ART_ABSTRACT = ["Vector Design", "Vector Illustration", "Vector Graphic", "Vector Artwork", "Vector Backdrop"]
ART_FLAT = ["Flat Vector Illustration", "Flat Vector Art", "Flat Vector Graphic", "Flat Design Illustration"]
ART_3D = ["Vector Illustration", "Vector Art", "Vector Graphic"]
PRINT_ART = ["Vector Print", "Vector Design", "Repeat Print", "Surface Pattern Design", "Vector Background"]
ICON_USES = ["for Web, Mobile App and UI", "for Websites, Apps and Infographics", "for UI, UX and Presentations",
             "for Web Design and Mobile Apps", "for Apps, Websites and Print"]
SET_WORDS = ["Vector Set", "Vector Collection", "Vector Pack"]


def _for(rng, uses):
    """'for X, Y and Z' with now and then another lead-in."""
    return rng.choice(["for", "for", "for", "Ideal for", "Great for", "Perfect for"]) + " " + uses


def build(info, rng):
    kind = info["kind"]
    cnames = color_names(info.get("colors", []), 3)
    bgname = color_names([info["bg"]], 1)[0] if info.get("bg") else ""
    subject = info["subject"]
    motifs = info.get("motifs", [])
    tags = info.get("tags", [])
    style = info.get("style")

    season = info.get("season")
    slabel = ""
    if season:
        from .seasons import SEASONS
        slabel = SEASONS[season]["label"]
    seasonal_motifs = bool(season) and (kind == "icons" or style in ("festive", "scatter", "floral"))

    noun = {"background": "Background", "pattern": "Pattern"}.get(kind)
    core = re.sub(rf"\s+{noun}$", "", subject.strip()) if noun else subject.strip()   # "Sports Balls Background" -> "Sports Balls"
    T = lambda xs: [x.title() for x in xs]
    uses = _uses(kind, info, rng, core, motifs)
    use_txt = _join(uses)
    cols2 = cnames[:2]
    col_txt = _join([c.title() for c in cols2]) if cols2 else ""
    tagset = set(tags)
    cs = info.get("copy_space")
    cs_txt = ""
    if cs and cs != "none" and kind == "background":
        cs_txt = " with Copy Space" + {"left": " on the Left", "right": " on the Right", "top": " at the Top", "bottom": " at the Bottom"}.get(cs, "")
    season_cols = f" in {slabel} Colors" if season and not seasonal_motifs else ""
    def with_cs(withm):
        return withm + (cs_txt.replace(" with ", " and ", 1) if withm else cs_txt)

    if info.get("title_parts"):        # the design wrote its own title (planners, special calendars)
        title, shorts, desc = info["title_parts"]
        short = _fit(shorts)
    elif kind == "calendar":
        year = info.get("year")
        st = info.get("style", "")
        ws = info.get("week_start")
        ws_txt = f"Week Starts on {ws.title()}" if ws else ""
        lab = info.get("label", "")
        if st.startswith("year_"):
            title = f"{year} Calendar Template, {lab} Yearly Calendar with 12 Months, {ws_txt}, Printable Vector Planner for Office, Home and School"
            short = _fit([f"{year} {lab} Yearly Calendar Template {ws_txt}", f"{year} {lab} Yearly Calendar Template", f"{year} Calendar"])
            desc = f"{lab} {year} yearly calendar with all 12 months on one page, week starting on {ws}. Printable vector template for wall calendars, desk planners and schedules."
        elif st == "month":
            mo = info.get("month")
            title = f"{mo} {year} Calendar Page, Monthly Planner Template with Seasonal Decoration, {ws_txt}, Printable Vector Calendar"
            short = _fit([f"{mo} {year} Monthly Calendar Planner {ws_txt}", f"{mo} {year} Monthly Calendar Planner", f"{mo} {year} Calendar"])
            desc = f"{mo} {year} monthly calendar page with large day boxes for notes, week starting on {ws}. Printable vector planner template."
        else:
            n = info.get("countdown")
            what = {"advent": f"Christmas Countdown with {n} Numbered Doors", "ramadan": f"Islamic Fasting Planner with {n} Days, Crescent Moon and Lanterns",
                    "hanukkah": f"Festival of Lights Countdown with {n} Nights and Menorah Candles", "lent": f"Easter Countdown with {n} Days of Prayer and Fasting",
                    "diwali": f"Festival of Lights Countdown with {n} Days, Diyas and Rangoli",
                    "lunar_new_year": f"Spring Festival Countdown with {n} Days, Red Lanterns and Firecrackers"}[st]
            title = f"{core} Template, {what}, Printable Vector Design " + rng.choice(["for Home and Classroom", "for Families and Kids", "for Schools and Communities", "to Print at Home", "for Kids Activities"])
            short = _fit([f"{core} Template with {n} {'Doors' if st == 'advent' else 'Nights' if st == 'hanukkah' else 'Days'}", f"{core} Template", core])
            desc = f"{core} template: {what.lower()}. Printable vector countdown calendar for families, schools and communities."
    elif kind == "infographic":
        diag = "Diagram" if "business" in core.lower() else rng.choice(["Business Diagram", "Process Diagram", "Business Chart"])
        body = rng.choice(["Infographic Template with Icons and Text Placeholders", "Infographic Design with Icons and Editable Text Areas",
                           "Infographic Layout with Icons and Placeholder Text"])
        n_opt = info.get("count")
        if n_opt and style not in ("charts", "word_cloud"):       # the wording top sellers use: N options, steps or processes, and what it's for
            import re as _re
            what_ = _re.sub(r"^\d+\s+(Step|Part|Option|Stage|Piece|Point)?\s*", "", core) or core
            what_ = {"Process": "Process", "List": "Option List"}.get(what_, what_)
            title = (f"Infographic Template with {n_opt} Options, Steps or Processes, {what_} Design with Icons in {col_txt}, "
                     + rng.choice(["Can Be Used for Workflow Layout, Diagram, Number Options and Web Design",
                                   "for Workflow Layout, Diagram, Presentation and Web Design",
                                   "for Business Presentation, Workflow Layout and Annual Report"]))
        else:
            title = f"{core} {body}, {col_txt} Flat {diag} {_for(rng, use_txt)}"
        short = _fit([f"{core} Infographic Template with Icons in {col_txt}", f"{core} Infographic Design with Icons in {col_txt}",
                      f"{core} Infographic Template with Icons", f"{core} Infographic Template"], rng=rng)
        desc = f"Editable {core.lower()} infographic template with line icons and placeholder text in {_join(cnames)}. Add your own text for {use_txt.lower()}."
    elif kind == "background" and style == "festive":
        fm = [m for m in motifs if m not in ("copy space", "dots", "border", "frame")][:3] or motifs[:1]
        title = (f"{slabel} Background with {_join(T(fm) + ['Copy Space'])}, {rng.choice(['Festive', 'Cheerful', 'Joyful', 'Holiday'])} "
                 f"{col_txt} {rng.choice(ART_FLAT)} {rng.choice(['for Greeting Card, Banner and Social Media Post', 'for Cards, Invitations and Banners', 'for Holiday Posts, Flyers and Cards'])}")
        short = _fit([f"{slabel} Background with {_join(T(fm) + ['Copy Space'])}", f"{slabel} Background with {_join(T(fm[:2]) + ['Copy Space'])}",
                      f"{slabel} Background with {_join(T(fm[:2]))}", f"{slabel} Background with Copy Space"])
        desc = f"Festive {slabel} vector background with {_join(fm)} around empty copy space for your text, in {_join(cnames)}. Ideal for greeting cards, banners, invitations and social media posts."
    elif kind == "pattern":
        lay = LAYOUT_WORD.get(info.get("layout", ""), "")
        if seasonal_motifs:
            fm = motifs[:3]
            title = (f"Seamless {slabel} Pattern with {_join(T(fm))} on {bgname.title()} Background, {rng.choice(['Cute', 'Festive', 'Charming', 'Cozy'])} "
                     f"{lay} {rng.choice(['Holiday Print', 'Holiday Repeat', 'Seasonal Print'])} {rng.choice(['for Gift Wrap, Fabric and Greeting Cards', 'for Wrapping Paper, Textile and Cards', 'for Gift Paper, Fabric and Packaging'])}")
            short = _fit([f"Seamless {slabel} Pattern with {_join(T(fm))}", f"Seamless {slabel} Pattern with {_join(T(fm[:2]))}",
                          f"Seamless {slabel} Pattern on {bgname.title()} Background", f"Seamless {slabel} Pattern"], rng=rng)
            desc = f"Seamless repeating {slabel} pattern of {_join(motifs[:4])} in {_join([c for c in cnames if c != bgname] or cnames)} on {_article(bgname)} {bgname} background. Great for gift wrap, fabric, holiday cards and packaging."
        else:
            motif_based = "layout" in info or (style or "").startswith("d_")
            ex = _extra_motifs(core, motifs, 2) if motif_based else []
            withm = f" with {_join(T(ex))}" if ex else ""
            lead = rng.choice(LEADS_PATTERN) if not ({"classic", "geometric"} & tagset) else rng.choice(LEADS_CLASSIC)
            pr = rng.choice([a for a in PRINT_ART if "print" not in core.lower() or "Print" not in a])
            shape_ = rng.choice(["a", "a", "b"])
            if shape_ == "a":
                title = f"Seamless {core} Pattern{withm} on {bgname.title()} Background, {lead} {lay} {pr}{season_cols} {_for(rng, use_txt)}"
            else:
                title = f"{lead} Seamless {core} Pattern{withm} in {col_txt or bgname.title()}, {lay} {pr}{season_cols} {_for(rng, use_txt)}"
            short = _fit([f"Seamless {core} Pattern{withm} on {bgname.title()} Background", f"Seamless {core} Pattern{withm} in {col_txt}",
                          f"Seamless {core} Pattern{withm}", f"Seamless {core} Pattern on {bgname.title()} Background",
                          f"Seamless {core} Pattern"], rng=rng)
            ink = [c for c in cnames if c != bgname]
            in_cols = f" in {_join(ink)}" if ink else ""
            if motif_based and motifs:
                desc = f"Seamless repeating vector pattern of {_join(motifs[:3])}{in_cols} on {_article(bgname)} {bgname} background."
            else:
                desc = f"Seamless repeating {core.lower()} vector pattern{in_cols} on {_article(bgname)} {bgname} background."
            desc += f" Ready for {', '.join(u.lower() for u in uses)} and other surface design."
    elif kind == "icons" and info.get("single"):
        st = ICON_STYLE_SINGLE.get(style, "Line")
        name = subject.replace(" Icon", "")
        alt = next((m for m in motifs[1:] if m.lower() != name.lower()), "")
        alt_txt = f" {alt.title()}" if alt else ""
        bg_txt = "Isolated on Transparent Background" if info.get("icon_ready") else "Isolated Vector Pictogram"
        title = f"{name} {st} Icon,{alt_txt} Symbol {bg_txt}, {rng.choice(['Simple Sign', 'Clean Pictogram', 'Minimal Sign', 'Simple Symbol'])} {rng.choice(ICON_USES)}"
        short = _fit([f"{name} {st} Icon{alt_txt} Symbol for Web and App", f"{name} {st} Icon{alt_txt} Sign for Web and App",
                      f"{name} {st} Icon{alt_txt} Symbol", f"{name} {st} Icon", f"{name} Icon"], rng=rng)
        desc = f"Single {name.lower()} icon in {st.lower()} style, a simple{(' ' + alt.lower()) if alt else ''} symbol for websites, mobile apps, UI and infographics."
    elif kind == "icons":
        n = info.get("count", 9)
        st = ICON_STYLE_SET.get(style, "Line")
        theme = slabel if season else info["theme"].title()
        names = T(_extra_motifs(theme, motifs, 4)) or T(motifs[:4])
        stroke = "Outlined" if info.get("icon_ready") else "Editable Stroke"
        title = rng.choice([f"{theme} Icon Set, {n} {st} Icons of {_join(names)}, {stroke} Vector Symbols {rng.choice(ICON_USES)}",
                            f"{n} {theme} {st} Icons with {_join(names)}, {stroke} Vector Icon Collection {rng.choice(ICON_USES)}",
                            f"{theme} {st} Icons Pack of {n} Including {_join(names)}, {stroke} Vector Pictograms {rng.choice(ICON_USES)}"])
        short = _fit([f"{theme} {st} Icon Set with {_join(names[:3])}", f"{n} {theme} {st} Icons with {_join(names[:3])}",
                      f"{theme} {st} Icon Set with {_join(names[:2])}", f"{n} {theme} {st} Icons Set", f"{theme} Icon Set"], rng=rng)
        desc = f"Set of {n} {theme.lower()} icons in {st.lower()} style, including {_join(motifs[:5])}. {stroke} vector symbols for web, mobile apps, UI and infographics."
    elif kind == "background":
        abstract = not info.get("themed")
        ex = _extra_motifs(core, motifs, 2, skip=("copy space",))
        withm = f" with {_join(T(ex))}" if ex else ""
        if abstract:
            lead = rng.choice(LEADS_ABSTRACT) if "geometric" not in tagset else rng.choice(LEADS_GEOMETRIC)
            art = rng.choice(ART_ABSTRACT)
            shape_ = rng.choice(["a", "a", "b", "c"])
            if shape_ == "a" or not col_txt:
                title = f"Abstract {core} Background{with_cs(withm)}, {lead} {col_txt} {art}{season_cols} {_for(rng, use_txt)}"
            elif shape_ == "b":
                title = f"Abstract {core} Background{with_cs(withm)} in {col_txt}, {lead} {art}{season_cols} {_for(rng, use_txt)}"
            else:
                title = f"{lead} Abstract {core} Background in {col_txt}{with_cs(withm)}, {art}{season_cols} {_for(rng, use_txt)}"
            short = _fit([f"Abstract {core} Background{with_cs(withm)}", f"Abstract {core} Background{cs_txt} in {col_txt}",
                          f"{lead} Abstract {core} Background{cs_txt}", f"Abstract {core} Background{cs_txt}",
                          f"Abstract {core} Background in {col_txt}", f"Abstract {core} Background{withm}",
                          f"{lead} Abstract {core} Background", f"Abstract {core} Background"]
                         + ([info["short_subject"]] if info.get("short_subject") else []), rng=rng)
            desc = f"{lead} abstract vector background of {core.lower()}{(' with ' + _join(ex)) if ex else ''} in {_join(cnames)}{' with empty copy space for text' if cs_txt else ''}. Ideal for {use_txt.lower()}."
        else:
            lead = (rng.choice(["Cute", "Adorable", "Sweet"]) if {"cute", "kids", "kawaii"} & tagset
                    else (rng.choice(["Retro", "Vintage", "Nostalgic"]) if "retro" in tagset else rng.choice(LEADS_THEMED)))
            has_adj = bool({"cute", "retro", "colorful", "modern", "bright", "luxury", "trendy", "vintage", "kawaii"} & set(core.lower().split()))
            if lead.lower() in core.lower().split():
                lead = rng.choice(["Modern", "Colorful", "Bright"])
            NOUN = info.get("noun", " Background")
            flat = "" if ({"3d map", "isometric map", "three dimensional", "isometric"} & tagset) else "Flat "
            art = rng.choice(ART_FLAT) if flat else rng.choice(ART_3D)
            if rng.random() < 0.3 and col_txt:
                title = f"{core}{NOUN}{with_cs(withm)} in {col_txt}, {lead} {art}{season_cols} {_for(rng, use_txt)}"
            else:
                title = f"{core}{NOUN}{with_cs(withm)}, {lead} {col_txt} {art}{season_cols} {_for(rng, use_txt)}"
            sl = "" if has_adj or not NOUN else lead + " "
            ss = info.get("short_subject")
            short = _fit([f"{sl}{core}{NOUN}{with_cs(withm)}", f"{core}{NOUN}{with_cs(withm)}",
                          f"{sl}{core}{NOUN}{cs_txt}", f"{core}{NOUN}{cs_txt}", f"{core}{NOUN}"]
                         + ([f"{ss} in {col_txt}", ss] if ss else []), rng=rng)
            desc = f"{lead} {flat.lower()}vector {core.lower().replace(lead.lower() + ' ', '')}{NOUN.lower() or ' design'}{(' with ' + _join(ex)) if ex else ''} in {_join(cnames)}{' with empty copy space for text' if cs_txt else ''}. Ideal for {use_txt.lower()}."
    else:
        holds_text = any(w in core.lower() for w in ("badge", "label", "tag", "banner", "frame", "ribbon", "sticker", "certificate", "bubble", "emblem", "plaque"))
        blank = "Blank " if holds_text and not core.lower().startswith("blank") else ""
        is_set = style in ("badges", "dividers", "labels") or core.lower().endswith("s")
        what = rng.choice(SET_WORDS) if is_set else rng.choice(["Vector Design Element", "Vector Element", "Vector Graphic Element"])
        lead = rng.choice(["Elegant", "Ornamental", "Stylish"]) if "decorative" in core.lower() else rng.choice(["Decorative", "Ornamental", "Stylish", "Classic"])
        title = f"{blank}{core} {what} in {col_txt}, {lead} Design Elements{' with Copy Space' if holds_text else ''} {_for(rng, use_txt)}"
        short = _fit([f"{blank}{core} {'Set ' if is_set else ''}in {col_txt}", f"{blank}{core} {'Collection ' if is_set else ''}in {col_txt}",
                      f"{blank}{core}{' Set' if is_set else ''}", f"{core}"], rng=rng)
        desc = f"{blank}{core.lower()}{' with no text' if holds_text else ''}: flat vector design elements in {_join(cnames)}, {'ready for your own wording on' if holds_text else 'for'} {_join([u.lower() for u in uses])}."
    if season and not seasonal_motifs and kind != "pattern" and slabel.lower() not in title.lower():
        title = f"{slabel} " + title
        short = _fit([f"{slabel} {short}", short])

    def finish(t, limit):
        t = _fix_case(title_case(t))
        t = _dedupe_words(t)
        t = t.replace(" ,", ",").replace(",,", ",")
        if len(t) > limit:
            t = _clean_cut(t, limit)
        return t
    title = finish(title, 200)
    short = finish(short, 200)
    desc = re.sub(r"\b(\w+) \1\b", r"\1", desc)
    desc = re.sub(r"\bai\b", "AI", re.sub(r"\b3d\b", "3D", desc))
    if slabel:
        desc = re.sub(re.escape(slabel), slabel, desc, flags=re.I)
    desc = desc[:1].upper() + desc[1:]

    # ---- keywords: most specific first (Adobe weighs the first 10 most)
    if kind == "calendar" and col_txt and bgname and bgname.lower() not in col_txt.lower():
        col_txt = f"{col_txt} and {bgname.title()}"
    if kind == "calendar" and col_txt and col_txt not in title:     # colors keep same-type pages from sharing a title
        if "Printable Vector" in title:
            title = title.replace("Printable Vector", f"{col_txt} Printable Vector", 1)
        elif ", Vector " in title:
            title = title.replace(", Vector ", f", {col_txt} Vector ", 1)
    ordered = []
    skw = []
    if season:
        from .seasons import SEASONS
        skw = SEASONS[season]["keywords"]
        if not seasonal_motifs:   # colors only: don't claim seasonal motifs that aren't drawn
            skw = [skw[0], "seasonal", f"{skw[0]} colors"]
    subj_kw = core.lower()
    focus = [k for k in info.get("focus_kw", []) if k]          # the sector / label the picture shows (energy stocks...)
    ordered += focus[:3] + motifs[:4] + ([subj_kw] if len(subj_kw.split()) <= 3 else []) + skw[:4] + focus[3:]
    must = {"background": ["background", "vector", "flat" if info.get("themed") else "abstract background"],
            "pattern": ["seamless pattern", "vector", "pattern"],
            "icons": ["icon", "icon set" if not info.get("single") else "symbol", "vector"],
            "ornament": ["vector", "design element", "isolated"],
            "infographic": ["infographic", "template", "diagram"],
            "calendar": [f"{info.get('year')} calendar" if info.get("style") != "advent" else "advent calendar", "calendar", "planner"]}[kind]
    if style == "festive" and skw:
        must = ["background", "vector", f"{skw[0]} background"]
    if kind == "background" and info.get("noun") == "":       # titled without "Background": maps, sets, posters, 3D art; not "flat"
        words = set(re.findall(r"[a-z]+", " ".join([str(info.get("subject", ""))] + list(info.get("tags", []))).lower()))
        must = ["vector", "illustration"]
        if words & {"map", "maps", "atlas", "cartography"}:    # only real maps are called one
            must = ["map"] + must
        elif "background" in info.get("tags", []):
            must = ["abstract background"] + must
    if info.get("must"):
        must = list(info["must"])
    ordered += must
    if kind == "pattern":
        ordered += [f"{m} pattern" for m in motifs[:2] if len(m.split()) <= 2]
    if kind == "icons":
        th = (slabel or info.get("theme", "")).lower()
        ordered += [f"{th} icons" if not info.get("single") else f"{subj_kw.replace(' icon', '')} icon",
                    ICON_STYLE_SET.get(style, "line").lower() + (" icons" if not info.get("single") else " icon")]
    ordered += motifs[4:] + skw[4:]
    ordered += tags
    ordered += [u.lower() for u in uses]
    if cnames:
        noun = {"background": "background", "pattern": "pattern"}.get(kind)
        if noun:
            ordered += [f"{cnames[0]} {noun}"]
    if kind != "icons":
        ordered += cnames[:2] + ([bgname] if bgname and kind in ("background", "pattern") else [])
    generic = [g for g in GENERIC[info.get("generic_key") or ("planner" if info.get("planner") else kind)] if not (info.get("themed") and g == "abstract")]
    if kind == "background" and not cs_txt and style != "festive":
        generic = [g for g in generic if g != "copy space"]
    rng.shuffle(generic)
    ordered += generic

    kws, wordcount = [], {}
    for k in ordered:
        k = _clean_kw(k)
        if not k or k in kws or any(b == k or (" " in b and b in k) for b in BANNED):
            continue
        words = k.split()
        if len(words) > 4:
            continue
        if any(wordcount.get(w, 0) >= 3 for w in words) and len(words) > 1:
            continue
        kws.append(k)
        for w in words:
            wordcount[w] = wordcount.get(w, 0) + 1
    if info.get("single"):     # one icon: no set / pack / collection words
        kws = [k for k in kws if not any(w in k.split() for w in ("set", "sets", "pack", "collection", "icons"))]
    if "isometric" in {t.lower() for t in info.get("tags", [])}:     # 3D, so not "flat"
        kws = [k for k in kws if k not in ("flat", "flat design", "flat illustration")]
    target = rng.randint(36, 40)
    kws = kws[:target]
    # colour words can be added to a title after it was cased: case the finished titles once more
    title = _fix_case(title_case(title))
    short = _fix_case(title_case(short))
    return {"title": title, "adobe_title": short, "description": desc, "keywords": kws}
