"""Kitchen printables for Planners & lists: recipe cards (ingredients, directions, servings and time) and a weekly meal
plan with breakfast, lunch, dinner and snacks plus a grocery list."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, shade, mix
from .brand import Pen
from .wedding import _leafy
from .labels import _fruit

THEMES = [
    {"name": "Sage Kitchen", "bg": "#F4F1EA", "card": "#FFFFFF", "ink": "#3F4A3C", "acc": "#8FA58A", "line": "#D5D9CF"},
    {"name": "Red Gingham", "bg": "#FFF8F0", "card": "#FFFFFF", "ink": "#4A2C2A", "acc": "#D64545", "line": "#F0D5D0"},
    {"name": "Lemon", "bg": "#FFFBEA", "card": "#FFFFFF", "ink": "#3D3A2A", "acc": "#E9B200", "line": "#F1E6BF"},
    {"name": "Blue Farmhouse", "bg": "#EEF3F8", "card": "#FFFFFF", "ink": "#2F3E52", "acc": "#5B84B1", "line": "#D3DEEA"},
    {"name": "Terracotta", "bg": "#F6EDE4", "card": "#FFFCF8", "ink": "#5B3A29", "acc": "#C46A44", "line": "#EBD8C8"},
    {"name": "Olive", "bg": "#F3F2E8", "card": "#FFFFFF", "ink": "#3B3A26", "acc": "#7D7A3C", "line": "#DEDCC5"},
    {"name": "Blush", "bg": "#FBF0EE", "card": "#FFFFFF", "ink": "#5A3A3E", "acc": "#D88C9A", "line": "#F1D7DA"},
    {"name": "Mint", "bg": "#EEF8F3", "card": "#FFFFFF", "ink": "#24453A", "acc": "#3FAE8C", "line": "#CFE9DD"},
    {"name": "Charcoal and Mustard", "bg": "#EFEDE8", "card": "#FFFFFF", "ink": "#2B2B2B", "acc": "#D9A21B", "line": "#DAD6CC"},
    {"name": "Lavender", "bg": "#F3F0FA", "card": "#FFFFFF", "ink": "#3E3460", "acc": "#8E7CC3", "line": "#DED8EF"},
]


def _gingham(pen, x, y, w, h, col, sq):
    n = int(w / sq) + 1
    m = int(h / sq) + 1
    light = mix(col, "#FFFFFF", 0.75)
    for i in range(0, n, 2):
        pen(rect(x + i * sq, y, min(sq, x + w - (x + i * sq)), h), fill=light)
    for j in range(0, m, 2):
        pen(rect(x, y + j * sq, w, min(sq, y + h - (y + j * sq))), fill=light)
    for i in range(0, n, 2):
        for j in range(0, m, 2):
            if x + i * sq < x + w and y + j * sq < y + h:
                pen(rect(x + i * sq, y + j * sq, min(sq, x + w - (x + i * sq)), min(sq, y + h - (y + j * sq))), fill=mix(col, "#FFFFFF", 0.45))


def _lines(pen, x0, x1, y0, n, step, col, lw):
    for k in range(n):
        y = y0 + k * step
        pen(Path().M(x0, y).L(x1, y), stroke=col, width=lw)


def _recipe(pen, rng, x, y, w, h, th, s, deco):
    pen(rounded_rect(x + s * 0.005, y + s * 0.007, w, h, s * 0.008), fill=mix(shade(th["bg"], -0.3), th["bg"], 0.5))
    pen(rounded_rect(x, y, w, h, s * 0.008), fill=th["card"])
    band = h * 0.16
    if deco == "gingham":
        _gingham(pen, x, y, w, band, th["acc"], band / 4)
    else:
        pen(rect(x, y, w, band), fill=th["acc"])
    u = min(w, h)
    pen.text("RECIPE", x + w / 2, y + band / 2, band * 0.42, "#FFFFFF" if deco != "gingham" else th["ink"], w * 0.6, 1.8)
    if deco == "leaves":
        for side in (-1, 1):
            _leafy(pen, x + w / 2 + side * w * 0.22, y + band / 2, band * 0.6, math.pi / 2 + side * math.pi / 2, {"leaf": "#FFFFFF", "leaf2": "#FFFFFF"}, s)
    elif deco == "fruit":
        _fruit(pen, rng.choice(["lemon", "strawberry", "cherry", "tomato"]), x + w * 0.88, y + band / 2, band * 0.32, s)
    yy = y + band + h * 0.06
    lw = s * 0.0016
    fs = u * 0.035
    for lab, xx, ww in (("RECIPE NAME", x + w * 0.05, w * 0.9),):
        pen.text(lab, xx + L_w(lab, fs) / 2, yy, fs, th["ink"], None, 1.4)
        pen(Path().M(xx + L_w(lab, fs) + u * 0.02, yy + fs * 0.6).L(xx + ww, yy + fs * 0.6), stroke=th["line"], width=lw * 1.4)
    yy += h * 0.09
    third = w * 0.9 / 3
    for k, lab in enumerate(("SERVES", "PREP", "COOK")):
        xx = x + w * 0.05 + k * third
        pen.text(lab, xx + L_w(lab, fs * 0.8) / 2, yy, fs * 0.8, th["acc"], None, 1.3)
        pen(Path().M(xx + L_w(lab, fs * 0.8) + u * 0.015, yy + fs * 0.5).L(xx + third - u * 0.03, yy + fs * 0.5), stroke=th["line"], width=lw * 1.4)
    yy += h * 0.08
    split = x + w * 0.42
    pen.text("INGREDIENTS", x + w * 0.05 + L_w("INGREDIENTS", fs) / 2, yy, fs, th["ink"], None, 1.5)
    pen.text("DIRECTIONS", split + w * 0.03 + L_w("DIRECTIONS", fs) / 2, yy, fs, th["ink"], None, 1.5)
    top = yy + h * 0.06
    step = h * 0.065
    n = max(3, int((y + h * 0.94 - top) / step))
    for k in range(n):
        ly = top + k * step
        pen(circle(x + w * 0.06, ly - step * 0.15, u * 0.006), fill=th["acc"])
        pen(Path().M(x + w * 0.08, ly).L(split - w * 0.02, ly), stroke=th["line"], width=lw * 1.4)
        pen.text(str(k + 1), split + w * 0.04, ly - step * 0.2, fs * 0.6, th["acc"], None, 1.2)
        pen(Path().M(split + w * 0.07, ly).L(x + w * 0.95, ly), stroke=th["line"], width=lw * 1.4)
    pen(Path().M(split, yy - fs).L(split, y + h * 0.95), stroke=th["line"], width=lw)


def L_w(t, h, st=1.4):
    from . import lettering as L
    return L.measure(t, h, st)


def recipe_cards(rng, W, H, pal):
    th = rng.choice(THEMES)
    deco = rng.choice(["plain", "gingham", "leaves", "fruit"])
    doc = Doc(W, H, th["bg"])
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.05
    if W >= H:                                          # 6x4 cards: two side by side, four when they fit
        cw = (W - 3 * m) / 2
        ch = cw / 1.5
        rows = 2 if 2 * ch + 3 * m <= H else 1
        if rows == 1:
            ch = min(ch, H - 2 * m)
        top = (H - rows * ch - (rows - 1) * m) / 2
        for r in range(rows):
            for k in range(2):
                _recipe(pen, rng, m + k * (cw + m), top + r * (ch + m), cw, ch, th, s, deco)
        what = "Set of Four Landscape Recipe Cards" if rows == 2 else "Set of Two Landscape Recipe Cards"
    else:
        cw, ch = W - 2 * m, H - 2 * m
        _recipe(pen, rng, m, m, cw, ch, th, s, deco)
        what = "Full Page Recipe Sheet"
    dw = {"plain": "Minimal", "gingham": "Gingham", "leaves": "Botanical", "fruit": "Fruit"}[deco]
    full = (f"Printable Recipe Card Template, {what} in {th['name']} {dw} Style with Ingredients, Directions, Servings and "
            f"Cooking Time, Vector Kitchen Stationery")
    shorts = [f"Printable Recipe Card Template, {dw} Style", "Recipe Card Template", "Recipe Card"]
    desc = f"{dw} recipe card template ({what.lower()}) with lines for the recipe name, servings, prep and cook time, ingredients and directions."
    return doc, {"kind": "calendar", "style": "recipe_cards", "subject": "Recipe Card", "motifs": ["recipe card"],
                 "tags": ["recipe card", "recipe", "kitchen", "cooking", "ingredients", "printable", "template", "baking", "cookbook",
                          "homemade", "food", "stationery", deco], "colors": [th["bg"], th["acc"], th["ink"]], "bg": th["bg"],
                 "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": ["recipe card", "printable", "template"],
                 "generic_key": "planner"}


DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]


def meal_prep(rng, W, H, pal):
    th = rng.choice(THEMES)
    doc = Doc(W, H, th["bg"])
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.05
    pen(rounded_rect(m, m, W - 2 * m, H - 2 * m, s * 0.01), fill=th["card"])
    pen.text("MEAL PLAN", W / 2, m + s * 0.07, s * 0.055, th["ink"], W * 0.6, 1.8)
    pen.text("WEEK OF", W / 2 - s * 0.08, m + s * 0.125, s * 0.018, th["acc"], None, 1.3)
    pen(Path().M(W / 2 - s * 0.04, m + s * 0.132).L(W / 2 + s * 0.16, m + s * 0.132), stroke=th["line"], width=s * 0.002)
    meals = ["BREAKFAST", "LUNCH", "DINNER", "SNACKS"]
    gx0 = m + s * 0.04
    gy0 = m + s * 0.17
    side = W > H * 1.05
    gx1 = (W - m - s * 0.04) * (0.74 if side else 1.0) if side else W - m - s * 0.04
    gy1 = H - m - (s * 0.04 if side else s * 0.3)
    head_w = (gx1 - gx0) * 0.16
    colw = (gx1 - gx0 - head_w) / 4
    rowh = (gy1 - gy0 - s * 0.05) / 7
    for k, ml in enumerate(meals):
        x = gx0 + head_w + k * colw
        pen(rounded_rect(x + s * 0.003, gy0, colw - s * 0.006, s * 0.04, s * 0.008), fill=th["acc"])
        pen.text(ml, x + colw / 2, gy0 + s * 0.02, s * 0.015, "#FFFFFF", colw * 0.85, 1.4)
    for r, d in enumerate(DAYS):
        y = gy0 + s * 0.05 + r * rowh
        pen(rounded_rect(gx0, y + s * 0.003, head_w - s * 0.006, rowh - s * 0.006, s * 0.006), fill=mix(th["acc"], "#FFFFFF", 0.82))
        pen.text(d[:3], gx0 + head_w / 2, y + rowh / 2, s * 0.018, th["ink"], head_w * 0.8, 1.5)
        for k in range(4):
            x = gx0 + head_w + k * colw
            pen(rounded_rect(x + s * 0.003, y + s * 0.003, colw - s * 0.006, rowh - s * 0.006, s * 0.006), stroke=th["line"], width=s * 0.0018)
    # grocery list
    if side:
        x0, y0, x1, y1 = gx1 + s * 0.03, gy0, W - m - s * 0.04, gy1
    else:
        x0, y0, x1, y1 = gx0, gy1 + s * 0.04, gx1, H - m - s * 0.04
    pen(rounded_rect(x0, y0, x1 - x0, y1 - y0, s * 0.01), fill=mix(th["acc"], "#FFFFFF", 0.88))
    pen.text("GROCERY LIST", (x0 + x1) / 2, y0 + s * 0.03, s * 0.018, th["ink"], (x1 - x0) * 0.8, 1.5)
    cols = 1 if side else 3
    cw = (x1 - x0) / cols
    rows = int((y1 - y0 - s * 0.07) / (s * 0.032))
    for c in range(cols):
        for r in range(rows):
            yy = y0 + s * 0.075 + r * s * 0.032
            xx = x0 + c * cw + s * 0.02
            pen(rect(xx, yy - s * 0.008, s * 0.014, s * 0.014), stroke=th["ink"], width=s * 0.0015)
            pen(Path().M(xx + s * 0.024, yy + s * 0.006).L(x0 + (c + 1) * cw - s * 0.02, yy + s * 0.006), stroke=th["line"], width=s * 0.0015)
    full = (f"Weekly Meal Plan Template with Grocery List, {th['name']} Printable Planner for Breakfast, Lunch, Dinner and Snacks, "
            f"Vector Meal Prep Organizer")
    shorts = ["Weekly Meal Plan with Grocery List", "Weekly Meal Plan", "Meal Plan"]
    desc = f"Weekly meal plan template in a {th['name'].lower()} theme with breakfast, lunch, dinner and snacks for each day and a grocery checklist."
    return doc, {"kind": "calendar", "style": "meal_prep", "subject": "Weekly Meal Plan", "motifs": ["meal plan", "grocery list"],
                 "tags": ["meal plan", "meal planner", "meal prep", "grocery list", "weekly planner", "printable", "kitchen", "food",
                          "menu planner", "organizer", "template", "breakfast", "dinner"], "colors": [th["bg"], th["acc"], th["ink"]],
                 "bg": th["bg"], "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["meal plan", "planner", "grocery list"], "generic_key": "planner"}


STYLES = {"recipe_cards": "Recipe cards", "meal_prep": "Weekly meal plan + grocery list"}
GENERATORS = {"recipe_cards": recipe_cards, "meal_prep": meal_prep}
