"""Pop graffiti figures: chunky, faceless dancing people drawn with a heavy black outline in flat bright colour,
with short action marks round them - the bold street-art doodle look of 1980s pop art and subway chalk drawings.
Generic: no artist's own figures, symbols or name, no text. Built on the people engine (people.py) with one flat
colour per figure, no hair, no clothes detail and no shading."""
import contextvars
import math

from . import people as P
from .core import Doc, Shape, polygon, rect, circle, smooth_closed, smooth_open, mix, luminance, blob

STYLES = {
    "stack": "Figures climbing on each other",
    "doodle": "Outline figures in a doodle-filled poster",
    "tower": "One figure lifting another",
    "hug": "Two figures hugging",
    "dance": "Dancing crowd",
    "solo": "One big figure",
    "heart": "Two figures and a heart",
    "line_up": "A row of cheering figures",
    "duo": "Two figures high five",
    "crowd": "All-over crowd of busy figures",
    "chain": "Friends holding hands in a chain",
    "carry": "One friend carrying another on the shoulders",
    "tumble": "Figures tumbling at every angle",
    "lines": "Black line figures over colour blobs",
}

PALETTES = [["#E63946", "#F4C20D", "#1D70B8", "#2BA84A", "#F28C28", "#E85AA8"],
            ["#FF3B30", "#FFCC00", "#007AFF", "#34C759", "#AF52DE"],
            ["#D7263D", "#F46036", "#2E294E", "#1B998B", "#C5D86D"],
            ["#EF476F", "#FFD166", "#06D6A0", "#118AB2", "#073B4C"]]

# "Distinct look": optional changes that move the figures further from any one artist's hand. Off by default, so
# the classic figures are unchanged. Each key can be switched on its own:
#   face     - simple dot eyes and a smile (classic figures are faceless)
#   head     - a hair tuft, beanie, cap or headphones on each figure
#   outfit   - a shirt in a second colour, with a waistband line
#   riso     - the colour fill printed slightly out of register with the outline, like a risograph print
#   marks    - "confetti": dots, rings, plus signs and dotted arcs instead of the dash marks and rays
#   palette  - "soft": modern muted colours and a deep navy line instead of primaries and black
#   bighead  - bigger, rounder heads (a friendlier, character-like build)
#   head_weights - how often each headwear comes up: tuft, beanie, cap, headphones, none
_look = contextvars.ContextVar("pop_figures_look", default={})


class _Look:
    """The look in force for the design being drawn (per thread, like the render params)."""
    def get(self, key, default=None):
        return _look.get().get(key, default)


LOOK = _Look()
DISTINCT = dict(face=True, head=True, outfit=True, riso=True, marks="confetti", palette="soft", bighead=True)
LOOKS = {"classic": {}, "light": dict(face=True, head=True, marks="confetti"), "full": DISTINCT}

SOFT_PALETTES = [["#F2A65A", "#7FB7BE", "#D3A5C9", "#B5C99A", "#F6D58E", "#6C8EAD"],
                 ["#E07A5F", "#81B29A", "#F2CC8F", "#3D5A80", "#EAB6C4"],
                 ["#FF8C61", "#5DA9A6", "#FAD35C", "#9B8AC4", "#F4A6A6"],
                 ["#E9806E", "#A3C4BC", "#F7C873", "#5B7DB1", "#C98BB9"],
    ["#E9A6A6", "#9CC5A1", "#F3D9A4", "#8FA7D6", "#C9A7D9"],
    ["#F4B183", "#7DB9B6", "#F6E3A1", "#B08FC7", "#F29CA3"],
    ["#D8A48F", "#A3C4BC", "#E6C79C", "#6E8BB2", "#E8A0BF"],
    ["#F0997D", "#8DB596", "#F7D488", "#7E9CC6", "#D7B9E8"]
]
SOFT_INK = "#24264A"


def set_look(look):
    """Switch the look: a LOOKS name, True (full), a dict of the keys above, or False/None (classic).
    Returns a token for _look.reset."""
    if isinstance(look, str):
        look = LOOKS.get(look, {})
    return _look.set(dict(DISTINCT) if look is True else dict(look or {}))


SUBJECTS = {
    "stack": ("Pop Art Doodle People Climbing On Each Other", ["teamwork", "acrobats", "support", "community", "together"]),
    "doodle": ("Doodle Art Poster With Outline Figures And Hand Drawn Patterns",
               ["doodle art", "hand drawn", "pattern", "poster", "abstract"]),
    "tower": ("Pop Art Doodle Figure Lifting Another Above Its Head", ["support", "teamwork", "strength", "together", "help"]),
    "hug": ("Pop Art Doodle People Hugging With Action Lines", ["hug", "love", "friendship", "embrace", "together"]),
    "dance": ("Pop Art Doodle People Dancing With Action Lines", ["dancing people", "party", "celebration", "crowd", "happy"]),
    "solo": ("Pop Art Doodle Figure Jumping With Action Lines", ["jumping", "energy", "happy person", "joy", "movement"]),
    "heart": ("Pop Art Doodle People Holding A Big Heart", ["love", "heart", "couple", "valentine", "friendship"]),
    "line_up": ("Pop Art Doodle People Cheering In A Row", ["crowd", "cheering", "community", "unity", "teamwork"]),
    "duo": ("Pop Art Doodle People Giving A High Five", ["high five", "friends", "teamwork", "success", "together"]),
    "chain": ("Pop Art Doodle People Holding Hands In A Row", ["holding hands", "unity", "friendship", "community", "together"]),
    "carry": ("Pop Art Doodle Person Carrying A Friend On Shoulders", ["friendship", "support", "fun", "celebration", "together"]),
    "crowd": ("Pop Art Doodle Crowd Of Busy Dancing People All Over", ["crowd", "busy", "party", "community", "dancing people"]),
    "tumble": ("Pop Art Doodle People Tumbling And Dancing All Over", ["tumbling", "dancing people", "chaos", "fun", "energy"]),
    "lines": ("Line Art Doodle People Dancing Over Colour Shapes", ["line art", "dancing people", "abstract", "party", "joy"]),
}


def _info(style, colors, bg):
    title, tags = SUBJECTS[style]
    extra = []
    if LOOK.get("face"):
        extra += ["cute characters", "smiling people", "cartoon people", "happy faces"]
    if LOOK.get("palette") == "soft":
        extra += ["pastel colors", "modern illustration"]
    if LOOK.get("riso"):
        extra += ["risograph", "print texture"]
    tags = tags + extra
    return {"kind": "background", "style": style, "subject": title, "motifs": tags[:5],
            "tags": tags + ["pop art", "doodle", "street art", "graffiti style", "bold outline", "figures", "people",
                            "vector illustration", "fun", "retro 80s", "flat colour", "abstract people"],
            "colors": colors, "bg": bg, "size_class": "large_digital", "adobe_category": 8,
            "ss_categories": ["Abstract", "People"]}


class _Kit:
    def __init__(self, rng, H):
        self.cols = list(rng.choice(SOFT_PALETTES if LOOK.get("palette") == "soft" else PALETTES))
        rng.shuffle(self.cols)
        r = rng.random()
        if r < 0.45:
            self.bg = "#FFFFFF"
            self.fig = self.cols[:]
        elif r < 0.8:                                   # a bold colour ground with figures in the other colours
            self.bg = self.cols[0]
            self.fig = [c for c in self.cols[1:] if abs(luminance(c) - luminance(self.bg)) > 0.08] or ["#FFFFFF"]
        elif r < 0.9:                                   # white figures on a colour ground
            self.bg = self.cols[0]
            self.fig = ["#FFFFFF"]
        else:                                           # black figures on a bright ground, the marks in a colour
            bright = [c for c in self.cols if luminance(c) > 0.45] or [self.cols[0]]
            self.bg = bright[0]
            self.fig = ["#111111"]
            others = [c for c in self.cols if c != self.bg and abs(luminance(c) - luminance(self.bg)) > 0.15]
            self.mark = others[0] if others else "#111111"
            self.ink = self.bg                         # each black figure is cut out of the ground by its outline
        self.ink = self.bg if self.fig == ["#111111"] else "#111111"   # black figures: cut out by a ground-coloured line
        if LOOK.get("palette") == "soft":               # a deep navy line instead of black, figures included
            if self.fig == ["#111111"]:
                self.fig = [SOFT_INK]
            else:
                self.ink = SOFT_INK
        self.u = H * 0.7 / 100

    def look(self, rng, col=None):
        c = col or rng.choice(self.fig)
        lk = P.random_look(rng, [c], "color")
        for key in ("skin", "c_top", "c_inner", "c_bottom", "shoes", "hair"):
            lk[key] = c
        lk.update(hair_style="bald", face="none", hat="none", bag="none", pattern="none", beard=False, top="sweater",
                  bottom="pants", sleeves="long", outline="clean", noshade=True, lw_scale=3.4, ink=self.ink,
                  noedges=True, shoe_kind="loafers", arch="chunky", back=lambda q: q)
        return lk


def _new(rng, W, H):
    k = _Kit(rng, H)
    doc = Doc(W, H, k.bg)
    for name in ("Background", "Marks", "Figures", "Front"):
        doc.layer(name)
    return doc, k


def _clear(doc, pts, pad_sil, u):
    """True when a new mark (given by its sample points) keeps clear of every figure, the shapes in front,
    the canvas edge and every mark already drawn."""
    placed = doc.__dict__.setdefault("_mark_pts", [])
    gap2 = (2.6 * u) ** 2
    for q in pts:
        if not (2 * u < q[0] < doc.width - 2 * u and 2 * u < q[1] < doc.height - 2 * u):
            return False
        if _inside_any(q, pad_sil):
            return False
        for b in doc.__dict__.get("_avoid_boxes", []):
            if b[0] - 2 * u < q[0] < b[2] + 2 * u and b[1] - 2 * u < q[1] < b[3] + 2 * u:
                return False
        for m in placed:
            if (q[0] - m[0]) ** 2 + (q[1] - m[1]) ** 2 < gap2:
                return False
    return True


def _samples(pts, n=4):
    out = []
    for a, b in zip(pts, pts[1:]):
        out += [(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n) for j in range(n)]
    return out + [pts[-1]]


def _marks(doc, k, rng, figs, density=0.6):
    """Vibration marks round each figure, the signature of the style: little groups of two or three short thick
    strokes standing straight out from the outline, all the way round (thicker round the head and hands, sparser
    round the legs), never landing on another figure."""
    if isinstance(figs, dict):
        figs = [figs]
    # figures as separate obstacles, each with its box, so a point is only tested against the figures near it
    allsil = [(_bbox(J["_sil"]), J["_sil"]) for J in figs if J.get("_sil")]
    uu = figs[0]["_u"] if figs else 1.0
    pad_sil = []
    for bb, rs in allsil:
        pr = P._offset(rs, 2.2 * uu) or rs
        pad_sil.append((_bbox(pr), pr))
    doc.__dict__["_avoid_boxes"] = [sh.bbox() for name, shapes in doc.layers if name == "Front" for sh in shapes]
    col = getattr(k, "mark", None) or (k.ink if luminance(k.bg) > 0.3 else "#FFFFFF")
    mcol = col
    for J in figs:
        dens = density * (0.45 + 0.9 * J.get("_energy", 0.6))     # busier round lively moves, quiet round calm ones
        u = J["_u"]
        hip_y = J["hip"][1]
        for ring in J.get("_sil", []):
            if P._signed_area(ring) <= 0:
                continue
            # walk the outline in even steps
            pts = ring + [ring[0]]
            seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
            total = sum(seg)
            step = 11 * u
            t, idx, acc = rng.uniform(0, step), 0, 0.0
            skip = False
            while t < total:
                while idx < len(seg) - 1 and acc + seg[idx] < t:
                    acc += seg[idx]
                    idx += 1
                a, b = pts[idx], pts[idx + 1]
                f = (t - acc) / max(1e-9, seg[idx])
                px_, py_ = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                tx, ty = (b[0] - a[0]) / max(1e-9, seg[idx]), (b[1] - a[1]) / max(1e-9, seg[idx])
                t += step
                if skip:
                    skip = False
                    continue
                p_here = dens * (0.45 if py_ > hip_y + 8 * u else 1.0)
                if rng.random() > p_here:
                    continue
                nx, ny = -ty, tx
                if _inside_any((px_ + nx * 1.5 * u, py_ + ny * 1.5 * u), allsil):
                    nx, ny = -nx, -ny
                if _inside_any((px_ + nx * 1.5 * u, py_ + ny * 1.5 * u), allsil):
                    continue                             # a crease between two figures
                if LOOK.get("marks") == "confetti":      # one confetti mark a little way out, instead of dashes
                    if rng.random() < 0.6:
                        d_ = rng.uniform(5.0, 8.0) * u
                        c_ = (px_ + nx * d_ + tx * rng.uniform(-2, 2) * u, py_ + ny * d_ + ty * rng.uniform(-2, 2) * u)
                        if not _inside_any(c_, allsil) and _confetti(doc, k, rng, c_, u, pad_sil):
                            skip = True
                    continue
                n_ = rng.choice([2, 3, 3])
                strokes = []
                ok = True
                for m in range(n_):
                    o = (m - (n_ - 1) / 2) * 2.6 * u
                    bx, by = px_ + nx * 3.6 * u + tx * o, py_ + ny * 3.6 * u + ty * o
                    ln = rng.uniform(4.0, 5.5) * u
                    ex, ey = bx + nx * ln + tx * o * 0.25, by + ny * ln + ty * o * 0.25
                    if _inside_any((ex, ey), allsil) or _inside_any((bx, by), allsil):
                        ok = False
                        break
                    if not (0 < ex < doc.width and 0 < ey < doc.height):
                        ok = False
                        break
                    strokes.append([(bx, by), (ex, ey)])
                if not ok or not _clear(doc, [q for st_ in strokes for q in _samples(st_)], pad_sil, u):
                    continue
                doc._mark_pts += [q for st_ in strokes for q in _samples(st_)]
                for st_ in strokes:
                    doc.add("Marks", Shape(polygon(st_, closed=False), stroke=col, width=1.7 * u, cap="round"))
                skip = True
        # motion arcs: two or three curved strokes like ripples off moving hands and feet, and over the head
        ends = [(J[sd + "_hand"], J[sd + "_el"]) for sd in ("f", "b")]
        ends += [(J[sd + "_an"], J[sd + "_kn"]) for sd in ("f", "b") if J[sd + "_an"][1] < J["_anchors"]["ground"][1] - 6 * u]
        ends.append((J["head"], J["hip"]))
        for end, base in ends:
            if rng.random() > dens * 0.6:
                continue
            dx, dy = end[0] - base[0], end[1] - base[1]
            L_ = math.hypot(dx, dy) or 1.0
            a0 = math.atan2(dy, dx) + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0)   # off to one side of the movement
            r0 = (J.get("_hr", 6 * u) if end is J["head"] else 4.7 * u) + 4.0 * u
            arcs = []
            ok = True
            for m in range(rng.choice([2, 3])):
                rr = r0 + m * 2.9 * u
                pts_ = [(end[0] + math.cos(a0 + t) * rr, end[1] + math.sin(a0 + t) * rr) for t in [(-0.45 + 0.9 * j / 8) for j in range(9)]]
                if any(_inside_any(q, allsil) or not (0 < q[0] < doc.width and 0 < q[1] < doc.height) for q in pts_[::2]):
                    ok = False
                    break
                arcs.append(pts_)
            if ok and _clear(doc, [q for a_ in arcs for q in a_], pad_sil, u):
                doc._mark_pts += [q for a_ in arcs for q in a_]
                for a_ in arcs[:1] if LOOK.get("marks") == "confetti" else arcs:
                    if LOOK.get("marks") == "confetti":  # a dotted arc instead of solid ripples
                        for q in a_[::2]:
                            doc.add("Marks", Shape(circle(q[0], q[1], 0.95 * u), fill=col))
                    else:
                        doc.add("Marks", Shape(smooth_open(a_), stroke=col, width=1.7 * u, cap="round"))

        # radiating lines: a fan of short straight rays off the head (and sometimes a raised hand) of a lively figure
        if J.get("_energy", 0.6) >= 0.75 and rng.random() < dens * 0.9 and LOOK.get("marks") != "confetti":
            for cen, rad in [(J["head"], J.get("_hr", 9 * u))] + [(J[sd + "_hand"], 5 * u) for sd in ("f", "b")
                                                               if J[sd + "_hand"][1] < J["head"][1] and rng.random() < 0.4]:
                up = math.atan2(cen[1] - J["hip"][1], cen[0] - J["hip"][0])
                n_r = rng.choice([5, 7])
                rays = []
                for i_ in range(n_r):
                    a_ = up + (i_ - (n_r - 1) / 2) * 0.34
                    r0, r1 = rad + 4.5 * u, rad + 4.5 * u + rng.uniform(4.5, 6.5) * u
                    rays.append([(cen[0] + math.cos(a_) * r0, cen[1] + math.sin(a_) * r0), (cen[0] + math.cos(a_) * r1, cen[1] + math.sin(a_) * r1)])
                good = [r_ for r_ in rays if _clear(doc, _samples(r_), pad_sil, u)]
                if len(good) >= n_r - 1:
                    for r_ in good:
                        doc._mark_pts += _samples(r_)
                        doc.add("Marks", Shape(polygon(r_, closed=False), stroke=mcol, width=1.7 * u, cap="round"))
        # a small spark (a little four-point star) by a hand or foot now and then
        if J.get("_energy", 0.6) >= 0.8 and rng.random() < dens * 0.5:
            sd = rng.choice(("f", "b"))
            end, base = rng.choice([(J[sd + "_hand"], J[sd + "_el"]), (J[sd + "_toe"], J[sd + "_an"])])
            dx, dy = end[0] - base[0], end[1] - base[1]
            L_ = math.hypot(dx, dy) or 1.0
            c_ = (end[0] + dx / L_ * 11 * u, end[1] + dy / L_ * 11 * u)
            arms_ = [[(c_[0] + math.cos(a_) * 1.2 * u, c_[1] + math.sin(a_) * 1.2 * u), (c_[0] + math.cos(a_) * 4.2 * u, c_[1] + math.sin(a_) * 4.2 * u)]
                     for a_ in [math.pi / 4 * i_ for i_ in range(0, 8, 2)]]
            if _clear(doc, [q for a_ in arms_ for q in _samples(a_)], pad_sil, u):
                doc._mark_pts += [q for a_ in arms_ for q in _samples(a_)]
                for a_ in arms_:
                    doc.add("Marks", Shape(polygon(a_, closed=False), stroke=mcol, width=1.7 * u, cap="round"))
        # a long curved whoosh trailing behind a figure in the air or diving
        if J.get("_energy", 0.6) >= 0.95 and rng.random() < 0.6 and LOOK.get("marks") != "confetti":
            hip, head = J["hip"], J["head"]
            back = (hip[0] - (head[0] - hip[0]) * 0.2, hip[1] - (head[1] - hip[1]) * 0.2)
            side_ = -1 if (J["f_hand"][0] - hip[0]) > 0 else 1
            for m in range(2):
                pts_ = [(back[0] + side_ * (18 + 7 * t_ + m * 3) * u, back[1] + (-10 + 22 * t_) * u + m * 4 * u - 6 * u * math.sin(t_ * math.pi))
                        for t_ in [j_ / 8 for j_ in range(9)]]
                if _clear(doc, pts_, pad_sil, u):
                    doc._mark_pts += pts_
                    doc.add("Marks", Shape(smooth_open(pts_), stroke=mcol, width=1.7 * u, cap="round"))


def _strokes(lines, arc=0.25):
    """Fat round-ended strokes along polylines (pyclipper offset of open paths): smooth limbs with round joints."""
    import pyclipper as pc
    SC = 100.0
    out = []
    for pts, rr in lines:
        o = pc.PyclipperOffset(arc_tolerance=arc * SC)
        if len(pts) == 1:
            pts = [pts[0], (pts[0][0] + 0.01, pts[0][1])]
        o.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pc.JT_ROUND, pc.ET_OPENROUND)
        out += [[(x / SC, y / SC) for x, y in q] for q in o.Execute(rr * SC)]
    return out


def _chaikin(ring, n=2):
    for _ in range(n):
        out = []
        for a, b in zip(ring, ring[1:] + ring[:1]):
            out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        ring = out
    return ring


# RULE SHEET - how each part behaves (checked pose by pose against the reference posters):
#  head      a circle a bit narrower than the shoulders, sitting low on a short thick neck; never covered by
#            the figure's own hands (raised arms keep a gap beside it).
#  body      a rounded box: square shoulders, a touch narrower at the hips, no waist notch.
#            (leaning, running, kicking) it may grow a round seat at the back.
#  shoulders arms leave the top outer corners, so the top of an arm held out runs on from the shoulder line.
#            Nothing is ever drawn across the joint: no seam, no cap, no notch.
#  arms      one even thickness, about the legs' width; they bend at a clear angle at the elbow (round on the
#            outside). Raised arms go up and out from the corner with the forearm near vertical, never folding
#            in over the head. An arm hanging at the side shows one line along the body (the armpit line);
#            an arm across the front shows both its edges over the body; the far arm swinging across goes
#            behind the body and the body's edge is drawn over it instead.
#  legs      from the hip corners with a gap between them; bowed out at the knee in squats; a short rounded
#            foot pointing outward. A leg in front of the other shows its edge over it.
#  joins     every limb is joined to the body on its own and the inside corners rounded, so armpits, crotch
#            and neck flow without steps or jags; a hand never touches a foot or the face.
#  variety   every figure gets its own build (width, body length, head size, limb thickness and length) and
#            its pose angles wobble a little, so a crowd never repeats one body.
#
# The figure, built the way the street-art posters draw it: a round head on a short neck, a body like a rounded
# box with square shoulders, arms that leave the top corners of the body (so a raised arm stands clear of the
# head), legs from the hip corners with a gap between them, and limbs of one even thickness that bend at an angle
# at the elbow and knee. Angles are in degrees from straight down; positive swings the limb out to its own side,
# above 90 it points up, and past 180 it folds back in over the head. Each pose: back arm, front arm (upper, fore),
# back leg, front leg (thigh, shin), lean (degrees toward the front), and how far off the ground.
FIG_POSES = {
    "stand":      dict(arms=((14, 6), (14, 6)), legs=((5, 0), (5, 0)), side=True),
    "celebrate":  dict(arms=((112, 168), (112, 168)), legs=((14, 2), (14, 2))),
    "wave":       dict(arms=((12, 4), (125, 165)), legs=((6, 0), (8, 2))),
    "pop_lift":   dict(arms=((108, 172), (108, 172)), legs=((38, -8), (38, -8))),
    "pop_bounce": dict(arms=((105, 160), (75, 20)), legs=((32, -6), (28, 8)), lean=4),
    "pop_shimmy": dict(arms=((95, 150), (95, 30)), legs=((22, -14), (40, 12)), lean=8, side=True),
    "pop_kick":   dict(arms=((125, 165), (80, 40)), legs=((4, -2), (68, 15)), lean=4, side=True),
    "pop_step":   dict(arms=((40, 80), (38, 30)), legs=((26, 8), (30, -8)), lean=5),
    "pop_jump":   dict(arms=((118, 170), (118, 170)), legs=((45, -25), (45, -25)), air=14),
    "leap":       dict(arms=((120, 150), (65, 95)), legs=((70, 110), (45, -20)), lean=12, air=10, side=True),
    "dance":      dict(arms=((135, 178), (85, 10)), legs=((18, -10), (55, 20)), lean=-6),
    "stride":     dict(arms=((35, 70), (34, 26)), legs=((28, 10), (28, -6)), lean=4),
    "hop":        dict(arms=((105, 150), (105, 150)), legs=((8, 0), (70, -15)), air=6),
    "squat":      dict(arms=((100, 150), (100, 150)), legs=((48, -20), (48, -20))),
    "handstand":  dict(arms=((150, 172), (150, 172)), legs=((28, 60), (28, 60))),
    "bend_over":  dict(arms=((-8, -4), (8, 2)), legs=((10, 0), (14, 4)), lean=62, side=True),
    "crouch":     dict(arms=((70, 130), (70, 130)), legs=((72, -30), (72, -30))),
    "lunge":      dict(arms=((150, 170), (60, 100)), legs=((55, 5), (40, -40)), lean=10, side=True),
    "cartwheel":  dict(arms=((135, 160), (135, 160)), legs=((55, 60), (55, 60)), air=8),
    "run":        dict(arms=((55, 15), (75, 135)), legs=((38, 75), (42, -12)), lean=12, air=4, side=True),
    "reach_up":   dict(arms=((165, 178), (40, 10)), legs=((10, 0), (25, -10)), lean=-6),
    # two-figure scenes: knees bent and leaning in toward the other one, never standing stiff
    "lean_in":    dict(arms=((100, 45), (100, 45)), legs=((34, -6), (24, 14)), lean=0),
    "hug_lean":   dict(arms=((40, 75), (40, 75)), legs=((22, -6), (14, 8)), lean=3),
    # an arm round a friend's shoulders: up and over from the shoulder, the elbow riding high, the forearm
    # draped down onto the friend's far shoulder (the near arm), the other arm free
    "hug_arm":    dict(arms=((40, 75), (104, 76)), legs=((22, -6), (14, 8)), lean=3),
    "lift_lean":  dict(arms=((125, 160), (120, 170)), legs=((36, -10), (26, 12)), lean=0),
    # bigger moves: arched back with both arms flung overhead, a high kick, a near-horizontal dive, a one-arm freeze
    "arch":       dict(arms=((135, 168), (135, 172)), legs=((18, -10), (30, 20)), lean=-9),
    "high_kick":  dict(arms=((120, 160), (80, 45)), legs=((6, 0), (98, 88)), lean=-6, side=True),
    "straddle":   dict(arms=((135, 168), (135, 168)), legs=((80, 5), (80, 5))),
    "hold_up":    dict(arms=((150, 170), (150, 170)), legs=((24, -6), (24, -6))),
    "point":      dict(arms=((20, 5), (95, 100)), legs=((8, 0), (20, -5))),
    # the poster crowd: arms straight out from the shoulders with the forearms dropped or raised, knees bowed
    "shrug":      dict(arms=((92, 12), (92, 12)), legs=((30, -8), (30, -8))),
    "arms_out":   dict(arms=((95, 95), (95, 95)), legs=((10, 0), (10, 0))),
    "bow_dance":  dict(arms=((92, 170), (92, 15)), legs=((40, -5), (35, 10)), lean=10, side=True),
    "goal":       dict(arms=((95, 175), (95, 175)), legs=((40, -12), (40, -12))),
}


# how much energy each move has: it sets how many action marks gather round the figure
ENERGY = {"stand": 0.25, "hug_lean": 0.35, "hug_arm": 0.35, "wave": 0.5, "point": 0.45, "arms_out": 0.5, "stride": 0.55,
          "pop_step": 0.6, "lean_in": 0.55, "lift_lean": 0.7, "celebrate": 0.8, "pop_lift": 0.7, "goal": 0.75,
          "shrug": 0.6, "squat": 0.6, "crouch": 0.7, "pop_bounce": 0.8, "pop_shimmy": 0.85, "bow_dance": 0.85,
          "dance": 0.85, "lunge": 0.85, "run": 0.9, "hop": 0.9, "pop_kick": 0.95, "pop_jump": 1.0, "leap": 1.0,
          "high_kick": 1.0, "arch": 1.0, "cartwheel": 1.0, "handstand": 0.9}


def blend_pose(a, b, t):
    """A pose part-way between two poses (t from 0 to 1): for in-between crowds and animation."""
    pa, pb = FIG_POSES[a], FIG_POSES[b]
    mix_ = lambda x, y: tuple(tuple(p * (1 - t) + q * t for p, q in zip(u_, v_)) for u_, v_ in zip(x, y))
    out = dict(arms=mix_(pa["arms"], pb["arms"]), legs=mix_(pa["legs"], pb["legs"]),
               lean=pa.get("lean", 0) * (1 - t) + pb.get("lean", 0) * t, air=pa.get("air", 0) * (1 - t) + pb.get("air", 0) * t)
    if pa.get("side") or pb.get("side"):
        out["side"] = True
    return out


def _pose(pose):
    return pose if isinstance(pose, dict) else (FIG_POSES.get(pose) or FIG_POSES["stand"])


def _build(rng):
    """Each figure gets its own build, the way a hand-drawn crowd never repeats one body: wide or narrow, long
    or short in the body, a bigger or smaller head, thick or thin limbs, sometimes a round seat or a belly."""
    # a narrow range, so the figures read as one consistent visual alphabet with only a little variety
    return dict(bw=rng.uniform(0.93, 1.1), bl=rng.uniform(0.93, 1.06),
                hs=rng.uniform(0.96, 1.1) * (1.12 if LOOK.get("bighead") else 1.0),
                lt=rng.uniform(0.95, 1.06), ll=rng.uniform(0.95, 1.06),
                butt=0, belly=0, jit=rng.uniform(4, 12))

UPPER, FORE, THIGH, SHIN = 15.5, 14.5, 17.0, 16.5      # limb lengths, in figure units (a standing figure is ~100)
AR, LR = 5.0, 5.8                                      # arm and leg radius
HEAD_R = 10.6


def _joints(pose, x, gy, U, d, reach=None, bld=None, rng=None):
    """Joint positions for a pose. d = 1 faces right, -1 left. reach: {"f"/"b": target point} for hands."""
    sp = _pose(pose)
    b_ = bld or dict(bw=1, bl=1, hs=1, lt=1, ll=1, jit=0)
    jit = (lambda a: a + rng.uniform(-1, 1) * b_["jit"]) if rng else (lambda a: a)
    TL = 27.0 * b_["bl"]
    UP, FO, TH, SH = UPPER * b_["ll"], FORE * b_["ll"], THIGH * b_["ll"], SHIN * b_["ll"]
    lean = math.radians(sp.get("lean", 0) + (rng.uniform(-1, 1) * b_["jit"] if rng else 0)) * d
    def rotl(px, py):                                  # lean the upper body about the hips
        return (px * math.cos(lean) - py * math.sin(lean), px * math.sin(lean) + py * math.cos(lean))
    def vec(ang, side):
        a = math.radians(ang)
        return (side * math.sin(a), math.cos(a))
    J = {"_u": U}
    sides = {"b": -d, "f": d}
    # hips at the origin for now; y grows downward
    leg_tops = {sd: (sides[sd] * max(6.2 * b_["bw"], LR * b_.get("lt", 1) + 1.6), 1.0) for sd in sides}
    feet_y = []
    for i, sd in enumerate(("b", "f")):
        th, sh_ = sp["legs"][i]
        th, sh_ = jit(th), jit(sh_)
        s_ = sides[sd]
        hp = leg_tops[sd]
        v1, v2 = vec(th, s_), vec(sh_, s_)
        kn = (hp[0] + v1[0] * TH, hp[1] + v1[1] * TH)
        an = (kn[0] + v2[0] * SH, kn[1] + v2[1] * SH)
        toe = (an[0] + s_ * 6.0, an[1] + 0.5)
        J[sd + "_hp"], J[sd + "_kn"], J[sd + "_an"], J[sd + "_toe"] = hp, kn, an, toe
        feet_y.append(an[1] + LR)
    J["hip"] = (0.0, 0.0)
    J["shoulder"] = rotl(0.0, -TL)
    J["neck"] = rotl(0.0, -TL - 3.0)
    J["head"] = rotl(0.0, -TL - 2.6 - HEAD_R * b_["hs"] * 0.9)      # low on the shoulders: a short, thick neck
    for sd in sides:
        # the top corners of the body, set so the arm's top and outer edges run flush with the shoulder
        J[sd + "_sh"] = rotl(sides[sd] * (9.0 * b_["bw"] + 5.4 - AR * b_["lt"]), -(TL + 2.6 - AR * b_["lt"]))
    for i, sd in enumerate(("b", "f")):
        a1, a2 = sp["arms"][i]
        a1, a2 = jit(a1), jit(a2)
        if -30 < a1 < 24 and not reach:              # an arm down by the side hangs a little clear of the body,
            a1 = 24                                  # never buried in it
            a2 = max(a2, 12)
        if 0 <= a1 < 60 and a2 < a1 - 12 and not reach:   # a forearm folding back in would bury the hand in the body
            a2 = a1 - 4
        s_ = sides[sd]
        S = J[sd + "_sh"]
        lt_ = b_.get("lt", 1)
        def seg_d(p, a, b):
            vx, vy = b[0] - a[0], b[1] - a[1]
            t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy or 1e-9)))
            return math.hypot(p[0] - a[0] - vx * t, p[1] - a[1] - vy * t)
        for _swing in range(12):
            v1, v2 = vec(a1, s_), vec(a2, s_)
            el = (S[0] + v1[0] * UP, S[1] + v1[1] * UP)
            hd_ = (el[0] + v2[0] * FO, el[1] + v2[1] * FO)
            if reach or a1 >= 60 or a1 < -30:
                break
            # a hand down by the side keeps a clear gap from the hip and the leg, never melting into them
            need = (AR + LR) * lt_ + 3.0
            near_leg = min(seg_d(hd_, J[q + "_hp"], J[q + "_kn"]) for q in ("b", "f"))
            near_leg = min(near_leg, min(seg_d(hd_, J[q + "_kn"], J[q + "_an"]) for q in ("b", "f")))
            side_gap = abs(hd_[0]) - (7.2 * b_["bw"] + 5.4) if -TL < hd_[1] < 4 else 99
            if near_leg >= need and side_gap >= AR * lt_ + 3.0:
                break
            a1 += 4
            a2 += 5
        J[sd + "_el"] = el
        J[sd + "_hand"] = hd_
    feet_y = [max(feet_y)] + [v[1] + 2 for kk, v in J.items() if kk.endswith(("_hand", "_kn")) and sp.get("air", 0) == 0 and False]
    # stand on the ground (or hang in the air), then scale and place
    base = max(feet_y) + sp.get("air", 0)
    out = {"_u": U}
    for key, v in J.items():
        if key.startswith("_"):
            continue
        out[key] = (x + v[0] * U, gy + (v[1] - base) * U)
    # reaching hands: two-bone IK from the shoulder, elbow bent outward and down
    for sd, tgt in (reach or {}).items():
        if sd not in ("f", "b"):
            continue
        S = out[sd + "_sh"]
        L1, L2 = UP * U, FO * U
        dx, dy = tgt[0] - S[0], tgt[1] - S[1]
        D = max(1e-6, math.hypot(dx, dy))
        Dc = min(D, (L1 + L2) * 0.97)
        tx, ty = S[0] + dx / D * Dc, S[1] + dy / D * Dc
        a = (L1 * L1 + Dc * Dc - L2 * L2) / (2 * L1 * Dc)
        a = math.acos(max(-1.0, min(1.0, a)))
        base_ang = math.atan2(ty - S[1], tx - S[0])
        cands = [(S[0] + math.cos(base_ang + sg * a) * L1, S[1] + math.sin(base_ang + sg * a) * L1) for sg in (1, -1)]
        s_ = sides[sd]
        hh = out["head"]                             # the elbow goes the way that keeps the arm clear of the head
        el = max(cands, key=lambda p: math.hypot(p[0] - hh[0], p[1] - hh[1]) + 0.3 * ((p[0] - x) * s_ + 0.5 * (p[1] - S[1])))
        out[sd + "_el"], out[sd + "_hand"] = el, (tx, ty)
    return out


def _fig(doc, k, rng, x, gy, pose, d, col=None, reach=None, scale=1.0, rot=0.0, at=None, line_only=False, alts=None,
         stand_on=None, bld=None):
    """One figure as a single flat silhouette with a heavy black line (see FIG_POSES). An arm that crosses in
    front of the body, or a leg that crosses the other, gets its own outline on top, so every limb reads clearly."""
    col = col or rng.choice(k.fig)
    U = k.u * scale
    bld = dict(bld or _build(rng))
    if not _pose(pose).get("side"):        # a round seat or belly only shows on a figure seen side-on
        bld["butt"] = bld["belly"] = 0
    J = _joints(pose, x, gy, U, d, reach, bld, rng)
    if rot or at:                                    # turn the whole figure (someone held up, or tumbling)
        c0 = _toward(J["shoulder"], J["hip"], 0.5)
        tx, ty = at if at else c0
        ca, sa = math.cos(rot), math.sin(rot)
        for key, v in list(J.items()):
            if not key.startswith("_"):
                dx, dy = v[0] - c0[0], v[1] - c0[1]
                J[key] = (tx + dx * ca - dy * sa, ty + dx * sa + dy * ca)
    if stand_on is not None:                         # rest the lowest point (feet, or hands when upside down) on a line
        low = max(v[1] for kk, v in J.items() if not kk.startswith("_") and kk.endswith(("_an", "_toe", "_hand", "_kn"))) + LR * U
        for kk in list(J):
            if not kk.startswith("_"):
                J[kk] = (J[kk][0], J[kk][1] + stand_on - low)
    u = U
    hr = HEAD_R * u * bld["hs"]
    sh, hp, hd = J["shoulder"], J["hip"], J["head"]
    # the body: a rounded box, square at the shoulders and a touch narrower at the hips
    TL = 27.0 * bld["bl"]
    ax_x, ax_y = (sh[0] - hp[0]) / TL, (sh[1] - hp[1]) / TL          # one unit up the body
    px_, py_ = -ax_y, ax_x                                            # one unit across it
    def bp(a, b):
        return (hp[0] + px_ * a + ax_x * b, hp[1] + py_ * a + ax_y * b)
    bw = bld["bw"]
    # the hips are exactly as wide as the tops of the legs, so the side of the body runs straight on into the
    # outside of each leg with no corner sticking out at the hip
    hipx = max(6.2 * bw, LR * bld["lt"] + 1.6) + LR * bld["lt"] - 5.4
    core = [bp(-9.0 * bw, TL - 2.8), bp(9.0 * bw, TL - 2.8), bp(hipx, 2.0), bp(-hipx, 2.0)]
    torso = P._offset([core if P._signed_area(core) > 0 else core[::-1]], 5.4 * u)
    fs = 1 if (J["f_sh"][0] - J["b_sh"][0]) * (px_ if abs(px_) > 1e-9 else 1) >= 0 else -1   # which way across is the front
    if bld["butt"]:                                  # a round seat at the back of the hips
        torso += [_circle(bp(-fs * 6.0 * bw, 5.0), (7.5 + 3.0 * bld["butt"]) * u)]
    if bld["belly"]:                                 # or a belly at the front
        torso += [_circle(bp(fs * 7.5 * bw, 11.0), 7.0 * bld["belly"] * u)]
    head = [_circle(hd, hr)]
    neck = _strokes([([J["neck"], _toward(J["neck"], hd, 0.6)], 4.2 * u)])
    def norm(rs):
        return [r if P._signed_area(r) > 0 else r[::-1] for r in rs]
    ar_, lr_ = AR * u * bld["lt"], LR * u * bld["lt"]
    # each arm starts from a point tucked inside the shoulder corner, so its round end stays inside the body and
    # the arm comes out of the corner smoothly instead of leaving a bump on top of the shoulder
    def tuck(sd):
        S = J[sd + "_sh"]
        inward = (hp[0] - S[0], hp[1] - S[1])
        L = math.hypot(*inward) or 1.0
        return (S[0] + inward[0] / L * ar_ * 0.9, S[1] + inward[1] / L * ar_ * 0.9)
    arms = {sd: _strokes([([tuck(sd), J[sd + "_sh"], J[sd + "_el"], J[sd + "_hand"]], ar_)]) for sd in ("b", "f")}
    # each leg starts from a point tucked up inside the hips, so a leg swung out or lifted grows out of the body
    # in one smooth curve instead of leaving a step at the hip corner
    def tuck_leg(sd):
        H_ = J[sd + "_hp"]
        return (H_[0] + (sh[0] - hp[0]) / TL * lr_ * 1.3 / u * 1.0, H_[1] + (sh[1] - hp[1]) / TL * lr_ * 1.3 / u * 1.0)
    legs = {sd: _strokes([([tuck_leg(sd), J[sd + "_hp"], J[sd + "_kn"], J[sd + "_an"]], lr_)]) for sd in ("b", "f")}
    for sd in ("b", "f"):                            # a short rounded foot, a little flattened, pointing out
        an, toe = J[sd + "_an"], J[sd + "_toe"]
        legs[sd] = P._clip(norm(legs[sd]) + norm(_strokes([([an, _toward(an, toe, 0.7)], lr_ * 1.02)])), [], "or")
        legs[sd] = P._offset(P._offset(legs[sd], 3.0 * u), -3.0 * u) or legs[sd]
    parts = {"torso": norm(torso), "head": head, "neck": norm(neck), "arm_b": norm(arms["b"]), "arm_f": norm(arms["f"]),
             "leg_b": norm(legs["b"]), "leg_f": norm(legs["f"])}
    # each limb is joined to the body on its own and the inside corner rounded off (armpit, crotch, the neck),
    # so the joins flow; joining them one at a time keeps a raised arm from filling the gap beside the head
    def close(rs, g):
        m = P._clip(rs, [], "or")
        return P._offset(P._offset(m, g), -g) or m
    # only a small rounding at the neck: the shoulders stay low and square and the head sits clearly on top
    pieces = close(parts["torso"] + parts["neck"] + parts["head"], 1.2 * u)
    for nm in ("arm_b", "arm_f"):
        pieces += close(parts["torso"] + parts[nm], 1.4 * u)
    for nm in ("leg_b", "leg_f"):                   # each leg on its own, so the gap between the legs stays open
        pieces += close(parts["torso"] + parts[nm], 3.2 * u)
    sil = P._clip(pieces, [], "or")
    outer = [r for r in sil if P._signed_area(r) > 0]
    holes = [r for r in sil if P._signed_area(r) <= 0 and abs(P._signed_area(r)) > 120 * u * u]
    sil = [_chaikin(r, 2) for r in outer + holes]
    fig_start = len(_layer_shapes(doc, "Figures"))      # this figure's own shapes start here (for _tidy_lines)
    fill = None if line_only else col
    if fill and LOOK.get("riso"):                   # the colour printed a little out of register with the line
        a_ = rng.uniform(0, math.tau)
        dx_, dy_ = math.cos(a_) * 2.4 * u, math.sin(a_) * 2.4 * u
        doc.add("Figures", Shape(P._rings_path([[(q[0] + dx_, q[1] + dy_) for q in r] for r in sil]), fill=fill))
        doc.add("Figures", Shape(P._rings_path(sil), stroke=k.ink, width=2.6 * u, join="round"))
    else:
        doc.add("Figures", Shape(P._rings_path(sil), fill=fill, stroke=k.ink, width=2.6 * u, join="round"))
    if fill and LOOK.get("outfit") and fill not in ("#111111", SOFT_INK):
        others = [c for c in k.cols if c != fill and c != k.bg and abs(luminance(c) - luminance(fill)) > 0.06] or ["#FFFFFF"]
        shirt_c = rng.choice(others)
        shirt = P._clip(P._clip(sil, P._offset(parts["torso"], 0.6 * u) or parts["torso"], "and"),
                        parts["head"] + [_circle(hd, hr + 1.2 * u)], "minus")
        shirt = [r for r in shirt if abs(P._signed_area(r)) > 30 * u * u]
        if shirt:
            if LOOK.get("riso"):
                doc.add("Figures", Shape(P._rings_path([[(q[0] + dx_, q[1] + dy_) for q in r] for r in shirt]), fill=shirt_c))
                doc.add("Figures", Shape(P._rings_path(shirt), stroke=k.ink, width=2.3 * u, join="round"))
            else:
                doc.add("Figures", Shape(P._rings_path(shirt), fill=shirt_c, stroke=k.ink, width=2.3 * u, join="round"))
            doc.add("Figures", Shape(P._rings_path(sil), stroke=k.ink, width=2.6 * u, join="round"))
    if fill in ("#111111", SOFT_INK):               # solid dark figures: one clean cut-out shape, no inner lines
        _extras(doc, k, rng, J, hd, hr, u, fs, px_, py_, fill)
        J["_anchors"] = dict(head_top=(hd[0], hd[1] - hr), ground=(x, gy))
        J["_energy"] = ENERGY.get(pose, 0.7) if isinstance(pose, str) else 0.8
        J["_hr"], J["_sil"] = hr, sil
        return J
    # A limb that passes in front of the body keeps its own edge, drawn as a plain line just where it lies over
    # the body - the armpit line of an arm down at the side, both edges of an arm across the chest, the round end
    # of a hand on a hip. Nothing is drawn round the joint where the limb grows out of the body, so the shoulder
    # (or hip) stays one smooth piece and the limb never looks like a separate sausage stuck on.
    def edges(limb, over, joint, jr, deep=True):
        if deep:                                     # only a limb really lying across the body, not one along its side
            core_ = P._offset(over, -0.9 * ar_) or []
            if sum(P._signed_area(r) for r in P._clip(limb, core_, "and")) < ar_ * ar_ * 1.5:
                return
        region = P._offset(over, 0.4 * u) or []           # run right into the outline, no floating ends
        region = P._clip(region, [_circle(joint, jr)], "minus")
        lines = _open_clip([r + r[:1] for r in limb], region)
        for ln in lines:
            if len(ln) >= 2 and sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ln, ln[1:])) > 6.0 * u:
                doc.add("Figures", Shape(polygon(_snap_ends(ln, sil, 7 * u), closed=False), stroke=k.ink, width=2.3 * u, cap="round", join="round"))
    trunk = parts["torso"] + parts["head"] + parts["neck"]
    # the back arm is behind the body: it only shows its edge while it stays on its own side (hanging or held out),
    # never when it swings across, where the body hides it
    own = (J["b_hand"][0] - J["b_sh"][0]) * (J["b_sh"][0] - J["f_sh"][0]) >= 0 and \
          (J["b_el"][0] - J["b_sh"][0]) * (J["b_sh"][0] - J["f_sh"][0]) >= -2 * u
    def hanging(sd, other):
        """An arm down by the side: its inside edge is drawn from the armpit down, so it reads as an arm the
        whole way and not as a bump that only splits off at the hand."""
        h, S, O = J[sd + "_hand"], J[sd + "_sh"], J[other + "_sh"]
        down = (h[0] - S[0]) * (hp[0] - sh[0]) + (h[1] - S[1]) * (hp[1] - sh[1]) > ar_ * 2.5 * math.hypot(hp[0] - sh[0], hp[1] - sh[1]) / max(1e-6, math.hypot(hp[0] - sh[0], hp[1] - sh[1]))
        out_side = (h[0] - S[0]) * (S[0] - O[0]) + (h[1] - S[1]) * (S[1] - O[1]) >= -ar_ * math.hypot(S[0] - O[0], S[1] - O[1])
        return down and out_side
    ARMPIT = _ARMPIT
    def inner_line(sd, over):
        """The inside edge of a hanging arm: exactly the edge of the arm's own stroke (offset by the arm's radius,
        meeting in a sharp corner at the elbow, as the stroke does), from the shoulder down until it opens into
        the gap beside the body - so it runs straight into that gap's edge with no jog, and its top runs on up
        to meet the shoulder outline."""
        S, E, Hn = J[sd + "_sh"], J[sd + "_el"], J[sd + "_hand"]
        def off_line(a, b):
            vx, vy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(vx, vy) or 1.0
            nx, ny = -vy / L, vx / L
            if nx * (hp[0] - a[0]) + ny * (hp[1] - a[1]) < 0:
                nx, ny = -nx, -ny
            return (a[0] + nx * ar_, a[1] + ny * ar_), (b[0] + nx * ar_, b[1] + ny * ar_)
        (a1_, b1_), (a2_, b2_) = off_line(S, E), off_line(E, Hn)
        # the inner corner at the elbow: where the two offset edges cross
        d1 = (b1_[0] - a1_[0], b1_[1] - a1_[1])
        d2 = (b2_[0] - a2_[0], b2_[1] - a2_[1])
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) > 1e-9:
            t = ((a2_[0] - a1_[0]) * d2[1] - (a2_[1] - a1_[1]) * d2[0]) / den
            corner = (a1_[0] + d1[0] * t, a1_[1] + d1[1] * t)
        else:
            corner = b1_
        path = [a1_, corner, b2_]
        pieces_ = [ln for ln in _open_clip([path], P._offset(sil, -0.3 * u) or []) if len(ln) >= 2]
        if not pieces_:
            return
        # the pieces in order down the arm, each running from the shoulder end
        def along(q):
            return math.hypot(q[0] - a1_[0], q[1] - a1_[1])
        pieces_ = [ln if along(ln[0]) <= along(ln[-1]) else ln[::-1] for ln in pieces_]
        pieces_.sort(key=lambda ln: along(ln[0]))
        first = list(pieces_[0])
        # arm and body often part by a hairline just above the real gap: too thin to see under the outline, but
        # it split the line, and the line then stopped partway down with the arm still merged into the body.
        # Join across any break the outline covers (under 1.6 outline widths); stop only at a gap you can see.
        for nxt in pieces_[1:]:
            if math.hypot(nxt[0][0] - first[-1][0], nxt[0][1] - first[-1][1]) < 2.6 * u * 1.6:
                first += list(nxt)
            else:
                break
        # start at the armpit, not up in the shoulder: above it the arm's edge cuts across the shoulder at a slant,
        # and two of those make the chest an A-shaped dress. Drop the part above ARMPIT of the upper arm.
        top_ = (S[0] + (E[0] - S[0]) * ARMPIT + (a1_[0] - S[0]), S[1] + (E[1] - S[1]) * ARMPIT + (a1_[1] - S[1]))
        cut_ = math.hypot(top_[0] - a1_[0], top_[1] - a1_[1])
        trimmed = []
        for a, b in zip(first, first[1:]):
            da, db = along(a), along(b)
            if db <= cut_:
                continue
            if da < cut_:
                f_ = (cut_ - da) / ((db - da) or 1e-9)
                a = (a[0] + (b[0] - a[0]) * f_, a[1] + (b[1] - a[1]) * f_)
            if not trimmed:
                trimmed.append(a)
            trimmed.append(b)
        first = trimmed if len(trimmed) >= 2 else first
        if sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(first, first[1:])) > 5.0 * u:
            line = _snap_ends(first, sil, 3.2 * ar_) if ARMPIT <= 0 else list(first)
            # the bottom runs on through the tip of the gap and into the hip's edge below it, so the two lines
            # merge into one, like the posters, instead of stopping short beside a rounded hook
            end, prev = line[-1], line[-2]
            # Join the hip: the body's side edge below the gap runs straight down, the arm's edge comes in at a
            # slant, and where they met the gap's rounded tip showed as a hook, so the waist line looked cut
            # short. Aim the line's bottom at the body's edge a little below the tip instead, so armpit, waist
            # and hip read as one continuous line (as on the standing figures in the posters), closing the tip.
            ax_, ay_ = hp[0] - sh[0], hp[1] - sh[1]
            La = math.hypot(ax_, ay_) or 1.0
            ax_, ay_ = ax_ / La, ay_ / La                      # down the body
            nx_, ny_ = -ay_, ax_                               # across it
            side = (end[0] - sh[0]) * nx_ + (end[1] - sh[1]) * ny_
            sgn = 1 if side >= 0 else -1
            e_down = (end[0] - sh[0]) * ax_ + (end[1] - sh[1]) * ay_
            e_side = abs(side)
            target = None
            for ring in sil:
                for q in ring:
                    dn = (q[0] - sh[0]) * ax_ + (q[1] - sh[1]) * ay_ - e_down
                    sd = ((q[0] - sh[0]) * nx_ + (q[1] - sh[1]) * ny_) * sgn
                    if 0.8 * ar_ <= dn <= 3.2 * ar_ and 0 < sd < e_side + 0.2 * ar_:
                        score = abs(dn - 1.8 * ar_) + 2.0 * abs(sd - e_side) * 0.3
                        # the body's edge, not the far side of the arm: the point nearest the end across the body
                        # that is still the outermost body point at that height
                        if target is None or score < target[0]:
                            target = (score, q, sd, dn)
            if target is not None:
                # of the outline points at about that height, the one farthest out on this side is the hip edge
                q0 = target[1]
                best = None
                for ring in sil:
                    for q in ring:
                        dn = (q[0] - sh[0]) * ax_ + (q[1] - sh[1]) * ay_ - e_down
                        sd = ((q[0] - sh[0]) * nx_ + (q[1] - sh[1]) * ny_) * sgn
                        if abs(dn - target[3]) < 0.35 * ar_ and 0 < sd < e_side + 0.2 * ar_:
                            if best is None or sd > best[0]:
                                best = (sd, q)
                q0 = best[1] if best else q0
                # through the top of the gap (its highest outline point between arm and hip), then down the hip
                # edge, so the line follows the outline instead of cutting across the notch
                apex = None
                for ring in sil:
                    for q in ring:
                        dn = (q[0] - sh[0]) * ax_ + (q[1] - sh[1]) * ay_ - e_down
                        sd = ((q[0] - sh[0]) * nx_ + (q[1] - sh[1]) * ny_) * sgn
                        if -1.0 * ar_ <= dn <= target[3] and e_side - 1.2 * ar_ < sd < e_side + 0.8 * ar_ \
                                and math.hypot(q[0] - end[0], q[1] - end[1]) < 2.5 * ar_:
                            if apex is None or dn < apex[0]:
                                apex = (dn, q)
                # the body's side edge: the hip edge below the gap, carried straight on up to the armpit, so armpit,
                # waist and hip are one straight line (as on the standing poster figures) and it meets the outline
                # exactly where the gap opens
                q1 = None                                      # a second hip-edge point lower down, for its direction
                for ring in sil:
                    for q in ring:
                        dn = (q[0] - sh[0]) * ax_ + (q[1] - sh[1]) * ay_ - e_down
                        sd = ((q[0] - sh[0]) * nx_ + (q[1] - sh[1]) * ny_) * sgn
                        if abs(dn - target[3] - 1.4 * ar_) < 0.35 * ar_ and 0 < sd < e_side + 0.2 * ar_:
                            if q1 is None or sd > q1[0]:
                                q1 = (sd, q)
                top = line[0]
                if q1 is not None:
                    vx, vy = q0[0] - q1[1][0], q0[1] - q1[1][1]          # up the hip edge
                    Lv = math.hypot(vx, vy) or 1.0
                    vx, vy = vx / Lv, vy / Lv
                    t_dn = (top[0] - sh[0]) * ax_ + (top[1] - sh[1]) * ay_     # armpit height down the body
                    q_dn = (q0[0] - sh[0]) * ax_ + (q0[1] - sh[1]) * ay_
                    step = (q_dn - t_dn) / max(0.2, vx * -ax_ + vy * -ay_)
                    along_body = vx * -ax_ + vy * -ay_                 # 1 = straight up the body
                    new_top = (q0[0] + vx * step, q0[1] + vy * step)
                    if 0 < step < 12 * ar_ and along_body > 0.9 and _inside_any(new_top, [(_bbox(sil), sil)]):
                        line = [(q0[0] + vx * step, q0[1] + vy * step), q0]
                    else:
                        # legs apart, so the hip edge slants: run straight up the body from the top of the gap
                        # instead (a slight bend where the gap opens, as the posters have with legs apart)
                        g_dn = (end[0] - sh[0]) * ax_ + (end[1] - sh[1]) * ay_
                        up = g_dn - t_dn
                        cand = (end[0] - ax_ * up, end[1] - ay_ * up)
                        if 0 < up < 12 * ar_ and _inside_any(cand, [(_bbox(sil), sil)]):
                            line = [cand, end]
            else:
                L_ = math.hypot(end[0] - prev[0], end[1] - prev[1]) or 1.0
                dx_, dy_ = (end[0] - prev[0]) / L_, (end[1] - prev[1]) / L_
                inside = [q for q in [(end[0] + dx_ * t * u, end[1] + dy_ * t * u) for t in range(1, 13)]
                          if _inside_any(q, [(_bbox(sil), sil)])]
                if inside:
                    line = line + [inside[0]]
            doc.add("Figures", Shape(polygon(line, closed=False), stroke=k.ink, width=2.3 * u, cap="round", join="round"))
    if own and hanging("b", "f"):
        inner_line("b", P._clip(trunk + parts["leg_b"] + parts["leg_f"], [], "or"))
    elif own:
        edges(parts["arm_b"], P._clip(trunk + parts["leg_b"] + parts["leg_f"], [], "or"), J["b_sh"], ar_ * 3.0)
    else:                                            # the body (and head) in front of it: draw their edge over the arm
        edges(P._clip(trunk, [], "or"), parts["arm_b"], J["b_sh"], ar_ * 2.3, deep=False)
    hf = hanging("f", "b")
    if hf:
        inner_line("f", P._clip(trunk + parts["leg_b"] + parts["leg_f"], [], "or"))
    else:
        edges(parts["arm_f"], P._clip(trunk + parts["leg_b"] + parts["leg_f"] + parts["arm_b"], [], "or"), J["f_sh"], ar_ * 3.0)
    edges(parts["leg_f"], P._clip(parts["leg_b"], [], "or"), J["f_hp"], lr_ * 2.2)
    # the head's outline runs on a little way past where it meets the shoulders, as two short curved strokes
    # into the body - the hand-drawn poster look, a head set on the shoulders rather than grown out of them
    body_only = P._offset(sil, -0.7 * u) or []        # the head's rim is buried exactly where the outline leaves it
    n_ = 72
    ins = [_inside_any((hd[0] + math.cos(math.tau * i / n_) * hr, hd[1] + math.sin(math.tau * i / n_) * hr),
                       [(_bbox(body_only), body_only)]) if body_only else False for i in range(n_)]
    if 7 <= sum(ins) < n_:                          # only where the head really sits into the shoulders
        for i in range(n_):
            # an end of the buried run: step into it a few samples (about 25 degrees)
            for step in (1, -1):
                if ins[i] and not ins[(i - step) % n_]:
                    pts_ = []
                    for j in range(0, max(2, min(4, sum(ins) // 3))):
                        q = (i + step * j) % n_
                        if not ins[q]:
                            break
                        pts_.append((hd[0] + math.cos(math.tau * q / n_) * hr, hd[1] + math.sin(math.tau * q / n_) * hr))
                    a0 = (i - step) % n_
                    pts_ = [(hd[0] + math.cos(math.tau * a0 / n_) * hr, hd[1] + math.sin(math.tau * a0 / n_) * hr)] + pts_
                    if len(pts_) >= 3:
                        doc.add("Figures", Shape(smooth_open(pts_), stroke=k.ink, width=2.3 * u, cap="round"))
    # the head always keeps its whole round outline: where a hand or arm goes past it, the head's edge is drawn
    # over the arm (never a line round the shoulder instead)
    arms_all = P._clip(parts["arm_b"] + parts["arm_f"], [], "or")
    edges(parts["head"], arms_all, (hd[0], hd[1] + hr * 3), 0.1 * u, deep=False)
    _tidy_lines(doc, fig_start, sil, hd, hr, u)
    _extras(doc, k, rng, J, hd, hr, u, fs, px_, py_, fill)
    J["_anchors"] = dict(head_top=(hd[0], hd[1] - hr), ground=(x, gy))
    J["_energy"] = ENERGY.get(pose, 0.7) if isinstance(pose, str) else 0.8
    J["_hr"] = hr
    J["_sil"] = sil
    return J


def _extras(doc, k, rng, J, hd, hr, u, fs, px_, py_, fill):
    """The distinct look's face and headwear, drawn on top of a finished figure."""
    if not (LOOK.get("face") or LOOK.get("head")):
        return
    nk = J["neck"]
    L = math.hypot(hd[0] - nk[0], hd[1] - nk[1]) or 1.0
    up = ((hd[0] - nk[0]) / L, (hd[1] - nk[1]) / L)
    m_ = math.hypot(px_, py_) or 1.0
    ac = (px_ * fs / m_, py_ * fs / m_)                # across the head, toward the way the figure faces
    def at(a, b):                                       # a point a across and b up from the head's centre, in head radii
        return (hd[0] + (ac[0] * a + up[0] * b) * hr, hd[1] + (ac[1] * a + up[1] * b) * hr)
    ink = k.ink
    if fill in ("#111111", SOFT_INK):
        ink = k.bg                                      # a dark head gets its face in the ground colour
    accents = [c for c in k.cols if c != fill and c != k.bg] or ["#FFFFFF"]
    if LOOK.get("head"):
        kinds, weights = ["tuft", "beanie", "cap", "phones", "none"], LOOK.get("head_weights") or [1, 1, 1, 1, 1]
        kind = rng.choices(kinds, weights=weights)[0]
        lw = 2.3 * u
        if kind == "tuft":
            for a in (-0.28, 0.0, 0.28):
                b0 = at(a, 0.93)
                pts = [b0, at(a + 0.12 + a * 0.4, 1.28), at(a + 0.3 + a * 0.6, 1.36)]
                doc.add("Front", Shape(smooth_open(pts), stroke=k.ink if fill not in ("#111111", SOFT_INK) else k.ink, width=lw, cap="round"))
        elif kind in ("beanie", "cap"):
            c = rng.choice(accents)
            dome = [at(1.08, 0.34)] + [at(math.cos(t) * 1.08, 0.34 + math.sin(t) * 0.86) for t in [math.pi * i / 24 for i in range(25)]] + [at(-1.08, 0.34)]
            if kind == "beanie":
                doc.add("Front", Shape(polygon(dome), fill=c, stroke=k.ink, width=lw, join="round"))
                band = [at(-1.12, 0.3), at(1.12, 0.3), at(1.1, 0.58), at(-1.1, 0.58)]
                doc.add("Front", Shape(polygon(band), fill=c, stroke=k.ink, width=lw, join="round"))
                pc = at(0, 1.32)
                doc.add("Front", Shape(circle(pc[0], pc[1], 0.24 * hr), fill=rng.choice(accents), stroke=k.ink, width=lw))
            else:
                doc.add("Front", Shape(polygon(dome), fill=c, stroke=k.ink, width=lw, join="round"))
                brim = [at(0.55, 0.3), at(1.7, 0.24), at(1.7, 0.42), at(0.55, 0.5)]
                doc.add("Front", Shape(smooth_closed(brim), fill=c, stroke=k.ink, width=lw, join="round"))
        elif kind == "phones":
            band = [at(math.cos(t) * 1.12, math.sin(t) * 1.12) for t in [math.pi * (0.08 + 0.84 * i / 20) for i in range(21)]]
            doc.add("Front", Shape(smooth_open(band), stroke=k.ink, width=2.6 * u, cap="round"))
            c = rng.choice(accents)
            for a in (-1.02, 1.02):
                e = at(a, 0.0)
                doc.add("Front", Shape(circle(e[0], e[1], 0.36 * hr), fill=c, stroke=k.ink, width=lw))
    if LOOK.get("face"):
        for a in (-0.05, 0.42):                         # two dot eyes, set toward the front
            e = at(a, 0.02)
            doc.add("Front", Shape(circle(e[0], e[1], 0.11 * hr), fill=ink))
        sm = [at(-0.1 + 0.55 * t, -0.36 - 0.16 * math.sin(math.pi * t)) for t in [i / 8 for i in range(9)]]
        doc.add("Front", Shape(smooth_open(sm), stroke=ink, width=1.6 * u, cap="round"))


def _sparkle(doc, c, r, col):
    """A four-point sparkle star (the distinct look's stand-in for ray bursts)."""
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr))
    doc.add("Marks", Shape(polygon(pts), fill=col))
    doc.__dict__.setdefault("_mark_pts", []).extend([(c[0] + dx * r, c[1] + dy * r) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])


def _spark_col(k):
    cols = [c for c in k.cols if c != k.bg and abs(luminance(c) - luminance(k.bg)) > 0.12]
    return cols[0] if cols else k.ink


def _confetti(doc, k, rng, c, u, pad_sil):
    """One confetti mark (dot, ring or plus) at c, if it keeps clear; True when drawn."""
    box = [(c[0] + dx * u, c[1] + dy * u) for dx in (-2.2, 0, 2.2) for dy in (-2.2, 0, 2.2)]
    if not _clear(doc, box, pad_sil, u):
        return False
    doc._mark_pts += box
    cols = [x for x in k.cols if x != k.bg and abs(luminance(x) - luminance(k.bg)) > 0.08] or [k.ink]
    col = rng.choice(cols + [k.ink])
    kind = rng.choice(["dot", "dot", "ring", "plus"])
    if kind == "dot":
        doc.add("Marks", Shape(circle(c[0], c[1], 1.5 * u), fill=col))
    elif kind == "ring":
        doc.add("Marks", Shape(circle(c[0], c[1], 1.6 * u), stroke=col, width=1.1 * u))
    else:
        for a, b in (((-1.8, 0), (1.8, 0)), ((0, -1.8), (0, 1.8))):
            doc.add("Marks", Shape(polygon([(c[0] + a[0] * u, c[1] + a[1] * u), (c[0] + b[0] * u, c[1] + b[1] * u)], closed=False),
                                   stroke=col, width=1.2 * u, cap="round"))
    return True


def _layer_shapes(doc, name):
    for n, shapes in doc.layers:
        if n == name:
            return shapes
    doc.layer(name)
    return _layer_shapes(doc, name)


_ARMPIT = 0.5      # how far down the upper arm a hanging arm's inside line starts (0 = up at the shoulder)


def _tidy_lines(doc, start, sil, hd, hr, u):
    """A last pass over one figure's inner lines:
      - a line that runs a little past another one it meets is trimmed back to the crossing, so an elbow reads as
        a clean corner instead of a cross or an L with a stub; one that stops just short of another is carried on
        to meet it; a loose end poking a little way past the outline into the body is trimmed back to the outline;
      - a short stub that touches nothing (neither the outline, another line nor the head's rim) is dropped."""
    from .core import subpaths
    shapes = _layer_shapes(doc, "Figures")
    idx, lines = [], []
    for i in range(start, len(shapes)):
        sh = shapes[i]
        # only open strokes: one subpath, never closed (the figure's own outline is closed and stays as it is)
        if sh.fill is None and sh.stroke and not any(c[0] == "Z" for c in sh.path.cmds) and \
                sum(1 for c in sh.path.cmds if c[0] == "M") == 1:
            pts = []
            for r in subpaths(sh.path, 8):
                pts += r
            if len(pts) >= 2:
                idx.append(i)
                lines.append(pts)
    if not lines:
        return

    def segs_of(rings, closed=True):
        for r in rings:
            pairs = zip(r, r[1:] + r[:1]) if closed else zip(r, r[1:])
            for a, b in pairs:
                yield a, b

    def seg_d(p, a, b):
        vx, vy = b[0] - a[0], b[1] - a[1]
        L2 = vx * vx + vy * vy or 1e-12
        t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
        return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)

    def cross(p, q, a, b, slack=0.0):
        """Where segment p->q crosses a->b (a->b counted as `slack` longer at each end): (t along p->q, point)."""
        rx, ry, sx, sy = q[0] - p[0], q[1] - p[1], b[0] - a[0], b[1] - a[1]
        den = rx * sy - ry * sx
        if abs(den) < 1e-12:
            return None
        t = ((a[0] - p[0]) * sy - (a[1] - p[1]) * sx) / den
        w = ((a[0] - p[0]) * ry - (a[1] - p[1]) * rx) / den
        e = slack / (math.hypot(sx, sy) or 1e-9)
        if -e <= w <= 1 + e:
            return t, (p[0] + rx * t, p[1] + ry * t)
        return None

    def end_segs(o):
        """A line's two end segments, for letting a line that stops just short still count as reached."""
        return [(o[0], o[1]), (o[-2], o[-1])] if len(o) >= 2 else []

    touch = 1.3 * u                                     # within the stroke: counts as meeting
    over = 0.6 * hr                                     # trim an overshoot up to this long
    gap = 0.32 * hr                                     # a line stopping this short of another still meets it
    out = [list(l) for l in lines]
    for li in range(len(out)):
        for end in (0, -1):
            ln = out[li]
            if len(ln) < 2:
                continue
            E = ln[end]
            N = ln[1] if end == 0 else ln[-2]
            others = [o for oi, o in enumerate(out) if oi != li and len(o) >= 2]
            # 1. overshoot: the last stretch crosses another line just before the end
            best = None
            for o in others:
                for a, b in segs_of([o], closed=False):
                    on_end = (a, b) in end_segs(o)
                    c = cross(N, E, a, b, slack=gap if on_end else 0.0)
                    if c and 0.0 < c[0] < 1.0 and math.hypot(E[0] - c[1][0], E[1] - c[1][1]) < over:
                        if best is None or c[0] < best[0]:
                            best = c
            if best is None:
                # an end poking a short way past the figure's own outline into the body, touching no other line:
                # trim it back to the outline (the stub left where an arm's edge runs on into the body)
                loose = min((seg_d(E, a, b) for o in others for a, b in segs_of([o], closed=False)), default=1e9) > touch
                if loose:
                    for a, b in segs_of(sil):
                        c = cross(N, E, a, b)
                        if c and 0.0 < c[0] < 1.0 and math.hypot(E[0] - c[1][0], E[1] - c[1][1]) < over:
                            if best is None or c[0] < best[0]:
                                best = c
            if best:
                ln[end] = best[1]
                continue
            # 2. an end that stops just short of another line: carry it on to meet it (a short reach only, so
            #    arm lines never get pulled up into the neck)
            near_out = min((seg_d(E, a, b) for a, b in segs_of(sil)), default=1e9)
            near_line = min((seg_d(E, a, b) for o in others for a, b in segs_of([o], closed=False)), default=1e9)
            if near_out <= touch or near_line <= touch:
                continue
            L_ = math.hypot(E[0] - N[0], E[1] - N[1]) or 1.0
            far = (E[0] + (E[0] - N[0]) / L_ * gap, E[1] + (E[1] - N[1]) / L_ * gap)
            hit = None
            for o in others:
                for a, b in segs_of([o], closed=False):
                    c = cross(E, far, a, b)
                    if c and 0.0 < c[0] <= 1.0 and (hit is None or c[0] < hit[0]):
                        hit = c
            if hit:
                if end == 0:
                    ln.insert(0, hit[1])
                else:
                    ln.append(hit[1])
    for li, i in zip(range(len(out)), idx):
        sh = shapes[i]
        ln = out[li]
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ln, ln[1:]))
        ends_ok = 0
        for E in (ln[0], ln[-1]):
            others = [o for oi, o in enumerate(out) if oi != li]
            if min((seg_d(E, a, b) for a, b in segs_of(sil)), default=1e9) <= touch or \
               min((seg_d(E, a, b) for o in others for a, b in segs_of([o], closed=False)), default=1e9) <= touch or \
               abs(math.hypot(E[0] - hd[0], E[1] - hd[1]) - hr) <= touch:
                ends_ok += 1
        if ends_ok == 0 and length < 0.6 * hr:          # a stub floating free: drop it
            shapes[i] = None
            continue
        if ln != lines[li]:
            shapes[i] = Shape(polygon(ln, closed=False), stroke=sh.stroke, width=sh.width, cap=sh.cap or "round", join="round")
    shapes[start:] = [sh for sh in shapes[start:] if sh is not None]


def _snap_ends(line, rings, maxd):
    """Run a line's loose ends on, straight ahead, to the outline when it stops short of it, so inner lines
    always meet the edge they come from instead of floating a little way off."""
    def hit(p, d):
        best = None
        for r in rings:
            for a, b in zip(r, r[1:] + r[:1]):
                ex, ey = b[0] - a[0], b[1] - a[1]
                den = d[0] * ey - d[1] * ex
                if abs(den) < 1e-9:
                    continue
                t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
                w = ((a[0] - p[0]) * d[1] - (a[1] - p[1]) * d[0]) / den
                if 0 < t <= maxd and 0 <= w <= 1 and (best is None or t < best):
                    best = t
        return None if best is None else (p[0] + d[0] * best, p[1] + d[1] * best)
    out = list(line)
    for end in (0, -1):
        p = out[end]
        nb = out[1] if end == 0 else out[-2]
        L = math.hypot(p[0] - nb[0], p[1] - nb[1]) or 1.0
        q = hit(p, ((p[0] - nb[0]) / L, (p[1] - nb[1]) / L))
        if q:
            if end == 0:
                out.insert(0, q)
            else:
                out.append(q)
    return out


def _open_clip(paths, region):
    """The parts of open polylines that lie inside a region (pyclipper open-path intersection)."""
    import pyclipper as pc
    if not region:
        return []
    SC = 1000.0
    c = pc.Pyclipper()
    for pth in paths:
        if len(pth) >= 2:
            c.AddPath([(int(x * SC), int(y * SC)) for x, y in pth], pc.PT_SUBJECT, False)
    for r in region:
        if len(r) >= 3:
            try:
                c.AddPath([(int(x * SC), int(y * SC)) for x, y in r], pc.PT_CLIP, True)
            except pc.ClipperException:
                pass
    try:
        tree = c.Execute2(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    except pc.ClipperException:
        return []
    return [[(x / SC, y / SC) for x, y in pth] for pth in pc.OpenPathsFromPolyTree(tree)]


def _inside_any(q, items):
    for bb, rs in items:
        if bb[0] <= q[0] <= bb[2] and bb[1] <= q[1] <= bb[3] and P._inside_rings(q, rs):
            return True
    return False


def _bbox(rings):
    xs = [p[0] for r in rings for p in r]
    ys = [p[1] for r in rings for p in r]
    return (min(xs), min(ys), max(xs), max(ys))


def _hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _circle(c, r, n=40):
    return [(c[0] + math.cos(math.tau * i / n) * r, c[1] + math.sin(math.tau * i / n) * r) for i in range(n)]


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _toward(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _ground(doc, k, gy, W):
    return
    doc.add("Background", Shape(rect(0, gy - 0.5, W, doc.height - gy + 1), fill=mix(k.bg, "#000000", 0.12)))


def dance(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    n = rng.randint(3, 4)
    figs = []
    poses = ["pop_bounce", "pop_shimmy", "pop_kick", "shrug", "pop_jump", "bow_dance", "goal", "dance", "crouch"]
    rng.shuffle(poses)
    figs = _row(doc, k, rng, gy, [(poses[i], 1 if i % 2 == 0 else -1) for i in range(n)], 1.0, gap=rng.uniform(7, 10))
    _marks(doc, k, rng, figs, density=0.55)
    _finish(doc, k, rng)
    return doc, _info("dance", k.cols, k.bg)


def solo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.92
    _ground(doc, k, gy, W)
    J = _fig(doc, k, rng, W * 0.5, gy, rng.choice(["pop_jump", "pop_kick", "pop_bounce", "leap"]), rng.choice((1, -1)),
             scale=1.15)
    _marks(doc, k, rng, J, density=0.75)
    _finish(doc, k, rng)
    return doc, _info("solo", k.cols, k.bg)


def _heart_path(cx, cy, r):
    pts = []
    for i in range(48):
        t = math.tau * i / 48
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    return polygon(pts + [pts[0]])


def heart(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    hc = [c for c in k.cols if c != k.bg]
    # the heart is lifted up between two friends who lean in under it, arms raised, hands on its sides
    u = k.u
    hr = u * rng.uniform(19, 22)
    hx = W * 0.5
    probe = None
    # the heart rides above their heads; each reaches up to it with the near arm, the far arm thrown up in joy
    hy = gy - 84 * u - hr * 0.35                      # low enough that the reaching hands really touch it
    off = hr * 0.8 + 25 * u
    pair = _build(rng)                                # a matched pair, so the heart sits level between them
    doc.add("Figures", Shape(_heart_path(hx, hy, hr), fill=hc[0] if hc[0] not in k.fig[:2] else hc[-1], stroke="#111111",
                             width=k.u * 2.4, join="round"))
    a = _fig(doc, k, rng, hx - off, gy, "lift_lean", 1, col=k.fig[0], bld=pair,
             reach={"f": (hx - hr * 0.78, hy + hr * 0.35)})
    b = _fig(doc, k, rng, hx + off, gy, "lift_lean", -1, col=k.fig[1 % len(k.fig)], bld=pair,
             reach={"f": (hx + hr * 0.78, hy + hr * 0.35)})
    _marks(doc, k, rng, [a, b], density=0.35)
    if LOOK.get("marks") == "confetti":               # sparkles round the heart instead of rays
        for dx, dy, r in ((-1.45, -1.1, 0.42), (1.5, -0.9, 0.3), (0.2, -1.7, 0.24)):
            _sparkle(doc, (hx + dx * hr, hy + dy * hr), r * hr, _spark_col(k) if r > 0.35 else k.ink)
    for i in range(0 if LOOK.get("marks") == "confetti" else 10):     # marks round the heart
        ang = math.tau * i / 10 - math.pi / 2
        r0, r1 = hr * 1.3, hr * 1.55
        doc.add("Marks", Shape(polygon([(hx + math.cos(ang) * r0, hy + math.sin(ang) * r0 * 0.95),
                                        (hx + math.cos(ang) * r1, hy + math.sin(ang) * r1 * 0.95)], closed=False),
                               stroke=(getattr(k, "mark", None) or ("#111111" if luminance(k.bg) > 0.3 else "#FFFFFF")), width=k.u * 1.6, cap="round"))
    _finish(doc, k, rng)
    return doc, _info("heart", k.cols, k.bg)


def line_up(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.94
    _ground(doc, k, gy, W)
    n = rng.randint(3, 4)
    figs = []
    figs = _row(doc, k, rng, gy, [(rng.choice(["pop_bounce", "pop_lift", "goal", "celebrate", "shrug"]), 1 if i % 2 else -1)
                                  for i in range(n)], 0.85, gap=rng.uniform(7, 10))
    _marks(doc, k, rng, figs, density=0.4)
    _finish(doc, k, rng)
    return doc, _info("line_up", k.cols, k.bg)


def duo(rng, W, H, pal=None):
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    _ground(doc, k, gy, W)
    # a high five: the two stand well apart, so their heads never clash, and lean in with one hand up high
    mx = W * 0.5
    sp = k.u * rng.uniform(28, 30)
    a = _fig(doc, k, rng, mx - sp, gy, "lean_in", 1, col=k.fig[0], reach={"f": (mx - k.u * 1.5, gy - k.u * 99)})
    b = _fig(doc, k, rng, mx + sp, gy, "lean_in", -1, col=k.fig[1 % len(k.fig)], reach={"f": (mx + k.u * 1.5, gy - k.u * 99)})
    # a burst fanning up from where the hands meet, clear of both hands; drawn before the other marks so
    # they keep out of its way
    U_ = a["_u"]
    top = min(a["f_hand"][1], b["f_hand"][1]) - AR * U_
    cx_ = (a["f_hand"][0] + b["f_hand"][0]) / 2
    items = [(_bbox(F["_sil"]), P._offset(F["_sil"], 2.0 * U_) or F["_sil"]) for F in (a, b)]
    pts_all = []
    if LOOK.get("marks") == "confetti":               # a sparkle over the high five instead of a ray burst
        _sparkle(doc, (cx_, top - 10 * k.u), 6.5 * k.u, _spark_col(k))
        _sparkle(doc, (cx_ - 9 * k.u, top - 4 * k.u), 3.0 * k.u, k.ink)
        _sparkle(doc, (cx_ + 9 * k.u, top - 5 * k.u), 3.0 * k.u, k.ink)
    for i in range(0 if LOOK.get("marks") == "confetti" else 7):
        ang = -math.pi / 2 + (i - 3) * 0.36
        r0, r1 = 6 * k.u, 12 * k.u
        seg = [(cx_ + math.cos(ang) * r0, top + math.sin(ang) * r0), (cx_ + math.cos(ang) * r1, top + math.sin(ang) * r1)]
        if any(_inside_any(q, [(_bbox(it[1]), it[1]) for it in items]) for q in _samples(seg)):
            continue
        pts_all += _samples(seg)
        doc.add("Marks", Shape(polygon(seg, closed=False), stroke=(getattr(k, "mark", None) or ("#111111" if luminance(k.bg) > 0.3 else "#FFFFFF")),
                               width=k.u * 1.6, cap="round"))
    doc.__dict__.setdefault("_mark_pts", []).extend(pts_all)
    _marks(doc, k, rng, [a, b], density=0.4)
    _finish(doc, k, rng)
    return doc, _info("duo", k.cols, k.bg)


def tower(rng, W, H, pal=None):
    """A figure holding another up above its head; marks round both."""
    doc, k = _new(rng, W, H)
    gy = H * 0.97
    d = rng.choice((1, -1))
    a = _fig(doc, k, rng, W * 0.5, gy, "pop_lift", d, col=k.fig[0], scale=0.98)
    hx = (a["f_hand"][0] + a["b_hand"][0]) / 2
    hy = min(a["f_hand"][1], a["b_hand"][1]) - a["_u"] * 26
    # the one held up flies flat across the lifter's hands, arms out ahead
    b = _fig(doc, k, rng, hx, hy, rng.choice(["pop_kick", "leap", "pop_jump"]), 1, col=k.fig[1 % len(k.fig)], scale=0.86,
             rot=-d * math.pi / 2 * rng.uniform(0.85, 1.0), at=(hx, hy))
    _marks(doc, k, rng, [a, b], density=0.55)
    _finish(doc, k, rng)
    return doc, _info("tower", k.cols, k.bg)


def hug(rng, W, H, pal=None):
    """Two figures in a hug, arms round each other."""
    doc, k = _new(rng, W, H)
    gy = H * 0.92
    cx = W * 0.5
    sc = 1.15
    u = k.u * sc
    # the one behind is drawn first; the one in front wraps both arms round its back, across its body
    # side by side, each with an arm over the other's shoulders and the other hand free
    sp = rng.uniform(15.5, 16.5) * u
    ja = _joints("stand", cx - sp, gy, u, 1)
    jb = _joints("stand", cx + sp, gy, u, -1)
    pair = _build(rng)
    pair["jit"] = 2
    b = _fig(doc, k, rng, cx + sp, gy, "hug_arm", -1, col=k.fig[1 % len(k.fig)], scale=sc, bld=pair)
    a = _fig(doc, k, rng, cx - sp, gy, "hug_arm", 1, col=k.fig[0], scale=sc, bld=pair)
    hx, hy = cx, gy - 98 * u
    doc.add("Front", Shape(_heart_path(hx, hy, 7 * u), fill=[c for c in k.cols if c != k.bg][-1], stroke="#111111", width=2.0 * u, join="round"))
    _marks(doc, k, rng, [a, b], density=0.5)
    _finish(doc, k, rng)
    return doc, _info("hug", k.cols, k.bg)


def _fit(doc, margin=0.05, floor=0.0):
    """Scale and centre everything (but the background) so the whole picture sits inside the frame with a margin.
    floor: the share of the height kept at the bottom for a floor band; the figures then stand right on it."""
    boxes = [sh.bbox() for name, shapes in doc.layers if name != "Background" for sh in shapes]
    if not boxes:
        return
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    W, H = doc.width, doc.height
    room_h = H * (1 - 2 * margin - floor)
    s = min(1.6, W * (1 - 2 * margin) / max(1e-6, x1 - x0), room_h / max(1e-6, y1 - y0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dx = W / 2 - cx
    if floor:                                        # bottom of the figures (not the marks) on the floor's top edge
        fb = [sh.bbox() for name, shapes in doc.layers if name == "Figures" for sh in shapes]
        fy1 = max(b[3] for b in fb) if fb else y1
        top = H * (1 - floor)
        dy = top + 1.5 - (cy + (fy1 - cy) * s)
    else:
        dy = H / 2 - cy
    for i, (name, shapes) in enumerate(doc.layers):
        if name == "Background":
            continue
        for j, sh in enumerate(shapes):
            shapes[j] = Shape(sh.path.scale(s, cx, cy).translate(dx, dy), sh.fill, sh.stroke, sh.width * s, sh.cap, sh.join,
                              sh.evenodd)


def _floor(doc, k, rng, frac):
    """A floor band in a contrasting colour, scattered with little black dots."""
    W, H = doc.width, doc.height
    y0 = H * (1 - frac)
    soft = LOOK.get("palette") == "soft"
    if soft:                                         # a floor from the figures' own soft colours, with round dots
        fc = rng.choice([c for c in k.cols if c != k.bg and abs(luminance(c) - luminance(k.bg)) > 0.08] or ["#FFFFFF"])
    else:
        fc = rng.choice(["#7B5BC4", "#5B4FCF", "#3A86D8", "#2BA84A", "#E85AA8"] if luminance(k.bg) > 0.3 else ["#FFD23F", "#FFFFFF"])
    if abs(luminance(fc) - luminance(k.bg)) < 0.08:
        fc = mix(fc, "#000000", 0.3)
    doc.add("Background", Shape(rect(0, y0, W, H - y0 + 1), fill=fc))
    step = H * 0.035
    y = y0 + step * 0.6
    row = 0
    while y < H:
        x = (step * 0.5 if row % 2 else 0) + rng.uniform(0, step * 0.3)
        while x < W:
            w_ = step * rng.uniform(0.28, 0.4)
            if soft:
                doc.add("Background", Shape(circle(x + w_ / 2, y + w_ / 2, w_ * 0.42), fill=k.ink if k.ink != k.bg else SOFT_INK))
                x += step * rng.uniform(0.85, 1.15)
                continue
            doc.add("Background", Shape(polygon([(x, y), (x + w_, y + rng.uniform(-0.5, 0.5)), (x + w_, y + w_ * 0.8), (x, y + w_ * 0.8)]),
                                        fill="#111111"))
            x += step * rng.uniform(0.85, 1.15)
        y += step * 0.8
        row += 1


def _frame(doc, k, rng):
    """A poster frame: a thick black line and a colour band just inside it."""
    W, H = doc.width, doc.height
    m = min(W, H) * 0.035
    band = [c for c in k.cols if c != k.bg]
    doc.add("Front", Shape(rect(m * 0.5, m * 0.5, W - m, H - m), stroke=rng.choice(band), width=m))
    line = SOFT_INK if LOOK.get("palette") == "soft" else "#111111"
    doc.add("Front", Shape(rect(m * 1.05, m * 1.05, W - m * 2.1, H - m * 2.1), stroke=line, width=m * 0.28))
    doc.add("Front", Shape(rect(m * 0.08, m * 0.08, W - m * 0.16, H - m * 0.16), stroke=line, width=m * 0.16))


def _finish(doc, k, rng, floor_ok=True):
    """Fit the picture, and sometimes stand it on a dotted floor and put it in a poster frame."""
    fl = 0.16 if (floor_ok and rng.random() < 0.45) else 0.0
    framed = rng.random() < 0.35
    _fit(doc, margin=0.08 if framed else 0.05, floor=fl)
    if fl:
        top = doc.height * (1 - fl)
        for i, (name, shapes) in enumerate(doc.layers):
            if name == "Marks":
                doc.layers[i] = (name, [sh for sh in shapes if sh.bbox()[3] < top - 2])
        _floor(doc, k, rng, fl)
    if framed:
        _frame(doc, k, rng)


def stack(rng, W, H, pal=None):
    """Columns of figures holding each other up: one stands with arms raised, the next balances on those hands
    upside down or crouched, and so on up; the columns differ in height."""
    doc, k = _new(rng, W, H)
    gy = H * 0.95
    cols_n = rng.choice([3, 4, 5])
    sc = 0.5
    figs, i_col = [], 0
    for c_ in range(cols_n):
        x = W * (0.5 + (c_ - (cols_n - 1) / 2) * 0.17)
        y = gy
        n = rng.randint(2, 4)
        for i in range(n):
            last = i == n - 1
            flip = (i % 2 == 1) and rng.random() < 0.75
            if flip:                                   # upside down, standing on its hands, legs splayed up
                pose = rng.choice(["handstand", "cartwheel", "pop_lift"])
                J = _fig(doc, k, rng, x, y, pose, rng.choice((1, -1)), col=k.fig[i_col % len(k.fig)], scale=sc,
                         rot=math.pi + rng.uniform(-0.1, 0.1), stand_on=y)
            else:
                pose = rng.choice(["celebrate", "reach_up", "pop_jump"]) if last else rng.choice(["pop_lift", "pop_lift", "squat"])
                J = _fig(doc, k, rng, x, y, pose, rng.choice((1, -1)), col=k.fig[i_col % len(k.fig)], scale=sc, stand_on=y)
            i_col += 1
            figs.append(J)
            top = min(v[1] for kk, v in J.items() if not kk.startswith("_") and kk != "neck") - LR * J["_u"]
            y = top + 2.5 * J["_u"]
            x += rng.uniform(-3, 3) * J["_u"]
    _marks(doc, k, rng, figs, density=0.45)
    _finish(doc, k, rng, floor_ok=False)
    return doc, _info("stack", k.cols, k.bg)


def _doodle_bits(doc, k, rng, avoid, col, u, x0=0, y0=0, x1=None, y1=None):
    """Fill the empty space with black doodles: zigzags, squiggles, dashes, crosses, spirals, bars, rings."""
    W, H = doc.width, doc.height
    x1 = W if x1 is None else x1
    y1 = H if y1 is None else y1
    cell = 16 * u
    w_ = 2.2 * u
    gy_ = y0 + cell * 0.5
    while gy_ < y1 - cell * 0.3:
        gx = x0 + cell * 0.5 + rng.uniform(-0.2, 0.2) * cell
        while gx < x1 - cell * 0.3:
            cx, cy = gx + rng.uniform(-0.15, 0.15) * cell, gy_ + rng.uniform(-0.15, 0.15) * cell
            r = cell * 0.38
            kind = rng.choice(["zig", "zig", "squig", "dash", "cross", "spiral", "bars", "ring", "squig"])
            ang = rng.choice([0, math.pi / 2]) + rng.uniform(-0.25, 0.25)
            ca, sa = math.cos(ang), math.sin(ang)
            T = lambda a, b: (cx + a * ca - b * sa, cy + a * sa + b * ca)
            strokes = []
            if kind == "zig":
                strokes = [[T(-r + 2 * r * j / 6, (r * 0.35) * (1 if j % 2 else -1)) for j in range(7)]]
            elif kind == "squig":
                strokes = [[T(-r + 2 * r * j / 16, r * 0.3 * math.sin(j * math.pi / 4)) for j in range(17)]]
            elif kind == "dash":
                strokes = [[T(-r + j * r * 0.55, 0), T(-r + j * r * 0.55 + r * 0.25, 0)] for j in range(4)]
            elif kind == "cross":
                strokes = [[T(-r * 0.4, -r * 0.4), T(r * 0.4, r * 0.4)], [T(-r * 0.4, r * 0.4), T(r * 0.4, -r * 0.4)]]
            elif kind == "spiral":
                strokes = [[T(math.cos(t) * r * t / 12, math.sin(t) * r * t / 12) for t in [j * 0.35 for j in range(35)]]]
            elif kind == "bars":
                strokes = [[T(-r * 0.6, -r * 0.5 + j * r * 0.33), T(r * 0.6, -r * 0.5 + j * r * 0.33)] for j in range(4)]
            else:
                strokes = [[T(math.cos(t) * r * 0.5, math.sin(t) * r * 0.5) for t in [j * math.tau / 20 for j in range(21)]]]
            pts_ = [q for st_ in strokes for q in st_]
            if not any(P._inside_rings(q, avoid) for q in pts_[::2]):
                for st_ in strokes:
                    path = smooth_open(st_) if kind in ("squig", "spiral", "ring") else polygon(st_, closed=False)
                    doc.add("Marks", Shape(path, stroke=col, width=w_, cap="round", join="round"))
            gx += cell
        gy_ += cell


def doodle(rng, W, H, pal=None):
    """Big figures drawn as thick coloured outlines only, every gap round them packed with black doodles -
    the busy hand-drawn poster look."""
    doc, k = _new(rng, W, H)
    doc.background = rng.choice(["#FBF7EE", "#FFFFFF", "#FFF4E0"])
    k.bg = doc.background
    line = rng.choice(["#E0262F", "#E0262F", "#1D70B8", "#2BA84A"])
    gy = H * 0.97
    n = rng.choice([1, 2])
    figs = []
    for i in range(n):
        x = W * (0.5 if n == 1 else (0.3 if i == 0 else 0.7))
        J = _fig(doc, k, rng, x, gy, rng.choice(["pop_bounce", "pop_jump", "pop_kick", "leap", "pop_shimmy"]), 1 if i == 0 else -1,
                 col=k.bg, scale=1.25 if n == 1 else 1.0)
        figs.append(J)
    # recolour the figures: a thick coloured outline with an inner black line, background inside
    fig_layer = doc.layer("Figures")
    for j, sh in enumerate(list(fig_layer)):
        fig_layer[j] = Shape(sh.path, fill=k.bg, stroke=line, width=sh.width * 1.25, join="round")
    _fit(doc, margin=0.07)
    # (re-read the figure outlines after fitting, so the doodles keep clear of them)
    avoid = []
    for sh in doc.layer("Figures"):
        from .core import subpaths
        rr = [r for r in subpaths(sh.path, 6) if len(r) > 2]
        avoid += P._offset([q if P._signed_area(q) > 0 else q[::-1] for q in rr], sh.width * 1.2)
    mfr = min(W, H) * 0.045
    _doodle_bits(doc, k, rng, avoid, "#111111", k.u * (1.25 if n == 1 else 1.0) * 0.65, x0=mfr, y0=mfr, x1=W - mfr, y1=H - mfr)
    _frame_doodle(doc, line)
    return doc, _info("doodle", [line, "#111111"], k.bg)


def _frame_doodle(doc, col):
    W, H = doc.width, doc.height
    m = min(W, H) * 0.025
    doc.add("Front", Shape(rect(m, m, W - 2 * m, H - 2 * m), stroke=col, width=m * 0.9))


def _row(doc, k, rng, gy, specs, sc, gap=5.0):
    """Stand figures side by side with one even gap between each pair (measured on their real outlines, arms
    and all), like a composed frieze rather than figures dropped at equal steps; _fit centres the row after."""
    import random as _r
    U = k.u * sc
    figs, prev, x = [], None, 0.0
    for i, (pose, d) in enumerate(specs):
        bld = _build(rng)
        seed = rng.randrange(1 << 30)
        x_ = x
        for _ in range(80):
            J = _joints(pose, x_, gy, U, d, None, bld, _r.Random(seed))
            qs = _quick_sil(J, U, bld)
            if prev is None or sum(P._signed_area(r) for r in P._clip(P._offset(qs, gap * U) or qs, prev, "and")) <= 0:
                break
            x_ += 1.5 * U
        F = _fig(doc, k, _r.Random(seed), x_, gy, pose, d, col=k.fig[i % len(k.fig)], scale=sc, bld=bld)
        figs.append(F)
        prev, x = qs, x_ + 20 * U
    return figs


def crowd(rng, W, H, pal=None):
    """An all-over crowd of small upright figures in mixed moves, fitted together like the poster crowds: every
    gap about the same width, and the gaps filled with action marks."""
    doc, k = _new(rng, W, H)
    poses = ["pop_bounce", "pop_shimmy", "pop_kick", "pop_step", "pop_jump", "leap", "dance", "stride", "hop", "wave",
             "shrug", "goal", "bow_dance", "celebrate", "crouch"]
    figs = _pack(doc, k, rng, W, H, rng.uniform(0.3, 0.36), poses, lambda: rng.uniform(-0.22, 0.22) if rng.random() > 0.08 else math.pi)
    _marks(doc, k, rng, figs, density=0.35)
    if rng.random() < 0.3:
        _frame(doc, k, rng)
    return doc, _info("crowd", k.cols, k.bg)


def _quick_sil(J, U, bld):
    """A cheap stand-in for a figure's silhouette (fat strokes, no rounding), for fitting figures together."""
    hd, sh, hp = J["head"], J["shoulder"], J["hip"]
    lines_ = [([hd], HEAD_R * U * bld["hs"]), ([sh, hp], 12.0 * U * bld["bw"])]
    for sd in ("b", "f"):
        lines_.append(([J[sd + "_sh"], J[sd + "_el"], J[sd + "_hand"]], AR * U * bld["lt"]))
        lines_.append(([J[sd + "_hp"], J[sd + "_kn"], J[sd + "_an"], J[sd + "_toe"]], LR * U * bld["lt"]))
    rs = [r if P._signed_area(r) > 0 else r[::-1] for r in _strokes(lines_, arc=1.0)]
    return P._clip(rs, [], "or")


def _turn(J, rot, at):
    c0 = _toward(J["shoulder"], J["hip"], 0.5)
    tx, ty = at
    ca, sa = math.cos(rot), math.sin(rot)
    out = dict(J)
    for key, v in J.items():
        if not key.startswith("_"):
            dx, dy = v[0] - c0[0], v[1] - c0[1]
            out[key] = (tx + dx * ca - dy * sa, ty + dx * sa + dy * ca)
    return out


def _pack(doc, k, rng, W, H, sc, poses, rot_fn, gap=5.5):
    """Fit figures together over the whole canvas with an even gap between them, the way the all-over posters
    are composed: walk a fine grid, and at each free spot try a few moves and turns until one fits snugly;
    then a second pass drops smaller figures into the holes left. Figures may run off the edges."""
    import random as _r
    U0 = k.u * sc
    gp = gap * U0
    placed = []                                       # (bbox, padded quick silhouette)
    figs = []
    def fits(qs):
        pad = P._offset(qs, gp) or qs
        bb = _bbox(pad)
        near = [r for b, rs in placed if _hit(bb, b) for r in rs]
        if near and sum(P._signed_area(r) for r in P._clip(pad, near, "and")) > (gp * gp * 0.2):
            return None
        return (_bbox(qs), qs)
    def attempt(x, y, s_, tries):
        for _ in range(tries):
            pose = rng.choice(poses)
            if rng.random() < 0.35:                    # an in-between of two moves, so no two crowds repeat
                other = rng.choice(poses)
                if other in FIG_POSES and pose in FIG_POSES:
                    pose = blend_pose(pose, other, rng.uniform(0.3, 0.7))
            d = rng.choice((1, -1))
            bld = _build(rng)
            seed = rng.randrange(1 << 30)
            U = U0 * s_
            J = _joints(pose, x, y, U, d, None, bld, _r.Random(seed))
            rot = rot_fn()
            J = _turn(J, rot, (x, y))
            qs = _quick_sil(J, U, bld)
            got = fits(qs)
            if got:
                # a colour none of its close neighbours has, so touching figures never melt together
                bb = _bbox(P._offset(qs, gp * 2.5) or qs)
                used = {F_["_col"] for (b_, _), F_ in zip(placed, figs) if _hit(bb, b_)}
                free = [c for c in k.fig if c not in used] or k.fig
                col = rng.choice(free)
                placed.append(got)
                F = _fig(doc, k, _r.Random(seed), x, y, pose, d, col=col,
                         scale=sc * s_, rot=rot, at=(x, y), bld=bld)
                F["_col"] = col
                figs.append(F)
                return True
        return False
    step = U0 * 22
    ny, nx = int(H / step) + 2, int(W / step) + 2
    order = [(i, j) for j in range(ny) for i in range(nx)]
    for i, j in order:
        x = (i + (0.5 if j % 2 else 0.0)) * step + rng.uniform(-0.2, 0.2) * step
        y = j * step + rng.uniform(-0.2, 0.2) * step
        attempt(x, y, rng.uniform(0.92, 1.08), 4)
    for _ in range(110):                              # fill the holes with smaller figures
        attempt(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 0.85), 2)
    return figs


_MOVES = ["pop_bounce", "pop_shimmy", "pop_kick", "pop_step", "pop_jump", "leap", "dance", "stride", "hop", "shrug", "bow_dance",
          "goal", "crouch", "lunge", "run", "cartwheel", "arch", "high_kick"]


def tumble(rng, W, H, pal=None):
    """A packed all-over picture of bigger figures tumbling at every angle, fitted together with even gaps and
    short action strokes in the gaps between them."""
    doc, k = _new(rng, W, H)
    figs = _pack(doc, k, rng, W, H, rng.uniform(0.4, 0.48), _MOVES, lambda: rng.uniform(-math.pi, math.pi))
    _marks(doc, k, rng, figs, density=0.35)
    if rng.random() < 0.25:
        _frame(doc, k, rng)
    return doc, _info("tumble", k.cols, k.bg)


def lines(rng, W, H, pal=None):
    """Black outline figures dancing across each other on a bright ground, with two or three big soft colour
    blobs behind them that the lines run over."""
    doc, k = _new(rng, W, H)
    bright = [c for c in k.cols if luminance(c) > 0.45] or ["#FFD23F"]
    k.bg = rng.choice(bright)
    k.ink, k.mark = "#111111", None
    doc.layers[0] = ("Background", [Shape(rect(0, 0, W, H), fill=k.bg)])
    others = [c for c in k.cols if c != k.bg and abs(luminance(c) - luminance(k.bg)) > 0.12] or ["#1D70B8", "#E63946"]
    n = rng.choice([3, 4, 5])
    sc = {3: 0.95, 4: 0.82, 5: 0.72}[n]
    figs = []
    for i in range(n):
        x = W * (0.12 + 0.76 * (i + 0.5) / n) + rng.uniform(-1, 1) * W * 0.03
        J = _fig(doc, k, rng, x, H * 0.93, rng.choice(_MOVES), rng.choice((1, -1)), scale=sc, line_only=True,
                 rot=rng.uniform(-0.3, 0.3))
        figs.append(J)
    for i in range(rng.choice([2, 3])):           # the colour blobs sit behind, loosely under some of the figures
        J = rng.choice(figs)
        cx, cy = _toward(J["shoulder"], J["hip"], rng.uniform(0.2, 0.9))
        doc.add("Background", Shape(blob(rng, cx + rng.uniform(-1, 1) * 12 * k.u, cy, k.u * rng.uniform(18, 28), n=7, wobble=0.4),
                                    fill=others[i % len(others)]))
    _marks(doc, k, rng, figs, density=0.55)
    _finish(doc, k, rng, floor_ok=False)
    return doc, _info("lines", k.cols, k.bg)


def chain(rng, W, H, pal=None):
    """A row of friends holding hands in a chain, the ones at the ends throwing their free arm up."""
    doc, k = _new(rng, W, H)
    gy = H * 0.9
    n = rng.choice([3, 4, 5])
    sc = min(0.9, W * 0.84 / n / (k.u * 60))
    U = k.u * sc
    step = 58 * U                                         # far enough apart that no one overlaps a neighbour
    x0 = W / 2 - step * (n - 1) / 2
    probe = _joints("lean_in", 0, gy, U, 1)
    hy = probe["shoulder"][1] + 21 * U                    # low enough that the joined arms hang nearly straight                    # hands meet a little below the shoulders
    figs = []
    for i in range(n):
        x = x0 + i * step
        reach = {}
        d = 1 if i % 2 == 0 else -1
        left, right = (x - step / 2 + AR * U * 0.35, hy), (x + step / 2 - AR * U * 0.35, hy)   # hands clasp in the middle
        # "f" is the arm on the side the figure faces
        if i > 0:
            reach["f" if d == -1 else "b"] = left
        if i < n - 1:
            reach["f" if d == 1 else "b"] = right
        pose = rng.choice(["lean_in", "pop_step", "pop_bounce"]) if 0 < i < n - 1 else "celebrate"
        figs.append(_fig(doc, k, rng, x, gy, pose, d, col=k.fig[i % len(k.fig)], scale=sc, reach=reach))
    _marks(doc, k, rng, figs, density=0.45)
    _finish(doc, k, rng)
    return doc, _info("chain", k.cols, k.bg)


def carry(rng, W, H, pal=None):
    """One friend carrying another on the shoulders, the one on top cheering with both arms up."""
    doc, k = _new(rng, W, H)
    gy = H * 0.95
    sc = 0.78
    U = k.u * sc
    x = W / 2
    pair = _build(rng)
    pair["jit"] = 3
    base = _joints("hold_up", x, gy, U, 1, None, pair)
    # the top figure sits with its hips just above the lower one's shoulders, legs down either side of the head
    top_probe = _joints("straddle", 0, 0, U, 1, None, pair)
    head_top = base["head"][1] - HEAD_R * U * pair["hs"]
    dy = (head_top - 4 * U) - top_probe["hip"][1]     # the seat sits just above the lower one's head
    top_knees = [(x + top_probe[sd + "_kn"][0], top_probe[sd + "_kn"][1] + dy) for sd in ("b", "f")]
    # the rider is drawn first, so the lower one's head and hands sit in front of the rider's legs
    b = _fig(doc, k, rng, x, dy, "straddle", 1, col=k.fig[1 % len(k.fig)], scale=sc, bld=pair)
    a = _fig(doc, k, rng, x, gy, "hold_up", 1, col=k.fig[0], scale=sc, bld=pair,
             reach={"b": top_knees[0], "f": top_knees[1]})
    _marks(doc, k, rng, [a, b], density=0.55)
    _finish(doc, k, rng)
    return doc, _info("carry", k.cols, k.bg)


GENERATORS = {"chain": chain, "carry": carry, "tumble": tumble, "lines": lines, "crowd": crowd, "stack": stack, "doodle": doodle, "tower": tower, "hug": hug, "dance": dance, "solo": solo, "heart": heart, "line_up": line_up, "duo": duo}


def _with_look(gen):
    """Each generator draws in the look chosen in the render params (Customize > Pop figures look)."""
    def run(rng, W, H, pal=None):
        from . import params
        tok = set_look(getattr(params.get(), "pop_look", "classic") or "classic")
        try:
            return gen(rng, W, H, pal)
        finally:
            _look.reset(tok)
    run.__name__ = gen.__name__
    return run


GENERATORS = {name: _with_look(g) for name, g in GENERATORS.items()}
