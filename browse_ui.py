"""The scrolling view of the Create page: an endless wall of new designs.

It draws from whatever the Create page is set to (Anything, a mix of categories, one category, one style) and adds
more as you scroll. Designs that are not kept exist only in memory: the oldest ones are dropped once you are far past
them, and all of them are gone when the app closes. Kept designs are remembered until they are saved or removed.
Clicking a design opens it in the one-at-a-time view, with every option, and going back puts the result on the wall."""
import io
import json
import os
import queue
import random
import threading
import time
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from vsg import picks, batch, groups, params, ratings

GAP = 10
TILE_SIZES = {"Small": 200, "Medium": 280, "Large": 400}
LIMITS = {"60 designs": 60, "150 designs": 150, "400 designs": 400, "Only on close": 0}
KEEP_COL = "#2fbf71"
BUTTONS = (("keep", "👍 Keep"), ("again", "🔄 Redo"), ("colors", "🎨 New colors"), ("same", "🖌 Same colors"))      # two rows of two


class BrowseMode:
    """Mixed into App next to SimpleMode, whose settings, drawing, kept designs and saving it uses."""

    # ------------------------------------------------------------- build
    def _build_browse(self, mid, hd):
        self.b_items = []                       # designs on the wall, oldest first
        self.b_gen = self.b_id = 0
        self.b_wait = 0                         # new designs being drawn
        self.b_bottoms, self.b_tw, self.b_hover = [], 0, None
        self.b_focus = None                     # the design opened from the wall, and the options to go back to
        self.b_view = "one" if self.ui.get("create_view") == "one" else "many"
        self.b_fails = self.b_cleared = 0
        self.b_jobs = queue.Queue()
        threading.Thread(target=self._b_worker, daemon=True, name="browse-draw").start()

        seg = ttk.Frame(hd)
        seg.grid(row=0, column=2, sticky="e")
        self.b_seg = {}
        for v, lab in (("many", "▦ Scroll"), ("one", "▭ One by one")):
            b = ttk.Button(seg, text=lab, width=12, command=lambda v=v: self._b_set_view(v))
            b.pack(side="left", padx=(4, 0))
            self.b_seg[v] = b

        if self.s_soon:                         # only when there is room for it
            hd.bind("<Configure>", lambda e: self.s_soon.grid() if e.width > 700 else self.s_soon.grid_remove())

        f = self.b_frame = ttk.Frame(mid)
        f.grid(row=3, column=0, sticky="nsew", pady=(10, 0))
        f.columnconfigure(0, weight=1)
        f.rowconfigure(0, weight=1)
        card = ttk.Frame(f, style="Card.TFrame", padding=1)
        card.grid(row=0, column=0, sticky="nsew")
        cv = self.b_cv = tk.Canvas(card, highlightthickness=0, bg=self.canvas_bg, yscrollincrement=1)
        self.b_sb = ttk.Scrollbar(card, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=self._b_scrolled)
        self.b_sb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        cv.bind("<Configure>", lambda e: self._b_later("_b_relayout", 80))
        cv.bind("<Map>", lambda e: self._b_later("_b_relayout", 30))      # back on screen: fill up again
        cv.bind("<Motion>", lambda e: self._b_hover_at(e.x, e.y))
        cv.bind("<Leave>", lambda e: self._b_hover_at(None, None))
        cv.bind("<Button-1>", self._b_click)
        cv.bind("<Button-3>", self._b_menu)

        bar = ttk.Frame(f)
        bar.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        self.b_info_lbl = ttk.Label(bar, text="", style="Hint.TLabel")
        self.b_info_lbl.pack(side="left")
        ttk.Button(bar, text="⟳ Start fresh", command=self._b_restart).pack(side="right")
        self.b_clear_after = tk.StringVar(value=next((k for k, v in LIMITS.items() if v == self.ui.get("browse_limit", 150)), list(LIMITS)[1]))
        self.b_tile_size = tk.StringVar(value=self.ui.get("browse_size") if self.ui.get("browse_size") in TILE_SIZES else "Medium")
        for lab, var, vals, w in (("Clear after", self.b_clear_after, list(LIMITS), 11), ("Size", self.b_tile_size, list(TILE_SIZES), 7)):
            cb = ttk.Combobox(bar, textvariable=var, values=vals, state="readonly", width=w)
            cb.pack(side="right", padx=(4, 10))
            cb.bind("<<ComboboxSelected>>", self._b_prefs)
            ttk.Label(bar, text=lab, style="Hint.TLabel").pack(side="right")
        self.b_info_lbl.pack_forget()
        self.b_info_lbl.pack(side="left")          # last: a narrow window cuts off this text first

        back = self.b_back = ttk.Frame(self.s_find_bar.master)     # takes the place of the search while a design is open
        ttk.Button(back, text="←   Back to all designs", style="Accent.TButton", command=self._b_close).pack(side="left", ipadx=14)
        ttk.Label(back, text="or press Esc  ·  The options below now change only this design.", style="Hint.TLabel").pack(side="left", padx=10)

    def _b_prefs(self, _e=None):
        self.ui["browse_limit"], self.ui["browse_size"] = LIMITS[self.b_clear_after.get()], self.b_tile_size.get()
        self._b_relayout()

    def _b_later(self, name, ms):
        """Run a method once, shortly: many calls in a row become one."""
        key = "_after" + name
        if getattr(self, key, None):
            self.after_cancel(getattr(self, key))

        def go():
            setattr(self, key, None)
            getattr(self, name)()
        setattr(self, key, self.after(ms, go))

    # ------------------------------------------------------------- which view
    def _b_many(self):
        return getattr(self, "b_view", "one") == "many" and self.b_focus is None

    def _b_show(self):
        """Put the widgets of the current view on the page."""
        many = self._b_many()
        for w in self.b_one:
            (w.grid_remove if many else w.grid)()
        (self.b_frame.grid if many else self.b_frame.grid_remove)()
        on, off = (self.b_back, self.s_find_bar) if self.b_focus else (self.s_find_bar, self.b_back)
        off.pack_forget()
        on.pack(fill="x", pady=(0, 8), before=self.s_head_bar)
        self.s_logo_row.grid_remove()
        for v, b in self.b_seg.items():
            b.configure(style="SegOn.TButton" if v == self.b_view else "TButton")
        self._s_btn_words()

    def _b_set_view(self, v):
        if v == "many" and self.b_focus:
            return self._b_close()
        if v == self.b_view and not self.b_focus:
            return
        if self.b_focus:
            self._b_unfocus()
        self.b_view = self.ui["create_view"] = v
        self._b_still()
        self._b_show()
        if v == "many":
            self._b_start()
        else:
            self._simple_next()

    def _b_still(self):
        """Forget what the one-at-a-time view was still drawing or playing."""
        self.s_gen += 1
        self._s_motion = None

    def _b_start(self):
        """The wall is on screen: fill it, or start over when the options were changed on another page."""
        if self.b_items and getattr(self, "_b_sig", None) != self._pf_sig():
            return self._b_restart()
        self.update_idletasks()
        self._b_relayout()

    def _b_restart(self):
        """Clear the wall and fill it with new designs from the current options."""
        from vsg import prefetch
        self.b_gen += 1
        prefetch.drop("wall")                                 # what was still to be drawn for the old options
        self._b_sig = self._pf_sig()
        self.b_items, self.b_wait, self.b_fails, self.b_cleared = [], 0, 0, 0
        self.b_stale = 0
        self.b_hover = None
        self.b_cv.delete("all")
        self.b_cv.configure(scrollregion=(0, 0, 0, 0))
        self.b_cv.yview_moveto(0)
        self.b_bottoms = []
        self._b_relayout()

    def _b_redraw(self, change):
        """A slider moved: the designs near the screen are drawn again with it, the rest makes way for new ones."""
        self._b_sig = self._pf_sig()
        lo, h = self.b_cv.canvasy(0), max(400, self.b_cv.winfo_height())
        stay = [it for it in self.b_items if it["y"] < lo + 1.6 * h]
        gone = len(stay) != len(self.b_items)
        self.b_items = stay
        self.b_stale = self.b_wait                                            # these were asked for with the old setting
        if gone:
            self._b_relayout()
        for it in stay:
            if it["y"] + it["h"] < lo - 0.5 * h:
                continue
            s = it["cur"]["s"]
            s = dict(s, params=dict(s["params"], **change))
            it["want"], it["busy"] = s["params"], True
            self.b_jobs.put((self.b_gen, it["id"], s, it["cur"]["style"], it["cur"]["seed"], self._b_side(s)))
        self._b_later("_b_tick", 20)

    # ------------------------------------------------------------- drawing designs in the background
    def _b_worker(self):
        """Hands jobs to the drawing processes; without those it draws them here, one at a time."""
        from vsg import prefetch
        while True:
            gen, iid, s, style, seed, side = self.b_jobs.get()
            if gen != self.b_gen:
                continue
            args = (s["category"], style, seed, s["W"], s["H"], s["mood"], s["season"], s["params"], side, s.get("must", ()) if iid is None else ())

            def done(f, gen=gen, iid=iid, s=s, style=style, seed=seed):
                try:
                    img, meta, season = f()
                    cur = {"s": s, "style": style, "seed": meta.pop("_seed", seed), "made": meta.pop("_made", {}), "img": img, "meta": meta, "season": season}
                except BaseException as e:
                    if type(e).__name__ == "BrokenProcessPool":
                        prefetch.mark_broken()
                    cur = None
                self.q.put((None, {"btile": (gen, iid, cur)}))
            pool = prefetch.pool()
            if pool is not None:
                try:
                    prefetch.submit("wall", *args).add_done_callback(lambda f, done=done: done(f.result))
                    continue
                except Exception:
                    prefetch.mark_broken()
            done(lambda: prefetch.draw(*args))

    def _b_side(self, s):
        return int(self.b_tw * 1.15 * max(1.0, s["H"] / s["W"]))

    def _b_ask(self):
        """Ask for one more new design (vsg/shuffle.py keeps them varied)."""
        s, style, seed = self._pf_new_job()
        self.b_wait += 1
        self.b_jobs.put((self.b_gen, None, s, style, seed, self._b_side(s)))

    def _b_got(self, gen, iid, cur):
        """A picture is ready: a new design for the wall, or a redone one."""
        if gen != self.b_gen:
            return
        if iid is None:
            self.b_wait = max(0, self.b_wait - 1)
            if getattr(self, "b_stale", 0):
                self.b_stale -= 1
                return self._b_later("_b_tick", 20)
            if cur is None:
                self.b_fails += 1
            else:
                self.b_fails = 0
                self.b_id += 1
                it = {"id": self.b_id, "cur": cur, "ph": None, "busy": False, "old": []}
                self.b_items.append(it)
                self._b_place(it)
                self._b_region()
        else:
            it = next((q for q in self.b_items if q["id"] == iid), None)
            if it is None or (it.get("want") and cur is not None and cur["s"]["params"] != it["want"]):
                return                                                        # gone, or a newer version is on its way
            it["busy"], it["want"] = False, None
            if cur is None:
                self.status.configure(text="That one couldn't be drawn. Try again.")
            else:
                self._b_swap(it, cur)
            self._b_paint(it)
        self._b_later("_b_tick", 20)

    def _b_swap(self, it, cur):
        """Show another version of a design; the last few versions stay reachable with Undo."""
        it["old"] = (it["old"] + [it["cur"]])[-5:]
        shape = lambda c: c["s"]["H"] / c["s"]["W"]
        changed = abs(shape(cur) - shape(it["cur"])) > 0.01
        it["cur"], it["ph"] = cur, None
        if changed:
            self._b_relayout()

    # ------------------------------------------------------------- layout and scrolling
    def _b_place(self, it):
        s = it["cur"]["s"]
        c = min(range(len(self.b_bottoms)), key=lambda q: self.b_bottoms[q])
        it["x"], it["y"] = GAP + c * (self.b_tw + GAP), self.b_bottoms[c]
        it["h"] = int(self.b_tw * min(2.2, max(0.3, s["H"] / s["W"])))
        self.b_bottoms[c] += it["h"] + GAP

    def _b_region(self):
        top = min((it["y"] for it in self.b_items), default=GAP) - GAP
        self.b_cv.configure(scrollregion=(0, top, self.b_cv.winfo_width(), max(self.b_bottoms or [0]) + 50))

    def _b_relayout(self):
        """Columns for the current width; whatever was at the top of the window stays there."""
        if not self._b_many() or not self.b_cv.winfo_ismapped():
            return
        cv = self.b_cv
        w = cv.winfo_width()
        n = max(1, round((w - GAP) / (TILE_SIZES[self.b_tile_size.get()] + GAP)))
        tw = (w - GAP) // n - GAP
        if tw < 40:
            return
        view = cv.canvasy(0)
        first = next((it for it in sorted(self.b_items, key=lambda q: q["y"]) if it["y"] + it["h"] > view), None) if self.b_items and "y" in self.b_items[0] else None
        off = view - first["y"] if first else 0
        same = tw == self.b_tw
        self.b_tw, self.b_bottoms = tw, [GAP] * n
        cv.delete("all")
        for it in self.b_items:
            self._b_place(it)
            if not same:
                it["ph"] = None
            it["on"] = False
        self._b_region()
        if first:
            self._b_scroll_to(first["y"] + off)
        self._b_tick()

    def _b_scroll_to(self, y):
        x0, y0, x1, y1 = (float(v) for v in str(self.b_cv.cget("scrollregion")).split())
        self.b_cv.yview_moveto((y - y0) / max(1.0, y1 - y0))

    def _b_scroll(self, pages):
        self.b_cv.yview_scroll(int(pages * self.b_cv.winfo_height()), "units")

    def _b_scrolled(self, lo, hi):
        self.b_sb.set(lo, hi)
        if not getattr(self, "_after_b_tick", None):
            self._b_later("_b_tick", 15)

    def _b_tick(self):
        """After every scroll or new picture: show what is near, let go of what is far, clear old designs, ask for more."""
        if not self._b_many() or not self.b_cv.winfo_ismapped() or not self.b_bottoms:
            return
        if getattr(self, "sizing", False):                   # behind the boxes: later
            return self._b_later("_b_tick", 120)
        cv = self.b_cv
        top, vh = cv.canvasy(0), cv.winfo_height()
        more, end = False, time.perf_counter() + 0.008
        todo = []
        for it in self.b_items:
            y0, y1 = it["y"], it["y"] + it["h"]
            if not it.get("on"):
                if y1 > top - vh and y0 < top + 2 * vh:
                    todo.append((max(0, top - y1, y0 - top - vh), it["id"], it))
            elif y1 < top - 2 * vh or y0 > top + 3 * vh:
                cv.delete(f"b{it['id']}")
                it["on"], it["ph"] = False, None
        todo.sort(key=lambda q: q[:2])                       # the ones on screen first
        for _d, _i, it in todo:
            if time.perf_counter() > end:                    # the rest in a moment: this keeps scrolling smooth
                more = True
                break
            self._b_paint(it)
        self._b_more = more
        self._b_clear_old(top, vh)
        self._b_ghosts(todo if more else (), top, vh)
        if self.b_fails < 12:                                # stop asking when nothing can be drawn
            try:
                from vsg import prefetch
                cap = 2 * getattr(prefetch._pool, "_max_workers", 1)
            except Exception:
                cap = 2
            hs = [it["h"] for it in self.b_items[-20:]] or [self.b_tw * 0.6]
            room = sum(max(0, top + 2.3 * vh - b) for b in self.b_bottoms) / (sum(hs) / len(hs) + GAP)
            for _ in range(int(min(cap - self.b_wait, room + 1 - self.b_wait if room > 0 else 0))):
                self._b_ask()
        cv.delete("bfoot")
        y = max(self.b_bottoms) + 22
        if self.b_fails >= 12:
            cv.create_text(cv.winfo_width() // 2, y, text="These options can't be drawn. Try others.", fill="#888888", font=("Segoe UI", 10), tags="bfoot")
        elif self.b_wait:
            cv.create_text(cv.winfo_width() // 2, y if self.b_items else vh // 2, text="Drawing more…" if self.b_items else "Drawing your first designs…", fill="#888888", font=("Segoe UI", 10), tags="bfoot")
        n = len(self.b_items)
        text = f"{n} designs" + (f", {self.b_cleared} old ones cleared" if self.b_cleared else "") + " · only kept ones are saved"
        if text != getattr(self, "_b_info_was", None):
            self._b_info_was = text
            self.b_info_lbl.configure(text=text)
        if self.b_hover is not None:                         # the wall moved under the pointer
            self._b_hover_at(cv.winfo_pointerx() - cv.winfo_rootx(), cv.winfo_pointery() - cv.winfo_rooty())
        if more:
            self._b_later("_b_tick", 15)

    # boxes where a design is still to come: cheap to draw, with a soft wave of light over them
    def _b_ghosts(self, todo, top, vh):
        cv = self.b_cv
        cv.delete("bghost")
        B = [(it["x"], it["y"], it["h"]) for _d, _i, it in todo if not it.get("on")]
        if self.b_wait and self.b_fails < 12:
            low, hs = list(self.b_bottoms), [it["h"] for it in self.b_items[-9:]] or [int(self.b_tw * q) for q in (0.62, 0.8, 0.7)]
            for i in range(min(self.b_wait, 3 * len(low))):
                c = min(range(len(low)), key=low.__getitem__)
                if low[c] > top + vh:
                    break
                h = hs[i % len(hs)]
                B.append((GAP + c * (self.b_tw + GAP), low[c], h))
                low[c] += h + GAP
        for i, (x, y, h) in enumerate(B):
            cv.create_rectangle(x, y, x + self.b_tw, y + h, outline="", fill=self._b_glow(i % 6), tags=("bghost", f"bgh{i % 6}"))
        if B:
            cv.tag_lower("bghost")
            if not getattr(self, "_b_pulsing", False):
                self._b_pulsing = True
                self.after(110, self._b_pulse)

    def _b_glow(self, k):
        dark = sum(self.winfo_rgb(self.b_cv.cget("bg"))) < 3 * 32768
        v = ((36, 41, 47, 53, 47, 41) if dark else (234, 229, 224, 218, 224, 229))[(k - getattr(self, "_b_beat", 0)) % 6]
        return f"#{v:02x}{v:02x}{v:02x}"

    def _b_pulse(self):
        if not self._b_many() or not self.b_cv.find_withtag("bghost"):
            self._b_pulsing = False
            return
        self._b_beat = getattr(self, "_b_beat", 0) + 1
        if not getattr(self, "sizing", False):
            for k in range(6):
                self.b_cv.itemconfigure(f"bgh{k}", fill=self._b_glow(k))
        self.after(110, self._b_pulse)

    def _b_clear_old(self, top, vh):
        limit = LIMITS[self.b_clear_after.get()]
        if not limit:
            return
        passed = [it for it in self.b_items if it["y"] + it["h"] < top - vh]
        drop = {it["id"] for it in passed[:max(0, len(passed) - limit)]}
        if len(drop) < 5:                                    # in small groups, not one by one
            return
        for i in drop:
            self.b_cv.delete(f"b{i}")
        self.b_items = [it for it in self.b_items if it["id"] not in drop]
        self.b_cleared += len(drop)
        self._b_region()

    # ------------------------------------------------------------- one tile
    def _b_kept(self, it):
        return any(self._same(k, it["cur"]) for k in self.s_kept)

    def _b_paint(self, it):
        cv, tag = self.b_cv, f"b{it['id']}"
        cv.delete(tag)
        x, y, w, h = it["x"], it["y"], self.b_tw, it["h"]
        if it["ph"] is None:
            small = it.get("small")                          # made once; scrolling back up only has to show it again
            if small is None or small[0] != (w, h, id(it["cur"]["img"])):
                im = it["cur"]["img"].convert("RGB")
                k = min(w / im.width, h / im.height)
                small = it["small"] = ((w, h, id(it["cur"]["img"])), im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BILINEAR))
            it["ph"] = ImageTk.PhotoImage(small[1])
        cv.create_image(x + w // 2, y + h // 2, image=it["ph"], tags=tag)
        if it["busy"]:
            cv.create_rectangle(x, y, x + w, y + h, fill="#000000", stipple="gray50", outline="", tags=tag)
            cv.create_text(x + w // 2, y + h // 2, text="Drawing…", fill="white", font=("Segoe UI Semibold", 11), tags=tag)
        if self._b_kept(it):
            cv.create_rectangle(x + 1, y + 1, x + w - 1, y + h - 1, outline=KEEP_COL, width=4, tags=tag)
            cv.create_oval(x + w - 34, y + 8, x + w - 8, y + 34, fill=KEEP_COL, outline="", tags=tag)
            cv.create_text(x + w - 21, y + 21, text="✔", fill="white", font=("Segoe UI Semibold", 11), tags=tag)
        it["on"] = True
        if self.b_hover == it["id"]:
            self._b_hover_draw(it)

    def _b_repaint(self):
        """Kept marks may have changed."""
        for it in self.b_items:
            if it.get("on"):
                self._b_paint(it)

    def _b_find(self, px, py):
        x, y = px, self.b_cv.canvasy(py)
        return next((it for it in self.b_items if it.get("on") and it["x"] <= x <= it["x"] + self.b_tw and it["y"] <= y <= it["y"] + it["h"]), None)

    def _b_boxes(self, it):
        """Where a tile's buttons are: (action, text, x0, y0, x1, y1). Small tiles show only the icons."""
        n, w = 2, self.b_tw
        bw = (w - 12 - 6 * (n - 1)) / n
        low = it["y"] + it["h"] - 6
        for i, (act, text) in enumerate(BUTTONS):
            if act == "keep" and self._b_kept(it):
                text = "✕ Remove" if bw > 74 else "✕"
            x, y1 = it["x"] + 6 + i % 2 * (bw + 6), low - 34 * (1 - i // 2)
            yield act, text if bw > (74 if i < 2 else 108) else {"colors": "🎨 Colors", "same": "🖌 Same"}.get(act, text) if bw > 74 else text.split()[0], x, y1 - 28, x + bw, y1

    def _b_hover_at(self, px, py):
        cv = self.b_cv
        inside = px is not None and 0 <= px < cv.winfo_width() and 0 <= py < cv.winfo_height()
        it = self._b_find(px, py) if inside else None
        if (it["id"] if it else None) != self.b_hover:
            self.b_hover = it["id"] if it else None
            cv.delete("bhov")
            cv.configure(cursor="hand2" if it else "")
            if it:
                self._b_hover_draw(it)

    def _b_hover_draw(self, it):
        cv = self.b_cv
        cv.delete("bhov")
        if it["busy"]:
            return
        x, y, w, h = it["x"], it["y"], self.b_tw, it["h"]
        cv.create_rectangle(x, y, x + w, y + h, outline="#57c8ff", width=2, tags="bhov")
        for act, text, x0, y0, x1, y1 in self._b_boxes(it):
            cv.create_rectangle(x0, y0, x1, y1, fill="#111418", outline="#3a4048", tags="bhov")
            cv.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=text, fill="white", font=("Segoe UI Semibold", 9), tags="bhov")

    # ------------------------------------------------------------- what you can do with a design
    def _b_click(self, e):
        it = self._b_find(e.x, e.y)
        if it is None or it["busy"]:
            return
        y = self.b_cv.canvasy(e.y)
        for act, _t, x0, y0, x1, y1 in self._b_boxes(it):
            if x0 <= e.x <= x1 and y0 <= y <= y1:
                return self._b_act(it, act)
        self._b_open(it, it["cur"])

    def _b_key(self, act):
        """Keyboard: works on the design under the pointer."""
        it = next((q for q in self.b_items if q["id"] == self.b_hover), None)
        if it and not it["busy"]:
            self._b_act(it, act)

    def _b_act(self, it, act):
        c = it["cur"]
        s = c["s"]
        if act == "keep":
            i = next((i for i, k in enumerate(self.s_kept) if self._same(k, c)), None)
            if i is None:
                self.s_kept.append(c)
            else:
                self._undo_kept("removed a kept design")
                del self.s_kept[i]
            self._simple_draw_kept()
            if i is None:
                self.s_kept_cv.yview_moveto(1.0)
            self._b_paint(it)
        elif act == "same":
            self._more_colors(c)
        elif act in ("colors", "again"):
            p = {k: v for k, v in s["params"].items() if k != "color_seed"}
            if act == "colors":
                p["color_seed"] = random.randrange(1, 10 ** 7)
                p["picks"] = picks.shuffled(p.get("picks", ""))
            it["busy"] = True
            self._b_paint(it)
            self.b_jobs.put((self.b_gen, it["id"], dict(s, params=p), c["style"], c["seed"] if act == "colors" else random.randrange(10 ** 6, 10 ** 7), self._b_side(s)))
        elif act == "undo" and it["old"]:
            back = it["old"].pop()
            self._b_swap(it, back)
            it["old"].pop()
            self._b_paint(it)
        elif act == "words":
            def save(m):
                c["meta_override"] = m
                for k in self.s_kept:
                    if self._same(k, c):
                        k["meta_override"] = m
                self._kept_store()
            self._meta_editor(self._simple_meta(c), save)
        elif act in ("more", "less"):
            lab = batch.CATEGORIES[s["category"]][1].STYLES.get(c["style"], c["style"])
            try:
                ratings.add(1 if act == "more" else -1, s["category"], c["style"], lab, c["seed"], s["params"].get("color_seed"), s.get("mood"),
                            c.get("season") or s.get("season"), f"{s['W']}x{s['H']}", self._simple_meta(c).get("title", ""))
                self.status.configure(text=f"{lab}: will come up {'more' if act == 'more' else 'less'} often")
            except OSError as e:
                self._log(f"Could not save rating: {e}")
            self._simple_rate_count()
        elif act in ("category", "style"):
            self.s_cat.set(s["category"])
            self.ui["simple_cat"] = s["category"]
            self._simple_mark()
            self._simple_cat_options()
            if act == "style":
                self._b_pick_option(self.s_style, self._s_style_keys, c["style"])
            self._b_restart()

    def _b_pick_option(self, var, options, value):
        """Choose a menu entry by its value without redrawing anything."""
        lab = next((k for k, v in options.items() if v == value), None)
        if lab is None and value and var is self.s_style and self._s_group():          # it is in another group
            self.s_group.set(groups.EVERY)
            self._s_group_text()
            self._s_fill_styles()
            lab = next((k for k, v in self._s_style_keys.items() if v == value), None)
        if lab is not None:
            self._s_busy_opts = True
            var.set(lab)
            self._s_busy_opts = False

    def _b_menu(self, e):
        it = self._b_find(e.x, e.y)
        if it is None or it["busy"]:
            return
        c = it["cur"]
        lab = batch.CATEGORIES[c["s"]["category"]][1].STYLES.get(c["style"], c["style"])
        m = tk.Menu(self, tearoff=0)
        m.add_command(label="✎ Open and edit", command=lambda: self._b_open(it, c))
        for act, text in (("keep", "✕ Remove from kept" if self._b_kept(it) else "👍 Keep"), ("colors", "🎨 New colors"), ("same", "🖌 More with these colors   (X)"), ("again", "🔄 Another design in this style"), ("words", "🏷 Edit title and keywords…")):
            m.add_command(label=text, command=lambda a=act: self._b_act(it, a))
        m.add_command(label="↩ Undo the last change", command=lambda: self._b_act(it, "undo"), state="normal" if it["old"] else "disabled")
        m.add_separator()
        p = (c["s"]["category"], c["style"])
        m.add_command(label="🎯 Use this look: make more with these effects and choices", command=lambda: self._use_look(c))
        mine = tk.Menu(m, tearoff=0)
        self._looks_menu(mine, c)
        m.add_cascade(label="💾 My looks", menu=mine)
        m.add_command(label="✨ More like this one   (M)", command=lambda: self._more_like(c))
        m.add_command(label="🌟 Remove this style from favorites" if p in self.s_favs else "🌟 Add this style to favorites   (F)", command=lambda: self._fav_toggle(p))
        m.add_command(label=f"Only show this style: {lab}", command=lambda: self._b_act(it, "style"))
        m.add_command(label=f"Only show {c['s']['category']}", command=lambda: self._b_act(it, "category"))
        m.add_separator()
        m.add_command(label="⭐ Show this style more often", command=lambda: self._b_act(it, "more"))
        m.add_command(label="👎 Show this style less often", command=lambda: self._b_act(it, "less"))
        m.add_command(label="Show this style again" if p in ratings.HIDDEN else "🚫 Never show this style", command=lambda: self._hide_style(p, p not in ratings.HIDDEN))
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()

    # ------------------------------------------------------------- open one, edit it, go back
    def _b_vars(self):
        return (self.s_style, self.s_size, self.s_mood, self.s_holiday, self.s_bg, self.s_detail, self.s_scale, self.s_font, self.s_place, self.s_word, self.s_year,
                self.s_week, self.s_layout, self.s_theme, *self.s_looks.values(), *self.s_metal.values(), *self.s_dials.values())

    def _b_set_ratio(self, s):
        """Show the shape of a design in the Aspect ratio menu."""
        r = s["W"] / s["H"]
        near = min((k for k, v in batch.RATIOS.items() if isinstance(v, float)), key=lambda k: abs(batch.RATIOS[k] / r - 1))
        self._s_busy_opts = True
        self.s_size.set(near if abs(batch.RATIOS[near] / r - 1) < 0.02 else "Auto")
        self._s_busy_opts = False

    def _b_open(self, it, cur):
        """Show one design with every option. it: its tile on the wall, or None for a kept design."""
        if self.b_focus:
            self._b_unfocus()
        self.b_focus = {"it": it, "cat": self.s_cat.get(), "group": self.s_group.get(), "opts": [v.get() for v in self._b_vars()], "from": self.b_view}
        s = cur["s"]
        self.s_cat.set(s["category"])
        self._simple_mark()
        self._simple_cat_options()
        self._b_pick_option(self.s_style, self._s_style_keys, cur["style"])
        self._look_show(cur)
        self._b_set_ratio(s)
        self._b_still()
        self._b_show()
        self.update_idletasks()
        self.s_hist = []
        self.s_cur = cur
        self._simple_show()
        self._simple_render(s, cur["style"], cur["seed"], 0)      # the same design, drawn sharp for the big view

    def _b_unfocus(self, cat=None):
        """Put the options of the wall back (or keep them, but for another category)."""
        f, self.b_focus = self.b_focus, None
        self.s_cat.set(cat or f["cat"])
        if not cat:
            self._s_group_cat = f["cat"]
            self.s_group.set(f["group"])
        self._simple_mark()
        self._simple_cat_options()
        self._s_busy_opts = True
        for v, old in list(zip(self._b_vars(), f["opts"]))[2 if cat else 0:]:
            v.set(old)
        self._s_busy_opts = False
        self._b_still()
        return f

    def _b_close(self):
        """Back to the wall, with the design as it is now."""
        if not self.b_focus:
            return
        cur = self.s_cur
        f = self._b_unfocus()
        it = f["it"]
        if it and cur and cur is not it["cur"]:
            if self._same(cur, it["cur"]):
                it["cur"].update({k: cur[k] for k in ("meta", "meta_override") if k in cur})
            else:
                small = cur["img"].copy()
                side = self._b_side(cur["s"])
                small.thumbnail((side, side), Image.BILINEAR)
                it["old"] = (it["old"] + [it["cur"]])[-5:]
                it["cur"], it["ph"] = dict(cur, img=small), None
        self._b_show()
        if self.b_view == "many":
            self.update_idletasks()
            self._b_relayout()
        else:
            self._simple_next()

    # ------------------------------------------------------------- kept designs are remembered until saved or removed
    def _kept_store(self):
        self._b_later("_kept_write", 400)

    def _kept_write(self):
        """How to draw each kept design again, plus a small picture of it."""
        from vsg import jobs
        import base64
        rows = []
        for c in self.s_kept:
            pic = c.get("_pic")
            if pic is None:
                im = c["img"].convert("RGB")
                im.thumbnail((700, 700), Image.BILINEAR)
                b = io.BytesIO()
                im.save(b, "JPEG", quality=88)
                pic = c["_pic"] = base64.b64encode(b.getvalue()).decode()
            rows.append({k: c.get(k) for k in ("s", "style", "seed", "season", "meta", "meta_override")} | {"pic": pic})
        try:
            text = json.dumps(rows, default=lambda o: sorted(o) if isinstance(o, set) else str(o))
            path = jobs._path("kept.json")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path + ".tmp", "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(path + ".tmp", path)
        except OSError as e:
            self._log(f"Could not remember the kept designs: {e}")

    def _kept_load(self):
        from vsg import jobs
        import base64
        for r in jobs._load("kept.json", []):
            try:
                mod = batch.CATEGORIES[r["s"]["category"]][1]
                if r["style"] not in mod.STYLES:
                    continue
                img = Image.open(io.BytesIO(base64.b64decode(r["pic"])))
                img.load()
                c = {k: r.get(k) for k in ("s", "style", "seed", "season", "meta", "meta_override")}
                self.s_kept.append(dict(c, img=img, _pic=r["pic"]))
            except Exception:
                continue

    # ------------------------------------------------------------- the settings of the Customize page
    def _b_base_params(self):
        """Create starts from safe defaults, or from the Customize page when that is ticked."""
        return self._rp() if self.s_custom.get() else params.RenderParams()
