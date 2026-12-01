"""Hand-drawn 16x16 versions of the items whose 32 loses what makes it
itself when halved: the patterns of wall blocks and floors (one-pixel
mortar lines vanish), and long thin things (whistles, feathers, the rod).
Each is drawn pixel by pixel on the 16 grid, in the same colours and light
as its 32."""
from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import small
from palette import WOOD, DARK_WOOD, PALE_WOOD, LEATHER, GOLD, IRON, SILVER, BONE, CLOTH_RED, WHITE

N = 16


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _wall(icon, colour, top=None, side=None):
    """A wall block at 16: front 1..11 by 4..14, top back to row 1, right
    side to column 14."""
    t = ramp(colour)
    icon.poly([(1, 4), (4, 1), (14, 1), (11, 4)], [_c(top) if top else mix(t[2], (255, 255, 255), 0.25)] * 5, flat=True)
    icon.poly([(11, 4), (14, 1), (14, 11), (11, 14)], [_c(side) if side else t[3]] * 5, flat=True)
    icon.rect((1, 4, 11, 14), [t[2]] * 5, flat=True)
    return t


def _h(icon, y, x0, x1, colour):
    icon.dots([(x, y) for x in range(x0, x1 + 1)], _c(colour))


def _v(icon, x, y0, y1, colour):
    icon.dots([(x, y) for y in range(y0, y1 + 1)], _c(colour))


# ================================================================== walls

@small("stone_wall_block")
def stone_wall_block():
    icon = Icon(N)
    t = _wall(icon, "a8a5b2")
    _h(icon, 9, 1, 11, t[4])
    _v(icon, 6, 4, 8, t[4])
    _v(icon, 4, 10, 14, t[4])
    _v(icon, 9, 10, 14, t[4])
    icon.dots([(2, 5), (7, 5), (2, 10)], t[0])
    return icon


@small("brick_wall")
def brick_wall():
    icon = Icon(N)
    _wall(icon, "b8584a")
    for i, y in enumerate((6, 9, 12)):
        _h(icon, y, 1, 11, "e0d0b8")
        for x in ((4, 8) if i % 2 == 0 else (2, 6, 10)):
            _v(icon, x, y - 2, y - 1, "e0d0b8")
    return icon


@small("dark_brick_wall")
def dark_brick_wall():
    icon = Icon(N)
    _wall(icon, "6a5868")
    for i, y in enumerate((6, 9, 12)):
        _h(icon, y, 1, 11, "2a2028")
        for x in ((4, 8) if i % 2 == 0 else (2, 6, 10)):
            _v(icon, x, y - 2, y - 1, "2a2028")
    return icon


@small("cobble_wall")
def cobble_wall():
    icon = Icon(N)
    _wall(icon, "6a6058")
    for (x, y, col) in ((3, 6, "b8ae9a"), (7, 6, "a89e8e"), (5, 9, "988e80"), (9, 9, "b8ae9a"), (3, 12, "a89e8e"), (8, 12, "988e80")):
        icon.rect((x - 1, y - 1, x + 1, y), ramp(col))
    return icon


@small("glass_wall")
def glass_wall():
    icon = Icon(N)
    _wall(icon, "4a4e5a")
    icon.rect((2, 5, 10, 13), ramp("9ac8e8"))
    _v(icon, 6, 5, 13, "4a4e5a")
    _h(icon, 9, 2, 10, "4a4e5a")
    icon.dots([(3, 12), (4, 11), (8, 7)], WHITE)
    return icon


@small("heartstone_wall")
def heartstone_wall():
    icon = Icon(N)
    t = _wall(icon, "c8404e")
    _h(icon, 9, 1, 11, t[4])
    _v(icon, 6, 4, 8, t[4])
    _v(icon, 4, 10, 14, t[4])
    icon.dots([(2, 6), (3, 7), (8, 11), (9, 12)], (255, 140, 150))
    return icon


@small("ice_wall")
def ice_wall():
    icon = Icon(N)
    t = _wall(icon, "bfe8ff")
    icon.dots([(3, 6), (4, 7), (5, 9), (8, 10), (9, 12)], t[3])
    icon.dots([(2, 5), (7, 6)], WHITE)
    return icon


@small("marble_wall")
def marble_wall():
    icon = Icon(N)
    _wall(icon, "ece8f0")
    icon.dots([(1, 7), (2, 7), (3, 8), (4, 8), (5, 7), (6, 7), (7, 9), (8, 9), (9, 8), (10, 8), (2, 12), (3, 11), (4, 11), (5, 12), (6, 12)], (150, 146, 162))
    return icon


@small("mossy_wall")
def mossy_wall():
    icon = Icon(N)
    t = _wall(icon, "9a98a0", top="6a9a3a")
    _h(icon, 9, 1, 11, t[4])
    _v(icon, 6, 9, 14, t[4])
    icon.poly([(1, 4), (11, 4), (10, 6), (7, 5), (5, 7), (3, 5), (1, 7)], ramp("6a9a3a"))
    icon.dots([(8, 12)], (110, 160, 70))
    return icon


@small("obsidian_wall")
def obsidian_wall():
    icon = Icon(N)
    _wall(icon, "4a3e62")
    _h(icon, 9, 1, 11, "1a1428")
    _v(icon, 6, 4, 9, "1a1428")
    _v(icon, 4, 9, 14, "1a1428")
    icon.dots([(2, 5), (3, 5), (7, 5), (5, 10)], (200, 180, 240))
    return icon


@small("rootwood_wall")
def rootwood_wall():
    icon = Icon(N)
    _wall(icon, "4a3424")
    for (y, col) in ((6, "8a6240"), (9, "7a5236"), (12, "8a6240")):
        _h(icon, y, 1, 11, col)
        _h(icon, y + 1, 2, 10, ramp(col)[3])
    return icon


@small("ruined_wall_block")
def ruined_wall_block():
    icon = Icon(N)
    t = ramp("7d7986")
    icon.poly([(1, 14), (1, 4), (4, 1), (8, 1), (7, 4), (9, 7), (11, 7), (11, 14)], [t[2]] * 5, flat=True)
    icon.poly([(11, 7), (14, 4), (14, 11), (11, 14)], [t[3]] * 5, flat=True)
    _h(icon, 10, 1, 11, t[4])
    icon.dots([(4, 6), (4, 7), (5, 8)], t[4])
    icon.dots([(2, 13), (2, 12)], (90, 160, 64))
    return icon


@small("sandstone_wall")
def sandstone_wall():
    icon = Icon(N)
    _wall(icon, "e0c088")
    for y in (6, 9, 12):
        _h(icon, y, 1, 11, "c89c68")
    _v(icon, 6, 4, 14, "d0a878")
    return icon


@small("timber_wall")
def timber_wall():
    icon = Icon(N)
    _wall(icon, "e8dcc0")
    for (a, b) in (((1, 4), (11, 4)), ((1, 9), (11, 9))):
        _h(icon, a[1], a[0], b[0], DARK_WOOD)
    _v(icon, 1, 4, 14, DARK_WOOD)
    _v(icon, 11, 4, 14, DARK_WOOD)
    icon.dots([(2, 10), (3, 11), (4, 11), (5, 12), (6, 12), (7, 13), (8, 13), (9, 14), (10, 14)], ramp(DARK_WOOD)[2])
    return icon


@small("wooden_wall")
def wooden_wall():
    icon = Icon(N)
    t = _wall(icon, "8a6238")
    for x in (4, 8):
        _v(icon, x, 4, 14, t[4])
    icon.dots([(2, 5), (6, 5), (10, 5), (2, 13), (6, 13), (10, 13)], (60, 46, 40))
    return icon


@small("palisade_wall")
def palisade_wall():
    icon = Icon(N)
    for x in (1, 4, 7, 10, 13):
        icon.poly([(x, 15), (x, 4), (x + 1, 2), (x + 2, 4), (x + 2, 15)], ramp(WOOD))
    _h(icon, 7, 1, 14, "d8b878")
    _h(icon, 12, 1, 14, "d8b878")
    return icon


# ================================================================= floors

@small("floor_plank")
def floor_plank():
    icon = Icon(N)
    t = ramp("a87a48")
    icon.rect((1, 1, 14, 14), [t[2]] * 5, flat=True)
    for x in (4, 8, 11):
        _v(icon, x, 1, 14, t[4])
    icon.dots([(2, 6), (3, 6), (5, 10), (6, 10), (9, 4), (10, 4), (12, 9), (13, 9)], t[4])
    return icon


@small("floor_stone")
def floor_stone():
    icon = Icon(N)
    t = ramp("9a98a0")
    icon.rect((1, 1, 14, 14), [t[2]] * 5, flat=True)
    _h(icon, 7, 1, 14, t[4])
    _v(icon, 7, 1, 14, t[4])
    for (x, y) in ((2, 2), (8, 2), (2, 8), (8, 8)):
        _h(icon, y, x, x + 4, t[1])
    return icon


@small("floor_cobble")
def floor_cobble():
    icon = Icon(N)
    icon.rect((1, 1, 14, 14), [_c("5a5048")] * 5, flat=True)
    for y in (2, 6, 10):
        for x in range(2 + (y // 4 % 2) * 2, 14, 4):
            icon.rect((x, y, x + 2, y + 2), ramp("b0a088" if (x + y) % 3 else "988a70"))
    return icon


@small("floor_sand")
def floor_sand():
    icon = Icon(N)
    t = ramp("d8c08a")
    icon.rect((1, 1, 14, 14), [t[2]] * 5, flat=True)
    for y in (3, 7, 11):
        icon.dots([(x, y + (1 if (x // 3) % 2 else 0)) for x in range(1, 15)], t[3])
    return icon


@small("floor_moss")
def floor_moss():
    icon = Icon(N)
    t = ramp("8a8a80")
    icon.rect((1, 1, 14, 14), [t[2]] * 5, flat=True)
    _h(icon, 7, 1, 14, "5a8a3a")
    _v(icon, 7, 1, 14, "5a8a3a")
    icon.poly([(1, 10), (4, 9), (6, 12), (6, 14), (1, 14)], ramp("6a9a3a"))
    return icon


@small("floor_snow")
def floor_snow():
    icon = Icon(N)
    t = ramp("e6eef6")
    icon.rect((1, 1, 14, 14), [t[2]] * 5, flat=True)
    for (x, y) in ((4, 12), (7, 9), (9, 6), (12, 3)):
        icon.dots([(x, y), (x, y + 1)], (176, 194, 220))
    icon.dots([(3, 3), (12, 12)], WHITE)
    return icon


# ========================================================= thin things

@small("feather")
def feather():
    icon = Icon(N)
    icon.poly([(13, 1), (14, 2), (8, 9), (5, 11), (7, 7)], ramp("f0ece4"))
    icon.dots([(2, 14), (3, 13), (4, 12), (5, 11)], (200, 184, 154))
    return icon


@small("pheasant_feather")
def pheasant_feather():
    icon = Icon(N)
    icon.poly([(14, 1), (15, 2), (5, 12), (3, 13), (4, 11)], ramp("b8803a"))
    icon.dots([(6, 10), (9, 7), (12, 4)], (40, 28, 20))
    icon.dots([(1, 14), (2, 13)], (106, 74, 42))
    return icon


@small("harpy_feather")
def harpy_feather():
    icon = Icon(N)
    icon.poly([(13, 1), (15, 3), (8, 10), (4, 12), (6, 8)], ramp("607aa4"))
    icon.dots([(2, 14), (3, 13), (4, 12)], (216, 224, 236))
    icon.dots([(14, 2), (13, 1)], WHITE)
    return icon


@small("pony_whistle")
def pony_whistle():
    icon = Icon(N)
    icon.poly([(4, 6), (7, 4), (14, 11), (11, 14)], ramp(PALE_WOOD))
    icon.dots([(10, 10), (11, 11)], (58, 36, 24))
    icon.dots([(1, 1), (2, 2), (3, 3), (4, 4)], (200, 168, 112))
    icon.dots([(1, 8), (1, 9), (2, 10), (3, 10), (4, 9), (4, 8)], ramp(IRON)[2])
    return icon


@small("horse_whistle")
def horse_whistle():
    icon = Icon(N)
    icon.poly([(4, 6), (7, 4), (14, 11), (11, 14)], ramp(GOLD))
    icon.dots([(10, 10), (11, 11)], (90, 64, 32))
    icon.dots([(1, 1), (2, 2), (3, 3), (2, 1), (3, 2)], ramp(LEATHER)[2])
    return icon


@small("sand_strider_whistle")
def sand_strider_whistle():
    icon = Icon(N)
    icon.poly([(3, 5), (6, 3), (14, 11), (11, 14)], ramp(BONE))
    icon.rect((5, 6, 8, 8), ramp("4a8ac8"))
    icon.dots([(10, 10), (11, 11)], (106, 90, 64))
    return icon


@small("frost_elk_whistle")
def frost_elk_whistle():
    icon = Icon(N)
    icon.line([(2, 14), (5, 9), (9, 5), (13, 2)], 3, ramp("e0d8c8"))
    _h(icon, 10, 4, 6, SILVER)
    icon.dots([(14, 1), (13, 1)], WHITE)
    return icon


@small("fishing_rod")
def fishing_rod():
    icon = Icon(N)
    icon.line([(1, 14), (12, 2)], 1, ramp(PALE_WOOD))
    icon.dots([(1, 14), (2, 13), (3, 12)], ramp(LEATHER)[3])
    icon.rect((4, 10, 5, 11), ramp(IRON))
    _v(icon, 13, 3, 9, (232, 228, 216))
    icon.rect((12, 10, 14, 12), ramp(CLOTH_RED))
    icon.dots([(12, 12), (13, 12), (14, 12)], (240, 236, 228))
    return icon


@small("rowboat")
def rowboat():
    icon = Icon(N)
    icon.poly([(0, 7), (15, 7), (13, 12), (2, 12)], ramp(WOOD))
    _h(icon, 8, 1, 14, ramp(DARK_WOOD)[2])
    icon.dots([(3, 4), (4, 5), (5, 6), (12, 4), (11, 5), (10, 6)], ramp(PALE_WOOD)[1])
    icon.rect((2, 13, 13, 14), ramp("5a8ac8"))
    return icon
