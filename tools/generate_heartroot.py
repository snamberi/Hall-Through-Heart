#!/usr/bin/env python3
"""Draws a heartroot into assets/sprites/heartroot.png: two 64 px frames
in the decorations' own framing (ground on row 58).

A heartroot is a knot of the dead god's veins breaking the ground: thick
roots arching up out of a mound of cracked earth and wrapping round a
heart-shaped bulb. Asleep, the bulb is grey and withered and the cracks
dark; awake, it is swollen red with bright veins and a wet glint, and the
cracks in the earth glow.

Drawn pixel by pixel here: the bulb is shaded as two round lobes and a
point, the roots as tapering cylinders, the mound as a low dome, all lit
from the upper left and each edged in the darkest tone of its own
material (never black).

Run from the project folder:  python3 tools/generate_heartroot.py
"""
import math
import os

from PIL import Image

F = 64
CX = 32
LIGHT = (-0.55, -0.62, 0.56)   # from the upper left, toward the viewer

# Five-tone ramps, light to dark; the last tone is the material's outline.
SOIL = [(150, 118, 86), (122, 94, 68), (98, 74, 54), (74, 56, 40), (46, 34, 26)]
CRACK = [(40, 28, 22), (28, 20, 16)]
GLOW = [(255, 214, 150), (255, 138, 96), (214, 66, 54), (140, 30, 36)]
ROOT = [(160, 126, 98), (132, 100, 76), (104, 78, 58), (78, 56, 42), (50, 34, 26)]
ROOT_RED = [(150, 96, 80), (120, 68, 58), (94, 48, 44), (68, 32, 32), (58, 28, 30)]
BULB_DEAD = [(196, 186, 176), (164, 152, 144), (132, 120, 114), (100, 90, 88), (64, 56, 58)]
BULB = [(255, 150, 140), (236, 84, 90), (196, 40, 54), (140, 22, 38), (84, 10, 26)]
VEIN = [(255, 200, 180), (255, 120, 100)]
WRINKLE = (110, 98, 94)


def norm(v):
    m = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / m for c in v)


L = norm(LIGHT)


def tone(ramp, n, x, y):
    """A ramp tone from a surface normal, dithered a little where two
    tones meet so the form turns smoothly without banding."""
    d = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
    v = (1 - d) * 2.1          # 0 lit .. ~4 turned away
    k = int(v)
    if v - k > 0.82 and (x + y) % 2 == 0:
        k += 1
    return ramp[max(0, min(3, k))]


def bezier(p, t):
    (a, b, c, d) = p
    u = 1 - t
    return (u ** 3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t ** 3 * d[0],
            u ** 3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t ** 3 * d[1])


class Canvas:
    def __init__(self):
        self.col = {}
        self.mat = {}      # pixel -> outline tone of its material

    def put(self, x, y, c, edge):
        if 0 <= x < F and 0 <= y < F:
            self.col[(x, y)] = c
            self.mat[(x, y)] = edge

    def image(self):
        img = Image.new("RGBA", (F, F), (0, 0, 0, 0))
        # Ground shadow first, under everything.
        for y in range(54, F):
            for x in range(F):
                if ((x - CX - 2) / 24.0) ** 2 + ((y - 58.5) / 5.0) ** 2 <= 1:
                    img.putpixel((x, y), (0, 0, 0, 90))
        for (x, y), c in self.col.items():
            img.putpixel((x, y), c + (255,))
        # The outline: each edge pixel takes the outline tone of what it edges.
        for y in range(F):
            for x in range(F):
                if (x, y) in self.col:
                    continue
                for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                    q = (x + dx, y + dy)
                    if q in self.col:
                        img.putpixel((x, y), self.mat[q] + (255,))
                        break
        return img


def mound(cv, awake):
    """A low dome of cracked earth, the bulb's roots breaking out of it."""
    rx, ry, cy = 22.0, 6.6, 55.5
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(CX - rx) - 1, int(CX + rx) + 2):
            u, v = (x + 0.5 - CX) / rx, (y + 0.5 - cy) / ry
            r = u * u + v * v
            if r > 1:
                continue
            # A dome, flattened: its normal leans out as it nears the rim.
            n = norm((u * 0.9, v * 0.9 - 0.25, math.sqrt(max(0.05, 1 - r))))
            c = tone(SOIL, n, x, y)
            # Clods: a few lit stones and darker pits in the earth.
            h = (x * 73 + y * 151) % 97
            if h < 3 and r < 0.8 and v < 0.3:
                c = SOIL[0]
            cv.put(x, y, c, SOIL[4])
    # Cracks running out from the bulb's foot.
    for (x0, y0, a, length) in ((26, 53, 3.4, 11), (38, 53, -0.25, 12), (29, 56, 2.2, 7), (35, 57, 0.9, 7), (22, 55, 2.9, 5)):
        for i in range(length):
            x = int(round(x0 + math.cos(a) * i + math.sin(i * 1.3) * 0.6))
            y = int(round(y0 + math.sin(a) * i * 0.45))
            if (x, y) not in cv.col:
                continue
            if awake:
                cv.put(x, y, GLOW[1] if i < length * 0.6 else GLOW[2], SOIL[4])
                # The glow spills on the earth round the crack.
                for q in ((x, y - 1), (x, y + 1)):
                    if q in cv.col and cv.col[q] in SOIL[:4] and i < length * 0.5:
                        cv.col[q] = (170, 92, 64)
            else:
                cv.put(x, y, CRACK[0] if i < length - 2 else CRACK[1], SOIL[4])


def bulb(cv, awake):
    """The heart: two round lobes and a point, as one swollen form."""
    ramp = BULB if awake else BULB_DEAD
    lobes = ((27.6, 35.0), (36.4, 35.0))
    r = 6.8 if awake else 6.2
    tip = (32.0, 52.0)
    for y in range(26, 56):
        for x in range(16, 48):
            px, py = x + 0.5, y + 0.5
            n = None
            for (lx, ly) in lobes:
                d = math.hypot(px - lx, py - ly)
                if d <= r:
                    nx, ny = (px - lx) / r, (py - ly) / r
                    cand = (nx, ny, math.sqrt(max(0.0, 1 - nx * nx - ny * ny)))
                    if n is None or cand[2] > n[2]:
                        n = cand
            # The lower part narrows to the point.
            if n is None and ly < py <= tip[1]:
                # Full width (both lobes' outer edges) where the lobes
                # turn under, then curving in to the point.
                widest = lobes[1][0] - CX + r - 0.6
                t = max(0.0, (py - lobes[0][1] - 3.0) / (tip[1] - lobes[0][1] - 3.0))
                half = widest * (1 - t * t) ** 0.5 * (1 - t) ** 0.6
                if abs(px - CX) <= half:
                    nx = (px - CX) / max(half, 0.5)
                    n = (nx * 0.85, 0.05 + t * 0.35, math.sqrt(max(0.05, 1 - nx * nx * 0.7)))
            if n is None:
                continue
            c = tone(ramp, norm(n), x, y)
            cv.put(x, y, c, ramp[4])
    # The crease between the lobes, deepest at the top.
    for y in range(29, 40):
        x = CX if y < 36 else CX + (1 if y % 2 else 0)
        if (x, y) in cv.col:
            cv.put(x, y, ramp[3] if y < 36 else ramp[2], ramp[4])
            if y < 32 and (x + 1, y) in cv.col:
                cv.put(x + 1, y, ramp[2], ramp[4])
    if awake:
        # Veins: bright threads spreading from where the roots bite in.
        for path in (((27, 46), (25, 41), (26, 37), (24, 33)), ((37, 46), (39, 42), (38, 38), (40, 34)),
                     ((31, 50), (29, 46), (27, 44), (25, 43)), ((33, 50), (35, 47), (37, 45), (39, 43))):
            for i in range(14):
                x, y = bezier(path, i / 13)
                q = (int(x), int(y))
                if q in cv.col:
                    cv.col[q] = VEIN[0] if i > 8 else VEIN[1]
        # A wet glint on each lobe, biggest on the lit one.
        for (x, y) in ((25, 31), (26, 31), (25, 32), (27, 30), (34, 31), (35, 31)):
            cv.put(x, y, (255, 255, 255), ramp[4])
        cv.put(24, 33, (255, 196, 190), ramp[4])
    else:
        # Withered: dry wrinkles following each lobe's curve.
        for (lx, ly, a0, a1) in ((27.6, 35, 3.6, 4.6), (36.4, 35, 4.9, 5.8), (27.6, 35, 2.2, 2.9), (36.4, 35, 0.4, 1.0)):
            for i in range(8):
                a = a0 + (a1 - a0) * i / 7
                q = (int(lx + math.cos(a) * 4.4), int(ly + math.sin(a) * 4.4))
                if q in cv.col:
                    cv.col[q] = WRINKLE
        for q in ((30, 44), (31, 46), (33, 43), (34, 45)):
            if q in cv.col:
                cv.col[q] = WRINKLE


def root(cv, path, r0, r1, ramp, front=True):
    """A root: a cylinder along a curve, tapering from r0 to r1, lit on
    its upper left side, with a few bark rings."""
    steps = 60
    pts = [bezier(path, i / steps) for i in range(steps + 1)]
    for i in range(steps + 1):
        t = i / steps
        x, y = pts[i]
        a, b = pts[max(0, i - 1)], pts[min(steps, i + 1)]
        tx, ty = norm((b[0] - a[0], b[1] - a[1], 0))[:2]
        nx, ny = -ty, tx                  # across the root
        rad = r0 + (r1 - r0) * t
        for s in range(-int(rad) - 1, int(rad) + 2):
            if abs(s) > rad:
                continue
            for k in (0.0, 0.5):
                px, py = x + nx * (s + k), y + ny * (s + k)
                q = (int(px), int(py))
                w = (s + k) / max(rad, 0.5)
                n = norm((nx * w, ny * w, math.sqrt(max(0.05, 1 - w * w))))
                c = tone(ramp, n, q[0], q[1])
                if i % 11 == 5 and abs(w) < 0.7:
                    c = ramp[min(3, ramp.index(c) + 1)]   # a bark ring
                cv.put(q[0], q[1], c, ramp[4])


def frame(awake):
    cv = Canvas()
    ramp = ROOT_RED if awake else ROOT
    # Behind: roots arching up out of the far side of the mound.
    root(cv, ((13, 55), (12, 47), (17, 41), (24, 41)), 3.0, 1.0, ramp)
    root(cv, ((51, 55), (52, 47), (47, 40), (40, 40)), 3.0, 1.0, ramp)
    mound(cv, awake)
    bulb(cv, awake)
    # In front: roots coming up out of the near earth and gripping the bulb.
    root(cv, ((19, 58), (19, 52), (24, 47), (30, 46)), 2.6, 1.0, ramp)
    root(cv, ((45, 58), (45, 52), (40, 46), (34, 47)), 2.6, 1.0, ramp)
    return cv.image()


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites", "heartroot.png")
    sheet = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    sheet.paste(frame(False), (0, 0))
    sheet.paste(frame(True), (64, 0))
    sheet.save(out)
    print("heartroot drawn")


if __name__ == "__main__":
    main()
