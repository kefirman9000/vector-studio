"""The upload panel: tick the batches, the sites and (if you like) which design goes where, then one click.

Used as the Advanced › Upload tab and as a window from Simple mode. The sending itself is vsg/uploader.py.
"""
import datetime
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from PIL import Image, ImageTk

from vsg import alamy, batch, uploader
from vsg import sites as SITES

ON, OFF = "☑", "☐"
STATE_WORDS = {"waiting": "Waiting", "connecting": "Connecting…", "uploading": "Uploading", "paused": "Paused",
               "stopped": "Stopped", "error": "Couldn't upload", "finished": "Done ✔",
               "finished with errors": "Done, with problems", "tidying up": "Removing a half-sent file…",
               "taking in": "Waiting for Dreamstime to take the JPGs in…"}
CSV_ON_WEBSITE = ("adobe", "shutterstock", "depositphotos", "123rf", "freepik", "vecteezy", "pond5")


class UploadPanel(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master, padding=8)
        self.app = app
        self.uploader = None
        self.watchers = []
        self.batches = []            # [(folder, records)]
        self.batch_on = {}           # folder -> bool
        self.extra_folders = []
        self.cell = {}               # (folder, base) -> {site: bool}
        self.rows = {}               # iid -> (folder, rec)
        self.thumbs = {}
        self.plans = {}
        self._plan_gen = 0
        self.srow = {}
        self._scan = None            # None, "busy", or "again" when something changed while it looked
        self._thumb_gen = 0
        self._only = None            # a folder: tick that one and no other as soon as the batches are known
        self.site_on = {s: tk.BooleanVar(value=s in app.ui.get("upload_sites", SITES.SITE_ORDER)) for s in SITES.SITE_ORDER}
        self.skip_sent = tk.BooleanVar(value=app.ui.get("upload_skip_sent", True))
        self.enc_only = tk.BooleanVar(value=app.ui.get("upload_enc_only", False))
        self.dt_auto = tk.BooleanVar(value=app.ui.get("upload_dt_auto", True))
        self.only_new = tk.BooleanVar(value=app.ui.get("upload_only_new", True))
        self._build()
        # no scan of the output folder here: the app refreshes this panel each time the Upload page is shown, so
        # start-up doesn't read every batch's metadata (that can be thousands of records) for a page not yet open

    # ------------------------------------------------------------------ layout
    def _build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text="① What to upload", style="Step.TLabel").pack(side="left")
        ttk.Button(top, text="Add a folder…", command=self._add_folder).pack(side="right")
        ttk.Button(top, text="↻ Refresh", command=self.refresh).pack(side="right", padx=4)
        ttk.Checkbutton(top, text="Hide batches already fully sent", variable=self.only_new,
                        command=lambda: (self._save_opts(), self.refresh())).pack(side="right", padx=10)
        self.btree = ttk.Treeview(self, columns=("on", "batch", "designs", "made", "status"), show="headings", height=4)
        for c, t, w in (("on", "", 30), ("batch", "Batch", 330), ("designs", "Designs", 70), ("made", "Made", 130),
                        ("status", "Already sent", 420)):
            self.btree.heading(c, text=t)
            self.btree.column(c, width=w, anchor="w", stretch=c in ("batch", "status"))
        self.btree.pack(fill="x", pady=(4, 6))
        self.btree.bind("<Button-1>", self._batch_click)

        ttk.Label(self, text="② Where to send it", style="Step.TLabel").pack(anchor="w")
        self.sgrid = ttk.Frame(self)
        self.sgrid.pack(fill="x", pady=(2, 6))
        self.srow = {}

        head = ttk.Frame(self)
        head.pack(fill="x")
        ttk.Label(head, text="Which design goes where", font=("Segoe UI Semibold", 10)).pack(side="left")
        ttk.Label(head, text="  Click a box to leave a design off a site; click a site's name to tick or untick its "
                             "whole column.", style="Hint.TLabel").pack(side="left")
        wrap = ttk.Frame(self)            # packed last (see below) so it takes only the space that's left
        self.dtree = ttk.Treeview(wrap, columns=tuple(SITES.SITE_ORDER), show="tree headings", height=8)
        self.dtree.heading("#0", text="Design")
        self.dtree.column("#0", width=420, stretch=True)
        for s in SITES.SITE_ORDER:
            self.dtree.heading(s, text=SITES.SITES[s]["label"], command=lambda s=s: self._toggle_column(s))
            self.dtree.column(s, width=96, anchor="center", stretch=False)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.dtree.yview)
        self.dtree.configure(yscrollcommand=sb.set)
        self.dtree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.dtree.bind("<Button-1>", self._design_click)
        try:
            ttk.Style().configure("Up.Treeview", rowheight=40)
            self.dtree.configure(style="Up.Treeview")
        except tk.TclError:
            pass

        opts = ttk.Frame(self)
        ttk.Checkbutton(opts, text="Skip files already sent", variable=self.skip_sent,
                        command=lambda: (self._save_opts(), self._work_out_plans())).pack(side="left")
        ttk.Checkbutton(opts, text="Encrypted connections only", variable=self.enc_only, command=self._save_opts).pack(side="left", padx=12)
        ttk.Checkbutton(opts, text="Send the Dreamstime CSV by itself once Dreamstime has the files", variable=self.dt_auto,
                        command=self._save_opts).pack(side="left")

        bar = ttk.Frame(self)
        self.b_go = ttk.Button(bar, text="⬆  Upload everything ticked", style="BigAccent.TButton", command=self.start)
        self.b_go.pack(side="left")
        self.b_pause = ttk.Button(bar, text="Pause", command=self.toggle_pause, state="disabled")
        self.b_pause.pack(side="left", padx=6)
        self.b_stop = ttk.Button(bar, text="Stop", command=lambda: self.uploader and self.uploader.stop(), state="disabled")
        self.b_stop.pack(side="left")
        self.b_dt = ttk.Button(bar, text="Send Dreamstime CSV now", command=self._send_dt_now)
        self.b_dt.pack(side="right")
        self.b_csv = ttk.Button(bar, text="📂 CSVs for the sites", command=self._open_csv_folder)
        self.b_csv.pack(side="right", padx=6)
        self.summary = ttk.Label(bar, text="", style="Hint.TLabel")
        self.summary.pack(side="left", padx=12)
        self.log = tk.Text(self, height=4, wrap="word", font=("Segoe UI", 9), relief="flat")
        self.log.pack(side="bottom", fill="x")
        self._build_link_row()
        bar.pack(side="bottom", fill="x", pady=8)
        opts.pack(side="bottom", fill="x")
        wrap.pack(fill="both", expand=True, pady=(2, 6))

    def _build_link_row(self):
        """A pointer to Upload › Dreamstime (the browser extension), and what it's doing."""
        row = ttk.Frame(self)
        row.pack(side="bottom", fill="x", pady=(0, 4))
        ttk.Label(row, text="Dreamstime browser extension:").pack(side="left")
        ttk.Button(row, text="Dreamstime tab ›", command=lambda: self.app._go_dreamstime()).pack(side="left", padx=6)
        ttk.Button(row, text="Alamy tab ›", command=lambda: self.app._go_alamy()).pack(side="left", padx=(0, 6))
        self.link_bar = ttk.Progressbar(row, length=160, maximum=1000, mode="determinate")
        self.link_bar.pack(side="left", padx=(10, 0))
        self.link_state = ttk.Label(row, text="", style="Hint.TLabel")
        self.link_state.pack(side="left", padx=10)
        self.after(1500, self._poll_link)

    def _poll_link(self):
        from vsg import bridge
        if not self.winfo_exists():
            return
        if not bridge.running():
            txt = "link off: " + (bridge.start_error() or "not started")
        else:
            bits = []
            rep = bridge.last_report()
            if rep and rep.get("limit") is not None:
                bits.append(f"Dreamstime week: {rep.get('left')} of {rep.get('limit')} left")
            j = bridge._state.get("job")
            frac = None
            if j:
                st = j.status()
                if st["stage"] == "uploading":
                    step = st.get("step")
                    if step == "intake":
                        t, left = st.get("jpg_total") or 0, st.get("intake_left") or 0
                        what, frac = f"2/4 Dreamstime has taken in {t - left} of {t} JPGs", (t - left) / t if t else None
                    elif step == "vectors":
                        what, frac = f"3/4 vector {st.get('eps_done', 0)} of {st.get('eps_total', 0)}", \
                            st.get("eps_done", 0) / max(1, st.get("eps_total", 0))
                    else:
                        what, frac = f"1/4 JPG {st.get('jpg_done', 0)} of {st.get('jpg_total', 0)}", \
                            st.get("jpg_done", 0) / max(1, st.get("jpg_total", 0))
                else:
                    what = {"waiting_csv": "4/4 sending the CSV", "csv_sent": "done; the extension submits them",
                            "error": "problem (see the extension)", "stopped": "stopped", "starting": "starting"
                            }.get(st["stage"], st["stage"])
                    frac = 1.0 if st["stage"] == "csv_sent" else None
                bits.append(f"extension job ({st['designs']} designs): {what}")
            self.link_bar.configure(value=int(1000 * frac) if frac is not None else 0)
            if bridge.port() and bridge.port() != bridge.PORT:
                bits.append(f"on port {bridge.port()}")
            txt = " · ".join(bits) or "ready (waiting for the extension; press Connect in its popup)"
        self.link_state.configure(text=txt)
        self.after(1500, self._poll_link)

    # ------------------------------------------------------------------ data
    def _out_root(self):
        try:
            return self.app.out.get()
        except Exception:
            return ""

    def refresh(self):
        """Look through the batches again. That means thousands of files, so it is done off the window's thread; until it is
        ready nothing can be sent (the ticks on the page may be old)."""
        if self._scan:
            self._scan = "again"
            return
        self._scan = "busy"
        self._plan_gen += 1                                    # what is being counted now is out of date
        if not self.uploader_running():
            self.b_go.configure(state="disabled")
            self.summary.configure(text="Looking through your batches…")
        root, last, extra = self._out_root(), getattr(self.app, "last_folder", None), list(self.extra_folders)

        def work():
            try:
                found, err = self._look(root, last, extra), None
            except Exception as e:
                found, err = [], e
            self.app.q.put((f"Couldn't look through the batches: {err}" if err else None, {"call": lambda: self._found(found, err)}))
        threading.Thread(target=work, daemon=True, name="upload-look").start()

    def tick_only(self, folder):
        self._only = folder
        self.refresh()

    def _look(self, root, last, extra):
        """[(folder, records, when made, status, anything unsent?)], newest first. Runs in a thread: no widgets here."""
        folders = uploader.find_batches(root)
        for f in [last] + extra:
            if f and os.path.isdir(f) and f not in folders and os.path.exists(os.path.join(f, "metadata.json")):
                folders.insert(0, f)
        hist = uploader.load_history()
        out = []
        for f in folders[:60]:
            recs = uploader.batch_records(f)
            if not recs:
                continue
            try:
                made = datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(f, "metadata.json"))).strftime("%b %d, %H:%M")
                out.append((f, recs, made, *self._batch_status(f, recs, hist)))
            except OSError:                                    # moved or deleted while we looked
                continue
        return out

    def _found(self, found, err=None):
        if not self.winfo_exists():
            return
        again, self._scan = self._scan == "again", None
        if again:
            return self.refresh()
        if err:
            if not self.uploader_running():
                self.summary.configure(text="Couldn't look through the batches (see the log). Press Refresh to try again.")
            return
        if self._only:
            self.batch_on = {f: f == self._only for f in [*self.batch_on, *(x[0] for x in found), self._only]}
            self._only = None
        self.batches = []
        self.btree.delete(*self.btree.get_children())
        for f, recs, made, status, unsent in found:
            if self.only_new.get() and not unsent and f not in self.extra_folders:
                continue
            self.batches.append((f, recs))
            if f not in self.batch_on:
                self.batch_on[f] = bool(unsent) and len([b for b in self.batch_on.values() if b]) < 3
            self.btree.insert("", "end", iid=f, values=(ON if self.batch_on[f] else OFF, os.path.basename(f), len(recs), made, status))
        self._fill_sites()
        self._fill_designs()

    def _batch_status(self, folder, recs, hist):
        bits, unsent, shas = [], False, {}                     # shas: most sites share the same files
        for s in SITES.SITE_ORDER:
            if SITES.SITES[s].get("manual"):       # uploaded by hand: never counts as waiting to be sent
                continue
            if not any(s in r.get("files", {}) for r in recs):
                continue
            index, sent, n = uploader.site_index(folder, s), hist.get(s, {}), 0
            files = [p for r in recs for p in uploader.design_files(folder, s, r, index)]
            if not files:
                continue
            for p in files:
                if p not in shas:
                    shas[p] = uploader.file_sha256(p)
                n += shas[p] in sent
            if n < len(files):
                unsent = True
            if n:
                bits.append(f"{SITES.SITES[s]['short']} {n}/{len(files)}")
        return (", ".join(bits) or "not sent yet"), unsent

    def _chosen_batches(self):
        return [(f, r) for f, r in self.batches if self.batch_on.get(f)]

    def _fill_sites(self):
        for w in self.sgrid.winfo_children():
            w.destroy()
        self.srow = {}
        logins = uploader.load_logins()
        present = {s for f, recs in self._chosen_batches() for r in recs for s in r.get("files", {})}
        for c, h in enumerate(("", "Site", "Login", "What will happen", "Progress")):
            ttk.Label(self.sgrid, text=h, style="Hint.TLabel").grid(row=0, column=c, sticky="w", padx=4)
        # only the sites that matter now: ones you sell on, have a login for, or have files for; the rest behind a toggle
        sell = getattr(self.app, "site_vars", {})
        if not hasattr(self, "show_all_sites"):
            self.show_all_sites = tk.BooleanVar(value=False)
        hidden = [s for s in SITES.SITE_ORDER if s not in present and not (sell.get(s) and sell[s].get())
                  and not all(logins.get(s, {}).get(k) for k in ("username", "password", "host"))]
        order = [s for s in SITES.SITE_ORDER if s not in hidden or self.show_all_sites.get()]
        for i, s in enumerate(order, start=1):
            if SITES.SITES[s].get("manual"):           # iStock: no FTP, the folder is dragged into ESP
                ttk.Label(self.sgrid, text=SITES.SITES[s]["label"], width=14).grid(row=i, column=1, sticky="w", padx=4)
                b = ttk.Button(self.sgrid, text="📂 Open folders", command=lambda s=s: self._open_site_folders(s))
                b.grid(row=i, column=2, sticky="w", padx=4)
                if s not in present:
                    b.state(["disabled"])
                ttk.Label(self.sgrid, text=("upload by hand: drag the files into ESP (no FTP)" if s in present
                                            else "nothing made for this site"), style="Hint.TLabel", width=46
                          ).grid(row=i, column=3, sticky="w", padx=4)
                continue
            lg = logins.get(s, {})
            ok = bool(lg.get("username") and lg.get("password") and lg.get("host"))
            usable = ok and s in present
            var = self.site_on[s] if usable else tk.BooleanVar(value=False)    # unusable rows show unticked
            cb = ttk.Checkbutton(self.sgrid, variable=var, command=self._sites_changed)
            cb.grid(row=i, column=0, sticky="w")
            if not usable:
                cb.state(["disabled"])
            ttk.Label(self.sgrid, text=SITES.SITES[s]["label"], width=14).grid(row=i, column=1, sticky="w", padx=4)
            if ok:
                ttk.Label(self.sgrid, text="✔ saved", style="Good.TLabel").grid(row=i, column=2, sticky="w", padx=4)
            else:
                b = ttk.Button(self.sgrid, text="Add login…", command=lambda s=s: self._go_logins(s))
                b.grid(row=i, column=2, sticky="w", padx=4)
            what = ttk.Label(self.sgrid, text="" if s in present else "nothing made for this site", style="Hint.TLabel", width=46)
            what.grid(row=i, column=3, sticky="w", padx=4)
            pb = ttk.Progressbar(self.sgrid, length=220, mode="determinate", maximum=1000)
            pb.grid(row=i, column=4, sticky="w", padx=4)
            st = ttk.Label(self.sgrid, text="", style="Hint.TLabel")
            st.grid(row=i, column=5, sticky="w", padx=4)
            self.srow[s] = {"ok": ok and s in present, "what": what, "bar": pb, "state": st}
        if hidden:
            ttk.Checkbutton(self.sgrid, text=(f"Show all sites ({len(hidden)} hidden: not ticked, no login, nothing made)"),
                            variable=self.show_all_sites, command=self._fill_sites).grid(row=len(order) + 1, column=1, columnspan=4,
                                                                                          sticky="w", padx=4, pady=(4, 0))
        self.sgrid.columnconfigure(3, weight=1)

    def _load_thumbs(self, todo):
        """The little pictures of these rows [(iid, folder, base)], read in a thread and put in a few at a time."""
        self._thumb_gen += 1
        gen = self._thumb_gen

        def show(some):
            for iid, key, im in some:
                if key not in self.thumbs:
                    self.thumbs[key] = ImageTk.PhotoImage(im) if im else ""
                if self.thumbs[key] and self.dtree.exists(iid):
                    self.dtree.item(iid, image=self.thumbs[key])

        def work():
            some = []
            for iid, folder, base in todo:
                if gen != self._thumb_gen:                     # other batches were ticked meanwhile
                    break
                try:
                    with Image.open(os.path.join(folder, "previews", base + ".jpg")) as im:
                        im.draft("RGB", (104, 72))             # a JPEG can be read small right away
                        im.thumbnail((52, 36))
                        im = im.convert("RGB")
                except (OSError, ValueError):
                    im = None
                some.append((iid, (folder, base), im))
                if len(some) >= 24:
                    self.app.q.put((None, {"call": lambda some=some: self.winfo_exists() and show(some)}))
                    some = []
            if some:
                self.app.q.put((None, {"call": lambda: self.winfo_exists() and show(some)}))
        if todo:
            threading.Thread(target=work, daemon=True, name="upload-thumbs").start()

    def _fill_designs(self):
        self.dtree.delete(*self.dtree.get_children())
        self.rows, todo = {}, []
        no_icons = alamy.settled(self.app.ui.get("alamy")).get("skip_icons")
        shown = [s for s in SITES.SITE_ORDER if self.srow.get(s, {}).get("ok") and self.site_on[s].get()]
        self.dtree.configure(displaycolumns=tuple(shown) if shown else ())
        for f, recs in self._chosen_batches():
            for r in recs:
                key = (f, r["base"])
                c = self.cell.setdefault(key, {})
                vals = []
                for s in SITES.SITE_ORDER:
                    has = s in r.get("files", {})
                    c.setdefault(s, has and not (s == "dreamstime" and batch.icons_rest() and (r.get("single_icon") or batch.is_icon(r.get("category"), r.get("style")))) and not (s == "alamy" and not alamy.takes(r, None, no_icons)))      # (icons are on hold there)
                    vals.append((ON if c[s] else OFF) if has else "–")
                title = (r.get("adobe_title") or r.get("title") or r["base"])[:80]
                iid = f"{f}|{r['base']}"
                self.dtree.insert("", "end", iid=iid, text="  " + title, image=self.thumbs.get(key, ""), values=vals)
                if key not in self.thumbs:
                    todo.append((iid, f, r["base"]))
                self.rows[iid] = (f, r)
        self._load_thumbs(todo)
        self._work_out_plans()

    # ------------------------------------------------------------------ clicks
    def _batch_click(self, e):
        iid = self.btree.identify_row(e.y)
        if not iid or self.uploader_running():
            return
        self.batch_on[iid] = not self.batch_on.get(iid)
        self.btree.set(iid, "on", ON if self.batch_on[iid] else OFF)
        self._fill_sites()
        self._fill_designs()

    def _design_click(self, e):
        if self.dtree.identify_region(e.x, e.y) != "cell" or self.uploader_running():
            return
        iid = self.dtree.identify_row(e.y)
        col = self.dtree.identify_column(e.x)          # "#1".. in display order
        if not iid or col == "#0":
            return
        shown = list(self.dtree["displaycolumns"])
        idx = int(col[1:]) - 1
        if idx < 0 or idx >= len(shown):
            return
        s = shown[idx]
        f, r = self.rows[iid]
        if s not in r.get("files", {}):
            return
        c = self.cell[(f, r["base"])]
        c[s] = not c[s]
        self.dtree.set(iid, s, ON if c[s] else OFF)
        self._work_out_plans()

    def _toggle_column(self, s):
        if self.uploader_running():
            return
        keys = [(f, r["base"]) for f, r in self.rows.values() if s in r.get("files", {})]
        on = not all(self.cell[k][s] for k in keys)
        for iid, (f, r) in self.rows.items():
            if s in r.get("files", {}):
                self.cell[(f, r["base"])][s] = on
                self.dtree.set(iid, s, ON if on else OFF)
        self._work_out_plans()

    def _sites_changed(self):
        self._save_opts()
        self._fill_designs()

    def _add_folder(self):
        d = filedialog.askdirectory(initialdir=self._out_root())
        if d:
            if not os.path.exists(os.path.join(d, "metadata.json")):
                messagebox.showinfo("Upload", "That folder isn't a Vector Studio batch (it has no metadata.json).")
                return
            self.extra_folders.append(d)
            self.batch_on[d] = True
            self.refresh()

    def _open_site_folders(self, site):
        """Open each ticked batch's folder for a site that's uploaded by hand (iStock)."""
        dirs = []
        for f, _r in self._chosen_batches():
            own = os.path.join(f, "sites", site)            # older batches had a folder per site
            if os.path.isdir(own):
                dirs.append(own)
            elif uploader.package_files(f, site):
                dirs.append(os.path.join(f, "sites"))
        if not dirs:
            messagebox.showinfo(SITES.SITES[site]["label"], "None of the ticked batches has files for this site.")
            return
        opener = getattr(self.app, "_open_path", None)
        for d in dirs[:5]:
            if opener:
                opener(d)
        self.log.insert("end", f"{SITES.SITES[site]['label']}: {SITES.SITES[site]['after']}\n")
        self.log.see("end")

    def _go_logins(self, site=None):
        go = getattr(self.app, "_go_logins", None)
        if go:
            go(site)

    def _save_opts(self):
        self.app.ui.update(upload_sites=[s for s, v in self.site_on.items() if v.get()], upload_skip_sent=self.skip_sent.get(),
                           upload_enc_only=self.enc_only.get(), upload_dt_auto=self.dt_auto.get(), upload_only_new=self.only_new.get())
        try:
            from vsg import jobs
            jobs._save("ui.json", self.app.ui)
        except Exception:
            pass

    # ------------------------------------------------------------------ plans
    def files_by_site(self):
        out = {}
        for s in SITES.SITE_ORDER:
            if not (self.srow.get(s, {}).get("ok") and self.site_on[s].get()):
                continue
            files, index = [], {}
            for f, r in self.rows.values():
                if self.cell[(f, r["base"])].get(s):
                    if f not in index:
                        index[f] = uploader.site_index(f, s)
                    files += uploader.design_files(f, s, r, index[f])
            if files:
                out[s] = files
        return out

    def _work_out_plans(self):
        self._plan_gen += 1
        gen = self._plan_gen
        fbs = self.files_by_site()
        skip = self.skip_sent.get()
        for s, row in self.srow.items():
            if row["ok"] and s not in fbs and self.site_on[s].get():
                row["what"].configure(text="nothing ticked")
            elif not self.site_on[s].get() and row["ok"]:
                row["what"].configure(text="not sending")

        def work():
            hist = uploader.load_history()
            res = {}
            for s, files in fbs.items():
                before = set(uploader.sent_before(files, s, hist))
                res[s] = (len([p for p in files if not (skip and p in before)]), len(before))
            self.app.q.put((None, {"call": lambda: self.winfo_exists() and gen == self._plan_gen and self._show_plans(res, fbs)}))
        threading.Thread(target=work, daemon=True).start()

    def _show_plans(self, res, fbs):
        self.plans = res
        total = 0
        for s, (n, before) in res.items():
            designs = len({os.path.splitext(os.path.basename(p))[0] for p in fbs[s]})
            bits = [f"{n} file{'s' if n != 1 else ''} to send ({designs} design{'s' if designs != 1 else ''})"]
            if before and self.skip_sent.get():
                bits.append(f"{before} sent before (skipped)")
            if s == "dreamstime":
                bits.append("JPGs first, then the EPS files into 'additional' once Dreamstime has the JPGs, then the CSV")
            if not self.uploader_running():
                self.srow[s]["what"].configure(text=", ".join(bits))
            total += n
        if not self.uploader_running() and not self._scan:
            self.summary.configure(text=f"{total} file{'s' if total != 1 else ''} ready" if total else "Nothing new to send")
            self.b_go.configure(state="normal" if total else "disabled")

    # ------------------------------------------------------------------ running
    def uploader_running(self):
        return bool(self.uploader and self.uploader.status()["running"])

    def start(self):
        fbs = {s: f for s, f in self.files_by_site().items() if self.plans.get(s, (0, 0))[0]}
        if not fbs:
            messagebox.showinfo("Upload", "Nothing new to send. Tick a batch, a site with a login, or untick "
                                          "'Skip files already sent'.")
            return
        lines = "\n".join(f"  {SITES.SITES[s]['label']}: {self.plans[s][0]} files" for s in fbs)
        if not messagebox.askyesno("Upload", f"Send these now?\n\n{lines}\n\nNothing on a server is overwritten."):
            return
        self._chosen_at_start = list(self.rows.values())
        self.uploader = uploader.Uploader(None, list(fbs), self.enc_only.get(), self.skip_sent.get(), files_by_site=fbs)
        self.uploader.start()
        self.log.delete("1.0", "end")
        self._seen = 0
        self.b_go["state"] = "disabled"
        self.b_pause["state"] = self.b_stop["state"] = "normal"
        self.after(300, self._tick)

    def toggle_pause(self):
        if self.uploader:
            p = not self.uploader.paused
            self.uploader.pause(p)
            self.b_pause.configure(text="Resume" if p else "Pause")

    def _tick(self):
        if not self.uploader:
            return
        st = self.uploader.status()
        lines = []
        for s, p in st["sites"].items():
            row = self.srow.get(s)
            if not row:
                continue
            done_all = p["state"].startswith("finished") and not p["errors"]
            row["bar"]["value"] = 1000 if done_all else int(1000 * min(1.0, p["bytes"] / max(1, p["total_bytes"])))
            enc = {True: " · encrypted", False: " · not encrypted", None: ""}[p["encrypted"]]
            extra = ""
            if p.get("extra_total"):
                extra = (f"  (JPGs {p['main_done']}/{p['main_total']}, then vectors {p['extra_done']}/{p['extra_total']}"
                         + (f"; {p['intake_left']} JPGs still being taken in" if p["state"] == "taking in" else "") + ")")
            row["state"].configure(text=f"{STATE_WORDS.get(p['state'], p['state'])}  {p['done']} of {p['total']}{enc}{extra}")
            cur = p["current"] if p["state"] == "uploading" else ""
            row["what"].configure(text=cur or row["what"].cget("text"))
            lines += [f"{p['label']}: {m}" for m in p["notes"] + p["errors"]]
        for m in lines[self._seen:]:
            self.log.insert("end", m + "\n")
        self._seen = max(self._seen, len(lines))
        if st["running"]:
            self.after(400, self._tick)
        else:
            self._finished(st)

    def _finished(self, st):
        self.b_go["state"] = "normal"
        self.b_pause["state"] = self.b_stop["state"] = "disabled"
        self.b_pause.configure(text="Pause")
        sent = [s for s, p in st["sites"].items() if p["done"]]
        csv_dir = self._write_csvs(sent)
        steps = []
        for s in sent:
            if s == "dreamstime" and self.dt_auto.get() and self._dt_watch(csv_dir):
                steps.append("Dreamstime: the CSV is sent to your Dreamstime FTP folder by itself once Dreamstime has taken "
                             "the JPGs in (checked every 2 minutes; keep Vector Studio open until then).")
            elif s == "shutterstock" and self._ss_queue():
                steps.append("Shutterstock: the browser extension applies the CSV on Shutterstock's Submit page by itself in "
                             "about 5 minutes, once the files show up there (keep Firefox open; the CSV is also at "
                             f"{getattr(self, 'last_csv_files', {}).get(s, csv_dir)}).")
            elif s in CSV_ON_WEBSITE:
                steps.append(f"{SITES.SITES[s]['label']}: {SITES.SITES[s]['after']}  (CSV with just these designs: "
                             f"{getattr(self, 'last_csv_files', {}).get(s, csv_dir)})")
            else:
                steps.append(f"{SITES.SITES[s]['label']}: {SITES.SITES[s]['after']}")
        if sent:
            self.log.insert("end", "\nUpload finished. What's left on the sites:\n" + "\n".join("• " + x for x in steps) + "\n")
            self.log.see("end")
            self.summary.configure(text="Finished: " + ", ".join(f"{st['sites'][s]['done']} to {st['sites'][s]['label']}" for s in sent))
        self.refresh()

    # ------------------------------------------------------------------ CSVs
    def _csv_dir(self):
        root = os.path.join(self._out_root() or os.path.expanduser("~"), "upload_csvs")
        d = base = os.path.join(root, datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
        k = 2
        while os.path.exists(d):
            d = f"{base}_{k}"
            k += 1
        os.makedirs(d, exist_ok=True)
        return d

    def _records_for(self, site, rows=None):
        rows = rows if rows is not None else list(self.rows.values())
        return [r for f, r in rows if site in r.get("files", {}) and self.cell.get((f, r["base"]), {}).get(site)]

    def _write_csvs(self, sent):
        if not sent:
            return ""
        d = self._csv_dir()
        rows = getattr(self, "_chosen_at_start", None)
        self.last_csv_files = {}
        for s in sent:
            name, head, csv_rows = SITES.csv_for(s, self._records_for(s, rows))
            path = os.path.join(d, SITES.stamped(d, name))      # dated: no CSV ever replaces another
            SITES.write_csv(path, head, csv_rows)
            self.last_csv_files[s] = path
        self.last_csv_dir = d
        return d

    def _ss_queue(self):
        """Queues the Shutterstock CSV for the extension to apply. False when there's nothing to queue."""
        path = getattr(self, "last_csv_files", {}).get("shutterstock")
        if not path:
            return False
        try:
            from vsg import sscsv
            names = [r["files"]["shutterstock"] for r in self._records_for("shutterstock", getattr(self, "_chosen_at_start", None))]
            return bool(sscsv.add(path, names))
        except Exception:
            return False

    def _dt_csv(self, d):
        return next((os.path.join(d, n) for n in os.listdir(d) if n.startswith("dreamstime_")), None) if d else None

    def _dt_watch(self, d):
        login = uploader.load_logins().get("dreamstime")
        path = self._dt_csv(d)
        if not (login and login.get("username") and path):
            return False
        names = [r["files"]["dreamstime"] for r in self._records_for("dreamstime", getattr(self, "_chosen_at_start", None))]
        w = uploader.CsvAfterUpload(login, path, names, encrypted_only=self.enc_only.get())
        w.start()
        self.watchers.append(w)
        self.after(5000, self._poll_watchers)
        return True

    def _poll_watchers(self):
        for w in list(self.watchers):
            st = w.state
            if st["stage"] == "waiting":
                if st["checks"]:
                    self.summary.configure(text=f"Dreamstime CSV: waiting for Dreamstime to take in {st['left']} more file(s)")
                continue
            self.watchers.remove(w)
            self.log.insert("end", f"Dreamstime CSV: {st['message']}\n")
            self.log.see("end")
        if self.watchers:
            self.after(5000, self._poll_watchers)

    def _send_dt_now(self):
        login = uploader.load_logins().get("dreamstime")
        if not (login and login.get("username") and login.get("password")):
            messagebox.showinfo("Dreamstime", "Add your Dreamstime login first (Logins tab).")
            return
        recs = self._records_for("dreamstime")
        if not recs:
            messagebox.showinfo("Dreamstime", "Tick a batch with Dreamstime files first.")
            return
        if not messagebox.askyesno("Dreamstime", "Dreamstime only fills in files already in its Unfinished section. "
                                                 "Are they showing there yet?\n\nSend the CSV now?"):
            return
        d = self._csv_dir()
        name, head, rows = SITES.csv_for("dreamstime", recs)
        path = os.path.join(d, SITES.stamped(d, name))
        SITES.write_csv(path, head, rows)

        def work():
            try:
                msg = uploader.send_csv(login, path, self.enc_only.get())
            except Exception as e:
                msg = f"The CSV couldn't be sent: {e}"
            self.after(0, lambda: (self.log.insert("end", msg + "\n"), self.log.see("end")))
        threading.Thread(target=work, daemon=True).start()

    def _open_csv_folder(self):
        d = getattr(self, "last_csv_dir", "") or os.path.join(self._out_root(), "upload_csvs")
        if not os.path.isdir(d):
            sent = [s for s in SITES.SITE_ORDER if self._records_for(s) and not SITES.SITES[s].get("manual")]
            d = self._write_csvs(sent) if sent else ""
        if d:
            open_folder = getattr(self.app, "_open_path", None)
            if open_folder:
                open_folder(d)
            else:
                messagebox.showinfo("CSVs", d)
