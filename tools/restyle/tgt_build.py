"""The cottage, the ruined arch and the props of the target look."""
import math

import numpy as np

from tgt_common import (Canvas, rnd, rgb, tones, disc, poly, line_mask, shifted, put, tube,
                        OUT, GROUND, BARK, GREYBARK, SHINGLE, MOSS, STONE, WALL, WOOD, GLOW, BANNER, IRON,
                        CAP, SMOKE)


def _courses(cv, region, x0, x1, y0, y1, ramp, seed, h=5, wmin=6, wmax=10, base=3, mat=2, joint=None):
    """Stone in courses: each stone lit on its top-left, a dark joint."""
    yy, xx = np.mgrid[0:cv.h, 0:cv.w]
    cv.fill(region, joint or ramp[1], mat)
    y, row = y0, 0
    while y < y1:
        x = x0 - (row % 2) * (wmin // 2) - 2
        k = 0
        while x < x1:
            w_ = wmin + int(rnd("cw", seed, row, k) * (wmax - wmin + 1))
            m = region & (yy >= y) & (yy < y + h - 1) & (xx >= x) & (xx < x + w_ - 1)
            if m.any():
                t = tones(m, light=1, shade=1)
                b = base + (1 if rnd("cc", seed, row, k) > 0.6 else 0) - (1 if rnd("cd", seed, row, k) > 0.85 else 0)
                for ti, off in ((1, -1), (2, 0), (3, 1)):
                    cv.fill(m & (t == ti), ramp[max(0, min(len(ramp) - 1, b + off))], mat)
            x += w_
            k += 1
        y += h
        row += 1


def _emblem(cv, cx, cy, big=True):
    for dx, dy in ((0, 0), (0, -1), (0, -2), (0, -3), (0, 1), (0, 2), (0, 3), (-1, 0), (-2, 0), (-3, 0), (1, 0),
                   (2, 0), (3, 0), (-2, -2), (2, -2), (-2, 2), (2, 2), (-1, -1), (1, 1), (1, -1), (-1, 1)):
        if not big and (abs(dx) == 3 or abs(dy) == 3):
            continue
        put(cv, cx + dx, cy + dy, "d8d0cc" if abs(dx) + abs(dy) < 3 else "a89a98")
    for dx, dy in ((-3, -1), (-3, 1), (3, -1), (3, 1), (-1, -3), (1, -3), (-1, 3), (1, 3)):
        if big:
            put(cv, cx + dx, cy + dy, "8a7a78")


def banner(cv, l, r, t, b):
    yy, xx = np.mgrid[0:cv.h, 0:cv.w]
    ban = poly(cv.w, cv.h, [(l, t), (r, t), (r, b), ((l + r) / 2, b - 6), (l, b)])
    cv.paint(ban, BANNER, light=1, shade=2, mat=9)
    cv.fill(ban & (xx == l + 1) & (yy > t + 2), BANNER[4], 9)
    cv.fill(ban & ((yy - t) % 9 == 8) & (xx > l + 2), BANNER[2], 9)
    _emblem(cv, (l + r) // 2, t + (b - t) * 0.42)
    rod = (yy >= t - 2) & (yy < t) & (xx >= l - 2) & (xx < r + 2)
    cv.paint(rod, WOOD, light=1, shade=0, mat=4)


def house():
    """Stone cottage: warm stone walls between timber posts, a double door
    under a front gable, a glowing six-pane window, a wall lantern, a dark
    shingle roof with an upturned ridge, moss draping from the left, a stone
    chimney and a red banner. 132 x 112, ground row 106."""
    Wd, Hh, G = 132, 112, 106
    cv = Canvas(Wd, Hh)
    yy, xx = np.mgrid[0:Hh, 0:Wd]
    L, R, WT = 14, 115, 66
    wall = (yy >= WT) & (yy < G) & (xx >= L) & (xx < R)
    _courses(cv, wall, L, R, WT, G - 6, WALL, 1, h=5, wmin=5, wmax=9, base=3)
    found = (yy >= G - 6) & (yy < G) & (xx >= L - 1) & (xx < R + 1)
    _courses(cv, found, L - 1, R + 1, G - 6, G, STONE, 2, h=6, wmin=8, wmax=12, base=3)
    for x0 in (L, R - 4):                                # corner posts
        cv.paint(wall & (xx >= x0) & (xx < x0 + 4) & (yy < G - 6), WOOD, light=1, shade=1, mat=4)
    # door under the gable: rounded top, planks, iron straps
    dl, dr, dt = 37, 56, 75
    door = (yy >= dt) & (yy < G - 1) & (xx >= dl) & (xx < dr) & \
        (((xx + 0.5 - (dl + dr) / 2) / ((dr - dl) / 2)) ** 2 + ((yy + 0.5 - (dt + 5)) / 5) ** 2 < 1.0) | \
        ((yy >= dt + 5) & (yy < G - 1) & (xx >= dl) & (xx < dr))
    frame = shifted(door, 2, 0) | shifted(door, -2, 0) | shifted(door, 0, 2)
    frame = (frame | shifted(door, 0, 1) | shifted(door, 1, 0) | shifted(door, -1, 0)) & ~door & (yy < G)
    cv.paint(frame, WOOD, light=1, shade=1, mat=4)
    cv.fill(door, WOOD[4], 4)
    cv.fill(door & (xx < dl + 4), WOOD[5], 4)
    cv.fill(door & ((xx - dl) % 4 == 3), WOOD[2], 4)
    cv.fill(door & (xx == (dl + dr) // 2), WOOD[1], 4)
    cv.fill(door & (yy >= G - 4), WOOD[3], 4)
    for y0 in (dt + 8, G - 9):
        cv.fill(door & (yy == y0), IRON[3], 5)
        cv.fill(door & (yy == y0 + 1), IRON[1], 5)
    for x0 in ((dl + dr) // 2 - 3, (dl + dr) // 2 + 2):
        put(cv, x0, G - 17, IRON[4])
        put(cv, x0, G - 16, IRON[2])
    step = poly(Wd, Hh, [(dl - 3, G - 1), (dr + 3, G - 1), (dr + 4, G + 3), (dl - 4, G + 3)])
    cv.paint(step, STONE, light=1, shade=1, mat=2)
    # window: six warm panes in a heavy frame, a sill
    wl, wr, wt, wb = 67, 93, 74, 91
    win = (yy >= wt) & (yy < wb) & (xx >= wl) & (xx < wr)
    cv.fill(win, GLOW[3], 6)
    cv.fill(win & (yy < wt + 5), GLOW[4], 6)
    cv.fill(win & (xx < wl + 9) & (yy < wt + 4), GLOW[5], 6)
    cv.fill(win & (yy >= wb - 3), GLOW[2], 6)
    cv.fill(win & (xx >= wr - 4) & (yy >= wb - 6), GLOW[2], 6)
    cv.fill(win & (((xx - wl) % 9 == 8) | (yy == (wt + wb) // 2)), WOOD[3], 4)
    wf = (yy >= wt - 2) & (yy < wb + 1) & (xx >= wl - 2) & (xx < wr + 2) & ~win
    cv.paint(wf, WOOD, light=1, shade=1, mat=4)
    sill = (yy >= wb + 1) & (yy < wb + 3) & (xx >= wl - 4) & (xx < wr + 4)
    cv.paint(sill, WOOD, light=1, shade=1, mat=4)
    # wall lantern
    cv.rows("""
    .ii.
    iYyi
    iyyi
    iooi
    .ii.
    """, 25, 80, {"i": IRON[2], "y": GLOW[4], "Y": GLOW[5], "o": GLOW[3]}, 5)
    put(cv, 26, 79, IRON[3])
    put(cv, 27, 78, IRON[2])
    # roof: rows of shingles, each row lit along its lower edge
    RT, RB = 19, 69
    roof = poly(Wd, Hh, [(16, RT), (113, RT), (122, RB - 3), (120, RB), (10, RB), (8, RB - 3)])
    cv.fill(roof, SHINGLE[1], 7)
    y, row = RT + 1, 0
    while y < RB:
        x = 6 - (row % 2) * 3
        k = 0
        while x < 124:
            w_ = 5 + int(rnd("shw", row, k) * 4)
            m = roof & (yy >= y) & (yy < y + 5) & (xx >= x) & (xx < x + w_ - 1)
            right = x > 84
            b = 4 if not right else 3
            b += 1 if rnd("shc", row, k) > 0.75 else 0
            b -= 1 if rnd("shd", row, k) > 0.8 else 0
            cv.fill(m, SHINGLE[b], 7)
            cv.fill(m & (yy == y), SHINGLE[b - 2], 7)
            cv.fill(m & (yy == y + 4), SHINGLE[min(7, b + 2)], 7)
            cv.fill(m & (xx == x), SHINGLE[min(7, b + 1)], 7)
            x += w_
            k += 1
        y += 5
        row += 1
    for side in (-1, 1):                                 # bargeboards on the roof's ends
        x0, x1 = (16, 8) if side < 0 else (113, 122)
        cv.paint(line_mask(Wd, Hh, [(x0, RT), (x1, RB - 2)], 3), WOOD, light=1, shade=1, mat=4)
    ridge = (yy >= RT - 3) & (yy < RT + 1) & (xx >= 14) & (xx < 116)
    cv.paint(ridge, WOOD, light=1, shade=1, mat=4)
    for side in (-1, 1):
        sx = 14 if side < 0 else 115
        horn = line_mask(Wd, Hh, [(sx, RT - 1), (sx + side * 4, RT - 4), (sx + side * 6, RT - 8)], 3)
        cv.paint(horn, WOOD, light=1, shade=1, mat=4)
    # front gable over the door
    gx, gt, gb = 46, 37, 72
    face = poly(Wd, Hh, [(gx, gt + 6), (gx + 19, gb), (gx - 19, gb)])
    cv.fill(face, WOOD[3], 4)
    cv.fill(face & ((xx - gx) % 4 == 2), WOOD[2], 4)
    cv.fill(face & (xx < gx - 4) & ((xx - gx) % 4 != 2), WOOD[4], 4)
    cv.fill(face & (xx >= gx - 1) & (xx <= gx), WOOD[1], 4)
    tie = (yy >= gb - 1) & (yy < gb + 2) & (xx >= gx - 22) & (xx < gx + 23)
    cv.paint(tie, WOOD, light=1, shade=1, mat=4)
    for side in (-1, 1):
        band = line_mask(Wd, Hh, [(gx, gt), (gx + side * 25, gb + 3)], 5)
        t = cv.paint(band, SHINGLE[1:], light=1, shade=1, mat=7)
        edge = line_mask(Wd, Hh, [(gx, gt - 1), (gx + side * 26, gb + 2)], 2)
        cv.paint(edge, WOOD, light=1, shade=0, mat=4)
    for p in ((gx, gt - 2), (gx, gt - 3), (gx - 1, gt - 3), (gx, gt - 4)):
        put(cv, *p, WOOD[5])
    # posts either side of the door down from the gable
    for x0 in (dl - 5, dr + 2):
        cv.paint((xx >= x0) & (xx < x0 + 3) & (yy >= gb + 1) & (yy < G - 1), WOOD, light=1, shade=1, mat=4)
    # chimney
    cl, cr_, ct = 75, 90, 8
    ch = (yy >= ct) & (yy < 40) & (xx >= cl) & (xx < cr_)
    _courses(cv, ch, cl, cr_, ct, 40, STONE, 3, h=5, wmin=5, wmax=8, base=4)
    cv.fill(ch & (xx >= cr_ - 3), STONE[3], 2)
    cap = (yy >= ct - 3) & (yy < ct) & (xx >= cl - 2) & (xx < cr_ + 2)
    cv.paint(cap, STONE[2:], light=1, shade=1, mat=2)
    cv.fill((yy == ct - 3) & (xx >= cl + 2) & (xx < cr_ - 2), "0a0a0c", 2)
    # moss on the left of the roof, over the ridge and the gable top, draping
    for k in range(75):
        x = 10 + rnd("mx", k) ** 1.3 * 80
        y = RT - 2 + rnd("my", k) ** 1.6 * (RB - RT - 4)
        if x > 74 and y < 40:
            continue
        m = disc(Wd, Hh, x, y, 2 + 2.6 * rnd("mr", k), 1.4 + rnd("ms", k) * 1.6, 0.4, k, 5) & \
            (roof | ridge | (cv.mat == 7))
        t = tones(m, light=1, shade=1)
        for ti, c in ((1, MOSS[1]), (2, MOSS[3]), (3, MOSS[4])):
            cv.fill(m & (t == ti), c, 8)
        if rnd("mt", k) < 0.4:
            put(cv, x, y - 1, MOSS[5])
    for k in range(26):                                  # drips
        x = int(10 + rnd("dx", k) * 72)
        y0 = int(RT + 8 + rnd("dy", k) * (RB - RT - 8))
        if cv.mat[min(Hh - 1, y0), x] not in (7, 8):
            continue
        for j in range(2 + int(rnd("dl", k) * 5)):
            put(cv, x, y0 + j, MOSS[2] if j else MOSS[4])
            cv.mat[min(Hh - 1, y0 + j), x] = 8
    banner(cv, 87, 100, 41, 76)
    cv.outline(OUT)
    return cv.image(), G, ((wl + wr) // 2, (wt + wb) // 2), (27, 82), ((cl + cr_) // 2, ct - 3)


def smoke(img, x, y):
    """Chimney smoke: puffs rising and leaning right, pale on top."""
    from kit import Canvas as C
    W, H = img.size
    layer = C(W, H)
    for k in range(10):
        px = x + 2.2 * k + 3 * math.sin(k * 0.9)
        py = y - 4.2 * k
        r = 2.5 + k * 0.75
        m = disc(W, H, px, py, r, r * 0.75, 0.3, k, 5)
        t = tones(m, light=1, shade=1)
        for ti, c in ((1, SMOKE[1]), (2, SMOKE[2 + (k < 6)]), (3, SMOKE[4 + (k < 4)])):
            sel = m & (t == ti)
            layer.a[sel] = rgb(c) + (int(235 - 16 * k),)
    from PIL import Image
    img.alpha_composite(Image.fromarray(layer.a, "RGBA"))


def _block(cv, x, y, w_, h_, top=3, seed=0, ramp=STONE):
    """A cut stone: lit top face, front lit upper left, shaded right side."""
    yy, xx = np.mgrid[0:cv.h, 0:cv.w]
    front = (yy >= y) & (yy < y + h_) & (xx >= x) & (xx < x + w_)
    if top:
        tm = poly(cv.w, cv.h, [(x + 1, y - top), (x + w_ - 1, y - top), (x + w_ - 1, y), (x, y)])
        cv.fill(tm, ramp[6], 2)
        cv.fill(tm & (yy == y - top), ramp[7], 2)
    t = tones(front, light=1, shade=1)
    b = 4 + (1 if rnd("bk", x, y, seed) > 0.6 else 0)
    for ti, off in ((1, -1), (2, 0), (3, 1)):
        cv.fill(front & (t == ti), ramp[b + off], 2)
    cv.fill(front & (xx >= x + w_ - 2), ramp[3], 2)
    if rnd("crk", x, y, seed) < 0.45:
        put(cv, x + 2 + int(rnd("cx", x, y) * (w_ - 4)), y + 2, ramp[2])
        put(cv, x + 3 + int(rnd("cx", x, y) * (w_ - 4)), y + 3, ramp[2])
    # dark joint round the block
    ring = (shifted(front, 1, 0) | shifted(front, -1, 0) | shifted(front, 0, 1)) & ~front & (cv.mat != 2)
    cv.a[(yy == y + h_) & (xx >= x) & (xx < x + w_)] = rgb(ramp[1]) + (255,)
    cv.a[(xx == x + w_) & (yy >= y - top) & (yy < y + h_ + 1)] = rgb(ramp[1]) + (255,)


def ruin():
    """A broken stone arch: two pillars of cut blocks joined by an arch, a
    stepped broken wall to the left, rubble on the right, a red banner on
    the right pillar, grass and moss at the foot. 92 x 78, ground row 73."""
    Wd, Hh, G = 92, 78, 73
    cv = Canvas(Wd, Hh)
    blocks = []
    # left stepped wall (back), rising toward the arch
    for c, top in ((4, 52), (11, 44), (17, 34)):
        for y in range(G - 7, top - 1, -7):
            blocks.append((c, y, 7, 7))
    # left pillar
    for r_, y in enumerate(range(G - 7, 14, -7)):
        blocks.append((24 + (r_ % 2), y, 7, 7))
        blocks.append((31 + (r_ % 2), y, 6, 7))
    # right pillar
    for r_, y in enumerate(range(G - 7, 18, -7)):
        blocks.append((47 - (r_ % 2), y, 6, 7))
        blocks.append((53 - (r_ % 2), y, 7, 7))
    # arch over the gap
    for x, y, w_ in ((29, 8, 7), (36, 5, 7), (43, 8, 7), (35, 12, 9)):
        blocks.append((x, y, w_, 7))
    # rubble right and left
    for x, y, w_, h_ in ((62, 63, 8, 7), (70, 66, 9, 6), (80, 67, 8, 6), (66, 57, 7, 6), (0, 66, 6, 6)):
        blocks.append((x, y, w_, h_))
    blocks.sort(key=lambda b: (b[1] + b[3], b[0]))
    blocks.sort(key=lambda b: b[1])
    for i, (x, y, w_, h_) in enumerate(blocks):
        _block(cv, x, y, w_, h_, top=2, seed=i)
    # the arch opening shows dark inside at its top
    yy, xx = np.mgrid[0:Hh, 0:Wd]
    hole = (xx >= 38) & (xx < 46) & (yy >= 19) & (yy < G) | disc(Wd, Hh, 42, 19, 4, 4)
    hole &= (xx >= 38) & (xx < 46)
    cv.a[hole] = 0
    cv.mat[hole] = 0
    banner(cv, 51, 63, 26, 62)
    for k in range(40):                                  # grass and moss at the foot
        x = 2 + rnd("rg", k) * 86
        y = G - rnd("rh", k) * 6
        if cv.mat[int(y), int(x)] == 2:
            put(cv, x, y, MOSS[2 + (k % 3)])
            put(cv, x, y - 1, MOSS[3 + (k % 2)])
    cv.outline(OUT)
    return cv.image(), G


def stone_block(seed=0):
    """A squat mossy stone, sometimes with a smaller one leaning on it."""
    cv = Canvas(24, 22)
    yy, xx = np.mgrid[0:22, 0:24]
    if seed % 3 == 1:
        _block(cv, 12, 12, 8, 7, top=2, seed=seed + 50)
    body = poly(24, 22, [(4, 9), (6, 7), (16, 7), (18, 9), (18, 19), (3, 19), (3, 10)])
    top = poly(24, 22, [(5, 4), (15, 4), (17, 7), (16, 9), (4, 9), (4, 7)])
    t = tones(body, light=1, shade=2)
    for ti, c in ((1, STONE[3]), (2, STONE[4]), (3, STONE[5])):
        cv.fill(body & (t == ti), c, 2)
    cv.fill(body & (xx >= 15), STONE[3], 2)
    cv.fill(top, STONE[6], 2)
    cv.fill(top & (yy <= 5), STONE[7], 2)
    cv.fill(top & (xx >= 14), STONE[5], 2)
    put(cv, 9, 13, STONE[2])
    put(cv, 10, 14, STONE[2])
    put(cv, 10, 15, STONE[2])
    if seed % 3 == 2:
        _block(cv, 14, 14, 8, 6, top=2, seed=seed + 50)
    for k in range(8):
        put(cv, 3 + int(rnd("bm", seed, k) * 15), 17 + int(rnd("bn", seed, k) * 3), MOSS[3 + k % 2])
    cv.outline(OUT)
    return cv.image(), 19


def stump(seed=0):
    """A cut stump with spreading roots and a pale ringed top."""
    cv = Canvas(32, 24)
    for k, side in enumerate((-1, 1, -1, 1)):
        y0 = 15 + k
        tube(cv, [(16 + side * 3, y0), (16 + side * 9, 19), (16 + side * (12 + k), 21)], 2.6, 0.8, BARK, seed + k)
    tube(cv, [(16, 20), (16, 9)], 6.5, 6, BARK, seed)
    top = disc(32, 24, 16, 8, 6.5, 3)
    cv.fill(top, "8a7444", 4)
    cv.fill(disc(32, 24, 15.5, 7.6, 4.8, 2.1), "a8904e", 4)
    cv.fill(disc(32, 24, 16, 8, 2.6, 1.1), "8a7444", 4)
    put(cv, 16, 8, "6a5634")
    cv.fill(top & ~shifted(top, 0, 1), "5e4a2e", 4)
    for k in range(6):
        put(cv, 10 + int(rnd("sm", seed, k) * 12), 10 + int(rnd("sn", seed, k) * 2), MOSS[3 + k % 2])
    cv.outline(OUT)
    return cv.image(), 21


def barrels():
    cv = Canvas(40, 30)
    yy, xx = np.mgrid[0:30, 0:40]
    for (x, y, h_) in ((3, 2, 18), (22, 9, 15), (12, 12, 15)):
        body = poly(40, 30, [(x + 2, y + 2), (x + 13, y + 2), (x + 15, y + 6), (x + 15, y + h_ - 3), (x + 13, y + h_),
                             (x + 2, y + h_), (x, y + h_ - 3), (x, y + 6)])
        cv.paint(body, WOOD[1:], light=1, shade=2)
        cv.fill(body & ((xx - x) % 4 == 3), WOOD[2])
        cv.fill(body & (xx <= x + 3) & ((xx - x) % 4 != 3), WOOD[5])
        for yh in (y + 5, y + h_ - 4):
            cv.fill(body & (yy == yh), IRON[3])
            cv.fill(body & (yy == yh + 1), IRON[1])
        top = disc(40, 30, x + 7.5, y + 2.5, 6.5, 2.2)
        cv.fill(top, WOOD[5])
        cv.fill(top & ~shifted(top, 0, -1), WOOD[6])
        cv.fill(top & ~shifted(top, 0, 1), WOOD[3])
    cv.outline(OUT)
    return cv.image(), 28


def sign():
    cv = Canvas(26, 26)
    yy, xx = np.mgrid[0:26, 0:26]
    cv.paint((xx >= 12) & (xx < 15) & (yy >= 9) & (yy < 25), WOOD, light=1, shade=1)
    board = (xx >= 3) & (xx < 23) & (yy >= 2) & (yy < 11)
    cv.paint(board, WOOD[1:], light=1, shade=2)
    for x in (7, 8, 10, 12, 13, 15, 17, 18):
        put(cv, x, 6, "c8b890")
    put(cv, 9, 5, "c8b890")
    put(cv, 16, 7, "c8b890")
    cv.outline(OUT)
    return cv.image(), 24


def mushrooms(n=2, seed=0):
    cv = Canvas(22, 18)
    yy, xx = np.mgrid[0:18, 0:22]
    for k, (ox, oy) in enumerate([(0, 0), (7, 4), (-3, 5)][:n]):
        r = 5 - k * 1.3
        cx, cy = 8 + ox, 6 + oy
        stem = (xx >= cx - 1) & (xx < cx + 2) & (yy >= cy) & (yy < cy + 4 + r)
        cv.paint(stem, ["5a4a40", "8a7a6c", "c8b8a4", "e0d4c0", "f0e8dc"], light=1, shade=1)
        cap = disc(22, 18, cx + 0.5, cy + 1, r, r * 0.72) & (yy <= cy + 1)
        cv.paint(cap, CAP, light=1, shade=1)
        cv.fill(cap & (yy == cy + 1), CAP[1])
        for j in range(3 + k):
            sx = int(cx + (rnd("sp", seed, k, j) - 0.5) * r * 1.4)
            sy = int(cy - rnd("sq", seed, k, j) * r * 0.55)
            if 0 <= sy < 18 and 0 <= sx < 22 and cap[sy, sx]:
                put(cv, sx, sy, "e8d6c8")
    cv.outline(OUT)
    return cv.image(), 15


def skull():
    cv = Canvas(14, 12)
    cv.rows("""
    .aAAa.
    aAAAaa
    aobaob
    aaaaaa
    .aoaa.
    ..a.a.
    """, 4, 3, {"a": "a8a29a", "A": "d0cac0", "o": "1a1418", "b": "6a645e"})
    cv.outline(OUT)
    return cv.image(), 9


def yellow_plant():
    cv = Canvas(20, 18)
    for k in range(8):
        a = -math.pi / 2 + (k - 3.5) * 0.34
        pts = [(10, 16), (10 + math.cos(a) * 9, 16 + math.sin(a) * 10)]
        cv.paint(line_mask(20, 18, pts, 2), MOSS, light=1, shade=0)
    for x, y in ((6, 4), (10, 3), (14, 5), (8, 7), (12, 6)):
        put(cv, x, y, "e8c84e")
        put(cv, x + 1, y, "c8a43e")
        put(cv, x, y + 1, "a07a30")
    cv.outline(OUT)
    return cv.image(), 17
