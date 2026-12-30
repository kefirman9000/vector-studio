"""Does the design code still start and draw on the phone page? There Python runs in the browser (Pyodide), without ssl, tkinter,
sqlite3 and a few more, and without cairo and OpenCV. Run before every release:
    python web/phone_check.py                 the whole code loads, and one design of every category is drawn
    python web/phone_check.py style style...  these styles too"""
import importlib.abc
import json
import os
import sys

GONE = {"ssl", "_ssl", "sqlite3", "tkinter", "multiprocessing", "_multiprocessing", "lzma", "curses", "fcntl", "cv2", "cairo", "cairocffi", "imageio_ffmpeg"}


class No(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in GONE or name in ("vsg.flagdata2", "vsg.brickparts", "vsg.brickfree_data"):
            raise ModuleNotFoundError(f"No module named '{name}'", name=name)
        return None


def main(styles):
    for k in [k for k in sys.modules if k.split(".")[0] in GONE or k.startswith("vsg")]:
        del sys.modules[k]
    sys.meta_path.insert(0, No())
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from vsg import batch, webgen
    bad = 0
    jobs = [(c, next(iter(webgen._styles(c, False)))) for c in batch.CATEGORIES] + [(c, s) for s in styles for c, (_k, m) in batch.CATEGORIES.items() if s in m.STYLES]
    for c, s in jobs:
        try:
            assert webgen.make(c, s, 7)
        except Exception as e:
            bad += 1
            print("NOT ON THE PHONE:", c, s, repr(e)[:200])
    print(f"phone page: {len(json.loads(webgen.catalog()))} categories, {len(jobs)} designs drawn, {bad} failed")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
