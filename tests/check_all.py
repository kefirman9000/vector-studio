"""Draws every style once and opens the app: what runs on GitHub after every push (.github/workflows/check.yml).

  python tests/check_all.py            every style of every category, the lists that name styles, the phone page's catalogue
  python tests/check_all.py --app      the window: every category is opened once, and one design is drawn
"""
import json
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
SEED = 4711 + int(os.environ.get("GITHUB_RUN_NUMBER") or 0)      # on GitHub another design every time, so that rare mistakes turn up too
AGAIN = [("Retro 3D & dither", "stripe_burst", 4730), ("Holiday scenes", "july_fractal", 4746),
         ("Bling lettering", "bling_lines", 4797), ("Bling lettering", "bling_head", 4),
         ("Bling lettering", "bling_pour", 4906), ("Bling lettering", "bling_plate", 4905)]            # designs that once failed: drawn every time
BAD = re.compile(r"\b(nan|inf)\b")


def one(job):
    """What is wrong with a style ("" = nothing) and how long it took."""
    cat, st, seed = *job[:2], job[2] if len(job) > 2 else SEED
    from vsg import batch
    from vsg.export import render, to_svg
    t = time.time()
    try:
        kind, mod = batch.CATEGORIES[cat]
        W, H = batch.SIZES[kind][0][1:]
        doc, _info, meta = batch.make_one(mod, st, seed, W, H, "random")
        svg = to_svg(doc)
        if BAD.search(svg):
            return job, "a coordinate that is not a number", time.time() - t
        if not meta.get("title") or len(meta["title"]) > 200:
            return job, f"title of {len(meta.get('title') or '')} letters", time.time() - t
        if len(svg) > 45e6:
            return job, f"file of {len(svg) / 1e6:.0f} MB", time.time() - t
        if len(render(doc, 160).convert("RGB").getcolors(1 << 16) or [0, 0]) < 2:
            return job, "an empty page", time.time() - t
        return job, "", time.time() - t
    except Exception as e:
        return job, repr(e)[:300], time.time() - t


def lists():
    """Lists that name styles: every name in them must exist."""
    from vsg import batch, findwords, groups, webgen, whatsnew
    every = {(c, k) for c, (_kd, m) in batch.CATEGORIES.items() for k in m.STYLES}
    out = [f"{c} | {k}: in the menu, but nothing draws it" for c, k in sorted(every) if k not in batch.CATEGORIES[c][1].GENERATORS]
    out += [f"whatsnew {v}: {p} does not exist" for v, L in whatsnew.NEW.items() for p in L if tuple(p) not in every]
    out += groups.wrong()
    known = {tuple(r.split("|")[:2]) for r in findwords.ROWS.strip().split("\n")}
    lost = sorted(every - known)
    if lost:                                                                  # found by name only; not a reason to stop
        print(f"note: {len(lost)} styles have no search words yet (run web/index_words.py): {', '.join(k for _c, k in lost[:8])}")
    json.loads(webgen.catalog())
    return out


def effects():
    """Every effect on a picked part, and on lightning, in a picture and in a frame of a video."""
    import numpy as np
    from vsg import anim, batch, bolts, elements_fx
    from vsg.export import render, to_svg
    out, (cat, st, seed) = [], ("Travel & summer", "balloons", 6)
    mod, (W, H) = batch.CATEGORIES[cat][1], batch.size_for(cat, 16 / 9)
    raw = elements_fx.raw(mod, st, seed, W, H, "random", None, {})
    parts = elements_fx.at(raw, 0.61, 0.27)
    if len(parts) != 4:
        out.append(f"a click on a balloon finds {[q[0] for q in parts]}")
    plain = to_svg(raw)
    for k in elements_fx.KINDS:
        for name, part in parts:
            if to_svg(batch.make_one(mod, st, seed, W, H, "random", None, {"fx_e_own": f"{part}={k}"})[0]) == plain:
                out.append(f"{k} on “{name}” changes nothing")
        frame = anim.draw(mod, st, seed, W, H, "random", None, {"fx_e_own": f"{parts[0][1]}={k}"}, 0.3)[0]
        if np.array_equal(np.asarray(render(frame, 320)), np.asarray(render(anim.draw(mod, st, seed, W, H, "random", None, {}, 0.3)[0], 320))):
            out.append(f"{k} on a part changes nothing in a video")
    a = np.zeros((270, 480, 3), np.uint8)
    a[100:170, 120:360] = 220
    for k in bolts.LOOKS:
        spec = bolts.asked({"bolt_top": "storm", "bolt_look": k, "bolt_size": 1.5, "bolt_glow": 0.5}, "vsg.metal")
        if np.array_equal(bolts.over_frame(a, spec, 7, 0.02, 10.0), a):
            out.append(f"lightning with {k}: nothing to be seen")
    for cat, st in (("Holiday scenes", "city_halloween"), ("Retro posters", "lineup"), ("Kids", "dinos")):      # scenes and posters
        mod, (W, H) = batch.CATEGORIES[cat][1], batch.size_for(cat, 16 / 9)
        for k in ("storm", "strike", "arcs", "burst"):
            doc = batch.make_one(mod, st, 5, W, H, "random", None, {"bolt_top": k})[0]
            if not any(name == "Lightning" for name, _q in doc.layers):
                out.append(f"lightning ({k}) on {cat} | {st}: nothing to be seen")
    if bolts.can("vsg.patterns") or bolts.can("vsg.flags") or bolts.asked({"bolt_top": "storm"}, "vsg.icons"):
        out.append("lightning on tiles, flags or icons")
    return out + torn()


def torn():
    """Real datamoshing (vsg/codec.py): the part goes, what is behind it is the design itself, stills and the ends of a video stay as they are."""
    import numpy as np
    from vsg import anim, batch, codec
    from vsg.export import to_svg
    anim._load_cv()
    out, cat, look = [], "Metal band logos", lambda job: np.asarray(anim.preview_frame(job).convert("RGB")).astype(np.int16)
    mod, (W, H) = batch.CATEGORIES[cat][1], batch.size_for(cat, 16 / 9)
    if to_svg(batch.make_one(mod, "phantom_grind", 7, W, H, "random", None, {"fx_codec": "logo"})[0]) != to_svg(batch.make_one(mod, "phantom_grind", 7, W, H, "random", None, {})[0]):
        out.append("real datamoshing changes a still picture")
    for st, seed, part in (("grind_marbles", 7, "logo"), ("dot_eyes", 7, "balls"), ("metal_steel", 2, "logo"), ("metal_blaze", 7, "logo"), ("metal_slam", 3, "balls")):
        torn_, plain, bare = (anim.preview_jobs(cat, st, seed, W, H, "random", None, p, 320) for p in ({"fx_codec": part}, {}, {"fx_bare": part if st != "metal_slam" else "logo"}))
        i, n = round(len(plain) * 0.55), len(plain)
        a, b, c = look(torn_[i]), look(plain[i]), look(bare[i])
        gone = np.abs(b - c).max(2) > 40                                      # where the part was
        if gone.mean() < 0.01:
            out.append(f"{st}: the {part} can't be left out")
        elif (np.abs(a - b).max(2) > 40)[gone].mean() < 0.15:
            out.append(f"{st}: the {part} isn't torn")
        elif (np.abs(a - c).max(2) < 12).mean() < 0.3:
            out.append(f"{st}: what is behind the {part} isn't the design")
        if not np.array_equal(look(torn_[0]), look(plain[0])) or not np.array_equal(look(torn_[n - 1]), look(plain[n - 1])):
            out.append(f"{st}: torn at its beginning or end, so it doesn't loop")
    return out


def styles():
    from vsg import batch
    jobs = [(c, k) for c, (_kd, m) in batch.CATEGORIES.items() for k in m.STYLES if k != "festive"] + AGAIN
    bad, slow, t = [], [], time.time()
    with ProcessPoolExecutor(os.cpu_count() or 1) as p:
        for f in as_completed([p.submit(one, j) for j in jobs]):
            job, why, secs = f.result()
            slow.append((secs, job))
            if why:
                bad.append(f"{job[0]} | {job[1]} (seed {job[2] if len(job) > 2 else SEED}): {why}")
    print(f"{len(jobs)} styles drawn in {time.time() - t:.0f} s; slowest: " + ", ".join(f"{k} {s:.0f} s" for s, (_c, k, *_s) in sorted(slow, reverse=True)[:4]))
    return bad


def window():
    """Opens the app and goes through its categories. Errors inside the window are collected, not only printed."""
    os.chdir(ROOT)
    from vsg import updater

    def offline(*_a, **_k):
        raise OSError("no updates while checking")
    updater.check = offline
    import app
    from vsg import batch
    bad = []
    a = app.App()
    a.report_callback_exception = lambda t, v, tb: bad.append(f"window: {t.__name__}: {v}")

    def pump(s):
        end = time.time() + s
        while time.time() < end:
            a.update()
            time.sleep(0.01)
    pump(2)
    for c in batch.CATEGORIES:
        try:
            a.s_cat.set(c)
            a._simple_cat_options()
            pump(0.05)
            if not a._simple_settings()["styles"]:
                bad.append(f"window: {c} offers no styles")
        except Exception as e:
            bad.append(f"window: {c}: {e!r}")
    a._simple_pick()
    pump(15)
    print("window opened,", len(batch.CATEGORIES), "categories")
    return bad


def main():
    app = "--app" in sys.argv
    bad = window() if app else lists() + effects() + styles()
    for b in bad:
        print("::error::" + b)
    print("FAILED: %d" % len(bad) if bad else "all fine")
    sys.stdout.flush()
    if app:                                                                   # its drawing processes would keep it open
        import multiprocessing
        for c in multiprocessing.active_children():
            c.kill()
        os._exit(1 if bad else 0)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
