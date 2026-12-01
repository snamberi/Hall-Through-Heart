#!/usr/bin/env python3
"""Draws a heartroot into assets/sprites/heartroot.png: two 64 px frames
in the decorations' own framing (ground on row 58).

A heartroot is a knot of the dead god's veins breaking the ground: thick
roots arching up out of a mound of cracked earth and wrapping round a
heart-shaped bulb. Asleep, the bulb is grey and withered and the cracks
dark; awake, it is swollen red with bright veins and a wet glint, and the
cracks in the earth glow.

Run from the project folder:  python3 tools/generate_heartroot.py
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_art as GA  # noqa: E402

E, R = GA.E, GA.R

GA.PALETTE.update({
    "soil": ["6e5440", "52402e", "382a1e"],
    "soil_crack": ["2a1e16", "22180f", "1a120a"],
    "crack_glow": ["ff8a70", "e04a3a", "a02028"],
    "root": ["8a6a52", "6a4e3a", "4a3426"],
    "root_red": ["a04a46", "7a2e32", "521a22"],
    "bulb_dead": ["9a8c84", "766a64", "524844"],
    "bulb": ["e0555a", "b3242e", "7a1620"],
    "bulb_vein": ["ffb0a0", "ff7060", "d04040"],
    "shine_w": ["ffffff", "f4f6f8", "dde2e8"],
})


def roots_parts(awake):
    root = "root_red" if awake else "root"
    bulb = "bulb" if awake else "bulb_dead"
    crack = "crack_glow" if awake else "soil_crack"
    parts = [
        # The mound and the cracks running out from it.
        ("soil", E(1, 33, 43, 46)),
        (crack, [(4, 40), (10, 38.6), (11, 39.4), (5, 41)]),
        (crack, [(33, 39), (40, 41), (39.4, 41.8), (32.6, 39.8)]),
        (crack, [(15, 43), (19, 41.4), (19.6, 42), (16, 43.8)]),
        (crack, [(27, 42), (31, 44), (30.2, 44.6), (26.6, 42.8)]),
        # Roots arching up out of the ground on either side.
        (root, [(2, 41), (4, 33), (9, 27), (14, 26), (13.4, 29), (9.6, 30.4), (6.6, 35), (6, 41.4)]),
        (root, [(42, 41), (40.6, 32), (36, 26), (31, 25.4), (31.4, 28.6), (35, 30), (37.4, 35), (38.4, 41.6)]),
        (root, [(10, 43), (11, 37), (15, 33), (17, 35), (14, 38), (13.6, 43.4)]),
        (root, [(34, 43.4), (33, 37), (29, 33.6), (27.4, 35.6), (30.4, 38), (30.6, 43.6)]),
        # The bulb: a heart, its two lobes and point, held by the roots.
        (bulb, E(12, 14, 23.6, 27)),
        (bulb, E(20.4, 14, 32, 27)),
        (bulb, [(12.6, 23), (31.4, 23), (22, 38)]),
        # Roots wrapping over it.
        (root, [(13, 27), (17, 24), (22, 25.6), (26, 23.4), (31, 26.6), (30.2, 28), (26, 26), (22, 28), (17, 26.6), (13.8, 28.6)]),
        (root, [(21.2, 15.6), (22.8, 15.6), (23.2, 26), (22.4, 34), (21.4, 34), (21, 26)]),
    ]
    if awake:
        parts += [
            ("bulb_vein", [(15, 18), (17.6, 17.4), (18, 18.4), (15.6, 19.6)]),
            ("bulb_vein", [(26, 20), (29, 18.4), (29.4, 19.4), (26.6, 21)]),
            ("bulb_vein", [(18, 29), (20.6, 31.4), (20, 32), (17.4, 29.8)]),
            ("shine_w", R(15, 15.6, 17, 16.6)),
            ("shine_w", R(24, 15.6, 25, 16.6)),
        ]
    else:
        parts += [
            ("soil_crack", [(15, 18), (18, 21), (17.4, 21.8), (14.6, 19)]),
            ("soil_crack", [(27, 19), (25, 23), (24.4, 22.6), (26.4, 18.6)]),
        ]
    return parts


def frame(awake):
    rig = {"root": dict(parent=None, pivot=(22, 41), parts=roots_parts(awake))}
    image = GA.draw_frame(rig, ["root"], {"shadow": (22, 20, 0)}, shadow=True, rich=True)
    # The rig's ground (row 41 of its box) lands on row 71 of the 96 px
    # frame; the decorations stand on row 58 of 64.
    return image.crop((16, 13, 80, 77))


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites", "heartroot.png")
    sheet = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    sheet.paste(frame(False), (0, 0))
    sheet.paste(frame(True), (64, 0))
    sheet.save(out)
    print("heartroot drawn")


if __name__ == "__main__":
    main()
