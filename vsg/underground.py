"""Looks from the underground: tattoo parlours, rave flyers, zines and metal merch (general constructions, not copies of any work).
  cyber_sigil    - thorny mirrored emblems in twelve shapes
  chrome_thorns  - the same emblems as polished metal in a sprayed glow
  ink_bleed      - signs in ink that soaks into the paper and runs
  lick_flames    - hot rod flames with a pinstripe; burning hearts and stars
  wire_hearts    - barbed wire bent into hearts, crosses, stars and more, with a rose
  heat_vision    - people and hands as a heat camera sees them (solid models, vsg/sculpt.py)
  copy_drag      - skulls, heads and hands dragged over a photocopier (the same models)
  gem_studs      - pictures set with rhinestones
  night_moth     - large moths with eye spots and the phases of the moon
  scratch_beasts - badly drawn little beasts
  charm_tray     - trays, heaps and rings of shiny charms
DIALS are their sliders (1 = as designed), OPTIONS what else can be picked. In videos they turn, hover, circle or spin round (vsg/sway.py): layers named Behind stay
with the page, layers named Item move on their own, and the two styles with solid models are drawn from every side."""
import contextvars
import math

import numpy as np

from . import anim, drank, orbs, params
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import handpose
from . import sculpt as S
from .core import Doc, Path, Shape, circle, ellipse, luminance, mix, polygon, smooth_closed, smooth_open
from .radiant import _pick as _picked
from .trippy import _over
from .ugkit import CHROMES, TAU, Ras, blade, curve, disc, fit, flip, heart, jelly, limb, metal, motif, move, pave, ramp, relief, rough, starp, wear


# ---------------------------------------------------------------- what was asked for
FORCED = contextvars.ContextVar("forced", default=None)                        # settled by a style that borrows another one (vsg/handart.py)


def _pick(key, chance):
    f = FORCED.get()
    return f[key] if f and key in f else _picked(key, chance)


def _dial(key, lo=0.0, hi=3.0):
    return min(hi, max(lo, float(getattr(params.get(), key))))


def _look(rng, key, table):
    """One of the colour sets: the one picked, or by chance (a light or a dark page when that is asked for)."""
    names = list(table)
    want = params.get().background
    if want in ("light", "white"):
        names = [n for n in names if luminance(table[n][0]) > 0.45] or names
    elif want == "dark":
        names = [n for n in names if luminance(table[n][0]) < 0.25] or names
    n = _pick(key, rng.choice(names))
    return (n, table[n]) if n in table else (names[0], table[names[0]])


def _one(rng, key, names):
    k = _pick(key, rng.choice([n for n in names if n not in handpose.NEW or handpose.late()]))
    return k if k in names else next(iter(names))


def _say(style, subject, title, shorts, desc, tags, cols, bg):
    from .refs7 import _info
    return _info(style, subject, title, shorts, desc, tags + ["underground", "alternative", "edgy", "grunge"], [c for c in cols if c != bg][:6], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- emblems
PLANS = {"spine": "Spine", "wings": "Wings", "ring": "Ring", "dagger": "Dagger", "eye": "Eye", "heart": "Heart", "arch": "Arch", "swirl": "Swirl", "sun": "Sun", "cross": "Cross", "mask": "Mask", "crown": "Crown"}
_CALLED = {"spine": "Spine", "wings": "Winged", "ring": "Star", "dagger": "Dagger", "eye": "All Seeing Eye", "heart": "Thorn Heart", "arch": "Lower Back", "swirl": "Curled", "sun": "Black Sun", "cross": "Gothic Cross", "mask": "Mask", "crown": "Crown of Thorns"}


def _emblem(plan, rng, fat):
    """A thorny sign in the size of the page: blades that grow out of a spine, thorns that grow out of the blades, all of it mirrored."""
    sp, wi, th, wild = _dial("lt_spikes", 0, 4), 0.35 + 0.65 * _dial("lt_wings", 0, 4), _dial("lt_weight", 0.3, 3), _dial("lt_wild", 0, 4)
    f = fat * th
    half, mid = [], []
    j = lambda a: rng.uniform(-a, a) * wild

    def grow(x, y, a, ln, w, k0, k1, deep=2):
        a += j(0.12)
        ln *= max(0.3, 1 + j(0.10))
        k1 += j(0.10)
        p, line = blade(x, y, a, ln, w * f, k0, k1, rng.uniform(0.30, 0.42) if deep > 1 else 0.14)
        half.append(p)
        if deep <= 0 or sp < 0.05:
            return
        n = int((2 if deep > 1 else 1) * (0.35 + 0.65 * sp) + rng.random() * 0.5 + 0.5)
        for i in range(n):
            t = min(0.85, max(0.1, 0.2 + 0.55 * (i + 0.5) / n + j(0.05)))
            px, py, pa, _ = line[int(t * 44)]
            q = (1 if k0 + k1 < 0 else -1) * (-1 if i % 2 else 1)
            grow(px, py, pa + q * 0.34, ln * rng.uniform(0.36, 0.56) * (1.1 - t * 0.5) * (0.55 + 0.45 * sp), w * 0.58, 0, q * rng.uniform(0.16, 0.42), deep - 1)
    spike = lambda *a: mid.append(blade(*a)[0])
    down, w = math.pi / 2, 0.036
    if plan == "spine":
        spike(0, -0.96, down, 1.92, 0.032 * f, 0, 0, 0.4)
        for i, y in enumerate((-0.52, -0.3, -0.08, 0.16, 0.38)):
            u = -1 if i < 3 else 1
            grow(0, y, u * rng.uniform(0.2, 0.8), (0.85, 1.2, 1.25, 0.95, 0.6)[i] * wi, w, u * rng.uniform(-0.05, 0.1), -u * rng.uniform(0.25, 0.65))
    elif plan == "wings":
        spike(0, -0.6, down, 1.5, 0.038 * f, 0, 0, 0.35)
        for i in range(6):
            grow(0, -0.32 + 0.125 * i, -0.75 + 0.27 * i, (1.15 - 0.1 * i) * wi, w, rng.uniform(-0.1, 0.02), rng.uniform(0.08, 0.3))
    elif plan in ("ring", "cross"):
        n = rng.choice([5, 6, 7, 8, 9]) if plan == "ring" else 4
        grow(*((0.16, 0, 0.32, 0.95 * wi, w, 0.05, -0.3) if plan == "ring" else (0.05, 0, 0.25, 0.8 * wi, w, -0.02, -0.22)))
        both = half + [[(x, -y) for x, y in p] for p in half]
        for i in range(n):
            a = TAU * i / n
            q = move(both, 0, 0, 1, a)
            if plan == "cross":
                long = i == 1
                q = [[(x, y * 1.45) for x, y in p] for p in q] if long else q
                spike(0, 0, a, 1.5 if long else 0.92, 0.055 * f, 0, 0, 0.3)
            mid += q
        return fit(mid + ([[(x * 0.24, y * 0.24) for x, y in starp(n, 0.35)]] if plan == "ring" else []), 0.86)
    elif plan == "dagger":
        spike(0, -0.42, down, 1.55, 0.085 * f, 0, 0, 0.18)
        spike(0, -0.42, -down, 0.62, 0.05 * f, 0, 0, 0.5)
        grow(0, -0.40, -0.1, 0.72 * wi, 0.042, 0.12, -0.55)
        grow(0, -0.36, 0.35, 0.55 * wi, 0.036, -0.1, 0.6)
        grow(0, -0.62, -0.7, 0.36 * wi, 0.03, 0.1, 0.7, 1)
        grow(0.02, 0.1, 1.0, 0.42 * wi, 0.024, 0, -0.25, 1)
    elif plan == "eye":
        half += [blade(-0.05, -0.34, 0.05, 1.12, 0.05 * f, 0.02, 0.14, 0.3)[0], blade(-0.05, 0.32, -0.05, 1.08, 0.042 * f, -0.02, -0.13, 0.3)[0]]
        mid.append([(0, -0.24), (0.085 * th, 0), (0, 0.24), (-0.085 * th, 0)])
        for i in range(5):
            grow(0.08 + 0.17 * i, -0.33 + 0.012 * i * i, -1.45 + 0.24 * i, (0.62 - 0.05 * i) * wi, 0.026, 0, 0.16, 1)
        for i in range(4):
            grow(0.06 + 0.18 * i, 0.32 - 0.012 * i * i, 1.5 - 0.26 * i, (0.42 - 0.04 * i) * wi, 0.022, 0, -0.14, 1)
    elif plan == "heart":
        h = [(x * 0.8, y * 0.8) for x, y in heart(120)[:61]][::-1]

        def at(t):
            i = min(59, max(0, int(t * 60)))
            return (*h[i], math.atan2(h[i + 1][1] - h[i][1], h[i + 1][0] - h[i][0]))
        A, B = [], []
        for i in range(61):
            x, y, a = at(i / 60)
            q = 0.042 * f * (0.25 + 0.9 * math.sin(math.pi * min(1, i / 60 * 0.92 + 0.06)))
            A.append((x - math.sin(a) * q, y + math.cos(a) * q))
            B.append((x + math.sin(a) * q, y - math.cos(a) * q))
        half.append(A + B[::-1])
        spike(0, -0.3, down, 1.0, 0.03 * f, 0, 0, 0.3)
        for i, t in enumerate((0.16, 0.32, 0.47, 0.62, 0.77)):
            x, y, a = at(t)
            grow(x - 0.02 * math.sin(a), y + 0.02 * math.cos(a), a + 0.75 - 0.12 * i + (0.35 if i > 2 else 0), 0.52 * wi, 0.034, 0, -0.22, 1)
        grow(0, 0.2, -0.8, 0.5 * wi, 0.028, 0.1, 0.5, 1)
    elif plan == "arch":
        spike(0, -0.22, down, 0.95, 0.05 * f, 0, 0, 0.25)
        for i in range(5):
            grow(0.02 + 0.05 * i, -0.05 + 0.06 * i, -0.35 + 0.17 * i, (1.5 - 0.2 * i) * wi, 0.04, (0.14, 0.10, 0.04, -0.02, -0.05)[i], (-0.42, -0.3, -0.18, 0.25, 0.4)[i])
        grow(0, -0.12, -1.2, 0.42 * wi, 0.03, 0, 0.5, 1)
    elif plan == "swirl":
        spike(0, -0.8, down, 1.75, 0.03 * f, 0, 0, 0.4)
        for y, a, ln, u in ((-0.35, -0.5, 1.35, 1), (-0.05, -0.1, 1.6, 1), (0.2, 0.35, 1.3, -1), (0.42, 0.7, 0.9, -1)):
            grow(0, y, a, ln * wi, w, -u * 0.06, -u * rng.uniform(0.9, 1.35))
    elif plan == "sun":
        n = rng.choice([12, 14, 16, 18])
        for i in range(n):
            a, big = TAU * i / n, i % 2 == 0
            spike(0.27 * math.cos(a), 0.27 * math.sin(a), a + j(0.05), (0.75 if big else 0.45) * wi, w * f * (1 if big else 0.8), 0, j(0.06) if big else 0.16 * (0.4 + 0.6 * sp), 0.2)
            if sp > 0.6 and big:
                for q in (-1, 1):
                    spike(0.5 * math.cos(a), 0.5 * math.sin(a), a + q * 0.5, 0.26 * sp ** 0.6, 0.016 * f, 0, q * 0.2, 0.15)
            spike(0.29 * math.cos(a - 0.05), 0.29 * math.sin(a - 0.05), a + down + 0.1, TAU * 0.31 / n * 2.1, 0.026 * f, 2 / n, 2 / n, 0.5)
        return fit(mid, 0.86)
    elif plan == "mask":
        spike(0, -0.75, down, 1.35, 0.045 * f, 0, 0, 0.3)
        for y, a, ln, k in ((-0.45, -0.75, 1.3, 0.55), (-0.25, -0.35, 1.35, 0.52), (0.05, 0.35, 1.05, -0.55), (0.25, 0.8, 0.8, -0.5)):
            grow(0, y, a, ln * wi, 0.038, 0, k)
        grow(0.32, -0.08, -0.2, 0.4 * wi, 0.04, -0.25, 0.3, 1)
    else:
        for i in range(5):
            grow(0.02 + 0.17 * i, 0.35 - 0.03 * i, -1.55 + 0.13 * i, (1.15 - 0.13 * i) * wi, 0.045, 0, 0.10 + 0.03 * i)
        half.append(blade(-0.05, 0.38, 0.08, 1.05, 0.05 * f, -0.04, -0.1, 0.25)[0])
        grow(0, 0.42, 1.2, 0.4 * wi, 0.03, 0, -0.4, 1)
    return fit(flip(half) + mid, 0.86)


def _drips(R, e, rng, k):
    """Runs of paint from the lower edges of a shape."""
    out = []
    for _ in range(80):
        if len(out) >= k:
            break
        x = rng.uniform(-0.72, 0.72)
        low = np.nonzero(e[:, int((x - R.X[0, 0]) / R.u)] > 0.008)[0]
        if len(low):
            y, ln, w = R.Y[low[-1], 0], rng.uniform(0.07, 0.30) * min(1.5, 0.6 + k / 14), rng.uniform(0.006, 0.012)
            out.append([(x - w * 1.8, y - 0.03), (x - w, y + 0.02), (x - w * 0.8, y + ln), (x - w * 1.2, y + ln + 0.012), (x, y + ln + 0.03), (x + w * 1.2, y + ln + 0.012), (x + w * 0.8, y + ln), (x + w, y + 0.02), (x + w * 1.8, y - 0.03)])
    return out


SIGIL = {"Bone On Black": ("#0A0A0C", "#E9EDF2", "#2C303B", "#8C97AB"), "Black On Acid": ("#D9FF3D", "#0C0D08", "#B4D923", "#5C7010"), "Red On Black": ("#14060A", "#FF2B3D", "#4F0E1A", "#FF8B8F"), "Ink On Paper": ("#E9E4D8", "#15141A", "#CBC3B2", "#7C7668"),
         "White On Blue": ("#101A4A", "#F0F2FF", "#263578", "#FF5A3C"), "Black On Orange": ("#FF6A1F", "#140A06", "#DB5210", "#7A2C08"), "Acid On Violet": ("#1A0B2E", "#C6FF2E", "#3A1C60", "#B06BFF"), "Black On Pink": ("#F7A8C8", "#1A0A14", "#E78AB0", "#A3144E"),
         "Black On Red": ("#C9142B", "#0E0406", "#A00D20", "#5E0610"), "Silver On Gray": ("#3A3C44", "#E4E7EE", "#4C4F59", "#9AA0AE")}


def cyber_sigil(rng, W, H, pal=None):
    plan = _one(rng, "ug_plan", PLANS)
    name, (bg, ink, ghost, spark) = _look(rng, "ug_c_sigil", SIGIL)
    grit = _dial("ug_grit")
    R = Ras(W, H, 720)
    P = _emblem(plan, rng, 0.68)
    e = R.fillet(P, 0.005)
    n = round((_dial("lt_drips", 0, 5) - 1) * 9)
    if n > 0:
        P += _drips(R, e, rng, n)
        e = R.fillet(P, 0.005)
    d = Doc(W, H, bg)
    far = R.blur(e, 0.022)
    rag = R.noise(rng, 0.06) * 0.0045 * grit
    for k, w in ((4, 0.0022), (3, 0.0026), (2, 0.003), (1, 0.0036)):                       # quiet echoes of the outline
        R.put(d, "Behind echoes", w - np.abs(far + 0.018 + 0.016 * k * k + rag), ghost, True)
    Q = [blade(0.2 * math.cos(a), 0.2 * math.sin(a), a, 0.72, 0.0065, 0, 0, 0.3)[0] for a in (TAU * (i + 0.5) / 10 for i in range(10))]
    R.put(d, "Plate needles", R.sdf(Q) + rag * 0.6, spark)
    R.put(d, "Emblem", e + (R.noise(rng, 0.014) * 0.0045 * grit + rag), ink)
    if grit > 0.04:
        R.put(d, "Plate overspray", R.noise(rng, 0.005) * 0.5 + R.noise(rng, 0.05) * 0.15 - 0.85 + 0.12 * grit - np.abs(e) * 9, ink)
    wear(d, R, rng, grit)
    called = _CALLED[plan]
    title = f"{name} Cyber Sigil {called} Emblem, Neo Tribal Thorn Tattoo Symbol, Sharp Mirrored Blackwork Ornament, Rave Flyer Graphic with Worn Print Texture"
    return d, _say("cyber_sigil", f"Cyber Sigil {called} Emblem", title, [f"{called} Cyber Sigil", "Neo Tribal Tattoo Emblem", "Thorny Rave Symbol"], "A sharp mirrored emblem of blades and thorns.",
                   ["cyber sigilism", "neo tribal", "tattoo", "thorns", "spikes", "symmetrical", "emblem", "rave", "techno", "gothic", called.lower()], [ink, spark, ghost], bg)


METALS = {"Silver On Black": ("#08080C", "Silver"), "Oil On Paper": ("#EDE8DE", "Oil"), "Blood": ("#0B0203", "Blood"), "Silver On Acid": ("#D8FF3E", "Silver"), "Violet": ("#120722", "Violet"), "Gold": ("#0C0A06", "Gold"), "Silver On Red": ("#C9142B", "Silver"),
          "Acid": ("#0A0F06", "Acid"), "Ice": ("#04101C", "Ice"), "Copper On Teal": ("#0E3A3C", "Copper"), "Oil On Black": ("#07060C", "Oil"), "Gold On Pink": ("#FF8ABF", "Gold")}


def chrome_thorns(rng, W, H, pal=None):
    plan = _one(rng, "ug_plan", PLANS)
    name, (bg, met) = _look(rng, "ug_c_chrome", METALS)
    grit = _dial("ug_grit")
    R = Ras(W, H, 640)
    P = _emblem(plan, rng, 1.5)
    e = R.fillet(P, 0.007)
    n = round((_dial("lt_drips", 0, 5) - 1) * 8)
    if n > 0:
        P += _drips(R, e, rng, n)
        e = R.fillet(P, 0.007)
    d = Doc(W, H, bg)
    G = R.noise(rng, 0.0045)
    far = R.blur(e, 0.03)
    for i, g in enumerate((0.16, 0.10, 0.055)):                               # a sprayed glow
        R.put(d, "Plate spray", G * 0.6 * min(1.4, 0.35 + 0.65 * grit) + 0.30 + far / g * 0.95, mix(bg, CHROMES[met][3], 0.20 + 0.15 * i))
    if luminance(bg) > 0.12:
        R.put(d, "Emblem", e + 0.007 + 0.003 * grit * R.noise(rng, 0.01), "#0E0A14")
    nx, ny = metal(R, d, "Emblem", e, 0.075, met, G * 0.105 * grit, 0.025, 11, rng.random() * 6)
    lit = np.where(e > 0.012, -ny * 0.9 - nx * 0.4, -9.0)
    for s in (0.12, 0.085, 0.06):                                             # glints where the light falls, never two together
        q = np.unravel_index(np.argmax(lit + 0.25 * R.noise(rng, 0.3) * (lit > -9)), lit.shape)
        if lit[q] <= -9:
            break
        x, y = R.X[q], R.Y[q]
        lit = np.where(np.hypot(R.X - x, R.Y - y) < 0.55, -9, lit)
        R.shape(d, "Emblem", move([starp(4, 0.05, soft=1)], x, y, s), "#FFFFFF")
    wear(d, R, rng, grit, 0.6, False)
    called = _CALLED[plan]
    title = f"{name} Chrome {called} Emblem with Thorns, Liquid Metal Neo Tribal Symbol, Airbrushed Y2K Cyber Tattoo Ornament, Gothic Rave Poster Graphic"
    return d, _say("chrome_thorns", f"Chrome Thorn {called} Emblem", title, [f"Chrome {called} Symbol", "Liquid Metal Thorns", "Y2K Cyber Tattoo"], "A thorny emblem of polished metal in a sprayed glow.",
                   ["chrome", "liquid metal", "y2k", "thorns", "neo tribal", "airbrush", "metallic", "cyber", "gothic", "emblem", met.lower(), called.lower()], [CHROMES[met][i] for i in (0, 3, 5, 7)], bg)


# ---------------------------------------------------------------- ink that bleeds
INKS = {"Black With Blue": ("#F4F0E6", "#15131A", "#7D86FF"), "Red": ("#F3EDE4", "#E0142C", "#FF9FB0"), "White On Black": ("#101014", "#F2F2EE", "#4D5BFF"), "Navy With Coral": ("#EFE7D6", "#1B1A3A", "#FF6F61"), "Black On Acid": ("#D9FF3D", "#101208", "#6FA300"),
        "Wine On Pink": ("#F7B6CB", "#5A0A2E", "#FF3D86"), "Forest": ("#E8E2D4", "#0F2F2A", "#2BB59A"), "Orange On Black": ("#160A10", "#FF5A2C", "#8E1430"), "Violet": ("#EDE6F4", "#2A0F52", "#B06BFF"), "Acid On Black": ("#0A0D08", "#C6FF2E", "#2F7A1E")}
SIGNS = {**{k: PLANS[k] for k in ("spine", "heart", "cross", "eye", "dagger", "sun", "swirl", "wings", "crown")}, "star": "Star", "solid": "Solid heart", "x": "Handmade X", "butterfly": "Butterfly", "bow": "Bow", "bolt": "Bolt"}


def ink_bleed(rng, W, H, pal=None):
    what = _one(rng, "ug_sign", SIGNS)
    name, (paper, ink, tint) = _look(rng, "ug_c_ink", INKS)
    grit, bleed, sp, wi, th, wild = _dial("ug_grit"), _dial("ug_bleed", 0, 2.6), _dial("lt_spikes", 0, 4), 0.35 + 0.65 * _dial("lt_wings", 0, 4), _dial("lt_weight", 0.3, 3), _dial("lt_wild", 0, 4)
    R = Ras(W, H, 620)
    if what == "star":
        k = round(5 * sp)
        P = move([starp(5, min(0.75, 0.36 + 0.1 * (th - 1)))] + [blade(0.2 * math.cos(a), 0.2 * math.sin(a), a, 0.8 * wi, 0.05, 0, 0, 0.3)[0] for a in (TAU * i / max(1, k) + math.pi / 2 for i in range(k))], 0, 0, 0.8)
    elif what == "solid":
        k = round(11 * sp)
        P = move([heart()], 0, 0, 0.6) + [blade(0.24 * math.cos(a), 0.22 * math.sin(a) - 0.05, a, 0.66 * wi, 0.07 * th, 0, 0.08 * wild, 0.2)[0] for a in (TAU * i / max(1, k) + 0.2 + rng.uniform(-0.1, 0.1) * wild for i in range(k))]
    elif what == "x":
        P = [blade(-s * 0.62 + rng.uniform(-0.05, 0.05) * wild, -0.7 + rng.uniform(-0.05, 0.05), math.atan2(1.4, s * 1.24) + rng.uniform(-0.04, 0.04) * wild, 1.85 * min(1.1, wi), 0.05 * th, rng.uniform(-0.02, 0.02) * wild, rng.uniform(-0.03, 0.03) * wild, 0.45)[0]
             for s in (-1, 1) for _ in range(round(2 + 2 * th))]
        P += [disc(rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(0.008, 0.03)) for _ in range(int(8 * sp))]
    elif what in ("butterfly", "bow", "bolt"):
        P = [p for _, Q, _ in motif(what) for p in move(Q, 0, -0.05, 0.74)]
        if sp > 1.05:
            P += [blade(0.3 * math.cos(a), 0.3 * math.sin(a), a, 0.62 * wi, 0.03 * th, 0, 0.05 * wild, 0.3)[0] for a in (TAU * i / 12 for i in range(12))]
    else:
        P = move(_emblem(what, rng, 1.35), 0, -0.03, 0.93)
    e = R.sdf(P)
    P += _drips(R, e, rng, round(7 * _dial("lt_drips", 0, 5)))
    e = R.sdf(P)
    q, m, f, big = R.noise(rng, 0.10), R.noise(rng, 0.03), R.noise(rng, 0.011), R.noise(rng, 0.26)
    fib = q * 0.010 + m * 0.012 + f * 0.008                                   # the ink creeps along the fibres
    far = R.blur(e, 0.02)
    d = Doc(W, H, paper)
    if bleed > 0.04:
        for z, w in enumerate((0.15, 0.128, 0.107, 0.088, 0.07, 0.054, 0.04, 0.028, 0.017)):
            R.put(d, "Plate bleed", far + w * 0.8 * bleed + np.maximum(0, big) * 0.045 * (1.6 - z / 7) * bleed + fib * (2.3 - z * 0.15) * min(1.4, bleed + 0.2), mix(paper, tint, 0.06 + 0.1 * z))
    E = e + fib * (0.25 + 0.6 * min(2, grit)) + 0.003
    R.put(d, "Ink", E, mix(ink, tint, 0.35))
    R.put(d, "Ink", E - 0.006, ink)
    R.put(d, "Ink", R.blur(e, 0.012) - 0.035 - 0.02 * big, mix(ink, tint, 0.07))                # paler inside, dark where it dried
    pa = R.noise(rng, 0.015)
    if grit > 0.04:
        R.put(d, "Ink", np.minimum((big * 0.5 + pa * 0.9 - 1.25 + 0.3 * min(grit, 2)) * 0.06, E - 0.02), mix(ink, tint, 0.55))
    for _ in range(int(3 * wild)):                                            # spatter
        a, r = rng.random() * TAU, rng.uniform(0.55, 0.95)
        R.put(d, "Plate bleed", pa * 0.8 - 0.95 - 1.6 * (np.hypot(R.X - r * math.cos(a), R.Y - r * math.sin(a)) - 0.12), ink)
    wear(d, R, rng, grit, 0.75)
    called = {**_CALLED, "star": "Star", "solid": "Heart", "x": "X Mark", "butterfly": "Butterfly", "bow": "Ribbon Bow", "bolt": "Lightning Bolt"}[what]
    title = f"{name} Bleeding Ink {called}, Dripping Hand Printed Symbol Soaking Into Paper, Grunge Streetwear Graphic, Raw Gothic Poster Art"
    return d, _say("ink_bleed", f"Bleeding Ink {called}", title, [f"Dripping Ink {called}", "Bleeding Ink Symbol", "Grunge Streetwear Print"], "A sign in ink that bleeds into the paper and runs down.",
                   ["ink", "bleeding", "dripping", "drips", "blot", "streetwear", "print", "gothic", "symbol", "stain", called.lower()], [ink, tint], paper)


# ---------------------------------------------------------------- flames
FIRES = {"Classic": ("#0A0A0C", "#FFFFFF", "8E0B14 D91E18 F4511E FF8A1F FFC02E FFF0A0"), "Violet On Blue": ("#0E1BD8", "#C6FF2E", "0A0A28 5A1FD6 B32BFF FF4FD0 FFA3E6 FFFFFF"), "Black Smoke": ("#F2EFE8", "#E3122D", "0B0B0D 17171C 2B2C35 5A5E6E A3A9BA F5F7FB"),
         "Toxic": ("#0B0F08", "#FF4FA0", "0E3A12 1F7A1E 5CC41C B4F02E EEFF8A FFFFE0"), "On Red": ("#C9142B", "#120406", "1A0306 4A0710 FF8A1F FFC02E FFE680 FFF8DC"), "Gas Blue": ("#140A24", "#FF7A1A", "1B3BFF 1E8BFF 38D5FF 9CF0FF E6FCFF FFFFFF"),
         "On Yellow": ("#FFC21A", "#120A06", "120A06 3A0D08 A3160E E8351A FF7A2A FFD9A0"), "Silver": ("#0C0C0E", "#E3122D", "3A3A44 6A6E7C A3A9BA D8DDE8 FFFFFF FFFFFF"), "Hot Pink": ("#1B0716", "#FFFFFF", "6B0A3A C2136B FF3D9A FF8AC4 FFD0E6 FFFFFF"),
         "Flat Black": ("#FF5A1F", "#FFFFFF", "0B0B0D 0B0B0D 0B0B0D 0B0B0D 0B0B0D 0B0B0D")}
BLAZES = {"rise": "Rising", "left": "From the left", "right": "From the right", "both": "Both sides", "heart": "Burning heart", "star": "Burning star", "ball": "Fireball", "band": "Tribal band"}


def _fire(kind, rng, half, foot, n, lift, thick):
    """(tongues, the same a little larger for the pinstripe). half: how far the fire reaches to both sides, foot: where it stands."""
    many, long, fat, curl, wild = _dial("lt_spikes", 0.3, 3), _dial("lt_wings", 0.35, 2), _dial("lt_weight", 0.4, 2.4), _dial("ug_curl", 0, 3), _dial("lt_wild", 0, 4)
    A, B = [], []

    def add(at, h, w0):
        for out, more, end in ((A, 0.0, 1.0), (B, 0.024, 1 + 0.08 / h)):
            P, Q = [], []
            for j in range(61):
                t = j / 60 * end
                (x, y), (x2, y2) = at(t), at(t + 0.01)
                q = math.hypot(x2 - x, y2 - y) or 1
                ux, uy, z = (x2 - x) / q, (y2 - y) / q, t / end
                w = (w0 * (1 - z) ** 1.05 + more * (1 - z ** 6)) * (1 - 0.28 * math.sin(math.pi * min(1, z * 2.2)))
                P.append((x - uy * w, y + ux * w))
                Q.append((x + uy * w, y - ux * w))
            out.append(P + Q[::-1])
    if kind in ("heart", "star", "ball"):
        base = {"heart": move([heart()], 0, 0.28, 0.44), "star": move([starp(5, 0.45)], 0, 0.3, 0.46), "ball": [disc(0, 0.34, 0.38)]}[kind][0]
        A.append(base)
        B.append([(x * 1.06, (y - 0.3) * 1.06 + 0.3) for x, y in base])
        k = max(1, round(8 * many))
        for i in range(k + 1):
            u = i / k * 2 - 1
            h = max(0.2, (1.12 - 0.45 * abs(u)) * long * rng.uniform(1 - 0.16 * wild, 1 + 0.16 * wild) + lift)
            add(lambda t, u=u, h=h, i=i: (u * 0.30 * (1 + 0.35 * math.sin(math.pi * t)) - 0.10 * curl * math.sin(TAU * t * 0.95 + i) * t + 0.16 * curl * t * t, 0.22 - h * t), h, 0.095 * fat * thick)
        return A, B
    band = kind == "band"
    k = max(2, round(n * many * half / 1.1))
    y0 = 0.55 if band else foot + 0.12
    for i in range(-2, k + 1):
        for tall in (True, False):
            x = -half + 2 * half * (i + (0.5 if tall else 1.0)) / k + rng.uniform(-0.03, 0.03) * wild
            h = ((rng.uniform(1.65 - 0.25 * wild, 1.65 + 0.25 * wild) if tall else rng.uniform(0.75, 1.05)) * (0.62 if band else 1) + lift) * long * (0.58 if kind == "both" else 1)
            h = max(0.25, h)
            bw, ln, tu = rng.uniform(0.10, 0.15) * curl, rng.uniform(0.22, 0.34) * curl, rng.uniform(0.85, 1.0)
            add(lambda t, x=x, h=h, bw=bw, ln=ln, tu=tu: (x - bw * math.sin(TAU * t * tu) + ln * t * t, y0 - h * t), h, (0.20 if tall else 0.13) * (1 / max(0.6, many)) ** 0.6 * fat * thick)
    r = half + 0.4
    base = [(-r, 0.26), (r, 0.26), (r, 0.62), (-r, 0.62)] if band else [(-r, foot - 0.30), (r, foot - 0.30), (r, foot + 0.5), (-r, foot + 0.5)]
    return A + [base], B + [base]


def lick_flames(rng, W, H, pal=None):
    kind = _one(rng, "ug_fire", BLAZES)
    name, (bg, pin, cs) = _look(rng, "ug_c_fire", FIRES)
    grit = _dial("ug_grit")
    R = Ras(W, H, 600)
    side, thing = kind in ("left", "right"), kind in ("heart", "star", "ball")
    half, foot = (R.ay, R.ax) if side else (R.ax, R.ay)
    half += 0.1

    def field(P, close):
        if side:
            P = [[(-y, x) if kind == "left" else (y, x) for x, y in p] for p in P]
        elif kind == "both":
            P = P + [[(-x, -y) for x, y in p] for p in P]
        e = R.sdf(P)
        if not thing:                                                         # round where two tongues part, and no islands low in the fire
            e = np.maximum(e, R.cells(e > -close) - close)
        s = R.blur(e, 0.02)
        q = np.clip(s / 0.06, 0, 1)
        return e * (1 - q) + s * q
    def whole(e):
        """Without the little islands that are left low in the fire."""
        cv = anim.opencv()
        if cv is None or thing:
            return e
        nb, lab, st, _mid = cv.connectedComponentsWithStats((e <= 0).astype(np.uint8), connectivity=4)
        small = [q for q in range(1, nb) if st[q, cv.CC_STAT_AREA] * R.u * R.u < 0.16]
        return np.where(np.isin(lab, small), 0.02 - e, e) if small else e
    G, wob = R.noise(rng, 0.0045), R.noise(rng, 0.03)
    d = Doc(W, H, bg)
    C = ramp(["#" + c for c in cs.split()], 12)
    if not thing:
        e0 = field(_fire(kind, rng, half, foot, 5, 0.12, 0.8)[0], 0.04)
        R.cuts(d, "Behind flames", np.clip(e0 / 0.12, 0, 1.2) + 0.22 * grit * G, e0, [0.3, 0.7], [mix(bg, C[0], t) for t in (0.45, 0.62, 0.8)])
    A, B = _fire(kind, rng, half, foot, 5, 0.0, 1.0)
    e, eo = whole(field(A, 0.045)), whole(field(B, 0.035))
    eo = np.maximum(eo, e + 0.012)
    R.put(d, "Pinstripe", eo + 0.005 + 0.0035 * grit * wob, pin, True)
    R.put(d, "Pinstripe", eo - 0.005 - 0.0035 * grit * wob, bg, True)
    dp = -R.X - (foot - 1) if kind == "left" else R.X - (foot - 1) if kind == "right" else np.abs(R.Y) * 1.25 - 0.25 if kind == "both" else R.Y + 0.35 if thing else R.Y + 0.4 if kind == "band" else R.Y - (foot - 1)
    dp = dp + 0.07 * np.sin((R.Y if side else R.X) * 5.3 + 1)
    f = np.clip(e / 0.15, 0, 1.25) * 0.42 + 0.36 * (dp + 0.75) + 0.055 * grit * G + 0.02 * wob
    R.cuts(d, "Flames", f, e, [(i + 1) / 12 for i in range(11)], C)
    if kind in ("heart", "star"):                                             # what burns
        P = move([heart()], 0, 0.30, 0.40) if kind == "heart" else move([starp(5, 0.45)], 0, 0.32, 0.44)
        b = R.sdf(P)
        dk = mix(bg, "#080408", 0.8)
        for g, c in ((0.026, dk), (0.012, pin), (0.002, dk)):
            R.put(d, "Flames", b + g, c, True)
        nx, ny = relief(R, b, 0.16)
        q = ramp(["#FFFFFF", C[8], C[3], C[1], dk], 8)
        R.cuts(d, "Flames", ny * 0.62 + nx * 0.4 + 0.09 * grit * G + 0.37, b - 0.006, [(i + 1) / 8 for i in range(7)], q)
    wear(d, R, rng, grit, 0.9)
    called = {"heart": "Burning Heart", "star": "Burning Star", "ball": "Fireball", "band": "Tribal Flame Band"}.get(kind, "Hot Rod Flames")
    title = f"{name} {called} with Pinstripe, Airbrushed Custom Car Flames, Retro Kustom Kulture and Y2K Streetwear Graphic, Vintage Garage Poster Art"
    return d, _say("lick_flames", called, title, [f"{name} {called}", "Pinstriped Hot Rod Fire", "Y2K Flame Graphic"], "Licking flames with a pinstripe, as painted on a custom car.",
                   ["flames", "fire", "hot rod", "pinstripe", "airbrush", "custom car", "y2k", "kustom kulture", "burning", "garage", "racing", "streetwear"], [C[i] for i in (1, 4, 8, 11)] + [pin], bg)


# ---------------------------------------------------------------- barbed wire
WIRES = {"Blush": ("#F7B6CB", "#2A2530", "#F7F2FA", "#D3123B"), "Night": ("#0B0A0D", "#8D94A6", "#FFFFFF", "#D3123B"), "Red": ("#C3112B", "#160407", "#FFD9DC", "#F6EADF"), "Rust": ("#E6DFD0", "#3A2A20", "#F2D9B8", "#B5121F"), "Acid": ("#D9FF3D", "#15170C", "#F6FFD0", "#FF2E93"),
         "Violet": ("#120A1E", "#B79BFF", "#FFFFFF", "#FF4FA0"), "Denim": ("#1A2A6E", "#C9D2E3", "#FFFFFF", "#FFD23F"), "Copper": ("#0E0E10", "#A8642E", "#FFD9A8", "#F2EDE2"), "Gold On Wine": ("#3A0714", "#D9A21C", "#FFF4C2", "#F2EDE2"), "Mono": ("#EDEDED", "#141416", "#FFFFFF", "#55555C")}
BENDS = {"heart": "Heart", "hearts": "Three hearts", "cross": "Cross", "star": "Star", "ring": "Ring", "moon": "Moon", "bolt": "Bolt", "linked": "Linked hearts", "spiral": "Spiral", "frame": "Square frame", "butterfly": "Butterfly", "tangle": "Tangle"}


def _bends(kind, rng):
    """[(points, thickness, open?)] and [(x, y, size)] of the roses."""
    h = heart(160)
    dense = lambda P: [(a[0] + (b[0] - a[0]) * t / 12, a[1] + (b[1] - a[1]) * t / 12) for a, b in zip(P, P[1:] + P[:1]) for t in range(12)]
    at = lambda P, s, x=0.0, y=0.0: move([P], x, y, s)[0]
    if kind == "heart":
        return [(at(h, 0.76), 1.15, 0)], [(0, -0.05, 0.36)]
    if kind == "hearts":
        return [(at(h, 0.86), 1.1, 0), (at(h, 0.6), 0.95, 0), (at(h, 0.34), 0.72, 0)], [(0, 0, 0.13)]
    if kind == "cross":
        return [(dense(at([(-0.2, -1), (0.2, -1), (0.2, -0.45), (0.72, -0.45), (0.72, -0.05), (0.2, -0.05), (0.2, 1), (-0.2, 1), (-0.2, -0.05), (-0.72, -0.05), (-0.72, -0.45), (-0.2, -0.45)], 0.86)), 0.95, 0)], [(0, -0.215, 0.24)]
    if kind == "star":
        return [(dense(at(starp(5, 0.42), 0.88, 0, 0.05)), 1.05, 0)], [(0, 0.05, 0.22)]
    if kind == "ring":
        return [(disc(0, 0, 0.82, n=160), 1.25, 0), (disc(0, 0, 0.60, n=160), 0.9, 0)], [(0, 0, 0.40)]
    if kind == "moon":
        q = [0.9 + 4.5 * i / 60 for i in range(61)]
        return [([(0.8 * math.cos(t), -0.8 * math.sin(t)) for t in q] + [(0.26 + 0.62 * math.cos(t), -0.62 * math.sin(t)) for t in q[::-1]], 1.0, 0)], [(0.38, 0, 0.24)]
    if kind == "bolt":
        return [(dense(at([(0.2, -1), (-0.55, 0.12), (-0.08, 0.12), (-0.28, 1), (0.6, -0.26), (0.1, -0.26), (0.5, -1)], 0.86)), 1.0, 0)], []
    if kind == "linked":
        return [(at(h, 0.58, -0.27, -0.18), 1.0, 0), (at(h, 0.58, 0.27, 0.2), 1.0, 0)], [(0, 0.02, 0.15)]
    if kind == "spiral":
        return [([((0.12 + 0.76 * t) * math.cos(TAU * 3.4 * t), (0.12 + 0.76 * t) * math.sin(TAU * 3.4 * t)) for t in (i / 260 for i in range(260))], 1.0, 1)], [(0, 0, 0.13)]
    if kind == "frame":
        return [(dense([(-0.82, -0.82), (0.82, -0.82), (0.82, 0.82), (-0.82, 0.82)]), 1.2, 0), (dense([(0, -0.66), (0.66, 0), (0, 0.66), (-0.66, 0)]), 0.95, 0)], [(0, 0, 0.3)]
    if kind == "butterfly":
        q = lambda t: (math.exp(math.cos(t)) - 2 * math.cos(4 * t)) * 0.255
        return [([(q(t) * math.sin(t), -q(t) * math.cos(t) + 0.12) for t in (TAU * i / 260 for i in range(260))], 0.95, 0)], []
    out = []
    for _ in range(4):
        p, q, u = rng.random() * 6, rng.choice([2, 3]), rng.random() * 6
        out.append(([(0.82 * math.sin(t * q + p) * (0.7 + 0.3 * math.sin(t + u)), 0.82 * math.sin(t * (5 - q) + u)) for t in (TAU * i / 200 for i in range(200))], 0.85, 0))
    return out, []


def _rose(d, rng, W, H, m, cx, cy, s, col):
    """A rose of overlapping petals in a few bands of one colour."""
    R = Ras(2400, 2400, 420)
    R.X, R.Y, R.u, R.m = R.X * 1.2, R.Y * 1.2, R.u * 1.2, 1000.0
    g, body = np.zeros_like(R.X), np.full_like(R.X, -1.0)
    for ring, (r, n, sz) in enumerate(((0.62, 7, 0.44), (0.47, 6, 0.40), (0.33, 5, 0.33), (0.2, 4, 0.25), (0.1, 3, 0.18), (0.03, 2, 0.12))):
        for i in range(n):
            a = TAU * i / n + ring * 0.62 + rng.uniform(-0.1, 0.1)
            w = sz * rng.uniform(0.95, 1.12)
            x, y = r * math.cos(a), r * math.sin(a)
            e = R.blur(R.sdf([curve([(x + w * f * math.cos(a + b), y + w * f * math.sin(a + b)) for b, f in ((0, 0.86), (0.7, 1.0), (1.5, 1.12), (2.6, 0.9), (3.7, 0.9), (4.8, 1.12), (5.6, 1.0))])]), 0.005)
            q = ((R.X - x) * math.cos(a) + (R.Y - y) * math.sin(a)) / w        # -1 deep inside, 1 at the rim
            t = np.clip(0.18 + 0.62 * np.clip(q * 0.5 + 0.5, 0, 2) ** 1.3 + 0.34 * np.exp(-(e / 0.018) ** 2) + 0.12 * math.cos(a + 2.3), 0, 1)
            g = np.where(e > 0, t, g * (1 - 0.65 * np.exp(-(np.minimum(e, 0) / 0.05) ** 2)))
            body = np.maximum(body, e)
    tmp = Doc(2400, 2400, "#000000")
    R.put(tmp, "Rose", body + 0.02, mix(col, "#000000", 0.75), True)
    R.cuts(tmp, "Rose", R.blur(g, 0.006), body, [0.16, 0.28, 0.40, 0.52, 0.64, 0.76, 0.88], ramp([mix(col, "#000000", 0.72), mix(col, "#000000", 0.3), col, mix(col, "#FFFFFF", 0.5)], 8))
    k = s / 1.02 * m / 1000
    for sh in tmp.layer("Rose"):
        d.add("Rose", Shape(sh.path.map(lambda x, y: (W / 2 + cx * m + (x - 1200) * k, H / 2 + cy * m + (y - 1200) * k)), fill=sh.fill, evenodd=True))


def wire_hearts(rng, W, H, pal=None):
    kind = _one(rng, "ug_wire", BENDS)
    name, (bg, steel, hi, hot) = _look(rng, "ug_c_wire", WIRES)
    grit, many, long, fat, wild = _dial("ug_grit"), _dial("lt_spikes", 0.2, 4), _dial("lt_wings", 0.3, 3), _dial("lt_weight", 0.4, 2.6), _dial("lt_wild", 0, 4)
    m = min(W, H) / 2
    d = Doc(W, H, bg)
    U = lambda x, y: (W / 2 + x * m, H / 2 + y * m)
    edge = mix(steel, "#000000", 0.7)
    wires, roses = _bends(kind, rng)
    for P, k0, is_open in wires:
        sc, wx = k0 * fat ** 0.8, rng.random() * 6
        P = np.array(P + ([] if is_open else P[:1]))
        P = P + 0.012 * wild * np.stack([np.sin(P[:, 1] * 9 + wx) + 0.6 * np.sin(P[:, 0] * 17 + wx * 2), np.sin(P[:, 0] * 8 + wx) + 0.6 * np.cos(P[:, 1] * 19 + wx)], 1)
        cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        tot = cum[-1]
        turns = max(6, round(tot / (0.125 * sc)))
        N = turns * 16
        s = np.linspace(0, tot, N + 1)
        x, y = np.interp(s, cum, P[:, 0]), np.interp(s, cum, P[:, 1])
        k = np.ones(9) / 9
        ends = (lambda a: np.concatenate([a[:1].repeat(4), a, a[-1:].repeat(4)])) if is_open else (lambda a: np.concatenate([a[-5:-1], a, a[1:5]]))
        x, y = np.convolve(ends(x), k, "valid"), np.convolve(ends(y), k, "valid")
        tx, ty = np.gradient(x), np.gradient(y)
        q = np.hypot(tx, ty) + 1e-9
        tx, ty = tx / q, ty / q
        amp, w = 0.0125 * sc, 0.017 * sc
        d.add("Plate shadow", Shape(smooth_open([(W / 2 + (a + 0.016) * m, H / 2 + (b + 0.028) * m) for a, b in zip(x[::4], y[::4])]), stroke=mix(bg, "#000000", 0.32 if luminance(bg) > 0.03 else 0.7), width=0.036 * sc * m))
        ph = np.linspace(0, math.pi * turns, N + 1)
        strand = [np.stack([x - ty * amp * np.sin(ph + z), y + tx * amp * np.sin(ph + z)], 1) for z in (0, math.pi)]
        for i in range(0, N, 8):                                              # which strand lies on top changes at every crossing
            for z in (0, 1) if (i // 8) % 2 else (1, 0):
                seg = [U(*p) for p in strand[z][max(0, i - 1):i + 10]]
                for wd, c, off in ((w * 1.55, edge, 0), (w, steel, 0), (w * 0.3, hi, -0.0032 * sc)):
                    d.add("Wire", Shape(smooth_open([(a + off * m, b + off * m) for a, b in seg]), stroke=c, width=wd * m, cap="round" if off else "butt"))
        nb = max(3, round(tot / (0.40 * k0) * many))
        for b in range(nb):
            i = min(N, max(0, int((b + 0.5 + rng.uniform(-0.12, 0.12) * wild) / nb * N)))
            c0, tn, nr = np.array([x[i], y[i]]), np.array([tx[i], ty[i]]), np.array([-ty[i], tx[i]])
            for sx, sy in ((1, 1), (-1, -1), (-1, 1), (1, -1)):
                a = c0 + tn * 0.012 * sx * sc
                v = (nr * sy * 0.085 + tn * sx * 0.045) * sc * long * (1 + rng.uniform(-0.12, 0.12) * wild)
                t = np.array([-v[1], v[0]]) / np.hypot(*v) * 0.0095 * sc
                for z, ln, c in ((1.7, 1.12, edge), (1.0, 1.0, steel)):
                    d.add("Wire", Shape(polygon([U(*(a + t * z)), U(*(a + v * ln)), U(*(a - t * z))]), fill=c))
                d.add("Wire", Shape(polygon([U(*(a + t * 0.6)), U(*(a + v * 0.9)), U(*a)]), fill=hi))
            for o in (-0.022, 0, 0.022):
                a, z = c0 + tn * o * sc - nr * 0.027 * sc, c0 + tn * (o + 0.008) * sc + nr * 0.027 * sc
                for wd, c in ((0.021, edge), (0.014, steel), (0.004, hi)):
                    d.add("Wire", Shape(Path().M(*U(*a)).L(*U(*z)), stroke=c, width=wd * sc * m))
    size = _dial("lt_drips", 0, 2)
    for x, y, r in roses if size > 0.08 else ():
        _rose(d, rng, W, H, m, x, y, r * size, hot)
    R = Ras(W, H, 640)
    if grit > 0.04:
        rough(d, R, rng, 0.0026 * min(2.5, grit))
    wear(d, R, rng, grit, 0.9)
    called = {"heart": "Heart", "hearts": "Hearts", "cross": "Cross", "star": "Star", "ring": "Wreath", "moon": "Crescent Moon", "bolt": "Lightning Bolt", "linked": "Linked Hearts", "spiral": "Spiral", "frame": "Frame", "butterfly": "Butterfly", "tangle": "Tangle"}[kind]
    rose_ = " and Rose" if roses and size > 0.3 else ""
    title = f"Barbed Wire {called}{rose_}, Twisted Metal Tattoo Art in {name} Colors, Gothic Grunge Streetwear Graphic, Alternative Love Poster"
    return d, _say("wire_hearts", f"Barbed Wire {called}", title, [f"Barbed Wire {called}", "Gothic Tattoo Graphic", "Grunge Wire Art"], "Barbed wire bent into a sign, with worn print.",
                   ["barbed wire", "wire", "tattoo", "gothic", "streetwear", "thorns", "metal", "sharp", "emo", called.lower()] + (["rose", "flower"] if rose_ else []), [steel, hi, hot], bg)


# ---------------------------------------------------------------- solid models: how they stand in videos
def _pose():
    """How far they are turned at this moment (a matrix), and how far they have floated up."""
    q = anim.TILT.get()
    if not q:
        return np.eye(3), 0.0
    yaw, pitch, _high, up = q
    return S.rx(pitch) @ S.ry(yaw), up


def _moment(d):
    """A painted frame has no shapes of its own that change: this tells the frames apart."""
    t = anim.t() or 0.0
    d.add("Moment", Shape(circle(-9 - t, -9, 1), fill=d.background))


HEADS = {"long": ("long", False, False), "mohawk": ("mohawk", True, False)}      # (hair, sunglasses, beard)
HEADS.update({f"{k}_{w}": ({"buzz": "buzz", "hair": "swept", "both": "swept"}.get(w, "none"), k == "shades", w in ("beard", "both")) for k in ("shades", "bare") for w in ("none", "buzz", "hair", "beard", "both")})
BROWS = {"auto": "None", "on": "Yes"}
GROWN = {"none": "None", "buzz": "Buzz cut", "hair": "Hair", "beard": "Beard", "both": "Hair and beard"}


def _head(kind):
    """The reference head and what it wears as one solid, and what a place on it belongs to: 0 skin, 1 hair and eyebrows, 2 glasses, 3 beard."""
    cut, glasses, beard = HEADS[kind]
    brows, shape = _pick("ug_brow", "auto") == "on", _pick("ug_head", "auto")
    worn = [(1, lambda p, skin: S.hair(p, cut, skin))] * (cut != "none") + [(1, S.brows)] * brows + [(2, lambda p, skin: S.shades(p))] * glasses + [(3, S.beard)] * beard
    names = [0] + [q[0] for q in worn]

    def solids(p):
        skin = S.head(p, True) if cut == "long" else S.reference_head(p, shape)
        return np.stack([skin] + [q[1](p, skin) for q in worn])

    def which(at, mask):
        out = np.full(mask.shape, -1)
        out[mask] = np.array(names)[np.argmin(solids(at[mask].astype(np.float32)), 0)]
        return out
    return lambda p: solids(p).min(0), which


def _heat_head(R, rng, kind, rot, sc, at):
    """(how warm, where) of a head: bare skin is hot, the nose, hair, clothes and glasses are not."""
    f, which = _head(kind)
    o = S.look(f, R, rot, sc, at, key=(kind, _pick("ug_brow", "auto"), _pick("ug_head", "auto")) if anim.t() is not None else None)
    w, P, m = which(o["at"], o["mask"]), o["at"], o["mask"]
    x, y, z = P[..., 0], P[..., 1] + S.DROP, P[..., 2]
    ax = np.abs(x)
    t = 0.70 + 0.16 * o["ao"] - 0.24 * (1 - np.clip(o["nz"], 0, 1)) ** 2 + 0.035 * R.noise(rng, 0.10)
    t += 0.10 * np.exp(-((ax - 0.10) / 0.05) ** 2 - ((y - 0.05) / 0.05) ** 2)                                  # corners of the eyes
    t -= 0.12 * np.clip((z - 0.54) / 0.13, 0, 1) ** 1.3 * np.exp(-((y + 0.15) / 0.13) ** 2) * (np.abs(x) < 0.2)      # the tip of the nose is a little colder
    t -= 0.07 * np.exp(-((ax - 0.27) / 0.12) ** 2 - ((y + 0.16) / 0.12) ** 2)                                    # cheeks
    t += 0.06 * np.exp(-(x / 0.2) ** 2 - ((y - 0.38) / 0.14) ** 2) + 0.05 * np.exp(-((ax - 0.1) / 0.1) ** 2 - ((y + 0.62) / 0.2) ** 2)
    t += 0.035 * (np.abs(np.sin(x * 9 + 2.2 * np.sin(y * 7))) < 0.10) * (y > 0.2)                              # veins
    folds = 0.055 * np.sin(x * 17 + 5 * np.sin(y * 6) + 3) + 0.03 * np.sin(y * 31 + x * 12)
    t = np.where((w == 0) & (y < -0.93 + 0.16 * np.clip(ax - 0.10, 0, 0.6) - 0.22 * np.clip(z, 0, 0.3)), 0.37 + folds + 0.10 * o["ao"] + 0.06 * o["nz"], t)                     # a shirt
    strand = np.sin(np.arctan2(x, y + 0.6) * 95 + 3 * R.noise(rng, 0.06))
    t = np.where(w == 1, 0.36 + 0.055 * strand + 0.10 * R.noise(rng, 0.09) * 0.5 + 0.06 * o["ao"] - 0.05 * (1 - o["nz"]), t)
    t = np.where(w == 3, 0.50 + 0.05 * np.sin(x * 60 + 4 * np.sin(y * 17)) * np.sin(y * 34) + 0.07 * R.noise(rng, 0.05) * 0.5 + 0.10 * o["ao"] - 0.10 * (1 - o["nz"]), t)      # (warm skin shows through a beard)
    t = np.where(w == 2, 0.17 + 0.09 * np.clip(o["ny"], 0, 1) + 0.05 * np.clip(-o["nx"], 0, 1), t)
    return t, m


def _heat_hand(R, rng, pose, rot, sc, at, sleeve=False):
    real = handpose.on()
    lay = S.hand_parts(pose)
    o = S.look(lambda p: S.hand(p, pose, lay), R, rot, sc, at, key=("real" if real else "") + pose if anim.t() is not None else None)
    ends = [(base, tip) for base, tip in handpose.tips(pose)] if real else [(pts[0], pts[-1]) for pts, _r in lay[0] + [([lay[1][1], lay[1][2], lay[1][3]], 0.09)]]
    P, m = o["at"], o["mask"]
    x, y = P[..., 0], P[..., 1]
    t = 0.80 + 0.14 * o["ao"] - 0.24 * (1 - np.clip(o["nz"], 0, 1)) ** 2 + 0.03 * R.noise(rng, 0.09)
    cold = np.zeros_like(t)                                     # every fingertip a little different
    for (base, tip), k in zip(ends, (rng.uniform(0.10, 0.34) for _ in range(9))):
        d = np.sqrt(((P - tip) ** 2).sum(-1)); ln = np.linalg.norm(tip - base)
        cold = np.maximum(cold, k * np.clip(1 - d / (ln * 0.85), 0, 1) ** 1.2)
    t -= cold
    v = np.abs(np.sin(x * 8 + 2.5 * np.sin(y * 3.1 + 1) + 1.3 * np.sin(y * 7)))
    t += 0.05 * np.exp(-(v / 0.13) ** 2) * (y < -0.1)              # veins
    if sleeve:
        t = np.where(y < -1.05 + 0.03 * np.sin(x * 20), 0.36 + 0.05 * np.sin(y * 34 + 6 * np.sin(x * 6)) + 0.05 * o["nz"], t)
    return t, m


def _heat_person(R, rng, x, y, sc, pose):
    """Someone in a crowd, arms up."""
    J = lambda a: rng.uniform(-a, a)
    up = rng.random()
    el = {q: (q * rng.uniform(0.36, 0.50) + J(0.05), rng.uniform(-0.34, 0.0), 0.10 + J(0.08)) for q in (-1, 1)}
    ha = {q: (el[q][0] + q * rng.uniform(-0.16, 0.10), el[q][1] + rng.uniform(0.30, 0.42), 0.14 + J(0.1)) for q in (-1, 1)}
    if up < 0.4:                                               # one arm down
        q = rng.choice([-1, 1]); el[q] = (q * 0.36, -0.56, 0.05); ha[q] = (q * 0.30, -0.86, 0.22)
    lean = J(0.05)
    a = (lean, el, ha, (lean * 1.5 + J(0.03), 0.10, 0.02), rng.random() * 6)
    fs = [lambda p, i=i: S.person(p, a)[i] for i in range(3)]
    f = lambda p: np.min(np.stack(S.person(p, a)), 0)
    w = R.window(x, y, sc * 1.35)
    o = S.look(f, w, pose @ S.ry(J(0.35)), sc, (x, y), 55)
    m = o["mask"]
    if not m.any():
        return w, np.zeros(m.shape), m
    k = np.full(m.shape, -1); k[m] = np.argmin(np.stack(S.person(o["at"][m].astype(np.float32), a)), 0)
    lim = (1 - np.clip(o["nz"], 0, 1)) ** 2
    yy = o["at"][..., 1]
    t = np.where(k == 1, 0.80 + 0.12 * o["ao"] - 0.22 * lim - 0.16 * np.clip((yy - 0.28) / 0.25, 0, 1), np.where(k == 2, 0.42 - 0.1 * lim, 0.45 + 0.16 * o["ao"] + 0.07 * o["nz"] - 0.10 * lim))
    return w, t, m


IRON = ["#05021C", "#170A4A", "#3B0B7A", "#6E1090", "#A3178C", "#D12A6B", "#EE4B3A", "#FB7A1C", "#FFA915", "#FFD736", "#FFF59A", "#FFFFFF"]
HEAT = {"Iron": IRON, "Rainbow": ["#04103A", "#0A2E8C", "#0B62D6", "#09A3E0", "#12CDB0", "#3FD85A", "#B2E31F", "#FFE011", "#FF9A0B", "#FF4B14", "#E0123A", "#FFE9E2"], "Night Green": ["#020A08", "#04201A", "#063B30", "#08614A", "#0A8C5E", "#23B862", "#6DDB54", "#B8F04B", "#E9FF7A", "#FFFFD2"],
        "Red Hot": ["#0A0206", "#2A0410", "#560818", "#8E0F1E", "#C81E1E", "#F04A1E", "#FF8A3A", "#FFC27A", "#FFF0D8"], "White Hot": ["#050507", "#1B1B20", "#3B3B42", "#63636C", "#8E8E98", "#BCBCC4", "#E6E6EA", "#FFFFFF"],
        "Violet Ice": ["#06021C", "#1B0B5A", "#3A1FC0", "#4A6BFF", "#59C7FF", "#A8F0FF", "#F4FFFF", "#FFD0F0", "#FF6FB2"]}
SEEN = {"crowd": "Crowd", "side": "Sideways with sunglasses", "shades": "Face with sunglasses", "couple": "Two faces, close", "horns": "Horns up", "face": "Face", "mohawk": "Mohawk", "reach": "Reaching hands", "peace": "Peace sign", "point": "Pointing", "long": "Long hair", "love": "I love you sign", "vulcan": "Vulcan salute", "fist": "Raised fist"}


_KEPT = {}                                                                    # the people of a crowd, for the next frame of its video


def _warmth(R, rng, what, grit):
    """How warm every place looks (0..1), and where the living things are."""
    pose, up = _pose()
    grown = _one(rng, "ug_grown", GROWN) if what in ("side", "shades", "face", "couple") else "none"
    T = 0.12 + 0.03 * R.noise(rng, 0.5) + 0.05 * (R.Y / R.ay + 1) / 2
    M, W_, V_ = np.zeros(T.shape, bool), np.zeros(T.shape), np.zeros(T.shape)

    def lay(t, m, w=None):
        c = w.at if w is not None else (slice(None), slice(None))
        a = R.blur(m.astype(np.float64), 1.2 * R.u)
        T[c] = T[c] * (1 - a) + np.where(m, t, T[c]) * a
        M[c] |= m
    if what == "crowd":
        low = R.ay - 1
        rows = ((-0.02, 0.34, 6, 0.72), (0.26, 0.46, 5, 0.84), (0.62, 0.64, 4, 0.94), (1.12, 0.92, 2, 1.0))
        q = anim.TILT.get() or (0.0, 0.0, 0.0, 0.0)
        live, tt = anim.t(), anim.t() or 0.0
        beat = max(1, round(anim.seconds() * 1.0))                            # they bounce, and those in front pass those behind
        key = (hash(rng.getstate()), R.nx, R.ny, repr(params.get()))
        folk = _KEPT.get(key) if live is not None else None
        if folk is None:
            folk = []
            for depth, (y, s, n, dim) in enumerate(rows):
                n = max(1, round(n * R.ax * _dial("lt_spikes", 0.3, 2)))
                for i in range(n):
                    x = -R.ax + 2 * R.ax * (i + 0.5) / n + rng.uniform(-0.07, 0.07)
                    w, t, m = _heat_person(R, rng, x, y + low + rng.uniform(-0.04, 0.04), s * rng.uniform(0.92, 1.08), np.eye(3))
                    if m.any():
                        folk.append((w.at, 0.14 + (t - 0.14) * dim, m, depth, rng.random(), s))
            _KEPT.clear()
            _KEPT[key] = folk = (folk, rng.getstate())
        rng.setstate(folk[1])
        for (j, i), t, m, depth, ph, s in folk[0]:
            dx = math.sin(q[0]) * 0.16 * (depth + 0.4) / R.u if live is not None else 0.0
            dy = -(abs(math.sin(math.pi * (beat * tt + ph))) * 0.09 * s + q[3]) / R.u if live is not None else 0.0
            a = R.blur(m.astype(np.float64), 1.2 * R.u)
            full = np.where(m, t, 0.14)
            ix, iy = math.floor(dx), math.floor(dy)
            for F, G_ in (((1 - dx + ix) * (1 - dy + iy), (0, 0)), ((dx - ix) * (1 - dy + iy), (1, 0)), ((1 - dx + ix) * (dy - iy), (0, 1)), ((dx - ix) * (dy - iy), (1, 1))):
                if F > 1e-6:
                    x0, y0 = i.start + ix + G_[0], j.start + iy + G_[1]
                    u0, v0, u1, v1 = max(0, x0), max(0, y0), min(R.nx, x0 + m.shape[1]), min(R.ny, y0 + m.shape[0])
                    if u1 > u0 and v1 > v0:
                        c, z = (slice(v0, v1), slice(u0, u1)), (slice(v0 - y0, v1 - y0), slice(u0 - x0, u1 - x0))
                        W_[c] += F * a[z]
                        V_[c] += F * a[z] * full[z]
            b = W_ > 1e-6
            T[b] = T[b] * (1 - np.minimum(1, W_[b])) + V_[b]
            M |= W_ > 0.5
            W_[b], V_[b] = 0, 0
    elif what == "couple":
        lay(*_heat_head(R, rng, "long", pose @ S.ry(1.25), 0.80, (-0.53, 0.02 - up)))
        lay(*_heat_head(R, rng, "bare_" + grown, pose.T @ S.ry(-1.25), 0.84, (0.555, -0.02 - up)))
    elif what in ("shades", "side", "face", "mohawk", "long"):
        kind, a, b, sc, x, y = {"side": ("shades", 1.42, 0.03, 0.94, 0.02, -0.02), "shades": ("shades", -0.45, 0.06, 0.92, 0.02, -0.02), "face": ("bare", 0.0, -0.10, 0.95, 0.0, -0.02), "mohawk": ("mohawk", 0.75, 0.05, 0.80, -0.05, 0.12), "long": ("long", 0.35, 0.0, 0.90, 0.0, -0.02)}[what]
        lay(*_heat_head(R, rng, kind if kind in HEADS else f"{kind}_{grown}", pose @ S.ry(a) @ S.rx(b), *S.stand(R, sc, (x, y - up), 0.16 if what == "side" else 0.36)))
    elif what == "reach":
        if handpose.on():                                                     # the scan ends at the wrist: that stays below the page
            for x, sc, k, a in ((-0.62, 0.70, "claw", 0.16), (0.64, 0.78, "open", -0.14), (0.0, 1.0, "reach", 0.03)):
                lay(*_heat_hand(R, rng, k, pose @ S.rz(a) @ S.ry(0.3 if x < 0.3 else -0.5), sc, (x * min(1.0, R.ax), R.ay - 0.56 * sc - up)))
        for x, y, sc, k, a in () if handpose.on() else ((-0.60, 0.42, 0.62, "claw", 0.25), (0.62, 0.30, 0.66, "open", -0.22), (0.0, 0.08, 0.80, "reach", 0.04)):
            lay(*_heat_hand(R, rng, k, pose @ S.rz(a) @ S.ry(0.3 if x < 0.3 else -0.5), sc, (x, y - up)))
    else:
        sc, (x, y) = handpose.stood(R, what, 0.86) if handpose.on() else (0.92, (0.02, 0.12))
        lay(*_heat_hand(R, rng, what, pose @ S.ry(0.2) @ S.rz(0.08), sc, (x, y - up), True))
    T = np.where(M, T * (0.6 + 0.4 * _dial("lt_weight", 0.4, 1.5)), T + 0.09 * R.blur(M.astype(np.float64), 0.05))      # warm air round them
    T = R.blur(T, 0.0055)                                                     # a soft, cheap lens
    drop, wild = R.noise(rng, 0.2)[0], _dial("lt_wild", 0, 4)
    for i in range(int(2.4 * max(0, wild - 1))):                              # lines that dropped out
        y0, h = rng.uniform(-R.ay, R.ay), rng.uniform(0.015, 0.05)
        j = np.abs(R.Y[:, 0] - y0) < h / 2
        T[j] = np.roll(T[j], int(rng.choice([-1, 1]) * (0.08 + 0.05 * abs(drop[i])) / R.u), 1)
    return T, M, _noisy(R, rng, grit)


def _noisy(R, rng, grit):
    """The noise of the camera; in videos it is another one every moment."""
    seed = rng.randrange(1 << 30) + int(round((anim.t() or 0.0) * 997))
    g = np.random.default_rng(seed)
    row = g.standard_normal((R.ny, 1))
    return grit * (0.014 * g.standard_normal(R.X.shape) + 0.008 * row)


def heat_vision(rng, W, H, pal=None):
    what = _one(rng, "ug_seen", SEEN)
    name = _one(rng, "ug_c_heat", HEAT)
    cols, grit = HEAT[name], _dial("ug_grit")
    live = anim.t() is not None
    R = Ras(W, H, 380 if live else 600)
    T, M, noise = _warmth(R, rng, what, grit)
    n = 18
    C = ramp(cols, n)
    d = Doc(W, H, C[0])
    q = np.unravel_index(np.argmax(np.where(np.hypot(R.X, R.Y) < 0.7, R.blur(T, 0.02), 0)), T.shape)
    m, x, y = R.m, W / 2 + R.X[q] * R.m, H / 2 + R.Y[q] * R.m
    marks = Doc(W, H, C[0]) if live else d
    if live:
        _moment(d)

        def paint(w, h):
            from PIL import Image, ImageDraw
            a = Image.fromarray(np.clip((T + noise) * 255, 0, 255).astype(np.float32), "F")
            x0, y0, s = R.back
            a = np.asarray(a.transform((w, h), Image.AFFINE, (W / w / s, 0, -x0 / s, 0, H / h / s, -y0 / s), Image.BICUBIC))
            lut = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in ramp(cols, 256)], np.uint8)
            im = Image.fromarray(lut[np.clip(a / 0.97, 0, 255).astype(np.uint8)])
            dr, k = ImageDraw.Draw(im), w / W
            for sh in (z for _, L in marks.layers for z in L):
                p = [(c[-2] * k, c[-1] * k) for c in sh.path.cmds if len(c) > 1]
                if sh.fill:
                    dr.polygon(p, fill=sh.fill)
                else:
                    dr.line(p, fill=sh.stroke, width=max(1, round(sh.width * k)), joint="curve")
            return im
        d.paint = paint
    else:
        F = T + noise
        for i in range(1, n):
            R.put(d, "Heat", F - i / n * 0.97, C[i])
    for sx in (-1, 1):                                                        # the marks of the camera
        for sy in (-1, 1):
            a, b = W / 2 + sx * (W / 2 - m * 0.09), H / 2 + sy * (H / 2 - m * 0.09)
            marks.add("Camera", Shape(Path().M(a - sx * m * 0.07, b).L(a, b).L(a, b - sy * m * 0.07), stroke="#FFFFFF", width=m * 0.006, cap="butt", join="miter"))
    for a in range(4):
        c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
        for col, wd in (("#000000", 0.012), ("#FFFFFF", 0.005)):
            marks.add("Camera", Shape(Path().M(x + c * m * 0.025, y + s * m * 0.025).L(x + c * m * 0.065, y + s * m * 0.065), stroke=col, width=m * wd, cap="butt"))
    e = W - m * 0.115
    box = lambda a, b, y0, y1, c: marks.add("Camera", Shape(polygon([(e + m * a, H / 2 + m * y0), (e + m * b, H / 2 + m * y0), (e + m * b, H / 2 + m * y1), (e + m * a, H / 2 + m * y1)]), fill=c))
    box(0, 0.040, -0.505, 0.505, "#000000")
    for i in range(n):
        box(0.005, 0.035, 0.5 - i / n, 0.5 - (i + 1) / n, C[i])
    called = {"crowd": "Dancing Crowd", "shades": "Face With Sunglasses", "side": "Side Profile With Sunglasses", "couple": "Couple Face To Face", "horns": "Rock Hand Sign", "face": "Human Face", "mohawk": "Punk With Mohawk", "reach": "Reaching Hands", "peace": "Peace Hand Sign", "point": "Pointing Hand", "long": "Portrait With Long Hair", "love": "I Love You Hand Sign", "vulcan": "Split Finger Salute", "fist": "Raised Fist"}[what]
    title = f"Thermal Camera View of a {called}, Infrared Heat Map in {name} Colors, Body Temperature Scan, Futuristic Techno Rave Poster Graphic".replace("a Reaching Hands", "Reaching Hands")
    return d, _say("heat_vision", f"Thermal {called}", title, [f"Infrared {called}", "Heat Camera Image", "Thermal Vision Graphic"], "People as a heat camera sees them: skin glows, clothes, hair and glasses stay cold.",
                   ["thermal", "infrared", "heat map", "thermal camera", "temperature", "scan", "night vision", "surveillance", "rave", "techno", "body heat", called.lower()], [C[i] for i in (4, 8, 12, 16)], C[0])


# ---------------------------------------------------------------- photocopies
COPIES = {"Black And Red": ("#ECE9E1", "#111013", "#FF3B1F"), "Pink": ("#F6F4EE", "#1A1A1E", "#FF4FA0"), "Acid": ("#C9FF3B", "#0C0D0A", ""), "Navy And Orange": ("#EFE6D2", "#13204F", "#FF5A3C"), "Violet": ("#F3F1EC", "#141316", "#8F6BFF"), "Vermilion": ("#FF4B2B", "#120A08", ""),
          "Wine And Amber": ("#E6E2D6", "#5A0A14", "#FFB52E"), "Yellow": ("#FFD21F", "#141210", ""), "Plain Black": ("#EFEDE8", "#121214", ""), "Mint": ("#F1EFE8", "#0F2A24", "#3FE0A8")}
COPIED = {"skull": "Skull", "skull2": "Laughing skull", "horns": "Horns up", "peace": "Peace sign", "claw": "Claw", "reach": "Reaching hand", "point": "Pointing", "open": "Open hand", "side": "Sideways with sunglasses", "head": "Head with sunglasses", "punk": "Punk", "love": "I love you sign", "vulcan": "Vulcan salute", "fist": "Raised fist"}


def _gray3(R, k, grown="none", night=False):
    """(how light, how far from its edge) of a solid thing in the light of a lamp."""
    pose, up = _pose()
    hand = lambda p: S.hand(p, k)
    f, rot, sc, at = {"skull": (S.skull, S.rx(-0.05), 0.88, (0, -0.16)), "skull2": (lambda p: S.skull(p, 0.05), S.ry(-0.50) @ S.rx(-0.06), 0.88, (-0.02, -0.16)), "head": (_head("shades_" + grown)[0], S.ry(-0.55) @ S.rx(0.08), 0.92, (0.02, -0.02)),
                      "side": (_head("shades_" + grown)[0], S.ry(-1.42) @ S.rx(0.03), 0.94, (-0.02, -0.02)), "punk": (_head("mohawk")[0], S.ry(-0.85), 0.86, (0.05, 0.12)), "horns": (hand, S.ry(0.2) @ S.rz(0.06), 0.95, (0.0, 0.18)), "peace": (hand, S.ry(0.3) @ S.rz(-0.08), 0.95, (0.0, 0.18)), "claw": (hand, S.ry(-0.45) @ S.rz(-0.1), 0.95, (0.02, 0.16)),
                      "reach": (hand, S.ry(0.35), 0.86, (0.05, 0.08)), "point": (hand, S.ry(0.2) @ S.rz(0.05), 0.95, (0.0, 0.18)), "open": (hand, S.ry(-0.3), 0.90, (0.05, 0.12)),
                      "love": (hand, S.ry(0.2) @ S.rz(0.05), 0.90, (0.05, 0.18)), "vulcan": (hand, S.ry(0.25) @ S.rz(0.05), 0.90, (0.0, 0.16)), "fist": (hand, S.ry(0.35), 1.20, (0.0, 0.30))}[k]
    sc, at = S.stand(R, sc, at, 0.16 if k == "side" else 0.30) if k in ("head", "side", "punk") else (sc, at)
    if f is hand and handpose.on():
        sc, at = handpose.stood(R, k)
    o = S.look(f, R, pose @ rot, sc, (at[0], at[1] - up), key=({"head": "shades_" + grown, "side": "shades_" + grown, "punk": "mohawk"}.get(k, k), (_pick("ug_brow", "auto"), _pick("ug_head", "auto")) if k in ("head", "side", "punk") else "") if anim.t() is not None else None)
    g = np.clip(o["shade"], 0, 1.2)
    if k in ("head", "side", "punk"):
        w = _head("mohawk" if k == "punk" else "shades_" + grown)[1](o["at"], o["mask"])
        st = 0.5 + 0.5 * np.sin(np.arctan2(o["at"][..., 0], o["at"][..., 1] + 0.6) * 80)
        g = np.where(w == 1, g * (0.10 + 0.34 * st), g)
        g = np.where(w == 3, g * (0.62 + 0.36 * np.sin(o["at"][..., 0] * 90 + 3 * np.sin(o["at"][..., 1] * 21)) * np.sin(o["at"][..., 1] * 47)), g)
        x, y, z = np.abs(o["at"][..., 0]), o["at"][..., 1] + S.DROP, o["at"][..., 2]
        g = np.where((w == 1) & (y < 0.26) & (z > 0.22), o["shade"] * 0.55, g)                 # the eyebrows do not bite into the forehead
        c = y - 0.03 + 0.70 * (o["at"][..., 0] - 0.20 * np.sign(o["at"][..., 0])) - 0.42 * (z - 0.575)                                                 # two slanting lights in the glasses
        g = np.where(w == 2, 0.02 + 0.95 * ((np.abs(c - 0.045) < 0.022) | (np.abs(c + 0.012) < 0.009)) * (np.abs(y - 0.03) < 0.115) * (z > 0.40), g)
        if night:                                                                             # what is dark gets a light edge before the dark
            e = R.cells(o["mask"])
            g = np.where(((w == 2) | (w == 1)) & (e > 0.004) & (e < np.where(w == 2, 0.017, 0.011)), 0.9, g)
    return g, R.cells(o["mask"])


def _pulled(R, rng, F, src, pull):
    """The picture as the lamp reads it: line j of the copy is line src[j] of the original, pulled aside."""
    i = np.arange(R.nx)[None, :] - pull[:, None]
    i = np.clip(i, 0, R.nx - 1.001)
    j = np.clip(src, 0, R.ny - 1.001)
    i0, j0 = i.astype(int), j.astype(int)[:, None]
    a, b = i - i0, (j - j.astype(int))[:, None]
    return (F[j0, i0] * (1 - a) + F[j0, i0 + 1] * a) * (1 - b) + (F[j0 + 1, i0] * (1 - a) + F[j0 + 1, i0 + 1] * a) * b


def copy_drag(rng, W, H, pal=None):
    k = _one(rng, "ug_copied", COPIED)
    name, (paper, ink, spot) = _look(rng, "ug_c_copy", COPIES)
    grit, wild, press_ = _dial("ug_grit"), _dial("lt_wild", 0, 4), _dial("lt_weight", 0.3, 2.5)
    night = rng.random() < 0.4
    live = anim.t() is not None
    R = Ras(W, H, 420 if live else 640)
    g, e = _gray3(R, k, _one(rng, "ug_grown", GROWN) if k in ("head", "side") else "none", night)
    g = np.clip((g - 0.05) * 1.18, 0, 1) ** ((0.62 if night else 0.72) * press_ ** 0.8)
    a = np.clip(0.5 + e / 0.012, 0, 1)
    G = g * a + (0.06 if night else 0.97) * (1 - a)
    u = 1 / R.u / 430                                                         # cells of the grid in the size the pulls are given in
    marks = [q + rng.uniform(-0.02, 0.02) for q in rng.choice(((0.30, 0.45, 0.60, 0.80), (0.26, 0.42, 0.62, 0.8), (0.24, 0.42, 0.52, 0.72)))]
    face = k in ("head", "side", "punk")
    if face:                                                                  # a face stays whole: pulled at the crown and the neck, slipped a little at the eyes
        marks = [q + (m - 0.45) * 0.03 for q, m in zip(((0.13, 0.43, 0.83, 0.92), (0.10, 0.27, 0.86, 0.95))[marks[0] < 0.25], marks)]
    wide = rng.choice(((0.05, 0.035, 0.06, 0.028), (0.07, 0.02, 0.03, 0.045), (0.03, 0.05, 0.075, 0.02)))
    hub = R.ny / 2
    unit = min(R.nx, R.ny)
    src, pull, y, sh = np.zeros(R.ny), np.zeros(R.ny), 0.0, 0.0
    for j in range(R.ny):
        t = 0.5 + (j - hub) / unit
        sp, slip = 1 + 0.2 * min(1, wild), 0.0
        for i, q in enumerate(marks):
            if q < t < q + wide[i] * min(2.2, 0.3 + 0.7 * wild):
                if face and i == 0:                                           # over the crown only a strip to the side: frozen lines would give it a hat
                    slip = -26 * u * min(2.5, wild) if t < q + wide[0] * 0.55 else 0.0
                elif i % 2 == 0:                                              # the lamp stands still: the line is pulled into streaks
                    sp = 0.0 if wild > 0.05 else sp
                    sh += (0.55, -0.45)[i // 2] * wild * (0.22 if face else 1)
                else:                                                         # the sheet slipped: a clean strip to the side
                    slip = (62, -86)[i // 2] * u * min(2.5, wild) * (0.35 if face else 1)
        y += sp
        src[j], pull[j] = y, sh + slip
    src = src - src[R.ny // 2] + R.ny / 2
    pull = pull - pull[R.ny // 2] * (abs(pull[R.ny // 2]) < 30) + 5 * u * wild * np.sin(np.arange(R.ny) / unit * 9 + rng.random() * 6)
    D, B = _pulled(R, rng, G, src, pull), _pulled(R, rng, e, src, pull)
    fine = grit * (R.noise(rng, 0.007) * 0.42 + R.noise(rng, 0.03) * 0.10) + R.noise(rng, 0.3) * 0.06
    st = np.interp(np.arange(R.nx), np.arange(0, R.nx + 2, 2), np.random.default_rng(rng.randrange(9999)).standard_normal(R.nx // 2 + 2 if R.nx % 2 == 0 else R.nx // 2 + 2)[:len(np.arange(0, R.nx + 2, 2))])
    D = D + 0.13 * grit * (st * (np.abs(st) > 1.6))[None, :]
    F = 0.5 - (D + fine * (0.35 + 0.9 * np.clip(1 - np.abs(D - 0.5) * 2, 0, 1)))
    if night:                                                                 # the sheet was smaller than the glass
        F = np.minimum(F, (np.minimum(R.ax - np.abs(R.X), R.ay - np.abs(R.Y)) - 0.03 + 0.01 * R.noise(rng, 0.2)) * 5)
    d = Doc(W, H, paper)
    stripe = 0.055 - np.abs(R.Y - (marks[1] * 2 - 1) - 0.02) if night else np.roll(np.roll(B, int(14 * u), 1), -int(10 * u), 0)
    dust = R.noise(rng, 0.012) + 0.25 * R.noise(rng, 0.2) - 1.70 + 0.25 * min(2, grit)
    if live:
        _moment(d)

        def paint(w, h):
            from PIL import Image
            x0, y0, s = R.back
            up = lambda Z, z: np.asarray(Image.fromarray(np.clip(Z * z, -400, 400).astype(np.float32), "F").transform((w, h), Image.AFFINE, (W / w / s, 0, -x0 / s, 0, H / h / s, -y0 / s), Image.BICUBIC))
            rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
            im = np.empty((h, w, 3), np.float32)
            im[:] = rgb(paper)
            f = w / W * s
            for Z, z, c in ((stripe if spot else None, f / R.u, spot), (F, 3.0 * f, ink), (dust, 2.0 * f, ink)):
                if Z is not None:
                    q = np.clip(0.5 + up(Z, z), 0, 1)[..., None]
                    im += (rgb(c) - im) * q
            return Image.fromarray(im.astype(np.uint8))
        d.paint = paint
    else:
        if spot:
            R.put(d, "Second ink", stripe, spot)
        R.put(d, "Toner", F, ink)
        if spot and not night and grit > 0.04:
            R.put(d, "Gaps", R.noise(rng, 0.006) * 0.8 + R.noise(rng, 0.25) * 0.6 - 1.4 + 0.25 * min(2, grit), paper)
        if grit > 0.04:
            R.put(d, "Toner", dust, ink)
        wear(d, R, rng, grit, 0.5)
    called = {"skull": "Skull", "skull2": "Laughing Skull", "horns": "Rock Hand Sign", "peace": "Peace Hand Sign", "claw": "Claw Hand", "reach": "Reaching Hand", "point": "Pointing Hand", "open": "Open Hand", "head": "Head With Sunglasses", "side": "Side Profile With Sunglasses", "punk": "Punk With Mohawk", "love": "I Love You Hand Sign", "vulcan": "Split Finger Salute", "fist": "Raised Fist"}[k]
    title = f"Dragged Photocopy of a {called}, Glitched Xerography Style Zine Print, Distorted Scanner Art in {name}, Grunge Punk Poster Graphic".replace("Xerography Style ", "")
    return d, _say("copy_drag", f"Photocopied {called}", title, [f"Glitched {called}", "Punk Zine Photocopy", "Distorted Scan Art"], "Something solid dragged over the glass of a copier, with toner grit and slipped strips.",
                   ["photocopy", "scan", "glitch", "distorted", "zine", "punk", "toner", "halftone", "collage", "poster", "streetwear", called.lower()], [ink] + ([spot] if spot else []), paper)


# ---------------------------------------------------------------- rhinestones
GEMS = {"Pink And Violet": ("#0B0A0D", "#FF2F8E", "#9B5BFF", "#FFC2DD"), "Cherry On Pink": ("#FF7DB8", "#E3122D", "#17A86B", "#FFFFFF"), "Crystal On Navy": ("#1C2B57", "#DCE6FF", "#FF3B6B", "#8FB6FF"), "Ruby": ("#1A0508", "#FF1F3D", "#C40A2C", "#FFD0D8"),
        "Silver On Black": ("#111114", "#C9D2E3", "#FF2F4F", "#8E99B0"), "Blush On Purple": ("#2B0B3F", "#FF8AD0", "#FFB9E2", "#FFFFFF"), "Jet On Acid": ("#C6FF2E", "#2A2A34", "#FF2F8E", "#7A7A90"), "Toadstool": ("#5A4632", "#F0452E", "#FFF1D8", "#FFC93B"),
        "Emerald": ("#06140F", "#1FCB7A", "#B8FFD9", "#FFD75E"), "Gold": ("#1A1206", "#FFC23A", "#FFF1C4", "#FF7A3A")}
SET = {"butterfly": "Butterfly", "cherry": "Cherries", "skull": "Skull", "lips": "Lips", "cross": "Cross", "bow": "Bow", "star": "Star", "shroom": "Mushroom", "heart": "Heart", "bolt": "Bolt", "dagger": "Dagger", "flame": "Flame", "eye": "Eye", "spider": "Spider"}


def gem_studs(rng, W, H, pal=None):
    k = _one(rng, "ug_gem", SET)
    name, (bg, *sets) = _look(rng, "ug_c_gem", GEMS)
    size, spark, loose, grit = _dial("lt_weight", 0.45, 1.9), _dial("lt_spikes", 0, 4), _dial("lt_wild", 0, 3), _dial("ug_grit")
    R = Ras(W, H, 560)
    d = Doc(W, H, bg)
    col = dict(zip("abc", sets))
    M = [(part, move(P, 0, 0, 0.8), move(hol, 0, 0, 0.8)) for part, P, hol in motif(k)]
    e0 = R.sdf([p for _, P, _ in M for p in P])
    if len(M) == 1 or k == "skull":
        hol = [h for _, _, q in M[:1] for h in q]
        e0 = np.minimum(e0, -R.sdf(hol)) if hol else e0
    G = R.noise(rng, 0.006)
    if grit > 0.04:                                                           # glue and spray round the stones
        R.put(d, "Plate glue", G * 0.05 * grit + 0.030 + e0, mix(bg, "#000000", 0.35) if luminance(bg) > 0.08 else mix(bg, sets[0], 0.28))
        R.put(d, "Plate glue", G * 0.6 - 0.35 + (e0 + 0.02) * 9, mix(bg, sets[0], 0.45))
    gap = 0.088 * size
    white = k in ("butterfly", "bow", "lips", "star", "heart", "eye")
    kept = []
    for part, P, hol in M:
        c = col[part]
        kept += pave(R, d, P, hol, gap, lambda i, c=c: mix(c, "#FFFFFF", 0.72) if i == 0 and white else mix(c, "#FFFFFF", min(0.45, 0.13 * max(0, i - 1))), rng, round(14 * size), loose)
    from .ugkit import stone
    near = list(kept)
    for _ in range(int(26 * R.ax * R.ay)):                                    # loose stones round it
        x, y = W / 2 + rng.uniform(-0.94, 0.94) * R.ax * R.m, H / 2 + rng.uniform(-0.94, 0.94) * R.ay * R.m
        if all((x - p) ** 2 + (y - q) ** 2 > (0.15 * R.m) ** 2 for p, q in near):
            stone(d, x, y, R.m * rng.choice([0.014, 0.02, 0.028, 0.04]) * size ** 0.5, rng.choice(sets), 0.2)
            near.append((x, y))
    lit = []
    for x, y in rng.sample(kept, len(kept)):
        if len(lit) >= round(6 * spark) or any(math.hypot(x - a, y - b) < R.m * 0.42 / max(1, spark) ** 0.7 for a, b in lit):
            continue
        s = R.m * (0.13, 0.10, 0.08, 0.07, 0.055, 0.05)[len(lit) % 6]
        lit.append((x, y))
        d.add("Stones", Shape(polygon([(x + a * s, y + b * s) for a, b in starp(4, 0.07, soft=1)]), fill="#FFFFFF"))
    wear(d, R, rng, grit, 0.35, False)
    called = {"cherry": "Cherries", "shroom": "Mushroom", "bolt": "Lightning Bolt", "cross": "Gothic Cross", "bow": "Ribbon Bow", "dagger": "Dagger", "flame": "Flame", "eye": "Eye", "spider": "Spider"}.get(k, k.title())
    title = f"Rhinestone {called} in {name}, Bedazzled Crystal Gem Picture, Sparkling Y2K Fashion Graphic, Glamorous Hotfix Stone Design"
    return d, _say("gem_studs", f"Rhinestone {called}", title, [f"Bedazzled {called}", "Crystal Gem Graphic", "Y2K Rhinestone Design"], "A picture set with cut stones, large and small.",
                   ["rhinestone", "bedazzled", "crystal", "gems", "sparkle", "glitter", "y2k", "glamour", "jewels", "diamond", "bling", called.lower()], sets, bg)


# ---------------------------------------------------------------- moths
MOTHS = {"Bone And Blood": ("#0B0A0E", "#EDE3D0", "#2B2420", "#B3121F", "#1D1B24"), "Lilac": ("#1A0F2E", "#D9C7FF", "#33205C", "#FF7ACB", "#2C1B4D"), "Ink On Paper": ("#E8E2D4", "#1B1A1D", "#CFC6B2", "#C2391D", "#D8CFBC"), "Luna Green": ("#0A120C", "#C8E88A", "#1E3318", "#F2F7E0", "#142018"),
         "Black On Red": ("#B5121F", "#140608", "#E8C9B0", "#F6E7D2", "#8E0B17"), "Gold On Navy": ("#0E1430", "#F2C14A", "#3A2A10", "#FF5A2C", "#18204A"), "Wine On Pink": ("#F2A5C0", "#3A0A22", "#F6D3DF", "#FF2E63", "#E88DAE"), "Steel And Orange": ("#101010", "#9FB2C8", "#1C232C", "#FF6A1F", "#1C1C20")}
WINGS = {"round": "Round", "tails": "With long tails", "pointed": "Pointed"}


def night_moth(rng, W, H, pal=None):
    sh = list(WINGS).index(_one(rng, "ug_wing", WINGS))
    name, (bg, bone, dark, hot, moon) = _look(rng, "ug_c_moth", MOTHS)
    marks, torn, grit = _dial("lt_weight", 0.2, 2.6), _dial("lt_wild", 0, 3), _dial("ug_grit")
    m = min(W, H) / 2
    d = Doc(W, H, bg)
    U = lambda x, y: (W / 2 + x * m, H / 2 + y * m)
    d.add("Behind moon", Shape(circle(*U(0, -0.12), m * 0.8), fill=moon))
    for i in range(72):                                         # rays of dots
        a = TAU * i / 72
        for j in range(7 if i % 2 else 4):
            d.add("Behind moon", Shape(circle(*U(math.sin(a) * (0.84 + j * 0.036), -0.12 + math.cos(a) * (0.84 + j * 0.036)), m * 0.0075 * (1 - j * 0.12)), fill=mix(bg, bone, 0.55)))
    R = Ras(W, H, 720)
    fore = curve([(0.05, -0.28), (0.3, -0.5), (0.62, -0.66), (0.92, -0.7 + 0.06 * sh), (0.9, -0.5), (0.8, -0.26), (0.68, -0.02), (0.44, 0.06), (0.1, 0.06)])
    hind = curve([(0.06, -0.02), (0.4, 0.02), (0.64, 0.16), (0.66, 0.42), (0.5, 0.58 + 0.05 * sh), (0.32, 0.56), (0.16, 0.4)] if sh != 1 else [(0.06, -0.02), (0.4, 0.0), (0.62, 0.14), (0.56, 0.38), (0.42, 0.52), (0.46, 0.84), (0.34, 0.92), (0.28, 0.6), (0.13, 0.38)])
    A = np.abs(R.X)
    for P, root, spots in ((hind, (0.05, 0.0), ((0.42, 0.3, 0.085),)), (fore, (0.04, -0.2), ((0.6, -0.4, 0.10), (0.34, -0.2, 0.05)))):
        e = R.sdf(flip([P]))
        k = round(0.026 / R.u)
        off = np.roll(np.roll(e, k, 1), k, 0)                  # the second ink landed beside the first
        R.put(d, "Moth", np.minimum(off, 0.10 + 0.05 * R.noise(rng, 0.0045)), hot)
        R.put(d, "Moth", e + 0.008, bg)
        R.put(d, "Moth", e, bone)
        rr = np.hypot(A - root[0], R.Y - root[1])
        th = np.arctan2(R.Y - root[1], A - root[0])
        wob = 0.018 * torn * np.abs(np.sin(th * 13)) + 0.006 * torn * R.noise(rng, 0.05)
        q = e - 0.03 + wob * 0.8
        put = lambda F, c: R.put(d, "Moth", np.minimum(F, e - 0.004), c)
        put(np.minimum(q, 0.02 + 0.03 * marks - q), dark)                       # scalloped border
        put(np.minimum(q - 0.012, 0.028 - q), hot)
        put(R.noise(rng, 0.0045) * 0.55 - 0.05 - (q - 0.03) * 7, mix(dark, bone, 0.30))    # dusted from the border inwards
        reach = rr[e > 0].max()
        for t, w in ((0.32, 0.03), (0.52, 0.018), (0.60, 0.034)):
            w *= marks
            z = rr - reach * t - 1.4 * wob + 0.02 * np.sin(th * 5)
            put(np.minimum(np.minimum(z, reach * w - z), q - 0.055), mix(dark, bone, 0.25) if w < 0.02 else dark)
        for ring in _over(e - 0.072, 0.0):
            a = np.array(ring + [ring[0]])
            cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))])
            for t in np.arange(0, cum[-1], 0.030 / R.u):
                if cum[-1] * R.u > 0.4:
                    x, y = np.interp(t, cum, a[:, 0]), np.interp(t, cum, a[:, 1])
                    d.add("Moth", Shape(circle(R.back[0] + x * R.s, R.back[1] + y * R.s, m * 0.0052), fill=dark))
        hair = np.sin(th * 95 + 2 * R.noise(rng, 0.1)) - 0.55 - 1.1 * rr / reach   # fur near the body
        put(np.minimum(hair * 0.02, reach * 0.42 - rr), mix(dark, bone, 0.15))
        vein = 0.0042 * (1.3 - rr / reach) - np.abs(np.sin((th + 1.2) * 5.5)) * rr / 5.5
        put(np.minimum(vein, rr - reach * 0.12), dark)
        for x, y, r in spots:
            for s in (-1, 1):
                for f, c in ((1.25, dark), (1.0, hot), (0.72, bone), (0.5, dark)):
                    d.add("Moth", Shape(circle(*U(s * x, y), m * r * f), fill=c))
                d.add("Moth", Shape(circle(*U(s * x - r * 0.2, y - r * 0.18), m * r * 0.15), fill=bone))
    for s in (-1, 1):                                           # feathered feelers
        pts, line = blade(0.03, -0.36, -1.15, 0.5, 0.009, 0.0, 0.32, 0.3)
        for i in range(3, 43, 2):
            x, y, a, _ = line[i]
            ln = 0.075 * math.sin(math.pi * i / 46) ** 0.7
            for q in (-1, 1):
                b = blade(x, y, a + q * 0.95, ln, 0.0045, 0, -q * 0.08, 0.3, 8)[0]
                d.add("Moth", Shape(polygon([U(s * u, w) for u, w in b]), fill=bone))
        d.add("Moth", Shape(polygon([U(s * u, w) for u, w in pts]), fill=bone))
    for i in range(9):                                          # belly
        y = 0.52 - i * 0.062
        r = 0.05 + 0.05 * math.sin(math.pi * min(1, (i + 1.5) / 8.5))
        d.add("Moth", Shape(ellipse(*U(0, y), m * r * 1.08, m * 0.056), fill=bg))
        d.add("Moth", Shape(ellipse(*U(0, y), m * r, m * 0.046), fill=bone if i % 2 else hot))
        d.add("Moth", Shape(ellipse(*U(0, y - 0.012), m * r * 0.8, m * 0.022), fill=mix(bone if i % 2 else hot, dark, 0.45)))
    for ring, (r, c) in enumerate(((0.165, dark), (0.15, bone), (0.115, mix(bone, dark, 0.4)), (0.08, bone))):   # furry chest
        k = 34 - ring * 5
        d.add("Moth", Shape(polygon([U((r if i % 2 else r * 0.76) * math.sin(math.pi * i / k) * 0.86, -0.13 - (r if i % 2 else r * 0.76) * 1.25 * math.cos(math.pi * i / k)) for i in range(2 * k)]), fill=c))
    d.add("Moth", Shape(ellipse(*U(0, -0.325), m * 0.066, m * 0.058), fill=dark))
    for s in (-1, 1):
        d.add("Moth", Shape(circle(*U(s * 0.044, -0.34), m * 0.026), fill=hot))
        d.add("Moth", Shape(circle(*U(s * 0.05, -0.348), m * 0.008), fill="#FFFFFF"))
    for i in range(7):                                          # phases of the moon
        x, y, r = (i - 3) * 0.22, 0.86 if sh != 1 else -0.88, 0.05 if i != 3 else 0.066
        d.add("Behind phases", Shape(circle(*U(x, y), m * r), fill=bone))
        if i != 3:
            q = (1.45, 0.9, 0.42)[abs(i - 3) - 1]
            c = np.minimum(r + 0.002 - np.hypot(R.X - x, R.Y - y), r * 1.02 - np.hypot(R.X - x - (1 if i < 3 else -1) * -r * q, R.Y - y))
            R.put(d, "Behind phases", c, bg)
    for _ in range(int(150 * R.ax * R.ay)):
        x, y = rng.uniform(-0.95, 0.95) * R.ax, rng.uniform(-0.95, 0.95) * R.ay
        if math.hypot(x, y + 0.12) > 1.08 and (abs(y - (0.86 if sh != 1 else -0.88)) > 0.1 or abs(x) > 0.76):
            s = rng.choice([0.01, 0.014, 0.02, 0.045])
            d.add("Behind stars", Shape(polygon([U(x + a * s, y + b * s) for a, b in starp(4, 0.1, soft=1)]), fill=bone))
    if grit > 0.04:
        rough(d, R, rng, 0.004 * min(2.5, grit))
    wear(d, R, rng, grit, 1.1)
    called = ("Moth", "Luna Moth With Long Tails", "Pointed Wing Moth")[sh]
    title = f"Gothic Night {called} with Moon Phases, Mystic Insect with Eye Spots in {name}, Dark Tattoo Flash Print, Occult Celestial Poster Art"
    return d, _say("night_moth", f"Gothic {called}", title, [f"Mystic {called}", "Dark Celestial Insect", "Occult Tattoo Print"], "A large moth with patterned wings before the moon.",
                   ["moth", "insect", "moon", "moon phases", "gothic", "mystic", "occult", "tattoo", "celestial", "wings", "butterfly", "night", "dark"], [bone, hot, dark, moon], bg)


# ---------------------------------------------------------------- beasts
CRAYONS = {"Crayons": ("#F7F3E8", "#17161A", "#FF4B2B", "#2F6BFF", "#FFC21A", "#FF8AC4", "#17A673"), "Neon On Black": ("#17161A", "#F7F3E8", "#C6FF2E", "#FF4FA0", "#38D5FF", "#FF7A1A"), "On Yellow": ("#FFD21F", "#17161A", "#FF3B30", "#FFFFFF", "#2B4BFF", "#FF8AC4"), "Black And Red": ("#E9E2D2", "#17161A", "#17161A", "#D9202E"),
           "Cardboard": ("#C9A77C", "#1A1410", "#F2EDE2", "#1F4E8C", "#D9402A"), "Chalk On Green": ("#0F2A1E", "#F3EFE0", "#F3EFE0", "#FF9EC0", "#FFD84A", "#7FD6FF"), "On Pink": ("#FF5C8A", "#17161A", "#FFE94A", "#FFFFFF", "#5B2BFF"), "Ballpoint": ("#DDE3E8", "#142A8C", "#142A8C", "#FF4B2B")}


def scratch_beasts(rng, W, H, pal=None):
    name, (paper, ink, *inks) = _look(rng, "ug_c_beast", CRAYONS)
    many, mess, thick, grit = _dial("lt_spikes", 0.3, 3), _dial("lt_wild", 0.1, 3), _dial("lt_weight", 0.4, 2.6), _dial("ug_grit")
    n = min(7, max(1, round(rng.choice([1, 2, 2, 3, 3, 3, 4, 4, 5]) * many)))
    d = Doc(W, H, paper)
    cw = min(W, H) / n * 0.95
    cols, rows = max(1, int(W * 0.97 / cw)), max(1, int(H * 0.97 / cw))
    J = lambda a: rng.uniform(-a, a) * mess
    at = [""]                                                                 # the layer of the one that is being drawn

    def line(pts, c, w):
        p = smooth_open([(x + J(cw * 0.011), y + J(cw * 0.011)) for x, y in pts])
        d.add(at[0], Shape(p, stroke=c, width=w))
    last = None
    builds = ['tall', 'wide', 'pear', 'top', 'blob', 'bean']
    rng.shuffle(builds)
    for r in range(rows):
        for q in range(cols):
            at[0] = f"Item {r * cols + q + 1:02d}"
            cx, cy = W / 2 + (q - (cols - 1) / 2) * cw + J(cw * 0.04), H / 2 + (r - (rows - 1) / 2) * cw + J(cw * 0.03)
            c = last = rng.choice([z for z in inks if z != last])
            build = builds[(r * cols + q) % len(builds)]
            bw, bh, taper = {'tall': (0.17, 0.33, 0.1), 'wide': (0.36, 0.17, 0.0), 'pear': (0.27, 0.29, 0.45), 'top': (0.29, 0.27, -0.45), 'blob': (0.29, 0.27, 0.0), 'bean': (0.2, 0.3, 0.25)}[build]
            bw, bh = cw * bw * rng.uniform(0.9, 1.08), cw * bh * rng.uniform(0.9, 1.06)
            k = rng.randrange(7, 11)
            sq = rng.uniform(2, 3.4)
            body = []
            for i in range(k * 2):
                a = TAU * i / (k * 2)
                f = (abs(math.cos(a)) ** sq + abs(math.sin(a)) ** sq) ** (-1 / sq) * rng.uniform(0.86, 1.1)
                body.append((cx + bw * f * math.cos(a) * (1 + taper * math.sin(a)), cy + bh * f * math.sin(a)))
            shp = np.array(curve(body, 6))
            w = cw * 0.017 * thick
            # scribbled fill: one line there and back, a little over the edge
            ang = rng.uniform(-0.9, 0.9)
            ca, sa = math.cos(ang), math.sin(ang)
            rot = np.stack([(shp[:, 0] - cx) * ca + (shp[:, 1] - cy) * sa, -(shp[:, 0] - cx) * sa + (shp[:, 1] - cy) * ca], 1)
            zz, y, side = [], rot[:, 1].min() + cw * 0.01, 0
            while y < rot[:, 1].max():
                a, b = rot, np.roll(rot, -1, 0)
                hit = (a[:, 1] > y) != (b[:, 1] > y)
                xs = a[hit, 0] + (y - a[hit, 1]) / (b[hit, 1] - a[hit, 1]) * (b[hit, 0] - a[hit, 0])
                if len(xs) > 1:
                    x = (xs.min() if side else xs.max()) + J(cw * 0.045)
                    zz.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
                    side ^= 1
                y += cw * rng.uniform(0.011, 0.019)
            if len(zz) > 3:
                p = Path().M(*zz[0])
                for x, y in zz[1:]:
                    p.L(x, y)
                d.add(at[0], Shape(p, stroke=c, width=w * 1.25))
            legs = rng.choice([2, 2, 4, 5, 8])
            for i in range(legs):
                x = cx + bw * 0.75 * ((i + 0.5) / legs * 2 - 1)
                y1 = cy + bh * 0.85
                y2 = y1 + cw * rng.uniform(0.09, 0.16)
                line([(x, y1), (x + J(cw * 0.03), (y1 + y2) / 2), (x + J(cw * 0.02), y2), (x + cw * 0.045, y2 + J(cw * 0.012))], ink, w)
            for s in (-1, 1):                                   # arms
                hy = cy + J(bh * 0.4)
                dy = rng.choice([-1, -1, 1])
                hx = cx + s * (bw + cw * 0.12)
                line([(cx + s * bw * 0.92, hy), (cx + s * (bw + cw * 0.05), hy + J(cw * 0.05)), (hx, hy + dy * cw * 0.09)], ink, w)
                for f in (-0.6, 0, 0.6):
                    a = math.atan2(dy, s * 0.6) + f
                    line([(hx, hy + dy * cw * 0.09), (hx + math.cos(a) * cw * 0.045, hy + dy * cw * 0.09 + math.sin(a) * cw * 0.045)], ink, w)
            mark = rng.choice(['spots', 'stripes', 'none', 'patch'])
            if mark == 'spots':
                for _ in range(5):
                    d.add(at[0], Shape(circle(cx + J(bw * 0.55), cy + bh * rng.uniform(0.1, 0.7), cw * rng.uniform(0.012, 0.024)), fill=mix(c, "#17161A", 0.45)))
            elif mark == 'stripes':
                for i in range(3):
                    yy = cy + bh * (0.45 + 0.17 * i)
                    line([(cx - bw * 0.6, yy), (cx - bw * 0.2, yy + J(bh * 0.09)), (cx + bw * 0.2, yy + J(bh * 0.09)), (cx + bw * 0.6, yy)], mix(c, "#17161A", 0.45), w)
            elif mark == 'patch':
                x, yy = cx + rng.choice([-1, 1]) * bw * 0.45, cy + bh * 0.62
                for a, b in (((-1, -1), (1, 1)), ((1, -1), (-1, 1))):
                    line([(x + a[0] * cw * 0.02, yy + a[1] * cw * 0.02), (x + b[0] * cw * 0.02, yy + b[1] * cw * 0.02)], ink, w)
            for _ in range(3):                                  # the outline, drawn twice
                p = smooth_closed([(x + J(cw * 0.019), y + J(cw * 0.019)) for x, y in body])
                d.add(at[0], Shape(p, stroke=ink, width=w))
            top = rng.choice(["hair", "horns", "ears", "crown", "antenna", "mohawk", "halo", "bow", "bald"])
            ty = cy - bh * 0.9
            if top == "hair":
                for i in range(9):
                    x = cx + bw * 0.6 * (i / 4 - 1)
                    line([(x, ty), (x + J(cw * 0.03), ty - cw * rng.uniform(0.04, 0.1)), (x + J(cw * 0.05), ty - cw * rng.uniform(0.09, 0.15))], ink, w)
            elif top == "crown":
                p = [(cx + bw * 0.5 * (i / 3 - 1), ty - cw * (0.03 if i % 2 == 0 else 0.13) + J(cw * 0.01)) for i in range(7)]
                d.add(at[0], Shape(polygon(p + [(cx + bw * 0.45, ty + cw * 0.02), (cx - bw * 0.45, ty + cw * 0.02)]), fill=paper, stroke=ink, width=w))
            elif top == "mohawk":
                for i in range(7):
                    x = cx + bw * 0.42 * (i / 3 - 1)
                    ln = cw * (0.17 - 0.03 * abs(i - 3))
                    d.add(at[0], Shape(polygon([(x - cw * 0.018, ty + cw * 0.03), (x + J(cw * 0.02), ty - ln), (x + cw * 0.022, ty + cw * 0.03)]), fill=rng.choice(inks), stroke=ink, width=w * 0.8))
            elif top == "halo":
                for _ in range(2):
                    p = smooth_closed([(cx + bw * 0.5 * math.cos(TAU * i / 9) + J(cw * 0.008), ty - cw * 0.08 + cw * 0.028 * math.sin(TAU * i / 9) + J(cw * 0.006)) for i in range(9)])
                    d.add(at[0], Shape(p, stroke=inks[-1], width=w * 1.2))
            elif top == "bow":
                for s in (-1, 1):
                    d.add(at[0], Shape(polygon([(cx, ty), (cx + s * cw * 0.10, ty - cw * 0.055), (cx + s * cw * 0.10, ty + cw * 0.05)]), fill=rng.choice(inks), stroke=ink, width=w))
                d.add(at[0], Shape(circle(cx, ty, cw * 0.02), fill=paper, stroke=ink, width=w))
            elif top == "bald":
                pass
            elif top == "antenna":
                for s in (-1, 1):
                    line([(cx + s * bw * 0.25, ty), (cx + s * bw * 0.3 + J(9), ty - cw * 0.07), (cx + s * bw * 0.55, ty - cw * 0.12)], ink, w)
                    d.add(at[0], Shape(circle(cx + s * bw * 0.55, ty - cw * 0.12, cw * 0.022), fill=c, stroke=ink, width=w))
            else:
                for s in (-1, 1):
                    h = cw * (0.15 if top == "horns" else 0.17)
                    wd = bw * (0.16 if top == "horns" else 0.24)
                    x = cx + s * bw * 0.55
                    pts = [(x - wd, ty + cw * 0.03), (x + s * wd * (1.2 if top == "horns" else 0.1), ty - h), (x + wd, ty + cw * 0.05)]
                    d.add(at[0], Shape(polygon(pts), fill=paper, stroke=ink, width=w))
            ne = rng.choice([1, 2, 2, 2, 3, 5])
            prop = rng.choice([None, None, 'skate', 'smoke', 'chain', 'boots', 'sign'])
            if prop == 'skate':
                yy = cy + bh * 0.85 + cw * 0.15
                line([(cx - bw * 1.1, yy - cw * 0.02), (cx - bw * 0.8, yy), (cx + bw * 0.8, yy), (cx + bw * 1.1, yy - cw * 0.02)], ink, w * 1.6)
                for s in (-1, 1):
                    d.add(at[0], Shape(circle(cx + s * bw * 0.6, yy + cw * 0.028, cw * 0.02), fill=rng.choice(inks), stroke=ink, width=w))
            elif prop == 'chain':
                for i in range(9):
                    a = math.pi * (0.12 + 0.76 * i / 8)
                    d.add(at[0], Shape(circle(cx + bw * 0.72 * math.cos(a), cy + bh * 0.30 + bh * 0.42 * math.sin(a), cw * 0.013), fill='#FFC21A', stroke='#17161A', width=w * 0.7))
            elif prop == 'sign':
                sx = cx + bw + cw * 0.13
                d.add(at[0], Shape(polygon([(sx - cw * 0.07 + J(6), cy - bh - cw * 0.02), (sx + cw * 0.07, cy - bh + J(8)), (sx + cw * 0.065, cy - bh + cw * 0.10), (sx - cw * 0.07, cy - bh + cw * 0.09)]), fill=paper, stroke=ink, width=w))
                line([(sx, cy - bh + cw * 0.10), (sx + J(5), cy), (sx, cy + bh * 0.3)], ink, w)
                line([(sx - cw * 0.03, cy - bh + cw * 0.02), (sx + cw * 0.03, cy - bh + cw * 0.07)], inks[0], w)
                line([(sx + cw * 0.03, cy - bh + cw * 0.02), (sx - cw * 0.03, cy - bh + cw * 0.07)], inks[0], w)
            for i in range(ne):
                x, y = cx + bw * 0.42 * (2 * (i + 0.5) / ne - 1) * (1 if ne > 1 else 0) * 1.1, cy - bh * 0.28 + J(bh * 0.14)
                er = cw * rng.uniform(0.035, 0.066)
                d.add(at[0], Shape(smooth_closed([(x + er * rng.uniform(0.85, 1.12) * math.cos(TAU * t / 8), y + er * rng.uniform(0.85, 1.12) * math.sin(TAU * t / 8)) for t in range(8)]), fill="#FFFFFF", stroke="#17161A", width=w))
                d.add(at[0], Shape(circle(x + J(er * 0.35), y + J(er * 0.35), er * rng.uniform(0.25, 0.42)), fill="#17161A"))
            my, mw = cy + bh * 0.38, bw * rng.uniform(0.35, 0.65)
            if rng.random() < 0.6:                              # a mouth full of bad teeth
                mh = bh * rng.uniform(0.2, 0.34)
                d.add(at[0], Shape(smooth_closed([(cx - mw, my), (cx - mw * 0.4, my - mh * 0.6), (cx + mw * 0.4, my - mh * 0.5), (cx + mw, my + J(mh * 0.3)), (cx + mw * 0.4, my + mh), (cx - mw * 0.5, my + mh)]), fill="#17161A", stroke="#17161A", width=w))
                for i in range(5):
                    x = cx + mw * 0.66 * (i / 2 - 1)
                    if rng.random() < 0.8:
                        s = 1 if i % 2 else -1
                        by = my - mh * 0.42 if s < 0 else my + mh * 0.8
                        d.add(at[0], Shape(polygon([(x - mw * 0.13, by), (x + mw * 0.13, by), (x + J(mw * 0.08), by - s * mh * rng.uniform(0.4, 0.75))]), fill="#FFFFFF"))
                if rng.random() < 0.5:                          # and a tongue
                    tx, tl = cx + mw * 0.2, bh * rng.uniform(0.3, 0.5)
                    d.add(at[0], Shape(smooth_closed([(tx - mw * 0.18, my + mh * 0.5), (tx + mw * 0.2, my + mh * 0.5), (tx + mw * 0.24, my + mh * 0.5 + tl), (tx, my + mh * 0.5 + tl * 1.15), (tx - mw * 0.16, my + mh * 0.5 + tl * 0.9)]), fill="#FF6F91", stroke="#17161A", width=w * 0.8))
            else:
                line([(cx - mw, my + J(bh * 0.1)), (cx - mw * 0.5, my + J(bh * 0.2)), (cx, my + J(bh * 0.15)), (cx + mw * 0.5, my + J(bh * 0.2)), (cx + mw, my + J(bh * 0.1))], "#17161A" , w * 1.2)
    wear(d, Ras(W, H, 640), rng, grit, 1.1)
    title = f"Funny Ugly Little Monsters, Badly Drawn Doodle Creatures with Scribbled Colors, Weird Hand Drawn Characters in {name}, Naive Punk Zine Art"
    return d, _say("scratch_beasts", "Ugly Little Monsters", title, ["Badly Drawn Monsters", "Weird Doodle Creatures", "Naive Scribble Characters"], "Little beasts drawn badly on purpose, every one different.",
                   ["monster", "monsters", "doodle", "scribble", "funny", "ugly", "weird", "hand drawn", "naive", "crayon", "creature", "character", "kids drawing"], [ink] + inks, paper)


# ---------------------------------------------------------------- charms
TRAYS = {"Mixed On Paper": ("#EDEBE6", "#B9B4A9", "mix"), "Metal On Black": ("#0C0C10", "#34343E", "chrome"), "Candy On Pink": ("#FFC9E3", "#F08CBC", "jelly"), "Metal On Red": ("#C9142B", "#8E0B1B", "chrome"), "Candy On Midnight": ("#161226", "#3A3160", "jelly"), "Mixed On Acid": ("#C6FF2E", "#93C41A", "mix"),
         "Metal On Khaki": ("#B9A98C", "#8F8064", "chrome"), "Candy On Blue": ("#2B4BFF", "#1B2FB0", "jelly"), "Mixed On Violet": ("#5B2BFF", "#3E17C4", "mix"), "Metal On Pink": ("#FF9CC8", "#E070A4", "chrome")}
LAID = {"grid": "In a grid", "rows": "In rows", "ring": "Round one large", "heap": "In a heap", "close": "Close up"}
CHARMS = ["heart", "star", "cross", "butterfly", "cherry", "skull", "bolt", "bow", "flower", "key", "moon", "tooth", "shroom", "lips", "glint", "dice", "lock", "eye", "ghost", "bat", "dagger", "flame", "planet", "pill", "clover", "smile", "spider", "chain", "rose"]


def charm_tray(rng, W, H, pal=None):
    plan = _one(rng, "ug_laid", LAID)
    name, (bg, line, mode) = _look(rng, "ug_c_tray", TRAYS)
    size, lean, grit = _dial("lt_weight", 0.5, 1.5), _dial("lt_wild", 0, 4), _dial("ug_grit")
    d = Doc(W, H, bg)
    page = Ras(W, H, 900)
    m, ax, ay = page.m, page.ax, page.ay
    names = list(CHARMS)
    rng.shuffle(names)
    jel = ["#FF3E8A", "#7A4BFF", "#19BFFF", "#A6E014", "#FF7A1A", "#FF2F3D"]
    J = lambda a: rng.uniform(-a, a) * lean
    spots = []                                                                # x, y, room, turn
    if plan == "grid":
        c = 1.84 / rng.choice([3, 4, 4])
        cols, rows = max(1, int((2 * ax - 0.12) / c)), max(1, int((2 * ay - 0.12) / c))
        X0, Y0 = -cols * c / 2, -rows * c / 2
        spots = [(X0 + (i + 0.5) * c, Y0 + (j + 0.5) * c, c, J(0.28)) for j in range(rows) for i in range(cols)]
        t = m * 0.022
        for i in range(cols + 1):
            for j in range(rows + 1):
                x, y = W / 2 + (X0 + i * c) * m, H / 2 + (Y0 + j * c) * m
                d.add("Behind marks", Shape(Path().M(x - t, y).L(x + t, y).M(x, y - t).L(x, y + t), stroke=line, width=m * 0.005, cap="butt"))
    elif plan == "ring":                                                      # a bracelet of charms round one large one
        spots = [(0, 0, 1.02, J(0.1))] + [(0.76 * math.sin(TAU * i / 12), -0.76 * math.cos(TAU * i / 12), 0.36, TAU * i / 12) for i in range(12)]
        for i in range(84):
            a = TAU * i / 84
            if min((a / TAU * 12) % 1, 1 - (a / TAU * 12) % 1) > 0.33:
                d.add("Behind marks", Shape(circle(W / 2 + 0.76 * m * math.sin(a), H / 2 - 0.76 * m * math.cos(a), m * 0.017), fill=mix(line, "#FFFFFF", 0.55)))
    elif plan == "close":
        spots = [(-0.40, -0.36, 1.05, J(0.2)), (0.44, 0.38, 1.05, J(0.2)), (0.52, -0.52, 0.62, J(0.2)), (-0.54, 0.54, 0.62, J(0.2))]
        for s in (-1, 1):
            for i in range(3):
                q = (s * (1.12 + 0.26 * (i % 2)), -0.62 + 0.62 * i, 0.56, J(0.2)) if ax > ay else (-0.62 + 0.62 * i, s * (1.18 + 0.2 * (i % 2)), 0.56, J(0.2))
                if abs(q[0]) + 0.26 < ax and abs(q[1]) + 0.26 < ay:
                    spots.append(q)
    elif plan == "rows":                                                      # brick rows, running off the page
        for j in range(int(ay / 0.46) + 2):
            for i in range(int(ax / 0.5) + 2):
                for sx in ((-1, 1) if i or j % 2 else (1,)):
                    for sy in ((-1, 1) if j else (1,)):
                        x, y = sx * (0.5 * i + (0.25 if j % 2 else 0)), sy * 0.46 * j
                        if abs(x) < ax + 0.2 and abs(y) < ay + 0.2 and all(abs(x - a) + abs(y - b) > 0.1 for a, b, *_ in spots):
                            spots.append((x, y, 0.47, 0.35 * (-1) ** (i + j) * min(2, lean)))
    else:                                                                     # a heap
        for _ in range(int(900 * ax * ay)):
            t = (rng.uniform(-ax, ax), rng.uniform(-ay, ay), rng.choice([0.40, 0.52, 0.66]), rng.uniform(-3, 3))
            if all(math.hypot(t[0] - a[0], t[1] - a[1]) > (t[2] + a[2]) * 0.34 for a in spots):
                spots.append(t)
        spots.sort(key=lambda t: t[2])
    for q, (cx, cy, cell, r) in enumerate(spots):
        k = names[q % len(names)]
        R = page.window(cx, cy, cell * 0.62 * max(1, size))
        s = cell * (0.46 if plan == "heap" else 0.40) * size
        if R.nx < 12 or R.ny < 12:
            continue
        item = f"Item {q + 1:02d} {k}"
        parts = motif(k)
        e0 = R.sdf(move([p for _, P, _ in parts for p in P], cx + 0.012, cy + 0.02, s, r))
        hol = [h for _, _, q2 in parts for h in q2]
        if hol:
            e0 = np.minimum(e0, -R.sdf(move(hol, cx + 0.012, cy + 0.02, s, r)))
        G = R.noise(rng, 0.0035)
        R.put(d, "Behind shadows", e0 + 0.008, mix(bg, "#000000", 0.35 if luminance(bg) > 0.05 else 0.75))
        if grit > 0.04:
            R.put(d, "Behind shadows", G * 0.5 * min(1.5, grit) - 0.15 + (e0 + 0.02) * 16, mix(bg, "#000000", 0.6))
        base = rng.choice(jel)
        met = rng.choice(["Silver", "Silver", "Oil", "Gold", "Acid", "Violet"]) if mode == "chrome" else rng.choice(["Silver", "Oil"])
        shiny = mode == "chrome" or mode == "mix" and q % 2 == 0
        for u, (part, P, hol) in enumerate(parts):
            e = R.sdf(move(P, cx, cy, s, r))
            if hol:
                e = np.minimum(e, -R.sdf(move(hol, cx, cy, s, r)))
            e = R.blur(e, 0.0035)
            if e.max() <= 0.004:
                continue
            rad = min(cell * 0.26, max(0.02, float(e.max()) * 1.02))
            R.put(d, item, e + 0.006, "#0A0A12" if shiny else mix(base, "#14001E", 0.72))
            if shiny:
                metal(R, d, item, e, rad, met, G * 0.10 * grit, 0.02, 11, q)
            else:
                jelly(R, d, item, e, rad, base if part == "a" else jel[(jel.index(base) + 2 + u) % 6], G * 0.16 * grit)
    wear(d, page, rng, grit, 0.55, False)
    title = f"Shiny Y2K Charms and Trinkets in {name}, Glossy Skull, Heart, Star, Butterfly and Cross Icons, Airbrushed Chrome and Jelly Collection, Retro Sticker Style"
    return d, _say("charm_tray", "Y2K Charm Collection", title, ["Chrome And Jelly Charms", "Y2K Trinket Collection", "Glossy Charm Set"], "Little charms of metal and clear plastic.",
                   ["charms", "trinkets", "y2k", "chrome", "jelly", "glossy", "icons", "collection", "sticker", "skull", "heart", "star", "2000s"], jel[:5], bg)


STYLES = {"cyber_sigil": "Cyber sigils (thorny emblems)", "chrome_thorns": "Chrome thorns (liquid metal emblems)", "ink_bleed": "Bleeding ink signs", "lick_flames": "Hot rod flames, burning hearts", "wire_hearts": "Barbed wire hearts, crosses and stars",
          "heat_vision": "Heat camera (people, hands, crowds)", "copy_drag": "Dragged photocopies (skulls, hands, heads)", "gem_studs": "Rhinestone pictures", "night_moth": "Night moths with the moon", "scratch_beasts": "Ugly little beasts", "charm_tray": "Trays of shiny charms",
          "head_forms": "3D heads from toy bricks, dots, lines ..", "head_wild": "Surreal 3D heads (chrome, half skull, melting ..)", "head_many": "Many 3D heads (pop art grid, echo)", "head_drank": "Syrup poured over a 3D head",
          "head_odd": "Abstract portraits of the 3D head (cubist, totem, twisted ..)",
          "head_dream": "Dream portraits of the 3D head (cage, flower, stained glass ..)",
          "head_trip": "Trippy portraits of the 3D head (horns, city, torn posters ..)",
          "head_flow": "3D head in the wind, as a map or in stripes",
          "hand_odd": "Abstract hands (cubist, neon, stained glass ..)"}
from .headart import MADE, SEEN as VIEWS, TOYS, INKED, head_forms  # noqa: E402,F401
from .headpour import CAST, ROOM, head_drank  # noqa: E402,F401
from .headwild import HUES, MANY, WILD, head_many, head_wild  # noqa: E402,F401
from .headodd import ODD, head_odd  # noqa: E402,F401
from .headdream import DREAM, head_dream  # noqa: E402,F401
from .headtrip import TRIP, head_trip  # noqa: E402,F401
from .headflow import FLOW, FLOWS, head_flow  # noqa: E402,F401
from .handart import HANDS, SIDES, SIGNED, WHO, hand_odd  # noqa: E402,F401
GENERATORS = {k: globals()[k] for k in STYLES}

_EMBLEM = (("lt_spikes", "Spikes"), ("lt_wings", "Horns & wings"), ("lt_weight", "Thickness"), ("lt_drips", "Drips"), ("lt_wild", "Wildness"))
_GRIT = ("ug_grit", "Grit")
DIALS = {"cyber_sigil": _EMBLEM + (_GRIT,), "chrome_thorns": _EMBLEM + (_GRIT,), "ink_bleed": _EMBLEM + (("ug_bleed", "Bleed"), _GRIT),
         "lick_flames": (("lt_wings", "Length"), ("lt_spikes", "How many"), ("lt_weight", "Thickness"), ("ug_curl", "Curl"), ("lt_wild", "Wildness"), _GRIT),
         "wire_hearts": (("lt_spikes", "How many barbs"), ("lt_wings", "Barb length"), ("lt_weight", "Wire thickness"), ("lt_drips", "Rose size"), ("lt_wild", "Bent wire"), _GRIT),
         "heat_vision": (("lt_spikes", "How many people"), ("lt_weight", "Heat"), ("lt_wild", "Slipped lines"), ("ug_grit", "Camera noise")), "copy_drag": (("lt_wild", "Drag"), ("lt_weight", "Darkness"), _GRIT),
         "gem_studs": (("lt_weight", "Stone size"), ("lt_spikes", "Sparkle"), ("lt_wild", "Loose stones"), _GRIT), "night_moth": (("lt_weight", "Markings"), ("lt_wild", "Torn edges"), _GRIT),
         "scratch_beasts": (("lt_spikes", "How many"), ("lt_weight", "Line thickness"), ("lt_wild", "Messiness"), _GRIT), "charm_tray": (("lt_weight", "Charm size"), ("lt_wild", "Tilt"), _GRIT), "head_forms": (("lt_weight", "Size and thickness"), _GRIT),
         "head_wild": (("lt_wild", "How far it goes"), ("lt_weight", "Size"), _GRIT), "head_many": (("lt_wild", "How far they go"), _GRIT), "head_drank": (("lt_weight", "Size"),), "head_odd": (("lt_wild", "How far it goes"), ("lt_weight", "Size"), _GRIT), "head_dream": (("lt_wild", "How far it goes"), ("lt_weight", "Size"), _GRIT), "head_trip": (("lt_wild", "How far it goes"), ("lt_weight", "Size"), _GRIT),
         "head_flow": (("lt_wild", "How far it goes"), ("lt_weight", "Dots and lines"), _GRIT),
         "hand_odd": (("lt_wild", "How far it goes"), ("lt_weight", "Size"), _GRIT)}
ALL_DIALS = _EMBLEM + (("ug_bleed", "Bleed"), ("ug_curl", "Curl"), _GRIT)                    # for the category as a whole

_all = lambda names: {"auto": "Random", **names}
_cols = lambda key, table: (key, "Colors", {"auto": "Random", **{n: n for n in table}})
_HEAD = ("ug_head", "Which head", {"auto": S.HEADS["ultimate"], **{k: v for k, v in S.HEADS.items() if k != "ultimate"}})
_SEEN, _DARK = ("ug_view", "Turned", _all(VIEWS)), ("ug_glasses", "Glasses", {"auto": "Random", "on": "Sunglasses", "clear": "Clear glasses", "off": "No"})
_NECK = ("ug_neck", "Neck and shoulders", {"auto": "Random", "on": "With neck and shoulders", "off": "Just the head"})
_HAIR, _BROW = ("ug_grown", "Hair and beard (heads)", _all(GROWN)), ("ug_brow", "Eyebrows (heads)", BROWS)
OPTIONS = (
    (("cyber_sigil",), [("ug_plan", "Shape", _all(PLANS)), _cols("ug_c_sigil", SIGIL)]), (("chrome_thorns",), [("ug_plan", "Shape", _all(PLANS)), _cols("ug_c_chrome", METALS)]), (("ink_bleed",), [("ug_sign", "Shape", _all(SIGNS)), _cols("ug_c_ink", INKS)]),
    (("lick_flames",), [("ug_fire", "Layout", _all(BLAZES)), _cols("ug_c_fire", FIRES)]), (("wire_hearts",), [("ug_wire", "Shape", _all(BENDS)), _cols("ug_c_wire", WIRES)]), (("heat_vision",), [("ug_seen", "What is seen", _all(SEEN)), ("ug_grown", "Hair and beard (heads)", _all(GROWN)), ("ug_brow", "Eyebrows (heads)", BROWS), _HEAD, _cols("ug_c_heat", HEAT)]),
    (("copy_drag",), [("ug_copied", "What is copied", _all(COPIED)), ("ug_grown", "Hair and beard (heads)", _all(GROWN)), ("ug_brow", "Eyebrows (heads)", BROWS), _HEAD, _cols("ug_c_copy", COPIES)]), (("gem_studs",), [("ug_gem", "Picture", _all(SET)), _cols("ug_c_gem", GEMS)]), (("night_moth",), [("ug_wing", "Wings", _all(WINGS)), _cols("ug_c_moth", MOTHS)]),
    (("scratch_beasts",), [_cols("ug_c_beast", CRAYONS)]), (("charm_tray",), [("ug_laid", "Laid out", _all(LAID)), _cols("ug_c_tray", TRAYS)]),
    (("head_forms",), [("ug_made", "Made of", _all(MADE)), ("ug_view", "Turned", _all(VIEWS)), _NECK, ("ug_glasses", "Glasses", {"auto": "Random", "on": "Sunglasses", "clear": "Clear glasses", "off": "No"}), ("ug_grown", "Hair and beard (heads)", _all(GROWN)), ("ug_brow", "Eyebrows (heads)", BROWS), _HEAD, _cols("ug_c_toy", TOYS), _cols("ug_c_form", INKED)]),
    (("head_wild",), [("ug_wild", "What happens to it", _all(WILD)), _SEEN, _NECK, _DARK, _HAIR, _BROW, _HEAD, _cols("ug_c_wild", HUES)]),
    (("head_odd",), [("ug_odd", "Which way", _all(ODD)), _SEEN, _NECK, _DARK, _HAIR, _BROW, _HEAD, _cols("ug_c_wild", HUES)]),
    (("head_dream",), [("ug_dream", "Which way", _all(DREAM)), _SEEN, _NECK, _DARK, _HAIR, _BROW, _HEAD, _cols("ug_c_wild", HUES)]),
    (("head_trip",), [("ug_trip", "Which way", _all(TRIP)), _SEEN, _NECK, _DARK, _HAIR, _BROW, _HEAD, _cols("ug_c_wild", HUES)]),
    (("head_flow",), [("ug_flow", "Which way", _all(FLOW)), _SEEN, _NECK, _DARK, _HAIR, _BROW, _HEAD, _cols("ug_c_flow", FLOWS)]),
    (("hand_palm", "hand_love", "hand_spa", "hand_ai", "hand_scan"), [("ug_who", "Whose hand", WHO)]),
    (("hand_dither", "hand_poster"), [("ug_who", "Whose hand", WHO), ("ug_gesture", "Hand sign", SIGNED)]),
    (("hand_odd",), [("ug_hand", "Which way", _all(HANDS)), ("ug_who", "Whose hand", WHO), ("ug_gesture", "Hand sign", SIGNED), ("ug_side", "Side", SIDES), _cols("ug_c_wild", HUES)]),
    (("head_many",), [("ug_many", "Laid out", _all(MANY)), _SEEN, _NECK, _DARK, _HAIR, _BROW, _HEAD, _cols("ug_c_wild", HUES)]),
    (("head_drank",), [("hp_cast", "The head is", _all(CAST)), ("bl_drank", "Syrup: color", drank.COLOURS), ("bl_blobs", "Syrup: how heavy", drank.BLOBS), ("bl_drips", "Syrup: how far it runs", drank.FAR), ("bl_cups", "The cup", drank.CUPS), ("bl_pours", "In videos", drank.SHOW), ("hp_room", "Background", _all(ROOM)), ("bl_balls", "Hovering round it", orbs.KINDS), _SEEN, _DARK, _HAIR, _BROW, _HEAD]),
)
KEYS = sorted({row[0] for _, rows in OPTIONS for row in rows})
from . import skullart as _sk  # noqa: E402
STYLES.update(_sk.STYLES)
GENERATORS.update(_sk.GENERATORS)
OPTIONS += _sk.OPTIONS
