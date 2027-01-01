"""Japanese for the bling lettering: what it says and what that means, which letters it is set in, and how they stand, across or down the page."""
import base64
import contextvars
import struct
import zlib

from . import params

LANGS = {"en": "English", "ja": "Japanese", "both": "Japanese, with the English small", "en_ja": "English, with the Japanese small"}
WAYS = {"auto": "Random", "across": "Across", "down": "Down the page"}
FACES = {"auto": "Random", "jp_heavy": "Heavy", "jp_serif": "Serif (Mincho)", "jp_sharp": "Sharp", "jp_pop": "Pop", "jp_brush": "Brush"}
LIKE = {"arvo": "jp_serif", "abril": "jp_serif", "shrikhand": "jp_pop", "bebas": "jp_sharp", "montserrat_bold": "jp_heavy", "blackletter": "jp_brush", "lobster": "jp_pop", "fredoka": "jp_pop", "pacifico": "jp_brush", "kaushan": "jp_brush"}      # what goes best with the other options


class _Glyphs(dict):
    """Outlines that are only read when they are needed."""
    def get(o, c, none=None):
        v = dict.get(o, c, none)
        if isinstance(v, bytes):
            v = o[c] = _outline(v)
        return v


def unpack(text):
    b, at, G, A = zlib.decompress(base64.b85decode(text)), 0, _Glyphs(), {}
    while at < len(b):
        c, (adv, n) = chr(int.from_bytes(b[at:at + 3], "big")), struct.unpack_from(">HH", b, at + 3)
        G[c], A[c] = b[at + 7:at + 7 + n], adv
        at += 7 + n
    G[" "], A[" "] = b"", 300
    return G, A


def _outline(b):
    """As the other fonts have them: "M x y L x y C x1 y1 x2 y2 x y Z"."""
    i, x, y, out = 0, 0, 0, []

    def num():
        nonlocal i
        v, s = 0, 0
        while True:
            q = b[i]
            i += 1
            v |= (q & 127) << s
            s += 7
            if q < 128:
                return (v >> 1) ^ -(v & 1)

    def point():
        nonlocal x, y
        x, y = x + num(), y + num()
        return x, y
    while i < len(b):
        op = b[i]
        i += 1
        if op == 4:
            out.append("Z")
        elif op < 2:
            out.append(("M", "L")[op] + " %d %d" % point())
        elif op == 2:
            x0, y0 = x, y
            a, p = point(), point()
            out.append("C %d %d %d %d %d %d" % (round(x0 + 2 * (a[0] - x0) / 3), round(y0 + 2 * (a[1] - y0) / 3), round(p[0] + 2 * (a[0] - p[0]) / 3), round(p[1] + 2 * (a[1] - p[1]) / 3), *p))
        else:
            out.append("C %d %d %d %d %d %d" % (*point(), *point(), *point()))
    return " ".join(out)


def has(s):
    """Is any of it Japanese?"""
    return any("\u3005" <= c <= "\u30ff" or "\u4e00" <= c <= "\u9fff" for c in s)


# ---------------------------------------------------------------- what it says: (Japanese, English)
SAY = (("億万長者", "BILLIONAIRE"), ("大金持ち", "SUPER RICH"), ("一攫千金", "STRIKE IT RICH"), ("黄金時代", "GOLDEN AGE"), ("天下無敵", "UNRIVALED"), ("天下統一", "RULE THEM ALL"), ("現金主義", "CASH ONLY"), ("絶対王者", "TRUE CHAMPION"),
       ("豪華絢爛", "PURE LUXURY"), ("百花繚乱", "IN FULL BLOOM"), ("下剋上", "UNDERDOG"), ("起死回生", "THE COMEBACK"), ("七転八起", "NEVER GIVE UP"), ("弱肉強食", "EAT OR BE EATEN"), ("一期一会", "ONCE IN A LIFETIME"), ("喧嘩上等", "BRING IT ON"),
       ("無敵", "INVINCIBLE"), ("最強", "THE STRONGEST"), ("最高", "THE BEST"), ("伝説", "LEGEND"), ("王者", "CHAMPION"), ("帝王", "EMPEROR"), ("女王", "QUEEN"), ("成金", "NEW MONEY"), ("金持ち", "RICH"), ("本物", "THE REAL DEAL"), ("本気", "DEAD SERIOUS"),
       ("勝利", "VICTORY"), ("必勝", "CERTAIN VICTORY"), ("成功", "SUCCESS"), ("野望", "AMBITION"), ("革命", "REVOLUTION"), ("自由", "FREEDOM"), ("黄金", "GOLD"), ("宝石", "JEWELS"), ("大吉", "GREAT LUCK"), ("龍虎", "DRAGON AND TIGER"),
       ("侍", "SAMURAI"), ("龍", "DRAGON"), ("虎", "TIGER"), ("鬼", "DEMON"), ("夢", "DREAM"), ("愛", "LOVE"), ("魂", "SOUL"), ("金", "GOLD"), ("極", "THE ULTIMATE"), ("絆", "BONDS"), ("武士道", "BUSHIDO"), ("忍者", "NINJA"),
       ("東京", "TOKYO"), ("大阪", "OSAKA"), ("渋谷", "SHIBUYA"), ("新宿", "SHINJUKU"), ("横浜", "YOKOHAMA"), ("福岡", "FUKUOKA"), ("名古屋", "NAGOYA"), ("札幌", "SAPPORO"), ("京都", "KYOTO"),
       ("ダイヤモンド", "DIAMOND"), ("ゴールド", "GOLD"), ("キラキラ", "SPARKLE"), ("ギラギラ", "BLING BLING"), ("ピカピカ", "SHINY"), ("ヤバイ", "INSANE"), ("スゴイ", "AMAZING"), ("ヒップホップ", "HIP HOP"), ("ストリート", "STREET"), ("ラッパー", "RAPPER"),
       ("時は金なり", "TIME IS MONEY"), ("夜の帝王", "KING OF THE NIGHT"), ("生きる伝説", "LIVING LEGEND"), ("俺が王様", "I AM THE KING"), ("止まらない", "CANNOT STOP"), ("負けない", "NEVER LOSE"), ("眠らない街", "CITY THAT NEVER SLEEPS"), ("神戸", "KOBE"), ("仙台", "SENDAI"), ("広島", "HIROSHIMA"), ("沖縄", "OKINAWA"), ("北海道", "HOKKAIDO"), ("原宿", "HARAJUKU"), ("秋葉原", "AKIHABARA"), ("歌舞伎町", "KABUKICHO"), ("日本", "JAPAN"),
       ("福", "GOOD FORTUNE"), ("寿", "CONGRATULATIONS"), ("力", "POWER"), ("光", "LIGHT"), ("闇", "DARKNESS"), ("炎", "FLAME"), ("嵐", "STORM"), ("月", "MOON"), ("桜", "CHERRY BLOSSOM"), ("狼", "WOLF"), ("獅子", "LION"), ("鳳凰", "PHOENIX"), ("麒麟", "KIRIN"),
       ("招き猫", "LUCKY CAT"), ("商売繁盛", "GOOD BUSINESS"), ("千客万来", "EVERYBODY WELCOME"), ("開運", "BETTER LUCK"), ("金運上昇", "MONEY LUCK RISING"), ("百戦百勝", "A HUNDRED WINS"), ("不撓不屈", "UNBREAKABLE"), ("電光石火", "FAST AS LIGHTNING"),
       ("疾風迅雷", "LIKE WIND AND THUNDER"), ("威風堂々", "WITH PRIDE"), ("初志貫徹", "STAY TRUE"), ("切磋琢磨", "STEEL SHARPENS STEEL"), ("晴れ舞台", "MY BIG MOMENT"), ("深夜営業", "OPEN LATE"), ("年中無休", "OPEN ALL YEAR"),
       ("最前線", "FRONT LINE"), ("頂点", "THE TOP"), ("覚醒", "AWAKENING"), ("限界突破", "BEYOND THE LIMIT"), ("反逆者", "REBEL"), ("天才", "GENIUS"), ("一匹狼", "LONE WOLF"), ("一番", "NUMBER ONE"), ("頑張れ", "YOU CAN DO IT"),
       ("マネー", "MONEY"), ("セレブ", "CELEBRITY"), ("キング", "KING"), ("クイーン", "QUEEN"), ("ボス", "BOSS"), ("リッチ", "RICH"), ("プラチナ", "PLATINUM"), ("ミリオン", "MILLION"), ("バブル", "THE BUBBLE YEARS"), ("パーティー", "PARTY"), ("夜露死苦", "YOROSHIKU"))
FUNNY = (("給料日", "PAYDAY"), ("金欠", "BROKE"), ("寝不足", "NO SLEEP"), ("残業中", "WORKING OVERTIME"), ("腹減った", "SO HUNGRY"), ("焼肉定食", "GRILLED MEAT SET MEAL"), ("ラーメン", "RAMEN"))
CUTE = (("カワイイ", "KAWAII"), ("キラキラ", "SPARKLE"), ("乙女", "MAIDEN"), ("姫", "PRINCESS"), ("天使", "ANGEL"), ("宇宙人", "ALIEN"), ("ゆめかわ", "DREAMY CUTE"), ("平成ギャル", "HEISEI GAL"), ("恋", "LOVE"), ("最強の女", "STRONGEST GIRL"), ("電脳少女", "CYBER GIRL"), ("アイドル", "POP STAR"))
ROUND = (("東京", "レコード"), ("大阪", "レコード"), ("黄金", "レコード"), ("深夜", "ラジオ"), ("本物", "サウンド"))
TRIPLES = (("一攫千金", "目指せ", "億万長者", "GO FOR THE BILLIONS"), ("東京", "眠らない", "帝国", "TOKYO THE SLEEPLESS EMPIRE"), ("天下無敵", "これが", "本物", "UNRIVALED THE REAL DEAL"), ("黄金時代", "今が", "最高", "GOLDEN AGE RIGHT NOW"),
           ("ギラギラ", "今夜も", "最強", "BLING ALL NIGHT"), ("喧嘩上等", "生涯", "無敗", "BRING IT ON UNDEFEATED FOR LIFE"), ("大阪", "西の", "王者", "OSAKA CHAMPION OF THE WEST"), ("下剋上", "夢の", "頂点", "FROM THE BOTTOM TO THE TOP"),
           ("渋谷", "真夜中の", "伝説", "SHIBUYA MIDNIGHT LEGEND"), ("黄金", "俺たちの", "時代", "OUR GOLDEN AGE"), ("無敵", "今夜も", "最高", "INVINCIBLE TONIGHT AGAIN"))
SMALL = (("今夜も", "TONIGHT AGAIN"), ("これが", "THIS IS"), ("俺たちの", "OUR"), ("永遠の", "ETERNAL"), ("本物の", "REAL"), ("最高の", "THE BEST"))
BIG = (("王者", "CHAMPION"), ("伝説", "LEGEND"), ("帝王", "EMPEROR"), ("黄金", "GOLD"), ("最強", "THE STRONGEST"), ("東京", "TOKYO"), ("革命", "REVOLUTION"), ("魂", "SOUL"), ("宝石", "JEWELS"))
HAZARDS = (("危険", "DANGER"), ("警告", "WARNING"), ("高電圧", "HIGH VOLTAGE"), ("火気厳禁", "NO OPEN FLAMES"), ("立入禁止", "KEEP OUT"), ("猛毒", "DEADLY POISON"), ("放射能", "RADIOACTIVE"), ("取扱注意", "HANDLE WITH CARE"))
POUR = (("紫の夢", "PURPLE DREAM"), ("紫", "PURPLE"), ("甘い夜", "SWEET NIGHT"), ("夢心地", "DREAMY"), ("深夜", "MIDNIGHT"), ("ゆっくり", "SLOW"))
MEANS = {a: b for L in (CUTE, BIG, SMALL, HAZARDS, POUR, FUNNY, SAY) for a, b in L}
_kind = {"SAY": SAY, "FUNNY": FUNNY, "SMALL": SMALL, "BIG": BIG, "HAZARDS": HAZARDS, "POUR": POUR}


def on():
    """Is Japanese what was asked for?"""
    return params.get().bl_lang in ("ja", "both")


def pool(new):
    """The Japanese words in place of a list of slang.py."""
    from . import slang
    for k, L in _kind.items():
        if new is getattr(slang, k, None):
            return [a for a, _b in L]
    if new is slang.ROUND:
        return list(ROUND)
    if new is slang.FUNNY_3:
        return [list(q[:3]) for q in TRIPLES]
    return [a for a, _b in SAY]


def means(words):
    """What it says, in English, or "": words: its lines."""
    L = [w for w in words if has(w)]
    for q in TRIPLES:
        if tuple(L) == q[:3]:
            return q[3]
    return " ".join(MEANS.get(w, "") for w in L).strip()


def in_kanji(s):
    """What a known English word is in Japanese, or ""."""
    return next((a for L in (SAY, BIG, CUTE, HAZARDS, FUNNY) for a, b in L if b == s), "")


def clean(s, rest):
    """What a user has typed: Japanese as it is (half wide and full wide letters as the usual ones), and of all else what the fonts have."""
    import unicodedata
    from . import fonts
    ok = fonts.font("jp_serif").ADV
    s = unicodedata.normalize("NFKC", s).replace("\u3000", " ")
    return " ".join("".join(c for c in s.upper() if c in ok or c == " ").split()) if has(s) else rest(s)


def face(key):
    """The Japanese letters that stand in for a font."""
    p = params.get().bl_jp_font
    return p if p in FACES and p != "auto" else LIKE.get(key, "jp_heavy")


def calm(s, how, a):
    """How far a line may bend: a kanji is a square full of strokes, and one or two of them are no arch."""
    n = len(s)
    return ("straight", 1.0) if n < 2 and how not in ("bulge",) else (how, a * min(1.0, 0.16 * n) if n < 6 else a * 0.9)


def size(s):
    """How long a line is, in letters of the Latin kind: a kanji is as wide as it is high."""
    return sum(1.42 if has(c) else 1 for c in s)


def wrap(text, wide):
    """In lines: where a space is, or a long one in two halves, as it is mostly cut: between two words of two kanji."""
    L = text.split()
    if len(L) == 1 and has(L[0]) and len(L[0]) in (4, 6) and wide < 2.1 and all("\u4e00" <= c <= "\u9fff" for c in L[0]):
        n = len(L[0]) // 2
        L = [L[0][:n], L[0][n:]]
    return L[:4]


def down(text, box, L):
    """Does this one run down the page?"""
    import random
    p = params.get()
    if p.bl_jp_way in ("across", "down"):
        return p.bl_jp_way == "down"
    n, wide = len(text.replace(" ", "")), (box[2] - box[0]) / (box[3] - box[1])
    return 2 <= n <= 3 and wide < 1.5 and random.Random(f"{text}{getattr(L, 'own', 0)}{L.font}").random() < 0.38


def english(word):
    """A name for the title of a picture: as it is, or what the Japanese in it means (stock sites want English)."""
    return f"Japanese {means(word.split()).title()}".strip().replace("'S", "'s") if has(word) else word


def fine(text):
    """How much smaller the edge, the stones and the depth of these letters are: kanji are full of thin strokes and little rooms, and a wide edge would fill them."""
    if not has(text):
        return 1.0
    n = max((_strokes(c) for c in text if has(c)), default=1)
    return 0.72 if n < 3 else 0.60 if n < 5 else 0.50 if n < 8 else 0.43


def _strokes(c):
    """How many outlines it has, its little rooms with them: how full it is."""
    from . import fonts
    f = fonts.font("jp_serif")
    return (f.GLYPHS.get(c) or "").count("M")
