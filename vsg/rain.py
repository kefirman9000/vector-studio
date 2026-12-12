"""Digital rain for videos: falling code done the way the classic effect works.

The characters don't slide down the screen. They sit in a fixed grid of cells, and what falls is the light: each column
has one or two "drops" whose bright, near-white leading character moves down cell by cell, leaving a tail that fades
behind it. Every column has its own speed, tail length and start time, so the streams never move in step. Characters
in the grid now and then swap for another one where they stand, a few drops hesitate for a moment, and the tail of a
drop fades as it nears the bottom of the frame.

Everything repeats exactly once per video loop (speeds are whole numbers of passes per loop, character swaps happen
a whole number of times per loop), so the clip loops seamlessly."""
import math
import random

from . import anim as _A
from .core import mix


def _h(*a):
    """A well-mixed hash of a few integers (neighbouring cells must not get look-alike characters)."""
    x = 0x811C9DC5
    for v in a:
        x = (x ^ (int(v) & 0xFFFFFFFF)) * 0x01000193 & 0xFFFFFFFF
        x ^= x >> 16
        x = x * 0x85EBCA6B & 0xFFFFFFFF
        x ^= x >> 13
        x = x * 0xC2B2AE35 & 0xFFFFFFFF
        x ^= x >> 16
    return x


def draw(doc, t, W, H, cell, seed, color_at, bg, chars="01", put=None, layer="Rain", head_col="#FFFFFF",
         density=1.0, skip=None):
    """Draw one frame of digital rain at loop time t (0..1).
    cell: character height; color_at(x, y) -> the colour of the code there; put(doc, layer, ch, x, y, size, col) draws
    a character; skip(x, y) -> True for cells to leave empty (a gap or a logo)."""
    r = random.Random(seed)
    gx, gy = cell * 0.78, cell * 1.18
    cols = int(W / gx) + 1
    rows = int(H / gy) + 2
    for depth in (0, 1):                                      # back: smaller, dimmer, slower; front: the main streams
        scale = 0.72 if depth == 0 else 1.0
        cgx, cgy = gx * scale, gy * scale
        ncol = int(W / cgx) + 1
        nrow = int(H / cgy) + 2
        dim = 0.42 if depth == 0 else 1.0
        for i in range(ncol):
            x = (i + 0.5) * cgx
            if r.random() > (0.45 if depth == 0 else 0.8) * density:
                r.random(), r.random(), r.random(), r.random(), r.random()
                continue
            drops = 1 if r.random() < 0.7 else 2
            # a calm, readable fall: a drop crosses the frame in about 6-11 s (back layer 10-16 s), as a whole number of
            # passes per loop so the video still loops
            speed = _A.per_loop(r.uniform(6.0, 11.0) if depth else r.uniform(10.0, 16.0))
            for d in range(drops):
                L = r.randint(6, 28)                              # tail length in cells
                span = nrow + L + 4
                ofs = r.random()
                wob = r.uniform(0.0, 0.025) if r.random() < 0.3 else 0.0     # a hesitating drop
                pos = (ofs + speed * t + wob * math.sin(math.tau * (t * 2 + ofs))) % 1.0
                head = pos * span - 2                            # head row (fractional)
                hr = int(math.floor(head))
                for k in range(L + 1):                           # cells from the head backwards up the tail
                    j = hr - k
                    if j < 0 or j >= nrow:
                        continue
                    y = (j + 0.5) * cgy
                    if skip and skip(x, y):
                        continue
                    f = 1.0 - (k + (head - hr)) / (L + 1)        # 1 at the head, 0 at the end of the tail
                    if f <= 0:
                        continue
                    low = max(0.0, (y / H - 0.72) / 0.28)        # the stream fades as it nears the bottom
                    b = dim * (f ** 1.5) * (1.0 - 0.75 * low)
                    hc = _h(seed, depth, i, j)
                            swaps = _A.per_loop(1.5 + (hc % 9) * 0.4)     # a cell's character changes every 1.5-5 s
                    ci = _h(hc, int(t * swaps + (hc >> 8) % 97 / 97.0) % swaps)
                    ch = chars[ci % len(chars)]
                    base = color_at(x, y)
                    if k == 0:                                   # the bright, almost white leading character (the video's
                        col = mix(base, head_col, 0.75 if depth else 0.45)   # bloom gives it its glow)
                    else:
                        col = mix(bg, base, max(0.05, b))
                    put(doc, layer, ch, x, y, cell * scale, col)
