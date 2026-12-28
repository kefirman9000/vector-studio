"""More of the old computer look (own designs, no real system's logo or name), in eight colour schemes:
  os_windows - a page packed with small programs: pictures, notes, a player, a calculator, a paint box, chat, a game, a terminal, a cat...
In a video all of it is alive: bars fill, words are typed, pictures move and the pointer goes round and clicks."""
import math

import numpy as np

from . import wordbank as _wb
from . import anim
from .core import Doc, Shape, circle, luminance, mix, polygon, rect
from .retro_os import _tags, _text
from .trends2 import _info

TAU = math.tau
#          face, light edge, dark edge, line and text, fields, title bars, title text, how the bar is filled, pages
SKINS = {
    "classic": ("#C0C0C0", "#FFFFFF", "#808080", "#0A0A0A", "#FFFFFF", [("#000080", "#1084D0"), ("#5A1E6B", "#B04FC8"), ("#1E5631", "#4CAF6A"), ("#7A1F1F", "#D24A4A"), ("#0A0A70", "#C0107A"), ("#B8140A", "#FF9A14"), ("#3A0A6A", "#F0508A")], "#FFFFFF", "steps", ["#FFFFFF", "#EFE7D6", "#008080", "#E6F2F2"]),
    "bubblegum": ("#F9D3E6", "#FFFFFF", "#D58FB8", "#5A2A55", "#FFF8FC", [("#B86AE8", "#FF8AC8"), ("#FF5FA8", "#FFB08A")], "#FFFFFF", "steps", ["#CFE8FF", "#FFE9F3", "#FFF6D8", "#D9CCFF"]),
    "mint": ("#D2EDE0", "#FFFFFF", "#8DBBA6", "#1F4A3C", "#FBFFFC", [("#2E9E7A", "#8AE0B8"), ("#1F7A8C", "#7FD0D8")], "#FFFFFF", "steps", ["#FFF6E0", "#FFFFFF", "#F6C9B8", "#2E6A5A"]),
    "one bit": ("#FFFFFF", "#FFFFFF", "#FFFFFF", "#111111", "#FFFFFF", [("#111111", "#111111")], "#111111", "stripes", ["#FFFFFF", "#E8E4DA", "#FFD23A", "#FF9AC4"]),
    "night": ("#2E2658", "#6A5CB8", "#17122F", "#F2ECFF", "#140F2C", [("#FF3FA4", "#6A5BFF"), ("#00C2D8", "#6A5BFF")], "#FFFFFF", "steps", ["#1A1436", "#0E0B22", "#3A2A7A"]),
    "amber": ("#1C1306", "#FFB000", "#7A5400", "#FFB000", "#0C0802", [("#FFB000", "#FFB000")], "#1C1306", "flat", ["#120C04", "#241806"]),
    "butter": ("#F6E6B6", "#FFFDF0", "#C8A860", "#4A3410", "#FFFCF0", [("#E8743A", "#FFC24A"), ("#3E7A5A", "#A8C85A")], "#FFFFFF", "steps", ["#E8F0E4", "#FFFFFF", "#F0A08A", "#3E6A7A"]),
    "sky": ("#D8E6F7", "#FFFFFF", "#8FA9CC", "#1E3358", "#FFFFFF", [("#2A5FD0", "#7AB8FF"), ("#4A3FC0", "#B08AFF")], "#FFFFFF", "steps", ["#FFFFFF", "#FFE9B8", "#A8D0F8", "#F2F2F8"])}
NAMES = {"classic": "Gray", "bubblegum": "Pink Pastel", "mint": "Mint Green", "one bit": "Black And White", "night": "Neon Purple", "amber": "Amber Terminal", "butter": "Warm Yellow", "sky": "Sky Blue"}


def _shades(a, b, wide, m):
    """How many steps a run from a to b needs so that none of them shows: two shades each, which no eye can tell apart,
    and none thinner than a pixel."""
    far = max(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))
    return max(2, min(far // 2 + 1, 90, int(wide / (m * 0.0028))))


SPRITES = {
    "heart": (["..ooo...ooo..", ".orrro.orrro.", "orwrrrorrrrro", "orwrrrrrrrrro", "orrrrrrrrrrro", ".orrrrrrrrro.", "..orrrrrrro..", "...orrrrro...", "....orrro....", ".....oro.....", "......o......"], {"r": "#F0405E", "w": "#FFFFFF"}),
    "folder": (["..............", ".oooooo.......", ".oyyyyyo......", ".oyyyyyooooooo", ".oyyyyyyyyyyyo", ".owwwwwwwwwwwo", ".oyyyyyyyyyyyo", ".oyyyyyyyyyyyo", ".oyyyyyyyyyyyo", ".oyyyyyyyyyyyo", ".ooooooooooooo"], {"y": "#FFC84A", "w": "#FFE9A8"}),
    "disk": (["ooooooooooooo.", "obbowwwwwobbbo", "obbowwwobobbbo", "obbowwwobobbbo", "obbowwwwwobbbo", "obbooooooobbbo", "obbbbbbbbbbbbo", "obooooooooobbo", "obowwwwwwwobbo", "obowssssswobbo", "obowwwwwwwobbo", "obowssssswobbo", "oooooooooooooo"], {"b": "#4A78E0", "w": "#FFFFFF", "s": "#B0B8C8"}),
    "mail": (["oooooooooooooo", "owoowwwwwwoowo", "owwwoowwoowwwo", "owwwwwoowwwwwo", "owwwowwwwowwwo", "owwowwwwwwowwo", "owowwwwwwwwowo", "oooooooooooooo"], {"w": "#FFFFFF"}),
    "ghost": (["....ooooo....", "..oowwwwwoo..", ".owwwwwwwwwo.", ".owwowwwowwo.", "owwwowwwowwwo", "owwwwwwwwwwwo", "owpwwoowwwpwo", "owwwwwwwwwwwo", "owwwwwwwwwwwo", "owwwwwwwwwwwo", "owowwwowwwowo", "oo.ooo.ooo.oo"], {"w": "#FFFFFF", "p": "#FFB0C8"}),
    "cup": (["....o..o.....", "...o..o......", "....o..o.....", ".............", "ooooooooooo..", "obbbbbbbbbooo", "owwwwwwwwwo.o", "owwwwwwwwwo.o", "owwwwwwwwwooo", "owwwwwwwwwo..", ".owwwwwwwo...", "..ooooooo...."], {"w": "#FF8A5A", "b": "#6A3A22"}),
    "star": (["......o......", ".....oyo.....", ".....oyo.....", "oooooyyyooooo", "oyywyyyyyyyyo", ".oywyyyyyyyo.", "..oyyyyyyyo..", "..oyyyyyyyo..", ".oyyyyoyyyyo.", ".oyyoo.ooyyo.", ".ooo.....ooo."], {"y": "#FFD23A", "w": "#FFFFFF"}),
    "bin": (["....oooo....", ".oooooooooo.", ".ossssssssso"[:12], ".oooooooooo.", "..ogsgsgso..", "..ogsgsgso..", "..ogsgsgso..", "..ogsgsgso..", "..ogsgsgso..", "..ogsgsgso..", "..oooooooo.."], {"s": "#DDE2EA", "g": "#98A2B4"}),
    "disc": (["....ooooo....", "..oosswppoo..", ".osssswpppbo.", ".ossssspppbo.", "ossssooobbbbo", "ossssowobbbbo", "oggggooosssso", ".ogggyssssso.", ".ogyyywsssso.", "..ooyywssoo..", "....ooooo...."], {"s": "#DCE4F0", "w": "#FFFFFF", "p": "#FF9AD0", "b": "#8AC8FF", "g": "#A0E8B8", "y": "#FFE48A"}),
    "bomb": ([".........y.y.", "........o.y..", ".......o.y.y.", ".....ooo.....", "...ooggoo....", "..ogwgggggo..", ".ogwwgggggGo.", ".ogwggggggGo.", ".ogggggggGGo.", ".oggggggGGGo.", "..oggGGGGGo..", "...ooooooo..."], {"g": "#5A6078", "G": "#3A3E54", "w": "#C8D0E8", "y": "#FFB02E"})}
CAT = {0: ["..oo....oo.....", "..omo..omo.....", "..ommoommo.....", "..ommmmmmo.....", ".ommkmmkmmo....", ".ommmmmmmmo....", ".omwmppmwmo..oo", ".ommwwwwmmo.omo", "..ommmmmmo..omo", "..ommmmmmmo.omo", ".ommmmmmmmmoomo", ".ommwwwmmmmmmo.", ".omwwwwwmmmmo..", ".omwwwwwmmmo...", "..oooooooooo..."],
       1: ["..oo....oo.....", "..omo..omo.....", "..ommoommo.....", "..ommmmmmo.....", ".ommmmmmmmo....", ".omoommoomo....", ".omwmppmwmo....", ".ommwwwwmmo...o", "..ommmmmmo...om", "..ommmmmmmo.omo", ".ommmmmmmmmoomo", ".ommwwwmmmmmmo.", ".omwwwwwmmmmo..", ".omwwwwwmmmo...", "..oooooooooo..."]}
LINES = ["Dear diary,", "Today was a good day.", "Buy milk, eggs, stars", "Drink more water", "Back up your files!", "Call mom on Sunday", "It's a feature.", "Be nice to robots", "Take the long way home", "Water the plants", "Learn to juggle", "Ask for a raise", "Nap at 3 pm", "Start again tomorrow", "Find the other sock", "Finish what I", "Do nothing, slowly", "Text back. Really.", "Name the cloud", "Learn one new word", "Stop making lists", "Ideas: see above", "Forgive the printer", "Dance in the kitchen", "Password: not telling", "Today: survive. Done."]
LINES = _wb.later(LINES, ["Go outside first.", "Fix the squeaky door", "Call the plumber. Again.", "Bake something round", "Learn the ukulele", "Try the blue one", "Return library book", "Smile at the mailman", "Feed the sourdough", "Remember the umbrella", "Eat lunch at lunch", "Clean one drawer", "Send that postcard",
                          "Sleep before midnight", "Write it down", "Forget it anyway", "Ask about the soup", "Draw a better cat", "Wave at the moon", "Close some tabs", "Plan a picnic", "Buy real socks"],
                 ["skill issue tbh", "send noodles", "no thoughts, just vibes", "one brain cell left", "it is what it is", "this is my villain era", "do not perceive me", "have you tried sleep?", "who ate my cheese", "raccoon hours are open", "the goose is angry", "buy more beans",
                  "return the haunted toaster", "find left sock", "pay wizard taxes", "practice kazoo solo", "vibe check at noon", "delete this later", "per my last email...", "brain.exe is napping", "certified nap champion", "trust me bro", "big if true", "side quest: get milk",
                  "do not feed the goblin", "frog of the week: Gary", "little treat o'clock", "soup is a personality"])
SAY = [("ERROR", "Something went wrong.", "stop", ["OK", "NOT OK"]), ("WARNING", "Are you sure you want to quit?", "warn", ["YES", "NO"]), ("ALERT", "Low battery. Take a break.", "warn", ["OK", "LATER"]), ("MESSAGE", "You have 1 new message.", "info", ["READ", "IGNORE"]),
       ("HEART.EXE", "Your heart ran into a problem.", "stop", ["RETRY", "GIVE UP"]), ("SYSTEM", "Nothing is wrong. Probably.", "info", ["OK"]), ("ERROR", "Monday could not be found.", "stop", ["GOOD"]), ("WARNING", "Please insert coffee.", "warn", ["OK", "MORE"]),
       ("REMINDER", "You are doing great.", "info", ["THANKS"]), ("ERROR", "Too many tabs are open.", "stop", ["CLOSE", "OPEN MORE"]), ("HELP", "Are you still there?", "ask", ["YES", "MAYBE"]), ("UPDATE", "New feelings are available.", "info", ["INSTALL", "LATER"])]
# title, message, sign (stop, warn, info, ask), buttons
SAY += [
    # the computer has had enough
    ("ERROR 404", "Motivation not found.", "stop", ["RETRY", "NAP"]), ("ERROR", "Task failed successfully.", "stop", ["OK", "NICE"]), ("FATAL ERROR", "It was working yesterday.", "stop", ["CRY", "RESTART"]), ("ERROR", "Error while showing error.", "stop", ["OK"]),
    ("ERROR 418", "I refuse to make coffee.", "stop", ["FINE", "PLEASE"]), ("SYSTEM", "The computer needs a minute.", "info", ["TAKE TWO"]), ("ERROR", "Unknown error. Sounds bad.", "stop", ["PANIC", "SHRUG"]), ("WARNING", "Do not press OK.", "warn", ["OK"]),
    ("CRASH.EXE", "Crash completed.", "stop", ["GREAT", "AGAIN"]), ("ERROR", "No keyboard. Press any key.", "stop", ["ANY KEY"]), ("NOT RESPONDING", "Neither am I.", "warn", ["WAIT", "SAME"]), ("ERROR 500", "It is not you. It is me.", "stop", ["OK", "I KNEW IT"]),
    ("SYSTEM", "Everything is under control.", "warn", ["REALLY?", "OK"]), ("ERROR", "This window should not exist.", "stop", ["HIDE", "STAY"]), ("MEMORY", "Out of memory. Out of what?", "warn", ["HUH", "OK"]), ("ERROR", "Bad command. Good try.", "stop", ["THANKS"]),
    ("BUG REPORT", "It is not a bug. It is a feature.", "info", ["SURE", "OK"]), ("ERROR", "Reality failed to load.", "stop", ["RELOAD", "LEAVE"]), ("WARNING", "Smoke may be normal.", "warn", ["OK", "RUN"]), ("SHUTDOWN", "It is not safe to turn off yet.", "warn", ["WHY", "OK"]),
    # life
    ("ERROR", "Weekend ended unexpectedly.", "stop", ["UNDO", "NO"]), ("WARNING", "Adulthood cannot be undone.", "warn", ["OK", "HELP"]), ("LOW BATTERY", "Please plug yourself in.", "warn", ["NAP", "SNACK"]), ("ERROR", "Sleep mode is not available.", "stop", ["WHY", "COFFEE"]),
    ("STORAGE", "Brain is full. Delete songs?", "ask", ["NEVER", "SOME"]), ("REMINDER", "Drink some water.", "info", ["DONE", "LATER"]), ("CALENDAR", "Today was cancelled.", "info", ["YAY", "OK"]), ("ERROR", "Plans not found.", "stop", ["PERFECT"]),
    ("SOCIAL.EXE", "Small talk has stopped working.", "stop", ["LEAVE", "NOD"]), ("ALARM", "Five more minutes?", "ask", ["YES", "TEN"]), ("BUDGET.TXT", "This number cannot be right.", "warn", ["IT IS", "CLOSE"]), ("WARNING", "Overthinking in progress.", "warn", ["STOP", "THINK"]),
    ("DIET.EXE", "Closed by cookie.", "stop", ["OK", "MORE"]), ("INBOX", "You have 9,999 unread emails.", "info", ["DELETE", "CRY"]), ("MEETING", "This could have been an email.", "info", ["AGREE", "LEAVE"]), ("ERROR", "Deadline not found. Keep going.", "stop", ["OK", "OH NO"]),
    # feelings
    ("UPDATE", "Installing a better mood.", "info", ["YES", "FASTER"]), ("HEART.EXE", "Not enough space for one more crush.", "warn", ["DELETE", "KEEP"]), ("LOVE.EXE", "Connection lost. Try again?", "ask", ["RETRY", "MOVE ON"]), ("FEELINGS", "Too many feelings at once.", "warn", ["CLOSE", "FEEL"]),
    ("MESSAGE", "They are typing...", "info", ["WAIT", "HIDE"]), ("MOOD.EXE", "Mood changed without permission.", "warn", ["ALLOW", "DENY"]), ("BACKUP", "Save this moment?", "ask", ["YES", "ALWAYS"]), ("ERROR", "Cannot unsee that.", "stop", ["OK", "SIGH"]),
    # kind words
    ("GOOD NEWS", "You made it to today.", "info", ["YES", "NICE"]), ("REMINDER", "Slow progress is progress.", "info", ["OK", "THANKS"]), ("NOTICE", "You are allowed to rest.", "info", ["REST", "LATER"]), ("TIP", "Turn yourself off and on again.", "info", ["OK", "TRY"]),
    ("TIP OF THE DAY", "Nobody has read the manual.", "info", ["NEXT", "SAME"]), ("SYSTEM", "Stay weird.", "info", ["ALWAYS", "OK"]), ("QUOTE.TXT", "Be the glitch.", "info", ["SAVE", "BE IT"]), ("QUOTE.TXT", "Every ending is a restart.", "info", ["SAVE", "RESTART"]),
    ("QUOTE.TXT", "Do it for the plot.", "info", ["DO IT", "OK"]), ("QUOTE.TXT", "The future is loading.", "info", ["WAIT", "SKIP"]), ("QUOTE.TXT", "Nothing lasts. Save often.", "info", ["SAVE"]), ("QUOTE.TXT", "Log off. Look up.", "info", ["OK", "LATER"]),
    # strange
    ("???", "Who opened this window?", "ask", ["ME", "NOT ME"]), ("ALERT", "Someone is at the back door.", "warn", ["LOOK", "HIDE"]), ("HELLO", "I can see you clicking.", "info", ["WAVE", "CLOSE"]), ("VOID.EXE", "The void is calling. Answer?", "ask", ["YES", "MUTE"]),
    ("SIGNAL", "Message received from nowhere.", "info", ["READ", "RUN"]), ("SIMULATION", "Your free trial ends today.", "warn", ["EXTEND", "WHAT"]), ("TIME.EXE", "Yesterday could not be restored.", "stop", ["OK", "SIGH"]), ("GHOST.EXE", "Boo.", "info", ["AAAH", "HI"]),
    ("SYSTEM", "Take me to your administrator.", "ask", ["OK", "WHO"]), ("RADAR", "Unidentified object in your inbox.", "warn", ["OPEN", "RUN"]), ("DREAM.EXE", "Dream was closed too early.", "stop", ["RESUME", "OK"]), ("PORTAL", "Door opened. Please walk in.", "ask", ["ENTER", "NOPE"]),
    # old times
    ("DIAL UP", "Someone picked up the phone.", "stop", ["REDIAL", "YELL"]), ("PRINTER", "Out of cyan. Cannot print black.", "warn", ["WHY", "KICK"]), ("DISK ERROR", "Insert disk 2 of 47.", "ask", ["OK", "LOST IT"]), ("DOWNLOAD", "Only 3 days left.", "info", ["WAIT", "WAIT"]),
    ("CHAIN LETTER", "Send this to 10 friends.", "warn", ["SEND", "RISK IT"]), ("WINNER", "You are visitor number 1.", "info", ["WOW", "CLAIM"]), ("SAVE", "Did you blow on it first?", "ask", ["YES", "TWICE"]), ("AWAY", "Be right back. Since 1999.", "info", ["OK", "MISS U"]),
]
PICS = {"waves": 3, "ball": 2, "sunset": 3, "heart": 2, "smile": 2, "eye": 2, "planet": 2, "tunnel": 2, "hills": 2}
INKS = [("#1B1B3A", "#6C63FF", "#F5F0FF"), ("#0E2A47", "#2E86AB", "#F6F5AE"), ("#2B0F3A", "#D7263D", "#FCE38A"), ("#101010", "#808080", "#FFFFFF"), ("#1F3B2D", "#4CAF6A", "#E8F5C8"), ("#3A1F0E", "#F46036", "#FFE8C2"), ("#2A1A6A", "#FF5FA8", "#FFE0A8"), ("#0B3A4A", "#22B8B0", "#FFF0D0")]
B8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64.0 + 1 / 128


def blit(doc, layer, A, x, y, px, cols):
    """Little squares in a few colours: one shape a colour, no lines between them. A: numbers of colours, -1 is nothing."""
    from .overprint import SC, _to_path, _union
    h, w = A.shape
    px, py = px if isinstance(px, tuple) else (px, px)
    s = lambda q: int(round(q * SC))
    n = np.bincount(A[A >= 0].ravel(), minlength=len(cols))
    order = [k for k in np.argsort(-n) if n[k]]
    if (A >= 0).all() and order:                                              # the ground first, the others on top of it
        doc.add(layer, Shape(rect(x, y, w * px, h * py), fill=cols[order[0]]))
        order = order[1:]
    for k in order:
        m, B = A == k, []
        for j in np.where(m.any(1))[0]:
            d = np.diff(np.concatenate(([0], m[j].astype(np.int8), [0])))
            for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
                xa, xb, ya, yb = s(x + a * px) - 1, s(x + b * px) + 1, s(y + j * py) - 1, s(y + (j + 1) * py) + 1
                B.append([(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
        doc.add(layer, Shape(_to_path(_union(B)), fill=cols[k], evenodd=True))


def tones(kind, w, h, seed):
    """A little picture as light and dark, w x h: it moves in a video."""
    t = anim.t()
    T = 0.0 if t is None else t
    j, i = np.mgrid[0:h, 0:w]
    m = min(w, h)
    X, Y = (i + 0.5 - w / 2) / (m / 2), (j + 0.5 - h / 2) / (m / 2)
    u, v = (i + 0.5) / w, (j + 0.5) / h
    go = lambda s, p=0.0: math.sin(TAU * (T * anim.per_loop(s) + p))
    ph = TAU * T * anim.per_loop(3)
    if kind == "waves":
        return 0.5 + 0.5 * np.sin(v * 9 + np.sin(u * 5 + seed + ph) * 1.4 + (ph if t is not None else 0))
    if kind in ("ball", "planet"):
        r = 0.62 if kind == "ball" else 0.5
        bx, by = (0.0, 0.0) if t is None else (0.5 * go(6), 0.36 - 0.72 * abs(go(3)) if kind == "ball" else 0.0)
        bx = bx * (w / m - 0.6 if kind == "ball" else 0)
        x, y = (X - bx) / r, (Y - by) / r
        d = x * x + y * y
        z = np.sqrt(np.clip(1 - d, 0, 1))
        L = np.clip(-0.5 * x - 0.6 * y + 0.62 * z, 0, 1)
        g = 0.93 - 0.35 * v if kind == "ball" else 0.12 + 0.1 * ((i * 7 + j * 13 + (i * j) % 11) % 47 == 0) * 8
        if kind == "planet":
            L = L * (0.75 + 0.25 * np.sin(7 * y + 2 * np.sin(3 * x + ph)))
        out = np.where(d < 1, 0.05 + 0.95 * L, g)
        if kind == "planet":                                                  # its ring, in front below and behind above
            a = 0.35
            p, q = X * math.cos(a) + Y * math.sin(a), (-X * math.sin(a) + Y * math.cos(a)) / 0.26
            R = np.hypot(p, q)
            ring = (R > 0.74) & (R < 0.98) & ~((d < 1) & (q < 0))
            out = np.where(ring, 0.62 + 0.3 * np.sin(R * 40 + 0 * ph), out)
        return out
    if kind == "sunset":
        y0 = 0.6
        R = np.hypot(X, Y - 0.05) / 0.62
        sun = (R < 1) & (v < y0) & ~((v > 0.3) & (((v - 0.3) * 26 + (T * anim.per_loop(2) if t is not None else 0)) % 1 < 0.35 * (v - 0.2) * 3))
        sea = 0.18 + 0.75 * (np.abs(X) < 0.5 - 0.25 * np.sin(v * 60 + ph) * 1) * (0.5 + 0.5 * np.sin(v * 95 - ph * 1))
        return np.where(v >= y0, np.where(np.abs(X) < 0.75, sea, 0.2 + 0.12 * np.sin(v * 70 + ph)), np.where(sun, 1.0, 0.16 + 0.75 * (v / y0) ** 2))
    if kind == "heart":
        k = 1.0 if t is None else 1 + 0.09 * max(0, go(1.1)) ** 2
        x, y = X / k / 0.74, -(Y - 0.05) / k / 0.74
        f = (x * x + y * y - 0.62) ** 3 - x * x * y ** 3 * 1.1
        z = np.clip(-f * 5, 0, 1) ** 0.4
        return np.where(f < 0, np.clip(0.5 + 0.1 * z - 0.25 * x + 0.3 * y, 0.05, 1) * 0.62, 0.95 - 0.28 * np.hypot(X, Y) / 1.6)
    if kind == "smile":
        r = np.hypot(X, Y)
        shut = t is not None and (T * anim.per_loop(3)) % 1 > 0.88
        eye = lambda s: np.hypot((X - s * 0.27) / 0.1, (Y + 0.2) / (0.19 if not shut else 0.035)) < 1
        a = np.arctan(Y - 0.02, X)
        mouth = (np.abs(np.hypot(X, Y - 0.02) - 0.48) < 0.055) & (a > 0.35) & (a < math.pi - 0.35)
        return np.where(eye(1) | eye(-1) | mouth, 0.0, np.where(r < 0.82, np.clip(0.86 - 0.35 * (X * 0.5 + Y * 0.6), 0, 1), np.where(r < 0.9, 0.0, 0.42 + 0.2 * v)))
    if kind == "eye":
        lx, ly = (0.0, 0.0) if t is None else (0.2 * go(5), 0.07 * go(2.5, 0.2))
        lid = 0.62 * (1 if t is None or (T * anim.per_loop(4)) % 1 < 0.93 else 0.12)
        inside = np.abs(Y) < lid * (1 - (X / 1.15) ** 2)
        d = np.hypot(X - lx, Y - ly)
        ir = np.where(d < 0.18, 0.0, 0.35 + 0.25 * np.sin(np.arctan(Y - ly, X - lx) * 14))
        ir = np.where(np.hypot(X - lx + 0.13, Y - ly + 0.15) < 0.09, 1.0, ir)
        out = np.where(inside, np.where(d < 0.42, ir, 0.96 - 0.3 * np.abs(X)), 0.4 + 0.22 * np.abs(Y))
        edge = np.abs(np.abs(Y) - lid * (1 - (X / 1.15) ** 2)) < 0.045
        return np.where(edge & (np.abs(X) < 1.15), 0.0, out)
    if kind == "tunnel":
        a = 0.25 + (0.0 if t is None else 0.5 * go(8))
        x, y = X * math.cos(a) - Y * math.sin(a), X * math.sin(a) + Y * math.cos(a)
        r = np.maximum(np.abs(x), np.abs(y)) + 1e-3
        return np.where((np.log(r) * 3.2 - (T * anim.per_loop(1.6) if t is not None else 0)) % 1 < 0.5, 0.92, 0.1) * np.clip(r * 1.6, 0.25, 1)
    s = 0.0 if t is None else T                                               # hills that pass by
    out = 0.95 - 0.35 * v
    out = np.where(np.hypot(X - 0.55, Y + 0.45) < 0.22, 1.0, out)
    for q, (base, amp, f, tone, sp) in enumerate(((0.5, 0.1, 1, 0.62, 1), (0.66, 0.09, 2, 0.4, 1), (0.82, 0.07, 1, 0.12, 2))):
        line = base + amp * np.sin(TAU * (f * u + s * sp) + seed + q * 2) + amp * 0.4 * np.sin(TAU * (f * 2 * u + s * sp * 2) + q)
        out = np.where(v > line, tone + 0.18 * (v - line) * (1 if q < 2 else 0), out)
    return out


class Desk:
    """A page to put windows on."""

    def __init__(o, rng, W, H, skin):
        o.rng, o.W, o.H, o.m = rng, W, H, min(W, H)
        o.face, o.hi, o.lo, o.ink, o.field, bars, o.tt, o.how, pages = SKINS[skin]
        o.skin, o.bar, o.bg = skin, rng.choice(bars), rng.choice(pages)
        o.doc = Doc(W, H, o.bg)
        o.L = "Windows"
        for n in ("Windows", "Buttons", "Pointer"):
            o.doc.layer(n)
        o.t = o.m * 0.0032
        o.keys, o.dark = [], luminance(o.face) < 0.15
        o.accent = o.bar[0] if luminance(o.bar[0]) < 0.6 or o.dark else o.ink
        o.sel = [o.bar[1], "#FF8A5A", "#3FB8A0", "#FFC83A", "#7A6AF0", "#F0508A"] if skin not in ("one bit", "amber") else [o.ink]

    def r(o, x, y, w, h, c, L=None):
        if w > 0.01 and h > 0.01:
            o.doc.add(L or o.L, Shape(rect(x, y, w, h), fill=c))

    def text(o, s, x, y, cap, maxw, c=None, mid=False, L=None):
        if not s:
            return
        _text(o.doc, L or o.L, s, x, y, cap, maxw, c or o.ink, left=None if mid else x)

    def bevel(o, x, y, w, h, up=True, face=None, t=None, L=None):
        t = t or o.t
        if o.skin == "one bit" or o.skin == "amber":                          # a plain line
            o.r(x, y, w, h, o.ink, L)
            o.r(x + t, y + t, w - 2 * t, h - 2 * t, face or (o.face if up else o.field), L)
            return
        a, b = (o.hi, o.lo) if up else (o.lo, o.hi)
        line = mix(o.lo, "#000000", 0.55) if not o.dark else "#0A0718"
        o.r(x, y, w, h, line if up else o.hi, L)
        o.r(x, y, w - t, h - t, a if up else o.lo, L)
        o.r(x + t, y + t, w - 2 * t, h - 2 * t, b if up else line, L)
        o.r(x + t, y + t, w - 3 * t, h - 3 * t, a if up else line, L)
        o.r(x + 2 * t, y + 2 * t, w - 4 * t, h - 4 * t, face or (o.face if up else o.field), L)

    def key(o, x, y, w, h, label=None, cap=None, mark=None):
        """A button. They are drawn last, when it is known which of them the pointer presses."""
        o.keys.append((x, y, w, h, label, cap, mark))

    def win(o, x, y, w, h, title, shadow=0):
        """An empty window. -> its inside (x, y, w, h)."""
        t = o.t
        if shadow:
            o.r(x + shadow, y + shadow, w, h, mix(o.bg, "#000000", 0.45) if o.skin != "one bit" else o.ink)
        o.bevel(x, y, w, h)
        tb = o.m * 0.036
        bx, by, bw = x + 3 * t, y + 3 * t, w - 6 * t
        if o.how == "stripes":
            o.r(bx, by, bw, tb, o.face)
            n = 5
            for i in range(n):
                o.r(bx + t, by + tb * (0.14 + 0.72 * i / (n - 1)) - t * 0.4, bw - 2 * t, t * 0.8, o.ink)
            o.r(bx - t * 2, by + tb, bw + 4 * t, t, o.ink)
        else:
            n = 1 if o.how == "flat" else _shades(o.bar[0], o.bar[1], bw, o.m)      # one smooth run from one colour to the other
            for i in range(n):
                o.r(bx + bw * i / n, by, bw / n + (0.6 if i < n - 1 else 0), tb, mix(o.bar[0], o.bar[1], i / max(1, n - 1)))
        from . import fonts
        cap = tb * 0.44
        tw = fonts.measure("pixel", title, cap, keep_case=True)
        s = tb * 0.7
        room = bw - (s * 2.5 if o.how != "stripes" else s * 2) - tb * 0.4
        if title and tw > room > 0:
            cap *= room / tw
            tw = room
        if o.how == "stripes":
            o.r(x + w / 2 - tw / 2 - tb * 0.3, by, tw + tb * 0.6, tb, o.face)
            o.text(title, x + w / 2, by + tb / 2, cap, bw, o.tt, True)
            o.r(bx + tb * 0.3 - t, by + (tb - s) / 2 - t, s + 2 * t, s + 2 * t, o.face)
            o.r(bx + tb * 0.3, by + (tb - s) / 2, s, s, o.ink)
            o.r(bx + tb * 0.3 + t, by + (tb - s) / 2 + t, s - 2 * t, s - 2 * t, o.face)
        else:
            o.text(title, bx + tb * 0.3, by + tb / 2, cap, bw, o.tt)
            for k, g in enumerate(("x", "o")):
                X, Y = bx + bw - tb * 0.16 - s * (k + 1) - k * t, by + (tb - s) / 2
                if o.how == "flat":
                    o.r(X, Y, s, s, o.tt)
                    o.r(X + t, Y + t, s - 2 * t, s - 2 * t, o.bar[0])
                    c = o.tt
                else:
                    o.bevel(X, Y, s, s, t=t * 0.7)
                    c = o.ink
                if g == "o":
                    o.r(X + s * 0.27, Y + s * 0.25, s * 0.46, s * 0.46, c)
                    o.r(X + s * 0.27 + t * 0.7, Y + s * 0.25 + t * 1.5, s * 0.46 - t * 1.4, s * 0.46 - t * 2.2, o.face if o.how != "flat" else o.bar[0])
                else:
                    for a in (1, -1):
                        q = s * 0.21
                        o.doc.add(o.L, Shape(polygon([(X + s / 2 - q * a, Y + s / 2 - q), (X + s / 2 + q * a, Y + s / 2 + q)], closed=False), stroke=c, width=t * 0.9))
        y1 = by + tb + (t * 1.5)
        return bx, y1, bw, y + h - y1 - 3 * t

    def sprite(o, name, cx, cy, s, frame=None):
        rows, pal = SPRITES[name] if name != "cat" else (CAT[frame or 0], {"m": "#F2A65A", "w": "#FFF3E0", "k": "#1A1230", "p": "#FF8AA0"})
        w, h = max(len(r) for r in rows), len(rows)
        keys = ["o"] + list(pal)
        line = o.ink if not o.dark else ("#0A0718" if o.skin == "night" else "#0C0802")
        cols = [line] + [pal[k] for k in pal]
        if o.skin == "one bit":
            cols = [o.ink] + [("#FFFFFF" if luminance(c) > 0.18 else o.ink) for c in cols[1:]]
        elif o.skin == "amber":
            cols = ["#3A2800"] + [mix("#3A2800", "#FFB000", 0.35 + 0.65 * luminance(c)) for c in cols[1:]]
        A = np.full((h, w), -1)
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c in keys:
                    A[j, i] = keys.index(c)
        px = s / max(w, h)
        blit(o.doc, o.L, A, cx - w * px / 2, cy - h * px / 2, px, cols)


# ---------------------------------------------------------------- what the windows show (each gets the room for a window)
def _on(period, share=0.5, p=0.0):
    t = anim.t()
    return True if t is None else (t * anim.per_loop(period) + p) % 1 < share


def _typed(s, a, b):
    """As much of the words as has been typed by now."""
    t = anim.t()
    if t is None:
        return s
    return s[:max(0, min(len(s), int(len(s) * (t - a) / (b - a) + 0.5)))]


def w_pic(o, x, y, w, h):
    rng, t = o.rng, o.t
    kind = o.bag("pic", list(PICS))
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["IMAGE.PNG", "PHOTO.JPG", "UNTITLED.BMP", "SCREEN.GIF", "MY ART.BMP"]))
    o.bevel(X + t, Y + t, W - 2 * t, H - 2 * t, False)
    X, Y, W, H = X + 3.5 * t, Y + 3.5 * t, W - 7 * t, H - 7 * t
    a = max(8, round(W / (max(W, H) / rng.choice([54, 64, 76]))))
    px = W / a
    b = max(8, int(H / px))
    ink = {"one bit": (o.ink, "#FFFFFF"), "amber": ("#0C0802", "#8A5E00", "#FFB000")}.get(o.skin) or rng.choice(INKS)
    if len(ink) == 3 and o.skin not in ("one bit", "amber"):
        ink = (ink[0], mix(ink[0], ink[1], 0.55), ink[1], mix(ink[1], ink[2], 0.5), ink[2])
    V = np.clip(tones(kind, a, b, rng.uniform(0, 6)), 0, 0.999)
    th = np.tile(B8, (b // 8 + 1, a // 8 + 1))[:b, :a]
    A = np.clip(np.floor(V * (len(ink) - 1) + th), 0, len(ink) - 1).astype(int)
    blit(o.doc, o.L, A, X, Y + (H - A.shape[0] * px) / 2, px, list(ink))


def w_notes(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["NOTES.TXT", "DIARY.DOC", "TODO.TXT", "DRAFT.TXT", "IDEAS.TXT"]))
    mb = o.m * 0.026                                                          # a row of menus
    cx = X + mb * 0.4
    from . import fonts
    for s in ("File", "Edit", "Help"):
        o.text(s, cx, Y + mb * 0.5, mb * 0.42, W)
        cx += fonts.measure("pixel", s, mb * 0.42, keep_case=True) + mb * 0.8
    Y, H = Y + mb, H - mb
    o.bevel(X + t, Y, W - 2 * t, H - t, False)
    cap = min(o.m * 0.0155, W * 0.05)
    row = cap * 2.1
    n = max(2, int((H - cap * 2) / row))
    L = rng.sample(LINES, min(n, len(LINES), 6))
    k = max(fonts.measure("pixel", s, cap, keep_case=True) for s in L)
    box = rng.random() < 0.4
    cap *= min(1.0, (W - o.m * 0.045 - (cap * 1.9 if box else 0)) / k)
    y0 = Y + cap * 1.9
    a = 0.02
    last = (X + o.m * 0.014, y0)
    for i, s in enumerate(L):
        d = len(s) * 0.0085
        q = _typed(s, a, a + d)
        if anim.t() is not None and anim.t() > 0.95:
            q = ""
        yy = y0 + i * row
        xx = X + o.m * 0.014
        if box and (q or anim.t() is None):
            o.r(xx, yy - cap * 0.6, cap * 1.2, cap * 1.2, o.ink)
            o.r(xx + t * 0.7, yy - cap * 0.6 + t * 0.7, cap * 1.2 - 1.4 * t, cap * 1.2 - 1.4 * t, o.field)
            if i % 2 == 0 and len(q) == len(s):
                o.r(xx + cap * 0.32, yy - cap * 0.28, cap * 0.56, cap * 0.56, o.accent if o.skin != "one bit" else o.ink)
        xx += cap * 1.9 if box else 0
        if q:
            o.text(q, xx, yy, cap, W)
            last = (xx + fonts.measure("pixel", q, cap, keep_case=True) + cap * 0.4, yy)
        a += d + 0.02
    if _on(1.0):
        o.r(last[0], last[1] - cap * 0.75, max(t * 0.7, cap * 0.14), cap * 1.5, o.ink)


def sign(o, kind, cx, cy, r):
    d, L = o.doc, o.L
    mono = o.skin in ("one bit", "amber")
    line = "#0A0A0A" if not o.dark or o.skin == "night" else o.ink
    lw = r * 0.09
    if kind == "warn":
        c = o.field if mono else "#FFD400"
        d.add(L, Shape(polygon([(cx, cy - r), (cx + r * 1.1, cy + r * 0.86), (cx - r * 1.1, cy + r * 0.86)]), fill=c, stroke=line, width=lw, join="round"))
        c2 = line
        o.r(cx - r * 0.09, cy - r * 0.42, r * 0.18, r * 0.72, c2)
        o.r(cx - r * 0.09, cy + r * 0.45, r * 0.18, r * 0.18, c2)
        return
    c = {"stop": "#E8323A", "info": "#2A6AE0", "ask": "#2E9E6A"}[kind] if not mono else o.field
    if kind == "stop":
        q = r * 0.41
        d.add(L, Shape(polygon([(cx - q, cy - r), (cx + q, cy - r), (cx + r, cy - q), (cx + r, cy + q), (cx + q, cy + r), (cx - q, cy + r), (cx - r, cy + q), (cx - r, cy - q)]), fill=c, stroke=line, width=lw, join="miter"))
        for a in (1, -1):
            d.add(L, Shape(polygon([(cx - r * 0.42 * a, cy - r * 0.42), (cx + r * 0.42 * a, cy + r * 0.42)], closed=False), stroke="#FFFFFF" if not mono else line, width=r * 0.24))
    else:
        d.add(L, Shape(circle(cx, cy, r), fill=c, stroke=line, width=lw))
        w = "#FFFFFF" if not mono else line
        if kind == "info":
            o.r(cx - r * 0.12, cy - r * 0.6, r * 0.24, r * 0.24, w)
            o.r(cx - r * 0.12, cy - r * 0.2, r * 0.24, r * 0.78, w)
        else:
            o.text("?", cx, cy, r * 1.0, r * 2, w, True)


def w_say(o, x, y, w, h, msg=None, shadow=0):
    title, line, kind, keys = msg or o.bag("say", SAY)
    X, Y, W, H = o.win(x, y, w, h, title, shadow)
    r = min(H * 0.21, W * 0.075)
    from . import fonts
    cap = min(o.m * 0.0175, H * 0.135)
    left = X + W * 0.06 + r * 2 + W * 0.05
    room = X + W * 0.96 - left
    words, rows = line.split(), []                                            # one line, or two of about the same length
    if fonts.measure("pixel", line, cap, keep_case=True) > room and len(words) > 1:
        i = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
        rows = [" ".join(words[:i]), " ".join(words[i:])]
    else:
        rows = [line]
    cap *= min(1.0, room / max(fonts.measure("pixel", s, cap, keep_case=True) for s in rows))
    cy = Y + H * 0.31
    sign(o, kind, X + W * 0.06 + r, cy, r)
    for i, s in enumerate(rows):
        o.text(s, left, cy + (i - (len(rows) - 1) / 2) * cap * 2, cap, room * 1.02)
    bw, bh = min(W * 0.38, o.m * 0.125), min(H * 0.31, o.m * 0.044)
    for i, k in enumerate(keys):
        o.key(X + W / 2 + (i - len(keys) / 2) * (bw + o.m * 0.012) + o.m * 0.006, Y + H - bh - H * 0.09, bw, bh, k)


def w_load(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["LOADING...", "COPYING...", "INSTALL.EXE", "SAVING...", "UPDATE.EXE"]))
    word = rng.choice(["Please wait...", "Loading your memories...", "Almost there...", "Making it pretty...", "Counting stars...", "Warming up...", "Pretending to work...", "Loading more loading...", "Finding your keys...", "Untangling cables...", "Feeding the pixels...", "Asking nicely...", "Blaming the printer...", "Downloading courage..."])
    look = rng.choice(["blocks", "blocks", "slant", "hearts"])
    full = rng.uniform(0.35, 0.85)
    T = anim.t()
    if T is not None:                                                         # in fits and starts, then it is done and begins again
        q = min(1.0, T / 0.86)
        full = min(1.0, q + 0.045 * math.sin(q * 21) * (1 - q))
    cap = min(o.m * 0.0155, H * 0.135)
    o.text(word if T is None or full < 1 else "Done!", X + W * 0.05, Y + H * 0.2, cap, W * 0.7)
    o.text(f"{int(full * 100)}%", X + W * 0.95 - cap * 4.2, Y + H * 0.2, cap, W * 0.3)
    px, py, pw, ph = X + W * 0.05, Y + H * 0.38, W * 0.9, H * 0.3
    e = min(t, ph * 0.07)
    o.bevel(px, py, pw, ph, False, t=e)
    ix, iy, iw, ih = px + 3 * e, py + 3 * e, pw - 6 * e, ph - 6 * e
    c = o.accent
    if look == "slant":
        o.r(ix, iy, iw * full, ih, mix(c, o.field, 0.45))
        s = max(ih * 0.9, iw * 0.02)
        go = 0 if T is None else (T * anim.per_loop(1.0) % 1) * s * 2
        from .geoart import AND, _clip, _polys
        from .overprint import _to_path
        i = -2
        while ix + i * s * 2 < ix + iw * full + s * 2:
            a = ix + i * s * 2 + go
            P = _clip(_polys([[(a, iy + ih), (a + s, iy + ih), (a + s + ih, iy), (a + ih, iy)]]), _polys([[(ix, iy), (ix + iw * full, iy), (ix + iw * full, iy + ih), (ix, iy + ih)]]), AND)
            if P:
                o.doc.add(o.L, Shape(_to_path(P), fill=c, evenodd=True))
            i += 1
    else:
        n = max(6, int(iw / (ih * (0.62 if look == "blocks" else 1.05))))
        for i in range(int(n * full + 1e-6)):
            if look == "blocks":
                o.r(ix + i * iw / n + t * 0.4, iy, iw / n - t * 1.1, ih, c)
            else:
                o.sprite("heart", ix + (i + 0.5) * iw / n, iy + ih / 2, min(iw / n * 0.96, ih))
    o.text(rng.choice(["3 of 12 files", "2 minutes left", "7 of 9 dreams", "1 day left", "99 of 100 bugs", "a while left", "4 of 5 naps", "disk 2 of 47"]), X + W * 0.05, Y + H * 0.84, cap * 0.85, W * 0.6)


def w_play(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["PLAYER", "MUSIC.EXE", "MIXTAPE", "RADIO"]))
    scr = "#0E1A12" if o.skin not in ("one bit", "amber") else o.ink if o.skin == "one bit" else o.field
    lit = rng.choice(["#5AF08A", "#FFB02E", "#5AD8FF", "#FF7AC8"]) if o.skin not in ("one bit", "amber") else ("#FFFFFF" if o.skin == "one bit" else "#FFB000")
    p = W * 0.035
    sh = H * 0.52
    o.bevel(X + p, Y + p, W - 2 * p, sh, False, scr)
    T = anim.t()
    ix, iy, iw, ih = X + p + 4 * t, Y + p + 4 * t, W - 2 * p - 8 * t, sh - 8 * t
    secs = 83 if T is None else int(83 + T * 10) if T < 1 else 93
    o.text(f"0{secs // 60}:{secs % 60:02d}", ix + iw * 0.02, iy + ih * 0.24, ih * 0.27, iw * 0.4, lit)
    o.text(rng.choice(["TRACK 03  NIGHT DRIVE", "TRACK 07  SODA POP", "TRACK 01  HELLO WORLD", "TRACK 05  MOON WALTZ", "TRACK 09  SLOW MODEM"]), ix + iw * 0.02, iy + ih * 0.8, ih * 0.13, iw * 0.94, lit)
    n, rows = 14, 7
    ex, ew, ey, eh = ix + iw * 0.44, iw * 0.54, iy + ih * 0.04, ih * 0.56
    ph = [rng.uniform(0, 1) for _ in range(n)]
    for i in range(n):                                                        # the bars dance
        v = 0.35 + 0.6 * abs(math.sin(i * 0.9 + ph[i] * 3))
        if T is not None:
            v = 0.22 + 0.74 * abs(math.sin(TAU * (T * anim.per_loop(0.9) * (1 + i % 2) / 2 * 2 + ph[i])) * math.cos(TAU * (T * anim.per_loop(2.3) + ph[i] * 0.7)))
        for j in range(max(1, int(v * rows + 0.5))):
            c = lit if j < rows - 2 or o.skin in ("one bit", "amber") else "#FF6A5A"
            o.r(ex + i * ew / n, ey + eh - (j + 1) * eh / rows, ew / n * 0.72, eh / rows * 0.66, c)
    sy = Y + p + sh + H * 0.085
    o.bevel(X + p, sy - t * 1.6, W - 2 * p, t * 3.2, False, t=t * 0.7)
    k = 0.42 if T is None else 0.1 + 0.8 * T
    o.bevel(X + p + (W - 2 * p) * k - t * 3, sy - H * 0.05, t * 6, H * 0.1)
    n = 5
    bw = (W - 2 * p) / n
    for i, g in enumerate(("back", "play", "pause", "stop", "next")):
        o.key(X + p + i * bw + t * 0.5, Y + H * 0.76, bw - t, H * 0.19, mark=g)


def w_calc(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, "CALC.EXE")
    p = W * 0.045
    dh = H * 0.17
    o.bevel(X + p, Y + p, W - 2 * p, dh, False)
    s = rng.choice(["1995", "42", "3.14159", "1024", "1234567", "2+2=5"])
    if anim.t() is not None:
        s = _typed(s, 0.1, 0.5) or "0"
    from . import fonts
    cap = dh * 0.4
    o.text(s, X + W - p * 1.8 - fonts.measure("pixel", s, cap, keep_case=True), Y + p + dh / 2, cap, W)
    K = ["7", "8", "9", "/", "4", "5", "6", "x", "1", "2", "3", "-", "0", ".", "=", "+"]
    gx, gy = (W - 2 * p) / 4, (H - dh - 3 * p) / 4
    for i, k in enumerate(K):
        o.key(X + p + (i % 4) * gx + t * 0.5, Y + dh + 2 * p + (i // 4) * gy + t * 0.5, gx - t, gy - t, k, min(gx, gy) * 0.36)


def w_paint(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["PAINT.EXE", "DOODLE.BMP", "DRAW.EXE"]))
    pal = ["#0A0A0A", "#FFFFFF", "#E8323A", "#FF8A2E", "#FFD23A", "#3FB85A", "#2A8AE8", "#7A4AE0", "#FF7AB8", "#8A5A34"]
    if o.skin == "one bit":
        pal = ["#111111", "#FFFFFF"]
    elif o.skin == "amber":
        pal = ["#0C0802", "#5A3E00", "#A87400", "#FFB000"]
    tw, ph = W * 0.13, H * 0.15
    n = 4
    for i in range(n):                                                        # tools
        s = min(tw * 0.8, (H - ph) / n * 0.86)
        X0, Y0 = X + tw * 0.12, Y + t * 2 + i * (H - ph) / n
        o.bevel(X0, Y0, s, s, i != 1)
        q = s * 0.22
        if i == 0:
            o.r(X0 + q, Y0 + q, s - 2 * q, s - 2 * q, o.ink)
            o.r(X0 + q + t * 0.8, Y0 + q + t * 0.8, s - 2 * q - 1.6 * t, s - 2 * q - 1.6 * t, o.face)
        elif i == 1:
            o.doc.add(o.L, Shape(polygon([(X0 + q, Y0 + s - q), (X0 + s - q, Y0 + q)], closed=False), stroke=o.ink, width=t * 1.6))
        elif i == 2:
            o.doc.add(o.L, Shape(circle(X0 + s / 2, Y0 + s / 2, s * 0.26), stroke=o.ink, width=t * 0.9))
        else:
            o.text("A", X0 + s / 2, Y0 + s / 2, s * 0.42, s, None, True)
    cx, cy, cw, ch = X + tw, Y + t * 2, W - tw - t * 2, H - ph - t * 3
    o.bevel(cx, cy, cw, ch, False, "#FFFFFF" if not o.dark else o.field)
    # a drawing in one line, made while we look
    kind = rng.choice(["flower", "house", "sun", "star", "spiral"])
    P = []
    if kind == "flower":
        P = [((0.62 + 0.38 * math.cos(6 * a)) * math.cos(a), (0.62 + 0.38 * math.cos(6 * a)) * math.sin(a)) for a in (TAU * i / 160 for i in range(161))]
    elif kind == "house":
        Q = [(-0.8, 0.8), (-0.8, -0.1), (0, -0.9), (0.8, -0.1), (0.8, 0.8), (0.25, 0.8), (0.25, 0.2), (-0.25, 0.2), (-0.25, 0.8), (-0.8, 0.8)]
        for a, b in zip(Q, Q[1:]):
            P += [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for i in range(12)]
        P.append(Q[-1])
    elif kind == "sun":
        for i in range(161):
            a = TAU * i / 160
            r = 0.95 if int(a / TAU * 24) % 2 == 0 else 0.55
            P.append((r * math.cos(a), r * math.sin(a)))
    elif kind == "star":
        Q = [(math.sin(TAU * 2 * i / 5), -math.cos(TAU * 2 * i / 5)) for i in range(6)]
        for a, b in zip(Q, Q[1:]):
            P += [(a[0] + (b[0] - a[0]) * i / 20, a[1] + (b[1] - a[1]) * i / 20) for i in range(20)]
        P.append(Q[-1])
    else:
        P = [(i / 160 * math.cos(i * 0.16), i / 160 * math.sin(i * 0.16)) for i in range(161)]
    T = anim.t()
    far = len(P) if T is None else max(2, int(len(P) * min(1.0, T / 0.8)))
    s = min(cw, ch) * 0.38
    pts = [(cx + cw / 2 + a * s, cy + ch / 2 + b * s) for a, b in P[:far]]
    c = rng.choice([q for q in pal if 0.02 < luminance(q) < 0.6] or [o.ink])
    if T is None or T < 0.96:
        o.doc.add(o.L, Shape(polygon(pts, closed=False), stroke=c, width=o.m * 0.006, join="round"))
    k = len(pal)
    s = min(ph * 0.72, (W - tw) / k * 0.9)
    for i, q in enumerate(pal):
        o.bevel(cx + i * (cw / k), Y + H - ph * 0.86, s, s, False, q, t * 0.8)


CHAT = [("mo", "you up?"), ("ana", "always"), ("mo", "look outside"), ("ana", "wow, snow!!"), ("kai", "brb, dinner"), ("lu", "pizza tonight?"), ("ben", "yes. yes. yes."), ("lu", "8 pm, my place"), ("zoe", "did you see that"), ("max", "see what"), ("zoe", "the moon"), ("max", "beautiful"), ("ivy", "hi stranger"), ("sam", "hello you"), ("ivy", "miss you"), ("sam", "same here <3"), ("rio", "is it on?"), ("dee", "is what on"), ("rio", "the internet"), ("dee", "hold on"), ("noa", "send help"), ("eli", "what happened"), ("noa", "group project"), ("eli", "sending snacks"), ("jo", "I had a dream"), ("ty", "was I in it"), ("jo", "you were a toaster"), ("ty", "nice"), ("bot", "hello human"), ("you", "are you a robot?"), ("bot", "define robot"), ("you", "oh no")]
CHAT = _wb.later(CHAT, [("pia", "play outside?"), ("gus", "5 minutes"), ("pia", "bring the ball"), ("gus", "already there"), ("lea", "what is that noise"), ("tom", "modem"), ("lea", "is it dying"), ("tom", "it is singing"), ("ada", "test"), ("finn", "test received"), ("ada", "test again"), ("finn", "please stop"),
                        ("kim", "are we there yet"), ("joe", "no"), ("kim", "now?"), ("joe", "still no"), ("wes", "you left your hat"), ("bea", "keep it"), ("wes", "it suits me"), ("bea", "it really does"), ("cat", "meow"), ("you", "who gave you this"), ("cat", "meow"), ("you", "fair enough")])


def w_chat(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["CHAT", "LETS TALK", "ROOM 7", "LOBBY"]))
    i0 = o.bag("chat", list(range(0, len(CHAT), 4)))
    ih = H * 0.17
    o.bevel(X + t, Y + t, W - 2 * t, H - ih - 3 * t, False)
    n = min(4, max(2, int((H - ih) / (o.m * 0.045))))
    top, low = Y + 4 * t, Y + H - ih - 5 * t                                  # inside the frame of the field: no bubble lies over its edge
    row = (low - top) / n
    T = anim.t()
    from . import fonts
    for i in range(n):
        a = 0.06 + 0.22 * i
        if T is not None and (T < a or T > 0.96):
            continue
        who, say = CHAT[(i0 + i) % len(CHAT)]
        cap = min(o.m * 0.0145, row * 0.26)
        L = fonts.measure("pixel", say, cap, keep_case=True)
        k = min(1.0, W * 0.74 / L)
        cap, L = cap * k, L * k
        bw, bh = L + cap * 2, min(row * 0.78, cap * 2.7)
        right = i % 2
        bx = X + W - bw - 5 * t if right else X + 5 * t
        by = top + i * row + (row - bh) / 2
        c = (o.accent if right else mix(o.face, o.field, 0.3)) if o.skin not in ("one bit",) else (o.ink if right else o.field)
        o.r(bx - (t if o.skin == "one bit" else 0), by - (t if o.skin == "one bit" else 0), bw + (2 * t if o.skin == "one bit" else 0), bh + (2 * t if o.skin == "one bit" else 0), o.ink if o.skin == "one bit" else c)
        o.r(bx, by, bw, bh, c)
        o.r(bx + bw if right else bx - t * 1.6, by + bh - t * 3.2, t * 1.6, t * 1.6, c if o.skin != "one bit" else o.ink)
        o.text(say, bx + cap, by + bh / 2, cap, W, "#FFFFFF" if luminance(c) < 0.4 else ("#0A0A0A" if not o.dark or o.skin == "amber" else o.ink))
    o.bevel(X + t, Y + H - ih, W * 0.7, ih - t, False)
    cap = ih * 0.27
    if _on(1.0):
        o.r(X + t * 5, Y + H - ih / 2 - cap * 0.9 - t * 0.5, max(1.0, t * 0.7), cap * 1.8, o.ink)
    o.key(X + W * 0.7 + 2 * t, Y + H - ih, W * 0.3 - 3 * t, ih - t, "SEND")


def w_snake(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["GAME.EXE", "WORM.EXE", "LEVEL 1"]))
    dark, lit = ("#1E2A12", "#A8C83A") if o.skin not in ("one bit", "amber") else (o.ink, "#FFFFFF") if o.skin == "one bit" else ("#FFB000", "#0C0802")
    o.bevel(X + t, Y + t, W - 2 * t, H - 2 * t, False, lit)
    ix, iy, iw, ih = X + 5 * t, Y + 5 * t, W - 10 * t, H - 10 * t
    n = 16
    c = iw / n
    m = max(6, int(ih / c))
    m -= m % 2
    oy = iy + (ih - m * c) / 2
    P = _loop(rng, n, m)
    N = len(P)
    T = anim.t()
    start = rng.randrange(N)
    gone = 0 if T is None else int(T * N * max(1, round(anim.seconds() * 11 / N)) + 1e-6)
    head = (start + gone) % N
    L = 24
    for q in range(L):
        a, b = P[(head - q) % N]
        o.r(ix + a * c + c * 0.12, oy + b * c + c * 0.12, c * 0.76, c * 0.76, dark)
        a2, b2 = P[(head - q - 1) % N]
        if q < L - 1:
            o.r(ix + (a + a2) / 2 * c + c * 0.12, oy + (b + b2) / 2 * c + c * 0.12, c * 0.76, c * 0.76, dark)
    a, b = P[head]
    o.r(ix + a * c + c * 0.36, oy + b * c + c * 0.3, c * 0.28, c * 0.28, lit)
    a, b = P[(start + (N // 2 if gone % N < N // 2 else N - 1)) % N]           # what it eats next lies on its way
    o.r(ix + a * c + c * 0.14, oy + b * c + c * 0.14, c * 0.72, c * 0.72, dark)
    o.r(ix + a * c + c * 0.36, oy + b * c + c * 0.36, c * 0.28, c * 0.28, lit)


def _loop(rng, n, m):
    """A winding way through all n x m squares (both even) that ends where it began: round the walls of a maze."""
    a, b = n // 2, m // 2
    seen, stack, E = {(0, 0)}, [(0, 0)], set()
    while stack:
        i, j = stack[-1]
        K = [(i + p, j + q) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + p < a and 0 <= j + q < b and (i + p, j + q) not in seen]
        if not K:
            stack.pop()
            continue
        k = rng.choice(K)
        E |= {((i, j), k), (k, (i, j))}
        seen.add(k)
        stack.append(k)
    P, (x, y) = [], (0, 0)
    for _ in range(n * m):                                                    # with the wall always on the right
        P.append((x, y))
        i, j = x // 2, y // 2
        p, q = x % 2, y % 2
        if (p, q) == (0, 0):
            x, y = (x, y - 1) if ((i, j), (i, j - 1)) in E else (x + 1, y)
        elif (p, q) == (1, 0):
            x, y = (x + 1, y) if ((i, j), (i + 1, j)) in E else (x, y + 1)
        elif (p, q) == (1, 1):
            x, y = (x, y + 1) if ((i, j), (i, j + 1)) in E else (x - 1, y)
        else:
            x, y = (x - 1, y) if ((i, j), (i - 1, j)) in E else (x, y - 1)
    return P


def w_mines(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["MINES.EXE", "BOOM.EXE"]))
    top = H * 0.17
    red = "#FF3A3A" if o.skin not in ("one bit", "amber") else ("#FFFFFF" if o.skin == "one bit" else "#FFB000")
    dw = W * 0.24
    T = anim.t()
    for q, s in ((X + 2 * t, "010"), (X + W - dw - 2 * t, f"{(42 if T is None else 42 + int(T * 10)):03d}")):
        o.bevel(q, Y + top * 0.1, dw, top * 0.8, False, "#1A0606" if o.skin != "one bit" else o.ink)
        o.text(s, q + dw / 2, Y + top / 2, top * 0.38, dw * 0.9, red, True)
    o.sprite("bomb", X + W / 2, Y + top / 2, top * 0.9)
    n = 8
    c = (W - 4 * t) / n
    m = max(4, int((H - top - 2 * t) / c))
    c = min(c, (H - top - 2 * t) / m)
    ox, oy = X + (W - n * c) / 2, Y + top
    B = {(rng.randrange(n), rng.randrange(m)) for _ in range(max(6, n * m // 7))}
    cnt = lambda i, j: sum((i + a, j + b) in B for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    cols = [None, "#2A5FE0", "#2E8C4A", "#E0323A", "#3A2A8A", "#8A2A2A", "#2A8A8A", "#222222", "#888888"]
    order = [(i, j) for i in range(n) for j in range(m)]
    rng.shuffle(order)
    share = 0.55 if T is None else min(1.0, 0.15 + 1.0 * T)
    seen = set(order[:int(len(order) * share)])
    flags = set(sorted(B)[:4])
    for (i, j) in order:
        a, b = ox + i * c, oy + j * c
        if (i, j) in seen and (i, j) not in B:
            o.r(a, b, c, c, o.lo if o.skin not in ("one bit", "amber") else o.ink)
            o.r(a + t * 0.5, b + t * 0.5, c - t * 0.5, c - t * 0.5, mix(o.face, o.field, 0.25) if o.skin != "one bit" else "#FFFFFF")
            k = cnt(i, j)
            if k:
                col = cols[k] if o.skin not in ("one bit", "amber") else o.ink
                if o.skin == "night":
                    col = mix(col, "#FFFFFF", 0.5)
                o.text(str(k), a + c / 2, b + c / 2, c * 0.42, c, col, True)
        else:
            o.bevel(a, b, c, c, t=t * 0.8)
            if (i, j) in flags:
                o.r(a + c * 0.46, b + c * 0.22, c * 0.09, c * 0.55, o.ink)
                o.doc.add(o.L, Shape(polygon([(a + c * 0.5, b + c * 0.2), (a + c * 0.5, b + c * 0.52), (a + c * 0.2, b + c * 0.36)]), fill="#E0323A" if o.skin not in ("one bit", "amber") else o.ink))


CODE = [["> hello", "Hello, human.", "> what time is it", "Time to go outside.", "> are you sure", "Yes.", "> ok thanks", "Any time."], ["> run dreams.exe", "Loading 3 dreams...", "[ok] flying", "[ok] the sea", "[!!] late for school", "> skip last", "Done."],
        ["> list", "ideas/  photos/", "secrets/  snacks/", "> open snacks", "It is empty.", "> why", "You know why.", "> fair"], ["> ping moon", "reply in 2.5 s", "reply in 2.5 s", "reply in 2.5 s", "> love you", "reply in 2.5 s", "love you too", "> bye"],
        ["> fix everything", "Scanning life...", "3 problems found", "2 are coffee", "1 is Monday", "> ignore all", "Ignored."], ["> whoami", "Good question.", "> no really", "Still loading...", "> take your time", "Thank you."], ["> find keys", "Looked: sofa", "Looked: fridge", "Found: in your hand", "> delete history", "Done. We never met."],
        ["> open door", "Which one?", "> the red one", "Not that one.", "> why not", "It is looking at us."], ["> sleep 8", "sleep: too high", "> sleep 5", "ok", "> dream", "dream: file busy", "> coffee", "Finally."]]


def w_term(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["TERMINAL", "COMMAND", "SHELL"]))
    bg, c = ("#0A0F0C", rng.choice(["#5AF08A", "#E8F0E8", "#FFB84A"])) if o.skin not in ("one bit", "amber") else (o.ink, "#FFFFFF") if o.skin == "one bit" else (o.field, "#FFB000")
    o.bevel(X + t, Y + t, W - 2 * t, H - 2 * t, False, bg)
    L = o.bag("code", CODE)
    cap = min(o.m * 0.0145, W * 0.042)
    row = cap * 2.0
    n = min(len(L), int((H - 6 * t - cap) / row))
    a, last = 0.03, (X + 6 * t, Y + 5 * t + cap)
    from . import fonts
    for i, s in enumerate(L[:n]):
        d = len(s) * 0.011 if s.startswith(">") else 0.012
        q = _typed(s, a, a + d)
        if anim.t() is not None and anim.t() > 0.96:
            q = ""
        a += d + 0.035
        if q:
            yy = Y + 5 * t + cap + i * row
            o.text(q, X + 6 * t, yy, cap, W * 0.92, c)
            last = (X + 6 * t + min(W * 0.92, fonts.measure("pixel", q, cap, keep_case=True)) + cap * 0.5, yy)
    if _on(0.9):
        o.r(last[0], last[1] - cap * 0.7, cap * 0.8, cap * 1.4, c)


def w_files(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["MY STUFF", "PHOTOS", "DESKTOP", "OLD FILES"]))
    o.bevel(X + t, Y + t, W - 2 * t, H - 2 * t, False)
    n = 3 if W < o.m * 0.5 else 4
    s = (W - 6 * t) / n
    m = max(1, int((H - 6 * t) / (s * 0.98)))
    sy = (H - 6 * t) / m
    names = {"folder": ["WORK", "PHOTOS", "MUSIC", "MISC"], "disk": ["BACKUP", "SAVE"], "mail": ["LETTERS", "INBOX"], "ghost": ["BOO.EXE"], "cup": ["COFFEE"], "star": ["BEST"], "heart": ["LOVE"], "disc": ["MIX 98", "SONGS"], "bin": ["TRASH"], "bomb": ["OOPS"]}
    K = ["folder", "folder"] + rng.sample([k for k in names if k != "folder"], 9)
    rng.shuffle(K)
    pick = rng.randrange(n * m)
    if anim.t() is not None:
        pick = (pick + int(anim.t() * anim.per_loop(1.4))) % (n * m)
    for i in range(n * m):
        k = K[i % len(K)]
        cx, cy = X + 3 * t + (i % n + 0.5) * s, Y + 3 * t + (i // n + 0.5) * sy
        lab = rng.choice(names[k])
        z = min(s, sy)
        if i == pick:
            o.r(cx - s * 0.44, cy + z * 0.2, s * 0.88, z * 0.22, o.accent)
        o.sprite(k, cx, cy - z * 0.1, z * 0.5)
        o.text(lab, cx, cy + z * 0.31, min(z * 0.095, o.m * 0.014), s * 0.82, ("#FFFFFF" if luminance(o.accent) < 0.4 else "#0A0A0A") if i == pick else None, True)


def w_clock(o, x, y, w, h):
    t = o.t
    X, Y, W, H = o.win(x, y, w, h, "CLOCK")
    r = min(W, H) * 0.42
    cx, cy = X + W / 2, Y + H / 2
    o.doc.add(o.L, Shape(circle(cx, cy, r), fill=o.field, stroke=o.ink, width=t * 1.6))
    for i in range(12):
        a = TAU * i / 12
        q = t * (2.2 if i % 3 == 0 else 1.2)
        o.r(cx + r * 0.84 * math.sin(a) - q, cy - r * 0.84 * math.cos(a) - q, 2 * q, 2 * q, o.accent if i % 3 == 0 and o.skin != "one bit" else o.ink)
    T = anim.t()
    m0 = o.rng.uniform(0, 1)
    m_ = m0 if T is None else m0 + T
    for a, L, wd, c in ((m_ / 12 + 0.8, 0.5, 2.4, o.ink), (m_, 0.72, 1.7, o.ink), (0.62 if T is None else 0.62 + math.floor(T * anim.per_loop(10) * 60 + 1e-6) / 60 * 1.0, 0.78, 0.7, "#E8323A" if o.skin not in ("one bit", "amber") else o.ink)):
        o.doc.add(o.L, Shape(polygon([(cx, cy), (cx + r * L * math.sin(TAU * a), cy - r * L * math.cos(TAU * a))], closed=False), stroke=c, width=t * wd, cap="round"))
    o.doc.add(o.L, Shape(circle(cx, cy, t * 2.2), fill=o.ink))


def w_cat(o, x, y, w, h):
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["CAT.EXE", "PET.EXE", "FRIEND"]))
    sky = {"one bit": "#FFFFFF", "amber": o.field}.get(o.skin) or rng.choice(["#BFE4F6", "#FFD9E6", "#FFE9B0", "#CFEFD8"])
    o.bevel(X + t, Y + t, W - 2 * t, H - 2 * t, False, sky)
    fl = {"one bit": o.ink, "amber": "#7A5400"}.get(o.skin) or mix(sky, "#5A3A4A", 0.35)
    o.r(X + 3 * t, Y + H * 0.8, W - 6 * t, H * 0.2 - 3.5 * t, fl)
    T = anim.t()
    f = 0 if T is None else int((T * anim.per_loop(1.6)) % 1 > 0.6)
    s = min(W, H) * 0.66
    o.sprite("cat", X + W * 0.46, Y + H * 0.86 - s / 2, s, f)
    p = 0.5 if T is None else (T * anim.per_loop(2.5)) % 1
    o.sprite("heart", X + W * 0.76, Y + H * (0.42 - 0.2 * p), s * 0.2 * (0.7 + 0.3 * p))
    o.text(rng.choice(["mrow", "feed me", "zzz", "hello"]), X + W * 0.64, Y + H * 0.13, min(o.m * 0.015, W * 0.05), W * 0.3, "#3A2440" if o.skin not in ("one bit", "amber") else o.ink)


def w_mix(o, x, y, w, h):
    """Sliders and ticks."""
    rng, t = o.rng, o.t
    X, Y, W, H = o.win(x, y, w, h, rng.choice(["SETTINGS", "CONTROL", "MOOD.EXE"]))
    L = rng.sample(["Volume", "Joy", "Focus", "Bass", "Chaos", "Sleep", "Snacks", "Sparkle"], 3)
    cap = min(o.m * 0.0145, H * 0.1)
    n = 3
    for i, s in enumerate(L):
        yy = Y + H * (0.14 + 0.2 * i)
        o.text(s, X + W * 0.05, yy, cap, W * 0.3)
        a, b = X + W * 0.38, W * 0.55
        o.bevel(a, yy - t * 1.5, b, t * 3, False, t=t * 0.7)
        k = rng.uniform(0.15, 0.9)
        q = rng.random()                                                      # (drawn for the still picture too: the video has to be of the same page)
        k = min(0.95, max(0.05, k + 0.3 * (anim.wave(anim.per_loop(3 + i), q) - math.sin(TAU * q)))) if anim.t() is not None else k
        o.bevel(a + b * k - t * 3, yy - H * 0.06, t * 6, H * 0.12)
    for i, s in enumerate(rng.sample(["Stars", "Sound", "Magic", "Nap mode", "Cats"], 2)):
        xx, yy = X + W * (0.05 + 0.47 * i), Y + H * 0.8
        q = cap * 1.7
        o.bevel(xx, yy - q / 2, q, q, False, t=t * 0.8)
        if i == 0 or _on(2.2):
            o.doc.add(o.L, Shape(polygon([(xx + q * 0.24, yy), (xx + q * 0.43, yy + q * 0.22), (xx + q * 0.78, yy - q * 0.24)], closed=False), stroke=o.ink, width=t * 1.2))
        o.text(s, xx + q * 1.4, yy, cap, W * 0.34)


def w_keys(o, x, y, w, h):
    """Loose buttons."""
    n = 3 if w < o.m * 0.42 else 4
    g = o.m * 0.012
    L = o.rng.sample(["OK", "CANCEL", "YES", "NO", "HELP", "START", "PLAY", "RETRY"], n)
    for i, s in enumerate(L):
        o.key(x + i * (w + g) / n, y, (w - g * (n - 1)) / n, h, s)


def w_icons(o, x, y, w, h):
    """Loose pictures with their names."""
    n = max(3, round(w / (h * 0.95)))
    K = o.rng.sample(["folder", "disk", "mail", "ghost", "cup", "star", "heart", "disc", "bin", "bomb"], min(n, 10))
    names = {"folder": "FILES", "disk": "SAVE", "mail": "MAIL", "ghost": "BOO", "cup": "BREAK", "star": "BEST", "heart": "LOVE", "disc": "MUSIC", "bin": "TRASH", "bomb": "OOPS"}
    c = "#FFFFFF" if luminance(o.bg) < 0.3 else "#1A1230"
    if o.skin == "amber":
        c = o.ink
    for i, k in enumerate(K):
        cx = x + w * (i + 0.5) / len(K)
        hop = 0.0 if anim.t() is None else -h * 0.07 * max(0.0, anim.wave(anim.per_loop(1.6), i / len(K)))
        o.sprite(k, cx, y + h * 0.36 + hop, h * 0.66)
        o.text(names[k], cx, y + h * 0.87, min(h * 0.12, o.m * 0.0155), w / len(K) * 0.94, c, True)


#      height as a share of the width: least and most, how often
WINDOWS = {"pic": (w_pic, 0.62, 1.0, 5), "notes": (w_notes, 0.55, 0.9, 2), "say": (w_say, 0.44, 0.54, 3), "load": (w_load, 0.4, 0.48, 2), "play": (w_play, 0.5, 0.62, 1.6), "calc": (w_calc, 0.95, 1.25, 1), "paint": (w_paint, 0.7, 0.95, 1.2), "chat": (w_chat, 0.7, 0.95, 1.3), "snake": (w_snake, 0.65, 0.9, 1.1),
           "mines": (w_mines, 0.95, 1.2, 1), "term": (w_term, 0.6, 0.85, 1.4), "files": (w_files, 0.65, 1.0, 1.2), "clock": (w_clock, 0.85, 1.05, 0.8), "cat": (w_cat, 0.7, 0.9, 1), "mix": (w_mix, 0.48, 0.62, 1), "keys": (w_keys, 0.12, 0.15, 1.2), "icons": (w_icons, 0.26, 0.32, 1.4)}


def _marks(o, g, cx, cy, s, c, L):
    """The signs on a player's buttons."""
    tri = lambda a, k: o.doc.add(L, Shape(polygon([(cx + a, cy - s), (cx + a, cy + s), (cx + a + k * s * 1.5, cy)]), fill=c))
    if g == "play":
        tri(-s * 0.7, 1)
    elif g == "next":
        tri(-s * 0.9, 1)
        o.r(cx + s * 0.62, cy - s, s * 0.4, 2 * s, c, L)
    elif g == "back":
        tri(s * 0.9, -1)
        o.r(cx - s * 1.02, cy - s, s * 0.4, 2 * s, c, L)
    elif g == "pause":
        o.r(cx - s * 0.75, cy - s, s * 0.5, 2 * s, c, L)
        o.r(cx + s * 0.25, cy - s, s * 0.5, 2 * s, c, L)
    else:
        o.r(cx - s * 0.85, cy - s * 0.85, s * 1.7, s * 1.7, c, L)


ARROW = ["o...........", "oo..........", "owo.........", "owwo........", "owwwo.......", "owwwwo......", "owwwwwo.....", "owwwwwwo....", "owwwwwwwo...", "owwwwwwwwo..", "owwwwwwwwwo.", "owwwwwwooooo", "owwwowwo....", "owwoowwo....", "owo..owwo...", "oo...owwo...", "o.....owwo..", "......owwo..", ".......oo..."]


def pointer(o, x, y):
    pixel_arrow(o.doc, "Pointer", x, y, o.m * 0.0042)


def pixel_arrow(doc, layer, x, y, px):
    """The old arrow, square by square; it moves from square to square too."""
    A = np.array([[{"o": 0, "w": 1}.get(c, -1) for c in r] for r in ARROW])
    blit(doc, layer, A, round(x / px) * px, round(y / px) * px, px, ["#000000", "#FFFFFF"])


def tour(stops):
    """Where the pointer is on its way from place to place, and the place it is pressing now (or None)."""
    T = anim.t()
    if T is None or len(stops) < 2:
        return stops[0], None
    q = T * len(stops)
    i, f = int(q) % len(stops), q % 1
    A, B = stops[i], stops[(i + 1) % len(stops)]
    if f < 0.35:                                                              # it rests, and presses
        return A, i if 0.1 < f < 0.24 else None
    e = (f - 0.35) / 0.65
    e = e * e * (3 - 2 * e)
    bow = math.sin(e * math.pi) * 0.12
    return (A[0] + (B[0] - A[0]) * e - (B[1] - A[1]) * bow, A[1] + (B[1] - A[1]) * e + (B[0] - A[0]) * bow), None


def finish(o, still=1):
    """The buttons and the pointer, which goes from one to the next and presses them."""
    big = [i for i, k in enumerate(o.keys) if k[2] > o.m * 0.05]
    stops = o.rng.sample(big, min(4, len(big))) if big else []
    down, at = None, None
    if stops:
        at, k = tour([(o.keys[i][0] + o.keys[i][2] * 0.6, o.keys[i][1] + o.keys[i][3] * 0.6) for i in stops])
        down = stops[k] if k is not None else None
    for i, (x, y, w, h, label, cap, mark) in enumerate(o.keys):
        p = i == down
        L = "Buttons"
        if o.skin in ("one bit", "amber"):
            o.bevel(x, y, w, h, True, o.ink if p else o.face, L=L)
        else:
            o.bevel(x, y, w, h, not p, o.face, L=L)
        d = o.t * 0.9 if p else 0
        c = o.face if p and o.skin in ("one bit", "amber") else o.ink
        if label:
            o.text(label, x + w / 2 + d, y + h / 2 + d, cap or min(h * 0.42, o.m * 0.0165), w * 0.84, c, True, L)
        if mark:
            _marks(o, mark, x + w / 2 + d, y + h / 2 + d, min(w, h) * 0.2, c, L)
    if at and still:
        pointer(o, *at)


def _bag(o):
    B = {}

    def take(name, things):
        if not B.get(name):
            B[name] = o.rng.sample(things, len(things))
        return B[name].pop()
    return take


def os_windows(rng, W, H, pal=None):
    skin = rng.choice(["classic", "classic", "bubblegum", "bubblegum", "mint", "one bit", "night", "night", "amber", "butter", "sky", "sky"])
    o = Desk(rng, W, H, skin)
    o.bag = _bag(o)
    A = W / H
    n = rng.choice([3, 4, 4]) if 1.2 < A < 2 else 2 if A < 0.85 else 3 if A <= 1.2 else round(A * 2.2)
    g, M = o.m * 0.026, o.m * 0.036
    cw = (W - 2 * M - (n - 1) * g) / n
    pets = rng.random() < 0.1                                                 # the cat is a rare guest
    used, first = [], ["pic", "play", "chat", "term", "paint", "snake", "files"]
    rng.shuffle(first)
    for c in range(n):
        for tries in range(200):                                              # a column of windows that fills the page from top to foot
            left, col = H - 2 * M, []
            names = [k for k in WINDOWS if k != "cat" or pets]
            while left > cw * 0.1 and len(col) < 9:
                w_ = [WINDOWS[k][3] / (1 + 3 * used.count(k) + (6 if k in col else 0)) if (used + col).count(k) < {"pic": 4, "say": 3, "load": 2, "notes": 2, "chat": 2, "files": 2, "keys": 2, "term": 2}.get(k, 1) else 1e-9 for k in names]
                k = first[c % len(first)] if not col and tries < 60 else rng.choices(names, w_)[0]
                col.append(k)
                left -= cw * WINDOWS[k][1] + g
            lo, hi = sum(cw * WINDOWS[k][1] for k in col), sum(cw * WINDOWS[k][2] for k in col)
            room = H - 2 * M - g * (len(col) - 1)
            if lo <= room <= hi and len(set(col)) == len(col) and not (col[0] in ("keys",) or {"keys", "icons"} <= set(col)):
                break
        f = min(1.6, max(0.0, (room - lo) / max(1e-6, hi - lo)))
        hs = [cw * (WINDOWS[k][1] + f * (WINDOWS[k][2] - WINDOWS[k][1])) for k in col]
        z = room / sum(hs)
        order = list(zip(col, hs))
        rng.shuffle(order)
        used += col
        y = M
        for k, h in order:
            WINDOWS[k][0](o, M + c * (cw + g), y, cw, h * z)
            y += h * z + g
    finish(o)
    nm = NAMES[skin]
    title = rng.choice([f"Retro Computer Windows Set In {nm}, Old Interface Pop Ups, Player, Notes, Chat, Game And Pixel Art, 90s Desktop UI Collection", f"{nm} Vintage Computer Interface Collage With Small Program Windows, Dialog Boxes, Icons And Buttons, Y2K Pixel Aesthetic"])
    inf = _info("os_windows", f"{nm} Retro Computer Windows", ["retro ui kit", "computer windows", "pop up"], _tags(["ui kit", "set", "y2k", "pixel art", "vaporwave", "dither", "nostalgic", "collection", nm.lower()]), [o.bg, o.bar[0], o.face], o.bg, title,
                [f"{nm} Retro Computer Windows Set", "90s Computer Interface Collection", "Retro UI Kit"], "A page of small retro computer programs.", kind="ornament", key="object")
    inf["own_page"] = True
    return o.doc, inf


STYLES = {"os_windows": "Retro computer windows, many programs (8 color themes)"}
GENERATORS = {"os_windows": os_windows}
