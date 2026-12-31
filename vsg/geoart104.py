"""A grindcore logo that is part of the lava (own designs). Letters and wax are one liquid: where a lump comes near they run together, it
passes straight through, its colour soaks into the letters and is left behind, and they stand in it as ridges, so that the word can
always be read. The wax does not mind the letters: it rises and sinks as if they weren't there."""
import math
import random

import numpy as np

from . import anim, clay, params, picks, press
from .core import Doc, Shape, mix, polygon
from .geoart61 import _out, _pixels
from .geoart103 import _colours, _hsv, _rgb, _shapes
from .overprint import SC, _to_path

TAU = math.tau
_KEPT = {}
# what can be picked (Create, "Pick everything")
FINISHES = {"auto": "Random", "wax": "Waxy", "gloss": "Glossy", "chrome": "Liquid metal", "glow": "Glowing", "clear": "See-through jelly"}
LETTERS = {"auto": "Same as the liquid", **{k: v for k, v in FINISHES.items() if k != "auto"}}
PICTURE = {"auto": "Random", "smooth": "Smooth 3D", "dither": "Dithered pixels"}
POOLS = {"auto": "As usual", "both": "Top and bottom", "top": "Top only", "bottom": "Bottom only", "none": "None"}
WAYS = {"auto": "Random", "down": "Down", "up": "Up", "out": "Out to all sides (drips)"}
SOAK = {"auto": "Normal", "none": "Not at all", "lots": "A lot"}
BACKS = {"auto": "Random", "rings": "Rings", "whirl": "Whirl", "liquid": "Marbled", "rays": "Rays", "soft": "Soft gradient"}
ORBITS = {"auto": "As usual", "none": "None", "few": "A few", "some": "Some", "many": "Many"}
PATHS = {"auto": "Random", "ring": "Round the word", "cross": "Two rings that cross", "through": "In and out through the word"}
DROPS = {"auto": "Yes", "none": "No"}
FINISH = ["wax", "wax", "gloss", "gloss", "chrome", "glow"]


def _again(state):
    """The same dice once more: something is drawn anew without a change for all that follows."""
    g = random.Random()
    g.setstate(state)
    return g


def _make(rng, W, H, mode="lava"):
    ask = params.get()
    from . import geoart92, metalfin
    from .geoart99 import _field
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    nm, dark, C, _hot = _colours(rng)
    word = geoart92._word(rng)
    with anim.still():
        U = geoart92._logo(rng, W, H, ch([q for q in geoart92.LOOKS if q not in ("metal_cells", "metal_web")] + ["metal_blade"]), word)
    a, b, c, d = metalfin.bounds(U)
    f = min(0.92 * W * SC / (c - a), 0.80 * H * SC / (d - b)) * metalfin.size()
    U = [[(int(W / 2 * SC + (x - (a + c) / 2) * f), int(H / 2 * SC + (y - (b + d) / 2) * f)) for x, y in r] for r in U]
    wide = W / m
    n = max(5, round(ch([7, 8, 9, 10]) * (wide / 1.78) ** 0.8))

    def wax(g, n):                                                            # x, size, where it begins, how far it goes, how it leans, and when
        v, out = g.uniform, []
        for i in range(n):
            r = v(0.075, 0.145)
            out.append(((i + 0.5 + v(-0.35, 0.35)) / n * wide, r * ask.lq_size, (i * 0.382 + v(-0.10, 0.10)) % 1.0, v(0.60, 0.72), v(-0.10, 0.10), v(0, 1), v(0.85, 1.25)))
        return out
    st = rng.getstate()
    lumps = wax(rng, n)
    if ask.lq_many != 1:
        lumps = wax(_again(st), max(1, round(n * ask.lq_many)))
    # letters and wax are never of one colour
    gap = lambda p, q: float(np.abs(_rgb(p) - _rgb(q)).sum())
    ia = max(range(6), key=lambda k: sorted(gap(C[k], q) for q in C)[2] + v(0, 0.35))
    ib = max((k for k in range(6) if k != ia), key=lambda k: gap(C[k], C[ia]) + v(0, 0.4))
    a_, b_ = picks.one("logo") or C[ia], picks.one("liquid") or C[ib]
    rest = [C[k] for k in range(6) if k not in (ia, ib)]
    for i, c in enumerate(rest):                                              # nothing behind the word is of its own colour
        z = 0
        while gap(rest[i], a_) < 0.62 and z < 8:
            z += 1
            rest[i] = picks._shift(c, 0.0, 0.11 * z)
    if picks.get("back"):
        rest = picks.spread(picks.get("back"), max(4, len(picks.get("back"))))
        nm = picks.name(picks.get("back"))
    if picks.one("logo") or picks.one("liquid"):
        nm = picks.name([a_, b_])                                             # (the title names what is seen)
    dark = picks.one("page") or dark
    st = rng.getstate()
    plan = _plan(rng, mode, W / m, H / m)
    if ask.lq_many != 1:
        plan = _plan(_again(st), mode, W / m, H / m, ask.lq_many)
    d = plan | dict(fat=0.0045, nm=nm, dark=dark, C=C, U=U, word=word, lumps=lumps, a=a_, b=b_, rest=rest, hot=_hsv(v(0, 1), v(0, 0.12), 1.0), look=ch(["smooth", "smooth", "smooth", "dither", "dither"]),
                finish=ch(FINISH), field=_field(rng, W, H) if rng.random() < 0.88 else None, near=v(0.011, 0.018), sun=ch([-1, 1]), slow=v(12, 15), wob=(v(5, 9), v(4, 8), v(0, TAU), v(0, TAU)), px=m / ch([240, 270]), seed=rng.randrange(10 ** 9), dim=v(0.88, 1.0), W=W, H=H)
    # ---- what was picked by hand
    d["hot"] = picks.one("shine") or d["hot"]
    d["finish"] = d.pop("kind", d["finish"])
    if ask.lq_finish in FINISHES and ask.lq_finish != "auto":
        d["finish"] = ask.lq_finish
    d["skin"] = ask.lq_letters if ask.lq_letters in FINISHES and ask.lq_letters != "auto" else d["finish"] if d["finish"] != "clear" else "gloss"
    if ask.lq_look in ("smooth", "dither"):
        d["look"] = ask.lq_look
    if ask.lq_back == "soft":
        d["field"] = None
    elif ask.lq_back in BACKS and ask.lq_back != "auto":
        d["field"] = _field(random.Random(d["seed"]), W, H, ask.lq_back)
    d["pools"] = {"both": (1, 1), "top": (1, 0), "bottom": (0, 1), "none": (0, 0)}.get(ask.lq_pool) or {"lava": (1, 1), "slime": (1, 1)}.get(mode, (0, 1 if d.get("to") == "down" else 0))
    if mode == "drip" and ask.lq_way in ("down", "up", "out"):
        d["to"] = ask.lq_way
        if ask.lq_pool == "auto":
            d["pools"] = (0, 1 if d["to"] == "down" else 0)
    d["up"] = mode in ("slime", "pour") and ask.lq_way == "up"
    if d["up"] and mode == "pour":
        d["to"] = "up"                                                        # (its places are looked for on the upper edges)
    if d["up"]:
        d["pools"] = d["pools"][::-1] if mode == "slime" or ask.lq_pool != "auto" else d["pools"]                                         # (it is reckoned head down)
    d["soak"] = {"none": 0.0, "lots": 0.86}.get(ask.lq_soak, 0.42)
    d["speed"], d["shine"], d["high"], d["shade"] = ask.lq_speed, ask.lq_shine, ask.lq_high, ask.lq_shade
    if "fat_" in d:
        d["fat_"] *= ask.lq_size
    from . import pour
    pour.orbits(d, ask, mode)
    if "runs" in d:
        d["runs"] = [(q[0], q[1] * ask.lq_size) + q[2:] for q in d["runs"]]
        if ask.lq_drops == "none":
            d["from"], d["ends"] = [], [q and z for q, z in zip(d["ends"], d["reach"])]
    params.note(lq_finish=d["finish"], lq_look=d["look"], lq_back="soft" if d["field"] is None else ask.lq_back, **({"lq_way": d["to"]} if mode == "drip" else {}))
    return d


def _plan(rng, mode, wide, H, more=1.0):
    """What is different when it drips or oozes. (Drawn last: the designs with lava stay as they were.)"""
    v, ch = rng.uniform, rng.choice
    if mode == "drip":
        return dict(mode=mode, to=ch(["down"] * 6 + ["up", "out"]), many=max(1, round(ch([10, 13, 16]) * wide ** 0.6 * more)), beat=v(5.0, 6.5), fat_=v(0.026, 0.038), pool=v(0.03, 0.07))
    if mode == "pour":
        from . import pour
        return pour.plan(rng, wide, more)
    if mode == "slime":
        n = max(4, round(ch([6, 7, 8, 9]) * (wide / 1.78) ** 0.8))
        n = n if more == 1 else max(2, round(n * more))
        return dict(mode=mode, pool=v(0.05, 0.10), runs=[((i + 0.5 + v(-0.32, 0.32)) / n * wide, v(0.017, 0.040), v(0.004, 0.022), v(4, 8), v(0, TAU), v(0, 1), v(0.30, 0.52), v(0.03, 0.12)) for i in range(n)]) | _tips(rng, n, wide, H)
    return dict(mode=mode)


def _tips(rng, n, wide, H):
    """How far down every run of slime reaches (0: all the way), and the drops that fall from the ends."""
    v = rng.uniform
    return dict(ends=[0 if q else 1 for q in rng.sample([1] * max(1 if n < 4 else 2, round(n * 0.4)) + [0] * n, n)], to="down", beat=v(5.0, 6.5), fat_=v(0.024, 0.034), many=0, reach=[v(0.16, 0.62) * H for _ in range(n)], late=[(v(0, 1), v(0.8, 1.2)) for _ in range(n)])


def _origins(d, wide, H):
    """Where drops leave the letters: places on their edge that look the way the drops go, well apart: [(x, y, way)]."""
    if "from" not in d:
        h = 360
        w = round(h * wide / H)
        D = _far_from(d, w, h) * h / 1.0
        gy, gx = np.gradient(D)
        g = random.Random(d["seed"])
        J, I = np.nonzero((np.abs(D) < 0.75))
        n = np.hypot(gx[J, I], gy[J, I]) + 1e-6
        ox, oy = -gx[J, I] / n, -gy[J, I] / n                                 # out of the letter
        cx, cy = w / 2, h / 2
        if d["to"] == "out":
            u, v = (I - cx) / w, (J - cy) / h
            q = np.hypot(u, v) + 1e-6
            wx, wy = u / q, v / q
        else:
            wx, wy = np.zeros(len(I)), np.full(len(I), 1.0 if d["to"] == "down" else -1.0)
        ok = np.nonzero(ox * wx + oy * wy > 0.80)[0].tolist()
        g.shuffle(ok)
        far = lambda i: (J[i] - cy) / h * wy[i] + (I[i] - cx) / w * wx[i]
        ok = sorted(ok, key=lambda i: -far(i) + g.uniform(0, 0.55))           # those at the lower edge first, but also some between the lines
        out = []
        for i in ok:
            p = (I[i] / h * H, J[i] / h * H)
            if all(math.hypot((p[0] - q[0]) * (1 if d["to"] != "out" else 1), (p[1] - q[1]) * (0.35 if d["to"] != "out" else 1)) > 0.085 for q in out):
                out.append(p + (float(wx[i]), float(wy[i]), g.random(), g.uniform(0.72, 1.25)))
                if len(out) >= d["many"]:
                    break
        d["from"] = out
    return d["from"]


def _off(g, c):
    """g without its long tail, c less where it is large - with no corner anywhere: the light would show it as a crease."""
    return g * g / (g + 2 * c)


def _past(z, k):
    """z where it is above 0, else 0, the bend between the two rounded over a length of k."""
    return 0.5 * (z + np.sqrt(z * z + k * k))


def _drops(d, x, y, wide, H, T):
    """Drops that come out of the letters: they swell, hang, are drawn out to a thread, let go and fall."""
    F = np.zeros((y.shape[0], x.shape[1]), np.float32)
    mine, drag = F.copy(), F.copy()
    k = anim.per_loop(d["beat"] / d["speed"])
    down = d["to"] == "down" and d["pools"][1]
    lift = 0.0
    if down:                                                                  # what has fallen stands below
        a, b, pa, pb = d["wob"]
        s = H - d["pool"] + 0.007 * np.sin(a * x + pa + TAU * k * T) + 0.004 * np.sin(1.9 * b * x + pb - TAU * 2 * k * T)
    for x0, y0, wx, wy, ph, big in _origins(d, wide, H):
        if d["mode"] == "drip":
            ox, oy = _shift(d, x0, H - y0 if d["up"] else y0)
            x0, y0 = x0 + ox, y0 + (-oy if d["up"] else oy)
        R = d["fat_"] * big
        u = (k * T + ph) % 1.0
        way = (H - y0 + 2.2 * R if wy > 0 else y0 + 2.2 * R) if d["to"] != "out" else 1.15 * max(wide, H) * 0.62
        ends = 0.42 + min(0.56, 0.52 * math.sqrt(way / 0.75))
        grow = min(1.0, u / 0.42)
        r = R * (grow * grow * (3 - 2 * grow)) ** 0.5
        z = 0.0 if u < 0.42 else (math.exp(2.6 * min(1.0, (u - 0.42) / (ends - 0.42))) - 1) / (math.exp(2.6) - 1)
        if u > ends and down:                                                 # it went into what stands below: a wave goes out from there
            q = (u - ends) / max(0.02, 1 - ends)
            lift = lift + 0.010 * big * math.sin(math.pi * min(1, q * 3)) * np.exp(-((x - x0) / 0.05) ** 2) * (1 - q) if q < 1 else lift
        if u <= ends and r > 1e-4:
            s_ = 0.55 * r + way * z
            if d["mode"] == "slime":                                          # it swells inside the strand and comes out of it round, not as a point
                q = min(1.0, max(0.0, (grow - 0.40) / 0.60))
                s_ = 1.55 * R * q * q * (3 - 2 * q) - r - 1.0 * R * (1 - q) + way * z
            cx, cy = x0 + wx * s_, y0 + wy * s_
            fast = min(1.0, z * 5) * (1 - 0.4 * z)
            across, along = (x - cx) * -wy + (y - cy) * wx, (x - cx) * wx + (y - cy) * wy
            tail = 1 - (1 - 1 / (1 + 1.5 * fast)) * (0.5 - 0.5 * np.tanh(along / (0.7 * r)))             # round before, drawn out behind
            g = r * r / (across ** 2 * (1 + 0.35 * fast) + (along * tail) ** 2 + 1e-5)
            g = _off(g, 0.10)
            F += g
            mine += g * (1 - 0.55 * z)
            drag += np.minimum(g, 1.0) * 0.5 * wy * (grow if z == 0 else 1 - z)
            L = max(0.0, s_)                                                            # the thread, thinner and thinner until it tears
            thin = R * 0.40 * grow * max(0.0, 1 - L / (7.5 * R)) ** 1.3
            if d["mode"] == "slime":                                          # (there is no thread before the drop lets go)
                thin *= min(1.0, z * 25)
            if thin > 0.0012:
                q = np.clip((x - x0) * wx + (y - y0) * wy, 0, L)
                e = thin * (1 + 1.3 * np.abs(2 * q / max(L, 1e-6) - 1) ** 3)
                g = e * e / ((x - x0 - wx * q) ** 2 + (y - y0 - wy * q) ** 2 + 1e-6)
                g = _off(g, 0.10)
                F += g
                mine += g
        elif u > 0.92 or u < 0.04:
            pass
    share = mine / np.maximum(F, 1e-3)
    if down:
        P = 0.0021 / (_past(s - lift - y, 0.02) ** 2 + 1.0e-3)
        F, share = F + P, share * F / np.maximum(F + P, 1e-3)
    P = _edges(d, x, y, H, T, d["pools"][0] and d["mode"] == "drip", d["pools"][1] and not down)
    if P is not None:
        F, share = F + P, share * F / np.maximum(F + P, 1e-3)
    return F.astype(np.float32), drag.astype(np.float32), np.clip(share, 0, 1).astype(np.float32)


def _edges(d, x, y, H, T, top, low):
    """Liquid that stands along the upper or lower edge."""
    if not (top or low):
        return None
    a, b, pa, pb = d["wob"]
    k, P = anim.per_loop(6 / d["speed"]), 0
    if top:
        P = P + 0.0021 / (_past(y - 0.035 - 0.012 * np.sin(b * x + pb - TAU * k * T), 0.02) ** 2 + 1.0e-3)
    if low:
        P = P + 0.0021 / (_past(H - 0.045 - y + 0.010 * np.sin(a * x + pa + TAU * k * T), 0.02) ** 2 + 1.0e-3)
    return P


def _along(F, s):
    """Smoothed along the way it runs, up and down: where a drop swells at the end of a strand the two are one body, with no nick at its sides. (Threads
    stay as thin as they are, and what is close to one another isn't joined.)"""
    F = np.minimum(F, 2.6).astype(np.float32)
    cv = anim.opencv()
    if cv is not None:
        return cv.GaussianBlur(F, (1, 2 * math.ceil(2.6 * s) + 1), sigmaX=0.01, sigmaY=s, borderType=cv.BORDER_REPLICATE)
    n = math.ceil(2.6 * s)
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2).astype(np.float32)
    P, out = np.pad(F, ((n, n), (0, 0)), mode="edge"), np.zeros_like(F)
    for i, q in enumerate(k / k.sum()):
        out += q * P[i:i + F.shape[0]]
    return out


def _thick(r, y, v):
    """How thick a strand is at the heights v: beyond an end as thick as at the end (round, not cut off), and with no corner where a lump comes by."""
    q = np.interp(v[:, 0], y[:, 0], r[:, 0])
    n = max(1, round(0.016 / float(y[1, 0] - y[0, 0])))
    k = np.hanning(2 * n + 3)
    return np.convolve(np.pad(q, n + 1, mode="edge"), k / k.sum(), "valid")[:, None].astype(np.float32)


def _snaps(x, y, c, r, w0, T, at, long, floor):
    """A strand that has reached the ground: it gets thinner, tears, one end springs back up and the other sinks away, and it comes down again."""
    per = anim.seconds() / max(1, round(anim.seconds() / (6.5 + 2.5 * (long % 1.0))))
    u = (T * anim.seconds() / per + at * 2.7 + 0.31 * long) % 1.0
    at_ = floor * (0.50 + 0.22 * math.sin(9 * at + 5 * long))                 # where it will tear
    tear, back = 0.32, 0.34 * floor * (0.8 + 0.3 * math.sin(7 * at))
    bend = lambda q: q * q * (3 - 2 * q)
    if u < tear:                                                              # it stands from top to bottom, and thins out: first in the middle
        q = u / tear
        far = np.abs(y - at_) / (0.10 + 0.30 * q)
        r = r * (1 - 0.30 * q) * (1 - (0.97 * bend(q) ** 1.5) * np.exp(-far ** 2))
        r = r * np.clip((r - 0.0006) / 0.0010, 0, 1)                          # (what is thinner than a pixel is gone, not dotted)
        return _off(r * r / ((x - c) ** 2 + 0.03 * r * r + 1e-7), 0.05)
    s = (u - tear) * per                                                      # seconds since then
    rest = (u - tear) / (1 - tear)
    up = math.exp(-s / 0.30)
    slow = bend(min(1.0, max(0.0, (rest - 0.12) / 0.88))) ** 1.25
    end = back + (at_ - back) * up + (floor + 0.06 - back) * slow             # the upper end: springs back, then oozes down until it is there
    end = min(end, floor + 0.06)
    r_, r = r, _thick(r, y, np.minimum(y, end))
    near = np.exp(-((np.minimum(y, end) - end) / (0.05 + 0.09 * up)) ** 2)
    fat = min(1.0, s / 0.5) * (1 - 0.6 * max(0.0, (rest - 0.85) / 0.15))
    k = 0.70 + 0.30 * rest
    q = r * k * (1 - 0.85 * up * near) + w0 * 0.75 * fat * np.exp(-((np.minimum(y, end + 0.0) - end) / (2.6 * w0)) ** 2)
    low = _past(y - end, 1.2 * w0 * (0.15 + 0.85 * fat))
    g = _off(q * q / ((x - c) ** 2 + low * low + 0.03 * q * q + 1e-7), 0.05)
    top = at_ + 0.10 * s + 0.75 * s * s                                       # the lower end sinks into the pool
    if top < floor + 0.08:
        r = r_
        r = _thick(r, y, np.maximum(y, top))
        q = r * 0.70 * np.clip((y - top) / 0.22, 0.03, 1) ** 0.6 * (1 + 0.5 * min(1.0, s))
        low = _past(top - y, 0.6 * w0)
        g = g + _off(q * q / ((x - c) ** 2 + low * low + 0.03 * q * q + 1e-7), 0.05)
    return g


def _streams(d, x, y, wide, H, T):
    """Slime that comes over the upper edge and runs down through everything, thick places sliding down along it, and stands below."""
    F = np.zeros((y.shape[0], x.shape[1]), np.float32)
    drag = F.copy()
    if "from" not in d:
        d["ends"] = [q and z for q, z in zip(d["ends"], d["reach"])]
        d["from"] = [(r[0] + r[2] * math.sin(r[3] * e + r[4]), e + r[1] * 0.5, 0.0, 1.0) + z for r, e, z in zip(d["runs"], d["ends"], d["late"]) if e]
    top = np.full((1, x.shape[1]), 0.030, np.float32)
    a, _b, pa, _pb = d["wob"]
    for x0, w0, *_q, skirt in d["runs"]:
        top += skirt * np.exp(-((x - x0) / (0.05 + w0)) ** 2)
    top = top + 0.006 * np.sin(a * x + pa + TAU * anim.per_loop(6) * T)
    ease = lambda v: (lambda q: q * q * (3 - 2 * q))(np.clip(v, 0, 1))
    floor = H - d["pool"] if d["pools"][1] else H + 0.1
    fade = ease((y - top + 0.080) / 0.115) if d["pools"][0] else 1.0          # a strand comes out of what stands above, and sinks into what stands below: it is no ridge right through it
    fade = fade * (1 - ease((y - floor + 0.022) / 0.042)) if d["pools"][1] else fade
    for (x0, w0, sway, f, ph, at, long, skirt), end in zip(d["runs"], d["ends"]):
        c = x0 + sway * np.sin(f * y + ph) + 0.004 * math.sin(TAU * (anim.per_loop(6) * T + at))
        q = (y / long - anim.per_loop(long * 11 / d["speed"]) * T + at) % 1.0              # a thick place: round below, drawn out above
        bead = (0.5 - 0.5 * np.cos(math.pi * np.where(q < 0.66, q / 0.66, (1 - q) / 0.34))) ** 1.4
        r = w0 * (0.36 + 0.95 * bead)
        if end:                                                               # it hangs, with a thick round end
            low = _past(y - end, 1.6 * w0)
            c = x0 + sway * np.sin(f * (y - low) + ph)
            r = _thick(r, y, np.minimum(y, end))
            r = r * 0.75 + w0 * 0.75 * np.exp(-((np.minimum(y, end) - end) / (2.4 * w0)) ** 2)
            g = _off(r * r / ((x - c) ** 2 + low * low + 0.03 * r * r), 0.05)
        elif anim.t() is None:
            g = _off(r * r / ((x - c) ** 2 + 0.03 * r * r), 0.05)
        else:
            g = _snaps(x, y, c, r, w0, T, at, long, floor)
        g = g * fade
        F += g
        drag += np.minimum(g, 1.0) * 0.7
    if d["pools"][0]:
        F += 0.0021 / (_past(y - top, 0.02) ** 2 + 1.0e-3)
    G, more, _ = _drops(d, x, y, wide, H, T)                                  # drops let go of the ends that hang, and all of it stands below
    return (F + G).astype(np.float32), drag + more, np.zeros_like(F)


def _far_from(d, w, h):
    """How deep inside the letters every place lies (below 0: how far outside), in lengths of the short side."""
    if params.get().fx_bare == "logo":                                        # (there are none)
        return np.full((h, w), -1.0, np.float32)
    key = (id(d), w, h)
    if key not in _KEPT:
        from .export import render
        from .geoart92 import _far, _soft
        doc = Doc(d["W"], d["H"], "#000000")
        doc.add("x", Shape(_to_path(d["U"]), fill="#FFFFFF", evenodd=True))      # (holes are holes, whichever way round they were drawn)
        M = np.asarray(render(doc, max(w, h), supersample=2).convert("L").resize((w, h))).astype(np.float32) / 255
        on = M > 0.5
        try:
            import cv2
            o, i = (cv2.distanceTransform(q.astype(np.uint8), cv2.DIST_L2, 5) for q in (~on, on))
        except ImportError:
            o, i = _far(on), _far(~on)
        D = np.where(on, i - 0.5, 0.5 - o) + (M - 0.5) * 0.5
        D = _soft(D, 1).astype(np.float32) / min(w, h)
        thick = float(np.percentile(D[D > 0], 80)) if (D > 0).any() else 0.0
        _KEPT[key] = D + d["fat"] * min(1.0, max(0.1, (0.020 - thick) / 0.008))         # (thin letters a little bolder all round: they would drown)
    return _KEPT[key]


def _far_now(d, w, h):
    """The same while the word is turned in a video: only the letters turn."""
    D, cv = _far_from(d, w, h), anim.opencv()
    if not d.get("stands") or cv is None:
        return D
    from . import sway
    S = np.diag([w / d["W"], h / d["H"], 1.0])
    return cv.warpPerspective(D, S @ sway.moved(d["stands"], d["W"], d["H"]) @ np.linalg.inv(S), (w, h), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)


def _shift(d, x, y):
    """How far a place on the letters has gone from where it was, both in lengths of the short side."""
    if not d.get("stands"):
        return 0.0, 0.0
    from . import sway
    m = min(d["W"], d["H"])
    a, b = sway.spot(d["stands"], x * m, y * m, d["W"], d["H"])
    return a / m - x, b / m - y


def _show(d, w, h):
    """The liquid of this moment on w x h places: (how much of a place it covers, its light 0..1, how much of it is the letters', how near it is, the
    shadow it throws). It is worked out a little beyond the page: what is just outside throws its shadow in, too."""
    if d["mode"] == "pour":
        from . import pour
        return pour.show(d, w, h)
    m = min(w, h)
    dy, dx = round(0.018 * m), round(-0.012 * m * d["sun"])
    e = abs(dx)
    got = _whole(d, w, h, dy, e)
    sh = np.roll(got[0], (dy, dx), (0, 1))[dy:, e:e + w]
    if "thick" in d:
        d["thick"] = d["thick"][dy:, e:e + w]
    return tuple(q[dy:, e:e + w] for q in got) + (sh,)


def _whole(d, w, h, over, side):
    """The liquid on the page, on so many rows above it and on so many columns at its sides."""
    t = anim.t()
    T, m, wide = t or 0.0, min(w, h), w / min(w, h)
    D = np.pad(_far_now(d, w, h), ((over, 0), (side, side)), mode="edge")
    x = (np.arange(-side, w + side, dtype=np.float32)[None] + 0.5) / m
    y = (np.arange(-over, h, dtype=np.float32)[:, None] + 0.5) / m
    H = h / m
    w, h = w + 2 * side, h + over
    k = anim.per_loop(d["slow"] / d["speed"])
    if d["mode"] != "lava":
        F, drag, mine = (_drops if d["mode"] == "drip" else _streams)(d, x, H - y if d["up"] else y, wide, H, T)
        drag = -drag if d["up"] else drag
        F = _along(F, 0.0135 * m)
        if d["balls"]:
            F, drag, mine = _round_it(d, x, y, F, drag, mine, T)
        return _surface(d, x, y, w, h, m, H, D, F, drag, mine, T)
    # ---- the wax: a pool below, one above, lumps that go from one to the other and back
    fall = lambda z: 0.0021 / (z * z + 1.0e-3)
    a, b, pa, pb = d["wob"]
    F = np.zeros((1, 1), np.float32)
    if d["pools"][1]:
        F = F + fall(H + 0.022 - y + 0.012 * np.sin(a * x + pa + TAU * k * T))
    if d["pools"][0]:
        F = F + fall(y + 0.022 + 0.012 * np.sin(b * x + pb - TAU * k * T))
    F = np.broadcast_to(F, (h, w)).astype(np.float32).copy()
    drag = np.zeros((h, w), np.float32)
    for lx, r, p, far, side, q, long in d["lumps"]:
        u = TAU * (k * T + p)
        cy, cx = H / 2 + far * H * math.sin(u), lx + side * math.sin(TAU * (k * T + q))
        if cy < -3.2 * r or cy > H + 3.2 * r:
            continue
        go = math.cos(u)
        s = 1 + 0.22 * long * go * go                                         # it is drawn out while it travels
        g = r * r / ((x - cx) ** 2 * s + (y - cy) ** 2 / s + 1e-4)
        g = _off(g, 0.06)                                   # (it ends somewhere: far lumps don't add up)
        F += g
        drag += np.minimum(g, 1.2) * go
    if d["balls"]:
        F, drag, _ = _round_it(d, x, y, F, drag, None, T)
    return _surface(d, x, y, w, h, m, H, D, F, drag, None, T)


def _round_it(d, x, y, F, drag, mine, T):
    """The blobs that go round the word join the rest of the liquid."""
    from . import pour
    P = np.zeros_like(F)
    for bx, by, r, ux, uy, long in pour.where(d, T):
        along, across = (x - bx) * ux + (y - by) * uy, (y - by) * ux - (x - bx) * uy
        g = _off(r * r / (along ** 2 / long + across ** 2 * long + 1e-4), 0.06)
        P += g
        drag = drag + np.minimum(g, 1.2) * uy * 0.8
    return F + P, drag, None if mine is None else mine * F / np.maximum(F + P, 1e-3)


def _surface(d, x, y, w, h, m, H, D, F, drag, mine, T):
    """Letters and wax as one liquid with its light. mine: how much of the wax at each place is of the letters' own stuff."""
    t = anim.t()
    if params.get().fx_bare == "balls":                                       # the letters alone
        F, drag = F * 0, drag * 0
    # ---- the letters give a little, as something soft does: they are drawn along where the wax goes through them
    sway = 0.0035 * np.sin(9 * x + 5 * y + TAU * anim.per_loop(5) * T) if t is not None else 0 * x * y
    dy = np.clip(drag, -1.4, 1.4) * 0.011 + sway
    j = np.clip(np.arange(h)[:, None] - dy * m, 0, h - 1.001)
    j0 = j.astype(np.int32)
    f = (j - j0).astype(np.float32)
    i = np.arange(w)[None]
    D = D[j0, i] * (1 - f) + D[j0 + 1, i] * f
    G = np.exp(np.clip(D / d["near"], -9, 1.6)).astype(np.float32)            # 1 at their edge, and quickly less outside
    A = F + G                                                                 # one liquid
    # ---- its shape: lumps are domes, letters are ridges, also inside a lump
    if d["mode"] == "slime" and d["pools"][1]:                                # what the letters let fall into the pool is gone
        q = np.clip((y - H + d["pool"] - 0.004) / 0.02, 0, 1)
        D, G = D - 0.08 * q, G * (1 - q)
        A = F + G
    dome = np.sqrt(np.clip(1 - 1 / np.maximum(F + 0.25 * G, 1), 0, 1))
    ridge = 1 - np.exp(-np.clip(D + d["near"] * 0.25, 0, None) / (d["near"] * 0.95))
    all_ = np.sqrt(np.clip(1 - 1 / np.maximum(A, 1), 0, 1))
    Z = clay_soft(((0.036 if d["mode"] == "slime" else 0.085) * dome + 0.016 * all_) * d["high"], (0.0065 if d["mode"] == "slime" else 0.0025) * m) + 0.030 * ridge
    if d["mode"] in ("slime", "drip"):                                        # one skin over the outline of all of it: what runs together leaves no ridge or crease inside
        full = lambda V: np.clip((V - 1) / (np.hypot(*np.gradient(V)) + 1e-6) + 0.5, 0, 1).astype(np.float32)
        Z = _skin(full(F), m) * 1.05 * d["high"] + _skin(full(A), m) * 0.25 * d["high"] + 0.030 * ridge * (1 - 0.75 * np.clip((F - 0.8) / 0.6, 0, 1))
    if m > 400:
        Z = clay_soft(Z)
    gy, gx = np.gradient(Z)
    nx, ny = -gx * m, -gy * m
    n = 1 / np.sqrt(nx * nx + ny * ny + 1)
    nx, ny = nx * n, ny * n
    sx, sy, sz = 0.50 * d["sun"], -0.62, 0.60
    lit = np.clip(nx * sx + ny * sy + n * sz, 0, 1)
    hx, hy, hz = sx * 0.56, sy * 0.56, 0.895
    q = math.sqrt(hx * hx + hy * hy + hz * hz)
    glint = np.clip((nx * hx + ny * hy + n * hz) / q, 0, 1)
    warm = 0.10 * (y / H - 0.5)                                               # the lamp is below
    b = d["shine"]

    def light(how):
        if how == "chrome":
            e = 0.5 + 0.5 * np.sin(5.2 * ny + 2.2 * nx + 1.2)
            return 0.10 + 0.62 * e * (0.45 + 0.55 * lit) + 0.9 * b * np.clip((glint - 0.955) / 0.035, 0, 1)
        if how == "glow":
            return 0.34 + 0.42 * (1 - n) + 0.24 * lit + 0.7 * b * np.clip((glint - 0.97) / 0.025, 0, 1)
        if how in ("gloss", "clear"):
            return (0.10 if how == "gloss" else 0.26) + 0.60 * lit + 0.95 * b * np.clip((glint - 0.962) / 0.028, 0, 1) + 0.10 * (1 - n)
        return 0.15 + 0.62 * lit + 0.30 * b * np.clip((glint - 0.90) / 0.09, 0, 1) ** 2
    L = light(d["finish"])
    if d["mode"] in ("slime", "drip"):                                        # (its undersides are not that dark)
        L = L + 0.13 * np.clip(1 - L / 0.5, 0, 1)
    slope = np.hypot(*np.gradient(A)) + 1e-6
    cover = np.clip((A - 1) / slope + 0.5, 0, 1)
    own = np.clip((D + d["near"] * 0.55) / (d["near"] * 0.9), 0, 1)           # the letters' colour, and the wax in them where it goes through
    own = own * (1 - d["soak"] * np.clip((F - 0.55) / 0.9, 0, 1))
    if mine is not None:
        own = np.maximum(own, mine * np.clip((F - 0.1) / 0.5, 0, 1)) if d["mode"] == "drip" else own
    if d["skin"] != d["finish"]:                                              # the letters are of another stuff
        L = L * (1 - own) + light(d["skin"]) * own
    if "clear" in (d["finish"], d["skin"]):                                   # how much of what lies behind is seen: least at the rims and where it glints
        rim = np.clip(1.15 - n, 0, 1) ** 0.8
        see = 0.30 + 0.62 * rim + 0.9 * np.clip((glint - 0.955) / 0.03, 0, 1)
        d["thick"] = np.clip(np.where(own > 0.5, see if d["skin"] == "clear" else 1.0, see if d["finish"] == "clear" else 1.0), 0, 1).astype(np.float32)
    return cover.astype(np.float32), np.clip(L + warm, 0, 1).astype(np.float32), own.astype(np.float32), A


def _skin(cover, m):
    """How high a skin of liquid stands over a shape: round at its rim, flat over wide places."""
    from .pour import _blur
    Z = np.zeros_like(cover)
    for s, a in ((0.005, 0.6), (0.012, 1.0), (0.026, 1.1)):
        Z += a * s * np.clip(2 * _blur(cover, s * m) - 1, 0, None)
    return _blur(np.sqrt(Z * 0.034 + 1e-7) * cover, max(0.6, 0.0042 * m))


def clay_soft(Z, far=1.1):
    try:
        import cv2
        return cv2.GaussianBlur(Z.astype(np.float32), (0, 0), max(0.3, far))
    except ImportError:
        return Z


def _between(a, b):
    """The colour half way round the wheel between two, as full as they are."""
    import colorsys
    (h, s, v), (i, t, w) = (colorsys.rgb_to_hsv(*(float(q) for q in _rgb(c))) for c in (a, b))
    k = (i - h + 0.5) % 1.0 - 0.5
    return _hsv(h + k / 2, max(0.75, (s + t) / 2) if min(s, t) > 0.3 else (s + t) / 2, max(v, w))


def _sky(d):
    """The colours of a page without a pattern, from top to bottom."""
    return [mix(d["dark"], d["rest"][0], 0.55), d["rest"][0], d["rest"][1], d["rest"][2]]


def _ramp(d, c):
    return [mix(mix(c, d["dark"], 0.72), "#1A0626", 0.25), mix(c, d["dark"], 0.36), c, mix(c, d["hot"], 0.45), d["hot"]]


def _tone(ramp, L):
    P = np.array([_rgb(c) for c in ramp], np.float32)
    v = np.clip(L, 0, 1) * (len(ramp) - 1)
    i = np.minimum(v.astype(np.int32), len(ramp) - 2)
    f = (v - i)[..., None]
    return P[i] * (1 - f) + P[i + 1] * f


def _behind(d, w, h):
    """What runs behind it, 0..1, w x h x 3."""
    from PIL import Image
    t = anim.t()
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    if not d["field"]:
        c = _tone(_sky(d), np.broadcast_to(y, (h, w)))
        return c
    from .geoart76 import _gone
    from .geoart98 import N, _paint
    from .geoart99 import _ring

    class Bare:
        W, H, m, kind, kinds = d["W"], d["H"], min(d["W"], d["H"]), "glass", ["glass"] * 64
    cl = [mix(c, d["dark"], 1 - d["dim"]) for c in d["rest"]]
    k = min(1.0, 540 / min(w, h))
    im = _paint(("lava logo", d["seed"]), d["field"][0], _ring(cl), cl[0], [], Bare, 0.0 if t is None else _gone(t, anim.seconds()) / N, max(1, round(w * k)), max(1, round(h * k)))
    return np.asarray(im.convert("RGB").resize((w, h), Image.BICUBIC)).astype(np.float32) / 255


def _smooth(d, w, h):
    if d["mode"] == "pour":
        from . import pour
        return pour.smooth(d, w, h)
    cover, L, own, A, sh = _show(d, w, h)
    d["now"] = cover, L, own, A
    back = _behind(d, w, h)
    if d["mode"] in ("slime", "drip"):
        from .pour import _blur
        sh = _blur(sh, 0.0075 * min(w, h)) * 0.9
    back = back * (1 - min(1.0, 0.55 * d["shade"]) * sh[..., None])
    back = back * (1 - min(0.9, 0.42 * d["shade"]) * (np.clip((A - 0.30) / 0.70, 0, 1) * (1 - cover)))[..., None]            # and deeper all round it: it stands out from any colour
    glow = np.clip((A - 0.45) / 0.55, 0, 1) ** 2 * (1 - cover)                # it lights what is near it
    back = back + (_rgb(d["b"]) - back) * (glow * (0.40 if d["finish"] == "glow" else 0.0))[..., None]
    o = np.clip(own, 0, 1)[..., None]                                         # where the two run into one another they go through a full colour between them, not through grey
    c = np.where(o < 0.5, _tone(_ramp(d, d["b"]), L) * (1 - 2 * o) + _tone(_ramp(d, _between(d["a"], d["b"])), L) * 2 * o,
                 _tone(_ramp(d, _between(d["a"], d["b"])), L) * (2 - 2 * o) + _tone(_ramp(d, d["a"]), L * 1.06 + 0.02) * (2 * o - 1))
    k = cover[..., None]
    if "thick" in d:
        k = k * d["thick"][..., None]
    if d.get("apart"):                                                        # an effect on one of the two: each keeps its own colour right up to the other
        d["front"] = np.clip(back * (1 - k) + _tone(_ramp(d, d["a"]), L * 1.06 + 0.02) * k, 0, 1) * 255
        c = _tone(_ramp(d, d["b"]), L)
    return np.clip(back * (1 - k) + c * k, 0, 1) * 255


def _dots(d, cols, rows):
    """In dithered pixels: (numbers, colours)."""
    from .geoart99 import _set
    cover, L, own, A, sh = _show(d, cols, rows)
    d["now"] = cover, L, own, A
    th = clay.screen(rows, cols)
    on, sh = cover > 0.5, sh > 0.5
    cl = list(dict.fromkeys([mix(c, d["dark"], 1 - d["dim"]) for c in d["rest"]] + [d["dark"]])) if d["field"] else _sky(d)
    I = _set((_behind(d, cols, rows) * 255).astype(np.uint8), cl).astype(int)
    n = len(cl)
    cl = cl + [mix(c, "#000000", 0.5) for c in cl]
    if d["shade"] > 0.25:
        I = np.where(sh & ~on, I + n, I)
    turned = np.roll(th, (3, 5), (0, 1))                                      # (another part of the screen: two dithers in step would hide one another)
    mid = _between(d["a"], d["b"])
    if "thick" in d:
        on = on & (d["thick"] > np.roll(th, (1, 2), (0, 1)) * 0.98)
    J, whose = I, own
    if d.get("apart"):                                                        # each in its own colour all over (see _smooth)
        own = np.zeros_like(own)
    low = own < 0.5                                                           # from one colour to the other by way of a full one between them
    for c, at in ((d["b"], on & low & (2 * own <= turned)), (mid, on & (low & (2 * own > turned) | ~low & (2 * own - 1 <= turned))), (d["a"], on & ~low & (2 * own - 1 > turned))):
        R = _ramp(d, c)
        z = np.clip(np.floor(L * (len(R) - 1) + th * 0.998), 0, len(R) - 1).astype(int)
        I = np.where(at, z + len(cl), I)
        J = np.where(on, z + len(cl), J)                                      # (the letters' colour comes last)
        cl = cl + R
    if d.get("apart"):
        rgb = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cl], np.uint8)
        d["front"] = rgb[J]
        if d.get("swap"):
            I, d["front"] = np.where(whose > 0.03, J, I), rgb[I]
    return I, cl


def _logo_in(key, mode, rng, W, H):
    state = (key, rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        _KEPT.clear()
        _KEPT.update(d=_make(rng, W, H, mode), after=rng.getstate(), key=state)
    d = _KEPT["d"]
    d["stands"] = anim.TILT.get()
    rng.setstate(_KEPT["after"])
    doc, m, t = Doc(W, H, d["dark"]), min(W, H), anim.t()
    live = t is not None or anim.QUICK.get()
    if "deep" not in d:
        d["deep"] = d.get("pool")
    if d["deep"] and t is not None and not d["up"]:                           # the longest drips of the letters end above what stands below, or they would seem stuck to it for ever
        from .metalfin import bounds
        from .overprint import SC
        d["pool"] = min(d["deep"], max(0.024, (H - bounds(d["U"])[3] / SC) / m - 0.044))
    else:
        d["pool"] = d["deep"]
    fx = press.plan(state[1], True) if press.wanted() else None
    d["apart"] = bool(fx) and fx["logo"] != fx["balls"][0]
    d["swap"] = d["apart"] and not live and fx["logo"] == "none"              # (a still is drawn with the letters as they are, and the liquid is put on)
    pool, apart, drawn = d["pool"], d["apart"], None
    if d["look"] == "dither":
        px = d["px"]
        I, cl = _dots(d, math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6))
        drawn = (*d["now"], d.get("front"))                                   # (what is drawn later must not move it)
        if live:
            clay.show(doc, I, cl, px)
        else:
            _pixels(doc, "Pixels", I + 1, px, [None] + cl, W, H)
    elif live:
        z = m * 1e-4 * (1 + (t or 0.0))
        doc.add("Lava", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=d["dark"]))

        def paint(w, h):
            from PIL import Image
            k = min(1.0, 900 / min(w, h))
            tok = anim._T.set(t)
            d.update(pool=pool, apart=apart, swap=False)
            try:
                im = Image.fromarray(_smooth(d, round(w * k), round(h * k)).astype(np.uint8))
            finally:
                anim._T.reset(tok)
            return im if im.size == (w, h) else im.resize((w, h), Image.BICUBIC)
        doc.paint = paint
    else:
        k = 760 / m
        a = _smooth(d, round(W * k), round(H * k))
        if d["swap"]:
            a, d["front"] = np.where(d["now"][2][..., None] > 0.03, d["front"], a), a
        doc.background = _shapes(doc, a, W, H, 44 if mode == "pour" else 30)
    from . import bolts

    def drops():
        """The larger lumps of what flows, as balls."""
        cv = anim.opencv()
        if cv is None or "now" not in d:
            return []
        cover, _l, own, _a = d["now"]
        M = ((cover > 0.5) & ~(own > 0.5)).astype(np.uint8)
        k = H / M.shape[0]
        n, _i, S, C = cv.connectedComponentsWithStats(M)
        got = [(C[i][0] * k, C[i][1] * k, math.sqrt(S[i][4] / math.pi) * k) for i in range(1, n) if math.sqrt(S[i][4] / math.pi) * k > 0.022 * m and max(S[i][2], S[i][3]) < 0.6 * min(M.shape)]
        return [(*q, i) for i, q in enumerate(sorted(got, key=lambda q: -q[2])[:9])]

    def lettering(w, h):
        if "now" not in d:
            return np.zeros((h, w), np.float32)
        cover, _l, own, _a = d["now"]
        return np.asarray(Image_.fromarray((((cover > 0.5) & (own > 0.5)) * 255).astype(np.uint8)).resize((w, h))) / 255
    from PIL import Image as Image_
    bolts.tell(W, H, drops, lettering)
    if press.wanted():
        def part(mine):
            def got(w, h):
                cover, _l, own, _a = drawn[:4] if drawn else d["now"]
                return ((cover > 0.5) & ((own > 0.5) == mine)).astype(np.float32)
            return got

        def meet(w, h):
            """(what is covered, how much of it is the letters', the picture with the letters' colour all over)"""
            return (drawn[0], drawn[2], drawn[4]) if drawn else (d["now"][0], d["now"][2], d["front"])
        press.over(doc, fx, part(True), (), part(False), meet if d["apart"] else None)
    word = d["word"].title()
    how = {"wax": "Molten Wax", "gloss": "Glossy Liquid", "chrome": "Liquid Metal", "glow": "Glowing Lava", "clear": "Clear Jelly"}[d["finish"]]
    grain = "Dithered Pixel" if d["look"] == "dither" else "Smooth 3D"
    does, thing = {"lava": ("Melting Into Lava", "Flowing Blobs"), "drip": ({"down": "Dripping Drops", "up": "Dripping Upwards", "out": "Bursting Into Drops"}[d.get("to", "down")], "Falling Drops" if d.get("to") == "down" else "Floating Drops"),
                   "slime": ("With Slime Running Through", "Oozing Drips"), "pour": ("Dripping Thick Like Honey", "Falling Drops And Splashes")}[mode]
    title = f"{word} Grindcore Lettering {does}, {how}, {d['nm']} Colors, {grain} Death Metal Typography With {thing}"
    inf = _out(key, f"{word} {dict(lava='Lava', drip='Dripping', slime='Slime', pour='Honey Drip')[mode]} Metal Lettering", title, [f"{word} Liquid Metal Lettering", "Melting Grindcore Lettering", dict(lava="Lava Death Metal", drip="Dripping Death Metal", slime="Slime Death Metal", pour="Thick Drip Death Metal")[mode]],
               f"The word {word} in thorny lettering, part of the liquid that flows through it.",
               ["metal", "death metal", "grindcore", {"lava": "lava", "drip": "dripping", "slime": "slime", "pour": "dripping"}[mode], "liquid", "melting", "lava lamp", "blobs", "psychedelic", "trippy", "lettering", "typography", "fluid", "dither" if d["look"] == "dither" else "3d", d["nm"].lower()], [d["a"], d["b"], d["rest"][0]], d["dark"])
    inf["own_page"] = True
    return doc, inf



def _liquid(key, mode):
    def make(rng, W, H, pal=None):
        return _logo_in(key, mode, rng, W, H)
    make.__name__ = key
    return make


METAL = {"grind_lava": "Grindcore melted into lava", "grind_drip": "Grindcore that drips", "grind_slime": "Slime running through grindcore", "grind_pour": "Grindcore that drips, thick like honey"}
METALS = {"grind_lava": _liquid("grind_lava", "lava"), "grind_drip": _liquid("grind_drip", "drip"), "grind_slime": _liquid("grind_slime", "slime"), "grind_pour": _liquid("grind_pour", "pour")}
