"""Building blocks: walls (a block seen from above and in front, its right
side in shade), ground blocks (a slab seen corner-on) and floor tiles
(flat squares), each drawn on its own."""
import random

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import WOOD, DARK_WOOD, PALE_WOOD, WHITE


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


# A wall block: front face x 2..24, y 9..30; top runs back to y 3; the
# right side to x 30.
FRONT = (2, 9, 24, 30)


def _wall(icon, colour, top_colour=None, side_colour=None):
    t = ramp(colour)
    icon.poly([(2, 9), (8, 3), (30, 3), (24, 9)], [_c(top_colour) if top_colour else mix(t[2], (255, 255, 255), 0.25)] * 5, flat=True)
    icon.poly([(24, 9), (30, 3), (30, 24), (24, 30)], [_c(side_colour) if side_colour else t[3]] * 5, flat=True)
    icon.rect(FRONT, [t[2]] * 5, flat=True)
    return t


def _hline(icon, y, x0, x1, colour):
    icon.dots([(x, y) for x in range(x0, x1 + 1)], _c(colour))


def _vline(icon, x, y0, y1, colour):
    icon.dots([(x, y) for y in range(y0, y1 + 1)], _c(colour))


# ================================================================== walls

@item("stone_wall_block")
def stone_wall_block():
    # Big squared grey stones in two courses, mortar between.
    icon = Icon()
    t = _wall(icon, "a8a5b2")
    for y in (16, 23):
        _hline(icon, y, 2, 24, t[4])
    for (x, y0, y1) in ((13, 9, 16), (8, 16, 23), (19, 16, 23), (13, 23, 30)):
        _vline(icon, x, y0, y1, t[4])
    icon.dots([(3, 10), (14, 17), (3, 24), (20, 17)], t[0])
    return icon


@item("brick_wall")
def brick_wall():
    # Red bricks in a running bond with pale mortar.
    icon = Icon()
    t = _wall(icon, "b8584a")
    for i, y in enumerate(range(12, 30, 4)):
        _hline(icon, y, 2, 24, "d8c8b0")
        for x in range(2 + (i % 2) * 4 + 4, 24, 8):
            _vline(icon, x, y - 3, y - 1, "d8c8b0")
    _hline(icon, 29, 2, 24, "d8c8b0")
    return icon


@item("dark_brick_wall")
def dark_brick_wall():
    # Dark purple-grey bricks, narrow, with black mortar.
    icon = Icon()
    t = _wall(icon, "6a5868")
    for i, y in enumerate(range(12, 30, 3)):
        _hline(icon, y, 2, 24, "2a2028")
        for x in range(2 + (i % 2) * 3 + 3, 24, 6):
            _vline(icon, x, y - 2, y - 1, "2a2028")
    return icon


@item("cobble_wall")
def cobble_wall():
    # Rounded field stones of mixed grey-brown set in mortar.
    icon = Icon()
    _wall(icon, "8a8070")
    r = random.Random(3)
    for (x, y) in ((6, 13), (13, 12), (20, 13), (9, 19), (17, 19), (5, 25), (13, 26), (21, 25)):
        col = r.choice(("a89e8e", "b8ae9a", "988e80"))
        icon.ellipse((x - 3, y - 3, x + 3, y + 3), ramp(col))
    return icon


@item("glass_wall")
def glass_wall():
    # A pane of glass in a lead frame, sky-blue, a bright streak of shine.
    icon = Icon()
    _wall(icon, "4a4e5a")
    icon.rect((4, 11, 22, 28), ramp("9ac8e8"))
    _vline(icon, 13, 11, 28, "4a4e5a")
    _hline(icon, 19, 4, 22, "4a4e5a")
    icon.dots([(6, 26), (7, 25), (8, 24), (9, 23), (15, 17), (16, 16), (17, 15)], WHITE)
    return icon


@item("heartstone_wall")
def heartstone_wall():
    # Crimson heartstone blocks laced with brighter red veins that glow.
    icon = Icon()
    t = _wall(icon, "c8404e")
    for y in (16, 23):
        _hline(icon, y, 2, 24, t[4])
    for (x, y0, y1) in ((13, 9, 16), (8, 16, 23), (19, 16, 23), (13, 23, 30)):
        _vline(icon, x, y0, y1, t[4])
    icon.dots([(4, 12), (5, 13), (6, 13), (7, 14), (16, 19), (17, 20), (18, 20), (9, 26), (10, 27)], (255, 140, 150))
    return icon


@item("ice_wall")
def ice_wall():
    # A block of clear blue ice with cracks and trapped bubbles.
    icon = Icon()
    t = _wall(icon, "bfe8ff")
    icon.dots([(5, 12), (6, 14), (8, 15), (9, 18), (15, 20), (17, 23), (18, 26)], t[3])
    icon.dots([(11, 13), (19, 15), (7, 24)], WHITE)
    icon.dots([(4, 11), (5, 11), (4, 12)], WHITE)
    return icon


@item("marble_wall")
def marble_wall():
    # Polished white marble with grey veins running across it.
    icon = Icon()
    t = _wall(icon, "ece8f0")
    for pts in (((2, 14), (8, 17), (13, 15), (20, 19), (24, 18)), ((4, 27), (10, 23), (16, 25), (22, 22))):
        for a, b in zip(pts, pts[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            icon.dots([(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)], (160, 156, 170))
    _hline(icon, 19, 2, 24, t[3])
    return icon


@item("mossy_wall")
def mossy_wall():
    # Old grey stone blocks with green moss creeping over the top and down.
    icon = Icon()
    t = _wall(icon, "9a98a0", top_colour="6a9a3a")
    for y in (16, 23):
        _hline(icon, y, 2, 24, t[4])
    for (x, y0, y1) in ((13, 9, 16), (8, 16, 23), (19, 16, 23)):
        _vline(icon, x, y0, y1, t[4])
    moss = icon.poly([(2, 9), (24, 9), (22, 13), (17, 11), (12, 15), (7, 12), (2, 16)], ramp("6a9a3a"))
    icon.scatter(moss, _c("8ab858"), 0.3, 2)
    icon.dots([(15, 22), (16, 22), (5, 26)], (110, 160, 70))
    return icon


@item("obsidian_wall")
def obsidian_wall():
    # Glossy black-violet volcanic glass blocks with sharp highlights.
    icon = Icon()
    t = _wall(icon, "4a3e62")
    for y in (19,):
        _hline(icon, y, 2, 24, "1a1428")
    _vline(icon, 13, 9, 19, "1a1428")
    _vline(icon, 9, 19, 30, "1a1428")
    icon.dots([(3, 10), (4, 10), (5, 11), (14, 10), (15, 11), (10, 20), (11, 21)], (190, 170, 230))
    return icon


@item("rootwood_wall")
def rootwood_wall():
    # A wall of grown wood: thick roots woven together, bark brown, a
    # little moss in the gaps.
    icon = Icon()
    _wall(icon, "4a3424")
    for (y, col) in ((12, "7a5236"), (17, "8a6240"), (22, "7a5236"), (27, "8a6240")):
        icon.line([(2, y + (1 if y % 2 else -1)), (13, y), (24, y + 1)], 3, ramp(col))
    icon.dots([(6, 15), (18, 20), (10, 25)], (110, 160, 70))
    return icon


@item("ruined_wall_block")
def ruined_wall_block():
    # A broken old wall: its top crumbled away on one side, cracks, a weed.
    icon = Icon()
    t = ramp("7d7986")
    icon.poly([(2, 30), (2, 9), (8, 3), (16, 3), (13, 9), (18, 14), (24, 15), (24, 30)], [t[2]] * 5, flat=True)
    icon.poly([(24, 15), (30, 9), (30, 24), (24, 30)], [t[3]] * 5, flat=True)
    _hline(icon, 18, 2, 24, t[4])
    _hline(icon, 24, 2, 24, t[4])
    icon.dots([(7, 12), (8, 13), (8, 14), (9, 15), (17, 21), (18, 22)], t[4])
    icon.line([(5, 30), (4, 24)], 1, ramp("5aa040"))
    for (x, y) in ((20, 13), (22, 12)):
        icon.ellipse((x - 1, y - 1, x + 1, y + 1), ramp("7d7986"))
    return icon


@item("sandstone_wall")
def sandstone_wall():
    # Sandstone in soft horizontal layers of buff and rose.
    icon = Icon()
    t = _wall(icon, "e0c088")
    for i, y in enumerate(range(12, 30, 4)):
        icon.rect((2, y, 24, y + 1), [_c("d0a878") if i % 2 else _c("e8cc98")] * 5, flat=True, rim=False)
    _vline(icon, 12, 9, 30, t[3])
    return icon


@item("timber_wall")
def timber_wall():
    # A half-timbered wall: white plaster between dark oak beams in a
    # cross.
    icon = Icon()
    _wall(icon, "e8dcc0")
    for (a, b) in (((2, 9), (2, 30)), ((24, 9), (24, 30))):
        icon.line([a, b], 2, ramp(DARK_WOOD))
    icon.line([(2, 19), (24, 19)], 2, ramp(DARK_WOOD))
    icon.line([(3, 10), (23, 29)], 2, ramp(DARK_WOOD))
    icon.line([(3, 9), (24, 9)], 2, ramp(DARK_WOOD))
    return icon


@item("wooden_wall")
def wooden_wall():
    # Upright wooden planks with nail heads and grain.
    icon = Icon()
    t = _wall(icon, "8a6238")
    for x in (7, 13, 19):
        _vline(icon, x, 9, 30, t[4])
    for x in (4, 10, 16, 22):
        icon.dots([(x, 11), (x, 27)], (50, 40, 40))
        icon.dots([(x, 16), (x, 20)], t[3])
    return icon


@item("palisade_wall")
def palisade_wall():
    # A palisade: a row of sharpened logs lashed together.
    icon = Icon()
    for x in (2, 8, 14, 20, 26):
        icon.poly([(x, 30), (x, 7), (x + 2, 3), (x + 4, 7), (x + 4, 30)], ramp(WOOD))
        icon.dots([(x + 1, 8)], ramp(PALE_WOOD)[0])
    for y in (12, 24):
        icon.line([(2, y), (30, y)], 1, ramp("c8a870"))
    return icon


# =========================================================== ground blocks

def _slab(icon, top, soil="7a5434"):
    """A ground slab corner-on: its top face, the soil below on two sides."""
    icon.poly([(2, 14), (16, 22), (16, 30), (2, 22)], ramp(soil))
    icon.poly([(16, 22), (30, 14), (30, 22), (16, 30)], ramp(mix(_c(soil), (20, 14, 30), 0.25)))
    return icon.poly([(16, 6), (30, 14), (16, 22), (2, 14)], ramp(top))


@item("grass_turf")
def grass_turf():
    # A block of turf: bright grass on top with blades hanging over the
    # brown earth edge.
    icon = Icon()
    face = _slab(icon, "6aaa3a")
    icon.scatter(face, _c("8ac858"), 0.2, 2)
    for (x, y) in ((4, 16), (7, 18), (10, 19), (13, 21), (19, 21), (22, 19), (25, 18), (28, 16)):
        icon.put(x, y, _c("5a9a30"), part=False)
    return icon


@item("dry_grass_turf")
def dry_grass_turf():
    # A block of dry straw-yellow grass over dusty earth.
    icon = Icon()
    face = _slab(icon, "c8b060", "8a6a44")
    icon.scatter(face, _c("e0cc80"), 0.2, 3)
    icon.scatter(face, _c("a89040"), 0.12, 4)
    return icon


@item("crimson_moss")
def crimson_moss():
    # A block covered in red moss, little bright red spore heads on it.
    icon = Icon()
    face = _slab(icon, "a8303e", "5a3030")
    icon.scatter(face, _c("c84050"), 0.2, 5)
    for (x, y) in ((10, 12), (18, 10), (15, 16), (22, 14)):
        icon.dots([(x, y)], (255, 140, 150))
    return icon


@item("mushroom_turf")
def mushroom_turf():
    # A block of dark violet loam with small mushrooms sprouting from it.
    icon = Icon()
    face = _slab(icon, "6a5a7a", "4a3a40")
    icon.scatter(face, _c("8a7a9a"), 0.15, 6)
    for (x, y) in ((10, 12), (19, 11), (16, 16), (22, 15)):
        icon.dots([(x, y)], (232, 220, 192))
        icon.dots([(x - 1, y - 1), (x, y - 1), (x + 1, y - 1)], (200, 90, 200))
    return icon


@item("packed_snow")
def packed_snow():
    # A block of packed snow, white with blue shade, over frozen earth.
    icon = Icon()
    face = _slab(icon, "eef4fa", "8a8aa0")
    icon.scatter(face, _c("c8d8ec"), 0.15, 7)
    icon.dots([(9, 12), (20, 11)], WHITE)
    return icon


@item("salt_flat")
def salt_flat():
    # A block of white salt crust cracked into plates.
    icon = Icon()
    face = _slab(icon, "f0ece0", "b8a888")
    for pts in (((6, 14), (12, 14), (16, 18)), ((16, 8), (16, 13), (22, 15)), ((12, 14), (16, 13))):
        for a, b in zip(pts, pts[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            icon.dots([(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)], (190, 180, 160))
    return icon


@item("ash_heap")
def ash_heap():
    # A block of grey ash with a few embers still glowing in it.
    icon = Icon()
    face = _slab(icon, "6a6668", "3a3434")
    icon.scatter(face, _c("8a8688"), 0.2, 8)
    icon.dots([(11, 13), (19, 12), (16, 17)], (255, 130, 50))
    return icon


@item("cinder_path")
def cinder_path():
    # A path of black cinders with orange glowing bits between.
    icon = Icon()
    face = _slab(icon, "3a2e2e", "2a2020")
    icon.scatter(face, _c("5a4444"), 0.25, 9)
    icon.dots([(10, 13), (18, 11), (21, 16), (14, 17), (8, 15)], (255, 130, 50))
    return icon


@item("clay_mud")
def clay_mud():
    # A slab of wet orange-brown clay with puddles shining in it.
    icon = Icon()
    face = _slab(icon, "a8704a", "6a4430")
    icon.ellipse((9, 11, 15, 14), ramp("7a8aa0"))
    icon.ellipse((17, 14, 23, 17), ramp("7a8aa0"))
    icon.dots([(10, 12), (18, 15)], WHITE)
    return icon


@item("flagstones")
def flagstones():
    # A block paved with big flat flagstones in grey and buff.
    icon = Icon()
    face = _slab(icon, "a8a090", "6a6058")
    for (a, b) in (((9, 10), (23, 18)), ((9, 18), (23, 10)), ((16, 6), (16, 22))):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        icon.dots([(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)], (90, 84, 78))
    icon.dots([(16, 9), (12, 14), (20, 14)], (200, 194, 180))
    return icon


@item("stone_path")
def stone_path():
    # Round stepping stones set in packed earth.
    icon = Icon()
    _slab(icon, "8a6a44", "6a4c30")
    for (x, y) in ((10, 13), (16, 10), (22, 14), (16, 17)):
        icon.ellipse((x - 3, y - 2, x + 3, y + 2), ramp("a8a5b2"))
    return icon


@item("wooden_decking")
def wooden_decking():
    # A block of wooden deck boards running corner to corner.
    icon = Icon()
    _slab(icon, "b88a50", "6a4a2a")
    for k in range(-3, 4):
        a = (16 + k * 2 - 6, 10 + k * 2 + 3)
        b = (16 + k * 2 + 6, 10 + k * 2 - 3)
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        icon.dots([(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)], (120, 84, 44))
    return icon


# ================================================================= floors

@item("floor_plank")
def floor_plank():
    # Floor planks laid side by side with staggered ends and nails.
    icon = Icon()
    t = ramp("a87a48")
    icon.rect((2, 2, 29, 29), [t[2]] * 5, flat=True)
    for x in (8, 15, 22):
        _vline(icon, x, 2, 29, t[4])
    for (x, y) in ((3, 12), (9, 20), (16, 8), (23, 17)):
        _hline(icon, y, x, x + 4, t[4])
    for (x, y) in ((5, 5), (12, 24), (19, 12), (26, 26)):
        icon.dots([(x, y)], t[3])
    return icon


@item("floor_stone")
def floor_stone():
    # Square grey floor stones, four to a tile, worn smooth.
    icon = Icon()
    t = ramp("9a98a0")
    icon.rect((2, 2, 29, 29), [t[2]] * 5, flat=True)
    _hline(icon, 15, 2, 29, t[4])
    _vline(icon, 15, 2, 29, t[4])
    for (x, y) in ((3, 3), (16, 3), (3, 16), (16, 16)):
        _hline(icon, y, x, x + 11, t[1])
    return icon


@item("floor_cobble")
def floor_cobble():
    # Cobbles of mixed shapes packed tightly in a square.
    icon = Icon()
    icon.rect((2, 2, 29, 29), [_c("6a6058")] * 5, flat=True)
    r = random.Random(4)
    for y in range(5, 29, 6):
        for x in range(5 + (y // 6 % 2) * 3, 29, 6):
            icon.ellipse((x - 3, y - 2, x + 2, y + 2), ramp(r.choice(("a39478", "b0a088", "988a70"))))
    return icon


@item("floor_sand")
def floor_sand():
    # Raked sand in soft ripples.
    icon = Icon()
    t = ramp("d8c08a")
    icon.rect((2, 2, 29, 29), [t[2]] * 5, flat=True)
    for y in range(5, 29, 5):
        icon.dots([(x, y + (1 if (x // 4) % 2 else 0)) for x in range(2, 30)], t[3])
        icon.dots([(x, y - 1 + (1 if (x // 4) % 2 else 0)) for x in range(2, 30, 3)], t[0])
    return icon


@item("floor_moss")
def floor_moss():
    # Old flagstones with moss grown thick in the cracks and over a corner.
    icon = Icon()
    t = ramp("8a8a80")
    icon.rect((2, 2, 29, 29), [t[2]] * 5, flat=True)
    _hline(icon, 15, 2, 29, "5a8a3a")
    _vline(icon, 15, 2, 29, "5a8a3a")
    moss = icon.poly([(2, 20), (8, 18), (13, 23), (12, 29), (2, 29)], ramp("6a9a3a"))
    icon.scatter(moss, _c("8ab858"), 0.3, 6)
    icon.dots([(20, 6), (21, 7), (25, 22)], (110, 160, 70))
    return icon


@item("floor_snow")
def floor_snow():
    # Packed snow on a floor, white, blue-shaded footprints across it.
    icon = Icon()
    t = ramp("e6eef6")
    icon.rect((2, 2, 29, 29), [t[2]] * 5, flat=True)
    for (x, y) in ((8, 24), (13, 18), (18, 12), (23, 6)):
        icon.ellipse((x - 2, y - 2, x + 1, y + 2), [_c("b8c8e0")] * 5, flat=True, rim=False)
    icon.dots([(5, 6), (26, 25), (20, 20)], WHITE)
    return icon
