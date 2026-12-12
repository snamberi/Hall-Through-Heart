"""What the bosses' own sheets share.

A boss is drawn at its own size in a big frame (never a monster blown up):
F x F cells, its feet on row GROUND, its middle on column F / 2 and facing
right, painted with the monsters' painter (tools/monster_paint.py: parts lit
from the upper left in five tones, each edged 1 px in a dark tone of its
own material, never black).

Sheet rows (scripts/enemies/boss_animator.gd reads them in this order):

  0 idle 4   1 walk 8   2 windup 6   3 lunge 6   4 hurt 3   5 death 8
  6 intro 8  and then the boss's own moves, two rows each: the move's
  wind-up and the move itself (ROWS_FOR below gives their names and lengths).

Rows 0-5 are the same as every monster's, so a boss plays like one wherever
nothing asks for its own rows.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import monster_paint as P  # noqa: E402
from trees_own import Canvas  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "bosses")
BASE_ROWS = [("idle", 4), ("walk", 8), ("windup", 6), ("lunge", 6), ("hurt", 3), ("death", 8), ("intro", 8)]


class BigPic(P.Pic):
    """The monsters' Pic on a bigger canvas."""

    def __init__(self, size, foot):
        self.cv = Canvas(size, size, foot + 1)
        self.glows = []


class Scaled:
    """Draws on a BigPic with every point and width scaled by `k` about the
    feet (ox, oy): a boss is designed once in small numbers and drawn big,
    each part laid at its full size in pixels (nothing is resampled).
    Lines and single pixels stay one pixel wide."""

    def __init__(self, pic, k, ox, oy):
        self.pic, self.k, self.ox, self.oy = pic, k, ox, oy

    def p(self, pt):
        return (self.ox + (pt[0] - self.ox) * self.k, self.oy + (pt[1] - self.oy) * self.k)

    def blob(self, cx, cy, rx, ry, mat, **kw):
        x, y = self.p((cx, cy))
        return self.pic.blob(x, y, rx * self.k, ry * self.k, mat, **kw)

    def tube(self, pts, w0, w1, mat, **kw):
        return self.pic.tube([self.p(q) for q in pts], w0 * self.k, w1 * self.k, mat, **kw)

    def bone(self, pts, widths, mat, **kw):
        return self.pic.bone([self.p(q) for q in pts], [w * self.k for w in widths], mat, **kw)

    def poly(self, pts, mat, **kw):
        return self.pic.poly([self.p(q) for q in pts], mat, **kw)

    def px(self, x, y, colour, solid_only=True):
        x, y = self.p((x, y))
        self.pic.px(x, y, colour, solid_only)

    def line(self, a, b, colour, solid_only=True):
        self.pic.line(self.p(a), self.p(b), colour, solid_only)

    def glow(self, x, y, colour):
        x, y = self.p((x, y))
        self.pic.glow(x, y, colour)

    def shadow(self, cx, half, **kw):
        self.pic.shadow(self.p((cx, 0))[0], half * self.k, **kw)

    def finish(self):
        return self.pic.finish()


def rows_for(moves):
    """Every row of a boss's sheet: the shared ones, then [move]_windup and
    [move] for each of its own moves ((name, wind-up frames, frames))."""
    rows = list(BASE_ROWS)
    for name, wind, act in moves:
        rows.append((name + "_windup", wind))
        rows.append((name, act))
    return rows


# Colours a boss's sheet may use in all (a big creature's budget).
BUDGET = 32


def sheet(draw, anims, rows, size, budget=BUDGET):
    import animals_own
    cells, frames = [], []
    for r, (name, count) in enumerate(rows):
        for c in range(count):
            cells.append((c * size, r * size))
            frames.append(draw(anims[name][c % len(anims[name])]))
    frames = animals_own.reduce_sheet(frames, budget)
    img = Image.new("RGBA", (8 * size, len(rows) * size), (0, 0, 0, 0))
    for at, fr in zip(cells, frames):
        img.paste(fr, at)
    return img


def save(name, draw, anims, rows, size, budget=BUDGET):
    os.makedirs(OUT, exist_ok=True)
    img = sheet(draw, anims, rows, size, budget)
    path = os.path.join(OUT, name + ".png")
    img.save(path)
    return path


def preview(draw, anims, rows, size, path, zoom=2, only=None, ground=(92, 84, 70, 255)):
    """Rows laid over an arena-sand colour, zoomed, for checking by eye."""
    picked = [(n, c) for n, c in rows if only is None or n in only]
    img = Image.new("RGBA", (8 * size, len(picked) * size), ground)
    for r, (name, count) in enumerate(picked):
        frames = anims[name]
        for c in range(count):
            img.alpha_composite(draw(frames[c % len(frames)]), (c * size, r * size))
    img.resize((img.width * zoom, img.height * zoom), Image.NEAREST).save(path)
