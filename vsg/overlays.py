"""Moving extras drawn over video frames: falling snow, fireworks and floating hearts.

They are drawn straight onto the finished frame pixels (OpenCV), so any design can have them, and they cost almost
nothing next to drawing the design. Every particle repeats a whole number of times per loop (or lives inside the loop
and fades out), so the clip still loops seamlessly. Speeds are in real seconds, so a 6 s and a 20 s clip look alike."""
import math
import random

EXTRAS = {"auto": "Auto (by holiday: snow, fireworks, hearts)", "none": "None", "snow": "Falling snow",
          "fireworks": "Fireworks", "hearts": "Floating hearts"}
BY_SEASON = {"christmas": "snow", "winter": "snow", "hanukkah": "snow", "new_year": "fireworks", "independence": "fireworks",
             "diwali": "fireworks", "lunar_new_year": "fireworks", "valentine": "hearts", "mothers_day": "hearts"}


def pick(extra, season):
    if extra == "auto":
        return BY_SEASON.get(season or "", None)
    return None if extra in (None, "none") else extra


def _loops(secs, period):
    return max(1, int(round(secs / max(0.1, period))))


def apply(frame, kind, t, seed, secs, colors=None):
    """Draw the extra onto an RGB uint8 numpy frame at loop time t; returns the new frame."""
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
    return frame
