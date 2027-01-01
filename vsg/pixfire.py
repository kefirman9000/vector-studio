"""The fire of old GIFs: big pixels, a handful of colours, a few pictures a second. Every place takes the heat of the one under it, a little cooler and a little to the side
(as the games of the nineties did it). What cools it repeats after a loop, and nothing older than the height of the page is left in it: so the loop has no seam."""
import numpy as np

STEPS = 3                          # how many places it climbs from one picture to the next
RATE = 8                           # pictures a second, over the videos of other designs


def heat(M, tall, seed, f=0, many=12, fuel=None):
    """How hot every place is, 0..1. M: what burns (rows x cols). tall: about how high the flames stand, in rows. f of many: which picture of the loop."""
    M, pad = np.asarray(M, bool), 12
    M = np.pad(M, ((0, 0), (pad, pad)), mode="edge")                          # (nothing piles up at the sides)
    R, C = M.shape
    many = max(2, int(many))
    loop = many * STEPS
    g = np.random.default_rng([int(seed) % 2 ** 31, 77])

    def lumps(size, tall=1.0):
        """Soft lumps that go on below where they end above: loop rows, one after the other."""
        r = max(1 if tall > 4 else 2, round(loop / size / tall))
        A = g.random((r, C // size + 3))
        y, x = np.arange(loop) / loop * r, np.arange(C) / size
        a, b = y.astype(int), x.astype(int)
        u, v = x - b, (y - a)[:, None]
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        row = lambda q: A[q % r][:, b] * (1 - u) + A[q % r][:, b + 1] * u
        return row(a) * (1 - v) + row(a + 1) * v
    fine = min(tall, 34)                                                       # (how wide the tongues are)
    big, small, slow = lumps(max(5, round(fine / 5)), 1.5), lumps(max(3, round(fine / 9)), 2.0), lumps(max(5, round(fine / 4.6)), 9.0)
    N = 0.30 * big + 0.25 * small + 0.45 * slow
    N = np.clip((N - 0.5) * 2.1 + 0.5, 0, 1)
    less = 1.0 / (tall * (0.22 + 1.9 * N ** 1.9))                             # where little cools it, it climbs: a tongue
    drift, lean = (lumps(max(6, round(fine / 2.2)), 1.6) - 0.5) * 1.5, (lumps(max(8, round(fine / 1.6)), 1.2) - 0.5) * 1.3      # and they lick from side to side
    dice = g.random((loop, C)) - 0.5
    src = np.where(M, 0.86 if fuel is None else np.pad(fuel, ((0, 0), (pad, pad)), mode="edge"), 0.0).astype(np.float32)
    H = src.copy()
    at, ys, rows = np.arange(C), np.arange(R - 1)[:, None], np.arange(R - 1)
    now = int(f) * STEPS
    for n in range(now - (R + 4), now + 1):
        q = (rows + n) % loop     # the lumps climb along with the heat
        d = np.clip(np.round(drift[q] + lean[rows % loop] + dice[(rows * 7 + n * 5) % loop] * 1.3), -1, 1).astype(int)
        x = at + d
        below = H[1:]
        b = 0.60 * below[ys, np.clip(x, 0, C - 1)] + 0.20 * below[ys, np.clip(x - 1, 0, C - 1)] + 0.20 * below[ys, np.clip(x + 1, 0, C - 1)]
        H[:-1] = np.maximum(np.clip(b - less[q] * (0.75 + dice[(rows * 3 + n) % loop] * 0.9), 0, 1), src[:-1])
        H[-1] = src[-1]
    return H[:, pad:-pad]


def paint(H, cols, bayer, dither=True):
    """(colours, where it burns): hard steps, or one dot in two at the seams."""
    h, w = H.shape
    b = np.tile(bayer, (h // 8 + 1, w // 8 + 1))[:h, :w] if dither else 0.5
    v = np.interp(H, (0.0, 0.07, 0.24, 0.44, 0.66, 0.88), range(6))
    n = np.clip(np.floor(v + 0.25 + 0.5 * b), 0, 5).astype(int)
    pal = np.array([(0, 0, 0)] + [tuple(c) for c in cols], np.uint8)
    return pal[n], n > 0
