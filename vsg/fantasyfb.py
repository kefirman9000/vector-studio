"""Fantasy football: draft boards, weekly matchup cards, league standings, draft cheat sheets, champion trophies and
belts, the last-place toilet bowl trophy, position and league icons, trade offer cards, sticker sets and draft party
invitations. All generic: placeholder team and player names, no real players, teams or leagues."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, star, smooth_closed, mix, shade, luminance
from .brand import Pen, _ribbon, _shield_path
from . import sports3 as S3
from .awards import _trophy

TEAMS = S3.TEAMS
POS = {"QB": "#E11D48", "RB": "#16A34A", "WR": "#2563EB", "TE": "#F59E0B", "FLEX": "#0EA5E9", "K": "#8B5CF6", "DEF": "#6B7280"}
LINEUP = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "K", "DEF"]
TEAM_NAMES = ["TEAM ALPHA", "TEAM BRAVO", "HOME TEAM", "AWAY TEAM", "TEAM ONE", "TEAM TWO", "THE CHAMPS", "THE UNDERDOGS",
              "TOUCHDOWN CREW", "END ZONE KINGS", "BLITZ SQUAD", "GRIDIRON GANG", "RED ZONE", "HAIL MARYS"]


def _info(style, subject, motifs, tags, colors, bg, focus, short, kind="background"):
    i = S3._info(style, subject, motifs, ["fantasy football", "american football", "fantasy league", "football season"] + tags,
                 colors, bg, kind=kind, focus=focus, short=short, size="large_digital",
                 must=["fantasy football", "vector", "illustration"])
    i["ss_categories"] = ["Sports/Recreation", "Signs/Symbols"]
    return i


def _scheme(rng, dark=None):
    t = rng.choice(TEAMS)
    dark = rng.random() < 0.6 if dark is None else dark
    if dark:
        return t, t[1], mix(t[1], "#FFFFFF", 0.08), "#FFFFFF", t[3] if t[3] != "#FFFFFF" else t[2]
    return t, t[4], "#FFFFFF", t[1], t[2]


def _chip(pen, x, y, w, h, pos, txt_h=None):
    pen(rounded_rect(x, y, w, h, h * 0.22), fill=POS[pos])
    pen.text(pos, x + w / 2, y + h / 2, txt_h or h * 0.42, "#FFFFFF", w * 0.84, 1.8, role="heading")


def _bar(pen, x, y, w, h, col):
    pen(rounded_rect(x, y, w, h, h / 2), fill=col)


# ------------------------------------------------------------------ 1. weekly matchup card
def ff_matchup(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    a, b = rng.sample(TEAM_NAMES, 2)
    wk = rng.randint(1, 17)
    sa = round(rng.uniform(85, 165), 1)
    sb = round(rng.uniform(85, 165), 1)
    pad = m * 0.05
    head = H * 0.2
    pen(rounded_rect(pad, pad, W - 2 * pad, head, m * 0.02), fill=card)
    pen.text(f"WEEK {wk}  MATCHUP", W / 2, pad + head * 0.18, head * 0.12, mix(ink, card, 0.3), W * 0.4, 1.6)
    for side, (nm, sc) in zip((-1, 1), ((a, sa), (b, sb))):
        cx = W / 2 + side * W * 0.24
        pen(circle(cx - side * W * 0.13, pad + head * 0.55, head * 0.24), fill=acc if side < 0 else shade(acc, -0.3))
        pen.text(nm[:2] if " " not in nm else "".join(w[0] for w in nm.split()[:2]), cx - side * W * 0.13, pad + head * 0.55,
                 head * 0.17, card if luminance(acc) > 0.5 else "#FFFFFF", head * 0.4, 1.8, role="heading")
        pen.text(nm, cx + side * W * 0.02, pad + head * 0.42, head * 0.12, ink, W * 0.2, 1.7, role="heading")
        win = (sc > (sb if side < 0 else sa))
        pen.text(f"{sc:.1f}", cx + side * W * 0.02, pad + head * 0.72, head * 0.26, acc if win else mix(ink, card, 0.35), W * 0.2, 2.0,
                 role="heading")
    pen.text("VS", W / 2, pad + head * 0.58, head * 0.16, mix(ink, card, 0.4), W * 0.08, 1.8, role="heading")
    p = sa / (sa + sb)                                            # win probability bar
    by = pad + head * 1.12
    _bar(pen, pad, by, W - 2 * pad, m * 0.018, shade(acc, -0.35) if luminance(acc) > 0.2 else "#9CA3AF")
    _bar(pen, pad, by, (W - 2 * pad) * p, m * 0.018, acc)
    pen.text(f"WIN PROBABILITY  {round(p * 100)}%", pad + (W - 2 * pad) * 0.12, by + m * 0.045, m * 0.018, mix(ink, bg, 0.2), W * 0.3, 1.5)
    rows = LINEUP
    top = by + m * 0.08
    rh = (H - pad - top) / len(rows)
    for i, pos in enumerate(rows):
        y = top + i * rh
        pen(rounded_rect(pad, y + rh * 0.08, W - 2 * pad, rh * 0.84, rh * 0.18), fill=card)
        _chip(pen, W / 2 - rh * 0.45, y + rh * 0.2, rh * 0.9, rh * 0.6, pos)
        for side in (-1, 1):
            base = W / 2 + side * (rh * 0.75)
            nx = base + side * W * 0.04
            w_ = W * rng.uniform(0.12, 0.2)
            _bar(pen, nx if side > 0 else nx - w_, y + rh * 0.32, w_, rh * 0.16, mix(ink, card, 0.65))
            _bar(pen, nx if side > 0 else nx - w_ * 0.6, y + rh * 0.56, w_ * 0.6, rh * 0.1, mix(ink, card, 0.8))
            pts = round(rng.uniform(0, 32), 1)
            px_ = W - pad - W * 0.05 if side > 0 else pad + W * 0.05
            pen.text(f"{pts:.1f}", px_, y + rh / 2, rh * 0.3, ink, W * 0.08, 1.7, role="heading")
    subj = f"Fantasy Football Weekly Matchup Card Template, Week {wk} Versus Scoreboard with Starting Lineup, Positions and Points in {t[0]}"
    return doc, _info("ff_matchup", subj, ["matchup", f"week {wk}", "lineup", "scoreboard"],
                      ["matchup", "head to head", "scoreboard", "lineup", "roster", "points", "quarterback", "running back",
                       "wide receiver", "tight end", "template", "app ui", "social media"], [bg, card, acc], bg,
                      ["fantasy football matchup", "fantasy football", "weekly matchup"], "Fantasy Football Matchup Card")


# ------------------------------------------------------------------ 2. league standings
def ff_standings(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    n = rng.choice([8, 10, 12])
    names = rng.sample(TEAM_NAMES, min(n, len(TEAM_NAMES))) + [f"TEAM {k}" for k in range(len(TEAM_NAMES), n)]
    games = rng.randint(6, 14)
    recs = []
    for nm in names:
        w = rng.randint(0, games)
        recs.append((nm, w, games - w, round(rng.uniform(80, 140) * games, 1), round(rng.uniform(80, 140) * games, 1),
                     rng.choice(["W", "L"]) + str(rng.randint(1, 4))))
    recs.sort(key=lambda r: (-r[1], -r[3]))
    pad = m * 0.05
    pen.text("LEAGUE STANDINGS", W / 2, pad + m * 0.04, m * 0.05, ink, W * 0.7, 1.9, role="heading")
    pen.text(f"WEEK {games}  REGULAR SEASON", W / 2, pad + m * 0.09, m * 0.02, mix(ink, bg, 0.35), W * 0.5, 1.5)
    top = pad + m * 0.14
    cols = [("RK", 0.05), ("TEAM", 0.3), ("W-L", 0.55), ("PF", 0.67), ("PA", 0.79), ("STRK", 0.91)]
    rh = (H - pad - top) / (n + 1)
    pen(rounded_rect(pad, top, W - 2 * pad, rh * 0.9, rh * 0.2), fill=acc)
    for lab, fx in cols:
        pen.text(lab, pad + (W - 2 * pad) * fx, top + rh * 0.45, min(rh * 0.3, (W - 2 * pad) * 0.026),
                 "#FFFFFF" if luminance(acc) < 0.6 else "#111111", (W - 2 * pad) * 0.09, 1.7, role="heading")
    cut = rng.choice([4, 6])
    for i, (nm, w, l_, pf, pa, stk) in enumerate(recs):
        y = top + rh * (i + 1)
        pen(rounded_rect(pad, y + rh * 0.06, W - 2 * pad, rh * 0.86, rh * 0.18), fill=card if i % 2 == 0 else mix(card, bg, 0.5))
        vals = [str(i + 1), nm, f"{w}-{l_}", f"{pf:.0f}", f"{pa:.0f}", stk]
        th = min(rh * 0.3, (W - 2 * pad) * 0.028)              # narrow pages: smaller text so the numbers stay apart
        for (lab, fx), v in zip(cols, vals):
            col = ink if lab != "STRK" else ("#16A34A" if v.startswith("W") else "#DC2626")
            pen.text(v, pad + (W - 2 * pad) * fx, y + rh * 0.5, th, col, (W - 2 * pad) * (0.22 if lab == "TEAM" else 0.09), 1.6,
                     role="heading" if lab in ("RK", "TEAM") else None)
        if i == 0:
            S3._trophy_icon(pen, pad + (W - 2 * pad) * 0.12, y + rh * 0.5, rh * 0.75, "#D4AF37")
        if i + 1 == cut:                                           # the playoff line
            yy = y + rh * 0.97
            for k in range(40):
                x = pad + (W - 2 * pad) * k / 40
                pen(rect(x, yy - m * 0.002, (W - 2 * pad) / 80, m * 0.004), fill=acc)
            pen.text("PLAYOFF LINE", W - pad - W * 0.07, yy - rh * 0.18, rh * 0.18, acc, W * 0.12, 1.5)
    subj = f"Fantasy Football League Standings Table Template, {n} Teams with Wins, Losses, Points For and Against and Playoff Line"
    return doc, _info("ff_standings", subj, ["standings", f"{n} teams", "playoff line", "trophy"],
                      ["standings", "league table", "leaderboard", "rankings", "wins", "losses", "points for", "playoffs",
                       "template", "chart", "stats", "season"], [bg, card, acc], bg,
                      ["fantasy football standings", "league standings", "fantasy football"], "Fantasy Football Standings Table",
                      kind="infographic")


# ------------------------------------------------------------------ 3. draft cheat sheet
def ff_cheatsheet(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    pad = m * 0.05
    pen.text(rng.choice(["DRAFT CHEAT SHEET", "FANTASY RANKINGS", "DRAFT DAY RANKINGS"]), W / 2, pad + m * 0.04, m * 0.05, ink, W * 0.8,
             1.9, role="heading")
    pos = ["QB", "RB", "WR", "TE", "K", "DEF"] if W >= H * 0.9 else ["QB", "RB", "WR", "TE"]
    n = {"QB": 20, "RB": 40, "WR": 40, "TE": 20, "K": 12, "DEF": 12}
    rows = max(n[p] for p in pos)
    rows = min(rows, 30)
    cw = (W - 2 * pad) / len(pos)
    top = pad + m * 0.11
    rh = (H - pad - top) / (rows + 1.2)
    tier_cols = [mix(card, c, 0.18) for c in ("#16A34A", "#2563EB", "#F59E0B", "#DC2626", "#6B7280")]
    for j, p in enumerate(pos):
        x = pad + j * cw
        _chip(pen, x + cw * 0.08, top, cw * 0.84, rh, p, rh * 0.55)
        k = min(n[p], rows)
        tiers = sorted(rng.sample(range(2, k), min(3, k - 3)))
        tier = 0
        for i in range(k):
            if tier < len(tiers) and i == tiers[tier]:
                tier += 1
            y = top + rh * (1.2 + i)
            pen(rect(x + cw * 0.08, y, cw * 0.84, rh * 0.92), fill=tier_cols[min(tier, 4)])
            pen.text(str(i + 1), x + cw * 0.15, y + rh * 0.46, rh * 0.42, mix(ink, card, 0.25), cw * 0.12, 1.5)
            _bar(pen, x + cw * 0.25, y + rh * 0.34, cw * rng.uniform(0.35, 0.55), rh * 0.24, mix(ink, card, 0.72))
            pen(rect(x + cw * 0.82, y + rh * 0.22, rh * 0.5, rh * 0.5), stroke=mix(ink, card, 0.5), width=max(1.0, m * 0.0012))
    subj = f"Fantasy Football Draft Cheat Sheet Template, Rankings by Position with Tiers and Check Boxes in {t[0]}"
    return doc, _info("ff_cheatsheet", subj, ["cheat sheet", "rankings", "tiers", "checkboxes"],
                      ["cheat sheet", "draft", "rankings", "tiers", "printable", "template", "quarterback", "running back",
                       "wide receiver", "tight end", "kicker", "defense", "draft day", "checklist"], [bg, card, acc], bg,
                      ["fantasy football cheat sheet", "draft cheat sheet", "fantasy rankings"], "Fantasy Football Draft Cheat Sheet",
                      kind="infographic")


# ------------------------------------------------------------------ 4. champion trophy and belt
def _football_shape(pen, cx, cy, w, col, lace="#FFFFFF"):
    pen(Path().M(cx - w / 2, cy).C(cx - w * 0.25, cy - w * 0.34, cx + w * 0.25, cy - w * 0.34, cx + w / 2, cy)
        .C(cx + w * 0.25, cy + w * 0.34, cx - w * 0.25, cy + w * 0.34, cx - w / 2, cy).Z(), fill=col)
    pen(Path().M(cx - w * 0.16, cy).L(cx + w * 0.16, cy), stroke=lace, width=w * 0.035)
    for k in range(-2, 3):
        x = cx + k * w * 0.07
        pen(Path().M(x, cy - w * 0.05).L(x, cy + w * 0.05), stroke=lace, width=w * 0.03)


def ff_trophy(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    belt = rng.random() < 0.45
    yr = rng.choice([2026, 2027, "SEASON"])
    gold, gl, gd = "#D4AF37", "#F5DC7A", "#9C7A1C"
    if belt:
        bw, bh = W * 0.86, m * 0.2
        cy = H * 0.5
        strap = rng.choice(["#111111", t[1] if luminance(t[1]) < 0.3 else "#1F2937", "#7B1E2B"])
        pen(rounded_rect(W / 2 - bw / 2, cy - bh / 2, bw, bh, bh * 0.2), fill=strap)
        for side in (-1, 1):                                       # side plates
            for k in (0.22, 0.36):
                x = W / 2 + side * bw * k
                pen(_shield_path(x, cy, bh * 0.55, bh * 0.7), fill=gold)
                pen(_shield_path(x, cy, bh * 0.45, bh * 0.6), fill=gd)
                _football_shape(pen, x, cy - bh * 0.02, bh * 0.3, gl, gd)
        pw, ph = m * 0.46, m * 0.42                               # centre plate
        P = [(W / 2 + pw / 2 * math.cos(a), cy + ph / 2 * math.sin(a) * (1.0 if math.sin(a) > 0 else 0.92)) for a in
             [i / 60 * math.tau for i in range(60)]]
        pen(polygon(P), fill=gold)
        P2 = [(W / 2 + (x - W / 2) * 0.88, cy + (y - cy) * 0.88) for x, y in P]
        pen(polygon(P2), fill=gd)
        P3 = [(W / 2 + (x - W / 2) * 0.82, cy + (y - cy) * 0.82) for x, y in P]
        pen(polygon(P3), fill=gl)
        for i in range(16):                                        # gems
            a = i / 16 * math.tau
            pen(circle(W / 2 + pw * 0.455 * math.cos(a), cy + ph * 0.455 * math.sin(a), m * 0.008), fill=["#E11D48", "#2563EB"][i % 2])
        _football_shape(pen, W / 2, cy - ph * 0.12, pw * 0.36, gd, gl)
        pen.text("FANTASY", W / 2, cy + ph * 0.1, ph * 0.075, gd, pw * 0.5, 1.9, role="heading")
        pen.text("CHAMPION", W / 2, cy + ph * 0.21, ph * 0.09, gd, pw * 0.56, 2.0, role="heading")
        pen(star(W / 2, cy - ph * 0.36, ph * 0.05, ph * 0.02, 5), fill=gd)
        what = "Championship Belt"
    else:
        _trophy(pen, rng, W / 2, H * 0.72, m * 0.52, "gold", rng.choice(["cup", "goblet"]))
        _football_shape(pen, W / 2, H * 0.2, m * 0.2, "#7A3E1D")
        _ribbon(pen, W / 2, H * 0.83, min(W * 0.7, m * 0.9), m * 0.09, acc, shade(acc, -0.3), "LEAGUE CHAMPION",
                "#FFFFFF" if luminance(acc) < 0.6 else "#111111")
        pen.text(f"FANTASY FOOTBALL {yr}", W / 2, H * 0.93, m * 0.03, ink, W * 0.8, 1.7, role="heading")
        what = "Champion Trophy"
    subj = f"Fantasy Football {what}, Gold League Winner Award with Football for the Season Champion"
    return doc, _info("ff_trophy", subj, [what.lower(), "league champion", "gold", "football"],
                      ["champion", "trophy", "championship belt", "winner", "gold", "award", "league champion", "first place",
                       "victory", "title", "prize", "celebration"], [bg, gold, acc], bg,
                      ["fantasy football trophy", "league champion", "championship belt" if belt else "champion trophy"],
                      f"Fantasy Football {what}", kind="icons")


# ------------------------------------------------------------------ 5. last place (toilet bowl) trophy
def ff_last_place(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng, dark=rng.random() < 0.4)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    metal = rng.choice([("#D4AF37", "#F5DC7A", "#9C7A1C"), ("#B87333", "#E0A070", "#7A4A1F"), ("#B4BAC2", "#E8ECF0", "#7B828B")])
    base, light, dark = metal
    cx, by = W / 2, H * 0.78
    s = m * 0.5
    pen(rounded_rect(cx - s * 0.5, by, s, s * 0.16, s * 0.03), fill="#2B2B2B")          # plinth
    pen(rounded_rect(cx - s * 0.42, by - s * 0.08, s * 0.84, s * 0.1, s * 0.02), fill=shade("#2B2B2B", 0.15))
    pen(rect(cx - s * 0.08, by - s * 0.26, s * 0.16, s * 0.2), fill=dark)                # stem
    pen(polygon([(cx - s * 0.2, by - s * 0.26), (cx + s * 0.2, by - s * 0.26), (cx + s * 0.12, by - s * 0.32), (cx - s * 0.12, by - s * 0.32)]),
        fill=base)
    bowl_y = by - s * 0.5                                          # the toilet, gilded
    pen(ellipse(cx, bowl_y, s * 0.36, s * 0.2), fill=base)
    pen(ellipse(cx, bowl_y - s * 0.02, s * 0.3, s * 0.13), fill=dark)
    pen(ellipse(cx, bowl_y - s * 0.04, s * 0.24, s * 0.09), fill=shade(dark, -0.2))
    pen(polygon([(cx - s * 0.3, bowl_y + s * 0.04), (cx + s * 0.3, bowl_y + s * 0.04), (cx + s * 0.16, bowl_y + s * 0.2), (cx - s * 0.16, bowl_y + s * 0.2)]),
        fill=base)
    pen(rounded_rect(cx - s * 0.28, bowl_y - s * 0.58, s * 0.56, s * 0.32, s * 0.04), fill=base)   # tank
    pen(rounded_rect(cx - s * 0.3, bowl_y - s * 0.62, s * 0.6, s * 0.06, s * 0.02), fill=light)
    pen(rounded_rect(cx + s * 0.12, bowl_y - s * 0.5, s * 0.1, s * 0.035, s * 0.015), fill=light)    # handle
    pen(Path().M(cx - s * 0.2, bowl_y - s * 0.52).L(cx - s * 0.2, bowl_y - s * 0.3), stroke=light, width=s * 0.025)
    for k in range(3):                                             # sparkles
        a = rng.uniform(0, math.tau)
        pen(star(cx + math.cos(a) * s * 0.55, bowl_y - s * 0.3 + math.sin(a) * s * 0.4, s * 0.04, s * 0.012, 4), fill=light)
    word = rng.choice(["LAST PLACE", "TOILET BOWL CHAMP", "DEAD LAST", "BETTER LUCK NEXT YEAR"])
    _ribbon(pen, cx, by + s * 0.32, min(W * 0.8, s * 1.6), s * 0.15, acc, shade(acc, -0.3), word,
            "#FFFFFF" if luminance(acc) < 0.6 else "#111111")
    pen.text("FANTASY FOOTBALL", cx, H * 0.08, m * 0.04, ink, W * 0.8, 1.8, role="heading")
    subj = f"Funny Fantasy Football Last Place Trophy, Golden Toilet Bowl Award with {word.title()} Ribbon"
    return doc, _info("ff_last_place", subj, ["toilet bowl trophy", "last place", word.lower()],
                      ["last place", "loser", "toilet bowl", "funny", "humor", "joke", "punishment", "trophy", "award",
                       "league", "gag gift", "worst", "shame"], [bg, base, acc], bg,
                      ["fantasy football last place", "toilet bowl trophy", "funny trophy"], "Fantasy Football Last Place Trophy",
                      kind="icons")


# ------------------------------------------------------------------ 6. position and league icons
def ff_icons(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    style_ = rng.choice(["badge", "circle", "square"])
    items = [("QB", None), ("RB", None), ("WR", None), ("TE", None), ("K", None), ("DEF", None), ("FLEX", None),
             ("trade", "trade"), ("waiver", "waiver"), ("injury", "injury"), ("bench", "bench"), ("trophy", "trophy"),
             ("money", "money"), ("pick", "pick"), ("football", "football"), ("whistle", "whistle")]
    n = rng.choice([12, 16])
    pick = items[:7] + rng.sample(items[7:], n - 7)
    cols_ = 4 if W <= H * 1.2 else 6 if n == 12 else 8
    rows = math.ceil(n / cols_)
    cw, ch = W * 0.9 / cols_, H * 0.84 / rows
    s = min(cw, ch) * 0.72
    for i, (name, kind) in enumerate(pick):
        x = W * 0.05 + cw * (i % cols_ + 0.5)
        y = H * 0.08 + ch * (i // cols_ + 0.5)
        col = POS.get(name, acc)
        if style_ == "badge":
            pen(_shield_path(x, y, s * 0.9, s * 1.05), fill=col if kind is None else card)
        elif style_ == "circle":
            pen(circle(x, y, s * 0.5), fill=col if kind is None else card)
        else:
            pen(rounded_rect(x - s * 0.5, y - s * 0.5, s, s, s * 0.18), fill=col if kind is None else card)
        fg = "#FFFFFF" if kind is None else acc
        if kind is None:
            pen.text(name, x, y, s * (0.32 if len(name) <= 2 else 0.24), "#FFFFFF", s * 0.8, 2.0, role="heading")
        elif kind == "trade":
            for d in (-1, 1):
                yy = y + d * s * 0.12
                pen(Path().M(x - d * s * 0.25, yy).L(x + d * s * 0.22, yy), stroke=fg, width=s * 0.06, cap="round")
                pen(polygon([(x + d * s * 0.3, yy), (x + d * s * 0.18, yy - s * 0.08), (x + d * s * 0.18, yy + s * 0.08)]), fill=fg)
        elif kind == "waiver":
            pen(Path().M(x - s * 0.3, y).C(x - s * 0.15, y - s * 0.2, x - s * 0.05, y + s * 0.2, x + s * 0.1, y)
                .C(x + s * 0.2, y - s * 0.12, x + s * 0.28, y + s * 0.1, x + s * 0.32, y), stroke=fg, width=s * 0.06)
            pen(rect(x - s * 0.32, y + s * 0.12, s * 0.64, s * 0.05), fill=fg)
        elif kind == "injury":
            pen(rect(x - s * 0.07, y - s * 0.25, s * 0.14, s * 0.5), fill="#DC2626")
            pen(rect(x - s * 0.25, y - s * 0.07, s * 0.5, s * 0.14), fill="#DC2626")
        elif kind == "bench":
            pen(rect(x - s * 0.3, y - s * 0.05, s * 0.6, s * 0.08), fill=fg)
            pen(rect(x - s * 0.3, y - s * 0.2, s * 0.6, s * 0.07), fill=fg)
            for d in (-0.24, 0.2):
                pen(rect(x + d * s, y + s * 0.03, s * 0.05, s * 0.2), fill=fg)
        elif kind == "trophy":
            S3._trophy_icon(pen, x, y, s * 0.75, "#D4AF37")
        elif kind == "money":
            pen(smooth_closed([(x - s * 0.24, y + s * 0.28), (x - s * 0.28, y), (x - s * 0.1, y - s * 0.16), (x + s * 0.1, y - s * 0.16),
                               (x + s * 0.28, y), (x + s * 0.24, y + s * 0.28)], tension=0.7), fill="#16A34A")
            pen(polygon([(x - s * 0.1, y - s * 0.2), (x + s * 0.1, y - s * 0.2), (x + s * 0.06, y - s * 0.3), (x - s * 0.06, y - s * 0.3)]), fill="#16A34A")
            pen.text("$", x, y + s * 0.06, s * 0.22, "#FFFFFF", s * 0.3, 2.0, role="heading")
        elif kind == "pick":
            pen(rounded_rect(x - s * 0.3, y - s * 0.2, s * 0.6, s * 0.4, s * 0.06), fill=fg)
            pen.text("PICK", x, y - s * 0.06, s * 0.1, card, s * 0.5, 1.8, role="heading")
            pen.text(str(rng.randint(1, 12)), x, y + s * 0.09, s * 0.14, card, s * 0.5, 2.0, role="heading")
        elif kind == "football":
            _football_shape(pen, x, y, s * 0.62, "#7A3E1D")
        else:
            S3._whistle(pen, x, y, s * 0.75, fg)
    subj = "Fantasy Football Icons Set with QB, RB, WR, TE, K, DEF and Flex Position Badges, Trade, Waiver and Injury Icons"
    return doc, _info("ff_icons", subj, ["position badges", "trade", "waiver", "injury"],
                      ["icons", "position", "quarterback", "running back", "wide receiver", "tight end", "kicker", "defense",
                       "flex", "trade", "waiver wire", "injury", "badges", "app icons"], [bg, acc], bg,
                      ["fantasy football icons", "position badges", "fantasy football"], "Fantasy Football Icons Set", kind="icons")


# ------------------------------------------------------------------ 7. trade offer card
def ff_trade(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    pad = m * 0.06
    pen(rounded_rect(pad, pad, W - 2 * pad, H - 2 * pad, m * 0.03), fill=card)
    pen.text("TRADE OFFER", W / 2, pad + m * 0.08, m * 0.06, ink, W * 0.7, 1.9, role="heading")
    pen.text(f"FROM {rng.choice(TEAM_NAMES)}", W / 2, pad + m * 0.135, m * 0.022, mix(ink, card, 0.35), W * 0.6, 1.5)
    colw = (W - 2 * pad) * 0.38
    top = pad + m * 0.2
    give = rng.randint(1, 3)
    get = rng.randint(1, 3)
    for side, (lab, k) in zip((-1, 1), (("YOU GIVE", give), ("YOU GET", get))):
        x0 = W / 2 + side * (W - 2 * pad) * 0.06 - (colw if side < 0 else 0)
        pen.text(lab, x0 + colw / 2, top, m * 0.03, "#DC2626" if side < 0 else "#16A34A", colw, 1.8, role="heading")
        rh = m * 0.11
        for i in range(k):
            y = top + m * 0.05 + i * rh * 1.15
            pen(rounded_rect(x0, y, colw, rh, rh * 0.2), fill=mix(card, ink, 0.07))
            pos = rng.choice(["QB", "RB", "WR", "TE"])
            _chip(pen, x0 + rh * 0.15, y + rh * 0.2, rh * 0.8, rh * 0.6, pos)
            _bar(pen, x0 + rh * 1.15, y + rh * 0.3, colw * 0.45, rh * 0.15, mix(ink, card, 0.6))
            _bar(pen, x0 + rh * 1.15, y + rh * 0.56, colw * 0.28, rh * 0.1, mix(ink, card, 0.78))
            pen.text(f"{rng.uniform(8, 24):.1f}", x0 + colw - rh * 0.55, y + rh / 2, rh * 0.25, ink, rh, 1.7, role="heading")
    cy = top + m * 0.15                                           # swap arrows in the middle
    for d in (-1, 1):
        yy = cy + d * m * 0.03
        pen(Path().M(W / 2 - d * m * 0.05, yy).L(W / 2 + d * m * 0.04, yy), stroke=acc, width=m * 0.008, cap="round")
        pen(polygon([(W / 2 + d * m * 0.065, yy), (W / 2 + d * m * 0.035, yy - m * 0.02), (W / 2 + d * m * 0.035, yy + m * 0.02)]), fill=acc)
    by = H - pad - m * 0.14
    for side, (lab, col) in zip((-1, 1), (("DECLINE", "#DC2626"), ("ACCEPT", "#16A34A"))):
        bx = W / 2 + side * W * 0.15
        pen(rounded_rect(bx - W * 0.12, by, W * 0.24, m * 0.08, m * 0.04), fill=col)
        pen.text(lab, bx, by + m * 0.04, m * 0.03, "#FFFFFF", W * 0.2, 1.8, role="heading")
    subj = f"Fantasy Football Trade Offer Card Template, You Give and You Get Players with Accept and Decline Buttons in {t[0]}"
    return doc, _info("ff_trade", subj, ["trade offer", "accept", "decline", "players"],
                      ["trade", "trade offer", "deal", "negotiation", "accept", "decline", "players", "roster", "app ui",
                       "notification", "template", "swap"], [bg, card, acc], bg,
                      ["fantasy football trade", "trade offer", "fantasy football"], "Fantasy Football Trade Offer Card")


# ------------------------------------------------------------------ 8. stickers and badges
STICKER_WORDS = ["LEAGUE CHAMP", "COMMISSIONER", "DRAFT DAY", "FANTASY FOOTBALL WIDOW", "TRADE BAIT", "WAIVER WIRE HERO",
                 "SMACK TALK", "PLAYOFF BOUND", "BENCHED", "FIRST PICK", "SLEEPER PICK", "IN IT TO WIN IT", "SUNDAY FUNDAY",
                 "FANTASY ADDICT", "SET YOUR LINEUP", "MY TEAM MY RULES"]


def ff_stickers(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng, dark=False)
    bg = rng.choice(["#FFFFFF", t[4], "#F3F4F6"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    n = rng.choice([4, 6, 9])
    words = rng.sample(STICKER_WORDS, n)
    cols_ = 3 if n == 9 else (2 if W <= H * 1.2 else n // 2 if n == 4 else 3)
    rows = math.ceil(n / cols_)
    cw, ch = W / cols_, H / rows
    s = min(cw, ch) * 0.8
    palette = [t[1], t[2], acc, "#16A34A", "#E11D48", "#1D4ED8", "#F59E0B"]
    for i, w in enumerate(words):
        x, y = cw * (i % cols_ + 0.5), ch * (i // cols_ + 0.5)
        c = palette[i % len(palette)]
        kind = rng.choice(["circle", "shield", "ribbon", "star"])
        pen(circle(x, y, s * 0.52) if kind == "circle" else _shield_path(x, y, s * 0.95, s * 1.05) if kind == "shield" else
            star(x, y, s * 0.55, s * 0.42, 16) if kind == "star" else rounded_rect(x - s * 0.55, y - s * 0.3, s * 1.1, s * 0.6, s * 0.1),
            fill="#FFFFFF")                                         # die-cut white edge
        r = 0.88
        pen(circle(x, y, s * 0.52 * r) if kind == "circle" else _shield_path(x, y, s * 0.95 * r, s * 1.05 * r) if kind == "shield" else
            star(x, y, s * 0.55 * r, s * 0.42 * r, 16) if kind == "star" else rounded_rect(x - s * 0.5, y - s * 0.26, s, s * 0.52, s * 0.08),
            fill=c)
        _football_shape(pen, x, y - s * (0.2 if kind != "ribbon" else 0.12), s * 0.22, "#7A3E1D" if luminance(c) > 0.35 else "#C8864E")
        parts = w.split()
        lines = [" ".join(parts[:len(parts) // 2 + len(parts) % 2]), " ".join(parts[len(parts) // 2 + len(parts) % 2:])] if len(parts) > 2 else [w]
        for k, ln in enumerate(lines):
            if ln:
                pen.text(ln, x, y + s * (0.05 + k * 0.14) - (s * 0.05 if len(lines) > 1 else 0), s * 0.1, "#FFFFFF",
                         s * (0.6 if kind in ("star", "shield") else 0.8), 1.9,
                         role="heading")
    subj = f"Fantasy Football Sticker Set of {n}, Funny Badges with {', '.join(w.title() for w in words[:3])} and More"
    return doc, _info("ff_stickers", subj, [w.lower() for w in words[:5]] + ["stickers"],
                      ["stickers", "badges", "funny", "quotes", "sayings", "decals", "print", "shirt design", "gift",
                       "commissioner", "champ", "draft day", "lettering"], [bg] + palette[:3], bg,
                      ["fantasy football stickers", "fantasy football badges", "fantasy football"], f"Fantasy Football Sticker Set of {n}",
                      kind="icons")


# ------------------------------------------------------------------ 9. draft party invitation
def ff_draft_party(rng, W, H, pal):
    t, bg, card, ink, acc = _scheme(rng, dark=True)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    m = min(W, H)
    cols_, rows = 10, 7                                            # a faint draft board behind everything
    gw, gh = W / cols_, H / rows
    for r_ in range(rows):
        for c_ in range(cols_):
            if rng.random() < 0.55:
                pen(rect(c_ * gw + 2, r_ * gh + 2, gw - 4, gh - 4), fill=mix(bg, rng.choice(list(POS.values())), 0.16))
    pen(rect(0, H * 0.26, W, H * 0.48), fill=mix(bg, "#000000", 0.35))
    pen.text(rng.choice(["FANTASY DRAFT PARTY", "DRAFT NIGHT", "FANTASY FOOTBALL DRAFT"]), W / 2, H * 0.36, m * 0.08, "#FFFFFF", W * 0.88, 2.0,
             role="heading")
    _football_shape(pen, W / 2, H * 0.5, m * 0.2, "#8B4513")
    pen.text(rng.choice(["JOIN THE DRAFT", "YOU ARE INVITED", "SAVE THE DATE"]), W / 2, H * 0.62, m * 0.035, acc, W * 0.7, 1.8, role="heading")
    pen.text(rng.choice(["AUGUST 28  7 PM", "SATURDAY  6 PM", "SUNDAY  NOON", "FRIDAY  8 PM"]), W / 2, H * 0.82, m * 0.04, "#FFFFFF", W * 0.7, 1.7)
    pen.text("PIZZA   DRINKS   BRAGGING RIGHTS", W / 2, H * 0.9, m * 0.025, mix("#FFFFFF", bg, 0.3), W * 0.8, 1.5)
    subj = f"Fantasy Football Draft Party Invitation Template with Football and Draft Board Background in {t[0]}"
    return doc, _info("ff_draft_party", subj, ["draft party", "invitation", "football"],
                      ["draft party", "invitation", "invite", "flyer", "party", "draft night", "event", "august",
                       "template", "poster", "social media"], [bg, acc], bg,
                      ["fantasy draft party", "fantasy football invitation", "draft party"], "Fantasy Football Draft Party Invitation")


STYLES = {"ff_draft_board": "Draft board", "ff_matchup": "Weekly matchup card", "ff_standings": "League standings table",
          "ff_cheatsheet": "Draft cheat sheet", "ff_trophy": "Champion trophy or belt", "ff_last_place": "Last place toilet bowl trophy",
          "ff_icons": "Position badges and league icons", "ff_trade": "Trade offer card", "ff_stickers": "Stickers and badges",
          "ff_draft_party": "Draft party invitation"}


def ff_draft_board(rng, W, H, pal):
    doc, info = S3.draft_board(rng, W, H, pal)
    info["style"] = "ff_draft_board"
    return doc, info


GENERATORS = {"ff_draft_board": ff_draft_board, "ff_matchup": ff_matchup, "ff_standings": ff_standings,
              "ff_cheatsheet": ff_cheatsheet, "ff_trophy": ff_trophy, "ff_last_place": ff_last_place, "ff_icons": ff_icons,
              "ff_trade": ff_trade, "ff_stickers": ff_stickers, "ff_draft_party": ff_draft_party}
