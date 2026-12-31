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
- iStock / Getty Images (ESP): an EPS (Illustrator CS6 or older compatible, shapes closed, no stray points) paired
  with a high-quality JPG of the same name; files 3-256 MP. Raster illustrations start at 1900 x 2800 px, 4075 x
  4075 recommended, so the JPG is made at least that big. No FTP: the pairs are dragged into ESP's upload page.
  ESP reads the title, description and keywords embedded in the JPG and checks the keywords against Getty's
  controlled vocabulary (ones it doesn't know are flagged to pick from its list).
- Pond5: an EPS (Illustrator 10 compatible) and a JPG preview of at least 2000 x 2000 px with the same name, zipped
  together. File names: no spaces, dashes, accents or other special characters. FTP ftp.pond5.com with the
  separate FTP password from Dashboard > Account > FTP. Metadata: Uploads > Apply CSV with Pond5's template
  columns (as IPTC Tagger writes them): title <= 80 characters, description <= 200, 10-50 keywords.
- Alamy (alamy.com/help/contributor-uploading, read Dec 2026): vectors as EPS only (no AI, SVG or PNG), closed filled paths,
  no locked layers. A JPG with the same name in the same batch carries the caption and tags: Alamy takes them from its
  IPTC block (Description -> caption, Keywords -> tags; at most 50 tags, at least 5). FTP upload.alamy.com, port 21, with the
  Alamy email and password, into the folder "Vectors" (files at the top level are ignored). A first submission is
  3 images. No CSV. Before anything goes on sale Alamy Image Manager wants pseudonym, caption, 5+ tags, license type and
  image type (alamy.com/blog/introducing-the-new-alamy-image-manager); all else is optional. Pseudonym, license and image
  type can't be sent in a file, but can be set for many images at once or saved as defaults there.
Upload servers are the ones IPTC Tagger / StockUp use.
"""
import csv
import io
import os
import re
import unicodedata
import zipfile
from datetime import datetime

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
        "after": "In Adobe Stock › Uploaded Files › New, click Upload CSV and choose the adobe_stock CSV (named with its date and time).",
    },
    "shutterstock": {
        "label": "Shutterstock", "short": "SS", "formats": ["eps"], "mp": (4, 25), "max_mb": 100,
        "preview": None, "zip": False, "trim": False, "kw_max": 50,
        "ftp": {"protocol": "ftps", "host": "ftps.shutterstock.com", "port": 21},
        "login_hint": "Your Shutterstock contributor email or username, and password.",
        "after": "When the files show up on Shutterstock's Submit page (a few minutes), click CSV and choose the shutterstock CSV.",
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
        "after": "In Freepik's Upload section, add the metadata CSV or check the titles and keywords.",
    },
    "depositphotos": {
        "label": "Depositphotos", "short": "DP", "formats": ["eps"], "mp": (4, 65), "max_mb": 50,
        "preview": 4000, "zip": True, "trim": False, "kw_max": 50,
        "ftp": {"protocol": "ftp", "host": "ftp.depositphotos.com", "port": 21},
        "login_hint": "Your Depositphotos username and password (the same as the website).",
        "after": "Upload the depositphotos CSV in Depositphotos' upload tool to set descriptions and keywords.",
    },
    "123rf": {
        "label": "123RF", "short": "RF", "formats": ["eps"], "mp": (4, 65), "max_mb": 100,
        "preview": 4000, "zip": False, "trim": False, "kw_max": 50,
        "ftp": {"protocol": "ftp", "host": "ftp.123rf.com", "port": 21},
        "login_hint": "Your 123RF username and password.",
        "after": "In 123RF's contributor area, upload the 123rf CSV for the descriptions.",
    },
    "dreamstime": {
        "label": "Dreamstime", "short": "DT", "formats": ["eps"], "mp": (3, 80), "max_mb": 80,
        "preview": None, "zip": False, "trim": False, "kw_max": 80, "jpg_main": True, "additional_dir": "additional",
        "ftp": {"protocol": "ftp", "host": "upload.dreamstime.com", "port": 21},
        "login_hint": "Your Dreamstime account ID (the number, not your username) and your password.",
        "after": "Dreamstime: the JPGs go to your FTP folder and the EPS files to its 'additional' subfolder. Once the JPGs show "
                 "in Unfinished files, upload the dreamstime CSV to the same FTP folder (or fill them in on the site).",
    },
    "istock": {
        "label": "iStock / Getty", "short": "IS", "formats": ["eps"], "mp": (3, 256), "max_mb": 50,
        "preview": 5000, "preview_min_mp": 16.6, "zip": False, "trim": True, "kw_max": 50, "manual": True,
        "ftp": {"protocol": "ftp", "host": "", "port": 21},
        "login_hint": "iStock has no FTP: drag the files of the EPS and JPG folders into ESP's upload page (esp.gettyimages.com).",
        "after": "In ESP (esp.gettyimages.com), start an Illustration batch and drag in the files of the EPS and JPG folders: each EPS "
                 "pairs with its JPG by name. ESP reads the title and keywords from the JPGs; pick a match for any keyword "
                 "it flags. The istock CSV lists them too (for DeepMeta or qHero, or to copy from).",
    },
    "alamy": {
        "label": "Alamy", "short": "AL", "formats": ["eps"], "mp": (6, 200), "max_mb": 200,
        "preview": 4000, "zip": False, "trim": False, "kw_max": 50, "kw_min": 5, "remote_dir": "Vectors", "pair": True,
        "ftp": {"protocol": "ftp", "host": "upload.alamy.com", "port": 21},
        "login_hint": "The email you sign in to Alamy with, and your Alamy password. Never sold on Alamy before? Send just 3 designs first.",
        "after": "the caption, tags and date come from the JPGs. Alamy can't read three more answers from a file: your pseudonym, "
                 "License type (choose Royalty-free) and Image type (choose Vector). After quality control, open Alamy Image Manager, "
                 "select all the new vectors and set them in one go. The gear icon there can save them as defaults; if you also send "
                 "photos, leave Image type out of the defaults. Supertags are optional: the alamy CSV suggests ten for each design.",
    },
    "pond5": {
        "label": "Pond5", "short": "P5", "formats": ["eps"], "mp": (2, 170), "max_mb": 100,
        "preview": 4000, "zip": True, "trim": False, "kw_max": 50, "kw_min": 10, "safe_names": True, "title_max": 80,
        "ftp": {"protocol": "ftp", "host": "ftp.pond5.com", "port": 21},
        "login_hint": "Your Pond5 FTP username and FTP password (Pond5 Dashboard › Account › FTP; it's not your login password).",
        "after": "Once the ZIPs show in Pond5's Uploads, choose Apply CSV, pick Illustrations, and use the pond5 CSV. "
                 "Check the first batch: Pond5 only documents its video CSV.",
    },
}
SITE_ORDER = list(SITES)
POND5_DESCRIPTION_MAX = 200


# ---- one set of files for every site. A design is saved once as EPS and once as JPG, good enough for the strictest of the
# sites chosen, and each site takes what it needs from the shared folders.
FOLDERS = ("EPS", "SVG", "JPG", "ZIP")


def kinds(site, fmt="eps"):
    """The shared folders a site's files are in."""
    r = SITES[site]
    if site == "adobe" and fmt == "svg":
        return ["SVG"]
    if r["zip"]:
        return ["ZIP"]
    return ["EPS", "JPG"] if r["preview"] or r.get("jpg_main") else ["EPS"]


def shared_side(sites, w, h):
    """Long side of the one JPG all these sites use: the largest any of them asks for."""
    need = [preview_side(s, w, h) for s in sites if SITES[s]["preview"]]
    need += [min(max(w, h), 6000) for s in sites if SITES[s].get("jpg_main")]
    return max(need) if need else 0


def same_files(sites, fmt="eps"):
    """[(folders, [sites])]: which sites are served by the same folders."""
    out = {}
    for s in sites:
        out.setdefault(tuple(kinds(s, fmt)), []).append(s)
    return list(out.items())


def site_stem(site, base):
    """The file name stem a site gets. Pond5 refuses dashes and other special characters in names."""
    if SITES[site].get("safe_names"):
        return re.sub(r"[^A-Za-z0-9_]", "_", base)
    return base


def preview_side(site, w, h):
    """Long side in px of the JPG preview a site gets: its usual size, made bigger where the site wants a minimum
    total size (iStock: about 4075 x 4075, so a wide banner gets a longer JPG too). Never over 8000 px."""
    rule = SITES[site]
    side = rule["preview"]
    need = rule.get("preview_min_mp")
    if need:
        ratio = max(w, h) / max(1, min(w, h))
        side = max(side, int((need * 1e6 * ratio) ** 0.5) + 1)
    return min(side, 8000)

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


# Shutterstock footage has its own, shorter category list: no "Abstract", "Arts" is "Art", and the image-only ones
# (Science, Healthcare/Medical, Food and drink, Beauty/Fashion, ...) are refused with ERROR_MEDIA_CATEGORIES_INVALID.
SS_VIDEO_CATEGORIES = ["Animals/Wildlife", "Art", "Backgrounds/Textures", "Buildings/Landmarks", "Business/Finance",
                       "Education", "Holidays", "Industrial", "Nature", "Objects", "People", "Signs/Symbols",
                       "Sports/Recreation", "Technology", "Transportation", "Vintage"]
_SS_VIDEO_SWAP = {"abstract": "Art", "arts": "Art", "science": "Technology", "healthcaremedical": "Technology",
                  "fooddrink": "Objects", "foodanddrink": "Objects", "beautyfashion": "People", "religion": "Holidays",
                  "interiors": "Buildings/Landmarks", "parksoutdoor": "Nature", "miscellaneous": "Objects", "celebrities": "People"}


def ss_video_categories(value):
    """Up to two Shutterstock footage categories: image names swapped for their video equivalents, and always
    "Backgrounds/Textures" when nothing else is left (our clips are animated backgrounds)."""
    known = {re.sub(r"[^a-z]", "", c.casefold()): c for c in SS_VIDEO_CATEGORIES}
    out = []
    for v in value or []:
        key = re.sub(r"[^a-z]", "", str(v).casefold())
        c = known.get(key) or _SS_VIDEO_SWAP.get(key)
        if c and c not in out:
            out.append(c)
    if "Backgrounds/Textures" not in out:
        out = (out[:1] + ["Backgrounds/Textures"]) if out else ["Backgrounds/Textures"]
    return out[:2]


def fit_words(text, most):
    """Text cut at a word so it's at most `most` characters (a sentence end kept where one fits)."""
    t = " ".join((text or "").split())
    if len(t) <= most:
        return t
    cut = t[:most + 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    return cut[:end + 1] if end > most // 2 else cut


def stamped(folder, name, when=None):
    """A CSV name with the date and time in it, never one already in the folder:
    adobe_stock.csv -> adobe_stock_2026-12-14_15-52-07.csv (then ..._2.csv and so on), so no CSV is ever replaced."""
    stem, ext = os.path.splitext(name)
    t = (when or datetime.now()).strftime("%Y-%m-%d_%H-%M-%S")
    cand, k = f"{stem}_{t}{ext}", 2
    while os.path.exists(os.path.join(folder, cand)):
        cand = f"{stem}_{t}_{k}{ext}"
        k += 1
    return cand


class RunCsvs:
    """CSV names for one run that rewrites its CSVs as it goes (the video makers do, so stopping early keeps them
    complete): each name is chosen once, dated and unused, and then the same file is rewritten for the rest of the run."""

    def __init__(self, folder):
        self.folder, self.when, self.names = folder, datetime.now(), {}

    def path(self, name):
        if name not in self.names:
            self.names[name] = stamped(self.folder, name, self.when)
        return os.path.join(self.folder, self.names[name])


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def dreamstime_title(r, used=None):
    """Dreamstime's Image Name (up to 120 characters): the subject and a few of the things that make this design what it is, put together anew
    for every design, so that a batch of one style doesn't read like one title over and over. used: how often each way was taken in this list."""
    import random
    import zlib
    used = {} if used is None else used
    rng = random.Random(zlib.crc32(f"{r.get('base') or ''}|{r.get('seed') or ''}|{r['title']}".encode()))
    parts = [q.strip() for q in plain(r["title"]).split(",") if q.strip()]
    lead, rest = parts[0], [q for q in parts[1:] if 1 < len(q.split()) < 9]
    short = plain(r.get("adobe_title") or "").strip()
    low = lambda t: {w.rstrip("s") for w in re.findall(r"[a-z0-9']+", t.lower())} - {"a", "an", "and", "the", "in", "of", "with", "on", "for", "to", "at"}
    kw = [k for k in r["keywords"][:32] if 3 < len(k) < 22 and k not in KW_DULL]
    name = lambda t: " ".join(w.upper() if w.lower() in ("cmyk", "ui", "ux", "3d", "2d", "ai", "usa", "uk", "y2k", "diy", "led", "lgbtq") or w.isupper() and len(w) < 5 else w[:1].upper() + w[1:] for w in t.split())
    best = None
    for _ in range(24):
        first = short if short and rng.random() < 0.40 else lead
        out, have = [first], low(first)
        for q in rng.sample(rest, len(rest)):
            new = low(q)
            if len(new & have) * 2 > len(new) or len(", ".join(out + [q])) > 104:
                continue
            out.append(q)
            have |= new
            if len(out) >= rng.choice([2, 3, 3]):
                break
        text = ", ".join(out)
        if len(text) < 92 and kw:                                             # and what else it could be looked for by
            extra = []
            for k in rng.sample(kw, len(kw)):
                if not low(k) & have and len(text) + sum(len(q) + 5 for q in extra) + len(k) + 7 <= 112:
                    extra.append(name(k))
                    have |= low(k)
                if len(extra) == rng.choice([1, 2, 2]):
                    break
            if extra:
                text += rng.choice([", {}", " - {}", ", {}"]).format(" And ".join(extra) if len(extra) == 2 and rng.random() < 0.6 else ", ".join(extra))
        if len(text) > 118:
            continue
        way = (first[:14].lower(), tuple(sorted(q.lower() for q in out[1:])))
        score = 3 * used.get(way, 0) + sum(used.get(q.lower(), 0) for q in out) + max(0, 62 - len(text)) / 8 + rng.random() * 0.5
        if best is None or score < best[0]:
            best = (score, text, way, out)
    if not best:
        return fit_words(short or plain(r["title"]), 118)
    used[best[2]] = used.get(best[2], 0) + 1
    for q in best[3]:
        used[q.lower()] = used.get(q.lower(), 0) + 1
    return best[1]


KW_DULL = {"vector", "illustration", "background", "design", "graphic", "abstract background", "abstract", "geometric", "modern art", "modern", "element", "template", "art", "artwork", "decoration", "decorative"}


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
        rows, used = [], {}
        for r in records:
            if "dreamstime" not in r["files"]:
                continue
            cats = (list(r.get("dt_categories") or [DT_VECTOR]) + ["", "", ""])[:3]
            name = dreamstime_title(r, used)
            desc = plain(r["title"] + ". " + r["description"])[:1000]
            rows.append([r["files"]["dreamstime"], name, desc, *cats, ",".join(r["keywords"][:80]),
                         0, 1, 1, 0, "", 0, "", ""])
        return "dreamstime.csv", ["Filename", "Image Name", "Description", "Category 1", "Category 2", "Category 3", "keywords",
                                  "Free", "W-EL", "P-EL", "SR-EL", "SR-Price", "Editorial", "MR doc Ids", "Pr Docs"], rows
    if site == "pond5":
        # the columns of Pond5's own metadata template, as IPTC Tagger writes them (releases and prices are set on Pond5)
        return "pond5.csv", ["originalfilename", "title", "description", "keywords", "city", "region", "country",
                             "specifysource", "modelreleased", "propertyreleased", "release", "copyright", "price",
                             "pricelarge", "editorial"], [
            [r["files"]["pond5"], fit_words(plain(r.get("adobe_title") or r["title"]), 80),
             fit_words(plain(r.get("description") or r["title"]), POND5_DESCRIPTION_MAX),
             ",".join(r["keywords"][:50]), "", "", "", "", "", "", "", "", "", "", "no"]
            for r in records if "pond5" in r["files"]]
    if site == "alamy":
        # nothing to upload: a list to pick supertags from in Alamy Image Manager
        return "alamy.csv", ["Filename", "Caption", "Supertags (top 10)", "Tags", "License type", "Image type", "Sell for editorial only"], [
            [r["files"]["alamy"], fit_words(r.get("description") or r["title"], CAPTION_MAX), ", ".join(r["keywords"][:10]),
             ", ".join(r["keywords"][:50]), "Royalty-free", "Vector", "No"] for r in records if "alamy" in r["files"]]
    if site == "istock":
        # for DeepMeta / qHero, or to copy from: ESP itself reads what's embedded in the JPGs
        return "istock.csv", ["file name", "title", "description", "keywords"], [
            [os.path.splitext(r["files"]["istock"])[0] + ".eps", plain(r["title"]), plain(r.get("description") or r["title"]),
             ",".join(r["keywords"][:50])] for r in records if "istock" in r["files"]]
    return f"{site}.csv", ["Filename", "Title", "Description", "Keywords"], [
        [r["files"][site], plain(r["title"]), plain(r["description"]), ",".join(r["keywords"][:50])]
        for r in records if site in r["files"]]


CAPTION_MAX = 150           # what fits in every site's caption field


def iptc_block(meta):
    """The classic IPTC record (title, caption, keywords) as a Photoshop resource block. Alamy reads only this one."""
    import hashlib
    import struct

    def item(rec, num, text, most):
        b = text.encode("utf-8")[:most]
        while True:                          # never half a letter at the end
            try:
                b.decode("utf-8")
                break
            except UnicodeDecodeError:
                b = b[:-1]
        return struct.pack(">BBBH", 0x1C, rec, num, len(b)) + b
    title = " ".join((meta.get("title") or "").split())
    cap = fit_words(meta.get("description") or title, CAPTION_MAX)
    iim = b"\x1c\x01\x5a\x00\x03\x1b%G" + struct.pack(">BBBHH", 0x1C, 2, 0, 2, 4)      # UTF-8, version 4
    iim += item(2, 5, title, 64)
    seen = set()
    for kw in meta.get("keywords") or []:
        kw = " ".join(str(kw).split())
        if kw and kw.casefold() not in seen and len(seen) < 50:
            seen.add(kw.casefold())
            iim += item(2, 25, kw, 64)
    iim += item(2, 55, datetime.now().strftime("%Y%m%d"), 8)
    iim += item(2, 105, title, 256) + item(2, 120, cap, 2000)

    def res(num, data):
        return b"8BIM" + struct.pack(">HHI", num, 0, len(data)) + data + (b"\0" if len(data) % 2 else b"")
    return b"Photoshop 3.0\0" + res(0x0404, iim) + res(0x0425, hashlib.md5(iim).digest())


def jpeg_with_xmp(img, path, meta):
    """Save a JPEG carrying the title, description and keywords twice: as XMP and as IPTC, so every agency finds them."""
    import io
    import struct
    from .export import _xmp_packet
    buf = io.BytesIO()
    from .bands import save_jpg
    save_jpg(img, buf, 92, xmp=_xmp_packet(meta).encode("utf-8"), dpi=(300, 300))
    data = buf.getvalue()
    i = 2
    while data[i:i + 2] in (b"\xff\xe0", b"\xff\xe1"):                         # after JFIF and XMP
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    app13 = iptc_block(meta)
    with open(path, "wb") as f:
        f.write(data[:i] + b"\xff\xed" + struct.pack(">H", len(app13) + 2) + app13 + data[i:])


def zip_pair(zip_path, eps_path, jpg_path):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(eps_path, os.path.basename(eps_path))
        z.write(jpg_path, os.path.basename(jpg_path))
