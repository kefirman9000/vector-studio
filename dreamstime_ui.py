"""Upload › Dreamstime: everything about the Dreamstime browser extension in one place.

  ① Connection     is the link on, is the extension connected, pairing code (or one-click Connect in the extension)
  ② Your week      what the extension last read on Dreamstime's Upload page
  ③ Designs        how many unsent Dreamstime designs are ready; whether the extension may have Vector Studio make
                   new ones when there aren't enough; make some now
  ④ What it's doing  the current run step by step, with Stop
"""
import threading
import time
import tkinter as tk
import webbrowser
from datetime import datetime
from tkinter import ttk, messagebox

from vsg import uploader

RELEASES = "https://github.com/kefirman9000/vector-studio/releases/latest"
DT_UPLOAD = "https://www.dreamstime.com/upload"
STEPS = ["Make new designs", "JPGs", "Dreamstime takes them in", "Vectors (EPS)", "CSV"]


def _ago(t):
    if not t:
        return "never"
    s = int(time.time() - t)
    return "just now" if s < 15 else f"{s} s ago" if s < 60 else f"{s // 60} min ago" if s < 3600 else \
        datetime.fromtimestamp(t).strftime("%H:%M")


class DreamstimePanel(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master, padding=10)
        self.app = app
        self.allow_make = tk.BooleanVar(value=app.ui.get("dt_allow_make", True))
        self.make_n = tk.IntVar(value=int(app.ui.get("dt_make_n", 20) or 20))
        self.fresh = tk.BooleanVar(value=app.ui.get("dt_fresh", True))
        self._making = None
        self._unsent = None
        self._unsent_at = 0
        self._build()
        try:
            from vsg import bridge
            bridge.set_allow_make(lambda: bool(self.app.ui.get("dt_allow_make", True)))
            bridge.set_fresh(lambda: bool(self.app.ui.get("dt_fresh", True)))
        except Exception:
            pass
        self.after(800, self._poll)

    # ------------------------------------------------------------------ layout
    def _build(self):
        from vsg import bridge
        ttk.Label(self, text="Dreamstime works through a Firefox extension: it reads your weekly limit on Dreamstime, asks "
                             "Vector Studio for exactly that many designs (by default a fresh batch of random vectors), "
                             "uploads them and submits them.",
                  style="Hint.TLabel", wraplength=900, justify="left").pack(anchor="w", pady=(0, 8))

        # ① connection
        ttk.Label(self, text="① Connection", style="Step.TLabel").pack(anchor="w")
        c = ttk.Frame(self)
        c.pack(fill="x", pady=(2, 10))
        self.l_link = ttk.Label(c, text="", font=("Segoe UI Semibold", 10))
        self.l_link.grid(row=0, column=0, columnspan=4, sticky="w")
        self.l_ext = ttk.Label(c, text="", style="Hint.TLabel")
        self.l_ext.grid(row=1, column=0, columnspan=4, sticky="w", pady=(2, 4))
        ttk.Label(c, text="To connect: in the extension's popup press 'Connect to Vector Studio', then Yes here. "
                          "Or type this pairing code:", style="Hint.TLabel").grid(row=2, column=0, sticky="w")
        code = bridge.token()
        ttk.Label(c, text=code, font=("Consolas", 11, "bold")).grid(row=2, column=1, padx=8)
        ttk.Button(c, text="Copy", command=lambda: (self.clipboard_clear(), self.clipboard_append(code))).grid(row=2, column=2)
        b = ttk.Frame(c)
        b.grid(row=3, column=0, columnspan=4, sticky="w", pady=(6, 0))
        ttk.Button(b, text="Update / install the extension…", command=self._build_installer).pack(side="left")
        ttk.Button(b, text="Open Dreamstime's Upload page", command=lambda: webbrowser.open(DT_UPLOAD)).pack(side="left", padx=6)
        ttk.Button(b, text="Dreamstime login (FTP)…", command=self._logins).pack(side="left")
        ttk.Button(b, text="📋 Report for Claude", command=lambda: self.app._make_report()).pack(side="left", padx=6)
        self.l_login = ttk.Label(b, text="", style="Hint.TLabel")
        self.l_login.pack(side="left", padx=8)

        # ② week
        ttk.Label(self, text="② Your Dreamstime week", style="Step.TLabel").pack(anchor="w")
        self.l_week = ttk.Label(self, text="", font=("Segoe UI", 10))
        self.l_week.pack(anchor="w", pady=(2, 10))

        # ③ designs
        ttk.Label(self, text="③ Designs for Dreamstime", style="Step.TLabel").pack(anchor="w")
        d = ttk.Frame(self)
        d.pack(fill="x", pady=(2, 10))
        self.l_unsent = ttk.Label(d, text="", font=("Segoe UI", 10))
        self.l_unsent.pack(anchor="w")
        ttk.Checkbutton(d, text="Let the extension have Vector Studio make new designs (then upload them too)",
                        variable=self.allow_make, command=self._save).pack(anchor="w", pady=(4, 0))
        f = ttk.Frame(d)
        f.pack(anchor="w", padx=(22, 0))
        ttk.Radiobutton(f, text="Fill my week = a fresh batch of random vectors, exactly as many as the week has left "
                                "(made, uploaded and submitted with no review step)",
                        variable=self.fresh, value=True, command=self._save).pack(anchor="w")
        ttk.Radiobutton(f, text="Fill my week = designs already made first; make only what's missing",
                        variable=self.fresh, value=False, command=self._save).pack(anchor="w")
        ttk.Label(d, text="Fresh batches use every category at random (or the categories picked in the extension) and the "
                          "Create tab's size and look. Otherwise new designs follow the Create tab's mood and category mix. "
                          "Dreamstime files are always made, whatever sites are ticked.",
                  style="Hint.TLabel", wraplength=900, justify="left").pack(anchor="w", padx=(22, 0))
        m = ttk.Frame(d)
        m.pack(anchor="w", pady=(6, 0))
        ttk.Label(m, text="Make some ahead of time:").pack(side="left")
        ttk.Spinbox(m, from_=1, to=500, width=5, textvariable=self.make_n, command=self._save).pack(side="left", padx=6)
        self.b_make = ttk.Button(m, text="Make Dreamstime designs now", command=self._make_now)
        self.b_make.pack(side="left")
        self.l_make = ttk.Label(m, text="", style="Hint.TLabel")
        self.l_make.pack(side="left", padx=8)

        # ④ job
        ttk.Label(self, text="④ What the extension is doing", style="Step.TLabel").pack(anchor="w")
        j = ttk.Frame(self)
        j.pack(fill="both", expand=True, pady=(2, 0))
        self.steps = ttk.Frame(j)
        self.steps.pack(anchor="w")
        self.step_lbls = []
        for i, name in enumerate(STEPS):
            lb = ttk.Label(self.steps, text=f"{i + 1}. {name}", style="Hint.TLabel")
            lb.pack(side="left", padx=(0, 14))
            self.step_lbls.append(lb)
        row = ttk.Frame(j)
        row.pack(fill="x", pady=4)
        self.bar = ttk.Progressbar(row, length=420, maximum=1000, mode="determinate")
        self.bar.pack(side="left")
        self.l_job = ttk.Label(row, text="")
        self.l_job.pack(side="left", padx=10)
        self.b_stop = ttk.Button(row, text="Stop", command=self._stop, state="disabled")
        self.b_stop.pack(side="right")
        self.msgs = tk.Text(j, height=8, wrap="word", font=("Segoe UI", 9), relief="flat")
        self.msgs.pack(fill="both", expand=True)

    # ------------------------------------------------------------------ actions
    def _save(self):
        try:
            n = max(1, min(500, int(self.make_n.get())))
        except (tk.TclError, ValueError):
            n = 20
        self.app.ui.update(dt_allow_make=self.allow_make.get(), dt_make_n=n, dt_fresh=self.fresh.get())
        try:
            from vsg import jobs
            jobs._save("ui.json", self.app.ui)
        except Exception:
            pass

    def _build_installer(self):
        """Build the extension installer from this copy of Vector Studio (always the newest extension it has) and
        open it: double-click Install.bat."""
        import os
        import sys
        import zipfile
        here = os.path.dirname(os.path.abspath(__file__))
        if not os.path.isdir(os.path.join(here, "extensions", "dreamstime")):
            webbrowser.open(RELEASES)          # the .exe doesn't carry the extension's files
            return
        try:
            sys.path.insert(0, os.path.join(here, "extensions"))
            import make_installer
            out = os.path.join(getattr(self.app, "_out_cache", "") or os.path.expanduser("~"), "dreamstime_extension")
            z = make_installer.build(out)
            with zipfile.ZipFile(z) as zf:
                zf.extractall(out)
            folder = os.path.join(out, make_installer.TOP)
            if sys.platform.startswith("win"):
                os.startfile(folder)
            messagebox.showinfo("Dreamstime extension",
                                f"The installer for extension {self._newest_ext()} is ready:\n{folder}\n\n"
                                "Double-click Install.bat and pick the same option as last time. Your settings and "
                                "pairing are kept.", parent=self)
        except Exception as e:
            messagebox.showerror("Dreamstime extension", f"Couldn't build the installer: {e}", parent=self)

    @staticmethod
    def _newest_ext():
        import json
        import os
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "extensions", "dreamstime",
                                   "manifest.json"), encoding="utf-8") as fh:
                return json.load(fh)["version"]
        except (OSError, ValueError, KeyError):
            return ""

    def _logins(self):
        try:
            self.app._go_logins()
        except Exception:
            messagebox.showinfo("Dreamstime", "Add your Dreamstime login in the Logins tab (your account ID number and password).")

    def _stop(self):
        from vsg import bridge
        if bridge._state.get("job"):
            bridge._state["job"].stop()
        if self._making:
            self._making["stop"] = True

    def _make_now(self):
        """Make N designs with Dreamstime files now, so the next 'Fill my week' has them ready."""
        from vsg import bridge
        if self._making or bridge.job_running():
            return
        self._save()
        n = int(self.app.ui.get("dt_make_n", 20))
        if not getattr(self.app, "_link_s", None):
            self.app._link_s = {**self.app.settings(), "cat_mix": self.app._cat_mix()}
        from vsg.bridge import MakeCount
        count = MakeCount(n)
        st = {"stop": False, "done": 0, "total": n, "result": None, "error": "", "count": count}
        self._making = st
        progress = count

        def work():
            try:
                st["result"] = self.app._link_make(n, None, progress, lambda: st["stop"])
            except Exception as e:
                st["error"] = str(e)
            st["finished"] = True
        threading.Thread(target=work, daemon=True, name="dt-make").start()
        self.b_make.configure(state="disabled")
        self.b_stop.configure(state="normal")

    # ------------------------------------------------------------------ live view
    def _poll(self):
        if not self.winfo_exists():
            return
        if not self.winfo_ismapped():           # another tab is showing: nothing to update
            self.after(1500, self._poll)
            return
        try:
            self._refresh()
        except Exception as e:          # never let the view stop updating
            self.l_job.configure(text=f"(view error: {e})")
        self.after(1500, self._poll)

    def _refresh(self):
        from vsg import bridge
        # ① connection
        if bridge.running():
            port = bridge.port()
            self.l_link.configure(text="✓ Link is on" + (f" (port {port})" if port and port != bridge.PORT else ""),
                                  foreground="#2e9e5b")
        else:
            self.l_link.configure(text="✗ Link is off: " + (bridge.start_error() or "not started"), foreground="#d9534f")
        seen = bridge.last_seen()
        ev, newest = bridge.ext_version(), self._newest_ext()
        old = bool(seen and newest and ev != newest)
        self.l_ext.configure(text=(f"Extension {ev} connected · last heard from {_ago(seen)}" +
                                   (f" · update it to {newest}: press 'Update / install the extension'" if old else ""))
                             if seen else "The extension hasn't connected since Vector Studio started.",
                             foreground="#d9534f" if old else "")
        if time.time() - getattr(self, "_login_at", 0) > 30:     # reading logins asks the keychain: not every poll
            login = uploader.load_logins().get("dreamstime") or {}
            self._login_ok = bool(login.get("username") and login.get("password"))
            self._login_at = time.time()
        ok = self._login_ok
        self.l_login.configure(text="login saved ✓" if ok else "no Dreamstime login yet: uploads can't start without it",
                               foreground="" if ok else "#d9534f")
        # ② week
        rep = bridge.last_report()
        if rep and rep.get("limit") is not None:
            self.l_week.configure(text=f"{rep.get('left')} of {rep.get('limit')} uploads left this week · "
                                       f"{rep.get('ready') or 0} ready to submit · read {rep.get('at', '')[11:16]} "
                                       f"(the week resets on Sunday)")
        else:
            self.l_week.configure(text="Not read yet: open Dreamstime's Upload page with the extension installed.")
        # ③ unsent (counting walks the output folder, so not every poll)
        if time.time() - self._unsent_at > 30 and not getattr(self, "_counting", False):
            self._unsent_at = time.time()       # counted in the background: it reads every batch
            self._counting = True
            root = getattr(self.app, "_out_cache", "")

            def count():
                try:
                    self._unsent = sum(1 for x in bridge.unsent_designs(root) if bridge._is_main(x[2]))
                except Exception:
                    self._unsent = None
                self._counting = False
            threading.Thread(target=count, daemon=True, name="dt-count").start()
        self.l_unsent.configure(text=f"{self._unsent if self._unsent is not None else '?'} unsent designs with Dreamstime "
                                     f"files in your output folder")
        mk = self._making
        if mk:
            if mk.get("finished"):
                self._making = None
                self._unsent_at = 0
                self.b_make.configure(state="normal")
                res = mk.get("result")
                made = len(res[1]) if isinstance(res, tuple) and len(res) > 1 and res[1] else 0
                self.l_make.configure(text=mk["error"] or (f"Made {made} designs." if made else "Stopped."))
            else:
                self.l_make.configure(text=mk["count"].text() + "…")
        # ④ job
        j = bridge._state.get("job")
        st = j.status() if j else None
        lf = bridge.last_fill()
        step, frac, what = None, None, ("Nothing running. Start it from the extension: 'Fill my week'." if not lf else
                                        f"Last request ({lf['at']}): the extension asked for {lf['count']} → {lf['answer']}")
        if mk and not mk.get("finished"):
            c = mk["count"]
            step, frac, what = 0, c.made / c.n, f"Making ahead of time: {c.text()}"
        elif st:
            stage = st["stage"]
            if st.get("making") or stage == "making":
                step, frac = 0, (st.get("made", 0) / max(1, st.get("make_total", 1)))
                what = f"Making {st.get('make_total', 0)} new designs: {st.get('make_step') or st.get('made', 0)}"
            elif stage == "uploading":
                sub = st.get("step")
                if sub == "intake":
                    t, left = st.get("jpg_total") or 0, st.get("intake_left") or 0
                    step, frac, what = 2, (t - left) / t if t else None, f"Dreamstime has taken in {t - left} of {t} JPGs"
                elif sub == "vectors":
                    step, frac = 3, st.get("eps_done", 0) / max(1, st.get("eps_total", 0))
                    what = f"Vector {st.get('eps_done', 0)} of {st.get('eps_total', 0)}"
                else:
                    step, frac = 1, st.get("jpg_done", 0) / max(1, st.get("jpg_total", 0))
                    what = f"JPG {st.get('jpg_done', 0)} of {st.get('jpg_total', 0)}"
            elif stage == "waiting_csv":
                step, what = 4, "Sending the CSV once Dreamstime has the files…"
            elif stage == "csv_sent":
                step, frac, what = 4, 1.0, f"Done: {st['designs']} designs sent; the extension now submits them on Dreamstime."
            elif stage == "error":
                what = "Problem: " + ((st.get("messages") or ["see below"])[-1])
            elif stage == "stopped":
                what = "Stopped."
            else:
                what = stage
        for i, lb in enumerate(self.step_lbls):
            lb.configure(style="Step.TLabel" if i == step else "Hint.TLabel")
        self.bar.configure(value=int(1000 * frac) if frac is not None else 0)
        self.l_job.configure(text=what)
        busy = bool((mk and not mk.get("finished")) or (st and st["stage"] in ("starting", "making", "uploading", "waiting_csv")))
        self.b_stop.configure(state="normal" if busy else "disabled")
        lines = "\n".join((st or {}).get("messages") or [])
        if lines != getattr(self, "_last_lines", None):
            self._last_lines = lines
            self.msgs.delete("1.0", "end")
            self.msgs.insert("end", lines)
            self.msgs.see("end")
