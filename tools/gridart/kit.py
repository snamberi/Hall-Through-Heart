"""Grid-authored sprites (hth-pixel-art-fundamentals, hth-pixel-art-style).

Every shape is typed as text rows, one character per pixel ('.' or ' ' is
empty), so every contour is a decision and nothing is a stamped circle or
box. A creature is a set of such parts; a frame is a list of stamps (part,
x, y, mirrored) laid in order on a frame, then a 1 px coloured outline is
grown round the whole silhouette in the sheet's outline slot.

A sheet has at most 8 colours: a palette maps each character to one colour,
and `check` refuses anything else. Light is top-left (STYLE.md).
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "assets", "sprites", "enemies")
ROWS = [("idle", 4), ("walk", 8), ("windup", 6), ("lunge", 6), ("hurt", 3), ("death", 8), ("rest", 4), ("scratch", 4), ("stretch", 4)]
EMPTY = "."


class Part:
    """A grid of characters with an anchor (the pixel that lands on x, y)."""

    def __init__(self, text, anchor=None):
        rows = [r for r in text.strip("\n").split("\n")]
        rows = [r.rstrip() for r in rows]
        # Common left indentation is layout, not art.
        ind = min((len(r) - len(r.lstrip(" ")) for r in rows if r.strip()), default=0)
        rows = [r[ind:] for r in rows]
        self.h = len(rows)
        self.w = max(len(r) for r in rows)
        self.cells = []
        mark = None
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c == "+":  # the anchor, drawn as nothing
                    mark = (x, y)
                    continue
                if c not in (" ", EMPTY):
                    self.cells.append((x, y, c))
        self.anchor = anchor or mark or (0, 0)

    def flipped(self):
        p = Part.__new__(Part)
        p.h, p.w = self.h, self.w
        p.cells = [(self.w - 1 - x, y, c) for x, y, c in self.cells]
        p.anchor = (self.w - 1 - self.anchor[0], self.anchor[1])
        return p

    def recolour(self, table):
        p = Part.__new__(Part)
        p.h, p.w, p.anchor = self.h, self.w, self.anchor
        p.cells = [(x, y, table.get(c, c)) for x, y, c in self.cells]
        return p


class Frame:
    def __init__(self, size):
        self.size = size
        self.g = np.full((size, size), EMPTY, dtype="<U1")

    def put(self, part, x, y, under=False):
        """Stamp a part with its anchor on (x, y). `under` paints only empty pixels."""
        ax, ay = part.anchor
        for cx, cy, c in part.cells:
            px, py = int(x) + cx - ax, int(y) + cy - ay
            if 0 <= px < self.size and 0 <= py < self.size:
                if under and self.g[py, px] != EMPTY:
                    continue
                self.g[py, px] = c
        return self

    def px(self, x, y, c):
        if 0 <= x < self.size and 0 <= y < self.size:
            self.g[int(y), int(x)] = c

    def outline(self, slot="o", keep=()):
        """A 1 px outline on every empty pixel that touches the body edge-on
        (corners left open, a softer read). Characters in `keep` (glows,
        sparks) are not outlined."""
        body = (self.g != EMPTY) & ~np.isin(self.g, list(keep))
        ring = np.zeros_like(body)
        ring[1:, :] |= body[:-1, :]
        ring[:-1, :] |= body[1:, :]
        ring[:, 1:] |= body[:, :-1]
        ring[:, :-1] |= body[:, 1:]
        ring &= self.g == EMPTY
        self.g[ring] = slot
        return self

    def image(self, palette):
        img = np.zeros((self.size, self.size, 4), np.uint8)
        for c, hexa in palette.items():
            m = self.g == c
            if m.any():
                img[m] = rgba(hexa)
        unknown = set(np.unique(self.g)) - set(palette) - {EMPTY}
        if unknown:
            raise ValueError("characters without a colour: %s" % sorted(unknown))
        return Image.fromarray(img, "RGBA")


def rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def check_palette(palette):
    cols = set(v.lower() for v in palette.values())
    assert len(cols) <= 8, "%d colours, the budget is 8" % len(cols)
    assert "#000000" not in cols and "000000" not in cols, "pure black"


def sheet(draw, size=96):
    """draw(anim, i) -> Frame. Writes the 9-row, 8-column sheet."""
    img = Image.new("RGBA", (8 * size, len(ROWS) * size), (0, 0, 0, 0))
    for r, (anim, n) in enumerate(ROWS):
        for i in range(n):
            img.alpha_composite(draw(anim, i), (i * size, r * size))
    return img


def save(name, draw, palette, size=96):
    check_palette(palette)
    img = sheet(lambda a, i: draw(a, i).image(palette), size)
    a = np.array(img)
    cols = {tuple(c) for c in a[a[:, :, 3] > 0][:, :3]}
    assert len(cols) <= 8, "%s: %d colours" % (name, len(cols))
    path = os.path.join(OUT, name + ".png")
    img.save(path)
    return path


def preview(draw, palette, path, rows=None, size=96, zoom=4, crop=None, bg=(92, 104, 76, 255)):
    """A zoomed look at chosen rows on a grass-ish ground, frames side by side."""
    picked = [(a, n) for a, n in ROWS if rows is None or a in rows]
    x0, y0, x1, y1 = crop or (0, 0, size, size)
    w, h = x1 - x0, y1 - y0
    img = Image.new("RGBA", (8 * w, len(picked) * h), bg)
    for r, (anim, n) in enumerate(picked):
        for i in range(n):
            fr = draw(anim, i).image(palette).crop((x0, y0, x1, y1))
            img.alpha_composite(fr, (i * w, r * h))
    img.resize((img.width * zoom, img.height * zoom), Image.NEAREST).save(path)
    return path
