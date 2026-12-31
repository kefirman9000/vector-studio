"""Real datamoshing, for videos only: nothing is imitated here, a video codec does it.

A moving picture is packed as MPEG-4: one whole picture first, then only what moves (motion frames). The whole picture is thrown away and a
part of the logo is put in its place, so the decoder drags that part along with motion that isn't its own. Whatever is put in is changed in the
same way: the decoder does a sum, x -> T(x) + R, where T moves things about and R is what the motion frames paint by themselves. So a grey page and
a map of the part go through the same broken file, and with them T is found without R: only the part's own colours are dragged, and it is known where
to. Below it lies the design as it is without that part, drawn anew for every frame (params.fx_bare): nothing is made up there.
"""
import io
import math
import os
import random
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

PARTS = {"none": "Off", "logo": "On the logo", "balls": "On the balls or liquid", "turn": "Logo and balls in turn"}
WAYS = {"auto": "Random", "fall": "Falls down", "side": "Pulled sideways", "swirl": "Swirls", "burst": "Bursts outward", "shake": "Shaken to pieces"}
SHOW = {"behind": "Only what is behind it", "bleed": "Colors of the motion bleed in"}
HITS = {"auto": "Random", "1": "1", "2": "2", "3": "3", "4": "4"}
SOFT = 0.5
FPS = 30                                                                      # of the broken video
VOP = b"\x00\x00\x01\xb6"


def split(params, home, style, seed):
    """(the settings without it, "part~way~hits~show~hard" or None)."""
    from . import metal, press, sway
    get = (lambda k, z: params.get(k, z)) if isinstance(params, dict) else (lambda k, z: getattr(params, k, z))
    part = get("fx_codec", "none")
    if part in ("none", "", None):
        return params, None
    out = press._with(params, {"fx_codec": "none"})
    if home != "vsg.metal" or style not in metal.STYLES or part not in PARTS or sway.jewels(style, params) or _cv() is None:
        return out, None
    return out, f"{part}~{get('fx_codec_way', 'auto')}~{get('fx_codec_hits', 'auto')}~{get('fx_codec_show', 'behind')}~{float(get('fx_codec_hard', 1.0)):.2f}"


def beside(part, plain, rides):
    """What lies on the design without that part: the balls round a logo fly on when it is gone."""
    rest = [q for q in (plain or "").split("+") if q and not q.startswith("ride:")]
    return "+".join(([rides + "~bare"] if rides and part == "logo" else []) + rest) or None


def settle(spec, rides, *design):
    """A design without balls or liquid is torn at its letters. design: category, style, seed, W, H, mood, season, params."""
    from . import anim, batch, press
    from .export import render
    part = spec.split("~")[0]
    if part == "logo" or rides or design[1] in press.BALLED:
        return spec
    if design[1] in ("grind_lofi", "grind_fractal"):                          # (some of these have them)
        anim._load_cv()
        see = lambda p: np.asarray(render(anim.draw(batch.CATEGORIES[design[0]][1], *design[1:7], p, 0.3, None, 7)[0], 320).convert("RGB")).astype(np.int16)
        if (np.abs(see(design[7]) - see(bare(design[7], "balls"))).max(2) > 24).mean() > 0.004:
            return spec
    return "logo" + spec[len(part):]


def _cv():
    from . import anim
    return anim.opencv()


def bare(params, part):
    """The settings for the design without that part."""
    from . import press
    return press._with(params, {"fx_bare": part})


def hits(spec, seed, secs):
    """[(from, to, part, way, number)], 0..1 of the video. It is whole at its beginning and at its end, so it still loops."""
    part, way, many, _show, _hard = spec.split("~")
    g = random.Random(f"codec{seed}")
    n = max(1, round(secs / 3.6)) if many == "auto" else int(many)
    long = min(2.7 / secs, 0.74 / n)
    ways = [k for k in WAYS if k != "auto"]
    g.shuffle(ways)
    return [((i + 0.16) / n, (i + 0.16) / n + long, ("logo", "balls")[i % 2] if part == "turn" else part, ways[i % len(ways)] if way == "auto" else way, i) for i in range(n)]


# ---------------------------------------------------------------- the broken video
def _run(cmd, data):
    flags = 0x08000000 if os.name == "nt" else 0
    q = subprocess.run(cmd, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
    return q.stdout


def _pack(frames):
    """(what comes before the first picture, [the pictures as MPEG-4])."""
    from .anim import ffmpeg_exe
    h, w = frames[0].shape[:2]
    b = _run([ffmpeg_exe(), "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "mpeg4", "-q:v", "3",
              "-g", "600", "-bf", "0", "-sc_threshold", "1000000000", "-flags", "+mv4", "-pix_fmt", "yuv420p", "-f", "m4v", "-"], b"".join(np.ascontiguousarray(f).tobytes() for f in frames))
    at = [m.start() for m in re.finditer(re.escape(VOP), b)] + [len(b)]
    if len(at) < 2:
        raise RuntimeError("the MPEG-4 encoder gave nothing")
    return b[:at[0]], [b[x:y] for x, y in zip(at, at[1:])]


def _unpack(b, w, h, ch=3):
    from .anim import ffmpeg_exe
    raw = _run([ffmpeg_exe(), "-loglevel", "quiet", "-f", "m4v", "-i", "-", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24" if ch == 3 else "gray", "-"], b)
    n = len(raw) // (w * h * ch)
    return np.frombuffer(raw, np.uint8, n * w * h * ch).reshape(n, h, w, ch)


def _motion(w, h, way, seed, n, hard, look):
    """The other video: something with a grain to hold on to, moving. look: a picture to take its colours from."""
    cv = _cv()
    g = np.random.default_rng(random.Random(f"codec motion{seed}").getrandbits(32))
    P = np.zeros((h, w, 3), np.float32)
    for size, k in ((60, 1.0), (22, 0.8), (8, 0.5)):
        q = g.uniform(-1, 1, (h // size + 2, w // size + 2, 3)).astype(np.float32)
        P += k * cv.resize(0.3 * q + 0.7 * q[..., :1], (w, h), interpolation=cv.INTER_CUBIC)      # (more light and dark than colours: those are the picture's)
    P = np.clip(look.astype(np.float32) * 0.7 + 40 + P * 46, 0, 255)
    P = (128 + (P - 128) * SOFT).astype(np.uint8)                             # (not too strong, or the sums run over the ends of what a picture can hold)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v, s = (x - w / 2) / h, (y - h / 2) / h, g.choice([-1, 1])
    p = g.uniform(0, math.tau, 6)
    lump = np.sin(9 * u + p[0]) * np.sin(7 * v + p[1]) + 0.6 * np.sin(17 * v + p[2] + 5 * u)
    out = []
    for i in range(n):
        t = i / FPS * hard
        e = t * (0.35 + 0.5 * min(1.0, t))
        if way == "fall":
            dx, dy = 0.03 * lump * t, e * (0.34 + 0.22 * np.sin(6 * u + p[3]))
        elif way == "side":
            dx, dy = s * e * (0.40 + 0.34 * np.sin(11 * v + p[3])), 0.03 * lump * t
        elif way == "swirl":
            a = s * e * 1.1 * np.exp(-(u * u + v * v) * 0.9)
            dx, dy = u - u * np.cos(a) - v * np.sin(a) + 0.03 * lump * t, v + u * np.sin(a) - v * np.cos(a)      # (where it comes from: turned back)
        elif way == "burst":
            dx, dy = u * (1 - math.exp(-0.75 * e)) * 1.5 + 0.03 * lump * t, v * (1 - math.exp(-0.75 * e)) * 1.5
        else:
            dx, dy = 0.060 * math.sin(11 * t + p[3]) * lump + 0.05 * math.sin(7 * t), 0.060 * np.sin(13 * t + p[4] + 4 * u) + 0.12 * e * lump
        out.append(cv.remap(P, (x - dx * h).astype(np.float32), (y - dy * h).astype(np.float32), cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT))
    return out


class Hit:
    """One time that the part is torn: worked out once, then laid on the design without it."""

    def __init__(o, whole, without, part, way, seed, n, hard, show, side=720):
        """whole, without: the design with and without the part as it breaks. n: for how many frames of the broken video."""
        cv = _cv()
        H, W = whole.shape[:2]
        k = side / min(W, H)
        w, h = max(64, round(W * k / 16) * 16), max(64, round(H * k / 16) * 16)
        key, back = (cv.resize(q, (w, h), interpolation=cv.INTER_AREA if k < 1 else cv.INTER_LINEAR) for q in (whole, without))
        d = np.abs(key.astype(np.int16) - back).max(2).astype(np.float32)     # what is not the same with it is the part, with its shadow and all
        m = np.clip((d - 12) / 20, 0, 1)
        m = cv.morphologyEx(cv.morphologyEx(m, cv.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv.MORPH_OPEN, np.ones((2, 2), np.uint8))
        if part == "logo":                                                    # (bits of it that are only seen in the balls just go)
            _n, no, stats, _c = cv.connectedComponentsWithStats((cv.dilate(m, np.ones((5, 5), np.uint8)) > 0.3).astype(np.uint8))
            size = stats[:, cv.CC_STAT_AREA] * (np.arange(len(stats)) > 0)
            m = m * (size >= 0.012 * size.max())[no]
        o.frames = []
        if m.mean() < 0.002:
            return
        head, V = _pack(_motion(w, h, way, seed, n + 4, hard, key[:, ::-1]))
        P = [v for v in V if v[4] >> 6 == 1][2:]                              # only the motion: the whole pictures are thrown away
        P = P[:7] + [P[7]] * round(9 * hard) + P[8:]                          # and one of them is played again and again
        P = P[:n]

        def broken(job):
            pic, ch = job
            return _unpack(b"".join([head, _pack([pic])[1][0], *P]), w, h, ch)[1:]
        grey = lambda a: np.repeat(np.clip(a + 0.5, 0, 255).astype(np.uint8)[..., None], 3, 2)
        flat = np.full((h, w), 80.0)
        with ThreadPoolExecutor(3) as ex:
            low, flow, high, where, E = ex.map(broken, [(grey(flat), 3), (grey(flat), 1), (grey(flat + 96), 1), (grey(80 + 96 * m), 1),
                                                        (np.clip(128 + (key - 128.0) * m[..., None] + 0.5, 0, 255).astype(np.uint8), 3)])
        near = cv.dilate(m, np.ones((5, 5), np.uint8)) > 0.5
        for e, l, f, q, r in zip(E, low, flow, high, where):
            e, l, f, q, r = (z.astype(np.float32) for z in (e, l, f, q, r))
            Z = np.clip((q - f) / 96, 0, 1)            # how much of the first picture is left at each place
            M = np.clip((r - f) / 96, 0, 1)            # how much of the part
            lost = np.maximum(l.min(2, keepdims=True) < 2, q > 253).astype(np.float32)
            if lost.any():                                                    # past black or white: nothing can be told there, so it is torn away
                M = M * (1 - cv.blur(cv.dilate(lost, np.ones((3, 3), np.uint8)), (3, 3))[..., None])
            M = np.where(M < 0.06, 0, M)
            R = l - 80 * Z                                                    # what the motion frames painted themselves
            C = np.clip(e - l + 80 * Z - 128 * Z + 128 * M, 0, 255 * M)       # the part, already times its cover
            if show == "bleed":
                new = ((Z[..., 0] < 0.35) & near)[..., None]
                C, M = np.where(new, np.clip(128 + (R - 128) / SOFT, 0, 255), np.clip(C + (R - R.mean()) * 0.5 / SOFT * M, 0, 255 * M)), np.where(new, 1.0, M)
            o.frames.append((C.astype(np.uint8), (M[..., 0] * 255).astype(np.uint8)))

    def on(o, page, i):
        """The torn part at frame i of the broken video, on a picture of the design without it."""
        cv = _cv()
        C, M = o.frames[min(i, len(o.frames) - 1)]
        h, w = page.shape[:2]
        C, M = (cv.resize(q, (w, h), interpolation=cv.INTER_CUBIC if w > q.shape[1] else cv.INTER_AREA).astype(np.float32) for q in (C, M))
        return np.clip(page * (1 - M[..., None] / 255) + C + 0.5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- in a video that is being written
class Keep:
    """Stands in for the encoder and keeps some of the frames, nearly without loss."""

    def __init__(o, only, w, h):
        o.only, o.size, o.i, o.at, o.f = only, (h, w, 3), 0, {}, tempfile.TemporaryFile()
        o.stdin = o.stderr = o

    def write(o, b):
        if b is not None and o.i in o.only:
            c = _cv().imencode(".jpg", np.frombuffer(b, np.uint8).reshape(o.size)[..., ::-1], [1, 97, 7, 0x111111])[1].tobytes()      # (1: quality; 7: colours at full size)
            o.at[o.i] = o.f.tell(), len(c)
            o.f.write(c)
        o.i += 1

    def frame(o, i):
        if i not in o.at:
            return None
        o.f.seek(o.at[i][0])
        c = _cv().imdecode(np.frombuffer(o.f.read(o.at[i][1]), np.uint8), 1)[..., ::-1]
        o.f.seek(0, io.SEEK_END)
        return c

    def read(o):
        return b""

    close = kill = lambda o: None
    wait = lambda o: 0


class Break:
    """Stands between the frames of a video and its encoder: where the part breaks, its frames are changed. kept: {part: Keep}."""

    def __init__(o, proc, spec, seed, n, secs, w, h, kept):
        o.proc, o.i, o.size, o.kept, o.now = proc, 0, (h, w, 3), kept, None
        _p, _w, _n, o.show, hard = spec.split("~")
        o.hard, o.seed, o.fps = float(hard), seed, n / secs
        o.hits = frames_of(spec, seed, n, secs)
        o.stdin, o.stderr = o, proc.stderr

    def write(o, b):
        i, o.i = o.i, o.i + 1
        for a, z, part, way, no in o.hits:
            if a <= i < z:
                page = o.kept[part].frame(i)
                if page is None:
                    break
                if not o.now or o.now[0] != no:
                    o.now = no, i, Hit(np.frombuffer(b, np.uint8).reshape(o.size), page, part, way, f"{o.seed}.{no}", math.ceil((z - i) / o.fps * FPS), o.hard, o.show)
                if o.now[2].frames:
                    b = o.now[2].on(page, int((i - o.now[1]) / o.fps * FPS)).tobytes()
                break
        o.proc.stdin.write(b)

    def close(o):
        o.proc.stdin.close()

    def wait(o):
        return o.proc.wait()

    def kill(o):
        o.proc.kill()


def frames_of(spec, seed, n, secs):
    return [(math.ceil(a * n), math.ceil(z * n), part, way, no) for a, z, part, way, no in hits(spec, seed, secs)]


# ---------------------------------------------------------------- in the small moving preview
_HITS = {}


def preview(args, hurt):
    """One frame of the preview (anim.preview_frame)."""
    from PIL import Image

    from . import anim
    spec, plain, rides = hurt
    t, secs = args[8], anim.PREVIEW_SECS
    for a, z, part, way, no in hits(spec, args[2], secs):
        if a <= t < z:
            without = lambda q: np.asarray(anim.preview_frame((*args[:7], bare(args[7], part), q, args[9], beside(part, plain if part == "logo" else args[10], rides), *args[11:12])).convert("RGB"))
            key = repr((args[:8], args[9:12], spec, no))
            if key not in _HITS:
                if len(_HITS) > 3:
                    _HITS.clear()
                whole = np.asarray(anim.preview_frame((*args[:8], a, *args[9:12])).convert("RGB"))
                _HITS[key] = Hit(whole, without(a), part, way, f"{args[2]}.{no}", math.ceil((z - a) * secs * FPS), float(spec.split("~")[4]), spec.split("~")[3], 400)
            if _HITS[key].frames:
                return Image.fromarray(_HITS[key].on(without(t), int((t - a) * secs * FPS)))
            break
    return anim.preview_frame(args[:12])
