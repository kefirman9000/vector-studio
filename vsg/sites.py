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
}
SITE_ORDER = list(SITES)

SS_CATEGORIES = ["Abstract", "Animals/Wildlife", "Arts", "Backgrounds/Textures", "Beauty/Fashion", "Buildings/Landmarks",
                 "Business/Finance", "Celebrities", "Education", "Food and Drink", "Healthcare/Medical", "Holidays",
                 "Industrial", "Interiors", "Miscellaneous", "Nature", "Objects", "Parks/Outdoor", "People", "Religion",
                 "Science", "Signs/Symbols", "Sports/Recreation", "Technology", "Transportation", "Vintage"]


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
             "food": "Food and Drink", "health": "Healthcare/Medical", "education": "Education", "travel": "Transportation",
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
            [r["files"]["shutterstock"], plain(r["title"])[:200], ",".join(r["keywords"][:50]), ",".join(r["ss_categories"]),
             "Yes", "No", "No"] for r in records if "shutterstock" in r["files"]]
    if site == "depositphotos":
        return "depositphotos.csv", ["Filename", "Description", "Keywords", "Editorial", "Nudity", "Releases"], [
            [r["files"]["depositphotos"], plain(r["title"]), ",".join(r["keywords"][:50]), "no", "no", ""]
            for r in records if "depositphotos" in r["files"]]
    if site == "123rf":
        return "123rf.csv", ["oldfilename", "123rf_filename", "description", "keywords", "country"], [
            [r["files"]["123rf"], "", plain(r["title"]), ",".join(r["keywords"][:50]), ""]
            for r in records if "123rf" in r["files"]]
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
