#!/usr/bin/env python3
"""Banners that stir in the wind, frame by frame: each frame draws the cloth
anew (its edges, its folds and the light on them, the swallowtail hem and
the emblem riding on the cloth), so the movement is the cloth's own and not
the whole picture bent. 64 x 64 frames, 8 to a row:

    row 0  banner        a red banner with a gold chevron on a pole
    row 1  elf_hanging   a green elven hanging with a silver tree

Writes assets/sprites/banners.png. Run from the repository root:
    python3 tools/generate_banners.py
"""
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_flora import Canvas, C, ramp  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FRAMES = 8


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def cloth(c, x0, x1, y0, y1, t, colours, emblem, hem=6, sway=3.0):
    """The hanging cloth at moment t (0..1): each row shifted by a wave
    that grows toward the hem, folds lit and shaded as they turn, the hem
    cut in a swallowtail that flaps."""
    phase = t * math.tau
    w = x1 - x0
    for y in range(y0, y1 + hem + 1):
        depth = (y - y0) / (y1 + hem - y0)
        shift = math.sin(phase - depth * 2.4) * sway * depth
        for u in range(w + 1):
            # The swallowtail: a V cut up into the hem, its points moving.
            if y > y1:
                cut = (y - y1) * (w / 2) / hem + math.sin(phase * 2 + u * 0.3) * 0.6
                if abs(u - w / 2) < cut:
                    continue
            x = round(x0 + u + shift)
            fold = math.sin(u * 0.5 + phase + depth * 3)
            colour = colours[1]
            if fold > 0.55:
                colour = colours[0]
            elif fold < -0.55:
                colour = colours[2]
            if u == 0:
                colour = colours[0]
            if u == w:
                colour = shade(colours[2], 0.85)
            c.put(x, y, colour)
            ex = emblem(u, y - y0, w)
            if ex is not None:
                c.put(x, y, ex if fold > -0.55 else shade(ex, 0.8))


def banner(t):
    c = Canvas(64, 64)
    c.shadow(32, 61, 10, 2, 80)
    wood = ramp("b08458", "86603c", "5a3e24")
    c.fill("rect", (30, 6, 33, 60), wood[1])
    c.fill("rect", (30, 6, 30, 60), wood[0])
    c.fill("rect", (18, 9, 46, 11), wood[1])
    c.fill("rect", (18, 9, 46, 9), wood[0])
    c.fill("ellipse", (29, 2, 34, 7), C("e8c060"))
    red = [C("e05a5a"), C("b8343c"), C("7a1e26")]
    gold = C("e8c060")

    def emblem(u, v, w):
        if 3 <= v <= 6 and 2 <= u <= w - 2:
            return gold
        mid = w / 2
        if 14 <= v <= 26 and abs(u - mid) <= (26 - v) * 0.55:
            return gold
        return None
    cloth(c, 20, 44, 12, 40, t, red, emblem)
    c.outline()
    return c.img


def elf_hanging(t):
    c = Canvas(64, 64)
    c.shadow(32, 61, 10, 2, 80)
    living = ramp("c8a878", "9a7a50", "6a5032")
    c.fill("rect", (14, 6, 50, 9), living[1])
    c.fill("rect", (14, 6, 50, 6), living[0])
    for x in (14, 50):
        c.fill("ellipse", (x - 3, 4, x + 3, 10), living[0])
    green = [C("4a9a6a"), C("2e7a50"), C("1e5638")]
    silver = C("e8f0f0")

    def emblem(u, v, w):
        mid = w / 2
        if abs(u - mid) <= 1 and 14 <= v <= 34:
            return silver
        for (yv, spread) in ((16, 7), (21, 9), (26, 10)):
            if abs(v - yv - abs(u - mid) * 0.35) < 1 and abs(u - mid) <= spread:
                return silver
        if v == 36 and 4 <= u <= w - 4 and u % 3 == 0:
            return C("c8f0e0")
        return None
    cloth(c, 18, 46, 10, 44, t, green, emblem, hem=5, sway=2.2)
    c.outline()
    return c.img


def main():
    sheet = Image.new("RGBA", (64 * FRAMES, 128), (0, 0, 0, 0))
    # Redrawn in our own code (tools/decor_own.py banner_frames); banner()
    # and elf_hanging() above are the older cloths.
    import decor_own
    for row, frames in enumerate(decor_own.banner_frames()):
        for k, img in enumerate(frames):
            sheet.paste(img, (k * 64, row * 64))
    sheet.save(os.path.join(ROOT, "assets", "sprites", "banners.png"))
    print("banners: 2 cloths x %d frames" % FRAMES)


if __name__ == "__main__":
    main()
    # Everything but trees, houses and structures fits one tile.
    import fit_one_tile
    fit_one_tile.main()
