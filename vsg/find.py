"""Search by keyword: which styles fit what somebody typed. Used by the Create page of the PC app, the style finder and the phone page,
so the same word brings the same designs everywhere.

A style fits through its name (best), through the tags its designs always get, or through words only some of its designs get."""
import functools
import re

from . import batch

# a search word also finds these related words
RELATED = {
    "valentine": ["heart", "love", "valentine", "romantic", "coquette"], "love": ["heart", "love", "valentine", "wedding"],
    "christmas": ["christmas", "xmas", "winter", "snow", "advent", "festive"], "xmas": ["christmas", "xmas", "winter", "snow"],
    "winter": ["winter", "snow", "christmas", "xmas"], "halloween": ["halloween", "spooky", "pumpkin", "ghost", "skull"],
    "easter": ["easter", "egg", "spring", "bunny"], "spring": ["spring", "easter", "flower", "floral", "botanical", "tulip"],
    "lunar": ["lunar", "chinese", "goat", "lantern"], "goat": ["goat", "lunar", "chinese", "sheep"], "chinese": ["lunar", "chinese", "goat", "lantern"],
    "ramadan": ["ramadan", "eid", "islamic", "crescent"], "eid": ["ramadan", "eid", "islamic"],
    "money": ["money", "finance", "coin", "crypto", "bank", "dollar", "stock"], "crypto": ["crypto", "bitcoin", "blockchain", "coin"],
    "ai": ["ai", "artificial", "neural", "robot", "futuristic", "machine"], "tech": ["tech", "digital", "circuit", "cyber", "data"],
    "map": ["map", "globe", "world", "country"], "flag": ["flag"], "kids": ["kids", "kawaii", "worksheet", "school", "cute"],
    "pattern": ["pattern", "seamless"], "seamless": ["seamless", "pattern"], "frame": ["frame", "border", "badge"],
    "border": ["border", "frame", "divider", "garland"], "icon": ["icon", "symbol"],
    "retro": ["retro", "vintage", "groovy", "y2k", "70s", "80s", "synthwave"], "vintage": ["vintage", "retro", "engraving"],
    "sport": ["sport", "football", "soccer", "basketball", "baseball", "court", "field", "fitness"],
    "food": ["food", "coffee", "fruit", "kitchen", "bakery"], "music": ["music", "note", "guitar", "equalizer", "dj"],
    "monster": ["monster", "creature", "demon", "devil"], "scary": ["spooky", "horror", "skull", "ghost", "creepy"], "horror": ["horror", "spooky", "skull", "gore", "creepy"], "spooky": ["spooky", "halloween", "ghost", "skull", "horror"],
    "trippy": ["psychedelic", "optical", "op", "trippy", "melting", "warped"], "psychedelic": ["psychedelic", "trippy", "melting", "groovy"], "sea": ["sea", "ocean", "underwater", "marine", "beach"], "ocean": ["ocean", "sea", "underwater", "marine", "wave"],
    "space": ["space", "planet", "galaxy", "rocket", "astronaut", "alien"], "ufo": ["ufo", "alien"], "alien": ["alien", "ufo", "extraterrestrial"], "town": ["town", "city", "village", "street"], "city": ["city", "town", "skyline", "street", "building"],
    "flower": ["flower", "floral", "rose", "bouquet", "blossom", "tulip", "daisy"], "plant": ["plant", "leaf", "botanical", "cactus", "monstera"], "car": ["car", "vehicle", "truck", "traffic"], "dog": ["dog", "puppy"], "cat": ["cat", "kitten"],
    "8bit": ["8bit", "pixel", "bit"], "pixel": ["pixel", "8bit", "bitmap", "dither"], "3d": ["3d", "isometric"], "dither": ["dither", "dithered", "bitmap", "bayer"], "dithered": ["dither", "dithered", "bitmap", "bayer"],
    "person": ["people", "person", "character", "portrait", "man", "woman"], "people": ["people", "person", "crowd", "portrait", "man", "woman"], "sexy": ["romantic", "love"], "rave": ["rave", "techno", "party", "neon"], "neon": ["neon", "glowing", "glow", "synthwave"],
    "hand": ["hand", "finger", "fist", "gesture"], "finger": ["finger", "hand"], "fist": ["fist", "hand"], "gesture": ["gesture", "hand"], "palm": ["palm"], "peace": ["peace"],
    "lego": ["brick"], "disco": ["disco", "mirror"], "drank": ["syrup", "cup"], "lean": ["syrup", "cup"], "diamond": ["diamond", "gem", "rhinestone"], "jewel": ["gem", "jewel", "diamond", "stone"], "gem": ["gem", "diamond", "rhinestone"], "bling": ["bling", "diamond", "stone"],
    "face": ["face", "head", "portrait"], "head": ["head", "face"], "skeleton": ["skeleton", "skull"], "bone": ["bone", "skull", "skeleton"], "slime": ["slime", "goo", "drip"], "goo": ["goo", "slime"], "drip": ["drip", "dripping", "slime"],
    "insect": ["insect", "moth", "butterfly", "bee", "beetle", "spider"], "bug": ["bug", "moth", "butterfly", "beetle", "spider"], "fire": ["fire", "flame", "burning"], "flame": ["flame", "fire", "burning"], "thunder": ["lightning", "bolt", "storm"], "lightning": ["lightning", "bolt"],
    "smiley": ["smiley", "smiling", "emoji"], "emoji": ["emoji", "smiley", "smiling"], "computer": ["computer", "laptop", "desktop", "retro computer"], "clay": ["clay", "claymation", "blob"], "claymation": ["claymation", "clay", "blob"], "tornado": ["tornado", "twister", "vortex"], "vortex": ["vortex", "tornado", "whirl"],
    "animal": ["animal", "dog", "cat", "beast", "wildlife"], "toy": ["toy", "brick", "plush"], "planet": ["planet", "space", "moon"], "lamp": ["lamp", "lava"], "lava": ["lava", "liquid"], "glasses": ["glasses", "sunglasses", "shades"], "sunglasses": ["sunglasses", "shades", "glasses"], "shades": ["shades", "sunglasses"],
    "eye": ["eye", "eyeball"], "eyeball": ["eyeball", "eye"], "mouth": ["mouth", "lip"], "kiss": ["kiss", "lip"], "knife": ["knife", "dagger"], "sword": ["sword", "dagger"], "checker": ["checker", "checkerboard", "checkered"], "checkered": ["checkered", "checkerboard", "checker"], "rhinestone": ["rhinestone", "gem"],
}
SKIP = {"a", "an", "the", "of", "with", "and", "in", "on", "for", "to", "some", "design", "designs", "art", "picture", "pictures", "image", "vector", "background", "wallpaper", "wallpapers", "style"}
COLORS = set("black white red blue green yellow orange pink purple brown grey gray teal turquoise beige cream navy gold golden silver dark light bright pastel colorful".split())
_INDEX = []
# solid things whose labels and tags do not say so
SOLID = ("copy_drag", "heat_vision", "gem_studs", "bling_head")
_OPTS = {}            # style: {word: [(setting, value, how well)]}


@functools.lru_cache(20000)
def _one(w):
    """Singular, near enough."""
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith(("ches", "shes", "xes", "sses")):
        return w[:-2]
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us")) else w


_BY_HAND = re.compile(r"\b(?:by hand|second hand|free ?hand|hands? on)\b|\bhand[ -]?(?=(?:drawn|made|lettered|lettering|writing|written|inked|painted|crafted|cut|sketched|carved|sewn|held|stitched|drawing|poured|style|styles|dipped|picked|print|printed|tool|tools|saw)\b)")


def plain(text):
    """Small letters, without the hand in "hand drawn": whoever looks for hands wants to see some."""
    return _BY_HAND.sub(" ", str(text).lower())


def _split(text):
    return {_one(w) for w in re.findall(r"[a-z0-9]+", plain(text))}


def _options():
    """What can be asked for within a style ("Peace sign" among the things that are copied), by the words of its name. From findopts.py."""
    if not _OPTS:
        try:
            from .findopts import ROWS
        except ImportError:
            ROWS = ""
        for r in ROWS.strip().split("\n"):
            q = r.split("|")
            if len(q) == 5:
                for st in q[3].split():
                    for w in {_one(x) for x in q[4].split()}:
                        _OPTS.setdefault(st, {}).setdefault(w, []).append((q[0], q[1], float(q[2])))
        _OPTS.setdefault("", {})
    return _OPTS


def is_option(key):
    return any(key == q[0] for d in _options().values() for v in d.values() for q in v)


def _asked(style, w):
    """The settings with which this style shows the word, or else a related one."""
    mine = _options().get(style, {})
    got = mine.get(w, [])
    if not got:
        for k in RELATED.get(w, []):
            got = got + mine.get(_one(k), [])
    return got


def dress(cat, style, words, p, seed):
    """Settings p (RenderParams, or what of them was changed), turned to what was searched for: among copied things the hand, when it was "hand".
    What the user has set by hand stays."""
    import dataclasses
    import random
    from .params import RenderParams
    if not words or isinstance(words, dict) or style not in _options():
        return p
    row = next((r for r in _index() if r[:2] == (cat, style)), None)
    plain_, has = RenderParams(), lambda k: p.get(k, getattr(plain_, k)) if isinstance(p, dict) else getattr(p, k) if p is not None else getattr(plain_, k)
    words = [_one(w) for w in words]
    new, r = {}, random.Random((seed or 0) ^ 0x5EA2C4)
    for w in words:
        if row and w in row[4]:                                               # it always shows that
            continue
        if row and not _options()[style].get(w) and any(_has(_one(k), row[2] | row[4]) for k in RELATED.get(w, [])):
            continue                                                          # "lego": they are bricks anyway
        got = [q for q in _asked(style, w) if q[0] not in new and has(q[0]) == getattr(plain_, q[0])]
        if not got or any(k in new and v == new[k] for k, v, _f in _asked(style, w)):
            continue
        also = lambda q: sum(any(o[:2] == q[:2] for o in _asked(style, x)) for x in words)
        top = max((also(q), q[2]) for q in got)
        q = r.choice([q for q in got if (also(q), q[2]) == top])
        new[q[0]] = q[1]
    if not new:
        return p
    return {**(p or {}), **new} if p is None or isinstance(p, dict) else dataclasses.replace(p, **new)


def _set(style, w, p):
    """Is a setting already turned to this word?"""
    has = (lambda k: p.get(k)) if isinstance(p, dict) else lambda k: getattr(p, k, None)
    return p is not None and any(has(k) == v for k, v, _f in _asked(style, w))


def shows(cat, style, words, meta, p=None):
    """Does a finished design show what was searched for, as far as its words tell?"""
    need = [w for w in _sometimes(cat, style, words) if not _set(style, w, p)]
    return not need or all(_has(w, _told(meta)) for w in need)


def _index():
    if not _INDEX:
        try:
            from .findwords import ROWS
        except ImportError:
            ROWS = ""
        tags = {}
        for r in ROWS.strip().split("\n"):
            q = r.split("|")
            if len(q) == 4:
                tags[q[0], q[1]] = (_split(q[2]), _split(q[3]))
        for cat, (_kind, mod) in batch.CATEGORIES.items():
            for st, label in mod.STYLES.items():
                if st in mod.GENERATORS and st != "festive" and st not in batch.ASKED_ONLY:
                    always, some = tags.get((cat, st), (set(), set()))
                    if st in SOLID or st.startswith(("head_", "echo_")):
                        always = always | {"3d"}
                    _INDEX.append((cat, st, _split(label) | _split(st.replace("_", " ")), _split(cat), always, some))
    return _INDEX


# words that only begin like the one typed, and mean something else ("header" is a tag of most tech backgrounds)
UNLIKE = {"hand": ("handle", "handlebar", "handstyle", "handwriting", "handwritten", "handball", "handbag", "handmade", "handyman", "handdrawn", "handcrafted", "handicraft"),
          "head": ("header", "headline", "headphone", "headset", "heading")}


def _has(w, words):
    return w in words or len(w) > 3 and any(h.startswith(w) and h not in UNLIKE.get(w, ()) for h in words)


def _fit(w, row):
    """How well one word fits one style: 1 in its name, less through tags, 0 not at all."""
    _c, _s, name, cat, always, some = row
    if _has(w, name):
        return 1.0
    if _has(w, cat):
        return 0.8
    if _has(w, always):
        return 0.6
    opts = _options().get(_s, {})
    if w in opts:
        return max(q[2] for q in opts[w])
    kin = [_one(k) for k in RELATED.get(w, []) if _one(k) != w]
    if any(_has(k, name) for k in kin):
        return 0.5
    if any(_has(k, cat) for k in kin):
        return 0.4
    if any(k in opts for k in kin):
        return 0.4
    return 0.2 if _has(w, some) else 0.0


# places people call by other names, and their people ("japanese flag")
ALIAS = {"usa": "US", "u s a": "US", "us": "US", "america": "US", "american": "US", "united states of america": "US", "stars and stripes": "US", "uk": "GB", "britain": "GB", "great britain": "GB", "british": "GB",
         "union jack": "GB", "english": "GB-ENG", "scottish": "GB-SCT", "welsh": "GB-WLS", "holland": "NL", "dutch": "NL", "czech republic": "CZ", "czech": "CZ", "uae": "AE", "emirates": "AE", "korea": "KR", "korean": "KR",
         "ivory coast": "CI", "cote d ivoire": "CI", "burma": "MM", "swaziland": "SZ", "macedonia": "MK", "washington dc": "US-DC", "dc": "US-DC", "washington d c": "US-DC", "european": "EU", "europe": "EU", "vatican": "VA",
         "mexican": "MX", "canadian": "CA", "japanese": "JP", "chinese": "CN", "german": "DE", "french": "FR", "italian": "IT", "spanish": "ES", "portuguese": "PT", "brazilian": "BR", "argentinian": "AR", "argentine": "AR",
         "indian": "IN", "russian": "RU", "ukrainian": "UA", "polish": "PL", "swedish": "SE", "norwegian": "NO", "danish": "DK", "finnish": "FI", "icelandic": "IS", "irish": "IE", "greek": "GR", "turkish": "TR", "swiss": "CH",
         "austrian": "AT", "belgian": "BE", "hungarian": "HU", "romanian": "RO", "bulgarian": "BG", "croatian": "HR", "serbian": "RS", "israeli": "IL", "palestinian": "PS", "egyptian": "EG", "moroccan": "MA", "nigerian": "NG",
         "kenyan": "KE", "south african": "ZA", "ethiopian": "ET", "ghanaian": "GH", "jamaican": "JM", "cuban": "CU", "haitian": "HT", "dominican": "DO", "puerto rican": "PR", "colombian": "CO", "venezuelan": "VE", "peruvian": "PE",
         "chilean": "CL", "ecuadorian": "EC", "bolivian": "BO", "australian": "AU", "new zealander": "NZ", "filipino": "PH", "philippine": "PH", "vietnamese": "VN", "thai": "TH", "indonesian": "ID", "malaysian": "MY", "pakistani": "PK",
         "bangladeshi": "BD", "iranian": "IR", "iraqi": "IQ", "lebanese": "LB", "syrian": "SY", "saudi": "SA", "afghan": "AF", "hawaiian": "US-HI", "texan": "US-TX", "californian": "US-CA"}
# also a thing, a name or a whole theme of its own: these mean the flag only next to the word "flag"
ALSO = {"turkey", "jersey", "chad", "guinea", "china", "us", "usa", "america", "american", "united states", "united states of america", "korea", "europe", "european", "jackson", "madison"}
_PLACES = {}


def _plain(text):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.findall(r"[a-z0-9]+", t))


def place(query):
    """Is a country, state, region or city named? -> (flag codes, the other words) or None."""
    from . import flags
    if not _PLACES:
        table = flags.flagdata.table()
        for c in sorted((c for c in table if not c.startswith(("H-", "X-"))), key=lambda c: "-" not in c):        # Georgia: the country, but see below
            _PLACES[_plain(flags.info(c)[0].split(" (")[0])] = [c]
        for c in table:                                                       # a name that two places share gives both
            k = _plain(flags.info(c)[0].split(" (")[0])
            if c not in _PLACES.get(k, [c]) and not c.startswith(("H-", "X-")):
                _PLACES[k].append(c)
        _PLACES.update({k: [c] for k, c in ALIAS.items() if c in table})
    w = _plain(query).split()
    flag = any(q in ("flag", "flags") for q in w)
    w = [q for q in w if q not in ("flag", "flags", "the", "of", "state", "a", "an")] if flag else w
    codes, rest, i = [], [], 0
    while i < len(w):                                                         # the longest names first; several places are fine
        for n in range(min(5, len(w) - i), 0, -1):
            k = " ".join(w[i:i + n])
            if k in _PLACES and (flag or k not in ALSO and k not in ALIAS or k in ("uk", "britain", "great britain", "uae", "holland", "ivory coast", "cote d ivoire", "burma", "czech republic", "great britain")):
                codes += [c for c in _PLACES[k] if c not in codes]
                i += n
                break
        else:
            rest.append(w[i])
            i += 1
    rest = [q for q in rest if q not in SKIP and q != "state"]
    return (codes, rest) if codes and (flag or not rest) else None


def _flags_of(codes, rest, allowed, only=False):
    """The styles for the flags of some places; the other words choose among them ("texas flag sunset")."""
    from . import flags
    cat = "Flags of the world"
    st = [s for s in flags.ONE_FLAG if allowed is None or s in allowed.get(cat, ())] or flags.ONE_FLAG
    rows = {r[1]: r for r in _index() if r[0] == cat and r[1] in st}
    fit = {s: sum(_fit(_one(w), r) for w in rest) for s, r in rows.items()}
    best = {s: f for s, f in fit.items() if f >= 0.5}
    keep = best or {s: 1.0 for s in st}
    names = [flags.info(c)[0].split(" (")[0] for c in codes]
    pools, weights = {cat: list(keep)}, {(cat, s): max(0.2, f) for s, f in keep.items()}
    if not rest and not only:                                                              # and the posters of its cities
        from .pixcity import cities_of
        if cities_of(codes) and (allowed is None or "city_poster" in allowed.get("Isometric", ())):
            pools["Isometric"], weights["Isometric", "city_poster"] = ["city_poster"], 1.0
    return {"pools": pools, "weights": weights, "n": len(keep) + ("Isometric" in pools), "words": names[:3], "close": [], "countries": ",".join(codes)}


def search(query, allowed=None):
    """What fits. allowed: {category: styles} to choose from (None: everything). Returns {"pools": {category: [styles]},
    "weights": {(category, style): 0..1}, "n": how many, "words": the words that were used, "close": other words to try if none fit,
    "countries": the flag codes when a place was named (then params.countries has to be set to it)}."""
    where = place(query)
    if where:
        return _flags_of(*where, allowed, "flag" in str(query).lower())
    typed = {_one(w): w for w in re.findall(r"[a-z0-9]+", plain(query))[::-1] if w not in SKIP}
    words = list(typed)[::-1][:6]
    rows = [r for r in _index() if allowed is None or r[1] in allowed.get(r[0], ())]
    fits = {w: {(r[0], r[1]): f for r in rows for f in (_fit(w, r),) if f} for w in words}
    for w in [w for w in words if not fits[w] and len(w) > 4]:                # "mushrom": a slip of the keys
        for k in close([w], 0.84)[:1]:
            fits[w] = {(r[0], r[1]): f for r in rows for f in (_fit(k, r),) if f}
            if fits[w]:
                fits[k], typed[k] = fits.pop(w), k
                words[words.index(w)] = k
    use = [w for w in words if fits[w]]                                       # a word nobody knows doesn't spoil the others
    use = [w for w in use if w not in COLORS] or use                          # "blue roses": it is the roses that count
    both = {}
    if use:
        keys = set.intersection(*(set(fits[w]) for w in use))
        both = {k: min(fits[w][k] for w in use) for k in keys}
        if not both:                                                          # nothing has them all: what has any
            for w in use:
                for k, f in fits[w].items():
                    both[k] = max(both.get(k, 0), f * 0.8)
    if any(w in _PLACES for w in use):                                        # "turkey" is the bird here: not one flag in a hundred
        rest = {k: f for k, f in both.items() if k[0] != "Flags of the world" or f >= 0.5}
        both = rest or both
    sure = {k: f for k, f in both.items() if f >= 0.3}
    if len(sure) >= 8:                                                        # leave out what only sometimes shows it
        both = sure
    if any(f >= 0.6 for f in both.values()) and sum(f >= 0.6 for f in both.values()) >= 4:
        both = {k: f for k, f in both.items() if f >= 0.6}                    # enough true hits: no need for the merely related
    for k in both:                                                            # what can show it in many ways comes up more often than what always looks alike
        n = max((len({q[:2] for q in _options().get(k[1], {}).get(w, [])}) for w in use), default=0)
        both[k] *= 1 + min(1.5, 0.3 * (n - 1)) if n > 1 else 1
    for w in use:                                                             # a thing that sixteen styles can have hovering about is not sixteen times as likely
        many = {}
        for c, st in both:
            for q in _options().get(st, {}).get(w, [])[:1]:
                many.setdefault(q[:2], []).append((c, st))
        for L in many.values():
            for k in L if len(L) > 4 else ():
                both[k] *= 4 / len(L)
    pools = {}
    for r in rows:
        if (r[0], r[1]) in both:
            pools.setdefault(r[0], []).append(r[1])
    return {"pools": pools, "weights": both, "n": len(both), "words": [typed[w] for w in use], "close": [] if both else close(words)}


def _sometimes(cat, style, words):
    """The words this style only shows in some of its designs."""
    for c, s, _name, _cat, always, some in _index():
        if (c, s) == (cat, style):
            return [w for w in map(_one, words) if not _has(w, always) and _has(w, some)]
    return []


PEEK = {"brick_models": ("bricks", "peek"), "brick_animals": ("bricks2", "peek_animals"), "brick_rides": ("bricks2", "peek_rides"), "brick_holidays": ("bricks2", "peek_days"), "brick_rooms": ("bricks2", "peek_rooms"), "city_poster": ("pixcity", "peek"), "type_poster": ("geoart64", "peek"), "us_days": ("flagposter", "peek_days")}


def _seed_for(style, words, seed, r):
    """A seed whose design shows as many of the words as any of them can."""
    import importlib
    from .params import subject
    mod, fn = PEEK[style]
    things = getattr(importlib.import_module("vsg." + mod), fn)()
    n = {k: sum(_has(w, _split(t)) for w in words) for k, t in things.items()}
    best = max(n.values())
    if best:
        for _ in range(4000):
            if n[subject(seed, things)] == best:
                break
            seed = r.randrange(10 ** 6, 10 ** 7)
    return seed


def make_one(kind_mod, cat, style, seed, W, H, mood, season=None, rp=None, words=(), tries=9, patience=5.0):
    """batch.make_one for a search: a style that only sometimes shows what was asked for is drawn again until it does.
    Returns (doc, info, meta, the seed that was used)."""
    import random
    import time
    if isinstance(words, dict):
        return _alike(kind_mod, style, seed, W, H, mood, season, rp, words, time.time() + patience)
    end = time.time() + patience                                             # a slow style is not drawn over and over
    need = [w for w in _sometimes(cat, style, words) if not _set(style, w, rp)] if words else []
    first, r = None, random.Random(seed)
    if need and style in PEEK:                                                # these tell what they show before they are drawn
        seed = _seed_for(style, need, seed, r)
    for _ in range(tries if need else 1):
        doc, info, meta = batch.make_one(kind_mod, style, seed, W, H, mood, season, rp)
        got = _split(" ".join([str(meta.get("title", "")), str(info.get("subject", ""))] + [str(t) for t in list(info.get("tags", [])) + list(info.get("motifs", []))]))
        if all(_has(w, got) for w in need):
            return doc, info, meta, seed
        first = first or (doc, info, meta, seed)
        if time.time() > end:
            break
        seed = r.randrange(10 ** 6, 10 ** 7)
    return first


def _lines(img):
    """Where a picture changes, coarsely and whatever its colours: 14 x 14 numbers."""
    import numpy as np
    from PIL import Image
    a = np.asarray(img.convert("L").resize((56, 56), Image.BOX), float)
    g = np.hypot(np.diff(a, axis=1, append=a[:, -1:]), np.diff(a, axis=0, append=a[-1:])).reshape(14, 4, 14, 4).mean((1, 3))
    g = g - g.mean()
    return g / (np.sqrt((g ** 2).sum()) + 1e-9)


def _told(meta):
    return set(_split(" ".join([str(meta.get("title", ""))] + [str(k) for k in meta.get("keywords", [])])))


def likeness(meta, img, seed):
    """What "More like this" looks for, to hand to make_one as words."""
    return {"told": sorted(_told(meta)), "lines": [round(float(q), 4) for q in _lines(img).ravel()], "not": seed}


def _alike(kind_mod, style, seed, W, H, mood, season, rp, want, end, tries=9):
    """Of a few designs in the style, the one that is most like another: told in the same words, busy in the same places."""
    import random
    import time
    import numpy as np
    from .export import render
    r, best, told, lines = random.Random(seed), None, set(want["told"]), np.array(want["lines"]).reshape(14, 14)
    for _ in range(tries):
        if seed == want["not"]:
            seed += 1
        doc, info, meta = batch.make_one(kind_mod, style, seed, W, H, mood, season, rp)
        q = _told(meta)
        score = len(q & told) / max(1, len(q | told)) + 0.45 * float((_lines(render(doc, 112)) * lines).sum())
        if best is None or score > best[0]:
            best = (score, doc, info, meta, seed)
        if score > 1.15 or time.time() > end:
            break
        seed = r.randrange(10 ** 6, 10 ** 7)
    return best[1:]


def close(words, like=0.72):
    """Known words that look like the ones typed."""
    import difflib
    know = sorted({w for r in _index() for g in r[2:5] for w in g if len(w) > 2} | {w for d in _options().values() for w in d if len(w) > 2})
    out = []
    for w in words:
        out += difflib.get_close_matches(w, know, 2, like)
    return list(dict.fromkeys(out))[:3]
