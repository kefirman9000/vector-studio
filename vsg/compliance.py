"""Adobe Stock vector rule checks and near-duplicate detection.

Sources (Adobe Stock contributor help, checked Dec 2026):
- Technical requirements: max 45 MB, artboard 15-65 MP, RGB, artboard offset (0,0).
- Design requirements: per-category pixel side limits, outline all text,
  labelled layers/groups, avoid effects that don't render in other apps.
- Account submission guidelines: no logos/brands/copyrighted designs, no
  artist names or "in the style of" in metadata, avoid overly similar
  submissions.
- Keywords: max 49, the first 10 weigh most in search.
"""
import os
import re

MAX_BYTES = 45 * 1024 * 1024
MIN_MP, MAX_MP = 15.0, 65.0
SIDE_RULES = {  # (min side, max side) in px, from Adobe's design size table
    "design_elements": (1000, 4800),
    "large_digital": (1200, 7200),
    "large_print": (2400, 4800),
}
MAX_KEYWORDS = 49
MAX_TITLE = 200
BANNED_META = re.compile(r"\b(logo|brand|trademark|in the style of|inspired by|copyright)\b", re.I)


def check_size(w, h, size_class):
    problems = []
    mp = w * h / 1e6
    if mp < MIN_MP:
        problems.append(f"artboard {mp:.1f} MP is below Adobe's 15 MP minimum")
    if mp > MAX_MP:
        problems.append(f"artboard {mp:.1f} MP is above Adobe's 65 MP maximum")
    lo, hi = SIDE_RULES.get(size_class, (1000, 7200))
    if min(w, h) < lo:
        problems.append(f"short side {min(w, h)} px is below {lo} px for this category")
    if max(w, h) > hi:
        problems.append(f"long side {max(w, h)} px is above {hi} px for this category")
    return problems


def check(doc, info, meta, path):
    problems = check_size(doc.width, doc.height, info.get("size_class", "design_elements"))
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        problems.append(f"file is {size / 1e6:.1f} MB, over Adobe's 45 MB limit")
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        body = f.read()
    if path.lower().endswith(".svg"):
        for bad, why in (("<text", "contains live text"), ("<image", "embeds a raster image"),
                         ("opacity=", "uses transparency"), ("<linearGradient", "uses gradients"),
                         ("<radialGradient", "uses gradients"), ("<filter", "uses filters")):
            if bad in body:
                problems.append(why)
    else:
        if not body.startswith("%!PS-Adobe-3.0 EPSF-3.0"):
            problems.append("missing EPSF header")
        if f"%%BoundingBox: 0 0 {doc.width} {doc.height}" not in body:
            problems.append("bounding box is not at offset (0,0)")
    for c in doc.colors():
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", c):
            problems.append(f"non-RGB color {c}")
            break
    kws = meta["keywords"]
    if not 30 <= len(kws) <= MAX_KEYWORDS:
        problems.append(f"{len(kws)} keywords (aim for 30-40, Adobe max 49)")
    if len(set(kws)) != len(kws):
        problems.append("duplicate keywords")
    if len(meta["title"]) > MAX_TITLE:
        problems.append("title longer than 200 characters")
    for text in [meta["title"]] + kws:
        if BANNED_META.search(text):
            problems.append(f"metadata contains a restricted term: {text!r}")
    return problems


# ---------------------------------------------------------------- similarity

def dhash(img, size=12):
    g = img.convert("L").resize((size + 1, size))
    px = list(g.getdata())
    bits = 0
    for y in range(size):
        for x in range(size):
            bits = (bits << 1) | (1 if px[y * (size + 1) + x] > px[y * (size + 1) + x + 1] else 0)
    return bits


def color_sig(img):
    small = img.convert("RGB").resize((4, 4))
    return [c for px in small.getdata() for c in px]


def too_similar(sig, others, hash_thresh=14, color_thresh=28.0):
    h, col = sig
    for oh, ocol in others:
        hd = bin(h ^ oh).count("1")
        cd = (sum((a - b) ** 2 for a, b in zip(col, ocol)) / len(col)) ** 0.5
        if hd <= hash_thresh and cd <= color_thresh:
            return True
    return False
