"""Cute flat animal faces (original, simple shapes) as motifs, in the seasons.paint role format."""
import math

from .core import Path, polygon, circle, ellipse


def _eyes(y=-0.02, dx=0.12, r=0.045):
    return [("dark", circle(-dx, y, r)), ("dark", circle(dx, y, r)), ("light", circle(-dx + r * 0.35, y - r * 0.35, r * 0.35)),
            ("light", circle(dx + r * 0.35, y - r * 0.35, r * 0.35))]


def _cheeks(y=0.1, dx=0.22):
    return [("accent", ellipse(-dx, y, 0.06, 0.035)), ("accent", ellipse(dx, y, 0.06, 0.035))]


def cat(rot=0):
    ears = [("fill", polygon([(-0.36, -0.05), (-0.3, -0.48), (-0.08, -0.3)])), ("fill", polygon([(0.36, -0.05), (0.3, -0.48), (0.08, -0.3)]))]
    inner = [("accent", polygon([(-0.3, -0.12), (-0.27, -0.38), (-0.14, -0.27)])), ("accent", polygon([(0.3, -0.12), (0.27, -0.38), (0.14, -0.27)]))]
    nose = [("dark", polygon([(-0.04, 0.06), (0.04, 0.06), (0, 0.11)]))]
    whisk = [("inkline", polygon([(-0.18, 0.1), (-0.42, 0.06)], closed=False)), ("inkline", polygon([(0.18, 0.1), (0.42, 0.06)], closed=False))]
    return ears + inner + [("fill", ellipse(0, 0.06, 0.38, 0.32))] + _eyes() + nose + whisk + _cheeks(), "cats"


def bear(rot=0):
    return ([("fill", circle(-0.28, -0.26, 0.13)), ("fill", circle(0.28, -0.26, 0.13)), ("accent", circle(-0.28, -0.26, 0.07)),
             ("accent", circle(0.28, -0.26, 0.07)), ("fill", circle(0, 0.04, 0.36)), ("light", ellipse(0, 0.14, 0.15, 0.11))]
            + _eyes(-0.03) + [("dark", ellipse(0, 0.09, 0.05, 0.035))] + _cheeks(0.12, 0.24)), "bears"


def panda(rot=0):
    return ([("dark", circle(-0.28, -0.26, 0.13)), ("dark", circle(0.28, -0.26, 0.13)), ("light", circle(0, 0.04, 0.36)),
             ("dark", ellipse(-0.13, -0.01, 0.09, 0.11, 0.5)), ("dark", ellipse(0.13, -0.01, 0.09, 0.11, -0.5)),
             ("light", circle(-0.12, -0.02, 0.025)), ("light", circle(0.12, -0.02, 0.025)), ("dark", ellipse(0, 0.11, 0.05, 0.035))]
            + _cheeks(0.14, 0.24)), "pandas"


def bunny(rot=0):
    return ([("fill", ellipse(-0.13, -0.3, 0.08, 0.24, -0.1)), ("fill", ellipse(0.13, -0.3, 0.08, 0.24, 0.1)),
             ("accent", ellipse(-0.13, -0.3, 0.035, 0.16, -0.1)), ("accent", ellipse(0.13, -0.3, 0.035, 0.16, 0.1)),
             ("fill", ellipse(0, 0.12, 0.32, 0.27))] + _eyes(0.08, 0.11) +
            [("accent", ellipse(0, 0.17, 0.035, 0.025))] + _cheeks(0.2, 0.2)), "bunnies"


def fox(rot=0):
    from .core import smooth_closed
    ears = [("fill", polygon([(-0.4, -0.12), (-0.33, -0.5), (-0.1, -0.24)])), ("fill", polygon([(0.4, -0.12), (0.33, -0.5), (0.1, -0.24)])),
            ("dark", polygon([(-0.35, -0.24), (-0.32, -0.42), (-0.2, -0.28)])), ("dark", polygon([(0.35, -0.24), (0.32, -0.42), (0.2, -0.28)]))]
    head = smooth_closed([(-0.42, -0.14), (0, -0.26), (0.42, -0.14), (0.3, 0.12), (0, 0.36), (-0.3, 0.12)], tension=0.7)
    muzzle = smooth_closed([(-0.24, 0.06), (0, 0.0), (0.24, 0.06), (0, 0.36)], tension=0.6)
    return ears + [("fill", head), ("light", muzzle)] + _eyes(-0.04, 0.14, 0.04) + [("dark", ellipse(0, 0.3, 0.05, 0.035))], "foxes"


def owl(rot=0):
    body = Path().M(-0.32, 0.4).C(-0.4, 0.1, -0.38, -0.3, -0.3, -0.45).L(-0.12, -0.3).L(0.12, -0.3).L(0.3, -0.45)
    body.C(0.38, -0.3, 0.4, 0.1, 0.32, 0.4).Z()
    return ([("fill", body), ("light", circle(-0.13, -0.08, 0.13)), ("light", circle(0.13, -0.08, 0.13)),
             ("dark", circle(-0.13, -0.08, 0.06)), ("dark", circle(0.13, -0.08, 0.06)), ("accent", polygon([(-0.05, 0.04), (0.05, 0.04), (0, 0.13)])),
             ("accent", ellipse(0, 0.27, 0.16, 0.1))]), "owls"


def chick(rot=0):
    return ([("accent", circle(0, 0.05, 0.36)), ("accent", Path().M(-0.04, -0.3).C(-0.1, -0.45, 0.05, -0.48, 0.02, -0.32).Z())]
            + _eyes(0.0, 0.12) + [("fill", polygon([(-0.07, 0.08), (0.07, 0.08), (0, 0.17)]))] + _cheeks(0.12, 0.23)), "chicks"


ANIMALS = [cat, bear, panda, bunny, fox, owl, chick]
