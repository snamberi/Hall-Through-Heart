"""Cooked food: roasts, grills, stews, pies, breads and feasts, each drawn on
its own."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import BONE, WOOD, DARK_WOOD, GOLD, SILVER, WHITE


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _steam(icon, xs, y=3):
    for i, x in enumerate(xs):
        for j in range(3):
            p = (x + (1 if (j + i) % 2 else 0), y + j * 2)
            if p not in icon.colour:
                icon.put(p[0], p[1], (236, 236, 236), part=False)
                icon.no_outline.add(p)


def _plate(icon, colour="e8e4dc", box=(2, 16, 30, 30)):
    icon.ellipse(box, ramp(colour))


def _bowl(icon, colour, soup, box_top=12):
    """A bowl seen from a little above: its rim, the soup inside, its body."""
    icon.poly([(3, box_top + 2), (29, box_top + 2), (25, 27), (7, 27)], ramp(colour))
    icon.ellipse((3, box_top - 2, 29, box_top + 6), ramp(colour))
    icon.ellipse((5, box_top - 1, 27, box_top + 5), ramp(soup))


# ================================================================ grills

@item("toad_legs")
def toad_legs():
    # A pair of grilled toad legs side by side: plump browned thighs, thin
    # shins, webbed feet splayed at the ends, grill marks across.
    icon = Icon()
    t = ramp("c8904a")
    for dx in (0, 9):
        icon.ellipse((4 + dx, 3, 12 + dx, 15), t)
        icon.line([(8 + dx, 14), (9 + dx, 24)], 3, t)
        icon.poly([(9 + dx, 23), (4 + dx, 29), (8 + dx, 28), (10 + dx, 30), (12 + dx, 28), (15 + dx, 29)], t)
        for y in (7, 10):
            icon.dots([(x, y) for x in range(6 + dx, 11 + dx)], (100, 56, 24))
    icon.dots([(6, 5), (15, 5)], (240, 200, 140))
    return icon


@item("fried_toad_legs")
def fried_toad_legs():
    # Toad legs fried golden in crumbs, piled on a little leaf with a lemon.
    icon = Icon()
    icon.ellipse((2, 18, 30, 30), ramp("5aa040"))
    for (a, b) in (((6, 22), (20, 8)), ((12, 24), (26, 10))):
        icon.line([a, b], 4, ramp("e0a840"))
    icon.scatter(set(icon.colour), _c("f8d878"), 0.15, 3)
    icon.ellipse((21, 19, 28, 25), ramp("f0e050"))
    return icon


@item("beef_steak")
def beef_steak():
    # A grilled steak on a board: seared brown, criss-cross grill marks, a
    # sprig of herb.
    icon = Icon()
    icon.rect((2, 18, 30, 28), ramp(WOOD))
    icon.poly([(4, 15), (9, 8), (19, 6), (27, 10), (28, 18), (20, 24), (8, 23)], ramp("8a4a2a"))
    for k in range(3):
        icon.line([(9 + k * 6, 9), (5 + k * 6, 21)], 1, ramp("3a2010"))
    icon.line([(22, 8), (25, 4)], 1, ramp("5aa040"))
    icon.dots([(24, 5), (25, 6)], (110, 180, 80))
    return icon


@item("grilled_pork")
def grilled_pork():
    # A grilled pork chop with its bone, golden fat edge, char lines.
    icon = Icon()
    icon.poly([(5, 10), (15, 5), (25, 9), (27, 19), (20, 26), (9, 24), (5, 17)], ramp("c8804a"))
    icon.poly([(5, 10), (15, 5), (17, 7), (7, 12)], ramp("f0c880"))
    icon.line([(18, 12), (24, 18)], 2, ramp(BONE))
    for k in range(3):
        icon.line([(8 + k * 5, 12), (12 + k * 5, 22)], 1, ramp("5a3018"))
    return icon


@item("roast_mutton")
def roast_mutton():
    # A roast leg of mutton, glazed brown, a paper frill on the bone end.
    icon = Icon()
    icon.line([(20, 12), (26, 6)], 3, ramp(BONE))
    icon.poly([(23, 3), (29, 5), (28, 9), (25, 9)], ramp("f4f0ea"))
    icon.poly([(4, 20), (8, 11), (16, 8), (22, 12), (21, 20), (14, 28), (7, 27)], ramp("a85a2a"))
    icon.dots([(9, 13), (10, 12), (12, 11)], (240, 180, 120))
    icon.dots([(12, 20), (15, 23)], (100, 50, 20))
    return icon


@item("roast_chicken")
def roast_chicken():
    # A whole roast chicken on a plate, golden brown, two drumsticks up.
    icon = Icon()
    _plate(icon)
    icon.ellipse((5, 9, 27, 26), ramp("d89040"))
    for x in (9, 23):
        icon.line([(x, 12), (x + (1 if x > 16 else -1) * 2, 5)], 3, ramp("c8803a"))
        icon.ellipse((x - 2 + (2 if x > 16 else -2), 2, x + 2 + (2 if x > 16 else -2), 6), ramp(BONE))
    icon.dots([(11, 13), (12, 12), (14, 12)], (255, 220, 150))
    return icon


@item("roast_pheasant")
def roast_pheasant():
    # A roast pheasant, darker and smaller, on greens, its tail feathers
    # stuck in for show.
    icon = Icon()
    icon.ellipse((2, 18, 30, 30), ramp("5aa040"))
    for k in range(3):
        icon.line([(6, 17), (1 + k * 2, 3 + k)], 1, ramp("b8803a"))
    icon.ellipse((6, 10, 26, 26), ramp("a8602a"))
    icon.dots([(10, 13), (11, 12), (13, 12)], (240, 180, 120))
    return icon


@item("roast_venison")
def roast_venison():
    # Sliced roast venison: three slices fanned on a plate, pink inside, a
    # dark crust, red berry sauce.
    icon = Icon()
    _plate(icon)
    for k in range(3):
        x = 6 + k * 7
        icon.poly([(x, 22), (x + 3, 9), (x + 9, 10), (x + 7, 23)], ramp("6a3020"))
        icon.poly([(x + 1, 21), (x + 3, 11), (x + 8, 12), (x + 6, 22)], ramp("d87080"))
    icon.ellipse((22, 22, 28, 27), ramp("a01830"))
    return icon


@item("salmon_steak")
def salmon_steak():
    # A pink salmon steak grilled with marks, a lemon wedge and dill.
    icon = Icon()
    _plate(icon)
    icon.poly([(4, 18), (8, 9), (18, 6), (26, 11), (24, 21), (12, 24)], ramp("f09070"))
    for k in range(4):
        icon.line([(8 + k * 4, 9), (6 + k * 4, 21)], 1, ramp("f8c8b0"))
    icon.line([(10, 10), (20, 22)], 1, ramp("6a3a20"))
    icon.poly([(23, 20), (29, 22), (25, 27)], ramp("f0e050"))
    return icon


@item("jerky")
def jerky():
    # Strips of dried jerky, dark red-brown and twisted, tied in a bundle.
    icon = Icon()
    for k in range(4):
        icon.poly([(4 + k * 2, 26 - k), (22 + k * 2, 4 + k), (25 + k * 2, 6 + k), (7 + k * 2, 28 - k)], ramp("7a3a2a"))
    icon.line([(10, 12), (20, 22)], 2, ramp("d8c8a0"))
    icon.dots([(8, 22), (14, 16), (20, 10)], (160, 80, 60))
    return icon


@item("goat_skewer")
def goat_skewer():
    # A wooden skewer of goat chunks with peppers and onion between.
    icon = Icon()
    icon.line([(3, 29), (29, 3)], 1, ramp(WOOD))
    for i, col in enumerate(("8a4a2a", "d84a3a", "8a4a2a", "f0e8d0", "8a4a2a")):
        x = 7 + i * 4
        y = 25 - i * 4
        icon.ellipse((x - 3, y - 3, x + 3, y + 3), ramp(col))
    return icon


@item("spiced_lizard")
def spiced_lizard():
    # A lizard tail roasted with red spice, on a palm leaf.
    icon = Icon()
    icon.poly([(1, 26), (16, 16), (31, 22), (16, 30)], ramp("5a9a3a"))
    icon.line([(4, 24), (16, 12), (27, 8)], 5, ramp("c86a3a"))
    icon.scatter(set(p for p in icon.colour if p[1] < 20), _c("e03020"), 0.2, 4)
    return icon


@item("grilled_minnow")
def grilled_minnow():
    # Three little minnows grilled on a stick, crisp and brown.
    icon = Icon()
    icon.line([(4, 28), (28, 4)], 1, ramp(WOOD))
    for i in range(3):
        cx, cy = 10 + i * 6, 22 - i * 6
        icon.ellipse((cx - 5, cy - 3, cx + 5, cy + 3), ramp("c8a060"))
        icon.dots([(cx + 3, cy - 1)], (30, 20, 20))
        icon.dots([(cx - 2, cy), (cx, cy)], (90, 60, 30))
    return icon


# ================================================================ stews

@item("bear_stew")
def bear_stew():
    # A heavy dark wooden bowl of brown bear stew with big chunks of meat.
    icon = Icon()
    _bowl(icon, DARK_WOOD, "6a3a20")
    for (x, y) in ((9, 12), (15, 13), (21, 12), (12, 15), (19, 15)):
        icon.ellipse((x - 2, y - 1, x + 2, y + 2), ramp("8a3a2a"))
    _steam(icon, (10, 16, 22))
    return icon


@item("carrot_stew")
def carrot_stew():
    # A clay bowl of golden broth with orange carrot coins and green herbs.
    icon = Icon()
    _bowl(icon, "b06a40", "e0b050")
    for (x, y) in ((9, 12), (14, 14), (19, 12), (23, 14)):
        icon.ellipse((x - 2, y - 1, x + 2, y + 2), ramp("f07a2a"))
    icon.dots([(12, 12), (17, 14), (21, 11)], (90, 170, 60))
    _steam(icon, (12, 20))
    return icon


@item("hare_stew")
def hare_stew():
    # A pot of hare stew, creamy pale brown, a leg bone sticking out.
    icon = Icon()
    _bowl(icon, "8a8a92", "c8a070")
    icon.line([(18, 12), (26, 3)], 2, ramp(BONE))
    icon.dots([(10, 13), (13, 12), (15, 14)], (220, 190, 140))
    _steam(icon, (9, 14))
    return icon


@item("trout_stew")
def trout_stew():
    # A blue bowl of clear trout stew, pink fish flakes and green leeks.
    icon = Icon()
    _bowl(icon, "4a6ab0", "d8c890")
    for (x, y) in ((9, 12), (16, 13), (21, 11)):
        icon.ellipse((x - 2, y - 1, x + 2, y + 1), ramp("f0a8a0"))
    icon.dots([(12, 14), (19, 14), (24, 13)], (90, 170, 60))
    _steam(icon, (12, 21))
    return icon


@item("ember_stew")
def ember_stew():
    # A black iron bowl of fiery red stew with chilli and a glow above.
    icon = Icon()
    _bowl(icon, "3a3a44", "d8402a")
    for (x, y) in ((10, 12), (17, 14), (22, 12)):
        icon.poly([(x - 2, y), (x + 2, y - 1), (x + 1, y + 2)], ramp("ff8a2a"))
    for (x, y, col) in ((12, 5, "ffd060"), (16, 3, "ff8a3a"), (20, 6, "ffd060"), (16, 7, "f05a2a")):
        icon.put(x, y, _c(col), part=False)
        icon.no_outline.add((x, y))
    return icon


@item("pike_chowder")
def pike_chowder():
    # A bread bowl of thick white chowder with fish and potato.
    icon = Icon()
    icon.ellipse((3, 10, 29, 29), ramp("c88a40"))
    icon.ellipse((7, 10, 25, 18), ramp("f0e8d8"))
    for (x, y) in ((11, 13), (17, 14), (21, 12)):
        icon.ellipse((x - 2, y - 1, x + 1, y + 1), ramp("e8d090"))
    icon.dots([(14, 12), (19, 15)], (90, 170, 60))
    icon.dots([(8, 22), (12, 25), (20, 24)], (240, 200, 140))
    _steam(icon, (11, 19), 2)
    return icon


@item("glowfin_soup")
def glowfin_soup():
    # A pale bowl of blue soup that glows, fins floating in it.
    icon = Icon()
    _bowl(icon, "e0e4ec", "4a8ac8")
    for (x, y) in ((10, 12), (17, 13), (22, 11)):
        icon.dots([(x, y), (x + 1, y)], (200, 255, 255))
    for (x, y) in ((8, 4), (16, 2), (24, 5)):
        icon.put(x, y, (180, 250, 255), part=False)
        icon.no_outline.add((x, y))
    return icon


@item("glowshroom_soup")
def glowshroom_soup():
    # A wooden bowl of green soup with glowing teal mushroom caps.
    icon = Icon()
    _bowl(icon, WOOD, "6a9a4a")
    for (x, y) in ((10, 12), (16, 14), (22, 12)):
        icon.ellipse((x - 2, y - 2, x + 2, y + 1), ramp("4ae0c0"))
    _steam(icon, (13, 19))
    return icon


# ================================================================= pies

@item("eel_pie")
def eel_pie():
    # A raised pie with an eel's head poking out of the crust.
    icon = Icon()
    icon.ellipse((3, 11, 29, 27), ramp("d8a060"))
    icon.ellipse((5, 11, 27, 21), ramp("e8b870"))
    icon.line([(13, 14), (16, 5)], 3, ramp("5a6a4a"))
    icon.dots([(16, 6)], (20, 20, 20))
    for x in (8, 12, 20, 24):
        icon.dots([(x, 16), (x + 1, 17)], (190, 130, 60))
    return icon


@item("pork_pie")
def pork_pie():
    # A tall pork pie with fluted golden sides and a hole in the lid.
    icon = Icon()
    icon.rect((5, 12, 27, 27), ramp("d8a060"))
    for x in range(7, 26, 3):
        icon.line([(x, 13), (x, 26)], 1, ramp("b07838"))
    icon.ellipse((5, 8, 27, 16), ramp("e8b870"))
    icon.ellipse((14, 10, 18, 13), ramp("8a5a2a"))
    return icon


@item("pumpkin_pie")
def pumpkin_pie():
    # A pumpkin pie with one slice cut out: orange filling, crimped crust,
    # cream on top.
    icon = Icon()
    icon.ellipse((3, 9, 29, 27), ramp("d8a060"))
    icon.ellipse((6, 11, 26, 24), ramp("e07a2a"))
    icon.poly([(16, 17), (29, 13), (29, 23)], [(0, 0, 0)] * 5)
    for p in [p for p, c in icon.colour.items() if c == (0, 0, 0)]:
        del icon.colour[p]
        icon.part.pop(p, None)
    icon.ellipse((13, 13, 19, 18), ramp("f8f4ea"))
    return icon


@item("berry_tart")
def berry_tart():
    # A small round tart heaped with red berries, a crimped edge.
    icon = Icon()
    icon.ellipse((3, 12, 29, 27), ramp("e0b070"))
    icon.ellipse((6, 13, 26, 23), ramp("a02030"))
    for (x, y) in ((10, 16), (15, 15), (20, 16), (13, 19), (18, 19), (23, 18), (8, 19)):
        icon.ellipse((x - 2, y - 2, x + 2, y + 1), ramp("d8404a"))
        icon.dots([(x - 1, y - 1)], (255, 200, 200))
    return icon


@item("frostberry_tart")
def frostberry_tart():
    # A tart of pale blue frostberries dusted with white sugar.
    icon = Icon()
    icon.ellipse((3, 12, 29, 27), ramp("e0b070"))
    icon.ellipse((6, 13, 26, 23), ramp("5a8ac8"))
    for (x, y) in ((10, 16), (15, 15), (20, 16), (13, 19), (18, 19), (23, 18), (8, 19)):
        icon.ellipse((x - 2, y - 2, x + 2, y + 1), ramp("8ac8f0"))
    icon.scatter(set(p for p in icon.colour if p[1] < 22), WHITE, 0.12, 5)
    return icon


@item("harvest_pie")
def harvest_pie():
    # A big harvest pie with a lattice crust and wheat ears laid on top.
    icon = Icon()
    icon.ellipse((2, 9, 30, 28), ramp("d8a060"))
    icon.ellipse((5, 11, 27, 25), ramp("a8602a"))
    for k in range(4):
        icon.line([(7 + k * 5, 11), (7 + k * 5, 25)], 1, ramp("e8b870"))
        icon.line([(5, 13 + k * 4), (27, 13 + k * 4)], 1, ramp("e8b870"))
    icon.line([(10, 6), (20, 14)], 1, ramp("e8c060"))
    icon.dots([(9, 5), (10, 5), (9, 4)], (240, 210, 110))
    return icon


@item("custard_tart")
def custard_tart():
    # A yellow custard tart with a browned top and a dusting of nutmeg.
    icon = Icon()
    icon.ellipse((3, 12, 29, 27), ramp("e0b070"))
    icon.ellipse((6, 13, 26, 23), ramp("f8e090"))
    icon.ellipse((10, 15, 22, 21), ramp("e8b860"))
    icon.dots([(12, 17), (16, 16), (19, 18), (14, 19)], (150, 90, 40))
    return icon


# ================================================================ breads

@item("bread")
def bread():
    # A round crusty loaf with three slashes and a dusting of flour.
    icon = Icon()
    icon.ellipse((3, 9, 29, 27), ramp("c88a40"))
    for x in (10, 16, 22):
        icon.line([(x - 2, 13), (x + 1, 21)], 1, ramp("f0d090"))
    icon.dots([(8, 12), (12, 11), (20, 11)], (250, 240, 220))
    return icon


@item("pumpkin_bread")
def pumpkin_bread():
    # A loaf tin's worth of orange pumpkin bread, a slice cut to show the
    # crumb, seeds on top.
    icon = Icon()
    icon.rect((3, 12, 22, 26), ramp("b86a2a"))
    icon.ellipse((3, 8, 22, 16), ramp("c87a3a"))
    icon.rect((22, 13, 28, 26), ramp("e8a050"))
    icon.dots([(24, 16), (26, 19), (24, 22)], (250, 200, 120))
    icon.dots([(8, 10), (12, 9), (16, 10)], (240, 230, 180))
    return icon


@item("sweet_roll")
def sweet_roll():
    # A spiral sweet roll dripping with white icing.
    icon = Icon()
    t = ramp("d89a50")
    icon.ellipse((4, 6, 28, 28), t)
    for r in (3, 6, 9):
        icon.ring((16 - r, 17 - r, 16 + r, 17 + r), 1, [t[3]] * 5)
    for (x, y) in ((9, 9), (14, 7), (20, 9), (24, 14), (11, 13)):
        icon.dots([(x, y), (x + 1, y), (x, y + 1)], (250, 248, 240))
    return icon


@item("omelette")
def omelette():
    # A folded yellow omelette on a white plate.
    icon = Icon()
    _plate(icon, box=(2, 12, 30, 29))
    icon.poly([(5, 21), (9, 13), (20, 11), (27, 16), (24, 22), (12, 25)], ramp("f0d050"))
    icon.line([(8, 19), (25, 16)], 1, ramp("d8a830"))
    return icon


@item("herb_omelette")
def herb_omelette():
    # An omelette flecked with green herbs and a leaf of parsley on top.
    icon = Icon()
    _plate(icon, box=(2, 12, 30, 29))
    icon.poly([(5, 21), (9, 13), (20, 11), (27, 16), (24, 22), (12, 25)], ramp("f0d050"))
    icon.dots([(10, 17), (14, 15), (18, 18), (22, 15), (13, 21)], (70, 150, 50))
    icon.poly([(16, 12), (21, 9), (20, 14)], ramp("5aa040"))
    return icon


@item("crab_cakes")
def crab_cakes():
    # Three golden fried crab cakes stacked on a plate, a lemon slice.
    icon = Icon()
    _plate(icon)
    for (x, y) in ((10, 20), (21, 20), (15, 13)):
        icon.ellipse((x - 6, y - 4, x + 6, y + 4), ramp("d89050"))
        icon.dots([(x - 2, y - 2), (x + 1, y - 1)], (250, 210, 150))
    icon.ellipse((24, 10, 29, 15), ramp("f0e050"))
    return icon


@item("baked_potato")
def baked_potato():
    # A baked potato split open with a knob of butter melting in it.
    icon = Icon()
    icon.ellipse((3, 10, 29, 27), ramp("a87a4a"))
    icon.ellipse((8, 13, 24, 22), ramp("f4e8c0"))
    icon.rect((13, 14, 18, 18), ramp("f8e060"))
    icon.dots([(10, 13), (5, 15)], (200, 160, 110))
    _steam(icon, (12, 18))
    return icon


@item("golden_platter")
def golden_platter():
    # A gold platter of fine food: a roast, grapes and a pie slice.
    icon = Icon()
    icon.ellipse((1, 14, 31, 31), ramp(GOLD))
    icon.ellipse((4, 16, 28, 29), ramp("f0d070"))
    icon.ellipse((6, 9, 18, 23), ramp("b86a2a"))
    for (x, y) in ((22, 14), (25, 16), (22, 18), (25, 20)):
        icon.ellipse((x - 2, y - 2, x + 2, y + 2), ramp("8a3a8a"))
    icon.poly([(14, 25), (24, 21), (24, 26)], ramp("e0a050"))
    icon.sparkle(28, 12)
    return icon


@item("hunters_feast")
def hunters_feast():
    # A wooden board piled with a roast leg, bread and a mug of ale.
    icon = Icon()
    icon.rect((1, 20, 31, 29), ramp(WOOD))
    icon.line([(10, 15), (15, 6)], 2, ramp(BONE))
    icon.ellipse((2, 12, 15, 25), ramp("a85a2a"))
    icon.ellipse((13, 15, 23, 24), ramp("c88a40"))
    icon.rect((23, 9, 29, 22), ramp("8a6a40"))
    icon.rect((23, 8, 29, 10), ramp("f8f4e8"))
    return icon


@item("candied_frostberries")
def candied_frostberries():
    # Frostberries coated in clear sugar on sticks, glittering.
    icon = Icon()
    for (x, y) in ((10, 12), (16, 9), (22, 12)):
        icon.line([(x, y + 4), (16, 29)], 1, ramp(PALE := "d8c8a0"))
        icon.ellipse((x - 4, y - 4, x + 4, y + 4), ramp("a8d8f8"))
        icon.dots([(x - 2, y - 2), (x + 1, y - 3), (x - 3, y)], WHITE)
    icon.sparkle(27, 4)
    return icon


@item("thornberry_jam")
def thornberry_jam():
    # A glass jar of dark purple jam, a cloth cover tied with string.
    icon = Icon()
    icon.rect((7, 11, 25, 28), ramp("d8eef4"))
    icon.rect((9, 14, 23, 26), ramp("5a1a4a"))
    icon.poly([(5, 8), (27, 8), (26, 13), (6, 13)], ramp("e8e0d0"))
    icon.line([(6, 11), (26, 11)], 1, ramp("b84040"))
    icon.dots([(10, 16), (10, 17)], (220, 160, 220))
    return icon
