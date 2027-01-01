# Every reference head so far

`vsg/headform.py` always holds the newest one: it is the head the app uses. This folder keeps the ones before it, whole. It is not part of the app or the phone page, and the app never shows these names.

| Date | State | File | Made from |
| --- | --- | --- | --- |
| 2027-01-01a | newest | `vsg/headform.py` | as f, with the mouth, chin and jaw measured in a video |
| 2026-12-31f | old | `head_2026_12_31_f.py` | as e, half way to a retouched bust with stubble: mouth area and jawline |
| 2026-12-31e | old | `head_2026_12_31_e.py` | as d, with lips, fold and chin after clean-shaven photos |
| 2026-12-31d | old | `head_2026_12_31_d.py` | as c, with the neck, nape and ears of a cleaned bust |
| 2026-12-31c | old | `head_2026_12_31_c.py` | two full scans, ears from a scan (1.322.0) |
| 2026-12-31b | old | `head_2026_12_31_b.py` | three rough scans and photos (1.319.0) |
| 2026-12-31a | old | `head_2026_12_31_a.py` | the first two models, edited by hand (1.313.0) |

To look at one in code: `sculpt.reference_head(p, "2026-12-31b")`. To go back to one, swap its file with `vsg/headform.py` and change `STATE` in both.

A new head: move `vsg/headform.py` here as `head_<its DATE>.py` with `STATE = "old"`, then put the new one in its place with the day as its `DATE` (a, b, c for several on one day) and `STATE = "newest"`.

Only shapes belong here: no photos, scans or textures.
