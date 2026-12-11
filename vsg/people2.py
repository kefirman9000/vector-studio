"""Raised hands for charity, volunteering and community: hand-and-arm silhouettes in many skin tones and palette
colours reaching up from the bottom edge, each with a heart (or another symbol) on the palm, over sun rays, soft
circles or a plain field. The hand outline is built from a palm, four fingers and a thumb merged into one shape."""
import math

from .core import Doc, Shape, Path, rect, polygon, circle, smooth_closed, shade, mix, luminance, contrast, star

SC = 1000.0
SKIN = ["#F1C27D", "#E0AC69", "#C68642", "#8D5524", "#5C3A21", "#FFDBAC", "#D6A27A", "#A0673C"]


# "Raised Hand in Silhouette" by dripsandcastle, openclipart.org/detail/167374, released into the public domain.
# Absolute coordinates of the original path.
HAND_D = "M-515.49 837.54 C-512.16 819.53 -511.73 800.92 -509.69 782.49 C-507.00 764.43 -505.95 745.99 -504.31 727.92 C-503.12 703.10 -498.94 677.76 -503.37 652.95 C-505.43 637.51 -510.99 622.21 -515.57 607.04 C-525.26 584.45 -528.51 558.62 -544.63 539.25 C-552.87 523.09 -565.46 509.64 -573.53 493.38 C-587.35 473.59 -556.34 462.14 -548.29 482.80 C-539.68 498.28 -528.78 512.94 -516.50 525.51 C-502.86 517.72 -523.94 500.04 -523.80 487.91 C-528.93 468.09 -536.91 447.86 -534.14 427.13 C-519.18 410.66 -505.42 434.51 -504.07 448.73 C-501.20 467.75 -490.84 484.40 -487.77 503.29 C-481.08 494.30 -490.02 475.38 -491.44 462.84 C-492.44 443.99 -491.87 424.69 -495.72 406.28 C-495.96 388.39 -468.02 388.75 -466.90 405.97 C-464.31 425.82 -459.96 445.46 -457.55 465.32 C-457.00 474.55 -456.96 503.49 -454.00 481.14 C-453.86 464.58 -450.47 448.26 -449.35 432.01 C-452.76 416.77 -436.76 390.43 -422.61 407.80 C-417.89 432.18 -420.72 457.45 -422.47 482.05 C-426.19 498.72 -422.45 516.11 -417.02 532.56 C-413.62 540.73 -403.35 555.44 -401.00 538.29 C-398.31 522.71 -392.91 508.15 -383.13 495.77 C-373.59 477.27 -340.56 487.99 -354.00 508.29 C-361.78 528.31 -371.48 548.48 -371.73 570.40 C-374.66 589.43 -391.11 602.07 -399.38 618.76 C-411.41 633.71 -418.24 652.27 -418.36 671.47 C-422.30 693.35 -419.98 716.16 -420.20 738.41 C-418.03 755.42 -417.77 772.66 -415.25 789.73 C-413.44 806.76 -407.68 823.53 -407.36 841.04 C-406.61 846.89 -418.40 842.36 -422.99 843.79 L-516.20 843.79 C-515.96 841.71 -515.73 839.62 -515.49 837.54 Z"
_HAND = None


def _hand_src():
    global _HAND
    if _HAND is None:
        from .icons import P as _parse
        _HAND = _parse(HAND_D).translate(600, -380)          # fingertips near y=16, knuckles ~130, wrist centre (142, 280), arm ends y=464
    return _HAND


def hand_path(rng, arm=3.0, mirror=False):
    """The public-domain raised hand, varied a little each time and in hand units (wrist at 0, 0, fingers up, palm
    about 1 wide): longer or shorter fingers, fingers fanned wider or closer, the thumb out further or tucked in, a
    slightly wider or narrower hand, and a forearm stretched to the given length."""
    fl = rng.uniform(0.9, 1.22)            # finger length
    sp = rng.uniform(-0.12, 0.22)          # finger spread
    tt = rng.uniform(-0.22, 0.18)          # thumb angle
    wd = rng.uniform(0.92, 1.08)           # hand width
    pl = rng.uniform(0.94, 1.06)           # palm length
    yk = 135.0                             # knuckle line
    k = (arm - 0.3) / ((464 - 280) / 140 - 0.3)

    cl = lambda v: max(0.0, min(1.0, v))                               # noqa: E731

    def warp(X, Y):
        # every change fades in smoothly, so curves stay unbroken
        wt = cl((X - 190) / 25) * cl((215 - Y) / 35)                     # how much of the thumb this point is
        up = max(0.0, yk - Y) * (1 - wt)                                 # height above the knuckles (fingers only)
        Y = Y - (fl - 1) * up
        a = sp * (X - 120) / 90 * min(1.0, up / 80)
        dx, dy = X - 125, Y - 200
        X, Y = 125 + dx * math.cos(a) - dy * math.sin(a), 200 + dx * math.sin(a) + dy * math.cos(a)
        a = tt * wt
        dx, dy = X - 195, Y - 185
        X, Y = 195 + dx * math.cos(a) - dy * math.sin(a), 185 + dx * math.sin(a) + dy * math.cos(a)
        if Y < 280:
            Y = 280 - (280 - Y) * pl
            X = 142 + (X - 142) * wd
        x, y = (X - 142) / 140, (Y - 280) / 140
        if y > 0.3:
            y = 0.3 + (y - 0.3) * k                                    # the forearm reaches the bottom edge
        return (-x if mirror else x), y
    return _hand_src().map(warp)


def _heart(cx, cy, s):
    pts = []
    for k in range(48):
        t = math.tau * k / 48
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 32, cy + y * s / 32))
    return polygon(pts)


THEMES = {
    "charity": None,
    "finance": (["dollar", "coins", "piggy", "trend", "wallet", "bank", "percent", "handcoin"], "Finance"),
    "tech": (["gear", "cloud", "bulb", "chip", "wifi", "laptop", "code", "rocket"], "Technology"),
    "security": (["shield", "lock", "key", "fingerprint", "shieldlock", "password", "eye", "vault"], "Security"),
}


def _icon(doc, layer, name, cx, cy, size, col, fill_bg=None):
    """One line icon from the icon set, centred, as strokes (knobs filled)."""
    from . import icons
    k = size / 24
    for role, p in icons.icon(name):
        p2 = p.scale(k).translate(cx - 12 * k, cy - 12 * k)
        if role == "knob":
            doc.add(layer, Shape(p2, fill=fill_bg or col, stroke=col, width=2.2 * k))
        else:
            doc.add(layer, Shape(p2, stroke=col, width=2.2 * k, cap="round", join="round"))


def raised_hands(rng, W, H, pal, theme="charity"):
    bgk = rng.choice(["rays", "rays", "circles", "plain", "dots"])
    warm = rng.random() < 0.6
    if warm:
        bg = rng.choice(["#FBEBD2", "#FDF1E3", "#F9E4C8", "#FFF6E9"])
    else:
        bg = mix(pal.bg, "#FFFFFF", 0.6) if luminance(pal.bg) > 0.5 else rng.choice(["#EAF4F4", "#F3F0FA", "#FFF8F0", "#1E2A3A"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    cx0, cy0 = W / 2, H * 1.05
    if bgk == "rays":
        n = 28
        for k in range(n):
            if k % 2:
                continue
            a0, a1 = math.pi + math.pi * k / n, math.pi + math.pi * (k + 1) / n
            L = max(W, H) * 1.6
            doc.add("Background", Shape(polygon([(cx0, cy0), (cx0 + L * math.cos(a0), cy0 + L * math.sin(a0)), (cx0 + L * math.cos(a1), cy0 + L * math.sin(a1))]),
                                        fill=shade(bg, -0.05) if luminance(bg) > 0.5 else shade(bg, 0.08)))
    elif bgk == "circles":
        for k in range(8, 0, -1):
            doc.add("Background", Shape(circle(cx0, cy0, s * 0.16 * k), fill=mix(bg, shade(bg, -0.12), (8 - k) / 8)))
    elif bgk == "dots":
        step = s * 0.05
        for j in range(int(H / step) + 1):
            for i in range(int(W / step) + 1):
                doc.add("Background", Shape(circle(i * step + (step / 2 if j % 2 else 0), j * step, s * 0.004), fill=shade(bg, -0.08)))
    scheme = rng.choice(["mixed", "mixed", "skin", "palette"])
    acc = [c for c in pal.colors if abs(luminance(c) - luminance(bg)) > 0.15] or ["#E07A5F", "#2A9D8F"]
    extra = ["#E9C46A", "#2A9D8F", "#E76F51", "#8D5524", "#C1121F", "#F4A261", "#264653", "#E0AC69"]
    def colour():
        if scheme == "skin":
            return rng.choice(SKIN)
        if scheme == "palette":
            return rng.choice(acc)
        return rng.choice(SKIN + extra + acc)
    sym_kind = rng.choice(["heart", "heart", "heart", "none", "star", "mixed"]) if theme == "charity" else "icon"
    names = THEMES[theme][0] if theme != "charity" else []
    if theme != "charity":                       # big floating symbols above the hands, in soft discs
        for _ in range(rng.randint(3, 6)):
            x, y, r = rng.uniform(0.08, 0.92) * W, rng.uniform(0.1, 0.32) * H, s * rng.uniform(0.06, 0.095)
            c = rng.choice(acc + ["#2A9D8F", "#E76F51"])
            doc.add("Floating", Shape(circle(x, y, r), fill=mix(c, bg, 0.75)))
            _icon(doc, "Floating", rng.choice(names), x, y, r * 1.25, c)
    rows = [(0.52, 0.8, 0.45), (0.68, 0.95, 0.2), (0.84, 1.1, 0.0)]                  # (base y, size, fade toward bg)
    n_back = max(2, round(W / s * 1.9))
    for ri, (base, size, fade) in enumerate(rows):
        n = n_back - (1 if ri == 1 else 0)
        hw = s * 0.17 * size
        off = 0.25 * (ri % 2)
        xs = [W * (i + 0.5 + off + rng.uniform(-0.15, 0.15)) / n for i in range(n)]
        for x in xs:
            wy = H * rng.uniform(base - 0.06, base + 0.06) - hw * 0.8
            arm = (H - wy) / hw + 0.6                       # the arm always reaches the bottom edge
            hp = hand_path(rng, arm=arm, mirror=rng.random() < 0.5)
            tilt = rng.uniform(-0.18, 0.18)
            ca, sa = math.cos(tilt), math.sin(tilt)
            col = colour()
            if fade:
                col = mix(col, bg, fade)
            T = lambda p: (x + (p[0] * ca - p[1] * sa) * hw, wy + (p[0] * sa + p[1] * ca) * hw)     # noqa: E731
            doc.add("Hands", Shape(hp.map(lambda a, b: T((a, b))), fill=col))
            k = sym_kind if sym_kind != "mixed" else rng.choice(["heart", "star", "none"])
            px, py = T((0.02, -0.52))
            symc = mix("#FFFFFF", bg, fade) if luminance(col) < 0.8 else shade(col, -0.35)
            if k == "heart":
                doc.add("Hands", Shape(_heart(px, py, hw * 0.56), fill=symc))
            elif k == "star":
                doc.add("Hands", Shape(star(px, py, hw * 0.3, hw * 0.13, 5), fill=symc))
            elif k == "icon":
                doc.add("Hands", Shape(circle(px, py, hw * 0.36), fill=symc))
                _icon(doc, "Hands", rng.choice(names), px, py, hw * 0.5, col, symc)
    if theme != "charity":
        tw = THEMES[theme][1]
        tags = {"finance": ["finance", "money", "investment", "crowdfunding", "savings", "banking", "economy", "donation", "fundraising"],
                "tech": ["technology", "innovation", "teamwork", "community", "ideas", "startup", "digital", "cloud", "it support"],
                "security": ["cyber security", "data protection", "privacy", "safety", "trust", "insurance", "teamwork", "community"]}[theme]
        subject = f"Raised Hands with {tw} Icons"
        return doc, {"kind": "background", "style": f"hands_{theme}", "subject": subject,
                     "motifs": ["raised hands", f"{tw.lower()} icons", "diversity", "teamwork", "community"],
                     "tags": tags + ["unity", "together", "diverse", "people", "support"], "colors": [bg] + acc[:2], "bg": bg,
                     "size_class": "large_digital", "tech": theme != "finance"}
    what = {"heart": "with Hearts", "star": "with Stars", "none": "", "mixed": "with Hearts and Stars"}[sym_kind]
    subject = f"Raised Hands {what}".strip()
    return doc, {"kind": "background", "style": "raised_hands", "subject": subject,
                 "motifs": ["raised hands", "hearts" if "Heart" in what else "hands up", "diversity", "community", "volunteers"],
                 "tags": ["charity", "volunteer", "donation", "help", "unity", "togetherness", "kindness", "support", "teamwork",
                          "fundraising", "nonprofit", "giving", "diverse", "multicultural", "love"],
                 "colors": [bg] + acc[:2], "bg": bg, "size_class": "large_digital", "adobe_category": 13,
                 "ss_categories": ["People", "Holidays"]}


STYLES = {"raised_hands": "Raised hands with hearts (charity, volunteers)"}
GENERATORS = {"raised_hands": raised_hands}
THEMED = {t: (lambda rng, W, H, pal, t=t: raised_hands(rng, W, H, pal, t)) for t in ("finance", "tech", "security")}
