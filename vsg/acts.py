"""Quiet scenes for the figures of vsg/geoart80.py: someone who looks at a hand, up into the sky, holds the heart, kneels, sits.
Hands and feet are led along a few places in time and the limbs follow. Same 20 joints as in vsg/moves.py."""
import math

import numpy as np

V = lambda x, y, z: np.array([x, y, z], float)
ARM, FORE, THIGH, SHIN = 0.150, 0.138, 0.236, 0.222

# name: (what it is called, turn of the view, which joint goes first: 7 left hand, 11 right hand, 2 neck, None = by the wind)
ACTS = {"hand": ("Person Looking At Their Hand", 74, 11), "sky": ("Person Looking Up At The Sky", 58, None), "offer": ("Person Reaching Out", 76, 7), "heart": ("Person Holding Their Heart", 28, 2),
        "kneel": ("Kneeling Person", 58, 7), "sit": ("Person Hugging Their Knees", 62, 3), "fall": ("Falling Person", 78, None), "wait": ("Lonely Standing Person", 24, None), "touch": ("Person Reaching For The Light", 72, 11)}


def _ease(w, a, b):
    f = min(1.0, max(0.0, (w - a) / (b - a)))
    return f * f * f * (f * (6 * f - 15) + 10)


def _bend(a, t, l1, l2, pole):
    """The joint between a and t for two bones, bent towards pole; and the end, not farther than they reach."""
    d = t - a
    L = max(1e-6, float(np.linalg.norm(d)))
    n = d / L
    L = min(L, (l1 + l2) * 0.998)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    p = pole - n * float(pole @ n)
    return a + n * x + p / (np.linalg.norm(p) + 1e-9) * h, a + n * L


def act(name, w):
    """The joints (x to the right, y down, z to the front) w seconds after the wind begins."""
    mix = lambda a, b, f: a + (b - a) * f
    air = 0.0035 * math.sin(w * 1.7)                                          # it breathes
    hip, lean, bow, tilt = V(0, -0.484, 0), 0.02, 0.10, 0.0                   # lean, bow: how far body and head bend to the front
    feet = [V(0.052, -0.018, 0.0), V(-0.052, -0.018, 0.0)]                    # left (on the right as we see it), right
    toes = [V(0.022, 0.012, 0.066), V(-0.022, 0.012, 0.066)]
    rest = [V(0.112, -0.462, 0.022), V(-0.112, -0.462, 0.022)]                # hands hanging
    hands, palm = [q.copy() for q in rest], [V(0, 1, 0.25), V(0, 1, 0.25)]
    elbows = [V(0.5, 0.2, -1), V(-0.5, 0.2, -1)]
    knees = [V(0.10, 0, 1), V(-0.10, 0, 1)]
    if name == "hand":                                                        # the hand comes up before the chest, open; the head sinks first, meets it and goes with it
        f = _ease(w, -3.3, -1.4)
        g = _ease(w, -3.5, -2.1)
        k = _ease(w, -1.9, -0.3)
        hands[1] = mix(rest[1], V(-0.030, -0.636, 0.242), f) + V(0, 0.010 * math.sin(math.pi * f), 0.035 * math.sin(math.pi * f)) + V(0.002 * math.sin(w * 2.3), 0.003 * math.sin(w * 1.7), 0) * f
        palm[1] = mix(mix(palm[1], V(0.30, 0.10, 1), f), V(0.20, -0.42, 1), k)          # and turns up a little
        elbows[1] = mix(elbows[1], V(-0.42, 0.75, -0.75), f)
        bow = mix(0.12, 1.42, g) - 0.12 * k + 0.02 * math.sin(w * 1.3)
        tilt = mix(0.0, -0.10, k)
        lean = mix(0.02, 0.085, g)
        feet[0] = V(0.055, -0.018, 0.035)
    elif name == "touch":
        f = _ease(w, -2.6, -0.4)
        hands[1] = mix(rest[1], V(-0.050, -0.985, 0.170), f) + V(0, 0, 0.10 * math.sin(math.pi * f))
        palm[1] = mix(palm[1], V(0.0, -1, 0.35), f)
        bow, lean = mix(0.15, -0.55, _ease(w, -2.9, -0.8)), mix(0.03, -0.05, f)
        feet[1] = V(-0.050, -0.018, 0.060)
    elif name == "offer":
        f = _ease(w, -2.4, -0.5)
        hands[0] = mix(rest[0], V(0.050, -0.755, 0.330), f) + V(0, 0, 0.03 * math.sin(math.pi * f))
        palm[0] = mix(palm[0], V(0, -0.10, 1), f)
        lean, bow = mix(0.02, 0.13, f), mix(0.12, 0.05, f)
        feet = [V(0.050, -0.018, mix(0.0, 0.110, _ease(w, -2.2, -1.0))), V(-0.050, -0.018, -0.050)]
        hip = V(0, -0.474, mix(0.0, 0.040, f))
    elif name == "heart":
        for i, (t, x) in enumerate(((-2.7, 0.012), (-2.2, -0.020))):
            f = _ease(w, t, t + 1.7)
            hands[i] = mix(rest[i], V(x + (0.030 if i == 0 else -0.028), -0.672 - 0.020 * i, 0.098), f) + V(0, 0, 0.06 * math.sin(math.pi * f))
            palm[i] = mix(palm[i], V(-1 if i == 0 else 1, -0.35, 0.05), f)
            elbows[i] = V(1.0 if i == 0 else -1.0, 0.7, 0.0)
        bow, lean, tilt = mix(0.12, 0.60, _ease(w, -2.0, -0.4)), mix(0.02, 0.08, _ease(w, -2.0, -0.4)), 0.10
    elif name == "sky":
        f = _ease(w, -2.8, -0.2)
        for i, sg in enumerate((1, -1)):
            hands[i] = mix(rest[i], V(sg * 0.265, -0.590, 0.050), f)
            palm[i] = mix(palm[i], V(sg * 0.8, 0.25, 0.8), f)
        bow, lean = mix(0.20, -0.72, _ease(w, -3.0, -0.9)), mix(0.03, -0.09, f)
    elif name == "wait":
        bow, lean = mix(0.42, 0.52, _ease(w, -3, -1)), 0.05
        tilt = 0.12
        hands = [V(0.104, -0.462, 0.040), V(-0.104, -0.462, 0.040)]
        feet[1] = V(-0.058, -0.018, 0.030)
    elif name == "kneel":
        hip, lean = V(0, -0.245, -0.050), 0.08
        feet = [V(0.055, -0.030, -0.235), V(-0.055, -0.030, -0.235)]
        toes = [V(0, 0.018, -0.050), V(0, 0.018, -0.050)]
        knees = [V(0.15, 0.6, 1), V(-0.15, 0.6, 1)]
        f = _ease(w, -2.8, -1.0)
        for i, sg in enumerate((1, -1)):
            hands[i] = mix(V(sg * 0.085, -0.260, 0.130), V(sg * 0.030, -0.425, 0.200), f)
            palm[i] = mix(V(0, 0.5, 1), V(-sg * 0.35, -0.10, 1), f)
            elbows[i] = V(sg * 1.0, 0.6, -0.4)
        bow = mix(0.35, 0.66, f)
    elif name == "sit":
        f = _ease(w, -2.2, -0.2)
        hip, lean = V(0, -0.075, -0.110), mix(0.42, 0.24, f)
        feet = [V(0.045, -0.022, 0.120), V(-0.045, -0.022, 0.120)]
        knees = [V(0.10, -1, 0.4), V(-0.10, -1, 0.4)]
        for i, sg in enumerate((1, -1)):
            hands[i], palm[i] = V(sg * 0.030, -0.160 - 0.012 * i, 0.175), V(-sg * 1.0, 0.05, 0.10)
            elbows[i] = V(sg * 1.0, 0.5, 0.0)
        bow = mix(0.70, -0.35, f)                                             # it lifts its head
    elif name == "fall":
        f = _ease(w, -2.6, 2.6)
        a = mix(0.05, 1.05, f)
        hip = V(0, -0.482 * math.cos(a * 0.62) - 0.05 * f, -0.30 * f)
        lean = -a * 1.05
        feet = [V(0.055, -0.030 - 0.10 * f, 0.10 * f), V(-0.055, -0.030 - 0.02 * f, 0.04 * f)]
        toes = [mix(toes[i], V(0, -0.055, 0.045), f) for i in range(2)]
        for i, sg in enumerate((1, -1)):
            hands[i] = mix(rest[i], hip + V(sg * 0.140, -0.300, 0.240), f)
            palm[i] = mix(palm[i], V(sg * 0.2, -0.7, 0.8), f)
        bow = mix(0.1, -0.35, f)
    hip = hip + V(0, air * 0.4, 0)
    up = V(0, -math.cos(lean), math.sin(lean))
    if name in ("wait", "heart", "kneel", "sit", "hand"):                     # a round back
        up2 = V(0, -math.cos(lean + 0.16), math.sin(lean + 0.16))
    else:
        up2 = up
    spine = hip + up * 0.150
    neck = spine + up2 * (0.152 - air)
    b = lean + bow
    head = V(math.sin(tilt) * math.cos(b), -math.cos(b) * math.cos(tilt), math.sin(b))
    top = neck + head * 0.17
    J = [hip, spine, neck, top]
    for i, sg in enumerate((1, -1)):
        a = neck - up2 * 0.030 + V(sg * 0.088, 0, 0)
        e, q = _bend(a, hands[i], ARM, FORE, elbows[i])
        J += [a, e, q, q + palm[i] / np.linalg.norm(palm[i]) * 0.055]
    for i, sg in enumerate((1, -1)):
        a = hip + V(sg * 0.050, 0.012, 0)
        k, q = _bend(a, feet[i], THIGH, SHIN, knees[i])
        J += [a, k, q, q + toes[i]]
    return np.array(J)
