"""Collect the words people may search for: draws every style a few times and notes the tags and title words it really gets.
Writes vsg/findwords.py. Only styles that are not listed yet are drawn (--all: start again; --with=hand: also those that have this word)."""
import os
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from vsg import batch  # noqa: E402
from vsg.find import plain  # noqa: E402

STOP = set("a an and the of in on with for to from at by or as is its set vector illustration design graphic background eps art style element elements abstract image template color colors colour colours colorful "
           "decorative decoration collection stock clipart bundle pack modern trendy more their into over under behind each made up your you black white red blue green yellow orange pink purple brown grey gray teal beige cream "
           "navy gold dark light bright pastel vivid creative digital print wallpaper backdrop texture shape shapes concept no not".split())
SEEDS = (11, 502, 90210, 777, 31337, 64, 2048)


def words(text):
    return {w for w in re.findall(r"[a-z][a-z0-9]+", plain(text)) if w not in STOP and len(w) > 1}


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


# settings that say how something is done, not what is shown
HOW = re.compile(r"colou?r|speed|how |many|^seen|on the page|^ground|edge|brow|turned|movement|video|pulse|size|neck|which head|finish|zoom|lean|depth|direction|shade|^look$|block|folds|round stones|hair and beard \(heads\)|^rows$|^rings$|^poles$|^hearts$|the cup$|plate|sides|border|built|edges|^laid|trim|thick", re.I)
BEHIND = re.compile(r"back|behind|sky|room|stands|lettering|shape of the word|letters|scene|balls|and also|hovering|lamp$", re.I)
VAGUE = STOP | set("random none nothing all sorts mix mixed only some many few one two three four five six eight round once every any kinds kind new time full plain normal soft strong big small large huge thick thin long short straight down left right up top along without over under out off "
                   "other else same always stay stays as they are it its them that this can no yes edge edges front side letters word colors things up piece pieces down goes go run runs steps stays small lines line real made covers cover style way each own by turns middle both sides before after between".split())
# what a picture of it shows, though its name does not say so
ALSO = {**{("ug_copied", k): "hand finger fingers gesture" for k in ("horns", "peace", "claw", "reach", "point", "open")}, **{("ug_seen", k): "hand hands finger fingers gesture" for k in ("horns", "peace", "claw", "reach", "point", "open", "fist")}}


def options():
    """What can be asked for within the styles: setting|value|how well|styles|words."""
    import more_ui
    out = {}
    for styles, rows in more_ui.LOOKS:
        for key, lab, names in rows:
            if HOW.search(lab) and key not in ("blob_roll", "blob_group") or key == "brk_film":
                continue
            for name, val in names.items():
                w = {x for x in words(name) if x not in VAGUE} | set(ALSO.get((key, val), "").split())
                if w and val not in ("auto", "none"):
                    f = 0.45 if BEHIND.search(lab) or "color" in key or "_c_" in key else 0.9
                    out.setdefault((key, val, f, " ".join(sorted(w))), []).extend(sorted(styles))
    with open(os.path.join(ROOT, "vsg", "findopts.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write('"""Made by web/index_words.py: setting|value|how well it fits|styles|words. So a search finds what only an option of a style shows."""\nROWS = """\n'
                + "\n".join(f"{k}|{v}|{q}|{' '.join(dict.fromkeys(st))}|{w}" for (k, v, q, w), st in out.items()) + '\n"""\n')
    return len(out)


def main():
    have = {}
    try:
        from vsg import findwords
        if "--all" not in sys.argv:
            have = {tuple(r.split("|")[:2]): r for r in findwords.ROWS.strip().split("\n") if r}
            for w in [q[7:] for q in sys.argv if q.startswith("--with=")]:        # once more those that have this word
                have = {k: r for k, r in have.items() if not re.search(rf"[ |]{w}s?(?=[ |]|$)", r)}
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
    print(options(), "options;", len(rows), "styles,", len(todo), "new")


if __name__ == "__main__":
    main()
