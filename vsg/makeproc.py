"""Make a batch of designs in a separate process, so the window never freezes while hundreds or thousands are made
(Python runs one thread at a time: a big batch on a thread inside the app starved the window).

run(kwargs, progress, should_stop) behaves like batch.run_mixed(**kwargs, progress=progress, should_stop=should_stop): the same
progress messages arrive (designs drawn, files saved), Stop works, and it returns the same (folder, records).
If a separate process can't be started, the batch runs on the caller's thread as before.
"""
import queue as _queue
import traceback


BATCH_SETTINGS = ("SET_N", "SET_BACKGROUNDS", "STYLE_LIMIT")


def _child(kwargs, q, stop):
    try:
        from .prefetch import _lower_priority
        _lower_priority()                       # the window always comes first
    except Exception:
        pass
    try:
        from . import batch, params

        def log(msg="", **kw):
            small = {k: kw[k] for k in ("done", "total") if k in kw and isinstance(kw[k], (int, float))}
            if kw.get("candidate") is not None:
                small["candidate"] = True       # the drawing itself stays here: only the fact that one was made
            q.put(("log", str(msg)[:400], small))
        kw = dict(kwargs)
        for name, val in kw.pop("_batch_settings", {}).items():      # the app's "too similar" settings
            setattr(batch, name, val)
        kw["rp"] = params.RenderParams.from_dict(kw.pop("rp_dict"))
        if kw.pop("_plan_only", False):            # the app's drawing processes save them, several at a time
            res = [{k: v for k, v in c.items() if k != "thumb"} for c in batch.plan_mixed(progress=log, should_stop=stop.is_set, **kw)]
        else:
            res = batch.run_mixed(progress=log, should_stop=stop.is_set, **kw)
        q.put(("done", res, None))
    except Exception:
        q.put(("error", traceback.format_exc()[-3000:], None))


SAVING = ("fmt", "embed_xmp", "sites", "split_icons", "swatches", "formats")        # what batch.export needs and plan_mixed doesn't


def run(kwargs, progress, should_stop):
    """kwargs: batch.run_mixed's keyword arguments, with the RenderParams as rp_dict (a plain dict)."""
    from . import prefetch
    if prefetch.running() is None:
        return _run(kwargs, progress, should_stop)
    from . import batch
    plan = {k: v for k, v in kwargs.items() if k not in SAVING}
    cands = _run(dict(plan, _plan_only=True), progress, should_stop)
    save = {k: kwargs[k] for k in SAVING + ("out_root", "check_history") if k in kwargs}

    def log(msg="", **kw):                          # (the pictures are not shown for these)
        progress(str(msg)[:400], **{k: kw[k] for k in ("done", "total") if k in kw})
    return batch.export(cands, progress=log, should_stop=should_stop, **save)


def _run(kwargs, progress, should_stop):
    from . import batch as _b
    # settings kept on the batch module (sets, style limit) don't cross into a new process by themselves
    kwargs = dict(kwargs, _batch_settings={k: getattr(_b, k) for k in BATCH_SETTINGS})
    try:
        import multiprocessing as mp
        ctx = mp.get_context("spawn")
        q, stop = ctx.Queue(), ctx.Event()
        p = ctx.Process(target=_child, args=(kwargs, q, stop), daemon=True, name="vs-make")
        p.start()
    except Exception:
        from . import batch, params
        kw = dict(kwargs)
        kw.pop("_batch_settings", None)
        kw["rp"] = params.RenderParams.from_dict(kw.pop("rp_dict"))
        make = batch.plan_mixed if kw.pop("_plan_only", False) else batch.run_mixed
        return make(progress=progress, should_stop=should_stop, **kw)
    result = None
    try:
        while True:
            if should_stop():
                stop.set()
            try:
                kind, a, b = q.get(timeout=0.3)
            except _queue.Empty:
                if not p.is_alive():
                    try:                                  # anything it sent just before it ended
                        kind, a, b = q.get(timeout=1.0)
                    except _queue.Empty:
                        raise RuntimeError(f"the design maker stopped unexpectedly (exit code {p.exitcode})")
                else:
                    continue
            if kind == "log":
                try:
                    progress(a, **({**b, "candidate": object()} if b.get("candidate") else b))
                except Exception:
                    pass
            elif kind == "done":
                result = a
                break
            else:
                raise RuntimeError("making designs failed:\n" + a)
    finally:
        if p.is_alive():
            p.join(timeout=5)
            if p.is_alive():
                p.terminate()
    return result
