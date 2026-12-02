"""Rocks for the world, drawn with tools/rock_kit.py (texture pass, phase 5).

Replaces the first two frames of assets/sprites/nodes.png: the boulder that
stone and ore are mined from, and the ore drawn pale over it (tinted per ore
in game). The frames stay 64 px with the stone standing on the bottom rows,
as scripts/world/resource_node.gd expects.

    python3 tools/generate_rocks.py
"""
import os
import random

from PIL import Image

import rock_kit as rk

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
NODE = 64
MOSS = [(92, 120, 64, 255), (70, 96, 52, 255), (124, 146, 80, 255)]


def boulder():
    img = Image.new("RGBA", (NODE, NODE), (0, 0, 0, 0))
    rock = rk.Rock(NODE, NODE, 11, base="6c6878", moss=MOSS, facets=8.5)
    rock.mass(34, 37, 20, 19, 1.0)      # the main stone
    rock.mass(18, 49, 11, 9, 0.9)       # a stone leaning on its left
    rock.mass(48, 52, 8, 6, 0.8)        # a chunk at its right foot
    info = rock.draw(img)
    t = rock.tones
    # Pebbles kicked about its foot.
    rk.pebble(img, 7, 56, 4, 3, t)
    rk.pebble(img, 56, 57, 3, 2, t)
    rk.pebble(img, 30, 58, 3, 2, t)
    return img, info


def ore_overlay(info):
    """Crystal clusters breaking out of the stone and veins through it,
    pale so the game can tint them per ore."""
    img = Image.new("RGBA", (NODE, NODE), (0, 0, 0, 0))
    pale = [(255, 255, 255, 255), (232, 232, 232, 255), (196, 196, 196, 255), (150, 150, 150, 255)]

    def put(x, y, c):
        if (x, y) in info:
            img.putpixel((x, y), c)

    def crystal(x, y, h, lean):
        """A pointed crystal rising from (x, y): lit face left, shade right."""
        for k in range(h):
            half = max(0, int((h - k) / h * 2.2 + 0.4))
            cx = x + int(round(lean * k / h * 2))
            for dx in range(-half, half + 1):
                col = pale[0] if dx < 0 else pale[1] if dx == 0 else pale[2]
                if k == h - 1:
                    col = pale[0]
                img.putpixel((cx + dx, y - k), col)
            img.putpixel((cx + half + 1, y - k), pale[3])

    # Two clusters, set where the stone faces the viewer.
    for x, y, sizes in ((22, 34, (7, 5, 4)), (41, 45, (6, 4)), (16, 52, (4,))):
        for i, h in enumerate(sizes):
            crystal(x + i * 3 - 2, y + (i % 2), h, (-1, 1, 0)[i % 3])
    # Veins: thin bright lines wandering across the face.
    r = random.Random(5)
    for x0, y0, length in ((27, 24, 12), (38, 30, 10), (24, 44, 8)):
        x, y = x0, y0
        for _ in range(length):
            put(x, y, pale[1])
            put(x, y + 1, pale[3])
            x += 1
            y += r.choice((0, 0, 1, -1))
    # Glints.
    for x, y in ((33, 34), (45, 38), (19, 40)):
        put(x, y, pale[0])
    return img


def main():
    path = os.path.join(ROOT, "sprites", "nodes.png")
    sheet = Image.open(path).convert("RGBA")
    rock, info = boulder()
    clear = Image.new("RGBA", (NODE * 2, NODE), (0, 0, 0, 0))
    sheet.paste(clear, (0, 0))
    sheet.paste(rock, (0, 0))
    sheet.paste(ore_overlay(info), (NODE, 0))
    sheet.save(path)


if __name__ == "__main__":
    main()
