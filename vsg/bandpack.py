"""A pack of files for one name: plain logos on a transparent page, pictures and videos, every one drawn anew and as many of each as asked for."""
import dataclasses
import os
import random
import re

from . import batch, neat, params

PLAIN = ["metal_slam", "metal_gore", "metal_blade", "metal_roots", "metal_drip", "metal_black", "metal_web", "metal_flame", "metal_barbed", "metal_cells", "metal_hair"]      # (those that are one clean shape)
METAL, GRAF, RETRO = "Metal band logos", "Graffiti writing", "Retro 3D & dither"
PICTURES = [(METAL, k) for k in ("grind_lava", "metal_volt", "metal_blaze", "metal_laser", "phantom_grind", "grind_mirrors", "grind_drip", "grind_pour", "grind_fractal", "dot_eyes", "grind_slime", "grind_haze", "grind_marbles", "grind_lofi", "haze_marbles", "metal_slam", "metal_gore", "metal_drip",
                                 "metal_steel", "metal_flame", "metal_black", "metal_bones", "metal_roots", "metal_blade", "metal_web", "metal_barbed")]
GRAFFITI = [(GRAF, k) for k in ("graf_piece", "graf_dither", "graf_throw", "graf_wild", "graf_ink", "graf_glitch", "graf_double", "graf_tag", "graf_lofi")]
VIDEOS = [(METAL, k) for k in ("grind_lava", "metal_volt", "metal_blaze", "metal_laser", "phantom_grind", "grind_mirrors", "grind_drip", "grind_pour", "grind_fractal", "dot_eyes", "grind_slime", "grind_haze", "grind_marbles", "grind_lofi", "haze_marbles")]
SHAPES = {"Mixed": None, "Square (1:1)": 1.0, "Wide (16:9)": 16 / 9, "Tall (4:5)": 0.8, "Phone (9:16)": 9 / 16}
INKS = {"Black": ("black",), "White": ("white",), "Black and white": ("black", "white"), "A random color": ("color",), "Black, white and a color": ("black", "white", "color")}
SIZES = {"Small": (5, 5, 1), "Medium": (10, 15, 3), "Large": (25, 40, 8), "Huge": (60, 100, 15)}
_HEX = ("#E01F2E", "#FF5A1F", "#FFB81F", "#5AC81F", "#1FC8B0", "#1F7AFF", "#7A2AF0", "#F02AB0", "#B8142A", "#C8FF2A")


def safe(name):
    """The name as it can stand in the name of a file."""
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-")[:40] or "Band"


def can(name):
    """Is there anything in the name that our letters can draw?"""
    tok = params.use(params.RenderParams(word=name))
    try:
        return bool(re.sub(r"[^A-Z0-9]", "", params.typed()))
    finally:
        params.reset(tok)


def deal(rng, of, n):
    """n of them, all different until every one has been dealt."""
    out = []
    while len(out) < n:
        some = list(of)
        rng.shuffle(some)
        if out and len(some) > 1 and some[0] == out[-1]:
            some.append(some.pop(0))
        out += some
    return out[:n]


def _logo_job(name, look, seed, inks, side, stem, svg):
    """One plain logo, cut close, on nothing: a PNG for every ink (and an SVG). Returns the files."""
    from .core import Doc, Shape
    from .export import to_png, to_svg
    from .geoart92 import _logo
    from .overprint import SC, _to_path
    rng = random.Random(seed)
    tok = params.use(params.RenderParams(word=name, lt_spikes=rng.uniform(0.6, 1.5), lt_wings=rng.uniform(0.6, 1.4), lt_wild=rng.uniform(0.6, 1.5), lt_drips=rng.uniform(0.4, 1.3)))
    try:
        U = _logo(rng, 4800, 2700, look, name)
    finally:
        params.reset(tok)
    X, Y = [x for r in U for x, _y in r], [y for r in U for _x, y in r]
    if not X:
        raise ValueError("nothing drawn")
    a, b, c, d = min(X) / SC, min(Y) / SC, max(X) / SC, max(Y) / SC
    edge = 0.03 * max(c - a, d - b)
    U = [[(x - round((a - edge) * SC), y - round((b - edge) * SC)) for x, y in r] for r in U]
    files = []
    for ink in inks:
        doc = Doc(c - a + 2 * edge, d - b + 2 * edge, None)
        doc.layer("Logo")
        doc.add("Logo", Shape(_to_path(U), fill={"black": "#000000", "white": "#FFFFFF"}.get(ink) or random.Random(seed + 1).choice(_HEX), evenodd=True))
        to_png(doc, side, f"{stem}-{ink}.png", True)
        files.append(f"{stem}-{ink}.png")
        if svg:
            with open(f"{stem}-{ink}.svg", "w", encoding="utf-8") as f:
                f.write(to_svg(neat.tidy(doc)))
            files.append(f"{stem}-{ink}.svg")
    return files


def _picture_job(cat, style, seed, W, H, rp, side, path):
    """One finished picture as a PNG."""
    from .export import render
    doc = batch.make_one(batch.CATEGORIES[cat][1], style, seed, W, H, "random", None, params.RenderParams.from_dict(rp))[0]
    render(doc, side, supersample=2).convert("RGB").save(path)
    return [path]


def count(logos, pictures, videos, inks, svg=False):
    return logos * len(inks) * (2 if svg else 1) + pictures + videos


def make(name, root, logos=10, pictures=15, videos=3, inks=("black", "white"), svg=False, graffiti=True, shape="Mixed", video_shape="Mixed", side=3000, seconds=10, size="hd", seed=None, base=None,
         progress=lambda *a, **k: None, stop=lambda: False):
    """Write the pack. Returns (its folder, how many files, how many could not be made)."""
    from . import anim, prefetch
    rng = random.Random(seed or random.randrange(10 ** 9))
    name = " ".join(name.split())[:40]
    tag = safe(name)
    folder, k = os.path.join(root, f"{tag}-pack"), 2
    while os.path.exists(folder):
        folder, k = os.path.join(root, f"{tag}-pack-{k}"), k + 1
    os.makedirs(folder)
    where = {q: os.path.join(folder, q) for q, n in (("Logos", logos), ("Pictures", pictures), ("Videos", videos)) if n}
    for q in where.values():
        os.makedirs(q, exist_ok=True)
    base = dataclasses.replace(base or params.RenderParams(), word=name, logo="")
    jobs = []
    for i, look in enumerate(deal(rng, PLAIN, logos), 1):
        jobs.append([_logo_job, "Logo", i, lambda s, look=look, i=i: (name, look, s, tuple(inks), side, os.path.join(where["Logos"], f"{tag}-logo-{i:03d}"), svg)])
    pool_ = PICTURES + (GRAFFITI if graffiti else [])
    for i, (cat, style) in enumerate(deal(rng, pool_, pictures), 1):
        ratio = SHAPES.get(shape) or rng.choice([1.0, 1.0, 16 / 9, 0.8, 9 / 16])
        W, H = batch.size_for(cat, ratio, rng.random())
        jobs.append([_picture_job, "Picture", i, lambda s, cat=cat, style=style, W=W, H=H, i=i: (cat, style, s, W, H, base.to_dict(), side, os.path.join(where["Pictures"], f"{tag}-picture-{i:03d}.png"))])
    total, done, files, lost = len(jobs) * 100 + videos * 1000, 0, [], 0
    pool = prefetch.pool()
    ahead = 3 if pool is not None else 1
    waiting, todo = [], list(jobs)
    while (todo or waiting) and not stop():
        while todo and len(waiting) < ahead:
            fn, what, i, args = todo.pop(0)
            a = args(rng.randrange(10 ** 6, 10 ** 7))
            waiting.append((fn, what, i, args, pool.submit(fn, *a) if pool is not None else a))
        fn, what, i, args, job = waiting.pop(0)
        progress(None, done=done, total=total, vstatus=f"🎸 {what} {i} of {logos if what == 'Logo' else pictures}…")
        for again in range(3):
            try:
                if pool is None:
                    files += fn(*job)
                else:
                    while True:
                        try:
                            files += job.result(timeout=0.5)
                            break
                        except TimeoutError:
                            if stop():
                                break
                break
            except Exception as e:                                            # (another draw of the same)
                if again == 2 or stop():
                    lost += 1
                    progress(f"{what} {i} could not be made: {e}")
                    break
                a = args(rng.randrange(10 ** 6, 10 ** 7))
                job, pool = (a, pool) if pool is None else _again(pool, fn, a)
        done += 100
        progress(None, done=done, total=total)
    for q in waiting:
        if pool is not None:
            q[4].cancel()
    for i, (cat, style) in enumerate(deal(rng, VIDEOS, videos), 1):
        if stop():
            break
        path = os.path.join(where["Videos"], f"{tag}-video-{i:02d}.mp4")
        ratio = SHAPES.get(video_shape) or rng.choice([16 / 9, 16 / 9, 1.0, 9 / 16])
        W, H = batch.size_for(cat, ratio, rng.random())
        kind = "wide" if ratio > 1.05 else "square" if ratio > 0.95 else "vertical"
        progress(f"🎸 Video {i} of {videos}…")
        try:
            got = anim.make_video(cat, style, rng.randrange(10 ** 6, 10 ** 7), W, H, "random", None, base, path, seconds=seconds, fps=30, size=size, shape=kind, extra="none", stop=stop,
                                  progress=lambda _m, done=0, total=1, at=done, all_=total, i=i: progress(None, done=at + int(1000 * done / max(1, total)), total=all_, vstatus=f"🎸 Video {i} of {videos} · frame {done} of {total}"))
        except Exception as e:
            got = None
            progress(f"Video {i} could not be made: {e}")
        if stop() and os.path.exists(path):                                   # only a part of it
            os.remove(path)
        elif got:
            files.append(path)
        elif not stop():
            lost += 1
        done += 1000
    progress(None, done=total, total=total)
    return folder, len(files), lost


def _again(pool, fn, a):
    try:
        return pool.submit(fn, *a), pool
    except Exception:                                                         # the helpers are gone: go on without them
        return a, None
