"""List the design code for the phone page: docs/files.json names every vsg file with a short hash of its contents.
The page (served by GitHub Pages from the repository root) downloads vsg/ file by file and caches each one by its
hash, so a phone only re-downloads files that changed."""
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def check():
    """Things the page once lost when an older copy of it was saved over a newer one."""
    page = open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8").read()
    for word, what in (("popstate", "the phone's back button closes what is open"), ("fromGrid", "back from a design to the page of many"), ("finding", "the search bar")):
        if word not in page:
            raise SystemExit(f"docs/index.html has lost a part: {what}")


def build():
    check()
    files = {}
    src = os.path.join(ROOT, "vsg")
    for dirpath, dirs, names in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for f in sorted(names):
            if not f.endswith(".py") or f in ("flagdata2.py", "brickparts.py", "brickfree_data.py") or f.startswith("jp_"):         # 4 MB of state and city flags: only in the PC app, like the sizes of the bricks for imported builds
                continue
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            files[rel] = hashlib.sha1(open(full, "rb").read()).hexdigest()[:10]
    build_id = hashlib.sha1(json.dumps(files, sort_keys=True).encode()).hexdigest()[:10]
    out = os.path.join(ROOT, "docs", "files.json")
    data = json.dumps({"build": build_id, "files": files}, indent=0, sort_keys=True)
    old = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
    if old != data:
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(data)
    return out, len(files), build_id


if __name__ == "__main__":
    print(*build())
