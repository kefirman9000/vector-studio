"""Classic grey desktop interface (the 90s computer look used for wanted-poster, "found file" and nostalgia designs):
bevelled grey windows with a navy title bar, file-name labels in capitals (IMAGE.PNG, HELP.EXE), dialog boxes, progress
bars, desktop icons and a pixel cursor. Generic: no real operating system's logo, names or start button.
  os_desktop - a desktop collage: four or five overlapping windows, desktop icons and a cursor
  os_frame   - one big window as a frame, its content area left plain for a photo or text (copy space)
  os_kit     - a kit sheet: windows, dialogs, buttons, progress bars, icons and a cursor laid out to pick from"""
import math

from .core import Doc, Shape, rect, polygon, circle, mix
from .trends2 import _info

GREY, LIGHT, SHADOW, DARK = "#C0C0C0", "#FFFFFF", "#808080", "#0A0A0A"
GROUNDS = {"teal": "#008080", "navy": "#1B2A6B", "plum": "#5B3A70", "olive": "#6B7A3A", "cream": "#EFE7D6", "black": "#111111",
           "dusty pink": "#D8A7B1"}
BARS = [("#000080", "#1084D0"), ("#5A1E6B", "#B04FC8"), ("#1E5631", "#4CAF6A"), ("#7A1F1F", "#D24A4A"), ("#222222", "#6A6A6A")]
FILES = ["IMAGE.PNG", "PHOTO.JPG", "NOTES.TXT", "HELP.EXE", "README.DOC", "ERROR.LOG", "MEMORIES.ZIP", "DIARY.DOC",
         "SYSTEM.INI", "SETUP.EXE", "MUSIC.WAV", "DRAFT.TXT", "UNTITLED.BMP", "LOVE.EXE", "TODO.TXT"]
MESSAGES = [("ERROR", "Something went wrong.", "warn"), ("WARNING", "Are you sure you want to quit?", "warn"),
            ("SYSTEM", "Task completed successfully.", "info"), ("HELP", "Need a hand? Press OK.", "help"),
            ("ALERT", "Low battery. Take a break.", "warn"), ("MESSAGE", "You have 1 new message.", "info")]


def _text(doc, layer, s, cx, cy, cap, maxw, col, left=None):
    from . import fonts
    key = "pixel"
    sh, w, _c, _t = fonts.text(key, s, cx, cy, cap, maxw, col, keep_case=True)
    if left is not None:                              # left-aligned: move the line so it starts at `left`
        dx = left - (cx - w / 2)
        sh = [g.moved(dx, 0) for g in sh]
    for g in sh:
        doc.add(layer, g)
    return w


def _bevel(doc, layer, x, y, w, h, t, up=True, face=GREY):
    """A raised (or sunken) bevelled box: light on the top and left edges, dark on the bottom and right."""
    hi, lo = (LIGHT, SHADOW) if up else (SHADOW, LIGHT)
    doc.add(layer, Shape(rect(x, y, w, h), fill=DARK if up else LIGHT))
    doc.add(layer, Shape(rect(x, y, w - t, h - t), fill=hi))
    doc.add(layer, Shape(rect(x + t, y + t, w - 2 * t, h - 2 * t), fill=lo))
    doc.add(layer, Shape(rect(x + t, y + t, w - 3 * t, h - 3 * t), fill=hi if not up else mix(hi, face, 0.0)))
    doc.add(layer, Shape(rect(x + 2 * t, y + 2 * t, w - 4 * t, h - 4 * t), fill=face))


def _button(doc, layer, x, y, w, h, t, label=None, cap=None, down=False):
    _bevel(doc, layer, x, y, w, h, t, up=not down)
    d = t if down else 0
    if label:
        _text(doc, layer, label, x + w / 2 + d, y + h / 2 + d, cap or min(h * 0.34, w * 0.12), w * 0.84, DARK)


def _glyph(doc, layer, kind, cx, cy, s):
    """The little title-bar button symbols: _ (minimise), box (maximise) and x (close)."""
    lw = s * 0.16
    if kind == "min":
        doc.add(layer, Shape(rect(cx - s * 0.32, cy + s * 0.18, s * 0.5, lw), fill=DARK))
    elif kind == "max":
        doc.add(layer, Shape(rect(cx - s * 0.34, cy - s * 0.3, s * 0.68, s * 0.6), stroke=DARK, width=lw * 0.7))
        doc.add(layer, Shape(rect(cx - s * 0.34, cy - s * 0.3, s * 0.68, lw), fill=DARK))
    else:
        for a, b in (((-1, -1), (1, 1)), ((1, -1), (-1, 1))):
            doc.add(layer, Shape(polygon([(cx + a[0] * s * 0.3, cy + a[1] * s * 0.28), (cx + b[0] * s * 0.3, cy + b[1] * s * 0.28)], closed=False),
                                 stroke=DARK, width=lw * 1.1))


def window(doc, layer, x, y, w, h, title, bar, t=None, shadow=False):
    """A window: bevelled grey frame, gradient title bar with its name and three buttons. -> the content box."""
    t = t or max(1.5, min(w, h) * 0.008)
    if shadow:
        doc.add(layer, Shape(rect(x + t * 5, y + t * 5, w, h), fill=mix(DARK, "#000000", 0.0)))
    _bevel(doc, layer, x, y, w, h, t)
    tb = max(t * 9, min(h * 0.1, w * 0.06, max(h, w) * 0.05 + t * 12))
    bx, by, bw = x + t * 3, y + t * 3, w - t * 6
    steps = 12                                          # a stepped gradient, as the old screens drew it
    for i in range(steps):
        doc.add(layer, Shape(rect(bx + bw * i / steps, by, bw / steps + 0.5, tb), fill=mix(bar[0], bar[1], i / (steps - 1))))
    _text(doc, layer, title, bx + bw * 0.3, by + tb / 2 + tb * 0.02, tb * 0.46, bw * 0.6, LIGHT, left=bx + tb * 0.35)
    s = tb * 0.74
    for k, kind in enumerate(("close", "max", "min")):
        cx = bx + bw - tb * 0.2 - s / 2 - k * (s + tb * 0.08) - (tb * 0.12 if k else 0)
        _bevel(doc, layer, cx - s / 2, by + (tb - s * 0.86) / 2, s, s * 0.86, t * 0.6)
        _glyph(doc, layer, kind, cx, by + tb / 2, s * 0.6)
    return (bx, by + tb + t * 2, bw, y + h - (by + tb + t * 2) - t * 3, t, tb)


def _warn(doc, layer, cx, cy, r, kind):
    if kind == "warn":
        doc.add(layer, Shape(polygon([(cx, cy - r), (cx + r * 1.05, cy + r * 0.85), (cx - r * 1.05, cy + r * 0.85)]), fill="#FFD400", stroke=DARK, width=r * 0.08))
        doc.add(layer, Shape(rect(cx - r * 0.08, cy - r * 0.45, r * 0.16, r * 0.75), fill=DARK))
        doc.add(layer, Shape(rect(cx - r * 0.08, cy + r * 0.45, r * 0.16, r * 0.16), fill=DARK))
    else:
        doc.add(layer, Shape(circle(cx, cy, r), fill="#1A5FD0" if kind == "info" else "#2E9E55", stroke=DARK, width=r * 0.08))
        _text(doc, layer, "i" if kind == "info" else "?", cx, cy + r * 0.05, r * 0.9, r * 1.2, LIGHT)


def dialog(doc, layer, x, y, w, h, bar, msg, rng):
    title, line, kind = msg
    cx_, cy_, cw, ch, t, tb = window(doc, layer, x, y, w, h, title, bar)
    r = min(ch * 0.2, cw * 0.09)
    _warn(doc, layer, cx_ + cw * 0.12, cy_ + ch * 0.32, r, kind)
    _text(doc, layer, line, cx_ + cw * 0.6, cy_ + ch * 0.32, min(ch * 0.1, cw * 0.05), cw * 0.66, DARK, left=cx_ + cw * 0.24)
    labels = ["OK"] if kind == "info" else rng.choice([["OK", "CANCEL"], ["YES", "NO"], ["OK"]])
    bw_, bh_ = cw * 0.24, ch * 0.2
    for i, lab in enumerate(labels):
        bx = cx_ + cw / 2 + (i - (len(labels) - 1) / 2) * (bw_ * 1.15) - bw_ / 2
        _button(doc, layer, bx, cy_ + ch * 0.66, bw_, bh_, t, lab)


def progress(doc, layer, x, y, w, h, bar, rng):
    cx_, cy_, cw, ch, t, tb = window(doc, layer, x, y, w, h, rng.choice(["LOADING...", "COPYING...", "INSTALL.EXE", "SAVING..."]), bar)
    _text(doc, layer, rng.choice(["Please wait...", "Loading your memories...", "Almost there..."]), cx_ + cw / 2, cy_ + ch * 0.24,
          min(ch * 0.085, cw * 0.032), cw * 0.84, DARK, left=cx_ + cw * 0.08)
    px, py, pw, ph = cx_ + cw * 0.08, cy_ + ch * 0.44, cw * 0.84, ch * 0.22
    _bevel(doc, layer, px, py, pw, ph, t, up=False, face=LIGHT)
    n = 18
    done = rng.randint(5, 15)
    from . import anim
    if anim.t() is not None:                          # it fills, waits a moment and begins again
        done = min(n, int(anim.t() / 0.86 * n + 0.5))
    for i in range(done):
        doc.add(layer, Shape(rect(px + t * 3 + i * (pw - t * 6) / n, py + t * 3, (pw - t * 6) / n * 0.82, ph - t * 6), fill=bar[0]))
    _button(doc, layer, cx_ + cw * 0.68, cy_ + ch * 0.74, cw * 0.24, ch * 0.2, t, "CANCEL")


def picture(doc, layer, x, y, w, h, bar, name, rng, plain=False):
    """An image window: a small dithered picture (or nothing), or, plain, an empty sunken area for your own photo."""
    cx_, cy_, cw, ch, t, tb = window(doc, layer, x, y, w, h, name, bar)
    _bevel(doc, layer, cx_ + t * 2, cy_ + t * 2, cw - t * 4, ch - t * 4, t, up=False, face="#FFFFFF")
    ix, iy, iw, ih = cx_ + t * 4, cy_ + t * 4, cw - t * 8, ch - t * 8
    if plain:
        return (ix, iy, iw, ih)
    kind = rng.choice(["gradient", "sphere", "sphere", "waves", "none"])
    if kind != "none":
        dither(doc, layer, ix, iy, iw, ih, kind, rng)
    return (ix, iy, iw, ih)


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
DITHER_PALS = [("#1B1B3A", "#6C63FF", "#F5F0FF"), ("#0E2A47", "#2E86AB", "#F6F5AE"), ("#2B0F3A", "#D7263D", "#FCE38A"),
               ("#101010", "#808080", "#FFFFFF"), ("#1F3B2D", "#4CAF6A", "#E8F5C8"), ("#3A1F0E", "#F46036", "#FFE8C2")]


def dither(doc, layer, x, y, w, h, kind, rng):
    """A small ordered-dither picture (4 x 4 Bayer), the way old screens faked shading with two or three colours:
    a gradient, a lit sphere or rolling bands. Each row's runs of one colour are drawn as one rectangle."""
    dark, mid, light = rng.choice(DITHER_PALS)
    cols = max(24, int(w / max(w, h) * 64))
    rows = max(16, int(h / max(w, h) * 64))
    pw, ph = w / cols, h / rows
    sx, sy, sr = rng.uniform(0.35, 0.65), rng.uniform(0.35, 0.6), rng.uniform(0.28, 0.38)
    ph_ = rng.uniform(0, math.tau)
    from . import anim
    go = math.tau * (anim.t() or 0.0) * anim.per_loop(3)
    if anim.t() is not None and kind == "sphere":             # the ball swings to and fro and bounces
        sx += (0.5 - sx + 0.18) * math.sin(go / anim.per_loop(3) * anim.per_loop(6))
        sy -= 0.16 * abs(math.sin(go))

    def tone(cx, cy):                                         # 0 = dark ... 1 = light, for a pixel's centre (0-1 coords)
        if kind == "gradient":
            return 1 - cy + (0.16 * math.sin(cx * 6 + go) if anim.t() is not None else 0)
        if kind == "waves":
            return 0.5 + 0.5 * math.sin(cy * 9 + go + math.sin(cx * 5 + ph_ + go) * 1.4)
        dx, dy = (cx - sx) * w / min(w, h), (cy - sy) * h / min(w, h)
        d = math.hypot(dx, dy) / sr
        if d > 1:                                           # a light ground behind, darker towards the bottom
            return 0.92 - 0.3 * cy
        nx, ny = dx / sr, dy / sr
        nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
        L = (-0.5, -0.6, 0.62)                              # light from the top left, towards the viewer
        lit = (nx * L[0] + ny * L[1] + nz * L[2]) / math.sqrt(sum(v * v for v in L))
        return max(0.0, min(1.0, 0.08 + 0.95 * max(0.0, lit)))

    import numpy as np
    from .retro_os2 import blit
    A = np.zeros((rows, cols), int)
    for r in range(rows):
        for c in range(cols):
            t = tone((c + 0.5) / cols, (r + 0.5) / rows) * 2          # two steps: dark->mid, mid->light
            th = (BAYER[r % 4][c % 4] + 0.5) / 16
            A[r, c] = (0 if t < th else 1) if t < 1 else (1 if t - 1 < th else 2)
    blit(doc, layer, A, x, y, (pw, ph), [dark, mid, light])


def notes(doc, layer, x, y, w, h, bar, name, rng):
    cx_, cy_, cw, ch, t, tb = window(doc, layer, x, y, w, h, name, bar)
    _bevel(doc, layer, cx_ + t * 2, cy_ + t * 2, cw - t * 4, ch - t * 4, t, up=False, face=LIGHT)
    lines = rng.sample(["Dear diary,", "Today was a good day.", "Don't forget to smile :)", "TODO: drink water", "Back up your files!",
                        "Call mom on Sunday", "Remember the password?", "It's not a bug, it's a feature."], 3)
    from . import fonts
    cap = min(ch * 0.08, cw * 0.035)                  # one size for every line: the longest must fit
    longest = max(fonts.measure("pixel", ln, cap, keep_case=True) for ln in lines)
    if longest > cw * 0.86:
        cap *= cw * 0.86 / longest
    from . import anim
    from .retro_os2 import _typed
    for i, ln in enumerate(lines):
        if anim.t() is not None:
            ln = _typed(ln, 0.04 + 0.28 * i, 0.26 + 0.28 * i) if anim.t() < 0.96 else ""
            if not ln:
                continue
        _text(doc, layer, ln, cx_ + cw / 2, cy_ + ch * (0.2 + 0.2 * i), cap, cw * 0.9, DARK, left=cx_ + cw * 0.07)


def folder_icon(doc, layer, cx, cy, s, col="#F2C94C"):
    doc.add(layer, Shape(polygon([(cx - s, cy - s * 0.55), (cx - s * 0.35, cy - s * 0.55), (cx - s * 0.2, cy - s * 0.75), (cx - s * 0.95, cy - s * 0.75)]),
                         fill=mix(col, DARK, 0.15), stroke=DARK, width=s * 0.06))
    doc.add(layer, Shape(rect(cx - s, cy - s * 0.6, s * 2, s * 1.3), fill=col, stroke=DARK, width=s * 0.06))


def file_icon(doc, layer, cx, cy, s, col="#FFFFFF"):
    f = s * 0.35
    doc.add(layer, Shape(polygon([(cx - s * 0.75, cy - s), (cx + s * 0.75 - f, cy - s), (cx + s * 0.75, cy - s + f), (cx + s * 0.75, cy + s), (cx - s * 0.75, cy + s)]),
                         fill=col, stroke=DARK, width=s * 0.06))
    for i in range(4):
        doc.add(layer, Shape(rect(cx - s * 0.5, cy - s * 0.35 + i * s * 0.3, s * (0.9 if i < 3 else 0.55), s * 0.08), fill=SHADOW))


def screen_icon(doc, layer, cx, cy, s, bar):
    _bevel(doc, layer, cx - s, cy - s * 0.85, s * 2, s * 1.45, s * 0.07)
    doc.add(layer, Shape(rect(cx - s * 0.78, cy - s * 0.65, s * 1.56, s * 1.0), fill=bar[0]))
    _bevel(doc, layer, cx - s * 0.6, cy + s * 0.65, s * 1.2, s * 0.3, s * 0.06)


def bin_icon(doc, layer, cx, cy, s):
    doc.add(layer, Shape(polygon([(cx - s * 0.7, cy - s * 0.6), (cx + s * 0.7, cy - s * 0.6), (cx + s * 0.55, cy + s), (cx - s * 0.55, cy + s)]),
                         fill="#DADADA", stroke=DARK, width=s * 0.06))
    doc.add(layer, Shape(rect(cx - s * 0.85, cy - s * 0.8, s * 1.7, s * 0.2), fill=GREY, stroke=DARK, width=s * 0.06))
    for k in (-0.3, 0, 0.3):
        doc.add(layer, Shape(polygon([(cx + k * s, cy - s * 0.4), (cx + k * s * 0.85, cy + s * 0.8)], closed=False), stroke=SHADOW, width=s * 0.07))


def cursor(doc, layer, x, y, s, wander=True):
    """The old arrow, made of squares. In a video it wanders about its place."""
    from . import anim
    from .retro_os2 import pixel_arrow
    if anim.t() is not None and wander:
        a = math.tau * anim.t()
        x, y = x - s * 26 * math.sin(a), y - s * 16 * math.sin(2 * a)
    pixel_arrow(doc, layer, x, y, s)


def desktop_icon(doc, layer, kind, cx, cy, s, label, bar, label_col):
    if kind == "folder":
        folder_icon(doc, layer, cx, cy, s)
    elif kind == "file":
        file_icon(doc, layer, cx, cy, s)
    elif kind == "screen":
        screen_icon(doc, layer, cx, cy, s, bar)
    else:
        bin_icon(doc, layer, cx, cy, s)
    _text(doc, layer, label, cx, cy + s * 1.6, s * 0.4, s * 3.6, label_col)


def _ground(rng):
    name = rng.choice(list(GROUNDS))
    return name, GROUNDS[name]


def _tags(extra):
    return ["retro computer", "90s interface", "old computer", "window", "pop up", "error message", "dialog box", "desktop",
            "user interface", "nostalgia", "vintage", "pixel", "software", "file", "folder", "cursor"] + extra


def os_desktop(rng, W, H, pal):
    gname, bg = _ground(rng)
    bar = rng.choice(BARS)
    doc = Doc(W, H, bg)
    for n in ("Icons", "Window 1", "Window 2", "Window 3", "Window 4", "Window 5", "Cursor"):
        doc.layer(n)
    m = min(W, H)
    lab = "#FFFFFF" if gname not in ("cream", "dusty pink") else DARK
    icons = [("screen", "MY PC"), ("folder", "PHOTOS"), ("file", rng.choice(FILES)), ("bin", "TRASH"), ("folder", "WORK")]
    for i, (kind, label) in enumerate(icons[:rng.randint(3, 5)]):
        desktop_icon(doc, "Icons", kind, m * 0.07, m * (0.1 + i * 0.18), m * 0.035, label, bar, lab)
    makers = [lambda L, x, y, w, h: picture(doc, L, x, y, w, h, bar, rng.choice(["IMAGE.PNG", "PHOTO.JPG", "UNTITLED.BMP"]), rng),
              lambda L, x, y, w, h: dialog(doc, L, x, y, w, h * 0.62, bar, rng.choice(MESSAGES), rng),
              lambda L, x, y, w, h: progress(doc, L, x, y, w, h * 0.55, bar, rng),
              lambda L, x, y, w, h: notes(doc, L, x, y, w, h * 0.8, bar, rng.choice(["NOTES.TXT", "DIARY.DOC", "TODO.TXT"]), rng),
              lambda L, x, y, w, h: dialog(doc, L, x, y, w, h * 0.62, bar, rng.choice(MESSAGES), rng)]
    rng.shuffle(makers)
    n = 4
    x0 = m * 0.17
    cw_, ch_ = (W - x0 - m * 0.03) / 2, (H - m * 0.06) / 2
    for i in range(n):
        w = cw_ * rng.uniform(0.92, 1.08)
        h = min(w * 0.62, ch_ * 1.05)
        x = x0 + (i % 2) * cw_ + rng.uniform(-0.05, 0.02) * cw_
        y = m * 0.04 + (i // 2) * ch_ + rng.uniform(0.0, 0.12) * ch_
        makers[i](f"Window {i + 1}", x, y, w, h)
    cursor(doc, "Cursor", W * rng.uniform(0.35, 0.8), H * rng.uniform(0.4, 0.8), m * 0.004)
    info = _info("os_desktop", "Retro Computer Desktop", ["retro desktop", "computer windows", "error pop-up"], _tags(["collage"]),
                 [bg, bar[0], GREY], bg, "Retro 90s Computer Desktop With Old Interface Windows, Error Pop-Ups, Loading Bar And Icons",
                 ["Retro 90s Computer Desktop With Error Pop-Ups And Old Interface Windows", "Retro Computer Desktop With Old Interface Windows", "Retro Computer Desktop"], "A retro 90s computer desktop with grey windows and pop-ups.",
                 kind="background", key="background")
    return doc, info


def os_frame(rng, W, H, pal):
    """One big window filling the picture, its inside left plain: a frame for a photo, a quote or a title."""
    gname, bg = _ground(rng)
    bar = rng.choice(BARS)
    doc = Doc(W, H, bg)
    for n in ("Window", "Extras", "Cursor"):
        doc.layer(n)
    m = min(W, H)
    w, h = W * 0.78, H * 0.74
    x, y = (W - w) / 2, (H - h) / 2
    if rng.random() < 0.5:                               # a second, smaller dialog peeking from behind
        dialog(doc, "Extras", x + w * 0.62, y - h * 0.08, w * 0.42, h * 0.38, bar, rng.choice(MESSAGES), rng)
    picture(doc, "Window", x, y, w, h, bar, rng.choice(["IMAGE.PNG", "PHOTO.JPG", "README.DOC", "UNTITLED.BMP", "PORTRAIT.PNG"]), rng, plain=True)
    cursor(doc, "Cursor", x + w * rng.uniform(0.6, 0.85), y + h * rng.uniform(0.6, 0.85), m * 0.005)
    info = _info("os_frame", "Retro Computer Window Frame", ["window frame", "copy space", "retro interface"], _tags(["frame", "copy space", "mockup"]),
                 [bg, bar[0], GREY], bg, "Retro 90s Computer Window Frame With Empty Copy Space For Photo Or Text",
                 ["Retro 90s Computer Window Frame With Empty Copy Space", "Retro Computer Window Frame Mockup", "Retro Window Frame"], "A big retro computer window with blank space for your photo or text.",
                 kind="background", key="background")
    return doc, info


def os_kit(rng, W, H, pal):
    """A sheet of parts: two windows, a dialog, a progress bar, buttons, desktop icons and a cursor, on a light ground."""
    bar = rng.choice(BARS)
    bg = rng.choice(["#FFFFFF", "#EFE7D6", "#E6F2F2"])
    doc = Doc(W, H, bg)
    for n in ("Windows", "Dialogs", "Buttons", "Icons", "Cursors"):
        doc.layer(n)
    m = min(W, H)
    picture(doc, "Windows", W * 0.04, H * 0.05, W * 0.4, H * 0.44, bar, rng.choice(["IMAGE.PNG", "PHOTO.JPG"]), rng)
    notes(doc, "Windows", W * 0.04, H * 0.54, W * 0.4, H * 0.4, bar, rng.choice(["NOTES.TXT", "DIARY.DOC"]), rng)
    dialog(doc, "Dialogs", W * 0.48, H * 0.05, W * 0.48, H * 0.26, bar, rng.choice(MESSAGES), rng)
    progress(doc, "Dialogs", W * 0.48, H * 0.35, W * 0.48, H * 0.22, bar, rng)
    t = m * 0.004
    from .retro_os2 import tour                       # one pointer; in a video it goes round and presses the buttons
    rest = (W * 0.91, H * 0.77)
    at, k = tour([rest] + [(W * (0.48 + 0.12 * i + 0.065), H * 0.663) for i in (1, 3, 0, 2)])
    press = None if not k else (1, 3, 0, 2)[k - 1]
    for i, lab in enumerate(["OK", "CANCEL", "YES", "NO"]):
        _button(doc, "Buttons", W * (0.48 + 0.12 * i), H * 0.62, W * 0.105, H * 0.07, t, lab, down=i == press)
    kinds = [("folder", "FOLDER"), ("file", rng.choice(FILES)), ("screen", "MY PC"), ("bin", "TRASH")]
    for i, (kind, label) in enumerate(kinds):
        desktop_icon(doc, "Icons", kind, W * (0.52 + 0.095 * i), H * 0.8, m * 0.035, label, bar, DARK)
    cursor(doc, "Cursors", *at, m * 0.0052, wander=False)
    info = _info("os_kit", "Retro Computer Interface Kit", ["retro ui kit", "windows", "buttons"], _tags(["ui kit", "set", "elements"]),
                 [bg, bar[0], GREY], bg, "Retro 90s Computer Interface Kit With Windows, Dialog Boxes, Buttons, Icons And Pixel Cursor",
                 ["Retro 90s Computer Interface Kit With Windows, Dialog Boxes And Icons", "Retro Computer Interface Elements Set", "Retro UI Kit"], "A set of retro computer interface elements.",
                 kind="ornament", key="object")
    return doc, info


STYLES = {"os_desktop": "Retro grey computer desktop (90s windows)", "os_frame": "Retro computer window frame (copy space)",
          "os_kit": "Retro computer interface kit"}
GENERATORS = {"os_desktop": os_desktop, "os_frame": os_frame, "os_kit": os_kit}
