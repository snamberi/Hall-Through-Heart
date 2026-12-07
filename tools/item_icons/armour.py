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
    # A crimson breastplate: a raised ridge down the middle, rounded
    # pauldrons, gold trim at the neck and hem, two lames at the waist,
    # and a glowing heart set in the breast.
    icon = Icon()
    t = ramp(HEARTSWORN)
    icon.poly([(9, 7), (13, 9), (19, 9), (23, 7), (24, 16), (22, 22), (23, 27), (9, 27), (10, 22), (8, 16)], t)
    icon.dots([(16, y) for y in range(10, 21)], t[1])
    icon.dots([(17, y) for y in range(10, 21)], t[3])
    for y in (22, 25):
        icon.rect((9, y, 23, y + 1), [t[2], t[2], t[2], t[3], t[4]], gradient=0.0)
        icon.line([(10, y + 2), (22, y + 2)], 1, [t[4]] * 5)
    g = ramp(GOLD)
    icon.line([(9, 7), (13, 9), (19, 9), (23, 7)], 1, g)
    icon.line([(9, 27), (23, 27)], 1, g)
    for cx in (6, 26):
        icon.ellipse((cx - 5, 6, cx + 5, 15), t)
        icon.line([(cx - 4, 12), (cx + 4, 12)], 1, [t[3]] * 5)
        icon.dots([(cx - 2, 8), (cx - 1, 8)], t[0])
    heart = {(x, y) for y in range(12, 20) for x in range(11, 22)
             if ((x - 14) ** 2 + (y - 14) ** 2 <= 4.5 or (x - 18) ** 2 + (y - 14) ** 2 <= 4.5 or (y >= 14 and abs(x - 16) <= 19 - y))}
    icon.shade(heart, ramp("ff4a5e"))
    _dots(icon, [(13, 13), (14, 13)], "ffd0d8")
    return icon


@item("fur_cloak")
def fur_cloak():
    # A grey-violet woollen cloak laid out flat: it flares from the
    # shoulders to a wide hem in deep folds, a thick white fur mantle
    # round the shoulders, a gold clasp at the throat.
    icon = Icon()
    cl = ramp("6a5a7a")
    body = icon.poly([(8, 9), (24, 9), (29, 27), (25, 29), (16, 28), (7, 29), (3, 27)], cl)
    # folds: lit ridges and shaded hollows fanning down from the collar
    for top, bottom, tone in ((11, 6, 1), (13, 10, 3), (16, 15, 1), (19, 20, 3), (21, 25, 1)):
        icon.dots([(round(top + (bottom - top) * (y - 12) / 16), y) for y in range(12, 28)], cl[tone])
    icon.dots([(x, y) for (x, y) in body if y >= 27], cl[4])
    fur = ramp("eef0f6")
    lumps = set()
    for cx, cy, r in ((7, 9, 3.2), (11, 7, 3.4), (16, 6, 3.4), (21, 7, 3.4), (25, 9, 3.2), (9, 11, 2.6), (23, 11, 2.6), (13, 10, 2.8), (19, 10, 2.8), (16, 10, 2.8)):
        lumps |= {(x, y) for y in range(32) for x in range(32) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r}
    icon.shade(lumps, fur)
    icon.dots([(8, 7), (12, 5), (17, 4), (22, 5), (26, 8)], fur[0])
    icon.dots([(10, 12), (14, 12), (18, 12), (22, 12), (6, 11), (26, 11)], fur[3])
    icon.ellipse((14, 10, 18, 14), ramp(GOLD))
    _dots(icon, [(15, 11)], "fffae0")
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
    # Boots of the void: deep violet cloth wound tight up the shin, a
    # pale-violet cuff, the soles drifting off as violet smoke, small stars
    # caught in the cloth.
    icon = Icon()
    t = ramp("3a2a5a")
    smoke = ramp(VOID)
    for x0 in (2, 17):
        icon.poly([(x0 + 2, 8), (x0 + 9, 8), (x0 + 9, 20), (x0 + 13, 23), (x0 + 13, 26), (x0 + 1, 26), (x0 + 2, 20)], t)
        icon.rect((x0 + 1, 5, x0 + 10, 8), ramp("6a5a9a"))
        for y in range(11, 21, 3):
            icon.dots([(x, y + (x - x0) // 4) for x in range(x0 + 2, x0 + 10)], t[3])
            icon.dots([(x, y + 1 + (x - x0) // 4) for x in range(x0 + 2, x0 + 10)], t[1])
        for i, x in enumerate(range(x0 + 1, x0 + 14)):
            y = 27 + (i % 3 == 1)
            icon.put(x, y, smoke[1 + i % 2], part=False)
            icon.no_outline.add((x, y))
            if i % 3 == 0:
                icon.put(x, 29, smoke[2], part=False)
                icon.no_outline.add((x, 29))
        _dots(icon, [(x0 + 5, 12), (x0 + 7, 17), (x0 + 10, 23)], "e8dcff")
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
    # A big blue canvas pack: a rolled tan bedroll strapped on top, a dark
    # leather flap with a brass buckle, a front pocket, and a coil of rope
    # hung on its side.
    icon = Icon()
    b = ramp("4a5a7a")
    icon.poly([(8, 9), (24, 9), (26, 12), (26, 28), (24, 30), (8, 30), (6, 28), (6, 12)], b)
    roll = ramp("c8a870")
    icon.rect((4, 3, 28, 9), roll)
    for x in (4, 28):
        icon.ellipse((x - 2, 3, x + 2, 9), ramp("a88a58"))
        _dots(icon, [(x, 6)], roll[4])
    for x in (10, 22):
        icon.rect((x, 2, x + 1, 9), ramp(DARK_LEATHER))
    icon.poly([(7, 10), (25, 10), (25, 16), (16, 18), (7, 16)], ramp(DARK_LEATHER))
    icon.rect((15, 15, 17, 18), ramp(GOLD))
    icon.rect((10, 21, 22, 28), ramp(mix(hex_rgb("4a5a7a"), (255, 255, 255), 0.12)))
    icon.line([(10, 21), (22, 21)], 1, [b[4]] * 5)
    _dots(icon, [(16, 23)], ramp(GOLD)[1])
    icon.ring((0, 16, 8, 25), 2, ramp("c8a870"))
    return icon


@item("bindle")
def bindle():
    # A red spotted kerchief knotted round the end of a stick, the bundle
    # hanging heavy beneath it, two corners poking up from the knot.
    icon = Icon()
    icon.line([(2, 30), (27, 5)], 2, ramp(WOOD))
    c = ramp(CLOTH_RED)
    bag = icon.ellipse((13, 10, 29, 26), c)
    icon.poly([(19, 11), (21, 6), (24, 6), (26, 11)], c)
    icon.poly([(20, 7), (16, 3), (19, 3), (22, 7)], c)
    icon.poly([(23, 7), (26, 2), (28, 4), (25, 8)], c)
    icon.dots([(21, 9), (22, 9), (23, 9), (24, 9)], c[4])
    icon.dots([(18, 14), (19, 15), (25, 13), (24, 14), (21, 19), (22, 20)], c[3])
    _dots(icon, [(16, 15), (20, 13), (26, 17), (18, 21), (23, 23), (24, 18), (16, 19)], "f0e6dc")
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
