"""Review sheets for the cut pieces.

    python3 tools/refkit/review.py PIECES_DIR OUT.png [names...]

For each piece: the picture's box with the cut edge drawn in cyan, and the
piece alone on magenta (so any left-over ground or hole shows).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pieces import PIECES, REF  # noqa: E402


def main(src, out, names, z=2, grid=False):
    ref = Image.open(REF).convert("RGB")
    meta = json.load(open(os.path.join(src, "pieces.json")))
    rows = []
    for n in names:
        p = PIECES[n]
        x0, y0, x1, y1 = p["box"]
        box = np.asarray(ref.crop(p["box"])).copy()
        piece = Image.open(os.path.join(src, n + ".png"))
        ax, ay = meta[n]["at"]
        full = np.zeros(box.shape[:2], bool)
        a = np.asarray(piece)[..., 3] > 0
        full[ay - y0:ay - y0 + a.shape[0], ax - x0:ax - x0 + a.shape[1]] = a
        edge = full & ~ndi.binary_erosion(full)
        box[edge] = (0, 255, 255)
        left = Image.fromarray(box).resize((box.shape[1] * z, box.shape[0] * z), Image.NEAREST)
        if grid:
            d = ImageDraw.Draw(left, "RGBA")
            for x in range(x0 - x0 % 10 + 10, x1, 10):
                X = (x - x0) * z
                d.line([(X, 0), (X, left.height)], fill=(255, 255, 0, 150 if x % 50 == 0 else 60))
                if x % 50 == 0:
                    d.text((X + 2, 2), str(x), fill=(255, 255, 0))
            for y in range(y0 - y0 % 10 + 10, y1, 10):
                Y = (y - y0) * z
                d.line([(0, Y), (left.width, Y)], fill=(255, 255, 0, 150 if y % 50 == 0 else 60))
                if y % 50 == 0:
                    d.text((2, Y + 2), str(y), fill=(255, 255, 0))
        right = Image.new("RGBA", (box.shape[1], box.shape[0]), (255, 0, 255, 255))
        right.alpha_composite(piece, (ax - x0, ay - y0))
        right = right.resize(left.size, Image.NEAREST)
        row = Image.new("RGB", (left.width * 2 + 6, left.height), (255, 255, 255))
        row.paste(left, (0, 0))
        row.paste(right.convert("RGB"), (left.width + 6, 0))
        rows.append(row)
    w = max(r.width for r in rows)
    h = sum(r.height for r in rows) + 6 * len(rows)
    sheet = Image.new("RGB", (w, h), (255, 255, 255))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 6
    sheet.save(out)


if __name__ == "__main__":
    args = sys.argv[3:]
    grid = "--grid" in args
    z = 3 if "--big" in args else 2
    args = [a for a in args if not a.startswith("--")]
    main(sys.argv[1], sys.argv[2], args or list(PIECES), z, grid)
