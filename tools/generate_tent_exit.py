#!/usr/bin/env python3
"""Draws the way out of a tent: assets/sprites/tent_exit.png, one 64 px
frame in the props' framing (flat on the wall line, like the door).

The tent's own canvas (the colours of the "cloth" walls in
scripts/world/wall_faces.gd) parts in the middle: two flaps folded back
and tied with rope toggles, a sag of canvas over the gap, and through the
gap the bright day outside: sky over a strip of grass. A wooden stake and
a guy rope at each side, and the worn ground of the threshold.

Run from the project folder:  python3 tools/generate_tent_exit.py
"""
import os

from PIL import Image

W = H = 64
FACE = (168, 148, 107)
LIGHT = (204, 184, 140)
DARK = (102, 87, 61)
RIM = (219, 201, 158)
SEAM = (130, 112, 80)
OUTLINE = (52, 40, 28)
ROPE = (150, 118, 74)
ROPE_DARK = (98, 74, 44)
STAKE = (110, 80, 50)
STAKE_DARK = (70, 50, 32)
SKY_TOP = (150, 196, 228)
SKY_LOW = (204, 228, 236)
GRASS = (106, 150, 70)
GRASS_DARK = (78, 116, 52)
GROUND = (120, 96, 66)
GROUND_DARK = (92, 72, 48)


def main():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, c, a=255):
        if 0 <= x < W and 0 <= y < H:
            px[x, y] = c + (a,)

    left, right, top, bottom = 10, 53, 6, 58
    middle = (left + right) // 2
    # The canvas wall: vertical panels with seams and a little shading.
    for y in range(top, bottom):
        for x in range(left, right + 1):
            colour = FACE
            if (x - left) % 11 == 0:
                colour = SEAM
            elif (x - left) % 11 in (1, 2):
                colour = LIGHT
            if y < top + 3:
                colour = RIM if y == top + 1 else LIGHT
            put(x, y, colour)
    # The opening: a pointed gap that widens to the ground.
    for y in range(top + 10, bottom):
        t = (y - (top + 10)) / (bottom - top - 10)
        half = int(3 + t * 12)
        for x in range(middle - half, middle + half + 1):
            # The day outside: sky above, grass below the horizon.
            if y < 44:
                k = (y - (top + 10)) / 34.0
                colour = tuple(int(SKY_TOP[i] + (SKY_LOW[i] - SKY_TOP[i]) * k) for i in range(3))
            else:
                colour = GRASS if (x + y) % 5 else GRASS_DARK
            put(x, y, colour)
        # The inner edges of the flaps, in shade.
        put(middle - half - 1, y, DARK)
        put(middle + half + 1, y, DARK)
    # The flaps folded back to each side: a darker triangle of canvas
    # (the lining) under each rope toggle.
    for side in (-1, 1):
        for y in range(top + 12, bottom - 4):
            t = (y - (top + 12)) / (bottom - 4 - top - 12)
            half = int(3 + t * 12)
            edge = middle + side * (half + 2)
            depth = int(2 + (1 - abs(t - 0.45) * 2) * 5)
            for k in range(depth):
                x = edge + side * k
                put(x, y, DARK if k < depth - 1 else SEAM)
        # The tie: a rope band round the folded flap, with a wooden toggle.
        tie_y = top + 30
        tie_x = middle + side * 17
        for k in range(-3, 4):
            put(tie_x + k, tie_y, ROPE)
            put(tie_x + k, tie_y + 1, ROPE_DARK)
        put(tie_x, tie_y - 1, STAKE)
        put(tie_x, tie_y + 2, STAKE_DARK)
    # The sag of canvas over the top of the gap.
    for x in range(middle - 6, middle + 7):
        dip = int(2 - abs(x - middle) / 3)
        put(x, top + 9 + dip, DARK)
        put(x, top + 10 + dip, SEAM)
    # Outline round the canvas.
    for y in range(top, bottom):
        put(left - 1, y, OUTLINE)
        put(right + 1, y, OUTLINE)
    for x in range(left - 1, right + 2):
        put(x, top - 1, OUTLINE)
    # Stakes and guy ropes at the foot of each side.
    for x0, direction in ((left + 2, -1), (right - 2, 1)):
        for k in range(7):
            put(x0 + direction * k, bottom - 12 + k, ROPE)
        for y in range(bottom - 6, bottom + 2):
            put(x0 + direction * 7, y, STAKE)
            put(x0 + direction * 7 + 1, y, STAKE_DARK)
    # The worn threshold.
    for y in range(bottom, bottom + 4):
        for x in range(middle - 14, middle + 15):
            if abs(x - middle) < 14 - (y - bottom) * 2:
                put(x, y, GROUND if (x * 3 + y) % 7 else GROUND_DARK)
    # A few light glints of day on the flap edges.
    for y in range(top + 20, top + 40, 4):
        put(middle - 9, y, RIM)
        put(middle + 9, y + 2, RIM)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites", "tent_exit.png")
    img.save(out)
    print("tent exit drawn")


if __name__ == "__main__":
    main()
