#!/usr/bin/env python3
"""The trees, bushes and tall plants redrawn from the user's reference sheet
(tools/reference/trees.png), each turned into native pixel art for its
frame: cut out of the magenta, shrunk by area to the game's pixel size,
reduced to a small set of its own colours, cleaned of lone pixels, given
the ink outline and the game's flat ground shadow, then the four sway
frames (tools/sway.py).

The reference lists everything in the order of Flora.Tall (after the walls,
chains, water and cliff that open its first row), then five flowers.

    python3 tools/trees_reference.py            writes the tall, grand and small sheets

Runs at the end of generate_flora.write_flora_sheets() and
generate_trees.main(), so no later step draws the old trees back.
    python3 tools/trees_reference.py --preview OUT.png
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from style.palette import INK, rgb  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "reference", "trees.png")
SPRITES = os.path.join(HERE, "..", "assets", "sprites")

TALL = ["OAK", "OAK_2", "DEAD", "PINE", "SNOW_PINE", "THORN", "CRIMSON", "MUSHROOM", "BONE", "CHARRED", "CRYSTAL", "SALT", "WILLOW", "CACTUS",
        "BUSH", "BERRY_BUSH", "SNOW_BUSH", "THORN_BUSH", "DRY_SHRUB", "FUNGAL_BUSH",
        "BROAD_OAK", "TALL_OAK", "SLENDER_PINE", "SLENDER_SNOW_PINE", "SQUAT_PINE", "AUTUMN_OAK", "CHERRY", "RED_MAPLE",
        "GREAT_OAK", "BIRCH", "APPLE", "BEECH", "GREAT_WILLOW", "CYPRESS", "GREAT_FIR", "GREAT_SNOW_FIR", "MOUNTAIN_PINE", "PALM",
        "BLOODWOOD", "THORNWOOD", "SPORE_TREE", "ASH_HUSK", "FALLEN_LOG"]
FIRST_GRAND = TALL.index("GREAT_OAK")
BUSHES = {"BUSH", "BERRY_BUSH", "SNOW_BUSH", "THORN_BUSH", "DRY_SHRUB", "FUNGAL_BUSH"}
SKIP = 11           # the walls, chains, water tiles and cliff before the first tree

# Frames and where the foot stands in them (Flora.tall_offset: -42 / -58).
TALL_FRAME, TALL_FOOT = (64, 96), 90
GRAND_FRAME, GRAND_FOOT = (96, 128), 122
# How many reference pixels make one game pixel (the reference is drawn at
# about 2.5 screen pixels per art pixel); bushes are drawn as large as
# trees there and are brought down to bush size (style guide: 20-30 px).
TREE_STEP = 2.2
GRAND_STEP = 1.55
BUSH_HEIGHT = 30
# Colour budgets (docs/STYLE_GUIDE.md): trees and bushes 16, great trees 20.
COLOURS, GRAND_COLOURS = 15, 19   # plus the ink


def _background(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    magenta = (r > 150) & (b > 150) & (g < 0.62 * np.minimum(r, b)) & (np.abs(r - b) < 70)
    # The reference's shadows and fringes are magenta darkened or blended.
    dark_magenta = (np.abs(r - b) < 45) & (g < 0.5 * np.minimum(r, b)) & (r > 50)
    return magenta | dark_magenta


def objects():
    im = np.array(Image.open(REF).convert("RGB")).astype(int)
    bg = _background(im)
    lab, _n = ndimage.label(ndimage.binary_dilation(~bg, iterations=3))
    boxes = []
    for s in ndimage.find_objects(lab):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if (y1 - y0) * (x1 - x0) > 900:
            boxes.append((y0, x0, y1, x1))
    boxes.sort(key=lambda t: (t[0] + t[2]) / 2)
    rows = []
    for bx in boxes:
        cy = (bx[0] + bx[2]) / 2
        if rows and abs(cy - rows[-1][0]) < 60:
            rows[-1][1].append(bx)
        else:
            rows.append([cy, [bx]])
    order = []
    for _cy, lst in rows:
        order += sorted(lst, key=lambda t: t[1])
    return im, bg, order


def convert(im, bg, box, scale, colours=None):
    """One reference drawing as native pixel art (RGBA), outline included."""
    y0, x0, y1, x1 = box
    rgb_ = im[y0:y1, x0:x1].astype(np.uint8)
    mask = (~bg[y0:y1, x0:x1]).astype(np.uint8) * 255
    # Drop specks: keep the big connected parts.
    lab, n = ndimage.label(mask > 0)
    if n > 1:
        sizes = ndimage.sum(mask > 0, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 40])
        mask = (keep * 255).astype(np.uint8)
    ys, xs = np.nonzero(mask)
    rgb_ = rgb_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    mask = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = mask.shape
    tw, th = max(4, round(w * scale)) - 2, max(4, round(h * scale)) - 2   # room for the outline
    # Area-average the colour over opaque pixels only, so no magenta bleeds in.
    pic = Image.fromarray(rgb_)
    m = Image.fromarray(mask)
    premult = Image.fromarray((rgb_ * (mask[..., None] / 255.0)).astype(np.uint8)).resize((tw, th), Image.BOX)
    cover = np.array(m.resize((tw, th), Image.BOX)).astype(float) / 255.0
    col = np.array(premult).astype(float) / np.maximum(cover[..., None], 1e-3)
    col = np.clip(col, 0, 255).astype(np.uint8)
    solid = cover >= 0.5
    # A small set of the drawing's own colours.
    q = Image.fromarray(col).quantize(colors=colours or COLOURS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    q = np.array(q)
    # Lone pixels take the colour most of their neighbours have.
    out = q.copy()
    for y in range(th):
        for x in range(tw):
            if not solid[y, x]:
                continue
            near = [tuple(q[y + dy, x + dx]) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                    if (dy or dx) and 0 <= y + dy < th and 0 <= x + dx < tw and solid[y + dy, x + dx]]
            if len(near) >= 6 and tuple(q[y, x]) not in near:
                out[y, x] = max(set(near), key=near.count)
    # Fill pinholes in the silhouette.
    solid = ndimage.binary_closing(solid, iterations=1) & ndimage.binary_dilation(solid) | solid
    canvas = np.zeros((th + 2, tw + 2, 4), np.uint8)
    canvas[1:-1, 1:-1, :3] = out
    canvas[1:-1, 1:-1, 3] = np.where(solid, 255, 0)
    # The ink outline, outside the silhouette.
    filled = canvas[..., 3] > 0
    ring = ndimage.binary_dilation(filled) & ~filled
    canvas[ring] = rgb(INK) + (255,)
    return Image.fromarray(canvas, "RGBA")


def convert_small(im, bg, box, scale, colours=16):
    """For things shrunk a long way (flowers): reduce the drawing to a few
    colours first, then give each game pixel the colour most of its area
    has, so petals keep their own colour instead of an average muddied by
    the outline."""
    y0, x0, y1, x1 = box
    rgb_ = im[y0:y1, x0:x1].astype(np.uint8)
    a = im[y0:y1, x0:x1]
    # The magenta fringe round a small drawing: red and blue both well
    # above green (no flower here is that colour; it turned the tulips pink).
    fringe = ((a[..., 0] - a[..., 1]) > 80) & ((a[..., 2] - a[..., 1]) > 50)
    solid_src = ~bg[y0:y1, x0:x1] & ~fringe
    ys, xs = np.nonzero(solid_src)
    rgb_ = rgb_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    solid_src = solid_src[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = solid_src.shape
    q = np.array(Image.fromarray(rgb_).quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB"))
    tw, th = max(3, round(w * scale)) - 2, max(3, round(h * scale)) - 2
    out = np.zeros((th, tw, 3), np.uint8)
    solid = np.zeros((th, tw), bool)
    for ty in range(th):
        for tx in range(tw):
            sy0, sy1 = int(ty * h / th), max(int(ty * h / th) + 1, int((ty + 1) * h / th))
            sx0, sx1 = int(tx * w / tw), max(int(tx * w / tw) + 1, int((tx + 1) * w / tw))
            block = solid_src[sy0:sy1, sx0:sx1]
            if block.mean() < 0.45:
                continue
            cols = q[sy0:sy1, sx0:sx1][block]
            # Skip the near-black outline when the block has any other colour.
            light = cols[cols.max(axis=1) > 60]
            pick = light if len(light) > len(cols) * 0.25 else cols
            vals, counts = np.unique(pick.reshape(-1, 3), axis=0, return_counts=True)
            out[ty, tx] = vals[counts.argmax()]
            solid[ty, tx] = True
    canvas = np.zeros((th + 2, tw + 2, 4), np.uint8)
    canvas[1:-1, 1:-1, :3] = out
    canvas[1:-1, 1:-1, 3] = np.where(solid, 255, 0)
    filled = canvas[..., 3] > 0
    ring = ndimage.binary_dilation(filled) & ~filled
    canvas[ring] = rgb(INK) + (255,)
    return Image.fromarray(canvas, "RGBA")


def place(sprite, frame, foot, shadow=True):
    fw, fh = frame
    out = Image.new("RGBA", frame, (0, 0, 0, 0))
    if shadow:
        rx = max(6, int(sprite.width * 0.38))
        sh = Image.new("RGBA", frame, (0, 0, 0, 0))
        px = sh.load()
        for y in range(foot - 4, foot + 5):
            for x in range(fw):
                u, v = (x - fw / 2) / rx, (y - foot) / 4.0
                if u * u + v * v <= 1 and 0 <= y < fh:
                    px[x, y] = (0, 0, 0, 70)
        out.alpha_composite(sh)
    x = (fw - sprite.width) // 2
    y = foot - sprite.height + 2
    out.alpha_composite(sprite, (x, max(0, y)))
    return out


def pictures():
    im, bg, order = objects()
    trees = order[SKIP:SKIP + len(TALL)]
    result = []
    for k, name in enumerate(TALL):
        y0, x0, y1, x1 = trees[k]
        grand = k >= FIRST_GRAND
        frame, foot = (GRAND_FRAME, GRAND_FOOT) if grand else (TALL_FRAME, TALL_FOOT)
        if name in BUSHES:
            scale = BUSH_HEIGHT / (y1 - y0)
        else:
            scale = 1.0 / (GRAND_STEP if grand else TREE_STEP)
        # Fit the frame: a pixel of margin each side for the sway.
        scale = min(scale, (frame[0] - 6) / (x1 - x0), (foot - 4) / (y1 - y0))
        sprite = convert(im, bg, trees[k], scale, GRAND_COLOURS if grand else COLOURS)
        result.append((name, place(sprite, frame, foot)))
    return result


FLOWER_HEIGHT = 25     # small ground plants: in a 32 x 32 cell, foot on row 29
SMALL_FOOT = 29


def flowers():
    """The five flowers after the trees, for the first five cells of the
    small sheet (white daisies, red tulips, bluebells, lupines, yellow
    lilies), with no shadow (ground cover lies flat on the ground)."""
    im, bg, order = objects()
    out = []
    for box in order[SKIP + len(TALL):SKIP + len(TALL) + 5]:
        y0, x0, y1, x1 = box
        scale = min(FLOWER_HEIGHT / (y1 - y0), 28 / (x1 - x0))
        out.append(place(convert_small(im, bg, box, scale), (32, 32), SMALL_FOOT, shadow=False))
    return out


def main(argv):
    import sway
    pics = pictures()
    if argv[:1] == ["--preview"]:
        cols = 8
        w, h = 96, 128
        sheet = Image.new("RGBA", (cols * w, ((len(pics) + cols - 1) // cols) * h), (70, 90, 60, 255))
        for i, (_n, p) in enumerate(pics):
            sheet.alpha_composite(p, (i % cols * w + (w - p.width) // 2, i // cols * h + (h - p.height)))
        sheet.save(argv[1])
        return
    tall_path = os.path.join(SPRITES, "flora_tall.png")
    grand_path = os.path.join(SPRITES, "flora_grand.png")
    tall = Image.open(tall_path).convert("RGBA")
    grand = Image.open(grand_path).convert("RGBA")
    import generate_flora as GF
    import generate_trees as GT
    for k, (name, pic) in enumerate(pics):
        if k < FIRST_GRAND:
            kind, reach = GF.tall_sway(k)
            frames = sway.frames(pic, kind, reach, seed=k + 1)
            fw, fh = TALL_FRAME
            for f, fr in enumerate(frames):
                tall.paste((0, 0, 0, 0), (k * fw, f * fh, k * fw + fw, f * fh + fh))
                tall.paste(fr, (k * fw, f * fh))
        else:
            g = k - FIRST_GRAND
            kind, reach = GT.grand_sway(g)
            frames = sway.frames(pic, kind, reach, seed=g + 1)
            fw, fh = GRAND_FRAME
            for f, fr in enumerate(frames):
                grand.paste((0, 0, 0, 0), (g * fw, f * fh, g * fw + fw, f * fh + fh))
                grand.paste(fr, (g * fw, f * fh))
    tall.save(tall_path)
    grand.save(grand_path)
    small_path = os.path.join(SPRITES, "flora_small.png")
    small = Image.open(small_path).convert("RGBA")
    for k, pic in enumerate(flowers()):
        small.paste((0, 0, 0, 0), (k * 32, 0, k * 32 + 32, 32))
        small.paste(pic, (k * 32, 0))
    small.save(small_path)
    print("trees and flowers redrawn from the reference:", len(pics), "+ 5")


if __name__ == "__main__":
    main(sys.argv[1:])
