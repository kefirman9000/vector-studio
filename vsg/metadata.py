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
    "background": ["abstract", "background", "backdrop", "wallpaper", "banner", "cover", "poster", "template",
                   "modern", "minimal", "flat design", "shape", "graphic", "art", "decoration", "texture",
                   "layout", "presentation", "web", "digital", "creative", "colorful", "simple",
                   "contemporary", "trendy", "vector", "illustration", "design", "card", "social media",
                   "flyer", "brochure", "header", "frame"],
    "pattern": ["seamless", "pattern", "repeat", "tile", "texture", "wallpaper", "fabric", "textile", "print",
                "wrapping paper", "gift wrap", "surface design", "decor", "ornament", "scrapbook", "packaging",
                "endless", "vector", "illustration", "graphic", "decorative", "background", "cloth", "apparel",
                "stationery", "cute", "modern", "simple", "flat", "backdrop", "seamless background", "swatch"],
    "icons": ["icon", "icon set", "collection", "symbol", "sign", "line", "pictogram", "ui", "ux", "web",
              "app", "interface", "button", "website", "mobile", "minimal", "simple", "flat", "vector",
              "illustration", "isolated", "element", "graphic", "design", "pack", "linear", "thin line",
              "infographic", "business", "concept", "set", "modern"],
    "infographic": ["infographic", "template", "diagram", "business", "presentation", "chart", "data", "report", "layout",
                    "elements", "design", "graphic", "workflow", "strategy", "plan", "analysis", "concept", "corporate",
                    "marketing", "information", "modern", "flat", "icons", "web", "banner", "brochure", "annual report",
                    "data visualization", "management", "success", "growth", "steps"],
    "ornament": ["vector", "illustration", "design element", "decorative", "ornament", "isolated", "graphic",
                 "template", "copy space", "classic", "elegant", "label", "emblem", "badge", "sticker",
                 "certificate", "stamp", "retro", "vintage", "premium", "quality", "award", "seal", "decoration",
                 "border", "invitation", "wedding", "greeting card", "flat", "simple", "collection", "set"],
}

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
    words = s.split()
    out = []
    for i, w in enumerate(words):
        lw = w.lower()
        if 0 < i < len(words) - 1 and lw in SMALL:
            out.append(lw)
        else:
            out.append(lw[:1].upper() + lw[1:])
    return " ".join(out)


def _clean_kw(k):
    k = re.sub(r"[^a-z0-9 ]", "", k.lower())
    return re.sub(r"\s+", " ", k).strip()


def _join(names):
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def build(info, rng):
    kind = info["kind"]
    cnames = color_names(info.get("colors", []), 3)
    bgname = color_names([info["bg"]], 1)[0] if info.get("bg") else ""
    subject = info["subject"]
    motifs = info.get("motifs", [])

    season = info.get("season")
    slabel = ""
    if season:
        from .seasons import SEASONS
        slabel = SEASONS[season]["label"]
    seasonal_motifs = bool(season) and (kind == "icons" or info.get("style") in ("festive", "scatter", "floral"))

    if kind == "infographic":
        title = f"{subject} Infographic Template With Icons in {_join(cnames[:3])}, Flat Business Diagram"
        desc = f"Infographic template: {subject.lower()} with line icons and placeholder text bars in {_join(cnames)}, ready for your own text."
    elif kind == "background" and info.get("style") == "festive":
        fm = [m for m in motifs if m not in ("copy space", "dots", "border", "frame")][:3] or motifs[:1]
        title = f"{slabel} Background With {_join([m.title() for m in fm])}, Copy Space Flat Vector Illustration"
        desc = f"Festive {slabel} vector background with {', '.join(motifs[:4])} around empty copy space for your text, in {_join(cnames)}."
    elif kind == "pattern" and seasonal_motifs:
        lead = rng.choice(["Seamless", "Cute Seamless", "Seamless Repeating"])
        title = f"{lead} {slabel} Pattern With {_join([m.title() for m in motifs[:3]])} on {bgname.title()} Background, Vector"
        desc = f"Seamless {slabel} vector pattern of {', '.join(motifs[:4])} in {_join(cnames)} on a {bgname} background, for gift wrap, fabric and holiday cards."
    elif kind == "background" and info.get("themed"):
        lead = rng.choice(["Flat", "Modern", "Colorful", "Bright", ""])
        title = f"{lead} {subject} Background in {_join(cnames[:3])} Colors, Vector Illustration".strip()
        desc = f"Flat vector {subject.lower()} background in {_join(cnames)}, for banners, posters, covers, social media and presentations."
    elif kind == "background":
        lead = rng.choice(["Abstract", "Modern Abstract", "Minimal Abstract", "Flat Abstract"])
        title = f"{lead} {subject} Background in {_join(cnames[:3])} Colors, Vector Illustration"
        desc = f"Flat vector {subject.lower()} background in {_join(cnames)} tones, suitable for banners, covers, posters and presentations."
    elif kind == "pattern":
        lead = rng.choice(["Seamless", "Seamless Repeating", "Cute Seamless", "Modern Seamless"])
        title = f"{lead} {subject} Pattern on {bgname.title()} Background, Vector Illustration"
        desc = f"Seamless repeating vector pattern of {', '.join(motifs[:3])} in {_join(cnames)} on a {bgname} background, ready for fabric, wrapping paper and surface design."
    elif kind == "icons" and info.get("single"):
        st = ICON_STYLE_SINGLE.get(info["style"], "Line")
        title = f"{subject.replace(' Icon', '')} {st} Icon, Simple Vector Symbol for Web and App"
        desc = f"Single {subject.lower()} in {st.lower()} style, {', '.join(motifs[:2])}, outlined shapes on a transparent background."
    elif kind == "icons":
        n = info.get("count", 9)
        st = ICON_STYLE_SET.get(info["style"], "Line")
        title = f"{n} {info['theme'].title()} {st} Icons Set, Simple Outline Vector Symbols"
        if season:
            title = f"{n} {slabel} {st} Icons Set, Simple Outline Vector Symbols"
        desc = f"Set of {n} {info['theme']} line icons including {', '.join(motifs[:5])}, with editable strokes on a {bgname} background."
    else:
        title = f"{subject} Vector Set in {_join(cnames[:2])}" if info["style"] in ("badges", "dividers") \
            else f"{subject} in {_join(cnames[:2])}, Vector Illustration"
        desc = f"{subject} with no text, flat vector design elements in {_join(cnames)}, ready for your own wording."
    cs = info.get("copy_space")
    if cs and kind == "background" and "Copy Space" not in title:
        where = {"left": " on the Left", "right": " on the Right", "top": " at the Top", "bottom": " at the Bottom"}.get(cs, "")
        title = title.replace(", Vector Illustration", f" With Copy Space{where}, Vector Illustration") if ", Vector Illustration" in title else title + f" With Copy Space{where}"
    if season and not seasonal_motifs:
        if kind == "pattern":
            title = f"{slabel} Colors " + title
        else:
            title = title.replace(" in ", f" in {slabel} ", 1) if " in " in title else f"{slabel} " + title
    title = title_case(title).replace("Valentine'S", "Valentine's").replace(" Ui ", " UI ").replace(" Ai ", " AI ").replace("Abc ", "ABC ").replace(" Dna ", " DNA ").replace("Eid Al-adha", "Eid al-Adha").replace(" 3d ", " 3D ").replace(" 70s ", " 70s ")
    title = re.sub(r"\b(\w+) (\w+ )?\1\b", lambda mm: mm.group(0) if mm.group(1).lower() in ("and", "of") else mm.group(1) + " " + (mm.group(2) or ""), title).replace("  ", " ")
    if len(title) > 200:
        title = title[:197].rsplit(" ", 1)[0]

    # ---- keywords: specific first
    ordered = []
    skw = []
    if season:
        from .seasons import SEASONS
        skw = SEASONS[season]["keywords"]
        if not seasonal_motifs:   # colors only: don't claim seasonal motifs that aren't drawn
            skw = [skw[0], "seasonal", f"{skw[0]} colors"]
    ordered += motifs[:4] + skw[:4] + motifs[4:] + skw[4:]
    ordered += [subject.lower()]
    if kind == "pattern":
        ordered += [f"{m} pattern" for m in motifs[:2]] + ["seamless pattern"]
    if kind == "background" and not info.get("themed"):
        ordered += ["abstract background"]
    if kind == "icons":
        ordered += [f"{info['theme']} icons", "line icons", "outline icons"]
    ordered += info.get("tags", [])
    ordered += cnames + ([bgname] if bgname else [])
    generic = [g for g in GENERIC[kind] if not (info.get("themed") and g == "abstract")]
    rng.shuffle(generic)
    # keep a few must-haves early
    must = {"background": ["background", "vector", "flat" if info.get("themed") else "abstract"], "pattern": ["seamless", "pattern", "vector"],
            "icons": ["icon", "icon set", "vector"], "ornament": ["vector", "design element", "isolated"],
            "infographic": ["infographic", "template", "diagram"]}[kind]
    ordered = ordered[:8] + must + ordered[8:] + generic

    kws, wordcount = [], {}
    for k in ordered:
        k = _clean_kw(k)
        if not k or k in kws or any(b == k or (" " in b and b in k) for b in BANNED):
            continue
        words = k.split()
        if any(wordcount.get(w, 0) >= 3 for w in words) and len(words) > 1:
            continue
        kws.append(k)
        for w in words:
            wordcount[w] = wordcount.get(w, 0) + 1
    if info.get("single"):     # one icon: no set / pack / collection words
        kws = [k for k in kws if not any(w in k.split() for w in ("set", "sets", "pack", "collection", "icons"))]
    target = rng.randint(34, 40)
    kws = kws[:target]
    return {"title": title, "description": desc, "keywords": kws}
