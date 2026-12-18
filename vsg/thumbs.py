"""Small cached pictures of each style for the style finder (drawn in worker processes, kept per app version)."""
import os

from .version import __version__

THUMB = 176          # thumbnail long side in px


def _thumb_dir():
    from .uploader import config_dir
    d = os.path.join(config_dir(), "thumbs", __version__)
    os.makedirs(d, exist_ok=True)
    return d


def thumb_path(cat, style):
    safe = "".join(ch if ch.isalnum() else "_" for ch in f"{cat}__{style}")
    return os.path.join(_thumb_dir(), safe + ".png")


def draw_thumb(cat, style):
    """Runs in a worker process: a small picture of one style (a fixed seed, so it is always the same picture)."""
    from . import batch as B
    from .export import render
    kind, mod = B.CATEGORIES[cat]
    _n, W, H = B.SIZES[kind][0]
    k = 1200 / max(W, H)                       # a small artboard: the same design, much less to draw
    doc = B.make_one(mod, style, 1234, int(W * k), int(H * k), "random", None, {})[0]
    img = render(doc, THUMB * 2).convert("RGB")
    img.thumbnail((THUMB, THUMB))
    path = thumb_path(cat, style)
    img.save(path)
    return path
