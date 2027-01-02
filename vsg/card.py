"""The graphics card, for the videos of letters that are really thick (bling3d.py): the slices of their sides, and their fronts, rims and stones, are
put over one another there, with the same sums and the same rounding as on the processor. Any card will do that has a driver for OpenCL (NVIDIA, AMD and Intel bring one along). Where there
is none, where it makes another picture or where it is no quicker, all of it stays on the processor: try_out() finds that out with the first frame of every video."""
import contextvars
import os
import threading

import numpy as np

USE = contextvars.ContextVar("vector_studio_card", default=False)              # while a frame is drawn: has the card been found good for it?
WANT = contextvars.ContextVar("vector_studio_card_wanted", default=True)       # (not when somebody chose the processor)
HELPED = []                                                                    # what the card did for the last video, for the log
_LOCK = threading.RLock()
_HAVE = {}

CODE = """
#define PUT(v) convert_uchar4_sat_rte(v)
/* between four points of a picture, nothing beyond its edge; the way there: the matrix m from the page back to it */
inline int2 way(__global const float *m, float x, float y, float2 *f, int *ok) {
    float w = m[6] * x + m[7] * y + m[8];
    float2 p = (float2)((m[0] * x + m[1] * y + m[2]) / w, (m[3] * x + m[4] * y + m[5]) / w);
    *ok = w != 0.0f && fabs(p.x) < 1e6f && fabs(p.y) < 1e6f;
    float2 i = floor(p);
    *f = p - i;
    return convert_int2(i);
}
inline float4 get4(__global const uchar4 *s, int W, int H, int x, int y) { return x >= 0 && y >= 0 && x < W && y < H ? convert_float4(s[y * W + x]) : (float4)(0.0f); }
inline float2 get2(__global const uchar2 *s, int W, int H, int x, int y) { return x >= 0 && y >= 0 && x < W && y < H ? convert_float2(s[y * W + x]) : (float2)(0.0f); }
inline float4 at4(__global const uchar4 *s, int W, int H, __global const float *m, float x, float y) {
    float2 f; int ok; int2 i = way(m, x, y, &f, &ok);
    if (!ok || i.x < -1 || i.y < -1 || i.x >= W || i.y >= H) return (float4)(0.0f);
    float4 a = get4(s, W, H, i.x, i.y), b = get4(s, W, H, i.x + 1, i.y), c = get4(s, W, H, i.x, i.y + 1), d = get4(s, W, H, i.x + 1, i.y + 1);
    a += (b - a) * f.x; c += (d - c) * f.x;
    return rint(a + (c - a) * f.y);
}
inline float2 at2(__global const uchar2 *s, int W, int H, __global const float *m, float x, float y) {
    float2 f; int ok; int2 i = way(m, x, y, &f, &ok);
    if (!ok || i.x < -1 || i.y < -1 || i.x >= W || i.y >= H) return (float2)(0.0f);
    float2 a = get2(s, W, H, i.x, i.y), b = get2(s, W, H, i.x + 1, i.y), c = get2(s, W, H, i.x, i.y + 1), d = get2(s, W, H, i.x + 1, i.y + 1);
    a += (b - a) * f.x; c += (d - c) * f.x;
    return rint(a + (c - a) * f.y);
}
inline float4 over(float4 page, float4 top, float a) { return min(rint(page * (255.0f - a) / 255.0f) + top, 255.0f); }

/* the slices of the sides, from the back to the front, each over the last */
__kernel void slices(__global const uchar2 *e0, int W0, int H0, __global const uchar2 *e1, int W1, int H1, __global const float *m, __global const float *k, __global const uchar *who,
                     int n, __global uchar4 *out) {
    int x = get_global_id(0), y = get_global_id(1);
    float2 acc = (float2)(0.0f);
    float edge = 0.0f;
    for (int j = 0; j < n; j++) {
        float2 q = who[j] ? at2(e1, W1, H1, m + 9 * j, x, y) : at2(e0, W0, H0, m + 9 * j, x, y);
        edge = max(edge, q.y);
        acc = min(rint(acc * (255.0f - q.y) / 255.0f) + min(rint(q * (float2)(k[j], 1.0f)), 255.0f), 255.0f);
    }
    out[y * get_global_size(0) + x] = (uchar4)(convert_uchar2(acc), convert_uchar(edge), 0);
}

/* a lit front laid on the page: the stones a step down, the inner sides of the rim, the front */
__kernel void front(__global const uchar4 *top, __global const uchar4 *low, __global const uchar2 *wall, int W, int H, __global const float *m, int k, int floor_,
                    __global const uchar4 *lut, __global uchar4 *page) {
    int x = get_global_id(0), y = get_global_id(1), at = y * get_global_size(0) + x;
    float4 v = convert_float4(page[at]);
    if (floor_) {
        float4 q = at4(low, W, H, m, x, y);
        v = over(v, q, q.w);
        for (int j = 0; j < k; j++) {
            float2 e = at2(wall, W, H, m + 9 * (1 + j), x, y);
            v = over(v, rint(convert_float4(lut[(int)e.x]) * e.y / 255.0f), e.y);
        }
    }
    float4 q = at4(top, W, H, m + 9 * (1 + k), x, y);
    v = over(v, q, q.w); v.w = q.w;
    page[at] = PUT(v);
}
"""


class Card:
    """One graphics card: what is asked of it is done one after another."""

    def __init__(o, cl, device):
        o.cl, o.name = cl, device.name.strip()
        o.ctx = cl.Context([device])
        o.q = cl.CommandQueue(o.ctx)
        p = cl.Program(o.ctx, CODE).build()
        o.slices_, o.front_ = cl.Kernel(p, "slices"), cl.Kernel(p, "front")

    def up(o, a):
        m = o.cl.mem_flags
        return o.cl.Buffer(o.ctx, m.READ_ONLY | m.COPY_HOST_PTR, hostbuf=np.ascontiguousarray(a))

    def space(o, n):
        return o.cl.Buffer(o.ctx, o.cl.mem_flags.READ_WRITE, max(4, int(n)))

    def slices(o, mine, his, ways, k, who, size):
        """The slices of a body: (brightness, cover, outline) as one picture h x w x 4. ways: from a slice to the page; who: 1 for those of the word on its back."""
        w, h = size
        with _LOCK:
            his = mine if his is None else his
            out = o.space(w * h * 4)
            A, B = o.up(mine), None
            B = A if his is mine else o.up(his)
            i = np.int32
            args = (A, i(mine.shape[1]), i(mine.shape[0]), B, i(his.shape[1]), i(his.shape[0]), o.up(_back(ways)), o.up(np.array(k, np.float32)), o.up(np.array(who, np.uint8)), i(len(k)), out)
            step = max(16, int(1.5e8 / max(1, w * len(k))))                   # some rows at a time: Windows takes a card away from who keeps it busy for too long
            for y in range(0, h, step):
                o.slices_(o.q, (w, min(step, h - y)), None, *args, global_offset=(0, y))
            got = np.empty((h, w, 4), np.uint8)
            o.cl.enqueue_copy(o.q, got, out)
            return got

    def front(o, page, top, low, wall, lut, ways):
        """page: the part of the picture (h x w x 3) it goes on. top, low: the front and the stones, each (colours, cover); wall: the inner sides of the rim,
        (how bright, cover) in one; low and wall may be None. ways: of the stones, of every slice of the rim, of the front. Returns that part with it on it, and where it is."""
        import cv2 as cv
        four = lambda q: cv.merge([*cv.split(q[0]), q[1]])
        with _LOCK:
            h, w = page.shape[:2]
            H, W = top[1].shape
            i, L = np.int32, np.zeros((256, 4), np.uint8)
            L[:, :3] = lut[:, 0]
            m = o.cl.mem_flags
            a = o.up(four(top))
            b, c = (o.up(four(low)), o.up(wall)) if low is not None else (a, a)
            out = four((page, np.zeros((h, w), np.uint8)))
            on = o.cl.Buffer(o.ctx, m.READ_WRITE | m.COPY_HOST_PTR, hostbuf=out)
            o.front_(o.q, (w, h), None, a, b, c, i(W), i(H), o.up(_back(ways)), i(len(ways) - 2), i(low is not None), o.up(L), on)
            o.cl.enqueue_copy(o.q, out, on)
            return cv.cvtColor(out, cv.COLOR_BGRA2BGR), cv.extractChannel(out, 3)


def _back(ways):
    """The ways from the page back to each sheet."""
    M = np.linalg.inv(np.array(ways, float))
    return (M / np.abs(M).max((1, 2), keepdims=True)).astype(np.float32).ravel()


def find():
    """The graphics card, or None."""
    with _LOCK:
        if "card" not in _HAVE:
            _HAVE["card"] = None
            try:
                if os.environ.get("VSG_CARD", "").lower() not in ("off", "0", "no"):
                    import pyopencl as cl
                    all_ = [d for p in cl.get_platforms() for d in p.get_devices() if d.type & cl.device_type.GPU or os.environ.get("VSG_CARD") == "cpu"]
                    # its own memory first (a card, not a part of the processor), then the largest
                    all_.sort(key=lambda d: (not d.host_unified_memory, d.max_compute_units * d.max_clock_frequency), reverse=True)
                    if all_:
                        _HAVE["card"] = Card(cl, all_[0])
            except Exception:
                _HAVE["card"] = None
        return _HAVE["card"]


def now():
    """The card for the video that is being made, or None."""
    return find() if USE.get() else None


def lost():
    """It gave up (no room, or the driver is gone): the processor goes on alone."""
    _HAVE["card"] = None


def try_out(make):
    """make(): a frame. Is the card any good for this video? It has to draw the same picture as the processor, and sooner."""
    import time

    def timed(on):
        tok = USE.set(on)
        try:
            t = time.perf_counter()
            a = make()
            return np.asarray(a[0] if isinstance(a, tuple) else a), time.perf_counter() - t
        finally:
            USE.reset(tok)
    try:
        timed(True)                                                           # (the first time everything has to get there)
        a, fast = timed(True)
        b, slow = timed(False)
        off = np.abs(a.astype(np.int16) - b).max(-1)
        return fast < 0.95 * slow and float(off.mean()) < 0.15 and float((off > 6).mean()) < 4e-4
    except Exception:
        lost()
        return False
