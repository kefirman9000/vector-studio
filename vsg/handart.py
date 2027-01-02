"""The reference hands (vsg/sculpt.py), the open hand of a woman and the one of a man, in eight categories: the abstract ways of the 3D heads with a hand in place of the head (Underground), palm reading (Zodiac), hearts (Valentine's Day),
a manicure (Beauty), a network that lights up (AI), a palm scan (Cybersecurity), dithered pixels (Retro 3D), and a hand before the sun (Retro posters). In videos it turns."""
import math
import random

import numpy as np

from . import anim
from . import handpose
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, Path, Shape, circle, luminance, mix, rect, star
from .headodd import _paint, _view
from .refs7 import _info
from .ugkit import Ras, ramp

F32 = np.float32
TAGS = ["hand", "woman hand", "female hand", "open hand", "fingers", "palm", "gesture", "3d hand"]


# ---------------------------------------------------------------- Underground: every one of these is a way of the 3D heads
ODD = {"cubist": ("odd", "Cubist, many sides at once"), "tiles": ("odd", "In tiles"), "strips": ("odd", "Two views in strips"), "rings": ("odd", "Turned rings"), "blocks": ("odd", "Blocks of color"), "spiral": ("odd", "One spiral line"),
       "waves": ("odd", "Sound waves"), "aura": ("odd", "Color aura"), "kaleido": ("odd", "Kaleidoscope of hands"), "ripple": ("odd", "Rippling"), "glitch": ("dream", "Glitch"), "inks": ("dream", "Three inks, three sides"),
       "checker": ("dream", "Op art checkerboard"), "glass": ("dream", "Stained glass"), "puzzle": ("dream", "Puzzle"), "discs": ("dream", "Stacked discs"), "land": ("dream", "Landscape inside"),
       "neon": ("trip", "Neon outlines"), "swirl": ("trip", "Swirl"), "bent": ("trip", "Bent stripes"), "torn": ("trip", "Torn posters"), "water": ("trip", "Reflected in water"), "map": ("flow", "Map with height lines"),
       "wind": ("flow", "Dots blown away by the wind")}
HANDS = {k: v[1] for k, v in ODD.items()}
WHO = {"auto": "Random", "woman": "Hers", "man": "His"}
SIGNED = {"auto": "Random", **handpose.SIGNS, **handpose.ASKED}              # (only his hand has joints: a sign is always made by him)
SIDES = {"auto": "Random", "palm": "Palm", "hand": "Back of the hand"}


def _who(rng, usual=0.5):
    """Hers, or his ("*" in the name of the side). Takes nothing from the dice."""
    from .underground import _pick
    return {"woman": "", "man": "*"}.get(_pick("ug_who", "auto"), "*" if random.Random(repr(rng.getstate()[1][:4])).random() < usual else "")


def _makes(rng, who):
    """What follows in the name of the side: "*" for his, and which sign he makes ("@peace"). Takes nothing from the dice."""
    from .underground import _pick
    g = random.Random("sign" + repr(rng.getstate()[1][:4]))
    sign = _pick("ug_gesture", g.choice(list(handpose.SIGNS)) if who and handpose.late() and g.random() < 0.6 else "open")
    return f"*@{sign}" if sign != "open" and sign in handpose._BIG else who


def _signed(side):
    """The sign in the name of a side, or "open"."""
    return side.split("@")[1].rstrip("-") if "@" in side else "open"


def _his(side, d, info):
    """The words, when it is the hand of a man."""
    if "*" in side:
        turn = lambda t: t.replace("Female", "Male").replace("female", "male").replace("Woman", "Man").replace("woman", "man")
        a, b, c = info["title_parts"]
        info.update(subject=turn(info["subject"]), title_parts=(turn(a), [turn(q) for q in b], turn(c)), tags=[turn(q) for q in info["tags"]], motifs=[turn(q) for q in info["motifs"]])
    sign = CALLED.get(_signed(side))
    if sign:
        a, b, c = info["title_parts"]
        tags = [q for q in info["tags"] if q != "open hand"]
        tags[1:1] = [sign[0].lower(), *sign[1]]
        info.update(subject=f"{info['subject']}, {sign[0]}", title_parts=(a.replace("Hand", f"{sign[0]} Hand", 1).replace("Fist Hand", "Fist"), [sign[0], *b], c.replace("n open hand", f" hand making the {sign[0].lower()} sign")), tags=tags, motifs=tags[:5])
    return d, info


CALLED = {"peace": ("Peace Sign", ["peace", "victory", "v sign"]), "horns": ("Rock Horns", ["rock", "metal horns", "rock on"]), "love": ("I Love You", ["ily", "sign language", "i love you sign"]),
          "vulcan": ("Split Finger Salute", ["salute", "sci fi", "greeting"]), "fist": ("Raised Fist", ["fist", "power", "strength"]), "point": ("Pointing", ["pointing", "index finger"]), "reach": ("Reaching", ["reaching"]),
          "claw": ("Claw", ["claw", "grabbing"]), "middle": ("Middle Finger", ["middle finger", "rude gesture", "attitude"])}


def hand_odd(rng, W, H, pal=None):
    from . import headdream, headflow, headodd, headtrip
    from .underground import FORCED, _one, _pick
    kind = _one(rng, "ug_hand", HANDS)
    side = _pick("ug_side", rng.choice(("palm", "hand")))
    side = (side if side in ("palm", "hand") else "palm") + _makes(rng, _who(rng)) + rng.choice(("", "-"))
    turned = {"kaleido": "front", "land": "front", "spiral": "front"}.get(kind, rng.choice(("front", "front", "quarter")))
    make, key = {"odd": (headodd.head_odd, "ug_odd"), "dream": (headdream.head_dream, "ug_dream"), "trip": (headtrip.head_trip, "ug_trip"), "flow": (headflow.head_flow, "ug_flow")}[ODD[kind][0]]
    token = FORCED.set({key: kind, "ug_head": side, "ug_view": turned, "ug_neck": "on", "ug_glasses": "off", "ug_grown": "none", "ug_brow": "auto"})
    try:
        d, info = make(rng, W, H, pal)
    finally:
        FORCED.reset(token)
    say = {"cubist": "Cubist Hand", "tiles": "Patchwork Hand In Tiles", "strips": "Hand In Strips", "rings": "Hand In Turned Rings", "blocks": "Color Block Hand", "spiral": "Spiral Line Hand", "waves": "Sound Wave Hand", "aura": "Hand With Color Aura",
           "kaleido": "Kaleidoscope Of Hands", "ripple": "Rippling Hand", "glitch": "Glitch Hand", "inks": "Overprint Hand", "checker": "Op Art Checkerboard Hand", "glass": "Stained Glass Hand", "puzzle": "Puzzle Hand",
           "discs": "Hand Of Stacked Discs", "land": "Landscape Inside A Hand", "neon": "Neon Outline Hand", "swirl": "Swirling Hand", "bent": "Bent Stripes Hand", "torn": "Torn Poster Hand",
           "water": "Hand Reflected In Water", "map": "Topographic Map Hand", "wind": "Hand Blown Away In Dots"}[kind]
    off = {"head", "face", "portrait", "man", "two faces", "many faces", "split face", "endless head", "profile"}
    tags = TAGS + [t for t in info["tags"] if t not in off and "face" not in t and "head" not in t]
    title = f"{say}, Abstract 3D Female Hand, Surreal Modern Art Poster Graphic, Underground Street Art Print"
    info.update(style="hand_odd", subject=say, tags=tags, motifs=tags[:5], title_parts=(title, [say, "Abstract Hand Art", "Surreal Hand"], "An open hand, taken apart and put together in another way."))
    return _his(side, d, info)


# ---------------------------------------------------------------- the other categories
def _hand(side):
    """The hand in the size that the page needs: (distance, what it is made of)."""
    M = (S.ry(math.pi) if side.startswith("hand") else np.eye(3)).astype(F32)
    flip = F32(-1 if side.endswith("-") else 1)
    who, nail = ("man", 9) if "*" in side else ("woman", 5)                   # 9: his are not painted

    def way(p):
        q = p @ M.T
        q[:, 0] *= flip
        return q
    if "@" in side:                                                           # a sign: the hand with joints; it stands with its thumb at the other side
        return (lambda p: handpose.hand(way(p) * np.array([-1, 1, 1], F32), _signed(side))), (lambda p: np.zeros(len(p), int)), way
    return (lambda p: S.reference_hand(way(p), who)), (lambda p: np.where(S.nails(way(p), who), nail, 0)), way


def _off(side):
    """How far the middle of the hand lies to the side: the thumb reaches further than the little finger."""
    return (handpose._BIG[_signed(side)][2] if "@" in side else 0.24 if "*" in side else 0.075) * (1 if side.startswith("palm") else -1) * (-1 if side.endswith("-") else 1)


def _stand(R, big=1.0, x=0.0):
    """Upon the lower edge of the page, as large as it fits."""
    size = min(1.02 * big, 1.34 * big if R.ay > 1.2 else 1.02 * big) if R.ay <= 1.2 else 1.11 * big
    return size, (x, R.ay - 0.585 * size)                                       # the end of the wrist stays just outside of the page


def _see(R, side, a, size, at, lamp, lean=0.0, extra=None):
    from .underground import _pose
    pose, up = _pose()
    f, what, way = _hand(side)
    if extra:
        f, what = extra(f, what)
    if "@" in side:                                                           # a fist is not as high as an open hand: it may be larger
        wide, top, _a = handpose._BIG[_signed(side)]
        k = min(1.55, 1.72 / (top + 0.585), 1.50 / wide)
        at, size = (at[0], at[1] + 0.585 * size * (1 - k)), size * k
    M = pose @ S.rz(lean) @ S.rx(0.04) @ S.ry(a)
    return _view(R, f, what, M, size, (at[0] - _off(side) * size, at[1] - up), lamp, ("hand", side) if anim.t() is not None and not extra else None, 110), way, M


def _done(d, style, called, title, shorts, desc, tags, cols, page):
    from .underground import _moment
    if anim.t() is not None:
        _moment(d)
    return d, _info(style, called, title, shorts, desc, tags[:6] + TAGS + tags[6:], [c for c in cols if c != page][:6], page, element=False, extra={"themed": True, "noun": ""})


def _edge(R, F):
    """F as a distance, so that lines along it are equally thick."""
    return F / np.maximum(np.hypot(*np.gradient(F)) / R.u, 1e-3)


def _sign(kind, x, y, r):
    """Small heavenly signs: a path about (x, y)."""
    p = Path()
    if kind == "spark":
        k = r * 0.13
        p.M(x, y - r).C(x + k, y - k, x + k, y - k, x + r, y).C(x + k, y + k, x + k, y + k, x, y + r).C(x - k, y + k, x - k, y + k, x - r, y).C(x - k, y - k, x - k, y - k, x, y - r).Z()
        return p
    return circle(x, y, r)


MYSTIC = {"Midnight & Gold": ("#0D1230", "#E9C46A", "#1B2354", "#F6E7B8"), "Plum & Gold": ("#25102E", "#F0B95B", "#43204F", "#FCE3B0"), "Parchment": ("#F2E6CC", "#3B2A4A", "#E3D0A8", "#9A3B3B"), "Forest & Brass": ("#0E2420", "#D9B35B", "#1A3B34", "#F3E3B3"),
          "Ink & Silver": ("#101014", "#D5D9E2", "#24242C", "#FFFFFF"), "Rose Moon": ("#3A1230", "#FFB3A7", "#5A2048", "#FFE9DC")}


def hand_palm(rng, W, H, pal=None):
    """Palm reading: an engraved palm with an eye in it, rays, stars and the phases of the moon."""
    name = rng.choice(list(MYSTIC))
    page, gold, dim, pale = MYSTIC[name]
    live = anim.t() is not None
    left, seed = rng.choice((-1, 1)), rng.randrange(1 << 30)
    g = random.Random(seed)
    d = Doc(W, H, page)
    R = Ras(W, H, 460 if live else 820)
    tall = R.ay > 1.2
    size, at = _stand(R, 0.96 if not tall else 1.04)
    at = (0.0, at[1] - 0.02)
    side = "palm" + _who(rng) + ("-" if left < 0 else "")
    his = "*" in side
    if his:                                                                   # the palm more to the middle, though the thumb reaches far
        size *= 0.90 if tall else 0.96
        at = (0.16 * size * left, R.ay - 0.585 * size - 0.02)
    V, way, M = _see(R, side, 0.0, size, at, left)
    e = R.cells(V["on"])
    m, cx, cy = R.m, W / 2, H / 2
    hub = (-0.10 * size * left if his else 0.0, at[1] - (0.08 if his else 0.16) * size)                                          # the middle of the palm
    x, y = R.X - hub[0], R.Y - hub[1]
    r, a = np.hypot(x, y), np.arctan2(x, -y)
    big = (0.98 if tall else 0.92) * size
    n = 48                                                                    # rays and rings
    long = np.where(np.round(a / math.tau * n) % 2 == 0, 1.0, 0.90)
    ray = np.minimum(0.0045 - np.abs((a / math.tau * n - np.round(a / math.tau * n)) / n * math.tau) * r, np.minimum(r - 0.78 * big, (1.03 * long) * big - r))
    R.put(d, "Behind", 0.76 * big - r, dim, True)
    R.put(d, "Behind", ray, gold)
    for q, w in ((0.76, 0.0050), (0.725, 0.0022)):
        R.put(d, "Behind", w - np.abs(r - q * big), gold, True)
    R.put(d, "Hand", R.blur(e, 0.003) + 0.018, page, True)
    R.put(d, "Hand", R.blur(e, 0.002) + 0.007, gold, True)
    R.put(d, "Hand", R.blur(e, 0.002), page, True)
    v = np.clip((V["v"] - 0.10) / 0.80, 0, 1)
    dark = luminance(page) < 0.3
    ink = np.clip(v if dark else 1 - v, 0, 1) ** 1.15
    z = R.blur(np.where(V["on"], V["z"], 0), 0.010) / np.maximum(R.blur(V["on"].astype(float), 0.010), 0.3)
    c = 0.0125 if not live else 0.018
    u = (R.Y * 0.95 + R.X * 0.28 * left + 0.55 * z * size) / c
    wave = np.abs(u - np.round(u))
    R.put(d, "Hand", np.minimum((0.04 + 0.42 * ink - wave) * c, e - 0.004), gold)        # engraved: lines that follow the form
    if (V["w"] == 5).any():
        R.put(d, "Hand", np.minimum(R.cells(V["w"] == 5) + R.u, e), pale, True)
    p = way(V["at"].reshape(-1, 3).astype(F32)).reshape(V["at"].shape)        # places on the hand itself: the eye turns with it
    px, py = p[..., 0], p[..., 1]
    face = V["on"] & (p[..., 2] > -0.02)
    ex, ey = (px + 0.10, py - 0.02) if his else (px - 0.03, py - 0.10)
    w, h = 0.215, 0.115
    lens = np.where(face, (h * (1 - (ex / w) ** 2) - np.abs(ey)), -1.0) * size
    rr = np.hypot(ex, ey) * size
    if face.sum() > 400:
        R.put(d, "Eye", np.where(face, lens + 0.030, -1), page, True)
        R.put(d, "Eye", lens + 0.012, gold, True)
        R.put(d, "Eye", lens, pale, True)
        R.put(d, "Eye", np.minimum(0.088 * size - rr, lens), gold, True)
        R.put(d, "Eye", np.minimum(0.074 * size - rr, lens), dim if dark else gold, True)
        R.put(d, "Eye", np.minimum(0.040 * size - rr, lens), page if dark else gold, True)
        R.put(d, "Eye", np.minimum(0.016 * size - np.hypot(ex + 0.025, ey - 0.028) * size, lens), "#FFFFFF", True)
        aa = np.arctan2(ex, ey)
        k = aa / math.tau * 26
        lash = np.minimum(0.0042 - np.abs((k - np.round(k)) / 26 * math.tau) * rr, np.minimum(-lens - 0.030, np.where(face, 0.072 + lens, -1)))
        R.put(d, "Eye", lash, gold)
    top = (at[1] - 1.20 * size - (0.52 if tall else 0.0))                      # the moon in its phases
    if tall:
        for i in range(-3, 4):
            q = 0.060 if i else 0.092
            X, Y = R.X - i * 0.215, R.Y - (top + 0.026 * i * i)
            D = q - np.hypot(X, Y)
            R.put(d, "Moons", D, mix(page, gold, 0.25), True)
            off = {0: 9.0, 1: 0.62, 2: 1.05, 3: 1.45}[abs(i)] * q
            lit = D if not i else np.minimum(D, np.hypot(X + math.copysign(1, i) * (2 * q - off) * 0.9, Y) - q)
            R.put(d, "Moons", lit, gold, True)
    m = R.m                                                                   # stars, and a frame
    spots = []
    for _ in range(900):
        sx, sy, q = g.uniform(-R.ax + 0.10, R.ax - 0.10), g.uniform(-R.ay + 0.10, R.ay - 0.10), g.choice((0.006, 0.006, 0.009, 0.030, 0.045))
        if math.hypot(sx - hub[0], sy - hub[1]) < 1.10 * big or (tall and abs(sy - top - 0.1) < 0.24):
            continue
        if all(math.hypot(sx - b, sy - c_) > q + o + 0.055 for b, c_, o in spots):
            spots.append((sx, sy, q))
        if len(spots) > (80 if tall else 46):
            break
    t = (anim.t() or 0.0) * math.tau
    for i, (sx, sy, q) in enumerate(spots):
        k = 1 + 0.30 * math.sin(t * (1 + i % 2) + i) if live else 1.0
        d.add("Stars", Shape(_sign("spark" if q > 0.02 else "dot", cx + sx * m, cy + sy * m, q * m * k), fill=gold if i % 3 else pale))
    for off, w in ((0.040, 0.0060), (0.060, 0.0022)):
        d.add("Frame", Shape(rect(off * m, off * m, W - 2 * off * m, H - 2 * off * m), stroke=gold, width=w * m, join="miter"))
    called = "Palm Reading Hand"
    return _his(side, *_done(d, "hand_palm", called, f"{called} With All Seeing Eye, Moon Phases And Stars In {name}, Mystical Celestial Palmistry Poster, Esoteric Tarot Illustration", ["Mystic Palm With Eye", "Palmistry Hand", "Celestial Hand"],
                 "An engraved open palm with an eye, rays, stars and the phases of the moon.", ["palmistry", "palm reading", "mystic", "all seeing eye", "celestial", "esoteric", "tarot", "astrology", "moon phases", "stars", "fortune teller", "spiritual", "hamsa", "occult"], (gold, pale, dim), page))


SKINS = ("#F3C9AE", "#E3A883", "#C98A62", "#A86B45", "#7E4B30", "#5B3423")


def _skin(tone, deep=None):
    """Nine warm steps from shade to light."""
    return ramp([mix(tone, deep or "#3A0F2A", 0.72), mix(tone, deep or "#5A1A35", 0.42), mix(tone, "#8A2F3A", 0.14), tone, mix(tone, "#FFF1E0", 0.35), mix(tone, "#FFF8EE", 0.72)], 9)


def _tinted(d, R, V, steps, nail, page, layer="Hand", rim=True):
    """The hand in the steps given, its nails in their colour with a shine on them."""
    e = R.cells(V["on"])
    if rim:
        R.put(d, layer, R.blur(e, 0.002) + 0.004, mix(steps[0], "#12060F", 0.45), True)
    n = len(steps)
    R.cuts(d, layer, V["v"], e, [0.10 + 0.86 * (i + 1) / n for i in range(n - 1)], steps)
    on = V["w"] == 5
    if on.any():
        part = np.minimum(R.cells(on) + 1.2 * R.u, e)
        N = [mix(nail, "#12060F", 0.45), mix(nail, "#12060F", 0.15), nail, mix(nail, "#FFFFFF", 0.25), mix(nail, "#FFFFFF", 0.80)]
        R.cuts(d, layer, V["v"], part, [0.28, 0.48, 0.74, 0.93], N)
    on = V["w"] == 9                                                          # his: bare
    if on.any():
        part = R.blur(np.minimum(R.cells(on) + R.u, e), R.u)
        R.cuts(d, layer, V["v"], part, [0.34, 0.60, 0.86], [mix(steps[1], "#FFD9D2", 0.25), mix(steps[3], "#FFD9D2", 0.35), mix(steps[5], "#FFE9E4", 0.50), mix(steps[7], "#FFFFFF", 0.55)])


LOVE = {"Hot Pink": ("#FF6FA8", "#FF2E63", "#FFD1E0", "#FFF3F6"), "Cherry": ("#D81E3C", "#FFB7C5", "#8E0E2B", "#FFF1EC"), "Blush": ("#FCD9DC", "#E8365D", "#F7A8B8", "#FFFFFF"), "Lilac Love": ("#B79CFF", "#FF3F8E", "#E6D9FF", "#FFF0F7"), "Night Rose": ("#2A0B1F", "#FF3B6B", "#5A1738", "#FFC9D6")}


def _heart(R, x, y, r, a=0.0):
    """How far inside a heart of the half width r."""
    X, Y = R.X - x, R.Y - y
    X, Y = (X * math.cos(a) + Y * math.sin(a)) / r, -(-X * math.sin(a) + Y * math.cos(a)) / r + 0.05
    F = X * X + (1.16 * Y - 0.72 * np.sqrt(np.abs(X) + 1e-4)) ** 2
    return (1 - np.sqrt(F)) * r * 0.72


def hand_love(rng, W, H, pal=None):
    """An open hand that holds up a shining heart, with hearts rising round it."""
    name = rng.choice(list(LOVE))
    page, hot, soft, light = LOVE[name]
    tone, left, seed = rng.choice(SKINS), rng.choice((-1, 1)), rng.randrange(1 << 30)
    live, g = anim.t() is not None, random.Random(seed)
    d = Doc(W, H, page)
    R = Ras(W, H, 460 if live else 760)
    size, at = _stand(R, 0.90 if R.ay <= 1.2 else 1.0)
    at = (0.0, at[1] + 0.22 * size)
    hub = (0.0, at[1] - 0.98 * size)
    t = anim.t() or 0.0
    a = np.arctan2(R.X - hub[0], R.Y - hub[1])
    r = np.hypot(R.X - hub[0], R.Y - hub[1])
    for i in range(6, 0, -1):
        R.put(d, "Behind", _heart(R, hub[0], hub[1] - 0.05, 0.42 + 0.30 * i), mix(page, soft, 0.16 * (7 - i)), True)
    who = _who(rng)
    side = rng.choice(("palm", "hand")) + who + ("-" if left < 0 else "")
    V, _way, _M = _see(R, side, 0.25 * left, size, at, left)
    hearts = []
    for _ in range(600):
        q = g.choice((0.045, 0.06, 0.09))
        x, y = g.uniform(-R.ax, R.ax), g.uniform(-R.ay, R.ay)
        if math.hypot(x - hub[0], y - hub[1]) > 0.62 and all(math.hypot(x - b, y - c) > 1.5 * (q + o) + 0.06 for b, c, o, _ in hearts):
            hearts.append((x, y, q, g.uniform(-0.35, 0.35)))
        if len(hearts) > 13 * R.ay:
            break
    for i, (x, y, q, lean) in enumerate(hearts):
        y = (y - t * 2 * (R.ay + 0.2) + R.ay + 0.2) % (2 * R.ay + 0.4) - R.ay - 0.2 if live else y
        R.put(d, "Hearts", _heart(R, x, y, q, lean), (light, hot, soft)[i % 3], True)
    _tinted(d, R, V, _skin(tone), hot if luminance(hot) < 0.35 or luminance(page) < 0.1 else mix(hot, "#8E0E2B", 0.6), page)
    beat = 1 + (0.06 * max(0.0, math.sin(t * math.tau * 2)) if live else 0)
    bx, by, br = hub[0], hub[1] + 0.03, 0.355 * size ** 0.5 * beat             # the heart: round, with a light on it
    E = _heart(R, bx, by, br)
    R.put(d, "Heart", E + 0.022, light, True)
    dome = np.sqrt(np.clip(1 - (1 - np.clip(E / (0.55 * br), 0, 1)) ** 2, 0, 1))
    dome = R.blur(np.where(E > -0.02, dome, 0), 0.012)
    gy, gx = np.gradient(dome * 0.40 * br, R.u)
    k = 1 / np.sqrt(1 + gx * gx + gy * gy)
    lit = np.clip((-(-0.5 * left) * gx * -1 + 0.62 * gy + 0.66) * k, 0, 1.1)
    R.cuts(d, "Heart", lit, E, [0.22, 0.38, 0.54, 0.72, 0.88, 0.965], [mix(hot, "#2A0418", 0.62), mix(hot, "#2A0418", 0.36), mix(hot, "#2A0418", 0.14), hot, mix(hot, "#FFFFFF", 0.22), mix(hot, "#FFFFFF", 0.52), "#FFFFFF"])
    called = "Hand Holding A Heart"
    return _his(side, *_done(d, "hand_love", called, f"{called} In {name}, Romantic 3D Female Hand With Glossy Heart, Valentine's Day Love Poster, Cute Modern Greeting Card", ["Hand With Heart", "Love In Your Hand", "Valentine Hand"],
                 "An open hand holds up a shining heart.", ["valentine", "love", "heart", "romantic", "valentines day", "affection", "giving love", "care", "charity", "pink", "romance", "self love", "kindness"], (hot, soft, light, tone), page))


def hand_pair(rng, W, H, pal=None):
    """Hers and his, reaching up side by side, a heart between them."""
    name = rng.choice(list(LOVE))
    page, hot, soft, light = LOVE[name]
    i = rng.randrange(len(SKINS))
    his, hers = SKINS[i], rng.choice(SKINS)
    left, seed = rng.choice((-1, 1)), rng.randrange(1 << 30)
    live, g = anim.t() is not None, random.Random(seed)
    t = anim.t() or 0.0
    d = Doc(W, H, page)
    R = Ras(W, H, 460 if live else 760)
    tall = R.ay > 1.2
    k = 0.76 if not tall else 0.84                                            # how large they are
    low = R.ay - 0.50 * k
    hub = (0.0, low - (1.42 if not tall else 1.62) * k)
    r, a = np.hypot(R.X - hub[0], R.Y - hub[1]), np.arctan2(R.X - hub[0], R.Y - hub[1])
    n = 16
    R.put(d, "Behind", np.cos(a * n + t * math.tau) * r / n, mix(page, soft, 0.28))
    for q in range(4, 0, -1):
        R.put(d, "Behind", 0.26 * q + 0.12 - r, mix(page, soft, 0.24 + 0.14 * (4 - q)), True)
    turned = g.choice(("palm", "hand"))
    for who, s, tone, size, x, lean in (("*", -left, his, 1.06 * k, 0.43, 0.17), ("", left, hers, 0.94 * k, 0.45, 0.17)):
        side = turned + who                                                   # the thumbs point to each other
        inner = 1 if side.startswith("palm") else -1                          # where the thumb is
        side += "" if inner == -s else "-"
        V, _way, _M = _see(R, side, 0.10 * s, size, (s * x, low + 0.02), left, s * lean * (1 if S.rz(0.1)[0, 1] > 0 else -1))
        _tinted(d, R, V, _skin(tone), hot if luminance(hot) < 0.35 else mix(hot, "#8E0E2B", 0.6), page, "Hand" + ("" if who else " 2"))
    beat = 1 + (0.07 * max(0.0, math.sin(t * math.tau * 2)) if live else 0)
    E = _heart(R, hub[0], hub[1], 0.25 * beat * (1 if not tall else 1.15))
    R.put(d, "Heart", E + 0.020, light, True)
    R.put(d, "Heart", E, hot, True)
    R.put(d, "Heart", np.minimum(E - 0.022, 0.014 - np.abs(np.hypot(R.X - hub[0] + 0.095, R.Y - hub[1] + 0.055) - 0.062) - np.clip(R.X - hub[0] + 0.095 + R.Y - hub[1] + 0.055, 0, 1)), mix(hot, "#FFFFFF", 0.75), True)
    for _ in range(int(9 * R.ay)):
        x, y, q = g.uniform(-R.ax, R.ax), g.uniform(-R.ay, hub[1] + 0.35), g.choice((0.030, 0.045, 0.060))
        y = (y - t * (R.ay + hub[1] + 0.6) + R.ay + 0.1) % (R.ay + hub[1] + 0.6) - R.ay - 0.1 if live else y
        if math.hypot(x - hub[0], y - hub[1]) > 0.44:
            R.put(d, "Hearts", _heart(R, x, y, q, g.uniform(-0.3, 0.3)), g.choice((light, hot, soft)), True)
    called = "Two Hands With A Heart"
    return _done(d, "hand_pair", called, f"{called} In {name}, Man And Woman Reaching Together, Romantic Couple Valentine's Day Poster, Love And Togetherness Illustration", ["Couple Hands", "His And Her Hands", "Love Together"],
                 "The hands of a man and a woman side by side, with a heart between them.", ["couple", "love", "together", "man and woman", "heart", "valentine", "romantic", "relationship", "togetherness", "wedding", "partners", "his and hers", "diversity", "support"], (hot, soft, light, his, hers), page)


SPA = {"Peach": ("#FBE6DA", "#F2B8A0", "#D98873", "#7C8F6B"), "Sage": ("#E6ECDF", "#B9C9A8", "#D9A58B", "#5F7A5C"), "Mauve": ("#F0E3EC", "#D3A9C6", "#A86C95", "#7A8B74"), "Sand": ("#F4EBDD", "#DDBE95", "#B9835A", "#6F7F5D"), "Sky": ("#E3EEF3", "#A9CBDA", "#E0A591", "#5B8479"), "Terracotta": ("#F6E2D3", "#D9805F", "#F0B594", "#56705A")}
POLISH = ("#C8102E", "#E8476A", "#7A1E3A", "#F08FA8", "#2B2D5B", "#1F7A6D", "#F2694B", "#8E5BB5", "#1B1B1F")


def hand_spa(rng, W, H, pal=None):
    """A cared for hand with painted nails before an arch, with leaves."""
    from .refs7 import _lens
    name = rng.choice(list(SPA))
    page, arch, warm, leaf = SPA[name]
    tone, nail = rng.choice(SKINS), rng.choice(POLISH)
    left, seed = rng.choice((-1, 1)), rng.randrange(1 << 30)
    live, g = anim.t() is not None, random.Random(seed)
    d = Doc(W, H, page)
    R = Ras(W, H, 460 if live else 760)
    tall = R.ay > 1.2
    size, at = _stand(R, 0.90 if not tall else 1.0)
    w, top = 0.72 if not tall else 0.80, at[1] - (1.28 if not tall else 1.55) * size + 0.06
    ring = np.where(R.Y > top + w, w - np.abs(R.X), w - np.hypot(R.X, R.Y - top - w))
    R.put(d, "Behind", 0.0045 - np.abs(ring + 0.050), warm, True)
    R.put(d, "Behind", ring, arch, True)
    sx, sy, sr = 0.40 * left, top + 0.62, 0.30
    R.put(d, "Behind", np.minimum(sr - np.hypot(R.X - sx, R.Y - sy), ring), mix(arch, "#FFFFFF", 0.55), True)
    m, sway = R.m, 0.03 * math.sin((anim.t() or 0) * math.tau)

    def sprig(x, y, ang, length, col, n):                                     # a twig with leaves on both sides
        pts = [(x, y)]
        for i in range(n):
            b = ang + (0.35 + sway) * left * (i / n) ** 1.3 * (1 if x * left > 0 else -1)
            pts.append((pts[-1][0] + math.cos(b) * length / n, pts[-1][1] + math.sin(b) * length / n))
        P = Path().M(W / 2 + pts[0][0] * m, H / 2 + pts[0][1] * m)
        for a_, b_ in pts[1:]:
            P.L(W / 2 + a_ * m, H / 2 + b_ * m)
        d.add("Leaves", Shape(P, stroke=mix(col, "#1F2A1E", 0.25), width=0.007 * m))
        for i in range(1, n + 1):
            (a0, b0), (a1, b1) = pts[i - 1], pts[i]
            b = math.atan2(b1 - b0, a1 - a0)
            ln = length * 0.30 * (1 - 0.55 * i / n)
            for s in ((-1, 1) if i < n else (0,)):
                d.add("Leaves", Shape(_lens(W / 2 + a1 * m, H / 2 + b1 * m, b + 0.75 * s, ln * m, ln * 0.19 * m, 10), fill=mix(col, "#FFFFFF" if s > 0 else "#1F2A1E", 0.14)))
    sprig(-w * left * 0.95, R.ay + 0.02, -math.pi / 2 - 0.10 * left, 1.25 * size, leaf, 8)
    sprig(w * left * 1.02, R.ay + 0.02, -math.pi / 2 + 0.16 * left, 0.95 * size, mix(leaf, warm, 0.40), 7)
    side = "hand" + _who(rng, 0.0) + ("-" if left < 0 else "")
    V, _way, _M = _see(R, side, -0.10 * left, size, at, left)
    _tinted(d, R, V, _skin(tone, "#4A1B22"), nail, page)
    sprig(-w * left * 1.25, R.ay + 0.03, -math.pi / 2 + 0.05 * left, 0.72 * size, mix(leaf, "#FFFFFF", 0.22), 6)
    for i in range(7 if not tall else 11):
        a = g.uniform(0, math.tau)
        x, y, q = g.uniform(-R.ax + 0.08, R.ax - 0.08), g.uniform(-R.ay + 0.10, top + 0.55), g.choice((0.014, 0.022, 0.034))
        if abs(x) > w + 0.10 or y < top - 0.10:
            d.add("Sparkles", Shape(_sign("spark", W / 2 + x * m, H / 2 + y * m, q * m * (1 + 0.3 * math.sin((anim.t() or 0) * math.tau + a))), fill=warm))
    called = "Manicured Woman Hand"
    nails_ = "Groomed Nails" if "*" in side else "Painted Nails"
    return _his(side, *_done(d, "hand_spa", called, f"{called} With {nails_} And Leaves In {name}, Nail Salon And Spa Poster, Hand Care Beauty Illustration, Boho Arch Background", ["Manicure Hand", "Nail Salon Art", "Hand Care"],
                 "A cared for hand with painted nails before an arch with leaves.", ["manicure", "nail polish", "nail salon", "beauty", "spa", "skincare", "hand care", "cosmetics", "nail art", "painted nails", "boho", "leaves", "elegant", "wellness"], (arch, warm, leaf, tone, nail), page))


NET = {"Cyan": ("#050B1E", "#22D3FF", "#7C5CFF", "#FFFFFF"), "Violet": ("#0E0620", "#B04CFF", "#FF4FC3", "#FFFFFF"), "Mint": ("#03140F", "#2BF0A8", "#22B8FF", "#F2FFF9"), "Amber": ("#140A04", "#FFA630", "#FF4E50", "#FFF6E5"), "Ice": ("#0A1420", "#9AD9FF", "#4F7BFF", "#FFFFFF")}
_NETS = {}


def _net(side, n, gap, seed):
    """Places spread over the skin, the way out there, and which are joined."""
    key = (side, n, gap, seed)
    if key not in _NETS:
        _NETS.clear()
        f = _hand(side)[0]
        g = np.random.default_rng(seed)
        P = g.uniform((-0.85, -0.66, -0.40), (0.95, 1.18, 0.45), (n * 3, 3)).astype(F32)
        P = P[np.abs(f(P)) < 0.11]

        def out(P):
            e = F32(0.006)
            N = np.stack([f(P + e * np.eye(3, dtype=F32)[i]) - f(P - e * np.eye(3, dtype=F32)[i]) for i in range(3)], 1)
            return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)
        for _ in range(5):
            P = (P - out(P) * f(P)[:, None]).astype(F32)
        P = P[np.abs(f(P)) < 0.006]
        keep = []
        for i in range(len(P)):
            if not keep or ((P[keep] - P[i]) ** 2).sum(1).min() > gap * gap:
                keep.append(i)
        P = P[keep]
        Q = ((P[:, None] - P[None]) ** 2).sum(2)
        E = sorted({tuple(sorted((i, int(j)))) for i in range(len(P)) for j in np.argsort(Q[i])[1:6] if Q[i, j] < (2.1 * gap) ** 2})
        _NETS[key] = (P, out(P), E, g.random(len(P)))
    return _NETS[key]


def hand_ai(rng, W, H, pal=None):
    """A hand of light: a net of points, with a glowing world of data above it."""
    name = rng.choice(list(NET))
    page, glow, two, white = NET[name]
    left, seed = rng.choice((-1, 1)), rng.randrange(1 << 30)
    live, g = anim.t() is not None, random.Random(seed)
    t = (anim.t() or 0.0) * math.tau
    d = Doc(W, H, page)
    R = Ras(W, H, 420 if live else 640)
    tall = R.ay > 1.2
    size, at = _stand(R, 0.90 if not tall else 1.0)
    at = (0.0, at[1] + (0.16 if not tall else -0.02) * size)
    side = "palm" + _who(rng) + ("-" if left < 0 else "")
    V, _way, M = _see(R, side, 0.20 * left, size, at, left)
    m, cx, cy = R.m, W / 2, H / 2
    hub = (0.0, at[1] - 0.96 * size - (0.0 if not tall else 0.30))
    r = np.hypot(R.X - hub[0], R.Y - hub[1])
    for i in range(9, 0, -1):                                                 # light behind it
        R.put(d, "Behind", 0.17 * i - r, mix(page, two if i > 4 else glow, 0.030 * (10 - i)), True)
    grid = Path()
    for i in range(-int(R.ax / 0.125) - 1, int(R.ax / 0.125) + 2):
        for j in range(-int(R.ay / 0.125) - 1, int(R.ay / 0.125) + 2):
            grid.cmds.extend(circle(cx + i * 0.125 * m, cy + j * 0.125 * m, 0.0028 * m).cmds)
    d.add("Behind", Shape(grid, fill=mix(page, glow, 0.30)))
    e = R.blur(R.cells(V["on"]), 0.004)
    shade = [mix(page, two, 0.16), mix(page, two, 0.30), mix(page, glow, 0.24), mix(page, glow, 0.38), mix(page, glow, 0.55)]
    R.put(d, "Hand", e + 0.030, mix(page, glow, 0.16), True)
    R.cuts(d, "Hand", V["v"], R.cells(V["on"]), [0.25, 0.45, 0.65, 0.84], shade)
    R.put(d, "Hand", 0.0035 - np.abs(e), glow, True)
    P, N, E, u = _net(side, 1500, 0.054, seed % 7)
    A, B = P @ M.T, N @ M.T
    from .underground import _pose
    up = _pose()[1]
    px, py = cx + (at[0] - _off(side) * size + A[:, 0] * size) * m, cy + (at[1] - up - A[:, 1] * size) * m
    see = B[:, 2] > 0.06
    for lo, hi, k, w in ((0.0, 0.45, 0.50, 0.0015), (0.45, 2, 0.90, 0.0022)):
        p = Path()
        for i, j in E:
            if see[i] and see[j] and lo <= (B[i, 2] + B[j, 2]) / 2 < hi:
                p.M(float(px[i]), float(py[i])).L(float(px[j]), float(py[j]))
        if p.cmds:
            d.add("Net", Shape(p, stroke=mix(page, glow, k), width=w * m))
    small, hot = Path(), Path()
    for i in np.nonzero(see)[0]:
        q = 0.0042 + 0.0035 * u[i] + (0.0035 * max(0, math.sin(t + u[i] * 40)) if live else 0)
        (hot if u[i] > 0.86 else small).cmds.extend(circle(float(px[i]), float(py[i]), m * q * (1.7 if u[i] > 0.86 else 1)).cmds)
    d.add("Net", Shape(small, fill=mix(glow, white, 0.45)))
    d.add("Net", Shape(hot, fill=white))
    br = 0.31 * (size if not tall else 1.0)                                   # the world above it: points on a ball, joined
    k = np.arange(150) + 0.5
    yy = 1 - 2 * k / 150
    aa = k * 2.39996 + t
    s = np.sqrt(1 - yy * yy)
    Q = np.stack([s * np.cos(aa), yy, s * np.sin(aa)], 1) @ S.rx(0.35).T
    R.put(d, "World", br * 1.06 - r, mix(page, glow, 0.20), True)
    R.put(d, "World", 0.0030 - np.abs(r - br * 1.06), glow, True)
    D = ((Q[:, None] - Q[None]) ** 2).sum(2)
    back, front = Path(), Path()
    for i in range(150):
        for j in np.argsort(D[i])[1:5]:
            if j > i or D[j, i] > D[j][np.argsort(D[j])[4]]:
                (front if Q[i, 2] + Q[j, 2] > 0 else back).M(cx + (hub[0] + Q[i, 0] * br) * m, cy + (hub[1] - Q[i, 1] * br) * m).L(cx + (hub[0] + Q[j, 0] * br) * m, cy + (hub[1] - Q[j, 1] * br) * m)
    d.add("World", Shape(back, stroke=mix(page, two, 0.55), width=0.0016 * m))
    d.add("World", Shape(front, stroke=glow, width=0.0026 * m))
    dots = Path()
    for i in range(150):
        if Q[i, 2] > -0.1:
            dots.cmds.extend(circle(cx + (hub[0] + Q[i, 0] * br) * m, cy + (hub[1] - Q[i, 1] * br) * m, m * (0.0045 + 0.005 * max(0, Q[i, 2]))).cmds)
    d.add("World", Shape(dots, fill=white))
    for i, (q, w, parts) in enumerate(((1.28, 0.0050, 3), (1.44, 0.0022, 7), (1.60, 0.0080, 2))):      # rings that turn round it
        ang = np.arctan2(R.Y - hub[1], R.X - hub[0]) + t * (1 if i % 2 else -1) + i
        gate = (np.cos(ang * parts) + 0.35) * 0.1
        R.put(d, "Rings", np.minimum(w - np.abs(r - q * br), np.where(V["on"], -1, gate)), (glow, two, glow)[i])
    called = "AI Hand With Data Globe"
    return _his(side, *_done(d, "hand_ai", called, f"{called} In {name} Glow, Futuristic Wireframe Female Hand, Artificial Intelligence Network Technology Poster, Digital Innovation Concept", ["Digital Hand", "AI Network Hand", "Wireframe Hand"],
                 "A hand of light made of joined points, with a glowing globe of data above it.", ["artificial intelligence", "ai", "network", "data", "technology", "futuristic", "wireframe", "globe", "digital", "innovation", "machine learning", "neon", "connection", "hologram", "future"], (glow, two, white), page))


def hand_scan(rng, W, H, pal=None):
    """A palm is scanned: height lines, a bar of light, marks on the fingertips."""
    name = rng.choice(list(NET))
    page, glow, two, white = NET[name]
    left, seed = rng.choice((-1, 1)), rng.randrange(1 << 30)
    live, g = anim.t() is not None, random.Random(seed)
    t = anim.t() if live else 0.14
    d = Doc(W, H, page)
    R = Ras(W, H, 460 if live else 820)
    tall = R.ay > 1.2
    size, at = _stand(R, 0.94 if not tall else 1.0)
    side = "palm" + _who(rng) + ("-" if left < 0 else "")
    V, _way, M = _see(R, side, 0.0, size, at, left)
    m, cx, cy = R.m, W / 2, H / 2
    e = R.cells(V["on"])
    z = R.blur(np.where(V["on"], V["z"], 0), 0.008) / np.maximum(R.blur(V["on"].astype(float), 0.008), 0.3)
    grid = Path()
    for i in range(-int(R.ax / 0.1) - 1, int(R.ax / 0.1) + 2):
        grid.M(cx + i * 0.1 * m, 0).L(cx + i * 0.1 * m, H)
    for j in range(-int(R.ay / 0.1) - 1, int(R.ay / 0.1) + 2):
        grid.M(0, cy + j * 0.1 * m).L(W, cy + j * 0.1 * m)
    d.add("Behind", Shape(grid, stroke=mix(page, glow, 0.10), width=0.0018 * m))
    bx, by = (0.84, 0.88) if not tall else (0.90, R.ay - 0.14)
    sweep = -by + 2 * by * (0.5 - 0.5 * math.cos(t * math.tau)) if live else at[1] - 0.34 * size     # where the light is
    seen = sweep - R.Y
    soft = R.blur(e, 0.003)
    R.put(d, "Hand", soft + 0.014, mix(page, glow, 0.14), True)
    R.put(d, "Hand", soft, mix(page, glow, 0.07), True)
    c = 0.0165 if not live else 0.022
    F = z * 1.0 / c * 0.75 + R.Y / c * 0.16
    L = np.abs(F - np.round(F)) / np.maximum(np.hypot(*np.gradient(F)) / R.u, 1.0)
    R.put(d, "Lines", np.minimum(0.0021 - L, e), mix(page, glow, 0.55))
    R.put(d, "Lines", np.minimum(np.minimum(0.0034 - L, e), seen), glow)          # what has been read already
    v = V["v"]
    R.put(d, "Lines", np.minimum(np.minimum(v - 0.80, e), np.minimum(seen, 9)), mix(page, glow, 0.62), True)
    R.put(d, "Lines", np.minimum(0.0034 - np.abs(soft), 9 + 0 * e), glow, True)
    for i, (k, w) in enumerate(((0.26, 0.10), (0.15, 0.20), (0.07, 0.36))):       # the bar of light
        R.put(d, "Light", np.minimum(np.minimum(seen, k - seen), bx + 0.06 - np.abs(R.X)) if i < 0 else np.minimum(np.minimum(R.Y - sweep + k, sweep - R.Y), np.minimum(bx + 0.05 - np.abs(R.X), e)), mix(page, glow, w + 0.10))
    d.add("Light", Shape(rect(cx - (bx + 0.06) * m, cy + (sweep - 0.012) * m, 2 * (bx + 0.06) * m, 0.024 * m), fill=mix(page, glow, 0.55)))
    d.add("Light", Shape(rect(cx - (bx + 0.06) * m, cy + (sweep - 0.0045) * m, 2 * (bx + 0.06) * m, 0.009 * m), fill=white))
    from .underground import _pose
    up = _pose()[1]
    flip = -1 if side.endswith("-") else 1
    for i, (q, _a, _b, _o, _ha, _hb) in enumerate(S.hand_shape("man" if "*" in side else "woman").NAILS):                # a mark on every fingertip
        p = np.array([q[0] * flip, q[1] - 0.05, q[2] + 0.10]) @ M.T
        x, y = at[0] - _off(side) * size + p[0] * size, at[1] - up - p[1] * size
        on = y < sweep
        col = two if on else mix(page, glow, 0.7)
        k = 0.074
        for sx in (-1, 1):
            for sy in (-1, 1):
                d.add("Marks", Shape(Path().M(cx + (x + sx * k) * m, cy + (y + sy * k * 0.5) * m).L(cx + (x + sx * k) * m, cy + (y + sy * k) * m).L(cx + (x + sx * k * 0.5) * m, cy + (y + sy * k) * m), stroke=col, width=0.0060 * m))
        d.add("Marks", Shape(circle(cx + x * m, cy + y * m, 0.010 * m), fill=white if on else col))
    k = 0.15                                                                  # corners, and a scale
    for sx in (-1, 1):
        for sy in (-1, 1):
            X, Y = sx * bx, sy * by
            d.add("Frame", Shape(Path().M(cx + X * m, cy + (Y - sy * k) * m).L(cx + X * m, cy + Y * m).L(cx + (X - sx * k) * m, cy + Y * m), stroke=glow, width=0.012 * m, cap="butt", join="miter"))
    for i in range(41):
        y = -by + 2 * by * i / 40
        w = 0.040 if i % 5 == 0 else 0.020
        d.add("Frame", Shape(rect(cx + (bx + 0.055) * m, cy + (y - 0.0015) * m, w * m, 0.003 * m), fill=glow if y < sweep else mix(page, glow, 0.4)))
    called = "Biometric Palm Scan"
    return _his(side, *_done(d, "hand_scan", called, f"{called} In {name} Glow, Female Hand Identification With Scanning Light, Cyber Security Access Technology Background, Futuristic HUD Interface", ["Palm Scanner", "Hand Identification", "Biometric Security"],
                 "An open palm is read by a bar of light, with marks on its fingertips.", ["biometric", "palm scan", "security", "identification", "cyber security", "scanner", "access control", "authentication", "hud", "technology", "digital identity", "privacy", "futuristic", "verification"], (glow, two, white), page))


DITHER = {"Game Green": ("#0F380F", "#306230", "#8BAC0F", "#C8D84B"), "Hot Magenta": ("#16041F", "#6B1FB3", "#FF3FA4", "#FFE3F2"), "Amber Screen": ("#1A0B02", "#8A3B05", "#FF9A1F", "#FFE9B0"), "Ice Blue": ("#050B2A", "#1F3FC4", "#54C7FF", "#F0FBFF"), "Paper": ("#F4EFE2", "#F2A65A", "#E4572E", "#17141F"),
          "Sunset": ("#2B1055", "#C2327A", "#FF8B4A", "#FFE66D"), "Mono": ("#0B0B0C", "#55555A", "#A9A9AE", "#F7F7F4")}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32


def hand_dither(rng, W, H, pal=None):
    """The hand in four colours and large pixels, before a dithered sky."""
    name = rng.choice(list(DITHER))
    C = DITHER[name]
    left, seed = rng.choice((-1, 1)), rng.randrange(1 << 30)
    live, g = anim.t() is not None, random.Random(seed)
    t = (anim.t() or 0.0) * math.tau
    d = Doc(W, H, C[0])
    n = g.choice((112, 136, 160))
    px = min(W, H) / n
    nx, ny = math.ceil(W / px), math.ceil(H / px)
    R = Ras(W, H, 420 if live else 600)
    tall = R.ay > 1.2
    size, at = _stand(R, 0.92 if not tall else 1.0)
    side = g.choice(("palm", "hand", "hand")) + _makes(rng, _who(rng)) + ("-" if left < 0 else "")
    V, _way, _M = _see(R, side, g.choice((0.0, 0.3)) * left, size, at, left)
    X, Y = ((np.arange(nx) + 0.5) * px - W / 2) / R.m, ((np.arange(ny) + 0.5) * px - H / 2) / R.m
    i, j = np.clip(np.round((X - R.X[0, 0]) / R.u).astype(int), 0, R.nx - 1), np.clip(np.round((Y - R.Y[0, 0]) / R.u).astype(int), 0, R.ny - 1)
    v = R.blur(np.where(V["on"], V["v"], 0), 0.6 / n) / np.maximum(R.blur(V["on"].astype(float), 0.6 / n), 0.3)
    v, on, w = v[np.ix_(j, i)], V["on"][np.ix_(j, i)], V["w"][np.ix_(j, i)]
    GX, GY = np.meshgrid(X, Y)
    kind = g.choice(("sun", "sky", "rings", "grid"))
    hx, hy = 0.0, at[1] - 0.52 * size
    r = np.hypot(GX - hx, GY - hy)
    sky = {"sun": np.where(r < 0.78, 0.62 - 0.45 * (GY - hy), 0.10 + 0.10 * (GY / R.ay + 1)), "sky": 0.05 + 0.42 * (GY / R.ay + 1) / 1.0 * 0.9, "rings": 0.30 + 0.30 * np.sin(r * 21 - 2 * t),
           "grid": 0.08 + 0.55 * np.clip(1 - np.abs(r - 0.70) / 0.34, 0, 1)}[kind]
    B = BAYER[np.arange(ny)[:, None] % 4, np.arange(nx)[None] % 4]
    light = np.clip((v - 0.12) / 0.80, 0, 1) ** 0.95 * 3
    far = np.clip(sky, 0, 1) * (1.9 if kind != "sun" else 2.0)
    pic = np.floor(np.where(on, light, far) + B).astype(int).clip(0, 3)
    pad = np.pad(on, 1)
    near = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & ~on
    pic[near] = 0                                                              # a line round it, as in old games
    nail = w == 5
    pic[nail] = np.where(light[nail] + B[nail] * 0.8 > 1.7, 3, 0 if luminance(C[0]) < luminance(C[3]) else 3)
    if kind == "sun":
        for q in range(ny):                                                   # gaps in the sun
            k = (GY[q, 0] - hy + 0.05) / 0.11
            if k > 0 and k % 1 < 0.14 + 0.07 * k:
                pic[q][(r[q] < 0.78) & ~on[q]] = 0
    for c in (1, 2, 3):
        p = Path()
        for q in range(ny):
            row = np.concatenate([[0], (pic[q] == c).astype(int), [0]])
            k = np.diff(row)
            for a, b in zip(np.nonzero(k == 1)[0], np.nonzero(k == -1)[0]):
                p.cmds.extend(rect(a * px, q * px, (b - a) * px + 0.3, px + 0.3).cmds)
        if p.cmds:
            d.add(("", "Low", "Mid", "High")[c], Shape(p, fill=C[c]))
    called = "Dithered Pixel Hand"
    return _his(side, *_done(d, "hand_dither", called, f"{called} In {name} Colors, Retro 3D Female Hand With Ordered Dither, Lo Fi 8 Bit Vaporwave Poster, Old Computer Graphics Aesthetic", ["Pixel Hand", "1 Bit Hand", "Retro Dither Hand"],
                 "An open hand in four colors and large pixels.", ["dither", "pixel art", "8 bit", "retro", "bitmap", "lo fi", "vaporwave", "old computer", "halftone", "y2k", "retro gaming", "pixelated", "nostalgia", "synthwave"], C[1:], C[0]))


PRINT = {"Red Sun": ("#F2E3C6", "#D8392B", "#1C2238", "#F0A23B"), "Teal & Orange": ("#F4E8CF", "#E86A33", "#13454B", "#F3BE4E"), "Mustard": ("#E9B44C", "#9B2915", "#1C110A", "#F4EBD0"), "Navy Rose": ("#F7DFD4", "#E3526B", "#1D2A5B", "#F5B65B"), "Olive": ("#EFE6C8", "#C8553D", "#2D3A24", "#8FA55A"), "Night Print": ("#14203A", "#E4572E", "#F2E3C6", "#F3A712")}


def hand_poster(rng, W, H, pal=None):
    """Printed in few inks: a hand reaches up before the sun and its rays, the shade in dots."""
    name = rng.choice(list(PRINT))
    page, sun, ink, extra = PRINT[name]
    left, seed = rng.choice((-1, 1)), rng.randrange(1 << 30)
    live, g = anim.t() is not None, random.Random(seed)
    t = (anim.t() or 0.0) * math.tau
    d = Doc(W, H, page)
    R = Ras(W, H, 460 if live else 900)
    tall = R.ay > 1.2
    size, at = _stand(R, 0.96)
    side = g.choice(("palm", "hand")) + _makes(rng, _who(rng)) + ("-" if left < 0 else "")
    V, _way, _M = _see(R, side, 0.15 * left, size, at, left)
    hub = (0.0, at[1] - 0.62 * size)
    x, y = R.X - hub[0], R.Y - hub[1]
    r, a = np.hypot(x, y), np.arctan2(x, -y)
    n = g.choice((14, 18, 22))
    R.put(d, "Behind", (np.cos(a * n + (t if live else 0) * 1)) * r / n, mix(page, extra, 0.55))
    R.put(d, "Behind", 0.90 - r, page, True)
    R.put(d, "Behind", 0.85 - r, sun, True)
    e = R.blur(R.cells(V["on"]), 0.0015)
    lit = page if luminance(page) > luminance(ink) else ink
    dark = ink if lit == page else page
    R.put(d, "Hand", e + 0.016, dark, True)
    R.put(d, "Hand", e, lit, True)
    v = np.clip(V["v"], 0, 1)
    if g.random() < 0.5:                                                      # dots at a slant
        c, k = 0.0235 if not live else 0.030, math.radians(38)
        u, w = (R.X * math.cos(k) + R.Y * math.sin(k)) / c, (-R.X * math.sin(k) + R.Y * math.cos(k)) / c
        cell = 0.5 + 0.25 * (np.cos(u * math.tau) + np.cos(w * math.tau))
        shade = (np.clip(1.10 - 1.25 * v, 0, 1) - (1 - cell)) * c * 0.55
        mid = (np.clip(1.34 - 1.25 * v, 0, 1) - (1 - cell)) * c * 0.55
    else:                                                                     # lines that swell
        c = 0.0190 if not live else 0.026
        z = R.blur(np.where(V["on"], V["z"], 0), 0.010) / np.maximum(R.blur(V["on"].astype(float), 0.010), 0.3)
        u = (R.Y + 0.4 * left * R.X + 0.5 * size * z) / c
        wave = np.abs(u - np.round(u))
        shade, mid = (0.54 * np.clip(1.06 - 1.25 * v, 0, 1) - wave) * c, (0.54 * np.clip(1.30 - 1.25 * v, 0, 1) - wave) * c
    R.put(d, "Hand", np.minimum(mid, e), extra if abs(luminance(extra) - luminance(lit)) > 0.08 else sun)
    R.put(d, "Hand", np.minimum(shade, e), dark)
    R.put(d, "Hand", np.minimum(np.minimum(0.26 - v, e), 1), dark, True)
    if (V["w"] == 5).any():
        part = np.minimum(R.cells(V["w"] == 5) + R.u, e)
        R.put(d, "Hand", part, dark, True)
        R.put(d, "Hand", part - 0.006, sun, True)
        R.put(d, "Hand", np.minimum(part - 0.012, v - 0.72), lit, True)
    m = R.m
    for i in range(3):                                                        # small stars by the sun
        for s in (-1, 1):
            sx, sy = s * (0.80 + 0.10 * (i % 2)), hub[1] - 0.62 - 0.20 * i
            if sy > -R.ay + 0.10:
                d.add("Stars", Shape(star(W / 2 + sx * m, H / 2 + sy * m, 0.050 * m, 0.021 * m, 5), fill=dark if luminance(page) > 0.3 else lit))
    w = 0.045 * m
    d.add("Frame", Shape(rect(w / 2, w / 2, W - w, H - w), stroke=dark if luminance(page) > 0.3 else lit, width=w, join="miter"))
    called = "Hand Reaching For The Sun"
    return _his(side, *_done(d, "hand_poster", called, f"{called} In {name}, Vintage Screen Print Poster With Sunburst And Halftone, Retro Mid Century Propaganda Style Female Hand", ["Retro Hand Poster", "Sunburst Hand", "Vintage Hand Print"],
                 "An open hand before the sun, printed in few inks.", ["retro", "vintage", "sunburst", "screen print", "halftone", "mid century", "propaganda style", "sun", "reaching", "hope", "freedom", "unity", "old school", "poster"], (sun, ink, extra), page))


PLACES = {"zodiac": ("hand_palm", "Palm reading hand with an eye, moons and stars", hand_palm), "valentines": ("hand_love", "3D hand holding a heart", hand_love), "beauty": ("hand_spa", "Manicured hand with painted nails", hand_spa),
          "ai": ("hand_ai", "Hand of light with a data globe", hand_ai), "cyber": ("hand_scan", "Palm scan with a bar of light", hand_scan), "retro3d": ("hand_dither", "Dithered pixel hand", hand_dither),
          "posters": ("hand_poster", "Hand before the sun, screen printed", hand_poster)}
STYLES = {v[0]: v[1] for v in PLACES.values()}
STYLES["hand_pair"] = "His and her hands with a heart"
STYLES["hand_odd"] = "Abstract hands (cubist, neon, stained glass ..)"
