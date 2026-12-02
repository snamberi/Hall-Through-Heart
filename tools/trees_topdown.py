#!/usr/bin/env python3
"""The grand trees redrawn to sit with the houses (tools/houses_topdown.py):
chunky, clean shapes in a few clear tones with a dark outline, light from
the upper left. A crown is a handful of big rounded leaf lobes, each with a
scalloped edge, a lit crescent on its upper left, a shaded underside and a
few leaf marks, the lobes at the back darker. Trunks taper smoothly with
bark lines running up them and roots flaring at the foot.

Sway is drawn, not sheared: every one of the four frames is the tree drawn
again with each lobe moved by how high it sits and the trunk bending to
follow, the leaves fluttering differently in each:

    0 at rest   1 leaning right   2 at rest, fluttered   3 leaning left

Broadleaf crowns use exactly the five summer greens (the season shader's
ramp). 96 x 128 frames, foot at row 122, written over
assets/sprites/flora_grand.png in the same order as before.

Run: python3 tools/trees_topdown.py
"""
import math
import os
import random

from PIL import Image

from generate_flora import Canvas, C
import generate_trees as old

W, H, FOOT = 96, 128, 122
SUMMER = old.SUMMER
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites")
SWAY = [0, 1, 0, -1]


# ------------------------------------------------------------------ kit

def lobe(c, cx, cy, r, tones, seed, depth=0, bumps=11, flutter=0):
    """One rounded leaf lobe: a scalloped disc, its face in the mid tone, a
    lit crescent on the upper left, a shaded band underneath, and a few
    small curved leaf marks in the light."""
    rr = random.Random(seed)
    phase = rr.random() * math.tau
    pts = {}
    for y in range(int(cy - r - 3), int(cy + r + 4)):
        for x in range(int(cx - r - 3), int(cx + r + 4)):
            a = math.atan2(y - cy, x - cx)
            scallop = 1.0 + 0.15 * abs(math.sin(a * bumps / 2 + phase)) + (0.04 * flutter * math.sin(a * 3 + phase) if flutter else 0)
            d = math.hypot(x - cx, y - cy) / (r * scallop)
            if d <= 1.0:
                pts[(x, y)] = (d, (x - cx) / r, (y - cy) / r)
    lo = max(0, 1 - depth)
    for (x, y), (d, u, v) in pts.items():
        lit = -(u * 0.62 + v * 0.78)
        if lit > 0.55 and d > 0.45:
            t = 3
        elif lit > 0.05:
            t = 2
        elif lit > -0.55:
            t = 1
        else:
            t = 0
        t = max(0, min(4, t - depth))
        if d > 0.9 and lit < -0.2:
            t = 0
        c.put(x, y, tones[t])
    # Leaf marks: short bright curves in the lit half, darker ticks below.
    for _ in range(int(r * 1.6)):
        a = rr.uniform(-math.pi, math.pi)
        dd = rr.uniform(0.25, 0.8) * r
        x, y = round(cx + math.cos(a) * dd), round(cy + math.sin(a) * dd)
        if (x, y) not in pts:
            continue
        _d, u, v = pts[(x, y)]
        lit = -(u * 0.62 + v * 0.78)
        if lit > 0.1:
            tone = tones[min(4, 4 - depth)]
            c.put(x, y, tone)
            c.put(x + 1, y - 1, tone)
        elif lit < -0.3:
            c.put(x, y, tones[lo - 1 if lo > 0 else 0])
            c.put(x + 1, y, tones[lo - 1 if lo > 0 else 0])
    return pts


def crown(c, lobes, tones, seed, sway, height, flutter):
    """Lobes (cx, cy, r, depth) drawn back to front, each moved by the sway
    in proportion to how high it sits."""
    for k, (cx, cy, r, depth) in enumerate(sorted(lobes, key=lambda q: (-q[3], q[1]))):
        dx = round(sway * (1.0 + 1.6 * max(0.0, (height - cy) / height)))
        lobe(c, cx + dx, cy, r * 1.18 + 1, tones, seed * 31 + k, depth, flutter=flutter)


def trunk(c, x, top, bottom, w_bottom, w_top, bark, sway=0, lines=True):
    """A trunk tapering smoothly, lit on the left, bark lines running up
    it; its top moved `sway` pixels, the bend growing up the trunk."""
    for y in range(int(top), int(bottom) + 1):
        t = (bottom - y) / max(bottom - top, 1)
        w = w_bottom + (w_top - w_bottom) * t
        cx = x + sway * t * t
        x0, x1 = cx - w / 2, cx + w / 2
        for xx in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
            u = (xx + 0.5 - x0) / max(x1 - x0, 1)
            if u < 0 or u > 1:
                continue
            tone = 4 if u < 0.18 else 3 if u < 0.42 else 2 if u < 0.7 else 1 if u < 0.9 else 0
            if lines and 0.25 < u < 0.85 and (round(u * 7) % 2 == 0) and (y + round(u * 13)) % 9 < 5:
                tone = max(0, tone - 1)
            c.put(xx, y, bark[tone])


def roots(c, x, w, bark, count=4, reach=12):
    for k in range(count):
        side = -1 if k % 2 == 0 else 1
        start = x + side * (w / 2 - 1)
        length = reach * (0.7 + 0.15 * (k // 2))
        for s in range(int(length)):
            t = s / length
            px = start + side * s
            py = FOOT - 3 + t * 4
            thick = max(1, int(round(3 * (1 - t))))
            for d in range(thick):
                c.put(px, py + d, bark[3] if d == 0 else bark[1])


def bough(c, x0, y0, x1, y1, w0, w1, bark):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        x, y, w = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w0 + (w1 - w0) * t
        for d in range(-int(w // 2), int(w // 2) + 1):
            c.put(x + d, y, bark[3] if d < 0 else bark[1] if d > 0 else bark[2])


def ground(c, rx=26):
    for y in range(FOOT - 4, FOOT + 5):
        for x in range(48 - rx, 48 + rx + 1):
            u, v = (x - 48) / rx, (y - FOOT) / 4.5
            if u * u + v * v <= 1:
                c.img.putpixel((x, y), (0, 0, 0, 70))


def finish(c, greens=True):
    c.outline()
    if greens:
        g = set(SUMMER)
        px = c.img.load()
        # Decide every pixel from the picture as it was, then change them:
        # changed in place, each greened pixel greened the next, and the
        # green ran down the trunk's edge and into the ground shadow.
        turn = []
        for y in range(c.h):
            for x in range(c.w):
                if (x, y) in c.filled or px[x, y][3] == 0:
                    continue
                if any(0 <= x + dx < c.w and 0 <= y + dy < c.h and px[x + dx, y + dy] in g
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    turn.append((x, y))
        for x, y in turn:
            px[x, y] = SUMMER[0]
    return c.img


# --------------------------------------------------------------- species

def great_oak(s, f):
    # A great oak: a broad low crown of many big lobes over a thick trunk
    # that splits into boughs, wide roots.
    c = Canvas(W, H)
    ground(c, 30)
    roots(c, 48, 14, old.OAK_BARK, 6, 14)
    trunk(c, 48, 64, FOOT, 15, 9, old.OAK_BARK, s)
    bough(c, 46 + s, 76, 30 + s * 2, 58, 5, 2, old.OAK_BARK)
    bough(c, 50 + s, 72, 66 + s * 2, 56, 5, 2, old.OAK_BARK)
    crown(c, [(28, 50, 14, 1), (68, 48, 14, 1), (48, 34, 18, 1), (22, 38, 12, 0), (74, 38, 12, 0),
              (36, 24, 14, 0), (60, 24, 14, 0), (48, 46, 15, 0), (34, 56, 10, 0), (62, 56, 10, 0)], SUMMER, 11, s, 70, f)
    return finish(c)


def birch(s, f):
    # A birch: a slim white trunk with black marks, a light airy crown of
    # small lobes held high.
    c = Canvas(W, H)
    ground(c, 18)
    roots(c, 48, 6, old.BIRCH_BARK, 4, 7)
    trunk(c, 48, 36, FOOT, 7, 4, old.BIRCH_BARK, s, lines=False)
    for y in range(40, FOOT - 4, 7):
        x = 48 + round(s * ((FOOT - y) / (FOOT - 36)) ** 2)
        c.put(x - 1, y, old.BIRCH_BARK[0])
        c.put(x, y, old.BIRCH_BARK[0])
        c.put(x + 1, y + 1, old.BIRCH_BARK[1])
    crown(c, [(40, 40, 11, 1), (58, 38, 11, 1), (48, 22, 12, 0), (38, 28, 10, 0), (60, 26, 10, 0),
              (48, 46, 10, 0), (46, 12, 8, 0)], SUMMER, 3, s, 60, f)
    return finish(c)


def apple(s, f):
    # An apple tree: a round low crown on a short crooked trunk, red apples
    # among the leaves.
    c = Canvas(W, H)
    ground(c, 24)
    roots(c, 48, 9, old.OAK_BARK, 4, 9)
    trunk(c, 48, 76, FOOT, 10, 6, old.OAK_BARK, s)
    crown(c, [(32, 66, 13, 1), (64, 66, 13, 1), (48, 52, 17, 1), (30, 54, 11, 0), (66, 54, 11, 0),
              (48, 40, 14, 0), (48, 66, 13, 0)], SUMMER, 7, s, 80, f)
    r = random.Random(4)
    for _ in range(10):
        x, y = r.randint(28, 68) + s, r.randint(42, 76)
        if c.img.getpixel((x, y))[3]:
            c.put(x, y, C("d83a3a"))
            c.put(x + 1, y, C("b02828"))
            c.put(x, y - 1, C("ff9a8a"))
    return finish(c)


def beech(s, f):
    # A beech: a tall smooth grey trunk, a tall rounded crown.
    c = Canvas(W, H)
    ground(c, 22)
    roots(c, 48, 10, old.DARK_BARK, 4, 9)
    trunk(c, 48, 48, FOOT, 10, 7, [C("4a4a4e"), C("6a6a6e"), C("8a8a8e"), C("a8a8aa"), C("c4c4c4")], s, lines=False)
    crown(c, [(34, 44, 13, 1), (62, 42, 13, 1), (48, 28, 16, 1), (36, 22, 12, 0), (60, 22, 12, 0),
              (48, 12, 11, 0), (48, 40, 14, 0), (30, 34, 10, 0), (66, 34, 10, 0)], SUMMER, 5, s, 60, f)
    return finish(c)


def great_willow(s, f):
    # A weeping willow: a broad crown whose long strands of leaves hang
    # down in curtains, swinging with the wind.
    c = Canvas(W, H)
    ground(c, 30)
    roots(c, 48, 12, old.OAK_BARK, 4, 12)
    trunk(c, 48, 56, FOOT, 12, 8, old.OAK_BARK, s)
    crown(c, [(28, 48, 14, 1), (68, 48, 14, 1), (48, 36, 18, 1), (32, 36, 12, 0), (64, 36, 12, 0),
              (48, 46, 14, 0)], SUMMER, 9, s, 60, f)
    for k in range(13):
        x0 = 20 + k * 4.6
        top = 44 + (k % 3) * 2
        length = 34 + (k * 7) % 14
        for d in range(length):
            swing = round((s * 1.5 + (0.6 if f and k % 2 else 0)) * (d / length) ** 1.5)
            x = round(x0) + swing + (1 if (d // 6 + k) % 2 else 0) * 0
            tone = SUMMER[3] if d % 5 == 0 else SUMMER[2] if k % 2 else SUMMER[1]
            c.put(x, top + d, tone)
            if d % 3 == 0:
                c.put(x + 1, top + d, SUMMER[1])
    return finish(c)


def cypress(s, f):
    # A cypress: a tall dark flame of a crown, close lobes stacked up a
    # short trunk.
    c = Canvas(W, H)
    ground(c, 14)
    trunk(c, 48, 100, FOOT, 7, 5, old.OAK_BARK, s)
    tones = [C("1e3c2e"), C("2e5a42"), C("40785a"), C("5a9a72"), C("82bc94")]
    lobes = []
    for k in range(8):
        y = 98 - k * 11
        r = 11 - k * 0.9
        lobes.append((48 - 4, y, r, 1))
        lobes.append((48 + 4, y - 3, r, 0))
    crown(c, lobes, tones, 13, s, 100, f)
    return finish(c, greens=False)


def _conifer(c, tones, snowy, s, f, top=6, tiers=7, width=30):
    """A fir: tiers of drooping boughs, each a wide flat lobe seen a little
    from above, wider toward the foot, snow on their tops if snowy."""
    for k in range(tiers):
        y = top + 12 + k * 12
        w = 8 + (width - 8) * (k + 1) / tiers
        dx = round(s * (1.0 + 1.5 * (tiers - k) / tiers))
        cx = 48 + dx
        for yy in range(int(y - 9), int(y + 4)):
            for x in range(int(cx - w - 1), int(cx + w + 2)):
                u = (x - cx) / w
                v = (yy - y) / 9.0
                droop = 0.35 * u * u
                if abs(u) <= 1 and -1 + droop * 0 <= v <= 0.35 - droop * 0.2 and v >= -1 + abs(u) * 0.9:
                    lit = -u * 0.6 - v * 0.6
                    t = 3 if lit > 0.45 else 2 if lit > -0.05 else 1 if lit > -0.45 else 0
                    if snowy and v < -0.6 + abs(u) * 0.9 + 0.25:
                        c.put(x, yy, old.SNOW[3] if u < 0.2 else old.SNOW[2])
                        continue
                    if (x + yy) % 5 == 0 and t > 0:
                        t -= 1
                    c.put(x, yy, tones[t])
    return c


def fir(s, f, snowy=False):
    c = Canvas(W, H)
    ground(c, 22)
    trunk(c, 48, 90, FOOT, 8, 6, old.DARK_BARK, s)
    _conifer(c, old.PINE, snowy, s, f)
    return finish(c, greens=False)


def mountain_pine(s, f):
    # A wind-bent mountain pine: a crooked trunk leaning, flat clouds of
    # needles held out on its boughs.
    c = Canvas(W, H)
    ground(c, 24)
    trunk(c, 44, 40, FOOT, 9, 5, old.OAK_BARK, s + 8)
    bough(c, 50 + s, 58, 30 + s, 50, 4, 2, old.OAK_BARK)
    bough(c, 52 + s, 44, 72 + s, 38, 3, 2, old.OAK_BARK)
    for (cx, cy, rx) in ((28, 46, 14), (72, 34, 13), (52, 26, 15)):
        cx += s * 2
        for y in range(cy - 6, cy + 4):
            for x in range(cx - rx, cx + rx + 1):
                u, v = (x - cx) / rx, (y - cy) / 6
                if u * u + v * v <= 1:
                    lit = -u * 0.6 - v * 0.8
                    t = 3 if lit > 0.4 else 2 if lit > -0.1 else 1 if lit > -0.5 else 0
                    c.put(x, y, old.PINE[t])
    return finish(c, greens=False)


def bloodwood(s, f):
    # A bloodwood: a dark twisted trunk under a crown of deep crimson lobes.
    c = Canvas(W, H)
    ground(c, 24)
    roots(c, 48, 11, old.DARK_BARK, 5, 12)
    trunk(c, 48, 60, FOOT, 11, 7, old.DARK_BARK, s)
    crown(c, [(30, 52, 13, 1), (66, 50, 13, 1), (48, 36, 17, 1), (32, 38, 11, 0), (64, 36, 11, 0),
              (48, 50, 14, 0), (48, 24, 12, 0)], old.CRIMSON, 17, s, 64, f)
    return finish(c, greens=False)


def thornwood(s, f):
    # A thornwood: a bare forked trunk bristling with thorns and a ragged
    # olive crown of small lobes.
    c = Canvas(W, H)
    ground(c, 22)
    trunk(c, 48, 58, FOOT, 9, 6, old.DARK_BARK, s)
    bough(c, 46 + s, 70, 28 + s, 48, 4, 1, old.DARK_BARK)
    bough(c, 50 + s, 66, 70 + s, 46, 4, 1, old.DARK_BARK)
    crown(c, [(28, 42, 10, 1), (70, 40, 10, 1), (48, 34, 13, 1), (38, 46, 9, 0), (60, 46, 9, 0), (48, 24, 10, 0)],
          old.THORN, 19, s, 64, f)
    for y in range(72, 116, 6):
        x = 48 + round(s * ((FOOT - y) / 64) ** 2)
        c.put(x - 5, y, old.THORN[4])
        c.put(x + 5, y + 3, old.THORN[4])
    return finish(c, greens=False)


TREES = [great_oak, birch, apple, beech, great_willow, cypress, lambda s, f: fir(s, f, False), lambda s, f: fir(s, f, True),
         mountain_pine, None, bloodwood, thornwood, None, None, None]


def main():
    sheet = Image.open(os.path.join(ROOT, "flora_grand.png")).convert("RGBA")
    for i, fn in enumerate(TREES):
        if fn is None:
            continue
        for frame, s in enumerate(SWAY):
            img = fn(s, frame == 2)
            sheet.paste((0, 0, 0, 0), (i * W, frame * H, i * W + W, frame * H + H))
            sheet.paste(img, (i * W, frame * H))
    sheet.save(os.path.join(ROOT, "flora_grand.png"))
    print("grand trees redrawn:", sum(1 for t in TREES if t))


if __name__ == "__main__":
    main()


def crown_compat(c, clusters, tones, seed):
    """The new lobed crown for trees still described the old way, as
    (cx, cy, rx, ry, depth) clusters (tools/generate_trees_small.py)."""
    for k, (cx, cy, rx, ry, depth) in enumerate(sorted(clusters, key=lambda q: (-q[4], q[1]))):
        lobe(c, cx, cy, max(rx, ry) * 1.12 + 0.5, tones, seed * 31 + k, depth)
