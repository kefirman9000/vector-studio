"""Flat cartoon people (the Storyset / Freepik concept illustration look), drawn from a real skeleton.

A person is posed by joint angles (shoulders, elbows, hips, knees, torso lean, head tilt), so any pose works, and drawn
in flat colours: rounded limbs, a torso with clothing, hands, shoes, a head with hair and an optional simple face.

Angles are in degrees in the picture plane: 0 points straight down, 90 points forward (the way the person faces),
180 points up, negative points backward. Elbows bend forward (positive), knees bend backward (positive = bent).

person(doc, x, ground, height, pose, look, facing) draws one; POSES holds the named poses, random_pose() makes new
ones within joint limits, and check() tells whether a drawn pose is sound (used by the stress test)."""
import math

from .core import Shape, Path, subpaths, polygon, circle, ellipse, rounded_rect, rect, smooth_closed, smooth_open, mix, luminance

# body proportions in units of 1/100 of standing height
HEAD_R = 4.95
NECK = 2.8
TORSO = 29.5          # shoulder line to hip line
SHOULDER_W = 8.6      # half width
HIP_W = 6.2
UPPER_ARM = 16.5
FOREARM = 15.0
HAND = 3.2
THIGH = 25.0
SHIN = 24.0
FOOT = 6.8

# body types: multipliers on head, torso, arm and leg lengths and on width (build)
ARCHETYPES = {
    "standard": dict(head=1.0, torso=1.0, arm=1.0, leg=1.0, build=1.0),
    "tall":     dict(head=0.95, torso=1.05, arm=1.05, leg=1.09, build=0.95),
    "petite":   dict(head=1.04, torso=0.95, arm=0.95, leg=0.93, build=0.92),
    "stocky":   dict(head=1.0, torso=1.0, arm=0.98, leg=0.95, build=1.22),
    "athletic": dict(head=0.97, torso=1.04, arm=1.03, leg=1.03, build=1.1),
    # the "corporate Memphis" look: tiny head, long limbs, big hands and feet (used for a whole scene, not mixed in)
    "chunky":   dict(head=1.3, torso=0.95, arm=0.88, leg=0.8, build=1.6, hands=0.85, feet=0.7),   # pop graffiti figures
    "memphis":  dict(head=0.64, torso=1.04, arm=1.22, leg=1.28, build=1.16, hands=1.55, feet=1.65),   # tiny head, long limbs
}
BODY_TYPES = ["standard", "tall", "petite", "stocky", "athletic"]      # the ones mixed in a crowd


def dims_for(arch="standard"):
    """Bone lengths and widths for a body type (in 1/100 of the standard height)."""
    a = ARCHETYPES.get(arch, ARCHETYPES["standard"])
    return dict(head_r=HEAD_R * a["head"], neck=NECK * a["torso"], torso=TORSO * a["torso"], shoulder_w=SHOULDER_W * a["build"],
                hip_w=HIP_W * a["build"], upper_arm=UPPER_ARM * a["arm"], forearm=FOREARM * a["arm"], hand=HAND * a.get("hands", 1.0),
                thigh=THIGH * a["leg"], shin=SHIN * a["leg"], foot=FOOT * a.get("feet", 1.0), build=a["build"],
                hands=a.get("hands", 1.0), feet=a.get("feet", 1.0))


# joint limits used by random_pose
LIMITS = {"lean": (-12, 25), "tilt": (-20, 20), "shoulder": (-60, 200), "elbow": (0, 150), "hip": (-40, 110), "knee": (0, 140)}

# name: (lean, tilt, back arm (shoulder, elbow), front arm, back leg (hip, knee), front leg, extras)
POSES = {
    "stand":        (0, 0, (-8, 10), (8, 12), (-3, 0), (4, 0), {}),
    "relaxed":      (2, 5, (-5, 25), (12, 35), (-6, 4), (8, 8), {}),
    "walk":         (4, 0, (25, 20), (-25, 15), (-22, 12), (22, 6), {}),
    "run":          (14, -5, (55, 95), (-45, 70), (-35, 75), (50, 40), {"air": 6}),
    "wave":         (0, 6, (-8, 12), (105, 75), (-3, 0), (5, 0), {}),               # elbow out, forearm up: a friendly wave
    "point_up":     (0, -10, (-6, 10), (122, 38), (-4, 0), (6, 4), {"hand": "point"}),     # up and out, not straight up
    "point":        (-2, 0, (-8, 12), (70, 30), (-6, 0), (8, 4), {"hand": "point"}),
    "present":      (-4, 6, (-10, 15), (55, 40), (-8, 0), (10, 4), {}),          # an open hand, elbow soft
    "phone_call":   (0, 10, (-8, 12), (40, 145), (-3, 0), (5, 4), {"hold": "phone_ear"}),
    "phone_look":   (6, 18, (-6, 14), (25, 120), (-3, 0), (5, 4), {"hold": "phone"}),
    "tablet":       (4, 15, (20, 95), (30, 100), (-4, 0), (6, 4), {"hold": "tablet"}),
    "think":        (0, 12, (15, 110), (35, 150), (-3, 0), (6, 6), {}),
    "celebrate":    (-6, -12, (160, 30), (165, 25), (-8, 0), (10, 6), {}),
    "jump":         (-4, -10, (150, 40), (170, 30), (15, 110), (55, 115), {"air": 16}),
    "shrug":        (0, 8, (40, 120), (45, 120), (-4, 0), (6, 0), {}),
    "carry":        (6, 4, (55, 50), (62, 55), (-10, 6), (12, 8), {"hold": "box"}),
    "reach":        (-8, -15, (-6, 15), (168, 28), (-2, 0), (4, 0), {"tiptoe": True}),
    "hands_hips":   (0, 0, (-35, 120), (35, 120), (-6, 0), (8, 0), {}),
    "sit":          (6, 4, (20, 60), (40, 70), (90, 90), (92, 92), {"sit": True}),
    "sit_type":     (12, 12, (55, 60), (62, 55), (88, 92), (92, 88), {"sit": True}),
    "sit_relax":    (-10, -4, (-20, 20), (25, 50), (80, 70), (95, 95), {"sit": True}),
    "sit_laptop":   (8, 18, (45, 80), (52, 75), (90, 90), (90, 95), {"sit": True, "hold": "laptop_lap",
                                                                         "targets": {"f": (13.0, 25.0), "b": (14.5, 24.0)}}),
    "kneel":        (2, 6, (-6, 20), (60, 70), (-10, 95), (85, 95), {"kneel": True}),
    "thumbs_up":    (0, 6, (-8, 12), (40, 120), (-4, 0), (6, 4), {"hold": "thumb"}),
    "coffee":       (2, 6, (-8, 14), (40, 125), (-4, 0), (6, 4), {"hold": "cup"}),
    "read":         (8, 18, (35, 85), (42, 88), (-3, 0), (5, 2), {"hold": "book"}),
    "walk_phone":   (5, 20, (22, 18), (28, 118), (-20, 10), (20, 5), {"hold": "phone"}),
    "cross_arms":   (-2, 2, (12, 112), (20, 104), (-5, 0), (7, 2), {"targets": {"f": (-10.0, 12.5), "b": (10.0, 11.5)}}),
    "pockets":      (-3, 4, (-12, 38), (8, 40), (-6, 0), (9, 3), {"pockets": True, "targets": {"f": (2.5, 31.5, "back"), "b": (-3.0, 31.0, "back")}}),
    "laptop_stand": (6, 20, (35, 78), (30, 100), (-4, 0), (6, 3), {"hold": "laptop_hand"}),
    "wheelchair":   (0, 2, (10, 25), (14, 30), (86, 62), (90, 66), {"sit": True, "wheelchair": True,
                                                                         "targets": {"f": (-1.0, 27.5), "b": (0.0, 27.0)}}),
    "cane":         (3, 6, (-8, 8), (10, 30), (-4, 0), (5, 2), {"hold": "cane", "targets": {"f": (8.0, 25.5)}}),
    "leap":         (10, -6, (-70, 30), (150, 35), (-55, 80), (75, 70), {"air": 12}),     # a joyful jump forward
    "stride":       (8, 0, (-35, 20), (35, 35), (-35, 15), (42, 12), {}),                   # a long confident step
    "dance":        (-6, -8, (155, 30), (120, 45), (-4, 0), (60, 85), {}),                  # arms up, one knee up
    "hop":          (4, -4, (-30, 60), (140, 40), (-20, 95), (30, 20), {"air": 8}),
    # bouncy, bent-limbed dance poses for the pop graffiti figures (they work for everyone)
    "pop_bounce":   (0, 0, (140, 55), (140, 55), (-20, 45), (35, 60), {}),
    "pop_shimmy":   (4, 6, (60, 95), (-35, 85), (-30, 35), (50, 80), {}),
    "pop_kick":     (-6, 0, (160, 25), (105, 60), (-5, 15), (85, 25), {}),
    "pop_lift":     (0, -6, (168, 25), (172, 25), (-15, 35), (25, 40), {}),
    "pop_step":     (8, 4, (-45, 70), (75, 85), (-35, 40), (40, 55), {}),
    "pop_jump":     (0, -4, (150, 40), (120, 70), (-45, 90), (55, 95), {"air": 14}),
    "sit_floor":    (-8, 4, (-40, 15), (55, 35), (112, 46), (120, 62), {"sit": True, "floor": True}),
}


def _pt(o, ang, length, d):
    """The point length away from o in direction ang (picture-plane degrees, see above)."""
    a = math.radians(ang)
    return (o[0] + d * math.sin(a) * length, o[1] + math.cos(a) * length)


def _hull(pts):
    """Convex hull (monotone chain)."""
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p_ in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p_) <= 0:
            lo.pop()
        lo.append(p_)
    for p_ in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p_) <= 0:
            hi.pop()
        hi.append(p_)
    return lo[:-1] + hi[:-1]


def _ik(s0, target, l1, l2, elbow_down=True, back=None):
    """Two-bone reach from s0 towards target: (elbow, end). Out of reach: the arm points straight at it."""
    dx, dy = target[0] - s0[0], target[1] - s0[1]
    dist = math.hypot(dx, dy) or 1e-6
    r = min(max(dist, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.9)   # never locked straight: an arm always keeps a bend
    base = math.atan2(dy, dx)
    off = math.acos(max(-1.0, min(1.0, (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r))))
    sols = [(s0[0] + math.cos(base + sg * off) * l1, s0[1] + math.sin(base + sg * off) * l1) for sg in (1, -1)]
    if back is not None:                             # back = the facing direction: the elbow goes behind
        e = min(sols, key=lambda q: back * q[0])
    else:
        e = max(sols, key=lambda q: q[1]) if elbow_down else min(sols, key=lambda q: q[1])   # elbows hang down
    end = (s0[0] + dx / dist * r, s0[1] + dy / dist * r)
    if dist <= (l1 + l2) * 0.9:
        end = target
    return e, end


def skeleton(pose, x, ground, h, d=1, arch="standard", reach=None):
    """Joint positions for a pose, in canvas units, the lowest foot on the ground.
    arch: a body type from ARCHETYPES. reach: {"f": (x, y), "b": (x, y)} canvas points the hands should touch
    (a laptop key, a chart, a phone): those arms are solved to reach them instead of using the pose angles."""
    lean, tilt, bk_arm, fr_arm, bk_leg, fr_leg, ex = pose
    Dm = dims_for(arch)
    u = h / 100.0
    J = {"hip": (0.0, 0.0)}
    for side, (hp, knee), sgn in (("b", bk_leg, -1), ("f", fr_leg, 1)):
        h0 = (sgn * d * Dm["hip_w"] * 0.42, 1.0)
        k = _pt(h0, hp, Dm["thigh"], d)
        an = _pt(k, hp - knee, Dm["shin"], d)
        J[side + "_hp"], J[side + "_kn"], J[side + "_an"] = h0, k, an
    # feet: an ankle with limits. relax = the foot square to the shin; it can tip up (dorsiflex) about 25 degrees and
    # point down about 50. A foot on the floor stays flat as long as the ankle allows, then the heel lifts and it
    # rolls onto the toes; a foot in the air relaxes into a slight point.
    floor = max(J["b_an"][1], J["f_an"][1]) + 2.2
    if ex.get("kneel"):
        floor = max(J["b_kn"][1] + 3.0, J["f_an"][1] + 2.2)
    for side, (hp, knee) in (("b", bk_leg), ("f", fr_leg)):
        an = J[side + "_an"]
        relax = (hp - knee) + 90
        lo, hi = relax - 50, relax + 25
        if ex.get("kneel") and side == "b":
            ang = 12                                    # toes tucked under, on the floor
        elif ex.get("tiptoe"):
            ang = max(lo, min(hi, 55))                  # up on the toes
        elif floor - an[1] < 3.0 or ex.get("sit"):
            ang = max(lo, min(hi, 90))                  # flat on the floor if the ankle allows
        else:
            ang = relax - 18                            # in the air: a relaxed point
        J[side + "_ang"] = (ang, 0.0)
        J[side + "_toe"] = _pt(an, ang, Dm["foot"], d)
    # the lowest point goes on the ground line: an ankle (sole under it), a toe (on the toes), or the knee when kneeling
    lowest = max(J["b_an"][1] + 2.2, J["f_an"][1] + 2.2, J["b_toe"][1] + 1.3, J["f_toe"][1] + 1.3)
    if ex.get("kneel"):
        lowest = max(J["b_kn"][1] + 3.0, J["f_an"][1] + 2.2, J["f_toe"][1] + 1.3)
    if ex.get("floor"):                              # sitting on the floor: the hips rest on it
        lowest = max(lowest, 3.2)
    lift = ex.get("air", 0)
    to_local = lambda q: ((q[0] - x) / u, (q[1] - ground) / u + lowest + lift)
    a = math.radians(lean)
    sh = (d * math.sin(a) * Dm["torso"], -math.cos(a) * Dm["torso"])
    J["shoulder"] = sh
    J["neck"] = (sh[0] + d * math.sin(a) * Dm["neck"], sh[1] - math.cos(a) * Dm["neck"])
    ht = math.radians(lean + tilt)
    J["head"] = (J["neck"][0] + d * math.sin(ht) * Dm["head_r"], J["neck"][1] - math.cos(ht) * Dm["head_r"])
    perp = (d * math.cos(a), math.sin(a))            # across the shoulders, towards the front side (mirrors with d)
    reach = reach or {}
    for side, (shoulder, elbow), sgn in (("b", bk_arm, -1), ("f", fr_arm, 1)):
        s0 = (sh[0] + sgn * perp[0] * Dm["shoulder_w"] * 0.62, sh[1] + 3.4 + sgn * perp[1] * Dm["shoulder_w"] * 0.62)
        body_t = ex.get("targets", {}).get(side)       # a pose's own hand target on the body (pockets, crossed arms)
        if side in reach or body_t:                  # the hand (not the wrist) lands on the target
            hl = Dm["hand"] * 0.7
            if side in reach:
                tgt = to_local(reach[side])
            else:                                    # (forward, down) from the shoulder, in body units, follows the facing
                tgt = (s0[0] + d * body_t[0], s0[1] + body_t[1])
            e, end = _ik(s0, tgt, Dm["upper_arm"], Dm["forearm"] + hl,
                         back=d if (body_t and len(body_t) > 2 and body_t[2] == "back") else None)
            fx, fy = _dir(e, end)
            w = (e[0] + fx * Dm["forearm"], e[1] + fy * Dm["forearm"])
            J[side + "_sh"], J[side + "_el"], J[side + "_wr"], J[side + "_hand"] = s0, e, w, end
        else:
            if 80 < shoulder < 178 and elbow < 28:     # a raised arm always bends at the elbow (no stiff salute)
                elbow = 28
            elif 50 < shoulder <= 80 and elbow < 22:   # an arm held out in front keeps a soft bend too
                elbow = 22
            for _ in range(10):
                e = _pt(s0, shoulder, Dm["upper_arm"], d)
                w = _pt(e, shoulder + elbow, Dm["forearm"], d)
                hd = _pt(w, shoulder + elbow, Dm["hand"] * 0.7, d)
                # a hanging back hand that would sit half-hidden on the hip swings a little further back, so it shows
                # cleanly behind the body instead of as a sliver on the trousers
                if side != "b" or ex.get("sit") or ex.get("kneel") or not (-6 < hd[1] < Dm["thigh"] * 0.75) \
                        or abs(hd[0]) > Dm["hip_w"] * 1.55 or shoulder < -40:
                    break
                shoulder -= 4
            J[side + "_sh"], J[side + "_el"], J[side + "_wr"] = s0, e, w
            J[side + "_hand"] = hd
    out = {}
    for k_, (px, py) in J.items():
        if k_.endswith("_ang"):
            continue
        out[k_] = (x + px * u, ground + (py - lowest - lift) * u)
    out["_u"] = u
    out["_d"] = d
    out["_dims"] = Dm
    return out


SKINS = ["#F6D2B5", "#EBB892", "#D49A6A", "#B8784A", "#8C5A36", "#6B4226", "#4E3020"]
HAIRS = ["#1E1A1C", "#2E2421", "#4A3022", "#6E4630", "#A0632F", "#C9A26B", "#E3C48D", "#8E8E93", "#B0412E", "#3B2B4F"]
GREY_HAIRS = ["#D9D9DE", "#C4C5CC", "#A9AAB2", "#E8E6E1"]


def hair_contrast(skin, hair, need=0.14):
    """Keep hair clearly a different shade from the skin. Without it a faceless head with dark hair on dark skin (or
    blonde or grey hair on light skin) reads as one blob, like the back of someone's head, while the neckline still
    shows. Only the hair changes, never the skin: dark hair goes darker (to near black, never grey), light hair
    goes a deeper shade of itself, or lighter if that fails."""
    ls, lh = luminance(skin), luminance(hair)
    if abs(ls - lh) >= need:
        return hair
    if lh < 0.3:                                       # dark hair: deepen it, as far as near black
        for t in (0.25, 0.45, 0.65, 0.85):
            darker = mix(hair, "#000000", t)
            if ls - luminance(darker) >= need:
                return darker
        return mix(hair, "#000000", 0.85)
    for t in (0.2, 0.35, 0.5):                         # light hair (blonde, grey) on light skin: a deeper shade first
        darker = mix(hair, "#000000", t)
        if ls - luminance(darker) >= need:
            return darker
    for t in (0.3, 0.55):
        lighter = mix(hair, "#FFFFFF", t)
        if luminance(lighter) - ls >= need:
            return lighter
    return mix(hair, "#000000", 0.5)


def make_elder(rng, lk):
    """Turn a look into an older person: grey or white hair in a short, neat style."""
    lk["hair"] = rng.choice(GREY_HAIRS)
    lk["hair_style"] = rng.choice(["short", "bob", "bun", "bald", "buzz", "side", "crop"])
    if lk.get("beard") and rng.random() < 0.5:
        lk["beard"] = False
    return lk


HAIR_STYLES = ["short", "short", "crop", "long", "long", "bob", "bun", "ponytail", "curly", "afro", "bald", "side", "wavy", "fringe",
               "locs", "braid", "buzz"]
TOPS = ["shirt", "tee", "jacket", "cardigan", "sweater", "dress", "hoodie"]


def random_look(rng, cols, style="line", ink=None):
    """A random but coherent outfit. style "line": black outlines with white, black and one accent colour (the
    Vectorjuice / Visual Generation look). style "color": outlines with flat colours and skin tones (the Storyset look).
    cols: the scene's colours (the first is the accent)."""
    import random as _r
    rng = rng or _r.Random(0)
    top = rng.choice(["shirt", "tee", "tee", "jacket", "cardigan", "sweater", "hoodie", "dress"])
    hs = rng.choice(HAIR_STYLES)
    if style == "line":
        ink = ink or "#141414"
        W_, A = "#FFFFFF", cols[0]
        B = cols[1] if len(cols) > 1 else A          # a second accent when the picture has one
        tint = mix(A, "#FFFFFF", 0.82)
        c_top = rng.choice([W_, W_, A, A, B, ink])
        c_bot = rng.choice([ink, ink, W_, A, B] if c_top != ink else [W_, A, B])
        if c_bot == c_top:
            c_bot = ink if c_top != ink else W_
        return dict(style="line", ink=ink, skin=W_, hair=ink, hair_style=hs, top=top, c_top=c_top,
                    c_inner=W_ if c_top != W_ else rng.choice([A, ink]), c_bottom=c_bot,
                    bottom=rng.choice(["pants", "pants", "pants", "shorts", "skirt"]) if top != "dress" else "none",
                    shoes=rng.choice([W_, W_, ink]), sleeves=rng.choice(["long", "long", "short"]) if top in ("shirt", "tee", "dress") else "long",
                    face="none", hold=ink, screen=tint, back=lambda c: c,
                **dict(_extras(rng, hs, [A, B, ink]), hat_col=rng.choice([A, B, ink, W_]), bag_col=rng.choice([A, B, ink, W_])))
    if style == "mono":                               # every colour a tone of one hue (the duotone / brand-colour look)
        A = cols[0]
        tone = lambda t: mix(A, "#FFFFFF", t) if t >= 0 else mix(A, "#000000", -t)
        ink = ink or tone(-0.72)
        c_top = rng.choice([tone(0), tone(0.35), tone(-0.35), "#FFFFFF"])
        opts = [t for t in (tone(-0.5), tone(-0.2), tone(0), tone(0.55), "#FFFFFF") if t != c_top]
        c_bot = rng.choice(opts)
        return dict(style="mono", ink=ink, skin=tone(0.84), hair=rng.choice([tone(-0.6), tone(-0.3), ink]), hair_style=hs, top=top,
                    c_top=c_top, c_inner=rng.choice([t for t in ("#FFFFFF", tone(0.7), tone(-0.4)) if t != c_top]), c_bottom=c_bot,
                    bottom=rng.choice(["pants", "pants", "pants", "shorts", "skirt"]) if top != "dress" else "none",
                    shoes=rng.choice(["#FFFFFF", ink, tone(-0.3)]),
                    sleeves=rng.choice(["long", "long", "short"]) if top in ("shirt", "tee", "dress") else "long",
                    face="none", hold=ink, screen=tone(0.75), back=lambda c: mix(c, "#000000", 0.1),
                    **dict(_extras(rng, hs, [tone(0), tone(-0.4), tone(0.5)])))
    look_style = style if style in ("retro", "pastel") else "color"
    if style == "retro":                              # muted mid-century colours, a warm brown line
        cols = list(cols) if cols and cols[0] in sum(RETRO_PALETTES, []) else rng.choice(RETRO_PALETTES)
    elif style == "pastel":                           # soft, light colours with no outline
        cols = [mix(c, "#FFFFFF", 0.42) if luminance(c) < 0.72 else c for c in cols]
    ink = ink or STYLES_PEOPLE[look_style]["ink"]
    c_top = rng.choice(cols)
    if style == "pastel":
        return dict(style="pastel", ink=ink, skin=rng.choice(SKINS), hair=rng.choice(HAIRS), hair_style=hs, top=top, c_top=c_top,
                    c_inner=rng.choice(["#FFFFFF", mix(c_top, "#FFFFFF", 0.6), rng.choice(cols)]),
                    c_bottom=rng.choice([mix(rng.choice(cols), "#3A3550", 0.45), "#6A6F8C", "#FFFFFF", rng.choice(cols)]),
                    bottom=rng.choice(["pants", "pants", "pants", "shorts", "skirt"]) if top != "dress" else "none",
                    shoes=rng.choice(["#FFFFFF", "#FFFFFF", mix(c_top, "#3A3550", 0.4)]),
                    sleeves=rng.choice(["long", "long", "short"]) if top in ("shirt", "tee", "dress") else "long",
                    face="none", outline="none",
                    hold="#4A4458", screen=mix(cols[0], "#FFFFFF", 0.7), back=lambda c: mix(c, "#000000", 0.08), **_extras(rng, hs, cols))
    return dict(style=look_style, ink=ink, skin=rng.choice(SKINS), hair=rng.choice(HAIRS), hair_style=hs, top=top, c_top=c_top,
                c_inner=rng.choice(["#FFFFFF", mix(c_top, "#FFFFFF", 0.65), rng.choice(cols)]),
                c_bottom=rng.choice(["#2F3A56", "#3D4A6B", "#5B4636", "#FFFFFF", mix(rng.choice(cols), ink, 0.35)] if style != "retro"
                                    else ["#4A3B33", "#F2E8D8", mix(rng.choice(cols), ink, 0.3), rng.choice(cols)]),
                bottom=rng.choice(["pants", "pants", "pants", "shorts", "skirt"]) if top != "dress" else "none",
                shoes=rng.choice(["#FFFFFF", "#FFFFFF", ink, mix(c_top, ink, 0.3)]),
                sleeves=rng.choice(["long", "long", "short"]) if top in ("shirt", "tee", "dress") else "long",
                face="none",
                hold=ink, screen=mix(cols[0], "#FFFFFF", 0.7), back=lambda c: mix(c, "#000000", 0.12), **_extras(rng, hs, cols))


def _extras(rng, hs, cols=None):
    """Body type, shoes, bags, patterns and hats, plus the (switched off) face details."""
    beardy = hs in ("short", "crop", "side", "bald", "curly", "afro")
    cols = cols or ["#4F6BED"]
    hat_ok = hs not in ("afro", "bun", "curly")
    return dict(arch=rng.choices(BODY_TYPES, weights=[0.48, 0.14, 0.14, 0.1, 0.14])[0],
                shoe_kind=rng.choice(["sneakers", "sneakers", "sneakers", "boots", "loafers"]),
                bag=rng.choices(["none", "backpack", "tote"], weights=[0.72, 0.16, 0.12])[0],
                pattern=rng.choices(["none", "stripes", "dots", "check"], weights=[0.76, 0.1, 0.07, 0.07])[0], hat=rng.choices(["none", "cap", "beanie", "headphones"], weights=[0.8, 0.07, 0.07, 0.06])[0]
                if hat_ok else rng.choice(["none"] * 9 + ["headphones"]), hat_col=rng.choice(cols),
                bag_col=rng.choice(cols), eyes=rng.choice(["dot", "dot", "dot", "happy"]), mouth=rng.choice(["smile", "smile", "open", "small"]),
                glasses=rng.random() < 0.18, beard=beardy and rng.random() < 0.22, blush=rng.random() < 0.5)


def _circle_pts(cx, cy, r, n=28):
    return [(cx + r * math.cos(math.tau * k / n), cy + r * math.sin(math.tau * k / n)) for k in range(n)]


def _tube_pts(p0, p1, w0, w1):
    """A tapered segment: the quad between the two end circles (the circles are added separately)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    return [(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
            (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)]


def _union(rings):
    """One clean outline from overlapping rings (so a bent elbow or knee is a single rounded shape)."""
    import pyclipper as pc
    SC = 1000.0
    p = pc.Pyclipper()
    for r in rings:
        if len(r) >= 3:
            ri = [(int(x * SC), int(y * SC)) for x, y in r]
            if pc.Orientation(ri) is False:
                ri = ri[::-1]
            try:
                p.AddPath(ri, pc.PT_SUBJECT, True)
            except pc.ClipperException:
                pass
    try:
        res = p.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    except pc.ClipperException:
        res = []
    path = Path()
    for poly in res:
        if len(poly) < 3:
            continue
        path.M(poly[0][0] / SC, poly[0][1] / SC)
        for x, y in poly[1:]:
            path.L(x / SC, y / SC)
        path.Z()
    return path


def limb_shape(pts, widths):
    """A smooth limb through joints with the given widths at each joint: tapered segments joined by round joints."""
    rings = []
    for (a, b), (w0, w1) in zip(zip(pts, pts[1:]), zip(widths, widths[1:])):
        rings.append(_tube_pts(a, b, w0, w1))
    for p_, w_ in zip(pts, widths):
        rings.append(_circle_pts(p_[0], p_[1], w_ / 2))
    return _union(rings)


def _dir(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1e-6
    return dx / L, dy / L


def hand_shape(w, toward, u, d, size=1.0, kind="open"):
    """A hand at the wrist w pointing along `toward` (a unit vector): palm and fingers as one rounded block with the
    thumb on the side facing the viewer. kind "point": a loose fist with the index finger out. Returns (outline, finger lines)."""
    fx, fy = toward
    nx, ny = -fy * d, fx * d
    k = u * size
    P = lambda a, b: (w[0] + fx * a * k + nx * b * k, w[1] + fy * a * k + ny * b * k)
    if kind == "spread":                             # an open hand, fingers fanned: waving, cheering
        rings = [_tube_pts(P(0.2, 0), P(2.3, 0), 2.9 * k, 3.4 * k), _circle_pts(*P(0.2, 0), 1.45 * k, 16),
                 _circle_pts(*P(2.3, 0), 1.7 * k, 16)]
        for ang, ln in ((-0.42, 2.6), (-0.14, 3.1), (0.14, 3.0), (0.42, 2.5)):
            ca, sa = math.cos(ang), math.sin(ang)
            a0, b0 = 2.6, ang * 2.2
            a1, b1 = a0 + ca * ln, b0 + sa * ln
            rings += [_tube_pts(P(a0, b0), P(a1, b1), 0.95 * k, 0.85 * k), _circle_pts(*P(a1, b1), 0.43 * k, 10)]
        rings += [_tube_pts(P(1.0, -1.0), P(2.2, -2.6), 1.0 * k, 0.9 * k), _circle_pts(*P(2.2, -2.6), 0.45 * k, 10)]
        return _union(rings), []
    if kind == "point":
        rings = [_tube_pts(P(0.2, 0), P(2.4, 0.1), 2.8 * k, 3.2 * k), _circle_pts(*P(0.2, 0), 1.4 * k, 16),
                 _circle_pts(*P(2.4, 0.1), 1.6 * k, 16),                                                         # fist
                 _tube_pts(P(2.6, -0.7), P(5.6, -0.8), 1.15 * k, 1.0 * k), _circle_pts(*P(5.6, -0.8), 0.52 * k, 12),  # index finger
                 _tube_pts(P(1.0, -1.0), P(2.2, -1.6), 1.1 * k, 0.95 * k), _circle_pts(*P(2.2, -1.6), 0.48 * k, 12)]  # thumb
        return _union(rings), [[P(3.0, 0.6), P(3.6, 0.65)]]
    rings = [_tube_pts(P(0.2, 0), P(2.6, 0), 2.8 * k, 3.3 * k), _circle_pts(*P(0.2, 0), 1.4 * k, 16),        # palm
             _tube_pts(P(2.6, 0), P(4.5, 0.1), 3.3 * k, 2.7 * k), _circle_pts(*P(4.5, 0.1), 1.35 * k, 18),     # fingers, rounded
             _circle_pts(*P(2.6, 0), 1.65 * k, 16),
             _tube_pts(P(1.0, -0.9), P(2.4, -1.75), 1.2 * k, 1.0 * k), _circle_pts(*P(2.4, -1.75), 0.5 * k, 12)]   # short thumb
    lines = [[P(3.9, 0.55), P(5.4, 0.62)], [P(3.9, -0.45), P(5.3, -0.42)]]
    return _union(rings), lines


def foot_cut(an, toe, u, knee=None, ground=None):
    """Where no leg may ever show: past the sole, out behind the heel, and below the ground line. The legs are cut by
    these rings, so a trouser hem or a shin can never poke out under or behind a shoe whatever the foot angle."""
    ux, uy = _dir(an, toe)
    nx, ny = -uy, ux
    if knee is not None:
        if nx * (knee[0] - an[0]) + ny * (knee[1] - an[1]) > 0:
            nx, ny = -nx, -ny
    elif ny < 0:
        nx, ny = -nx, -ny
    Q = lambda a, b: (an[0] + ux * a * u + nx * b * u, an[1] + uy * a * u + ny * b * u)
    L_ = math.hypot(toe[0] - an[0], toe[1] - an[1]) / u
    big = 80.0
    out = [[Q(-big, 1.2), Q(L_ + big, 1.2), Q(L_ + big, big), Q(-big, big)]]          # past the sole
    shin_back = knee is not None and ((knee[0] - an[0]) * ux + (knee[1] - an[1]) * uy) / max(1e-6, math.hypot(knee[0] - an[0], knee[1] - an[1])) < -0.45
    if not shin_back:
        out.append([Q(-2.3, -0.6), Q(-2.3, big), Q(-big, big), Q(-big, -0.6)])      # behind and below the heel
    if ground is not None:
        out.append([(an[0] - big * u, ground + 0.15 * u), (an[0] + big * u, ground + 0.15 * u),
                    (an[0] + big * u, ground + big * u), (an[0] - big * u, ground + big * u)])
    return out


def shoe_shape(an, toe, u, kind="sneakers", knee=None):
    """A shoe from the ankle to the toe. Returns (outline, sole band rings or None). The sole faces away from the knee."""
    ux, uy = _dir(an, toe)
    nx, ny = -uy, ux
    if knee is not None:                             # the sole faces away from the knee
        if nx * (knee[0] - an[0]) + ny * (knee[1] - an[1]) > 0:
            nx, ny = -nx, -ny
    elif ny < 0:
        nx, ny = -nx, -ny
    Q = lambda a, b: (an[0] + ux * a * u + nx * b * u, an[1] + uy * a * u + ny * b * u)    # a: along the foot, b: towards the sole
    L_ = math.hypot(toe[0] - an[0], toe[1] - an[1]) / u
    if kind == "loafers":                            # low and slim
        pts = [Q(-2.2, -1.6), Q(1.0, -1.5), Q(L_ - 0.4, -1.0), Q(L_ + 1.4, 0.4), Q(L_ + 0.6, 1.5), Q(-2.0, 1.5)]
        return smooth_closed(pts), None
    # sneaker / boot foot: collar round the ankle, a tongue rise, a rounded toe cap
    pts = [Q(-2.5, -2.0), Q(-0.5, -2.5), Q(1.8, -2.0), Q(L_ - 0.8, -1.1), Q(L_ + 1.6, 0.0), Q(L_ + 1.5, 1.5),
           Q(-2.5, 1.6), Q(-2.8, -0.3)]
    sole = [Q(-4, 0.95), Q(L_ + 3, 0.95), Q(L_ + 3, 4), Q(-4, 4)]   # a slim sole, not a slab
    return smooth_closed(pts), sole


STYLES_PEOPLE = {"line": dict(lw=0.5, ink="#141414", outline="ink"), "color": dict(lw=0.55, ink="#2A1E36", outline="clean"),
                 "mono": dict(lw=0.55, ink="#1C1B22", outline="clean"),
                 "retro": dict(lw=0.7, ink="#3B2A20", outline="clean"),
                 "pastel": dict(lw=0.5, ink="#4A4458", outline="none")}
# muted mid-century sets for the retro look
RETRO_PALETTES = [["#E07A5F", "#3D405B", "#81B29A", "#F2CC8F"], ["#D1495B", "#EDAE49", "#00798C", "#30638E"],
                  ["#BC6C25", "#DDA15E", "#606C38", "#283618"], ["#E76F51", "#F4A261", "#2A9D8F", "#264653"],
                  ["#C8553D", "#F28F3B", "#588B8B", "#FFD5C2"], ["#9C6644", "#E6B8A2", "#5C6F68", "#D9A441"]]
# dark line colours for the line-art look, so it is not always black and blue
LINE_INKS = ["#141414", "#141414", "#1F2A44", "#2B1D3A", "#1E3A34", "#3A241B", "#2C2C54"]


def person(doc, x, ground, h, pose="stand", look=None, d=1, layer="People", hold_col=None, screen_col=None, reach=None, shadow=None):
    """Draw one person in the outlined style. pose: a POSES name or a pose tuple. look: from random_look.
    d: 1 faces right, -1 left. reach: {"f"/"b": (x, y)} points the hands should touch.
    Returns the skeleton (joint positions) with J["_anchors"] (head_top, collar, seat, f_grip, b_grip, ground)
    so scenes can put things in the hands, chairs under the seat and so on."""
    P = POSES[pose] if isinstance(pose, str) else pose
    ex = P[6]
    L = look or random_look(None, ["#4F6BED"])
    st = STYLES_PEOPLE[L.get("style", "line")]
    if reach and "f" in reach and "b" not in reach and not ex.get("hold") and not ex.get("sit"):
        # a pointing hand stays a little above the shoulder at most: aiming at a high spot from below reads naturally,
        # a hand thrust straight up does not
        J0 = skeleton(P, x, ground, h, d, L.get("arch", "standard"), None)
        Dm0, u0 = J0["_dims"], J0["_u"]
        top_y = J0["f_sh"][1] - (Dm0["upper_arm"] + Dm0["forearm"]) * u0 * 0.42
        if reach["f"][1] < top_y:
            reach = dict(reach, f=(reach["f"][0], top_y))
    J = skeleton(P, x, ground, h, d, L.get("arch", "standard"), reach)
    if reach and not ex.get("sit") and not ex.get("kneel") and not reach.get("stay"):
        # too far to touch with a relaxed arm: step towards it (up to a short step) instead of locking the arm straight
        Dm0, u0 = J["_dims"], J["_u"]
        arm_len = (Dm0["upper_arm"] + Dm0["forearm"] + Dm0["hand"] * 0.7) * u0
        shift = 0.0
        for side in ("f", "b"):
            if side in reach:
                s0 = J[side + "_sh"]
                dx, dy = reach[side][0] - s0[0], reach[side][1] - s0[1]
                want = arm_len * 0.82
                if math.hypot(dx, dy) > want and abs(dy) < want:
                    need = abs(dx) - math.sqrt(want * want - dy * dy)
                    step = min(need, 22 * u0) * (1 if dx > 0 else -1)
                    if abs(step) > abs(shift):
                        shift = step
                elif dy < 0 and abs(dx) < arm_len * 0.55 and side == "f":
                    # a hand raised high right overhead points straight up: step back so the arm reaches out at a slant
                    away = -1 if dx > 0 else 1
                    if dx * d < 0:                       # the target is behind: don't walk backwards into it
                        continue
                    step = min(arm_len * 0.55 - abs(dx), 15 * u0) * away
                    if abs(step) > abs(shift):
                        shift = step
        if shift:
            x += shift
            J = skeleton(P, x, ground, h, d, L.get("arch", "standard"), reach)
    u = J["_u"]
    Dm = J["_dims"]
    bw = Dm["build"]
    lw, ink = st["lw"] * u * L.get("lw_scale", 1.0), L.get("ink", st["ink"])
    olw = lw * 1.25                                   # silhouettes get a slightly heavier line than inner details
    skin, hair, hs = L["skin"], L["hair"], L["hair_style"]
    hair = hair_contrast(skin, hair)
    if (L.get("top") == "dress" or L.get("bottom") == "skirt") and not ex.get("sit") and not ex.get("kneel"):
        # a high knee or a leap in a skirt looks wrong however the cloth is drawn: like the illustration packs do,
        # people in big moves wear trousers or shorts instead (a dress becomes a top with matching trousers)
        Dm_ = J["_dims"]
        if any(J[s_ + "_kn"][1] < J[s_ + "_hp"][1] + 0.62 * Dm_["thigh"] * J["_u"] for s_ in ("b", "f")) or ex.get("air"):
            L = dict(L)
            if L["top"] == "dress":
                L["top"], L["bottom"] = "tee", "pants"
                L["c_bottom"] = L.get("c_bottom") if L.get("c_bottom") not in (None, L["c_top"]) else mix(L["c_top"], "#000000", 0.35)
            else:
                L["bottom"] = "shorts" if (sum(map(ord, L.get("hair", "a"))) % 2) else "pants"
    top, c_top, c_in = L["top"], L["c_top"], L["c_inner"]
    c_bot, bottom, shoes = L["c_bottom"], L["bottom"], L["shoes"]
    sleeves = L["sleeves"]
    back = L.get("back", lambda c: c)                 # far-side colour (a little darker in the colour style)
    hold_col = hold_col or L.get("hold", ink)
    screen_col = screen_col or L.get("screen", "#FFFFFF")
    out = []
    part_ids = set()
    edge_of = {}
    flat_ids = set()                                  # parts that take cast shadows but no crescent (the face)

    def add(path, fill, stroke=True, w=None, edge=None, crescent=True):
        """edge: None (no inner edge), [] (a thin toned edge all round) or [(x, y, r), ...] circles to leave the edge
        out (where a limb joins the body, so no line rings the shoulder or the hip)."""
        sh_ = Shape(path, fill=fill, stroke=ink if stroke else None, width=(w or olw) if stroke else 0, join="round", cap="round")
        if fill and stroke:                            # a body or clothing part (cel shaded in the clean look)
            part_ids.add(id(sh_))
            if edge is not None:
                edge_of[id(sh_)] = edge
            if not crescent:
                flat_ids.add(id(sh_))
        out.append(sh_)

    def line(pts, w=None, col=None):
        out.append(Shape(smooth_open(pts) if len(pts) > 2 else polygon(pts, closed=False), stroke=col or ink, width=w or lw, cap="round", join="round"))

    sit = ex.get("sit")
    hx, hy = J["head"]
    R = Dm["head_r"] * u
    shoe_kind = L.get("shoe_kind", "sneakers")

    if shadow:                                        # a soft oval on the floor under the feet
        fx_ = [J["b_an"][0], J["f_an"][0], J["b_toe"][0], J["f_toe"][0]]
        cxs, wsh = (min(fx_) + max(fx_)) / 2, (max(fx_) - min(fx_)) / 2 + 9 * u
        out.append(Shape(ellipse(cxs, ground - 0.4 * u, wsh, 2.6 * u), fill=shadow))
    # --- back leg, back shoe
    hp = J["hip"]
    lean = math.radians(P[0])
    px, py = d * math.cos(lean), math.sin(lean)
    hw = Dm["hip_w"] * u * 1.2
    hem_w = max(Dm["hip_w"] * u * 1.08 * 1.04, (Dm["hip_w"] * 0.42 + 4.9 * bw + 0.7) * u)   # half width of the top's hem
    seat_w = min(hw, hem_w - 0.6 * u)
    waist = None
    if not sit and bottom in ("pants", "shorts"):     # the seat of the trousers, merged into the front leg's outline
        waist = [(hp[0] - px * seat_w, hp[1] - py * seat_w - 4 * u), (hp[0] + px * seat_w, hp[1] + py * seat_w - 4 * u),
                 (hp[0] + px * seat_w * 0.98, hp[1] + py * seat_w + 2.5 * u), (hp[0], hp[1] + 6 * u),
                 (hp[0] - px * seat_w * 0.98, hp[1] - py * seat_w + 2.5 * u)]

    def rings(pts, widths, hem=False):
        out_ = [_tube_pts(a, b, w0, w1) for (a, b), (w0, w1) in zip(zip(pts, pts[1:]), zip(widths, widths[1:]))]
        caps = list(zip(pts, widths))[:-1] if hem else list(zip(pts, widths))
        return out_ + [_circle_pts(p_[0], p_[1], w_ / 2) for p_, w_ in caps]

    def leg(side, colr):
        hp_, kn, an = J[side + "_hp"], J[side + "_kn"], J[side + "_an"]
        hem = _lerp(kn, an, 0.9)                         # trousers stop just above the ankle; the shoe covers the rest
        extra = [waist] if (side == "f" and waist) else []
        hip_skip = [(hp_[0], hp_[1], 6.5 * u * bw), (hp[0], hp[1] - 1 * u, 7.5 * u * bw)]
        su_ = u * (1.28 if shoe_kind != "loafers" else 1.12) * (1 + (Dm["feet"] - 1) * 0.6)
        cut = _rings_of(_union(foot_cut(an, J[side + "_toe"], su_, knee=kn, ground=ground)))   # one region (mixed windings cancel)

        def legp(rs):                                # the rule: nothing of a leg below or behind its shoe
            rr = _clip(_rings_of(_union(rs)), cut, "minus")
            return _rings_path(rr)
        if bottom == "pants":
            lp_ = legp(rings([hp_, kn, hem], [9.8 * u * bw, 8.0 * u * bw, 7.6 * u * bw], hem=True) + extra)
            add(lp_, colr, edge=hip_skip)
            if L.get("pat_bottom"):                  # patterned trousers: big dots or stripes down the leg
                lr_ = _rings_of(lp_)
                xs_ = [q[0] for r_ in lr_ for q in r_]
                ys_ = [q[1] for r_ in lr_ for q in r_]
                dots_ = []
                if L["pat_bottom"] == "bigdots":
                    for i_ in range(int((max(xs_) - min(xs_)) / (6.4 * u)) + 2):
                        for j_ in range(int((max(ys_) - min(ys_)) / (6.0 * u)) + 2):
                            cx_ = min(xs_) + i_ * 6.4 * u + (3.2 * u if j_ % 2 else 0)
                            cy_ = min(ys_) + j_ * 6.0 * u
                            dots_.append(_circle_pts(cx_, cy_, 1.9 * u, 14))
                else:                                # stripes along the leg
                    ax_, ay_ = _dir(hp_, kn)
                    nx_, ny_ = -ay_, ax_
                    for k_ in (-2, 0, 2):
                        a0 = (hp_[0] + nx_ * k_ * 1.6 * u, hp_[1] + ny_ * k_ * 1.6 * u)
                        dots_.append([(a0[0] - ax_ * 10 * u + nx_ * 0.6 * u, a0[1] - ay_ * 10 * u + ny_ * 0.6 * u),
                                      (a0[0] + ax_ * 60 * u + nx_ * 0.6 * u, a0[1] + ay_ * 60 * u + ny_ * 0.6 * u),
                                      (a0[0] + ax_ * 60 * u - nx_ * 0.6 * u, a0[1] + ay_ * 60 * u - ny_ * 0.6 * u),
                                      (a0[0] - ax_ * 10 * u - nx_ * 0.6 * u, a0[1] - ay_ * 10 * u - ny_ * 0.6 * u)])
                rr_ = _clip(_clip(dots_, [], "or"), lr_, "and")
                if rr_:
                    add(_rings_path(rr_), L.get("pat_bcol", "#FFFFFF") if side == "f" else back(L.get("pat_bcol", "#FFFFFF")), stroke=False)
        elif bottom == "shorts":
            add(legp(rings([hp_, kn, an], [6.6 * u * bw, 5.0 * u * bw, 3.9 * u], hem=True)), skin if side == "f" else back(skin), edge=hip_skip)
            add(legp(rings([hp_, _lerp(hp_, kn, 0.5)], [9.8 * u * bw, 8.6 * u * bw], hem=True) + extra), colr, edge=hip_skip)
        else:
            add(legp(rings([hp_, kn, an], [6.6 * u * bw, 5.0 * u * bw, 3.9 * u], hem=True)), skin if side == "f" else back(skin), edge=hip_skip)
        if L.get("socks") and shoe_kind != "boots":  # a band of colourful sock between the hem and the shoe
            wd = (7.7 * u * bw) if bottom == "pants" else 4.2 * u
            add(legp([_tube_pts(an, _lerp(an, kn, 0.17), wd, wd), _circle_pts(an[0], an[1], wd / 2)]),
                L["socks"] if side == "f" else back(L["socks"]), edge=[])
        if shoe_kind == "boots":                     # a short shaft up the shin
            add(legp([_tube_pts(an, _lerp(an, kn, 0.3), 6.2 * u, 6.0 * u), _circle_pts(an[0], an[1], 3.1 * u),
                      _circle_pts(*_lerp(an, kn, 0.3), 3.0 * u)]), shoes if side == "f" else back(shoes), edge=[])
        su = u * (1.28 if shoe_kind != "loafers" else 1.12) * (1 + (Dm["feet"] - 1) * 0.6)
        sh_, sole = shoe_shape(an, J[side + "_toe"], su, shoe_kind, knee=kn)
        sc = shoes if side == "f" else back(shoes)
        add(sh_, sc, edge=[])
        if sole:                                      # the sole band: white, or light grey under a white shoe
            band = _clip(_rings_of(sh_), [sole], "and")
            if band:
                add(_rings_path(band), "#FFFFFF" if luminance(sc) < 0.85 else "#D9DCE4", edge=[])

    leg("b", back(c_bot))
    # --- back arm
    def arm(side, colr, skc):
        s0, e, w = J[side + "_sh"], J[side + "_el"], J[side + "_wr"]
        tw = _dir(e, w)
        sj = _lerp(s0, J["shoulder"], 0.45)          # the line skip sits on the body side of the joint: the arm's
                                                     # round top keeps its outline where it shows past the torso
        if ex.get("hold") == "thumb" and side == "f":
            pass
        if sleeves == "short":
            sk_ = [(sj[0], sj[1], 4.4 * u * bw)]
            add(limb_shape([s0, e, w], [5.2 * u, 4.2 * u, 3.6 * u]), skc, edge=sk_)
            add(limb_shape([s0, _lerp(s0, e, 0.55)], [7.0 * u * bw, 6.2 * u * bw]), colr, edge=sk_)
        else:
            add(limb_shape([s0, e, w], [6.8 * u * bw, 5.6 * u * min(bw, 1.1), 4.8 * u]), colr, edge=[(sj[0], sj[1], 4.4 * u * bw)])
        if ex.get("pockets"):                          # hands in the pockets: none showing
            return
        kind = ex.get("hand", "open") if side == "f" else "open"
        if kind == "open" and tw[1] < -0.55 and not ex.get("hold") and not (reach and side in reach):
            kind = "spread"                          # a hand held up high opens up: waving, cheering, dancing
        if side == "f" and reach and "f" in reach and "b" not in reach and not ex.get("hold"):
            kind = "point"                           # one hand reaching out to a chart or a screen points at it
        hp_shape, flines = hand_shape(w, tw, u, d, 1.12 * Dm["hands"], kind=kind)
        add(hp_shape, skc, edge=[])
        if L.get("outline", "clean") == "full":       # finger lines only in the fully outlined look
            for fl in flines:
                line(fl, lw * 0.7)

    arm("b", back(c_top), back(skin))
    if ex.get("hold") in ("tablet", "laptop_lap", "laptop_hand"):
        _held(out, J, ex["hold"], u, d, hold_col, screen_col, ink, lw, behind=True)
    # --- front leg (sitting: the lap reaches forward from the hips)
    leg("f", c_bot)
    # --- waist and hips: covers the top of both legs
    sh = J["shoulder"]
    if top == "dress" or bottom == "skirt":
        sk = c_top if top == "dress" else c_bot
        kb, kf = J["b_kn"], J["f_kn"]
        aw = abs(px) * hw
        if sit or ex.get("kneel"):                    # sitting or kneeling: a snug skirt over the lap
            rr = rings([J["b_hp"], J["f_hp"]], [10.8 * u * bw, 10.8 * u * bw])
            for side_ in ("b", "f"):
                kn_ = J[side_ + "_kn"]
                rr += rings([J[side_ + "_hp"], _lerp(J[side_ + "_hp"], kn_, 0.86)], [10.8 * u * bw, 9.6 * u * bw], hem=True)
            add(_union(rr), sk)
        else:
            # standing, walking, dancing: cloth that hangs. The waistband sits on the hips, the hem hangs level at
            # about knee height, and a knee that comes up lifts the cloth into a tent that drops straight down from
            # it - legs come out below the hem, never through the sides.
            hem_y = hp[1] + L.get("skirt_len", 0.74) * Dm["thigh"] * u
            pts = [(hp[0] - aw * 1.02, hp[1] - 3 * u), (hp[0] + aw * 1.02, hp[1] - 3 * u),
                   (hp[0] - aw * 1.22, hem_y), (hp[0] + aw * 1.22, hem_y)]
            folds = []
            for side_ in ("b", "f"):
                H_, K_ = J[side_ + "_hp"], J[side_ + "_kn"]
                out_ = 1 if K_[0] > hp[0] else -1
                if K_[1] < hem_y - 2 * u:              # this knee is up inside the skirt
                    drop = K_[1] + max(4.5 * u, (hem_y - K_[1]) * 0.55)
                    pts += [(K_[0] + out_ * 3.2 * u, K_[1] - 2.6 * u), (K_[0] + out_ * 3.6 * u, drop), (K_[0] - out_ * 1.0 * u, drop)]
                    folds.append([(hp[0] + out_ * aw * 0.3, hp[1] + 1 * u), _lerp((hp[0], hp[1]), (K_[0], drop), 0.75)])
                else:                                  # the thigh at hem height, with room round it
                    t_ = max(0.0, min(1.0, (hem_y - H_[1]) / max(1e-6, K_[1] - H_[1])))
                    X_ = H_[0] + (K_[0] - H_[0]) * t_
                    pts += [(X_ - 3.6 * u, hem_y + 0.6 * u), (X_ + 3.6 * u, hem_y + 0.6 * u)]
            hull = _hull(pts)
            add(smooth_closed(hull, 0.14) if len(hull) > 3 else polygon(hull), sk)
            if not folds:                              # two soft folds in a hanging skirt
                folds = [[(hp[0] - aw * 0.35, hp[1] + 2 * u), (hp[0] - aw * 0.6, hem_y - 1.5 * u)],
                         [(hp[0] + aw * 0.4, hp[1] + 2 * u), (hp[0] + aw * 0.7, hem_y - 1.5 * u)]]
            for f_ in folds:
                line(f_, lw * 0.6, mix(sk, "#000000", 0.22) if luminance(sk) > 0.15 else mix(sk, "#FFFFFF", 0.25))
    # --- long hair behind the body
    if hs == "locs":                                  # rope-like locs falling behind the shoulders
        for k_ in range(6):
            sx_ = -0.95 + 0.28 * k_
            top_ = (hx + d * R * sx_, hy - R * (0.35 - 0.05 * k_))
            bot_ = (hx + d * R * (sx_ - 0.25), hy + R * (2.2 + 0.25 * ((k_ * 7) % 3)))
            mid_ = ((top_[0] + bot_[0]) / 2 - d * R * 0.12, (top_[1] + bot_[1]) / 2)
            add(limb_shape([top_, mid_, bot_], [R * 0.42, R * 0.36, R * 0.3]), hair)
    if hs == "braid":                                 # one long braid down the back
        k0 = (hx - d * R * 0.85, hy - R * 0.1)
        for k_ in range(7):
            cx_, cy_ = k0[0] - d * R * 0.1 * k_ ** 0.8, k0[1] + R * 0.42 * k_
            add(ellipse(cx_, cy_, R * (0.3 - 0.015 * k_), R * 0.28), hair)
        tip = (k0[0] - d * R * 0.55, k0[1] + R * 3.05)
        add(circle(tip[0], tip[1], R * 0.14), L.get("hat_col", hair))
    if hs in ("long", "ponytail", "wavy"):
        if hs == "wavy":
            add(smooth_closed([(hx - d * R * 0.9, hy - R * 0.6), (hx - d * R * 1.45, hy + R * 0.5), (hx - d * R * 1.25, hy + R * 1.3),
                               (hx - d * R * 1.45, hy + R * 2.1), (hx - d * R * 0.8, hy + R * 2.7), (hx - d * R * 0.05, hy + R * 2.4),
                               (hx + d * R * 0.4, hy + R * 1.2), (hx + d * R * 0.8, hy)]), hair)
        elif hs == "long":
            add(smooth_closed([(hx - d * R * 0.9, hy - R * 0.6), (hx - d * R * 1.35, hy + R * 0.9), (hx - d * R * 1.1, hy + R * 2.6),
                               (hx - d * R * 0.1, hy + R * 2.8), (hx + d * R * 0.5, hy + R * 1.3), (hx + d * R * 0.8, hy)]), hair)
        else:
            add(smooth_closed([(hx - d * R * 0.6, hy - R * 0.6), (hx - d * R * 1.9, hy - R * 0.2), (hx - d * R * 2.0, hy + R * 1.6),
                               (hx - d * R * 1.3, hy + R * 0.9), (hx - d * R * 0.8, hy + R * 0.1)]), hair)
    # --- backpack on the back
    bag = L.get("bag", "none")
    bag_col = L.get("bag_col", c_in)
    if bag == "backpack" and not sit:
        c0 = _lerp(sh, hp, 0.42)
        bx, by = c0[0] - px * Dm["shoulder_w"] * u * 1.05, c0[1] - py * Dm["shoulder_w"] * u * 1.05
        add(smooth_closed([(bx - px * 4.5 * u, by - 9 * u), (bx + px * 2 * u, by - 10 * u), (bx + px * 3 * u, by + 9 * u),
                           (bx - px * 5.5 * u, by + 9.5 * u)]), back(bag_col))
    # --- neck
    nk = J["neck"]
    add(limb_shape([(nk[0], nk[1] + 3 * u), (hx - d * R * 0.12, hy + R * 0.35)], [4.6 * u, 4.3 * u]), back(skin))
    # --- torso
    sw = Dm["shoulder_w"] * u
    ww = Dm["hip_w"] * u * 1.08
    tp = [(sh[0] - px * sw * 0.9, sh[1] - py * sw * 0.9 + 3.4 * u), (sh[0] - px * sw * 0.6, sh[1] - py * sw * 0.6 + 0.2 * u),
          (sh[0], sh[1] - 0.6 * u), (sh[0] + px * sw * 0.6, sh[1] + py * sw * 0.6 + 0.2 * u), (sh[0] + px * sw * 0.9, sh[1] + py * sw * 0.9 + 3.4 * u),
          (_lerp(sh, hp, 0.55)[0] + px * ww * 0.93, _lerp(sh, hp, 0.55)[1] + py * ww),
          (hp[0] + px * hem_w, hp[1] + py * hem_w + (0.5 if top in ("jacket", "cardigan", "hoodie", "sweater") else -2.5) * u),
          (hp[0] - px * hem_w, hp[1] - py * hem_w + (0.5 if top in ("jacket", "cardigan", "hoodie", "sweater") else -2.5) * u),
          (_lerp(sh, hp, 0.55)[0] - px * ww * 0.93, _lerp(sh, hp, 0.55)[1] - py * ww)]
    if top == "dress":
        tp[6] = (hp[0] + px * ww, hp[1] - 1 * u)
        tp[7] = (hp[0] - px * ww, hp[1] - 1 * u)
    body = smooth_closed(tp)
    add(body, c_top)
    torso_ring = _cr(tp)
    # patterns on tees, sweaters, shirts and dresses, clipped to the body so they never stick out
    pat = L.get("pattern") or ("stripes" if L.get("stripes") else "none")
    if pat != "none" and top in ("tee", "sweater", "shirt", "dress"):
        sc_ = c_in if (c_in != c_top and pat == "stripes") else (mix(c_top, "#FFFFFF", 0.45) if luminance(c_top) < 0.7 else mix(c_top, "#000000", 0.18))
        ax_, ay_ = _dir(sh, hp)
        nx_, ny_ = -ay_, ax_
        Q = lambda m_, a_, b_: (m_[0] + nx_ * a_ + ax_ * b_, m_[1] + ny_ * a_ + ay_ * b_)
        bands = []
        if pat == "stripes":
            for f_ in (0.36, 0.52, 0.68):
                m_ = _lerp(sh, hp, f_)
                bands.append([Q(m_, 20 * u, -1.6 * u), Q(m_, -20 * u, -1.6 * u), Q(m_, -20 * u, 1.6 * u), Q(m_, 20 * u, 1.6 * u)])
        elif pat == "bigdots":                         # big bold polka dots in a contrasting colour
            sc_ = L.get("pat_col", sc_)
            m0 = _lerp(sh, hp, 0.5)
            for i_ in range(-3, 4):
                for j_ in range(-4, 5):
                    c_ = Q(m0, i_ * 7.4 * u + (3.7 * u if j_ % 2 else 0), j_ * 6.6 * u)
                    bands.append(_circle_pts(c_[0], c_[1], 2.1 * u, 16))
        elif pat == "dots":
            m0 = _lerp(sh, hp, 0.5)
            for i_ in range(-5, 6):
                for j_ in range(-6, 7):
                    c_ = Q(m0, i_ * 3.6 * u + (1.8 * u if j_ % 2 else 0), j_ * 3.4 * u)
                    bands.append(_circle_pts(c_[0], c_[1], 0.75 * u, 10))
        else:                                          # gingham: crossing bands, darker where they cross
            m0 = _lerp(sh, hp, 0.5)
            vb = [[Q(m0, k_ * 4.4 * u - 1.1 * u, -30 * u), Q(m0, k_ * 4.4 * u + 1.1 * u, -30 * u), Q(m0, k_ * 4.4 * u + 1.1 * u, 30 * u),
                   Q(m0, k_ * 4.4 * u - 1.1 * u, 30 * u)] for k_ in range(-5, 6)]
            hb = [[Q(m0, -30 * u, k_ * 4.4 * u - 1.1 * u), Q(m0, 30 * u, k_ * 4.4 * u - 1.1 * u), Q(m0, 30 * u, k_ * 4.4 * u + 1.1 * u),
                   Q(m0, -30 * u, k_ * 4.4 * u + 1.1 * u)] for k_ in range(-7, 8)]
            both = _clip(_clip(vb, [], "or"), _clip(hb, [], "or"), "and")
            bands = vb + hb
            rr_ = _clip(_clip(bands, [], "or"), [torso_ring], "and")
            if rr_:
                add(_rings_path(rr_), sc_, stroke=False)
            bands = []
            rr_ = _clip(both, [torso_ring], "and")
            if rr_:
                add(_rings_path(rr_), mix(sc_, c_top, 0.5) if luminance(c_top) > 0.7 else mix(sc_, "#FFFFFF", 0.4), stroke=False)
        if bands:
            rr_ = _clip(_clip(bands, [], "or"), [torso_ring], "and")
            if rr_:
                add(_rings_path(rr_), sc_, stroke=False)
    # a soft shadow down the far side (colour style only), clipped to the body
    if L.get("style") == "color" and L.get("outline", "clean") == "full":
        far = [(sh[0] - px * sw * 0.45, sh[1] - 4 * u), (sh[0] - px * sw * 3, sh[1] - 4 * u),
               (hp[0] - px * ww * 3, hp[1] + 6 * u), (hp[0] - px * ww * 0.55, hp[1] + 6 * u), (_lerp(sh, hp, 0.5)[0] - px * sw * 0.62, _lerp(sh, hp, 0.5)[1])]
        rr_ = _clip([_cr(far)], [torso_ring], "and")
        if rr_:
            add(_rings_path(rr_), mix(c_top, "#000000", 0.1), stroke=False)
        add(body, None)                               # redraw the outline over the shadow edge
    # clothing details
    if top in ("jacket", "cardigan"):                # an open front: a clean V of the shirt underneath
        v_bot = _lerp(nk, hp, 0.42)
        add(smooth_closed([(nk[0] - px * 3.0 * u, nk[1] + 1.6 * u), (nk[0] + px * 3.0 * u, nk[1] + 1.6 * u),
                           (v_bot[0] + px * 0.4 * u, v_bot[1]), (v_bot[0] - px * 0.4 * u, v_bot[1])], tension=0.35), c_in, edge=[])
    elif top == "shirt":
        col_c = mix(c_top, "#FFFFFF", 0.55) if luminance(c_top) < 0.75 else mix(c_top, "#000000", 0.12)
        for sg in (-1, 1):                             # two collar wings either side of the neck
            add(polygon([(nk[0] + sg * px * 3.2 * u, nk[1] + 1.2 * u), (nk[0] + sg * px * 0.3 * u, nk[1] + 3.6 * u),
                         (nk[0] + sg * px * 2.4 * u, nk[1] + 5.0 * u)]), col_c, edge=[])
    elif top == "hoodie":
        add(smooth_closed([(nk[0] - px * 4.4 * u, nk[1] + 3.0 * u), (nk[0] - d * 3.4 * u, nk[1] + 0.6 * u), (nk[0] - d * 0.6 * u, nk[1] + 2.2 * u),
                           (nk[0] + px * 3.4 * u, nk[1] + 3.0 * u), (nk[0], nk[1] + 5.0 * u)]), back(c_top))
        pass
    elif top in ("tee", "sweater", "dress"):
        line([(nk[0] - px * 2.6 * u, nk[1] + 1.6 * u), (nk[0], nk[1] + 3.4 * u), (nk[0] + px * 2.6 * u, nk[1] + 1.6 * u)], lw * 0.9)
        pass
    else:
        pass

    # --- head
    _head(add, line, J, u, d, skin, hair, hs, L, ink, lw)
    # --- front arm and what it holds
    if ex.get("hold") in ("phone", "phone_ear"):
        _held(out, J, ex["hold"], u, d, hold_col, screen_col, ink, lw, behind=False)
    if ex.get("hold") == "cane":                       # a walking stick from the front hand to the floor, under the hand (the arm is drawn over it)
        w = J["f_hand"]
        cw = 0.75 * u
        foot = (w[0] + d * 1.5 * u, ground - 0.2 * u)
        add(polygon([(w[0] - cw, w[1]), (w[0] + cw, w[1]), (foot[0] + cw, foot[1]), (foot[0] - cw, foot[1])]), hold_col)
        arc_o, arc_i = [], []
        for i in range(13):                            # the crook: a half ring opening forward-down
            a = math.pi * i / 12
            cx_, cy_ = w[0] + d * 2.2 * u, w[1] - 1.2 * u
            arc_o.append((cx_ - d * math.cos(a) * 2.2 * u - d * 0 * u, cy_ - math.sin(a) * 2.2 * u - 0 * u))
            arc_i.append((cx_ - d * math.cos(a) * 0.8 * u, cy_ - math.sin(a) * 0.8 * u))
        add(polygon(arc_o + arc_i[::-1]), hold_col)
    arm("f", c_top, skin)
    if ex.get("hold") == "thumb":
        w = J["f_hand"]
        add(limb_shape([(w[0], w[1] - 0.5 * u), (w[0] + d * 0.4 * u, w[1] - 4.2 * u)], [2.0 * u, 1.8 * u]), skin)
    if ex.get("hold") in ("tablet", "box", "laptop_lap", "cup", "book"):
        _held(out, J, ex["hold"], u, d, hold_col, screen_col, ink, lw, behind=False)
    # a tote hangs from the front hand, only when that hand is down by the hip and holds nothing
    fh = J["f_hand"]
    if bag == "tote" and not sit and not ex.get("hold") and fh[1] > hp[1] - 2 * u:
        add(polygon([(fh[0] - 2.2 * u, fh[1] + 1.5 * u), (fh[0] - 2.2 * u, fh[1] - 1.2 * u), (fh[0] + 2.2 * u, fh[1] - 1.2 * u),
                     (fh[0] + 2.2 * u, fh[1] + 1.5 * u)], closed=False), None)
        add(rounded_rect(fh[0] - 5 * u, fh[1] + 1.5 * u, 10 * u, 11 * u, 1.2 * u), bag_col)
    # "clean": cel shading and one outline round the figure; "none": flat colour and shading, no outline;
    # "ink": a thin even ink line on every part (no line ringing shoulders and hips) and no shading - the line-art look;
    # "full": every part fully outlined (the old look)
    mode = L.get("outline", st.get("outline", "clean"))
    if mode in ("clean", "none", "ink"):
        out = _cel(out, d, u, ink, olw, part_ids, outline=mode == "clean", edge_of=edge_of, lw=lw, flat_ids=flat_ids,
                   ink_lines=mode == "ink", shade=not L.get("noshade"), edges=not L.get("noedges"))
    for s_ in out:
        doc.add(layer, s_)
    J["_anchors"] = dict(head_top=(hx, hy - R * 1.15), collar=J["neck"], seat=(hp[0], hp[1] + 2 * u),
                         f_grip=J["f_hand"], b_grip=J["b_hand"], ground=(x, ground))
    return J


def _rings_of(path):
    return [r for r in subpaths(path, 8) if len(r) >= 3]


def _signed_area(r):
    return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) / 2


def _offset(rings, delta):
    import pyclipper as pc
    SC = 1000.0
    o = pc.PyclipperOffset()
    # how closely round joins follow a true circle: 0.05 px is invisible. The default (0.25 of a scaled unit, so
    # a thousandth of a pixel here) put thousands of points on every rounded corner, which made every later
    # step on the outline slow (pop crowds took 20 s) and the saved files heavy
    o.ArcTolerance = 0.05 * SC
    o.AddPaths([[(int(x * SC), int(y * SC)) for x, y in r] for r in rings], pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    try:
        res = o.Execute(delta * SC)
    except pc.ClipperException:
        return []
    return [[(x / SC, y / SC) for x, y in r] for r in res if len(r) >= 3]


def _inside_rings(pt, rings):
    x, y = pt
    c = False
    for r in rings:
        if not r:
            continue
        x1, y1 = r[-1]
        up = y1 > y
        for x2, y2 in r:
            if up != (y2 > y):
                if x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    c = not c
                up = not up
            x1, y1 = x2, y2
    return c


def _cel(out, d, u, ink, olw, part_ids, outline=True, edge_of=None, lw=None, flat_ids=(), ink_lines=False, shade=True, edges=True):
    """The clean look: parts lose their own outlines and are told apart by cel shading instead - a darker crescent on
    each part's shadow side (light from the front and above) and a soft shadow each part casts on the parts behind it.
    One outline goes round the whole figure; detail lines become darker tones of the fabric under them."""
    dark = lambda c: mix(c, "#1B1530", 0.11) if luminance(c) > 0.12 else mix(c, "#FFFFFF", 0.16)   # near-black: shade lighter
    shade_on = shade and not ink_lines
    res = []
    below = []                                       # (rings, fill) of the parts drawn so far, bottom first
    props_after = []                                 # props drawn over the figure: the outline must not cross them
    seen_part = False
    lx, ly = d * 1.3 * u, -1.3 * u                   # towards the light
    cx_, cy_ = -d * 0.9 * u, 1.0 * u                  # cast shadow offset (away from the light)
    for s_ in out:
        if id(s_) in part_ids:
            rings = _rings_of(s_.path)
            if not rings:
                continue
            # shadow cast on the parts below, given to whichever part is on top at each spot
            cast = _clip([[(x + cx_, y + cy_) for x, y in r] for r in rings], rings, "minus") if shade_on else []
            for rj, fj in reversed(below):
                if not cast:
                    break
                piece = _clip(cast, rj, "and")
                if piece:
                    cast = _clip(cast, rj, "minus")
                    small_part = sum(abs(_signed_area(r)) for r in rj) < 40 * u * u      # hands, shoes: no shadows on them
                    piece = [r for r in piece if abs(_signed_area(r)) > 2.5 * u * u]      # specks are dropped
                    if piece and not small_part:
                        res.append(Shape(_rings_path(piece), fill=dark(fj)))
            res.append(Shape(s_.path, fill=s_.fill))
            area = sum(abs(_signed_area(r)) for r in rings)
            crescent = [] if (not shade_on or id(s_) in flat_ids or area < 40 * u * u) else _clip(rings, [[(x + lx, y + ly) for x, y in r] for r in rings], "minus")
            if crescent:
                res.append(Shape(_rings_path(crescent), fill=dark(s_.fill)))
            if edges and (ink_lines or (edge_of and id(s_) in edge_of)):   # a thin edge (toned; ink in the line-art look)
                ew = (lw or olw * 0.8) * (1.0 if ink_lines else 0.85)
                band = _clip(_offset(rings, ew / 2), _offset(rings, -ew / 2), "minus")
                skip = [_circle_pts(cx, cy, r, 20) for cx, cy, r in (edge_of or {}).get(id(s_), [])]
                if skip and band:
                    band = _clip(band, skip, "minus")
                if band:
                    ec = ink if ink_lines else (mix(s_.fill, "#1B1530", 0.55) if luminance(s_.fill) > 0.12 else mix(s_.fill, "#FFFFFF", 0.38))
                    if ink_lines and luminance(s_.fill) < 0.08:
                        ec = "#FFFFFF"                        # black parts are parted by a thin white gap
                    res.append(Shape(_rings_path(band), fill=ec))
            below.append((rings, s_.fill))
            seen_part = True
        elif s_.fill is None and s_.stroke and seen_part and not ink_lines:   # a detail line: tone of the part under it
            pts = [q for r in subpaths(s_.path, 4) for q in r]
            mid = pts[len(pts) // 2] if pts else None
            col = None
            if mid:
                for rj, fj in reversed(below):
                    if _inside_rings(mid, rj):
                        col = mix(fj, "#1B1530", 0.32) if luminance(fj) > 0.12 else mix(fj, "#FFFFFF", 0.35)
                        break
            res.append(Shape(s_.path, stroke=col or s_.stroke, width=s_.width * 0.9, cap="round", join="round"))
        else:
            if seen_part and s_.fill:
                props_after += _rings_of(s_.path)
            if not outline and not ink_lines and s_.fill and s_.stroke:   # flat look: props lose their outlines too
                res.append(Shape(s_.path, fill=s_.fill))
                below.append((_rings_of(s_.path), s_.fill))
            else:
                res.append(s_)
    allr = [r for rj, _ in below for r in rj]
    if allr and outline:
        sil = _clip([r if _signed_area(r) > 0 else r[::-1] for r in allr], [], "or")
        # close thin slivers of background between an arm and the body (or at the waist): outlined, they show as broken
        # little lines at the shoulder and the hip. Gaps narrower than ~2.4 units are filled in ink and the outline
        # runs round the closed shape instead.
        g = 1.2 * u
        closed = _offset(_offset(sil, g), -g)
        if closed:
            gaps = _clip(closed, sil, "minus")
            gaps = [r for r in gaps if abs(_signed_area(r)) > 0.05 * u * u]
            if gaps:
                res.append(Shape(_rings_path(gaps), fill=ink))
            sil = closed
        band = _clip(_offset(sil, olw / 2), _offset(sil, -olw / 2), "minus")
        if props_after:
            band = _clip(band, props_after, "minus")
        if band:
            res.append(Shape(_rings_path(band), fill=ink))
    return res


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _cr(pts, closed=True, n=8):
    """Points along a Catmull-Rom curve through pts (for clipping smooth shapes)."""
    out = []
    m = len(pts)
    segs = m if closed else m - 1
    for i in range(segs):
        p0 = pts[(i - 1) % m] if closed or i > 0 else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed or i + 2 < m else pts[-1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def _clip(subj, clips, op):
    """pyclipper boolean on lists of rings; op is 'and', 'or' or 'minus'. Returns rings."""
    import pyclipper as pc
    SC = 1000.0
    p = pc.Pyclipper()
    def ints(r):
        return [(int(x * SC), int(y * SC)) for x, y in r]
    for kind, group in ((pc.PT_SUBJECT, subj), (pc.PT_CLIP, clips)):
        for r in group:
            if len(r) >= 3:
                try:                                   # a sliver with no area is skipped, not an error
                    p.AddPath(ints(r), kind, True)
                except pc.ClipperException:
                    pass
    ct = {"and": pc.CT_INTERSECTION, "or": pc.CT_UNION, "minus": pc.CT_DIFFERENCE}[op]
    try:
        res = p.Execute(ct, pc.PFT_NONZERO, pc.PFT_NONZERO)
    except pc.ClipperException:
        return []
    return [[(x / SC, y / SC) for x, y in r] for r in res if len(r) >= 3]


def _rings_path(rings):
    path = Path()
    for r in rings:
        path.M(*r[0])
        for q in r[1:]:
            path.L(*q)
        path.Z()
    return path


# head outline in head units (facing right, x forward, y down): a round skull with the chin a little forward
FACE = [(-0.02, -1.06), (0.5, -0.95), (0.84, -0.62), (0.95, -0.16), (0.98, 0.02), (1.07, 0.2), (0.96, 0.3), (0.9, 0.6), (0.6, 0.9), (0.24, 1.04),
        (-0.16, 0.98), (-0.55, 0.72), (-0.84, 0.3), (-0.95, -0.24), (-0.8, -0.72), (-0.45, -0.98)]
# hair per style: volume around the skull, the hairline (back to front), how low the hair hangs at the back,
# whether it frames the face (falls beside the cheeks) and whether the ear shows
HAIR = {
    "short":    dict(vol=0.14, bottom=0.18, line=[(-0.78, 0.3), (-0.62, -0.18), (-0.3, -0.5), (0.2, -0.62), (0.6, -0.6), (0.92, -0.66)], ear=True),
    "crop":     dict(vol=0.08, bottom=0.05, line=[(-0.8, 0.12), (-0.64, -0.3), (-0.3, -0.62), (0.25, -0.72), (0.65, -0.7), (0.9, -0.76)], ear=True),
    "side":     dict(vol=0.2, bottom=0.2, line=[(-0.78, 0.3), (-0.62, -0.18), (-0.3, -0.46), (0.2, -0.56), (0.56, -0.48), (0.84, -0.34), (0.98, -0.28)], ear=True),
    "fringe":   dict(vol=0.16, bottom=0.3, line=[(-0.78, 0.36), (-0.62, -0.12), (-0.3, -0.3), (0.05, -0.3), (0.3, -0.36), (0.55, -0.3), (0.78, -0.36), (0.98, -0.3)], ear=True),
    "bun":      dict(vol=0.09, bottom=0.12, line=[(-0.8, 0.2), (-0.64, -0.24), (-0.3, -0.56), (0.25, -0.66), (0.66, -0.62), (0.9, -0.7)], ear=True, bun=True),
    "ponytail": dict(vol=0.09, bottom=0.12, line=[(-0.8, 0.2), (-0.64, -0.24), (-0.3, -0.56), (0.25, -0.66), (0.66, -0.62), (0.9, -0.7)], ear=True),
    "long":     dict(vol=0.12, bottom=0.75, line=[(-0.8, 0.85), (-0.66, 0.05), (-0.4, -0.42), (0.1, -0.58), (0.5, -0.56), (0.85, -0.5)], frame=True),
    "locs":     dict(vol=0.16, bottom=0.7, line=[(-0.8, 0.8), (-0.66, 0.0), (-0.36, -0.4), (0.12, -0.52), (0.5, -0.5), (0.85, -0.44)], frame=True),
    "braid":    dict(vol=0.07, bottom=0.14, line=[(-0.8, 0.2), (-0.64, -0.24), (-0.3, -0.56), (0.25, -0.66), (0.66, -0.62), (0.9, -0.7)], ear=True),
    "buzz":     dict(vol=0.025, bottom=0.0, line=[(-0.8, 0.1), (-0.62, -0.32), (-0.28, -0.66), (0.25, -0.76), (0.62, -0.74), (0.88, -0.8)], ear=True),
    "wavy":     dict(vol=0.2, bottom=0.85, line=[(-0.82, 0.85), (-0.68, 0.05), (-0.38, -0.42), (0.15, -0.55), (0.55, -0.48), (0.85, -0.36)], frame=True),
    "bob":      dict(vol=0.15, bottom=0.62, line=[(-0.8, 0.75), (-0.66, 0.0), (-0.38, -0.36), (0.1, -0.4), (0.45, -0.44), (0.8, -0.38)], frame=True),
    "curly":    dict(vol=0.16, bottom=0.25, line=[(-0.8, 0.3), (-0.64, -0.2), (-0.3, -0.5), (0.25, -0.6), (0.66, -0.56), (0.92, -0.6)], ear=True, bumps=(9, 0.26)),
    "afro":     dict(vol=0.5, bottom=0.45, ear=False, line=[(-0.8, 0.5), (-0.66, -0.1), (-0.32, -0.5), (0.25, -0.62), (0.65, -0.56), (0.92, -0.5)], bumps=(15, 0.3)),
}
STRANDS = {"short": [[(-0.25, -0.98), (0.15, -0.86), (0.5, -0.78)]],
           "side": [[(-0.3, -1.02), (0.25, -0.9), (0.72, -0.6)], [(0.05, -0.72), (0.5, -0.6)]],
           "fringe": [[(0.0, -0.95), (0.15, -0.5)], [(0.4, -0.95), (0.5, -0.52)], [(-0.4, -0.9), (-0.3, -0.45)]],
           "long": [[(-0.3, -0.95), (-0.72, -0.3), (-0.8, 0.5)], [(0.2, -1.0), (0.62, -0.75)]],
           "wavy": [[(-0.3, -1.0), (-0.75, -0.3), (-0.88, 0.6)], [(0.2, -1.02), (0.7, -0.72)]],
           "bob": [[(-0.2, -1.0), (0.3, -0.85), (0.72, -0.55)], [(-0.85, -0.2), (-0.82, 0.45)]],
           "bun": [[(-0.3, -0.95), (0.2, -0.85), (0.6, -0.74)]], "ponytail": [[(-0.3, -0.95), (0.2, -0.85), (0.6, -0.74)]]}


def head_rings(hs, beard=False, faceless=True):
    """The head as clean rings in head units: face, hair (beard merged into it), ear, and whether the ear goes on top."""
    face = _cr(FACE)
    spec = HAIR.get(hs)
    hair_r = []
    if spec:
        cx, cy = -0.06, -0.12
        k = 1 + spec["vol"]
        mass = [[(cx + (x - cx) * k, cy + (y - cy) * k - spec["vol"] * 0.35) for x, y in face]]
        if "bumps" in spec:                            # a rounder cloud: no extra volume over the brow
            mass = [[(cx + (x - cx) * (k if x < 0.3 else 1 + (k - 1) * max(0.25, 1 - (x - 0.3) * 1.2)),
                      cy + (y - cy) * k - spec["vol"] * 0.35) for x, y in face]]
        if "bumps" in spec:
            n, r = spec["bumps"]
            rad = 1.02 + spec["vol"] * 0.85
            for i in range(n):
                a = math.pi * (0.85 + 1.08 * i / (n - 1))
                mass.append(_circle_pts(cx + math.cos(a) * rad, cy - spec["vol"] * 0.35 + math.sin(a) * rad * 0.97, r, 18))
            mass = _clip(mass, [], "or")
        if spec.get("bun"):
            mass = _clip(mass, [_circle_pts(-0.5, -1.2, 0.42, 24)], "or")
        b = spec["bottom"]
        lim = [(-3, -3), (3, -3)] + _cr([(3, b - 0.6), (0.4, b - 0.25), (-0.4, b), (-0.9, b - 0.08)] + ([(-1.4, b - 0.5), (-3, b - 1.2)] if "bumps" not in spec else [(-1.35, b - 0.35), (-1.6, b - 1.0), (-3, b - 1.2)]), closed=False)
        mass = _clip(mass, [lim], "and")
        hl = _cr(spec["line"], closed=False, n=8)
        win = hl + [(1.25, hl[-1][1] - 0.2), (1.6, hl[-1][1] - 0.7), (2.5, -3), (2.5, 3.0), (hl[0][0], 3.0)]
        if spec.get("frame"):
            win = _clip([win], [face, [(0.8, -3), (3, -3), (3, 3), (0.8, 3)]], "and")
        else:
            win = [win]
        hair_r = _clip(mass, win, "minus")
    beard_r = []
    if beard:
        zone = _cr([(-0.6, 0.0), (-0.45, 0.1), (-0.3, 0.42), (-0.05, 0.56), (0.3, 0.52), (0.55, 0.48), (0.8, 0.5), (1.0, 0.48)], closed=False)
        zone = zone + [(2.5, 0.48), (2.5, 3), (-0.6, 3)]
        big = [(-0.04 + (x + 0.04) * 1.06, 0.0 + y * 1.06) for x, y in face]
        beard_r = _clip([big], [zone], "and")
        if not faceless:
            beard_r = _clip(beard_r, [_cr([(0.4, 0.52), (0.72, 0.5), (0.64, 0.66), (0.46, 0.68)])], "minus")
        beard_r = _clip(beard_r, [_circle_pts(-0.42, 0.06, 0.2, 16)], "minus") if not spec else beard_r
        if hair_r:
            hair_r = _clip(hair_r, beard_r, "or")
            beard_r = []
    ear = _cr([(-0.42, -0.12), (-0.56, -0.14), (-0.63, 0.02), (-0.58, 0.2), (-0.46, 0.24), (-0.38, 0.14), (-0.36, 0.0)])
    # a faceless head shows its ear (unless long hair covers it): without it the head can read as the back of
    # someone's head while the shirt's neckline still faces us
    show_ear = faceless and bool(spec) and spec.get("ear", False)
    return face, hair_r, beard_r, ear, show_ear


def _head(add, line, J, u, d, skin, hair, hs, L, ink, lw):
    hx, hy = J["head"]
    R = J.get("_dims", {}).get("head_r", HEAD_R) * u
    D = lambda px, py: (hx + d * px * R, hy + py * R)
    T = lambda rings: _rings_path([[D(x, y) for x, y in r] for r in rings])
    face, hair_r, beard_r, ear, show_ear = head_rings(hs, bool(L.get("beard")) and L.get("top") != "hoodie", L.get("face") == "none")
    line_style = L.get("style") == "line"
    add(T([face]), skin, crescent=False)            # faces take the hair's shadow but no crescent (it reads as a mask)
    # face
    faceless = L.get("face") == "none"
    eyes = L.get("eyes", "dot")
    for ex, sc in (((0.3, 1.0), (0.72, 0.9)) if not faceless else ()):
        c = D(ex, -0.02)
        if eyes == "happy":
            line([(c[0] - R * 0.09 * sc, c[1] + R * 0.03), (c[0], c[1] - R * 0.07), (c[0] + R * 0.09 * sc, c[1] + R * 0.03)], lw * 0.9)
        else:
            add(ellipse(c[0], c[1], R * 0.07 * sc, R * 0.1), ink, stroke=False)
    bc = hair if not line_style and luminance(hair) < 0.5 else ink
    if faceless:
        L = dict(L, mouth="none", blush=False)
    if not faceless:
        line([D(0.19, -0.25), D(0.3, -0.3), D(0.41, -0.27)], lw * 0.85, col=bc)
        line([D(0.63, -0.29), D(0.73, -0.31), D(0.83, -0.27)], lw * 0.85, col=bc)
    if L.get("blush") and not line_style:
        for bx, br in ((0.2, 0.13), (0.82, 0.08)):
            c = D(bx, 0.3)
            add(ellipse(c[0], c[1], R * br, R * 0.07), mix(skin, "#E8505B", 0.3), stroke=False)
    mouth = L.get("mouth", "smile") if not L.get("beard") else "beard"
    if mouth == "open":
        add(smooth_closed([D(0.4, 0.5), D(0.7, 0.48), D(0.62, 0.64), D(0.48, 0.66)]), "#FFFFFF" if line_style else "#8A3B3B")
    elif mouth == "none":
        pass
    elif mouth == "beard":
        line([D(0.46, 0.58), D(0.56, 0.62), D(0.66, 0.57)], lw * 0.8)
    elif mouth == "small":
        line([D(0.48, 0.56), D(0.6, 0.55)], lw * 0.85)
    else:
        line([D(0.38, 0.5), D(0.52, 0.6), D(0.68, 0.52)], lw * 0.85)
    if beard_r:
        add(T(beard_r), hair)
    if not show_ear and hair_r:
        add(T(hair_r), hair)
    if show_ear:
        if hair_r:
            add(T(hair_r), hair)
        add(T([ear]), skin, stroke=False)               # a small C: only the back edge is drawn, it joins the cheek
        line([D(-0.43, -0.12), D(-0.56, -0.14), D(-0.63, 0.02), D(-0.58, 0.2), D(-0.45, 0.24)], lw * 0.9)
        if L.get("earring"):
            c = D(-0.5, 0.36)
            add(circle(c[0], c[1], R * 0.07), L.get("earring"), stroke=False)
    if hs == "ponytail":                               # the hair tie
        c = D(-0.92, -0.42)
        add(ellipse(c[0], c[1], R * 0.12, R * 0.16), L.get("tie", ink) if not line_style else ink)
    lc = "#FFFFFF" if line_style or luminance(hair) < 0.25 else mix(hair, "#000000", 0.45)
    lc = mix(hair, lc, 0.5)
    for st_ in (STRANDS.get(hs, []) if L.get("strands") else []):
        line([D(px, py) for px, py in st_], lw * 0.7, col=lc)
    if L.get("glasses") and not faceless:
        for ex, w_ in ((0.3, 0.36), (0.72, 0.3)):
            c = D(ex, -0.02)
            add(rounded_rect(c[0] - R * w_ / 2, c[1] - R * 0.14, R * w_, R * 0.28, R * 0.1), None)
        line([D(0.48, -0.04), D(0.57, -0.04)], lw * 0.9)
        line([D(0.12, -0.04), D(-0.3, -0.08)], lw * 0.9)
    hat = L.get("hat", "none")
    hc = L.get("hat_col", ink)
    if hat == "beanie":                                # covers the crown down to the brow, with a folded cuff
        crown = [(-0.06 + (x_ + 0.06) * 1.12, -0.12 + (y_ + 0.12) * 1.12 - 0.04) for x_, y_ in _cr(FACE)]
        top_ = _clip([crown], [[(-3, -3), (3, -3), (3, -0.42), (-3, -0.3)]], "and")
        add(T(top_), hc)
        cuff = _clip([crown], [[(-3, -0.62), (3, -0.74), (3, -0.42), (-3, -0.3)]], "and")
        add(T(cuff), mix(hc, "#000000", 0.12) if not line_style else hc)
    elif hat == "cap":                                 # a crown and a brim pointing forward
        crown = [(-0.06 + (x_ + 0.06) * 1.1, -0.12 + (y_ + 0.12) * 1.1 - 0.02) for x_, y_ in _cr(FACE)]
        add(T(_clip([crown], [[(-3, -3), (3, -3), (3, -0.5), (-3, -0.38)]], "and")), hc)
        add(T([_cr([(0.45, -0.62), (1.05, -0.62), (1.45, -0.5), (1.1, -0.42), (0.5, -0.46)])]), mix(hc, "#000000", 0.15) if not line_style else hc)
    elif hat == "headphones":                          # a band over the head and a cup over the ear
        band = _cr([(-0.5, 0.0), (-0.75, -0.9), (-0.2, -1.32), (0.45, -1.2), (0.32, -1.08), (-0.15, -1.18), (-0.6, -0.85), (-0.38, 0.0)])
        add(T([band]), ink if not line_style else "#FFFFFF")
        add(T([_cr([(-0.72, -0.25), (-0.3, -0.3), (-0.22, 0.25), (-0.66, 0.32)])]), hc)



def _held(out, J, kind, u, d, col, screen, ink, lw, behind):
    def add(path, fill):
        out.append(Shape(path, fill=fill, stroke=ink, width=lw, join="round"))
    w = J["f_hand"]
    if kind == "phone":
        add(rounded_rect(w[0] - 2.3 * u, w[1] - 8 * u, 4.6 * u, 8.4 * u, 1 * u), col)
        add(rounded_rect(w[0] - 1.6 * u, w[1] - 7.2 * u, 3.2 * u, 6.6 * u, 0.6 * u), screen)
    elif kind == "phone_ear":
        add(rounded_rect(w[0] - 2.1 * u, w[1] - 7 * u, 4.2 * u, 8.4 * u, 1 * u), col)
    elif kind == "tablet" and behind:
        bw = J["b_hand"]
        cx, cy = (w[0] + bw[0]) / 2, (w[1] + bw[1]) / 2 - 3.5 * u
        add(rounded_rect(cx - 8.5 * u, cy - 6.5 * u, 17 * u, 12 * u, 1.4 * u), col)
        add(rounded_rect(cx - 7.2 * u, cy - 5.2 * u, 14.4 * u, 9.4 * u, 0.8 * u), screen)
    elif kind == "box" and not behind:
        bw = J["b_hand"]
        cx, cy = (w[0] + bw[0]) / 2 + d * 2 * u, (w[1] + bw[1]) / 2 - 5 * u
        add(rect(cx - 9 * u, cy - 8 * u, 18 * u, 13 * u), "#E9C893")
        add(rect(cx - 9 * u, cy - 8 * u, 18 * u, 3.2 * u), "#D8AF6C")
        add(rect(cx - 2 * u, cy - 8 * u, 4 * u, 13 * u), "#F6E2BC")
    elif kind == "cup" and not behind:              # a takeaway cup in the front hand
        cx, cy = w[0] + d * 0.6 * u, w[1] - 1.4 * u
        add(polygon([(cx - 2.3 * u, cy - 3.6 * u), (cx + 2.3 * u, cy - 3.6 * u), (cx + 1.7 * u, cy + 3.4 * u), (cx - 1.7 * u, cy + 3.4 * u)]), "#FFFFFF")
        add(rounded_rect(cx - 2.7 * u, cy - 4.8 * u, 5.4 * u, 1.4 * u, 0.6 * u), col)
        add(polygon([(cx - 2.05 * u, cy - 0.8 * u), (cx + 2.05 * u, cy - 0.8 * u), (cx + 1.85 * u, cy + 1.6 * u), (cx - 1.85 * u, cy + 1.6 * u)]), screen)
    elif kind == "book" and not behind:             # an open book between the hands
        bw_ = J["b_hand"]
        cx, cy = (w[0] + bw_[0]) / 2, (w[1] + bw_[1]) / 2 - 2.5 * u
        add(polygon([(cx, cy + 1 * u), (cx - 7.5 * u, cy - 0.5 * u), (cx - 7.5 * u, cy - 9 * u), (cx, cy - 7.5 * u)]), "#FFFFFF")
        add(polygon([(cx, cy + 1 * u), (cx + 7.5 * u, cy - 0.5 * u), (cx + 7.5 * u, cy - 9 * u), (cx, cy - 7.5 * u)]), "#FFFFFF")
        add(polygon([(cx - 8.3 * u, cy + 0.2 * u), (cx, cy + 1.8 * u), (cx + 8.3 * u, cy + 0.2 * u), (cx + 8.3 * u, cy + 1.2 * u),
                     (cx, cy + 2.8 * u), (cx - 8.3 * u, cy + 1.2 * u)]), col)
    elif kind == "laptop_hand" and behind:          # open laptop resting on the back hand and forearm
        bw_ = J["b_hand"]
        bx, by = bw_[0] + d * 2 * u, bw_[1] - 1.2 * u
        add(polygon([(bx - d * 9 * u, by - 1.4 * u), (bx + d * 8 * u, by - 1.4 * u), (bx + d * 11 * u, by - 15 * u),
                     (bx - d * 6 * u, by - 15 * u)]), col)
        add(rounded_rect(bx - 11 * u, by - 2.2 * u, 22 * u, 2.4 * u, 1 * u), mix(col, "#FFFFFF", 0.35))
    elif kind == "laptop_lap" and behind:
        k = J["f_kn"]
        hp = J["hip"]
        bx, by = _lerp(hp, k, 0.6)
        add(polygon([(bx - d * 8 * u, by - 1.6 * u), (bx + d * 7 * u, by - 1.6 * u), (bx + d * 9.5 * u, by - 14 * u), (bx - d * 5.5 * u, by - 14 * u)]), col)
        add(rounded_rect(bx - 10 * u, by - 2.2 * u, 20 * u, 2.4 * u, 1 * u), mix(col, "#FFFFFF", 0.35))


def random_pose(rng, sit=False, tries=40, arch="standard"):
    """A new pose inside the joint limits that passes check() for that body type (no hand inside the head and so on)."""
    for _ in range(tries):
        p = _random_pose(rng, sit)
        if not check(skeleton(p, 0, 0, 100, 1, arch), 100, p) and not check(skeleton(p, 0, 0, 100, -1, arch), 100, p):
            return p
    return POSES["sit" if sit else "stand"]


def _random_pose(rng, sit=False):
    lo = LIMITS
    r = lambda k, a=None, b=None: rng.uniform(a if a is not None else lo[k][0], b if b is not None else lo[k][1])
    if sit:
        legs = ((r("hip", 70, 100), r("knee", 70, 110)), (r("hip", 70, 100), r("knee", 70, 110)))
    else:
        legs = ((r("hip", -35, 35), r("knee", 0, 60)), (r("hip", -35, 45), r("knee", 0, 60)))
    return (r("lean"), r("tilt"), (r("shoulder"), r("elbow")), (r("shoulder"), r("elbow")), legs[0], legs[1],
            {"sit": True} if sit else {})


def check(J, h, pose):
    """Problems with a drawn pose, as a list of strings (empty: fine). Used by the stress test."""
    probs = []
    u = J["_u"]
    vals = [v for k, v in J.items() if not k.startswith("_")]
    if any(not (math.isfinite(px) and math.isfinite(py)) for px, py in vals):
        return ["not finite"]
    hx, hy = J["head"]
    feet_y = max(J["b_an"][1], J["f_an"][1])
    if hy > J["shoulder"][1]:
        probs.append("head below shoulders")
    if hy > J["hip"][1]:
        probs.append("head below hips")
    for side in ("b", "f"):                          # bones keep their lengths
        Dm = J.get("_dims") or dims_for()
        for a, b, L in ((side + "_sh", side + "_el", Dm["upper_arm"]), (side + "_el", side + "_wr", Dm["forearm"]),
                        (side + "_hp", side + "_kn", Dm["thigh"]), (side + "_kn", side + "_an", Dm["shin"])):
            got = math.hypot(J[a][0] - J[b][0], J[a][1] - J[b][1]) / u
            if abs(got - L) > 0.5:
                probs.append(f"{a}-{b} length {got:.1f}")
        if J[side + "_kn"][1] > feet_y + 3.5 * u and not pose[6].get("kneel"):
            probs.append(f"{side} knee below the feet")
        hand = J[side + "_hand"]
        if math.hypot(hand[0] - hx, hand[1] - hy) < Dm["head_r"] * u * 0.6:
            probs.append(f"{side} hand inside the head")
    span = feet_y - min(p[1] for p in vals)
    if not pose[6].get("sit") and not pose[6].get("kneel") and not (60 * u < span < 125 * u * max(1.0, (Dm["thigh"] + Dm["shin"]) / (THIGH + SHIN) * 0.55 + Dm["upper_arm"] / UPPER_ARM * 0.5)):   # long-limbed looks reach higher
        probs.append(f"standing height {span / u:.0f}")
    return probs
