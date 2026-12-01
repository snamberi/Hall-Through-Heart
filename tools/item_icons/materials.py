"""Raw materials: ores, coal, cores, ingots and logs, each drawn on its own."""
import math
import random

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import COPPER, BRONZE, IRON, GOLD, SILVER, MITHRIL, ADAMANT, OBSIDIAN, HEART, VOID, EMBER, WHITE


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _speckle(icon, pixels, colour, chance, seed):
    icon.scatter(pixels, _c(colour), chance, seed)


def _glow(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, _c(colour), part=False)
            icon.no_outline.add((x, y))


def _blob(icon, cx, cy, r, colour, light=None):
    p = icon.ellipse((cx - r, cy - r, cx + r, cy + r), ramp(colour))
    if light:
        icon.dots([(cx - max(r - 1, 0), cy - max(r - 1, 0))], _c(light))
    return p


# ======================================================================= ores

@item("stone")
def stone():
    # A plain grey cobble: a blunt rounded rock with a crack and a pale
    # quartz streak across it.
    icon = Icon()
    t = ramp("9a98a0")
    p = icon.poly([(5, 17), (8, 10), (15, 6), (23, 8), (28, 15), (26, 24), (17, 28), (8, 26)], t)
    _speckle(icon, p, t[3], 0.12, 2)
    icon.dots([(11, 12), (12, 13), (14, 14), (16, 16), (17, 18), (18, 21)], t[4])
    icon.dots([(19, 11), (21, 12), (22, 14), (23, 16)], (216, 212, 224))
    return icon


@item("copper_ore")
def copper_ore():
    # Brown rock streaked with green malachite, studded with raw copper
    # nuggets that glint orange.
    icon = Icon()
    t = ramp("8a7a74")
    p = icon.poly([(4, 19), (7, 11), (14, 6), (22, 7), (28, 13), (27, 23), (19, 28), (9, 27)], t)
    _speckle(icon, p, t[3], 0.12, 3)
    icon.dots([(9, 14), (10, 15), (11, 15), (12, 16), (20, 21), (21, 22), (22, 22)], (90, 170, 120))
    for (x, y, r) in ((14, 12, 2), (21, 15, 2), (11, 21, 1), (18, 23, 1)):
        _blob(icon, x, y, r, COPPER, (255, 200, 160))
    return icon


@item("tin_ore")
def tin_ore():
    # Dark grey rock full of small whitish-grey tin crystals catching light.
    icon = Icon()
    t = ramp("6a6874")
    p = icon.poly([(5, 15), (10, 8), (19, 6), (26, 10), (28, 19), (22, 27), (11, 27), (5, 23)], t)
    _speckle(icon, p, t[3], 0.12, 4)
    for (x, y) in ((11, 13), (16, 10), (20, 15), (14, 19), (22, 21), (9, 20), (17, 24)):
        icon.dots([(x, y), (x + 1, y), (x, y + 1)], (216, 224, 228))
        icon.dots([(x + 1, y + 1)], (140, 148, 160))
    return icon


@item("iron_ore")
def iron_ore():
    # Rust-red rock banded with dark haematite and orange rust stains.
    icon = Icon()
    t = ramp("7a6058")
    p = icon.poly([(4, 18), (6, 10), (13, 5), (22, 6), (28, 12), (28, 22), (20, 28), (9, 27)], t)
    _speckle(icon, p, t[3], 0.12, 5)
    for k, y0 in enumerate((10, 15, 20)):
        icon.dots([(x, y0 + (x // 4) % 2) for x in range(7 + k, 27 - k)], (70, 58, 62) if k % 2 == 0 else (184, 110, 70))
    icon.dots([(12, 12), (19, 17)], (210, 140, 100))
    return icon


@item("silver_ore")
def silver_ore():
    # Blue-grey rock threaded with bright silver wire veins.
    icon = Icon()
    t = ramp("6a6878")
    p = icon.poly([(5, 20), (7, 11), (14, 5), (23, 7), (27, 14), (27, 23), (18, 28), (10, 27)], t)
    _speckle(icon, p, t[3], 0.12, 6)
    vein = [(9, 18), (10, 17), (11, 15), (13, 14), (14, 12), (16, 11), (18, 12), (19, 14), (21, 15), (22, 17), (16, 13), (15, 16), (15, 18), (16, 21)]
    icon.dots(vein, _c(SILVER))
    icon.dots([(16, 11), (13, 14)], WHITE)
    return icon


@item("gold_ore")
def gold_ore():
    # A lump of white quartz with gold nuggets and flakes caught in it.
    icon = Icon()
    t = ramp("cac4bc")
    p = icon.poly([(5, 17), (8, 9), (16, 5), (24, 8), (28, 16), (24, 25), (15, 28), (7, 25)], t)
    _speckle(icon, p, t[3], 0.1, 7)
    for (x, y, r) in ((13, 13, 3), (21, 18, 2), (11, 21, 1), (19, 10, 1)):
        _blob(icon, x, y, r, GOLD, (255, 250, 210))
    icon.dots([(16, 22), (24, 13), (9, 16)], _c(GOLD))
    icon.sparkle(22, 6, (255, 240, 180))
    return icon


@item("mithril_ore")
def mithril_ore():
    # Slate rock split open along a seam of pale cyan crystal that glows.
    icon = Icon()
    t = ramp("4a5664")
    p = icon.poly([(4, 18), (8, 9), (16, 5), (24, 8), (28, 17), (24, 26), (14, 28), (7, 25)], t)
    _speckle(icon, p, t[3], 0.12, 8)
    icon.poly([(8, 21), (13, 14), (17, 12), (23, 9), (24, 12), (18, 16), (14, 20), (9, 24)], ramp(MITHRIL))
    for (x, y) in ((14, 9), (15, 9), (16, 8)):
        icon.dots([(x, y)], _c(MITHRIL))
    icon.dots([(20, 11), (15, 16)], WHITE)
    _glow(icon, [(25, 7), (6, 24)], "c8f8ff")
    return icon


@item("adamantite_ore")
def adamantite_ore():
    # Black rock with sharp red adamantite shards breaking out of it.
    icon = Icon()
    t = ramp("4a3e44")
    p = icon.poly([(4, 21), (7, 13), (14, 10), (23, 11), (28, 18), (25, 27), (12, 28)], t)
    _speckle(icon, p, t[3], 0.12, 9)
    a = ramp(ADAMANT)
    icon.poly([(10, 17), (12, 5), (15, 15)], a)
    icon.poly([(16, 16), (21, 3), (24, 8), (20, 17)], a)
    icon.poly([(21, 20), (27, 12), (25, 21)], a)
    icon.dots([(12, 7), (21, 5), (26, 14)], (255, 200, 190))
    return icon


@item("obsidian_ore")
def obsidian_ore():
    # A chunk of black volcanic glass: smooth curved break faces with a
    # violet sheen, sharp edges.
    icon = Icon()
    t = ramp(OBSIDIAN)
    icon.poly([(4, 20), (9, 9), (18, 4), (27, 9), (28, 20), (20, 28), (9, 27)], t)
    icon.poly([(9, 9), (18, 4), (20, 12), (12, 16)], [_c("6a5a8a")] * 5, flat=True, rim=False)
    icon.poly([(20, 12), (27, 9), (28, 20), (21, 19)], [_c("2a2238")] * 5, flat=True, rim=False)
    icon.dots([(12, 9), (13, 9), (14, 8), (22, 14), (23, 15)], (200, 180, 240))
    icon.dots([(10, 20), (11, 22), (13, 23)], (120, 100, 160))
    return icon


@item("coal")
def coal():
    # Three lumps of coal heaped together, black with oily blue sheen.
    icon = Icon()
    for (box, seed) in (((4, 14, 17, 27), 1), ((15, 15, 28, 27), 2), ((9, 5, 23, 18), 3)):
        p = icon.ellipse(box, ramp("3a3a42"))
        icon.scatter(p, (24, 24, 30), 0.2, seed)
        x0, y0 = box[0] + 3, box[1] + 2
        icon.dots([(x0, y0), (x0 + 1, y0)], (120, 130, 160))
    return icon


@item("ember_core")
def ember_core():
    # A fist-sized stone heart from an ember creature: cracked black crust,
    # orange fire glowing through the cracks.
    icon = Icon()
    t = ramp("4a3a3a")
    icon.ellipse((5, 5, 27, 27), t)
    hot = _c("ffb040")
    for line in ([(9, 12), (12, 14), (14, 13), (17, 16), (21, 15), (24, 18)], [(16, 7), (15, 10), (17, 16), (15, 20), (16, 25)], [(8, 20), (12, 19), (15, 20)]):
        for a, b in zip(line, line[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            for i in range(n + 1):
                icon.dots([(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n))], hot)
    icon.dots([(17, 16), (16, 16), (17, 15)], (255, 240, 180))
    _glow(icon, [(16, 3), (29, 16), (3, 16)], EMBER)
    return icon


@item("magma_core")
def magma_core():
    # A molten heart: a bright orange ball with a darker skin forming in
    # plates, a drip of lava falling from its bottom.
    icon = Icon()
    icon.ellipse((5, 4, 27, 26), ramp("ff7a2a"))
    for (box) in ((7, 6, 14, 12), (18, 7, 24, 13), (9, 17, 16, 23), (19, 18, 25, 23)):
        icon.ellipse(box, ramp("6a2a1a"))
    icon.ellipse((13, 11, 19, 17), ramp("ffe080"))
    icon.poly([(14, 25), (18, 25), (16, 30)], ramp("ff5a2a"))
    icon.dots([(16, 13)], WHITE)
    return icon


# ===================================================================== ingots

def _box(x0, y0, x1, y1, dx=3, dy=4, taper=0):
    """The three faces of a bar: front x0..x1 by y0..y1, the top running
    back up and right by dx, dy (narrower by `taper` each end)."""
    top = [(x0 + taper, y0), (x1 - taper, y0), (x1 - taper + dx, y0 - dy), (x0 + taper + dx, y0 - dy)]
    front = [(x0, y1), (x0 + taper, y0), (x1 - taper, y0), (x1, y1)]
    side = [(x1 - taper, y0), (x1 - taper + dx, y0 - dy), (x1 + dx, y1 - dy), (x1, y1)]
    return top, front, side


def _bar(icon, top, front, side, colour, top_light=0.25):
    """A bar seen from above and in front: three faces, lit top, mid front,
    dark side."""
    base = _c(colour)
    t = ramp(colour)
    icon.poly(top, [mix(base, (255, 255, 255), top_light)] * 5, flat=True)
    icon.poly(front, [base] * 5, flat=True)
    icon.poly(side, [t[3]] * 5, flat=True)
    return t


@item("copper_ingot")
def copper_ingot():
    # A short cast copper bar with sloped ends and a round pour mark.
    icon = Icon()
    t = _bar(icon, *_box(5, 15, 23, 23, 4, 4, 2), COPPER)
    icon.dots([(16, 13), (17, 13), (17, 12)], t[3])
    icon.dots([(8, 17), (9, 17), (10, 17)], t[0])
    return icon


@item("bronze_ingot")
def bronze_ingot():
    # Two bronze bars stacked crosswise, dull golden brown.
    icon = Icon()
    _bar(icon, *_box(3, 20, 18, 26, 3, 3, 1), BRONZE)
    t = _bar(icon, *_box(10, 13, 25, 19, 3, 3, 1), BRONZE)
    icon.dots([(12, 15), (13, 15), (14, 15)], t[0])
    return icon


@item("iron_ingot")
def iron_ingot():
    # A plain grey iron bar with a smith's hammer stamp on top.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 0), IRON)
    icon.dots([(15, 12), (16, 12), (17, 12), (16, 13)], t[4])
    icon.dots([(6, 17), (7, 17), (8, 17), (9, 17)], t[0])
    return icon


@item("silver_ingot")
def silver_ingot():
    # A polished silver bar, bright with a long reflection and a crescent
    # moon stamp.
    icon = Icon()
    t = _bar(icon, *_box(5, 15, 24, 22, 4, 4, 1), SILVER, 0.1)
    icon.dots([(16, 12), (15, 13), (16, 14)], t[3])
    icon.dots([(x, 17) for x in range(7, 21)], WHITE)
    icon.sparkle(26, 9)
    return icon


@item("gold_ingot")
def gold_ingot():
    # A classic trapezoid gold bar, gleaming, stamped with a little crown.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 25, 24, 3, 5, 4), GOLD, 0.3)
    icon.dots([(14, 12), (16, 12), (18, 12), (14, 13), (15, 13), (16, 13), (17, 13), (18, 13)], t[3])
    icon.dots([(x, 18) for x in range(8, 14)], (255, 250, 220))
    icon.sparkle(7, 8, (255, 240, 180))
    return icon


@item("mithril_ingot")
def mithril_ingot():
    # A slim pale mithril bar, so light it seems to glow, a rune line on top.
    icon = Icon()
    t = _bar(icon, *_box(4, 16, 24, 21, 4, 4, 1), MITHRIL, 0.25)
    icon.dots([(10, 14), (12, 13), (14, 14), (16, 13), (18, 14), (20, 13)], _c("4a8a9a"))
    _glow(icon, [(5, 13), (28, 12), (16, 24)], "c8f8ff")
    return icon


@item("adamantite_ingot")
def adamantite_ingot():
    # A heavy six-sided adamantite billet, red-black with hot red edges.
    icon = Icon()
    t = ramp(ADAMANT)
    icon.poly([(6, 12), (10, 8), (26, 8), (22, 12)], [mix(_c(ADAMANT), (255, 255, 255), 0.2)] * 5, flat=True)
    icon.poly([(6, 12), (22, 12), (22, 22), (6, 22)], [t[2]] * 5, flat=True)
    icon.poly([(22, 12), (26, 8), (26, 18), (22, 22)], [t[4]] * 5, flat=True)
    icon.poly([(6, 22), (22, 22), (20, 25), (8, 25)], [t[4]] * 5, flat=True)
    icon.dots([(x, 12) for x in range(6, 23)], (255, 200, 170))
    icon.dots([(9, 16), (10, 17), (18, 15)], t[3])
    return icon


@item("obsidian_ingot")
def obsidian_ingot():
    # A bar of black glass, glossy, a violet crack through it.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 1), OBSIDIAN, 0.2)
    icon.dots([(14, 15), (15, 17), (14, 19), (16, 20), (17, 22)], (170, 140, 230))
    icon.dots([(9, 13), (10, 13), (6, 17), (6, 18)], (200, 190, 230))
    return icon


@item("heartstone_ingot")
def heartstone_ingot():
    # A red heartstone bar with a heart raised on top that pulses with light.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 1), HEART, 0.2)
    icon.dots([(14, 12), (15, 12), (17, 12), (18, 12), (14, 13), (15, 13), (16, 13), (17, 13), (18, 13), (15, 14), (16, 14), (17, 14)], (255, 180, 190))
    _glow(icon, [(16, 9), (15, 8), (17, 8)], "ff8a9a")
    return icon


@item("void_ingot")
def void_ingot():
    # A bar of void metal: deep violet-black with a slow swirl and stars
    # inside it, its edges fading into purple haze.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 1), "3a2a5a", 0.25)
    for a in range(0, 300, 30):
        x = round(15 + math.cos(math.radians(a)) * (2 + a / 90))
        y = round(19 + math.sin(math.radians(a)) * (1 + a / 200))
        icon.dots([(x, y)], _c(VOID))
    icon.dots([(9, 18), (21, 20), (18, 12)], WHITE)
    _glow(icon, [(4, 14), (29, 22), (13, 25)], "b090ff")
    return icon


# ======================================================================= logs

def _log(icon, colour, x0=3, y0=23, x1=24, y1=8, r=5):
    """A log lying from the lower left up to the upper right: its bark."""
    t = ramp(colour)
    pts = []
    nx, ny = (y1 - y0), -(x1 - x0)
    n = math.hypot(nx, ny)
    nx, ny = nx / n * r, ny / n * r
    pts = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
    return icon.poly(pts, t)


@item("oak_wood")
def oak_wood():
    # An oak log: thick ridged brown bark, a pale end with growth rings and
    # a dark heart, a stub of a cut branch.
    icon = Icon()
    t = ramp("7a5434")
    p = _log(icon, "7a5434")
    for k in range(5):
        icon.dots([(6 + k * 3 + j, 20 - k * 3 - j) for j in range(3)], t[4])
    icon.ellipse((13, 13, 19, 18), t)
    icon.ellipse((19, 3, 29, 13), ramp("d8b078"))
    icon.ring((21, 5, 27, 11), 1, [_c("a87a48")] * 5)
    icon.dots([(24, 8)], _c("6a4424"))
    return icon


@item("pine_wood")
def pine_wood():
    # A slim pine log: grey-brown flaky bark, a pale yellow end with close
    # rings, a bead of amber resin.
    icon = Icon()
    t = ramp("5e4430")
    _log(icon, "5e4430", r=4)
    icon.scatter(set(icon.colour), t[1], 0.15, 6)
    icon.ellipse((19, 4, 27, 12), ramp("e8cc90"))
    for rr in (1, 3):
        icon.ring((23 - rr, 8 - rr, 23 + rr, 8 + rr), 1, [_c("c8a060")] * 5)
    icon.ellipse((9, 19, 12, 22), ramp("f0a830"))
    icon.dots([(10, 20)], WHITE)
    return icon


@item("ancient_wood")
def ancient_wood():
    # A huge dark log from an ancient tree, moss over its top and two small
    # mushrooms growing from it, rings too many to count.
    icon = Icon()
    t = ramp("4a3a2e")
    _log(icon, "4a3a2e", x0=3, y0=24, x1=23, y1=9, r=6)
    icon.ellipse((17, 3, 29, 15), ramp("b89060"))
    for rr in (1, 3, 5):
        icon.ring((23 - rr, 9 - rr, 23 + rr, 9 + rr), 1, [_c("8a6a40")] * 5)
    moss = icon.poly([(4, 16), (9, 13), (14, 9), (17, 7), (17, 10), (10, 16), (5, 19)], ramp("6a9a3a"))
    icon.scatter(moss, _c("8ab858"), 0.3, 2)
    for (x, y) in ((8, 13), (12, 10)):
        icon.ellipse((x - 2, y - 2, x + 2, y + 1), ramp("d8a070"))
    return icon


@item("heartwood")
def heartwood():
    # Heartwood: deep red-brown bark, and in the cut end red rings round a
    # glowing crimson heart.
    icon = Icon()
    _log(icon, "5a3424")
    icon.ellipse((19, 3, 29, 13), ramp("c85a5a"))
    icon.ring((21, 5, 27, 11), 1, [_c("7a2030")] * 5)
    icon.ellipse((23, 7, 25, 9), ramp("ff8a9a"))
    for (x, y) in ((8, 19), (12, 15), (15, 13)):
        icon.dots([(x, y)], _c("a83040"))
    _glow(icon, [(30, 6), (24, 1), (18, 4)], "ff8a9a")
    return icon


@item("spiritwood")
def spiritwood():
    # Spiritwood: smooth pale grey-green bark, an end of teal rings that
    # glow, a small wisp drifting off.
    icon = Icon()
    t = ramp("6a8a8a")
    _log(icon, "6a8a8a")
    for k in range(3):
        icon.dots([(8 + k * 4, 16 - k * 4), (9 + k * 4, 16 - k * 4)], t[0])
    icon.ellipse((19, 3, 29, 13), ramp("d8f0e8"))
    icon.ring((21, 5, 27, 11), 1, [_c("8ac8c0")] * 5)
    icon.dots([(24, 8)], _c("c8fff0"))
    _glow(icon, [(14, 4), (15, 3), (12, 2)], "c8fff0")
    return icon
