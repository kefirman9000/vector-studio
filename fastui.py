"""Parts of the window that must stay quick while scrolling.

Every ttk widget is a window of its own to Windows. A list of seventy buttons inside a scrolling area means seventy
windows to move and repaint for each step of the wheel. NavList draws the whole list on one canvas instead, so a step
costs the same however long the list is."""
import time
import tkinter as tk
from tkinter import font as tkfont, ttk

from PIL import Image, ImageDraw, ImageTk


class NavList(ttk.Frame):
    """A scrolling list to pick one row from: [(icon, name, value)]. A row whose value is None is a heading."""

    def __init__(self, master, rows, var, command, dark=True, width=190):
        super().__init__(master)
        self.rows, self.var, self.command = rows, var, command
        self.f, self.fb = tkfont.Font(family="Segoe UI", size=10), tkfont.Font(family="Segoe UI Semibold", size=10)
        self.h = max(self.f.metrics("linespace"), self.fb.metrics("linespace")) + 14
        self.gap = 2
        self.hot, self.pics, self.wide = None, {}, 0
        cv = self.cv = tk.Canvas(self, highlightthickness=0, bd=0, width=width, yscrollincrement=1, cursor="hand2", takefocus=1)
        self.sb = ttk.Scrollbar(self, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=self._scrolled)
        cv.pack(side="left", fill="both", expand=True)
        self.sb.pack(side="right", fill="y")
        self.at = {v: i for i, (_e, _n, v) in enumerate(rows) if v is not None}
        icon = max([self.f.measure(e) for e, _n, _v in rows] or [0])
        self.pill = cv.create_image(0, 0, anchor="nw", state="hidden")
        self.glow = cv.create_image(0, 0, anchor="nw", state="hidden")
        cv.configure(width=max(width, 34 + icon + max([self.fb.measure(n) for _e, n, _v in rows] or [0])))
        self.items = []
        caps = tkfont.Font(family="Segoe UI Semibold", size=8)
        self.heads = set()
        for i, (e, n, v) in enumerate(rows):
            y = i * (self.h + self.gap) + self.h / 2
            if v is None:
                self.heads.add(i)
                self.items.append((cv.create_text(0, y, text=""), cv.create_text(6, y + 5, text=n.upper(), anchor="w", font=caps)))
                continue
            self.items.append((cv.create_text(10 + icon / 2, y, text=e, font=self.f), cv.create_text(18 + icon, y, text=n, anchor="w", font=self.f)))
        cv.bind("<Configure>", self._sized)
        cv.bind("<Motion>", lambda e: self._hover(e.y))
        cv.bind("<Leave>", lambda e: self._hover(None))
        cv.bind("<Button-1>", self._click)
        for k, d in (("<Up>", -1), ("<Down>", 1)):                    # after Tab has brought the keyboard here
            cv.bind(k, lambda e, d=d: self._step(d))
        self.restyle(dark)

    def restyle(self, dark):
        self.dark = dark
        back = ttk.Style().lookup("TFrame", "background") or ("#1c1c1c" if dark else "#fafafa")
        self.ink, self.ink_on = ("#fafafa", "#000000") if dark else ("#1c1c1c", "#ffffff")
        self.cv.configure(bg=back)
        for i, (a, b) in enumerate(self.items):
            self.cv.itemconfigure(a, fill=self.ink)
            self.cv.itemconfigure(b, fill=("#9aa0a6" if dark else "#5f6368") if i in self.heads else self.ink)
        self._pills()
        self.mark(False)

    def _pills(self):
        """The rounded bars behind the chosen row and the row under the pointer."""
        w = self.wide or 180
        for name, item, c in (("on", self.pill, "#57c8ff" if self.dark else "#005fb8"), ("hot", self.glow, "#2d2d2d" if self.dark else "#e9e9e9")):
            im = Image.new("RGBA", (w * 4, self.h * 4), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 4 - 1, self.h * 4 - 1), radius=20, fill=c)
            self.pics[name] = ImageTk.PhotoImage(im.resize((w, self.h), Image.LANCZOS), master=self)
            self.cv.itemconfigure(item, image=self.pics[name])

    def _sized(self, e):
        self.cv.configure(scrollregion=(0, 0, e.width, len(self.rows) * (self.h + self.gap)))
        if e.width - 6 != self.wide and e.width > 30:
            self.wide = e.width - 6
            self._pills()

    def _scrolled(self, lo, hi):
        self.sb.set(lo, hi)
        if self.hot is not None:                                      # the list moved under the pointer
            self._hover(self.cv.winfo_pointery() - self.cv.winfo_rooty())

    def _row(self, y):
        if y is None or not 0 <= y < self.cv.winfo_height():
            return None
        i = int(self.cv.canvasy(y) // (self.h + self.gap))
        return i if 0 <= i < len(self.rows) and i not in self.heads else None

    def _hover(self, y):
        i = self._row(y)
        if i == self.hot:
            return
        self.hot = i
        if i is None or self.rows[i][2] == self.var.get():
            self.cv.itemconfigure(self.glow, state="hidden")
        else:
            self.cv.coords(self.glow, 0, i * (self.h + self.gap))
            self.cv.itemconfigure(self.glow, state="normal")

    def _click(self, e):
        i = self._row(e.y)
        if i is not None:
            self._pick(i)

    def _step(self, d):
        i = self.at.get(self.var.get(), 0) + d
        while i in self.heads:
            i += d
        if 0 <= i < len(self.rows):
            self._pick(i)
        return "break"

    def _pick(self, i):
        self.var.set(self.rows[i][2])
        self.mark()
        self.cv.itemconfigure(self.glow, state="hidden")
        self.update_idletasks()                                       # the click shows at once, before the work it starts
        self.command()

    def mark(self, see=True):
        """Show which row is chosen (and bring it into view)."""
        on = self.at.get(self.var.get())
        for i in {getattr(self, "_on", None), on} - {None}:
            sel = i == on
            for t in self.items[i]:
                self.cv.itemconfigure(t, fill=self.ink_on if sel else self.ink, font=self.fb if sel else self.f)
        self._on = on
        if on is None:
            self.cv.itemconfigure(self.pill, state="hidden")
            return
        y = on * (self.h + self.gap)
        self.cv.coords(self.pill, 0, y)
        self.cv.itemconfigure(self.pill, state="normal")
        vh = self.cv.winfo_height()
        if see and vh > 50:
            top, full = self.cv.canvasy(0), len(self.rows) * (self.h + self.gap)
            if y < top or y + self.h > top + vh:
                self.cv.yview_moveto(max(0, y - vh / 2) / max(1, full))


def fit_scroll(cv, body):
    """Keep the scrolling range of canvas cv as tall as the frame inside it. Tk also reports a frame as changed when it
    only moves, which is every step of the wheel: measuring everything again each time made whole pages stutter."""
    last = [None]

    def changed(e):
        if (e.width, e.height) != last[0]:
            last[0] = (e.width, e.height)
            cv.configure(scrollregion=(0, 0, e.width, e.height))
    body.bind("<Configure>", changed)


WHEEL_PX = 64          # how far one wheel notch scrolls, in pixels (touchpads send smaller steps, added up smoothly)
FRAME = 0.012          # at most one move per screen refresh or so; wheel steps in between are added together


def install_wheel(root):
    """One mouse-wheel handler for the whole app: it scrolls the scrollable area under the pointer, even over the
    labels, buttons and dropdowns inside it. Small touchpad steps add up instead of being rounded away, and quick steps
    are put together, so a fast spin of the wheel never leaves a queue of redraws behind. Lists and text boxes keep
    their own scrolling. Dropdowns and spin boxes don't change their value when the wheel passes over them."""
    todo, state = {}, {"job": None, "last": 0.0}

    def target(w):
        if w is None or w.winfo_class() in ("Treeview", "Text", "Listbox"):
            return None                                       # these scroll themselves
        while w is not None:
            if isinstance(w, tk.Canvas) and w.cget("yscrollcommand"):
                top, bot = w.yview()
                if bot - top < 0.999:                         # only when there is something to scroll
                    return w
            w = w.master
        return None

    def flush():
        state["job"], state["last"] = None, time.perf_counter()
        for c, d in list(todo.items()):
            n = int(d)
            if not n:
                continue
            todo[c] = d - n
            try:
                if str(c.cget("yscrollincrement")) != "1":
                    c.configure(yscrollincrement=1)
                c.yview_scroll(n, "units")
            except tk.TclError:                               # its window was closed meanwhile
                todo.pop(c, None)
        state["last"] = time.perf_counter()

    def wheel(e, delta=None):
        try:
            under = root.winfo_containing(e.x_root, e.y_root)
        except (KeyError, tk.TclError):                       # pointer over a menu or a closing window
            under = None
        try:
            c = target(under if under is not None else (e.widget if isinstance(e.widget, tk.Misc) else None))
        except (KeyError, tk.TclError):
            return None
        if c is None:
            return None
        step = -(e.delta if delta is None else delta) / 120.0 * WHEEL_PX
        for k in [k for k in todo if k is not c]:
            del todo[k]
        was = todo.get(c, 0.0)
        todo[c] = step if was * step < 0 else was + step      # turning round answers at once
        if state["job"] is None:
            wait = FRAME - (time.perf_counter() - state["last"])
            if wait <= 0:
                flush()
            else:
                state["job"] = root.after(max(1, int(wait * 1000)), flush)
        return "break"

    root.bind_all("<MouseWheel>", wheel)
    root.bind_all("<Button-4>", lambda e: wheel(e, 120))      # Linux
    root.bind_all("<Button-5>", lambda e: wheel(e, -120))
    for cls in ("TCombobox", "TSpinbox"):
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            root.unbind_class(cls, ev)


def steady_windows(root):
    """Windows that open on top keep their size when a text in them changes. They only grow, when something needs more room."""
    def hold(win):
        try:
            if not win.winfo_exists():
                return
            w, h, rw, rh = win.winfo_width(), win.winfo_height(), win.winfo_reqwidth(), win.winfo_reqheight()
            if win.winfo_ismapped() and (rw > w or rh > h or not win._held):
                win._held = True
                win.geometry(f"{min(max(w, rw), win.winfo_screenwidth() - 20)}x{min(max(h, rh), win.winfo_screenheight() - 80)}")
            win.after(250, hold, win)
        except tk.TclError:
            pass

    def shown(e):
        win = e.widget
        if not isinstance(win, tk.Toplevel) or win.overrideredirect() or hasattr(win, "_held"):
            return
        win._held = False
        if abs(win.winfo_width() - win.winfo_reqwidth()) < 3 and abs(win.winfo_height() - win.winfo_reqheight()) < 3:      # not one with a size of its own
            win.after(60, hold, win)
    root.bind_class("Toplevel", "<Map>", shown, add="+")


class Shell(ttk.Frame):
    """All of the window's contents. While the window is being resized nothing in here moves: every button and list is a window of its own to
    Windows, and laying out hundreds of them for each step of the mouse is what made that crawl. Light boxes stand in for it until the mouse
    is let go; then everything is laid out once."""
    REST = 130          # ms without a change: done

    def __init__(self, root, plan=None, done=None):
        super().__init__(root)
        self.root, self.plan, self.done = root, plan, done
        self.size, self.want, self.job, self.beat, self.busy, self.n = None, None, None, None, False, 0
        self.cover = tk.Canvas(root, highlightthickness=0, bd=0)
        root.sizing = False
        root.bind("<Configure>", self._changed, add="+")

    def _changed(self, e):
        if e.widget is not self.root or (e.width, e.height) == (self.want or self.size):
            return
        if self.size is None or not self.root.winfo_viewable():               # still being built
            self.size = (e.width, e.height)
            self.place(x=0, y=0, width=e.width, height=e.height)
            return
        self.want = (e.width, e.height)
        if not self.busy:
            self.busy = self.root.sizing = True
            st = ttk.Style()
            self.back = st.lookup("TFrame", "background") or "#1c1c1c"
            dark = sum(self.winfo_rgb(self.back)) < 3 * 32768
            self.tones = ["#%02x%02x%02x" % (v, v, v) for v in ((40, 44, 49, 54, 49, 44) if dark else (232, 228, 223, 218, 223, 228))]
            self.cover.configure(bg=self.back)
            self.boxes = self.plan() if self.plan else (lambda w, h: [(12, 12, w - 12, h - 12)])
            self.cover.place(x=0, y=0, relwidth=1, relheight=1)
            tk.Misc.tkraise(self.cover)
            self.beat = self.after(90, self._pulse)
        self._draw()
        if self.job:
            self.after_cancel(self.job)
        self.job = self.after(self.REST, self._rest)

    def _draw(self):
        cv, (w, h) = self.cover, self.want
        B = [b for b in self.boxes(w, h) if b[2] - b[0] > 6 and b[3] - b[1] > 6]
        have = cv.find_withtag("b")
        for i, b in enumerate(B):
            if i < len(have):
                cv.coords(have[i], *b)
                cv.itemconfigure(have[i], state="normal")
            else:
                cv.create_rectangle(*b, outline="", fill=self.tones[i % len(self.tones)], tags=("b", f"g{i % len(self.tones)}"))
        for q in have[len(B):]:
            cv.itemconfigure(q, state="hidden")

    def _pulse(self):
        """A soft wave of light over the boxes: six colours change places, nothing is drawn anew."""
        self.n += 1
        for g in range(len(self.tones)):
            self.cover.itemconfigure(f"g{g}", fill=self.tones[(g - self.n) % len(self.tones)])
        self.beat = self.after(90, self._pulse)

    def _held(self):
        """Is the mouse button still down (it only rests a moment)?"""
        try:
            import ctypes
            return bool(ctypes.windll.user32.GetAsyncKeyState(1 if not ctypes.windll.user32.GetSystemMetrics(23) else 2) & 0x8000)
        except Exception:                                                     # not on Windows
            return False

    def _rest(self):
        self.job = None
        if self._held():
            self.job = self.after(60, self._rest)
            return
        self.size, self.want = self.want, None
        try:
            self.place_configure(width=self.size[0], height=self.size[1])
            self.root.update_idletasks()                                      # laid out once, under the boxes
            self.root.sizing = False
            if self.done:
                self.done()
        finally:
            self.root.sizing = self.busy = False
            if self.beat:
                self.after_cancel(self.beat)
                self.beat = None
            self.cover.place_forget()
