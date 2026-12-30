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
BAD = re.compile(r"\b(nan|inf)\b")


def one(job):
    """What is wrong with a style ("" = nothing) and how long it took."""
    cat, st = job
    from vsg import batch
    from vsg.export import render, to_svg
    t = time.time()
    try:
        kind, mod = batch.CATEGORIES[cat]
        W, H = batch.SIZES[kind][0][1:]
        doc, _info, meta = batch.make_one(mod, st, SEED, W, H, "random")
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


def bricks():
    """No toy brick may be 2 x 4 (why: vsg/bricks.py)."""
    from vsg import batch, bricks as b, bricks2, bricks3
    bad, now, box, merge = set(), [""], b.Kit.box, b._merge

    def seen(dx, dy):
        if sorted((round(dx, 2), round(dy, 2))) == [2, 4]:
            bad.add(f"{now[0]}: a brick of 2 x 4")

    def box_(o, u, v, z, du, dv, *a, **k):
        seen(du, dv)
        return box(o, u, v, z, du, dv, *a, **k)

    def merge_(*a, **k):
        out = merge(*a, **k)
        for q in out:
            seen(q[2], q[3])
        return out
    b.Kit.box, b._merge, bricks2._merge = box_, merge_, merge_
    try:
        for cat, L in (("Retro 3D & dither", (b, bricks2)), ("Seamless patterns", ())):
            for st in [k for m in L for k in m.STYLES] or list(bricks2.TILES):
                now[0] = st
                for s in range(8):
                    batch.make_one(batch.CATEGORIES[cat][1], st, SEED + s, 4800, 3200, "random")
        P = [["3001", "#FF0000", [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]]]
        now[0] = "brick_own"
        for Q, _f, _c in bricks3.bodies(P)[0]:
            seen(*(Q.max(0) - Q.min(0))[:2])
    finally:
        b.Kit.box, b._merge, bricks2._merge = box, merge, merge
    return sorted(bad)


def styles():
    from vsg import batch
    jobs = [(c, k) for c, (_kd, m) in batch.CATEGORIES.items() for k in m.STYLES if k != "festive"]
    bad, slow, t = [], [], time.time()
    with ProcessPoolExecutor(os.cpu_count() or 1) as p:
        for f in as_completed([p.submit(one, j) for j in jobs]):
            job, why, secs = f.result()
            slow.append((secs, job))
            if why:
                bad.append(f"{job[0]} | {job[1]} (seed {SEED}): {why}")
    print(f"{len(jobs)} styles drawn in {time.time() - t:.0f} s; slowest: " + ", ".join(f"{k} {s:.0f} s" for s, (_c, k) in sorted(slow, reverse=True)[:4]))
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
    bad = window() if app else lists() + bricks() + styles()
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
