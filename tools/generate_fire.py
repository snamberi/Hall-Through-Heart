#!/usr/bin/env python3
"""Draws pixel-art fire: looping flame animations at the game's own pixel
size, one sheet per size, into assets/effects/fire_<size>.png (frames in a
row). Used by scripts/effects/flame_fx.gd for candles, torches, lanterns,
braziers, campfires, hearths and altars.

Each frame is drawn by hand in code, in the look of the burning props
(tools/generate_fire_props.py) and the item icons: a few tongues of fire
that sway and reach, their colours nested inward from the flame's own outline (a deep red
rim, red, orange, a yellow heart and a pale core low down), a lick
of flame breaking off a tip and rising, and sparks lifting above.

Run from the project folder:  python3 tools/generate_fire.py
"""
import math
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "effects")

CORE = (255, 248, 206)
YELLOW = (255, 214, 82)
ORANGE = (255, 146, 44)
RED = (222, 74, 30)
DEEP = (150, 34, 18)
SPARK = [(255, 236, 150), YELLOW, ORANGE]

# name: (width, height, frames, tongues as (x share, height share, width share))
SIZES = {
    "candle": (7, 11, 6, [(0.0, 0.9, 0.84)]),
    "torch": (11, 17, 8, [(-0.12, 0.7, 0.72), (0.1, 0.94, 0.74)]),
    "brazier": (19, 25, 8, [(-0.24, 0.6, 0.56), (0.02, 0.92, 0.66), (0.26, 0.68, 0.54)]),
    "campfire": (25, 27, 8, [(-0.28, 0.56, 0.5), (-0.08, 0.84, 0.56), (0.13, 0.94, 0.54), (0.31, 0.6, 0.44)]),
    "hearth": (29, 23, 8, [(-0.33, 0.58, 0.4), (-0.17, 0.84, 0.44), (0.0, 0.94, 0.46), (0.17, 0.78, 0.44), (0.34, 0.56, 0.38)]),
}

def tongue(width, height, base, k, sx, sh, sw, frame, frames, ws=1.0, hs=1.0):
    """The pixels of one tongue of fire at one layer's scale: it bulges a
    little above its base, narrows to a point, and its upper half sways
    from side to side, the tip curling over."""
    phase = frame / frames * math.tau
    seed = k * 2.1 + 0.4
    cx = (width - 1) / 2.0 + sx * width
    tall = height * sh * hs * (0.9 + 0.1 * math.sin(phase * 2 + seed))
    half0 = width * sw * 0.44 * ws
    pix = set()
    rows = max(2, int(round(tall)))
    for r in range(rows):
        t = r / rows
        bulge = 1.0 if t > 0.25 else 0.86 + t * 0.56
        half = max(0.35, half0 * (1.0 - t) ** 0.75 * bulge * (1.0 + 0.08 * math.sin(phase * 2 + seed + t * 5)))
        lean = math.sin(phase + seed) * width * 0.11 * t ** 1.4 + math.sin(phase * 2 + seed * 1.3) * width * 0.05 * t ** 2.2
        c = cx + lean
        y = base - r
        for x in range(int(math.floor(c - half - 1)), int(math.ceil(c + half + 1)) + 1):
            if abs(x - c) <= half + 0.15 and 1 <= x < width - 1 and 1 <= y:
                pix.add((x, y))
    return pix


BIG_LICK = {(0, -2): DEEP, (-1, -1): DEEP, (0, -1): RED, (-1, 0): DEEP, (0, 0): ORANGE, (1, 0): RED, (0, 1): DEEP}
SMALL_LICK = {(0, -1): DEEP, (0, 0): RED}


def lick(width, height, frame, frames, k, sx, sh):
    """A small piece of flame broken off a tongue's tip, rising and
    shrinking as the loop goes round: {(x, y): colour}."""
    life = ((frame / frames) + k * 0.37) % 1.0
    if life > 0.7:
        return {}
    cx = round((width - 1) / 2.0 + sx * width + math.sin(life * 4 + k) * 1.0)
    top = max(3, round(height - 2 - height * sh * 0.9 - life * height * 0.22))
    piece = BIG_LICK if life < 0.35 and width >= 11 else SMALL_LICK
    return {(cx + dx, top + dy): c for (dx, dy), c in piece.items() if 1 <= cx + dx < width - 1 and 1 <= top + dy < height}


def frame_image(width, height, frame, frames, tongues):
    base = height - 1
    img = Image.new("RGBA", (width, height))
    px = img.load()
    outer = set()
    for k, (sx, sh, sw) in enumerate(tongues):
        outer |= tongue(width, height, base, k, sx, sh, sw, frame, frames, 1.0, 1.0)
    # How deep each pixel lies inside the flame (the bottom row runs on
    # into the fuel, so it is not an edge): the colours nest inward from a
    # deep red rim to a pale core, following the flame's own outline.
    depth, ring, d = {}, {p for p in outer if any((p[0] + dx, p[1] + dy) not in outer for dx, dy in ((1, 0), (-1, 0), (0, -1)))}, 1
    while ring:
        for p in ring:
            depth[p] = d
        d += 1
        ring = {p for p in outer if p not in depth and any(depth.get((p[0] + dx, p[1] + dy)) == d - 1 for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)))}
    # The yellow heart and the pale core are smaller tongues inside, so
    # they sway and reach with the flame.
    heart, core = set(), set()
    for k, (sx, sh, sw) in enumerate(tongues):
        heart |= tongue(width, height, base, k, sx, sh, sw, frame, frames, 0.6, 0.6)
        if width >= 11:
            core |= tongue(width, height, base, k, sx, sh, sw, frame, frames, 0.4, 0.32)
    big = width >= 18
    for (x, y), d in depth.items():
        if d == 1:
            band = DEEP
        elif big and d == 2:
            band = RED
        elif (x, y) in core and d >= 3:
            band = CORE
        elif (x, y) in heart and d >= (3 if big else 2):
            band = YELLOW
        else:
            band = ORANGE
        px[x, y] = band + (255,)
    # No lone flecks: a pale pixel with fewer than two as hot beside it
    # cools a step.
    hotter = {YELLOW: (YELLOW, CORE), CORE: (CORE,)}
    for _ in range(2):
        for (x, y) in depth:
            c = px[x, y][:3]
            if c in hotter:
                n = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < width and 0 <= y + dy < height and px[x + dx, y + dy][:3] in hotter[c])
                if n < 2:
                    px[x, y] = (ORANGE if c == YELLOW else YELLOW) + (255,)
    # A lick of flame breaking off the tallest tongues.
    for k, (sx, sh, sw) in enumerate(tongues):
        if sh < 0.84 and len(tongues) > 1:
            continue
        for (x, y), c in lick(width, height, frame, frames, k, sx, sh).items():
            if (x, y) not in outer and all((x + dx, y + dy) not in outer for dx, dy in ((0, 1), (1, 0), (-1, 0))):
                px[x, y] = c + (255,)
    # Sparks lifting off above the fire.
    for s in range(max(1, len(tongues) - 1)):
        life = ((frame / frames) + s * 0.53 + 0.2) % 1.0
        sx = int(round((width - 1) / 2.0 + math.sin(s * 2.7 + life * 5.0) * width * 0.3))
        sy = int(round(height * 0.32 - life * height * 0.3))
        if 1 <= sx < width - 1 and 1 <= sy < height and px[sx, sy][3] == 0:
            px[sx, sy] = SPARK[min(2, int(life * 3))] + (255,)
    return img


def main():
    os.makedirs(ROOT, exist_ok=True)
    for name, (w, h, frames, tongues) in SIZES.items():
        sheet = Image.new("RGBA", (w * frames, h))
        for f in range(frames):
            sheet.paste(frame_image(w, h, f, frames, tongues), (f * w, 0))
        sheet.save(os.path.join(ROOT, "fire_%s.png" % name))
        print(name, sheet.size)


if __name__ == "__main__":
    main()
