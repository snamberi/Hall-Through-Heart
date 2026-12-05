"""Armour, jewellery, belts and packs, seen from the front, each drawn by its
own routine."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import (STEEL, IRON, DARK_IRON, GOLD, SILVER, LEATHER, DARK_LEATHER, HEART, HEART_DARK, EMBER, BONE, CLOTH_RED,
                     CLOTH_BLUE, NAVY, WOOD, VOID, WHITE)

HEARTSWORN = "c8404e"


def _dots(icon, pts, colour):
    icon.dots(pts, hex_rgb(colour) if isinstance(colour, str) else colour)


# ----------------------------------------------------------------- helmets

@item("helmet")
def helmet():
    # A round iron sallet with a cheek guard each side, a dark eye slit, a
    # riveted brow band and a raised ridge over the crown.
    icon = Icon()
    t = ramp(IRON)
    icon.poly([(7, 27), (6, 13), (9, 7), (16, 4), (23, 7), (26, 13), (25, 27), (20, 28), (20, 20), (12, 20), (12, 28)], t)
    icon.rect((7, 13, 25, 15), ramp(DARK_IRON))
    icon.rect((9, 16, 23, 17), [hex_rgb("1a1420")] * 5, flat=True)
    icon.line([(16, 5), (16, 12)], 1, [t[0]] * 5)
    _dots(icon, [(9, 14), (13, 14), (19, 14), (23, 14)], t[0])
    for y in (22, 25):
        _dots(icon, [(9, y), (23, y)], t[4])
    return icon


@item("leather_cap")
def leather_cap():
    # A soft leather cap of four sewn panels, a rolled brim, ear flaps
    # laced under the chin.
    icon = Icon()
    t = ramp(LEATHER)
    icon.poly([(6, 19), (7, 11), (11, 6), (21, 6), (25, 11), (26, 19)], t)
    icon.poly([(6, 18), (10, 18), (10, 26), (7, 25)], t)
    icon.poly([(22, 18), (26, 18), (25, 25), (22, 26)], t)
    icon.rect((5, 17, 27, 20), ramp(DARK_LEATHER))
    for x in (11, 16, 21):
        icon.line([(x, 7), (x + (x - 16) // 4, 16)], 1, [t[3]] * 5)
    for y in range(8, 16, 2):
        _dots(icon, [(16, y)], "e8d8b8")
    icon.line([(9, 26), (16, 29), (23, 26)], 1, ramp("d8c8a0"))
    return icon


@item("heartsworn_helm")
def heartsworn_helm():
    # The Heartsworn great helm: crimson plate, a cross-shaped visor glowing
    # red inside, gold trim, two swept horns of pale bone.
    icon = Icon()
    t = ramp(HEARTSWORN)
    icon.poly([(4, 9), (1, 3), (2, 1), (7, 6), (9, 10)], ramp(BONE))
    icon.poly([(28, 9), (31, 3), (30, 1), (25, 6), (23, 10)], ramp(BONE))
    icon.poly([(7, 28), (6, 12), (9, 6), (16, 4), (23, 6), (26, 12), (25, 28), (16, 30)], t)
    icon.line([(7, 12), (9, 6), (16, 4), (23, 6), (25, 12)], 1, ramp(GOLD))
    glow = [hex_rgb("ff5a6a")] * 5
    icon.rect((9, 14, 23, 15), glow, flat=True)
    icon.rect((15, 14, 16, 24), glow, flat=True)
    _dots(icon, [(12, 14), (20, 14), (15, 15)], "ffc0c8")
    icon.line([(7, 27), (16, 29), (25, 27)], 1, ramp(GOLD))
    icon.ellipse((14, 7, 18, 11), ramp(HEART))
    _dots(icon, [(15, 8)], "ffd0d8")
    return icon


@item("ember_crown")
def ember_crown():
    # A crown of gold flames: five points shaped like tongues of fire, red
    # and blue stones in the band, embers floating off the tips.
    icon = Icon()
    g = ramp(GOLD)
    icon.poly([(5, 24), (5, 13), (8, 17), (10, 8), (13, 15), (16, 5), (19, 15), (22, 8), (24, 17), (27, 13), (27, 24)], g)
    icon.rect((5, 20, 27, 25), ramp("c8902a"))
    for x, col in ((9, "e04848"), (16, "48a0e0"), (23, "e04848")):
        icon.ellipse((x - 2, 21, x + 1, 24), ramp(col))
        _dots(icon, [(x - 1, 21)], WHITE)
    for (x, y) in ((10, 9), (16, 6), (22, 9)):
        _dots(icon, [(x, y), (x, y + 1)], EMBER)
    for (x, y, col) in ((10, 5, "ffd060"), (16, 2, "ffe890"), (22, 5, "ffd060"), (13, 3, "f08a3a"), (19, 2, "f08a3a")):
        icon.put(x, y, hex_rgb(col), part=False)
        icon.no_outline.add((x, y))
    return icon


# ----------------------------------------------------------------- body

@item("chestplate")
def chestplate():
    # An iron breastplate: a ridged chest, round pauldrons, a skirt of
    # three lames below the waist, rivets.
    icon = Icon()
    t = ramp(IRON)
    icon.poly([(9, 6), (23, 6), (24, 21), (16, 23), (8, 21)], t)
    for i, y in enumerate((21, 24)):
        icon.poly([(8 + i, y), (24 - i, y), (24 - i, y + 3), (8 + i, y + 3)], t)
    icon.ellipse((2, 5, 11, 14), t)
    icon.ellipse((21, 5, 30, 14), t)
    icon.poly([(12, 5), (16, 9), (20, 5)], ramp(DARK_IRON))
    icon.line([(16, 10), (16, 20)], 1, [t[0]] * 5)
    _dots(icon, [(10, 9), (22, 9), (10, 18), (22, 18), (5, 9), (26, 9)], t[0])
    return icon


@item("leather_vest")
def leather_vest():
    # A laced leather jerkin: a V neck showing a linen shirt, crossed laces
    # down the front, stitched seams, a belt at the waist.
    icon = Icon()
    t = ramp(LEATHER)
    icon.poly([(7, 7), (12, 4), (20, 4), (25, 7), (26, 28), (6, 28)], t)
    icon.poly([(12, 4), (16, 12), (20, 4)], ramp("e8d8b8"))
    icon.rect((6, 20, 26, 22), ramp(DARK_LEATHER))
    icon.rect((14, 19, 18, 23), ramp(GOLD))
    icon.rect((15, 20, 17, 22), ramp(DARK_LEATHER))
    for y in range(13, 19, 2):
        _dots(icon, [(15, y), (17, y + 1)], "3c281a")
        _dots(icon, [(16, y)], "e8d8b8")
    for y in range(9, 27, 3):
        _dots(icon, [(9, y), (23, y)], t[0])
    return icon


@item("heartsworn_cuirass")
def heartsworn_cuirass():
    # Crimson plate with a heart set in the breast behind a gold grille, a
    # gold-trimmed neck, flared pauldrons, red light at the joints.
    icon = Icon()
    t = ramp(HEARTSWORN)
    icon.poly([(9, 7), (23, 7), (24, 24), (16, 28), (8, 24)], t)
    icon.poly([(1, 9), (9, 5), (11, 13), (4, 15)], t)
    icon.poly([(31, 9), (23, 5), (21, 13), (28, 15)], t)
    icon.line([(9, 7), (23, 7)], 1, ramp(GOLD))
    icon.ellipse((12, 10, 20, 18), ramp("ff5a6a"))
    icon.ellipse((14, 12, 17, 15), ramp("ffc0c8"))
    for x in (13, 15, 17, 19):
        icon.line([(x, 10), (x, 18)], 1, ramp(GOLD))
    icon.line([(8, 21), (24, 21)], 1, [t[3]] * 5)
    _dots(icon, [(9, 13), (23, 13), (16, 26)], "ff5a6a")
    return icon


@item("fur_cloak")
def fur_cloak():
    # A grey-violet woollen cloak hanging in folds from a thick white fur
    # collar, held with a gold clasp, a fur hem.
    icon = Icon()
    cl = ramp("6a5a7a")
    icon.poly([(6, 10), (26, 10), (30, 29), (2, 29)], cl)
    for x0, x1 in ((10, 7), (16, 16), (22, 25)):
        icon.line([(x0, 14), (x1, 27)], 1, [cl[3]] * 5)
    hem = icon.rect((2, 26, 30, 30), ramp("e8ecf2"))
    collar = icon.ellipse((2, 3, 30, 16), ramp("eef0f6"))
    icon.ellipse((10, 5, 22, 11), ramp("4a4058"))
    icon.scatter(collar | hem, (196, 202, 218), 0.22, 9)
    icon.ellipse((13, 12, 19, 18), ramp(GOLD))
    _dots(icon, [(15, 14)], "fffae0")
    return icon


# ----------------------------------------------------------------- legs

@item("greaves")
def greaves():
    # Iron leg armour: a mail skirt at the hips, plated thighs, domed knee
    # cops with a wing each side, plated shins.
    icon = Icon()
    t = ramp(IRON)
    mail = icon.rect((7, 3, 25, 8), ramp("7a8290"))
    icon.scatter(mail, t[0], 0.3, 4)
    for x0 in (7, 18):
        icon.poly([(x0, 8), (x0 + 7, 8), (x0 + 7, 28), (x0 + 1, 28)], t)
        icon.ellipse((x0, 14, x0 + 7, 20), t)
        _dots(icon, [(x0 + 2, 15)], t[0])
        icon.line([(x0 + 1, 23), (x0 + 6, 23)], 1, [t[3]] * 5)
    return icon


@item("leather_leggings")
def leather_leggings():
    # Brown leather trousers, a tied drawstring, patched knees, stitched
    # side seams.
    icon = Icon()
    t = ramp(LEATHER)
    icon.rect((7, 3, 25, 7), ramp(DARK_LEATHER))
    icon.poly([(7, 7), (15, 7), (14, 28), (8, 28)], t)
    icon.poly([(17, 7), (25, 7), (24, 28), (18, 28)], t)
    icon.rect((9, 15, 13, 19), ramp("a87a50"))
    icon.rect((19, 15, 23, 19), ramp("a87a50"))
    for y in range(9, 27, 3):
        _dots(icon, [(8, y), (24, y)], t[0])
    icon.line([(15, 7), (14, 11)], 1, ramp("e8d8b8"))
    icon.line([(17, 7), (18, 11)], 1, ramp("e8d8b8"))
    return icon


@item("heartsworn_greaves")
def heartsworn_greaves():
    # Crimson plate legs with gold-edged knee cops shaped like hearts, a
    # red glow at each knee joint.
    icon = Icon()
    t = ramp(HEARTSWORN)
    icon.rect((7, 3, 25, 8), ramp(HEART_DARK))
    icon.line([(7, 3), (25, 3)], 1, ramp(GOLD))
    for x0 in (7, 18):
        icon.poly([(x0, 8), (x0 + 7, 8), (x0 + 7, 28), (x0 + 1, 28)], t)
        icon.poly([(x0, 14), (x0 + 3, 13), (x0 + 4, 14), (x0 + 7, 13), (x0 + 7, 17), (x0 + 3, 21), (x0, 17)], ramp(GOLD))
        icon.poly([(x0 + 1, 15), (x0 + 6, 15), (x0 + 3, 19)], t)
        _dots(icon, [(x0 + 3, 22)], "ff5a6a")
    return icon


# ----------------------------------------------------------------- feet

@item("boots")
def boots():
    # A pair of iron sabatons: plated shins, overlapping lames over the
    # foot, a pointed toe.
    icon = Icon()
    t = ramp(IRON)
    for x0 in (2, 17):
        icon.poly([(x0 + 2, 5), (x0 + 9, 5), (x0 + 9, 18), (x0 + 13, 22), (x0 + 13, 27), (x0 + 1, 27), (x0 + 2, 18)], t)
        for y in (19, 22):
            icon.line([(x0 + 3, y), (x0 + 11, y + 1)], 1, [t[3]] * 5)
        icon.rect((x0 + 1, 26, x0 + 13, 28), ramp(DARK_IRON))
        _dots(icon, [(x0 + 4, 7)], t[0])
    return icon


@item("leather_boots")
def leather_boots():
    # Soft brown boots with turned-down cuffs and laces.
    icon = Icon()
    t = ramp(LEATHER)
    for x0 in (2, 17):
        icon.poly([(x0 + 2, 8), (x0 + 9, 8), (x0 + 9, 20), (x0 + 13, 23), (x0 + 13, 27), (x0 + 1, 27), (x0 + 2, 20)], t)
        icon.rect((x0 + 1, 5, x0 + 10, 9), ramp("a87a50"))
        icon.rect((x0 + 1, 26, x0 + 13, 28), ramp(DARK_LEATHER))
        for y in (12, 15, 18):
            _dots(icon, [(x0 + 5, y), (x0 + 6, y)], "e8d8b8")
    return icon


@item("heartsworn_sabatons")
def heartsworn_sabatons():
    # Crimson plated boots with gold toecaps and spurs.
    icon = Icon()
    t = ramp(HEARTSWORN)
    for x0 in (2, 17):
        icon.poly([(x0 + 2, 5), (x0 + 9, 5), (x0 + 9, 18), (x0 + 13, 22), (x0 + 13, 27), (x0 + 1, 27), (x0 + 2, 18)], t)
        icon.line([(x0 + 2, 5), (x0 + 9, 5)], 1, ramp(GOLD))
        icon.poly([(x0 + 9, 22), (x0 + 13, 22), (x0 + 13, 27), (x0 + 9, 27)], ramp(GOLD))
        icon.rect((x0 + 1, 26, x0 + 9, 28), ramp(HEART_DARK))
        icon.line([(x0, 21), (x0 - 1, 23)], 1, ramp(GOLD))
    return icon


@item("voidwalker")
def voidwalker():
    # Boots of the void: deep violet cloth wound tight, the soles drifting
    # off as smoke, small stars inside them.
    icon = Icon()
    t = ramp("3a2a5a")
    for x0 in (2, 17):
        icon.poly([(x0 + 2, 4), (x0 + 9, 4), (x0 + 9, 18), (x0 + 13, 21), (x0 + 13, 25), (x0 + 1, 25), (x0 + 2, 18)], t)
        for y in range(7, 19, 3):
            icon.line([(x0 + 2, y), (x0 + 9, y + 1)], 1, [t[1]] * 5)
        for x in range(x0 + 1, x0 + 14, 2):
            icon.put(x, 26 + (x % 3 == 0), ramp(VOID)[1 + x % 2], part=False)
            icon.no_outline.add((x, 26 + (x % 3 == 0)))
        _dots(icon, [(x0 + 5, 10), (x0 + 7, 15), (x0 + 10, 22)], "e8dcff")
    return icon


# ----------------------------------------------------------------- shield

@item("shield")
def shield():
    # A heater shield: an iron rim, a blue field with a gold chevron, a
    # boss in the middle, rivets on the rim.
    icon = Icon()
    t = ramp(IRON)
    icon.poly([(4, 4), (28, 4), (28, 16), (16, 30), (4, 16)], t)
    icon.poly([(7, 7), (25, 7), (25, 16), (16, 26), (7, 16)], ramp(CLOTH_BLUE))
    icon.poly([(7, 16), (16, 10), (25, 16), (25, 19), (16, 13), (7, 19)], ramp(GOLD))
    icon.ellipse((13, 15, 19, 21), t)
    _dots(icon, [(15, 16)], WHITE)
    _dots(icon, [(6, 5), (16, 5), (26, 5), (6, 15), (26, 15)], t[0])
    return icon


@item("wooden_buckler")
def wooden_buckler():
    icon = Icon()
    rim = ramp(DARK_IRON)
    planks = ramp(WOOD)
    icon.ellipse((3, 3, 29, 29), rim)
    icon.ellipse((6, 6, 26, 26), planks)
    icon.line([(11, 8), (11, 24)], 1, ramp(DARK_LEATHER))
    icon.line([(20, 8), (20, 24)], 1, ramp(DARK_LEATHER))
    icon.ellipse((12, 12, 21, 21), ramp(IRON))
    _dots(icon, [(16, 5), (5, 16), (27, 16), (16, 27), (15, 14)], rim[0])
    return icon


# ----------------------------------------------------------------- jewellery

@item("ring")
def ring():
    # A plain gold band set with a cut ruby in four claws.
    icon = Icon()
    icon.ring((6, 11, 26, 29), 4, ramp(GOLD))
    icon.rect((12, 7, 20, 13), ramp("c8902a"))
    icon.poly([(12, 6), (16, 2), (20, 6), (16, 11)], ramp("e04848"))
    _dots(icon, [(14, 5), (15, 4)], WHITE)
    return icon


@item("phoenix_ring")
def phoenix_ring():
    # A ring whose band is two gold wings meeting at a fire opal, flames
    # rising off it.
    icon = Icon()
    g = ramp(GOLD)
    icon.ring((6, 12, 26, 29), 3, g)
    icon.poly([(4, 13), (9, 6), (13, 10), (11, 15)], g)
    icon.poly([(28, 13), (23, 6), (19, 10), (21, 15)], g)
    for x in (7, 9, 23, 25):
        _dots(icon, [(x, 10)], g[3])
    icon.ellipse((12, 6, 20, 14), ramp(EMBER))
    _dots(icon, [(14, 8)], "fff0b0")
    for (x, y, col) in ((15, 4, "ffd060"), (16, 3, "ffe890"), (17, 4, "f08a3a"), (14, 2, "f08a3a"), (16, 1, "ffd060")):
        icon.put(x, y, hex_rgb(col), part=False)
        icon.no_outline.add((x, y))
    return icon


@item("necklace")
def necklace():
    # A fine gold chain of links hanging to a sapphire drop in a gold
    # setting.
    icon = Icon()
    g = ramp(GOLD)
    for a in range(0, 181, 12):
        x = 16 + math.cos(math.radians(a)) * 12
        y = 4 + math.sin(math.radians(a)) * 14
        icon.ellipse((round(x) - 1, round(y) - 1, round(x) + 1, round(y) + 1), g)
    icon.rect((14, 17, 18, 19), g)
    icon.poly([(16, 19), (21, 23), (16, 30), (11, 23)], ramp("48a0e0"))
    _dots(icon, [(14, 22), (15, 21)], WHITE)
    return icon


# ----------------------------------------------------------------- belts

@item("leather_belt")
def leather_belt():
    # A coiled leather belt: a broad stitched strap, a square brass buckle
    # with its tongue through a hole.
    icon = Icon()
    t = ramp(LEATHER)
    icon.rect((1, 11, 31, 18), t)
    for x in range(3, 30, 3):
        _dots(icon, [(x, 12), (x, 17)], t[0])
    for x in (24, 27):
        _dots(icon, [(x, 14), (x, 15)], "2a1a10")
    icon.rect((10, 8, 19, 21), ramp(GOLD))
    icon.rect((12, 10, 17, 19), t)
    icon.line([(14, 10), (14, 19)], 1, ramp(GOLD))
    return icon


@item("reliquary_belt")
def reliquary_belt():
    # A dark belt hung with three small reliquary pouches, each with a gold
    # clasp, a silver buckle.
    icon = Icon()
    t = ramp(DARK_LEATHER)
    icon.rect((1, 9, 31, 15), t)
    icon.rect((12, 7, 20, 17), ramp(SILVER))
    icon.rect((14, 9, 18, 15), t)
    for x in (3, 22):
        icon.rect((x, 15, x + 7, 25), ramp(LEATHER))
        icon.rect((x, 15, x + 7, 18), ramp(DARK_LEATHER))
        icon.ellipse((x + 2, 17, x + 5, 20), ramp(GOLD))
    icon.rect((13, 17, 19, 27), ramp("6a3a4a"))
    icon.ellipse((14, 19, 18, 23), ramp(HEART))
    return icon


@item("rope_belt")
def rope_belt():
    # A twisted hemp rope tied in a knot with two frayed ends.
    icon = Icon()
    r = ramp("c8a870")
    icon.ring((2, 6, 30, 22), 3, r)
    for a in range(0, 360, 20):
        x = round(16 + math.cos(math.radians(a)) * 13)
        y = round(14 + math.sin(math.radians(a)) * 7)
        _dots(icon, [(x, y)], r[3])
    icon.ellipse((12, 18, 19, 25), r)
    icon.line([(14, 24), (11, 30)], 2, r)
    icon.line([(17, 24), (21, 30)], 2, r)
    _dots(icon, [(10, 30), (22, 30), (11, 29), (21, 29)], r[0])
    return icon


# ----------------------------------------------------------------- packs

@item("backpack")
def backpack():
    # A green canvas rucksack: a leather flap with a brass buckle, two side
    # pockets, a rolled blanket strapped on top.
    icon = Icon()
    body = ramp("6a7a4a")
    icon.ellipse((7, 1, 25, 7), ramp("b85040"))
    icon.line([(11, 1), (11, 7)], 1, ramp(DARK_LEATHER))
    icon.line([(21, 1), (21, 7)], 1, ramp(DARK_LEATHER))
    icon.poly([(7, 7), (25, 7), (27, 29), (5, 29)], body)
    icon.poly([(7, 7), (25, 7), (24, 16), (8, 16)], ramp(DARK_LEATHER))
    icon.rect((14, 13, 18, 17), ramp(GOLD))
    icon.rect((7, 19, 13, 27), ramp(mix(hex_rgb("6a7a4a"), (0, 0, 0), 0.2)))
    icon.rect((19, 19, 25, 27), ramp(mix(hex_rgb("6a7a4a"), (0, 0, 0), 0.2)))
    return icon


@item("satchel")
def satchel():
    # A leather shoulder satchel: a rounded flap with a strap and buckle, a
    # long strap looping over the top.
    icon = Icon()
    icon.ring((5, 1, 27, 24), 2, ramp(DARK_LEATHER))
    icon.poly([(4, 12), (28, 12), (28, 29), (4, 29)], ramp(LEATHER))
    icon.poly([(4, 12), (28, 12), (27, 21), (16, 23), (5, 21)], ramp("6e4628"))
    icon.rect((15, 18, 17, 25), ramp(DARK_LEATHER))
    icon.rect((14, 23, 18, 26), ramp(GOLD))
    return icon


@item("explorers_pack")
def explorers_pack():
    # A big blue pack with a frame: a bedroll on top, a lantern and a coil
    # of rope hung on the sides.
    icon = Icon()
    b = ramp("4a5a7a")
    icon.poly([(7, 6), (25, 6), (27, 29), (5, 29)], b)
    icon.ellipse((6, 0, 26, 7), ramp("c8a870"))
    icon.poly([(7, 7), (25, 7), (24, 14), (8, 14)], ramp(DARK_LEATHER))
    icon.rect((14, 11, 18, 15), ramp(GOLD))
    icon.ring((0, 16, 8, 24), 2, ramp("c8a870"))
    icon.rect((25, 17, 30, 24), ramp(DARK_IRON))
    icon.rect((26, 18, 29, 22), ramp("ffd060"))
    icon.rect((11, 18, 21, 26), ramp(mix(hex_rgb("4a5a7a"), (0, 0, 0), 0.2)))
    return icon


@item("bindle")
def bindle():
    # A red spotted kerchief tied in a bundle on the end of a stick.
    icon = Icon()
    icon.line([(3, 29), (24, 6)], 2, ramp(WOOD))
    icon.ellipse((14, 3, 30, 17), ramp(CLOTH_RED))
    icon.poly([(20, 3), (23, 0), (25, 4)], ramp(CLOTH_RED))
    _dots(icon, [(18, 7), (23, 9), (20, 12), (26, 6), (25, 13)], "f0e6dc")
    return icon


@item("bottomless_satchel")
def bottomless_satchel():
    # A dark blue satchel whose open flap shows a swirling violet void with
    # stars inside, a gold clasp, sparkles round it.
    icon = Icon()
    icon.ring((5, 1, 27, 22), 2, ramp(DARK_LEATHER))
    icon.poly([(4, 11), (28, 11), (28, 29), (4, 29)], ramp(NAVY))
    icon.ellipse((7, 9, 25, 17), ramp("1a1030"))
    for a in range(0, 360, 40):
        x = round(16 + math.cos(math.radians(a)) * (4 + a / 120))
        y = round(13 + math.sin(math.radians(a)) * 2)
        _dots(icon, [(x, y)], ramp(VOID)[1])
    _dots(icon, [(12, 12), (19, 14), (16, 11)], WHITE)
    icon.rect((14, 21, 18, 25), ramp(GOLD))
    icon.sparkle(26, 6, (220, 200, 255))
    return icon
