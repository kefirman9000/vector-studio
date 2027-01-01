"""The customer pack: one ZIP of a batch that can be handed over as it is. Readable names with numbers, a folder for every format, a picture of
everything in it, and a note that says which file is for what."""
import os
import re
import zipfile

NEEDS = {"svg": True, "eps": True, "pdf": True}                               # what a customer pack always holds, besides a PNG
PNG = 3000
KINDS = (("SVG", "SVG", "Opens in Illustrator, Affinity, Inkscape, Figma, Canva and cutting machine software. The best one to edit."),
         ("SVG editable text", "SVG editable text", "The same with real letters you can type over. Install the fonts in 'Fonts used.txt' first."),
         ("EPS", "EPS", "For Illustrator, CorelDRAW and print shops."),
         ("PDF", "PDF", "To look at, print or send to a printer at any size. Its layers can be switched on and off."),
         ("PNG", "PNG", "A ready picture for websites, social media and slides."),
         ("JPG", "JPG", "A smaller picture for quick use."))


def short(title, n):
    """'01 Burgers Tacos And Sushi Doodles': number and the first words of the title, safe as a file name everywhere."""
    t = re.sub(r"[^A-Za-z0-9 -]+", "", title.split(",")[0].replace("&", "and")).strip()
    t = re.sub(r"\s+", " ", t)
    for w in (" In ", " With ", " From ", " Of ", " And "):                    # the thing itself, not its colours
        if len(t) > 44 and t.find(w) > 14:
            t = t[:t.find(w)]
    if len(t) > 48:
        t = t[:49].rsplit(" ", 1)[0]
    while t.rsplit(" ", 1)[-1].lower() in ("in", "with", "from", "of", "and", "the", "a", "an", "on", "over", "for", "to", "by", "at", "its"):
        t = t.rsplit(" ", 1)[0] if " " in t else "Design"
    return f"{n:02d} {t}".strip(" -")


def wanted(fm):
    """The formats of a batch with a customer pack."""
    fm = {**fm, **NEEDS}
    if not fm.get("png"):
        fm["png"] = [PNG]
    return fm


def _overview(pictures, path):
    from PIL import Image, ImageDraw, ImageFont
    cols = min(4, max(1, round(len(pictures) ** 0.5 + 0.3)))
    w, gap, cap = 560, 24, 40
    rows, cells = -(-len(pictures) // cols), []
    for _n, p in pictures:
        im = Image.open(p).convert("RGB")
        im.thumbnail((w, w))
        cells.append(im)
    high = [max(c.height for c in cells[r * cols:(r + 1) * cols]) for r in range(rows)]
    S = Image.new("RGB", (cols * (w + gap) + gap, sum(high) + rows * (cap + gap) + gap), "#FFFFFF")
    d = ImageDraw.Draw(S)
    try:
        font = ImageFont.load_default(20)
    except TypeError:
        font = ImageFont.load_default()
    y = gap
    for r in range(rows):
        for k in range(r * cols, min(len(cells), (r + 1) * cols)):
            x = gap + (k % cols) * (w + gap)
            S.paste(cells[k], (x + (w - cells[k].width) // 2, y + (high[r] - cells[k].height) // 2))
            d.text((x, y + high[r] + 8), pictures[k][0], fill="#333333", font=font)
        y += high[r] + cap + gap
    S.save(path, quality=90)


def make(out, records):
    """Write 'Customer pack.zip' into the batch folder. -> its path, or None when there is nothing to hand over"""
    files = os.path.join(out, "files")
    have = sorted(os.listdir(files)) if os.path.isdir(files) else []
    if not records or not have:
        return None
    path, names, put, pictures, used = os.path.join(out, "Customer pack.zip"), {}, set(), [], set()
    for n, r in enumerate(records, 1):
        names[r["base"]] = short(r["title"], n)
        p = os.path.join(out, "previews", r["base"] + ".jpg")
        if os.path.exists(p):
            pictures.append((names[r["base"]], p))
    todo, order = [], [k for k, _f, _t in KINDS]
    many = {k: [h for h in have if h.startswith(k + " ")] for k in ("PNG", "JPG")}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for h in have:
            kind = next((k for k in ("PNG", "JPG") if h.startswith(k + " ")), h)
            if kind not in {k for k, _f, _t in KINDS}:
                continue
            folder = h if len(many.get(kind, ())) > 1 else kind               # several sizes: each keeps its folder
            for fn in sorted(os.listdir(os.path.join(files, h))):
                base, ext = os.path.splitext(fn)
                if base in names or ext == ".txt":
                    to = f"{folder}/{names.get(base, base)}{ext}"
                    if to not in put:
                        put.add(to)
                        used.add(kind)
                        packed = zipfile.ZIP_STORED if ext in (".png", ".jpg") else zipfile.ZIP_DEFLATED
                        todo.append((kind, to, os.path.join(files, h, fn), packed))
        credit = os.path.join(files, "Credits.txt")
        text = ["READ ME FIRST", "", f"{len(names)} design{'s' if len(names) != 1 else ''}. 'Overview.jpg' shows all of them with their numbers; every format uses the same names.", "", "WHICH FILE DO I NEED?"]
        text += [f"  {k}: {t}" for k, _f, t in KINDS if k in used]
        text += ["", "CHANGING COLORS AND PARTS", "  Open the SVG. The Layers panel lists the background and the parts of the design by name, and smaller parts are grouped.",
                 "  To change a color everywhere in Illustrator: click a shape, then Select > Same > Fill Color, and pick a new one.",
                 "  To use a part on its own, copy its group into a new file. Vectors can be made any size without losing sharpness.",
                 "", "THE DESIGNS"] + [f"  {names[r['base']]}: {r['title']}" for r in records]
        if os.path.exists(credit):
            text += ["", "Some designs are based on other people's work: see 'Credits.txt'."]
            lines = open(credit, encoding="utf-8").read()
            for b, nm in names.items():
                lines = lines.replace(b, nm)
            z.writestr("Credits.txt", "\r\n".join(lines.splitlines()) + "\r\n")
        z.writestr("Read me first.txt", "\r\n".join(text) + "\r\n")
        if pictures:
            tmp = os.path.join(out, ".overview.jpg")
            _overview(pictures, tmp)
            z.write(tmp, "Overview.jpg", zipfile.ZIP_STORED)
            os.remove(tmp)
        for _k, to, src, packed in sorted(todo, key=lambda q: (order.index(q[0]), q[1])):
            z.write(src, to, packed)
    return path
