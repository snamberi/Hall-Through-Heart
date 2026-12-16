"""The colosseum a world boss waits in, seen from outside as the world is
(from the front and a little above): a drum of weathered stone, two tiers
of arches round its face, a great gate in the middle of the lower tier,
a crumbling crenellated rim, and over the far rim the stands inside and
the sand of the floor.

Drawn in code here, never from a picture. Lit from the upper left: the
face is lightest where it turns to the left, darkest on the right; every
part edged in a dark tone of its own stone, never black.

  python3 tools/bosses/colosseum.py            writes the sheet
  python3 tools/bosses/colosseum.py --preview OUT.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "structures", "colosseum.png")

W, H = 352, 256
CX = 176
FOOT_Y = 196          # middle of the footprint ellipse (the node's origin)
RX, RY = 160, 46      # the footprint
WALL = 92             # how tall the face stands
TOP_Y = FOOT_Y - WALL

# Stone, lit to shade, and its outline.
STONE = [(232, 220, 196), (206, 192, 166), (176, 162, 138), (146, 132, 114), (114, 102, 92), (84, 74, 72)]
STONE_OUT = (58, 48, 52)
DARK = [(46, 38, 46), (32, 26, 34), (22, 18, 26)]
SAND = [(214, 192, 148), (192, 168, 126), (164, 140, 104)]
SEATS = [(170, 156, 134), (140, 126, 110), (110, 98, 88)]
MOSS = [(120, 132, 76), (92, 106, 60)]
IRON = [(108, 110, 122), (74, 76, 88), (46, 48, 58)]


def ell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def hash2(x, y, s=0):
    v = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) / 0xFFFFFFFF


def draw():
    img = np.zeros((H, W, 4), np.uint8)
    out = np.zeros((H, W, 3), np.uint8)
    solid = np.zeros((H, W), bool)

    def put(x, y, c, o=STONE_OUT):
        if 0 <= x < W and 0 <= y < H:
            img[y, x, :3] = c
            img[y, x, 3] = 255
            out[y, x] = o
            solid[y, x] = True

    # The face of the drum: every column between the rim and the ground.
    for x in range(CX - RX, CX + RX + 1):
        u = (x - CX) / RX
        if abs(u) > 1:
            continue
        dy = RY * math.sqrt(max(0.0, 1 - u * u))
        top = TOP_Y + dy
        bottom = FOOT_Y + dy
        # The light: the face turns from the left (lit) to the right.
        turn = math.asin(max(-1.0, min(1.0, u)))
        tone = 1.4 + 2.2 * (turn / (math.pi / 2) + 1) / 2
        for y in range(int(top), int(bottom) + 1):
            t = tone
            # Courses of stone: a seam every 8 rows, staggered joints.
            row = int((y - top) // 8)
            if (y - top) % 8 == 0:
                t += 0.9
            elif int((x + row * 7) % 19) == 0:
                t += 0.7
            # Weathering: a few darker stones.
            if hash2(int(x // 6), row, 3) < 0.12:
                t += 0.5
            put(x, y, STONE[max(0, min(5, int(round(t))))])

    # Cornices: a lit ledge at each tier's top and at the rim.
    def ledge(level, thick=3):
        for x in range(CX - RX, CX + RX + 1):
            u = (x - CX) / RX
            dy = RY * math.sqrt(max(0.0, 1 - u * u))
            y0 = int(TOP_Y + dy + level)
            for k in range(thick):
                put(x, y0 + k, STONE[0] if k == 0 else (STONE[1] if u < 0.4 else STONE[2]) if k == 1 else STONE[4])

    # Arches: two tiers, spaced evenly round the drum (closer at the sides).
    def arches(level, height, half, count, gate=False):
        for k in range(count):
            a = math.pi * (k + 0.5) / count
            u = -math.cos(a)
            if abs(u) > 0.93:
                continue
            x0 = CX + u * RX
            dy = RY * math.sqrt(max(0.0, 1 - u * u))
            base = TOP_Y + dy + level + height
            w = half * math.sqrt(1 - u * u) + 1
            big = gate and k == count // 2
            if big:
                w, h = half * 1.9, height * 1.25
            else:
                h = height
            for y in range(int(base - h), int(base) + 1):
                for x in range(int(x0 - w), int(x0 + w) + 1):
                    # A round head: a half ellipse on the posts.
                    fy = base - h + w * 0.9
                    if y < fy and ell(x, y, x0, fy, w, w * 0.9) > 1:
                        continue
                    # Into the vault: the right jamb's inner face catches
                    # the light, the left lies in its own shadow, and the
                    # corridor floor shows at the foot.
                    if x >= x0 + w - 2 and y > fy - 1:
                        deep = STONE[4] if x >= x0 + w - 1 else STONE[5]
                    elif y >= base - 1 and x > x0 - w + 1:
                        deep = STONE[5]
                    else:
                        deep = DARK[2] if x < x0 - w * 0.3 else DARK[1] if y > fy else DARK[0] if x > x0 else DARK[1]
                    put(x, y, deep, DARK[2])
                # The lit edge of the arch's left jamb and the voussoirs.
            for x in range(int(x0 - w) - 1, int(x0 + w) + 2):
                fy = base - h + w * 0.9
                yy = fy - w * 0.9 * math.sqrt(max(0.0, 1 - ((x - x0) / (w + 1)) ** 2)) - 1
                put(x, int(yy), STONE[1])
                if (x - int(x0)) % 4 == 0:
                    put(x, int(yy) - 1, STONE[3])
            if big:
                # The portcullis: iron bars across the dark.
                for x in range(int(x0 - w) + 2, int(x0 + w) - 1, 4):
                    for y in range(int(base - h + w * 0.5), int(base) + 1):
                        if solid[y, x] and tuple(img[y, x, :3]) in DARK:
                            put(x, y, IRON[1] if x < x0 else IRON[2], IRON[2])
                for y in range(int(base - h + w * 0.6), int(base), 7):
                    for x in range(int(x0 - w) + 1, int(x0 + w)):
                        if tuple(img[y, x, :3]) in DARK or tuple(img[y, x, :3]) in IRON:
                            put(x, y, IRON[0] if x < x0 else IRON[1], IRON[2])
                # The keystone, carved.
                kx, ky = int(x0), int(base - h - 2)
                for dx in range(-3, 4):
                    for dyy in range(-4, 2):
                        put(kx + dx, ky + dyy, STONE[1] if dx < 0 else STONE[3])
                put(kx, ky - 1, STONE[5])
                put(kx, ky, STONE[5])

    # Half columns between the arches: a lit edge, a face and a shadowed
    # side, standing from each tier's ledge to the next.
    def pilasters(level, height, count):
        for k in range(1, count):
            u = -math.cos(math.pi * k / count)
            if abs(u) > 0.95:
                continue
            x0 = int(round(CX + u * RX))
            dy = RY * math.sqrt(max(0.0, 1 - u * u))
            top = int(TOP_Y + dy + level)
            wide = 2 if abs(u) > 0.7 else 3
            for y in range(top, top + height):
                for i in range(wide + 1):
                    c = STONE[0] if i == 0 else STONE[1] if i < wide else STONE[4]
                    if u > 0.45:
                        c = STONE[1] if i == 0 else STONE[2] if i < wide else STONE[5]
                    put(x0 - wide // 2 + i, y, c)
            # A capital under the ledge above.
            for i in range(-1, wide + 2):
                put(x0 - wide // 2 + i, top, STONE[0] if i < wide else STONE[3])
                put(x0 - wide // 2 + i, top + 1, STONE[2] if i < wide else STONE[4])

    ledge(0, 3)
    pilasters(3, 37, 15)
    arches(8, 26, 9, 15)
    ledge(40, 4)
    pilasters(44, 46, 13)
    arches(46, 40, 11, 13, gate=True)

    # The crenellated rim along the front: merlons, some broken away.
    for k in range(34):
        u = -1 + (k + 0.5) / 17
        if abs(u) > 0.97:
            continue
        x0 = int(CX + u * RX)
        dy = RY * math.sqrt(max(0.0, 1 - u * u))
        top = int(TOP_Y + dy)
        tall = 0 if hash2(k, 5) < 0.18 else 7 if hash2(k, 6) > 0.3 else 4
        for y in range(top - tall, top):
            for x in range(x0 - 3, x0 + 4):
                put(x, y, STONE[1] if x < x0 + 1 else STONE[3])
        if tall:
            for x in range(x0 - 3, x0 + 4):
                put(x, top - tall, STONE[0])

    # Inside, seen over the front rim: the stands on the far side falling
    # in tiers to the sand.
    inner_rx, inner_ry = RX - 8, RY - 5
    for y in range(TOP_Y - RY - 12, TOP_Y + RY):
        for x in range(CX - inner_rx, CX + inner_rx + 1):
            if solid[y, x] if 0 <= y < H else True:
                continue
            e = ell(x, y, CX, TOP_Y, inner_rx, inner_ry)
            if e > 1:
                continue
            # The sand floor: a smaller ellipse low in the bowl, behind a
            # low podium wall.
            s = ell(x, y, CX, TOP_Y + 14, inner_rx * 0.55, inner_ry * 0.42)
            # Shadow of the left side of the drum, falling right and down
            # across the bowl as the light comes from the upper left.
            # (the rim's own outline, moved toward the lower right, bounds
            # the lit part: what falls outside it lies in the wall's shadow)
            shade = ell(x, y, CX + 16, TOP_Y + 7, inner_rx, inner_ry) > 1
            if s <= 1:
                if s > 0.86:
                    # The podium's face, lit on the far side where it faces us.
                    c = STONE[2] if y < TOP_Y + 14 else STONE[4]
                    put(x, y, STONE[5] if shade else c, STONE_OUT)
                    continue
                rake = int(math.sqrt(s) * 11) % 2 == 0 and hash2(x // 3, y, 11) < 0.7
                c = SAND[1] if rake else SAND[0]
                if ell(x, y, CX + 18, TOP_Y + 18, 9, 3) < 1 or ell(x, y, CX - 34, TOP_Y + 12, 6, 2) < 1:
                    c = SAND[2]   # trampled patches
                if y < TOP_Y + 14 - inner_ry * 0.42 * 0.62 * math.sqrt(max(0.0, 1 - ((x - CX) / (inner_rx * 0.55)) ** 2)):
                    c = SAND[2]   # under the far podium wall
                if shade:
                    c = SAND[2] if c != SAND[2] else (138, 116, 86)
                put(x, y, c, (120, 98, 70))
                continue
            # The tiers: steps by distance from the sand, each a lit tread
            # and a darker riser below it.
            band = (e - 0.28) * 10
            step = int(band)
            frac = band - step
            tread = frac < 0.55
            # Which way the stands face: the far side toward us (lit), the
            # sides across (mid), the near side away (dark). Each ring of
            # seats turns at its own place, so blocks of seats show.
            ang = math.atan2((y - TOP_Y - 14) / inner_ry, (x - CX) / inner_rx)
            face = math.sin(ang) + (hash2(step, int((ang + 4) * 6), 17) - 0.5) * 0.3
            if face < -0.35:
                c = SEATS[0] if tread else SEATS[2] if frac > 0.85 else SEATS[1]
            elif face < 0.3:
                c = SEATS[1] if tread else SEATS[2]
            else:
                c = (104, 94, 92) if tread else (82, 74, 78)
            # Aisles: stairs running down to the sand every so often.
            if face < 0.3 and abs(((ang / math.pi * 3) % 1) - 0.5) < 0.03 * (1 + e):
                c = (190, 176, 152) if tread else SEATS[2]
            if shade:
                c = tuple(int(v * 0.72) for v in c)
            put(x, y, c, DARK[1])
    # The far wall's rim behind the stands.
    for x in range(CX - RX + 2, CX + RX - 1):
        u = (x - CX) / RX
        dy = RY * math.sqrt(max(0.0, 1 - u * u))
        y0 = int(TOP_Y - dy)
        for k in range(4):
            if not solid[y0 + k, x]:
                put(x, y0 + k, STONE[2] if k == 0 else STONE[4])
        if int(x) % 9 < 4:
            for k in range(1, 5):
                put(x, y0 - k, STONE[1] if int(x) % 9 < 2 else STONE[3])

    # Moss along the base and in a few cracks; rubble at the foot.
    for x in range(CX - RX, CX + RX + 1):
        u = (x - CX) / RX
        dy = RY * math.sqrt(max(0.0, 1 - u * u))
        base = int(FOOT_Y + dy)
        h = int(3 + 4 * hash2(x // 4, 1))
        if hash2(x // 7, 2) < 0.5:
            for y in range(base - h, base + 1):
                if solid[y, x] and tuple(img[y, x, :3]) not in DARK and tuple(img[y, x, :3]) not in IRON:
                    put(x, y, MOSS[0] if y < base - h + 2 else MOSS[1], (60, 70, 40))

    # The outline: one pixel round the silhouette in the outline tone of
    # what it edges.
    ring = np.zeros_like(solid)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ring |= np.roll(np.roll(solid, dy, 0), dx, 1)
    ring &= ~solid
    for y, x in zip(*np.nonzero(ring)):
        best = None
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if 0 <= xx < W and 0 <= yy < H and solid[yy, xx]:
                best = out[yy, xx]
                break
        img[y, x, :3] = best
        img[y, x, 3] = 255
    # A soft shadow on the ground at its foot, to the lower right.
    for y in range(FOOT_Y, H):
        for x in range(W):
            if img[y, x, 3] == 0 and ell(x, y, CX + 10, FOOT_Y + 4, RX + 6, RY + 8) <= 1:
                img[y, x] = (20, 16, 24, 70)
    return Image.fromarray(img, "RGBA")


def main(argv):
    pic = draw()
    if argv[:1] == ["--preview"]:
        bg = Image.new("RGBA", pic.size, (98, 112, 70, 255))
        bg.alpha_composite(pic)
        bg.resize((W * 3, H * 3), Image.NEAREST).save(argv[1])
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    pic.save(OUT)
    print("drawn:", OUT)


if __name__ == "__main__":
    main(sys.argv[1:])
