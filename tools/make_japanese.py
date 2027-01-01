"""Japanese lettering (vsg/fontdata/jp_*.py) from fonts under the SIL Open Font License: kana, the 2965 kanji of daily use and of names (JIS level 1) and some more, capitals and numbers.
  python tools/make_japanese.py FOLDER      FOLDER/<name>/package/files/*.woff2 as npm pack @fontsource/<name> brings them. Needs fontTools and brotli."""
import base64
import glob
import os
import sys
import zlib

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

FACES = {"jp_heavy": ("dela-gothic-one", 400, "Dela Gothic One"), "jp_sharp": ("reggae-one", 400, "Reggae One"), "jp_pop": ("potta-one", 400, "Potta One"), "jp_brush": ("yuji-boku", 400, "Yuji Boku"), "jp_serif": ("noto-serif-jp", 900, "Noto Serif JP Black")}
MORE = "鬱瑠璃煌麗龍虎鳳凰麒麟侍魂絆誓刹羅叉夜露死苦愛武勇喧嘩仁義燦爛絢爛豪華煌傲慢臥薪嘗胆百花繚乱獅黎翔颯凛雫眩鷹彗闇麟"


def wanted():
    out = {chr(c) for c in [*range(0x3041, 0x3097), *range(0x30A1, 0x30FD), *range(0x21, 0x7F)]} | set("、。！？「」・ー〜々ヽヾ％＆☆★♪" + MORE)
    for a in range(0x88, 0x99):
        for b in range(0x40, 0xFD):
            try:
                c = bytes((a, b)).decode("cp932")
            except UnicodeDecodeError:
                continue
            if "\u4e00" <= c <= "\u9fff" and (a, b) <= (0x98, 0x72):
                out.add(c)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vsg", "japanese.py"), encoding="utf-8") as f:      # and whatever the app itself says
        out |= {c for c in f.read() if "\u3005" <= c <= "\u9fff"}
    return sorted(out)


class Pen(BasePen):
    """Contours in whole numbers, 1000 to the em: a byte for what it is, then the way from the last point."""
    def __init__(o, glyphs, k):
        super().__init__(glyphs)
        o.b, o.k, o.at = bytearray(), k, (0, 0)

    def _num(o, v):
        v = (v << 1) ^ (v >> 31)
        while v > 127:
            o.b.append(v & 127 | 128)
            v >>= 7
        o.b.append(v)

    def _go(o, op, *pts):
        o.b.append(op)
        for p in pts:
            q = round(p[0] * o.k), round(p[1] * o.k)
            o._num(q[0] - o.at[0])
            o._num(q[1] - o.at[1])
            o.at = q

    def _moveTo(o, p):
        o._go(0, p)

    def _lineTo(o, p):
        if (round(p[0] * o.k), round(p[1] * o.k)) != o.at:
            o._go(1, p)

    def _qCurveToOne(o, a, p):
        o._go(2, a, p)

    def _curveToOne(o, a, b, p):
        o._go(3, a, b, p)

    def _closePath(o):
        o.b.append(4)


class Plain:
    """Brushed edges with hundreds of little points: as straight pieces that stay within 0.3 % of them."""
    fine = False

    def __init__(o, glyphs, k):
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        o.rec, o.k = DecomposingRecordingPen(glyphs), k

    def bytes(o):
        import cv2
        import numpy as np
        P = Pen({}, 1.0)
        rings, now = [], []
        for op, a in o.rec.value:
            if op == "moveTo":
                now = [a[0]]
            elif op == "lineTo":
                now.append(a[0])
            elif op == "qCurveTo":
                pts, p0 = list(a), now[-1]
                for i, c in enumerate(pts[:-1]):
                    e = pts[-1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                    now += [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * e[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]) for t in (0.2, 0.4, 0.6, 0.8, 1)]
                    p0 = e
            elif op == "curveTo":
                p0 = now[-1]
                b, c, e = a
                now += [tuple((1 - t) ** 3 * p0[i] + 3 * t * (1 - t) ** 2 * b[i] + 3 * t * t * (1 - t) * c[i] + t ** 3 * e[i] for i in (0, 1)) for t in [q / 8 for q in range(1, 9)]]
            elif op in ("closePath", "endPath"):
                rings.append(now)
        import pyclipper as pc                                                # (strokes that lie over one another become one shape)
        o.k = o.k / 1000
        C = pc.Pyclipper()
        C.AddPaths([[(round(x * 1000), round(y * 1000)) for x, y in r] for r in rings if len(r) > 2], pc.PT_SUBJECT, True)
        for r in C.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO):
            q = np.array(r, np.float32).reshape(-1, 1, 2) * o.k
            if abs(cv2.contourArea(q)) < 60:
                continue
            q = cv2.approxPolyDP(q, 1.6 if o.fine else 2.6, True)[:, 0]
            if len(q) > 2:
                P._go(0, tuple(q[0]))
                for p in q[1:]:
                    P._lineTo(tuple(p))
                P.b.append(4)
        return bytes(P.b)


if __name__ == "__main__":
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vsg", "fontdata")
    need, got = wanted(), {}
    for key, (name, weight, label) in FACES.items():
        D, adv = {}, {}
        for f in sorted(glob.glob(os.path.join(sys.argv[1], name, "package", "files", f"*-{weight}-normal*.woff2"))):
            T = TTFont(f)
            G, cmap, k = T.getGlyphSet(), T.getBestCmap(), 1000 / T["head"].unitsPerEm
            for c in need:
                if ord(c) in cmap and c not in D:
                    P = (Plain if key in ("jp_brush", "jp_pop", "jp_serif") else Pen)(G, k)
                    P.fine = key == "jp_serif"
                    G[cmap[ord(c)]].draw(P.rec if isinstance(P, Plain) else P)
                    D[c], adv[c] = P.bytes() if isinstance(P, Plain) else bytes(P.b), round(G[cmap[ord(c)]].width * k)
        out = bytearray()
        for c in need:
            if c in D:
                out += ord(c).to_bytes(3, "big") + adv[c].to_bytes(2, "big") + len(D[c]).to_bytes(2, "big") + D[c]
        text = base64.b85encode(zlib.compress(bytes(out), 9)).decode()
        with open(os.path.join(here, key + ".py"), "w", encoding="utf-8") as o:
            o.write(f'"""{label} (SIL Open Font License 1.1, see LICENSES/{name.replace("-", "")}.txt). Converted by tools/make_japanese.py. Don\'t edit."""\n'
                    f'from .. import japanese as _j\n\nNAME = FAMILY = {label!r}\nWEIGHT, KIND, UPM, CAP, XH, KERN = {weight}, "display", 1000, 880, 880, {{}}\nGLYPHS, ADV = _j.unpack("{text}")\n')
        with open(os.path.join(sys.argv[1], name, "package", "LICENSE"), encoding="utf-8") as a, open(os.path.join(here, "LICENSES", name.replace("-", "") + ".txt"), "w", encoding="utf-8") as b:
            b.write(a.read())
        print(key, len(D), "of", len(need), len(text) // 1024, "KB", "missing", "".join(c for c in need if c not in D)[:60])
