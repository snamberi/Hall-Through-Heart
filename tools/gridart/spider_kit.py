"""What the two spiders share (giant_spider.py, web_spider.py): every pose is
a whole grid of pixel rows, laid on the frame with its top-left corner at
(X0 + ox, Y0 + oy), over a soft black ground shadow like the old sheet's.

A frame of a row is (pose, dx, dy): the pose to show and how far it moves.
"""
from gridart.kit import Frame, Part

X0, Y0 = 14, 16  # where the poses' grid origin sits in the 96 px frame
GROUND = 72
SHADOW = {"s": "#0000003c", "S": "#00000069"}

# The ten poses: 0 and 1 stand, 2, 3, 6 and 7 walk, 4 rears, 5 strikes,
# 8 crouches low and 9 lies dead with its legs folded.
ANIM = {
    "idle": [(0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 0, 0)],
    "walk": [(2, 0, 0), (3, 0, 0), (6, 0, 0), (7, 0, 0), (2, 0, 0), (3, 0, 0), (6, 0, 0), (7, 0, 0)],
    "windup": [(0, 0, 0), (4, -1, 0), (4, -2, 0), (4, -2, 0), (4, -2, 0), (4, -2, 0)],
    "lunge": [(5, 3, 0), (5, 7, 0), (5, 8, 0), (5, 6, 0), (0, 3, 0), (0, 1, 0)],
    "hurt": [(8, -3, 0), (1, -2, 0), (0, -1, 0)],
    "death": [(1, -2, 0), (8, -1, 0), (8, -1, 0), (9, -1, 0), (9, -1, 0), (9, -1, 0), (9, -1, 0), (9, -1, 0)],
    "rest": [(8, 0, 0), (8, 0, 0), (8, 0, 0), (8, 0, 0)],
    "scratch": [(0, 0, 0), (2, 0, 0), (0, 0, 0), (3, 0, 0)],
    "stretch": [(0, 0, 0), (4, 0, 0), (4, 0, 0), (0, 0, 0)],
}


def parts(poses):
    """{pose: (ox, oy, text)} -> {pose: (ox, oy, Part)}."""
    return {k: (ox, oy, Part(text, anchor=(0, 0))) for k, (ox, oy, text) in poses.items()}


def shadow(fr, cx):
    """A soft oval of shade on the ground under the body, darker in its middle."""
    for y in range(GROUND - 3, GROUND + 5):
        for x in range(int(cx) - 22, int(cx) + 23):
            dx, dy = x + 0.5 - cx, y + 0.5 - (GROUND + 1)
            if (dx / 12.5) ** 2 + (dy / 1.7) ** 2 <= 1:
                fr.px(x, y, "S")
            elif (dx / 20.0) ** 2 + (dy / 3.0) ** 2 <= 1:
                fr.px(x, y, "s")


def draw(table, centres, anim, i):
    pose, dx, dy = ANIM[anim][i]
    ox, oy, part = table[pose]
    fr = Frame(96)
    shadow(fr, X0 + centres[pose] + dx)
    fr.put(part, X0 + ox + dx, Y0 + oy + dy)
    return fr
