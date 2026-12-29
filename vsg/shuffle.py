"""What comes next when nothing in particular is asked for: the Create page of the PC app and the phone page both
draw their next design here.

It works like a deck of cards: every style of every category comes up once before any comes back (styles rated up come
back sooner, those rated down later, hidden ones never), shuffled so that the same category or a look-alike does not
follow itself. `seen` is the memory: the picks so far, oldest first, kept between sessions."""
import random

MEMORY = 5000
OFTEN = {"grind_mirrors": 2.0}                                      # favourites: they come up this much more often


def _family(style):
    """city_winter and city_easter are the same picture in other colours."""
    if style.startswith(("grind_", "metal_")):                        # these share a name, not a look
        return style
    return style.split("_")[0] if "_" in style else style


def pick(pools, seen, weights=None, mix=None, rng=None):
    """(category, style). pools: {category: [styles]}. seen: [(category, style)], newest last. weights:
    {(category, style): factor} from ratings, 0 = never. mix: {category: share} when the user set the shares."""
    r = rng or random
    weights = weights or {}
    w = lambda c, s: max(0.0, float(weights.get((c, s), 1.0)) * OFTEN.get(s, 1.0))
    full = {c: list(v) for c, v in pools.items() if v}
    live = {c: [s for s in v if w(c, s) > 0] for c, v in full.items()}
    live = {c: v for c, v in live.items() if v} or full
    if mix:
        live = {c: v for c, v in live.items() if float(mix.get(c) or 0) > 0} or live
    if mix and any(float(mix.get(c) or 0) > 0 for c in live):         # the user's own shares are kept as they are
        cats = list(live)
        cat = r.choices(cats, [float(mix.get(c) or 0) for c in cats])[0]
        live = {cat: live[cat]}
    count = {}
    for p in seen:
        count[p] = count.get(p, 0) + 1
    cards = [(c, s) for c, v in live.items() for s in v]
    turn = {p: (count.get(p, 0) + 1) / max(w(*p), 1e-3) - 1 for p in cards}      # how many rounds it is ahead
    just = set([p for p in seen if p in turn][-min(300, max(1, int(0.35 * len(cards)))):] if len(cards) > 1 else [])
    deck = [p for p in cards if p not in just] or cards
    low = min(turn[p] for p in deck)
    left = [p for p in deck if turn[p] < low + 0.5]                   # still to come in this round
    few = max(2, min(40, len(cards) // 10))
    if len(left) < few:                                               # the last few cards: the next round is shuffled in
        left = sorted(deck, key=lambda p: turn[p])[:few]
    size = {}
    for c, _s in left:
        size[c] = size.get(c, 0) + 1
    ago = {}
    for i, (c, _s) in enumerate(reversed(seen[-12:])):
        ago.setdefault(c, i)                                          # how many designs ago
    rest = lambda c: min(8, int(0.40 * len(left) / size[c]))          # a category with a third of the cards may come every other time
    good = [p for p in left if ago.get(p[0], 99) >= rest(p[0])] or left
    big = max(size, key=size.get)                                     # the largest one waits now and then, and has to make up for it, or it would be left over
    share = size[big] / len(left)
    if share > 0.15 and len(size) > 1 and any(p[0] == big for p in good):
        mine = r.random() < min(0.92, share / max(0.08, 1 - rest(big) * share))
        good = [p for p in good if (p[0] == big) == mine] or good
    near = {_family(s) for _c, s in seen[-10:]}
    return r.choices(good, [0.12 if _family(s) in near else 1.0 for _c, s in good])[0]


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
