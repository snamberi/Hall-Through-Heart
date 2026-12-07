"""Turned pieces: the views of fences, palisades, benches and chairs that
the decor sheet does not have, each drawn on its own (no mirroring of the
front view) on the same 64 x 64 canvas, light from the top-left, foot near
the bottom, as tools/generate_props.py draws them.

Frames of assets/sprites/decor_turned.png, in order:
  0 fence_ns       a split-rail fence running north-south: one post in
                   front, its two rails going away up the screen to where
                   the next post would stand
  1 fence_post     a lone post with rail stubs, for the ends and corners of
                   a run
  2 palisade_ns    sharpened logs in a line running away from you
  3 palisade_post  one thick log, for ends and corners
  4 bench_n        a bench seen from behind: its backrest nearest you
  5 bench_e        a bench side-on, facing east: seat, legs, the backrest
                   at its west edge
  6 chair_n        a chair from behind
  7 chair_e        a chair side-on, facing east

(A bench or chair facing west is the east view turned round, which is the
same thing seen from the other side.)

Run from the repository root:  python3 tools/generate_turned.py
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from generate_flora import C, Canvas, ramp, PLANK, PLANK_TOP, PLANK_SIDE, WOOD  # noqa: E402
from generate_props import DARKWOOD, WOODTOP, box  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets", "sprites")
GRASS = (C("5d7a3f"), C("86a456"))
BAND = ramp("7a5a44", "5a4032", "3b2a22")


def _grass(c, x0, x1, y):
    for x in range(x0, x1, 3):
        c.put(x, y - (x * 7) % 3, GRASS[0])
        c.put(x + 1, y, GRASS[1])


def _post(c, x, foot, top):
    """A fence post with a cut, slanted top, lit on its left."""
    c.shade("rect", (x, top, x + 5, foot), PLANK)
    c.shade("poly", [(x, top), (x + 5, top), (x + 5, top - 2), (x + 2, top - 4), (x, top - 2)], PLANK_TOP)
    c.fill("line", (x + 1, top + 2, x + 1, foot - 3), C("c09468"), 1)


def fence_ns(c):
    # Running away from you, as a fence does in this view: one post to a
    # tile, as tall as the posts of a fence seen side-on, and the two rails
    # behind it going up the screen to the next tile's post, seen in the
    # gap between one post's top and the next post's foot. Each rail is a
    # narrow board: lit on its west edge, in shade on its east.
    c.shadow(32, 61, 7, 2, 70)
    for height, x in ((26, 28), (14, 34)):
        top = 61 - height
        far = top - 44
        c.shade("rect", (x, far, x + 2, top), PLANK)
        c.fill("line", (x, far, x, top), C("d4aa7a"), 1)
        c.fill("line", (x + 2, far, x + 2, top), C("3a2818"), 1)
    _post(c, 29, 61, 28)
    for y in (35, 47):
        c.put(31, y, C("2a2220"))
    _grass(c, 24, 42, 61)


def fence_post(c):
    c.shadow(32, 61, 7, 2, 70)
    _post(c, 29, 61, 26)
    # Short stubs where rails were notched in.
    for y in (35, 47):
        c.shade("rect", (25, y, 29, y + 3), PLANK)
        c.shade("rect", (34, y, 38, y + 3), PLANK)
    _grass(c, 22, 44, 61)


def _log(c, x, foot, top, width=8):
    c.shade("rect", (x, top, x + width, foot), WOOD)
    c.shade("poly", [(x, top), (x + width // 2, top - 8), (x + width, top)], WOOD)
    c.fill("line", (x + 1, top + 1, x + 1, foot - 2), C("b8946a"), 1)
    c.put(x + 2, top + 10, WOOD[2])


def palisade_ns(c):
    # Logs in a line going away: the farthest drawn first and highest,
    # each nearer one lower, a little to one side or the other, and in
    # front, a band of rope lashing them.
    c.shadow(32, 61, 10, 2, 70)
    for k in range(4, -1, -1):
        foot = 61 - k * 11
        top = foot - 40 + (k * 5) % 4
        x = 27 + (1 if k % 2 else -1)
        _log(c, x, foot, top, 10)
        c.shade("rect", (x, foot - 26, x + 10, foot - 24), BAND)
        c.shade("rect", (x, foot - 12, x + 10, foot - 10), BAND)
    _grass(c, 20, 44, 61)


def palisade_post(c):
    c.shadow(32, 61, 9, 2, 70)
    _log(c, 27, 61, 18, 10)
    c.shade("rect", (27, 32, 37, 34), BAND)
    c.shade("rect", (27, 47, 37, 49), BAND)
    _grass(c, 22, 44, 61)


def bench_n(c):
    # From behind: the seat beyond, and nearest you the back of the
    # backrest, its two uprights and the boards across them.
    c.shadow(32, 60, 24, 2, 90)
    for x in (12, 48):
        c.shade("rect", (x, 40, x + 3, 54), DARKWOOD)
    box(c, 8, 36, 54, 40, 4, PLANK, PLANK_TOP)
    for x in (12, 48):
        c.shade("rect", (x, 30, x + 3, 60), DARKWOOD)
    c.shade("rect", (8, 34, 56, 40), PLANK_SIDE)
    c.fill("line", (9, 34, 55, 34), C("a8805a"), 1)
    c.shade("rect", (8, 44, 56, 48), PLANK_SIDE)
    c.fill("line", (9, 44, 55, 44), C("a8805a"), 1)
    for x in (13, 49):
        c.put(x, 36, C("2a2220"))
        c.put(x, 46, C("2a2220"))


def bench_e(c):
    # Side-on, facing east: the seat seen end-on as a short box, the back
    # legs and backrest at its west edge rising above it.
    c.shadow(32, 60, 12, 2, 90)
    c.shade("rect", (25, 30, 28, 60), DARKWOOD)
    c.shade("rect", (37, 46, 40, 60), DARKWOOD)
    box(c, 24, 42, 41, 46, 4, PLANK, PLANK_TOP)
    c.shade("rect", (24, 28, 29, 34), PLANK)
    c.fill("line", (24, 28, 29, 28), C("d8b080"), 1)
    c.shade("rect", (28, 49, 30, 60), DARKWOOD)


def chair_n(c):
    c.shadow(32, 60, 12, 2, 90)
    box(c, 20, 38, 43, 42, 4, PLANK, PLANK_TOP)
    for x in (21, 40):
        c.shade("rect", (x, 42, x + 2, 56), DARKWOOD)
    for x in (22, 38):
        c.shade("rect", (x, 14, x + 3, 60), DARKWOOD)
    for y in (18, 25, 32):
        c.shade("rect", (25, y, 38, y + 3), PLANK_SIDE)
    c.shade("ellipse", (21, 11, 26, 16), WOODTOP)
    c.shade("ellipse", (37, 11, 42, 16), WOODTOP)


def chair_e(c):
    c.shadow(32, 60, 9, 2, 90)
    c.shade("rect", (26, 14, 29, 60), DARKWOOD)
    c.shade("ellipse", (25, 11, 30, 16), WOODTOP)
    c.shade("rect", (37, 44, 39, 60), DARKWOOD)
    box(c, 26, 40, 39, 44, 3, PLANK, PLANK_TOP)
    for y in (18, 25, 32):
        c.shade("rect", (28, y, 31, y + 3), PLANK)


FRAMES = [fence_ns, fence_post, palisade_ns, palisade_post, bench_n, bench_e, chair_n, chair_e]


def main():
    # Redrawn in our own code (tools/decor_own.py); the drawings below are
    # the older ones, kept for reference.
    import decor_own
    sheet = Image.new("RGBA", (64 * len(decor_own.TURNED), 64), (0, 0, 0, 0))
    for index, name in enumerate(decor_own.TURNED):
        sheet.paste(decor_own.picture(name), (index * 64, 0))
    sheet.save(os.path.join(ROOT, "decor_turned.png"))
    print("turned:", len(decor_own.TURNED))


def old_main():
    sheet = Image.new("RGBA", (64 * len(FRAMES), 64), (0, 0, 0, 0))
    for index, draw in enumerate(FRAMES):
        c = Canvas(64, 64)
        draw(c)
        c.outline()
        sheet.paste(c.img, (index * 64, 0))
    sheet.save(os.path.join(ROOT, "decor_turned.png"))
    print("turned:", len(FRAMES))


if __name__ == "__main__":
    main()
    # Everything but trees, houses and structures fits one tile.
    import fit_one_tile
    fit_one_tile.main()
