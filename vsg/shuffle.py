"""What comes next when nothing in particular is asked for: the Create page of the PC app and the phone page both
draw their next design here.

A plain draw over all styles kept coming back to the few categories that hold most of them. Here the category is
drawn first (big ones a little more often, never one that was on screen a moment ago) and then a style in it that
hasn't been shown for the longest while. `seen` is the memory: the picks so far, oldest first, kept between sessions."""
import random

MEMORY = 1500


def _family(style):
    """city_winter and city_easter are the same picture in other colours."""
    return style.split("_")[0] if "_" in style else style


def pick(pools, seen, weights=None, mix=None, rng=None):
    """(category, style). pools: {category: [styles]}. seen: [(category, style)], newest last. weights:
    {(category, style): factor} from ratings, 0 = never. mix: {category: share} when the user set the shares."""
    r = rng or random
    weights = weights or {}
    w = lambda c, s: max(0.0, float(weights.get((c, s), 1.0)))
    full = {c: list(v) for c, v in pools.items() if v}
    live = {c: [s for s in v if w(c, s) > 0] for c, v in full.items()}
    live = {c: v for c, v in live.items() if v} or full
    if mix:
        live = {c: v for c, v in live.items() if float(mix.get(c) or 0) > 0} or live
    cats = list(live)
    odds = []
    if mix and any(float(mix.get(c) or 0) > 0 for c in cats):
        odds = [float(mix.get(c) or 0) for c in cats]                 # the user's own shares are kept as they are
    else:
        n = len(cats)
        gap = {}
        for i, (c, _s) in enumerate(reversed(seen[-4 * n:] if n else [])):
            gap.setdefault(c, i)                                      # how many designs ago
        rest = min(8, n // 3)
        for c in cats:
            g = gap.get(c, 10 ** 6)
            odds.append(0.0 if g < rest else sum(w(c, s) or 1e-3 for s in live[c]) ** 0.5 * min(1.0, (g + 1) / (0.6 * n)))
    if not any(odds):
        odds = [1.0] * len(cats)
    cat = r.choices(cats, odds)[0]
    styles = live[cat]
    mine = [s for c, s in reversed(seen) if c == cat]                 # newest first
    last = list(dict.fromkeys(s for s in mine if s in styles))
    old = set(last[:int(0.75 * len(styles))])                         # most others get their turn before one returns
    fresh = [s for s in styles if s not in old] or styles
    near = [_family(s) for s in mine[:4]]
    return cat, r.choices(fresh, [(w(cat, s) or 1e-3) * (0.15 if _family(s) in near else 1.0) for s in fresh])[0]


def remember(seen, cat, style):
    seen.append((cat, style))
    del seen[:-MEMORY]


def load(rows):
    """The memory from its stored form, ["category|style", ...]."""
    out = []
    for x in rows if isinstance(rows, list) else []:
        if isinstance(x, str) and "|" in x:
            out.append(tuple(x.split("|", 1)))
    return out[-MEMORY:]


def dump(seen):
    return ["%s|%s" % p for p in seen]
