"""Plain flag posters (own designs): big type and one or two dithered waving flags, nothing else. They go with flag_brutal in vsg/flagart.
  flag_type - one country, six ways to set its name
  flag_duo  - two countries, a name and a flag each"""
import unicodedata
from fractions import Fraction

from . import flags
from .core import luminance
from .flagart import Raster, _kind, _lay, _main, _pair_info, _tags, _two
from .flagcam import U
from .flaglook import WORDS, pick
from .flags import _info, _is_state, _name, _pick_fx, flag_shapes, info, ratio


def _ascii(t):
    return unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().upper().replace("-", " ")


def _colors(code, n=4):
    return _main(flag_shapes(code, 0, 0, U), n)


def _facts(code):
    cs = _colors(code)
    reg = info(code)[1] if not _is_state(code) else flags.GROUPS[flags.group_of(code)]["country"]
    return [f"FLAG OF {_ascii(_name(code))}", _ascii(reg), f"{len(cs)} COLORS" if len(cs) > 1 else "1 COLOR", " / ".join(cs[:3]),
            "RATIO %d TO %d" % Fraction(ratio(code)).limit_denominator(30).as_integer_ratio(), code.replace("CITY-", "").replace("-", " ")]


def _lines(t, most=11):
    """A long name on two lines of about the same length."""
    w = t.split()
    if len(t) <= most or len(w) < 2:
        return [t]
    i = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return [" ".join(w[:i]), " ".join(w[i:])]


def _paper(rng, *codes):
    """Paper and ink. The paper is never a colour of the flag, and coloured type never the flag's main colours: they would run together."""
    light = [("#E9E6DC", "#141316"), ("#D8DAD6", "#141316"), ("#F0E9DA", "#141316")]
    P = light * 2 + ([("#0F0E13", "#F1EFE6")] * 3 if all(luminance(c) > 0.03 for k in codes for c in _colors(k)[:3]) else [])
    own = [c for k in codes for c in _colors(k)[2:] if 0.03 < luminance(c) < 0.33 and c not in [q for j in codes for q in _colors(j)[:2]]]
    return rng.choice(P + [("#F0E9DA", c) for c in own[:2]])


class Board:
    def __init__(o, rng, W, H, paper, ink, look="dither"):
        o.look = look
        from . import geoart51 as b
        from .geoart62 import Grid
        o.b, o.rng, o.W, o.H = b, rng, W, H
        o.p = b.Page(W, H, paper, ink)
        o.ink, o.paper, o.m = ink, paper, o.p.m
        o.M, o.h = o.m * 0.05, o.m * 0.0165
        o.g = Grid(W, H, paper, rng.choice([180, 200, 230]), 100000)
        o.top, o.bot = o.M + o.h * 2.5, H - o.M - o.h * 2.5                    # between the two rows of small type
        o.tall = H > W * 1.1

    def flag(o, code, x0, y0, x1, y1):
        """The flag as large as fits, never past the edge of the page or over the small type."""
        x0, x1 = max(x0, o.M * 0.5), min(x1, o.W - o.M * 0.5)
        y0, y1 = max(y0, o.top), min(y1, o.bot)
        if o.look != "dither":
            from . import flaglook
            return flaglook.draw(o, o.look, code, (x0, y0, x1, y1))
        _lay(o.g, Raster(o.rng, code, o.g.cols, o.g.rows, tuple(q / o.g.px for q in (x0, y0, x1, y1))))

    def name(o, t, x0, y0, x1, y1, hollow=False, c=None):
        P = o.p.word(t, x0, y0, x1, y1)
        o.p.hollow(P, o.m * 0.003, c) if hollow else o.p.put(P, c)

    def stand(o, t, x0, y0, x1, y1, down=False, hollow=False):
        """A name that runs up (or down) the page."""
        q = o.p.word(t, 0, 0, y1 - y0, x1 - x0)
        P = o.b._bend(q, (lambda x, y: (x1 - y, y0 + x)) if down else (lambda x, y: (x0 + y, y1 - x)))
        o.p.hollow(P, o.m * 0.003) if hollow else o.p.put(P)

    def rows(o, a, b):
        o.g.finish(o.p.doc, "Flag")
        o.p.doc.layer("Type")
        for y, L in ((o.M, a), (o.H - o.M - o.h, b)):
            w = (o.W - 2 * o.M) / max(1, len(L))
            for i, t in enumerate(L):
                o.p.text(t, o.M + w * i, y, o.p.fits(t, w * 0.92, o.h))


LAYS = ["frame", "steps", "sides", "corner", "bars", "end"]


def layout(o, lay, word, place, gap_=1.0):
    """Set a word in one of six ways; place(x0, y0, x1, y1) puts the picture where the room for it is."""
    rng = o.rng
    v, ch = rng.uniform, rng.choice
    p, m, M, top, bot, tall, W = o.p, o.m, o.M, o.top, o.bot, o.tall, o.W
    L = _lines(word, 11 if tall else 15)
    most = max(len(t) for t in L)
    wide = lambda t, x1, h: min(x1, h * 0.95 * len(t)) if len(t) < 0.55 * most else x1       # a short second line is not pulled to the full width
    R, hh = W - M, bot - top
    if lay == "sides" and len(word) > 16:
        lay = "frame"
    if lay == "frame":                                                        # the name above and again below, the picture between
        k = hh * (0.17 if tall else 0.27) * (1 if len(L) == 1 else 1.35)
        gap = m * 0.012
        for y, hol in ((top, False), (bot - k, True)):
            q = (k - gap * (len(L) - 1)) / len(L)
            for i, t in enumerate(L):
                o.name(t, M, y + i * (q + gap), M + wide(t, R - M, q), y + i * (q + gap) + q, hol)
        place(0, top + k * (0.6 if not tall else 0.86), W, bot - k * (0.6 if not tall else 0.86))
    elif lay == "steps":                                                      # the same name, each time lower
        n = 5 if tall else 4
        f = 0.66
        a = (hh - m * 0.014 * (n - 1)) * (1 - f) / (1 - f ** n)
        up = rng.random() < 0.5
        y = top
        hs = [a * f ** i for i in range(n)]
        for q in (hs[::-1] if up else hs):
            o.name(word, M, y, R, y + q)
            y += q + m * 0.014
        s = 0.8 if tall else 0.62
        x = W * v(0.45, 0.55)
        yc = top + hh * ((0.42 if up else 0.58) if not tall else 0.5)
        place(x - W * s / 2, yc - hh * 0.36, x + W * s / 2, yc + hh * 0.36)
    elif lay == "sides":                                                      # up one side and down the other
        w = W * (0.19 if tall else 0.13)
        o.stand(word, M, top, M + w, bot)
        o.stand(word, R - w, top, R, bot, down=True, hollow=rng.random() < 0.5)
        place(M + w * 0.72, top, R - w * 0.72, bot)
    elif lay == "corner":                                                     # the name stands in a corner in its own shape, the picture has the rest
        k = min(hh * (0.15 if tall else 0.22), W * (0.9 if tall else 0.7) / max(len(t) for t in L) * 1.2)
        gap = k * 0.12
        up = rng.random() < 0.5
        th = len(L) * k + (len(L) - 1) * gap
        y = top if up else bot - th
        for i, t in enumerate(L):
            p.put(p.word(t, M, y + i * (k + gap), M + min(W - 2 * M, k * 0.86 * len(t)), y + i * (k + gap) + k))
        o.p.box(M, y + th + m * 0.022 if up else y - m * 0.03, R, y + th + m * 0.03 if up else y - m * 0.022)
        place(0, y + th + m * 0.05 if up else top, W, bot if up else y - m * 0.05)
    elif lay == "bars":                                                       # one heavy bar with the name cut out of it
        k = hh * (0.2 if tall else 0.3)
        y = ch([top, bot - k])
        p.box(M, y, R, y + k)
        e = k * 0.16
        q = (k - 2 * e - (len(L) - 1) * e * 0.5) / len(L)
        for i, t in enumerate(L):
            o.name(t, M + e, y + e + i * (q + e * 0.5), M + e + wide(t, R - M - 2 * e, q), y + e + i * (q + e * 0.5) + q, c=o.paper)
        a, b = (y + k * 0.86, bot) if y == top else (top, y + k * 0.14)
        place(0, a, W, b)
    else:                                                                     # half the page is type, line after line, the picture over its end
        n = 9 if tall else 6
        q = hh / n
        for i in range(n):
            o.name(word, M, top + i * q + q * 0.08, M + (W - 2 * M) * (0.62 if not tall else 1), top + (i + 1) * q - q * 0.08, i % 3 != 1)
        place(W * (0.36 if not tall else 0.06), top + hh * 0.08, W, bot - hh * 0.08)


def flag_type(rng, W, H, pal=None, code=None):
    ch = rng.choice
    code = code or _pick_fx(rng)
    look = pick(rng, code)
    lw, lt, how = WORDS[look]
    o = Board(rng, W, H, *_paper(rng, code), look)
    layout(o, ch(LAYS), _ascii(_name(code)), lambda *b: o.flag(code, *b))
    F = _facts(code)
    o.rows(F[:3], F[3:6])
    n, kd = _name(code), _kind(code)
    inf = _info("flag_type", f"{n} flag typography poster", ["flag poster", "typography"], _tags(code) + ["brutalism", "brutalist", "typography", "poster", "minimal", "simple", "swiss design", "modern", "graphic design", "waving flag", "print"] + lt,
                [o.paper, o.ink] + _colors(code, 3), ch([f"{n} {kd} Typography Poster, Bold Country Name And {lw} Waving Flag, Minimal Brutalist Design", f"Waving {n} {kd} With Big Bold Lettering, {lw} Style, Simple Modern Poster"]),
                [f"{n} Flag Typography Poster", f"{n} {lw} Flag Print"], f"The name of {n} in heavy type with its flag waving, in {how}.", key="poster", bg=o.paper)
    inf["own_page"] = True
    return o.p.doc, inf


#      words, when it is, a line of its own
DAYS = {"Presidents Day": (["PRESIDENTS DAY"], "THIRD MONDAY IN FEBRUARY", ["HONOR THE OFFICE", "FEDERAL HOLIDAY"]), "Memorial Day": (["MEMORIAL DAY", "REMEMBER", "HONOR"], "LAST MONDAY IN MAY", ["REMEMBER AND HONOR", "NEVER FORGOTTEN"]),
        "Flag Day": (["FLAG DAY", "OLD GLORY"], "JUNE 14", ["STARS AND STRIPES", "SINCE 1777"]), "Independence Day": (["JULY 4TH", "FREEDOM", "LIBERTY", "INDEPENDENCE DAY", "SINCE 1776"], "JULY 4", ["LIFE LIBERTY HAPPINESS", "SINCE 1776"]),
        "Labor Day": (["LABOR DAY"], "FIRST MONDAY IN SEPTEMBER", ["HERE IS TO THE WORKERS", "DAY OFF"]), "Veterans Day": (["VETERANS DAY", "THANK YOU"], "NOVEMBER 11", ["THANK YOU FOR YOUR SERVICE", "HONORING ALL WHO SERVED"])}


def peek_days():
    return {d: f"{d} {' '.join(q[0])}" + (" fourth of july" if d == "Independence Day" else "") for d, q in DAYS.items()}


def us_days(rng, W, H, pal=None, day=None):
    """The American holidays: the day in big type and the flag."""
    ch = rng.choice
    from .params import subject
    day = day or subject(getattr(rng, "seed_no", None) or rng.randrange(10 ** 7), peek_days())
    words, when, lines = DAYS[day]
    word = ch(words[:1] * 2 + words)
    paper, ink = ch([("#F0E9DA", "#141316"), ("#E9E6DC", "#141316"), ("#F4EEE0", "#16264F"), ("#0F1B38", "#F6F0E0"), ("#0F0E13", "#F1EFE6")])                # never red, paper or type: the stripes would melt into it
    look = pick(rng, "US")
    lw, lt, how = WORDS[look]
    o = Board(rng, W, H, paper, ink, look)
    layout(o, ch(LAYS), word, lambda *b: o.flag("US", *b))
    o.rows([_ascii(day), when, "UNITED STATES"], [ch(lines), "50 STARS", "13 STRIPES"])
    inf = _info("us_days", f"{day} typography poster", ["american holiday", "typography"], _tags("US") + [day.lower(), "american holiday", "patriotic", "usa", "stars and stripes", "typography", "poster", "banner", "brutalist", "waving flag", "federal holiday"] + lt + (["4th of july", "fourth of july"] if day == "Independence Day" else []),
                [paper, ink] + _colors("US", 3), ch([f"{day} Poster With Waving American Flag And Bold Typography, {lw} Style, Modern Patriotic Design", f"{day} American Flag Typography Banner, Minimal Brutalist Patriotic Graphic"]),
                [f"{day} American Flag Poster", f"{day} Typography"], f"{day} in heavy type with the American flag, in {how}.", key="poster", bg=paper)
    inf["own_page"] = True
    return o.p.doc, inf


def flag_duo(rng, W, H, pal=None):
    ch = rng.choice
    a, b = _two(rng)
    look = pick(rng, a, b)
    lw, lt, how = WORDS[look]
    o = Board(rng, W, H, *_paper(rng, a, b), look)
    p, M, top, bot, tall = o.p, o.M, o.top, o.bot, o.tall
    A, B = _ascii(_name(a)), _ascii(_name(b))
    R, hh = W - M, bot - top
    lay = ch(["stack", "echo", "sides"] if tall else ["stack", "stack", "sides"])
    if max(len(A), len(B)) > 15:
        lay = "stack"
    if lay == "stack":                                                        # one name at the top, one at the foot, the flags between
        k = hh * (0.15 if tall else 0.23)
        o.name(A, M, top, R, top + k)
        o.name(B, M, bot - k, R, bot)
        if tall:
            c = (top + bot) / 2
            o.flag(a, 0, top + k * 0.8, W * 0.86, c + hh * 0.03)
            o.flag(b, W * 0.14, c - hh * 0.03, W, bot - k * 0.8)
        else:
            o.flag(a, 0, top + k * 0.55, W * 0.53, bot - k * 0.9)
            o.flag(b, W * 0.47, top + k * 0.9, W, bot - k * 0.55)
    elif lay == "echo":                                                       # the two names by turns
        n = 6
        q = hh / n
        for i in range(n):
            o.name(B if i % 2 else A, M, top + i * q + q * 0.05, R, top + (i + 1) * q - q * 0.05, bool(i % 2))
        o.flag(a, 0, top + hh * 0.1, W * 0.8, top + hh * 0.48)
        o.flag(b, W * 0.2, top + hh * 0.52, W, top + hh * 0.9)
    else:                                                                     # each name stands at its own side
        w = W * (0.17 if tall else 0.11)
        o.stand(A, M, top, M + w, bot)
        o.stand(B, R - w, top, R, bot, down=True)
        x0, x1 = M + w * 0.8, R - w * 0.8
        c = (top + bot) / 2
        if tall:
            o.flag(a, x0, top, x1, c + hh * 0.02)
            o.flag(b, x0, c - hh * 0.02, x1, bot)
        else:
            c = (x0 + x1) / 2
            o.flag(a, x0, top, c + W * 0.07, top + hh * 0.68)
            o.flag(b, c - W * 0.07, top + hh * 0.32, x1, bot)
    Fa, Fb = _facts(a), _facts(b)
    o.rows([Fa[0], Fa[1], Fa[4]], [Fb[0], Fb[1], Fb[4]])
    na, nb = _name(a), _name(b)
    inf = _pair_info("flag_duo", a, b, "typography", f"{na} And {nb} Flags Poster, Two {lw} Waving Flags With Bold Typography, Minimal Brutalist Design", [f"{na} And {nb} Flags Poster", f"{na} {nb} Typography"],
                     f"The flags and names of {na} and {nb} on one poster, in {how}.", ["brutalist", "typography", "poster", "minimal", "waving flags", "modern"] + lt, bg=o.paper, key="poster")
    inf["own_page"] = True
    return p.doc, inf


STYLES = {"flag_type": "Flag and big type poster", "us_days": "US holidays: flag and big type (Presidents' Day, Memorial Day, July 4th)", "flag_duo": "Two flags and big type poster (any pair)"}
GENERATORS = {"flag_type": flag_type, "us_days": us_days, "flag_duo": flag_duo}
