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
    "ornament": ["vector", "illustration", "design element", "decorative", "ornament", "isolated", "graphic",
                 "template", "copy space", "classic", "elegant", "label", "emblem", "badge", "sticker",
                 "certificate", "stamp", "retro", "vintage", "premium", "quality", "award", "seal", "decoration",
                 "border", "invitation", "wedding", "greeting card", "flat", "simple", "collection", "set"],
}

KIND_NOUN = {"background": "Background", "pattern": "Seamless Pattern", "icons": "", "ornament": ""}

SMALL = {"and", "or", "on", "in", "of", "the", "a", "an", "with", "for", "to", "at"}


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

    if kind == "background":
        lead = rng.choice(["Abstract", "Modern Abstract", "Minimal Abstract", "Flat Abstract"])
        title = f"{lead} {subject} Background in {_join(cnames[:3])} Colors, Vector Illustration"
        desc = f"Flat vector {subject.lower()} background in {_join(cnames)} tones, suitable for banners, covers, posters and presentations."
    elif kind == "pattern":
        lead = rng.choice(["Seamless", "Seamless Repeating", "Cute Seamless", "Modern Seamless"])
        title = f"{lead} {subject} Pattern on {bgname.title()} Background, Vector Illustration"
        desc = f"Seamless repeating vector pattern of {', '.join(motifs[:3])} in {_join(cnames)} on a {bgname} background, ready for fabric, wrapping paper and surface design."
    elif kind == "icons":
        n = info.get("count", 9)
        st = {"line": "Line", "circle": "Circle Line", "square": "Rounded Square Line", "duotone": "Duotone Line"}[info["style"]]
        title = f"{n} {info['theme'].title()} {st} Icons Set, Simple Outline Vector Symbols"
        desc = f"Set of {n} {info['theme']} line icons including {', '.join(motifs[:5])}, with editable strokes on a {bgname} background."
    else:
        title = f"{subject} Vector Set in {_join(cnames[:2])}" if info["style"] in ("badges", "dividers") \
            else f"{subject} in {_join(cnames[:2])}, Vector Illustration"
        desc = f"{subject} with no text, flat vector design elements in {_join(cnames)}, ready for your own wording."
    title = title_case(title)
    if len(title) > 200:
        title = title[:197].rsplit(" ", 1)[0]

    # ---- keywords: specific first
    ordered = []
    ordered += motifs
    ordered += [subject.lower()]
    if kind == "pattern":
        ordered += [f"{m} pattern" for m in motifs[:2]] + ["seamless pattern"]
    if kind == "background":
        ordered += ["abstract background"]
    if kind == "icons":
        ordered += [f"{info['theme']} icons", "line icons", "outline icons"]
    ordered += info.get("tags", [])
    ordered += cnames + ([bgname] if bgname else [])
    generic = GENERIC[kind][:]
    rng.shuffle(generic)
    # keep a few must-haves early
    must = {"background": ["background", "vector", "abstract"], "pattern": ["seamless", "pattern", "vector"],
            "icons": ["icon", "icon set", "vector"], "ornament": ["vector", "design element", "isolated"]}[kind]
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
    target = rng.randint(34, 40)
    kws = kws[:target]
    return {"title": title, "description": desc, "keywords": kws}
