"""Gradients without steps. Vector files hold flat fills only, so a gradient is a stack of flat shapes; with too few of them the steps show.
fill(doc) finds such stacks and puts the missing shades in between, until every step is as small as a screen can show."""
from .core import Path, Shape, hex_to_rgb

FEW, WIDE = 5, 18          # a gradient: at least so many shapes one after another, each at most so many levels (of 255) from the last
STEP = 1.6                 # how far two shades may lie apart in the end


def _same(a, b):
    if len(a) != len(b):
        return False
    for p, q in zip(a, b):
        if p[0] != q[0]:
            return False
    return True


def _near(a, b, far):
    """No corner goes further than that: else the two only happen to have as many corners (strips of a letter where one of its strokes ends)."""
    return all(abs(x - y) <= far for p, q in zip(a, b) for x, y in zip(p[1:], q[1:]))


def _move(a, b):
    """How each corner of the bounding box moves from shape a to shape b."""
    return tuple(q - p for p, q in zip(a, b))


def _like(d, e, size):
    """Two moves one after the other that belong together."""
    far = max(max(map(abs, d)), max(map(abs, e)))
    return all(abs(p - q) <= 0.45 * far + 0.0015 * size for p, q in zip(d, e))


def _stack(a, b, d):
    """Does shape b lie on shape a (or right beside it, as the next strip of a wide field)?"""
    inside = b[0] >= a[0] - 1e-6 and b[1] >= a[1] - 1e-6 and b[2] <= a[2] + 1e-6 and b[3] <= a[3] + 1e-6
    around = a[0] >= b[0] - 1e-6 and a[1] >= b[1] - 1e-6 and a[2] <= b[2] + 1e-6 and a[3] <= b[3] + 1e-6
    if inside or around:
        return True
    w, h = a[2] - a[0], a[3] - a[1]
    dx, dy = max(abs(d[0]), abs(d[2])), max(abs(d[1]), abs(d[3]))
    return (dy < 1e-6 + 0.02 * dx and dx <= 1.05 * w and h > 5 * w) or (dx < 1e-6 + 0.02 * dy and dy <= 1.05 * h and w > 5 * h)


def fill(doc):
    size = max(doc.width, doc.height)
    for _name, shapes in doc.layers:
        n = len(shapes)
        if n < FEW:
            continue
        cols, boxes, known = [None] * n, [None] * n, {}

        def col(i):
            if cols[i] is None:
                cols[i] = hex_to_rgb(shapes[i].fill)
            return cols[i]

        def box(i):
            if boxes[i] is None:
                boxes[i] = shapes[i].path.bbox()
            return boxes[i]

        def next_to(i):
            """compare(i), worked out once: the same two shapes are asked about again for every place a gradient could begin."""
            if i not in known:
                known[i] = compare(i)
            return known[i]

        def compare(i):
            """Shape i + 1 carries the gradient on from shape i. -> its colour step and its move, or None."""
            a, b = shapes[i], shapes[i + 1]
            if not (a.fill and b.fill) or (a.stroke and a.stroke != a.fill) or (b.stroke and b.stroke != b.fill) or bool(a.stroke) != bool(b.stroke) or a.evenodd != b.evenodd:
                return None
            ca, cb = a.path.cmds, b.path.cmds
            if len(ca) != len(cb) or not 4 <= len(ca) <= 400:
                return None
            (r0, g0, b0), (r1, g1, b1) = col(i), col(i + 1)
            d = max(abs(r0 - r1), abs(g0 - g1), abs(b0 - b1))
            if d > WIDE or not _same(ca, cb):
                return None
            mv = _move(box(i), box(i + 1))
            q = box(i)
            wide = max(q[2] - q[0], q[3] - q[1])
            if max(map(abs, mv)) >= 1e-9 and wide >= 0.03 * size and _stack(box(i), box(i + 1), mv) and _near(ca, cb, 3 * max(map(abs, mv)) + 0.002 * size):
                return d, mv
            if len(ca) <= 9 and wide >= 0.010 * size and d <= 15 and _strip(ca, cb):
                return d, None
            return None                                                       # (or too small to show its steps)

        out, i, touched = [], 0, False
        while i < n:
            j, steps, last = i, [], None
            while j + 1 < n:
                r = next_to(j)
                if r is None or steps and (last is None) != (r[1] is None) or last is not None and not _like(last, r[1], size):
                    break
                steps.append(r[0])
                last = r[1]
                j += 1
            if len(steps) + 1 >= FEW and max(steps) > STEP + 0.5 and _steady([col(q) for q in range(i, j + 1)]):
                touched = True
                for q in range(i, j):
                    a, b = shapes[q], shapes[q + 1]
                    out.append(a)
                    k = int(steps[q - i] / STEP)
                    A, B = col(q), col(q + 1)
                    for z in range(1, k + 1):
                        f = z / (k + 1)
                        c = "#%02X%02X%02X" % tuple(int(round(x + (y - x) * f)) for x, y in zip(A, B))
                        t, u_ = getattr(a.fill, "at", None), getattr(b.fill, "at", None)
                        if t is not None and u_ is not None:                  # colours of a round that turns: these turn with them
                            c = type(a.fill)(c)
                            n_ = len(a.fill.ring)
                            c.ring, c.at = a.fill.ring, t + (((u_ - t + n_ / 2) % n_) - n_ / 2) * f
                        P = Path([(u[0], *(x + (y - x) * f for x, y in zip(u[1:], w[1:]))) for u, w in zip(a.path.cmds, b.path.cmds)])
                        out.append(Shape(P, fill=c, stroke=c if a.stroke else None, width=a.width, cap=a.cap, join=a.join, evenodd=a.evenodd))
                i = j                                                         # the last one may begin another gradient
                if j + 1 >= n:
                    out.append(shapes[j])
                    break
                r = next_to(j)
                if r is None:
                    out.append(shapes[j])
                    i = j + 1
            else:
                out.append(shapes[i])
                i += 1
        if touched:
            shapes[:] = out


def _strip(ca, cb):
    """Two pieces of a ribbon or tube, one right after the other: every corner moves about the same way, no further than the piece is long,
    and the piece is wider than long. -> the move, or None."""
    A = [(c[-2], c[-1]) for c in ca if c[0] != "Z"]
    B = [(c[-2], c[-1]) for c in cb if c[0] != "Z"]
    n = len(A)
    M = [(q[0] - p[0], q[1] - p[1]) for p, q in zip(A, B)]
    ux, uy = sum(m[0] for m in M) / n, sum(m[1] for m in M) / n
    L = (ux * ux + uy * uy) ** 0.5
    if L < 1e-9 or any((m[0] - ux) ** 2 + (m[1] - uy) ** 2 > (0.75 * L) ** 2 for m in M):
        return None
    ux, uy = ux / L, uy / L
    P, Q = [x * ux + y * uy for x, y in A], [y * ux - x * uy for x, y in A]
    long, wide = max(P) - min(P), max(Q) - min(Q)
    return (ux * L, uy * L) if L <= 1.25 * long and wide > 1.6 * L else None


def _steady(C):
    """The colours go one way (one turn is allowed), and get somewhere."""
    turns = 0
    for k in range(3):
        s, t = 0, 0
        for a, b in zip(C, C[1:]):
            d = b[k] - a[k]
            if abs(d) > 1:
                if s and (d > 0) != (s > 0):
                    t += 1
                s = d
        turns = max(turns, t)
    return turns <= 2 + len(C) // 9 and max(max(c[k] for c in C) - min(c[k] for c in C) for k in range(3)) >= 8


# ---------------------------------------------------------------- pictures and videos
def soft(img):
    """Has the picture soft shading, whose last steps (one level of 255) could still show as rings? img: a PIL picture, about 600 wide."""
    import numpy as np
    A = np.asarray(img.convert("RGB")).astype(np.int16)
    n = 0
    for ax in (0, 1):
        d = np.abs(np.diff(A, axis=ax)).max(-1)
        far = d
        for a in (0, 1):                                                      # not beside an edge: its soft pixels do not count
            far = np.maximum.reduce([np.roll(far, q, a) for q in (-2, -1, 0, 1, 2)])
        n += ((d > 0) & (far <= 5)).mean()
    return n > 0.02


def video_filter(short, grain=True):
    """ffmpeg filter that evens out steps of one or two levels in ten bits, adds a grain nobody sees and spreads the rest of the rounding.
    short: the short side of the video in pixels."""
    r = max(16, min(60, round(short / 38)))
    return (f"format=gbrp10le,deband=1thr=0.011:2thr=0.011:3thr=0.011:range={r}:direction=6.283:blur=1:coupling=0,"
            + ("noise=alls=5," if grain else "") + "scale=sws_dither=ed:flags=bicubic+accurate_rnd+full_chroma_int")


def save_jpg(img, out, quality=92, **more):
    """Save a picture as JPEG; one with soft shading is evened out first and packed gently enough to keep it so."""
    img = img.convert("RGB")
    q = even(img)
    if q is not img:
        quality, more = max(quality, 95), dict(more, subsampling=0)
    q.save(out, "JPEG", quality=quality, **more)


def even(img):
    """The same for a picture that is saved: where it changes by a level or two only, the steps melt into one another."""
    import numpy as np
    if img.mode != "RGB":
        return img
    small = img.copy()
    small.thumbnail((640, 640), 0)
    if not soft(small):
        return img
    A = np.asarray(img)
    H, W = A.shape[:2]
    r = max(4, min(80, min(H, W) // 50))
    out = np.empty_like(A)
    rnd = np.random.default_rng(7)
    grain = (rnd.random((256, 256)) + rnd.random((256, 256)) - 1.0).astype(np.float32) * 1.35

    try:
        import cv2
    except ImportError:
        cv2 = None

    def box(Q, k):
        """Mean over (2 k + 1)^2 places."""
        if cv2 is not None:                                                   # the same sums, many times as fast
            return cv2.boxFilter(Q, cv2.CV_32F, (2 * k + 1, 2 * k + 1), borderType=cv2.BORDER_REPLICATE)
        for ax in (0, 1):
            P = np.concatenate([np.repeat(np.take(Q, [0], ax), k + 1, ax), Q, np.repeat(np.take(Q, [-1], ax), k, ax)], ax)
            C = np.cumsum(P, ax, dtype=np.float64)
            m = 2 * k + 1
            Q = ((np.take(C, range(m, C.shape[ax]), ax) - np.take(C, range(0, C.shape[ax] - m), ax)) / m).astype(np.float32)
        return Q
    for c in range(3):
        a = A[..., c].astype(np.float32)
        b = box(a, r)
        v = box(a * a, r) - b * b                                             # flat, or changing by a level or two only
        w = np.clip(1.6 - v / 2.2, 0, 1)
        q = a + (b - a) * w * (np.abs(b - a) < 2.6)
        g = np.tile(grain, (H // 256 + 1, W // 256 + 1))[:H, :W]
        q = q + g * (w > 0) * (v > 1e-3)                                      # clean flat colours stay clean
        out[..., c] = np.clip(np.rint(q), 0, 255)
    from PIL import Image
    return Image.fromarray(out)


def finer(cols, length, size, most=400):
    """The colours of a gradient with shades between them, as many as show: length = how far it runs, size = the longer side of the page.
    Colours that are meant as separate stripes (few of them, or far apart) come back as they are."""
    if len(cols) < 4 or not all(isinstance(c, str) for c in cols):
        return cols
    C = [hex_to_rgb(c) for c in cols]
    D = [max(abs(p - q) for p, q in zip(a, b)) for a, b in zip(C, C[1:])]
    soft_ = [d for d in D if d <= WIDE + 14]                                  # one hard jump may stay among many soft steps
    if len(soft_) < 0.85 * len(D) or max(soft_) <= STEP + 0.5 or not _steady(C):
        return cols
    k = min(int(-(-max(soft_) // 2)), int(length / len(cols) / (0.0011 * size)), max(1, most // len(cols)))
    if k < 2:
        return cols
    out = []
    for i, a in enumerate(C):                                                 # every colour keeps the middle of its own band
        for z in range(k):
            f = (z + 0.5) / k - 0.5
            j = min(len(C) - 1, i + 1) if f > 0 else max(0, i - 1)
            b = C[j] if i == j or D[min(i, j)] <= WIDE + 14 else a
            f = abs(f)
            out.append("#%02X%02X%02X" % tuple(int(round(x + (y - x) * f)) for x, y in zip(a, b)))
    return out
