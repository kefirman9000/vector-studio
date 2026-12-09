"""Wedding: matching stationery suites laid out flat (invitation, RSVP, menu, table number, thank-you card), single
invitations and save-the-date cards. Decorations: eucalyptus greenery, roses and leaves, a minimal gold frame, or a
boho arch. Names, dates and venues are sample placeholders."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix
from .brand import Pen, _laurel, _cols_txt
from . import lettering as L

THEMES = {
    "sage": {"bg": "#E9EDE4", "card": "#FFFFFF", "ink": "#3F4A3C", "leaf": "#8FA58A", "leaf2": "#6F8B6A", "flower": "#F3EDE4",
             "flower2": "#E6D8C6", "accent": "#B8A06A", "name": "Sage Green"},
    "blush": {"bg": "#F6E9E6", "card": "#FFFDFB", "ink": "#5A4040", "leaf": "#9DB09A", "leaf2": "#7E9479", "flower": "#F2C4C0",
              "flower2": "#E39E9A", "accent": "#C9A227", "name": "Blush Pink and Gold"},
    "navy": {"bg": "#1E2A44", "card": "#FBF8F1", "ink": "#1E2A44", "leaf": "#7D9A8C", "leaf2": "#4F6F62", "flower": "#F5F0E6",
             "flower2": "#D9CBB0", "accent": "#C9A227", "name": "Navy and Gold"},
    "terracotta": {"bg": "#EFE3D6", "card": "#FBF6EF", "ink": "#5B3A29", "leaf": "#A8A37A", "leaf2": "#7E7A55", "flower": "#E3A87F",
                   "flower2": "#C46A44", "accent": "#C46A44", "name": "Terracotta Boho"},
    "dusty": {"bg": "#E4EAF0", "card": "#FFFFFF", "ink": "#3B4A5C", "leaf": "#9FB3A9", "leaf2": "#738C80", "flower": "#C9D6E3",
              "flower2": "#97AECB", "accent": "#97AECB", "name": "Dusty Blue"},
    "burgundy": {"bg": "#5A1E2B", "card": "#FBF6F0", "ink": "#5A1E2B", "leaf": "#7C8B6F", "leaf2": "#56654B", "flower": "#E8C3C0",
                 "flower2": "#8E2C40", "accent": "#C9A227", "name": "Burgundy and Blush"},
    "lavender": {"bg": "#ECE7F3", "card": "#FFFFFF", "ink": "#4B3F6B", "leaf": "#9AAE9A", "leaf2": "#738A75", "flower": "#D9CCEB",
                 "flower2": "#A891C8", "accent": "#A891C8", "name": "Lavender"},
    "emerald": {"bg": "#123D33", "card": "#FAF6EC", "ink": "#123D33", "leaf": "#5E8C74", "leaf2": "#2F5D4B", "flower": "#F4EEE1",
                "flower2": "#E3D3B0", "accent": "#C9A227", "name": "Emerald and Gold"},
    "peach": {"bg": "#F8E5DA", "card": "#FFFCF9", "ink": "#6A4535", "leaf": "#A9B79A", "leaf2": "#82936F", "flower": "#F6C8AE",
              "flower2": "#E8957A", "accent": "#D4A373", "name": "Peach and Sage"},
    "black": {"bg": "#161616", "card": "#FBF9F4", "ink": "#161616", "leaf": "#8C9A8A", "leaf2": "#5C6A5A", "flower": "#F4F0E8",
              "flower2": "#D8CFC0", "accent": "#C9A227", "name": "Black and Gold"},
}
DECOR = ["greenery", "roses", "gold_frame", "arch"]
PAIRS = [("OLIVIA", "LIAM"), ("EMMA", "NOAH"), ("SOPHIA", "JAMES"), ("AVA", "LUCAS"), ("MIA", "HENRY"), ("GRACE", "OWEN"),
         ("CHLOE", "ETHAN"), ("ELLA", "DANIEL"), ("LILY", "SAMUEL"), ("NORA", "JACK")]
MONTHS = ["APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER"]
DAYS = ["FRIDAY", "SATURDAY", "SUNDAY"]


def _eucalyptus(pen, x, y, length, ang, th, s):
    pts = []
    for k in range(9):
        t = k / 8
        bend = math.sin(t * math.pi) * length * 0.08
        a = ang
        pts.append((x + math.cos(a) * length * t - math.sin(a) * bend, y + math.sin(a) * length * t + math.cos(a) * bend))
    pen(smooth_open(pts), stroke=th["leaf2"], width=s * 0.0025)
    for k in range(1, 9):
        px, py = pts[k]
        r = length * (0.085 - 0.05 * k / 9)
        for side in (-1, 1):
            if k == 8 and side > 0:
                continue
            na = ang + side * math.pi / 2
            ox, oy = px + math.cos(na) * r * 0.9, py + math.sin(na) * r * 0.9
            pen(circle(ox, oy, r), fill=th["leaf"] if (k + side) % 3 else th["leaf2"])
            pen(Path().M(px, py).L(ox, oy), stroke=th["leaf2"], width=s * 0.0012)


def _leafy(pen, x, y, length, ang, th, s):
    pts = [(x + math.cos(ang) * length * t, y + math.sin(ang) * length * t) for t in (0, 0.5, 1)]
    pen(smooth_open(pts), stroke=th["leaf2"], width=s * 0.002)
    for k in range(1, 7):
        t = k / 7
        px, py = x + math.cos(ang) * length * t, y + math.sin(ang) * length * t
        ln = length * 0.22 * (1 - t * 0.4)
        for side in (-1, 1):
            a = ang + side * 0.7
            pen(ellipse(px + math.cos(a) * ln * 0.5, py + math.sin(a) * ln * 0.5, ln * 0.5, ln * 0.18, a),
                fill=th["leaf"] if side < 0 else th["leaf2"])


def _rose(pen, x, y, r, th, rng):
    c0, c1 = (th["flower"], th["flower2"]) if rng.random() < 0.6 else (th["flower2"], th["flower"])
    for k in range(7):
        a = k * 2 * math.pi / 7 + rng.uniform(0, 0.4)
        pen(ellipse(x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a), r * 0.6, r * 0.48, a), fill=c0)
    pen(circle(x, y, r * 0.62), fill=shade(c0, -0.06))
    for k in range(3):
        rr = r * (0.5 - 0.14 * k)
        p = Path()
        a0 = rng.uniform(0, 6.28)
        pts = [(x + rr * math.cos(a0 + t * 4.6) * (1 - t * 0.35), y + rr * math.sin(a0 + t * 4.6) * (1 - t * 0.35)) for t in [i / 10 for i in range(11)]]
        pen(smooth_open(pts), stroke=shade(c0, -0.2), width=r * 0.05)
    pen(circle(x, y, r * 0.1), fill=c1)


def _cluster(pen, x, y, size, ang, th, rng, s, kind):
    """A corner bouquet pointing into the card along ang."""
    if kind == "greenery":
        for d in (-0.6, -0.15, 0.3, 0.75):
            _eucalyptus(pen, x, y, size * rng.uniform(0.75, 1.05), ang + d, th, s)
    else:
        for d in (-0.8, -0.2, 0.5):
            _leafy(pen, x, y, size * rng.uniform(0.7, 1.0), ang + d, th, s)
        _eucalyptus(pen, x, y, size * 0.8, ang + 0.15, th, s)
        for k, (dd, rr) in enumerate(((0.0, 0.0), (0.35, 0.28), (-0.4, 0.3))):
            rx = x + math.cos(ang + dd) * size * rr
            ry = y + math.sin(ang + dd) * size * rr
            _rose(pen, rx, ry, size * (0.2 if k == 0 else 0.14), th, rng)


def _arch(x, y, w, h):
    return Path().M(x, y + h).L(x, y + w / 2).C(x, y - w * 0.05, x + w, y - w * 0.05, x + w, y + w / 2).L(x + w, y + h).Z()


def _card(pen, x, y, w, h, th, s, shadow=True, arch=False):
    sh = mix(shade(th["bg"], -0.35), th["bg"], 0.55)
    if shadow:
        pen(_arch(x + s * 0.006, y + s * 0.009, w, h) if arch else rounded_rect(x + s * 0.006, y + s * 0.009, w, h, s * 0.004), fill=sh)
    if arch:
        pen(_arch(x, y, w, h), fill=th["card"])
    else:
        pen(rounded_rect(x, y, w, h, s * 0.004), fill=th["card"])


def _decorate(pen, x, y, w, h, th, s, rng, decor, scale=1.0):
    k = min(w, h)
    if decor in ("greenery", "roses"):
        corners = [(x, y, math.pi / 4), (x + w, y + h, -3 * math.pi / 4)]
        if rng.random() < 0.4:
            corners = [(x + w, y, 3 * math.pi / 4), (x, y + h, -math.pi / 4)]
        for cx, cy, a in corners:
            _cluster(pen, cx + math.cos(a) * k * 0.02, cy + math.sin(a) * k * 0.02, k * 0.25 * scale, a, th, rng, s, decor)
    elif decor == "gold_frame":
        g = th["accent"]
        pen(rect(x + k * 0.05, y + k * 0.05, w - k * 0.1, h - k * 0.1), stroke=g, width=s * 0.0025)
        pen(rect(x + k * 0.065, y + k * 0.065, w - k * 0.13, h - k * 0.13), stroke=g, width=s * 0.0012)
        for cx, cy in ((x + k * 0.05, y + k * 0.05), (x + w - k * 0.05, y + k * 0.05), (x + k * 0.05, y + h - k * 0.05), (x + w - k * 0.05, y + h - k * 0.05)):
            pen(polygon([(cx, cy - k * 0.02), (cx + k * 0.02, cy), (cx, cy + k * 0.02), (cx - k * 0.02, cy)]), fill=g)
    else:                                                  # arch: leafy sprigs at the base
        for side in (-1, 1):
            _leafy(pen, x + w / 2 + side * w * 0.05, y + h - k * 0.04, k * 0.32 * scale, -math.pi / 2 - side * 0.9, th, s)
        pen(circle(x + w / 2, y + h - k * 0.05, k * 0.04 * scale), fill=th["flower2"])


def _lines(pen, items, cx, top, w, th, s):
    """items: (text, size factor, color key or None) stacked from top; returns the bottom y."""
    y = top
    for t, f, key in items:
        if t is None:
            y += f
            continue
        h = f
        if t == "---":
            pen(Path().M(cx - w * 0.12, y).L(cx + w * 0.12, y), stroke=th["accent"], width=s * 0.0018)
            y += h
            continue
        pen.text(t, cx, y + h / 2, h, th[key or "ink"], w * 0.7, 1.15 if h < s * 0.02 else 1.3)
        y += h * 1.75
    return y


def _invitation(pen, x, y, w, h, th, s, names, date, rng, decor, arch):
    _card(pen, x, y, w, h, th, s, arch=arch)
    _decorate(pen, x, y, w, h, th, s, rng, decor)
    cx = x + w / 2
    u = min(w, h * 0.72)
    a, b = names
    m, d, yr, day = date
    items = [("TOGETHER WITH THEIR FAMILIES", u * 0.028, None), (None, u * 0.04, None),
             (a, u * 0.085, None), ("AND", u * 0.032, "accent"), (b, u * 0.085, None), (None, u * 0.03, None),
             ("REQUEST THE PLEASURE OF YOUR COMPANY", u * 0.026, None), ("AT THE CELEBRATION OF THEIR MARRIAGE", u * 0.026, None),
             (None, u * 0.03, None), ("---", u * 0.03, None),
             (f"{day}  {m} {d}  {yr}", u * 0.04, None), ("AT FOUR IN THE AFTERNOON", u * 0.024, None), ("---", u * 0.03, None),
             ("THE GARDEN VENUE", u * 0.034, None), ("CITY NAME", u * 0.024, None)]
    total = sum((f * 1.75 if t not in (None, "---") else f) for t, f, _k in items)
    _lines(pen, items, cx, y + (h - total) / 2 + (h * 0.04 if arch else 0), w, th, s)


def _rsvp(pen, x, y, w, h, th, s, rng, decor):
    _card(pen, x, y, w, h, th, s)
    if decor in ("greenery", "roses"):
        _cluster(pen, x + w * 0.02, y + h * 0.02, min(w, h) * 0.3, math.pi / 4, th, rng, s, decor)
    elif decor == "gold_frame":
        _decorate(pen, x, y, w, h, th, s, rng, decor)
    cx = x + w / 2
    u = min(w, h)
    pen.text("RSVP", cx, y + h * 0.24, u * 0.12, th["ink"], w * 0.6, 1.3)
    pen.text("KINDLY REPLY BY THE FIRST OF MAY", cx, y + h * 0.38, u * 0.035, th["ink"], w * 0.82, 1.15)
    for k, lab in enumerate(("NAME", "GUESTS")):
        yy = y + h * (0.55 + 0.13 * k)
        pen.text(lab, x + w * 0.16, yy, u * 0.035, th["ink"], None, 1.15)
        pen(Path().M(x + w * 0.3, yy + u * 0.02).L(x + w * 0.86, yy + u * 0.02), stroke=th["accent"], width=s * 0.0014)
    for k, lab in enumerate(("ACCEPTS", "DECLINES")):
        bx = x + w * (0.2 + 0.36 * k)
        by = y + h * 0.84
        pen(circle(bx, by, u * 0.022), stroke=th["ink"], width=s * 0.0014)
        lw_ = L.measure(lab, u * 0.034, 1.15)
        pen.text(lab, bx + u * 0.05 + lw_ / 2, by, u * 0.034, th["ink"], None, 1.15)


def _menu(pen, x, y, w, h, th, s, rng, decor):
    _card(pen, x, y, w, h, th, s)
    if decor in ("greenery", "roses", "arch"):
        _cluster(pen, x + w / 2, y + h * 0.015, w * 0.32, math.pi / 2, th, rng, s, "greenery" if decor == "arch" else decor)
    else:
        _decorate(pen, x, y, w, h, th, s, rng, decor)
    cx = x + w / 2
    pen.text("MENU", cx, y + h * 0.2, w * 0.13, th["ink"], w * 0.7, 1.3)
    yy = y + h * 0.32
    for course in ("TO START", "MAIN COURSE", "DESSERT"):
        pen.text(course, cx, yy, w * 0.05, th["accent"], w * 0.8, 1.2)
        for k in range(2):
            ww = w * (0.6 - 0.12 * k)
            pen(rounded_rect(cx - ww / 2, yy + w * 0.06 + k * w * 0.05, ww, w * 0.016, w * 0.008), fill=mix(th["ink"], th["card"], 0.72))
        yy += h * 0.2


def _table(pen, x, y, w, h, th, s, rng, decor, n):
    _card(pen, x, y, w, h, th, s)
    _laurel(pen, x + w / 2, y + h * 0.56, min(w, h) * 0.32, th["leaf2"], leaves=7, gap=0.7)
    pen.text("TABLE", x + w / 2, y + h * 0.18, min(w, h) * 0.08, th["ink"], w * 0.7, 1.2)
    pen.text(str(n), x + w / 2, y + h * 0.56, min(w, h) * 0.26, th["ink"], w * 0.6, 1.4)


def _thanks(pen, x, y, w, h, th, s, rng, decor, names):
    _card(pen, x, y, w, h, th, s)
    if decor in ("greenery", "roses"):
        _cluster(pen, x + w, y + h, min(w, h) * 0.38, -3 * math.pi / 4, th, rng, s, decor)
    cx = x + w / 2
    u = min(w, h)
    pen.text("THANK", cx, y + h * 0.36, u * 0.13, th["ink"], w * 0.75, 1.3)
    pen.text("YOU", cx, y + h * 0.55, u * 0.13, th["ink"], w * 0.75, 1.3)
    pen.text(f"{names[0]} AND {names[1]}", cx, y + h * 0.74, u * 0.04, th["accent"], w * 0.8, 1.15)


def _date(rng):
    return rng.choice(MONTHS), rng.randint(1, 28), rng.choice([2027, 2027, 2028]), rng.choice(DAYS)


def _meta(style, subj, full, shorts, desc, th, extra, must):
    return {"kind": "ornament", "style": style, "subject": subj, "motifs": ["wedding", "invitation", "floral", "greenery"],
            "tags": ["wedding", "invitation", "wedding invitation", "stationery", "template", "elegant", "romantic", "floral",
                     "save the date", "marriage", "ceremony", th["name"].lower()] + extra,
            "colors": [th["bg"], th["card"], th["ink"], th["leaf"], th["flower"]], "bg": th["bg"], "size_class": "design_elements",
            "title_parts": (full, shorts, desc), "must": must, "generic_key": "wedding"}


def wedding_suite(rng, W, H, pal):
    tk = rng.choice(list(THEMES))
    th = THEMES[tk]
    decor = rng.choice(DECOR)
    doc = Doc(W, H, th["bg"])
    pen = Pen(doc)
    s = min(W, H)
    names = rng.choice(PAIRS)
    date = _date(rng)
    arch = decor == "arch"
    # layout: invitation big on the left, menu tall, rsvp/table/thanks small
    m = s * 0.05
    gw = W - 2 * m
    gh = H - 2 * m
    if W >= H:
        gap = gw * 0.035
        ih = gh * 0.94
        iw = min(ih / 1.42, gw * 0.38)
        ih = iw * 1.42
        mw = ih / 2.4
        rw = gw - iw - mw - 2 * gap
        top = m + (gh - ih) / 2
        _invitation(pen, m, top, iw, ih, th, s, names, date, rng, decor, arch)
        mx = m + iw + gap
        _menu(pen, mx, top, mw, ih, th, s, rng, decor)
        rx = mx + mw + gap
        rh = min(ih * 0.46, rw * 0.7)
        _rsvp(pen, rx, top, rw, rh, th, s, rng, decor)
        y2 = top + rh + gap
        bh = top + ih - y2
        tw = (rw - gap) / 2
        _table(pen, rx, y2, tw, bh, th, s, rng, decor, rng.randint(1, 12))
        _thanks(pen, rx + tw + gap, y2, tw, bh, th, s, rng, decor, names)
    else:
        gap = gw * 0.04
        iw = min(gw * 0.58, gh * 0.6 / 1.42)
        ih = iw * 1.42
        mw = gw - iw - gap
        _invitation(pen, m, m, iw, ih, th, s, names, date, rng, decor, arch)
        _menu(pen, m + iw + gap, m, mw, ih, th, s, rng, decor)
        y2 = m + ih + gap
        bh = H - m - y2
        cw = (gw - 2 * gap) / 3
        _rsvp(pen, m, y2, cw, bh, th, s, rng, decor)
        _table(pen, m + cw + gap, y2, cw, bh, th, s, rng, decor, rng.randint(1, 12))
        _thanks(pen, m + 2 * (cw + gap), y2, cw, bh, th, s, rng, decor, names)
    dw = {"greenery": "Eucalyptus Greenery", "roses": "Roses and Leaves", "gold_frame": "Minimal Gold Frame", "arch": "Boho Arch"}[decor]
    full = (f"Wedding Invitation Suite Template, {th['name']} Stationery Set with {dw}, Invitation, RSVP, Menu, Table Number "
            f"and Thank You Card, Elegant Printable Vector Design")
    shorts = [f"Wedding Invitation Suite with {dw}", "Wedding Invitation Suite", "Wedding Stationery Set"]
    desc = (f"{th['name']} wedding stationery suite with {dw.lower()}: invitation, RSVP card, menu, table number and thank-you card, "
            f"with sample names and date.")
    return doc, _meta("wedding_suite", "Wedding Invitation Suite", full, shorts, desc, th,
                      ["rsvp", "menu", "table number", "thank you card", "suite", "set", dw.lower()],
                      ["wedding invitation", "stationery", "template"])


def wedding_invitation(rng, W, H, pal):
    tk = rng.choice(list(THEMES))
    th = THEMES[tk]
    decor = rng.choice(DECOR)
    doc = Doc(W, H, th["bg"])
    pen = Pen(doc)
    s = min(W, H)
    ih = H * 0.84
    iw = min(W * 0.84, ih / 1.4)
    names = rng.choice(PAIRS)
    _invitation(pen, (W - iw) / 2, (H - ih) / 2, iw, ih, th, s, names, _date(rng), rng, decor, decor == "arch")
    if W > H * 1.2:                                        # extra greenery on the table around the card
        for side in (-1, 1):
            _eucalyptus(pen, W / 2 + side * iw * 0.62, H * 0.2, s * 0.3, math.pi / 2 + side * 0.25, th, s)
    dw = {"greenery": "Eucalyptus Greenery", "roses": "Roses and Leaves", "gold_frame": "Minimal Gold Frame", "arch": "Boho Arch"}[decor]
    full = (f"Elegant Wedding Invitation Template with {dw}, {th['name']} Printable Card Design with Sample Names, Date and Venue, "
            f"Romantic Vector Stationery")
    shorts = [f"Elegant Wedding Invitation with {dw}", "Wedding Invitation Template", "Wedding Invitation"]
    desc = f"{th['name']} wedding invitation with {dw.lower()} and sample couple names, date and venue."
    return doc, _meta("wedding_invitation", "Wedding Invitation", full, shorts, desc, th, [dw.lower(), "card"],
                      ["wedding invitation", "invitation", "template"])


def save_the_date(rng, W, H, pal):
    tk = rng.choice(list(THEMES))
    th = THEMES[tk]
    decor = rng.choice(["greenery", "roses", "gold_frame"])
    doc = Doc(W, H, th["bg"])
    pen = Pen(doc)
    s = min(W, H)
    cw, ch = W * 0.86, H * 0.84
    x, y = (W - cw) / 2, (H - ch) / 2
    _card(pen, x, y, cw, ch, th, s)
    _decorate(pen, x, y, cw, ch, th, s, rng, decor, scale=1.1)
    names = rng.choice(PAIRS)
    mth, d, yr, day = _date(rng)
    mn = MONTHS.index(mth) + 4
    cx, u = W / 2, min(cw, ch)
    pen.text("SAVE", cx, y + ch * 0.22, u * 0.12, th["ink"], cw * 0.6, 1.3)
    pen.text("THE DATE", cx, y + ch * 0.36, u * 0.07, th["accent"], cw * 0.6, 1.3)
    nums = [f"{mn:02d}", f"{d:02d}", str(yr)[2:]]
    gx = cw * 0.16
    for k, nstr in enumerate(nums):
        nx = cx + (k - 1) * gx * 1.3
        pen.text(nstr, nx, y + ch * 0.55, u * 0.1, th["ink"], gx, 1.4)
        if k < 2:
            pen(Path().M(nx + gx * 0.65, y + ch * 0.5).L(nx + gx * 0.65, y + ch * 0.6), stroke=th["accent"], width=s * 0.0025)
    pen.text(f"{names[0]} AND {names[1]}", cx, y + ch * 0.7, u * 0.045, th["ink"], cw * 0.6, 1.2)
    pen.text("FORMAL INVITATION TO FOLLOW", cx, y + ch * 0.78, u * 0.025, th["ink"], cw * 0.6, 1.1)
    full = (f"Save the Date Card Template, {th['name']} Wedding Announcement with Date Numbers and "
            f"{'Greenery' if decor == 'greenery' else 'Roses' if decor == 'roses' else 'Gold Frame'}, Printable Vector Design")
    shorts = ["Save the Date Wedding Card Template", "Save the Date Card", "Save the Date"]
    desc = f"{th['name']} save-the-date card with large date numbers and sample couple names."
    return doc, _meta("save_the_date", "Save the Date", full, shorts, desc, th, ["save the date", "announcement", "date"],
                      ["save the date", "wedding", "card"])


STYLES = {"wedding_suite": "Wedding stationery suite", "wedding_invitation": "Wedding invitation", "save_the_date": "Save the date"}
GENERATORS = {"wedding_suite": wedding_suite, "wedding_invitation": wedding_invitation, "save_the_date": save_the_date}
