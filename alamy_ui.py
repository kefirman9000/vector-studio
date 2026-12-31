"""Upload › Alamy: log in, choose the genres, press one button. What it does is in vsg/alamy.py; this is the page.

  ① Your login      email and password, with a check that says in plain words what is wrong
  ② What to send    how many, which genres, icons or not, new designs or ones already made, colors, holiday, effects
  ③ Go              make and upload, or make and look first; how far along; what is left to do on Alamy's site
"""
import os
import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

from vsg import alamy, jobs, mixes, palettes, seasons, uploader

ALL = "Every genre"


class AlamyPanel(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master, padding=10)
        self.app, self.job, self._shown, self._tested, self._opened = app, None, None, None, False
        self.c = c = alamy.settled(app.ui.get("alamy"))
        self.n, self.icons = tk.IntVar(value=c["n"]), tk.BooleanVar(value=c["skip_icons"])
        self.source, self.order = tk.StringVar(value=alamy.SOURCES[c["source"]]), tk.StringVar(value=alamy.ORDERS[c["order"]])
        self.moods = {"Random": "random", **{m.capitalize(): m for m in palettes.MOODS if m != "random"}}
        self.seasons = {"None": "", **{s["label"]: k for k, s in seasons.SEASONS.items()}}
        self.mood = tk.StringVar(value=next((k for k, v in self.moods.items() if v == c["mood"]), "Random"))
        self.season = tk.StringVar(value=next((k for k, v in self.seasons.items() if v == c["season"]), "None"))
        self.effects, self.others = tk.BooleanVar(value=c["effects"]), tk.BooleanVar(value=c["others"])
        self.first = tk.BooleanVar(value=False)
        self.user, self.word = tk.StringVar(), tk.StringVar()
        self._build()
        self._show_genres()
        self.after(900, self._poll)

    # ------------------------------------------------------------------ layout
    def _build(self):
        hint = lambda parent, text: ttk.Label(parent, text=text, style="Hint.TLabel", wraplength=860 if parent is self else 400, justify="left")
        hint(self, "Vectors go to Alamy as an EPS with a JPG of the same name, which carries the caption and tags. Vector Studio makes both and puts them in the right folder.").pack(anchor="w", pady=(0, 8))

        ttk.Label(self, text="① Your Alamy login", style="Step.TLabel").pack(anchor="w")
        f = ttk.Frame(self)
        f.pack(anchor="w", pady=(4, 0))
        ttk.Label(f, text="Email").pack(side="left")
        ttk.Entry(f, textvariable=self.user, width=30).pack(side="left", padx=(6, 12))
        ttk.Label(f, text="Password").pack(side="left")
        e = ttk.Entry(f, textvariable=self.word, show="•", width=20)
        e.pack(side="left", padx=(6, 12))
        e.bind("<Return>", lambda _e: self._check())
        self.b_check = ttk.Button(f, text="Save and check", command=self._check)
        self.b_check.pack(side="left")
        self.l_login = ttk.Label(self, text="", style="Hint.TLabel", wraplength=860, justify="left")
        self.l_login.pack(anchor="w", pady=(4, 12))

        ttk.Label(self, text="② What to send", style="Step.TLabel").pack(anchor="w")
        g = ttk.Frame(self)
        g.pack(anchor="w", pady=(4, 0))

        def row(i, lab, w, more=None):
            ttk.Label(g, text=lab).grid(row=i, column=0, sticky="w", pady=3, padx=(0, 12))
            w.grid(row=i, column=1, sticky="w", pady=3)
            if more is not None:
                more.grid(row=i, column=2, sticky="w", padx=(12, 0))
        pick = lambda var, names, width=30: ttk.Combobox(g, textvariable=var, values=list(names), state="readonly", width=width)
        q = ttk.Frame(g)
        self.s_n = ttk.Spinbox(q, from_=1, to=500, width=6, textvariable=self.n, command=self._save)
        self.s_n.pack(side="left")
        ttk.Checkbutton(q, text=f"My first submission: send exactly {alamy.FIRST}", variable=self.first, command=self._first_set).pack(side="left", padx=(14, 0))
        row(0, "How many designs", q, hint(g, "Alamy asks for 3 in a first submission."))
        self.b_genres = ttk.Button(g, text="Choose genres…", command=self._genres)
        self.l_genres = hint(g, "")
        row(1, "Genres", self.b_genres, self.l_genres)
        row(2, "", ttk.Checkbutton(g, text="Skip icons", variable=self.icons, command=self._icons_set), hint(g, "Leaves out icon sets and single icons, also ones already made."))
        self.w_source = pick(self.source, alamy.SOURCES.values())
        self.l_unsent = hint(g, "")
        row(3, "Take", self.w_source, self.l_unsent)
        self.w_order = pick(self.order, alamy.ORDERS.values())
        row(4, "Order of those already made", self.w_order)
        self.w_mood = pick(self.mood, self.moods)
        row(5, "Colors of new ones", self.w_mood)
        self.w_season = pick(self.season, self.seasons)
        row(6, "Holiday for new ones", self.w_season)
        row(7, "", ttk.Checkbutton(g, text="Mix up the effects of new ones", variable=self.effects, command=self._save))
        row(8, "", ttk.Checkbutton(g, text="Also make files for the other sites I have ticked", variable=self.others, command=self._save), hint(g, "Only Alamy gets them now; the rest can go from All sites."))
        for w in (self.w_source, self.w_order, self.w_mood, self.w_season):
            w.bind("<<ComboboxSelected>>", lambda _e: self._save())
        self.s_n.bind("<FocusOut>", lambda _e: self._save())

        ttk.Label(self, text="③ Go", style="Step.TLabel").pack(anchor="w", pady=(12, 0))
        b = ttk.Frame(self)
        b.pack(anchor="w", pady=(4, 0))
        self.b_go = ttk.Button(b, text="⬆  Upload to Alamy", style="BigAccent.TButton", command=lambda: self._start(True))
        self.b_go.pack(side="left")
        self.b_make = ttk.Button(b, text="Make them, I'll look first", command=lambda: self._start(False))
        self.b_make.pack(side="left", padx=6)
        self.b_pause = ttk.Button(b, text="Pause", command=self._pause, state="disabled")
        self.b_pause.pack(side="left")
        self.b_stop = ttk.Button(b, text="Stop", command=lambda: self.job and self.job.stop(), state="disabled")
        self.b_stop.pack(side="left", padx=6)
        self.bar = ttk.Progressbar(self, length=560, maximum=1000)
        self.bar.pack(anchor="w", pady=(8, 2))
        self.l_job = ttk.Label(self, text="", wraplength=860, justify="left")
        self.l_job.pack(anchor="w")
        self.l_notes = hint(self, "")
        self.l_notes.pack(anchor="w", pady=(2, 0))
        d = ttk.Frame(self)
        d.pack(anchor="w", pady=(6, 0))
        self.b_look = ttk.Button(d, text="Look at them", command=self._look)
        self.b_csv = ttk.Button(d, text="List with supertags", command=lambda: self.app._open_path(self.job.state["csv"]))

        ttk.Label(self, text="After uploading", style="Step.TLabel").pack(anchor="w", pady=(12, 0))
        hint(self, "Alamy checks the files first. Then open Alamy Image Manager in My Alamy, select all the new vectors and set three things in one go: your pseudonym, License type “Royalty-free” and "
                   "Image type “Vector”. The gear there can save them as defaults. Captions and tags are already filled in.").pack(anchor="w", pady=(2, 4))
        z = ttk.Frame(self)
        z.pack(anchor="w")
        ttk.Button(z, text="Open My Alamy", command=lambda: webbrowser.open(alamy.MINE)).pack(side="left")
        ttk.Button(z, text="Alamy's upload rules", command=lambda: webbrowser.open(alamy.HELP)).pack(side="left", padx=6)

    # ------------------------------------------------------------------ choices
    def _save(self):
        try:
            n = int(self.n.get())
        except (tk.TclError, ValueError):
            n = self.c["n"]
        back = lambda names, var: next((k for k, v in names.items() if v == var.get()), None)
        self.c = alamy.settled({**self.c, "n": n, "skip_icons": self.icons.get(), "source": back(alamy.SOURCES, self.source), "order": back(alamy.ORDERS, self.order),
                                "mood": self.moods.get(self.mood.get(), "random"), "season": self.seasons.get(self.season.get(), ""), "effects": self.effects.get(), "others": self.others.get()})
        self.app.ui["alamy"] = dict(self.c)
        jobs._save("ui.json", self.app.ui)
        made = self.c["source"] != "new"
        self.w_order.configure(state="readonly" if made else "disabled")
        for w in (self.w_mood, self.w_season):
            w.configure(state="disabled" if self.c["source"] == "made" else "readonly")
        self._count()

    def _first_set(self):
        self.s_n.configure(state="disabled" if self.first.get() else "normal")

    def _icons_set(self):
        self._save()
        self._show_genres()

    def _show_genres(self):
        g = self.c["genres"]
        styles = len(alamy.mix(g, self.c["skip_icons"]))
        names = ALL if g is None else ", ".join(g[:4]) + (f" and {len(g) - 4} more" if len(g) > 4 else "")
        self.l_genres.configure(text=f"{names} ({styles} styles)")

    def _count(self):
        """How many designs are waiting: it reads every batch, so not on the window's thread."""
        root, c = getattr(self.app, "_out_cache", ""), dict(self.c)
        self._gen = gen = getattr(self, "_gen", 0) + 1
        self._unsent = None

        def work():
            try:
                n = len(alamy.unsent(root, c["genres"], c["skip_icons"], "newest"))
            except Exception:
                n = 0
            if gen == self._gen:
                self._unsent = n
        threading.Thread(target=work, daemon=True, name="alamy-count").start()

    def _genres(self):
        win = tk.Toplevel(self)
        win.title("Genres for Alamy")
        win.transient(self.winfo_toplevel())
        win.geometry("740x720")
        top = ttk.Frame(win, padding=(14, 12, 14, 4))
        top.pack(fill="x")
        ttk.Label(top, text="Which genres?", style="Title.TLabel").pack(anchor="w")
        ttk.Label(top, text="What you tick comes up equally often; a category with all of its groups counts once. The number is how many styles it has.", style="Hint.TLabel", wraplength=690, justify="left").pack(anchor="w", pady=(2, 8))
        r = ttk.Frame(top)
        r.pack(fill="x")
        find = tk.StringVar()
        ttk.Label(r, text="Find").pack(side="left")
        ttk.Entry(r, textvariable=find, width=20).pack(side="left", padx=(6, 12))
        ready = tk.StringVar(value="Ready-made choices")
        cb = ttk.Combobox(r, textvariable=ready, values=list(mixes.PRESETS), state="readonly", width=24)
        cb.pack(side="left")
        ttk.Button(r, text="All", width=6, command=lambda: put(lambda _g: True)).pack(side="left", padx=(12, 4))
        ttk.Button(r, text="None", width=6, command=lambda: put(lambda _g: False)).pack(side="left")
        low = ttk.Frame(win, padding=(14, 8))
        low.pack(side="bottom", fill="x")
        said = ttk.Label(low, text="", style="Hint.TLabel")
        said.pack(side="left")
        from app import ScrollFrame
        sf = ScrollFrame(win)
        sf.pack(fill="both", expand=True, padx=8)
        on, rows, of = {}, [], {}                                             # genre: ticked?; [(words, widget, kind)]; category: its groups
        was = self.c["genres"]

        def say():
            n = len(alamy.mix(chosen(), self.c["skip_icons"])) if any(v.get() for v in on.values()) else 0
            said.configure(text=f"{n} styles" if n else "Tick at least one.")

        def chosen():
            return alamy.tidy([g for g, v in on.items() if v.get()])

        def whole(cat):                                                       # a category ticks its groups along
            for g in of.get(cat, ()):
                on[g].set(on[cat].get())
            say()

        def part(cat):
            on[cat].set(all(on[g].get() for g in of[cat]))
            say()

        def put(rule):
            for g, v in on.items():
                v.set(bool(rule(g)))
            for cat, G in of.items():
                on[cat].set(all(on[g].get() for g in G))
            say()
        cb.bind("<<ComboboxSelected>>", lambda _e: use())

        def use():
            w = mixes.weights(ready.get(), getattr(self.app, "_out_cache", "") or "output")
            if not w:
                messagebox.showinfo("Alamy", "There are no sales reports yet. Import one on the Results page first.", parent=win)
                return
            put(lambda g: w.get(g.partition(alamy.SIGN)[0], 0) > 0)
        ticked = lambda g: was is None or g in was or g.partition(alamy.SIGN)[0] in was
        for head, cats in alamy.genres(self.c["skip_icons"]):
            h = ttk.Frame(sf.body)
            ttk.Label(h, text=head, style="Step.TLabel").pack(side="left")
            names = [c for c, _n, _g in cats]
            ttk.Button(h, text="All / none", command=lambda names=names: (lambda to: [(on[c].set(to), whole(c)) for c in names])(not all(on[c].get() for c in names))).pack(side="left", padx=10)
            rows.append(("", h, names))
            for c, n, G in cats:
                on[c] = tk.BooleanVar(value=ticked(c))
                w = ttk.Checkbutton(sf.body, text=f"{c}  ({n})", variable=on[c], command=lambda c=c: whole(c))
                rows.append((" ".join([head, c, *(g for g, _k in G)]).lower(), w, None))
                if G:
                    of[c] = [g for g, _k in G]
                for g, k in G:
                    on[g] = tk.BooleanVar(value=ticked(g))
                    rows.append((f"{head} {g}".lower(), ttk.Checkbutton(sf.body, text=f"{g.partition(alamy.SIGN)[2]}  ({k})", variable=on[g], command=lambda c=c: part(c)), c))
                if G:
                    on[c].set(all(on[g].get() for g in of[c]))

        def lay(*_):
            words = find.get().lower().split()
            for _t, w, _k in rows:
                w.pack_forget()
            for t, w, kind in rows:
                if isinstance(kind, list):
                    if not words or any(all(q in t2 for q in words) for t2, _w, k2 in rows if any(c.lower() in t2 for c in kind) and not isinstance(k2, list)):
                        w.pack(anchor="w", pady=(12, 2), padx=4)
                elif all(q in t for q in words):
                    w.pack(anchor="w", padx=(34 if kind else 12, 0))
            sf.cv.yview_moveto(0)
        find.trace_add("write", lay)
        lay()
        say()

        def keep():
            got = chosen()
            if not any(v.get() for v in on.values()):
                return
            everything = all(v.get() for v in on.values())
            self.c["genres"] = None if everything else got
            self._save()
            self._show_genres()
            win.destroy()
        ttk.Button(low, text="Use these", style="Accent.TButton", command=keep).pack(side="right")
        ttk.Button(low, text="Cancel", command=win.destroy).pack(side="right", padx=6)
        self._gwin = {"win": win, "on": on, "find": find, "keep": keep, "put": put, "whole": whole, "rows": rows}

    # ------------------------------------------------------------------ login
    def _read_login(self):
        """The saved login (asks the keychain, so only once the page is open)."""
        lg = uploader.load_logins()[alamy.SITE]
        self.user.set(lg["username"])
        self.l_login.configure(text=f"Saved ({lg['source']}). Leave the password empty to keep it." if lg["username"] and lg["password"] else
                               "The email and password you sign in to alamy.com with. The password is kept in " + (uploader.keychain_name() or "a settings file only you can read") + ".")

    def _check(self):
        user, word = self.user.get().strip(), self.word.get()
        lg = uploader.load_logins()[alamy.SITE]
        if not user or not word and not (lg["password"] and lg["username"] == user):
            self.l_login.configure(text="Type your Alamy email and password first.")
            return
        if word or lg["source"] != uploader.APP:
            try:
                uploader.save_login(alamy.SITE, user, word or lg["password"], remote_dir=lg["remote_dir"])
            except Exception as e:
                self.l_login.configure(text=f"The login couldn't be saved: {e}")
                return
            self.word.set("")
        self.l_login.configure(text="Connecting to Alamy…")
        self.b_check.configure(state="disabled")
        enc = bool(self.app.ui.get("upload_enc_only", False))
        threading.Thread(target=lambda: setattr(self, "_tested", alamy.check_login(enc)), daemon=True, name="alamy-login").start()

    # ------------------------------------------------------------------ go
    def busy(self):
        return bool(self.job and self.job.is_alive())

    def _maker(self):
        """How new designs are made: with the size and look of the Create page, and the choices of this one."""
        s, c = {**self.app._link_fallback(), **self.app.settings()}, dict(self.c)
        others = [q for q in s["sites"] if q != alamy.SITE] if c["others"] else []

        def make(n, cats, progress, should_stop):
            from vsg import makeproc
            os.makedirs(s["out"], exist_ok=True)
            return makeproc.run(dict(count=n, mood=c["mood"], fmt=s["fmt"], out_root=s["out"], embed_xmp=s["embed"], seed=None, check_history=True, season=c["season"] or None,
                                     sites=[alamy.SITE] + others, rp_dict=dict(s["params"]), split_icons=False, swatches=False, formats=None, mix=c["effects"], cats=cats,
                                     rand_size=s.get("rand_size", False)), progress, should_stop)
        return s["out"], make

    def _start(self, upload):
        self._save()
        if self.busy():
            return
        if upload and self.app.up_panel.uploader_running():
            messagebox.showinfo("Alamy", "Another upload is still running under All sites. Wait for it, or stop it first.", parent=self)
            return
        c = {**self.c, **({"n": alamy.FIRST} if self.first.get() else {})}
        if upload:
            lg = uploader.load_logins()[alamy.SITE]
            if not (lg["username"] and lg["password"]):
                self.l_login.configure(text="Type your Alamy email and password first, then press Save and check.")
                return
            what = {"new": f"make {c['n']} new designs and send them", "made": f"send up to {c['n']} designs that are already made", "both": f"send {c['n']} designs, and make the ones that are missing"}[c["source"]]
            if not messagebox.askyesno("Upload to Alamy", f"Vector Studio will {what} to Alamy.\n\nFiles that wait for Alamy's check can't be deleted there. Go ahead?", parent=self):
                return
        root, make = self._maker()
        self.job = alamy.Job(c, root, make, upload, bool(self.app.ui.get("upload_enc_only", False)))
        self.job.start()

    def _pause(self):
        if self.busy() and self.job.up:
            self.job.pause(not self.job.up.paused)

    def _look(self):
        self.app.nb.select(self.app.tab_upload)
        self.app.up_nb.select(0)
        self.app.up_panel.site_on[alamy.SITE].set(True)
        self.app.up_panel.tick_only(self.job.state["folder"])

    # ------------------------------------------------------------------ live view
    def _poll(self):
        if not self.winfo_exists():
            return
        if self.winfo_ismapped():
            if not self._opened:                                              # first look at the page
                self._opened = True
                self._read_login()
                self.first.set(alamy.sent_count() == 0)
                self._first_set()
                self._save()
            self._refresh()
        self.after(400, self._poll)

    def _refresh(self):
        if self._tested:
            (ok, text), self._tested = self._tested, None
            self.l_login.configure(text=("✓ " if ok else "✗ ") + text)
            self.b_check.configure(state="normal")
        n = getattr(self, "_unsent", None)
        self.l_unsent.configure(text="Counting the designs already made…" if n is None else f"{n} designs already made fit these choices and weren't sent yet.")
        if not self.job:
            return
        st, busy = self.job.state, self.busy()
        now = (st["stage"], st["text"], st["part"], len(st["notes"]), busy)
        if now == self._shown:
            return
        ended = self._shown and self._shown[-1] and not busy
        self._shown = now
        self.bar.configure(value=int(1000 * (st["part"] or 0)))
        self.l_job.configure(text=("✓ " if st["stage"] == "done" else "✗ " if st["stage"] == "error" else "") + st["text"])
        self.l_notes.configure(text="\n".join(st["notes"][-6:]))
        for w in (self.b_go, self.b_make):
            w.configure(state="disabled" if busy else "normal")
        self.b_stop.configure(state="normal" if busy else "disabled")
        self.b_pause.configure(state="normal" if st["stage"] in ("uploading", "paused") and busy else "disabled", text="Resume" if st["stage"] == "paused" else "Pause")
        for w, there in ((self.b_look, not busy and st["folder"] and not st["sent"]), (self.b_csv, not busy and st["csv"])):
            w.pack_forget()
            if there:
                w.pack(side="left", padx=(0, 6))
        if ended:
            if st["sent"]:
                self.first.set(False)
                self._first_set()
            self._count()
            self.app._refresh_upload()
