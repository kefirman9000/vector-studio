"""Original line-icon library (24x24 grid) and icon-sheet generator.

All icons are generic everyday symbols drawn from scratch - no brands, logos
or trademarked marks.
"""
import math
import re

from .core import Doc, Shape, Path, circle, rounded_rect, polygon, regular_polygon, star, shade, contrast, mix
from .params import get, S, items

_TOK = re.compile(r"[MLHVCZ]|-?\d*\.?\d+")


def P(d):
    """Parse an absolute SVG path subset (M L H V C Z)."""
    toks = _TOK.findall(d)
    p = Path()
    i = 0
    cmd = None
    x = y = 0.0
    while i < len(toks):
        t = toks[i]
        if t in "MLHVCZ":
            cmd = t
            i += 1
            if cmd == "Z":
                p.Z()
                continue
        def num():
            nonlocal i
            v = float(toks[i]); i += 1; return v
        if cmd == "M":
            x, y = num(), num(); p.M(x, y); cmd = "L"
        elif cmd == "L":
            x, y = num(), num(); p.L(x, y)
        elif cmd == "H":
            x = num(); p.L(x, y)
        elif cmd == "V":
            y = num(); p.L(x, y)
        elif cmd == "C":
            a = [num() for _ in range(6)]; p.C(*a); x, y = a[4], a[5]
    return p


def C(cx, cy, r, knob=False):
    return ("knob" if knob else "line", circle(cx, cy, r))


def R(x, y, w, h, r):
    return ("line", rounded_rect(x, y, w, h, r))


def L(d):
    return ("line", P(d))


def E(cx, cy, rx, ry):
    from .core import ellipse
    return ("line", ellipse(cx, cy, rx, ry))


def _gear():
    pts = []
    n = 8
    for k in range(n):
        a = k * math.tau / n
        for da, rr in ((-0.2, 6.6), (-0.12, 9), (0.12, 9), (0.2, 6.6)):
            pts.append((12 + rr * math.cos(a + da), 12 + rr * math.sin(a + da)))
    return [("line", polygon(pts)), C(12, 12, 3)]


def _sun():
    out = [C(12, 12, 4)]
    for k in range(8):
        a = k * math.tau / 8
        out.append(("line", polygon([(12 + 6.8 * math.cos(a), 12 + 6.8 * math.sin(a)),
                                     (12 + 9.3 * math.cos(a), 12 + 9.3 * math.sin(a))], closed=False)))
    return out


def _snow():
    out = []
    for k in range(3):
        a = k * math.pi / 3 + math.pi / 2
        out.append(("line", polygon([(12 + 9 * math.cos(a), 12 + 9 * math.sin(a)),
                                     (12 - 9 * math.cos(a), 12 - 9 * math.sin(a))], closed=False)))
        for sgn in (1, -1):
            bx, by = 12 + sgn * 6 * math.cos(a), 12 + sgn * 6 * math.sin(a)
            for d in (0.7, -0.7):
                b = a + (0 if sgn > 0 else math.pi) + math.pi + d
                out.append(("line", polygon([(bx, by), (bx + 2.6 * math.cos(b), by + 2.6 * math.sin(b))], closed=False)))
    return out


def _star():
    return [("line", star(12, 12.6, 9.5, 4.2, 5))]


def _flower():
    out = []
    for k in range(5):
        a = -math.pi / 2 + k * math.tau / 5
        out.append(C(12 + 3.4 * math.cos(a), 8.5 + 3.4 * math.sin(a), 2.3))
    out.append(C(12, 8.5, 1.6, knob=True))
    out.append(L("M12 13 V21.5"))
    out.append(L("M12 18 C10.5 15.8 8 15.6 6.8 16.6 C8 18.3 10.4 18.8 12 18"))
    return out


CLOUD = "M7 18 H17.5 C19.9 18 21.5 16.3 21.5 14.2 C21.5 12.1 19.9 10.5 17.8 10.5 C17.3 7.4 14.9 5.5 12 5.5 C9.1 5.5 6.9 7.5 6.5 10.2 C4.2 10.5 2.5 12.2 2.5 14.3 C2.5 16.4 4.4 18 7 18 Z"
CLOUD_UP = "M7 15 H17.5 C19.9 15 21.5 13.3 21.5 11.2 C21.5 9.1 19.9 7.5 17.8 7.5 C17.3 4.4 14.9 2.5 12 2.5 C9.1 2.5 6.9 4.5 6.5 7.2 C4.2 7.5 2.5 9.2 2.5 11.3 C2.5 13.4 4.4 15 7 15 Z"

ICONS = {
    "home": ["home", "house"], "search": ["search", "magnifier"], "user": ["user", "profile"],
    "mail": ["mail", "envelope"], "bell": ["bell", "notification"], "lock": ["lock", "padlock"],
    "gear": ["settings", "gear"], "heart": ["heart", "love"], "star": ["star", "favorite"],
    "trash": ["trash", "delete"], "download": ["download", "arrow"], "chat": ["chat", "message"],
    "calendar": ["calendar", "date"], "clock": ["clock", "time"], "file": ["document", "file"],
    "folder": ["folder", "archive"], "cart": ["shopping cart", "cart"], "bag": ["shopping bag", "bag"],
    "tag": ["price tag", "label"], "card": ["credit card", "payment"], "gift": ["gift", "present"],
    "truck": ["delivery truck", "shipping"], "shield": ["shield", "protection"], "sun": ["sun", "sunny"],
    "moon": ["moon", "night"], "cloud": ["cloud", "cloudy"], "rain": ["rain", "rainy"],
    "drop": ["drop", "water"], "umbrella": ["umbrella", "rain protection"], "thermo": ["thermometer", "temperature"],
    "wind": ["wind", "windy"], "snow": ["snowflake", "snow"], "bolt": ["lightning", "energy"],
    "briefcase": ["briefcase", "business"], "chart": ["bar chart", "statistics"], "phone": ["phone", "call"],
    "target": ["target", "goal"], "bulb": ["light bulb", "idea"], "globe": ["globe", "world"],
    "leaf": ["leaf", "eco"], "tree": ["tree", "forest"], "flower": ["flower", "spring"],
    "coffee": ["coffee cup", "hot drink"], "music": ["music note", "melody"], "camera": ["camera", "photo"],
    "pin": ["location pin", "map marker"], "flag": ["flag", "milestone"], "dumbbell": ["dumbbell", "fitness"],
    "key": ["key", "access"], "eye": ["eye", "view"], "check": ["check mark", "approved"],
    "wifi": ["wireless signal", "connection"], "battery": ["battery", "charge"], "sliders": ["sliders", "controls"],
    "plane": ["airplane", "flight"], "suitcase": ["suitcase", "luggage"], "map": ["map", "navigation"],
    "compass": ["compass", "direction"], "ticket": ["ticket", "admission"], "mountain": ["mountain", "adventure"],
    "book": ["book", "reading"], "gradcap": ["graduation cap", "education"], "pencil": ["pencil", "edit"],
    "wallet": ["wallet", "money"], "coins": ["coins", "savings"], "bank": ["bank", "finance"],
    "trend": ["growth chart", "profit"], "percent": ["percent", "discount"], "forkknife": ["fork and knife", "restaurant"],
    "pizza": ["pizza slice", "fast food"], "bowl": ["soup bowl", "meal"], "cake": ["cake", "dessert"],
    "medcross": ["medical cross", "first aid"], "pill": ["pill", "medicine"], "pulse": ["heartbeat", "pulse"],
    "laptop": ["laptop", "computer"], "monitor": ["monitor", "screen"], "link": ["link", "chain"],
    "cloudup": ["cloud upload", "cloud storage"], "code": ["code", "programming"], "car": ["car", "vehicle"],
    "chip": ["microchip", "processor"], "server": ["server", "data center"], "database": ["database", "storage"],
    "sparkle": ["sparkle", "ai magic"], "wand": ["magic wand", "automation"], "brain": ["brain", "mind"],
    "mitten": ["mitten", "glove"], "passport": ["passport", "travel document"], "recycle": ["recycle", "recycling"],
    "robot": ["robot", "artificial intelligence"], "trophy": ["trophy", "winner"], "medal": ["medal", "award"],
    "ball": ["ball", "sport"], "stopwatch": ["stopwatch", "timer"], "building": ["building", "office"],
    "sofa": ["sofa", "living room"], "bed": ["bed", "bedroom"], "door": ["door", "entrance"],
    "headphones": ["headphones", "audio"], "mic": ["microphone", "podcast"], "play": ["play button", "video"],
    "volume": ["speaker", "sound"], "arrowright": ["arrow right", "next"], "arrowup": ["arrow up right", "external link"],
    "refresh": ["refresh", "reload"], "undo": ["undo", "back"], "cursor": ["cursor", "pointer"], "menu": ["menu", "hamburger menu"],
    "close": ["close", "cancel"], "plus": ["plus", "add"], "share": ["share", "send"], "filter": ["filter", "funnel"],
    "grid": ["grid view", "layout"], "bookmark": ["bookmark", "save"], "fingerprint": ["fingerprint", "biometric"], "nodes": ["network", "connections"],
    "token": ["crypto token", "cryptocurrency"], "nodes": ["blockchain", "network"], "mining": ["crypto mining", "pickaxe"],
    "candles": ["candlestick chart", "trading"], "vault": ["safe vault", "security"], "qr": ["qr code", "scan"],
    "rocket": ["rocket", "launch"], "nft": ["nft", "digital art"], "ledger": ["ledger", "transactions"],
    "dollar": ["dollar coin", "money"], "piggy": ["piggy bank", "savings"], "calculator": ["calculator", "accounting"],
    "bug": ["bug", "malware"], "alert": ["warning", "alert"], "cloudlock": ["cloud security", "secure cloud"],
    "password": ["password", "login"], "shieldlock": ["shield lock", "data protection"], "virus": ["virus", "threat"],
    "exchange": ["currency exchange", "transfer"], "receipt": ["receipt", "invoice"], "handcoin": ["payment", "investment"],
}


def icon(name):
    if name.startswith("m:"):
        from .seasons import MOTIF_BY_NAME
        parts, _ = MOTIF_BY_NAME[name[2:]](0)
        out = []
        for role, p in parts:
            x0, y0, x1, y1 = p.bbox()
            if max(x1 - x0, y1 - y0) < 0.13:   # tiny dots read better as small knobs
                out.append(("knob", p.scale(20).translate(12, 12)))
            else:
                out.append(("line", p.scale(20).translate(12, 12)))
        return out
    d = {
        "home": [L("M3 11 L12 3.5 L21 11"), L("M5.5 9.5 V20.5 H18.5 V9.5"), L("M10 20.5 V14.5 H14 V20.5")],
        "search": [C(10.5, 10.5, 6.5), L("M15.5 15.5 L21 21")],
        "user": [C(12, 8, 4), L("M4 21 C4 16.6 7.6 14 12 14 C16.4 14 20 16.6 20 21")],
        "mail": [R(3, 5, 18, 14, 1.8), L("M3.5 6.5 L12 13 L20.5 6.5")],
        "bell": [L("M6 16 V11 C6 7.7 8.7 5 12 5 C15.3 5 18 7.7 18 11 V16 L19.5 18 H4.5 Z"),
                 L("M10 20.5 C10.5 21.3 11.2 21.7 12 21.7 C12.8 21.7 13.5 21.3 14 20.5"), L("M12 3 V5")],
        "lock": [R(5, 10.5, 14, 10, 1.8), L("M8 10.5 V7.5 C8 5.3 9.8 3.5 12 3.5 C14.2 3.5 16 5.3 16 7.5 V10.5"), L("M12 14.5 V16.5")],
        "gear": _gear(),
        "heart": [L("M12 20 C12 20 3 14 3 8.5 C3 5.5 5.5 3.5 8 3.5 C9.8 3.5 11.2 4.6 12 6 C12.8 4.6 14.2 3.5 16 3.5 C18.5 3.5 21 5.5 21 8.5 C21 14 12 20 12 20 Z")],
        "star": _star(),
        "trash": [L("M4 6.5 H20"), L("M9 6.5 V4 H15 V6.5"), L("M6 6.5 L7 21 H17 L18 6.5"), L("M10 10.5 V17"), L("M14 10.5 V17")],
        "download": [L("M12 3.5 V15"), L("M7 10.5 L12 15.5 L17 10.5"), L("M4 20 H20")],
        "chat": [L("M4 5.5 H20 V16 H11 L6.5 19.5 V16 H4 Z"), L("M8 9.5 H16"), L("M8 12.5 H13")],
        "calendar": [R(3.5, 5, 17, 15.5, 2), L("M3.5 10 H20.5"), L("M8 3 V7"), L("M16 3 V7")],
        "clock": [C(12, 12, 9), L("M12 7 V12 L15.5 14")],
        "file": [L("M6 2.5 H14 L19 7.5 V21.5 H6 Z"), L("M14 2.5 V7.5 H19"), L("M9 13 H16"), L("M9 17 H16")],
        "folder": [L("M2.5 5 H9.5 L11.5 7.5 H21.5 V19.5 H2.5 Z"), L("M2.5 10.5 H21.5")],
        "cart": [L("M2.5 4 H5.5 L8 15.5 H18.5 L20.5 7.5 H6.5"), C(9.5, 19.5, 1.5), C(17, 19.5, 1.5)],
        "bag": [L("M5 8 H19 L18 21 H6 Z"), L("M9 10 V7 C9 5.3 10.3 4 12 4 C13.7 4 15 5.3 15 7 V10")],
        "tag": [L("M3.5 3.5 H11.5 L20.5 12.5 L12.5 20.5 L3.5 11.5 Z"), C(8, 8, 1.5)],
        "card": [R(2.5, 5.5, 19, 13, 2), L("M2.5 9.5 H21.5"), L("M6 15 H10")],
        "gift": [R(3.5, 8.5, 17, 4, 1), L("M5 12.5 V20.5 H19 V12.5"), L("M12 8.5 V20.5"),
                 L("M12 8.5 C10 8.5 7 8 7 5.8 C7 4.5 8.2 3.8 9.3 4.3 C10.8 5 12 8.5 12 8.5 C12 8.5 13.2 5 14.7 4.3 C15.8 3.8 17 4.5 17 5.8 C17 8 14 8.5 12 8.5")],
        "truck": [L("M2.5 6.5 H14.5 V16.5 H2.5 Z"), L("M14.5 10 H18.5 L21.5 13.5 V16.5 H14.5"), C(7, 18, 2, True), C(17.5, 18, 2, True)],
        "shield": [L("M12 2.5 L19.5 5.5 V11 C19.5 15.8 16.4 19.6 12 21.5 C7.6 19.6 4.5 15.8 4.5 11 V5.5 Z"), L("M8.5 12 L11 14.5 L15.5 9.5")],
        "sun": _sun(),
        "moon": [L("M20 14.5 C18.9 15 17.7 15.3 16.5 15.3 C12 15.3 8.5 11.8 8.5 7.3 C8.5 6.1 8.8 4.9 9.3 3.8 C5.6 5 3 8.5 3 12.5 C3 17.5 7 21.5 12 21.5 C15.7 21.5 18.9 18.6 20 14.5 Z")],
        "cloud": [L(CLOUD)],
        "rain": [L(CLOUD_UP), L("M8 18 L7 21"), L("M12 18 L11 21"), L("M16 18 L15 21")],
        "drop": [L("M12 3 C12 3 5.5 10 5.5 14.5 C5.5 18.1 8.4 21 12 21 C15.6 21 18.5 18.1 18.5 14.5 C18.5 10 12 3 12 3 Z")],
        "umbrella": [L("M2.5 12 C2.5 6.8 6.8 3 12 3 C17.2 3 21.5 6.8 21.5 12 Z"), L("M12 12 V19 C12 20.4 13.1 21.5 14.5 21.5 C15.6 21.5 16.5 20.7 16.5 19.6")],
        "thermo": [L("M10 14 V5 C10 3.9 10.9 3 12 3 C13.1 3 14 3.9 14 5 V14 C15.2 14.7 16 16 16 17.5 C16 19.7 14.2 21.5 12 21.5 C9.8 21.5 8 19.7 8 17.5 C8 16 8.8 14.7 10 14 Z"), L("M12 9 V17.5")],
        "wind": [L("M3 9 H14 C15.9 9 17 7.8 17 6.4 C17 5 15.9 4 14.6 4 C13.4 4 12.5 4.9 12.4 6"),
                 L("M3 13 H18.5 C20.2 13 21.5 14.2 21.5 15.8 C21.5 17.3 20.3 18.5 18.8 18.5 C17.6 18.5 16.6 17.6 16.5 16.5"), L("M3 17 H11")],
        "snow": _snow(),
        "bolt": [L("M13 2.5 L5 13.5 H11 L10 21.5 L19 10 H13 Z")],
        "briefcase": [R(3, 7.5, 18, 13, 2), L("M8.5 7.5 V5 H15.5 V7.5"), L("M3 13 H21")],
        "chart": [L("M3.5 3.5 V20.5 H20.5"), L("M7.5 16.5 V12"), L("M12 16.5 V8"), L("M16.5 16.5 V10.5")],
        "phone": [L("M6.6 3.5 L9.2 3.6 L10.5 7.6 L8.7 9.1 C9.8 11.6 12.4 14.2 14.9 15.3 L16.4 13.5 L20.4 14.8 L20.5 17.4 C20.5 19 19.2 20.5 17.5 20.5 C10.3 20.1 3.9 13.7 3.5 6.5 C3.5 4.8 5 3.5 6.6 3.5 Z")],
        "target": [C(12, 12, 9), C(12, 12, 5.5), C(12, 12, 2)],
        "bulb": [L("M9 17.5 H15"), L("M9.5 20.5 H14.5"), L("M9 17.5 C9 15.5 6 13.5 6 9.5 C6 6.2 8.7 3.5 12 3.5 C15.3 3.5 18 6.2 18 9.5 C18 13.5 15 15.5 15 17.5")],
        "globe": [C(12, 12, 9), L("M3 12 H21"), L("M12 3 C9.5 5.5 8.3 8.7 8.3 12 C8.3 15.3 9.5 18.5 12 21 C14.5 18.5 15.7 15.3 15.7 12 C15.7 8.7 14.5 5.5 12 3 Z")],
        "leaf": [L("M5 19 C5 10 10 4.5 20 4 C19.5 14 14 19 5 19 Z"), L("M5 19 L13 11")],
        "tree": [L("M12 2.5 L5 12 H8.5 L4 18 H20 L15.5 12 H19 Z"), L("M12 18 V22")],
        "flower": _flower(),
        "coffee": [L("M4.5 8.5 H16.5 V14 C16.5 17.6 14 20.5 10.5 20.5 C7 20.5 4.5 17.6 4.5 14 Z"),
                   L("M16.5 10 H18 C19.4 10 20.5 11.1 20.5 12.5 C20.5 13.9 19.4 15 18 15 H16.3"),
                   L("M8 3 C7.4 4 8.6 5 8 6"), L("M12 3 C11.4 4 12.6 5 12 6")],
        "music": [L("M9 18 V5 L20 3 V16"), C(6.5, 18, 2.5, True), C(17.5, 16, 2.5, True)],
        "camera": [L("M3 8 H7 L8.7 5.5 H15.3 L17 8 H21 V19 H3 Z"), C(12, 13, 3.5)],
        "pin": [L("M12 21.5 C12 21.5 5 14.5 5 9.5 C5 5.6 8.1 2.5 12 2.5 C15.9 2.5 19 5.6 19 9.5 C19 14.5 12 21.5 12 21.5 Z"), C(12, 9.5, 2.5)],
        "flag": [L("M5 21.5 V3.5"), L("M5 4 H18 L15.5 8.5 L18 13 H5")],
        "dumbbell": [L("M6.5 7 V17"), L("M17.5 7 V17"), L("M3.5 9.5 V14.5"), L("M20.5 9.5 V14.5"), L("M6.5 12 H17.5")],
        "key": [C(7.5, 15.5, 4), L("M10.4 12.6 L20 3"), L("M16.5 6.5 L19 9"), L("M14 9 L16 11")],
        "eye": [L("M2 12 C4.5 7.5 8 5.5 12 5.5 C16 5.5 19.5 7.5 22 12 C19.5 16.5 16 18.5 12 18.5 C8 18.5 4.5 16.5 2 12 Z"), C(12, 12, 3)],
        "check": [C(12, 12, 9), L("M8 12.5 L11 15.5 L16.5 9.5")],
        "wifi": [L("M2.5 9 C8 4 16 4 21.5 9"), L("M5.5 12.5 C9.3 9 14.7 9 18.5 12.5"), L("M8.7 15.8 C10.6 14.2 13.4 14.2 15.3 15.8"), C(12, 19, 0.6)],
        "battery": [R(2.5, 7.5, 17, 9, 2), L("M21.5 10.5 V13.5"), L("M5.5 10.5 V13.5"), L("M8.5 10.5 V13.5")],
        "sliders": [L("M4 6 H20"), L("M4 12 H20"), L("M4 18 H20"), C(9, 6, 2, True), C(15, 12, 2, True), C(7, 18, 2, True)],
        "plane": [L("M21 16 L13 11 V5 C13 3.9 12.6 3 12 3 C11.4 3 11 3.9 11 5 V11 L3 16 V18 L11 15.5 V19.5 L8.5 21 V22 L12 21 L15.5 22 V21 L13 19.5 V15.5 L21 18 Z")],
        "suitcase": [R(3.5, 7, 17, 13, 2), L("M8.5 7 V4.5 H15.5 V7"), L("M8 7 V20"), L("M16 7 V20")],
        "map": [L("M3 6 L9 3.5 L15 6 L21 3.5 V18 L15 20.5 L9 18 L3 20.5 Z"), L("M9 3.5 V18"), L("M15 6 V20.5")],
        "compass": [C(12, 12, 9), L("M15.5 8.5 L13.5 13.5 L8.5 15.5 L10.5 10.5 Z")],
        "ticket": [L("M3 7 H21 V10 C19.9 10 19 10.9 19 12 C19 13.1 19.9 14 21 14 V17 H3 V14 C4.1 14 5 13.1 5 12 C5 10.9 4.1 10 3 10 Z"),
                   L("M14 7 V9"), L("M14 11 V13"), L("M14 15 V17")],
        "mountain": [L("M2.5 19.5 L9 8 L13 14.5 L15.5 11 L21.5 19.5 Z"), L("M7.2 11.2 L9 12.5 L10.5 10.6")],
        "book": [L("M12 6.5 C10 5 7 4.5 3.5 5 V18.5 C7 18 10 18.5 12 20 C14 18.5 17 18 20.5 18.5 V5 C17 4.5 14 5 12 6.5 Z"), L("M12 6.5 V20")],
        "gradcap": [L("M2.5 9 L12 4.5 L21.5 9 L12 13.5 Z"), L("M6.5 11 V15.5 C6.5 17 9 18.5 12 18.5 C15 18.5 17.5 17 17.5 15.5 V11"), L("M21.5 9 V14")],
        "pencil": [L("M15.5 4.5 L19.5 8.5 L8.5 19.5 L4 20 L4.5 15.5 Z"), L("M13.5 6.5 L17.5 10.5")],
        "wallet": [R(3, 6.5, 18, 13, 2), L("M21 11 H16.5 C15.4 11 14.5 11.9 14.5 13 C14.5 14.1 15.4 15 16.5 15 H21"), L("M6 6.5 L15.5 3.5 L16.5 6.5")],
        "coins": [E(12, 6.5, 7, 2.5), L("M5 6.5 V10.5 C5 11.9 8.1 13 12 13 C15.9 13 19 11.9 19 10.5 V6.5"),
                  L("M5 10.5 V14.5 C5 15.9 8.1 17 12 17 C15.9 17 19 15.9 19 14.5 V10.5"),
                  L("M5 14.5 V18 C5 19.4 8.1 20.5 12 20.5 C15.9 20.5 19 19.4 19 18 V14.5")],
        "bank": [L("M3 9 L12 4 L21 9 Z"), L("M5.5 9 V17.5"), L("M10 9 V17.5"), L("M14 9 V17.5"), L("M18.5 9 V17.5"), L("M3.5 17.5 H20.5"), L("M2.5 20.5 H21.5")],
        "trend": [L("M3.5 17.5 L9 12 L13 15 L20.5 7.5"), L("M15.5 7.5 H20.5 V12.5"), L("M3.5 20.5 H20.5")],
        "percent": [C(7.5, 7.5, 2.5), C(16.5, 16.5, 2.5), L("M18.5 5.5 L5.5 18.5")],
        "forkknife": [L("M7 3 V21"), L("M4.5 3 V8 C4.5 9.4 5.6 10.5 7 10.5 C8.4 10.5 9.5 9.4 9.5 8 V3"), L("M17 21 V3 C15 3.5 14 6 14 9 V13.5 H17")],
        "pizza": [L("M12 21.5 L3.5 5.5 C8.8 2.8 15.2 2.8 20.5 5.5 Z"), L("M4.6 7.6 C9.2 5.6 14.8 5.6 19.4 7.6"),
                  C(10, 10, 1.2), C(14, 12.5, 1.1), C(11.8, 15.5, 0.9)],
        "bowl": [L("M3 11 H21 C21 16 17 19.5 12 19.5 C7 19.5 3 16 3 11 Z"), L("M8 21.5 H16"), L("M9 8 C9 6.5 10 6 10 4.5"), L("M13.5 8 C13.5 6.5 14.5 6 14.5 4.5")],
        "cake": [R(4, 11, 16, 9.5, 1.5), L("M4 15 C6 16.5 8 13.5 10 15 C12 16.5 14 13.5 16 15 C18 16.5 19 15 20 15"), L("M12 11 V7.5"),
                 L("M12 3.8 C11.2 4.8 11.2 5.9 12 6.4 C12.8 5.9 12.8 4.8 12 3.8 Z")],
        "medcross": [L("M9 3.5 H15 V9 H20.5 V15 H15 V20.5 H9 V15 H3.5 V9 H9 Z")],
        "pill": [L("M10.5 3.9 C12.6 1.8 16 1.8 18.1 3.9 C20.2 6 20.2 9.4 18.1 11.5 L11.5 18.1 C9.4 20.2 6 20.2 3.9 18.1 C1.8 16 1.8 12.6 3.9 10.5 Z"),
                 L("M7.2 7.2 L14.8 14.8")],
        "pulse": [L("M2.5 12 H7 L9 7 L12.5 17 L15 10 L16.5 12 H21.5")],
        "laptop": [R(5, 5, 14, 10, 1.5), L("M2.5 18.5 H21.5 L20 15 H4 Z")],
        "monitor": [R(3, 4, 18, 12, 1.5), L("M9 20 H15"), L("M12 16 V20")],
        "link": [L("M10 14 L14 10"), L("M8.5 11.5 L6.5 13.5 C5 15 5 17.5 6.5 19 C8 20.5 10.5 20.5 12 19 L14 17"),
                 L("M15.5 12.5 L17.5 10.5 C19 9 19 6.5 17.5 5 C16 3.5 13.5 3.5 12 5 L10 7")],
        "cloudup": [L(CLOUD), L("M12 16 V10.5"), L("M9.5 13 L12 10.5 L14.5 13")],
        "code": [L("M8 7 L3 12 L8 17"), L("M16 7 L21 12 L16 17"), L("M14 4.5 L10 19.5")],
        "chip": [R(6, 6, 12, 12, 1.5), R(9, 9, 6, 6, 0.8), L("M9 3 V6"), L("M12 3 V6"), L("M15 3 V6"), L("M9 18 V21"), L("M12 18 V21"),
                 L("M15 18 V21"), L("M3 9 H6"), L("M3 12 H6"), L("M3 15 H6"), L("M18 9 H21"), L("M18 12 H21"), L("M18 15 H21")],
        "server": [R(3.5, 3.5, 17, 7, 1.5), R(3.5, 13.5, 17, 7, 1.5), C(7, 7, 0.6), C(7, 17, 0.6), L("M11 7 H17"), L("M11 17 H17")],
        "database": [E(12, 5.5, 7.5, 2.5), L("M4.5 5.5 V18.5 C4.5 19.9 7.9 21 12 21 C16.1 21 19.5 19.9 19.5 18.5 V5.5"),
                     L("M4.5 12 C4.5 13.4 7.9 14.5 12 14.5 C16.1 14.5 19.5 13.4 19.5 12")],
        "robot": [R(5, 8, 14, 11, 2.5), L("M12 8 V5"), C(12, 4, 1), C(9.5, 13, 1.2), C(14.5, 13, 1.2), L("M9.5 16.5 H14.5"),
                  L("M5 12.5 H3"), L("M19 12.5 H21")],
        "fingerprint": [L("M7.5 19 C6.2 17.2 5.5 15.1 5.5 12.5 C5.5 8.9 8.4 6 12 6 C15.6 6 18.5 8.9 18.5 12.5"),
                        L("M10 20.5 C9 18.8 8.5 16.9 8.5 15 V12.5 C8.5 10.6 10.1 9 12 9 C13.9 9 15.5 10.6 15.5 12.5 V14"),
                        L("M12 12.5 V15 C12 17 12.6 18.8 13.6 20.3"), L("M15.6 17.6 C16 18.6 16.5 19.5 17.2 20.3"),
                        L("M4.5 8.5 C6.2 5.2 8.9 3.5 12 3.5 C15.1 3.5 17.8 5.2 19.5 8.5")],
        "nodes": [C(12, 5, 2), C(5, 18, 2), C(19, 18, 2), C(12, 12.5, 2.2), L("M12 7 V10.3"), L("M10.3 13.9 L6.6 16.8"), L("M13.7 13.9 L17.4 16.8")],
        "trophy": [L("M7 4 H17 V9 C17 11.8 14.8 14 12 14 C9.2 14 7 11.8 7 9 Z"), L("M7 6 H4.5 C4.5 8.5 5.5 10 7.3 10.5"),
                   L("M17 6 H19.5 C19.5 8.5 18.5 10 16.7 10.5"), L("M12 14 V18"), L("M8.5 20.5 H15.5 L14.5 18 H9.5 Z")],
        "medal": [L("M8 3 L10.5 9"), L("M16 3 L13.5 9"), C(12, 14.5, 5.5), C(12, 14.5, 2.5)],
        "ball": [C(12, 12, 9), L("M12 7.5 L15.8 10.3 L14.4 14.8 H9.6 L8.2 10.3 Z"), L("M12 7.5 V3"), L("M15.8 10.3 L20.3 9"),
                 L("M14.4 14.8 L17 19"), L("M9.6 14.8 L7 19"), L("M8.2 10.3 L3.7 9")],
        "stopwatch": [C(12, 13.5, 7.5), L("M12 13.5 V9.5"), L("M10 2.5 H14"), L("M12 2.5 V6"), L("M18.5 7 L20 5.5")],
        "building": [R(5, 3, 14, 18, 1), L("M9 7 H10.5"), L("M13.5 7 H15"), L("M9 11 H10.5"), L("M13.5 11 H15"), L("M9 15 H10.5"),
                     L("M13.5 15 H15"), L("M10.5 21 V18 H13.5 V21")],
        "sofa": [L("M5 11 V8 C5 6.9 5.9 6 7 6 H17 C18.1 6 19 6.9 19 8 V11"), L("M3 11.5 C3 10.7 3.7 10 4.5 10 C5.3 10 6 10.7 6 11.5 V14 H18 V11.5 C18 10.7 18.7 10 19.5 10 C20.3 10 21 10.7 21 11.5 V17 H3 Z"),
                 L("M5 17 V19"), L("M19 17 V19")],
        "bed": [L("M3 6 V19"), L("M3 15 H21 V19"), L("M3 11 H21 V15"), L("M6 11 V9.5 C6 8.7 6.7 8 7.5 8 H10 C10.8 8 11.5 8.7 11.5 9.5 V11")],
        "door": [L("M6 21 V4 C6 3.4 6.4 3 7 3 H17 C17.6 3 18 3.4 18 4 V21"), L("M3.5 21 H20.5"), C(14.5, 12.5, 0.8)],
        "headphones": [L("M4 15 V12 C4 7.6 7.6 4 12 4 C16.4 4 20 7.6 20 12 V15"), R(3.5, 13.5, 4, 7, 1.5), R(16.5, 13.5, 4, 7, 1.5)],
        "mic": [R(9, 3, 6, 11, 3), L("M5.5 11 C5.5 14.6 8.4 17.5 12 17.5 C15.6 17.5 18.5 14.6 18.5 11"), L("M12 17.5 V21"), L("M9 21 H15")],
        "play": [C(12, 12, 9), L("M10 8.5 L15.5 12 L10 15.5 Z")],
        "volume": [L("M4 9.5 H7.5 L12 5.5 V18.5 L7.5 14.5 H4 Z"), L("M15.5 9 C16.5 10 16.5 14 15.5 15"), L("M18 6.5 C20.5 9 20.5 15 18 17.5")],
        "arrowright": [L("M4 12 H20"), L("M14 6 L20 12 L14 18")],
        "arrowup": [L("M7 17 L17 7"), L("M9 7 H17 V15")],
        "refresh": [L("M19.5 12 C19.5 16.1 16.1 19.5 12 19.5 C9.3 19.5 7 18.1 5.6 16"), L("M4.5 12 C4.5 7.9 7.9 4.5 12 4.5 C14.7 4.5 17 5.9 18.4 8"),
                    L("M18.5 4 V8.3 H14.2"), L("M5.5 20 V15.7 H9.8")],
        "undo": [L("M9 6 L4 11 L9 16"), L("M4 11 H14 C17.3 11 20 13.7 20 17 V19")],
        "cursor": [L("M5 3.5 L18.5 12 L12.3 13.4 L9.4 19.5 Z")],
        "menu": [L("M4 6.5 H20"), L("M4 12 H20"), L("M4 17.5 H20")],
        "close": [L("M6 6 L18 18"), L("M18 6 L6 18")],
        "plus": [C(12, 12, 9), L("M12 7.5 V16.5"), L("M7.5 12 H16.5")],
        "share": [C(17.5, 5.5, 2.5), C(6.5, 12, 2.5), C(17.5, 18.5, 2.5), L("M8.7 10.8 L15.3 6.7"), L("M8.7 13.2 L15.3 17.3")],
        "filter": [L("M3.5 5 H20.5 L14 12.5 V19 L10 21 V12.5 Z")],
        "grid": [R(4, 4, 7, 7, 1.2), R(13, 4, 7, 7, 1.2), R(4, 13, 7, 7, 1.2), R(13, 13, 7, 7, 1.2)],
        "bookmark": [L("M6.5 3.5 H17.5 V20.5 L12 16.5 L6.5 20.5 Z")],
        "dollar": [C(12, 12, 9), L("M14.8 9 C14.2 8.2 13.2 7.7 12 7.7 C10.4 7.7 9.3 8.6 9.3 9.8 C9.3 12.4 14.9 11.4 14.9 14.2 C14.9 15.5 13.6 16.4 12 16.4 C10.6 16.4 9.6 15.8 9 15"),
                   L("M12 5.8 V7.7"), L("M12 16.4 V18.2")],
        "piggy": [L("M5 12.5 C5 9 8.1 6.5 12 6.5 C15 6.5 17.3 7.8 18.4 9.8 L20.5 10 V14 L18.6 14.5 C18 15.8 17 16.8 15.8 17.4 V19.5 H13.5 V18 H10.5 V19.5 H8.2 V17.3 C6.2 16.3 5 14.6 5 12.5 Z"),
                  L("M10 6.8 C10 5.3 11.1 4.3 12.5 4.3 C13.9 4.3 15 5.3 15 6.8"), C(16, 11, 0.6), L("M5 12 C3.8 12 3.2 11.2 3.4 10.2")],
        "calculator": [R(5, 2.5, 14, 19, 2), R(7.5, 5, 9, 4, 0.8), C(8.8, 12.5, 0.7), C(12, 12.5, 0.7), C(15.2, 12.5, 0.7),
                       C(8.8, 15.5, 0.7), C(12, 15.5, 0.7), C(15.2, 15.5, 0.7), C(8.8, 18.5, 0.7), L("M12 18.5 H15.2")],
        "bug": [L("M8 10 C8 7.8 9.8 6 12 6 C14.2 6 16 7.8 16 10 V15 C16 17.5 14.2 19.5 12 19.5 C9.8 19.5 8 17.5 8 15 Z"), L("M12 10.5 V19"),
                L("M8 10.5 H16"), L("M10 6.5 L8.5 4"), L("M14 6.5 L15.5 4"), L("M8 12.5 H4.5"), L("M16 12.5 H19.5"),
                L("M8.2 16 L5 18"), L("M15.8 16 L19 18"), L("M8.2 9.5 L5 7.5"), L("M15.8 9.5 L19 7.5")],
        "alert": [L("M12 3.5 L21.5 20 H2.5 Z"), L("M12 9.5 V14"), C(12, 17, 0.6)],
        "cloudlock": [L("M7 18.5 H6.5 C4.3 18.5 2.5 16.7 2.5 14.5 C2.5 12.5 4 10.8 6 10.5 C6.5 7.6 9 5.5 12 5.5 C14.6 5.5 16.8 7.1 17.6 9.4 C19.9 9.7 21.5 11.6 21.5 14 C21.5 16.5 19.5 18.5 17 18.5"),
                      R(9, 14, 6, 6, 1), L("M10.3 14 V12.7 C10.3 11.7 11.1 11 12 11 C12.9 11 13.7 11.7 13.7 12.7 V14")],
        "password": [R(2.5, 7.5, 19, 9, 2), L("M7 10.5 V13.5"), L("M5.7 11.3 L8.3 12.7"), L("M8.3 11.3 L5.7 12.7"),
                     L("M12 10.5 V13.5"), L("M10.7 11.3 L13.3 12.7"), L("M13.3 11.3 L10.7 12.7"), L("M16 13.5 H19")],
        "shieldlock": [L("M12 2.5 L19.5 5.5 V11 C19.5 15.8 16.4 19.6 12 21.5 C7.6 19.6 4.5 15.8 4.5 11 V5.5 Z"), R(9, 11, 6, 5, 1),
                       L("M10.2 11 V9.7 C10.2 8.7 11 8 12 8 C13 8 13.8 8.7 13.8 9.7 V11")],
        "virus": [C(12, 12, 5), C(10.5, 11, 0.8), C(13.5, 13.5, 0.8), L("M12 7 V3.5"), L("M12 17 V20.5"), L("M7 12 H3.5"), L("M17 12 H20.5"),
                  L("M8.5 8.5 L6 6"), L("M15.5 15.5 L18 18"), L("M15.5 8.5 L18 6"), L("M8.5 15.5 L6 18"),
                  C(12, 3, 0.6, True), C(12, 21, 0.6, True), C(3, 12, 0.6, True), C(21, 12, 0.6, True)],
        "exchange": [L("M4 8.5 H18"), L("M14.5 5 L18 8.5 L14.5 12"), L("M20 15.5 H6"), L("M9.5 12 L6 15.5 L9.5 19")],
        "receipt": [L("M5.5 2.5 H18.5 V21.5 L16.3 20 L14.2 21.5 L12 20 L9.8 21.5 L7.7 20 L5.5 21.5 Z"), L("M8.5 7 H15.5"), L("M8.5 10.5 H15.5"),
                    L("M8.5 14 H12.5")],
        "token": [C(12, 12, 9), L("M12 6.5 L16.8 9.25 V14.75 L12 17.5 L7.2 14.75 V9.25 Z"), L("M12 6.5 V12 L16.8 14.75"), L("M12 12 L7.2 14.75")],
        "nodes": [R(2.5, 3.5, 6, 6, 1), R(15.5, 3.5, 6, 6, 1), R(9, 14.5, 6, 6, 1), L("M8.5 6.5 H15.5"), L("M5.5 9.5 L10.5 14.5"), L("M18.5 9.5 L13.5 14.5")],
        "mining": [L("M4 20 L15 9"), L("M8.5 4.5 C12.5 3.8 16.8 5.6 19.5 10.5"), L("M12 6 L18 12"), C(18.5, 18.5, 2.5, True)],
        "candles": [L("M7 3.5 V20.5"), R(5, 7, 4, 8, 0.5), L("M17 3.5 V20.5"), R(15, 5.5, 4, 6, 0.5), L("M12 6 V18"), R(10, 10, 4, 5, 0.5)],
        "vault": [R(3, 3.5, 18, 15, 2), C(12, 11, 4), L("M12 7 V8.2"), L("M12 13.8 V15"), L("M8 11 H9.2"), L("M14.8 11 H16"),
                  L("M6 18.5 V21"), L("M18 18.5 V21")],
        "qr": [R(3.5, 3.5, 6.5, 6.5, 0.8), R(14, 3.5, 6.5, 6.5, 0.8), R(3.5, 14, 6.5, 6.5, 0.8), C(6.75, 6.75, 0.9, True), C(17.25, 6.75, 0.9, True),
               C(6.75, 17.25, 0.9, True), L("M14 14 H16.5 V16.5"), L("M20.5 14 V20.5 H17.5"), L("M14 19 V20.5")],
        "rocket": [L("M12 2.5 C15.5 4.5 17 8.5 16 13.5 L13.8 16.5 H10.2 L8 13.5 C7 8.5 8.5 4.5 12 2.5 Z"), C(12, 9, 1.8),
                   L("M8 13.5 L5 16.5 L6 18.5 L9.5 16.5"), L("M16 13.5 L19 16.5 L18 18.5 L14.5 16.5"), L("M11 19 L12 21.5 L13 19")],
        "nft": [R(3, 3, 18, 18, 2.5), L("M12 7 L16 9.3 V14.7 L12 17 L8 14.7 V9.3 Z"), L("M8 9.3 L12 11.6 L16 9.3"), L("M12 11.6 V17")],
        "ledger": [R(4.5, 2.5, 15, 19, 1.8), L("M8 7 H16"), L("M8 11 H16"), L("M8 15 H12.5"), L("M13.5 15.5 L15 17 L17.5 14")],
        "handcoin": [C(14, 7, 3.8), L("M14 5.3 V8.7"), L("M2.5 14.5 H5.5 V20.5 H2.5"),
                     L("M5.5 15 H9.5 C10.6 15 11.5 15.9 11.5 17 H8.5"), L("M11.5 17 H15 L19.5 14.5 C20.3 14.1 21.2 14.5 21.3 15.4 L15.5 19.5 H5.5")],
        "car": [L("M3 16.5 V12 L5 7 C5.3 6.4 5.9 6 6.6 6 H17.4 C18.1 6 18.7 6.4 19 7 L21 12 V16.5 Z"), L("M3 12 H21"),
                C(7, 16.5, 2, True), C(17, 16.5, 2, True)],
        "sparkle": [L("M11 3 C11.6 7.6 13.4 9.4 18 10 C13.4 10.6 11.6 12.4 11 17 C10.4 12.4 8.6 10.6 4 10 C8.6 9.4 10.4 7.6 11 3 Z"),
                    L("M18.5 15 C18.8 17 19.5 17.7 21.5 18 C19.5 18.3 18.8 19 18.5 21 C18.2 19 17.5 18.3 15.5 18 C17.5 17.7 18.2 17 18.5 15 Z")],
        "wand": [L("M4 20 L15 9"), L("M13.5 7.5 L16.5 10.5"), L("M18 3 V6"), L("M16.5 4.5 H19.5"), L("M20 9 V11"), L("M19 10 H21"),
                 L("M9 3.5 V5.5"), L("M8 4.5 H10")],
        "brain": [L("M12 5 C10.5 3.3 7.5 3.6 7 6 C4.8 6.2 3.6 8.6 4.8 10.4 C3.4 11.8 3.8 14.6 6 15.2 C6.2 17.8 9 19 12 17.6 Z"),
                  L("M12 5 C13.5 3.3 16.5 3.6 17 6 C19.2 6.2 20.4 8.6 19.2 10.4 C20.6 11.8 20.2 14.6 18 15.2 C17.8 17.8 15 19 12 17.6"),
                  L("M12 5 V20.5"), L("M7.5 10 C8.8 10 9.6 10.8 9.6 12"), L("M16.5 10 C15.2 10 14.4 10.8 14.4 12")],
        "mitten": [L("M7 20.5 V12 C7 8 8.5 4 12.5 4 C16 4 17 7 17 10 V20.5 Z"), L("M7 13 C4.8 12.6 3.6 10.4 4.6 8.6 C5.4 7.4 6.8 7.8 7.4 9"),
                   L("M7 17 H17"), L("M9.5 17 V20.5"), L("M12 17 V20.5"), L("M14.5 17 V20.5")],
        "passport": [R(5.5, 2.5, 13, 19, 1.8), C(12, 10, 3.2), L("M8.8 10 H15.2"), L("M12 6.8 C10.8 8.4 10.8 11.6 12 13.2"),
                     L("M12 6.8 C13.2 8.4 13.2 11.6 12 13.2"), L("M9 17 H15")],
        "recycle": [L("M9.5 5 L12 3 L14.5 5"), L("M12 3 L16.6 10.8"), L("M18.5 13 L19.8 16 L16.6 16.6"), L("M19.8 16 H11"),
                    L("M7.6 19.2 L4.6 18.6 L5.8 15.6"), L("M4.6 18.6 L8.6 11.2"), L("M10.6 9.6 L12 3"), L("M8.6 11.2 L10.6 9.6")],
    }
    return d[name]


THEMES = {
    "ai agents": ["robot", "sparkle", "wand", "chip", "nodes", "chat", "gear", "brain", "cursor", "code", "database", "target",
                  "refresh", "check", "sliders", "server"],
    "air travel": ["plane", "ticket", "passport", "suitcase", "globe", "map", "pin", "compass", "clock", "camera", "sun", "bed"],
    "winter": ["snow", "mitten", "thermo", "tree", "coffee", "mountain", "gift", "star", "moon", "cloud", "wind", "home"],
    "insurance": ["shield", "umbrella", "home", "car", "heart", "pulse", "file", "handcoin", "medcross", "lock", "check", "user"],
    "mental health": ["brain", "heart", "chat", "moon", "sun", "leaf", "flower", "bulb", "user", "pulse", "headphones", "book"],
    "esg and sustainability": ["leaf", "recycle", "tree", "globe", "drop", "sun", "wind", "bolt", "building", "user", "chart", "shield"],
    "procurement": ["truck", "cart", "file", "receipt", "handcoin", "briefcase", "chart", "building", "check", "calendar", "tag", "exchange"],
    "business intelligence": ["chart", "trend", "database", "monitor", "target", "filter", "sliders", "file", "search", "server",
                              "percent", "candles"],
    "facility management": ["building", "gear", "thermo", "bolt", "wind", "lock", "shield", "key", "door", "wifi", "drop", "clock"],
    "crypto": ["token", "nodes", "wallet", "mining", "exchange", "candles", "key", "vault", "qr", "rocket", "nft", "ledger",
               "lock", "shield", "trend", "coins"],
    "investing": ["candles", "trend", "chart", "bank", "percent", "vault", "coins", "briefcase", "target", "exchange",
                  "calculator", "piggy"],
    "web essentials": ["home", "search", "user", "mail", "bell", "lock", "gear", "heart", "star", "trash",
                       "download", "chat", "calendar", "clock", "file", "folder"],
    "ecommerce": ["cart", "bag", "tag", "card", "gift", "truck", "heart", "star", "search", "user", "shield", "chat"],
    "weather": ["sun", "moon", "cloud", "rain", "drop", "umbrella", "thermo", "wind", "snow", "bolt", "star", "leaf"],
    "business": ["briefcase", "chart", "calendar", "clock", "mail", "phone", "file", "folder", "target", "bulb", "globe", "chat"],
    "nature": ["leaf", "tree", "flower", "drop", "sun", "globe", "cloud", "moon", "snow"],
    "lifestyle": ["coffee", "music", "camera", "heart", "pin", "flag", "dumbbell", "gift", "star"],
    "security": ["lock", "key", "shield", "eye", "user", "check", "bell", "wifi", "gear"],
    "travel": ["plane", "suitcase", "map", "compass", "ticket", "mountain", "camera", "pin", "globe", "car", "sun", "umbrella"],
    "education": ["book", "gradcap", "pencil", "bulb", "globe", "calendar", "file", "chart", "clock", "laptop", "target", "chat"],
    "cybersecurity": ["shieldlock", "lock", "key", "fingerprint", "bug", "virus", "alert", "cloudlock", "password", "server", "eye", "wifi"],
    "money and banking": ["dollar", "piggy", "wallet", "bank", "card", "coins", "calculator", "exchange", "receipt", "handcoin", "percent", "trend"],
    "finance": ["wallet", "coins", "card", "trend", "bank", "percent", "chart", "briefcase", "tag", "shield", "target", "calendar"],
    "ai and data": ["chip", "server", "database", "robot", "cloudup", "nodes", "code", "lock", "fingerprint", "chart", "gear", "bulb"],
    "arrows and ui": ["arrowright", "arrowup", "refresh", "undo", "cursor", "menu", "close", "plus", "share", "filter", "grid", "bookmark"],
    "sports": ["trophy", "medal", "ball", "stopwatch", "dumbbell", "flag", "target", "pulse", "user"],
    "real estate": ["home", "building", "key", "sofa", "bed", "door", "pin", "tag", "calendar"],
    "music and media": ["music", "headphones", "mic", "play", "volume", "camera", "monitor", "heart", "star"],
    "food": ["forkknife", "pizza", "coffee", "bowl", "cake", "m:icecream", "m:watermelon", "cart", "leaf"],
    "health": ["medcross", "pill", "pulse", "heart", "thermo", "shield", "drop", "dumbbell", "user"],
    "technology": ["laptop", "monitor", "wifi", "battery", "cloudup", "link", "code", "gear", "lock", "download", "phone", "search"],
    "mobile app": ["home", "search", "user", "camera", "pin", "wifi", "battery", "sliders", "bell", "chat", "music", "phone"],
}

STYLES = {
    "line": "Outline icons",
    "circle": "Line icons in circles",
    "square": "Line icons in rounded squares",
    "duotone": "Duotone line icons",
    "ring": "Line icons in thin rings",
    "color": "Colorful line icons",
    "twotone": "Two-color line icons",
    "bold": "Bold line icons",
    "thin": "Thin line icons",
    "fill": "Filled outline icons",
    "offset": "Offset color fill icons",
    "hex": "Line icons in hexagons",
    "dashed": "Line icons in dotted circles",
}

STYLE_TAGS = {"color": ["colorful icons", "color line"], "twotone": ["two tone", "two color icons"],
              "bold": ["bold line", "thick stroke"], "thin": ["thin line", "minimal icons"],
              "fill": ["filled outline", "flat color icons"], "offset": ["offset fill", "color icons"],
              "hex": ["hexagon", "hexagon icons"], "dashed": ["dotted circle", "round icons"],
              "duotone": ["duotone"], "circle": ["circle icons", "round icons"], "square": ["square icons", "app icons"]}

BOXED = ("circle", "square", "ring", "hex", "dashed")


def _grid(n):
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    return cols, rows


def _closed(p):
    return any(c[0] == "Z" for c in p.cmds)


def _draw_icon(doc, name, style, idx, cx, cy, cell, icon_size, ink, acc, bg, dark_bg):
    s = icon_size / 24
    tx, ty = cx - 12 * s, cy - 12 * s
    sw = {"duotone": 1.7, "bold": 2.3, "thin": 1.05, "fill": 1.5, "offset": 1.5}.get(style, 1.6)
    line_col, knob_fill = ink, bg
    a = acc[idx % len(acc)]
    if style in ("circle", "square"):
        box = a
        r = cell * 0.4
        shape = circle(cx, cy, r) if style == "circle" else rounded_rect(cx - r, cy - r, 2 * r, 2 * r, r * 0.35)
        doc.add("Containers", Shape(shape, fill=box))
        line_col = bg if contrast(bg, box) >= contrast(ink, box) else ink
        knob_fill = box
    if style == "ring":
        doc.add("Containers", Shape(circle(cx, cy, cell * 0.4), stroke=a, width=sw * s * 0.8))
    if style == "hex":
        doc.add("Containers", Shape(regular_polygon(cx, cy, cell * 0.42, 6), stroke=a, width=sw * s * 0.9))
    if style == "dashed":
        r = cell * 0.4
        n = 36
        for k in range(n):
            ang = k * math.tau / n
            doc.add("Containers", Shape(circle(cx + r * math.cos(ang), cy + r * math.sin(ang), sw * s * 0.7), fill=a))
    if style == "duotone":
        soft = shade(a, 0.55) if not dark_bg else shade(a, -0.4)
        doc.add("Accents", Shape(circle(cx + 3 * s, cy + 3 * s, 7.5 * s), fill=soft))
        knob_fill = bg
    if style == "color":
        line_col = a
        if contrast(line_col, bg) < 2.2:
            line_col = shade(a, 0.35 if dark_bg else -0.35)
    parts = icon(name)
    if style in ("fill", "offset") and any(n == "Icons" for n, _ in doc.layers) \
            and not any(n == "Accents" for n, _ in doc.layers):
        # fills must sit under the lines: move the line layer after a new fill layer
        ic = next(x for x in doc.layers if x[0] == "Icons")
        doc.layers.remove(ic)
        doc.layer("Accents")
        doc.layers.append(ic)
    if style in ("fill", "offset"):
        soft = mix(a, bg, 0.45) if style == "fill" else a
        if style == "offset":   # keep the offset colour clearly apart from the lines
            k = 0
            while contrast(soft, line_col) < 2.2 and k < 6:
                soft = mix(soft, bg, 0.3)
                k += 1
        d = 1.5 * s if style == "offset" else 0
        for role, p in parts:
            if role == "knob" or _closed(p):
                doc.add("Accents", Shape(p.scale(s).translate(tx + d, ty + d), fill=soft))
        knob_fill = soft if style == "fill" else bg
    for i, (role, p) in enumerate(parts):
        p2 = p.scale(s).translate(tx, ty)
        col = line_col
        if style == "twotone" and i > 0 and len(parts) > 1:
            col = a if contrast(a, bg) >= 1.8 else shade(a, 0.35 if dark_bg else -0.35)
        if role == "knob":
            kf = (col if style == "twotone" and i > 0 else knob_fill)
            doc.add("Icons", Shape(p2, fill=kf, stroke=col, width=sw * s))
        else:
            doc.add("Icons", Shape(p2, stroke=col, width=sw * s))


def _icon_words(n):
    if n.startswith("m:"):
        from .seasons import MOTIF_BY_NAME
        return [MOTIF_BY_NAME[n[2:]](0)[1]]
    return ICONS[n][:]


def icon_sheet(rng, W, H, pal, style=None):
    from .seasons import ICON_THEMES, SEASONS
    style = style or rng.choice(list(STYLES))
    season = getattr(pal, "season", None)
    if season:
        theme = SEASONS[season]["label"].lower()
        names = ICON_THEMES[season][:]
    else:
        theme = rng.choice(list(THEMES))
        if get().theme in THEMES:
            theme = get().theme
        names = THEMES[theme][:]
    rng.shuffle(names)
    k = rng.choice([o for o in (9, 12, 16) if o <= len(names)] or [len(names)])
    k = items(k)                 # only a size the user forces can exceed the theme: then top up below
    if k > len(names):   # asked for more than the theme has: top up with other everyday icons
        extra = [n for n in ICONS if n not in names]
        rng.shuffle(extra)
        names += extra[:k - len(names)]
    names = names[:k]
    if not get().items and len(names) in (10, 11):
        names = names[:9]
    cols, rows = _grid(len(names))
    margin = min(W, H) * 0.08 * get().margin
    cell = min((W - 2 * margin) / cols, (H - 2 * margin) / rows)
    ox = (W - cell * cols) / 2
    oy = (H - cell * rows) / 2
    bg = pal.bg
    ink = pal.ink()
    if get().icon_ready:         # transparent icons are seen on white: keep lines readable
        while contrast(ink, "#FFFFFF") < 4.5:
            ink = shade(ink, -0.25)
    acc = [c for c in pal.colors if contrast(c, bg) > 1.6] or [ink]
    doc = Doc(W, H, bg)
    icon_size = min(cell * 0.92, S(cell * (0.5 if style in BOXED else 0.62)))
    for idx, name in enumerate(names):
        _draw_icon(doc, name, style, idx, ox + (idx % cols + 0.5) * cell, oy + (idx // cols + 0.5) * cell, cell, icon_size,
                   ink, acc, bg, pal.dark_bg)
    motifs = []
    for n in names:
        motifs.extend(_icon_words(n)[:1])
    ready = get().icon_ready
    info = {"kind": "icons", "style": style, "subject": f"{theme.title()} Icon Set", "theme": theme,
            "motifs": motifs, "count": len(names), "names": names, "ink": ink, "acc": acc, "dark_bg": pal.dark_bg,
            "tags": ["line icons", "outline", "outlined icons" if ready else "editable stroke", "ui icons", "web icons"]
                    + STYLE_TAGS.get(style, []),
            "colors": [ink] + acc[:2], "bg": bg, "size_class": "design_elements", "icon_ready": ready}
    if rng.random() < 0.6:            # the top sellers' wording: "<Theme> Icon Set Containing a, b, c... Line Style Editable Stroke"
        words = []
        for m_ in motifs:
            w_ = _singular(m_).title() if m_ else ""
            if w_ and w_ not in words:
                words.append(w_)
        look = {"fill": "Filled Outline", "offset": "Flat Color", "color": "Colorful Line", "twotone": "Two Color Line", "duotone": "Duotone",
                "bold": "Bold Line", "thin": "Thin Line"}.get(style, "Line")
        tail = "Outlined Vector Icons Collection" if ready else "Editable Stroke Vector Icons Collection"
        tn = " ".join(w.upper() if w in ("ai", "esg", "ui", "seo", "crm") else (w if w == "and" else w.capitalize()) for w in theme.split())
        title = f"{tn} Icon Set Containing {', '.join(words[:5])} and More. {look} Style {tail}"
        info["title_parts"] = (title, [f"{tn} Icon Set", f"{tn} Line Icons"],
                               f"{tn} icon set of {len(names)} icons: {', '.join(w.lower() for w in words[:6])} and more.")
    return doc, info


def _singular(w):
    if w.startswith("stars of "):
        return "star of " + w[9:]
    last = w.split()[-1]
    irregular = {"leaves": "leaf", "cherries": "cherry", "berries": "berry", "candies": "candy", "mice": "mouse",
                 "geese": "goose", "glasses": "glass", "boxes": "box", "dresses": "dress", "peaches": "peach",
                 "bunnies": "bunny", "butterflies": "butterfly", "puppies": "puppy", "skies": "sky"}
    if last in irregular:
        one = irregular[last]
    elif last.endswith(("ss", "us", "is")) or not last.endswith("s"):
        one = last
    elif last.endswith(("ches", "shes", "xes")):
        one = last[:-2]
    else:
        one = last[:-1]
    return w[: len(w) - len(last)] + one


def single_icons(info, size=4000):
    """One document per icon of a sheet: same style and colors, centered on a large square artboard."""
    out = []
    style = info["style"]
    for idx, name in enumerate(info.get("names", [])):
        doc = Doc(size, size, info["bg"])
        cell = size * 0.82
        icon_size = min(cell * 0.92, S(cell * (0.5 if style in BOXED else 0.62)))
        _draw_icon(doc, name, style, idx, size / 2, size / 2, cell, icon_size, info["ink"], info["acc"], info["bg"],
                   info.get("dark_bg", False))
        words = _icon_words(name)
        if name.startswith("m:"):
            words = [_singular(words[0])] + words[1:]
        out.append((doc, {"kind": "icons", "single": True, "style": style, "name": name, "theme": info["theme"],
                          "subject": words[0].title() + " Icon", "motifs": words, "count": 1,
                          "tags": ["icon", "symbol", "sign", "pictogram", info["theme"]] + info["tags"][:3],
                          "colors": info["colors"], "bg": info["bg"], "size_class": "design_elements",
                          "icon_ready": info.get("icon_ready")}))
    return out


GENERATORS = {k: (lambda st: (lambda rng, W, H, pal: icon_sheet(rng, W, H, pal, st)))(k) for k in STYLES}
