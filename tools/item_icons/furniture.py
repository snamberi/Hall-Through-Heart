"""Things to place: furniture, workstations, lights, farm and defence pieces,
and the kits and rootlings, each drawn on its own, seen a little from above
and in front."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import (STEEL, IRON, DARK_IRON, GOLD, WOOD, DARK_WOOD, PALE_WOOD, LEATHER, CLOTH_RED, CLOTH_BLUE, BONE, WHITE)

STONE = "9a98a0"


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _flame(icon, x, y, h=6):
    """A small fire: a bright core in an orange tongue in a red one."""
    icon.poly([(x - 3, y), (x - 2, y - h + 2), (x, y - h), (x + 2, y - h + 3), (x + 3, y)], ramp("f05a2a"))
    icon.poly([(x - 2, y), (x - 1, y - h + 3), (x + 1, y - h + 2), (x + 2, y)], ramp("ffa040"))
    icon.poly([(x - 1, y), (x, y - h + 4), (x + 1, y)], ramp("fff0a0"))
    for p in [(x, y - h - 2), (x - 2, y - h - 1)]:
        if p not in icon.colour:
            icon.put(p[0], p[1], (255, 200, 120), part=False)
            icon.no_outline.add(p)


def _legs(icon, xs, y0, y1, colour=DARK_WOOD, w=1):
    for x in xs:
        icon.rect((x, y0, x + w, y1), ramp(colour))


# ============================================================ workstations

@item("anvil")
def anvil():
    # A blacksmith's anvil: a horn to the left, a flat bright face, a waist,
    # a wide foot, on a stump.
    icon = Icon()
    icon.rect((8, 24, 24, 30), ramp(WOOD))
    icon.poly([(2, 9), (8, 8), (26, 8), (29, 10), (26, 14), (8, 14), (4, 12)], ramp(DARK_IRON))
    icon.line([(6, 9), (26, 9)], 1, ramp("c0c8d4"))
    icon.rect((12, 14, 21, 20), ramp("4a4e5a"))
    icon.poly([(8, 20), (25, 20), (27, 24), (6, 24)], ramp(DARK_IRON))
    icon.dots([(22, 11), (23, 11)], (30, 30, 36))
    return icon


@item("furnace")
def furnace():
    # A squat stone furnace, its arched mouth bright with fire, a chimney
    # smoking.
    icon = Icon()
    icon.rect((20, 1, 25, 9), ramp("7a7880"))
    icon.poly([(3, 9), (29, 9), (29, 29), (3, 29)], ramp(STONE))
    for y in (13, 18, 23):
        icon.line([(3, y), (29, y)], 1, [ramp(STONE)[3]] * 5)
    icon.poly([(9, 28), (9, 19), (12, 16), (20, 16), (23, 19), (23, 28)], ramp("2a1a14"))
    _flame(icon, 16, 27, 8)
    for p in ((22, 0), (24, 0)):
        icon.put(*p, (200, 200, 200), part=False)
        icon.no_outline.add(p)
    return icon


@item("crafting_table")
def crafting_table():
    # A sturdy workbench: a thick top with a saw, a hammer and a plane on
    # it, a shelf of planks below.
    icon = Icon()
    _legs(icon, (4, 26), 16, 29, DARK_WOOD, 2)
    icon.rect((4, 23, 28, 25), ramp(WOOD))
    icon.poly([(2, 13), (30, 13), (30, 17), (2, 17)], ramp(WOOD))
    icon.poly([(4, 10), (28, 10), (30, 13), (2, 13)], ramp(PALE_WOOD))
    icon.poly([(6, 7), (14, 7), (14, 11), (6, 11)], ramp(STEEL))
    icon.dots([(7, 10), (9, 10), (11, 10), (13, 10)], (90, 90, 100))
    icon.line([(18, 11), (24, 5)], 1, ramp(DARK_WOOD))
    icon.rect((22, 3, 26, 6), ramp(IRON))
    return icon


@item("storage_chest")
def storage_chest():
    # A wooden chest bound with iron, a domed lid and a brass lock.
    icon = Icon()
    icon.rect((3, 14, 29, 29), ramp(WOOD))
    icon.ellipse((3, 5, 29, 19), ramp(WOOD))
    icon.rect((3, 12, 29, 15), ramp(DARK_WOOD))
    for x in (6, 24):
        icon.rect((x, 6, x + 2, 29), ramp(IRON))
    icon.rect((14, 13, 18, 19), ramp(GOLD))
    icon.dots([(16, 16)], (40, 30, 20))
    return icon


@item("bookshelf")
def bookshelf():
    # A tall shelf of books in many colours, one leaning, a candle on top.
    icon = Icon()
    icon.rect((3, 3, 29, 30), ramp(DARK_WOOD))
    for y0 in (5, 17):
        icon.rect((5, y0, 27, y0 + 10), ramp("3a2618"))
        x = 6
        for i, col in enumerate(("b8404a", "4a6ab0", "5a9a4a", "d8a040", "8a4ab0", "c86a3a")):
            w = 2 + (i + y0) % 2
            h = 8 - (i % 3)
            icon.rect((x, y0 + 10 - h, x + w, y0 + 10), ramp(col))
            x += w + 1
    icon.rect((3, 15, 29, 16), ramp(WOOD))
    return icon


@item("cupboard")
def cupboard():
    # A painted cupboard with two doors, round knobs and plates on top.
    icon = Icon()
    icon.rect((4, 8, 28, 30), ramp("6a8aa8"))
    icon.rect((4, 6, 28, 8), ramp(WOOD))
    for x0 in (6, 17):
        icon.rect((x0, 11, x0 + 9, 28), ramp("5a7a98"))
        icon.rect((x0 + 2, 13, x0 + 7, 26), ramp("7a9ab8"))
    icon.dots([(15, 19), (17, 19)], _c(GOLD))
    for x in (8, 16, 24):
        icon.ellipse((x - 3, 1, x + 3, 7), ramp("f0ece4"))
    return icon


# ================================================================== homes

@item("bed")
def bed():
    # A wooden bed with a white pillow and a red quilt turned down.
    icon = Icon()
    icon.rect((2, 6, 6, 29), ramp(DARK_WOOD))
    icon.rect((26, 14, 30, 29), ramp(DARK_WOOD))
    icon.rect((4, 15, 28, 26), ramp(WOOD))
    icon.ellipse((5, 9, 14, 17), ramp("f4f0ea"))
    icon.poly([(12, 14), (28, 14), (28, 24), (12, 24)], ramp(CLOTH_RED))
    icon.line([(12, 14), (28, 14)], 1, ramp("f4f0ea"))
    for x in (16, 20, 24):
        icon.dots([(x, 18), (x, 21)], (140, 40, 50))
    return icon


@item("chair")
def chair():
    # A wooden chair with a slatted back and a red cushion.
    icon = Icon()
    icon.rect((8, 3, 10, 29), ramp(DARK_WOOD))
    icon.rect((22, 3, 24, 29), ramp(DARK_WOOD))
    for y in (5, 9):
        icon.rect((10, y, 22, y + 1), ramp(WOOD))
    icon.rect((6, 16, 26, 19), ramp(WOOD))
    icon.ellipse((7, 13, 25, 18), ramp(CLOTH_RED))
    _legs(icon, (6, 24), 19, 29, DARK_WOOD, 1)
    return icon


@item("bench")
def bench():
    # A long plank bench on two splayed legs.
    icon = Icon()
    icon.poly([(1, 13), (31, 13), (31, 17), (1, 17)], ramp(WOOD))
    icon.poly([(3, 10), (29, 10), (31, 13), (1, 13)], ramp(PALE_WOOD))
    for x in (5, 24):
        icon.poly([(x, 17), (x + 3, 17), (x + 4, 28), (x - 1, 28)], ramp(DARK_WOOD))
    icon.dots([(8, 11), (16, 12), (24, 11)], (120, 90, 50))
    return icon


@item("dining_table")
def dining_table():
    # A table laid with a white cloth, a candle and a bowl of fruit.
    icon = Icon()
    _legs(icon, (5, 25), 18, 29, DARK_WOOD, 2)
    icon.poly([(2, 12), (30, 12), (29, 20), (3, 20)], ramp("f0ece4"))
    icon.poly([(4, 9), (28, 9), (30, 12), (2, 12)], ramp("f8f6f0"))
    icon.rect((8, 4, 10, 10), ramp("f0e8d0"))
    icon.dots([(9, 2), (9, 3)], (255, 200, 90))
    icon.ellipse((15, 5, 26, 11), ramp(WOOD))
    for (x, y, col) in ((18, 6, "d8404a"), (22, 6, "e8c040"), (20, 4, "5aa040")):
        icon.ellipse((x - 2, y - 2, x + 2, y + 2), ramp(col))
    return icon


@item("rug")
def rug():
    # A woven red rug with a gold diamond border pattern and tassels.
    icon = Icon()
    icon.rect((3, 6, 29, 26), ramp("a83a3a"))
    icon.rect((6, 9, 26, 23), ramp("d8a040"))
    icon.rect((8, 11, 24, 21), ramp("8a2a3a"))
    icon.poly([(16, 12), (22, 16), (16, 20), (10, 16)], ramp("d8a040"))
    for x in range(4, 29, 3):
        icon.dots([(x, 4), (x, 28)], (240, 220, 180))
    return icon


@item("fireplace")
def fireplace():
    # A stone hearth with a wooden mantel and a log fire in it.
    icon = Icon()
    icon.rect((2, 6, 30, 30), ramp(STONE))
    icon.rect((1, 4, 31, 7), ramp(DARK_WOOD))
    icon.poly([(8, 30), (8, 16), (11, 12), (21, 12), (24, 16), (24, 30)], ramp("2a1a14"))
    icon.rect((10, 25, 22, 28), ramp(WOOD))
    _flame(icon, 16, 25, 9)
    icon.ellipse((3, 0, 7, 4), ramp("f0e8d0"))
    return icon


@item("candles")
def candles():
    # Three church candles of different heights on a brass dish, wax
    # dripping.
    icon = Icon()
    icon.ellipse((3, 22, 29, 30), ramp(GOLD))
    for (x, h) in ((9, 10), (16, 16), (23, 7)):
        icon.rect((x - 2, 25 - h, x + 2, 26), ramp("f4ecd8"))
        icon.dots([(x + 2, 27 - h), (x + 2, 28 - h)], (255, 248, 230))
        _flame(icon, x, 25 - h, 4)
    return icon


@item("torch")
def torch():
    # A wall torch: a wrapped wooden handle in an iron bracket, flaming.
    icon = Icon()
    icon.poly([(14, 11), (18, 11), (17, 30), (15, 30)], ramp(WOOD))
    icon.rect((12, 10, 20, 14), ramp("8a6a40"))
    icon.rect((10, 17, 22, 19), ramp(DARK_IRON))
    _flame(icon, 16, 11, 9)
    return icon


@item("lantern_post")
def lantern_post():
    # A black iron lamp post with a hooked arm and a glowing lantern.
    icon = Icon()
    icon.rect((7, 4, 9, 29), ramp(DARK_IRON))
    icon.rect((4, 28, 12, 30), ramp(DARK_IRON))
    icon.line([(8, 5), (20, 5)], 1, ramp(DARK_IRON))
    icon.rect((16, 8, 24, 18), ramp(DARK_IRON))
    icon.rect((17, 9, 23, 17), ramp("ffd060"))
    icon.poly([(15, 8), (20, 5), (25, 8)], ramp(DARK_IRON))
    icon.dots([(19, 12), (20, 12)], (255, 255, 220))
    return icon


@item("brazier")
def brazier():
    # An iron bowl on three legs, heaped with burning coals.
    icon = Icon()
    for (a, b) in (((9, 18), (5, 29)), ((23, 18), (27, 29)), ((16, 19), (16, 29))):
        icon.line([a, b], 2, ramp(DARK_IRON))
    icon.poly([(4, 13), (28, 13), (24, 20), (8, 20)], ramp(DARK_IRON))
    icon.ellipse((5, 10, 27, 16), ramp("8a3a1a"))
    _flame(icon, 11, 13, 6)
    _flame(icon, 20, 13, 8)
    return icon


@item("potted_plant")
def potted_plant():
    # A terracotta pot with a leafy fern spilling over.
    icon = Icon()
    icon.poly([(8, 17), (24, 17), (22, 29), (10, 29)], ramp("c8703a"))
    icon.rect((7, 16, 25, 19), ramp("d8804a"))
    for (tip) in ((4, 8), (10, 3), (17, 1), (24, 4), (29, 10), (2, 15), (30, 16)):
        icon.line([(16, 16), tip], 2, ramp("5aa040"))
    return icon


@item("wall_banner")
def wall_banner():
    # A hanging banner on a rod: blue with a gold heart, a swallowtail end.
    icon = Icon()
    icon.rect((3, 2, 29, 4), ramp(DARK_WOOD))
    icon.poly([(7, 4), (25, 4), (25, 29), (16, 23), (7, 29)], ramp(CLOTH_BLUE))
    icon.line([(7, 6), (25, 6)], 1, ramp(GOLD))
    icon.ellipse((11, 9, 17, 15), ramp(GOLD))
    icon.ellipse((15, 9, 21, 15), ramp(GOLD))
    icon.poly([(11, 13), (21, 13), (16, 19)], ramp(GOLD))
    return icon


@item("clan_banner")
def clan_banner():
    # A clan's standard: a tall pole with a spear tip, a red banner with a
    # gold trim and a pale crossed-swords mark, and an iron foot.
    icon = Icon()
    icon.rect((15, 1, 17, 30), ramp(DARK_WOOD))
    icon.poly([(14, 3), (16, 0), (18, 3)], ramp(STEEL))
    icon.rect((5, 4, 27, 6), ramp(DARK_WOOD))
    icon.poly([(7, 6), (25, 6), (25, 22), (16, 26), (7, 22)], ramp(CLOTH_RED))
    icon.line([(8, 7), (8, 22)], 1, ramp(GOLD))
    icon.line([(24, 7), (24, 22)], 1, ramp(GOLD))
    icon.line([(8, 22), (16, 25)], 1, ramp(GOLD))
    icon.line([(16, 25), (24, 22)], 1, ramp(GOLD))
    icon.line([(11, 10), (21, 19)], 1, ramp(WHITE))
    icon.line([(21, 10), (11, 19)], 1, ramp(WHITE))
    icon.rect((12, 28, 21, 30), ramp(DARK_IRON))
    return icon


@item("weapon_rack")
def weapon_rack():
    # A wooden rack holding a sword, a spear and an axe upright.
    icon = Icon()
    icon.rect((2, 8, 30, 10), ramp(DARK_WOOD))
    icon.rect((2, 24, 30, 26), ramp(DARK_WOOD))
    _legs(icon, (3, 27), 8, 30, WOOD, 2)
    icon.poly([(8, 2), (10, 2), (10, 22), (8, 22)], ramp(STEEL))
    icon.rect((6, 22, 12, 23), ramp(GOLD))
    icon.rect((15, 1, 16, 28), ramp(WOOD))
    icon.poly([(14, 4), (15.5, 0), (17, 4)], ramp(STEEL))
    icon.rect((22, 2, 23, 28), ramp(WOOD))
    icon.poly([(23, 4), (28, 2), (29, 9), (23, 8)], ramp(STEEL))
    return icon


@item("trophy_stand")
def trophy_stand():
    # A wooden plaque with a mounted horned skull.
    icon = Icon()
    icon.poly([(6, 6), (26, 6), (28, 16), (16, 30), (4, 16)], ramp(DARK_WOOD))
    icon.ellipse((10, 10, 22, 24), ramp(BONE))
    icon.poly([(10, 12), (2, 4), (4, 2), (12, 10)], ramp(BONE))
    icon.poly([(22, 12), (30, 4), (28, 2), (20, 10)], ramp(BONE))
    icon.dots([(13, 15), (14, 15), (18, 15), (19, 15)], (30, 20, 20))
    icon.dots([(15, 20), (17, 20)], (60, 40, 30))
    return icon


@item("stone_statue")
def stone_statue():
    # A small grey statue of a robed figure with folded hands on a plinth.
    icon = Icon()
    t = ramp(STONE)
    icon.rect((6, 25, 26, 30), ramp("7a7880"))
    icon.poly([(10, 25), (11, 12), (16, 9), (21, 12), (22, 25)], t)
    icon.ellipse((12, 2, 20, 11), t)
    icon.ellipse((13, 14, 19, 18), t)
    for y in (19, 22):
        icon.line([(12, y), (20, y)], 1, [t[3]] * 5)
    icon.dots([(15, 6), (17, 6)], t[4])
    return icon


@item("fountain")
def fountain():
    # A round stone fountain with water rising from a basin and splashing.
    icon = Icon()
    icon.ellipse((2, 18, 30, 30), ramp(STONE))
    icon.ellipse((4, 18, 28, 26), ramp("5a8ac8"))
    icon.rect((14, 8, 18, 22), ramp(STONE))
    icon.ellipse((10, 6, 22, 11), ramp(STONE))
    for (x, y) in ((16, 2), (13, 4), (19, 4), (11, 13), (21, 13), (9, 17), (23, 17)):
        icon.put(x, y, (170, 210, 255), part=False)
        icon.no_outline.add((x, y))
    icon.dots([(10, 21), (20, 22)], WHITE)
    return icon


# ================================================================== farm

@item("farm_plot")
def farm_plot():
    # A small tilled bed of dark soil in a wooden frame, sprouts in rows.
    icon = Icon()
    icon.poly([(3, 12), (29, 12), (31, 27), (1, 27)], ramp(WOOD))
    icon.poly([(5, 14), (27, 14), (29, 25), (3, 25)], ramp("5a3a24"))
    for y in (17, 22):
        icon.line([(5, y), (28, y)], 1, ramp("3a2418"))
        for x in (8, 14, 20, 26):
            icon.dots([(x, y - 1), (x - 1, y - 2), (x + 1, y - 2)], (110, 180, 70))
    return icon


@item("flower_bed")
def flower_bed():
    # A stone-edged bed bright with mixed flowers.
    icon = Icon()
    icon.poly([(2, 16), (30, 16), (30, 28), (2, 28)], ramp(STONE))
    icon.poly([(4, 15), (28, 15), (28, 24), (4, 24)], ramp("5a3a24"))
    for (x, y, col) in ((7, 13, "e04848"), (12, 11, "f0d050"), (17, 13, "c070f0"), (22, 11, "f0f0f0"), (26, 14, "f08a3a"), (9, 18, "f0d050"), (20, 18, "e04848")):
        icon.line([(x, y + 2), (x, y + 6)], 1, ramp("4a8a3a"))
        icon.ellipse((x - 2, y - 2, x + 2, y + 2), ramp(col))
    return icon


@item("stone_planter")
def stone_planter():
    # A square stone planter box with a small shrub in it.
    icon = Icon()
    icon.poly([(4, 16), (28, 16), (26, 30), (6, 30)], ramp(STONE))
    icon.rect((3, 14, 29, 17), ramp("b0aeb8"))
    icon.ellipse((6, 2, 26, 18), ramp("4a8a3a"))
    icon.scatter(set(p for p in icon.colour if p[1] < 15), _c("6aaa4a"), 0.25, 3)
    return icon


@item("hay_bale")
def hay_bale():
    # A square bale of yellow hay tied with two cords.
    icon = Icon()
    icon.poly([(3, 12), (25, 12), (25, 29), (3, 29)], ramp("e0c060"))
    icon.poly([(3, 12), (9, 6), (30, 6), (25, 12)], ramp("f0d880"))
    icon.poly([(25, 12), (30, 6), (30, 23), (25, 29)], ramp("c8a040"))
    for x in (9, 19):
        icon.line([(x, 12), (x, 29)], 1, ramp("8a6a40"))
        icon.line([(x, 12), (x + 5, 6)], 1, ramp("8a6a40"))
    icon.scatter(set(icon.colour), _c("c8a040"), 0.12, 4)
    return icon


@item("scarecrow")
def scarecrow():
    # A scarecrow: a sack head with a stitched face, a straw hat, a patched
    # coat on a cross of poles, straw at the cuffs.
    icon = Icon()
    icon.rect((15, 10, 17, 30), ramp(WOOD))
    icon.rect((3, 13, 29, 15), ramp(WOOD))
    icon.poly([(9, 12), (23, 12), (22, 24), (10, 24)], ramp("6a7a4a"))
    icon.rect((12, 16, 15, 19), ramp("a85a3a"))
    icon.ellipse((11, 3, 21, 13), ramp("d8c090"))
    icon.poly([(7, 5), (25, 5), (21, 1), (11, 1)], ramp("e0c060"))
    icon.dots([(14, 8), (18, 8), (15, 11), (16, 10), (17, 11)], (40, 30, 20))
    for x in (2, 29):
        icon.dots([(x, 12), (x, 16), (x - (1 if x < 16 else -1), 14)], (230, 200, 110))
    return icon


@item("fence")
def fence():
    # A run of wooden fence: three pointed posts and two rails.
    icon = Icon()
    for y in (12, 21):
        icon.rect((1, y, 31, y + 2), ramp(WOOD))
    for x in (3, 14, 25):
        icon.poly([(x, 29), (x, 7), (x + 2, 4), (x + 4, 7), (x + 4, 29)], ramp(PALE_WOOD))
    return icon


# =============================================================== defences

@item("spike_trap")
def spike_trap():
    # A square iron plate with sharp spikes standing up from it.
    icon = Icon()
    icon.poly([(2, 20), (16, 14), (30, 20), (16, 27)], ramp(DARK_IRON))
    for (x, y) in ((9, 19), (16, 16), (23, 19), (16, 22), (12, 22), (20, 22)):
        icon.poly([(x - 2, y + 1), (x, y - 9), (x + 2, y + 1)], ramp(STEEL))
    return icon


@item("ballista")
def ballista():
    # A wooden ballista: a great bow on a stand, a bolt drawn back.
    icon = Icon()
    for (a, b) in (((10, 18), (5, 29)), ((22, 18), (27, 29))):
        icon.line([a, b], 2, ramp(DARK_WOOD))
    icon.rect((6, 15, 26, 18), ramp(WOOD))
    icon.line([(2, 7), (9, 11), (16, 12), (23, 11), (30, 7)], 2, ramp(DARK_WOOD))
    icon.line([(2, 7), (16, 16), (30, 7)], 1, ramp("e8e0d0"))
    icon.line([(16, 4), (16, 17)], 1, ramp(PALE_WOOD))
    icon.poly([(14, 5), (16, 0), (18, 5)], ramp(STEEL))
    return icon


# ============================================================ kits & rootlings

@item("house_kit")
def house_kit():
    # A bundle of planks and a roll of thatch tied together, with a hammer
    # tucked in: everything needed to raise a small house.
    icon = Icon()
    for k in range(3):
        icon.poly([(2, 20 - k * 4), (26, 10 - k * 4), (28, 13 - k * 4), (4, 23 - k * 4)], ramp(PALE_WOOD if k % 2 else WOOD))
    icon.ellipse((14, 16, 30, 30), ramp("e0c060"))
    icon.ring((17, 19, 27, 27), 1, [_c("b89040")] * 5)
    icon.line([(4, 28), (12, 20)], 2, ramp(DARK_WOOD))
    icon.rect((10, 17, 15, 21), ramp(IRON))
    return icon


@item("farmhouse_kit")
def farmhouse_kit():
    # A little model of a farmhouse with a red barn roof, on a board.
    icon = Icon()
    icon.rect((2, 26, 30, 29), ramp(WOOD))
    icon.rect((5, 15, 27, 26), ramp("e8dcc0"))
    icon.poly([(3, 16), (16, 5), (29, 16)], ramp(CLOTH_RED))
    icon.rect((13, 19, 19, 26), ramp(DARK_WOOD))
    icon.rect((7, 18, 10, 21), ramp("8ab8e0"))
    icon.rect((22, 18, 25, 21), ramp("8ab8e0"))
    return icon


@item("root_hollow")
def root_hollow():
    # A hollow stump grown into a doorway, roots spreading, a warm light
    # inside where rootlings rest.
    icon = Icon()
    t = ramp("6a4a30")
    icon.poly([(4, 28), (6, 10), (11, 5), (21, 5), (26, 10), (28, 28)], t)
    for (a, b) in (((5, 27), (0, 30)), ((27, 27), (31, 30)), ((12, 28), (10, 31))):
        icon.line([a, b], 2, t)
    icon.ellipse((10, 13, 22, 30), ramp("2a1a10"))
    icon.ellipse((13, 20, 19, 27), ramp("f0b040"))
    icon.ellipse((9, 3, 23, 8), ramp("b89060"))
    icon.dots([(8, 14), (24, 18)], _c("6a9a3a"))
    return icon


@item("rootling_woodcutter")
def rootling_woodcutter():
    # A little root creature with leaf hair and glowing eyes, carrying a
    # tiny axe over its shoulder.
    icon = Icon()
    t = ramp("8a6a40")
    icon.ellipse((8, 10, 22, 26), t)
    for (a, b) in (((11, 25), (9, 30)), ((19, 25), (21, 30))):
        icon.line([a, b], 2, t)
    for tip in ((10, 2), (15, 1), (20, 3)):
        icon.line([(15, 10), tip], 2, ramp("5aa040"))
    icon.dots([(12, 16), (17, 16)], (200, 255, 140))
    icon.line([(20, 20), (27, 9)], 1, ramp(WOOD))
    icon.poly([(24, 9), (29, 7), (30, 12), (26, 12)], ramp(STEEL))
    return icon


@item("rootling_delver")
def rootling_delver():
    # A rootling with a miner's lamp of glowing fungus on its head and a
    # little pick in its hands.
    icon = Icon()
    t = ramp("7a5a3a")
    icon.ellipse((8, 11, 22, 27), t)
    for (a, b) in (((11, 26), (9, 30)), ((19, 26), (21, 30))):
        icon.line([a, b], 2, t)
    icon.ellipse((10, 5, 20, 12), ramp("6a6a74"))
    icon.ellipse((13, 3, 17, 7), ramp("8affd0"))
    icon.dots([(12, 17), (17, 17)], (200, 255, 140))
    icon.line([(20, 22), (27, 14)], 1, ramp(WOOD))
    icon.line([(23, 12), (29, 17)], 2, ramp(IRON))
    return icon


@item("rootling_tender")
def rootling_tender():
    # A rootling with a flowering crown, holding a tiny watering can.
    icon = Icon()
    t = ramp("9a7a4a")
    icon.ellipse((7, 11, 21, 27), t)
    for (a, b) in (((10, 26), (8, 30)), ((18, 26), (20, 30))):
        icon.line([a, b], 2, t)
    for (x, y, col) in ((9, 8, "f0a0c0"), (14, 5, "f0f0f0"), (19, 8, "f0d050")):
        icon.line([(14, 11), (x, y + 2)], 1, ramp("5aa040"))
        icon.ellipse((x - 2, y - 2, x + 2, y + 2), ramp(col))
    icon.dots([(11, 17), (16, 17)], (200, 255, 140))
    icon.rect((21, 18, 28, 24), ramp("5a8ac8"))
    icon.line([(28, 19), (31, 16)], 1, ramp("5a8ac8"))
    return icon


@item("waygate")
def waygate():
    # A carved rune pillar of your own making: dark stone, a glowing blue
    # rune on its face, a cap stone, light at its foot.
    icon = Icon()
    t = ramp("6a6a7a")
    icon.rect((4, 26, 28, 30), ramp("5a5a68"))
    icon.poly([(9, 26), (10, 6), (22, 6), (23, 26)], t)
    icon.poly([(7, 6), (16, 1), (25, 6)], t)
    rune = [(16, 9), (16, 22), (12, 13), (20, 13), (12, 19), (20, 19)]
    icon.line([rune[0], rune[1]], 1, ramp("8ad0ff"))
    icon.line([rune[2], (16, 17), rune[3]], 1, ramp("8ad0ff"))
    icon.line([rune[4], (16, 22)], 1, ramp("8ad0ff"))
    icon.line([rune[5], (16, 22)], 1, ramp("8ad0ff"))
    for p in ((3, 25), (29, 25), (16, 31)):
        icon.put(*p, (160, 220, 255), part=False)
        icon.no_outline.add(p)
    return icon


@item("barrel")
def barrel():
    # An oak barrel: bulging staves, two iron hoops, a dark round lid with
    # a bung.
    icon = Icon()
    t = ramp(WOOD)
    icon.ellipse((5, 5, 27, 30), t)
    icon.rect((6, 8, 26, 27), t)
    for x in (10, 16, 22):
        icon.line([(x, 8), (x, 28)], 1, [t[3]] * 5)
    for y in (11, 23):
        icon.rect((5, y, 27, y + 1), ramp(DARK_IRON))
    icon.ellipse((7, 3, 25, 10), ramp(DARK_WOOD))
    icon.ellipse((14, 5, 18, 8), ramp("3a2418"))
    return icon


@item("crate")
def crate():
    # A wooden crate of rough planks with a diagonal brace and nail heads.
    icon = Icon()
    icon.poly([(3, 10), (24, 10), (24, 30), (3, 30)], ramp(PALE_WOOD))
    icon.poly([(3, 10), (9, 4), (30, 4), (24, 10)], ramp("e8dcb8"))
    icon.poly([(24, 10), (30, 4), (30, 24), (24, 30)], ramp("b8a070"))
    for y in (16, 23):
        icon.line([(3, y), (24, y)], 1, ramp("8a7048"))
    icon.line([(4, 29), (23, 11)], 2, ramp(WOOD))
    for (x, y) in ((5, 12), (22, 12), (5, 28), (22, 28)):
        icon.dots([(x, y)], (70, 60, 60))
    return icon
