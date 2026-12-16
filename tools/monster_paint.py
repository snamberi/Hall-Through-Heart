#!/usr/bin/env python3
"""The painter the redrawn monsters share, in the look of the approved
beasts and birds (tools/animals_own.py, hth-dimraeth-reference):

- every part lit from the upper left in five tones, the highlight warmer
  and the deep tone cooler, in clean bands, never per-pixel noise;
- every part edged 1 px in a dark tone of its own material, never black,
  and a 1 px edge of that tone where a part lies over another;
- far limbs a tone darker than near ones so the body reads in depth;
- seen as the world is, from the side and a little above, facing right;
- each part is lit from its own outline as a rounded volume (its depth is
  its distance from its edge, tools/beast_paint.volume), so a thick torso
  turns slowly and a thin finger quickly, the tones in clean clusters;
- a limb through joints is one continuous form, the joints rounded into
  it, never a chain of capsules each edged against the last.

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
from trees_own import Canvas, darker, separate, lit_tone, tube as _tube, bezier, rim_light  # noqa: E402
from animals_own import ramp as _ramp, one, shifted, close_edges, _mix  # noqa: E402
from decor_own import polym  # noqa: E402
import beast_paint as _BP  # noqa: E402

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


def _shift(m, dx, dy):
    """m moved by (dx, dy) pixels, empty where it moved in from outside."""
    out = np.zeros_like(m)
    h, w = m.shape
    ys, yd = slice(max(0, -dy), h - max(0, dy)), slice(max(0, dy), h - max(0, -dy))
    xs, xd = slice(max(0, -dx), w - max(0, dx)), slice(max(0, dx), w - max(0, -dx))
    out[yd, xd] = m[ys, xs]
    return out


def bands(mask, lo=1, hi=4, bias=0.0, over=None):
    """Pixel-art form light for one part, light from the upper left: the
    part a flat mid tone; a band of shade following its lower-right edge,
    as wide as a third of its thickness; its deepest tone along that edge
    on big parts; a thin lit band along its upper-left edge. Where the
    part lies over others (`over`), its edge there is in shade too, so it
    reads in front without a line round it."""
    t = np.full(mask.shape, 2, int)
    if _nd is not None:
        thick = float(_nd.distance_transform_edt(mask).max()) * 2
    else:
        thick = 4.0
    dl = int(min(4, max(1, round(thick * 0.28 + bias * 3))))
    ds = int(min(3, max(1, round(thick * 0.2 - bias * 2))))

    def band(dx, dy, n):
        b = np.zeros_like(mask)
        for k in range(1, n + 1):
            b |= mask & ~_shift(mask, dx * k, dy * k)
            b |= mask & ~_shift(mask, 0, dy * k)
        return b

    lit = band(1, 1, dl)
    shade = band(-1, -1, ds)
    t[lit] = 3
    if thick >= 5:
        t[mask & ~_shift(mask, 1, 1) & ~shade] = 4
    t[shade] = 1
    if over is not None:
        t[over & mask] = 1
    return np.clip(t, lo, hi)


try:
    from scipy import ndimage as _nd
except ImportError:  # pragma: no cover
    _nd = None


def soft_edge(cv, mask):
    """Where a part is laid over earlier ones, the 1 px of them along its
    edge sinks into shade (a step darker and cooler), as if in the part's
    shadow: the parts stay apart without a dark line drawn round each one.
    The figure's one outline is drawn round its silhouette at the end."""
    solid = cv.rgba[..., 3] >= 200
    ring = np.zeros_like(mask)
    ring[1:, :] |= mask[:-1, :]
    ring[:-1, :] |= mask[1:, :]
    ring[:, 1:] |= mask[:, :-1]
    ring[:, :-1] |= mask[:, 1:]
    ring &= ~mask & solid
    # The shade falls below and right of the new part.
    cast = ring & (_shift(mask, 1, 1) | _shift(mask, 0, 1) | _shift(mask, 1, 0))
    c = cv.rgba[cast].astype(float)
    c[:, 0] *= 0.74
    c[:, 1] *= 0.74
    c[:, 2] = c[:, 2] * 0.8 + 6
    cv.rgba[cast, :3] = np.clip(c[:, :3], 0, 255).astype(np.uint8)
    # The new part's own pixels that touch earlier parts below or right.
    return mask & (_shift(solid, -1, 0) | _shift(solid, 0, -1)) & ~_shift(mask, -1, 0) | \
        mask & _shift(solid & ~mask, 0, -1) & ~_shift(mask, 0, -1)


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
        return self.lay(m, np.clip(lit_tone(cv, cx, cy, rx, ry, bias), lo, hi), mat, sep, bias=bias, lo=lo, hi=hi)

    def tube(self, pts, w0, w1, mat, bias=0.0, sep=True, lo=1, hi=4):
        """A limb through points (a curve), tapering from w0 to w1."""
        n = max(6, int(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) * 1.6))
        path = bezier(pts, n=n) if len(pts) > 2 else [lerp2(pts[0], pts[1], k / (n - 1)) for k in range(n)]
        m, t, _ox, _oy, _al = _tube(self.cv, path, w0, w1, mat.r, mat.out, bias=bias, draw=False)
        return self.lay(m, np.clip(t, lo, hi), mat, sep, bias=bias, lo=lo, hi=hi)

    def bone(self, pts, widths, mat, bias=0.0, sep=True, lo=1, hi=4):
        """Straight segments joint to joint (a knee stays a knee), laid as
        one form: the segments and a rounded knuckle at each joint join
        into a single mask, edged and lit once."""
        cv = self.cv
        mask = np.zeros(cv.XX.shape, bool)
        for k in range(len(pts) - 1):
            a, b = pts[k], pts[k + 1]
            n = max(6, int(math.dist(a, b) * 1.6))
            path = [lerp2(a, b, i / (n - 1)) for i in range(n)]
            m, _t, _ox, _oy, _al = _tube(cv, path, widths[k], widths[k + 1], mat.r, mat.out, bias=bias, draw=False)
            mask |= m
        for k in range(1, len(pts) - 1):
            r = widths[k] * 0.5 + 0.35
            mask |= ((cv.XX - pts[k][0]) ** 2 + (cv.YY - pts[k][1]) ** 2) <= r * r
        mask &= cv.YY <= cv.foot
        return self.lay(mask, np.full(mask.shape, 2), mat, sep, bias=bias, lo=lo, hi=hi)

    def limb(self, joints, mat, bias=0.0, sep=True, lo=1, hi=4):
        """A limb with anatomy: joints top to bottom as (x, y, front, back)
        half-widths, the front being the side the figure faces. The two
        edges are smooth curves, so a calf swells, a knee narrows and a
        forearm bulges below the elbow; laid and lit as one form."""
        cv = self.cv
        pts = [(j[0], j[1]) for j in joints]
        front, back = [], []
        for k, (x, y, wf, wb) in enumerate(joints):
            a = pts[max(0, k - 1)]
            b = pts[min(len(pts) - 1, k + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = max(1e-3, math.hypot(dx, dy))
            nx, ny = dy / d, -dx / d
            front.append((x + nx * wf, y + ny * wf))
            back.append((x - nx * wb, y - ny * wb))
        edge = _BP.spline(front, closed=False, n=5) + _BP.spline(back[::-1], closed=False, n=5)
        m = polym(cv, edge)
        # Round the ends.
        for (x, y, wf, wb) in (joints[0], joints[-1]):
            r = (wf + wb) / 2
            m |= ((cv.XX - x) ** 2 + (cv.YY - y) ** 2) <= r * r
        m &= cv.YY <= cv.foot
        return self.lay(m, np.full(m.shape, 2), mat, sep, bias=bias, lo=lo, hi=hi)

    def form(self, pts, mat, bias=0.0, sep=True, lo=1, hi=4, flat=1.0):
        """A smooth organic mass through outline points (a torso, a skull
        in profile, a hump of fur): a closed curve through every point,
        lit as a volume from its own outline. Returns its mask."""
        cv = self.cv
        m = polym(cv, _BP.spline([(float(x), float(y)) for x, y in pts])) & (cv.YY <= cv.foot)
        return self.lay(m, np.full(m.shape, 2), mat, sep, bias=bias, lo=lo, hi=hi, flat=flat)

    def rock(self, cx, cy, rx, ry, mat, seed=0, n=7, sep=True, angle=0.0, facets=False):
        """A chiselled stone: an irregular outline of n corners, its faces
        cut as flat planes from a point toward the upper left, each plane
        lit by which way it faces (top faces light, the lower right in
        shade). The same seed gives the same stone in every frame."""
        import random as _r
        rnd = _r.Random(seed)
        cv = self.cv
        ca, sa = math.cos(angle), math.sin(angle)
        corners = []
        for k in range(n):
            a = (k + rnd.uniform(-0.25, 0.25)) / n * math.tau - math.pi / 2
            rr = rnd.uniform(0.82, 1.06)
            x, y = math.cos(a) * rx * rr, math.sin(a) * ry * rr
            corners.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        m = polym(cv, corners) & (cv.YY <= cv.foot)
        if not m.any():
            return m
        if not facets:
            # Lit as one block: a light top, a shaded underside, and one
            # crack across it; its seam against the stones behind is the
            # shade it casts on them.
            out = self.lay(m, np.full(m.shape, 2), mat, sep)
            if n >= 6 and m.sum() > 30:
                a, b = corners[1], corners[n // 2 + 1]
                self.line(lerp2(a, b, 0.25), lerp2(a, b, 0.55), mat.r[1])
            return out
        ix, iy = cx - rx * 0.18, cy - ry * 0.22
        tone = np.full(m.shape, 2)
        L = np.array([-0.6, -0.8])
        for k in range(n):
            a, b = corners[k], corners[(k + 1) % n]
            face = polym(cv, [(ix, iy), a, b]) & m
            mx, my = (a[0] + b[0]) / 2 - ix, (a[1] + b[1]) / 2 - iy
            d = math.hypot(mx, my) or 1.0
            lit = (mx * L[0] + my * L[1]) / d
            tone[face] = 4 if lit > 0.3 else 3 if lit > -0.45 else 2 if lit > -0.95 else 1
        # The crown of the stone, round its inner point, catches most light.
        tone[m & (((cv.XX - ix) / max(1.0, rx * 0.45)) ** 2 + ((cv.YY - iy) / max(1.0, ry * 0.4)) ** 2 <= 1)] = 3
        return self.lay(m, tone, mat, sep, form=False)

    def crease(self, pts, mat, k=1):
        """A soft fold drawn inside a form, tone k of its ramp, along a
        smooth open curve (a muscle edge, the line under a pectoral)."""
        for (x, y) in _BP.spline(pts, closed=False, n=4):
            self.px(x, y, mat.r[k])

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
            return self.lay(m, t, mat, sep, form=False)
        # A plate is flatter than a limb: half the depth.
        return self.lay(m, t, mat, sep, bias=bias, lo=lo, hi=hi, flat=0.55)

    def lay(self, mask, tone, mat, sep=True, form=True, bias=0.0, lo=1, hi=4, flat=1.0):
        """Edge and paint a part. Parts of more than a few pixels are lit
        as a volume from their own outline (the tone given is kept for
        specks too small to have a form)."""
        if not mask.any():
            return mask
        over = None
        if sep:
            over = soft_edge(self.cv, mask)
        if form and mask.sum() >= 6:
            tone = bands(mask, lo=lo, hi=hi, bias=bias, over=over)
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
        rim_light(cv)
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


def snap(img, mats, extra=()):
    """A finished frame with every solid pixel moved to the nearest colour of
    the creature's own palette (the tones of `mats` and their outlines, plus
    `extra` colours), so the sheet stays within the colour budget and small
    marks such as eyes are never merged away by monster_restyle."""
    from PIL import Image
    cols = []
    for m in mats:
        cols += [tuple(c[:3]) for c in m.r]
        if getattr(m, "out", None) is not None:
            cols.append(tuple(m.out[:3]))
    cols += [tuple(c[:3]) for c in extra]
    pal = np.array(sorted(set(cols)), float)
    a = np.array(img)
    solid = a[..., 3] >= 200
    px = a[solid][:, :3].astype(float)
    # Nearest by weighted RGB distance, in chunks to keep memory small.
    w = np.array([0.8, 1.2, 0.6])
    out = np.empty(len(px), int)
    for i in range(0, len(px), 4096):
        d = (((px[i:i + 4096, None, :] - pal[None]) ** 2) * w).sum(-1)
        out[i:i + 4096] = d.argmin(1)
    a[solid, :3] = pal[out].astype(np.uint8)
    return Image.fromarray(a, "RGBA")
