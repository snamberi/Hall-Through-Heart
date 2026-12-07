#!/usr/bin/env python3
"""Treasure chests in four grades (texture pass, phase 8).

The same chest (tools/generate_flora.py chest()), its materials swapped
per grade, and each grade with touches of its own:

    0  Weathered: grey old boards, rusted bands, a plain iron lock
    1  Iron-bound: dark oak under heavy black iron, rows of studs
    2  Gilded: lacquered crimson with gold bands, a ruby in the lock
    3  Voidbound: black wood, violet-glowing bands, a crystal lock,
       motes of light drifting off it

Writes assets/sprites/chests.png: 8 frames of 64 x 64, grade * 2 + (1 if
open), as scripts/world/prop.gd (Prop.set_chest_grade) expects.

Run: python3 tools/generate_chests.py
"""
import os
import random

from PIL import Image

import generate_flora as gf
from generate_flora import C, ramp

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites")

GRADES = [
    {   # Weathered
        "CHEST_WOOD": ramp("a09a88", "7a7262", "544c40"), "CHEST_SIDE": ramp("6a6254", "544c40", "3a342a"),
        "IRON": ramp("9a8270", "6e5444", "463428"), "BRASS": ramp("b8b4ac", "8a8680", "5a5650"),
        "CHEST_LID": ramp("aca694", "857d6c", "5c5446"), "CHEST_LID_TOP": ramp("bcb6a4", "989080", "6e6656"),
        "CHEST_LINING": ramp("8a7a60", "6a5a44", "4a3e2e"), "CHEST_SHINE": "c0a890",
    },
    {   # Iron-bound
        "CHEST_WOOD": ramp("8a6040", "64432a", "40291a"), "CHEST_SIDE": ramp("54382a", "40291a", "2a1a10"),
        "IRON": ramp("7a7e8a", "3e424c", "22242a"), "BRASS": ramp("c8ccd6", "8a8e98", "50545e"),
        "CHEST_LID": ramp("94684a", "6c4a30", "48301e"), "CHEST_LID_TOP": ramp("a47a54", "80583a", "583a24"),
        "CHEST_LINING": ramp("4a5a8a", "2e3a64", "1c2442"), "CHEST_SHINE": "aab0bc",
    },
    {   # Gilded
        "CHEST_WOOD": ramp("c0444c", "8a2c37", "5c1c28"), "CHEST_SIDE": ramp("7a2430", "5c1c28", "3a1018"),
        "IRON": ramp("fff0a0", "e0b040", "966c1c"), "BRASS": ramp("ffe0e8", "e03050", "8a1428"),
        "CHEST_LID": ramp("cc5058", "9a3440", "66202c"), "CHEST_LID_TOP": ramp("dc6068", "b04450", "7a2a36"),
        "CHEST_LINING": ramp("4a6ad0", "2a3c9a", "18245e"), "CHEST_SHINE": "fff8d0",
    },
    {   # Voidbound
        "CHEST_WOOD": ramp("4a3e5c", "2e2640", "1a1426"), "CHEST_SIDE": ramp("2a2238", "1a1426", "0e0a16"),
        "IRON": ramp("e8c8ff", "a46cf0", "5c3690"), "BRASS": ramp("e8ffff", "6ae0f8", "2a7aa8"),
        "CHEST_LID": ramp("54466a", "362c4a", "201a2e"), "CHEST_LID_TOP": ramp("62527a", "443858", "2a2238"),
        "CHEST_LINING": ramp("8a5ad0", "5a3690", "341e5a"), "CHEST_SHINE": "ffffff",
    },
]


def _studs(img, colour, hi):
    """Rows of round studs across the front: the iron-bound chest."""
    px = img.load()
    for y in (40, 47, 54):
        for x in range(21, 38, 4):
            if px[x, y][3]:
                px[x, y] = hi
                px[x + 1, y] = colour
                px[x, y + 1] = colour


def _motes(img, seed):
    """Specks of violet light drifting up off the voidbound chest."""
    r = random.Random(seed)
    px = img.load()
    for _ in range(9):
        x, y = r.randrange(10, 54), r.randrange(2, 22)
        if px[x, y][3] == 0:
            px[x, y] = (200, 150, 255, 220)
            if r.random() < 0.5 and px[x, y - 1][3] == 0:
                px[x, y - 1] = (240, 220, 255, 160)


def draw(grade, open_lid):
    saved = {k: getattr(gf, k) for k in GRADES[grade]}
    for k, v in GRADES[grade].items():
        setattr(gf, k, v)
    try:
        img = gf.chest(open_lid)
    finally:
        for k, v in saved.items():
            setattr(gf, k, v)
    if grade == 1:
        _studs(img, C("2a2c32"), C("aab0bc"))
    if grade == 3:
        _motes(img, 7 + int(open_lid))
    return img


def main():
    # Redrawn in our own code (tools/decor_own.py chest_frame); draw() above
    # is the older chest.
    import decor_own
    sheet = Image.new("RGBA", (64 * 8, 64), (0, 0, 0, 0))
    for grade in range(4):
        for open_lid in (False, True):
            sheet.paste(decor_own.chest_frame(grade, open_lid), ((grade * 2 + int(open_lid)) * 64, 0))
    sheet.save(os.path.join(ROOT, "chests.png"))
    print("chests: 4 grades")


if __name__ == "__main__":
    main()
    # Everything but trees, houses and structures fits one tile.
    import fit_one_tile
    fit_one_tile.main()
