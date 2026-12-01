"""Relics, runes, the nine pieces of the Ninefold Blade and the artifacts,
each drawn on its own."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import (STEEL, IRON, DARK_IRON, GOLD, SILVER, BONE, HEART, HEART_DARK, VOID, FROST, EMBER, LEATHER, DARK_LEATHER,
                     WOOD, DARK_WOOD, WHITE)


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _glow(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, _c(colour), part=False)
            icon.no_outline.add((x, y))


def _path(icon, pts, colour, bold=False):
    colour = _c(colour)
    for a, b in zip(pts, pts[1:]):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        line = [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]
        icon.dots(line, colour)
        if bold:
            # Carved signs are cut two pixels wide so they still read at 16.
            icon.dots([(x + 1, y) for (x, y) in line] + [(x, y + 1) for (x, y) in line], colour)


# ================================================================ relics

@item("relic")
def relic():
    # An unknown relic: a small reliquary box of old gold with a glass
    # window showing a glowing splinter inside.
    icon = Icon()
    g = ramp(GOLD)
    icon.poly([(6, 12), (16, 4), (26, 12)], g)
    icon.rect((6, 12, 26, 28), g)
    icon.rect((10, 15, 22, 25), ramp("2a2030"))
    icon.line([(16, 17), (16, 23)], 1, ramp("ffe0a0"))
    for (x, y) in ((6, 28), (26, 28)):
        icon.ellipse((x - 2, y - 2, x + 2, y + 2), g)
    _glow(icon, [(16, 1), (3, 10), (29, 10)], "ffe0a0")
    return icon


@item("relic_hearthstone")
def relic_hearthstone():
    # A shard of a hearthstone: a warm orange-brown stone, a soot-black
    # face, a glowing ember line through it as if still in a fire.
    icon = Icon()
    icon.poly([(5, 22), (9, 8), (19, 4), (27, 11), (25, 24), (14, 28)], ramp("a86a3a"))
    icon.poly([(9, 8), (19, 4), (17, 12), (11, 14)], ramp("4a3a30"))
    _path(icon, [(8, 20), (13, 17), (17, 19), (22, 15), (25, 16)], "ffb040")
    icon.dots([(13, 17), (17, 19)], (255, 240, 180))
    return icon


@item("relic_tidewalker")
def relic_tidewalker():
    # The Tidewalker's scale: a great teal fish scale with a pearl set at
    # its base and wave lines across it.
    icon = Icon()
    icon.poly([(16, 3), (27, 11), (25, 24), (16, 29), (7, 24), (5, 11)], ramp("3aa8a8"))
    for y in (11, 16, 21):
        _path(icon, [(7, y + 1), (11, y - 1), (16, y + 1), (21, y - 1), (25, y + 1)], "8ae8e0")
    icon.ellipse((13, 23, 19, 29), ramp("f0ecf4"))
    icon.dots([(14, 24)], WHITE)
    return icon


@item("relic_ember_heart")
def relic_ember_heart():
    # A heart of cooling magma, black crust cracked over orange fire,
    # little flames licking off its top.
    icon = Icon()
    icon.ellipse((4, 6, 17, 19), ramp("3a2a2a"))
    icon.ellipse((15, 6, 28, 19), ramp("3a2a2a"))
    icon.poly([(4, 13), (28, 13), (16, 29)], ramp("3a2a2a"))
    _path(icon, [(9, 10), (13, 14), (11, 19), (16, 22)], "ff8a2a")
    _path(icon, [(22, 9), (19, 14), (21, 18), (16, 22)], "ff8a2a")
    icon.dots([(16, 22), (15, 21)], (255, 230, 160))
    _glow(icon, [(10, 4), (11, 3), (22, 4), (21, 3), (16, 7)], "ffb040")
    return icon


@item("relic_frostbound_eye")
def relic_frostbound_eye():
    # An eye sealed in a ball of ice, pale blue iris, frost round it.
    icon = Icon()
    icon.ellipse((4, 4, 28, 28), ramp("bfe8ff"))
    icon.ellipse((9, 10, 23, 22), ramp("f4f8fc"))
    icon.ellipse((12, 12, 20, 20), ramp("4a8ac8"))
    icon.ellipse((14, 14, 18, 18), ramp("101828"))
    icon.dots([(15, 14), (8, 8), (9, 7)], WHITE)
    for (x, y) in ((3, 16), (29, 16), (16, 3), (16, 29)):
        icon.dots([(x, y)], (230, 248, 255))
    return icon


@item("relic_bloodvine")
def relic_bloodvine():
    # A locket wound round with a thorny red vine, a drop of blood at its
    # clasp.
    icon = Icon()
    icon.line([(10, 1), (16, 6), (22, 1)], 1, ramp(GOLD))
    icon.ellipse((6, 6, 26, 28), ramp(GOLD))
    icon.ellipse((9, 9, 23, 25), ramp(HEART_DARK))
    for a in range(0, 360, 30):
        x = round(16 + math.cos(math.radians(a)) * 9)
        y = round(17 + math.sin(math.radians(a)) * 10)
        icon.dots([(x, y)], (180, 30, 50))
        if a % 60 == 0:
            icon.dots([(x + (1 if x > 16 else -1), y)], (240, 220, 200))
    icon.ellipse((14, 15, 18, 20), ramp(HEART))
    return icon


@item("relic_gale_feather")
def relic_gale_feather():
    # A pale feather caught in its own little whirl of wind.
    icon = Icon()
    icon.poly([(25, 4), (28, 7), (16, 20), (9, 24), (13, 15)], ramp("e8f0f8"))
    icon.line([(6, 27), (27, 5)], 1, ramp("a8b8c8"))
    for r in (11, 13):
        for a in range(200, 330, 15):
            x = round(16 + math.cos(math.radians(a)) * r)
            y = round(18 + math.sin(math.radians(a)) * r * 0.6)
            _glow(icon, [(x, y)], "c8e8ff")
    return icon


@item("relic_ironroot")
def relic_ironroot():
    # A seed with an iron shell, a green shoot cracking out of its top and
    # root threads of iron below.
    icon = Icon()
    icon.ellipse((8, 9, 24, 25), ramp(IRON))
    _path(icon, [(12, 12), (15, 14), (14, 17)], DARK_IRON)
    icon.line([(16, 10), (16, 3)], 2, ramp("5aa040"))
    icon.poly([(16, 4), (23, 1), (20, 6)], ramp("5aa040"))
    for (a, b) in (((12, 24), (8, 30)), ((16, 25), (16, 31)), ((20, 24), (24, 30))):
        icon.line([a, b], 1, ramp(IRON))
    icon.dots([(11, 12), (12, 11)], (230, 236, 244))
    return icon


@item("relic_void_lens")
def relic_void_lens():
    # A round lens in a black rim through which the void shows: violet,
    # starred, a slow spiral.
    icon = Icon()
    icon.ellipse((3, 3, 29, 29), ramp("2a2a34"))
    icon.ellipse((6, 6, 26, 26), ramp("3a2068"))
    for a in range(0, 540, 25):
        r = 2 + a / 70
        _path(icon, [(round(16 + math.cos(math.radians(a)) * r), round(16 + math.sin(math.radians(a)) * r))] * 2, VOID)
    icon.dots([(10, 11), (20, 9), (21, 20), (12, 21)], WHITE)
    icon.dots([(8, 8), (9, 7)], (200, 200, 220))
    return icon


@item("relic_gilded_idol")
def relic_gilded_idol():
    # A little gold idol of a seated, many-armed figure with ruby eyes.
    icon = Icon()
    g = ramp(GOLD)
    icon.rect((8, 24, 24, 29), ramp("a87a30"))
    icon.poly([(9, 24), (11, 13), (21, 13), (23, 24)], g)
    icon.ellipse((11, 3, 21, 13), g)
    for s in (-1, 1):
        icon.line([(16 + s * 5, 15), (16 + s * 12, 10)], 2, g)
        icon.line([(16 + s * 5, 18), (16 + s * 12, 20)], 2, g)
    icon.dots([(14, 8), (18, 8)], (220, 40, 50))
    icon.sparkle(25, 3)
    return icon


@item("relic_stormheart")
def relic_stormheart():
    # A copper coil wound round a glass core where a bolt of lightning is
    # trapped.
    icon = Icon()
    icon.ellipse((9, 6, 23, 26), ramp("c8e0f8"))
    _path(icon, [(17, 8), (14, 14), (18, 16), (14, 24)], "fff4a0")
    for y in range(8, 26, 3):
        icon.line([(7, y), (25, y + 1)], 1, ramp("d07a4a"))
    icon.rect((10, 2, 22, 6), ramp(DARK_IRON))
    icon.rect((10, 26, 22, 30), ramp(DARK_IRON))
    _glow(icon, [(4, 12), (28, 18), (5, 22)], "fff4a0")
    return icon


@item("relic_moonlit_bell")
def relic_moonlit_bell():
    # A small silver bell with a crescent moon on its face, pale light
    # ringing out from it.
    icon = Icon()
    s = ramp(SILVER)
    icon.ring((13, 1, 19, 7), 1, s)
    icon.poly([(16, 5), (22, 9), (24, 22), (27, 25), (5, 25), (8, 22), (10, 9)], s)
    icon.ellipse((14, 25, 18, 29), ramp(DARK_IRON))
    icon.ellipse((12, 12, 20, 20), ramp("e8ecff"))
    icon.ellipse((14, 11, 21, 18), s, flat=True)
    for (x, y) in ((2, 16), (30, 16), (3, 10), (29, 10)):
        _glow(icon, [(x, y)], "d8e0ff")
    return icon


@item("relic_grave_lantern")
def relic_grave_lantern():
    # A small rusted lantern with a green ghost-flame inside.
    icon = Icon()
    icon.ring((12, 0, 20, 6), 1, ramp("6a5a4a"))
    icon.poly([(9, 7), (23, 7), (25, 10), (7, 10)], ramp("6a5a4a"))
    icon.rect((9, 10, 23, 26), ramp("2a3a30"))
    for x in (9, 16, 23):
        icon.rect((x - 1 if x == 23 else x, 10, x if x == 23 else x + 1, 26), ramp("6a5a4a"))
    icon.poly([(12, 23), (13, 16), (15, 13), (16, 16), (18, 14), (20, 23)], ramp("8affb0"))
    icon.rect((7, 26, 25, 29), ramp("6a5a4a"))
    return icon


# ================================================================== runes

def _stone(icon, colour="6a6a78"):
    return icon.poly([(7, 4), (24, 3), (28, 14), (25, 28), (8, 29), (4, 17)], ramp(colour))


@item("rune_ember")
def rune_ember():
    # A rune stone carved with a flame sign, glowing orange.
    icon = Icon()
    _stone(icon)
    _path(icon, [(16, 7), (11, 16), (13, 23), (19, 23), (21, 16), (16, 7)], "ff8a3a", True)
    _path(icon, [(16, 13), (14, 19), (16, 21), (18, 19), (16, 13)], "ffd060", True)
    return icon


@item("rune_rime")
def rune_rime():
    # A rune stone with a six-pointed frost sign, glowing ice blue.
    icon = Icon()
    _stone(icon)
    for a in range(0, 180, 60):
        dx, dy = math.cos(math.radians(a)) * 8, math.sin(math.radians(a)) * 8
        _path(icon, [(round(16 - dx), round(16 - dy)), (round(16 + dx), round(16 + dy))], "9ad8f0", True)
    icon.dots([(16, 16)], WHITE)
    return icon


@item("rune_venom")
def rune_venom():
    # A rune stone carved with a fang dripping, glowing poison green.
    icon = Icon()
    _stone(icon)
    _path(icon, [(10, 8), (14, 20), (16, 9), (18, 20), (22, 8)], "8ad050", True)
    icon.dots([(14, 23), (14, 24), (18, 23)], (170, 240, 110))
    return icon


@item("rune_gloom")
def rune_gloom():
    # A dark rune stone with a closed eye sign, glowing faint violet.
    icon = Icon()
    _stone(icon, "4a4458")
    _path(icon, [(8, 15), (12, 19), (16, 20), (20, 19), (24, 15)], "a070e0", True)
    for x in (10, 14, 18, 22):
        _path(icon, [(x, 19), (x - 1, 23)], "a070e0", True)
    return icon


@item("rune_dawn")
def rune_dawn():
    # A pale rune stone with a rising sun sign, glowing gold.
    icon = Icon()
    _stone(icon, "b8b0a0")
    _path(icon, [(8, 20), (24, 20)], "f0b030", True)
    _path(icon, [(11, 20), (12, 16), (16, 14), (20, 16), (21, 20)], "f0b030", True)
    for (a, b) in (((16, 12), (16, 7)), ((10, 14), (7, 11)), ((22, 14), (25, 11))):
        _path(icon, [a, b], "ffd860", True)
    return icon


@item("rune_gale")
def rune_gale():
    # A rune stone carved with three swirling wind lines, glowing pale
    # green.
    icon = Icon()
    _stone(icon)
    for y in (10, 16, 22):
        _path(icon, [(8, y), (14, y - 2), (20, y), (23, y - 2), (22, y - 4)], "b8f0c8", True)
    return icon


@item("rune_stone")
def rune_stone():
    # A heavy rune stone with a square mountain sign, glowing earthy amber.
    icon = Icon()
    _stone(icon, "7a7068")
    _path(icon, [(8, 22), (13, 11), (16, 16), (19, 9), (24, 22), (8, 22)], "d8a050", True)
    return icon


@item("rune_blood")
def rune_blood():
    # A dark red rune stone with a heart-and-drop sign, glowing crimson.
    icon = Icon()
    _stone(icon, "5a3a40")
    _path(icon, [(16, 22), (9, 14), (11, 9), (16, 12), (21, 9), (23, 14), (16, 22)], "ff5a6a", True)
    icon.dots([(16, 25), (16, 26)], (255, 90, 106))
    return icon


# ============================================================ blade pieces

@item("pommel_hollow")
def pommel_hollow():
    # A pommel carved from bone, hollow, a small skull worked into its end.
    icon = Icon()
    b = ramp(BONE)
    icon.rect((13, 2, 19, 12), ramp(DARK_IRON))
    icon.ellipse((7, 10, 25, 29), b)
    icon.dots([(12, 18), (13, 18), (19, 18), (20, 18)], (40, 30, 30))
    icon.dots([(16, 22)], (60, 40, 30))
    for x in (13, 15, 17, 19):
        icon.dots([(x, 25)], (120, 100, 80))
    return icon


@item("guard_cinder")
def guard_cinder():
    # A crossguard forged in fire: black iron with glowing seams, its ends
    # flaring like flames.
    icon = Icon()
    t = ramp("3a2a2a")
    icon.poly([(2, 14), (8, 11), (24, 11), (30, 14), (28, 19), (24, 17), (8, 17), (4, 19)], t)
    icon.rect((13, 17, 19, 28), t)
    _path(icon, [(4, 15), (28, 15)], "ff8a2a")
    for (x, y) in ((2, 11), (4, 9), (30, 11), (28, 9)):
        _glow(icon, [(x, y)], "ffb040")
    icon.ellipse((14, 12, 18, 16), ramp(EMBER))
    return icon


@item("edge_frost")
def edge_frost():
    # A length of blade edge, ice-clear blue, frost growing along it.
    icon = Icon()
    icon.poly([(4, 28), (24, 4), (28, 2), (26, 6), (8, 28)], ramp(FROST))
    _path(icon, [(6, 27), (25, 4)], "f0faff")
    for (x, y) in ((10, 20), (15, 14), (20, 8)):
        icon.dots([(x - 2, y), (x - 3, y - 1), (x - 2, y - 2)], (230, 248, 255))
    return icon


@item("grip_pale")
def grip_pale():
    # A sword grip wrapped in pale white leather, cold to the touch, a thin
    # silver wire spiralling round it.
    icon = Icon()
    icon.rect((11, 3, 21, 29), ramp("e8e4ec"))
    for y in range(4, 29, 3):
        icon.line([(11, y), (21, y + 2)], 1, ramp(SILVER))
    icon.rect((9, 1, 23, 4), ramp(SILVER))
    icon.rect((9, 28, 23, 31), ramp(SILVER))
    return icon


@item("wrap_briar")
def wrap_briar():
    # A coil of grip-wrapping made of briar: green-brown vine with thorns
    # and a single red bloom.
    icon = Icon()
    t = ramp("5a6a3a")
    icon.ring((4, 6, 28, 28), 4, t)
    for a in range(0, 360, 36):
        x = round(16 + math.cos(math.radians(a)) * 13)
        y = round(17 + math.sin(math.radians(a)) * 12)
        icon.put(x, y, (220, 210, 190), part=False)
    icon.ellipse((22, 3, 29, 10), ramp("c83040"))
    icon.dots([(25, 6)], (255, 220, 120))
    return icon


@item("fuller_dune")
def fuller_dune():
    # A sun-baked fuller: a strip of blade steel gone gold with heat, sand
    # ripples etched along it.
    icon = Icon()
    icon.poly([(3, 26), (24, 5), (29, 6), (27, 10), (6, 29)], ramp("e0b860"))
    for k in range(4, 24, 3):
        icon.dots([(3 + k, 26 - k), (4 + k, 26 - k)], (180, 130, 60))
    icon.sparkle(26, 3, (255, 240, 180))
    return icon


@item("core_molten")
def core_molten():
    # A molten core in an iron cage: a white-hot ball, the bars glowing red.
    icon = Icon()
    icon.ellipse((7, 7, 25, 25), ramp("ff7a2a"))
    icon.ellipse((11, 11, 21, 21), ramp("ffe080"))
    for x in (10, 16, 22):
        icon.line([(x, 5), (x, 27)], 1, ramp("8a3020"))
    icon.line([(6, 16), (26, 16)], 1, ramp("8a3020"))
    icon.dots([(14, 13)], WHITE)
    _glow(icon, [(16, 2), (3, 16), (29, 16), (16, 30)], "ffb040")
    return icon


@item("gem_eye")
def gem_eye():
    # The Unblinking Gem: a gold-set gem shaped like an eye, its pupil a
    # slit, always open.
    icon = Icon()
    icon.poly([(2, 16), (9, 8), (16, 6), (23, 8), (30, 16), (23, 24), (16, 26), (9, 24)], ramp(GOLD))
    icon.poly([(5, 16), (11, 10), (16, 9), (21, 10), (27, 16), (21, 22), (16, 23), (11, 22)], ramp("4ad070"))
    icon.ellipse((12, 11, 20, 21), ramp("e0f040"))
    icon.rect((15, 11, 16, 21), ramp("101010"))
    icon.dots([(13, 12)], WHITE)
    return icon


@item("heart_blade")
def heart_blade():
    # The Heart of the Blade: the blade's centre, a broad pale steel piece
    # with a beating red heart set in it.
    icon = Icon()
    icon.poly([(16, 2), (23, 10), (21, 30), (11, 30), (9, 10)], ramp("f0ecff"))
    _path(icon, [(16, 4), (16, 28)], "b8b4c8")
    icon.ellipse((10, 11, 17, 18), ramp(HEART))
    icon.ellipse((15, 11, 22, 18), ramp(HEART))
    icon.poly([(10, 15), (22, 15), (16, 23)], ramp(HEART))
    icon.dots([(12, 13)], (255, 200, 210))
    _glow(icon, [(6, 14), (26, 14)], "ff8a9a")
    return icon


# ============================================================== artifacts

@item("gravecaller")
def gravecaller():
    # Gravecaller: a crooked black wand topped with a small skull whose eyes
    # burn spirit green, wisps curling off it.
    icon = Icon()
    icon.line([(5, 29), (19, 14)], 2, ramp("2a2430"))
    icon.ellipse((16, 4, 28, 15), ramp(BONE))
    icon.rect((19, 13, 25, 17), ramp(BONE))
    icon.dots([(19, 9), (20, 9), (24, 9), (25, 9)], (138, 255, 176))
    icon.dots([(22, 12)], (60, 50, 40))
    _glow(icon, [(14, 4), (12, 2), (30, 6), (29, 3)], "8affb0")
    return icon


@item("matron_lantern")
def matron_lantern():
    # The Matron's lantern: a tall brass lantern with a warm, too-bright
    # light and a ribbon tied to its handle.
    icon = Icon()
    g = ramp(GOLD)
    icon.ring((11, 0, 21, 8), 1, g)
    icon.poly([(8, 7), (24, 7), (26, 11), (6, 11)], g)
    icon.rect((9, 11, 23, 26), ramp("fff0c0"))
    for x in (9, 16, 22):
        icon.rect((x, 11, x + 1, 26), g)
    icon.rect((6, 26, 26, 29), g)
    icon.poly([(21, 3), (28, 2), (27, 7)], ramp("e8a0b0"))
    _glow(icon, [(3, 16), (29, 16), (4, 22), (28, 22)], "fff0c0")
    return icon


@item("benefactor_pen")
def benefactor_pen():
    # The Benefactor's pen: a black quill pen with a silver nib, a drop of
    # dark ink hanging from it.
    icon = Icon()
    icon.poly([(26, 2), (29, 5), (14, 20), (8, 22), (12, 14)], ramp("3a3644"))
    icon.line([(6, 26), (27, 4)], 1, ramp("6a6478"))
    icon.poly([(3, 29), (6, 24), (9, 26)], ramp(SILVER))
    icon.ellipse((2, 29, 5, 32), ramp("1a1424"))
    return icon
