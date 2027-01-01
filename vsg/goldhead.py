"""The reference head (vsg/sculpt.py), cast in metal, for the bling lettering: with iced or dark glasses or without, a crown, a beanie or a bandana, a heavy chain.
It stands behind the word. In a picture it is made of flat shapes; in a video it is worked out for every frame, and turns with the word (bling3d.py)."""
import copy
import math

import numpy as np

from . import sculpt as S
from .core import mix
from .ugkit import Ras, ramp

F32 = np.float32
WHERE = {"auto": "Random", "middle": "One, over the word", "two": "Two, back to back", "crew": "A crew of three", "side": "One, beside the word"}
MADE = {"auto": "Random", "same": "The metal of the letters", "gold": "Gold", "silver": "Silver", "rose": "Rose gold", "black": "Black steel", "stones": "Covered in stones", "trim": "Metal, with hair and beard of stones"}
GLASSES = {"auto": "Random", "off": "No glasses", "dark": "Dark, metal frame", "iced": "Dark, frame set with stones", "tint": "Colored lenses", "clear": "Frame only"}
WORN = {"auto": "Random", "none": "Nothing", "crown": "Crown", "beanie": "Beanie", "bandana": "Bandana"}
CHAIN = {"auto": "Random", "none": "None", "plain": "Heavy chain", "iced": "Chain set with stones"}
GROWN = {"auto": "Random", "none": "None", "buzz": "Buzz cut", "hair": "Hair", "beard": "Beard", "both": "Hair and beard"}
VIEW = {"auto": "Random", "quarter": "Three quarters", "front": "From the front", "side": "From the side"}
TURN = {"quarter": 0.52, "front": 0.0, "side": 1.42}
OPTIONS = [("bh_where", "Head: where", WHERE), ("bh_view", "Head: seen", VIEW), ("bh_made", "Head: made of", MADE), ("bh_glasses", "Glasses", GLASSES), ("bh_worn", "On the head", WORN), ("bh_chain", "Round the neck", CHAIN), ("bh_grown", "Hair and beard", GROWN),
           ("bh_shape", "Which head", {"auto": "Random", **S.HEADS})]
SKIN, HAIR, FRAME, BEARD, WEAR, NECK, LENS, GEM = range(8)


# ---------------------------------------------------------------- what it wears
def _crown(p):
    a = np.arctan2(p[:, 0] / 0.50, (p[:, 2] + 0.10) / 0.63)
    k = np.sqrt((p[:, 0] / 0.50) ** 2 + ((p[:, 2] + 0.10) / 0.63) ** 2) + 1e-6
    wide = 0.985 + 0.20 * np.clip(p[:, 1] - 0.42, 0, 0.6)
    d = np.abs(k - wide) * 0.50
    tip = np.abs(((a / math.tau * 9) % 1.0) * 2 - 1)                          # nine points
    top = 0.60 + 0.235 * tip ** 1.3
    y = p[:, 1] + 0.16 * (p[:, 2] + 0.10) * -0.35                             # it sits a little lower at the back
    band = np.maximum(d - 0.022, np.maximum(0.44 - y, (y - top) * 0.62))
    rim = np.maximum(d - 0.036, np.minimum(np.abs(y - 0.462), np.abs(y - 0.575)) - 0.019)
    return S.smin(band, rim, 0.008), a, y, d, tip


def _crown_gems(p, got):
    """A stone on every point and a row of them round the band."""
    _c, a, y, d, _t = got
    across = lambda n, off: (((a / math.tau * n + off) % 1.0) - 0.5) * math.tau / n * 0.55
    row = np.sqrt(across(27, 0.0) ** 2 + (y - 0.518) ** 2 + np.maximum(d - 0.012, 0) ** 2) - 0.030
    ball = np.sqrt(across(9, 0.5) ** 2 + (y - 0.850) ** 2 + d ** 2) - 0.036
    return np.minimum(row, ball)


def _beanie(p, skin):
    y = p[:, 1] - 0.14 * np.clip(p[:, 2], -0.6, 0.5)
    a = np.arctan2(p[:, 0], p[:, 2] + 0.1)
    rib = 0.0055 * np.sin(a * 62)
    dome = S.smax(skin - 0.052 - 0.030 * np.clip((p[:, 1] - 0.5) / 0.3, 0, 1) + rib * 0.7, 0.30 - y, 0.02)
    cuff = S.smax(skin - 0.088 + rib, np.abs(y - 0.355) - 0.085, 0.035)
    return np.minimum(dome, cuff)


def _bandana(p, skin):
    y = p[:, 1] - 0.20 * np.clip(p[:, 2], -0.6, 0.5)
    fold = 0.006 * np.sin(y * 70 + 3 * np.sin(p[:, 0] * 6 + p[:, 2] * 4)) * np.clip((0.44 - y) / 0.1, 0, 1)
    d = S.smax(skin - 0.028 + fold, 0.27 - y, 0.016)
    knot = S.ell(p, (0, 0.13, -0.80), (0.085, 0.065, 0.075))
    for s in (-1, 1):
        knot = S.smin(knot, S.cone(p, (0.02 * s, 0.11, -0.82), (0.17 * s, -0.20, -0.90), 0.030, 0.055), 0.03)
    return np.minimum(d, knot)


_LAID = {}


def _laid(shape):
    """The links of a chain that lies round the neck and on the chest: (where each one is, along it, across it, away from the skin), and which is nearest at every angle."""
    if shape not in _LAID:
        skin = lambda q: S.reference_head(q.astype(F32), shape)
        a = np.linspace(-math.pi, math.pi, 721)[:-1]
        front = np.clip(np.cos(a), 0, 1) ** 1.3
        q = np.stack([(0.52 - 0.06 * front) * np.sin(a), -0.80 - 0.42 * front + 0.10 * np.clip(-np.cos(a), 0, 1), -0.21 + 0.66 * np.cos(a)], 1)

        def normal(q):
            n = np.stack([skin(q + np.eye(3)[k] * 0.02) - skin(q - np.eye(3)[k] * 0.02) for k in range(3)], 1)
            return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
        for _ in range(14):                                                   # laid down onto the skin
            q = q - (skin(q) - 0.030)[:, None] * normal(q) * 0.8
            q = q * 0.5 + (np.roll(q, 1, 0) + np.roll(q, -1, 0)) * 0.25       # and it hangs without kinks
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))])
        n = 2 * round(far[-1] / 0.066 / 2)
        at = np.stack([np.interp(np.arange(n) * far[-1] / n, far, np.append(q[:, k], q[0, k])) for k in range(3)], 1)
        t = np.roll(at, -1, 0) - np.roll(at, 1, 0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        out = normal(at)
        out -= (out * t).sum(1, keepdims=True) * t
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        side = np.cross(out, t)
        c, z = math.cos(0.62), math.sin(0.62)                                 # each one lies turned a little on its side
        out, side = out * c + side * z, side * c - out * z
        way = np.arctan2(at[:, 0], at[:, 2] + 0.21)
        b = (np.arange(720) + 0.5) / 720 * math.tau - math.pi
        near = np.abs((b[:, None] - way[None] + math.pi) % math.tau - math.pi).argmin(1)
        _LAID[shape] = at.astype(F32), t.astype(F32), side.astype(F32), out.astype(F32), near
    return _LAID[shape]


def _links(p, shape):
    """A curb chain."""
    at, t, side, out, near = _laid(shape)
    k = near[np.clip(((np.arctan2(p[:, 0], p[:, 2] + 0.21) + math.pi) / math.tau * 720).astype(int), 0, 719)]
    d = np.full(len(p), 9.0, F32)
    for i in (-1, 0, 1):
        j = (k + i) % len(at)
        x, y, z = (p[:, a] - at[j, a] for a in (0, 1, 2))
        u, v, w = (x * m[j, 0] + y * m[j, 1] + z * m[j, 2] for m in (t, side, out))
        ring = np.abs(np.hypot(np.maximum(np.abs(u) - 0.016, 0), v) - 0.037)
        d = np.minimum(d, np.hypot(ring, w) - 0.0165)
    return d * 0.8


def _lens(p):
    ax, y = np.abs(p[..., 0]), p[..., 1] + 0.004
    u, v = np.abs(ax - 0.212 - 0.045 * (y - 0.03)), y - 0.034 + 0.10 * (ax - 0.212) ** 2
    a, b = u - (0.139 + 0.10 * v) + 0.060, np.abs(v) - 0.121 + 0.060
    q = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - 0.060
    return (q < -0.004) & (p[..., 2] > 0.35)


class Body(S.Block):
    """The block a video looks the solid up in, wide and low enough for shoulders and arms; further down it goes on as it is there."""
    LO, HI, CELL = S.V(-1.42, -3.45, -1.2), S.V(1.42, 1.30, 1.2), 0.027

    def __call__(self, p):
        p = p.copy()
        p[:, 1] = np.maximum(p[:, 1], F32(-3.40))
        return super().__call__(p)


class Bust:
    """One or two heads. c: what was chosen; mt, st: the colours of the letters' metal and stones (dark to light); own: its lucky number."""

    def __init__(o, c, mt, metals, st, cloth, own):
        o.c, o.own = c, own % 997
        grown, worn = c["bh_grown"], c["bh_worn"]
        if worn != "none":                                                    # nothing of the hair under a hat
            grown = {"hair": "none", "both": "beard", "buzz": "none"}.get(grown, grown)
        if worn == "crown" and c["bh_grown"] in ("buzz", "hair", "both"):
            grown = {"buzz": "buzz", "hair": "buzz", "both": "both"}[c["bh_grown"]]
        o.grown, o.worn, o.glasses, o.chain = grown, worn, c["bh_glasses"], c["bh_chain"]
        cast = lambda m: [m[6], m[5], m[4], m[3], m[2], m[0], m[0], m[2], m[4], m[6], m[3], m[1]]       # as gold looks: light, a dark horizon, light again
        skin = mt if c["bh_made"] in ("same", "stones", "trim") else metals[c["bh_made"]]
        deep = [mix(q, "#000000", 0.42) for q in skin]
        stones = [st[0], *st]
        soft = [mix(cloth, "#000000", 0.80), mix(cloth, "#000000", 0.55), mix(cloth, "#000000", 0.25), cloth, mix(cloth, "#FFFFFF", 0.22)]
        frame = metals["black"] if c["bh_glasses"] == "tint" else mt
        o.look_ = {SKIN: ("stones", stones, 0.021) if c["bh_made"] == "stones" else ("metal", cast(skin)), **{k: ("stones", stones, 0.019) if c["bh_made"] == "trim" else ("hair", deep[:5]) for k in (HAIR, BEARD)},
                   FRAME: ("stones", stones, 0.017) if o.glasses == "iced" else ("metal", cast(frame)), WEAR: ("metal", cast(mt)) if worn == "crown" else ("cloth", soft),
                   NECK: ("stones", stones, 0.019) if o.chain == "iced" else ("metal", cast(mt)), GEM: ("stones", stones, 0.030),
                   LENS: ("lens", [mix(st[2], "#000000", 0.25), st[3], mix(st[3], "#FFFFFF", 0.45), "#FFFFFF"] if o.glasses == "tint" else ["#030305", "#0B0B12", "#23242F", "#8A8D9C"])}
        o.line = mix(skin[0], "#000000", 0.72)
        o.kinds = [SKIN] + [HAIR] * (grown in ("buzz", "hair", "both")) + [BEARD] * (grown in ("beard", "both")) + [FRAME] * (o.glasses != "off") + [WEAR] * (worn != "none") + [GEM] * (worn == "crown") + [NECK] * (o.chain != "none")
        o.names = np.array(o.kinds)
        o.key = ("bust", c["bh_shape"], grown, worn, o.glasses in ("clear",), o.glasses != "off", o.chain != "none")

        o.beside = None                                                       # in a crew the two at the sides are of another metal
        if c["bh_where"] == "crew" and c["bh_made"] in ("same", "trim"):
            o.beside = Bust(dict(c, bh_where="middle"), metals["gold" if sum(int(mt[3][i:i + 2], 16) * k for i, k in ((1, 1), (5, -1))) < 60 else "silver"], metals, st, cloth, own)

    def looks(o, i, many):
        """The colours of the head number i of so many."""
        if o.beside is None or i == many - 1:
            return o.look_
        return {**o.beside.look_, LENS: o.look_[LENS], **({WEAR: o.look_[WEAR]} if o.worn != "crown" else {})}

    def tinted(o, st):
        """Lenses of another colour than the stones."""
        o.look_[LENS] = ("lens", [mix(st[2], "#000000", 0.25), st[3], mix(st[3], "#FFFFFF", 0.45), "#FFFFFF"])

    def solids(o, p):
        skin = S.reference_head(p, o.c["bh_shape"])
        out = [skin]
        if HAIR in o.kinds:
            out.append(S.hair(p, "buzz" if o.grown == "buzz" or o.worn == "crown" else "swept", skin))
        if BEARD in o.kinds:
            out.append(S.beard(p, skin))
        if FRAME in o.kinds:
            out.append(S.shades(p, o.glasses == "clear", 0.004))
        if o.worn == "crown":
            got = _crown(p)
            out += [got[0], _crown_gems(p, got)]
        elif o.worn != "none":
            out.append((_beanie if o.worn == "beanie" else _bandana)(p, skin))
        if NECK in o.kinds:
            out.append(_links(p, o.c["bh_shape"]))
        return np.stack(out)

    def nearest(o, p):
        """solids(p).min(0), the same number for every place, but what is worn is only worked out where it could be nearer than the skin."""
        skin = S.reference_head(p, o.c["bh_shape"])
        d, y = skin.copy(), p[:, 1]
        under = F32(1e-3)                                                     # (so much room for rounding)

        def lay(least, f):
            """f(places, their skin), nowhere less than least."""
            on = np.nonzero(least - under < d)[0]
            if len(on) > 0.85 * len(d):
                np.minimum(d, f(p, skin), out=d)
            elif len(on):
                d[on] = np.minimum(d[on], f(p[on], skin[on]))

        def box(lo, hi):
            """How far it is to a box that is the same at both sides."""
            u = [np.maximum(np.maximum(lo[i] - q, q - hi[i]), 0) for i, q in enumerate((np.abs(p[:, 0]), y, p[:, 2]))]
            return np.sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2])
        if FRAME in o.kinds:
            far = box((0.0, -0.115, 0.42), (0.40, 0.185, 0.62))               # the glasses themselves: only near them they are not a plain box
            arm = box((0.366, 0.080, -0.225), (0.514, 0.138, 0.535)) * 0.45 - 0.0105
            lay(np.where(far < 0.125, -9.0, np.minimum(far + 0.01, arm)) - 0.004, lambda p, _s: S.shades(p, o.glasses == "clear", 0.004))
        if NECK in o.kinds:
            at = _laid(o.c["bh_shape"])[0]
            lo, hi = at.min(0), at.max(0)
            u = [np.maximum(np.maximum(lo[i] - p[:, i], p[:, i] - hi[i]), 0) for i in (0, 1, 2)]
            lay(0.8 * (np.sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2]) - 0.070), lambda p, _s: _links(p, o.c["bh_shape"]))
        if BEARD in o.kinds:
            lay(np.maximum(skin - 0.053, 0.8 * np.maximum(y - 0.121, -0.751 - y)), S.beard)
        if HAIR in o.kinds:
            lay(-0.39 - y, lambda p, s: S.hair(p, "buzz" if o.grown == "buzz" or o.worn == "crown" else "swept", s))
        if o.worn == "crown":
            got = _crown(p)
            np.minimum(d, got[0], out=d)
            np.minimum(d, _crown_gems(p, got), out=d)
        elif o.worn != "none":
            np.minimum(d, (_beanie if o.worn == "beanie" else _bandana)(p, skin), out=d)
        return d

    def _seen(o, see, R, M, size, at, lamp):
        """In a picture the one at the left is the one at the right, mirrored: what was already looked at is not looked at again."""
        X, Y, was = (R.X[0] - at[0]) / size, (R.Y[:, 0] - at[1]) / size, getattr(o, "was", None)
        if was and was[0] == (size, lamp) and np.array_equal(was[1], M) and np.array_equal(was[3], Y):
            A, got = was[2], was[4]
            way = np.argsort(A)
            k = way[np.clip(np.searchsorted(A, X - 1e-7, sorter=way), 0, len(A) - 1)]
            new = np.nonzero(np.abs(A[k] - X) > 1e-7)[0]
            if len(new) < 0.5 * len(X):
                out = {n: q[:, k].copy() for n, q in got.items()}
                edge = len(X) // 2
                for on in (new[new < edge], new[new >= edge]):                # a few columns at the sides are new
                    if len(on):
                        i, j = (0, max(10, on[-1] + 1)) if on[0] < edge else (min(len(X) - 10, on[0]), len(X))
                        part = copy.copy(R)
                        part.X, part.Y = R.X[:, i:j], R.Y[:, i:j]
                        more = see(part)
                        for n in out:
                            out[n][:, on] = more[n][:, on - i]
                return out
        got = see(R)
        o.was = (size, lamp), M, X, Y, got
        return got

    def field(o, R, M, size, at, lamp, live):
        """(which material every place is, how far along its row of colours) on a part R of the page."""
        whole = o.nearest
        if live and o.key not in S._BLOCKS:
            if len(S._BLOCKS) > 11:
                S._BLOCKS.clear()
            S._BLOCKS[o.key] = Body(whole)
        see = lambda R: S.look(whole, R, M, size, at, light=(0.55 * lamp, 0.65, 0.62), key=o.key if live else None, fine=12, steps=90)
        got = see(R) if live else o._seen(see, R, M, size, at, lamp)
        on, p = got["mask"], got["at"]
        w = np.full(on.shape, -1)
        v = np.zeros(on.shape, F32)
        if not on.any():
            return w, v
        w[on] = o.names[np.argmin(o.solids(p[on].astype(F32)), 0)]
        if FRAME in o.kinds and o.glasses != "clear":
            w[(w == FRAME) & _lens(p)] = LENS
        full = np.maximum(R.blur(on.astype(float), 0.005), 0.25)
        nx, ny = R.blur(got["nx"], 0.005) / full, R.blur(got["ny"], 0.005) / full
        shade, ao = np.clip(got["shade"], 0, 1.2), got["ao"]
        t = ny * 0.62 + nx * 0.24 * lamp + 0.10 * np.sin(p[..., 1] * 7 + nx * 5) + 0.05 * np.sin(p[..., 0] * 11 + ny * 6) - 0.19 * ao
        metal = 1 - np.clip((t * 0.95 + 0.62) / 1.30, 0, 1)                   # 0: the brightest colour
        for k, look in o.look_.items():
            m = w == k
            if not m.any():
                continue
            if look[0] == "metal":
                v[m] = metal[m]
            elif look[0] == "stones":                                         # little facets, each of its own brightness; they flash as it turns
                q = p[m] / look[2]
                q = np.stack([q[:, 0] + 0.5 * np.floor(q[:, 1]), q[:, 1], q[:, 2] * 0.6], 1)
                i = np.floor(q)
                n = np.sin(i @ np.array([12.9898, 78.233, 37.719]) + o.own) * 43758.5453
                a = (n - np.floor(n)) * math.tau
                flash = 0.5 + 0.5 * np.cos(a + 9 * nx[m] + 7 * ny[m])
                f = np.abs(q - i - 0.5)[:, :2].max(1)
                v[m] = np.clip(0.16 + 0.44 * shade[m] + 0.52 * flash ** 1.6 - 0.10 - np.where(f > 0.42, 0.30, 0.0), 0, 1)
            elif look[0] == "lens":                                           # two slanted streaks of light
                s = p[..., 0][m] * 0.8 + p[..., 1][m] * 1.0 - 0.55 * nx[m]
                v[m] = np.clip(0.18 + 0.55 * (np.abs(s - 0.16) < 0.020) + 0.75 * (np.abs(s - 0.24) < 0.034) + 0.6 * np.clip(ny[m] - 0.1, 0, 1) - 0.12 * (p[..., 1][m] < 0), 0, 0.98)
            elif look[0] == "hair":
                v[m] = np.clip(0.10 + 0.80 * shade[m] + 0.22 * np.clip(ny[m], 0, 1), 0, 1)
            else:
                spots = 0.0
                if o.worn == "bandana":                                       # a printed cloth
                    q = p[m]
                    b = np.arctan2(q[:, 1] - 0.05, np.hypot(q[:, 0], q[:, 2] + 0.12)) / 0.135      # in rows round the crown of the head, as many in each as fit
                    row = np.floor(b)
                    n = np.maximum(3, np.round(math.tau * np.cos(np.minimum((row + 0.5) * 0.135, 1.5)) / 0.135))
                    a = (np.arctan2(q[:, 0], q[:, 2] + 0.12) / math.tau + 0.5) * n + 0.5 * (row % 2)
                    e = np.hypot(a - np.floor(a) - 0.5, b - row - 0.5) + 9 * (row > 5)
                    spots = np.where((e < 0.27) & (e > 0.13) | (e < 0.06), 0.9, 0.0)
                v[m] = np.clip(np.minimum(0.08 + 0.80 * shade[m], 0.74 if o.worn == "bandana" else 1.0) + spots, 0, 1)
        if o.worn == "bandana":
            o.look_[WEAR] = ("cloth", o.look_[WEAR][1][:4] + [mix(o.look_[WEAR][1][3], "#FFFFFF", 0.80)])
        return w, v

    def places(o, ax, ay):
        """[(x, y, size, turned how far, the other way round?)]"""
        hat = {"crown": 0.16, "beanie": 0.05, "bandana": 0.02}.get(o.worn, 0.0)
        side, view = 1 if o.own % 2 else -1, TURN[o.c["bh_view"]]
        tall = max(0.0, min(1.0, (ay - 1.0) / 0.7))
        o.ax = ax
        if o.c["bh_where"] == "two":
            z = min(0.66 - 0.24 * hat, ax / 1.75)
            z *= 1 + 0.10 * tall
            y = -0.97 + (0.82 + hat) * z - 0.02 * tall
            return [(-0.76 * z, y, z, view or 0.52, True), (0.76 * z, y, z, view or 0.52, False)] if ax > 0 else []
        if o.c["bh_where"] == "crew":                                         # the one in the middle stands before the others
            z = min(0.70 - 0.26 * hat, ax * 0.70) * (1 + 0.10 * tall)
            y = -0.95 + (0.82 + hat) * z - 0.02 * tall
            x = z * (0.98 if ax > 1.15 else 0.90)
            return [(-x, y + 0.03 * z, 0.90 * z, view or 0.46, True), (x, y + 0.03 * z, 0.90 * z, view or 0.46, False), (0.0, y, z, 0.10, side > 0)]
        if o.c["bh_where"] == "side" and ax > 1.25:
            z = 0.98 - 0.50 * hat
            return [(-ax * 0.50 * side, -0.93 + (0.82 + hat) * z, z, view, side > 0)]
        z = min((0.80 - 0.36 * hat - 0.08 * (o.chain != "none")) * (1 + 0.28 * tall), ax * 0.98)
        return [(0.0, -0.95 * (1 + 0.24 * tall) + (0.82 + hat) * z, z, view, side > 0)]

    def word_at(o, ay):
        """How far below the middle of the page the word stands before the chest (1 = half the short side)."""
        _x, y, z, _t, _o = o.places(o.ax, ay)[-1]
        return max(0.60 * min(ay, 1.0), y + 1.30 * z) if ay > 1.05 else 0.60

    def _part(o, R, x, y, z):
        """The part of the page one of them takes up: from above its crown to the lower edge, the body goes on past it."""
        high = y - 1.08 * z
        half = max(1.45 * z, (R.ay + 0.02 - high) / 2)
        return R.window(x, high + half, half)

    def _pose(o, yaw, pitch, turned):
        return S.rx(0.05 + pitch) @ S.ry(turned + yaw)

    # ------------------------------------------------------------ a picture
    def draw(o, doc, n=640):
        """As shapes, on the layer Head."""
        R = Ras(doc.width, doc.height, n)
        P = o.places(R.ax, R.ay)
        for no, (x, y, z, turned, other) in enumerate(P):
            half = o._part(R, x, y, z)
            if other:                                                         # the same head, mirrored
                X = half.X
                half.X = 2 * x - X
            w, v = o.field(half, o._pose(0.0, 0.0, turned), z, (x, y), -1, False)
            if other:
                half.X = X
            on = w >= 0
            if not on.any():
                continue
            e = half.cells(on)
            half.put(doc, "Head", e + 0.006, o.line, True)
            for k in sorted(set(np.unique(w[on]).tolist())):
                kind, cols = o.looks(no, len(P))[k][:2]
                part = np.minimum(half.cells(w == k) + half.u * 0.45, e)
                m = {"metal": 13, "stones": 6, "lens": 5, "cloth": 6, "hair": 6}[kind]
                f = v
                if kind in ("metal", "cloth", "hair"):
                    a = (w == k).astype(float)
                    f = np.where(w == k, half.blur(v * a, 0.0045) / np.maximum(half.blur(a, 0.0045), 0.2), 0)
                half.cuts(doc, "Head", f, part, [(i + 1) / m for i in range(m - 1)], ramp(cols, m))

    # ------------------------------------------------------------ a frame of a video
    def lay(o, page, yaw, pitch, cv, up=0.0, shade=None):
        """Onto the picture page (h x w x 3), turned so far. shade: how dark the word before it makes every place (h x w, 0..1)."""
        h, w = page.shape[:2]
        R = Ras(w, h, min(430, max(190, round(0.50 * min(w, h)))))
        big = R.m * R.u                                                       # points of the picture in one cell
        P = o.places(R.ax, R.ay)
        for no, (x, y, z, turned, other) in enumerate(P):
            half = o._part(R, x, y, z)
            X = half.X
            if other:
                half.X = 2 * x - X
            s = -1 if other else 1
            who, v = o.field(half, o._pose(yaw * s, pitch, turned), z, (x, y - up), -1, True)
            on = who >= 0
            if not on.any():
                continue
            col = np.zeros((*on.shape, 3), F32)
            for k in np.unique(who[on]).tolist():
                C = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in o.looks(no, len(P))[k][1]], F32)
                m = who == k
                t = v[m] * (len(C) - 1)
                col[m] = np.stack([np.interp(t, np.arange(len(C)), C[:, i]) for i in range(3)], 1)
            a = on.astype(F32)
            fill = cv.GaussianBlur(col * a[..., None], (0, 0), 1.6) / np.maximum(cv.GaussianBlur(a, (0, 0), 1.6), 0.02)[..., None]
            col = np.where(on[..., None], col, fill)                          # its colours go on under its edge
            j, i = half.ny, half.nx
            ww, hh = round(i * big), round(j * big)
            x0, y0 = round(half.back[0]), round(half.back[1])
            col = cv.resize(col, (ww, hh), interpolation=cv.INTER_CUBIC)
            a = cv.resize(cv.GaussianBlur(a, (0, 0), 0.8), (ww, hh), interpolation=cv.INTER_CUBIC)
            a = np.clip((a - 0.5) * 1.5 * max(1.0, big) + 0.5, 0, 1)
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + ww), min(h, y0 + hh)
            if xa >= xb or ya >= yb:
                continue
            col, a = col[ya - y0:yb - y0, xa - x0:xb - x0], a[ya - y0:yb - y0, xa - x0:xb - x0]
            if shade is not None:
                col = col * (1 - shade[ya:yb, xa:xb, None])
            part = page[ya:yb, xa:xb].astype(F32)
            page[ya:yb, xa:xb] = np.clip(part + (col - part) * a[..., None] + 0.5, 0, 255).astype(np.uint8)
        return page
