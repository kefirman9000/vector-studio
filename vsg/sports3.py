"""More sports vectors: playbook cards, coach's boards, basketball half-court plays, soccer formations, cone drills,
score bugs and scoreboards, game-day posters, tournament brackets, equipment icon sets, jersey templates, award badges,
stadium backgrounds, sports patterns, field close-ups, big-game party sets and fantasy draft boards.
All generic: no team, league or competition names, no real logos."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, star, smooth_closed, mix, shade, luminance
from .brand import Pen, _laurel, _ribbon, _shield_path
from . import plays as PL, techdigits as TD


class _Later:
    """A module imported the first time it's used (fields.py and sports.py load this file themselves)."""

    def __init__(self, name):
        self._name = name

    def __getattr__(self, k):
        import importlib
        return getattr(importlib.import_module("vsg." + self._name), k)


FD, SP = _Later("fields"), _Later("sports")
from .awards import _trophy, _medal

Y = PL.Y
TEAMS = [  # name, dark, main, second, light
    ("Navy and Orange", "#0B1F3A", "#F26B1D", "#FFFFFF", "#E8EEF6"),
    ("Red and Gold", "#3B0A0F", "#C8102E", "#F2C14E", "#FFF6E5"),
    ("Royal Blue and White", "#0A1E4E", "#1D4ED8", "#FFFFFF", "#EEF3FF"),
    ("Green and Gold", "#0D2B1D", "#1E7B3E", "#F2C14E", "#F1F8EE"),
    ("Purple and Gold", "#20113F", "#5B2A86", "#F2C14E", "#F6F0FF"),
    ("Black and Neon", "#0A0A0A", "#1F1F1F", "#C6FF00", "#F2F2F2"),
    ("Teal and Black", "#071A1C", "#0F8B8D", "#FFFFFF", "#E6F6F6"),
    ("Maroon and Silver", "#2A0A12", "#7B1E2B", "#C9CED8", "#F7F2F3"),
    ("Sky and Navy", "#0E2A47", "#5BB6F0", "#FFFFFF", "#EEF7FD"),
]
SPORT_KW = {"football": "american football", "basketball": "basketball", "soccer": "soccer", "hockey": "ice hockey",
            "volleyball": "volleyball", "tennis": "tennis"}


FIELD_STYLES = {"playbook_card", "coach_board", "bball_halfcourt", "soccer_formation", "cone_drill"}


def _info(style, subject, motifs, tags, colors, bg, kind="infographic", focus=None, short=None, size=None, must=None):
    size = size or ("design_elements" if style in FIELD_STYLES else "large_digital")
    return {"kind": kind, "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["sports", "sport", "game", "team", "competition"], "colors": [c for c in colors if c], "bg": bg,
            "size_class": size, "adobe_category": 18, "ss_categories": ["Sports/Recreation", "Signs/Symbols"],
            "themed": True, "noun": "", "focus_kw": focus or [], "short_subject": short or subject,
            "must": must or ["sports", "vector", "illustration"],
            # the whole title is ours (no generic infographic / background wording added on)
            "title_parts": (subject, [short or subject, (short or subject).split(",")[0]], subject[0].lower() + subject[1:] + ".")}


class F2:
    """Field metres -> canvas, with +u pointing UP the page (the offense attacks the top)."""

    def __init__(self, pen, cx, cy, k, lw, col):
        self.pen, self.cx, self.cy, self.k, self.lw, self.col, self.rot = pen, cx, cy, k, lw, col, False

    def to(self, u, v):
        return (self.cx + v * self.k, self.cy - u * self.k)

    def line(self, a, b, col=None, w=1.0):
        self.pen(Path().M(*self.to(*a)).L(*self.to(*b)), stroke=col or self.col, width=self.lw * w, cap="butt")

    def arc(self, u, v, r, a0, a1, col=None, w=1.0, n=60):
        P = [self.to(u + r * math.cos(a0 + (a1 - a0) * i / n), v + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
        p = Path().M(*P[0])
        for q in P[1:]:
            p.L(*q)
        self.pen(p, stroke=col or self.col, width=self.lw * w)


# ================================================================== 1. football playbook card
PB_LOOKS = {
    "turf": {"bg": "#1F5E2C", "field": "#2E7D32", "stripe": "#2A7330", "line": "#FFFFFF", "o": "#FFFFFF", "x": "#FFD166",
             "arrow": "#FFFFFF", "hot": "#FFD166", "los": "#4FC3F7", "card": "#0E2A14", "ink": "#FFFFFF"},
    "whiteboard": {"bg": "#D9DDE3", "field": "#FAFAFA", "line": "#9AA3AF", "o": "#1E3A8A", "x": "#DC2626", "arrow": "#111827",
                   "hot": "#DC2626", "los": "#2563EB", "card": "#1E3A8A", "ink": "#FFFFFF"},
    "chalk": {"bg": "#24382C", "field": "#2F4F3E", "line": "#8FA597", "o": "#F2F2EE", "x": "#FFE082", "arrow": "#F2F2EE",
              "hot": "#FFE082", "los": "#9AD1FF", "card": "#1B2B21", "ink": "#F2F2EE"},
    "blueprint": {"bg": "#0B2447", "field": "#123A6B", "line": "#5D8BC4", "o": "#FFFFFF", "x": "#FFB86B", "arrow": "#E5F2FF",
                  "hot": "#FFB86B", "los": "#7FDBFF", "card": "#081A33", "ink": "#FFFFFF"},
    "paper": {"bg": "#E9E2D0", "field": "#F7F3E8", "line": "#B9AF96", "o": "#1F2937", "x": "#B91C1C", "arrow": "#1F2937",
              "hot": "#B91C1C", "los": "#2563EB", "card": "#1F2937", "ink": "#F7F3E8"},
}


def _yard_window(pen, f, look, u_lo, u_hi, lo_yd_line, rng):
    """Field markings between u_lo and u_hi (metres from the line of scrimmage, +u up the page)."""
    hw = 160 * 0.3048 / 2                                        # half the field width (53 1/3 yd)
    for i, u in enumerate(_frange(u_lo, u_hi, 5 * Y)):          # turf stripes every 5 yards
        if look.get("stripe") and i % 2:
            P = [f.to(u, -hw), f.to(min(u + 5 * Y, u_hi), -hw), f.to(min(u + 5 * Y, u_hi), hw), f.to(u, hw)]
            pen(polygon(P), fill=look["stripe"])
    first = math.ceil(u_lo / Y)
    for yd in range(first, int(u_hi / Y) + 1):
        u = yd * Y
        line_no = lo_yd_line + yd
        if line_no % 5 == 0:
            f.line((u, -hw), (u, hw), w=1.0 if line_no % 10 else 1.3)
            if line_no % 10 == 0 and 0 < line_no < 100:
                n = line_no if line_no <= 50 else 100 - line_no
                for side in (-1, 1):
                    x, y = f.to(u, side * (hw - 12 * Y))
                    pen.text(str(n), x, y, 2 * Y * f.k, look["line"], None, 1.6)
        for v in (-hw + 0.6, hw - 0.6, -3.08 * Y, 3.08 * Y):     # sideline ticks and the hash marks
            f.line((u, v - 0.5), (u, v + 0.5), w=0.8)
    f.line((u_lo, -hw), (u_hi, -hw), w=1.6)
    f.line((u_lo, hw), (u_hi, hw), w=1.6)


def _frange(a, b, step):
    out, x = [], a
    while x < b:
        out.append(x)
        x += step
    return out


def playbook_card(rng, W, H, pal):
    lk = rng.choice(list(PB_LOOKS))
    look = PB_LOOKS[lk]
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    m = min(W, H)
    pad = m * 0.05
    band = m * 0.12                                              # header with the play's name
    fx0, fy0, fw, fh = pad, pad + band, W - 2 * pad, H - 2 * pad - band
    pen(rounded_rect(fx0, fy0, fw, fh, m * 0.015), fill=look["field"])
    hw = 160 * 0.3048 / 2
    k = fw / (2 * hw + 4)
    span = fh / k                                                # metres shown along the field
    back = min(14 * Y, span * 0.32)
    cx, los_y = fx0 + fw / 2, fy0 + fh - back * k
    f = F2(pen, cx, los_y, k, max(1.0, m * 0.0018), look["line"])
    los_line = rng.randint(20, 75)
    _yard_window(pen, f, look, -back + 0.3, span - back - 0.3, los_line, rng)
    if rng.random() < 0.5:                                       # the first-down line, 10 yards on
        f.line((10 * Y, -hw), (10 * Y, hw), col="#FFD54F", w=1.6)
    ink = PL.Ink(f, look, m * 0.045, 0.62 * Y)
    name, form = PL.football(ink, rng, 109.7, 2 * hw, yards=0.0)
    # header
    pen(rounded_rect(pad, pad, W - 2 * pad, band * 0.82, m * 0.015), fill=look["card"])
    pen.text(name.upper(), pad + (W - 2 * pad) * 0.36, pad + band * 0.41, band * 0.34, look["ink"], (W - 2 * pad) * 0.62, 1.8, role="heading")
    tag = f"{form.upper()}    PLAY {rng.randint(10, 99)}"
    pen.text(tag, pad + (W - 2 * pad) * 0.83, pad + band * 0.41, band * 0.16, mix(look["ink"], look["card"], 0.25), (W - 2 * pad) * 0.3, 1.5)
    lname = {"turf": "Turf Green", "whiteboard": "Whiteboard", "chalk": "Chalkboard", "blueprint": "Blueprint", "paper": "Paper"}[lk]
    subj = f"American Football Playbook Card, {name} Play from {form} with Routes and Blocking, {lname} Coaching Diagram"
    return doc, _info("playbook_card", subj, ["playbook", name.lower(), form.lower(), "routes", "line of scrimmage"],
                      ["american football", "playbook", "play diagram", "football play", "coaching", "offense", "defense",
                       "routes", "formation", "quarterback", "receiver", "strategy", "x and o", lname.lower()],
                      [look["bg"], look["field"], look["o"], look["x"]], look["bg"],
                      focus=["football play", "playbook", name.lower()], short=f"Football {name} Play Diagram")


# ================================================================== 2. coach's board
def coach_board(rng, W, H, pal):
    kind = rng.choice(["chalk", "whiteboard", "blackboard", "cork"])
    frame, surf, look = {
        "chalk": ("#6D4C2F", "#2F4F3E", FD.LOOKS["chalk"]),
        "whiteboard": ("#B8BEC6", "#FAFAFA", FD.LOOKS["whiteboard"]),
        "blackboard": ("#5A3E2B", "#1E2326", dict(FD.LOOKS["chalk"], bg="#1E2326", field="#1E2326")),
        "cork": ("#7A5B3A", "#2E7D32", dict(FD.LOOKS["chalk"], bg="#2E7D32", field="#2E7D32", line="#E8F5E9")),
    }[kind]
    wall = rng.choice(["#E7E1D6", "#D8DEE6", "#2B2B2B", "#EDE7DC"])
    doc = Doc(W, H, wall)
    pen = Pen(doc)
    m = min(W, H)
    bx, by, bw, bh = m * 0.05, m * 0.06, W - m * 0.1, H - m * 0.16
    pen(rounded_rect(bx - m * 0.02, by - m * 0.02, bw + m * 0.04, bh + m * 0.04, m * 0.02), fill=frame)
    pen(rect(bx, by, bw, bh), fill=surf)
    look = dict(look, bg=surf, field=surf)
    sport = rng.choice(["football", "basketball", "soccer", "soccer", "hockey", "volleyball"])
    header = rng.random() < 0.55
    top = by + (m * 0.11 if header else m * 0.03)
    fo = FD._draw(pen, rng, sport, bx + m * 0.04, top, bw - m * 0.08, by + bh - m * 0.03 - top, look, True)
    name, detail = fo.play
    if header:
        pen.text(rng.choice(["GAME PLAN", "PLAYBOOK", "TACTICS", name.upper()]), W / 2, by + m * 0.065, m * 0.045,
                 look["line"], bw * 0.6, 1.8, role="heading")
    tray_y = by + bh + m * 0.025                                 # the tray with markers / chalk and an eraser
    pen(rounded_rect(bx + bw * 0.1, tray_y, bw * 0.8, m * 0.025, m * 0.008), fill=shade(frame, -0.15))
    for i, c in enumerate(["#DC2626", "#1D4ED8", "#111827"] if kind == "whiteboard" else ["#F2F2EE", "#FFE082", "#F2F2EE"]):
        x = bx + bw * (0.18 + i * 0.07)
        pen(rounded_rect(x, tray_y - m * 0.012, m * 0.07, m * 0.018, m * 0.008), fill=c if kind == "whiteboard" else c)
    pen(rounded_rect(bx + bw * 0.62, tray_y - m * 0.03, m * 0.11, m * 0.035, m * 0.006), fill="#37474F")
    pen(rect(bx + bw * 0.62, tray_y - m * 0.006, m * 0.11, m * 0.012), fill="#9E9E9E")
    sn = SPORT_KW[sport].title()
    lname = {"chalk": "Chalkboard", "whiteboard": "Whiteboard", "blackboard": "Blackboard", "cork": "Green Board"}[kind]
    subj = f"Coach's {lname} with {sn} {name} Play Diagram, Hand Drawn Tactics and Game Plan"
    return doc, _info("coach_board", subj, ["tactics board", name.lower(), "x and o", lname.lower()],
                      [SPORT_KW[sport], "tactics", "game plan", "strategy", "coach", "coaching", "playbook", "board", "chalk",
                       "whiteboard", "teamwork", "planning", "business strategy", "plan"], [wall, frame, surf], wall,
                      focus=["game plan", "tactics board", SPORT_KW[sport] + " play"], short=f"{sn} Tactics Board")


# ================================================================== 3. basketball half court
HC_LOOKS = [("Hardwood", "#C98F55", "#D9A066", "#FFFFFF", {"o": "#FFFFFF", "x": "#1F2937", "arrow": "#1F2937", "hot": "#C62828"}),
            ("Navy Court", "#0E2A47", "#14365A", "#E5F2FF", {"o": "#FFD166", "x": "#9AD1FF", "arrow": "#FFFFFF", "hot": "#FFD166"}),
            ("Whiteboard", "#E5E7EB", "#FAFAFA", "#1E3A8A", {"o": "#1E3A8A", "x": "#DC2626", "arrow": "#111827", "hot": "#DC2626"}),
            ("Chalkboard", "#24382C", "#2F4F3E", "#DDE6DF", {"o": "#F2F2EE", "x": "#FFE082", "arrow": "#F2F2EE", "hot": "#FFE082"}),
            ("Orange Court", "#3A1F0F", "#E07A3F", "#FFFFFF", {"o": "#FFFFFF", "x": "#1F2937", "arrow": "#FFFFFF", "hot": "#FFE082"})]


def bball_halfcourt(rng, W, H, pal):
    lname, bg, court, line, cols = rng.choice(HC_LOOKS)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    L, Wd = 28.0, 15.0
    k = min((W - m * 0.16) / (Wd + 1.6), (H - m * 0.16) / (L / 2 + 1.6))
    cx, cy = W / 2, H / 2 + (L / 4) * k                          # half court: u from 0 (half line) to 14 (baseline)
    f = F2(pen, cx, cy, k, max(1.0, m * 0.0028), line)
    P = [f.to(-0.8, -Wd / 2 - 0.8), f.to(14.8, -Wd / 2 - 0.8), f.to(14.8, Wd / 2 + 0.8), f.to(-0.8, Wd / 2 + 0.8)]
    pen(polygon(P), fill=shade(court, -0.08))
    P = [f.to(0, -Wd / 2), f.to(14, -Wd / 2), f.to(14, Wd / 2), f.to(0, Wd / 2)]
    pen(polygon(P), fill=court)
    if lname == "Hardwood":                                      # floor boards
        for i in range(1, 30):
            v = -Wd / 2 + i * Wd / 30
            f.line((0, v), (14, v), col=shade(court, -0.06), w=0.6)
    bx = 14 - 1.575
    key = [f.to(14, -2.45), f.to(14 - 5.8, -2.45), f.to(14 - 5.8, 2.45), f.to(14, 2.45)]
    pen(polygon(key), fill=mix(court, cols["hot"], 0.25))
    pen(polygon(key + [key[0]]), stroke=line, width=f.lw, join="miter")
    for a, b in (((0, -Wd / 2), (14, -Wd / 2)), ((14, -Wd / 2), (14, Wd / 2)), ((14, Wd / 2), (0, Wd / 2)), ((0, Wd / 2), (0, -Wd / 2))):
        f.line(a, b, w=1.3)
    f.arc(14 - 5.8, 0, 1.8, math.pi / 2, 3 * math.pi / 2)        # free-throw circle (top half, away from the basket)
    f.arc(0, 0, 1.8, -math.pi / 2, math.pi / 2)                  # centre circle (the half we see)
    corner_u = bx - math.sqrt(6.75 ** 2 - 6.6 ** 2)
    f.line((14, -6.6), (corner_u, -6.6))
    f.line((14, 6.6), (corner_u, 6.6))
    a0 = abs(math.atan2(6.6, corner_u - bx))                     # where the arc meets the corner lines
    f.arc(bx, 0, 6.75, a0, 2 * math.pi - a0, n=120)              # through pi: the side facing half court
    f.arc(bx, 0, 1.25, math.pi / 2, 3 * math.pi / 2)             # restricted area
    f.line((14 - 1.2, -0.9), (14 - 1.2, 0.9), w=1.6)             # backboard
    x, y = f.to(bx, 0)
    pen(circle(x, y, 0.225 * k), stroke=cols["hot"], width=f.lw * 1.2)
    look = {"o": cols["o"], "x": cols["x"], "arrow": cols["arrow"], "hot": cols["hot"], "bg": court, "field": court}
    ink = PL.Ink(f, look, m * 0.05, 0.5)
    name, _ = PL.basketball(ink, rng, L, Wd)
    subj = f"Basketball Half Court {name} Play Diagram, {lname} Coaching Board with Numbered Players, Passes and Screens"
    return doc, _info("bball_halfcourt", subj, ["half court", name.lower(), "screen", "pass"],
                      ["basketball", "basketball play", "half court", "play diagram", "coaching", "offense", "pick and roll",
                       "playbook", "strategy", "screen", "court", "hoop", lname.lower()], [bg, court, line], bg,
                      focus=["basketball play", name.lower(), "half court"], short=f"Basketball {name} Play")


# ================================================================== 4. soccer formation lineup
POS = {"4-3-3": ["LB", "CB", "CB", "RB", "CM", "CDM", "CM", "LW", "ST", "RW"],
       "4-4-2": ["LB", "CB", "CB", "RB", "LM", "CM", "CM", "RM", "ST", "ST"],
       "4-2-3-1": ["LB", "CB", "CB", "RB", "CDM", "CDM", "LW", "CAM", "RW", "ST"],
       "3-5-2": ["CB", "CB", "CB", "LWB", "CM", "CDM", "CM", "RWB", "ST", "ST"]}
NUMS = {"4-3-3": [3, 4, 5, 2, 8, 6, 10, 11, 9, 7], "4-4-2": [3, 4, 5, 2, 11, 8, 6, 7, 9, 10],
        "4-2-3-1": [3, 4, 5, 2, 6, 8, 11, 10, 7, 9], "3-5-2": [4, 5, 6, 3, 8, 6, 10, 2, 9, 11]}


def soccer_formation(rng, W, H, pal):
    lk = rng.choice(["real", "minimal", "night", "pastel", "chalk", "whiteboard"])
    look = FD.LOOKS[lk]
    team = rng.choice(TEAMS)
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    m = min(W, H)
    form = rng.choice(list(PL.SOCCER_FORM))
    two = rng.random() < 0.35
    fo = FD._draw(pen, rng, "soccer", m * 0.05, m * 0.12, W - m * 0.1, H - m * 0.17, look, False)
    L, Wd = 105.0, 68.0
    r = min(m * 0.03, 2.2 * fo.k)
    shirt, num = team[2], team[3]
    if luminance(shirt) > 0.85:
        shirt, num = team[1], team[3]

    def player(u, v, n, pos_, col, ncol, label=True):
        x, y = fo.to(u, v)
        pen(circle(x, y, r * 1.12), fill="#FFFFFF" if luminance(col) < 0.8 else "#1F2937")
        pen(circle(x, y, r), fill=col)
        pen.text(str(n), x, y, r * 0.9, ncol, r * 1.5, 1.8)
        if label:
            pen.text(pos_, x, y + r * 1.75, r * 0.55, look["line"], r * 3, 1.5)
    pts = [(u * (0.5 if two else 1) - (L * 0.25 if two else 0) + (0 if two else 4), v * Wd / 68) for u, v in PL.SOCCER_FORM[form]]
    player(-L / 2 + 4, 0, 1, "GK", "#F2C14E" if shirt != "#F2C14E" else "#2E7D32", "#111111")
    for (u, v), p_, n in zip(pts, POS[form], NUMS[form]):
        player(u, v, n, p_, shirt, num, not two)
    other = None
    if two:
        other = rng.choice([f for f in PL.SOCCER_FORM if f != form] or [form])
        oc = rng.choice([t for t in TEAMS if t != team])
        for (u, v), n in zip(PL.SOCCER_FORM[other], NUMS[other]):
            player(-(u * 0.5 - L * 0.25), -v * Wd / 68, n, "", oc[1] if luminance(oc[1]) < 0.85 else oc[2], "#FFFFFF", False)
        player(L / 2 - 4, 0, 1, "GK", "#9C27B0", "#FFFFFF", False)
    title = f"{form}  vs  {other}" if two else f"FORMATION {form}"
    pen.text(title, W / 2, m * 0.07, m * 0.045, "#FFFFFF" if luminance(look["bg"]) < 0.5 else "#111827", W * 0.7, 1.8, role="heading")
    subj = (f"Soccer {form} Versus {other} Formations on a Football Pitch, Team Lineup Tactics Diagram" if two else
            f"Soccer {form} Formation Lineup on a Football Pitch with Numbered Players and Positions")
    return doc, _info("soccer_formation", subj, [f"{form} formation", "lineup", "pitch", "numbered players"],
                      ["soccer", "football", "formation", form, "lineup", "tactics", "team", "pitch", "positions", "coaching",
                       "strategy", "starting eleven", "goalkeeper", "striker", "defender", "midfielder"],
                      [look["bg"], shirt], look["bg"], focus=["soccer formation", form, "lineup"], short=f"Soccer {form} Formation")


# ================================================================== 5. cone / agility drills
def cone_drill(rng, W, H, pal):
    surf_name, bg, surf, line, ink, cone = rng.choice([
        ("Turf", "#1F5E2C", "#2E7D32", "#FFFFFF", "#FFFFFF", "#FF7A1A"),
        ("Whiteboard", "#D9DDE3", "#FAFAFA", "#9AA3AF", "#111827", "#F97316"),
        ("Court", "#3A1F0F", "#D9A066", "#FFFFFF", "#1F2937", "#F97316"),
        ("Blueprint", "#0B2447", "#123A6B", "#5D8BC4", "#FFFFFF", "#FFB86B"),
        ("Ice", "#C9D6E0", "#F4F8FB", "#9FB3C2", "#1E3A8A", "#F97316")])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    pad = m * 0.06
    pen(rounded_rect(pad, pad, W - 2 * pad, H - 2 * pad, m * 0.02), fill=surf)
    if surf_name == "Turf":
        n = 10
        for i in range(0, n, 2):
            pen(rect(pad + (W - 2 * pad) * i / n, pad, (W - 2 * pad) / n, H - 2 * pad), fill=shade(surf, -0.05))
    drill = rng.choice(["T-Drill", "Slalom", "Box Drill", "Agility Ladder", "Shuttle Run", "Figure Eight"])
    cx, cy = W / 2, H / 2 + m * 0.03
    s = m * 0.32
    look = {"o": ink, "x": ink, "arrow": ink, "hot": cone, "bg": surf, "field": surf}

    class Flat:                                                   # pixel coordinates for the drawing helpers
        k = 1.0

        def __init__(self):
            self.pen = pen

        def to(self, u, v):
            return (u, v)
    fl = Flat()
    ink_ = PL.Ink(fl, look, m * 0.05)

    def cone_at(x, y, c=cone):
        h = m * 0.045
        pen(polygon([(x - h * 0.5, y + h * 0.4), (x, y - h * 0.6), (x + h * 0.5, y + h * 0.4)]), fill=c)
        pen(rect(x - h * 0.6, y + h * 0.35, h * 1.2, h * 0.16), fill=shade(c, -0.25))
        pen(polygon([(x - h * 0.27, y - h * 0.05), (x + h * 0.27, y - h * 0.05), (x + h * 0.33, y + h * 0.08), (x - h * 0.33, y + h * 0.08)]),
            fill="#FFFFFF")
    pts = []
    if drill == "T-Drill":
        A, B, C, D = (cx, cy + s * 0.8), (cx, cy - s * 0.4), (cx - s * 0.9, cy - s * 0.4), (cx + s * 0.9, cy - s * 0.4)
        for p in (A, B, C, D):
            cone_at(*p)
        ink_.run([(A[0] - m * 0.03, A[1] - m * 0.03), (B[0] - m * 0.03, B[1] + m * 0.03)], smooth=False)
        ink_.run([(B[0] - m * 0.04, B[1] - m * 0.02), (C[0] + m * 0.04, C[1] - m * 0.02)], kind="dashed", smooth=False)
        ink_.run([(C[0] + m * 0.04, C[1] + m * 0.03), (D[0] - m * 0.04, D[1] + m * 0.03)], kind="dashed", smooth=False)
        ink_.run([(D[0] - m * 0.04, D[1] - m * 0.05), (B[0] + m * 0.04, B[1] - m * 0.05)], kind="dashed", smooth=False)
        ink_.run([(B[0] + m * 0.03, B[1] + m * 0.04), (A[0] + m * 0.03, A[1] - m * 0.04)], smooth=False)
        pts = [A]
        legend = "sprint   shuffle   backpedal"
    elif drill == "Slalom":
        n = rng.randint(6, 8)
        xs = [cx - s * 1.3 + 2.6 * s * i / (n - 1) for i in range(n)]
        for x in xs:
            cone_at(x, cy)
        path = [(xs[0] - s * 0.35, cy + s * 0.3)] + [(x, cy + (s * 0.22 if i % 2 else -s * 0.22)) for i, x in enumerate(xs)] + [(xs[-1] + s * 0.35, cy)]
        ink_.run(path, kind="zigzag" if rng.random() < 0.4 else "solid")
        pts = [path[0]]
        legend = "weave through the cones"
    elif drill == "Box Drill":
        corners = [(cx - s * 0.7, cy + s * 0.6), (cx - s * 0.7, cy - s * 0.6), (cx + s * 0.7, cy - s * 0.6), (cx + s * 0.7, cy + s * 0.6)]
        for p in corners:
            cone_at(*p)
        kinds = ["solid", "dashed", "solid", "dashed"]
        for i in range(4):
            a, b = corners[i], corners[(i + 1) % 4]
            ink_.run([_lerp(a, b, 0.12), _lerp(a, b, 0.88)], kind=kinds[i], smooth=False)
        pts = [corners[0]]
        legend = "sprint   shuffle   backpedal   shuffle"
    elif drill == "Agility Ladder":
        n = 10
        lx0, lw_, lh = cx - s * 1.3, 2.6 * s / n, s * 0.32
        for i in range(n + 1):
            x = lx0 + i * lw_
            pen(Path().M(x, cy - lh / 2).L(x, cy + lh / 2), stroke=cone, width=m * 0.006)
        for y in (cy - lh / 2, cy + lh / 2):
            pen(Path().M(lx0, y).L(lx0 + n * lw_, y), stroke=cone, width=m * 0.006)
        path = [(lx0 - s * 0.25, cy)] + [(lx0 + (i + 0.5) * lw_, cy + (lh * 0.18 if i % 2 else -lh * 0.18)) for i in range(n)] + [(lx0 + n * lw_ + s * 0.25, cy)]
        ink_.run(path)
        cone_at(lx0 - s * 0.45, cy)
        cone_at(lx0 + n * lw_ + s * 0.45, cy)
        pts = [path[0]]
        legend = "quick feet: two in, two out"
    elif drill == "Shuttle Run":
        xs = [cx - s * 1.1, cx, cx + s * 1.1]
        for x in xs:
            cone_at(x, cy)
        y1, y2, y3 = cy - s * 0.25, cy + s * 0.05, cy + s * 0.35
        ink_.run([(xs[1], y1), (xs[2] - m * 0.03, y1)], smooth=False)
        ink_.run([(xs[2] - m * 0.03, y2), (xs[0] + m * 0.03, y2)], smooth=False)
        ink_.run([(xs[0] + m * 0.03, y3), (xs[2] + s * 0.2, y3)], smooth=False)
        pts = [(xs[1], y1)]
        legend = "5 - 10 - 5 yards"
    else:                                                         # figure eight
        A, B = (cx - s * 0.6, cy), (cx + s * 0.6, cy)
        cone_at(*A)
        cone_at(*B)
        R = s * 0.45
        P = [(cx + math.sin(t) * s * 1.05, cy + math.sin(2 * t) * R * 0.9) for t in [i / 40 * math.tau for i in range(38)]]
        ink_.run(P)
        pts = [P[0]]
        legend = "around and through, both ways"
    ink_.o(*pts[0], label="S" if rng.random() < 0.5 else None)
    pen.text(drill.upper(), W / 2, pad + m * 0.08, m * 0.05, ink, W * 0.6, 1.8, role="heading")
    pen.text(legend.upper(), W / 2, H - pad - m * 0.06, m * 0.022, mix(ink, surf, 0.3), W * 0.7, 1.5)
    subj = f"{drill} Agility Cone Drill Diagram on {surf_name}, Sports Training Plan with Cones and Running Path"
    return doc, _info("cone_drill", subj, [drill.lower(), "cones", "drill", "running path"],
                      ["agility", "drill", "training", "cones", "practice", "coaching", "fitness", "speed", "footwork",
                       "conditioning", "workout", "athlete", "soccer training", "football training", surf_name.lower()],
                      [bg, surf, cone], bg, focus=["agility drill", drill.lower(), "cone drill"], short=f"{drill} Cone Drill")


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ================================================================== 6. score bugs and scoreboards
def score_bug(rng, W, H, pal):
    a, b = rng.sample(TEAMS, 2)
    kind = rng.choice(["bar", "bar", "led", "lower_third"])
    bg = rng.choice(["#0B0F19", "#111827", "#1A1A2E", "#0E2A47"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    sa, sb = rng.randint(0, 35), rng.randint(0, 35)
    period = rng.choice(["Q1", "Q2", "Q3", "Q4", "1ST", "2ND", "HT", "OT"])
    clock = f"{rng.randint(0, 14):02d}:{rng.randint(0, 59):02d}"
    names = rng.choice([("HOME", "AWAY"), ("HOME", "GUEST"), ("TEAM A", "TEAM B"), ("HOM", "AWY")])
    # a soft night-arena backdrop so the overlay isn't floating in an empty frame: a glow from above, out-of-focus
    # floodlight bokeh along the top, and a hint of the pitch along the bottom
    glow = mix(bg, rng.choice([a[1], b[1], "#3B82F6", "#7C3AED"]), 0.5)
    for k in range(72):
        pen(rect(0, H * k / 72, W, H / 72 + 1), fill=mix(glow, bg, min(1.0, k / 48)))
    pitch = rng.choice(["#14532D", "#1E3A8A", "#7C2D12", "#3F3F46"])
    for k in range(8):
        pen(rect(0, H * (0.82 + 0.0225 * k), W, H * 0.023 + 1), fill=mix(bg, pitch, 0.2 + 0.07 * k))
    for _ in range(26):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H * 0.35), m * rng.uniform(0.02, 0.07)
        pen(circle(x, y, r), fill=mix(mix(glow, bg, 0.4), "#FFFFFF", rng.uniform(0.03, 0.09)))
    if kind == "led":
        pw, ph = W * 0.84, H * 0.62
        x0, y0 = (W - pw) / 2, (H - ph) / 2
        pen(rounded_rect(x0 - m * 0.015, y0 - m * 0.015, pw + m * 0.03, ph + m * 0.03, m * 0.02), fill="#2B2F36")
        pen(rect(x0, y0, pw, ph), fill="#050505")
        for i, nm in enumerate(names):
            cx = x0 + pw * (0.22 if i == 0 else 0.78)
            pen.text(nm, cx, y0 + ph * 0.16, ph * 0.08, "#FFFFFF", pw * 0.3, 1.8, role="heading")
            TD.draw(doc, "Digits", f"{(sa, sb)[i]:02d}", cx, y0 + ph * 0.48, ph * 0.36, "#FF3B30" if i == 0 else "#FFC107", "#050505",
                    "segment", rng, False, True)
        pen.text(period, x0 + pw / 2, y0 + ph * 0.2, ph * 0.08, "#9AD1FF", pw * 0.2, 1.8)
        TD.draw(doc, "Digits", clock.replace(":", ""), x0 + pw / 2, y0 + ph * 0.78, ph * 0.18, "#39FF14", "#050505", "segment", rng, False, True)
        for side in (0.36, 0.64):                                  # possession / timeout lights
            for k in range(3):
                pen(circle(x0 + pw * side + (k - 1) * pw * 0.025, y0 + ph * 0.86, ph * 0.015), fill="#FFC107" if k < 2 else "#3A3A3A")
        what = "LED Stadium Scoreboard"
    else:
        bw = W * (0.86 if kind == "bar" else 0.62)
        bh = min(m * 0.2, bw * 0.11)
        x0 = (W - bw) / 2 if kind == "bar" else W * 0.06
        y0 = H * (0.5 if kind == "bar" else 0.8) - bh / 2
        if kind == "lower_third":
            pen(rect(0, y0 - bh * 0.8, W, bh * 2.6), fill=mix(bg, "#000000", 0.4))
        segs = [(0.0, 0.08, a[2]), (0.08, 0.3, a[1]), (0.6, 0.82, b[1]), (0.82, 0.9, b[2]), (0.9, 1.0, "#0A0A0A")]
        pen(rounded_rect(x0, y0, bw, bh, bh * 0.15), fill="#0A0A0A")
        for s0, s1, c in segs:
            pen(rect(x0 + bw * s0, y0, bw * (s1 - s0) + 1, bh), fill=c)
        pen(rect(x0 + bw * 0.3, y0, bw * 0.3, bh), fill="#F4F4F5")
        pen.text(names[0], x0 + bw * 0.19, y0 + bh / 2, bh * 0.36, "#FFFFFF", bw * 0.2, 1.8, role="heading")
        pen.text(names[1], x0 + bw * 0.71, y0 + bh / 2, bh * 0.36, "#FFFFFF", bw * 0.2, 1.8, role="heading")
        pen.text(str(sa), x0 + bw * 0.35, y0 + bh / 2, bh * 0.5, "#111111", bw * 0.08, 1.9, role="heading")
        pen.text(str(sb), x0 + bw * 0.55, y0 + bh / 2, bh * 0.5, "#111111", bw * 0.08, 1.9, role="heading")
        pen.text(period, x0 + bw * 0.45, y0 + bh * 0.34, bh * 0.22, "#6B7280", bw * 0.08, 1.6)
        mm, ss = clock.split(":")                                  # the colon drawn as two dots (fonts leave it blank)
        cxk, cyk, hk = x0 + bw * 0.45, y0 + bh * 0.7, bh * 0.22
        pen.text(mm, cxk - hk * 0.95, cyk, hk, "#111111", bw * 0.05, 1.6)
        pen.text(ss, cxk + hk * 0.95, cyk, hk, "#111111", bw * 0.05, 1.6)
        for dy in (-0.2, 0.2):
            pen(circle(cxk, cyk + dy * hk, hk * 0.08), fill="#111111")
        pen(rect(x0 + bw * 0.9, y0, bw * 0.1, bh), fill="#E11D48")
        pen.text("LIVE", x0 + bw * 0.95, y0 + bh / 2, bh * 0.28, "#FFFFFF", bw * 0.08, 1.8, role="heading")
        what = "Broadcast Score Bug" if kind == "bar" else "Lower Third Score Bar"
    subj = f"{what} Template with Score, Game Clock and Period, {a[0]} versus {b[0]} Team Colors"
    return doc, _info("score_bug", subj, [what.lower(), "score", "game clock"],
                      ["scoreboard", "score bug", "broadcast", "live", "sports graphics", "overlay", "streaming", "tv",
                       "game clock", "score", "template", "esports", "lower third", "match"], [bg, a[1], b[1]], bg,
                      focus=["scoreboard", "score bug", "sports broadcast"], short=what)


# ================================================================== 7. game-day poster
def gameday_poster(rng, W, H, pal):
    t = rng.choice(TEAMS)
    dark, main, second, light = t[1], t[2], t[3], t[4]
    doc = Doc(W, H, dark)
    pen = Pen(doc)
    m = min(W, H)
    for i, side in enumerate((-1, 1)):                            # light beams from two towers
        ox, oy = W / 2 + side * W * 0.42, H * 0.05
        for k in range(18):
            a0 = math.pi / 2 + side * (0.35 + k * 0.004)
            col = mix(dark, light, 0.02 + 0.012 * k)
            L_ = math.hypot(W, H)
            pen(polygon([(ox, oy), (ox + L_ * math.cos(a0 + side * 0.25 - k * 0.012 * side), oy + L_ * math.sin(a0 + side * 0.25)),
                         (ox + L_ * math.cos(a0 + side * 0.45), oy + L_ * math.sin(a0 + side * 0.45))]), fill=col)
        for r_ in range(3):
            for c_ in range(4):
                pen(circle(ox - side * (c_ * m * 0.022), oy + r_ * m * 0.022, m * 0.009), fill="#FFFFFF")
    sport = rng.choice(["football", "basketball", "soccer", "baseball", "volleyball"])
    r = m * 0.17
    bx, by = W / 2, H * 0.5
    pen(circle(bx, by, r * 1.35), fill=main)
    {"football": SP.football, "basketball": SP.basketball, "soccer": SP.soccer, "baseball": SP.baseball, "volleyball": SP.volleyball}[sport](
        doc, bx, by, r, rng.uniform(-0.6, 0.6))
    word = rng.choice(["GAME DAY", "MATCH DAY", "GAME NIGHT", "TOURNAMENT", "HOME OPENER", "PLAYOFFS"])
    pen.text(word, W / 2, H * 0.17, m * 0.13, second, W * 0.86, 2.0, role="heading")
    pen(rect(W * 0.2, H * 0.8, W * 0.6, m * 0.008), fill=second)
    pen.text(rng.choice(["SATURDAY  7 PM", "FRIDAY NIGHT  6 PM", "SUNDAY  1 PM", "TONIGHT  8 PM", "SATURDAY  NOON"]), W / 2, H * 0.86,
             m * 0.04, light, W * 0.7, 1.7)
    pen.text("HOME  VS  AWAY", W / 2, H * 0.93, m * 0.03, mix(light, dark, 0.3), W * 0.6, 1.5)
    sk = {"football": "american football", "basketball": "basketball", "soccer": "soccer", "baseball": "baseball", "volleyball": "volleyball"}[sport]
    subj = f"{word.title()} {sk.title()} Poster Template with Stadium Lights, {t[0]} Team Colors and Space for Date and Teams"
    return doc, _info("gameday_poster", subj, [word.lower(), sk, "stadium lights", "poster"],
                      [sk, "game day", "match day", "poster", "flyer", "event", "stadium", "lights", "team", "tournament",
                       "invitation", "announcement", "template", "social media"], [dark, main, second], dark, kind="background",
                      focus=[word.lower(), sk + " poster", "sports flyer"], short=f"{word.title()} Sports Poster", size="large_digital")


# ================================================================== 8. tournament bracket
def bracket(rng, W, H, pal):
    t = rng.choice(TEAMS)
    dark_bg = rng.random() < 0.55
    bg, ink, acc, slot = (t[1], "#FFFFFF", t[3] if t[3] != "#FFFFFF" else t[2], mix(t[1], "#FFFFFF", 0.1)) if dark_bg else \
        (t[4], t[1], t[2], "#FFFFFF")
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    n = rng.choice([8, 16, 16, 32])
    rounds = int(math.log2(n))
    half = n // 2
    top, bot = H * 0.17, H * 0.95
    colw = (W * 0.42) / rounds
    sh = min((bot - top) / (half / 2) * 0.32, m * 0.045)
    sw = colw * 0.82
    lw = max(1.0, m * 0.0022)
    for side in (-1, 1):
        ys = [top + (bot - top) * (i + 0.5) / (half / 2) for i in range(half // 2)]
        level = []
        for y in ys:                                               # first round: two slots per game
            level.append(((y - sh * 0.62), (y + sh * 0.62)))
        for r_ in range(rounds - 1):
            x = W / 2 + side * (W * 0.47 - r_ * colw)
            nxt = []
            for (ya, yb) in level:
                for y in (ya, yb):
                    pen(rounded_rect(x - (sw if side > 0 else 0), y - sh / 2, sw, sh, sh * 0.2), fill=slot)
                    pen(rounded_rect(x - (sw if side > 0 else 0), y - sh / 2, sw, sh, sh * 0.2), stroke=mix(ink, bg, 0.6), width=lw)
                xe = x - side * sw
                xm = xe - side * colw * 0.09
                pen(Path().M(xe, ya).L(xm, ya).L(xm, yb).L(xe, yb), stroke=acc, width=lw * 1.3, join="miter")
                nxt.append((ya + yb) / 2)
            level = [(nxt[i], nxt[i + 1]) for i in range(0, len(nxt), 2)] if len(nxt) > 1 else [(nxt[0], nxt[0])]
        x = W / 2 + side * (W * 0.47 - (rounds - 1) * colw)
        ya, yb = level[0]
        for y in {ya, yb}:
            pen(rounded_rect(x - (sw if side > 0 else 0), y - sh / 2, sw, sh, sh * 0.2), fill=slot)
            pen(rounded_rect(x - (sw if side > 0 else 0), y - sh / 2, sw, sh, sh * 0.2), stroke=mix(ink, bg, 0.6), width=lw)
        xe = x - side * sw
        pen(Path().M(xe, (ya + yb) / 2).L(W / 2 + side * m * 0.12, (ya + yb) / 2), stroke=acc, width=lw * 1.3)
    cy = (top + bot) / 2
    _trophy(pen, rng, W / 2, cy - m * 0.03, m * 0.2, "gold", rng.choice(["cup", "star", "goblet"]))
    pen(rounded_rect(W / 2 - m * 0.12, cy + m * 0.02, m * 0.24, m * 0.06, m * 0.012), fill=acc)
    pen.text("CHAMPION", W / 2, cy + m * 0.05, m * 0.026, bg if luminance(acc) > 0.5 else "#FFFFFF", m * 0.22, 1.8, role="heading")
    pen.text(rng.choice(["TOURNAMENT BRACKET", "PLAYOFF BRACKET", "CHAMPIONSHIP BRACKET", "KNOCKOUT STAGE"]), W / 2, H * 0.08,
             m * 0.055, ink, W * 0.7, 1.8, role="heading")
    subj = f"Blank {n} Team Tournament Bracket Template with Champion Trophy, {t[0]} Playoff Chart"
    return doc, _info("bracket", subj, [f"{n} team bracket", "trophy", "champion"],
                      ["bracket", "tournament", "playoffs", "knockout", "championship", "template", "blank", "chart", "sports",
                       "competition", "elimination", "schedule", "office pool", "trophy"], [bg, acc, ink], bg,
                      focus=["tournament bracket", f"{n} team bracket", "playoff bracket"], short=f"{n} Team Tournament Bracket")


# ================================================================== 9. equipment icon sets
def _whistle(pen, x, y, s, col):
    pen(rounded_rect(x - s * 0.36, y - s * 0.14, s * 0.46, s * 0.26, s * 0.06), fill=col)
    pen(circle(x + s * 0.1, y + s * 0.06, s * 0.22), fill=col)
    pen(circle(x + s * 0.1, y + s * 0.06, s * 0.09), fill=shade(col, -0.35))
    pen(Path().M(x - s * 0.36, y - s * 0.02).L(x - s * 0.46, y - s * 0.3).L(x - s * 0.1, y - s * 0.42), stroke="#9E9E9E", width=s * 0.03)


def _cone(pen, x, y, s, col):
    pen(polygon([(x - s * 0.25, y + s * 0.3), (x, y - s * 0.38), (x + s * 0.25, y + s * 0.3)]), fill=col)
    pen(rect(x - s * 0.36, y + s * 0.28, s * 0.72, s * 0.1), fill=shade(col, -0.25))
    pen(polygon([(x - s * 0.13, y - s * 0.02), (x + s * 0.13, y - s * 0.02), (x + s * 0.17, y + s * 0.08), (x - s * 0.17, y + s * 0.08)]), fill="#FFFFFF")


def _jersey_path(x, y, s):
    return smooth_closed([(x - s * 0.18, y - s * 0.4), (x - s * 0.06, y - s * 0.33), (x + s * 0.06, y - s * 0.33), (x + s * 0.18, y - s * 0.4),
                          (x + s * 0.42, y - s * 0.22), (x + s * 0.33, y - s * 0.05), (x + s * 0.22, y - s * 0.1), (x + s * 0.24, y + s * 0.42),
                          (x - s * 0.24, y + s * 0.42), (x - s * 0.22, y - s * 0.1), (x - s * 0.33, y - s * 0.05), (x - s * 0.42, y - s * 0.22)],
                         tension=0.05)


def _jersey_icon(pen, x, y, s, col, col2, n=None):
    pen(_jersey_path(x, y, s), fill=col)
    pen(rect(x - s * 0.24, y + s * 0.05, s * 0.48, s * 0.06), fill=col2)
    if n is not None:
        pen.text(str(n), x, y + s * 0.22, s * 0.2, col2, s * 0.4, 1.8, role="heading")


def _helmet(pen, x, y, s, col, col2):
    pen(smooth_closed([(x - s * 0.36, y + s * 0.18), (x - s * 0.38, y - s * 0.12), (x - s * 0.1, y - s * 0.36), (x + s * 0.22, y - s * 0.3),
                       (x + s * 0.36, y - s * 0.05), (x + s * 0.3, y + s * 0.2), (x + s * 0.05, y + s * 0.24)], tension=0.6), fill=col)
    pen(rect(x - s * 0.08, y - s * 0.36, s * 0.06, s * 0.5), fill=col2)
    for k in range(3):
        yy = y + s * (-0.02 + k * 0.1)
        pen(Path().M(x + s * 0.24, yy).L(x + s * 0.48, yy), stroke="#9E9E9E", width=s * 0.035)
    pen(Path().M(x + s * 0.46, y - s * 0.04).L(x + s * 0.46, y + s * 0.2), stroke="#9E9E9E", width=s * 0.035)
    pen(circle(x - s * 0.08, y + s * 0.02, s * 0.06), fill=shade(col, -0.3))


def _medal_icon(pen, x, y, s, col, rib):
    pen(polygon([(x - s * 0.22, y - s * 0.42), (x - s * 0.06, y - s * 0.42), (x + s * 0.04, y - s * 0.05), (x - s * 0.08, y)]), fill=rib)
    pen(polygon([(x + s * 0.22, y - s * 0.42), (x + s * 0.06, y - s * 0.42), (x - s * 0.04, y - s * 0.05), (x + s * 0.08, y)]), fill=shade(rib, -0.2))
    pen(circle(x, y + s * 0.16, s * 0.22), fill=col)
    pen(circle(x, y + s * 0.16, s * 0.15), fill=shade(col, 0.25))
    pen(star(x, y + s * 0.16, s * 0.1, s * 0.045, 5), fill=shade(col, -0.25))


def _trophy_icon(pen, x, y, s, col):
    pen(smooth_closed([(x - s * 0.24, y - s * 0.38), (x + s * 0.24, y - s * 0.38), (x + s * 0.18, y - s * 0.02), (x, y + s * 0.08),
                       (x - s * 0.18, y - s * 0.02)], tension=0.3), fill=col)
    for side in (-1, 1):
        pen(Path().M(x + side * s * 0.22, y - s * 0.3).C(x + side * s * 0.42, y - s * 0.3, x + side * s * 0.4, y - s * 0.05,
                                                          x + side * s * 0.14, y - s * 0.04), stroke=col, width=s * 0.05)
    pen(rect(x - s * 0.04, y + s * 0.06, s * 0.08, s * 0.16), fill=col)
    pen(rounded_rect(x - s * 0.2, y + s * 0.22, s * 0.4, s * 0.16, s * 0.03), fill=shade(col, -0.3))


def _racket(pen, x, y, s, col):
    pen(ellipse(x, y - s * 0.12, s * 0.2, s * 0.27), stroke=col, width=s * 0.05)
    for k in range(-3, 4):
        pen(Path().M(x + k * s * 0.05, y - s * 0.36).L(x + k * s * 0.05, y + s * 0.12), stroke=mix(col, "#FFFFFF", 0.5), width=s * 0.012)
        pen(Path().M(x - s * 0.18, y - s * 0.12 + k * s * 0.06).L(x + s * 0.18, y - s * 0.12 + k * s * 0.06), stroke=mix(col, "#FFFFFF", 0.5), width=s * 0.012)
    pen(ellipse(x, y - s * 0.12, s * 0.2, s * 0.27), stroke=col, width=s * 0.05)
    pen(rounded_rect(x - s * 0.04, y + s * 0.14, s * 0.08, s * 0.3, s * 0.03), fill=shade(col, -0.3))


def _stick(pen, x, y, s, col):
    pen(Path().M(x + s * 0.2, y - s * 0.42).L(x - s * 0.08, y + s * 0.3), stroke=col, width=s * 0.07, cap="round")
    pen(Path().M(x - s * 0.1, y + s * 0.32).L(x - s * 0.38, y + s * 0.34), stroke=col, width=s * 0.1, cap="round")
    pen(circle(x + s * 0.2, y + s * 0.35, s * 0.08), fill="#111111")


def _cap(pen, x, y, s, col, col2):
    pen(Path().M(x - s * 0.3, y + s * 0.08).C(x - s * 0.3, y - s * 0.34, x + s * 0.3, y - s * 0.34, x + s * 0.3, y + s * 0.08).Z(), fill=col)
    pen(Path().M(x + s * 0.1, y + s * 0.08).C(x + s * 0.3, y + s * 0.02, x + s * 0.48, y + s * 0.1, x + s * 0.48, y + s * 0.16)
        .L(x + s * 0.1, y + s * 0.16).Z(), fill=col2)
    pen(circle(x, y - s * 0.24, s * 0.04), fill=col2)


def equipment_icons(rng, W, H, pal):
    t = rng.choice(TEAMS)
    style_ = rng.choice(["tiles", "plain", "circles"])
    bg = rng.choice([t[4], "#FFFFFF", "#F5F5F5", t[1]])
    dark = luminance(bg) < 0.4
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    col, col2 = (t[2], t[3]) if not dark else (t[3] if t[3] != "#FFFFFF" else t[2], "#FFFFFF")
    items = [("soccer ball", lambda x, y, s: SP.soccer(doc, x, y, s * 0.36, 0.3)),
             ("basketball", lambda x, y, s: SP.basketball(doc, x, y, s * 0.36, 0.4)),
             ("american football", lambda x, y, s: SP.football(doc, x, y, s * 0.36, -0.5)),
             ("baseball", lambda x, y, s: SP.baseball(doc, x, y, s * 0.36, 0.2)),
             ("tennis ball", lambda x, y, s: SP.tennis(doc, x, y, s * 0.36, 0.3)),
             ("volleyball", lambda x, y, s: SP.volleyball(doc, x, y, s * 0.36, 0.2)),
             ("whistle", lambda x, y, s: _whistle(pen, x, y, s, col)),
             ("stopwatch", lambda x, y, s: SP.stopwatch(doc, x, y, s, 0, col)),
             ("training cone", lambda x, y, s: _cone(pen, x, y, s, "#F97316")),
             ("jersey", lambda x, y, s: _jersey_icon(pen, x, y, s, col, col2, rng.randint(1, 99))),
             ("helmet", lambda x, y, s: _helmet(pen, x, y, s, col, col2)),
             ("medal", lambda x, y, s: _medal_icon(pen, x, y, s, "#D4AF37", col)),
             ("trophy", lambda x, y, s: _trophy_icon(pen, x, y, s, "#D4AF37")),
             ("tennis racket", lambda x, y, s: _racket(pen, x, y, s, col)),
             ("hockey stick", lambda x, y, s: _stick(pen, x, y, s, col)),
             ("sneaker", lambda x, y, s: SP.sneaker(doc, x, y, s, 0, col)),
             ("cap", lambda x, y, s: _cap(pen, x, y, s, col, col2)),
             ("water bottle", lambda x, y, s: SP.bottle(doc, x, y, s * 0.9, 0, col)),
             ("dumbbell", lambda x, y, s: SP.dumbbell(doc, x, y, s * 0.9, 0, col))]
    n = rng.choice([9, 12, 16])
    n = 10 if n == 9 and W > H * 1.3 else 15 if n == 16 and W > H * 1.3 else n
    pick = rng.sample(items, n)
    cols_ = max((c for c in range(2, 9) if n % c == 0), key=lambda c: min(W * 0.9 / c, H * 0.84 / (n / c)))      # the grid that lets them be largest
    rows = n // cols_
    m = min(W, H)
    cw, ch = W * 0.9 / cols_, H * 0.84 / rows
    s = min(cw, ch) * 0.78
    for i, (nm, fn) in enumerate(pick):
        x = W * 0.05 + cw * (i % cols_ + 0.5)
        y = H * 0.08 + ch * (i // cols_ + 0.5)
        if style_ == "tiles":
            pen(rounded_rect(x - s * 0.62, y - s * 0.62, s * 1.24, s * 1.24, s * 0.18), fill=mix(bg, col, 0.12) if not dark else mix(bg, "#FFFFFF", 0.08))
        elif style_ == "circles":
            pen(circle(x, y, s * 0.62), fill=mix(bg, col, 0.12) if not dark else mix(bg, "#FFFFFF", 0.08))
        fn(x, y, s * 0.85)
    names = [nm for nm, _ in pick]
    subj = f"Set of {n} Sports Equipment Icons, {', '.join(n_.title() for n_ in names[:4])} and More in {t[0]}"
    return doc, _info("equipment_icons", subj, names[:6] + ["icon set"],
                      ["sports equipment", "icon set", "icons", "ball", "trophy", "whistle", "jersey", "medal", "flat icons",
                       "sports icons", "collection", "fitness", "team sports", "coach"] + names[:6], [bg, col, col2], bg,
                      kind="icons", focus=["sports icons", "sports equipment", "icon set"], short=f"Set of {n} Sports Equipment Icons")


# ================================================================== 10. jersey templates
def jersey(rng, W, H, pal):
    t = rng.choice(TEAMS)
    bg = rng.choice(["#F3F4F6", "#E5E7EB", "#FFFFFF", "#1F2937"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    body, trim, num = t[2], t[3], t[3]
    if luminance(body) > 0.85:
        body, trim, num = t[1], t[2], t[2]
    design = rng.choice(["plain", "chest_band", "sleeve_stripes", "hoops", "sash"])
    kind = rng.choice(["football shirt", "basketball tank", "hockey sweater"])
    number = rng.randint(1, 99)
    s = min(W * 0.44, H * 0.86)
    for i, side in enumerate(("front", "back")):
        x, y = W * (0.27 if i == 0 else 0.73), H * 0.5
        if kind == "basketball tank":
            P = smooth_closed([(x - s * 0.16, y - s * 0.44), (x - s * 0.08, y - s * 0.26), (x + s * 0.08, y - s * 0.26), (x + s * 0.16, y - s * 0.44),
                               (x + s * 0.24, y - s * 0.44), (x + s * 0.24, y - s * 0.22), (x + s * 0.3, y - s * 0.02), (x + s * 0.3, y + s * 0.44),
                               (x - s * 0.3, y + s * 0.44), (x - s * 0.3, y - s * 0.02), (x - s * 0.24, y - s * 0.22), (x - s * 0.24, y - s * 0.44)],
                              tension=0.08)
        else:
            P = _jersey_path(x, y, s * (1.0 if kind == "football shirt" else 1.08))
        pen(P, fill=body)
        if design == "hoops":
            for k in range(4):
                yy = y - s * 0.05 + k * s * 0.12
                pen(rect(x - s * 0.3, yy, s * 0.6, s * 0.05), fill=trim)
        elif design == "chest_band":
            pen(rect(x - s * 0.3, y - s * 0.12, s * 0.6, s * 0.09), fill=trim)
        elif design == "sash":
            pen(polygon([(x - s * 0.3, y - s * 0.2), (x - s * 0.18, y - s * 0.25), (x + s * 0.3, y + s * 0.3), (x + s * 0.3, y + s * 0.42)]), fill=trim)
        if kind != "basketball tank" and design in ("sleeve_stripes", "plain", "chest_band"):
            for sd in (-1, 1):
                pen(polygon([(x + sd * s * 0.36, y - s * 0.17), (x + sd * s * 0.41, y - s * 0.24), (x + sd * s * 0.44, y - s * 0.21),
                             (x + sd * s * 0.39, y - s * 0.14)]), fill=trim)
        pen(Path().M(x - s * 0.07, y - s * 0.33).C(x - s * 0.04, y - s * 0.25, x + s * 0.04, y - s * 0.25, x + s * 0.07, y - s * 0.33),
            stroke=trim, width=s * 0.025)                         # collar
        plate = design in ("hoops", "chest_band", "sash")         # stripes behind the number: give it a plate
        if side == "front":
            if plate:
                pen(rounded_rect(x + s * 0.03, y - s * 0.2, s * 0.18, s * 0.15, s * 0.03), fill=body)
            pen.text(str(number), x + s * 0.12, y - s * 0.125, s * 0.09, num, s * 0.15, 1.8, role="heading")
        else:
            if plate:
                pen(rounded_rect(x - s * 0.25, y - s * 0.2, s * 0.5, s * 0.52, s * 0.05), fill=body)
            pen.text("PLAYER", x, y - s * 0.12, s * 0.06, num, s * 0.4, 1.7, role="heading")
            pen.text(str(number), x, y + s * 0.12, s * 0.3, num, s * 0.45, 2.0, role="heading")
        pen.text(side.upper(), x, H * 0.95, m * 0.025, "#6B7280" if luminance(bg) > 0.5 else "#D1D5DB", W * 0.3, 1.5)
    subj = f"Blank {kind.title()} Template Front and Back with Number {number}, {t[0]} Sports Uniform Mockup"
    return doc, _info("jersey", subj, [kind, "front and back", "number"],
                      ["jersey", "uniform", "template", "mockup", "shirt", "kit", "sportswear", "team", "number", "front and back",
                       "apparel", "print on demand", kind], [bg, body, trim], bg, kind="icons",
                      focus=["jersey template", kind, "uniform mockup"], short=f"{kind.title()} Template")


# ================================================================== 11. award badges
def award_badges(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#F7F3EA", "#0E1B3D", "#1F2937", "#F3F4F6"])
    dark = luminance(bg) < 0.4
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    kinds = rng.choice([["rosette1", "rosette2", "rosette3"], ["medal1", "medal2", "medal3"],
                        ["shield_mvp", "laurel_champ", "rosette1", "star_allstar"], ["laurel_champ", "shield_mvp", "medal1"]])
    n = len(kinds)
    metals = {"1": "#D4AF37", "2": "#B4BAC2", "3": "#B87333"}
    ribs = rng.choice([("#C8102E", "#0A1E4E"), ("#1D4ED8", "#C8102E"), ("#1E7B3E", "#F2C14E"), ("#5B2A86", "#F2C14E")])
    cw = W / n
    size = min(cw * 0.8, H * 0.7)
    words = []
    for i, k in enumerate(kinds):
        x, y = cw * (i + 0.5), H * 0.48
        if k.startswith("rosette"):
            place = k[-1]
            col = metals[place]
            for j in range(2):                                  # tails
                sx = -1 if j == 0 else 1
                pen(polygon([(x + sx * size * 0.05, y), (x + sx * size * 0.24, y + size * 0.5), (x + sx * size * 0.14, y + size * 0.44),
                             (x + sx * size * 0.08, y + size * 0.52), (x - sx * size * 0.08, y + size * 0.05)]), fill=ribs[j])
            petals = 24
            pts = []
            for p in range(petals * 2):
                a = p * math.pi / petals
                rr = size * (0.34 if p % 2 == 0 else 0.3)
                pts.append((x + rr * math.cos(a), y - size * 0.05 + rr * math.sin(a)))
            pen(polygon(pts), fill=ribs[0])
            pen(circle(x, y - size * 0.05, size * 0.24), fill=col)
            pen(circle(x, y - size * 0.05, size * 0.2), fill=shade(col, 0.2))
            lab = {"1": "1ST", "2": "2ND", "3": "3RD"}[place]
            pen.text(lab, x, y - size * 0.07, size * 0.1, shade(col, -0.45), size * 0.3, 2.0, role="heading")
            pen.text("PLACE", x, y + size * 0.05, size * 0.04, shade(col, -0.45), size * 0.3, 1.6)
            words.append(f"{lab.lower()} place ribbon")
        elif k.startswith("medal"):
            place = k[-1]
            _medal(pen, rng, x, y - size * 0.45, size * 0.38, size * 0.2, {"1": "gold", "2": "silver", "3": "bronze"}[place], ribs[0], ribs[1],
                   "number", place)
            words.append({"1": "gold", "2": "silver", "3": "bronze"}[place] + " medal")
        elif k == "shield_mvp":
            pen(_shield_path(x, y, size * 0.6, size * 0.72), fill=ribs[1])
            pen(_shield_path(x, y, size * 0.52, size * 0.64), fill="#D4AF37")
            pen(_shield_path(x, y, size * 0.46, size * 0.58), fill=ribs[1])
            pen.text("MVP", x, y - size * 0.03, size * 0.16, "#F5DC7A", size * 0.4, 2.0, role="heading")
            pen(star(x, y - size * 0.22, size * 0.06, size * 0.025, 5), fill="#F5DC7A")
            words.append("mvp badge")
        elif k == "laurel_champ":
            _laurel(pen, x, y, size * 0.36, "#D4AF37" if not dark else "#F2C14E", leaves=9, size=1.0)
            _trophy_icon(pen, x, y - size * 0.06, size * 0.32, "#D4AF37")
            _ribbon(pen, x, y + size * 0.26, size * 0.62, size * 0.11, ribs[0], shade(ribs[0], -0.3), "CHAMPION", "#FFFFFF")
            words.append("champion laurel")
        else:
            pen(star(x, y, size * 0.38, size * 0.17, 5), fill=ribs[0])
            pen(star(x, y, size * 0.3, size * 0.13, 5), fill="#D4AF37")
            _ribbon(pen, x, y + size * 0.3, size * 0.62, size * 0.11, ribs[1], shade(ribs[1], -0.3), "ALL STAR", "#FFFFFF")
            words.append("all star badge")
    subj = f"Sports Award Badges Set, {', '.join(w.title() for w in words[:3])} for Winners and Champions"
    return doc, _info("sports_awards", subj, words + ["award"],
                      ["award", "badge", "ribbon", "medal", "winner", "champion", "first place", "mvp", "trophy", "gold",
                       "silver", "bronze", "achievement", "prize", "sticker"], [bg, ribs[0], ribs[1], "#D4AF37"], bg, kind="icons",
                      focus=["award badges", "winner ribbon", "sports award"], short="Sports Award Badges Set")


# ================================================================== 12. stadium background
def stadium_bg(rng, W, H, pal):
    t = rng.choice(TEAMS)
    sky0 = rng.choice(["#050816", "#0A0F24", t[1]])
    doc = Doc(W, H, sky0)
    pen = Pen(doc)
    m = min(W, H)
    bands = 26                                                   # sky fading lighter toward the lights
    for i in range(bands):
        y = H * 0.7 * i / bands
        pen(rect(0, y, W, H * 0.7 / bands + 1), fill=mix(sky0, t[2] if luminance(t[2]) < 0.6 else "#1E3A8A", 0.03 + 0.25 * i / bands))
    towers = rng.choice([2, 3, 4])
    for i in range(towers):
        ox = W * (0.08 + 0.84 * i / (towers - 1))
        oy = H * rng.uniform(0.12, 0.2)
        for k in range(14, 0, -1):                               # soft glow: stacked circles
            pen(circle(ox, oy, m * 0.012 * k), fill=mix(sky0, "#FFFFFF", 0.02 + 0.05 * (14 - k) / 14 + 0.015))
        for a in range(3):
            for b in range(5):
                pen(circle(ox + (b - 2) * m * 0.016, oy + (a - 1) * m * 0.016, m * 0.0065), fill="#FFFFFF")
        pen(rect(ox - m * 0.004, oy + m * 0.03, m * 0.008, H), fill=mix(sky0, "#000000", 0.3))
    stand_top = H * 0.6
    pen(polygon([(0, stand_top), (W, stand_top - H * 0.04), (W, H), (0, H)]), fill=mix(sky0, "#000000", 0.25))
    for row in range(10):                                        # crowd: rows of heads
        yy = stand_top + row * H * 0.025
        n = int(W / (m * 0.018))
        for j in range(n):
            if rng.random() < 0.85:
                x = j * m * 0.018 + (m * 0.009 if row % 2 else 0) + rng.uniform(-m * 0.003, m * 0.003)
                c = mix(sky0, rng.choice([t[2], t[3], "#FFFFFF", "#000000"]), rng.uniform(0.1, 0.3))
                pen(circle(x, yy - (x / W) * H * 0.04, m * 0.0065), fill=c)
    pen(polygon([(0, H * 0.86), (W, H * 0.84), (W, H), (0, H)]), fill="#2E7D32")
    for k in range(8):
        pen(polygon([(W * k / 8, H * 0.86 - H * 0.02 * k / 8), (W * (k + 1) / 8, H * 0.86 - H * 0.02 * (k + 1) / 8), (W * (k + 1) / 8, H), (W * k / 8, H)]),
            fill="#2E7D32" if k % 2 else "#357F38")
    pen(Path().M(0, H * 0.9).L(W, H * 0.88), stroke="#FFFFFF", width=m * 0.004)
    subj = f"Night Stadium Background with Floodlights, Crowd and Field, Sports Arena Backdrop with Copy Space in {t[0]}"
    return doc, _info("stadium_bg", subj, ["stadium", "floodlights", "crowd", "night"],
                      ["stadium", "arena", "night", "floodlights", "spotlight", "crowd", "fans", "field", "pitch", "background",
                       "copy space", "match", "event", "championship", "atmosphere"], [sky0, t[2], "#2E7D32"], sky0, kind="background",
                      focus=["stadium background", "stadium lights", "sports background"], short="Night Stadium Background",
                      size="large_digital")


# ================================================================== 13. scattered sports pattern (wraps at the edges)
def sport_pattern(rng, W, H, pal):
    t = rng.choice(TEAMS)
    bg = rng.choice([t[4], t[1], "#FFFFFF", "#FDF6E3"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    col, col2 = (t[2], t[3]) if luminance(bg) > 0.5 else (t[3] if t[3] != "#FFFFFF" else t[2], "#FFFFFF")
    sports_ = rng.choice([["soccer"], ["basketball"], ["football"], ["soccer", "basketball", "football", "baseball", "tennis", "volleyball"]])
    fns = {"soccer": SP.soccer, "basketball": SP.basketball, "football": SP.football, "baseball": SP.baseball, "tennis": SP.tennis,
           "volleyball": SP.volleyball}
    s = m * rng.uniform(0.06, 0.09)
    step = s * 2.6
    extra = [lambda x, y: _whistle(pen, x, y, s * 1.4, col), lambda x, y: _trophy_icon(pen, x, y, s * 1.6, "#D4AF37"),
             lambda x, y: pen(star(x, y, s * 0.4, s * 0.17, 5), fill=col), lambda x, y: _cone(pen, x, y, s * 1.4, "#F97316")]
    cols_, rows_ = max(2, round(W / step)), max(2, round(H / step))
    dx, dy = W / cols_, H / rows_
    for r_ in range(rows_):
        for c_ in range(cols_):
            x = (c_ + (0.5 if r_ % 2 else 0)) * dx + rng.uniform(-dx * 0.12, dx * 0.12)
            y = r_ * dy + dy / 2 + rng.uniform(-dy * 0.12, dy * 0.12)
            ch = rng.random()
            for ox in ((0, W) if x > W - s * 1.2 else (0,)):     # repeat across the edge: the picture tiles seamlessly
                xx = x - ox
                if ch < 0.65:
                    fns[rng.choice(sports_)](doc, xx, y, s, rng.uniform(0, math.tau))
                elif ch < 0.85:
                    rng.choice(extra)(xx, y)
                else:
                    pen(circle(xx, y, s * 0.12), fill=col2 if luminance(bg) < 0.5 else col)
    names = " and ".join(sp.replace("football", "american football") for sp in sports_[:2]) if len(sports_) < 3 else "mixed sports balls"
    subj = f"Sports Pattern with {names.title()}, Whistles, Trophies and Stars on {t[0]} Background"
    return doc, _info("sport_pattern", subj, [names, "whistle", "trophy", "stars"],
                      ["pattern", "sports pattern", "balls", "background", "wrapping paper", "fabric", "textile", "kids", "boys room",
                       "birthday", "wallpaper", "repeat"] + sports_, [bg, col, col2], bg, kind="background",
                      focus=["sports pattern", "ball pattern", "sports background"], short="Sports Balls Pattern", size="large_digital")


# ================================================================== 14. field close-ups
def field_closeup(rng, W, H, pal):
    kind = rng.choice(["yard_numbers", "yard_numbers", "court_corner", "penalty_arc", "endzone"])
    m = min(W, H)
    if kind in ("yard_numbers", "endzone"):
        turf = rng.choice(["#2E7D32", "#2F6B3A", "#3B8C3F", "#1E5E3A"])
        doc = Doc(W, H, turf)
        pen = Pen(doc)
        step = W / rng.choice([3, 4, 5])
        for i in range(int(W / step) + 2):                        # alternating mowing stripes
            if i % 2:
                pen(rect(i * step, 0, step, H), fill=shade(turf, -0.06))
        lw = m * 0.012
        n0 = rng.choice([10, 20, 30, 40])
        side_y = H * 0.86                                         # the sideline along the bottom, the bench area beyond it
        if kind == "yard_numbers":
            pen(rect(0, side_y, W, H - side_y), fill=shade(turf, -0.18))
            pen(rect(0, side_y - lw * 1.5, W, lw * 3), fill="#FFFFFF")
        for i in range(int(W / step) + 2):
            x = i * step
            pen(rect(x - lw / 2, 0, lw, side_y if kind == "yard_numbers" else H), fill="#FFFFFF")
            if kind == "yard_numbers":
                for k in range(1, 5):                              # one-yard ticks along the sideline and the hash marks
                    xx = x + step * k / 5
                    pen(rect(xx - lw * 0.3, side_y - H * 0.07, lw * 0.6, H * 0.055), fill="#FFFFFF")
                    pen(rect(xx - lw * 0.3, H * 0.06, lw * 0.6, H * 0.05), fill="#FFFFFF")
        if kind == "yard_numbers":
            x = step * (1 if W / step > 2.5 else 0.5)
            num = n0
            ny = side_y - H * 0.27
            pen.text(str(num), x, ny, H * 0.24, "#FFFFFF", step * 0.95, 2.0, role="heading")
            pen(polygon([(x - step * 0.62, ny), (x - step * 0.52, ny - H * 0.035), (x - step * 0.52, ny + H * 0.035)]), fill="#FFFFFF")
            if rng.random() < 0.65:                               # a football resting on the turf
                bx, by, br = x + step * rng.choice([1.2, 1.6, 2.2]), H * 0.3, m * 0.09
                bx = min(bx, W - br * 1.6)
                pen(ellipse(bx + br * 0.15, by + br * 0.62, br * 1.3, br * 0.22), fill=shade(turf, -0.25))
                SP.football(doc, bx, by, br, rng.uniform(-0.5, 0.5))
            words = ["yard line", f"{num} yard line", "yard numbers"]
            subj = f"American Football Field Close Up with the {num} Yard Line, Turf Stripes and Yard Numbers"
        else:
            ez = rng.choice(["#0B1F3A", "#C8102E", "#1D4ED8", "#5B2A86"])
            pen(rect(0, 0, W * 0.42, H), fill=ez)
            for k in range(-8, 30):                               # diagonal end-zone hatching
                x = k * m * 0.12
                pen(polygon([(x, 0), (x + m * 0.05, 0), (x + m * 0.05 - H * 0.5, H), (x - H * 0.5, H)]), fill=shade(ez, 0.08))
            pen(rect(W * 0.42, 0, W, H), fill=turf)
            pen(rect(W * 0.42 - m * 0.012, 0, m * 0.024, H), fill="#FFFFFF")
            pen.text("END ZONE", W * 0.21, H / 2, H * 0.13, "#FFFFFF", W * 0.36, 2.0, role="heading")
            words = ["end zone", "goal line", "touchdown"]
            subj = "American Football End Zone and Goal Line Close Up Background, Touchdown Field Graphic"
    elif kind == "court_corner":
        wood = rng.choice(["#D9A066", "#C98F55", "#E3B27A"])
        paint = rng.choice(["#C8102E", "#1D4ED8", "#0B1F3A", "#1E7B3E", "#5B2A86"])
        doc = Doc(W, H, wood)
        pen = Pen(doc)
        for i in range(40):
            pen(rect(0, H * i / 40, W, m * 0.002), fill=shade(wood, -0.08))
        r = H * 1.25
        pen(circle(W * 1.05, H * 0.5, r * 0.45), fill=paint)
        pen(circle(W * 1.05, H * 0.5, r * 0.45), stroke="#FFFFFF", width=m * 0.012)
        pen(circle(W * 1.05, H * 0.5, r), stroke="#FFFFFF", width=m * 0.012)
        pen(rect(W * 0.7, H * 0.5 - H * 0.22, W * 0.35, H * 0.44), fill=paint)
        pen(rect(W * 0.7, H * 0.5 - H * 0.22, W * 0.35, H * 0.44), stroke="#FFFFFF", width=m * 0.012)
        words = ["three point line", "paint", "hardwood"]
        subj = "Basketball Court Close Up with Painted Key and Three Point Line on Hardwood Floor Background"
    else:
        turf = rng.choice(["#2E7D32", "#3B8C3F"])
        doc = Doc(W, H, turf)
        pen = Pen(doc)
        step = W / 6
        for i in range(7):
            if i % 2:
                pen(rect(i * step, 0, step, H), fill=shade(turf, -0.06))
        lw = m * 0.012
        bx = W * 0.62                                             # penalty box edge, the arc and the spot
        pen(rect(bx - lw / 2, 0, lw, H), fill="#FFFFFF")
        cxp = bx + H * 0.45
        pen(circle(cxp, H * 0.5, m * 0.012), fill="#FFFFFF")
        arc = [(cxp - H * 0.83 * math.cos(a), H * 0.5 + H * 0.83 * math.sin(a)) for a in [(-0.85 + 1.7 * i / 50) for i in range(51)]]
        arc = [(x, y) for x, y in arc if x < bx]
        p = Path().M(*arc[0])
        for q in arc[1:]:
            p.L(*q)
        pen(p, stroke="#FFFFFF", width=lw)
        words = ["penalty arc", "penalty box", "pitch"]
        subj = "Soccer Pitch Close Up with Penalty Box Line, Arc and Penalty Spot on Striped Grass"
    return doc, _info("field_closeup", subj, words + ["close up"],
                      ["field", "turf", "grass", "lines", "close up", "background", "stadium", "game", "abstract sports",
                       "texture", "copy space", "banner"] + words, [doc.background], doc.background,
                      kind="background", focus=[words[0], "field background", "sports background"], short=subj.split(",")[0],
                      size="large_digital")


# ================================================================== 15. big game party set and fantasy draft board
def big_game(rng, W, H, pal):
    t = rng.choice(TEAMS)
    bg = rng.choice([t[4], "#FFFFFF", t[1]])
    dark = luminance(bg) < 0.4
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    ink = "#FFFFFF" if dark else t[1]
    for i in range(9):                                            # pennant garland
        x0 = W * (0.05 + 0.1 * i)
        sag = math.sin(math.pi * (i + 0.5) / 9) * H * 0.04
        c = [t[2], t[3], "#FFFFFF" if not dark else t[4]][i % 3]
        if luminance(c) > 0.92 and not dark:
            c = shade(t[2], 0.3)
        pen(polygon([(x0, H * 0.06 + sag), (x0 + W * 0.09, H * 0.06 + sag), (x0 + W * 0.045, H * 0.16 + sag)]), fill=c)
    pen(Path().M(W * 0.05, H * 0.06).C(W * 0.35, H * 0.11, W * 0.65, H * 0.11, W * 0.95, H * 0.06), stroke=ink, width=m * 0.004)
    word = rng.choice(["BIG GAME", "GAME DAY PARTY", "WATCH PARTY", "KICKOFF PARTY"])
    pen.text(word, W / 2, H * 0.3, m * 0.11, ink, W * 0.8, 2.0, role="heading")
    SP.football(doc, W / 2, H * 0.58, m * 0.15, -0.4)
    for side in (-1, 1):                                          # foam finger and a pennant flag
        x = W / 2 + side * W * 0.28
        if side < 0:
            pen(rounded_rect(x - m * 0.07, H * 0.55, m * 0.14, m * 0.2, m * 0.03), fill=t[2])
            pen(rounded_rect(x - m * 0.02, H * 0.42, m * 0.05, m * 0.16, m * 0.025), fill=t[2])
            pen.text("#1", x, H * 0.66, m * 0.05, t[3] if t[3] != t[2] else "#FFFFFF", m * 0.12, 1.9, role="heading")
        else:
            pen(rect(x - m * 0.004, H * 0.42, m * 0.008, m * 0.32), fill=ink)
            pen(polygon([(x, H * 0.42), (x + m * 0.2, H * 0.47), (x, H * 0.53)]), fill=t[2])
            pen.text("GO!", x + m * 0.07, H * 0.475, m * 0.03, t[3] if t[3] != t[2] else "#FFFFFF", m * 0.1, 1.8, role="heading")
    pen.text(rng.choice(["FOOD   FRIENDS   FOOTBALL", "SNACKS   DRINKS   TOUCHDOWNS", "JOIN US FOR THE BIG GAME"]), W / 2, H * 0.86,
             m * 0.035, ink, W * 0.8, 1.6)
    subj = f"{word.title()} Football Party Invitation Design with Pennants, Foam Finger and Ball in {t[0]}"
    return doc, _info("big_game", subj, [word.lower(), "pennants", "foam finger", "football"],
                      ["big game", "football party", "watch party", "super party", "invitation", "flyer", "pennant", "foam finger",
                       "american football", "february", "fans", "celebration", "touchdown", "sunday"], [bg, t[2], t[3]], bg,
                      kind="background", focus=["big game party", "football party", "watch party"], short=f"{word.title()} Party Design",
                      size="large_digital")


def draft_board(rng, W, H, pal):
    t = rng.choice(TEAMS)
    bg = t[1]
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    teams = rng.choice([8, 10, 12])
    rounds = rng.choice([8, 10, 12, 15])
    x0, y0 = W * 0.06, H * 0.18
    gw, gh = W * 0.88, H * 0.76
    cw, rh = gw / (teams + 0.6), gh / (rounds + 1)
    pen.text(rng.choice(["FANTASY FOOTBALL DRAFT BOARD", "FANTASY DRAFT BOARD", "DRAFT DAY"]), W / 2, H * 0.08, m * 0.05, "#FFFFFF",
             W * 0.8, 1.9, role="heading")
    pos_cols = {"QB": "#E11D48", "RB": "#16A34A", "WR": "#2563EB", "TE": "#F59E0B", "K": "#8B5CF6", "DEF": "#6B7280"}
    for j in range(teams):
        x = x0 + cw * (0.6 + j)
        pen(rect(x + 1, y0, cw - 2, rh - 2), fill=t[2])
        pen.text(f"TEAM {j + 1}", x + cw / 2, y0 + rh / 2, rh * 0.28, t[3] if luminance(t[2]) < 0.6 else "#111111", cw * 0.85, 1.6)
    filled = rng.random() < 0.6
    for r_ in range(rounds):
        y = y0 + rh * (r_ + 1)
        pen.text(f"R{r_ + 1}", x0 + cw * 0.3, y + rh / 2, rh * 0.3, "#FFFFFF", cw * 0.5, 1.6)
        for j in range(teams):
            x = x0 + cw * (0.6 + j)
            pick_no = r_ * teams + (j if r_ % 2 == 0 else teams - 1 - j) + 1   # snake draft order
            done = filled and pick_no <= teams * rounds * 0.45
            if done:
                pos = rng.choice(list(pos_cols))
                pen(rect(x + 1, y + 1, cw - 2, rh - 2), fill=pos_cols[pos])
                pen.text(pos, x + cw / 2, y + rh * 0.4, rh * 0.28, "#FFFFFF", cw * 0.6, 1.7, role="heading")
                pen(rect(x + cw * 0.2, y + rh * 0.68, cw * 0.6, rh * 0.06), fill=mix(pos_cols[pos], "#FFFFFF", 0.5))
            else:
                pen(rect(x + 1, y + 1, cw - 2, rh - 2), fill=mix(bg, "#FFFFFF", 0.08))
                pen.text(str(pick_no), x + cw * 0.15, y + rh * 0.25, rh * 0.16, mix(bg, "#FFFFFF", 0.45), cw * 0.3, 1.4)
    subj = f"Fantasy Football Draft Board Template, {teams} Teams by {rounds} Rounds Snake Draft Grid in {t[0]}"
    return doc, _info("draft_board", subj, ["draft board", f"{teams} teams", "snake draft"],
                      ["fantasy football", "draft board", "draft", "template", "grid", "league", "snake draft", "chart",
                       "american football", "august", "party", "printable"], [bg, t[2], t[3]], bg, kind="infographic",
                      focus=["fantasy football draft board", "draft board", "fantasy football"], short="Fantasy Football Draft Board")


STYLES = {"playbook_card": "Football playbook card (real plays)", "coach_board": "Coach's tactics board (chalk / whiteboard)",
          "bball_halfcourt": "Basketball half-court play", "soccer_formation": "Soccer formation lineup",
          "cone_drill": "Agility / cone drill diagram", "score_bug": "Score bug and scoreboard templates",
          "gameday_poster": "Game day poster", "bracket": "Tournament bracket", "equipment_icons": "Sports equipment icon set",
          "jersey": "Jersey template front and back", "sports_awards": "Award ribbons, medals and badges",
          "stadium_bg": "Night stadium background", "sport_pattern": "Sports balls pattern", "field_closeup": "Field close-up",
          "big_game": "Big game party design", "draft_board": "Fantasy football draft board"}
GENERATORS = {"playbook_card": playbook_card, "coach_board": coach_board, "bball_halfcourt": bball_halfcourt,
              "soccer_formation": soccer_formation, "cone_drill": cone_drill, "score_bug": score_bug,
              "gameday_poster": gameday_poster, "bracket": bracket, "equipment_icons": equipment_icons, "jersey": jersey,
              "sports_awards": award_badges, "stadium_bg": stadium_bg, "sport_pattern": sport_pattern,
              "field_closeup": field_closeup, "big_game": big_game, "draft_board": draft_board}


def _again(name):
    """Made again in redo1: looked up when it is first drawn, as that module needs this one."""
    def gen(rng, W, H, pal=None):
        from . import redo1
        return getattr(redo1, name)(rng, W, H, pal)
    return gen


STYLES['field_closeup'], GENERATORS['field_closeup'] = 'Field from ground level (stadium)', _again('field_closeup')
