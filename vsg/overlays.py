"""Moving extras drawn over video frames: snow, fireworks, hearts, confetti, autumn leaves, petals, sparkles, bubbles.

They are drawn straight onto the finished frame pixels (OpenCV), so any design can have them, and they cost almost
nothing next to drawing the design. Every particle repeats a whole number of times per loop (or lives inside the loop
and fades out), so the clip still loops seamlessly. Speeds are in real seconds, so a 6 s and a 20 s clip look alike."""
import math
import random

EXTRAS = {"auto": "Auto (by holiday: snow, fireworks, hearts, leaves...)", "none": "None", "snow": "Falling snow",
          "fireworks": "Fireworks", "hearts": "Floating hearts", "confetti": "Falling confetti", "leaves": "Falling autumn leaves",
          "petals": "Drifting petals", "sparkles": "Twinkling sparkles", "bubbles": "Rising bubbles",
          "light_leaks": "Light leaks", "bokeh": "Soft bokeh lights", "dust": "Floating dust", "rain": "Rain",
          "starfield": "Warp-speed stars", "lens_flare": "Lens flare", "news": "Breaking news lower third",
          "ticker": "Stock market ticker", "crypto_ticker": "Crypto price ticker", "special_report": "Special report banner",
          "weather_alert": "Weather alert banner", "weather": "Weather forecast strip", "market_widget": "Market index widget",
          "live_stream": "Live stream badge + hearts", "subscribe": "Subscribe button click", "scoreboard": "Sports score bug",
          "viewfinder": "Camera viewfinder (REC)", "lower_third": "Name and title lower third",
          "notifications": "Phone notifications", "like_button": "Like button click", "live_chat": "Live chat",
          "on_air": "ON AIR sign + audio bars", "swipe_up": "Swipe up / call to action", "loading": "Loading bar",
          "countdown": "Countdown 5 to 1", "sale_badge": "Spinning sale badge", "rating_stars": "Review stars",
          "location_pin": "Location pin drop", "chat_bubbles": "Chat bubbles + typing", "battery_charge": "Battery charging",
          "audio_player": "Audio / podcast player", "kpi_ring": "Percentage ring", "speed_gauge": "Speedometer gauge"}
BY_SEASON = {"christmas": "snow", "winter": "snow", "hanukkah": "snow", "new_year": "fireworks", "independence": "fireworks",
             "diwali": "fireworks", "lunar_new_year": "fireworks", "valentine": "hearts", "mothers_day": "hearts",
             "graduation": "confetti", "pride": "confetti", "holi": "confetti", "juneteenth": "confetti",
             "autumn": "leaves", "thanksgiving": "leaves", "oktoberfest": "leaves",
             "spring": "petals", "easter": "petals", "ramadan": "sparkles", "eid_al_adha": "sparkles",
             "high_holidays": "sparkles", "summer": "bubbles"}


# Auto also matches extras to what a design shows, so each lands where it makes sense (leaves on plants, bubbles under
# the sea, confetti on a sale or a trophy), never on a map or a mandala. (category, style) or (category, None) for all.
BY_STYLE = {
    ("Botanical", "branches"): "leaves", ("Botanical", "monstera"): "leaves", ("Botanical", "wildflowers"): "petals",
    ("Kids", "ocean"): "bubbles", ("Isometric", "iso_reef"): "bubbles", ("Isometric", "iso_beach"): "bubbles",
    ("Travel & summer", "beach"): "bubbles", ("Beauty & spa", "spa"): "bubbles", ("Beauty & spa", "makeup"): "sparkles",
    ("Zodiac & astrology", None): "sparkles", ("Wedding stationery", "wedding_suite"): "petals",
    ("Wedding stationery", "wedding_invitation"): "petals", ("Wedding stationery", "save_the_date"): "sparkles",
    ("Cards & invitations", "card_christmas"): "snow", ("Cards & invitations", "card_valentine"): "hearts",
    ("Cards & invitations", "card_lunar"): "fireworks", ("Cards & invitations", "lunar_goat"): "fireworks",
    ("Cards & invitations", "card_spring"): "petals", ("Cards & invitations", "card_mothers"): "petals",
    ("Cards & invitations", "card_graduation"): "confetti", ("Cards & invitations", "luxury_invite"): "sparkles",
    ("Cards & invitations", "deco_frames"): "sparkles",
    ("Emblems & certificates", "trophies"): "confetti", ("Emblems & certificates", "medals"): "confetti",
    ("Emblems & certificates", "winner_emblem"): "confetti", ("Emblems & certificates", "award_badges"): "confetti",
    ("Sale banners & tags", "banner"): "confetti", ("Sale banners & tags", "stickers"): "confetti",
    ("Sale banners & tags", "tags"): "confetti", ("Sale banners & tags", "blackfriday"): "confetti",
    ("Isometric", "iso_christmas"): "snow", ("Isometric", "iso_ski"): "snow", ("Isometric", "iso_balloons"): "confetti",
}


def themed(category, style):
    return BY_STYLE.get((category, style)) or BY_STYLE.get((category, None))


def pick(extra, season, category=None, style=None):
    """Which extra a video gets. Auto: the holiday's (snow at Christmas...), else the one that fits the design."""
    if extra == "auto":
        return BY_SEASON.get(season or "", None) or themed(category, style)
    return None if extra in (None, "none") else extra


def _loops(secs, period):
    return max(1, int(round(secs / max(0.1, period))))


def apply(frame, kind, t, seed, secs, colors=None):
    """Draw the extra onto an RGB uint8 numpy frame at loop time t; returns the new frame."""
    if kind.startswith("fx:"):                                 # a picture effect first (see vidfx), then the extra: "fx:zoom+snow"
        from . import vidfx
        fx_, _p, kind = kind[3:].partition("+")
        frame = vidfx.apply(frame, fx_, t, seed, secs)
        if not kind:
            return frame
    if kind.startswith("bolt:"):                               # lightning on a logo, over everything
        from . import bolts
        spec, _p, kind = kind[5:].partition("+")
        return bolts.over_frame(apply(frame, kind, t, seed, secs, colors) if kind else frame, spec, seed, t, secs)
    if kind.startswith("fire:"):                               # fire on a logo
        from . import flames
        spec, _p, kind = kind[5:].partition("+")
        return flames.over_frame(apply(frame, kind, t, seed, secs, colors) if kind else frame, spec, seed, t, secs)
    if kind.startswith("ride:"):                               # eyeballs and the like round a logo
        from . import riders
        spec, _p, kind = kind[5:].partition("+")
        return riders.over_frame(apply(frame, kind, t, seed, secs, colors) if kind else frame, spec, seed, t, secs)
    if kind.startswith("mosh:"):                               # parts of the picture that melt
        from . import mosh
        spec, _p, kind = kind[5:].partition("+")
        return mosh.over_frame(apply(frame, kind, t, seed, secs, colors) if kind else frame, spec, seed, t, secs)
    if kind.startswith("lava:"):                               # liquid wax over a logo, on top of everything else
        from . import geoart110
        spec, _p, kind = kind[5:].partition("+")
        return geoart110.over_frame(apply(frame, kind, t, seed, secs, colors) if kind else frame, spec, seed, t, secs)
    import cv2
    import numpy as np
    h, w = frame.shape[:2]
    k = w / 1920.0
    r = random.Random(f"{kind}|{seed}")
    S = 16                                                     # sub-pixel drawing (cv2 shift=4)
    if kind == "snow":
        mask = np.zeros((h, w), np.uint8)
        n = int(320 * (h / w) / (1080 / 1920))                # the same snowfall at any size (taller frames get more)
        for _ in range(n):
            z = r.random() ** 0.7                              # depth: far flakes small, dim and slow
            rad = (1.4 + 3.8 * z) * k
            passes = _loops(secs, 5.0 + 9.0 * (1 - z))
            x0, y0, ph = r.random(), r.random(), r.random()
            sway = _loops(secs, 3.0 + 3 * r.random())
            y = ((y0 + passes * t) % 1.0) * (h + 4 * rad) - 2 * rad
            x = x0 * w + math.sin(math.tau * (sway * t + ph)) * rad * 5
            val = int(255 * (0.45 + 0.55 * z))
            cv2.circle(mask, (int(x * S), int(y * S)), max(1, int(rad * S)), val, -1, cv2.LINE_AA, shift=4)
        soft = cv2.GaussianBlur(mask, (0, 0), max(0.6, 0.9 * k))
        m = soft.astype(np.float32)[..., None] / 255.0
        light = float(frame[::8, ::8].mean()) > 165           # on a light design white snow would vanish:
        if light:                                              # pale blue-grey flakes with a soft shadow instead
            sh = cv2.GaussianBlur(mask, (0, 0), 2.2 * k).astype(np.float32)[..., None] / 255.0
            out = frame.astype(np.float32) * (1 - 0.28 * sh)
            flake = np.array([198, 212, 232], np.float32)
            out = out * (1 - m) + flake * m
        else:
            out = frame.astype(np.float32) * (1 - m) + 255.0 * m
        return out.astype(np.uint8)
    if kind == "hearts":
        over = np.zeros_like(frame)
        alpha = np.zeros((h, w), np.uint8)
        cols = [(255, 77, 109), (255, 117, 143), (255, 179, 193), (230, 57, 70), (255, 255, 255)]
        n = 46
        for _ in range(n):
            z = r.random()
            size = (10 + 26 * z) * k
            passes = _loops(secs, 6.0 + 8.0 * (1 - z))
            x0, y0, ph = r.random(), r.random(), r.random()
            sway = _loops(secs, 4.0)
            y = h + 2 * size - ((y0 + passes * t) % 1.0) * (h + 4 * size)
            x = x0 * w + math.sin(math.tau * (sway * t + ph)) * size * 1.5
            pts = []
            for q in range(40):
                a = math.tau * q / 40
                hx = 16 * math.sin(a) ** 3
                hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
                pts.append([int((x + hx * size / 17) * S), int((y + hy * size / 17) * S)])
            fade = min(1.0, max(0.0, y / (h * 0.35)))         # they fade out towards the top
            col = cols[int(r.random() * len(cols))]
            cv2.fillPoly(over, [np.array(pts, np.int32)], col, cv2.LINE_AA, shift=4)
            cv2.fillPoly(alpha, [np.array(pts, np.int32)], int(255 * (0.55 + 0.45 * z) * fade), cv2.LINE_AA, shift=4)
        m = alpha.astype(np.float32)[..., None] / 255.0
        return (frame.astype(np.float32) * (1 - m) + over.astype(np.float32) * m).astype(np.uint8)
    if kind == "fireworks":
        over = np.zeros_like(frame)
        pal = colors or [(255, 214, 102), (255, 92, 138), (102, 217, 255), (178, 255, 102), (255, 255, 255), (199, 125, 255)]
        life = 2.6                                             # seconds a burst lasts (rise + burst + fade)
        nb = _loops(secs, 0.9)                                 # about one new burst a second
        for b in range(nb):
            tb = (b + r.uniform(-0.3, 0.3)) / nb
            cx, cy = r.uniform(0.12, 0.88) * w, r.uniform(0.12, 0.5) * h
            col = pal[int(r.random() * len(pal))]
            col2 = pal[int(r.random() * len(pal))]
            npart = r.randint(46, 80)
            speed = r.uniform(0.16, 0.26) * h
            seeds = [(r.uniform(0, math.tau), r.uniform(0.55, 1.0)) for _ in range(npart)]
            age = ((t - tb) % 1.0) * secs / life                # 0..1 over the burst's life
            if age >= 1:
                continue
            rise = 0.22
            if age < rise:                                     # the rocket climbing, a small bright streak
                f = age / rise
                y = h * 1.02 - (h * 1.02 - cy) * (1 - (1 - f) ** 2)
                y2 = y + 0.05 * h
                cv2.line(over, (int(cx * S), int(y * S)), (int(cx * S), int(y2 * S)), (255, 236, 200), max(1, int(2 * k)), cv2.LINE_AA, shift=4)
                continue
            a = (age - rise) / (1 - rise)
            bright = (1 - a) ** 1.6
            for ang, sp in seeds:
                d = speed * sp * (1 - (1 - a) ** 2.2)          # fast out, slowing down
                gy = 0.12 * h * a * a                          # sinking a little
                x, y = cx + math.cos(ang) * d, cy + math.sin(ang) * d + gy
                d2 = speed * sp * (1 - (1 - max(0.0, a - 0.06)) ** 2.2)
                x2, y2 = cx + math.cos(ang) * d2, cy + math.sin(ang) * d2 + 0.12 * h * max(0.0, a - 0.06) ** 2
                c = col if sp > 0.75 else col2
                cc = tuple(int(v * bright) for v in c)
                cv2.line(over, (int(x2 * S), int(y2 * S)), (int(x * S), int(y * S)), cc, max(1, int(2.2 * k)), cv2.LINE_AA, shift=4)
                cv2.circle(over, (int(x * S), int(y * S)), max(1, int(2.2 * k * S)), tuple(min(255, int(v * bright * 1.2) + 40) for v in c), -1, cv2.LINE_AA, shift=4)
        glow = cv2.GaussianBlur(over, (0, 0), 6 * k)
        over = cv2.add(over, glow)
        return cv2.add(frame, over)                            # light adds up, like real fireworks
    from . import overlays2
    if overlays2.split(kind)[0] in overlays2.KINDS:
        return overlays2.apply(frame, kind, t, seed, secs)
    if kind == "confetti":
        return _confetti(frame, t, r, secs, k, S, colors)
    if kind in ("leaves", "petals"):
        return _tumble(frame, kind, t, r, secs, k, S, colors)
    if kind == "sparkles":
        return _sparkles(frame, t, r, secs, k, S)
    if kind == "bubbles":
        return _bubbles(frame, t, r, secs, k, S)
    return frame


def _blend(frame, over, alpha):
    import numpy as np
    m = alpha.astype(np.float32)[..., None] / 255.0
    return (frame.astype(np.float32) * (1 - m) + over.astype(np.float32) * m).astype(np.uint8)


def _tumble(frame, kind, t, r, secs, k, S, colors=None):
    """Confetti, leaves or petals falling and turning over as they go (they flip: seen edge-on, they get thin)."""
    import cv2
    import numpy as np
    h, w = frame.shape[:2]
    over = np.zeros_like(frame)
    alpha = np.zeros((h, w), np.uint8)
    if kind == "confetti":
        cols = colors or [(255, 89, 94), (255, 202, 58), (138, 201, 38), (25, 130, 196), (106, 76, 147), (255, 146, 76), (255, 255, 255)]
        n, size_k, fall_s = 150, 9, (4.5, 8.0)
    elif kind == "leaves":
        cols = [(214, 104, 35), (190, 68, 32), (232, 160, 48), (160, 82, 45), (204, 140, 40), (150, 40, 30)]
        n, size_k, fall_s = 30, 34, (7.0, 12.0)
    else:
        cols = [(255, 192, 203), (255, 214, 224), (255, 240, 245), (248, 168, 190), (255, 255, 255)]
        n, size_k, fall_s = 60, 12, (7.0, 12.0)
    n = int(n * (h / w) / (1080 / 1920))
    for _ in range(n):
        z = r.random() ** 0.8
        size = (0.5 + 0.7 * z) * size_k * k
        passes = _loops(secs, fall_s[1] - (fall_s[1] - fall_s[0]) * z)
        x0, y0, ph = r.random(), r.random(), r.random()
        sway = _loops(secs, 2.5 + 2.5 * r.random())
        spin = _loops(secs, 1.2 + 2.5 * r.random()) * (1 if r.random() < 0.5 else -1)
        flip = _loops(secs, 0.8 + 1.6 * r.random())
        col = cols[int(r.random() * len(cols))]
        y = ((y0 + passes * t) % 1.0) * (h + 6 * size) - 3 * size
        drift = (0.06 if kind != "confetti" else 0.02) * w
        x = (x0 * w + math.sin(math.tau * (sway * t + ph)) * size * (3 if kind == "confetti" else 4) + drift * ((passes * t + y0) % 1.0)) % (w + 4 * size) - 2 * size
        a = math.tau * (spin * t + ph)
        sq = 0.15 + 0.85 * abs(math.cos(math.tau * (flip * t + ph * 0.7)))      # turning over
        if kind == "confetti":
            pts = [(-1, -0.45), (1, -0.45), (1, 0.45), (-1, 0.45)]
        elif kind == "leaves":
            pts = [(math.cos(q) * (1.0 if q < math.pi else 0.95), math.sin(q) * 0.5 * (1 - 0.6 * abs(math.cos(q)) ** 6))
                   for q in [math.tau * i / 18 for i in range(18)]]
            pts = [(px * (1 - 0.25 * (px > 0.6)), py) for px, py in pts]
        else:
            pts = [(math.cos(q) * 1.0, math.sin(q) * 0.62 * (1 - 0.35 * math.cos(q))) for q in [math.tau * i / 14 for i in range(14)]]
        poly = []
        ca, sa = math.cos(a), math.sin(a)
        for px, py in pts:
            px, py = px * size, py * size * sq
            poly.append([int((x + px * ca - py * sa) * S), int((y + px * sa + py * ca) * S)])
        shade = 0.7 + 0.3 * sq                               # the far side is a little darker
        c = tuple(int(v * shade) for v in col)
        cv2.fillPoly(over, [np.array(poly, np.int32)], c, cv2.LINE_AA, shift=4)
        cv2.fillPoly(alpha, [np.array(poly, np.int32)], int(255 * (0.7 + 0.3 * z)), cv2.LINE_AA, shift=4)
        if kind == "leaves":                                 # a vein down the middle
            p0 = (int((x - size * 0.9 * ca) * S), int((y - size * 0.9 * sa) * S))
            p1 = (int((x + size * 0.9 * ca) * S), int((y + size * 0.9 * sa) * S))
            cv2.line(over, p0, p1, tuple(int(v * shade * 0.7) for v in col), max(1, int(1.2 * k)), cv2.LINE_AA, shift=4)
    return _blend(frame, over, alpha)


def _sparkles(frame, t, r, secs, k, S):
    """Four-pointed sparkles that fade in, flash and fade out where they are, with a soft glow."""
    import cv2
    import numpy as np
    h, w = frame.shape[:2]
    over = np.zeros_like(frame)
    light = float(frame[::8, ::8].mean()) > 165
    col = (255, 214, 120) if light else (255, 246, 220)
    n = int(70 * (h / w) / (1080 / 1920))
    for _ in range(n):
        x, y = r.random() * w, r.random() * h
        size = (6 + 18 * r.random() ** 2) * k
        per = _loops(secs, 1.6 + 2.4 * r.random())
        ph = r.random()
        u = (per * t + ph) % 1.0
        g = max(0.0, math.sin(math.pi * min(1.0, u / 0.45))) if u < 0.45 else 0.0
        if g < 0.03:
            continue
        L = size * g
        c = tuple(int(v * g) for v in col)
        star = []
        for q in range(8):
            ang = math.tau * q / 8
            rr = L if q % 2 == 0 else L * 0.16
            star.append([int((x + math.cos(ang) * rr) * S), int((y + math.sin(ang) * rr) * S)])
        cv2.fillPoly(over, [np.array(star, np.int32)], c, cv2.LINE_AA, shift=4)
    glow = cv2.GaussianBlur(over, (0, 0), 5 * k)
    over = cv2.add(over, glow)
    if light:                                                # golden glints on light designs: blend, don't add
        m = cv2.cvtColor(over, cv2.COLOR_RGB2GRAY)
        return _blend(frame, over, np.clip(m.astype(np.int32) * 2, 0, 255).astype(np.uint8))
    return cv2.add(frame, over)


def _bubbles(frame, t, r, secs, k, S):
    """Soap bubbles rising with a little wobble: a thin rim and a bright highlight, see-through in the middle."""
    import cv2
    import numpy as np
    h, w = frame.shape[:2]
    over = np.zeros_like(frame)
    alpha = np.zeros((h, w), np.uint8)
    light = float(frame[::8, ::8].mean()) > 165
    rim = (120, 170, 210) if light else (210, 235, 255)
    n = int(40 * (h / w) / (1080 / 1920))
    for _ in range(n):
        z = r.random()
        rad = (8 + 34 * z ** 1.5) * k
        passes = _loops(secs, 9.0 - 3.0 * z)
        x0, y0, ph = r.random(), r.random(), r.random()
        sway = _loops(secs, 3.0 + 2.0 * r.random())
        y = h + 2 * rad - ((y0 + passes * t) % 1.0) * (h + 4 * rad)
        x = x0 * w + math.sin(math.tau * (sway * t + ph)) * rad * 1.2
        c = (int(x * S), int(y * S))
        cv2.circle(over, c, int(rad * S), rim, max(1, int(1.6 * k)), cv2.LINE_AA, shift=4)
        cv2.circle(alpha, c, int(rad * S), int(150 + 80 * z), max(1, int(1.6 * k)), cv2.LINE_AA, shift=4)
        cv2.circle(alpha, c, int(rad * S), 22, -1, cv2.LINE_AA, shift=4)
        hc = (int((x - rad * 0.4) * S), int((y - rad * 0.4) * S))
        cv2.circle(over, hc, int(rad * 0.18 * S), (255, 255, 255), -1, cv2.LINE_AA, shift=4)
        cv2.circle(alpha, hc, int(rad * 0.18 * S), 220, -1, cv2.LINE_AA, shift=4)
    over[alpha == 22] = rim
    return _blend(frame, over, alpha)


def _confetti(frame, t, r, secs, k, S, colors=None):
    """Party confetti: paper strips, squares and dots plus a few curly ribbons, a little metallic foil among them.
    Each piece flutters as it falls: it turns over (getting thin edge-on, the back a shade darker), spins, and drifts
    from side to side as air catches it. Near pieces are bigger, faster and sharper than far ones."""
    import cv2
    import numpy as np
    h, w = frame.shape[:2]
    over = np.zeros_like(frame)
    alpha = np.zeros((h, w), np.uint8)
    cols = colors or [(255, 71, 87), (255, 196, 0), (46, 213, 115), (30, 144, 255), (165, 94, 234), (255, 127, 80),
                      (0, 210, 211), (255, 105, 180)]
    foil = [(255, 215, 120), (220, 225, 235)]
    n = int(230 * (h / w) / (1080 / 1920))
    pieces = []
    for _ in range(n):
        z = r.random() ** 0.6
        pieces.append((z, r.random()))
    pieces.sort()                                              # far ones drawn first
    for z, _q in pieces:
        kind = r.random()
        shape = "strip" if kind < 0.5 else ("square" if kind < 0.78 else ("dot" if kind < 0.93 else "ribbon"))
        size = (9 + 15 * z) * k * (1.6 if shape == "ribbon" else 1.0)
        passes = _loops(secs, 9.0 - 4.5 * z)
        x0, y0, ph = r.random(), r.random(), r.random()
        sway = _loops(secs, 1.8 + 2.2 * r.random())
        spin = _loops(secs, 1.5 + 3.0 * r.random()) * (1 if r.random() < 0.5 else -1)
        flip = _loops(secs, 0.5 + 1.2 * r.random())
        metal = r.random() < 0.12
        col = foil[int(r.random() * 2)] if metal else cols[int(r.random() * len(cols))]
        u = (y0 + passes * t) % 1.0
        y = u * (h + 6 * size) - 3 * size
        x = x0 * w + math.sin(math.tau * (sway * t + ph)) * size * 2.6
        a = math.tau * (spin * t + ph)
        fl = math.cos(math.tau * (flip * t + ph * 0.7))
        sq = 0.08 + 0.92 * abs(fl)
        shade = 1.0 if fl > 0 else 0.72                        # the back of the paper is darker
        if metal:                                              # foil flashes as it turns to the light
            shade = 0.75 + 0.6 * abs(fl) ** 8
        c = tuple(min(255, int(v * shade)) for v in col)
        a_ = int(255 * (0.55 + 0.45 * z))
        ca, sa = math.cos(a), math.sin(a)
        if shape == "ribbon":                                  # a curly ribbon: a wavy thick line that coils as it turns
            pts = []
            for i in range(14):
                f = i / 13 - 0.5
                px = f * size * 2.4
                py = math.sin(f * 9 + math.tau * flip * t) * size * 0.35 * sq
                pts.append([int((x + px * ca - py * sa) * S), int((y + px * sa + py * ca) * S)])
            arr = np.array(pts, np.int32)
            cv2.polylines(over, [arr], False, c, max(1, int(size * 0.16)), cv2.LINE_AA, shift=4)
            cv2.polylines(alpha, [arr], False, a_, max(1, int(size * 0.16)), cv2.LINE_AA, shift=4)
            continue
        if shape == "dot":
            ax = (int(size * 0.45 * S), max(1, int(size * 0.45 * sq * S)))
            cv2.ellipse(over, (int(x * S), int(y * S)), ax, math.degrees(a), 0, 360, c, -1, cv2.LINE_AA, shift=4)
            cv2.ellipse(alpha, (int(x * S), int(y * S)), ax, math.degrees(a), 0, 360, a_, -1, cv2.LINE_AA, shift=4)
            continue
        hw, hh = (size * 0.7, size * 0.22) if shape == "strip" else (size * 0.42, size * 0.42)
        poly = []
        for px, py in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
            py *= sq
            poly.append([int((x + px * ca - py * sa) * S), int((y + px * sa + py * ca) * S)])
        arr = np.array(poly, np.int32)
        cv2.fillPoly(over, [arr], c, cv2.LINE_AA, shift=4)
        cv2.fillPoly(alpha, [arr], a_, cv2.LINE_AA, shift=4)
    if k > 0:                                                  # the faintest depth haze: far pieces a touch soft
        over = cv2.GaussianBlur(over, (0, 0), 0.6 * k)
        alpha = cv2.GaussianBlur(alpha, (0, 0), 0.6 * k)
    return _blend(frame, over, alpha)
