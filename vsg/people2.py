"""Raised hands for charity, volunteering and community: hand-and-arm silhouettes in many skin tones and palette
colours reaching up from the bottom edge, each with a heart (or another symbol) on the palm, over sun rays, soft
circles or a plain field. The hand outline is built from a palm, four fingers and a thumb merged into one shape."""
import math

from .core import Doc, Shape, Path, rect, polygon, circle, smooth_closed, shade, mix, luminance, contrast, star

SC = 1000.0
SKIN = ["#F1C27D", "#E0AC69", "#C68642", "#8D5524", "#5C3A21", "#FFDBAC", "#D6A27A", "#A0673C"]


def _fpts(bx, by, a, L, w, wt):
    """Control points round one finger, starting at its left base and ending at its right base."""
    nx, ny = math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)        # the finger's left side (as it points away)
    ux, uy = math.cos(a), math.sin(a)
    mw = (w + wt) / 2
    pts = [(bx + nx * w, by + ny * w),
           (bx + ux * L * 0.5 + nx * mw, by + uy * L * 0.5 + ny * mw),
           ] + [(bx + ux * (L - wt) + (nx * math.cos(t) + ux * math.sin(t)) * wt,
                 by + uy * (L - wt) + (ny * math.cos(t) + uy * math.sin(t)) * wt) for t in [math.pi * k / 6 for k in range(7)]] + [
           (bx + ux * L * 0.5 - nx * mw, by + uy * L * 0.5 - ny * mw),
           (bx - nx * w, by - ny * w)]
    return pts


def hand_outline(rng, arm=3.0, spread=None, mirror=False, open_=True):
    """Control points for one smooth hand and forearm (draw them with smooth_closed). Wrist at (0, 0), fingers up
    (negative y), in palm widths. Fingers taper and fan out on a curved knuckle line, the thumb reaches up and out,
    and the forearm widens a little toward the elbow."""
    spread = spread if spread is not None else rng.uniform(0.1, 0.2)
    pts = [(-0.46, arm), (-0.4, 0.35), (-0.38, 0.05)]
    # thumb: its outer side first, round the tip, back down its inner side into the crotch
    ta = -math.pi / 2 - rng.uniform(0.75, 1.0)
    tb = (-0.5, -0.3)
    th = _fpts(tb[0] + 0.06, tb[1] + 0.06, ta, rng.uniform(0.58, 0.68), 0.15, 0.11)
    pts += th
    pts += [(-0.47, -0.6)]                                                           # palm edge between thumb and index
    xs = [-0.31, -0.1, 0.11, 0.31]
    ys = [-0.86, -0.92, -0.89, -0.79]
    lens = [0.74, 0.84, 0.78, 0.6]
    ws = [(0.11, 0.09), (0.112, 0.092), (0.108, 0.088), (0.095, 0.078)]
    for i in range(4):
        a = -math.pi / 2 + (i - 1.4) * spread + rng.uniform(-0.025, 0.025)
        f = _fpts(xs[i], ys[i], a, lens[i] * rng.uniform(0.96, 1.04), *ws[i])
        pts += f
        if i < 3:                                                                    # the valley between two fingers
            pts.append(((xs[i] + xs[i + 1]) / 2, (ys[i] + ys[i + 1]) / 2 + 0.02))
    pts += [(0.47, -0.6), (0.47, -0.3), (0.38, 0.05), (0.4, 0.35), (0.46, arm)]
    if mirror:
        pts = [(-x, y) for x, y in pts][::-1]
    return pts


def _heart(cx, cy, s):
    pts = []
    for k in range(48):
        t = math.tau * k / 48
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 32, cy + y * s / 32))
    return polygon(pts)


def raised_hands(rng, W, H, pal):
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
    sym_kind = rng.choice(["heart", "heart", "heart", "none", "star", "mixed"])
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
            pts = hand_outline(rng, arm=arm, mirror=rng.random() < 0.5)
            tilt = rng.uniform(-0.18, 0.18)
            ca, sa = math.cos(tilt), math.sin(tilt)
            col = colour()
            if fade:
                col = mix(col, bg, fade)
            T = lambda p: (x + (p[0] * ca - p[1] * sa) * hw, wy + (p[0] * sa + p[1] * ca) * hw)     # noqa: E731
            doc.add("Hands", Shape(smooth_closed([T(p) for p in pts], tension=0.8), fill=col))
            k = sym_kind if sym_kind != "mixed" else rng.choice(["heart", "star", "none"])
            px, py = T((0.02, -0.5))
            symc = mix("#FFFFFF", bg, fade) if luminance(col) < 0.8 else shade(col, -0.35)
            if k == "heart":
                doc.add("Hands", Shape(_heart(px, py, hw * 0.56), fill=symc))
            elif k == "star":
                doc.add("Hands", Shape(star(px, py, hw * 0.3, hw * 0.13, 5), fill=symc))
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
