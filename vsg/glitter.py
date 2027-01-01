"""Glitter graphics of the two thousands, as they stood on everybody's profile page: a few hundred points, 256 colours, three frames. Letters full of glitter with a rail of
chrome, comments with a frayed silver border, stars that blink; and the black and neon side of it. Type a word (params.word); a / starts a new line.
The pictures are painted small (gifkit.py) and every point becomes a square of the vector file."""
import functools
import math
import random

import numpy as np
from PIL import Image

from . import anim, params
from . import gifbones as bones
from . import gifkit as K
from .core import Doc, Path, Shape

TAU = math.tau
RAMP = {"auto": "Random", "pink": "Baby pink", "hot": "Hot pink", "purple": "Purple", "aqua": "Aqua", "blue": "Blue", "red": "Red", "lime": "Lime", "gold": "Gold", "silver": "Silver", "orange": "Orange", "black": "Black", "rainbow": "Rainbow"}
FILL = {"auto": "Random", "glitter": "Glitter", "noise": "Diamond static", "pave": "Small diamonds, set close", "halves": "Half diamonds, half gold", "gel": "Glossy gel", "hatch": "Fine stripes", "plaid": "Little squares", "dots": "Blinking dots", "feathers": "Scratched hair", "leopard": "Leopard", "rainbow": "Rainbow glitter", "fire": "Pixel fire"}
EDGE = {"auto": "Random", "ragged": "Frayed silver glitter", "triple": "Black, white and glitter", "iced": "Gold rim on a deep block", "icedsilver": "Silver rim on a deep block", "stones": "Rim of stones on a deep block", "chrome": "A rail of chrome", "gold": "A rail of gold", "neon": "Neon glow", "white": "White and black", "thin": "Only a thin line", "fire": "On fire (pixel flames)"}
FONT = {"auto": "Random", "shrikhand": "Fat italic", "lobster": "Script", "pacifico": "Round script", "fredoka": "Bubbly", "permanent_marker": "Marker", "abril": "Fat serif", "bebas": "Tall", "arvo": "Slab", "blackletter": "Old English", "pixel": "Pixels", "amatic": "Skinny, hand drawn", "montserrat_bold": "Wide", "curly": "Curly and spooky", "scratchy": "Scratched with a pen", "pen": "Felt pen", "monster": "Monster movie", "mixed": "Cut out letters", "crooked": "Crooked", "diner": "Diner sign", "chewy": "Chewy", "candy": "Candy shop", "tag": "Graffiti tag", "pirate": "Pirate", "rocker": "Rock band"}
BACK = {"auto": "Random", "black": "Black", "white": "White", "sparks": "A cloud of sparks", "tiles": "Little pictures, tiled", "leopard": "Leopard", "checker": "Checkerboard", "smoke": "Red lines of smoke", "glitter": "All glitter", "fade": "A fade of color", "stripes": "Stripes", "metal": "Brushed metal", "cash": "Raining money", "fire": "Pixel fire from below"}
SIZE = {"auto": "As it was (270 points)", "fine": "Finer (400)", "coarse": "Coarser (180)", "huge": "Huge points (120)"}
LOOP = {"auto": "Three frames, as it was (fire: twelve)", "two": "Two frames (flickers most)", "six": "Six frames (softer)", "twelve": "Twelve frames (smooth)"}
BURNS = {"auto": "Random", "fire": "Fire", "blue": "Blue gas", "green": "Toxic green", "purple": "Purple", "pink": "Hot pink", "white": "Ghostly white"}
RATE = {"auto": "10 pictures a second", "slow": "5 a second", "fast": "15 a second"}
PICS = {"auto": "Random", **K.NAMES}
OPTIONS = ((("glit_name", "glit_love", "glit_cute", "glit_script", "glit_pic", "glit_wall", "glit_mosaic", "glit_page", "emo_words", "emo_bones", "emo_talk", "emo_heart", "emo_neon", "emo_strip", "glit_fire", "emo_fire"),
            [("gl_ramp", "Color", RAMP), ("gl_ramp2", "Second color", RAMP), ("gl_fill", "The letters are", FILL), ("gl_edge", "Round the letters", EDGE), ("gl_font", "Letters", FONT), ("gl_back", "Background", BACK), ("gl_burn", "Color of the fire", BURNS), ("gl_pic", "Picture", PICS), ("gl_px", "Size of the pixels", SIZE),
             ("gl_loop", "The loop", LOOP), ("gl_rate", "Speed in videos", RATE)]),)
SWEET = [q.strip() for q in """CUTIE PIE, HEY HOTTIE, HUGS N KISSES, SWEET DREAMS, THANKS 4 THE ADD, MISS YOU, XOXO, HAPPY FRIDAY, BEST FRIENDS, SPOILED ROTTEN, TOO CUTE, DRAMA QUEEN, SASSY, GLITTER GIRL, ROCK STAR, GOOD MORNING,
HAVE A GREAT WEEK, SHOWIN SOME LOVE, TTYL, BRB, OMG, DREAMER, ANGEL, BAD KITTY, 100% ME, UR THE BEST, LUV YA, STAY COOL, SUGAR RUSH, CAN U NOT, BIG HUGS, GET WELL SOON, HAPPY MONDAY, WHAT EVER,
STOPPED BY TO SAY HI, PC4PC, W/B PLZ, ADD ME, COMMENT MY PIC, SIGN MY GUESTBOOK, TOP 8, UR IN MY TOP 8, ROFL, LMAO, LYLAS, BFFL, GTG, L8R SK8R, G2G BYE, NVM, JK JK, TTFN, W00T, LOLZ, OMGZ, PWNED, N00B, ASL, AFK,
AWAY MESSAGE, NEW LAYOUT, CODES N LAYOUTS, CUSTOM CURSOR, NOW PLAYING, BULLETIN, REPOST THIS, FORWARD OR BAD LUCK, CHAIN LETTER, MOOD HYPER, SINGLE N LOVIN IT, ITS COMPLICATED, TAKEN, HES MINE, SHES MINE,
MY BOO, HEARTBREAKER, TOTALLY RANDOM, LIKE WHATEVER, AS IF, TALK 2 THE HAND, DONT HATE, HATERS MAKE ME FAMOUS, DIVA, PRINCESS, BRAT, SPOILED, FLIRT, CLASSY N SASSY, SMILE, STAY SWEET, BUBBLEGUM, LIP GLOSS,
PARTY GIRL, WEEKEND, TGIF, HUMP DAY, HAPPY B-DAY, CONGRATS, GOOD NITE, SLEEP TIGHT, THINKING OF U, SENDING LUV, I LUV U, U ROCK, UR SO RANDOM, SISTERS 4 LIFE, WEBCAM QUEEN, MIRROR PIC, DIGICAM DAYS, FLIP PHONE,
T9 TEXTING, DIAL UP, BUFFERING, LOADING, UNDER CONSTRUCTION, VISITOR 1000000, EMAIL ME, WELCOME 2 MY PAGE, COOL SITE, BEST VIEWED IN 800X600, MIDI ON, SURF THE WEB, Y2K READY, BUTTERFLY KISSES, ROLLER SKATES,
SLEEPOVER, MALL RATS, FRIENDSHIP, KEEP IT REAL, SPARKLE ON, SHINE, GIRLY GIRL, TOMBOY, NERD LOVE, CRUSHIN, CALL ME, TEXT ME""".split(",")]
HOT = [q.strip() for q in """HOT STUFF, 2 HOT 4 U, ON FIRE, HOTTIE, BURN BABY BURN, FLAMIN HOT, HELL YEAH, TOO HOT 2 HANDLE, CAUTION HOT, UR HOT, SMOKIN, FIRE, FEEL THE BURN, HOT MESS, SPICY, HEATED, HOT GIRL, HOT BOY, LIT UP, BLAZIN,
PLAYIN WITH FIRE, RED HOT, INFERNO, HEAT WAVE, FIRESTARTER, MELTDOWN, NO CHILL, BURN IT DOWN, FLAME ON, ROASTED, FLAME WAR, FUEGO""".split(",")]
LOVES = [q.strip() for q in """GLITTER, MY CAT, PIZZA, MUSIC, MY BFF, NAPS, SUMMER, DANCING, COFFEE, CUPCAKES, ROCK N ROLL, WEEKENDS, MY MOM, SLEEP, DRAMA, LIP GLOSS, MY DOG, CHOCOLATE, BOYS, GIRLS, SHOPPING, SHOES, THE MALL, MY TOP 8,
EMO BOYS, EMO GIRLS, SCENE HAIR, EYELINER, SK8ERS, GUITARS, TACOS, VIDEO GAMES, MY PHONE, FLIP PHONES, CHEER, BAND BOYS, MY HOMIES, BASS, SNOW DAYS, MONEY, SPARKLES, STICKERS, PUNK ROCK, VAMPIRES, MIXTAPES,
MYSELF, U""".split(",")]
DARK = [q.strip() for q in """BROKEN, MY HEART HURTS, SO NOT OKAY, RAWR, NOBODY GETS ME, DEAD INSIDE, MISFIT, NEVER FADE, CRASH N BURN, SAD SONGS, LEAVE ME ALONE, IT IS NOT A PHASE, MISUNDERSTOOD, SCENE QUEEN, STAY WEIRD, RAINY DAYS,
TEARS AND EYELINER, LOUD AND SAD, GHOST GIRL, CREEPY CUTE, HEARTLESS, TOO MANY FEELINGS, GUITAR SOLO, RAWR MEANS I LUV U, XCOREX, HXC, SCENE KID, SCENESTER, SIDE SWEPT BANGS, BLACK NAIL POLISH, STUDDED BELT,
SKINNY JEANS, BAND TEE, MOSH PIT, BREAKDOWN, SCREAMO, TOO EMO 4 U, EMO KIDS UNITE, SAD BOY CLUB, CRY BABY, UGLY CRY, NUMB, FALLING APART, I MISS US, UR DEAD 2 ME, GET LOST, FAKE SMILE, I HATE MONDAYS,
DONT TALK 2 ME, SORRY NOT SORRY, BITE ME, FREAK, WEIRDO, OUTCAST, MONSTER, VAMPIRE KISSES, STITCHED UP, ZOMBIE PROM, CEMETERY DATE, GRAVEYARD SHIFT, MIDNIGHT, INSOMNIA, 3 AM THOUGHTS, LYRICS IN MY BIO,
ALONE N OK, TRUST NO 1, GUYLINER, TEASED HAIR, DINO NUGGETS, LAST CALL, DROWNING IN HOMEWORK, WHO CARES, SO OVER IT, PUNK NOT DEAD, HEADPHONES ON, VOLUME UP, AWKWARD, AWAY 4EVER, LOW BATTERY, OFFLINE""".split(",")]


# ---------------------------------------------------------------- what was picked, and what is rolled
def _p(k):
    return getattr(params.get(), k, "auto") or "auto"


def _pick(k, rolled):
    v = _p(k)
    return rolled if v == "auto" else v


def _dial(k, lo=0.0, hi=6.0):
    return min(hi, max(lo, float(getattr(params.get(), k, 1.0))))


def _lines(rng, own, most=3):
    """What it says, line by line."""
    raw = params.get().word.strip()
    ok = lambda s: "".join(c for c in s if c.isascii() and c.isprintable())
    L = [ok(q).strip() for q in raw.split("/")]
    L = [q for q in L if q]
    if L and "/" in raw:
        return L[:5]
    return wrap(L[0] if L else rng.choice(own), most)


def wrap(text, most=3):
    """In up to so many lines, all of them about as long."""
    W = text.split()
    if len(W) < 2 or most < 2:
        return [text]
    n = min(most, len(W), max(1, round(math.sqrt(len(text) / 3.4))))
    if n == 1 and len(text) > 9:
        n = 2
    best = None
    import itertools
    for cut in itertools.combinations(range(1, len(W)), n - 1):
        L = [" ".join(W[a:b]) for a, b in zip((0,) + cut, cut + (len(W),))]
        q = max(map(len, L))
        if best is None or q < best[0]:
            best = q, L
    return best[1]


SHORT = set("OG BFF BFFL TTYL BRB OMG OMGZ LOL LOLZ ROFL LMAO LYLAS NVM GTG TTFN JK AFK ASL VIP HXC XOXO TGIF DJ CD MP3 N00B W00T TV UFO PC4PC W/B PLZ UGH ICQ R.I.P. RIP 3AM AM MC G L8R G2G BTW IDK SMH CA$H $$$ BBQ PWNED".split())


def cased(text, font):
    """As that lettering is read best."""
    if params.get().word.strip():
        return text
    if font in TITLED:                                                        # (what stands for several words stays in capitals)
        return " ".join(q if q.strip("!?.,") in SHORT else q.title().replace("'S", "'s") for q in text.split(" "))
    return text.lower() if font in ("fredoka",) else text


TITLED = ("lobster", "pacifico", "shrikhand", "blackletter", "abril", "curly", "scratchy", "pen", "crooked", "diner", "chewy", "candy", "tag", "pirate", "rocker")


# ---------------------------------------------------------------- parts
def paint(o, M, fill, ramp, dark="#000000"):
    if ramp == "rainbow":
        o.rainbow(M, glit=fill != "gel")
        if fill == "gel":
            o.bevel(M, 3)
        return
    if fill == "glitter":
        o.glitter(M, ramp)
    elif fill == "fire":                                                      # the letters are windows, and behind them it burns
        ys = np.nonzero(M)[0]
        if len(ys):
            tall = ys.max() - ys.min() + 1
            o.fill(M, K.rgb(HEAT(o)[0]) * 0.45)
            o.flames(o.Y >= ys.max() - 0.10 * tall, 0.72 * tall, _gas(o, ramp), M)
    elif fill == "noise":
        C = K.RAMPS[ramp]
        o.glitter(M, [dark, C[1], C[2], C[4], "#FFFFFF", "#FFFFFF"], 0.0, (0.20, 0.10, 0.14, 0.22, 0.24, 0.10))
    elif fill == "rainbow":
        o.rainbow(M)
    elif fill == "halves":                                                    # stones above, polished gold below
        ys = np.nonzero(M)[0]
        if len(ys):
            cut = ys.min() + 0.52 * (ys.max() - ys.min())
            up, low = M & (o.Y < cut), M & (o.Y >= cut)
            o.pave(up, ramp)
            g = "gold" if ramp != "gold" else "silver"
            q = np.clip((o.Y - cut) / max(1, ys.max() - cut), 0, 1)
            C = np.array([K.rgb(c) for c in K.RAMPS[g]])
            k = np.clip(0.30 + 0.62 * np.abs(np.sin(q * 3.6 + 0.35)) + 0.16 * (o.grains(0.6) - 0.5), 0, 0.99) * 5
            i = k.astype(int)
            o.fill(low, C[i] + (C[np.minimum(i + 1, 5)] - C[i]) * (k - i)[..., None])
            o.fill(M & (np.abs(o.Y - cut) < max(1, o.size)), K.RAMPS[g][0])
    elif fill == "feathers":
        o.feathers(M, ramp, dark)
    else:
        getattr(o, fill)(M, ramp)
        if fill in ("hatch", "dots", "plaid"):
            o.bevel(M, 2, 0.40)


def _gas(o, ramp):
    """Which fire: what was chosen, or what goes with the colour."""
    k = _p("gl_burn")
    o.gas = k if k in BURNS and k != "auto" else getattr(o, "gas", None) or {"blue": "blue", "aqua": "blue", "lime": "green", "purple": "purple", "pink": "pink", "hot": "pink", "silver": "white"}.get(ramp, "fire")
    return o.gas


def HEAT(o):
    from .flames import HEAT as H
    return H[getattr(o, "gas", None) or "fire"]


def edge(o, A, kind, ramp, light=False, k=None):
    """What runs round the lettering A; tells how far it goes."""
    k = (1.0 if k is None else k) * _dial("lt_drips", 0.0, 4.0) * o.size
    g = lambda r: K.grow(A, r * k)
    if kind == "fire":
        o.flames(A, 0.26 * o.h * k / max(0.5, o.size), _gas(o, ramp))
        b = g(1.8)
        o.fill(b, "#000000")
        return b
    if kind == "ragged":
        a, b = g(2.2), g(6.5)
        o.fill(a, "#303030" if light else "#000000")
        o.ragged(b, a)
        return b
    if kind == "triple":
        a, b, c, d = g(1.3), g(3.2), g(4.6), g(9.0)
        o.fill(d & ~c, "#FFFFFF" if light else "#000000") if False else None
        o.ragged(d, c)
        o.fill(c, "#000000")
        o.fill(b, "#FFFFFF")
        o.fill(a, K.RAMPS[ramp][1] if ramp in K.RAMPS else "#000000")
        return d
    if kind in ("iced", "icedsilver", "stones"):                              # the way the bling lettering is built
        m = "silver" if kind == "icedsilver" or kind == "stones" and ramp == "gold" else "gold"
        w = 3.4 if kind != "stones" else 5.4
        a = g(w)
        B = o.block(K.grow(a, 1), m, max(3, 0.050 * o.h * min(2.0, k)), 0.45 if o.s.random() < 0.5 else -0.45)
        rest = K.grow(B, 1) & ~B
        o.fill(rest, "#000000" if not light else "#2A1A04")
        o.fill(K.grow(a, 1), "#140C02")
        if kind == "stones":
            o.pave(a, "silver" if m == "gold" else "white", max(3, round(3.6 * o.size)))
            o.fill(a & ~K.grow(A, (w - 0.9) * k) , K.RAMPS[m][3])
        else:
            o.chrome(a, m)
            o.bevel(a, 2, 0.45)
        o.fill(g(0.9), K.RAMPS[m][0])
        o.fill(g(0.5), "#0A0602")
        return K.grow(B, 1)
    if kind in ("chrome", "gold"):
        a, b = g(4.0), g(5.0)
        o.fill(b, "#101010")
        o.chrome(a, "silver" if kind == "chrome" else "gold")
        o.fill(g(0.8), "#1A1A1A")
        return b
    if kind == "neon":
        c = K.RAMPS[ramp][2] if ramp in K.RAMPS else "#FF20C0"
        a = g(1.6)
        o.glow(a, c, max(3, 9 * k))
        o.fill(g(2.6), K.RAMPS[ramp][4] if ramp in K.RAMPS else "#FFFFFF", 0.75)
        o.fill(a, "#000000")
        return g(8)
    if kind == "white":
        a, b, c = g(1.4), g(3.8), g(4.8)
        o.fill(c, "#000000")
        o.fill(b, "#FFFFFF")
        o.fill(a, "#000000")
        return c
    a = g(1.2)
    o.fill(a, "#000000" if light else K.RAMPS[ramp][4] if ramp in K.RAMPS else "#FFFFFF")
    return a


def back(o, kind, ramp, rng):
    """The page."""
    w, h = o.w, o.h
    C = K.RAMPS.get(ramp, K.RAMPS["pink"])
    if kind == "white":
        o.fill(None, "#FFFFFF")
    elif kind == "sparks":                                                    # clouds of light with stars in them
        v = np.zeros((h, w))
        for _ in range(70):
            x, y, r = o.s.random() * w, o.s.random() * h, h * (0.05 + 0.10 * o.s.random())
            v += np.clip(1 - np.hypot(o.X - x, o.Y - y) / r, 0, 1) ** 1.5 * (0.5 + 0.5 * o.s.random())
        v = np.clip(v, 0, 1)[..., None]
        o.fill(None, K.rgb(C[3]) + (255 - K.rgb(C[3])) * v)
        o.twinkles(None, 46, (2, 9))
    elif kind == "tiles":
        o.fill(None, C[4] if rng.random() < 0.5 else "#000000")
        dark = o.px[0, 0].sum() < 200
        P, p = [rng.choice(["heart", "star", "lips", "bow", "cherries", "butterfly", "skull", "bolt", "peace"]) for _ in range(2)], max(24, int(h / 8))
        P = [q for q in P if q != "skull"] or ["bolt", "star"]
        P = P * 2 if len(P) < 2 else P
        T = [K.shape(p, p, q, p / 2, p / 2, 0.36 * p) for q in P[:2]]
        I, J = o.X.astype(int), o.Y.astype(int)
        J2 = J + (I // p % 2) * (p // 2)
        which = (I // p + J2 // p) % 2
        for n, (parts, A) in enumerate(T):
            at = which == n
            o.fill(at & K.grow(A, 1)[J2 % p, I % p], "#FFFFFF" if dark else "#000000")
            for M, part in parts:
                col = tone(part, ramp, "red" if n else ramp)
                o.glitter(at & M[J2 % p, I % p], col if col in K.RAMPS else "hot")
    elif kind == "leopard":
        o.leopard(np.ones((h, w), bool), ramp if ramp in K.RAMPS and ramp not in ("black",) else "orange")
    elif kind == "checker":
        p = max(8, h // 16)
        o.fill(None, "#000000")
        o.fill((o.X // p + o.Y // p) % 2 == 0, C[2])
    elif kind == "smoke":                                                     # thin curls of light on black
        o.fill(None, "#050000")
        v = np.zeros((h, w))
        for i in range(7):
            a, b, c, d = o.s.random(4)
            f = o.X / w * (3 + 5 * a) + 1.3 * np.sin(o.Y / h * (4 + 7 * b) + 9 * c) + 0.5 * np.sin(o.X / w * 17 + o.Y / h * 13 + 6 * d)
            v += np.clip(1 - np.abs(np.sin(f * 1.6 + 6 * d)) * (5 + 9 * c), 0, 1) ** 2 * (0.3 + 0.4 * a) * np.clip(1.2 - np.hypot(o.X / w - a, o.Y / h - b) * 1.5, 0, 1)
        o.fill(None, C[2], np.clip(v, 0, 0.85))
    elif kind == "fire":
        o.fill(None, "#000000")
        o.flames(o.Y >= h - 3, 0.50 * h, _gas(o, ramp))
    elif kind == "glitter":
        o.glitter(np.ones((h, w), bool), ramp if ramp in K.RAMPS else "pink")
    elif kind == "fade":
        q = (o.Y / h)[..., None]
        o.fill(None, K.rgb(C[1]) + (K.rgb(C[4]) - K.rgb(C[1])) * q)
    elif kind == "stripes":
        p = max(10, h // 12)
        o.fill(None, C[3])
        o.fill((o.X + o.Y) // p % 2 == 0, C[4])
    elif kind == "metal":                                                     # polished plate with a soft bend in it
        q = 0.5 + 0.40 * np.sin(o.Y / h * 6.0 + 0.9) + 0.10 * np.sin(o.X / w * 4 + 1) + 0.05 * (o.s.random((h, 1)) - 0.5) + 0.05 * (o.s.random((h, w)) - 0.5)
        v = np.clip(0.18 + 0.70 * q, 0, 0.999) * 5
        i = v.astype(int)
        D = np.array([K.rgb(c) for c in K.RAMPS[ramp if ramp in ("gold", "silver", "pink", "blue", "red") else "gold"]])
        o.fill(None, D[i] + (D[np.minimum(i + 1, 5)] - D[i]) * (v - i)[..., None])
    elif kind == "cash":
        o.fill(None, "#04140A")
        r = random.Random(int(o.s.integers(1 << 30)))
        for i in range(34):
            x, y0, a, z, sp = r.random() * w, r.random(), r.uniform(-1.4, 1.4), h * r.uniform(0.07, 0.13), 1
            y = ((y0 + sp * o.f / o.many) % 1.0) * (h * 1.3) - 0.15 * h if o.many > 5 else (y0 * 1.3 - 0.15) * h + (o.f % 3) * 1.5
            note(o, x, y, z, a + 0.25 * math.sin(o.f * TAU / o.many + i))


def note(o, x, y, z, a):
    """A banknote, z high."""
    c, s = math.cos(a) * z, math.sin(a) * z
    at = lambda P: [(x + u * c - v * s, y + u * s + v * c) for u, v in P]
    box = lambda p, q: at([(-p, -q), (p, -q), (p, q), (-p, q)])
    o.fill(K.mask(o.w, o.h, [box(1.20, 0.55)]), "#0A2A14")
    o.fill(K.mask(o.w, o.h, [box(1.08, 0.44)]), "#BFE0A8")
    o.fill(K.mask(o.w, o.h, [box(0.96, 0.33), box(0.88, 0.25)]), "#3C8048")
    o.fill(K.mask(o.w, o.h, [at(K._ell(0, 0, 0.26, 0.30))]), "#2C6A3A")
    if z > 14:
        G, w = K.glyphs("$", "arvo", 0.02)
        o.fill(K.mask(o.w, o.h, [at([((u - w / 2) * 0.42, (v - 0.5) * 0.42) for u, v in r]) for g in G for r in g]), "#E4F4C8")


def tone(part, ramp, other):
    """The colour of a part of a picture."""
    return {"main": ramp, "wing": ramp, "dark": "black", "pale": "silver", "deep": other, "spot": "gold" if ramp != "gold" else "red", "leaf": "lime", "shine": "white"}[part]


def _drawn(o, what, x, y, r, ramp, other, how, turn, light):
    """The pictures that are drawings of their own: bones, the reaper, the stitched ones."""
    C = K.RAMPS[ramp if ramp in K.RAMPS else "red"]
    ring = lambda A: edge(o, A, how, ramp if ramp in K.RAMPS else "red", light) if how and r > 24 else A
    if what == "skull":
        W, A = bones.front(o, x, y - 0.22 * r, 0.78 * r, True, turn)
        out = ring(A) if how not in (None, "white", "ragged", "triple") or light else A
        if light:
            o.fill(K.grow(A, max(1, 0.05 * r)), "#000000")
        o.fill(W, "#F4F4F4")
    elif what == "talker":
        gape = (0.0, 0.30, 0.14)[o.f % 3] if o.many < 6 else 0.17 - 0.17 * math.cos(TAU * 2 * o.f / o.many)
        L, A = bones.side(o, x, y, 0.92 * r, gape, turn, x > 0.6 * o.w)
        out = K.grow(A, max(1, 0.045 * r))
        o.fill(out, C[2])
        for M, c in L:
            o.fill(M, c)
        bone = A & (o.px.sum(2) > 740)
        g = (0.06 * r) ** 0.5
        k = 0.5 + 0.5 * np.sin((o.X + 1.4 * o.Y + 2.5 * np.sin(o.Y / g / 3)) / g * 1.5)      # shaded with a pen: strokes at its back and foot
        f = -1 if x > 0.6 * o.w else 1
        D = (-f * (o.X - x) + 0.75 * (o.Y - y)) / r
        o.fill(bone & (D > 0.62) & (k > 0.78 - 0.5 * (D - 0.62)), "#8D8A94")
        W = bones.worn(o, bone, 0.55, 7)
        o.fill(bone & ~W & (D > 0.30), "#3A363E")
        ex, ey = x + f * (0.47 * math.cos(turn) + 0.06 * math.sin(turn)) * r, y + (0.47 * math.sin(turn) - 0.06 * math.cos(turn)) * r      # a light in its eye
        o.star(ex, ey, max(3, (0.15, 0.21, 0.11)[o.f % 3] * r), C[3], 0.0, 1.0)
    elif what == "reaper":
        m = lambda P: K.mask(o.w, o.h, [[(x + u * r, y + v * r) for u, v in K._curve(P, 6)]])
        staff, blade = K.mask(o.w, o.h, [[(x + u * r, y + v * r) for u, v in K._band([(0.70, 1.02), (0.80, 0.0), (0.74, -0.86)], 0.035)]]), m([(0.80, -0.92), (0.40, -1.02), (-0.16, -0.94), (-0.62, -0.60), (-0.30, -0.78), (0.20, -0.84), (0.74, -0.74)])
        hood = m([(0.0, -0.98), (0.34, -0.80), (0.52, -0.40), (0.56, 0.02), (0.78, 0.34), (0.92, 1.02), (0.30, 0.94), (0.0, 1.04), (-0.34, 0.94), (-0.92, 1.02), (-0.78, 0.34), (-0.56, 0.02), (-0.50, -0.42), (-0.30, -0.80)])
        A = staff | blade | hood
        out = ring(A)
        o.fill(K.grow(A, max(1, 0.03 * r)), C[3])
        o.fill(staff, "#6A4A30")
        o.fill(blade, "#D8DCE4")
        o.fill(blade & ~np.roll(blade, max(1, int(0.05 * r)), 0), "#FFFFFF")
        o.fill(hood, "#0A0A0C")
        folds = [K._band([(u, 0.34), (u * 1.25, 0.70), (u * 1.5, 0.98)], 0.014) for u in (-0.46, -0.22, 0.10, 0.40)] + [K._band(K._curve([(-0.40, 0.12), (-0.42, -0.34), (-0.20, -0.70), (0.04, -0.82), (0.26, -0.68), (0.42, -0.34), (0.40, 0.12), (0.42, -0.34), (0.26, -0.69), (0.04, -0.83), (-0.20, -0.71), (-0.42, -0.35)], 3), 0.012)]
        o.fill(K.mask(o.w, o.h, [[(x + u * r, y + v * r) for u, v in P] for P in folds], False) & hood, "#4A4A58")
        W, _a = bones.front(o, x, y - 0.20 * r, 0.40 * r, False, 0.0, 0.5)
        o.fill(W, "#EDEDE6")
        for u in (-0.145, 0.145):
            o.star(x + u * r, y - 0.19 * r, max(2, 0.07 * r), C[3])
    else:
        A = o.sprite(what, x, y, 1.9 * r, ramp if ramp in K.RAMPS else "red", "silver", turn)
        out = K.grow(A, max(1, 0.05 * r))
        o.fill(out & ~A, "#FFFFFF" if not light else "#000000")
    o.last = A
    return out


DRAWINGS = {"skull", "talker", "reaper", "crossed", "bunny"}


def picture(o, what, x, y, r, ramp, other, fill="glitter", how="ragged", turn=0.0, light=False, run=None):
    """A picture with an edge, full of glitter."""
    if what in DRAWINGS:
        return _drawn(o, what, x, y, r, ramp, other, how, turn, light)
    P, A = K.shape(o.w, o.h, what, x, y, r, turn)
    o.last = A
    if not A.any():
        return A
    out = edge(o, A, how, ramp, light) if how else A
    o.fill(K.grow(A, max(1, 1.2 * o.size)), "#000000")
    for M, part in P:
        c = tone(part, ramp, other)
        if part == "wing" and ramp == "rainbow":                              # every feather of it another colour
            a = np.arctan2(o.Y - y, np.abs(o.X - x)) / math.pi + 0.5
            b = np.clip(np.hypot(o.X - x, o.Y - y) / (1.3 * r), 0, 1)
            q = K.hue(a * 1.02 + 0.02) * (0.62 + 0.40 * np.cos(a * 64) ** 2 + 0.25 * (o.grains(0.5) - 0.5) + 0.15 * b)[..., None]
            o.fill(M, np.clip(q, 0, 255))
        elif part in ("dark", "shine"):
            o.fill(M, "#000000" if part == "dark" else "#FFFFFF")
        elif part == "main" and ramp == "rainbow":
            a = (o.X - x + o.Y - y) / (3.0 * r) + o.f / o.many * (run or 0)
            D = np.clip(K.inside(M, max(3, int(0.12 * r))), 0, 1)
            o.fill(M, np.clip(K.hue(a) * (0.20 + 0.85 * D)[..., None], 0, 255))
        elif part == "pale":
            o.flat(M, "silver")
        else:
            paint(o, M, fill if part in ("main", "wing") or fill == "gel" else "glitter", c)
    return out


def text(o, lines, box, font, fills, how, rng, slant=0.0, tilt=0.0, bounce=0.0, light=False, gap=0.10, over=0.0, heavy=None, even=False):
    """Lines of lettering in a box: [(fill, ramp)] for each of them, one edge round them all. -> (all letters, how far the edge goes)."""
    x0, y0, x1, y1 = box
    n = len(lines)
    bounce *= _dial("lt_wings", 0.0, 4.0)
    hv = {"pacifico": 0.012, "lobster": 0.018, "amatic": 0.035, "bebas": 0.016, "permanent_marker": 0.014, "pixel": 0.0, "shrikhand": 0.0, "blackletter": 0.016, "curly": 0.045, "scratchy": 0.030, "pen": 0.045, "crooked": 0.045, "mixed": 0.030, "candy": 0.035, "monster": 0.006, "tag": 0.012, "pirate": 0.022, "rocker": 0.006, "chewy": 0.006}.get(font, 0.020) + 0.030 * (_dial("lt_weight", 0.3, 3.5) - 1) + (heavy or 0)
    W = [K.glyphs(cased(q, font), font, hv)[1] for q in lines]
    want = [1.0 if even else min(1.0, max(0.45, min(W) / max(0.1, q)) * 1.25) for q in W]
    H = (y1 - y0) / (sum(want) + gap * (n - 1) * (1 if n > 1 else 0))
    L, y = [], y0
    for i, (q, k) in enumerate(zip(lines, want)):
        M, b = K.line(o.w, o.h, cased(q, font), font, (x0, y, x1, y + H * k * (1 + over)), hv, tilt, bounce, slant, rng.randrange(1 << 20))
        y += H * (k + gap)
        L.append(M)
    A = np.zeros((o.h, o.w), bool)
    for M in L:
        for q in M:
            A |= q
    out = edge(o, A, how, fills[0][1], light) if A.any() else A
    for i, M in enumerate(L):
        if not M:
            continue
        for j, q in enumerate(M):
            if how in ("white", "thin", "ragged", "neon") and len(M) > 1:     # letters that lie on one another stay apart
                o.fill(K.grow(q, max(1, 1.1 * o.size)) & A, "#000000")
        U = np.any(M, 0)
        fill, ramp = fills[i % len(fills)]
        for q in M:
            paint(o, q, fill, ramp) if fill == "gel" else None
        if fill != "gel":
            paint(o, U, fill, ramp)
    return A, out


def _roll(rng, ramps, fills):
    """Two colours and a filling."""
    a = _pick("gl_ramp", rng.choice(ramps))
    b = _pick("gl_ramp2", rng.choice([q for q in ramps if q != a] or ["silver"]))
    return a, b, _pick("gl_fill", rng.choice(fills))


def flashes(o, A, rng, many=3, r=None, c="#FFFFFF"):
    """Flashes on the upper edge of a shape, one after another."""
    ys, xs = np.nonzero(A & ~np.roll(A, 1, 0))
    for i in range(round(many * min(3, o.spark))):
        if len(xs):
            k = rng.randrange(len(xs))
            o.flare(float(xs[k]), float(ys[k]), (r or 0.11 * o.h) * rng.uniform(0.6, 1.25) * o.size ** 0.5, c, round(i * o.many / max(1, many)))


def box(o, fx, fy, cy=0.5, cx=0.5):
    return (o.w * (cx - fx / 2), o.h * (cy - fy / 2), o.w * (cx + fx / 2), o.h * (cy + fy / 2))


# ---------------------------------------------------------------- the styles: each paints on o and tells (what it says, what it is, tags)
ALL = ["pink", "hot", "purple", "aqua", "blue", "red", "lime", "gold"]


def glit_name(o, rng):
    a, _b, fill = _roll(rng, ["pink", "pink", "hot", "purple", "aqua", "blue", "red", "silver"], ["glitter"] * 4 + ["pave"] * 3 + ["halves", "noise"])
    back(o, _pick("gl_back", rng.choice(["black"] * 5 + ["white"])), a, rng)
    L = _lines(rng, [q for q in SWEET if len(q) < 13], 2)
    font = _pick("gl_font", rng.choice(["shrikhand", "shrikhand", "lobster", "candy", "diner", "chewy", "curly"]))
    A, out = text(o, L, box(o, 0.84, 0.74), font, [(fill, a)], _pick("gl_edge", rng.choice(["chrome"] * 3 + ["iced"] * 3 + ["icedsilver", "stones", "gold"])), rng, slant=rng.choice([0.0, 0.10, 0.2]) if font != "shrikhand" else 0, gap=0.16)
    flashes(o, out, rng, 4, 0.17 * o.h)
    o.twinkles(K.grow(out, 9) & ~out, 10, (1, 4))
    return " ".join(L), "Glitter Name With a Chrome Edge", ["chrome", "nameplate"]


def glit_love(o, rng):
    a, b, fill = _roll(rng, ["purple", "hot", "red", "aqua", "pink", "lime"], ["gel", "glitter", "feathers"])
    light = _pick("gl_back", rng.choice(["white", "white", "white", "black"]))
    back(o, light, a, rng)
    typed = bool(params.get().word.strip())
    L = _lines(rng, LOVES, 2)
    font, how = _pick("gl_font", rng.choice(["abril", "diner", "candy", "chewy", "lobster"])), _pick("gl_edge", "triple")
    h, w = o.h, o.w
    m = min(w, h)
    lt = light == "white"
    k = min(0.46 * h, 0.40 * w)
    each = min((0.86 * h - 1.04 * k) / len(L), (0.75 if h > 1.3 * w else 0.50) * k if h >= w else h)
    top = max(0.07 * h, (h - 1.04 * k - each * len(L)) / 2)
    I, _ = K.line(w, h, "I", "arvo", (w / 2 - 1.02 * k, top, w / 2 - 0.40 * k, top + 0.86 * k), 0.03)
    pic = _pick("gl_pic", "heart" if rng.random() < 0.85 else rng.choice(["broken", "lips", "star"]))
    dark = ("gel", "black") if lt or a != "black" else ("gel", "silver")
    pic = pic if pic in K.PICS else "heart"
    P, H = K.shape(w, h, pic, w / 2 + 0.34 * k, top + 0.47 * k, 0.50 * k)
    T = []
    yy, room = top + 1.04 * k, each
    for i, q in enumerate(L):
        M, _b = K.line(w, h, cased(q, font), font, (0.08 * w, yy + i * room, 0.92 * w, yy + (i + 0.90) * room), 0.022 + 0.03 * (_dial("lt_weight", 0.3, 3.5) - 1), bounce=0.25 * _dial("lt_wings"))
        T += M
    A = np.any(I + T + [H], 0)
    out = edge(o, A, how, a, lt)
    for M in I + T:
        o.gel(M, "black")
        o.bevel(M, 3, 0.6)
    for M, part in P:
        paint(o, M, "gel" if fill != "glitter" else "glitter", tone(part, a, b)) if part != "dark" else o.fill(M, "#000000")
    o.twinkles(H, 22, (2, 9), odd=0.35)
    o.twinkles(np.any(I + T, 0), 16, (1, 5))
    return ("" if typed else "I Love ") + " ".join(L), "Comment Graphic With a Heart", ["heart", "love", "comment"]


def glit_cute(o, rng):
    a, b, fill = _roll(rng, ["hot", "pink", "purple", "aqua", "blue", "lime"], ["hatch", "plaid", "dots", "glitter", "gel"])
    light = _pick("gl_back", rng.choice(["white", "white", "white", "black", "stripes"]))
    back(o, light, b, rng)
    L = _lines(rng, SWEET, 3)
    font = _pick("gl_font", rng.choice(["chewy", "chewy", "diner", "diner", "candy", "curly", "crooked", "shrikhand"]))
    other = rng.choice([q for q in ("hatch", "plaid", "dots", "glitter") if q != fill])
    picked = _p("gl_fill") != "auto"
    F = [(fill, a), (fill if picked else other, b)] if rng.random() < 0.6 else [(fill, a), (fill, b), (fill, a)]
    A, out = text(o, L, box(o, 0.84, 0.76, 0.49), font, F, _pick("gl_edge", rng.choice(["ragged", "ragged", "triple", "white"])), rng, bounce=rng.choice([0.0, 0.6, 1.0]), light=light != "black", gap=0.04 if len(L) > 1 else 0, tilt=rng.choice([0, 0, -0.07]))
    o.twinkles(A, 26, (1, 5))
    pic = _pick("gl_pic", rng.choice(["star", "heart", "bow", "cherries", "butterfly", "none"]))
    if pic != "none" and A.any():
        ys, xs = np.nonzero(out)
        r = 0.11 * o.h
        picture(o, pic, min(o.w - 1.5 * r, xs.max() - 0.3 * r), min(o.h - 1.4 * r, ys.max() - 0.2 * r), r, b, a, "gel", "white", 0.25)
    return " ".join(L), "Comment Graphic in Bubbly Letters", ["cute", "comment", "girly"]


def glit_script(o, rng):
    a, b, fill = _roll(rng, ["silver", "silver", "pink", "gold", "white", "aqua"], ["glitter"])
    light = _pick("gl_back", rng.choice(["white", "white", "black", "fade"]))
    back(o, light, b, rng)
    L = _lines(rng, [q for q in SWEET if 7 < len(q) < 20], 3)
    font = _pick("gl_font", rng.choice(["lobster", "lobster", "pacifico"]))
    k = _dial("lt_drips", 0.0, 4.0) * o.size
    A, _o = text(o, L, box(o, 0.76, 0.84), font, [(fill, a)], "thin", rng, tilt=-0.20 if max(map(len, L)) < 12 else -0.12, gap=-0.04, light=True)
    if A.any() and _p("gl_edge") in ("auto", "gold", "chrome"):               # a soft shadow, an edge of metal
        back_ = o.px.copy()
        if light != "black":
            S = np.clip(K.blur(K.grow(A, 7 * k).astype(float), max(1, int(3 * k))) * 1.15, 0, 1)
            o.fill(None, "#000000", S)
        o.fill(K.grow(A, 5.4 * k), "#000000")
        o.chrome(K.grow(A, 4.4 * k), "gold" if _p("gl_edge") != "chrome" else "silver")
        o.fill(K.grow(A, 1.2 * k), "#1C1404")
        paint(o, A, fill, a)
    flashes(o, A, rng, 2, 0.12 * o.h)
    return " ".join(L), "Script Lettering With a Metal Edge", ["script", "gold"]


def glit_pic(o, rng):
    a, b, fill = _roll(rng, ["rainbow", "rainbow", "pink", "hot", "purple", "aqua", "red"], ["glitter", "glitter", "gel"])
    bg = _pick("gl_back", rng.choice(["black", "black", "white", "sparks", "sparks", "fade"]))
    back(o, bg, rng.choice(["gold", "pink", "aqua"]) if bg == "sparks" else b, rng)
    pic = _pick("gl_pic", rng.choice(["butterfly", "butterfly", "peace", "peace", "lips", "heart", "star", "cherries", "bow", "moon", "flower", "diamond"]))
    L = _lines(rng, [q for q in SWEET if len(q) < 17] + [""] * 14, 1)
    word = L[0]
    r = min(0.40 * o.h, 0.42 * o.w) * (1.0 if not word else 0.80)
    cy = o.h * (0.5 if not word else 0.41)
    out = picture(o, pic, o.w / 2, cy, r, a, b, fill, _pick("gl_edge", rng.choice(["white", "ragged", "thin"]) if bg == "black" else "ragged"), rng.choice([0, 0, 0.12, -0.12]), bg != "black", 1)
    A = o.last
    o.twinkles(A, 70, (1, 9), ["#FFFFFF", "#FFFFFF", *[c for c in (K.RAINBOW if a == "rainbow" else K.RAMPS[a][2:5])]], odd=0.30)
    flashes(o, A, rng, 2, 0.16 * o.h)
    if word:
        font = _pick("gl_font", rng.choice(["lobster", "pacifico", "shrikhand"]))
        t, _o = text(o, [word], (0.10 * o.w, 0.77 * o.h, 0.90 * o.w, 0.95 * o.h), font, [("glitter", a if a != "black" else b)], "ragged", rng, light=bg != "black")
        o.twinkles(t, 8, (1, 4))
    return word or K.NAMES[pic], f"Sparkling {K.NAMES[pic]}", [pic, "sparkling", *(["rainbow"] if a == "rainbow" else [])]


def glit_wall(o, rng):
    a, b, fill = _roll(rng, ["pink", "hot", "purple", "aqua", "red", "blue"], ["glitter", "gel", "pave", "pave"])
    back(o, _pick("gl_back", rng.choice(["tiles", "tiles", "tiles", "leopard", "glitter", "stripes", "checker"])), b if b not in ("black", "rainbow") else "hot", rng)
    L = _lines(rng, SWEET, 3)
    font = _pick("gl_font", rng.choice(["shrikhand", "diner", "chewy", "candy", "lobster", "curly"]))
    A, out = text(o, L, box(o, 0.74, 0.62), font, [(fill, a)], _pick("gl_edge", rng.choice(["triple", "iced", "icedsilver", "chrome", "ragged", "stones"])), rng, gap=0.08)
    o.twinkles(A, 24, (2, 7))
    flashes(o, A, rng, 2)
    return " ".join(L), "Glitter Words on a Tiled Page Background", ["wallpaper", "tiled", "pattern"]


def glit_mosaic(o, rng):
    """A creature laid out of tiny hearts that change their colours."""
    a, b, _f = _roll(rng, ["red", "hot", "orange", "purple", "aqua", "gold"], ["glitter"])
    pic = _pick("gl_pic", rng.choice(["cat", "cat", "butterfly", "heart", "lips"]))
    bg = _pick("gl_back", rng.choice(["fade", "fade", "glitter", "sparks"]))
    back(o, bg, b if b in K.RAMPS else "orange", rng)
    w, h = o.w, o.h
    r = min(0.50 * h, 0.44 * w)
    pic = pic if pic in K.PICS else "skull"
    P, A = K.shape(w, h, pic, w / 2, h * 0.51, r)
    p = max(7, round(7 * o.size))
    hole = np.any([M for M, part in P if part in ("dark",)] or [np.zeros((h, w), bool)], 0)
    o.fill(K.grow(A, 3), "#000000")
    o.fill(A, K.RAMPS["black"][3] if b != "black" else "#FFF4D0")
    tile = K.mask(p, p, [K._heart(p / 2, p / 2 + 0.3, 0.46 * p)])
    I, J = o.X.astype(int), o.Y.astype(int)
    on = tile[J % p, I % p] & A & ~hole
    col = (I // p * 3 + J // p * 5) % 7
    kind = o.s.random((h // p + 2, w // p + 2))[J // p, I // p]
    C = [K.RAMPS[a][i] for i in (1, 2, 3)] if a in K.RAMPS else K.RAINBOW[:3]
    for i, c in enumerate(C):
        o.fill(on & (np.digitize(kind, (0.33, 0.66)) == (i + o.f) % 3), c)
    o.fill(on & (kind > 0.93), "#FFFFFF")
    o.fill(on & (kind < 0.06), "#000000")
    o.fill(on & (col == 9), "#FFFFFF")
    rim = [K.hue((o.f / o.many) + i / 3.0) for i in range(3)]                 # a string of hearts along its edge, in another colour every time
    E = K.grow(A, 2) & ~K.grow(A, 1)
    ys, xs = np.nonzero(E)
    done = np.zeros((h, w), bool)
    z = 0.62 * p
    for k in np.argsort(np.arctan2(ys - h / 2, xs - w / 2)):
        x, y = xs[k], ys[k]
        if not done[y, x]:
            a0, b0 = max(0, int(y - p)), max(0, int(x - p))
            done[a0:int(y + p), b0:int(x + p)] = True
            q = int(round(z)) + 1
            S = K.mask(2 * q + 1, 2 * q + 1, [K._heart(q + 0.5, q + 0.5, z)])
            big = K.grow(np.pad(S, 1), 1)
            for m, c in ((big, "#000000"), (np.pad(S, 1), rim[0])):
                H_ = m.shape[0]
                y0, x0 = y - H_ // 2, x - H_ // 2
                for j, i in zip(*np.nonzero(m)):
                    if 0 <= y0 + j < h and 0 <= x0 + i < w:
                        o.px[y0 + j, x0 + i] = K.rgb(c) if isinstance(c, str) else c
    o.glitter(hole, "black")
    o.twinkles(hole, 24, (2, 6), ["#FF40FF", "#40FF90", "#FFC020"])
    cs = [(float(np.nonzero(hole)[1][np.nonzero(hole)[1] < w / 2].mean()), float(np.nonzero(hole)[0].mean())), (float(np.nonzero(hole)[1][np.nonzero(hole)[1] >= w / 2].mean()), float(np.nonzero(hole)[0].mean()))] if hole.any() and pic in ("cat", "skull") else []
    for x, y in cs:
        o.star(x, y, 0.13 * h * (1.0 if o.f % 2 else 0.75), "#FFE800", 0, 1.0, True)
    o.twinkles(None, 34, (2, 12), ["#FFFFFF", "#FFF0A0"], tilt=0.2)
    return K.NAMES[pic], f"{K.NAMES[pic]} Made of Tiny Blinking Hearts", [pic, "mosaic", "hearts", "psychedelic"]


def _say(o, s, x, y, tall, c, font="pixel", right=False, mid=False):
    """Small plain words."""
    G, w = K.glyphs(s, font, 0.0)
    w *= tall
    x0 = x - w if right else x - w / 2 if mid else x
    M, _b = K.line(o.w, o.h, s, font, (x0, y, x0 + w + 1, y + 2 * tall), 0.0, tall=tall)
    for q in M:
        o.fill(q, c)
    return w


def glit_page(o, rng):
    """A whole profile page of those days: a tiled page, boxes, a picture, who is online."""
    a, b, fill = _roll(rng, ["hot", "purple", "aqua", "pink", "red", "lime"], ["glitter"])
    w, h = o.w, o.h
    back(o, _pick("gl_back", rng.choice(["tiles", "leopard", "checker", "stripes"])), a if a in K.RAMPS else "hot", rng)
    C = K.RAMPS[a if a in K.RAMPS else "hot"]
    z = min(w / 430, h / 270)
    x0, x1, y0, y1 = int(0.07 * w), int(0.93 * w), int(0.05 * h), int(0.95 * h)
    B = lambda u0, v0, u1, v1: (o.X >= u0) & (o.X < u1) & (o.Y >= v0) & (o.Y < v1)
    o.glitter(B(x0 - 4, y0 - 4, x1 + 4, y1 + 4), "silver")
    o.fill(B(x0, y0, x1, y1), "#000000")
    L = _lines(rng, ["WELCOME 2 MY PAGE", "MY LITTLE WORLD", "HEY THERE", "ALL ABOUT ME", "SIGN MY GUESTBOOK", "STAY A WHILE", "LEAVE ME LUV", "MY SPOT", "HI STRANGER", "WELCOME 2 MY WORLD"], 1)
    top = y0 + 0.24 * (y1 - y0)
    A, _o = text(o, L, (x0 + 8, y0 + 5, x1 - 8, (top if h < 1.25 * w else y0 + 0.15 * (y1 - y0)) - 4), _pick("gl_font", rng.choice(["curly", "diner", "candy", "lobster"])), [(fill, a)], "neon", rng)
    o.twinkles(A, 12, (1, 5))
    tall = max(7, int(round(8 * z)))
    mid = x0 + 0.40 * (x1 - x0)

    def panel(u0, v0, u1, v1, title):
        o.fill(B(u0, v0, u1, v1), C[2])
        o.fill(B(u0 + 1, v0 + 1, u1 - 1, v1 - 1), "#14040E")
        o.fill(B(u0 + 1, v0 + 1, u1 - 1, v0 + tall + 5), C[2])
        _say(o, title, u0 + 5, v0 + 3, tall, "#FFFFFF")
        return v0 + tall + 8
    left = rng.random() < 0.6                                                 # the picture on the left or on the right
    if not left:
        mid = x0 + 0.60 * (x1 - x0)
    (p0, p1), (b0, b1) = ((x0 + 6, mid - 3), (mid + 3, x1 - 6)) if left else ((mid + 3, x1 - 6), (x0 + 6, mid - 3))
    under = top                                                               # where the boxes begin
    tower = h > 1.25 * w                                                      # a tall page: the picture above, the boxes below it
    if tower:
        top = y0 + 0.15 * (y1 - y0)
        under = top + 0.40 * (y1 - y0) + 4
        p0, p1, b0, b1 = x0 + 6, x1 - 6, x0 + 6, x1 - 6
    fits = lambda q, u0, u1: min(tall, 0.94 * (u1 - u0 - 12) / max(0.1, K.glyphs(q, "pixel", 0.0)[1]))
    pf = y1 - 6 if not tower else under - 4
    ph = panel(p0, top, p1, pf, rng.choice(["MY PIC", "ITS ME", "HEYYY", "DEFAULT PIC", "NEW PIC!"]))
    pic = _pick("gl_pic", rng.choice(["cat", "skull", "butterfly", "lips", "bunny", "star", "talker", "broken", "crossed", "peace"]))
    rows = [rng.choice(["ONLINE NOW!", "ONLINE NOW!", "NEW COMMENTS!", "BULLETIN!"]), "MOOD: " + rng.choice(["SPARKLY", "SLEEPY", "DRAMATIC", "HYPER", "HUNGRY", "RAWR", "BORED", "IN LUV", "CRANKY", "SASSY", "GEEKED", "NUMB", "ICY", "BLAH"]),
            rng.choice(["AGE: NONE OF UR BIZ", "AGE: OLD ENUF", "STATUS: ITS COMPLICATED", "STATUS: TAKEN", "STATUS: SINGLE N LUVIN IT", "HERE 4: FRIENDS", "FRIENDS: 1,337"]), "VIEWS: " + rng.choice(["13,370", "90,210", "1,000,001", "42,069", "6,661"])]
    low = 3 if pf - ph > 10 * (tall + 3) else 2
    yy = pf - 3 - low * (tall + 3)
    r = min(0.42 * (p1 - p0 - 12), 0.44 * (yy - ph))
    fx0, fx1 = (p0 + p1) / 2 - 1.12 * r, (p0 + p1) / 2 + 1.12 * r             # a frame with its own paper in it
    fy = (ph + yy) / 2 - 1
    o.fill(B(fx0 - 2, fy - 1.12 * r - 2, fx1 + 2, fy + 1.12 * r + 2), "#FFFFFF")
    q = B(fx0, fy - 1.12 * r, fx1, fy + 1.12 * r)
    D = K.RAMPS[b if b in K.RAMPS else "purple"]
    paper = rng.choice(["stripes", "dots", "fade", "checks"])
    o.fill(q, K.rgb(D[1]) + (K.rgb(D[3]) - K.rgb(D[1])) * np.clip((o.Y - fy + r) / (2 * r), 0, 1)[..., None])
    p = max(5, round(0.24 * r))
    if paper != "fade":
        o.fill(q & {"stripes": (o.X + o.Y) // p % 2 == 0, "checks": (o.X // p + o.Y // p) % 2 == 0, "dots": np.hypot(o.X % (2 * p) - p, o.Y % (2 * p) - p) < 0.45 * p}[paper], D[2])
    picture(o, pic, (p0 + p1) / 2, fy, 0.90 * r, a, b, "glitter", "white")
    for i, t in enumerate(rows[:low]):
        if i or o.f % 2 == 0:                                                 # it blinks
            _say(o, t, (p0 + p1) / 2, yy + i * (tall + 3), fits(t, p0, p1), "#30FF50" if not i else [C[4], "#FFFFFF"][i % 2], mid=True)
    cut = under + 0.45 * (y1 - under)
    SAYS = ["I LUV MUSIC & MY FRIENDS", "DONT B SHY LEAVE ME A COMMENT", "IF U CANT HANDLE THE GLITTER", "CLICK AWAY", "PC4PC ALWAYS", "MY PHONE DIED AGAIN", "COPY + PASTE THIS OR ELSE", "BEST VIEWED WITH SOUND ON", "I MADE THIS LAYOUT MYSELF", "NO DRAMA PLZ",
            "THX 4 THE ADD!!", "I DANCE IN SOCKS", "RAWR MEANS I LUV U", "UP TILL 4 AM EVERY NITE", "MY CAT RUNS THIS PAGE", "ASK ME ABOUT MY BAND", "GLITTER IS A COLOR"]

    def says(y0_, y1_):
        q = panel(b0, y0_, b1, y1_, rng.choice(["ABOUT ME", "ABOUT ME", "READ THIS", "MY BLURB"]))
        for i, t in enumerate(rng.sample(SAYS, 6)):
            if q + (i + 1) * (tall + 3) < y1_ - 3:
                _say(o, t, b0 + 6, q + i * (tall + 3), fits(t, b0, b1), ["#FFFFFF", C[4]][i % 2])

    def friends(y0_, y1_):
        q = panel(b0, y0_, b1, y1_, "MY TOP 8")
        room, ry = (b1 - b0 - 8) / 4.0, (y1_ - 3 - q) / 2
        who = rng.sample(["cat", "star", "skull", "flower", "heart", "cherries", "bow", "butterfly", "lips", "peace", "bolt", "broken"], 8)
        cols = rng.sample(["pink", "aqua", "purple", "lime", "orange", "blue", "red", "gold"], 8)
        for i in range(8):
            cx, cy, s = b0 + 4 + room * (i % 4 + 0.5), q + ry * (i // 4 + 0.5), 0.42 * min(room, ry)
            o.fill(B(cx - s * 1.1 - 1, cy - s * 1.1 - 1, cx + s * 1.1 + 1, cy + s * 1.1 + 1), "#FFFFFF")
            o.fill(B(cx - s * 1.1, cy - s * 1.1, cx + s * 1.1, cy + s * 1.1), K.RAMPS[cols[i]][1 if i % 2 else 3])
            P, M = K.shape(w, h, who[i], cx, cy, 0.90 * s)
            o.fill(K.grow(M, 1), "#000000")
            for m, part in P:
                t = K.RAMPS[tone(part, "silver" if i % 2 else cols[(i + 3) % 8], "red")]
                o.fill(m, "#FFFFFF" if part == "shine" else "#000000" if part == "dark" else t[3])
                o.fill(m & ~np.roll(m, 2, 0) & (part not in ("dark", "shine")), t[5])

    def player(y0_, y1_):
        """A song, its bars jump."""
        q = panel(b0, y0_, b1, y1_, "NOW PLAYING")
        t = rng.choice(["TRACK 01 - MY MIXTAPE", "SAD SONG NO 7", "OUR BAND (DEMO)", "DJ GLITTER - LIVE", "RINGTONE REMIX", "THE PARKING LOTS - UNTITLED"])
        _say(o, t, b0 + 6, q, fits(t, b0, b1), "#FFFFFF")
        y0_, foot = q + tall + 5, y1_ - tall - 6
        n = max(10, int((b1 - b0 - 12) // max(5, 6 * z)))
        d = (b1 - b0 - 12) / n
        for i in range(n):
            k = 0.18 + 0.82 * abs(math.sin(i * 1.7 + 2.1 * o.f) * math.cos(i * 0.6 - 1.3 * o.f))
            bar = B(b0 + 6 + i * d, foot - k * (foot - y0_), b0 + 6 + (i + 1) * d - 1.5, foot) & (o.Y.astype(int) % 3 > 0)
            o.fill(bar, "#30FF50")
            o.fill(bar & (o.Y < foot - 0.55 * (foot - y0_)), "#FFE040")
            o.fill(bar & (o.Y < foot - 0.80 * (foot - y0_)), "#FF3030")
        y = y1_ - tall / 2 - 3
        u = [(b0 + 8, y - 4 * z), (b0 + 8 + 7 * z, y), (b0 + 8, y + 4 * z)]
        o.fill(K.mask(w, h, [u]), "#30FF50")
        o.fill(B(b0 + 20 * z, y - 1, b1 - 8, y + 1), "#707078")
        k = b0 + 20 * z + (0.25 + 0.5 * o.f / o.many) * (b1 - 8 - b0 - 20 * z)
        o.fill(B(k - 2 * z, y - 4 * z, k + 2 * z, y + 4 * z), "#FFFFFF")

    def notes(y0_, y1_):
        q = panel(b0, y0_, b1, y1_, "COMMENTS (" + rng.choice(["3", "27", "112", "999"]) + ")")
        step = max(tall * 2 + 9, 24 * z)
        for i, (who, t) in enumerate(zip(rng.sample(["cat", "star", "lips", "bolt", "heart", "bow"], 4), rng.sample(["OMG UR PAGE IS SO CUTE", "THX 4 THE ADD", "CALL ME LATER K", "LUV THE NEW LAYOUT", "HAPPY B-DAY!!!", "WHERE WERE U 2DAY", "TAG UR IT", "MISS U LOTS"], 4))):
            y = q + i * step
            if y + step > y1_:
                break
            s = 0.5 * (step - 4)
            o.fill(B(b0 + 5, y, b0 + 5 + 2 * s, y + 2 * s), K.RAMPS[["pink", "aqua", "lime", "orange"][i]][3])
            P, M = K.shape(w, h, who, b0 + 5 + s, y + s, 0.80 * s)
            for m, part in P:
                o.fill(m, "#000000" if part != "shine" else "#FFFFFF")
            _say(o, t, b0 + 10 + 2 * s, y + s - tall / 2, min(tall, 0.94 * (b1 - b0 - 18 - 2 * s) / K.glyphs(t, "pixel", 0.0)[1]), ["#FFFFFF", C[4]][i % 2])
    one_, two_ = rng.choice([(says, friends), (says, friends), (player, friends), (says, player), (friends, notes), (player, notes), (says, notes)])
    one_(under, cut)
    two_(cut + 4, y1 - 6)
    o.twinkles(None, 14, (2, 7))
    return L[0], "Retro Profile Page With Glitter", ["profile", "web page", "layout", "social network"]


# ---------------------------------------------------------------- and its dark side
INK = ["scratchy", "pen", "curly", "crooked", "monster", "mixed"]              # the lettering of sad people


def emo_words(o, rng):
    a, b, fill = _roll(rng, ["red", "red", "red", "hot", "purple", "silver"], ["feathers", "feathers", "glitter"])
    back(o, _pick("gl_back", rng.choice(["smoke", "smoke", "black"])), a, rng)
    L = _lines(rng, DARK, 4)
    font = _pick("gl_font", rng.choice(["monster", "scratchy", "curly", "crooked", "mixed"]))
    w, h = o.w, o.h
    pic = _pick("gl_pic", rng.choice(["skull", "skull", "talker", "reaper", "crossed", "bunny"]))
    s = rng.choice([-1, 1])
    wide = w > 1.15 * h
    r = min(0.40 * h, 0.22 * w) if wide else 0.21 * h
    if pic in ("bunny", "crossed"):                                                  # (it is wide)
        r *= 0.76
    cx, cy = (w * (0.5 - s * 0.29), 0.52 * h) if wide else (w * 0.5, 0.26 * h)
    picture(o, pic, cx, cy, r, a, "red", "glitter", "neon" if pic == "reaper" else "white", 0.06 * s if pic != "reaper" else 0)
    bx = (w * (0.5 + s * 0.20) - 0.27 * w, 0.10 * h, w * (0.5 + s * 0.20) + 0.27 * w, 0.90 * h) if wide else (0.08 * w, 0.52 * h, 0.92 * w, 0.95 * h)
    A, out = text(o, L, bx, font, [(fill, a)], _pick("gl_edge", "white" if fill == "feathers" else rng.choice(["white", "neon"])), rng, bounce=0.4, gap=0.14)
    o.twinkles(A, 7, (1, 4))
    _frame(o, K.RAMPS[a if a in K.RAMPS else "red"][2])
    return " ".join(L), f"Emo Comment Graphic With a {K.NAMES[pic]}", ["emo", "goth", "dark", pic]


def emo_bones(o, rng):
    """A big worn skull over its bones, and the word right across."""
    a, b, fill = _roll(rng, ["hot", "red", "red", "purple", "lime", "aqua"], ["glitter", "glitter", "noise", "feathers"])
    w, h = o.w, o.h
    bg = _pick("gl_back", rng.choice(["black", "black", "smoke", "strips"]))
    C = K.RAMPS[a if a in K.RAMPS else "red"]
    back(o, bg if bg != "strips" else "black", a, rng)
    if bg == "strips":                                                        # torn posters behind it
        v = np.interp(np.arange(w), np.linspace(0, w, 40), 0.5 * h + np.cumsum(o.s.normal(0, 0.025 * h, 40)) * 0.4)[None]
        M = np.abs(o.Y - v) < 0.27 * h + 2.5 * o.size * o.s.random((1, w))
        o.fill(M, C[2])
        o.fill(M & bones.worn(o, M, 1.5, 3) & ((o.X // max(3, int(5 * o.size)) + o.Y // max(3, int(5 * o.size))) % 2 == 0), C[1])
    r = min(0.56 * h, 0.40 * w)
    W, A = bones.front(o, w / 2, 0.42 * h, 0.66 * r, True, rng.choice([0, 0.06, -0.06]), 1.15, rng.randrange(99))
    o.fill(K.grow(A, 0.05 * r), "#000000")
    o.fill(W, "#F2F2F0")
    blink = o.f % 3 == 1 and o.many < 6 or o.many >= 6 and o.f % o.many in (1, 2)
    for s in (-1, 1):
        o.star(w / 2 + s * 0.235 * r, 0.42 * h + 0.02 * r, (0.17 if blink else 0.09) * r, C[3], 0.0, 1.0, True)
    L = _lines(rng, [q for q in DARK if len(q) < 17], 1 if w > h else 2)
    T, out = text(o, L, (0.06 * w, 0.68 * h, 0.94 * w, 0.95 * h), _pick("gl_font", rng.choice(["monster", "scratchy", "pen", "mixed", "blackletter", "rocker"])), [(fill, a)], _pick("gl_edge", rng.choice(["white", "triple", "neon"])), rng, bounce=0.4, tilt=rng.choice([0, -0.05, 0.04]))
    o.twinkles(T, 16, (1, 6))
    return " ".join(L), "Worn Skull and Crossbones With Glitter Words", ["skull", "crossbones", "emo", "punk", "grunge"]


def emo_talk(o, rng):
    """A skull that never stops talking."""
    a, b, fill = _roll(rng, ["lime", "hot", "aqua", "purple", "red"], ["glitter", "gel", "hatch"])
    w, h = o.w, o.h
    back(o, _pick("gl_back", rng.choice(["black", "checker", "smoke", "stripes"])), rng.choice([a if a in K.RAMPS else "hot", "purple", "red"]), rng)
    r = min(0.40 * h, 0.24 * w) if w > h else min(0.25 * h, 0.36 * w)
    cx, cy = (0.235 * w, 0.52 * h) if w > h else (0.40 * w, 0.70 * h)
    picture(o, "talker", cx, cy + (1.5 if o.f % 3 == 1 else 0) * o.size, r, a, b, turn=-0.05)
    typed = bool(params.get().word.strip())
    L = _lines(rng, ["BLAH BLAH BLAH", "WHATEVER", "LOL OK", "UGH", "SO ANYWAY", "TALK 2 THE HAND", "NOBODY ASKED"], 3)
    x0, y0, x1, y1 = (0.50 * w, 0.10 * h, 0.96 * w, 0.72 * h) if w > h else (0.10 * w, 0.07 * h, 0.90 * w, 0.40 * h)
    bub = K.mask(w, h, [K._curve([(x0, y0 + 0.2 * (y1 - y0)), (x0 + 0.14 * (x1 - x0), y0), (x1 - 0.12 * (x1 - x0), y0 + 2), (x1, y0 + 0.22 * (y1 - y0)), (x1, y1 - 0.25 * (y1 - y0)), (x1 - 0.15 * (x1 - x0), y1), (x0 + 0.16 * (x1 - x0), y1), (x0, y1 - 0.2 * (y1 - y0))], 7)])
    tail = K.mask(w, h, [[(x0 + 0.01 * w, y1 - 0.24 * (y1 - y0)), (cx + 0.94 * r, cy + 0.66 * r), (x0 + 0.12 * w, y1 - 3)]] if w > h else [[(0.64 * w, y1 - 3), (min(0.97 * w, cx + 1.10 * r), cy + 0.42 * r), (0.78 * w, y1 - 3)]])
    B = bub | tail
    o.fill(K.grow(B, 4 * o.size), C := K.RAMPS[a if a in K.RAMPS else "lime"][2])
    o.fill(K.grow(B, 2 * o.size), "#000000")
    o.fill(B, "#FFFFFF")
    in_ = (x0 + 0.07 * (x1 - x0), y0 + 0.12 * (y1 - y0), x1 - 0.06 * (x1 - x0), y1 - 0.12 * (y1 - y0))
    T, _out = text(o, L, in_, _pick("gl_font", rng.choice(["crooked", "pen", "scratchy", "mixed", "monster"])), [(fill, a)], _pick("gl_edge", "thin"), rng, light=True, gap=0.14, bounce=0.8 + 0.4 * (o.f % 2))
    o.twinkles(T, 10, (1, 5))
    return " ".join(L), "Talking Skull With a Speech Bubble", ["skull", "funny", "speech bubble", "emo"]


def _frame(o, c):
    k = max(1, round(o.size))
    o.fill((o.X < k) | (o.Y < k) | (o.X >= o.w - k) | (o.Y >= o.h - k), c)


def nautical(o, x, y, r, c, turn=0.0):
    """A star of ten darts, one light and one dark."""
    P = [(x + r * (1.0 if i % 2 == 0 else 0.40) * math.sin(TAU * i / 10 + turn), y - r * (1.0 if i % 2 == 0 else 0.40) * math.cos(TAU * i / 10 + turn)) for i in range(10)]
    A = K.mask(o.w, o.h, [P])
    o.fill(K.grow(A, max(1, 1.6 * o.size)), "#FFFFFF")
    o.fill(K.grow(A, max(1, 0.7 * o.size)), "#000000")
    for i in range(10):
        o.fill(K.mask(o.w, o.h, [[(x, y), P[i], P[(i + 1) % 10]]]) & A, c if i % 2 == 0 else "#101014")


def emo_heart(o, rng):
    """A broken heart with stitches, checks and stars round it."""
    a, b, fill = _roll(rng, ["hot", "red", "purple", "lime", "aqua"], ["glitter", "glitter", "feathers", "leopard"])
    w, h = o.w, o.h
    back(o, _pick("gl_back", "black"), a, rng)
    C = K.RAMPS[a if a in K.RAMPS else "hot"]
    p = max(7, round(h / 22))
    band = 2 * p
    run = o.f * p * 2 // max(1, o.many) if o.many > 3 else o.f * p * 2 // 3
    o.fill(((o.Y < band) | (o.Y >= h - band)) & ((o.X + run) // p % 2 == o.Y // p % 2), C[2])
    L = _lines(rng, [q for q in DARK if len(q) < 16], 2)
    r = min(0.31 * h, 0.36 * w)
    cy = 0.42 * h if h < 1.2 * w else 0.36 * h
    pic = _pick("gl_pic", rng.choice(["broken", "broken", "crossed", "bunny"]))
    _P, M = K.shape(w, h, pic if pic in K.PICS else "heart", w / 2, cy, r)
    beat = (1.0, 1.05, 1.02)[o.f % 3] if o.many < 6 else 1 + 0.04 * math.sin(TAU * o.f / o.many)
    o.glow(M, C[2], 10 * o.size, 0.9)
    picture(o, pic, w / 2, cy, r * beat, a, b, fill, _pick("gl_edge", "white"))
    for i in range(7):                                                        # stars of both colours on either side
        for s in (-1, 1):
            q = (0.055 + 0.035 * ((i * 5 + 2) % 3)) * h
            x, y = w / 2 + s * (r * 1.35 + (i % 3) * 0.16 * h + 0.03 * h * (i % 2)), cy + (i // 3 - 0.9) * 0.24 * h + 0.05 * h * (i % 2)
            if i % 3:
                picture(o, "star", x, y, q, a if (i + o.f) % 2 else "silver", b, "glitter", "thin", 0.3 * s + i)
            else:
                nautical(o, x, y, 1.15 * q, C[2] if i % 2 else "#F2F2F2", 0.12 * s * (1 + o.f % 2))
    A, out = text(o, L if h > 1.2 * w else [" ".join(L)], (0.09 * w, (0.72 if h < 1.2 * w else 0.62) * h, 0.91 * w, 0.90 * h), _pick("gl_font", rng.choice(INK)), [("glitter", "silver")], "neon", rng)
    o.twinkles(M, 20, (1, 7))
    flashes(o, M, rng, 2)
    return " ".join(L), "Broken Heart With Stars and Checks", ["emo", "scene", "broken heart", "checkerboard"]


def emo_neon(o, rng):
    a, b, fill = _roll(rng, ["hot", "hot", "purple", "aqua", "lime", "red"], ["glitter", "glitter", "noise"])
    back(o, _pick("gl_back", rng.choice(["black", "black", "smoke"])), a, rng)
    w, h = o.w, o.h
    L = _lines(rng, DARK, 3 if h > 1.15 * w else 2)
    if w > 1.15 * h and len(" ".join(L)) < 15 and "/" not in params.get().word:
        L = [" ".join(L)]
    C = K.RAMPS[a if a in K.RAMPS else "hot"]
    shown = rng.sample(["skull", "talker", "bunny", "crossed", "bat", "broken"], 3)
    for s, (x, y, t) in enumerate(((0.20, 0.335, -0.11), (0.80, 0.335, 0.12), (0.50, 0.30, 0.03)) if w > 1.15 * h else ((0.30, 0.25, -0.11), (0.70, 0.27, 0.12))):  # snapshots, in grey
        z = min(0.30 * h, 0.23 * w if w > 1.15 * h else 0.26 * w)
        c_, s_ = math.cos(t), math.sin(t)
        R = lambda p, q, dy=0.0: [(x * w + u * c_ - v * s_, y * h + u * s_ + v * c_) for u, v in ((-p * z, (-q + dy) * z), (p * z, (-q + dy) * z), (p * z, (q + dy) * z), (-p * z, (q + dy) * z))]
        o.fill(K.mask(w, h, [R(0.80, 1.0)]), "#E8E8E8")
        M = K.mask(w, h, [R(0.70, 0.78, -0.12)])
        o.fill(M, (150 - 90 * np.hypot((o.X - x * w) / z, (o.Y - y * h) / z) + 30 * (o.s.random((h, w)) - 0.5))[..., None].repeat(3, 2).clip(20, 220))
        px, py, k = x * w + 0.12 * z * s_, y * h - 0.12 * z, shown[s]
        if k == "skull":
            W, Q = bones.front(o, px, py - 0.10 * z, 0.46 * z, True, t, 1.0, 11)
            o.fill(W & M, "#F0F0F0")
        elif k == "talker":
            for m, c in bones.side(o, px, py, 0.50 * z, (0, 0.28, 0.12)[o.f % 3], t, True)[0]:
                o.fill(m & M, c)
        elif k == "broken":
            for m, part in K.shape(w, h, k, px, py, 0.50 * z, t)[0]:
                o.glitter(m & M, a if a in K.RAMPS else "hot") if part != "dark" else o.fill(m & M, "#000000")
        else:
            o.sprite(k, px, py, 0.95 * z, a if a in K.RAMPS else "red", "silver", t)
    font = _pick("gl_font", rng.choice(["curly", "curly", "candy", "crooked", "pen", "scratchy"]))
    A, out = text(o, L, (0.07 * w, (0.60 if len(L) < 2 else 0.53) * h, 0.93 * w, 0.93 * h), font, [(fill, a)], _pick("gl_edge", "neon"), rng, gap=0.14, bounce=0.3)
    o.twinkles(A, 14, (1, 5))
    return " ".join(L), "Neon Glitter Words Over Snapshots", ["emo", "scene", "neon", "polaroid"]


def emo_strip(o, rng):
    """Wide bands of checks, stripes, leopard and skulls, the word across them."""
    a, b, fill = _roll(rng, ["hot", "lime", "aqua", "purple", "red"], ["glitter", "glitter", "plaid", "feathers"])
    w, h = o.w, o.h
    o.fill(None, "#000000")
    kinds = ["checker", "stripes", "leopard", "skulls", "stars"]
    rng.shuffle(kinds)
    C, D = K.RAMPS[a if a in K.RAMPS else "hot"], K.RAMPS[b if b in K.RAMPS else "aqua"]
    n, y = 5, 0.0
    hs = [0.16, 0.20, 0.28, 0.20, 0.16]
    for i, (k, q) in enumerate(zip(kinds, hs)):
        y0, y1 = int(y * h), int((y + q) * h)
        y += q
        M = (o.Y >= y0) & (o.Y < y1 - 2)
        t = (y1 - y0) // 3 or 4
        run = (o.f * t * 2) // (3 if o.many < 4 else o.many) * (1 if i % 2 else -1)
        if k == "checker":
            o.fill(M, C[2])
            o.fill(M & (((o.X + run) // t + (o.Y - y0) // t) % 2 == 0), "#000000")
        elif k == "stripes":
            o.fill(M, D[2])
            o.fill(M & ((o.X + o.Y + run) // t % 2 == 0), "#000000")
        elif k == "leopard":
            o.leopard(M, a if a in K.RAMPS else "hot")
        else:
            o.fill(M, "#000000")
            r = 0.40 * (y1 - y0)
            for j in range(int(w / (2.5 * r)) + 2):
                x, y_ = j * 2.5 * r, (y0 + y1) / 2
                if k == "skulls":                                             # every second one nods
                    W, _A = bones.front(o, x, y_ - (0.20 if j % 2 else 0.0) * r + (o.size if (j + o.f) % 3 == 0 else 0), (0.68 if j % 2 else 0.86) * r, j % 2 == 1, 0.0, 0.0)
                    o.fill(W, "#F4F4F4")
                else:
                    picture(o, "star", x, y_, 0.84 * r, [a, b][(j + o.f) % 2], a, "glitter", None, 0.15 * (-1) ** j)
    L = _lines(rng, [q for q in DARK if len(q) < 17] + ["RAWR", "SCENE QUEEN"], 2)
    A, out = text(o, L, box(o, 0.86, 0.54), _pick("gl_font", rng.choice(["monster", "scratchy", "mixed", "tag", "pen", "crooked"])), [(fill, a), (fill, b)], _pick("gl_edge", rng.choice(["white", "triple"])), rng, gap=0.06, tilt=rng.choice([-0.07, 0.07, 0]), bounce=0.4)
    o.twinkles(A, 22, (1, 6))
    return " ".join(L), "Scene Words Over Checks, Stripes and Skulls", ["scene", "emo", "checkerboard", "punk"]


# ---------------------------------------------------------------- from points to a design
TAGS = ["glitter", "glitter graphics", "2000s", "y2k", "retro web", "sparkle", "pixel", "nostalgia", "sticker", "early internet", "gif style", "comment graphic"]


def glit_fire(o, rng):
    """Burning letters."""
    a, _b, fill = _roll(rng, ["red", "red", "orange", "gold", "gold", "hot", "purple", "blue", "aqua", "lime", "silver"], ["glitter"] * 4 + ["pave", "pave", "halves", "gel", "fire"])
    _gas(o, rng.choice([a, a, "red"]))
    back(o, _pick("gl_back", rng.choice(["black"] * 5 + ["fire"])), a, rng)
    L = _lines(rng, HOT, 2)
    font = _pick("gl_font", rng.choice(["shrikhand", "abril", "montserrat_bold", "rocker", "arvo", "chewy", "pirate"]))
    A, out = text(o, L, box(o, 0.86, 0.60, 0.60), font, [(fill, a)], _pick("gl_edge", "fire"), rng, slant=rng.choice([0.0, 0.10]) if font != "shrikhand" else 0, gap=0.16)
    if fill != "fire":
        o.fill(A & ~np.roll(A, max(1, round(1.2 * o.size)), 0), "#FFFFFF", 0.55)
    o.twinkles(A, 12, (2, 7))
    return " ".join(L), "Glitter Letters on Fire", ["fire", "flames", "burning", "pixel fire"]


def emo_fire(o, rng):
    """A skull that burns, and the words under it."""
    a, b, fill = _roll(rng, ["red", "red", "orange", "lime", "blue", "purple", "hot"], ["glitter", "glitter", "fire", "gel"])
    w, h = o.w, o.h
    gas = _gas(o, a)
    back(o, _pick("gl_back", rng.choice(["black", "black", "smoke"])), a, rng)
    tall = h > 1.2 * w
    L = _lines(rng, [q for q in DARK + HOT if len(q) < 17], 2 if tall else 1)
    r = min(0.27 * h, 0.34 * w)
    pic = _pick("gl_pic", rng.choice(["skull", "skull", "crossed", "broken"]))
    old = o.px.copy()
    picture(o, pic, w / 2, 0.47 * h, r, a, b, how=None if pic == "skull" else "ragged", light=pic == "skull")
    at = np.abs(o.px - old).sum(2) > 24                                       # where it stands: that burns
    o.px[:] = old
    o.flames(at, 0.34 * h, gas)
    picture(o, pic, w / 2, 0.47 * h, r, a, b, how=None if pic == "skull" else "ragged", light=pic == "skull")
    T, _out = text(o, L, (0.08 * w, (0.76 if not tall else 0.72) * h, 0.92 * w, 0.95 * h), _pick("gl_font", rng.choice(["monster", "scratchy", "rocker", "blackletter"])), [(fill, a)], _pick("gl_edge", "white"), rng)
    o.twinkles(T, 10, (1, 6))
    return " ".join(L), "Burning Picture of Pixel Flames", ["fire", "flames", "burning", "emo", "pixel fire"]


def size():
    return {"fine": 400, "coarse": 180, "huge": 120}.get(_p("gl_px"), 270)


@functools.lru_cache(maxsize=40)
def _frame_of(draw, seed, w, h, f, many, _key, scale, spark):
    """One frame, kept: a loop has only a few of them."""
    o = K.Art(w, h, seed % (1 << 30), f, many, scale, spark)
    told = draw(o, random.Random(seed))
    return o.done(), told


def squares(doc, layer, A, W, H):
    """The points of a picture as squares: one shape for each colour, runs of one colour in one piece, and a hair under the next so that no line shows."""
    h, w = A.shape[:2]
    Q = Image.fromarray(A).quantize(64, dither=Image.Dither.NONE)
    P, I = np.array(Q.getpalette()[:192] + [0] * 192).reshape(-1, 3)[:64], np.asarray(Q)
    x, y = W / w, H / h
    e = 0.10 * x
    count = np.bincount(I.ravel(), minlength=64)
    order = np.argsort(-count)
    hexa = lambda c: "#%02X%02X%02X" % tuple(int(v) for v in c)
    doc.background = hexa(P[order[0]])
    L = doc.layer(layer)
    n, under = 4, {}                                                           # where no point of the page shows, blocks of about that colour lie underneath: made small, no page shines through the seams
    for j in range(0, h, n):
        for i in range(0, w, n):
            q = I[j:j + n, i:i + n].ravel()
            if not (q == order[0]).any():
                under.setdefault(int(np.bincount(q).argmax()), []).append((i * x, j * y, min(w, i + n) * x, min(h, j + n) * y))
    for c, R in under.items():
        p = Path()
        for u0, v0, u1, v1 in R:
            p.M(u0, v0)
            p.L(u1, v0)
            p.L(u1, v1)
            p.L(u0, v1)
            p.Z()
        L.append(Shape(p, fill=hexa(P[c])))
    runs = {}
    for j in range(h):
        r = I[j]
        cut = np.flatnonzero(np.diff(r)) + 1
        for a, b in zip([0, *cut.tolist()], [*cut.tolist(), w]):
            runs.setdefault(int(r[a]), {}).setdefault((a, b), []).append(j)
    for c in order:
        if c == order[0] or int(c) not in runs:
            continue
        p = Path()
        for (a, b), J in runs[int(c)].items():                                # the same run in several rows is one tall piece
            s = J[0]
            for j, k in zip(J, J[1:] + [None]):
                if k != j + 1:
                    u0, v0, u1, v1 = a * x, s * y, min(W, b * x + e), min(H, (j + 1) * y + e)
                    p.M(u0, v0)
                    p.L(u1, v0)
                    p.L(u1, v1)
                    p.L(u0, v1)
                    p.Z()
                    s = k
        L.append(Shape(p, fill=hexa(P[c])))
    return [hexa(P[c]) for c in order[:5]]


def frames(style, p):
    """How many pictures the loop has."""
    get = (lambda k: p.get(k, "auto")) if isinstance(p, dict) else (lambda k: getattr(p, k, "auto"))
    hot = style in FIERY or "fire" in (get("gl_fill"), get("gl_edge"), get("gl_back"))      # (fire needs room to climb)
    return {"two": 2, "six": 6, "twelve": 12}.get(get("gl_loop"), 12 if hot else 3)


def make(draw, style, genre="Glitter Graphic"):
    def generator(rng, W, H, pal=None):
        from .geoart import _out
        p = params.get()
        seed = getattr(rng, "seed_no", None) or rng.randrange(1 << 30)
        short = size()
        k = short / min(W, H)
        w, h = max(8, round(W * k)), max(8, round(H * k))
        t = anim.t()
        many = frames(style, p)
        rate = {"slow": 5, "fast": 15}.get(_p("gl_rate"), 10)
        f = 0 if t is None else int(t * anim.seconds() * rate + 1e-6) % many
        scale = short / 270 * (0.4 + 0.6 * _dial("lt_spikes", 0.0, 4.0))
        key = repr(sorted((a, b) for a, b in p.to_dict().items() if a.startswith(("gl_", "lt_")) or a == "word"))
        A, (word, kind, extra) = _frame_of(draw, seed, w, h, f, many, key, max(0.4, scale), _dial("lt_wild", 0.0, 6.0))
        doc = Doc(W, H, "#000000")
        doc.points = (w, h)
        doc.paint = lambda a, b: Image.fromarray(A).resize((a, b), Image.NEAREST)
        cols = ["#FF4CC0", "#FFFFFF", "#000000"]
        if t is None and not anim.QUICK.get():
            cols = squares(doc, "Points", A, W, H)
        else:
            doc.layer("Points")
            doc.background = "#%02X%02X%02X" % tuple(int(v) for v in A[0, 0])
        nice = word.title() if word else kind
        title = f"{nice} {genre}, {kind}, Sparkling Pixel Art in Early 2000s Internet Style"
        return doc, _out(style, f"{nice} {genre}", title, [f"{nice} Glitter Text", "Y2K Glitter Graphic", "Retro Web Sparkle"], f"{nice}: a sparkling glitter graphic made of pixels, as on profile pages of the early 2000s.",
                         TAGS + [*extra, *[q.lower() for q in word.split() if len(q) > 2]], cols[:3], doc.background)
    return generator


FIERY = {"glit_fire", "emo_fire", "gang_fire"}
STYLES = {"glit_name": "Glitter name with a chrome edge", "glit_love": "I ♥ something", "glit_cute": "Bubbly comment with frayed glitter", "glit_script": "Slanted glitter script, edge of gold", "glit_pic": "Sparkling picture (butterfly, peace sign, lips...)",
          "glit_wall": "Words on a tiled page background", "glit_mosaic": "Creature made of blinking hearts", "glit_page": "A whole profile page",
          "emo_words": "Emo: scratched words, skulls, red smoke", "emo_bones": "Emo: worn skull and crossbones", "emo_talk": "Emo: talking skull", "emo_heart": "Emo: broken heart, stars and checks", "emo_neon": "Emo: neon words over snapshots", "emo_strip": "Scene: checks, stripes, leopard, skulls",
          "glit_fire": "Burning letters, pixel fire", "emo_fire": "Emo: burning skull, pixel fire"}
DRAW = {k: globals()[k] for k in STYLES}
GENERATORS = {k: make(v, k, "Emo Glitter Graphic" if k.startswith("emo_") else "Glitter Graphic") for k, v in DRAW.items()}
