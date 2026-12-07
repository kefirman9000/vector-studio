"""Batch generation: build, check, de-duplicate, export, and write Adobe CSV."""
import csv
import datetime
import json
import os
import random
import re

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


def make_one(kind_mod, style, seed, W, H, mood):
    rng = random.Random(seed)
    pal = palettes.choose(rng, mood, allow_dark=(style not in ("frame",)))
    doc, info = kind_mod.GENERATORS[style](rng, W, H, pal)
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


def run(category, styles, count, W, H, mood="random", fmt="eps", out_root="output", embed_xmp=True,
        seed=None, progress=None, should_stop=lambda: False, check_history=True):
    kind, mod = CATEGORIES[category]
    styles = styles or list(mod.STYLES)
    master = random.Random(seed)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out = os.path.join(out_root, f"{kind}_{stamp}")
    k = 2
    while os.path.exists(out):
        out = os.path.join(out_root, f"{kind}_{stamp}_{k}")
        k += 1
    up_dir = os.path.join(out, "upload")
    pv_dir = os.path.join(out, "previews")
    os.makedirs(up_dir, exist_ok=True)
    os.makedirs(pv_dir, exist_ok=True)
    history = load_history(out_root) if check_history else []
    rows, records, skipped, attempts = [], [], 0, 0
    log = progress or (lambda *a, **k: None)
    while len(records) < count and attempts < count * 6:
        if should_stop():
            log("Stopped by user.")
            break
        attempts += 1
        style = styles[(attempts - 1) % len(styles)] if len(styles) > 1 else styles[0]
        s = master.randrange(10 ** 6, 10 ** 7)
        doc, info, meta = make_one(mod, style, s, W, H, mood)
        prev = render(doc, 1600)
        sig = (compliance.dhash(prev), compliance.color_sig(prev))
        if compliance.too_similar(sig, history):
            skipped += 1
            log(f"  skipped a near-duplicate ({style})")
            continue
        history.append(sig)
        name = slug(meta["title"], s)
        path = os.path.join(up_dir, f"{name}.{fmt}")
        data = to_eps(doc, meta, embed_xmp) if fmt == "eps" else to_svg(doc, meta)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(data)
        prev.save(os.path.join(pv_dir, f"{name}.jpg"), quality=90)
        problems = compliance.check(doc, info, meta, path)
        rec = {"file": os.path.basename(path), "seed": s, "style": style, "palette": info["palette"],
               "width": W, "height": H, "megapixels": round(doc.megapixels, 1),
               "bytes": os.path.getsize(path), "shapes": doc.shape_count(),
               "title": meta["title"], "description": meta["description"], "keywords": meta["keywords"],
               "problems": problems}
        records.append(rec)
        rows.append([rec["file"], meta["title"], ", ".join(meta["keywords"]), ADOBE_CATEGORY_GRAPHIC_RESOURCES, ""])
        status = "OK" if not problems else "CHECK: " + "; ".join(problems)
        log(f"[{len(records)}/{count}] {rec['file']}  ({rec['bytes'] / 1e6:.2f} MB, {rec['shapes']} shapes)  {status}",
            preview=prev, meta=meta, done=len(records), total=count)
    with open(os.path.join(out, "adobe_stock_metadata.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "Title", "Keywords", "Category", "Releases"])
        w.writerows(rows)
    with open(os.path.join(out, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    bad = [r for r in records if r["problems"]]
    with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as f:
        f.write(f"Vector Studio report  {stamp}\n")
        f.write(f"Category: {category}   Styles: {', '.join(styles)}   Size: {W} x {H} px ({W * H / 1e6:.1f} MP)\n")
        f.write(f"Format: {fmt.upper()}   Made: {len(records)}   Near-duplicates skipped: {skipped}\n")
        f.write(f"Files needing attention: {len(bad)}\n\n")
        f.write("Upload only the files in 'upload' (one format per design; Adobe does not take ZIPs or JPEGs for vectors).\n")
        f.write("Then upload adobe_stock_metadata.csv on the Contributor portal to fill titles, keywords and category.\n")
        f.write("These designs are drawn procedurally by this app, not by a generative AI model.\n\n")
        for r in records:
            f.write(f"{r['file']}\n  {r['title']}\n  {len(r['keywords'])} keywords   {r['megapixels']} MP   "
                    f"{r['bytes'] / 1e6:.2f} MB   {'OK' if not r['problems'] else '; '.join(r['problems'])}\n")
    if check_history:
        save_history(out_root, history)
    log(f"Done: {len(records)} files in {out}  ({skipped} near-duplicates skipped, {len(bad)} need attention)",
        done=len(records), total=count, folder=out)
    return out, records
