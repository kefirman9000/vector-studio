"""Seamless looping videos (MP4) of designs.

Every design can loop with a gentle camera move: the picture is drawn once a little larger than the video, then each
frame is a slightly moved crop of it (a slow pan, a breathing zoom, a small circle or a diagonal drift that comes back
to where it started), so the loop has no jump.

Some styles are drawn "live" as well: every frame is redrawn with the loop time, so lights pulse, code falls, flags
wave, neon flickers and data runs along circuit traces. Generators ask for the time with anim.t(), which is None for
still pictures, and must make the same random choices on every frame (so only the moving parts change).

Videos are encoded with ffmpeg (from the imageio-ffmpeg package) as H.264 MP4, which Adobe Stock, Shutterstock and
Pond5 all accept."""
import contextvars
import math
import os
import subprocess

_T = contextvars.ContextVar("vector_studio_anim_t", default=None)

# styles that move on their own (key: style name; any category that holds it)
LIVE = {
    "flag_code": "the flag waves / code falls",
    "binary": "code falls",
    "binary_lock": "rings turn, light pulses outward",
    "cyber_globe": "stars twinkle, data runs between nodes, alerts ping",
    "key_grid": "glyphs glow in a wave",
    "neon_sign": "neon flickers and hums",
    "adult_laptop": "neon flickers",
    "hacked_chip": "data runs along the traces", "chip_secure": "data runs along the traces",
    "chip_bitcoin": "data runs along the traces", "chip_finance": "data runs along the traces",
    "chip_ai": "data runs along the traces", "holo_trading": "data runs along the traces",
    "data_city": "data runs along the traces",
}
MOTIONS = {"auto": "Auto (suits the design)", "pan": "Slow pan", "zoom": "Breathing zoom", "orbit": "Small circle",
           "drift": "Diagonal drift", "none": "No camera move (live styles only)"}
SIZES = {"hd": ("HD 1920×1080", 1920), "4k": ("4K 3840×2160", 3840)}


def t():
    """The loop time 0..1 while a video frame is drawn, else None."""
    return _T.get()


def wave(k=1, phase=0.0):
    """A value that goes round k times per loop: sin(2*pi*(k*t + phase)); 0 for still pictures."""
    v = _T.get()
    return 0.0 if v is None else math.sin(math.tau * (k * v + phase))


def frac(k=1, offset=0.0):
    """Position 0..1 along something that repeats k times per loop (a pulse travelling along a line)."""
    v = _T.get()
    return None if v is None else (k * v + offset) % 1.0


def is_live(style):
    return style in LIVE


def draw(mod, style, seed, W, H, mood, season, params, tt):
    """The design at loop time tt (None = the still picture)."""
    from . import batch
    tok = _T.set(tt)
    try:
        return batch.make_one(mod, style, seed, W, H, mood, season, params)
    finally:
        _T.reset(tok)


# ------------------------------------------------------------------------------------------------ camera
def _camera(motion, tt, amp):
    """(dx, dy, zoom) for the crop at loop time tt; amp = how far the crop may move, as a fraction of the frame."""
    a = math.tau * tt
    if motion == "pan":
        return amp * math.sin(a), 0.0, 1.0
    if motion == "zoom":
        return 0.0, 0.0, 1.0 + amp * (1 - math.cos(a))           # in and back out
    if motion == "orbit":
        return amp * math.cos(a), amp * 0.6 * math.sin(a), 1.0
    if motion == "drift":
        return amp * math.sin(a), amp * 0.55 * math.sin(a), 1.0
    return 0.0, 0.0, 1.0


def pick_motion(style, rng):
    if style in ("neon_sign", "adult_laptop", "key_grid"):
        return rng.choice(["zoom", "pan", "none"])
    if style in LIVE:
        return rng.choice(["none", "zoom", "pan"])
    return rng.choice(["pan", "zoom", "orbit", "drift"])


def _crop(img, out_w, out_h, dx, dy, zoom, margin):
    """A moved, zoomed crop of img (which is `margin` times larger than the output) scaled to out_w x out_h."""
    from PIL import Image
    W, H = img.size
    cw, ch = W / margin / zoom, H / margin / zoom
    cx = W / 2 + dx * W / margin * 0.5
    cy = H / 2 + dy * H / margin * 0.5
    x0, y0 = cx - cw / 2, cy - ch / 2
    sx, sy = cw / out_w, ch / out_h
    return img.transform((out_w, out_h), Image.AFFINE, (sx, 0, x0, 0, sy, y0), resample=Image.BICUBIC)


# ------------------------------------------------------------------------------------------------ frames in workers
SS = 2              # supersampling of live frames
_BASE = {}          # per worker: (job key) -> (number of still layers, supersampled picture of them)


def _layer_sig(shapes):
    return hash(tuple((tuple(tuple(c) for c in sh.path.cmds), sh.fill, sh.stroke, round(sh.width, 4)) for sh in shapes))


def _still_prefix(a, b):
    """How many bottom layers are the same in two frames (those are drawn once and reused)."""
    k = 0
    for (na, sa), (nb, sb) in zip(a.layers, b.layers):
        if na != nb or len(sa) != len(sb) or _layer_sig(sa) != _layer_sig(sb):
            break
        k += 1
    return k


def _frame_job(args):
    """Worker: draw one live frame and return its RGB bytes."""
    category, style, seed, W, H, mood, season, params, tt, rw, out_w, out_h, motion, amp, margin, nstill = args
    from . import batch
    from .core import Doc
    from .export import render
    mod = batch.CATEGORIES[category][1]
    doc, info, meta = draw(mod, style, seed, W, H, mood, season, params, tt)
    if nstill:
        key = (category, style, seed, W, H, mood, season, repr(sorted((params or {}).items())), rw, nstill)
        if key not in _BASE:
            _BASE.clear()
            still = Doc(doc.width, doc.height, doc.background)
            still.layers = doc.layers[:nstill]
            _BASE[key] = render(still, rw, supersample=SS, keep_ss=True)
        moving = Doc(doc.width, doc.height, doc.background)
        moving.layers = doc.layers[nstill:]
        img = render(moving, rw, supersample=SS, base=_BASE[key])
    else:
        img = render(doc, rw, supersample=SS)
    dx, dy, z = _camera(motion, tt, amp)
    return _crop(img, out_w, out_h, dx, dy, z, margin).tobytes()


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        from shutil import which
        exe = which("ffmpeg")
        if exe:
            return exe
        raise RuntimeError("ffmpeg isn't available (the imageio-ffmpeg package is missing)")


def make_video(category, style, seed, W, H, mood, season, params, path, seconds=10, fps=30, size="hd", motion="auto",
               progress=None, stop=None, workers=None):
    """Write a seamless loop MP4 of one design. Returns the path."""
    import random
    from PIL import Image
    from . import batch
    from .export import render
    out_w = SIZES.get(size, SIZES["hd"])[1]
    out_h = int(round(out_w * H / W / 2)) * 2                   # even height, same shape as the design
    out_w -= out_w % 2
    if motion == "auto":
        motion = pick_motion(style, random.Random(seed ^ 0xA11))
    live = is_live(style)
    if motion == "none" and not live:
        motion = "pan"
    amp = {"pan": 0.06, "zoom": 0.05, "orbit": 0.04, "drift": 0.05}.get(motion, 0.0)
    margin = 1.0 + (2.2 * amp if motion != "none" else 0.0)
    rw = int(round(out_w * margin))
    n = max(2, int(round(seconds * fps)))
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{out_w}x{out_h}",
           "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", path]
    flags = 0x08000000 if os.name == "nt" else 0                 # no console window on Windows
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
    try:
        if not live:                                             # draw once, then only move the camera
            mod = batch.CATEGORIES[category][1]
            doc, info, meta = batch.make_one(mod, style, seed, W, H, mood, season, params)
            big = render(doc, rw, supersample=3)
            for i in range(n):
                if stop and stop():
                    break
                dx, dy, z = _camera(motion, i / n, amp)
                proc.stdin.write(_crop(big, out_w, out_h, dx, dy, z, margin).tobytes())
                if progress and i % 10 == 0:
                    progress(None, done=i, total=n)
        else:
            mod = batch.CATEGORIES[category][1]
            nstill = _still_prefix(draw(mod, style, seed, W, H, mood, season, params, 0.0)[0],
                                   draw(mod, style, seed, W, H, mood, season, params, 0.37)[0])
            jobs = [(category, style, seed, W, H, mood, season, params, i / n, rw, out_w, out_h, motion, amp, margin, nstill)
                    for i in range(n)]
            pool = None
            try:
                from . import prefetch
                pool = prefetch.pool()
            except Exception:
                pool = None
            if pool is not None:
                pending = {}
                nxt = 0
                ahead = 8
                for i in range(n):
                    while nxt < n and nxt < i + ahead:
                        pending[nxt] = pool.submit(_frame_job, jobs[nxt])
                        nxt += 1
                    if stop and stop():
                        for f in pending.values():
                            f.cancel()
                        break
                    proc.stdin.write(pending.pop(i).result())
                    if progress and i % 5 == 0:
                        progress(None, done=i, total=n)
            else:
                for i in range(n):
                    if stop and stop():
                        break
                    proc.stdin.write(_frame_job(jobs[i]))
                    if progress and i % 5 == 0:
                        progress(None, done=i, total=n)
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed: " + err[-400:])
    except BaseException:
        try:
            proc.kill()
        except Exception:
            pass
        raise
    return path, motion


def video_meta(meta, seconds, size, live_desc=None):
    """Stock-site title and keywords for a loop video made from a design's metadata."""
    base = (meta.get("title") or "Abstract Background").split(",")[0].strip()
    base = base.replace(" Background", "").replace(" Vector Illustration", "").strip()
    title = f"{base}, Seamless Loop Animation Background"
    kw = ["seamless loop", "loop", "animation", "motion graphics", "animated background", "looping",
          "4k" if size == "4k" else "hd", "background", "motion"]
    if live_desc:
        kw += ["glowing", "moving lights"]
    for k in meta.get("keywords", []):
        if k not in kw and k not in ("vector", "illustration", "flat", "eps", "vector illustration", "clip art", "clipart"):
            kw.append(k)
    return title[:200], kw[:49]
