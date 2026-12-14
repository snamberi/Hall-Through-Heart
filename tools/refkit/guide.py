"""A drawing guide for one object of the target picture, at game size.

    python3 tools/refkit/guide.py NAME OUT.png [zoom]

Takes the object's box from pieces.py, scales the picture's crop to the
size the sprite must have in the game (picture px / SCALE) and blows it up
`zoom` times (default 10) with a line around every art pixel and a number
every 10, so a sprite can be drawn pixel by pixel next to it. It is a
guide to look at, never a sprite: it is blurred on purpose.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pieces import PIECES, REF  # noqa: E402
from redraw import SCALE  # noqa: E402


def guide(name, z=10):
    x0, y0, x1, y1 = PIECES[name]["box"]
    crop = Image.open(REF).convert("RGB").crop((x0, y0, x1, y1))
    w, h = round((x1 - x0) / SCALE), round((y1 - y0) / SCALE)
    small = crop.resize((w, h), Image.LANCZOS)
    m = 24
    big = Image.new("RGB", (w * z + m, h * z + m), (20, 20, 24))
    big.paste(small.resize((w * z, h * z), Image.NEAREST), (m, m))
    d = ImageDraw.Draw(big)
    for i in range(w + 1):
        c = (230, 230, 230) if i % 10 == 0 else (70, 70, 70)
        d.line([(m + i * z, m), (m + i * z, m + h * z)], fill=c)
        if i % 10 == 0:
            d.text((m + i * z + 2, 6), str(i), fill=(230, 225, 210))
    for j in range(h + 1):
        c = (230, 230, 230) if j % 10 == 0 else (70, 70, 70)
        d.line([(m, m + j * z), (m + w * z, m + j * z)], fill=c)
        if j % 10 == 0:
            d.text((2, m + j * z + 2), str(j), fill=(230, 225, 210))
    return big, (w, h)


if __name__ == "__main__":
    img, size = guide(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 10)
    img.save(sys.argv[2])
    print(sys.argv[1], "sprite size %d x %d px" % size)
