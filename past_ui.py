"""Past batches: everything saved before, from the output folder. Open a design to edit it, put designs back into Kept, save them again
for the sites and formats that are on now, or make their videos."""
import datetime
import json
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from vsg import batch, compliance, uploader
from vsg import sites as SITES

CELL = 176
WORDS = ("title", "adobe_title", "description", "keywords")


def _video_batches(root):
    """Folders of videos with their recipes, newest first."""
    out, top = [], os.path.join(root or "", "videos")
    for d, dirs, files in os.walk(root or ""):
        if "_recipes.json" in files:
            out.append(d)
        if d[len(root):].count(os.sep) >= 3:
            dirs[:] = []
    return sorted(out, key=lambda p: (os.path.getmtime(os.path.join(p, "_recipes.json")), p.startswith(top)), reverse=True)


def read(folder, kind):
    """The designs of a batch: [{c: as Create keeps them, name, pic: its picture or None}]. Designs of styles that are gone are left out."""
    out, seen = [], set()
    if kind == "videos":
        try:
            with open(os.path.join(folder, "_recipes.json"), encoding="utf-8") as fh:
                rows = list(json.load(fh).items())
        except (OSError, ValueError):
            return []
    else:
        rows = [(r.get("base", ""), r) for r in uploader.batch_records(folder)]
    for name, r in rows:
        try:
            mod = batch.CATEGORIES[r["category"]][1]
            if r["style"] not in mod.STYLES:
                continue
            key = (r["style"], r["seed"], r["W"], r["H"], json.dumps(r.get("params") or {}, sort_keys=True, default=str))
            if r.get("single_icon") and key in seen:                          # one icon out of a set that is here already
                continue
            seen.add(key)
            if kind == "videos":
                words = {k: v for k, v in (r.get("meta") or {}).items() if k in WORDS and v}
                pic = None
            else:
                words = {k: r[k] for k in WORDS if r.get(k)}
                pic = os.path.join(folder, "previews", r["base"] + ".jpg")
                pic = pic if os.path.exists(pic) else None
            s = {"category": r["category"], "W": r["W"], "H": r["H"], "mood": r.get("mood") or "random", "season": r.get("season"), "params": dict(r.get("params") or {}), "rand_size": r.get("ratio") or False, "mix": None}
            c = {"s": s, "style": r["style"], "seed": r["seed"], "season": r.get("season"), "meta": dict({"title": "", "keywords": []}, **words), "meta_override": words}
            if kind == "videos":
                c["recipe"] = dict(r, name=name)
            out.append({"c": c, "name": name, "pic": pic, "sig": r.get("sig"), "there": kind != "videos" or os.path.exists(os.path.join(folder, name))})
        except (KeyError, TypeError):
            continue
    return out


class PastMode:
    """Mixed into App."""

    def _past_open(self):
        w = getattr(self, "_past_win", None)
        if w is not None and w.winfo_exists():
            w.lift()
            return
        self._past_win = PastWindow(self)

    def _past_keep(self, items):
        """Put designs of a past batch into Kept. Their pictures are drawn anew behind the scenes, so Kept shows what saving them gives."""
        from vsg import prefetch
        new = [q for q in items if not any(self._same(k, q["c"]) for k in self.s_kept)]
        if not new:
            self.status.configure(text="Those are in Kept already")
            return 0
        self._undo_kept(f"put {len(new)} design{'s' if len(new) > 1 else ''} into Kept")
        other = []
        for q in new:
            c = {k: v for k, v in q["c"].items() if k != "recipe"}
            c["img"] = q["img"].copy() if q.get("img") is not None else Image.new("RGB", (320, max(80, round(320 * c["s"]["H"] / c["s"]["W"]))), "#888888")
            self.s_kept.append(c)
            s = c["s"]

            def drawn(f, c=c, q=q):
                try:
                    img = f.result()[0]
                except Exception as e:
                    self.q.put((f"Couldn't draw {c['style']} {c['seed']} again: {e}", {}))
                    return

                def show():
                    if changed(q, img):
                        other.append(c)
                        self.status.configure(text=f"{len(other)} design{'s look' if len(other) > 1 else ' looks'} different now: the app draws {'those styles' if len(other) > 1 else 'that style'} differently since then. The old files are still in their folder")
                    c["img"] = img
                    c.pop("_kept_ph", None)
                    c.pop("_pic", None)
                    self._b_later("_simple_draw_kept", 250)
                self.q.put((None, {"call": show}))
            args = (s["category"], c["style"], c["seed"], s["W"], s["H"], s["mood"], c.get("season") or s["season"], s["params"], 700)
            pool = prefetch.pool()
            try:
                pool.submit(prefetch.draw, *args).add_done_callback(drawn)
            except Exception:
                threading.Thread(target=lambda a=args, d=drawn: d(_Now(a)), daemon=True).start()
        self._kept_changed()
        self.s_kept_cv.yview_moveto(1.0)
        return len(new)


class _Now:
    """Draws when asked, for when there are no drawing processes."""

    def __init__(self, args):
        self.args = args

    def result(self):
        from vsg import prefetch
        return prefetch.draw(*self.args)


def changed(q, img):
    """Does the design look different from its picture in the batch?"""
    if q.get("pic") is None or q.get("img") is None:
        return False
    a, b = (compliance.dhash(i) for i in (q["img"], img))
    ca, cb = compliance.color_sig(q["img"]), compliance.color_sig(img)
    return bin(a ^ b).count("1") > 34 or (sum((x - y) ** 2 for x, y in zip(ca, cb)) / len(ca)) ** 0.5 > 30


class PastWindow(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app, self.gen, self.rows, self.items, self.on, self.photos, self.hot = app, 0, [], [], set(), {}, None
        self.title("Past batches")
        self.geometry("1120x720")
        self.minsize(820, 480)
        self.transient(app)
        self.root = app.settings()["out"]
        f = ttk.Frame(self, padding=14)
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)
        f.rowconfigure(1, weight=1)
        # ---- left: the batches
        top = ttk.Frame(f)
        top.grid(row=0, column=0, sticky="ew", padx=(0, 12), pady=(0, 6))
        ttk.Label(top, text="🔍").pack(side="left")
        self.find = tk.StringVar()
        e = ttk.Entry(top, textvariable=self.find)
        e.pack(side="left", fill="x", expand=True, padx=(6, 0))
        self.find.trace_add("write", lambda *a: self.fill())
        lf = ttk.Frame(f)
        lf.grid(row=1, column=0, sticky="ns", padx=(0, 12))
        self.tree = ttk.Treeview(lf, columns=("when", "what", "n"), show="headings", selectmode="browse", height=20)
        for c, t, w in (("when", "Saved", 146), ("what", "What", 184), ("n", "Designs", 62)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="w" if c != "n" else "e", stretch=False)
        sb = ttk.Scrollbar(lf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show())
        ttk.Button(f, text="📁 Look in another folder…", command=self.other).grid(row=2, column=0, sticky="ew", padx=(0, 12), pady=(8, 0))
        # ---- right: its designs
        hd = ttk.Frame(f)
        hd.grid(row=0, column=1, sticky="ew", pady=(0, 6))
        self.head = ttk.Label(hd, text="Looking for your batches…", font=("Segoe UI Semibold", 11))
        self.head.pack(side="left")
        ttk.Button(hd, text="Tick none", command=lambda: self.tick_all(False)).pack(side="right")
        ttk.Button(hd, text="Tick all", command=lambda: self.tick_all(True)).pack(side="right", padx=6)
        card = ttk.Frame(f, style="Card.TFrame", padding=1)
        card.grid(row=1, column=1, sticky="nsew")
        cv = self.cv = tk.Canvas(card, highlightthickness=0, bg=app.canvas_bg, yscrollincrement=1)
        sb = ttk.Scrollbar(card, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=lambda a, b: (sb.set(a, b), self.later()))
        sb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        cv.bind("<Configure>", lambda e: self.draw(True))
        cv.bind("<Button-1>", self.click)
        cv.bind("<Motion>", self.hover)
        ft = ttk.Frame(f)
        ft.grid(row=2, column=1, sticky="ew", pady=(8, 0))
        self.b_save = ttk.Button(ft, text="💾 Save again", style="Accent.TButton", command=self.save)
        self.b_save.pack(side="right")
        self.b_vid = ttk.Button(ft, text="🎞 Make videos", command=self.videos)
        self.b_vid.pack(side="right", padx=8)
        self.b_keep = ttk.Button(ft, text="👍 Put in Kept", command=self.keep)
        self.b_keep.pack(side="right")
        ttk.Button(ft, text="📂 Open folder", command=lambda: self.row and app._open_path(self.row["folder"])).pack(side="left")
        self.note = ttk.Label(f, text="Click a design to open and edit it. Tick designs to save them again for the sites and formats that are on now, or to put them back in Kept.", style="Hint.TLabel", wraplength=1080)
        self.note.grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.row, self.wait = None, None
        self.bind("<Escape>", lambda e: self.destroy())
        self.load()

    # ------------------------------------------------------------- the list
    def load(self):
        self.gen += 1
        gen, root = self.gen, self.root

        def work():
            rows = []
            for kind, folders in (("pictures", uploader.find_batches(root)), ("videos", _video_batches(root))):
                for d in folders:
                    try:
                        f = os.path.join(d, "metadata.json" if kind == "pictures" else "_recipes.json")
                        if kind == "pictures":
                            recs = uploader.batch_records(d)
                        else:
                            with open(f, encoding="utf-8") as fh:
                                recs = list(json.load(fh).values())
                        cats = list(dict.fromkeys(r.get("category", "") for r in recs))
                        told = " ".join([os.path.basename(d)] + cats + [r.get("title") or (r.get("meta") or {}).get("title", "") for r in recs] + [str(r.get("style", "")) for r in recs]).lower()
                        if recs:
                            rows.append({"folder": d, "kind": kind, "n": len(recs), "when": os.path.getmtime(f), "told": told,
                                         "what": ("🎞 " if kind == "videos" else "") + (cats[0] if len(cats) == 1 else f"{len(cats)} categories")})
                    except (OSError, ValueError, AttributeError):
                        continue
            rows.sort(key=lambda r: -r["when"])

            def show():
                if gen == self.gen and self.winfo_exists():
                    self.rows = rows
                    self.fill()
            self.app.q.put((None, {"call": show}))
        threading.Thread(target=work, daemon=True).start()

    def fill(self):
        words = self.find.get().lower().split()
        was = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(self.rows):
            if all(w in r["told"] for w in words):
                self.tree.insert("", "end", iid=str(i), values=(datetime.datetime.fromtimestamp(r["when"]).strftime("%b %d %Y, %H:%M"), r["what"], r["n"]))
        got = self.tree.get_children()
        if not got:
            self.head.configure(text="No batches found" if not words else "No batch fits that")
            self.row, self.items = None, []
            self.draw(True)
        elif was and was[0] in got:
            self.tree.selection_set(was[0])
        else:
            self.tree.selection_set(got[0])

    def other(self):
        d = filedialog.askdirectory(parent=self, initialdir=self.root if os.path.isdir(self.root) else None, title="Where are the batches?")
        if d:
            self.root = d
            self.head.configure(text="Looking for your batches…")
            self.load()

    # ------------------------------------------------------------- one batch
    def show(self):
        sel = self.tree.selection()
        if not sel or self.rows[int(sel[0])] is self.row:
            return
        r = self.row = self.rows[int(sel[0])]
        self.items, self.on, self.photos = read(r["folder"], r["kind"]), set(), {}
        self.gen += 1
        gen = self.gen
        sent = self.sent(r["folder"])
        gone = r["n"] - len(self.items)
        self.head.configure(text=f"{len(self.items)} design{'s' if len(self.items) != 1 else ''}" + (f"  ·  sent to {', '.join(sent)}" if sent else "") + (f"  ·  {gone} can't be opened" if gone > 0 and r["kind"] == "videos" else ""))
        self.b_save.configure(text="💾 Save again" if r["kind"] == "pictures" else "🎞 Make again at today's settings")
        self.cv.yview_moveto(0)
        self.draw(True)
        items = self.items

        def work():
            from vsg import prefetch
            for i, q in enumerate(items):
                if gen != self.gen:
                    return
                try:
                    if q["pic"]:
                        im = Image.open(q["pic"])
                        im.draft("RGB", (720, 720))
                        im = im.convert("RGB")
                        im.thumbnail((700, 700), Image.BILINEAR)
                    else:
                        c = q["c"]
                        s = c["s"]
                        args = (s["category"], c["style"], c["seed"], s["W"], s["H"], s["mood"], s["season"], s["params"], 420)
                        pool = prefetch.pool()
                        im = (pool.submit(prefetch.draw, *args).result() if pool is not None else prefetch.draw(*args))[0].convert("RGB")
                    q["img"] = im
                    t = im.copy()
                    t.thumbnail((CELL - 16, CELL - 46), Image.BILINEAR)
                    q["thumb"] = t
                except Exception:
                    q["img"] = q["thumb"] = None
                if i % 6 == 5 or i == len(items) - 1:
                    self.app.q.put((None, {"call": lambda: self.winfo_exists() and gen == self.gen and self.draw(True)}))
        threading.Thread(target=work, daemon=True).start()

    def sent(self, folder):
        """The sites that already have files of this batch."""
        at = os.path.normcase(os.path.abspath(folder)) + os.sep
        return [SITES.SITES[s]["label"] for s, h in uploader.load_history().items() if s in SITES.SITES and any(os.path.normcase(str(e.get("file", "") if isinstance(e, dict) else "")).startswith(at) for e in h.values())]

    # ------------------------------------------------------------- the pictures
    def later(self):
        if self.wait is None:
            self.wait = self.after(15, self._later)

    def _later(self):
        self.wait = None
        self.draw()

    def cols(self):
        return max(1, (self.cv.winfo_width() - 8) // CELL)

    def draw(self, new=False):
        cv, n = self.cv, self.cols()
        top, vh = cv.canvasy(0), cv.winfo_height()
        a, b = max(0, int(top // CELL)) * n, (int((top + vh) // CELL) + 1) * n
        sig = (a, b, n)
        if not new and sig == getattr(self, "_sig", None):
            return
        self._sig = sig
        cv.delete("all")
        cv.configure(scrollregion=(0, 0, cv.winfo_width(), max(vh, -(-len(self.items) // n) * CELL + 8)))
        ink, dim = ("#e8e8e8", "#8a8f95") if self.app.dark else ("#1c1c1c", "#6a6f75")
        for i in range(a, min(b, len(self.items))):
            q = self.items[i]
            x, y = 6 + i % n * CELL, 6 + i // n * CELL
            on = i in self.on
            cv.create_rectangle(x + 2, y + 2, x + CELL - 6, y + CELL - 6, fill="#262626" if self.app.dark else "#f0f0f0", outline="#57c8ff" if on else "", width=2)
            if q.get("thumb") is not None:
                ph = self.photos.get(i) or self.photos.setdefault(i, ImageTk.PhotoImage(q["thumb"], master=self))
                cv.create_image(x + CELL / 2 - 2, y + (CELL - 38) / 2 + 2, image=ph)
            else:
                cv.create_text(x + CELL / 2, y + (CELL - 38) / 2, text="…" if "thumb" not in q else "no picture", fill=dim)
            t = q["c"]["meta"].get("title") or q["name"]
            cv.create_text(x + 10, y + CELL - 40, anchor="nw", width=CELL - 24, text=t[:44] + ("…" if len(t) > 44 else ""), fill=ink if q["there"] else dim, font=("Segoe UI", 8))
            cv.create_rectangle(x + 10, y + 10, x + 30, y + 30, fill="#57c8ff" if on else "#111418", outline="#57c8ff" if on else "#8a8f95")
            if on:
                cv.create_text(x + 20, y + 20, text="✔", fill="#000000", font=("Segoe UI Semibold", 10))
        self.buttons()

    def buttons(self):
        n = len(self.on)
        for b in (self.b_save, self.b_keep, self.b_vid):
            b.state(["!disabled" if n else "disabled"])
        self.b_keep.configure(text=f"👍 Put {n} in Kept" if n else "👍 Put in Kept")

    def at(self, e):
        n = self.cols()
        x, y = e.x - 6, self.cv.canvasy(e.y) - 6
        c, r = int(x // CELL), int(y // CELL)
        i = r * n + c
        return (i, x - c * CELL < 38 and y - r * CELL < 38) if 0 <= c < n and 0 <= i < len(self.items) else None

    def hover(self, e):
        self.cv.configure(cursor="hand2" if self.at(e) else "")

    def click(self, e):
        got = self.at(e)
        if not got:
            return
        i, box = got
        if box:
            self.on ^= {i}
            self.draw(True)
        else:
            self.open(self.items[i])

    def tick_all(self, on):
        self.on = set(range(len(self.items))) if on else set()
        self.draw(True)

    def chosen(self):
        return [self.items[i] for i in sorted(self.on)]

    # ------------------------------------------------------------- what to do with them
    def open(self, q):
        """Open it on the Create page, with every option."""
        if q.get("img") is None:
            return
        app = self.app
        app._go("Create")
        app._b_open(None, dict({k: v for k, v in q["c"].items() if k != "recipe"}, img=q["img"]))
        self.withdraw()
        app.status.configure(text="Opened from a past batch. 👍 Keep it when you like it, then save. Esc goes back")
        self.destroy()

    def keep(self):
        n = self.app._past_keep(self.chosen())
        if n:
            self.note.configure(text=f"{n} design{'s are' if n > 1 else ' is'} in Kept now, on the Create page. Open them there to change them, or save them like any others.")

    def videos(self):
        app, todo = self.app, [dict({k: v for k, v in q["c"].items() if k != "recipe"}, img=q.get("img")) for q in self.chosen()]
        opt = app._video_opt()
        app._simple_videos_run(opt, app._with_moves(todo, opt))

    def save(self):
        app, todo = self.app, self.chosen()
        if self.row["kind"] == "videos":
            return app._simple_remake_run(self.row["folder"], app._video_opt(), {q["name"] for q in todo})
        s = app.settings()
        if not s["sites"]:
            messagebox.showinfo("Vector Studio", "Tick at least one site you sell on.", parent=self)
            return
        again = [x for x in self.sent(self.row["folder"]) if x in [SITES.SITES[k]["label"] for k in s["sites"]]]
        if again and not messagebox.askokcancel("Save again", f"This batch was already sent to {', '.join(again)}. Don't upload the same designs there twice: sites turn copies down.\n\nSave the files again anyway?", parent=self):
            return
        cands = []
        for q in todo:
            c, d = q["c"], q["c"]["s"]
            th = (q.get("img") or Image.new("RGB", (64, 64))).copy()
            th.thumbnail((360, 360))
            cands.append({"category": d["category"], "style": c["style"], "seed": c["seed"], "season": c["season"], "mood": d["mood"], "params": d["params"], "W": d["W"], "H": d["H"],
                          "palette": "", "meta": {}, "keep": True, "sig": (compliance.dhash(th), compliance.color_sig(th)), "thumb": th, "meta_override": c["meta_override"]})
        app.s_pb["maximum"], app.s_pb["value"] = len(cands), 0
        app._s_saving = -1
        if app._run_bg(lambda: batch.export(cands, s["fmt"], s["out"], True, app._progress, app.stop_flag.is_set, s["dedupe"], s["sites"], s["split_icons"], False, s["formats"]), "Saving again…"):
            app.s_status.configure(text=f"Saving {len(cands)} designs again…")
            self.note.configure(text=f"Saving {len(cands)} design{'s' if len(cands) > 1 else ''} again into a new folder. The old files stay as they are.")
        else:
            app._s_saving = False
