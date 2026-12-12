"""Where the vectors can be sold, each site's rules, and how to package for it.

Rules gathered from each agency's contributor help pages (Dec 2026):
- Adobe Stock: AI/EPS/SVG uploaded on their own (no ZIP, no JPEG), 15-65 MP, <=45 MB, RGB. CSV: Filename
  (<=30 chars), Title (<=70 chars, no commas or special characters), Keywords (<=50; no content-type words
  such as "vector" or "illustration"), Category (number), Releases.
- Shutterstock: EPS (Illustrator 8/10 compatible) only, 4-25 MP measured on the artwork, <=100 MB.
  7-50 keywords, 1-2 categories from its list. CSV: Filename, Description, Keywords, Categories,
  Illustration, Mature Content, Editorial.
- Vecteezy: EPS 10, 4-25 MP, <=50 MB, no objects outside the artboard.
- Freepik: EPS plus a JPG preview with the same name (JPG 2000-8000 px); EPS 0.5-80 MB.
- Depositphotos: ZIP holding the EPS and a JPG preview of at least 2400 x 1600 px, ZIP <=50 MB.
- 123RF: EPS and JPG with the same file name.
- Dreamstime: vectors go in as a high-resolution JPG (the main file, FTP root) plus the EPS with the same name
  in the FTP "additional" subfolder (FTP upload.dreamstime.com, user = numeric account ID). Metadata: their
  image spreadsheet (Filename, Image Name, Description, Category 1-3, keywords, Free, W-EL, P-EL, SR-EL,
  SR-Price, Editorial, MR doc Ids, Pr Docs), uploaded to the FTP root once the JPGs show in Unfinished.
  Category numbers are Dreamstime's own (186 = Illustrations & Clipart > Vector, 112 = Abstract > Backgrounds...).
Upload servers are the ones IPTC Tagger / StockUp use.
"""
import csv
import io
import os
import re
import unicodedata
import zipfile

ADOBE_CATEGORY = {"background": 8, "pattern": 8, "icons": 8, "ornament": 8, "infographic": 3, "calendar": 8}
ADOBE_TECH_CATEGORY = 19
CONTENT_TYPE_WORDS = {"vector", "vectors", "illustration", "illustrations", "vector illustration", "eps", "svg",
                      "vector art", "clipart", "clip art", "graphic", "graphics"}

SITES = {
    "adobe": {
        "label": "Adobe Stock", "short": "AD", "formats": ["eps", "svg"], "mp": (15, 65), "max_mb": 45,
        "preview": None, "zip": False, "trim": False, "kw_max": 49,
        "ftp": {"protocol": "sftp", "host": "sftp.contributor.adobestock.com", "port": 22},
        "login_hint": "Copy the SFTP username and password from Adobe's Upload page (shown once you're eligible).",
        "after": "In Adobe Stock › Uploaded Files › New, click Upload CSV and choose adobe_stock.csv.",
    },
    "shutterstock": {
        "label": "Shutterstock", "short": "SS", "formats": ["eps"], "mp": (4, 25), "max_mb": 100,
        "preview": None, "zip": False, "trim": False, "kw_max": 50,
        "ftp": {"protocol": "ftps", "host": "ftps.shutterstock.com", "port": 21},
        "login_hint": "Your Shutterstock contributor email or username, and password.",
        "after": "When the files show up on Shutterstock's Submit page (a few minutes), click CSV and choose shutterstock.csv.",
    },
    "vecteezy": {
        "label": "Vecteezy", "short": "VZ", "formats": ["eps"], "mp": (4, 25), "max_mb": 50,
        "preview": None, "zip": False, "trim": True, "kw_max": 50, "needs_host": True,
        "ftp": {"protocol": "sftp", "host": "", "port": 22},
        "login_hint": "In Vecteezy's contributor dashboard › Upload › sFTP: the host, username and password.",
        "after": "Finish titles and keywords on Vecteezy's Add Data page (the EPS carries them too).",
    },
    "freepik": {
        "label": "Freepik", "short": "FP", "formats": ["eps"], "mp": (4, 65), "max_mb": 80,
        "preview": 4000, "zip": False, "trim": False, "kw_max": 50, "needs_host": True, "min_mb": 0.5,
        "ftp": {"protocol": "ftp", "host": "", "port": 21},
        "login_hint": "Freepik contributor panel › Upload › FTP (FTP opens after 500 published files): host, user, password.",
        "after": "In Freepik's Upload section, add metadata.csv or check the titles and keywords.",
    },
    "depositphotos": {
        "label": "Depositphotos", "short": "DP", "formats": ["eps"], "mp": (4, 65), "max_mb": 50,
        "preview": 4000, "zip": True, "trim": False, "kw_max": 50,
        "ftp": {"protocol": "ftp", "host": "ftp.depositphotos.com", "port": 21},
        "login_hint": "Your Depositphotos username and password (the same as the website).",
        "after": "Upload depositphotos.csv in Depositphotos' upload tool to set descriptions and keywords.",
    },
    "123rf": {
        "label": "123RF", "short": "RF", "formats": ["eps"], "mp": (4, 65), "max_mb": 100,
        "preview": 4000, "zip": False, "trim": False, "kw_max": 50,
        "ftp": {"protocol": "ftp", "host": "ftp.123rf.com", "port": 21},
        "login_hint": "Your 123RF username and password.",
        "after": "In 123RF's contributor area, upload 123rf.csv for the descriptions.",
    },
    "dreamstime": {
        "label": "Dreamstime", "short": "DT", "formats": ["eps"], "mp": (3, 80), "max_mb": 80,
        "preview": None, "zip": False, "trim": False, "kw_max": 80, "jpg_main": True, "additional_dir": "additional",
        "ftp": {"protocol": "ftp", "host": "upload.dreamstime.com", "port": 21},
        "login_hint": "Your Dreamstime account ID (the number, not your username) and your password.",
        "after": "Dreamstime: the JPGs go to your FTP folder and the EPS files to its 'additional' subfolder. Once the JPGs show "
                 "in Unfinished files, upload dreamstime.csv to the same FTP folder (or fill them in on the site).",
    },
}
SITE_ORDER = list(SITES)

DT_VECTOR = 186
DT_CATEGORIES = {"background": 112, "pattern": 199, "icons": 198, "ornament": 167, "infographic": 74, "calendar": 202}
DT_SEASON = {"christmas": 190, "winter": 190, "new_year": 189, "thanksgiving": 191, "halloween": 192, "easter": 193,
             "valentine": 194, "mothers_day": 195, "diwali": 203, "lunar_new_year": 204, "ramadan": 205, "eid_al_adha": 205,
             "hanukkah": 208}


def dt_categories(info):
    """Up to three Dreamstime category numbers: Vector, the kind of design, then a holiday or topic."""
    kind, style = info.get("kind"), info.get("style", "")
    cats = [DT_VECTOR, DT_CATEGORIES.get(kind, 112)]
    if kind == "background" and style in ("sale", "banner") or info.get("subject", "").lower().endswith("banner"):
        cats[1] = 201
    season = info.get("season")
    if season:
        cats.append(DT_SEASON.get(season, 202))
    elif kind == "calendar" and info.get("countdown"):
        cats.append({"advent": 190, "ramadan": 205, "hanukkah": 208, "lent": 193, "diwali": 203, "lunar_new_year": 204}.get(style, 202))
    elif info.get("tech"):
        cats.append(106)
    elif "finance" in " ".join(info.get("tags", [])) or info.get("theme") in ("finance", "money and banking", "crypto", "investing"):
        cats.append(74)
    elif style in ("texture", "grain", "paper") or kind == "pattern":
        cats.append(141)
    out = []
    for c in cats:
        if c not in out:
            out.append(c)
    return out[:3]



def mp_range(sites):
    """The artboard megapixel range every chosen site accepts."""
    lo, hi = 0.0, 1e9
    for s in sites:
        a, b = SITES[s]["mp"]
        lo, hi = max(lo, a), min(hi, b)
    return lo, hi


def plain(text):
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return " ".join(text.replace("\n", " ").split())


def adobe_title(title):
    t = plain(title).replace("'", "")
    t = re.sub(r"[^A-Za-z0-9 \-]", " ", t)
    t = re.sub(r"\bVector Illustration\b|\bVector\b|\bIllustration\b", " ", t)
    t = " ".join(t.split()).strip(" -")
    if len(t) > 70:
        t = t[:71].rsplit(" ", 1)[0].rstrip(" -")
    words = t.split()
    while len(words) > 3 and words[-1].lower() in ("in", "and", "with", "on", "of", "for", "the", "a", "an", "at", "to"):
        words.pop()              # never end a shortened title on a dangling small word
    return " ".join(words)


def adobe_keywords(kws):
    return [k for k in kws if k not in CONTENT_TYPE_WORDS and not any(w in CONTENT_TYPE_WORDS for w in k.split())][:49]


def ss_categories(info):
    kind, style = info.get("kind"), info.get("style")
    if info.get("ss_categories"):
        return list(info["ss_categories"])
    if info.get("tech"):
        return ["Technology", "Backgrounds/Textures"]
    if kind == "background":
        second = "Nature" if style == "landscape" else ("Holidays" if info.get("season") and style == "festive" else "Abstract")
        return ["Backgrounds/Textures", second]
    if kind == "pattern":
        return ["Backgrounds/Textures", "Holidays" if info.get("season") and style in ("scatter", "floral") else
                ("Technology" if style == "circuit" else "Abstract")]
    if kind == "icons":
        theme = info.get("theme", "")
        if info.get("season"):
            return ["Signs/Symbols", "Holidays"]
        m = {"business": "Business/Finance", "finance": "Business/Finance", "technology": "Technology",
             "ai and data": "Technology", "mobile app": "Technology", "security": "Technology", "cybersecurity": "Technology", "money and banking": "Business/Finance", "web essentials": "Technology",
             "food": "Food and drink", "health": "Healthcare/Medical", "education": "Education", "travel": "Transportation",
             "nature": "Nature", "weather": "Nature", "ecommerce": "Business/Finance", "lifestyle": "Objects",
             "sports": "Sports/Recreation", "arrows and ui": "Signs/Symbols", "real estate": "Buildings/Landmarks", "music and media": "Arts"}
        return ["Signs/Symbols", m.get(theme, "Objects")]
    if kind == "infographic":
        return ["Business/Finance", "Signs/Symbols"]
    if kind == "calendar":
        return ["Objects", "Holidays"] if info.get("countdown") else ["Objects", "Signs/Symbols"]
    if style == "mandala":
        return ["Arts", "Abstract"]
    if style == "floralframe":
        return ["Arts", "Holidays"]
    return ["Signs/Symbols", "Vintage"] if style in ("badges", "badge", "labels") else ["Arts", "Vintage"]


def short_name(info, seed, ext):
    """<= 30 characters including the extension (Adobe's CSV limit), letters/digits/dashes only."""
    kind = {"background": "bg", "pattern": "pat", "icons": "ico", "ornament": "orn", "infographic": "inf", "calendar": "cal"}.get(info["kind"], "v")
    style = re.sub(r"[^a-z0-9]", "", info["style"].lower())[:9]
    return f"{kind}-{style}-{seed}.{ext}"


# ---- Shutterstock text, made exactly the way IPTC Tagger makes it (tagger_core.plain_text / title_case /
# plain_keywords / shutterstock_categories), so a CSV from either app looks the same.
SS_TEXT_MAX = 1024          # Shutterstock's one text field (shown as the title)
SS_CATEGORIES = ["Abstract", "Animals/Wildlife", "Arts", "Backgrounds/Textures", "Beauty/Fashion", "Buildings/Landmarks",
                 "Business/Finance", "Celebrities", "Education", "Food and drink", "Healthcare/Medical", "Holidays",
                 "Industrial", "Interiors", "Miscellaneous", "Nature", "Objects", "Parks/Outdoor", "People", "Religion",
                 "Science", "Signs/Symbols", "Sports/Recreation", "Technology", "Transportation", "Vintage"]
_SS_SYMBOL_WORDS = [("&", "and"), ("+", "plus"), ("@", "at"), ("%", "percent"), ("\u00b0", "degrees"),
                    ("\u20ac", "euro"), ("\u00a3", "pound"), ("\u00a5", "yen")]
_SS_SAFE_PUNCTUATION = " ,.-':;()/!?$"
_SS_PLAIN_LETTERS = {"\u00df": "ss", "\u00e6": "ae", "\u00c6": "AE", "\u0153": "oe", "\u0152": "OE", "\u00f8": "o", "\u00d8": "O",
                     "\u0142": "l", "\u0141": "L", "\u0111": "d", "\u0110": "D", "\u00f0": "d", "\u00fe": "th", "\u00de": "Th", "\u0131": "i"}
_SS_TYPOGRAPHY = {"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u2032": "'", "\u201c": "", "\u201d": "", "\u201e": "", '"': "",
                  "\u00ab": "", "\u00bb": "", "\u2013": " - ", "\u2014": " - ", "\u2010": "-", "\u2011": "-", "\u2026": " ",
                  "\u00b7": " ", "\u00d7": " x ", "\u2122": "", "\u00ae": "", "\u00a9": "", "\u2120": ""}
SS_SMALL_WORDS = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "nor", "of", "on",
                  "onto", "or", "over", "per", "the", "to", "up", "via", "vs", "with", "yet", "so"}


def ss_plain_text(text):
    """Stock-site safe, as IPTC Tagger's plain_text: symbols to words, accents to plain letters, curly quotes and
    long dashes to plain ones, anything else that isn't a letter, number or basic punctuation taken out."""
    t = text or ""
    for a, b in list(_SS_TYPOGRAPHY.items()) + list(_SS_PLAIN_LETTERS.items()):
        t = t.replace(a, b)
    for sym, word in _SS_SYMBOL_WORDS:
        t = t.replace(sym, f" {word} ")
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if ch.isascii() and (ch.isalnum() or ch in _SS_SAFE_PUNCTUATION or ch.isspace()))
    t = re.sub(r"\s*-\s*-+\s*", " - ", t)
    t = " ".join(t.split())
    t = re.sub(r"\s+([,.;:!?)])", r"\1", t).replace("( ", "(").replace("()", "")
    return t.strip(" ,;:-")


def ss_title_case(text):
    """IPTC Tagger's Title Case: each word capitalised except small words in the middle (on, for, with...); words
    that already have capitals inside (3D, iPhone, NASA) are left exactly as they are."""
    words = (text or "").split()
    out = []
    for i, word in enumerate(words):
        prev = out[-1] if out else ""
        starts = i == 0 or prev.endswith((":", "\u2013", "\u2014", "-", "|"))
        last = i == len(words) - 1

        def fix(part, edge):
            letters = [c for c in part if c.isalpha()]
            if not letters:
                return part
            if any(c.isupper() for c in letters[1:]):
                return part
            bare = part.lower().strip("()[]\"',;")
            if not edge and bare in SS_SMALL_WORDS:
                return part.lower()
            j = next(k for k, c in enumerate(part) if c.isalpha())
            return part[:j] + part[j].upper() + part[j + 1:]

        parts = word.split("-")
        out.append("-".join(fix(pt, starts or last or k > 0) for k, pt in enumerate(parts)))
    return " ".join(out)


def ss_description(title):
    """The Shutterstock Description cell: plain text in Title Case, never over the limit (cut at a word)."""
    t = ss_title_case(ss_plain_text(" ".join((title or "").split())))
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if len(t) > SS_TEXT_MAX:
        t = t[:SS_TEXT_MAX + 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return t


def ss_keywords(keywords, most=50):
    """Keywords as IPTC Tagger writes them: plain, no commas inside one, no repeats (ignoring case)."""
    out, seen = [], set()
    for k in keywords or []:
        p = ss_plain_text(" ".join(str(k).replace(",", " ").split())).strip()
        if p and p.casefold() not in seen:
            seen.add(p.casefold())
            out.append(p)
    return out[:most]


def ss_clean_categories(value):
    """Up to two valid Shutterstock category names, spelled exactly as Shutterstock (and IPTC Tagger) spell them.
    (This used to share its name with ss_categories(info) above and hid it, so every design was filed as Abstract.)"""
    known = {re.sub(r"[^a-z]", "", c.casefold()): c for c in SS_CATEGORIES}
    out = []
    for v in value or []:
        c = known.get(re.sub(r"[^a-z]", "", str(v).casefold()))
        if c and c not in out:
            out.append(c)
    return out[:2] or ["Abstract"]


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def csv_for(site, records):
    """(file name, header, rows) for one site's metadata spreadsheet."""
    if site == "adobe":
        return "adobe_stock.csv", ["Filename", "Title", "Keywords", "Category", "Releases"], [
            [r["files"]["adobe"], adobe_title(r.get("adobe_title") or r["title"]), ",".join(adobe_keywords(r["keywords"])), r["adobe_category"], ""]
            for r in records if "adobe" in r["files"]]
    if site == "shutterstock":
        return "shutterstock.csv", ["Filename", "Description", "Keywords", "Categories", "Illustration", "Mature Content",
                                    "Editorial"], [
            [r["files"]["shutterstock"], ss_description(r["title"]), ",".join(ss_keywords(r["keywords"])),
             ",".join(ss_clean_categories(r["ss_categories"])), "Yes", "No", "No"] for r in records if "shutterstock" in r["files"]]
    if site == "depositphotos":
        return "depositphotos.csv", ["Filename", "Description", "Keywords", "Editorial", "Nudity", "Releases"], [
            [r["files"]["depositphotos"], plain(r["title"]), ",".join(r["keywords"][:50]), "no", "no", ""]
            for r in records if "depositphotos" in r["files"]]
    if site == "123rf":
        return "123rf.csv", ["oldfilename", "123rf_filename", "description", "keywords", "country"], [
            [r["files"]["123rf"], "", plain(r["title"]), ",".join(r["keywords"][:50]), ""]
            for r in records if "123rf" in r["files"]]
    if site == "dreamstime":
        rows = []
        for r in records:
            if "dreamstime" not in r["files"]:
                continue
            cats = (list(r.get("dt_categories") or [DT_VECTOR]) + ["", "", ""])[:3]
            name = plain(r.get("adobe_title") or r["title"])[:120]
            desc = plain(r["title"] + ". " + r["description"])[:1000]
            rows.append([r["files"]["dreamstime"], name, desc, *cats, ",".join(r["keywords"][:80]),
                         0, 1, 1, 0, "", 0, "", ""])
        return "dreamstime.csv", ["Filename", "Image Name", "Description", "Category 1", "Category 2", "Category 3", "keywords",
                                  "Free", "W-EL", "P-EL", "SR-EL", "SR-Price", "Editorial", "MR doc Ids", "Pr Docs"], rows
    return "metadata.csv", ["Filename", "Title", "Description", "Keywords"], [
        [r["files"][site], plain(r["title"]), plain(r["description"]), ",".join(r["keywords"][:50])]
        for r in records if site in r["files"]]


def jpeg_with_xmp(img, path, meta):
    """Save a JPEG preview carrying the title, description and keywords as XMP (read by most agencies)."""
    from .export import _xmp_packet
    xmp = _xmp_packet(meta).encode("utf-8")
    img.convert("RGB").save(path, "JPEG", quality=92, xmp=xmp)


def zip_pair(zip_path, eps_path, jpg_path):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(eps_path, os.path.basename(eps_path))
        z.write(jpg_path, os.path.basename(jpg_path))
