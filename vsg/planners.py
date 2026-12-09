"""Planners and lists: printable to-do lists, grocery lists, habit and water trackers, meal planners, budgets,
daily and weekly planners, reading and workout logs and cleaning schedules.

Each page draws a random "look" (minimal, soft pastel, bold, boho, kids), header style, checkbox shape, line
style and corner decoration, so pages of the same kind still come out different. All text uses the built-in
vector lettering (capitals, digits).
"""
import math

from .core import Doc, Shape, rect, rounded_rect, circle, polygon, shade, mix, contrast, luminance
from . import lettering as L
from . import seasons as SE
from .calendars import cal_year

LOOKS = ["minimal", "soft", "bold", "boho", "kids"]
LOOK_WORD = {"minimal": "Minimalist", "soft": "Pastel", "bold": "Modern", "boho": "Boho", "kids": "Cute"}
DECOR = {"minimal": [], "soft": ["flower", "leaf", "heart", "sparkle_s"], "bold": ["star", "sparkle_s"],
         "boho": ["leaf", "sun", "daisy", "flower"], "kids": ["star", "heart", "rainbow", "sun"]}
BOHO = ["#C8775A", "#D9A47E", "#8F9E7A", "#B9845F", "#E2C3A3", "#7E8C6A"]
PASTEL = ["#F7C6C7", "#C9E4DE", "#FAEDCB", "#C6DEF1", "#DBCDF0", "#F2C6DE", "#D3E4CD"]
KIDS = ["#FF6B6B", "#4ECDC4", "#FFD166", "#6A4C93", "#1A936F", "#FF9F1C"]


class Page:
    """Layout helpers shared by every planner page."""

    def __init__(self, rng, W, H, pal, look=None):
        self.rng, self.W, self.H = rng, W, H
        self.look = look or rng.choice(LOOKS)
        lk = self.look
        cols = [c for c in pal.colors if 0.05 < luminance(c) < 0.7] or ["#E07A5F", "#3D405B"]
        if lk == "minimal":
            self.bg = rng.choice(["#FFFFFF", "#FFFFFF", "#FAFAF7"])
            self.ink = rng.choice(["#1E1E1E", "#2B2D42"])
            self.acc = rng.choice(cols + [self.ink])
        elif lk == "soft":
            self.bg = rng.choice(["#FFFFFF", "#FFFDF8", "#FBF7F4"])
            self.ink = "#4A4A5A"
            self.acc = shade(rng.choice(PASTEL), -0.25)
        elif lk == "bold":
            self.bg = "#FFFFFF"
            self.ink = "#1E1E1E"
            self.acc = max(cols, key=lambda c: contrast(c, "#FFFFFF"))
        elif lk == "boho":
            self.bg = rng.choice(["#FBF5EE", "#F8F1E7", "#FFFFFF"])
            self.ink = "#5B4636"
            self.acc = rng.choice(BOHO[:4])
        else:
            self.bg = "#FFFFFF"
            self.ink = "#2F2F3A"
            self.acc = rng.choice(KIDS)
        if contrast(self.acc, self.bg) < 2.2:
            self.acc = shade(self.acc, -0.35)
        self.soft = mix(self.acc, self.bg, 0.86)
        self.line = mix(self.ink, self.bg, 0.72)
        self.u = min(W, H) / 100.0                       # one layout unit
        self.box = rng.choice(["square", "round", "circle"])
        self.dashed = rng.random() < 0.3
        self.sec = rng.choice(["strip", "label", "tab", "pill"])
        self.lw = self.u * rng.choice([0.16, 0.2, 0.26])
        self.doc = Doc(W, H, self.bg)
        _add = self.doc.add       # one layer for the whole page, so later pieces are always drawn on top
        self.doc.add = lambda name, sh: _add("Planner page", sh)
        self.motifs = []
        m = self.u * rng.uniform(5.5, 7.5)
        self.x0, self.x1 = m, W - m
        self.y1 = H - m

    # ------------------------------------------------------------------ text
    def text(self, s, cx, cy, h, col=None, max_w=None, stroke=1.2, layer="Text"):
        shapes, w, _ = L.text(s, cx, cy, h, max_w, col or self.ink, stroke)
        for sh in shapes:
            self.doc.add(layer, sh)
        return w

    def ltext(self, s, x, cy, h, col=None, max_w=None, stroke=1.1, layer="Text"):
        w = L.width(s.upper(), stroke) * h / 6.0
        if max_w and w > max_w:
            w = max_w
        self.text(s, x + w / 2, cy, h, col, max_w, stroke, layer)
        return w

    # ------------------------------------------------------------------ pieces
    def header(self, title, sub=None):
        """Big title at the top; returns the y where the body starts."""
        u, W = self.u, self.W
        st = self.rng.choice(["plain", "underline", "pill", "banner", "boxed"])
        y = self.u * 9.5
        h = u * self.rng.uniform(4.2, 5.4)
        tw = L.width(title, 1.6) * h / 6
        maxw = (self.x1 - self.x0) * 0.86
        if tw > maxw:
            h *= maxw / tw
            tw = maxw
        tcol = self.acc if self.look != "minimal" or self.rng.random() < 0.5 else self.ink
        if st == "pill":
            self.doc.add("Header", Shape(rounded_rect(W / 2 - tw / 2 - u * 4, y - h * 1.0, tw + u * 8, h * 2.0, h), fill=self.soft))
        elif st == "banner":
            bx0, bx1 = W / 2 - tw / 2 - u * 6, W / 2 + tw / 2 + u * 6
            self.doc.add("Header", Shape(polygon([(bx0 - u * 3, y - h * 0.95), (bx1 + u * 3, y - h * 0.95), (bx1, y), (bx1 + u * 3, y + h * 0.95),
                                                  (bx0 - u * 3, y + h * 0.95), (bx0, y)]), fill=self.acc))
            tcol = "#FFFFFF" if contrast("#FFFFFF", self.acc) > 2 else self.ink
        elif st == "boxed":
            self.doc.add("Header", Shape(rounded_rect(W / 2 - tw / 2 - u * 4, y - h * 1.0, tw + u * 8, h * 2.0, u), stroke=self.acc, width=self.lw * 1.4))
        self.text(title, W / 2, y, h, tcol, maxw, 1.6, "Header")
        if st == "underline":
            self.doc.add("Header", Shape(rect(W / 2 - tw * 0.3, y + h * 0.95, tw * 0.6, u * 0.45), fill=self.acc))
        y += h * 1.4
        if sub:
            self.text(sub, W / 2, y + u * 1.2, u * 1.5, mix(self.ink, self.bg, 0.3), maxw, 1.1, "Header")
            y += u * 3
        # decoration either side of the title
        dec = DECOR[self.look]
        if dec and self.rng.random() < 0.8:
            name = self.rng.choice(dec)
            fn = getattr(SE, "mo_" + name, None)
            if fn:
                ds = h * 0.75
                for side in (-1, 1):
                    parts, word = fn(side * 0.2)
                    for sh in SE.paint(parts, ds, W / 2 + side * (tw / 2 + u * (7 if st in ("pill", "banner", "boxed") else 4) + ds * 0.4),
                                       self.u * 9.5, self.acc, mix(self.acc, "#FFD166", 0.5), self._ctx()):
                        self.doc.add("Decor", sh)
                self.motifs.append(word)
        return y + u * 2.5

    def _ctx(self):
        return {"leaf": "#7FA37A", "ink": self.ink, "light": "#FFFFFF", "dark": "#1E1E1E", "bg": self.bg}

    def write_line(self, label, x, y, w, h=None):
        """LABEL ______ (a blank to write on)."""
        h = h or self.u * 1.3
        lw = self.ltext(label, x, y, h, self.ink, w * 0.4, 1.2) + self.u
        self.hline(x + lw, x + w, y + h * 0.6)

    def hline(self, xa, xb, y, col=None, w=None):
        col, w = col or self.line, w or self.lw
        if self.dashed:
            n = max(1, int((xb - xa) / (self.u * 1.2)))
            step = (xb - xa) / n
            for i in range(n):
                self.doc.add("Lines", Shape(polygon([(xa + i * step, y), (xa + i * step + step * 0.55, y)], closed=False), stroke=col, width=w))
        else:
            self.doc.add("Lines", Shape(polygon([(xa, y), (xb, y)], closed=False), stroke=col, width=w, cap="butt"))

    def checkbox(self, x, y, s, col=None):
        col = col or self.acc
        if self.box == "circle":
            self.doc.add("Boxes", Shape(circle(x + s / 2, y + s / 2, s / 2), stroke=col, width=self.lw * 1.1))
        else:
            r = s * (0.25 if self.box == "round" else 0.04)
            self.doc.add("Boxes", Shape(rounded_rect(x, y, s, s, r), stroke=col, width=self.lw * 1.1))

    def section(self, x, y, w, h, title=None, fill=None):
        """A box with a heading; returns the inner area (x, y, w, h)."""
        u = self.u
        fill = fill if fill is not None else (self.soft if self.look in ("soft", "kids", "boho") and self.rng.random() < 0.5 else None)
        r = u * (1.6 if self.look in ("soft", "kids", "boho") else 0.6)
        self.doc.add("Sections", Shape(rounded_rect(x, y, w, h, r), fill=fill, stroke=self.acc if self.look != "minimal" else self.line,
                                       width=self.lw * 1.1))
        if not title:
            return x + u * 1.5, y + u * 1.5, w - u * 3, h - u * 3
        th = u * 1.55
        if self.sec == "strip":
            self.doc.add("Sections", Shape(rounded_rect(x, y, w, th * 2.4, r), fill=self.acc))
            self.doc.add("Sections", Shape(rect(x, y + th * 1.4, w, th * 1.0), fill=self.acc))
            self.text(title, x + w / 2, y + th * 1.2, th, "#FFFFFF" if contrast("#FFFFFF", self.acc) > 2 else self.ink, w * 0.85, 1.3)
            top = th * 2.4
        elif self.sec == "tab":
            tw = min(w * 0.8, L.width(title, 1.3) * th / 6 + u * 4)
            self.doc.add("Sections", Shape(rounded_rect(x + u * 1.5, y - th * 0.9, tw, th * 1.9, th * 0.5), fill=self.acc))
            self.text(title, x + u * 1.5 + tw / 2, y + 0.05 * th, th * 0.9, "#FFFFFF" if contrast("#FFFFFF", self.acc) > 2 else self.ink, tw * 0.85, 1.3)
            top = th * 1.4
        elif self.sec == "pill":
            tw = min(w * 0.8, L.width(title, 1.3) * th / 6 + u * 4)
            self.doc.add("Sections", Shape(rounded_rect(x + w / 2 - tw / 2, y + u * 1.2, tw, th * 1.9, th * 0.95), fill=self.soft if fill is None else self.bg))
            self.text(title, x + w / 2, y + u * 1.2 + th * 0.95, th * 0.9, self.acc, tw * 0.85, 1.3)
            top = u * 1.2 + th * 2.6
        else:
            self.ltext(title, x + u * 1.8, y + u * 2.2, th, self.acc, w * 0.85, 1.35)
            self.hline(x + u * 1.8, x + w - u * 1.8, y + u * 3.6, self.acc, self.lw)
            top = u * 4.4
        return x + u * 1.5, y + top + u * 0.8, w - u * 3, h - top - u * 2

    def check_rows(self, x, y, w, h, n=None, gap=None, boxes=True):
        gap = gap or self.u * self.rng.uniform(3.0, 3.8)
        n = n or max(1, int(h / gap))
        s = gap * 0.42
        for i in range(n):
            cy = y + gap * (i + 0.72)
            if boxes:
                self.checkbox(x, cy - s * 0.85, s)
                self.hline(x + s * 1.7, x + w, cy)
            else:
                self.hline(x, x + w, cy)
        return n

    def table(self, x, y, w, h, heads, widths, rows=None):
        u = self.u
        hh = u * 3.2
        tot = sum(widths)
        xs = [x]
        for wd in widths:
            xs.append(xs[-1] + w * wd / tot)
        hdr = self.acc if self.look in ("bold", "kids") else self.soft
        self.doc.add("Table", Shape(rounded_rect(x, y, w, hh, u * 0.6), fill=hdr))
        tc = "#FFFFFF" if contrast("#FFFFFF", hdr) > 2.2 else self.ink
        for i, hd in enumerate(heads):
            self.text(hd, (xs[i] + xs[i + 1]) / 2, y + hh / 2, u * 1.25, tc, (xs[i + 1] - xs[i]) * 0.85, 1.2)
        rh = u * self.rng.uniform(3.0, 3.6)
        n = rows or int((h - hh) / rh)
        for r in range(n):
            yy = y + hh + rh * (r + 1)
            if self.look in ("soft", "kids") and r % 2 == 0:
                self.doc.add("Table", Shape(rect(x, yy - rh, w, rh), fill=mix(self.soft, self.bg, 0.5)))
            self.hline(x, x + w, yy)
        for xv in xs[1:-1]:
            self.doc.add("Table", Shape(polygon([(xv, y + hh), (xv, y + hh + rh * n)], closed=False), stroke=self.line, width=self.lw * 0.8))
        return xs, y + hh, rh, n

    def corner_decor(self):
        """A few motifs scattered in the margins for the decorated looks."""
        if self.look in ("minimal", "bold") or self.rng.random() < 0.35:
            return
        dec = DECOR[self.look]
        u = self.u
        for (x, y) in ((self.x0 * 0.55, self.H - self.x0 * 0.55), (self.W - self.x0 * 0.55, self.H - self.x0 * 0.55)):
            parts, word = getattr(SE, "mo_" + self.rng.choice(dec))(self.rng.uniform(-0.4, 0.4))
            for sh in SE.paint(parts, u * 3.2, x, y, mix(self.acc, self.bg, 0.25), "#FFD166", self._ctx()):
                self.doc.add("Decor", sh)

    def info(self, style, name, extra_tags, uses_title, motifs=None, sub=""):
        lk = LOOK_WORD[self.look]
        what = name.title()
        title = (f"{lk} {what} Printable Template{sub}, {uses_title}, Vector Planner Page for Home, Office and Bullet Journal")
        shorts = [f"{lk} {what} Printable Planner Template{sub}", f"{lk} {what} Printable Template", f"{what} Printable Template", what]
        desc = (f"{lk.lower()} printable {name.lower()} template{sub.lower()}. {uses_title}. Vector planner page, ready to print "
                f"at home or use in a digital planner.")
        tags = [name.lower(), f"{name.lower()} template", f"printable {name.lower()}"] + extra_tags + [lk.lower(), "planner page"]
        return {"kind": "calendar", "planner": True, "style": style, "subject": f"{lk} {what}", "year": None, "week_start": None,
                "label": lk, "motifs": (motifs or []) + self.motifs, "tags": tags, "colors": [self.acc], "bg": self.bg,
                "size_class": "design_elements", "themed": True, "title_parts": (title, shorts, desc),
                "must": [name.lower(), "printable", "planner"]}


# ====================================================================== pages
def todo(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["TO DO LIST", "TO DO", "THINGS TO DO", "MY TO DO LIST"]))
    u = p.u
    p.write_line("DATE", p.x0, y + u, (p.x1 - p.x0) * 0.48)
    y += u * 5
    two = W > H * 0.8 or rng.random() < 0.45
    if two:
        lw = (p.x1 - p.x0) * 0.62
        ix, iy, iw, ih = p.section(p.x0, y, lw, p.y1 - y, None if rng.random() < 0.5 else "TASKS", fill=None)
        p.check_rows(ix, iy, iw, ih)
        rx = p.x0 + lw + u * 2.5
        rw = p.x1 - rx
        hh = (p.y1 - y - u * 2.5) / 2
        ix, iy, iw, ih = p.section(rx, y, rw, hh, "PRIORITIES")
        p.check_rows(ix, iy, iw, ih, n=3, gap=ih / 3)
        ix, iy, iw, ih = p.section(rx, y + hh + u * 2.5, rw, hh, "NOTES")
        p.check_rows(ix, iy, iw, ih, boxes=False)
    else:
        ix, iy, iw, ih = p.section(p.x0, y, p.x1 - p.x0, p.y1 - y, None)
        p.check_rows(ix, iy, iw, ih)
    p.corner_decor()
    return p.doc, p.info("todo", "To-Do List", ["to do list", "checklist", "task list", "daily tasks", "productivity", "checkbox"],
                         "Daily Checklist with Checkboxes and Notes", ["checkboxes", "lines"])


GROCERY = [("PRODUCE", "apple"), ("DAIRY", "drop"), ("MEAT AND FISH", None), ("BAKERY", "wheat"), ("PANTRY", "honey"),
           ("FROZEN", "snowflake"), ("DRINKS", "drop"), ("SNACKS", "icecream"), ("HOUSEHOLD", None), ("OTHER", "star")]


def grocery(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["GROCERY LIST", "SHOPPING LIST", "GROCERIES"]))
    u = p.u
    secs = GROCERY[:]
    k = rng.choice([6, 8]) if H >= W else rng.choice([6, 8])
    keep = secs[:2] + rng.sample(secs[2:-1], k - 3) + [secs[-1]]
    cols = 2 if H >= W else 4
    rows = math.ceil(len(keep) / cols)
    gw = (p.x1 - p.x0 - u * 2.5 * (cols - 1)) / cols
    gh = (p.y1 - y - u * 2.5 * (rows - 1)) / rows
    for i, (name, mo) in enumerate(keep):
        c, r = i % cols, i // cols
        x, yy = p.x0 + c * (gw + u * 2.5), y + r * (gh + u * 2.5)
        ix, iy, iw, ih = p.section(x, yy, gw, gh, name)
        p.check_rows(ix, iy, iw, ih, gap=u * 3.1)
        if mo and p.look != "minimal" and rng.random() < 0.6:
            fn = getattr(SE, "mo_" + mo, None)
            if fn:
                parts, word = fn(0)
                for sh in SE.paint(parts, u * 1.9, x + gw - u * 2.6, yy + gh - u * 2.6, mix(p.acc, p.bg, 0.3), "#FFD166", p._ctx()):
                    p.doc.add("Decor", sh)
    return p.doc, p.info("grocery", "Grocery List", ["shopping list", "food list", "meal prep", "supermarket", "checklist", "kitchen"],
                         "Shopping Checklist with a Section for Each Store Aisle", ["produce", "dairy", "pantry"])


def habit(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header("HABIT TRACKER", rng.choice([None, "MONTH ...............", "THIS MONTH"]))
    u = p.u
    n = rng.choice([8, 10, 12])
    days = 31
    gx0 = p.x0 + (p.x1 - p.x0) * 0.27
    cw = (p.x1 - gx0) / days
    top = y + u * 3
    rh = min((p.y1 - top) / (n + 1.5), cw * 2.6)
    for d in range(days):
        p.text(str(d + 1), gx0 + cw * (d + 0.5), top, min(cw * 0.42, u * 1.1), p.ink, cw * 0.9, 1.1)
    shape = rng.choice(["circle", "square", "round"])
    for r in range(n):
        cy = top + rh * (r + 1.1)
        if p.look in ("soft", "kids", "boho") and r % 2 == 0:
            p.doc.add("Grid", Shape(rounded_rect(p.x0, cy - rh * 0.5, p.x1 - p.x0, rh, rh * 0.3), fill=mix(p.soft, p.bg, 0.4)))
        p.hline(p.x0 + u, gx0 - u * 1.5, cy + rh * 0.28)
        s = min(cw, rh) * 0.62
        for d in range(days):
            x = gx0 + cw * (d + 0.5)
            col = mix(p.acc, p.bg, 0.15)
            if shape == "circle":
                p.doc.add("Grid", Shape(circle(x, cy, s / 2), stroke=col, width=p.lw * 0.8))
            else:
                p.doc.add("Grid", Shape(rounded_rect(x - s / 2, cy - s / 2, s, s, s * (0.3 if shape == "round" else 0.05)), stroke=col, width=p.lw * 0.8))
    p.corner_decor()
    return p.doc, p.info("habit", "Habit Tracker", ["monthly habit tracker", "31 days", "goals", "routine", "self care", "bullet journal"],
                         "31 Day Monthly Grid for Daily Habits and Goals", ["31 day grid"])


DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]


def meal(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["MEAL PLANNER", "WEEKLY MEAL PLANNER", "MEAL PLAN"]))
    u = p.u
    meals = rng.choice([["BREAKFAST", "LUNCH", "DINNER"], ["BREAKFAST", "LUNCH", "DINNER", "SNACKS"]])
    side = rng.random() < 0.6
    gx1 = p.x1 - ((p.x1 - p.x0) * 0.3 + u * 2.5 if side else 0)
    lab_w = (gx1 - p.x0) * 0.2
    cw = (gx1 - p.x0 - lab_w) / len(meals)
    hh = u * 3.2
    rh = (p.y1 - y - hh) / 7
    hdr = p.acc if p.look in ("bold", "kids") else p.soft
    tc = "#FFFFFF" if contrast("#FFFFFF", hdr) > 2.2 else p.ink
    for i, m in enumerate(meals):
        x = p.x0 + lab_w + cw * i
        p.doc.add("Table", Shape(rounded_rect(x + u * 0.3, y, cw - u * 0.6, hh, u * 0.6), fill=hdr))
        p.text(m, x + cw / 2, y + hh / 2, u * 1.2, tc, cw * 0.85, 1.2)
    for r, d in enumerate(DAYS):
        yy = y + hh + u * 0.6 + rh * r
        p.doc.add("Table", Shape(rounded_rect(p.x0, yy + u * 0.3, lab_w - u * 0.6, rh - u * 0.6, u * 0.6), fill=p.soft if p.look != "minimal" else None,
                                 stroke=None if p.look != "minimal" else p.line, width=p.lw))
        p.text(d[:3], p.x0 + (lab_w - u * 0.6) / 2, yy + rh / 2, u * 1.4, p.acc, lab_w * 0.8, 1.3)
        for i in range(len(meals)):
            x = p.x0 + lab_w + cw * i
            p.doc.add("Table", Shape(rounded_rect(x + u * 0.3, yy + u * 0.3, cw - u * 0.6, rh - u * 0.6, u * 0.6), stroke=p.line, width=p.lw))
    if side:
        sx = gx1 + u * 2.5
        ix, iy, iw, ih = p.section(sx, y, p.x1 - sx, p.y1 - y, "SHOPPING LIST")
        p.check_rows(ix, iy, iw, ih, gap=u * 3.0)
    return p.doc, p.info("meal", "Weekly Meal Planner", ["meal plan", "menu planner", "weekly menu", "food planner", "meal prep", "breakfast lunch dinner"],
                         "Breakfast Lunch and Dinner for Every Day" + (" with Shopping List" if side else ""), ["days of the week"])


def budget(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["MONTHLY BUDGET", "BUDGET PLANNER", "MY BUDGET"]))
    u = p.u
    p.write_line("MONTH", p.x0, y + u, (p.x1 - p.x0) * 0.45)
    y += u * 5
    tw = (p.x1 - p.x0)
    top_h = (p.y1 - y) * 0.2
    bw = (tw - u * 5) / 3
    for i, t in enumerate(["INCOME", "EXPENSES", "SAVINGS"]):
        ix, iy, iw, ih = p.section(p.x0 + i * (bw + u * 2.5), y, bw, top_h, t)
        p.text("$", ix + u * 1.2, iy + ih * 0.55, u * 1.8, p.acc, None, 1.3)
        p.hline(ix + u * 3, ix + iw, iy + ih * 0.7)
    y += top_h + u * 3
    rem = p.y1 - y
    p.table(p.x0, y, tw, rem * 0.68, ["EXPENSE", "DUE DATE", "BUDGET", "ACTUAL", "PAID"], [3, 1.6, 1.4, 1.4, 1])
    y2 = y + rem * 0.68 + u * 2.5
    gh = p.y1 - y2
    ix, iy, iw, ih = p.section(p.x0, y2, tw * 0.55, gh, "SAVINGS GOAL")
    seg = 10
    for k in range(seg):           # a progress bar to colour in
        sx = ix + iw * k / seg
        p.doc.add("Boxes", Shape(rounded_rect(sx + u * 0.2, iy + ih * 0.25, iw / seg - u * 0.4, ih * 0.4, u * 0.4), stroke=p.acc, width=p.lw))
    ix, iy, iw, ih = p.section(p.x0 + tw * 0.55 + u * 2.5, y2, tw * 0.45 - u * 2.5, gh, "NOTES")
    p.check_rows(ix, iy, iw, ih, boxes=False, gap=u * 3)
    return p.doc, p.info("budget", "Monthly Budget Planner", ["budget", "finance planner", "expense tracker", "money", "savings", "bills", "personal finance"],
                         "Income Expenses and Savings Tracker with Bill Table", ["dollar sign", "progress bar"])


def weekly(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["WEEKLY PLANNER", "THIS WEEK", "MY WEEK", "WEEK PLANNER"]))
    u = p.u
    p.write_line("WEEK OF", p.x0, y + u, (p.x1 - p.x0) * 0.5)
    y += u * 5
    portrait = H >= W
    cells = DAYS + ["TO DO"] if rng.random() < 0.6 else DAYS + ["NOTES"]
    cols = 2 if portrait else 4
    rows = math.ceil(len(cells) / cols)
    gw = (p.x1 - p.x0 - u * 2.5 * (cols - 1)) / cols
    gh = (p.y1 - y - u * 2.5 * (rows - 1)) / rows
    for i, d in enumerate(cells):
        c, r = i % cols, i // cols
        x, yy = p.x0 + c * (gw + u * 2.5), y + r * (gh + u * 2.5)
        ix, iy, iw, ih = p.section(x, yy, gw, gh, d)
        p.check_rows(ix, iy, iw, ih, boxes=(d == "TO DO") or rng.random() < 0.3, gap=u * 3)
    return p.doc, p.info("weekly", "Weekly Planner", ["week planner", "weekly schedule", "agenda", "organizer", "seven days", "to do"],
                         "Monday to Sunday Layout with To-Do List", ["days of the week"])


def daily(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["DAILY PLANNER", "TODAY", "MY DAY", "DAY PLANNER"]))
    u = p.u
    p.write_line("DATE", p.x0, y + u, (p.x1 - p.x0) * 0.4)
    days = "MTWTFSS"
    for i, d in enumerate(days):
        cx = p.x0 + (p.x1 - p.x0) * 0.55 + i * u * 3.6
        p.doc.add("Boxes", Shape(circle(cx, y + u * 1.0, u * 1.35), stroke=p.acc, width=p.lw))
        p.text(d, cx, y + u * 1.0, u * 1.0, p.acc, None, 1.2)
    y += u * 5
    lw = (p.x1 - p.x0) * 0.52
    ix, iy, iw, ih = p.section(p.x0, y, lw, p.y1 - y, "SCHEDULE")
    hours = list(range(6, 22))
    rh = ih / len(hours)
    for i, hr in enumerate(hours):
        cy = iy + rh * (i + 0.7)
        lab = f"{(hr - 1) % 12 + 1}{'AM' if hr < 12 else 'PM'}"
        p.ltext(lab, ix, cy - rh * 0.15, min(u * 1.1, rh * 0.38), p.acc, iw * 0.2, 1.2)
        p.hline(ix + iw * 0.22, ix + iw, cy)
    rx = p.x0 + lw + u * 2.5
    rw = p.x1 - rx
    hs = p.y1 - y
    parts = [("TOP 3", 0.2, 3), ("TO DO", 0.38, None), ("WATER", 0.12, 0), ("NOTES", 0.3, None)]
    yy = y
    for name, frac, n in parts:
        hh = (hs - u * 2.5 * (len(parts) - 1)) * frac
        ix, iy, iw, ih = p.section(rx, yy, rw, hh, name)
        if name == "WATER":
            for k in range(8):       # eight glasses to tick
                gx = ix + iw * (k + 0.5) / 8
                s = min(iw / 8, ih) * 0.6
                p.doc.add("Boxes", Shape(polygon([(gx - s * 0.4, iy + ih * 0.2), (gx + s * 0.4, iy + ih * 0.2), (gx + s * 0.3, iy + ih * 0.2 + s), (gx - s * 0.3, iy + ih * 0.2 + s)]),
                                         stroke=p.acc, width=p.lw))
        elif name == "NOTES":
            p.check_rows(ix, iy, iw, ih, boxes=False, gap=u * 3)
        else:
            p.check_rows(ix, iy, iw, ih, n=n, gap=(ih / n if n else u * 3))
        yy += hh + u * 2.5
    return p.doc, p.info("daily", "Daily Planner", ["day planner", "hourly schedule", "to do list", "water tracker", "priorities", "agenda"],
                         "Hourly Schedule with Priorities, To-Do List and Water Tracker", ["glasses of water"])


def reading(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["READING LOG", "BOOK TRACKER", "BOOKS I READ"]))
    u = p.u
    xs, ty, rh, n = p.table(p.x0, y, p.x1 - p.x0, p.y1 - y, ["TITLE", "AUTHOR", "DATE", "RATING"], [3.2, 2.2, 1.2, 1.7])
    for r in range(n):          # five stars to colour in on every row
        cy = ty + rh * (r + 0.55)
        for k in range(5):
            cx = xs[3] + (xs[4] - xs[3]) * (k + 0.5) / 5
            pts = [(cx + math.cos(-math.pi / 2 + j * math.pi / 5) * (rh * (0.24 if j % 2 == 0 else 0.1)),
                    cy + math.sin(-math.pi / 2 + j * math.pi / 5) * (rh * (0.24 if j % 2 == 0 else 0.1))) for j in range(10)]
            p.doc.add("Stars", Shape(polygon(pts), stroke=p.acc, width=p.lw * 0.8))
    p.corner_decor()
    return p.doc, p.info("reading", "Reading Log", ["book log", "reading tracker", "books", "book review", "library", "reading journal"],
                         "Book Tracker Table with Star Ratings", ["stars", "books"])


def water(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["WATER TRACKER", "DRINK MORE WATER", "HYDRATION TRACKER"]))
    u = p.u
    days, glasses = 31, 8
    cols = 2 if H >= W else 3
    per = math.ceil(days / cols)
    cw = (p.x1 - p.x0 - u * 3 * (cols - 1)) / cols
    rh = (p.y1 - y) / per
    blue = p.acc if p.look in ("bold", "kids") else "#4FA3D9"
    for d in range(days):
        c, r = d // per, d % per
        x, cy = p.x0 + c * (cw + u * 3), y + rh * (r + 0.5)
        p.text(str(d + 1), x + u * 1.5, cy, min(u * 1.2, rh * 0.45), p.ink, u * 3, 1.2)
        for k in range(glasses):
            gx = x + u * 4.5 + (cw - u * 5) * (k + 0.5) / glasses
            s = min(rh * 0.36, (cw - u * 5) / glasses * 0.36)
            p.doc.add("Drops", Shape(polygon([(gx, cy - s * 1.2)] + [(gx + math.cos(a) * s * 0.8, cy + s * 0.2 + math.sin(a) * s * 0.8)
                                                                     for a in [-0.4 + i * (math.pi + 0.8) / 10 for i in range(11)]]),
                                     stroke=blue, width=p.lw * 0.7))
    p.motifs.append("water drops")
    return p.doc, p.info("water", "Water Intake Tracker", ["hydration", "drink water", "health", "wellness", "daily habit", "water drops"],
                         "31 Days with 8 Glasses a Day to Color In", ["water drops"])


def workout(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["WORKOUT LOG", "FITNESS TRACKER", "GYM LOG", "WORKOUT PLANNER"]))
    u = p.u
    p.write_line("DATE", p.x0, y + u, (p.x1 - p.x0) * 0.4)
    p.write_line("FOCUS", p.x0 + (p.x1 - p.x0) * 0.5, y + u, (p.x1 - p.x0) * 0.5)
    y += u * 5
    rem = p.y1 - y
    p.table(p.x0, y, p.x1 - p.x0, rem * 0.7, ["EXERCISE", "SETS", "REPS", "WEIGHT", "DONE"], [3.4, 1, 1, 1.3, 1])
    y2 = y + rem * 0.7 + u * 2.5
    half = (p.x1 - p.x0 - u * 2.5) / 2
    ix, iy, iw, ih = p.section(p.x0, y2, half, p.y1 - y2, "CARDIO")
    p.check_rows(ix, iy, iw, ih, gap=u * 3)
    ix, iy, iw, ih = p.section(p.x0 + half + u * 2.5, y2, half, p.y1 - y2, "NOTES")
    p.check_rows(ix, iy, iw, ih, boxes=False, gap=u * 3)
    return p.doc, p.info("workout", "Workout Log", ["fitness log", "gym tracker", "exercise", "training", "sets and reps", "fitness planner"],
                         "Exercise Table with Sets Reps and Weight plus Cardio and Notes", ["table"])


def cleaning(rng, W, H, pal):
    p = Page(rng, W, H, pal)
    y = p.header(rng.choice(["CLEANING SCHEDULE", "CLEANING CHECKLIST", "HOUSE CHORES"]))
    u = p.u
    parts = [("DAILY", 0.3), ("WEEKLY", 0.36), ("MONTHLY", 0.34)]
    if W > H:
        cw = (p.x1 - p.x0 - u * 5) / 3
        for i, (nm, _) in enumerate(parts):
            ix, iy, iw, ih = p.section(p.x0 + i * (cw + u * 2.5), y, cw, p.y1 - y, nm)
            p.check_rows(ix, iy, iw, ih, gap=u * 3.2)
    else:
        yy = y
        for nm, f in parts:
            hh = (p.y1 - y - u * 5) * f
            ix, iy, iw, ih = p.section(p.x0, yy, p.x1 - p.x0, hh, nm)
            half = (iw - u * 3) / 2
            p.check_rows(ix, iy, half, ih, gap=u * 3.2)
            p.check_rows(ix + half + u * 3, iy, half, ih, gap=u * 3.2)
            yy += hh + u * 2.5
    p.corner_decor()
    return p.doc, p.info("cleaning", "Cleaning Schedule", ["chore chart", "cleaning checklist", "housework", "chores", "home organization", "routine"],
                         "Daily Weekly and Monthly Chore Checklist", ["checkboxes"])


STYLES = {
    "todo": "To do list",
    "grocery": "Grocery / shopping list",
    "habit": "Habit tracker (31 days)",
    "meal": "Weekly meal planner",
    "budget": "Monthly budget planner",
    "weekly": "Weekly planner",
    "daily": "Daily planner",
    "reading": "Reading log",
    "water": "Water tracker",
    "workout": "Workout log",
    "cleaning": "Cleaning schedule",
}
GENERATORS = {"todo": todo, "grocery": grocery, "habit": habit, "meal": meal, "budget": budget, "weekly": weekly,
              "daily": daily, "reading": reading, "water": water, "workout": workout, "cleaning": cleaning}

# kitchen printables live in their own module but belong to Planners & lists
from .kitchen import STYLES as _KS, GENERATORS as _KG  # noqa: E402
STYLES.update(_KS)
GENERATORS.update(_KG)
