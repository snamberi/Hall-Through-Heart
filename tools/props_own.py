"""Chests, the turned pieces, banners, the props.png pieces and the props
that burn, redrawn with tools/props_kit.py: chunky wood with thickness and
bevelled planks, stone in courses, metal with rivets, cloth in folds, each
block showing a lit top, its front and a shaded side plane.

decor_own.py takes its drawings from here for these pieces, so its sheet
writers (write_others, the decor sheet) and fit_one_tile stay as they were.

    python3 tools/props_own.py --preview OUT.png [chests|turned|banners|art|fire|names...] [--zoom N]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decor_own as D  # noqa: E402
import props_kit as K  # noqa: E402
from decor_own import Mat, Canvas, CX, FOOT, rect, ell, polym, tint, px, hline, vline  # noqa: E402

WOOD, DARKWOOD, PALEWOOD = D.WOOD, D.DARKWOOD, D.PALEWOOD
STONE, PALESTONE, DARKSTONE = D.STONE, D.PALESTONE, D.DARKSTONE
IRON, GOLD, COPPER = D.IRON, D.GOLD, D.COPPER
RED, GREEN, BLUE, PURPLE = D.RED, D.GREEN, D.BLUE, D.PURPLE
CLOTH, STRAW, BONE, GLOW, WAX, LEAF = D.CLOTH, D.STRAW, D.BONE, D.GLOW, D.WAX, D.LEAF
GREYWOOD = Mat("3e3a36", "5a544c", "7a7266", "9a9282", "bab2a0", out="2a2622")
VOIDWOOD = Mat("16121e", "241c32", "342a48", "463a60", "5c4e7a", out="0e0a14")
LACQUER = Mat("4a1418", "6e1c22", "922a2c", "b43c36", "d86850", out="34100f")
MOSS = Mat("1e3424", "2e4e2a", "4a6e34", "6a8e40", "94b258", out="15281e")


# ------------------------------------------------------------------ chests

GRADES = [
    # wood, bands, lock, lining
    (GREYWOOD, COPPER, IRON, RED),
    (DARKWOOD, IRON, IRON, RED),
    (LACQUER, GOLD, GOLD, PURPLE),
    (VOIDWOOD, PURPLE, GLOW, PURPLE),
]

# The chest: front 14..44, body rows 42..60, the lid 8 rows above it,
# a side plane 5 px wide rising 5 rows.
X0, X1, S, T = 11, 46, 5, 5
BODY_TOP, BOTTOM = 41, 60
LID_TOP = 32


def _body(cv, wood, band, seed):
    f = K.front(cv, X0, X1, BODY_TOP, BOTTOM)
    K.planks(cv, f, wood, n=3, seed=seed)
    sd = K.side(cv, X1, BODY_TOP, BOTTOM, S, T)
    K.side_planks(cv, sd, wood, X1, BODY_TOP, BOTTOM, S, T, n=3)
    # Straps over the front and round the side, corner caps, a foot rail.
    for x in (X0 + 3, X1 - 6):
        K.strap(cv, x, BODY_TOP, BOTTOM, 3, band, rivets=2)
    K.hstrap(cv, X0, X1, BOTTOM - 2, 2, band, clip=f)
    # A corner strap where front meets side.
    tint(cv, sd & (cv.XX < X1 + 1), band[2])
    return f | sd


def _lid_closed(cv, wood, band, lock, seed):
    # Front of the lid: a band of planks, curving back into the top.
    f = K.front(cv, X0, X1, LID_TOP + 3, BODY_TOP)
    K.planks(cv, f, wood, n=1, tone=2, seed=seed + 3, knots=0)
    # The rounded top: the lid's crown, seen from above, lit.
    crown = K.top(cv, X0, X1, LID_TOP + 3, S, T + 3)
    K.base(cv, crown, wood, 3)
    tint(cv, crown & (cv.YY >= LID_TOP + 1), wood[4])
    tint(cv, crown & (cv.YY < LID_TOP - 3), wood[2])
    sd = K.side(cv, X1, LID_TOP + 3, BODY_TOP, S, T)
    K.side_planks(cv, sd, wood, X1, LID_TOP + 3, BODY_TOP, S, T, n=1)
    # The lid's end: a rounded cap on the side plane.
    cap = K.side(cv, X1, LID_TOP - 1, LID_TOP + 3, S, T) & (cv.YY >= LID_TOP - 6)
    K.base(cv, cap, wood, 2, sep=False)
    for x in (X0 + 3, X1 - 6):
        K.strap(cv, x, LID_TOP - 2, BODY_TOP, 3, band, rivets=0, clip=f | crown)
        tint(cv, crown & (cv.XX >= x + (LID_TOP + 3 - cv.YY) * S / (T + 3)) & (cv.XX < x + 3 + (LID_TOP + 3 - cv.YY) * S / (T + 3)), band[3])
    # The seam where lid meets body: a dark line and a lit lip under it.
    hline(cv, X0, X1, BODY_TOP, wood[0])
    hline(cv, X0, X1, BODY_TOP + 1, wood[3])
    # The lock plate, hanging over the seam.
    plate = polym(cv, [(25, 36), (32, 36), (32, 45), (28.5, 48), (25, 45)])
    K.base(cv, plate, lock, 3)
    tint(cv, plate & (cv.XX >= 31), lock[1])
    tint(cv, plate & (cv.XX < 26), lock[4])
    px(cv, 28, 40, lock[0])
    vline(cv, 28, 41, 44, lock[0])


def _lid_open(cv, wood, band, lining, seed):
    # The lid thrown back: standing up behind the box, its lining toward us.
    y_hinge = BODY_TOP - T
    lid = rect(cv, X0 + S, y_hinge - 18, X1 + S, y_hinge + 1)
    K.planks(cv, lid, wood, n=4, vertical=False, tone=2, seed=seed + 5, knots=0)
    lin = rect(cv, X0 + S + 3, y_hinge - 15, X1 + S - 3, y_hinge - 1)
    tint(cv, lin, lining[2])
    tint(cv, lin & (cv.YY < y_hinge - 13), lining[1])
    tint(cv, lin & (cv.XX < X0 + S + 4), lining[3])
    for x in (X0 + S + 3, X1 + S - 6):
        K.strap(cv, x, y_hinge - 18, y_hinge - 15, 3, band, rivets=0)
    hline(cv, X0 + S, X1 + S, y_hinge - 18, wood[4])


def _hoard(cv, x0, x1, y0, y1, grade):
    """The open box: its dark inside, heaped with coins and a few gems."""
    inside = K.top(cv, X0 + 2, X1 - 1, BODY_TOP, S, T)
    K.base(cv, inside, D.Mat("140c08", "201410", "2e1e16", "3e2a1e", "4e3626", out="0e0806"), 1, sep=False)
    rnd = random.Random(7 + grade)
    for cx, cy, rx, ry in ((22, 39, 7, 3.6), (31, 37, 8, 4.2), (40, 38, 7, 3.6), (30, 40, 11, 2.8)):
        m = ell(cv, cx, cy, rx, ry)
        K.base(cv, m, GOLD, 3, sep=False)
        tint(cv, m & (cv.YY < cy - ry * 0.3), GOLD[4])
        tint(cv, m & (cv.YY > cy + ry * 0.5), GOLD[2])
    for _ in range(14):
        x, y = rnd.randint(15, 47), rnd.randint(34, 42)
        if cv.rgba[y, x, 3] >= 200 and tuple(cv.rgba[y, x]) in (tuple(GOLD[3]), tuple(GOLD[4]), tuple(GOLD[2])):
            px(cv, x, y, GOLD[1] if rnd.random() < 0.6 else GOLD[4])
    gems = [(25, 35, RED), (35, 34, GLOW), (30, 33, D.GREEN), (41, 36, BLUE)]
    for x, y, m in gems[:2 + grade]:
        px(cv, x, y, m[3])
        px(cv, x + 1, y, m[2])
        px(cv, x, y - 1, m[4])
    # Coins spilling over the lip.
    for x in (20, 37):
        px(cv, x, BODY_TOP + 1, GOLD[4])
        px(cv, x + 1, BODY_TOP + 1, GOLD[2])


def chest_frame(grade, open_lid):
    wood, band, lock, lining = GRADES[grade]
    cv = Canvas(64, 64, FOOT)
    D.shadow(cv, 20, ry=3.0)
    seed = 11 + grade * 3
    if open_lid:
        _lid_open(cv, wood, band, lining, seed)
        # The rim of the box, its back and side walls seen from above.
        rim = K.top(cv, X0, X1, BODY_TOP, S, T)
        K.base(cv, rim, wood, 3)
        _hoard(cv, X0, X1, BODY_TOP - T, BODY_TOP, grade)
        _body(cv, wood, band, seed)
        hline(cv, X0, X1, BODY_TOP, wood[4])
        plate = polym(cv, [(25, 41), (32, 41), (32, 47), (28.5, 49), (25, 47)])
        K.base(cv, plate, lock, 3)
        tint(cv, plate & (cv.XX >= 31), lock[1])
    else:
        _body(cv, wood, band, seed)
        _lid_closed(cv, wood, band, lock, seed)
        if grade == 2:
            px(cv, 28, 39, RED[4])
            px(cv, 29, 39, RED[3])
    D.squeeze(cv, D.TILE - 2)
    cv.outline()
    if grade == 3:
        for x, y in ((12, 30), (52, 24), (44, 14) if open_lid else (46, 28), (20, 22)):
            px(cv, x, y, GLOW[4])
    return cv.image()


# ------------------------------------------------------------------ wood pieces

def rail(cv, x0, x1, y, h, mat, seed=0):
    """A round rail lying across: lit along its top, grain, cut ends."""
    m = rect(cv, x0, y, x1, y + h)
    K.base(cv, m, mat, 2)
    tint(cv, m & (cv.YY < y + 1), mat[4])
    tint(cv, m & (cv.YY >= y + 1) & (cv.YY < y + 2), mat[3])
    tint(cv, m & (cv.YY >= y + h - 1), mat[1])
    rnd = random.Random(seed)
    for _ in range(max(1, (x1 - x0) // 8)):
        gx, gy = rnd.randint(x0 + 2, x1 - 5), y + rnd.randint(2, max(2, h - 2))
        hline(cv, gx, gx + rnd.randint(2, 4), gy, mat[1])
    return m


def vrail(cv, x, y0, y1, w, mat, seed=0):
    """A rail running away up the screen, seen end-on: a lit left flank."""
    m = rect(cv, x, y0, x + w, y1)
    K.base(cv, m, mat, 2)
    tint(cv, m & (cv.XX < x + 1), mat[4])
    tint(cv, m & (cv.XX >= x + 1) & (cv.XX < x + 2), mat[3])
    tint(cv, m & (cv.XX >= x + w - 1), mat[1])
    rnd = random.Random(seed)
    for _ in range(max(1, (y1 - y0) // 8)):
        gx, gy = x + rnd.randint(2, max(2, w - 2)), rnd.randint(y0 + 1, max(y0 + 1, y1 - 4))
        vline(cv, gx, gy, gy + rnd.randint(2, 4), mat[1])
    return m


def stake(cv, x, y0, y1, w, mat, seed=0):
    """A sharpened log: bark lit on the left, a pale cut point."""
    h = w * 0.9
    body = rect(cv, x - w / 2, y0 + h, x + w / 2, y1)
    point = polym(cv, [(x - w / 2, y0 + h), (x - 0.5, y0), (x + 0.5, y0), (x + w / 2 - 0.01, y0 + h)])
    K.round_post(cv, x, y0 + h, y1, w, mat, cap=False, seed=seed)
    K.base(cv, point, PALEWOOD, 3)
    tint(cv, point & (cv.XX >= x + 0.5), PALEWOOD[2])
    tint(cv, point & (cv.XX < x - w / 4), PALEWOOD[4])
    hline(cv, x - w / 2, x + w / 2, y0 + h, mat[1])
    return body | point


def rope(cv, x0, x1, y, mat=STRAW):
    """A lashing: two rows of twisted rope."""
    m = rect(cv, x0, y, x1, y + 3)
    K.base(cv, m, mat, 2)
    for x in range(int(x0), int(x1)):
        px(cv, x, y + (x % 3 == 0), mat[4])
        px(cv, x, y + 2, mat[1] if x % 3 else mat[3])
    return m


def fence(cv):
    D.shadow(cv, 21, ry=2.0, alpha=45)
    for i, y in enumerate((39, 50)):
        rail(cv, 10, 54, y, 5, WOOD, seed=3 + i)
    K.round_post(cv, CX, 30, 62, 9, WOOD, seed=5)
    for y in (41, 52):
        px(cv, 30, y, IRON[4])
        px(cv, 30, y + 1, IRON[1])


def fence_ns(cv):
    D.shadow(cv, 6, ry=2.0, alpha=45)
    vrail(cv, 30, 0, 52, 5, WOOD, seed=2)
    K.round_post(cv, CX, 30, 62, 9, WOOD, seed=5)
    px(cv, 30, 40, IRON[4])


def fence_post(cv):
    D.shadow(cv, 7, ry=2.0, alpha=45)
    for i, y in enumerate((39, 50)):
        rail(cv, 24, 41, y, 5, WOOD, seed=7 + i)
        K.log_end(cv, 24, y + 2.5, 1.6, 2.5, WOOD)
        K.log_end(cv, 41, y + 2.5, 1.6, 2.5, WOOD)
    K.round_post(cv, CX, 30, 62, 9, WOOD, seed=5)


def palisade(cv):
    D.shadow(cv, 21, ry=2.2, alpha=50)
    tops = [26, 21, 27, 22, 25]
    for i, x in enumerate((14, 23, 32, 41, 50)):
        stake(cv, x, tops[i], 62, 9, WOOD, seed=i)
    rope(cv, 10, 54, 44)


def palisade_ns(cv):
    D.shadow(cv, 7, ry=2.2, alpha=50)
    # Stakes one behind another up the screen to the tile's edge, each
    # point showing over the one in front of it.
    for k, top in enumerate((-20, -9, 2, 12)):
        stake(cv, CX + (1 if k % 2 else 0), top + (k % 2) * 2, 62 - (4 - k) * 9, 9, WOOD if k % 2 else DARKWOOD, seed=k)
    stake(cv, CX, 22, 62, 9, WOOD, seed=9)
    rope(cv, 27, 37, 44)


def palisade_post(cv):
    D.shadow(cv, 7, ry=2.2, alpha=50)
    stake(cv, CX, 10, 62, 11, WOOD, seed=3)
    rope(cv, 26, 39, 44)


def _leg(cv, x, y0, y1, w=3, mat=WOOD):
    m = rect(cv, x, y0, x + w, y1)
    K.base(cv, m, mat, 2)
    tint(cv, m & (cv.XX < x + 1), mat[3])
    tint(cv, m & (cv.XX >= x + w - 1), mat[1])
    tint(cv, m & (cv.YY >= y1 - 1), mat[1])
    return m


def slab(cv, x0, x1, y, t, h, s, mat, boards=0, seed=0):
    """A board or seat: a lit top t rows deep, a front edge h rows, and
    a narrow side plane s px wide."""
    tp = K.top(cv, x0, x1, y + t, s, t)
    if tp.any():
        K.top_face(cv, tp, mat, 3, lines=boards)
    f = K.front(cv, x0, x1, y + t, y + t + h)
    K.planks(cv, f, mat, n=1, tone=2, seed=seed, knots=0)
    if s:
        sd = K.side(cv, x1, y + t, y + t + h, s, t)
        K.base(cv, sd, mat, 1)
    return tp | f


def bench(cv):
    D.shadow(cv, 20)
    for x in (12, 48):
        _leg(cv, x + 3, 42, 58)
    rail(cv, 14, 51, 50, 3, WOOD, seed=2)
    for x in (12, 48):
        _leg(cv, x, 44, 61, w=4)
    slab(cv, 10, 52, 36, 5, 4, 3, WOOD, boards=2, seed=4)


def bench_n(cv):
    bench(cv)


def bench_e(cv):
    D.shadow(cv, 9)
    # Side-on: the seat runs up the screen, legs at both ends.
    for y in (30, 56):
        _leg(cv, 27, y - 8, y + 4 if y > 40 else y + 2)
        _leg(cv, 35, y - 8, y + 4 if y > 40 else y + 2)
    m = rect(cv, 25, 18, 40, 50)
    K.planks(cv, m, WOOD, n=2, vertical=True, tone=3, seed=6, knots=0)
    slab(cv, 25, 40, 46, 0, 4, 0, WOOD, seed=7)


def chair(cv):
    D.shadow(cv, 11)
    for x in (21, 41):
        K.round_post(cv, x + 1.5, 14, 46, 3, WOOD, cap=False, seed=x)
        K.log_end(cv, x + 1.5, 14, 1.5, 1.0, WOOD)
    for y in (18, 25, 32):
        rail(cv, 22, 42, y, 4, WOOD, seed=y)
    for x in (21, 41):
        _leg(cv, x, 48, 61)
    slab(cv, 19, 43, 39, 5, 4, 3, WOOD, boards=1, seed=8)


def chair_n(cv):
    D.shadow(cv, 11)
    for x in (21, 41):
        _leg(cv, x, 48, 61)
    slab(cv, 19, 43, 37, 5, 4, 3, WOOD, boards=1, seed=8)
    # The backrest nearest: two posts and three slats over the seat.
    for x in (21, 42):
        K.round_post(cv, x + 1, 12, 61, 3, WOOD, cap=False, seed=x)
        K.log_end(cv, x + 1, 12, 1.5, 1.0, WOOD)
    for y in (16, 23, 30):
        rail(cv, 22, 42, y, 4, WOOD, seed=y + 1)


def chair_e(cv):
    D.shadow(cv, 9)
    for x in (26, 38):
        _leg(cv, x, 47, 61)
    slab(cv, 25, 41, 39, 4, 5, 0, WOOD, seed=9)
    # The backrest at its west edge, seen side-on: one post and slat ends.
    K.round_post(cv, 26, 12, 61, 4, WOOD, cap=False, seed=3)
    K.log_end(cv, 26, 12, 2, 1.2, WOOD)
    for y in (16, 23, 30):
        m = rect(cv, 24, y, 28, y + 4)
        K.base(cv, m, WOOD, 3, sep=False)
        tint(cv, m & (cv.YY < y + 1), WOOD[4])
        tint(cv, m & (cv.YY >= y + 3), WOOD[1])


WOODEN = {"fence": fence, "palisade": palisade, "bench": bench, "chair": chair}
TURNED = {"fence_ns": fence_ns, "fence_post": fence_post, "palisade_ns": palisade_ns, "palisade_post": palisade_post,
          "bench_n": bench_n, "bench_e": bench_e, "chair_n": chair_n, "chair_e": chair_e}


# ------------------------------------------------------------------ props.png

def _flame(cv, x, base, h, w):
    D.still_flame(cv, x, base, h, w)


def block(cv, x0, x1, y0, t, h, s, mat, kind="stone", seed=0, moss=None, course=5, brick=8):
    """A solid block: lit top, front (stone courses or planks), side plane."""
    tp = K.top(cv, x0, x1, y0 + t, s, t)
    if tp.any():
        K.top_face(cv, tp, mat, 3)
    f = K.front(cv, x0, x1, y0 + t, y0 + t + h)
    if kind == "stone":
        K.stones(cv, f, mat, course=course, block=brick, seed=seed, moss=moss)
    elif kind == "plain":
        K.base(cv, f, mat, 2)
        tint(cv, f & (cv.XX < x0 + 1), mat[3])
        tint(cv, f & (cv.YY >= y0 + t + h - 1), mat[1])
    else:
        K.planks(cv, f, mat, n=max(1, h // 5), seed=seed)
    if s:
        sd = K.side(cv, x1, y0 + t, y0 + t + h, s, t)
        if kind == "stone":
            K.side_planks(cv, sd, mat, x1, y0 + t, y0 + t + h, s, t, n=max(1, h // course), tone=1)
        else:
            K.base(cv, sd, mat, 1)
    return tp | f


def column(cv, cx, y0, y1, rx, mat, flutes=3):
    """A round shaft: lit left, shaded right, fluted."""
    m = rect(cv, cx - rx, y0, cx + rx, y1)
    D.separate(cv, m, mat[0])
    u = (cv.XX - cx) / rx
    t = np.where(u < -0.7, 3, np.where(u < -0.25, 4, np.where(u < 0.3, 3, np.where(u < 0.7, 2, 1))))
    cv.shaded(m, t.astype(int), mat.r, mat.out)
    for k in range(flutes):
        x = cx - rx + (k + 1) * 2 * rx / (flutes + 1)
        tint(cv, m & (np.abs(cv.XX - 0.5 - x) < 0.5), mat[max(1, int(t[int(y0) + 1, int(x)]) - 1)])
    return m


def pillar(cv):
    D.shadow(cv, 15)
    block(cv, 15, 45, 50, 3, 8, 3, STONE, seed=1, moss=MOSS, course=4, brick=10)
    column(cv, 30, 13, 53, 9, STONE)
    block(cv, 16, 44, 5, 3, 5, 3, STONE, kind="plain")
    # A crack and moss.
    vline(cv, 34, 20, 27, STONE[0])
    vline(cv, 35, 27, 32, STONE[0])
    px(cv, 33, 26, STONE[4])
    for x, y in ((21, 52), (23, 53), (40, 8)):
        D.bump(cv, x, y, 2.6, 1.6, MOSS, sep=False)


def wall(cv):
    D.shadow(cv, 21)
    block(cv, 10, 51, 26, 6, 28, 3, STONE, seed=4, moss=MOSS, course=6, brick=11)
    D.bump(cv, 45, 57, 3, 1.8, MOSS, sep=False)


def altar(cv):
    D.shadow(cv, 21)
    block(cv, 12, 49, 30, 6, 30, 3, STONE, seed=6, course=6, brick=10)
    # A red runner draped over the front, gold-edged.
    run = rect(cv, 17, 36, 44, 52) | polym(cv, [(17, 52), (44, 52), (30.5, 58)])
    K.cloth(cv, run, RED, folds=2, tone=2)
    tint(cv, run & (cv.YY < 37), RED[4])
    edge = run & ~(rect(cv, 18, 36, 43, 51) | polym(cv, [(18.5, 51), (42.5, 51), (30.5, 56.5)]))
    tint(cv, edge & (cv.YY > 37), GOLD[3])
    tint(cv, polym(cv, [(27, 42), (34, 42), (30.5, 48)]), GOLD[3])
    px(cv, 30, 43, GOLD[4])
    # The bowl for the flame, its lip at row 29.
    cup = polym(cv, [(26, 29), (38, 29), (36, 34), (28, 34)])
    K.base(cv, cup, GOLD, 2)
    tint(cv, cup & (cv.XX < 30), GOLD[3])
    hline(cv, 26, 38, 29, GOLD[4])
    tint(cv, ell(cv, CX, 29, 5, 1), D.DARKSTONE[1])
    K.base(cv, rect(cv, 29, 34, 35, 36), GOLD, 1)
    for x in (17, 45):
        c = rect(cv, x - 1, 29, x + 2, 36)
        K.base(cv, c, WAX, 3)
        tint(cv, c & (cv.XX < x), WAX[4])
        px(cv, x, 28, D.DARKWOOD[1])
    _flame(cv, 32, 28, 12, 7)


def ladder(cv):
    for x in (18, 44):
        vrail(cv, x, 1, 63, 4, WOOD, seed=x)
    for y in range(6, 62, 8):
        rail(cv, 22, 44, y, 3, WOOD, seed=y)
        px(cv, 19, y + 1, IRON[4])
        px(cv, 45, y + 1, IRON[4])


def art_table(cv):
    # A work table with a hammer and a stone on it.
    D.shadow(cv, 20)
    for x in (13, 46):
        _leg(cv, x + 3, 38, 56)
    rail(cv, 16, 49, 50, 3, WOOD, seed=3)
    for x in (13, 46):
        _leg(cv, x, 38, 61, w=4)
    slab(cv, 10, 51, 25, 9, 5, 3, WOOD, boards=3, seed=5)
    # Hammer: handle and iron head; a whetstone.
    m = rect(cv, 17, 29, 31, 31)
    K.base(cv, m, PALEWOOD, 3)
    tint(cv, m & (cv.YY >= 30), PALEWOOD[2])
    head = rect(cv, 29, 26, 34, 32)
    K.base(cv, head, IRON, 2)
    tint(cv, head & (cv.XX < 30), IRON[4])
    tint(cv, head & (cv.XX >= 33), IRON[1])
    D.bump(cv, 42, 30, 4, 2.6, STONE)


def bed(cv):
    D.shadow(cv, 21)
    # Headboard: planks between two posts with round caps.
    hb = rect(cv, 12, 20, 50, 31)
    K.planks(cv, hb, WOOD, n=2, seed=3)
    for x in (12, 49):
        K.round_post(cv, x, 17, 34, 4, WOOD, cap=False, seed=x)
        D.bump(cv, x, 17, 2.6, 2.2, WOOD)
    # Mattress, pillow, blanket.
    mt = rect(cv, 13, 29, 50, 53)
    K.base(cv, mt, CLOTH, 4)
    tint(cv, mt & (cv.XX >= 48), CLOTH[2])
    D.bump(cv, 31, 33, 13, 3.6, CLOTH)
    tint(cv, ell(cv, 27, 32, 6, 1.4), CLOTH[4])
    bl = rect(cv, 13, 38, 50, 53)
    K.cloth(cv, bl, RED, folds=2, tone=2, hem=False)
    hline(cv, 13, 50, 38, RED[4])
    hline(cv, 13, 50, 39, CLOTH[4])
    hline(cv, 13, 50, 40, RED[3])
    for y in (45, 46):
        tint(cv, bl & (cv.YY >= y) & (cv.YY < y + 1), GOLD[2] if y == 45 else RED[1])
    # Footboard, nearest us.
    slab(cv, 11, 50, 49, 2, 7, 2, WOOD, seed=8)
    for x in (11, 47):
        _leg(cv, x, 58, 62, w=3)


def door(cv):
    D.shadow(cv, 21)
    frame = block(cv, 11, 50, 4, 3, 57, 3, STONE, seed=9, course=7, brick=9)
    _ = frame
    d = polym(cv, [(17, 61), (17, 19), (21, 13), (40, 13), (44, 19), (44, 61)])
    K.planks(cv, d, WOOD, n=4, vertical=True, seed=4)
    # Deep reveal round the door; iron bands with rivets; a ring.
    reveal = polym(cv, [(15, 61), (15, 18), (20, 11), (41, 11), (46, 18), (46, 61)]) & ~d
    tint(cv, reveal, STONE[0])
    tint(cv, reveal & (cv.XX >= 44), STONE[1])
    for y in (23, 49):
        K.hstrap(cv, 17, 44, y, 3, IRON, clip=d, rivets=4)
    ring = ell(cv, 39, 37, 2.6, 2.6) & ~ell(cv, 39, 37, 1.3, 1.3)
    tint(cv, ring, GOLD[3])
    px(cv, 38, 35, GOLD[4])
    # A worn step.
    st = rect(cv, 13, 61, 48, 63)
    K.base(cv, st, PALESTONE, 3)
    hline(cv, 13, 48, 61, PALESTONE[4])


def campfire(cv):
    # A ring of stones and crossed logs; the flame's base at (32, 50).
    ring = [(CX + 16 * math.cos(math.tau * k / 9), 52 + 6.5 * math.sin(math.tau * k / 9), k) for k in range(9)]
    for x, y, k in ring:
        if y < 52:
            D.bump(cv, x, y, 3.8 - (k % 2) * 0.6, 2.6, STONE if k % 3 else PALESTONE)
    ash = ell(cv, CX, 52, 12.5, 4.6)
    K.base(cv, ash, D.Mat("2a2420", "3e3430", "564a42", "6e6258", "8a7e72", out="1e1814"), 2, sep=False)
    for a, b in (((19, 55), (43, 47)), ((45, 55), (21, 47)), ((25, 58), (40, 50))):
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 20)]
        D.tube(cv, pts, 3.2, 3.2, WOOD.r, WOOD.out)
        K.log_end(cv, a[0], a[1], 2.6, 2.6, WOOD)
    for x, y in ((28, 52), (35, 51), (31, 49), (38, 53)):
        px(cv, x, y, D.C("c84a1e"))
        px(cv, x + 1, y, D.C("6a2410"))
    for x, y, k in ring:
        if y >= 52:
            D.bump(cv, x, y, 3.8 - (k % 2) * 0.6, 2.6, STONE if k % 3 else PALESTONE)


def totem(cv):
    D.shadow(cv, 10)
    K.round_post(cv, CX, 26, 61, 6, D.DARKWOOD, cap=False, seed=2)
    for y in (36, 48):
        rope(cv, 29, 36, y)
    rag = polym(cv, [(24, 30), (40, 30), (38, 45), (35, 40), (32, 47), (29, 40), (26, 45)])
    K.cloth(cv, rag, RED, folds=2, tone=2)
    hline(cv, 24, 40, 30, RED[4])
    for sd in (-1, 1):
        D.tube(cv, D.bezier([(CX + sd * 7, 14), (CX + sd * 15, 12), (CX + sd * 17, 3)], 18), 4, 1.4, BONE.r, BONE.out)
    D.bump(cv, CX, 16, 9, 8, BONE)
    jaw = rect(cv, 26, 20, 39, 27)
    K.base(cv, jaw, BONE, 2)
    tint(cv, jaw & (cv.XX < 28), BONE[3])
    for x in (26, 34):
        tint(cv, ell(cv, x + 2.5, 16, 2.4, 2.4), RED[0])
        px(cv, x + 2, 16, GOLD[4])
    for x in (29, 32, 35):
        vline(cv, x, 23, 27, BONE[0])
    px(cv, 28, 11, BONE[4])
    px(cv, 29, 10, BONE[4])


ART = {"PILLAR": pillar, "WALL": wall, "ALTAR": altar, "LADDER": ladder, "TABLE": art_table, "BED": bed,
       "DOOR": door, "CAMPFIRE": campfire, "TOTEM": totem}


# ------------------------------------------------------------------ props that burn
# Flames sit where tools/generate_fire_props.py lights them.

def brazier(cv):
    D.shadow(cv, 14)
    # Three iron legs with curled feet; a wide bowl, rim at row 29.
    for x0, x1 in ((22, 16), (42, 48), (32, 32)):
        for k in range(26):
            x = x0 + (x1 - x0) * k / 25
            px(cv, x, 34 + k, IRON[1])
            px(cv, x + 1, 34 + k, IRON[3] if x1 <= x0 else IRON[2])
        px(cv, x1 - 1 if x1 < x0 else x1 + 1, 59, IRON[2])
    bowl = polym(cv, [(16, 29), (48, 29), (44, 37), (38, 40), (26, 40), (20, 37)])
    K.base(cv, bowl, IRON, 2)
    tint(cv, bowl & (cv.XX < 25), IRON[3])
    tint(cv, bowl & (cv.XX < 21), IRON[4])
    tint(cv, bowl & (cv.XX > 40), IRON[1])
    K.hstrap(cv, 17, 47, 32, 2, COPPER, clip=bowl, rivets=5)
    coal = ell(cv, CX, 29, 16, 3.2)
    K.base(cv, coal, D.DARKSTONE, 1)
    for x, y in ((24, 29), (30, 28), (36, 30), (40, 28), (28, 30), (33, 29)):
        px(cv, x, y, D.C("b03a16"))
        px(cv, x + 1, y, D.C("5a1e10"))
    rim = coal & ~ell(cv, CX, 29, 14.8, 2.2)
    tint(cv, rim, IRON[3])
    tint(cv, rim & (cv.YY >= 29), IRON[2])
    tint(cv, rim & (cv.XX < 24) & (cv.YY < 29), IRON[4])
    for x in (24, 32, 40):
        _flame(cv, x, 30, 12 if x == 32 else 7, 9 if x == 32 else 6)


def lantern(cv):
    D.shadow(cv, 8)
    K.round_post(cv, CX, 30, 62, 5, D.DARKWOOD, cap=False, seed=1)
    K.base(cv, rect(cv, 28, 54, 37, 62), D.DARKWOOD, 2)
    tint(cv, rect(cv, 28, 54, 29, 62), D.DARKWOOD[3])
    # Iron cap with a ring, glass box 26..38 x 13..26, a base.
    K.base(cv, ell(cv, 32, 4, 2.2, 2.2) & ~ell(cv, 32, 4, 1, 1), IRON, 3)
    cap = polym(cv, [(24, 13), (32, 6), (40, 13)])
    K.base(cv, cap, IRON, 2)
    tint(cv, cap & (cv.XX < 31), IRON[3])
    hline(cv, 24, 40, 13, IRON[4])
    glass = rect(cv, 26, 14, 39, 27)
    K.base(cv, glass, GOLD, 1)
    tint(cv, rect(cv, 27, 15, 38, 26), D.C("6a5432"))
    tint(cv, rect(cv, 27, 15, 32, 26), D.C("7e6640"))
    for x, y in ((28, 16), (28, 17), (29, 16), (34, 18)):
        px(cv, x, y, D.C("d8c8a0"))
    for x in (26, 32, 38):
        vline(cv, x, 14, 27, IRON[2] if x == 26 else IRON[1])
    K.base(cv, rect(cv, 25, 27, 40, 30), IRON, 2)
    hline(cv, 25, 40, 27, IRON[4])
    tint(cv, rect(cv, 31, 22, 34, 26), WAX[3])
    px(cv, 31, 22, WAX[4])
    _flame(cv, 32, 24, 7, 4)


def candles(cv):
    D.shadow(cv, 15, ry=2)
    dish = ell(cv, CX, 56, 15, 4)
    K.base(cv, dish, COPPER, 2)
    tint(cv, ell(cv, CX, 55, 13, 2.8), COPPER[3])
    tint(cv, ell(cv, CX - 4, 54.5, 6, 1.2), COPPER[4])
    for x in (20, 44):
        px(cv, x, 56, WAX[3])
        px(cv, x + 1, 56, WAX[4])
    # Four candles, their wicks where the game lights them; wax runs.
    for x, top, w in ((31, 34, 5), (24, 40, 5), (38, 42, 5), (28, 45, 4)):
        body = rect(cv, x - w // 2, top, x - w // 2 + w, 56) | ell(cv, x, top, w / 2, 1.2)
        K.base(cv, body, WAX, 3)
        vline(cv, x - w // 2, top, 56, WAX[4])
        vline(cv, x - w // 2 + w - 1, top, 56, WAX[1])
        tint(cv, ell(cv, x, top, w / 2 - 0.5, 0.8), WAX[2])
        vline(cv, x - w // 2 + 1, top + 1, top + 5, WAX[4])
        px(cv, x + 1, top + 2, WAX[4])
        px(cv, x + 1, top + 3, WAX[4])
        px(cv, x, top - 1, D.DARKWOOD[1])
        _flame(cv, x, top - 1, 6, 4)


def torch(cv):
    D.shadow(cv, 6)
    K.round_post(cv, CX, 26, 62, 4, WOOD, cap=False, seed=4)
    # The head: cloth wrapped round the top, burnt dark at row 21.
    head = rect(cv, 28, 21, 37, 31) | ell(cv, 32.5, 21, 4.5, 1.6)
    K.base(cv, head, CLOTH, 2)
    for y in (23, 26, 29):
        hline(cv, 28, 37, y, CLOTH[1])
        hline(cv, 28, 37, y + 1, CLOTH[3])
    tint(cv, head & (cv.XX < 29), CLOTH[4])
    tint(cv, head & (cv.XX >= 36), CLOTH[1])
    tint(cv, ell(cv, 32.5, 21, 4.0, 1.2), D.DARKSTONE[1])
    rope(cv, 29, 36, 31)
    _flame(cv, 32, 21, 13, 8)


def wall_torch(cv):
    # A torch in an iron sconce on a wall: the cup's lip at row 16.
    plate = polym(cv, [(27, 30), (38, 30), (39, 40), (32.5, 45), (26, 40)])
    K.base(cv, plate, IRON, 2)
    tint(cv, plate & (cv.XX < 29), IRON[3])
    tint(cv, plate & (cv.XX > 36), IRON[1])
    for x, y in ((29, 33), (36, 33), (32, 41)):
        px(cv, x, y, IRON[4])
    stick = polym(cv, [(30, 21), (35, 21), (34, 34), (31, 34)])
    K.base(cv, stick, WOOD, 2)
    tint(cv, stick & (cv.XX < 32), WOOD[3])
    K.hstrap(cv, 29, 36, 30, 2, IRON)
    cup = polym(cv, [(27, 16), (38, 16), (36, 22), (29, 22)])
    K.base(cv, cup, IRON, 2)
    tint(cv, cup & (cv.XX < 31), IRON[3])
    hline(cv, 27, 38, 16, IRON[4])
    tint(cv, ell(cv, 32.5, 16, 4.5, 1.2), CLOTH[1])
    _flame(cv, 32, 15, 11, 7)


def fireplace(cv):
    D.shadow(cv, 21)
    # A stone hearth: mantel at row 20 with two candles (x 16 and 50), the
    # opening 18..46 x 40..60 holding logs on ash.
    block(cv, 10, 52, 20, 4, 41, 2, STONE, seed=12, course=6, brick=10)
    hole = polym(cv, [(18, 61), (18, 44), (22, 39), (42, 39), (46, 44), (46, 61)])
    cv.rgba[hole] = D.DARKSTONE[0]
    tint(cv, hole & (cv.YY > 57), D.C("3e3430"))
    tint(cv, hole & (cv.YY < 45) & (cv.XX < 24), D.DARKSTONE[1])
    arch = polym(cv, [(16, 61), (16, 43), (21, 37), (43, 37), (48, 43), (48, 61)]) & ~hole
    K.base(cv, arch, PALESTONE, 3, sep=False)
    tint(cv, arch & (cv.XX < 18), PALESTONE[4])
    tint(cv, arch & (cv.XX >= 46), PALESTONE[2])
    K.base(cv, polym(cv, [(29, 36), (35, 36), (34, 40), (30, 40)]), PALESTONE, 4, sep=False)
    for x, y in ((26, 57), (38, 57)):
        D.tube(cv, [(x - 5, y), (x + 5, y - 1)], 2.2, 2.2, WOOD.r, WOOD.out)
        K.log_end(cv, x - 5, y, 2, 2, WOOD)
    # Mantel: a pale slab with a lit top.
    slab(cv, 8, 54, 14, 3, 4, 2, PALESTONE, seed=3)
    for x in (16, 50):
        c = rect(cv, x - 1, 15, x + 2, 20)
        K.base(cv, c, WAX, 3)
        tint(cv, c & (cv.XX < x), WAX[4])
        px(cv, x, 14, D.DARKWOOD[1])
        _flame(cv, x, 14, 5, 3)
    if D.LIT:
        _flame(cv, 32, 57, 16, 18)


FIRE = {"brazier": brazier, "lantern": lantern, "candles": candles, "torch": torch, "wall_torch": wall_torch, "fireplace": fireplace}


# ------------------------------------------------------------------ banners
# Their cloth lies in the boxes decor_own.banner_frames() stirs.

def banner(cv):
    D.shadow(cv, 6)
    K.round_post(cv, CX, 6, 62, 4, D.DARKWOOD, cap=False, seed=6)
    bar = rect(cv, 20, 7, 45, 10)
    K.base(cv, bar, D.DARKWOOD, 3)
    hline(cv, 20, 45, 7, D.DARKWOOD[4])
    for x in (20, 44):
        D.bump(cv, x, 8.5, 1.6, 1.6, GOLD, sep=False)
    cl = polym(cv, [(22, 10), (43, 10), (43, 38), (32.5, 44), (22, 38)])
    K.cloth(cv, cl, RED, folds=2, tone=2, phase=0.15)
    inner = polym(cv, [(24, 11), (41, 11), (41, 37), (32.5, 42), (24, 37)])
    tint(cv, cl & ~inner & (cv.YY > 10), GOLD[2])
    tint(cv, cl & ~inner & (cv.YY > 10) & (cv.XX < 26), GOLD[3])
    tri = polym(cv, [(26, 18), (39, 18), (32.5, 31)])
    tint(cv, tri, GOLD[3])
    tint(cv, tri & (cv.YY > 25), GOLD[2])
    tint(cv, polym(cv, [(29, 20), (36, 20), (32.5, 26)]), RED[1])
    D.bump(cv, 32, 4, 2.4, 2.4, GOLD)
    px(cv, 31, 3, GOLD[4])


def elf_hanging(cv):
    rod = rect(cv, 12, 5, 53, 8)
    K.base(cv, rod, D.SILK, 3)
    hline(cv, 12, 53, 5, D.SILK[4])
    for x in (12, 52):
        D.bump(cv, x, 6.5, 2.2, 2.2, GOLD, sep=False)
    cl = polym(cv, [(16, 8), (48, 8), (48, 50), (40, 54), (32, 50), (24, 54), (16, 50)])
    K.cloth(cv, cl, GREEN, folds=2, tone=1, phase=0.1)
    inner = polym(cv, [(18, 10), (46, 10), (46, 48), (40, 51), (32, 47), (24, 51), (18, 48)])
    tint(cv, cl & ~inner, GOLD[2])
    tint(cv, cl & ~inner & (cv.XX < 20), GOLD[3])
    # The tree of the woods, and the moon.
    tint(cv, rect(cv, 30, 30, 35, 44), GOLD[1])
    tint(cv, rect(cv, 31, 30, 34, 44), PALEWOOD[3])
    tint(cv, rect(cv, 33, 30, 34, 44), PALEWOOD[2])
    tint(cv, rect(cv, 28, 43, 37, 44), PALEWOOD[2])
    crown = ell(cv, 32.5, 24, 9, 8)
    tint(cv, crown, GOLD[1])
    inner_c = ell(cv, 32.5, 24, 8, 7)
    tint(cv, inner_c, LEAF[3])
    tint(cv, inner_c & (cv.YY > 27), LEAF[2])
    tint(cv, ell(cv, 30, 21, 4.5, 3.5), LEAF[4])
    tint(cv, ell(cv, 41, 14, 3, 3) & ~ell(cv, 42.5, 13, 3, 3), CLOTH[4])
    for x, y in ((22, 16), (25, 40), (42, 36)):
        px(cv, x, y, GOLD[3])


BANNERS = {"banner": banner, "elf_hanging": elf_hanging}


# ------------------------------------------------------------------ preview

def _sheet(images, labels, zoom):
    per = 8
    rows = (len(images) + per - 1) // per
    sheet = Image.new("RGBA", (per * 66, rows * 78), (76, 102, 62, 255))
    d = ImageDraw.Draw(sheet)
    for i, (img, n) in enumerate(zip(images, labels)):
        x, y = (i % per) * 66, (i // per) * 78
        sheet.alpha_composite(img, (x, y + 12))
        d.text((x + 2, y), n[:11], fill=(255, 255, 255, 255))
        d.line((x + 10, y + 75, x + 53, y + 75), fill=(255, 220, 120, 255))
    return sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST)


def preview(out, what, zoom=4):
    images, labels = [], []
    for w in what:
        if w == "chests":
            for g in range(4):
                for o in (False, True):
                    images.append(chest_frame(g, o))
                    labels.append(f"chest{g}{'o' if o else ''}")
        elif w == "turned":
            for n in list(WOODEN) + list(TURNED):
                images.append(picture(n))
                labels.append(n)
        elif w == "art":
            for n in ["PILLAR", "WALL", "CHEST", "CHEST_OPEN", "ALTAR", "LADDER", "TABLE", "BED", "DOOR", "CAMPFIRE", "TOTEM"]:
                images.append(D.art_picture(n))
                labels.append(n.lower())
        elif w == "fire":
            for n in list(FIRE) + list(BANNERS):
                images.append(picture(n))
                labels.append(n)
        elif w in PIECES:
            images.append(picture(w))
            labels.append(w)
    _sheet(images, labels, zoom).save(out)


PIECES = {}
PIECES.update(WOODEN)
PIECES.update(TURNED)
PIECES.update(FIRE)
PIECES.update(BANNERS)


def picture(name):
    return D.picture(name)


# Hand decor_own these drawings: its sheet writers, squeeze and outline
# rules stay as they were.
D.chest_frame = chest_frame
D.PROPS.update(PIECES)
D.ART.update(ART)


if __name__ == "__main__":
    args = sys.argv[1:]
    zoom = 4
    if "--zoom" in args:
        i = args.index("--zoom")
        zoom = int(args[i + 1])
        args = args[:i] + args[i + 2:]
    if args and args[0] == "--preview":
        preview(args[1], args[2:] or ["chests"], zoom)
