"""Joined fences and palisades: one picture for every way a piece can meet
its neighbours, so a run of them reads as one fence with rails (or stakes
and rope) only between pieces that stand side by side.

Each piece is its post (or centre stake) in the middle of its tile, and an
arm toward each neighbour of the same kind:
  north  rails (stakes) running away up the screen to the next post
  east   rails (stakes) across to the tile's east edge
  west   rails (stakes) across to the tile's west edge
  south  nothing: the piece to the south draws the rails between the two
         (its north arm), in front of this one, as the eye sees it.
The east and west arms reach the tile's edge, where the neighbour's arm
starts, so a run joins with no seam. No arm at all is a lone post.

Frames of assets/sprites/fence_joins.png, 16 a row: the frame is the
mask of neighbours, north 1 + east 2 + south 4 + west 8 (Prop.join_mask).
Row 0 is the fence, row 1 the palisade. Drawn with the same pieces as the
straight views (tools/props_own.py): same wood, same light from the upper
left, same coloured outline.

Run from the repository root:  python3 tools/fence_joins.py
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decor_own as D  # noqa: E402  (loads props_own, which draws into it)
import props_own as P  # noqa: E402
import props_kit as K  # noqa: E402
from decor_own import Canvas, CX, FOOT, px  # noqa: E402

N, E, S, W = 1, 2, 4, 8
ROOT = os.path.join(HERE, "..", "assets", "sprites")
# The tile's west and east edges in the 64 px frame (44 px tile, centred).
LEFT, RIGHT = 10, 54


def _shadow(cv, mask, inner):
    """A soft shadow under the post and whichever arms run across."""
    lo = LEFT if mask & W else CX - inner
    hi = RIGHT if mask & E else CX + inner
    D.shadow(cv, (hi - lo) / 2.0 - 1.0, ry=2.0 if inner < 8 else 2.2, cx=(lo + hi) / 2.0, alpha=45)


def fence(cv, mask):
    _shadow(cv, mask, 7)
    # Farthest first: the rails going north, then those across, the post.
    if mask & N:
        P.vrail(cv, 30, 0, 52, 5, D.WOOD, seed=2)
    for i, y in enumerate((39, 50)):
        if mask & W:
            P.rail(cv, LEFT, CX, y, 5, D.WOOD, seed=3 + i)
        if mask & E:
            P.rail(cv, CX, RIGHT, y, 5, D.WOOD, seed=13 + i)
    K.round_post(cv, CX, 30, 62, 9, D.WOOD, seed=5)
    # Nails where rails are fixed to the post's face.
    if mask & (E | W):
        for y in (41, 52):
            px(cv, 30, y, D.IRON[4])
            px(cv, 30, y + 1, D.IRON[1])
    elif mask & N:
        px(cv, 30, 40, D.IRON[4])


def palisade(cv, mask):
    _shadow(cv, mask, 7)
    # Stakes going north, one behind another, as in the straight view.
    if mask & N:
        for k, top in enumerate((-20, -9, 2, 12)):
            P.stake(cv, CX + (1 if k % 2 else 0), top + (k % 2) * 2, 62 - (4 - k) * 9, 9,
                    D.WOOD if k % 2 else D.DARKWOOD, seed=k)
    tops = {14: 26, 23: 21, 41: 22, 50: 25}
    if mask & W:
        for x in (14, 23):
            P.stake(cv, x, tops[x], 62, 9, D.WOOD, seed=x)
    if mask & E:
        for x in (41, 50):
            P.stake(cv, x, tops[x], 62, 9, D.WOOD, seed=x)
    if mask:
        P.stake(cv, CX, 27 if mask & (E | W) else 22, 62, 9, D.WOOD, seed=9)
    else:
        # Alone it stands as one thick stake.
        P.stake(cv, CX, 10, 62, 11, D.WOOD, seed=3)
    lo = LEFT if mask & W else 27
    hi = RIGHT if mask & E else 37
    P.rope(cv, lo, hi, 44)


def picture(draw, mask):
    cv = Canvas(64, 64, FOOT)
    draw(cv, mask)
    cv.outline()
    # Arms reach the tile's edge open: no outline closes them, so the
    # neighbour's arm carries on without a seam.
    cv.rgba[:, :LEFT] = 0
    cv.rgba[:, RIGHT:] = 0
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    return cv.image()


def sheet():
    out = Image.new("RGBA", (64 * 16, 64 * 2), (0, 0, 0, 0))
    for row, draw in enumerate((fence, palisade)):
        for mask in range(16):
            out.paste(picture(draw, mask), (mask * 64, row * 64))
    return out


def preview(path, zoom=3):
    """Little runs laid out on grass: straights, corners, a T and a cross."""
    img = sheet()
    layout = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (3, 2), (4, 2), (4, 1), (4, 3), (5, 2),
              (0, 3), (7, 0), (7, 1), (7, 2), (6, 1), (8, 1)]
    cells = set(layout)
    board = Image.new("RGBA", (2 * 44 * 10, 44 * 5 + 60), (76, 102, 62, 255))
    for row in range(2):
        # Back to front, as the game sorts them: the sprite's centre stands
        # 22 px above the middle of its tile.
        for (x, y) in sorted(layout, key=lambda c: c[1]):
            m = (N if (x, y - 1) in cells else 0) | (E if (x + 1, y) in cells else 0) \
                | (S if (x, y + 1) in cells else 0) | (W if (x - 1, y) in cells else 0)
            frame = img.crop((m * 64, row * 64, m * 64 + 64, row * 64 + 64))
            ox = row * 44 * 10 + 22 + x * 44 + 22 - 32
            oy = 60 + y * 44 + 22 - 22 - 32
            board.alpha_composite(frame, (ox, oy))
    board.resize((board.width * zoom, board.height * zoom), Image.NEAREST).save(path)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(sys.argv[2])
    else:
        sheet().save(os.path.join(ROOT, "fence_joins.png"))
        print("fence joins: 2 x 16")
