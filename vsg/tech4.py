"""More tech:
- an isometric cloud data centre: a big extruded cloud linked by cables to three islands (a cluster of server
  towers with fans, a walled server room, and an operator at a desk next to stacked racks);
- a flat laptop with a code editor on its screen, on soft circles."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, shade, mix, luminance
from .iso import Scene, P, _frame, _colors
from .iso2 import _flat_stroke, _people
from .tech import _info


def _rack(sc, u, v, h, body, led, rng, fan=False):
    it = sc.box(u, v, 0, 0.7, 0.7, h, body, "Servers", top=shade(body, 0.25))
    for k in range(int(h / 0.22)):
        z = 0.12 + k * 0.22
        sc.on_left(it, v + 0.7, u + 0.08, z, u + 0.62, z + 0.14, shade(body, -0.25))
        for j in range(3):
            if rng.random() < 0.8:
                sc.on_left(it, v + 0.7, u + 0.12 + j * 0.12, z + 0.04, u + 0.18 + j * 0.12, z + 0.08, rng.choice(led))
        sc.on_right(it, u + 0.7, v + 0.08, z, v + 0.62, z + 0.14, shade(body, -0.35))
    if fan:
        x, y = P(u + 0.35, v + 0.35, h)
        it.add("Servers", Shape(ellipse(x, y, 0.25, 0.145), fill="#CFD8DC"))
        it.add("Servers", Shape(ellipse(x, y, 0.2, 0.115), fill="#546E7A"))
        for k in range(6):
            a = k * math.pi / 3
            it.add("Servers", Shape(Path().M(x, y).L(x + 0.19 * math.cos(a), y + 0.11 * math.sin(a)), stroke="#B0BEC5", width=0.03))
    return it


def cloud_datacenter(rng, W, H, pal):
    bg = "#FFFFFF" if rng.random() < 0.6 else rng.choice(["#F4F8FB", "#0F172A", "#EEF2F7"])
    doc, box = _frame(W, H, bg)
    cl = rng.choice(["#1FB5A3", "#26A69A", "#3B82F6", "#6366F1", "#0EA5E9", "#14B8A6"])
    if pal.colors and rng.random() < 0.35:
        cl = max(pal.colors, key=lambda c: abs(luminance(c) - 0.45) * -1)
    body = rng.choice(["#37474F", "#263238", "#455A64"])
    led = ["#76FF03", "#69F0AE", "#FFEA00", "#40C4FF"]
    floor = "#E6EAEE" if luminance(bg) > 0.5 else "#334155"
    sc = Scene()
    # three islands
    a = sc.box(0, 6.0, -0.15, 4.0, 4.0, 0.15, floor, "Islands")
    for k in range(5):
        sc.on_top(a, 0.001, 0, 6.0 + k * 0.8, 4.0, 6.02 + k * 0.8, shade(floor, -0.05), "Islands")
    for (u, v) in ((0.6, 6.6), (1.6, 6.4), (0.8, 7.8), (1.9, 7.6)):
        _rack(sc, u, v, rng.uniform(1.6, 2.0), body, led, rng, fan=True)
    _people(sc, rng, [(2.8, 8.4)], cols=[rng.choice(["#263238", "#5D4037", "#1E88E5"])])
    b = sc.box(5.2, 7.4, -0.15, 5.0, 4.2, 0.15, floor, "Islands")
    del a, b
    sc.box(5.4, 7.6, 0, 4.6, 0.12, 1.5, "#3A3F47", "Room", top="#6B7280")      # back wall
    sc.box(5.4, 7.6, 0, 0.12, 3.8, 1.5, "#3A3F47", "Room", top="#6B7280")      # left wall
    for k in range(5):
        _rack(sc, 6.0 + k * 0.75, 8.1, 1.4, body, led, rng)
    for k in range(5):
        _rack(sc, 6.0 + k * 0.75, 9.6, 1.4, body, led, rng)
    sc.box(5.4, 11.28, 0, 4.6, 0.12, 0.9, "#3A3F47", "Room", top="#6B7280")    # low front wall
    sc.box(9.88, 7.6, 0, 0.12, 3.8, 1.5, "#3A3F47", "Room", top="#6B7280")
    c = sc.box(8.0, 1.0, -0.15, 4.4, 3.6, 0.15, floor, "Islands")
    del c
    for i in range(3):
        for j in range(3):
            _rack(sc, 9.4 + i * 0.85, 1.3 + j * 0.85, rng.choice([1.4, 1.6, 1.8]), body, led, rng, fan=True)
    desk = sc.box(8.3, 3.2, 0.45, 0.9, 0.5, 0.06, "#ECEFF1", "Desk")
    sc.box(8.35, 3.25, 0, 0.06, 0.06, 0.45, "#90A4AE", "Desk", it=desk)
    sc.box(8.45, 3.25, 0.51, 0.06, 0.35, 0.3, "#263238", "Desk", it=desk)
    _people(sc, rng, [(8.75, 3.95)], cols=[rng.choice(["#FB8C00", "#1E88E5", "#8E24AA"])])
    # the cloud: a puffy outline in the upright plane, extruded toward the viewer
    cu, cv, cz = 4.4, 4.0, 5.3
    r = 1.0
    blobs = [(-1.6, 0.0, 0.9), (-0.7, 0.55, 1.15), (0.5, 0.9, 1.45), (1.6, 0.35, 1.05), (2.3, -0.1, 0.75)]
    outline = []
    for k in range(120):
        t = math.tau * k / 120
        best = None
        for (dx, dz, rr) in blobs:
            for s_ in (1,):
                pass
        outline.append(t)
    pts2 = []
    for k in range(90):                         # sample the union of discs plus a flat base by marching angles
        t = math.tau * k / 90
        dirx, dirz = math.cos(t), math.sin(t)
        far = 0
        for (dx, dz, rr) in blobs + [(0.2, -0.35, 0.0)]:
            pass
        lo, hi = 0.0, 5.0
        for _ in range(28):
            mid = (lo + hi) / 2
            x, z = 0.3 + dirx * mid, 0.2 + dirz * mid
            inside = any((x - dx) ** 2 + (z - dz) ** 2 <= rr * rr for dx, dz, rr in blobs) or (-1.9 <= x <= 2.5 and -0.85 <= z <= 0.1 and
                     not (x < -1.6 and z < -0.85 + (1 - math.sqrt(max(0.0, 1 - ((x + 1.6) / 0.3) ** 2))) * 0.3))
            if inside:
                lo = mid
            else:
                hi = mid
        pts2.append((0.3 + dirx * lo, 0.2 + dirz * lo))
    depth = 0.9
    ct = sc.item(cu - 3, cv - 0.2, cz - 1.5, cu + 3.5, cv + depth, cz + 2.5)
    # cables: the drop from inside the cloud is drawn first, in the cloud's own item and layer, so the cloud covers its top
    ports = [(-0.8, (2.4, 8.0)), (0.4, (7.6, 9.2)), (1.6, (9.6, 3.6))]
    for dx, _ in ports:
        _flat_stroke(ct, [(cu + dx, cv + depth * 0.5, cz), (cu + dx, cv + depth * 0.5, 2.6)], shade(cl, -0.2), 0.08, "Cloud")
    front = [P(cu + x, cv + depth, cz + z) for x, z in pts2]
    back = [P(cu + x, cv, cz + z) for x, z in pts2]
    steps = 10
    for k in range(steps + 1):
        f = k / steps
        ring = [(bx + (fx - bx) * f, by + (fy - by) * f) for (bx, by), (fx, fy) in zip(back, front)]
        ct.add("Cloud", Shape(smooth_closed(ring, tension=0.5), fill=shade(cl, -0.25 + 0.1 * f)))
    ct.add("Cloud", Shape(smooth_closed(front, tension=0.5), fill=cl))
    inner = [P(cu + 0.3 + (x - 0.3) * 0.86, cv + depth + 0.01, cz + 0.2 + (z - 0.2) * 0.86) for x, z in pts2]
    ct.add("Cloud", Shape(smooth_closed(inner, tension=0.5), stroke=mix(cl, "#FFFFFF", 0.55), width=0.08))
    # cables from the cloud's underside to each island
    for dx, (tu, tv) in ports:
        x0 = cu + dx
        cab = sc.item(min(x0, tu) - 0.1, min(cv, tv) - 0.1, 0, max(x0, tu) + 0.1, max(cv, tv) + 0.1, 2.6)
        path = [(x0, cv + depth * 0.5, 2.6), (x0, tv, 2.6), (tu, tv, 2.6), (tu, tv, 1.9)]
        _flat_stroke(cab, path, shade(cl, -0.2), 0.08, "Cables")
    sc.render(doc, box, fill=0.92)
    return doc, _info("cloud_datacenter", "Isometric Cloud Computing Data Center with Server Racks", ["cloud computing", "data center", "server racks",
                      "server room", "cables", "operator"], ["hosting", "cloud storage", "network", "infrastructure", "big data", "it", "technology",
                      "database"], [cl, body], bg)


def laptop_code(rng, W, H, pal):
    base = rng.choice(["#0A84FF", "#2563EB", "#7C3AED", "#0EA5E9", "#14B8A6", "#F97316", "#111827"])
    if pal.colors and rng.random() < 0.4:
        base = max(pal.colors, key=lambda c: -abs(luminance(c) - 0.4))
    doc = Doc(W, H, base)
    s = min(W, H)
    cx, cy = W / 2, H / 2
    for k, f in enumerate((0.88, 0.7)):
        doc.add("Background", Shape(circle(cx, cy, s * f / 2 * 1.0 if False else s * f * 0.5), fill=mix(base, "#FFFFFF", 0.12 + 0.1 * k)))
    lw_, lh = s * 0.6 * (1.3 if W > H * 1.2 else 1.0), s * 0.38 * (1.3 if W > H * 1.2 else 1.0)
    x0, y0 = cx - lw_ / 2, cy - lh * 0.6
    scr_c = rng.choice(["#1B1B1B", "#1E1E2E", "#0F172A", "#F8FAFC"])
    dark = luminance(scr_c) < 0.5
    doc.add("Laptop", Shape(rounded_rect(x0, y0, lw_, lh, s * 0.02), fill="#1F1F1F" if dark else "#CBD5E1"))
    sx0, sy0, sw, sh = x0 + lw_ * 0.03, y0 + lh * 0.04, lw_ * 0.94, lh * 0.92
    doc.add("Laptop", Shape(rect(sx0, sy0, sw, sh), fill=scr_c))
    screen = rng.choice(["code", "code", "website", "dashboard", "trading", "analytics"])
    if screen == "code":
        side = rng.random() < 0.7
        ox = sx0
        if side:
            doc.add("Laptop", Shape(rect(sx0 + sw * 0.03, sy0 + sh * 0.03, sw * 0.24, sh * 0.94), fill=shade(scr_c, 0.08 if dark else -0.05)))
        kw_cols = rng.choice([["#2D8CFF", "#FFFFFF", "#86EF5A"], ["#C084FC", "#F9A8D4", "#FDE68A"], ["#38BDF8", "#FB923C", "#A3E635"],
                              ["#2563EB", "#0F172A", "#16A34A"]])
        if not dark:
            kw_cols = [shade(c, -0.25) if luminance(c) > 0.6 else c for c in kw_cols]
        lh_ = sh / 26
        def code_block(xa, xb, rows, indent_max=5, scale=1.0):
            ind = 0
            for r in range(rows):
                y = sy0 + sh * 0.04 + r * lh_
                if y > sy0 + sh * 0.95:
                    break
                ind = max(0, min(indent_max, ind + rng.choice([-1, 0, 0, 1, 1])))
                doc.add("Code", Shape(rect(xa - (xb - xa) * 0.04, y, (xb - xa) * 0.018, lh_ * 0.5), fill=mix("#9E9E9E", scr_c, 0.3)))
                x = xa + ind * (xb - xa) * 0.045
                for _ in range(rng.randint(1, 4)):
                    w = (xb - xa) * rng.uniform(0.05, 0.25) * scale
                    if x + w > xb:
                        break
                    c = rng.choices(kw_cols, [5, 2, 1.5])[0]
                    doc.add("Code", Shape(rounded_rect(x, y, w, lh_ * 0.42, lh_ * 0.21), fill=c))
                    x += w + (xb - xa) * 0.03
        if side:
            code_block(sx0 + sw * 0.07, sx0 + sw * 0.25, 26, 3, 0.8)
            code_block(sx0 + sw * 0.33, sx0 + sw * 0.97, 25)
        else:
            code_block(sx0 + sw * 0.06, sx0 + sw * 0.96, 25)
        del ox
    elif screen == "website":
        from .tech2 import _page
        kinds = ["landing", "saas", "shop", "blog", "pricing", "portfolio"]
        c1 = rng.choice(["#2563EB", "#7C3AED", "#DB2777", "#059669", "#EA580C", base])
        _page(doc, rng, rng.choice(kinds), sx0, sy0, sw, sh, c1, rng.choice(["#F59E0B", "#10B981", "#F43F5E", "#0EA5E9"]),
              "#FFFFFF", "#1F2937", lp="Screen ")
    elif screen == "trading":
        from .finance7 import _chart_screen, updown
        up, down = updown(rng, pal)
        tsc = rng.choice(["#0B1020", "#111827", "#0F172A"])
        for sh_ in _chart_screen(rng, 1600.0, 1000.0, up, down, tsc, rng.choice(["#22D3EE", "#F59E0B", "#A78BFA"])):
            doc.add("Screen", Shape(sh_.path.map(lambda x, y: (sx0 + x / 1600 * sw, sy0 + y / 1000 * sh)), sh_.fill, sh_.stroke,
                                    sh_.width * sw / 1600, sh_.cap, sh_.join, sh_.evenodd))
    else:   # dashboard or analytics: a side bar and chart cards
        from .infographics import draw_chart, CHART_KINDS
        dk = rng.random() < 0.4
        pg = "#0F172A" if dk else "#F3F4F6"
        card = "#1E293B" if dk else "#FFFFFF"
        doc.add("Screen", Shape(rect(sx0, sy0, sw, sh), fill=pg))
        seq = rng.choice([["#3B82F6", "#22C55E", "#F59E0B", "#EF4444", "#8B5CF6"], ["#6366F1", "#EC4899", "#14B8A6", "#F97316", "#0EA5E9"],
                          ["#0EA5E9", "#A3E635", "#FB7185", "#FACC15", "#C084FC"]])
        nav = sw * 0.16
        doc.add("Screen", Shape(rect(sx0, sy0, nav, sh), fill=seq[0] if screen == "analytics" else card))
        for k in range(6):
            doc.add("Screen", Shape(rounded_rect(sx0 + nav * 0.15, sy0 + sh * (0.12 + k * 0.1), nav * 0.7, sh * 0.035, sh * 0.017),
                                    fill=mix("#FFFFFF", seq[0], 0.3) if screen == "analytics" else mix(seq[0], card, 0.6 if k else 0.0)))
        gx0, gy0 = sx0 + nav + sw * 0.03, sy0 + sh * 0.05
        gw, gh = sw - nav - sw * 0.06, sh * 0.9
        if screen == "dashboard":
            for k in range(3):
                kx = gx0 + k * gw / 3
                doc.add("Screen", Shape(rounded_rect(kx, gy0, gw / 3 - sw * 0.015, gh * 0.18, sh * 0.02), fill=card))
                doc.add("Screen", Shape(rounded_rect(kx + sw * 0.015, gy0 + gh * 0.05, gw * 0.12, gh * 0.04, gh * 0.02), fill=mix(seq[k], card, 0.4)))
                doc.add("Screen", Shape(rounded_rect(kx + sw * 0.015, gy0 + gh * 0.11, gw * 0.18, gh * 0.04, gh * 0.02), fill="#CBD5E1" if dk else "#1F2937"))
            cy0, ch = gy0 + gh * 0.22, gh * 0.78
        else:
            cy0, ch = gy0, gh
        cells = [(0, 0, 0.62, 0.55), (0.64, 0, 0.36, 0.55), (0, 0.58, 0.49, 0.42), (0.51, 0.58, 0.49, 0.42)]
        kinds = rng.sample(CHART_KINDS, 4)
        for (fx, fy, fw, fh), kind in zip(cells, kinds):
            px_, py_, pw_, ph_ = gx0 + gw * fx, cy0 + ch * fy, gw * fw, ch * fh
            doc.add("Charts", Shape(rounded_rect(px_, py_, pw_, ph_, sh * 0.02), fill=card))
            draw_chart(doc, rng, kind, px_ + pw_ * 0.08, py_ + ph_ * 0.12, pw_ * 0.84, ph_ * 0.76, seq, card, "#334155" if dk else "#E5E7EB", True)
    # the base with a keyboard and trackpad
    by = y0 + lh
    bd = lh * 0.3
    deck = "#F2F2F2" if rng.random() < 0.7 else "#9CA3AF"
    doc.add("Laptop", Shape(polygon([(x0, by), (x0 + lw_, by), (x0 + lw_ + lw_ * 0.12, by + bd), (x0 - lw_ * 0.12, by + bd)]), fill=deck))
    doc.add("Laptop", Shape(rounded_rect(x0 - lw_ * 0.12, by + bd, lw_ * 1.24, bd * 0.12, bd * 0.06), fill=shade(deck, -0.22)))
    doc.add("Laptop", Shape(rect(x0 + lw_ * 0.33, by, lw_ * 0.34, bd * 0.04), fill="#2B2B2B"))
    keyc = "#2E3440"
    rows = 5
    for r in range(rows):
        t0, t1 = (r + 0.15) / rows * 0.62, (r + 0.85) / rows * 0.62
        ya, yb = by + bd * (0.08 + t0), by + bd * (0.08 + t1)
        wa = lw_ * (0.66 + 0.16 * (0.08 + t0) / 0.7)
        wb = lw_ * (0.66 + 0.16 * (0.08 + t1) / 0.7)
        n = 14 if r < 4 else 9
        for k in range(n):
            if r == 4 and k == 4:
                fa, fb = 4 / n, 7 / n
            elif r == 4 and k in (5, 6):
                continue
            else:
                fa, fb = k / n, (k + 1) / n
            p = [(cx - wa / 2 + wa * fa + wa * 0.004, ya), (cx - wa / 2 + wa * fb - wa * 0.004, ya),
                 (cx - wb / 2 + wb * fb - wb * 0.004, yb), (cx - wb / 2 + wb * fa + wb * 0.004, yb)]
            doc.add("Keys", Shape(polygon(p), fill=keyc))
    doc.add("Laptop", Shape(rounded_rect(cx - lw_ * 0.09, by + bd * 0.75, lw_ * 0.18, bd * 0.2, bd * 0.05), fill=shade(deck, -0.1)))
    doc.add("Laptop", Shape(ellipse(cx, by + bd * 1.35, lw_ * 0.6, bd * 0.12), fill=shade(base, -0.15)))
    what = {"code": ("Code Editor", ["code editor", "programming", "source code"], ["software development", "coding", "developer"]),
            "website": ("Website Layout", ["website", "web page", "landing page"], ["web design", "ui", "ux", "online", "internet"]),
            "trading": ("Stock Trading Chart", ["trading chart", "candlestick chart", "stock market"], ["trading", "investing", "finance"]),
            "dashboard": ("Analytics Dashboard", ["dashboard", "charts", "kpi"], ["analytics", "business", "data"]),
            "analytics": ("Data Charts", ["charts", "graphs", "statistics"], ["analytics", "report", "data"])}[screen]
    return doc, _info("laptop_code", f"Laptop with {what[0]} on Screen", ["laptop"] + what[1] + ["computer"],
                      what[2] + ["technology", "it", "flat design", "workplace"], [base], base)


STYLES = {"cloud_datacenter": "Cloud data center (isometric)", "laptop_code": "Laptop with code, website, charts or dashboard"}
GENERATORS = {"cloud_datacenter": cloud_datacenter, "laptop_code": laptop_code}
