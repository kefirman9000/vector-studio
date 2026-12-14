"""Tax and accounting scenes: tax day calendar, tax refund check, audit with magnifier, tax balance scale, payslip,
stamped invoice, property tax, taxes folder with receipts, and a top-down accountant's desk.

Each scene draws into one layer in painting order, so nothing drawn later can end up underneath."""
import math

from .core import Doc, Shape, rect, rounded_rect, circle, ellipse, polygon, shade, mix, contrast, luminance
from .params import var
from . import lettering as L
from .finance import _colors
from .finance4 import _info, _box, _percent, GREEN, RED

INK = "#37474F"
PAPER = "#FFFFFF"


class Pen:
    """Adds shapes to one layer, so painting order is exactly call order."""

    def __init__(self, doc):
        self.doc = doc

    def __call__(self, path, fill=None, stroke=None, width=0, cap="round", join="round"):
        self.doc.add("Scene", Shape(path, fill=fill, stroke=stroke, width=width, cap=cap, join=join))

    def text(self, s, cx, cy, h, col, maxw=None, stroke=1.5, angle=0.0):
        shapes, w, _ = L.text(s, cx, cy, h, maxw, col, stroke)
        ca, sa = math.cos(angle), math.sin(angle)
        for sh in shapes:
            if angle:
                path = sh.path.map(lambda x, y: (cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca))
                sh = Shape(path, sh.fill, sh.stroke, sh.width, sh.cap, sh.join, sh.evenodd)
            self.doc.add("Scene", sh)
        return w

    def shadow(self, path_fn, off, bg):
        self(path_fn(off), fill=mix(bg, "#000000", 0.22))


def _ink_on(c):
    return "#FFFFFF" if contrast("#FFFFFF", c) > 2 else INK


def _acc(c):
    return c if contrast(c, PAPER) > 2.2 else shade(c, -0.4)


def _lines(pen, x, y, w, n, step, col, rng, h=None):
    h = h or step * 0.28
    for k in range(n):
        pen(rect(x, y + k * step, w * rng.uniform(0.45, 1.0), h), fill=col)


def _coin(pen, x, y, r, sym=True):
    pen(circle(x, y + r * 0.16, r), fill="#C88A00")
    pen(circle(x, y, r), fill="#F5B700")
    pen(circle(x, y, r * 0.72), fill="#FFD54F")
    if sym:
        pen.text("$", x, y, r * 0.95, "#C88A00", None, 1.3)


def _coin_stack(pen, x, y, r, n):
    for j in range(n):
        yy = y - j * r * 0.32
        pen(ellipse(x, yy + r * 0.12, r, r * 0.38), fill="#C88A00")
        pen(ellipse(x, yy, r, r * 0.38), fill="#F5B700")


def _doc_sheet(pen, x, y, w, h, title, acc, rng, bg, lines=7):
    pen(rounded_rect(x + w * 0.04, y + w * 0.05, w, h, w * 0.04), fill=mix(bg, "#000000", 0.2))
    pen(rounded_rect(x, y, w, h, w * 0.04), fill=PAPER)
    if title:
        pen.text(title, x + w / 2, y + h * 0.1, h * 0.065, _acc(acc), w * 0.8, 1.7)
    _lines(pen, x + w * 0.12, y + h * 0.22, w * 0.76, lines, h * 0.085, mix(INK, PAPER, 0.62), rng)


def _calculator(pen, x, y, w, acc, num, bg):
    h = w * 1.5
    pen(rounded_rect(x + w * 0.04, y + w * 0.05, w, h, w * 0.1), fill=mix(bg, "#000000", 0.22))
    pen(rounded_rect(x, y, w, h, w * 0.1), fill="#37474F")
    pen(rounded_rect(x + w * 0.1, y + w * 0.1, w * 0.8, w * 0.3, w * 0.04), fill="#C8E6C9")
    pen.text(num, x + w * 0.5, y + w * 0.25, w * 0.13, "#2E7D32", w * 0.7, 1.4)
    for k in range(16):
        bx, by = x + w * 0.1 + (k % 4) * w * 0.205, y + w * 0.5 + (k // 4) * w * 0.235
        pen(rounded_rect(bx, by, w * 0.165, w * 0.185, w * 0.03), fill=acc if k % 4 == 3 else "#ECEFF1")


# ====================================================================== scenes
def tax_day(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.25)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    cw, ch = u * 48, u * 56
    x0, y0 = cx - cw / 2 - u * 10, cy - ch / 2
    head = _acc(c1)
    pen(rounded_rect(x0 + u * 1.5, y0 + u * 2, cw, ch, u * 4), fill=mix(bg, "#000000", 0.22))
    pen(rounded_rect(x0, y0, cw, ch, u * 4), fill=PAPER)
    pen(rounded_rect(x0, y0, cw, ch * 0.26, u * 4), fill=head)
    pen(rect(x0, y0 + ch * 0.16, cw, ch * 0.1), fill=head)
    for k in (0.28, 0.72):                       # binder rings
        pen(rounded_rect(x0 + cw * k - u * 1.2, y0 - u * 4, u * 2.4, u * 8, u * 1.2), fill="#90A4AE")
    month, day = rng.choice([("APRIL", "15"), ("TAX DAY", "15"), ("DEADLINE", "15"), ("APRIL", "18"), ("JANUARY", "31")])
    pen.text(month, x0 + cw / 2, y0 + ch * 0.14, ch * 0.08, _ink_on(head), cw * 0.8, 1.7)
    pen.text(day, x0 + cw / 2, y0 + ch * 0.57, ch * 0.22, INK, cw * 0.5, 2.0)
    ring = [(x0 + cw / 2 + cw * 0.38 * math.cos(a), y0 + ch * 0.57 + ch * 0.21 * math.sin(a)) for a in [math.radians(-70 + i * 11) for i in range(31)]]
    pen(polygon(ring, closed=False), stroke=RED, width=u * 1.6)
    pen.text("TAX DAY" if month != "TAX DAY" else "DEADLINE", x0 + cw / 2, y0 + ch * 0.9, ch * 0.05, RED, cw * 0.7, 1.6)
    # alarm clock
    r = u * 14
    kx, ky = x0 + cw + u * 18, cy + u * 10
    cc = c2 if contrast(c2, bg) > 1.3 else shade(c1, 0.2)
    for side in (-1, 1):
        pen(circle(kx + side * r * 0.65, ky - r * 0.85, r * 0.32), fill=shade(cc, -0.2))
        pen(polygon([(kx + side * r * 0.6, ky + r * 0.8), (kx + side * r * 0.85, ky + r * 1.2)], closed=False), stroke=shade(cc, -0.3), width=u * 1.4)
    pen(circle(kx, ky + u * 0.8, r), fill=shade(cc, -0.25))
    pen(circle(kx, ky, r), fill=cc)
    pen(circle(kx, ky, r * 0.8), fill=PAPER)
    for k in range(12):
        a = math.radians(k * 30)
        pen(circle(kx + r * 0.66 * math.cos(a), ky + r * 0.66 * math.sin(a), r * 0.04), fill=INK)
    pen(polygon([(kx, ky), (kx, ky - r * 0.55)], closed=False), stroke=INK, width=u * 1.1)
    pen(polygon([(kx, ky), (kx + r * 0.42, ky + r * 0.1)], closed=False), stroke=INK, width=u * 1.1)
    pen(circle(kx, ky, r * 0.07), fill=RED)
    for k in range(3):                           # ringing marks
        a = math.radians(-120 + k * 30)
        pen(polygon([(kx + r * 1.25 * math.cos(a), ky + r * 1.25 * math.sin(a)), (kx + r * 1.5 * math.cos(a), ky + r * 1.5 * math.sin(a))], closed=False),
            stroke=cc, width=u * 1.0)
    _coin(pen, x0 - u * 4, y0 + ch - u * 2, u * 5)
    return doc, _info("tax_day", "Tax Day Deadline Calendar with Alarm Clock", ["calendar page", "alarm clock", "circled date", "deadline"],
                      ["tax day", "tax deadline", "tax season", "filing deadline", "reminder", "due date", "taxes", "accounting"], [head, cc], bg)


def tax_refund(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.3)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    # envelope behind
    ew, eh = u * 50, u * 32
    ex, ey = cx - ew / 2 + u * 6, cy - eh / 2 + u * 10
    env = mix(_acc(c1), PAPER, 0.75)
    pen(rounded_rect(ex + u * 1.4, ey + u * 1.8, ew, eh, u * 2), fill=mix(bg, "#000000", 0.22))
    pen(rounded_rect(ex, ey, ew, eh, u * 2), fill=env)
    # check sliding out
    kw, kh = u * 58, u * 26
    kx, ky = cx - kw / 2 - u * 4, ey - kh * 0.55
    ang = -0.08
    corners = [(0, 0), (kw, 0), (kw, kh), (0, kh)]
    T = lambda x, y: (kx + x * math.cos(ang) - y * math.sin(ang), ky + x * math.sin(ang) + y * math.cos(ang))
    pen(polygon([T(x + u, y + u * 1.4) for x, y in corners]), fill=mix(bg, "#000000", 0.18))
    pen(polygon([T(x, y) for x, y in corners]), fill="#E8F5E9")
    pen(polygon([T(0, 0), T(kw, 0), T(kw, kh * 0.18), T(0, kh * 0.18)]), fill="#A5D6A7")
    lab = rng.choice(["TAX REFUND", "REFUND", "PAY TO THE ORDER OF"])
    tx, ty = T(kw * 0.34, kh * 0.36)
    pen.text(lab, tx, ty, kh * 0.08, "#2E7D32", kw * 0.55, 1.5, ang)
    amt = f"${rng.randint(300, 9999)}.{rng.randint(0, 99):02d}"
    bx0, by0 = T(kw * 0.66, kh * 0.28)
    pen(polygon([T(kw * 0.62, kh * 0.26), T(kw * 0.94, kh * 0.26), T(kw * 0.94, kh * 0.48), T(kw * 0.62, kh * 0.48)]), fill=PAPER)
    ax_, ay_ = T(kw * 0.78, kh * 0.37)
    pen.text(amt, ax_, ay_, kh * 0.09, INK, kw * 0.26, 1.4, ang)
    for k, ww in enumerate((0.55, 0.35)):
        pen(polygon([T(kw * 0.08, kh * (0.62 + k * 0.14)), T(kw * (0.08 + ww), kh * (0.62 + k * 0.14)),
                     T(kw * (0.08 + ww), kh * (0.66 + k * 0.14)), T(kw * 0.08, kh * (0.66 + k * 0.14))]), fill="#81C784")
    sx, sy = T(kw * 0.8, kh * 0.78)
    sig = [(sx - u * 7 + i * u * 0.7, sy + math.sin(i * 0.9) * u * 1.2) for i in range(21)]
    pen(polygon(sig, closed=False), stroke=INK, width=u * 0.5)
    # envelope front flap over the check
    pen(polygon([(ex, ey + eh * 0.25), (ex + ew / 2, ey + eh * 0.72), (ex + ew, ey + eh * 0.25), (ex + ew, ey + eh), (ex, ey + eh)]),
        fill=shade(env, -0.06))
    pen(polygon([(ex, ey + eh), (ex + ew / 2, ey + eh * 0.55), (ex + ew, ey + eh)]), fill=shade(env, -0.12))
    # a green "money back" arrow
    r = u * 16
    ox, oy = kx + kw + u * 14, ky - u * 4          # clear of the check
    arc = [(ox + r * math.cos(math.radians(a)), oy + r * math.sin(math.radians(a))) for a in range(200, 381, 6)]
    pen(polygon(arc, closed=False), stroke=GREEN, width=u * 3, cap="round")
    hx, hy = arc[0]
    pen(polygon([(hx - u * 4, hy - u * 1), (hx + u * 4, hy - u * 1), (hx, hy + u * 6)]), fill=GREEN)
    _coin(pen, ox, oy, u * 7)
    return doc, _info("tax_refund", "Tax Refund Check in an Envelope", ["refund check", "envelope", "green arrow", "dollar coin"],
                      ["tax refund", "tax return", "money back", "rebate", "reimbursement", "tax season", "payment", "income tax"], [env, GREEN], bg)


def audit(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.25)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    for k in (2, 1):
        _doc_sheet(pen, cx - u * 30 + k * u * 4, cy - u * 36 + k * u * 2, u * 46, u * 66, None, c1, rng, bg)
    x0, y0, w, h = cx - u * 30, cy - u * 36, u * 46, u * 66
    _doc_sheet(pen, x0, y0, w, h, rng.choice(["TAX AUDIT", "AUDIT", "TAX RETURN", "FORM 1040"]), c1, rng, bg, 0)
    for k in range(8):                           # rows with ticks and one problem
        yy = y0 + h * 0.22 + k * h * 0.085
        pen(rect(x0 + w * 0.22, yy, w * rng.uniform(0.3, 0.6), h * 0.022), fill=mix(INK, PAPER, 0.62))
        if k == 5:
            pen(circle(x0 + w * 0.12, yy + h * 0.011, h * 0.022), fill=RED)
            pen(polygon([(x0 + w * 0.1, yy), (x0 + w * 0.14, yy + h * 0.022)], closed=False), stroke=PAPER, width=u * 0.5)
            pen(polygon([(x0 + w * 0.14, yy), (x0 + w * 0.1, yy + h * 0.022)], closed=False), stroke=PAPER, width=u * 0.5)
        else:
            pen(polygon([(x0 + w * 0.09, yy + h * 0.01), (x0 + w * 0.115, yy + h * 0.025), (x0 + w * 0.15, yy - h * 0.005)], closed=False),
                stroke=GREEN, width=u * 0.9)
    # magnifying glass over the problem row
    mx, my, r = x0 + w * 0.62, y0 + h * 0.66, u * 15
    hc = rng.choice(["#37474F", "#5D4037", shade(c1, -0.3)])
    hx, hy = mx + r * 0.75, my + r * 0.75
    pen(polygon([(hx, hy), (hx + r * 1.15, hy + r * 1.15)], closed=False), stroke=hc, width=u * 4.2, cap="round")
    pen(circle(mx, my, r * 1.12), fill=hc)
    pen(circle(mx, my, r), fill=mix("#E1F5FE", PAPER, 0.3))
    pen(rect(mx - r * 0.7, my - r * 0.06, r * 1.4, r * 0.12), fill=mix(INK, PAPER, 0.4))
    pen(circle(mx - r * 0.45, my, r * 0.22), fill=RED)
    pen(polygon([(mx - r * 0.85, my - r * 0.5), (mx - r * 0.5, my - r * 0.85)], closed=False), stroke=PAPER, width=u * 1.2)
    return doc, _info("audit", "Tax Audit Form under a Magnifying Glass", ["tax form", "magnifying glass", "check marks", "red error mark"],
                      ["tax audit", "inspection", "review", "accounting", "compliance", "bookkeeping", "tax return", "error"], [c1, hc], bg)


def tax_scale(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.3)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    metal = rng.choice(["#B0BEC5", "#D4A017", "#90A4AE"])
    dark = shade(metal, -0.3)
    tilt = rng.uniform(-0.18, 0.18)
    top = cy - u * 30
    pen(polygon([(cx - u * 14, cy + u * 38), (cx + u * 14, cy + u * 38), (cx + u * 9, cy + u * 33), (cx - u * 9, cy + u * 33)]), fill=dark)
    pen(rect(cx - u * 1.6, top, u * 3.2, u * 71), fill=metal)
    arm = u * 34
    lx, ly = cx - arm * math.cos(tilt), top + arm * math.sin(tilt)      # the arm tips: one pan up, the other down
    rx, ry = cx + arm * math.cos(tilt), top - arm * math.sin(tilt)
    pen(polygon([(lx, ly), (rx, ry)], closed=False), stroke=metal, width=u * 2.4)
    pen(circle(cx, top, u * 3.4), fill=dark)
    for px, py, side in ((lx, ly, -1), (rx, ry, 1)):
        pw, pd = u * 26, u * 22
        for k in (-1, 1):
            pen(polygon([(px, py), (px + k * pw / 2, py + pd)], closed=False), stroke=dark, width=u * 0.6)
        pen(ellipse(px, py + pd + u * 1.2, pw / 2, u * 3), fill=dark)
        pen(ellipse(px, py + pd, pw / 2, u * 3), fill=metal)
        if side < 0:                             # coins on one pan
            for j, (dx, n) in enumerate(((-7, 4), (0, 6), (7, 3))):
                _coin_stack(pen, px + u * dx, py + pd - u * 1.5, u * 4, n)
        else:                                    # tax papers on the other
            for j in range(3):          # a stack of tax papers, the front one last
                pen(rounded_rect(px - u * 8 + j * u * 0.6, py + pd - u * 16 + j * u * 0.6, u * 16, u * 15, u * 0.8),
                    fill=mix(PAPER, "#000000", 0.08 * (2 - j)))
            pen.text("TAX", px, py + pd - u * 9, u * 3.6, _acc(c1), u * 11, 1.7)
            _percent(doc, "Scene", px, py + pd - u * 4.2, u * 3.2, _acc(c1))
    return doc, _info("tax_scale", "Balance Scale Weighing Money Against Taxes", ["balance scale", "coin stacks", "tax papers", "percent sign"],
                      ["tax burden", "tax balance", "income vs tax", "fairness", "finance", "budget", "taxation", "economy"], [metal, c1], bg)


def payslip(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.25)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    w, h = u * 50, u * 70
    x0, y0 = cx - w / 2 - u * 12, cy - h / 2
    acc = _acc(c1)
    pen(rounded_rect(x0 + u * 1.5, y0 + u * 2, w, h, u * 2), fill=mix(bg, "#000000", 0.22))
    pen(rounded_rect(x0, y0, w, h, u * 2), fill=PAPER)
    pen(rounded_rect(x0, y0, w, h * 0.13, u * 2), fill=acc)
    pen(rect(x0, y0 + h * 0.08, w, h * 0.05), fill=acc)
    head = rng.choice(["PAYSLIP", "PAY STUB", "SALARY"])
    pen.text(head, x0 + w / 2, y0 + h * 0.065, h * 0.05, _ink_on(acc), w * 0.8, 1.7)
    gross = rng.randint(3000, 9000)
    tax = int(gross * rng.uniform(0.15, 0.3))
    other = int(gross * rng.uniform(0.03, 0.08))
    rows = [("GROSS PAY", gross, INK), ("INCOME TAX", -tax, RED), ("SOCIAL", -other, RED), ("NET PAY", gross - tax - other, "#2E7D32")]
    for k, (lab, val, col) in enumerate(rows):
        yy = y0 + h * (0.22 + k * 0.1)
        if k == 3:
            pen(rect(x0 + w * 0.06, yy - h * 0.045, w * 0.88, h * 0.004), fill=mix(INK, PAPER, 0.5))
        lw = L.width(lab, 1.5) * h * 0.028 / 6
        pen.text(lab, x0 + w * 0.08 + lw / 2, yy, h * 0.028, INK, w * 0.5, 1.5)
        s = ("-" if val < 0 else "") + f"${abs(val)}.00"
        sw = L.width(s, 1.5) * h * 0.03 / 6
        pen.text(s, x0 + w * 0.92 - sw / 2, yy, h * 0.03, col, w * 0.4, 1.5)
    # gross vs net bars
    by = y0 + h * 0.72
    bars = [(gross, mix(acc, PAPER, 0.35)), (tax, RED), (gross - tax - other, GREEN)]
    for k, (v, col) in enumerate(bars):
        bh = h * 0.2 * v / gross
        pen(rect(x0 + w * (0.18 + k * 0.24), by + h * 0.2 - bh, w * 0.16, bh), fill=col)
    pen(rect(x0 + w * 0.12, by + h * 0.2, w * 0.76, h * 0.004), fill=INK)
    # pie of where the pay goes
    pr = u * 13
    px, py = x0 + w + u * 20, cy - u * 6
    pen(circle(px + u, py + u * 1.4, pr), fill=mix(bg, "#000000", 0.22))
    a0 = -math.pi / 2
    for v, col in ((gross - tax - other, GREEN), (tax, RED), (other, mix(acc, PAPER, 0.3))):
        a1 = a0 + 2 * math.pi * v / gross
        pts = [(px, py)] + [(px + pr * math.cos(a0 + (a1 - a0) * i / 24), py + pr * math.sin(a0 + (a1 - a0) * i / 24)) for i in range(25)]
        pen(polygon(pts), fill=col)
        a0 = a1
    pen(circle(px, py, pr * 0.5), fill=PAPER)
    _percent(doc, "Scene", px, py, pr * 0.45, INK)
    _coin(pen, px - u * 4, py + pr + u * 10, u * 5)
    _coin(pen, px + u * 7, py + pr + u * 12, u * 4)
    return doc, _info("payslip", {"PAYSLIP": "Payslip", "PAY STUB": "Pay Stub", "SALARY": "Salary Slip"}[head] + " with Gross Pay, Income Tax and Net Pay", ["pay stub", "salary breakdown", "bar chart", "pie chart"],
                      ["payroll", "salary", "income tax", "wages", "net pay", "deductions", "employment", "paycheck"], [acc, GREEN], bg)


def stamped_invoice(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.25)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    w, h = u * 56, u * 74
    x0, y0 = cx - w / 2, cy - h / 2
    acc = _acc(c1)
    _doc_sheet(pen, x0, y0, w, h, rng.choice(["INVOICE", "BILL", "TAX INVOICE"]), acc, rng, bg, 0)
    pen(rect(x0 + w * 0.08, y0 + h * 0.19, w * 0.84, h * 0.05), fill=mix(acc, PAPER, 0.8))
    for k in range(6):
        yy = y0 + h * (0.28 + k * 0.07)
        pen(rect(x0 + w * 0.08, yy, w * rng.uniform(0.25, 0.45), h * 0.018), fill=mix(INK, PAPER, 0.62))
        pen(rect(x0 + w * 0.74, yy, w * 0.18, h * 0.018), fill=mix(INK, PAPER, 0.62))
    tot = f"${rng.randint(200, 9999)}.00"
    tw = L.width("TOTAL", 1.6) * h * 0.03 / 6
    pen.text("TOTAL", x0 + w * 0.08 + tw / 2, y0 + h * 0.75, h * 0.03, INK, None, 1.6)
    sw = L.width(tot, 1.6) * h * 0.034 / 6
    pen.text(tot, x0 + w * 0.92 - sw / 2, y0 + h * 0.75, h * 0.034, acc, None, 1.6)
    word, col = rng.choice([("PAID", "#2E7D32"), ("OVERDUE", "#C62828"), ("APPROVED", "#1565C0"), ("TAX PAID", "#2E7D32"), ("PAST DUE", "#C62828")])
    ang = rng.uniform(-0.38, -0.18)
    scx, scy = x0 + w * 0.56, y0 + h * 0.5
    sw2, sh2 = w * 0.72, h * 0.14
    ca, sa = math.cos(ang), math.sin(ang)
    R = lambda x, y: (scx + x * ca - y * sa, scy + x * sa + y * ca)
    for inset, wd in ((0, u * 1.6), (u * 2.2, u * 0.7)):
        box = [R(-sw2 / 2 + inset, -sh2 / 2 + inset), R(sw2 / 2 - inset, -sh2 / 2 + inset), R(sw2 / 2 - inset, sh2 / 2 - inset), R(-sw2 / 2 + inset, sh2 / 2 - inset)]
        pen(polygon(box), stroke=col, width=wd, join="miter")
    pen.text(word, scx, scy, sh2 * 0.5, col, sw2 * 0.85, 2.0, ang)
    return doc, _info("stamped_invoice", f"Invoice with {word.title()} Stamp", ["invoice", f"{word.lower()} stamp", "total amount"],
                      ["invoice", "billing", "payment", "accounts payable", "bookkeeping", "small business", "bill", word.lower()], [acc, col], bg)


def property_tax(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.2)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    # house
    hw, hh = u * 40, u * 28
    hx, hy = cx - u * 34, cy - u * 2
    wall = rng.choice(["#FFF3E0", "#F5F5F5", mix(c2, PAPER, 0.7)])
    roof = _acc(c1)
    pen(rect(hx + u * 1.5, hy + u * 2, hw, hh), fill=mix(bg, "#000000", 0.22))
    pen(rect(hx, hy, hw, hh), fill=wall)
    pen(polygon([(hx - u * 4, hy + u * 1), (hx + hw / 2, hy - u * 20), (hx + hw + u * 4, hy + u * 1)]), fill=roof)
    pen(rect(hx + hw * 0.72, hy - u * 16, u * 5, u * 10), fill=shade(roof, -0.25))
    pen(rect(hx + hw * 0.42, hy + hh * 0.38, hw * 0.18, hh * 0.62), fill=shade(roof, -0.3))
    for wx in (0.12, 0.7):
        pen(rect(hx + hw * wx, hy + hh * 0.25, hw * 0.18, hh * 0.3), fill="#B3E5FC")
    # tax bill and calculator
    _doc_sheet(pen, cx + u * 6, cy - u * 30, u * 30, u * 42, "PROPERTY TAX", c1, rng, bg, 6)
    _calculator(pen, cx + u * 26, cy + u * 4, u * 18, _acc(c2) if contrast(c2, PAPER) > 1.5 else RED, str(rng.randint(1000, 9999)), bg)
    _coin_stack(pen, hx + hw + u * 10, hy + hh + u * 2, u * 4.5, rng.randint(4, 7))
    _coin(pen, hx - u * 4, hy + hh + u * 4, u * 4.5)
    return doc, _info("property_tax", "Property Tax Bill with House and Calculator", ["house", "property tax bill", "calculator", "coins"],
                      ["property tax", "real estate", "home ownership", "mortgage", "housing costs", "tax bill", "homeowner", "taxes"], [roof, wall], bg)


def tax_folder(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.25)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    fc = rng.choice([_acc(c1), "#F4B942", "#7E9CD8", "#E57373"])
    fw, fh = u * 66, u * 46
    x0, y0 = cx - fw / 2, cy - fh / 2 + u * 8
    pen(polygon([(x0, y0 - u * 4), (x0 + fw * 0.35, y0 - u * 4), (x0 + fw * 0.4, y0), (x0 + fw, y0), (x0 + fw, y0 + fh), (x0, y0 + fh)]),
        fill=shade(fc, -0.2))
    for k in range(4):                           # receipts and papers sticking out
        px = x0 + u * 6 + k * u * 14
        ph = u * rng.uniform(18, 28)
        pen(rect(px, y0 - ph + u * 8, u * 12, ph), fill=PAPER if k % 2 == 0 else "#FFF8E1")
        _lines(pen, px + u * 2, y0 - ph + u * 11, u * 8, 3, u * 2.6, mix(INK, PAPER, 0.6), rng)
    pen(polygon([(x0, y0 + u * 6), (x0 + fw, y0 + u * 6), (x0 + fw, y0 + fh), (x0, y0 + fh)]), fill=fc)
    lab_w = fw * 0.5
    pen(rounded_rect(x0 + fw / 2 - lab_w / 2, y0 + fh * 0.4, lab_w, fh * 0.26, u * 1.5), fill=PAPER)
    year = rng.choice(["TAXES", "TAXES 2026", "TAX 2026", "RECEIPTS"])
    pen.text(year, x0 + fw / 2, y0 + fh * 0.53, fh * 0.09, INK, lab_w * 0.85, 1.7)
    # paper clip
    clip = [(x0 + fw * 0.85, y0 + u * 14), (x0 + fw * 0.85, y0 - u * 6), (x0 + fw * 0.85 + u * 4, y0 - u * 6), (x0 + fw * 0.85 + u * 4, y0 + u * 10),
            (x0 + fw * 0.85 + u * 1.6, y0 + u * 10), (x0 + fw * 0.85 + u * 1.6, y0 - u * 2)]
    pen(polygon(clip, closed=False), stroke="#90A4AE", width=u * 0.9, join="round")
    _coin(pen, x0 + fw + u * 6, y0 + fh - u * 2, u * 5)
    return doc, _info("tax_folder", "Taxes Folder Full of Receipts and Documents", ["file folder", "receipts", "documents", "paper clip"],
                      ["tax preparation", "record keeping", "paperwork", "organizing receipts", "accounting", "tax season", "filing", "documents"], [fc, PAPER], bg)


def desk_flatlay(rng, W, H, pal):
    bg = rng.choice(["#E8E2D6", "#D7CCC8", "#CFD8DC", mix(pal.bg, "#D7CCC8", 0.5)])
    _, c1, c2 = _colors(rng, pal, 0.0)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    u = min(W, H) / 100 * 1.04
    cx, cy = W / 2, H / 2
    sh = mix(bg, "#000000", 0.18)
    # laptop seen from above
    lw_, lh_ = u * 52, u * 34
    lx, ly = cx - lw_ * 0.85, cy - lh_ * 0.9
    pen(rounded_rect(lx + u, ly + u * 1.4, lw_, lh_, u * 2), fill=sh)
    pen(rounded_rect(lx, ly, lw_, lh_, u * 2), fill="#B0BEC5")
    for r_ in range(4):
        for c_ in range(12):
            pen(rounded_rect(lx + u * 3 + c_ * u * 3.9, ly + u * 3 + r_ * u * 3.8, u * 3.2, u * 3.1, u * 0.5), fill="#78909C")
    pen(rounded_rect(lx + lw_ * 0.36, ly + lh_ * 0.62, lw_ * 0.28, lh_ * 0.3, u), fill="#90A4AE")
    # tax form with chart
    dx, dy = cx + u * 8, cy - u * 40
    _doc_sheet(pen, dx, dy, u * 34, u * 46, rng.choice(["TAX", "TAX RETURN", "REPORT"]), c1, rng, bg, 3)
    for k, hgt in enumerate((0.3, 0.55, 0.42, 0.75)):
        pen(rect(dx + u * (6 + k * 6), dy + u * 42 - u * 14 * hgt, u * 4, u * 14 * hgt), fill=_acc(c1) if k == 3 else mix(_acc(c1), PAPER, 0.5))
    # calculator, coffee, pen, glasses, plant, coins
    _calculator(pen, cx + u * 48, cy - u * 6, u * 18, _acc(c2) if contrast(c2, PAPER) > 1.5 else RED, str(rng.randint(100, 9999)), bg)
    mx, my = cx - u * 52, cy + u * 26
    pen(circle(mx + u, my + u * 1.4, u * 8), fill=sh)
    pen(circle(mx, my, u * 8), fill=PAPER)
    pen(circle(mx, my, u * 6), fill="#6D4C41")
    pen(circle(mx - u * 1.5, my - u * 1.5, u * 1.6), fill="#A1887F")
    px, py = cx - u * 8, cy + u * 30
    pen(polygon([(px, py), (px + u * 34, py - u * 8), (px + u * 34.5, py - u * 6), (px + u * 0.5, py + u * 2)]), fill=_acc(c1))
    pen(polygon([(px, py), (px + u * 0.5, py + u * 2), (px - u * 3, py + u * 1.8)]), fill=INK)
    gx, gy = cx + u * 30, cy + u * 30
    for k in (-1, 1):
        pen(circle(gx + k * u * 6, gy, u * 4.6), stroke=INK, width=u * 0.9)
    pen(polygon([(gx - u * 1.5, gy - u * 0.5), (gx + u * 1.5, gy - u * 0.5)], closed=False), stroke=INK, width=u * 0.9)
    for k in range(5):
        a = math.radians(k * 72 + 20)
        pen(ellipse(W - u * 14 + math.cos(a) * u * 5, u * 14 + math.sin(a) * u * 5, u * 6, u * 2.6), fill="#43A047" if k % 2 else "#66BB6A")
    for k in range(max(2, int(4 * var(1)))):         # coins with room between them
        _coin(pen, cx - u * 44 + k * u * 9.5, min(cy + u * 42, H - u * 6) - (k % 2) * u * 2.5, u * 3.5)
    return doc, _info("desk_flatlay", "Accountant Desk Top View with Laptop, Tax Return and Calculator",
                      ["laptop", "tax return", "calculator", "coffee cup", "pen", "glasses", "coins"],
                      ["accountant", "tax preparation", "office desk", "flat lay", "workspace", "bookkeeping", "finance", "top view"], [c1, bg], bg)


STYLES = {"tax_day": "Tax day calendar and clock", "tax_refund": "Tax refund check", "audit": "Tax audit with magnifier",
          "tax_scale": "Tax balance scale", "payslip": "Payslip / salary breakdown", "stamped_invoice": "Stamped invoice (paid, overdue)",
          "property_tax": "Property tax", "tax_folder": "Taxes folder with receipts", "desk_flatlay": "Accountant desk (top view)"}
GENERATORS = {"tax_day": tax_day, "tax_refund": tax_refund, "audit": audit, "tax_scale": tax_scale, "payslip": payslip,
              "stamped_invoice": stamped_invoice, "property_tax": property_tax, "tax_folder": tax_folder, "desk_flatlay": desk_flatlay}
