"""Ready-made category mixes for batches: "Top sellers", "In season now", "My best sellers", themed groups and more.

Each preset turns into a {category: weight} dict (weights 0-10, the same scale as the Category mix sliders), so it
plugs straight into batch.plan_mixed(cats=...) and the mix dialog.

"Top sellers" starts from what sells steadily on the big agencies for vector contributors (patterns, backgrounds,
business and tech, icons and infographics, frames and badges, cards, concept illustrations with people), lifts the
categories whose holidays are coming up (agencies advise uploading 2-6 months ahead), and, when sales reports have
been imported on the Results tab, leans towards the categories that actually earn for this contributor."""
import datetime
import os

from . import batch, seasons

# Steady sellers for vector contributors on Adobe Stock / Shutterstock (0-10). Categories not listed count 1.
MARKET = {
    "Seamless patterns": 9, "Modern abstract backgrounds": 8, "Abstract backgrounds": 7, "Finance & business": 7,
    "Icon sets": 7, "Infographic elements": 7, "People & concept scenes": 7, "Character styles": 7, "Abstract face art": 5, "Pop graffiti figures": 3, "Tech & digital": 6, "AI & futuristic": 6,
    "Borders & design elements": 5, "Badges, frames, dividers": 5, "Cards & invitations": 5, "Textures": 5,
    "Medical & science": 5, "Eco & green energy": 5, "Isometric": 5, "Sale banners & tags": 5, "Botanical": 5,
    "Collections & stickers": 4, "Social media highlights": 4, "Cybersecurity": 4, "World maps": 4,
    "Emblems & certificates": 4, "Logo symbols": 4, "Retro 3D & dither": 5, "Valentine's Day": 3, "Holiday scenes": 3, "Metal band logos": 1, "Graffiti writing": 2, "Bling lettering": 2, "Glitter graphics (2000s)": 2, "Gangster glitter": 2, "Holographic foil": 6, "Underground": 3, "3D icons & shapes": 4, "Food & drink": 4, "Mandalas & geometric": 3,
    "Flags of the world": 3, "Calendars": 3, "Travel & summer": 3, "Christmas": 3, "Holidays (paper cut)": 3,
    "Retro posters": 3, "Kids": 3, "Kids worksheets": 3, "Packaging labels": 3, "Beauty & spa": 3,
    "Wedding stationery": 2, "Planners & lists": 2, "Zodiac & astrology": 2, "Retro & love": 2, "Music": 2,
    "Sports & fitness": 2, "Back to school": 2, "Kawaii": 2, "World cultures": 2, "Tools & construction": 2,
}

# Which categories a coming holiday or season lifts.
SEASON_CATS = {
    "christmas": ["Christmas", "Holiday scenes", "Holidays (paper cut)", "Cards & invitations", "Borders & design elements", "Seamless patterns"],
    "winter": ["Christmas", "Holiday scenes", "Seamless patterns", "Textures"],
    "new_year": ["Calendars", "Holiday scenes", "Planners & lists", "Cards & invitations", "Holidays (paper cut)"],
    "hanukkah": ["Holidays (paper cut)", "Cards & invitations"],
    "valentine": ["Valentine's Day", "Retro & love", "Cards & invitations", "Seamless patterns", "Holidays (paper cut)"],
    "lunar_new_year": ["Japanese New Year & seasons", "Holiday scenes", "Holidays (paper cut)", "Cards & invitations"],
    "easter": ["Holidays (paper cut)", "Holiday scenes", "Cards & invitations", "Botanical"],
    "spring": ["Botanical", "Seamless patterns", "Eco & green energy"],
    "earth_day": ["Eco & green energy", "World maps"],
    "mothers_day": ["Cards & invitations", "Botanical", "Beauty & spa"],
    "graduation": ["Cards & invitations", "Badges, frames, dividers", "Emblems & certificates"],
    "summer": ["Travel & summer", "Food & drink", "Sports & fitness"],
    "pride": ["Flags of the world", "Social media highlights"],
    "juneteenth": ["Flags of the world", "Holidays (paper cut)"],
    "independence": ["Flags of the world", "Holiday scenes", "Holidays (paper cut)", "Retro posters"],
    "back_to_school": ["Back to school", "Kids worksheets", "Kids", "Planners & lists", "Medical & science"],
    "autumn": ["Botanical", "Holiday scenes", "Seamless patterns", "Food & drink"],
    "high_holidays": ["Holidays (paper cut)", "Cards & invitations"],
    "oktoberfest": ["Food & drink", "Retro posters"],
    "halloween": ["Holidays (paper cut)", "Holiday scenes", "Seamless patterns", "Kids"],
    "dia_muertos": ["Holidays (paper cut)", "World cultures"],
    "diwali": ["Holidays (paper cut)", "Mandalas & geometric", "World cultures"],
    "thanksgiving": ["Holidays (paper cut)", "Food & drink", "Cards & invitations"],
    "ramadan": ["Holidays (paper cut)", "Mandalas & geometric", "World cultures"],
    "eid_al_adha": ["Holidays (paper cut)", "Mandalas & geometric"],
    "holi": ["Holidays (paper cut)", "World cultures"],
    "st_patricks": ["Holidays (paper cut)", "Holiday scenes", "Seamless patterns"],
}
SEASONAL = {c for cs in SEASON_CATS.values() for c in cs} - {"Seamless patterns", "Textures", "Botanical", "Food & drink",
                                                             "Cards & invitations", "Borders & design elements"}

GROUPS = {
    "Business & tech": ["Finance & business", "Tech & digital", "Tech news", "Cybersecurity", "AI & futuristic",
                        "Infographic elements", "Icon sets", "Isometric", "People & concept scenes", "3D icons & shapes"],
    "Backgrounds & textures": ["Abstract backgrounds", "Modern abstract backgrounds", "Textures", "Seamless patterns",
                               "Tech & digital", "Mandalas & geometric"],
    "Print & stationery": ["Cards & invitations", "Wedding stationery", "Calendars", "Planners & lists", "Retro posters",
                           "Packaging labels", "Badges, frames, dividers", "Borders & design elements", "Emblems & certificates"],
    "Icons & UI elements": ["Icon sets", "3D icons & shapes", "Infographic elements", "Social media highlights",
                            "Collections & stickers", "Badges, frames, dividers", "Sale banners & tags"],
    "Kids & education": ["Kids", "Kids worksheets", "Back to school", "Kawaii", "Medical & science", "Fantasy & treasure maps"],
    "World & travel": ["World maps", "Flags of the world", "Travel & summer", "World cultures", "Japanese New Year & seasons"],
    "Nature & lifestyle": ["Botanical", "Eco & green energy", "Food & drink", "Beauty & spa", "Sports & fitness", "Music"],
}


def _known(w):
    """Only categories this version has, scaled so the biggest weight is 10 (the slider scale), whole numbers >= 1."""
    w = {c: float(v) for c, v in w.items() if c in batch.CATEGORIES and v and float(v) > 0}
    if not w:
        return {}
    top = max(w.values())
    return {c: max(1, int(round(10 * v / top))) for c, v in w.items()}


def upcoming(month=None, lo=None, hi=None):
    """Seasons to make now for (their peak is lo..hi months ahead)."""
    month = month or datetime.date.today().month
    return seasons.make_now(month, lo, hi)


def in_season(month=None):
    w = {}
    for s in upcoming(month):
        for i, c in enumerate(SEASON_CATS.get(s, [])):
            w[c] = w.get(c, 0) + (3 if i == 0 else 2)
    return _known(w)


def my_sales():
    """{category: weight} from the imported sales/earnings reports (Results tab); {} when there are none."""
    try:
        from . import results
        rows = results.summary()
    except Exception:
        return {}
    w = {}
    for a in rows:
        val = a["earn"] or a["sales"] * 0.5
        if not val:
            continue
        cat = a.get("category") if a.get("category") in batch.CATEGORIES else next(
            (c for c, (k, mod) in batch.CATEGORIES.items() if k == a["kind"] and a["style"] in mod.STYLES), None)
        if cat:
            w[cat] = w.get(cat, 0) + val
    return _known(w)


def made_counts(out_root):
    """{category: designs made} from the batches in the output folder."""
    try:
        from . import uploader
        n = {}
        for b in uploader.find_batches(out_root):
            for r in uploader.batch_records(b):
                c = r.get("category")
                if c:
                    n[c] = n.get(c, 0) + 1
        return n
    except Exception:
        return {}


def top_sellers(month=None):
    """Market steady sellers, lifted for what's in season, then leaning towards the contributor's own sales."""
    w = {c: float(MARKET.get(c, 1)) for c in batch.CATEGORIES}
    up = upcoming(month)
    for c in w:
        if c in SEASONAL:
            w[c] *= 0.35                                  # holiday categories only count when their holiday is coming
    lift = {}
    for s in up:                                          # one lift per category, however many holidays name it
        for i, c in enumerate(SEASON_CATS.get(s, [])):
            lift[c] = max(lift.get(c, 0), 4 if i == 0 else 2)
    for c, v in lift.items():
        if c in w:
            w[c] = max(w[c], MARKET.get(c, 1) * 0.6) + v
    mine = my_sales()
    if mine:
        tot = sum(mine.values())
        for c, v in mine.items():
            w[c] = w.get(c, 1) + 12 * v / tot              # up to a strong lean on what earns for you
    return _known({c: v for c, v in w.items() if v >= 3.0})


def evergreen():
    return _known({c: MARKET.get(c, 1) for c in batch.CATEGORIES if c not in SEASONAL})


def fresh(out_root):
    """Categories made least so far come up most (a never-made category weighs 10)."""
    n = made_counts(out_root)
    if not n:
        return {c: 1 for c in batch.CATEGORIES}
    hi = max(n.values())
    return _known({c: 1 + 9 * (1 - n.get(c, 0) / hi) for c in batch.CATEGORIES})


def group(name):
    return _known({c: 5 for c in GROUPS[name]})


# name -> (one-line description, function(out_root) -> weights)
PRESETS = {
    "⭐ Top sellers": ("Steady sellers on the big agencies, plus what's in season now, leaning towards your own best sellers "
                      "when sales reports are imported.", lambda root: top_sellers()),
    "💰 My best sellers": ("Only the categories that earn in your imported sales reports (Results tab).", lambda root: my_sales()),
    "📅 In season now": ("Categories for the holidays coming up in the next 2-6 months, when agencies want them.",
                        lambda root: in_season()),
    "🌲 Evergreen": ("Sells all year: no holiday categories.", lambda root: evergreen()),
    "✨ Least made first": ("The categories you've made least come up most, to fill gaps in your portfolio.", fresh),
    **{("💼 " if g == "Business & tech" else "🎨 " if g.startswith("Back") else "🖨 " if g.startswith("Print") else
        "🧩 " if g.startswith("Icons") else "🧒 " if g.startswith("Kids") else "🌍 " if g.startswith("World") else "🌿 ") + g:
       (f"Only {g.lower()}.", (lambda root, g=g: group(g))) for g in GROUPS},
    "⚖ Even": ("Every category alike.", lambda root: {c: 1 for c in batch.CATEGORIES}),
}


def weights(name, out_root="output"):
    """The {category: weight} of a preset ({} if it has nothing, e.g. My best sellers before any report)."""
    if name not in PRESETS:
        return {}
    try:
        return PRESETS[name][1](out_root) or {}
    except Exception:
        return {}


def describe(name):
    return PRESETS.get(name, ("", None))[0]
