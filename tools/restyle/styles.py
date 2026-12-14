"""The Gloomwood test scene in five candidate styles, each drawn with its own
shapes (tools/restyle/style_<name>.py): its own trees, ground texture,
house, props and hero, not a recolour of one set.

    python3 tools/restyle/styles.py OUT_DIR [name ...]

writes OUT_DIR/style_<n>_<name>.png at the game's 2x, OUT_DIR/pieces_<name>.png
(each piece alone at 3x) and style_all.png (all five at 1x). Nothing in
assets/ is written.

A style module gives: NAME, TITLE, tile(v) (44 x 44, 12 variants),
overlay(img) (the clearing and the path), trees() {"a": main, "s": smaller,
"b": the other kind}, bush(), house() (image, ground row, window x, y),
props() [((image, ground row), (x, y))], hero(), goblin_colour(r, g, b,
edge, is_outline), SHADOW (RGBA), GLOW (two hexes), and optionally
lights(...) and post(img, lights).
"""
import importlib
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from kit import rnd, rgb  # noqa: E402

NAMES = ["moody", "classic", "rich", "flat", "retro"]
W, H, TILE = 640, 360, 44
OUTLINE_IN_GOBLIN = (0x2a, 0x21, 0x40)

TREE_SPOTS = [(40, 70, "a"), (95, 40, "s"), (390, 60, "a"), (450, 92, "s"), (600, 120, "a"), (560, 70, "b"),
              (30, 250, "a"), (80, 330, "s"), (610, 300, "a"), (560, 352, "s"), (500, 180, "b"),
              (10, 150, "s"), (150, 20, "a"), (330, 30, "s"), (640, 200, "s"), (20, 370, "a"),
              (140, 380, "b"), (470, 380, "a"), (640, 380, "s")]
BUSH_SPOTS = [(150, 176), (330, 172), (420, 318), (190, 300)]
GLOWS = [(210, 110), (350, 140), (470, 210), (110, 200), (540, 250), (260, 300)]


def goblin(style):
    sheet = Image.open(os.path.join(ROOT, "assets", "sprites", "enemies", "goblin.png")).convert("RGBA")
    fr = np.asarray(sheet.crop((0, 0, 96, 96))).copy()
    a = fr[..., 3] > 0
    out = np.zeros_like(fr)
    for y in range(96):
        for x in range(96):
            if not a[y, x]:
                continue
            edge = any(not (0 <= x + dx < 96 and 0 <= y + dy < 96) or not a[y + dy, x + dx]
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            r, g, b = fr[y, x, :3]
            c = style.goblin_colour(int(r), int(g), int(b), edge, tuple(fr[y, x, :3]) == OUTLINE_IN_GOBLIN)
            if c is not None:
                out[y, x] = tuple(c) + (255,)
    return Image.fromarray(out, "RGBA")


def shadow(img, cx, cy, rx, ry, colour):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=colour)
    img.alpha_composite(layer)


def glow(img, x, y, colours, r=5):
    mid, core = rgb(colours[0]), rgb(colours[1])
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((x - r, y - r, x + r, y + r), fill=mid + (60,))
    d.ellipse((x - r // 2, y - r // 2, x + r // 2 + 1, y + r // 2 + 1), fill=mid + (110,))
    img.alpha_composite(layer)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        img.putpixel((x + dx, y + dy), core + (255,))


def scene(style):
    img = Image.new("RGBA", (W, H))
    tiles = [style.tile(v) for v in range(12)]
    for ty in range(H // TILE + 1):
        for tx in range(W // TILE + 1):
            v = int(rnd("tile", tx, ty) * 12)
            v = v if v >= 6 and rnd("feat", tx, ty) < 0.35 else v % 6
            img.alpha_composite(tiles[v], (tx * TILE, ty * TILE))
    img = style.overlay(img)
    things = []

    def at(sprite, g, fx, fy, shadow_r=None, flip=False):
        spr = sprite.transpose(Image.FLIP_LEFT_RIGHT) if flip else sprite
        def draw():
            if shadow_r:
                shadow(img, fx, fy, shadow_r[0], shadow_r[1], style.SHADOW)
            img.alpha_composite(spr, (int(fx - spr.width // 2), int(fy - g)))
        things.append((fy, draw))

    hs, hg, wx, wy = style.house()
    at(hs, hg, 236, 168, (62, 6))
    window = (236 - hs.width // 2 + wx, 168 - hg + wy)
    trees = style.trees()
    for fx, fy, kind in TREE_SPOTS:
        t, g = trees[kind]
        at(t, g, fx, fy, (15, 4))
    bs, bg = style.bush()
    for fx, fy in BUSH_SPOTS:
        at(bs, bg, fx, fy, (11, 3))
    lantern_at = None
    for (p, g), (fx, fy) in style.props():
        at(p, g, fx, fy, (max(4, p.width // 3), 2))
        if p.height >= 26 and p.width <= 14:
            lantern_at = (fx, fy - g + 4)
    hero, hgr = style.hero()
    at(hero, hgr, 300, 238, (7, 2))
    at(goblin(style), 72, 380, 252, (8, 2), flip=True)
    for _, draw in sorted(things, key=lambda t: t[0]):
        draw()
    for x, y in GLOWS:
        glow(img, x, y, style.GLOW)
    if hasattr(style, "post"):
        lights = style.lights(window, lantern_at or window, (372, 196), GLOWS) if hasattr(style, "lights") else []
        img = style.post(img, lights)
    return img


def pieces(style):
    items = [style.house()[0].crop((40, 100, 216, 256))]
    tr = style.trees()
    items += [tr["a"][0], tr["b"][0], style.bush()[0], style.hero()[0], goblin(style).crop((16, 16, 80, 80))]
    items += [p for (p, g), _ in style.props()][:4]
    items += [style.tile(v) for v in (0, 4, 8, 11)]
    w = sum(i.width for i in items) + 6 * (len(items) + 1)
    h = max(i.height for i in items) + 12
    bg = style.tile(1).getpixel((0, 0))
    out = Image.new("RGBA", (w, h), bg)
    x = 6
    for it in items:
        out.alpha_composite(it, (x, h - 6 - it.height))
        x += it.width + 6
    return out.resize((w * 3, h * 3), Image.NEAREST)


def main(out, names):
    os.makedirs(out, exist_ok=True)
    shots = []
    for n, name in enumerate(NAMES, 1):
        if names and name not in names:
            continue
        style = importlib.import_module("style_" + name)
        img = scene(style)
        img.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(out, "style_%d_%s.png" % (n, name)))
        pieces(style).save(os.path.join(out, "pieces_%s.png" % name))
        shots.append((style.TITLE, img))
        print("drawn:", name)
    if len(shots) > 1:
        grid = Image.new("RGBA", (2 * W + 12, 3 * (H + 24) + 4), (24, 22, 30, 255))
        d = ImageDraw.Draw(grid)
        for k, (title, img) in enumerate(shots):
            x, y = (k % 2) * (W + 12), (k // 2) * (H + 24)
            d.text((x + 6, y + 6), title, fill=(235, 230, 220))
            grid.alpha_composite(img, (x, y + 22))
        grid.save(os.path.join(out, "style_all.png"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".", sys.argv[2:])
