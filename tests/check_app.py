"""Does the window work? Opens the app, waits for designs, goes through its pages, categories and a search, and resizes it. Any error in the window
counts. Needs a screen (on Linux: xvfb-run -a python tests/check_app.py)."""
import os
import sys
import tempfile
import time
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main():
    home = tempfile.mkdtemp(prefix="vector-studio-check-")                    # not the settings of whoever runs this
    os.environ.update(HOME=home, USERPROFILE=home, APPDATA=home, LOCALAPPDATA=home)
    import app
    errors, said = [], []
    app.App._check_updates = lambda *a, **k: None
    a = app.App()
    a.report_callback_exception = lambda *e: errors.append("".join(traceback.format_exception(*e)))

    def run(secs, until=lambda: False):
        end = time.time() + secs
        while time.time() < end and not until():
            a.update()
            time.sleep(0.005)
        return until()

    def check(ok, what):
        said.append(("ok      " if ok else "FAILED  ") + what)
        print(said[-1], flush=True)
    check(run(150, lambda: len(a.b_items) >= 2), "designs appear on the wall")
    for page in list(a.pages.titles.values()):
        a._go(page)
        run(0.6)
    a._go("Create")
    check(not errors, "every page opens")
    for w, h in ((1300, 800), (1500, 900), (1180, 760), (1440, 920)):
        a.geometry(f"{w}x{h}")
        run(0.05)
    run(1.0)
    check(not getattr(a, "sizing", False) and a.b_cv.winfo_ismapped(), "the window can be resized")
    for cat in app.batch.CATEGORIES:
        a.s_cat.set(cat)
        a._simple_pick()
        run(0.12)
    check(not errors, "every category opens")
    a.s_vid.set(True)
    a.s_find.set("robots")
    a._find_go()
    check(bool(a.s_found) and run(120, lambda: len(a.b_items) >= 1), "a search among designs with video finds some")
    a.s_vid.set(False)
    a._find_clear()
    a._b_set_view("one")
    check(run(120, lambda: a.s_cur is not None), "One by one shows a design")
    for e in errors[:5]:
        print("ERROR in the window:\n" + e)
    bad = len(errors) + sum(q.startswith("FAILED") for q in said)
    print("ok" if not bad else f"{bad} problems", flush=True)
    try:
        from vsg import prefetch
        prefetch.shutdown()
    except Exception:
        pass
    os._exit(1 if bad else 0)


if __name__ == "__main__":
    main()
