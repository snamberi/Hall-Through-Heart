#!/usr/bin/env python3
"""The painter the redrawn monsters share, in the look of the approved
beasts and birds (tools/animals_own.py, hth-dimraeth-reference):

- every part lit from the upper left in five tones, the highlight warmer
  and the deep tone cooler, in clean bands, never per-pixel noise;
- every part edged 1 px in a dark tone of its own material, never black,
  and a 1 px edge of that tone where a part lies over another;
- far limbs a tone darker than near ones so the body reads in depth;
- seen as the world is, from the side and a little above, facing right.

Shapes are laid on a skeleton (points), so a whole figure can lean, crouch
or fall over by moving its points, and the light stays where it is.

A monster module (tools/monsters/<name>.py) keeps SIZE, ANIMS and draw(p)
as before; draw() builds a Pic, lays parts back to front and returns
pic.finish().
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trees_own import Canvas, darker, separate, lit_tone, tube as _tube, bezier  # noqa: E402
from animals_own import ramp as _ramp, one, shifted, close_edges, _mix  # noqa: E402
from decor_own import polym  # noqa: E402

F = 96
GROUND = 72


def H(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def ramp(light, mid, dark, out=None):
    """Five tones from three hex colours (see animals_own.ramp)."""
    return _ramp(H(light), H(mid), H(dark), H(out) if isinstance(out, str) else out)


def mono(hexc, out=None, spread=0.78):
    return one(H(hexc), H(out) if isinstance(out, str) else out, spread)


def far(mat, k=1):
    for _ in range(k):
        mat = shifted(mat)
    return mat


def lerp(a, b, t):
    return a + (b - a) * t


def lerp2(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def ik(a, target, l1, l2, bend):
    """The joint between a and target for two segments l1, l2; bend +1
    puts it on the right of the line a -> target, -1 on the left."""
    dx, dy = target[0] - a[0], target[1] - a[1]
    d = max(1e-3, math.hypot(dx, dy))
    d2 = min(d, l1 + l2 - 1e-3)
    x = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / d, dy / d
    return (a[0] + ux * x - uy * h * bend, a[1] + uy * x + ux * h * bend)


class Frame:
    """Turns a figure about a pivot (falling over) and moves it."""

    def __init__(self, pivot=(46, GROUND), angle=0.0, dx=0.0, dy=0.0):
        self.px, self.py = pivot
        self.c, self.s = math.cos(angle), math.sin(angle)
        self.dx, self.dy = dx, dy
        self.angle = angle

    def __call__(self, p):
        x, y = p[0] - self.px, p[1] - self.py
        return (self.px + x * self.c + y * self.s + self.dx, self.py - x * self.s + y * self.c + self.dy)


class Pic:
    def __init__(self, foot=GROUND):
        self.cv = Canvas(F, F, foot + 1)
        self.glows = []

    # ---------------------------------------------------------------- forms
    def blob(self, cx, cy, rx, ry, mat, bias=0.0, sep=True, lo=1, hi=4):
        """A rounded mass (head, belly, abdomen). Returns its mask."""
        cv = self.cv
        m = ((cv.XX - cx) / rx) ** 2 + ((cv.YY - cy) / ry) ** 2 <= 1.0
        m &= cv.YY <= cv.foot
        return self.lay(m, np.clip(lit_tone(cv, cx, cy, rx, ry, bias), lo, hi), mat, sep)

    def tube(self, pts, w0, w1, mat, bias=0.0, sep=True, lo=1, hi=4):
        """A limb through points (a curve), tapering from w0 to w1."""
        n = max(6, int(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) * 1.6))
        path = bezier(pts, n=n) if len(pts) > 2 else [lerp2(pts[0], pts[1], k / (n - 1)) for k in range(n)]
        m, t, _ox, _oy, _al = _tube(self.cv, path, w0, w1, mat.r, mat.out, bias=bias, draw=False)
        return self.lay(m, np.clip(t, lo, hi), mat, sep)

    def bone(self, pts, widths, mat, bias=0.0, sep=True, lo=1, hi=4):
        """Straight segments joint to joint (a knee stays a knee)."""
        mask = None
        for k in range(len(pts) - 1):
            m = self.tube([pts[k], pts[k + 1]], widths[k], widths[k + 1], mat, bias, sep, lo, hi)
            mask = m if mask is None else (mask | m)
        return mask

    def poly(self, pts, mat, bias=0.0, sep=True, lo=1, hi=4, light=None):
        """A flat-ish plate (a blade, a cloth panel, an ear) lit as a gentle
        curve over its own box."""
        cv = self.cv
        m = polym(cv, [(float(x), float(y)) for x, y in pts]) & (cv.YY <= cv.foot)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        rx, ry = max(2.0, (max(xs) - min(xs)) / 2 + 1), max(2.0, (max(ys) - min(ys)) / 2 + 1)
        t = np.clip(lit_tone(cv, cx, cy, rx * 1.4, ry * 1.4, bias), lo, hi)
        if light is not None:
            t = np.full_like(t, light)
        return self.lay(m, t, mat, sep)

    def lay(self, mask, tone, mat, sep=True):
        if not mask.any():
            return mask
        if sep:
            separate(self.cv, mask, mat.out)
        self.cv.shaded(mask, tone, mat.r, mat.out)
        return mask

    # ---------------------------------------------------------------- marks
    def px(self, x, y, colour, solid_only=True):
        cv = self.cv
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < cv.w and 0 <= y < cv.h and (not solid_only or cv.rgba[y, x, 3] >= 200):
            cv.rgba[y, x] = colour

    def line(self, a, b, colour, solid_only=True):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for i in range(n + 1):
            t = i / max(n, 1)
            self.px(lerp(a[0], b[0], t), lerp(a[1], b[1], t), colour, solid_only)

    def glow(self, x, y, colour):
        """A pixel laid after the outline (eyes that shine, sparks)."""
        self.glows.append((int(math.floor(x)), int(math.floor(y)), colour))

    def shadow(self, cx, half, ry=2.6, alpha=70):
        self.cv.shadow(cx, half, ry=ry, alpha=alpha, contact=True)

    # ---------------------------------------------------------------- done
    def finish(self):
        cv = self.cv
        cv.outline()
        for x, y, c in self.glows:
            if 0 <= x < cv.w and 0 <= y < cv.h:
                cv.rgba[y, x] = c
        close_edges(cv)
        return cv.image()


def pad(img, size):
    """A 96 px drawing centred in a bigger cell (the 128 px monsters): the
    game centres bigger cells on the same spot."""
    from PIL import Image
    if size == img.width:
        return img
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, ((size - img.width) // 2, (size - img.height) // 2))
    return out


# -------------------------------------------------------------- shared bits
def eye(pic, x, y, iris, shut=False, glow=False, lid=None, big=False):
    """A small eye: a bright point on a dark socket, or a line when shut."""
    if shut:
        pic.line((x - 1, y), (x + 1, y), lid or darker(iris, 0.4))
        return
    pic.px(x, y, darker(iris, 0.35))
    if big:
        pic.px(x + 1, y, darker(iris, 0.35))
        pic.px(x, y + 1, darker(iris, 0.35))
        pic.px(x + 1, y + 1, darker(iris, 0.35))
    (pic.glow if glow else pic.px)(x + (1 if big else 0), y, iris)
