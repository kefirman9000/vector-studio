"""More tech: a data centre aisle in one-point perspective (rows of server racks with blinking lights and a glowing
floor), and glowing fibre optic strands fanning out of a bundle."""
import math

from .core import Doc, Shape, Path, rect, polygon, circle, smooth_open, shade, mix, luminance
from .tech import _dark_bg, _bright, _info


def server_aisle(rng, W, H, pal):
    bg = _dark_bg(pal)
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    s = min(W, H)
    vx, vy = W * rng.uniform(0.42, 0.58), H * rng.uniform(0.42, 0.52)
    f = s * 0.9
    P = lambda x, y, z: (vx + f * x / z, vy + f * y / z)      # noqa: E731  x right, y down, z depth
    ceil, floor, half = -1.25, 1.0, rng.uniform(0.9, 1.3)
    rack_d = 1.1
    rack = rng.choice(["#1C2330", "#20242C", "#16202C", "#24212E"])
    z0, n = 1.0, rng.randint(9, 13)
    # floor and ceiling
    doc.add("Room", Shape(polygon([P(-half - 1.2, floor, z0), P(half + 1.2, floor, z0), P(half + 1.2, floor, 40), P(-half - 1.2, floor, 40)]), fill=shade(bg, 0.08)))
    doc.add("Room", Shape(polygon([P(-half - 1.2, ceil, z0), P(half + 1.2, ceil, z0), P(half + 1.2, ceil, 40), P(-half - 1.2, ceil, 40)]), fill=shade(bg, 0.04)))
    for k in range(n * 2):                           # floor tiles
        z = z0 + k * rack_d / 2
        doc.add("Room", Shape(Path().M(*P(-half, floor, z)).L(*P(half, floor, z)), stroke=mix(c1, bg, 0.75), width=s * 0.0015))
    for xx in (-half / 2, 0, half / 2):
        doc.add("Room", Shape(Path().M(*P(xx, floor, z0)).L(*P(xx, floor, z0 + n * rack_d)), stroke=mix(c1, bg, 0.75), width=s * 0.0015))
    glow = mix(c1, bg, 0.55)                         # a light strip down the middle of the floor and ceiling
    doc.add("Room", Shape(polygon([P(-0.06, floor, z0), P(0.06, floor, z0), P(0.06, floor, z0 + n * rack_d), P(-0.06, floor, z0 + n * rack_d)]), fill=glow))
    doc.add("Room", Shape(polygon([P(-0.15, ceil, z0), P(0.15, ceil, z0), P(0.15, ceil, z0 + n * rack_d), P(-0.15, ceil, z0 + n * rack_d)]), fill=mix(c1, bg, 0.4)))
    # the far wall
    zf = z0 + n * rack_d
    doc.add("Room", Shape(polygon([P(-half, ceil, zf), P(half, ceil, zf), P(half, floor, zf), P(-half, floor, zf)]), fill=mix(c2, bg, 0.7)))
    for side in (-1, 1):                             # racks, far to near, both sides
        for i in range(n - 1, -1, -1):
            za, zb = z0 + i * rack_d, z0 + (i + 1) * rack_d - 0.05
            x = side * half
            face = [P(x, ceil * 0.92, za), P(x, ceil * 0.92, zb), P(x, floor, zb), P(x, floor, za)]
            doc.add("Racks", Shape(polygon(face), fill=shade(rack, 0.05 * (i % 2))))
            doc.add("Racks", Shape(polygon([P(x, ceil * 0.92, za), P(x + side * 0.6, ceil * 0.92, za), P(x + side * 0.6, floor, za), P(x, floor, za)]),
                                   fill=shade(rack, -0.3)))
            units = 14
            for u in range(units):                   # server units with lights
                y0 = ceil * 0.92 + (floor - ceil * 0.92) * (u + 0.15) / units
                y1 = ceil * 0.92 + (floor - ceil * 0.92) * (u + 0.85) / units
                doc.add("Racks", Shape(polygon([P(x, y0, za + 0.06), P(x, y0, zb - 0.06), P(x, y1, zb - 0.06), P(x, y1, za + 0.06)]),
                                       fill=shade(rack, 0.12 if u % 3 else 0.2)))
                for k in range(rng.randint(1, 3)):
                    zl = za + 0.12 + k * 0.1
                    if rng.random() < 0.8:
                        lx, ly = P(x - side * 0.005, (y0 + y1) / 2, zl)
                        r = s * 0.004 * 3 / zl
                        doc.add("Lights", Shape(circle(lx, ly, r), fill=rng.choice([c1, c2, c1, "#22C55E", "#F59E0B"])))
    return doc, _info("server_aisle", "Data Center Server Aisle in Perspective", ["data center", "server racks", "server room", "corridor", "perspective"],
                      ["cloud computing", "hosting", "big data", "network", "technology", "database", "infrastructure", "it"], [c1, c2], bg)


def fiber(rng, W, H, pal):
    bg = _dark_bg(pal)
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    s = min(W, H)
    look = rng.choice(["fan", "fan", "flow", "burst"])
    ox, oy = (W * rng.uniform(0.0, 0.15), H * rng.uniform(0.6, 1.0)) if look == "fan" else (W * 0.5, H * 0.5)
    n = rng.randint(60, 110)
    for i in range(n):
        t = i / (n - 1)
        col = mix(c1, c2, t)
        if look == "flow":
            y = H * (0.25 + 0.5 * t)
            pts = [(W * k / 30, y + H * 0.12 * math.sin(k / 30 * math.tau * 0.8 + t * 3) * (0.3 + t)) for k in range(31)]
        else:
            if look == "fan":
                a = -math.pi / 2 + (t - 0.5) * 1.6 + rng.uniform(-0.05, 0.05) + 0.5
            else:
                a = t * math.tau + rng.uniform(-0.03, 0.03)
            L = s * rng.uniform(0.6, 1.3)
            bend = rng.uniform(-0.4, 0.4)
            pts = [(ox + L * u * math.cos(a + bend * u * u), oy + L * u * math.sin(a + bend * u * u)) for u in [k / 20 for k in range(21)]]
        w = s * rng.uniform(0.0012, 0.0025)
        doc.add("Strands", Shape(smooth_open(pts), stroke=mix(col, bg, 0.55), width=w * 3, cap="round"))
        doc.add("Strands", Shape(smooth_open(pts), stroke=col, width=w, cap="round"))
        ex, ey = pts[-1]
        doc.add("Tips", Shape(circle(ex, ey, w * 5), fill=mix(col, bg, 0.6)))
        doc.add("Tips", Shape(circle(ex, ey, w * 2.2), fill=mix(col, "#FFFFFF", 0.5)))
    if look != "flow":
        doc.add("Bundle", Shape(circle(ox, oy, s * 0.03), fill=shade(bg, 0.15)))
        doc.add("Bundle", Shape(circle(ox, oy, s * 0.018), fill=mix(c1, "#FFFFFF", 0.4)))
    return doc, _info("fiber", "Glowing Fiber Optic Strands", ["fiber optics", "glowing strands", "light fibers", "data transmission", "network"],
                      ["internet", "connection", "broadband", "technology", "speed", "telecom", "abstract", "futuristic"], [c1, c2], bg)


STYLES = {"server_aisle": "Data center aisle (perspective)", "fiber": "Fiber optic strands"}
GENERATORS = {"server_aisle": server_aisle, "fiber": fiber}
