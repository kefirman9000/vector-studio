"""Draws assets/splash.png: the picture the packaged app shows the moment it is opened, while it unpacks itself
(PyInstaller's --splash). Run: python tools/make_splash.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from vsg import fonts                     # noqa: E402
from vsg.core import Doc, Shape, polygon, rect   # noqa: E402
from vsg.export import render             # noqa: E402

W, H = 520, 260
doc = Doc(W, H, "#1C1C1C")
doc.add("Bar", Shape(rect(0, H - 6, W, 6), fill="#F5A524"))
cx, cy, r = 92, 118, 34
doc.add("Logo", Shape(polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]), fill="#F5A524"))
shapes, w, cap, _ = fonts.text("montserrat_bold", "Vector Studio", 150, cy - 8, 34, 0, "#FFFFFF", keep_case=True)
for sh in shapes:
    sh.path = sh.path.translate(w / 2, 0)        # text() centres on x: shift so it starts at x = 150
    doc.add("Text", sh)
sub, w2, _, _ = fonts.text("montserrat", "Starting...", 150, cy + 34, 15, 0, "#B4B9BF", keep_case=True)
for sh in sub:
    sh.path = sh.path.translate(w2 / 2, 0)
    doc.add("Text", sh)
out = os.path.join(os.path.dirname(__file__), "..", "assets", "splash.png")
render(doc, W, supersample=2).save(out)
print("wrote", os.path.normpath(out))
