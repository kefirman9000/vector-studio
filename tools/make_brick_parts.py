"""Measures the parts of an LDraw library (https://www.ldraw.org, CC BY) and writes vsg/brickparts.py: how large the common bricks are and where their studs sit.
Only numbers are kept, none of the library's drawings. Run it with the folder of the library:  python tools/make_brick_parts.py /usr/share/ldraw"""
import functools
import os
import re
import sys

LIB = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/ldraw"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vsg", "brickparts.py")
FILES = {}
for sub in ("p", "parts"):
    for at, _d, names in os.walk(os.path.join(LIB, sub)):
        for n in names:
            FILES[os.path.relpath(os.path.join(at, n), os.path.join(LIB, sub)).replace("\\", "/").lower()] = os.path.join(at, n)


@functools.lru_cache(maxsize=None)
def measure(name):
    """(its corners' box, its studs (x, y, z, up?)) of a file, all in its own units."""
    path = FILES.get(name.replace("\\", "/").lower())
    if not path:
        return None, ()
    box, studs = None, []
    for line in open(path, encoding="utf-8", errors="replace"):
        w = line.split()
        if not w or w[0] not in "1234":
            continue
        pts = []
        if w[0] == "1" and len(w) >= 15:
            x, y, z, a, b, c, d, e, f, g, h, i = map(float, w[2:14])
            sub = " ".join(w[14:]).replace("\\", "/").lower()
            go = lambda p: (a * p[0] + b * p[1] + c * p[2] + x, d * p[0] + e * p[1] + f * p[2] + y, g * p[0] + h * p[1] + i * p[2] + z)  # noqa: B023, E731
            if re.match(r"(.*/)?stud(2|2a|a|p01|6|6a|10|13|15|17a|el)?\.dat$", sub):
                studs.append((x, y, z, abs(e - 1) < 0.01 and abs(b) + abs(h) < 0.01))
                continue
            if re.match(r"(.*/)?(stud|stu2)", sub) and not re.match(r"(.*/)?stug", sub):
                continue                                                      # tubes underneath, hollow and special ones
            q, more = measure(sub)
            for p in more:
                X, Y, Z = go(p[:3])
                studs.append((X, Y, Z, p[3] and abs(e - 1) < 0.01))
            if q:
                pts = [go((q[m], q[n + 1], q[k + 2])) for m in (0, 3) for n in (0, 3) for k in (0, 3)]
        elif w[0] in "34":
            v = list(map(float, w[2:2 + 3 * int(w[0])]))
            pts = [tuple(v[k:k + 3]) for k in range(0, len(v), 3)]
        for p in pts:
            box = (*p, *p) if box is None else (*map(min, box[:3], p), *map(max, box[3:], p))
    return box, tuple(studs)


def kind(title):
    t = title.lower()
    if re.search(r"\b(sticker|minifig|figure|with .*pattern|obsolete|duplo|modulex|quatro|homemaker)\b", t):
        return None
    if re.match(r"(baseplate|brick|plate|tile|electric brick|electric plate|technic brick|technic plate)\b", t):
        if "round" in t or re.match(r"brick.*cylinder", t):
            return "r" if not re.search(r"corner|macaroni|quarter|\d x \d+ round end", t) else "o"
        return "o" if re.search(r"corner|cut|without corner|wing|angle|curved|arch|hinge|clip|handle|bar|bracket|bow", t) else "b"
    if re.match(r"arch\b", t):
        return "a" if not re.search(r"inverted|curved|half", t) else "o"
    if re.match(r"slope brick\b", t):
        return "o" if re.search(r"convex|concave|corner|curved|round|bow|wedge", t) else "d" if "double" in t and "inverted" not in t else "i" if "inverted" in t else "s"
    if re.match(r"windscreen\b", t):
        return "s"
    if re.match(r"cone\b", t):
        return "c"
    if re.match(r"(wheel|tyre)\b", t):
        return "w"
    if re.match(r"(window|door|glass for|panel|fence|bracket|hinge brick|hinge plate|wedge|cylinder|box|container|staircase|support|car|boat)\b", t):
        return "o"
    return None


def main():
    rows, moved = {}, {}
    for name, path in sorted(FILES.items()):
        m = re.fullmatch(r"(\d+[a-z]?)\.dat", name)
        if not m or os.sep + "p" + os.sep in path[len(LIB):]:
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            title = re.sub(r"\s+", " ", fh.readline()[1:]).strip()
        to = re.match(r"~Moved to (\d+[a-z]?)$", title)
        if to:
            moved[m[1]] = to[1]
        k = kind(title.lstrip("~_=|"))
        if not k or title.startswith("~Moved") or title.startswith("~"):
            continue
        box, studs = measure(name)
        if not box or max(box[3] - box[0], box[5] - box[2]) > 1000:
            continue
        B = [round(q) for q in box]
        S = sorted({(round(s[0]), round(s[2]), round(s[1])) for s in studs if s[3]})
        top = [(x, z) for x, z, y in S if abs(y - B[1]) <= 1]
        nx, nz = round((B[3] - B[0]) / 20), round((B[5] - B[2]) / 20)
        grid = {(B[0] + 10 + 20 * i, B[2] + 10 + 20 * j) for i in range(nx) for j in range(nz)}
        extra = "*" if S and set(top) == grid and len(top) == len(S) else " ".join(f"{x},{z}" if y == B[1] else f"{x},{z},{y}" for x, z, y in S)
        rows[m[1]] = f"{m[1]}|{k}|{','.join(map(str, B))}|{extra}"
    rows = {k: r for k, r in rows.items() if len(r) < 200}                     # odd ones with a great many studs
    for m, to in moved.items():
        if to in rows and m not in rows:
            rows[m] = m + rows[to][len(to):]
    for m in list(rows):                                                      # 3040b also answers to 3040
        if m[-1].isalpha() and m[:-1] not in rows:
            rows[m[:-1]] = m[:-1] + rows[m][len(m):]
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write('"""Made by tools/make_brick_parts.py: how large common bricks are, measured from the LDraw Parts Library (www.ldraw.org, by its authors, CC BY 2.0 and CC BY 4.0).\n'
                 'part|what it is like|its box x0,y0,z0,x1,y1,z1 (20 = from stud to stud, y down)|its studs (* = all over the top)\n'
                 'b: box, r: round, s: slope, d: double slope, i: inverted slope, a: arch, c: cone, w: wheel, o: something else, drawn as a box"""\nROWS = """\n' + "\n".join(rows[k] for k in sorted(rows)) + '\n"""\nCOLORS = {\n')
        for line in open(FILES.get("ldconfig.ldr") or os.path.join(LIB, "LDConfig.ldr"), encoding="utf-8", errors="replace"):
            c = re.match(r"0 !COLOUR (\S+)\s+CODE\s+(\d+)\s+VALUE\s+#([0-9A-Fa-f]{6})", line)
            if c and c[2] not in ("16", "24"):
                fh.write(f'    {c[2]}: "#{c[3].upper()}",\n')
        fh.write("}\n")
    print(len(rows), "parts", os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
