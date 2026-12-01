#!/usr/bin/env python3
"""Draws a wayfarers' caravan wagon into assets/sprites/caravan.png: a
covered wagon seen from the side, its canvas stretched over hoops, crates
and sacks showing at the open back, a driver on the box with the reins,
and shafts reaching forward to where the pony walks (the pony is the
mounts' own pony, drawn beside it in the game).

Rows: rolling (four frames, the spoked wheels turning a quarter round
between them and the bed bobbing on its axles), standing (one frame).

Run from the project folder:  python3 tools/generate_caravan.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_art as GA  # noqa: E402

E, R = GA.E, GA.R

GA.PALETTE.update({
    "canvas": ["f2e8d0", "d8c8a4", "a8966e"],
    "canvas_rib": ["b49a70", "94784e", "6a5434"],
    "plank": ["b08458", "8a6440", "5e422a"],
    "plank_dark": ["6e4c30", "543822", "3a2616"],
    "rim": ["7a7a86", "5a5a66", "3c3c46"],
    "hollow": ["3a2c22", "2a2018", "1c140e"],
    "crate": ["c89a62", "a07644", "6e5030"],
    "sack": ["d8c08c", "b49a64", "806c44"],
    "tunic_w": ["6a8ab0", "4e6a8e", "364c68"],
    "hat": ["8a5a34", "6a4226", "482c18"],
})


def dome(x0, x1, top, base, steps=14):
    """The canvas cover: a rounded hood from x0 to x1, its crown at `top`."""
    points = []
    for k in range(steps + 1):
        a = math.pi * k / steps
        x = (x0 + x1) / 2 - math.cos(a) * (x1 - x0) / 2
        y = base - math.sin(a) ** 0.7 * (base - top)
        points.append((x, y))
    return points


def rib(x, top, base, x0, x1):
    """A hoop under the canvas, showing as a darker band across it."""
    a = math.acos(max(-1.0, min(1.0, ((x0 + x1) / 2 - x) / ((x1 - x0) / 2))))
    y = base - math.sin(a) ** 0.7 * (base - top)
    return ("canvas_rib", [(x - 0.7, y + 0.6), (x + 0.7, y + 0.6), (x + 0.7, base), (x - 0.7, base)])


def wheel(cx, cy, r):
    parts = [("rim", E(cx - r, cy - r, cx + r, cy + r)), ("plank", E(cx - r + 1.3, cy - r + 1.3, cx + r - 1.3, cy + r - 1.3)),
             ("hollow", E(cx - r + 2.4, cy - r + 2.4, cx + r - 2.4, cy + r - 2.4))]
    for k in range(4):
        a = math.pi * k / 4
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy * 0.7, dx * 0.7
        reach = r - 1.6
        parts.append(("plank", [(cx - dx * reach + nx, cy - dy * reach + ny), (cx + dx * reach + nx, cy + dy * reach + ny),
                                (cx + dx * reach - nx, cy + dy * reach - ny), (cx - dx * reach - nx, cy - dy * reach - ny)]))
    parts.append(("rim", E(cx - 1.8, cy - 1.8, cx + 1.8, cy + 1.8)))
    return parts


X0, X1, TOP, BASE = -15.0, 31.0, 5.0, 26.0
WAGON = {
    "root": dict(parent=None, pivot=(10, 41), parts=[]),
    "shafts": dict(parent="root", pivot=(34, 30), parts=[
        ("plank_dark", [(31, 29), (56, 31.2), (56, 32.6), (31, 31)]),
        ("plank_dark", R(54, 30.4, 56.4, 33.4)),
    ]),
    "body": dict(parent="root", pivot=(10, 30), parts=[
        # The hood, its hoops, and the dark of the open back with the load.
        ("canvas", dome(X0, X1, TOP, BASE)),
        *[rib(x, TOP, BASE, X0, X1) for x in (-6.0, 8.0, 22.0)],
        ("hollow", E(-15.5, 10, -8.5, 34)),
        ("crate", R(-14, 18.5, -10, 25)), ("plank_dark", R(-14, 21.4, -10, 22)),
        ("sack", E(-13.5, 14.5, -9.5, 20)),
        # The bed: planks, a darker rail, iron straps, the box seat.
        ("plank", R(-16, 25, 33, 33.5)),
        ("plank_dark", R(-16, 25, 33, 26.2)),
        ("plank_dark", R(-16, 29.2, 33, 29.8)),
        ("plank_dark", R(-16, 32.6, 33, 33.6)),
        ("rim", R(-3, 25.4, -2, 33)), ("rim", R(19, 25.4, 20, 33)),
        ("plank", R(31, 20, 38, 26)), ("plank_dark", R(31, 20, 38, 21)), ("plank_dark", R(37, 20, 38, 33)),
        # A lantern hung at the front hoop.
        ("rim", R(29.6, 12, 30.4, 15)), ("guard", R(28.8, 15, 31.2, 18.4)),
    ]),
    "driver": dict(parent="body", pivot=(34, 20), parts=[
        ("tunic_w", [(31.5, 20.5), (36.5, 20.5), (37, 13.5), (34, 11.5), (31, 13.5)]),
        ("tunic_w", [(35.5, 14.5), (41, 18.5), (40.2, 19.8), (35, 17)]),
        ("skin", R(40, 18.2, 41.6, 19.8)),
        ("plank_dark", [(41, 19), (56, 28.5), (56, 29.3), (41, 19.8)]),
        ("skin", E(31.6, 5.6, 36.8, 11.8)),
        ("hat", [(30.2, 7.4), (38.2, 7.4), (38.2, 8.4), (30.2, 8.4)]),
        ("hat", E(31.6, 3.6, 36.4, 8)),
        ("hollow", R(35.4, 8.6, 36.2, 9.4)),
    ]),
    "wheel_b": dict(parent="root", pivot=(-6, 33.5), parts=wheel(-6, 33.5, 7.5)),
    "wheel_f": dict(parent="root", pivot=(23, 34.5), parts=wheel(23, 34.5, 6.5)),
}
ORDER = ["shafts", "body", "driver", "wheel_b", "wheel_f"]

ROLL = [{"root": (0, 0, 0), "body": (0, -(k % 2), 0), "wheel_b": (0, 0, 22.5 * k), "wheel_f": (0, 0, 26 * k),
         "shadow": (10, 30, 0)} for k in range(4)]
STAND = [{"shadow": (10, 30, 0)}]


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites", "caravan.png")
    GA.draw_sheet(WAGON, ORDER, [("roll", ROLL), ("stand", STAND)], rich=True).save(out)
    print("caravan drawn")


if __name__ == "__main__":
    main()
