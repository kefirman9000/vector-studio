"""Packs the lettering of the glitter graphics into vsg/gif_fonts.py: python tools/make_gif_fonts.py FOLDER (with the .ttf files of the fonts named below, all under open licences)."""
import base64
import json
import sys
import zlib

import pyclipper as pc
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

FONTS = {"curly": "mystery-quest", "scratchy": "love-ya-like-a-sister", "pen": "rock-salt", "monster": "creepster", "mixed": "barrio", "crooked": "henny-penny", "diner": "fontdiner-swanky", "chewy": "chewy", "candy": "emilys-candy", "tag": "sedgwick-ave-display", "pirate": "pirata-one",
         "rocker": "new-rocker"}
WANT = [chr(c) for c in range(33, 127)]


def rings(gs, name):
    pen = DecomposingRecordingPen(gs)
    gs[name].draw(pen)
    out, cur = [], []
    for op, a in pen.value:
        if op == "moveTo":
            cur = [a[0]]
        elif op == "lineTo":
            cur.append(a[0])
        elif op in ("qCurveTo", "curveTo"):
            P = list(a)
            if op == "qCurveTo":
                if P[-1] is None:                                             # a closed curve without a corner
                    P = P[:-1]
                    s = ((P[0][0] + P[-1][0]) / 2, (P[0][1] + P[-1][1]) / 2)
                    cur = [s]
                    P.append(s)
                seg = []
                for i, c in enumerate(P[:-1]):
                    e = P[-1] if i == len(P) - 2 else ((c[0] + P[i + 1][0]) / 2, (c[1] + P[i + 1][1]) / 2)
                    seg.append((c, e))
                for c, e in seg:
                    b = cur[-1]
                    cur += [tuple((1 - t) ** 2 * b[k] + 2 * t * (1 - t) * c[k] + t * t * e[k] for k in (0, 1)) for t in (0.25, 0.5, 0.75, 1)]
            else:
                b, (c, d, e) = cur[-1], P
                cur += [tuple((1 - t) ** 3 * b[k] + 3 * t * (1 - t) ** 2 * c[k] + 3 * t * t * (1 - t) * d[k] + t ** 3 * e[k] for k in (0, 1)) for t in (0.2, 0.4, 0.6, 0.8, 1)]
        elif op in ("closePath", "endPath") and len(cur) > 2:
            out.append(cur)
    return out


def main(folder):
    data = {}
    for key, name in FONTS.items():
        f = TTFont(f"{folder}/{name}.ttf")
        gs, cmap = f.getGlyphSet(), f.getBestCmap()
        H = rings(gs, cmap[ord("H")])
        cap = max(y for r in H for _x, y in r)
        k, G = 400 / cap, {}
        for c in WANT:
            if ord(c) not in cmap:
                continue
            R = [[(int(x * k * 16), int(-y * k * 16)) for x, y in r] for r in rings(gs, cmap[ord(c)])]
            P = pc.CleanPolygons(pc.SimplifyPolygons(R, pc.PFT_NONZERO), 22) if R else []
            G[c] = [round(gs[cmap[ord(c)]].width * k), [[round(v / 16) for p in r for v in p] for r in P if len(r) > 2]]
        data[key] = {"space": round(gs[cmap[32]].width * k), "glyphs": G}
    b = base64.b85encode(zlib.compress(json.dumps(data, separators=(",", ":")).encode(), 9)).decode()
    with open("vsg/gif_fonts.py", "w") as out:
        out.write('"""The lettering of the glitter graphics, as outlines (400 to a capital). Made by tools/make_gif_fonts.py out of these fonts:\n')
        out.write("SIL Open Font License 1.1: Mystery Quest, Creepster, Emilys Candy (Font Diner), Love Ya Like A Sister (Kimberly Geswein), Barrio (Omnibus-Type), Henny Penny (BrownFox),\n")
        out.write("Sedgwick Ave Display (Pedro Vergani, Kevin Burke), Pirata One (Rodrigo Fuenzalida, Nicolas Massi), New Rocker (Impallari Type). Apache License 2.0: Rock Salt, Fontdiner Swanky, Chewy (Sideshow, Squid).\"\"\"\n")
        out.write('DATA = (\n' + "\n".join(f'    "{b[i:i + 240]}"' for i in range(0, len(b), 240)) + ")\n")
    print(len(b) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
