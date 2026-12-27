"""Holidays in raw concrete: brutalist sheets for Valentine's Day and St Patrick's Day (own designs):
  brutal_love - heavy type, hearts in square grain, tickets, forms and warnings for lovers
  brutal_luck - the same office, other department: clovers, gold and luck, all in order"""
import math

from . import figures2, figures4
from .core import luminance, mix
from .geoart import AND, _clip, _ell, _out, _polys
from .geoart16 import _colors
from .geoart51 import F, Page, _bars, _chev, _cross, _tone
from .geoart53 import NAMES
from .geoart55 import _hand_text, _lines, _marks, _picture, _scrawl, _scrawl_arrow, _shout
from .geoart7 import _bend, _measure
from .retro3d import seal

TAU = math.tau
THEME = {
    "love": dict(
        make=figures2.love, kinds=("heart", "heart", "melt", "melt", "arrow", "arrow", "rose", "bear", "hand", "letter", "lips", "ring", "box", "potion"), sign="heart",
        #      paper, ink, loud ink, third
        duo=[("#F2EADC", "#120C0E", "#E8202E", "#FF9AC0"), ("#FF4A5E", "#14060A", "#FFF2E6", "#FFC0D0"), ("#FFB4D0", "#14080E", "#E8122E", "#FFFFFF"), ("#0E0A0C", "#FF6AA0", "#FFFFFF", "#E8202E"), ("#E8162C", "#FFF0E4", "#14060A", "#FFB0C8"), ("#D8D4D0", "#141014", "#FF2E6A", "#FFFFFF"), ("#C8B4FF", "#160A2E", "#FF2E5A", "#FFFFFF"), ("#14080C", "#FFE8DC", "#FF2E4A", "#FF9AC0")],
        loud=["LOVE IS A STRUCTURE", "HEAVY HEART", "BE MINE", "LOUD LOVE", "HANDLE WITH LOVE", "SOFT HEART HARD EDGES", "HEART AT WORK", "YOU + ME", "ALL HEART", "STILL IN LOVE", "LOVE UNDER CONSTRUCTION", "LOVE WITHOUT LIMITS", "HEART ATTACK FREE ZONE", "TWO IS ENOUGH", "LOVE BUILT THIS"],
        short=["LOVE", "BE MINE", "XOXO", "MWAH", "HEART", "YES", "ME + YOU", "KISS"],
        low=["THIS HEART IS LOAD BEARING", "PLEASE HOLD MY HAND", "NO RETURNS NO REFUNDS", "BUILT TO LAST FOREVER", "FEELINGS MAY VARY", "DO NOT STACK ALONE", "SIGN HERE WITH A KISS", "KEEP CLOSE TO THE OTHER ONE", "WARM WHEN HELD", "FITS ONE OTHER PERSON", "OPEN WITH CARE", "THE ANSWER IS YES", "SERVE WITH CHOCOLATE", "REPLY BEFORE MIDNIGHT", "ROOM FOR TWO", "TESTED BY TIME"],
        tags=["FORM 0214", "02 14", "FRAGILE", "APPROVED", "ROOM FOR TWO", "PAIR 1 OF 1", "HEART RATE 214", "THIS SIDE UP", "KEEP WARM", "NO RETURNS"], nums=["14", "02 14", "1+1", "2", "100%", "XO"],
        checks=["FLOWERS", "CHOCOLATE", "LETTER", "DINNER", "KISS", "FOREVER"], ticket=("ADMIT TWO", "ROW 2 SEAT 14"), key="brutal_love", noun="Love", day="Valentine's Day", words=["valentine", "valentines day", "love", "heart", "romantic"]),
    "luck": dict(
        make=figures4.luck, kinds=("clover", "four", "four", "hat", "hat", "pot", "pot", "shoe", "coin", "mug", "rainbow", "sprite", "sprite", "alien", "boot"), sign="clover",
        duo=[("#F2EADC", "#0B140E", "#12A04A", "#FFB81E"), ("#1FAE54", "#07120A", "#FFF4D8", "#FFC81E"), ("#C8FF3A", "#0A120A", "#0E8A3E", "#FFFFFF"), ("#0A100C", "#4AF07A", "#FFFFFF", "#FFC81E"), ("#0E4A2A", "#FFE9B8", "#FFB81E", "#7AE08A"), ("#FFC21E", "#0C1A10", "#0E8A3E", "#FFFFFF"), ("#D8D6CC", "#0E1410", "#18B04E", "#FF8A1E"), ("#FF8A2A", "#0C1A10", "#FFFFFF", "#0E8A3E")],
        loud=["PURE LUCK", "LUCKY YOU", "FEELING LUCKY", "LUCK IS A STRUCTURE", "GO GREEN", "GOLD AHEAD", "FOUR LEAVES NO LESS", "NO LUCK NEEDED", "END OF THE RAINBOW", "LUCK LOADING", "PINCH PROOF", "STAY LUCKY", "HEAVY LUCK", "LUCK BUILT THIS", "WEAR GREEN OR ELSE"],
        short=["LUCK", "LUCKY", "GOLD", "GREEN", "CHEERS", "YES", "17"],
        low=["THIS LUCK IS LOAD BEARING", "COUNT THE LEAVES TWICE", "GOLD IS AT THE FAR END", "KEEP THE RAINBOW DRY", "DO NOT PINCH THE STAFF", "ONE POT PER PERSON", "HATS MUST BE WORN", "RESULTS MAY VARY", "PLEASE STAND UNDER THE RAINBOW", "GREEN SIDE UP", "RUB FOR GOOD FORTUNE", "FOUND NOT MADE", "NO REFUNDS ON WISHES", "THE HARVEST IS EARLY", "ASK THE SMALL MAN"],
        tags=["FORM 0317", "03 17", "4 OF 4 LEAVES", "CERTIFIED LUCK", "POT NO 7", "GREEN ONLY", "THIS SIDE UP", "24 KARAT", "RARE", "PINCH ZONE"], nums=["17", "03 17", "4", "7", "777", "100%"],
        checks=["GREEN HAT", "CLOVER", "POT OF GOLD", "RAINBOW", "GOOD SHOES", "LUCK"], ticket=("ADMIT ONE", "ROW 3 SEAT 17"), key="brutal_luck", noun="Lucky", day="St Patrick's Day", words=["st patricks day", "shamrock", "lucky", "irish", "clover"])}


def _heart(x, y, r, a=0.0):
    P = []
    for i in range(90):
        t = TAU * i / 90
        u, w = 16 * math.sin(t) ** 3 / 17, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17
        w -= 0.12
        P.append((x + r * (u * math.cos(a) - w * math.sin(a)), y + r * (u * math.sin(a) + w * math.cos(a))))
    return _polys([P])


def _clover(x, y, r, n=4):
    """A flat clover with its stalk."""
    import pyclipper as pc
    P = []
    for i in range(n):
        a = (i + (0.5 if n == 4 else 0)) * TAU / n
        s = r * 0.47
        P += _heart(x + 0.5 * r * math.sin(a), y - r * 0.12 - 0.5 * r * math.cos(a), s, a)
    S = [(x + r * (0.02 + 0.3 * t * t), y - r * 0.12 + r * 1.1 * t) for t in [q / 14 for q in range(15)]]
    w = r * 0.05
    P += _polys([[(a - w, b) for a, b in S] + [(a + w * 1.5, b + w * 0.6) for a, b in S[::-1]]])
    from .overprint import _union
    return _union([q if pc.Orientation(q) else q[::-1] for q in P])


def _sign(kind, x, y, r):
    return _heart(x, y, r) if kind == "heart" else _clover(x, y, r)


def _loud(rng, L):
    import unicodedata
    from . import params
    w = "".join(c for c in unicodedata.normalize("NFKD", params.get().word or "").upper() if c.isascii() and (c.isalnum() or c in " +&"))
    return " ".join(w.split())[:32].strip() or rng.choice(L)


def _on(c, a, b):
    """Whichever of a and b shows better on c."""
    return a if abs(luminance(a) - luminance(c)) > abs(luminance(b) - luminance(c)) else b


def _made(th, rng, kind, x0, y0, x1, y1, k=0.98):
    nets, view = th["make"](kind, rng)
    w, h = x1 - x0, y1 - y0
    if kind in figures4.BUSTS:
        s = min(h * 1.02, w * 1.3)
        return nets, view, ((x0 + x1) / 2 - s / 2, y1 - s * 0.985, (x0 + x1) / 2 + s / 2, y1 + s * 0.02)
    s = min(w, h) * k
    return nets, view, ((x0 + x1) / 2 - s / 2, (y0 + y1) / 2 - s / 2, (x0 + x1) / 2 + s / 2, (y0 + y1) / 2 + s / 2)


def _measure_line(p, x0, y0, x1, y1, s, w, c):
    """A line with a stop at each end, as on a drawing."""
    p.line(x0, y0, x1, y1, w, c)
    v = abs(x1 - x0) < abs(y1 - y0)
    for x, y in ((x0, y0), (x1, y1)):
        p.line(x - (s if v else 0), y - (0 if v else s), x + (s if v else 0), y + (0 if v else s), w, c)


def _stamp(p, x, y, r, words, sign, c, a=-0.22):
    """A round rubber stamp."""
    p.ring(x, y, r, r, r * 0.06, c)
    p.ring(x, y, r * 0.68, r * 0.68, r * 0.035, c)
    t = (words + "  *  ").replace("*", "+")
    t = t * max(1, round(TAU * r * 0.75 / (_measure(t, F, 60) * r * 0.2 / 1000)))
    L = _measure(t, F, 60)
    h = r * 0.19
    from .geoart7 import _dense
    P = _dense(p.word(t, 0, 0, L, 1000, 60), 40)
    p.put(_bend(P, lambda u, q: (x + (r * 0.745 + h * (1 - q / 1000)) * math.cos(u / L * TAU + a), y + (r * 0.745 + h * (1 - q / 1000)) * math.sin(u / L * TAU + a))), c)
    p.put(_sign(sign, x, y, r * 0.46), c)


def _lines_of(p, rng, th, x0, y0, x1, y1, h, c, bars=0.0):
    """Small print, one sentence after another, some of it struck out."""
    words = []
    while len(words) < 160:
        words += rng.choice(th["low"]).split() + ["/"]
    y = y0
    i = rng.randrange(6)
    while y + h <= y1:
        x = x0
        while True:
            t = words[i % len(words)]
            w = _measure(t, F, 50) * h / 1000
            if x + w > x1:
                break
            i += 1
            if t == "/":
                p.line(x, y + h, x + h * 0.5, y, h * 0.12, c)
                x += h * 1.1
                continue
            if rng.random() < bars:
                p.box(x, y - h * 0.15, x + w, y + h * 1.15, c)
            else:
                p.text(t, x, y, h, c)
            x += w + h * 0.55
        y += h * 1.7


def _cell(p, rng, th, k, A, B, C, D, cols, lw, cell, seen):
    """One box of the sheet."""
    paper, ink, hot, third = cols
    ch = rng.choice
    w, h = C - A, D - B
    m = min(w, h)
    e = m * 0.11
    X, Y = (A + C) / 2, (B + D) / 2
    dark, lit = (ink, paper) if luminance(ink) < luminance(paper) else (paper, ink)
    sg = th["sign"]
    if k == "pic":
        kind = ch([q for q in th["kinds"] if q not in seen] or th["kinds"])
        seen.append(kind)
        _picture(p, rng, A, B, C, D, cell, dark, lit, kind, ch(["rays", "glow", "rings", "scan", "grid"]), lw, made=_made(th, rng, kind, A, B, C, D))
        return
    bg = {"icon": ch([hot, hot, ink, third, paper]), "word": ch([paper, ink, hot]), "num": ch([paper, hot, third]), "bars": paper, "print": paper, "check": ch([paper, third]), "ticket": paper, "plan": ch([ink, paper]), "chev": ch([hot, third, ink]), "tone": ch([paper, ink]), "tile": ch([paper, hot, third]), "warn": hot}[k]
    p.box(A, B, C, D, bg)
    fg = _on(bg, paper, ink)
    acc = hot if bg != hot and abs(luminance(hot) - luminance(bg)) > 0.12 else fg
    if k == "icon":
        p.put(_sign(sg, X, Y, m * 0.4), acc if bg in (ink, paper) else ch([ink, paper]) if abs(luminance(bg) - luminance(paper)) > 0.25 else ink)
    elif k == "word":
        L = _lines(rng, ch(th["short"]), w - 2 * e, h - 2 * e)
        H_ = sum(q for _t, q in L) * 1.12
        _shout(p, rng, " ".join(t for t, _q in L), A + e, B + max(e, (h - H_) / 2), C - e, h - 2 * e, fg)
    elif k == "num":
        t = ch(th["nums"])
        q = min(h - 2.2 * e, (w - 2 * e) / _measure(t, F, 30) * 1000 * 1.5)
        p.put(p.word(t, A + e, Y - q / 2, C - e, Y + q / 2, 30), fg)
    elif k == "bars":
        _bars(p, rng, A + e, B + e, C - e, D - e * 2.6, ink)
        t = ch(th["tags"])
        q = min(e, (w - 2 * e) / _measure(t, F, 60) * 1000)
        p.text(t, A + e, D - e * 1.9 + (e - q) / 2, q, ink)
    elif k == "print":
        _lines_of(p, rng, th, A + e, B + e, C - e, D - e, max(p.m * 0.0135, m * 0.05), fg, 0.14)
    elif k == "check":
        n = 5 if h > w * 0.55 else 4
        s = (h - 2 * e) / n
        for i, t in enumerate(rng.sample(th["checks"], n)):
            y = B + e + i * s
            q = s * 0.62
            p.frame(A + e, y, A + e + q, y + q, q * 0.13, fg)
            if rng.random() < 0.8:
                p.line(A + e + q * 0.2, y + q * 0.5, A + e + q * 0.45, y + q * 0.8, q * 0.17, acc)
                p.line(A + e + q * 0.42, y + q * 0.82, A + e + q * 1.05, y - q * 0.1, q * 0.17, acc)
            hh = min(q * 0.72, (w - 2 * e - q * 1.6) / _measure(t, F, 50) * 1000)
            p.text(t, A + e + q * 1.5, y + (q - hh) / 2, hh, fg)
    elif k == "ticket":
        i = e * 0.7
        p.box(A + i, B + i, C - i, D - i, hot)
        on = _on(hot, paper, ink)
        r = m * 0.09
        for y in (B + i, D - i):
            p.put(_polys([_ell(A + w * 0.72, y, r, r, n=40)]), bg)
        for q in range(9):
            y = B + i + r * 1.4 + (h - 2 * i - 2.8 * r) * q / 8
            p.box(A + w * 0.72 - lw * 0.6, y, A + w * 0.72 + lw * 0.6, y + (h - 2 * i - 2.8 * r) / 16, on)
        _shout(p, rng, th["ticket"][0], A + i + e, B + i + e, A + w * 0.72 - e, h * 0.45, on)
        q = min(e * 0.8, (w * 0.72 - i - 2 * e) / _measure(th["ticket"][1], F, 60) * 1000)
        p.text(th["ticket"][1], A + i + e, D - i - e * 1.7, q, on)
        p.put(_sign(sg, A + w * 0.72 + (C - i - A - w * 0.72) / 2, Y, min(m * 0.2, w * 0.09)), on)
    elif k == "plan":                                                         # drawn to measure
        s = m * 0.29
        st = w / max(4, round(w / (m / 6)))
        gc = mix(bg, fg, 0.28)
        x = A + st
        while x < C - 1:
            p.box(x - lw * 0.15, B, x + lw * 0.15, D, gc)
            x += st
        y = B + st
        while y < D - 1:
            p.box(A, y - lw * 0.15, C, y + lw * 0.15, gc)
            y += st
        p.hollow(_sign(sg, X, Y, s), lw * 0.9, acc)
        for t in (0.62, 1.25):
            p.ring(X, Y, s * t, s * t, lw * 0.35, fg)
        _measure_line(p, X - s, D - e * 1.1, X + s, D - e * 1.1, e * 0.35, lw * 0.5, fg)
        _measure_line(p, A + e * 1.1, Y - s, A + e * 1.1, Y + s, e * 0.35, lw * 0.5, fg)
        _cross(p, X, Y, s * 0.16, lw * 0.5, fg)
        if w > h * 1.1:
            p.text(ch(["214 MM", "1 : 1", "FULL SIZE"]) if sg == "heart" else ch(["317 MM", "1 : 1", "FULL SIZE"]), C - e * 0.8, B + e * 0.7, e * 0.7, fg, right=True)
    elif k == "chev":
        z = h / 5
        for i in range(3):
            _chev(p, A + e * 0.4, B + z * 0.5 + i * z * 1.5, C - e * 0.4, B + z * 1.5 + i * z * 1.5, fg, i == 1)
    elif k == "tone":
        _tone(p, rng, X - m / 2 + e, B + e, X + m / 2 - e, D - e, fg, ch(["rings", "fade", "wave"]))
        p.box(X - m * 0.11, Y - m * 0.11, X + m * 0.11, Y + m * 0.11, bg)
        p.put(_sign(sg, X, Y, m * 0.085), acc)
    elif k == "tile":
        n = max(2, round(w / (m / 2.6)))
        r = max(2, round(h / (m / 2.6)))
        for i in range(n):
            for j in range(r):
                x, y = A + w * (i + 0.5) / n, B + h * (j + 0.5) / r
                q = min(w / n, h / r) * 0.4
                if (i + j) % 2:
                    p.hollow(_sign(sg, x, y, q), lw * 0.6, fg)
                else:
                    p.put(_sign(sg, x, y, q), acc)
    else:
        _shout(p, rng, ch(th["low"]), A + e, B + e, C - e, h - 2 * e, fg)


def _header(p, rng, th, x0, y0, x1, hs, lw, ink):
    p.text(ch_(rng, th["tags"]), x0, y0, hs, ink)
    _bars(p, rng, x0 + (x1 - x0) * 0.36, y0 - hs * 0.2, x0 + (x1 - x0) * 0.5, y0 + hs * 1.3, ink)
    n = 7
    for i in range(n):
        p.put(_sign(th["sign"], x0 + (x1 - x0) * (0.56 + 0.035 * i), y0 + hs * 0.5, hs * 0.72), ink)
    p.text("%02d %02d %02d" % (rng.randrange(1, 60), rng.randrange(1, 60), rng.randrange(1, 60)), x1, y0, hs, ink, right=True)
    p.box(x0, y0 + hs * 1.9, x1, y0 + hs * 1.9 + lw, ink)
    return y0 + hs * 1.9 + lw


def ch_(rng, L):
    return rng.choice(L)


def _brutal(which, rng, W, H):
    th = THEME[which]
    ch, v = rng.choice, rng.uniform
    cols = _colors(rng, th["duo"])
    paper, ink, hot, third = cols
    p = Page(W, H, paper, ink)
    m = p.m
    dark, lit = (ink, paper) if luminance(ink) < luminance(paper) else (paper, ink)
    cell = m / ch([170, 200, 230])
    mg, lw, hs = m * 0.035, m * 0.005, m * 0.02
    x0, x1, y0, y1 = mg, W - mg, mg, H - mg
    how = ch(["cells", "cells", "slab", "split", "split"])
    loud = _loud(rng, th["loud"])
    kind = ch(th["kinds"])
    seen = [kind]
    wide = W > H * 1.15
    if how == "cells":                                                        # a sheet of boxes, large and small
        g = m * 0.014
        y = _header(p, rng, th, x0, y0, x1, hs, lw, ink) + m * 0.018
        nx, ny = (6, 4) if W > H * 1.3 else (4, 4) if W > H * 0.8 else (3, 6) if W > H * 0.55 else (3, 7)
        cw, chh = (x1 - x0 - g * (nx - 1)) / nx, (y1 - y - g * (ny - 1)) / ny
        free = {(i, j) for i in range(nx) for j in range(ny)}
        T_ = []

        def take(i, j, w, h, k):
            c = {(a, b) for a in range(i, i + w) for b in range(j, j + h)}
            if not c <= free:
                return False
            free.difference_update(c)
            T_.append((i, j, w, h, k))
            return True
        tw = nx if nx < 4 else ch([nx - 2, nx - 2, nx]) if nx > 4 else nx
        ti = ch([0, nx - tw])
        th_ = 2 if len(loud.split()) > 2 and ny > 4 or tw < nx else 1
        take(ti, ch([0, 0, ny - th_]), tw, th_, "TITLE")
        S = 2
        L = [(i, j) for i in range(nx - 1) for j in range(ny - 1)]
        rng.shuffle(L)
        pics = 0
        for i, j in L:
            if pics < (2 if nx * ny > 15 else 1) and take(i, j, S, S, "pic"):
                pics += 1
        bag = []
        rest = sorted(free)
        rng.shuffle(rest)
        for i, j in rest:
            if (i, j) not in free:
                continue
            if not bag:
                bag = rng.sample(["icon", "icon", "word", "num", "bars", "print", "check", "ticket", "plan", "chev", "tone", "tile", "warn"], 13)
            k = bag.pop()
            if k in ("ticket", "word", "warn", "bars", "check") and take(i, j, 2, 1, k):
                continue
            if k == "ticket":
                k = "icon"
            take(i, j, 1, 1, k)
        for i, j, w, h, k in T_:
            A, B = x0 + i * (cw + g), y + j * (chh + g)
            C, D = A + w * cw + (w - 1) * g, B + h * chh + (h - 1) * g
            if k == "TITLE":
                bg = ch([paper, paper, hot, ink])
                if bg != paper:
                    p.box(A, B, C, D, bg)
                q = 0 if bg == paper else m * 0.022
                L = _lines(rng, loud, C - A - 2 * q, D - B - 2 * q)
                H_ = sum(z for _t, z in L) * 1.12
                s = min(1.0, (D - B - 2 * q) / H_ * 1.1)
                yy = B + q + max(0, (D - B - 2 * q - H_ * s) / 2)
                for t, z in L:
                    p.put(p.word(t, A + q, yy, C - q, yy + z * s, 40), _on(bg, paper, ink) if bg != paper else ch([ink, ink, hot]))
                    yy += z * s * 1.12
            else:
                _cell(p, rng, th, k, A, B, C, D, cols, lw, cell, seen)
                if k != "pic":
                    p.frame(A, B, C, D, lw, ink)
    elif how == "slab":                                                       # words as large as the page, and the thing itself before them
        y = _header(p, rng, th, x0, y0, x1, hs, lw, ink) + m * 0.02
        L = _lines(rng, loud, x1 - x0, y1 - y - m * 0.09)
        tot = sum(q for _t, q in L) + m * 0.02 * (len(L) - 1)
        k = (y1 - y - m * 0.09) / tot
        yy = y
        for i, (t, q) in enumerate(L):
            q *= k
            P = p.word(t, x0, yy, x1, yy + q, 40)
            if i % 2 and rng.random() < 0.6:
                p.hollow(P, m * 0.006, hot if rng.random() < 0.5 else ink)
            else:
                p.put(P, ink if i % 2 or rng.random() < 0.5 else hot)
            yy += q + m * 0.02 * k
        s = min(W * 0.62, H * (0.8 if wide else 0.56))
        cx, cy = W * (ch([0.36, 0.5, 0.64]) if wide else 0.5), H * 0.52
        from . import wire
        from .geoart53 import _halo
        from .grain import rects
        nets, view, box = _made(th, rng, kind, cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2)
        if kind in figures4.BUSTS:
            box = (cx - s * 0.6, H - m * 0.075 - s * 1.18, cx + s * 0.6, H - m * 0.075 + s * 0.02)
        S = wire.scan(nets, view, box, cell)
        p.put(rects(list(_halo(S, 7)), cell), paper)
        p.put(rects(list(_halo(S, 2)), cell), dark)
        T = wire.lit(S)
        D_, L_ = {}, {}
        for q, o in S.items():
            n = nets.mats[o[2]]
            n = n(min(1.0, max(0.0, o[3])), min(1.0, o[4])) if callable(n) else n
            (D_ if n in ("void", "black") else L_)[q] = T[q] * (0.2 if n in ("void", "black") else 1.18 if n in ("white", "yellow", "steel", "lime") else 1.0)
        mid = [hot] if luminance(dark) < luminance(hot) < luminance(lit) else []
        wire.grain(p.put, L_, cell, [dark] + mid + [lit if luminance(lit) > 0.45 else mix(lit, "#FFFFFF", 0.55)], 1.1, 0.03)
        if D_:
            wire.grain(p.put, D_, cell, [dark, lit], 0.8, -0.04)
        p.box(0, H - m * 0.075, W, H, ink)                                    # a band of small print along the foot
        t = "   ".join(rng.sample(th["low"], 8))
        h = m * 0.022
        while _measure(t, F, 60) * h / 1000 < W:
            t += "   " + ch(th["low"])
        p.put(_clip(p.word(t, mg, H - m * 0.049, mg + _measure(t, F, 60) * h / 1000, H - m * 0.049 + h, 60), p.page, AND), paper)
        if rng.random() < 0.8:
            r = m * 0.1
            sx = W * 0.86 if cx < W * 0.6 else W * 0.13
            sy = H * ch([0.24, 0.72])
            p.put(_polys([_ell(sx, sy, r * 1.1, r * 1.1, n=90)]), third if third != paper else hot)
            _stamp(p, sx, sy, r, ch(["CERTIFIED", "APPROVED", "GENUINE"]), th["sign"], _on(third if third != paper else hot, paper, ink))
    else:                                                                     # a picture and a wall of type
        y = _header(p, rng, th, x0, y0, x1, hs, lw, ink) + m * 0.02
        g = m * 0.028
        if wide:
            cut = (x1 - x0) * v(0.46, 0.54)
            left = rng.random() < 0.5
            pic = (x0, y, x0 + cut, y1) if left else (x1 - cut, y, x1, y1)
            A, C = (x0 + cut + g, x1) if left else (x0, x1 - cut - g)
            B = y
            hh = (y1 - y) * v(0.42, 0.54)
        else:
            hh = (y1 - y) * v(0.2, 0.27)
            A, C, B = x0, x1, y
            pic = None
        look = ch(["block", "block", "flat", "turn", "ghost"])
        got = _shout(p, rng, loud, A, B, C, hh, hot if rng.random() < 0.5 else ink, look, ink, paper)
        if not wide:
            t0 = B + got + g
            pic = (x0, t0, x1, t0 + (y1 - t0) * 0.62)
            rest = (x0, pic[3] + g, x1, y1)
        else:
            rest = (A, B + got + g, C, y1)
        _picture(p, rng, *pic, cell, dark, lit, kind, ch(["rays", "glow", "rings", "scan", "grid"]), lw, made=_made(th, rng, kind, *pic, k=0.9))
        a, b, c, d = pic
        s = m * 0.05
        _marks(p, a + s * 0.45, b + s * 0.45, c - s * 0.45, d - s * 0.45, s, lw * 1.2, hot)
        t = ch(th["tags"])
        q = hs * 1.15
        tw = _measure(t, F, 60) * q / 1000
        p.box(a, d - q * 2.1, a + tw + q * 1.5, d, hot)
        p.text(t, a + q * 0.75, d - q * 1.55, q, _on(hot, paper, ink))
        if rng.random() < 0.45:                                               # somebody wrote on it
            M = min(c - a, d - b)
            tx = ch(["THIS ONE", "YES!!", "PERFECT", "KEEP"])
            _scrawl(p, rng, (a + c) / 2, (b + d) / 2, M * 0.42, M * 0.4, m * 0.007, hot)
            _hand_text(p, tx, c - s - _measure(tx, "permanent_marker", 25) * M * 0.06 / 1000, b + M * 0.075, M * 0.06, hot, -0.06)
            _scrawl_arrow(p, rng, (c - M * 0.14, b + M * 0.14), (c - M * 0.24, b + M * 0.25), m * 0.006, hot)
        a, b, c, d = rest
        if d - b > m * 0.1:
            z = m * 0.014
            nx = 3 if c - a > m * 0.72 else 2
            ny = max(1, min(4, round((d - b) / ((c - a) / nx * 0.8))))
            cw, chh = (c - a - z * (nx - 1)) / nx, (d - b - z * (ny - 1)) / ny
            bag = []
            for i in range(nx * ny):
                if not bag:
                    bag = rng.sample(["icon", "word", "num", "bars", "print", "check", "plan", "chev", "tone", "tile", "warn", "print"], 12)
                k = bag.pop()
                A, B = a + (i % nx) * (cw + z), b + (i // nx) * (chh + z)
                _cell(p, rng, th, k, A, B, A + cw, B + chh, cols, lw, cell, seen)
                p.frame(A, B, A + cw, B + chh, lw * 0.8, ink)
    p.wear(rng, 260)
    seal(p.doc, W, H)
    nm = NAMES[which][kind]
    title = f"Brutalist {th['day']} Poster, Dithered 3D {nm} With {loud.title()} Typography, Bold {th['noun']} Graphic Design, Modern Grid Print"
    return p.doc, _out(th["key"], f"Brutalist {th['day']} Poster", title, [f"Brutalist {nm} Poster", f"Modern {th['day']} Print", f"{th['noun']} Typography Poster"], f"Heavy type and a {nm.lower()} in square grain.", th["words"] + ["brutalism", "typography", "poster", "dither", "grid", nm.lower()], [paper, ink, hot, third], paper)


def brutal_love(rng, W, H, pal=None):
    return _brutal("love", rng, W, H)


def brutal_luck(rng, W, H, pal=None):
    return _brutal("luck", rng, W, H)


STYLES = {"brutal_love": "Valentine's Day, brutalist poster", "brutal_luck": "St Patrick's Day, brutalist poster"}
GENERATORS = {"brutal_love": brutal_love, "brutal_luck": brutal_luck}
