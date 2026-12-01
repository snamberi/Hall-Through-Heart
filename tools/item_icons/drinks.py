"""Potions, tonics, salves and drinks, each in its own vessel, each drawn on
its own. Glass is pale with a bright edge; what is inside shows through."""
from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import WOOD, DARK_WOOD, GOLD, SILVER, LEATHER, WHITE

GLASS = "d8eef4"


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _shine(icon, pts):
    icon.dots(pts, WHITE)


def _float(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, _c(colour), part=False)
            icon.no_outline.add((x, y))


# ================================================================ potions

@item("health_potion")
def health_potion():
    # A round flask of red potion, a cork, a heart on a paper label.
    icon = Icon()
    icon.rect((13, 2, 19, 6), ramp(WOOD))
    icon.rect((14, 6, 18, 10), ramp(GLASS))
    icon.ellipse((5, 9, 27, 30), ramp(GLASS))
    icon.ellipse((7, 14, 25, 28), ramp("d8303e"))
    icon.rect((11, 18, 21, 24), ramp("f0e6d0"))
    icon.dots([(14, 20), (15, 20), (17, 20), (18, 20), (14, 21), (15, 21), (16, 21), (17, 21), (18, 21), (15, 22), (16, 22), (17, 22), (16, 23)], (200, 40, 50))
    _shine(icon, [(9, 12), (8, 14), (8, 15)])
    return icon


@item("mana_potion")
def mana_potion():
    # A tall blue potion in a narrow bottle, a star of light inside, a
    # wax-sealed stopper.
    icon = Icon()
    icon.rect((13, 1, 19, 4), ramp("4a5aa0"))
    icon.rect((14, 4, 18, 9), ramp(GLASS))
    icon.poly([(14, 9), (18, 9), (24, 15), (24, 29), (8, 29), (8, 15)], ramp(GLASS))
    icon.poly([(9, 16), (23, 16), (23, 28), (9, 28)], ramp("3a6ae0"))
    icon.sparkle(16, 21, (200, 230, 255))
    _shine(icon, [(10, 12), (9, 14), (9, 15)])
    return icon


@item("stamina_tonic")
def stamina_tonic():
    # A squat green tonic jar with a leaf bound to its neck by twine.
    icon = Icon()
    icon.rect((12, 4, 20, 8), ramp(WOOD))
    icon.poly([(10, 8), (22, 8), (26, 14), (26, 28), (6, 28), (6, 14)], ramp(GLASS))
    icon.rect((7, 15, 25, 27), ramp("50b850"))
    icon.poly([(20, 8), (28, 4), (25, 10)], ramp("5aa040"))
    icon.line([(10, 9), (22, 9)], 1, ramp("c8a870"))
    _shine(icon, [(8, 15), (8, 16), (8, 17)])
    return icon


@item("might_elixir")
def might_elixir():
    # A heavy orange elixir in a faceted bottle with an iron cap shaped
    # like a fist.
    icon = Icon()
    icon.rect((12, 2, 20, 7), ramp("6a6a74"))
    icon.dots([(13, 4), (15, 4), (17, 4), (19, 4)], (60, 60, 70))
    icon.poly([(11, 7), (21, 7), (26, 13), (26, 25), (21, 30), (11, 30), (6, 25), (6, 13)], ramp(GLASS))
    icon.poly([(8, 14), (24, 14), (24, 25), (20, 28), (12, 28), (8, 25)], ramp("f08a2a"))
    icon.line([(16, 14), (16, 28)], 1, ramp("c86a1a"))
    _shine(icon, [(8, 10), (7, 12)])
    return icon


@item("heartblood")
def heartblood():
    # A vial of dark heartblood that beats: a heart-shaped glass, the blood
    # inside pulsing brighter at its core.
    icon = Icon()
    icon.rect((14, 1, 18, 6), ramp(GLASS))
    icon.rect((13, 0, 19, 2), ramp("6e1a2a"))
    icon.ellipse((4, 6, 17, 19), ramp(GLASS))
    icon.ellipse((15, 6, 28, 19), ramp(GLASS))
    icon.poly([(4, 13), (28, 13), (16, 30)], ramp(GLASS))
    icon.ellipse((6, 9, 16, 18), ramp("8a1828"))
    icon.ellipse((16, 9, 26, 18), ramp("8a1828"))
    icon.poly([(6, 14), (26, 14), (16, 27)], ramp("8a1828"))
    icon.ellipse((13, 12, 19, 18), ramp("e03a4c"))
    _shine(icon, [(7, 9), (6, 11)])
    return icon


@item("aloe_salve")
def aloe_salve():
    # A shallow round tin of pale green salve, its lid leaning beside it,
    # an aloe leaf painted on the lid.
    icon = Icon()
    icon.ellipse((15, 2, 30, 14), ramp(SILVER))
    icon.poly([(21, 4), (26, 10), (22, 9)], ramp("5aa040"))
    icon.poly([(2, 18), (24, 18), (24, 26), (2, 26)], ramp(SILVER))
    icon.ellipse((2, 14, 24, 22), ramp("a8d0a0"))
    icon.ellipse((5, 15, 21, 21), ramp("c8f0c0"))
    icon.dots([(9, 17), (14, 18)], WHITE)
    return icon


@item("bloodcap_draught")
def bloodcap_draught():
    # A brown clay vial of red-black draught, a bloodcap mushroom tied to it.
    icon = Icon()
    icon.rect((12, 3, 18, 7), ramp(DARK_WOOD))
    icon.poly([(10, 7), (20, 7), (22, 12), (22, 28), (8, 28), (8, 12)], ramp("a86a4a"))
    icon.rect((9, 14, 21, 18), ramp("5a1a20"))
    icon.ellipse((19, 13, 29, 20), ramp("c83040"))
    icon.rect((23, 19, 25, 24), ramp("e8dcc0"))
    icon.dots([(21, 15), (25, 14), (27, 16)], (250, 230, 230))
    return icon


@item("sunroot_elixir")
def sunroot_elixir():
    # A golden elixir in a sun-shaped flask with a gold stopper and rays.
    icon = Icon()
    icon.rect((14, 1, 18, 6), ramp(GOLD))
    icon.ellipse((7, 7, 25, 25), ramp(GLASS))
    icon.ellipse((9, 10, 23, 24), ramp("f0c040"))
    icon.ellipse((13, 14, 19, 20), ramp("fff0a0"))
    for (x, y) in ((3, 16), (29, 16), (16, 28), (6, 6), (26, 6), (6, 26), (26, 26)):
        _float(icon, [(x, y)], "ffe070")
    _shine(icon, [(10, 10), (9, 12)])
    return icon


@item("void_tonic")
def void_tonic():
    # A dark violet tonic in a thin crooked bottle; stars swim in it and
    # its purple haze leaks out of the cork.
    icon = Icon()
    icon.rect((14, 3, 18, 7), ramp("3a2a5a"))
    icon.poly([(14, 7), (18, 7), (19, 12), (24, 18), (22, 29), (10, 29), (8, 18), (13, 12)], ramp(GLASS))
    icon.poly([(10, 18), (22, 18), (21, 28), (11, 28)], ramp("4a2a8a"))
    icon.dots([(13, 21), (18, 24), (15, 26), (19, 20)], WHITE)
    _float(icon, [(15, 1), (17, 0), (13, 0), (19, 2)], "b090ff")
    _shine(icon, [(10, 18), (10, 19)])
    return icon


# ================================================================ drinks

@item("ember_ale")
def ember_ale():
    # A tankard of red-amber ale with a white head, faint flames over it.
    icon = Icon()
    t = ramp("8a6a4a")
    icon.ring((20, 12, 29, 24), 2, t)
    icon.rect((5, 10, 22, 29), t)
    for y in (13, 25):
        icon.rect((5, y, 22, y + 1), ramp(SILVER))
    icon.ellipse((4, 6, 23, 12), ramp("f8f4ec"))
    for (x, y, col) in ((9, 3, "ffd060"), (13, 2, "ff8a3a"), (17, 3, "ffd060"), (13, 4, "f05a2a")):
        _float(icon, [(x, y)], col)
    return icon


@item("hunters_brew")
def hunters_brew():
    # A horn cup of dark bitter brew bound with a leather strap.
    icon = Icon()
    icon.poly([(4, 6), (24, 6), (22, 20), (18, 28), (12, 30), (10, 26), (13, 22), (8, 16)], ramp("d8c8a8"))
    icon.ellipse((4, 3, 24, 9), ramp("3a2418"))
    icon.rect((5, 12, 23, 14), ramp(LEATHER))
    icon.dots([(6, 4), (8, 4)], (120, 90, 60))
    return icon


@item("mulled_cider")
def mulled_cider():
    # A clay mug of hot spiced cider with a cinnamon stick and an apple
    # slice, steam curling up.
    icon = Icon()
    t = ramp("b06a40")
    icon.ring((21, 13, 29, 23), 2, t)
    icon.poly([(5, 10), (23, 10), (22, 29), (6, 29)], t)
    icon.ellipse((5, 8, 23, 13), ramp("d08040"))
    icon.line([(17, 3), (14, 11)], 2, ramp("8a4a2a"))
    icon.ellipse((7, 7, 12, 11), ramp("f0e0a0"))
    _float(icon, [(9, 3), (10, 1), (21, 4), (20, 2)], "e8e8e8")
    return icon


@item("frost_tea")
def frost_tea():
    # A pale blue porcelain cup of icy tea on a saucer, a snowflake on it.
    icon = Icon()
    icon.ellipse((2, 23, 30, 30), ramp("e0e8f4"))
    icon.ring((21, 13, 28, 22), 2, ramp("e0e8f4"))
    icon.poly([(5, 11), (23, 11), (21, 25), (7, 25)], ramp("e0e8f4"))
    icon.ellipse((5, 9, 23, 14), ramp("9ad8f0"))
    for (x, y) in ((14, 16), (13, 17), (15, 17), (14, 18), (12, 16), (16, 18), (12, 18), (16, 16)):
        icon.dots([(x, y)], (100, 150, 210))
    _float(icon, [(10, 5), (18, 4)], WHITE)
    return icon


@item("swiftfoot_tea")
def swiftfoot_tea():
    # A tall green glass of mint tea with a sprig of mint and a little
    # winged leaf.
    icon = Icon()
    icon.poly([(8, 7), (24, 7), (22, 29), (10, 29)], ramp(GLASS))
    icon.poly([(9, 11), (23, 11), (21, 28), (11, 28)], ramp("7ac860"))
    icon.poly([(18, 5), (24, 1), (22, 7)], ramp("5aa040"))
    icon.poly([(17, 6), (11, 2), (13, 8)], ramp("5aa040"))
    _shine(icon, [(10, 12), (10, 13), (11, 20)])
    return icon


@item("ironbark_tonic")
def ironbark_tonic():
    # A brown tonic in a squarish iron-banded bottle, a bark chip in it.
    icon = Icon()
    icon.rect((13, 2, 19, 6), ramp(DARK_WOOD))
    icon.rect((7, 7, 25, 29), ramp(GLASS))
    icon.rect((8, 12, 24, 28), ramp("7a5a3a"))
    for y in (10, 20):
        icon.rect((7, y, 25, y + 1), ramp("6a6a74"))
    icon.poly([(12, 22), (18, 21), (17, 26), (11, 26)], ramp("4a3a2a"))
    _shine(icon, [(8, 13), (8, 14), (8, 15)])
    return icon


@item("sages_infusion")
def sages_infusion():
    # A fine teapot pouring violet infusion, sage leaves round its lid.
    icon = Icon()
    t = ramp("e0dcf0")
    icon.ellipse((4, 10, 24, 28), t)
    icon.poly([(22, 16), (29, 10), (30, 12), (24, 20)], t)
    icon.ring((0, 14, 8, 23), 2, t)
    icon.ellipse((9, 6, 19, 12), t)
    icon.ellipse((12, 3, 16, 7), ramp(GOLD))
    for (a, b) in (((7, 9), (10, 7)), ((18, 7), (21, 9))):
        icon.line([a, b], 2, ramp("8aa070"))
    icon.dots([(30, 13), (30, 15), (31, 17)], (150, 110, 220))
    icon.rect((8, 18, 20, 20), ramp("a070e0"))
    return icon


@item("sunroot_cordial")
def sunroot_cordial():
    # A small stemmed glass of glowing gold cordial with a slice of root.
    icon = Icon()
    icon.poly([(7, 5), (25, 5), (21, 17), (11, 17)], ramp(GLASS))
    icon.poly([(8, 8), (24, 8), (21, 16), (11, 16)], ramp("f8c840"))
    icon.rect((15, 17, 17, 25), ramp(GLASS))
    icon.ellipse((9, 24, 23, 29), ramp(GLASS))
    icon.ellipse((19, 3, 25, 9), ramp("f0d8a0"))
    _float(icon, [(5, 3), (27, 3), (16, 1)], "ffe070")
    _shine(icon, [(9, 7), (10, 9)])
    return icon
