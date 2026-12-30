"""Models by other makers (vsg/brickfree.py) must never reach a stock site: not picked by chance, no site files, no spreadsheet rows, always a credit.
    python3 tests/check_free_models.py"""
import glob
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vsg import anim, batch, brickfree, params, webgen  # noqa: E402
from vsg.brickfree_data import MODELS  # noqa: E402

CAT = "Retro 3D & dither"


def main():
    assert set(MODELS) == set(brickfree.NAMES), set(MODELS) ^ set(brickfree.NAMES)
    assert all("brick_free" not in L for L in batch.awake(batch.CATEGORIES).values())
    assert all(st != "brick_free" for _c, st, _w in anim.video_pairs()) and "brick_free" not in webgen._styles(CAT, False) and "brick_free" not in webgen.catalog()
    assert any(st != "brick_free" for _c, st in batch.random_picks(5))
    with tempfile.TemporaryDirectory() as tmp:
        cands = batch.plan(CAT, ["brick_free"], 1, 4800, 4800, seed=5, check_history=False, rp=params.RenderParams(brk_free="cat"))
        cands += batch.plan(CAT, ["brick_free"], 1, 4800, 4800, seed=6, check_history=False, rp=params.RenderParams(brk_free="ship"))
        cands += batch.plan(CAT, ["brick_models"], 1, 4800, 4800, seed=7, check_history=False)
        out, recs = batch.export(cands, "eps", tmp, sites=["adobe", "shutterstock"], check_history=False)
        free = [r for r in recs if r["style"] == "brick_free"]
        assert len(recs) == 3 and len(free) == 2 and all(not r["files"] and r["by"] for r in free), recs
        sent = [f for f in glob.glob(os.path.join(out, "sites", "**", "*"), recursive=True) if os.path.isfile(f)]
        for r in free:
            assert not any(r["base"] in os.path.basename(f) for f in sent), sent
            assert not any(r["base"] in open(f, encoding="utf-8", errors="ignore").read() for f in sent if f.endswith(".csv"))
            for name in ("SVG/%s.svg", "EPS/%s.eps", "PNG 3000px/%s.png"):
                assert os.path.getsize(os.path.join(out, "files", name % r["base"])) > 1000
        note = open(os.path.join(out, "files", "Credits.txt"), encoding="utf-8").read()
        assert all(r["base"] in note for r in free) and "Mike Judge" in note and "creativecommons.org/licenses/by/4.0" in note, note
        assert note.count("Put the credit") == 1, note
        own = next(r for r in recs if r["style"] == "brick_models")
        assert own["files"].get("adobe") and any(f.endswith(".eps") for f in sent)
        svg = open(os.path.join(out, "files", "SVG", free[0]["base"] + ".svg"), encoding="utf-8").read(6000)
        print("credit inside the file:", "Mike Judge" in svg)
        print(note)
    print("ok")


if __name__ == "__main__":
    main()
