"""The user's target look (docs/style/target.png): a dark, rich forest-fantasy
in dense pixel art. This module redraws every element of that picture in
code at the game's pixel size (nothing is traced or sampled from it but
its colours), and lays them out as the picture does so the two can be
compared side by side.

    python3 tools/restyle/target.py OUT_DIR

writes OUT_DIR/target_scene.png (480 x 270 art pixels, shown at 3.5x like
the reference), OUT_DIR/target_compare.png (reference above, ours below)
and OUT_DIR/target_pieces.png.

What the look is made of:
  * near-black outlines (OUT) round characters, trees, buildings and props;
    the ground has none
  * dark olive ground, densely mottled, with clumps of lit grass blades and
    tiny flowers; darker toward the forest at the edges
  * firs of drooping needle tiers with lit yellow-green needle tips
  * gnarled old trees: twisted trunks, root flares, grooved bark, bare
    crooked limbs, some under crimson canopies
  * stone-and-timber buildings under mossy dark shingles, warm-lit windows
  * characters about 46 px tall
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from kit import rnd, rgb  # noqa: E402

W, H, TILE = 480, 270, 44
REF = os.path.join(ROOT, "docs", "style", "target.png")

from tgt_common import OUT, GROUND  # noqa: E402
from tgt_nature import tile, flower_patch, grass_clump, flagstone_path, fir, gnarled, leafy, fern  # noqa: E402
from tgt_build import (house, smoke, ruin, stone_block, stump, barrels, sign, mushrooms, skull,  # noqa: E402
                       yellow_plant)
from tgt_chars import hero, goblin  # noqa: E402


# ------------------------------------------------------------------ scene
def scene():
    img = Image.new("RGBA", (W, H))
    tiles = [tile(v) for v in range(12)]
    for ty in range(H // TILE + 1):
        for tx in range(W // TILE + 1):
            v = int(rnd("tile", tx, ty) * 12)
            img.alpha_composite(tiles[v], (tx * TILE, ty * TILE))
    img = flagstone_path(img, [(158, 134), (152, 150), (160, 166), (176, 180), (184, 196), (182, 214),
                               (186, 232), (198, 250), (208, 266), (212, 280)], half=10)
    kinds = ["red", "white", "orange", "pink", "red", "white", "yellow"]
    for k in range(60):
        x, y = 20 + rnd("fl", k) * 440, 110 + rnd("fm", k) * 150
        if 140 < x < 225 and y > 128 or 120 < x < 236 and y < 136 or 320 < x < 420 and y < 138:
            continue
        flower_patch(img, x, y, kinds[k % len(kinds)], n=5 + int(rnd("fn", k) * 6))
    for k in range(26):
        x, y = 10 + rnd("gc", k) * 460, 90 + rnd("gd", k) * 175
        if 140 < x < 225 and y > 128:
            continue
        grass_clump(img, int(x), int(y), 0.6 + 0.6 * rnd("ge", k), k)
    things = []

    def at(sprite_g, fx, fy, shadow=None, flip=False):
        spr, g = sprite_g[0], sprite_g[1]
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT) if flip else spr

        def draw():
            if shadow:
                layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ImageDraw.Draw(layer).ellipse((fx - shadow[0], fy - shadow[1], fx + shadow[0], fy + shadow[1]),
                                              fill=(6, 8, 6, 120))
                img.alpha_composite(layer)
            img.alpha_composite(spr, (int(fx - spr.width // 2), int(fy - g)))
        things.append((fy, draw))

    hs = house()
    hx, hy = 177, 130
    at(hs, hx, hy, (58, 5))
    o = (hx - hs[0].width // 2, hy - hs[1])
    window, lantern, chimney = [(o[0] + p[0], o[1] + p[1]) for p in hs[2:5]]
    for (fx, fy, hgt, seed) in ((18, 112, 74, 1), (68, 250, 66, 2), (12, 274, 70, 3), (72, 44, 62, 4),
                                (268, 58, 72, 5), (338, 96, 80, 6), (454, 124, 80, 7), (436, 184, 68, 8),
                                (346, 274, 64, 9), (418, 274, 72, 10), (472, 274, 66, 11), (122, 24, 54, 12),
                                (212, 22, 56, 13), (300, 20, 54, 14), (382, 40, 56, 15), (472, 62, 62, 16),
                                (36, 20, 50, 17), (172, 8, 46, 18)):
        at(fir(hgt, seed), fx, fy, (12, 3))
    at(gnarled(96, 21, "red", 130), 40, 70, (20, 4))
    at(gnarled(104, 22, "red", 160), 404, 84, (24, 4))
    at(gnarled(120, 23, None, 130), 46, 220, (16, 4))
    at(gnarled(118, 24, None, 120), 452, 262, (16, 4))
    at(gnarled(66, 25, None, 64), 108, 122, (8, 3))
    at(gnarled(70, 26, None, 64), 246, 122, (8, 3))
    at(gnarled(70, 27, None, 74), 372, 272, (8, 3))
    at(leafy(58, 31), 112, 274, (18, 4))
    at(leafy(44, 32), 150, 280, (12, 3))
    for k, (x, y) in enumerate(((28, 150), (84, 196), (300, 268), (250, 270), (470, 150), (12, 236), (396, 214))):
        at(fern(k, 0.9 + 0.3 * rnd("fs", k)), x, y)
    at(ruin(), 374, 136, (36, 4))
    for k, (x, y) in enumerate(((70, 116), (98, 42), (140, 214), (356, 168), (284, 252), (460, 100), (446, 228))):
        at(stone_block(k), x, y, (8, 2))
    at(stump(0), 340, 207, (12, 3))
    at(stump(1), 312, 240, (12, 3))
    at(stump(2), 106, 138, (12, 3))
    at(yellow_plant(), 104, 130)
    at(barrels(), 244, 135, (16, 3))
    at(sign(), 198, 150, (6, 2))
    for k, (x, y, n) in enumerate(((56, 68, 2), (54, 200, 3), (374, 142, 2), (122, 150, 1), (276, 76, 1))):
        at(mushrooms(n, k), x, y)
    at(skull(), 108, 182)
    at(hero(), 221, 192, (10, 3))
    at(goblin(), 302, 195, (12, 3))
    for _, draw in sorted(things, key=lambda t: t[0]):
        draw()
    smoke(img, chimney[0], chimney[1] - 3)
    return light(img, window, lantern)


def light(img, window, lantern):
    """Dusk: darker toward the forest edges (stepped, dithered between the
    steps), warm light from the window and lantern, a few fireflies."""
    a = np.asarray(img).astype(float)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot((xx - 230) / 270, (yy - 160) / 170)
    chk = ((xx + yy) % 2 == 0)
    level = np.where(d < 0.55, 1.0, np.where(d < 0.75, 0.86, np.where(d < 0.92, 0.72, 0.6)))
    edge = np.where(d < 0.55, 0, np.where(d < 0.75, 0.55, np.where(d < 0.92, 0.75, 0.92)))
    dith = np.where(chk & (np.abs(d - edge) < 0.02), 0.07, 0.0)
    mult = (level + dith)[..., None] * np.array([0.92, 0.95, 1.0])
    warm = np.zeros((H, W))
    for (x, y), r in ((window, 46), (lantern, 30)):
        dd = np.hypot(xx - x, (yy - y) * 1.3) / r
        warm = np.maximum(warm, np.where(dd < 0.4, 1.0, np.where(dd < 0.7, 0.6, np.where(dd < 1.0, 0.3, 0.0))))
    mult = mult + warm[..., None] * np.array([0.32, 0.18, 0.02])
    a[..., :3] = np.clip(a[..., :3] * mult, 0, 255)
    out = Image.fromarray(a.astype(np.uint8), "RGBA")
    for k in range(14):
        x, y = int(20 + rnd("ff", k) * 440), int(20 + rnd("fg", k) * 230)
        out.putpixel((x, y), rgb("f0e070") + (255,))
        if k % 3 == 0:
            out.putpixel((x + 1, y), rgb("b0a040") + (255,))
    return out


def pieces():
    items = [house()[0], fir(80, 1)[0], gnarled(104, 22, "red", 160)[0], gnarled(120, 23, None, 130)[0],
             leafy(58, 31)[0], ruin()[0], hero()[0], goblin()[0], stone_block()[0],
             stump()[0], barrels()[0], sign()[0], mushrooms()[0], skull()[0]]
    w = sum(i.width for i in items) + 6 * (len(items) + 1)
    h = max(i.height for i in items) + 12
    out = Image.new("RGBA", (w, h), rgb(GROUND[3]) + (255,))
    x = 6
    for it in items:
        out.alpha_composite(it, (x, h - 6 - it.height))
        x += it.width + 6
    return out.resize((w * 3, h * 3), Image.NEAREST)


def main(out):
    os.makedirs(out, exist_ok=True)
    sc = scene()
    big = sc.resize((W * 7 // 2, H * 7 // 2), Image.NEAREST)
    big.save(os.path.join(out, "target_scene.png"))
    if os.path.exists(REF):
        ref = Image.open(REF).convert("RGBA").resize(big.size, Image.LANCZOS)
        both = Image.new("RGBA", (big.width, big.height * 2 + 8), (20, 18, 24, 255))
        both.alpha_composite(ref, (0, 0))
        both.alpha_composite(big, (0, big.height + 8))
        both.save(os.path.join(out, "target_compare.png"))
    pieces().save(os.path.join(out, "target_pieces.png"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
