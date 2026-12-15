"""Results: import the reports the agencies let you download (accepted / rejected / sales / earnings) and see
which kinds and styles of Vector Studio designs work. Column detection is adapted from IPTC Tagger
(github.com/kefirman9000/iptc-tagger), itself from StockUp. Files are matched to designs by Vector Studio's
own file names (e.g. pat-floral-1234567.eps -> seamless pattern, floral style)."""
import csv
import json
import os
import re

from .uploader import config_dir

KINDS = {"bg": "background", "pat": "pattern", "ico": "icons", "orn": "ornament", "inf": "infographic", "cal": "calendar"}
NAME_RE = re.compile(r"(?:^|[/\\_])(bg|pat|ico|orn|inf|cal)[-_]([a-z0-9]+)[-_](\d{6,8})(?:[-_](\d+))?", re.I)   # _ for Pond5
COLUMNS = {
    "file": ("original filename", "original file name", "filename", "file name", "file", "media name", "image name",
             "original name", "name", "title"),
    "status": ("status", "review status", "state", "result", "decision", "moderation"),
    "reason": ("rejection reason", "reasons", "reason", "rejection", "reviewer comment", "comments", "comment"),
    "earn": ("earnings", "your earnings", "revenue", "royalty", "royalties", "commission", "amount", "income", "payout", "usd"),
    "sales": ("downloads", "sales", "licenses", "licences", "times sold", "quantity"),
}
ACCEPTED = ("accept", "approv", "online", "active", "publish", "live")
REJECTED = ("reject", "declin", "refus", "denied", "not accepted", "failed")
SITE_HINTS = {"shutterstock": "shutterstock", "adobe": "adobe", "freepik": "freepik", "vecteezy": "vecteezy",
              "depositphotos": "depositphotos", "123rf": "123rf", "dreamstime": "dreamstime",
              "istock": "istock", "getty": "istock", "pond5": "pond5"}


def _path():
    return os.path.join(config_dir(), "results.json")


def load():
    try:
        with open(_path(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"rows": {}}


def save(data):
    os.makedirs(config_dir(), exist_ok=True)
    with open(_path(), "w", encoding="utf-8") as f:
        json.dump(data, f)


def _col(header, kind):
    names = [h.strip().lower().lstrip("﻿") for h in header]
    for want in COLUMNS[kind]:
        if want in names:
            return names.index(want)
    for want in COLUMNS[kind]:
        for i, n in enumerate(names):
            if want in n and not (kind == "file" and (n == "id" or "url" in n)):
                return i
    return None


def _money(t):
    t = re.sub(r"[^0-9.,\-]", "", str(t or ""))
    if t.count(",") and t.count("."):
        t = t.replace(",", "")
    elif t.count(",") == 1 and len(t.split(",")[1]) <= 2:
        t = t.replace(",", ".")
    else:
        t = t.replace(",", "")
    try:
        return float(t)
    except ValueError:
        return 0.0


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", os.path.splitext(os.path.basename(str(t or "")))[0].lower()).strip()


def design_index(root, kind_of=None):
    """{normalized file stem or title: (kind, style, category)} from every batch under the output folder, so reports
    match today's descriptive file names and the titles the agencies show (Dreamstime renames files on its side).
    kind_of(category) -> kind; without it the category name stands in for the kind."""
    from .uploader import find_batches, batch_records
    idx = {}
    for folder in find_batches(root, depth=4):
        for r in batch_records(folder):
            cat, style = r.get("category", ""), str(r.get("style", "")).lower()
            if not style:
                continue
            val = ((kind_of(cat) if kind_of else None) or cat or "design", style, cat)
            for t in [r.get("base"), r.get("title"), r.get("adobe_title"), *(r.get("files") or {}).values()]:
                k = _norm(t)
                if len(k) >= 6:
                    idx.setdefault(k, val)
    return idx


def import_report(path, site=None, index=None):
    """Read one report CSV. Returns {"site", "rows", "matched"}. index: design_index() for newer file names/titles."""
    site = site or next((k for k, h in SITE_HINTS.items() if h in os.path.basename(path).lower()), "unknown")
    with open(path, newline="", encoding="utf-8-sig", errors="ignore") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        rows = list(csv.reader(f, dialect))
    if not rows:
        return {"site": site, "rows": 0, "matched": 0}
    head = rows[0]
    ci = {k: _col(head, k) for k in COLUMNS}
    data = load()
    matched = 0
    for r in rows[1:]:
        cell = lambda k: (r[ci[k]] if ci[k] is not None and ci[k] < len(r) else "")
        text = cell("file") or " ".join(r)
        m = NAME_RE.search(text)
        hit = None
        if not m and index:
            for t in (cell("file"), *r):
                hit = index.get(_norm(t))
                if hit:
                    break
            if not hit:
                continue
        elif not m:
            continue
        matched += 1
        if m:
            key = f"{site}|{m.group(0).lstrip('/_').lower()}"
            new_row = {"site": site, "kind": KINDS[m.group(1).lower()], "style": m.group(2).lower(),
                       "single": bool(m.group(4)), "accepted": None, "sales": 0, "earn": 0.0, "reason": ""}
        else:
            key = f"{site}|{_norm(cell('file') or text)[:120]}"
            new_row = {"site": site, "kind": hit[0], "style": hit[1], "category": hit[2],
                       "single": False, "accepted": None, "sales": 0, "earn": 0.0, "reason": ""}
        status = cell("status").lower()
        e = data["rows"].setdefault(key, new_row)
        if any(w in status for w in ACCEPTED):
            e["accepted"] = True
        elif any(w in status for w in REJECTED):
            e["accepted"] = False
            e["reason"] = cell("reason")[:200]
        if ci["sales"] is not None:
            e["sales"] = max(e["sales"], int(_money(cell("sales")) or 0))
        if ci["earn"] is not None:
            e["earn"] = max(e["earn"], _money(cell("earn")))
        if (ci["sales"] is not None or ci["earn"] is not None) and e["accepted"] is None:
            e["accepted"] = True             # a sales report only lists live files
    save(data)
    return {"site": site, "rows": len(rows) - 1, "matched": matched}


def summary():
    """[{kind, style, files, accepted, rejected, rate, sales, earn}] sorted by earnings then sales."""
    agg = {}
    for e in load()["rows"].values():
        a = agg.setdefault((e["kind"], e["style"]), {"kind": e["kind"], "style": e["style"], "files": 0, "accepted": 0,
                                                     "rejected": 0, "sales": 0, "earn": 0.0, "reasons": {},
                                                     "category": e.get("category", "")})
        a["files"] += 1
        a["accepted"] += e["accepted"] is True
        a["rejected"] += e["accepted"] is False
        a["sales"] += e["sales"]
        a["earn"] += e["earn"]
        if e.get("reason"):
            a["reasons"][e["reason"]] = a["reasons"].get(e["reason"], 0) + 1
    out = []
    for a in agg.values():
        judged = a["accepted"] + a["rejected"]
        a["rate"] = round(100 * a["accepted"] / judged) if judged else None
        a["top_reason"] = max(a["reasons"], key=a["reasons"].get) if a["reasons"] else ""
        out.append(a)
    return sorted(out, key=lambda a: (-a["earn"], -a["sales"], -(a["rate"] or 0)))


def best_styles(n=6):
    """Styles that earn/sell best (needs some sales data)."""
    return [(a["kind"], a["style"]) for a in summary() if a["sales"] or a["earn"]][:n]


def best_sellers(n=6):
    """[(kind, style, category or "")] that earn/sell best; category is known for designs matched by name/title."""
    return [(a["kind"], a["style"], a.get("category", "")) for a in summary() if a["sales"] or a["earn"]][:n]


def clear():
    save({"rows": {}})
