"""Live checks for the metadata editor (Adobe + Shutterstock rules)."""
import re

from .sites import CONTENT_TYPE_WORDS, adobe_title


def clean_keywords(text):
    out = []
    for k in re.split(r"[,\n;]+", text or ""):
        k = " ".join(k.strip().lower().split())
        if k and k not in out:
            out.append(k)
    return out


def check(title, keywords, short=""):
    """[(level, message)] where level is 'bad' or 'warn'."""
    msgs = []
    if not title.strip():
        msgs.append(("bad", "Title is empty."))
    src = short.strip() or title
    at = adobe_title(src)
    if len(title) > 200:
        msgs.append(("bad", f"Title is {len(title)} characters; keep it under 200."))
    if "," in src or len(src) > 70:
        msgs.append(("warn", f"Adobe's CSV will use: \"{at}\" ({len(at)}/70, no commas)."))
    if re.search(r"[^\x20-\x7E]", title):
        msgs.append(("warn", "Title has special characters; they'll be made plain for Shutterstock and Adobe."))
    n = len(keywords)
    if n < 7:
        msgs.append(("bad", f"{n} keywords: Shutterstock needs at least 7."))
    elif n < 25:
        msgs.append(("warn", f"{n} keywords: 30-40 usually works best."))
    if n > 49:
        msgs.append(("bad", f"{n} keywords: Adobe takes at most 49 (Shutterstock 50)."))
    ct = [k for k in keywords if k in CONTENT_TYPE_WORDS or any(w in CONTENT_TYPE_WORDS for w in k.split())]
    if ct:
        msgs.append(("warn", "Adobe asks for no content-type words; removed for Adobe only: " + ", ".join(ct[:6])))
    bad_chars = [k for k in keywords if re.search(r"[^a-z0-9 \-']", k)]
    if bad_chars:
        msgs.append(("warn", "Keywords with special characters: " + ", ".join(bad_chars[:5])))
    words = {}
    for k in keywords:
        for w in k.split():
            words[w] = words.get(w, 0) + 1
    rep = [w for w, c in words.items() if c > 3 and len(w) > 3]
    if rep:
        msgs.append(("warn", "Repeated a lot (may look like keyword stuffing): " + ", ".join(rep[:5])))
    if re.search(r"\b(logo|brand|trademark|in the style of|inspired by)\b", " ".join([title] + keywords), re.I):
        msgs.append(("bad", "Contains a restricted term (logo / brand / 'in the style of')."))
    return msgs
