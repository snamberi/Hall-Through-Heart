"""The four-legged monsters, painted by the same painter as the approved
wildlife (tools/animals_own.py) from a species spec in generate_beasts'
terms, on the same nine rows (generate_beasts.ANIMS), so a dire boar and a
wild pig read as kin. What makes each one a monster is drawn over it by the
module: ice along a wolf's back, ribs through a hound's hide, the thorns a
stalker flings.

A module calls make(spec, over=None, under=None, anims=None, pose_fix=None)
and gets (ANIMS, draw). over/under are callbacks (pic, shape, p) laying
extra parts on a fresh Pic above or below the beast; shape describes where
the beast is: x0, x1 (its extent), top[x] (the y of its back per column,
or None), head (x, y of the front of the head), solid (its mask).
"""
import copy
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import animals_own as A  # noqa: E402
import generate_beasts as GB  # noqa: E402
import monster_paint as P  # noqa: E402


def species(**kw):
    return GB.beast(**kw)


def base_anims():
    return copy.deepcopy(GB.ANIMS)


def shape_of(img):
    a = np.array(img)
    solid = a[..., 3] >= 200
    cols = np.nonzero(solid.any(axis=0))[0]
    if not len(cols):
        return None
    x0, x1 = int(cols.min()), int(cols.max())
    top = {}
    for x in range(x0, x1 + 1):
        ys = np.nonzero(solid[:, x])[0]
        top[x] = int(ys.min()) if len(ys) else None
    # The head: the highest point in the front fifth.
    front = [x for x in range(x1 - max(3, (x1 - x0) // 5), x1 + 1) if top[x] is not None]
    hx = min(front, key=lambda x: (top[x], -x)) if front else x1
    return dict(x0=x0, x1=x1, top=top, head=(hx, top[hx]), solid=solid)


def make(spec, over=None, under=None, anims=None):
    anims = anims or base_anims()

    def draw(p):
        img = A.draw(spec, p)
        # The beast painter grounds feet a row lower than the monsters do.
        a = np.array(img)
        a = np.roll(a, -1, axis=0)
        img = Image.fromarray(a, "RGBA")
        if not (over or under):
            return img
        sh = shape_of(img)
        if sh is None:
            return img
        out = img
        if under:
            pic = P.Pic()
            under(pic, sh, p)
            out = Image.alpha_composite(pic.finish(), out)
        if over:
            pic = P.Pic()
            over(pic, sh, p)
            out = Image.alpha_composite(out, pic.finish())
        return out

    return anims, draw


def along_back(sh, a, b, step):
    """(x, y) points along the line of the back between fractions a and b
    of the beast's length (0 the tail end, 1 the nose)."""
    w = sh["x1"] - sh["x0"]
    out = []
    x = sh["x0"] + a * w
    while x <= sh["x0"] + b * w:
        xi = int(round(x))
        y = sh["top"].get(xi)
        if y is not None:
            out.append((xi, y))
        x += step
    return out


def spike(pic, x, y, h, mat, lean=-0.8, w=1.6, sink=1.5):
    """A spine or crystal standing up off the back, leaning back a little."""
    pic.poly([(x - w, y + sink), (x + lean * h * 0.35, y - h), (x + w, y + sink)], mat, bias=0.2)


def on_body(sh, x, y):
    xi, yi = int(x), int(y)
    s = sh["solid"]
    return 0 <= yi < s.shape[0] and 0 <= xi < s.shape[1] and s[yi, xi]
