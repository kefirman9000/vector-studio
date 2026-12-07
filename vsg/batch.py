"""Batch generation: build, check, de-duplicate, export, and write Adobe CSV."""
import csv
import datetime
import json
import math
import os
import random
import re
import shutil

from . import backgrounds, patterns, icons, ornaments, palettes, metadata, compliance
from .export import to_svg, to_eps, render

CATEGORIES = {
    "Abstract backgrounds": ("background", backgrounds),
    "Seamless patterns": ("pattern", patterns),
    "Icon sets": ("icons", icons),
    "Badges, frames, dividers": ("ornament", ornaments),
}

# Every preset is 15-65 MP and inside Adobe's per-category side limits.
SIZES = {
    "background": [("5600 x 3150  (16:9, 17.6 MP)", 5600, 3150), ("4800 x 3200  (3:2, 15.4 MP)", 4800, 3200),
                   ("6000 x 4000  (3:2, 24 MP)", 6000, 4000), ("4800 x 4800  (1:1, 23 MP)", 4800, 4800),
                   ("3600 x 5400  (2:3 portrait, 19.4 MP)", 3600, 5400)],
    "pattern": [("4800 x 4800  (1:1, 23 MP)", 4800, 4800), ("4000 x 4000  (1:1, 16 MP)", 4000, 4000)],
    "icons": [("4800 x 4800  (1:1, 23 MP)", 4800, 4800), ("4800 x 3600  (4:3, 17.3 MP)", 4800, 3600),
              ("4000 x 4000  (1:1, 16 MP)", 4000, 4000)],
    "ornament": [("4800 x 3600  (4:3, 17.3 MP)", 4800, 3600), ("4800 x 4800  (1:1, 23 MP)", 4800, 4800),
                 ("3600 x 4800  (3:4 portrait, 17.3 MP)", 3600, 4800)],
}

ADOBE_CATEGORY_GRAPHIC_RESOURCES = 8
# Sheets of small elements on a plain background look alike to a coarse hash,
# so they use a tighter (less eager) duplicate threshold.
SIM_THRESH = {"background": 14, "pattern": 14, "icons": 8, "ornament": 7}


def make_one(kind_mod, style, seed, W, H, mood, season=None):
    rng = random.Random(seed)
    if style == "festive" and not season:
        from .seasons import SEASONS
        season = rng.choice(list(SEASONS))
    pal = palettes.choose(rng, mood, allow_dark=(style not in ("frame",)), season=season)
    doc, info = kind_mod.GENERATORS[style](rng, W, H, pal)
    info["season"] = season
    info["palette"] = f"{pal.mood} / {pal.name}"
    meta = metadata.build(info, rng)
    return doc, info, meta


def slug(title, seed):
    words = re.sub(r"[^a-z0-9 ]", "", title.lower()).split()
    words = [w for w in words if w not in metadata.SMALL and w != "vector"][:6]
    return "-".join(words) + f"-{seed}"


def load_history(root):
    p = os.path.join(root, "similarity_history.json")
    try:
        with open(p) as f:
            return [(int(h), c) for h, c in json.load(f)]
    except Exception:
        return []


def save_history(root, hist):
    p = os.path.join(root, "similarity_history.json")
    with open(p, "w") as f:
        json.dump([[str(h), c] for h, c in hist[-5000:]], f)


def _palette_pool(mood, season):
    if season:
        from .seasons import SEASONS
        return len(SEASONS[season]["palettes"])
    if mood == "random":
        return len(palettes.CURATED) + 10
    return max(1, sum(1 for m, _, _ in palettes.CURATED if m == mood))


def plan(category, styles, count, W, H, mood="random", season=None, seed=None, spread=True,
         check_history=True, out_root="output", progress=None, should_stop=lambda: False, thumb=360):
    """Make `count` distinct candidates (in memory, nothing written).

    Variety rules when `spread` is on: styles rotate and no style exceeds an even
    share; a palette is reused only once the palette pool is used up; any design
    too similar to another candidate or to past exported work is skipped.
    """
    kind, mod = CATEGORIES[category]
    styles = styles or list(mod.STYLES)
    master = random.Random(seed)
    history = load_history(out_root) if check_history else []
    sigs = []
    style_cap = math.ceil(count / len(styles)) if spread else count
    pal_cap = max(1, math.ceil(count / _palette_pool(mood, season))) if spread else count
    style_n, pal_n = {}, {}
    cands, skipped, attempts = [], {"similar": 0, "variety": 0}, 0
    log = progress or (lambda *a, **k: None)
    order = styles[:]
    while len(cands) < count and attempts < count * 12:
        if should_stop():
            log("Stopped by user.")
            break
        attempts += 1
        avail = [s for s in order if style_n.get(s, 0) < style_cap] or order
        style = avail[(attempts - 1) % len(avail)]
        s = master.randrange(10 ** 6, 10 ** 7)
        doc, info, meta = make_one(mod, style, s, W, H, mood, season)
        pkey = info["palette"]
        if spread and not pkey.startswith("harmony") and pal_n.get(pkey, 0) >= pal_cap:
            skipped["variety"] += 1
            continue
        img = render(doc, thumb)
        sig = (compliance.dhash(img), compliance.color_sig(img))
        if compliance.too_similar(sig, history + sigs, hash_thresh=SIM_THRESH[kind]):
            skipped["similar"] += 1
            continue
        sigs.append(sig)
        style_n[style] = style_n.get(style, 0) + 1
        pal_n[pkey] = pal_n.get(pkey, 0) + 1
        cand = {"category": category, "style": style, "seed": s, "season": season, "mood": mood,
                "W": W, "H": H, "palette": pkey, "meta": meta, "sig": sig, "thumb": img, "keep": True}
        cands.append(cand)
        log(f"  candidate {len(cands)}/{count}: {style}, {pkey}", candidate=cand, done=len(cands), total=count)
    log(f"Made {len(cands)} candidates ({skipped['similar']} too similar, {skipped['variety']} skipped for variety).",
        done=len(cands), total=count)
    return cands


def export(cands, fmt="eps", out_root="output", embed_xmp=True, progress=None, should_stop=lambda: False,
           check_history=True):
    """Write the kept candidates as Adobe-ready files plus CSV, JSON and report."""
    cands = [c for c in cands if c.get("keep", True)]
    log = progress or (lambda *a, **k: None)
    if not cands:
        log("Nothing to export.")
        return None, []
    category = cands[0]["category"]
    kind, mod = CATEGORIES[category]
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    tag = f"{kind}_{cands[0]['season']}" if cands[0].get("season") else kind
    out = os.path.join(out_root, f"{tag}_{stamp}")
    k = 2
    while os.path.exists(out):
        out = os.path.join(out_root, f"{tag}_{stamp}_{k}")
        k += 1
    up_dir = os.path.join(out, "upload")
    pv_dir = os.path.join(out, "previews")
    os.makedirs(up_dir, exist_ok=True)
    os.makedirs(pv_dir, exist_ok=True)
    history = load_history(out_root) if check_history else []
    rows, records = [], []
    for i, c in enumerate(cands):
        if should_stop():
            log("Stopped by user.")
            break
        doc, info, meta = make_one(mod, c["style"], c["seed"], c["W"], c["H"], c["mood"], c["season"])
        name = slug(meta["title"], c["seed"])
        path = os.path.join(up_dir, f"{name}.{fmt}")
        data = to_eps(doc, meta, embed_xmp) if fmt == "eps" else to_svg(doc, meta)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(data)
        prev = render(doc, 1600)
        prev.save(os.path.join(pv_dir, f"{name}.jpg"), quality=90)
        problems = compliance.check(doc, info, meta, path)
        history.append(c["sig"])
        rec = {"file": os.path.basename(path), "preview": f"{name}.jpg", "seed": c["seed"], "style": c["style"],
               "season": c["season"], "palette": info["palette"], "width": doc.width, "height": doc.height,
               "megapixels": round(doc.megapixels, 1), "bytes": os.path.getsize(path), "shapes": doc.shape_count(),
               "title": meta["title"], "description": meta["description"], "keywords": meta["keywords"],
               "problems": problems, "sig": [str(c["sig"][0]), c["sig"][1]], "picked": None}
        records.append(rec)
        rows.append([rec["file"], meta["title"], ", ".join(meta["keywords"]), ADOBE_CATEGORY_GRAPHIC_RESOURCES, ""])
        status = "OK" if not problems else "CHECK: " + "; ".join(problems)
        log(f"[{i + 1}/{len(cands)}] {rec['file']}  ({rec['bytes'] / 1e6:.2f} MB, {rec['shapes']} shapes)  {status}",
            preview=prev, meta=meta, done=i + 1, total=len(cands))
    _write_csv(os.path.join(out, "adobe_stock_metadata.csv"), rows)
    with open(os.path.join(out, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    bad = [r for r in records if r["problems"]]
    with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as f:
        W, H = cands[0]["W"], cands[0]["H"]
        f.write(f"Vector Studio report  {stamp}\n")
        f.write(f"Category: {category}   Season: {cands[0]['season'] or 'none'}   Size: {W} x {H} px ({W * H / 1e6:.1f} MP)\n")
        f.write(f"Format: {fmt.upper()}   Files: {len(records)}   Needing attention: {len(bad)}\n\n")
        f.write("Upload only the files in 'upload' (one format per design; Adobe does not take ZIPs or JPEGs for vectors),\n")
        f.write("then upload adobe_stock_metadata.csv on the Contributor portal. Or use 'Pick today's upload' to send a\n")
        f.write("varied subset each day instead of everything at once.\n")
        f.write("These designs are drawn procedurally by this app, not by a generative AI model.\n\n")
        for r in records:
            f.write(f"{r['file']}\n  {r['title']}\n  {len(r['keywords'])} keywords   {r['megapixels']} MP   "
                    f"{r['bytes'] / 1e6:.2f} MB   {'OK' if not r['problems'] else '; '.join(r['problems'])}\n")
    if check_history:
        save_history(out_root, history)
    log(f"Done: {len(records)} files in {out}  ({len(bad)} need attention)", done=len(records), total=len(cands), folder=out)
    return out, records


def run(category, styles, count, W, H, mood="random", fmt="eps", out_root="output", embed_xmp=True,
        seed=None, progress=None, should_stop=lambda: False, check_history=True, season=None, spread=True):
    """Plan + export in one go (no review step)."""
    cands = plan(category, styles, count, W, H, mood, season, seed, spread, check_history, out_root, progress, should_stop)
    return export(cands, fmt, out_root, embed_xmp, progress, should_stop, check_history)


def _write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "Title", "Keywords", "Category", "Releases"])
        w.writerows(rows)


def pick_today(batch_folder, k=20, progress=None):
    """Copy a varied, not-yet-picked subset of an exported batch into upload_today_<date>.

    Picks round-robin across styles and palettes and favours designs that look
    least alike, so each day's upload is diverse. Picked files are marked in
    metadata.json so the next pick takes different ones.
    """
    log = progress or (lambda *a, **kw: None)
    meta_path = os.path.join(batch_folder, "metadata.json")
    with open(meta_path, encoding="utf-8") as f:
        records = json.load(f)
    pool = [r for r in records if not r.get("picked") and not r.get("problems")]
    if not pool:
        log("Every file in this batch has already been picked.")
        return None, []

    def sig(r):
        if r.get("sig"):
            return int(r["sig"][0]), r["sig"][1]
        return 0, [0] * 48

    def dist(a, b):
        ha, ca = sig(a)
        hb, cb = sig(b)
        cd = (sum((x - y) ** 2 for x, y in zip(ca, cb)) / max(1, len(ca))) ** 0.5
        return bin(ha ^ hb).count("1") + cd / 4

    chosen = []
    rng = random.Random()
    while pool and len(chosen) < k:
        used_styles = {r["style"] for r in chosen}
        used_pals = {r["palette"] for r in chosen}
        def score(r):
            fresh = (r["style"] not in used_styles) * 100 + (r["palette"] not in used_pals) * 40
            spread = min((dist(r, c) for c in chosen), default=50)
            return fresh + spread + rng.random()
        best = max(pool, key=score)
        chosen.append(best)
        pool.remove(best)
    today = datetime.date.today().strftime("%Y%m%d")
    dest = os.path.join(batch_folder, f"upload_today_{today}")
    n = 2
    while os.path.exists(dest):
        dest = os.path.join(batch_folder, f"upload_today_{today}_{n}")
        n += 1
    os.makedirs(dest)
    rows = []
    for r in chosen:
        shutil.copy2(os.path.join(batch_folder, "upload", r["file"]), dest)
        rows.append([r["file"], r["title"], ", ".join(r["keywords"]), ADOBE_CATEGORY_GRAPHIC_RESOURCES, ""])
        r["picked"] = today
    _write_csv(os.path.join(dest, "adobe_stock_metadata.csv"), rows)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    left = sum(1 for r in records if not r.get("picked") and not r.get("problems"))
    log(f"Picked {len(chosen)} varied files into {dest} ({len(set(r['style'] for r in chosen))} styles, "
        f"{len(set(r['palette'] for r in chosen))} palettes). {left} left for later days.", folder=dest)
    return dest, chosen
