"""Collect the words people may search for: draws every style a few times and notes the tags and title words it really gets.
Writes vsg/findwords.py. Only styles that are not listed yet are drawn (--all: start again)."""
import os
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from vsg import batch  # noqa: E402

STOP = set("a an and the of in on with for to from at by or as is its set vector illustration design graphic background eps art style element elements abstract image template color colors colour colours colorful "
           "decorative decoration collection stock clipart bundle pack modern trendy more their into over under behind each made up your you black white red blue green yellow orange pink purple brown grey gray teal beige cream "
           "navy gold dark light bright pastel vivid creative digital print wallpaper backdrop texture shape shapes concept no not".split())
SEEDS = (11, 502, 90210, 777, 31337)


def words(text):
    return {w for w in re.findall(r"[a-z][a-z0-9]+", str(text).lower()) if w not in STOP and len(w) > 1}


def one(job):
    cat, st = job
    kind, mod = batch.CATEGORIES[cat]
    n, hits = 0, Counter()
    for s in SEEDS:
        try:
            W, H = batch.SIZES[kind][0][1:]
            _d, info, meta = batch.make_one(mod, st, s, W, H, "random")
        except Exception:
            continue
        n += 1
        got = set()
        for t in [info.get("subject", ""), meta.get("title", "")] + list(info.get("tags", [])) + list(info.get("motifs", [])):
            got |= words(t)
        hits.update(got)
    return cat, st, sorted(w for w, k in hits.items() if k >= max(2, n - 1)), sorted(w for w, k in hits.items() if k < max(2, n - 1))


def main():
    have = {}
    try:
        from vsg import findwords
        if "--all" not in sys.argv:
            have = {tuple(r.split("|")[:2]): r for r in findwords.ROWS.strip().split("\n") if r}
    except ImportError:
        pass
    every = [(c, k) for c, (_kd, m) in batch.CATEGORIES.items() for k in m.STYLES if k in m.GENERATORS and k not in batch.ASKED_ONLY]
    todo = [j for j in every if j not in have]
    with ProcessPoolExecutor(max(1, os.cpu_count() or 1)) as p:
        for i, (c, k, a, b) in enumerate(p.map(one, todo, chunksize=2)):
            have[c, k] = f"{c}|{k}|{' '.join(a)}|{' '.join(b)}"
            if i % 100 == 99:
                print(i + 1, "of", len(todo), flush=True)
    rows = [have[j] for j in every if j in have]
    with open(os.path.join(ROOT, "vsg", "findwords.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write('"""Made by web/index_words.py: category|style|words it always has|words it sometimes has."""\nROWS = """\n' + "\n".join(rows) + '\n"""\n')
    print(len(rows), "styles,", len(todo), "new")


if __name__ == "__main__":
    main()
