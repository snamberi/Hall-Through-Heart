#!/usr/bin/env python3
"""Draws the art of the menu hub (scripts/ui/menu_hub.gd), the screen the
menu key opens: a heartwood frame with a gold bead, leaf sprigs and red
ribbons; carved square buttons down both sides; the portrait's gold frame;
the level plaque; the experience bar; a dusk landscape carved into the
header (mountains, a far castle, the sun going down); the stone stat rows
and their six icons (heart, arm, shield, boot, clover, star); the crest
over the frame and the red banner with the Heart hanging under it; vines.

Every piece is drawn pixel by pixel at its native size and saved at 2x
(whole pixels only). Output: assets/ui/hub/*.png.

Run from the project folder:  python3 tools/generate_menu_hub.py
"""
import math
import os
import random

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui", "hub")
SCALE = 2


def C(h, a=255):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


CLEAR = (0, 0, 0, 0)
WOOD = {"out": C("120a05"), "deep": C("1e120a"), "dark": C("2a1a0e"), "mid": C("3a2414"), "light": C("4e321c"), "hi": C("6a4628"), "grain": C("24160c")}
GOLD = {"out": C("2a1a06"), "dark": C("7a5418"), "mid": C("b88a3e"), "light": C("e0b060"), "hi": C("fff0b0")}
LEAF = {"out": C("0e1c0a"), "dark": C("24461c"), "mid": C("3a6a2a"), "light": C("5a9a3c"), "hi": C("8ac85a")}
RED = {"out": C("200608"), "dark": C("5a1418"), "mid": C("8a2026"), "light": C("b83a3a"), "hi": C("e06a6a")}
STONE = {"out": C("3a342e"), "dark": C("6e6660"), "mid": C("8a827c"), "light": C("a39b95"), "hi": C("bdb5ae")}


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST).save(os.path.join(OUT, name + ".png"))


def bevel(img, x0, y0, x1, y1, metal, t, lit_top=True):
    """A bevelled band t thick round the box (x1, y1 exclusive)."""
    for d in range(t):
        for x in range(x0 + d, x1 - d):
            for y, top in ((y0 + d, True), (y1 - 1 - d, False)):
                img.putpixel((x, y), _band(metal, d, t, top))
        for y in range(y0 + d, y1 - d):
            for x, left in ((x0 + d, True), (x1 - 1 - d, False)):
                img.putpixel((x, y), _band(metal, d, t, left))


def _band(m, d, t, lit):
    if d == 0 or d == t - 1:
        return m["out"]
    if d == 1:
        return m["hi"] if lit else m["dark"]
    return m["light"] if lit else m["mid"]


def wood_fill(img, x0, y0, x1, y1, seed, tile=None):
    """Planks of dark heartwood, grain running across (repeats every
    `tile` pixels when given, so a nine-slice middle tiles cleanly)."""
    r = random.Random(seed)
    for y in range(y0, y1):
        for x in range(x0, x1):
            lx = (x - x0) % tile if tile else x
            ly = (y - y0) % tile if tile else y
            wave = math.sin(lx * 0.45 + ly * 1.7) + math.sin(ly * 0.9 + 1.2)
            c = WOOD["mid"]
            if wave > 1.3:
                c = WOOD["light"]
            elif wave < -1.2:
                c = WOOD["dark"]
            if ly % 9 == 8:
                c = WOOD["grain"]
            if r.random() < 0.03:
                c = WOOD["dark"]
            img.putpixel((x, y), c)


def leaf(put, x, y, flip=1):
    """A small leaf: 3 wide, 4 tall, its tip pointing up and over."""
    pts = [(1, 0, "out"), (0, 1, "out"), (1, 1, "light"), (2, 1, "mid"), (0, 2, "mid"), (1, 2, "hi"), (2, 2, "dark"), (3, 2, "out"),
           (1, 3, "dark"), (2, 3, "out"), (0, 3, "out")]
    for dx, dy, c in pts:
        put(x + dx * flip, y + dy, LEAF[c])


def frame():
    """The hub's big frame as a nine-slice: 48 square, the border 12 thick
    (dark wood band, a gold bead, a dark inner lip). The middle is dark
    wood that tiles every 24 pixels."""
    w = h = 48
    img = Image.new("RGBA", (w, h))
    wood_fill(img, 0, 0, w, h, 3, 24)
    bevel(img, 0, 0, w, h, WOOD, 7)
    # Carved wood band: a groove along it.
    for k in range(3, w - 3):
        for p in ((k, 3), (3, k)):
            img.putpixel(p, WOOD["deep"])
        for p in ((k, h - 4), (w - 4, k)):
            img.putpixel(p, WOOD["deep"])
    # The gold bead inside the wood.
    for k in range(7, w - 7):
        img.putpixel((k, 7), GOLD["light"])
        img.putpixel((k, 8), GOLD["dark"])
        img.putpixel((7, k), GOLD["light"])
        img.putpixel((8, k), GOLD["dark"])
        img.putpixel((k, h - 8), GOLD["mid"])
        img.putpixel((k, h - 9), GOLD["out"])
        img.putpixel((w - 8, k), GOLD["mid"])
        img.putpixel((w - 9, k), GOLD["out"])
    for k in range(9, w - 9):
        for p in ((k, 9), (9, k)):
            img.putpixel(p, WOOD["out"])
    # Gold corner caps over the joints.
    for cx, cy in ((0, 0), (w - 9, 0), (0, h - 9), (w - 9, h - 9)):
        for y in range(9):
            for x in range(9):
                edge = x in (0, 8) or y in (0, 8)
                d = abs(x - 4) + abs(y - 4)
                if d > 5:
                    continue
                img.putpixel((cx + x, cy + y), GOLD["out"] if d == 5 or edge else GOLD["light"] if x + y < 8 else GOLD["mid"])
        img.putpixel((cx + 4, cy + 4), RED["light"])
        img.putpixel((cx + 3, cy + 3), GOLD["hi"])
    save(img, "frame")


def sprig():
    """A sprig of leaves with a red ribbon for the frame's top corners:
    the ribbon knotted over the corner, two tails hanging, leaves fanning
    out along the top edge. 30 x 26, drawn for the top-left corner (the
    hub flips it for the right)."""
    w, h = 30, 26
    img = Image.new("RGBA", (w, h))

    def put(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), c)
    # The stem, curving along the top.
    for x in range(4, 27):
        y = 6 + int(round(math.sin(x * 0.35) * 1.4))
        put(x, y, LEAF["out"])
        put(x, y + 1, LEAF["dark"])
    for i, (lx, ly) in enumerate(((7, 1), (12, 3), (17, 1), (22, 3), (25, 0), (10, 7), (19, 8))):
        leaf(put, lx, ly, 1 if i % 2 == 0 else -1)
    # The ribbon's knot and tails.
    for y in range(4, 10):
        for x in range(1, 7):
            d = abs(x - 3.5) + abs(y - 6.5)
            if d < 3.6:
                put(x, y, RED["out"] if d > 2.6 else RED["light"] if x + y < 9 else RED["mid"])
    put(3, 6, RED["hi"])
    for k in range(14):
        sway = int(round(math.sin(k * 0.5) * 1.0))
        for x, c in ((1, "mid"), (2, "light"), (3, "dark")):
            put(x + sway, 10 + k, RED[c] if k < 12 else RED["dark"])
        put(4 + sway, 10 + k, RED["out"])
        put(0 + sway, 10 + k, RED["out"])
    for k in range(10):
        put(6 + k // 3, 10 + k, RED["mid"])
        put(7 + k // 3, 10 + k, RED["out"])
    save(img, "sprig")


def vine():
    """A garland of leaves for the frame's bottom edge: 56 x 12."""
    w, h = 56, 12
    img = Image.new("RGBA", (w, h))

    def put(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), c)
    for x in range(2, w - 2):
        y = 4 + int(round(math.sin(x * 0.28) * 2.0))
        put(x, y, LEAF["out"])
        put(x, y + 1, LEAF["dark"])
    for i, x in enumerate(range(4, w - 4, 6)):
        y = 4 + int(round(math.sin(x * 0.28) * 2.0))
        leaf(put, x, y - 4 if i % 2 == 0 else y + 1, 1 if i % 2 == 0 else -1)
    save(img, "vine")


def crest():
    """The ornament over the middle of the top edge: a gold fleur of
    scrolls with a red stone. 44 x 14."""
    w, h = 44, 14
    img = Image.new("RGBA", (w, h))
    m = w // 2

    def put(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), c)
    for side in (-1, 1):
        # Scrolls curling out from the middle.
        for k in range(18):
            x = m + side * (3 + k)
            y = 9 - int(round(math.sin(k / 17.0 * math.pi) * 4))
            put(x, y, GOLD["light"] if k < 12 else GOLD["mid"])
            put(x, y + 1, GOLD["dark"])
            put(x, y - 1, GOLD["out"])
        for dx, dy in ((19, 7), (20, 8), (19, 9), (18, 8)):
            put(m + side * dx, dy, GOLD["mid"])
    # The middle spire and its stone.
    for y in range(0, 13):
        half = 3 if 4 <= y <= 9 else 2 if y > 9 else max(0, y // 2)
        for x in range(m - half, m + half + 1):
            put(x, y, GOLD["out"] if abs(x - m) == half else GOLD["light"] if x <= m else GOLD["mid"])
    for y in range(5, 9):
        for x in range(m - 1, m + 2):
            put(x, y, RED["light"] if y < 7 else RED["mid"])
    put(m - 1, 5, RED["hi"])
    save(img, "crest")


def banner():
    """The red banner hanging from the bottom edge, the Heart stitched on
    it in white: 22 x 32 with a gold rod across the top."""
    w, h = 22, 32
    img = Image.new("RGBA", (w, h))
    for y in range(3, h):
        for x in range(2, w - 2):
            # A swallowtail cut at the bottom.
            if y > h - 7 and abs(x - w // 2) < (y - (h - 7)) + 1:
                continue
            edge = x in (2, w - 3) or (y > h - 7 and abs(x - w // 2) == (y - (h - 7)) + 1)
            c = RED["out"] if edge else RED["light"] if x < 5 else RED["dark"] if x > w - 6 else RED["mid"]
            if (y % 6 == 0) and not edge:
                c = RED["dark"]
            img.putpixel((x, y), c)
    for x in range(0, w):
        img.putpixel((x, 1), GOLD["light"])
        img.putpixel((x, 2), GOLD["dark"])
        img.putpixel((x, 0), GOLD["out"])
    for x in (0, w - 1):
        for y in range(0, 4):
            img.putpixel((x, y), GOLD["mid"])
    # The Heart: a white outline heart with a beat line through it.
    heart = [
        "..##...##..",
        ".#..#.#..#.",
        "#....#....#",
        "#.........#",
        ".#.......#.",
        "..#.....#..",
        "...#...#...",
        "....#.#....",
        ".....#.....",
    ]
    ox, oy = w // 2 - 5, 9
    for j, row in enumerate(heart):
        for i, ch in enumerate(row):
            if ch == "#":
                img.putpixel((ox + i, oy + j), C("f4ece0"))
    for i, dy in enumerate((4, 4, 4, 2, 6, 3, 4, 4, 4, 4, 4)):
        img.putpixel((ox + i, oy + dy), C("f4ece0") if i in (3, 4, 5) else C("e8c8c0"))
    save(img, "banner")


def button(name, rim, face_light, face_dark, glow=None):
    """A square carved button for the side columns: 34 square, a rim of
    gold (or warm bronze), a sunken wood face that the icon sits on."""
    w = h = 34
    img = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            # Chamfered corners.
            if min(x, w - 1 - x) + min(y, h - 1 - y) < 2:
                continue
            img.putpixel((x, y), rim["mid"])
    for y in range(h):
        for x in range(w):
            cx, cy = min(x, w - 1 - x), min(y, h - 1 - y)
            if cx + cy < 2:
                continue
            if cx == 0 or cy == 0 or cx + cy == 2:
                c = rim["out"]
            elif cx == 1 or cy == 1:
                c = rim["hi"] if (x < w // 2 and cx == 1) or (y < h // 2 and cy == 1) else rim["dark"]
            elif cx <= 3 or cy <= 3:
                c = rim["light"] if x + y < w else rim["mid"]
            elif cx == 4 or cy == 4:
                c = WOOD["out"]
            else:
                # The face: wood, lit at the top, a glow when chosen.
                t = (y - 5) / (h - 10)
                c = face_light if t < 0.35 else face_dark if t > 0.8 else WOOD["mid"]
                if glow:
                    d = math.hypot(x - w / 2 + 0.5, y - h / 2 + 0.5) / (w / 2 - 5)
                    if d < 0.55:
                        c = glow
                    elif d < 0.85:
                        c = tuple((c[i] + glow[i]) // 2 for i in range(3)) + (255,)
            img.putpixel((x, y), c)
    save(img, name)


def portrait_frame():
    """The portrait's frame: 52 square, gold with chamfered corners and a
    bead, the middle clear for the figure."""
    w = h = 52
    img = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            cx, cy = min(x, w - 1 - x), min(y, h - 1 - y)
            if cx + cy < 3:
                continue
            if cx >= 5 and cy >= 5:
                continue
            if cx == 0 or cy == 0 or cx + cy == 3:
                c = GOLD["out"]
            elif cx == 1 or cy == 1:
                c = GOLD["hi"] if x < w // 2 or y < h // 2 else GOLD["dark"]
            elif cx == 4 or cy == 4:
                c = GOLD["out"]
            else:
                c = GOLD["light"] if x + y < w else GOLD["mid"]
            img.putpixel((x, y), c)
    for cx, cy in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
        img.putpixel((cx, cy), RED["light"])
    save(img, "portrait_frame")


def portrait_back():
    """Behind the figure: a dusk sky in hard bands. 42 square."""
    w = h = 42
    img = Image.new("RGBA", (w, h))
    bands = [C("2a1c2a"), C("3a2430"), C("4e2e30"), C("6a3a2e"), C("8a4a2c")]
    for y in range(h):
        c = bands[min(int(y / h * len(bands)), len(bands) - 1)]
        for x in range(w):
            img.putpixel((x, y), c)
    save(img, "portrait_back")


def badge():
    """The level plaque: 52 x 20, a dark plate in a gold frame with
    diamond ends."""
    w, h = 52, 20
    img = Image.new("RGBA", (w, h))
    m = h // 2
    for y in range(h):
        for x in range(w):
            ex = min(x, w - 1 - x)
            # Diamond ends: the frame narrows to a point.
            reach = m - abs(y - m + 0.5)
            if ex < 8 and ex < 8 - reach:
                continue
            inner = ex > 8 - reach + 2 and 2 < y < h - 3
            if not inner:
                c = GOLD["out"] if ex <= 8 - reach or y in (0, h - 1) else GOLD["light"] if y < m else GOLD["mid"]
            else:
                c = WOOD["deep"] if y > 4 else WOOD["dark"]
            img.putpixel((x, y), c)
    for x in (3, w - 4):
        img.putpixel((x, m), GOLD["hi"])
        img.putpixel((x, m - 1), GOLD["light"])
    save(img, "badge")


def xp_bar():
    """The experience bar: a nine-slice trough (16 x 10) and its fill."""
    w, h = 16, 10
    img = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            cx, cy = min(x, w - 1 - x), min(y, h - 1 - y)
            if cx + cy < 2:
                continue
            c = WOOD["out"] if cx == 0 or cy == 0 or cx + cy == 2 else C("140c06") if cy == 1 and y < h // 2 else C("1e140c")
            img.putpixel((x, y), c)
    save(img, "xp_back")
    w, h = 8, 6
    img = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            c = GOLD["hi"] if y == 0 else GOLD["light"] if y < 3 else GOLD["mid"] if y < 5 else GOLD["dark"]
            img.putpixel((x, y), c)
    save(img, "xp_fill")


def header():
    """The landscape carved into the header: 260 x 44, low-relief
    silhouettes in warm browns on transparent (the frame's wood shows
    through): mountains, a far castle, the sun going down with streaks of
    cloud, and the ridge of a near hill."""
    w, h = 260, 44
    img = Image.new("RGBA", (w, h))
    sun = C("6a3e22")
    far = C("3e2616")
    near = C("4a2e1a")
    cloud = C("553420")

    def put(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), c)
    # The sun, low on the right, banded.
    sx, sy, sr = 208, 30, 12
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - sx, y - sy)
            if d < sr and y < sy + 2:
                put(x, y, sun if (y - sy) % 3 != 0 or y < sy - 8 else C("5a3420"))
    for cx, cy, length in ((186, 22, 22), (214, 17, 26), (232, 25, 18), (160, 14, 14)):
        for x in range(cx, cx + length):
            put(x, cy, cloud)
        for x in range(cx + 3, cx + length - 3):
            put(x, cy - 1, cloud)
    # Far mountains: jagged peaks with snow-lit edges (in wood tones).
    peaks = [(10, 26), (34, 8), (52, 22), (66, 14), (88, 30), (112, 20), (130, 32)]
    for i in range(len(peaks) - 1):
        (x0, y0), (x1, y1) = peaks[i], peaks[i + 1]
        for x in range(x0, x1 + 1):
            top = y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1)
            for y in range(int(top), h):
                put(x, y, far)
            put(x, int(top), C("5a3a22"))
    # A far castle on the ridge: towers with crenels and a keep.
    base = 30
    for x0, x1, top in ((150, 154, 18), (155, 168, 23), (169, 173, 14), (174, 186, 22), (187, 190, 19)):
        for x in range(x0, x1 + 1):
            for y in range(top, h):
                put(x, y, far)
            if x0 in (150, 169, 187) and (x - x0) % 2 == 0:
                put(x, top - 1, far)
    for y in range(base - 4, base):
        put(171, y, C("6a3e22"))
    # The near hill ridge, rolling, along the bottom.
    for x in range(w):
        top = 36 + int(round(math.sin(x * 0.045) * 3 + math.sin(x * 0.13) * 1.2))
        for y in range(top, h):
            put(x, y, near)
        put(x, top, C("5e3a20"))
    # Fade the left end into nothing (the portrait sits there), in steps.
    for x in range(0, 36):
        for y in range(h):
            if img.getpixel((x, y))[3] and (x < 12 or (x < 24 and (x + y) % 2) or (x < 36 and (x + y) % 3 == 0)):
                put(x, y, CLEAR)
    save(img, "header")


def row(name, base, lit, dark, rim):
    """A stone stat row as a nine-slice: 24 x 16, a pale dotted border
    (like a stitched edge) and a soft bevel."""
    w, h = 24, 16
    img = Image.new("RGBA", (w, h))
    r = random.Random(len(name))
    for y in range(h):
        for x in range(w):
            c = base
            if y == 0 or x == 0:
                c = rim
            elif y == h - 1 or x == w - 1:
                c = dark
            elif y == 1:
                c = lit
            elif y == 2 and (x % 4 == 0):
                c = lit
            img.putpixel((x, y), c)
    save(img, name)


def stat_icons():
    """The six attribute icons, 16 x 16 each in one strip: vitality (a
    heart), strength (an arm), endurance (a shield), agility (a boot),
    luck (a clover) and intelligence (a star)."""
    icons = {
        "vitality": (["................",
                      "..oooo....oooo..",
                      ".oHHrro..orrrro.",
                      "oHHrrrrooorrrrdo",
                      "oHrrrrrrrrrrrrdo",
                      "orrrrrrrrrrrrrdo",
                      "orrrrrrrrrrrrrdo",
                      ".orrrrrrrrrrrdo.",
                      "..orrrrrrrrrddo.",
                      "...orrrrrrrrdo..",
                      "....orrrrrrdo...",
                      ".....orrrrdo....",
                      "......orrdo.....",
                      ".......odo......",
                      "........o.......",
                      "................"], {"o": "200608", "r": "c83a3a", "H": "f0a0a0", "d": "7a1a20"}),
        "strength": (["................",
                      "...ooo..........",
                      "..oHsso.........",
                      "..oHssso........",
                      "..ossssoo.......",
                      "...ossssso......",
                      "....ossssoooo...",
                      "....oHsssHssoo..",
                      "....oHssHsssddo.",
                      "...oHsssssssssdo",
                      "...osssssssssddo",
                      "...ossssssssddo.",
                      "....oddsssdddo..",
                      ".....ooddddoo...",
                      ".......oooo.....",
                      "................"], {"o": "2a1408", "s": "e0a070", "H": "f8d0a8", "d": "a86a40"}),
        "endurance": (["................",
                       "..oooooooooooo..",
                       "..oHHHmmmmmmdo..",
                       "..oHmmmmmmmmdo..",
                       "..oHmmmGGmmmdo..",
                       "..oHmmGGGGmmdo..",
                       "..oHmmmGGmmmdo..",
                       "..oHmmmmmmmmdo..",
                       "..oHmmmmmmmmdo..",
                       "...oHmmmmmmdo...",
                       "...oHmmmmmmdo...",
                       "....oHmmmmdo....",
                       ".....ommmdo.....",
                       "......oddo......",
                       ".......oo.......",
                       "................"], {"o": "0c1018", "H": "d8e4f0", "m": "8a9ab0", "d": "4a5468", "G": "e0b060"}),
        "agility": (["................",
                     "....oooooo......",
                     "....oHbbbo......",
                     "....oHbbbo......",
                     "....oHbbbo......",
                     "....oHbbbo......",
                     "...oGGGGGGo.....",
                     "....oHbbbbo.....",
                     "....oHbbbbboo...",
                     "....oHbbbbbbboo.",
                     "....oHbbbbbbbbdo",
                     "...oHbbbbbbbbbdo",
                     "...oddddddddddo.",
                     "...oo.oooooooo..",
                     "................",
                     "................"], {"o": "0a1420", "H": "9ac8f0", "b": "4a86c0", "d": "2a4a78", "G": "e0b060"}),
        "luck": (["................",
                  "...ooo....ooo...",
                  "..oHggo..oHggo..",
                  "..oggggooggggo..",
                  "..ogggggggggdo..",
                  "...ogggggggdo...",
                  ".oooggg.gggooo..",
                  "oHggggg.ggggggo.",
                  "ogggggg.gggggdo.",
                  ".ogggggggggddo..",
                  "..ooggggggdoo...",
                  "....oggddgo.....",
                  "....oggo.oo.....",
                  ".....ogo........",
                  "......oo........",
                  "................"], {"o": "0a1a08", "H": "a8e878", "g": "4aa83a", "d": "2a6a22"}),
        "intelligence": (["................",
                          ".......oo.......",
                          ".......oHo......",
                          "......oHYo......",
                          "......oHYo......",
                          ".oooooHYYdooooo.",
                          "..oHHHYYYYYYdo..",
                          "....oHYYYYdo....",
                          ".....oYYYYo.....",
                          "....oHYdYYYo....",
                          "....oYdooYYo....",
                          "...oYdo..oYdo...",
                          "...odo....odo...",
                          "...oo......oo...",
                          "................",
                          "................"], {"o": "2a1a06", "H": "fff0b0", "Y": "f2c14e", "d": "b88a3e"}),
    }
    order = ["vitality", "strength", "endurance", "agility", "luck", "intelligence"]
    img = Image.new("RGBA", (16 * len(order), 16))
    for i, key in enumerate(order):
        rows, pal = icons[key]
        for y, line in enumerate(rows):
            for x, ch in enumerate(line):
                if ch != ".":
                    img.putpixel((i * 16 + x, y), C(pal[ch]))
    save(img, "stats")


def door_icon():
    """An exit door with an arrow, 24 x 24, for the side column."""
    w = h = 24
    img = Image.new("RGBA", (w, h))
    o, f, l, d = C("2a1408"), C("c89a52"), C("f0d088"), C("8a6234")
    for y in range(3, 21):
        for x in range(4, 14):
            edge = x in (4, 13) or y in (3, 20)
            img.putpixel((x, y), o if edge else (l if x == 5 else d if x == 12 else f))
    for y in range(5, 19, 4):
        for x in range(6, 12):
            img.putpixel((x, y), d)
    img.putpixel((11, 12), o)
    for x in range(12, 21):
        for y in (11, 12, 13):
            img.putpixel((x, y), o if y != 12 else l)
    for k in range(4):
        for y in (12 - k, 12 + k):
            img.putpixel((20 - k, y), o if k == 3 else l)
            if k < 3:
                img.putpixel((19 - k, y), l)
    save(img, "door")


def small_icons():
    """24 x 24 icons for the new screens: a laurel crown (titles), a clan
    banner on its pole, two figures side by side (the party), and an open
    book with a gold ribbon (the Handbook)."""
    pics = {
        "icon_titles": ([
            "........................",
            "........................",
            "........................",
            "..........o..o..........",
            ".....o...oYooYo...o.....",
            "....oYo..oYYYYo..oYo....",
            "....oYYo.oYYYYo.oYYo....",
            "....oYYYooYrrYooYYYo....",
            "....oYYYYYYrrYYYYYYo....",
            "....oHYYYYYYYYYYYYdo....",
            "....oHYYYYYYYYYYYYdo....",
            "....oHHYYYYYYYYYYddo....",
            "....oooooooooooooooo....",
            "..gg................gg..",
            "..ogg..............ggo..",
            "...ogg............ggo...",
            "....ogg..........ggo....",
            ".....oggg......gggo.....",
            ".......ogggggggggo......",
            ".........ooooooo........",
            "........................",
            "........................",
            "........................",
            "........................"], {"o": "2a1a06", "Y": "f2c14e", "H": "fff0b0", "d": "b88a3e", "r": "c83a3a", "g": "5a9a3c"}),
        "icon_clans": ([
            "........................",
            "....oo..................",
            "....oHo.................",
            "....oPoooooooooooo......",
            "....oPoRRRRRRRRRRRo.....",
            "....oPoRhRRRRRRRRdo.....",
            "....oPoRhRRYYRRRRdo.....",
            "....oPoRhRYYYYRRRdo.....",
            "....oPoRhRRYYRRRRdo.....",
            "....oPoRhRRYYRRRRdo.....",
            "....oPoRhRRRRRRRRdo.....",
            "....oPoRRRRRRRRRRdo.....",
            "....oPoRRRRddRRRRdo.....",
            "....oPoRRRdoodRRRdo.....",
            "....oPoRRdo..odRRdo.....",
            "....oPooo......oooo.....",
            "....oPo.................",
            "....oPo.................",
            "....oPo.................",
            "....oPo.................",
            "...oPPPo................",
            "...ooooo................",
            "........................",
            "........................"], {"o": "200608", "P": "8a6234", "H": "f0d088", "R": "b83a3a", "h": "e06a6a", "d": "7a1a20", "Y": "f2c14e"}),
        "icon_party": ([
            "........................",
            "........................",
            "........................",
            "......ooo......ooo......",
            ".....oHssoo..ooHsso.....",
            ".....osssso..ossssso....",
            ".....osssso..ossssso....",
            "......osso....ossso.....",
            ".......oo......ooo......",
            ".....ooBBoo..ooGGoo.....",
            "....oBBBBBBooGGGGGGo....",
            "...oLBBBBBBBoGGGGGGGo...",
            "...oLBBBBBBBoGGGGGGdo...",
            "...oLBBBBBBBoGGGGGGdo...",
            "...oLBBBBBBBoGGGGGGdo...",
            "...ooBBBBBBooGGGGGGoo...",
            ".....oBBBBo..oGGGGo.....",
            ".....oBBBBo..oGGGGo.....",
            ".....oBooBo..oGooGo.....",
            ".....oBooBo..oGooGo.....",
            ".....oo..oo..oo..oo.....",
            "........................",
            "........................",
            "........................"], {"o": "1a1008", "H": "f8d0a8", "s": "e0a070", "B": "4a86c0", "L": "9ac8f0", "G": "5a9a3c", "d": "2a6a22"}),
        "icon_handbook": ([
            "........................",
            "........................",
            "........................",
            "...ooooo........ooooo...",
            "..oHHHHHooo..oooPPPPPo..",
            "..oHHHHHHHHooPPPPYyPPo..",
            ".oCHHHHHHHHpsPPPPYyPPco.",
            ".oCHHlllllHpsPmmmYyPPco.",
            ".oCHHHHHHHHpsPPPPYyPPco.",
            ".oCHHlllllHpsPmmmYyPPco.",
            ".oCHHHHHHHHpsPPPPYyPPco.",
            ".oCHHlllllHpsPmmmYyPPco.",
            ".oCHHHHHHHHpsPPPPYyPPco.",
            ".oCHHlllllHpsPmmmYyPPco.",
            ".oCHHHHHHHHpsPPPPYyPPco.",
            ".oCHHlllllHpsPmmmYyPPco.",
            ".oCHHHHHHHHpsPPPPYyPPco.",
            ".oCCCCCCHHHpsPPPcYyccco.",
            "..ooooooCCCpscccoYyooo..",
            "........oooCcooooYyo....",
            "...........oo...oYyo....",
            "................oYo.....",
            ".................o......",
            "........................"], {"o": "2a1608", "H": "f4e6c4", "P": "d8c49a", "l": "9a8466", "m": "8a7456", "p": "c8b48a", "s": "a8946a", "C": "b83a3a", "c": "7a1a20", "Y": "f2c14e", "y": "b88a3e"}),
    }
    for name, (rows, pal) in pics.items():
        img = Image.new("RGBA", (24, 24))
        for y, line in enumerate(rows):
            for x, ch in enumerate(line):
                if ch != ".":
                    img.putpixel((x, y), C(pal[ch]))
        os.makedirs(OUT, exist_ok=True)
        img.save(os.path.join(OUT, name + ".png"))


def arrows():
    """The compare arrows for tooltips, 5 x 6 each, saved at 1x: green up
    for better, red down for worse."""
    up = ["..#..", ".###.", "#####", ".###.", ".###.", ".###."]
    for name, rows, fill, edge in (("arrow_up", up, "6fd05a", "2a5a1e"), ("arrow_down", up[::-1], "e05a4a", "6a1a14")):
        img = Image.new("RGBA", (5, 6))
        for y, line in enumerate(rows):
            for x, ch in enumerate(line):
                if ch == "#":
                    lit = (y < 2) if name == "arrow_up" else (y > 3)
                    img.putpixel((x, y), C(fill) if (x in (1, 2, 3) or lit) else C(edge))
        os.makedirs(OUT, exist_ok=True)
        img.save(os.path.join(OUT, name + ".png"))


def main():
    arrows()
    small_icons()
    frame()
    sprig()
    vine()
    crest()
    banner()
    button("button", GOLD, WOOD["light"], WOOD["dark"])
    button("button_hover", GOLD, WOOD["hi"], WOOD["mid"], C("6a4a26"))
    button("button_active", {"out": C("2a1a06"), "dark": C("b88a3e"), "mid": C("e0b060"), "light": C("fff0b0"), "hi": C("ffffff")},
           WOOD["hi"], WOOD["mid"], C("8a5e24"))
    portrait_frame()
    portrait_back()
    badge()
    xp_bar()
    header()
    row("row", STONE["light"], STONE["hi"], STONE["dark"], C("c8c0b8"))
    row("row_alt", STONE["mid"], STONE["light"], STONE["dark"], C("aea69f"))
    row("row_hover", C("b8ab94"), C("d4c8b0"), C("8a7c64"), C("e0b060"))
    stat_icons()
    door_icon()
    print("menu hub drawn")


if __name__ == "__main__":
    main()
