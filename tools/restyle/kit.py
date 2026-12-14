"""Drawing kit for the style candidates (tools/restyle/style_*.py).

A Canvas is an RGBA array plus a material map, so an outline can take the
colour of the material it edges. Shapes are masks built from deliberate
pieces (lobes, needles, courses, planks); `tones` lights a mask from the
upper left by how near each pixel is to the lit and the shadowed edge,
which gives flat clusters of tone (no gradients, no noise).
"""
import hashlib
import math

import numpy as np
from PIL import Image


def rnd(*key):
    """A stable 0..1 number for a key. A real hash: crc32 is linear, so keys
    that differ by a counter give numbers that step together (stripes)."""
    d = hashlib.blake2b(repr(key).encode(), digest_size=4).digest()
    return int.from_bytes(d, "big") / 0xFFFFFFFF


def rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def shifted(m, dx, dy):
    """m sampled at (x + dx, y + dy), False outside."""
    h, w = m.shape
    out = np.zeros_like(m)
    ys, yd = (slice(dy, h), slice(0, h - dy)) if dy >= 0 else (slice(0, h + dy), slice(-dy, h))
    xs, xd = (slice(dx, w), slice(0, w - dx)) if dx >= 0 else (slice(0, w + dx), slice(-dx, w))
    out[yd, xd] = m[ys, xs]
    return out


def tones(m, light=2, shade=3, deep=0, shine=0, direction=(-1, -1)):
    """Tone index per pixel of mask m: 2 base, 1 shade, 0 deep, 3 light,
    4 shine. Light falls from `direction` (default the upper left)."""
    lx, ly = direction
    t = np.full(m.shape, 2, np.int8)
    for k in range(1, shade + 1):
        t[m & ~shifted(m, -lx * k, -ly * k)] = 1
    for k in range(1, deep + 1):
        t[m & ~shifted(m, -lx * k, -ly * k) & ~shifted(m, -lx * (k + 1), 0)] = 0
    for k in range(1, light + 1):
        t[m & ~shifted(m, lx * k, ly * k)] = 3
    for k in range(1, shine + 1):
        t[m & ~shifted(m, lx * k, ly * k) & ~shifted(m, lx * k, 0) & ~shifted(m, 0, ly * k)] = 4
    t[~m] = -1
    return t


def disc(w, h, cx, cy, rx, ry=None, wobble=0.0, seed=0, lobes=7):
    ry = rx if ry is None else ry
    yy, xx = np.mgrid[0:h, 0:w]
    ang = np.arctan2(yy + 0.5 - cy, xx + 0.5 - cx)
    k = 1 + wobble * np.sin(ang * lobes + seed * 6.283)
    return ((xx + 0.5 - cx) / (rx * k)) ** 2 + ((yy + 0.5 - cy) / (ry * k)) ** 2 < 1


def poly(w, h, pts):
    """A filled polygon mask (points in pixel units)."""
    from PIL import ImageDraw
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=1)
    return np.asarray(im).astype(bool)


def line_mask(w, h, pts, width):
    from PIL import ImageDraw
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    d.line([(float(x), float(y)) for x, y in pts], fill=1, width=max(1, int(round(width))))
    for x, y in pts:
        r = width / 2 - 0.5
        if r >= 1:
            d.ellipse((x - r, y - r, x + r, y + r), fill=1)
    return np.asarray(im).astype(bool)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)
        self.mat = np.zeros((h, w), np.int16)

    def fill(self, mask, colour, mat=1):
        self.a[mask] = rgb(colour) + (255,)
        self.mat[mask] = mat

    def paint(self, mask, ramp, t=None, mat=1, **kw):
        """Paint a mask in a five-tone ramp (deep..shine) by `tones`."""
        t = tones(mask, **kw) if t is None else t
        for i in range(5):
            sel = mask & (t == i)
            if sel.any():
                self.a[sel] = rgb(ramp[i]) + (255,)
        self.mat[mask] = mat
        return t

    def px(self, x, y, colour, mat=None):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[int(y), int(x)] = rgb(colour) + (255,)
            if mat is not None:
                self.mat[int(y), int(x)] = mat

    def rows(self, text, x0, y0, colours, mat=1):
        rows = text.strip("\n").split("\n")
        ind = min(len(r) - len(r.lstrip(" ")) for r in rows if r.strip())
        for dy, r in enumerate(rows):
            for dx, c in enumerate(r[ind:]):
                if c in colours:
                    self.px(x0 + dx, y0 + dy, colours[c], mat)

    @property
    def body(self):
        return self.a[..., 3] > 0

    def edge_line(self, mask, colour, side=(1, 1)):
        """A seam: the pixels of `mask` on its lower-right (by default) edge
        that lie over something already painted."""
        sx, sy = side
        under = self.body & ~mask
        rim = mask & (~shifted(mask, sx, 0) | ~shifted(mask, 0, sy))
        sel = rim & (shifted(under, sx, 0) | shifted(under, 0, sy))
        self.a[sel] = rgb(colour) + (255,)

    def outline(self, colour_of, corners=False):
        """Grow a 1 px outline round the body. colour_of: a hex, or a dict
        material -> hex."""
        b = self.body
        ring = np.zeros_like(b)
        src = np.zeros(b.shape, np.int16)
        nbrs = [(0, 1), (-1, 0), (1, 0), (0, -1)]
        if corners:
            nbrs += [(1, 1), (-1, 1), (1, -1), (-1, -1)]
        for dx, dy in nbrs:
            s = shifted(b, dx, dy) & ~b & ~ring
            src[s] = shifted(self.mat, dx, dy)[s]
            ring |= s
        if isinstance(colour_of, str):
            self.a[ring] = rgb(colour_of) + (255,)
        else:
            for m in np.unique(src[ring]):
                sel = ring & (src == m)
                self.a[sel] = rgb(colour_of.get(int(m), colour_of.get("default", "000000"))) + (255,)
        self.mat[ring] = -1
        return self

    def dither(self, mask, colour, phase=0):
        """Ordered 2x2 checker of `colour` on the pixels of mask."""
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        sel = mask & ((xx + yy + phase) % 2 == 0)
        self.a[sel] = rgb(colour) + (255,)

    def image(self):
        return Image.fromarray(self.a, "RGBA")


def mirror_x(img):
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def blobs(cv, specs, ramp, seam, mat=1, light=2, shade=2, shine=1, order="back"):
    """Clumps painted back to front: each is lit on its own, with a seam in
    `seam` where its lower-right edge lies over an earlier clump."""
    for m in specs:
        t = tones(m, light=light, shade=shade, shine=shine)
        cv.paint(m, ramp, t=t, mat=mat)
        cv.edge_line(m, seam)
